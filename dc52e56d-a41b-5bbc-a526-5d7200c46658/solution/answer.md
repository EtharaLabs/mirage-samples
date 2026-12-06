# Four independent root causes behind silently wrong rows and dtypes in pandas: tuple-key conversion and lookup, in-place arithmetic, frame comparison, and pivot

The four pipelines in the ticket fail for four distinct reasons in four different routines rather than through one shared bug, and repairing any one of them leaves the other three wrong. Pipeline A comes from the conversion of tuple keys into a multi-level index: tuples_to_object_array in pandas/_libs/lib.pyx sizes every row by the first tuple, and Index._maybe_downcast_for_indexing in pandas/core/indexes/base.py accepts the converted index whatever its number of levels, so the codes engine, which compares only as many levels as the index has, matches keys of another length by their prefix or fails with unrelated errors. Pipeline B comes from NDFrame._inplace_method in pandas/core/generic.py, which computes the operation aligned on the union of labels and only then cuts the result back to the original labels, after the missing values introduced by the extra labels have already changed the dtype or made a boolean operator raise. Pipeline C comes from NDFrame.compare in the same file, which masks the equal cells with where before it drops the all-equal rows and columns, so the inserted missing values turn the kept integers into rounded floats and booleans into objects. Pipeline D comes from pivot in pandas/core/reshape/pivot.py, which builds its intermediate frame from one two-dimensional array in the value columns' common dtype, so every value column of the unstacked result takes that dtype.

## Root causes

1. pandas/_libs/lib.pyx :: tuples_to_object_array

   **Where the decision is made.** Two routines make it together.

   - `tuples_to_object_array` in `pandas/_libs/lib.pyx` reads `k = len(tuples[0])`, allocates an `(n, k)` object array and copies `tup[j]` for every `j < k` out of each tuple, without ever looking at the length of a later tuple. A longer key such as `("a", "b", "c")` that follows `("a", "b")` is therefore truncated to `("a", "b")`, and a later key that is shorter than the first, such as `("b",)` after `("a", "b")`, makes the copy fail with `IndexError: tuple index out of range`. Its only caller is `MultiIndex.from_tuples` in `pandas/core/indexes/multi.py`, which uses it for ndarray input and for `Index` input (converted with `np.asarray(tuples._values)`); a plain list goes through `to_object_array_tuples` instead.
   - `Index._maybe_downcast_for_indexing` in `pandas/core/indexes/base.py`, when a multi-level index is looked up with a flat index (`self._is_multi and not other._is_multi`), replaces the keys with `type(self).from_tuples(other)` and keeps the result without comparing its number of levels with `self.nlevels`. It is called by `Index.get_indexer`, `Index.get_indexer_non_unique` and `Index.join`.

   **What the decision rests on and why it is wrong.** The conversion takes the first tuple's length as the length of every key, and the lookup takes any successful conversion as a valid multi-level target, whatever its depth. For the reported keys neither assumption holds: keys that all have three parts become a valid three-level index, which is accepted, and mixed keys are cut to the length of the first key, so a key that can never be an entry of a two-level index ends up matching one.

   **Path.** `ser.reindex(wanted)` runs `NDFrame.reindex`, which calls `Index.reindex` on the multi-level index (`MultiIndex` inherits it and does not override it); `Index.reindex` asks `Index.get_indexer` for an indexer, `get_indexer` calls `_maybe_downcast_for_indexing`, that calls `MultiIndex.from_tuples`, and that calls `tuples_to_object_array`. `ser.loc[[...]]` reaches the same `get_indexer` through the `.loc` list lookup, and `DataFrame.reindex` takes the same route. A plain list of keys reaches the same comparison by a different road: the `Index` constructor turns `[("a", "b"), ("a", "b", "c")]` into a three-level index, padding the shorter tuple with a missing value, so the lookup receives a multi-level target with more levels than the index.

   **Downstream.** With two multi-level indexes in hand, `Index._get_indexer` calls the codes engine's `_extract_level_codes(target)` (`BaseMultiIndexCodesEngine` in `pandas/_libs/index.pyx`), which recodes the target with `target._recode_for_new_levels(self.levels)`. That generator recodes only `len(self.levels)` levels, so a three-level target is compared on its first two levels only, and it raises `AssertionError: Length of new_levels (2) must be <= self.nlevels (1)` when the converted target has fewer levels than the index, as `[("b",), ("a", "b")]` does after being cut to one level. The cut keys `("a", "b")` both match row 0, so `get_indexer` returns `[0, 0]` and `reindex` returns `[1, 1]`; `MultiIndex._wrap_reindex_result` then builds the result's index from `self.take(indexer)`, so the three-part label does not even appear in the result. With `[("a", "b", "c"), ("c", "d", "e")]` the prefixes match rows 0 and 1 (indexer `[0, 1]`, values `[1, 2]`), and with the plain list they match row 0 twice. `Index.map` returns `MultiIndex.from_tuples(new_values, ...)` when the first mapped value is a tuple, and `new_values` is an ndarray there, so its tuples are cut the same way and `("a", "b")` appears twice; `MultiIndex.from_tuples` on an object ndarray of the mixed tuples gives `("a", "b")` twice for the same reason.

   **Why the harmless variants behave.** Keys of the right length convert to a two-level index and match exactly. A single tuple in `.loc` is split into one indexer per level and rejected with `Too many indexers`. `MultiIndex.isin` checks that every value has `nlevels` elements before it converts them, and raises.

   **Smallest repair.** In `tuples_to_object_array`, raise `ValueError("All tuples must have the same length")` when a tuple's length differs from `k`. In `_maybe_downcast_for_indexing`, use the converted index only when `from_tuples` succeeds and its `nlevels` equals `self.nlevels`, and otherwise compare as a flat index, so keys of another length never match. Callers that build an index from mixed tuples (`Index.map`, the non-unique reindex) then fall back to a flat index on that `ValueError`.

