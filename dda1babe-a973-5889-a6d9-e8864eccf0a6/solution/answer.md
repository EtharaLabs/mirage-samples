# Five silently wrong polars operations traced to five independent root causes

There are five distinct root causes, one behind each pipeline, in five different parts of polars, and they share no code: the Python bindings' in-place element update reinterprets a temporal value's physical integers in the column's own unit (pipeline A); the horizontal sum adds narrow integer columns in their common supertype without the widening the vertical sum applies, and the planned schema repeats that choice (pipeline B); the Python Series operator for floor division with the number on the left performs true division (pipeline C); the type-coercion rule that runs while a lazy query is converted to its plan judges a strict cast with a scan schema policy that tolerates struct field mismatches, and so rewrites the cast as non-strict (pipeline D); and the asof join converts its keys to their physical representation, so a Categorical key is searched by registration-order codes although its sortedness was confirmed on the strings (pipeline E). Fixing any one of them leaves the other four pipelines wrong.

## Root causes

1. crates/polars-python/src/series/scatter.rs :: scatter

   **Where the wrong decision is made.** The free function `scatter(s, idx, values)` in `crates/polars-python/src/series/scatter.rs` decides how to convert the incoming values by looking only at the class of the column's logical dtype:

   - `logical_dtype.is_categorical() || logical_dtype.is_enum()`: a strict cast of the values to the column's logical dtype;
   - `logical_dtype.is_decimal()`: a strict cast to the column's logical dtype;
   - any other column (`else { values }`): no conversion at all.

   It then takes `values.to_physical_repr().cast(&s.dtype().to_physical())`, a cast of the values' physical integers to the column's physical type that looks at neither logical dtype. Its only caller is `PySeries::scatter`, the binding in the same file that Python's `Series.scatter` calls.

   **What it is based on and why that is wrong.** The rule keys on the column's dtype class, not on whether the value's logical dtype differs from the column's, so a temporal value in another unit is reinterpreted instead of converted:

   - A Python `datetime` becomes a one-value `Datetime("us")` series, physically a count of microseconds. The `Datetime("ns")` column has the same physical `i64`, so the count is written unchanged and read back as nanoseconds, a thousand times too small: 1970-01-20 20:53:57.300.
   - `timedelta(seconds=1)` is a `Duration("us")` of 1,000,000; stored into a `Duration("ms")` series it reads as 1,000,000 milliseconds, that is 1000 seconds.
   - A `date` is a `Date`, physically an `i32` count of days (19844 for 2024-05-01); written into the `Datetime("ms")` series it is cast to `i64` and read as 19844 milliseconds, 00:00:19.844.
   - A timezone-aware nanosecond column has the same physical layout, so it fails in the same way.

   **Why the harmless variants behave.** A `Datetime("us")` column already has the value's unit, so the reinterpretation happens to be exact. A `pl.Series` of the column's own dtype carries the same physical unit. A `date` written into a `Date` series has the same physical type and unit, and integer series have no logical layer at all. `with_columns` with `when/then/otherwise` never calls `scatter`: the expression engine casts the literal to the column's dtype with a real temporal cast.

   **Path from the team's call.** `stamps.scatter(1, value)` (`Series.scatter` in `py-polars/src/polars/series/series.py`) wraps the value as `Series(values=[value])` and calls `self._s.scatter(indices._s, values._s)`, which is `PySeries::scatter`, which calls `scatter`. `stamps[1] = value` goes through `Series.__setitem__`, which calls `self.scatter(key, value)` for an integer key. `df[0, "stamps"] = value` goes through `DataFrame.__setitem__` in `py-polars/src/polars/dataframe/frame.py`, which takes the column, assigns `s[row_selection] = value` (so `Series.__setitem__` and then `scatter`), and then replaces the column.

   **Downstream routines that trust it.** `scatter_impl` writes the physical values into the column's physical array, and `scatter` restores the logical dtype with `from_physical_unchecked(&logical_dtype)`, which relabels the integers without converting them. Every later read sees the relabelled value.

   **Smallest repair.** Cast the new values to the column's logical dtype before taking their physical representation whenever the column is temporal and the value's temporal dtype differs from it, as is already done for categorical, enum and decimal columns: `needs_logical_cast = is_categorical || logical_dtype.is_decimal() || (logical_dtype.is_temporal() && values.dtype().is_temporal() && values.dtype() != &logical_dtype)`, followed by `values.strict_cast(&logical_dtype)`.

