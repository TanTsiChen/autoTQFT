# ED Implementation Registry

The machine-readable registry is
`lattice_numerics/library/ed/implementations/registry.toml`.

Status values are `production`, `experimental`, `specification_only`, and
`educational`. This registry is the only authority for automatic invocation.

| Capability ID | Entry point | Status | Smoke gate |
| --- | --- | --- | --- |
| `finite_hilbert_matrix_free` | None | `specification_only` | Matrix-free action equals an independent small dense reference |
| `fixed_particle_occupation` | None | `specification_only` | Basis dimension, charge, row maps, and operator action pass |
| `translation_sector_basis` | None | `specification_only` | Sector orthonormality and dimension sum pass |
| `sectorwise_lanczos` | None | `specification_only` | Residuals and complete small-system global ordering pass |
| `fixed_particle_renyi2` | None | `specification_only` | Block purity equals direct small-system purity |

No compatible callable entry exists. A tracked ED environment does not change
these statuses. Run-local generated code is unpromoted and cannot make the
library production-ready.
