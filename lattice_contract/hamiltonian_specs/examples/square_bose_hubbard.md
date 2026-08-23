# Square-Lattice Bose-Hubbard Hamiltonian

**Audience:** Hamiltonian authors and specification reviewers

**Status:** active

**Purpose:** demonstrate an exact infinite bosonic model, a separately declared
optional finite representation, and direction-dependent hopping

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `example_square_bose_hubbard_anisotropic` |
| Title | Square-lattice Bose-Hubbard Hamiltonian |
| Description | Direction-anisotropic hopping with uniform on-site interaction and chemical potential |
| Specification status | `complete` |
| Revision | 2026-08-24 |

This is an explanatory Hamiltonian specification, not a built-in model or a
physical-result claim.

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/square/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/square/symmetries.md`
- Selected support classes: `NN` and `SITE`

The cited `NN` relation is undirected and exact once. For each cell anchor it
contains

\[
\{(i,j,A),(i+1,j,A)\},\qquad
\{(i,j,A),(i,j+1,A)\},
\]

with no reverse records. The unary `SITE` class contains every `(i,j,A)`
exactly once.

## Finite Geometry and Site Labels

Let

\[
L_x=L_y=L,\qquad L\in\mathbb Z,\qquad L\ge3.
\]

The representative domain is

\[
D_{\rm cell}=\{(i,j):0\le i<L,\ 0\le j<L\},\qquad
s=(i,j,A),
\]

and

\[
\mathbf r(i,j,A)=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_A.
\]

The adopted site order is

\[
\operatorname{site}(i,j,A)=i+Lj,
\]

with `i` fastest. Bosonic operators on distinct sites commute, so no ordering
sign is attached to this choice. The lower bound `L>=3` prevents either
positive `NN` displacement from becoming its own reverse on the quotient.

## Local Hilbert Space

- Definition:
  `lattice_contract/local_hilbert_spaces/bosons/spinless_boson.md`
- Assignment: `spinless_boson` on every site `(i,j,A)`
- Exact local Hilbert space:
  \(\mathcal F(\mathbb C)\)
- Exact local dimension: \(\aleph_0\), countably infinite
- Statistics: ordinary boson, not hard-core boson
- Complete ordered basis:
  \((|0\rangle,|1\rangle,|2\rangle,\ldots)\)

For \(q\in\mathbb N_0\),

\[
b|q\rangle=\sqrt q\,|q-1\rangle,\qquad
b^\dagger|q\rangle=\sqrt{q+1}\,|q+1\rangle,\qquad
n|q\rangle=q|q\rangle,
\]

where \(b|0\rangle=0\) and \(n=b^\dagger b\). The exact algebra is

\[
[b_s,b_t^\dagger]=\delta_{st}\mathbf1,\qquad
[b_s,b_t]=[b_s^\dagger,b_t^\dagger]=0,
\]

with \((b_s)^\dagger=b_s^\dagger\) and \(n_s^\dagger=n_s\).

### Exact model versus optional finite representation

The Hamiltonian below acts on the exact infinite local space. Separately, this
example declares the following optional finite representation:

\[
n_{\rm rep,max}=4,
\]

\[
P_{\rm rep}=\sum_{q=0}^{n_{\rm rep,max}}|q\rangle\langle q|,
\qquad
b_{\rm rep}=P_{\rm rep}bP_{\rm rep},\qquad
b_{\rm rep}^\dagger=P_{\rm rep}b^\dagger P_{\rm rep}.
\]

The retained representation basis is
\((|0\rangle,|1\rangle,|2\rangle,|3\rangle,|4\rangle)\). The symbol
`n_rep,max` is not a Hamiltonian parameter, does not truncate the exact model,
and is not a hard-core constraint. At its upper boundary,

\[
[b_{\rm rep},b_{\rm rep}^\dagger]
=\mathbf1-(n_{\rm rep,max}+1)
|n_{\rm rep,max}\rangle\langle n_{\rm rep,max}|,
\]

so these finite matrices are not the exact canonical operators. Omitting this
optional representation leaves the exact specification unchanged. No exact
symmetry claim below is inferred from the finite representation.

## Parameters

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| \(t_1\) | Hopping magnitude on displacement `(1,0)` | \(t_1\in\mathbb R_{>0}\) | energy | Uniform on all horizontal `NN` representatives |
| \(t_2\) | Hopping magnitude on displacement `(0,1)` | \(t_2\in\mathbb R_{>0}\) | energy | Uniform on all vertical `NN` representatives and constrained by \(t_2\ne t_1\) |
| \(U\) | On-site two-particle interaction coefficient | \(U\in\mathbb R\setminus\{0\}\) | energy | Uniform on every site; appears as \(U/2\) multiplying \(n(n-1)\) |
| \(\mu\) | Chemical-potential coefficient | \(\mu\in\mathbb R\) | energy | Uniform on every site; appears with the displayed minus sign |

No energy unit is fixed. The optional fixed representation value
`n_rep,max=4` above is dimensionless and is not part of this parameter table
because it does not define \(H\).

## Boundary Conditions

### Coordinate identifications

The exact model uses the untwisted square torus

\[
(i,j,A)\sim(i+L,j,A),\qquad
(i,j,A)\sim(i,j+L,A).
\]

Every displaced endpoint is formed first and then reduced modulo these
relations.

### Complete operator transformations

Across the first cycle,

\[
b_{i+L,j,A}=b_{i,j,A},\qquad
b^\dagger_{i+L,j,A}=b^\dagger_{i,j,A},\qquad
n_{i+L,j,A}=n_{i,j,A}.
\]

Across the second cycle,

\[
b_{i,j+L,A}=b_{i,j,A},\qquad
b^\dagger_{i,j+L,A}=b^\dagger_{i,j,A},\qquad
n_{i,j+L,A}=n_{i,j,A}.
\]

The identity is fixed. If the optional finite representation is used, the
same identities hold for \(P_{\rm rep}\), \(b_{\rm rep}\),
\(b_{\rm rep}^\dagger\), and
\(n_{\rm rep}=P_{\rm rep}nP_{\rm rep}\). Both cycle maps preserve the exact
algebra and adjoints and commute at a corner.

## Hamiltonian

Write \(s_{i,j}=(i,j,A)\). The complete exact Hamiltonian is

\[
H=H_1+H_2+H_U+H_\mu,
\]

\[
H_1
=-t_1\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}
\left(
b^\dagger_{s_{i+1,j}}b_{s_{i,j}}
+b^\dagger_{s_{i,j}}b_{s_{i+1,j}}
\right),
\]

\[
H_2
=-t_2\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}
\left(
b^\dagger_{s_{i,j+1}}b_{s_{i,j}}
+b^\dagger_{s_{i,j}}b_{s_{i,j+1}}
\right),
\]

\[
H_U
=\frac U2\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}
n_{s_{i,j}}\left(n_{s_{i,j}}-\mathbf1\right),
\]

\[
H_\mu
=-\mu\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}n_{s_{i,j}}.
\]

Displaced sites are reduced with the exact boundary transformations above.

### Term `H_1`: first-direction hopping

| Required item | Definition |
|---|---|
| Coefficient | \(-t_1\) for both explicitly paired monomials |
| Cited support class | Displacement `(1,0)` subset of undirected exact-once `NN` |
| Exact summation domain | Every representative cell, anchor \(s_{i,j}\), and displaced site \(s_{i+1,j}\) |
| Operator product order | Destination creation left of source annihilation; then its written adjoint |
| Direction | The support is undirected; the first monomial uses the positive representative as source-to-destination order |
| Reverse support rule | No reverse support record exists |
| Counting rule | Every horizontal undirected `NN` support occurs once and contributes its two hopping directions once each |
| Hermitian-conjugate rule | The second monomial is the first monomial's adjoint, written exactly once |
| Orientation/phase rule | Positive first coordinate displacement; zero hopping phase |

### Term `H_2`: second-direction hopping

| Required item | Definition |
|---|---|
| Coefficient | \(-t_2\) for both explicitly paired monomials |
| Cited support class | Displacement `(0,1)` subset of undirected exact-once `NN` |
| Exact summation domain | Every representative cell, anchor \(s_{i,j}\), and displaced site \(s_{i,j+1}\) |
| Operator product order | Destination creation left of source annihilation; then its written adjoint |
| Direction | The support is undirected; the first monomial uses the positive representative as source-to-destination order |
| Reverse support rule | No reverse support record exists |
| Counting rule | Every vertical undirected `NN` support occurs once and contributes its two hopping directions once each |
| Hermitian-conjugate rule | The second monomial is the first monomial's adjoint, written exactly once |
| Orientation/phase rule | Positive second coordinate displacement; zero hopping phase |

### Term `H_U`: on-site interaction

| Required item | Definition |
|---|---|
| Coefficient | \(U/2\), including the displayed factor of \(1/2\) |
| Cited support class | Unary exact-once `SITE` |
| Exact summation domain | Every representative `SITE` record exactly once |
| Operator product order | \(n_s\) left of \(n_s-\mathbf1\); the two factors commute |
| Direction | Not applicable |
| Reverse support rule | Not applicable |
| Counting rule | Every site occurs once; no pair deduplication is implied |
| Hermitian-conjugate rule | No generated adjoint; the number polynomial is Hermitian |
| Orientation/phase rule | Not applicable |

### Term `H_mu`: chemical potential

The heading name `H_mu` denotes the displayed mathematical symbol \(H_\mu\).

| Required item | Definition |
|---|---|
| Coefficient | \(-\mu\) |
| Cited support class | Unary exact-once `SITE` |
| Exact summation domain | Every representative `SITE` record exactly once |
| Operator product order | The single number operator \(n_s=b_s^\dagger b_s\) |
| Direction | Not applicable |
| Reverse support rule | Not applicable |
| Counting rule | Every site occurs once |
| Hermitian-conjugate rule | No generated adjoint; \(n_s\) is Hermitian |
| Orientation/phase rule | Not applicable |

## Hermiticity

For distinct sites \(s,t\),

\[
(b_t^\dagger b_s)^\dagger=b_s^\dagger b_t.
\]

Each hopping bracket is therefore Hermitian, and \(t_1,t_2\) are real. The
operators \(n_s(n_s-\mathbf1)\) and \(n_s\) are self-adjoint on their natural
domains, and \(U,\mu\) are real. Consequently,

\[
H_1^\dagger=H_1,\qquad H_2^\dagger=H_2,\qquad
H_U^\dagger=H_U,\qquad H_\mu^\dagger=H_\mu,\qquad H^\dagger=H.
\]

No additional adjoint or factor of \(1/2\) is implicit.

## Candidate Symmetries

The complete geometric candidate list is `T1`, `T2`, `C4`, `C2`, `Mx`,
`My`, and `Md`. All are available on the untwisted `L` by `L` torus; the
required equality for `C4` and `Md` holds.

Each geometric map \(g\) is lifted by

\[
U_g b_sU_g^{-1}=b_{g(s)},\qquad
U_g b_s^\dagger U_g^{-1}=b_{g(s)}^\dagger,\qquad
U_g n_sU_g^{-1}=n_{g(s)}.
\]

The complete local candidate list is `particle_number_u1` and
`boson_parity_z2`. No additional candidate is introduced.

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | Available | `H_1`, `H_2`, `H_U`, and `H_mu` each shift anchors and biject their domains | `PRESERVED` | All coefficients are cell-independent |
| `T2` | Available | `H_1`, `H_2`, `H_U`, and `H_mu` each shift anchors and biject their domains | `PRESERVED` | All coefficients are cell-independent |
| `C4` | Available because \(L_x=L_y\) | Exchanges \(H_1/t_1\) with \(H_2/t_2\); on-site terms are invariant | `BROKEN` | \(t_1\ne t_2\) |
| `C2` | Available | Each hopping orientation maps within itself as an undirected support; both on-site terms are invariant | `PRESERVED` | No additional condition |
| `Mx` | Available | `H_1` maps within horizontal supports, `H_2` reverses vertical representatives, and on-site terms are invariant | `PRESERVED` | Supports are undirected and both hopping directions are explicit |
| `My` | Available | `H_1` reverses horizontal representatives, `H_2` maps within vertical supports, and on-site terms are invariant | `PRESERVED` | Supports are undirected and both hopping directions are explicit |
| `Md` | Available because \(L_x=L_y\) | Exchanges \(H_1/t_1\) with \(H_2/t_2\); on-site terms are invariant | `BROKEN` | \(t_1\ne t_2\) |
| `particle_number_u1` | Available and boundary-compatible | Each hopping monomial has one creation and one annihilation operator; `H_U` and `H_mu` are number polynomials | `PRESERVED` | No boson source or pairing term occurs |
| `boson_parity_z2` | Available | Every Hamiltonian monomial is boson-parity even | `PRESERVED` | Redundant \(\theta=\pi\) subgroup of particle-number U(1) |

There are no `CONDITIONAL`, `NOT_AVAILABLE`, or `UNRESOLVED` candidates.

## Full Exact Symmetry Set

Within the complete cited candidate universe, the full established symmetry
is

\[
G_{\rm exact}
=\left[(\mathbb Z_L\times\mathbb Z_L)\rtimes D_2\right]
\times U(1)_{\rm number}.
\]

The spatial point group is generated by `Mx` and `My`, with `C2=Mx*My`.
`C4` and `Md` are broken by the hopping anisotropy. The conserved charge is

\[
N=\sum_{i,j}n_{s_{i,j}}.
\]

`boson_parity_z2` is the redundant \((-1)^N\) subgroup. Spatial actions
commute with particle number. This exact set is full relative to the cited
geometric and internal lists; no unexamined accidental symmetry is excluded.

## Maximum Commuting Set for Numerical Sectorization

A mutually commuting independent set is

\[
\{T_1,T_2,N\}.
\]

The translations commute on the ordinary torus, and each commutes with \(N\).
Boson parity is determined by \(N\). Each preserved nonidentity point
operation conjugates at least one translation to its inverse, so it does not
commute with both translation operators globally for general `L>=3`. The
displayed set is therefore maximal by inclusion among the checked independent
preserved unitary labels.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and domain | `(i,j,A)`, \(0\le i,j<L\), \(L\ge3\) |
| Basis/component order | Exact \((\lvert0\rangle,\lvert1\rangle,\ldots)\); site order \(i+Lj\) |
| Local operator normalization | \(n=b^\dagger b\), \([b_s,b_t^\dagger]=\delta_{st}\) |
| Global fermion order | Not applicable; bosonic factors introduce no ordering sign |
| Support orientation | Positive coordinate displacements are undirected `NN` representatives |
| Boundary phases/twists | Zero on both cycles; \(b,b^\dagger,n\) are identified unchanged |
| Hermitian-conjugate convention | Each hopping direction and its adjoint are both written once; on-site terms need no adjoint |
| Counting convention | Every undirected `NN` bond once and every `SITE` record once |
| Exact/finite local-space distinction | Exact local dimension \(\aleph_0\); optional declared five-state representation \(0\le q\le n_{\rm rep,max}=4\) is not part of \(H\) |
| Full preserved symmetry set | \((\mathbb Z_L^2\rtimes D_2)\times U(1)_{\rm number}\), with boson parity redundant |
| Commuting sector labels | \(T_1,T_2,N\) |

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: None.

Explicitly scoped unresolved symmetry classifications: None.
