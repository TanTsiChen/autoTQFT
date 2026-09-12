# Fermionic entropy applicability and repeatable external comparisons

Numerical implementation `6caca169` and the qualification-only correction
`68739136` follow the retained
[QuSpin mapping audit](numerical-quspin-mapping-audit-2026-09-11.md).
The correction concerns the physical interpretation of individual solver
columns. It does not change a Hamiltonian, JW string, eigensolver, state frame,
or geometry order. All approximate numerical work remains binary64:
`float64` for real represented Hamiltonians and `complex128` for genuinely
complex Hermitian action. Original numerical evidence remains immutable.

## Measurement behavior

The existing `Geometry` owns finite cell/factor order and its inverse index,
after lattice expansion and before numerical operator construction. This is
shared by all local-space types, state arrays and measurement supports. The
live measurement contract now states the A-before-B graded regrouping and the
requirement to transport the same physical region when the chain order changes.
No second mapping manager or layout representation is introduced.

`ordinary_entanglement` assesses the total parity of each requested solver
column from the product of its local gradings. Both sector weights are summed
directly. The minority-sector amplitude, both normalized weights, normalization
correction and retained state tolerance are reported. This avoids losing tiny
but resolved minority amplitudes through subtraction from one. A minority
amplitude at most the declared tolerance is numerically resolved; this is not
an exact superselection theorem or a separately certified entropy-error bound.

Resolved or ungraded columns return the ordinary full Schmidt probabilities,
entanglement energies and entropy in nats. For a parity-mixed column those three
physical fields are null, `status` is `diagnostic_only_parity_mixed`, and the
original numerical values remain under `schmidt_diagnostic`. The result names
the state kind, subsystem convention and affected column indices. No projection,
parity dephasing, basis rotation or replacement diagonalization occurs. Resolving
parity does not establish complete ground-space coverage, select a physical state
within a degeneracy, construct MES, or justify a topological entropy claim.

The workspace estimate includes the total-parity signs, masks and selected
column plus additional result metadata. This is an allocation upper estimate,
not a new measured large-instance memory bound.

## Qualification and retained original evidence

Focused regressions cover even BCS-like states, odd states, exactly degenerate
parity mixtures, ungraded spins and mixed fermion/qudit local factors. A
4e-9 minority amplitude with a 1e-9 state tolerance must remain unresolved even
when its majority weight rounds to one. A 1e-12 minority is retained numerically
and resolved at that tolerance. Reduced-precision states and tolerances are
refused before conversion.

An actual public worker run receives a legitimate orthonormal parity-mixed
eigenbasis of H=0 at its native solver boundary, validates and archives it,
then measures and reopens the result with replacement solvers disabled. The
physical entropy fields remain null for the mixed columns, and the original
state archive remains byte-identical.

All 42 original audit archives also remeasure without diagonalization. Their
state bytes and every original Schmidt probability, entanglement energy and
entropy are unchanged. Four representations contain parity-mixed test columns;
the original external audit reported three native-convention discrepancies.
Those are different denominators: a parity mixture can happen to give the same
entropy in two conventions. The original failed external report remains failed.

## Optional independent comparison program

`autotqft.realization.quspin_qualification` is a claim-scoped test program,
installed with the separate `requirements-quspin.txt`; no live numerical
consumer imports it. It constructs QuSpin Hamiltonians from physical symbolic
terms. Its Fock map comes from ordered QuSpin creation operators acting on the
vacuum, independently of our interpreter, compiled parity strings or eigensystem.
No phases are fitted to agreement. The complete finite Fock space is retained.

Each cohort contains 14 finite fermion Hamiltonians in three chain orders and
three open 2x2 spin/boson Hamiltonians in two axis orders: 48 comparisons.
The fermion families include real/complex hopping and pairing with density
interactions, explicit open/periodic/antiperiodic closing bonds and controls
with two uncoupled zero modes. Spin-1/2, spin-1 and three-state truncated bosons
test generic geometry and physical-cut mapping. The original matched terms use
seed zero; other seeds perturb the couplings themselves.

At four modes the complete space has dimension 16. The requested two-state
adaptive window uses four working columns, outside SciPy LOBPCG's iterative
condition `5 * working_count <= dimension`. The forced matrix-free API
correctly refuses this configuration. The first qualifier incorrectly required
the same partial-method success at every supported test size; all 42 such
attempts and their already completed dense frames remain retained. The
qualification-only correction still checks the complete spectra, matrix-free
action, states and measurements at this size, and explicitly requires that
method refusal. It separately reports actual iterative solves and expected
refusals. No runtime solver or numerical size policy was changed.

Checks compare complete matrices and matrix-free action, spectra, complete
ground projectors, bounded adaptive low-energy frames, complex overlaps,
primitive creation/annihilation/number operators and CAR. Boundary hopping,
current, anomalous pairing and density probes include expectation and transition
matrix elements. Public onsite/projected and connected-density observations
are compared as well. Deliberately missing JW grading and conjugation must be
detectable; these are negative controls, not alternative accepted methods.

