# Nine-site Heisenberg exact spectral SOS result

The frozen `72ee1680b017c9de20c91c9264d07d3e83e273f6` run certifies
`-83707405/25165824 = -3.326233426729838` for the periodic nine-site
spin-half Heisenberg model with horizontal coupling one and vertical coupling
two-thirds. The proof is global and therefore applies to the requested N=4
occupation-number sector. The Hamiltonian identifier is
`exact-pauli-hamiltonian-sha256-eb4ac103f48a80f99d0dd5b1aaf5069903d295bbbb95f2edf2f52925e45268f7`.

The difference from the retained numerical reference `-3.326233142218` is
`2.845118380534e-7`, meeting the absolute total-energy `1e-4` comparison
target. The reference is not a certified upper bound. No ED value or vector
enters construction, and this result supplies no thermodynamic or gap claim.

## Method and measured cost

This is exact spectral algebra with a positive SOS multiplier, as specified
in the [candidate contract](../design/sdp-ground-energy-evidence-candidate.md#exact-spectral-algebra-with-a-positive-sos-multiplier).
It does not establish convergence of the ordinary low-degree SDP hierarchy.
All `4^9 = 262144` Pauli coordinates enter the signed global spin-axis and
translation accounting. There are 635 retained orbit coordinates, 229248
proved-zero coordinates, and 15462 nonzero Jordan matrix entries. No state
vector or RDM is constructed; generic operator-algebra cost is exponential.

The actual Hamiltonian denominator scale is 12. Seven modular primes propose
a degree-47 monic integer annihilator, with a 210-bit CRT modulus. Complete
exact integer Horner proves the annihilator identity. Rational Jacobi
recurrence coefficients and 25 bisection steps supply a positive SOS
multiplier and positive tridiagonal Gram at physical width `1e-6`.
The declared operational prime budget was 32; exhaustion would be nonterminal.

The SOS entry, including complete exact verification, took 2.441 seconds.
The full CLI process took 3.62 seconds, with maximum resident size
172064768 bytes and measured peak footprint 145981968 bytes. One compute
thread ran in its own `compute` tmux window and a read-only watcher observed
the log in `progress`. The persistent checkout remained unchanged.

## Qualification and retained evidence

Before this launch, independent dense tensor-product controls checked every
compressed Jordan column on four, five and six sites, independently computed
trace moments, and evaluated the complete integer annihilator as a matrix
polynomial. Symbolic polynomial expansion checked the SOS identity. Exact
rejection controls, observer-failure invariance, a real CLI success and a
nonterminal prime-budget failure passed. The complete exact SDP suite and
ordinary development gate passed. External mathematical and source review
informed corrections; reviewer output alone was not acceptance evidence.

The fresh external run is `sos-spin-krylov-72ee1680-20260906`. Its canonical
writer retained these files beneath
`result/exact/heisenberg_square/3x3/sdp-krylov-sos-multiplier/`:

| Document | Bytes | SHA256 |
| --- | ---: | --- |
| `sdp_problem.json` | 1039 | `9c0a367430515225422af7137b171413e65ed045eedd6b217f2698fa68e5aa1d` |
| `sdp_certificate.json` | 103579 | `45e68acf4e9ad74e909dd49ee9932bfdd5688574af10d7da77be77902fd42b35` |
| `sdp_receipt.json` | 1395 | `7b838f45abda35fe78dcd151ae218d49b418fd9bbd7c704d9737d5febbdfdbaa` |

All files were reopened and their complete hashes checked. A fresh full
verification rebuilt the operator algebra and returned the identical receipt
in 1.174 seconds. This repeat establishes persistence and complete replay,
not algorithmic independence. The receipt status is `CERTIFIED_LOWER_BOUND`,
with all four binding, positive multiplier, positive Gram and annihilator
identity checks true. The terminal summary is
`result/sos_dmrg_comparison_results.json`; the process exit was zero.

The weaker `5f788729` full-weight-three scalar-optimality run was stopped
after this stronger certificate was retained and reopened. It had returned
an untrusted numerical objective `-3.34718695625`, but no completed exact
receipt. Its complete numerical candidate remains retained with SHA256
`e5440770c8a89cbe17dcfe6819aa2de46dc0f02aa6f20fe0dc6257993118924c`.
Its interrupted assembly supplies no additional certified bound.
