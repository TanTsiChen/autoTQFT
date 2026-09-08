# Scientific implementation and structural-cost audit

Date: 2026-09-06. Audited main: `0d5891c5`; scientific source and frozen
controls: `6d5233325ecf46a246a79ac647044efad442ae1b`.

This first pass examines the live finite-symmetry vertical, scalar verification
and identity boundaries, cyclic near-group context construction, and selected
R4 normalization/projection owners. It is not qualification of every source,
every mathematical formula, general matrix verification, or global coverage.
The initial audit changed no scientific kernel. The subsequent sections
separately record consumer contraction and bounded Cuntz arithmetic changes;
neither changes equation denominators, databases or retained categories.
The [roadmap](../ROADMAP.md) owns order.

## Reconciled terminal experiment

PRES11L is finished, not active. Its complete unitary/orthogonality/range
prefix returned 1,009 relations, including the exact scalar-one range sum.
It then returned 671/784 covariance relations and performance-rejected at
`CONTEXT_CHECK_1680`: 901,204,647,666 ns against the unchanged 900,000,000,000 ns
tail gate. The 113 remaining relations were not evaluated. Peak RSS was
8,139,718,656 bytes against the fixed 9,703,620,608-byte gate, with zero swaps;
wall time was 2,157.92 seconds and exit status was one.

Compared with PRES11K, peak RSS decreased from 10,980,802,560 bytes, while the
same tail budget returned only eight additional relations. This supports a
memory improvement but not a substantial tail-speed claim or complete-context
acceptance. One observation does not isolate allocator/JIT effects. The
performance rejection is not a mathematical disproof, a category result, or a
reason to reuse partial compiler state. No replacement heavy task was started.

External run key: `pres11l-z14-6d523332`. SHA-256 bindings:

- manifest: `3508d74a7aa6cdfb9ff6f0dbe8384b5f65e14bdf266032920c32dab9876292f7`;
- run log: `ee5c4bcd3b9f469b7c77e0895c88ca33a8e70240563b177937e79b2603c8ac6b`;
- terminal status: `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865`.

## Correctness, accuracy, and completeness boundaries

| Boundary and source | Reviewed protection | Remaining question |
| --- | --- | --- |
| `autotqft/verification/scalar_spec.py` | Exact coordinate universe; canonical rational/indexed-root representation; duplicate-N, multiplicity and unrecognised-value rejection | Shape acceptance is not coherence; root conventions and each added domain require exact controls |
| `jl/src/ClosedScalar.jl` | Based-ring axioms, full supported F/R data, rigidity bubble, associator invertibility, pentagon and both hexagon orientations | This scalar scope is not multiplicity-bearing matrix verification, ribbon/unitary qualification, or a census |
| `autotqft/evidence/finite_symmetry.py` | Positive verification precedes identity and root-last publication; public reopen checks the same content-bound joins | Stored receipt validation does not re-run all mathematics; source/evaluator bindings and independent assurance remain separately scoped |
| `autotqft/identity/complete_scalar.py` | Independent Python coordinate-domain, gauge-lattice and SP2-envelope checks | It does not independently reevaluate every exact invariant value; release-selected evaluator provenance/C7 remains open |
| `jl/src/CyclicNearGroupCuntzCategory.jl` | Numeric recognition is only a proposal; exact source residuals, context, complete F construction and the matrix verifier are distinct boundaries | Z14 has no complete context/F/verifier/identity terminal; small-order checks do not establish all-order formula correctness |
| `jl/src/Solve.jl` | M1-localization conditions are propagated through presolve; unit-content division is restricted to proved units; prefix projection preserves its unit-ideal question | Full gauge/zero-stratum coverage is not proved by a prefix, support count or a positive direct-construction witness |

The four complete constructor inputs in the support probe each rejected six
shape mutations: missing F, missing R, duplicate N, multiplicity two,
unrecognised data, and a noncanonical rational. These 24 controls qualify
only these checks. No false acceptance was demonstrated in this first pass;
that is not evidence that the entire implementation is correct.

## Finding A: structurally zero scalar pentagon rows

The dense loop in `ClosedScalar.verify_fusion` admits a row using
`N(a,b,f)`, `N(g,d,e)`, `N(a,k,e)` and `N(c,d,l)`. Two additional path
conditions, `N(f,c,g)` and `N(b,l,k)`, determine whether the row can be
nontrivial. If either is absent, `fk_closure` makes the left product zero and
at least one factor of every right summand zero, independently of all supplied
F values. This is a support proof, not an observed numerical cancellation.

A disposable probe traversed every currently counted row and every skipped
row's right summand on four exact constructor inputs:

| Input | Current rows | Fully supported rows | Structurally zero rows |
| --- | ---: | ---: | ---: |
| V4, p=(1,3), q=1 | 1,024 | 256 | 768 |
| Z2 x Z4, p=(1,1), q=1 | 32,768 | 4,096 | 28,672 |
| TY-V4, identity pairing matrix, positive signs | 5,840 | 1,216 | 4,624 |
| TY-E3, identity pairing matrix, positive signs | 101,952 | 11,776 | 90,176 |

No verifier was replaced and no arithmetic speedup was measured. An eventual
support-indexed traversal must preserve all logically required equations,
first-failure behavior, exact field semantics and transparent accounting of
structurally discharged versus evaluated rows. Low-rank positives, mutated
presentations, independent controls and complete target-workload timing precede
canonical-verifier cutover. This scalar finding is not automatically a matrix
pentagon optimization.

## Finding B: structured Cuntz conjugation

`_unitary` is a sum of length-one Cuntz matrix units with a bijective token map
and unit-modulus weights. For nonempty words L and R, conjugation by such a U
maps their first tokens and multiplies by `u(L[1])*conj(u(R[1]))`. If either
word is empty, first apply the exact range identity
`S_L*S_R^* = sum_j S_(L,j)*S_(R,j)^*`. This permits a direct term-map operation
in place of the two generic multiplications in `_check_rho_covariance`.

The external Z3 probe checks the permutation and weights exactly and compares
this formula with ordinary multiplication for all 18 conjugations in each of
the two conjugate systems. Both original 88-relation contexts pass. Thirty
additional empty-word/prefix controls agree exactly. The measured loops are
about nine milliseconds by either method; they establish no meaningful speed
advantage and predict no Z14 runtime. At that initial boundary, malformed-
unitary controls, Z14 operation shape and a complete target differential were
required before integration; the later qualification below records them.

The existing coefficient-image seam ends before covariance, whose arithmetic
remains ordinary QQBar. A coefficient-domain alternative must prove the
embedding/conjugation map and include construction cost. Neither observation
justifies a new backend framework or a blind full restart.

## Finding C: repeated current-transaction validation

`compute_complete_scalar_braided_identity_kernel` validates its return; the
evidence owner validates it again, then staging and public reopen each repeat
the kernel validation. Staging/public `_source_replay` also reconstruct the
same deterministic completion. These are real repeated calls, but not four
independent invariant evaluations. Measure this boundary on a named expensive
consumer before changing it. Preserve complete public reopen and tamper
checks; a private same-transaction reduction must not become a public bypass
or a new receipt/cache framework.

## R4 and refactor consequences

The current-status contraction preserves the detailed bounded-run chronology
in `STATUS.md` at audit-base commit `0d5891c5` and its producing task-ledger
entries. Important exact revisions are: `dd353f38` (matched batch pair),
`a351a63e` (primal graph), `ef0e7b25` (gauge-chart precursor), `7f01a298`
(chart prefixes), `0600b2d1` (same-presentation std/slimgb), `e72f4f7b`
(faithful active-variable projection), `1b7667e0` and `9788d554` (unit/support
structure), `30609fac` (complete Boolean support accounting), and `976f0160`
(complete-M1 localization differential). These are historical measurements,
not new runs or completion claims. The current status now states their
scientific consequences and remaining mathematical obligations instead of
repeating the entire execution chronology.

The selected R4 prefix is not a pure Laurent system: the reviewed denominator
has 13 proved M1 units and 26 other coordinates. Dividing all monomial factors
or treating all nonunits as invertible loses zero strata. The active-subring
projection preserves the selected unit-ideal question, not full-category
enumeration or a solution count after dropping free variables. The complete
M1 Rabinowitsch presentation and ordinary affine prefix are different
propositions. Prior timeouts and Boolean support survivors do not refute them.

Next R4 work needs a proved decomposition with reconstruction and complete
stratum accounting, not another batch-size/engine sweep. Shared exact kernels
and their meaningful negative controls remain until a whole-consumer audit
names a scientifically non-weaker replacement. Python-first changes should
replace control/evidence consumers; a language translation without retirement
does not address these mathematical costs or physical repository debt.

At the audited main, 66 live-core sources occupy 17,993 physical lines; 581
claim-scoped sources occupy 250,788. Total: 647 sources and 268,781 lines.
The 300-source/120,000-line contraction target is not met. The unmerged local
`integration/category-lattice-ed` branch also has protected uncommitted work;
main does not yet contain all local updates. No branch/worktree was removed.

## Reproduction and next qualification

Audit probes and transcripts are external diagnostic work, not new executable
repository owners. Work key: `science-audit-20260905-4Ogtuy`.

- `support_audit.py`: `f487c0c84d860248baddba8449a7c7b1cbe706c3997cffc3ccdeaf0ccbdfcad7`;
- `support.log`: `60ea621eb7b876cbd0195c2ec3a4f6a2ff05230ccdbf862361a0e140cacd1a3a`;
- `covariance_audit.jl`: `1853a037336265811f45f1e04c57f2bcda3fd68525ca8dc09775b6f65d845d73`;
- `covariance-qualified.log`: `5d87769a946f57726bd345eabe86c713edb4fa31aa2b00015cde409fe635de04`.

The initial Julia invocation resolved the local depot against the wrong
checkout and failed before loading Nemo. It is excluded from scientific
results; the corrected invocation uses the existing explicit depot and the
frozen project, without dependency installation. The current finite-symmetry
regression passes seven family boundary controls and one real complete
verification/identity/retention/public-reopen vertical. The family controls
are not seven independent real verifier executions.

The complete existing C4 regression returned `C4 TEST: ALL PASS`, including
its localization, projection, witness and negative controls. This is a bounded
kernel regression, not a completed generic R4 enumeration. Both regression
processes exited zero and no audit worker remains. Transcript SHA-256:

- `finite-symmetry.log`: `cc0a654932c3388ae6024844eb6dacf7b57882010b8bdd3aaabba08495642193`;
- `c4.log`: `628c517d9e2e9badfec54038bbd10f16d87ae0467890c1e706ab86fc3ee40d2b`.

This audit does not authorize a full R4/Z14 restart, canonical-verifier
replacement, model allocation, novelty claim, product activation, or remote
publication.

## Atlas context/receipt consumer contraction

P1-R125 removes one closed consumer cluster from the working tree based on
`0d5891c5`, without adding a source owner, compatibility wrapper, schema or
replacement framework. Its pre-cut files and SHA-256 bindings are:

| Retired path under `prototype/` | Lines | SHA-256 |
| --- | ---: | --- |
| `atlas_fr_context_subject.py` | 954 | `f597138e007469148ef45374f1a0003678171b3a4435d4eb2dd22f323bf7d5ad` |
| `atlas_fr_receipt_backed_subject.py` | 709 | `8c5916606fe558bb1a56fde8e1c4280d5c9c60ed81e33795e4db1100aab16d7e` |
| `jl/atlas_fr_context_subject_driver.jl` | 280 | `de86fe8317397784e6ca092def9cae710a79f7c9697b1eb7b466c7cbfc48353c` |
| `jl/atlas_fr_receipt_backed_subject_driver.jl` | 180 | `707f9c0b53ed04574cb8d93f63d4d4a599f4041266851121421011adab06e7b3` |
| `jl/atlas_fr_receipt_backed_subject_no_local_algebra_test.jl` | 36 | `c4d6e695fc49529036f49e41376784137e398c1c980b6c396aedb9a741a23702` |

These wrappers owned the proposition that one already valid, complete scalar
presentation has a given exact `Aut(N)`-plus-gauge orbit, joined to the former
Atlas context/admission/receipt envelope. They never established independent
evidence, a solution census, matrix equivalence, release or product authority.
The current scientific proposition is retained by the live complete-scalar
owner and the standalone F/R oracles. The obsolete candidate-envelope API is
explicitly retired, not silently made compatible with the live contract.

The static/dynamic audit found only one surviving executable consumer outside
the cluster: the independent C7 test imported both Python wrappers solely to
poison their kernel calls. Current source has no dynamic dispatcher for their
registered module/callable or scope strings; ordinary and claim-gate selectors
do not invoke them. Their two Julia drivers are reached only by the retired
adapters and the orphan harness. No worker consumes this cluster in main.
The 37 changed source/design files in the protected integration worktree also
have no selected consumer reference; that worktree remains untouched.

Fifty-two JSON schema/runtime/component/replay artifacts still mention the old
paths. They are immutable historical descriptions, not authority to dispatch
those retired candidates in the current tree. All are preserved byte-for-byte,
as are the dated reports and source history. Their path-ordered binding-set
digest is `3783ee8d66ba97bbcc3a997c7e2fac74f75c5b031ff508a5b542a636caed4e33`
(SHA-256 of each Git-listed path, NUL, and its raw SHA-256 digest, concatenated).
Exact pre-cut source remains available at `0d5891c5`; original producing
revisions retain their own runtime meaning. No historical artifact is reminted.

The Python/Julia decision here is removal of two unused direct launch/control
boundaries, not translation or exact-backend replacement. `ScalarOrbitIdentity`,
`ScalarIdentity`, `BasedRingCanonicalSpineAdapter`, `Verify`, `Solve`, and the
independent C7 implementation are unchanged. A1 campaign/cross-path code was
excluded from this cut because current released-data and origin tests still
use it. The R4 whole-ring resume capability is also untouched.

The independent C7 test now poisons the current identity kernel instead of the
retired wrappers. It retains rank-one, semion, asymmetric gauge, relabeling,
complete minimizer fibre, saturation, multiplicity, collision and authority
controls, and adds four full-envelope comparisons with the live identity owner.
This is claim-scoped qualification, not routine double execution in search.

The source inventory changes from 647/268,781 to 642/266,635 files/physical
lines: 66 live-core/17,993 lines unchanged, 576 claim-scoped/248,642 lines.
Five retired files remove 2,159 lines; strengthened controls add 13 net lines.
The 300/120,000 contraction target is still not met. No speedup, generic R4
completion, new category or whole-repository qualification is claimed.

Pre-cut independent C7 controls passed from the frozen `6d523332` checkout.
Post-cut independent C7 plus all four live-owner comparisons passed in
227.02 seconds, with 1,102,839,808 bytes maximum RSS and zero swaps. Its
transcript SHA-256 is
`98c1291f747533ecb5faf310a8148bf7cf7043dca2441413aa082c12b07509f1`.
The retained progress/failure control also passes all eleven phases, four
signature candidates, sink/emitter failure, and prior-backend exact-byte
agreement.

A disposable direct-driver differential additionally runs both retired Julia
drivers at frozen source on asymmetric-gauge and relabeled Z3 inputs. All four
results equal the current complete-scalar owner in full R and F-parent
envelopes, coordinate counts and the complete order-two automorphism action.
Both old drivers reject missing F and a truncated context action; the live
owner rejects missing F with its typed disagreement. The retired no-local-
algebra sentinel also succeeds with the same exact subject. This is bounded
non-weakening evidence, not all-rank equivalence or a performance comparison.
The complete differential passed in 145.86 seconds, with 1,141,276,672 bytes
maximum RSS and zero swaps. The first probe stopped because its harness
caught `ValueError` rather than the live owner's expected typed disagreement;
the corrected run tests that exact exception, without changing production.

External work key: `p1r125-review-CVhJJh`. The disposable probe has SHA-256
`3a43f13afd3cb5d4805dcf89430353475037816f21d265a069ca9903cfc14e8f`.
Its qualified transcript has SHA-256
`f02a2114459979d2c3f4dedcf1b462c22c10cf84b5eb503a31cf0da510cc7186`.

The final frozen-safe-copy development gate passed in 213.99 seconds, with
2,823,929,856 bytes maximum RSS and zero swaps. Transcript SHA-256:
`e9418a3bc5416c3a2e322854c59da5eed605783afb364e8b90c0fba7381a71d8`.
The first copy omitted two tracked environment examples; they were restored
before the final gate and no local environment or authentication was copied.
The corrected snapshot matched all 7,311 then-current repository files.
All 642 executable source bytes still match main after testing, with the
path-ordered binding-set SHA-256
`0c2631838cedbc80376aa9fabce2d75bdc73daf128f8e4f44a45f5f9c15161b6`
(same digest construction as above). The changed C7 test has SHA-256
`1e9c6cfc1328c8b7d04bb5bdf6b2ba582ba32697d84abfad325b9b73c39f79f0`.
Later documentation/checkpoint edits record these terminal results; they do
not modify the frozen scientific source. The cut is qualified but uncommitted;
the protected committed checkpoint remains P1-R124. No test worker remains.

## Based-ring release/package consumer contraction

P1-R126 removes the inactive `based_ring_canonical_release_candidate` and
`based_ring_canonical_evidence_package` Python owners and their two tests:
four sources and 1,724 lines. They packaged existing exact results into a
release-candidate envelope; they did not own the SAT problem, LRAT proof
checking, independent Julia reconstruction, N validity or canonicalization.
Those mathematical implementations and their meaningful negative controls
remain. No replacement wrapper, package framework, Julia driver, schema
remint, public writer activation or released-data migration is introduced.

