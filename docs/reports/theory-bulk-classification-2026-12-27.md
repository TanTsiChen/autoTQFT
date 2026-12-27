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

The Julia suite passed 179 assertions. The Python runs passed 22 qualification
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

## A1 execution-failure correction (#756)

On the reviewed A1 baseline `b1fc0cfdb`, the execution-failure helper copied
the operation's `unresolved` status into the physical decision. This lost an
independent input fact: a complete N/F input has no supplied braiding for
direct bulk interpretation. The reproduction covered both the mathematical
entry and the retained-proof entry, including a real short deadline.

The qualification producer now uses the same missing-braiding decision in
normal and failed execution. No consumer infers or recomputes that decision.

| Input and operation | Overall report | Direct physical decision |
|---|---|---|
| Valid N/F, qualification succeeds | `evaluated` | `unsupported`: braiding not supplied |
| Valid N/F, qualification fails | `unresolved`, with operation reason | Same `unsupported` input limitation |
| Valid N/F/R, qualification fails | `unresolved`, with operation reason | `unresolved` |

Input validation still precedes execution. NF mathematical branches still run;
the correction does not skip state-sum qualification or infer nonunitarity.
Failed operations keep their CLI exit status of 2. Selected-spin failures
retain their existing `unresolved`/`data: null` result.

Regression controls cover unavailable runtimes, both timeout exception types,
native nonzero exits, malformed responses, invalid inputs, successful NF/NFR,
real deadlines, retained proofs and cold CLI reads. Separate actual task
receiving controls confirmed that both NF and NFR nonresults survive frozen
task export and cold reading without native work; quantity comparisons remain
`prediction_unavailable`. Original proof bytes remain unchanged.

The corrected delivery reran the 179 native assertions and the three Python
modules listed above. The initial combined Python run completed all 22
qualification and 14 spin tests, but its receiving checks lacked SciPy. The
37 receiving tests then passed in an existing environment with the required
dependencies. All nine boundary tests also passed with the native-runtime
configuration unset. The historical search inventory was not rerun.

This is an A1 implementation correction, not A2 observable development or
live-agent qualification. Independent review and integration of the corrected
head remain separate delivery steps tracked by #756 and #755.
