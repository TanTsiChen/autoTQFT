# Contributed finite-action comparison and transfer

This work follows the [Hu/Xiao method review and actual honeycomb receiving](numerical-honeycomb-mps-t-2026-09-22.md)
and the [checkerboard refinement](numerical-mps-controlled-refinement-2026-09-22.md).
The selected gap
is complete complex-matrix comparison by the numerical role: the existing
developer receiving already computes it from physical ray overlaps, but the
public comparison tool only exposed entropy/TEE comparisons. No new solve,
modular-operation discovery or target-matrix fit is needed for this question.
Implementation, developer experiments, actual numerical-role use and local
closeout are complete on executable source `fb4ca55e`. This qualifies the
retained finite-action comparison, not arbitrary-model modular identification.

## Implementation and scientific scope

The existing `compare_measurements` now accepts `quantity="action_matrix"`
for two physical actions in retained MES frames. It resolves their original
candidate coordinates and MES coefficients and consumes saved ED/MPS or
MPS/MPS overlaps. Candidate Gram matrices provide already measured within-frame
entries. Missing overlaps are never set to zero. The physical instance, cut,
cycle and literal ket action must agree; an action's original MES binding is
checked through the existing evidence reader.

SciPy's standard linear assignment matches ray-overlap magnitudes. Individual
phases come from those overlaps, not from the action matrices. The original
nonorthogonal MES columns and raw projections are retained. The comparison
returns the full complex difference, Gram difference, finite ray distances,
assignment margin/ambiguity and both original projection diagnostics. It does
not select a vacuum, identify anyons, certify state accuracy or improve the
original spectral/physical interpretation. Raw projections and projections
inside a conditional generator decomposition share this calculation.

This is small-matrix postprocessing in the existing owner. It adds no solver,
state format, execution controller, resource gate, model-specific default or
global binding policy. Double precision and standard numerical libraries are
unchanged. Ordinary historical reading checks the recorded sources without
recomputing this comparison or loading physical states.

## Developer experiments

Evidence is under `WORK/numerical-contributor-transfer-ojjp8ef0`. Existing
source, numerical runtime, original scientific records and retained states are
reused. All numerical processes receive four-thread environments before
library imports. The following are developer qualification results, not new
autonomous-role outcomes.

| Control | Observed result |
| --- | --- |
| Ray/frame algebra | Five controls pass, covering counts 1, 2, 3, 4 and 7, real/complex actions, nonorthogonality, individual phases, label permutations, state perturbations, an incorrect operator with identical entry magnitudes, tied/zero overlaps and inconsistent Gram data. |
| Actual small ED/DMRG public route | One control passes with complete ED, two independently started native MPS, MES, raw/conditional actions, ED/MPS and MPS/MPS comparison, failed physical leakage and text-only history. Comparison/reopening prohibit MPS loading and additional solves. Together the six focused controls pass in 1.299 s. |
| Original Hu checkerboard 4x4, N=4 | The public comparison returns maximum complex-entry error 2.6783792754845717e-5 and Frobenius error 5.35319231852769e-5. The maximum-error statistic differs from the original independent coordinate receiving by 1.43e-15. The selected 1e-4 comparison goal passes; original leakage, MES metric and ED coverage remain. |
| Original Hu honeycomb 4x4, N=8 | The two retained fixed-bond MPS frames give maximum Q-entry change 0.001256453000039595 and Frobenius change 0.001555949792534406. The selected 1e-4 empirical comparison fails. Original subspace leakage and finite-decomposition status remain; no T or phase conclusion is upgraded. |
| Wrong physical operation | The public honeycomb comparison refuses to equate primitive translation with Q. No new MPS or ED state is computed. |

Both original-model comparisons freeze and reopen through ordinary public
readers with zero new solves and zero new physical measurements. Earlier
development probes retain a wrongly selected product record instead of an
overlap, a NumPy Boolean serialization defect and the initially omitted nested
generator projection. These are corrected probe/implementation failures, not
scientific negatives. Original studies and failures remain unchanged.

## Actual numerical-role qualification

