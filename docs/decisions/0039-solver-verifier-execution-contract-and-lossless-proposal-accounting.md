# 0039 — Solver/verifier execution contract and lossless proposal accounting

**Status:** accepted human scientific-execution decision, 2026-08-01; D5
interruption semantics amended by human decision, 2026-08-08, to require a
common normal-return archive-atomic floor, a conditionally mandatory
durable-acknowledged prefix for non-replayable routes, and separate C8
coverage checkpoints;
proposal-only request/bundle/receipt contracts, adversarial validator, and the
candidate first-positive, NOCAT, typed one-object, frozen-parent, and exact
pair-C7 adapters implemented; the candidate scalar-F C8 solution-family
coverage/global-quotient and scalar-R positive-family, empty-locus, joint
quotient, and terminal-accounting executors are implemented; common scalar
category-coordinate and A1 symmetry-coordinate proposal adapters are
candidate-tested; a candidate causal prelaunch-intent, normal-return archive,
post-archive C8-candidate, and archive-before-verification scalar F/R vertical
is implemented and reproduces the frozen `R2_001` coordinate sets only after
source-blind closure; immutable rule release, complete source/runtime closure,
general legacy-route rewiring, matrix-family census, admission, writer
activation, product activation, and genesis use deferred

> **Implementation checkpoint (2026-08-17):** a process-local batch adapter
> now runs one immutable homogeneous proposal batch in one snapshotted Julia
> process and reuses only exact C1 under the complete N-domain key. Every
> surviving presentation still receives its own complete C4 or parent-bound C5
> evaluation, and unexpected backend failure poisons the batch. The A1
> symmetry pilot separately has primary subject-bound local validity/SP2 and
> an independently implemented per-member local-validity replay. A successor
> candidate now joins both exact paths into C6 assurance without recomputing
> category algebra. This does not establish transitive release closure, C7,
> set completeness, identity, admission, release, writer, product, or genesis
> authority.

> **P1-R81 implementation retirement (2026-09-02):** the process-local
> symmetry-primary F-parent/R-child splitter described in the checkpoint above
> was a real, passing experiment but acquired no consumer beyond its own test.
> Its private Python/Julia/schema cluster is therefore absent from the current
> checkout. The selected A1 path retains complete `N/F/R`, pentagon, both
> hexagons, independent member replay, identity, and persistence; only the
> unselected optimization that reused a live F receipt to avoid replaying
> pentagon in the R child is deferred. This annotation changes no decision
> rule or completed evidence.

> **Successor qualification correction (2026-08-20):**
> [ADR 0046](0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md)
> distinguishes the permanent untrusted-solver/exact-verifier boundary from a
> second verifier implementation used to qualify that exact verifier. C6 below
> remains “the independent implementation required by the actual assurance
> gate”; it is not a universal second execution for every ordinary production
> candidate. Fresh same-implementation replay remains lifecycle evidence, not
> algorithmic independence. All claim-specific stricter requirements remain
> unchanged.

**Decision handle:** `SV-EXEC-1`

**Builds on:**
[ADR 0002](0002-candidate-search.md),
[ADR 0009](0009-verifier-scope-and-phased-roadmap.md),
[ADR 0016](0016-catalogue-equivalence-convention.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md),
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md),
[ADR 0034](0034-exact-primary-artifact-envelopes-and-validator-boundaries.md),
and
[ADR 0038](0038-versioned-successor-claim-runtime-and-admitted-support-records.md)

**Pre-decision audit:**
[solver/verifier responsibility and throughput audit](../reports/solver-verifier-responsibility-throughput-audit-2026-08-01.md)

**Post-decision route inventory:**
[solver-route quantifier and materialization audit](../reports/solver-route-quantifier-and-materialization-audit-2026-08-01.md)

## Context

The theory stack has exact machinery for local validity, completion,
independent replay, exact identity, solution-family coverage, and quotient
claims.  These are scientifically different propositions.  The historical
phrase “one complete-and-verify engine” correctly required one mathematical
semantics, but it also encouraged one overloaded execution surface.  Public
wrappers can consequently replay an identical closed proposition many times,
while some first-positive routes discard additional complete presentations
that the underlying solver already materialized.

Neither behavior is required for rigor.  Re-evaluating one immutable
proposition with the same implementation is not an independent scientific
check.  Discarding a complete sibling is not required to establish the first
positive witness.  Conversely, retaining raw presentations does not prove
that they are distinct categories and does not authorize a product row.

Stage I needs a high-throughput discovery and validation system capable of
proposing and verifying previously unknown categories, reproducing the
complete three-source external-record union as a validation campaign, and
building a source-blind product from empty state.  It does not make an
unbounded classification theorem over every possible rank, multiplicity, or
profile a release prerequisite.  Explicit finite census and completeness
claims remain first-class stronger lanes whenever they are requested.

## Decision

### D1 — One scientific authority does not mean one executable role

The project keeps one exact mathematical semantics, one claim vocabulary, one
dependency graph, and one guarded product path.  It separates execution into:

