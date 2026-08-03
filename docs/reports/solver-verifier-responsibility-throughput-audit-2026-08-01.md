# Solver/verifier responsibility and throughput audit — 2026-08-01

## Status and authority

This is the science-first pre-implementation audit for the solver/verifier
execution boundary accepted for design on 2026-08-01.  It records current
behavior, identifies information-loss and redundant-replay defects, and states
the obligations of the successor contract.  It does not release a solver,
verifier, equivalence rule, admission, writer, database row, or completeness
claim.

The governing priority is unchanged: scientific correctness, accuracy,
completeness, and rigor strictly dominate throughput, runtime, and memory.  The
recommended changes remove only repeated evaluation of an identical frozen
proposition and loss of already materialized proposals.  They do not remove a
predicate, independent implementation, exact equality check, coverage proof,
or fresh-process release replay.

## Questions audited

1. Does the current verifier validate one frozen presentation, or can it solve
   and enumerate missing coordinates?
2. When one computation materializes several complete presentations, are all
   of them durably accounted?
3. Are multiple presentations of one category separated from multiple
   inequivalent categories before database writing?
4. Does the execution order reject exact cheap failures before expensive
   algebra and independent replay?
5. Does composition validate each unique scientific proposition once per
   independent implementation, or once per wrapper layer?

## Existing policy is directionally correct but incompletely implemented

[ADR 0009](../decisions/0009-verifier-scope-and-phased-roadmap.md) originally
defined solver and verifier as one complete-and-verify engine.  That unifies
scientific semantics, but its execution wording also permits local validity,
completion, identity, completeness, and characterization to be invoked through
one overloaded surface.

[ADR 0024](../decisions/0024-claim-calibrated-verification-lanes.md) already
refines the intended boundary:

- one mathematical semantics and verdict authority does not require one
  executable invocation;
- a supplied complete presentation is checked without unrelated search;
- only explicitly partial constraints may enter completion;
- one-object existence does not imply solution-family exhaustion or a global
  quotient; and
- exact content-bound results may be reused while a fresh independent replay
  remains required at its actual assurance gate.

[ADR 0002](../decisions/0002-candidate-search.md) also requires
cheapest-exact-first checking and an inclusion-only proposal archive.  The
current planning registry separates claim lanes, but it does not yet compile a
machine-enforced predicate-cost DAG or a lossless solver-to-verifier proposal
bundle.

The defect is therefore an implementation and interface gap, not evidence
that exactness or the stronger completeness mechanisms should be weakened.

## Current execution evidence

### 1. The local mathematical checker is not the all-solutions enumerator

`Verify.verify_fusion_category`, the braided child checker, and the local
successor N/F/R proposition validators check supplied complete coordinates.
The all-F and all-R routes live in solver, child-atlas, completeness, and
quotient machinery.  Canonical subject resolution may enumerate gauge or
`Aut(N)` images, but those are presentations in one exact category orbit, not
new categories.

The term *verifier* is nevertheless overloaded in documentation and campaign
surfaces to include:

- one-presentation local validity;
- completion from partial data;
- exact orbit identity;
- solution-family coverage;
- global equivalence quotienting; and
- independent result replay.

These are distinct propositions and require distinct execution endpoints even
when they share an exact-algebra library.

### 2. The current successor vertical repeats one category many times

`prototype/atlas_support_admission_v2_test.py` validates one A1 level-1 N/F/R
presentation.  Its claims explicitly state that solution-family exhaustion,
global braiding enumeration, and category-census completeness were not
computed.

A static trace of the current positive path plus its schema-valid state and
assembly mutations gives approximately:

- thirteen executions of the same F native replay;
- thirteen executions of the same R native replay; and
- seventeen executions of the same based-ring E3 replay.

Nine top-level calls are explicitly wrapped by
`_counted_mixed_manifest`; each wrapper correctly proves that its own private
transaction uses E3 once.  The test then starts several independent private
transactions for support, manifest, claim, state, and assembly mint/validation.
Public state and assembly calls therefore cannot reuse the identical proof DAG
validated by the preceding layer.

An observed baseline run remained CPU-active beyond ten hours, with a peak
physical footprint of approximately 14.4 GiB and a later stable footprint of
approximately 12.1 GiB, with no scientific failure output at the observation
point.  Process sampling during a no-Julia interval showed
substantial Python string joining, dictionary traversal, copying, and hashing,
consistent with repeated canonical-envelope traversal.  This performance
observation is diagnostic, not a timeout, memory threshold, or scientific
verdict.

