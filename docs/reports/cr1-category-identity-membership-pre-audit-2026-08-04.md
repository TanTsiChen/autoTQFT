# CR-1 category-identity membership pre-audit (2026-08-04)

## Decision status

This report closes an implementation-boundary audit under the already accepted
ADR 0016, ADR 0023, ADR 0036, and ADR 0039 rules.  It does not release an
equivalence profile, identity registry, validator component, current view, or
writer.  No new mathematical equivalence relation is introduced here.

## Scientific proposition

For a fully validated multiplicity-free scalar presentation admitted by the
62-profile CR-1 candidate-admission closure, establish the exact candidate
membership

```
admitted F presentation -> one complete F SP2 identity
admitted (F,R) presentation -> one complete R SP2 identity
```

under the claim-selected ruleset:

- `equivalence@v1` for an F category; or
- `equivalence@v1-joint-fr-gauge@2` for a braided F/R category.

The R membership must bind the complete exact F membership and the F identity
obtained by projecting the R identity.  The two F envelopes must compare
byte-for-byte through the collision-safe identity protocol.

Within this scalar skeletal scope, ADR 0016 identifies category equivalence
with the complete `Aut(N) semidirect-product Gauge` orbit.  The existing SP2
payload already contains the canonical based ring and the canonical complete
saturated character-lattice orbit signature minimized over the complete
`Aut(N)` action.  Therefore SP2 is the category-canon identity.  A second
category identifier would duplicate semantics and create an avoidable
possibility of disagreement.

The multiplicity-free classifier follows the complete character-lattice and
automorphism-orbit results already registered for the project.

<!-- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 -->
<!-- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 -->

## Existing evidence that may be consumed

The 62-profile candidate-admission closure already binds, without recomputing
category algebra:

1. complete logical N/F or N/F/R presentations;
2. positive primary C4/C5 presentation receipts;
3. a genuinely separate C6 validity replay;
4. the admitted canonical based-ring subject and complete equivalence context;
5. the exact scalar C7 semantic subject produced from that context; and
6. the exact F-to-R validation and admission parent chain.

The current native claim validator reconstructs and validates the complete
SP2 envelope from the resolved closure.  The next layer must consume that
closed evidence.  It must not rerun pentagon, hexagon, coordinate solving,
family enumeration, or the primary C7 kernel merely to restate the same
membership.

## Required new records

The minimal candidate layer has three scientific record kinds plus its fixed
runtime contract:

1. **Membership assurance.**  Bind the candidate-admission receipt, its native
   target validation, the exact semantic-subject artifact, the complete SP2
   identity envelope, the selected equivalence profile, and the exact F parent
   when the level is R.
2. **Membership receipt.**  State only that this admitted presentation is a
   candidate member of that exact identity class.  It is an edge, not a new
   category identity and not a product row.
3. **Closed membership manifest.**  Account for exactly F, or exactly F then R,
   preserving both memberships and the parent edge.  Equal category identities
   from multiple presentations must retain every distinct presentation
   membership and origin.
4. **Fixed source-bound runtime.**  Extend the immutable 62-profile registry
   without changing any predecessor descriptor.  Caller-selected parsers,
   validators, identity profiles, or equivalence rules are forbidden.

The normalized `spine-membership-edge@v1` mechanism remains the intended later
record-layer representation.  It cannot be used directly at this boundary:
its member endpoint requires a released canonical-identity validator, whereas
the current candidate-admission receipt is a closed artifact document.  The
candidate membership receipt can later be converted to the normalized edge
only by a released validator and common assembly gate.

## Exact comparison and collision policy

- A digest is an address, never equality.
- Every SP2 reference embeds or resolves its complete canonical identity.
- Equal addresses with unequal exact envelopes are quarantined and fail
  closed.
- Equal complete SP2 envelopes may have many distinct presentation-membership
  edges; those edges are retained rather than coalesced away.
- An F and R identity are never compared as the same identity domain.
- An R identity is accepted only if its exact projected F parent equals the F
  membership identity already present in the manifest.
- Fingerprints, modular data, source names, solver indices, presentation bytes,
  and based-ring equality cannot merge category identities.

## Claim boundaries

This gate establishes only candidate category-identity membership for one
validated presentation chain.  It does **not** establish:

- release of `equivalence@v1` or the corrected joint F/R ruleset;
- independent mathematical C7 assurance;
- uniqueness relative to an existing or future category set;
- novelty;
- a complete family quotient or any C8 claim;
- current-canon-set membership or a current view;
- released admission;
- exactly-once product state;
- source-blind discovery provenance;
- external-database agreement; or
- writer or product authority.

The phrase `category-canon membership` in earlier checkpoints must therefore
be read as **candidate membership in one exact category identity class**, not
membership in a released current catalogue.  Current-canon membership is a C9
state assertion and remains later work.

## Independent C7 assurance

The present primary C7 implementation is exact and content-bound.  Python
independently remints the collision-safe identity envelope, and the joint R
path independently reconstructs the saturated lattice basis with SymPy.
Those checks do not constitute a fully separate mathematical implementation of
the complete invariant vector and `Aut(N)` minimization.  The pair and global
quotient executors also reuse the same Julia gauge-class core and therefore
cannot be counted as independent C7 evidence.

