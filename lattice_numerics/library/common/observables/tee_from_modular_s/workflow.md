# TEE Inferred from Modular-S

## Purpose

Infer total quantum dimension and \(\gamma=\log\mathcal D\) from a validated
Modular-S vacuum entry while preserving that this is a derived topology result.

## Applicability

The raw Modular-S artifact passes quality gates, its normalization convention
is valid, and the vacuum row and column are independently and reliably
identified.

## Required artifacts

`modular-s-v1` and its `validation-report-v1`, including vacuum criterion,
gauge record, uncertainty, and denominator safety.

## Produced artifacts

`tee-v1` with `evidence_kind = inferred_from_modular_s`,
`independent_measurement = false`, inferred \(\mathcal D\), \(\gamma\), and
propagated limitations.

## Algorithm stages

Under the validated convention, compute \(\mathcal D=1/|S_{00}|\) and
\(\gamma=\log\mathcal D\), propagating numerical uncertainty and all vacuum or
normalization ambiguity.

## Numerical controls

Denominator-safety and uncertainty propagation policies are versioned and
independent of a candidate topology.

## Validation gates

The vacuum label is identified rather than merely selected, `S00` is finite
and safely nonzero, normalization and quality checks pass, and the derived
values recompute exactly from the sealed matrix.

## Ambiguity and failure semantics

A vacuum-label ambiguity yields `AMBIGUOUS` or `UNRESOLVED`; it must not select
the label that gives a desired \(\mathcal D\). This artifact is never called a
direct entanglement-scaling measurement.

## Resource model

Negligible compact post-processing.

## Benchmark hook

Comparison is downstream of the sealed inferred artifact.

## Composition examples

A validated Modular-S workflow may feed this workflow independently of the
direct TEE scaling workflow.

## Implementation status

The workflow is `specification_only`.
