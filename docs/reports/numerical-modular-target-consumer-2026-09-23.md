# Measured modular data and conditional TQFT comparison

This numerical work starts from merged PR #65, `6426df9b`. It extends the
existing target-aware comparison owner to consume measured S, relative twists
and S-derived dimensions together. It introduces no eigensolver, physical
operation, scheduler or evidence-binding layer. Full autonomous extraction and
consequential numerical refinement remain separate release obligations.

## Contributor review and scope

Remote branch inspection confirms Hu's origin contribution `56a64531`, his
fork's numerical branch `8b42e385`, and Xiao's origin contribution `1c09ca95`.
The fork's default main is a different, older project branch, not a numerical
update. The selected sources are unchanged from the previous numerical review.

Hu's `ModularAlignment.jl` distinguishes original overlaps, phase/label
alignment, Lowdin and polar outputs. His honeycomb reference retains both
vacuum branches and prohibits choosing a twist by theory proximity. Xiao's
`dmrg_calculateT.jl` distinguishes the physical ket action, its inverse-twist
word, full matrix and diagonal fit; his executed partial T result does not
become a completed benchmark. These distinctions are adopted. The consumer
does not import their model-specific schedules, permissive conjugation search,
matrix repair or walltime stopping policies.

`compare_quantity(quantity="modular_data")` reads an existing extracted S or
`U*S^-1` decomposition. One explicit target-index correspondence applies to
S, relative twists and dimensions. Generator directions are supplied physical
interpretation hypotheses, not selected by matching the target. The consumer
keeps every vacuum branch, all source diagnostics and complete complex
discrepancies. It transforms the exact target for an inverse convention;
measured finite matrices are unchanged. Missing correspondence/directions,
wrong rank and unextracted two-cut S remain unresolved. Supported exact public
encodings include retained strict-V4 rationals and current algebraic data.

An optional discrepancy tolerance is not a state or observable error estimate.
The conditional ratios `d_a=S_va/S_vv` and `D=1/S_vv` retain complex finite
errors and share the S measurement's uncertainty. They are not additional
independent measurements. A close conditional branch does not identify the
vacuum, chirality, complete ground span, physical operation or thermodynamic
phase. This increment has no target input on the numerical measurement side.

## Qualification evidence

The initial ten focused tests pass. Algebra/convention controls use actual
public predictions for toric, Fibonacci, Ising and non-self-dual C4 data, with
candidate counts two, three and four, joint label changes, arbitrary state
phases, forward/inverse generators and a non-first target vacuum. Negative
controls cover identical magnitudes with wrong chirality, wrong label order,
missing directions, finite nonorthogonality/leakage, complex dimension errors,
zero/tiny denominators, mismatched rank and unsupported physical interpretation.

Actual small ED and native TeNPy MPS controls measure MES/three-cut S and a
generator projection, then pass through text-only numerical history, target
comparison, reopening and proposer feedback. The later consumers prohibit new
solves and state loads. These rank-one controls qualify composition, not a
topological phase; nontrivial data are tested separately.

Original Hu honeycomb MPS measurements `m0011` and `m0016` are compared through
a real retained category's public interpretation and the public comparison and
feedback writers. All four label-hypothesis comparisons reopen. Independent
direct-entry phase arithmetic agrees within `2e-14`, and 32 original numerical
and category files remain unchanged. No state is loaded or solved. For `m0016`,
the two twist discrepancies are about `0.0046422` and `1.9997267`; original
leakage and unresolved modular interpretation remain. This is a developer
consumer qualification, not a new autonomous research result.

Two initial test failures are retained: the first exposed the missing legacy
public rational decoder, now fixed; the second used an unsupported two-factor
MPS control, corrected to four factors without changing production DMRG.
After those corrections, all 237 affected tests pass on executable
`d690bc82` (50.537 seconds). The first actual role exposed a DSH-only schema
failure before inference: the two direction enums lacked an explicit string
type. Adding that type fixes the live interface; Python schema validation alone
had not qualified it. The original failed startup is retained.

The actual `gpt-6-astra` / `max` target-comparison role completes in 723.541
seconds. It receives the original study and typed prediction, not developer
comparison answers or selected measurement identifiers. It chooses the final
retained measurement, evaluates both vacuum/label hypotheses with the correct
inverse-T convention, and records eight quantity comparisons plus 17 scoped
interpretation rows. Independent raw-entry phase arithmetic reproduces its
modular comparisons within `2e-14`. All eight quantities reopen and enter the
feedback task without a state load, solve or comparison recomputation.

