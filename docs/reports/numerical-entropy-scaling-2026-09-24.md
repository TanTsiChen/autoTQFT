# Retained entropy analysis and numerical review qualification

This developer increment adds an empirical entropy-intercept analysis to the
existing numerical comparison tool. It addresses the gap between recording
finite entropies and inspecting their leading boundary-length dependence.
It does not identify a phase, complete general finite-size analysis or qualify
autonomous selection of the new capability. The active general-task episode
keeps its frozen source and receives no developer scientific continuation.

## Scientific reason and implementation

The reviewed Hu/Xiao experience distinguishes accurate contractions, adequate
states and usable finite geometry. Original Hu evidence already includes good
finite S/twist estimates and entropy measurements; it is not an untested model
catalogue. The [Hu receiving](numerical-hu-benchmark-receiving-2026-09-16.md) and
[native-MPS receiving](numerical-mps-finite-topology-2026-09-21.md) retain their
scopes. In the [entropy-judgment control](numerical-entropy-judgment-2026-09-22.md),
bond/sweep refinement removes large component errors while a microscopic KP
subtraction remains geometry dependent. Those results motivate separate state
precision and physical-size analysis, not another large-size reproduction.

The existing `compare_measurements` accepts `area_law` on entropy region/size
comparisons. `finite_size.entropy_area_law` uses standard SciPy SVD least squares
for `S(length)=alpha*length+constant`. It preserves raw selected values, physical
contexts, every requested range, numerical rank loss and unknown state errors.
The physical length and regime are declared scientific assumptions. No target
category, fitted reference value, state reload, new scheduler or eigensolver
is involved. The report links the original analysis and labels the intercept's
limited meaning.

Self-review corrected an initially excessive restriction: two points determine
an intercept even though their residual cannot test the model. Such a range
is now reported with zero residual degrees of freedom, rather than refused.
Missing points and ranges with fewer than two points remain explicit.
An exactly linear finite series does not establish TEE. State-error propagation,
fit-range spread, fit-model bias and floating-point fitting error remain
different quantities; no total uncertainty is invented.

## Qualification and test selection

| Development claim | Selected validation | Acceptance boundary |
| --- | --- | --- |
| Correct scalar fit and propagation | Independent closed-form intercept/weights, changed length units, exponential finite corrections, a false stable constant, missing/error-less data, two-point ranges, rank loss and invalid coordinates | Focused tests suffice for this arithmetic claim. They do not prove a physical scaling model. |
| Actual ED/MPS and retained-data use | Full ED and native TeNPy on independent Bell dimers, physical-region entropies, public comparison, text-only history and completed reopening | Real integration qualifies method composition without a new autonomous study. The analytic dimer law is a control, not topological research. |
| Original contributor evidence survives | Reopen the original Hu entropy study, compare its retained refinements and refuse treating numerical bond refinement as boundary-length scaling | No new solve, state contraction or altered reference data. This is receiving, not new Hu phase evidence. |
| Temporary waiting and numerical review reach the right consumer | Five adverse review-loop controls, existing cadence/failure controls, actual scripted worker/C dispatch, process separation, reconnection and collection | Mechanical integration is qualified; scripted choices do not qualify autonomous interpretation of the revised reminder. |
| Agent chooses and interprets the capability usefully | General-task autonomous follow-through on a frozen revised source, assessed outside the research context | Still open. A prompt prescribing the fit, a guided successful call or the ongoing episode on older source cannot qualify this new behavior. |

Initial focused checks passed 24 tests with actual ED/MPS computations. The
final broader suite passes all 247 tests with no skips or failures in 83.942 s,
covering finite-size, public numerical, native-MPS and handoff consumers.
Original Hu receiving also passes; exact results and producing-source patch
are retained below.
Early test-driver failures concerned a missing history-reader argument and a
two-site request outside the existing native-DMRG domain. They were corrected
in the test setup without changing production solver behavior or scientific
acceptance thresholds.

Original Hu receiving retains the three finite KP values
`0.02489078295371261`, `0.025026724363886865`, and
`0.025049742197644997` nats. Missing state-error allowances remain missing, and
`thermodynamic_gamma` remains unset. Numerical refinement cannot be passed to
the area-law option as a physical-size series. These are original observations,
not new measurements or evidence for a thermodynamic constant.

## Review-loop correction from actual E2E

The ongoing general-task episode exposed repeated model reminders for an
unchanged, undispatched request waiting on temporary resource occupation.
The harness already retried the same authorized job, but also treated that
waiting observation as a due numerical review. There was no numerical output
to review, and the undispatched job could not accept a normal review record.

The existing loop now retains automatic retries and excludes that unchanged
temporary-wait state from model reminders. Requirement review, initialization,
periodic diagnostics and terminal collection still prompt the numerical role,
including when another job remains waiting. The reminder follows the existing
skill's relevant-diagnostics policy instead of demanding every progress page.
No queue, controller, scientific setting or cancellation policy is added.
The operating guide's obsolete terminal-refusal/manual-retry description is
replaced with the implemented pending-review and active-harness behavior.

All five new adverse tests fail on the old loop and pass on the correction.
TypeScript builds; 11 selected composition controls pass, including three
actual scripted worker/C runs, in 15.658 s. Three additional Python C consumers
pass in 2.377 s, exercising temporary-wait recovery with the original request,
review recording and complete numerical log pagination. These integration
tests do not substitute for general-task qualification of the revised prompt.
The active frozen research episode is not modified.

## Evidence and next boundary

Work key: `WORK/numerical-entropy-scaling-k0462o1f`. `source.json` records the
base `40b45fc93dfebaaf451010e1a8365bde3ecd4752`, changed-file hashes and the
recoverable `source.patch`; `check.py`, `tests.log` and `result.json` retain the
bounded qualification and original-study receiving. The existing qualified
runtime is reused, with four numerical threads configured before imports.
Test states and the receiving staging directory are temporary and removed on
completion; original Hu states and scientific artifacts remain at their
existing owners. No new source checkout, environment or large scientific
archive is created.

`monitor-source.json` and `monitor-source.patch` retain the review-loop
increment; `monitor_check.py`, `monitor-result.json`, `build.log`,
`review-composition.log` and `c-consumers.log` record its bounded checks.
Scripted-run staging and C test states are removed by their existing test
owners; the compact logs and recoverable patches remain in the same work unit.
The changed-file privacy scan, its 20 controls, task-ledger validation,
source-lifecycle inventory, whitespace check and 474 local documentation links
also pass. These checks preserve delivery hygiene; they do not extend the
scientific or autonomous qualification.

The general-task episode is monitored separately through its original observer,
job states and numerical outputs. Job success, an uncollected result, ongoing
model reasoning and a final scientific judgment are distinct states. New
capability evaluation must not steer that episode or relabel its old source as
the implementation under test. Current priorities remain in the
[roadmap](../ROADMAP.md#numerical-topological-extraction-release).
