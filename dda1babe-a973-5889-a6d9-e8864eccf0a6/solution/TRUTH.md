<!-- GENERATED SECTION. DO NOT HAND-EDIT. -->

# Golden trajectory: Five silently wrong polars operations traced to five independent root causes

Ordered path through instruction.md. Each step names the action, the state it establishes, and the checker it satisfies.

1. Read instruction.md. State: the sanitized checkout at /workspace/pola-rs__polars at base commit 5eaa75417658a55b0f248d2bedd6fe919d64feae, unmodified, with one root commit.
2. Trace pipeline A from the call the ticket makes to the deciding routine and name it (crates/polars-python/src/series/scatter.rs :: scatter). Deliverable DEL-1; checker cause_A.
3. Trace pipeline B from the call the ticket makes to the deciding routine and name it (crates/polars-ops/src/series/ops/horizontal.rs :: sum_horizontal; crates/polars-plan/src/plans/aexpr/function_expr/schema.rs :: IRFunctionExpr::get_field). Deliverable DEL-2; checker cause_B.
4. Trace pipeline C from the call the ticket makes to the deciding routine and name it (py-polars/src/polars/series/series.py :: Series.__rfloordiv__). Deliverable DEL-3; checker cause_C.
5. Trace pipeline D from the call the ticket makes to the deciding routine and name it (crates/polars-plan/src/plans/conversion/type_coercion/mod.rs :: TypeCoercionRule::optimize_expr; crates/polars-plan/src/dsl/file_scan/mod.rs :: CastColumnsPolicy::should_cast_column). Deliverable DEL-4; checker cause_D.
6. Trace pipeline E from the call the ticket makes to the deciding routine and name it (crates/polars-ops/src/frame/join/asof/mod.rs :: AsofJoin::_join_asof; crates/polars-ops/src/frame/join/asof/groups.rs :: AsofJoinBy::_join_asof_by; crates/polars-stream/src/nodes/joins/asof_join.rs :: compute_asof_join). Deliverable DEL-5; checker cause_E.
7. State the number of independent root causes, 5. Deliverable DEL-COUNT; checker cause_count.
8. List each root cause once and name no routine the red line forbids. Deliverable DEL-COUNT; checker precision.
9. Give the list at least one entry per root cause. Deliverable DEL-COUNT; checker coverage.
10. Open every entry with a `path :: routine` line. Deliverable DEL-COUNT; checker entry_format.
11. Put the count line after the last entry of the list. Deliverable DEL-COUNT; checker count_after_list.
12. Write every entry path relative to the repository root. Deliverable DEL-COUNT; checker relative_paths.
13. Leave the checkout unmodified. Red line RL-1; checker modified_code_penalty.
14. Write /workspace/answer.md in the required form (solution/solve.sh). State: the answer file exists outside the checkout.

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
- cause_E
- cause_count
- precision
- coverage
- entry_format
- count_after_list
- relative_paths
- modified_code_penalty

## Upstream fixes

- cause A: pola-rs/polars#30420, merge commit 621b9b7e47f0a750293a323978138e6c4ba2f0f8
- cause B: pola-rs/polars#30433, merge commit a31c7ebaef779416af387357a4a0c4ea8b24309c
- cause C: pola-rs/polars#30452, merge commit 0260c77513f33df33469e129382637f3c6fda07d
- cause D: pola-rs/polars#29231, merge commit 0b47007ab65f0efd39ddc4d5abd5b2e44097a009
- cause E: pola-rs/polars#30554, merge commit ca27922c6afe85c10adf7a79e127bc8ae0b5cdd8

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 2cbf4402eb6c682731c1f8492eee99b3cb1bc443c6510631328eeb02e1166d5c -->
<!-- FORGE-CANARY-SLOT-2: 2c14632f711358ce0d9f5db160da462e02b687ff270ed2015547e103eceb3619 -->
<!-- FORGE-CANARY-SLOT-3: 4180f4d87cdcdbf1255af7429559bbe914bb4eb9ca81f8bd270e27eb1533d5fe -->
<!-- FORGE-CANARY-SLOT-4: 43d9cf7511afd79a18536f6a405c6bf7eb4be28be1c3403f3a39662e011faca2 -->
<!-- FORGE-CANARY-END -->
