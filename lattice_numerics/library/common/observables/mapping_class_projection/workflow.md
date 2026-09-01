# Mapping-Class Projection Without MES Interpretation

## Purpose

Project a validated microscopic mapping-class action into a numerical ground
space without assigning an MES basis, Modular-T matrix, topological spins, or
chiral central charge.

## Applicability

The system is defined on a torus, a ground space is available, and a lattice
mapping supplies an exact, convention-recorded mapping-class realization.

## Required artifacts

`ground-space-v1` and `lattice-mapping-v1`, including the action convention,
site map, boundary action, and resolved model snapshot.

## Produced artifacts

A raw `mapping-class-operator-v1` projection and a `validation-report-v1` that
binds every input and cross-file check. No `modular-t-v1` is produced.

## Algorithm stages

Verify the microscopic action, project it into the complete ground space,
measure leakage and invariance residuals, retain the projected operator and
conventions, and validate all hashes and cross-file identities. Stop before
any MES-dependent interpretation.

## Numerical controls

Action-invariance, projection-residual, leakage, and homology-integrality
tolerances are explicit lossless or diagnostic controls. They never select a
topological candidate.

## Validation gates

The lattice action, boundary action, model coefficients, projected subspace,
leakage, parent identities, and source hashes must pass. Unresolved checks do
not authorize a Modular-S or Modular-T value.

## Ambiguity and failure semantics

Missing MES labels or an unproved shared anyon basis is reported as unresolved,
not guessed. A valid projected action remains diagnostic-only; failed action or
leakage checks make the validation report non-passing.

## Resource model

State reconstruction and operator projection dominate cost. The retained
operator and validation ledger are compact.

## Benchmark hook

Post-seal benchmarks may compare residuals or projected matrices but cannot
assign an MES interpretation or choose a Modular candidate.

## Composition examples

The `MAPPING_CLASS_WITHOUT_MES` route in the ED topological-order workflow uses
this component to retain mapping-class evidence while producing no S/T result.

## Implementation status

The workflow is `specification_only`; no mapping-class projection engine is
implemented here.
