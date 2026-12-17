<p align="center"><img src="images/hero.svg" alt="mirage" width="720"></p>

# mirage: samples

<p align="center"><b>The mirage samples lane: 5 of 30 Harbor task bundles.</b></p>

<p align="center"><a href="#task-overview"><img src="https://img.shields.io/badge/bundles-5_of_30-845EF7" alt="bundles: 5 of 30"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/sealed-5-845EF7" alt="sealed: 5"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/measured-0_of_5-845EF7" alt="measured: 0 of 5"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/grandfathered--advisory-5-845EF7" alt="grandfathered-advisory: 5"></a></p>

<p align="center"><sub><a href="#research-paper">Research paper</a> | <a href="#research-problem-statement">Research problem statement</a> | <a href="#research-experimentation-design">Research experimentation design</a> | <a href="#task-overview">Task overview</a> | <a href="#harbor-format-walkthrough">Harbor format walkthrough</a> | <a href="#contact">Contact</a></sub></p>

## Research paper

_Not yet written._

## Research problem statement

_Not yet written._

## Research experimentation design

_Not yet written._

## Task overview

The public sample of this corpus: at most 30 Harbor task bundles, anchors first, then in seal order.

Each bundle is one Harbor task in a directory named by its content-derived uuid5, so the name doubles as an integrity check. This page is rendered from the resident bundles on every reconcile; a value a bundle does not carry reads `absent`, and the page never fills one in.

| Property | Value |
| --- | --- |
| Bundles | 5 of 30 |
| Sealed | 5 of 5 |
| Registrations | sample (5) |
| Audit verdicts | clean (5) |
| Harbor schema | 1.4 (5) |

Pass rates are measured by the trials recorded in each bundle, not by a signed pilot, and no tier is claimed.

| Bundle | Model | Trials | Successes | pass@1 | pass@5 |
| --- | --- | --- | --- | --- | --- |
| 5a6e5a62-c849-5d5f-95fa-2d53e3362f6b | not yet measured | - | - | - | - |
| a90d08ea-8303-5e34-b9bf-b2028db85bbe | not yet measured | - | - | - | - |
| d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd | not yet measured | - | - | - | - |
| dc52e56d-a41b-5bbc-a526-5d7200c46658 | not yet measured | - | - | - | - |
| dda1babe-a973-5889-a6d9-e8864eccf0a6 | not yet measured | - | - | - | - |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["issue_localization", "multi-cause", "python", "read-only", "polars", "rust", "cython", "dtypes", "multiindex", "pandas"]
    y-axis 0 --> 5
    bar [5, 5, 5, 5, 3, 3, 2, 2, 2, 2]
