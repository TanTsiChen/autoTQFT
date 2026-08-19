# Modular-S from Three MES Bases

## Purpose

Compute one direct convention-fixed Modular-S matrix from three validated MES
bases, independently of the method that evaluated their purities.

## Applicability

Three oriented cuts have reviewed formula roles
\(U_1,U_2,U_3\), all coefficient matrices use the same orthonormal ground-space
basis, and their homology relationships match the selected formula.

## Required artifacts

Three `mes-basis-v1` artifacts and their `cut-spec-v1` parents.

## Produced artifacts

`modular-s-v1` containing all raw overlaps, phase vectors, conditioning, the
direct matrix, and limitations.

## Algorithm stages

Construct

\[
X_{21}=U_2^\dagger U_1,\quad
X_{23}=U_2^\dagger U_3,\quad
X_{31}=U_3^\dagger U_1.
\]

For each \(X\), phase the first row first and then the first column:

\[
(D_R)_{jj}=e^{-i\operatorname{phase}(X_{1j})},\quad Y=XD_R,
\]

\[
(D_L)_{ii}=e^{-i\operatorname{phase}(Y_{i1})},\quad
\mathcal R(X)=D_LY,
\]

using phase zero when the entry is exactly zero. Then compute

\[
S=\{\mathcal R(X_{21})\}^{-1}
\mathcal R(X_{23})\mathcal R(X_{31})
\]

by a linear solve, not a pseudoinverse.

## Numerical controls

Phase-zero, conditioning, solve, and finite-value tolerances are declared and
independent of a model oracle.

## Validation gates

Cut roles and dimensions match; every overlap and phase vector is retained;
the solve is well conditioned under policy; and direct recomputation agrees.

## Ambiguity and failure semantics

Role ambiguity, a near-zero gauge anchor, or an ill-conditioned solve is
`AMBIGUOUS` or `UNRESOLVED`. It is not repaired by a theoretical target.

## Resource model

Dense \(M\times M\) post-processing; geometry and purity costs belong to
parent stages.

## Benchmark hook

A post-seal comparator may exhaust oracle-allowed gauges and permutations while
preserving the raw matrix.

## Composition examples

The square-edge three-cut geometry and DMRG replica-SWAP stage produce the
three MES inputs without embedding either geometry or contraction here.

## Implementation status

The workflow is `specification_only`.
