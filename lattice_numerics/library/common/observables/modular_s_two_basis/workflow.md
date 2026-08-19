# Modular-S from Two MES Bases

## Purpose

Extract a convention-recorded Modular-S candidate from two independently
validated MES bases and oriented homology frames.

## Applicability

The two cuts define primitive, oriented torus cycles in one stored orientation
basis. Their relationship determines a reviewed one-S modular word. Both MES
bases use the same ordered orthonormal ground-space basis.

## Required artifacts

Two `mes-basis-v1` artifacts and their `cut-spec-v1` parents, including
coefficient matrices, windings, duals, phases, orderings, and parent hashes.

## Produced artifacts

`modular-s-v1` containing the raw overlap, singular values, independently
orthogonalized branch, direct polar branch, chosen convention-fixed result,
modular word, and every row/column permutation and phase record.

## Algorithm stages

If MES coefficient rows are \(Z_I,Z_{II}\), define
\(C_I=Z_I^T\), \(C_{II}=Z_{II}^T\), and

\[
O_{II,I}=C_{II}^\dagger C_I.
\]

Retain this raw matrix and singular values. When finite-size MES vectors are
not orthogonal, compute and retain separate symmetric Lowdin-orthogonalized and
raw-overlap polar branches. These are diagnostics, not silent replacements.
Derive the modular word from stored homology frames, bra/ket order, and active
or passive convention.

## Numerical controls

Gram conditioning, singular-value, orthogonality, and phase tolerances are
explicit. Pseudoinverses and target-informed projections require a separate
reviewed workflow version.

## Validation gates

Dimensions, parent basis order, cut orientation, finite values, singular
values, orthogonalization, and raw/derived branch identities pass. All gauge
actions are reversible and recorded.

## Ambiguity and failure semantics

An unvalidated homology relation, ill-conditioned basis, or several admissible
conventions yields `AMBIGUOUS` or `UNRESOLVED`. Modular-S alone need not identify
vacuum or chirality.

## Resource model

This is dense \(M\times M\) post-processing once MES artifacts exist.

## Benchmark hook

Only a sealed raw artifact may be compared under oracle-declared phase,
permutation, or conjugation equivalences. The comparator does not unitarize it.

## Composition examples

Honeycomb half-torus cuts with stored frames compose this workflow; Modular-T
and TEE remain separate downstream workflows.

## Implementation status

The workflow is `specification_only`.
