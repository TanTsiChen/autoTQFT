# ED Implementation Registry

The machine-readable registry is
`lattice_numerics/library/ed/implementations/registry.toml`.

Status values are `production`, `experimental`, `specification_only`, and
`educational`. This registry is the only authority for automatic invocation.

| Capability ID | Entry point | Status | Smoke gate |
| --- | --- | --- | --- |
| `finite_hilbert_matrix_free` | None | `specification_only` | Matrix-free action equals an independent small dense reference |
| `fixed_particle_occupation` | None | `specification_only` | Basis dimension, charge, row maps, and operator action pass |
| `fixed_particle_basis` | None | `specification_only` | Statistics-specific fixed-particle basis and mappings pass |
| `fixed_particle_spinless_fermion` | None | `specification_only` | Fermionic signs match an independent dense reference |
| `runtime_translation_validation` | None | `specification_only` | Resolved Hamiltonian commutes with admitted translations |
| `translation_sector_basis` | None | `specification_only` | Sector orthonormality and dimension sum pass |
| `statistics_aware_translation_sector_basis` | None | `specification_only` | Bosonic and fermionic lifted translations pass group and sector controls |
| `sectorwise_lanczos` | None | `specification_only` | Residuals and complete small-system global ordering pass |
| `state_reconstruction` | None | `specification_only` | Reconstructed common-basis states retain exact mapping hashes |
| `fixed_particle_renyi2` | None | `specification_only` | Block purity equals direct small-system purity |
| `statistics_aware_fixed_particle_renyi2` | None | `specification_only` | Statistics-aware blocks equal independent direct partial traces |
| `two_oriented_noncontractible_cuts` | None | `specification_only` | Concrete cut routing emits complete oriented partitions |
| `ed_feasibility_estimation` | `lattice_numerics/harness/src/campaign/Feasibility.jl` | `experimental` | Exact dimensions and conservative vector, Krylov, and state-storage estimates replay |
| `multi_size_spectrum_campaign` | None | `specification_only` | Smoke-first campaign preserves parameter, implementation-family, and per-size provenance |
| `symmetry_fingerprint` | None | `specification_only` | Measured generator eigenvalues, raw labels, and physical momenta match dense controls |
| `local_operator_ground_space_projection` | None | `specification_only` | Matrix-free projected local operators match independent dense projections |
| `u1_boundary_twist_flow` | None | `specification_only` | Subspace-overlap tracking, gap, leakage, permutation, and return-period controls pass |

Only the source-blind feasibility estimator is callable, and it cannot produce
an eigenspectrum or scientific result. No compatible ED solver entry exists. A
tracked ED environment does not change these statuses. Run-local generated
code is unpromoted and cannot make the library production-ready.
