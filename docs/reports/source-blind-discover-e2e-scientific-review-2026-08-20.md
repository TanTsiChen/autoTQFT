# Source-blind discover end-to-end scientific review

**Date:** 2026-08-20

**Status:** pre-implementation review and executable baseline; the final
post-implementation end-to-end qualification remains open

**Scope:** the category-coordinate source-blind path from an exact proposed
`N` through `F/R`, local validity, identity/equivalence, reference-scoped
novelty, selected assurance, and candidate admission

**Authority:** design and test evidence only; no category novelty, census,
admission, release, writer, product, genesis, or external-database authority

## 1. Decision

The discover chain receives two scientific reviews, not one static review at
an arbitrarily chosen endpoint.

1. **Pre-implementation executable review.** Run the strongest current
   end-to-end predecessor and every already implemented downstream stage on
   real exact controls. Freeze the proposition, quantifiers, transition
   contracts, failure states, and performance observations before successor
   wiring.
2. **Post-implementation qualification review.** Run every stage and the
   complete chain from source-blind input to the claimed terminal state. This
   review must exercise positive, negative, known-equivalent, malformed,
   operationally unavailable, omitted, duplicated, reordered, and stale-byte
   cases. Only this review can authorize a multi-input discovery pilot.

Static code and specification review is necessary at both checkpoints, but it
is not sufficient. Unit tests are also insufficient: a stage may be correct in
isolation while its scientific input, output, quantifier, or authority is not
connected to the adjacent stage.

The post-implementation review is staged as follows, and ends with a whole-chain
review:

1. proposer and proposal-accounting E2E;
2. exact local C4/C5 solver/verifier E2E;
3. identity and candidate-equivalence E2E;
4. finite-reference-disposition E2E;
5. reference-scoped novelty and admission E2E; and
6. complete source-blind discover E2E.

The fourth stage is a distinct accounting and comparison boundary. It must
retain every record in its declared finite scope and assign each record an
exact comparison action or a typed unresolved or operational state. One
authenticated exact equivalent may establish a monotone known match without
claiming that the remaining reference universe was closed. A novelty result,
by contrast, requires complete disposition of every record in the frozen
finite scope. A synthetic closed finite scope may exercise that scoped-novel
transition during development, but it supplies neither real-reference closure
nor discovery authority.

A passed stage grants evidence only for that stage. It does not automatically
grant downstream or whole-chain authority.

## 2. Review priority

Every review uses this strict order.

1. **Science first:** mathematical proposition, hypotheses, exact coordinate
   closure, complete predicate generation, sound verdicts, honest quantifiers,
   lossless occurrence accounting, correct equivalence, reference disposition,
   and typed nonterminal operational failures.
2. **Performance second:** after the scientific projection is fixed, remove
   duplicate solving, parsing, predicate compilation, verification, process
   startup, archive reopening, and irrelevant downstream work. Time complexity
   is the primary engineering target; memory must remain operationally
   executable. A time-for-space regression is not accepted merely to lower a
   comfortable peak.

An optimization is accepted only when the ordered scientific subjects,
predicate plans, outcomes, receipts, authority ceilings, and terminal
accounting are exactly equal over the affected domain. A faster mismatch is a
scientific regression.

## 3. What discover completeness means

“Discover completeness” is not a single Boolean. The chain must name the
quantifier that it is closing.

### 3.1 One-candidate scientific closure

For one positive presentation, the chain must establish:

- `object_coordinate_closure`: every coordinate required by the declared
  categorical profile is present exactly once under its exact conventions;
- complete predicate coverage: every applicable axiom/equation instance is
  generated and evaluated exactly, with no heuristic or resource-dependent
  omission;
- exact parent and profile lineage from `N` to `F` and from proved `F` to `R`;
- a qualified canonical verdict independent of the proposal decision; and
- every selected additional assurance obligation required for promotion.

This is the completeness needed to prove existence of one category. It does
not require enumerating all categories with the same `N`, rank, multiplicity,
or family parameters.

### 3.2 Opened-batch transaction closure

For every solver request that returns normally, the chain must retain and
account for every materialized proposal, origin, certificate, witness, and
terminal status before inspecting a first positive. Missing, duplicated,
reordered, or reassigned occurrences fail closed.

