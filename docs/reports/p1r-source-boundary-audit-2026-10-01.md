# P1-R source boundaries and handoff evidence — 2026-10-01

This audit, recorded in `73f31662d`, examines the unchanged runtime source at `c23e371b`, also present in
the documentation-only `7ff80cfe`. It qualifies the owner map, not a completed
refactor. The coordination plan at `7ff80cfe` assigned responsibilities but did not demonstrate
a feasible contraction to the approved ceilings. That planning deficiency
remains explicit below.

### Physical inventory

Count every row in [the executable inventory](../../scripts/source_lifecycle_inventory.csv)
once, using physical lines (`len(Path(path).read_text().splitlines())`). The
following regions are disjoint; these are one checkout's sources, not summed
worktrees, installed dependencies, retained scientific data or documentation.

| Region | Sources | Physical lines |
| --- | ---: | ---: |
| Six theory Python subpackages | 106 | 50,656 |
| `prototype/jl/src` mathematical modules | 37 | 34,790 |
| Other inventoried native sources, including tests and drivers | 63 | 22,800 |
| Remaining `prototype` sources, including shared Worker and controls | 87 | 32,765 |
| `autotqft/realization` | 98 | 67,646 |
| `autotqft/lattice` | 12 | 2,472 |
| Integration | 26 | 6,399 |
| Operations and other inventoried sources | 29 | 7,804 |
| **Total** | **458** | **225,332** |

