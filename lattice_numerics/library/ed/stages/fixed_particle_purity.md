# ED Fixed-Particle Purity Evaluator Stage

For each subsystem charge `q`, group common-basis amplitudes into a coefficient
matrix \(M_q\) with explicit deterministic A/B configuration orders. For
spinless fermions, first reorder the occupied creation operators from global
canonical mode order into canonical-A followed by canonical-B order. Multiply
each amplitude by

\[
(-1)^{\#\{(b,a):b\in B_{\rm occ},\ a\in A_{\rm occ},\ b<a\}}.
\]

Hard-core bosons use the same block layout with no parity factor. Build the
ground-subspace rank-four purity kernel or an equivalent callable evaluator
from

\[
P=\sum_q\operatorname{Tr}[(M_qM_q^\dagger)^2].
\]

Use the smaller of \(M_qM_q^\dagger\) and \(M_q^\dagger M_q\) where useful.
Do not form a full unconstrained reduced density matrix. Validate charge-block
coverage, Schmidt-weight normalization, complement equality, basis-reorder
invariance, and direct purity at independent coefficient vectors. The emitted
`purity-evaluator-v1` records particle statistics, global mode-order hash,
subsystem mode order, and whether fermionic reordering parity was included;
large blocks and kernels remain HDF5 or scratch payloads.