### 3. Pre-adapter solver output was retained inconsistently

The ordinary fixed-N census path in `prototype/jl/ring_runner.jl` emits every
materialized F table, checks each one, solves R for each verified F parent, and
emits every R child.  `prototype/kb_ingest.py` then writes verified raw
presentations into the historical debug KB.  ADR 0016 correctly labels those
rows pre-dedup slice candidates rather than final exactly-once category rows.

At the audit snapshot, two important routes behaved differently:

- `prototype/jl/first_positive_runner.jl` stated that the exact solver may
  materialize more than one table but deliberately exposes only the first
  verifier-positive presentation.  Remaining siblings live only in a
  temporary directory and are deleted.
- the NOCAT counterexample path in `prototype/jl/ring_runner.jl` returned after
  the first exact-positive F table, because one witness completely refutes the
  NOCAT proposition.  Solver siblings that were already materialized are not
  emitted through a common proposal bundle.

Stopping the blocking claim at the first witness is logically correct.
Discarding other already materialized complete presentations is not necessary
for that logic and harms discovery throughput.  The candidate adapters now
retain every complete member of each normally returned batch before verifier
inspection; arbitrary interruption between in-memory materialization and the
durable batch boundary remains open.  Conversely, writing every raw
presentation as a debug object without completing the exact orbit quotient
still does not satisfy product uniqueness.

### 4. The final product behavior is not yet implemented

The successor Atlas path has no writer or product authority.  The current
system therefore has both of the following transitional behaviors:

- some routes retain multiple presentations of the same category in the debug
  KB; and
- some routes discard additional solver-produced presentations before they
  reach a common candidate archive.

The final exactly-once product writer cannot be built safely on either
behavior.

### 5. The ordinary N-only runner executes a census even when its strict flags are off

The local checker in `prototype/jl/src/Verify.jl` has no solver dependency and
does not enumerate alternate solutions.  The adverse coupling is one level
higher in `prototype/jl/ring_runner.jl`.  After solving N-only input it
currently computes the main-slice R4 certificate, the F `Aut(N)`-by-gauge
quotient, every per-parent hexagon completeness certificate, and the global
joint F/R quotient.  The `AUTOTQFT_GLOBAL_F_COVERAGE`,
`AUTOTQFT_GLOBAL_F_COMPLETENESS`, and
`AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS` switches mostly determine which of
those already-computed results must close before the final status is `OK`;
they are not a complete execution-lane selector.

That behavior is scientifically appropriate for the legacy finite-census
runner, but it is the wrong default topology for high-throughput discovery.
The repair is not to weaken or delete its completeness mathematics.  Preserve
that runner as the explicit census lane, and provide a distinct proposal plus
closed-object-verification lane in which C8 family exhaustion is never
scheduled unless requested.  C7 exact equivalence is scheduled only for the
surviving pair or frozen family whose identity/uniqueness claim needs it.  A
later C8 census may consume the already-issued object receipts rather than
rerunning their local N/F/R algebra.

Gauge or relabelling presentations deterministically constructed while
replaying one exact orbit are equivalence-certificate members, not new
categories and not silently discarded solver discoveries.  Conversely, every
new complete F or F/R solution selected by an algebraic solve is solver output
and must enter the inclusion-only proposal archive before checking.  This
distinction determines where derived presentations are retained and prevents
either overcounting one category or losing an inequivalent sibling.

## Scientific distinctions the new interface must preserve

| Computed object | Required disposition |
|---|---|
| Byte-identical presentation emitted by several routes | one proposal identity plus every origin edge |
| Gauge/relabel presentations proved to lie in one released exact orbit | retained presentation members and evidence, one category-canon row |
| Exact inequivalent F or joint F/R completions | separate verified category candidates |
| Complete presentation not yet checked | durable proposal with `NOT_YET_VERIFIED`, no verdict |
| Invalid supplied presentation | retained scoped refutation and counterexample |
| Raw algebraic point pruned before complete-presentation materialization | exact aggregate disposition; a census prune requires replayable proof |
| External-data-derived completion | validation annex only; never blind-product input |
| Source-blind solver or constructor output | product-eligible only after ordinary verification, equivalence, admission, and writer gates |

