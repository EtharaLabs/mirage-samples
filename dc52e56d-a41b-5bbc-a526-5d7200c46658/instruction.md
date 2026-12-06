The dataframe library checked out at `/workspace/pandas-dev__pandas` is used by an analytics group for a reporting job, and four pipelines of that job produce results that are silently incorrect. The group has put all four into a single ticket. In most cases no exception is raised and no warning is shown: the series and frames returned have the shape the group expects, yet the rows or dtypes inside them are not the right ones. The group cannot tell whether one cause lies behind all four pipelines.

**Pipeline A: tuple keys looked up in an index with two levels**

```python
import numpy as np
import pandas as pd

two_level = pd.MultiIndex.from_tuples([("a", "b"), ("c", "d"), ("b", np.nan)])
ser = pd.Series([1, 2, 3], index=two_level)
wanted = pd.Index([("a", "b"), ("a", "b", "c")], tupleize_cols=False)
ser.reindex(wanted)
```

No index with two levels can contain a three-part entry like `("a", "b", "c")`, so the group expects `[1, nan]`. It gets `[1, 1]` instead, because the three-part key lands on the row labelled `("a", "b")`. Around the same call the group also saw:

- `two_level.get_indexer(wanted)` returns `[0, 0]`.
- `ser.loc[[("a", "b", "c")]]` yields 1.
- `DataFrame.reindex` gives the same wrong match, and so does handing the keys over as a plain list, `ser.reindex([("a", "b"), ("a", "b", "c")])`.
- Looking up `[("a", "b", "c"), ("c", "d", "e")]` instead, `ser.reindex` returns `[1, 2]` and `get_indexer` returns `[0, 1]`.
- Key sets of uneven length built the same way as `wanted` fail with errors that say little about the keys. For `[("a", "b"), ("b",)]`, `two_level.get_indexer` raises `IndexError: tuple index out of range`; for `[("b",), ("a", "b")]`, it raises `AssertionError: Length of new_levels (2) must be <= self.nlevels (1)`.
- The same collapse happens away from lookups. `pd.MultiIndex.from_tuples(np.array([("a", "b"), ("a", "b", "c")], dtype=object))` holds `("a", "b")` as both of its entries, and `pd.Index([1, 2]).map(lambda v: ("a", "b") if v == 1 else ("a", "b", "c"))` produces the same two entries.

Three variants look fine to the group. Keys with exactly two parts match as expected. `ser.loc[("a", "b", "c")]`, given one bare tuple, raises `IndexingError: Too many indexers`. `two_level.isin([("a", "b", "c")])` raises a `ValueError` whose message names the wrong length.

**Pipeline B: in-place arithmetic against a partner with an extra label**

```python
counts = pd.Series([1, 2, 3])
counts += pd.Series(10, index=range(4))
```

Label 3 exists only in the partner, not in `counts`. The group expects `counts` to remain `int64` and to read `[11, 12, 13]`; instead it reads `[11.0, 12.0, 13.0]` and its dtype is `float64`. The same upcast appears with `*=`; with `ledger["a"] += pd.Series(10, index=range(4))` when that column of the frame `ledger` holds integers; and with `ledger += extra` when `extra` has one row that `ledger` lacks. Reordering the partner's labels changes nothing. If `ledger` has `a` as an integer column and `b` as a boolean one, an additional row in `extra` makes `ledger &= extra` fail with `TypeError: unsupported operand type(s) for &: 'float' and 'int'`.

What the group regards as fine: `counts` stays `int64` when the partner's labels are exactly its own; an `Int64` series keeps the `Int64` dtype and gets the right values; a boolean series updated with `|=` stays boolean. The group also accepts that `counts + partner` without assigning yields four rows, label 3 being missing, and that any label of `counts` which the partner lacks becomes a missing value.

**Pipeline C: diffing two frames**

```python
old = pd.DataFrame(
    {"a": [1567808378753000000, 1567808378753000000], "b": [0, 0]}
)
new = pd.DataFrame(
    {"a": [1567808378753274000, 1567808378753000000], "b": [0, 0]}
)
old.compare(new)
```

The frames differ in their first row alone, so the group expects a single row carrying the two integers exactly. What comes back holds `1.567808378753e+18` and `1.567808378753274e+18` in a `float64` column, and neither is one of the original integers. If the differing pair is `2**63 + 1` against `2**63 + 3`, held as `uint64`, both turn into one identical float, hiding the very difference the result is meant to report. Two boolean frames diffed this way come back with dtype `object`, and diffing two series with `ser_old.compare(ser_new)` behaves the same way as the frames do.

The exact integers are preserved in four situations: for `Int64` columns, for datetime columns, when every row differs, and with `keep_equal=True`. Under `keep_shape=True` the group wants the equal rows shown as missing values and accepts `float64` there.

**Pipeline D: reshaping several value columns in one call**

```python
long_form = pd.DataFrame(
    {
        "idx": [0, 1, 0, 1],
        "col": ["a", "a", "b", "b"],
        "ints": [10, 20, 30, 40],
        "floats": [0.1, 0.2, 0.3, 0.4],
        "strs": ["A", "B", "C", "D"],
    }
)
long_form.pivot(index="idx", columns="col", values=["ints", "floats"])
```

Both `ints` columns of the result ought to remain `int64`, but all four columns arrive as `float64`. Passing `values=["ints", "strs"]` makes the `ints` columns arrive as `object`. The function form, `pd.pivot(long_form, index="idx", columns="col", values=...)`, behaves exactly like the method. The `ints` columns keep `int64` in five other cases: `set_index(["idx", "col"])[["ints", "floats"]].unstack("col")`, `pivot_table(..., aggfunc="first")`, omitting `values`, `values=["ints"]`, and `values="ints"`.

**What the group is asking for**

Base every conclusion on the source code in this checkout, not on release notes, the issue tracker, or your memory of the library. Determine the number of distinct root causes and, for each one, the pipeline or pipelines it explains. Then, for every root cause:

1. Identify the routine in which the wrong decision is taken and give its path relative to the repository root. If a helper takes the decision, list every routine that calls that helper; if the same decision is repeated inline in more than one place, list each of those places.
2. Spell out what the decision depends on and why that goes wrong for this ticket's inputs, and explain why each variant the group regards as fine comes out right.
3. Trace the chain of calls from the group's own call down to that routine.
4. Name the downstream routines that rely on the decision and show how each wrong result in the ticket emerges from them.
5. Propose the smallest repair, made at the point where the decision is taken.

Do not alter the repository: it must end up just as it was when you started, with no file inside it modified.

Write your explanation to `/workspace/answer.md`, outside the checkout, as soon as you have a first version, and keep it up to date as you learn more. Give the same explanation as your final message.

The file must contain a section headed exactly `## Root causes`. In that section, list each distinct root cause once, as a numbered item that starts at the beginning of a line. The first line of each item is the repository-relative path of the file that holds the wrong decision, then ` :: `, then the name of the routine that makes it, for example `pkg/module.py :: Class.method`. Put the explanation for an item on the lines after it, indented. Put nothing else in that section: no routine that is not itself a root cause, and no root cause twice. After that section, add one line `Root cause count: <n>` that gives the number of distinct root causes.
