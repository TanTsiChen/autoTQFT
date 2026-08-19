# ED U(1) Boundary-Twist Flow Stage

## Purpose

Track a complete isolated low-energy subspace under torus boundary twists when
the normalized model has an applicable conserved U(1) charge.

## Inputs

Use the model snapshot, fixed-charge basis, validated twist implementation,
ground-space dimension from the cross-size series, an explicit theta path, and
fresh feasibility evidence.

## Transformation

At each adjacent twist point, align the entire retained subspace by overlap or
principal-angle tracking. Do not connect individual states by energy rank.
Record the isolation gap, overlap singular values, leakage, final spectral
permutation, and return period. A path refinement is a declared numerical
control; its operational exhaustion cannot prove gap closure.

## Outputs

Emit `boundary-twist-flow-v1`. This stage does not claim or require a many-body
Chern number.

## Validation and failure semantics

The path has one gap per point and one overlap record per edge; the spectral
permutation covers the full subspace; the stored minimum equals the path
minimum; and a robust result has positive isolation gap and acceptable
leakage. Gap closure, excessive leakage, and tracking ambiguity remain
distinct outcomes.

## Implementation status

Capability `u1_boundary_twist_flow` remains `specification_only`.
