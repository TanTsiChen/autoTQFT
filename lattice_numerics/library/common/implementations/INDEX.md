# Common Implementation Registry

The machine-readable authority is
`lattice_numerics/library/common/implementations/registry.toml`. A common
workflow contract is not callable merely because its manifest exists.

| Capability ID | Entry point | Status | Smoke gate |
| --- | --- | --- | --- |
| `torus_ground_space_degeneracy` | None | `specification_only` | Ground grouping agrees with independent covered-spectrum controls |
| `spatial_renyi2` | None | `specification_only` | Purity and entropy agree with direct small-system contraction |
| `mes_search` | None | `specification_only` | Complete stable minima are recovered from independent starts |
| `modular_s_two_basis` | None | `specification_only` | Raw overlap and reported gauge alignment replay |
| `modular_s_three_basis` | None | `specification_only` | Three-basis consistency and orientation checks pass |
| `modular_quality` | None | `specification_only` | Matrix and fusion diagnostics pass independent controls |
| `modular_t_mapping_class` | None | `specification_only` | Mapping-class parent and ambiguity retention replay |
| `tee_from_scaling` | None | `specification_only` | Scaling or region-combination estimator passes synthetic controls |
| `tee_from_modular_s` | None | `specification_only` | Vacuum-dependent inference preserves label ambiguity |
| `single_particle_band_geometry` | None | `specification_only` | Real-space/Bloch, Hermiticity, gap, and Chern controls pass |

Promotion requires a nonempty entry point, source identity, focused tests, and
the listed smoke gate. No capability is currently promoted.
