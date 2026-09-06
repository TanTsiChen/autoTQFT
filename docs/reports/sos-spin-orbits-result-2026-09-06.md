# Nine-site Heisenberg signed-orbit SOS result

The frozen `2a90d5a4` attempt completed with exit zero. Full exact replay
certifies the lower bound `-678935492321/200000000000 = -3.394677461605`
for the periodic 3x3 spin-half Heisenberg model with horizontal coupling one,
vertical coupling two-thirds, and the original occupation-number sector N=4.
Its Hamiltonian identifier is
`exact-pauli-hamiltonian-sha256-eb4ac103f48a80f99d0dd5b1aaf5069903d295bbbb95f2edf2f52925e45268f7`.

The retained numerical reference is `-3.326233142218`; the absolute difference
is `0.068444319387`, still above `1e-4`. The new certificate improves the prior
`-3.413110184524` incumbent. No numerical upper bound is certified here, and
no claim about a thermodynamic limit, phase, spectral gap or SDP optimality
is made.

## Method and resources

The complete connected-triple/plaquette charge basis has 2,215 words. Global
adjoint SU(2) and all translation characters yield 45 Hermitian multiplicity
cones, largest complex dimension 25 (real embedding 50). Exact signed spin
and translation row orbits reduce 91,702 original equations to 877 numerical
representatives, accounting explicitly for 45,855 identically zero rows.
All original equations remain in the retained problem and exact replay.

The reduced coefficient matrix has 792,735 nonzeros; the complete native SCS
matrix, including cone embeddings, has 814,318. SCS completed 1,625 iterations
in 13.915 seconds at tolerance `1e-8`, returning `-3.3945368145942374`.
Its native residuals were primal `7.1612296803e-9`, dual `1.6418543904e-8`,
and gap `2.3435415991e-8`. These diagnostics alone have no certificate authority.

Exact correction absorbed 10,954 residual coefficients and used one PSD
repair shift, costing `0.000140646605` in the bound. The original N=4 problem
was compiled and the entire lifted certificate replayed. The SOS entry took
1,600.181 seconds and the case including output took 1,656.181 seconds.
Peak measured memory footprint was 12,984,362,656 bytes. The next accuracy
attempt needs a stronger hierarchy; tighter solve/rounding controls must also
reduce the repair cost if the numerical bound approaches the target.

## Reopened immutable evidence

The fresh external run root is `sos-spin-orbits-2a90d5a4-20260906`. The
canonical writer retained the following documents beneath
`result/exact/heisenberg_square/3x3/sdp-su2-connected-plaquettes/`.
Each file was reopened and its full byte hash checked against the run result.

| Document | Bytes | SHA256 |
| --- | ---: | --- |
| `sdp_problem.json` | 647522574 | `e10d1e00495fa6e745c95d708158cb462bf9ae814a0b2065e8bff9f3768c642a` |
| `sdp_certificate.json` | 72394389 | `dc04094b0af92efb9f4a5a952126d192d24f98f99e5e175e83bdd53851b29fab` |
| `sdp_receipt.json` | 1548 | `f07a4d560128b507a93470756cab6fab802b75313c8945bd4be608ee5ce839aa` |

The receipt status is `CERTIFIED_LOWER_BOUND`; it records exact PSD,
Hamiltonian/problem/scope binding, and the full Pauli coefficient identity.
This reopening checks retained bytes; it is not an independent verifier.

The earlier `457b76bc` and `472bb5b1` attempts were stopped with exit 143 when
qualified faster preparation/equation representations were available. They
returned no certificate and supply implementation/resource diagnostics only.
The [structure report](sos-structure-optimization-2026-09-06.md) records the
matched controls underlying these changes. No partial solver state was resumed.
