# Model Specification Contract

This contract defines the normalized model document accepted by
`lattice_numerics`. It applies to built-in, repository, and external model
sources. A model describes canonical physics and geometry; it does not choose a
numerical algorithm, representation, implementation, resource, output layout,
or expected result.

## Required document structure

Every normalized model document contains these sections:

1. `Model metadata`
2. `Lattice and boundary conditions`
3. `Local Hilbert space`
4. `Canonical labels and indexing`
5. `Hamiltonian`
6. `Physical parameters and constraints`
7. `Symmetries and conserved quantities`
8. `Geometry-dependent identities`
9. `Optional candidate topological orders`
10. `Optional benchmark entry points`
11. `Model-level validation invariants`

Equivalent headings are accepted only when normalization maps them
unambiguously to these roles. A missing required physical definition is
`INPUT_INCOMPLETE`; a contradictory definition is `INPUT_INVALID`.

## Model purity

The model layer may define lattice cells, local degrees of freedom, boundary
conditions, Hamiltonian terms, physical parameters, canonical labels, and
conditional symmetry candidates. It must not define:

- ED or DMRG strategies;
- tensor or one-dimensional site orderings;
- bit endianness or implementation row order;
- iterative-eigensolver, tensor-search, bond-dimension, optimizer, or
  state-count controls;
- requested observables or workflow DAGs;
- cut implementations, execution-backend choices, output formats, or paths;
- generated code; or
- benchmark expectations as Hamiltonian or solver inputs.

## Conditional symmetries

A model lists possible symmetries with all conditions required for them:

| Field | Meaning |
| --- | --- |
| Symmetry | Stable name of the candidate action or conserved quantity |
| Boundary condition | Boundary topology or periodic direction required |
| Parameter condition | Coefficient constraints required for invariance |
| Generator/action | Action on canonical labels or local operators |
| Model status | Exact algebraic conservation or candidate runtime symmetry |

Every numerical workflow revalidates a candidate symmetry against the resolved
Hamiltonian and current parameters before using it. A model declaration alone
does not authorize sector reduction.

## Source kinds and snapshots

Run configuration uses one of these source kinds:

```toml
[model_source]
kind = "builtin" # builtin | repository | external
model_id = "stable-id"
source_uri = "repo://lattice_numerics/models/stable-id/model.md"
snapshot_path = "lattice_numerics/work/stable-id/ed/run-id/inputs/model/model.md"
sha256 = "content-hash"
```

- A built-in source resolves through `lattice_numerics/models/INDEX.md`.
- A repository source may use any normalized repository-relative file through
  `repo://`; it is not restricted to `lattice_numerics/`.
- An external source may be read from an absolute path at runtime, but that
  path is never persisted. `source_uri` is omitted and an optional opaque,
  non-identifying source identifier may be retained.
- Every non-built-in source is normalized, copied to `inputs/model/`, and
  hashed when the run is created. Built-in sources are also snapshotted so
  execution is bound to exact bytes.
- All downstream code reads the snapshot, never the original source.
- A source with no stable identifier uses `external-<first-12-sha256>` as its
  run namespace and is not added to the built-in index automatically.

The artifact records content identity and the repository-relative snapshot
path. It never records an external absolute path, user identity, or machine
location.

## Candidate topology and benchmarks

A built-in model may link to `topology_candidates.md` and a benchmark index.
Candidate topology is interpretive context and may be inconsistent with a
finite-system result. A benchmark profile defines test inputs and purpose; a
sealed oracle defines downstream expectations and equivalence rules. Neither
candidate data nor oracle values may influence Hamiltonian construction,
state selection, optimizer initialization, vacuum/chirality choice, or raw
artifact generation.

## Model-level validation invariants

At minimum, normalization verifies canonical label uniqueness and invertible
indexing, legal boundary identifications, local-space dimensions, parameter
constraints, Hamiltonian Hermiticity, and geometry-dependent multiplicities.
Any further invariant must be derived from the model facts rather than an
expected phase or benchmark answer.
