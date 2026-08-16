# Spatial Renyi-2 Workflow

## Purpose

Evaluate purity and \(S_2\) for a normalized state and a physical spatial
partition, independently of how the state was obtained.

## Applicability

The state lies in a validated ground-space basis, `cut-spec-v1` partitions the
physical sites completely, and a method implementation supplies a validated
purity evaluator. Particle, orbital, and band-projected partitions are not
silently treated as spatial cuts.

## Required artifacts

`ground-space-v1`, `cut-spec-v1`, and `purity-evaluator-v1`. The evaluator is
either fixed-charge coefficient blocks or a replica-SWAP contraction.

## Produced artifacts

`renyi-entropy-v1` with evaluator kind, purity, natural-log entropy, cut
identity, complement error when available, and limitations.

## Algorithm stages

For fixed conserved charge, group amplitudes by subsystem charge and form
coefficient matrices \(M_q\). Compute

\[
P=\sum_q\operatorname{Tr}[(M_qM_q^\dagger)^2],
\qquad S_2=-\ln P.
\]

The equivalent smaller product \(M_q^\dagger M_q\) may be used. DMRG supplies
the same purity through a complete replica-SWAP contraction.

## Numerical controls

Contraction tolerances and direct-reference points are explicit. No full
reduced density matrix is formed merely for convenience.

## Validation gates

Validate state normalization, cut coverage, `0 < P <= 1` within declared
roundoff, finite nonnegative entropy, fixed-charge block weight normalization,
and `S2(A) = S2(B)` on legal small controls. Accelerated evaluators agree with
an independent direct calculation at declared points.

## Ambiguity and failure semantics

An invalid partition or failed evaluator is `OUTPUT_INVALID`; unavailable
capacity or uncontrolled contraction error is `UNRESOLVED`. A single entropy
value is not automatically TEE.

## Resource model

Memory follows the selected evaluator and state representation. Large block or
contraction arrays are scratch data, not JSON payloads.

## Benchmark hook

Sealed entropy values may be compared to an oracle without changing the state,
cut, or evaluator.

## Composition examples

MES search repeatedly calls the purity evaluator for linear combinations in a
validated ground space.

## Implementation status

The common contract is `specification_only`; method kernels are separately
registered.
