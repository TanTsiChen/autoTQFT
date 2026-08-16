# ED Fixed-Particle Purity Evaluator Stage

For each subsystem charge `q`, group common-basis amplitudes into a coefficient
matrix \(M_q\) with explicit deterministic A/B configuration orders. Build the
ground-subspace rank-four purity kernel or an equivalent callable evaluator
from

\[
P=\sum_q\operatorname{Tr}[(M_qM_q^\dagger)^2].
\]

Use the smaller of \(M_qM_q^\dagger\) and \(M_q^\dagger M_q\) where useful.
Do not form a full unconstrained reduced density matrix. Validate charge-block
coverage, Schmidt-weight normalization, complement equality, and direct purity
at independent coefficient vectors. Emit `purity-evaluator-v1`; large blocks
and kernels remain HDF5 or scratch payloads.