Static and dynamic-entrypoint review found only the closed consumer cluster,
one explanatory N-owner comment, one ordinary-gate exclusion example, and
frozen registry/runtime descriptors. The active Python identity/evidence path
and record graph do not dispatch those descriptors. Fifty-one JSON files
containing old source references are retained byte-for-byte, together with the
historical package schema. Their sorted relative-path `shasum -a 256` listing
has SHA-256
`0e9df23d5e3b90a8b9f31bebee8c6324ada39eae1175ad46dcea7e6a456754ef`
before and after removal. Neither protected integration work nor the frozen
Z14 computation consumes the removed files. The old envelope API is explicitly
deferred; a future release selects and freshly qualifies its actual consumer,
rather than treating historical descriptors as a current API.

The pre-cut composite Fibonacci E3 test really executed the Python checker,
independent Julia checker and source-pinned LRAT reference checker. Initially
the environment lacked the two tool variables; those unavailable runs are
not scientific qualification. The existing local binaries were then found
and used without installation or persistent configuration changes. Their
source revisions match the retained toolchain manifest. Native E3 passed in
4.33 seconds, retained LRAT controls in 23.93 seconds, and independent
canonicalization integration in 14.60 seconds.

After removal, the existing LRAT suite additionally includes that Fibonacci
presentation and compares each complete canonical payload with the live
Python spine, while retaining independent Julia and reference-checker replay.
Its six native bundles cover A1 level two, Fibonacci, rank one, a reordered
dual pair, noncommutative multiplication and an arbitrary-width coefficient.
It passes in 27.35 seconds. Canonicalization integration passes in 14.23
seconds; exact N validity, current subject semantics and record-graph
regressions also pass. These timings describe different test denominators
and are not a performance comparison. No identity namespace or immutable
evidence envelope is silently substituted for another.

External work key: `p1a-matrix-unit-YvN1ff`. Important transcript SHA-256:

| Transcript | SHA-256 |
| --- | --- |
| `pre-native-based_ring_canonical_release_candidate_test.log` | `662ee0014e2459312f8daba4ebf9ebde668d4e012e78f540d57b58e3f054ed0b` |
| `pre-native-based_ring_canonical_lrat_test.log` | `bbed48df40fa2756d38d26c014fdcf4f2af88276b7cd79410cbbe5564efe6858` |
| `pre-native-based_ring_canonicalization_integration_test.log` | `5d32522a0259d9cf993ab3200bd7660712c38808abcd75a7ffaa9f85e1964449` |
| `post-based_ring_canonical_lrat_test.log` | `1a1b78d3b03e6bd136bee43eb802d38d26312756672521f8f1bc7fca9b1b7e22` |
| `post-based_ring_canonicalization_integration_test.log` | `7203e1574cacd56d6fc85fd4f8a3ef3be80e7ecd5493d8aa392fb2b39c3b5458` |

The contraction's frozen-source development gate passes in 303.69 seconds,
with 2,561,294,336-byte peak RSS and zero swaps. Transcript SHA-256:
`60a7f344fc8fe819171c40a213b5753cceba69205fce0e64847490717f4aeda3`.
This precedes the adjacent alpha change and final conjugation consumer switch;
it qualifies the contraction, not those later edits. Including the 179-line
Cuntz implementation/test increment under combined qualification, the tree
has 638 executable sources and 265,098 lines: 66 live-core/17,993 lines and
572 claim-scoped/247,105 lines. The full physical contraction target is still
not met. P1-R124 remains the protected committed checkpoint.

## Guarded matrix-unit conjugation qualification

The candidate stays inside the existing Cuntz algebra owner. Its action
builder requires a complete length-one matrix-unit basis, a bijective token
map and exact unit-modulus weights. Pairwise phase factors are combined once
per unitary before multiplying potentially high-degree rho coefficients.
The term map uses the exact formula in Finding B, including one range
expansion when either word is empty. General multiplication remains the
independent operation oracle and remains available to its other consumers.

Focused controls pass for all 169 pairs of words of length zero, one or two
on a three-letter weighted permutation, cancellation, zero, malformed maps,
non-unit weights, no input mutation, internal term counting and a broken log
observer. All 36 genuine Z3 rho conjugations agree coefficient-for-coefficient
with generic multiplication. The full Cuntz test preserves both canonical
N/F outputs and all 5,346 matrix pentagons per orientation. It passes in
57.65 seconds with 1,393,491,968-byte peak RSS and zero swaps. Transcript:
`2612641dd09467eeabb082e263a027a6c5c4f1cec86eb4ade4d35fa15d240ab2`.

The frozen candidate source has SHA-256
`d3ebea376ea5c946d6faea504553749f1e86fae17d775d88b061ed15b5ebf4e7`;
the generic baseline is the unchanged `6d523332` source. The fixed Z14
operator differential compares all 14-by-28 conjugations, including action
preparation, exact support and every QQBar coefficient. It alternates which
implementation runs first. Shared input/rho setup and comparison are timed
separately. Each variant has a 900-second operation budget and the process a
1,800-second hard limit. Only a completed denominator supports a timing claim.

The first diagnostic mistakenly reopened the entire invariant-validation
pipeline before this operator comparison. It was explicitly cancelled during
setup, before any conjugation comparison; its script and `conjugation.log`
remain, and it is neither a mathematical rejection nor a performance loss.
The fresh `conjugation_algebra_differential.jl` uses the same digest-bound
complete input and exact unitary guards, without claiming its source equations
or context have been validated by this probe. Formal artifact loading and
construction still require their full original acceptance checks. No partial
process state is reused.

The corrected run completes all 392 comparisons with exact support and
coefficient equality. Including preparation, generic multiplication takes
104,875,694,716 ns and the term map 95,869,903,543 ns, an observed 8.6% reduction
on this fixed operator workload. Preparation is 30,869,750 ns and 89,696,250
ns respectively; comparison is separately 326,894,911 ns. Common setup takes
208,980,517,542 ns, including 165,828,807,375 ns to decode the fixed exact
input. Whole-process wall time is 417.79 seconds, peak RSS 960,954,368 bytes,
zero swaps and exit zero. Transcript SHA-256:
`7d6f77ffef1bbddcb3c2cf5d3d9f0f4aa9259f90805cc01aa278d1d3d5164c2c`.
This single matched run is a local observation, not a repeated statistical
benchmark or a full covariance speedup. The context consumer now uses this
one action; the two generic conjugation multiplications are removed from that
consumer, without removing general algebra needed elsewhere. The 784-relation
denominator and its order are unchanged.

### Adjacent alpha phase fold

The existing alpha automorphism also multiplied each T-letter phase directly
into the potentially high-degree coefficient. Associativity and commutativity
permit folding the word's phases first, then multiplying the coefficient once
(not at all when the exact phase is one). This changes only the existing
function, not its accepted input or any equation. An explicit generator-image
oracle checks all 78 selected Z3 rho/empty/prefix/cancelling-word cases across
both orientations. The focused suite retains both complete N/F byte strings
and all pentagons; it passes in 75.15 seconds with 1,306,558,464-byte peak RSS
and zero swaps. Transcript SHA-256:
`7c8233e0bed2d07db39f57da123aa9fcecca72e3ececa697d6205c87576444b7`.

A fresh full 392-action alpha differential runs from frozen source
`b389b794d9758ddf138e33eb7fe661208cd4a1eeaf9e1fe7788486cc1e5a38ba`
against `6d523332`, with the same complete input, alternating order and fixed
900-second per-variant/1,800-second process gates. All 392 comparisons pass
exact support and coefficient equality. Sequential multiplication takes
823,985,818,877 ns, phase-first 78,062,064,714 ns; comparison is separately
311,017,200 ns. This is an observed 10.6x operator improvement, about 90.5%
less time, in one matched run. Common setup is 227,159,631,167 ns, including
175,972,702,042 ns for exact input decoding. Whole-process time is 1,137.03
seconds, final peak RSS 992,411,648 bytes, zero swaps and exit zero. Transcript
SHA-256: `3f806a54c9feba3d902b05687e82ffae342a327b0c1862aa21d750826ff28996`;
probe SHA-256: `249a9d3e759c95c49dccad9e727caed876872612cf13365a5f2869b29cfb3123`.

No full context or category claim follows. Public exact-invariant revalidation
is also a real constructor cost; the diagnostic cancellation neither removes
that obligation nor qualifies a shortcut in a formal acceptance path.

### Final combined source controls

The integrated Cuntz source has SHA-256
`6a76a04b2fb85a1b4ce9b5ffd1a565ec3ade33aa8581fd02fa0f7e2c5f075cd7`;
the focused test has SHA-256
`33d85c19e13a021000389e300474d23256cc78aa4b7565895450a9a3d8cd55ba`.
The final frozen snapshot matches all 638 executable source files in main.
The CSV-path-ordered `shasum -a 256` listing has SHA-256
`85c8051b9e7ee05f0492d3c178b5e8c375d2b79a70c1faab0acdc1d9aa73e56e`.
Later documentation and checkpoint changes record results only.

The combined focused test passes in 69.44 seconds, with 1,439,678,464-byte
peak RSS and zero swaps; complete Z3 bytes and every declared equation/path
denominator remain unchanged. Transcript SHA-256:
`02ba3a6f563fcb6de2be49dbc7d95cc3cb8c6c069a65d721e2a522f42f669c01`.
The final development gate passes in 291.23 seconds, with 2,851,209,216-byte
peak RSS and zero swaps. Transcript SHA-256:
`4f7c40699ae9ae6422ed22903ee9f3d20ab50059cecd3f77819b4aa54e3e7b2a`.
These are correctness/regression controls, not an alpha timing result or a
claim that full physical refactoring, R4, or Z14 construction is complete.

### Complete covariance block

A separate frozen-source experiment checks every one of the 784 original
covariance relations through `_check_rho_covariance`, after rebuilding all
rho images from the same fixed exact input. Its declared gate remains 900
seconds for the complete block and 1,800 seconds for the whole process. It
can run alongside the alpha operator comparison because it consumes neither
its partial state nor its timing result. Both must close before any complete
context trial is selected. This probe replays neither the 239 source equations
nor the 1,009-relation prefix, and its result cannot be spliced to a historical
prefix to mint a complete context.

All 784 relations return in 383,488,995,708 ns, passing the unchanged
900-second block gate. Common setup is 214,436,156,458 ns, including
172,844,653,375 ns for exact input decoding. Whole-process time is 605.45
seconds, final peak RSS 1,168,146,432 bytes, zero swaps and exit zero.
Transcript SHA-256:
`f168f9c1ab4c5656507c80192b38382aa6e4970b03fac6aa1e22b8121d63859e`;
probe SHA-256:
`72675c8d2ee22b6f3681db62ec0cf7ff5174852390ce25853a899cad6a0c0c00`.
Internal output identifies the covariance block and returns every 56-relation
group in order, with non-counting term observations available between them.

This standalone block has a different preceding allocation/cache history from
PRES11L, so the two transcripts are not a matched end-to-end speedup ratio.
They establish the old terminal failure and the new complete-block budget
pass separately. All new compute and log processes are terminal. Next qualify
the existing full-context harness's revised observation contract on a small
complete control, then select one frozen from-zero context trial. No full
context, F construction, category, model allocation, novelty, release or
partial-resume authority follows from this result.

## Full-context trial qualification

The existing full-context experiment was updated, not replaced by a new
repository runner. External work key: `p1a-context-EJJUTK`. It uses the frozen
`p1a-matrix-unit-YvN1ff/final-candidate` executable listing above. The probe
checks all 638 source hashes and the exact Project/Manifest declarations
before loading code and again before a positive terminal. It binds Julia
1.12.6, Nemo 0.56.1 and FLINT 3.6.0, with one Julia thread.

The shared trial observation check preserves one covariance entry landmark,
392+392 alternating exact relation returns, and 4,508 non-counting internal
term reports for the full target. Only time-due internal reports are printed.
The complete small Z3 control returns 88/88 relations, including 18+18
covariance relations and 18 internal observations. Missing, duplicate,
counted, off-coordinate and truncated observation streams fail. A synthetic
130-term stream checks the 64/128/130 tail that small Z3 does not exercise.
A deliberate scientific failure reports FAILED at 54/88; seven deliberate
public-observer failures leave all exact unitary/rho terms unchanged.

The final source-bound preflight passes in 13.52 seconds with 937,050,112-byte
peak RSS, zero swaps and exit zero. An earlier test-script attempt incorrectly
read an event `message` field that does not exist; it was corrected to assert
the thrown exception text. Its failed log remains and is not a scientific
failure. Bindings:

- full-context probe: `002b62c713a001cf54e68b135d0a46daafa2837251c59d9322cd3d54980d3fa8`;
- small control: `77a3e153d4df19362017809e1f2809b574eb8fe913b08ebc8405793ea64ff003`;
- control transcript: `786727087db0f55addf819e69c88571fe54a4dd2967154ae61ec149c89ad9b79`;
- launch manifest: `29f7dd8e9a6d380ad1e28e91541e61bbe7e96f576287b8c064fef8f19326006f`;
- runner: `47e416071d49aaadc149782950c39a459d7a547fa63f8539f33bb294b7434a81`.

The from-zero trial keeps the original prefix-core 1,317,651,463,700 ns,
covariance 900,000,000,000 ns, combined-core 2,217,651,463,700 ns and
9,703,620,608-byte peak-RSS gates, with zero child-process swaps. A separate
3,600-second whole-process ceiling bounds operational nonreturn. It runs in
one named tmux task with one read-only progress pane. Source bytes are frozen;
main-worktree refactoring does not patch them.

This experiment binds the fixed input's prior complete 239-residual validation;
it does not re-run those equations or measure the public artifact-loader
acceptance cost. Even a complete context would not supply complete F, a
category verifier result, identity, retained category or partial-resume
authority. A real artifact/constructor integration must retain its full public
validation boundary. Current/terminal state belongs in STATUS and the ledger.

### Terminal full-context observation

The trial returns all 1,793 relations. The full covariance observation check
also returns: both 392-relation halves and all 4,508 non-counting term events
are accounted for. The prefix, covariance and combined time checks pass before
the terminal RSS check rejects. The logged covariance entry-to-final-relation
interval is approximately 389.88 seconds; the full context relation interval
is 1,010.98 seconds. These event intervals are not a separately printed exact
gate timer or the public constructor's total cost.

Peak RSS is 11,951,636,480 bytes, above the original 9,703,620,608-byte ceiling.
The excess is already present at the range-return/covariance-entry landmark:
current RSS is 11,646,271,488 bytes and the same peak has been reached. The
existing observations do not locate its allocation between field setup,
coefficient propagation, orthogonality and range evaluation, nor distinguish
live data from allocator-retained memory. A short read-only native stack sample
during covariance shows QQBar arithmetic and polynomial factorization; it is
not a full profile or a diagnosis of the memory cause.

The terminal outcome is resource/performance rejection, not mathematical
disproof: `PIPELINE_FAILED` reports the RSS gate, child/runner exit one, zero
swaps, and 1,694.68-second whole-process time. Because that gate rejects before
the positive record, there is no `EXACT_CONTEXT_QUALIFIED` record or complete
F artifact. No historical prefix was reused. All frozen executable and
Project/Manifest hashes were rechecked after exit and remain unchanged; this
external check is not claimed as the probe's unreached positive-terminal
source check. Run/terminal-status SHA-256:

- `4b99edc7ae4097c6a6a4c878da036651fbaa0ca445c7382ec35fe80561cbb5d8`;
- `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865`.

The compute exited on its declared gate; its read-only tail was then closed.
No new heavy task was started. This closes the from-zero relation-return
question, not complete-context resource qualification. Before another full
trial, identify the dominant retained/temporary structures and qualify a
bounded exact structural change. Do not reinterpret the larger peak as passing,
attribute it to concurrency without evidence, relax the original ceiling or
start another blind GC-setting sweep. Complete F/verification/identity and
retention remain downstream work.

## Next-stage F structure control

A static traversal of the exact fusion tensor gives 57,738 nonunit F
coordinates at n=14 and 4,202 path replays. The `rho,rho,rho -> rho` block
alone has dimension `n+n^2=210` and 44,100 coordinates. This is a coordinate
count, not a measured runtime distribution or permission to skip other blocks.

For this block the left paths are the distinct words `S_g` and `T_x T_y`.
On the right, `rho(S_g) U_g` simplifies using the checked identity
`U_g* U_g=1`. Multiplication of `rho(T_z)` by `T_y` retains only summands
whose right-adjoint word is `T_y`. Direct substitution into the existing Cuntz
formulas therefore expresses each right path in at most `2n` left words.
The resulting F entry is the conjugated corresponding word coefficient. This
suggests a sparse path implementation, not a new category formula or a
numerical approximation.

The external `z3_largest_f_block.jl` control on source `6a76a04b...` checks both
Z3 orientations: all 12 right paths per orientation agree exactly with the
original generic products; all 144 F coefficients per orientation agree with
the original `_path_coordinates`, including its 12 exact span replays.
Each matrix has 72 nonzero entries. A wrong-sign path coefficient is rejected.
Whole-process time is 8.92 seconds, peak RSS 641,794,048 bytes, zero swaps and
exit zero. Probe/transcript SHA-256:

- `5969a82973f987b861abce0e967c8196b258f42b72e9f6b9f334fede4889fd36`;
- `229e1141b189821b05fabe86505fd69387b7bfcb1185761d6adcff37f55cd7cc`.

No compiler code changed. This is complete evidence for the selected small
block, not complete Z3 compilation, target-Z14 qualification, a speedup claim,
or authority to remove path replay. Before cutover, state the reconstruction
argument, preserve the full coordinate/check accounting, and qualify the
complete fixed target block and complete small-category outputs.

## Atlas-R resolution consumer contraction

P1-R127 removes the obsolete `atlas_r_scalar_subject` Python adapter/test and
Julia launcher: three sources and 920 lines. Its remaining production consumer,
`solver_verifier_causal_survivor_identity`, now uses the existing live scalar
character/lattice validators directly. Those functions become public in their
current owner, without aliases or another adapter. Coordinate-count validation
now rejects a truncated matrix before any paired-row traversal. Exact lattice,
root and identity mathematics and the causal batch Julia kernel remain.

