# ED Torus Ground-Space Composite Workflow

## Purpose

Compose validated sectorwise matrix-free ED with the one common definition of
torus ground-space degeneracy.

## Applicability

The model snapshot defines a finite torus problem, an operator adapter exists,
and the required ED implementation capabilities are promoted.

## Required artifacts

`model-snapshot-v1` and normalized run configuration.

## Produced artifacts

The typed mapping, spectrum, ground-space, and validation artifacts listed by
the manifest.

## Algorithm stages

Construct the appropriate basis, matrix-free action, verify candidate
symmetries, enumerate all sectors, solve and globally merge them, validate the
spectrum, and only then invoke the common ground-space workflow.

## Numerical controls

Iterative subspace, residual, restart, candidate-count, and coverage controls
are explicit and classified by semantic role.

## Validation gates

Every allowed sector is accounted for, residual and coverage gates pass, and
the common grouping has evidence for the first excluded state.

## Ambiguity and failure semantics

Incomplete sectors or uncertain clustering remain `UNRESOLVED` or
`AMBIGUOUS`; they never become a physical state-count claim.

## Resource model

Estimate basis, action, sector, vector, and output costs before smoke and again
from smoke evidence.

## Benchmark hook

Expected sectors, energies, or degeneracy are loaded only after sealing.

## Composition examples

The resulting ground space may be reconstructed for common-basis
entanglement analysis.

## Implementation status

`specification_only`.