```

The verdict is the audit outcome recorded at the sealed digest, and `none` means no verdict has landed for that digest yet. Only an authoring run removes a bundle from this lane, so removal waits for the next one.

| uuid | Verdict | Sealed digest | Stream |
| --- | --- | --- | --- |
| 5a6e5a62-c849-5d5f-95fa-2d53e3362f6b | clean | `b278c9340e2edae5e89762a78b70629eca0898a38c615de4c6fe956d2e3f35e9` | forge-krishnanshr-20261126t181343z-bb1e4e |
| a90d08ea-8303-5e34-b9bf-b2028db85bbe | clean | `02a505453e3fc18831f68205f3e133176637ef9436c19163371eac4a969ec74e` | forge-krishnanshr-20261126t181343z-bb1e4e |
| d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd | clean | `7de38a7bf4e859a66acd4b615af3904eda58db17319de8d0b17fef4dd37a4a83` | forge-krishnanshr-20261126t181343z-bb1e4e |
| dc52e56d-a41b-5bbc-a526-5d7200c46658 | clean | `f00e16f3e3cfe85f1d09cf45fcacd4a2283e1de0ec47cd5f50c74ec30170202d` | forge-krishnanshr-20261126t181343z-bb1e4e |
| dda1babe-a973-5889-a6d9-e8864eccf0a6 | clean | `fa948b2f2edbbd053214f8ceb7021381e0ab7faee971c02cf7d37b269b6bd4c5` | forge-krishnanshr-20261126t181343z-bb1e4e |

| Keyword | Bundles |
| --- | --- |
| issue_localization | 5 |
| multi-cause | 5 |
| python | 5 |
| read-only | 5 |
| polars | 3 |
| rust | 3 |
| cython | 2 |
| dtypes | 2 |
| multiindex | 2 |
| pandas | 2 |
| casting | 1 |
| copy-on-write | 1 |
| groupby | 1 |
| joins | 1 |
| query-optimizer | 1 |
| reshape | 1 |
| sorted-flag | 1 |
| sql | 1 |

| Bundle | Task | Keywords | Registration | Sealed at |
| --- | --- | --- | --- | --- |
| [`5a6e5a62-c849-5d5f-95fa-2d53e3362f6b`](5a6e5a62-c849-5d5f-95fa-2d53e3362f6b/) | `mirage/polars-sortedness-cluster-r2` | issue_localization, multi-cause, polars, python, read-only, rust, sorted-flag | sample | 2026-12-08T10:52:43Z |
| [`a90d08ea-8303-5e34-b9bf-b2028db85bbe`](a90d08ea-8303-5e34-b9bf-b2028db85bbe/) | `mirage/polars-query-plan-cluster-r2` | issue_localization, multi-cause, polars, python, query-optimizer, read-only, rust, sql | sample | 2026-12-08T23:57:12Z |
| [`d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd`](d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd/) | `mirage/pandas-silent-results-cluster-r2` | copy-on-write, cython, groupby, issue_localization, multi-cause, multiindex, pandas, python, read-only | sample | 2026-12-09T00:05:48Z |
| [`dc52e56d-a41b-5bbc-a526-5d7200c46658`](dc52e56d-a41b-5bbc-a526-5d7200c46658/) | `mirage/pandas-silent-dtypes-cluster-r2` | cython, dtypes, issue_localization, multi-cause, multiindex, pandas, python, read-only, reshape | sample | 2026-12-10T10:20:24Z |
| [`dda1babe-a973-5889-a6d9-e8864eccf0a6`](dda1babe-a973-5889-a6d9-e8864eccf0a6/) | `mirage/polars-silent-values-cluster-r2` | casting, dtypes, issue_localization, joins, multi-cause, polars, python, read-only, rust | sample | 2026-12-10T10:29:35Z |

## Harbor format walkthrough

| Entry | Role |
| --- | --- |
| `task.toml` | runner manifest |
| `instruction.md` | objective the agent reads |
| `environment/` | agent sandbox image |
| `tests/` | verifier, hidden from the agent |
| `solution/` | private oracle |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
flowchart LR
    bundle["&lt;uuid&gt;/"]
    bundle --> n0["task.toml<br/>runner manifest"]
    bundle --> n1["instruction.md<br/>objective the agent reads"]
    bundle --> n2["environment/<br/>agent sandbox image"]
    bundle --> n3["tests/<br/>verifier, hidden from the agent"]
    bundle --> n4["solution/<br/>private oracle"]
```

1. `task.toml` declares the schema, the metadata, the agent, and the environment.
2. `instruction.md` is what the agent reads.
3. `environment/` builds the sandbox the agent works in.
4. `tests/` grades the result.
5. `solution/` is the private oracle.
6. Run one bundle with Harbor against its directory: `harbor run -p <bundle> -a <agent> -e docker`.

Each bundle directory is a complete Harbor task: `task.toml` is the runner manifest, `instruction.md` the objective, `environment/` the sandbox image, and `tests/` the verifier. Point a Harbor runner at one bundle directory to reproduce it; `solution/` stays private.

## Contact

[research@ethara.ai](mailto:research@ethara.ai)

Copyright (c) 2026 Green Rider Technology LLP (Ethara AI). All rights reserved.
