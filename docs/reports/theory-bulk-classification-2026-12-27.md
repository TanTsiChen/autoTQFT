# Direct bulk classification checks

The [classification](../design/categorical-refinement-profiles.md#direct-interpretation-of-the-given-braiding)
starts from an independent proof of the input category. The test expectation
concerns its supplied braiding. It makes no claim about which phase a finite
Hamiltonian realizes.

## Reproducible checks

From the repository root with the [verification environment](../INSTALL_AND_OPERATE.md)
configured, run

```sh
"$JULIA_BIN" --startup-file=no --project="$JULIA_VERIFY_PROJECT" prototype/jl/tqft_qualification_test.jl
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.verification.qualification_test autotqft.verification.spin_test autotqft.realization.tqft_qualification_test
```

The Julia suite passed 179 assertions. The Python runs passed 20 qualification
tests, 14 selected-spin regression tests and 37 receiving tests.

| Control | Required result |
|---|---|
| Three-fermion theory | Bosonic UMTC despite three objects with twist −1 |
| Semion times sVec, Fibonacci times sVec and a cyclic example | Fermionic super-modular with a transparent local fermion |
| Rescaled Fibonacci vertices | Same modular data after diagonal metric recovery |
| Symmetric Rep(A4) with mixed multiplicity indices | Verified positive nondiagonal Gram matrix, neither direct physical branch |
| Yang–Lee and Yang–Lee times sVec | Nonunitarity excludes a unitary physical interpretation, even with an unfinished ribbon choice |
| Rejected semion metric | Candidate rejected and independent pointed theorem retained |
| Missing R, incomplete output and unfinished modular check | Missing input distinguished from an unresolved calculation |

The complex basis test compares the recovered form to the inverse change
of basis up to scale. A separate synthetic block tests partial traces on
two multiplicity spaces. The latter carries no category validity claim.

## Historical search coverage

The dated lattice target inventory supplied 17 named targets. The 23
well-formed presentations gave the expected 21 bosonic and two fermionic
decisions. A further toric-code input used a Boolean as a multiplicity and
failed input validation. The three valid presentations of that target
were tested separately. For one rank-seven input a fresh coherence run
exceeded 250 seconds. Matching both the original proof reference and the
presentation digest allowed direct classification from that proof.

In a separate basis-invariance test, the same rank-seven input was
transformed on one multiplicity-two space by the matrix with rows
`(1, i)` and `(0, 1)`. The identity metric failed and the diagonal
proposal was inconclusive. The recovered full Gram matrices passed
the exact F/R isometry checks. The modular data agreed exactly with
the original result. This test used an explicit change of basis on
the proved input and did not repeat the coherence proof.

The later search review also used independent exact examples where only
physical targets had been specified. These include the even-label subcategory
of SU(2) at level five, two metaplectic braidings with different spinor twists,
and multiple choices of Ising braiding. Each constructed example first passed
the category verifier. The examples test classification and do not establish
which realization a search found.

The historical review is a separate local check. A broad objective, an
ambiguous theory name or a missing complete presentation supplies no exact
classification input. In particular the review did not establish coverage of
the double of the quaternion group. The automated tests use repository
fixtures and require no search archive.