No fingerprint, source label, solver index, or raw slice position may merge
categories.  No exact equivalence certificate may erase the member
presentations or their origins.

## Root causes

1. **Authority was confused with process topology.**  One verifier semantics
   became one overloaded complete-and-verify execution surface.
2. **Every public wrapper defends itself by replaying its full ancestry.**
   This is safe in isolation but multiplicative under composition.
3. **The replay transaction is too narrow.**  Current caches are private to
   one outer call and do not cover the whole frozen scientific transaction.
4. **Physical DAG interning happens too late.**  Final bundles deduplicate
   physical nodes, while intermediate logical envelopes can still be copied,
   canonicalized, schema-checked, and hashed repeatedly.
5. **First-positive claim control was coupled to output retention.**  Stopping
   the blocking claim also stopped durable sibling accounting even when the
   solver had already materialized the siblings.
6. **Presentation storage and category identity are still transitional.**
   The debug KB records solver slices; the successor category canon and writer
   are not active.
7. **Cheap-exact-first is prose, not a complete runtime contract.**  Claim
   planning selects lanes but does not yet bind predicate prerequisites,
   fail-fast order, or the rule that state/writer mutations never invoke
   category algebra.

## Candidate implementation progress after the audit

The first-positive and NOCAT normal-return sibling-loss defects are closed at
candidate-adapter scope as recorded in ADR 0039.  A further nonserializable
`atlas_validation_session.py` candidate now owns one exact admission-v3 replay
transaction and one fixed operational execution binding.  Within that single
transaction it may:

- mint and validate typed claim dependency manifests and claim receipts;
- reuse one fully validated manifest only after complete identity equality;
- deterministically construct one baseline state and one assembly for each
  exact parent binding; and
- compare later state/assembly inputs against those exact cached results.

Local state and assembly schema, identity, authority, and parent-edge checks
run before dependency replay.  Manifest cache hits recheck the exact external
evidence-package bytes, and one private transaction is forbidden from crossing
operational execution contexts.  State and assembly consume the validated
manifest and invoke no F, R, pentagon, hexagon, ideal, or equivalence solver.
The standalone public functions still create fresh transactions, so they
remain differential and fresh-replay oracles.  A second session is mandatory
for an independent or release replay; repeating one session never counts as
independent evidence.

The proposal receipt API now has separate builders for a primary closed
object, fresh independent object replay, assurance composition, set
certificate, exact-equivalence certificate, and state accounting.  The former
arbitrary role/scope builder is private.  Mechanical controls require a fresh
process for independent evidence, exactly two validated parents for one pair,
at least one validated presentation parent for a nonempty family or global
quotient, and both C7 relation replay and C8 set closure for a global quotient.
The focused adversarial contract suite passes these positive and negative
boundaries.  The Julia scalar checker now also exposes a loaded
`verify_closed_scalar_object` ladder.  It parses one exact presentation once,
runs its fusion predicate once, runs its applicable braided predicate once,
and derives classification only from that proved lower rung.  The A1
independent replay consumes this full ladder.  Consumers that need less now
request less: the F identity kernel runs only the fusion ladder; R identity,
ordinary A1 spine, and scalar-refinement parent consumers run only the
fusion-plus-braided ladder and do not pay for classification.  These paths
receive exact loaded tables only through process-local proof-state objects,
which cannot be persisted as a receipt or counted as independent evidence.
The old standalone rung functions remain fresh/differential oracles.  The
matrix braided wrapper likewise parses once and consumes its already checked
pentagon result.

The context-bound F/R resolver now proves the local closed presentation before
reconstructing its admitted C7 equivalence context.  The scalar F, scalar R,
and context-bound identity kernels parse and rebuild their exact coordinates
once.  The legacy exact pair-equivalence mode likewise loads each scalar
endpoint once and remains a standalone fresh oracle.  A separate proved-
parent mode now consumes an exact canonical pair from a supplied frozen family
whose two complete byte strings each bind a positive one-object receipt.  It
does not replay either endpoint's closed-object proposition; it executes and
receipts only the C7 exact relabel/gauge decision.  The family explicitly has
no solution-domain, coverage, quotient, identity, admission, or writer
semantics.  No equivalence test, orbit member, or deterministic relabeling is
reclassified as a solver proposal.

