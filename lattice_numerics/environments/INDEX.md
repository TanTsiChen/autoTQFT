# Environment Registry

Tracked environments declare portable dependency sets. Concrete package
resolution (`Manifest.toml`), caches, and machine details live only in the
ignored resource tree.

| Environment ID | Methods | Capability families | Project and guide | Implementation status |
| --- | --- | --- | --- | --- |
| `diagnostics` | Common | JSON/TOML I/O, deterministic hashing, post-processing linear algebra | `lattice_numerics/environments/diagnostics/Project.toml`, `lattice_numerics/environments/diagnostics/README.md` | `experimental` harness only |
| `ed` | ED | Generic linear map, matrix-free eigensolve, TOML, HDF5/JSON; optional CUDA/MAT | `lattice_numerics/environments/ed/Project.toml`, `lattice_numerics/environments/ed/README.md` | `specification_only` |
| `dmrg` | DMRG | ITensor MPS/MPO, HDF5/JSON | `lattice_numerics/environments/dmrg/Project.toml`, `lattice_numerics/environments/dmrg/README.md` | `specification_only` plus one educational example |
| `runtime` | Common, ED, DMRG | Portable resolution records and hashing; numerical packages are selected per run | `lattice_numerics/environments/runtime/Project.toml`, `lattice_numerics/environments/runtime/README.md` | `experimental` runtime preparation |

`lattice_numerics/environments/registry.toml` is the machine-readable source
for initialization and probes. It maps each capability to the imports that
actually test that capability, so an available core environment cannot imply
an untested optional accelerator or file format. Package names and versions
belong in each Project file, never in a model or resource-profile schema.
Availability is a dynamic probe result, not a tracked declaration.

The runtime contract remains stable while each opaque local resolution records
actual interpreter and package versions, its exact lock hash, and both numerical
readiness checks in the existing workflow plan. Calculations never create or
update tracked environment declarations.
