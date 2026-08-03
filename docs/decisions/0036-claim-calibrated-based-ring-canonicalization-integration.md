# 0036 — Claim-calibrated based-ring canonicalization integration

**Status:** accepted human scientific-design decision, 2026-07-31;
proposal-only successor implementation, immutable rule release, migration,
writer admission, and product activation deferred

**Decision handle:** `SYM-CAN-I1`

**Builds on:**
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0024](0024-claim-calibrated-verification-lanes.md),
[ADR 0034](0034-exact-primary-artifact-envelopes-and-validator-boundaries.md),
and [ADR 0035](0035-lrat-evidence-for-scalable-based-ring-canonicalization.md)

## Context

ADR 0035 qualified an exact LRAT route for the unchanged
`unit-duality-layout-lexmin@v1` based-ring identity.  The existing product-shaped
prototype still performs factorial work in more than one place: based-ring
identity construction exhausts every duality-compatible relabeling, and the
Julia `F/R` equivalence context separately enumerates every fusion-rule
automorphism.  The current N validity proposition also embeds exhaustive
subject minting inside the validity record, so an otherwise light exact
based-ring check cannot be joined to high-rank certificate evidence without
first repeating the factorial path.

The initial integration proposal correctly separated validity from
canonicalization, but it coupled two stronger downstream products -- a legacy
coordinate pullback and a materialized complete `Aut(N)` action -- to every
N-level subject.  It also described exactly two methods as the interface and
prohibited all automatic selection, conflating an exact mathematical result
with the replaceable algorithm that establishes it.  The human science-first
audit accepted the exact evidence boundary but required a claim-calibrated
authority graph and a transparent route-neutral execution contract.

## Decision

### D1 — Three authority records remain separate

The successor has three separately content-bound scientific records:

1. **N-validity admission** proves whether one complete logical N presentation
   satisfies the selected based-ring profile.  It contains no semantic subject
   and no canonicalization premise.
2. **Canonical-identity admission** proves the unchanged canonical based-ring
   payload for that complete logical presentation.  Because
   `based-ring-canonical-key@v1` contains the exact automorphism order, this
   admission must establish that order as well as the canonical tensor.  It
   does not make a materialized automorphism action or an operational pullback
   part of mathematical based-ring identity.
3. **Based-ring equivalence context** binds a versioned canonical-to-source
   pullback and the complete canonical fusion-rule automorphism action needed
   by later `F/R` and refinement equivalence computations.

A based-ring subject is resolved from a positive matching N-validity admission
and canonical-identity admission.  The equivalence context is not a premise of
that lower N-level subject.  A consumer claiming an `F/R` quotient or a higher
equivalence result must additionally require the matching equivalence context.

One complete-minimizer evidence bundle may derive all three records in one
pass.  Separating their authority does not discard, truncate, or recompute the
evidence.

### D2 — The normalized result is method-neutral and extensible

The scientific result contract is independent of the algorithm used to
establish it.  The first implementation has two exact methods:

- the retained legacy exhaustive relabeling method; and
- an admitted ADR-0035 LRAT-certificate method.

These are the current registered methods, not a permanent assertion that only
two exact methods may exist.  A future direct-isomorphism reuse method,
canonical-labeling algorithm, compact exact group representation, or formal
proof route requires its own reviewed method profile and evidence bridge, but
does not change based-ring identity merely because the mechanism changes.

Every completed method returns the same normalized canonical-identity fields.
Where requested, it also returns the same versioned equivalence context.  If
two completed exact methods disagree on any common normalized field, the write
is blocked and an integrity incident is opened.

### D3 — Route requirements and operational selection are distinct

An execution request declares one of three modes:

- `required_route`: one named method must establish the result; another method
  cannot make that route-specific claim pass;
- `any_released_exact_route`: a deterministic kernel may select or try any
  eligible released exact method, but the result records every attempt and the
  actual successful method; or
- `differential_routes`: every named method must complete and their normalized
  outputs must agree exactly.

No rank, level, coefficient, proof-size, time, or memory value enters the
scientific identity or verdict.  A planner may use telemetry to order exact
methods, but that operational choice is persisted and has no theorem meaning.
A fallback is forbidden only when it is silent, when it claims that a failed
required method passed, or when it narrows the proposition.  An explicitly
route-agnostic request may succeed through another exact method while retaining
the earlier operational failure as a non-verdict attempt record.

