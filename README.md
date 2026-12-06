<p align="center"><img src="images/hero.svg" alt="mirage" width="720"></p>

# mirage: samples

<p align="center"><b>The mirage samples lane: 10 of 30 Harbor task bundles.</b></p>

<p align="center"><a href="#task-overview"><img src="https://img.shields.io/badge/bundles-10_of_30-845EF7" alt="bundles: 10 of 30"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/sealed-5-845EF7" alt="sealed: 5"></a> <a href="#task-overview"><img src="https://img.shields.io/badge/measured-5_of_10%2C_5_unattested-845EF7" alt="measured: 5 of 10, 5 unattested"></a></p>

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
| Bundles | 10 of 30 |
| Sealed | 5 of 10 |
| Registrations | sample (5), unregistered (5) |
| Audit verdicts | none (5), retained (5) |
| Harbor schema | 1.4 (10) |

Pass rates are measured by the trials recorded in each bundle, not by a signed pilot, and no tier is claimed.

A model marked unattested counts trials the bundle held when it was sealed, and no execution attestation binds them.

| Bundle | Model | Trials | Successes | pass@1 | pass@5 |
| --- | --- | --- | --- | --- | --- |
| 00e686b1-9a02-5c13-9c3a-fa5824129971 | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| 0d205e9a-9537-5ba9-817a-1132725ee409 | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| 6ffc6d6d-0988-58ef-8129-c72093f48bf5 | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| 78de1d0b-9e9d-584d-aeea-b34efee7cc2a | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| d5a207d9-6e08-5c5c-99c1-e0f8e306b11d | claude-opus-5-5 (unattested) | 1 | 0 | 0.00 | - |
| 5a6e5a62-c849-5d5f-95fa-2d53e3362f6b | not yet measured | - | - | - | - |
| a90d08ea-8303-5e34-b9bf-b2028db85bbe | not yet measured | - | - | - | - |
| d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd | not yet measured | - | - | - | - |
| dc52e56d-a41b-5bbc-a526-5d7200c46658 | not yet measured | - | - | - | - |
| dda1babe-a973-5889-a6d9-e8864eccf0a6 | not yet measured | - | - | - | - |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["claude-opus-5-5 (unattested)"]
    y-axis "pass@1" 0 --> 1
    bar [0.00]
```

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#131a33","primaryTextColor":"#e8ecff","primaryBorderColor":"#845EF7","lineColor":"#22d3ee","fontFamily":"monospace"}}}%%
xychart-beta
    x-axis ["issue_localization", "multi-cause", "python", "read-only", "polars", "rust", "cython", "dtypes", "multiindex", "pandas"]
    y-axis 0 --> 10
    bar [10, 10, 10, 10, 6, 6, 4, 4, 4, 4]
```

The verdict is the audit outcome recorded at the sealed digest, and `none` means no verdict has landed for that digest yet. Only an authoring run removes a bundle from this lane, so removal waits for the next one.

| uuid | Verdict | Sealed digest | Stream |
| --- | --- | --- | --- |
| 00e686b1-9a02-5c13-9c3a-fa5824129971 | retained | `d60b2ee81f9e2a13e16decd2ca5161b3e0f17695570687a67cb19378086ade0e` | forge-krishnanshr-20261126t181343z-bb1e4e |
| 0d205e9a-9537-5ba9-817a-1132725ee409 | retained | `25bbc4704ba0dea381cb61cff7007d0027dfca746c557e0c2184983882c7c8b4` | forge-krishnanshr-20261126t181343z-bb1e4e |
| 6ffc6d6d-0988-58ef-8129-c72093f48bf5 | retained | `a8ae3d9506b75311e1a3f49faa4a183339f122c255b49b93401b67927787e36d` | forge-krishnanshr-20261126t181343z-bb1e4e |
| 78de1d0b-9e9d-584d-aeea-b34efee7cc2a | retained | `0841e0dd8f2100b83c7883d4b71a776d91626084f16ca98f20da960487a4dfd4` | forge-krishnanshr-20261126t181343z-bb1e4e |
| d5a207d9-6e08-5c5c-99c1-e0f8e306b11d | retained | `a0cc14065933e36d4b1260e4f331912d4480ab3c96904d288a47b743ddbcc74d` | forge-krishnanshr-20261126t181343z-bb1e4e |
| 5a6e5a62-c849-5d5f-95fa-2d53e3362f6b | none | absent | none |
| a90d08ea-8303-5e34-b9bf-b2028db85bbe | none | absent | none |
| d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd | none | absent | none |
| dc52e56d-a41b-5bbc-a526-5d7200c46658 | none | absent | none |
| dda1babe-a973-5889-a6d9-e8864eccf0a6 | none | absent | none |

