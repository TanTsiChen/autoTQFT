# Native finite-MPS operations on main

This unit builds on ED observables `e18ac55ff` and supplies the qualified native
MPS implementation from `3c16f753d`. Hamiltonian construction uses TeNPy's native
MPO machinery in the lattice contract's declared factor order. Finite DMRG,
canonicalization, charge handling, swapping and entropy use their native
operations, with explicit method/parameter choices at the caller boundary.

The assembly passes 136 controls across `composition_test`, `states_test`,
`solving_test`, `hamiltonian_test`, `entanglement_test` and `mes_test` under
`autotqft.numerical`. Actual small DMRG and retained-MPS measurements are compared
with independent ED references, including finite local spaces, fermionic signs,
sectors, canonicalization, disconnected regions and truncation refinement.

MPS solving does not implicitly expand numerical work or classify physical
convergence. State validity, solve diagnostics, measurement approximation and
physical interpretation remain separate. The library reads ordinary native
state data without a producing session or Study. The independent MPS MES/modular
tools and memory estimator follow as separate publication units.

Numerical algorithms and defaults are unchanged from the qualified source.
These focused controls do not establish a fresh autonomous six-model release.
The existing split-delivery work record retains commands and logs; fixtures
remove temporary inputs and states and original scientific evidence is retained.
