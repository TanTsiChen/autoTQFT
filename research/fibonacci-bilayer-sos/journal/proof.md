# Proof of the finite global SOS lower bound

The input is the identity-periodic 3 by 3 plaquette-coupled spin-(3/2,1/2)
bilayer of the autoTQFT example at unit interlayer coupling. All energies
are divided by the positive unit J_ref. The physical ensemble includes
every rung state and all total spins and momenta. The model bytes, the empty
charge conditions and the translated Cartesian operator coefficients are
checked in the verifier. Exact recomposition includes all ordered clockwise
triangles and all 16 interlayer pairs on each square.

## Operator identities for the strip certificates

Let T be a 3 by 2 strip of complete rungs, periodic along its length.
Separate the Hamiltonian into five intralayer families in the order
A nearest neighbour, A diagonal, A chirality, B nearest neighbour, B
chirality. Give each family a rational fraction g_j in the strip, retaining
the fraction 1-g_j in its entire nine-spin layer. Put the entire interlayer
interaction in the strip terms. For each scalar product or ordered chirality
that lies in T, divide its assigned coefficient by the number of lattice
translations whose strip contains this same term. The code enumerates all
nine translations, including the copies mapping each strip to itself.
Recomposing the exact coefficient map confirms

    H = H_A^rem + H_B^rem + sum_{t in Z3 x Z3} U_t h_T U_t^*.

Chirality acquires the parity of a site reordering. Keeping this sign is
essential on the torus. For the rotation-averaged refinement, add an axial bond operator to the
strip. Its horizontal and vertical coefficients have equal magnitudes and
opposite signs. Use one freely chosen rational coefficient in layer A, one
in layer B and one in the cross-layer axial bonds. Each operator changes
sign under a quarter turn. Averaging the rotated translated strips over
0, 90, 180 and 270 degrees removes these additions exactly and reconstructs
the physical Hamiltonian. Each rotated strip is unitarily equivalent to the
original one. The sum of the strip weights is still nine. The independent
Cartesian term-map control also verifies all 36 copies.

All three component Hamiltonians commute with the
total spin on their support. A lower bound on each component holds in the
full physical Hilbert space after tensoring with the identity. In particular

    L = l_A + l_B + 9 l_T

is a global lower bound. Each shifted component has a positive Gram matrix.
The translated sum above gives a joint SOS representation for H-L. The
certificate allows the nine strips and the two layers to attain independent
minima, which need not be compatible with a single physical state.

## Complete symmetry reduction and the exact Gram

For spin s, let e_b be sqrt(binomial(2s,b)) times the normalized basis vector
of magnetic quantum number s-b. The diagonal metric is D_b=binomial(2s,b).
In these coordinates J^+e_b=(2s-b+1)e_(b-1) and J^-e_b=(b+1)e_(b+1),
with zero beyond an endpoint. J^z is diagonal. Thus the product-basis action
K has Gaussian rational entries and G=DK is Hermitian. The verifier checks
that equality exactly. With the pinned Cartesian conventions the exchange
flip coefficient is 1/2. The chirality contributes the cyclic sum
(i/2)(J_i^+J_j^- - J_i^-J_j^+)J_k^z. Direct Cartesian tensor products of
two- and three-spin inputs independently check the sign and normalisation.

Each irreducible SU(2) multiplet contains M=0 for integer total spin, or
M=1/2 for half-integer total spin. Since these are scalar Hamiltonians, the
minimum on that one weight equals the minimum over the complete component.
The layer weight spaces have dimensions 30276 and 126. The strip has
dimension 34124 at M=0. In every orbit of the translation group the verifier
forms all compatible character sums and checks exact invariance, composition
of translations and total rank. In each entire layer all nine momenta occur.
For the strip all three longitudinal momenta occur. The character zeta_3
is (-1+i sqrt(3))/2. Its real and imaginary parts yield the exact compressed
Gram G and positive diagonal metric W in Q(i,sqrt(3)). The verification
includes every momentum regardless of the momentum of the reference state.

## Why the integer witness implies an SOS

