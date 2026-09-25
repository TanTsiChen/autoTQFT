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

## Focused completion of retained Renyi-2 comparison

The quantity-level goal review found an actual consumer gap: ED and native
physical-region measurements already retain both von Neumann and Renyi-2
entropy, but the comparison tool accepted only the former. The existing
`compare_measurements` now selects `renyi2_nats` for refinement, region or
size analysis, including its optional empirical area-law fit. This reuses the
same source, state, region, geometry and historical-data checks. It adds no
entropy algorithm or separate analysis owner.

The independent dimer controls now use unequal Schmidt weights. For each
`-X_a X_b-Z_a Z_b-(Z_a+Z_b)/2` dimer, the exact Schmidt probability is
`p=(1+1/sqrt(2))/2`. Cutting one spin per dimer gives distinct slopes
`-p log(p)-(1-p) log(1-p)` and `-log(3/4)` for the two entropies. Complete ED
and native TeNPy independently reproduce both slopes and a zero intercept.
The public analysis reuses scalars with solving and state loading disabled.
Equal Bell weights alone would not detect exchanging the two definitions.

Historical records containing only von Neumann entropy retain a missing
Renyi-2 value. Parity-unresolved ED/MPS diagnostics remain diagnostics in
both definitions. Existing von Neumann continuity allowances are not silently
applied to Renyi-2; missing allowances remain null. Reopening and text-only
history preserve these meanings. All 282 affected tests pass in 93.608 seconds
on unchanged implementation/test source, with four numerical threads configured
before imports.

Original Hu native-MPS receiving compares two retained states on three cuts
through both entropy definitions:

| Original region index | Von Neumann change (nats) | Renyi-2 change (nats) |
| --- | ---: | ---: |
| 0 | 0.0157492852 | 0.0294248859 |
| 1 | 0.0006548057 | 0.0009136321 |
| 2 | 0.0007217905 | 0.0024090685 |

All six analyses reopen and reach the report consumer, with zero new solves
or state loads. The 129 original resources remain unchanged. Receiving takes
4.745 seconds, with a 366,903,296-byte resident peak. These are finite
refinement differences, not certified errors or new region/width scaling
evidence. The completed consumer does not by itself qualify TEE or autonomous
choice of an entropy definition.

Evidence resides in `WORK/numerical-renyi-comparison-pexm4c7z`: the original
public refusal, changed-source patch, focused and affected test results,
`receive_hu.py`, six comparison records and the report. Early receiving-driver
failures came from duplicate source-copy selection and incorrectly assuming
the current study was the first history entry. The corrected driver uses the
original study and its actual position in the exported history; no production
history or scientific source is changed. Temporary receiving staging is removed
on exit; original states, compact evidence and recoverable source remain.

## Shared native preparation for region entropies

The next focused question concerns the complete cost of multiple physical
regions in one MPS measurement. Inspection of the installed standard native
implementation and an actual comparison show why replacing the current method
with a superficially faster API is insufficient. TeNPy's ordinary regional
density-matrix entropy agrees with the Hu boson controls, but direct use on
disconnected parity-resolved spinless/spinful fermion regions differs from the
qualified graded Schmidt convention by up to 0.0577/0.1231 nats. This is a
contract difference in the attempted substitution, not a TeNPy defect or a
failure in the current production implementation. Canonical preparation also
removes much of the apparent speed advantage for larger bonds.

The implemented improvement therefore retains the existing graded swaps,
native SVD and every nonzero singular value. When several regions need
rearrangement or gauge repair, `entanglement` prepares one canonical copy and
reuses it within that call. Each region still receives its own copy and
independent permutation. A single preparation and already canonical chain
prefixes retain their existing paths. The original MPS, including its gauge,
remains unchanged. Releasing the preceding region before preparing the next
keeps the shared source plus one rearranged copy within the existing
two-copy estimate. No physical decision, resource threshold, public argument
or new measurement method is added.

Matched whole-call timings reuse original Hu states and alternate the old and
new implementations, with three repetitions per route and four configured
numerical threads. Values below are medians in seconds:

