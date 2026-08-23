# Model Specification Contract

This contract defines the normalized model document accepted by
`lattice_numerics`. It applies to built-in, repository, and external model
sources. A model binds reusable `lattice_contract/` definitions to one concrete
Hamiltonian; it does not own primitive lattice geometry or local operator
algebra, and it does not choose a numerical algorithm, representation,
implementation, resource, output layout, or expected result.

## Required document structure

Every normalized model document conforms to
`lattice_contract/hamiltonian_specs/STANDARD.md`, uses
`lattice_contract/hamiltonian_specs/TEMPLATE.md` as its fillable structure,
and retains these exact contract headings:

1. `Hamiltonian Metadata`
2. `Lattice Reference`
3. `Finite Geometry and Site Labels`
4. `Local Hilbert Space`
5. `Parameters`
6. `Boundary Conditions`
7. `Hamiltonian`
8. `Hermiticity`
9. `Candidate Symmetries`
10. `Preserved, Broken, and Conditional Symmetries`
11. `Full Exact Symmetry Set`
12. `Maximum Commuting Set for Numerical Sectorization`
13. `Convention Summary`
14. `Missing or Unresolved Definitions`

It then appends exactly these `lattice_numerics` sections:

15. `Optional candidate topological orders`
16. `Optional benchmark entry points`
17. `Model-level validation invariants`

The headings are literal validation anchors, not aliases. A missing required
physical definition is `INPUT_INCOMPLETE`; a contradictory definition is
`INPUT_INVALID`.

## Contract references

Every complete model contains literal repository-relative references to:

- exactly one `lattice_contract/lattices/<lattice-id>/lattice.md`;
- the matching `lattice_contract/lattices/<lattice-id>/symmetries.md`; and
- at least one definition below
  `lattice_contract/local_hilbert_spaces/`.

The model names every selected support class and states how it enters each
term, but does not copy the class's primitive vectors, basis positions,
displacement table, or local operator algebra. Model-specific coefficient,
orientation, phase, boundary, finite-size multiplicity, and historical
coordinate-frame bindings remain in `model.md`. Only literal Markdown
references in `model.md` are model snapshot dependencies; references found
inside a cited contract file are not followed recursively.

## Model purity

The model layer may select contract lattice cells, local degrees of freedom,
and support classes; bind them to boundary conditions, Hamiltonian terms,
physical parameters, canonical labels, and conditional symmetry candidates;
and define model-specific phase or sign maps. It must not define:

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

A model uses the candidate universe, allowed statuses, and classification table
defined by the Hamiltonian standard and template. Parameter families must
separate symmetries guaranteed throughout the family from conditional
enhancements on special boundaries or coefficient subspaces.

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
sha256 = "model-bundle-hash"
```

- A built-in source resolves through `lattice_numerics/models/INDEX.md`.
- A repository source may use any normalized repository-relative file through
  `repo://`; it is not restricted to `lattice_numerics/`.
- An external source may be read from an absolute path at runtime, but that
  path is never persisted. `source_uri` is omitted and an optional opaque,
  non-identifying source identifier may be retained.
- Every source is normalized and its complete direct dependency bundle is
  copied to `inputs/model/` when the run is created. The entrypoint is
  `inputs/model/model.md`; cited contract files retain their repository-relative
  paths below that directory.
- Every copied file records its own SHA-256. Bundle identity is the SHA-256 of
  the bytewise path-sorted lines `<file-sha256>  <bundle-path>\n`. Discovery
  order therefore does not affect identity, while either a path or byte change
  does.
- Built-in sources are snapshotted by the same rule so execution is bound to
  exact model and contract bytes.
- All downstream code reads the snapshot, never the original source.
- A source with no stable identifier uses
  `external-<first-12-bundle-sha256>` as its run namespace and is not added to
  the built-in index automatically.

The artifact records bundle identity, per-file identities, and
repository-relative snapshot paths. `normalized_sha256` retains its historical
meaning as the entrypoint `model.md` hash. Legacy artifacts without bundle
fields retain their single-file identity; new artifacts use `bundle_sha256` as
`model_snapshot_sha256`. No artifact records an external absolute path, user
identity, or machine location.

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
