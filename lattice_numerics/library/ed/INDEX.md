# Exact Diagonalization Library

## Routing

| Area | Index |
| --- | --- |
| Stages | `lattice_numerics/library/ed/stages/INDEX.md` |
| Representation and operator adapters | `lattice_numerics/library/ed/adapters/INDEX.md` |
| Composite workflows | `lattice_numerics/library/ed/workflows/INDEX.md` |
| Implementations | `lattice_numerics/library/ed/implementations/INDEX.md` |
| Configurations | `lattice_numerics/library/ed/configs/INDEX.md` |
| Schemas | `lattice_numerics/library/ed/schemas/INDEX.md` |
| Examples and templates | `lattice_numerics/library/ed/examples/INDEX.md`, `lattice_numerics/library/ed/templates/INDEX.md` |

Select adapters from local Hilbert space, operator form, geometry, verified
symmetries, and required observables. A model ID is not an implementation
selector.

## Scope

ED uses a backend-neutral, matrix-free operator interface over a deterministic
finite basis. It may exploit only symmetries validated from the resolved
Hamiltonian, enumerates every allowed sector, retains residual and coverage
evidence, and reconstructs selected states into one recorded common basis.
The reusable `two_cut_torus_fci_topology` composite binds these stages to
statistics-aware occupation, translation, and purity adapters for hard-core
bosons or spinless fermions; model-specific workflows remain thin geometry
and species bindings.
The `ed_topological_order_diagnosis` composite adds smoke-first feasibility,
multi-size spectra, measured quantum-number correspondence, finite-size
stability, competing-order checks, and a `workflow-manifest-v2` conditional
Modular route before evidence synthesis.

## Implementation status

A dedicated ED environment declaration now exists, but every implementation
capability remains `specification_only`. No ED production run may be launched
or reported complete from contracts or environment availability alone. The
capability gap is `UNRESOLVED` until a compatible implementation is promoted,
registered, and passes its smoke gate.
