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
6. The closest reviewed example from
   `lattice_numerics/library/dmrg/examples/INDEX.md`

Templates are catalogued at
`lattice_numerics/library/dmrg/templates/INDEX.md`.

## Scope

This method library covers finite-system Julia/ITensorMPS calculations,
including sequential low-energy candidate searches and explicitly requested
post-processing. It does not define an authoritative Hamiltonian, own
model-specific bindings, or define a compute resource.

## Implementation status

- The sequential DMRG workflow and artifact contracts are specified.
- A transverse-field Ising example demonstrates the package-level solver
  pattern.
- No generic production template is promoted. Production code must be
  generated from the selected model and run configuration, then validated.
- Modular-S post-processing is specified but has no promoted implementation.
