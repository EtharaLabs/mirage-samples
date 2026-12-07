<!-- GENERATED SECTION. DO NOT HAND-EDIT. -->

# Golden trajectory: Root-cause analysis: four pipelines, four separate faults

Ordered path through instruction.md. Each step names the action, the state it establishes, and the checker it satisfies.

1. Read instruction.md. State: the sanitized checkout at /workspace/pandas-dev__pandas at base commit 03e5d938adbd3ec9314c326b002170b73bde2c9f, unmodified, with one root commit.
2. Trace pipeline A from the call the ticket makes to the deciding routine and name it (pandas/core/indexes/multi.py :: MultiIndex.is_monotonic_increasing). Deliverable DEL-1; checker cause_A.
3. Trace pipeline B from the call the ticket makes to the deciding routine and name it (pandas/core/reshape/reshape.py :: stack_v3). Deliverable DEL-2; checker cause_B.
4. Trace pipeline C from the call the ticket makes to the deciding routine and name it (pandas/_libs/groupby.pyx :: group_min_max, group_cummin_max). Deliverable DEL-3; checker cause_C.
5. Trace pipeline D from the call the ticket makes to the deciding routine and name it (pandas/core/frame.py :: DataFrame._set_item; pandas/core/internals/managers.py :: BlockManager.iset). Deliverable DEL-4; checker cause_D.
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

- cause A: pandas-dev/pandas#70963, merge commit b2c790724d994e3213b30d6bab4a7464d3761690
- cause B: pandas-dev/pandas#71031, merge commit b21d122365e998d3d088b23ef07f96253e6ea53a
- cause C: pandas-dev/pandas#71227, merge commit 808b0672c089d369ba13566fdfb9c9d2bc5583f3
- cause D: pandas-dev/pandas#71098, merge commit 073f8e3c85f4a34f80ee4b0a345cb650c1f43759

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 61850ae52667000638382b2958aa273600eec5b5919528dce703e74a39490143 -->
<!-- FORGE-CANARY-SLOT-2: cebcd9e18418de88a4315abebfc3974f6abfbef2b9e4dbeb12f01a6198ca7a37 -->
<!-- FORGE-CANARY-SLOT-3: 589ff781aaf6c140fb44b0cd547a82d9ec8033994b297e9a7659aad432a22ddc -->
<!-- FORGE-CANARY-SLOT-4: cec1f254683ac9664d49d9c11333b89e5ae2dfd1ac7cb8e720587f8cb3904682 -->
<!-- FORGE-CANARY-END -->
