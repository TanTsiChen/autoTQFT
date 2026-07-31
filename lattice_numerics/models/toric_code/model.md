# Square-Lattice Toric Code

## Model identifier

The stable model identifier is `toric_code`. This document defines the physical
model independently of any solver, tensor-network ordering, command-line
interface, output format, or compute resource.

## Lattice and local degrees of freedom

The lattice is an \(L_x\times L_y\) square cellulation of a torus. Vertices are
labelled by

\[
(x,y)\in \mathbb{Z}_{L_x}\times\mathbb{Z}_{L_y}.
\]

The oriented horizontal edge \(h_{x,y}\) runs from \((x,y)\) to
\((x+1,y)\), and the oriented vertical edge \(v_{x,y}\) runs from \((x,y)\)
to \((x,y+1)\). Coordinate arithmetic is periodic in both directions.

One qubit is associated with every unoriented edge. Its local Hilbert space is
\(\mathbb{C}^2\), with Pauli operators \(X\) and \(Z\). The lattice contains
\(L_xL_y\) vertices, \(L_xL_y\) plaquettes, and \(2L_xL_y\) qubits.

## Hamiltonian

For the vertex at \((x,y)\), define the star operator

\[
A_{x,y}
=X_{h_{x,y}}X_{h_{x-1,y}}X_{v_{x,y}}X_{v_{x,y-1}}.
\]

For the plaquette whose lower-left vertex is \((x,y)\), define

\[
B_{x,y}
=Z_{h_{x,y}}Z_{v_{x+1,y}}Z_{h_{x,y+1}}Z_{v_{x,y}}.
\]

The Hamiltonian is

\[
H=-J_e\sum_{x=0}^{L_x-1}\sum_{y=0}^{L_y-1} A_{x,y}
  -J_m\sum_{x=0}^{L_x-1}\sum_{y=0}^{L_y-1} B_{x,y}.
\]

The signs above are part of the model convention. The couplings satisfy
\(J_e>0\) and \(J_m>0\).

## Boundary conditions

Both lattice directions are periodic:

\[
(x+L_x,y)\equiv(x,y),\qquad(x,y+L_y)\equiv(x,y).
\]

The standard cellulation represented here requires \(L_x\geq2\) and
\(L_y\geq2\), so the four incident edges of each star and plaquette are
represented as distinct degrees of freedom.

## Physical parameters

| Name | Type | Constraint | Meaning |
|---|---|---|---|
| `Lx` | Integer | `Lx >= 2` | Number of unit cells in the horizontal periodic direction |
| `Ly` | Integer | `Ly >= 2` | Number of unit cells in the vertical periodic direction |
| `J_e` | Real | `J_e > 0` | Magnitude of every star term |
| `J_m` | Real | `J_m > 0` | Magnitude of every plaquette term |

This model definition does not assign defaults to physical parameters.

## Indexing convention

Coordinates use zero-based mathematical labels. The canonical degree-of-freedom
labels are `h[x,y]` and `v[x,y]`, with `x` and `y` reduced modulo `Lx` and
`Ly`. An implementation may map these labels to one-based array or tensor
indices, but it must retain an explicit, bijective mapping back to the canonical
labels.

No one-dimensional site ordering is part of the physical model. A method that
requires an ordering, such as an MPS calculation, must obtain it from a
model-owned method binding and record the resulting mapping.

## Compatible numerical methods

- Exact diagonalization may represent the star and plaquette terms as Pauli
  strings over the edge-qubit basis.
- DMRG may represent the same terms as an MPO after selecting and recording a
  deterministic one-dimensional ordering of all edge qubits.

Method-specific convergence controls, state counts, tensor dimensions,
serialization formats, and execution resources are intentionally outside this
model specification.
