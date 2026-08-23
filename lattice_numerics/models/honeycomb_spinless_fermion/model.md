# Honeycomb Spinless-Fermion Haldane Model at Filling One Third

**Audience:** model authors, implementers, and reviewers

**Status:** active

**Purpose:** define the full interacting spinless-fermion Hamiltonian through
literal contracts while preserving its Fock-order, phase, multiplicity, and
chirality conventions

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `honeycomb_spinless_fermion` |
| Title | Honeycomb spinless-fermion Haldane model at filling one third |
| Description | Spinless fermions with the honeycomb Haldane one-body map, NN repulsion, and on-site potential |
| Specification status | `complete` |
| Revision | `contract-migration-2026-08-24` |

The filling is \(\nu=N_f/N_c=1/3\), with \(N_c=L_xL_y\) and
\(N_s=2N_c\), so \(N_f/N_s=1/6\). This is the full real-space model, not a
lowest-band projection.

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/honeycomb/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/honeycomb/symmetries.md`
- Selected support classes: `SITE`, `NN_AB`, `THIRD_NEIGHBOR_AB`,
  `NNN_A_CW`, and `NNN_B_CCW`.
- Finite-torus rule: `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY`.

`SITE` supports the potential, `NN_AB` supports NN hopping and interaction,
`THIRD_NEIGHBOR_AB` supports third-neighbor hopping, and the two selected NNN
classes support the Haldane phases. Their geometry and generated record tables
are inherited literally.

## Finite Geometry and Site Labels

Use \(s=(i,j,\alpha)\), \(\alpha\in\{A,B\}\), on
\(0\le i<L_x\), \(0\le j<L_y\), with contract site index
\(2(i+L_xj)+{\rm basis\_index}(\alpha)\) and \(A\) before \(B\).
Require \(L_x,L_y\ge2\). Circumference-two collisions retain distinct
generated records.

The selected global fermion order is increasing contract site index:

\[
|\{n_x\}\rangle=\prod_{x=0}^{N_s-1}(c_x^\dagger)^{n_x}
|{\rm vac}\rangle .
\]

Every site permutation, including translations and subsystem reorderings, is
lifted to Fock space with the occupied-mode permutation parity implied by this
order.

The pre-migration and contract Cartesian frames obey

\[
\mathbf r_{\rm old}=
\begin{pmatrix}0&1\\1&0\end{pmatrix}\mathbf r_{\rm contract}.
\]

This preserves labels but has determinant \(-1\), so it reverses Cartesian
orientation. Arrow and Chern orientation are recorded explicitly below.

## Local Hilbert Space

| Repository-relative definition | Assigned sites | Exact dimension | Ordered basis | Statistics |
|---|---|---:|---|---|
| `lattice_contract/local_hilbert_spaces/fermions/spinless_fermion.md` | every `A` and `B` mode | 2 | \((|0\rangle,|1\rangle)\) | fermion |

| Symbol | Meaning/action | Normalization | Adjoint |
|---|---|---|---|
| \(c_x\) | annihilation | \(c_x|1\rangle=|0\rangle\), with global CAR signs fixed above | \(c_x^\dagger\) |
| \(c_x^\dagger\) | creation | \(c_x^\dagger|0\rangle=|1\rangle\), with global CAR signs fixed above | \(c_x\) |
| \(n_x\) | occupation | \(n_x=c_x^\dagger c_x\), spectrum \(\{0,1\}\) | \(n_x\) |

The CAR and all remaining algebra are inherited from the cited local-space
contract; equal local dimensions do not identify this with the boson model.

## Parameters

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| \(L_x,L_y\) | torus circumferences | integers | cells | \(L_x,L_y\ge2\) |
| \(N_c,N_s\) | cell/mode counts | integers | none | \(N_c=L_xL_y\), \(N_s=2N_c\) |
| \(N_f\) | conserved fermion number | integer | particles | \(3N_f=N_c\), so \(N_c\) is divisible by three |
| \(t\) | NN hopping parameter | real, finite | energy | directed coefficient \(-t\) |
| \(t'\) | oriented NNN magnitude | real, finite | energy | uniform on both named NNN classes |
| \(t''\) | third-neighbor parameter | real, finite | energy | directed coefficient \(-t''\) |
| \(\phi\) | Haldane phase | real modulo \(2\pi\) | angle | attached to the named arrows |
| \(V_1\) | NN density coupling | real, finite | energy | uniform on `NN_AB` |
| \(\epsilon_x\) | on-site potential | real, finite | energy | one value per canonical mode |

No energy unit is fixed. The exact fixed-number dimension is

\[
\dim\mathcal H_{N_f}=\binom{2L_xL_y}{N_f}.
\]

## Boundary Conditions

\[
(i,j,\alpha)\sim(i+L_x,j,\alpha),\qquad
(i,j,\alpha)\sim(i,j+L_y,\alpha).
\]

| Cycle | Generator | Transformation |
|---|---|---|
| first | \(c,c^\dagger\) | \(c_{i+L_x,j,\alpha}=c_{i,j,\alpha}\), \(c^\dagger_{i+L_x,j,\alpha}=c^\dagger_{i,j,\alpha}\) |
| second | \(c,c^\dagger\) | \(c_{i,j+L_y,\alpha}=c_{i,j,\alpha}\), \(c^\dagger_{i,j+L_y,\alpha}=c^\dagger_{i,j,\alpha}\) |

Number operators are periodic and the untwisted cycles commute. Generate
integer-lattice records first, reduce endpoints, and then aggregate equal
reduced bilinears. Each record and its separately specified adjoint
contributes. The operator equalities above do not remove Fock-space signs from
the second-quantized lift of a mode permutation.

## Hamiltonian

A directed record \(x\to y\) with coefficient \(J\) denotes
\(Jc_y^\dagger c_x\). Let \({\cal R}_S\) be the complete generated record list
of named class \(S\). Then

\[
H=H_{\rm NN}+H_{\rm NNN}+H_{\rm third}+H_{V_1}+H_\epsilon .
\]

### Term 1: nearest-neighbor hopping

\[
H_{\rm NN}=\sum_{{\cal R}_{\tt NN\_AB}}
[-t\,c_y^\dagger c_x+\mathrm{h.c.}].
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t\) |
| Cited support class | `NN_AB` |
| Exact summation domain | every anchor and class row, then boundary reduction |
| Operator product order | \(c_y^\dagger c_x\) |
| Direction | literal A-to-B arrow |
| Reverse support rule | reverse row excluded |
| Counting rule | all \(3N_c\) records once |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | real |

### Term 2: oriented next-nearest-neighbor hopping

\[
\begin{aligned}
H_{\rm NNN}={}&\sum_{{\cal R}_{\tt NNN\_A\_CW}}
[-t'e^{+i\phi}c_y^\dagger c_x+\mathrm{h.c.}]\\
&+\sum_{{\cal R}_{\tt NNN\_B\_CCW}}
[-t'e^{-i\phi}c_y^\dagger c_x+\mathrm{h.c.}].
\end{aligned}
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t'e^{+i\phi}\) on `NNN_A_CW`; \(-t'e^{-i\phi}\) on `NNN_B_CCW` |
| Cited support class | `NNN_A_CW` and `NNN_B_CCW` |
| Exact summation domain | every anchor and row in both classes |
| Operator product order | \(c_y^\dagger c_x\) |
| Direction | literal named arrow |
| Reverse support rule | reverse classes excluded |
| Counting rule | \(3N_c\) records per class |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | phase attached before quotienting |

### Term 3: third-neighbor hopping

\[
H_{\rm third}=\sum_{{\cal R}_{\tt THIRD\_NEIGHBOR\_AB}}
[-t''\,c_y^\dagger c_x+\mathrm{h.c.}].
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t''\) |
| Cited support class | `THIRD_NEIGHBOR_AB` |
| Exact summation domain | every anchor and class row |
| Operator product order | \(c_y^\dagger c_x\) |
| Direction | literal A-to-B arrow |
| Reverse support rule | reverse row excluded |
| Counting rule | all \(3N_c\) records, including \(L=2\) collisions |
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
| Exact summation domain | the \(3N_c\) NN records |
| Operator product order | \(n_xn_y\) |
| Direction | ignored after record selection |
| Reverse support rule | reverse row excluded |
| Counting rule | one per generated record, multiplicity retained |
| Hermitian-conjugate rule | absent; product Hermitian |
| Orientation/phase rule | not applicable |

### Term 5: on-site potential

\[
H_\epsilon=\sum_{{\cal R}_{\tt SITE}}\epsilon_xn_x .
\]

| Required item | Definition |
|---|---|
| Coefficient | real \(\epsilon_x\) |
| Cited support class | `SITE` |
| Exact summation domain | every canonical mode |
| Operator product order | \(n_x\) |
| Direction | not applicable |
| Reverse support rule | not applicable |
| Counting rule | exactly \(2N_c\) records |
| Hermitian-conjugate rule | absent; term Hermitian |
| Orientation/phase rule | not applicable |

## Hermiticity

Each hopping record includes
\((Jc_y^\dagger c_x)^\dagger=J^*c_x^\dagger c_y\). This remains valid for
self-reverse reduced records because records and adjoints are accumulated
separately. Density and potential terms are Hermitian for real
\(V_1,\epsilon_x\). Thus \(H^\dagger=H\).

## Candidate Symmetries

### Geometric candidates

The cited file supplies `T1`, `T2`, `C6`, `C3`, `C2` (and alias `I`),
`Mh`, and `Mv`. `C6`, `C3`, `Mh`, and `Mv` require \(L_x=L_y\);
the others are geometrically available at every supported size. Each site
permutation uses its exact second-quantized fermionic lift.

### Internal candidates

The local-space file supplies `particle_number_u1` and
`fermion_parity_z2f`, acting as \(c\mapsto e^{-i\theta}c\) and
\(c\mapsto-c\), respectively.

### Additional defined candidates

`K` is spinless complex conjugation in the ordered occupation basis. `MhK`
and `MvK` are the named fermionic mirror lift followed by `K`.

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | all sizes | support terms invariant; potential checked separately | `CONDITIONAL` | \(\epsilon_{T1(x)}=\epsilon_x\) |
| `T2` | all sizes | support terms invariant; potential checked separately | `CONDITIONAL` | \(\epsilon_{T2(x)}=\epsilon_x\) |
| `C6` | \(L_x=L_y\) | uniform support and phase map invariant under fermionic lift | `CONDITIONAL` | available boundary and invariant \(\epsilon\) |
| `C3` | \(L_x=L_y\) | same as `C6` | `CONDITIONAL` | available boundary and invariant \(\epsilon\) |
| `C2` | all sizes | uniform support and phase map invariant | `CONDITIONAL` | invariant \(\epsilon\) |
| `I` | identical to `C2` | identical result | `CONDITIONAL` | alias, not independent |
| `Mh` | \(L_x=L_y\) | reverses NNN chirality | `CONDITIONAL` | invariant \(\epsilon\) and \(t'\sin\phi=0\) |
| `Mv` | \(L_x=L_y\) | reverses NNN chirality | `CONDITIONAL` | invariant \(\epsilon\) and \(t'\sin\phi=0\) |
| `particle_number_u1` | every boundary | all terms have net charge zero | `PRESERVED` | none |
| `fermion_parity_z2f` | every boundary | every term is fermion-even | `PRESERVED` | redundant as a \(U(1)\) subgroup here |
| `K` | every boundary | conjugates NNN coefficients | `CONDITIONAL` | \(t'\sin\phi=0\) |
| `MhK` | \(L_x=L_y\) | mirror and \(K\) both reverse chirality | `CONDITIONAL` | invariant \(\epsilon\) |
| `MvK` | \(L_x=L_y\) | mirror and \(K\) both reverse chirality | `CONDITIONAL` | invariant \(\epsilon\) |

## Full Exact Symmetry Set

For arbitrary \(\epsilon_x\), the guaranteed exact symmetry is
particle-number \(U(1)\); fermion parity is its \(\theta=\pi\) element and
also the intrinsic grading.

- Generator relations and semidirect actions:
  \(U(\theta)U(\eta)=U(\theta+\eta)\); every preserved even fermionic
  permutation lift commutes with \(N\).
- Conserved quantities: \(N=\sum_xn_x\) and \(H\).
- Antiunitary elements: none guaranteed.
- Conditional enhancements excluded from the guaranteed set: the geometric
  and antiunitary cases in the table.
- Scope of fullness: all candidates in both cited contract files plus `K`,
  `MhK`, and `MvK`.

## Maximum Commuting Set for Numerical Sectorization

For arbitrary \(\epsilon\), select

\[
\{N\}.
\]

Parity is determined by \(N\), and no spatial or antiunitary candidate is
guaranteed. This is maximum by cardinality among guaranteed checked
independent candidates. If both translations preserve \(\epsilon\), their
fermionic lifts commute with one another and \(N\), so \(\{N,T1,T2\}\) is a
justified commuting subset. Point operations generally conjugate momenta.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and representative domain | contract \((i,j,\alpha)\) and cell range |
| Basis/component order | `A` then `B` |
| Local operator normalization | cited spinless-fermion contract |
| Global fermion order | increasing contract site index |
| Support orientation | literal selected class arrows |
| Boundary phases/twists | untwisted periodic |
| Hermitian-conjugate convention | one adjoint per hopping record |
| Counting convention | `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY` |
| Full preserved symmetry set | guaranteed \(U(1)\), fermion parity redundant |
| Commuting sector labels | guaranteed \(\{N\}\); conditional translation labels |

The old arrow displacement list \((1,-1),(-1,0),(0,1)\) equals the contract
row list of both selected NNN classes. The coefficients are
\(-t'e^{+i\phi}\) on `NNN_A_CW` and \(-t'e^{-i\phi}\) on
`NNN_B_CCW`. Reversing every arrow complex-conjugates the one-body map and
reverses its Chern sign.

The cited circumference-two multiplicities remain literal: in
`THIRD_NEIGHBOR_AB`, rows one and three coincide at \(L_x=2\), rows one and
two coincide at \(L_y=2\), and all three coincide on the \(2\times2\) torus.
In `NNN_A_CW` and `NNN_B_CCW`, the \((-1,0)\) row becomes its own
quotient reverse at \(L_x=2\), the \((0,1)\) row does so at \(L_y=2\), and
the \((1,-1)\) row does so when both circumferences are two. Each affected
record and its adjoint is still counted separately.

For a Bloch reconstruction, use physical positions,

\[
c_{\mathbf k,\alpha}=N_c^{-1/2}\sum_{i,j}
e^{-i\mathbf k\cdot\mathbf r(i,j,\alpha)}c_{i,j,\alpha},
\]

and ordered basis \((A,B)\). With \(k_\ell=\mathbf k\cdot\mathbf a_\ell\),
the reciprocal-boundary sewing is
\[
D_1=D_2=\operatorname{diag}(1,e^{-2\pi i/3}),\qquad
h(\mathbf k+\mathbf b_\ell)=D_\ell h(\mathbf k)D_\ell^\dagger .
\]
Because the coordinate migration is a reflection, a Chern result must state
the oriented reciprocal frame and arrow branch.

At equal \(t,t',t'',\phi,\epsilon\), the complete one-particle matrix is
identical to that of `honeycomb_hardcore_boson`. Their many-body actions
differ through CAR and fermionic permutation parity.

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: `None.`

Explicitly scoped unresolved symmetry classifications: `None.`
Parameter-dependent cases are explicitly `CONDITIONAL`.

## Optional candidate topological orders

Interpretive candidates are isolated in
`lattice_numerics/models/honeycomb_spinless_fermion/topology_candidates.md`
and cannot select sectors, states, vacuum labels, or chirality.

## Optional benchmark entry points

The paper-scale \(4\times6\) profile and sealed comparison oracles are indexed
by
`lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/INDEX.md`.

## Model-level validation invariants

A normalized instance must establish:

- the site/mode bijection, \(3N_f=L_xL_y\), and the binomial dimension;
- generated counts \(3N_c\) for `NN_AB` and `THIRD_NEIGHBOR_AB` and
  \(3N_c\) for each selected NNN class;
- every circumference-two multiplicity and record-by-record adjoint;
- Hermiticity, number conservation, and resolved symmetry claims;
- equality to the honeycomb boson one-particle matrix at equal one-body
  parameters;
- direct real-space Fourier agreement including the displayed sewing;
- agreement of the lower-band Chern sign with the oriented frame and arrow
  branch; and
- dense-reference fermionic hopping, translation, and subsystem-reordering
  parity checks on legal small tori.

The physical and finite-size comparison source is Eq. (1), Fig. 1, and the
fermionic discussion of <https://arxiv.org/abs/1305.2255>. It is benchmark
context, not an implementation input.
