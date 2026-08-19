# Built-In Model Index

Built-in models contain canonical physical facts only. Numerical stages and
representation or geometry adapters are selected independently through
library applicability constraints. Repository and external sources do not
need an entry here; they are resolved and snapshotted under
`lattice_numerics/models/MODEL_SPEC.md`.

| Model ID | Specification | Geometry and local space | Declared capabilities | Candidate topology | Benchmark index |
| --- | --- | --- | --- | --- | --- |
| `toric_code` | `lattice_numerics/models/toric_code/model.md` | Square torus; qubits on horizontal and vertical edges | Pauli operators, periodic translations, commuting star/plaquette integrals, noncontractible loop diagnostics | `lattice_numerics/models/toric_code/topology_candidates.md` | `lattice_numerics/models/toric_code/benchmarks/INDEX.md` |
| `honeycomb_hardcore_boson` | `lattice_numerics/models/honeycomb_hardcore_boson/model.md` | Honeycomb torus; hard-core occupation on A/B sites | Fixed particle number, conditional primitive translations, geometry-dependent microscopic actions | `lattice_numerics/models/honeycomb_hardcore_boson/topology_candidates.md` | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/INDEX.md` |
| `honeycomb_spinless_fermion` | `lattice_numerics/models/honeycomb_spinless_fermion/model.md` | Honeycomb torus; spinless-fermion occupation on A/B sites | Fixed particle number, conditional primitive translations, fermionic Fock action | `lattice_numerics/models/honeycomb_spinless_fermion/topology_candidates.md` | `lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/INDEX.md` |
| `checkerboard_hardcore_boson` | `lattice_numerics/models/checkerboard_hardcore_boson/model.md` | Checkerboard torus; hard-core occupation on two offset sublattices | Fixed particle number, conditional primitive translations, explicit complex NN and staggered NNN channels | `lattice_numerics/models/checkerboard_hardcore_boson/topology_candidates.md` | `lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/INDEX.md` |

## Registration requirements

A new built-in model must:

1. satisfy `lattice_numerics/models/MODEL_SPEC.md`;
2. define canonical labels, indexing, Hamiltonian, boundaries, physical
   parameters, conditional symmetries, and validation invariants;
3. keep method controls, representations, cuts, resources, outputs, and
   expected results outside `model.md`;
4. list candidate topology separately and state that it cannot steer a
   calculation; and
5. split benchmark inputs from sealed oracles and enforce post-seal loading.

Generated programs, snapshots, logs, checkpoints, and results never enter the
model index.
