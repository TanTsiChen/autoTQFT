# Observable Workflow Index

| Workflow ID | Observable | Methods | Applicability | Status | Manifest |
| --- | --- | --- | --- | --- | --- |
| `single_particle_band_geometry` | Canonical one-body band identity, flatness, and Chern sign | Common, ED, DMRG | Periodic model with an explicit canonical one-body bond map | `specification_only` | `lattice_numerics/library/common/observables/single_particle_band_geometry/manifest.toml` |
| `torus_ground_space_degeneracy` | Numerical ground-group dimension, spread, and separation | ED, DMRG | Torus with covered low-energy states | `specification_only` | `lattice_numerics/library/common/observables/torus_ground_space_degeneracy/manifest.toml` |
| `spatial_renyi2` | Spatial Renyi-2 entropy | ED, DMRG | Valid spatial bipartition and purity evaluator | `specification_only` | `lattice_numerics/library/common/observables/spatial_renyi2/manifest.toml` |
| `mes_search` | Complete minimum-entangled-state basis | ED, DMRG | Orthonormal ground space, cut, and purity evaluator | `specification_only` | `lattice_numerics/library/common/observables/mes_search/manifest.toml` |
| `modular_s_two_basis` | Modular-S from two oriented MES bases | ED, DMRG | Two validated homology frames | `specification_only` | `lattice_numerics/library/common/observables/modular_s_two_basis/manifest.toml` |
| `modular_s_three_basis` | Modular-S from three MES bases | ED, DMRG | Three validated cut roles | `specification_only` | `lattice_numerics/library/common/observables/modular_s_three_basis/manifest.toml` |
| `modular_t_mapping_class` | Modular-T candidates | ED, DMRG | Validated mapping-class realization | `specification_only` | `lattice_numerics/library/common/observables/modular_t_mapping_class/manifest.toml` |
| `tee_from_scaling` | Direct topological entanglement entropy | ED, DMRG | Multi-size scaling or reviewed region combination | `specification_only` | `lattice_numerics/library/common/observables/tee_from_scaling/manifest.toml` |
| `tee_from_modular_s` | TEE inferred from Modular-S | ED, DMRG | Reliably identified vacuum entry | `specification_only` | `lattice_numerics/library/common/observables/tee_from_modular_s/manifest.toml` |
| `modular_quality` | Matrix quality and fusion diagnostics | ED, DMRG | Raw Modular-S artifact | `specification_only` | `lattice_numerics/library/common/observables/modular_quality/manifest.toml` |

Each directory contains `workflow.md`. Observable contracts do not construct a
Hamiltonian or select a method implementation.