1. solver or constructor;
2. single-object verifier;
3. set/equivalence certifier;
4. receipt state and assembly; and
5. the single guarded writer.

This supersedes only ADR 0009 D1's process-topology wording that solver and
verifier are “ONE engine.”  It preserves the exact R2–R5 propositions and the
typed-open profile design.  Shared algebra libraries are permitted; authority
and execution contracts remain distinct.

The mechanical boundary is selection of unknown coordinates.  An operation
that chooses, branches over, solves for, or completes an unknown coordinate is
a solver operation.  An operation that checks a closed proposition or computes
a uniquely determined consequence of supplied exact coordinates is a verifier
operation.

### D2 — The solver emits proposals and proof candidates, never verdicts

A solver request has exactly one explicit query kind:

- `find_one_presentation` — seek one witness; no family-exhaustion claim;
- `complete_partial_presentation` — complete stated unknown coordinates; no
  family-exhaustion claim unless a separate certificate request is present;
- `enumerate_declared_finite_solution_domain` — enumerate one fully declared
  finite solution domain and emit a coverage-certificate candidate; or
- `propose_empty_domain_certificate` — seek a certificate that one fully
  declared finite solution domain is empty.

The solver may emit zero or more complete presentation proposals, resumable
frontier artifacts, operational outcomes, and untrusted proof candidates.  It
has no validity-verdict, refutation, category-identity merge, admission,
database, or writer authority.  Failure to find a proposal is never
refutation.  A proposed coverage, emptiness, pruning, or equivalence proof has
no scientific authority before the applicable exact checker accepts it.

Finite bounds in a request retain their declared semantic type.  A proposition
domain is scientific; an exact lossless transformation preserves that domain;
a proposer control orders search only; an operational stop reports unfinished
work only.  Rank, multiplicity, memory, runtime, worker count, and machine
capacity cannot silently change the proposition.

### D3 — A single-object verifier receives a frozen closed proposition

The single-object verifier receives one complete immutable presentation plus
one explicit proposition/profile.  It may:

- validate bytes, schema, indexing, exact coefficient domains, and parent
  identity;
- check all axioms and hypotheses required by that proposition;
- compute deterministic derived coordinates or invariants; and
- emit an exact scoped receipt with evidence and typed outcome.

It may not select missing coordinates, call a solver, enumerate unrelated
solutions, search for alternative categories, or infer set completeness from
one object.  If a deterministic check exposes data that would be useful as a
new candidate but is not uniquely implied by the closed input, that data exits
as a new untrusted solver proposal, not as part of the verifier verdict.

`DISPROVED` remains a theorem-level scoped inconsistency with replayable proof
or counterexample.  `UNRESOLVED`, `UNSUPPORTED`, resource failure,
interruption, and implementation failure remain non-verdicts.

### D4 — Set completeness and equivalence are separate heavy propositions

A set/equivalence certifier receives an explicit frozen family or certificate
candidate and checks exactly one declared set-level proposition, including:

- a finite solution-family coverage claim;
- an empty-locus claim;
- exact presentation equivalence;
- a global presentation quotient; or
- complete family/item accounting.

The certifier may be computationally heavy.  It is invoked only when the
consumer actually requests that stronger proposition.  Discovery validity
does not imply census completeness; census completeness is never inferred from
discovery success.  Exact byte equality and proved cheap invariants precede
expensive pairwise equivalence, but no invariant may merge categories unless
the released identity contract proves it sufficient.

Full polynomial ideals, complete Groebner or alternative exact ideal
representations, finite-domain exhaustion, full `Aut(N)` orbits, and stronger
classification implementations are retained.  They move behind the query and
claim whose quantifiers require them; they are not deleted, truncated, or
replaced by heuristic evidence.

### D5 — Normal-return batches are archive-atomic; stronger interruption claims are explicit

The common production floor is
`normal_return_batch_archive_atomic@v1`.  The solver/verifier boundary uses an
inclusion-only proposal bundle.  Every complete presentation in one normally
returned batch must have exactly one disposition in that bundle:

- one distinct proposal artifact;
- a byte-duplicate origin edge to an already listed proposal; or
- an exact typed rejection before complete-presentation materialization, with
  aggregate accounting and replayable proof whenever it supports a census.

No selection, verification, assurance, admission, or writer consumer may run
until the complete batch and every origin have been published objects-first,
root-last and freshly replayed through the archive-aware validator.  A
completed-empty normal return is archived as an exact zero-proposal batch but
has no emptiness authority without a separate C8 receipt.

Siblings in a normally returned batch cannot be silently deleted merely
because a consumer requested the first positive witness.  A true
first-positive solver may stop generation before additional siblings are
constructed.  If its backend necessarily materializes a batch, all complete
members of that returned batch are retained without forcing immediate
verification of every sibling.

An invocation that stops before a durable batch root is an auditable
`NONTERMINAL` attempt and contributes no proposal disposition, empty-domain
claim, coverage claim, equivalence result, current view, or product state.  A
retry has a distinct attempt identity and binds the exact request, route,
implementation, runtime, environment, source closure, random seed where
applicable, and child-invocation topology.  Comparing two successful exact
runs may test route determinism; it cannot reconstruct or prove equality to an
invisible failed prefix.

