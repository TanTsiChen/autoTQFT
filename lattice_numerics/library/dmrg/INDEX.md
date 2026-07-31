# DMRG Method Index

## Read order

1. `lattice_numerics/library/dmrg/WORKFLOW.md`
2. The selected model's method-binding index under
   `lattice_numerics/models/<model>/methods/`, followed by its DMRG binding
   when one is listed
3. `lattice_numerics/library/dmrg/configs/INDEX.md`
4. `lattice_numerics/library/dmrg/schemas/INDEX.md`
5. A task-specific workflow from
   `lattice_numerics/library/dmrg/workflows/INDEX.md`, when requested
6. `lattice_numerics/library/dmrg/implementations/INDEX.md`
7. The closest reviewed example from
   `lattice_numerics/library/dmrg/examples/INDEX.md`, only when package-level
   API guidance is needed

Templates are catalogued at
`lattice_numerics/library/dmrg/templates/INDEX.md`.

## Scope

This method library covers finite-system Julia/ITensorMPS calculations,
including sequential low-energy candidate searches and explicitly requested
post-processing. It does not define an authoritative Hamiltonian, own
model-specific bindings, or define a compute resource.

## Implementation status

- The sequential DMRG workflow and artifact contracts are specified.
- The implementation registry is the only authority for deciding whether
  reusable production code exists.
- A transverse-field Ising example demonstrates the package-level solver
  pattern; it is not production code.
- No generic production implementation or template is promoted. When the
  registry has no compatible entry, generate one run-local implementation
  under `lattice_numerics/work/`, validate it, and pass the smoke gate before
  production.
- Modular-S post-processing is specified but has no promoted implementation.
  Its core and validation contracts must both be loaded when it is requested.
- Unindexed code, including code found on another branch or in a historical run
  directory, is reference evidence only. It must not be invoked automatically
  until it has been audited against the current model, schema, privacy, and
  execution contracts.
