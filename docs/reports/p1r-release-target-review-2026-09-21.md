# P1-R first-release target review — 2026-09-21

This is a requested engineering review at `93f09330`, not an accepted change
to the release gate, a deletion list or P1-R completion evidence. The initial
recommendation to demote the numeric ceiling is withdrawn: whole-repository
growth does not justify a large running core. The current
[roadmap](../ROADMAP.md#p1-r--physical-repository-focus-and-usability) remains
authoritative until the proposed change is accepted. No scientific scope,
completed data, other-owner worktree or executable implementation changes here.

## Evidence and the original rationale

Commit `52825ffe9` introduced the 300-file /120,000-line whole-checkout ceiling
on 2026-09-02. Its explicit rationale was roughly five times the then-current
58 live-core files and eight times their 14,628 lines, leaving space for tests,
selected experiments and independent implementations. It was not a
responsibility-by-responsibility estimate of the expanded matrix research,
lattice research and numerical execution system.

Reading each revision's lifecycle inventory and source blobs directly from
Git reproduces the following physical, test-inclusive counts. No checkout,
source exclusion, lifecycle reclassification or new counting rule is used.

| Source set | Original ceiling baseline `52825ffe9` | Reviewed baseline `93f09330` |
| --- | ---: | ---: |
| All executable sources | 1,237 files /555,930 lines | 471 files /220,808 lines |
| Live-core | 58 files /14,628 lines | 177 files /75,186 lines |
| Claim-scoped | 1,179 files /541,302 lines | 293 files /145,505 lines |
| Historical | 0 | 1 file /117 lines |

The net physical reduction is 766 files and 335,122 lines, or 61.9% and 60.3%.
This is real contraction despite the expanded capabilities. It does not prove
that every retained line is necessary, that the two revisions implement an
identical scientific scope, or that P1-R is complete. Conversely, remaining
above the original ceiling is not itself evidence of scientific regression.

The current source includes 329 Python files /152,073 lines and 109 Julia
files /63,428 lines, including their tests and drivers. Python/Julia migration
must address duplicated control or measured mathematical kernels, not treat
all native source as replaceable overhead.

| Current physical region, including its controls | Files | Lines |
| --- | ---: | ---: |
| Theory/lattice package outside realization | 122 | 55,091 |
| Native mathematical owners | 38 | 39,088 |
| Native controls and drivers | 72 | 24,360 |
| Flat scientific/reference sources | 93 | 35,254 |
| Full-chain/numerical realization | 96 | 54,942 |
| DSH integration | 21 | 4,363 |
| Repository operations | 29 | 7,710 |

## What the source review does and does not justify

Scientific roles, not lifecycle labels or language, decide duplication.
`Witness.jl` supplies algebraic proof emission/replay used by retained bounded
claims; it is not just an old launcher. Matrix pair replay includes a separately
implemented exhaustive ring-map check, while explicitly sharing other parent
reconstruction and polynomial mathematics. Source-native primary/independent
AnyonWiki adapters retain separate parsing roles. Removing these sources by
their size or by the word `claim-scoped` would erase responsibilities, not
merely duplicate orchestration.

There is still reviewable implementation debt. For example,
`evidence/finite_symmetry.py::_read_regular` and `evidence/files.py::read_regular`
overlap in filesystem mechanics, but differ in hard-link, modification-time,
length and exception behavior. They are a candidate for a semantic consolidation,
not an already interchangeable pair or a justification for a 100,000-line cut.
Large solver/witness/refinement and external-source consumers require whole
responsibility review, with a named replacement or obsolete-protocol decision.
No scientifically qualified plan removing the entire numerical gap has yet
been established. This review also does not establish irreducibility.

## First complete-path repair

The first implementation follows three paths through existing owners:

| Path | Scientific work retained | Replaced control work |
| --- | --- | --- |
| Structured scalar construction | Complete N/F/R, exact validity and scoped SP2 identity | Already frozen completion batches no longer revalidate request/bundle schemas on every property access. |
| Supplied/generated matrix input | Every supplied N/F coordinate, exact generic verification; identity remains unresolved when not proved | The same batch data path is used; no scalar promotion or separate matrix framework. |
| Completed result to public category input | Full recorded proposal, proof/identity and parent/child joins; original bytes stay read-only | The separate construction-catalog traversal and exporter reread are removed. The inspector returns metadata from its single checked closure. |

The source envelope still binds the exact original parameter bytes. Rebuilding
that reference no longer invokes the current constructor's parameter validator.
Fresh completion still validates family input. Presented-data equality and full
subcategory selection/coordinate checks remain: constructor provenance is not
itself a theorem, and neither is a content hash. The existing artifact reader
remains for separate task assembly; no cross-call cache, new storage schema,
version lock or completed-DB migration is added.

Five focused selectors pass on one frozen source copy with a reused environment:

- Finite-symmetry closure, read-only/adverse inputs, atomic-publication failures
  and real scalar production controls: 4.35 s.
- Presented scalar/matrix and actual downstream category-input consumers:
  50 tests, 5.429 s; whole process 5.78 s.
- Generic scalar completion, original native normal-return protocol and
  interruption/diagnostic controls: 117.42 s.
- Scalar retained-batch/physical controls: 0.69 s; this selector did not request
  its separate optional `--native` controls.
- One-shot and persistent batch verification, complete scalar/matrix N/F/R,
  dependent Rep(A4) braiding and public task/worker consumption: 123.33 s.

Maximum observed selector RSS is 2,309,357,568 bytes, with zero swaps. The first
consumer attempt retained five failing adversarial-metadata cases: their old
mock intercepted the deleted reread, so the new consumer never received the
bad coordinates. Moving injection to the checked-data handoff preserves all
five original rejection/omission assertions; the corrected suite passes.

The differential substitutes only the three predecessor Python control modules
from `93f09330`, sharing unchanged mathematical implementations/environment.
It is not independent mathematical qualification. For each case, complete batch
artifacts, every retained-result file and the entire public export agree exactly;
both versions also read the same predecessor result without modifying it.

| Complete control | Warm export, median of 7 (before → after) | File reads (before → after) |
| --- | ---: | ---: |
| Pointed V4 N/F/R | 13.77 → 11.66 ms | 24 → 13 |
| Rank-8 quadratic N/F/R | 110.76 → 102.66 ms | 24 → 13 |
| Rank-4, maximum multiplicity 2, supplied N/F | 17.70 → 11.49 ms | 23 → 12 |

The last input is the existing A4 near-group fixture, with N/F/R counts
19/123/0. Its raw driver's directory label contains `m3`; direct inspection of
N establishes maximum multiplicity **2**, not 3. No multiplicity-3 claim follows.
Every after-export reads each original member once. Complete-pipeline request
schema checks fall 19→16, while bundle checks remain 7; this does **not** mean
all repeated pipeline checks have been eliminated. Warm completion medians are
approximately unchanged/slightly higher (7.08→7.28, 43.26→44.01 and 15.95→16.76 ms).
Instrumented whole-pipeline single observations are 0.209→0.175,
0.539→0.538 and 9.849→9.809 s. No general end-to-end speedup is established.

Self-review: production code decreases by only **17 lines**, control tests grow
by 28, and the whole census becomes **471 files /220,819 lines**. This removes
an unnecessary execution path but does not meet the requested repository/core
size reduction. Do not turn it into another sequence of tiny optimization
claims. The next allocation must name and replace a larger complete responsibility
in generic completion/proof/coverage and retain its mathematical consumers;
necessary native/independent code is not disposable by label or size.
The newer theory delivery remains under receiving-owner review. Local exporter
tests and this repair do not supply its missing accepting commit.

Local bounded-run evidence is under `WORK/theory-core-read.TJyUGT`: the passing
and first failing qualification logs, differential log/driver, and source
recoverable from the implementation commit. A driver-only initial text/bytes
fixture-read error is retained separately; it produced no comparison result.
After all consumers exited and the five changed qualified source/test files
matched committed bytes, the owned 109-MiB source snapshot and 3.7-MiB disposable
comparison outputs were removed. The sole passive observer was closed. The
remaining logs and drivers occupy approximately 512 KiB; the original DBs,
shared environments and other sessions are untouched. Source is Git-recoverable,
and the fixed control inputs are reproduced by the retained comparison driver.

## The running core is not the whole-repository census

The user clarifies that even the old ceiling is too permissive for the actual
core functions/pipeline. That concern is not answered by the global count or
by growth in other sessions. The 177 live-core files are a lifecycle-class
union, not the dependency closure of one category request. The earlier
recommendation to replace the numeric gate was premature.

Fresh isolated Python processes perform only import, worker initialization,
`hello` and, for finite symmetry, `describe`; there is no run root, constructor,
verifier, native child, model call or saved result. Reading repository modules
from `sys.modules` gives this first-party source footprint, including package
initializers and excluding dependencies, tests and other language processes:

| Actual read-only probe | Loaded Python files | Physical source lines |
| --- | ---: | ---: |
| Import category worker only | 4 | 434 |
| Finite-symmetry initialization/advertisement/description | 48 | 17,855 |
| Method-development initialization/advertisement | 47 | 19,231 |
| Free-exploration initialization/advertisement | 52 | 19,857 |

These are loaded modules, not executed-line counts, runtime costs or complete
end-to-end closures. A native call and further Python paths can add source.
Static transitive `include` review, deduplicating paths within each root, gives
the following separate native dependency surfaces. The current include scanner
leaves no unresolved include text for these roots; this remains static evidence.

| Native entrypoint | Included Julia files | Source lines |
| --- | ---: | ---: |
| Primary/dependent exact verification driver | 9 | 8,755 |
| Scalar identity driver | 6 | 3,338 |
| Matrix equivalence driver | 15 | 25,553 |
| Generic scalar category proposal driver | 12 | 21,508 |

These roots overlap. Do not add the rows as if every request executed every
backend; the generic solver and exhaustive pair decision are not prerequisites
for validity of already complete supplied data.

Two concrete dependencies warrant core review:

- `Program.advertise` binds every served verb. Importing `programs/validate`
  reaches `evidence/finite_symmetry`, the full completion-family table,
  multiple constructors and identity machinery before a candidate is supplied.
  No numerical/lattice execution role is loaded in these category probes.
  Selected roles are separated, but description and scientific execution have
  a wider dependency boundary than their immediate work requires.
- Matrix equivalence imports the scalar `Solve` closure. Actual uses include
  canonical serialization, native-progress configuration, cofactor extraction
  and exact root recovery. Some are genuine shared algebra, not dead code.
  Review shared algebra and control ownership instead of deleting all solver
  mathematics or duplicating its formulas in a new matrix-only framework.

Lazy imports alone would reduce a startup count but not physically contract the
repository or simplify a scientific pipeline. Likewise, functions not executed
by a small example are not automatically dead. Complete representative paths,
failure paths and supported optional operations still need consumer review.

## Revised recommendation and execution focus

Keep the existing whole-repository ceiling while reviewing a **separate,
stricter core target**. Neither remove quantitative discipline nor invent a new
number from today's checkout. Distinguish:

1. **The core control chain:** the actual proposal/input, selected construction
   or supplied-data intake, exact verification, scoped identity and evidence
   path. Trace its functions, data transitions and repeated validation or
   serialization, not just filenames. Retention/read interfaces should not
   require unrelated construction/execution machinery without a real need.
2. **Selected mathematical kernels:** account for Python and native mathematics
   actually required by that route, with other constructors, generic solving,
   full pair searches and independent qualification scoped separately. Preserve
   mathematical independence and full predicates; a library boundary is not
   permission for duplicate algebra or hidden source exclusions.
3. **The whole repository:** continue the unchanged test-inclusive census and
   seven-region review. Tests, external validation and necessary independent
   mathematics remain accounted for. Remove obsolete experiments and replaced
   responsibilities rather than only moving them outside the measured core.

The next core review follows one complete scalar constructor path, one genuine
matrix supplied/generated path, and the retained-result/public-read path; then
reviews their shared control and selected native dependencies. Reuse retained
qualified inputs and results. Name the unnecessary responsibilities and their
replacements before assigning tighter quantitative targets. The finite repair
list belongs in the existing plan, not a new audit framework or perpetual
per-file approval process.

Implementation removes replaced control/protocols and exclusive obsolete tests
in the same qualified unit. Python owns control; retained native roles need
exact-mathematical, independent-assurance or measured-cost justification.
Before/after complete outputs, failure semantics, affected original reads and
full costs must agree at the claimed scope. Metadata-only import changes,
documentation shortening and cosmetic file merging are not that delivery.
Whole-repository P1-R still requires other owners' affected responsibilities
and actual receiving; a smaller theory startup is not whole closeout.

## Coordination and implementation boundary

The user confirms that the newer theory output is being reviewed by full-chain.
This resolves the status question, not the acceptance requirement: retain the
accepting source and consumer evidence when that review completes. The user
also authorizes reconsidering the numeric target and clarifies that a compact
running core is the priority, not relaxation based on the expanded repository.
The proposed gate relaxation is withdrawn, not accepted. Existing ceilings,
P1-A scientific scope and retained pre-release obligations remain effective;
no tighter core number has been justified or adopted yet. Do not restart closed
model, enumeration or integration studies merely to reconsider this policy.

## Follow-through allocation review — 2026-09-24

After the S13 complete-field repair, retired experiment-contract cut and
generated-method coordinate intake, the test-inclusive census is **456 files
/215,690 lines**, leaving **156 files /95,690 lines** above the unchanged
ceilings. The scalar v1 cutover experiment is rejected on complete-path cost;
its possible savings are not counted. The following physical regions
locate work; they are not a promised removal budget or a deletion list.

| Physical region, including controls | Files | Lines |
| --- | ---: | ---: |
| Theory package and worker | 110 | 49,830 |
| Native mathematical owners | 39 | 38,260 |
| Native drivers and controls | 64 | 23,696 |
| Flat scientific/reference sources | 85 | 32,179 |
| Full-chain/numerical realization | 96 | 57,202 |
| Lattice package | 12 | 2,467 |
| Integration | 21 | 4,360 |
| Repository operations | 29 | 7,696 |

The source inspection has **not** established enough qualified replacements
to close this gap. In particular, full-ideal solving, zero strata, witnesses,
coverage and independent external interpreters are real mathematical
responsibilities, not dead code inferred from a lifecycle label. Removing 26
old schema sources saves no executable files and only the associated runtime
cleanup saves 15 executable lines. Repeated small cuts are insufficient.

Next qualify whole producer/consumer/control replacements, with complete
outputs, failures and original-result checks. Theory owns its replacements;
realization/lattice and affected shared integration need their owners' review
and implementation. Do not invent untested line-saving estimates, relax the
ceiling, weaken scientific scope or modify another owner's worktree to make
the table fit. Actual material replacements, not this allocation review, must
justify progress toward whole-repository closeout.

## Concrete replacement work packages — 2026-09-24

The receiving baseline `fcb873dd` contains 456 executable sources /215,705
lines. A further literal-function review finds no large straightforward copy
block. This does not establish semantic uniqueness or justify preserving every
current layer. The first replacement instead removes a complete operational
protocol: the complete-object worker's command/file handshake and redundant
transport telemetry. Its four implementation/control sources shrink from
4,108 to 3,855 lines, without deleting a mathematical predicate or changing
the retained proof format. Qualification is recorded in the
[execution-owner report](theory-execution-owner-contraction-2026-09-15.md#complete-object-stream-transport--2026-09-24).

The next whole scalar-attempt unit consists of these existing sources, not a
new registry or runner:

| Existing responsibility and sources | Executable lines before replacement |
| --- | ---: |
| Request/bundle contract: `completion/contract.py` | 494 |
| Complete batch archive: `evidence/scalar_batch.py` and its control | 743 |
| Prelaunch attempt, archived selection and verification summary: `search/scalar_attempt.py` and both controls | 2,473 |
| Bounded cohort, whole-ring reuse and completed reader: `search/bounded_scalar.py` and its control | 1,873 |
| Cross-contract scientific controls: `prototype/solver_verifier_contract_test.py` | 671 |
| Total, nine sources | 6,254 |

Package paths above are under `prototype/autotqft/` unless explicitly prefixed.
The proposed replacement is one complete returned batch plus actual receipt
evidence, retaining the necessary prelaunch request and exact parent. It must
first demonstrate that any removed attempt/selection/summary representation
does not erase invocation provenance, complete denominators, adverse outcomes,
read-only original results or the narrow resume boundary. Independent native
mathematics and coverage/identity consumers are dependencies to qualify, not
part of a presumed deletion budget. No line saving for this unimplemented
package is booked.

The complete regional accounting after the worker cut is:

| Physical region, controls included | Files /lines | Replacement/ownership question |
| --- | ---: | --- |
| Python theory/shared package outside realization | 122 /52,172 | Complete producer/reader chains, starting with the nine-source unit; lattice/shared consumers retain their owners. |
| Native sources, drivers and controls | 103 /61,843 | Preserve exact and independent kernels; review obsolete experiment routes and repeated control/representation machinery with complete mathematical comparisons. |
| Flat scientific/reference corpus | 85 /32,179 | Collapse duplicated provenance/orchestration only where complete source-native decoding and independent scientific checks survive. |
| Full-chain/numerical realization | 96 /57,202 | Owner-led replacements and actual public-consumer acceptance; no theory-side implementation changes. |
| Shared harness/integration | 21 /4,360 | Coordinate shared consumers; no parallel theory orchestration framework. |
| Operations | 29 /7,696 | Retire tools only with their real users/obligations closed; do not add another audit/gate system. |
| Total | 456 /215,452 | Remaining gap: 156 files /95,452 lines. |

These regions partition the census; the named work packages are subsets, not
additional source. Leaving the last three regions unchanged would leave only
154 files /50,742 lines for the first three regions, presently 310 /146,194.
Thus this theory-dominated part alone would need a further 156-file /95,452-line
reduction. That arithmetic is a feasibility question, not permission to delete
necessary mathematics, discard tests or silently enlarge the ceilings.

**The work is now ordered and its first replacement is concrete, but a
scientifically qualified savings plan sufficient for the entire gap is still
not established.** The 253-line cut must not be described as that missing plan.
Track actual net removals, not source touched, nominal region size or hypothetical
compression. The [roadmap](../ROADMAP.md#next-execution-sequence) owns execution
order, alternating whole-responsibility replacement with meaningful unresolved
high-rank/multiplicity research. No new model run, broad R4 search, other-owner
edit or target relaxation follows from this accounting.

## Scalar record replacement outcome — 2026-09-25

The [scalar record/consumer qualification](theory-contract-redundancy-audit-2026-09-23.md#scalar-verification-record-and-bounded-consumer)
removes duplicated summaries through their producer and actual bounded reader,
including the now-unused archive-bypass branch. Complete fresh, converted and
whole-ring recovered science is preserved. It saves **35 executable lines,
zero executable files**, not the 6,254-line reviewed region. One orphaned
196-line schema also retires, outside the executable census.

Current census is **457 /216,147** against **300 /120,000**: the outstanding
**157-file /96,147-line** gap still has no sufficient qualified replacement
budget. This result does not justify successive field-level cuts as the main
allocation. The current roadmap prioritizes unresolved high-rank/multiplicity
science, with substantive whole-responsibility replacement alongside it; the
earlier alternating-order wording above is a historical planning statement,
not the current execution rule. Native solving/coverage and independent
mathematics must be reviewed as complete claims, not treated as removable
blocks merely to make the arithmetic fit. Other owners retain their code and
acceptance responsibilities.

## Whole near-group constructor replacement — 2026-09-25

The [qualified formula replacement](source-question-admission-audit-2026-09-11.md#complete-normal-gauge-formula-replacement)
removes the general Cuntz word algebra, literal operator/context/path expansion,
paired coefficient transport and their exclusive controls together. The six
affected executable files shrink from 5,840 to 2,634 physical lines: **3,206
lines removed, zero files removed**. Full source equations, faithful fields,
complete N/F, ordinary verification and public/original-result consumers remain.
Selected full-path cost improves rather than trading time for smaller storage;
the high-multiplicity differential covers the complete 118,101-coordinate F
domain, without claiming its still-open pentagon proof.

The whole census is now **457 files /212,942 lines**, leaving **157 files
/92,942 lines** against the unchanged ceilings. This material mathematical
replacement is not a sufficient whole-gap plan. It neither relaxes those
ceilings nor permits removal of necessary independent mathematics or another
owner's implementation. Further replacements proceed alongside the highest-
priority high-rank/genuine-multiplicity research, not as repeated small helper
cuts or a new default prerequisite to science.

## Whole-owner budget boundary — 2026-09-25

The current candidate over `d2cd1389`, including the complete source-residual
and retained-reader controls, has **456 executable files /213,233 physical
lines**. This is a physical newline count, including tests, not a dependency
closure or a lifecycle relabelling. Separating lattice from theory corrects
the earlier broad Python-region grouping:

| Responsibility region | Files /physical lines | Necessary retained work |
| --- | ---: | --- |
| Theory/shared Python | 110 /50,231 | Proposal/completion, proof and identity consumers, retained reads and their independent/adverse controls |
| Native theory | 102 /58,806 | Exact verification/fields, constructions, generic completion/coverage, polynomial witnesses and qualified independent mathematics |
| Flat scientific/reference tools | 85 /32,228 | Source-native decoding/comparison, finite-ring methods and independent source/claim checks |
| Realization, lattice, integration and shared operations | 159 /71,968 | Their owning sessions' implementations and shared-consumer qualification; not a theory deletion allocation |

If the last region stayed unchanged, theory's three regions would have to
fall from **297 /141,265** to at most **141 /48,032**. Even deleting *every*
native and flat source would not satisfy the line ceiling without further
Python cuts. That is arithmetic demonstrating the scale and need for joint
responsibility planning, not permission to delete those scientific tools or
a proof that the agreed target is impossible.

The source inspection distinguishes three important replacement boundaries:

- `Solve`/`Witness`/coverage contain both untrusted proposal algorithms and
  necessary independent polynomial replay, zero-stratum and quotient proofs.
  A proposed portfolio/transport retirement must name surviving current
  consumers and qualify complete positive/empty/operational outcomes; source
  size and agreement with the proposer do not make the replayer redundant.
- Source-universe/native-claim/comparison tools distinguish authenticated
  source occurrence, exact decoding and scientific interpretation. Shared
  filesystem/provenance machinery may contract, but independently decoded
  mathematical assertions cannot silently collapse to one implementation.
- Completed matrix feedback previously repeated the entire presentation schema
  after its original positive contract/coherence proof. A measured retained
  read replacement removes that responsibility while keeping exact original
  bindings. Its small net source change is not a solution to the whole gap.

These are reviewed boundaries, **not a qualified 93,233-line savings budget**.
The existing scalar nine-source region and these region totals must not be
booked as deletions. The next whole P1-R planning delivery must identify
actual replaceable responsibilities across the owning sessions, their retained
mathematics, affected original-result checks and credible net budgets. Any
remaining conflict between required capability and the ceilings needs an
explicit decision. The ceilings remain unchanged; neither this review nor
sender-side science/reader gains close P1-R or authorize other-owner edits.

### Qualified source-native responsibility replacement

The subsequent [single-projection replacement](theory-search-campaign-review-2026-09-22.md#single-source-projection-with-independent-replay)
retires the complete duplicate raw-field/item/assertion layer and its shared
vocabulary. The two independent source interpreters and their actual complete
and focused consumers survive; no category or source-history mathematics is
deleted. All 2,745 records have identical normalized scientific values and
original bytes before/after. This removes one executable file and 1,110 net
physical lines, including the changed controls; the whole tree is now
**455 files /213,928 lines**.

The ordinary complete consumer improves from 43.966 to 33.621 seconds in one
paired measurement, with both RSS peaks below 0.5 GB; this is not a solver
speedup or lower-memory claim. Source authentication is done once per immutable
operation-local byte cache, not bypassed. The replacement has actual primary,
independent and complete-accounting consumers, not a proposed deletion budget.

The subsequent [source-extraction replacement](theory-search-campaign-review-2026-09-22.md#source-extraction-without-temporary-replay-artifacts)
retires all three temporary producer self-replays, consolidates persistence and
removes derived-file dependencies from source-only interpretation. Complete
three-source bytes and independent scientific values agree; the net reduction
including new adverse controls is 68 lines, not a large structural contraction.
The current census is **455 files /213,860 lines**.

The remaining **155-file /93,860-line** gap still has no sufficient qualified
whole-owner replacement plan. This unit does not close P1-R, relax the
300/120,000 ceilings, make relabelling count as shrinkage, or authorize changes
to the numerical/full-chain implementations.

## Complete character-consumer replacement — 2026-09-26

Implementation `136f6012` removes the complete labelled-character producer
from `Solve` and the `ScalarRefinements -> Solve` dependency. The existing
`ExactIdeals` owner now supplies untrusted Smith/root point extraction to both
scalar refinement and the binomial hexagon fast path. `Verify` exposes the
existing complete input decoder; its independent relation-lattice, index,
assignment and distinctness checks still qualify every solved or empty return.
The refinement consumer also reuses `Verify.SpecIO` rather than loading a
second copy. No new source, compatibility alias or acceptance framework is
added. Smith reduction already existed: this is ownership simplification,
not a newly discovered reduction or removal of the native exact backend.

The reused immutable baseline is `4b00bc7f`; the selected six source/test files
are mathematically unchanged from the immediate predecessor `00daf69e` (only
a gauge-scope docstring differs). Qualification on the actual candidate gives:

- **1,434 focused assertions pass**: complete pivotal/balancing sets, original
  parent/child values, residual gauge and lineage, empty/positive-dimensional
  outcomes, and the genuine-multiplicity A4 character consumer. Added controls
  cover coupled Laurent equations, negative powers, invalid inputs, exact
  addressability nonresults and observation failures.
- A separate process compares **all** exact returned mathematical values and
  evidence for the original Z3 refinement, matrix A4 character and adverse
  outcomes. Canonical output bytes agree; original fixture bytes are unchanged.
  This is complete before/after comparison, not algorithmic independence.
- The entire `positive_completeness_test.jl` passes, including binomial
  hexagon counts, independent complete-set witnesses, nonbinomial fallback,
  zero/empty strata and progress-failure controls. The process takes **67.41 s**,
  peak RSS **2,795,978,752 bytes**, zero swaps.

Single-process cost observations include startup and complete consumer work:

| Workload | Baseline seconds /peak RSS bytes | Candidate seconds /peak RSS bytes |
| --- | ---: | ---: |
| Character/refinement solver controls | 28.51 /1,298,153,472 | 27.92 /1,277,624,320 |
| Full scalar refinement controls | 34.45 /1,568,686,080 | 32.97 /1,426,538,496 |
| Complete-output comparison producer | 33.48 /1,548,926,976 | 32.02 /1,510,096,896 |

The candidate first row includes 15 additional assertions. These observations
do not establish a general speedup. First attempts exposed one stale test-only
`Solve.emit_spec` call and an optional import-count probe with no observations;
both were corrected without changing mathematical acceptance. Their logs remain.

Across all six executable files the physical change is **186 inserted /231
removed: net 45 lines removed, zero files removed**. The census is now
**455 /214,209**, leaving **155 /94,209** against the unchanged ceilings.
Neither a narrower dependency closure nor this small physical saving supplies
the still-missing sufficient whole-owner replacement plan. No general matrix
refinement/identity, new category, universal completion or P1-A/P1-R closeout
is claimed. High-rank/genuine-multiplicity science remains first after concrete
correctness repairs; the next unit is not an automatic scalar cleanup quota.

Logs, the bounded differential driver and compared outputs remain in
`WORK/theory-character-consumer.smbvEkkr`. The reused baseline/environment are
unchanged. After successful terminal output, the owned compute/observer and
the sole temporary candidate checkout were removed; exact source is recoverable
at `136f6012`. No DB or original scientific result is copied or rewritten.
This is sender-local qualification, not a full pre-push gate, independent
downstream acceptance or remote publication.

## Completed public reads without constructor-catalogue loading — 2026-09-26

Commit `07dae3a4` removes the retained-result owner's module-level dependency
on the complete structured-constructor catalogue. Only fresh completion imports
that catalogue. Retained subcategory reads still check the exact parent and
selected restriction through their existing mathematical owner. The redundant
family lookup wrapper is removed; source/proof/identity bindings, recorded
profiles, file checks and serialized data do not change. No legacy reader,
registry, schema or reconstruction-on-read path is added.

The complete finite-symmetry control suite passes in **3.89 s**, including
three real pointed/product/subcategory terminals. Each is exported again in a
fresh interpreter that asserts the constructor catalogue was not imported;
all complete values and original files agree. Existing changed-spec,
changed-proof, interrupted publication and typed-stage controls still pass.
The full presented-input/public-category suites also pass **63 tests in
71.138 s** (71.52 s process, peak RSS 1,817,018,368 bytes). This invocation
includes native controls and is not the older approximately six-second
consumer selector. Its committed source stayed unchanged throughout the run;
future equivalent full invocations must use the longer observed cost.

A separate fixed-source comparison against `b11523b3` reopens original results
through `export_category_input`, with process launch and reconstruction
forbidden. It compares every canonical output byte, not a selected projection:

| Original result | Rank /maximum multiplicity | Complete F /R coordinates | Exported bytes |
| --- | ---: | ---: | ---: |
| Affine supplied-algebra local modules | 7 /3 | 3,367 /97 | 356,512 |
| Original Z17 source-theorem proof | 18 /17 | 118,101 /0 | 63,524,805 |
| Original-parent nonzero quotient operation | 21 /2 | 705,920 /1,810 | 77,951,818 |

All **21 original files** remain unchanged and all three identity states remain
explicitly `not_computed`. Baseline/candidate complete processes take
**12.28 /12.22 s**, peak RSS **1,569,423,360 /1,558,052,864 bytes**, zero swaps.
These similar costs establish no meaningful speedup. This qualifies the
existing reader, not a new proof of those categories or independent receiving.

The two executable files change by **26 inserted /16 removed lines**: tests
included, the tree **grows by 10 lines** to **455 /214,219**. Removing an
unnecessary dependency is useful architectural work but does not supply the
still-missing **155-file /94,219-line** whole-gap replacement plan. The agreed
ceilings and other owners' responsibilities remain unchanged.

`WORK/theory-retained-reader.cIWgggm2` retains the bounded driver and measured
log. Temporary complete comparison outputs were deleted after byte equality;
the 7.3 MiB selected-source expansion was removed after both processes ended.
Source is recoverable from `07dae3a4` and `b11523b3`. No original DB, shared
environment or other session's worktree was changed; no remote publication or
whole P1-A/P1-R closure is claimed.

## One scalar modular projection with complete consumers — 2026-09-26

Commit `832b73d7` retires the 416-line legacy modular checker and its exclusive
string-input protocol. R5 characterization and the metamorphic/complete-identity
consumers now use the existing canonical scalar N/F/R projection. Required
type flags, fusion-subcategory factorization and twist-vector Galois information
remain; the latter uses already-proved exact phases instead of another root
search. Invalid presentations and unavailable arithmetic remain typed failures,
not an inferred profile exclusion. No completed data are rewritten, and no
compatibility wrapper, new schema or live owner is added. Old replay source is
recoverable at `f22c72c2`.

The complete gauge consumer exposed a real cutover cost: scaled primitive
16th roots became unrelated `RootOf` generators during common-field construction.
The exact formula for `a*x^(2^k)+c`, with rational `c/a>0`, keeps its complete
roots as a positive radius times primitive `2^(k+1)`-th roots. Positive scaling
preserves every real/imaginary root index. The general isolating-root path
remains for other inputs; this is an arithmetic reduction, not a category rule.
All **319 selected polynomials /976 roots** agree with the complete generic
isolating/order reference, including every index and selected canonical
roundtrip. Original modular data, R5 flags/relations and exact invariants agree
on all four original examples. Independent full S-unitarity/Verlinde sums
remain as qualification controls, separately from the production projection.

| Complete consumer | Measured process result |
| --- | --- |
| Exact-field, literal and cyclotomic controls | PASS, 9.43 s /97,337,344-byte RSS |
| Complete root-order and exact modular comparison | PASS, 9.18 s /103,596,032-byte RSS |
| Completeness, unavailable-field and R5 failure semantics | PASS, 5.78 s /398,704,640-byte RSS; includes non-self-dual Z3, symmetric exclusion and invalid R |
| R5 standalone characterization | PASS, 2.53 s /89,194,496-byte RSS |
| All 18 exact relabel/gauge/conjugation controls | PASS, 3.20 s /90,341,376-byte RSS |
| Original complete native gauge/identity consumers | PASS, 107.23 s /1,780,514,816-byte RSS |

The earlier diagnostic gauge run was interrupted while constructing the
redundant common field; it is not a completed timing baseline. After the
reduction, the new 3.18--3.20 s exact control is comparable to the old 2.75 s
string/tolerance control, not a claimed overall speedup. No scientific worker
was interrupted. The full native qualification used fixed selected source;
the final comment/progress edits and additional R5 controls passed separately.

Tests included, this removes **one executable file /429 physical lines net**:
**454 /213,790** remains **154 files /93,790 lines** above the unchanged target.
This is a complete duplicated responsibility removed, not the sufficient
whole-gap plan or whole P1-R completion. No independent source/math assurance
is replaced by agreement with the proposer.

`WORK/theory-modular-owner.DDdZWVW5` retains the finite comparison driver and
qualification/cost logs. The first frozen run stopped on a missing read-only
campaign-input link; adding that input allowed the remaining controls to pass.
It was an isolated test setup omission, not a category failure. The owned
worker/observer are closed; the 11.4 MiB selected source, 52 KiB old-source
expansion and 26,792-byte temporary comparison data were removed after success.
Actual scientific source remains recoverable from the two commits above.
No original fixture or DB was deleted. No full pre-push gate, independent downstream
acceptance or remote publication is claimed.

## Whole-owner replacement decision input — 2026-09-26

The qualified transport replacement `917107d4` over `087cd6ef` has **454 executable
files /213,662 physical lines**, including tests. The regions below partition
that census; they are not overlapping include closures or a deletion budget.

| Physical responsibility region | Files /lines | Replacement boundary |
| --- | ---: | --- |
| Theory/shared Python package, excluding lattice and realization | 110 /51,199 | Actual proposal, completion, proof, identity and retained-read consumers; remove repeated ownership, not their complete denominators |
| Native mathematical owners | 39 /36,558 | Exact fields, constructions, predicates and independent witnesses; an algorithm/representation replacement needs complete mathematical and cost comparisons |
| Native drivers and controls | 63 /22,474 | Private execution protocols and mathematical controls are distinct; current scalar stream replacement removes a protocol, not its independent mathematics |
| Flat scientific/reference sources | 83 /31,092 | Current source-native interpretation, independent checks and scientific controls; obsolete packaging can retire with current complete consumers |
| Realization | 96 /57,202 | Numerical and full-chain owners review their research/execution responsibilities and independent controls |
| Lattice | 12 /2,467 | Full-chain owner preserves the physical-input and independent-interpretation contract |
| Integration | 22 /4,974 | Full-chain owner reviews actual worker/browser consumers and lifecycle; no theory-side replacement framework |
| Operations | 29 /7,696 | Shared owners review actual callers and necessary safety/lifecycle checks; no presumed deletion of operating tools |

The last four regions total **159 /72,339**. If they remained unchanged, the
three theory regions and flat sources, currently **295 /141,323**, would have
to fit **141 /47,661**. Thus theory alone would need to remove about two thirds
of its present executable lines, not merely its private transport wrappers.
This is a concrete joint-planning input, not an impossibility proof or a
proposal to relax the ceilings.

The current native review rules out two unsafe shortcuts. `Witness` combines
untrusted membership proposals with necessary independent Laurent/ideal replay,
zero-stratum and quotient proofs; its entire 5,844 lines cannot be booked as a
retirement. `GaugeClasses` includes full matrix gauge witnesses and scalar
finite-family/refinement orbits, whereas `ScalarIdentity` owns canonical
single-presentation identities. Shared algebraic ingredients do not make these
different propositions interchangeable. Neither whole file is proved redundant.

At the next shared receiving boundary, each owner must identify the successor
for a complete responsibility, the predecessor and exclusive controls it can
actually remove, retained independent mathematics, original-result consumers,
and a measured or source-backed net budget. Theory supplies the exact return,
proof and category-meaning checks; full-chain coordinates shared consumers and
the numerical owner supplies its own replacements. Use the existing receiving
packet and reports, not a new audit registry or per-file approval process.
Only combine these **nonoverlapping actual replacements** into a sufficient
whole-gap plan. Do not assign fictional savings merely to make the table fit.

The remaining **154-file /93,662-line** plan is still not established. The
next cross-owner action is that concrete responsibility decision, not another
summary of source counts, a new broad test gate, an unsolicited subagent or a
theory takeover of numerical/full-chain code. Independent high-rank/multiplicity
science and qualified theory-owned replacements continue meanwhile.

## One private scalar return stream — 2026-09-26

Commit `917107d4` replaces the complete private worker handshake, rather than
adding a new transport beside it. Python sends the selected mode and its
private input path; Julia returns one complete exact JSON document. EOF ends
the serial worker. The command envelope, request-result file/marker pair,
explicit close message and their exclusive telemetry are removed. Mathematical
input validation, complete return validation, native diagnostic isolation,
proof witness files, exact parent binding and typed operational failures remain
with their existing owners. No public schema, database format, compatibility
alias, generic supervisor or verifier mathematics changes. Conservative
attempt resume is not broadened.

A fixed-source baseline/candidate comparison covers all six complete returns:
VecZ2 fusion and braiding, an unsupported supplied-parent query, atlas,
main-slice and empty-query output. Every JSON value and mathematical witness
agrees. Complete process costs are **37.67 /37.70 s**, peak RSS
**1,631,715,328 /1,708,408,832 bytes**. This demonstrates preserved results,
not a speed or memory improvement.

| Actual changed-chain control | Measured process result |
| --- | --- |
| Native scalar execution, all request modes, complete F/R, diagnostic buffering, failure and interruption | PASS, 181.48 s /1,725,153,280-byte RSS |
| Persistent attempt and progress, including large exact returns and failed observers | PASS, 67.09 s /1,747,959,808-byte RSS |
| Complete scalar and braided attempts, parent binding and original reads | PASS, 97.83 s /1,693,138,944-byte RSS |
| Native archive identity consumer: three occurrences /two distinct archives | PASS, 52.69 s /1,795,653,632-byte RSS |
| Existing rank-one/VecZ2/R4_010 negative-witness transfer and nonterminal controls | PASS, 131.12 s /1,964,490,752-byte RSS |

The final row checks the current two-query producer, all sibling accounting,
global F proof and full witnesses; it neither restarts rank-four enumeration
nor grants empty-locus authority to a solver response. Seven existing bounded
attempt/resume controls also pass in 56.017 s. Exact JSON rejects truncation,
duplicate keys and floating values; a complete two-megabyte scientific return
is not clipped to a diagnostic display limit. Native two-megabyte diagnostics
remain separate from the scientific channel. Observer failure cannot approve
or reject mathematics.

Executable source and tests shrink by **128 physical lines**, with no file
removed: **454 /213,662**. The whole **154-file /93,662-line** gap remains open.
`WORK/theory-scalar-stream.PxzaPDyM` retains the bounded comparison driver and
three measured logs. After all workers ended, the owned progress terminal,
15 MiB selected-source expansion and 10,513-byte temporary comparison output
were removed. Actual source is recoverable from `087cd6ef` and `917107d4`;
original scientific data and environments are unchanged. Focused source,
lifecycle, privacy and diff checks pass. No full gate, independent downstream
acceptance or remote publication is claimed.

## One complete-input admission path — 2026-09-26

The replacement over `04c36ab2` removes the separate presented-scalar family
and generated-method `scalar-N/F/R` execution profile. Existing complete N/F
and N/F/R profiles already accept both scalar and multiplicity coordinates.
The scientific distinction remains in the complete spec, not in a duplicate
proposal route. Scalar exact predicates and SP2 identity, matrix proof and
unresolved identity, complete zero/unit accounting, declared method rank and
launch resource limits remain. No native mathematics or result format changes.
The old scalar-only rank-16 ceiling is no longer a separate method choice.

Recorded-method inspection is separated from current execution admission.
`read_method` reads untrusted original research; `run_method` and `apply_method`
check the current statement before execution or reuse accounting. A researcher
may explicitly adapt a retired statement through existing `propose_method`
and predecessor fields. No execution alias, automatic migration, inherited
verification or new method-management layer is added. Scalar missing-coordinate
feedback follows actual scalar indexing through the generic N/F/R profile.

A semion result produced on `04c36ab2` reopens and exports identically after
the old execution route is removed, with the live constructor catalogue empty
and process launch forbidden. Its eight original files are unchanged. The
retained reader's existing supplied-spec/proof binding is deliberately kept;
it is not permission to execute an obsolete proposal contract.

The first 26 focused checks pass in 1.367 s; the actual category-input consumer
suite passes 48 tests in 64.012 s. They include scalar positive/negative and
operational outcomes, complete matrix input, method advertisement/adaptation
and read-only public consumers. These are regression controls, not a new
category discovery or independent qualification of unchanged mathematics.
The bounded driver, original control result and logs are retained under
`WORK/theory-presented-profile.5q6DQz`; no checkout or scientific DB was copied.

The full method-development module passes **39 tests in 930.431 s**, including
real native confinement, matrix proof/revision/reuse and selected comparisons.
This is a measured full-module regression cost, not a constructor benchmark.
A subsequent boundary probe reproduced an uncaught UTF-8 decode error in the
new read-only path. Decoding now stays inside the existing typed read failure
boundary; the extended damaged-input/retry control and three history/adaptation
controls pass **4 tests in 0.675 s**. The full module was not repeated for that
read-only correction; no native mathematics changed. All test workers ended.

The ordinary skill validator could not import PyYAML in the available Python
environments. Existing Ruby YAML validates the unchanged two-field frontmatter
and scaffold checks; the changed instructions were reviewed against actual
verbs. No package was installed or shared environment changed.

Self-review: one duplicate execution responsibility is gone, but source and
tests together grow **7 lines**, to **454 files /213,669 lines**. No substantial
physical contraction or speedup is claimed. Stop this unit rather than treating
another nearby profile/helper change as the default next task. The whole-gap
replacement plan and actual receiving remain open.

The maintained theory execution design also contracts **690 → 241 lines**.
It now states current implementation/qualification boundaries and links dated
evidence instead of repeating completed-case timelines and instructions as a
second task queue. R4 localization/zero-stratum/reconstruction conditions,
source-proof premises, finite partitions, complete coordinate requirements and
the original scientific scopes remain. The one incoming historical section
link is preserved. This is documentation maintenance, not executable savings
or another mathematical qualification; Roadmap/checkpoint retain their owners.

## Retired identity declarations and engineering obligations — 2026-09-26

The review on `447cbc15` traces the old engineering tasks through current
proposal/completion, closed proof, identity, retained evidence and consumers.
It does not treat every old task as a first-release prerequisite or every
large source as a deletion candidate.

| Task | Evidence and disposition |
| --- | --- |
| `T-SV-EXEC` | The original implementation ticket is closed: explicit query kinds live in `completion.contract`; scalar construction/complete returns in `completion.scalar`; selection-independent retention in `evidence.scalar_batch`; scoped object/parent/batch proofs in `verification.closed_object` and `local_batch`; requested coverage/quotients in their separate owners. Current attempts and complete supplied matrix methods use these responsibilities, not the retired mixed legacy runner. Existing native qualification, fresh contract/archive controls and actual retained consumers support that boundary. Future research, ordinary defect repair and P1-R remain ongoing, not a perpetual interface-construction task. |
| `AUD-9` | Superseded by the retained-result and separately scoped product/migration boundary. The task asked to fill null fields in historical v2 rows; those are not current research inputs. Original rows must not be rewritten merely to fill an old field. Any selected current membership needs actual identity evidence and a new qualified mapping, under `T-SPINE`/product scope. This is not a claim that the old join or coverage is complete. |
| `T-SPINE` | Remains open/blocked at its original entry-level product coverage, not current source refactoring. The obsolete short-R identity results cannot be promoted by changing pointers. Earlier solver/P1-R notes on this task are not its coverage progress; event 2846 already corrected that misrouting. No remint or product authority is introduced. |
| `AUD-5` | Remains queued. The original approximately 26-second suite is no longer the current scientific-kernel workload. The checked CI configuration runs privacy checks; the supported local push runs scientific checks. Promoting them to remote CI remains the explicit governance/infrastructure decision, not an implicitly authorized deployment or a missing category algorithm. |

Closing the interface ticket does not discharge arbitrary-N completion,
global matrix quotient, independent production-causality or product release.
Those retain their own tasks and authority boundaries. The local/API zero-tool
proposal transport is also retained: its allowed-information contract differs
from the tools-on host, so absence of an active campaign is not evidence that
the two implementations are interchangeable.

Likewise, `verdicts@v1` is still emitted by the documented native batch
classifier. Its output validation is not obsolete merely because the current
search archive uses another boundary. Keep that live external-recognition
contract rather than deleting scientifically meaningful checks by call counts.

The analogous obsolete-framework residue is a closed set of **38 declaration
and schema files**, **282,097 bytes /1,832 physical lines**, now removed:
21 identity-domain declarations, 13 subject/artifact declarations, and four
private identity/spine/origin schemas. Their loaders and proposal-product
consumers were already retired. Static executable, shell, host and schema
reference review found no remaining live consumer. The current Python/Julia
identity owners use their explicit stored mathematical domains without these
tables. No new registry, replacement file or compatibility dispatcher is added.

The original A1 family records and two matrix/refinement mathematical fixtures
mention the old declarations as provenance. They are preserved, not relabelled
or rewritten. Current matrix-polynomial/native-refinement controls extract
the complete mathematical values, not the obsolete registry envelope. The
original A1 source `613ebcf9` is reachable in Git and contains its identity
declaration. All removed files are recoverable from `447cbc15`; the diff is
the exact deletion list. Historical reports and decisions retain their history.

Qualification after removal:

- identity envelopes, independent integer lattices and collision controls pass
  in 1.342 s;
- complete independent matrix-polynomial reconstruction, all 15 unit-position
  masks, six ordered path-join tensors and 15 mathematical/claim mutations pass
  in 4.245 s; the join controls cover 12,101 predicates including genuine
  multiplicity three and noncommutative fusion;
- request/bundle/receipt, normal-return and physical-archive controls pass in
  0.044 /0.041 /0.106 s, retaining quantifiers, duplicates, typed failures,
  root-last publication and no repair of completed evidence;
- five original rank-7/17/18, multiplicity-3/16/17 category exports, actual task
  preparation and worker reads pass in 6.160 s; all 35 original files remain
  byte-identical with subprocess launch, reconstruction and current-source
  lookup forbidden.

The last check reuses the existing driver at
`WORK/theory-release-reconciliation.8SpkYX8N/read_current_consumers.py`;
its new output is `WORK/theory-declaration-retirement.qAcuCT40/current-consumers.json`.
Temporary task inputs clean themselves up. No checkout, category copy, native
proof, model study or independent downstream acceptance is created. Existing
kernel qualification is not rerun for deletion of unused declarations.

Self-review: this closes a finite obsolete-responsibility unit, not the physical
P1-R gap. Executable source remains **454 /213,669** and the unchanged gap is
**154 /93,669**. Do not select more miscellaneous JSON deletion as a substitute
for the still-missing substantial, owner-coordinated implementation plan.

## Streaming retained category inputs — 2026-09-26

Source `0f71a32b` over `6b8d8ce0` removes whole-pool materialization from the
agent's retained-input path. The reader still checks each complete result or
positive primary proof, but yields one input at a time. Listing retains its
public projection; construction and method consumers keep selected inputs.
Default scalar stacking keeps only the ordered parent prefix needed for its
requested slots, while scanning all roots and preserving unreadable-input
accounting. Explicit matrix/NF selections, representation data, proof checks,
result formats and original databases are unchanged. No cache, index, wrapper
or new storage contract is introduced.

The prior code retains all 12 decoded presentations in a 12-root listing,
both with and without structure. The regression control now observes at most
two simultaneously live presentation dictionaries. Deterministic allocation
controls preserve the original identity/result ordering and first requested
pairs, including duplicate occurrences, nonbraided exclusion and later read
failures. Nine focused controls pass in **0.349 s**. This is data-liveness
evidence, not an RSS prediction for every category.

The same five original rank-7/17/18, multiplicity-3/16/17 roots produce identical
plain and structured public inventories before and after. Only the replaced
reader/consumer code changes in this paired comparison; shared mathematical
readers are not independent implementations. The two listings take **1.317 s
/556,728,320 peak RSS bytes** before and **1.227 s /471,777,280 bytes** after.
This is one paired observation, not a general speedup. All five actual category
exports, task preparations and worker reads pass, with **35 original files
unchanged**, no constructor/native launch or current-source dependency.

The fixed `0f71a32b` source passes the complete worker module (**45 tests,
501.504 s**), finite-symmetry controls and three affected method controls
(**356.520 s**), serially in `WORK/theory-retained-stream.UuAAyJTM`.
The method checks cover selected large parents/reports, complete matrix
positive and negative feedback, and authorized untrusted reuse. The launcher
ends with exit code zero; no full G0/G1 or full method-module pass is claimed.
An initial comparison-driver routing error ended before obtaining a paired
result; its failed log is retained separately. The corrected driver uses the
same exact input roots for both implementations. The large original category
proofs and closed model studies are not rerun.

After checking terminal status, the absence of worker children/source users
and a clean source tree, the sole passive observer was closed and the owned
approximately 92-MiB checkout removed. Exact source remains recoverable at
`0f71a32b` and `6b8d8ce0`. Drivers, paired results, original-consumer evidence
and both qualification logs remain, approximately 2.6 MiB. Original categories,
shared environments and other sessions are unchanged. The existing receiving
packet names this bounded delta; sender qualification is not actual receiving.

Physical source grows by **107 lines**: 18 implementation lines and 89 control
lines, with no new executable file. The census is **454 /213,895**, leaving
**154 /93,895** against the unchanged ceilings. This removes an unnecessary
data-holding responsibility and its scaling problem, not the missing whole-gap
replacement plan. This sender-side unit is concluded and handed off; further
listing optimizations are not automatically selected.

## Scalar whole-responsibility decision — 2026-09-26

The finite review on `1de51f91` concludes the proposed nine-source scalar
replacement investigation. The current region is **6,297 lines**, not a
prospective saving. No simpler whole-responsibility successor was established;
**no additional saving is assigned and no rewrite is scheduled from this
investigation**. This is not a proof that every implementation detail is
irreducible. A later replacement needs new source-backed evidence, not the
region's size or the existence of several validation functions.

The actual boundaries explain why the proposed single batch/receipt record
does not by itself replace the current chain:

| Owner | Necessary responsibility not supplied by the next stage |
| --- | --- |
| `completion/contract.py` | Fix query quantifier, profile, exact input/parent and complete ordered materializations, including duplicate occurrences and certificate scope. It also serves completion, coverage, quotient and finite-symmetry consumers outside bounded attempts. |
| `evidence/scalar_batch.py` | Retain and reopen the complete returned inventory before selection; reject missing/aliased evidence and incomplete publication. A completed empty return is not an emptiness proof. |
| `search/scalar_attempt.py` | Record before dispatch, bind the actual invocation and original positive F parent to dependent R, and join ordinary verifier receipts to their complete archived subjects. Selected wrappers are process-local locators, not another saved proof format. |
| `search/bounded_scalar.py` | Account for every ring, every returned F and every proved-parent R batch, including empty/negative branches; bind survivor identities to those occurrences. Whole-ring recovery reuses complete producer work and re-verifies it, whereas completed reads do not compare today's source or execute algebra. |

Python paths are under `prototype/autotqft/`. The source review follows the
fresh and recorded flows, complete summary joins, original-parent identity
consumer, publication failures and conservative recovery. The earlier
35-line summary cut and 128-line private-stream cut have already removed
their respective predecessors; they are not new work or evidence of another
large removable representation. Independent coverage/quotient mathematics
cannot be replaced by a successful single-presentation receipt.

Bounded checks on the unchanged source pass: `scalar_batch_test.controls()`
and `physical_controls()`, `scalar_attempt_test.check_python()`, and six
`BoundedScalarTests` excluding the native dependency-observation control,
together in **27.774 s**. They exercise archive inventory, duplicate/empty
returns, request-before-launch, exact positive-parent joins, corruption,
interruption, complete-ring recovery and read-only completed results.
`prototype/solver_verifier_contract_test.py` also passes. Synthetic worker
controls and rational Python checks are not a new native mathematical
qualification. The already qualified native return/identity/negative-witness
controls above remain unchanged; no native rerun or category copy was needed.

Self-review decision: **conclude**, rather than continue field-level edits or
start expensive replacement tests without a whole-chain benefit. The adjacent
agent-input/feedback review finds no new missing matrix capability in the
inspected public interfaces; its scope is recorded in the
[active-document review](active-documentation-inventory-2026-09-24.md#theory-program-instructions--2026-09-26).
Remaining current-contract reconciliation, actual receiving and the sufficient
owner-coordinated P1-R replacement plan remain release work. The executable
census stays **454 /213,895**, with the full **154 /93,895** gap outstanding.
No science, original result, release requirement or other owner's source is
removed, and no whole-repository completion is claimed.

## One complete product-proposal path — 2026-09-26

Source `fc5e988e` over `4e6227e1` contracts the actual stacking research
consumer. Previously, scalar braided factors created an embedded-factor
parameter and deferred construction to a scalar-only route; matrix/NF factors
already materialized through `search.deligne.product_spec` and used
`search.presented`. Both computed the same tensor-product formulas but had
different parameter, construction, failure-stage and cost-accounting paths.

All products now use the existing complete-data path:
`product_spec -> presented NF/NFR -> ordinary verification -> scoped identity
and retention`. Factor IDs and explicit simple-pair selections remain proposal
provenance; no duplicate factor tables or separate scalar construction protocol
are retained in new product parameters. Default selection remains scalar
braided; matrix/NF products still require explicit selection. The mathematical
materializer, full tensor indices, exact arithmetic and verification predicates
are unchanged. Product cost and operational failures are recorded during
proposal for every profile. Unsupported or failed construction is not a
category refutation, and complete proof remains useful without identity.

The predecessor's builder, validator, stratum/construction documents and
dispatcher entry are removed, together with two exclusive old-protocol tests.
Complete arithmetic, closure, unit, dense Kronecker and adverse controls remain;
the actual worker test now covers scalar and genuine-multiplicity NF/NFR on the
same path. Completed readers do not need the deleted dispatch. Old unfinished
parameters are not a second maintained execution format; their producing Git
revision remains recoverable. No original DB or completed result is rewritten.

Twelve bounded controls pass. Five original rank-7/17/18, multiplicity-3/16/17
inputs also pass actual category export, task preparation and worker reading
in **7.157 s**; all **35** original files remain byte-identical with subprocesses,
reconstruction and current-source lookup forbidden. This reuses the existing
read driver, not a new benchmark or category proof.

The full affected Deligne/presented and selected real-worker suite passes
**51 tests in 254.438 s**, maximum RSS **2,335,064,064 bytes**, zero swaps.
It includes complete multiplicity-two products, NF/NFR profile preservation,
both scalar and matrix public consumers, recorded duplicate comparison,
negative controls and original reads. The complete finite-symmetry evidence
module also passes in **3.50 s**, including three production verticals,
root-last publication and read-without-reconstruction controls.

Ten complete before/after NF/NFR products are byte-identical across rational,
algebraic, rank-16 pointed, matrix/unit and matrix/pointed inputs. A control
using the actual previous product source from `4e6227e1` produces a complete
proved current-format result; current public reading preserves its original
scalar parameter, all values and all eight files with construction and process
launch forbidden. This **8.72 s** control is not an assertion that every older
storage format is supported: retired v2/v3 storage still uses its producing
revision or an explicitly qualified one-time conversion.

Evidence is retained in `WORK/theory-product-input.qYcZDV`: fixed-source
qualification log, terminal status zero, launchers, previous-source control
and original-consumer result. The compute and passive watcher are closed.
The clean **92-MiB** source snapshot was removed after terminal/process/open-file
checks; `fc5e988e` remains Git-recoverable and about **3 MiB** of records remain.
No ordinary full-gate, new model study or independent receiving is claimed.
Lifecycle, scientific-reference (73 bindings), privacy (20 self-tests and
changed files), ledger and diff checks pass. The skill helper cannot start
without PyYAML; its unchanged frontmatter and affected guidance were directly
reviewed, without installing a dependency or claiming a helper pass.

The change removes **140 executable lines**, adds no executable file, and leaves
**454 /213,814**. This is one complete duplicated responsibility, not a
substantial solution to the **154-file /93,814-line** whole-repository gap.
The sufficient owner-coordinated replacement plan, later actual receiving and
release closure remain open. No new mathematical capability, category,
performance speedup or independent verifier qualification is claimed.

Self-review: conclude this product-protocol unit. Another product benchmark
or catalogue addition is not the next default task. Prefer checking whether
the high-multiplicity generated-method input path can reuse already retained
mathematical proof inputs, rather than forcing a method to rediscover them;
establish the actual gap before expanding the contract. The deferred bounded-
enumeration instructions and whole-owner replacement plan remain visible duties.

## Selected scientific/reference responsibility decision — 2026-09-26

The follow-through on `d66f4dc9` establishes no complete replacement for the
inspected flat scientific/reference boundaries. It does not establish that the
whole 83-source region is irreducible. In particular:

- `source_universe.load_source_universe` returns the checked source inventory
  and decoded comparisons together; `prepare_reference_inputs` consumes those
  values. Its source-bound occurrences, roles and exact comparison inputs are
  not redundant with numerical recognition or category verification.
- The complete based-ring fibre shares the primary product-guided search with
  `identity.spine`, but its second fixed-order search supplies a distinct check.
  Structural derivation and independent enumeration reconciliation also have
  different propositions. Common N validation does not replace those proofs.
- The sampled causal-attempt, completeness and solver/verifier controls call
  maintained owners. Their old filenames do not make them exclusive tests of
  a retired protocol. No deletion or projected saving is assigned to them.

The bounded source-universe controls pass in **0.93 s**, including nine
source-role cases, exact mappings, occurrence accounting and corrupted-input
refusal. This is a local fixture check, not a fresh external campaign or new
independent mathematical qualification.

Decision: **conclude this candidate replacement investigation** and complete
the already identified bounded-enumeration instruction duty. The
[instruction review](active-documentation-inventory-2026-09-24.md#bounded-enumeration-instructions--2026-09-26)
corrects an actually removed public entrypoint and overbroad recovery wording;
it does not restart R4. The executable census remains **454 /213,857** and the
unallocated whole-repository gap **154 /93,857**. No source size, documentation
cut or failed replacement proposal is counted as executable contraction.
The sufficient owner-coordinated replacement plan and actual later receiving
remain open. A demonstrated high-multiplicity research obstacle takes priority
over further general audits or speculative cuts at this boundary.

## One generator-derived representation constructor — 2026-09-26

Commit `319fa77e` removes the separate `dihedral` complete-construction
entrypoint and `_dihedral_modules` precursor. The public finite-symmetry route
now calls `group_representation("dihedral", n)`, which owns the charge modules,
complete intertwiners, F/R construction and optional original-gauge group,
module, splitting-basis and metric data. The cheap dense N-only operation
shares that module source; it does not construct F/R. No wrapper, alias,
second proposal format or completed-data conversion is introduced.

The public labels, row-major inclusion basis, complete data and default
ring/category descriptions are preserved. The former low-level generic
dihedral producer's separate renaming and column-major convention are retired,
not maintained as another mode. Current direct callers and native controls
use the public convention. Original completed presentations remain readable
without reconstruction; their producing source remains in Git.

The full-group Reynolds and monomial-generator Hom methods are **not**
interchangeable responsibilities: they have different admissible actions and
proof premises. Both remain, as do the complete F/R kernel, independent full
linear-system oracle, exact group/character controls and all-coordinate
verification. Native fixtures replace obsolete producer-byte fingerprints
with complete source-to-emission equality and the existing full scientific
checks, not newly minted fingerprints. The independent dihedral character
control also covers n=13, used by the native test outside the public window.

Complete before/after comparison passes for all ten public parameters n=3..12,
including dense N, every F/R coordinate and all construction data. The A4
(maximum multiplicity 2), affine degree-5 (maximum 3) and dicyclic n=2/3
complete outputs are also unchanged. These differential checks compare
implementations, not independent mathematical proofs.
The focused proposal, typed-failure, product/subcategory and actual
category-to-lattice task/worker tests pass **36 tests in 45.171 s**.
Six additional complete controls pass in **188.51 s**, maximum RSS
**1,481,293,824 bytes**, zero swaps: original module/character decoding,
full dihedral splitting/recoupling/metric checks, independent generator-Hom
linear systems, positive/negative Python verification, twelve original/gauged
Python/native identity comparisons and complete parent-bound batch consumers.

The native suite initially fails on both the predecessor `0be031cd` and
`319fa77e`: it assumes that the four mathematical progress phases are the
entire event stream. Actual mathematical totals remain **138 /94 /1,846 /356**;
additional coordinate-count and coefficient-home operations explain the
failure. The same control also pins a historical first-counterexample traversal
and an obsolete incomplete-input sentence. This is test-contract drift, not
evidence of a new category failure or missing predicates.

Follow-up `e1d831ae` preserves the full mathematical phases/denominators,
requires exact source/emitter round trips, and replays both scalar-coordinate
and multiplicity-block counterexamples directly. Missing F remains
`INPUT_INCOMPLETE`, never a mathematical refutation. Auxiliary events,
traversal order and explanatory wording do not define scientific acceptance.
The analogous gate controls already compare selected operations' actual
start/return events rather than a sealed event list; they need no change.
No trusted verifier, mathematics or category output changes in this follow-up.

The final native suite passes in **36.67 s**, maximum RSS
**2,068,348,928 bytes**, zero swaps. It checks complete A4 and affine matrix
N/F/R, adverse/incomplete cases, the three dihedral and three dicyclic scalar
controls, full pentagon/hexagon verification and symmetric classification.
The frozen production tree is `319fa77e`; the exact tested control file matches
`e1d831ae`. Lifecycle, 73 scientific-reference bindings, privacy and diff checks
pass. The full development gate and independent receiving were not rerun.

Together the changes remove **78 executable lines**, no files added or
removed: **454 /213,983**, still **154 /93,983** above the unchanged whole-repo
ceilings. This is a small completed responsibility replacement, not a new
high-rank capability, demonstrated speedup or sufficient whole-gap plan.
Conclude this unit; do not allocate another wrapper/gauge optimization by default.
The high-multiplicity research chain, actual receiving and owner-coordinated
whole-responsibility plan remain the release priorities.

`WORK/theory-representation-owner.3zrUWjsH` retains approximately **156 KiB**
of compressed logs, launchers, comparison drivers and terminal statuses,
including the initial test failures. All workers and passive watchers ended.
Two 92-MiB source snapshots and disposable comparison JSON/control copies were
removed after process/open-file checks; actual sources remain in the three Git
commits above. Reproduction regenerates the temporary before/after inputs
through the retained drivers. No original DB, proof, shared environment or
other-owner working material was changed.

## Explicit-zero N boundary repair — 2026-09-26

The PR #89 characterization finding reproduces on local base `7b93d0e2`:
semion with all eight N triples passes modular projection, but R5 sends its
zero rows into the positive-sparse based-ring identity kernel and fails. The
four-row encoding succeeds; the two complete modular projections are equal.

Following the entire proposal/completion/verification/identity/retained-input
chain finds three additional manifestations, not a new mathematical obstruction:

- the all-label finite-abelian-group check counts stored rows instead of
  nonzero coefficients, losing valid downstream group enrichment;
- the cyclic/finite-abelian near-group check makes the same assumption,
  including genuine multiplicity greater than one; and
- original-gauge D(A4) quotient gauging compares N row lists rather than their
  complete coefficient values. The old function rejects an actual complete
  rank-14/multiplicity-2 parent after adding a legitimate zero row.

The common N-row reader now belongs to `evidence.category_contract`. It checks
every row's labels, exact integer type, nonnegativity and unique coordinate,
then returns positive coefficients without mutating the source. The existing
spec@v1 numeric convention is unchanged; all current exact consumers require
integer literals. Complete-schema checks, N-only group/near-group predicates,
fusion-structure queries and the gauging parent comparison share this reader.
R5 already receives fully checked input from modular projection and only forms
the required sparse mathematical view; it does not repeat category validation.

The analogous complete-scalar identity path already normalizes explicit zeros
after checking the original input; it passes the initial dense/sparse control
and needs no repair. Native spec parsing, complete coordinate accounting,
Deligne construction, fusion grading and physical pointed interpretation also
already distinguish zero coefficients from support. The positive-sparse
canonical-ring kernel contract remains unchanged. Recorded constructor-output
counts and original-byte proof bindings are not relaxed into mathematical
equivalence comparisons. No stored category, reference or identity is reminted;
no source/version lock, compatibility layer, schema or acceptance path is added.
Required zero-valued F/R entries are not filtered.

### Qualification and limits

- **24 focused tests pass in 0.776 s**: dense/mixed/sparse synthetic N-only
  group and near-group inputs (through rank 14/multiplicity 13), malformed/duplicate zero rows,
  changed nonzero N, complete scalar/matrix intake, independent fusion-group
  and grading controls, and actual proof retention, task preparation and
  lattice-worker reads. Retained files and full supplied N/F/R stay unchanged.
  The final small scalar receiving control uses the existing qualified Python
  route; an earlier native version also passes its 15-test selection in
  32.948 s. No mocked category proof is used.
- The complete `completeness_semantics_test.py` passes. Its new controls
  compare full modular projections and characterization for semion,
  Fibonacci, Ising, toric code and the non-self-dual Z3 fixture, under partial
  and full zero-row expansions and reversed row order. Invalid inputs retain
  their typed rejection; existing unavailable/profile-exclusion controls pass.
- `db_schema_test.py` passes its **96 complete scalar/matrix NF/NFR coordinate
  oracles and 115 off-contract controls**, including required zero F/R entries.
- The full canonical-layout/identity suite passes **89 cases**, complete
  envelopes, independent lattices and the rank-16 group ring in **10.76 s**.
- The actual D(A4) parent-binding control passes in **7.960 s**. A constructed
  full parent, partial/dense zero rows and reordered N reach the same lineage
  boundary; altered N/F/R and malformed zero rows do not. The larger D(S4)
  output is deliberately not rebuilt: its mathematics is unchanged.

The broader selection exposes one pre-existing test failure on the same base:
`PresentedScalarTest.test_refusals_precede_any_candidate` locks an obsolete
error sentence. It now checks the typed `ParameterRejected`/`IncompletePresentation`
chain and the exact missing F coordinate/count. The first new consumer test
also initially misread a paginated response as complete JSON and expected a
checker-specific exception for a float rejected earlier by serialization;
those test mistakes are corrected, not hidden by weakening acceptance.

This is a concrete P0 correction and shared-boundary simplification, not a new
category, speedup claim, general completion algorithm or whole P1-A/P1-R
closeout. The source/test delta adds 150 lines, no files: **454 /214,133**;
the unchanged whole-repository gap is **154 /94,133**. No new source snapshot,
environment or retained data copy was created during this initial local
qualification; disposable test roots clean up.
Lifecycle, 73 scientific-reference bindings and diff checks pass.
That qualification did not run full G0/G1, fresh D(S4) coherence or independent
receiving. Publication and the subsequent review are recorded separately below.

### Publication and post-push review

The repair is backported without unrelated sender development. Ordinary
fast-forward pushes preserve the existing PR history and dependency order:

| PR | Published head | Native pre-push result | Gate and push elapsed |
| --- | --- | --- | --- |
| #89 | `a75d6337` | PASS | 40 min 02 s |
| #90 | `8580dda2` | PASS | 41 min 00 s |
| #91 | `4a6b1355` | PASS | 42 min 27 s |
| #92 | `29ce19ac` | PASS | 42 min 08 s |

All four remote heads are confirmed. #87/#88 need no repair and are unchanged;
all six PRs subsequently pass independent re-review and are merged on main
`a115350a`, exactly the reviewed `29ce19ac` tree. Their GitHub privacy checks
pass. The [publication return](theory-incremental-receiving-2026-09-24.md#published-receiving-return--prs-8792)
records the merge commits. #92 additionally records the repair and qualification.
The receiver-owned `6fb80af8` checkout is untouched. The local-only stale
presented-input wording correction depends on later sender work and is not
backported. The published repair's net executable change is +4 production and
+141 test lines, with no new file; this is a correctness repair, not P1-R
contraction.

The new theory-owner review follows supplied N through construction, complete
verification, structural enrichment, characterization/identity and retained
category-to-lattice reads. No new actionable defect is found within that scope:

- On actual published #89, real Rep(A4), rank four/multiplicity two, obtains
  complete native N/F/R proofs for both 19-row sparse and 64-row dense N.
  Exact proved-parent matrix comparison and witness replay return
  `EQUIVALENT`. Public reads preserve all five original files per result and
  the complete supplied presentation, with subprocess execution forbidden.
- On actual published #92, the 15 group/near-group and real retained-reader
  controls pass in 0.167 s. Full completeness semantics pass for five complete
  categories, including mixed/dense/reordered N. All 96 complete-coordinate
  oracles and 115 off-contract controls pass. Invalid or duplicate zero rows,
  changed nonzero coefficients and required zero F/R entries remain checked.
- The final stack and exact outbound diffs preserve each receiving boundary;
  there is no new hash lock, schema, compatibility path or category reminting.

These are repair-owner review results, not a new independent approval, generic
completion proof, novelty, physical qualification, fresh D(S4) proof or whole
P1-A/P1-R closeout. Prior independent reviews apply to their recorded heads.
Return to the selected high-multiplicity method-consumer question, not another
generic normalization framework or unrelated optimization.

All four gate/push jobs and the matrix review terminate successfully. Their
passive watchers are closed. After clean-tree and open-file checks, the two
92-MiB temporary source worktrees are removed; the exact sources remain
recoverable in the published Git commits. `WORK/theory-zero-n-publication-xXYsDGX5`
retains approximately 380 KiB of compressed logs, terminal statuses, launchers
and the small matrix review driver. No original DB, proof, environment or
other-owner worktree was changed.

## Standalone witness-sweep retirement — 2026-09-27

The finite cut after `4e29f3e3` removes `prototype/jl/witness_replay.jl`
and its three exclusive campaign/replay environment names. This old CLI
scanned directories and wrote diagnostic rows; it did not own the complete
family denominator or the current proof-consumer boundary. The only remaining
current instruction referring to it was the witness-replay skill. Source,
dynamic-include, guide and retained-report searches found no current executable
consumer. No open process consumed the removed primary-worktree file.

Its scientific responsibilities already have maintained owners:

- `verification.scalar_coverage.FUSION` / `BRAIDING` bind the exact request,
  complete returned inventory, positive members, required parent and witnesses.
- `Witness.replay_pentagon`, `replay_pentagon_strata` and `replay_hexagon`
  reconstruct and check the selected mathematical certificates.
- `scalar_coverage_integration_test.py` exercises complete Vec(Z2) atlas,
  Fibonacci main-slice and Vec(S3) empty-R consumers, including adverse
  premises, mutated witnesses and retained reads without fresh algebra.

`Witness.jl`, `SparsePoly.jl`, `Solve.jl`, the C8 owner and its complete consumer
test are unchanged. No exact predicate, independent mathematical method,
original proof or DB was removed. Historical scanner behavior remains available
at its producing Git revision; it does not require a second current protocol.
The corrected skill documents implemented trace-form distinct-point counting,
the full selected denominator and the remaining common-mode equation-builder
boundary. Replay is not an automatic independence or validity upgrade.

Short solver/verifier contract and environment controls, lifecycle inventory,
skill validation and diff checks pass. The affected complete native coverage
test on frozen `637cb3df` also passes: **275.64 s**, maximum RSS
**2,089,844,736 bytes**, zero swaps. All three complete chains above pass,
including their bad-premise, mutated-witness and original-read controls.
This is qualification of retained responsibilities, not a new category or
fresh proof of all historical campaigns. The separate ordinary gate frozen
at `e21fdd25` qualifies the earlier structural-selection change, not this later
retirement.

Net executable removal is **1 file /118 lines**, leaving **453 /214,287**.
This is a bounded obsolete-protocol cut, not a sufficient plan for the remaining
whole-repository gap or P1-R closeout.

After terminal, clean-source and open-handle checks, the owned 92-MiB checkout,
empty temporary directory and one passive observer are removed. Actual source
is recoverable at `637cb3df`; `WORK/theory-witness-coverage.ZxBCZ7` retains
the compressed log, exit status and launchers. No scientific database,
environment or other owner's task is changed.

## Standard-library seed-optimizer replacement probe — 2026-09-27

**Do not adopt this replacement.** The current near-group phase refiner reaches
the numerical target on 6/13 selected inputs, whereas the installed
`mpmath 1.3.0` multidimensional `findroot` reaches it on only 3/13 and takes
longer. No production source, exact checker or dependency changes.

This tests a complete replaceable proposal responsibility, not a deletion of
unique mathematical methods. The original [constrained-seed study](z14-constrained-seed-route-audit-2026-09-02.md)
already showed that a faster linear-first route lost phase-route survivors.
The new probe compares one Z5 control and every one of the twelve Z14
base-branch orbit representatives (covering all 36 labelled bases), with the
same selected phases and self-inverse sign. This is a finite numerical
algorithm comparison, not exhaustive seed search or a category census.

Both sides use 256-bit input approximations, a 72-bit maximum-complex-residual
target, at most 80 iterations and 4,500 residual evaluations per input. The
Python probe additionally has a 60-second per-input exploration bound; no
case hits it. The complete complex residual denominator is 41 for Z5 and 239
for each Z14 input. Before solving, every Python residual agrees with the
frozen native calculation within `2^-210`; no equation is sampled or removed.
The library's internal working-precision guard is its own implementation, not
an assertion of algorithmic equivalence with the native damped optimizer.

| Selected denominator | Native phase refiner | Library Newton refiner |
| --- | ---: | ---: |
| Z5 control | 1/1 numerical survivor | 1/1 |
| Twelve Z14 representatives | 5/12 | 2/12 |
| Total residual evaluations | 6,941 | 4,519 |
| Total solver-section seconds | 24.935 | 50.580 |

The library loses `z14-plus-14-p1-q27-c1`, `p1-q27-c2` and `p3-q25-c3`.
These are numerical failures of this method/seed choice, not nonexistence
claims. Its successful outputs are numerical approximations, not exact source
solutions, complete F data or verified categories. Algebraic recognition and
all exact source/category checks would still be required before adoption.

The [library documentation](https://mpmath.org/doc/current/calculus/optimization.html)
supports overdetermined systems but does not promise global convergence.
The installed implementation uses a Newton/line-search route, whereas the
current owner uses regularized damped least squares and separate structured
parameterizations. Those are different search dynamics; a standard package's
availability is not evidence of an adequate whole-responsibility replacement.
Stop this candidate, rather than add a second adapter or automatically tune it.

Actual modules are unchanged between frozen `e21fdd25` and `3161aacf`. The
probe reused the structural gate's immutable checkout; no new source copy or
environment was made. The native process, including branch preparation and
export, took 37.23 s /1,054,130,176-byte maximum RSS; the Python process took
50.77 s /39,026,688 bytes, both with zero swaps. These process scopes differ
and are not a full pipeline speed comparison. Both fit the memory policy;
lower Python RSS does not compensate for lost survivors and higher solver cost.

`WORK/theory-seed-library.oIn0yK` retains the bounded drivers, compressed numeric
inputs/log, terminal status and all thirteen result rows. Its worker and one
observer are closed. Actual source remains recoverable in Git; original proofs
and DBs are unchanged. No source saving, replacement qualification or whole
P1-R closeout is claimed.

## Retired proposal-to-Spine experiment — 2026-09-27

The change after `bd05a0e7` retires the complete unused
`BasedRingCanonicalSpineAdapter.jl` bridge and its exclusive downstream
compatibility tests. Source, dynamic-include and tracked-contract review finds
only that test as a caller; current scalar identity consumes its checked layout
directly. The adapter supplied no accepted-result reader or independent proof.
It and its historical experiment remain recoverable at `bd05a0e7`; original
data and historical reports are unchanged. There is no replacement wrapper.

The SAT/LRAT generators, independent Python/Julia reconstruction and replay,
canonical normalization and its adverse controls remain. In particular, the
first 61 lines of the normalization control still check both primary choices,
the full canonical action and rejection of reordered or incomplete minimizers.
Only the old adapter's second translation/validation path is removed. This
does not retire the entire canonicalization cluster, collapse independent
assurance, or establish LRAT admission into the current identity consumer.

The pre-cut normalization/adapter controls pass in **6.553 s**. After the cut,
normalization passes in **1.247 s**, and the direct native scalar identity
control passes in **6.076 s**, including exact identities, relabelling,
complete coordinates, NF/NFR, batching and inert failed observers. The full
Python SAT control passes its **115 rings /375 canonical primary choices**;
the LRAT control passes its independent parser/replay and normalization
selection. Its optional native proof-production/reference-checker portion is
explicitly unavailable with the configured environment, not a pass. No fresh
E3 evidence, historical rank-31 proof, full gate or category rerun is claimed.

One executable file and **193 physical lines** are removed: **452 /214,191**,
including tests. The full **152-file /94,191-line** gap remains. No extra
checkout, environment or persistent scientific data was created. Conclude
this bounded retirement; it is neither a high-multiplicity capability gain
nor a sufficient whole-responsibility replacement plan.

## Existing-library constructor eligibility — 2026-09-27

At theory source `1ce62c67`, a bounded experiment evaluates
[TensorCategories.jl](https://github.com/TensorCategories/TensorCategories.jl/tree/5e55c0cf938e8902d36033dc670b0365d34e0e42)
as an alternative complete mathematical constructor, not a replacement for
trusted acceptance. The isolated project uses TensorCategories 0.7.2 at that
revision, Oscar 1.8.2, Nemo 0.56.1 and Julia 1.12.6. It reuses the package
cache and installs additional library dependencies there; the qualified
project, verifier, runtime agent grants and production dependencies are unchanged.

The actual consumer is `Rep(A4)` over the exact cyclotomic field of order three:
`representation_category` -> `skeletonize` -> complete F/R export -> the existing
`closed_object` braided verifier -> persistence and reopening. No missing-data
solve, new acceptance adapter, schema or evidence store is introduced. The
library's explicit
[Bonderson symbol convention](https://github.com/TensorCategories/TensorCategories.jl/blob/5e55c0cf938e8902d36033dc670b0365d34e0e42/src/TensorCategoryFramework/SixJCategory/FusionCategory.jl#L1831)
maps its left/right multiplicity indices to the existing matrix specification;
the historical column-major dictionary is not interpreted by a naive key
permutation. Values use an exact positive-imaginary third root of unity and
the existing exact codec, never floating-point recognition.

The library produces rank four /maximum multiplicity two, with **19** nonzero
N channels, **178 F /22 R coordinates**, including unit coordinates and **50
zero F /2 zero R values**. The unchanged native verifier proves the complete
braided presentation, including both hexagons on all 94 path-space blocks.
Its nonunit domain is the same size, 123 F /15 R, as the existing constructor's
domain. This is not byte equality or a proved gauge equivalence between the
two presentations, a novelty result, or physical qualification.

| Complete existing consumer | Result | Fresh acceptance seconds |
| --- | --- | ---: |
| Existing generator-derived Rep(A4) | `PROVED` | 27.602 |
| Library-derived complete matrix presentation | `PROVED` | 27.362 |
| Library output with one nonunit F entry removed | `INPUT_INCOMPLETE`, 122/123 F entries | 18.264 |
| Library output with the rho-rho-to-unit R entry changed to 2 | `DISPROVED`, explicit matrix hexagon failure | 27.480 |

All four original execution records reopen successfully. The library also
passes its own exhaustive exact pentagon and both-hexagon checks; those do not
replace our independent ordinary consumer or its additional predicates.
The four-consumer process takes 101.58 seconds, reports 2,003,140,608-byte
maximum RSS and zero swaps. No full gate or model study is rerun.

On this one case, the existing Python construction takes **0.050 s**. Library
skeletonization takes **15.378 s**, its own coherence checks **0.812 s** and
complete export **0.720 s**. The successful library process, including loading,
group/field initialization and JIT work, takes **56.27 s**, maximum RSS
**5,241,995,264 bytes**, zero swaps. These are measured first calls, not a warmed
throughput comparison or a high-rank extrapolation. The preceding first-load
attempt takes 307.12 seconds including dependency precompilation, then stops
on a probe-only namespace mistake before constructing a category. Correcting
the probe to call `Oscar.alternating_group` resolves it; this is not a library
or scientific defect. Installation time is not included in those measurements.

**Decision:** the existing complete-data boundary accepts this external
genuine-multiplicity producer without new framework code. Do not adopt it as
the replacement for `completion/representations.py` on this evidence. That
owner additionally handles twisted/coherent constructions, selected doubles,
quotient lineage and same-gauge group/module/basis delivery, none qualified by
this experiment. The library's
[generic characteristic-zero Hom implementation](https://github.com/TensorCategories/TensorCategories.jl/blob/5e55c0cf938e8902d36033dc670b0365d34e0e42/src/Examples/GroupRepresentations/GroupRepresentations.jl#L881)
also uses a dense generator-equation system; it does not by itself preserve
our selected charge/monomial reductions. This source observation is not a
measured large-case performance verdict. Its pentagon/hexagon methods alone
are not the complete input, rigidity, invertibility and retained-proof owner.

Conclude this candidate, without an automatic larger benchmark, production
adapter or new receiving obligation. Reopen for a named missing construction
or credible whole-responsibility replacement, not to accumulate known cases.
No executable file/line saving is claimed; the whole-gap plan remains open.
`WORK/theory-library-probe.eWudmEom` retains the small drivers, project/manifest,
complete inputs, four original execution records and logs. The worker and its
single observer are closed; no extra source checkout was created, no canonical
DB was changed, and no other owner's project or worktree was modified.

## Direct independent N consumer — 2026-09-27

On `9a67d50a`, the remaining Atlas N-coordinate decoder and its physical schema
have only their exclusive test consumer. Current F/R verification, independent
C6/C7, retained results, registry data and launch/gate instructions do not use
that protocol. The independent dense left-regular N checker **does** have a
current consumer: `negative_test.py` distinguishes valid alternative rings from
false category acceptance. Removing that mathematics would weaken assurance.

Retire the complete unused decoder/schema, not the independent checker. Its
consumer now passes labels, unit, explicit dual labels and the complete dense
integer tensor directly. The mathematical predicate AST from rank/index
construction through the final verdict is unchanged. The old wrapper's unique
mathematical/domain controls move into the existing negative battery; tests of
the retired encoding/schema do not survive as another compatibility interface.
Malformed coordinates still raise an input error, not a refutation. Every zero
cell, arbitrary-size integer and noncommutative product remains in the domain.

Qualification:

- The predecessor's complete coordinate battery passes in 0.14 s; its actual
  F/R/N negative consumer passes in 1.21 s, maximum RSS 87,785,472 bytes.
- All **6,561** rank-two tensors with coefficients in `{0,1,2}` have byte-equal
  complete returns against the predecessor, including the first failure witness.
  This is a test denominator, not an enumeration/category-existence claim.
- All **81** complete perturbation records from the actual consumer agree:
  80 rejections and one valid alternative based ring. No F/R verdict changes.
- The new combined battery also preserves explicit-dual, nonfirst-unit,
  relabelled noncommutative S3, arbitrary-label, `2^100` multiplicity and 14
  malformed/inexact-domain controls. It passes in **1.27 s**, maximum RSS
  **87,834,624 bytes**, zero swaps. No general speedup is claimed.
- Current complete-input/schema controls pass: 96 scalar/matrix N/F or N/F/R
  coordinate cases and 115 off-contract refusals. Lifecycle classification
  passes at 277 claim-scoped, 172 live and one historical source.

Two executable files and **417 net executable lines**, including relocated
tests, are removed; the 116-line unused schema is additional non-executable
contraction. Census is **450 /213,900**. No source/environment copy, persistent
test output, new format, completed-DB conversion, native change, full gate or
new receiving claim is introduced. Deleted source remains recoverable from Git;
historical Atlas experiments use their producing revision. Necessary existing
scientific data and current completed-result readers are unchanged.

End this finite replacement. Sparse-library tuning of the independent N
algorithm was considered but not selected: this boundary has no demonstrated
high-rank workload requiring it, and keeping the distinct mathematical oracle
is more useful than introducing a second optimization experiment. This cut
neither supplies the missing whole-gap plan nor closes later receiving; do not
reschedule its packaging audit or make another low-rank pilot a release gate.

## Compact exact tensor automorphisms — 2026-09-27

Against `5e2388a0`, the actual N-identity consumer unnecessarily constructs the
full automorphism list required by the stronger F/R context. Replace the custom
product-guided isomorphism DFS with exact coloured graphs, complete
[igraph/BLISS generators](https://python.igraph.org/en/main/api/igraph.GraphBase.html#automorphism_group)
and SymPy's deterministic
[permutation-group order, orbits and stabilizers](https://docs.sympy.org/latest/modules/combinatorics/perm_groups.html).
The tensor lexicographic-minimum search is retained: a graph canonical label
would not preserve its mathematical payload or existing BR/SP2 addresses.

Each nonzero ordered cell `(a,b,c,n)` is a vertex coloured by its exact integer
coefficient, with three separately coloured ports attached to the respective
object vertices. The unit has its own object colour. A tensor bijection lifts
uniquely to a colour-preserving graph bijection, including repeated indices;
conversely such a graph bijection preserves every cell and implicit zero.
For two tensors, compare exact coefficient multisets before using local colour
indices. A graph isomorphism `f` and the complete source automorphism group `G`
then give the whole isomorphism fibre `fG`. Neither graph equivalence nor N
identity establishes category validity or F/R equivalence.

N-only callers retain generators and exact group order. The existing layout
search uses stabilizer orbits without expanding the group; its minimizer count
still checks the group order. Complete-context and fibre consumers expand all
actions on request, retaining the previous product-guided presentation order,
source pullback and detached public values. There is no second implementation
left as a fallback, new protocol or result conversion. The independent
fixed-order DFS, exhaustive small-layout oracle, native scalar identity and
selected SAT/LRAT evidence retain their distinct assurance roles.

Qualification completed before adoption:

- **96 complete contexts** agree with the predecessor, including the full
  ordered action and source pullback: 92 small named/non-ring controls and four
  larger controls. They include noncommutative S3, D4/Q8, genuine-multiplicity
  Rep(A4), products, shuffled labels/unit, zeros and coefficients of size `2^70`.
- The committed **1,024 complete-fibre comparisons** cover every rank-two binary
  tensor, two relabellings and two target units, against direct permutations of
  every tensor cell. A distinct-integer palette control prevents false matches.
- The existing **89 exhaustive-layout comparisons**, complete rank-16 action,
  independent isomorphism control and **115-ring /375-primary SAT** checks pass.
  N-only rank-16 identity succeeds while full-group expansion is forbidden;
  the complete-context consumer still returns all **20,160** actions.
  The final cold-cache layout suite passes in **5.04 s**, maximum RSS
  **124,026,880 bytes**, zero swaps. Its rank-16 context takes about 0.3 seconds;
  the earlier warmed 0.1-second test observation is not a cold benchmark.
- Graph/group/fibre backend failures propagate as operational failures, not
  an empty mathematical fibre. Observer failures do not change answers.
  Actual complete-category retention with missing/allocation-failed graph
  dependencies passes and reopens as `COMPLETE_VERIFIED_IDENTITY_UNRESOLVED`.
  The full finite-symmetry consumer takes **5.47 s**, maximum RSS
  **118,210,560 bytes**, zero swaps, including its three real production paths.
- One original retired-profile scalar category and four original matrix
  positive/invalid/incomplete records reopen through current public owners.
  All **28 original files** stay unchanged, with subprocess creation forbidden;
  the scalar category's full public export matches its recorded original.

| Complete context, same inputs and payload | Predecessor | Candidate |
| --- | ---: | ---: |
| `(C2)^4`, rank 16, 20,160 actions | 3.2590 s | 0.3812 s |
| Same ring, shuffled source order | 3.2646 s | 0.4122 s |
| `Rep(A4) × C3`, rank 12/max multiplicity 2 | 0.00815 s | 0.00509 s |
| Same product, shuffled source order | 0.00549 s | 0.00499 s |

These are whole Python context calls, not F/R verification times. The four-case
comparison process takes **7.74 s**, maximum RSS **190,808,064 bytes**, zero
swaps. Tiny inputs are not uniformly faster: aggregate small-call time changes
from 0.0204 to 0.0492 seconds, including the candidate's first 0.0286-second
library setup. No high-multiplicity category search speedup is inferred from
these N-only timings.

The rank-32 `(C2)^5` full lexmin probe is explicitly **unfinished**: the owned
probe was interrupted after **132.58 s**, maximum RSS **107,806,720 bytes**, zero
swaps, while processing layout cells. The separate group-only control obtains
order **9,999,360** and checks each generator on every N cell; that is not a
rank-32 canonical identity, F/R proof or new category. Do not automatically
continue larger lexmin runs or add an unrelated optimization project.

The initially selected whole `complete_scalar_test` run is **not a pass**.
Eight complete F-only identities, the nine-occurrence F batch, eight phase
controls and twelve rational parent/gauge controls finish successfully. The
run is then deliberately interrupted at **1,077.95 s**, maximum RSS
**3,132,309,504 bytes**, zero swaps, during the forced native S3-double
comparison. The one-second stack sample identifies FLINT's unchanged
`fmpz_mat_hnf_transform` / `fmpz_mat_hnf_pernet_stein`, after the native N context
has returned; this is not evidence that the new graph kernel stalled.
The full module's remaining large native comparisons are not claimed.

The affected S3-double N context is separately equal to the predecessor,
including all **48** ordered actions. Its current complete Python F/R identity
also equals the previously retained independent native kernel in
`WORK/theory-eisenstein-scalar-AR4RcidG/primary-public/quadratic-s3-double-science.json`.
The full-kernel comparison and validation take **18.74 s**, maximum RSS
**1,533,820,928 bytes**, zero swaps, without launching a subprocess or changing
the original record. Reusing that already qualified result avoids turning an
unchanged native algorithm's full recomputation into a new release requirement;
it is not a fresh native qualification or an end-to-end speed comparison.

The remaining affected consumer selection completes in **197.22 s**, maximum
RSS **1,790,541,824 bytes**, zero swaps: `check_original_gauge_consumers`,
`check_explicit_zero_n_batch` and `check_braided_batch_transport`. It preserves
full original/gauged/opposite-braiding results, invalid and incomplete inputs,
both NF/NFR explicit-zero profiles, occurrence order without deduplication,
selected/native mixed batches, malformed-return refusal and deadline behavior.
This is the selected three-function qualification, not a retrospective pass
of the interrupted whole module. Environment, lifecycle, 74 registered
scientific references, 393 local documentation links and the 20-case privacy
self-test also pass; no full G0/G1 or model campaign is rerun.

Dependency adoption uses an isolated CPython 3.12.13 environment with all
**13 ordinary pins** and **two optional SAT-evidence pins** checked. The first
adoption command mistakenly installed igraph/texttable in the previously
configured shared environment. After its owned test exited, only those two
new packages were uninstalled: both are absent and all **11 original pins**
still match. The theory worktree now selects the independent environment in
ignored local configuration; other owners' source/project files are unchanged.
The separate trial-only package copy is removed, recovering about 5.5 MiB;
the selected environment remains a maintained dependency, not disposable staging.

The old DFS responsibility is retired in the same change. This is not a
physical contraction: the producer has five net additional lines, and the
whole executable delta is **+85 lines /zero files**, chiefly scientific and
adverse controls. Census is **450 /213,985**, still **150 /93,985** above the
unchanged ceilings. No new verifier predicate, category format, hash/version
lock, completed-DB conversion or current-source requirement for old reads is
introduced. The existing architecture, operating instructions and receiving
packet describe the new dependency and unchanged mathematical contract.

End this finite kernel replacement. Necessary comparison inputs/outputs,
small driver and compressed diagnostics remain at
`WORK/theory-ring-automorphism.rK3DtN`; the producing comparison source is
`5e2388a0`, recoverable in Git. All owned qualification processes and temporary
test roots are closed. No full checkout copy or category DB was made.
Do not promote the unfinished rank-32 lexmin into an automatic next task.
Actual downstream receiving, the sufficient whole-owner P1-R replacement plan
and all-active documentation reconciliation remain open; local qualification
does not close any of them.

## One independent C6 request — 2026-09-27

Against `130cf507`, the two current C6 consumers are the complete Ising and
R4_005 A1-even controls. Both discarded the implementation snapshot after
testing it against itself; the executor never consumed that snapshot or the
per-F/R transport sidecars. Retire that unused responsibility, its private
schemas/identity helpers and exclusive tests. Other source-retaining owners
actually consume their recorded implementation and are not changed.

`build_input` now returns one immutable exact byte request; `run_kernel`
decodes it once, passes those bytes to the native driver and checks the result
against that same decoded input. There is no separately mutable document,
self-digest or transport-copy view to keep synchronized. This structurally
removes the two-view error described in the
[earlier input-binding repair](independent-scalar-input-and-s2-qualification-2026-09-11.md#defect-and-bounded-repair).
Source artifact bindings, exact R-to-F parent equality, complete scalar
domains, checked strict-unit projection, duplicate/empty-input refusal, every
original occurrence and native proof accounting remain. Harmless request JSON
whitespace is not a mathematical defect. Invalid bytes are refused; absent or
failed execution remains operational, not category refutation.

The Julia driver and independent Atlas F/R algorithms are unchanged. The
builder's mathematical request and canonical kernel bytes retain their
existing formats. Historical snapshot production is recoverable at its Git
revision, not maintained as a compatibility API. Retained original source
evidence is neither deleted nor checked against today's source.

| Complete affected qualification | Result |
| --- | --- |
| 40 complete V4/bicharacter NF/NFR inputs, plus invalid supplied F and R | Predecessor/current request and kernel equality; all positive outcomes, failed-F child skip and failed-R verdict preserved; all 41 F /42 R occurrences retained, five distinct F executions |
| Actual old/new independent-kernel comparison | 18.65 s total, maximum RSS 899,563,520 bytes, zero swaps; about 6.62 s per native batch, no speedup claim |
| Full Ising solve /ordinary verifier /independent verifier /identity consumer | 59.39 s, maximum RSS 1,706,311,680 bytes, zero swaps; two byte-equal four-table emissions, eight independent result occurrences, two fusion identities |
| Full R4_005 A1-even consumer | 54.42 s, maximum RSS 1,780,547,584 bytes, zero swaps; complete 30 N /335 F /23 R, ordinary/independent proofs and both fixed SP2 identities |
| Original selected S2 independent evidence | Four F /six R occurrences reopen; original request, kernel, runtime, implementation, index and 17 recorded source components remain readable; all 22 files unchanged with subprocess creation forbidden |

The committed cheap controls retain source/reference and mathematical parent
failures and cover immutable input, malformed exact JSON, missing runtime,
failed process and absent output. The retired snapshot's self-comparison is
not replaced with another assurance wrapper. Lifecycle classification and
scientific-reference checks pass; no new source/environment copy, category
format, DB migration, full release gate or model run is introduced.

This unit removes **144 executable lines /zero files**, including changed
tests. Current physical census is **450 /213,841**, still **150 /93,841** above
the unchanged whole-repository ceilings. Necessary comparison input, old/new
kernels, runtime, small producer script and compressed logs remain under
`WORK/theory-c6-request.XdzCnrtK`; predecessor source is `130cf507`. Temporary
request directories are disposed on process return. Original S2 evidence
remains at `WORK/theory-m3-independent-AKIcykkc/s2-complete-evidence`.

End this finite contraction. Do not continue with a blanket source-snapshot
purge, a larger low-rank campaign or a fresh native mathematics qualification.
The outstanding owner-coordinated structural replacements, actual receiving
and all-active documentation duties remain open; this focused retirement is
not whole-P1-R closeout or new high-rank capability.

## One refinement representation boundary — 2026-09-27

Against `9bc4bb19`, eight scalar refinement entrypoints each reconstructed
one-dimensional F/R blocks or Gram matrices, checked the same scalar packaging,
then delegated to existing multiplicity-capable mathematics. Their sole
production caller was `ScalarRefinements`; the other callers were three native
control scripts. The selected replacement removes that repeated adaptation
responsibility rather than adding a shared wrapper or compatibility alias.

`ScalarRefinements` now lifts its completely verified scalar N/F/R parent once
at intake, then directly calls the retained matrix `*_v2` predicates. Scalar
F/R remain available to the scalar gauge/identity algorithms; their domain is
not extended. Direct predicate callers supply exact blocks and Gram matrices.
All **67 retained top-level `Verify` function bodies are byte-identical**;
only the eight adapters and their exports are removed. This is not a new
theorem, general matrix child quotient or compatible-metric existence solver.

The controls call the actual retained predicates, using two small scalar-input
builders in the existing untrusted matrix fixture module. No predicate wrapper
is moved into tests. Every prior scientific assertion site remains; only the
deleted scalar adapter's exclusive `N>1 → UNSUPPORTED` assertion is retired.
Actual genuine-multiplicity controls remain required.

| Complete affected native suite | Passing assertions | Process wall time |
| --- | ---: | ---: |
| Pivotal, balancing, Drinfeld and complete-block predicates | 92 | 13.125 s |
| Complete character extraction, independent replay and stabilizer/lineage | 109 | 27.982 s |
| Exact metric and unitary-ribbon witnesses | 77 | 19.566 s |
| Complete scalar consumer and original mathematical results | 1,325 | 32.249 s |

All **1,603 assertions pass in 92.922 s** of sequential Julia process time.
They include Rep(A4) multiplicity two and GL(2) non-unitary gauge, the complete
Cuntz identity metric, Yang–Lee/semion/Fibonacci conventions, malformed or
missing coordinates, failed observation, positive-dimensional nonresults,
rejected candidate metrics versus nonexistence, non-ribbon children, rank-one
empty tables and all original Z3 parent/child identities, counts and lineage.
The retained Z3 fixture is read byte-for-byte unchanged; no scientific fixture
changes. This qualification is not a controlled speed comparison or full
release gate.

The test-inclusive net is **262 executable lines removed /zero files**:
physical census **450 /213,636**, still **150 /93,636** above the unchanged
ceilings. No source/environment copy, schema, data migration, model call or
persistent run output was created. The creator-owned temporary test root was
removed after success. Current architecture, operation, refinement and
receiving guidance use the surviving boundary.
Lifecycle, ledger, all 74 scientific-reference bindings, changed local links,
20 privacy controls, the intended-file privacy scan and diff checks pass.

End this finite contraction. Inspection of membership-search paths and old
control filenames did not establish another redundant mathematical owner;
those live proof obligations remain. A sufficient nonoverlapping whole-owner
replacement plan is still theory's design duty, not replaced by this small
cut or transferred to the receiver. `4d964adc` and later increments remain
unreceived; scientific framework qualification and joint release are distinct.

## Direct reviewed source interpretation — 2026-09-27

Against `9025c030`, both AnyonWiki record readers executed a semantic-policy
schema, Git object/diff/ancestry reconstruction and duplicate document binds
at every session construction. The source universe already owned the selected
snapshot, occurrence attachments and actual source-byte bindings. The reviewed
source conventions need direct implementations, not another configurable
runtime authority. Leaving this path in place was the concrete alternative;
sharing a new semantic loader would keep the redundant responsibility.

Both parsers now implement the reviewed T/F/absence, icon, scalar-coordinate
and source-scope conventions directly. They still independently reconstruct
the complete projection from bound raw bytes. This retires 21 top-level
protocol/diagnostic functions across the readers, the unused 468-line schema
and exclusive synthetic-history fixtures. Thirty-one retained top-level
helper bodies are byte-identical. The original
`sources/anyonwiki_native_claim_semantics_v1_candidate.json` is unchanged;
its original Git-object replay remains available at the producing revision.
It is research evidence, not a current reader option. No source-universe
implementation, external data, category, stored result or public format changes.

Qualification uses the actual pinned source, with no copied checkout or DB:

- Stream all **2,745** complete old/new projections and both independent
  outcomes: **353 rings, 989 listed categories, 993 archive occurrences and
  410 ring-level modular-data rows**. Exact recursive values/types agree,
  including **110,930,318 raw bytes**. The comparison takes **27.893 s**,
  maximum RSS **470,122,496 bytes**, with no persistent output copy.
- The unmodified full integration consumer reconstructs and independently
  replays all **5,393 source items /2,745 occurrences**, then interprets,
  checks and accounts every record. Its original **11,367 source assertions,
  2,470 absences and 993 packaging entries** remain. **23.55 s process wall**
  (**22.605 s harness wall**), maximum RSS **416,350,208 bytes**, zero swaps.
- All **891 exact field/type mutations** still reject. Fresh source-only
  sessions read every fixture channel with Git history and the unrelated
  concept page absent, while subprocess launch is forbidden. Changed ring,
  listed and aggregate source pages reject in both readers; missing source
  remains operationally unavailable. Immutable-cache, restored-first-read,
  derived-file independence, duplicate/unknown fields and malformed-token
  controls remain. The complete source-universe fixture/replay suite passes.

The same comparison observes session setup falling from **1.491 to 1.077 s**
(primary) and **1.474 to 1.084 s** (independent); stream costs are effectively
unchanged. This is one interleaved observation, not a broad performance claim.
The main gain is removal of a redundant execution dependency and its code.
Source negatives are not nonexistence proofs, blank is not false, decimal
symbols are not exact algebraics, and ring S/T does not prove a category.

Test-inclusive executable net: **906 lines removed /zero files**; the retired
schema is additional non-executable deletion. Census **450 /212,730** remains
**150 /92,730** above the unchanged ceilings. Temporary fixture/source-universe
outputs were cleaned by their owners; no persistent experiment material was
created. Affected architecture, operating and receiving guidance use the
surviving path. No new model run, native mathematics campaign, full release
gate, publication or independent receiving is claimed.

Lifecycle coverage, all 74 scientific-reference bindings, task ledger, three
changed local links/anchors, 20 privacy controls, the intended ten-file privacy
scan and diff checks pass. No other owner's source or running task changed.

End this complete protocol replacement. The sufficient whole-responsibility
plan, active-document reconciliation and actual receiving remain open; the
size reduction is not whole-P1-R completion or new high-rank capability.

## Retired Singular timing-calibration protocol — 2026-09-27

Against `f452c401`, `empirical_eta` already refused to forecast opaque algebra;
it only summarized historical durations grouped by a caller-supplied label.
Its separate validator, file loader, configuration options and estimate
envelopes added no actual internal observation. Retaining that protocol was
the concrete alternative, not a prerequisite for scientifically honest progress.

Retire the whole calibration path and its exclusive controls. The existing
watcher directly reports actual native events, phase accounting, finite-loop
counts, rolling trends and side-by-side observations. Unknown Singular total
work remains unknown; finite-loop projections retain their stated assumptions.
No mathematical kernel, category format, original result or native log changes.

Both complete focused suites pass before and after the cut. All **49 retained
parser/analysis/watcher function and class bodies** outside the three changed
CLI/render functions remain identical. Read-only comparison of the retained
R4 exact-GB coverage and toric determinant traces preserves all **80 events**,
including **four native observations /three windows** in the first trace and
the explicit no-native-observation state in the second. Complete CLI JSON
projections agree after removing only the obsolete estimate envelope; all
**72,835 original bytes** remain unchanged. This comparison takes **0.105 s**
and reruns no algebra. Live partial-tail, phase-shift, stale-log, file-replacement,
finite-progress and malformed-event controls remain in the focused suites.

The test-inclusive net is **222 executable lines removed /zero files**;
census **450 /212,508**, still **150 /92,508** above the unchanged ceilings.
No copied source/environment/DB, persistent output or heavy task is created;
temporary test roots are removed. Operating guidance and the existing receiving
packet describe the retirement. This is a small complete protocol retirement,
not high-rank scientific progress or a sufficient whole-P1-R replacement plan.
Lifecycle, all 74 scientific-reference bindings, ledger, changed receiving link,
20 privacy controls, the intended ten-file privacy scan and diff checks pass.

## Bounded theory storage-producer review — 2026-09-27

Full-chain's `storage-producer-review-handoff-2026-09-27.md` requests a bounded
theory check, not an assumed defect or cleanup. Against theory `6eb70211`, use
the existing current-format D(A4) archive at
`WORK/theory-current-storage.osMhZNP0/categories/a4_control`: rank 14, maximum
multiplicity 2, complete **497 N /62,317 F /539 R**, with identity uncomputed.
The seven original files contain **5,557,339 bytes**. No source checkout or
environment is copied; no category is constructed and no proof is rerun.

The bounded driver exercises retained reading, public category export,
selected retained-method input, two repeat exports, actual lattice-task
preparation and two independent actual lattice workers. Every one of the
14 advertised resources is read completely through the public paginated tool
(2,493 pages per worker). The complete exported values and every original
artifact agree; original archive and prepared-task bytes remain unchanged.
Subprocess launch, construction and new verification are forbidden during the
probe. These are deterministic consumer checks, not live-agent research or
fresh mathematical qualification.

| Boundary | Files | Logical bytes | Observed writes |
| --- | ---: | ---: | --- |
| Original complete archive | 7 | 5,557,339 | None |
| Retained read, public/repeated export and retained-method selection | 0 new | 0 new on disk | None; complete views are in memory |
| Prepared lattice task | 15 | 19,880,700 | Each task resource and its manifest |
| Each of two lattice-worker input snapshots | 15 | 19,880,700 | One complete task snapshot each |
| Original plus task plus two workers | 52 | 65,199,439 | 19,880,700 distinct whole-file content bytes; 45,318,739 repeated content bytes |

The repeated materialization is at full-chain's existing **S4** task/role
boundary, not a new theory read-side defect. These logical totals do not
measure exclusive physical allocation or recoverable disk space. Different
scientific roles can still need durable independent files; this result does
not justify deleting them, hard-linking writable consumers or removing proof
members from the category's public resources.

A further measured cost is serialization: `category.json` is **14,250,654
bytes**, while compact JSON encoding of the same complete recursive value is
**5,557,874 bytes**. The **8,692,780-byte** difference is formatting, with exact
decoded equality and no omitted coordinates or metadata. This is a concrete
input to the full-chain producer repair, not an applied change or measured
physical saving. Evaluate compact serialization at the machine-generated
category boundary with its actual readers; do not change the shared display
formatter blindly. Private clones can reduce physical copying but do not
remove formatting overhead or the logical repeated resource views.

Static tracing also checks the analogous complete-proof producers:
`finite_symmetry.run_real` publishes a finite set of named category members
and referenced sidecars; `persist_closed_execution` writes its bound receipt
members once per target. Neither recursively packages a research history.
The existing optional separate proof output retains its own positive, negative
or operational outcome, and is not authority to rerun a proof during reading.
That trace is not a dynamic qualification of every producer/source mode or a
proof that every separate retained output is necessary. The chosen D(A4)
source parameter is small; larger presented-method input duplication and
long continuation histories were not measured here. No speculative retention
policy or second storage framework is introduced.

Full-chain's report now describes local S4 corrections and **258 selected
tests, 256 passing /two optional skips**, on its working increment over
`64e99a6e`. That is the owner's reported qualification, not a theory rerun or
acceptance of the dirty working tree. Receive its coherent committed change
at the affected category/task/worker boundary when available. Numerical S1–S3
corrections and accepting later theory `4d964adc` remain separate duties.

The local **10,973-byte** driver/summary record is
`WORK/theory-storage-producer.fvDlnB` (`probe.py`, `summary.json`); retain it
until receiving, then reassess with its creator. Temporary task/worker copies
are already removed by the driver's temporary-directory owner. All original
scientific evidence and other sessions' work remain unchanged. No executable
source changed: census remains **450 /212,508**. This closes the requested
bounded audit and returns its findings; it does not close P1-A, whole P1-R,
independent receiving or the still-required whole-responsibility plan.
Lifecycle coverage, 74 scientific-reference bindings, task-ledger validation,
the two new report links, 20 privacy controls, the five-file intended diff and
the retained driver/summary privacy scans pass. No full gate is rerun.

### Separate result and complete proof — 2026-09-29

Against `a6efafeb`, inspect the existing genuine-multiplicity method study at
`WORK/theory-tensor-basis.TE72fbzj/worker`, not a new constructor run. Its positive
D(A4) output has rank 14, maximum multiplicity 2 and complete
**497 N /62,317 F /539 R**. Reopen the positive category result, positive complete
execution and negative complete execution through their current owners; also
read both positive public category views. Subprocess creation is forbidden.
The read-only check takes **1.408 s** and preserves all **32 original files**
byte for byte. This is recorded-evidence qualification, not fresh algebra.

| Existing output | Files | Logical bytes | Distinct responsibility |
| --- | ---: | ---: | --- |
| `validations/0001` | 7 | 10,528,694 | Complete category with candidate, parameter and construction provenance; identity remains uncomputed |
| `verification/0001` | 6 | 6,251,873 | The same positive execution with its full recorded implementation/runtime and auxiliary proof inputs |
| `verification/0002` | 6 | 6,251,845 | The original discriminating negative execution, with no successful category result |

The two positive roots share exactly three whole artifact members—spec,
receipt and kernel—totalling **5,019,385 bytes**. Their receipt and complete
subject bytes agree. The proof root additionally supplies the recorded
implementation (**743,768 bytes**), runtime observation (**1,278 bytes**) and
standalone splitting basis (**487,442 bytes**). The result's four other members
total **5,509,309 bytes**, including original proposal/construction context;
the public proof-only view correctly does not invent that provenance.
Auxiliary mathematical values can also occur nested in the proposal. These
are logical byte totals, not exclusive physical allocation or reclaimable space.

This is not two independent mathematical validations. `run_real` retains the
complete execution before identity/result publication; negative outcomes and
later-stage failures need not produce a successful result. The worker records
that original proof separately, and retained matrix comparison requires its
complete execution closure. The compact result is independently useful to
category/task consumers but is not a substitute for that closure. Conversely,
a proof-only input does not recreate the result's construction provenance.
These roles are exercised by the existing matrix method/retained-parent
controls, not inferred merely from directory names.

**Decision: preserve the current two bounded outputs.** Content overlap alone
does not establish duplicate responsibility or justify a new cross-root
resolver, writable hard links, delayed proof retention, deletion of original
proofs or removal of source evidence. No demonstrated whole-path cost warrants
that protocol change here. This does not prove every future output copy useful;
reopen the decision for a measured workload or a complete replacement that
preserves both consumers and failure boundaries.

Conclude this check without another gate, source copy, persistent probe output
or known-family campaign. Executable source remains **450 /212,472**. The
near-group braiding obstruction and original D(A4) C2-action questions already
have scoped results and are not substitute release work. Fixed-candidate
receiving, shared semantic review and a sufficient owner-coordinated whole-P1-R
structure/scale decision remain open; this preservation decision neither
supplies that plan nor closes the first-release goal.

### Public input layout and unpaged navigation metadata — 2026-09-29

On `f37ef1e3`, trace supplied proposal, completion, original proof/result,
`category_input`, task preparation and actual lattice-worker reads. Use the
already completed rank-7/max-2 [Galois category](theory-search-campaign-review-2026-09-22.md#galois-transport-versus-unitarizability--2026-09-29),
with **133 N /9,360 F /148 R**; no new category construction or verification.
Subprocess creation and fresh closed-object execution are forbidden. The
complete-result and proof-only roots retain all **13 original files** unchanged.

| Measured public path | Complete result | Complete proof only |
| --- | ---: | ---: |
| Compact exported JSON | 2,399,274 bytes | 985,338 bytes |
| Prepared `category.json` | 6,477,591 bytes | 1,930,439 bytes |
| All prepared task payloads | 8,945,382 bytes /14 resources | 2,976,922 bytes /9 resources |
| Public export, median of three | 0.129 s | 0.031 s |
| Task preparation, one observation | 0.213 s | 0.071 s |
| Actual exact 2-by-2 R query, median of five | 0.014 s | 0.005 s |

The result's `source_parameter` occupies **1,411,621 compact bytes**, including
the same **974,690-byte** presentation and **436,450-byte** arithmetic proposal.
`lattice_task` also stages the original parameter as a separately indexed
resource. This is genuine repeated representation, not an independent proof.
It is not equivalent to removable evidence: the public view promises the
original parameter, the pointed reference-study consumer uses it, and prepared
task reopening checks it. Other construction parameters need not contain the
output category at all. The proof-only path deliberately lacks this provenance;
its smaller size does not justify silently substituting it for a complete result.

**Do not change the public layout for this workload.** Original source and
proved subject have different roles. Actual R-block and single-coefficient
responses are only **1,226** and **533 bytes**, and lattice revisions already
reference rather than copy the category. These measurements do not demonstrate
a whole-path bottleneck warranting a new reference protocol or historical-task
migration. They are bounded observations, not a general scaling guarantee or
exclusive physical-storage accounting.

There is, however, a concrete research-usability defect in the shared
`realization/resource_read.py::text_page`: selected dictionaries return **every
key** in `member_keys`, outside the text page allowance. Through the actual
lattice worker, selecting `complete_presentation.F` with `characters=1`
returns one text character and **9,360 keys /318,554 total response bytes**.
Selecting an N array returns its count, not all entries; a direct exact R leaf
also remains small. The issue is unpaged dictionary navigation metadata, not
failure to preserve the complete mathematical data or an expensive verifier.

A second bounded reproduction invokes the shared reader directly on original
spec bytes. It reproduces **318,436 bytes** for one selection and **2,547,608
bytes** for eight selections even with an eight-character aggregate text
allowance. The same behavior occurs in the observed full-chain working tree
at `64e99a6e` with its uncommitted `resource_read` changes. That is a narrowly
observed dirty-source result, not acceptance of those changes or a claim about
remote freshness. Its ongoing storage-snapshot work does not alter the paging
function. Source inspection identifies the same reader in lattice proposal,
comparison, proposal checking and numerical study; only the category/lattice
worker and shared function were dynamically exercised here.

**Bounded handoff, not a parallel implementation:** full-chain owns the shared
reader and is already editing it. Theory supplies this reproduction and the
original matrix data. Agree the coupled change there before editing shared
source. Enumerate keys as a selectable paginated value through the existing
reader; keep response metadata bounded to structural information such as the
container type/count. Reuse the existing pagination and authorization boundary,
without a new category schema, per-role workaround, arbitrary key truncation,
filesystem lookup or mathematical limit. Complete keys and exact values must
remain obtainable. Controls should cover a large F map, empty/small maps,
long/Unicode keys, multiple selections, malformed JSON, exact large integers
and unchanged original/task bytes. Receiving checks the actual role consumer;
small text alone is not a bounded complete response. This finding adds a
concrete P1-R repair, not another generic audit or fresh science campaign.

The analogous theory `method-development.read_method` intentionally returns a
whole selected method, not a paged document. Reading the retained D(A4) C2-action
method gives **33,473 bytes**, or **65,096 bytes** with its selected **31,566-byte**
report, including **15,630 helper bytes** and **9,845 source bytes**. All
**27 original method files** remain unchanged. An initial probe confused the
experiment's file path with its public reference and was correctly refused;
the corrected public-reference read succeeds. This is not the same page-limit
defect, and no new method-read wrapper or blanket pagination obligation follows.

Evidence is `WORK/theory-input-layout.uAdJDNOU`: three small drivers and their
JSON results. The main read-only probe takes **2.30 s**, with **180,109,312-byte**
maximum RSS and zero swaps. Disposable tasks/workers are removed on exit; no
source/environment copy or background computation is created. Executable
source remains **450 /212,472**. No proof, stored category, public layout,
fixed receiving cutoff, production code or other-owner worktree is changed.
The navigation repair and owner acceptance remain open; this audit does not
close whole P1-R or establish a sufficient structure/scale plan.

All **eight** existing selected navigation, role-isolation and category-reference
controls pass; they do not cover the reproduced large key-list expansion.
The ledger, lifecycle inventory, four added links/anchors, checkpoint JSON,
20 privacy self-tests and six changed-file privacy checks pass. No full G0/G1
rerun is needed or claimed for this documentation-only repository delta.

## Direct quantum-group construction data — 2026-09-27

Source `896408d6`, against `0cc4c372`, retires the complete A1/SO(5) primary-output
protocol. Its self-reported coverage counts, producer Boolean flags and exported
root/q-factorial bookkeeping were copied or checked by the native driver,
completion, proposal wrapper and independent checker. They supplied no separate
mathematical authority. The successor returns complete `spec@v3` directly;
completion owns one scalar completeness check and the selected fusion domain,
while the ordinary exact verifier, scoped identity and evidence owners remain.
The removed API has no compatibility wrapper or replacement schema.

Python still owns parameters, process/error handling and evidence. The A1 and
SO(5) exact native kernels remain distinct from their verifier. SO(5)'s full
associativity and orthogonal-matrix guards remain; only their unused counters
leave. Independent A1 qualification now takes `LEVEL SPEC.json`, derives its
own standard root and every exact formula coordinate, and checks full N/F/R,
monodromy, canonical twist, pentagons, hexagons and classification. Producer
metadata is not an input to that proof. Neither the public level-1–4 selection
nor general positive-integral-level construction is changed.

The before/after SO(5) comparison preserves all **58 N /725 F /47 R** values
and their canonical serialization. Direct A1/SO(5) intake and eight wrong-domain
or missing-coordinate controls pass in **7.84 s**, peak RSS **576,126,976 bytes**.
Five selected parameter/worker tests also pass, including malformed native
output and operational constructor failures through the actual worker. No
failure is promoted to a mathematical negative.

The fixed source runs in one `tmux` worker with one observer and a reused
qualified environment. Whole A1/SO(5) controls pass in **189.94 s**, peak RSS
**2,157,019,136 bytes**: all four original complete A1 members and four crosspaths,
independent formulas, twists, exact identities and L0 joins; four mathematical
defects and twelve noncanonical coefficient controls; the level-five generation
and source-environment controls; and complete SO(5) verification, identity,
wrong-R rejection, missing-F refusal and retained reopening. All **33 original
member/crosspath files** remain unchanged. Retired root/bookkeeping-field tests
are not current scientific obligations; the actual root/gauge and complete
formula checks are preserved.

The real worker's missing-dependency failure and successful same-input retry
pass in **5.94 s**, peak RSS **617,316,352 bytes**. The complete R4_005 A1-level-seven
even-subcategory consumer passes in **67.55 s**, peak RSS **2,096,726,016 bytes**,
with full **30 N /335 F /23 R**, independent C6, SP2 and no-regeneration/adverse
controls. This is the existing selected R4 consumer, not a new rank-four census.
The changed batch-identity consumer passes in **107.86 s**, peak RSS
**2,152,710,144 bytes**, including selected/native/mixed coefficient fields,
relabelled inputs, every repeated occurrence and malformed/deadline controls.
The complete native progress consumer passes **42,898 assertions** in
**52.79 s**, peak RSS **2,024,161,280 bytes**, including scalar/matrix unit and
coefficient-coordinate premises. All measured runs report zero swaps.

Read-only qualification uses the already-converted standard pointed and D(A4)
records: **15 files /6,833,283 bytes** remain exact, with every byte of **29
resources /2,746 pages** passed through actual category/task/lattice-worker
consumers. Time is **4.04 s**, peak RSS **321,683,456 bytes**. Construction,
subprocess creation and fresh verification are prohibited. The initial input
selection encountered an older, already-retired storage format and stopped
before consumption; no reader compatibility or new migration is introduced
for this source-only replacement. Original historical quantum-group data are
preserved, and their full mathematical values are checked separately above.

The net change removes **189 executable lines**, zero files; census is
**450 /212,383**, still **150 files /92,383 lines** above the unchanged ceilings.
This is a whole protocol retirement, not the sufficient whole-repository plan
or a measured universal speedup. No full gate, model study, new category,
physical qualification, independent receiving or publication is claimed.
The bounded comparison, original SO(5) input, drivers, compressed logs and
terminal status remain in `WORK/theory-quantum-direct.pqq4Uj` (**160 KiB**).
The successful worker and its observer have ended; the owned **92 MiB** source
checkout and empty temporary directory are removed. Actual source remains
recoverable at the named Git commit; no original DB or other-owner task changed.

## Qualification-driver replacement selection — 2026-09-27

The bounded inspection against `9b8726dc` does not qualify a whole-driver
retirement. In the selected current consumers, `mult_control_test.py` checks
the mathematical representation reductions and cocycle obstruction;
`matrix_fusion_scheme_test.jl` evaluates the complete symbolic equations
against an independently constructed point and compares scalar/matrix equation
generation. The closed-object and contract controls check acceptance, parent
binding and operational nonresults. These are different propositions, not
interchangeable checks merely because they all use Rep(A4) or current kernels.
This is not a claim that all of those files are irreducible.

No file or projected saving is assigned to that inspection. It did expose the
separate confined-probe deadline defect, repaired through the existing process
owner in `3278507d`; its [qualification](method-development-loop-2026-09-17.md#runtime-preparation-shares-the-research-deadline)
does not retire mathematical controls. The current **450 /212,557** still lacks
a sufficient nonoverlapping whole-responsibility replacement plan. Further
work needs an actual simpler successor and complete consumer comparison, not
another blanket test deletion, literal duplicate scan, package-cache trial or
claim that small execution repairs close the physical gap. Independent later
receiving and all-active-document owner review remain separate open duties.

## Matrix research assurance responsibilities — 2026-09-28

This unit over `90e3fbde` addresses the full-chain owner's common-test
coverage proposal. This is scientific-assurance/test-ownership work, not a new
category algorithm, an authorized gate reduction or the missing whole-gap
contraction plan. The alternative inspected was the complete supplied-data
path: its presented constructor already passes complete coordinates through
without a missing-data solve. No speculative replacement of that path or new
model/near-group study follows.

The existing matrix-method control combines ordinary complete verification,
coefficient coordinates, splitting certificates and cross-session reuse in
one six-case function. The update separates two scientific responsibilities
using one shared test consumer:

| Independently executable control | Required assertions |
| --- | --- |
| `test_complete_matrix_worker_proofs_and_negative_feedback` | Ordinary rank-four/multiplicity-two NF and NFR; missing-coordinate feedback and explicit revision; fresh complete proof with unknown identity; complete original reads and actual lattice task/worker consumption; substituted candidate/proof refusal; invertible wrong-F and wrong-R data rejected by pentagon and hexagon respectively |
| `test_matrix_coefficient_splitting_inputs_and_reuse` | All six former cases: the original near-group NF and representation NFR coefficient inputs, zero-F/zero-R failures, complete splitting and inapplicable-splitting fallback, exact auxiliary evidence binding, original reads, explicitly authorized fresh reuse and later counterexample feedback |

The two new faults act on genuine two-dimensional fusion blocks. In the
selected representation gauge, `F(3,3,3;1)` is the identity and `R(3,3;3)` is
the exchange matrix. Multiplying only the selected block by two preserves
invertibility and unit coordinates. The test requires the *actual retained
kernel* to identify pentagon/hexagon failure, and requires the unchanged F
proof to pass before the wrong-R failure. Zero matrices alone can test
noninvertibility but cannot establish these coherence-sensitive guarantees.
Neither negative refutes the fusion ring or the existence of another F/R.

One test helper drives the existing Worker, verifier and consumer; it adds no
production abstraction or new acceptance path. Generated fixture programs now
assemble their spec and optional inputs directly, replacing chained textual
substitutions. Complete original cases and assertions remain executable.
Specialized C7, scalar, exact-field, coordinate, source-theorem and confinement
controls keep their own responsibilities; the basic matrix loop cannot replace
them. An independent polynomial/path control is separate from receipt reopening.

The whole affected module executes **54 tests without skips** on one frozen
source: 53 pass; the new wrong-braiding subtest fails because its assertion
expects `hexagon` but the kernel records `matrix hexR (3,3,3,1) entry (1,1)`.
The recorded `MATRIX_HEXAGON` failure and the native residue check confirm the
intended mathematical counterexample. Correcting only that expected diagnostic
to `matrix hexr` and rerunning the entire four-case ordinary matrix control
passes, including the unchanged-F `PROVED` assertion and actual receiving.
The complete module takes **1,443.70 s /2,123,399,168-byte peak RSS**; the
corrected control takes **114.62 s /2,133,573,632 bytes**. Both have zero swaps.
The other 53 tests are unchanged and are not rerun after this assertion-only
correction. This is affected-scope qualification, not a new full G0/G1 pass.

Static comparison retains all 72 assertion expressions from the predecessor
compound test. The independent polynomial/path control also passes: six full
ordered tensors and 12,101 predicates, including multiplicity three and
noncommutative fusion; 595 strict-unit predicates and all 15 unit masks; full
independent polynomial/action reconstruction and 15 claim/mathematical mutations.
Lifecycle/self-tests, 74 scientific-reference bindings, 20 privacy controls,
scoped privacy, ledger and diff checks pass. No original DB, fixture,
other-owner worktree, gate selection, verifier predicate or public schema changes.

`WORK/theory-matrix-controls.3NyyX8` retains **124 KiB** of compressed original
and corrected logs, summaries, launchers and both source patches against
`90e3fbde`. The completed snapshot was reused for the assertion correction only
after the first worker exited. Both workers and the passive observer are now
closed; the 92 MiB temporary source is recoverably moved to trash. Ordinary test
proofs use disposable roots, not new permanent DB copies. The executable delta
is **+30 lines /zero files**, yielding **449 /212,472**: this improves assurance
responsibility and removes textual fixture assembly, not physical P1-R size.

The theory review agrees with assigning common tests by scientific guarantees,
not whole-module discovery or elapsed time. A later gate proposal must retain
independent exact-number, completeness and scoped-identity assurance, plus
operational nonresults and real shared consumers. This unit does not approve
dropping those checks, accepting the receiver's unfinished tree or weakening
any mathematical predicate. Full-chain owns the eventual combined test/gate
change and records its actual receiving separately.

## One retained near-group proof — 2026-09-27

The replacement against `6e9abdb4` removes the complete dedicated near-group
generation/archive protocol, not its mathematical capability. The existing
closed-object proof already retains exact source, complete N/F and verification
evidence. `completion.cyclic_near_group` now returns unverified spec bytes;
ordinary verification/retention owns the result; `identity.cyclic_near_group`
projects the proved source, finite orbit and N-checked invertible coordinates
or partitions an explicit selection. The method worker consumes that same
identity owner. No new schema, compatibility wrapper or second writer replaces
`generation.json`, the outer source/spec copies or `IDENTITY.json`.

Source equations, complete F binding, independent Julia/Python orbit comparison,
generic coherence controls and full braiding checks remain. The finite source
orbit and selected-partition functions are unchanged, including their complete
denominators. Exclusive generation/archive tests retire; current mathematical,
method and public-input controls move to the verification qualification module.
The newly direct constructor also fixes relative-path interpretation at its
boundary: native execution and returned-file reading use the caller's paths.

Eight original readers agree on every complete N/F value, exact source, source
orbit, subject/receipt and checked group coordinate, including four rank-17/
maximum-multiplicity-16 inputs. Three selected partitions agree with the prior
owner, and the actual high-multiplicity worker preserves its three candidates
and two classes. A generic positive proof without the source theorem is still
refused by the source view. All **153 original files /138,466,769 bytes** remain
unchanged; no backend or current-source lookup occurs. Time is **26.15 s**, peak
RSS **485,638,144 bytes**, zero swaps. An initial test-driver comparison used
JSON lists against in-memory edge tuples; canonical serialization resolves that
driver-only failure without changing production values.

Qualification finishes on 2026-09-28. Fourteen focused Python controls, both
identity CLIs, lifecycle checks, 74 scientific-reference bindings, scoped privacy
and diff checks pass. The caller-path regression also fails on the preceding
boundary and passes after correction. Complete native qualification takes
**658.09 s**, peak RSS **2,085,404,672 bytes**, zero swaps: full cyclic and V4+4
construction/proof/read controls, exact proposed coordinates and bad sources,
six source-theorem/ordinary/malformed/incomplete/nonresult cases, actual confined
method feedback and selected partition, and positive/false-R hexagon controls.
All 16 ordinary receipts are recorded in the local test summary. Construction
and source proof do not gain authority over braiding or category identity.

The run uses persistent source `6e9abdb4` plus retained `source.patch`, one tmux
worker and one passive observer. Its inputs are already absolute; the later
caller-path fix has its separate focused regression and does not change that
frozen run. After exit 0 and open-file checks, both terminals are closed. The
92-MiB source and 13-MiB disposable qualification outputs move to local trash
and are recoverable; original science inputs and other-owner resources remain
untouched. `WORK/theory-source-owner.0GALIs` retains **264 KiB** of drivers,
source base/patch, read comparisons, summary and compressed native log. The
temporary controls can be rebuilt; no new permanent category archive is needed.

The physical delta is **one executable source and 382 lines removed**;
the current census is **449 /212,442**, including controls. This is one whole
responsibility replacement, not the sufficient whole-repository plan, a
universal speedup, new category, independent receiving or M3 closeout.
Original archives remain unchanged and readable through their `verification`
child. Their retired outer diagnostics use producing source `6e9abdb4`, not a
current-code compatibility layer. Full G0/G1 is not rerun for this local unit.

## One complete proved-parent matrix operation — 2026-09-28

The selected consumer is an agent's complete NF/NFR comparison, not a new
category case or another logging project. Over `c4bfaf33`, one native lifetime
now observes its actual runtime, decides the pair and replays the serialized
certificate. The Python owner resolves the complete original parent proofs
before launch, checks private input/serialization joins, and assembles the
existing pair/result/replay evidence. The worker only retains that outcome.
Separate probe/replay launches, intermediate-execution intake and the obsolete
replay CLI retire together. No schema, current-code lock, proof predicate or
original-result format changes. Native mathematical replay remains complete;
an extra interpreter process never provided algorithmic independence.

Positive witnesses still require complete map/gauge/F/R checks. Negative
unit-ideal proofs retain independent map enumeration and engine-free cofactor
replay; their proposition compiler remains shared. A terminal decision with a
failed/timed-out replay is diagnostic, not an accepted pair. A supplied artifact
ID cannot silently overwrite different original evidence.

Qualification is scoped by phase, not inferred from one successful command:

- **189** native parent/field/witness assertions pass in **87.396 s** and
  **100** serialized-certificate assertions in **43.571 s**. The latter test
  now reparses saved certificates without its redundant per-case CLI process;
  this test-suite timing is not a scientific-kernel speedup claim.
- Complete public pair controls pass in **206.998 s**; actual finite partition
  and **30** semantic negatives pass in **107.896 s**.
- Worker qualification exposed a real failure-cause regression: a timeout's
  missing output file became its implicit exception context. Raising the
  original operational failure outside that read-error handler preserves the
  cause; a new real 50-ms process control discriminates it. Related deferred
  raises in completion, verification and evidence were inspected without a
  matching new defect. The failed NF/NFR run remains recorded, not a pass.
- The final complete worker comparison/revision retry passes **2 tests /zero
  skips** in **589.922 s** (**591.32 s** whole process,
  **2,118,844,416 bytes** maximum RSS, zero swaps). This includes NF/NFR,
  report/supplied witnesses, failed witnesses, real timeout, failed replay,
  selected partitions, cross-program comparisons and optional-coordinate
  failure/revision. The same two tests previously took **725.91 s**: this
  observation is about **19% shorter**, not a contemporaneous statistical
  benchmark or a universal high-rank speedup. Internal decision/replay progress
  and complete scientific denominators remain visible.
- Original rank-21/max-multiplicity-2 pair and full parent proofs reopen with
  backend launch forbidden in **5.931 s** (**7.64 s** whole process,
  **1,529,561,088 bytes** maximum RSS, zero swaps). Each parent retains
  **1,731 N /705,920 F /1,810 R** coordinates. All **32 original files /
  301,706,317 bytes** remain unchanged and the original scoped `DISTINCT`
  result survives; this is no new distinction or novelty claim.

The **28** advertisement/presented-input tests pass in **1.747 s**; lifecycle
controls, **74** reference bindings, **20** privacy controls and scoped scans
pass. The work unit is `WORK/theory-pair-operation.IStRlE`, with source
base/patches and separate initial, final and repair-retry evidence. The initial
Python run was intentionally interrupted after its native qualification when
the complete-parent dependency check was moved to the unified entry. Subsequent
frozen work reuses the finished source storage; no active checkout is patched.
After process/open-file checks, all owned compute/observer sessions are closed.
The two 92-MiB source copies move recoverably to local trash; base/patches,
compressed logs, summaries and small drivers retain **268 KiB** in the work
unit. Original categories, pair evidence and shared environments are unchanged.
The physical delta removes **one executable file /198 lines**, including tests,
giving **448 files /212,323 lines**. The remaining **148 /92,323** gap still lacks
a sufficient whole-owner replacement plan; this qualified cut does not solve
it. Stop work on this comparison subproblem at the qualified complete consumer,
rather than continuing into another local cache, logging or benchmark project.
No full gate, independent receiving, remote publication or whole P1-R/M3
closeout is claimed. Receiving instructions accompany the operating contract.

## Direct selected-product fusion — 2026-09-28

This unit over `d04f6e9f` replaces a scientific construction algorithm, not
another C7 transport or model pilot. `stacking.propose(product_subcategories)`
already selects a complete child, but its constructor first allocated the
whole ambient product N and only then filtered it. The same fusion owner now
indexes both factors, names only selected simples and visits all selected
input pairs and all their factor summands. An escaping summand rejects closure;
none is silently discarded. Multiplicities multiply, dual accounting and
parent-basis order remain exact, and the existing F/R materializer and ordinary
proof consumer are unchanged. No second algorithm, schema, hash lock, optional
fast mode or inherited-validity rule is added.

For a diagonal selection from two rank-r pointed factors, ambient fusion
construction previously allocated r^4 rows to retain r^2. The replacement
generates those r^2 rows directly; it does not alter the child's complete F/R
denominator or verifier predicates. Two bounded complete-output comparisons
against the preceding source preserve every coordinate:

| Selection | Full child N /F /R | Materialization before → after | Process maximum RSS before → after |
| --- | ---: | ---: | ---: |
| rank 32 | 1,024 /29,791 /961 | 3.017 → 2.554 s | 241,303,552 → 141,836,288 bytes |
| rank 64 | 4,096 /250,047 /3,969 | 28.012 → 21.768 s | 2,257,190,912 → 484,212,736 bytes |

Rank-64 whole processes take **29.50 → 23.33 s**, both with zero swaps.
The experiment compares complete materialization, not just fusion-loop time;
its independent diagonal-coordinate projection checks every N/F/R value. It
does not freshly verify the rank-32/64 categories, establish high-multiplicity
speedups or promise a universal end-to-end verification gain. Genuine
multiplicity is qualified separately through the ordinary worker below.

Adjacent-owner review found that full-subcategory projection already filters
before copying discarded F/R, and structural enumeration already visits
requested pages. The double constructor's ambient character table also carries
its retained indexing convention; this change does not alter that separate
proposition or assume its complete computation is redundant. The selected
alternative, replacing representation construction generally, still lacks a
beneficial qualified substitute after the earlier library comparison.

The complete affected Deligne/presented and actual-worker suite passes
**52 tests /zero skips in 324.262 s** (**325.53 s** whole process,
**2,384,478,208 bytes** maximum RSS, zero swaps). It preserves exhaustive small
selection/adverse controls, every dense multiplicity-four Kronecker coordinate
(an arithmetic control, not a category),
exact algebraic/scalar/unit cases, and actual multiplicity-two NF/NFR products
and selections. The worker now tests both NF and NFR selected children; all
seven outputs obtain ordinary complete proofs and public reads. Original
parent bytes remain unchanged, retained reading cannot launch a backend or
constructor, duplicate comparison remains scoped, and malformed/operational
slots remain accounted nonresults. This is sender qualification, not independent
full-chain receiving or a new lattice-agent study.

Four preliminary focused controls pass in **8.308 s**. Lifecycle controls,
74 reference bindings, 20 privacy controls, scoped scans, ledger and diff checks
pass. The workload reuses a completed immutable snapshot under
`WORK/theory-selected-product.UMrVgS`; all three changed source files match the
qualified copy. After terminal/process/open-file checks, compute and observer
are closed and the reused **92-MiB** source moves recoverably to local trash.
The source base/patch, compressed log, summaries, bounded reference and drivers
retain about **156 KiB**; no original category, shared environment or other
session's source is changed.

The implementation replaces the ambient allocation/filtering algorithm in the
existing owner; it adds **28 executable lines including controls /zero files**,
giving **448 /212,351**. This is a scientific efficiency gain, not physical
P1-R contraction. The **148 /92,351** gap still needs its sufficient whole-owner
replacement plan. Conclude this selected-product unit; a larger repeated
benchmark or another product-case optimization is not the next default task.
Select the next useful high-multiplicity capability or whole-responsibility
replacement from actual release gaps. Full gate, independent receiving,
remote publication and whole P1-A/P1-R/M3 closeout remain unclaimed.

## Direct Kac comparison intake — 2026-09-28

Selected over another product/C7 optimization without a demonstrated consumer
gap, this unit replaces the complete Kac comparison intake on `8ce7212c`.
The old path authenticated the source capture, required a second generated
`KacValidationDerived@v1` database, then extracted its exact weights and WZW
central charge to build the actual comparison artifacts. Those exact values
can be computed directly from the source tokens/coordinates; the independent
parser already reconstructs them without the intermediate database.

`source_universe_kac.generate(capture, registry)` now owns that direct
projection, including field-level provenance, source-depth diagnostics and
unresolved records. The capture writer is source-only. Retired responsibilities
are the cached derivation generator/validator, three derived CLI actions,
cache schema, required environment input/check subprocess and exclusive
controls. The historical mixed-layer v0 audit CLI also retires: its 40-row
audit passes before the cut, and the relocated exact formula preserves all
40 observations. Its fixture remains unchanged. The old cache's printed-S
ratios, decimal diagnostics and twist coincidences have no current comparison
consumer; they remain readable historical evidence, with their writer/audit
recoverable at `8ce7212c`, not exact source/category proofs. The independent
transcript parser, exact comparison envelope and all original pins stay.
The old cache environment variable still cannot enter a source-blind role.

Complete qualification:

- Before and after generation, the original universe and all **426** comparison
  files agree **byte for byte**. Direct generation reads the capture once and
  is tested with all writes and cache access forbidden. Independent replay
  preserves **130 full-fusion /296 metadata-only** records. All **429** original
  capture/cache/universe/mapping files remain unchanged.
- The complete three-source consumer and independent replays pass with all
  **3,848** occurrences in **73.954 s** (**74.96 s** whole process), maximum RSS
  **564,494,336 bytes**, zero swaps. This is scoped integration, not category
  validity, three-database reproduction or a new full release gate.
- Four focused script suites pass. Controls retain source hashes/binary joins,
  exact-field provenance, weight-count errors, unavailable-source failure and
  every required-field nonparsed state without dropping query records. The
  real five-input source authentication and the legacy-variable blind firewall
  also pass. All remaining capture CLI actions and mismatch/unavailable returns
  pass with a hermetic source fixture. No Kac program or new acquisition is run.

The unit removes **429 executable lines /zero executable files**, plus one
140-line schema: **448 /211,922**, leaving **148 /91,922** against the unchanged
ceilings. It eliminates a whole stored workflow, not the independent mathematics.
It does not establish a sufficient whole-repository replacement plan or M3
completion. Lifecycle, reference, privacy, ledger and diff checks accompany
local closeout; remote publication and actual receiving remain separate.

Evidence is at `WORK/theory-kac-direct.DMJ7FZ`: bounded comparison driver,
predecessor/current logs, exact source patch, source-intake and legacy audit
observations. The complete integration reused a stopped 92-MiB source, with
617 runtime/test paths checked against the development source before launch.
After terminal/process/open-file checks, its compute/observer close, empty
scratch is removed and the reused source moves recoverably to local trash.
The small evidence root remains; no original DB, other session or environment
is changed. Conclude this intake unit rather than automatically launching a
new external census; useful high-rank/multiplicity capability and whole-owner
replacement/receiving gaps continue to determine the next unit.

## Recorded toric parameters, not release locks — 2026-09-28

The finite review over `2dd6668a` found that completed toric witness replay
required recorded Smith limits to equal current producer constants, and bounded
the recorded branch limit by today's default. A complete R4_010 proof reproduced
all three premature rejections: transform limit 8192, full-Smith entry limit
3,000,001 and branch limit 13, each leaving the reconstructed analysis intact.
The baseline probe passes its expected-refusal controls in 26.24 s; the repaired
probe admits the same three complete proofs in 25.04 s. This is a correctness
comparison, not a claimed speedup or a new R4 result.

The existing owners now validate recorded integer domains and recompute the
recorded presentation. Fresh defaults are unchanged. Branch counts use exact
integers; distinct valid length-n binary masks with cardinality 2^n establish
coverage without allocating a second exponential mask set. Full trace,
determinant, analysis, closure and cofactor checks remain. Same-attempt reuse
still requires the requested scope and choices, including the full-Smith limit
that previously was implicitly enforced by the completed reader. The existing
omitted-entry-limit convention stays fixed at 3,000,000, not the current default.
Related ordinary/localized/vdim witness readers do not use these producer-limit
locks; mathematical closure policies and implemented algorithm choices are not
removed as if they were incidental metadata.

Qualification:

- Complete `prototype/jl/c4_test.jl`: **PASS, 84.76 s**, maximum RSS
  **1,802,649,600 bytes**, zero swaps. Controls cover a genuinely different Smith
  presentation, mismatched cached analysis, malformed parameters, explicit
  13-variable/8,192-branch coverage, zero/lower limits, the 92-variable declined
  cover, full configured production/admission and conservative attempt reuse.
  Existing Fibonacci and R6_013/R7_038 positive counterexamples remain checked.
- The actual Python two-query completion consumer also passes in **129.82 s**,
  maximum RSS **1,964,851,200 bytes**, zero swaps: rank-one/VecZ2 positive
  siblings, R4_010 global F-empty proof and original witness-byte transfer,
  malformed coverage/proof controls and typed nonterminal outcomes. It does
  not promote an uncorroborated producer EMPTY to a theorem or invoke a DB writer.
- Four original artifact reads have identical complete replay results before
  and after, with all **134,818 bytes unchanged**; final differential **32.03 s**,
  maximum RSS **1,813,184,512 bytes**, zero swaps. The current R6_003 and R4_010
  proofs replay. Two earlier R6_003 experimental artifacts already fail
  `binding_analysis` on the base; they are not promoted, rewritten or treated
  as a new regression. Producing-revision historical replay remains separate.
- The first added test misused released candidate intermediates; its failure
  was corrected by obtaining a fresh candidate, then the complete suite rerun.
  The first original-read assertion exposed the pre-existing failures above;
  the before/after differential records them explicitly, not as passing proofs.
  Lifecycle coverage, 74 scientific references, 20 privacy self-tests, scoped
  privacy, ledger and diff checks pass.

Production loses **12 lines**; discriminating controls add **63**, for net
**+51 executable lines /zero files**, giving **448 /211,973**. This boundary
repair is not whole P1-R contraction, new high-rank capability or M3 completion.
The sufficient whole-owner replacement plan, actual receiving, active-document
review and claim-required release controls remain open. No full G0/G1, model
trial, remote publication or downstream acceptance is claimed.

`WORK/theory-toric-replay.rsWBu5` retains bounded drivers, base/current and
failure logs, original-read summaries, small regression proofs and the exact
source patch. The 92-MiB source was reused with its complete Julia corpus
compared before launch; it stayed unchanged during each run. At unit closeout,
owned compute/observer and empty scratch close and the source moves recoverably
to local trash. No original DB, shared environment or other-owner source changes.
Conclude this unit; do not default to another R4 optimization or repeated model
trial without a demonstrated release consumer. Useful high-rank/multiplicity
research and whole-owner replacement/receiving remain the main work.

## One general coefficient-field constructor — 2026-09-28

Selected over further small metadata cuts or another known-case model trial:
matrix verification already uses exact relative extensions, while generic
completion/C7 retained a separate primitive-element candidate search. The
bounded question was whether the existing constructor could own both, with
complete consumers and recorded proofs preserved. Base: `6f50afdd`.

Before production changes, one frozen source compared the old fallback with
the entire relative-extension replacement, preserving cyclotomic preference,
equations and inputs. The complete NF consumer uses rank-four/max-multiplicity-
two A4 in a noncyclotomic cube-root gauge against its V4-twisted reference.
Both routes verify the parents, exhaust both ring maps, return `DISTINCT` with
two full-gauge unit-ideal certificates and replay their serialized results.
Rational, nonintegral, degree-six and complex degree-twelve field/descriptor
controls also pass. These are known controls, not new scientific classes.

The whole cold processes, including field controls, take **36.55 /38.98 s**
(old/replacement), maximum RSS **2,210,316,288 /2,064,449,536 bytes**, zero swaps.
This does not establish a general speedup; different compilation/arithmetic
paths also prevent interpreting the isolated pair times that way. It supports
ownership simplification without a large observed whole-consumer regression.
The probe's 600-second operational bound was not reached and has no mathematical
meaning. No follow-up parameter search is scheduled by default.

`coefficient_home` now uses the existing general relative construction after
its cyclotomic preference misses. The separate `primitive_coefficient_home`
producer and exclusive progress controls retire. Checked reduced/quadratic
proposals remain distinct optional arithmetic shortcuts. `embedded_primitive`
still describes a simple embedded field, not the retired search algorithm:
minimal polynomial, selected root and exact coordinate reconstruction remain
necessary scientific data. No schema, code lock, compatibility wrapper, DB
conversion or Python/native control layer is added.

| Complete control | Result /wall time | Maximum RSS |
| --- | --- | --- |
| Native `gate_test.jl`: exact fields, descriptor negatives, failed observers | PASS /49.27 s | 2,087,845,888 bytes |
| `positive_completeness_test.jl`: F-to-R solving and complete witness replay | PASS /72.34 s | 3,198,435,328 bytes |
| `verify_scalar_progress_test.jl`: actual nonintegral matrix field changes | PASS /51.71 s | 1,994,440,704 bytes |
| `matrix_equivalence_parent_receipt_test.jl`: 190 controls, including the public noncyclotomic pair | PASS /93.78 s | 2,189,803,520 bytes |
| Both pre-change serialized comparison certificates under the replacement | PASS /21.62 s | 1,317,879,808 bytes |

All have zero swaps. The last row preserves all four selected input/result
files byte-for-byte. The first three suites use `source.patch`; only the
matrix test changes afterward in `source-final.patch`. Its first run exposed
an earlier intentional enumeration poison interfering with the new replay,
and a still-used test variable removed with the old control. Moving that
process-global poison last and retaining the driver selector fixes the tests;
the complete matrix suite and original reads then pass. The failed log/delta
remain available. No mathematical acceptance check was disabled.
Lifecycle coverage, 74 scientific references, 20 privacy self-tests, scoped
privacy, task-ledger validation and diff checks also pass.

Production loses **217 lines**, controls a net **42**, total **259 executable
lines /zero files**. Census: **448 /211,899**. The remaining **148-file /91,899-
line** whole-repository gap still lacks a sufficient owner-coordinated plan.
This does not close M3, extend the category domain or replace actual receiving.
The next allocation must address a real high-rank/multiplicity research or
whole-owner gap, not automatically continue field tuning.

`WORK/theory-coefficient-owner.kxGgfZ` retains bounded drivers, source deltas,
comparison inputs/certificates and compressed success/failure logs. One existing
92-MiB source and environment were reused; source stayed unchanged during each
live run. Completed compute/observer close and the expanded source returns
recoverably to its prior local-trash location. Original DBs, shared environments
and other owners' worktrees are unchanged. No full G0/G1, new model campaign,
remote publication or independent receiving is claimed.

## Bounded N-producer replacement feasibility — 2026-09-28

At `750a7571`, the selected question is whether a standard SAT library can
replace a whole project-owned bounded N-search kernel. This is P1-R method
replacement research, not the high-rank/multiplicity discovery objective or
a new release prerequisite. No F/R solve, model campaign or larger ring window
is started. Earlier TensorCategories and scalar-format studies are reused,
not repeated; their existing limitations still apply.

The external 140-line prototype uses the installed PySAT 1.9.dev7/CaDiCaL 195
with Python 3.12.13. It fixes unit/dual entries, imposes every Frobenius relation,
encodes Boolean products and every associativity equality with exact cardinality
constraints, and imposes the lexicographic minimum under the full duality
stabilizer. Model blocking concerns N variables only, not auxiliary choices.
All canonical duality types are exhausted. A final UNSAT result after blocking
every produced N table ends each layout; an interrupted or budget-limited solve
is not exhaustion.
No commutativity premise, sample, hidden rank bound or omitted equation is used
inside the declared window. Native kernels use Julia 1.12.6 and their unchanged
source at the named commit.

All **115** complete rank-1--7 N tensors, dualities and automorphism orders
agree among the SAT output, a fresh incremental native run and the existing
canonical records: **1/2/4/10/16/39/43**. This is full-record equality, not just
agreement of counts. Each SAT output also passes the independent dense
left-regular based-ring checker. A fixed noncommutative S3 group ring is SAT;
adding a self-dual diagonal coefficient while retaining units, duality and
Frobenius produces both UNSAT and an independent exact associativity
counterexample. This fixed rank-six check is not a rank-six category proof.

| Measured operation | Result and cost |
| --- | --- |
| SAT complete N window, direct equation/canonical checks and original-canon comparison | PASS; 24.27 s process /921,993,216-byte peak RSS; 23.10 s measured inner operation |
| Existing incremental native kernel, complete N window and serialization | PASS; 16.36 s process /359,104,512-byte peak RSS |
| Reference plus incremental native comparison | Exact equality through rank six; the reference self-dual rank-seven tree remains unfinished at the explicit 180 s experimental limit; no complete-window result |
| Fixed S3 positive and nonassociative negative | PASS; 0.11 s process /72,122,368-byte peak RSS |
| Complete original-canon consumer, with backend launch forbidden | PASS; 0.456 s; all nine original JSON files /183,238 bytes unchanged |

All completed runs have zero swaps. The native producer timing does not include
the separate Python original-canon consumer, so these are not identical full
release-pipeline benchmarks. Even the directly reported layout timings do not
show the SAT prototype beating the incremental kernel. The first native
launcher stopped before computation because it used an unset executable
variable; it was corrected to use the existing configured Julia selection.
The later reference timeout is retained as an operational nonresult, not a
negative mathematical verdict or a reason to restart a longer calculation.

### Replacement decision and remaining qualification

Do **not** add this prototype as a third production profile or claim a general
speedup. Its independent formulation provides new complete finite-window
qualification evidence and a concrete alternative, but not a qualified current
producer replacement. The source-backed boundary is:

| Responsibility | Actual predecessor and successor obligation |
| --- | --- |
| Integer search, partition and canonical leaves | `Enumerate.jl` (367 lines), `PrunedRingSearch.jl` (424) and `RingSearch.jl` (181) currently split the reference/incremental routes. Prefer one qualified current producer, using the existing faster kernel unless a complete standard-library successor demonstrates better whole-path value. This probe does not authorize deleting all three files. |
| Campaign, recovery, fresh replay and completed reads | `search/rings.py` (1,520 lines) remains the owning boundary. Remove retired profile/protocol handling only with its consumer cutover; keep complete finite partitions, whole-unit conservative recovery, typed nonresults and unchanged original DB reads. Do not translate SAT statistics into recursive-node counters or make operational counter equality a mathematical theorem. |
| Scientific assurance | `pruned_ring_search_test.jl` (198 lines) and `search/rings_test.py` (675) contain both exclusive implementation controls and necessary complete/adverse/recovery/reader guarantees. Review those propositions separately; the 115-table comparison does not replace all of them. |
| Larger multiplicity | The separate 244-line `fusion_rings.py` owner has a genuinely broader bounded-N domain. It is not replaced by this Boolean prototype and is not booked as a deletion. High-rank complete matrix F/R capabilities are unaffected. |

The six-file **3,365-line** current region is an inspection boundary, **not a
net saving**. The next finite implementation decision is a single current
bounded-N producer across run, whole-unit recovery, fresh replay and the
existing release/canon consumer, with explicit retirement of its predecessor
and exclusive controls. Compare the existing incremental kernel with the SAT
alternative on that entire consumer before choosing; preserve mathematical
coverage, meaningful progress and original reads. No automatic higher-rank
enumeration, SAT tuning, new proof framework or F/R campaign follows.

Current production source and the **448 /211,899** census are unchanged. This
does not supply the still-missing sufficient whole-repository replacement plan,
close P1-A/P1-R or change their priority. A newly demonstrated useful high-rank/
genuine-multiplicity consumer remains the highest scientific priority after P0;
receiving proceeds independently. No full gate, public contract change,
independent receiving or remote publication is claimed.

`WORK/theory-ring-sat.nExG8y` retains the small prototype, complete output
comparisons, adverse evidence, launchers and success/timeout logs. Only the two
needed native source files were extracted; no full checkout, environment or
DB copy was created. The completed two-file extraction is removed after exact
source comparison and is recoverable with `git archive` at
`750a7571`, and the original canonical JSON remains untouched. All experimental
compute processes have exited; their sole progress observer is closed at unit
closeout. The remaining bounded evidence occupies approximately 240 KiB.

## Single current bounded N producer — 2026-09-28

Against `9fdcc73c`, the selected whole responsibility is bounded multiplicity-
free N production through actual run, whole-subtree recovery, fresh replay and
the existing release/canon consumer. The preceding SAT study supports an
independent finite comparison, not adopting another slower runtime profile.
The existing incremental kernel is retained. No higher rank, F/R campaign,
model trial or other-owner implementation is added.

`PrunedRingSearch` now owns its duality/orbit partition and complete subtree
search. `RingSearch` exposes that one kernel; Python owns independent complete-N
and identity acceptance before persistence. Remove `Enumerate`, its duplicate
partition/recanonicalization/native leaf check, the reference dispatch and the
separate candidate attempt protocol. Keep complete associativity and the full
stabilizer check at every leaf, exact affected-equation/partial-canonical
pruning and meaningful internal progress. Retained `prunes` still counts
associativity pruning; canonical/equation counters remain observations, not
invented evidence of total work.

The existing v1 mathematical domain/schema remains. New plans record their
runtime; source/runtime differences refuse attempt continuation, but old v1
plans without that field still support a complete read-only comparison and
original completed DBs remain source-independent. Retired candidate protocols
use their producing revision. There is no compatibility wrapper, alternate
record store, new hash service, partial-stack resume or broader release claim.
Former candidate-only depot/thread guards also retire. The shared process
boundary already controls project, load path and startup; the actual thread
count is recorded for conservative reuse. Multiple Julia depots do not change
the integer ring problem or require a different proof protocol.

| Complete affected control | Result and process wall time | Peak RSS |
| --- | --- | --- |
| Base reference and incremental partitions/results: ranks 1--5 at depth 2, rank 3 at depths 0/8 | PASS; 6.69 s | See retained baseline log |
| Single producer against both full base outputs, including every subtree and retained incremental counter | PASS; seven complete comparisons, final 3.85 s | 475,267,072 bytes |
| Original/current Python campaign, recovery, replay, release, canon and adverse controls | PASS; 100.87 /final 52.72 s | Current 481,591,296 bytes |
| Original v1 reference attempt under current complete read-only comparison | PASS; 3.97 s; all four rings agree, original bytes unchanged | 477,003,776 bytes |
| Native full rank-1--7 output against original N/dual/Aut, independent rank-1--3 literal tensors and pruning/observer controls | PASS; 2,076 subtrees, 115 rings, 22.80 s | 600,932,352 bytes |
| Original completed canon with backend/current-source lookup forbidden | PASS; nine JSON files /183,238 bytes unchanged | No algebra launched |

The campaign controls include whole-artifact-before-index interruption,
idempotent recovery, partial refusal, mutated evidence, changed source/runtime,
two threads, failed progress consumer and interrupted comparison. A fake native
result with a newly built envelope but missing unit N fails the independent
mathematical checker **before** its artifact is persisted. Independent literal
small tensors do not use the production orbit/pruning implementation. The
previous full 115-ring SAT comparison supplies additional independent search
evidence; original tables alone would not establish algorithmic independence.

All measured completed processes have zero swaps. The Python suite no longer
runs the same campaign under two production profiles; its shorter wall time
is not a general enumeration speedup. The native 22.80 s includes full watch-
support/control work, unlike the previous producer-only timing. The baseline's
first launch refused an unset `JULIA_LOAD_PATH` after its first reference case;
the launcher was corrected and the complete baseline rerun. No failed input,
missing result or time limit is reported as mathematical rejection.

Production loses **357 lines /one file**; controls add a net **34 lines** to
retain independent assurance. Total: **323 fewer executable lines**, giving
**447 /211,576** before the adjacent two-line test-isolation correction below.
The final census is **447 /211,578**, with a remaining **147 /91,578** gap
against the unchanged ceilings. This is a qualified owner cutover, not whole P1-R completion.
The affected active design/architecture/operation instructions and receiving
packet are updated. Independent receiving remains due.

`WORK/theory-single-ring-owner.iwcC7J` retains the base identifier, source delta,
bounded drivers, complete output comparisons and success/failure logs. One
existing 92-MiB source and qualified environment are reused sequentially;
workers do not consume a changing source. Original DBs and other sessions'
worktrees are untouched. The ordinary G0/G1 gate's first attempt stops at an
existing test-isolation defect after 344.66 s: the test injects an always-PROVED
primary while invoking the negative CLI's independent-ring qualification.
Both files are unchanged from the base; the failure reproduces separately.
The fix generates the adverse report under the injected fault, restores the
primary, then checks the CLI's failure exit with that report. The independent
6,561-case oracle qualification remains real and unmodified. The focused
control passes in 1.20 s. The complete ordinary G0/G1 retry passes in **798.57 s**
with **3,005,235,200-byte** peak RSS and zero swaps, including 32 actual Worker/
method boundaries, 29 shared consumer joins and the native scientific kernel.
Its source is `source.patch` plus `negative-isolation.patch`. The final
candidate-runtime guard retirement and multiple-depot control pass the full
ring campaign/release suite, seven base differentials and native rank-1--5
controls on frozen `source-final.patch`; unchanged common checks are not
repeated. A preliminary direct invocation selected another worktree's
Julia project and was correctly refused; the final launcher selects its own
source project, as now stated in the operating instructions. No remote
publication or downstream receiving is claimed.

The final clean local source is **`7674406a`**. Its actual public commands run,
stop after one complete subtree, resume without rewriting that subtree, read
status, freshly replay all four rank-three N outputs, compare the complete
attempt and validate all original canon members. They pass in **21.15 s** with
**478,101,504-byte** peak RSS and zero swaps; no entrypoint or source-cleanliness
mock is used. This is a public bounded-N workflow, not category/F/R discovery.

All compute processes have exited and the sole observer is closed. The reused
expanded source returns recoverably to its prior local-trash location; actual
source is also recoverable from the named Git commit. Retained drivers,
comparisons, small test attempts and compressed logs occupy approximately
664 KiB. No new permanent source/environment copy or original-DB rewrite remains.

Allocation review: this bounded-owner unit is closed. Do not follow it with higher-rank enumeration, SAT tuning
or the next R4 algebra case. Compare a useful unmet high-rank/genuine-
multiplicity research consumer with the remaining whole-responsibility plan,
while actual receiving proceeds independently. A repeated known-case model
trial and another tiny wrapper cut are not default successors.

## Cofactor-producer alternative and allocation — 2026-09-28

The read-only follow-through at `cb0e911c` considers replacing the custom
bounded-membership discovery/lift routes with one library tracked lift. It
does **not** qualify such a replacement. `Witness._bounded_exact_lift` already
uses `ExactIdeals.lift_std_sparse`; its routes control the size and arithmetic
of the input provenance, not duplicate implementations of that library call.
The complete pressure evidence in the
[witness contract](../design/replayable-witnesses.md#implementation-notes-what-actually-landed)
already discriminates these choices: broad tracked provenance on
`FR_3_1_0_3` exceeded 24 GB and the preceding route's time; broad modular
compaction on `FR_4_1_2_4` took 205.3 s versus 127.0 s for tracked provenance.
Neither an all-tracked nor an all-modular replacement follows from the current
source. Independent full-identity, Laurent, zero-stratum and count replay
remain different scientific responsibilities. No new algebra run, source cut,
performance claim or projected saving is assigned to this inspection.

The chosen finite unit instead corrects the actual receiving input: the
[current packet](theory-incremental-receiving-2026-09-24.md#current-receiving-source--2026-09-28)
joins the later completed units on `cb0e911c` against shared `c802a207`, with
their coupled consumers and real qualification boundaries. This exposes
usable high-multiplicity method work to receiving without inventing another
known-case model trial or rewriting a necessary mathematical owner to meet a
count. The inspected receiver remains `64e99a6e` with owner-held dirty work;
its #96 E2E is not acceptance of these later increments. No other worktree is
changed, and no new worker, source snapshot or scientific-data copy is created.

The census remains **447 files /211,578 lines**. The current theory/shared
Python, native owners/controls and flat scientific/reference regions total
**288 /139,029**; the other regions total **159 /72,549**. If the latter were
unchanged, theory would have to reach **141 /47,451**, a reduction of about
two thirds of its current lines. These disjoint physical totals are a joint
planning input, not deletion quotas, an impossibility proof or authority to
relax the ceilings. The sufficient whole-responsibility plan is still missing;
delivery preparation does not close it. Further implementation needs an
actual successor and complete consumer qualification, while useful unmet
high-rank/genuine-multiplicity research keeps its scientific priority.

## One generic exact root order — 2026-09-28

The finite replacement over `cc59c13a` removes the separate real/complex
collision eliminator, exact-zero comparison and complex-only ordering path
from `backends.exact_algebraic`. Write a rational polynomial as
`p(u+i*v)=A(u,v)+i*v*B(u,v)`. Every nonreal root's real coordinate lies in
`Res_v(A,B)=0`, while every real root lies in `p(u)=0`. The square-free product
therefore contains every actual real coordinate, including ties; extra
projected roots do not change their relative order. Exact isolators select
the real-coordinate ordinal and imaginary isolators break ties. All-real
polynomials use the library's exact real order directly.

This is one generic ordering owner, not another arithmetic framework.
Qualified cyclotomic/binomial/quadratic-tower formulas and direct field
coordinate serialization remain distinct mathematical reductions. The
`real_imag_lex_exact@v1` order, complete literal boundaries and operational
nonresults are unchanged; no decimal selector, data migration or new schema
is introduced. Installed python-flint's generic qqbar interface was not a
qualified drop-in for this operation; a new binding layer was not added.

Qualification uses the same reused source/environment sequentially:

| Complete scope | Result |
| --- | --- |
| Old/new generic order, 317 irreducible polynomials /971 roots | All indices agree; measured computation 1.511/1.319 s, whole process 2.40/2.20 s |
| Independent Nemo/FLINT exact roots | Every polynomial has its full distinct root set; exact rational isolators bind each root bijectively; lexicographic order agrees for all 971 roots. A swapped order is rejected. 1.037 s inside the driver |
| Full exact modular-comparison regression | PASS, 8.41/8.37 s old/new; new test also checks known exact mixed real/complex, all-imaginary ties, all-real roots and unavailable elimination |
| Full number-field regression | PASS, 8.59/8.65 s old/new; embeddings, canonical literals, field-coordinate serialization, close real parts and typed nonresults remain checked |
| Physical-interpretation consumer | All 30 tests pass, 19.306 s; no physical scope or numerical implementation changes |

The complete modular regression separately accounts for 319 polynomials /976
roots and six original-category comparisons; that is not the same denominator
as the independent 317-polynomial cross-library study. Peak RSS is about
127 MB or less for the measured Python comparisons, with no swaps. The
complete consumer times are effectively neutral, not a general acceleration
claim. No new category, category-identity proof, full gate or independent
downstream acceptance is claimed.

Production loses 101 lines, controls gain 27: **net -74 lines, no file-count
change**, yielding **447 /211,504**. This small but complete responsibility
replacement does not supply the missing whole-gap plan or justify another
root micro-optimization. The next allocation must compare an unmet useful
high-rank/multiplicity consumer with a whole-responsibility replacement;
pending receiving is not a reason to repeat a successful model or R4 study.

Bounded inputs, exact-order comparisons, independent driver, source patch and
logs remain under `WORK/theory-root-order.UIBmsu`. No original category or proof
was rewritten. All compute processes and the one observer are closed; after
checking for consumers, the reused expanded source returns recoverably to its
prior local-trash location. Actual source also remains recoverable from Git.

## One primary N-context feasibility — 2026-09-28

The bounded study over `c8ce7f29` compares Python's existing canonical
based-ring context with the optimized Julia search consumed by scalar identity.
The proposed boundary is Python-owned canonical N/source coordinates/full
`Aut(N)`, followed by the existing native exact gauge-character kernel. This
would retire a duplicated primary responsibility, not the independent
canonicalization/certificate assurance or exact F/R mathematics.

All **11 N contexts** have identical complete canonical payloads and
automorphism sets. Both source pullbacks reconstruct the entire original N;
all selected minimizers also happen to agree. The domains include a genuinely
multiplicity-two Rep(A4) ring, noncommutative Vec(S3), the twisted S3 double,
and the rank-16 elementary-abelian ring with **20,160** automorphisms. Seven
complete scalar NF/NFR identity kernels agree in all fields, including a zero
coordinate stratum, noncommutative fusion, relabeling, a nonreal cyclic
associator and A1 level three. Matrix categories receive no scalar-equivalence
claim from the N-only comparisons.

The same probe takes **8.853 s** with native layouts and **7.850 s** with
prepared Python contexts; including Python layout computation gives **8.287 s**.
These are single feasibility measurements, not a benchmark of a migrated
public process boundary or a general acceleration. In particular, the
rank-16 context serialization costs enough to offset its faster layout search.
An initial attempt to include the twisted S3 double's full identity reached
the declared **300 s diagnostic limit** in `F_CHARACTER_LATTICE`; its category
validity is unchanged, but no F/R identity or speedup follows. The later bounded
comparison includes that input only at N scope. Do not automatically continue
its gauge computation or make that result a release prerequisite.

Decision: the mathematical data boundary is feasible, but **production
canonicalization has not been unified**. A cutover still has to replace the
native search in ordinary single/batch identities and refinement consumers,
preserve independent controls and original identities, and qualify the actual
process/deadline boundary. In-process preprocessing or result checks must not
silently escape a declared whole-operation budget. Do not add a public
unchecked-context option, a second primary fallback or a Julia-to-Python
callback merely to reduce source lines. This study supplies no physical
contraction or sufficient whole-gap P1-R plan.

Inputs, complete comparison outputs, drivers and logs are retained under
`WORK/theory-canonical-owner.wVVa6w`. Diagnostic float/text serialization errors
were corrected in the study driver; the completed outputs were compared
without rerunning their mathematics. No original category/proof was modified.

## Scalar native preparation shares its deadline — 2026-09-28

Tracing the proposed boundary exposed an existing operational defect:
`complete_scalar._run_native` limited the Julia kernel but not its preceding
runtime/sysimage resolution. A real sleeping resolver with a **0.05 s** budget
returned successfully after **0.357 s**. Both singleton and batch identity
already share this transport, so the repair belongs there.

The transport now passes one absolute deadline through configured command
resolution and the existing process-group capture owner. The latter permits
stderr passthrough, preserving live native progress instead of buffering it.
It kills the process group on interruption/timeout; no second supervisor,
schema, resume state or compatibility path is added. Configuration, launch
and deadline failures remain `CompleteScalarIdentityUnavailable`, not category
refutations. Existing probes keep their default captured-stderr behavior.
This change bounds **native preparation plus execution**; it does not claim
that the public identity call's subsequent Python structural/lattice checks
have acquired an interruptible deadline. That boundary belongs in the complete
owner cutover above, not an undocumented stronger timeout guarantee.

Qualification on the reused frozen source passes the real stalled-resolver
control, shared process/probe controls, explicit-zero inputs, actual braided
singleton/batch calls, duplicate/relabeled/mixed-field accounting, malformed
and operational failures, and original-gauge consumers. The final selected
consumer run takes **198.58 s /1,799,733,248-byte peak RSS**, zero swaps; original
Fibonacci, Ising, semion, toric-code, changed-gauge and anti-semion predicates
remain distinct and checked. The runtime-attestation regression, lifecycle,
74 scientific references, 20 privacy self-tests and scoped diff/privacy checks
also pass.

The broader scalar suite had already passed all eight complete NF cases, the
nine-occurrence fusion batch, eight phase domains and twelve rational cases.
It was deliberately interrupted in the unchanged large S3/Eisenstein native
gauge calculation rather than turn a process-boundary repair into another
algebra study. Its child process ended and private staging was removed. An
earlier assertion targeted the retired `subprocess.run` transport; affected
controls now target the shared capture or actual process launch. **The complete
scalar suite and ordinary release gate are not claimed as passed.**

Production adds three lines and controls add 31: **447 sources /211,560 lines**.
No N-search implementation is removed yet, no original scientific data are
changed, and independent receiving remains open. After checking for consumers,
the 93 MiB reused source has returned recoverably to its prior local-trash
location. Both compute and the sole observer are closed; **5.2 MiB** of bounded
study evidence, source delta, drivers and compressed logs remain in the work
root. Actual source is recoverable from Git plus the recorded delta.

## One identity budget rule before worker accounting — 2026-09-28

The whole-chain inspection on `a1c97c88` finds duplicated operational input
semantics, not a missing verifier. The identity owner rejects nonfinite or
nonpositive `AUTOTQFT_IDENTITY_WALL_SECONDS`, but the worker separately calls
`float()` and records its value before dispatch. A public-worker reproduction
shows `NaN`, `Infinity` and `-Infinity` each start an attempt and produce a
ledger that fails strict JSON parsing. Zero and negative budgets also reach
the computation boundary; ordinary nonnumeric text is already refused. The
reproduction intercepts computation, so it produces no scientific result.

The repair exposes the existing identity owner's `wall_budget_seconds` function
and uses it from worker admission, ordinary single identity and batched
identity. Worker admission now precedes output-directory creation and all
candidate/attempt mutation. No second parser, compatibility alias, schema,
serialization framework or budget service remains. Exact predicates and valid
budget execution are unchanged; this does not add a deadline to every
in-process validation step or impose a new scientific resource bound.

Analogous paths were inspected: matrix comparison already requires a positive
finite number before selecting parents or writing its comparison; experimental
methods require an integer within the existing launch grant. Operator settings
retain the configured string for launch rather than supplying another numeric
acceptance rule. None requires the scalar budget format or another common
abstraction.

The new worker control covers eight bad settings and four repaired/unset
settings through both `symmetry` and `finite-symmetry`: bad settings leave
candidate/ledger bytes unchanged and create no directories or backend calls;
repaired settings allow first-ordinal retry.
Three focused worker controls pass in 0.137 s; the adjacent method-grant
control passes in 0.026 s. Twelve additional invalid native-identity/matrix
budget cases and the real stalled-resolver deadline pass. The complete
positive-category/failed-retry/original-result/task-reader control passes in
0.560 s, including exact verification and scalar identity. No full scalar
suite, matrix reproof, ordinary gate or independent receiving is claimed.

The test-inclusive change adds 49 lines (one production, 48 controls), no file.
It fixes a usable-research boundary and removes divergent ownership, not the
whole physical gap. All temporary control roots are automatically cleaned;
no original DB or proof changes. The [remaining structural units](../design/theory-development-execution-plan.md#remaining-structural-work-units)
separate this completed repair from pending connected receiving, responsibility
dispositions, joint scale decisions and actual release qualification.

## Remaining mathematical responsibilities and reference output — 2026-09-28

This finite disposition review uses `ce3dcbcc`, current source consumers and
the preceding qualified replacement records. It covers **all 37 modules in
`prototype/jl/src/` and all 79 then-current flat Python sources**. The new
reconciliation control brings the latter to 80. Two flat lattice-contract
files belong to full-chain, not this theory implementation unit. Direct and
dynamic includes, Python imports, current commands, selected controls and
historical-reader instructions were inspected; the census checks that each
file belongs to exactly one group below. This is not a new runtime registry,
an irreducibility proof, or a fresh scientific qualification of every module.

### Native responsibility dispositions

Names in this table are under `prototype/jl/src/`, with suffix `.jl`.
All remain maintained at their stated live or selected mathematical scope;
their current responsibility is not discharged merely by an existing complete
category receipt.

| Sources | Actual consumer and distinct duty |
| --- | --- |
| `Exact`, `SpecIO`, `CoefficientFields`, `SparsePoly`, `CanonicalIdentity` | Ordinary exact verification/identity, symbolic completion and retained-certificate replay consume exact values, embeddings, complete coordinates, polynomial arithmetic and canonical serialization. They are substrate, not five category-approval pipelines. |
| `Verify`, `ClosedScalar` | `verification.closed_object`/`local_batch` select complete scalar/matrix predicates through the shared verification driver; necessary specialized scalar arithmetic remains distinct from matrix transport. |
| `AtlasFIndependent`, `AtlasRIndependent` | The independent C6 driver reconstructs path/polynomial predicates, rather than reopening the ordinary verifier's answer. Its shared exact-value assumptions remain explicit. |
| `A1WZW`, `OddMetaplecticSO5` | `completion.quantum_group` uses the one formula driver for declared exact constructions; formula output is still untrusted until ordinary complete verification. |
| `CyclicNearGroupCuntzCategory`, `CyclicNearGroupInvariantArtifact`, `CyclicNearGroupInvariantTarget`, `CyclicNearGroupSeedExactification`, `CyclicNearGroupCorollary5Equivalence` | Complete near-group construction and source-theorem predicates serve the public completion/verification chain. Seed exactification remains a selected untrusted research method; Julia Corollary-5 execution is a selected independent control of the Python source identity, not a second ordinary archive. |
| `PauliAlgebra` | `pauli_reference_driver.jl` supplies the selected independent exact operator-algebra check. Theory does not take over its full-chain/numerical consumers. |
| `RingSearch`, `PrunedRingSearch` | `search.rings` consumes the single current incremental finite N search, preserving full leaves and subtree denominators. The earlier reference recursion/candidate protocol is already retired. |
| `Solve`, `Presolve`, `Toric`, `ChildCharts`, `Witness`, `ExactIdeals` | Completion and `verification.scalar_coverage` consume full F/R equations, exact elimination/reconstruction, zero strata, chart coverage and independently replayed ideal/point-count witnesses. A complete example proves existence, not exhaustion. `Witness` separates untrusted emission from exact replay; shared equation builders limit its independence claim. |
| `GaugeClasses`, `ScalarIdentity`, `CanonicalGaugeLattice`, `ScalarRefinements` | Family quotient, single-presentation SP2, exact integer character lattices and parent-bound pivotal/balancing/refinement lineage have different quantifiers. Current consumers include `identity.scalar_quotient`, `identity.complete_scalar` and the documented native refinement entry. Neither successful C7 nor one SP2 result replaces full family/refinement accounting. |
| `MatrixEquivalence`, `MatrixEquivalencePersistedReplay`, `MatrixGaugeWitnessDualBasis` | `identity.presentation_pair` uses exact pair decisions, basis witnesses and persisted mathematical replay. Recorded-evidence reopening is a different operation, not another fresh decision. |
| `MatrixFusionScheme` | Selected symbolic-equation controls/research reconstruct the complete matrix problem; already supplied data use ordinary verification without this missing-data solve. |
| `Obstructions` | `obstructions.jl` independently checks the selected exact necessary conditions; passing them is not category existence. |
| `BasedRingCanonicalSAT`, `BasedRingCanonicalLRAT`, `BasedRingCanonicalIntegration` | Selected SAT/LRAT construction, replay and coordinate normalization retain complete minimizer/canonical-N claims. Their normalization is not the retired proposal-to-Spine primary adapter. |

The feasible Python primary-N replacement is still optional. Its native
single/batch and refinement consumers need one actual interruptible cutover;
the presence of two primary implementations alone does not qualify that
replacement. This review does not add a callback, unchecked context option,
second fallback, or new gate to unrelated matrix science.

### Flat Python responsibility dispositions

Patterns/names below are relative to `prototype/`. Each row includes its
existing associated tests unless separately named. The 80-file current census
is partitioned once; counts identify review coverage, not deletion allocations.

| Group (files) | Current duty and disposition |
| --- | --- |
| `anyonwiki_*` (9) | Source-field inventory, FP comparisons and SL2 source semantics retain different source assertions and primary/independent mathematical checks. Keep; a parsed page or absent field is not a category theorem. |
| `source_universe*` (11) | Current three-source occurrence accounting and independently reconstructed extraction feed `prepare_reference_inputs` and configured-source checks. Keep the source-local denominator, including ambiguous/missing/negative fields; no new selection envelope is needed. |
| `external_record_native_claim_profile_anyonwiki*` (4) | Primary/independent source-native claim interpretation remains used by the current source-validation controls. Keep; source interpretation does not prove its assertion. |
| `ghy_online_capture*`, `gen_kac_reference`, `kac_backend*` (5) | Explicit acquisition, transport and complete query/field-state capture remain current tools. Replace Kac's overwriting/default-fixture output below; retain its mathematical/source interpretation and private execution behavior. GHY already admits a fresh root. |
| `db_anyonwiki`, `db_numeric_categories`, `export_spec`, `recognition_semantics_test`, `kac_peterson` (5) | Decimal recognition, exact-candidate proposal and separate Weyl/Verlinde numerical controls retain their limited authority. Consolidate export publication below; do not infer exact source equality or complete matrix data from recognition. |
| `fusion_rings*`, `enum_reconcile*` (4) | The Python finite multiplicity-bound enumerator and independent exhaustive source-key reconciliation remain current controls alongside native N search. Repair empty-window and output behavior below without replacing the independent canonicalization. |
| `based_ring_exact_structure*` (4) | Current adjoint/grading/subring derivation and independent source reconstruction are used by structural and cross-lane consumers. Keep; a based-ring identity does not establish these structural claims. |
| `based_ring_canonical*` (4) | Independent canonical-SAT/LRAT proposal and proof controls remain selected assurance. Keep; tests without an external LRAT tool do not claim a new E3 proof. |
| `solver_verifier_complete_based_ring_isomorphism*` (3) | Product-guided and separate fixed-order full-fibre searches serve exact comparison and R4 cross-lane controls. Keep both algorithmic roles, not just one matching fingerprint. |
| `solver_verifier_exact_modular_datum_comparison*`, `solver_verifier_causal_product_modular_projection_independent`, `characterize` (5) | Complete modular projection, two-path exact comparison and scoped structural invariants remain current consumers. Matching modular data or a catalogue miss is not category equivalence or novelty. |
| `fusion_realization*`, `a4_neargroup_certificate_test`, `category_l0_rank4_a1_level7_even_proposal_test` (4) | Constructive N witnesses, source certificates and complete cross-lane subcategory controls remain distinct from a public worker smoke test. Keep their selected scopes; do not restart the full R4 campaign. |
| Current complete-pipeline controls (14) | `causal_discovery_positive_test`, `completeness_semantics_test`, `db_schema_test`, `exact_runtime_attestation_test`, `metamorphic_test`, `mult_control_test`, `negative_test`, `nocat_solver_contract_test`, `numberfield_test`, `solver_verifier_contract_test`, `solver_verifier_object_executor_test`, `solver_verifier_object_matrix_test`, `solver_verifier_scalar_quotient_progress_test`, `spec_v3_e2e_test` exercise maintained owners, exact negative/incomplete/operational scopes and actual consumers. No complete replacement for these responsibilities was established; their old filenames alone do not establish obsolescence. |
| `obstructions*`, `trace_form_independent_test`, `rung0_differential` (4) | Selected necessary conditions, independent quotient trace-form arithmetic and Python/native input controls remain distinct assurance. Keep; shared inputs do not imply independent equation compilation. |
| `gen_lean_cert*` (2) | Selected formal-source generation remains available through the documented Lean entry. Its `GENERATED/NOT_CHECKED` result is not proof and is not a new mandatory M3 theorem. |
| `lattice_contracts*` (2) | The v1 lattice skeleton is explicitly separate from the current v2 interpreter in the full-chain design. Leave its disposition to that owner; theory does not infer deletion authority from its flat location or its old contract. |

No further complete mathematical group is proved obsolete or fully replaced
by this review. This ends the requested responsibility-disposition unit, not
P1-R or the scale investigation. Prior retired source-universe aggregates,
own-reference catalogues, fixed S1/S2 workflows and old archive protocols
remain producing-revision duties; they are not restored to make old commands
work on current main. Existing architecture/operating instructions identify
their source/data requirements. No historical mathematical data are deleted.

### One fresh-output boundary for reference work

The source review identifies three concrete related defects, not removable
mathematics:

- `enum_reconcile.main` always overwrote the committed reconciliation fixture.
  Its reversed interval `2..1` also executed no comparison and returned exit
  zero with `all_match=true`; both behaviors were reproduced in a disposable
  root, without touching the actual fixture.
- `export_spec` separately validated/wrote the N-only and numeric F/R paths
  using truncating writes. Both could replace an existing selected input or
  earlier export.
- `gen_kac_reference` defaulted to an ignored fixture path and used atomic
  replacement even when the selected capture already existed. Atomic replacement
  does not preserve the original observation.

The resulting chain is source interpretation/comparison, complete result
assembly, then one explicitly selected new-file write. `enum_reconcile.reconcile`
returns its complete report; the CLI requires a positive nonempty covered
interval and `--output`. Its schema, source duplicates and both mismatch
directions are unchanged. The exporter has two data builders and one shape
check/write/summary boundary. Kac retains explicit write/check/dry-run actions;
check is read-only, dry-run needs no path, and write has no implicit fixture
fallback. All three reuse `evidence.files.resolve_output_path` and
`write_bytes_new`; existing output is refused before source work. The old Kac
replacement writer and N-only export writer are removed, not retained behind
aliases. There is no new hash, schema, migration layer or generic writer service.
An interrupted new file is incomplete diagnostic material, not a valid capture
or a basis for replacing the original.

### Qualification, scope and next decision

The six reconciliation controls pass, including exact matches, source duplicate
occurrences, both mismatch directions, invalid/uncovered/empty intervals,
existing and guarded outputs, missing output and source failure. Recognition
controls pass with both N-only and actual recognized/unrecognized F/R paths;
new output controls cover Kac explicit/configured destinations, no destination,
existing/guarded state, read-only check, dry run and failure before publication.
Kac backend controls and source-universe controls also pass, preserving the
current independent/exact source-role boundaries. No real Kac acquisition was
launched, and this is not a rerun of all external source integration.

Two bounded actual-source before/after consumers compare against `ce3dcbcc`:

1. The released rank 1--4 N canon and local AnyonWiki records yield identical
   complete reports and counts **1/2/4/10**. All **89** observed original canon,
   historical-report and selected source files remain byte-identical. Recorded
   calls take 0.416 s before and 0.242 s after; these are regression timings,
   not a performance claim or new category-coverage result.
2. Three actual AnyonWiki exports have identical output bytes and return
   metadata: `FR_2_1_0_1/cat_1_1_2` (8 F/4 R),
   `FR_2_1_0_2/cat_1_1_1` (15 F/5 R), and `FR_1_1_0_1` (1 F/1 R).
   All **70** observed source files remain unchanged. No fresh category proof
   or exact equality to finite decimal source is inferred from that comparison.

The two file sets may overlap and are not summed into a unique total. Temporary
outputs are automatically removed; no checkout, source capture or DB copy is
retained. The original source trees and completed data remain read-only.

This unit adds **one executable source /205 test-inclusive lines**, giving
**448 /212,185**. It improves actual reference-tool ownership and preserves
necessary mathematics; it is not a physical contraction or a sufficient plan
for the unchanged **300 /120,000** limits. Other owners have supplied no new
joint-plan input at this boundary. Their pending decisions constrain only
shared changes and the final scale/receiving claim.

Self-review decision: **conclude this bounded responsibility review and repair**.
Do not renew it as another census or pursue tiny scalar cuts to manufacture
closure. Connected current-source matrix delivery and actual receiving remain
open; any new structural replacement needs an actual covered responsibility
and consumer, while substantive high-rank/multiplicity science remains eligible
on its own question-led merits. The alternative primary-N migration needs a
real complete-consumer/deadline cutover, not another feasibility measurement.
No full G0/G1, whole-head mathematical qualification, independent receiving,
remote publication or whole P1-A/P1-R completion is claimed here.

## Exhaustive layout reference belongs to qualification — 2026-09-28

The next bounded owner review uses `6e7ec398`. Python/native N-context
agreement does not close the public process boundary: native single/batch
SP2 and independently callable `ScalarRefinements` still consume the native
context. The earlier feasibility result is not upgraded to a replacement,
and no unchecked-context option, callback or second runtime is introduced.

The review does find one concrete ownership problem: the factorial exhaustive
layout algorithm and its permutation helper live in production
`ScalarIdentity.jl`, but their sole executable consumer is
`scalar_identity_canonical_layout_test.jl`. Both functions move intact to
that existing qualification owner. Only the schema constants receive explicit
module qualification. No reference mathematics, input domain or independent
automorphism check is removed; ordinary callers retain the pruned kernel and
cannot accidentally call the exhaustive reference as a production fallback.

A Julia syntax-tree comparison proves that every remaining production
expression is unchanged, ignoring source line locations. A separate literal
comparison verifies the complete moved reference after undoing only the
constant qualification. The six complete native controls pass: canonical
layout, scalar identity, signatures, SP2 identities, scalar refinements and
canonical SAT. Coverage includes all **21 named exhaustive comparisons**, the
rank-16 **20,160**-element full action, genuine-multiplicity N, noncommutative
rings, zero support, label/gauge changes and all **1,325 refinement assertions**.
The original Z3 fixture's parent/child identities, complete sets, counts,
lineage and bytes remain unchanged.

Public configured-runtime/deadline, explicit-zero NF/NFR and braided-batch
controls also pass: selected/native/mixed and relabelled occurrences retain
their complete outputs, duplicates, order and typed failures. The two frozen
source files match the tested development files. All selected
checks exit zero in **171 s** by terminal timestamps; no performance gain,
full ordinary gate, large S3 gauge rerun or new category proof is claimed.

Production loses 161 net lines and qualification gains 161: **zero net files
or lines**, still **448 /212,185** including tests. This improves responsibility
placement, not physical contraction or whole primary-N unification. The
optional full cutover and sufficient joint P1-R plan remain open. This unit
was chosen over automatically continuing the closed A2 metric/ribbon study;
neither its scope nor its success supplies a new release gate.

`WORK/theory-n-reference.jzUTROpr` retains **164 KiB** of launchers, terminal
log, AST/reference comparison and the exact two-file source patch. Its worker
and passive observer are closed; the 92 MiB expanded source is removed after
consumer checks. The source is recoverable from Git `6e7ec398` plus the patch
and the subsequent development commit. The shared environment and original
scientific data are unchanged. Independent receiving and publication are not
claimed.

## One primary N owner across identity and refinement — 2026-09-28

This whole-responsibility replacement over `ee4869ad` follows the earlier
11-context/seven-kernel feasibility study. Python `identity.spine` now supplies
canonical N, its source transport and every Aut(N) action to native singleton,
batch and scalar-refinement consumers. The duplicate optimized native N
search is removed. Exact native F/R character lattices, support strata,
parent/child identities and refinement mathematics remain unchanged.

The existing process owner launches a Python preparation child, which replaces
itself with Julia. Both stages share one process group and deadline; no new
supervisor, callback, persistent cache or public unchecked-layout option is
introduced. The native consumer binds the supplied source map to the complete
input N. Ordinary Python post-kernel structural/lattice validation remains
outside that interruptible process boundary; this is not a stronger public
whole-call timeout guarantee. A source-only reproduction caught reliance on
inherited `PYTHONPATH`; the child now starts from its actual source package
root and restores the native command's original repository working directory.

`compute_scalar_refinements(spec_raw)` preserves a single public operation:
the same Python N owner prepares its context, and `ScalarRefinements` performs
complete parent verification, finite child solving and independent checks.
It returns ordinary exact data, not a new receipt, bundle or persistence
protocol. Its actual `ScalarRefinements`/`GaugeClasses`/`ExactIdeals` dependency
closure is now classified live-core; this is not blanket qualification of
every exported operation in those modules. The test-only context adapter is
explicitly not an independent oracle. Native exhaustive layout, independent
automorphism and SAT checks retain their separate mathematics.

All six native suites pass, including **21 exhaustive layout comparisons**,
the rank-16 **20,160**-element action and **1,325 refinement assertions**.
The Python N owner also passes **89 exhaustive comparisons**, its independent
tensor-group controls and full large-action checks. Original stored identities,
complete refinement values, classifications, partitions, lineage and bytes
remain unchanged. Public complete NF, zero-support/noncommutative, nine-input
F batch, explicit-zero, relabelled/mixed-field and original-gauge consumers
pass. The three remaining consumer groups take **211.78 s**, with peak RSS
**2,172,354,560 bytes**. Final source-only admission, same-PID exec, deadline,
complete refinement and actual native progress controls pass in **39.75 s**.
The new preparation deadline control stalls N itself; cancellation is an
unavailable identity, never a category refutation.

The closing consumer trace also removes the production-only reconstructed
`Nrows` field that the old native search needed. Its sole remaining test
consumer now reads the original parent's N directly. All 1,325 native
refinement assertions pass again in **30.54 s**; the public original-value/byte
consumer passes again in **27.32 s**, both with zero swaps.

The fixed public-boundary comparison reuses the original feasibility inputs:
all **11 complete N contexts** and **seven complete NF/NFR identity kernels**
agree, together with six fusion and three braided batch occurrences, including
duplicates. Both source pullbacks preserve the complete N. The twisted S3
input is N-only here; its former unresolved full identity is not retried.
The complete comparison process takes **69.08 s before /71.76 s after**, with
**818,593,792 /823,230,464-byte** maximum RSS and zero swaps. This single
fixed-workload observation is about **4% slower**, consistent with added
Python-process preparation; it is not a universal benchmark or speedup.
The replacement is retained for coherent primary ownership and preserved
usability, not as a performance advance.

Earlier launcher, obsolete progress-expectation and text-decoding failures are
retained with their corrected reruns. The broad scalar module was stopped
after its complete NF/batch and seven phase cases, before the unrelated large
S3 gauge study; it is **not** reported as a complete suite pass. The final
source-only launch issue was reproduced before repair and separately rerun.
Lifecycle and its self-test, 75 scientific-reference registrations, 20 privacy
controls, all 120 active-document link surfaces and the scoped diff pass.
No whole-head G0/G1, fresh high-rank category, widened refinement domain,
physical qualification or independent receiving is claimed.

The test-inclusive change is **one added source /344 fewer lines**, leaving
**449 sources /211,907 lines**. This closes the selected responsibility
replacement, not the joint **149-file /91,907-line** gap or whole P1-R.
The alternative near-group braiding-obstruction study already has its
theorem and executable controls; repeating it was not an unmet scientific
question. Conclude this unit without a scalar micro-optimization follow-up.
Select subsequent useful high-rank/genuine-multiplicity work against the
remaining source-backed structural or receiver gaps; no new owner decision
or acceptance has been supplied.

Bounded logs, the before/after complete comparison outputs, drivers and the
tested executable patch remain under `WORK/theory-primary-n.vWqPMrMo` (less
than 1 MiB). The exact source is recoverable from `ee4869ad` plus `source.patch`.
After confirming terminal success and no consumers, the owned 92 MiB expanded
source and its compute/observer session were removed. The redundant intermediate
comparison output was removed; its observations remain in the log, while the
baseline and final complete outputs are retained. Original scientific data
and the shared qualified environment are unchanged. No remote publication
or independent receiver acceptance occurred.

## One scalar coordinate and gauge-action owner — 2026-09-29

`ScalarIdentity` and `GaugeClasses` independently implemented the same primary
scalar F/R coordinate universe and integer gauge action. Those are duplicate
responsibilities, unlike their different single-presentation identity,
finite-family quotient/replay and refinement claims. Existing
`CanonicalGaugeLattice` now owns both constructions and the unchanged joint
F/R convention; all affected consumers use it. Refinement and the finite-family
driver no longer call a private coordinate helper. No compatibility alias,
new source, format, solver, acceptance rule or code-version lock is added.

The coordinate denominator includes every permitted non-unit F/R entry;
strict units remain implicit, and zero supports remain the callers' full
support-restricted problem. F and R use the same ordered gauge vertices and
relative signs. Noncommutative fusion identity does not acquire a braiding.
This is a scalar action compiler, not a general matrix gauge implementation.
The independent Python C7 coordinates, action and lattice algorithms are
unchanged; primary reuse is not independent mathematical qualification.

Qualification uses frozen `c61513da` plus the retained executable patch:

- Eight native invocations pass: coordinate/lattice, scalar identity, complete
  signature reference, SP2, both finite-family quotient profiles, refinement
  and matrix equivalence. Their measured times sum to **135.69 s**, with a
  maximum **2,183,430,144-byte RSS** and zero swaps. The new direct-action tests
  check every integer entry against one-gauge-generator F/R ratios, including
  empty rank one and reversed label orders. Existing matrix controls retain
  non-diagonal GL(2), operational failures and scoped DISTINCT/EQUIVALENT.
- All coordinates and complete F/joint action matrices agree with both exact
  predecessor implementations on **11 retained inputs**: **66 checks**,
  **4.05 s**, **600,064,000-byte RSS**. Rep(A4) tests its support only, not
  scalarization of multiplicity two. Rank-16 and twisted-S3 comparisons do not
  compute full identities or assert category validity.
- The actual public path preserves all **11 N contexts**, **seven complete
  identity kernels** and **six fusion/three braided batch occurrences**,
  including duplicates and diagnostic zero supports. Entire current kernels
  also equal the previous primary-N study's retained outputs. Original inputs
  remain unchanged. Whole process: **70.83 s**, **827,998,208-byte RSS**,
  zero swaps. This is a correctness/cost observation, not a paired speedup claim.
- Independent C7 controls pass in **40.53 s**, **750,403,584-byte RSS**, zero
  swaps, including primary-core poisoning, complete minimizer fibres,
  non-saturated-lattice and multiplicity rejection, and live-owner comparison.

The first quotient launch omitted its required profile argument and failed
before the relevant computation. Its log is retained; corrected `fusion` and
`braiding` invocations pass without changing source. Original refinement
values/identities, observer-failure semantics and complete-coordinate refusal
remain covered. This is not a full G0/G1 run, new category, general matrix
identity, numerical qualification or downstream acceptance.

Lifecycle coverage and its self-test, 75 scientific-reference bindings,
20 privacy controls, 458 local link targets in the five affected documents,
the task ledger and scoped diff checks pass. Documentation records the new
primary owner without changing the scientific or independent-assurance scope.

Production source shrinks by **76 lines**; with the direct mathematical
controls the net change is **20 fewer executable lines**, unchanged file count:
**451 sources /215,421 lines**. The joint scale gap and whole P1-R remain open.
Conclude this responsibility replacement rather than adding a scalar
optimization campaign. Repeating already qualified A2/affine cases is not an
unmet release capability; actual receiving and source-backed structural gaps
remain separate next duties. The fixed receiving cutoff is not expanded.

Bounded logs, drivers, complete comparison output and the executable patch
remain under `WORK/theory-scalar-action.SMbgXv4o`; the source is recoverable
from `c61513da` plus `source.patch`. No original scientific data is replaced.
After terminal success and a no-consumer check, the owned 93 MiB frozen
checkout, extracted predecessor files, empty temporary directory and passive
observer session were removed. The compact qualification record remains;
the shared qualified environment and all original inputs are unchanged.

## Theory review of common assurance responsibilities — 2026-09-29

**Decision:** the theory responsibilities in full-chain's
`docs/reports/common-test-coverage-plan-2026-09-28.md` align with the scientific
release scope. Endorse those responsibilities, **not a future test selection,
test retirement or a new gate**. The draft names published baseline
`5ff726a2`; it is owner-held uncommitted work over the observed full-chain
`64e99a6e5`. The present review uses theory **60933cb8**. The inspected draft
is retained once in `WORK/theory-common-assurance.M0zMbiqU/reviewed-proposal.md`
so later revisions are not mistaken for reviewed content. No other worktree
is edited or accepted.

This is a concrete owner-coordination unit rather than an additional category
study. It addresses the remaining shared qualification/receiving duty while
the fixed theory delivery is under review. Neither a new optional symmetry
case nor another source-count census resolves that duty.

### Source-backed scientific boundaries

| Responsibility | Current evidence and required interpretation |
| --- | --- |
| Genuine-multiplicity validity and feedback | `MethodDevelopmentLoopTest.test_complete_matrix_worker_proofs_and_negative_feedback` uses full Rep(A4) NF/NFR. It scales complete two-dimensional F or R blocks by two, preserving invertibility and units; rejection must reach **pentagon** or **matrix hexr** respectively. Its shared case driver checks the exact proof subject, typed feedback, missing-coordinate revision and absence of positive delivery for rejected input. Do not replace this by zero-matrix tests or count matrix-shaped pointed data as genuine multiplicity. |
| Scalar research revision | `test_controlled_failure_and_successful_revision` uses an injected exact associator/braiding inconsistency and checks the recorded fusion-positive/braiding-negative diagnosis, then revision. This is a discriminating scripted boundary test, not independent mathematical reconstruction or a model's natural research performance. |
| Complete independent coordinate accounting | `verification.matrix_polynomials_test` compares an independent Cartesian coordinate oracle with path joins for six full tensors, including noncommutative fusion and multiplicity three. It checks every unit-position mask and incomplete/mutated mathematical data. These obligations differ from one positive verifier invocation. The historical fixture is a mathematical vector, not an old protocol or hash-lock authority. |
| C7 and scoped identity | `jl/matrix_equivalence_test.jl`, called by the actual common Julia entry, covers exact positive witnesses, non-diagonal GL(2), selected negative certificates and separate replay. `identity.presentation_pair_test` covers complete parent/evidence joins and finite partitions. Validity alone cannot discharge identity or negative-certificate guarantees; unresolved identity cannot invalidate an already complete category. Neither a finite partition nor a same-source replay establishes global classification or algorithmic independence. |
| Exact arithmetic and optional reductions | Complete coefficients, field embeddings, splitting/source premises, zero/unit conventions and fallback/nonresult behavior retain their specialized qualification. Those controls are selected for affected semantics; the common Rep(A4) path does not qualify all fields, reductions, high-rank cost or arbitrary-N completion. |
| Actual matrix receiving | The same complete-matrix case driver exports the original proof, prepares a real lattice task and queries actual F/R blocks through a lattice Worker. It checks all exported presentation values, original proof bytes, unknown identity and NF-without-R behavior, with subprocess execution forbidden during receiving. No second synthetic positive fixture is needed to represent this shared obligation. |
| Operational versus scientific outcomes | Existing Worker tests carry native process/dependency failures as operational nonresults, preserve the actual exception chain, and prevent a failed retry from borrowing an earlier terminal. A requested profile outside the supported domain is not a category refutation. |
| Physical and runtime-agent claims | Rep(A4) is a validity/genuine-multiplicity control, not a general modular target. Known physical-profile controls and applicable metrics/ribbon/nondegeneracy evidence have their own consumers. Python Worker dispatch is not actual DSH transport, scripted revision is not model ability, and neither theory test qualifies numerical convergence or a lattice phase. These latter meanings retain full-chain/numerical ownership. |

### Reconcile the draft with the actual receiving source

The draft's baseline observation about whole-module common execution is not
the current theory gate. `scripts/prepush_suites.sh` already selects **37**
Worker/method controls and **29** public research joins, alongside its separate
Python/native mathematical suites. The full program suites remain available
through the existing option and affected-semantics selection. This is an
observed current selection, not a new count lock. The draft's older timings and
coverage descriptions must not be treated as measurements of the receiving
head or as instructions to perform an already completed split again.

The current invertible matrix-coherence negatives also resolve the draft's
concern about relying on earlier zero-F/zero-R probes. Preserve their actual
assertions when reconciling source. There is no new production scientific
defect identified here, and no justification to delete the broader C7,
exact-number, source/splitting or independent equation controls. Do not add
their Cartesian product to every push either. The existing
[governance boundary](../REPOSITORY_GOVERNANCE.md#gate-applicability-contract)
continues to select G2 from changed propositions and dependencies; the common
gate does not replace that review or automatically escalate into G3–G6.

A separate inspection followed the preceding joint-action driver's
orientation mistake. The existing public C7 result already contains bound
`candidate`/`reference` subjects, `mapping_direction` and
`gauge_coordinate_basis`; canonical pair ordering may invert the submitted
map. Original result reading preserves these fields, and the native tests
assert their meaning. This is **not** a missing interface: use the complete
original evidence and its declared direction instead of adding another
witness wrapper, inverse-map protocol or current-source check.

### Qualification and receiving disposition

The production, test, gate, integration and contract trees under `prototype`,
`scripts`, `integrations` and `harness` are unchanged between qualified
`667a9f62` and reviewed `60933cb8` (direct Git diff, not a runtime source lock).
The existing **976.27-second** G0/G1 result in
`WORK/theory-candidate-closeout.BTJH1EVC` includes the selected real matrix
coherence controls, the public joins and the complete common Julia entry.
This review reuses that evidence at its original scope; it does not relabel
it as a freshly executed gate or an independently accepted combined head.

Fresh bounded checks pass: the independent matrix-polynomial control covers
**12,101** path predicates, **595** unit predicates and **15** mathematical/
claim mutations in **6.04 s**, maximum RSS **247,857,152 bytes**. Four selected
operational/retry/exception-chain tests pass in **5.144 s** (**6.22 s** whole
process), maximum RSS **569,376,768 bytes**. Their injected failures test
classification, not a new native-backend qualification. No long computation,
model trial, source/environment/DB copy or persistent worker is launched.

Full-chain can use this theory response while reconciling its actual combined
selection and record any accepted scope in its existing receiving report.
Numerical/physical guarantees still need their owners' review. The fixed
**1a54a203** theory delivery is unchanged; this later note is supporting review,
not silent expansion of the cutoff. A stale older cutoff in one checkpoint
entry is corrected to that same current delivery, with no remaining duty
removed. Current mathematical source and the **451 /215,605** census are
unchanged. Common-test agreement does not supply the still-missing joint
structural/scale implementation plan or complete P1-A/P1-R/M3.

## Shared exact algebra for confined matrix research — 2026-09-29

Source **c3d6f340** closes a concrete research-tool gap rather than extending
the completed D(A4) action study. Several recent matrix methods repeated
quadratic-field scalar decoders and encoders even though production already
owned general exact root ordering and field arithmetic. The existing method
kit now freezes that same `backends.exact_algebraic` source alongside tensor
recoupling. Methods can load it without repository access, decode selected
embeddings, compute in a common field and serialize exact coefficients.
This is candidate-generation mathematics, not independent proof authority.

`backends.scalar_alphabets` separately owns the two bounded scalar-domain
selectors shared by verification and identity. Their ASTs are unchanged apart
from explicit calls to the exact owner. All current consumers and the two
producing-source records move together; no compatibility wrapper, new method
protocol, source lock or second codec is added. Recorded helper reuse remains
independent of today's module. Necessary organization adds **one source and
78 lines net**: **452 /215,683**, not a contraction or whole-P1-R closeout.

Qualification:

- **26** kit/advertisement controls pass in **4.228 s** (**5.41 s** whole,
  **138,067,968-byte RSS**). These include exact conjugate/root expectations,
  invalid literals, no repository imports, both complete multiplicity-two
  Rep(A4) recouplings, actual confined construction/verification and reuse
  with current helper lookup forbidden. The new root control first compared
  different exact expression forms; exact complex expansion corrects the test.
- Number-field controls pass in **11.19 s /108,789,760-byte RSS**, including
  all **122** selected twenty-fourth-field literals and unsupported/malformed
  domains. No algebraic algorithm is replaced.
- The original rank-14, maximum-multiplicity-two D(A4) action method replaces
  its hand-written codecs with the shared module. Its entire output equals
  the prior report; all four functors, 497-channel maps and composition data
  are retained, not only their summaries. Method execution takes **1.471 s**.
  The composite's complete C7 check is **EQUIVALENT, 24.682 s**, against the
  unchanged original **62,317 F /539 R** parent. No parent reproof occurs.
- Current S3 scalar verification passes, and the entire Python identity equals
  the previously retained complete native result (**18.805 s**); a phase-valued
  C3 method crosses actual construction/verification/identity (**1.326 s**).
  Both producing-source records contain the moved selector. Matrix
  double-braiding diagnostics also preserve the original unit-only transparent
  object result. The final consumer run takes **48.48 s**, maximum RSS
  **1,846,001,664 bytes**, zero swaps; **137 original files** are unchanged.

The initial selection mistakenly forced another unchanged native S3 gauge
calculation, already documented above as unsuitable for this kind of boundary
qualification. It was stopped after **208.21 s** and replaced by the retained
complete-result comparison, not treated as a failed category or passed native
test. Its bounded log/driver remain. No full scalar suite, ordinary G0/G1,
model-ability trial, new category or speedup is claimed.

Read-only controls before and after source cleanup preserve **121 files**:
nine reports, five complete comparisons, two complete category proofs and
three historical unresolved attempts remain distinct. Reads forbid backend
launch, current-source lookup and new evidence writes. Necessary drivers,
bounded logs and evidence remain at `WORK/theory-exact-kit.MHPxvRsr`; the
93 MiB frozen checkout, empty staging and sole observer are retired. Actual
source is recoverable at `c3d6f340`. Existing receiving **1a54a203** is not
silently enlarged; this is a separately qualified follow-up. The joint scale
plan, actual receiving and all other release obligations remain open.

### Shared navigation owner-fix co-review — 2026-09-29

The selected unit checks the delivered repair of the actual large-matrix
input defect above, rather than continuing an optional D(A4) subproblem or
repeating the source census. Full-chain commit **10835c6d**, checked on clean
publication head **9ad9055e**, replaces unpaged `member_keys` with
`member_count` and exposes complete keys through `keys_only` on the existing
JSON paging interface. Its four existing role read declarations expose the
same option. Theory changes no owner source, introduces no pager and does not
adopt unrelated numerical/continuation changes.

The independent check uses both original rank-7, maximum-multiplicity-two A2
complete category and proof inputs through `export_category_input`, actual
task preparation and `Worker.dispatch`. Subprocess launch and closed-category
construction are forbidden throughout. For **each** input:

- All **9,360 F keys and values** read back exactly. At 7,000 characters per
  page this takes **50 key pages /215 value pages**; the owner's report uses
  8,000-character pages, so its page counts differ without a coverage change.
- A one-character F selection returns **318 bytes**, including the actual
  Worker envelope, instead of the reproduced **318,554 bytes**. Eight such
  selections return **2,014 bytes**. Metadata does not reproduce the key list.
  This improves bounded agent navigation, not algebraic solving complexity.
- Multiple key selections agree with individual reads. The **133 N rows**,
  exact multiplicity-two R leaf/block and **151-/171-bit integer** controls
  remain exact. Unicode and rational-string values are preserved.
- **15 adverse controls** refuse missing/ambiguous/malformed JSON, invalid
  offsets and path selections, undeclared resources and an unauthorized role.
  Original malformed text remains readable without asserting a parsed value.
- Category input retains its source parameter; proof-only input does not
  invent one. The respective **15 /10 task files** are byte-identical after
  reads, as are all **13 original evidence files**.

Eight committed navigation/cache/authorization controls independently pass in
**0.553 s**. The complete original-input check takes **27.75 s** including
startup, maximum RSS **201,228,288 bytes**, zero swaps. Its initial driver used
the wrong field name `objects`; correcting it to the existing `labels`
contract resolves that harness-only failure. No production defect is inferred
from it. This is not a full gate, live model trial or new mathematical proof.

`WORK/theory-navigation-coreview.4etWQkTH` retains the bounded driver, results
and logs, about **28 KiB**. Both success and failure paths clean their temporary
tasks; the clean owner source is reused in place, without another checkout,
environment or DB copy. The owner head and clean tracked state are unchanged.

**Disposition:** conclude the selected owner-fix co-review. Integrating this
qualified fix into theory/main remains pending, and reverse acceptance of
the fixed theory delivery **1a54a203** remains separate. Do not repeat the
same paging qualification merely to fill the receiving wait, or turn the
fourteen remaining release duties into completed work. Source integration is a
bounded follow-up when the owner batch is available; independent useful
P1-A/P1-R work does not wait for it.

### Shared navigation integration on theory — 2026-09-29

Theory receives the navigation-only changes from **10835c6d** over its
**6e055d8e** base: one shared reader, four existing role declarations, affected
tests and comparison-role guidance. The reader matches the owner bytes and all
four decorated read functions match its syntax trees. Bundled numerical
pause/continuation changes and other-owner task state are not imported. No
second pager, schema or source lock is introduced.

The prior complete A2 key/value qualification above is reused, not rerun.
**16 focused controls** pass in 0.854 s (2.01 s whole, 136,347,648-byte peak
RSS), covering all four actual role interfaces, paging, exact values, invalid
JSON/selections and authorization. The comparison control is augmented to
check its key view and passes again in 0.259 s. Original completed-data joins
through actual task preparation and lattice Workers give:

| Input | Full F coordinate count | One-character response | Selected exact-value controls |
| --- | ---: | ---: | --- |
| Rank-18/max-17 near-group N/F | 118,101 | 322 bytes | First/last coordinates, zero and nonzero entries in a 17-dimensional mixed block |
| Rank-17/max-1 central child N/F/R | 4,096 | 317 bytes | First/last F coordinates; the complete export retains all 256 R coordinates |

Both joins preserve complete exports, first/final key pages, unknown identity
and three invalid-key-request refusals each. **14 original files** and the
respective **10 /15 task files** remain byte-identical. Backend launch,
recompletion and current-implementation snapshot lookup are forbidden during
these reads. The complete join takes **7.78 s**, maximum RSS
**1,351,254,016 bytes**, zero swaps; this is receiving cost, not a solver speedup.

The bounded driver/results/logs remain at `WORK/theory-receive-navigation.4ljoBU`;
temporary tasks are cleaned and no checkout, environment or DB copy is kept.
The net addition is **43 executable/test lines**, with no new source file:
**452 sources /215,726 lines**. This is concrete input usability, not contraction.
Conclude this local integration; main publication, later exact-helper receiving,
the joint structural/scale plan and final M3 qualification remain separate.

## Observed resource causes reach research feedback — 2026-09-29

The original A2 tensorator study on `9d586cbb` exposes a concrete research-use
gap: its full Smith attempt records exit `-24`, but the confined backend gives
no specific cause and the Worker replaces even supplied resource reasons with
a generic wall/memory/output list. An incorrect memory-exhaustion interpretation
was corrected in that study. This unit fixes the information flow, not the
resource policy or mathematics. It is selected instead of automatically
continuing A2 gauging, another case-size increase or another source census.

`backends.confined` now records the actual observed wall, sampled RSS/private
storage, stream/output or CPU/file-size signal condition in the existing
`reason` field. CPU/file-size messages state the observed signal and configured
allowance; they do not claim an independently measured exhaustion. Unexplained
SIGKILL remains an execution failure, not guessed OOM. Monitoring failure before
the deadline remains an implementation failure. The existing Python and Julia
adapters pass that result onward, and method execution preserves its scrubbed
bounded reason in the ledger, immediate response, feedback and method history.
A backend without a cause reports that absence explicitly.

No new status, schema, wrapper, resource threshold, monitor or acceptance rule
is introduced. Original scientific predicates, output completeness, process
cleanup and launch authority are unchanged. Other shared users were traced:
lattice calculation, proposal checking and finite-action research already
retain the execution result rather than replacing its reason. They need no
parallel patch. Numerical solver implementations and other worktrees are not
changed.

The new controls fail on the base: four resource-reason propagation cases and
missing cause fields for CPU/file-size signals and sampled RSS. The first
signal-control draft also neglected Python's ignored SIGXFSZ disposition;
resetting that disposition fixes the test setup before the recorded baseline.
After the implementation:

| Qualification | Result and whole-process cost |
| --- | --- |
| Five targeted controls: reason propagation, signals/RSS/output/monitoring, wall deadline, native probe and private storage | PASS; 3.39 s, 108,167,168-byte maximum RSS |
| All 18 method-boundary controls, including the preceding propagation test | PASS; 1.99 s, 116,457,472-byte maximum RSS |
| Native runtime boundary, actual confined Julia success/failure and injected SIGXCPU | PASS; 4.43 s, 362,528,768-byte maximum RSS |
| Eleven shared calculation/action controls, including normal-exit/limit race, observer failure, successful exact work and denied reads | PASS; 3.61 s, 120,258,560-byte maximum RSS |
| Original complete A2/report/C7 reads and rational controls | PASS; 1.18 s, 114,147,328-byte maximum RSS |

All report zero swaps. Signal injection tests diagnosis and transport, not a
CPU-performance comparison. The original-read driver preserves **99 files**,
including the original generic resource reason and failed rationale, with
backend execution, current-source lookup and artifact writes forbidden.
No completed category or witness is reverified merely for this change.
The native adapter test uses a temporary empty project; installed dependencies
and environments are not changed. Test-owned staging cleans itself; bounded
logs remain at `WORK/theory-resource-causes.yLDr9v` (about **36 KiB**), with no
snapshot, DB copy or active worker.

This closes a concrete diagnostic-ownership defect in the existing research
chain, not a new category, a mathematical speedup or whole P1-R. It adds
necessary focused controls rather than deleting independent mathematics.
Runtime/operator guidance travels with the code. Full G0/G1 and independent
receiver acceptance were not rerun or inferred; this later delta remains
outside the already accepted fixed `1a54a203` delivery.
No new proof, full gate, model-ability trial or whole-release claim is made.

## One canonical witness-generator stream — 2026-09-29

Over `14a163f8`, four representations duplicated the same `sparse_stream@v1`
byte framing in `Witness`: Singular, dense-exponent sparse polynomials, native
sparse generators and Laurent replay polynomials. One encoder now owns term
ordering and framing; small representation adapters retain exact coefficients
and buffer only the current polynomial. The redundant toric wrapper retires.
The different canonical-JSON encoding is not this stream and remains required.
No new digest, check, format, source lock or compatibility layer is added.

This shares serialization, not mathematical acceptance. Full equation
reconstruction, cofactors, GB checks, trace forms, localization/zero strata and
field embeddings are unchanged. The selected alternative was extending the
completed A2 action or repeating the already closed near-group braiding
obstruction; neither is automatically the next scientific task.

| Affected qualification | Result / whole-process time / maximum RSS |
| --- | --- |
| Complete C4 regression, including independent literal-stream and mutation controls | PASS / 79.93 s / 1,733,066,752 bytes |
| Complete positive-completeness regression | PASS / 68.99 s / 2,744,647,680 bytes |
| 72 comparisons with the actual pre-change encoders: QQ, cyclotomic and cubic fields, both monomial orders and negative Laurent powers | PASS / 11.25 s / 904,216,576 bytes |
| Four original certificate reads against their retained full replay results | PASS / 31.40 s / 1,999,224,832 bytes |

All runs report zero swaps. Original certificate bytes (**134,818 bytes**) are
unchanged: current R6_003/R4_010 proofs replay, while two older experimental
R6_003 artifacts retain their existing `binding_analysis` refusal. These two
are not newly accepted or rewritten. The current complete suites include
adverse certificates; matching encodings alone would not establish mathematics.

Production loses 61 lines; 36 lines of discriminating controls give **net -25
executable/test lines, no files**, now **452 /215,774**. This closes one
duplicated responsibility, not the still-missing sufficient whole-owner plan
or a performance claim. Lifecycle coverage, 78 scientific references, privacy
controls, ledger and diff checks pass. Full G0/G1, downstream acceptance,
remote publication and whole P1-A/P1-R closeout remain separate.

`WORK/theory-witness-stream.6Ss3ou` retains about 156 KiB of bounded drivers,
logs and read results. The former encoder is read directly from its recoverable
Git commit for qualification; no checkout, environment or DB copy was created.
The worker completed, its read-only observer closed and empty staging removed.

## Unambiguous original research input selection — 2026-09-29

The A2 action/algebra study exposed an actual research-interface gap on
`8e339dc8`: two distinct authorized historical run roots named `worker` were
both listed as `worker`, but every corresponding `read_method` was refused
as ambiguous. Method source/history/predecessor/reuse selection and report
inputs independently resolved only a basename. Reading one root at a time
worked around the problem but could not express both selections in one call.
No category proof was wrong; the input composition capability was incomplete.

One authorization selector owner now gives each configured root its shortest
distinguishing directory suffix. A unique basename stays short; two `worker`
roots become, for example, `first/worker` and `second/worker`. These are exact
keys into the launch's existing grant, not arbitrary paths or permanent
scientific identities. Repeated/symlink aliases of one actual root are listed
once. Names are computed before excluding the current run, so authorized and
excluded roots remain distinct, with stable meanings when the grant order
changes. An ambiguous basename, invented suffix, absolute host path or traversal
is refused before reuse or attempt accounting.

`describe`, `list_methods`, source/history inspection, predecessor selection,
reuse and original-report inputs share this resolution. C7 witness reports
already use that same report-input owner; their mathematical and complete-parent
requirements do not change. A qualified selector is encoded as one local reuse
directory component, so its slash cannot create nested storage namespaces.
Existing reports are read through their recorded paths; none is rewritten or
made conditional on current code. There is no new schema, permission syntax,
hash, registry, source snapshot or compatibility framework.

The regression is reproduced before the change. **15 affected Python controls
pass in 3.635 s** (**4.81 s whole process**, maximum RSS **128,139,264 bytes**):
history paging, native-source permission, explicit derivation, original-report
intake, witness prerequisites, malformed-input refusal/retry, completed attempt
accounting, withdrawal and preserved nonresults. The two new controls also
exercise three-component suffixes, symlink/deduplicated grants, own-root
exclusion, two simultaneous distinct reports, two distinct same-method reuses
and their separate repeated execution/feedback. Final repeat controls pass in
**0.403 s** (**1.51 s whole process /108,281,856-byte maximum RSS**).

An actual DSH launcher, scripted model, Worker and confined Python method
consume the original coherent-action and failed experimental algebra reports
from the two same-named roots. The method itself is reused from a third root
also named `worker`, selected as `new/worker`. The completed manifest preserves
that selector, one admitted report/slot, zero candidates and zero validations.
The action and trial keep their distinct statuses and the original parent
receipt; all **75** observed original files remain byte-identical. Original
complete parent/C7 reads prohibit backend launch and current-source lookup.
The final whole consumer takes **3.19 s /177,307,648 bytes**; the preceding
unique-method-root control takes **4.04 s /180,600,832 bytes**. All reported
runs have zero swaps. These are actual scripted consumers, not a model-quality
study, fresh category proof or independent full-chain acceptance.

Runtime/operator guidance now tells callers to use advertised selectors rather
than guess basenames. This is a concrete P1-R responsibility repair accompanying
high-multiplicity research, selected over automatic gauging/center expansion.
Production grows by **13** lines and discriminating tests by **88**:
**452 sources /215,875 lines**, not a physical contraction or whole-P1-R closeout.
No mathematical kernel, predicate, proof subject or data format changes; the
unchanged long native suite/full gate is not rerun for this input-selection
qualification. Scientific-reference/lifecycle, task, privacy and diff checks
cover the corresponding source/document record. A receiving owner still needs
to accept the later interface increment on its actual combined head.

`WORK/theory-method-root-selection.AhD9e7` retains about 148 KiB of bounded
reproduction/qualification logs, the real consumer and summaries. Test staging,
the temporary method copy and empty spill directories are removed after
terminal/no-consumer checks; about 2.2 MiB of disposable Node caches are moved
to Trash and remain recoverable or regenerable. No scientific
evidence, existing environment, source checkout or parent DB copy is removed.
No worker remains. Earlier proofs and the completed A2 science unit stay closed.

## Read-only package caches for native research — 2026-09-29

This unit starts at `508644c2`, after the complete original rho-output reduction.
It addresses a demonstrated research-execution cost, not another half-braiding
solve: the confined Julia owner forced every method to reload and compile all
installed packages. That cost was already material before original-field
algebra. The selected alternative was another rho completion attempt or another
shared-owner census. A fixed-input loading comparison could instead improve
the existing tool chain without changing any mathematical predicate.

### One owner, unchanged confinement

`backends.julia_process.isolated_julia` now uses Julia's documented
[`existing` module/package-image modes](https://docs.julialang.org/en/v1.12/manual/modules/).
The installed runtime used for qualification is Julia 1.12.6. Compatible
installed caches may be read; no cache creation/update, package installation,
precompilation child or unrestricted fallback is enabled. Julia itself decides
cache compatibility. There is no new package-version/hash lock or science cache.

A temporary read-only depot view contains links to the already selected
package/artifact trees and the current-runtime cache directories named by the
selected manifest. It does not copy an environment or grant the whole host
depot. Cache names not provided by that view are absent and fall back to source
loading in the same confined process. This matters: merely denying read access
to a real cache directory makes Julia fail with `EPERM`, rather than take a
cache miss. The existing empty-project `Downloads` control exposed that
intermediate implementation failure; the final view resolves it without
granting unrelated cache contents. Package extensions with no provided cache
can likewise compile in-process. Private scratch, declared outputs, deadline,
resource observation, typed nonresults and cleanup keep their existing owner.

Execution metadata records `package_caches=existing_read_only` as a policy,
not a claim that all packages used a cache. Previous `disabled` executions
retain their original metadata and outcomes. The change is neither conservative
attempt resume nor a way to skip completed-category verification.

### Fixed workload and actual scientific consumer

The preliminary probe freezes the baseline's two execution modules and reads
the original rank-18/max-17 coefficient home and 17-dimensional rho pencil.
It loads the same three exact field levels and all matrix/offset coordinates,
returning exact shape, degrees and sum diagnostics; it does not solve the pencil.
Both modes use the same installed environment, source and inputs, with a local
180-second/12-GiB grant. The initial probe's top-level Julia variable-scope
error is retained, not counted as a complete-path result.

| Fixed preparation | Whole wall time | Maximum process RSS |
| --- | ---: | ---: |
| Disabled package caches, corrected complete probe | 95.44 s | 2,156,167,168 B |
| Existing-only caches, preliminary confined comparison | 9.40 s | 1,172,881,408 B |

Both complete, report zero swaps and have equal exact diagnostic outputs.
Package loading alone takes 87.12 versus 1.95 seconds; the gain is not a
faster algebraic solver. The preliminary comparison changes only the frozen
runner's cache flags/read roots; its raw baseline metadata still says
`disabled`, while the explicit `experimental_cache_mode` records the tested
mode. The production implementation is qualified separately, not inferred
from that monkeypatched probe.

The actual method-development Worker then supplies the unchanged original
complete parent and qualified pencil by their existing selectors, freezes
the native method and reads its untrusted report. The final method checks
**all 289 matrix and 17 offset coordinate round trips** in the original
64-by-2-by-2 field tower. It also matches the earlier exact diagnostics. The
whole propose/input/execute/feedback/retention/read path takes **20.83 seconds**,
maximum RSS **4,768,759,808 bytes**, zero swaps; the confined call is 19.16 seconds.
This workload includes the 64.9-MB complete parent, unlike the smaller probe,
so those two timings are not a matched end-to-end speedup. All 18 observed
parent/pencil files are unchanged, with zero category candidates/validations.
No rho solution, new category or complete-category speedup follows.

### Qualification and retained boundaries

- Native process controls pass, including an actual disposable precompiled
  package, observed cache use, cache absence/source loading, unchanged cache
  bytes, forbidden cache/source writes and an unreadable unselected-cache
  sentinel. The same control fails on the old disabled-cache implementation.
  Existing manifest-provenance, standard-library, deadline, failure, injected
  SIGXCPU and process/observer controls also pass; final expanded run 10.05 seconds.
- All **10** method-development confinement controls pass in 59.864 seconds
  (60.95 seconds whole), including exact codec controls, complete matrix
  revision/reuse with fresh verification, ordinary report output and forbidden
  host/network/child/trusted-evidence actions. Their mathematical acceptance
  remains with the unchanged full verifier.
- The shared native Pauli consumer agrees with Python on **all 11** existing
  complete cases. In the enlarged 16-test module, 15 pass and one errors because
  `petsc4py` is absent. A separate guarded rerun confirms that error occurs
  without reaching the changed Julia boundary. This is not a qualified whole
  numerical suite; no numerical implementation or environment is changed.
- Original NF and old/new method/report readers run with writes, backend
  execution and current-source lookup forbidden. All **39 original files**
  remain unchanged before and after cleanup; the old `resource_stop` stays a
  resource stop, and new research reports stay untrusted.

Programs, reports, failures and logs remain at `WORK/theory-native-cache.i9Qve2`.
The completed compute session and its one watcher are closed. After byte
comparison with Git, the 40-KiB temporary baseline source package is removed;
its two implementation files remain recoverable from `508644c2`, and the
preflight driver records their use. Private test depots, generated input staging
and runtime views are disposed by their existing contexts. No scientific
evidence, original parent, installed environment or DB is deleted.

This is a locally qualified tool/ownership improvement with **27 production
and 81 test lines added**, no new executable file: **452 sources /215,983 lines**.
It is not physical contraction or whole P1-R completion. Shared-consumer
receiving remains a separate later increment in the existing handoff; F-R2,
the joint scale outcome, active-document semantic review and final release
qualification remain open. No full gate, model study, remote publication,
new scientific claim or automatic restart of the rho solve occurs here.

## Shared Reynolds intertwiner owner — 2026-09-30

Implementation **`0302fd3d`**, over `59995b90`, addresses a concrete method
reuse gap exposed by the [essential A4 study](essential-a4-cocycle-study-2026-09-30.md).
That confined program repeated exact Hom construction already used by four
production constructor/action call sites. The same pure Reynolds mathematics
now lives in `completion.tensor_basis`; representation, graded-double and
quotient-action callers use it directly, and the existing confined helper
freezes it with recoupling. The private predecessor and its references are
removed, without an alias, new module, executor or acceptance predicate.

The algorithm, seed order, normalization and reduction are unchanged. Matrix
allocation no longer calls the constructor's private helper; it uses the same
sparse `DomainMatrix` representation directly. A supplied positive Hom
dimension must be established completely, not used as a search cap. Action
laws and invariant averaging on the permitted seed space remain caller
premises; projective graded actions need their actual inverse matrices and
compatible grade-dependent multipliers. The helper checks whether a first
covector/vector is cyclic, falling back to full matrices otherwise. Callers
still check complete reconstructed intertwining, grading and tensor
decomposition. Optional Hermitian normalization is linear in its first
argument. None of these generation checks substitutes for category verification.

The actual tool description, frozen helper, runtime skill and operator guide
travel with the owner move. Original methods retain their original helpers;
they do not silently gain the new function. Explicit method adaptation selects
the current tool kit. No source/version lock or compatibility parser is added.

### Qualification

- **30** focused method/advertisement controls pass in **4.361 s**. The new
  control routes complete normalized A4 projection and projective C2-double
  injection constructors through the frozen helper and preserves full output.
  Existing confinement/reuse, zero-coordinate accounting, source/report and
  operational controls remain.
- The existing independent full-matrix Reynolds and graded-double controls
  pass in **42.89 s /153,698,304 B maximum RSS**. They retain noncyclic cases,
  repeated multiplicities, rational/complex nonorthonormal gauges, exact
  full linear-system dimensions, normalized gauges, projective inverses and
  grading. Seven complete constructor cases agree with independent full
  averaging; corrupted matrix entries, incomplete bases and duplicated
  multiplicity maps are rejected. These are affected mathematical controls,
  not tests of an alias or source-text identity.
- A new confined method explicitly adapts the original essential A4 program
  to use the shared Hom tool. It still checks all cocycle/DPR/module premises,
  character denominators, reconstructed maps and full decompositions before
  shared recoupling. One deliberately duplicated basis fails as
  `implementation_failure` before a candidate, in **10.871 s**. The valid
  invocation returns complete **497 N /62,317 F /539 R**, rank 14/max-2, in
  **59.847 s**, with **115,621,888 B sampled RSS**.
- Ordinary fresh validation gives **PROVED** in **43.813 s**. Full exported
  coordinates equal the original complete category, including zero and unit
  entries. Actual prepared task/Worker reads preserve the multiplicity-two R
  block, normalized unit F block and unknown identity without a backend or
  current-source lookup. The entire two-attempt construction, validation,
  feedback and consumer process takes **122.42 s /2,708,062,208 B maximum RSS**;
  all 39 observed original method/module/proof files remain unchanged.
- Before storage cleanup, old/new proof and method reads preserve **102 files
  /87,646,782 bytes**, including the original negative outcomes and pair
  distinction. Writes, backend execution and current-helper/source lookup
  are forbidden. This read takes **7.63 s /487,145,472 B maximum RSS**. The
  separate 78-file original-only read also passes.

All measured processes above report zero swaps. The valid construction cost is
similar to the original 59.003-second method; this is ownership and method-use
qualification, not evidence of a speedup. The new output repeats an already
proved category, not a new discovery or independent global identity.

Ordinary G0/G1 passes on the same clean frozen `0302fd3d` source in **842.37 s
/2,815,000,576 B maximum RSS**, with zero swaps. This includes 38 common
Worker/method controls, 29 public research joins and the native scientific
kernel. Its first
driver invocation incorrectly forced `zsh` on the `sh` gate, which failed before
any tests in 0.05 seconds. That failure is retained; the follow-through invokes
the script's own shebang and does not repeat completed science. The optional
skill-format checker cannot run because its interpreter lacks PyYAML; the
frontmatter is unchanged and the focused instruction diff is reviewed. No
project environment or permission is changed to accommodate that check.

### Receiving and work-unit boundary

`WORK/theory-shared-intertwiners.dzv8YHc4` retains **2.8 MiB** of actual
programs, drivers, logs and result summaries. After successful qualification,
clean-source and no-consumer checks, the **25-MiB duplicate control worker** and
**93-MiB frozen checkout** are removed. The control's complete temporary proof
is no longer retained; its producing source is recoverable at `0302fd3d` and
its measured full-data comparison remains recorded. The original scientific
category, proof, methods and failures remain at their original A4 root. A final
original-only read after disposal preserves **78 files /61,938,402 bytes** in
**3.86 s /383,287,296 B maximum RSS**, zero swaps, with writes, backend execution
and current-source/helper lookup forbidden. The owned completed computation
and passive observer are closed. No original DB, parent or environment is
removed, and no second scientific database is delivered.

Receive the shared mathematical owner, all four production callers, affected
independent controls, frozen-helper exposure and runtime/operator guidance
together. Existing T1-T3 or native-constructor receiving does not cover this
increment. Full-chain/numerical implementations are untouched; actual receiver
acceptance and publication remain separate.

This selected unit improves practical method extension and ownership. The
test-inclusive census is **452 executable files /216,220 lines**, a net
28-line increase, not physical contraction or closure of the approved scale
gap. All existing P1-A/P1-R/M3 obligations remain. Conclude the demonstrated
tool gap after qualification, rather than automatically build a generic
representation solver or optimize this case further.

## Observable composite matrix ribbon checks — 2026-09-30

Implementation `bdadd009` closes the native prerequisite identified in the
[F-R2 co-review](theory-receiving-closeout-2026-09-29.md#theory-co-review-of-f-r2).
It was selected against further optional A4/near-group case extensions: the
existing public-interpretation plan needs an observable complete mathematical
call. Full-chain retains public evidence/task/Worker integration; theory does
not take over that implementation or promote a physical profile.

`verify_unitary_ribbon_child_v2(...; progress=...)` forwards the existing
verdict-inert observer through pivotal reconstruction, full matrix monodromy,
Drinfeld scalars, induced pivotal coordinates and metric/F/R isometries.
Standalone pivotal/balancing checkers and their character-system producers
accept the same optional observer. Finite phases report exact completed/total
and failure coordinates; matrix phases expose block dimension. No percentage
for the whole calculation, proof authority or resume authority is inferred.
The caller's process owner still enforces its wall deadline: observer exceptions
are deliberately swallowed, so they cannot enforce cancellation.

The lineage previously rebuilt identical pivotal operators twice. It now
checks induced coordinates against the complete operators reconstructed in
that same call. It retains full involution/scalarity and every pivotal scalar
equation, fair duality, exact dimensions, balancing/ribbon and spherical
crosschecks. Nonzero/unit-normalized derived coordinates follow from the
already checked rigidity, braiding invertibility, canonical unit and twist
domains. Supplied coordinates retain their cheap domain checks. This is not
a persistent cache, a producer-supplied certificate or independent assurance.

### Qualification and original inputs

The fixed original inputs are the unitary A2 rank-7/max-2 category and weighted
affine rank-11/max-9 category. No parent proof or category is regenerated.
Complete returned tuples, including explanatory data and scoped failures,
match baseline `102abfee` on all eight positive/adverse cases:

| Per original parent | Outcome and preserved scope |
| --- | --- |
| Correct complete twist and Gram witness | `PROVED`, relative to supplied parent; no product authority |
| Missing twist coordinate | `INPUT_INVALID`, not a refutation |
| Altered twist coordinate | `DISPROVED` for the supplied balancing equation |
| Positive but incompatible multiplicity Gram block | `UNRESOLVED`, `rejected_candidate_metric_only` |

Normal, disabled and deliberately failing observers return equal exact results.
Each positive call reconstructs pivotal blocks once. A2 completes 133 pivotal,
monodromy, coordinate and Gram/R blocks, seven object phases and 1,635 F
isometries. Affine completes the corresponding 131 blocks, 11 objects and
1,641 F isometries. Wrong twists and metrics emit the actual failed phase and
partial count; they do not report completed success.

The 132 unitary-witness and 107 refinement-checker assertions pass in
**17.83 s /1,618,690,048 B** and **10.79 s /985,186,304 B** maximum RSS.
They include non-self-dual/scalar and genuine-multiplicity controls, nonunitary
gauge changes, semion/Yang–Lee conventions, dense/sparse N denominators,
malformed inputs, nonscalar pivotal obstruction and observer failures.
The baseline case process takes **16.49 s /1,711,341,568 B**; the new complete
comparison, additional silent/failed-observer calls and original reads take
**22.86 s /1,874,345,984 B**, all with zero swaps. These different work counts
are not a speedup comparison. The observed positive calls take 3.737 s for
A2 and 0.346 s for affine, versus 3.715/0.313 s in the unobserved baseline;
startup and the remaining full checks dominate. Repeated construction is
removed, but no whole-path speedup is claimed.

The original-proof/category-input reads preserve **62 files /4,217,777 bytes**,
with writes, backend execution and current-source lookup refused during reads.
An initial baseline driver assertion failed because it compared a Julia Symbol
with a JSON string; the corrected driver passes without changing the source or
scientific inputs. Its failed log is retained, not counted as a scientific
negative. The existing complete refinement solver (109 assertions) and scalar
refinement consumer (1,325 assertions) pass in **22.88 s /1,267,449,856 B** and
**29.13 s /1,485,832,192 B**, zero swaps. These exercise raw character sets,
parent stabilizers, action-equivariant lineage, complete orbit accounting,
rank-one and empty-set semantics. Ordinary G0/G1 passes on the frozen
`bdadd009` source in **770.13 s /3,062,562,816 B maximum RSS**, zero swaps,
including 38 common Worker/method controls, 29 public research joins and the
native scientific kernel. It does not qualify a new physical profile or
independent receiver.

### Receiving and storage closeout

`WORK/theory-ribbon-observation.V2atZLrB` retains **804 KiB** of the actual
programs, before/after result summaries, failed-driver evidence and test logs.
After terminal status, clean-source and no-consumer checks, the reused
**93-MiB frozen checkout** is removed; both revisions remain recoverable in
Git. No parent, environment or category database was copied or removed. The
owned computation and passive observer are closed. The final read after
disposal preserves all 62 original files in **0.98 s /118,767,616 B maximum RSS**,
zero swaps, with writes, backend execution and current-source lookup refused.

Receive the native owner, affected controls and current refinement instructions
together under the existing F-R2 handoff. Full-chain retains public proof/witness
binding, process deadlines, interpretation/task/Worker/comparison integration
and its actual accepting commit; numerical meanings stay with their owner.
This native dependency is concluded. Do not turn another optimization or a
larger benchmark on this already checked route into the default next science
task. Subsequent work must select a substantive question or demonstrated
structural gap against the remaining release duties.

The implementation adds no executable file or new owner. The test-inclusive
census is **452 sources /216,364 lines**, net 144 lines including controls;
this is a concrete observability/data-flow improvement, not closure of the
approved scale gap. Public parent/witness binding, shared consumer acceptance
and all other P1-A/P1-R/M3 duties remain separate.

## Report reads independent of execution inputs — 2026-09-30

On `7b2f2b51`, selecting an original HI research report still reads and returns
all frozen execution inputs. The native source report returns 128,398 bytes;
the quartic source report returns 67,370 bytes, of which only 4,597 remain
without code/helpers. Controlled unavailable code makes both intact reports
unreadable. This is a concrete method-research dependency, not a verifier cost.
The adjacent `feedback`, `list_methods` and `read_selected_report` paths already
read their own recorded data without opening execution source.

The existing `read_method` owner now accepts `include_source`. A selected report
defaults to false; ordinary method inspection defaults to true. Explicit false
also serves history-only inspection. `source_included` distinguishes omission
from missing evidence; explicit true retrieves the exact recorded source and
helpers and still refuses unreadable inputs. Actual execution/reuse keeps its
full input checks. No second reader, archive, cache, schema version, backend
permission or mathematical predicate is introduced. Runtime, operator and
design guidance describe the same boundary.

Qualification on the working implementation over `7b2f2b51`:

- **27 Python controls pass** in 1.529 s (2.42 s whole process,
  129,810,432 B maximum RSS). Local/authorized-prior Python and Julia reads
  preserve all outcomes, off-page report selection, empty optional selection,
  exact requested code and read-only state; invalid flags and unavailable code
  are distinguished. Reuse and execution admission remain covered. One expanded
  control initially failed because a newly created native method was expected
  to contain only the old two helpers; the same failure is reproduced with the
  original reader. Its assertion now checks the current captured bundle, while
  the separate historical two-helper control still checks the original bundle.
- **28 DSH host controls pass.** Actual public 12-verb advertisement and three
  model-facing tool dispatches preserve the boolean and report/source/history
  choices (3.31 s /97,042,432 B). No model campaign or package update is used.
- Original HI reports, all three method versions/eight attempts and the complete
  rank-26/max-25 N/F proof reopen without backend or current-source lookup.
  All **74 files /36,094,605 bytes** remain unchanged. The quartic report reply
  is now 4,623 bytes, versus 67,395 with explicitly requested code; the larger
  native report remains 85,677 bytes, with no report-data truncation.
  A real confined method consumes the original selected report, preserving its
  four powers/677 equalities and untrusted-report status. The complete check
  takes **1.84 s /497,762,304 B**; the confined call takes 0.063 s. All measured
  processes have zero swaps. This is neither a new proof nor an F/R speedup.

`WORK/theory-method-report-read.dZFasgXy` retains about 196 KiB of actual
control source, logs (including the stale-fixture failure) and the small
report-consumer record. No source snapshot, environment or category DB was
copied; no worker remains. No full gate is rerun for this reader-only unit:
the last combined G0/G1 remains `d2abec0d`. Receive this owner, controls and
guidance together through the existing code handoff; sender checks are not
independent acceptance. The source delta is seven production and 56 control
lines, with no new executable file; the joint scale/release duties stay open.

## Source identity without a second pair-result protocol — 2026-09-30

On `b09cffe0`, current source identity already follows original complete proof
to checked source orbit to selected partition in `identity.cyclic_near_group`.
The native Corollary-5 module also carries a separate pair schema, hash,
fourteen authority flags, verdict serialization and replay. Only its own test
uses that pair protocol. Current/dynamic-source searches and the introducing
history show no maintained proof consumer requiring it. Historical results
remain interpretable with their producing revision; source input artifacts
bound to complete proofs are not this retired output protocol.

The native owner now directly returns every cyclic automorphism matching the
two fully checked, decoded exact source systems. It preserves the independent
mathematical comparison and unchanged canonical-orbit implementation, without
sorting inputs by record ID or refusing identical inputs. Source/backend
errors propagate rather than becoming a negative theorem result. Noncyclic
and different-order inputs are refused; the ordinary Python finite-abelian
owner retains its broader domain. No new result format, cache or acceptance
path is introduced. Actual matrix-C7 certificates and original proof/input
contracts retain their different consumers and are unchanged.

Qualification uses a stopped frozen `b09cffe0` snapshot plus exactly the native
module/test delta, compared byte-for-byte with the final working files:

- Baseline native controls: **35 pass**, 20.53 s /1,958,379,520 B maximum RSS.
  Final controls: **38 pass**, 41.12 s /2,720,956,416 B. Added scope includes
  self/renamed inputs, exact witnesses versus orbit equality, both arithmetic
  routes, observer failure, invalid mathematics under a valid source ID,
  unsupported backend, trivial group and a valid noncyclic V4 source refusal.
  Expanded controls explain the longer run; no performance gain is claimed.
- **Four Python/native orbit cases** pass; all **13 generated output files**
  match the baseline bytes. Final bridge cost is 18.30 s /1,917,911,040 B.
  **Ten focused Python controls** pass in 0.019 s (0.84 s whole process).
- Original rank-18/max-17 and rank-26/max-25 complete N/F proofs, source orbits,
  category inputs and actual method-retained-input readers pass in
  **15.62 s /1,278,738,432 B**. All **14 files /100,451,776 bytes** remain
  unchanged, with backend execution, writes and current-source lookup refused.
  They retain 118,101 and 500,477 F entries and unresolved category identity.
  Singleton partitions and cross-group comparisons are refused, not counted as
  new positive partition controls. An initial driver incorrectly expected a
  singleton partition; its refusal/log is retained and only the driver was
  corrected. All measured runs have zero swaps.

`WORK/theory-source-pair-owner.DNDqI3Io` retains 420 KiB of actual qualification
programs, small control outputs and logs, including the failed driver. The
93-MiB frozen checkout and empty staging directory are removed after terminal,
source-equality and no-consumer checks; original databases/environments are
neither copied nor removed. The owned worker and passive observer are closed.
The implementation remains in the development checkout and Git history.
The final read after disposal again preserves all fourteen original files in
15.41 s /1,282,162,688 B maximum RSS, zero swaps, under the same read-only and
no-backend/current-source controls.

Receive the native owner, independent controls and architecture guidance
together. Current source/proof reads need no reminting or parent reproof.
No new scientific category, general equivalence or receiving claim follows.
The two-source delta is **158 production lines removed /18 control lines
added**, with no file removed: **452 sources /216,303 lines**. This resolves a
specific duplicate protocol, not the whole structural/scale gap. The last
combined G0/G1 remains `d2abec0d`; final joint qualification, actual receiving
and all other M3 duties retain their own scope.

## Post-receiving structural decision input — 2026-09-30

Sender `395ca3f8` has the same six theory Python packages and Julia tree as
received PR #112 (`3c1bbd1d`). The
[receiving acknowledgement](theory-receiving-closeout-2026-09-29.md#publication-receiving-reconciliation--2026-09-30)
closes obsolete pending tool deliveries. It does not supply another contraction
or make the following structural obligation disappear.

Counting the existing lifecycle inventory, without excluding tests, gives:

| Disjoint path region | Sources | Lines |
| --- | ---: | ---: |
| Six theory Python packages | 106 | 50,479 |
| Native mathematical source (`prototype/jl/src`) | 37 | 34,697 |
| Other native drivers and controls | 62 | 22,717 |
| Remaining prototype and shared Python | 87 | 32,712 |
| Realization | 97 | 60,175 |
| Lattice | 12 | 2,467 |
| Integration | 22 | 5,255 |
| Operations and other shared source | 29 | 7,801 |
| **Total** | **452** | **216,303** |

These are physical source regions, not execution closures, ownership transfers
or deletion lists. In particular, the remaining prototype includes shared
Worker code; a `claim-scoped` label can include necessary current mathematics.
If the last four regions stayed fixed at 160 sources /75,698 lines, the first
four would have to fall from 292 /140,605 to 140 /44,302 to satisfy the existing
whole-repository constraints. No current qualified replacement map establishes
that 96,303-line reduction. This is a demonstrated planning gap, not a proof
that no maintainable smaller architecture can exist.

The next scale decision must therefore name a sufficient owner-coordinated
structural plan or explicitly review the scope/constraint conflict. Do not
silently relax the ceiling, delete independent equations/tests, reclassify
source out of the census, or extrapolate small cuts to claim a solution.
The five structural acceptance conditions remain necessary either way.
F-R2 has a concrete public-consumer gap; F-R3/F-R4 still require their bounded
full-chain traces, not a presumed removal. None supplies booked savings yet.
Theory's received responsibilities are not reopened merely to fill the queue;
new implementation needs an identified structural or capability outcome.

## Independent complete verification boundary — 2026-10-03

This is the first authorized batch of the
[finite reconstruction plan](../design/theory-development-execution-plan.md#finite-transition-to-the-first-release),
locally qualified on `a16365886` plus the bounded working delta. It is neither
a replacement framework nor whole P1-A/P1-R or release completion.

The actual caller trace finds an adequate existing independent path:
`verification.closed_object.execute_closed_presentation` / its CLI → qualified
scalar or matrix predicates → `persist_closed_execution` / `reopen_closed_execution`
→ the public `realization.category_input` reader. Research membership and run
accounting belong in `search.programs.validate`, not this operation.
`evidence.finite_symmetry` additionally materializes a proposal and retains its
construction context; that distinct responsibility is not made redundant by a
complete-data call. Optional identity does not gate the independent proof.
No wrapper, runner, schema, registry, verifier or store is added or retired.

One real inconsistency was reproduced: with eligible complete scalar N/F/R and
no configured native runtime, the ordinary API raised `ClosedObjectUnavailable`
while the same input with `scalar_only=True` was `PROVED`. The scientific owner
now performs its existing Python-domain selection for both complete profiles.
The narrow flag still restricts its domain; callers do not need it merely to
access eligible Python arithmetic. Matrix/other-field selection, all complete
predicates, typed nonresults, actual subject binding and original-proof reads
remain unchanged. This is a dependency/usability repair, not a new algorithm or
a demonstrated speedup for high-rank mathematics.

Qualification:

- Extended the existing `solver_verifier_object_executor_test.py`, rather than
  retain a second direct-operation test suite. Its complete run passes in
  **83.13 s**, maximum reported RSS **1,762,885,632 bytes**, zero swaps. The
  default scalar API and CLI work without Julia; original-proof reads work after
  removal of the temporary input, with current-source collection and fresh
  computation forbidden. Exact failure controls and retained-evidence checks
  remain in the same test owner.
- The genuine-multiplicity CLI control constructs Rep(A4), rank 4 / maximum
  fusion multiplicity 2, with 19 N rows, 123 F coordinates and 15 R coordinates.
  Complete NF and NFR pass; the actual category-input reader preserves every
  original coordinate and their distinct completeness types without a backend.
  Invalid input is not accepted as a category.
- A preliminary direct-API control also passes complete NF/NFR, missing F
  (`INPUT_INCOMPLETE`), invalid input (`INPUT_INVALID`) and unavailable backend
  (`ClosedObjectUnavailable`) cases in **73.58 s**, maximum reported RSS
  **1,767,931,904 bytes**, zero swaps. Its overlapping temporary test additions
  were removed in favor of the existing executor/consumer controls; no separate
  test runner or frozen checkout is retained.
- Existing Python complete-batch and exact-parent controls pass, including
  changed F, zero R, explicit-zero/dense N and unavailable-runtime behavior.
  `finite_symmetry_test` passes its completion/verification/identity and atomic
  read controls. The selected `FusionGroupMapTest` and `CategoryInputTest` run
  **44 tests in 3.322 s**, all passing.

All test outputs use temporary directories and are disposed by their existing
owners. No original category DB, retained research evidence, installed native
environment or other session's source is modified. No new persistent source,
DB copy or computation remains. This is focused qualification, not the full
publication gate, independent review, receiving, a new category, novelty or
physical qualification.

The self-review ends this bounded path: its direct API/reader already had the
right ownership, and the demonstrated entry inconsistency is now repaired.
Further scalar tuning would not advance the planned reconstruction. Next trace
the existing open-method failure/revision/report/complete-output path against
these same operations, using the retained genuine-multiplicity completion study
and rerunning only affected obligations. Remaining capability/consumer cutover
and the joint structural/scale decision stay open.

## Open-method research boundary — 2026-10-03

The second reconstruction batch qualifies the existing open-method path on
`a16365886` plus the preceding direct-operation delta. It was selected before
broader capability moves to establish that direct and research callers use the
same mathematical owners. No new production or test code was necessary in this
batch; passing examples are not a claim that the entire repository is minimal.

The traced responsibilities are:

| Responsibility | Existing owner and boundary |
| --- | --- |
| Run or reuse a method | `method_development.verbs.run_method` / `apply_method` share `_execute`, authorized inputs and the existing confined Python/Julia backends. Research accounting and explicit revision stay here. |
| Receive complete data | `_ingest` uses the complete NF/NFR `search.presented` profiles. Their materialization is a passthrough, not a missing-data solve or a method certificate. |
| Decide category validity | The program's `validate` uses shared `search.programs.validate` → `evidence.finite_symmetry` → `verification.closed_object`, the same scientific owner as direct calls. |
| Explain a failed attempt | Feedback reads that attempt's retained receipt and kernel. Intake, execution and resource failures remain nonresults; a rejected presentation does not refute its fusion ring or method domain. |
| Preserve research findings and source | Reports use the existing experiment output and selected-report reader; method source/helpers and assumptions use the existing version record. Neither needs a carrier category or acquires proof authority. |
| Consume a completed category | The public category-input and task readers preserve complete data, original proof and unknown identity independently of the experimental source. |

These distinctions justify keeping research accounting out of direct operations
while retaining it in the research entry. A report, a method and a verified
category have different consumers; forcing them into one new envelope would
not simplify those responsibilities. No current-code lock, method-certification
registry, compatibility runner, alternative verifier or common memory layer is
introduced. No predecessor was established redundant by this trace.

### Current-source qualification

Thirteen existing tests in `autotqft.search.programs.method_development_test`
pass in **134.129 s** (**134.80 s** process wall), maximum reported RSS
**1,877,377,024 bytes**, zero swaps, no skipped tests. The real confined Python
backend is available and used; this is not the fallback unconfined loop test.
The selected controls cover:

- Complete multiplicity-two NF/NFR, missing-coordinate feedback and explicit
  source repair; invertible wrong F/R blocks reach the full pentagon/hexagon
  checks and fail. The same positive proofs reach actual category/task/Worker
  consumers with complete zero coordinates and unknown identity preserved.
- A refused auxiliary source theorem stays `UNRESOLVED`; removing the
  inapplicable witness and requesting ordinary full verification succeeds.
  Original failure evidence is unchanged. A scalar negative-and-revision
  control separately checks exact diagnostic binding and fresh reuse.
- A rank-11 / multiplicity-9 workload report remains an untrusted finding with
  no candidate or verification, even when its payload claims `PROVED`. Its
  coordinate count is checked by the existing independent path enumeration.
- Prior-report selection and untrusted method reuse, inspection without
  execution-source files, malformed/incomplete and unavailable/resource
  feedback, completed-prefix accounting after interruption, and real attempts
  to modify trusted validation/evidence.

This selects the existing complete-matrix, source-nonresult/revision,
controlled-revision, report, prior-report, untrusted-reuse, partial/interrupted
batch, typed-nonresult, source-independent-read, incomplete-feedback,
backend-diagnostic and confinement controls. It adds no second command registry
or per-edit gate. The full publication suite, unrelated comparison campaigns
and a new live-model run were not requested or rerun.

### Original agent research, not another supplied-answer trial

The two actual studies in
[the completion receiving report](theory-high-multiplicity-receiving-2026-09-25.md#f-actual-completion-research-and-independent-run-accounting)
are read in place from `WORK/matrix-research-receiving-ui7r2d4v` using its
unchanged `receive_completion.py` and current public consumers. Current method
reads also recover both studies' reports, original source and outcomes without
execution or current-source collection. The first retains two reports, an
implementation failure and its revised complete candidate; the second retains
two reports and its complete candidate.

Each original positive proof still supplies rank 4 / multiplicity 2, all
123 F and 15 R coordinates, fixed N/F, exact matrix navigation and the
two-dimensional identity unit block. Eight resources /17 pages match per
study. The 62 and 52 original run files and their five shared parent files
remain unchanged. The combined current-reader check takes **0.323 s**; this is
reader qualification, not a completion or performance rerun.

The first original terminal still says `accounting_mismatch`; it has not been
rewritten as a successful run. Current handoff selects its independently
proved complete result without treating that run-level state as mathematical
authority. Both identities remain uncomputed and neither result establishes
novelty or physical TQFT qualification. No study, proof or method-source copy is
kept by this check; temporary consumer inputs and result summaries are removed
by their existing context owners.

### Boundary decision

Conclude this bounded qualification. The open-method entry already supplies
the required failure/revision, report and complete-output loop over the shared
operations. Do not add a reconstruction harness or rerun this known answer to
manufacture implementation activity. This does not certify broad research
effectiveness, other high-rank domains or whole P1-R modularity.

Next enter batch 3 through construction/materialization and its real program
callers: distinguish needed family mathematics from duplicated dispatch,
coordinate admission and result handling, and choose a whole-responsibility
change only from that trace. Preserve direct mathematical access and original
readers. Remaining advertised operations, independent assurance, actual
receiving and the joint structural/scale decision remain open.

## Construction and structured-operation ownership — 2026-10-03

This batch-3 unit follows the preceding two qualifications on `a16365886` plus
the working delta. It was chosen before scoped-identity work to reconcile the
actual construction callers, not to add another family or framework.

The trace distinguishes necessary boundaries:

- The 14 bounded public families select parameters for the same constructors
  dispatched by `completion.finite_symmetry`; they are not another solver.
  Public search windows do not cap direct representation/A1 mathematics.
- Direct representation/tensor-basis and selected native formula/source
  kernels produce exact data. Generated methods may use those tools or their
  own experimental mathematics; complete supplied data enter `search.presented`
  without a missing-data solve. Construction never grants coherence authority.
- Products materialize once during proposal. Single-parent subcategories
  materialize during validation. Both reach the common closed-object proof and
  retained-result consumers. Full parent and child accounting check different
  subjects; later file intake crosses a mutable boundary, not a repeated check
  within one trusted operation.

One unnecessary distinction is removed across its owner, dispatch, actual
Worker caller and tests: the scalar-only braided subcategory proposal duplicated
the already scalar/matrix-capable `BRAIDED` operation. Current proposals now use
only `FUSION` and `BRAIDED`; mathematical indexing remains in the complete data.
The dispatch has 19 rather than 20 routes, with no lost mathematical domain.
No compatibility constructor, forwarding alias, schema, runner or store is
added. The stacking instruction also now states correctly when products and
single-parent children are constructed. Mathematical kernels are unchanged.

Qualification separates pre-change evidence from the final delta:

- Before the cutover, 23 selected Worker controls pass in **376.822 s**
  (377.08 s process wall, maximum RSS 1,921,810,432 bytes, zero swaps). They cover
  the public family parameters, typed constructor failures, original-gauge
  gauging input, and actual complete matrix NF/NFR subcategory/product proofs
  and consumers. These timings measure a test suite, not one construction.
- On the final implementation, the full `search.presented_test` and
  `search.deligne_test` modules plus four affected Worker controls pass:
  **52 tests /56.563 s**, 56.89 s process wall, maximum RSS 611,287,040 bytes,
  zero swaps. Complete matrix/scalar coordinates, explicit zero/unit entries,
  exact tensor-product bases, full restrictions, nonclosed/incomplete inputs,
  optional metadata, typed failures and current callers remain covered.
- `evidence.finite_symmetry_test` passes in **3.85 s**, including one fresh
  completion and no completion on reopening, atomic publication, negative
  controls and the complete production path.
- A real complete result is generated with the old scalar-only constructor
  before editing. After its removal, the original result/public reader works
  with the entire current constructor table disabled and subprocesses forbidden;
  all nine test files are unchanged. The new braided constructor produces the
  identical complete mathematical subject. The existing evidence reader keeps
  its original restriction check, not the retired construction implementation.
  Old uncompleted scalar-only parameters must be proposed through the current
  profile; no completed DB is migrated or rewritten.

Four original complete results also pass current public export, task preparation
and actual Worker reads with reconstruction, fresh source collection and
subprocesses forbidden:

| Retained case | Rank / maximum multiplicity | Complete F / R | Reader seconds |
| --- | --- | --- | --- |
| Affine local-module result | 7 /3 | 3,367 /97 | 0.118 |
| Cyclic Z17 near-group | 18 /17 | 118,101 /0 (NF) | 2.691 |
| Noncyclic Z4 x Z4 near-group | 17 /16 | 94,370 /0 (NF) | 0.915 |
| Complete C2 method transfer | 8 /2 | 34,635 /229 | 1.734 |

All 28 original files remain unchanged; identity stays uncomputed. The inputs
and original mathematical qualification are in the
[high-multiplicity receiving report](theory-high-multiplicity-receiving-2026-09-25.md)
and the complete C2 transfer (theory source `309aa42c`,
`method-development-loop-2026-09-17.md`, section
`Complete-coordinate construction and qualification`; that later scientific
section is not imported by this receiving unit).
This is consumer preservation, not a fresh proof, independent receiving,
novelty or physical qualification. A first temporary reader probe completed its
affine check but used the exact-data encoder for a floating timing statistic;
correcting that diagnostic to ordinary JSON required no production change.

Conclude the construction/structured-operation unit. The source change removes
a redundant protocol choice, not a mathematical capability; it establishes no
solver speedup or sufficient whole-repository scale reduction. Other kernels
and independent controls remain necessary. Test outputs are disposable; no
new source/environment snapshot, DB copy, model run or long campaign is kept.
The nine-file cutover control is removed after its successful read; no research
evidence is deleted. The lifecycle and 82 scientific-reference checks, 123-document
local-link check, changed-file privacy scan and diff checks pass. All 14
remaining duty groups and the existing completed-history list are preserved.
Next reconcile scoped identity/retention callers, then the relevant bounded and
external obligations. Batch 3, combined receiving, the joint scale decision,
full publication qualification and whole P1-A/P1-R remain open.

## Scoped identity and original-proof consumers — 2026-10-03

This is the next bounded unit of reconstruction batch 3 on `a16365886` plus
the existing working delta. It selects the actual identity/retention chain
before another mathematical experiment. The question is whether different
entrypoints duplicate scientific responsibility, not whether similarly named
checks can be deleted. No production implementation changes are justified by
this unit; adequate current owners remain in use.

| Responsibility | Maintained owner and boundary |
| --- | --- |
| Complete scalar identity | `identity.complete_scalar`, `spine` and the qualified exact kernels compute the full supported F or joint F/R orbit. The native primary coordinate/action compiler is already shared. `independent_scalar` reconstructs its own minimizer fibre, coordinates and saturated lattice; it must not be merged into that primary compiler. |
| Selected matrix comparison | `identity.presentation_pair` resolves the full original positive parents, then owns one native decision/certificate lifetime and its original evidence. A supplied gauge is input, not proof authority; failed search or witness replay is not DISTINCT. |
| Finite selected partition | `identity.selected_partition` owns graph mathematics. The pair reader and Worker feedback bind their distinct selections to complete original proofs before invoking it. Source-theorem equivalence retains its narrower finite-abelian assumptions; none of these is a global matrix identity or family census. |
| Research accounting | `search.programs.validate` owns candidate/validation occurrences, permitted retained inputs and feedback. Same-run construction joins and cross-run proof references remain distinct from the reusable mathematical operation; no copied parent DB or new candidate occurrence is required for comparison. |
| Retention | `evidence.finite_symmetry` checks the construction/result/optional-identity join; `verification.closed_object` resolves the complete recorded execution. The result summary alone is not its full implementation/kernel closure. Unknown identity does not erase complete validity. |

Some complete-proof parsing repeats when one independently callable boundary
feeds another. `ClosedObjectExecution` is a byte container, not an unforgeable
proof capability; removing the receiving check or adding a public
`already_checked` switch would change acceptance. The direct partition owner
already resolves each selected original parent once within its own operation.
No new cache, trusted token, reader framework, schema or lifetime mechanism is
introduced to optimize the remaining boundary reads. This decision does not
rule out a later whole-path improvement with a demonstrated useful workload.

Fresh bounded qualification:

- `presentation_pair_test --selected-partition` passes in **85.81 s**, maximum
  RSS **1,764,081,664 bytes**, zero swaps. Three actual complete NF proofs,
  including multiplicity two, feed an equivalent and a distinct pair, recorded
  certificate replay and the two-class selected view. Thirty semantic-negative
  controls reject altered propositions/parents even with consistent byte
  references. Scope, missing-proof and duplicate selections are checked; the
  partition resolves exactly three parents, without repeating their algebra.
- The full `identity.independent_scalar_test` passes in **39.44 s**, maximum
  RSS **736,837,632 bytes**, zero swaps. Rank one, semion/anti-semion, asymmetric
  gauge and relabelling agree with the live primary owner. Poisoning the
  primary C7 entry does not stop independent replay; partial automorphism
  fibres, nonsaturated lattices, multiplicity scalarization and false authority
  are refused. Explicit zero/unit entries retain their original presentation.
- **16 tests pass in 74.651 s** (74.97 s process wall, maximum RSS
  **1,805,008,896 bytes**, zero swaps): all selected-partition tests, four
  method-development comparison/feedback controls and eight Worker
  retained-input/outcome controls. The graph test checks all 729 four-member
  edge assignments against an independent closure oracle. Actual consumers
  preserve whole selections across paging, refuse report-as-proof authority,
  reread changed inputs, avoid accumulating full presentations and keep
  operational failures distinct from mathematical negatives. An initial
  invocation used an incorrect unittest class name; the corrected complete
  selection above is the qualification result, not that selection error.
- Five existing pair/scalar boundary groups pass in **0.50 s**: supplied
  parents, pair scope, serialized replay/partial failure, configured native
  deadline and saturated-character validation. This is boundary testing, not
  another independent matrix-equation compiler.

Original research evidence is also read with subprocesses and current-source
collection forbidden, reusing the existing receiving scripts without writing
their original summaries:

- All **15 S16 complete positive parents and seven retained equivalence
  witnesses** still give eight classes among the explicit fifteen, using the
  already qualified twist lower bound. The read takes **1.563 s**; **119
  original files** are unchanged. This is neither a runtime DISTINCT
  certificate from twists nor a family classification, novelty, unitarity or
  multiplicity-greater-than-one result.
- The original near-group Worker feedback reproduces its full **three-member,
  two-class** selected source partition in **3.455 s**; **45 original files**
  are unchanged. Global identity and novelty remain uncomputed. The two-read
  process takes 5.32 s, maximum RSS 514,080,768 bytes, zero swaps.

The [receiving report](theory-high-multiplicity-receiving-2026-09-25.md)
retains those studies' actual mathematical scopes and attribution. The previous
construction unit's unchanged finite-symmetry tests retain optional-identity
failure and atomic publication coverage; its four high-rank original consumer
checks are not rerun. The known-long full scalar suite, full matrix research
loop, model studies and heavy campaigns are not launched.

Conclude this unit rather than force a new implementation or continue local
identity tuning. It establishes scoped capability inheritance and actual
consumer preservation, not a new speedup, sufficient physical contraction or
whole-release acceptance. All launched checks have ended; their scratch
outputs are disposed by the existing test owners. No source/environment copy,
new DB, persistent test store or evidence rewrite is added. Next reconcile
claim-required bounded completion and external controls; only a named affected
obligation can reopen a closed census or reference calculation. Combined
receiving, the joint structural/scale decision, publication and whole
P1-A/P1-R closeout remain open.

## Bounded completion and external-control inheritance — 2026-10-03

This closes the remaining bounded unit of reconstruction batch 3 on
`a16365886` plus the working delta. Scalar completion returns untrusted complete
batches; `scalar_attempt` retains invocation/parent causality, `scalar_batch`
owns the original archive, and `bounded_scalar` owns its explicit finite
selection and whole-ring recovery. Complete object verification, coverage,
finite-family quotient and source comparison keep different propositions.
The [closed R4 reference](source-question-admission-audit-2026-09-11.md#joined-ten-ring-proof-audit)
and targeted external claims are inherited at their recorded scopes, not
restarted as censuses or promoted to unrestricted classification.

A real whole-path regression is reproduced: the rank-one native coverage test
reaches the quotient owner but its staged `GaugeClasses.jl` cannot load
`CanonicalGaugeLattice.jl`. The coordinate/action consolidation at `fbe5d855b`
introduced the dependency; the quotient's explicit source set omitted it.
Native tests launched in the full checkout could still pass because that file
was present there. The initial public-chain test fails after **13.92 s**, as
`ScalarQuotientUnavailable`, not a mathematical negative. No original proof is
changed or invalidated by this execution-packaging defect.

The common quotient source set now includes its shared mathematical owner for
both F and joint F/R. The existing quotient progress/control test runs against
that exact staged source set through the configured process boundary, instead
of the checkout. It fails with the same missing-include error before the source
fix and passes afterward. This changes two existing files, not the mathematical
algorithm or an evidence format; it introduces no dependency resolver, registry,
hash lock, compatibility layer or additional runner.

The analogous source sets are inspected before the fix: quotient, fusion C8,
braiding C8, local verification, scalar proposal and generated-method helpers.
All literal `include` forms in these sets are checked, including the relative
`SparsePoly.jl` helper; the missing quotient edge is the only omission found.
All six sets close their current includes after the fix. Matrix comparison and
scalar identity/refinement load their qualified source tree, not this subset
staging protocol. This bounded source check is diagnostic evidence, not a new
runtime gate or a claim to solve arbitrary Julia dependency analysis.

| Qualification | Final result |
| --- | --- |
| Actual public F/R coverage and separate finite quotients, original-parent/denominator and refusal controls | PASS, **44.00 s**, maximum RSS 1,390,706,688 bytes |
| Existing quotient controls on the staged sources, both profiles and meaningful internal progress | PASS, **32.20 s**, maximum RSS 1,122,926,592 bytes; 40 fusion and 38 braided progress events |
| Full bounded-cohort tests | **7 pass /49.313 s**; 49.57 s process wall, maximum RSS 736,804,864 bytes |
| Archive physical/semantic controls, Python attempt controls, full exact modular comparison and independent source-native interpretation controls | PASS, **8.98 s**, maximum RSS 121,683,968 bytes |

All report zero swaps. The bounded-cohort controls preserve empty/negative
returns, complete occurrence counts, interrupted-ring recomputation and fresh
verification of reused complete rings. Completed-result reads remain separate
from producing-source/dependency reuse checks. The external controls preserve
complete mapping fibres, exact field/root ordering (319 polynomials /976 roots),
and the distinct authority of source extraction, mathematical comparison and
category equivalence; 891 source-value mutations are checked. Neither an absent
source field nor an unavailable exact operation becomes a negative theorem.

Current original-proof readers also reopen all **71 complete R4 NF** and **119
complete R4 NFR** presentations, with subprocesses and current-source collection
forbidden. The NF read takes **0.640 s** (1.18 s process wall, maximum RSS
82,329,600 bytes) and preserves 1,846 files; the dependent-NFR read takes
**2.123 s** (2.33 s process wall, maximum RSS 267,468,800 bytes) and preserves
7,010 files, including exact NF-parent/child joins. These reads are not fresh
C8, quotient, independent-witness or native algebra replays. The previous
ten-ring coverage/quotient/empty-domain qualification keeps its original scope
and evidence. Retired orchestration scripts are not restored merely to repeat
their commands.

Conclude batch 3's finite theory-side capability/consumer reconciliation with
this repair. The alternative of restarting R4 or a broader external census
would not address the demonstrated packaging gap. No new scientific family,
classification, model trial or performance gain is claimed. The transient
tests clean their own staging; no checkout/environment/DB copy is retained.
No required first-release external-union or higher-rank census obligation is
discovered or silently closed: broader research/product duties remain in the
existing task routing.

Next is batch 4's theory-side combined-source and structural reconciliation,
followed by actual required receiving and publication qualification. Review the
five P1-R properties, remaining owner implementations and the measured scale
gap together; a set of passing bounded controls cannot waive those obligations.
Whole P1-A/P1-R, the joint scale decision, independent acceptance and publication
are not complete.

Final local checks pass: source-lifecycle coverage (181 live, 276 claim-scoped,
one historical), 82 registered scientific dependencies, all 123 selected
document-link checks, privacy scanning of 44 changed paths, ledger validation
and `git diff --check`. All 14 remaining duty groups and the existing completed
history are preserved. No full publication gate, new independent receiving,
commit, push or merge is claimed.

## Combined reconstruction and receiving boundary — 2026-10-03

**Scope:** the theory tree at `a16365886` plus the locally qualified batches
above. This is batch 4's finite theory-side reconciliation and delivery
preparation, not the final combined release candidate. Other sessions' later
work is not imported or accepted by this review. The alternative was another
C2/near-group investigation; no missing release capability requires that study
to answer the present structural and receiving questions.

### Actual responsibility chain

`completion.finite_symmetry.complete_parameter` accepts a mathematical
parameter, not a Worker or run ledger. Its one constructor table returns data
without granting coherence. `verification.closed_object` directly verifies
frozen complete data and retains/reopens its proof without a candidate or
campaign. `evidence.finite_symmetry.run_real` is the optional proposal-to-result
composition: it calls the existing completion, proof and identity owners and
atomically retains their joined evidence. It does not implement those predicates
again. Its completed reader does not import the fresh constructor dispatcher.

`search.programs.validate` adds run membership, attempt accounting, feedback
and the optional full execution output. Those duties remain outside direct
mathematical verification. Complete proof and constructed-category roots have
different content and consumers; neither root alone establishes physical
qualification. `realization.category_input` accepts either original positive
root through its public reader, and task/Worker consumers keep NF/NFR and
optional interpretation distinct. The confined method owner retains source,
inputs, reports, failures and revision without giving a method authority over
fresh verification. It also supports a useful report without a carrier category.

Thus the reviewed callers use one maintained mathematical implementation per
qualified responsibility. Constructor modules under `search` are a location,
not evidence that a second completion API is necessary. This unit establishes
no reason to add a facade, runner, universal result envelope, memory service or
new verifier, or to remove independent mathematics. It is not a proof that
every remaining module is minimal or that whole-repository P1-R is complete.

### Five structural conditions and the remaining boundary

| P1-R condition | Local source and qualification evidence | What is not closed here |
| --- | --- | --- |
| Scientific ownership | Direct operations and research callers share completion, closed-object proof, scoped identity and retained readers. The scalar-only subcategory protocol has no remaining live caller; common NF/NFR profiles cover both indexings. | Joint acceptance of the selected delivery and remaining other-owner changes. |
| Direct data flow | Independent proof-to-category reads, method-to-complete-output verification, structured children and original-proof comparison use the same objects and declared profiles. Complete supplied data are not solved again. | Actual receiving on an agreed delivery source, not merely the sender's consumer tests. |
| Maintainability | One subcategory restriction implementation and one common isolated quotient source set replace the identified duplication/omission. Native progress controls now exercise the source set actually staged by production. Distinct proof/identity/coverage responsibilities remain. | The physical scale conflict and whole-owner structural decision; a short diff cannot settle them. |
| Practical extension/replacement | Existing confined Python/Julia methods, exact helpers, reports and failure/revision controls support new algorithms without installing a constructor or changing acceptance. Recorded NF-to-R and C2 studies retain their own scientific scopes. | Universal completion, general method effectiveness and new mathematical discoveries are neither demonstrated nor release prerequisites. |
| Preserved usable science | Prior batches cover scalar and genuine-multiplicity NF/NFR, exact fields/zeros/bases, negative and operational outcomes, independent identity, complete original reads and bounded/external controls. No mathematical predicate changes in this reconciliation. | Full candidate qualification, claim-required assurance and receiver acceptance must still name their actual source and scope. |

The existing first-release capability table maps to those same controls:
direct operation/read covers complete data, construction/actual consumers
covers structured and supplied proposals, the open-method unit covers research
and revision, and identity/bounded/external units preserve their distinct claims.
The high-rank original controls and independent mathematical qualifications are
inherited at their recorded domains, not re-established by a small integration
test. No uncovered additional first-release algorithm is identified by this
bounded reconciliation. That is not arbitrary-N completion, an all-source
mathematical audit, or permission to omit remaining release duties.

### Physical source and storage outcome

The unchanged lifecycle inventory and counting rules give the current working
tree below. Counts include tests; these regions are disjoint physical paths,
not one request's execution closure or a division of deletion targets.

| Region | Sources | Lines |
| --- | ---: | ---: |
| Six theory Python packages | 106 | 50,647 |
| Native mathematical source | 37 | 34,790 |
| Other native drivers and controls | 63 | 22,800 |
| Remaining prototype/shared source | 87 | 32,813 |
| Realization | 98 | 67,645 |
| Lattice | 12 | 2,472 |
| Integration | 26 | 6,399 |
| Operations/shared source | 29 | 7,804 |
| **Total** | **458** | **225,370** |

The combined uncommitted implementation/control delta has ten Python paths:
five production files net **-8 lines**, five tests net **+47 lines**, and no new
executable source. Against the unchanged 300-source /120,000-line constraints,
the remaining gap is **158 sources /105,370 lines**. No qualified replacement
map accounts for that gap. It cannot be closed by declaring this batch complete,
excluding tests, removing necessary mathematics or silently relaxing a ceiling.
The approved joint decision follows the remaining owner implementations and
actual receiving; this local measurement is input, not that decision.

No checkout, environment or category DB copy is created for this unit. The
bounded existing tests own disposable scratch; original scientific artifacts
remain in their existing locations. No other session's process or storage is
removed. Source remains in the working tree until an authorized coherent commit;
the reviewed working delta is not yet a recoverable published delivery.

Active-document reconciliation removes obsolete planning-only/stop-before-
implementation instructions from the contributing guide, agent router,
roadmap and execution plan. Other current guides use the same finite-cutover
boundary; they do not repeat batch status. This is a targeted consistency review
across the existing 121-path active-document selection, not blanket scientific
approval of those documents or a rewrite of historical reports.

The existing [owner packet](theory-p1r-owner-handoff-2026-09-30.md#local-reconstruction-batches-for-the-next-receiving-unit--2026-10-03)
is the receiving interface. Keep the implementation, shared guidance and
scientific records distinct; do not turn the whole unpublished branch history
into an undifferentiated consumer change. No new schema, physical prediction,
runtime grant, numerical implementation or M4 writer/DB activation is included.

### Combined-source checks and conclusion

Eight existing real-consumer controls pass in **369.584 s** (369.94 s process
wall time, maximum RSS 1,866,514,432 bytes, zero swaps). The exact selection is
four `DshWorkerTest` methods and four `CategoryHandoffTest` methods:

- `test_stacking_full_subcategory_structure_selection_and_refusal`;
- `test_complete_matrix_proofs_drive_subcategory_proposal_and_verification`;
- `test_complete_products_share_the_presented_proof_consumer`;
- `test_stacking_backend_failures_are_not_parameter_refutations`;
- `test_actual_program_output_becomes_a_complete_readable_lattice_task`;
- `test_prepared_task_reaches_lattice_worker_when_optional_diagnostic_is_unavailable`;
- `test_unavailable_interpretation_preserves_verified_category_status`; and
- `test_source_substitution_and_changed_positive_evidence_are_rejected`.

These cover changed construction/verification composition, complete scalar and
matrix NF/NFR, preserved proof-only parents, scoped comparison, typed backend
failure and actual task/Worker reads. They are a combined-consumer check, not a
new live-agent study, independent reviewer acceptance or high-rank mathematical
requalification. No speedup comparison is claimed.

Three fresh interpreter import probes establish that the direct closed-object,
parameter-construction and retained-result owners do not load the Worker or
method-program host. The direct proof and retained-result imports also do not
load the fresh constructor dispatcher. Existing source-lifecycle and language-
boundary tests pass; lifecycle remains 181 live, 276 claim-scoped and one
historical source, with 82 registered scientific dependencies. All ten changed
Python files parse. These are structural checks, not an independence proof for
the mathematical algorithms.

**Conclude this finite local reconciliation.** The next unit is qualification
and independent receiving of the coherent source delivery, followed by joint
closeout in the approved order. Reuse the preceding native quotient, independent
identity, original high-rank/agent/R4 and external evidence at its actual scope;
none is automatically restarted. The full ordinary release gate was not rerun,
no source was committed/pushed/merged and no other-owner receiving is invented.

Final guidance checks pass: 20 privacy self-tests, privacy scanning of all 44
changed paths, 124 selected documents with 2,073 local links and zero findings,
ledger validation (4,061 events, 378 tasks, 36 open), and `git diff --check`.
All 14 remaining duty groups, completed checkpoint history and the committed
ledger prefix remain intact. All checks launched by this unit have ended.

## Selected reconstruction delivery qualification — 2026-10-03

The coherent local source is **`9c454a0d`**. Three code commits preserve the
separate review boundaries: direct scalar verification (`deda4230`), common
NF/NFR subcategory callers (`ed4ed77f`) and isolated quotient source closure
(`ffa06082`). The fourth commits the agreed guidance and preceding evidence.
No remote push, PR, merge or independent receiving is performed by this unit.

The existing `scripts/prepush_suites.sh --theory-regressions` started at
13:28 UTC on a clean frozen worktree. This is the ordinary development gate
plus full Worker/method regressions required by the changed shared consumers,
not every campaign or a new test harness. Reuse preceding native quotient,
high-rank, original-proof and external qualification where unchanged.

At launch, local run material was `WORK/theory-reconstruction-qualification-l3dDfT`:
`source/`, `run-gate.sh`, `gate.log`, and `exit-code` when the command ends.
Tmux session `theory-reconstruction-qualification` ran with one compute window
and one passive progress window. It did not depend on the interactive Codex
terminal. There is no partial gate resume or duplicate run.

Existing Python, Julia depot and DSH dependencies are reused without installation
or a copied environment. The Julia project and repository root bind the frozen
source; data/work/temporary output belong to this task. This avoids the primary
local configuration's unrelated historical full-chain output paths. No auth or
DB is copied. Capacity was 48 GiB RAM /14 cores, 83% memory free and 102 GiB disk
free; the gate is serial with one native/BLAS thread. Its previous same-scope
run took 2,794.50 s with about 3.05 GB reported maximum RSS.

**The complete command passes, exit 0**, finishing at 14:11:50 UTC:

| Scope | Observed result |
| --- | --- |
| Ordinary G0/G1, including the native scientific kernel | Pass. |
| Complete Worker and method-development modules | 127 tests, no skips, 1,963.497 s; pass. |
| Common category, physical and numerical research joins | 31 tests, no skips, 12.293 s; pass. |

Whole-command time is **2,630.36 s** (43.8 minutes). `/usr/bin/time -l` reports
maximum RSS **3,009,265,664 bytes** and zero swaps; this is process usage, not
aggregate host memory or a performance bound. No controlled speedup comparison
is made. Native phase and equation output remained available through the heavy
checks. No new actionable code failure was found; this is not a live-model run
or fresh high-rank/campaign/R4 mathematical qualification.

The source remained at `9c454a0d` with a clean tracked/untracked status. After
terminal, child-process and open-file checks, the owned 99-MiB expanded worktree
and empty work/temporary directories were removed, and the sole owned tmux
compute/progress session was closed. About **3 MiB** remains: log, exit code,
actual launcher, run note and the used dependency configuration (moved from the
source's ignored `env.local` to `environment.local`). The exact source remains
reachable in local Git, and the reused dependencies remain available. No original
proof, category DB, environment or other-owner process was removed.

**Conclude this finite qualification unit.** Later records-only commits are not
the tested head. The updated owner packet supplies source/scope for independent
review and actual receiving; neither is invented by the sender's pass. Other-owner
implementation, joint structural/scale decisions, whole P1-A/P1-R and release
acceptance remain open. No remote publication is performed. Do not repeat this
qualification or reopen unchanged science merely because those duties remain.

The final records pass privacy and whitespace checks; 124 selected documents
have 2,076 checked internal links and no findings. Ledger validation covers
4,064 events /379 tasks /36 open. All fourteen remaining duty groups, earlier
completed checkpoint history and the committed ledger prefix are preserved.

## Candidate execution and evidence boundary — 2026-10-03

This is the first bounded implementation unit after the corrected minimum-mainline
scope, based on `f2bbe6c76` plus the local reconstruction changes. It is not
completion of batch 1, all four cutovers, P1-A/P1-R or the release.

Previously, `validate_candidate` invoked `evidence.finite_symmetry.run_real`;
the evidence owner constructed, verified, identified and published. The Worker
then recovered the stage/verdict from exception chains and reopened new output
files to recover proof and identity state. The replacement is:

```text
Worker candidate selection/accounting
  -> search.execution.CandidateExecution
       -> existing complete_parameter / execute_closed_presentation / optional identity
       -> existing closed-proof writer + category evidence writer
  <- actual stage + typed execution + successful retention result
```

`evidence.finite_symmetry` now owns candidate/provenance byte intake, proof
binding, atomic category retention and original-result readers, not mathematical
execution. Its old `run_real` implementation is removed, not kept as a wrapper.
The executor CLI and `realization.reference_study` use the same replacement.
Direct complete-data verification and proof-only category input still bypass
candidate/construction packaging entirely. No new schema, checker, store,
process supervisor, plugin interface or code/version lock is introduced.

Nonpositive verification is an ordinary typed execution result. Category
retention still requires PROVED. The Worker accepts the proof writer's already
checked return once; independent consumers still reopen the original evidence.
A late identity failure/interruption preserves a successfully retained proof;
a failed writer or pre-existing path is not adopted merely because files exist.
Typed constructor failures keep their distinction from operational failures,
but only the completion stage may classify an exception as an input/domain
refusal. A misplaced constructor exception during verification is not a verdict.

Qualification includes the complete evidence-boundary module; complete presented
profiles and constructor faults; the actual Worker retry/interruption/retention
boundary; original category input and prepared lattice consumers; and the real
native multiplicity-two method control. The latter covers complete NF and NFR,
invertible wrong F and wrong R blocks reaching the pentagon/hexagon checks,
failure feedback and actual receiving. Synthetic accounting controls separately
cover all six nonpositive verifier outcomes; they do not claim mathematical
counterexamples. Old test patches were migrated to the actual new owner rather
than retaining obsolete execution aliases.

Final combined focused regression: **73 tests pass, no skips, 155.848 s**.
The selection is the full `search.presented_test` and
`realization.category_input_test` modules; method development's
`MethodDevelopmentLoopTest.test_complete_matrix_worker_proofs_and_negative_feedback`;
and the seven Worker controls for invalid candidate IDs, operation-failure
classification, identity-budget preflight, nested nonresults, writer-return
consumption, failed retries and all typed nonpositive verifier outcomes.
The separate `evidence.finite_symmetry_test` module also passes. These are actual
Python/native controls, not a full gate or live-model run. The earlier failed
consumer run exposed stale test patch targets after the owner move; those tests
were migrated and are included in the passing final run.

The next unit is complete-data intake: generated/supplied complete Worker data
still use the existing presented parameter and passthrough construction record.
Remove unneeded construction work while preserving actual method provenance,
independent complete verification and original DB readers. Then close the
generated/reused-method and remaining consumer cutovers. This change is not a
new high-rank result, fresh campaign validation or controlled performance claim.
Whole-release qualification, live-model study and independent receiver acceptance
are not established by these focused controls. No remote action is performed.

## Supplied complete-data cutover — 2026-10-03

This unit follows `f7599c9ac` and implements the remaining supplied-data branch
of reconstruction batch 1. `CandidateExecution` selects mathematical intake:
already complete scalar/matrix NF/NFR is checked as supplied input and reaches
the common complete verifier; structured parameters still invoke their actual
mathematical constructor. Both branches share proof, optional identity and
retention. No solver, field/coherence kernel or mathematical predicate changes.

The presented passthrough constructors and their unused stratum/construction
API are removed from `search.presented` and the completion table. The existing
method/input document remains actual provenance, not a fabricated construction.
The same result format permits absent construction reference/route together;
the evidence reader requires such a result to bind the supplied complete data
and its declared profile. Real construction/group/basis evidence is retained.
No new format version, alternate store, compatibility dispatcher, harness or
hash/version lock is added. Original construction-bearing results remain
readable by the same evidence owner without the producer or fresh algebra.

The actual-consumer test exposed an assumption in `prepare_lattice_task`:
construction presence selected result attachments, while unknown identity
selected a bare receipt. A supplied-data result therefore became mislabeled
as a receipt. The corrected path uses the already checked archive's actual
type and declared artifact roles, independent of construction or identity.
This is a narrow shared-consumer change requiring full-chain review, not a
lattice/numerical research implementation. Source/method provenance, complete
proof, unknown matrix identity and physical qualification stay separate.

Qualification covers **83 distinct focused tests across grouped runs**, plus
the separate `evidence.finite_symmetry_test` module. The 76-test core selection
extends the preceding 73-test selection with original construction-bearing
reads, fresh incomplete-input refusal and direct/result/proof-only task
attachment controls. Its first run exposed the attachment error above. After
that repair, all 75 other tests passed in the 154.854 s run; the new test alone
used bytes where the exact JSON helper requires text. The corrected complete
18-test presented module passed, without a production-code workaround.

Seven further controls exercise coefficient coordinates/splitting and fresh
method reuse; complete scalar/matrix product consumers; source-nonresult
feedback/revision; scalar counterexample/revision; a report with no category
carrier; prior report selection; and authorized untrusted method reuse. Six
passed in the 531.396 s run (1,808,154,624-byte maximum RSS, zero swaps).
The scalar revision test's writer-failure mock incorrectly returned MagicMock
instead of its intended None. Correcting that test double, not the production
boundary, makes it pass. The final 19-test presented/scalar-revision selection
passes in **1.239 s**. Final ordinary matrix NF/NFR, invertible wrong F/R and
actual task/Worker consumption passes in **90.781 s**; the separate evidence
module passes again. The last metadata wording is `not_recorded`, not a claim
that the input's external producer never performed construction. The heavier
six-case auxiliary/reuse test was not rerun for that annotation-only change.
Retired mock targets use actual owners rather than restored production aliases.

Three fresh interpreter probes confirm that complete verification, parameter
construction and original result readers do not import the Worker/program
host. Lifecycle remains 182 live-core, 276 claim-scoped and one historical
source. Privacy self-tests and scoped scan, affected-document links, ledger
validation and diff checks pass. No controlled speedup, new mathematical
capability, full publication gate or live-model run is claimed.

**Close batch 1's local implementation/qualification.** Complete-data input,
shared execution, independent product and actual consumer cutover are now
implemented together. Next conclude batch 2's open-method and separate-product
responsibilities using these changed-consumer checks and inherited studies;
then reconcile remaining advertised capability callers and justified
predecessors. Do not add a replacement when the existing owner is adequate.
Independent review/receiving and combined P1-A/P1-R release closeout remain open.
The existing owner packet records the changed result/task boundary. Temporary
test proofs are disposable; no original DB, new persistent checkout or
other-owner worktree is modified. No remote action is performed.

## Open-method caller closeout — 2026-10-03

Base `e265121ea`; close reconstruction batch 2 after the actual execution/writer
and supplied-data cutovers, rather than count the earlier unchanged-owner
qualification as an architectural replacement. This unit was chosen over
another known-category or optimization campaign because the changed research
caller and product boundaries needed a finite conclusion.

The source trace reconciles the whole method path:

| Responsibility | Maintained implementation and disposition |
| --- | --- |
| Source, helpers, assumptions and revision | `propose_method` / `revise_method` retain the actual version inputs. `apply_method` reuses authorized recorded source under the new run's grant; no inherited verdict or current-helper lock. Keep this owner. |
| Experimental execution and accounting | `run_method` / `apply_method` share `_execute`, Python/Julia confinement, input selection and per-attempt ledger/checkpoint. Partial batches preserve completed attempts, not live solver state. Keep this owner. |
| Complete output | `_ingest` keeps actual method/version/input provenance through `search.presented`; shared validation uses `CandidateExecution` and the complete checker without a passthrough constructor or synthetic artifact. The preceding cutover already moved this caller. |
| Feedback and repair | The shared typed validation supplies status; `_diagnose` reads the original nonpositive receipt/kernel, and explicit revision produces a fresh candidate. Correct stale feedback that claimed a construction was retained. No mathematical verdict is derived from prose. |
| Non-category findings and historical reads | Reports, recorded source and history remain independently readable and untrusted; no fake category, verifier execution, method certification or new research store. Keep existing readers. |
| Complete category consumption | The common evidence/category/task owners preserve the supplied exact data, proof and actual provenance independently of method execution and identity availability. The preceding narrow full-chain receiving obligation remains open. |

No further method host, profile, registry, kernel or schema is needed for these
responsibilities. The production delta corrects the feedback and selected-pair
error wording; it does not change a mathematical predicate. Existing regression
controls now explicitly forbid constructor calls during generated, revised and
reused complete-data validation, and check actual provenance and construction-free
original reads. This is boundary qualification, not a new mathematical capability.

Validation: **17 controls pass in 2.184 s** (128,040,960-byte maximum RSS, zero
swaps). They cover scalar generation, failure/revision, authorized reuse,
source-independent report/history reads, recorded native helpers and malformed
helper refusal, typed outcomes, independent reports/prior-report inputs,
execution grants, partial/interrupted batch accounting, reuse checkpoints and
real confinement against trusted writes, checkout/ledger reads, network and
child processes. **Two matrix controls pass in 122.659 s** (1,774,272,512-byte
maximum RSS, zero swaps): `test_complete_matrix_worker_proofs_and_negative_feedback`
checks complete rank-4/multiplicity-2 NF/NFR, invertible wrong F/R and actual
category/task/Worker reads; `test_matrix_source_nonresult_feedback_and_revision`
checks that an inapplicable source theorem is unresolved, then freshly verifies
the explicitly revised ordinary input. No skips or failures occur in these runs.

Reuse the unchanged auxiliary/reuse controls from the preceding 83-test unit,
the native execution qualification and the original NF-to-R agent studies at
their recorded scopes. No new live-model run, high-rank campaign, native-helper
implementation change, full gate rerun or speedup claim is made. The untrusted
rank-11/multiplicity-9 workload report exercises the separate report product;
it is not a completed category. No scientific evidence or completed DB is
rewritten, and temporary test outputs are cleaned by their existing fixtures.
Lifecycle remains 182 live-core, 276 claim-scoped and one historical source;
the scoped privacy scan/self-test and six-document link check pass. No new
persistent process, checkout or database remains from these controls.

**Conclude batch 2 locally.** Next reconcile remaining advertised capabilities
and real callers on the shared path (batch 3), not repeat this method loop or
add a replacement for its adequate owners. Distinct high-rank mathematics,
independent assurance, receiving and joint structural/scale release conditions
remain required at their agreed scopes. This does not close whole P1-A/P1-R,
claim receiver acceptance or authorize remote publication.

## Reconstruction boundary reset — 2026-10-03

Audited source: `e276af059`. The earlier execution/writer split, removal of the
supplied-data passthrough constructor and method regression results remain
valid. **Reopen their architectural completion claims.** They improved a
transition path, but did not establish the independent framework boundaries
required by P1-R. This corrects the preceding batch conclusions; it does not
rewrite their test results or invalidate complete mathematical evidence.

### Source-backed diagnosis and decision

| Remaining coupling | Actual owner and effect |
| --- | --- |
| Complete data still require research packaging in the ordinary path | `method_development.verbs._ingest` creates a presented parameter and candidate; `search.execution.complete/verify` decodes that shape and uses evidence preparation/binding. Removing the fake constructor did not remove this dependency. |
| Construction points back into research | `completion.finite_symmetry` imports search parameter/constructor wrappers. Lower `completion.representations` and `tensor_basis` are separately usable; inheriting the entire dispatcher would retain the wrong boundary. |
| Category product contains campaign accounting | `evidence.finite_symmetry._document` emits parameter schema, proposal inventory, slot/materialization/category counts and accounting flags. Necessary provenance is not a reason to make this whole protocol part of category data/proof. |
| Validity and identity need a status round trip | `search.programs.validate` marks a retained positive without identity as outer `unresolved`; `method_development.candidate_outcome` later reconstructs `complete_verified_identity_unresolved` from the exact proof fields. Those fields preserve science, but the protocol needlessly couples different claims. |
| The checks did not test these dependencies | The lifecycle inventory checks classification, private cross-stage calls and dynamic-source ownership, not all public dependency directions. Existing consumer regressions also assert aspects of the old protocol. Passing them was insufficient evidence of a rebuilt framework. |

The planning error was to treat scientific inheritance as a preference for
existing API/envelope ownership, then treat changed callers plus passing
regressions as architectural acceptance. The active plan concretely prescribed
the candidate executor, existing formats and result readers; the harness guide
also said executable interfaces would not change. Those instructions conflicted
with the more general principle of inheriting mathematics rather than old
coupling. No hidden missing mathematical kernel or false proof is established
by this architectural audit.

Choose **bounded replacement of the coupled framework connections with selective
mathematical inheritance**, not a wholesale mathematical rewrite and not another
adapter around the same protocol. Define mathematical inputs/results and allowed
dependencies before choosing inherited functions and their dependency closure.
Preserve exact conventions, complete predicates, useful method freedom, grants,
independent assurance and original category/proof evidence. Current APIs, method
verbs, constructor dispatch and campaign-shaped results have no automatic
preservation requirement. Retaining findings/source does not install them into
trusted mathematics. Neither source-count reduction nor a new package layout
is the acceptance criterion.

### Executable boundary evidence

The existing `solver_verifier_object_executor_test.py` now contains focused
fresh-interpreter controls. The test producer blocks imports of `autotqft.search`,
`autotqft.dshworker`, `autotqft.realization` and
`autotqft.evidence.finite_symmetry`, then constructs, completely verifies and
retains scalar rank-3/max-1 and matrix rank-4/max-2 braided inputs. A separate
reader process additionally blocks constructors and forbids backend launches
and fresh verification. The exact subject and complete proof are retained;
all archive files remain byte-for-byte unchanged on read. Temporary proof
directories are cleaned by the existing temporary-directory mechanism.

Both controls pass: **25.65 s combined** on the final test source, maximum RSS
**1,762,279,424 bytes**, zero swaps; the initial run took 27.82 s. The matrix case
executes the actual native complete checker, not a mock proof. These are
inheritance/boundary controls, not a speed comparison,
new category, high-rank qualification or live-agent study. They do not qualify
the current dispatcher, candidate executor, method-output protocol or public
category consumer as the replacement architecture. No test requires a known
bad dependency to remain; uncovered boundaries stay explicit in the plan.

The lifecycle check and its adversarial controls pass: 182 live-core, 276
claim-scoped and one historical source, with no new executable file. Privacy
self-tests (20 cases), the scoped scan, 15-document/882-link check, ledger
validation and diff checks pass. The full gate, old method suite and live-model
qualification are not rerun for this planning/test-only change.

### Scope and next decision

This unit changes active planning/instructions, task state and the existing
test module only. No runtime framework, verifier kernel, data schema, completed
DB, permission or numerical/lattice implementation changes. Current operator
commands remain supported; no new CLI, registry, test runner or approval layer
is introduced. The corrected sequence is boundary checks, independent
mathematical/product connections, open-method and actual caller cutover,
capability/receiving reconciliation, then joint release closeout.

The active-document consistency pass covers the current fact/priority/module
owners, development/harness guidance, operator and handover entry points and
the theory paragraph of the joint plan. Historical reports retain their earlier
facts with this explicit correction; runtime method instructions still describe
the implemented API. This is not blanket scientific approval of all repository
documents. Other owners' implementations and previously closed duties are not
reopened. The useful supplied-data/task attachment repair remains a bounded
pending receiving unit, not acceptance of this future architecture.

Stop this unit at the corrected boundary plan and executable checks. The next
implementation must demonstrate removal of actual research/product coupling
and a real caller switch; another pass of the independent lower verifier does
not suffice. Combined P1-A/P1-R, consumer acceptance, joint scale decision and
separately authorized publication remain open.

## Complete method input and independent product cutover — 2026-10-03

Starting from `b22190116`, select the complete-method boundary over another
construction-family reorganization: it removes research packaging from a real
agent-produced input all the way through verification, retention, feedback and
receiving. The lower mathematical checker and original-proof store already
satisfy this responsibility; do not create another verifier, category format,
registry or mandatory research workflow.

| Boundary | Implemented owner and replacement |
| --- | --- |
| Generated or reused complete output | `method_development.verbs` writes the exact spec, or spec plus selected mathematical auxiliary inputs, directly. It no longer creates a presented parameter or candidate envelope. `category_contract.complete_input` owns completeness/auxiliary accounting without proving coherence. |
| Complete verification and product | `programs.validate` passes those mathematical inputs to the existing closed verifier and proof writer. The retained root is the existing independent `verification/<ordinal>` product, without a method-shaped RESULT or artificial construction. |
| Research provenance and optional identity | Method source/version, experiment, input and origin remain in research records. A scalar identity kernel lives outside the complete proof and binds to that original proof. Matrix identity remains explicitly uncomputed unless a separate qualified comparison establishes its scoped claim. |
| Real callers | Method feedback, matrix parent comparison, retained-input reads, the category handoff, DSH accounting/yield and the browser operator reader consume the changed boundary. Structured constructions still use their current executor/result; this is not a compatibility wrapper around that path. |

The runtime method no longer imports the presented parameter constructors.
The scalar caller control makes the old parameter/candidate builders, candidate
executor, passthrough completion and result writer fail if invoked. Its complete
input still verifies, retains and reaches the actual read-only consumer. Host
modules still import the old owners for structured inputs; full dispatcher and
public dependency independence is **not** claimed by this bounded cutover.

### Scientific invariants and defects caught during qualification

Complete NF/NFR, exact coefficients, declared bases, explicit zero rows and all
selected auxiliary premises are unchanged. A returned proof must bind the full
requested mathematical input and profile before it is retained. An injected
proof for another subject is refused, even when its verdict would otherwise be
a useful negative. Wrong input/profile/auxiliary joins also fail at original-read
and comparison boundaries; a run ledger is not proof authority.

Two initial design errors were exposed and corrected before closeout:

- A run-local input occurrence was initially used as the mathematical subject.
  The matrix-partition control detected that identical presentations acquired
  different subjects. The implementation now uses the existing immutable
  mathematical artifact reference. Distinct experiments still have distinct
  run-local IDs, but identical mathematical bytes/profile share a subject. This
  introduces no source/version lock or new hashing mechanism.
- An identity failure initially risked obscuring a successfully retained
  category. Complete positive proofs now remain `verifier_positive` through
  identity execution, configuration or storage failures, with identity explicitly
  absent and the operational reason preserved. Verifier or proof-writer failure
  still cannot create a usable category. Retry writes a fresh proof root and
  leaves the earlier evidence unchanged. One final accounting path records the
  already retained products on success and interruption; it does not synthesize
  a second result or lose a completed identity join between return and accounting.

Bare category reads do not acquire identity from a side file. The run consumer
joins an explicitly recorded scalar kernel to the original proof and validates
that scientific link without new algebra. A changed identity side file refuses
that join without preventing an independent read of the complete category.
Positive validity is counted separately from computed/distinct identity yield;
unknown identity no longer requires an outer `unresolved` status round trip.

Qualification also found stale fixtures using retired `run_real`/`_resolve`
entry points and a scripted model extracting only hash-shaped candidate IDs.
They now use the current executor where structured construction is actually
under test, and consume the opaque returned ID field. No retired API or ID
format requirement is restored to make tests pass.

### Qualification and remaining boundary

The final focused Python run passes **111 tests in 9.076 s**: method intake,
failure/revision/reuse/interruption and exact-integer controls, presented-input
controls for the still-live structured path, actual category handoff, yield and
allocation reporting, and the standalone browser driver. The initial combined
invocation omitted the scripts directory from its test import path and failed
18 script-loader checks; the corrected invocation passes without a source fix.

Five selected native method tests pass across separate runs: complete matrix
NF/NFR and invertible wrong-F/wrong-R negatives; coefficient/splitting inputs
and reuse; coordinate failure feedback; source-theorem nonresult/revision; and
selected matrix comparison/partition, self-maps and cross-run/cross-program
original-parent joins. The final ordinary matrix positive/negative rerun takes
**87.165 s** (maximum RSS **1,912,684,544 bytes**); the comparison run takes
**590.155 s** (maximum RSS **1,785,118,720 bytes**). These are qualification
costs, not a performance improvement or new mathematical discovery. Auxiliary
read/feedback controls passed before the separately repaired comparison rerun.

The TypeScript build and five selected actual DSH composition tests pass
(**52.38 s**): structured exact method inputs/feedback/allocation, structured
complete-proof retention, matrix NF and NFR with uncomputed identity, and final
manifest/worker disposal. These use the real host and Python/native workers
with a disclosed scripted provider, not a live model. The remaining 64
composition tests are not selected; the full gate is not rerun for this unit.

The bounded native/host checks use one disposable frozen source and the existing
qualified environment; they do not launch a new high-rank search. Scientific
kernel predicates, old category/proof data, method execution grants and other
sessions' implementations are not changed. No new executable source, public
category format or permanent parallel framework is added.

Lifecycle and its adversarial checks pass with the unchanged 182 live-core,
276 claim-scoped and one historical source. The privacy self-test (20 cases),
scoped changed-file scan, ten-document/752-link check, ledger validation and
diff checks pass. Temporary source and test outputs are disposed at this local
closeout; source is recoverable in Git and unchanged original scientific
evidence stays in its existing location. No receiving dependency is created on
the temporary checkout.
The cleanup audit also found an idle native child from the earlier interrupted
test, identified by this task's source cwd and stderr log. It was stopped before
removing the roughly 98 MiB temporary source/log root; unrelated sessions and
original scientific data were untouched. This is scoped test cleanup, not a
claim that every backend interruption path has been newly qualified.

The next independent unit is the structured-construction dependency and product
boundary: separate mathematical construction from search parameters/accounting,
then switch its actual callers using the inherited qualified kernels. Another
method pilot or local algebra optimization has less value while that concrete
coupling remains. Stop this unit at the complete-method path and affected
consumers; full P1-A/P1-R, independent receiving, joint scale/structural decision
and final release qualification remain open. Publication is separate.

## Construction mathematics and research dispatch — 2026-10-03

Scope: `T-THEORY-CONSTRUCTION-MATH-BOUNDARY-20261003`, following
`dbc5071a1`. This addresses the remaining reverse dependency, not another
scientific family or local algebra optimization. The mathematical output is
complete exact data plus useful construction information; the search program
chooses and records proposals. Neither construction nor its structural checks
supplies a validity, identity, novelty or physical verdict.

| Responsibility | Owner after this cutover |
| --- | --- |
| Pointed quadratic/sign-bicharacter formulas | `completion.pointed`; plain exact parameters, group coordinates and complete N/F/R |
| TY fusion and elementary-two braiding | `completion.tambara_yamagami`; explicit bicharacter and sign choices, no proposal document or finite-domain enumeration needed to construct |
| Full subcategory restriction and supplied module/basis restriction | `completion.subcategory`; complete parent and closed simple selection; all multiplicity indices, zero entries and original basis conventions retained |
| Existing representation and quantum-group kernels | Their existing `completion` owners, unchanged |
| Finite proposal domains and schema dispatch | Existing search family adapters and `search.execution`; not a mathematical constructor registry |
| Original restriction evidence check | The lower mathematical check, without importing current proposal code or reconstructing/reverifying a category |

The old `completion.finite_symmetry` owner is removed, not kept as a forwarder.
Formulas are moved, not copied into a parallel stack. Search adapters still own
their finite stratum, schema and method accounting; these are not arguments to
the lower operations. Useful mathematical sources and coordinate descriptions
remain available. Existing structured-result packaging is deliberately not
claimed closed by moving its dispatcher.
Original structured-result readers still parse their recorded candidate
provenance. The cold-reader regression therefore forbids current dispatch and
proposal constructors; the stronger search-unavailable condition applies to
the independent proof product. Do not confuse these two boundaries or restore
the retired dispatcher to make an old test hook work.

Subcategory construction checks the whole parent and emitted child once each,
including when supplied representation metadata is present. Domain validation
raises its input-specific error; failures after valid selection remain ordinary
construction nonresults. This preserves the earlier input-versus-operational
boundary without importing `ParameterRejected` into the mathematics.
Regressions explicitly inject failures after admission and preserve the
actionable mathematical diagnostic for invalid selections.

Qualification (local closeout on 2026-10-04):

- Comparing both implementations directly at the previous Git source gives
  identical complete construction documents for all 1,091 points: quadratic
  V4/32, Z2×Z4/64, Z3×Z3/27, strict sign-bicharacter V4/8, braided TY V4/64
  and E3/896. Parameter domains and orbit partitions also agree. This comparison
  uses exact data equality, not new hash baselines or retained duplicate DBs.
- Twelve fresh-process construction → complete proof → retention/read controls
  pass with research/Worker/result/downstream imports forbidden. They include
  Rep(D3), Rep(A4) with multiplicity two, all four pointed domains, both TY
  geometries, scalar/matrix/NF subcategory selections and A1 level one.
  Fresh readers additionally lack construction imports and cannot invoke a
  backend or verifier. Retained proof bytes are unchanged.
- A wider 183-case collection exercised the actual structured Worker,
  generated/reused methods, matrix comparison and original-data consumers.
  It took 1,384.340 seconds and initially exposed nine named failing tests:
  stale dispatch hooks, lost selection diagnostics and one old fixed proof
  directory. Those controls pass after targeted repair. The final clean
  24-test fast collection passes in 2.019 seconds. Native named controls also
  pass for complete matrix NF/NFR and adverse feedback, coefficient/splitting
  inputs and reuse, failure/revision, and product-proof receiving.
- The disposable native rerun launcher accidentally supplied extra literal
  `+` test selectors. Its named controls executed, but the command also reported
  spurious module-import errors. The launcher was corrected and smoke-tested;
  this is not reported as a single clean whole-suite or release-gate run.
  The fixed proof-directory fixture also passes independently, using the
  returned proof location's containing directory rather than a hard-coded
  historical layout.
- Existing pointed formula/coherence and automorphism controls pass; TY V4
  complete NF/NFR positive/adverse controls and E3 exact values/full-domain
  action/materialization pass. The E3 test previously expected a stratum
  description call that the base already did not make; an explicit base
  reproduction confirms zero calls. The corrected test forbids that redundant
  dependency instead of reintroducing it into production.
- Original-result/production composition controls pass, including three
  production verticals, a single constructor call and zero reconstruction on
  read. Current-data diagnostic/source hooks remain distinct from original
  mathematical proof checks. The final 1,091-output comparison passes again
  in 48.355 seconds after removing an unused duplicate refinement calculation.

The final source inventory is 183 live-core, 276 claim-scoped and one historical
source; inventory/reference checkers and their tests pass. The nine affected
documents have 701 valid local links, and privacy, ledger and diff checks pass.
No full release gate or live model campaign was rerun. The broad collection
included a costly unchanged C7 comparison; reuse that qualification for an
unchanged kernel rather than making it an automatic test for each owner move.

Disposable source, successful test data and local launch scripts are removed
at closeout; source is recoverable through Git. No original category/DB,
campaign proof, environment, other worktree or receiving dependency is removed.

Self-review: this is substantive responsibility separation, not proof of a
new category, arbitrary-rank completion, or whole P1-R. The next finite unit
must address structured product ownership and remaining mathematical imports,
including the Deligne operation still under `search`, then reconcile declared
capabilities and actual receiving. No new general harness, universal envelope,
native kernel, permission or other-owner implementation is introduced.

## Structured Worker independent products — 2026-10-04

Base `5cefec5d1`; task `T-THEORY-STRUCTURED-WORKER-PRODUCT-20261004`.
This bounded unit switches the actual structured Worker, not every old CLI or
archive reader. It follows the independently retained complete-method path.
No new verifier, research harness, model campaign or numerical/lattice method
is introduced.

Previously the Worker saved a complete verification product and then a second
research-shaped RESULT archive, duplicating complete data/proof and coupling
category access to candidate accounting and optional identity. Structured and
complete-method inputs now converge before the one complete checker/writer.
Constructor dispatch remains a research responsibility. New positive outputs
use `verification/<ordinal>`; nonpositive receipts keep their typed outcomes.
Unknown or failed identity cannot negate a successfully retained category.
Failed proof publication cannot borrow an earlier proof or adopt a directory.

Useful construction coordinates are not discarded. `evidence.construction`
retains optional subject-bound information without another spec or verifier
result. Its group/module/basis information is untrusted input, not independently
proved representation laws, identity or physical symmetry. Exact splitting,
coefficient and source-theorem premises used by verification remain in the
proof itself. Optional construction publication is atomic and non-overwriting;
its failure leaves the separately published proof usable. Proof reads select
the receipt's artifact closure, not every file in the directory.

The public category reader reads this product without search, Worker, old
RESULT or constructor imports, and without launching a backend. Category-run
receiving separately checks original parameter occurrences, supplied complete
values/auxiliary inputs, NF/NFR scope and recorded subcategory restriction.
Run matrix comparisons share that original-input check; retained-input reuse
preserves the original proof inputs and optional construction coordinates.
Task preparation includes the advertised construction artifact; actual
lattice/physical algorithms are unchanged. Original structured archives still
use their own reader; their direct CLI and known-reference callers have an
explicit remaining disposition obligation, not an implied permanent shim.

Local qualification:

- Twenty category handoff/independence/optional-record controls plus five
  retry, budget, interruption, typed-outcome and cause-chain tests pass:
  **25 tests in 9.426 s**. A fresh interpreter rejects research/constructor
  imports and backend launches while reading the actual Worker product.
- Original structured-archive controls pass, including actual production
  verticals, one constructor call and no constructor replay on reopen.
  Independent Python complete-proof, retention, negative, recorded-source and
  progress controls pass; unrelated files are not proof members.
- Wider native/consumer collections exposed stale test assumptions: old
  archive filenames, removed import aliases and old attempt hooks. Those
  controls are migrated to their actual owners, not suppressed or restored as
  compatibility interfaces. A new representation control also needed the same
  post-dispatch checkpoint as the actual serving loop; no production write or
  acceptance behavior was changed to accommodate it.
- The full **54-test Worker** run took **450.272 s**: its 53 other controls,
  including real multiplicity-two NF/NFR subcategory and Deligne products,
  passed. The corrected checkpoint control then passed in the final **95-test
  receiving/method collection, 60.458 s**, alongside complete category exports,
  original structured archives, group/module/fusion-basis task/Worker reads,
  browser and yield consumers, generated/reused methods, failure/revision,
  interruption, report-only research and incomplete scalar/matrix inputs.
  This is qualification across runs, not a clean first full invocation.
- **19 presented-input controls, 0.784 s**, pass. Together these are **167
  distinct unittest controls**; the earlier 25 are overlapping checks, not an
  additional total. Independent proof-closure controls also pass truncation,
  overwrite, symlink, root-publication interruption, forged evidence and
  unrelated-file cases. Lifecycle (184 live-core, 276 claim-scoped, one
  historical), 82 scientific references, privacy self-test/scan, local links
  and diff checks pass. No full release gate or new live-model study ran.

One complete pointed V4 output comparison uses the same mathematical input
and one verification on each path. Counting category/proof/identity products,
not source/ledger files, the original path writes **13 files / 313,068 bytes**;
the new path writes **7 files / 294,533 bytes**. Complete presentations agree.
Single-run elapsed values are not a speed benchmark: the Worker also accounts
for its run, and warm/cold order is uncontrolled. The qualified improvement is
removing a second product path and duplicate data, not accelerating algebra.

Retention: one shared read-only test source served the bounded native runs and
was refreshed only after its consumers exited. The task-owned expanded source,
disposable controls and tmux session are retired after local commit; qualified
tests and this report are recoverable in Git. There is no new persistent test
DB, environment copy, original-proof deletion or receiver dependency. This unit
adds one narrow optional-information owner, not a claim that repository source
size or the remaining structural conditions have reached their final target.

Self-review: preserve the qualified mathematics and useful information while
removing a real caller's redundant product dependency. Do not extend this
unit into physical interpretation, another optimization campaign or wholesale
old-interface inheritance. Next resolve remaining direct CLI/archive callers
and mathematical imports, including Deligne, then reconcile capabilities and
actual receiving. Whole P1-A/P1-R, independent receiving and publication are
not concluded by this unit.

## Deligne mathematics and complete stacking inputs — 2026-10-04

Work unit: `T-THEORY-DELIGNE-COMPLETE-INPUT-20261004`, over `027813aad`.
This is a bounded mathematical-owner and actual-caller cutover, not another
construction family, scientific discovery or full reconstruction closeout.

The old stacking caller materialized complete N/F(/R), then wrapped it in a
presented-parameter document and a second candidate envelope before recovering
the same data for verification. The new path is:

```text
complete factors + explicit selection/profile
  -> completion.deligne.product_spec
  -> plain complete input
  -> shared complete verifier
  -> independent complete proof and ordinary readers
```

The mathematical implementation below the module documentation is unchanged.
It keeps the exact coefficient arithmetic, lexicographic tensor basis, explicit
zeros/unit blocks, full matrix coordinate denominator and closure checks.
Selecting a full tensor subcategory does not materialize or claim validity of
the larger ambient product. Construction alone still proves no category.

The live owner moves from `search.deligne` to `completion.deligne` without a
forwarding alias. Current callers use the mathematical owner. Stacking and
experimental methods share `search.candidate.write_complete_input`, a narrow
data writer returning a run-local locator, not a new proposal schema, proof or
registry. Whole and selected products write one input file,
not parameter plus envelope. Their parent selection, deterministic construction
origin, distinct repeated occurrences, failed slots and proposal costs remain
in research records. Single-parent subcategory proposals still select their
explicit mathematical restriction; this change does not flatten all operations
into complete-data proposals.

Frozen-source qualification:

- **26 mathematical controls pass, 56.111 s**: exact algebraic coefficients,
  explicit units/zeros, full tensor-subcategory closure and complete matrix
  products. The multiplicity-four Kronecker oracle checks arithmetic on a
  declared nonrigid input, not category validity.
- **55 Worker controls pass, 482.940 s**. Actual complete products include
  rank-eight/multiplicity-two NF and NFR, selected rank-four/multiplicity-two
  children and algebraic scalar factors. Seven complete product attempts write
  seven input files, not fourteen parameter/envelope files. Their validation
  explicitly forbids parameter dispatch and product reconstruction; actual
  proof reads and matrix partition preserve complete subjects and original
  parent bytes. Invalid selections, incomplete factors, backend failures,
  duplicates and interrupted batches retain their separate outcomes.
- **28 method/handoff controls pass, 3.152 s**, covering generated/reused
  complete output, authorized method revision, incomplete scalar/matrix
  feedback, retained validity despite optional identity failure, failed proof
  publication and interruption. **Two additional actual-consumer controls pass,
  56.744 s**: original explicit-unit proofs reach category/task/inventory
  readers, and method intake retains its bounds and single successful copy.
- These initial runs cover **111 distinct unittest controls**. Four additional fresh-process
  construction/proof/read paths pass in **89.48 s whole-command time**:
  algebraic scalar, genuine-multiplicity matrix NFR, matrix NF and a proper
  selected product. Construction/verification reject research/Worker/old-result
  imports; subsequent reads also reject constructors and backend or fresh
  verifier execution. Retained proof bytes remain unchanged.
- Pre-commit self-review found an unnecessary exclusive-write policy in the
  new shared writer: failed ingestion could leave a partial scratch input and
  block later attempts at that still-uncommitted candidate ordinal. Restore
  the original method writer's scratch-file semantics, without changing
  completed proof or DB protection. **34 affected controls pass, 3.126 s**,
  after refreshing the same source only when earlier consumers had exited.
  They include a new injected partial-write failure followed by successful
  method ingestion and exact verification, interrupted stacking, distinct
  selected-product attempts, typed operational failures and method/handoff
  regressions. This brings the total to **112 distinct unittest controls
  across runs**, not 145; the other 33 controls repeat prior coverage.
- Lifecycle remains 184 live-core / 276 claim-scoped / one historical source.
  Scientific-reference, privacy, active-link and diff checks pass. The final
  source matches the refreshed test source. The unchanged mathematical and
  native proof paths use their earlier qualification; affected input-I/O and
  caller controls were rerun after the correction. No full release gate,
  live-model campaign or independent receiving ran.

Reported maximum RSS across these commands is 2,228,781,056 bytes; this is a
qualification observation, not a resource limit. No algebra speedup is claimed:
the mathematical implementation is unchanged. The structural benefit is one
shared complete-input responsibility and no artificial parameter dispatch or
duplicate proposal envelope for materialized products.

Self-review: conclude this bounded caller switch, rather than continuing into
larger products or another optimization case. No original DB, selected exact
kernel, role permission or mathematical predicate changed. The one frozen
source and disposable test outputs have no receiving dependency; retire them
after the local commit, retaining the tests and qualification record in Git.

The next unresolved responsibility is the original direct CLI/archive path,
including the known-reference caller and needed original-data reads. Its
disposition must preserve complete values, original proof subjects and useful
identity/construction information; it is neither a blanket deletion nor a
promise of permanent current-main compatibility. No numerical/lattice algorithm,
new source lock, generic harness or additional verifier belongs to this unit.
