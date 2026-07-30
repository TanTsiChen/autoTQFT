# DMRG Schema Index

## Run configuration

The required semantic fields are defined in
`lattice_numerics/library/dmrg/configs/INDEX.md`.
After parsing TOML, validate the resulting object against
`lattice_numerics/library/dmrg/schemas/dmrg-run-config-v1.schema.json`.

## Canonical result

The current result contract is `dmrg-result-v1`:

`lattice_numerics/library/dmrg/schemas/dmrg-result-v1.schema.json`

| Artifact | Required content |
| --- | --- |
| HDF5 | `state_count`, sorted `physical_energies`, and one MPS per `states/state_NNNN` |
| JSON sidecar | Inputs, solver settings, environment declaration, discovery/sorted maps, objective and physical energies, per-candidate convergence evidence, diagnostics, timing, validation, and `mps_lattice_specification` |
| Workflow event log | Ordered generation, smoke, production, terminal-state, and output-validation events |

The JSON sidecar must not copy MPS, MPO, sweep tensors, wavefunction
amplitudes, or machine-capacity data. It records only the selected resource
profile identifier and backend; capability details and installed-package
snapshots remain in the ignored local resource profile. Execution timings are
allowed. User names, host names, credentials, personal directory names, and
absolute paths are forbidden.

## Extension schemas

Explicitly requested post-processing may extend the base result. The Modular-S
extension contracts and schemas are:

- `lattice_numerics/library/dmrg/workflows/modular_s.md`
- `lattice_numerics/library/dmrg/workflows/modular_s_validation.md`
- `lattice_numerics/library/dmrg/schemas/dmrg-modular-s-result-v1.schema.json`
- `lattice_numerics/library/dmrg/schemas/dmrg-modular-s-quality-v1.schema.json`

The extension schema validates the complete sidecar against the base
`dmrg-result-v1` contract and additionally requires a fully specified
`modular_s_analysis` object. The separate quality schema validates
`outputs/modular_s_quality.json`, which records deterministic multistart
evidence, generic matrix invariants, and any explicitly requested model
benchmark comparison without changing the canonical HDF5/JSON pair.
