# Toric-Code Method-Binding Index

Read `lattice_numerics/models/toric_code/model.md` before any binding in this
directory.

| Method | Binding | Purpose |
|---|---|---|
| DMRG | `lattice_numerics/models/toric_code/methods/dmrg.md` | Canonical edge-qubit to MPS ordering and mapping checks |

A binding may adapt the model's canonical physical labels to a method-specific
representation. It must not redefine the Hamiltonian, physical parameters, or
boundary conditions, and it must not supply run controls, output paths, or
compute-resource settings.

Generic solver behavior remains authoritative under
`lattice_numerics/library/<method>/`.