This is execution and evidence closure. It does not prove that the solver
found every mathematical solution. An interrupted or operationally failed
request remains nonterminal and cannot be interpreted as an empty family.

### 3.3 Candidate identity and reference-scope closure

A previously uncatalogued claim additionally requires:

- one exact candidate identity at the claimed categorical level;
- disposition of every own-canon and authenticated three-source record in the
  frozen reference scope;
- exact necessary-invariant exclusion where that theorem is sufficient;
- exact candidate-specific equivalence for every remaining plausible match;
- no merge based only on a fingerprint, modular data, failed witness search,
  database absence, or numerical proximity; and
- a candidate-bound literature audit that records every identified close hit
  and its exact or unresolved comparison.

The four finite database universes can have exact mechanical coverage. The
scientific literature is open-world, so the project must not claim exhaustive
literature completeness. Its honest claim is a versioned, documented,
candidate-bound search and expert review scope. Any unresolved plausible match
keeps novelty unresolved.

### 3.4 Search-domain and census closure

Claims such as “all categories in this window,” “no category exists in this
domain,” or “the generated table is unique and complete” require the stronger
and separate conjunction of:

- `solution_family_exhaustion`;
- `global_equivalence_quotient_exhaustion`;
- `coverage_manifest_exhaustion`; and, when producing the database,
- `product_item_accounting`.

These quantifiers are not prerequisites for the first existential discovery.
They become mandatory only when the emitted claim is negative, exhaustive,
census-like, or product-global. Conversely, one discovered category grants no
window or census completeness.

### 3.5 Whole-chain transition closure

Even when all local propositions are individually implemented, the discover
chain is incomplete until one executable route proves that:

- each stage consumes the exact bytes and receipt produced by its predecessor;
- no result is silently reconstructed from a weaker or different source;
- no candidate or occurrence is dropped, duplicated, reordered, or merged at
  a transition;
- operational failure cannot become rejection, emptiness, distinctness, or
  novelty;
- a terminal claim is sealed only after every claim-required stage closes; and
- no stage acquires an authority that its evidence does not support.

This transition closure is the principal reason for the staged and final E2E
reviews.

## 4. Executable current-byte baseline

The review ran current exact controls on 2026-08-20. Times and memory are
observations, never scientific thresholds.

### 4.1 Proposer stage

`prototype/solver_verifier_causal_proposal_campaign_test.py` passed on the
current persistent-proposer candidate.

- one source-blind Vec(`Z2`) F request and its dependent R request returned
  byte-identical one-shot and persistent proposal documents;
- the normal-return proposal batches remained complete and untrusted;
- external-source environment inputs remained absent;
- unexpected worker death remained operational and poisoned the session; and
- the current rerun measured 23.84 seconds for the two one-shot requests versus
  12.14 seconds for one persistent worker, with about 1.92 GB observed maximum
  RSS and no swap.

The ordinary discover path now consumes this persistent worker. Each attempt
publishes a request-specific intent before dispatch, archives the complete
normal-return batch before a terminal, and explicitly distinguishes request
return from process exit. The proposer remains untrusted: local category
validity comes only from the downstream exact verifier.

### 4.2 Proposal-through-local-validity stage

`prototype/causal_discovery_braided_positive_test.py` passed.

- one source-blind exact `N` opened one complete F normal-return batch;
- every member of that batch was archived before canonical C4 verification;
- the proved F parent opened one complete dependent R batch;
- every opened R member was archived before parent-bound C5 verification;
- one persistent canonical verifier worker served the complete F/R path;
- one persistent untrusted proposer worker served the same complete F/R path,
  and the one-shot proposer was mechanically forbidden;
- exact parent joins, first-positive selection, and operational nonterminal
  separation passed; and
- identity, equivalence, novelty, independent promotion evidence, admission,
  release, writer, and product authority all remained false.

The final current-byte success-plus-operational-stop test took 55.89 seconds,
maximum RSS was 1,785,085,952 bytes, and no swap occurred. The worker-loss control reopens
the durable request intent, observes no batch or terminal, and terminates as
`PROPOSER_OPERATIONALLY_UNAVAILABLE`; it cannot become a scientific miss.