The role distinguishes its `1e-6` target-discrepancy criterion from state error.
It retains the nearer twist difference `0.0046422` without choosing that vacuum,
and preserves the alternative difference `1.9997267`, finite overlap, physical
leakage and unqualified state/coverage evidence. It also checks historical
GSD/gap/geometry and finite entropy evidence. Its final interpretation is
insufficient data, no phase-level directional evidence, multiple compatible
hypotheses and analysis sensitivity. This is useful adverse interpretation of
real data, not a successful accurate T measurement. Positive finite extraction
and consequential refinement remain supported by the separately qualified
original checkerboard, entropy and exact controls.

A separate actual proposer feedback role completes in 232.789 seconds. It
reads the original numerical study and separate comparison, preserves the
unchanged Hamiltonian, and chooses `continue`: first qualify candidate-span
accuracy/coverage and distinguish variational mixing from physical geometry.
It does not select a vacuum by target proximity, demand two states, prescribe
numerical parameters or infer a phase. This is a consequential recorded next
question, not an executed new study. Both role ledgers retain zero request
errors. The first feedback-launch attempt omitted the launcher's required task
text and exited before inference; the corrected command and original failure
log remain. No production launcher change was needed.

Independent public receiving reopens 175 original numerical resources and all
eight comparison quantities, validates the actual feedback, and checks 21
report links. All 592 protected textual evidence files remain unchanged; no
state is loaded or solved and no completed comparison is recomputed. Original
scientific states and their bindings remain with their source studies. The
benchmark proposal was reused by the developer without a new independent
source-conformance check, so this is a numerical/comparison/feedback consumer
qualification, not a newly qualified autonomous proposal episode.

Ordinary G0/G1 passes on the same frozen executable source in 1,683.777
seconds. These development invariants do not supply a phase or release verdict.

## Scientific review and lifecycle

The production increment stays in one existing comparison owner. Its purpose
is to make existing measurements usable in the category-to-lattice feedback
chain, not to obtain a favorable answer for this model. Generalization tests
vary the mathematical assumptions; actual ED/MPS and original Hu readers test
the runtime chain. A successful source-model replay alone would not qualify
the wider scope. Existing extraction, precision and research evidence is reused.

Evidence and scripts are under `WORK/numerical-modular-consumer-u9l6dke2`.
The existing qualified numerical environment is reused with four threads.
Original scientific states, source studies and exact category remain read-only;
no new retained state archives or expanded source copies are created. After all
workers and observers end, byte comparison permits removal of four
duplicate task-staging directories and the two completed disposable harness
homes: 67,147,991 bytes. All 886 protected retained files remain unchanged, and
the public consumers reopen after cleanup. Canonical role transcripts, original
failed-start logs, qualification scripts/results and scientific evidence remain.
The existing numerical states, category and shared runtime remain dependencies;
no receiver currently depends on the removed copies. Git retains the exact
producing source. This unit is locally closed; publication and independent
full-chain receiving remain separate.

## Next numerical work

This closes the measured-data-to-target consumer; it does not close the entire
extraction release.
Reuse the [existing evidence audit](numerical-topological-extraction-precision-2026-09-22.md)
and actual warm-refinement episodes to identify a concrete remaining capability
before allocating a new experiment. Prioritize state/observable accuracy,
physical subspace and operation applicability, and consequential numerical
refinement or a justified stop. Do not prescribe a favorable vacuum, relax an
accuracy requirement or require each new size to replay a benchmark.

The actual comparison also lists ancillary unmeasured responses among possible
future evidence. Those are not added to the numerical release requirements:
Hall/thermal-response development, general transport and microscopic F/R remain
outside the declared scope. No scientific result is silently upgraded or deleted
to simplify the record.

## Target-free measured dimensions

The quantity-level review on 2026-09-24 found that the existing ratio
calculation was available through target comparison but absent from blind
measurement output. The numerical owner now provides `dimensions_from_s`,
shared by that comparison and the existing three-cut/generator measurements.
Three-cut output retains every vacuum-column hypothesis; generator output
uses each already-retained branch. Unresolved two-cut overlaps still supply
no S-derived dimensions. No target, new measurement request, controller or
physical action is introduced.

