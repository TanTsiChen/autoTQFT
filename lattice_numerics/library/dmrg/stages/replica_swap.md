# DMRG Replica-SWAP Purity Stage

For each validated region \(A\), compute in the ordered stored MPS basis

\[
Q^{(A)}_{ik;jl}=\langle\psi_i\otimes\psi_k|
\operatorname{SWAP}_A|\psi_j\otimes\psi_l\rangle
\]

by a complete four-layer contraction. On `B_sites`, pair bra replica one with
ket one and bra replica two with ket two. On `A_sites`, pair bra one with ket
two and bra two with ket one. Keep all virtual layers independent and contract
at full stored bond dimension along the recorded MPS order.

Transform through the Gram basis map:

\[
\widetilde Q_{ab;pq}=\sum_{i,k,j,l}
\overline{B_{ia}}\overline{B_{kb}}Q_{ik;jl}B_{jp}B_{lq}.
\]

Validate against direct small-state purity at independent points. Emit a
`purity-evaluator-v1`; large kernels stay in HDF5 or scratch and are not copied
to JSON.
