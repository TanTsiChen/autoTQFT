# Checkerboard Hard-Core-Boson Model at Filling One Quarter

**Audience:** model authors, implementers, and reviewers

**Status:** active

**Purpose:** define the complete checkerboard hard-core-boson Hamiltonian by
literal contracts while preserving its coefficient, multiplicity, Bloch
sewing, and Chern-orientation conventions

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `checkerboard_hardcore_boson` |
| Title | Checkerboard hard-core-boson model at filling one quarter |
| Description | Hard-core bosons with complex NN hopping, staggered real NNN hopping, real NNNN hopping, and two density interactions |
| Specification status | `complete` |
| Revision | `contract-migration-2026-08-24` |

The filling is \(\nu=N_b/N_c=1/4\), where \(N_c=L_xL_y\) and
\(N_s=2N_c\), so \(N_b/N_s=1/8\). This is the full real-space model; its
coefficient tables, not a source figure alone, define the Hamiltonian.

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/checkerboard/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/checkerboard/symmetries.md`
- Selected support classes: `NN_AB`, `NNN_A_A1`, `NNN_A_A2`,
  `NNN_B_A1`, `NNN_B_A2`, `NNNN_A`, and `NNNN_B`.
- Finite-torus rule: `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY`.

`NN_AB` supports complex hopping and \(V_1\). The four NNN component classes
support staggered hopping and \(V_2\). `NNNN_A` and `NNNN_B` support real
NNNN hopping. Their endpoints and multiplicity rules are inherited literally;
only model-specific coefficients are given below.

## Finite Geometry and Site Labels

Use contract labels \(s=(i,j,\alpha)\), \(\alpha\in\{A,B\}\), on
\(0\le i<L_x\), \(0\le j<L_y\), with contract site index
\(2(i+L_xj)+{\rm basis\_index}(\alpha)\) and \(A\) before \(B\).
Use increasing index as the tensor-factor order. Require \(L_x,L_y\ge2\).
At circumference two, all coincident NNN/NNNN records retain their contract
multiplicity.

The pre-migration physical frame is related to contract Cartesian coordinates
\((X,Y)\) by

\[
\binom{x_{\rm old}}{y_{\rm old}}
=\frac12\begin{pmatrix}1&-1\\1&1\end{pmatrix}\binom{X}{Y}.
\]

This maps the contract primitive vectors and basis position to
\(\mathbf a_{1,\rm old}=(0,1)\),
\(\mathbf a_{2,\rm old}=(1,0)\), and
\(\boldsymbol\tau_{B,\rm old}=(1/2,1/2)\), without relabelling cells. Its
determinant is \(+1/2\), so the old and contract Cartesian frames have the
same orientation.

## Local Hilbert Space

| Repository-relative definition | Assigned sites | Exact dimension | Ordered basis | Statistics |
|---|---|---:|---|---|
| `lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md` | every `A` and `B` site | 2 | \((|0\rangle,|1\rangle)\) | hard-core boson |

| Symbol | Meaning/action | Normalization | Adjoint |
|---|---|---|---|
| \(b_x\) | annihilation | \(b_x|1\rangle=|0\rangle\) | \(b_x^\dagger\) |
| \(b_x^\dagger\) | creation | \(b_x^\dagger|0\rangle=|1\rangle\) | \(b_x\) |
| \(n_x\) | occupation | \(n_x=b_x^\dagger b_x\), spectrum \(\{0,1\}\) | \(n_x\) |

All remaining local algebra and distinct-factor commutation are inherited
from the cited local-space contract.

## Parameters

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| \(L_x,L_y\) | torus circumferences | integers | cells | \(L_x,L_y\ge2\) |
| \(N_c,N_s\) | cell/site counts | integers | none | \(N_c=L_xL_y\), \(N_s=2N_c\) |
| \(N_b\) | conserved number | integer | particles | \(4N_b=N_c\), so \(N_c\) is divisible by four |
| \(t\) | NN hopping parameter | real, finite | energy | directed coefficient \(-t e^{i\nu\phi}\) |
| \(t'\) | staggered NNN magnitude | real, finite | energy | component signs fixed below |
| \(t''\) | NNNN hopping parameter | real, finite | energy | coefficient \(-t''\) |
| \(\phi\) | NN arrow phase | real modulo \(2\pi\) | angle | row signs \(\nu\) fixed below |
| \(V_1\) | NN density coupling | real, finite | energy | uniform on `NN_AB` |
| \(V_2\) | NNN density coupling | real, finite | energy | uniform on all four NNN component classes |

No energy unit is fixed. The exact fixed-number dimension is

\[
\dim\mathcal H_{N_b}=\binom{2L_xL_y}{N_b}.
\]

## Boundary Conditions

\[
(i,j,\alpha)\sim(i+L_x,j,\alpha),\qquad
(i,j,\alpha)\sim(i,j+L_y,\alpha).
\]

| Cycle | Generator | Transformation |
|---|---|---|
| first | \(b,b^\dagger\) | \(b_{i+L_x,j,\alpha}=b_{i,j,\alpha}\), \(b^\dagger_{i+L_x,j,\alpha}=b^\dagger_{i,j,\alpha}\) |
| second | \(b,b^\dagger\) | \(b_{i,j+L_y,\alpha}=b_{i,j,\alpha}\), \(b^\dagger_{i,j+L_y,\alpha}=b^\dagger_{i,j,\alpha}\) |

Number operators are periodic and the untwisted cycles commute. Generate all
integer-lattice support records first and then reduce endpoints. Equal reduced
operator products are summed only after every record and its specified
adjoint has contributed.

## Hamiltonian

A directed representative \(x\to y\) with coefficient \(J\) denotes
\(Jb_y^\dagger b_x\). Let \({\cal R}_S\) be the generated record list for
named support class \(S\). Then

\[
H=H_{\rm NN}+H_{\rm NNN}+H_{\rm NNNN}+H_{V_1}+H_{V_2}.
\]

### Term 1: complex nearest-neighbor hopping

The old ordered coefficient map is retained exactly:

\[
(\Delta i,\Delta j,\nu)=
(0,0,-1),\ (-1,0,+1),\ (0,-1,+1),\ (-1,-1,-1).
\]

These are the four `NN_AB` records keyed by their contract row displacement.
For each record,

\[
H_{\rm NN}=\sum_{{\cal R}_{\tt NN\_AB}}
\left[-t e^{i\nu(x,y)\phi}b_y^\dagger b_x+\mathrm{h.c.}\right].
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t e^{i\nu\phi}\) with the displayed row map |
| Cited support class | `NN_AB` |
| Exact summation domain | all four rows at every anchor, then boundary reduction |
| Operator product order | \(b_y^\dagger b_x\) |
| Direction | literal A-to-B row direction |
| Reverse support rule | reverse row excluded |
| Counting rule | all \(4N_c\) generated records once |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | for \(\nu=+1\), the positive-phase arrow is A-to-B; for \(\nu=-1\), it is B-to-A |

### Term 2: staggered real next-nearest-neighbor hopping

\[
\begin{aligned}
H_{\rm NNN}={}&
\sum_{{\cal R}_{\tt NNN\_A\_A1}}[+t'b_y^\dagger b_x+\mathrm{h.c.}]
\;+\sum_{{\cal R}_{\tt NNN\_A\_A2}}[-t'b_y^\dagger b_x+\mathrm{h.c.}]\\
&+\sum_{{\cal R}_{\tt NNN\_B\_A1}}[-t'b_y^\dagger b_x+\mathrm{h.c.}]
\;+\sum_{{\cal R}_{\tt NNN\_B\_A2}}[+t'b_y^\dagger b_x+\mathrm{h.c.}].
\end{aligned}
\]

Thus the component map is

| Support class | Hopping coefficient |
|---|---:|
| `NNN_A_A1` | \(+t'\) |
| `NNN_A_A2` | \(-t'\) |
| `NNN_B_A1` | \(-t'\) |
| `NNN_B_A2` | \(+t'\) |

| Required item | Definition |
|---|---|
| Coefficient | the component map above |
| Cited support class | all four named NNN component classes |
| Exact summation domain | every anchor and the one positive representative in each class |
| Operator product order | \(b_y^\dagger b_x\) |
| Direction | displayed positive contract representative |
| Reverse support rule | reverse row excluded |
| Counting rule | \(N_c\) records per component, \(4N_c\) total |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | real staggered sign; \(t'_1=+t'\), \(t'_2=-t'\) |

### Term 3: real next-next-nearest-neighbor hopping

\[
H_{\rm NNNN}=
\sum_{{\cal R}_{\tt NNNN\_A}\cup{\cal R}_{\tt NNNN\_B}}
[-t''b_y^\dagger b_x+\mathrm{h.c.}].
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t''\) |
| Cited support class | `NNNN_A` and `NNNN_B` |
| Exact summation domain | both positive rows of each class at every anchor |
| Operator product order | \(b_y^\dagger b_x\) |
| Direction | displayed positive contract representative |
| Reverse support rule | reverse rows excluded |
| Counting rule | \(2N_c\) records per sublattice, \(4N_c\) total, including \(L=2\) multiplicity |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | real |

### Term 4: nearest-neighbor density interaction

\[
H_{V_1}=V_1\sum_{{\cal R}_{\tt NN\_AB}}n_xn_y .
\]

| Required item | Definition |
|---|---|
| Coefficient | \(V_1\) |
| Cited support class | `NN_AB` |
| Exact summation domain | the same \(4N_c\) records as \(H_{\rm NN}\) |
| Operator product order | \(n_xn_y\) |
| Direction | ignored after record selection |
| Reverse support rule | reverse row excluded |
| Counting rule | one interaction per record, folded multiplicity retained |
| Hermitian-conjugate rule | absent; product Hermitian |
| Orientation/phase rule | phase ignored |

### Term 5: next-nearest-neighbor density interaction

\[
H_{V_2}=V_2
\sum_{S\in\{\tt NNN\_A\_A1,NNN\_A\_A2,NNN\_B\_A1,NNN\_B\_A2\}}
\sum_{{\cal R}_S}n_xn_y .
\]

| Required item | Definition |
|---|---|
| Coefficient | \(V_2\) |
| Cited support class | all four named NNN components |
| Exact summation domain | every record of every component |
| Operator product order | \(n_xn_y\) |
| Direction | ignored after record selection |
| Reverse support rule | reverse row excluded |
| Counting rule | \(N_c\) per component, \(4N_c\) total, with \(L=2\) multiplicity |
| Hermitian-conjugate rule | absent; product Hermitian |
| Orientation/phase rule | hopping stagger signs are ignored |

There is no \(V_3\) term in this Hamiltonian.

### Independent Bloch identity

Use the physical-position Fourier convention

\[
b_{\mathbf k,\alpha}=N_c^{-1/2}\sum_{i,j}
e^{-i\mathbf k\cdot\mathbf r(i,j,\alpha)}b_{i,j,\alpha}
\]

and ordered basis \((A,B)\). Write
\(k_\ell=\mathbf k\cdot\mathbf a_\ell\). Because
\(\boldsymbol\tau_B=(\mathbf a_1+\mathbf a_2)/2\), the sewing is

\[
G_1=G_2=\operatorname{diag}(1,-1),\qquad
h(\mathbf k+\mathbf b_\ell)=G_\ell h(\mathbf k)G_\ell^\dagger .
\]

Define

\[
g=-t,\qquad u_1=+t',\qquad u_2=-t',\qquad q=-t''.
\]

The real-space map must reproduce

\[
\begin{aligned}
h(\mathbf k)={}&
\left[(u_1+u_2)(\cos k_1+\cos k_2)
+4q\cos k_1\cos k_2\right]I\\
&+4g\cos\phi\cos(k_1/2)\cos(k_2/2)\sigma_x\\
&+4g\sin\phi\sin(k_1/2)\sin(k_2/2)\sigma_y\\
&+(u_1-u_2)(\cos k_1-\cos k_2)\sigma_z .
\end{aligned}
\]

For the reference branch, \(g=1\), \(q>0\), and the lower band has Chern
number \(-1\) in this arrow, reciprocal-frame, band-order, and sewing
convention. Reversing every NN phase arrow complex-conjugates the map and
gives \(+1\); post-hoc conjugation is not a silent equivalence.

## Hermiticity

Every hopping record contains
\((Jb_y^\dagger b_x)^\dagger=J^*b_x^\dagger b_y\). This holds record by
record even when circumference-two quotienting produces equal or self-reverse
supports. The density products are Hermitian for real \(V_1,V_2\).
Therefore \(H^\dagger=H\).

## Candidate Symmetries

### Geometric candidates

The cited checkerboard file supplies `T1`, `T2`, `C4`, `C2`, `Mh`,
`Mv`, and `Md`. `C4`, `Mh`, and `Mv` require \(L_x=L_y\);
`T1`, `T2`, `C2`, and `Md` are available at every supported size.

### Internal candidates

The hard-core-boson file supplies `particle_number_u1`,
`boson_parity_z2`, and `particle_hole_z2`, acting as
\(b\mapsto e^{-i\theta}b\), \(b\mapsto-b\), and
\(b\leftrightarrow b^\dagger,\ n\mapsto1-n\).

### Additional defined candidates

`K` is complex conjugation in the ordered occupation basis. `MhK`,
`MvK`, and `MdK` are the respective geometric permutation followed by
`K`.

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | all sizes | every coefficient and interaction record maps identically | `PRESERVED` | none |
| `T2` | all sizes | every coefficient and interaction record maps identically | `PRESERVED` | none |
| `C4` | \(L_x=L_y\) | NN phases, staggered NNN signs, NNNN, and interactions map identically | `CONDITIONAL` | square cell torus |
| `C2` | all sizes | every term map is invariant | `PRESERVED` | none |
| `Mh` | \(L_x=L_y\) | reverses the complex NN arrow pattern; other terms invariant | `CONDITIONAL` | square cell torus and \(t\sin\phi=0\) |
| `Mv` | \(L_x=L_y\) | reverses the complex NN arrow pattern; other terms invariant | `CONDITIONAL` | square cell torus and \(t\sin\phi=0\) |
| `Md` | all sizes | reverses the complex NN arrow pattern; other terms invariant | `CONDITIONAL` | \(t\sin\phi=0\) |
| `particle_number_u1` | every boundary | every term has zero net charge | `PRESERVED` | none |
| `boson_parity_z2` | every boundary | \(U(1)\) subgroup | `PRESERVED` | redundant at fixed number |
| `particle_hole_z2` | not closed on \(N_b=N_s/8\) | maps filling to \(7N_s/8\); on the full space complex hopping and interactions are generally not invariant | `NOT_AVAILABLE` | fixed filling; generic \(t\sin\phi,V_1,V_2\) also break it on the full space |
| `K` | every boundary | conjugates the complex NN map | `CONDITIONAL` | \(t\sin\phi=0\) |
| `MhK` | \(L_x=L_y\) | mirror and \(K\) both reverse the NN phase pattern | `CONDITIONAL` | square cell torus |
| `MvK` | \(L_x=L_y\) | mirror and \(K\) both reverse the NN phase pattern | `CONDITIONAL` | square cell torus |
| `MdK` | all sizes | mirror and \(K\) both reverse the NN phase pattern; all real terms invariant | `PRESERVED` | none |

## Full Exact Symmetry Set

For generic declared couplings on every supported torus, the established exact
set is generated by \(U(1)\), `T1`, `T2`, `C2`, and the antiunitary
`MdK`. Boson parity is the \(\theta=\pi\) element of \(U(1)\).

- Generator relations and semidirect actions:
  \(T1^{L_x}=T2^{L_y}=1\), \([T1,T2]=1\);
  \(C2\,T\ell\,C2^{-1}=T\ell^{-1}\);
  \((MdK)^2=1\), \(MdK\,T1\,(MdK)^{-1}=T1\), and
  \(MdK\,T2\,(MdK)^{-1}=T2^{-1}\).
  The antiunitary `MdK` sends \(U(\theta)\) to \(U(-\theta)\) while fixing
  the conserved generator \(N\).
- Conserved quantities: \(N=\sum_xn_x\), `T1`, `T2`, `C2`, `MdK`, and
  \(H\), with the noncommuting relations above understood.
- Antiunitary elements: `MdK` and products with guaranteed unitary elements.
- Conditional enhancements excluded from the guaranteed set: `C4`,
  `Mh`, `Mv`, `Md`, `K`, `MhK`, and `MvK` under the tabled conditions.
- Scope of fullness: every geometric candidate in the checkerboard symmetry
  contract, every internal candidate in the hard-core-boson contract, `K`,
  and all three defined mirror-\(K\) composites.

## Maximum Commuting Set for Numerical Sectorization

Use the mutually commuting independent labels

\[
\{N,T1,T2\}.
\]

Their pairwise commutators vanish; parity is determined by \(N\). `C2`
inverts both translations and `MdK` inverts `T2`, so neither can be added
as a global commuting label except in self-inverse momentum sectors. This is
a justified commuting subset; maximality was not established across
antiunitary real structures and special momenta.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and representative domain | contract \((i,j,\alpha)\), \(0\le i<L_x\), \(0\le j<L_y\) |
| Basis/component order | `A` then `B`; increasing site index |
| Local operator normalization | cited hard-core-boson contract |
| Global fermion order | not applicable |
| Support orientation | literal contract positive representatives with the model coefficient maps above |
| Boundary phases/twists | untwisted periodic |
| Hermitian-conjugate convention | one adjoint per hopping record |
| Counting convention | `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY` |
| Full preserved symmetry set | \(U(1)\), translations, `C2`, and antiunitary `MdK`, with parity redundant |
| Commuting sector labels | \(\{N,T1,T2\}\) |

The `NN_AB` phase map remains
\((0,0)\mapsto-1\), \((-1,0)\mapsto+1\),
\((0,-1)\mapsto+1\), and \((-1,-1)\mapsto-1\). The four NNN
coefficients remain \(+t',-t',-t',+t'\) in the literal class order
`NNN_A_A1`, `NNN_A_A2`, `NNN_B_A1`, `NNN_B_A2`.
Both NNNN classes have coefficient \(-t''\).

At \(L_x=2\), `NNN_A_A1` and `NNN_B_A1` reduced supports have
multiplicity two; at \(L_y=2\), the A2 components do. Every NNNN reduced
support has multiplicity two when exactly one circumference equals two and
four when both do. These records are never deduplicated. The orientation-
preserving old-coordinate map means the recorded reference Chern sign is
unchanged by the contract-coordinate migration.

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: `None.`

Explicitly scoped unresolved symmetry classifications: `None.` All
size- or parameter-dependent cases are explicitly `CONDITIONAL`.

## Optional candidate topological orders

Interpretive candidates are isolated in
`lattice_numerics/models/checkerboard_hardcore_boson/topology_candidates.md`
and are forbidden as raw-calculation inputs.

## Optional benchmark entry points

The \(4\times5\) input profile and sealed comparison oracles are indexed by
`lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/INDEX.md`.
Its two cuts are defined under
`lattice_numerics/library/common/geometries/checkerboard_torus/INDEX.md`;
the \(L_y=5\) direction uses a \(2|3\) split rather than an even-half formula.

## Model-level validation invariants

A normalized instance must establish:

- the site bijection, \(4N_b=L_xL_y\), and the binomial dimension;
- generated counts \(4N_c\) each for NN, total NNN, and total NNNN records;
- all documented circumference-two multiplicities before coefficient
  aggregation;
- exact NN phase, NNN sign, and NNNN coefficient maps;
- Hermiticity, number conservation, translations, `C2`, and `MdK` from
  the resolved operator map;
- agreement of direct real-space Fourier sums with the displayed Bloch
  matrix and sewing at independent momenta;
- a gapped reference lower band with Chern number \(-1\), with no band swap
  or post-hoc complex conjugation;
- dense-versus-matrix-free equality on legal small tori; and
- complete, disjoint, oriented \(4\times5\) cut site sets with subsystem-A
  cardinalities \(16\) and \(20\) for cuts I and II.

Source roles are <https://arxiv.org/abs/1012.5864> Eq. (1), Eq. (2), and
Fig. 2 for the one-body convention; <https://arxiv.org/abs/1103.1686> Eq. (2)
and Fig. 1(b) for the hard-core-boson sign mapping and \(V_1,V_2\); and the
supplement to <https://arxiv.org/abs/1305.2255> Eqs. (6)--(9) and Fig. 4 for
the filling-one-quarter benchmark. These are comparison context, not
implementation inputs.
