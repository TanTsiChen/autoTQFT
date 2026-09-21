# Numerical scientific-input and execution lifecycle audit

This development audit examines PR #58 at
`2752e4db0b1adedef37747d63a76ef6c7a9a7426`, from physical input and ED/MPS states
through derived measurements, C submission, continuation, collection, frozen
analysis and the numerical agent's existing review loop. It combines source
tracing with actual public Worker/C calls, native MPS calculations, failure
injection and the actual DSH composition. The initial audit left production
implementation unchanged; the subsequent repair is qualified below.

**Five implementation findings were open at that audited head.** The previously reported missing
MES dependency also affects native MPS and sector coverage, and can return
incorrect scientific output before later reopening rejects it. Four additional
findings concern changing research context and incomplete preparation or
collection. One retained adaptive test also asserts the retired interpretation
of an estimate as a refusal threshold. Passing the existing controls does not
close these findings or qualify stable release. The
[correction qualification](#correction-and-qualification) records their closure.

This is a lifecycle and scientific-evidence audit, not a new model study,
universal algorithm proof or a new LLM-capability experiment. Numerical methods,
contraction formulas and the target-exposure policy are not redesigned here.

## Scope and actual controls

| Boundary | Owners traced | Checked behavior and result |
| --- | --- | --- |
| Physical definition and numerical exposure | `numerical_input`, `prepare_task`, `task_inputs` | Physical model/geometry and explicit research inputs remain distinct; changed tasks and undeclared target fields are rejected in the existing public controls. |
| ED/MPS experiment and state | `numerical_program`, `low_energy`, `low_energy_run`, `mps`, `numerical_precision` | Dense/partial/native-MPS records retain double precision, physical ordering, selected sectors and original state references. Adaptive/partial-return and precision controls preserve their distinct claims. One estimate-refusal assertion is stale, as detailed below. |
| Derived numerical evidence | `observables`, `topological_observables`, `mps_observables`, `compare_sectors`, `finite_size`, `read_derived` | Existing controls exercise finite entropy/TEE, MES/action applicability, physical leakage, seven finite local-space families, explicit state/column selection and scoped size analysis. New probes expose F1 and F2 at the dependency/snapshot boundary. |
| Prepare, submit and wait | `numerical_jobs`, `numerical_execution` | Existing tests exercise detached execution, unchanged waiting requests, estimate revision, monitoring failures and thread configuration. New probes expose F4 and F5 before connection acceptance. |
| Collect and reconnect | `StudyJob`, `Session`, `study_handoff` | Existing tests exercise producer/output tampering, terminal failures, original source identity and historical reads. New probes expose F1 and F3 before result delivery or completion publication. |
| Agent and full-chain consumers | `dshworker`, DSH `run-surface`, comparison/handoff/report readers | Actual scripted DSH composition passes. Replaying the actual failed-collection ledger makes the review loop return without inspecting or reminding; downstream reopening rejects the stale scientific outputs, but only after the numerical role could read them. |

The ten main suites ran **395 tests, all passing**, in 163.58 seconds:
`numerical_jobs_test`, `numerical_program_test`, `study_handoff_test`,
`numerical_execution_test`, `partial_study_test`, `mps_test`,
`mps_observables_test`, `topological_observables_test`, `finite_size_test` and
`low_energy_run_test`. The reported maximum child RSS was 405,405,696 bytes;
this is a test-driver observation, not an aggregate pool peak.

The additional adaptive/precision run passed **39 of 40 tests**; its one failure
is T1 below. TypeScript build and all **20 actual DSH composition controls**
passed. Those use real harness/worker/C execution with scripted model replies.
They do not count as new scientific LLM runs.

Two original Hu fermion role studies reopen with solving and state loading
explicitly disabled. All **197 original files** remain byte-identical; fresh
zero-solve history contexts remain usable. These particular completed studies
do not exhibit the newly reproduced failures.

## F1: measurement reuse and collection omit derived scientific inputs

Priority: repair before further release qualification. This extends the
independent PR finding; the ED, MPS and sector manifestations share one cause.

At `numerical_jobs.submit_measurement` lines 199–204 and `_submit` lines
221–223, reuse compares the request and original solve sources. A selected
MES or sector resource's identifier is present in the request, but its content
binding is absent from that comparison. `prepare_measurement` freezes those
derived bytes in its text catalogue; freezing alone does not make them part of
reuse identity. `_collect_measurement` lines 467–481 checks original solve
sources, request and task inputs without joining the selected derived records
to the receiving context.

Actual reproductions:

- **ED:** solve the four-dimensional two-spin `-ZZ` control; retain its two
  ground-state columns. Fork a checkpoint preceding MES. Each branch creates
  `measurements/m0001.json`, selecting a different pure column through the
  ordinary `state_coefficients` input. The same declared local `Z` action has
  current direct result `-1`, but submission reuses the old job and collection
  returns `+1` with status `computed`.
- **Native MPS:** two actual four-site Ising DMRG trials, seeds 0 and 2,
  `chi_max=32`, `svd_min=1e-14`, at most 16 sweeps, supply the same candidate
  span. Two MES searches at seeds 3 and 4 produce different ordered bases at
  the same resource name. Direct current-basis projection is approximately
  `diag(1,-1)`; the reused job returns approximately `diag(-1,1)` and binds the
  old MES bytes. Basis ordering is part of the declared measurement: this
  observation does not assert different basis-independent physical phases.
- **Sector coverage:** retain both momentum blocks of the 2x1 binary-cell
  fixed-charge control. In one continuation compare both blocks; in another
  compare only the block containing the selected first column. The source
  state and entanglement request remain the same, but the sector comparison
  differs. The reused measurement reports `complete_partition` and
  `lowest_indices_checked=true` where the current comparison reports
  `global_coverage_unresolved` and `lowest_indices_checked=false`.
- **Missing dependency:** collecting the original MES-derived job from the
  pre-MES checkpoint without recreating MES still returns `computed`. The new
  measurement occupies `m0001` and refers to the old MES under that same name;
  it cannot be reopened as a valid study.

All incorrect continuations are rejected by later `read_derived` checks.
That prevents their ordinary frozen handoff from succeeding, but does not
protect the numerical agent from the already returned matrix or coverage claim.
An unchanged continuation with the original MES bytes correctly reuses its job
and reopens; that positive behavior must survive correction.

Minimum repair: bind the actually selected MES/sector evidence, including its
original scientific dependencies, in the existing request preparation and reuse
boundary. Check that same dependency set before collecting scientific output,
including collection selected directly by job ID. Use the existing derived
evidence reader; do not introduce a second object-ID service, hash the entire
session as scientific identity, or silently rewrite original producer output.

## F2: completing a pending sector invalidates an earlier valid comparison

Priority: repair alongside F1; this affects ordinary progressive research.

`_sector_comparison_source` lines 3135–3138 and `read_derived` lines 3278–3280
reconstruct an old comparison's sources from the *current* catalogue.
`_sector_inputs` includes every now-available run. The original comparison
instead records which sector outputs existed when it was made.

The public reproduction uses a three-site spinless-fermion control. Prepare
charge sectors 1 and 2, solve sector 1, and compare both, retaining sector 2 as
pending. The research checkpoint reopens. Solve sector 2 successfully: reopening
now rejects the original comparison as having changed a source. A new explicit
comparison does not repair the study because the old comparison remains in its
required history. Its original bytes have not changed. No injected failure,
manual artifact modification or checkpoint fork is involved.

This prevents legitimate follow-up research and immutable history export.
It does not establish an incorrect eigenvalue. The repair should validate the
old comparison against its recorded source snapshot, preserving the original
absence/unresolved scope. A new comparison may use later results. Reopening
must neither retrofit new evidence into the old result nor reject old evidence
merely because new computation completed.

## F3: collection publishes completion and files before the join succeeds

Priority: repair the complete collection boundary for solve and measurement jobs.

In `StudyJob.collect`, line 410 records a non-null collection before reopening
the producer or retaining its scientific evidence. An injected transient read
failure during that actual ED collection produces a tool error, yet the normal
worker checkpoint saves a collection with no source. Reopening refuses it.
Retrying in the still-live process succeeds, so the failure does not require
recomputation; it becomes unrecoverable through the advertised checkpoint path.

The actual DSH `reviewNumericalJobs` function was exercised with that failure
ledger. It made only the initial `ledger` call and issued **zero reminders**:
its terminal test treats a non-null collection as completed work. The erroneous
publication thus reaches the agent's operational behavior.

There is a second partial-publication point in `_collect_measurement`:
line 491 installs the completed output directory before lines 499–504 store the
measurement and provenance. Injecting a failed catalogue write leaves the
retained archive at its final destination. After the write failure is removed,
ordinary collection retry fails at the existing destination; the current
checkpoint itself still reopens. This is particularly relevant to recoverable
storage errors. The successful C result remains intact.

Minimum repair: perform dependency/result validation before publishing
completion; retain files with a retryable, checked transition and update the
ledger/`collected` state only after all required evidence exists. Reuse the
existing temporary-directory and atomic-write mechanisms. Do not add a generic
transaction manager or weaken the immutable-reader checks.

## F4: incomplete C preparation strands the original request identity

Priority: repair before claiming reliable submission retry.

`LocalExecution.prepare` creates the final job directory at line 467 before
freezing input/source files, runtime metadata and `request.json`. A controlled
runtime-description read failure after staging leaves one partial directory
without a valid request. The connection correctly remains unchanged, but the
next identical public submit tries to prepare the same deterministic ID and
fails because the directory already exists. Removing the original failure does
not restore retry. No worker was dispatched.

Minimum repair: stage and validate a preparation before publishing its final
directory, or clean up only a demonstrably unaccepted preparation owned by that
call. Preserve accepted/dispatched work and fail safely on foreign content.
The existing connection-validation fix remains necessary; it does not cover
this earlier directory-publication boundary.

## F5: unrelated context prevents recovery of a fully prepared measurement

Priority: resolve with F1's dependency boundary.

After C preparation succeeds but before the connection accepts it, `_submit`
lines 236–242 recovers by comparing every staged input byte against a newly
built payload. That payload includes all current experiments, runs, derived
records and text resources, including unrelated observations.

The reproduction injects a failure immediately before accepting a prepared
entanglement job, makes another independent entanglement observation, then
retries the original unchanged request and source state. Recovery rejects it
with `A previous preparation differs from this calculation.` The same scientific
request would be reused after connection acceptance, where the narrower check
from F1 applies. The two preparation states therefore use inconsistent notions
of identity.

Minimum repair: recover the original frozen payload after proving equality of
its actual scientific inputs, through the same owning boundary used for normal
reuse. Incidental catalogue changes must neither invalidate unchanged science
nor conceal changed MES/sector inputs. No broader checkpoint prohibition is
needed.

## T1: an adaptive test still demands an estimate-based refusal

`adaptive_low_energy_test.py:415–429` first checks genuine native iteration
exhaustion, then sets a memory prior one byte below an estimate and expects
`ReferenceUnavailable` before calling SLEPc. The latter assertion conflicts
with the current requirements-only design and fails on this head.

A separate actual 256-dimensional solve at exactly that prior returns four
states and passes returned-pair checks. Its four energies agree with full dense
diagonalization to a maximum absolute difference of
`5.329070518200751e-15`. Its spectral window remains explicitly unresolved;
the comparison does not promote coverage.

Update the test to qualify those two distinct behaviors: genuine nonconvergence
retains its partial/unresolved outcome, while a smaller memory estimate alone
does not veto the calculation. Restoring the old refusal would reintroduce a
design violation. This finding is test debt, not evidence of a new wrong
eigensolver result.

## Design assessment and correction boundary

The existing division of responsibility remains useful: numerical methods own
state/measurement semantics; the agent selects and interprets research; C owns
execution; handoff readers validate retained evidence. The failures arise where
the bridge duplicates only part of the evidence check, reconstructs historical
scope from current state, or publishes part of a multi-step result too early.

The audit does not justify a new orchestrator, universal dependency framework,
mandatory measurement bundle, target-informed fitting, or restrictions on
scientifically needed calculations based on resource estimates. It does require
testing composed transitions, including same input versus changed input,
progress after an unresolved result, and retry after a recoverable failure.

The [roadmap](../ROADMAP.md) owns repair priority. Acceptance must include:

- ED, native MPS and sector-dependent measurements either use the current bound
  inputs or reject mismatches before returning scientific output;
- identical selected inputs remain reusable despite unrelated observations;
- an earlier incomplete sector comparison remains unchanged and readable after
  the missing run completes, with a separately recorded new comparison;
- failed preparation/collection leaves the accepted connection and checkpoint
  usable, and retry collects the same original result without another solve;
- agent reminders follow actual uncollected work and typed nonresults remain
  distinct from scientific refutation; and
- original completed studies and their byte bindings remain intact.

## Evidence and storage lifecycle

`WORK/numerical-lifecycle-audit-33cpvo6h` retains executable probe scripts,
machine-readable findings, original failing logs, passing-control logs and
runtime observations. `probes-v2.log` reproduces ED reuse and preparation/collection
failures; `extended.log` records sector progress, coverage and collection retry;
`native-mps-probe.log` records the native MPS extension;
`harness-probe-result.json` records the reminder consequence. `baseline.log`,
`adaptive.log`, `harness.log`, `historical.log` and `estimate-behavior.log`
preserve the distinct verification scopes.

Two initial probe setup limitations remain recorded: the first ED probe used
one MES start, below the public minimum of two; the first MPS probe used two
starts that produced no qualified basis. Corrected probes use the valid minimum
and the existing eight-start native control respectively. Neither setup failure
is counted as an implementation finding or hidden by overwriting its log.

The qualified environment and source checkout were reused. Test workers consumed
unchanged executable source. Temporary task, C snapshot and contraction outputs
were removed by their owning fixtures after worker completion. Original Hu
scientific studies remain at their protected locations. No source checkout or
environment copy, large-size model campaign, new LLM invocation, remote comment,
push or merge is part of this audit.
All audit compute and passive observation windows are closed. The retained
audit directory occupies about 1.76 MiB; its file bindings and dependency/cleanup
record are in `evidence-files.json` and `storage-closeout.json`.

## Correction and qualification

The correction is a numerical lifecycle change on top of `2752e4db`, delivered
through PR #58. All five reproduced implementation findings and T1 are closed
within the checked scope. The affected production owners remain
`numerical_program`, `numerical_jobs` and `numerical_execution`; no new module,
state identifier, artifact schema, controller or eigensolver is introduced.

`measurement_dependencies` uses the ordinary source resolver to capture the
original references actually read for selected MES/sector evidence, including
underlying physical and spectral sources. `measurement_identity` applies that
same selection to a frozen C payload. Submission, already-accepted reuse and
recovery before connection acceptance use the selected scientific identity.
Recovery retains the original payload when only unrelated catalogue entries
have changed. Collection checks the receiving context's dependencies before
returning a result, including a request made directly by job ID.

The actual ED and native-MPS controls now produce the current declared-basis
matrix through both direct and C execution. Changed MES content at the same
resource name selects a different measurement job; collecting the old job into
that context is refused before publication. Missing MES evidence is likewise
refused. Unchanged original inputs still reuse and collect the same job. The
sector fork retains its current unresolved coverage instead of acquiring an
older complete-partition claim. The original completed C result bytes remain
unchanged in these controls. An old job still belongs to its original owning
context; rejection does not reinterpret or discard it.

The sector reader reconstructs each comparison only from its recorded source
snapshot. Completing the pending charge sector leaves the original comparison,
its measurements and coverage unchanged and readable. A separately requested
new comparison receives the new spectrum. Ordinary freezing and history export
then succeed. Existing controls still reject a dropped or changed original
spectrum, including historical momentum/charge sources.

C preparation stages a complete job privately before publishing its directory.
The collection owner validates the producer first, installs the selected
evidence, and only then updates runs, measurement accounting and collection
status. Recoverable copy/write exceptions remove only that attempt's previously
absent destinations. Real solve, measurement and cancelled-job controls inject
failures after actual output writes, checkpoint the failure, reconnect and
collect the same producer. The compute result is not regenerated. This is
scoped exception/retry qualification, not arbitrary host-crash atomicity across
all filesystem operations.

The actual DSH `reviewNumericalJobs` consumer now receives the ledger and
inspection from an injected real collection failure, inspects the terminal job
and emits one collection reminder. Reconnection then collects the original
result successfully. No new scheduling or scientific-decision policy was
needed. T1 now separately tests actual native iteration exhaustion and a real
four-state solve with a memory prior below the estimate, checked against full
dense diagonalization; the latter retains unresolved spectral-window scope.

| Qualification | Result and scope |
| --- | --- |
| Ten affected Python suites, including nine new lifecycle tests | 404 tests in 182.23 s, maximum child RSS 411,893,760 bytes. All substantive checks passed; one old negative test matched a previous error message. The consolidated reader now preserves that message. |
| Final job suite and that sector rejection control | 46/46 pass in 56.81 s, maximum child RSS 222,691,328 bytes; this overlaps the 404-test run. It also covers the final collection cleanup boundary. Thus all 404 affected controls have passing evidence. |
| Adaptive low-energy and precision | 41/41 pass in 12.04 s; actual standard native solves and full-diagonalization comparison, not just static mocks. |
| Agent review after actual failed collection | Pass: `ledger` and `numerical-study.inspect` are called; one terminal-collection reminder; successful reconnect/collection without a new solve. |
| TypeScript build and actual DSH composition | Build passes; 20/20 controls pass in 65.69 s, maximum child RSS 809,664,512 bytes. These are scripted-model controls using the real composition. |
| Original Hu numerical research | Both studies reopen with solvers and state loads disabled; 197 files remain unchanged. This does not repeat their scientific study or establish a new learning advantage. |

The initial correction-test logs are retained too. One new test initially
compared changing catalogue-memory estimates as if they were scientific output;
another passed the unnormalized fixture model to the history validator. Their
assertions now compare the actual scientific result/source fields and the
owning normalized physical input. Neither was counted as a production finding.

Scientific-focus review: the changes prevent wrong declared-basis matrices,
unjustified coverage and broken continuation. They preserve double precision,
the standard solvers, target exposure, the agent's research choices and
requirements-only resource estimates. The tests exercise changing inputs,
legitimate research progress and recoverable errors across existing consumers;
they do not claim universal topological identification or a new autonomous
research result. Full-chain-owner receiving of the published correction remains
separate.

`WORK/numerical-lifecycle-correction-2t6rblrv` retains the baseline-relative source
patches, exact source bindings, all initial and final logs, real failure/review
observations and result JSON. The qualified environment and existing worktree
were reused; each run used independent external output. Fixture-owned task,
frozen-C and contraction directories were removed after their workers finished.
The protected Hu inputs remain at their original locations. Source is
recoverable from the PR commits and retained baseline-relative patches;
temporary staging is not a permanent scientific archive. Native G0/G1
publication validation and the remote commit are recorded with the PR update,
separately from these pre-commit consumer results.

## Physical evidence reopening

A subsequent [independent review](https://github.com/TanTsiChen/autoTQFT/pull/58#discussion_r4063979630)
identified another failure at `dce6fabd`: live measurement reuse and collection
authenticated cached bytes even when their retained files were missing or
changed. The independent numerical reproduction covers eight adverse boundary
observations: delete or alter a MES file before direct overlap, repeat submission
and collection, and delete or alter a sector comparison before entropy
measurement. All returned success or reused their job while research reopening
failed. Four untouched controls remained reopenable; restoring original bytes
repaired all six modified study contexts. Valid JSON with appended whitespace
sufficed to expose the changed-binding case. These controls demonstrate a false
completion/evidence signal, not an incorrect observable formula or eigensolver.

The correction replaces the session-cache reader and the collection-specific
reader with one `evidence_reader` owned by each public operation. Current files
are checked at first consumption and checked byte views live only within that
operation. Text-only history authenticates its retained `inputs/history.json`
container once without loading an additional full copy. The detached compute
entrypoint explicitly supplies its frozen text inputs to the same reader;
ordinary live calls cannot silently fall back to cached current artifacts.
MES reuse, sector measurements, entropy/correlation/size comparisons and
collection use this responsibility. Repeated collection checks its selected
dependencies too. No new session mode, state namespace, controller, schema or
compatibility wrapper is introduced.

Four new integration tests exercise actual ED, native MPS, frozen C measurement
execution and text-only history. The ED control has dimension four. The native
control uses two four-site Ising DMRG states, seeds 0 and 2, `chi_max=32`,
`svd_min=1e-14`, at most 16 sweeps, and eight-start MES searches. The sector
control uses both momentum blocks of the fixed-charge 2x1 binary-cell model.
Missing or changed dependencies refuse direct measurement, submission reuse
and collection before scientific output is published. Initial collection stays
pending. After restoring exact original bytes, a new worker reconnects and
collects the same job without another solve. Ordinary MES reuse checks each
selected physical text file only once per call. Text-only history needs no
state archive; the history container must remain intact.

| Final qualification | Result |
| --- | --- |
| `numerical_jobs_test`, `numerical_program_test`, `study_handoff_test`, `partial_study_test` | 236/236 pass; 103.46 s driver elapsed, maximum child RSS 381,485,056 bytes. Includes the new ED/MPS/C controls, report consumers, original-history and partial-frame behavior. |
| Actual DSH composition with scripted model replies | 20/20 pass; 67.30 s driver elapsed, maximum child RSS 812,466,176 bytes. No new scientific LLM experiment. |
| Original Hu research evidence | Both studies reopen with solvers and state loading disabled; 197 original files remain unchanged. |

The initial focused seven-test run also passed. One earlier broader command
included a nonexistent `research_report_test` module after 236 passing tests;
report controls actually live in the selected program/handoff suites. The
corrected final invocation passes completely. A package-manager invocation
stopped at an unaccepted dependency-reinstall prompt before any DSH tests; the
already installed Vitest entrypoint then ran the complete composition without
rebuilding the environment. These setup outcomes remain in their original logs.

Scientific-focus review: simplify the resulting complete logic, not merely the
patch. One evidence-reading responsibility replaces inconsistent live-cache
checks while existing numerical algorithms, physical interpretation, agent
choices and requirement-only resource estimates remain unchanged. This unit
qualifies retained-input integrity and recovery, not a new TQFT measurement
algorithm, universal phase identification or arbitrary mid-call host mutation.

`WORK/numerical-pr58-evidence-cache-review-z954yo0u` retains the original probes.
`WORK/numerical-pr58-evidence-reopen-i0uv2eu7` retains the qualification logs,
baseline-relative source patches, source bindings and publication record. The
qualified environment and source worktree are reused. Fixture-owned temporary
studies, task staging, C outputs and contraction data are removed after use;
protected original Hu evidence remains unchanged. Publication uses the native
G0/G1 gate on the committed head, recorded with the remote PR update. Full-chain
receiving remains separate from this numerical qualification.

## Original source files at collection

The [next independent review](https://github.com/TanTsiChen/autoTQFT/pull/58#discussion_r4064430694)
identified an omitted path at `3d803424`: ordinary `experiment_id` and native
MPS candidate selectors have no additional MES/sector dependencies. Collection
compared their cached experiment objects but did not reopen the source files.
The preceding correction therefore qualified selected derived artifacts, not
all original measurement sources.

An independent actual ED/C and native-MPS/C probe reproduced all 20 selected
failure cases: deleting or changing spectra, prefixes or state files before
first or repeated collection still returned `computation_collected=true`, while
research reopening failed. The native probe changed the second MPS candidate,
not only the anchor. Restoring original files repaired every context and
allowed same-job collection and reconnection; the original C results remained
unchanged. This establishes a false completion signal and recovery/handoff
failure, not an incorrect eigensolver or observable formula.

The correction makes preparation and collection share `measurement_source`.
It reopens the original experiment request, physical model and run record, then
checks the same spectrum/prefix/state inventory and partial-spectrum manifest
members that preparation freezes. Collection compares these checked inputs
with the job's original bindings before either accepting the first result or
returning the already-collected response. Existing selected MES/sector checks
share that operation's reader. The reader streams binary archives for their
bindings and shares checked bytes only within the call. Historical text keeps
its original bound container; retained historical binaries keep their source
ownership. No numerical state is deserialized during collection.

Five new integration tests cover **92 adverse cases** across dense ED, native
MPS candidate lists, actual matrix-free partial spectra, historical ED and
historical native MPS. Besides spectra/prefixes/states, the controls delete or
change experiment/model/run records, manifests, archived physical inputs and
the historical text container. Both first and repeated collection must refuse
the invalid source. Failed initial collection leaves the ledger unchanged and
pending; a failed repeat preserves the previous accepted record. Each case
restores the original bytes, reconnects, collects the same job and reopens the
research. Collection is also tested with state loaders disabled and a counter
that requires each selected physical file to be checked only once per call.
A sixth control reconnects without the source experiment's collection: the
measurement refuses with an explicit source-retention error and leaves its
ledger unchanged. Collecting the original source then permits collection of
the same measurement; neither calculation is repeated.

| Qualification | Result |
| --- | --- |
| `numerical_jobs_test`, `numerical_program_test`, `study_handoff_test`, `partial_study_test` | 242/242 pass; 120.75 s driver elapsed; maximum child RSS 385,843,200 bytes. |
| Actual DSH composition with scripted replies and real workers/C | 20/20 pass; 65.87 s driver elapsed; maximum child RSS 812,908,544 bytes. |
| Original Hu research reopening with solvers and state loaders disabled | Both studies reopen; all 197 original files remain unchanged. |

The initial focused run passed eight of nine tests; its new partial-spectrum
fixture omitted the required memory estimate and used zero for the pilot
dimension threshold. The corrected fixture uses the existing public policy
contract, and its focused rerun and complete 242-test run pass. The original
setup failure remains in its log; it is not a production defect or a reason to
change the resource-estimation policy.

Scientific-focus review: repair the complete selected-source responsibility in
the existing owners. The frozen payload and file bindings remain unchanged;
there is no new dependency schema or scientific policy. The source-file review
is retained at `WORK/numerical-pr58-source-review-30k1evl5`; correction logs,
baseline-relative patches, source bindings and publication records are at
`WORK/numerical-pr58-source-fix-8g1qbv4f`. Source and the qualified environment
are reused. Disposable fixtures and their C outputs are cleaned after workers
finish; original scientific evidence is preserved. Native G0/G1 validation of
the committed publication head is recorded with the PR update. Independent
full-chain receiving remains a separate step.