The retired wrapper accepted an old proposition-resolution envelope. This API
is explicitly retired/deferred, not claimed as byte-compatible with the live
contract. The retained pipeline still requires archive-qualified positive
verification before identity. F-only resolution has a distinct supported role
and is retained; the live braided owner does not subsume it. The independent
C7 implementation, its poison controls and its full automorphism/minimizer and
lattice checks remain. Comparing two consumers of the same primary exact
kernel does not establish algorithmic independence.

Static Python/Julia imports, dynamic source descriptors, gates and bound
artifacts were reviewed before the cut. No active computation consumes the
edited main tree. External work key `p1r127-09uvcb` preserves both pre-cut and
candidate sources. All 53 historical JSON files mentioning the retired owner
are byte-unchanged; their path-sorted SHA-256 listing has digest
`3f14ebfc44109d022d572716a51acee87bc75cea56cb005cfb6faf76d93db16d`.
Those historical descriptors are not current dispatch paths. No released
database, schema, retained category, protected integration checkout or local
authentication was changed.

Qualification, in order:

- The native pre-cut Atlas-R scientific/adversarial test passes in 398.86
  seconds, peak RSS 1,115,340,800 bytes and zero swaps. Two initial launcher
  attempts used an interpreter without the project dependencies and failed
  before mathematics; their logs remain and are not passing evidence.
- Six complete old/new controls cover rank one, semion, anti-semion, Z3,
  asymmetric gauge and relabelled Z3. Complete semantic subjects/parents,
  coordinate/gauge/lattice/automorphism counts, character matrices, parsed
  lattice signatures and canonical SP2 envelopes agree exactly. The differential
  passes in 172.07 seconds, peak RSS 1,115,947,008 bytes and zero swaps.
- The retained archived survivor path passes in 55.36 seconds. The ordered
  batch test passes in 68.87 seconds: three occurrences use one N context and
  one Julia process; duplicates remain, singleton identities agree, empty input
  launches no process, and C4/C5 are not rerun. Matrix-count, lattice,
  saturation, kernel, HNF and root mutations are rejected.
- Independent C7 passes in 240.39 seconds, including anti-semion, renamed and
  gauged controls, current-primary poisoning, complete current-envelope
  comparison and altered-count/identity/enumeration rejection. The retained
  F-only progress/canonical-stdout control passes in 14.34 seconds.
- The complete candidate-source development gate passes in 269.40 seconds,
  peak RSS 2,803,761,152 bytes, zero swaps and exit zero. It includes the whole
  finite-symmetry verification/identity/evidence vertical and C4, not only
  structural source classification.

Transcript bindings are respectively:

| Evidence | SHA-256 |
| --- | --- |
| Native pre-cut | `8a227a6c86b86a69ae9baeb6d1c8d59944d49e79c406edfcaa15fe430c4480ab` |
| Six-case differential | `efb08770d6ae730442a58e7830c18243941d3a1e7b33a49ac30677bb427b7d39` |
| Survivor | `a5bc0e73a905e6aaf3876d0441882f0bc20aa888eabff86d9c1f3af0b6bc964a` |
| Batch | `1cbd26bfcd320a2d284a50aec4ebc7b14228a8f6d1dbb84167220a77e31d5fb0` |
| Independent C7 | `8044cbdeef253ebe14a2a5ee7f484a00a24b071f508cc60699485f5595901c56` |
| F-only | `1961405f9c7e2cbc8c220d8bab94dae73cefa5dc4e8537c966373c59eab8a8ae` |
| Development gate | `0a51f861b71150a9e30541d7886f5b51160c600d205f9a6b08ec1e35ea6d20b6` |

The external differential probe has SHA-256
`1165141cd1183e39825b6236449b7f0dce8cb4063b2d8aa1004c2b4ce8ea3d27`.
All 635 executable files match the tested candidate. Their CSV-path-ordered
SHA-256 listing has digest
`bd7cec35777fa89ec8f7f117f9827670e180c1dfcf7de312adcc7206c44f5639`.

Including retained shared checks and tests, this unit removes a net 833 lines.
The resulting tree has 635 sources and 264,265 physical lines: 66 live-core /
18,004 lines and 569 claim-scoped / 246,261 lines. It remains above both P1-R
ceilings. This is a qualified whole-consumer cut, not completed repository
refactoring, a Julia-kernel migration or a new scientific result.

### Next consumer audit boundary

The two fixed rank3/rank4 cohort runners each have 1,312 lines. After rank-name
normalization, their implementation differs only in declared four-versus-ten
cohort text, ordinals and profile tags. Their search and identity phases already
use the same 391-line multi-N core; most duplication is envelope/binding glue.
This is a concrete contraction candidate, not deletion authority.

Rank3's current direct reverse consumers are its own test/manifest cluster.
Rank4 additionally owns the cohort input consumed by the verified R4_005 A1
route and the narrow whole-ring resume implementation. Those roles must remain
executable. The exact solver, ordinary F/R verification, occurrence-preserving
identity, complete denominator, historical bindings and recovery boundary must
not be weakened merely to delete the repeated runner text.

Unmodified candidate-source runner controls pass in 7.48 and 7.72 seconds,
with 83,230,720 and 84,656,128-byte peak RSS and zero swaps. They cover exact
synthetic search/freeze projections, rank2 differential, atomic identity batches
and authority controls; they are not actual complete R3/R4 algebra runs or a
post-cut qualification. Their transcript SHA-256 values are
`9d1ec871b83708e6326c699f0bad644927f81dc24a07b6a48cad5dccd0a5b210`
and `387c554bf5d37ceeea34d1bb9ace2c85d35ab2f7deabe520406b1c763a5ffb61`.
Select the minimal shared current consumer and complete low-rank exact
differential before editing; do not add another campaign framework or defer
this contraction until generic R4 finishes.

## Frozen-cohort consumer contraction

P1-R128 replaces both rank-specific runners with the existing multi-N owner
and replaces their two duplicate tests with one suite that exercises both
profiles. The four-record rank-three and ten-record rank-four manifests and
their schemas remain unchanged. The exact solver, C4/C5, SP2 kernels,
R4_005 A1 input and conservative whole-ring recovery remain current consumers.
The new CLI selects one complete frozen cohort; it cannot select a prefix,
introduce an operational rank cap or grant census authority.

The repeated production definition/alias tables are replaced by one direct
callpoint check. Both dependency and class/instance substitution controls
reject before output creation. No compatibility wrapper, scheduler, new
artifact format or mathematical backend is added.

The pre-cut tree is retained under work key `p1r128-TDGtbD`, based on
`0d5891c5` plus the previously qualified uncommitted changes. The two runner
modules and two predecessor tests are removed only after their input,
projection, recovery and real A1 controls pass. The sole retained historical
JSON reference to a removed runner is the inactive rank-three level-two
overlay registration; it has no current executable consumer or activation.
Its bytes and producing-history binding are preserved, not reminted. Old
byte-bound result/recovery documents require their matching implementation;
the new runner is not an old-module API compatibility claim.

| Control | Pre-cut | Shared owner |
| --- | --- | --- |
| Both synthetic scientific projections | fixed 79,671 / 125,710 bytes | exactly the same fixed hashes |
| Complete N cohorts and R4_005 target | four / ten records | byte-identical combined input |
| Whole-ring interruption/recovery controls | PASS, 6.60 s | PASS, 6.68 s |
| Actual R4_005 A1 N/F/R | 30 / 335 / 23 | ordinary exact verification, independent C6 and exact SP2 PASS |
| A1 focused complete control | PASS, 60.98 s | PASS, 62.62 s |

The shared synthetic suite passes in 13.79 s; manifest controls also pass.
Synthetic projections are not complete generic R3/R4 algebra runs. The real
A1 control does not prove generic R4 enumeration or LLM yield. No speedup is
claimed by this control/glue contraction.

The first development gate correctly rejected the unclassified new
`--rank` CLI option after the focused controls had passed. The selector is
now registered under the existing finite-target diagnostic scope, with its
complete two-profile denominator and unsupported-rank checks. No gate was
removed or weakened; the failed transcript is retained. The final frozen
development gate passes in 223.10 s, peak RSS 2,912,681,984 bytes, zero swaps
and exit zero. Its exact source and the classified registry match the main
worktree. The computation and its one read-only watcher are terminal.

Portable evidence bindings:

- pre-cut rank-three / rank-four logs:
  `c5ea66c1ed2b5e469008174c9a64f459778594505b42e414d9ce57246063c76b` /
  `da82da9df1b687b4961cc89b0e68a002f9001d413cd45b973b3db759e13fa999`;
- pre-cut recovery / configured A1:
  `1ea316c96a9f8951d129fab801b971e32170d04bfed4207b876ef7579f8e9e37` /
  `9ebbc3c417c26143e4752f85827c368524f5a1229ab4e21cc297499db726e1fe`;
- byte-identical complete-cohort/A1-target JSON:
  `6d0728bb7d94957fb87de4646290bf7c55c93adbfca58888fcebee0bcbf8f064`;
- shared-owner focused controls plus the first, rejected gate:
  `cd2ac672650aa77c32542d04c80f9433dd7b9cf67e1ab9dc2cccd37e8ff97fcf`;
- CSV-path-ordered executable source listing:
  `a10fd14a42bb8d28c4418d464f7d7503c58ecb920a1fc6233300b35c10d4413a`.
- final development gate:
  `e294dc3479e7d36b3716d898f381517bd6ad8ca7c282a2c7dcb8cf56aa216e22`;
- maintained boundary-registry bytes:
  `dad1e2d291344ac8cd52d27d920a178fe5892a0d2a24ea951cf831160ebc02a0`.

The tree contracts from 635 sources / 264,265 lines to 632 / 261,866,
a net reduction of three sources and 2,399 lines. The live core remains
66 sources / 18,004 lines; claim-scoped source is 566 / 243,862.
Neither physical contraction ceiling is met. Next scientific work returns to
the measured Z14 prefix-side memory boundary, while further repository cuts
continue to require complete-consumer audits independent of R4/Z14 completion.

## Coefficient-field reuse and prefix memory

Work key `p1a-prefix-memory-BmNOn4` binds the unchanged 7,032-byte input
(`6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`),
Julia 1.12.6, Nemo 0.56.1, FLINT 3.6.0 and one Julia thread. Both diagnostics
rebuild the complete 224-unitary/784-orthogonality/one-range prefix from zero
and stop before covariance. Neither replays the public 239 source equations,
emits F nor creates resume state.

Baseline executable listing:
`a10fd14a42bb8d28c4418d464f7d7503c58ecb920a1fc6233300b35c10d4413a`.
Candidate listing:
`166ca127898f8005cf9854d80b6e8fc914d1d528ccd4d055e41aef6ab001e8a8`.
Only the existing `Solve.jl` relative-field constructor and `gate_test.jl`
change. Their hashes are respectively
`5b09949df7c3ec83619ed637fafbdfc7305ce165d1124f21379225969b054004`
and `7f0ec2bf4a4e9394c4d226675145db3e16eaea1d64d40391cd8dbfc6d7938110`.
No canonical verifier, source equation or Cuntz operation is replaced.

### Exact argument and controls

Conjugate inputs can have the same exact minimal polynomial. Its factorization
over a fixed field does not depend on the requested embedded root. The existing
constructor therefore retains one exact factorization per polynomial only
within that call and unchanged field. Every field extension clears the table.
Every input still receives its own certified factor/root selection, coordinate
transport and final exact embedding replay. There is no persistent cache,
cross-field reuse, validation bypass or new backend contract.

Four frozen pre/post controls have identical complete field descriptors and all
power-basis coordinates. A degree-six-to-degree-twelve control reduces native
calls from six to three while retaining all six embedded selections and
rejecting stale cross-field reuse. Wrong-polynomial, input-mutation and failed-
observer controls pass. The native gate passes in 42.11 seconds, peak RSS
2,026,438,656 bytes, zero swaps. The exact context-observer preflight also
passes complete Z3 88/88, 36 covariance relations, the deliberate 54/88
failure and observer failures.

### Complete prefix observation

| Measurement | Original | Field-local factorization reuse |
| --- | ---: | ---: |
| complete returned relations | 1,009 | 1,009 |
| field construction | about 394.29 s | 77.57 s |
| whole-process wall time | 1,232.25 s | 915.71 s |
| peak RSS | 12,090,327,040 bytes | 7,497,023,488 bytes |
| swaps | 0 | 0 |
| original 9,703,620,608-byte gate | fail | pass |

Peak RSS is about 38.0% lower and wall time about 25.7% lower on this fixed
comparison, not a full-F or category-throughput prediction. The diagnostics
exit zero because their measurement is complete; the baseline explicitly
reports failure of its original RSS gate. No historical failed gate changes.

Baseline landmarks are approximately 2.01 GB after decode, 5.97 GB after the
base field, 6.80 GB at derived replay, 8.69 GB after orthogonality and 12.04 GB
after range interning. Observed diagonal scalar reductions add no material RSS
relative to their preceding multiplication. The range retains only 60 distinct
nonzero values; the cost is not their final size alone. Allocator history also
changes: candidate range interning increases RSS from about 6.86 to 7.46 GB.
Do not attribute the entire improvement to a single retained container or claim
a proven leak. Logged `Base.gc_live_bytes()` is not a native/RSS measurement
and is not used to infer live native-object size.

Transcript hashes:

- baseline prefix: `de56e1cff08142482d67103335f97b53bca2d1245f5e445c70b40726231feca4`;
- candidate prefix: `1e1de4b02464988adbd6fdc174d6cd24a371c91346943fd4ea0b7169d066e291`;
- baseline small fields: `671534c905b502fdcb38e157ae072020832841d401fd32daca105044a0aaa9f4`;
- candidate small fields: `68ff923970e2399f45c32f95fb0d6e1c9b6f79668ebfc9267168ffc23bdb3834`;
- native gate: `fde850e8eedd00e33a527c594cf844a728eaa468e1347813196afe8f41174baf`.

### Alternatives not promoted

A quotient-first scalar comparison agrees on all 2,187 signed binary-tree
controls, 324 graded/off-diagonal cases and both Z3 orientations' 72 rho
products. Target landmarks do not locate the memory problem in final scalar
reduction, so this replacement does not enter main. Its first script stopped
on a Julia local-variable error after the tree controls; failed and corrected
complete logs remain distinct.

A distributive candidate groups common left factors inside each range
signature. Complete target shape accounting gives 75,409 entries in 6,493
signatures and at most 68,946 grouped products, only about 8.6% fewer. This
shape probe evaluates no target field arithmetic. Its 486 small signature
controls and complete two-orientation Cuntz test pass in 59.15 s, preserving
both canonical Z3 byte strings and all 5,346 pentagons per orientation.
Without measured target benefit, the extra implementation/tests are removed
from main, while frozen `candidate-factored` remains external diagnostic
evidence. Shape log:
`f082a6d59d5f4b537eb8cb9976b893a81b0d0063488f85a0d6c7fb821f0ca75a`;
Cuntz log:
`c6aaf4694ade0bc7858cccc4545d1216d6722f5c74817271c3e9bd974ac322e1`.

Main gains only 16 implementation and 39 existing-test lines, with no new
source: 632 sources / 261,921 physical lines. Live core remains 66 / 18,004;
P1-R contraction remains open. This count is the qualified field-reuse
increment, before the subsequent public-consumer integration.

The same frozen source passes its development gate in 224.49 seconds,
peak RSS 2,864,496,640 bytes, zero swaps. Transcript SHA-256:
`17132e69b85512056c04cb0a817766baa519ed157ae7134134ccf00d5c0b6293`.
Its from-zero complete-context trial then returns all 1,793 relations,
including 392 + 392 covariance relations and all 4,508 non-counting inner
observations. Original prefix/covariance/combined time and RSS gates all pass:

- prefix core: 719.782039125 seconds against 1,317.651463700;
- covariance: 385.262184708 seconds against 900;
- combined core: 1,105.267193083 seconds against 2,217.651463700;
- peak RSS: 7,828,357,120 bytes against 9,703,620,608;
- whole process: 1,286.35 seconds, zero swaps and exit zero.

The trial emits `EXACT_CONTEXT_QUALIFIED`; its transcript SHA-256 is
`a1729ef7447309e8c8e106bbfb797a194f14b19794f8c1067b745049106004bf`.
Post-exit executable-source and Project/Manifest hashes are unchanged.
The worker is terminal and its one read-only watcher is closed. The trial
does not replay the public 239 source equations, construct F, verify a category
or persist a resume unit. Complete F, qualified matrix verification,
identity/equivalence and retention remain separate P2 prerequisites.

## Public coefficient-image integration controls

The existing artifact constructor gains an opt-in relative-field representation;
its default QQBar route and once-per-call complete source-equation replay remain
unchanged. The Cuntz owner prepares and exactly replays paired original/derived
coefficients; the existing artifact consumer builds the field through Solve.
No second compiler, schema or persistent arithmetic state is introduced.
Native field progress is translated into the existing constructor event shape.

The first frozen controls in work key `p1a-public-7FQd8a` compare every returned
category field, including complete N/F, for Z1 and both Z3 orientations.
All 106 assertions pass, including complete source/context counts, input-byte
preservation, unsupported representation, malformed input and failed observers.
Whole-process time is 65.84 seconds, peak RSS 2,754,691,072 bytes, zero swaps.
Transcript SHA-256:
`2021ef402b97d6b8666c3bc127ccab823761d76a2f3b25d7ee29cc5ce8913b41`.
Additional wrong-coordinate, wrong-embedding and inconsistent-zero controls
are in the strengthened candidate. Its source listing is
`e69c470394f8f86ff8de4755d51a802591d8f388149de10bccc5937a24e72616`
under work key `p1a-public-qualified-UhOlVU`; focused controls and G1 run there.
These small controls are not target-Z14 cost or complete-category qualification.