This is the strongest current ordinary-discover E2E result. It stops at a
locally valid braided positive.

### 4.3 Survivor and family identity stage

`prototype/solver_verifier_causal_survivor_identity_test.py` now passes the
previously missing ordinary-survivor transition.

- one archive-qualified proved F parent and its exact proved R child were
  freshly reopened and joined;
- complete scalar `N/F/R` was transported losslessly;
- one complete braided SP2 identity and its F parent identity were computed
  without rerunning C4 or C5;
- the older validity-replaying R route produced exactly the same two SP2
  identities as a development differential; and
- reference-catalogue, pair-equivalence, novelty, admission, release, writer,
  and product authority remained false.

The shared scalar-orbit implementation is now an exact dependency of the flat
current component and Runtime artifacts. Complete F and R mathematical
regressions passed after the extraction. The broad receipt-backed test still
enters numbered v1--v13 Runtime predecessors whose validators recompute old
component identities from current source bytes; that compatibility stack is a
historical differential, not evidence required on every current survivor. It
must be split into current claim-scoped and explicitly historical gates rather
than forcing current implementation bytes through every predecessor.

The survivor result is process-local. A new current own-canon reference
successor now performs the first real lookup without trusting historical KB
classification: it revalidates two exact-rational `kb-entry@v2` F/R pairs
through the current C4/C5 worker, computes their identities through the same
SP2 core, and compares them directly to the survivor. The source-blind
rank-one survivor is exactly equivalent to `SOLVED:R1_001/1/R1` and exactly
distinct from the rank-two `SOLVED:R2_001/1/R1` control. Source SHA, crossed
receipt, forged-outcome, parent, and legacy approximate-root controls fail
closed. This closes one real known-match transition, not own-canon universe
coverage or category novelty.

The stronger family test remains useful for finite-family claims.

`prototype/solver_verifier_causal_family_identity_test.py` passed.

- one shared Vec(`Z2`) based-ring context produced two exact F and four exact
  F/R SP2 identities;
- every saturated lattice was independently checked;
- both quotient-to-identity directions agreed; and
- false merge/split, changed-parent, missing-coordinate-universe, malformed
  lattice, and forged-capability controls failed closed.

Observed wall time was 33.59 seconds and maximum RSS was about 1.08 GB.

This stage consumes a complete frozen finite-family package and its global
quotient receipts. It does not consume the selected positive emitted by the
ordinary discover E2E path. It is therefore genuine mathematical evidence but
not a connected existential-discovery stage.

### 4.4 Candidate equivalence and novelty stage

The scalar candidate-equivalence implementation can decide one frozen pair by
exact based-ring exclusion or the complete scalar character-lattice orbit
test. Matrix close matches remain correctly unresolved until the applicable
`equivalence@v2` capability is released.

The only general novelty dossier is the legacy v1 surface. Its own registry
intentionally contains no released universe or source-record mapping replayer
for own-canon, AnyonWiki, Gannon--Höhn, Kac, or literature. Synthetic tests may
exercise item accounting, but the real claim remains
`REFERENCE_SCOPED_UNRESOLVED`.

`prototype/novelty_dossier_test.py` passed its exact relabelling, scalar
separation, matrix fail-closed, all-item accounting, and adversarial controls.
The synthetic one-row inventories still correctly remained unresolved because
their real universe/mapping replay authority is absent. Observed wall time was
393.84 seconds, maximum RSS was about 1.64 GB, and no swap occurred. This is a
development-assurance result, not an acceptable production novelty topology.

The ordinary archive-qualified F/R result now has a candidate-specific identity
consumer and one current consumer joins it to two real own-canon pairs. The
rank-one control is therefore proved known end to end. No current consumer yet
dispositions the complete own-canon or three-source reference universes, so no
current test proves a source-blind candidate novel end to end.

Python and Julia are not treated as mutually replaceable complete backends in
this E2E. Julia owns the current expensive exact C4/C5 and scalar-orbit/SP2
kernels for their declared domains; Python owns lossless proposal/source
accounting, evidence and failure contracts, orchestration, and reference
routing. A second-language implementation is per-result evidence only when a
selected claim requires it; otherwise it qualifies or requalifies the
production route. Every stage review must therefore verify the proposition and
owner actually used, rather than count languages or require symmetric feature
coverage that does not exist.