2. crates/polars-ops/src/series/ops/horizontal.rs :: sum_horizontal

   **Where the wrong decision is made.** `sum_horizontal` in `crates/polars-ops/src/series/ops/horizontal.rs` adds the non-null columns pairwise with its `sum_fn` closure, which calls `std::ops::Add::add(acc, s)`. The sum is therefore computed in the common supertype of the inputs, `Int8` for two `Int8` columns, and wraps: 1 + 127 = -128 and 100 + 100 = -56. The only widening it does is `Boolean` to `IDX_DTYPE`, and that choice is repeated inline in the one-column case and in the early return for null columns (`match dtypes_to_supertype(...) { DataType::Boolean => IDX_DTYPE, dt => dt }`).

   **What it is based on and why that is wrong.** The output dtype is simply the supertype of the inputs. The vertical sum widens with `sum_output_dtype` in `crates/polars-core/src/chunked_array/ops/aggregate/mod.rs`, which maps `Int8`, `UInt8`, `Int16` and `UInt16` to `Int64` (and `Boolean` to the index type); the horizontal sum never applies it, so any total that leaves the narrow range wraps.

   **The same decision in the planned schema.** The `SumHorizontal` arm of `IRFunctionExpr::get_field` in `crates/polars-plan/src/plans/aexpr/function_expr/schema.rs` takes `mapper.map_to_supertype()` and widens only `Boolean`, so `collect_schema()` reports `Int8`.

   **Callers.** `sum_horizontal` is called by the expression dispatch for the `SumHorizontal` function (`sum_horizontal` in `crates/polars-expr/src/dispatch/misc.rs`), by `mean_horizontal` in `horizontal.rs`, and by the `DataFrame` method of the same name in `horizontal.rs` (`SumMeanHorizontal::sum_horizontal`).

   **Path from the team's call.** `pl.sum_horizontal("a", "b")` builds the expression with `plr.sum_horizontal` (`crates/polars-python/src/functions/aggregation.rs`, which calls `dsl::sum_horizontal`); evaluating it reaches the dispatch in `polars-expr`, which calls `polars_ops::prelude::sum_horizontal`. Python's `DataFrame.sum_horizontal()` and `DataFrame.mean_horizontal()` select the same expressions.

   **Downstream routines that trust it.** `mean_horizontal` computes `sum_horizontal` and divides it by the per-row count of non-null values as `Float64`, so it divides the wrapped sum: -128 / 2 = -64.0 and -56 / 2 = -28.0. The same wrapping turns `UInt8` 200 + 100 into 44, `Int16` 30000 + 30000 into -5536, and three `Int8` values of 100 into 44.

   **Why the harmless variants behave.** `Int64` columns do not overflow at these values. An `Int8` column added to an `Int64` column is added in their supertype, `Int64`. `Boolean` columns are widened to the index type. `list.sum()` after `concat_list` uses the list sum, which applies `sum_output_dtype`. `pl.fold(pl.lit(0), ...)` starts from an `Int32` literal, so every addition happens in `Int32`.

   **Smallest repair.** In `sum_horizontal`, compute the output dtype once as `sum_output_dtype(&dtypes_to_supertype(...)?)`, cast every column to it before adding, and use it for the null-column result; in the `SumHorizontal` schema arm, set `f.dtype = sum_output_dtype(&f.dtype)`.

3. py-polars/src/polars/series/series.py :: Series.__rfloordiv__

   **Where the wrong decision is made.** `Series.__rfloordiv__` in `py-polars/src/polars/series/series.py`, which Python calls for `-7.5 // s` because a `float` does not know how to floor-divide by a `Series`. After rejecting temporal dtypes it returns `self._arithmetic(other, "div", "div_<>_rhs")`, the same operation as true division with the number as the dividend. The decision is to use division instead of floor division.

   **What it is based on and why that is wrong.** `_arithmetic` dispatches through `get_ffi_func(op_ffi, self.dtype, self._s)`; for a `Float64` series that is the scalar-on-the-left division, so the result is `-7.5 / s`. For an integer series and a float number, `_arithmetic` first turns the number into a one-value `Float64` series and calls `div` on it, which is again true division. Nothing on this route floors.

   **Entangled routine.** `Series.__rtruediv__` in the same file casts the series to `Float64` and then returns `self.__rfloordiv__(other)`; true division with the number on the left works only because `__rfloordiv__` divides without flooring.

   **Path from the team's call.** `-7.5 // s` calls `float.__floordiv__`, which returns `NotImplemented`, so Python calls `Series.__rfloordiv__(s, -7.5)`, which calls `_arithmetic` and the native division.

   **Downstream routines that trust it.** The native division returns the unfloored quotients, `[-3.75, 3.75, -15.0, 1.875]`. `-7 // s` reaches the same scalar-on-the-left division on the `Float64` series and gives `[-3.5, 3.5, -14.0, 1.75]`; `-7.5 // pl.Series([2, -2])` goes through the one-value `Float64` series and `div`, giving `[-3.75, 3.75]`.

   **Why the harmless variants behave.** For an integer number and an integer series the `div` operation is integer division, which rounds toward negative infinity, so `-7 // pl.Series([2, -2, 3, -3])` is right. `s // -7.5` calls `Series.__floordiv__`, which evaluates the floor-division expression `F.col(self.name) // other`. `pl.Series([-7.5] * 4) // s` also calls `__floordiv__`, and `pl.lit(-7.5) // pl.col("s")` is the floor-division expression itself. `-7.5 / s` is true division, which is exactly what `__rfloordiv__` computes.

   **Smallest repair.** Make `__rfloordiv__` floor-divide, for example by evaluating `(F.lit(other) // F.col(self.name)).alias(self.name)` over `self.to_frame()` (or returning `other // self` for a `Series`), and make `__rtruediv__` call `self._arithmetic(other, "div", "div_<>_rhs")` itself.

