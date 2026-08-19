# ED Schema Index

New workflows use the method-neutral artifact schemas registered in
`lattice_numerics/library/common/artifacts/artifact-types.toml`. The
`run-manifest-v1` and `model-snapshot-v1` contracts accept built-in, repository,
and external model sources after snapshotting and hashing.

The current run-configuration contract is
`lattice_numerics/library/ed/schemas/ed-run-config-v2.schema.json`; it composes
the shared `run-config-base-v2` with ED adapters, eigensolver controls, backend,
workflow plan, resource probe, and typed outputs.

`lattice_numerics/library/ed/schemas/ed-run-config-v1.schema.json` and
`lattice_numerics/library/ed/schemas/ed-result-v1.schema.json` are frozen
legacy contracts retained for historical sidecars; they are not the
composition interface for new workflows. HDF5 or genuine MAT-v7.3 numerical
payloads and JSON metadata share an artifact ID and must agree on requested
coverage, ordered energies, sector identifiers, sector-local indices, and
checksums.

New metadata records the selected implementation and environment, model hash,
parent artifact IDs, numerical controls, status, and limitations through
`artifact-base-v1`. Identity, credentials, absolute paths, full Krylov bases,
and full Hamiltonian matrices are forbidden.

Multi-size ED diagnosis uses the method-neutral `ed-size-campaign-v1`,
`symmetry-fingerprint-v1`, `ground-space-series-v1`,
`finite-size-scaling-v1`, `local-indistinguishability-v1`,
`boundary-twist-flow-v1`, `modular-route-v1`, and
`topological-order-diagnosis-v1` schemas. Dynamic branch structure belongs to
`workflow-manifest-v2`, not to the ED run-config schema.
