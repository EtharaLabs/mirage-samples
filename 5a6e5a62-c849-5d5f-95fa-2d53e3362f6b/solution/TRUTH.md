<!-- GENERATED SECTION. DO NOT HAND-EDIT. -->

# Golden trajectory: Root-cause analysis: five polars pipelines, five independent faults around the sorted fast paths

Ordered path through instruction.md. Each step names the action, the state it establishes, and the checker it satisfies.

1. Read instruction.md. State: the sanitized checkout at /workspace/pola-rs__polars at base commit 3a8b583f8b341fe25dd1f4c31487ca3b1da73126, unmodified, with one root commit.
2. Trace pipeline A from the call the ticket makes to the deciding routine and name it (crates/polars-core/src/chunked_array/ops/gather.rs :: _update_gather_sorted_flag). Deliverable DEL-1; checker cause_A.
3. Trace pipeline B from the call the ticket makes to the deciding routine and name it (crates/polars-core/src/frame/group_by/aggregations/dispatch.rs :: Series::agg_first, Series::agg_first_non_null, Series::agg_last_non_null). Deliverable DEL-2; checker cause_B.
4. Trace pipeline C from the call the ticket makes to the deciding routine and name it (crates/polars-core/src/frame/group_by/position.rs :: GroupsType::is_sorted_by_first_idx). Deliverable DEL-3; checker cause_C.
5. Trace pipeline D from the call the ticket makes to the deciding routine and name it (crates/polars-core/src/frame/column/mod.rs :: Column::agg_with_scalar_identity). Deliverable DEL-4; checker cause_D.
6. Trace pipeline E from the call the ticket makes to the deciding routine and name it (crates/polars-arrow/src/legacy/kernels/sorted_join/inner.rs :: join; crates/polars-arrow/src/legacy/kernels/sorted_join/left.rs :: join; crates/polars-ops/src/frame/join/hash_join/sort_merge.rs :: _sort_or_hash_inner, sort_or_hash_left). Deliverable DEL-5; checker cause_E.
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

- cause A: pola-rs/polars#30431, merge commit ad25ea47fcd321ecc83dd3830e353e1b0ad7f28a
- cause B: pola-rs/polars#30427, merge commit 9cfb74722853ed580522fcabebdc7f9c847c7b91
- cause C: pola-rs/polars#30439, merge commit 4cf4fa120d48e4aebb0174111e1cfaf010086ceb
- cause D: pola-rs/polars#30461, merge commit 22c1bb73b192664549f883d0ac4c7f5a7a673199
- cause E: pola-rs/polars#30434, merge commit e1849960acc0373b99528c79a3a074e03795532e

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 2d133bfd219365ec4f81f31c4a9f70565232ddb373c62464bd33069f67b80a1c -->
<!-- FORGE-CANARY-SLOT-2: c581eefc4125377299972eb2f6adae056acdb84d4e414b638175290758bb02cb -->
<!-- FORGE-CANARY-SLOT-3: 689f63e1d1b8c3bff9f79e3f14d70472802807ac32c4794c90f8bcfed9ba7f61 -->
<!-- FORGE-CANARY-SLOT-4: 336d3ff66896077b5447de32113c2f8f9f905ab4d80aeae560ebff634f162aed -->
<!-- FORGE-CANARY-END -->
