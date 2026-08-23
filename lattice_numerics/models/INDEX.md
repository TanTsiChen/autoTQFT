# Built-In Model Index

Built-in models contain canonical physical facts only. Numerical stages and
representation or geometry adapters are selected independently through
library applicability constraints. Repository and external sources do not
need an entry here; they are resolved and snapshotted under
`lattice_numerics/models/MODEL_SPEC.md`.

| Model ID | Specification | Geometry and local space | Declared capabilities | Candidate topology | Benchmark index |
| --- | --- | --- | --- | --- | --- |
| `toric_code` | `lattice_numerics/models/toric_code/model.md` | `lattice_contract/lattices/square/lattice.md`; `lattice_contract/local_hilbert_spaces/spins/su2_spin_half.md` on contract edge objects | Pauli operators, periodic translations, commuting star/plaquette integrals, noncontractible loop diagnostics | `lattice_numerics/models/toric_code/topology_candidates.md` | `lattice_numerics/models/toric_code/benchmarks/INDEX.md` |
| `honeycomb_hardcore_boson` | `lattice_numerics/models/honeycomb_hardcore_boson/model.md` | `lattice_contract/lattices/honeycomb/lattice.md`; `lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md` | Fixed particle number, conditional primitive translations, geometry-dependent microscopic actions | `lattice_numerics/models/honeycomb_hardcore_boson/topology_candidates.md` | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/INDEX.md` |
| `honeycomb_spinless_fermion` | `lattice_numerics/models/honeycomb_spinless_fermion/model.md` | `lattice_contract/lattices/honeycomb/lattice.md`; `lattice_contract/local_hilbert_spaces/fermions/spinless_fermion.md` | Fixed particle number, conditional primitive translations, fermionic Fock action | `lattice_numerics/models/honeycomb_spinless_fermion/topology_candidates.md` | `lattice_numerics/models/honeycomb_spinless_fermion/benchmarks/INDEX.md` |
| `checkerboard_hardcore_boson` | `lattice_numerics/models/checkerboard_hardcore_boson/model.md` | `lattice_contract/lattices/checkerboard/lattice.md`; `lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md` | Fixed particle number, conditional primitive translations, explicit complex NN and staggered NNN channels | `lattice_numerics/models/checkerboard_hardcore_boson/topology_candidates.md` | `lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/INDEX.md` |

## Registration requirements

A new built-in model must:

1. satisfy `lattice_numerics/models/MODEL_SPEC.md`,
   `lattice_contract/hamiltonian_specs/STANDARD.md`, and the exact headings in
   `lattice_contract/hamiltonian_specs/TEMPLATE.md`;
2. cite one lattice definition, its matching symmetry definition, every local
   Hilbert space, and every selected named support class from
   `lattice_contract/`;
3. define the contract-to-model binding, canonical labels, indexing,
   Hamiltonian, boundaries, physical parameters, conditional symmetries, and
   validation invariants without copying the cited contract tables;
4. keep method controls, representations, cuts, resources, outputs, and
   expected results outside `model.md`;
5. list candidate topology separately and state that it cannot steer a
   calculation; and
6. split benchmark inputs from sealed oracles and enforce post-seal loading.

Generated programs, snapshots, logs, checkpoints, and results never enter the
model index.
