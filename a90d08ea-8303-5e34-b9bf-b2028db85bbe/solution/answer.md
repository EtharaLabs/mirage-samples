# Four quietly wrong polars lazy queries traced to four independent root causes: the filter-constraint model, the order simplifier, projection pushdown on joins, and the SQL VALUES translation

The four reported queries are explained by four separate faults in four different parts of the polars query engine, not by one shared bug, and repairing any one of them leaves the other three queries wrong because none of the four code paths reaches another's routine. Query A comes from the expression-level filter rewrite: classify_negation records the haystack of a negated is_in as disallowed values without looking at nulls_equal, and ColumnConstraints::resolve_deferred then declares a column that must be missing and is also value-constrained impossible, so the filter becomes false and is replaced by an empty scan. Query B comes from the optimizer pass that removes row orders nobody observes: the BinaryExpr/Ternary arm of ExprOrderSimplifier::rec reads the accumulated orders of the two branches before it adds the predicate, so a when/then/otherwise with literal branches reports no observable order and the sort beneath it is removed. Query C comes from projection pushdown together with the planned join schema: the join arm of ProjectionPushdownVisitor::pushdown switches key coalescing on for any inner or left join whose right keys are not projected, including the inequality join a left join_where becomes, so the planned schema drops the right operand y while the inequality join still emits it and every step planned against that schema reads the wrong columns. Query D comes from the SQL front end: the VALUES arm of SQLContext::process_query builds the rows and never applies the query's ORDER BY, while the SELECT, parenthesized-query and set-operation arms do. The first three are optimizer decisions, which is why QueryOptFlags.none() repairs queries A, B and C; query D is a translation fault that no optimizer setting changes.

## Root causes