### D4 — Search proposals and admission certification are different stages

An untrusted SAT model, heuristic canonical label, fingerprint, or AI proposal
may prioritize work, suggest a pullback, or nominate likely duplicates.  It may
not mint an identity, delete a candidate, coalesce two search branches, or
support a completeness or novelty claim.

Heavy independent proof replay belongs at the exact promotion, deduplication,
equivalence, or release gate selected by the claim.  It need not run inside
every transient candidate-generation step.  A complete logical-presentation,
ruleset, evidence, and validator-component binding may be replayed once and
reused by downstream consumers.  Reuse is exact memoization of an admitted
record, not trust in a proposer or a digest alone.

The preferred symmetry-lane schedule is therefore:

1. replay complete N validity early;
2. permit untrusted canonical proposals and independent higher-coordinate
   solving to proceed without scientific authority; and
3. require exact canonical-identity admission before subject promotion, and
   the complete equivalence context before an `F/R` quotient or corresponding
   categorical identity is admitted.

### D5 — Legacy primary and complete `Aut(N)` remain versioned context

For the current compatibility profile, the operational pullback uses
`legacy-exhaustive-primary@v1`, reconstructed from the complete minimizer set
under the existing exhaustive loop order.  A solver-selected model, proof-local
primary, or lexicographically smallest mapping cannot replace it.  The selector
is coordinate context, not mathematical based-ring identity.

For a chosen canonical-to-source primary `p` and every complete minimizer `q`,
the canonical fusion-rule automorphism is `p^-1 composed with q`.  The current
context serializes the complete canonical sorted permutation set and directly
checks unit preservation, the full tensor, identity, closure, and inverses.
The completeness bridge is the bijection between all minimizers and all
canonical fusion-rule automorphisms, not the finite regression corpus.

Explicitly, let `p` and `q` map canonical labels to source labels and suppose
both realize the same canonical tensor `C`, so
`C(i,j,k) = N(p(i),p(j),p(k)) = N(q(i),q(j),q(k))`.  Then
`sigma = p^-1 composed with q` satisfies
`C(sigma(i),sigma(j),sigma(k)) = C(i,j,k)` and is a canonical fusion-rule
automorphism.  Conversely, every canonical automorphism `sigma` gives the
minimizer `q = p composed with sigma`.  These maps are inverse.  Therefore a
proved-complete minimizer set yields the complete action and exact order; the
claim does not rest on the 115-ring differential corpus.

An automorphism cardinality alone is insufficient for `F/R` quotienting.  A
future lossless generator-and-relations or other compact complete group
representation is allowed only under a successor profile with an independently
replayed completeness bridge.  Resource pressure never licenses a partial
group action.

### D6 — Full logical N binding is mandatory

Dense, sparse, and sparse-row-reordered physical artifacts may decode to the
same complete logical N presentation.  A changed basis-label order remains a
different logical presentation until an exact equivalence establishes the same
subject.  Canonicalization evidence reconstructs the complete registered
logical N envelope, derives duality from the tensor, requires equality with the
explicit logical duality, and compares the complete collision-safe identity.

A proof digest, sparse row list, canonical payload, or source hash alone cannot
join validity to canonicalization.  Evidence hashes are addresses and
provenance; they are not mathematical based-ring identities.

### D7 — Failures remain typed non-verdicts

Malformed, stale, mismatched, or invalid evidence rejects that evidence.  A
directly checked smaller relabeling refutes a minimality claim, and a directly
checked omitted minimizer refutes a complete-minimizer claim.  Missing tools or
blobs, interruption, implementation failure, time, memory, and proof-size
exhaustion remain `UNRESOLVED` or `RESOURCE_LIMIT`; they do not refute the N
presentation, category, or another exact method.

A valid canonicalization result for an invalid N presentation may be retained,
but the subject join mints nothing.  Based-ring equality continues to merge
only the based-ring subject and grants no `F/R`, pivotal, balanced, ribbon,
modular, compatible-unitary, categorifiability, novelty, or census claim.

### D8 — Acceptance does not activate the product

This decision authorizes a proposal-only successor implementation and its
differential qualification.  It does not reinterpret the existing combined N
proposition, change `based-ring-canonical-key@v1`, release a component or
identity registry, admit an ADR-0035 certificate, migrate historical records,
or change a product entrypoint.

