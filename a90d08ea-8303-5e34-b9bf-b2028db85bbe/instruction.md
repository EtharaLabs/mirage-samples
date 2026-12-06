An analytics group works with the dataframe library whose source is checked out at `/workspace/pola-rs__polars`, and they have sent in one report that covers four lazy queries. All four finish without raising anything and without a word in any log, and all four hand back data; the data is simply not correct. The group cannot say whether a single fault sits behind all of them or several.

**Report 1: keeping the rows where `a` is missing**

```python
frame = pl.LazyFrame({"a": [1, None, 4]})
result = frame.filter(
    pl.col("a").is_null() & ~pl.col("a").is_in([1], nulls_equal=True)
).collect()
```

Their reasoning: once `nulls_equal=True` is given, a missing value is compared like any other value and is not among the members of `[1]`, so the negated membership should let it through, and the one row whose `a` is missing should come back. Instead `result` contains no rows.

- Computing the very same mask through `with_columns` produces `[False, True, False]`.
- No rows come back either when the eager `DataFrame.filter` is used instead, when the query runs on the streaming engine, when the order of the two conditions is reversed, or when each condition gets its own `filter` call, one chained after the other.
- Collecting with `optimizations=pl.QueryOptFlags.none()` brings the missing row back.
- Filtering on the negated membership by itself keeps `[None, 4]`.
- Combining the two conditions with `|` gives the expected output.
- Putting `ne_missing(1)` where the negated membership was keeps the missing row.
- When `nulls_equal=False` is passed, or when the searched list itself contains `None`, the output is empty, and the group agrees that empty is right for those two cases.

**Report 2: a 0/1 indicator taken after a sort**

```python
frame = pl.LazyFrame({"x": [5, 1, 4, 2, 3]}).sort("x")
flags = frame.select(pl.when(pl.col("x") > 1).then(1).otherwise(0)).collect()
```

What should arrive is `[0, 1, 1, 1, 1]`. What arrives is `[1, 0, 1, 1, 1]`, an indicator that follows the order of the input before it was sorted.

- A running total of that indicator, `.cum_sum()`, gives `[1, 1, 2, 3, 4]`.
- When `then` and `otherwise` produce string labels instead, the labels are out of order in the same way.
- The streaming engine produces the same wrong order.
- The order is correct in each of the following cases: collecting with `QueryOptFlags.none()`; working on an eager `DataFrame`; giving the `then` branch a column such as `pl.col("x")`; selecting only the comparison `pl.col("x") > 1`; writing `with_columns` where the query has `select`; selecting `x` alongside the indicator; and applying `.head(3)` after the `select`.

**Report 3: a left join on an inequality**

```python
lhs = pl.LazyFrame({"x": [1, 2], "k": [9, 8]})
rhs = pl.LazyFrame({"y": [0, 5], "k": [5, 7]})
joined = lhs.join_where(rhs, pl.col("x") >= pl.col("y"), how="left")
```

The only right-hand row that either left-hand row matches is the one where `y = 0`, so `k_right` ought to be 5 on both rows.

- `joined.select("x", "k_right").collect()` reports `k_right` as `[0, 0]`, which are in fact the `y` values.
- `joined.select("k", "k_right").collect()` comes back with two columns called `k` and `y`, and no `k_right` at all.
- `joined.select("x").collect()` comes back with two columns, `x` and `y`.
- Under `engine="in-memory"`, `select("x", "k_right")` is correct, but `select("x")` still carries the surplus `y` column.
- The results are correct for `joined.collect()` with nothing selected, for `select("x", "y", "k_right")`, for the same query written with `how="inner"`, and for anything collected with `QueryOptFlags.none()`.

**Report 4: SQL over a literal `VALUES` list**

```python
ordered = pl.SQLContext().execute("VALUES (3, 'c'), (1, 'a'), (2, 'b') ORDER BY 1", eager=True)
```

Nothing gets sorted: the rows appear exactly in the order they were typed, `(3, 'c'), (1, 'a'), (2, 'b')`.

- `ORDER BY column_1 DESC` is disregarded in the same way.
- `ORDER BY 1 LIMIT 2` yields just the first two rows in their typed order, so the limit takes effect while the ordering does not.
- `LIMIT 2 OFFSET 1` returns the expected rows.
- `pl.sql` produces the same output, and `QueryOptFlags.none()` makes no difference.
- Sorting does happen when the rows are wrapped in a subquery, `SELECT * FROM (VALUES ...) AS v ORDER BY 1`, when the list is placed in parentheses, `(VALUES ...) ORDER BY 1`, and when two `VALUES` lists are combined with `UNION ALL ... ORDER BY 1`.

**What the group needs from you**

Base every conclusion on the source code present in this checkout, not on release notes, the issue tracker, or anything you remember about this library. Start by stating how many separate root causes lie behind the four reports and which report or reports each cause accounts for. Then, cause by cause:

1. Identify the routine in which the faulty decision is taken and give the repository-relative path of its file. If a helper makes that decision, name every routine that invokes the helper; if the same decision is written out inline in more than one place, name each of those places.
2. Say exactly what information the decision relies on and why that makes it wrong for the inputs reported here, and account for every variant the group found to behave correctly.
3. Follow the chain of calls from what the group's code invokes down to that routine.
4. Name the downstream routines that rely on the decision, and show how each wrong result reported above emerges from them.
5. Propose the smallest change that fixes the decision at the place where it is made.

The checkout has to stay exactly as you found it: do not modify any file inside it.

Write your explanation to `/workspace/answer.md`, outside the checkout, as soon as you have a first version, and keep it up to date as you learn more. Give the same explanation as your final message.

The file must contain a section headed exactly `## Root causes`. In that section, list each distinct root cause once, as a numbered item that starts at the beginning of a line. The first line of each item is the repository-relative path of the file that holds the wrong decision, then ` :: `, then the name of the routine that makes it, for example `crates/some-crate/src/module.rs :: Type::method`. Put the explanation for an item on the lines after it, indented. Put nothing else in that section: no routine that is not itself a root cause, and no root cause twice. After that section, add one line `Root cause count: <n>` that gives the number of distinct root causes.
