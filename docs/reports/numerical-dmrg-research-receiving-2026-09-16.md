# Numerical receiving and a finite DMRG convergence counterexample

This developer qualification joins numerical delivery `23b67849` with published
main `cc8cf0a6`, including full-chain acceptance of ED P1. It checks existing
public history, unfinished-study continuation and ED/MPS measurements. It does
not qualify an autonomous research episode or the actual C job lifecycle.
Evidence is retained under work key `numerical-dmrg-lifecycle-ujfjimor`, with
merged source frozen in `source-01` before the experiments.

## Receiving scope

The merge preserves both histories and the numerical first-parent ledger prefix.
Eighty-five distinct incoming events are replayed through the ledger writer;
no original event is dropped. The numerical reference consumer uses the incoming shared
pointed-quadratic owner. Current documentation now distinguishes implemented
public MPS tools from still-unqualified C lifecycle and agent decisions.

The merged source passes all 24 MPS tests in 23.479 seconds and all 14 reference
study tests in 0.869 seconds including wrapper cost. Of 135 ED/history tests,
133 pass. Two actual partial-ED tests fail because native PETSc initialization
cannot perform its host query in this execution environment. They are recorded
as environment-blocked, not passing regressions or eigensolver defects.
The three structural inventory/policy checks pass. The earlier ordinary
native gate remains blocked at process inspection; it is not claimed passing.

An actual process-query preflight also confirms the existing C admission and
collection path is unavailable here. No process-inspection bypass, synthetic
collection, manual reservation release or replacement scheduler is introduced.
Direct method execution cannot establish C admission, monitoring or collection.

## Fixed physical problem and original evidence

The control reuses Hu's qualified hard-core-boson 2x2, N=2 MPS/ED evidence, then
studies the same periodic model at 3x2, N=3. Both have filling one quarter.
The larger instance has twelve two-state factors, full dimension 4096 and
fixed-charge dimension 220. One complete dense sector ED reference supplies
all 220 eigenpairs; it is never recomputed during continuations.

This selected small geometry tests an implementation and an informative
convergence failure. It creates no requirement to benchmark every new size.
Four library threads are configured before imports. The experiment allocation
is 2 GB; time and iteration settings bound each requested experiment rather
than act as walltime kills. No target category or desired topological answer
is needed.

The first two finite energies are -7.163805363423437 and -7.163375361569824,
separated by approximately 4.30002e-4. Ground-span distances below refer to
the finite ED ground eigenspace at tolerance 1e-9; they do not identify the
physically relevant topological manifold or thermodynamic GSD.

| Native DMRG trial | Absolute energy error | Distance outside finite ED ground span | Native sweep stable |
| --- | ---: | ---: | --- |
| chi=2, product start | 1.18346 | 0.955458 | true |
| chi=16, refinement of chi=2 | 1.44766e-4 | 0.580131 | false |
| chi=16, independent product start | 1.76926e-4 | 0.641314 | false |

The two fine trials request 24 sweeps and strict native local tolerances. Their
weight in the lowest two-dimensional ED span exceeds 0.99999996. The retained
sweep trajectory has zero reported truncation error and achieved bond 14, but
energy and entropy still move. Small energy error, sufficient representational
bond capacity and small discarded weight therefore do not establish ground-state
accuracy. The coarse trial separately demonstrates a stable inaccurate state.

These completed trials, evaluator failures while inspecting their measurements,
and original binary states survive fresh public research contexts. No partial
sweep or native environment is resumed. `cross-size-06` freezes the four-run
study after all original computation is reused. Selected density/hopping
correlations agree with evaluating the identical MPS vector in the complete ED
basis within 7.5e-16. Every chain-prefix Schmidt probability agrees with direct
dense SVD within 1.0e-15. Thus this control separates state approximation from
measurement implementation. It supplies neither arbitrary-region entropy nor
TEE, MES or modular measurements.

## Matched local solvers and bounded follow-up

A separate, explicit two-run allocation starts both trials from the same
completed fine MPS, retaining chi=16 and requesting 48 additional sweeps.
Only the native local solver differs: TeNPy Lanczos versus full charge-block
Hermitian diagonalization. Both original source and initial MPS stay unchanged.

| Local solve | Absolute energy error | Ground-span distance | Native solve seconds |
| --- | ---: | ---: | ---: |
| Lanczos | 1.26541805e-4 | 0.542376315 | 14.726 |
| Dense charge block | 1.26541963e-4 | 0.542376652 | 5.636 |

The final energies differ by 1.58e-10 and state fidelity is 0.9999999999993348.
Both remain unstable by the native sweep check and fail the original developer
targets of energy error below 1e-8 and ground-span distance below 2e-5. Those
targets are not relaxed. Agreement of these local-solver paths supports slow
global variational convergence as the relevant limitation in this case; it
does not prove every local solve or every DMRG result correct. The small-matrix
timings are not a general solver or hardware ranking.

`local-solvers-03` retains the two final trials and comparison. Their incomplete
convergence is the result of this bounded control, not a reason to change the
standard solver algorithm or run indefinitely when the complete small ED
answer is already available. Setup, operand-shape, history-index and evaluator
serialization failures are retained separately; completed solves are reused
after corrections, never overwritten or silently rerun.

The two finite ED energies per cell are -1.185820631454415 at 2x2 and
-1.193967560570573 at 3x2. Width remains two cells. This is a finite physical
comparison, not two-dimensional bulk scaling, a bulk-gap estimate or a phase
verdict. The MPS state error must remain separate from that size dependence.

## Release consequence

Existing public tools expose the data needed to recognize this failure and
preserve it for later research. This unit adds developer evidence, not a new
solver, controller, role instruction or autonomous-learning claim. The next
dependent qualification remains the real minimal-C lifecycle, followed by the
same numerical role's cost-aware ED/DMRG choices, convergence assessment,
cross-size reasoning and justified stopping. Joint release and advanced MPS
TEE/MES/S/T remain open at the scopes stated in the roadmap.