Consequently this candidate layer must record
`independent_c7_assurance_established: false` and retain no released authority.
Before released category promotion, deduplication, or writing, a separately
bound implementation must freshly replay the complete C7 proposition and
agree on the full SP2 envelope.  Repeating the current implementation in a new
process is fresh replay, not implementation independence.

This placement follows ADR 0036: heavy independent replay belongs at the
promotion, deduplication, equivalence, or release gate selected by the claim;
it need not be hidden inside transient candidate construction.  Deferring it
here does not weaken the final scientific threshold because this receipt is
explicitly non-released and cannot enter current view or the writer.

## Applicability and nonterminal cases

The first implementation is limited by theorem and implementation scope, not
by rank, memory, runtime, or a search cutoff:

- complete multiplicity-free scalar F presentations are supported;
- complete multiplicity-free scalar joint F/R presentations are supported;
- scalar category and A1 symmetry proposal routes use the same identity and
  membership semantics; and
- genuine multiplicity remains a typed nonterminal requirement for the future
  released `equivalence@v2` route.

Unsupported multiplicity is not evidence that a category is invalid,
equivalent, inequivalent, absent, or outside the scientific search space.

## Required negative controls

The focused implementation must reject at least:

1. an admission receipt without its exact 62-profile resolved closure;
2. a target validation, semantic subject, or runtime substituted across routes;
3. an F/R membership without its exact F membership parent;
4. an R identity whose projected F envelope differs at any byte;
5. an equivalence ruleset inconsistent with the SP2 identity domain;
6. a repeated membership row or omitted admitted presentation;
7. equal artifact or identity addresses with unequal exact bytes;
8. a predecessor registry presented as the new registry;
9. a raw runtime document in place of the process-local fixed capability;
10. any attempt to treat a matrix presentation as scalar v1;
11. any attempt to set independent-C7, C8, current-view, release, writer, or
    product authority; and
12. any construction or fresh-closure replay that invokes C1--C7 category
    algebra.

## Ordered implementation consequence

1. Implement and test the non-released candidate membership overlay described
   above.
2. Add the separate independent C7 implementation and release-grade agreement
   receipt before any category promotion/deduplication becomes authoritative.
3. Release the fixed equivalence/identity/component/runtime/environment bundle
   only after immutable-rule review.
4. Convert candidate memberships into normalized immutable membership edges,
   fold them into a closed category-canon set/current view, and resolve exact
   identity collisions and multiple origins without category algebra.
5. Run common assembly, final frozen-byte replay, and the single guarded writer.

No C8 family exhaustion is inserted into steps 1 or 2 unless the selected
claim is a census or finite-family quotient.  Discovery of one new validated
category requires exact candidate-specific identity and comparison against the
complete current own/external canon selected by that campaign, not an
unbounded proof that all categories have been enumerated.

## Implementation and execution result

The candidate boundary was implemented without changing the proposition above.
The immutable 62-profile admission registry is extended by exactly four
profiles for a source-bound runtime, membership assurance, membership receipt,
and closed membership manifest.  The resulting 66-profile registry is
`closed-artifact-profile-registry-sha256-372edc98223307f391f696d6973956d98bd4b3a4ba3eb2141db34664b27db823`.
The final source bindings are component-v21
`cd01814227ede8289b09ec226899700ef2b5fca428105c3c476a8d2c5ccfb710`,
effective-v21
`c538a83a9cf613ad37967f02d7056387aeeeeb40baa3e44deab4eefd614e2aff`,
and Runtime-v8
`37bf7635ef5bf7fc18eb6e01716571f378849f0bece3755324ba94ebd511f8d7`.

During schema-instance review, the first candidate schema was found to omit
the mandatory canonical-identity `digest` member while forbidding unknown
members.  That version would have rejected every real SP2 envelope.  It was
corrected before acceptance, and the complete source-binding chain was
regenerated rather than bypassing schema validation.

The final integrated scalar two-receipt and A1 shared-receipt execution passed
with exit status zero.  Both routes constructed F-only and exact F/R
memberships, freshly resolved the complete 66-profile closure, reconstructed
the complete SP2 envelopes, proved the exact R-to-F projection, and passed the
required collision, missing-dependency, route, ruleset, predecessor-registry,
runtime-capability, and false-authority controls.  Every C1--C7 algebra
entrypoint was fatal during membership construction and fresh replay.  The
execution took 3,547.80 diagnostic seconds, reached a maximum resident set of
1,147,060,224 bytes, and used no swap.  These are observations, not scientific
limits or admission criteria.

The accepted result remains candidate-only.  It records
`independent_c7_assurance_established: false` and grants no global quotient,
current-canon, uniqueness, released-equivalence, released-admission, writer,
or product authority.  The long test also exposed repeated control-plane work.
Process-local lossless reuse of the same immutable compiled profile descriptors
changed neither the scientific result nor the authority boundary, but produced
no material timing improvement (3,548.94 seconds before that reuse versus
3,547.80 seconds after it).  The dominant cost therefore remains unlocalized
and requires profiling; future work must not delete rejection coverage or
weaken fresh scientific replay.
