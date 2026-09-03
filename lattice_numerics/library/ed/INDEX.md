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

A dedicated ED environment declaration describes the software capabilities.
Each implementation registry entry states its own reusable promotion status;
`specification_only` never means that the model cannot be calculated.
Compatible promoted code, external numerical packages, and run-local generated
implementations may execute after the same independent smallest-system,
state-reconstruction, residual, and result-validation checks. Preparing and
validating a missing implementation is part of a calculation request. Contracts
and software availability alone do not establish that the calculation ran.
