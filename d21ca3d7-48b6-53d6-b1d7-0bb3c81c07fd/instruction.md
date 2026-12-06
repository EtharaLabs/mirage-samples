Four pipelines owned by a reporting team, all running on the dataframe library checked out in `pandas-dev__pandas`, have been rolled into one ticket. None of them fails loudly: no exception is raised and no warning is printed anywhere, and each pipeline hands back frames and numbers that turn out to be wrong. The team cannot say whether a single cause sits behind all four or several.

**Pipeline A: ranking tiers in a report.** The report is assembled like this:

```python
tier_order = pd.CategoricalDtype(["gold", "silver", "bronze"], ordered=True)
mi = pd.MultiIndex.from_product(
    [["bronze", "gold", "silver"], [1, 2]], names=["tier", "quarter"]
)
sales = pd.DataFrame({"revenue": [10, 11, 20, 21, 30, 31]}, index=mi)
sales.index = sales.index.set_levels(
    sales.index.levels[0].astype(tier_order), level="tier"
)
```

What the team wants from `sales.sort_index()` is the tiers in the order gold, silver, bronze. What they get is the starting row order, untouched: bronze, bronze, gold, gold, silver, silver. Calling `sales.sort_index(level="tier")` leaves that order untouched too. With `sales.sort_index(ascending=False)` the tiers arrive as silver, gold, bronze, which is merely the alphabetical sequence turned around, when bronze, silver, gold was wanted. Asked whether it is already in ascending order, `sales.index` replies `True`. Switching to an unordered version of the dtype changes nothing. Several close relatives do come out right: the identical rows starting from some other order (the gold rows placed first, say, or every row reversed); a frame whose two-level index comes from `set_index(["tier", "quarter"])` applied to a column of this dtype; a single-level index of this dtype; and `reset_index().sort_values(["tier", "quarter"])`.

**Pipeline B: reshaping regional counts from wide to long.**

```python
by_region = pd.DataFrame(
    {"units": [5, 7, 9], "returns": [1, 0, 2]},
    index=pd.Index(["north", np.nan, "south"], name="region"),
)
stacked = by_region.stack()
```

Printing `list(stacked.index)` shows the entries `(nan, "units")` and `(nan, "returns")` plainly. Even so, `KeyError` comes out of `stacked.loc[(np.nan, "units")]`, out of the same lookup written with `None`, and out of `stacked.xs(np.nan, level="region")`. Membership is off as well: in the boolean mask returned by `stacked.index.isin([(np.nan, "units"), ("south", "units")])`, the south row is the only `True`. Other access is fine, since `stacked.loc[("north", "units")]` returns 5 and `stacked.groupby(level="region", dropna=False).sum()` reports the correct total of 7 for the missing region. Stacking the three regions out of a column level breaks in the same way. Take a frame with a single row labelled `"w1"` and columns `pd.MultiIndex.from_arrays([["units"] * 3, ["north", np.nan, "south"]], names=[None, "region"])`, apply `stack(level="region")`, and `.loc[("w1", np.nan), "units"]` on the result fails just like the lookups above. Three other routes to a long table do let the missing region be found: building the identical index directly with `pd.MultiIndex.from_tuples`; giving the wide frame a two-level index of region and year before it is stacked; and producing the long form with `reset_index().melt(...)` followed by `set_index`.

**Pipeline C: per-store ratios, with NaN and missing values distinguished.**

```python
pd.set_option("future.distinguish_nan_and_na", True)
numer = pd.Series([0.0, 0.0, 3.0, 0.0, 2.0], dtype="Float64")
denom = pd.Series([0.0, 0.0, 1.0, 0.0, 1.0], dtype="Float64")
stores = pd.DataFrame({"store": ["a", "a", "b", "c", "c"], "ratio": numer / denom})
```

After the division `ratio` reads `[nan, nan, 3.0, nan, 2.0]`, and every `nan` in it is a genuine not-a-number, not a missing entry. Grouping by store then goes astray. For store a, `stores.groupby("store")["ratio"].max()` reports `-inf`, and `min()` reports `inf`. The cumulative forms fare no better: `cummax()` yields `[-inf, -inf, 3.0, -inf, 2.0]`, and `cummin()` has `inf` exactly where `cummax()` has `-inf`. Store c gets not-a-number from `sum()`, `mean()` and `first()`, yet 2.0 from both `max()` and `min()`. That `-inf` is reproduced by `max(skipna=False)`, by `resample("2D").max()` on a daily index, and by `groupby(...).max()` on a `float64[pyarrow]` column containing not-a-number values. None of the following produces any infinity: a plain `float64` column; running with the option off; reducing the same values without any grouping; `rolling(2).max()`; and `mean`, `sum` or `first`.

**Pipeline D: writing to a column label that occurs twice.**

```python
inventory = pd.DataFrame([[1, 2], [3, 4], [5, 6]], columns=["qty", "qty"])
inventory["qty"] = pd.array([10, 20, 30], dtype="Int64")
inventory.iloc[0, 0] = 99
```

The last line writes to the first column only, yet afterwards the first row reads 99 in both `qty` columns. The coupling is not confined to that statement: `inventory.iloc[0, 1] += 1` and `inventory.iloc[:, 0] = inventory.iloc[:, 0] * 2` each alter both columns as well. Assigning a `"string"` array or a `pd.Categorical` in place of the `Int64` array produces the same coupling, and so does a frame with two-level columns `("qty", "a")` and `("qty", "b")` written through the key `"qty"`. On a frame whose columns are `pd.DatetimeIndex(["2024-01-31", "2024-02-29", "2025-01-31"])`, an `Int64` array assigned through the key `"2024"` links the two 2024 columns in just this way, whereas a NumPy array or the scalar 7 assigned through that key raises `ValueError: Got 2 positions but value has 1 columns.` Nothing is shared between the two `qty` columns when the assigned value is a NumPy array, an `Int64` `pd.Series` or a timezone-aware datetime array; nor do two differently named columns affect each other when the same `Int64` array is assigned to each in two separate statements.

**What the team needs.** Ground the explanation in the source code of this checkout, not in release notes, the issue tracker or your memory of the library. Say how many distinct root causes lie behind the four pipelines and which pipeline or pipelines each of them accounts for. Then, for each root cause:

- give the routine in which the wrong decision is taken and the repository-relative path of its file; where a helper takes the decision, also list every routine that calls that helper, and where the same decision is written out inline in more than one place, name each of those places;
- state precisely what the decision rests on and why it is wrong for the inputs reported here, and account for why each variant the team found harmless comes out right;
- follow the chain of calls from the call the team makes down to that routine;
- name the routines further downstream that rely on the decision, and show how each reported wrong result emerges from them;
- propose the smallest repair, made where the decision is taken.

The checkout must end up exactly as you found it: make no change to any file inside it.

Write your explanation to `/workspace/answer.md`, outside the checkout, as soon as you have a first version, and keep it up to date as you learn more. Give the same explanation as your final message.

The file must contain a section headed exactly `## Root causes`. In that section, list each distinct root cause once, as a numbered item that starts at the beginning of a line. The first line of each item is the repository-relative path of the file that holds the wrong decision, then ` :: `, then the name of the routine that makes it, for example `pkg/module.py :: Class.method`. Put the explanation for an item on the lines after it, indented. Put nothing else in that section: no routine that is not itself a root cause, and no root cause twice. After that section, add one line `Root cause count: <n>` that gives the number of distinct root causes.
