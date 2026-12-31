# Square-edge qubits with star, plaquette, and single-edge terms

**Audience:** human and AI authors, contract consumers, and reviewers
**Status:** complete physical definition within a draft contract; no numerical qualification
**Purpose:** exercise edge degrees of freedom, small periodic geometries, and parameter-dependent symmetries

## 1. Identity and definition status

| Item | Definition |
|---|---|
| Family label | `square-edge-qubit-fields` |
| Contract revision | [first contract draft](../lattice-model-contract-draft.md) |
| Author-declared definition status | `complete` |
| Physical description | Two-dimensional square cellulation with one qubit on every horizontal and vertical edge |

## 2. Definition dependencies

All physical definitions are inline. The draft's semantic rules apply; no
external operator or geometry table is needed. This specializes the square
edge conventions of the fork's toric-code model by adding explicit fields.
It does not import a phase assignment. A frozen handoff binds these exact
document bytes and the draft revision independently of its instance and plan.

## 3. Geometry and legal instances

Square vertices are `r=(x,y)` with primitive vectors `(1,0)` and `(0,1)`.
The edge `h(x,y)` connects `(x,y)` to `(x+1,y)` and has position
`(x+1/2,y)`; `v(x,y)` connects `(x,y)` to `(x,y+1)` and has position
`(x,y+1/2)`. Edge IDs include their anchor and class. Length is measured in
lattice-spacing units.

Allowed instances have integers `Lx,Ly >= 2`, representatives
`0 <= x < Lx`, `0 <= y < Ly`, and the periodic identifications in Section 5.
No open or twisted boundary is included in this family. Define
`E={h(x,y),v(x,y)}` over all representative anchors; there are `2*Lx*Ly`
distinct edge factors. At circumference two, anchored parallel edges remain
distinct even when their unordered endpoint sets coincide.

The ordered star support at `(x,y)` is
`[h(x,y),h(x-1,y),v(x,y),v(x,y-1)]`. The ordered plaquette support is
`[h(x,y),v(x+1,y),h(x,y+1),v(x,y)]`, traversed counterclockwise with
edge traversal signs `[+,+,-,-]`. The Pauli product below does not multiply
by those traversal signs. Every star and plaquette has four distinct factors
at the admitted sizes.

## 4. Hilbert space and operators

The full Hilbert space is the tensor product of all edge spaces `C^2`.
Each factor has ordered orthonormal basis `(|0>,|1>)` and bosonic tensor
statistics: operators on distinct factors commute. With `b in {0,1}`,

```text
I|b> = |b>
X|b> = |1-b>
Z|b> = (-1)^b |b>
Y = i X Z
I†=I, X†=X, Y†=Y, Z†=Z
```

These are Pauli matrices: `X=2*Sx`, `Y=2*Sy`, `Z=2*Sz` for spin-1/2
operators with `hbar=1`. There is no imposed Gauss law or stabilizer constraint.
Vertex and plaquette energies are terms in H. No representation truncation or
physical bit order is part of this family.

## 5. Parameters and boundary rules

| Symbol | Meaning | Domain | Units | Dependence |
|---|---|---|---|---|
| `Je,Jm` | Star and plaquette strengths | Positive real | Energy | Uniform |
| `hx,hz` | Single-edge field strengths | Real | Energy | Uniform on both edge classes |
| `Lx,Ly` | Periods | Integers at least two | Cell counts | Instance choice |

Choose an energy unit `E0`; instance values are expressed in that unit. No
numerical values are defaults. For either edge class `a`,
`a(x+Lx,y)~a(x,y)` and `a(x,y+Ly)~a(x,y)`. Reduce every integer anchor
modulo the periods. Each generator `I,X,Y,Z` and its adjoint is unchanged
under either cycle. The two boundary actions commute, including at corners.

## 6. Hamiltonian terms and Hermiticity

Write `A(x,y)` for the ordered X product on the star and `B(x,y)` for the
ordered Z product on the plaquette. The complete Hamiltonian is

```math
H=-J_e\sum_{x,y}A(x,y)-J_m\sum_{x,y}B(x,y)
  -h_x\sum_{e\in E}X_e-h_z\sum_{e\in E}Z_e.
```

| Term ID | Coefficient | Exact domain | Ordered operator product | Counting/adjoint rule |
|---|---|---|---|---|
| `star` | `-Je` | Every representative cell once | Four X factors in the star order from Section 3 | One occurrence per anchor; no reverse or extra adjoint |
| `plaquette` | `-Jm` | Every representative cell once | Four Z factors in the plaquette order from Section 3 | One occurrence per anchor; no reverse or extra adjoint |
| `field_x` | `-hx` | Every member of E once | X on that edge | One occurrence per edge; no extra adjoint |
| `field_z` | `-hz` | Every member of E once | Z on that edge | One occurrence per edge; no extra adjoint |

Each product consists of commuting Hermitian operators on distinct factors,
with a real coefficient. Hence every summand is Hermitian. Boundary reduction
only relabels its factors and supplies no phase. Coefficients that become zero
remain accounted for in the family-to-instance expansion.

## 7. Nominated symmetries

The candidate universe is exactly the rows below. These are local analytic
derivations for this definition, not qualification of a numerical checker.

| Candidate and action | Availability | Status/condition | Derivation |
|---|---|---|---|
| `Tx,Ty`: permute h/v anchors by `(1,0)` or `(0,1)`, leaving each local basis unchanged | All admitted instances | `PRESERVED` | They permute each complete uniform anchor/edge sum |
| `C4`: `h(x,y)->v(-y,x)`, `v(x,y)->h(-y-1,x)`, unchanged local basis | Only `Lx=Ly` | `CONDITIONAL` on square periods | On square periods it permutes the star, plaquette, and field sums |
| Each `A(x,y)` acting by its defined Pauli product | All admitted instances | `CONDITIONAL` on `hz=0` | It commutes with X terms and overlaps each plaquette in zero or two edges; Z fields on its four edges break commutation |
| Each `B(x,y)` acting by its defined Pauli product | All admitted instances | `CONDITIONAL` on `hx=0` | The analogous argument exchanges X and Z |

For the proposed parameter family, the condition is not a checked instance
reduction. A consumer must reevaluate it at the selected values before using
any sector labels. Unnamed loops or accidental symmetries are not classified.

## 8. Missing definitions

- Hamiltonian-defining missing items: `None`.
- Unresolved optional symmetry knowledge: symmetries outside the named
  candidate universe are unexamined. No maximality or full-spectrum coverage
  follows from the nominated rows.
