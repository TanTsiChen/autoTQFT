# Time-first whole-repository performance review

Date: 2026-09-07. This is an implementation audit, not a new scientific
qualification, release, or claim that repository contraction is complete.

## Scope and outcome

The current engineering budget is approximately 32 GB for a complete heavy
task, including its workers, with small controlled overruns subject to aggregate
host headroom. Within that budget, complete-path elapsed time and mathematical
scaling take precedence over a lower RSS peak. Historical smaller-budget
results remain unchanged; their failed cost gates are not current launch vetoes.

The frozen dirty-main snapshot in work key `time-first-review-bZP7QR` is based
on `0d5891c5`; the commit alone does not identify its uncommitted changes.
All **624 executable sources / 260,732 lines** were screened with the existing
lifecycle and language readers. All 419 Python sources parse. The split is
66 live-core / 18,209 lines and 558 claim-scoped / 242,523 lines; Python accounts
for 177,156 lines and Julia for 82,053. The source screen finds 167 Python
process callsites in 101 files. These are navigation facts, not execution counts
or proof that every formula, include, or dynamic path is correct.

Deep review follows the scientific stages and the retained cost evidence:
source completion, Cuntz construction, scalar/matrix verification, identity,
retained evidence, R4, external checks, and Python/native consumer boundaries.
The main executable bytes still match the audited snapshot exactly. No
scientific implementation, runtime configuration, completed DB, or historical
benchmark output was changed by this audit. Protected realization work was not
merged or dynamically qualified.

## Decisions grounded in measured cost

| Boundary | Evidence and current decision |
| --- | --- |
| Complete symmetry source arithmetic | In the old cold Z14 chain, the two full source checks total 6,795.332 s, or 66.14% of 10,274.657 s. The opt-in faithful-field orbit now checks all 239 equations and six automorphisms in 137.334 / 137.180 s, at about 3.8 GB. Its old 3-GiB rejection no longer blocks integration. Qualify the existing-owner fixed-branch method and the complete cold consumer; this local result is not a measured whole-chain speedup. |
| Cuntz signature products | **Revisit an actual space-for-time tradeoff.** Current streaming repeats products across signatures. The historical incidence method uses 31,052 products versus streaming's 75,409: 44,357 extra products, or 2.43 times the product work. Streaming saves 1,422,573,568 bytes but adds 20.623 s to the range and 35.260 s to the fixed prefix. Both historical peaks fit today's budget. Test minimal call-local pair reuse in the current arithmetic; do not restore an obsolete source tree. |
| Compact Cuntz quotient | **Keep.** Exact value interning and complete equal-valued sibling reduction improve both representation and cost. PRES11G's range was 6.84% faster and used about 4.26 GB less than its comparator. Raising the budget is not a reason to restore a field value per output word or discard the compact quotient. |
| Matrix coefficient-field presentation | **Keep.** The complete fixed verifier improved from 16,808.58 s / 24.42 GB to 2,105.73 s / 6.31 GB, with all 13,371,512 pentagons and 3,977 invertibility checks retained. The old route fitting 32 GB does not make it preferable. |
| Additional matrix multiplication reuse | **Requalify only if the current full-path cost warrants it.** An 8,192-cell exact-operand table improved a complete 44,100-predicate block from 308.738 to 205.761 s, but on the old, unsimplified field. It was not rejected for memory. Its incremental benefit on the current reduced field is unknown. Delayed polynomial reduction was slower and is not revived by more RAM. |
| Generic R4 | **Mathematical reduction, not a larger memory allowance.** Original/nonzero arms still time out at 300 s while using only about 2.48 / 2.15 GB. The zero arm returns the unit ideal in 0.030 s. Qualify the independently replayed unit argument in the existing normalizer and compare the full same-ambient system. No longer timeout, old batch sweep, new solver framework, or census claim follows from the budget change. |
| Public scalar control | **Consolidate as architecture work, not the dominant speed project.** The fresh complete V4 probe below confirms three internal formula builds cost only 0.019 s. The new v3 result already avoids outer reconstruction on reopen. Keep arbitrary-input validation while distinguishing it from redundant self-generated validation. |
| External and downstream work | Retain the bounded independent exact FP path; selected records do not require category enumeration. Broader source coverage and protected realization remain scoped work, not newly launched heavy campaigns. Do not share an answer cache between independent kernels or merge protected work under a performance label. |

The Cuntz comparison covers only the fixed prefix through the range relation,
not covariance, complete F, or verification. It comes from
[PRES11H](p1-a-z14-pair-incidence-signature-accumulation-memory-rejection-2026-09-05.md)
and [PRES11I](p1-a-z14-signature-local-streaming-accumulation-differential-2026-09-05.md);
the compact quotient has its separate [PRES11G evidence](p1-a-z14-compact-quotient-range-memory-rejection-2026-09-05.md).
Current code still computes each signature-entry product in
`CyclicNearGroupCuntzCategory._stream_compact_coefficient_signatures`.
Any replacement must retain pair/signature accounting, multiplicities, exact
values, malformed-input rejection, complete quotient families and inert failed
observation. A finite process-local product table is not persistent resume.

