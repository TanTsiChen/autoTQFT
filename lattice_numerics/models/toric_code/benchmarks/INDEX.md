# Toric-Code Benchmark Index

Read `lattice_numerics/models/toric_code/model.md` before using any benchmark in
this directory.

| Benchmark ID | Observable | Oracle | Use |
| --- | --- | --- | --- |
| `toric_code_modular_s_v1` | Modular-S matrix and associated low-energy checks | `lattice_numerics/models/toric_code/benchmarks/modular_s.toml` | Post-computation validation only |

## Isolation rule

Benchmark files are blind post-computation oracles. Generated Hamiltonian,
DMRG, MES, and Modular-S code must not read them. A benchmark may be loaded only
after the canonical raw result has been written transactionally, read back,
and content-hashed. Record that hash before opening the oracle.

The comparator must preserve the raw matrix and report the best allowed row
permutation, column permutation, and phase gauges. It must not rescale,
symmetrize, project to the nearest unitary matrix, replace entries, force a
ground-state count, or rerun the optimizer toward the expected answer.

A failed benchmark is `OUTPUT_INVALID` for the benchmark objective, not proof
that the physical model lacks the expected phase. Preserve the numerical
artifacts and optimizer evidence for diagnosis.
