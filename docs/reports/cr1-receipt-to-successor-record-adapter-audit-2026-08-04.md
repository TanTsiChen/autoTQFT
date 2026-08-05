# CR-1 receipt-to-successor-record adapter audit — 2026-08-04

## Scope and result

This audit fixes the first normalized-record boundary downstream of the
runtime-bound CR-1 archive.  It asks which proposition may be transported from
an exact `scientific-verification-receipt@v1-candidate` into the successor
Atlas record graph without rerunning category algebra or silently granting
subject, equivalence, admission, current-view, writer, or product authority.

The permitted output is one typed **presentation-evidence adapter record** per
selected profile level.  It binds an unchanged CR-1 receipt, its exact
`spec@v3` subject, and deterministic complete `N/F/R` logical-coordinate
projections.  It preserves the receipt's one-closed-presentation proposition
and nothing stronger.

A CR-1 receipt must not directly mint an `N`, `F`, or `R` successor claim.
The current claim records assert canonical semantic subjects.  The receipt
does not prove based-ring canonicalization, scalar orbit identity, exact
category-canon membership, or any set-level quotient.  Those remain separate
support and C7 dependencies.

This is a proposal-only implementation decision.  It changes no released
registry, scientific admission rule, state, writer, database, or product.

## Existing propositions and the missing join

The relevant existing layers are deliberately noninterchangeable:

1. `solver_verifier_contract.py` records one frozen presentation verdict.  A
   positive fusion receipt includes exact based-ring, completeness,
   invertibility, rigidity, and pentagon checks inside its fusion predicate.
   A positive braided receipt additionally includes the requested hexagon
   predicate.  The receipt has no equivalence or admission authority.
2. `atlas_support_record_v1.py` resolves a canonical based-ring subject from
   independently validated `N` support and canonicalization evidence.  That
   proposition is not present in a CR-1 receipt.
3. `atlas_fr_context_subject.py` computes one scalar `F` or joint `F/R` orbit
   identity under the complete admitted based-ring context.  This is a C7
   semantic-subject proposition, not local validity.
4. `atlas_support_record_v2.py` binds that resolved subject and the exact
   context dependencies.  Its current builder freshly replays the local
   proposition and the context-bound orbit component.
5. `atlas_successor_claim_v1.py` can then assert `N`, `F`, and `R` predicates
   over those resolved subjects.  The `F` claim requires the exact `N` claim;
   the `R` claim requires the exact `F` claim.

CR-1 closes durable receipt persistence and independent archive replay.  The
missing join is a typed record proving that an unchanged receipt applies to
the exact logical coordinate presentation later consumed by the subject and
claim layers.  Rebuilding the old validity proposition by rerunning the same
category algebra would not establish that join; it would merely produce a
second same-implementation result beside the receipt.

## Real route shapes

The two frozen CR-1 routes have different receipt graphs and must retain that
difference.

### Ordinary scalar category route

The route contains:

- one primary `fusion-category-validity@v1` receipt over complete `N/F`; and
- one dependent `braided-fusion-category-validity@v1` receipt over complete
  `N/F/R`, naming the fusion receipt as its proved parent.

The adapter emits one `F` presentation-evidence record from the first receipt
and one `R` presentation-evidence record from the second.  The `R` record
depends on the exact `F` adapter record and retains the source receipt parent.

### A1 symmetry route

The route contains one primary
`braided-fusion-category-validity@v1` receipt whose predicate plan proves both
fusion coherence and braided coherence for one complete `N/F/R`
presentation.

The adapter emits distinct `F` and `R` presentation-evidence records backed by
the same unchanged receipt.  The `R` record still depends on the `F` adapter
record.  Sharing a receipt does not collapse the two scientific predicate
levels or remove the `R -> F` dependency.

## Accepted adapter record

Each candidate record binds all of the following:

- the exact CR-1 closure manifest identity and sole receipt-assembly root;
- the exact receipt reference and complete receipt document;
- the source role and route selected by the receipt state;
- the exact source presentation reference and canonical `spec@v3` bytes;
- the exact predicate-plan and trace entries that establish the selected
  `F` or `R` projection;
- complete deterministic logical-coordinate identities:
  - `N` for both levels,
  - `F` for both levels, and
  - `R` only for the `R` level;
- the exact parent adapter record for `R`;
- source-receipt parent accounting without inventing a parent where the A1
  combined receipt has none; and
- explicit false values for every stronger authority and quantifier.

The `spec@v3` transport may derive only uniquely determined coordinates.  In
particular, the simple dual labels are derived from the exact unit-pairing in
the supplied fusion tensor, and compact strict-unit `F/R` entries are
mechanically reconstructed under the already registered artifact contracts.
The adapter does not check associativity, pentagon, hexagon, or an orbit
relation; it verifies that the receipt already proved the applicable
predicate and that the deterministic logical projection is exact.

No separate `N` adapter record is minted.  Complete logical `N` is retained in
both records, while canonical based-ring validity, canonicalization, and
subject resolution remain owned by the existing `N` support path.  This loses
no coordinate data and prevents a local presentation receipt from masquerading
as canonical based-ring identity evidence.

The record's proposition is:

> this exact positive one-presentation receipt proves the selected local
> profile for this exact complete logical coordinate presentation.