The strengthened public-integration source completes all 110 assertions in
63.53 seconds (RSS 2,756,984,832), complete Cuntz controls in 57.40 seconds
(RSS 1,392,017,408) and G1 in 208.97 seconds (RSS 2,878,701,568), all with
zero swaps and exit zero. Both existing Z3 exact byte hashes and all 5,346
pentagons per orientation remain unchanged. Post-exit executable hashes match
the frozen source. Combined transcript SHA-256:
`5816260a7d870c2037e601a9758180252cfc7743e5e4ec21cf43d2a950e108e7`.

## Sparse largest-block implementation qualification

The same Cuntz owner retains the already constructed rho-S prefixes and
cancels only `U_g* U_g`, whose unitarity was checked before rho construction.
For the largest block it checks that the entire left word family is
prefix-free and every right path lies in that span. Coordinates are still
the exact conjugated right-word coefficients; every left path is reconstructed
in the previously replayed coefficient field. All zero coordinates and
all path-work counters remain present. This does not replace the general
matrix verifier or create a second compiler.

Frozen source listing
`dd93536b273eca5c6f3afb4dc613859ef924bd3fc5d0c60b389173ac93fd14c7`
in work key `p1a-f-path-4ugaK7` passes all 110 public-artifact controls
(62.22 seconds, RSS 2,770,190,336) and complete Cuntz controls
(56.45 seconds, RSS 1,396,031,488). Wrong field images, overlapping left words
and incomplete right spans reject. Both complete Z3 byte hashes and matrix
pentagon counts remain unchanged. Logs respectively:
`a406d6707216fd338eba4f1ee334cddbf6a95a129a469b0f7b233d6b14512201`
and `8ea34c037d99d518400e87615bef891b559ff2a915064b8870cd558a2dc9d932`.

The exact target-probe preflight passes both complete Z3 block differentials
and reports a deliberate failure at exactly four of twelve rows. Frozen G1
then passes in 205.63 seconds, RSS 2,859,139,072, zero swaps. Combined log:
`40f00e853e0ad8c1b068f898c111c8b0d0e7ff6e84bc1285d68a050cc3477f99`.
The target trial subsequently starts with a 1,800-second operational budget
and 9,703,620,608-byte peak RSS ceiling. It must compare all 44,100 largest-
block coordinates and all 210 original/right sparse paths, then perform every
candidate path reconstruction. Its diagnostic decode is explicitly not public
239-equation replay, full context or complete F. Coordinate-only reference
timing and coordinate-plus-replay candidate timing are different propositions,
not a matched speedup ratio.

The full target block now passes. All 44,100 F coordinates equal the original
generic scalar-coordinate evaluation; all 210 original/sparse right paths and
all 210 exact field span replays agree, with 5,880 nonzero coordinates. Block
rows take 105.957852125 seconds; the coordinate-only reference takes
0.517343082 seconds and candidate coordinates plus complete span replay
105.331380249 seconds. These unequal propositions still supply no speedup
ratio. The whole process takes 959.025236 seconds, peak RSS 6,689,406,976 bytes,
zero swaps and exit zero, passing the fixed 1,800-second/9,703,620,608-byte
gate. Transcript SHA-256:
`b5314128e5bbdc434e3293db414c7b80923f76123cc70594bfe206a6917b3548`.
Frozen executable and dependency declarations are unchanged. Worker and
watcher ended. This remains a complete-block differential, not full N/F.

## Complete public construction launch

The existing generation driver exposes the constructor's `relative_field`
choice; its default QQBar path and atomic complete-spec writer are unchanged.
An actual CLI control compares full output bytes with the ordinary Z1
constructor, observes exactly one complete source replay and all serialization
units. Internal rho action now reports input monomials and examined Cartesian
word pairs through the existing inert progress callback; those operational
pairs are not additional scientific equations. Complete-term and observer
failure controls preserve the exact result.

Work key `p1a-complete-f-OPILiW` freezes source listing
`cae2c30cfc1d95e002b53b9488f93fa5989af002568760c826ad84cd6475a211`.
Before any real construction, all 117 artifact/CLI assertions pass in
101.00 seconds (RSS 2,676,326,400), complete Cuntz controls in 59.85 seconds
(RSS 1,400,438,784), and G1 in 213.23 seconds (RSS 2,769,600,512); all have
zero swaps. Qualification transcript:
`1d9c6861bcfd2490b498ba357c7aba7e0ab32cffa782dc57f5e09d592717bc00`.

The admitted public construction starts from the same fixed 7,032-byte exact
input and must replay all 239 source equations, 1,793 context relations,
57,738 F coordinates and 4,202 path reconstructions before atomically emitting
a complete fusion-only spec. Serialization accounts for 57,739 units. The
separate complete-endpoint cost question has a 10,800-second operational limit
and a 12-GiB peak-RSS/zero-swap acceptance gate. This does not change the older
optimization gate or consume partial compiler state. At this entry the real
run is active in one named tmux compute workflow with one read-only watcher;
qualified matrix verification, identity and retention remain unexecuted.

## Frozen-manifest consumer contraction (P1-R129)

The adjacent rank-three/rank-four manifest implementations and tests occupied
1,238 lines in four files. Their canonical frozen JSON contracts, not a
second pair of Python literal generators, already own the distinct execution
rules. The existing shared cohort runner now reopens those exact contracts
and derives every ordered record, hash, source binding and total from the
complete released L0 corpus. The rank-four extra SP2/recovery obligations
remain exact frozen inputs. No new wrapper, schema, scheduler or data file is
introduced, and retired unconsumed document-generation APIs are not retained
as compatibility claims.

The whole-consumer audit includes static/dynamic callers, source-bound JSON,
the R4_005 A1 proposal consumer and conservative whole-ring recovery. Every
pre/post JSON file is unchanged. The complete manifest and runner-input
projection agrees across all 44,627 bytes, not only hashes. The two old
manifest tests and old shared-runner control pass before the cut. Combined
post-cut controls cover every four/ten-record cohort, source-only execution,
source and path tampering, reminted omissions/reorderings, rank-four extra
obligations and callpoint mutation. They pass in 20.86 seconds. Whole-ring
resume passes in 6.67 seconds; the actual complete A1 ordinary/C6/SP2 consumer
passes in 63.14 seconds. Neither is a new generic R4 completion result.

Work key `p1r129-OjCyBm` retains exact pre-cut and candidate source. Listing
digests are `dd93536b273eca5c6f3afb4dc613859ef924bd3fc5d0c60b389173ac93fd14c7`
and `dcdbdcc57af0a22d477e09e1d68b67a33c28e63f66bc07f17e4b83427830deab`.
The cut changes 632/262,295 executable sources/lines to 628/261,271: net
four files and 1,024 lines removed. Later scientific CLI/observation changes
are not charged to that contraction measurement. No Julia kernel changed in
this Python control cut. The implementation binding preserves its six-file
contract using the newly owned manifest schema and actual released-L0 reader
in place of the two retired duplicate modules; no schema cardinality was
relaxed. An old partial attempt cannot borrow that changed binding, while
completed databases remain untouched.

Initial controls exposed an incorrect launcher project root, a test assuming
canonical physical formatting for a historical JSON file, the actual
six-file binding obligation and a stale test-only module alias. Each failed
run remains recorded; the correct fixes preserve original input bytes and
scientific assertions. Final frozen G1 passes in 215.97 seconds, peak RSS
2,837,037,056 bytes, zero swaps and exit zero. The worker and watcher ended.
Transcript digests:

- baseline: `a4188e6dd589b096a6bed8a9303878919ec02a576440d08887296052a162bb24`;
- combined manifest/runner controls: `0653ff5bf74a26c149e7b3de4655969505ebc21783e7ef2434c69620f497eb05`;
- final resume/A1/G1 qualification: `54c998c03311bf3d2f371effd93575f450c535f83a63f9b7aed28a346635d624`.

P1-R125 through P1-R129 remain qualified but uncommitted. The checkout remains
well above its physical maintainability ceilings. Protected realization work,
released scientific data, historical evidence and local authentication are
unchanged; no publication or P2 milestone is inferred from this cut.

## General matrix contraction and internal invertibility observation

The existing `Verify.jl` matrix pentagon now computes the first two factors'
exact contraction once per fixed input row and reuses it across output
coordinates. The third factor contributes only its exact nonzero support.
Zero prefixes and factors are skipped, but every external pentagon predicate
is still visited in its original order; no equation is sampled or removed.
The small prefix table is discarded per input row. This is exact distributivity
over the same QQBar values, not a numerical approximation or a new verifier.

The existing large-block isometry certificate also exposes exact row-pair
coordinates, with denominator d(d+1)/2, through the existing noncounting,
wall-throttled observer. Failure of observation does not alter a verdict.
Failure of the sufficient isometry certificate retains the exact determinant
fallback; row-pair progress is not a proof of invertibility by itself.

Work key `p1a-matrix-sparse-E36A4x` retains complete pre-cut and candidate
sources. Candidate listing:
`94e09da8bc29ca7213460f7fcebd58ab99c457292ad4ee8e762aade15c852a86`.
An external differential records every LHS, RHS and external coordinate from
the actual old/new loop bodies on zero, sparse, dense and phase-valued inputs
at orders one through three. All 25,072 equations agree exactly, including
inputs that would fail an ordinary verifier early. This differential is not
itself a category acceptance test. Complete native controls separately cover
both Z3 orientations (5,346 pentagons each), Rep(A4) (1,846 pentagons and 356
hexagons), Rep(Aff1(F5)), observer failures and the real object executor.
Focused transcript:
`736ffa5e8ccb2f0942ea97c3da761f01acf870e57c1ae8f1dfe09a3564fc9950`.

Three warmed alternating complete-verifier runs preserve the same input
bytes, exact outcomes and counters. Median Z3 primary time changes from
8.28885 to 7.70473 seconds; conjugate from 8.26623 to 7.58812 seconds.
Rep(A4) is approximately 0.01050 versus 0.00944 seconds; Rep(Aff1(F5)) is
approximately 0.09556 versus 0.07169 seconds across all 8,317 pentagons.
These small-case measurements are not Z14 speedup estimates. The whole cost
experiment takes 162.32 seconds, peak RSS 1,338,540,032 bytes, zero swaps.
Final G1 passes in 214.99 seconds, RSS 2,944,598,016 bytes, zero swaps;
transcript `741d7a3707c9c2d545a8214c7f9a5e72eabc705886ef222b1c09444203e26c64`.
Worker and watcher are terminal. Real Z14 verification remains open.

## Exact source orbit and completed-receipt consumer

The existing Corollary-5 kernel now returns the full canonical cyclic orbit
of the exact c/pairing/a/b tuple after complete source validation. It uses
all units modulo the group order and compares canonical tuple bytes, not only
their indexing digest. Source-origin metadata is excluded from mathematical
identity. A discovered order-one bare-return bug in pairing comparison is
fixed and covered by a complete trivial-group pair control. Pullbacks and
renamed origins agree, the two Z3 conjugate classes differ, and malformed
input and failed observers retain their intended outcomes. Pairing arithmetic
uses exact unbounded integers before reduction.

