# Honeycomb Hard-Core-Boson Benchmark Index

Read
`lattice_numerics/models/honeycomb_hardcore_boson/model.md` and the selected
method binding before using a benchmark in this directory.

The published physics target is W. Zhu, D. N. Sheng, and F. D. M. Haldane,
*Minimal Entangled States and Modular Matrix for Fractional Quantum Hall
Effect in Topological Flat Bands*, Phys. Rev. B 88, 035122 (2013),
<https://arxiv.org/abs/1305.2255>.

| Benchmark ID | Observable | Oracle | Use |
|---|---|---|---|
| `honeycomb_hardcore_boson_single_particle_v1` | Lower-band bandwidth, direct gap, flatness, and Chern sign | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/single_particle.toml` | Post-computation model-identity gate |
| `honeycomb_hardcore_boson_low_energy_mes_v1` | Many-body doublet, fixed-particle dimension, and two-cut spatial Renyi-2 MES | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/low_energy_mes.toml` | Post-computation finite-size and paper comparison |
| `honeycomb_hardcore_boson_modular_s_v1` | Rank-two Modular-S gauge class, fusion, and the explicit theta/U ambiguity boundary | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/modular_s.toml` | Post-computation topology validation only |

## Reference classes

The TOML files distinguish two kinds of reference:

- published targets, which test the intended physics result; and
- finite-size cross-implementation references distilled from a separately
  validated full-real-space calculation.

The external implementation is not a promoted ED library component. Its
generated programs, environment snapshot, machine measurements, and result
tree are intentionally not copied into this model directory.

## Isolation rule

Every benchmark is a blind post-computation oracle. Hamiltonian construction,
sector discovery, ground-space selection, MES optimization, rotation
alignment, and modular extraction must not read these files. The benchmark
may be loaded only after the canonical raw result has been written
transactionally, read back, and content-hashed. Record that hash before
opening the oracle.

Comparators must preserve raw values and report every allowed permutation,
phase gauge, conjugation, or branch choice. They must not rescale, symmetrize,
unitarize, relabel, select a vacuum, select chirality, or rerun an optimizer
toward an expected value.

A benchmark mismatch is `OUTPUT_INVALID` for that comparison objective. It is
not proof that the physical phase is absent, and it does not authorize
changing the Hamiltonian or topology pipeline after seeing the oracle.

## Interpretation boundary

The `4x4` reference identifies a stable Modular-S gauge class and the rank-two
`Z2` fusion ring. It does not uniquely identify the vacuum/chirality branch,
the relative topological spin, or the common phase of Modular-U. A validator
that collapses the two surviving conjugate candidates to one has failed this
benchmark even if the selected candidate is close to a theoretical semion or
anti-semion value.
