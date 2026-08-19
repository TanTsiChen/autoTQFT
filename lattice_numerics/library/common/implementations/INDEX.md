# Common Implementation Registry

The machine-readable authority is
`lattice_numerics/library/common/implementations/registry.toml`. A common
workflow contract is not callable merely because its manifest exists.

| Capability ID | Entry point | Status | Smoke gate |
| --- | --- | --- | --- |
| `torus_ground_space_degeneracy` | None | `specification_only` | Ground grouping agrees with independent covered-spectrum controls |
| `finite_size_scaling` | None | `specification_only` | Synthetic finite-gap, closing-gap, overfit, model-spread, and leave-one-out controls pass |
| `ground_space_stability_series` | None | `specification_only` | Candidate dimensions, conservative gaps, commensurability, and sector maps replay |
| `local_indistinguishability` | None | `specification_only` | Projected local operators agree with direct dense controls and retain worst offenders |
| `modular_route_selection` | None | `specification_only` | Every homology, cut, broken-symmetry, and leakage route control passes |
| `topological_order_diagnosis` | None | `specification_only` | Evidence ladders replay and spectral evidence alone never identifies topology |
| `spatial_renyi2` | None | `specification_only` | Purity and entropy agree with direct small-system contraction |
| `mes_search` | None | `specification_only` | Complete stable minima are recovered from independent starts |
| `modular_s_two_basis` | None | `specification_only` | Raw overlap and reported gauge alignment replay |
| `modular_s_three_basis` | None | `specification_only` | Three-basis consistency and orientation checks pass |
| `modular_quality` | None | `specification_only` | Matrix and fusion diagnostics pass independent controls |
| `modular_t_mapping_class` | None | `specification_only` | Mapping-class parent and ambiguity retention replay |
| `tee_from_scaling` | None | `specification_only` | Scaling or region-combination estimator passes synthetic controls |
| `tee_from_modular_s` | None | `specification_only` | Vacuum-dependent inference preserves label ambiguity |
| `single_particle_band_geometry` | None | `specification_only` | Real-space/Bloch, Hermiticity, gap, and Chern controls pass |
| `criterion_evaluator` | `lattice_numerics/tools/validate_diagnostic_report.jl` | `experimental` | Seven-status criterion semantics and comparison replay pass synthetic controls |
| `observable_diagnostic_assembler` | `lattice_numerics/tools/validate_diagnostic_report.jl` | `experimental` | Every registered suite criterion is emitted exactly once with exact counts |
| `claim_ledger_evaluator` | `lattice_numerics/tools/validate_diagnostic_report.jl` | `experimental` | Registered decision rules replay without benchmark authority or verdict collapse |
| `comprehensive_report_renderer` | `lattice_numerics/tools/validate_diagnostic_report.jl` | `experimental` | Repeated rendering is byte-identical and row-complete |
| `diagnostic_report_validator` | `lattice_numerics/tools/validate_diagnostic_report.jl` | `experimental` | Schema, source closure, benchmark firewall, objective language, and receipt checks pass |

Promotion requires a nonempty entry point, source identity, focused tests, and
the listed smoke gate. No capability is currently promoted.

The diagnostic helpers are callable but remain `experimental` until their
source identity and promotion review are frozen. Their status does not promote
ED, MES, Modular, or TEE calculation capabilities.
