# Independent ED observables on main

This unit builds on the independent ED foundation `fdd7d96c8`. It supplies the
qualified ED MES and modular-operation tools from `5be2dbb1f`, plus the primitive
torus-band geometry helper. It restores the translation solve/save/measurement
composition test that requires these tools. No MPO, MPS, agent or job system is
introduced into the numerical functions.

The assembly passes 55 real-runtime controls across `numerical.mes_test`,
`numerical.modular_test` and `lattice.interpretation_test`, and 23 separate
complex-runtime solve/translation controls including retained measurements.
Flat minima, dependent candidates, fermionic permutations, physical-operation
leakage, finite nonorthogonality and geometry applicability remain observable;
no measurement is replaced with a theoretical target or made into a phase gate.

Scientific algorithms and numerical defaults are unchanged from the qualified
source. These focused controls establish composition with the merged lattice
owner; they do not claim a new autonomous six-model run. Exact commands and logs
are retained in the existing split-delivery work record. Fixtures clean their
temporary inputs and state files, and original scientific evidence is retained.
