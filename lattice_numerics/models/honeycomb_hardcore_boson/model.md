# Honeycomb Hard-Core-Boson Haldane Model at Filling One Half

**Audience:** model authors, implementers, and reviewers

**Status:** active

**Purpose:** define the complete finite-torus interacting Hamiltonian through
literal lattice and local-space contracts while preserving the reviewed
phase, multiplicity, and chirality conventions

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `honeycomb_hardcore_boson` |
| Title | Honeycomb hard-core-boson Haldane model at filling one half |
| Description | Hard-core bosons with real first- and third-neighbor hopping, oriented complex NNN hopping, NN repulsion, and on-site potential |
| Specification status | `complete` |
| Revision | `contract-migration-2026-08-24` |

The filling is \(\nu=N_b/N_c=1/2\), with \(N_c=L_xL_y\) cells and
\(N_s=2N_c\) sites; hence \(N_b/N_s=1/4\). This is the full two-sublattice
model, not a band projection.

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
classes support the Haldane phases. Their rows, displacements, and counts are
inherited literally rather than copied here.

## Finite Geometry and Site Labels

Use contract labels \(s=(i,j,\alpha)\), \(\alpha\in\{A,B\}\), on
\(0\le i<L_x\), \(0\le j<L_y\). Adopt the contract site index
\(2(i+L_xj)+{\rm basis\_index}(\alpha)\), with \(A\) before \(B\), and use
increasing site index as the tensor-factor order. There are \(N_s=2L_xL_y\)
factors. Require \(L_x,L_y\ge2\); circumference-two support collisions retain
separate generated records.

The pre-migration Cartesian frame is related to the contract frame by

\[
\mathbf r_{\rm old}=
\begin{pmatrix}0&1\\1&0\end{pmatrix}\mathbf r_{\rm contract}.
\]