An authority-bearing production transaction must authenticate that the bound
producer actually executed; producer-shaped exact bytes alone establish no
causal invocation.  Its attempt manifest closes every direct or nested child
invocation and states the process/host/storage failure model under which root
publication is called durable.  Downstream eligibility requires archive-aware
revalidation of that manifest and its full closure; standalone structural or
content-address validation remains non-authoritative.

`durable_acknowledged_prefix@v1` is a separate stronger operational profile.
It is mandatory, or the route must be refactored into smaller archive-atomic
normal-return batches, when a route can produce a complete presentation long
before normal return and exact rerun cannot mechanically reproduce the same
presentation multiset and semantic origins.  It remains an optional recovery
enhancement for deterministic, exactly replayable routes.  The route manifest
selects this policy before execution; it cannot be enabled after observing a
result.  The producer stops on sink failure, retains every duplicate origin,
and acknowledges only content that has reached the declared durable boundary.
An acknowledged prefix grants no validity, equivalence, coverage, or product
authority.

Finite-domain exhaustion, emptiness, and global quotient claims use the
separate `c8_subdomain_checkpoint@v1` frontier/cover semantics.  Neither a
normal-return batch root nor an acknowledged prefix proves an unvisited branch
absent or a declared domain exhausted.

Literal retention of every schema-complete table that ever existed only in
volatile process memory is not a common Stage-I requirement.  Under the
current process model a crash can destroy both the table and the only evidence
that it existed, so claiming such retention would not be mechanically
verifiable.  The stronger research objective remains available for a future
persistent-completion execution model and is not treated as disproved or
forbidden.

### D6 — Presentations, category identity, and product rows remain separate

The system maintains distinct layers:

1. an inclusion-only proposal archive containing all complete proposals and
   every origin, with `NOT_YET_VERIFIED` allowed;
2. verified or refuted presentation receipts;
3. exact equivalence memberships and one category-canon identity per proved
   quotient class; and
4. source-blind product rows admitted through the single guarded writer.

Byte-identical outputs coalesce as one proposal with multiple origins.
Gauge- or relabel-related presentations remain visible members of one category
only after exact released evidence.  Inequivalent F or joint F/R completions
remain separate categories.  Invalid presentations retain their scoped
refutations.  Source label, solver index, fingerprint, numerical proximity,
or raw slice position never merges categories.

### D7 — Verification follows a cheap-exact dependency DAG

Every proposition compiles to an explicit monotone predicate plan.  The
standard order is:

1. `C0_contract_bytes` — duplicate-key rejection, syntax, schema, coordinate
   indexing, and parent identity;
2. `C1_based_ring` — exact integer fusion-ring axioms;
3. `C2_exact_necessary_invariants` — applicable exact inexpensive
   obstructions and invariants;
4. `C3_local_blocks` — coordinate completeness, dimensions, invertibility,
   strict-unit reconstruction, and rigidity;
5. `C4_global_coherence` — pentagon;
6. `C5_child_profile` — requested hexagon or refinement descendants;
7. `C6_independent_replay` — the independent implementation required by the
   actual assurance gate;
8. `C7_identity_equivalence` — exact identity/equivalence for surviving
   presentations or pairs;
9. `C8_set_claims` — coverage, emptiness, global quotient, and finite-family
   item accounting; and
10. `C9_state_release` — receipt events, conflicts, current views, item
    accounting, and guarded writing, with no category algebra.

These classes express logical dependencies, not time or memory budgets.  An
early stop is scientifically terminal only when an exact predicate has proved
or disproved the scoped proposition.  Heuristics may order work but cannot
prune a census, support a negative, merge categories, or create a terminal
disposition.

### D8 — Reuse is content-bound; independence is never simulated by repetition

One validation session may intern an immutable proposition DAG and reuse one
receipt only under equality of the complete artifact bytes, proposition,
profile, implementation identity, component closure, runtime contract, route,
and assurance binding.  State, assembly, and writer layers consume those
receipts rather than recursively invoking category algebra.

The same implementation run twice is not two independent evidence paths.
Required independent implementations retain separate component identities,
receipts, failure boundaries, and fresh-process release replay.  Transactional
reuse cannot cross a binding difference and cannot suppress the independent
path at its actual assurance gate.

### D9 — State, assembly, and writer contain no category solver

State and assembly fold immutable receipts, dependencies, typed conflicts,
origins, equivalence memberships, and item accounting.  They do not solve or
recheck pentagon, hexagon, ideal, or category-equivalence equations.  The
single guarded writer consumes a dependency-closed admitted view; no solver,
proposal archive, verifier, or set certifier writes product rows directly.

### D10 — External validation and source-blind production stay firewalled

External-record-derived completion is validation-annex output only.  It cannot
enter source-blind discovery or product causality.  A source-blind proposal may
become product-eligible only after the same exact validity, identity,
equivalence, admission, and writer gates as every other proposal.

