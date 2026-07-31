# Model Index

The model library owns all model-specific knowledge. Each authoritative
`model.md` is solver-independent and defines the lattice, local degrees of
freedom, Hamiltonian, boundary conditions, physical parameters, and canonical
indexing convention. Optional model-owned method bindings adapt those
canonical objects to a numerical representation without changing the physics.
Generic solver controls and execution details remain in method and resource
layers.

| Model ID | Specification | Method-binding index | Benchmark index | Geometry | Local degrees of freedom | Couplings | Compatible methods |
|---|---|---|---|---|---|---|---|
| `toric_code` | `lattice_numerics/models/toric_code/model.md` | `lattice_numerics/models/toric_code/methods/INDEX.md` | `lattice_numerics/models/toric_code/benchmarks/INDEX.md` | Periodic square lattice | Edge qubits | `J_e`, `J_m` | ED, DMRG |
| `honeycomb_hardcore_boson` | `lattice_numerics/models/honeycomb_hardcore_boson/model.md` | `lattice_numerics/models/honeycomb_hardcore_boson/methods/INDEX.md` | `lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/INDEX.md` | Periodic honeycomb lattice with a triangular Bravais lattice | Hard-core boson occupation on A/B sites | `t`, `t_prime`, `t_double_prime`, `phi`, `V1`, `epsilon` | ED; DMRG after binding review |

## Model document contract

Each directory under `lattice_numerics/models/` must contain one authoritative
`model.md`. It must:

1. use a stable model identifier;
2. define physical symbols before using them;
3. separate physical parameters from method controls;
4. avoid implementation, output, scheduler, and machine assumptions; and
5. express every repository path, when needed, relative to the Git repository
   root.

When a model needs method-specific representation rules, place them under
`lattice_numerics/models/<model>/methods/` and list them in that directory's
`INDEX.md`. A binding may define an ordering, basis map, operator
representation, or compatibility check. It must not duplicate physical model
data or contain solver controls, run outputs, or resource configuration.

The generic `lattice_numerics/library/<method>/` tree must not own or index
authoritative bindings for concrete models. A reviewed pedagogical example may
instantiate a small model to demonstrate a solver API, but it remains
non-authoritative and belongs under the method's `examples/` index.

## Benchmark boundary

Optional benchmark oracles belong under
`lattice_numerics/models/<model>/benchmarks/` and must be indexed there. A
benchmark is not an input to model construction or numerical optimization. It
may be loaded only after the raw canonical result has been transactionally
written, read back, and content-hashed.

A benchmark must declare its comparison equivalences and numerical tolerances.
It may evaluate a sealed result, but it must not alter that result, select a
ground-state subspace, initialize an optimizer, reorder output silently, or
supply an expected value to generated solver code. The validation report must
record every permutation or phase transformation used for comparison.

Generated programs, inputs, checkpoints, logs, and results never belong in the
model library. They are created under `lattice_numerics/work/` for a selected
model and method.
