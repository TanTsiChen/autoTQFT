# Density-Matrix Renormalization Group Library

## Routing

| Area | Index |
| --- | --- |
| Stages | `lattice_numerics/library/dmrg/stages/INDEX.md` |
| Representation adapters | `lattice_numerics/library/dmrg/adapters/INDEX.md` |
| Composite workflows | `lattice_numerics/library/dmrg/workflows/INDEX.md` |
| Implementations | `lattice_numerics/library/dmrg/implementations/INDEX.md` |
| Configurations and schemas | `lattice_numerics/library/dmrg/configs/INDEX.md`, `lattice_numerics/library/dmrg/schemas/INDEX.md` |
| Templates | `lattice_numerics/library/dmrg/templates/INDEX.md` |
| Educational examples | `lattice_numerics/library/dmrg/examples/INDEX.md` |

Select an MPS mapping adapter by geometry, local layout, and canonical labels;
do not load a model-owned method binding.

## Scope

The stages cover physical-site mapping, MPO construction, multistart low-energy
candidate search, convergence evidence, Gram orthonormalization,
replica-SWAP purity kernels, and typed result validation. Common observable
workflows own ground grouping, MES, modular formulas, and matrix quality.

Finite bond dimension and finite candidate search produce numerical evidence,
not a complete spectrum.

## Implementation status

The ITensor environment and one educational API example are tracked. Reusable
production DMRG and topology implementations remain `specification_only`.
Compatible run-local code must pass the full smoke and artifact gates; old
ignored run code is evidence only and is never invoked automatically.
