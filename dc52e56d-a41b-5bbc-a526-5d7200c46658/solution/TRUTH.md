<!-- GENERATED SECTION. DO NOT HAND-EDIT. -->

# Golden trajectory: Four independent root causes behind silently wrong rows and dtypes in pandas: tuple-key conversion and lookup, in-place arithmetic, frame comparison, and pivot

Ordered path through instruction.md. Each step names the action, the state it establishes, and the checker it satisfies.

1. Read instruction.md. State: the sanitized checkout at /workspace/pandas-dev__pandas at base commit 03e5d938adbd3ec9314c326b002170b73bde2c9f, unmodified, with one root commit.
2. Trace pipeline A from the call the ticket makes to the deciding routine and name it (pandas/_libs/lib.pyx :: tuples_to_object_array; pandas/core/indexes/base.py :: Index._maybe_downcast_for_indexing). Deliverable DEL-1; checker cause_A.
3. Trace pipeline B from the call the ticket makes to the deciding routine and name it (pandas/core/generic.py :: NDFrame._inplace_method). Deliverable DEL-2; checker cause_B.
4. Trace pipeline C from the call the ticket makes to the deciding routine and name it (pandas/core/generic.py :: NDFrame.compare). Deliverable DEL-3; checker cause_C.
5. Trace pipeline D from the call the ticket makes to the deciding routine and name it (pandas/core/reshape/pivot.py :: pivot). Deliverable DEL-4; checker cause_D.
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

- cause A: pandas-dev/pandas#71020, merge commit c64d1448ef1ac5d614f7dd4714a397a937cee71d
- cause B: pandas-dev/pandas#71324, merge commit 07b3c9382182734aa93b49cf4c7a7735261319ae
- cause C: pandas-dev/pandas#71033, merge commit ee4989f150f88cb7ccd65e191a08931dd4b75974
- cause D: pandas-dev/pandas#71087, merge commit 119e3fc415e30965d836837ac7724850cd6f42ee

<!-- FORGE-CANARY-BEGIN -->
<!-- FORGE-CANARY-SLOT-1: 9fb9a48a7baa60910465df1b864ad8926a979392ed4ceefeef4ed53bce3c7497 -->
<!-- FORGE-CANARY-SLOT-2: dddae0067ffbf183ad33b5b4eb314c668b5a77308edde9b9a7c330bf4962f779 -->
<!-- FORGE-CANARY-SLOT-3: e578106fd29442fef70ffdf7d6bddedb92fac247c4dd39d30e9cfcea37c2e102 -->
<!-- FORGE-CANARY-SLOT-4: c5934955a6cb20e9f769f4fa4740fcf82409ea58cd99e6d7ba5627ed86d34188 -->
<!-- FORGE-CANARY-END -->
