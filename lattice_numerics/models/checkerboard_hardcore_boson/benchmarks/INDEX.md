# Checkerboard Hard-Core-Boson Benchmark Index

The Modular-S source is the supplement to W. Zhu, D. N. Sheng, and
F. D. M. Haldane, arXiv:1305.2255v1, Eqs. (6)-(9) and Fig. 4. The one-body
sign convention is cross-referenced to arXiv:1012.5864v2 Eq. (2) and the
hard-core-boson Hamiltonian to arXiv:1103.1686v1 Eq. (2).

## Profile

| Profile ID | Purpose | File |
| --- | --- | --- |
| `checkerboard_4x5_nu_quarter_reference` | Paper-scale model inputs, sign mapping, and feasibility identity | `lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/profiles/checkerboard_4x5_nu_quarter.toml` |

## Sealed oracles

| Oracle ID | Objective | File |
| --- | --- | --- |
| `checkerboard_hardcore_boson_spectrum_v1` | Reported four-state group and momentum sectors without invented energies | `lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/oracles/spectrum_v1.toml` |
| `checkerboard_hardcore_boson_mes_v1` | Two-cut MES entropy, rank, overlap, and normalized diagnostic coordinates | `lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/oracles/mes_v1.toml` |
| `checkerboard_hardcore_boson_modular_s_v1` | Published finite-size Modular-S, including its reported correction | `lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/oracles/modular_s_v1.toml` |

No exact single-particle numerical oracle is added: the papers report an
approximate flatness ratio and a `+/-1` band pair, while the canonical lower
band sign is instead verified mechanically from the explicit bond map. No
placeholder values are stored.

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

The candidate `Z4` theory class remains in `topology_candidates.md`. No oracle
may steer state count, sectors, MES seeds, labels, arrows, or raw-S repair, and
no Modular-T oracle exists.