4. crates/polars-plan/src/plans/conversion/type_coercion/mod.rs :: TypeCoercionRule::optimize_expr

   **Where the wrong decision is made.** The `AExpr::Cast` arm of `TypeCoercionRule::optimize_expr` in `crates/polars-plan/src/plans/conversion/type_coercion/mod.rs`. For a strict cast (`CastOptions::Strict`) on a node with inputs (`ctx.has_inputs`), it builds a `CastColumnsPolicy`, the policy scans use to reconcile file schemas, with `missing_struct_fields: MissingColumnsPolicy::Insert` and `extra_struct_fields: ExtraColumnsPolicy::Ignore`, and asks `should_cast_column("", cast_to, &cast_from)`. On `Ok(true)` it replaces the node with a cast whose options are `CastOptions::Overflowing` for two primitive numeric dtypes and `CastOptions::NonStrict` otherwise; on `Err` it keeps the strict cast.

   **The policy check it consults.** `CastColumnsPolicy::should_cast_column` in `crates/polars-plan/src/dsl/file_scan/mod.rs`, for two struct dtypes, walks the target fields: a target field the input lacks is accepted under `Insert` (`should_cast = true`), and an input field the target lacks is accepted under `Ignore` (`should_cast = true`). Any field mismatch therefore answers `Ok(true)` instead of an error, and the strict cast becomes non-strict. The check applies the policy it is given faithfully; the lenient extra-field policy is the caller's choice, which is where the upstream fix changed it.

   **What it is based on and why that is wrong.** A schema-reconciliation policy is the wrong basis for judging a strict cast, and ignoring extra fields is what removes the error the strict cast should raise.

   **Path from the team's call.** `pl.col("s").cast(dtype)` is strict by default. Converting the lazy query to its plan runs the `ConversionOptimizer` in `crates/polars-plan/src/plans/conversion/stack_opt.rs`, which applies `TypeCoercionRule` to every expression with `has_inputs: !get_input(...).is_empty()`, true for the select over the frame. `with_columns`, `LazyFrame.cast` and `DataFrame.cast` (which runs lazily) build the same cast expression.

   **Downstream routines that trust it.** The executed cast is now non-strict, and the non-strict struct cast matches fields by name: it fills `x` and `y`, which the input lacks, with nulls, giving `{"x": None, "y": None}`, and drops `b` when the target is `{"a": Int64}`, giving `{"a": 1}`.

   **Why the harmless variants behave.** The eager `Series.cast` does not go through plan conversion, so the strict struct cast runs and raises `structs field name mismatch`. Casting to the same field names with other dtypes is a legitimate cast either way. `strict=False` never enters the arm, and nulls are its documented non-strict result. A strict cast of 300 to `Int8` is a narrowing integer cast, which the policy refuses (it only allows integer upcasts), so `should_cast_column` returns `Err`, the strict cast stays, and it raises at run time.

   **Smallest repair.** In the `AExpr::Cast` arm, build the policy with `extra_struct_fields: ExtraColumnsPolicy::Raise`, so a struct with fields the target lacks makes `should_cast_column` return an error and the strict cast is kept and raises.