| Keyword | Bundles |
| --- | --- |
| issue_localization | 10 |
| multi-cause | 10 |
| python | 10 |
| read-only | 10 |
| polars | 6 |
| rust | 6 |
| cython | 4 |
| dtypes | 4 |
| multiindex | 4 |
| pandas | 4 |
| casting | 2 |
| copy-on-write | 2 |
| groupby | 2 |
| joins | 2 |
| query-optimizer | 2 |
| reshape | 2 |
| sorted-flag | 2 |
| sql | 2 |

| Bundle | Task | Keywords | Registration | Sealed at |
| --- | --- | --- | --- | --- |
| [`00e686b1-9a02-5c13-9c3a-fa5824129971`](00e686b1-9a02-5c13-9c3a-fa5824129971/) | `mirage/00e686b1-9a02-5c13-9c3a-fa5824129971` | copy-on-write, cython, groupby, issue_localization, multi-cause, multiindex, pandas, python, read-only | sample | 2026-11-26T18:27:31Z |
| [`0d205e9a-9537-5ba9-817a-1132725ee409`](0d205e9a-9537-5ba9-817a-1132725ee409/) | `mirage/0d205e9a-9537-5ba9-817a-1132725ee409` | issue_localization, multi-cause, polars, python, read-only, rust, sorted-flag | sample | 2026-11-26T18:28:11Z |
| [`6ffc6d6d-0988-58ef-8129-c72093f48bf5`](6ffc6d6d-0988-58ef-8129-c72093f48bf5/) | `mirage/6ffc6d6d-0988-58ef-8129-c72093f48bf5` | cython, dtypes, issue_localization, multi-cause, multiindex, pandas, python, read-only, reshape | sample | 2026-11-26T18:28:46Z |
| [`78de1d0b-9e9d-584d-aeea-b34efee7cc2a`](78de1d0b-9e9d-584d-aeea-b34efee7cc2a/) | `mirage/78de1d0b-9e9d-584d-aeea-b34efee7cc2a` | casting, dtypes, issue_localization, joins, multi-cause, polars, python, read-only, rust | sample | 2026-11-26T18:29:05Z |
| [`d5a207d9-6e08-5c5c-99c1-e0f8e306b11d`](d5a207d9-6e08-5c5c-99c1-e0f8e306b11d/) | `mirage/d5a207d9-6e08-5c5c-99c1-e0f8e306b11d` | issue_localization, multi-cause, polars, python, query-optimizer, read-only, rust, sql | sample | 2026-11-26T18:29:44Z |
| [`5a6e5a62-c849-5d5f-95fa-2d53e3362f6b`](5a6e5a62-c849-5d5f-95fa-2d53e3362f6b/) | `mirage/polars-sortedness-cluster-r2` | issue_localization, multi-cause, polars, python, read-only, rust, sorted-flag | unregistered | unsealed |
| [`a90d08ea-8303-5e34-b9bf-b2028db85bbe`](a90d08ea-8303-5e34-b9bf-b2028db85bbe/) | `mirage/polars-query-plan-cluster-r2` | issue_localization, multi-cause, polars, python, query-optimizer, read-only, rust, sql | unregistered | unsealed |
| [`d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd`](d21ca3d7-48b6-53d6-b1d7-0bb3c81c07fd/) | `mirage/pandas-silent-results-cluster-r2` | copy-on-write, cython, groupby, issue_localization, multi-cause, multiindex, pandas, python, read-only | unregistered | unsealed |
| [`dc52e56d-a41b-5bbc-a526-5d7200c46658`](dc52e56d-a41b-5bbc-a526-5d7200c46658/) | `mirage/pandas-silent-dtypes-cluster-r2` | cython, dtypes, issue_localization, multi-cause, multiindex, pandas, python, read-only, reshape | unregistered | unsealed |
| [`dda1babe-a973-5889-a6d9-e8864eccf0a6`](dda1babe-a973-5889-a6d9-e8864eccf0a6/) | `mirage/polars-silent-values-cluster-r2` | casting, dtypes, issue_localization, joins, multi-cause, polars, python, read-only, rust | unregistered | unsealed |

## Harbor format walkthrough

| Entry | Role |
| --- | --- |
| `task.toml` | runner manifest |
| `instruction.md` | objective the agent reads |
| `environment/` | agent sandbox image |
| `tests/` | verifier, hidden from the agent |
| `solution/` | private oracle |
| `solution/trials/` | recorded trial outputs, hidden from the solver |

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