In a character block, choose a trial shift e and positive dyadic diagonal
congruence C. Write T=C(G-eW)C and W'=CWC. Let B/2^(2b) be an
entrywise dyadic approximation to T and let R/2^b be the saved Gaussian
integer triangular factor. Complex arithmetic in the replay is fixed-width
integer arithmetic with checked operand and accumulation bounds. The real
square root of 3 is enclosed between adjacent dyadics at 80 fractional bits,
by the integer square root of 3 times 2^160. Entrywise outward rounding gives
a rational upper bound delta_0 on the maximum absolute row sum of the
enclosure error. Compute the maximum absolute row sum delta_1 of
(B-RR*)/2^(2b) using |Re|+|Im| as an upper bound on each complex magnitude.

Let mu be the smallest exact diagonal entry of W'. For
l=e-(delta_0+delta_1)/mu, diagonal dominance gives

    C(G-lW)C = RR*/2^(2b) + D_res,   D_res >= 0.

Indeed D_res is Hermitian and its diagonal exceeds the sum of the moduli
of the off-diagonal entries in its row. This yields an SOS using a sum of
positive 2-by-2 edge forms and nonnegative single-site diagonal remainders.
Equivalently its Hermitian square root supplies a completion. Thus neither
floating Cholesky nor a Ritz value has acceptance authority. The certificate
uses the smallest repaired l across all required characters. Computational
weight reduction lifts back to every copy of each multiplet by SU(2)
intertwining. This finite-matrix SOS uses nonlocal operators on nine-spin
layers and six-rung strips.

## Earlier certificates

The plaquette partition uses the same exact translated occurrence counting
on four complete rungs. For the layer-square certificates write the interlayer
kernel in momentum space as f(q) S(q)^* s(q)/9, summed over the nine
momenta and three Cartesian components. With the unnormalized Fourier
convention, f(q) equals 1, 1/4 and 1/16 respectively on the origin, axial
and diagonal momentum stars. Exact inverse Fourier transformation of these
weights reproduces the 81 physical cross-bond coefficients. For any positive
a(q)=a(-q), complete the square with
sqrt(a(q)) S(q) + f(q) s(q)/(2 sqrt(a(q))). The terms that must be
subtracted within the layers have coefficients a(q) and f(q)^2/(4a(q)).
Their diagonal self-pair constants are retained. A single plaquette
completion makes a(q) proportional to f(q). The second layer certificate
chooses an independent weight for each star. Both retain all layer momenta.

## Upper certificates for the relaxations

Let F(g) be the sum of the two layer minima and nine times the strip
minimum for a given weight vector g. For each triple of independently
chosen component states, its Rayleigh sum is affine in g and dominates
F(g) for every real g. The states can be unrelated to one another: the
claim concerns the optimum of this relaxation. Six integer-coordinate
triples suffice for the five-weight family when their affine slopes have
a positive combination equal to zero. The corresponding criterion uses
nine triples in the eight-weight family. All Rayleigh quotients, mix
weights, normalization and slope cancellations are recomputed over Q.
Their weighted constant term upper-bounds the best SOS objective in
that entire family. It gives no variational upper bound on the physical
ground-state energy. No ED reference or vector enters the construction.

## Arithmetic and provenance checks

The full Cartesian scalar map has 207 exchange and signed chirality terms.
For the five-weight strip certificate the action integer denominators for
A, B and T are 800000, 40000 and 2400000. In the refined rotation-averaged
certificate they are 1600000, 400000 and 4800000. The maximum product
basis metric is 19683, 1 and 729, respectively. Multiplying the peak action
entry by the largest metric and twice the square of the maximum orbit size
bounds every compressed numerator. The bounds for the rotation-averaged
certificate are 54637538492088, 66929004 and 12874624056. The five-weight
bounds are 27217006797600, 7204464 and 6387264720. The dense residuals are
accumulated in signed 128 bits. Independent checks compare with Python
arbitrary-precision integers and cover both the fast kernel and adverse
inputs. The saved problem binds the exact input and physical conditions,
the certificate binds the problem and every factor, and a fresh verifier
process reconstructs the exact bound.
