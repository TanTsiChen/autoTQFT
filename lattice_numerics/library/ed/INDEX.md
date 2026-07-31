# Exact Diagonalization Method Index

## Read order

1. `lattice_numerics/library/ed/WORKFLOW.md`
2. `lattice_numerics/library/ed/configs/INDEX.md`
3. `lattice_numerics/library/ed/schemas/INDEX.md`
4. At most one reviewed artifact from
   `lattice_numerics/library/ed/examples/INDEX.md` or
   `lattice_numerics/library/ed/templates/INDEX.md`

## Scope

This method library covers finite-Hilbert-space, matrix-free Lanczos
calculations with optional translation-symmetry decomposition. It does not
define a model, require a particular accelerator, or assert that a configured
resource is currently available.

## Implementation status

The workflow, configuration, and result semantics are specified. No ED
implementation, template, or example has passed promotion review in the
current library, and no tracked ED execution environment is declared.

Consequently ED is specification-only in the current release. The entry agent
must not generate a production run, select an unrelated environment, or claim
ED completion from this contract alone. It reports the missing promoted
implementation and environment as an `UNRESOLVED` capability gap. ED becomes
executable only after both are added, indexed, smoke-tested, and reviewed.
