# Complete ED cost: Clifford reference action

The first bounded numerical P1 increment reduces the cost of applying the
existing complete reference inverse. It retains the physical Hamiltonian,
double precision, standard Hermitian solver selection, exact count evidence
and adaptive low-energy policy. No new eigensolver or execution framework is
introduced. Larger physical studies and autonomous scientific choices remain
separate work.

Evidence is retained under work key `numerical-p1-reference-f66qn2i8`. The
matched baseline is frozen `40a36d22`; `dab3929f` implements the optimization;
`1aa699d7` additionally releases temporary views at their last use, without
changing arithmetic. `13710dc5` fixes a test startup handshake and retains the
same numerical implementation. All computation uses persistent frozen source copies
and fresh outputs. Original inputs, failures and earlier results are retained.

## Measured bottleneck and implementation

The 18-qubit periodic 3-by-3 input has dimension 262,144. It uses the unchanged
couplings 1/4, 1/4, 1 and field 1/262144, with the existing 8/16/32 adaptive
initial/minimum/maximum counts, two starts, 64 working columns at the final
window, and an 8-GiB method allocation. The default remains SciPy LOBPCG with
its qualified bounded residual-search fallback. PRIMME remains explicit.

In three baseline 16-column reference-action trials, each application takes
1.49--1.51 s: 1.41--1.42 s is the full Clifford transform, while block linear
algebra takes 0.086--0.089 s. Removing the preconditioner had already increased
complete cost in the [preceding comparison](parallel-matrix-free-policy-2026-09-11.md).

The change composes 65 consecutive CX/SWAP operations into ten exact integer
row permutations. It preserves the order and arithmetic of all 43 H and 15 S
operations. Each Hadamard uses one half-block copy; no obsolete view keeps a
previous full buffer alive through the next permutation. Forward permutation
gathers and inverse scatters use the same immutable map. No sector is omitted.

Independent columns execute under the existing dynamic numerical thread grant.
The transform and Hamiltonian action are sequential stages, and no BLAS call
runs inside a transform worker. Available columns and work bytes control useful
parallelism, without a dimension veto or host-specific core classification.
The ten cached maps add 20 MiB to the persistent reference estimate; temporary
scratch remains within the existing four-complex-block action allowance.
Grant, actual maximum workers, transform time and persistent storage enter the
ordinary result costs.

The represented physical Hamiltonian and its solver states remain `float64`.
This particular Clifford reference has genuinely complex transformed blocks,
so its internal coordinates and bases use `complex128`. Integer row maps are
exact indexing data. No reduced-precision arithmetic is used.

## Complete cost and retained output

| Source and grant | Complete solve/save, s | CPU time, s | Peak RSS, GiB | Reference actions, s |
| --- | ---: | ---: | ---: | ---: |
| Baseline, 4 threads | 200.68 | 217.72 | 4.82 | 167.53 |
| Candidate, 4 threads | 77.56 | 191.48 | 4.52 | 44.47 |
| Candidate, 8 threads | 74.24 | 245.49 | 4.80 | 36.67 |
| Final source, 4 threads | 80.96 | 201.27 | 4.43 | 46.96 |

All listed optimized state archives are byte-identical to the baseline, including
all 32 energies and returned vectors. Explicit physical revalidation passes.
The supported q=18 subspace remains supported; its comparison projection
leakage is 5.71e-14. The full returned window remains `partially_stable`.
The q=18 finite low-energy band is not an exact ground-degeneracy or phase claim.

The final four-thread complete trial is about 2.5 times faster. Eight threads reduce
elapsed time only slightly further while using more CPU time. These are
observations on a shared host, not universal speedup or optimal-thread claims.
Allocation remains dynamic. The runtime uses NumPy 2.5.1, SciPy 1.18.0 and
Apple Accelerate; requested-count controls also use PRIMME 3.2.3.

Final numerical source also completes the same four-thread case in 98.80 s
while the eight-thread million-dimensional job is active, using 4.47 GiB peak
RSS. It retains the identical arrays and supported band. This concurrent trial
measures shared-host contention, not an isolated implementation differential.