1. crates/polars-plan/src/plans/aexpr/filter_constraint.rs :: classify_negation

   **Where the decision is made.** `crates/polars-plan/src/plans/aexpr/filter_constraint.rs` holds the filter-constraint model. For each conjunct of an `AND` chain it folds what the conjunct says about a column into that column's `ColumnConstraints` (lower and upper bounds, the values excluded by `!=`, the `is_in` set `allowed`, the negated-`is_in` set `disallowed`, a required `nullability`, and an `unsat` flag) and then decides whether the chain can hold at all. Two routines in that file reach the wrong verdict together:

   - `classify_negation` is the arm for a `!` around `is_in`. It matches `IRFunctionExpr::Boolean(IRBooleanFunction::IsIn { .. })` and never looks at the `nulls_equal` field. When the needle is a plain column (`as_column`) and the haystack is a literal without nulls (`as_value_set`), it stores the haystack through `ColumnConstraints::add_disallowed` and keeps the conjunct itself as `Opaque`.
   - `ColumnConstraints::resolve_deferred` opens with `if self.nullability == Nullability::Null && self.has_value_constraint() { self.unsat = true; return; }`, and `has_value_constraint()` is `drops_nulls() || !self.disallowed.is_empty()`, so the negated membership counts as a value constraint. The check presumes that every value constraint discards missing values. That holds for bounds, `!=` and `is_in`, and for `!is_in` only when `nulls_equal` is off. `drops_nulls()` itself leaves `!is_in` out, because with `nulls_equal` it keeps missing values, yet `has_value_constraint()` puts it back for exactly the check where that matters.

   **Why it is wrong for query A.** Under `nulls_equal=True` a missing value is compared as a value, so it is not a member of the null-free haystack `[1]`: `is_in` is false (not missing) and `~is_in` is true, so the missing row satisfies both conjuncts. The model instead records `nullability == Null` from `is_null()` (in `classify_null`, through `require_nullability`) and `disallowed == {1}` from the negation, and `resolve_deferred` then marks the column impossible.

   **Callers of the helper.** `resolve_deferred` is a helper with a single caller, `model_and_chain` in the same file. In its third stage that routine runs it on every column's constraints (`constraints.values_mut().any(|cc| { cc.resolve_deferred(); cc.unsat })`), and it runs it once more on the unpropagated copy. `model_and_chain` is itself called by `merge_filter_constraints` and by `and_chain_bounds`.

   **Path from the team's call.** `LazyFrame.filter` puts an `IR::Filter` into the plan; so does `DataFrame.filter`, which runs `self.lazy().filter(...)` and collects eagerly. `optimize` in `crates/polars-plan/src/plans/optimizer/mod.rs` registers, under `opt_flags.simplify_expr()`, `FilterConstraintRule` (`crates/polars-plan/src/plans/optimizer/filter_constraint.rs`) and immediately after it `SimplifyBooleanRule`. `FilterConstraintRule::optimize_plan` matches `IR::Filter` only and calls `merge_filter_constraints(predicate, schema, maintain_errors, ...)`, which calls `model_and_chain`. `model_and_chain` walks the `AND` chain with `MintermIter` and classifies each conjunct with `classify_into_constraints`, whose `IRBooleanFunction::Not` arm calls `classify_negation`; the `is_null` conjunct goes to `classify_null`.

   **What trusts the verdict.** Seeing `unsat`, `merge_filter_constraints` returns `Literal(false)` unless the predicate has to keep its errors (`ExprPushdownGroup::blocks_pushdown(maintain_errors)`), which is not the case for a test on a column. `FilterConstraintRule::optimize_plan` writes that predicate into the filter, and `SimplifyBooleanRule::optimize_plan` replaces a filter whose predicate is the literal `false` with an empty `IR::DataFrameScan` (`DataFrame::empty_with_schema`). The mask is never evaluated and the query returns no rows. The model's other users inherit the same verdict: `and_chain_bounds` feeds `key_intervals` in `crates/polars-plan/src/plans/optimizer/predicate_pushdown/join/asof.rs`, which skips an `unsat` branch, and `predicate_selectivity` in `crates/polars-plan/src/plans/stats/node.rs` estimates zero rows for it.

   **Why the variants behave as they do.**

   - The mask computed with `with_columns` is right because the rule rewrites `IR::Filter` predicates only; the expression itself is evaluated correctly.
   - `QueryOptFlags.none()` turns `simplify_expr` off, so neither rule is registered.
   - The eager `DataFrame.filter`, the streaming engine, the swapped conditions and the two chained filters are all wrong because each reaches the same optimized plan: eager filtering goes through the lazy optimizer, the streaming engine runs the optimized plan, `resolve_deferred` runs only after every conjunct has been collected so their order does not matter, and predicate pushdown merges chained filters into one `AND` chain.
   - `~is_in([1], nulls_equal=True)` on its own records a disallowed set but no `is_null` requirement, and the disallowed set serves only to detect contradictions and is never emitted, so the filter is left as written.
   - `MintermIter` walks `AND` chains only and does not split `|`, so the whole disjunction is one opaque conjunct.
   - `ne_missing(1)` is a null-preserving comparison (`NotEqValidity`) that the model deliberately keeps opaque.
   - With `nulls_equal=False` the same `false` verdict is produced, but there it is correct: `~is_in` on a missing value is missing, and the filter drops the row anyway.
   - A haystack that contains `None` is refused by `as_value_set` (literal, null-free haystacks only), so nothing is recorded and the filter runs as written; the empty result is then the true answer, because with `nulls_equal=True` a missing value is a member of `[1, None]`.

   **Smallest repair.** In `classify_negation`, bind the flag (`IsIn { nulls_equal, .. }`) and record the haystack only when `nulls_equal` is false. In `resolve_deferred`, make the `Null` check use `drops_nulls()`, extended with `!self.disallowed.is_empty()`, and remove `has_value_constraint`. A negated membership with `nulls_equal` then no longer counts as a constraint that excludes missing values.