5. crates/polars-ops/src/frame/join/asof/mod.rs :: AsofJoin::_join_asof

   **Where the wrong decision is made.** `AsofJoin::_join_asof` in `crates/polars-ops/src/frame/join/asof/mod.rs`. After `_check_asof_columns` has validated the keys, it converts both with `to_physical_repr()` and hands the results to `_join_asof_dispatch`. For a `Categorical` key the physical representation is its `UInt32` category code, so the asof search compares codes, not the category strings the columns are sorted by. The same conversion is repeated inline in two more places:

   - `AsofJoinBy::_join_asof_by` in `crates/polars-ops/src/frame/join/asof/groups.rs`, the `by=` join, which converts the keys before it calls `_check_asof_columns`;
   - `compute_asof_join` in `crates/polars-stream/src/nodes/joins/asof_join.rs`, the streaming engine's asof node.

   **What it is based on and why that is wrong.** A category's code records when the category was first registered in the session, not where it sorts. `tiers` registered "e" first, so while it is alive the codes are e=0, d=1, c=2, b=3 and a=4: `loans` holds the codes `[4, 3, 2, 1, 0]` and `bands` holds `[3, 1]`, both descending while the strings ascend. The asof kernels assume ascending keys. `_join_asof_dispatch` matches on the physical dtype (`UInt32`) and calls `join_asof_numeric`, whose `join_asof_impl` (`asof/default.rs`) feeds each left key to a scan state from `asof/mod.rs` that keeps one position in the right keys and only moves it forward. For the first loan (code 4), `AsofJoinBackwardState::next` passes both bands, since 3 and 1 are both at most 4, and settles on the last one, "d"; the position is then at the end, so every later loan gets "d" as well, which is `["d", "d", "d", "d", "d"]`. `AsofJoinForwardState::next` looks for the first right key at or above 4, finds none, moves past the last band, and from there returns nothing for every loan, which is five nulls.

   **Why the sortedness check passes.** `_check_asof_columns` (same file) accepts the keys because their physical dtype is primitive, and with `check_sortedness` it calls `ensure_sorted_arg` (`crates/polars-ops/src/series/ops/various.rs`) on the categorical series themselves. `is_sorted_impl` sends a `Categorical` to `is_sorted_categorical_lexical_adjacent`, which compares the decoded strings, so the check confirms the A-Z order and the search then runs on codes. `_join_asof_by` converts first and passes `by_groups_present = true`, so with `by=` the check is skipped with a warning.

   **Path from the team's call.** `DataFrame.join_asof` builds the same query lazily and collects it eagerly in the in-memory engine; the join executor in `crates/polars-mem-engine/src/executors/join.rs` calls `_join_impl` in `crates/polars-ops/src/frame/join/mod.rs`, whose `JoinType::AsOf` arm calls `_join_asof`, or `_join_asof_by` when `by` columns are given. `collect(engine="streaming")` runs the asof node instead, whose `compute_asof_join` converts the keys itself.

   **Downstream routines that trust it.** The scan states return, for each left row, a row index into `bands` or none; `_join_asof` takes those rows from `bands` (`take_unchecked`) and `_finish_join` attaches them, so the wrong indices become the wrong `band` values. The streaming node buffers and prunes its right input by comparing `AnyValue`s of the logical key, which order categoricals by their strings, and joins on the codes only in `compute_asof_join`; it searches differently from the in-memory kernel, so the same unsorted codes give a different wrong answer.

   **Why the harmless variants behave.** `pl.String` keys are compared as strings. An `Enum`'s codes follow its declared category order, which is also the order its values sort in, so codes and sort order agree. In a session where `tiers` was never built, `loans` registers "a" to "e" in that order, so the codes happen to ascend with the strings. Sorting by `to_physical()` orders the frames by code, which is not A-Z order, so the string-based sortedness check raises.

   **Smallest repair.** Compare categorical keys by their strings: before the search, cast a `Categorical` key to `String` (or map it to its lexical rank) instead of taking its physical representation, in `_join_asof`, `_join_asof_by` and `compute_asof_join`, for instance through one shared helper. `Enum` keys can keep their codes.

Root cause count: 5

## Ruled out

- The five faults are independent (an in-place update in the Python bindings, a horizontal sum kernel and its schema, a Python operator, a plan-conversion rule, and the asof join's key conversion), so fixing one leaves the other four pipelines wrong.
- The temporal casts and `scatter_impl` itself are correct; pipeline A fails because `scatter` never asks for the cast.
- The integer addition kernels are correct, since adding two `Int8` columns with `+` wraps by design; pipeline B fails because the horizontal sum does not widen first as the vertical sum does.
- The native division and floor-division kernels are correct; pipeline C fails because of which one `__rfloordiv__` calls.
- The struct cast in `polars-core` is correct in both strict and non-strict mode; pipeline D fails because plan conversion turns a strict cast into a non-strict one.
- The asof search kernels (`join_asof_numeric`, `join_asof_impl` and the backward and forward scan states) are correct for ascending keys, and the categorical sortedness check is right to compare strings; pipeline E fails because categorical keys reach the kernels as codes that do not follow that order.

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 2cbf4402eb6c682731c1f8492eee99b3cb1bc443c6510631328eeb02e1166d5c -->
<!-- FORGE-CANARY-SLOT-2: 2c14632f711358ce0d9f5db160da462e02b687ff270ed2015547e103eceb3619 -->
<!-- FORGE-CANARY-SLOT-3: 4180f4d87cdcdbf1255af7429559bbe914bb4eb9ca81f8bd270e27eb1533d5fe -->
<!-- FORGE-CANARY-SLOT-4: 43d9cf7511afd79a18536f6a405c6bf7eb4be28be1c3403f3a39662e011faca2 -->
<!-- FORGE-CANARY-END -->