External union reproduction, source-blind genesis, and post-genesis
record-by-record comparison remain separate campaigns.  A theorem-level claim
that an external record is inconsistent still requires the existing strict
refutation procedure; this execution split grants no shortcut.

### D11 — The first implementation is proposal-only and changes no release

The authorized first slice consists of versioned candidate schemas and a
pure validator for:

- a solver request;
- a lossless solver proposal bundle; and
- a scoped verification receipt with an explicit predicate plan.

It must adversarially reject hidden authority, query/scope mismatch, lost
materialized siblings, path-bearing artifact references, duplicate proposal
identity, out-of-order exact predicates, incomplete positive receipts, and any
single-object receipt that invokes a solver.

This slice does not rewire the legacy solvers, bless the current verifier,
activate a proposal archive, release an equivalence rule, modify the product,
or authorize a writer.  Those changes require measured legacy-route adapters,
byte/content-bound differential evidence, and a later human release decision.

## Rejected alternatives

- Keeping one overloaded complete-and-verify endpoint is rejected because it
  hides proposition quantifiers and multiplies identical replay under
  composition.
- Making the verifier intentionally weak is rejected because it would lower
  exact scientific requirements rather than separate them by proposition.
- Running global census and quotient checks for every discovery proposal is
  rejected because those are stronger different claims, not prerequisites for
  one-object validity.
- Treating a resource limit as a finite scientific domain is rejected because
  it converts unfinished work into a false completeness or emptiness claim.
- Dropping any member of a normally returned batch in a first-positive path is
  rejected because it loses legitimate discovery output without strengthening
  the witness claim.
- Claiming retention of a volatile-only complete table after the crash that
  destroyed both the table and its only evidence is rejected under the
  current process model.  A future persistent-completion model may make that a
  new mechanically verifiable profile.
- Writing every solver presentation as one category is rejected because
  presentation identity is not category equivalence.
- Caching by a partial key or treating repeated execution as independent
  evidence is rejected because either can silently change the proof claim.
- Deleting full-ideal, complete enumeration, or global quotient machinery is
  rejected because stronger finite classification lanes remain scientifically
  valuable and may be required by later queries.

## Candidate implementation checkpoint

The first proposal-only slice is implemented in
`prototype/solver_verifier_contract.py` with three candidate schemas under
`prototype/schemas/` and focused controls in
`prototype/solver_verifier_contract_test.py`.  The validator currently proves
only contract structure and the accepted cross-field invariants.  In
particular, it:

- binds each document identity to its complete exact body and rejects floats,
  duplicate JSON keys, noncanonical persisted bytes, and locator fields;
- enforces the four query/scope pairs and keeps diagnostic time, memory, and
  worker controls scientifically inert;
- retains resource-stopped proposals, coalesces byte-identical presentations
  only through explicit origins, and rejects lost or multiply assigned
  materializations;
- permits coverage and empty-locus certificate candidates only under their
  matching query and completed raw-candidate accounting, while granting them
  no verdict or exhaustion authority;
- requires a topologically valid, monotone cheap-exact predicate plan and a
  trace prefix that stops at the first non-positive outcome;
- prevents a one-object receipt from entering independent-replay,
  equivalence, set-claim, or state-release classes; and
- binds reuse to the complete subject, proposition, route, runtime,
  implementation, component closure, predicate plan, parent receipts, and
  assurance mode; requires an exact artifact-byte comparison after any hash
  address hit; rejects one implementation presented as its own independent
  replay; and prevents assurance/state receipts from rerunning category
  algebra.

The receipt constructor surface is now split as well as the validator.  There
is no public builder that accepts an arbitrary role/scope pair: closed-object,
fresh independent replay, assurance composition, set certificate, equivalence
certificate, and state accounting have distinct entrypoints.  Independent
object replay requires a fresh process and a distinct implementation binding.
An exact pair binds exactly two validated parents; a nonempty family or global
quotient binds validated presentation parents; and a global quotient must
contain both C7 exact-equivalence replay and C8 whole-family closure.  These
are proposition-strength requirements, not scheduling heuristics.

The focused test passes.  This checkpoint closes the first item below only at
candidate-contract scope.  It grants no release authority.

## Candidate adapter checkpoint

The route inventory is complete and the two known sibling-loss paths now have
candidate adapters:

- `first_positive.py` compiles either `find_one_presentation` or
  `complete_partial_presentation`; a supplied closed presentation invokes no
  solver request.  The Julia runner archives the entire F or R batch returned
  by the current solver before inspecting any member.  The selected positive
  still unblocks immediately, while every uninspected sibling remains an
  immutable `NOT_YET_VERIFIED` proposal.  Exact replay, production-runner
  differential, timeout, malformed-input, archive-tampering, and no-writer
  controls pass.
- New NOCAT runs through `ring_pipeline.py` compile two different requests.
  The first is `find_one_presentation`; only after it yields no verified
  witness does the runner invoke `propose_empty_domain_certificate`.  Every
  complete batch from either request is archived before verification.  An
  accepted C4 proof is copied only as an untrusted `empty_locus` certificate
  candidate with `scientific_verdict: NONE`; the unchanged C4 checker and
  `ring_result@v2` path remain the authority for `EMPTY`.
