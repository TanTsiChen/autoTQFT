# Compatibility between the whole layers and the strip

The instance and energy units are those of the preceding strip calculation.
The grid has nine complete rungs, with a spin 3/2 in layer A and a spin 1/2
in layer B. The ground-energy scope includes all spin and momentum sectors.

## Complete primal formulation

Let R_A and R_B be positive trace-one operators on the two nine-spin layers,
and T the density on a two-row strip of six complete rungs. For each placed
strip the following equalities are matrix identities in the physical basis.

    Tr_second_row T = Tr_first_row T
    Tr_other_three_A R_A = Tr_all_six_B T
    Tr_other_three_B R_B = Tr_all_six_A T

The first equation uses the two neighbouring translated strips in the same
lattice frame. The displayed end-row form uses translation reduction. Impose
the layer equalities on every translated or rotated strip, including vertical
strips, and keep all the preceding scalar redistributions. Translation and
quarter-turn averaging give equivalent reduced coordinates because they
preserve the physical operator and permute the constraints. The shared row
has dimension 512. The six-spin A and B matrices have dimensions 4096 and
64. Their two equality maps therefore have 16777215 and 4095 traceless
Hermitian real coordinates per representative before symmetry reduction.
The numerical check of the three maps includes coherences in the chosen
basis. A separate exact transfer check sums all 36 placements.

## Lower certificates

For Hermitian Y on six A spins, add Y on the A factor of T and subtract

    (1/4) sum_{t,r} U_{t,r} Y U_{t,r}^*

from the nine-spin A component of the physical decomposition. Here t runs
over nine translations, and r runs over four quarter-turns. The same
identity holds independently on B. The factor 1/4 gives total strip weight
nine. The original row multiplier contributes X on the first row minus X
on the second. Both layer transfers cancel on the physical Hamiltonian
for every multiplier, irrespective of any symmetry of Y itself.

The constructed witnesses use longitudinally translation-invariant, SU(2)
scalar multipliers. The first trial adds 16 cyclic and half-turn orbits
of same-layer exchanges and chiralities to the 16 pre-existing coefficients.
The refined trial also includes six products of two disjoint exchanges
on a plaquette. The two pair factors commute. These terms probe both
intralayer correlations and vanish identically in the global transfer sum.
The latest coefficient list has 38 entries and exact coefficient elimination
gives 29 independent directions in the three component operator maps.

Each cluster minimum lifts from the full central magnetic-weight space by
SU(2) invariance. All nine momentum blocks of each whole layer and all three
longitudinal blocks of the strip are retained. The dyadic Gram construction
and integer residual argument are those of the earlier strip proof. A
disjoint-pair action is the product of the two integral exchange actions
with denominator 16 before applying the rational coupling. Independent
Cartesian tensor-product checks cover the mixed normalization. The exact
certificate gives the physical lower bound

    L = -46362607191197044547183873/1538964435165511680000000.

The energy interval and the target comparison are stated in RESULTS.md.

## Ceiling for the retained scalar subspace

Choose any three trace-one positive trial densities on the two complete layers
and the strip. For given scalar dual coefficients, the exact sum of their
component Rayleigh energies dominates the sum of component minima. It is
affine in the independent dual coordinates. Exact elimination over rational
operator coefficients reduces 38 input coefficients to 29 independent
directions on all three components at once, including all row and layer
multipliers used in this run. The verifier rebuilds that map. The physical
base is the zero-coordinate decomposition.

Thirty triples of normalized Gaussian-integer layer and strip kets supply
thirty affine forms. Exact Gaussian elimination gives nonnegative weights
of total mass one (all are strictly positive in this artifact). The weighted
slope is exactly zero in each of the 29 independent directions. The constant
sum upper-bounds the optimum over the entire scalar space. Its value is
-29.641093804086830066... and its difference from the numerical ED value
is 0.191340562341364066... . The mixed trial densities need only match
the scalar observables that pair with these 29 directions.

## Full-consistency upper witness

Choose a physical vector represented as a finite sum of tensor products
of nine-spin A and B kets. The construction uses isolated-layer eigenspaces
and their single-spin excitations. It optimizes the physical Rayleigh
quotient in their singlet span before rationalizing. The verifier uses the
retained Gaussian integers for the ket components and the coupling matrix.
It evaluates the norm, the two intralayer energies and all physical cross
bonds with integer dot products. After rounding, no spin label or numerical
orthonormality of these kets is required for the bound.

The normalized parent defines all the requested densities by partial trace.
Twirl over translations and quarter-turns for the reduced formulation.
Partial traces commute over disjoint factors, so all three matrix equalities
hold entrywise. The parent's exact physical energy upper-bounds the complete
relaxation optimum and the physical ground energy. It equals

    U = -960484857969938601877166249687366619917106028277441
        /32640583703120504850589645012967209154265109543440.

It lies 0.023660047274978 above the numerical ED energy. Thus this feasible
witness and the SOS lower witness leave the 1e-6 question open for arbitrary
Hermitian layer and row multipliers. The earlier C7 example only satisfied
parallel-strip equalities and cannot supply a ceiling on this stronger level.