RDM checks use the same physical regions and states across representations.
Parity-resolved columns compare against QuSpin's native partial trace and
entropy; every column, including a mixed one, additionally compares against
independent ordered-creation A-before-B factorization. Original mixed-column
native-convention discrepancies remain labelled diagnostics. The normalized
complete ground projector is independently reduced as a mixed state.

Per-case physical inputs, numerical arrays, measurements, errors and exceptions
are retained. A failed comparison or missing optional runtime never becomes a
skipped pass. The driver records the complete planned case list through
per-case start/return events and emits a final nonzero exit on failure. A bounded
injected-failure probe exercises this observation path without doing science.
Commands and supported sizes are documented in
[Install and operate](../INSTALL_AND_OPERATE.md).

## Actual validation

The retained work key is `numerical-fermion-observables-rlsjg9wb`. It contains
the frozen source copies, exact launch commands, complete progress logs,
original failures, per-case arrays and reports. The optional environment uses
QuSpin 1.0.1, quspin-extensions 0.1.8, parallel-sparse-tools 0.2.5, NumPy 2.5.1,
SciPy 1.18.0 and threadpoolctl 3.6.0 under CPython 3.12.13. All installed package
requirements check successfully. The normal numerical environment is unchanged.

All three final cohorts pass with an explicit four-thread allocation. The
matched six-mode and fresh eight-mode cohorts run from frozen `68739136`;
the corrected four-mode cohort uses the identical qualification source bytes.

| Fermion modes / full dimension | Coupling seed | Complete comparison cases | Actual adaptive solves | Expected partial refusals | Elapsed seconds | Peak RSS, MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 / 16 | 0 | 48 | 0 | 42 | 3.72 | 215.0 |
| 6 / 64 | 0 | 48 | 42 | 0 | 14.61 | 222.5 |
| 8 / 256 | 20260911 | 48 | 42 | 0 | 41.42 | 258.8 |

These are 42 distinct finite fermion inputs in 126 representations, plus the
same three 2x2 spin/boson inputs in 18 repeated representation checks. They are
not 144 distinct Hamiltonians or 144 iterative solves. A further complex
pairing positive control exercises the corrected successful-partial branch;
it is outside this cohort denominator. Each process records native thread
environment and available pool observations; these tiny matrices do not
establish a parallel speedup or guarantee full core utilization.

| Maximum discrepancy over the final cohorts | Value |
| --- | ---: |
| Complete mapped Hamiltonian | 0 |
| Matrix-free action on the complete basis | 1.25e-16 |
| Complete ordered spectrum | 1.43e-14 |
| Complete ground-space projector | 8.34e-15 |
| Partial energies, 84 actual iterative cases | 7.78e-15 |
| Partial residual under the external Hamiltonian | 5.30e-10 |
| Partial ground-subspace leakage | 2.74e-11 |
| Complex state Gram matrix | 1.34e-15 |
| Independent ordered-creation A-before-B factorization | 0 |
| Numerically parity-resolved native RDM | 1.24e-11 |
| Numerically parity-resolved native entropy, nats | 9.69e-14 |

Primitive fermion matrices and CAR agree exactly in the selected order controls.
The RDM comparison is conditional on the reported parity tolerance: a column
can contain a nonzero minority amplitude below 1e-9. Exact parity purity is not
silently substituted for that numerical assessment. All raw mixed-column
factorizations and complete-ground-projector reductions are still checked.
Case reports retain actual errors and comparison tolerances rather than only
the rounded upper values in this table.

The live-code change passes 22 immediate controls and then 208 affected Python
tests on frozen `6caca169` in 34.72 seconds. These cover the changed observables,
physical worker, dense/partial consumers, retained-state handoff, precision,
input and geometry paths. The same snapshot passes ordinary G0/G1 in
283.23 seconds at a measured 2.70 GiB peak RSS with zero swaps. The later
qualification-only correction leaves every live production source and affected
test byte unchanged; its independent comparison branches receive their own
controls. Final lifecycle, gate-entry and validation-policy checks also pass.
G0/G1 is a development check, not external numerical assurance.

The first unit fixture used the wrong physical assignment aliases and was
corrected. Optional-runtime setup exposed a missing threadpoolctl dependency,
now pinned in the optional requirements, and a local macOS launcher dropping
the OpenMP search path through the system timing program. Supplying the path
at the final Python launch fixes the latter; initial import failures remain
execution failures with no computed scientific result. These and the
four-mode partial-allocation mistake are retained separately from the original
fermionic entropy convention diagnosis.

## Scope and remaining work

QuSpin's independent operator and subsystem implementations add assurance beyond
internal dense/matrix-free agreement. Both dense diagonalizers use LAPACK;
this is not an independent eigensolver implementation or a universal theorem
that the adaptive solver cannot miss states. Explicit closing bonds do not
qualify every periodic geometry-expansion rule. Three-state bosons do not
qualify an untruncated infinite local space. These are small full-spectrum
oracles, separate from the retained 3x3 and million-dimensional P1 cost evidence.

General odd-odd fermionic correlators are tested at the operator-kernel level
but still need a public measurement family when a study requires them. Explicit
sector resolution and degenerate-state selection need their own scientific
purpose and qualification. Larger interacting geometry studies, adaptive
coverage tests and finite-size physical interpretation continue under their
existing numerical owners; this increment adds no research manager or C stage.
