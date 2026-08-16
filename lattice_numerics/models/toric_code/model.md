# Square-Lattice Toric Code

## Model metadata

- Model ID: `toric_code`
- Statistics: qubit/spin degrees of freedom
- Spatial dimension: two
- Boundary topology: torus

This document defines the physical model independently of numerical method,
representation, implementation, output format, and compute resource.

## Lattice and boundary conditions

The lattice is an \(L_x\times L_y\) square cellulation of a torus. Vertices
are labelled by

\[
(x,y)\in\mathbb Z_{L_x}\times\mathbb Z_{L_y}.
\]

The oriented horizontal edge \(h_{x,y}\) runs from \((x,y)\) to
\((x+1,y)\), and the oriented vertical edge \(v_{x,y}\) runs from
\((x,y)\) to \((x,y+1)\). Both directions are periodic:

\[
(x+L_x,y)\equiv(x,y),\qquad
(x,y+L_y)\equiv(x,y).
\]

The represented cellulation requires \(L_x\ge2\) and \(L_y\ge2\), so the
four incident edges of every star and plaquette are distinct degrees of
freedom.

## Local Hilbert space

One qubit is associated with every unoriented edge. Its local Hilbert space is
\(\mathbb C^2\), with Pauli operators \(X\) and \(Z\). The cellulation has
\(L_xL_y\) vertices, \(L_xL_y\) plaquettes, and \(2L_xL_y\) qubits.

## Canonical labels and indexing

Coordinates are zero-based mathematical labels. Canonical degree-of-freedom
labels are `h[x,y]` and `v[x,y]`, with coordinates reduced modulo `Lx` and
`Ly`. A representation must preserve an explicit bijection between its local
indices and these labels.

No one-dimensional ordering and no implementation index base is part of the
physical model.

## Hamiltonian

For the vertex at \((x,y)\), define the star operator

\[
A_{x,y}=X_{h_{x,y}}X_{h_{x-1,y}}X_{v_{x,y}}X_{v_{x,y-1}}.
\]

For the plaquette whose lower-left vertex is \((x,y)\), define

\[
B_{x,y}=Z_{h_{x,y}}Z_{v_{x+1,y}}Z_{h_{x,y+1}}Z_{v_{x,y}}.
\]

The Hamiltonian is

\[
H=-J_e\sum_{x=0}^{L_x-1}\sum_{y=0}^{L_y-1}A_{x,y}
  -J_m\sum_{x=0}^{L_x-1}\sum_{y=0}^{L_y-1}B_{x,y}.
\]

The displayed signs are part of the model convention.

## Physical parameters and constraints

| Name | Type | Constraint | Meaning |
| --- | --- | --- | --- |
| `Lx` | Integer | `Lx >= 2` | Unit cells in the horizontal periodic direction |
| `Ly` | Integer | `Ly >= 2` | Unit cells in the vertical periodic direction |
| `J_e` | Real | `J_e > 0` | Magnitude of every star term |
| `J_m` | Real | `J_m > 0` | Magnitude of every plaquette term |

The model definition assigns no default parameter values.

## Symmetries and conserved quantities

| Symmetry or integral | Boundary condition | Parameter condition | Generator or action | Model status |
| --- | --- | --- | --- | --- |
| Translation `Tx` | Periodic horizontal direction | Uniform `J_e` and `J_m` | `h[x,y] -> h[x+1,y]`, `v[x,y] -> v[x+1,y]` | Candidate runtime symmetry; verify the resolved term map |
| Translation `Ty` | Periodic vertical direction | Uniform `J_e` and `J_m` | `h[x,y] -> h[x,y+1]`, `v[x,y] -> v[x,y+1]` | Candidate runtime symmetry; verify the resolved term map |
| Star integrals | Supported torus | Hamiltonian as written | Every `A[x,y]` | Exact commuting integral |
| Plaquette integrals | Supported torus | Hamiltonian as written | Every `B[x,y]` | Exact commuting integral |
| Noncontractible loop diagnostics | Torus | Hamiltonian as written | Products of `X` or `Z` along canonical noncontractible cycles | Exact commuting diagnostics with crossing-pair algebra |

The loop operators distinguish possible sectors, but a numerical workflow must
not use an expected sector count or loop label to preselect a ground space.

## Geometry-dependent identities

Every star and plaquette squares to the identity. All stars and plaquettes
commute because each star-plaquette pair shares zero or two edges. On the
torus,

\[
\prod_{x,y}A_{x,y}=I,
\qquad
\prod_{x,y}B_{x,y}=I.
\]

Canonical direct-cycle and dual-cycle loop operators commute with the
Hamiltonian. An intersecting direct/dual pair anticommutes; nonintersecting
pairs commute. A workflow records the actual loop paths and verifies these
relations before using them as diagnostics.

## Optional candidate topological orders

Interpretive candidates are listed in
`lattice_numerics/models/toric_code/topology_candidates.md`. They are not
Hamiltonian, state-selection, workflow-routing, or optimizer inputs.

## Optional benchmark entry points

Benchmark profiles and sealed oracles are indexed by
`lattice_numerics/models/toric_code/benchmarks/INDEX.md`. They may be opened
only after the corresponding raw artifact is sealed and hashed.

## Model-level validation invariants

A normalized instance must establish:

- `Lx >= 2`, `Ly >= 2`, and exactly `2 * Lx * Ly` unique edge labels;
- exactly `Lx * Ly` stars and `Lx * Ly` plaquettes with four distinct
  in-range supports each;
- Hermiticity and the displayed coefficient signs;
- pairwise star/plaquette commutation and the two global product identities;
- invertible canonical label encoding; and
- resolved translation and loop actions as label permutations before they are
  used by a downstream workflow.