- Each NOCAT retry receives a new append-only attempt directory.  A prior
  resource-stopped or completed archive is not overwritten.  The adapter
  validates canonical request and bundle bytes, exact artifact bytes after a
  content-address hit, directory/bundle bijection, request binding, and the
  presence of the selected counterexample in one accounted proposal batch.
- A real `Vec(Z_2)` counterexample control proves that the backend returned
  more complete presentations than the verifier checked before its early
  positive return, while every returned member is retained.  A real
  `R4_010` empty control retains the producer-declared EMPTY result and its
  exact witnesses while keeping the sidecar empty-locus candidate
  non-authoritative.  Native KB ingest mechanically refuses that candidate
  without a separate independent content replay; equality with a historical
  compact grade is not used as authority.  The complete first-positive
  category/production differential remains green.

Persistence occurs only before solver entry, once after a complete returned
batch, and at normal completion.  It does not add I/O to algebraic inner
loops.  The current `solve_pentagon` and `solve_hexagon` APIs nevertheless
return in-memory vectors rather than streaming materialization events.  A
process death after such a vector exists but before its archive transaction
finishes is therefore a no-root `NONTERMINAL` attempt under the amended common
profile, not successful-batch accounting and not a scientific disposition.
A solver-level durable callback or smaller archive-atomic batch boundary is
still required for any route whose predeclared manifest requires
`durable_acknowledged_prefix@v1`.  No timeout, memory envelope, failed attempt,
or partial archive is promoted to a scientific cutoff.

No verification receipt consumer, equivalence endpoint, guarded writer, or
product path has been activated by this checkpoint.  Existing terminal NOCAT
artifacts are not silently reinterpreted or recomputed.

## Candidate validation-session checkpoint

`prototype/atlas_validation_session.py` is the first transaction-wide reuse
adapter.  It is deliberately nonserializable and binds one
`AdmissionExecutionContext`, one admission-v3 replay transaction, and exact
manifest/state/assembly identities.  It cannot accept an alternate execution
after construction, cannot cross into another session, and has no verdict,
independence, release, equivalence, admission-writer, or product authority.

The adapter closes the recursive state/assembly replay topology as follows:

- the admission manifest is scientifically replayed once in the session;
- every cache hit compares the complete canonical identity and rechecks the
  external evidence-package members byte-exactly;
- local state or assembly schema, identity, authority, and exact parent edges
  fail before any dependency replay;
- the deterministic baseline state and assembly DAG are each constructed once
  per exact parent binding and retained only inside the session; and
- state and assembly call no category solver, F/R verifier, ideal checker, or
  equivalence procedure.

The legacy public entrypoints still create fresh private transactions and are
unchanged as differential/fresh-replay oracles.  Required independent or
release replay uses a distinct session and implementation binding; a cache hit
can never be counted as a second evidence path.  The bundle-root identity mint
and validation now use the byte-equivalent streaming canonicalizer, and the
complete logical/physical codec test passes unchanged.  Assembly round-trip
equality now uses the same complete canonical byte stream instead of
materializing both expanded documents.

The exact RuntimeContract correctly fails closed after these source changes.
Its candidate must be reminted with an explicit validation-session blob and
the revised once-per-exact-transaction policy, then the structural and real A1
N/F/R differentials must pass.  This remint is intentionally delayed until the
old long baseline stops so its reread-on-use candidate bytes are not changed
mid-run.  Therefore this checkpoint remains implementation-in-progress and
does not yet close required-evidence item 6 or the full successor-writer part
of item 7 below.

The separately frozen legacy MC-4 differential now reconstructs the complete
claim-state, conflict, assembly, release-scope, and no-write writer-proposal
path and reproduces every frozen canonical digest exactly.  Its observed
580.56-second wall time and approximately 956 MB maximum RSS are diagnostic
only.  This closes the legacy state/assembly byte-preservation part of item 7;
it does not activate a successor writer, establish independent evidence, or
remove the RuntimeContract remint and real A1 session obligations.

## Candidate closed-object executor checkpoint

`prototype/jl/src/Verify.jl::verify_closed_scalar_object` is the first
execution endpoint for exactly one supplied closed scalar presentation.  It
parses the specification once, evaluates fusion validity once, evaluates the
applicable braided predicate once, and computes the classifier only from that
already proved lower rung.  A failed lower rung leaves higher fields unexecuted
rather than turning absence into a verdict.  It launches no solver, family
exhaustion, empty-locus proof, or equivalence quotient.

The independent A1 formula replay and scalar refinement-parent adapter now use
scoped loaded execution: A1 formula replay requests classification, while
refinement and ordinary-spine consumers stop after the braided rung.  F-only
and joint F/R identity kernels likewise stop at their required rung and obtain
their exact tables only from process-local proof-state values.  The
context-bound identity kernel performs local object proof before C7 context
reconstruction.  Existing standalone fusion, braided, and modular calls remain
available as separately invoked differential and fresh-process oracles.  The
multiplicity braided wrapper has also been refactored to parse once and consume
its already evaluated matrix pentagon predicate.