2. pandas/core/generic.py :: NDFrame._inplace_method

   **Where the decision is made.** `NDFrame._inplace_method` in `pandas/core/generic.py` runs `result = op(self, other)` and then `self._update_inplace(result.reindex_like(self))`.

   **What the decision rests on and why it is wrong.** The operation aligns both operands on the union of their labels, as binary operations do, so label 3, which only the partner has, gets a missing value; an `int64` column cannot hold one, so the whole result becomes `float64`. `reindex_like(self)` then drops label 3 but keeps the dtype. The decision is to compute the full union first and cut it back afterwards, although an in-place update can only ever keep the labels of `self`.

   **Callers.** Every in-place operator in the same file calls it: `NDFrame.__iadd__`, `__isub__`, `__imul__`, `__itruediv__`, `__ifloordiv__`, `__imod__`, `__ipow__`, `__iand__`, `__ior__` and `__ixor__`.

   **Path.** `counts += partner` calls `NDFrame.__iadd__`, which calls `_inplace_method(other, type(self).__add__)`; `*=` goes through `__imul__` in the same way. `ledger["a"] += partner` evaluates `ledger["a"].__iadd__(partner)` and assigns the result back to the column. `ledger += extra` and `ledger &= extra` go through `DataFrame.__iadd__` and `DataFrame.__iand__`, which `DataFrame` inherits from `NDFrame`.

   **Downstream.** `NDFrame._update_inplace` installs the `float64` values in `counts`, so `counts` is the same object with a new dtype and the values `[11.0, 12.0, 13.0]`. For `ledger &= extra` the union-aligned `&` itself fails: the extra row puts a missing value into the integer column `a`, which becomes `float64`, and `float & int` raises `TypeError: unsupported operand type(s) for &: 'float' and 'int'` before `reindex_like` is reached. The partner's label order does not matter, because alignment sorts it out either way.

   **Why the harmless variants behave.** With exactly the labels of `counts`, the alignment adds nothing. An `Int64` series holds the missing value in its mask, so the union result stays `Int64` and `reindex_like` restores the values. Boolean operators align the operands as objects, and `fill_bool` in `logical_op` sets the aligned missing values to `False`, so a boolean series updated with `|=` stays boolean. `counts + partner` without assignment is supposed to return the union, and labels of `counts` that the partner lacks are missing in the operation itself.

   **Smallest repair.** In `_inplace_method`, when `other` is an `NDFrame` of the same dimension whose index differs from `self.index`, align `other` to `self` first (`other = self.align(other, join="left", axis=0)[1]`), so rows that only `other` has can never introduce missing values.

