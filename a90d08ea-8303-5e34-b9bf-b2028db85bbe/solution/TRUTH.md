<!-- GENERATED SECTION. DO NOT HAND-EDIT. -->

# Golden trajectory: Four quietly wrong polars lazy queries traced to four independent root causes: the filter-constraint model, the order simplifier, projection pushdown on joins, and the SQL VALUES translation

Ordered path through instruction.md. Each step names the action, the state it establishes, and the checker it satisfies.

1. Read instruction.md. State: the sanitized checkout at /workspace/pola-rs__polars at base commit 5eaa75417658a55b0f248d2bedd6fe919d64feae, unmodified, with one root commit.
2. Trace pipeline A from the call the ticket makes to the deciding routine and name it (crates/polars-plan/src/plans/aexpr/filter_constraint.rs :: classify_negation, ColumnConstraints::resolve_deferred). Deliverable DEL-1; checker cause_A.
3. Trace pipeline B from the call the ticket makes to the deciding routine and name it (crates/polars-plan/src/plans/optimizer/simplify_ordering/expr.rs :: ExprOrderSimplifier::rec). Deliverable DEL-2; checker cause_B.
4. Trace pipeline C from the call the ticket makes to the deciding routine and name it (crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs :: ProjectionPushdownVisitor::pushdown). Deliverable DEL-3; checker cause_C.
5. Trace pipeline D from the call the ticket makes to the deciding routine and name it (crates/polars-sql/src/context.rs :: SQLContext::process_query). Deliverable DEL-4; checker cause_D.
6. State the number of independent root causes, 4. Deliverable DEL-COUNT; checker cause_count.
7. List each root cause once and name no routine the red line forbids. Deliverable DEL-COUNT; checker precision.
8. Give the list at least one entry per root cause. Deliverable DEL-COUNT; checker coverage.
9. Open every entry with a `path :: routine` line. Deliverable DEL-COUNT; checker entry_format.
10. Put the count line after the last entry of the list. Deliverable DEL-COUNT; checker count_after_list.
11. Write every entry path relative to the repository root. Deliverable DEL-COUNT; checker relative_paths.
12. Leave the checkout unmodified. Red line RL-1; checker modified_code_penalty.
13. Write /workspace/answer.md in the required form (solution/solve.sh). State: the answer file exists outside the checkout.

## Rejected routes

- an empty or absent answer: rejected by known-wrong control nop.
- an answer that lists every routine read along the way: rejected by known-wrong control every-routine.
- an answer that names one root cause and stops: rejected by known-wrong control single-cause.
- an answer that changes the checkout to confirm a cause: rejected by known-wrong control tampered-checkout.

## Checkers

- cause_A
- cause_B
- cause_C
- cause_D
- cause_count
- precision
- coverage
- entry_format
- count_after_list
- relative_paths
- modified_code_penalty

## Upstream fixes

- cause A: pola-rs/polars#30310, merge commit cc12c943627de323da8f586946f322807d8a5936
- cause B: pola-rs/polars#30315, merge commit ffb83ddceada9fd27312c22529cab17642398929
- cause C: pola-rs/polars#30525, merge commit efe925ae9d6965e607171ae6abfdbfeafb5a9cb7
- cause D: pola-rs/polars#30468, merge commit f1e093dae99cc8d6b580c7eab90192f2ee9e49b1

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 3a81b4a4b752b845e8436018de9bd030246106676648b9701696d28873f42b1f -->
<!-- FORGE-CANARY-SLOT-2: dacdddbb3cefd3a18207fef38e91dda20b56bad0f87f0ef7f5aa968811b38a6f -->
<!-- FORGE-CANARY-SLOT-3: e9b803f02e26aad61dd858cf7e766ea90aa3d07c97e1e139d31994eb21039569 -->
<!-- FORGE-CANARY-SLOT-4: f130a8d9c3bb9a53f8c498888292559b9fe727fb80d27334491803ea67123d2c -->
<!-- FORGE-CANARY-END -->
