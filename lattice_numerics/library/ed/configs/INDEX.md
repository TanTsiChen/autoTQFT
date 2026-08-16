# ED Configuration Contract

The authoritative run configuration is
`lattice_numerics/work/<model>/<method>/<run_id>/run.toml`. It instantiates a
selected composite manifest without changing its scientific semantics.

Required information includes:

- run ID, stage, repository-relative run directory, and workflow ID/version;
- a `model-snapshot-v1` reference and hash whose origin is `builtin`,
  `repository`, or `external`;
- selected local-DOF, operator, geometry, and symmetry adapters;
- boundary conditions, charge sector, requested energy coverage, Krylov-space
  size, residual tolerance, restart/iteration bounds, precision, and seed;
- explicit CPU or optional CUDA backend, static profile ID, and dynamic probe;
- typed output artifact IDs, payload format, and repository-relative paths.

The portable baseline is CPU, matrix-free, and HDF5/JSON. CUDA and genuine
MAT-v7.3 are optional capabilities, never assumptions. Every numerical bound is
run-local and reconsidered when dimension, precision, convergence, or requested
coverage changes. Configuration fields never contain credentials, identity, or
absolute paths.

After parsing TOML, validate new configurations against
`lattice_numerics/library/ed/schemas/ed-run-config-v2.schema.json`. Legacy `v1`
configurations remain historical and are not silently upgraded in place.