The exact presentation-pair kernel now has two explicit modes.  Its unchanged
legacy candidate/reference mode remains a standalone fresh oracle and proves
both endpoint profiles itself.  Its new proved-parent mode accepts only an
exact canonical pair selected from a resolved frozen-parent manifest.  The
manifest binds each complete subject byte string to one positive scoped
one-object receipt; it is explicitly not a solution domain, a coverage
certificate, an equivalence quotient, or a category identity.  The pair mode
rebuilds both exact inputs, then executes only the C7 based-ring relabeling and
complete scalar character-lattice orbit decision.  Its output binds the pair,
family, two parent receipts, runtime, implementation closure, and the fact
that repeated one-object verification was skipped.  It never infers a global
quotient from the supplied collection.

`scientific_closed_object_driver.jl` and
`solver_verifier_object_executor.py` now produce the corresponding typed
`one_closed_presentation` parent receipt directly.  The driver accepts only a
complete `spec@v3`, routes explicitly between `scalar@v1` and
`multiplicity@v2`, parses once, executes fusion and only the requested braided
child predicate, and calls no solver.  The Python boundary binds exact subject
bytes, the live pinned runtime, source closure, monotone C0/C4/C5 trace, and
all no-set/no-equivalence/no-writer fields.  The generic one-object boundary
does not confuse an artifact's source/domain profile with the proposition being
checked: any content-bound complete presentation can request its applicable
lower fusion proposition.  A dependent R child is typed by its positive fusion
receipt and exact parent relation, not by a storage-profile whitelist; C0 still
requires the parent bytes to contain no supplied R and the child N/F bytes to
equal that parent exactly.  Common proposal outputs separately retain typed NF
and NFR identities, which disambiguates their rank-one roles even when their
coordinate bytes agree.  Thus a failed optional child cannot erase a valid
parent result or weaken dependency edges.  Exact positive controls pass for the scalar braided Z3
presentation and the genuine-multiplicity `Rep(A4)` fusion presentation.  A
real parent-receipt C7 Z3 equivalence control also passes, while profile
weakening, ambient members, pair tampering, self-pairs, and quotient/writer
authority fail closed.

These are candidate receipts with explicit parent dependencies, not admitted
or released facts.  Dependency admission must still resolve the parents and
their evidence.  The independent mathematical implementation,
category/symmetry unchanged-result evidence, and immutable release remain
open.  The checkpoint grants no new admission, database, product,
completeness, identity, or writer authority.

## Candidate scalar-F C8 coverage checkpoint

`solver_verifier_solution_domain.py` now freezes one declared finite-domain
input from the exact enumeration request, lossless proposal bundle, every
terminal object receipt, the exactly proved positive parent family, and one
untrusted coverage candidate.  Its process-local resolver requires the exact
bytes of every request input and coordinate-domain artifact as well as every
proposal and receipt.  The generic boundary still emits no coverage verdict;
a finite supplied family never becomes exhaustive merely by being frozen.

`solver_verifier_scalar_fusion_coverage.py` and its fresh Julia replay process
are the first profile-specific C8 executor.  They consume the already-issued
object receipts without rerunning one-object validity, then replay exactly one
declared scalar-Pentagon cover:

- the rank-one theorem;
- a witnessed main-slice point count together with an exact cover of every
  required pivot-zero stratum; or
- the deterministic full-ideal child-chart atlas, including every leaf,
  point count, proposal-to-leaf membership, and solver-origin edge.

Every witness is duplicate-key-free canonical exact JSON and is byte-bound to
the untrusted candidate.  A positive scalar-F family receipt additionally
requires every counted algebraic proposal to have a positive
fusion-category receipt; a refuted or malformed point cannot fill the exact
root count.  Main-slice replay reconstructs the precise gauge complement and
mechanically checks that the stratum manifest covers each required pivot,
rather than accepting the right number of repeated witnesses.

Real controls pass for the rank-one theorem, Fibonacci through
`main_slice_plus_empty_pivot_strata`, and `Vec(Z_2)` through
`full_ideal_child_chart_atlas`.  The resulting receipt has only C0 plus C8
declared-solution-family scope.  It is a fresh replay by this content-bound
implementation, not a second independent mathematical implementation.  It
does not compute C7 equivalence, an `Aut(N)`-by-gauge global quotient,
category identity, admission, writing, or product state.  Those remain
separate gates.

## Candidate scalar-F global quotient checkpoint

`solver_verifier_scalar_fusion_quotient.py` is a separate consumer of that
same frozen domain and positive C8 receipt.  Its input candidate retains every
presentation in solver order and names the claimed gauge classes, full
equivalence orbits, exhaustive `Aut(N)` list, and one explicit membership edge
for each gauge-class/automorphism pair.  The candidate has no verdict or
identity authority.

