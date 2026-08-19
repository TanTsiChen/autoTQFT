# Honeycomb Hard-Core-Boson Benchmark Index

Read the pure model definition first. The published target is W. Zhu, D. N.
Sheng, and F. D. M. Haldane, *Minimal Entangled States and Modular Matrix for
Fractional Quantum Hall Effect in Topological Flat Bands*, Phys. Rev. B 88,
035122 (2013), <https://arxiv.org/abs/1305.2255>.

## Profile

| Profile ID | Purpose | File |
| --- | --- | --- |
| `honeycomb_4x4_nu_half_reference` | Shared finite-size model and calculation inputs | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/profiles/honeycomb_4x4_nu_half.toml` |

## Sealed oracles

| Oracle ID | Objective | File |
| --- | --- | --- |
| `honeycomb_hardcore_boson_single_particle_v1` | Band geometry and Chern sign | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/single_particle_v1.toml` |
| `honeycomb_hardcore_boson_spectrum_v1` | Fixed-particle basis, sectors, and low energies | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/spectrum_v1.toml` |
| `honeycomb_hardcore_boson_mes_v1` | Two-cut spatial Rényi-2 MES | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/mes_v1.toml` |
| `honeycomb_hardcore_boson_modular_s_v1` | Rank-two Modular-S gauge class and fusion | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/modular_s_v1.toml` |
| `honeycomb_hardcore_boson_modular_t_candidates_v1` | Rotation checks and retained theta/U ambiguity | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/modular_t_candidates_v1.toml` |

The oracles contain published targets and separately validated finite-size
cross-implementation references. They are never implementation sources. Open
one only after raw results are validated, transactionally sealed, read back,
and hashed. The common comparator records all equivalences and branch choices
without changing raw values or selecting a vacuum or chirality. A mismatch is
`OUTPUT_INVALID` for the comparison objective, not permission to alter the
Hamiltonian, state selection, optimizer, or topology pipeline.
