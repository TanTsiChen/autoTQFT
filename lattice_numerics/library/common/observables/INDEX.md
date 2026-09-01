# Observable Workflow Index

| Workflow ID | Observable | Methods | Applicability | Status | Manifest |
| --- | --- | --- | --- | --- | --- |
| `single_particle_band_geometry` | Canonical one-body band identity, flatness, and Chern sign | Common, ED, DMRG | Periodic model with an explicit canonical one-body bond map | `specification_only` | `lattice_numerics/library/common/observables/single_particle_band_geometry/manifest.toml` |
| `torus_ground_space_degeneracy` | Numerical ground-group dimension, spread, and separation | ED, DMRG | Torus with covered low-energy states | `specification_only` | `lattice_numerics/library/common/observables/torus_ground_space_degeneracy/manifest.toml` |
| `finite_size_scaling` | Shape-aware ground-band width, edge-gap, and ratio extrapolation | ED | Comparable multi-size torus campaign with excluded-state evidence | `specification_only` | `lattice_numerics/library/common/observables/finite_size_scaling/manifest.toml` |
| `ground_space_stability_series` | Cross-size ground dimension, uncertainty, and sector correspondence | ED | Valid campaign spectra, ground groups, symmetry fingerprints, and scaling | `specification_only` | `lattice_numerics/library/common/observables/ground_space_stability_series/manifest.toml` |
| `local_indistinguishability` | Projected local-operator distinction within a ground space | ED, DMRG | Validated common-basis states and local operator supports | `specification_only` | `lattice_numerics/library/common/observables/local_indistinguishability/manifest.toml` |
| `modular_route_selection` | Homology-driven choice among mapping-class and MES routes | ED, DMRG | Stable torus ground space with validated geometry evidence | `specification_only` | `lattice_numerics/library/common/observables/modular_route_selection/manifest.toml` |
| `mapping_class_projection` | Raw ground-space mapping-class projection without MES interpretation | ED, DMRG | Validated torus mapping-class realization | `specification_only` | `lattice_numerics/library/common/observables/mapping_class_projection/manifest.toml` |
| `topological_order_diagnosis` | Evidence-graded diagnosis of gapped intrinsic torus topological order | ED | Ground-space series, route artifact, and validation evidence | `specification_only` | `lattice_numerics/library/common/observables/topological_order_diagnosis/manifest.toml` |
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