A later immutable-rule review must examine the implemented schemas, component
bindings, artifact persistence, independent replay, migration, source
firewalls, writer behavior, and complete affected regressions before product
activation.

## Proposal implementation evidence

The proposal successor is implemented in
`prototype/based_ring_canonicalization_integration.py`.  Its focused
adversarial tests exercise matching and mismatched N/admission joins, invalid
N, exact exhaustive replay, LRAT-development replay, required-route failure,
transparent route-agnostic fallback, differential disagreement, and complete
`Aut(N)` reconstruction.  The independent Julia normalizer is
`prototype/jl/src/BasedRingCanonicalIntegration.jl`.

The downstream compatibility check deliberately lives in the separate
proposal module
`prototype/jl/src/BasedRingCanonicalSpineAdapter.jl`.  The current
`prototype/jl/src/Spine.jl` product implementation is unchanged.  On the exact
Z3 control, the proposal adapter and current exhaustive path agree on the
legacy pullback, full automorphism action, F orbit identity, joint F/R orbit
identity, and both canonical-lattice-v2 identities.

These tests qualify proposal semantics, not admission authority.  Structural
validation of a content-addressed proposal envelope is not a proof replay and
must never be accepted as one.  A released admission writer must bind the
fresh independently replayed route result to an immutable released component.

The fresh large-witness proposal qualification now also passes.  From only the
persisted A1 level-30 rank-31 certificate and its four bound CNF/LRAT blobs, a
Python process with PySAT imports forbidden and native solver/checker paths
unavailable rebuilt complete N validity, replayed both LRAT propositions,
constructed the canonical admission and full equivalence context, and resolved
the unchanged based-ring subject.  An independent current Julia process rebuilt
the same CNFs and proof databases and replayed both propositions.  The two
paths agree exactly on canonical-payload SHA-256
`e54a570004ecd9d89be40666c4eca443c963c804a45e917c6767d5fe721c3efe`,
`legacy-exhaustive-primary@v1`, and both permutations in the complete order-two
canonical `Aut(N)` action.  The proposal context identity is
`EC2-sha256-c6b4b5ce13dd750fc5ea24991c625e81fb27254101683466aa8f9607cf674316`;
the lower subject is
`BR2-sha256-38b96a7e2cec37660f4b53fe5b1244072043d0600dbf8bda9a6906410943deb9`
and consumes no equivalence context.

Diagnostic measurements were 1,918,786 milliseconds inside the Python
integration path with 892,321,792 bytes maximum RSS, and 2,896.98 seconds of
Julia user CPU with 2,245,885,952 bytes maximum RSS; both processes reported
zero swaps.  The Julia wall clock included a host sleep and is deliberately
not used as a computation measurement.  These values are observations, never
scientific budgets or route thresholds.  This closes the proposal
large-witness integration check, not the component-bound release replay.  The
released package locator, validator/component registry, typed failure boundary,
guarded admission writer, migration, final replay under those exact bytes, and
product activation remain open gates.

## Science-first audit

- **Correctness:** N axioms, canonical identity, and downstream equivalence
  context are separate propositions; an invalid N or mismatched source cannot
  acquire a subject.
- **Accuracy:** complete logical coordinates, explicit and derived duality,
  canonical payload, versioned pullback, every automorphism, evidence bytes,
  and actual method are bound without adding proof identity to mathematical
  object identity.
- **Completeness:** no relabeling, minimizer, automorphism, rank, coefficient,
  or resource-dependent branch is silently omitted.  Search proposals carry no
  negative or deduplication authority.
- **Rigor:** exact routes remain independently replayed, disagreements fail
  closed, current finite differentials do not masquerade as a theorem, and a
  separate human release gate remains mandatory.

## Performance audit

The certificate method replaces an infeasible factorial relabeling sweep at
the selected rank-31 A1 point and reuses its complete minimizers rather than
performing a second factorial automorphism search.  Content-bound admission
amortizes multi-gigabyte proof replay across downstream consumers.  Claim
calibration keeps materialized `Aut(N)` and coordinate pullback out of an
N-only subject prerequisite while retaining them for every consumer that
actually needs the exact action.

The current LRAT size and explicit `O(|Aut(N)|)` minimizer representation remain
real scalability residuals.  They motivate replaceable exact methods and
lossless successor representations, never lower evidence, partial groups, or
hidden cutoffs.  This decision does not resolve high-rank complete `F/R`
coordinate representation or materialization.