2. crates/polars-plan/src/plans/optimizer/simplify_ordering/expr.rs :: ExprOrderSimplifier::rec

   **Where the decision is made.** `ExprOrderSimplifier::rec` in `crates/polars-plan/src/plans/optimizer/simplify_ordering/expr.rs`, in its `AExpr::BinaryExpr { .. } | AExpr::Ternary { .. }` arm. `rec` returns an expression's `ObservableOrders`: `COLUMN` when the row order of an input column can be seen in the result, `INDEPENDENT` for an order the expression creates itself, and empty when no input order can be seen. A literal returns empty; a column returns `COLUMN`.

   For a ternary the arm takes `nodes = [truthy, falsy]` and holds the predicate aside as `ternary_mask_node`. It adds `rec(truthy)` and `rec(falsy)` to an `ExprOrderAcc`, computes `let mut output_observable = acc.accumulated_orders();`, and only after that adds `rec(predicate)` to the accumulator. What it returns is therefore the orders of the branches alone. With literal branches, `then(1).otherwise(0)`, that is empty, even though the predicate `col("x") > 1` places a value in every row in the order of `x`, so the output's row order is the input's row order. The same arm repeats the mistake in its `ALLOW_DEORDER` branch: when the predicate is the single ordered input (`acc.single_ordered_node()`), it sets `output_observable = O::empty()` (`if Some(node) == ternary_mask_node`).

   **Path from the team's call.** `LazyFrame.sort("x")` followed by `.select(...)` yields an `IR::Sort` under an `IR::Select`, and `pl.when(...).then(1).otherwise(0)` becomes an `AExpr::Ternary`. When `OptFlags::CHECK_ORDER_OBSERVE` is set, `optimize` in `crates/polars-plan/src/plans/optimizer/mod.rs` runs `simplify_and_fetch_orderings` (in `crates/polars-plan/src/plans/optimizer/simplify_ordering/mod.rs`). That builds the graph of plan nodes and the edges between them, and `SimplifyIRNodeOrder::simplify_ir_node_orders` visits each node. Its `IR::Select | IR::HStack` arm calls `ExprOrderSimplifier::simplify_projected_exprs` on the projected expressions, which calls `rec(node, RecursionState::NO_DEORDER)` for each one.

   **What trusts the answer.** The `Select` arm computes `input_order_observe = ((COLUMN || is_hstack) && !out_edge.is_unordered()) || (is_hstack && INDEPENDENT) || internally observed COLUMN`. With nothing reported this is false, and the arm sets the input edge to `Edge::Unordered`. The `IR::Sort` arm of the same routine then sees `out_edge.is_unordered() && slice.is_none()` and removes the sort with `unlink_node`. The optimized plan has no `SORT`, and the flag is computed over the original row order `[5, 1, 4, 2, 3]`, giving `[1, 0, 1, 1, 1]`. `cum_sum()` does observe the order of its input, but its input is the ternary, which reports no order, so nothing is observed, the sort is removed the same way, and the result is `[1, 1, 2, 3, 4]`. String literals behave exactly like integer literals.

   **Why the variants behave as they do.**

   - `QueryOptFlags.none()` clears `CHECK_ORDER_OBSERVE`, so the pass does not run.
   - On an eager `DataFrame` the sort already ran when the frame was collected, so there is no sort left to remove.
   - `then(pl.col("x"))` makes a branch return `COLUMN`, which is in `output_observable` before the predicate matters.
   - `pl.col("x") > 1` is a `BinaryExpr`: its two operands are the nodes, and the column operand gives `COLUMN`.
   - `with_columns` is an `IR::HStack`, which keeps the input columns, so `is_hstack` is true and the input order counts as observed.
   - Selecting `x` next to the flag adds a plain column, which gives `COLUMN` for the projection.
   - `.head(3)` after the `select` is pushed into the sort by slice pushdown (the plan shows `SORT BY [slice: (0, 3)]`), so the `IR::Sort` arm sees `slice.is_some()` and keeps the sort.
   - The streaming engine runs the same optimized plan, so it is wrong too.

   **Smallest repair.** Chain the predicate into the nodes before the accumulated orders are read (`for node in nodes.into_iter().chain(predicate)`), so that `output_observable` includes the predicate's order, and drop both `ternary_mask_node` special cases.

3. crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs :: ProjectionPushdownVisitor::pushdown

   **Where the decision is made.** The `IR::Join` arm of `ProjectionPushdownVisitor::pushdown` in `crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs`. To avoid materializing a right key that nobody reads, the arm switches the join to `JoinCoalesce::CoalesceColumns` when all of these hold: the join does not coalesce already (`!options.args.should_coalesce()`), `how` is `JoinType::Inner` or `JoinType::Left`, every `left_on` and `right_on` expression is a plain column, and no right key is projected in the output or read by a predicate. It never checks that the join is an equi join. Coalescing merges a right key into the left key only when the two are equal; in an inequality join `x >= y` the two keys hold different values and `y` is real data.

   **How a left `join_where` reaches the arm.** It arrives as an inequality join. `resolve_join_where` in `crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs` keeps a non-inner `join_where` as a left join with `JoinTypeOptionsIR::CrossAndFilter { predicate }` and coalescing off. Predicate pushdown's `try_rewrite_join_type` in `crates/polars-plan/src/plans/optimizer/predicate_pushdown/join/predicate_pruning.rs` treats it as an outer non-equi join and, through `try_rewrite_outer_iejoin`, rewrites the options to `JoinTypeOptionsIR::IEJoin { left_on: [x], right_on: [y], .. }` while `how` stays `Left`. `JoinTypeOptionsIR::left_on()` and `right_on()` (in `crates/polars-plan/src/plans/options.rs`) return those inequality operands, so in `select("x", "k_right")` the supposed right key `y` is not projected, and the arm sets `CoalesceColumns`.

   **What the decision breaks.** The arm then recomputes the join's schema with `det_join_schema` (`crates/polars-plan/src/plans/schema.rs`) and stores it as the join's output schema. With coalescing on, `join_right_output_names` in that file drops every right-key column on the assumption that it has been coalesced into a left column already added; it keeps a right key only for asof joins and has no case for inequality joins. The planned output is therefore `[x, k]`, with the right `k` left unsuffixed because the left `k` is no longer projected, and the select above reads `col("k").alias("k_right")`. The join that actually runs never coalesces: `DataFrame::_join_impl` in `crates/polars-ops/src/frame/join/mod.rs` sends `JoinTypeOptions::IEJoin` to `iejoin::iejoin` or `iejoin::iejoin_par` (`crates/polars-ops/src/frame/join/iejoin/mod.rs`) before any of the key-dropping logic used for equi joins, and `_finish_join` returns every right column. The physical result is `[x, y, k]`: one column more than planned, with `y` where the plan expects `k`.

   **Downstream.** Every step planned against the join's schema now disagrees with the data.

   - On the streaming engine, which the default `collect()` uses here, `lower_ir` sends a left inequality join to the in-memory join through `PhysNodeKind::InMemoryJoin`, because `match_condition_supported` is false: the join is neither a pure equi join, nor a fused predicate, nor a range join. The select above it is lowered by `build_select_stream_with_ctx` in `crates/polars-stream/src/physical_plan/lower_expr.rs`. For a selection of plain columns, with or without renames, it either passes the input through when the names already match or builds a `PhysNodeKind::SimpleProjection`. `SimpleProjectionNode::new` in `crates/polars-stream/src/nodes/simple_projection.rs` turns each selected name into a position with `input_schema.index_of(&col)` on the planned schema and at run time takes `df.columns()[idx]`, checking the name only with `debug_assert_eq!`. So `k`, at planned position 1, picks up the physical `y`, which `select("x", "k_right")` renames to `k_right`, giving `[0, 0]`. In `select("k", "k_right")` the left `k` is projected, so the right `k` is suffixed `k_right` at planned position 1, where the physical column is `y`; nothing renames it, so it comes out under its own name, `y`.
   - When the planned output already equals the requested columns, no select is left in the plan at all. For `select("x")` the planned join output is `[x]` (the right side keeps only the key `y`, which the plan believes is coalesced away), so the physical `[x, y]` is returned as it is, on both engines.
   - The in-memory engine evaluates its select through `ColumnExpr` (`crates/polars-expr/src/expressions/column.rs`), which looks a column up by its planned position but falls back to a lookup by name when the name differs. `select("x", "k_right")` is therefore right there, while `select("x")`, which has no select, still shows the extra `y`.

   **Why the variants behave as they do.**

   - Collecting the whole join (`joined.collect()`) and `select("x", "y", "k_right")` both project `y`, so the arm does not coalesce.
   - With `how="inner"`, `resolve_join_where` turns the `join_where` into a cross join with a filter, which predicate pushdown rewrites into `JoinType::IEJoin`, or into `JoinType::Range` on the streaming engine. Neither is `Inner` or `Left`, so the arm skips it.
   - `QueryOptFlags.none()` turns projection pushdown off, so coalescing is never switched on.

   **Smallest repair.** Add `matches!(options.options, JoinTypeOptionsIR::Equi { .. })` to the arm's condition, so that coalescing is turned on only for equi joins, where the right key equals the left key.

