# ED Stage Index

| Stage ID | Contract | Requires | Produces |
| --- | --- | --- | --- |
| `ed_basis_v1` | `lattice_numerics/library/ed/stages/basis.md` | Model snapshot, local-DOF adapter | `lattice-mapping-v1` |
| `ed_hamiltonian_action_v1` | `lattice_numerics/library/ed/stages/hamiltonian_action.md` | Basis, resolved terms, operator adapter | Matrix-free action evidence |
| `ed_symmetry_validation_v1` | `lattice_numerics/library/ed/stages/symmetry_validation.md` | Resolved action and candidate generators | Verified symmetry records |
| `ed_symmetry_sector_basis_v1` | `lattice_numerics/library/ed/stages/symmetry_sector_basis.md` | Basis and verified symmetries | Sector mappings |
| `ed_eigensolve_v1` | `lattice_numerics/library/ed/stages/eigensolve.md` | Matrix-free sector actions | Sector eigenpairs |
| `ed_global_low_energy_merge_v1` | `lattice_numerics/library/ed/stages/global_low_energy_merge.md` | All sector results | `low-energy-spectrum-v1` |
| `ed_state_reconstruction_v1` | `lattice_numerics/library/ed/stages/state_reconstruction.md` | Selected sector states and basis maps | Common-basis state payload |
| `ed_fixed_particle_purity_v1` | `lattice_numerics/library/ed/stages/fixed_particle_purity.md` | Common fixed-particle states, particle statistics, canonical mode mapping, and cut | `purity-evaluator-v1` |
| `ed_result_validation_v1` | `lattice_numerics/library/ed/stages/result_validation.md` | ED artifacts | `validation-report-v1` |

Stages define transformations, not complete physical objectives.
