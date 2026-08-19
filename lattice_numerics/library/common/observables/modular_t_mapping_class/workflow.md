# Modular-T from a Mapping-Class Realization

## Purpose

Infer Modular-T data only from a validated microscopic or adiabatic
realization of the required mapping-class action.

## Applicability

Accepted paths include a verified microscopic operator, Dehn twist, flux
insertion, or another reviewed realization. A successful two-cut Modular-S
workflow alone is insufficient.

## Required artifacts

`ground-space-v1` and `mapping-class-operator-v1`, including homology action,
subspace matrix, leakage, geometry checks, and all convention information.

## Produced artifacts

`modular-t-v1` with `UNIQUELY_IDENTIFIED`, `AMBIGUOUS`, or `UNRESOLVED`, every
admissible matrix candidate, vacuum-label status, common-phase status,
evidence, and missing evidence.

## Algorithm stages

Validate the microscopic/adiabatic action on geometry and the resolved
Hamiltonian, project it into the complete ground space, bound leakage, align it
with independently obtained MES data when required, solve the declared modular
relations, and enumerate every gauge/vacuum/chirality branch consistent with
the evidence.

## Numerical controls

Operator-invariance, leakage, monomial-alignment, relation, and candidate
deduplication tolerances are explicit. They do not select the candidate closest
to a theory value.

## Validation gates

The operator action, order or path, homology matrix, subspace projection,
leakage, and all modular relations pass under the stored conventions. Candidate
enumeration is complete within the declared algebraic branch problem.

## Ambiguity and failure semantics

Multiple surviving vacuum or conjugate spin branches produce `AMBIGUOUS` with
all candidates. An unidentified common phase remains `UNIDENTIFIED`. Never
rename this state as a unique T matrix.

## Resource model

The expensive resource belongs to generating and projecting the mapping-class
action; candidate analysis is compact.

## Benchmark hook

Post-seal comparison may check candidate sets and relation residuals. It may
not select one candidate by theory proximity.

## Composition examples

The honeycomb `4x4` rotation adapter can supply diagnostic input only after all
of its exact applicability checks pass.

## Implementation status

The workflow is `specification_only`.