The function preserves the complex ratios, denominator magnitude and vacuum
row diagnostics. Its optional absolute S-entry error assumption gives
conditional complex-disk bounds, including the correlated vacuum ratio of
one. A denominator compatible with zero has no finite bound. Automatic
measurement output leaves this error unknown: numerical/extraction/comparison
tolerances are not used as S-accuracy estimates. Small finite denominators and
overflow remain explicit. The [numerical contract](../design/first-round-numerical-protocol.md#topological-comparison-boundary)
states the formulas and their limits.

Qualification on local source over `a1b33e91` includes:

- Abelian, Fibonacci, Ising and complex five-column algebra controls, moved
  vacuum labels, nonreal finite defects, small/zero denominators and explicit
  perturbations. The exact rational reference evaluates ratios of the
  retained binary64 inputs independently of NumPy complex division.
- Actual small ED/native-MPS measurements, target-free reads, historical
  measurement reuse, comparison and feedback. All 251 affected tests pass in
  48.201 seconds including startup. The initial 39-test run exposed rejection
  of a NumPy binary64 error scalar; accepting that double-precision scalar
  fixes the numerical function while lower precision remains rejected.
- Eleven original Hu ED/native-MPS measurement files, with 22 vacuum
  branches. Maximum ratio error against exact rational arithmetic is
  `2.22153e-16`. The control takes 0.532 seconds including startup, with about
  126 MB peak RSS; no state load, solve or source-file change occurs. Original
  S, relative twists, finite defects and interpretation statuses are unchanged.

For example, the original finite Hu ED generator branch gives a nonvacuum
ratio about `0.980261` and total ratio `1.396849`; the other vacuum hypothesis
differs. These remain finite conditional ratios, without clamping to expected
dimensions, selecting a vacuum or claiming bulk topological data. Algebraic
agreement does not settle the input S uncertainty.

`WORK/numerical-measured-dimensions-lwgzb7y1` retains the initial failure,
corrected test logs, original-data probe and results, and recoverable source
patch. The existing runtime and original states are reused; ordinary test
outputs are cleaned by their fixtures. No duplicate states, expanded checkout
or new autonomous episode is created. The ordinary gate already running on
`a1b33e91` does not qualify this later source change. Focused precision and
applicability work, general-task acceptance and final delivery remain separate.

## Discrimination uses the measured predictions

The next consumer audit reproduces a scientific-feedback obstruction on
2026-09-24. The assessment check for equal predicted quantities reads only
`predicted_dimension` or `predicted_gamma_nats`. Two modular-data comparisons
have neither field, so both appear equal even when their full complex S or
relative twists differ. This does not change a measured matrix; it wrongly
refuses a scoped interpretation before that interpretation can reach feedback.

The existing assessment owner now compares the predicted quantities actually
paired with the retained observation, in the measured column order and stated
generator directions. It includes S, available relative twists and conditional
S-derived dimensions, retaining vacuum-branch distinctions. It does not inspect
unmeasured target quantities, search labels, grade scientific adequacy or
introduce another classifier. Equal measured predictions still cannot support
a distinguishing claim, even when names or category records differ.

Focused algebra controls cover distinct complex S, distinct twists with the
same S, identical predictions under relabelling, inverse-twist conventions,
S-only evidence and omitted generator directions. In particular, different
theoretical twists cannot distinguish hypotheses if T was not compared.
The first test fixture omitted its alternative's source record and failed
before reaching this check; after fixing that fixture, the base implementation
fails specifically for distinct S and distinct T. The correction passes ten
focused tests, followed by all 182 affected handoff, category interpretation
and feedback tests in 101.957 seconds, including actual ED/native-MPS
consumers. No measurement implementation is changed.

The public-API reproduction reuses the original Hu honeycomb MPS measurement
and existing verified category. Two conditional operation-direction hypotheses
produce twist discrepancies 0.0046422148658 and 1.9999946124530 in the same
fixed label/vacuum branch. The base refuses the assessment as equal-prediction
evidence. The corrected consumer rejects the equal-prediction adverse control,
then accepts the explicitly scoped distinct-prediction comparison; all three
quantity records reopen and enter the feedback task. This is a finite
comparison-consumer control, not selection of the physical vacuum or a
topological phase. The original `unresolved_modular_interpretation`, leakage,
state-precision and finite-size limitations remain. The original 198 input
files are unchanged, with zero state loads or solves. The corrected run takes
0.918 seconds including startup and peaks at 269,910,016 resident bytes.

`WORK/numerical-modular-discrimination-j1btvdlv` retains the original refusals,
corrected controls, original-data receiving and source recovery information.
The runtime and scientific sources are reused. Byte checks permit removal of
42,066,340 duplicate staging bytes; the retained comparison still reopens and
all three quantities remain in the 209-file feedback input. The completed
preceding gate's pristine expanded source is also removed after its compute
and observer end, retaining its Git revision, logs and result. This increment is independent
of the ongoing general numerical studies and does not qualify their final
analysis or autonomous use of the correction. The preceding `dd667d12`
ordinary G0/G1 passes in 1,755.108 seconds with unchanged source; qualification
of this later implementation remains separate.
