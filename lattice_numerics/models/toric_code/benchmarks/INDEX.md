# Toric-Code Benchmark Index

Read `lattice_numerics/models/toric_code/model.md` first. Profiles are solver
inputs; oracles are sealed-result expectations. They are deliberately separate.

## Profiles

| Profile ID | Purpose | File |
| --- | --- | --- |
| `square_2x2_je1_jm1_smoke` | Small smoke input | `lattice_numerics/models/toric_code/benchmarks/profiles/square_2x2_smoke.toml` |
| `square_4x4_je1_jm1_production` | Reviewed production input | `lattice_numerics/models/toric_code/benchmarks/profiles/square_4x4_production.toml` |

## Sealed oracles

| Oracle ID | Objective | File |
| --- | --- | --- |
| `toric_code_modular_s_v1` | Modular-S gauge class and matrix invariants | `lattice_numerics/models/toric_code/benchmarks/oracles/modular_s_v1.toml` |
| `toric_code_spectrum_v1` | Finite-size energies and detected ground-group checks | `lattice_numerics/models/toric_code/benchmarks/oracles/spectrum_v1.toml` |

An oracle is opened only after the raw artifact is validated, sealed, read
back, and hashed. The generic comparator in
`lattice_numerics/library/common/benchmarks/comparator.md` preserves raw data
and writes a separate benchmark report. Expected energies and dimensions never
control candidate search or ground-group selection.
