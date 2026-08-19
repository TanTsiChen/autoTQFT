# Square-Torus Edge Serpentine MPS Ordering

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
