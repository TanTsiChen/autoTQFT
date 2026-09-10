# Complete cubic Pauli reference counts

The subject is an exact rational Pauli Hamiltonian on `n = 2m` qubits. Its
two-site terms must form a connected simple cubic graph, with three different
Pauli axes incident at every vertex. Identity supplies a common energy shift.
Every other term remains in the physical Hamiltonian and contributes its
absolute coefficient to `delta`, a bound on `||H - H0||`. Unsupported graphs
decline this method. This is a numerical reference-count method, not a general
relation-to-representation constructor or a physical truncation.

[Pedrocchi, Chesi and Loss](https://arxiv.org/html/1105.4573v2#S2), Sections II
and III, explain the quadratic Majorana representation and the necessity of
physical parity projection for the honeycomb model. Their equation (10) uses a
particular torus labeling. The implementation instead derives its sign from
the complete input bond algebra, including arbitrary endpoint-axis choices.
The following extension and accounting argument are local.

## Algebra and the physical denominator

Write the ordered Hermitian bond Paulis as `P_e`. Each squares to identity;
two anticommute exactly when their edges meet. A product has zero binary Pauli
support only if each vertex has either zero or all three incident edges in
the product. Connectivity leaves only the empty product and the product of
all edges. Thus there is one binary relation and its scalar sign `sigma` is
computed by exact Pauli multiplication: `product(P_e) = sigma I`.

Fix tree-edge gauge signs to +1 and enumerate every chord sign. There are
`g = E - n + 1 = m + 1` chords. For vertex order `0,...,n-1`, use Majoranas
`gamma_(2j) = Z_0 ... Z_(j-1) X_j` and
`gamma_(2j+1) = Z_0 ... Z_(j-1) Y_j`. The abstract bonds
`Q_e = s_e i gamma_u gamma_v`, with `u < v`, have the same squares and
commutation signs. Exact multiplication gives
`product(Q_e) = tau product(s_e) Pi`, where `Pi = product(Z_j)` is the
occupation parity. The physical relation therefore requires
`Pi = sigma tau product(s_e)`; neither parity nor one gauge character may be
selected from a low-energy guess.

For completeness, let `B` be the vertex-edge incidence matrix over F2.
The edge commutation matrix is `B^T B`. Connectivity makes `ker(B^T)` the
constant vertex vector. A commuting edge product has `Bw = 0` or `Bw = 1`.
The latter differs from a cycle by the all-edge relation, since every vertex
has odd degree. The center is therefore the `g`-dimensional cycle space.
Its independent cycle Paulis have every character: their character
projectors have trace `2^(n-g)` because every nonidentity Pauli has zero trace.
The tree gauge fixes redundancy, while each chord independently fixes one
fundamental-cycle character. Connected edge bilinears generate all even
Majorana products (multiply along paths). In one parity, their irreducible
representation has dimension `2^(m-1)`, equal to `2^(n-g)`. The physical and
abstract representations consequently have the same complete spectrum in
each character, with one copy each. The denominator is exactly

`2^g gauge characters × 2^(m-1) parity-allowed states = 2^n physical states`.

## Quadratic spectrum and parity

Set the real antisymmetric matrix entry `A_uv = s_e c_e` for `u < v`.
Then `H0 - shift I = (i/2) gamma^T A gamma`. The positive eigenvalues
`epsilon_j` of `iA` give many-body energies
`shift + sum_j (2 occupation_j - 1) epsilon_j`. These are half the
single-particle energies in equation (5) of the cited paper.

When `A` is nonsingular, its vacuum occupation parity in the declared
Majorana order is `sign Pf(A)`: orthogonally reducing `A` to positive
two-by-two skew blocks multiplies both the Pfaffian and Majorana parity by
the same determinant sign. Thus the parity of excitations above that vacuum
is fixed by `physical_parity × sign Pf(A)`. Fraction-free skew elimination
computes the Pfaffian and rank using Python integers; every division checks
zero remainder. A singular matrix has an exactly known number of zero modes.
Flipping any zero-mode occupation pairs the two excitation parities without
changing energies, so either parity has the same spectrum and multiplicity.

## Exact single-particle bounds

A floating eigensolver proposes a complete coordinate matrix `Q`, quantized
to integers. The existing exact limb-product kernel computes
`G = Q* Q`, `C = Q* (iA) Q`; strict diagonal dominance of `G` proves
invertibility. Let `gd, cd` be their real diagonals and `go, co` the row sums
of off-diagonal absolute real and imaginary parts. Let `M` be an exact row
norm bound on `iA`. For `t` in `[0,1]`, take the diagonal plus `t` times the
off-diagonal part of each matrix. `G_t` remains positive and
`-M G_t <= C_t <= M G_t`, because both inequalities hold at the full and
diagonal endpoints and are preserved by convex combinations.

At a largest component of a generalized eigenvector,
`|lambda gd_j - cd_j| <= co_j + M go_j`. Every eigenvalue throughout this
continuous homotopy lies in the union of the exact rational intervals

`[(cd_j - co_j - M go_j)/gd_j, (cd_j + co_j + M go_j)/gd_j]`.

At `t = 0` there is one eigenvalue in each originating interval. Each disjoint
connected cluster therefore contains exactly its number of intervals at
`t = 1`. Merge touching intervals and retain that multiplicity to bound all
ordered eigenvalues. This is a local generalized-matrix extension of the
[Gershgorin homotopy argument](../SCIENTIFIC_REFERENCES.md#higham_gershgorin_inertia2022_11_22).
Divide by the exact coefficient denominator. Spectral symmetry selects the
upper `m` values; exact rank fixes zero modes. Failed invertibility or integer
range checks leave the count unavailable.

## Complete prefix accounting

Round every positive interval outwards to integers `[lo_j, hi_j]` on a
declared dyadic grid. For any occupation subset, its lower and upper energy
bounds, in grid units, are respectively

`-sum(hi) + sum_occupied(lo + hi)` and
`-sum(lo) + sum_occupied(lo + hi)`.

All subset weights are nonnegative. Split them into two halves, enumerate
both half parities completely, and sort each half. For the allowed total
parity, enumerate Cartesian sums with a heap containing the first element
of every row. Removing a row minimum and advancing it computes exact ordered
subset sums, including duplicates. The first `K = requested_count + 1`
values (or the full dimension if smaller) suffice: a discarded value in any sector already has at least `K`
predecessors in that sector and cannot change the global first `K` order
statistics. All gauge sectors are still evaluated. This proof of exclusion
is essential; the prefix allocation is not permission to sample sectors.

Independently merging all lower bounds and all upper bounds bounds the
global ordered reference eigenvalues. For each `q <= requested_count`, an
upper bound on `E_q(H0) + delta` below a lower bound on
`E_(q+1)(H0) - delta` gives an exact physical interval count by the
[Hermitian perturbation bound](../SCIENTIFIC_REFERENCES.md#li_hermitian_perturbationlawn84_1996).
Overlapping intervals are inconclusive. Exact complete-reference accounting
does not mean the physical reference eigenvectors were calculated.

The result declares its prefix limit, complete gauge denominator, physical
parity rule, rounding precision and resource allocation. Any incomplete
gauge loop, failed exact check or allocation refusal supplies no positive
count. The producer never infers exact ground-state degeneracy, a selected
manifold dimension, a bulk gap, a phase, or finite-size scaling from these
finite interval counts. Physical vectors, residual accuracy and their
subspace joins remain separate numerical checks.