The six subpackages are `search` (39 /19,468), `completion` (10 /4,243),
`verification` (18 /9,284), `identity` (14 /8,367), `evidence` (11 /4,418)
and `backends` (14 /4,876). They are directories in one Python package,
not six installations, services or agents. Their existing
[public responsibilities](../ARCHITECTURE.md#one-complete-category-through-the-actual-owners)
remain distinct. Neither directory count nor a reverse import establishes
duplicated scientific work.

As a descriptive check, filenames ending in `_test.py`, `_test.jl` or
`.test.ts`, plus the existing `tests/fake-worker.ts` and
`scripts/test_privacy_scan.sh`, identify 171 test/support sources /93,853 lines.
The other 287 /131,479 include
research and qualification drivers; they are not a production-only core.
This filename grouping changes no lifecycle or counting rule. Even deleting
all those named tests would leave more than 120,000 lines and would destroy
required assurance. Test removal is not the contraction plan.

### Actual calls and resulting boundaries

The main structural candidates are more specific than reorganizing directories:

| Current source and observed dependency | Resulting boundary to qualify | Disposition |
| --- | --- | --- |
| [`study_handoff.reopen_numerical`](../../prototype/autotqft/realization/study_handoff.py) calls `numerical_program.read_result`, `read_derived`, `validate_history` and experiment normalization. `comparison_program` also imports its source/measurement readers. | Numerical methods owns one original-result reader consumed by the live role, collection, comparison and feedback. Full-chain prepares isolated inputs and uses that reader; it does not implement numerical source semantics. | Candidate for relocating a complete responsibility, with its existing helpers and consumers. Eliminate dependencies on live tool/session definitions; merely moving the large reader or adding a forwarding facade is insufficient. |
| [`numerical_program.execute`](../../prototype/autotqft/realization/numerical_program.py) constructs a `Worker` to compute an already bound experiment. `execute_measurement` bypasses `Session.__init__` and fills a partial `Session` before calling `_measure`. | Direct and persistent computations share the same numerical operation over explicit physical inputs and selected bound sources. The agent role owns selection/accounting; C owns process execution. | Candidate for replacing the research-object adapter, not a second solver or measurement engine. Preserve detached execution, existing stored stage commands and all scientific source identities. |
| [`numerical_jobs`](../../prototype/autotqft/realization/numerical_jobs.py) submits and collects; `study_handoff._reopen_experiment_jobs` uses its retained-stage helpers to validate old collections. | Reopening a completed collection uses its original bindings without depending on a live producer. Pending jobs still need their actual execution owner. | Preserve the qualified lifecycle distinction. Move a helper only with the preceding complete reader change; no new collection state machine or storage registry. |
| Role modules and `search.programs` import `WorkerRefused` from [`dshworker`](../../prototype/autotqft/dshworker.py), which selects those roles. | Transport dispatch and typed scientific nonresults stay distinct. | The reverse edge is largely the shared exception, not evidence of mixed agent contexts. At most a small later ownership cleanup; it is not a main contraction unit. |
| [`backends.confined`](../../prototype/autotqft/backends/confined.py) imports only `THREAD_ENV` from `realization.numerical_execution`. | Shared per-process threading conventions need no dependency on the numerical scheduler. | A small constant-ownership cleanup, with no current scheduling or scientific failure reproduced. Do not assign a scheduler rewrite. |
| Julia `MatrixEquivalence` includes `Verify`, gauge and exact algebra helpers; `Solve` separately uses verification and completeness-witness mathematics. | Candidate construction, complete coherence verification, selected equivalence and independent assurance keep their own propositions. | No basis here for merging the verifier into the constructor or removing the 37 mathematical modules. Reuse the closed theory disposition; selected includes are not duplicate execution. |

The reader candidate must include all required helpers, request semantics and
consumers in one cutover. In particular, `read_derived` currently validates
recorded requests through tool functions' `retained_parameters`. Separating
files while leaving that dependency behind would preserve the same coupling.
Live request schemas and recorded-request conventions may legitimately differ;
they must not be collapsed in a way that reinterprets old evidence.

The numerical owner's later `e6a3b830` changes role/help delivery and the
presentation of execution-time estimates. Its diff does not replace the
original-result reader or detached computation adapter identified here. Receive
that increment at its own scope before changing the same numerical role;
instruction shortening is not an executable-source reduction or acceptance
of a new numerical algorithm.

The intended dependency direction is:

```text
isolated numerical role -> selected request -> shared solve/measurement operation
                                C job ------> same operation
role / collection / comparison -> original numerical evidence reader
full-chain continuation -------> isolated task preparation and checked feedback
```

These are functions and ownership boundaries, not new agents, services or a
mandatory class hierarchy. A checked operation can pass its already checked
values directly. It must not create a second evidence registry, global cache,
intermediate protocol or stored copy. A later independent read still validates
current original evidence. ED and MPS retain their different state
representations and numerical algorithms.

Static Python import inspection finds a cycle involving Worker, role modules,
handoff, jobs and research continuation. The dynamic controls below confirm
the numerical-reader edges in that cycle. Neither observation demonstrates a
deadlock, repeated solve, target leak or incorrect result. The motivation for
the candidates is replaceability and a clearer ownership boundary, not an
invented new correctness defect. Cycles among selected spectral helpers likewise
do not by themselves justify merging independent checks or rewriting solvers.

### Qualified controls and limits

Four existing public-path controls passed on the audited source, without
changing their assertions. All use small finite inputs:

| Control | Actual work and boundary checked |
| --- | --- |
| `StudyHandoffTest.test_complete_join_comparison_and_old_candidate_response_preserve_upstream` | Four-dimensional ED, a separately injected operational nonresult, frozen comparison and lattice proposer continuation; original records remain unchanged. |
| `StudyHandoffTest.test_results_only_numerical_archive_reaches_comparison_and_feedback` | Actual ED archive reaches comparison and feedback after the original directory is moved away; no retained state arrays are required for this results-only consumer. |
| `StudyHandoffTest.test_actual_ed_modular_measurements_reach_history_comparison_and_feedback` | Sixteen-dimensional ED, one-column MES/action controls, retained text history, conditional comparison and feedback. Existing guards forbid another solve or MPS loading during comparison. |
| `JobsTest.test_retained_ed_measurement_waits_reconnects_and_reopens` | Real detached solve and measurement processes, resource waiting, reconnection, collection, original-state reuse and a historical measurement. Direct and persistent results agree. |

The first three are in `autotqft.realization.study_handoff_test`; the fourth
is in `autotqft.realization.numerical_jobs_test`. Invoke each selected unittest
by its full class/method name with `PYTHONPATH=prototype` and the qualified
numerical Python environment. Per-process numerical threading was set to one
before Python startup; C retains its explicit per-job allocations. The traced
three-test group took 1.22 seconds; the persistent-job control took 3.54 seconds.
These timings are observations, not new test thresholds or performance claims.

Python call tracing confirmed `reopen_numerical -> read_result/read_derived`
and `compare_quantity -> measurement_sources/experiment_reference` in
`numerical_program`. Counts span several independent operations and are not
counts of redundant validation. The category export is a transport fixture;
role decisions are scripted. This is neither a fresh category-verifier test,
autonomous agent E2E nor evidence of a topological phase. Existing qualified
theory and F-R2 evidence retains its original scope.

No runtime change, established source saving, new environment or retained
large dataset results from this audit. Temporary scientific fixtures are
removed by their existing test owners.

## Subsequent numerical handoff checkpoint

PR #149 head `fee1f339f0cbbdfeccef0891fb70ed31df3403f5` includes the
original-study MES resolver repair after `e6a3b830`. Its
[independent review](https://github.com/TanTsiChen/autoTQFT/pull/149#issuecomment-5942675258)
reports no actionable findings: 596 Python tests, 14 selected DSH controls
and the TypeScript build pass. Its additional ED/native-MPS entropy and
Levin–Wen comparison controls retain parity-unresolved diagnostics. These are
the independent reviewer's results, not rerun by this planning unit. The
remote PR is open and mergeable at this check; main remains `c23e371b`.
No merge, new numerical receiving commit or #136 scientific qualification
is inferred from that review.

Reading the repair confirms that `_retained_mes_bases` now resolves a saved
selection relative to the measurement containing it. Entropy, cut-overlap
and physical-action comparisons share that responsibility; they do not rewrite
original requests. The source-boundary replacement must preserve this join
and its original/history/collision/second-handoff controls. New-request
selection and the interpretation of a retained request are different uses of
one scoped-reference owner, not interchangeable namespaces.

The clean numerical candidate's inventory has 458 executable sources and
226,193 physical lines, counted with the same inventory and `splitlines` rule.
Its gap to 300 /120,000 is 158 sources /106,193 lines. The published baseline
remains 458 /225,332; the increment adds 861 inventoried lines, including its
regression controls. These two counts describe different heads. Neither
changes a release constraint, treats documentation shortening as source
contraction, or establishes that the proposed ownership replacements close
either gap.

Theory remains clean at `c553ba313`; this check finds no newer delivery to
receive. The actionable owner handoff and dependency order are maintained in
[the joint plan](../design/fullchain-p1r-replacement-plan.md#remaining-work-and-handoffs).