| Original input and measurement | Previous | Shared preparation |
| --- | ---: | ---: |
| Honeycomb 4x2, bond 32, seven-term KP | 0.19970 | 0.13158 |
| Honeycomb 4x2, bond 32, four-term LW | 0.07929 | 0.05707 |
| Honeycomb 4x2, bond 46, seven-term KP | 0.20240 | 0.13449 |
| Honeycomb 4x2, bond 46, four-term LW | 0.07966 | 0.05929 |
| Honeycomb 4x4, bond 512, three regions | 1.44372 | 0.62746 |
| Checkerboard 4x4, final bond 154, three regions | 0.19147 | 0.15137 |

Every compared entropy, purity and finite TEE scalar is exactly equal in these
controls; complete Schmidt probabilities also agree, and source tensors and
archives remain unchanged. The comparison process takes 11.594 seconds and
peaks at 611,254,272 resident bytes, including both implementations and test
copies. It performs no new solve or model-size study. A separate adverse
control changes only the internal MPS gauge, then checks physical entropies
against full-coordinate Schmidt decomposition while retaining the original
noncanonical tensors. Existing seven-local-space and parity controls exercise
the shared preparation as well.
All 374 affected tests pass in 188.175 seconds, with unchanged implementation
and test source. They cover native region/TEE/MES/actions, public retained
measurements, actual C jobs, collection and reopened handoff. The current
ordinary repository gate remains a separate pending qualification.

Evidence resides in `WORK/numerical-native-region-method-wrmd6uqr`: native API
and complete-cost experiments, the original-source comparison, matched output,
focused tests and recoverable source. The first exploratory driver used a
four-site reference helper on a sixteen-site control; the corrected driver
explicitly constructs only that affordable finite reference. No production
domain restriction or large-state expansion follows from the test helper.
This is a measured general contraction improvement, not new TEE applicability,
state convergence or autonomous-research evidence.

## Original finite entropy evidence through target comparison

The subsequent applicability review reuses the completed state-refinement,
component-cancellation and microscopic-partition controls. Inspection of Hu's
`tee_from_scaling` workflow at `8b42e385` confirms that it is explicitly
`specification_only`; its useful distinction between direct entropy evidence
and S-derived dimensions is not evidence of an additional completed bulk-TEE
benchmark. Its rejection of two half-torus cuts as a direct scaling fit is
consistent with the current numerical contract. This review supplies no
reason to add another entropy algorithm or repeat a larger model calculation.
The same two workflow files are byte-identical in the inspected Hu and Xiao
refs (`56a64531` and `1c09ca95`); the retained review records their exact hashes.

The remaining concrete receiving question is whether those limitations survive
the actual target-aware consumer and proposer feedback. On `aeb568d9`, a
bounded control sends all five original Hu entropy measurements from the
[finite-entropy study](numerical-entropy-judgment-2026-09-22.md) through the
public verified-category interpreter, comparison, completed reopening and
feedback readers. This includes two separately retained ED states, three MPS
approximations and a changed partition. Numerical state loading and solving are
disabled during receiving, so the test cannot replace the original evidence
with new calculations.

All five comparisons pass. The final MPS/ED difference remains
`8.389244854e-10` nats; the same-state partition difference remains
`0.003987799463` nats. Each comparison retains its original finite value,
target discrepancy and geometry obligation. Missing state-error allowances
remain null, and neither numerical agreement nor target disagreement sets
`thermodynamic_gamma`. Every original entropy term and both region/refinement
analyses reach the proposer unchanged. The public feedback reader also reads
the complete seven-term records, not just the final scalar.

This qualification takes 2.120 seconds with a 220,086,272-byte resident peak,
four configured numerical threads, zero solves and zero numerical-state
loads. All 42 original resources remain unchanged. The scripted assessment
tests retention and delivery of the scientific distinctions; it does not
prove that an autonomous agent will choose or interpret them correctly.
The TEE contraction and receiving claims at this finite scope need no further
implementation change. Physical region/width applicability for a research
claim, useful autonomous interpretation and whole-release acceptance remain
separate obligations. A supported model-level unresolved result is acceptable;
it cannot stand in for an unqualified extraction capability.

Evidence resides in `WORK/numerical-entropy-receiving-p92atph2`: the named
question, `receive.py`, comparison records, scripted assessment and terminal
result. Proposal, comparison and feedback staging is removed on completion;
original science and the verified category are reused at their existing
owners. The initial setup probe assumed a nonexistent numerical ledger path;
the corrected driver uses the public study reader. It did not modify evidence
or require a production fix.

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
