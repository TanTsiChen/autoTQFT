# Honeycomb Spinless-Fermion Benchmark Index

The source is W. Zhu, D. N. Sheng, and F. D. M. Haldane,
*Minimal Entangled States and Modular Matrix for Fractional Quantum Hall
Effect in Topological Flat Bands*, arXiv:1305.2255v1. The profile binds Eq. (1)
and the `2x4x6` fermion discussion; the MES and Modular-S targets follow
Eqs. (3)-(5).

## Profile

| Profile ID | Purpose | File |
| --- | --- | --- |
| `honeycomb_4x6_nu_third_reference` | Paper-scale model inputs and feasibility identity | `lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/profiles/honeycomb_4x6_nu_third.toml` |

## Sealed oracles

| Oracle ID | Objective | File |
| --- | --- | --- |
| `honeycomb_spinless_fermion_spectrum_v1` | Reported ground-group size and momentum sectors without invented energies | `lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/oracles/spectrum_v1.toml` |
| `honeycomb_spinless_fermion_mes_v1` | Two-cut MES entropy, overlap, rank, and diagnostic coordinates | `lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/oracles/mes_v1.toml` |
| `honeycomb_spinless_fermion_modular_s_v1` | Published finite-size Modular-S gauge class | `lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/oracles/modular_s_v1.toml` |

The mandatory load order is:

```text
compute raw artifacts
  -> validate
  -> transactionally seal
  -> read back
  -> hash
  -> open an explicitly selected oracle
  -> compare
  -> write a separate benchmark-report-v1
```

No oracle may determine an eigensolver target, sector coverage, ground-space
grouping, MES initialization, vacuum label, arrow convention, or raw-matrix
repair. The candidate `Z3` theory class remains in `topology_candidates.md`.
No Modular-T oracle exists for this rectangular geometry.
