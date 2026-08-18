# Two-Cut Torus FCI Topology ED Workflow

## Purpose

Compose statistics-aware fixed-particle ED with the common ground-space,
spatial Renyi-2, MES, two-basis Modular-S, and modular-quality workflows
without duplicating model-specific scientific formulas.

## Applicability

The normalized model is a finite torus with conserved occupation number. A
local-DOF and operator adapter matches hard-core bosons or spinless fermions,
translations are revalidated from resolved coefficients, and exactly one
concrete geometry adapter supplies two oriented noncontractible cuts.

## Required artifacts

`model-snapshot-v1` plus normalized adapter and run selections. Candidate
topology and benchmark oracles are forbidden parents.

## Produced artifacts

The manifest lists mapping, spectrum, ground-space, two cut, purity, entropy,
MES, Modular-S, and validation artifacts. Modular-T is absent unless a
separate workflow receives a validated `mapping-class-operator-v1` parent.

## Algorithm stages

Construct the statistics-specific basis and matrix-free Hamiltonian, validate
translations, enumerate all allowed sectors, solve and globally merge low
energy, apply common ground grouping, reconstruct selected states into one
recorded basis, route the concrete two-cut adapter, evaluate statistics-aware
fixed-particle purity, run common Renyi-2 and MES, form the raw two-basis
overlap, and retain raw and conditioned Modular-S quality diagnostics.

## Numerical controls

Basis mapping, sector coverage, residual, reconstruction, purity,
multistart/refinement, and conditioning controls belong to their owning
stages. Statistics and geometry routing are applicability facts, not search
controls.

## Validation gates

Require site and basis bijections, channel multiplicities, Hermiticity,
runtime translation covariance, sector-dimension sum, global spectral
coverage, common-basis norms, exact cut coverage, statistics-specific direct
purity controls, complete stable MES rank, overlap conditioning, and modular
quality reports. Fermions additionally require hopping, translation, and
subsystem-reordering parity tests.

## Ambiguity and failure semantics

No expected degeneracy or momentum set may select solved sectors or states.
Incomplete coverage, unstable MES rank, or a nonunique geometry route remains
`UNRESOLVED` or `AMBIGUOUS`. Two-cut S does not create Modular-T, a vacuum
label, or a chirality choice.

## Resource model

Basis, sector-vector, reconstructed-state, and coefficient-block costs receive
explicit estimates before smoke and smoke-derived re-estimation. Resource
stops are operational and nonterminal.

## Benchmark hook

Raw artifacts are validated, transactionally sealed, read back, and hashed
before an explicitly selected oracle is opened. The comparator writes a
separate `benchmark-report-v1` and never repairs raw S or changes a model.

## Composition examples

The honeycomb hard-core-boson wrapper binds this workflow to its concrete
geometry and may add a separately validated `4x4` mapping-class branch.
Honeycomb fermion and checkerboard boson profiles bind their statistics and
geometry adapters directly to this generic workflow.

## Implementation status

The workflow and all newly required capabilities remain
`specification_only`.