This applies to the cyclic n'=n C*-source profile of
[Evans--Gannon Corollary 5](https://arxiv.org/html/1208.1500v1), not arbitrary
nonunitary fusion categories. The source orbit alone binds neither a compiled
F presentation nor a positive matrix-verification receipt. A complete parent-F
join remains required before treating its key as a category identity.

The existing Python closed-object executor now owns `verify` and `reopen`
commands as well as its existing in-process execution boundary. It persists
the complete receipt artifact closure using the existing artifact references
and exact file primitives: artifacts first, existing `RECEIPT.json` last.
No new schema, manifest, checkpoint or resume framework is introduced.
Reopening reconstructs the recorded kernel/receipt/implementation joins from
their bound bytes, rejects missing or extra artifacts and contradictory
outcomes, and does not compare them with current code or rerun algebra.
Completed proof bytes remain outside attempt-resume policy.

The orphaned `cyclic_near_group_cuntz_category_replay.jl` launcher is removed.
Static callers and source-bound records were checked; the inventory and its
own usage string were the only references. Its frozen pre-cut implementation
and a positive complete matrix-indexed Z3 control remain in work key
`p1r130-qNLuDC`. The Python consumer verifies those same bytes with the same
native mathematics. This is a control/evidence cutover, not a Julia kernel
migration. Required retention functionality adds net lines, so the work-key
name does not establish a material P1-R130 contraction.

The final frozen listing, matching all 627 current executable sources, is
`a6eb5365766db9a1e4d82e1640b476129d90378ca01a37d36e1d59cc6ea97dbe`.
Controls cover complete scalar and genuine multiplicity-two Rep(A4) CLI
execution, all 1,846 matrix pentagons, negative input retained as INPUT_INVALID,
every leaf's truncation, extra files, symlinks, interrupted root-last
publication, contradictory reminted receipts and reopening while current
kernel/implementation functions are deliberately unavailable. The pre/post
matrix-indexed Z3 result is positive; retained/reopened receipt identity is
`verification-receipt-sha256-25e2cc7fe14d8dbf4d8f98ad2413ca63001d65fd4a987268ac6f2ce0ae1de3df`.
Final orbit controls take 15.46 seconds. G1 passes in 214.94 seconds, peak RSS
2,929,590,272 bytes, zero swaps. Final qualification transcript:
`1c85508447daadb784ee6d92588c2c7de3c6026fc4282b71548b117e77f0bb1a`.
The qualified tree is 627 sources / 261,685 lines, with its live 66 / 18,004
unchanged. The control worker and watcher have ended.

The real source-orbit qualification in `p1a-source-orbit-FEeCXT` passes on
that final frozen source. It starts from the same 7,032-byte fixed exact input,
replays all 239 source equations afresh and enumerates all six cyclic
automorphisms. The orbit has six distinct tuple presentations. The whole run
takes 3,589.386544 seconds, peak RSS 1,004,044,288 bytes, zero swaps and exit
zero, within its unchanged 4,500-second / 3-GiB gates. Worker and watcher have
ended. Transcript `ac3d2ef6b3bc74e2fe02e9019f4d845d304a2eea024f68beff0f0179c2987842`;
output `1a563abf32ac2de3d703674413ea595ad4bd1147e9758d20dc65485efdbd012f`;
canonical tuple index `2e540d91f72081488b69ebc4fb4a21f40002e2143123839898198beb8913f317`.
The whole canonical tuple, not only its index, is retained. This terminal
source tuple cannot replace complete F construction, qualified category
verification, the parent-F join or P2.

## Complete parent-F audit controls and pending target verifier

Work key `p1a-complete-verify-FESTRi` freezes the same qualified final source.
Its target verifier has not started at this entry. Admission requires the
complete public constructor's successful scientific child, unchanged qualification
transcript/source/dependencies, exact source/generation/spec joins and full
239/57,738/0 N/F/R accounting. The finite complete-verifier cost question has
a 21,600-second whole-process operational budget, 12-GiB peak-RSS acceptance
gate and zero swaps. This is a first target cost measurement, not a claimed
speedup or a new optimization ceiling. Timeout applies to the newly created
process group, including the native child. A deliberately SIGTERM-ignoring
descendant test confirms it cannot survive the outer timeout. No persistent
supervisor or additional waiting worker is introduced.

The fixed-run audit resolver joins the same exact source bytes to the actual
qualified construction output, positive complete verifier receipt and complete
C*-source orbit. It also recomputes all finite canonical tuple permutations
in Python and requires equality of whole canonical bytes. It does not claim
an independent algebraic source checker, a general matrix GL quotient or a new
proof schema. It is a bounded experiment transcript resolver for selected
producing executions, not an admission API accepting arbitrary generation
reports from a proposer. The existing constructor, source theorem kernel,
qualified category verifier and receipt writer remain the scientific owners.

Complete primary and conjugate Z3 controls run the actual public artifact
constructor and actual Python general verifier, retain/reopen both results,
and produce distinct exact source identities. All 24 altered-source,
truncated-orbit, false-completion, reminted-canonical-tuple and negative-receipt
joins reject. Controls finish in 105.74 seconds, peak RSS 1,885,650,944 bytes,
zero swaps and exit zero. Worker and watcher have ended. Transcript:
`4e9734178954a251330d4fa4d9b1fa3db9f37550310e4e76ab10507e40476492`.
Initial complete-control experiment code bindings:

- bounded target launcher: `95482dbef284dd54c1ea2161c6e609c64b375d5f7d684dd8faaf7aa003068310`;
- fixed-run complete audit resolver: `3ca21c6148bd55d14c9679c94a0678e59a20f71df794405bf5ed2fa55a4c2c78`;
- Python complete/mutation controls: `4f7a030bcc28b420db7c5803e21743a3025a580d1ae805c1e7a92e013ab6a661`;
- native source/orbit controls: `dee01bde9ecae3c89725ddad37d40eb5010389d14d5aecff871aeb1bfc7961d6`.

Before target launch, the outer endpoint reader was refined to distinguish
mathematical completion from cost acceptance. It requires exactly one complete
child-exit-zero terminal and consistent measured cost fields. A producer's
RSS/swap rejection remains `performance_gate_passed=false`, but its complete
output may still undergo independent verification. Timeout, incomplete output,
scientific child failure and contradictory terminals remain rejected. All
original gates are unchanged, and partial state is not reused. Three complete
cost cases and twelve invalid/incomplete mutations pass; the process-group
timeout and complete scientific join bodies are unchanged from the qualified
version. The initial files remain in `pre-cost-boundary/`. Updated bindings:
launcher `e67843222c6d6fec79e5517f84ac177959900fe29969347b5ea60a100cd1737a`;
resolver `de216086ebb047c8adab926d905d9b5b8b5168d9dd5ceed5f81c89d341b3cb8d`.
This boundary does not turn a rejected performance experiment into a pass.

The target complete audit remains unwritten until every actual stage returns.
A source-orbit result alone still supplies no Z14 category or P2 milestone.

The local P2 proposer will reuse the already public `run_local_contract`
boundary. Its current empty-workspace, read-only, ephemeral, no-user-config
invocation and strict observed-zero-tool rule were reviewed against
[official non-interactive Codex documentation](https://developers.openai.com/codex/noninteractive/).
Only the local command list and a version probe were read; no authentication
bytes, model request, new provider implementation or remaining proposal slot
were consumed during this review. Machine-specific command preference remains
in ignored local configuration.

## Cyclic generating-operator reduction

The complete public construction exposed a further F-stage bottleneck after
all source and context checks had returned: expanding rho(U_g) in QQBar.
The original-budget worker is retained unchanged as a baseline. This is not
a source-equation or largest-F-block failure.

Write p(g,w)=a(g) conjugate(pairing(g,w)). The candidate finite Cuntz operator
W_g is the sum of S_(h-g) S_h* over h and p(g,w) T_(w+g) U_g T_w* over w.
It acts on every generator by W_g S_h=S_(h-g) and
W_g T_w=p(g,w) T_(w+g) U_g. The complete context already checks the U group
law and the unital *-homomorphism rho. W_0=1 and all n-squared phase
recurrences p(h+1,w)=p(h,w)p(1,w+h) therefore give W_1 W_h=W_(h+1).
Checking the entire operator W_1=rho(U_1) then implies every W_g=rho(U_g).
No F coordinate, span replay or external verifier equation is omitted.

The fixed target diagnostic in `p1a-rho-unitary-GqqOzL` checks the full
generating identity using the existing certified coefficient image and exact
grouped Cuntz quotient reduction. Its 29 products produce 499,814 matched
contributions, 32,453 operand pairs and 6,997 signatures. After exact field
evaluation, 239,134 nonzero word keys collapse to zero in three complete
quotient rounds. The identity reduction takes 46.648623375 seconds; all 196
phase recurrences also pass. Full process including coefficient preparation:
936.177980 seconds, peak RSS 5,569,609,728 bytes, zero swaps and exit zero,
within the fixed 1,800-second / 12-GiB gates. It does not replay the 239 source
equations or the full context and does not produce a category. Transcript:
`0c954fcb5a1bc21555c5d391baae6de096e71254431bec7a43b846b427bb1378`.

The existing Cuntz owner uses the shorter operators only after the complete
context and a new counted n-squared-plus-two premise stage. The original
QQBar path remains the complete small-output differential. There is no new
algebra engine, compiler owner, configurable shortcut or persisted cache.
On both Z3 orientations, all six complete expanded operators and all S/T
actions agree. Wrong generating operators and broken non-generator phase
recurrences reject; failed observers do not affect the complete result.
Z1 and both Z3 whole N/F outputs remain unchanged. The actual Z3 CLI exercises
the new stage and emits byte-identical complete output.

Work key `p1a-cyclic-generator-M3vaU7` retains the first failed qualification:
a test-only all-underscore keyword callback failed Julia lowering before any
mathematical test. After that local syntax correction, `candidate-final`
passes 62 generator assertions and 121 artifact/CLI assertions in 121.39
seconds, peak RSS 2,283,372,544 bytes. Original Cuntz controls pass in 58.37
seconds. G1 passes in 216.81 seconds, RSS 2,959,163,392 bytes. All report zero
swaps. Final transcript:
`16bb9d74225feedb83af9ec0db34c7d9d4f78a649227bdaa21904ad713c4a128`.
All 627 sources match listing
`f92102b8810c27866a1c87a3e56237e613e177e0d3192a259e128ed673e02acd`.
The integrated implementation/tests add 165 lines; the tree is now
627 sources / 261,850 lines, live 66 / 18,004 unchanged. This scientific
increment is not a material repository contraction.

The optimized full public construction is active in
`p1a-complete-cyclic-WrUpxR`, using those frozen bytes and the same exact input,
10,800-second / 12-GiB / zero-swap full-endpoint limits. It still requires
239 source equations, 1,793 context relations, 57,738 F coordinates, 4,202
span replays and 57,739 serialization units, with 198 additional cyclic
premise checks. Only the unchanged original-budget baseline overlaps; memory
headroom was checked before launch. Neither process reuses partial state.

The prepared target verifier now binds this qualified constructor snapshot
and transcript. Its mathematical join and process-group timeout functions
are unchanged, and it rejects the still-incomplete target before launching.
The previous launcher is retained in `pre-cyclic-generator/`; current launcher
digest is `069a150f80fa14bb1272d23b20acf7341fa202a48b43a7ead59b03a864c3c2a2`.
The general verifier/source-orbit source remains the earlier qualified
`a6eb5365` tree; it independently checks the untrusted complete output.
Complete target N/F, positive verification, parent-F identity/retention and
the matched P2 trial remain open at this entry.

The original `p1a-complete-f-OPILiW` baseline subsequently reached its fixed
10,800-second deadline and exited 124. Whole elapsed time was 10,800.104457
seconds, peak RSS 12,180,029,440 bytes and zero swaps; memory passed but the
endpoint did not complete. All 239 source equations and 1,793 context
relations had returned. F remained at operation 11,596 of 61,940, expanding
rho(U_1); the last internal event was input term 13 of 28. No complete spec,
category result or resumable unit exists. All producing source/dependencies
were rechecked after exit. The worker and read-only watcher are terminal and
are not restarted. Log:
`21f1aa2ad4c434e53afa82bb26bc6cf4d4ea52496c71dea566629979e5df7aa8`.
The qualified cyclic-generator full construction continues separately.

## Complete F-only consumer consolidation

The pre-cut `p1r130-fusion-VDc6dK` baseline runs the actual Atlas-F identity
suite and its parent-progress control on immutable `f92102b8`. Both pass,
in 233.363065 and 13.491644 seconds, peak RSS 1,149,829,120 bytes and zero
swaps. Baseline log:
`dd368c5e0966f668c5aec996d6d65c21029553a20e71baea01516a9035f25794`.
The 54 historical JSON files referencing the old cluster are bound by
`dffdd69f28aded3b5b20997f08d3397e1bf641d2da5656dadbf954a8bd855dcd`;
they remain immutable, not current dispatch tables.

The existing Python/native complete-scalar owner now has an explicit F-only
profile. It reuses the same complete canonical-ring/Aut(N)/saturated-character
mathematics and returns the existing full F-level SP2 identity. Python checks
the exact N/F shape, full based ring, support-restricted saturated lattice and
envelope. This is not an independent reevaluation of supplied invariant
values: fresh computation still depends on the qualified exact kernel and
retained claims must bind its execution. Category coherence belongs to the
upstream verifier on the same complete bytes; empty R is not a braided claim.

On candidate listing
`b0b8f39bb410ea3f9b79077b3f583a56c77c90d7e63132b22aefb53a4016ebe1`,
eight complete cases pass the ordinary exact verifier, the new identity and
the old native driver, with entire SP2 documents byte-identical: rank one,
Z2, trivial/gauged/cocycle/relabeled Z3, rank-six zero support and noncommutative
Vec(S3). Full differential:
`2c9538816328e1f1512005d15e9d2797d800fe3574f50b5f25e17be2c855051c`.
Invalid F is rejected before identity, incomplete/matrix/extra-R inputs fail,
and wrong addresses/parents/support/lattice saturation fail. Native F-only
and braided phase order and observer-inert complete output also pass.

The differential takes 288.704857 seconds; independent C7 with primary-core
poison takes 203.458183 seconds, and the retained braided survivor test takes
51.138566 seconds. G1 passes in 215.449021 seconds with peak RSS
2,914,910,208 bytes, zero swaps. Qualification log:
`53299828ea0dcbd6099e00cb73003d9929deefeb216d9b38a709d7405de2e5b8`.
All surviving executable bytes and dependency files are bound before and after.

The old Atlas-F Python wrapper/test, Julia launcher and F-only parent-progress
wrapper test are then removed. Necessary C7 fixtures stay in the existing F
fixture test owner, while one focused complete-identity test replaces the old
wrapper tests. Static caller/include audit finds no surviving executable
reference to those four files. Net change: three fewer sources and 603 fewer
lines, resulting in 624 / 261,247; live-core 66 / 18,077. Final post-cut
qualification passes on listing
`6d738f18e999085767705c1e6da72120e7f927f868c4cdc0ec17f5a296bed991`.
Post-cut complete F-only controls take 177.103739 seconds, independent C7
203.182535 seconds and G1 215.602532 seconds. Peak RSS is 2,847,981,568 bytes,
zero swaps, exit zero; every current executable agrees with the frozen final
source and all 54 historical JSON bindings remain unchanged. Final log:
`0b7fb32f718afc6d7aa0b21c08a65360b519913b62efe3381b0867c48377848e`.
The worker and watcher have ended.
This is a measured whole-consumer Python/native ownership cut, not a rewrite
of the exact kernel, an independent-algorithm claim or completed repository
contraction.

## Paired phase/hybrid preflight

External work key `p2-phase-preflight-pCnPn3` composes the existing public
phase and real-linear refinement APIs without changing repository source.
Both routes receive the same completed coarse phase approximation and the
same fine precision, target and iteration/evaluation budgets. Recovering the
independent phase angles rematerializes the source constraints afresh; no
partial numerical state is retained as resume data. All source residuals
remain in each objective.

Fifteen controls pass in 59.269578 seconds, peak RSS 1,138,262,016 bytes and
zero swaps. Z3's two complete exact reconstructions agree and satisfy all 19
source equations. The fixed known Z14 numerical control reaches the same
1,500-bit target at 8,192-bit precision: phase fine refinement uses 391
residual evaluations / 27.830449 seconds; linear fine refinement uses 211 /
13.563689 seconds. The latter is a local preflight observation, not a
denominator-wide improvement, exact Z14 reconstruction or category result.
Log:
`61303c15881d844e3513c6962d929e711ee8620a7d0639b662abe8c07db13abb`.
No new search/model slots are opened and no P2 allocation is frozen before
the complete target cost/identity/retention boundary closes.

## P2 local proposal context qualification

An empty workspace and `--ignore-user-config` do not alone establish absent
global instructions or memories. Per-invocation limits now set the project
document budget to zero, disable memory use/generation, use the minimum
positive skill-catalog budget and disable plugins, hooks, agents and web
search. Strict configuration prevents silently accepting unsupported settings.
These are documented controls, not global edits or a new provider layer.
See the official [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
and [instruction discovery](https://developers.openai.com/codex/guides/agents-md/).

Work key `p2-context-e1v5qz` checks the installed CLI 0.153.3 without generating
a model response. `debug prompt-input` contains the synthetic project sentinel
in the control and excludes it in the selected configuration, with zero
catalogued skills. Three context items remain: generic developer instructions,
environment and the exact supplied user prompt. The diagnostic has no
`exec --ignore-user-config` flag and therefore explicitly blanks the additional
developer setting; it is not represented as an actual model execution or as
a complete record of hidden model instructions. The eventual real contract
still requires zero observed tool events.

Existing response, quota-before-generation-only fallback, failure, S1/S2 and
auth-environment controls pass. Full G1 takes 216.454666 seconds, peak RSS
2,944,335,872 bytes, zero swaps. All 624 source and dependency bindings remain
unchanged before/after; source listing
`13969d4f0b97f0db1424e7b87c8f02de5977af3bbdd8e83d9120a237dc116959`,
qualification log
`3807fc27b73a9a51a3f8f1431784894488ab294c2863ad2e72fc128e36952d00`.
No project authentication read/copy, model slot, global permission/configuration
change, or historical calibration relabeling occurs.

## Complete F return and exact serialization bottleneck

The cyclic-generator run `p1a-complete-cyclic-WrUpxR` returns all 239 source
equations, 1,793 context relations, 198 cyclic-unitary checks and 61,940 F/span
operations. The last stage takes 141.090583 seconds, then all-coordinate
serialization becomes the bottleneck. It ultimately times out at the original
10,800-second deadline: 10,800.101328 seconds, peak RSS 13,052,329,984 bytes,
zero swaps, scientific child/terminal exit 124. The original 12-GiB memory gate
also fails. Last observed serialization count is 12,202/57,739, not a final
completed count; no complete spec or generation record returns. Source and
dependencies remain unchanged; worker/watcher end. Log
`47bc0012d5d9a3e0f3e5efaf5e01b92d19f35a01b0ebaf71f2875a6b5bd11d66`.
This is not a complete category input or a mathematical obstruction.

A read-only stack sample finds algebraic real/imaginary-part construction
and polynomial factorization inside root sorting. The existing writer also
serializes equal coefficients repeatedly. Work `p2-serialization-f0E7DU`
qualifies complete Z3 byte/order comparisons with invocation-local encoding
reuse, but its 500-coordinate high-degree repetition control times out at
1,200.024187 seconds, RSS 1,174,339,584 bytes, zero swaps. The following gates
in that script do not run. This failed cost experiment is not relabeled as
a completed before/after comparison; log
`f2bb648ce06b24bd89ce9581520baef5a4f20b2f578ee5aab8f9c6478eee2ddf`.

The next increment uses the documented [Nemo exact part comparisons](https://nemocas.github.io/Nemo.jl/stable/algebraic/)
in place of materialized parts. [FLINT distinguishes those comparisons from
its different default root order](https://flintlib.org/doc/qqbar.html#comparisons);
the project continues to use its existing real/imaginary lexicographic order.
No numerical tolerance or selector is substituted.

Work `p2-invariant-encoding-9ULroG` compares every ordered root of all eight
nonrational target source polynomials and one degree-48 dimension-extension
polynomial. All 126 positions agree, and all 29 source values re-encode
identically. For the degree-48 control, old/new sorting takes 187.347009 /
0.003586 seconds; this is a local root-order cost, not full Z14 speedup.
The complete differential has 56 assertions and takes 204.556738 seconds.
Current Cuntz tests preserve both whole Z3 spec hashes and 5,346 pentagons
per orientation, plus every serialization observation. Artifact/operator
controls total 123 + 62; the new public authority-free encoder has an
identical function body to its predecessor, with a negative proving that
encoding invalid b never bypasses the loader's complete check.

Independent C7 takes 203.963965 seconds and G1 217.211100 seconds, with peak
RSS 2,966,814,720 bytes and zero swaps. All source/dependency/JSON bindings
remain unchanged. Source listing
`3f1775641fb066d9086d1ae3e4a065fb465d73adc24ee7230312eb9123b4bcd1`;
log `d17a3cf2c275659eab0e5fedad4d7983a5614b16f763aa356db589183f620d02`.
The corrected complete trial starts from zero in
`p1a-complete-root-order-J2WBk0`, under the unchanged three-hour/12-GiB/
zero-swap gates. The predecessor is neither hot-patched nor stopped early.
Two full computations fit the measured resource headroom; a third is not
admitted.

External paired evaluator `p2-paired-evaluator-rtovLS` then passes 15 small
controls, including both fine-route orders, unchanged shared coarse input,
two fully exact Z3 outputs, bounded misses and malformed requests. It uses
public numerical/encoding APIs and emits no persisted approximate iterate.
The final control takes 14.321936 seconds, RSS 1,054,441,472 bytes, zero swaps;
log `6b9f540c243a1f572e539ab0a34bd967e55a249cc6006eaa5b118c3bdaa0c335`.
Two earlier external-script parse failures are retained. No model or search
slot is opened by these controls.

The subsequent actual CLI control exposes an `Int`/exact-JSON `BigInt` input
boundary error before numerical execution. The external evaluator now validates
integer type/range, rejects booleans and converts only bounded algorithm options.
Eighteen controls include file-decoded input and both route orders. They pass in
14.692277 seconds, RSS 1,055,014,912 bytes, zero swaps; log
`21d1403b08968a8fbc2d8967c660cc48d12b29ed6591051d2579c312a1b1ccc8`.
An actual CLI request then returns both exact 19-equation Z3 reconstructions in
13.107497 seconds, cumulative child peak RSS 1,099,808,768 bytes, zero swaps.
Its canonical output is retained through the existing Python writer, without a
complete-category claim. Log
`f584c74cc748a44fdaf6663a705a5c3c2691d898d045c943d3e25e16aa60168f`;
evaluator `a4350045afb4c142ec43384582421b147f06a932b747f96fa6917cf8ac762ca8`.
The first malformed-input regression itself coerced two booleans to integers
in Julia's typed test containers; that failed test transcript is preserved and
the corrected cases retain their actual input types.

Prepared target verifier `p1a-complete-verify-root-wk4DGz` passes both complete
Z3 generation/ordinary-verification/source-identity joins, all 5,346 pentagons
per orientation and 24 contradictory-input rejections. Whole control cost is
100.11 seconds, peak RSS 1,896,398,848 bytes, zero swaps, terminal exit zero;
log `3077a8bd0d29dd3377885c6e36906059e6322154ffa0d017deb8f7c1ce86e01e`.
The new construction/verifier bind source `3f177564`, while the completed
source-orbit execution explicitly retains `a6eb5365`. Three complete endpoint
cases and twelve invalid-terminal cases pass the cost guard; the currently
incomplete target is rejected before spawning a verifier. Target verification
remains unlaunched. Driver bindings are
`0e537c326cf7e94e87c361ca05050118a7fbc2d7fe5a78e803b47f06940c9389`
(`run.py`) and
`d7b94c09ac8151d39306f0db1784d67a9f3424abc791a501927b16a503ace049`
(`complete_join.py`).

## Bounded source-equation arithmetic experiment

Work `p2-source-field-uADwSU` compares existing relative-number-field arithmetic
against the ordinary QQBar source residuals. It changes no repository source.
All 76 full residual values and coordinates agree for both Z3 conjugate
orientations, including a nonzero b perturbation in each. The fixed Z14 input
then rechecks the original base conditions, exactly replays every input and
conjugate coefficient image, and returns all 239 residuals as literal field
zero in 161.205054 seconds. This measures complete source-equation evaluation,
not category construction or target matrix verification.

The whole process takes 190.479932 seconds, peak RSS 3,453,501,440 bytes and
zero swaps. Its scientific child exits zero but the original 3-GiB memory gate
fails; the implementation is not promoted. Log
`c7b5d131153c9655db5c2b51ee57f021a6fec6b9c3f25a0a8b1f50a6a7f3adeb`;
experimental source
`ee83deb4abe7aaf1b28d0a6c3755482058e9cfc40e9bed1e8e83a49feb60c74f`.
A preceding preflight exits before launching Julia because the source copy was
not yet complete. That failure remains recorded; the actual run starts only
after the finished 624-source listing is checked, with source/dependencies
checked again at exit. No existing full compiler is interrupted or changed.

## Completed mathematical input equality, not partial resume

The external P2 composition compares the full canonical mathematical input:
family/profile/order/multiplicity/pairing parameter and every exact a/b/c
entry. All eight changed-field controls differ; an unknown additional field
rejects and scalar type is preserved. The paired exact Z3 outputs match this
input despite distinct proposal provenance, while a different valid Z3 b
tuple does not match. This helper grants no validity or category authority.

An actual changed-provenance Z3 control revalidates the source, reconstructs
the complete N/F and source orbit, obtains identical whole N/F bytes, reopens
the existing complete verifier receipt, and passes the same exact identity
join without another verifier call. Whole process: 34.083167 seconds, peak
RSS 1,888,976,896 bytes, zero swaps. Work
`p2-paired-evaluator-rtovLS/completed-input-control`, log
`6b1c3045b891028b37ccf1ff1b02a75ad6166cce916400e2c85059bca7bce3bc`.
Projection source
`8c6cb869528a2137dc447759484486ea8b690985843d01ba72bcae58d5b9375b`.
Existing source/complete data are unchanged. These are known-category controls,
not new search slots, numerical deduplication or permission to join different
source tuples before their complete parent-F construction.

## Complete N/F endpoint and recognition-only proposal boundary

The from-zero construction in `p1a-complete-root-order-J2WBk0` completes all
239 source equations, 1,793 context relations, 198 cyclic premises, 61,940
F/span operations and 57,739 serialization units. It emits 239 nonzero fusion
terms and all 57,738 F coordinates, with 4,202 span reconstructions, rank 15,
maximum multiplicity 14 and no R data. Whole cost is 4,919.568515 seconds,
peak RSS 12,723,437,568 bytes, zero swaps, child and terminal exit zero: all
original gates pass. Source checking takes 3,432.653649 seconds, context
967.380671 seconds, F/span work 141.123623 seconds and serialization
1.381433 seconds. This is the first complete target N/F endpoint, not yet
a positive category claim. Its qualified source remains `3f177564`.

Complete spec: 4,586,196 bytes,
`acf7097d669e76beab59b4a78b4a198f48a6934a9d9168d4678826314d82bad8`.
Generation metadata:
`b1049b64b753101bf12fb07ad37428094717815d5c8a4f1670f655c5fcce23e5`.
Complete log:
`9f962818cc6b26732a01956f8d0e58f1df7836023f8134b93ad992fd0d050eba`.
Source, dependencies and input are unchanged. The constructor and its watcher
are terminal. The prepared general verifier in `p1a-complete-verify-root-wk4DGz`
then starts on those exact complete bytes under its original six-hour/12-GiB/
zero-swap budget. Its terminal proof, cost and full identity join remain open
at this checkpoint. All 57,738 F literals decode in 3.876224 seconds with
359 distinct values; this is not pentagon verification progress.

The two-source main increment in `p2-recognition-boundary-3Gs1cq` moves the
existing recognition loop into public `recognize_b_approximation`. This returns
untrusted coordinates and recognition metadata only. Strict exactification
calls that same owner followed by unchanged full source validation. Both Z3
orientations retain all exact outputs; invalid recognized coordinates cannot
pass strict exactification. Observer ordering now distinguishes recognition
return from source-validation failure. Fixed Z14 recognition returns all
14 coordinates, 13 recognized, in 16.747212 seconds without replaying source
equations. Full seed regression takes 32.731893 seconds; G1 takes 216.310003
seconds, peak RSS 2,912,370,688 bytes, zero swaps. All source/dependency/old-JSON
bindings remain unchanged. Source listing
`d30e87a98a61b5885d063a80698bbe0dc4604ab05b56970b360cfb774c662c0e`;
qualification log
`d206fb2cbb2c7786306c882b5fe19abdf1f1b1b59f480e81e6aa0139238bb5a7`.
The main inventory is 624 sources / 261,346 lines, a net 36-line increment;
no new compiler, backend, evidence format or resume mechanism is introduced.

External evaluator `p2-recognition-pair-hzbOKD` completes both numerical fine
routes before recognition and uses the public untrusted encoder. Its 18
controls pass in 13.971074 seconds, peak RSS 1,057,456,128 bytes, zero swaps.
An actual file CLI passes in 12.281698 seconds and emits two
`UNTRUSTED_EXACT_COORDINATE_PROPOSAL` outcomes, each with zero source-equation
replays. Unknown candidates still enter the existing strict complete compiler;
direct equality to an already completed parent instead requires its whole
mathematical input and retained proof/identity chain. The control logs are
`d9a07a10871dbf914d39d80d6303a0f9f54ff8a46e120e9bec9297814d859d7d`
and `d55b391f8845fc79a5ce458f00c627f0fe0ace113286d0d6c9296fa88743057d`;
evaluator `ef8baf993db6f26cf09c83a3d25ef2593ccebfd930ad0d8c887c179666b2d0e6`.
The previous strict evaluator and all its completed controls remain unchanged.

Seven provider-capture controls retain accepted, malformed, tool-using,
timed-out, pre-generation quota, post-generation quota and unknown-failure
outcomes without changing the existing provider routing. Only explicit
pre-generation quota permits fallback. No model call occurs in these tests;
log `f43b150560eb1d8ad2c6eccc83710c4845120f7e3dca2cdb04bdc78b6132f78a`.
These preparations open no search allocation and make no category-yield claim.

The source-field experiment above has two terminal follow-ups, neither
promoted. A cold process returns all 239 target residuals in 178.834434 seconds,
whole cost 186.939694 seconds, RSS 3,344,629,760 bytes. Two phase-boundary garbage
collections return the same complete target in 175.296470 seconds, whole cost
183.155053 seconds, RSS 3,454,664,704 bytes. Both have zero swaps and successful
scientific children but fail the unchanged 3-GiB gate. Logs
`8de067dbe55c1856a079887b2d47db08692a294e3daa25848d17375bf3b8b5c9`
and `6931c128a573df8b9df4c20cb93b9d1add67d51270fc9ee85c1dca77d856f69a`.
Removing mixed controls or adding phase collection does not establish a
memory fix; no additional arithmetic backend is integrated.

## Complete Gram transport and shared matrix arithmetic

The complete-block experiment `p2-gram-field-FqAjZ0` compares all 312 exact
Gram residual values of two Z3 orientations and their nonzero perturbations.
It then embeds all 395 largest-block F values and conjugates into a degree-48 field,
replays every exact image, and finds all 22,155 target row-pair residuals zero.
Target time is 825.056944 seconds; whole time is 858.888411 seconds, peak RSS
5,343,526,912 bytes, zero swaps and child exit zero. The original 1,800-second/
6-GiB gates pass. This complete-block workload does not change the failed
3-GiB source-equation experiments' gates. No pentagon or category claim is
made by a Gram certificate alone.

The experiment source remains `3f177564`; the script, launcher and log are
respectively `ac4dbd1200d7b05e6745038f283e709f8f31c92d8a370a46060aaf744101bdbf`,
`aa1daf8ef3642daff00b1891cf952934e9247e9e23ef3f7fca10cb98c8e460d5` and
`cf174e264a2cfc7a471ae8d1723e1d7c3f63738abf67be6809a47084b6fcf70d`.
The original full QQBar verifier retains its source and six-hour budget.
At about 63 minutes it has reached only 60/22,155 largest-block row pairs;
this motivates changing arithmetic representation, not skipping equations.

The main candidate moves the existing 1,415-line exact field owner from
`Solve.jl` to `CoefficientFields.jl`. Static comparison preserves its
mathematics, with public names for the shared consumers and no predecessor
aliases. The general verifier checks a faithful field image of every original
F value and conjugate, then uses its unchanged whole pentagon loop. Its
former formal-literal Gram caches are retired. The resulting final candidate
has 625 sources / 261,102 lines, net 244 fewer lines than the qualified
recognition tree, with one additional ownership module.

In `p2-coefficient-matrix-507hAt`, the first freeze guard stops before any
scientific test because it incorrectly includes the changed operational task
checkpoint among immutable historical scientific JSON. The corrected guard
exempts only that checkpoint; every historical scientific JSON is unchanged.
The preliminary source passes 477 progress controls, every LHS/RHS value and
coordinate of 25,072 arbitrary pentagon predicates, and whole Z3/A4/Aff1F5
positive controls. The Aff1F7 positive returns all 457 associator blocks and
75,511 pentagons, then a test incorrectly requires an isometry certificate.
Its exact inclusion/projection bases are not orthonormal; the canonical
verifier correctly uses determinants and returns positive. This test failure
is retained, not promoted as a full qualification pass.

The final candidate makes the remaining shared factorization call public,
adds nonreal exact-embedding/observer-failure controls and corrects that test
expectation with a singular-row negative. Its frozen source is
`1db9bc5918c5770005e6a601db21a3e5636ea008ab393426cf3f12280fdb2786`.
The complete final regression is running at this checkpoint. No target
verifier replacement or new proposal allocation has yet been launched.

The subsequent full native controls pass: 25,072 exact LHS/RHS predicates,
457 associator blocks and 75,511 pentagons for nonorthonormal Aff1F7, a
31-dimensional singular-row negative, both complete Z3 presentations,
62 operator and 123 artifact controls, and independent C7. C7 takes
248.219806 seconds. The whole preliminary G1 then correctly stops because an
isolated executor payload omits the newly moved module. Its transcript is
`b7a6645b42760f1f042f2530adf41f55c9fbd2c80da1c63c6513f3e5c3fb1d82`;
it is not recorded as a successful whole gate.

The correction adds the shared source to twelve existing snapshot/fingerprint
owners. All 22 affected lists pass, followed by the real closed-object
scalar/matrix CLI and retention tests in 77.968968 seconds. The next G1 exposes
two stale boundary-registry ownership entries. Exactly seven source paths in
that maintained contract are moved from Solve to CoefficientFields; no scope,
threshold, scientific fixture or completed database changes. A disposable
single-command launcher also initially has a tuple-shape error before G1;
that diagnostic is retained and its corrected successor runs the gate.

The final G1 passes in 216.892961 seconds, peak RSS 3,072,245,760 bytes, zero
swaps. Its log is
`ef2e595f04e1d74934fe94076fd17c8587a6f50c1b29e413f422f961a59a4825`.
Source listing is
`bb8d4eeb834b0428f9a2927e3735d09a303f131545680a16f6e911cffdc433bf`;
the separately bound registry is
`534c4f4ad7a2295d6b6fa4942dfc7cb0c298539288c98ad0cc02c6e39b43651e`.
Every native source remains byte-identical to the completed native controls.
The final inventory is 625 sources / 261,119 lines, net 227 fewer lines than
the recognition tree. No predecessor alias or second arithmetic backend is
added. The qualified target verifier starts in `p2-complete-matrix-field-lUUuVC`
on the completed J2 N/F under an unchanged six-hour/12-GiB budget. The old
verifier remains under its original deadline; neither is a resumed partial
calculation. Complete target proof, identity join and P2 remain open here.

## Matched P2 endpoint and accounting controls

The external fixed trial in `p2-z14-matched-AwbAw2` consumes the qualified
`bb8d4eeb` source. Its paired evaluator retains both fine routes before exact
recognition; 18 controls pass in 14.042842 seconds. The two Z3 orientations
also return the same complete source-orbit mathematics and join to their
retained full-F/positive-verification parents. Their adapter has three
additional false authority fields; the initial overly strict whole-envelope
comparison is corrected without changing any mathematical output.

A cold conjugate control exercises the actual strict compiler, general
verifier, source orbit, complete join and retained reopen. Construction takes
42.066635 seconds with 2,270,265,344-byte peak RSS; verification 26.984949
seconds with 1,731,149,824 bytes; source orbit 9.013756 seconds with
910,868,480 bytes. All children exit zero with zero swaps. Two additional
whole-mathematical-input matches reopen complete retained parents without
claiming to have rebuilt them under changed proposal provenance. Actual
lookup costs and cold-reference costs remain distinct.

Two finite accounting controls retain all 16 paired route observations,
including duplicate positives, coarse misses and provider failures. They
check proposal-occurrence, fine-route and distinct-whole-tuple denominators
separately. The transcript is
`f8b975dfd4ba169a9fa0fe36c20d74f6cc99ff95eb5a7bf48c2c9e011ad3c803`.
A disposable control-root path issue is corrected before protocol freeze.
Timeout controls also cover ordinary and TERM-ignoring child groups; a
macOS zombie-only permission response is tolerated only after a process-table
check proves no live group member remains. No numerical or partial exact
state is recovered. All these controls use zero real model calls and open no
search slots. The final trial allocation still awaits full target verification
and measured complete-endpoint costs.

## Pentagon cost distribution and bounded quotient-arithmetic comparison

The qualified field verifier returns all 422 exact input images in 209.35
seconds and all 3,977 associator invertibility checks in 215.70 seconds. Its
first two complete-predicate observations are 3,017,190 at 903.59 seconds and
3,149,652 at 1,807.75 seconds of the pentagon phase. These counts are not wall
fractions. A separate integer fusion-path calculation reproduces the whole
13,371,512 denominator: 2,919,616 predicates have another outer coordinate,
617,400 have four rho inputs and an invertible output, and 9,834,496 belong
to the final four-rho/rho-output block. The last block alone is about 73.5
percent of predicates and has not yet been entered at this observation.

A read-only native sample places 160 of 167 main-thread observations inside
number-field multiplication and reduction. This selects a bounded arithmetic
question, not a reason to stop or hot-patch the full verifier. For a field
with defining polynomial `m`, its exact quotient map from rational polynomials
preserves sums and products. Thus lifting coefficients, computing the same
whole LHS and RHS, and reducing modulo `m` later preserves each exact value.
The existing faithful-input-image check remains necessary. No pentagon,
invertibility, completeness or rigidity condition is removed by this idea.

In `p2-delayed-pentagon-LJKKia`, all 25,072 arbitrary small-case LHS/RHS values,
coordinate positions and zero decisions agree. The corrected control takes
16.524774 seconds, peak RSS 1,611,153,408 bytes, zero swaps; transcript
`e47aabbede1c40d412c6ed08143c2f6a20691f586461de3acd5f219fcfb48640`.
The first script's polynomial-parent coercion error is retained separately.
The complete selected-block preflight compares 576 predicates and tolerates
deliberate observer failure without changing values: 16.561605 seconds,
RSS 1,652,572,160 bytes, zero swaps; transcript
`910c7f920cfd623579ed7200568feaaf584be8f3867d1f11a5076fdb2a71501f`.
Small timings are not a Z14 speedup claim.

One actual complete 44,100-predicate four-rho/output-g0 block comparison is
then admitted with a 2,400-second/12-GiB budget, its own output root, frozen
qualified source and one read-only watcher. Both algorithms use the same
faithfully embedded input and compare every full LHS/RHS value. Delayed-route
timing includes both final reductions. This is a finite diagnostic alongside
the two existing full verifiers; no canonical code or running source changes
and no proposal slot opens. Its terminal cost is still open at this entry.

That complete comparison subsequently returns every one of the 44,100
LHS/RHS value pairs equal. Immediate field arithmetic takes 305.777822
seconds; the version separately reducing both output values takes
346.761121 seconds. Whole process time is 1,512.955145 seconds, peak RSS
12,283,445,248 bytes, zero swaps, child exit zero: the original
2,400-second/12-GiB gates pass. Output and native transcript hashes are
`f6b10dea6da1558af26cb54b3c84c7bf67751bf2942fd53a3c27ecebaa8535b0`
and `035e10983247ffc01cb29bf9e81e27c75fa27128974cc025b591673a46d3cddf`.
Its worker and watcher end. This establishes exact full-value equality but
no speed improvement for that value-producing workload. No main code adopts it.

The next fixed comparison, `p2-pentagon-predicate-h25FVF`, separates this
extra assurance cost from the actual canonical-verifier question: whether
each complete LHS minus RHS is zero. It compares the same 44,100 predicates
using ordinary field arithmetic, one final residual reduction, and exact
reuse of products whose two operands belong to the supplied finite F-value
alphabet. The last method falls back to ordinary multiplication for all
other operands; it neither stores partial verifier state nor drops equations.
Its cache size is bounded by the square of the actual alphabet size, not a
scientific cutoff. Method-specific setup is included in each timing.

All three methods first agree on the complete 25,072 small-case LHS/RHS
values and positions, preserve their inputs, pass exact cached-product
checks and tolerate observer failure. This takes 17.159893 seconds with
1,633,271,808-byte peak RSS and zero swaps; transcript
`397a0db0cfc009f26c03ed553c856488b862e0f84f1525031242a76e9aa6c2a7`.
The actual predicate comparison starts from zero under its own 2,400-second/
12-GiB budget alongside the two unchanged full verifiers. This changes the
measured output from full value pairs to the ordinary complete predicate
result; it does not revise the preceding result, relax its gate or reuse
its partial arithmetic. All producing main source remains qualified `bb8d4eeb`.

The full three-method predicate comparison returns equal results for all
44,100 equations: ordinary field arithmetic takes 306.891761 seconds, one
residual reduction 363.494978 seconds, and finite original-F product reuse
232.793147 seconds. Whole cost is 1,762.024055 seconds, peak RSS
8,081,162,240 bytes, zero swaps and child exit zero; the original
2,400-second/12-GiB gates pass. Output and native-log hashes are
`1ee9d5b042732e2b90bf077ba0124ab10be9e01eefd6328daa5b5d203fa1d4ef`
and `3509faa1b21aba5ed3fc1bfea57451c60ae6bb1b2ae70813d03d02a762dac454`.
Delayed reduction is not adopted. The finite alphabet has 359 values, with
5,787 computed products and 274,717 hits, but 578,970 products fall outside
it. The roughly 24-percent block improvement is not a complete-verifier
speedup or resolution of the remaining cost. No new full verifier is launched
from this result, and the comparison's worker and watcher end.

That accounting selects one further complete-block comparison in
`p2-bounded-products-fKNXu8`. A direct-mapped 8,192-cell table covers products
of intermediate values as well as supplied values. Every hit requires exact
operand equality, allowing operand exchange only because the verified
coefficient domain is commutative. A hash collision merely causes ordinary
exact multiplication and replacement. Capacity limits storage, never the
equation denominator, input domain or exact fallback. Nothing persists
between verifier calls. The same full block, fresh faithful field image and
2,400-second/12-GiB budget are retained; there is one read-only watcher.

All 25,072 small complete LHS/RHS and coordinate comparisons pass, including
an intentionally single-cell table, reversed operands, intermediate operands,
exact retained-product checks, unchanged inputs and inert observer failures.
The control takes 20.276882 seconds, peak RSS 1,744,666,624 bytes and zero
swaps; transcript
`23e49f7acdbbd45028c9805c145fd96382c66dc4067998562c8664b07125ee79`.
Its real block cost remains open at launch. Both existing full verifiers and
main source remain unchanged. The full field run has entered the last large
block but its observed memory exceeds its original 12-GiB performance gate;
that does not relax the gate or convert incomplete work into a mathematical
verdict. Real P2 allocation and model generation remain unopened.

The bounded product comparison subsequently returns all 44,100 predicates
equal: ordinary arithmetic takes 308.737654 seconds and the 8,192-cell table
205.760748 seconds. It records 349,805 hits, 509,669 exact multiplications and
501,481 collision replacements; 8,188 cells are occupied at completion.
Whole time is 1,384.251043 seconds, peak RSS 10,363,371,520 bytes, zero swaps,
child exit zero. The original 2,400-second/12-GiB cost gates pass. Output and
native-log hashes are
`2e42c90b48150aa64f05069bbc8473c153d804b539a06b3fa68ba6293c2489b7`
and `b3423feab51986df89ed0d02aa2d4b50a0df9d67544d03cdeceb2bb925ac995a`.
This approximately 1.5-fold gain applies only to that complete block. The
worker and watcher end; there is no capacity sweep, main adoption or new
full-verifier launch from this result.

### Exact field-presentation comparison

The next question is whether the degree-48 field's chosen presentation makes
each exact multiplication unnecessarily expensive. This is a hypothesis, not
a diagnosis from degree or RSS alone. The finite comparison in
`p2-field-reduction-3UpWnf` measures defining-polynomial and input-coordinate
heights before and after Hecke's existing `simplify` operation. The installed
implementation returns a new field and an exact map from it to the original
field, using maximal-order and lattice reduction machinery; the public
[Hecke field documentation](https://docs.hecke.thofma.com/v0.39/manual/number_fields/fields)
states that interface. Canonical field identity is not requested or claimed.

The comparison first constructs the complete faithful coefficient image from
zero and measures ordinary arithmetic on all 44,100 selected-block predicates.
After simplification it checks the field degree, irreducibility, selected
root equation, inverse generator image and every original/conjugate input in
both the original field and its exact algebraic embedding. It then evaluates
the same whole block in the new field. Preparation, complete input replay
and contraction costs are reported separately and together. Native
simplification/order/lattice phases and exact input ordinals are observable;
there is no partial field-state reuse or new arithmetic framework.

All 25,072 small complete LHS/RHS and coordinate comparisons pass after exact
transport back to the original field, including unchanged inputs and inert
observer failures: 21.931458 seconds, peak RSS 1,765,949,440 bytes, zero swaps.
Control output and cost hashes are
`5518faddf47a307f978b16d5bb01eeed05e432a2e508116321ffb8f005b787db`
and `ed2d321f0a08887f9f0e0e9b1cdb79ac5b63a98d108e4df0b99826e50c893b01`.
The target runs from qualified `bb8d4eeb` source under its own unchanged
2,400-second/12-GiB/zero-swap budget, with one read-only watcher. Its terminal
result is open at this entry. Both full verifiers keep their original frozen
sources and six-hour deadlines. Main source and real P2 allocation remain
unchanged.

## Supplemental invertible-but-incoherent matrix control

Work key `p2-matrix-field-audit-6FFqmb` extends the complete Aff1F7 control on
unchanged qualified `bb8d4eeb` source. The complete positive checks all 75,511
pentagons. A zeroed row of its 31-dimensional largest associator is rejected
as singular before pentagons. A separate multiplication of that row by two
preserves every block's invertibility but is rejected by the pentagon phase.
The original source and complete input bytes are unchanged. Thus acceptance
is not merely an invertibility test.

All scientific assertions return positively, child exit zero, in 128.298125
seconds with zero swaps; transcript
`1f1305dd6db90cb0b3ed41dc396c3d8e796bc9cb219a1d50a45a7b187d8abdbe`.
Peak RSS is 3,407,298,560 bytes, exceeding this control's unchanged 3-GiB
gate. Its 240-second wall gate passes, but combined resource qualification
fails. The mathematical controls and cost failure are recorded separately;
neither a threshold relaxation nor a target-category result is inferred.
The short worker and its single read-only watcher have ended.

## Complete field-presentation result and minimal integration

The full field-presentation comparison returns every one of the same 44,100
predicates equal, with all 422 original/conjugate inputs replayed exactly.
Degree stays 48. The defining-polynomial height decreases from 28 to six
decimal digits and becomes integral monic; maximum input-coordinate height
decreases from 538 to 21 decimal digits. Original contraction takes
314.3135385 seconds. Exact simplification and complete transport/replay take
89.884416542 seconds, followed by 25.632959375 seconds of contraction:
115.517375917 seconds combined. These are full selected-block measurements,
not a whole-verifier estimate or category result.

Whole cost is 1,295.738933958 seconds, peak RSS 6,717,095,936 bytes, zero swaps,
child exit zero under the original 2,400-second/12-GiB gates. Output and native
transcript hashes are
`c7a5fd51e936921b4c0cb71d3f28f1889e51797b5480aa0845b9bfb975b70382`
and `93f9ee4e58ff80de55af645ae3210528bde23ac0ee141c5fac44d2d917ffa0cc`.
The worker and watcher end. The bounded product caches and delayed-reduction
candidates remain unadopted.

Candidate source `358e6f83` changes only the existing verifier coefficient-image
owner and its controls. It simplifies a nonintegral or nonmonic presentation
through the existing Hecke operation, checks unchanged degree and the new
irreducible polynomial/root, and transports and replays every input exactly.
The already required final input replay serves the new representation rather
than being duplicated. The full matrix-pentagon body remains byte-identical.
Native simplification progress goes to stderr, with prior verbosity restored;
there is no new module, arithmetic cache, partial resume or evidence format.
The 68 additional physical lines include scaled-input and observer controls.

Frozen qualification in `p2-reduced-field-qualification-RYQl77` passes the
initial observer/embedding controls in 30.712099 seconds and all 50,144 scaled
and unscaled full LHS/RHS comparisons in 67.182086 seconds. Complete Aff1F7
positive, singular-row negative and invertible-but-incoherent negative return
in 121.412469 seconds; complete Z3 returns in 69.423198 seconds. These pass
their declared qualification budgets. Artifact/CLI, independent C7 and G1
are still pending at this entry. Neither this pending qualification nor the
prepared next full-verifier directory is described as a completed target.

The P2 successor `p2-z14-reduced-matched-Od68Fo` preserves the preceding recipe
and points to that prepared complete parent; the old P2 preparation remains
unchanged. Eighteen paired-evaluator controls pass in 14.961209 seconds, peak
RSS 1,076,281,344 bytes, zero swaps; transcript
`cc8e5486bef32ba2325c3578000eafb423a5f3d9ad461f58864c992872fb0f04`.
Whole-input parent accounting, duplicate/miss/provider-failure denominators
and disposable freeze/tamper controls also pass. No actual protocol, final
allocation, accepted proposal or real model call exists yet. Full qualified
target verification, exact join and reopen still precede the real P2 trial.

That full qualification subsequently closes all nine stages on exact listing
`358e6f83d592ba4cae4ae1d086213f703be1bbd3f3c086a708d2289cfb3fe774`.
The actual complete-object CLI takes 82.500160 seconds, independent C7
260.007935 seconds, and G1 225.395560 seconds. G1 peak RSS is 3,278,749,696
bytes, zero swaps. Every stage returns child zero and passes its original
declared qualification budget; every source and historical JSON check passes
again after the final gate. The complete qualification transcript is
`2d1f370a0838b78e51c24fcac84866f0ea2e3929ddd3ebf72dad582ebc5b4621`.
The qualification worker and watcher end.

After verifying all nine cost/transcript pairs and equality of main,
qualification, target and P2 executable source copies, one fresh complete
verifier starts in `p2-complete-matrix-reduced-aw2UAh`. It consumes the existing
complete J2 N/F and checks the same 3,977 blocks and 13,371,512 pentagons under
its own 21,600-second/12-GiB/zero-swap budget. It has one read-only watcher,
replays all verification from zero and changes no running predecessor. The
two preceding full verifiers keep their original deadlines and sources.
The complete target result, parent-F/source-identity join and actual matched
P2 remain open at this launch entry; qualification is not their substitute.

### Pre-freeze identity and accounting review

The source-orbit scope agrees with the equivalence statement in
[Evans--Gannon, Corollary 5](https://arxiv.org/pdf/1208.1500v1), printed
pages 28--29: within the stated near-group C* domain with multiplicity equal
to group order, compare the same c and the entire pairing/a/b tuple under a
group automorphism. For the cyclic target this is the complete finite unit
group, not a general matrix-GL quotient. The existing native owner validates
all source equations before orbit enumeration; the Python join recomputes
the whole finite canonical tuple and binds the exact same source to complete
N/F construction and positive verification. A digest is only an index.
This read-only theorem review neither supplies proposal seeds nor changes
the frozen model prompt or deterministic recipes.

The prepared P2 recipe preserves eight occurrences per proposal method and
two fine routes per occurrence, with fixed alternating execution order.
Both fine routes finish before algebraic recognition. Complete mathematical
input equality can reopen an already closed parent; different input still
requires strict construction, full verification and a complete source orbit.
The existing cohort controls retain provider failures, numerical misses and
duplicates in all denominators. These are contract/qualification observations,
not results of the still-unopened real trial.

### Next contraction boundary, not an isolated deletion

The remaining rank-two pilot is not an unused leaf. The shared rank-three/
rank-four executor imports its scientific helpers and production callpoints;
whole-ring recovery consumes those callpoints transitively. The rank-two
cohort also includes rank one, unlike the single-rank frozen manifests of the
shared executor. A sound next cut must migrate that whole consumer boundary,
preserve each complete cohort and data contract, and compare ordered F/R
occurrences, archive reopening and singleton/batch SP2 results before removing
the predecessor. Static import counts alone cannot establish preservation.
No source is deleted in this review and no additional heavy worker is started.
The qualified P2 source remains unchanged while full verification runs.

### Complete reduced-field verification and retained parent

The full run in `p2-complete-matrix-reduced-aw2UAh` is now terminal positive
on listing `358e6f83`. It verifies the unchanged complete J2 input
`acf7097d669e76beab59b4a78b4a198f48a6934a9d9168d4678826314d82bad8`:
all 57,738 F literals decode, all 422 original/conjugate/zero/one images
replay, all 3,977 invertibility blocks pass, and all 13,371,512 pentagons pass.
Exact field simplification takes 72.10 seconds, image replay 16.38 seconds,
invertibility 4.90 seconds and pentagons 1,344.62 seconds. Whole process cost
is 2,105.726759209 seconds, peak RSS 6,306,119,680 bytes, zero swaps. The
unchanged 21,600-second/12-GiB gates pass, child and terminal exit zero.

The existing fixed-run join is both written and reopened. It binds the
complete 239-source-equation/N/F construction, the positive full proof, all
six source automorphisms, the exact canonical source tuple, qualification
closures and immutable producing source trees. This is a complete rank-15,
maximum-multiplicity-14 fusion category with no R data. It is not a novelty,
braiding, unrestricted GL equivalence, family census or release claim.

| Retained artifact | SHA256 |
| --- | --- |
| Full verification log | `0da154a55f9a02da66e81779ad20ddd0dfc92e71e9c9c9231f872728d3f74a35` |
| Verification summary | `77882764799fa75d79e868608a575f44a9ff1b5a7c1a29db0445f6f9eec2527c` |
| Reopened receipt | `21072a8420beb033b3e3a7c2b3c454b831f4a740bd7ae6b74ae8a9ff2efd054e` |
| Complete category audit | `d204351ccb3ffdd29b58fe42ed2b2521e2235034be294df8eeb1d079cb13e4c6` |

The receipt identifier is
`verification-receipt-sha256-493d398bd11e4062ecb5354f164012b1e4675e108c05eb75f91631636177c7b9`.
No partial compiler, proof or identity computation was resumed.

### Actual matched P2 and completed-response correction

After that full join/reopen, the real protocol in
`p2-z14-reduced-matched-Od68Fo` freezes listing `358e6f83`, registry
`534c4f4a`, eight proposals per method and two fine routes per proposal.
Protocol SHA256 is
`c78339979df721b0e0ab1910f8e200daa138125920cd524a4630484a6a207db8`.
The prompt and deterministic seeds are respectively
`52fd3ae915c74b543aa2897a16afff04c2b6fc0341fbf30dcd3e60b392295f78`
and `e63e8729e869ecff928cb22fd3d52214575f6cfb494c6c0699b47b7737375f14`.
The sole local model response completes before any refinement; no successful
seed, exact solution, tool access or other-arm feedback is provided to it.
The branch is a known-positive development choice, not held out, and model
pretraining knowledge is uncontrolled.

The provider returns a complete 881-byte response in 26.689857208 seconds,
child exit zero. The adapter incorrectly rejects a nonfatal error-item
warning about deliberately omitted skill descriptions as tool use. The
original failed provider terminal and original cohort are preserved. The
capture contains no observed tool event: its completed warning is followed by
the completed response and completed turn. Official
[Codex noninteractive documentation](https://developers.openai.com/codex/noninteractive)
describes the JSONL event surface; the precise warning exception is supported
by the actual frozen trace and the adversarial controls, not by assuming all
error events are harmless.

The existing proposer owns the correction. Its pure event checker accepts
only the exact pre-message skill-omission warning once, in an otherwise
complete zero-tool turn. Other errors, unknown items, actual tools, duplicate
or misplaced warnings, incomplete turns and changed final bytes still reject.
There is no new adapter module, provider generation, retry, credential access
or global configuration change. Production plus focused controls adds 68
lines across two existing sources.

Qualification in `p2-provider-warning-oH4v4q` uses listing
`d1196a5eae1bd6087a07e3a26b3b5bf353d3152049427b9448e379fabec6d562`.
Provider controls pass in 1.05 seconds, the full G1 in 230.994215750 seconds
with 3,317,923,840-byte RSS, and captured-response validation in 0.21 seconds;
all pass their original resource gates with zero swaps. Qualification log:
`890b13c2eb161d3bd51dc46fc3ac89233ebd6146dae334d192f2d71de559e8ec`.
The event capture hash is
`b142f6acd9dde7459d6fd97a8b73cb547256f251d0f1395e3261122e6b45dc58`;
both original final bytes and revalidated response have hash
`304b9bd00748a11d1f48b0ce311194d89e9484174f978084dfa6f449bebd0a22`.

The separate correction in `p2-model-response-qimvKL` evaluates exactly those
eight already generated proposals under the original mathematical source,
requests and budgets. It does not silently replace the failed original trial.
The original interleaved execution order is not preserved; no strict latency
comparison or model advantage is claimed. Numerical refinement is complete:
three deterministic and four model proposals return paired untrusted exact
proposals. Of the fourteen resulting routes, twelve have one byte-equal
whole mathematical input; the remaining model pair equals the closed fixed
parent. These are two exact-input groups, not yet two verified category
identities. The different deterministic input is undergoing fresh complete
construction; its eventual closed parent may serve exactly equal proposals,
but no in-flight work is reused.

Correction plan, complete refinement cohort and log hashes are respectively
`9780a6630317ecccf15d37494d275576ad4dd97fb55d1f800f18f0737ea9fa77`,
`c3af2c079b83df3bd2e2d14bc2539962a99f8b927eaa9102ce79681b5b9a3771`
and `9d8b29d7904df04a92f69bbf931562655365ba1772abbd5dadbfa355b79a7e40`.
All misses and duplicates retain their original allocation. Complete category
yield, whole canonical-tuple identities and separate actual/cold-reference
costs remain open at this entry.

### Terminal preceding full-verifier baselines

The legacy QQBar run in `p1a-complete-verify-root-wk4DGz` times out at its
unchanged 21,600-second budget without reaching pentagons. Its last internal
count is 304/22,155 largest-block row pairs. Child and terminal exit 124,
no residual native worker remains, and no complete proof exists. Log:
`4babf62269837a56e70a50177309517a8c6274200862474848a94293ec27dda8`.
Its timeout resource record does not aggregate the killed native child's
peak RSS; the smaller recorded parent value is not a whole-process memory
measurement. It is not an accepted performance result or mathematical
refutation.

The preceding shared-field run in `p2-complete-matrix-field-lUUuVC` completes
all 13,371,512 pentagons on unchanged `bb8d4eeb`. Its full positive receipt
reopens against the same J2 bytes. Whole time is 16,808.583936000 seconds,
pentagon time 15,735.795874 seconds, peak RSS 24,421,498,880 bytes and zero
swaps. Child exit zero establishes completed verification; terminal exit two
preserves failure of the original 12-GiB cost gate. Source/dependency hashes
and the reopened receipt are rechecked after exit.

The reduced-field complete run is about 7.98 times faster and uses about
3.87 times less peak RSS in this observed same-input pair. These are complete
denominator measurements, not extrapolation from a sampled block. Scheduling
is not a repeated controlled benchmark, and shared implementation ancestry
does not establish independent verification. Neither baseline is restarted.

| Preceding shared-field artifact | SHA256 |
| --- | --- |
| Verification log | `346976cd49ba50b7ac2742723b2b99a727f7013bf1c8d3e81402108cc0e44108` |
| Verification summary | `7114437b0f981337906d3d71e97ef5f7eb15c3e9698b519b1910b41b86b2fb6c` |
| Reopened receipt | `c923ea0a865e8adaaf80cacf04c50b9a713f95a4bfaab12cddeecb6e3a6e3c48` |

### Complete low-rank consumer baseline and paired numerical cost

The next contraction audit exercises the unchanged public rank-one/two pilot
from qualified listing `d1196a5e` in `p1r-lowrank-consumer-bRqHc2`. All three
released-L0 ring inputs return, with five complete F verifications, nine
complete R verifications and nine SP2 occurrences. The public result is
reopened in a fresh process. This retains occurrences, not a claim of nine
distinct categories, a census, or a source cut already completed.

The run takes 68.755522417 seconds with 1,833,287,680-byte peak RSS; reopen
takes 3.143905166 seconds with 84,606,976-byte peak RSS. Both pass their
predeclared budgets with zero swaps. The complete 352,314-byte ordered
scientific projection is retained through the existing projection and exact
writers. Its hash is
`dccf3474fe3de8b61501af13b7e3e9734baaa17e478e9a38052abcbe14051fbe`;
the baseline log is
`328aa53821f1d37a6ce7f1d6c7d44d35eb452b904da9edc328d482717043c5da`.
Source hashes are unchanged at exit. The baseline and its watcher are ended;
no rank-four generic enumeration is launched by this check.

The P2 paired numerical audit separately finds seven successful fine-route
pairs. Each phase/hybrid pair returns equal whole mathematical input bytes.
Phase uses 2,737 residual evaluations and 194.131501417 seconds in total;
hybrid uses 1,477 evaluations and 107.851061708 seconds. The observed
fine-stage reduction is about 1.80 times, with no lost exact proposal among
these seven pairs. Other allocated proposals remain coarse misses in the
denominator. This supports examining the linear-structure fine route after
phase basin finding; it is neither a completed-category yield comparison nor
an argument to change the running frozen trial. Complete source equations,
construction, verification and identity still determine the terminal result.

### Real P2 complete construction and exact relabel differential

The different deterministic input completes its public construction in
4,915.884302250 seconds. All 239 source equations, 1,793 Cuntz relations,
198 cyclic premises, 61,940 F/span operations and 57,739 serialization units
return. The complete 4,586,196-byte N/F file has hash
`776536d49d3eb2fc1af15b3258000e2399327c86de16c4c3977b55b4ebf51873`;
its 7,002-byte exact source has hash
`11de6f31450a04267e59af73f0ecb3cfeee77dd1c3fe26be8f9f69151eedfe13`.
The constructor child exits zero with zero swaps, but peak RSS
12,990,709,760 bytes exceeds the original 12-GiB gate by 105,807,872 bytes.
This remains a cost failure. Mathematical completion and the original cost
rejection are both retained; no deadline or memory gate changes. The
construction stdout and log hashes are respectively
`65c7db1d403d7ab3d5850ac9f63a116a7694911e52b56fbad4caef46c9711285`
and `c6e4c5d35926b36de567ca8149891c84f2f3111833b521d51798b6e18840017c`.
The existing frozen runner starts full verification on this complete file.

A separate read-only check finds that multiplier 13 in the cyclic group of
order 14 maps the entire new source tuple to the fixed source tuple. The
complete N/F differential then checks the actual tensor data, not merely
the source identity digest. It applies the same group inversion to all simple
labels and to the ordered T-basis of Hom(rho*rho,rho). The four F indices use
the constructor's actual (a,b,e), (e,c,d), (b,c,f), (a,f,d) inclusion spaces.
All 239 N terms agree, the full 57,738-coordinate F domain maps bijectively,
and every exact F literal agrees. Identity-map, changed-value, missing-entry,
nonunit-map and Boolean-map controls are included. No coordinate subset or
numerical tolerance is used.

The first diagnostic stopped before comparison because its local scaffold
used an incorrect indexing label. The actual contract is `spec@v3` with
`multiplicity@v2`; the failed source and transcript remain retained. Corrected
diagnostic source hash is
`6c3c5d276e576d30a2863fac465b6c0a5f93bef8ea44c2aa441e4168b5cb3e0e`.
The corrected complete comparison takes 1.670902584 seconds, peak RSS
209,911,808 bytes, zero swaps and exit zero, within its 60-second/1-GiB
budget. Result and stdout hashes are respectively
`13a0b7ed5edbef61f6279a181fe22e4e983b05350c3bbb86ac07c24cd8aeb4a1`
and `4a06c44d25a67c73a53bfd7a8c1271d865c1d23ff689d4687115fc28a213bd2c`.

This diagnoses a precise structural duplicate and supplies a whole-tensor
fixed-workload control for a future normalization improvement. It does not
retroactively alter the frozen whole-input-equality reuse rule, replace full
verification/source-orbit execution, or establish a new category or a general
GL quotient. The original run continues to its declared terminal boundary.

### Real P2 complete verification terminal

The newly constructed P2 input has complete positive matrix verification on
the frozen `358e6f83` implementation. All 422 coefficient images, 3,977
invertibility blocks and 13,371,512 pentagons return. The pentagon stage takes
1,279.426899417 seconds; whole verification takes 1,994.465156708 seconds,
with 8,697,118,720-byte peak RSS, zero swaps and child exit zero. Its original
21,600-second/12-GiB budgets pass. This does not erase the preceding
construction's memory-budget failure.

The positive receipt reopens in a fresh process without new native algebra:
`verification-receipt-sha256-bce5a82174830e073837e33a666b01cc9be4480a0fcd02ea39848c539dfee65a`.
Verification stdout, complete progress log and cost hashes are respectively
`95272dc63c8a4a75debeb67805778db8494496b11ccce0a1fd930bd837c4ce71`,
`fa9ea7d614de3f98ce7ecafdd579043620f949e14c9c841a66902f3196af84b9`
and `f46db5c26864e300dfa38e9b31d4355e2eb1aa7f76b4348166e293927da8f6f5`.
The existing frozen runner proceeds to the complete source-equation and
finite-automorphism orbit under its original 4,500-second/3-GiB budget.
Whole identity joins and both terminal cohort documents remain pending at
this entry; no new allocation or replacement computation is launched.

### Fixed-branch exact linear and quadratic source reduction

The completed numerical cohort motivates a mathematical audit, not another
seed sweep. In work key `p2-linear-structure-lGqRmT`, the input to the new
matrix construction is only the frozen branch
`z14-plus-14-p1-q27-c1`; no successful b vector, model response or category
table is supplied. Both self-inverse signs remain in its declared domain.
The later known-input comparison is an explicit qualification control, not
source-blind proposal evidence.

Use `K = Q(zeta_56)` with its standard positive cyclotomic embedding. The
branch has `a(7)=i`, `c=exp(3*pi*i/4)` and positive
`delta=7+3*sqrt(7)`. Fourier and conjugation equations, fixed `b(0)`, and
each of the two possible `b(7)` values form a 60-by-28 real linear system.
Exact elimination gives rank 26 for each sign. Every row replays on the
affine constant/u/v parameterization, and the two free coordinates themselves
are u and v. The native comparison independently rebuilds the entire matrices
and confirms both ranks, rather than accepting a numerical rank threshold.

The thirteen modulus equations are necessary consequences of the original
source equations: the Fourier transform of autocorrelation is
`|B(x)|^2=1-(14/delta)*[x=0]`, while the Fourier source relation gives
`|B(x)|^2=14*|b(x)|^2`. Thus `|b(x)|^2=1/14` for every nonzero x.
Together with conjugation at x=7, these cover exactly the two sign values,
not an assumed subset of phases.

- For `initial_sign=0`, an exact linear combination of all thirteen substituted
  modulus polynomials is the constant one. The retained weights are replayed
  coefficient by coefficient in both SymPy and Nemo. This excludes that
  specific source-equation stratum; the numerical misses in the frozen P2
  cohort are not retroactively rewritten as proof results.
- For `initial_sign=1`, the complete modulus row space has rank three in
  monomials u², uv, v², u, v, 1. Write its first two equations as
  `f(u)=u²+A*u+C` and `(u+D)*v+B*u+E`. The exact nonzero remainder
  `r=f(-D)` proves u+D is invertible modulo f, so the denominator-zero stratum
  is explicitly excluded. Its inverse gives v as an affine polynomial in u.
  Native row-space checks and full substitution establish forward and reverse
  inclusion with all thirteen original modulus equations. No solution is
  discarded by an unchecked division.
- The quadratic has nonzero, exactly positive discriminant in the selected
  real embedding. Every one of the original 239 source-polynomial remainders
  vanishes modulo it. A full changed-b-coordinate control returns nonzero
  remainders. The two distinct real roots match all fourteen b coordinates
  of each of the two complete constructor inputs, with their exact field and
  native branch conventions checked. Thus this audit closes the source
  solution set of this one branch, not all branches or categories of Z14.

The exact linear/necessary-norm audit takes 11.512608375 seconds with
68,763,648-byte peak RSS. The direct quadratic reduction plus both complete
239-residual positive/perturbed passes takes 13.825927125 seconds with
70,418,432-byte peak RSS. The final native matrix/row-space/zero-stratum/
embedding/whole-input comparison takes 13.814184708 seconds with
937,115,648-byte peak RSS. Each passes its predeclared 120-second gate,
respective 1/1/2-GiB ceilings and zero swaps. These are complete fixed-branch
structure controls, not a measured replacement-constructor or full-category
speedup. No main executable source or running P2 recipe changes.

An intervening general SymPy Groebner call on the thirteen two-variable norm
polynomials times out at the unchanged 120-second budget, after the negative
certificate but without a closed result. It is not extended or selected.
The next direct elimination uses the proved nonzero remainder above, not
partial Groebner state. An initial Python launch with a relative import root
fails before arithmetic; the corrected launch uses the frozen absolute source
root. A native script-documentation error also fails before arithmetic. Both
failed transcripts and the exact native scaffold remain. The first positive
native comparison is preserved separately; its final extension adds reverse
row-space inclusion and changed-weight/changed-quadratic controls.

| Fixed structural artifact | SHA256 |
| --- | --- |
| Complete linear matrices/affine maps/norms | `96fe3ec795faee36a549261bb489916e7a67b0b0100e0bfe0c5e5642478d79d0` |
| Linear source | `07969b0d7981ae6193f85497aa750caaaa08c048d8aa98406547fac014bbc619` |
| Full quadratic and 239-polynomial result | `2fbc91edf43f244783be4cf1edf4cd19fd3471ee47cfaf597c0c4442d8e8eaed` |
| Quadratic source | `458a7518a72f967edc85ab479ea6b8556eadc8da254cfdcdfb9dc8690e545cd9` |
| Quadratic full stdout | `9f898af87b7b0bd4c56b33a63db54f4ec0cf4550f4005472818c7ed4bb334b40` |
| Final native comparison source | `4791fccd7ba59dddc3292bcadf6ac5c76322935579d818d2792d5ead343d63aa` |
| Final native comparison stdout | `9a5ce8a08354d74464d2520b7340b8571ebc17b6ea45f64fb2657b009f892b34` |
| Final native comparison progress | `7dff30ab3deacfcf637cfffd042ab43f01309906c7a2f5146fcdc46102e6a212` |

The experiment uses the installed SymPy exact
[algebraic-field domains](https://docs.sympy.org/latest/modules/polys/domainsref.html)
and [domain matrices](https://docs.sympy.org/latest/modules/polys/domainmatrix.html).
The field/canonical branch agreement is tested against the project's frozen
native owner. The next implementation must select one existing scientific
owner, preserve all source equations through a qualified exact reduction,
measure the complete public constructor path, and retire the replaced
fixed-branch execution path. It must not add a parallel solver framework,
drop failed budgets or claim generic family exhaustiveness from this branch.

The complete local audit binding is
`98bd2e2473a3f09ba241e6b44a08d8dcb770364cc270fda23a2d391bf977de8b`.
It retains every source/transcript/result, including failed preparations,
installed exact-arithmetic versions and the original native Project/Manifest
hashes. The original P2 source listing `358e6f83` and protocol are rechecked
unchanged before and after binding. No in-flight parent or partial solver
state enters the audit as a completed scientific unit.

### P2 original and corrected complete cohorts closed

The original frozen cohort in `p2-z14-reduced-matched-Od68Fo` reaches its
declared terminal boundary. Its source orbit returns all 239 equations and
six automorphisms, with orbit size six, in 3,364.307732875 seconds. Peak RSS
is 1,057,406,976 bytes, swaps zero and child exit zero; the original
4,500-second/3-GiB gate passes. The whole canonical source tuple agrees with
the fixed parent's tuple; its digest index is
`2e540d91f72081488b69ebc4fb4a21f40002e2143123839898198beb8913f317`.
The complete source/N/F/positive-proof join is written and reopened before
equal-input routes reuse it. Original cohort and terminal log finish with
`P2_TERMINAL_EXIT=0`; the sixteen original provider-rejected model routes are
preserved without modification.

Only after that closure, the pretested fixed resolver in
`p2-model-response-qimvKL` consumes the same completed model response and
whole closed parents. It writes the 157,877-byte corrected full cohort and a
fresh process reconstructs/reopens it exactly; terminal exit is zero. No new
model generation, native algebra, allocation or partial-state recovery occurs.

| Corrected arm | Allocated proposals | Complete positive proposals | Allocated fine routes | Complete positive routes | Distinct scoped C* identities |
| --- | ---: | ---: | ---: | ---: | ---: |
| Model | 8 | 4 | 16 | 8 | 1 |
| Deterministic | 8 | 3 | 16 | 6 | 1 |

The whole-tuple identity union and intersection each have size one. Fourteen
positive occurrences comprise one cold complete route and thirteen closed
equal-input reopens; the other eighteen routes remain coarse misses. The two
exact input groups are not two category identities. Every positive is bound
to complete fusion N/F with 239 nonzero N terms and 57,738 F coordinates,
positive full matrix verification and exact source identity. No braiding/R,
general GL quotient, all-Z14 census, novelty, admission or release follows.

The new cold complete stages total 10,274.657191833 seconds. Construction
still fails its original memory gate by 105,807,872 bytes; verification and
source orbit pass their original gates. A terminal cohort is not a claim
that every cost gate passed. The one actual cold execution is charged once,
not again to every matched route or to the already completed fixed parent.

| Actual work accounting | Deterministic seconds | Model seconds |
| --- | ---: | ---: |
| All eight refinement processes | 300.568238916 | 354.439834124 |
| New complete construction/verification/orbit | 10,274.657191833 | 0 |
| Whole-parent lookup/reopen | 2.123183250 | 3.433694165 |

The sole original model generation additionally takes 26.689857208 seconds;
its original provider-cost record retains `PROVIDER_REJECTED`. The corrected
classification is disclosed separately. Reused routes retain their original
cold reference costs. Warm/cold asymmetry, delayed model execution after the
transport misclassification, the known-positive development branch and
uncontrolled model pretraining prevent a strict latency or model-advantage
claim. This corrected same-response calibration is not a second independent
allocation and does not set a permanent model share.

| Terminal artifact | SHA256 |
| --- | --- |
| Original complete cohort | `0d63b80945f0362b1581351633eb21dd6c7e53aaa6c902a7f3f34372af62b8e7` |
| Original terminal log | `cd1ca1ca07c788662960f02413e690bedccb528b9c7248ba32d2fc1d00a63b37` |
| New complete source orbit | `a6e2cdffaf9c0e989ad8388b9ec861b7a7a64c700283aedad8715e7bdb009161` |
| Source-orbit progress log | `96b2b4cb69fa2e1b7728a8d93d67fc7e82fe247bf53471f1359fa8cc66e98a12` |
| Source-orbit cost | `93c0cad9086aa2a21243337b232cf596c4e846f95f980e05745647a362f3f5fa` |
| New complete source/N/F/proof join | `58f0084b99404e17856a0a147f786efcc83db3033a32aeb0180fe0b16c96f6bc` |
| Corrected complete cohort | `3dd46ff09b298aba5af91b28b7a719eb9bb2575e9749ccbbc37c9af4b92606f7` |
| Corrected write/fresh-reopen log | `0fb6549a4af0bc5b0afce05f629926440f8e66fcd2693c11ea844ea7deb3feda` |
| Fixed final resolver | `8c8ed524a77e4ca494c103ca473dac13603a311a58d5b6856132edf3ec9bc574` |

The original worker, correction resolver and sole read-only watcher have
ended. No R4, Z5, old verifier or diagnostic worker is restarted. Current
documents replace stale claims of an active constructor, missing complete
Z14 category or unmeasured endpoint; the execution design is contracted to
stable scientific boundaries instead of a competing experiment timeline.
Historical reports, failures, completed artifacts and protected integration
work remain intact. Main executable bytes still match qualified `d1196a5e`;
no additional source owner, commit or push is introduced at this closure.

Next work is the selected existing-owner cutover of the proved exact source
reduction, with full public-path costs, alongside material P1-R consumer and
Python/native contraction. Repository contraction, generic R4, the selected
Z5 partition and protected local integration remain open. They are not made
complete by this bounded P2 terminal.
