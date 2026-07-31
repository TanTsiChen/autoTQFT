# DMRG Task-Specific Workflow Index

| Workflow | Core contract | Mandatory validation contract | Implementation status |
| --- | --- | --- | --- |
| Modular-S extraction from a numerical ground-state subspace | `lattice_numerics/library/dmrg/workflows/modular_s.md` | `lattice_numerics/library/dmrg/workflows/modular_s_validation.md` | Specification only |

Load a task-specific workflow only when the user explicitly requests that
analysis. Completing ordinary DMRG does not implicitly authorize or require
Modular-S post-processing.

For Modular-S, both listed contracts are normative. The validation contract
supersedes the single-start initialization rule in Stage 7 of the core contract
and adds optimizer-robustness, matrix-quality, and optional benchmark gates.