The [structural-cost audit](scientific-implementation-and-structural-cost-audit-2026-09-06.md)
retains the full matrix comparisons and failed alternatives. The
[source-field report](source-field-arithmetic-and-r4-split-2026-09-07.md) retains
the exact embedding/conjugate controls and original resource failures. The
[R4 terminal report](r4-terminal-and-cohort-contraction-2026-09-07.md) distinguishes
the completed A1 witness from unresolved generic enumeration.

## Fresh actual public-path probe

The frozen source executes one complete V4 candidate twice, first unprofiled
and then with passive Python profiling, followed by profiled result reopen.
Both complete specifications are byte-equal, both verified braided identities
agree, and reopen returns the full retained result unchanged. No mathematical
function is replaced. Timings are observations, not a randomized comparison
between implementations; Python profiling does not identify native inner cost.

| Observation | Result |
| --- | --- |
| Unprofiled complete public run | 17.912 s |
| Profiled complete public run | 18.602 s; one outer completion, three formula builds |
| Three formula builds, cumulative | 0.019027 s |
| Profiled complete result reopen | 0.128211 s; zero completion and formula calls |
| Profiled verification boundary | 10.604 s, including 3.229 s runtime observation and 7.217 s kernel boundary |
| Profiled identity boundary | 7.512 s, including 7.448 s kernel boundary |
| Whole probe wrapper | 36.88 s; reported peak RSS 1,029,373,952 bytes; zero swaps; exit zero |

Nested times must not be added to their parents. Unprofiled function counts
were not measured. Native boundary times include startup, transport and
algebra; this probe does not attribute all of them to Julia compilation.
The result selects a complete-consumer backend-boundary comparison when that
consumer is consolidated, not a persistent daemon or blanket language rewrite.
The diagnostic had a prospective 300-second budget, one visible tmux compute
window and one read-only watcher; both are terminal. No R4 worker was restarted.

## Cache, reclamation and language boundaries

Do not globally enlarge caches or remove collection calls. Current Cuntz code
forces collection at range phase boundaries and after each coefficient-image
orthogonality row. Measure their phase cost during the next complete consumer;
no material GC-time loss has yet been established. Solver/witness phase
reclamation can prevent two complete native working sets from overlapping.
Small schema caches do not become performance targets merely because their
capacity is one. Existing result readers remain independent of partial state.

In `CoefficientFields`, clearing factorization results when the coefficient
field changes is a correctness boundary: the old factorization belongs to a
different parent field. It must survive the policy change. Every actual input,
conjugate and embedding still requires exact replay. Likewise, broader matrix
prefix reuse is only a hypothesis until its full dependency key, working set,
complete predicate values and measured incremental benefit are established.

Python owns control and evidence. Remove serialization-only solver coupling at
a whole-consumer boundary, following transitive dependencies: Corollary5's
direct `Solve` calls serialize, but its invariant-artifact dependency also uses
the verifier/codec; matrix GL equivalence actually needs solver operations.
Replacing the direct import alone would not remove the native solver closure.
Keep independent C7 separate. No language change is justified just by the
number of files or by a claim that the language's special features are unused.

The next named contraction candidate is the pair
`solver_verifier_proposal_adapters.py` and
`solver_verifier_proposal_adapters_v2_candidate.py`: the latter depends on the
former's resolved-batch type while repeating validation and origin machinery.
Consolidation must cover the actual fusion, braiding and A1 consumers, not
extract a few helpers while retaining both parallel owners. Scalar/matrix
execution is the following coupled boundary, with profile-specific exact
controls preserved. Neither cut has been implemented by this review.

## Execution consequences and remaining qualification

The [roadmap](../ROADMAP.md#next-execution-sequence) owns the order:

1. Integrate and qualify existing-owner exact source arithmetic and fixed-branch
   completion, then measure one complete cold N/F–verifier–identity consumer.
   Preserve both signs, real embeddings, denominator-zero cases, all original
   residuals and reverse reconstruction. Complete fusion data does not imply R.
2. Alongside that work, make a material P1-R whole-consumer cut with pre/post
   scientific controls, and implement the scheduled generic-R4 unit reduction.
   R4 must not wait behind optional compiler/cache tuning or complete refactoring.
3. Use the full consumer's cost distribution to select the bounded current-field
   Cuntz pair-reuse comparison; test further matrix reuse only if warranted.
   Reject a locally faster method that loses its benefit in the complete path.
4. At the integrated checkpoint, review architecture, physical contraction,
   complete output and publication scope. Continue the next non-exhausted
   LLM/symmetry question, selected Z5 partition, external assertions and reviewed
   realization without making full R4 or external census a gate.

This audit closes the requested budget-sensitive review, not those implementation
TODOs. The 300-source / 120,000-line repository ceilings remain unmet. Evidence
is the fresh work key's `source-screen.json`, `public-cost.json`, `run.log` and
frozen source, plus the linked prior complete controls. No new audit framework,
cache authority, version envelope, source-hash lock or completed-DB rewrite was
introduced. Documentation checks apply to this change; unchanged scientific
code does not require rerunning every historical test.