The million-dimensional 2-by-5 input has a different limitation. Removing only
its accounted weak field leaves 2,048 complete blocks of size 512. Dense complex
reference bases alone require 8 GiB, above the existing 5.25-GiB preparation
allocation and 256-state block policy. Dropping the next coupling group would
violate the perturbation bound. The optimized transform therefore cannot
accelerate this input's current route. Its explicit larger-size replay checks
that the ordinary solver and useful coverage remain intact; it is not evidence
of a transform speedup at that size. Future improvement needs a qualified
reduction in reference representation or complete native solve work, rather
than simply lifting an enumeration cap.

The larger replay completes in 831.91 s with peak RSS 16.81 GiB under its
21-GiB allocation. It performs the same 327 Hamiltonian calls and 17,328 columns
as the retained original run. All returned energies and state arrays are
byte-identical, physical revalidation passes, and q=32 remains supported with
comparison leakage 2.25e-13. The full window remains unresolved. The original
record is 798.03 s including job overhead (796.02 s in the numerical solve);
the new direct solve/save ran alongside the declared four-thread controls.
No larger-size speedup is claimed.

## Accuracy and affected-path qualification

Independent dense-unitary tests cover elementary gates, every three-qubit
Pauli conjugation, twelve random full reference decompositions, and eighteen
additional mixed Clifford circuits. The latter exercise forward/inverse action,
real/complex inputs, noncontiguous/Fortran layouts, and 1/2/4 worker partitions.
Dense positive-resolvent, exact integer block-count, precision refusal, cache
accounting and outstanding-writer failure checks remain mandatory.

The preceding two 522-case backend cohorts have maximum dimension 729; none
enters the reference-preconditioner branch. Repeating only those cohorts would
not qualify this change. The new complete-path controls use four 4,096-dimensional
interacting physical inputs: 2-by-3 and 3-by-2 torus/cylinder geometries, distinct
rational couplings, two real longitudinal fields and two genuinely complex
transverse-Y fields. Seeds 2304--2307 are frozen after selecting the optimization.
Independent full dense Hermitian spectra remain confined to assessment and
explicit fault injection, never ordinary native starts or adaptive choices.

Each input runs both LOBPCG and PRIMME, normally and with deliberately omitted
lowest states or a biased boundary. All 24 baseline and 24 candidate assessments
pass; all 70 baseline useful subspaces are required and retained. Every trial
actually prepares the reference inverse. Some deliberately corrupt native
trials retain honest empty or incomplete nonresults; a pass does not mean all
injected failures recover useful states. Every ordinary trial must retain at
least one independently checked useful subspace.

All 24 saved baseline/candidate frame pairs also pass ordinary archive and
physical-pair revalidation. Their common returned energies are identical and
the maximum retained-subspace comparison leakage is 3.94e-14. All original
artifact bytes remain unchanged; all 24 state archives are byte-identical.

The two P0 plaquette geometries that actually used reference acceleration are
also rerun. Both retain their supported q=2 subspace and identical returned
energies. Comparison leakage is 2.01e-15 and 6.48e-16. Their original archives
remain unchanged; the repeated full solves take 11.51 s and 11.49 s.

The comparison driver initially attempted a maximum over an empty returned
energy array. Its original failure log is retained; the driver now records
empty nonresults explicitly and compares common returned levels only. This
was an assessment-script defect, with no change to numerical acceptance.

The first 310-test run found an existing execution-test race: a child marker
could precede the driver's first published RUNNING state. The fixture now waits
for that observation and holds the stage until an explicit release. Three
repetitions and the two adjacent observation controls pass, followed by all
310 affected numerical and shared-consumer tests on `13710dc5`. The original
failure log is retained. No C production behavior changes.

The final same-input cost confirmation on `13710dc5` runs after this work unit's
other numerical jobs and development gate finish. Other host tasks are neither
gated nor stopped. Its 80.96-s result again retains the byte-identical arrays.
Ordinary G0/G1 also passes on that source. These checks qualify this bounded
cost reduction and its retained finite evidence; they do not close larger
interacting size/geometry research or establish a physical phase.

The independently owned full-chain session has recorded its known-model E2E
calibration at `663b0306`. Its repeated-spectral-payload follow-up remains under
`T-FULLCHAIN-NUMERICAL-EVIDENCE-VIEW`; this delivery changes no shared request,
physical contract or evidence authority.
