# Adjacent-row consistency on the periodic three by three bilayer

Write T for a strip of two adjacent rows of three complete rungs. Each row
has dimension 8^3 = 512. After translation averaging, let rho be the
normalized positive strip density. The full consistency condition for
adjacent parallel strips in each lattice direction is

    Tr_second(rho) = Tr_first(rho).

The coordinates of the shared rungs have the same order on both sides.
The trace agrees by normalization. There are 512^2-1 independent real
coordinates in the traceless Hermitian matrix before exploiting symmetries.
The two whole layers and the eight scalar coefficient redistributions are
the ones specified in the previous [strip proof](proof.md). Perpendicular
strip intersections and the overlaps between a whole layer and a strip
are outside this relaxation.

## Lower bound

Let X be any Hermitian operator on one row. Adding X tensor I minus I
tensor X to the strip leaves the sum over strip translations unchanged.
Every physical row occurs once on each side, with the same multiplicity.
Rotation averaging preserves this cancellation. Together with the two
layer remainders this is an exact decomposition of the physical Hamiltonian.

For a constructive lower witness, choose X in the span of all eight cyclic
translation orbits of scalar chiralities on triples of spins in one row.
Their rational weights and the eight redistribution weights are retained
in the problem manifest. All the added chiralities commute with total spin
and longitudinal translations. The original complete magnetic-weight and
momentum reductions therefore apply. Checking all 21 shifted Gram blocks
as in the strip proof gives the exact global bound in C6. This construction
only selects one dual witness. A ceiling on the unrestricted X requires a
separate argument.

## Upper bound for the full relaxation

For one triple of positive trace-one densities on the two whole layers and
the strip, take the expectation of both layer remainders and nine times
the expectation of the strip Hamiltonian. For redistribution vector g
this expression is a_i + b_i dot g. When the two row marginals agree,
the expectation of X tensor I minus I tensor X vanishes for every X.
This affine expression bounds each corresponding sum of component minima
from above by the variational principle.

The certificate uses nine such triples. Five strip densities are mixtures
of permutations of an integer-coordinate two-row ket. Average the three
simultaneous cyclic translations and their products with the exchange
(a,b) -> (t^k b,a), where t translates a row by one rung. This exchange
squares to simultaneous translation by k. In the averaged density the two
row marginals are invariant under t, and exchanging them, with the extra
shift on one row, leaves the strip density invariant. They therefore
agree in the common coordinate frame, including all off-diagonal entries.

The other four strip densities are products between the two spin species.
For three of them take the A strip marginal from a translation-averaged
nine-spin A state. For one take the A strip from a row-exchange average.
For all four take the B marginal of a translation-averaged auxiliary
periodic B state on four rows of three spins. Choosing two consecutive
rows gives the same single-row density on either end. This placement
defines a density on the original six B spins. Its contribution to nine
strip terms is 9/12 times the sum over the twelve auxiliary placements.
The four-row construction uses twelve B spins to generate a local feasible
density for the three-by-three relaxation. The physical Hamiltonian and the
ED comparator both have three rows. A spin-rotation average on each factor
sets its vector polarization to zero without changing its scalar terms or
row equality. Thus the interlayer exchange expectation in these products
vanishes. On the complete rungs, the two marginals are tensor products
of equal A- and B-layer marginals, with identical reordering.

The trial strip and layer densities can be translated and rotated to every
copy used in the decomposition. If the same oriented support is identified
under a half-turn, average also with that half-turn. The strip basis
Hamiltonians, including the axial differences, are half-turn invariant, and
the reversal transforms both equal row marginals by the same permutation.
All the displayed affine expectations are therefore unchanged. Parallel
overlaps in both orientations satisfy the equality simultaneously.

Each Rayleigh quotient is rational in the integral spin basis. Exact
elimination gives nine positive rational weights p_i with sum p_i = 1
and sum p_i b_i = 0 in all eight coordinates. Their mixture is feasible
for all the weight constraints, and has constant energy U = sum p_i a_i.
In particular the variational bound applies to every real g and every
Hermitian X, including choices outside the dual search space. It gives
U = -29.640123026717138406... as an upper bound on the optimum of this
SOS relaxation. The plateau of a numerical solver and strong SDP duality
are unnecessary for this implication.

The verifier independently constructs both row Gram matrices in the integral
basis, factoring out their common diagonal row-metric congruence. A fixed
magnetic weight makes unequal row-charge blocks zero. Every surviving real
and imaginary difference is exactly zero, including after tensoring the
species. Energy expectations, positivity of the mixture, unit normalization
and all eight slope cancellations are recomputed on the saved integer kets.
The comparison with the separately retained numerical ED energy then gives
a minimum difference of 0.190369784971672406... in total energy.
