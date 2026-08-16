# DMRG Torus Ground-Space Composite Workflow

## Purpose

Compose DMRG-specific state generation with the single common scientific
definition of torus ground-space degeneracy.

## Applicability

A torus model has an applicability-matched MPS mapping and MPO construction
path. The implementation and environment gates pass.

## Required artifacts

`model-snapshot-v1` and normalized run configuration.

## Produced artifacts

`lattice-mapping-v1`, `low-energy-spectrum-v1`, `ground-space-v1`, and
`validation-report-v1`.

## Algorithm stages

Follow the manifest DAG. Multistart and sequential candidate search must seek
states above every proposed ground group without importing an expected count.

## Numerical controls

Bond dimension, sweep schedule, candidate search controls, orthogonality
penalty, convergence, and clustering policies are explicit run controls with
semantic roles.

## Validation gates

Every DMRG stage passes before the common observable is invoked.

## Ambiguity and failure semantics

Finite search incompleteness, nonconvergence, or competing clusters remains
`AMBIGUOUS` or `UNRESOLVED`.

## Resource model

The candidate search dominates; smoke-derived estimates and a fresh probe
precede production.

## Benchmark hook

Only sealed outputs may be compared with an expected spectrum or dimension.

## Composition examples

The resulting ground space can feed Gram orthonormalization and MES workflows.

## Implementation status

`specification_only`.
