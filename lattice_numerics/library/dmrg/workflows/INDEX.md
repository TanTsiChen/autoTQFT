# DMRG Composite Workflow Index

| Workflow ID | Objective | Manifest | Status |
| --- | --- | --- | --- |
| `dmrg_torus_ground_space_degeneracy` | DMRG candidate search followed by the common torus ground-space workflow | `lattice_numerics/library/dmrg/workflows/torus_ground_space_degeneracy/manifest.toml` | `specification_only` |
| `square_torus_three_cut_modular_s` | Square-edge MPS mapping, DMRG states, three cuts, SWAP purity, MES, Modular-S, and quality | `lattice_numerics/library/dmrg/workflows/square_torus_three_cut_modular_s/manifest.toml` | `specification_only` |

Composite manifests declare DAGs and do not duplicate stage or observable
algorithms. No ordinary DMRG request implicitly runs topology post-processing.
