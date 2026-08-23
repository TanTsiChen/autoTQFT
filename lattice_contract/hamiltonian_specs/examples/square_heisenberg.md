# Square-Lattice Spin-1/2 Heisenberg Hamiltonian

**Audience:** Hamiltonian authors and specification reviewers

**Status:** active

**Purpose:** demonstrate a complete spin Hamiltonian using an undirected
exact-once support class

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `example_square_heisenberg_spin_half` |
| Title | Square-lattice spin-1/2 Heisenberg Hamiltonian |
| Description | Direction-anisotropic but spin-isotropic exchange on the undirected square-lattice `NN` support |
| Specification status | `complete` |
| Revision | 2026-08-24 |

This is an explanatory Hamiltonian specification, not a built-in model or a
physical-result claim.

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/square/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/square/symmetries.md`
- Selected support class: `NN`

The cited `NN` class is the undirected exact-once set containing, for every
cell anchor `(i,j,A)`, the bonds

\[
\{(i,j,A),(i+1,j,A)\},\qquad
\{(i,j,A),(i,j+1,A)\}.
\]

Reverse records are absent.

## Finite Geometry and Site Labels

Let

\[
L_x=L_y=L,\qquad L\in\mathbb Z,\qquad L\ge3.
\]

The representative cells and sites are

\[
D_{\rm cell}=\{(i,j):0\le i<L,\ 0\le j<L\},
\qquad s=(i,j,A).
\]

The primitive vectors and basis position are inherited from the square
lattice definition, so

\[
\mathbf r(i,j,A)=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_A.
\]

For an explicit site order, this example adopts

\[
\operatorname{site}(i,j,A)=i+Lj,
\]

with `i` varying fastest. Spin operators on distinct sites commute, so this
order does not change any monomial. The restriction `L>=3` prevents a positive
unit displacement from becoming its own reverse and prevents the two listed
`NN` orientations from collapsing into one quotient bond.

## Local Hilbert Space

- Definition:
  `lattice_contract/local_hilbert_spaces/spins/su2_spin_half.md`
- Assignment: `su2_spin_half` on every site `(i,j,A)`
- Ordered local basis: \((|\uparrow\rangle,|\downarrow\rangle)\)
- Exact local dimension: `2`
- Statistics: spin

The operators used below are

\[
S^a=\frac12\sigma^a\quad(a=x,y,z),\qquad
S^\pm=S^x\pm iS^y,
\]

with \((S^a)^\dagger=S^a\), \((S^+)^\dagger=S^-\), and

\[
[S^a,S^b]=i\epsilon_{abc}S^c.
\]

Operators supported on distinct sites commute.

## Parameters

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| \(J_1\) | Exchange on displacement `(1,0)` | \(J_1\in\mathbb R\setminus\{0\}\) | energy | Uniform on all horizontal `NN` representatives |
| \(J_2\) | Exchange on displacement `(0,1)` | \(J_2\in\mathbb R\setminus\{0\}\) | energy | Uniform on all vertical `NN` representatives and constrained by \(J_2\ne J_1\) |

No energy unit is fixed; `J1` and `J2` carry the energy unit. Their inequality
is part of this example, not an inferred genericity assumption.

## Boundary Conditions

### Coordinate identifications

The system is the untwisted square torus

\[
(i,j,A)\sim(i+L,j,A),\qquad
(i,j,A)\sim(i,j+L,A).
\]

Term endpoints are first formed on the infinite coordinate lattice and then
reduced modulo these relations.

### Complete operator transformations

The first-cycle identification acts on every local generator and adjoint as

\[
S^x_{i+L,j,A}=S^x_{i,j,A},\quad
S^y_{i+L,j,A}=S^y_{i,j,A},\quad
S^z_{i+L,j,A}=S^z_{i,j,A},
\]

\[
S^+_{i+L,j,A}=S^+_{i,j,A},\qquad
S^-_{i+L,j,A}=S^-_{i,j,A}.
\]

The second-cycle identification is

\[
S^x_{i,j+L,A}=S^x_{i,j,A},\quad
S^y_{i,j+L,A}=S^y_{i,j,A},\quad
S^z_{i,j+L,A}=S^z_{i,j,A},
\]

\[
S^+_{i,j+L,A}=S^+_{i,j,A},\qquad
S^-_{i,j+L,A}=S^-_{i,j,A}.
\]

The identity operator is unchanged. Both maps are identity automorphisms of
the spin algebra, preserve adjoints, commute with one another, and therefore
give the same operator at a corner independent of reduction order.

## Hamiltonian

Define

\[
\mathbf S_s\mathbin\cdot\mathbf S_t
=S^x_sS^x_t+S^y_sS^y_t+S^z_sS^z_t.
\]

The complete Hamiltonian is

\[
H=H_1+H_2,
\]

\[
H_1
=J_1\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}
\mathbf S_{(i,j,A)}\mathbin\cdot\mathbf S_{(i+1,j,A)},
\]

\[
H_2
=J_2\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}
\mathbf S_{(i,j,A)}\mathbin\cdot\mathbf S_{(i,j+1,A)},
\]

where displaced endpoints are reduced by the boundary rules above.

### Term `H_1`: first-direction isotropic exchange

| Required item | Definition |
|---|---|
| Coefficient | The real uniform parameter \(J_1\) |
| Cited support class | The displacement `(1,0)` subset of undirected exact-once `NN` |
| Exact summation domain | Every `(i,j)` in `D_cell`, with displacement `(1,0)` from basis `A` to basis `A` |
| Operator product order | Anchor-site operator first and displaced-site operator second, separately for `x`, `y`, and `z` |
| Direction | The support is undirected; the displayed ordering only fixes notation |
| Reverse support rule | No reverse support record is generated |
| Counting rule | Each horizontal quotient `NN` bond occurs exactly once; `L>=3` excludes self-reverse quotient degeneracy |
| Hermitian-conjugate rule | No `h.c.` is generated; every displayed spin bilinear is already Hermitian |
| Orientation/phase rule | Only positive primitive-coordinate directions define `NN`; no phase occurs |

### Term `H_2`: second-direction isotropic exchange

| Required item | Definition |
|---|---|
| Coefficient | The real uniform parameter \(J_2\) |
| Cited support class | The displacement `(0,1)` subset of undirected exact-once `NN` |
| Exact summation domain | Every `(i,j)` in `D_cell`, with displacement `(0,1)` from basis `A` to basis `A` |
| Operator product order | Anchor-site operator first and displaced-site operator second, separately for `x`, `y`, and `z` |
| Direction | The support is undirected; the displayed ordering only fixes notation |
| Reverse support rule | No reverse support record is generated |
| Counting rule | Each vertical quotient `NN` bond occurs exactly once; `L>=3` excludes self-reverse quotient degeneracy |
| Hermitian-conjugate rule | No `h.c.` is generated; every displayed spin bilinear is already Hermitian |
| Orientation/phase rule | The positive second primitive-coordinate direction selects this subset; no phase occurs |

## Hermiticity

For distinct sites `s` and `t`,

\[
(S^a_sS^a_t)^\dagger=S^a_tS^a_s=S^a_sS^a_t.
\]

Every summand is therefore Hermitian. Because `J1` and `J2` are real,

\[
H_1^\dagger=H_1,\qquad H_2^\dagger=H_2,\qquad H^\dagger=H.
\]

No unlisted adjoint term or factor of `1/2` is implied.

## Candidate Symmetries

The geometric candidate universe from the square-lattice symmetry file is
`T1`, `T2`, `C4`, `C2`, `Mx`, `My`, and `Md`. All are available because the
boundary is an untwisted `L` by `L` torus; in particular, the size equality
required by `C4` and `Md` holds.

Each geometric map \(g\) is lifted without an internal spin rotation:

\[
U_g S^a_s U_g^{-1}=S^a_{g(s)},\qquad
U_g S^\pm_s U_g^{-1}=S^\pm_{g(s)}.
\]

The internal candidate universe from `su2_spin_half.md` is `spin_su2`,
`spin_u1_z`, `pi_rotation_z2`, and `time_reversal`. Their global actions
apply the same local transformation to every site. For time reversal,

\[
\Theta i\Theta^{-1}=-i,\qquad
\Theta S^a_s\Theta^{-1}=-S^a_s
\quad(a=x,y,z).
\]

No additional composite candidate is required.

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | Available for every \(L\ge3\) | `H_1`, `H_2`: each shifts anchors and bijects its domain | `PRESERVED` | Uniform \(J_1,J_2\) and periodic first cycle |
| `T2` | Available for every \(L\ge3\) | `H_1`, `H_2`: each shifts anchors and bijects its domain | `PRESERVED` | Uniform \(J_1,J_2\) and periodic second cycle |
| `C4` | Available because \(L_x=L_y\) and boundaries are untwisted | Maps \(H_1/J_1\) to \(H_2/J_2\) and \(H_2/J_2\) to \(H_1/J_1\) | `BROKEN` | The transformed coefficient pattern is exchanged, but \(J_1\ne J_2\) |
| `C2` | Available on the selected quotient | `H_1`: maps within horizontal undirected supports; `H_2`: maps within vertical undirected supports | `PRESERVED` | No additional condition |
| `Mx` | Available on the selected quotient | `H_1`: maps within horizontal supports; `H_2`: reverses representatives without changing undirected supports | `PRESERVED` | No additional condition |
| `My` | Available on the selected quotient | `H_1`: reverses representatives without changing undirected supports; `H_2`: maps within vertical supports | `PRESERVED` | No additional condition |
| `Md` | Available because \(L_x=L_y\) | Exchanges \(H_1/J_1\) and \(H_2/J_2\) | `BROKEN` | The transformed coefficient pattern is exchanged, but \(J_1\ne J_2\) |
| `spin_su2` | Available on every site | `H_1`, `H_2`: every \(\mathbf S_s\cdot\mathbf S_t\) is invariant under a common spin rotation | `PRESERVED` | Each bond coupling is spin-isotropic; spatial anisotropy does not act on spin components |
| `spin_u1_z` | Available as a subgroup of `spin_su2` | `H_1`, `H_2`: invariant term by term | `PRESERVED` | Redundant subgroup of the preserved `spin_su2` |
| `pi_rotation_z2` | Available as a subgroup of `spin_su2` | `H_1`, `H_2`: signs of `S^x` and `S^y` cancel in each bilinear and `S^z` is fixed | `PRESERVED` | Redundant subgroup of the preserved `spin_su2` |
| `time_reversal` | Available antiunitarily | `H_1`, `H_2`: each bilinear contains two time-reversal-odd spin operators and both coefficients are real | `PRESERVED` | No magnetic field or complex spin coupling occurs |

There are no `CONDITIONAL`, `NOT_AVAILABLE`, or `UNRESOLVED` candidates in
the declared candidate universe at these sizes and boundaries.

## Full Exact Symmetry Set

Within the complete candidate universe listed above, the established spatial
group is

\[
G_{\rm spatial}=(\mathbb Z_L\times\mathbb Z_L)\rtimes D_2,
\]

generated by `T1`, `T2`, `Mx`, and `My`, with `C2=Mx*My`. The available `C4`
and `Md` operations are broken by \(J_1\ne J_2\). The global internal unitary symmetry is
`spin_su2`; `spin_u1_z` and `pi_rotation_z2` are its redundant subgroups. The
antiunitary time-reversal operator `Theta` is also exact and commutes with
spatial permutations. On the many-spin state space its square is

\[
\Theta^2=(-1)^{L^2}\mathbf 1,
\]

while its action on observables has order two.

The spatial and global spin actions commute. Conserved spin observables include

\[
\mathbf S_{\rm tot}=\sum_s\mathbf S_s,qquad
S_{\rm tot}^2,qquad S_{\rm tot}^z.
\]

This exact set is full relative to the cited geometric and local candidate
lists; it does not assert that every possible accidental symmetry outside
those lists has been classified.

## Maximum Commuting Set for Numerical Sectorization

A nonredundant mutually commuting set is

\[
\{T_1,T_2,S_{\rm tot}^2,S_{\rm tot}^z\}.
\]

Here `[T1,T2]=0`; spatial permutations commute with total-spin observables;
and `[S_tot^2,S_tot^z]=0`. The `spin_u1_z` and `pi_rotation_z2` eigenvalues are
functions of `S_tot^z` and add no independent label. Every nonidentity checked
point-group generator conjugates at least one of `T1,T2` to its inverse or to
the other translation, so it does not commute with both translations as a
global operator for general `L>=3`. `Theta` is antiunitary and maps
`S_tot^z` to `-S_tot^z`, so it is not an additional ordinary simultaneous
eigenvalue label.

The displayed set is therefore maximal by inclusion among the checked
independent globally acting unitary labels. Point-group refinements can be
made only after restricting to momentum sectors left fixed by the relevant
point operation; they are not part of this simultaneous global set.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and domain | `(i,j,A)`, \(0\le i,j<L\), \(L\ge3\) |
| Basis order | \((\lvert\uparrow\rangle,\lvert\downarrow\rangle)\) |
| Operator normalization | \(S^a=\sigma^a/2\) |
| Global fermion order | Not applicable; adopted site order is `i+L*j` |
| Support orientation | `NN` uses positive coordinate displacements `(1,0)` and `(0,1)` as undirected representatives |
| Boundary phases/twists | Identity spin-algebra automorphism on both cycles |
| Hermitian-conjugate convention | No generated `h.c.`; each bilinear is Hermitian |
| Counting convention | Every undirected `NN` bond exactly once |
| Full preserved symmetry set | \((\mathbb Z_L^2\rtimes D_2)\), global `spin_su2`, and antiunitary `time_reversal`, with spatial and internal actions commuting |
| Commuting sector labels | \(T_1,T_2,S_{\rm tot}^2,S_{\rm tot}^z\) |

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: None.

Explicitly scoped unresolved symmetry classifications: None.
