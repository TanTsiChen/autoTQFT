# MPS Gram Orthonormalization Stage

For ordered input states \(\{|\psi_i\rangle\}_{i=1}^M\), compute

\[
G_{ij}=\langle\psi_i|\psi_j\rangle
\]

from the upper triangle and Hermitian conjugation. Factor

\[
G=LL^\dagger,
\qquad B=L^{-\dagger},
\]

using a linear solve and define

\[
|\phi_a\rangle=\sum_i|\psi_i\rangle B_{ia}.
\]

Preserve the complete input order and record `G`, conditioning, factor and
solve diagnostics, `B`, and orthonormality error. Do not discard a direction,
diagonally shift `G`, or switch to a pseudoinverse silently. Ill-conditioning
is `UNRESOLVED` pending an explicit method decision.