### 4.5 Whole-chain verdict

The full discover chain is **not yet implemented and not yet qualified**. The
current evidence proves proposer equivalence, archive-qualified local
validity, one connected survivor-specific identity, its first real own-canon
known-match disposition, plus the separate finite-family identity
implementation. It does not prove complete real reference-scope disposition,
novelty, selected independent promotion evidence, or admission for the
ordinary discover result.

This is an honest interface gap, not evidence that the underlying mathematics
is absent. It is also why current progress can look much farther from a new
category than the local verifier capability alone would suggest.

## 5. Scientific defects and required successor boundaries

The following are blockers for a real Stage-I discovery, even if every current
focused test remains green.

1. **Closed at candidate scope:** the ordinary positive result now has a
   candidate-specific identity successor and does not import a complete
   solution-family quotient.
2. **First real pair closed; full action open:** a current exact-rational
   own-canon pair can be revalidated and directly compared by SP2. The full
   reference action must consume the real authenticated own-canon plus
   three-source universes. Native source profiles, selector membership, and
   source-local replay do not by themselves prove category mapping.
3. Every source row requires an exact candidate-comparison state: theorem-level
   necessary exclusion, exact equivalent/distinct, or explicit unresolved.
   Missing data and operational failure remain unresolved.
4. The candidate-bound literature procedure must use general search tools and
   expert review. It must not be replaced by a provider-specific search engine
   or an absolute literature-completeness claim.
5. The first promoted discovery requires the selected fresh independent or
   formal evidence named by its assurance profile. Same-implementation fresh
   replay is lifecycle evidence, not algorithmic independence.
6. Admission must consume the exact local-validity, identity/equivalence,
   reference, literature, and selected-assurance receipts. No earlier result
   may self-promote.

## 6. Performance findings subordinate to the science

The current path has several measured or structurally certain duplication
costs.

- The registered ordinary discover path now uses one persistent proposal
  process for F and every opened R request. The one-shot route remains only an
  exact development differential and is mechanically forbidden in production.
- The persistent canonical verifier already removes repeated Julia startup
  across F/R batches and does not repeat C4 when checking an R child.
- The first post-terminal verifier handoff now consumes the already fresh-
  loaded process-local attempt state once. The focused F-to-R chain performs
  four complete attempt opens instead of six while retaining both cross-attempt
  parent-freshness checks and every final persisted-result reopen. No algebraic
  check was removed, and timing variance does not support a separate speedup
  claim for this small I/O reduction.
- The family identity path is stronger than an existential survivor requires.
  Requiring a complete supplied family and global quotient in the ordinary
  discovery path would add a census quantifier and unnecessary work.
- The legacy candidate-equivalence artifact runs a terminal kernel when built
  and freshly reruns the same implementation when validated. The legacy
  novelty dossier then invokes that replay for each unique terminal comparison.
  This is lifecycle protection, not a distinct mathematical algorithm. The
  successor must use one qualified canonical pair decision per comparison and
  add a second path only where the promotion profile requires it.
- Novelty must examine every finite reference record, but it need not run the
  expensive full equivalence kernel on every record. Exact cheap invariants may
  exclude a record only when their theorem hypotheses are satisfied; every
  remaining plausible match receives the exact pair decision.
- Identity, reference, and novelty work runs only for locally valid survivors.
  Rejected F/R proposals never enter those stages.

The successor E2E harness must report stage counts, process starts, parse and
predicate-plan counts, C1/C4/C5 and equivalence executions, archive files and
bytes, wall/CPU time, RSS/swap, and the last sealed ordinal. None enters the
scientific identity or becomes a cap.

## 7. Repository-wide duplication policy and cleanup node

Repository duplication is audited now, but broad refactoring is not performed
without an E2E oracle.

Before the first complete identity/novelty E2E, cleanup is deliberately narrow:
share the canonical survivor/reference identity core, remove measured duplicate
C4/C5, parsing, archive-open, or process-start work, and freeze one typed
reference/disposition interface. These are prerequisites for a usable discover
path, not the broad repository refactor. Compatibility stacks, versioned
history, near-duplicate APIs, and unused predecessor retirement are handled
after the first baseline exposes their real consumers and costs.

