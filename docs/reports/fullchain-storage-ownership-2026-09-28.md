# Full-chain storage ownership and receiving

Date: 2026-09-28. Published base: `c802a207`. PR: #99.

## Decision and scope

This delivery addresses full-chain category references and task composition
after PR #95 closed without merging. Numerical state retention, continuation
ownership and execution isolation belong to the separate numerical PR #98.
The resulting contract is in
[lattice proposer storage ownership](../design/lattice-proposer.md#storage-ownership-and-task-preparation).

Independent review of `bb210490` exposed a lifecycle error: byte equality had
allowed historical indices to reuse current task positions. Reimporting a
feedback run with its own inputs then bound history to the current routing
guide. The next round correctly replaced that guide, and the unchanged
integrity check refused the now-stale historical binding before launching the
lattice proposer. Changing other current context reproduced the same cause.

The repair removes that cross-position reuse table. Historical material uses
the existing content-derived historical names and collision checks from main.
Current task positions remain separate, including when bytes match. There is
no mutable-filename exception list, new storage layer or weaker integrity rule.

## Resulting path

- `lattice_program.propose` binds the complete category resource already owned
  by the task. `study_handoff.reopen_proposal` checks those bytes, the original
  task manifest and the verified category. Earlier embedded target assertions
  remain checked without rewriting archives.
- `construction_research.construction_inputs` imports each historical payload
  under its existing `history-<sha256>.<representation>` name. Identical
  historical material reuses that name; a different payload cannot replace it.
  Current briefs, category targets and routing context keep their own names.
  Original records, failures, version links and required checks remain readable.
  Program recall keeps one recorded attempt despite a matching current copy.
- Feedback composes checked input values and invokes the existing task writer
  once. Multi-run collection also validates all selected inputs before one
  publication. The driver no longer creates intermediate `feedback-base` tasks.
- Completed-step recovery checks the destination against its declared sources
  and role outputs before writing or launching. Removing an intermediate writer
  does not remove this caller-owned placement check.
- Each launched role retains an independent snapshot. No shared object service,
  filesystem clone, external-path resolver, automatic cleanup or numerical-state
  owner is introduced. Category serialization and operator thread identity are
  unchanged. This PR has no implementation dependency on #98.

## Review corrections

The [initial review](https://github.com/TanTsiChen/autoTQFT/pull/99#issuecomment-5864849931)
and [independent follow-up](https://github.com/TanTsiChen/autoTQFT/pull/99#issuecomment-5864874563)
also identified three test defects. The prior green selection omitted the
affected category-input test and used a canonical temporary directory that
masked two inconsistent path comparisons.

- New public-worker regressions first failed on `bb210490`: reimported feedback
  stopped at `prepare_research_feedback`; replacing the current target, brief
  and unrelated context invalidated history. Both now pass. Corrupt historical
  bytes still fail, and original run bytes remain unchanged.
- The category compatibility control explicitly covers reference and embedded
  representations, each with current and historical category views. It retains
  changed-target refusal, optional-diagnostic absence, process-free reopening
  and original-byte checks. Legacy coverage no longer assumes fresh proposals
  have an old embedded field.
- The collection mutation fixture resolves both compared paths. Operator-thread
  checks likewise normalize scan keys and lookup paths. No production OS branch
  or changed scientific acceptance rule is needed.

An earlier self-review also repaired recovery output placement before the first
push; its regression remains in this delivery. None of these corrections
authorizes rewriting original scientific archives or ignoring failed bindings.

## Measured scope

The earlier claim that a repeated reference falls from 16 files to 9 is
withdrawn: it depended on the unsafe cross-position reuse. A four-round
registration control now matches main exactly: one current copy and one
historical copy per task, with one historical registration of the unchanged
payload. The complete disposable workflow has 16 reference files in both
variants, preserving every principle, claim, decision and dependency byte.

A separate two-round construction loop uses real Workers with scripted checks
and research choices, comparing the main driver with the corrected driver:

| Quantity | Main baseline | Corrected driver |
| --- | ---: | ---: |
| Completed construction rounds | 2 | 2 |
| Check / lattice proposer invocations | 2 / 2 | 2 / 2 |
| Intermediate feedback tasks | 2 | 0 |
| Retained fixture file bytes | 210,888 | 175,013 |

All four prepared role inputs are byte-identical between these runs. Both end
at `no_check_requested`; neither establishes a physical phase. Counts and bytes
describe disposable fixtures, not exclusive filesystem allocation or promised
disk recovery.

The unchanged proposal-reference implementation also retains the earlier
read-only measurement: an existing 26,383,359-byte proposal embedded a separately
retained 26,125,552-byte category. The resource-reference representation uses
178,011 proposal bytes. The original archive was not rewritten; a multi-revision
regression checks complete readable category input without repeated embedding.

## Validation and limits

- All nine affected proposal, research, handoff, operator and category-input
  modules ran using the ordinary temporary directory: 270 tests in 83.099 s,
  268 passed and two optional PDF/confinement controls skipped. This includes
  real complete-category intake and tiny ED/comparison/feedback joins.
- Five corrected storage and category controls also pass with an explicit
  directory alias. Original corruption and failed-source assertions remain.
- TypeScript build and seven real CLI/DSH worker controls pass with scripted
  models; nineteen unrelated cases were filtered out. No live LLM experiment,
  numerical release qualification or physical-phase claim is made.
- The four-round registration and paired two-round driver controls above pass.
  Temporary fixtures are removed by their owners.

The native Git publication gate remains required on the committed update;
its actual result is recorded on the PR. The first head's green gate was not
sufficient coverage for the omitted lifecycle transition and consumer test.

## Work-unit retention and handoff

Committed regressions and this report are the receiving evidence. Compact
logs and bounded comparison drivers are retained under
`WORK/fullchain-storage-review-6rb56t5_`; initial-head evidence remains under
`WORK/fullchain-storage-q0tv8g1i`. Both reuse the existing source checkout and
qualified dependencies. No credential or environment copy is published.

The numerical delivery and original scientific runs keep their own owners.
Completed test caches can be removed after consumers stop; original research
archives and prepared tasks are not deleted automatically. Publication leaves
PR #99 open for independent review and does not authorize merging it.