The fresh quotient kernel rebuilds the complete scalar F-coordinate universe
from `N`, groups the supplied exact points by complete support-restricted
integer-character-lattice invariants, exhausts every based-ring
automorphism, and replays every claimed `Aut(N)`-then-Gauge edge.  It fails if
an image is absent, an edge is false, or either partition loses or repeats a
presentation.  It uses the hash-indexed exact signature implementation rather
than invoking the pair verifier on every pair.  This changes execution
topology, not the exact equivalence relation.

The resulting `global_presentation_quotient` receipt has a monotone C0/C7/C8
trace.  C7 is freshly replayed; C8 is consumed as an exact positive parent and
is not recomputed.  Every object receipt and the C8 receipt remain explicit
parents.  Rank-one and nontrivial `Vec(Z_2)` controls pass, and a structurally
well-formed false membership is rejected by the mathematical replay.  The
kernel does not solve coordinates, repeat object validity, mint category-canon
identities, discard member presentations or origins, admit claims, write, or
activate product data.  It is still a candidate implementation, not the
required independent/release implementation.

## Candidate scalar-R and terminal-accounting checkpoint

One proved scalar F parent now has a dependent child route.  The child binds
the complete exact N/F bytes and positive parent receipt, then runs only the
R-dependent C5 predicate; it cannot replay or replace the parent's C4 result.
For a requested finite R-domain claim, a separate C8 executor either proves a
nonempty per-parent R solution family or proves the exact empty hexagon locus.
An empty solver return alone remains non-authoritative: the empty route must
freshly replay its complete ideal witness.

Positive R families feed one global joint `(F,R)` quotient executor.  It
replays the exact simultaneous equivalence relation over the union of all
proved pairs while consuming, rather than recomputing, F-parent, R-child, and
per-parent C8 receipts.  A final receipt-only accounting endpoint requires
every supplied F parent exactly once in the disjoint terminal partition
`nonempty_solution_family | empty_locus`; any positive pair also requires the
single global joint quotient.  Duplicate terminal coverage, a missing parent,
or a positive family without its quotient fails closed.  No endpoint mints a
category-canon identity or writes product state.

Real rank-one positive and noncommutative `Vec(S_3)` empty controls pass.  The
complete `Vec(Z_2)` scalar F/R atlas also passes through F coverage/quotient,
dependent R children, per-parent R coverage, and the joint quotient, including
a false-membership rejection.  These are explicit finite-set propositions;
ordinary discovery does not inherit their completeness quantifier.

## Candidate common proposal-adapter checkpoint

The CR-1-frozen `solver_verifier_proposal_adapters.py` gives the ordinary
scalar category lane and the A1 symmetry constructor the same request/bundle
boundary.  The additive
`solver_verifier_proposal_adapters_v2_candidate.py` preserves that predecessor
batch type while adding the prelaunch-separable full-ideal F and per-F R
finite-domain routes used by the causal candidate below.  The
category lane has two proposal-only stages: N-only to every complete F table in
the solver's normal-return batch, then one proved F parent to every complete R
table in the corresponding normal-return batch.  The symmetry lane maps one
exact A1 family parameter to one complete unverified N/F/R proposal.  Every
proposal, origin, exact input, and producer output is content-bound before any
object check.  Neither adapter has validity, coverage, equivalence, identity,
admission, writer, or product authority.

Solver ordinals live only in origin records, never in `spec.cat` or another
presentation coordinate.  Byte-identical tables in one typed profile therefore
coalesce to one proposal with all origins, while the proposal artifact identity
also binds its NF or NFR presentation profile.  This matters at rank one, where
the exact nonunit F and R tables are both empty and the same coordinate bytes
can inhabit two different typed stages.

> **Successor implementation note (2026-10-06):** the route-coupled
> `verify_one_proposal` dispatcher described below is retired. Callers submit
> complete bytes with an explicit NF/NFR scope to the independent verifier;
> the optional search owner binds producing occurrences, and an R extension
> retains its complete positive NF parent. No proposer route selects validity
> rules. Separate coverage/quotient obligations remain with their mathematical
> owners. This historical implementation description is not a current API.

The original main-agent handoff was `verify_one_proposal`: it dispatched one archived
proposal by its exact request route to either the primary F verifier, the
parent-dependent R-child verifier, or the primary complete A1 verifier.  The
agent may choose scheduling and ordering, but cannot substitute the verifier,
change its proposition, or make C7/C8 run implicitly.  Verification creates a
separate receipt capability; the inclusion-only bundle remains immutable at
`NOT_YET_VERIFIED` rather than being rewritten in place.

The common rank-one/A1 control proves the intended execution distinction.  A
rank-one complete F presentation legitimately has zero stored nonunit F
coordinates, so the parent receipt—not dictionary nonemptiness—determines its
role.  The dependent N-to-F-to-R path returns the same exact braided verdict as
the standalone closed-object path, but the tested parent-plus-child plan has
one C4 predicate rather than two.  The A1 proposal retains the exact primary
constructor output and passes the ordinary closed-object verifier.  This is a
candidate unchanged-result vertical, not immutable activation, family
exhaustion, independent-replay substitution, or a release decision.
The ordinary resolved batch remains process-local and grants no persistence or
causal authority.  The separate causal candidate below supplies the selected
normal-return archive ordering, but immutable activation must still close the
complete proposer/runtime/environment trust unit without turning process
history into a scientific verdict.

