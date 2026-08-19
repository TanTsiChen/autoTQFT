# Modular-Matrix Quality and Fusion Diagnostics

## Purpose

Evaluate an unmodified raw Modular-S artifact before any benchmark comparison
or physical interpretation.

## Applicability

A finite square matrix exists with complete convention and parent records.

## Required artifacts

One sealed or seal-candidate `modular-s-v1` artifact.

## Produced artifacts

`validation-report-v1` containing finite/dimension checks, unitarity, symmetry,
charge-conjugation, vacuum diagnostics, Verlinde diagnostics, policy identity,
and explicit nonapplicable or unresolved checks.

## Algorithm stages

On raw \(S\), evaluate

\[
\|S^\dagger S-I\|_F,
\qquad \|S-S^T\|_F,
\]

enumerate involutive permutation matrices \(C\) and minimize
\(\|S^2-C\|_F\), infer possible vacuum rows/columns under a declared criterion,
and compute Verlinde coefficients only when the vacuum denominator is safe.
Retain every inferred branch needed to expose ambiguity.

## Numerical controls

Use policy `generic_modular_s_quality_v1` from
`lattice_numerics/library/common/conventions/numerical-policies.toml`. Its
generic tolerances cannot be enlarged by a result or model benchmark. Matrix
dimension controls exhaustive permutation feasibility; an operational
inability to complete the exact declared search is `UNRESOLVED`.

## Validation gates

Every applicable invariant is evaluated from the unmodified matrix, all
tolerances and selected permutations are recorded, and nearest-integer fusion
errors are reported without replacing coefficients.

## Ambiguity and failure semantics

Unsafe denominators or multiple admissible vacuum branches are explicit.
Failure of a quality gate is `OUTPUT_INVALID` for the matrix objective; it is
not repaired through polar projection, symmetrization, or target replacement.

## Resource model

Dense small-matrix work; permutation enumeration may require a separately
declared exact strategy for larger dimensions.

## Benchmark hook

The generic report is created before a model oracle is opened. A benchmark may
be stricter but cannot relax it.

## Composition examples

Both two-basis and three-basis Modular-S workflows feed this one common quality
workflow.

## Implementation status

The workflow is `specification_only`.
