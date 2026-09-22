# Contributed finite-action comparison and transfer

This work follows review of Hu's finite ED/MES/action evidence and Xiao's
native-MPS measurement and coefficient-handoff experience. The selected gap
is complete complex-matrix comparison by the numerical role: the existing
developer receiving already computes it from physical ray overlaps, but the
public comparison tool only exposed entropy/TEE comparisons. No new solve,
modular-operation discovery or target-matrix fit is needed for this question.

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

## Remaining qualification

Cumulative affected-consumer tests, ordinary G0/G1, original-study reading and
actual numerical-role judgment/transfer are pending on the implementation
commit. The roles will receive original physical results and a finite
comparison question, without the developer comparison answers or a desired
topological matrix. They should choose useful retained calculations, preserve
state/coverage/applicability limits and explain a justified next action or stop.
Existing ED/DMRG selection and warm-refinement qualification is reused; this
unit does not repeat those solved development questions or claim general
self-improvement from one informed episode.

Xiao's replica-SWAP and controlled analysis compression remain reviewed
candidates for a demonstrated measurement need. Neither is adopted by this
comparison change. Further model/size/bond research belongs to the numerical
agent; developer generalization requires its own scoped evidence.

## Lifecycle

Only small scripts, logs and comparison records are new; original states are
not copied. Temporary prepared inputs and failed probe contexts will be
retired after their retained summaries and original dependencies are checked.
The original studies and shared runtime remain dependencies. Final scope,
source, qualification results and cleanup are recorded here at completion.