A typed primary object executor now emits the parent receipts used by that
boundary.  It accepts complete `spec@v3` only, routes explicitly between the
scalar and genuine-multiplicity checkers, parses once, and evaluates fusion
plus only the requested braided child.  Exact positive controls pass for
scalar braided Z3 and matrix `Rep(A4)` with multiplicity two.  The composed Z3
  parent-receipt C7 control reaches the same exact equivalence result with a
  C0/C7 receipt and no C8 or writer authority.  Parent admission and independent
  mathematical replay remain separate open gates.

The first profile-specific C8 endpoint is now implemented for a declared
finite scalar-F solution domain.  A no-verdict input capability binds the
exact enumeration request and all of its input/domain bytes, the lossless
proposal bundle, every terminal object receipt, the exactly proved positive
family, and the untrusted coverage candidate.  A fresh content-bound Julia
process then replays either the rank-one theorem, the witnessed main slice plus
the exact pivot-zero cover, or the complete full-ideal child atlas.  It consumes
parent object judgments and does not repeat local category validity.

The positive scalar-F profile requires every counted algebraic point to have a
positive fusion-category receipt.  It rejects ambiguous witness JSON and
reconstructs the exact main-slice pivot set, so repeated evidence for one
stratum cannot stand in for a missing stratum.  Rank one, Fibonacci main-slice,
and `Vec(Z_2)` full-atlas controls pass.  This receipts only declared-family C8
coverage.  It is not an independent implementation and performs no pairwise
C7, global `Aut(N)`-by-gauge quotient, category identity, admission, writer, or
product operation.

The corresponding scalar-F global quotient is now a different executor.  It
consumes the same exact family plus the positive C8 receipt and replays the
complete support-restricted character-lattice gauge classes, exhaustive
`Aut(N)` action, every class-action membership edge, and the induced orbit
partition.  This is one family-level C7 computation, not all-pairs repetition
of the one-object or pair endpoint.  Its C0/C7/C8 receipt lists all object
receipts and the C8 receipt as parents while recomputing neither.  Rank-one and
`Vec(Z_2)` controls pass; a false but structurally well-formed membership stays
non-positive.  Every raw presentation remains in the quotient evidence, and
no category-canon identity or product row is minted.

The analogous scalar-R dependency chain is now separated as well.  A proved F
parent feeds a child verifier that checks only exact parent binding plus the C5
braided predicate.  Per-parent R C8 has distinct positive-family and exact
empty-locus routes; a solver-side empty vector cannot prove the latter.  One
global joint F/R quotient consumes every proved pair, and a final receipt-only
endpoint requires exactly one positive-or-empty terminal for every supplied F
parent.  The rank-one positive and `Vec(S_3)` empty controls reject duplicate
terminal assignment, and the complete `Vec(Z_2)` vertical retains every raw
pair and exact quotient membership without repeating object validity.

Ordinary scalar category coordinates and A1 symmetry coordinates now also
enter one common no-authority proposal boundary.  The category adapter freezes
the entire normally returned F or R batch before object checking; the R stage
requires a positive F-parent capability.  The A1 adapter retains its exact
parameter, formula ruleset, primary constructor output, and complete N/F/R
proposal, then uses the ordinary closed-object verifier.  A rank-one complete
F table has zero stored nonunit coordinates, so its typed parent receipt—not a
nonempty-dictionary heuristic—selects the R route.  The representative
parent-plus-child differential preserves the standalone verdict and reduces
the plan from two C4 evaluations to one.  Neither lane thereby gains a finite
family, novelty, category-identity, admission, writer, or product claim.

Focused scalar, matrix, refinement, and candidate-equivalence/novelty
differentials pass, including exact relabeling, exact distinctness, N-only
necessary-invariant exclusion, same-ring incomplete input, and matrix
fail-closed controls.  The legacy F and R semantic-subject suites pass all
mathematical identity, gauge, relabeling, rank-one, and invalid-input controls
before correctly failing at their stale content-bound component registries.
  Registry remint and the corresponding full frozen-source rerun remain
  required.  Typed primary object receipts, parent-consuming pair C7, and
  scalar-F frozen-set C8 coverage/quotient, scalar-R positive/empty C8, joint
  F/R quotient, terminal F-parent accounting, and the common category/A1
  proposal vertical are now candidate-tested.  Matrix-family set claims,
  admitted dependency resolution, frozen legacy differentials, and immutable
  release review remain pending.

