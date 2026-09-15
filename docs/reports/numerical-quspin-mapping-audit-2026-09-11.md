# External numerical comparison and geometry-to-chain ordering

This bounded audit executes QuSpin 1.0.1 against numerical source `0355334f`.
It checks representations, complete and partial eigensystems, state overlaps,
operators and physical-region reductions. It changes no production solver,
Hamiltonian, geometry contract or measurement implementation. Evidence and
standalone drivers are retained under work key
`numerical-quspin-crosscheck-z9eahrof`.

## Existing evidence and the missing external check

Existing local-space controls construct independent full occupation-basis
matrices without calling the lattice interpreter or matrix-free compiler.
They check CAR, adjoints, reversed factor orders, both fermion parities and
negative controls that remove Fock signs. Complete spectra, analytic controls
and deliberately incomplete native outputs qualify adaptive coverage.

The earlier QuSpin reviews inspected pinned source and executed isolated
arithmetic/dispatch helpers. They did not execute its complete matrix backend
or physical partial trace. Internal dense/matrix-free agreement alone also
cannot exclude an error in a shared physical interpretation. This audit adds
an actual external construction and measurement comparison.

QuSpin's public `hamiltonian.eigh` uses NumPy `eigh`, and its `eigsh` wraps
SciPy. Consequently, agreement is not an independent implementation of LAPACK
or a separate guarantee of iterative multiplicity coverage. The independent
operator construction and Fock/subsystem conventions are the main added
assurance. See the [Hamiltonian interface](https://quspin.github.io/QuSpin/generated/quspin.operators.hamiltonian.html)
and [fermion basis interface](https://quspin.github.io/QuSpin/generated/quspin.basis.spinless_fermion_basis_1d.html).

## One instance ordering shared by numerical consumers

The numerical representation belongs after a physical contract is interpreted
on a finite geometry, before Hamiltonian assembly or action compilation:

    physical contract -> finite geometry -> ordered local factors and indices
                      -> dense/sparse/matrix-free Hamiltonian -> states/observations

`lattice.geometry.Geometry` already constructs `factors` and its inverse
`index` from cell coordinates, basis factors and `reference_order`. This is
generic for spins, bosons, qudits and graded fermion factors. The current order
format specifies axis and within-cell permutations; this audit adds no general
graph-layout or snake-order interface.

The geometry remains attached to the ordered factors. A physical bond may be
long range in the chain, and a physical subsystem need not be a chain prefix.
All observations must use the same physical factor identities and local basis
dimensions. Changing order requires transforming states and operators together.
For fermions the transformation is a signed Fock-basis permutation; the inner
product remains the ordinary conjugate inner product in that common basis.
There is no additional JW string in the inner-product formula.

## Actual fermion denominator and independent construction

Four six-mode families use real/complex hopping and real/complex pairing with
density interactions, each with explicit open, periodic or antiperiodic closing
bonds. Two further real/complex controls retain two uncoupled zero modes and a
four-dimensional ground space. These are 14 physical inputs, each represented
in forward, reverse and interleaved factor order: 42 calculations in the complete
64-dimensional Fock space. Neither particle-number nor parity sectors are
discarded. The bonds are explicit finite graphs, not a new test of every
periodic geometry-expansion rule.

The production driver uses the original numerical environment: NumPy 2.5.1,
SciPy 1.18.0, double precision and an explicit four-thread grant. Its adaptive
options are 2/4/6 initial/minimum/maximum returned counts, two starts, 160
nominal iterations, pair tolerance 1e-9 and subspace tolerance 1e-5. The complete
reference is not supplied to the ordinary iterative solver.

The external driver imports no autoTQFT module. It constructs QuSpin operators
from declared symbolic terms and their adjoints. Its basis map is built by
acting with ordered QuSpin creation operators on the vacuum, not by matching
Hamiltonian entries or fitting eigenvector phases. It is exactly unitary.
The initial external environment uses NumPy 2.5.3 and SciPy 1.18.1. Subsequent
geometry/order controls use the repository-pinned NumPy 2.5.1/SciPy 1.18.0;
QuSpin remains 1.0.1. The normal production environment is unchanged.

| Check over the 42 representations | Maximum discrepancy |
| --- | ---: |
| Full physical Hamiltonian versus mapped QuSpin matrix | 0 |
| Matrix-free action on the complete basis versus QuSpin | 0 |
| Complete ordered spectrum | 1.20e-14 |
| Complete ground-space projector | 2.14e-15 |
| Returned partial energies against complete QuSpin spectrum | 7.78e-15 |
| Returned partial residual under the external Hamiltonian | 6.88e-11 |
| Returned ground-subspace leakage | 1.73e-10 |
| Complex state Gram matrix | 4.45e-16 |

Creation, annihilation and number matrices agree exactly for all six modes in
all three orders. Global CAR checks pass. Further comparisons cover boundary
hopping, current, anomalous pairing and density operators, including transition
matrix elements and QuSpin `expt_value`; the production public onsite and
connected-density observations also agree. General odd-odd fermionic
correlations are still outside the public `local_diagnostics` probe family;
testing their kernel representation is not delivery of that measurement API.

## Entropy discrepancy retained and resolved by explicit conventions

Five state columns per representation, including independent even/odd random
states, are tested on four continuous/noncontinuous chain regions. Comparisons
use total entropy in natural-log units (`density=False`) and explicit pure-state
dispatch. Full reduced density matrices and Schmidt spectra are compared in
addition to the scalar entropy. The normalized complete ground projector is
also reduced as a mixed state.

The initial full external assessment has three discrepant representations.
All discrepancies concern individual vectors in the four-state ground manifold
that mix total fermion parity. The largest raw entropy difference is
0.092021595815 and the largest RDM entry difference is 0.534225293673.
These are not roundoff errors. The original `quspin-3/report.json` remains
`passed: false`; it is not relabelled after diagnosis.

Independent diagnosis constructs every A-then-B product ket directly with
QuSpin creation operators. Its RDM agrees exactly with the production graded
factor reordering in all 42 cases. Entropies differ by at most 4.95e-15.
Relative to this A-before-B convention, the native QuSpin reduction carries
the cross-block phase `(-1)^(N_A N_B)`. Explicitly applying that convention
predicts its original RDM to 4.63e-15, including the discrepant states.
Separately labelled, normalized parity components agree with the native
interface to 2.66e-15. No original vector is replaced or projected silently.
The complete normalized ground-projector RDM also agrees in the original run.

Thus no wrong Hamiltonian JW string or wrong declared A-before-B permutation
is demonstrated. The result exposes a physical interpretation boundary:
an arbitrary full-space eigensolver may mix exactly degenerate parity sectors.
Its individual columns should not automatically become physical fermionic
entropy evidence. The existing ordinary-entropy output mentions degenerate
basis dependence but does not separately report parity applicability. Explicit
state/parity and subsystem-order evidence is the next correction to qualify.
An original-space fermionic state must not be changed merely to make packages
agree. The relevance of parity superselection to mode entanglement is discussed
in [Friis, 2016](https://arxiv.org/abs/1502.04476).

## Same physical regions under changed chain order

An additional control transports the same five physical states of each of the
14 inputs through all three chain orders. Three fixed physical regions are
mapped through each order and their local bases are aligned. All 630
state/region comparisons pass; maximum RDM discrepancy is 2.23e-16. These
reuse the original 14 models, not 630 new physical inputs.

Six actual 2x2 open-geometry representations additionally compare spin-1/2,
spin-1 and three-state truncated bosons under two axis orders. Expected cell
enumeration and the inverse indices are checked independently. Hamiltonian
matrices, matrix-free action, spectra and the same physical-region RDM agree
with QuSpin; maximum discrepancy is 8.89e-15. Spin-1 transverse operators use
QuSpin's ladder expansion with the explicit 1/2 normalization. A truncated
boson space is finite by declaration, not an unqualified infinite-space result.

All 42 original numerical state archives are unchanged after assessment.
Initial driver errors (the projected-matrix imaginary-field name, QuSpin's
singleton mixed-state batch axis, and the higher-spin operator-string adapter)
and environment setup failures remain distinct from numerical mismatches.

## Remaining scope

These are retained, reproducible small-system diagnostic drivers, not a new
production backend, mandatory dependency, default execution stage or complete
external regression suite. This audit makes no new large-size performance,
DMRG, phase, arbitrary mixed-local-space or universal no-missed-state claim.
The next useful increment is to formalize the independent comparison controls
and explicitly qualify physical-state applicability of fermionic entropy,
while retaining the single geometry-to-chain representation owner.