## Candidate causal archive-before-verification checkpoint

`solver_verifier_causal_category_attempt.py` now publishes and freshly reopens
one exact prelaunch intent before starting the scalar producer.  After a zero
exit and a typed `COMPLETED` return, it publishes the entire normal-return
proposal/origin/certificate/witness closure objects-first and root-last,
freshly reopens that batch, and only then publishes a terminal attempt root.
The one-object verifier accepts only a fresh archive-qualified proposal handle;
it cannot receive caller-selected proposal bytes.  Process failure,
`UNSUPPORTED`, implementation failure, or interruption before the batch root
remains `NONTERMINAL` and has no scientific disposition.

The full-ideal F route returns every exact atlas point with two distinct origin
coordinates: mathematical leaf ownership for the cover theorem and a unique
leaf/point materialization origin for lossless producer accounting.  Every
leaf witness is retained in the same completed batch before any F object is
checked.  A later C8 process reconstructs the complete chart tree and point
counts; only its receipt can establish the declared finite F family.  A
post-archive quotient proposer then computes an untrusted exact partition,
archives it separately, and the quotient executor independently recomputes
Gauge and `Aut(N)` before accepting the partition.

For R, each proved F receipt owns one separately predeclared enumeration
attempt.  The dependent child verifier runs only C0/C0/C5 and never repeats
the F parent's C4 proof.  After the complete R batch is archived, a separate
process reconstructs the hexagon ideal and proposes its exact point count or
emptiness witness.  Positive and zero-member batches enter different typed C8
inputs; a zero solver return alone cannot become an empty-locus claim.  The
positive union receives one separately archived joint F/R quotient candidate,
and receipt-only accounting requires every F parent exactly once in the
positive/empty terminal partition.

The nontrivial source-blind `Vec(Z_2)` control closes 2 F presentations, two
per-parent R families, 4 total F/R presentations, the F and joint F/R
quotients, and terminal-domain accounting.  Only after that closure does the
test read the hash-pinned prior `R2_001` release; coordinate-normalized sets
agree exactly at 2 F and 4 F/R.  The `Vec(S_3)` control closes a real
zero-member R batch through a separately archived emptiness candidate and C8
replay.  Missing, changed, duplicate, corrupt, early-verification, direct
one-R-as-family, and archive-root controls fail closed.

These tests establish candidate data-plane ordering and exact mathematics, not
trusted production causality.  The intent binds selected supervisor, adapter,
driver, Julia project, and manifest bytes, but explicitly denies complete
transitive source, runtime, native dependency, and environment closure.  It
therefore grants no release, identity, admission, writer, product, genesis, or
external-validation authority.  `solver_verifier_transport_batch.py` remains
a separate exact path for already frozen validated presentations and explicitly
claims no solver invocation or normal return; transport lineage cannot be
substituted for producer provenance.

## Required evidence before legacy rewiring or immutable release

1. candidate contract schemas and validator pass all authority, accounting,
   duplicate-key, exact-order, typed-failure, and path-independence controls;
2. every current solver route is classified by query kind and audited for
   complete-presentation materialization and sibling retention;
3. first-positive and NOCAT adapters preserve the blocking claim while
   accounting every member of every normal-return batch (closed at candidate-
   adapter scope); route manifests must additionally select and implement the
   acknowledged-prefix or smaller-batch boundary wherever amended D5 requires
   it;
4. one-object verifier entrypoints reject partial coordinates and never launch
   completion or unrelated enumeration (candidate scalar and matrix primary
   receipt path implemented; independent/release implementation remains);
5. set/equivalence endpoints bind a frozen family and certificate and preserve
   full logical closure (candidate exact-pair C7 parent-receipt path
   implemented; candidate scalar-F C8 solution-family coverage implemented;
   candidate scalar-F quotient, scalar-R positive/empty C8, joint F/R quotient,
   and terminal F-parent accounting implemented; matrix set/equivalence
   profiles remain);
6. a validation-session implementation proves exact full-key reuse, one
   evaluation per unique proposition and implementation, and separate fresh
   independent replay;
7. state/assembly/writer differentials prove that receipt consumption performs
   no category algebra and preserves exact legacy scientific results (the
   frozen legacy state/assembly/no-write path passes byte-exactly; successor
   guarded-writer integration remains);
8. category-lane and symmetry-lane representative verticals show unchanged
   verdicts, complete proposal accounting, and measured replay reduction
   (candidate rank-one category and A1 level-1 controls pass; frozen legacy and
   immutable-release differentials remain);
9. the complete three-source input campaign and later source-blind genesis
   retain zero unresolved accounting at their respective release gates; and
10. a separate human review accepts the frozen implementation and activation
    diff.

Until those gates close, the successor interfaces are candidate-only and have
no admission, writer, database, product, equivalence, completeness, or release
authority.
