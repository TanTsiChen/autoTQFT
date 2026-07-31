# Toric-Code DMRG Binding

## Authority

This file binds the solver-independent model at
`lattice_numerics/models/toric_code/model.md` to the DMRG contract at
`lattice_numerics/library/dmrg/WORKFLOW.md`. It defines a reviewed
one-dimensional MPS ordering and no physical Hamiltonian data. It is stored
with the model because every model-specific rule is owned by the model
directory; the generic DMRG configuration library does not own model
bindings.

## Canonical MPS ordering

Use the model's zero-based cell coordinates. Visit rows by increasing `y`.
For an even `y`, visit cells by increasing `x`; for an odd `y`, visit cells by
decreasing `x`. At each visited cell, place `h[x,y]` immediately before
`v[x,y]`.

The resulting ordered list contains each of the model's `2 * Lx * Ly` edge
qubits exactly once. Map its first element to Julia MPS position `1` and
continue consecutively.

Generated code must construct both directions of the bijection:

- MPS position to canonical edge label; and
- canonical edge label to MPS position.

Before Hamiltonian construction, validate uniqueness, complete coverage,
coordinate bounds, and the expected site count. Store the validated mapping in
the result's `mps_lattice_specification`.

## Run-specific controls

This binding does not supply `Dmax`, `E_cut`, sweep settings, SVD cutoff,
orthogonality weight, numerical energy-clustering tolerance, random-seed
policy, output paths, or compute resources. Resolve those values through the
run configuration and the authority order in
`lattice_numerics/agents_numerics.md`.

An explicitly requested alternative ordering is allowed when it remains a
bijection and is recorded in the run configuration and output mapping. It does
not change the model specification.
