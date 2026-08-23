# Square-Torus Edge Serpentine MPS Ordering

## Contract references and ownership

- Canonical lattice and edge supports:
  `lattice_contract/lattices/square/lattice.md`
- Candidate geometric actions:
  `lattice_contract/lattices/square/symmetries.md`

The contract owns the primitive geometry and canonical edge objects. This
adapter uses

```text
h[x,y] <-> HORIZONTAL_EDGE(x,y)
v[x,y] <-> VERTICAL_EDGE(x,y)
```

and owns only the bijection from those labels to MPS positions. In particular,
it never merges contract edge objects that share an unordered endpoint set on
a small torus.

## Adapter ID and applicability

`square_torus_edges_serpentine_v1` applies to a periodic square layout whose
local degrees of freedom are canonical horizontal and vertical edge labels
`h[x,y]`, `v[x,y]`. It is not selected from `toric_code` alone.

## Ordering

Visit rows by increasing `y`. For even `y`, visit cells by increasing `x`; for
odd `y`, visit cells by decreasing `x`. At each visited cell place `h[x,y]`
immediately before `v[x,y]`. Map the first label to MPS position one and
continue consecutively.

The list must contain exactly `2 * Lx * Ly` labels once each. Emit MPS-position
to canonical-label and inverse mappings, and validate uniqueness, coverage,
coordinate bounds, expected count, and round trip before MPO construction.

No bond dimension, candidate count, sweep, optimizer, output, or resource
control belongs to this adapter.