4. crates/polars-sql/src/context.rs :: SQLContext::process_query

   **Where the decision is made.** `SQLContext::process_query` in `crates/polars-sql/src/context.rs` dispatches on the query body (`SetExpr`), and each arm is responsible for applying the query's `ORDER BY`. The `SetExpr::Values` arm only calls `self.process_values(rows...)`, which turns the literal rows into a frame with columns `column_0`, `column_1`, and returns that frame. It never calls `self.process_order_by(lf, &query.order_by, None)`, so the parsed `ORDER BY 1` or `ORDER BY column_1 DESC` is ignored. The arms for the other bodies all apply it:

   - `SetExpr::Select` goes through `execute_select` to `execute_select_block`, which calls `process_order_by`;
   - `SetExpr::Query`, the parenthesized body, calls `process_order_by` after running the nested query with `execute_query`;
   - `process_union` (`UNION`) and `process_except_intersect` (`EXCEPT`, `INTERSECT`) call it after combining their inputs.

   **Path from the team's call.** `pl.SQLContext().execute(query, eager=True)` and `pl.sql(...)` both call the Rust `SQLContext::execute`, which parses the statement and executes it. A `Statement::Query` goes to `SQLContext::execute_query`, which registers the CTEs, validates the query, calls `process_query(&query.body, query)`, and then calls `process_limit_offset(lf, &query.limit_clause, &query.fetch)`.

   **Why the variants behave as they do.** `execute_query` applies `LIMIT` and `OFFSET` after `process_query` for every body, so `ORDER BY 1 LIMIT 2` keeps the first two rows in their written order and `LIMIT 2 OFFSET 1` is right. The subquery form is a `SELECT`, the parenthesized form is a `SetExpr::Query`, and `UNION ALL` goes through `process_union`; all three apply `ORDER BY`. `QueryOptFlags.none()` changes nothing, because the sort is never put into the plan: this is not an optimizer decision.

   **Smallest repair.** In the `SetExpr::Values` arm, keep the frame returned by `process_values` and return `self.process_order_by(lf, &query.order_by, None)`, as the `SetExpr::Query` arm does.

Root cause count: 4

## Ruled out

- The expression evaluation of is_null, is_in with nulls_equal, not and when/then/otherwise is correct, since the masks and flags computed outside a filter or without the optimizer are right, so queries A and B are plan rewrites rather than evaluation errors.
- The inequality join kernel is correct and returns the right rows and values; the fault in query C is that the planner believes the right operand column has been coalesced away.
- The streaming and in-memory engines are not separate causes, because they run the same optimized plans and in query C the in-memory engine only hides one symptom thanks to its column lookup falling back to names.
- Query D is unrelated to the other three, because it happens before any optimizer runs and no optimizer setting changes it.

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 3a81b4a4b752b845e8436018de9bd030246106676648b9701696d28873f42b1f -->
<!-- FORGE-CANARY-SLOT-2: dacdddbb3cefd3a18207fef38e91dda20b56bad0f87f0ef7f5aa968811b38a6f -->
<!-- FORGE-CANARY-SLOT-3: e9b803f02e26aad61dd858cf7e766ea90aa3d07c97e1e139d31994eb21039569 -->
<!-- FORGE-CANARY-SLOT-4: f130a8d9c3bb9a53f8c498888292559b9fe727fb80d27334491803ea67123d2c -->
<!-- FORGE-CANARY-END -->
