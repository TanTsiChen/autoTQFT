# Square-Lattice Toric Code

**Audience:** authors and reviewers of normalized lattice Hamiltonians

**Status:** active

**Purpose:** bind the square-lattice edge geometry and spin-one-half local
space to the toric-code Hamiltonian without selecting a numerical method

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `toric_code` |
| Title | Square-lattice toric code |
| Description | Uniform star and plaquette stabilizers on a periodic square cellulation |
| Specification status | complete |
| Revision | `2026-08-24-lattice-contract-migration` |

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/square/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/square/symmetries.md`
- Selected named support classes: `HORIZONTAL_EDGE`, `VERTICAL_EDGE`,
  `STAR_INCIDENT_EDGES`, and `PLAQUETTE_BOUNDARY_EDGES_CCW`.

`HORIZONTAL_EDGE` and `VERTICAL_EDGE` carry the local spin factors.
`STAR_INCIDENT_EDGES` supplies the canonical four-factor order for every star,
and `PLAQUETTE_BOUNDARY_EDGES_CCW` supplies the canonical four-factor order for
every plaquette. The traversal signs of the plaquette boundary do not alter its
Pauli-\(Z\) product.

## Finite Geometry and Site Labels

The vertex labels are the canonical square-lattice labels \((i,j,A)\). The
local degrees of freedom instead live on the derived edge objects, abbreviated

\[
h_{i,j}=\operatorname{HORIZONTAL\_EDGE}(i,j),\qquad
v_{i,j}=\operatorname{VERTICAL\_EDGE}(i,j).
\]

- `Lx` and `Ly` are integer parameters satisfying `Lx >= 2` and `Ly >= 2`.
- Representative cells are \(0\le i<L_x\), \(0\le j<L_y\).
- The vertex basis-label set is `(A)`; the edge-class order is horizontal then
  vertical when a deterministic label listing is required.
- The cellulation has \(L_xL_y\) vertices, \(L_xL_y\) plaquettes, and
  \(2L_xL_y\) distinct edge objects.
- The anchor and edge class are part of an edge identity. In particular,
  parallel edge objects with equal unordered endpoint sets at circumference
  two remain distinct.
- No numerical one-dimensional ordering is part of the Hamiltonian. Any
  implementation order must provide a bijection to the canonical `h[i,j]` and
  `v[i,j]` labels.

The lower bound `Lx,Ly >= 2` is a physical scope of this finite cellulation,
not an operational cutoff.

## Local Hilbert Space

| Repository-relative definition | Assigned sites | Exact dimension | Ordered basis | Statistics |
|---|---|---:|---|---|
| `lattice_contract/local_hilbert_spaces/spins/su2_spin_half.md` | Every `HORIZONTAL_EDGE` and `VERTICAL_EDGE` object | 2 | \((|\uparrow\rangle,|\downarrow\rangle)\) | spin |

The Hamiltonian uses the Pauli normalization from the cited local-space file,
\(\sigma^a=2S^a\).

| Symbol | Meaning/action | Normalization | Adjoint |
|---|---|---|---|
| \(\sigma^x_e\) | Pauli \(X\) on edge \(e\) | Eigenvalues \(\pm1\) | \((\sigma^x_e)^\dagger=\sigma^x_e\) |
| \(\sigma^y_e\) | Pauli \(Y\) on edge \(e\) | Eigenvalues \(\pm1\) | \((\sigma^y_e)^\dagger=\sigma^y_e\) |
| \(\sigma^z_e\) | Pauli \(Z\) on edge \(e\) | Eigenvalues \(\pm1\) | \((\sigma^z_e)^\dagger=\sigma^z_e\) |

Operators on distinct edge factors commute, as fixed by the cited spin-space
contract.

## Parameters

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| \(L_x\) | Cells in the first periodic direction | Integer, \(L_x\ge2\) | dimensionless | One global size |
| \(L_y\) | Cells in the second periodic direction | Integer, \(L_y\ge2\) | dimensionless | One global size |
| \(J_e\) | Star coupling | Real, \(J_e>0\) | energy | Uniform on `STAR_INCIDENT_EDGES` |
| \(J_m\) | Plaquette coupling | Real, \(J_m>0\) | energy | Uniform on `PLAQUETTE_BOUNDARY_EDGES_CCW` |

No default values and no energy-unit choice are part of the model. A benchmark
may separately choose one coupling as its energy unit.

## Boundary Conditions

### Coordinate identifications

The standard untwisted torus identifies every edge anchor by

\[
\begin{aligned}
h_{i+L_x,j}&=h_{i,j},& h_{i,j+L_y}&=h_{i,j},\\
v_{i+L_x,j}&=v_{i,j},& v_{i,j+L_y}&=v_{i,j}.
\end{aligned}
\]

### Operator transformations

| Cycle | Generator | Transformation |
|---|---|---|
| First cycle | \(\sigma^a_{h_{i,j}},\sigma^a_{v_{i,j}}\) | \(i\mapsto i+L_x\) leaves the edge class and \(\sigma^a\) unchanged for every \(a=x,y,z\) |
| Second cycle | \(\sigma^a_{h_{i,j}},\sigma^a_{v_{i,j}}\) | \(j\mapsto j+L_y\) leaves the edge class and \(\sigma^a\) unchanged for every \(a=x,y,z\) |

There is no boundary phase or spin twist. The two reductions commute, so corner
reduction is path independent. Reduce an edge anchor before evaluating a local
operator; no coefficient is introduced by that reduction.

## Hamiltonian

Write

\[
H=H_e+H_m.
\]

### Term 1: star stabilizers

For the star anchored at vertex \((i,j,A)\),

\[
A_{i,j}=\sigma^x_{h_{i,j}}\sigma^x_{h_{i-1,j}}
          \sigma^x_{v_{i,j}}\sigma^x_{v_{i,j-1}},\qquad
H_e=-J_e\sum_{i=0}^{L_x-1}\sum_{j=0}^{L_y-1}A_{i,j}.
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-J_e\) |
| Cited support class | `STAR_INCIDENT_EDGES` |
| Exact summation domain | One anchor \((i,j,A)\) in every representative cell, with edge anchors reduced on the torus |
| Operator product order | The canonical four-edge order of the cited support |
| Direction | Not applicable |
| Reverse support rule | Not applicable |
| Counting rule | Exactly one star per vertex, hence \(L_xL_y\) terms |
| Hermitian-conjugate rule | Absent because the product is Hermitian |
| Orientation/phase rule | No phase; all four factors are \(\sigma^x\) |

### Term 2: plaquette stabilizers

For the plaquette anchored at \((i,j)\),

\[
B_{i,j}=\sigma^z_{h_{i,j}}\sigma^z_{v_{i+1,j}}
          \sigma^z_{h_{i,j+1}}\sigma^z_{v_{i,j}},\qquad
H_m=-J_m\sum_{i=0}^{L_x-1}\sum_{j=0}^{L_y-1}B_{i,j}.
\]

| Required item | Definition |
|---|---|
| Coefficient | \(-J_m\) |
| Cited support class | `PLAQUETTE_BOUNDARY_EDGES_CCW` |
| Exact summation domain | One anchor \((i,j)\) in every representative cell, with edge anchors reduced on the torus |
| Operator product order | The canonical counterclockwise four-edge order of the cited support |
| Direction | The support is oriented, but orientation signs do not change a Pauli-\(Z\) product |
| Reverse support rule | Reversal is excluded and would give the same commuting product |
| Counting rule | Exactly one plaquette per cell, hence \(L_xL_y\) terms |
| Hermitian-conjugate rule | Absent because the product is Hermitian |
| Orientation/phase rule | No phase; all four factors are \(\sigma^z\) |

Every stabilizer squares to the identity. Any star and plaquette share zero or
two edge factors, so all \(A_{i,j}\) and \(B_{k,l}\) commute. The torus obeys

\[
\prod_{i,j}A_{i,j}=\mathbf1,\qquad
\prod_{i,j}B_{i,j}=\mathbf1.
\]

Canonical noncontractible loop representatives are

\[
\begin{aligned}
W_x^Z&=\prod_{i=0}^{L_x-1}\sigma^z_{h_{i,0}},&
W_y^Z&=\prod_{j=0}^{L_y-1}\sigma^z_{v_{0,j}},\\
W_x^X&=\prod_{i=0}^{L_x-1}\sigma^x_{v_{i,0}},&
W_y^X&=\prod_{j=0}^{L_y-1}\sigma^x_{h_{0,j}}.
\end{aligned}
\]

They commute with \(H\). The crossing pairs
\((W_x^Z,W_y^X)\) and \((W_y^Z,W_x^X)\) anticommute; the other canonical pairs
commute. A workflow must record its actual loop paths and verify the same
relations before using loop labels.

## Hermiticity

Each Pauli factor is Hermitian. Factors within one term act on distinct edge
objects and commute, so \(A_{i,j}^\dagger=A_{i,j}\) and
\(B_{i,j}^\dagger=B_{i,j}\). With real \(J_e,J_m\),

\[
H^\dagger=H.
\]

No implicit Hermitian-conjugate term or coefficient convention is used.

## Candidate Symmetries

### Geometric candidates

The candidates `T1`, `T2`, `C4`, `C2`, `Mx`, `My`, and `Md`, including their
finite-torus requirements and their lifts to horizontal and vertical edge
objects, are exactly those in the cited square symmetry file. `C4` and `Md`
require \(L_x=L_y\); the displayed `C2`, `Mx`, and `My` descend on every
supported rectangular torus.

### Internal candidates

From the cited spin space, `spin_su2` rotates the Pauli vector,
`spin_u1_z` rotates \(\sigma^x,\sigma^y\) about \(z\), `pi_rotation_z2`
negates \(\sigma^x,\sigma^y\) and fixes \(\sigma^z\), and `time_reversal`
is the antiunitary action that negates every Pauli component.

### Additional defined candidates

Every \(A_{i,j}\) and \(B_{i,j}\) is a commuting integral. The four loop
operators above are additional conserved operators with the stated crossing
algebra. These operators are included in the checked candidate universe; no
expected ground-space dimension is assumed.

The global rotations by \(\pi\) about \(x\) and \(y\), denoted
`global_pi_x` and `global_pi_y`, are also checked together with the contract's
`pi_rotation_z2`. Each negates the two perpendicular Pauli components on every
edge. With \(E=2L_xL_y\) edge factors, their many-body representatives square
to \(+1\), commute, and obey \(U_xU_z=U_y\); their adjoint actions form a
Klein four group.

## Preserved, Broken, and Conditional Symmetries

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `T1` | Every supported torus | Permutes stars among stars and plaquettes among plaquettes | PRESERVED | Uniform \(J_e,J_m\) |
| `T2` | Every supported torus | Permutes stars among stars and plaquettes among plaquettes | PRESERVED | Uniform \(J_e,J_m\) |
| `C4` | \(L_x=L_y\) | Preserves both support families and their uniform coefficients | CONDITIONAL | Preserved exactly when the square-torus action is available |
| `C2` | Every supported torus | Preserves both support families and coefficients | PRESERVED | No additional parameter condition |
| `Mx` | Every supported torus | Preserves both support families and coefficients | PRESERVED | No additional parameter condition |
| `My` | Every supported torus | Preserves both support families and coefficients | PRESERVED | No additional parameter condition |
| `Md` | \(L_x=L_y\) | Preserves both support families and coefficients | CONDITIONAL | Preserved exactly when the diagonal mirror is available |
| `spin_su2` | Every local tensor product | Generic rotations fail to preserve at least one Pauli-axis term | BROKEN | A generic (z)-rotation breaks a star; a generic (x)-rotation breaks a plaquette |
| `spin_u1_z` | Every local tensor product | A generic \(z\)-rotation mixes \(\sigma^x\) and \(\sigma^y\) in every star | BROKEN | The star term is not invariant for generic angle |
| `pi_rotation_z2` | Every local tensor product | Four \(\sigma^x\) signs cancel; plaquettes are fixed | PRESERVED | Global action on every edge |
| `global_pi_x` | Every local tensor product | Stars are fixed; four \(\sigma^z\) signs cancel in every plaquette | PRESERVED | Global action on every edge |
| `global_pi_y` | Every local tensor product | Four signs cancel in both support families | PRESERVED | Global action on every edge |
| `time_reversal` | Every local tensor product | Four signs cancel in both star and plaquette products; real coefficients are fixed | PRESERVED | Global antiunitary action on every edge |
| Star integrals \(A_{i,j}\) | Every supported torus | Commute with every star and plaquette term | PRESERVED | Two shared-edge anticommutations cancel |
| Plaquette integrals \(B_{i,j}\) | Every supported torus | Commute with every star and plaquette term | PRESERVED | Two shared-edge anticommutations cancel |
| \(W_x^Z,W_y^Z,W_x^X,W_y^X\) | Every supported torus | Commute with every Hamiltonian term | PRESERVED | Closed noncontractible paths meet every opposite stabilizer evenly |

## Full Exact Symmetry Set

For all legal rectangular sizes, the established geometric group is generated
by the torus translations and the available rectangular point group,
\((\mathbb Z_{L_x}\times\mathbb Z_{L_y})\rtimes D_2\). It is enhanced to the
square-torus \(D_4\) action when \(L_x=L_y\). The checked exact internal
unitary subgroup contains the Klein four group generated by `global_pi_x` and
`pi_rotation_z2`, with `global_pi_y` their product. Global `time_reversal`
extends it antiunitarily. The checked exact operator set also contains the
complete star/plaquette stabilizer algebra and the four loop operators with
their noncommuting crossing-pair algebra.

- Generator relations and semidirect actions: `T1^Lx = T2^Ly = 1`,
  `T1*T2 = T2*T1`; point actions conjugate translations and edge labels as in
  the cited symmetry file.
- Conserved quantities: all \(A_{i,j}\), all \(B_{i,j}\), and all four displayed
  loop operators, subject to the two global stabilizer identities and loop
  crossing relations.
- Internal relations: with \(E=2L_xL_y\),
  \(U_x^2=U_y^2=U_z^2=\Theta^2=1\), the three \(U_a\) commute, and
  \(U_xU_z=U_y\). They fix every stabilizer.
  On a Pauli loop, \(U_a\) contributes one minus sign per factor whose axis is
  perpendicular to \(a\), while \(\Theta\) contributes \((-1)^{\ell}\) to a
  loop of length \(\ell\).
- Antiunitary elements: global `time_reversal` and its products with preserved
  unitary elements. It commutes with the global pi rotations as an adjoint
  action.
- Conditional enhancements excluded from the guaranteed rectangular set:
  `C4`, `Md`, and the resulting \(D_4\) point group when \(L_x=L_y\).
- Scope of fullness: the geometric candidates in the square contract, the
  internal candidates in the spin-one-half contract, and the explicitly
  defined stabilizer and loop operators. It does not claim to enumerate every
  function of \(H\).

## Maximum Commuting Set for Numerical Sectorization

A stabilizer-first commuting choice is

\[
\left\{A_{i,j}\right\}_{(i,j)\ne(L_x-1,L_y-1)}
\cup
\left\{B_{i,j}\right\}_{(i,j)\ne(L_x-1,L_y-1)}
\cup\{W_x^Z,W_y^Z\}.
\]

All selected operators commute pairwise. One star and one plaquette are omitted
because of the two global product identities. The remaining \(L_xL_y-1\)
stars are independent by connected vertex-edge incidence. The remaining
\(L_xL_y-1\) plaquette boundaries and the two noncontractible \(Z\) loops form
an independent basis of the torus \(Z\)-cycle space. The \(X\)- and \(Z\)-type
parts introduce no mixed dependence, so the displayed labels are independent.
The two \(X\)-type loops cannot be added because each anticommutes with one
selected \(Z\)-type loop.

The global \(U_z\) is already a product in the selected \(Z\)-cycle algebra.
Global \(U_x\) and \(U_y\) are either products of selected star operators when
their all-edge cycle is homologically trivial or carry an \(X\)-loop factor
that conflicts with a selected \(Z\) loop; they add no independent compatible
label. Time reversal is antiunitary rather than an ordinary simultaneous
eigenvalue label and, for odd loop length, exchanges the corresponding loop
sectors.
Translations and point operations permute the anchored stabilizers and are not
simultaneously asserted as labels of this stabilizer-first choice. Conversely,
a translation-sector calculation may use the justified commuting subset
\(\{T_1,T_2,H\}\) after keeping the stabilizer algebra as validated integrals
rather than individual sector labels.

This is **a justified commuting subset; maximality was not established**.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and representative domain | Edge objects `h[i,j]`, `v[i,j]` with \(0\le i<L_x\), \(0\le j<L_y\) |
| Basis/component order | Spin basis \((|\uparrow\rangle,|\downarrow\rangle)\); horizontal edge class precedes vertical only for deterministic listings |
| Local operator normalization | \(\sigma^a=2S^a\), with Pauli eigenvalues \(\pm1\) |
| Global fermion order | Not applicable; distinct spin factors commute |
| Support orientation | Canonical star factor order and counterclockwise plaquette boundary from the square contract |
| Boundary phases/twists | None; untwisted periodic identification |
| Hermitian-conjugate convention | No generated adjoints; every stabilizer product is Hermitian |
| Counting convention | One anchor-keyed star and plaquette per cell; edge identities are never endpoint-deduplicated |
| Full preserved symmetry set | Rectangular translations and \(D_2\), square-size \(D_4\) enhancement, discrete internal/antiunitary actions, stabilizers, and loops as classified above |
| Commuting sector labels | Stabilizer-first set above, or separately the translation-compatible justified subset |

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items: `None.`

Explicitly scoped unresolved symmetry classifications: `None.` Conditional
rows have complete boundary or parameter conditions.

## Optional candidate topological orders

Interpretive candidates are isolated in
`lattice_numerics/models/toric_code/topology_candidates.md`. They are not
Hamiltonian, state-selection, workflow-routing, sector-selection, or optimizer
inputs.

## Optional benchmark entry points

Benchmark profiles and sealed oracles are indexed by
`lattice_numerics/models/toric_code/benchmarks/INDEX.md`. They may be opened
only after the corresponding raw artifact is validated, sealed, and hashed.

## Model-level validation invariants

A normalized instance must establish:

- `Lx >= 2`, `Ly >= 2`, and exactly `2 * Lx * Ly` unique edge-object labels;
- exactly `Lx * Ly` stars and `Lx * Ly` plaquettes with four distinct edge
  objects in every support, including at circumference two;
- the exact displayed coefficient signs and Hamiltonian Hermiticity;
- pairwise star/plaquette commutation and the two global product identities;
- the four loop commutators with \(H\) and both crossing-pair
  anticommutators;
- invertible canonical edge-label encoding; and
- every geometric action used downstream as an exact edge-label permutation
  preserving the resolved term map.