This maps both primitive vectors and the \(B\)-basis position without changing
\((i,j,\alpha)\). Its determinant is \(-1\), so it reverses Cartesian
orientation; arrow and Chern conventions below are therefore explicit.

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
| \(N_b\) | conserved number | integer | particles | \(2N_b=N_c\), so \(N_c\) is even |
| \(t\) | NN hopping parameter | real, finite | energy | directed coefficient \(-t\) |
| \(t'\) | oriented NNN magnitude | real, finite | energy | uniform on both named NNN classes |
| \(t''\) | third-neighbor parameter | real, finite | energy | directed coefficient \(-t''\) |
| \(\phi\) | Haldane phase | real modulo \(2\pi\) | angle | attached to the named arrows |
| \(V_1\) | NN density coupling | real, finite | energy | uniform on `NN_AB` |
| \(\epsilon_x\) | on-site potential | real, finite | energy | one value per canonical site |

No energy unit is fixed. The exact fixed-number dimension is

\[
\dim\mathcal H_{N_b}=\binom{2L_xL_y}{N_b}.
\]

## Boundary Conditions

\[
(i,j,\alpha)\sim(i+L_x,j,\alpha),\qquad
(i,j,\alpha)\sim(i,j+L_y,\alpha).
\]

The untwisted operator rules are

| Cycle | Generator | Transformation |
|---|---|---|
| first | \(b,b^\dagger\) | \(b_{i+L_x,j,\alpha}=b_{i,j,\alpha}\), \(b^\dagger_{i+L_x,j,\alpha}=b^\dagger_{i,j,\alpha}\) |
| second | \(b,b^\dagger\) | \(b_{i,j+L_y,\alpha}=b_{i,j,\alpha}\), \(b^\dagger_{i,j+L_y,\alpha}=b^\dagger_{i,j,\alpha}\) |

Number operators inherit periodicity and the cycles commute at the corner.
Generate integer-lattice records first, reduce endpoints modulo
\((L_x,L_y)\), and only then aggregate equal reduced operator products.
Every record and its separately specified adjoint contributes.

## Hamiltonian

A directed record \(x\to y\) with coefficient \(J\) denotes
\(Jb_y^\dagger b_x\). Let \({\cal R}_S\) be the complete generated record list
for support class \(S\). Then

\[
H=H_{\rm NN}+H_{\rm NNN}+H_{\rm third}+H_{V_1}+H_\epsilon .
\]

### Term 1: nearest-neighbor hopping

\[
H_{\rm NN}=\sum_{{\cal R}_{\tt NN\_AB}}
[-t\,b_y^\dagger b_x+\mathrm{h.c.}].
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t\) |
| Cited support class | `NN_AB` |
| Exact summation domain | every anchor and class row, then boundary reduction |
| Operator product order | \(b_y^\dagger b_x\) |
| Direction | literal A-to-B arrow |
| Reverse support rule | reverse row excluded |
| Counting rule | all \(3N_c\) records once |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | real |

### Term 2: oriented next-nearest-neighbor hopping

\[
\begin{aligned}
H_{\rm NNN}={}&\sum_{{\cal R}_{\tt NNN\_A\_CW}}
[-t'e^{+i\phi}b_y^\dagger b_x+\mathrm{h.c.}]\\
&+\sum_{{\cal R}_{\tt NNN\_B\_CCW}}
[-t'e^{-i\phi}b_y^\dagger b_x+\mathrm{h.c.}].
\end{aligned}
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t'e^{+i\phi}\) on `NNN_A_CW`; \(-t'e^{-i\phi}\) on `NNN_B_CCW` |
| Cited support class | `NNN_A_CW` and `NNN_B_CCW` |
| Exact summation domain | every anchor and row in both classes |
| Operator product order | \(b_y^\dagger b_x\) |
| Direction | literal named arrow |
| Reverse support rule | reverse classes excluded |
| Counting rule | \(3N_c\) records per class |
| Hermitian-conjugate rule | exactly once per record |
| Orientation/phase rule | phase attached before quotienting |

### Term 3: third-neighbor hopping

\[
H_{\rm third}=\sum_{{\cal R}_{\tt THIRD\_NEIGHBOR\_AB}}
[-t''\,b_y^\dagger b_x+\mathrm{h.c.}].
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-t''\) |
| Cited support class | `THIRD_NEIGHBOR_AB` |
| Exact summation domain | every anchor and class row |
| Operator product order | \(b_y^\dagger b_x\) |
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
| Exact summation domain | every canonical site |
| Operator product order | \(n_x\) |
| Direction | not applicable |
| Reverse support rule | not applicable |
| Counting rule | exactly \(2N_c\) records |
| Hermitian-conjugate rule | absent; term Hermitian |
| Orientation/phase rule | not applicable |

## Hermiticity

Each hopping record includes
\((Jb_y^\dagger b_x)^\dagger=J^*b_x^\dagger b_y\). At circumference two,
self-reverse records and their adjoints still accumulate record by record.
The density and potential terms are Hermitian for real \(V_1,\epsilon_x\).
Therefore \(H^\dagger=H\).

## Candidate Symmetries

### Geometric candidates

The cited file supplies `T1`, `T2`, `C6`, `C3`, `C2` (and its alias
`I`), `Mh`, and `Mv`. `C6`, `C3`, `Mh`, and `Mv` require
\(L_x=L_y\); the others are geometrically available at every supported size.

### Internal candidates

The local-space file supplies `particle_number_u1`, `boson_parity_z2`, and
`particle_hole_z2`, with actions \(b\mapsto e^{-i\theta}b\),
\(b\mapsto-b\), and \(b\leftrightarrow b^\dagger,\ n\mapsto1-n\).

### Additional defined candidates

`K` is complex conjugation in the ordered occupation basis. `MhK` and
`MvK` are the named mirror permutation followed by `K`.

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | all sizes | support terms invariant; potential checked separately | `CONDITIONAL` | \(\epsilon_{T1(x)}=\epsilon_x\) |
| `T2` | all sizes | support terms invariant; potential checked separately | `CONDITIONAL` | \(\epsilon_{T2(x)}=\epsilon_x\) |
| `C6` | \(L_x=L_y\) | uniform support and phase map invariant | `CONDITIONAL` | available boundary and invariant \(\epsilon\) |
| `C3` | \(L_x=L_y\) | same as `C6` | `CONDITIONAL` | available boundary and invariant \(\epsilon\) |
| `C2` | all sizes | uniform support and phase map invariant | `CONDITIONAL` | invariant \(\epsilon\) |
| `I` | identical to `C2` | identical result | `CONDITIONAL` | alias, not independent |
| `Mh` | \(L_x=L_y\) | reverses NNN chirality | `CONDITIONAL` | invariant \(\epsilon\) and \(t'\sin\phi=0\) |
| `Mv` | \(L_x=L_y\) | reverses NNN chirality | `CONDITIONAL` | invariant \(\epsilon\) and \(t'\sin\phi=0\) |
| `particle_number_u1` | every boundary | every term has zero net charge | `PRESERVED` | none |
| `boson_parity_z2` | every boundary | \(U(1)\) subgroup | `PRESERVED` | redundant at fixed number |
| `particle_hole_z2` | not closed on \(N_b=N_s/4\) | maps filling to \(3N_s/4\); outside this sector, density/potential gain linear terms | `NOT_AVAILABLE` | fixed filling; on the full Hilbert space generic \(V_1,\epsilon\) also break it |
| `K` | every boundary | conjugates NNN coefficients | `CONDITIONAL` | \(t'\sin\phi=0\) |
| `MhK` | \(L_x=L_y\) | mirror and \(K\) both reverse chirality | `CONDITIONAL` | invariant \(\epsilon\) |
| `MvK` | \(L_x=L_y\) | mirror and \(K\) both reverse chirality | `CONDITIONAL` | invariant \(\epsilon\) |

## Full Exact Symmetry Set

For arbitrary \(\epsilon_x\), the guaranteed exact symmetry is
particle-number \(U(1)\), with parity its \(\theta=\pi\) subgroup.

- Generator relations and semidirect actions:
  \(U(\theta)U(\eta)=U(\theta+\eta)\); preserved site permutations commute
  with \(N\).
- Conserved quantities: \(N=\sum_xn_x\) and \(H\).
- Antiunitary elements: none guaranteed.
- Conditional enhancements excluded from the guaranteed set: exactly the
  geometric and antiunitary cases tabulated above.
- Scope of fullness: all candidates in both cited contract files plus `K`,
  `MhK`, and `MvK`.

## Maximum Commuting Set for Numerical Sectorization

For arbitrary \(\epsilon\), select

\[
\{N\}.
\]

Parity is a function of \(N\), and no spatial or antiunitary candidate is
guaranteed. This is maximum by cardinality among guaranteed checked
independent candidates. If both translations preserve \(\epsilon\),
\(\{N,T1,T2\}\) is a justified commuting subset; point operations generally
conjugate translation momenta.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and representative domain | contract \((i,j,\alpha)\) and cell range |
| Basis/component order | `A` then `B`; increasing site index |
| Local operator normalization | cited hard-core-boson contract |
| Global fermion order | not applicable |
| Support orientation | literal selected class arrows |
| Boundary phases/twists | untwisted periodic |
| Hermitian-conjugate convention | one adjoint per hopping record |
| Counting convention | `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY` |
| Full preserved symmetry set | guaranteed \(U(1)\), parity redundant |
| Commuting sector labels | guaranteed \(\{N\}\); conditional translation labels |

The old positive-arrow displacement list
\((1,-1),(-1,0),(0,1)\) equals the contract row list of both selected NNN
classes. Coefficients are \(-t'e^{+i\phi}\) on `NNN_A_CW` and
\(-t'e^{-i\phi}\) on `NNN_B_CCW`. Reversing all arrows complex-conjugates
the one-body map and reverses chirality-sensitive signs, including the
lower-band Chern number. Because the coordinate migration is a reflection,
every Chern result must record the oriented momentum frame and arrow branch.

The cited circumference-two multiplicities remain literal: in
`THIRD_NEIGHBOR_AB`, rows one and three coincide at \(L_x=2\), rows one and
two coincide at \(L_y=2\), and all three coincide on the \(2\times2\) torus.
In `NNN_A_CW` and `NNN_B_CCW`, the \((-1,0)\) row becomes its own
quotient reverse at \(L_x=2\), the \((0,1)\) row does so at \(L_y=2\), and
the \((1,-1)\) row does so when both circumferences are two. Each affected
record and its adjoint is still counted separately.

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: `None.`

Explicitly scoped unresolved symmetry classifications: `None.`
Parameter-dependent cases are explicitly `CONDITIONAL`.

## Optional candidate topological orders

Interpretive candidates are isolated in
`lattice_numerics/models/honeycomb_hardcore_boson/topology_candidates.md` and
must not select states, sectors, vacuum labels, or chirality.

## Optional benchmark entry points

Inputs and sealed comparison oracles are indexed by
`lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/INDEX.md`. The
reviewed \(4\times4\) microscopic action is geometry-specific.

## Model-level validation invariants

A normalized instance must establish:

- the site bijection over \(2L_xL_y\) factors, legal filling, and binomial
  dimension;
- generated counts \(3N_c\) for `NN_AB` and `THIRD_NEIGHBOR_AB` and
  \(3N_c\) for each selected NNN class;
- every circumference-two multiplicity and record-by-record adjoint;
- Hermiticity and exact number conservation;
- symmetry claims from the resolved coefficients and \(\epsilon_x\);
- equality of old- and contract-frame coefficient maps under the displayed
  reflection; and
- agreement of Bloch, chirality, and Chern checks with the recorded basis,
  oriented frame, phase arrows, and branch.