An initial syntax-level inventory found 64 cross-file groups containing 172
occurrences of large exactly equal Python function bodies. This is a diagnostic
lower bound, not a refactoring target: it includes intentionally versioned
historical registries, independent source parsers, and test helpers as well as
real execution duplication. Notable active pairs include the proposal-adapter
predecessor/successor validators, direct/non-direct release adapters, repeated
coverage environment setup, and repeated source/profile projection helpers.
Semantic near-duplicates and repeated execution across nonidentical wrappers
are not counted by this scan and require the E2E observations below.

Several exact duplicates cross files named `primary`/`independent`. They must
not be consolidated mechanically. First determine whether the duplicated
function is inside the claimed independent mathematical/parser algorithm. If
it is, byte-for-byte copied logic cannot be counted as a genuinely distinct
algorithm and the assurance statement must be reduced or a truly independent
route supplied. If it is only a non-verdict envelope/hash/transport primitive,
it should usually become one shared dependency whose correlation is stated
explicitly. Leaving two copies provides neither reliable independence nor
maintainability.

The inventory classifies each repeated implementation as:

1. **scientifically required independence:** proposer versus verifier, or a
   genuinely distinct assurance/theorem implementation whose agreement is an
   explicit claim;
2. **execution duplication:** repeated startup, parse, equation-plan,
   validation, archive, or same-implementation replay that adds no distinct
   proposition; or
3. **retirable history/compatibility:** a predecessor with no released archive,
   active consumer, migration, or explicit qualification role.

The cleanup order is:

1. inventory the full repository now;
2. remove proved hot-path execution duplication while each discover stage is
   implemented, under exact scientific differential;
3. obtain one complete discover E2E baseline;
4. perform the broad structural refactor and retire unused predecessors; and
5. rerun every affected stage E2E and the complete E2E before scaling search.

This preserves the benefit of early architectural review without refactoring
against an unobservable whole-chain behavior. Development-only differential
oracles return at qualification checkpoints rather than remaining in every
production candidate loop.

## 8. Implementation and review order

1. Freeze this review, the claim matrix, and the staged E2E acceptance matrix.
2. **Completed at candidate scope:** persistent proposer, request-causal durable
   attempts, exact one-shot differential, and the connected local F/R E2E.
3. Remove only proved hot-path duplication under an exact scientific
   differential; first targets are redundant same-process archive reloads and
   repeated Julia lifecycle replay, not cheap validation assertions.
4. **Survivor identity and first own-canon pair complete; full reference
   comparison open:** consume the
   ordinary positive receipt without importing global-family exhaustion, then
   perform exact lookup or pair decision only against the selected real
   reference scope.
5. Expand the real candidate-reference action over the complete own-canon and
   three-source scopes, reusing the authenticated source-local inventories
   while proving every required source-record-to-category mapping separately.
6. Add the candidate-bound literature-review artifact and the selected
   independent/formal promotion route.
7. Run staged E2E controls:
   - an exact valid positive;
   - an invalid F and invalid R child;
   - a relabelled/gauge-equivalent known category;
   - an exact-distinct synthetic finite reference scope;
   - an unresolved source mapping and an operational interruption;
   - omission, duplication, reorder, stale-byte, wrong-parent, and authority
     escalation mutations.
8. Run the complete source-blind E2E. A known Vec(`Z2`) control must terminate
   as a known match, never as novel. A synthetic closed finite reference scope
   may exercise a scoped-novel terminal state but is not a real discovery.
9. Perform the broad repository refactor, then rerun the staged and complete
   E2E suite.
10. Only after those gates pass, run a small multi-`N` source-blind discovery
    pilot. A real novelty claim remains blocked until its real finite-reference
    and literature review close.

## 9. Push checkpoint

The persistent-proposer, duplicate-load reduction, shared scalar-orbit core,
and survivor-specific identity E2E now form a local semantic checkpoint and
should be committed. They do not yet justify the next shared push: first close
the real reference identity/equivalence transition and its claim-scoped
harness, integrate the intended remote-main changes without losing local
state, then run one exact-tip development gate for that milestone stack and
push once. Broader structural cleanup remains after the first complete
identity/novelty E2E baseline and before scaled search.