It is not:

- a canonical based-ring subject;
- an `F` or joint `F/R` semantic orbit identity;
- a category-canon identity or equivalence membership;
- a solution-family, quotient, census, or novelty result;
- an admission receipt or current scientific claim; or
- a product row or writer instruction.

## Downstream use

The later successor path must consume this record as presentation-level
validity evidence while retaining separate dependencies for:

1. canonical based-ring support and its admitted equivalence context;
2. the claim-selected C7 scalar or matrix subject/equivalence component;
3. normalized successor claim assurance and released admission;
4. event, availability, policy, conflict, and current-view folds;
5. exact release scope and category-canon membership; and
6. the single common guarded writer.

The existing v1/v2 support, claim, admission, state, and assembly mechanisms
remain the only downstream stack.  A later successor version may teach their
validators to consume the new receipt-backed support profile, but it must not
copy those mechanisms or weaken their mathematical inputs.

## Required fail-closed evidence

The candidate implementation must reject at least:

- a raw receipt or archive root presented without a resolved CR-1 closure;
- a receipt absent from the exact receipt-state/assembly route;
- a non-positive, incomplete, unsupported, interrupted, resource-stopped, or
  implementation-failure receipt;
- a changed receipt body, subject bytes, artifact reference, runtime binding,
  implementation binding, component closure, predicate plan, trace, or parent
  receipt identity;
- a profile, role, or route substitution;
- an `F` projection without a proved fusion predicate;
- an `R` projection without a proved braided predicate;
- an `R` record whose `F` record has different `N/F` logical coordinates;
- omission, duplication, or reordering that changes the route's complete
  adapter-record accounting;
- coalescence based only on equal bytes when artifact identities or source
  roles differ;
- a malformed, noncanonical, duplicate-key, floating-point, unrecognised, or
  incomplete `spec@v3` subject;
- a non-unique unit pairing when deriving dual labels;
- any category-algebra, equivalence, admission, state, assembly, or writer
  callback; and
- any true scientific, equivalence, category-identity, admission,
  current-view, release, writer, or product authority flag.

Positive controls must cover both the ordinary scalar two-receipt route and
the A1 combined-receipt route.  Their logical `N/F/R` projections must agree
exactly whenever the underlying presentations agree, while their source
receipt graph and route provenance remain distinct.

## Science-first audit

- **Correctness:** the adapter transports only predicates present in the
  exact positive receipt and never substitutes persistence for scientific
  admission or local validity for semantic identity.
- **Accuracy:** the route, receipt graph, exact subject bytes, predicate
  subset, logical coordinates, and every authority boundary are represented
  explicitly.
- **Completeness:** every selected route receipt and every emitted `F/R`
  projection has one typed disposition; the combined A1 receipt yields both
  required levels without pretending they are one claim.
- **Rigor:** all joins are content-bound and replayable; malformed or
  unsupported cases fail closed; no operational resource observation changes
  the proposition.

Avoiding redundant category-algebra replay is a consequence of consuming a
stronger existing receipt correctly, not a relaxation of verification.  If
the receipt binding or deterministic projection cannot be established
exactly, the adapter remains unresolved or rejects the input; it never falls
back to a weaker claim.

## Candidate implementation evidence

The candidate implementation is now present in
`prototype/solver_verifier_cr1_successor_adapter.py`.  Its v14 identity overlay
adds exactly one disjoint `VRA` presentation-evidence profile over the
immutable v13 base.  The candidate registry has semantic SHA-256
`cae33f1fa7d7ef61ac488de38608e82a73c5b3a42ecdc283f44d3fb963946e03`
and retains explicit blockers for component release, downstream claim
consumption, assurance, and admission.

One process-local, nonserializable adapter session validates the effective
RuntimeContract/component source root once, then validates each distinct
resolved CR-1 closure instance once and caches its deterministic two-record
expectation.  Reuse is allowed only for the same immutable resolved instance.
A second instance with the same manifest address replays every adapter-relevant
byte and transport join before equality is accepted; an equal address with an
unequal exact body is rejected.  Opening a new session repeats the runtime
binding, so transaction-local reuse cannot be represented as independent or
release evidence.  This removes no mathematical predicate and stores no
product state.

Focused controls pass for both frozen route shapes.  They establish:

- scalar fusion-parent and braided-child receipts produce exact `F -> R`
  records with the source receipt parent retained;
- one A1 braided receipt produces distinct `F -> R` records without inventing
  a receipt parent;
- complete logical `N/F` parents agree exactly across each transition and the
  `R` record binds complete logical `R` coordinates;
- receipt, predicate, coordinate, route, dependency, record-order, and
  authority mutations fail closed; and
- fatal category-algebra and validity-proposition constructors are never
  called by adaptation.

These controls run inside the existing CR-1 runtime vertical so the expensive
RuntimeContract source profile is not reconstructed in a second pre-push
process for the same mathematical objects.  This is same-transaction exact
reuse, not reduced assurance.

The candidate closes only receipt-to-presentation-evidence transport.  The
next scientific join remains separate: canonical based-ring support,
claim-selected C7 subject/equivalence evidence, receipt-backed successor claim
assurance and admission, category-canon membership, current-view folds, common
assembly, released scope, and the guarded writer all remain open.
