# ED Schema Index

## Run configuration

The semantic fields are defined in
`lattice_numerics/library/ed/configs/INDEX.md`.
After parsing TOML, validate the resulting object against
`lattice_numerics/library/ed/schemas/ed-run-config-v1.schema.json`.

## Canonical result

The current result contract is `ed-result-v1`.

The machine-readable sidecar contract is
`lattice_numerics/library/ed/schemas/ed-result-v1.schema.json`.

The JSON sidecar contains inputs, resolved symmetry decisions, complete sector
inventory, sector-local energies and residuals, global ordering, solver
settings, coverage evidence, timing, and validation results. It records the
selected resource-profile identifier but does not copy machine capacity,
installed-package snapshots, or identity.

The paired numerical artifact is either:

- HDF5 under the portable default; or
- genuine MAT-file v7.3 when explicitly requested.

The two artifacts share a run stem and must agree on `E_cut`, ordered energies,
sector identifiers, and sector-local indices.

User names, host names, credentials, personal directory names, and absolute
paths are forbidden. Krylov bases, full basis-state lists, and full
Hamiltonian matrices are not canonical fields.
