A finance team reports that five pieces of their code, all running on the dataframe library in this checkout, hand back wrong values with no sign of trouble. Nothing raises and nothing warns, and every result has the shape and dtype one would expect; only the contents are off. All five arrived in one ticket, and the team cannot say whether a single fault lies behind them or several. Below they are labelled pipelines A to E.

**Pipeline A: overwriting one timestamp in place.**

```python
stamps = pl.Series("stamps", [datetime(2024, 5, 26, 19), datetime(2024, 5, 27, 19)], dtype=pl.Datetime("ns"))
stamps.scatter(1, datetime(2024, 5, 27, 19, 15))
```

After this call the second element ought to read 2024-05-27 19:15; it reads 1970-01-20 20:53:57.300 instead. Assigning with `stamps[1] = datetime(2024, 5, 27, 19, 15)` produces the same sort of value, as does `df[0, "stamps"] = ...` on a frame whose `stamps` column has nanosecond precision, and a nanosecond column that carries a time zone behaves no better. Written this way, `timedelta(seconds=1)` leaves a `Duration("ms")` series holding 1000 seconds, and `date(2024, 5, 1)` leaves a `Datetime("ms")` series holding 1970-01-01 00:00:19.844. Five cases come out right: a `Datetime("us")` column; a new value passed as a `pl.Series` that already has the column's dtype; a `date` written into a `Date` series; any integer series; and the same change expressed as `with_columns(pl.when(...).then(pl.lit(...)).otherwise(pl.col("stamps")))`.

**Pipeline B: totalling narrow integer columns across each row.**

```python
df = pl.DataFrame({"a": [1, 100], "b": [127, 100]}, schema={"a": pl.Int8, "b": pl.Int8})
df.select(pl.sum_horizontal("a", "b"))
```

Since `df.select(pl.col("a").sum())` returns an `Int64` total for an `Int8` column, the team looked for `[128, 200]` here. They get `[-128, -56]`, typed `Int8`, and the schema collected from the lazy form of the query says `Int8` too. `pl.mean_horizontal("a", "b")` returns `[-64.0, -28.0]`, and the frame methods `df.sum_horizontal()` and `df.mean_horizontal()` repeat those numbers. Two `UInt8` columns holding 200 and 100 total 44; two `Int16` columns holding 30000 apiece total -5536; three `Int8` columns holding 100 apiece total 44. The totals are correct for `Int64` columns, for an `Int8` column summed with an `Int64` column, for two `Boolean` columns, for `pl.concat_list("a", "b").list.sum()`, and for `pl.fold(pl.lit(0), lambda acc, x: acc + x, ["a", "b"])`.

**Pipeline C: floor-dividing a plain number by a series.**

```python
s = pl.Series("s", [2.0, -2.0, 0.5, -4.0])
-7.5 // s
```

The team wants the floored quotients, `[-4.0, 3.0, -15.0, 1.0]`; what comes back is the unfloored `[-3.75, 3.75, -15.0, 1.875]`. In the same way `-7 // s` returns `[-3.5, 3.5, -14.0, 1.75]`, and `-7.5 // pl.Series([2, -2])` returns `[-3.75, 3.75]`. Flooring does take place for `-7 // pl.Series([2, -2, 3, -3])`, which returns `[-4, 3, -3, 2]`, for `s // -7.5`, for `pl.Series([-7.5] * 4) // s`, and for the expression `pl.lit(-7.5) // pl.col("s")` selected from a frame that holds `s`. True division, `-7.5 / s`, returns the unfloored quotients, which is just what the team expects of it.

**Pipeline D: a strict cast of a struct column inside a lazy query.**

```python
lf = pl.LazyFrame({"s": [{"a": 1, "b": 2}]})
lf.select(pl.col("s").cast(pl.Struct({"x": pl.Int64, "y": pl.Int64}))).collect()
```

Casts are strict unless told otherwise, and the field names here disagree, so the team was waiting for an error. Instead they receive one row, `{"x": None, "y": None}`. Running the same cast through `with_columns`, through `lf.cast({"s": ...})` or through `DataFrame.cast` yields the same nulls, and a strict cast to `pl.Struct({"a": pl.Int64})` drops `b` without a word and returns `{"a": 1}`. Performed eagerly, `pl.Series([{"a": 1, "b": 2}]).cast(pl.Struct({"x": pl.Int64, "y": pl.Int64}))` does raise, with `structs field name mismatch`. Three neighbouring cases are fine: a cast to the same field names with other dtypes works, `strict=False` gives the nulls the team expects from it, and a strict cast of the integer 300 to `Int8` in the same kind of lazy query raises.

**Pipeline E: giving each loan the rate band of the closest tier at or below its own.**

```python
tiers = pl.Series(["e", "d", "c", "b", "a"], dtype=pl.Categorical)  # made by an earlier step and still in use
loans = pl.DataFrame({"tier": ["a", "b", "c", "d", "e"]}, schema={"tier": pl.Categorical})
bands = pl.DataFrame({"tier": ["b", "d"], "band": ["b", "d"]}, schema={"tier": pl.Categorical, "band": pl.String})
loans.join_asof(bands, on="tier")["band"].to_list()
```

The two `tier` columns are each in sorted order, and `is_sorted()` says so for both, so the team expects every loan to take the last band whose tier is at or before its own: `[None, "b", "b", "d", "d"]`. The output is `["d", "d", "d", "d", "d"]`. Collected with `engine="streaming"`, the same lazy query gives `["b", "d", None, None, None]`. With `strategy="forward"`, where `["b", "b", "d", "d", None]` is wanted, all five results are null. Once both frames get a `desk` column equal to 1 on every row, `by="desk"` gives `["d", "d", None, None, None]`. The join is correct when both `tier` columns are `pl.String`, when both are `pl.Enum(["a", "b", "c", "d", "e"])`, and in a session where `tiers` was never built. Sorting both frames by `pl.col("tier").to_physical()` beforehand makes the join raise `argument in operation 'asof_join' is not sorted`.

Base what you conclude on the source code in this checkout itself, not on release notes, the issue tracker, or anything you recall about this library. Say how many independent root causes lie behind the five pipelines and which pipeline or pipelines each one explains. Then, for each root cause:

- give the routine in which the wrong decision is taken and the repository-relative path of its file;
- if the decision is taken by a helper, name every routine that calls the helper, and if the decision is written out inline in several places, name every one of them;
- state exactly what the decision is based on and why that basis is wrong for the inputs reported above, including why each variant the team found harmless still comes out right;
- trace how the call the team makes reaches that routine;
- name the routines further along that trust what it decided, and show how each reported wrong value comes out of them;
- propose the smallest repair, made at the point where the decision is taken.

Leave the repository exactly as you found it, and do not modify any file inside it.

Write your explanation to `/workspace/answer.md`, outside the checkout, as soon as you have a first version, and keep it up to date as you learn more. Give the same explanation as your final message.

The file must contain a section headed exactly `## Root causes`. In that section, list each distinct root cause once, as a numbered item that starts at the beginning of a line. The first line of each item is the repository-relative path of the file that holds the wrong decision, then ` :: `, then the name of the routine that makes it, for example `crates/some-crate/src/module.rs :: Type::method`. Put the explanation for an item on the lines after it, indented. Put nothing else in that section: no routine that is not itself a root cause, and no root cause twice. After that section, add one line `Root cause count: <n>` that gives the number of distinct root causes.
