# Honeycomb Spinless-Fermion Hopping Hamiltonian

**Audience:** Hamiltonian authors and specification reviewers

**Status:** active

**Purpose:** demonstrate exact directed honeycomb supports, complex hopping
phases, fermion order, and broken geometric and antiunitary candidates

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `example_honeycomb_spinless_fermion_directed` |
| Title | Honeycomb spinless-fermion hopping Hamiltonian with directed phases |
| Description | Translation-invariant hopping on directed `NN_AB` and sublattice-resolved directed NNN supports, plus a sublattice potential |
| Specification status | `complete` |
| Revision | 2026-08-24 |

This is an explanatory Hamiltonian specification, not a built-in model or a
physical-result claim.

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/honeycomb/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/honeycomb/symmetries.md`
- Selected support classes: `NN_AB`, `NNN_A_CCW`, `NNN_B_CCW`, `SITE_A`,
  and `SITE_B`

The lattice convention is

\[
\mathbf a_1=\left(\frac32,\frac{\sqrt3}{2}\right),\qquad
\mathbf a_2=\left(\frac32,-\frac{\sqrt3}{2}\right),
\]

\[
\boldsymbol\tau_A=(0,0),\qquad
\boldsymbol\tau_B=(1,0),
\]

\[
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha.
\]

Define the ordered displacement lists

\[
\delta_0=(0,0),\qquad
\delta_1=(-1,0),\qquad
\delta_2=(0,-1),
\]

\[
p_{A,0}=(1,0),\qquad
p_{A,1}=(0,-1),\qquad
p_{A,2}=(-1,1),
\]

\[
p_{B,0}=(1,-1),\qquad
p_{B,1}=(-1,0),\qquad
p_{B,2}=(0,1).
\]

Thus `NN_AB` contains the directed records

\[
(i,j,A)\longrightarrow(i+\delta_{k,1},j+\delta_{k,2},B)
\quad(k=0,1,2),
\]

and `NNN_A_CCW` or `NNN_B_CCW`, for the corresponding
\(\alpha\in\{A,B\}\), contains

\[
(i,j,\alpha)\longrightarrow
(i+p_{\alpha,k,1},j+p_{\alpha,k,2},\alpha)
\quad(k=0,1,2).
\]

Each cited class is directed and exact once. Reverse records are excluded.
The NNN arrows are the cited counterclockwise arrows; their reverses are the
clockwise directions. The unary `SITE_A` and `SITE_B` classes contain every
site on the named sublattice exactly once.

## Finite Geometry and Site Labels

Let

\[
L_x=L_y=L,\qquad L\in\mathbb Z,\qquad L\ge3,
\]

with representative sites

\[
s=(i,j,\alpha),\qquad
0\le i<L,\quad0\le j<L,\quad\alpha\in\{A,B\}.
\]

The equality `Lx=Ly` makes every candidate in the cited honeycomb symmetry
file available, and `L>=3` prevents a directed NNN record from coinciding with
its reverse on the quotient.

The adopted global fermion mode order is

\[
\ell(i,j,A)=2(i+Lj),\qquad
\ell(i,j,B)=2(i+Lj)+1.
\]

Cells are ordered with `i` fastest and `A` before `B`. This order fixes the
occupation-basis tensor order and all fermionic signs. Every displayed
bilinear retains its written left-to-right operator order.

## Local Hilbert Space

- Definition:
  `lattice_contract/local_hilbert_spaces/fermions/spinless_fermion.md`
- Assignment: `spinless_fermion` on every `A` and `B` site
- Ordered local basis: \((|0\rangle,|1\rangle)\)
- Exact local dimension: `2`
- Statistics: fermion

The generators are \(c_s,c_s^\dagger\) and
\(n_s=c_s^\dagger c_s\), with

\[
\{c_s,c_t^\dagger\}=\delta_{st},\qquad
\{c_s,c_t\}=0,\qquad
\{c_s^\dagger,c_t^\dagger\}=0.
\]

Also \((c_s)^\dagger=c_s^\dagger\) and \(n_s^\dagger=n_s\).

## Parameters

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| \(t\) | Base NN hopping scale | \(t\in\mathbb R_{>0}\) | energy | Uniform base for the ordered NN coefficient list |
| \(t_2\) | Base NNN hopping scale | \(t_2\in\mathbb R_{>0}\) | energy | Uniform base for the ordered sublattice NNN lists |
| \(m\) | Sublattice potential magnitude | \(m\in\mathbb R_{>0}\) | energy | \(+m\) on `A` and \(-m\) on `B` |

No energy unit is fixed. The complete fixed coefficient lists are

\[
(v_0,v_1,v_2)=(t,2t,3t),
\]

\[
(u_{A,0},u_{A,1},u_{A,2})
=t_2\left(e^{i\pi/5},2e^{i\pi/7},3e^{i\pi/11}\right),
\]

\[
(u_{B,0},u_{B,1},u_{B,2})
=t_2\left(5e^{i\pi/13},7e^{i\pi/17},11e^{i\pi/19}\right).
\]

The index order is exactly the displacement order displayed in the lattice
reference section. These phases multiply hopping along the cited directed
arrow. Their complex conjugates multiply the explicitly written reverse
hopping. No flux, sign, or phase beyond these lists is implied.

## Boundary Conditions

### Coordinate identifications

The system is an untwisted cell torus:

\[
(i,j,\alpha)\sim(i+L,j,\alpha),\qquad
(i,j,\alpha)\sim(i,j+L,\alpha)
\quad(\alpha=A,B).
\]

Every displaced endpoint is formed on the infinite coordinate lattice and
then reduced modulo these relations.

### Complete operator transformations

For each \(\alpha\in\{A,B\}\), the first-cycle action is

\[
c_{i+L,j,\alpha}=c_{i,j,\alpha},\qquad
c^\dagger_{i+L,j,\alpha}=c^\dagger_{i,j,\alpha},\qquad
n_{i+L,j,\alpha}=n_{i,j,\alpha}.
\]

The second-cycle action is

\[
c_{i,j+L,\alpha}=c_{i,j,\alpha},\qquad
c^\dagger_{i,j+L,\alpha}=c^\dagger_{i,j,\alpha},\qquad
n_{i,j+L,\alpha}=n_{i,j,\alpha}.
\]

The identity and local parity are unchanged. Both boundary maps preserve the
CAR and adjoints, commute at a corner, and introduce no additional phase.

## Hamiltonian

For a cell \(x=(i,j)\), write

\[
A_x=(i,j,A),\qquad
B_{x+q}=(i+q_1,j+q_2,B),
\]

and similarly \(\alpha_{x+q}=(i+q_1,j+q_2,\alpha)\). The complete Hamiltonian
is

\[
H=H_{\rm NN}+H_{\rm NNN}+H_m,
\]

\[
H_{\rm NN}
=-\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}\sum_{k=0}^{2}
\left[
v_k c^\dagger_{B_{x+\delta_k}}c_{A_x}
+v_k c^\dagger_{A_x}c_{B_{x+\delta_k}}
\right],
\]

\[
H_{\rm NNN}
=\sum_{\alpha\in\{A,B\}}
\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}\sum_{k=0}^{2}
\left[
u_{\alpha,k}c^\dagger_{\alpha_{x+p_{\alpha,k}}}c_{\alpha_x}
+u_{\alpha,k}^*c^\dagger_{\alpha_x}c_{\alpha_{x+p_{\alpha,k}}}
\right],
\]

\[
H_m
=m\sum_{i=0}^{L-1}\sum_{j=0}^{L-1}
\left(n_{A_x}-n_{B_x}\right).
\]

All displaced labels in these formulas use the boundary reduction above.

### Term `H_NN`: directed A-to-B hopping and its adjoint

| Required item | Definition |
|---|---|
| Coefficient | \(-v_k\), with the complete real list \((t,2t,3t)\) |
| Cited support class | Directed exact-once `NN_AB` |
| Exact summation domain | Every representative cell and the ordered displacements \(\delta_0,\delta_1,\delta_2\) |
| Operator product order | Destination creation \(c^\dagger_B\) left of source annihilation \(c_A\); the adjoint has \(c_A^\dagger\) left of \(c_B\) |
| Direction | The first monomial follows the cited `A -> B` arrow |
| Reverse support rule | Reverse `B -> A` records are absent from `NN_AB` |
| Counting rule | Every directed `NN_AB` record occurs once and produces one forward monomial plus its one adjoint; no second support record duplicates the pair |
| Hermitian-conjugate rule | The second displayed monomial is the adjoint of the first exactly once because \(v_k=v_k^*\) |
| Orientation/phase rule | The coefficient index is the exact \(\delta_k\) order above; no phase occurs in this term |

### Term `H_NNN`: directed counterclockwise hopping and its adjoint

| Required item | Definition |
|---|---|
| Coefficient | \(u_{\alpha,k}\) along the cited arrow and \(u_{\alpha,k}^*\) on its reverse |
| Cited support class | Directed exact-once `NNN_A_CCW` for \(\alpha=A\) and `NNN_B_CCW` for \(\alpha=B\) |
| Exact summation domain | Every representative cell, both sublattices in the displayed order, and all three ordered \(p_{\alpha,k}\) displacements |
| Operator product order | Directed destination creation left of directed source annihilation; the adjoint reverses source and destination |
| Direction | The first monomial follows the cited counterclockwise arrow |
| Reverse support rule | Clockwise support records are excluded |
| Counting rule | Every directed CCW record occurs once and generates exactly one reverse monomial; `L>=3` prevents quotient identification with its reverse |
| Hermitian-conjugate rule | The second displayed monomial is generated exactly once with coefficient \(u_{\alpha,k}^*\) |
| Orientation/phase rule | The full phase and magnitude are the explicit sublattice-and-displacement arrays above |

### Term `H_m`: sublattice potential

| Required item | Definition |
|---|---|
| Coefficient | \(+m\) on `A` and \(-m\) on `B` |
| Cited support class | Unary exact-once `SITE_A` and `SITE_B` |
| Exact summation domain | Every `SITE_A` record and every `SITE_B` record, first A then B in the displayed difference |
| Operator product order | \(n=c^\dagger c\) in the local-space order |
| Direction | Not applicable |
| Reverse support rule | Not applicable |
| Counting rule | Every site occurs once |
| Hermitian-conjugate rule | No generated adjoint; number operators are Hermitian |
| Orientation/phase rule | Sublattice sign is fixed by \(A:+1\), \(B:-1\) |

## Hermiticity

For any ordered pair of distinct sites,

\[
\left(c_t^\dagger c_s\right)^\dagger=c_s^\dagger c_t.
\]

Each bracket in \(H_{\rm NN}\) is an adjoint pair because \(v_k\) is real.
Each bracket in \(H_{\rm NNN}\) is an adjoint pair with coefficients
\(u_{\alpha,k}\) and \(u_{\alpha,k}^*\). Finally, \(m\) is real and every
number operator is Hermitian. Therefore

\[
H_{\rm NN}^\dagger=H_{\rm NN},\qquad
H_{\rm NNN}^\dagger=H_{\rm NNN},\qquad
H_m^\dagger=H_m,\qquad H^\dagger=H.
\]

## Candidate Symmetries

The complete cited geometric list is `T1`, `T2`, `C6`, `C3`, `C2`, `I`,
`Mh`, and `Mv`. The map `I` is an alias for the same site action as `C2`, but
it is retained as its own candidate row. All are available on the untwisted
`L` by `L` torus with `L>=3`.

Each geometric map \(g\) has the number-conserving CAR lift

\[
U_g c_sU_g^{-1}=c_{g(s)},\qquad
U_g c_s^\dagger U_g^{-1}=c_{g(s)}^\dagger,\qquad
U_g n_sU_g^{-1}=n_{g(s)}.
\]

The local-space candidates are `particle_number_u1` and
`fermion_parity_z2f`. In addition, this example defines the spinless
antiunitary candidate `spinless_time_reversal` as complex conjugation \(K\)
in the global occupation basis fixed by \(\ell\):

\[
K iK^{-1}=-i,\qquad
Kc_sK^{-1}=c_s,\qquad
Kc_s^\dagger K^{-1}=c_s^\dagger,\qquad
Kn_sK^{-1}=n_s,\qquad K^2=\mathbf1.
\]

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | Available | All three terms shift anchors and biject their complete domains | `PRESERVED` | Coefficient arrays are cell-independent |
| `T2` | Available | All three terms shift anchors and biject their complete domains | `PRESERVED` | Coefficient arrays are cell-independent |
| `C6` | Available because \(L_x=L_y\) | `H_NN` permutes unequal \(v_k\); `H_NNN` maps unequal A/B coefficient arrays; `H_m` changes sign because A and B are exchanged | `BROKEN` | Any one of these three named witnesses is sufficient; \(m>0\) makes the `H_m` witness strict |
| `C3` | Available because \(L_x=L_y\) | `H_NN` cyclically permutes the unequal \(v_k\); `H_NNN` cyclically permutes unequal entries within each sublattice; `H_m` is invariant | `BROKEN` | \(v_0,v_1,v_2\) are pairwise unequal |
| `C2` | Available | `H_NN` maps each hopping pair to the reverse of the same \(k\) pair; `H_NNN` maps each A displacement to the opposite B displacement and compares unequal A/B coefficient entries; `H_m` changes sign | `BROKEN` | \(m>0\), and independently the A/B NNN magnitude lists differ |
| `I` | Available; identical map to `C2` | Same images as `C2` for every term | `BROKEN` | Identical `H_m` breaking witness to `C2` |
| `Mh` | Available because \(L_x=L_y\) | `H_NN` exchanges the \(\delta_1,\delta_2\) coefficients; `H_NNN` reverses and permutes arrows with unequal complex coefficients; `H_m` is invariant | `BROKEN` | \(v_1=2t\ne3t=v_2\) |
| `Mv` | Available because \(L_x=L_y\) | `H_NN` exchanges the unequal \(\delta_1,\delta_2\) pairs; `H_NNN` exchanges unequal A/B arrays and orientations; `H_m` changes sign | `BROKEN` | \(m>0\), with independent hopping witnesses |
| `particle_number_u1` | Available and compatible with both boundaries | Every hopping monomial contains one creation and one annihilation operator; `H_m` contains only number operators | `PRESERVED` | No pairing or source term occurs |
| `fermion_parity_z2f` | Available | Every monomial is fermion-even | `PRESERVED` | Redundant \(\theta=\pi\) subgroup of preserved particle-number U(1) |
| `spinless_time_reversal` | Available antiunitarily | `H_NN` and `H_m` are invariant; `H_NNN` conjugates each forward coefficient without reversing its fixed support arrow | `BROKEN` | For example \(u_{A,0}=t_2e^{i\pi/5}\ne u_{A,0}^*\) |

There are no `CONDITIONAL`, `NOT_AVAILABLE`, or `UNRESOLVED` candidates.
Moreover, no product of `spinless_time_reversal` with a listed broken point
operation is restored: sublattice-exchanging products fail on \(H_m\), while
sublattice-preserving nonidentity products permute the pairwise unequal NN
orientation magnitudes.

## Full Exact Symmetry Set

Within the declared geometric, local, antiunitary, and composite candidate
universe, the full established symmetry is

\[
G_{\rm exact}
=(\mathbb Z_L\times\mathbb Z_L)\times U(1)_{\rm number}.
\]

The factors are generated by `T1`, `T2`, and
\(e^{i\theta N}\), where

\[
N=\sum_{i,j}\left(n_{(i,j,A)}+n_{(i,j,B)}\right).
\]

`fermion_parity_z2f` is the redundant \((-1)^N\) subgroup and not an
independent factor. Every checked point operation and the defined antiunitary
candidate is broken. Spatial translations commute with particle number. The
scope of fullness is the complete cited candidate lists, the defined
spinless-time-reversal candidate, and all of its products with the cited point
operations; no claim about an unexamined accidental symmetry is made.

## Maximum Commuting Set for Numerical Sectorization

A mutually commuting independent set is

\[
\{T_1,T_2,N\}.
\]

The periodic translations commute, \([T_1,T_2]=0\), and number is invariant
under both, so \([N,T_a]=0\). Fermion parity is fixed by \(N\) and adds no
independent label. Every other checked candidate is broken. The displayed set
is therefore maximum by cardinality among the checked independent preserved
unitary candidates.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and domain | `(i,j,alpha)`, \(0\le i,j<L\), \(\alpha=A,B\), \(L\ge3\) |
| Basis/component order | Local \((\lvert0\rangle,\lvert1\rangle)\); global \(A\) before \(B\), `i` fastest |
| Local operator normalization | \(n=c^\dagger c\), with canonical CAR |
| Global fermion order | \(\ell(i,j,A)=2(i+Lj)\), \(\ell(i,j,B)=2(i+Lj)+1\) |
| Support orientation | `NN_AB` is A-to-B; `NNN_A_CCW` and `NNN_B_CCW` use their explicit directed displacement lists |
| Boundary phases/twists | Zero on both cycles; \(c,c^\dagger,n\) are identified unchanged |
| Hermitian-conjugate convention | Every directed hopping monomial has exactly one explicitly displayed adjoint |
| Counting convention | Each cited directed support record exactly once; reverse records absent |
| Full preserved symmetry set | \(\mathbb Z_L^2\times U(1)_{\rm number}\), with fermion parity redundant |
| Commuting sector labels | \(T_1,T_2,N\) |

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: None.

Explicitly scoped unresolved symmetry classifications: None.
