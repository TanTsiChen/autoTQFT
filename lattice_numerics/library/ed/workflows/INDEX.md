# ED Composite Workflow Index

| Workflow ID | Objective | Manifest | Status |
| --- | --- | --- | --- |
| `ed_torus_ground_space_degeneracy` | Sectorwise ED followed by common torus ground grouping | `lattice_numerics/library/ed/workflows/torus_ground_space_degeneracy/manifest.toml` | `specification_only` |
| `two_cut_torus_fci_topology` | Statistics-aware fixed-particle torus ED followed by routed two-cut Renyi-2, MES, Modular-S, and quality workflows | `lattice_numerics/library/ed/workflows/two_cut_torus_fci_topology/manifest.toml` | `specification_only` |
| `honeycomb_torus_fci_topology` | Fixed-particle honeycomb ED, two-cut MES/Modular-S, optional `4x4` Modular-T diagnostic, and optional TEE | `lattice_numerics/library/ed/workflows/honeycomb_torus_fci_topology/manifest.toml` | `specification_only` |
| `ed_topological_order_diagnosis` | Resource-aware multi-size ED, competing-order checks, conditional Modular routing, and integrated topological diagnosis | `lattice_numerics/library/ed/workflows/topological_order_diagnosis/manifest.toml` | `specification_only` |

All workflows remain non-executable until their required implementation
capabilities are promoted.