3. pandas/core/generic.py :: NDFrame.compare

   **Where the decision is made.** `NDFrame.compare` in `pandas/core/generic.py` builds `mask = ~((self == other) | (self.isna() & other.isna()))` and then, unless `keep_equal`, sets `self = self.where(mask)` and `other = other.where(mask)`, which puts a missing value into every equal cell, including the whole second row and the whole column `b`. Only after that, unless `keep_shape`, does it compute `cmask = mask.any()` and `rmask = mask.any(axis=1)` and keep `self.loc[rmask, cmask]` and `other.loc[rmask, cmask]` (for a Series, `self[mask]` and `other[mask]`).

   **What the decision rests on and why it is wrong.** By the time the all-equal rows and columns are dropped, the inserted missing values have already turned the column from `int64` into `float64` (and booleans into `object`), so the kept row carries rounded floats: `1.567808378753274e+18` is not `1567808378753274000`, and `2**63 + 1` and `2**63 + 3` round to the same float, so the reported difference disappears. The mask is right; the decision at fault is the order, mask first and drop second.

   **Callers and path.** `NDFrame.compare` is called by `DataFrame.compare` and `Series.compare`, which both return `super().compare(...)`, so `old.compare(new)` runs `DataFrame.compare` and then `NDFrame.compare`, and the series form runs `Series.compare` and then `NDFrame.compare`.

   **Downstream.** The comparison result is concatenated from the masked and cut `self` and `other`, so the frame the team gets has the upcast dtype: `float64` showing `1.567808378753e+18` and `1.567808378753274e+18`, one and the same float for the two `uint64` values, and `object` for two boolean frames.

   **Why the harmless variants behave.** `keep_equal=True` never masks. When every row differs, the mask has no false entry in the column, so `where` inserts nothing. `Int64` holds missing values in its mask and datetimes hold `NaT`, so neither is upcast. With `keep_shape=True` the equal rows are kept, so they must be shown as missing, and `float64` is the expected dtype.

   **Smallest repair.** Drop the all-equal rows and columns first and only then mask: compute `rmask` and `cmask`, cut `self`, `other` and `mask` with them, and then apply `where(mask)` to what is left.

4. pandas/core/reshape/pivot.py :: pivot

   **Where the decision is made.** `pivot` in `pandas/core/reshape/pivot.py`. When `values` is list-like and not a tuple, it builds `indexed = data._constructor(data[values]._values, index=multiindex, columns=values)`. `data[values]._values` is one two-dimensional array, so the block manager picks a common dtype for all the value columns: `float64` for `int64` with `float64`, and `object` once a string column is involved. For a single value it builds `data._constructor_sliced(data[values]._values, index=multiindex)`, a one-dimensional array of that column's own dtype.

   **What the decision rests on and why it is wrong.** The decision is to go through a single array instead of keeping the columns, which forces the value columns' common dtype on every one of them although each column has its own dtype.

   **Callers and path.** `long_form.pivot(...)` calls `DataFrame.pivot` in `pandas/core/frame.py`, which calls this `pivot`; `pd.pivot` is the same function.

   **Downstream.** `indexed.unstack(columns_listlike)` keeps whatever dtype `indexed` has, so every value column of the result has the common dtype: all four columns are `float64` for `["ints", "floats"]`, and the `ints` columns are `object` for `["ints", "strs"]`.

   **Why the harmless variants behave.** `values="ints"` takes the one-dimensional branch, and `values=["ints"]` makes an array of a single dtype. With `values` left out, `pivot` calls `data.set_index(...)` and unstacks, which keeps each column's dtype. `pivot_table` aggregates through `groupby`, column by column, and `set_index(...).unstack(...)` never builds the joint array.

   **Smallest repair.** Build the intermediate frame without going through one array, for example `indexed = data[values].set_axis(multiindex, axis=0).set_axis(values, axis=1)`, so each value column keeps its dtype.

Root cause count: 4

## Ruled out

- The four faults are independent of each other (the tuple conversion together with the lookup that trusts it, the in-place wrapper, the comparison, and the pivot), so fixing any one of them leaves the others wrong.
- The codes engine and the alignment of binary operations are correct, because the engine compares the levels it is given and binary operations are meant to align on the union, so the faults lie in what pipeline A hands the engine and in `_inplace_method` keeping the union.
- `where`, `reindex_like` and `unstack` are correct, and pipelines B, C and D go wrong in the order and form in which their callers use them.

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 9fb9a48a7baa60910465df1b864ad8926a979392ed4ceefeef4ed53bce3c7497 -->
<!-- FORGE-CANARY-SLOT-2: dddae0067ffbf183ad33b5b4eb314c668b5a77308edde9b9a7c330bf4962f779 -->
<!-- FORGE-CANARY-SLOT-3: e578106fd29442fef70ffdf7d6bddedb92fac247c4dd39d30e9cfcea37c2e102 -->
<!-- FORGE-CANARY-SLOT-4: c5934955a6cb20e9f769f4fa4740fcf82409ea58cd99e6d7ba5627ed86d34188 -->
<!-- FORGE-CANARY-END -->