The physical envelope codec now uses the already differential-tested streaming
canonical identity mint/validator at the bundle root.  Successor assembly also
compares the reconstructed manifest through an exact canonical stream rather
than materializing two recursively expanded byte strings, and its local-path
test visits each distinct in-memory container once.  These changes alter
neither the logical expanded bytes nor any content address.  The complete
bundle codec regression and the Julia closed-object differential pass.  The
complete frozen legacy MC-4 state/assembly differential also reproduces the
claim-state, conflict, assembly, release-scope, and no-write writer-proposal
digests exactly; its roughly 956 MB peak RSS and 580.56-second wall time are
diagnostic observations only.  The
RuntimeContract candidate must be reminted after the old baseline stops,
because its exact validator/blob bindings correctly reject the changed source
tree.  Until that remint and the real A1 N/F/R differential pass, the session
is implementation-in-progress and grants no scientific or release authority.

The audit also observed multi-minute cold-process import of the layered
identity registries.  That is a real orchestration/registry-validation
topology cost, not category algebra and not a scientific cutoff.  It remains a
separate measured optimization target; no static registry validation may be
removed, and any process-local reuse must continue to reread and compare the
bound source bytes.

## Accepted execution boundary

The accepted design is recorded in ADR 0039.  Its core boundary is:

- a **solver/constructor** selects unknown coordinates and emits zero or more
  untrusted complete proposals plus optional proof candidates; it has no
  verdict, identity-merge, admission, or writer authority;
- a **single-object verifier** evaluates one closed proposition on one frozen
  presentation and may compute deterministic consequences, but never selects
  missing coordinates or launches unrelated search;
- a **set/equivalence certifier** checks an explicit frozen family,
  completeness certificate, emptiness certificate, or quotient exactly once
  at the corresponding set-level gate;
- **state, assembly, and writer** consume content-bound receipts and exact
  dependency closure and do not solve or reverify category equations; and
- independent implementations remain independent receipts.  Transactional
  reuse never turns repeated execution of the same implementation into a
  second evidence path.

## Cheap-exact-first predicate order

The successor planner must encode the following monotone dependency order.
The labels are execution classes, not budgets or scientific cutoffs.

1. `C0_contract_bytes`: duplicate-key rejection, exact syntax, schema,
   coordinate indexing, and parent identity.
2. `C1_based_ring`: exact integer fusion-ring axioms.
3. `C2_exact_necessary_invariants`: applicable theorem-level inexpensive
   obstructions and invariants.
4. `C3_local_blocks`: completeness, dimensions, invertibility, strict-unit
   reconstruction, and rigidity.
5. `C4_global_coherence`: pentagon.
6. `C5_child_profile`: hexagons and only the selected refinement/profile
   descendants.
7. `C6_independent_replay`: only after the primary proposition reaches the
   outcome requiring that assurance path.
8. `C7_identity_equivalence`: exact byte equality and proved invariants first;
   expensive exact equivalence only for surviving close pairs.
9. `C8_set_claims`: completeness, finite cover, and global quotient barriers.
10. `C9_state_release`: events, conflicts, current views, item accounting, and
    guarded writing, with no category algebra.

Every early scientific stop must have an exact scoped proof or counterexample.
Heuristics may order proposals but cannot prune a census, support a negative,
or create a terminal category disposition.

## Implementation and regression obligations

Before another large successor vertical becomes an acceptance gate:

1. freeze proposal-only solver request, proposal-bundle, and verification
   receipt contracts;
2. require every already materialized complete presentation to be accounted
   exactly once at the solver/verifier boundary;
3. distinguish true early-stop generation from post-materialization sibling
   deletion;
4. retain a complete inclusion-only proposal archive without granting it
   product authority;
5. introduce one high-level validation session keyed by complete artifact,
   proposition, runtime, component closure, and independent implementation;
6. make local high-level mutations fail before expensive dependency replay;
7. preserve one fresh-process replay per required independent/release gate;
8. retain every existing full-ideal, emptiness, coverage, and quotient route
   behind its explicit query and claim kind;
9. differential-test unchanged verdicts, exact identities, solution sets, and
   legacy bytes on small scalar, noncommutative, exact-root, and multiplicity
   controls; and
10. measure calls by unique proposition and independent implementation rather
    than by wrapper count.

The first contract slice remains proposal-only.  Existing production and
debug paths do not acquire successor authority until a later frozen
implementation audit and human immutable-rule release.
