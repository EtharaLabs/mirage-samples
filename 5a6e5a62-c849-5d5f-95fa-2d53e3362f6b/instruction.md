The `pola-rs__polars` checkout contains the dataframe library that a data team builds its pipelines on. Five of those pipelines produce wrong figures, and the team has reported all five together. Nothing raises an exception and nothing appears in any log: the columns look right when printed, and only the summaries derived from them come out wrong. Whether a single defect or several lie behind the five, the team cannot say.

**A. Fetching keys by position.** The team keeps a column of integer keys in ascending order, with the missing keys at the front. Alongside it is a column of row positions into those keys, typed `UInt32`, which an earlier step that matched two tables produced; the positions are in ascending order too, but their missing entries sit at the back. Every record's key is fetched with `keys[positions]`. Taking keys `[None, 1, 2]` and positions `[0, 1, None]`, the fetched keys come out as `[None, 1, None]`, and on that result:

- `max()` returns `None`, and so does `min()`;
- `n_unique()` returns 3;
- `unique()` lists the missing value twice;
- `sort()` returns the column with its order unchanged;
- when a table is grouped by the fetched keys, the row whose key is 1 lands in the missing-key group, and a second group for the missing key shows up.

Holding the same positions as `Int64` gives right answers throughout, and so does any input in which only one of the two columns has missing entries.

**B. A rolling `first()` over windows that can be empty.**

```python
frame = pl.DataFrame({"t": [0, 1, 3, 4], "v": [1, 2, 3, 4]}).sort("v")
firsts = (
    frame.rolling("t", period="1i", offset="0i")
    .agg(pl.col("v").first())["v"]
)
```

No row falls in the windows for `t = 1` and `t = 4`, so `firsts` equals `[2, None, 4, None]`. Its `max()` is `None` where 4 is right, its `n_unique()` is 4 where 3 is right, and a table grouped by `firsts` shows two rows under key 4 but only one under the missing key. Putting `min()` where `first()` is fails in the same way; putting `max()` or `last()` there gives correct results.

**C. A slice of every rolling window.**

```python
frame = pl.DataFrame({"t": range(5), "v": range(1, 6)}).sort("v")
picked = frame.rolling("t", period="3i").agg(
    pl.col("v").slice(pl.col("t").last() % 2, 1).first()
)["v"]
```

`picked` holds `[1, 2, 1, 3, 3]`. Calling `sort()` on it returns `[1, 2, 1, 3, 3]` untouched, `n_unique()` reports 4 although only 3 distinct values occur, and grouping a table by `picked` splits key 1 into two separate groups. A fixed offset, for instance `slice(1, 1)`, gives correct results, and so does `last()` in the place of `first()`.

**D. Aggregating a constant column.**

```python
frame = pl.DataFrame(
    {"g": [1, 2, 3, 4], "keep": [True, False, True, False]}
).with_columns(v=pl.lit(5))
consts = frame.group_by("g", maintain_order=True).agg(
    pl.col("v").filter("keep").first()
)["v"]
```

The result, `consts`, is `[5, None, 5, None]`. Its `max()` is `None` where 5 is right, its `n_unique()` is 4 where 2 is right, and grouping a table by `consts` yields two groups that both carry the label 5 and none for the missing key. Aggregating with `min`, `mean` or `last` in place of `first` fails in exactly the same way. When `v` is an ordinary column holding the same values, every result is right.

**E. Matching two frames on a float key.**

```python
nan = float("nan")
lhs = pl.DataFrame({"k": [1.0, 2.0, nan], "id": [1, 2, 3]})
rhs = pl.DataFrame({"k": [nan, 2.0], "rid": [10, 11]})
matched = lhs.sort("k").join(rhs, on="k")
```

`matched` contains a single row, the one for key `2.0`: the row whose key is NaN is paired with nothing, and with `how="left"` that row is kept but its `rid` is missing. The team expects NaN to pair with NaN, and that is what happens when `lhs` is not sorted first: both rows come back. With `lhs` sorted, the result is also as expected when the keys are integers, when either key column contains a missing value, and when `rhs` has more rows than `lhs`.

Rely on the source in this checkout alone; do not go by release notes, the issue tracker, or what you remember of the library. State the number of distinct root causes and, for each one, the pipeline or pipelines it accounts for. Then, for every root cause:

- give the routine in which the wrong decision is taken, with its file path relative to the repository root; if a helper takes the decision, list every routine that calls that helper, and if the decision is written out inline in more than one routine, name each of those routines;
- explain exactly what the decision rests on and why that is wrong for the inputs reported here, including why each variant the team found harmless comes out right;
- trace how the call the team makes reaches that routine;
- name the routines further downstream that rely on the decision, and show how each wrong answer reported above arises in them;
- propose the smallest change that repairs it, made at the place where the decision is taken.

Do not modify any file in the repository; leave it exactly as you found it.

Write your explanation to `/workspace/answer.md`, outside the checkout, as soon as you have a first version, and keep it up to date as you learn more. Give the same explanation as your final message.

The file must contain a section headed exactly `## Root causes`. In that section, list each distinct root cause once, as a numbered item that starts at the beginning of a line. The first line of each item is the repository-relative path of the file that holds the wrong decision, then ` :: `, then the name of the routine that makes it, for example `crates/some-crate/src/module.rs :: Type::method`. Put the explanation for an item on the lines after it, indented. Put nothing else in that section: no routine that is not itself a root cause, and no root cause twice. After that section, add one line `Root cause count: <n>` that gives the number of distinct root causes.