Two ordinary numerical roles use the same committed source and existing harness,
each with a fresh output directory and four-thread numerical environment.
They receive the original text histories and finite comparison questions,
without the developer comparison answers or a desired topological matrix.
Both models here are hard-core bosons. Original physical-method hypotheses and
prior interpretations remain visible: these are informed transfer controls,
not cold discovery or a matched causal-learning experiment.

| Actual role | Consequential judgment |
| --- | --- |
| Checkerboard, 680.657 s including launch | Selects the correct four saved ED/MPS overlaps and original MES/action frames. The full complex maximum-entry difference is 2.6783792755059637e-5, within binary64 rounding of independent receiving. It accepts the empirical 1e-4 comparison while retaining the failed original 1e-6 projection check, native warnings, nonorthogonal MES and unresolved ED coverage. It stops this answered question and distinguishes a later state-precision study from a physical ground-manifold study. |
| Honeycomb, 536.872 s including launch | Selects the original pre/post-refinement Q projections and cross-candidate overlap. It finds maximum-entry change 0.001256453000039595, rejects 1e-4 stability, and preserves the useful finite inverse-twist branches and original roughly 0.047 leakage. It does not turn improved energy, close ray overlaps or near-imaginary twist ratios into convergence or phase identification. It stops the qualification and proposes controlled candidate/observable refinement only for a later accuracy question. |

Each role produces one comparison and a frozen analysis, with zero new solves
and zero physical measurements. Both select physical ray correspondence, not
matrix-entry fitting. Checkerboard makes one recoverable no-selector `inspect`
request; the API refuses it and the subsequent guide confirms there are no
current jobs. The transcript preserves this operational mistake. Neither role
uses further numerical work merely to obtain a favorable answer.

Independent public receiving reopens 212 and 181 files, checks the selected
comparisons against developer receiving, and verifies all six generated report
links. Solving, physical-state loading and recomputing the comparison are
disabled during this receiving. Original analyses are unchanged. The actual
analyses, canonical transcripts and numerical reports remain under
`WORK/numerical-contributor-transfer-ojjp8ef0`.

## Cumulative qualification and self-review

All 366 affected tests pass in 203.461 s. The seven modules cover topological
observables, native MPS, MPS measurements, the numerical program, numerical
jobs, execution and study handoff. All five original studies reopen: 781 files
and 35 jobs, including the original failed job, in 15.067 s without new solves,
state loads or current-runtime queries. Ordinary G0/G1 pass in 442.112 s. The
complete qualification driver takes 661.308 s with peak child RSS 2,751,283,200
bytes; that is an observed process peak, not a new scientific limit.

The production change closes a demonstrated interpretation gap through the
existing comparison owner. Standard linear assignment and small-matrix algebra
are enough; no solver, scheduler, state format, generalized binding layer or
model-specific research policy was added. Original source coordinates are
necessary to compare the actual physical rays; they are not another admission
or approval mechanism. Existing ED/DMRG selection and warm-refinement
qualification is reused rather than repeated.

The scoped five-step development unit is complete locally. It establishes
useful informed use on two different finite controls, not general autonomous
learning, accurate universal S/T, complete ground-manifold discovery or a bulk
phase result. Further model, geometry, bond and coverage research belongs to
the numerical role under a separately selected scientific question. Developer
extensions require a demonstrated missing operation or correctness/cost issue.

Xiao's replica-SWAP and controlled analysis compression remain reviewed
candidates for a demonstrated measurement need. Neither is adopted by this
comparison change. Further model/size/bond research belongs to the numerical
agent; developer generalization requires its own scoped evidence.

## Lifecycle

Original states, source and runtime are reused. Seven byte-checked duplicate
input/staging directories and two disposable completed harness homes are
removed: 160,015,596 bytes in total. All 44 protected retained files are
byte-identical before and after cleanup. The successful developer contexts,
actual role contexts, canonical transcripts, comparison records, source scripts,
necessary failed-probe logs and qualification results remain. Both actual roles
reopen and their report links pass again after cleanup. Passive observers are
stopped after their workers finish. Original studies and the shared qualified
runtime remain dependencies; the exact producing source is Git-recoverable.
Publication and full-chain receiving are separate from this completed local
qualification.
