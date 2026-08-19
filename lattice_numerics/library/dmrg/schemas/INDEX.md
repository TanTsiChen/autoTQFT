# DMRG Schema Index

New workflows use the method-neutral artifact schemas registered in
`lattice_numerics/library/common/artifacts/artifact-types.toml`, including the
run manifest, model snapshot, mapping, spectrum, ground space, purity evaluator,
MES basis, modular matrices, validation report, and benchmark report.

The current run-configuration contract is
`lattice_numerics/library/dmrg/schemas/dmrg-run-config-v2.schema.json`; it
composes the shared `run-config-base-v2` with DMRG adapters, sweep/search
controls, workflow plan, resource probe, and typed outputs.

The files in this directory are frozen legacy `v1` contracts retained for
historical sidecars. They are not the composition interface for new runs:

- `lattice_numerics/library/dmrg/schemas/dmrg-run-config-v1.schema.json`
- `lattice_numerics/library/dmrg/schemas/dmrg-result-v1.schema.json`
- `lattice_numerics/library/dmrg/schemas/dmrg-modular-s-result-v1.schema.json`
- `lattice_numerics/library/dmrg/schemas/dmrg-modular-s-quality-v1.schema.json`

HDF5 payloads and JSON metadata share an artifact ID and must agree on shape,
ordered energies, state labels, and checksums. New sidecars record the selected
implementation, environment, model hash, parent artifact IDs, numerical
controls, status, and limitations through `artifact-base-v1`.
