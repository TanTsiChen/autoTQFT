# ADR 0042 identical-presentation multiple-origin boundary audit

**Status:** accepted human science-first boundary decision; additive candidate
implementation authorized. No immutable rule, component, runtime, admission,
current-view, writer, or product authority is released by this report or by
the candidate implementation.

> **Subsequent execution note (2026-08-08).** The current-byte full scalar/A1
> 85-profile vertical that was still open at the checkpoint recorded near the
> end of this report later passed in 8,183.01 seconds with maximum RSS
> 1,139,916,800 bytes and zero swap. It covered all four F/R origin-support
> obligations and four independent Julia selected-owner projections. That run
> closes the named candidate execution evidence only; typed immutable-release
> integration, authenticated package/bootstrap binding, external trust, and
> every release/current-view/writer/product/genesis authority remain open.
> The final paragraph below is retained as the pre-run historical checkpoint.

## Question

ADR 0042 requires a byte-identical presentation reached through more than one
qualified route to retain one mathematical membership proposition, every
separate assurance, and every separate origin.  The remaining question is
whether origin bytes occurring transitively in each route closure establish
that requirement, or whether release needs an explicit typed
origin-to-membership support proposition.

## Audited implementation facts

1. `solver_verifier_category_v2_release_candidate.py` correctly excludes
   route, evidence, runtime, environment, and origin from the mathematical
   identity and membership payloads.  A second route over the same exact
   presentation therefore remints the same membership and a distinct
   assurance.
2. Each release-route manifest binds the complete CR-1 source artifact index,
   every source root, and a fixed singleton role inventory.  The source index
   retains all proposal-origin artifacts in that resolved closure.
3. `solver_verifier_cr1_adapter.py` already proves strong upstream facts: every
   origin has exactly one proposal owner in its complete proposal bundle, its
   request/lane/route and producer materialization agree, and every returned
   materialization is accounted.
4. The current full-vertical helper `_release_proposal_origins` scans every
   artifact with the proposal-origin schema in a route's complete source
   index.  It proves byte retention and lane separation, but it neither
   selects the origins owned by the membership's exact proposal nor emits a
   typed origin-to-membership proposition.
5. The synthetic identical-presentation control proves that two route
   assurances name the same membership.  It supplies no proposal-origin edge,
   so it does not close ADR 0042 control 2.
6. The historical normalized `spine-origin-edge@v1` mechanism targets legacy
   spine identities and requires at least one origin in an assembled record.
   Direct reuse would incorrectly couple category existence to known origin
   and would not type the new category-membership proposition.
7. `internal_category_construction@v1` in the Stage-I edge registry is a
   scientific construction relation.  An operational proposal-origin
   occurrence is provenance for one materialized presentation, not by itself
   that scientific relation.  The two must not be collapsed.

## Mechanical counterexample to transitive-presence sufficiency

Consider one valid proposal bundle containing selected presentation `P` and
unselected presentation `Q`, with origin sets `O(P)` and `O(Q)`.  The complete
CR-1 route closure correctly contains both sets, and all existing closure,
ownership, and lossless-accounting checks may pass.  Scanning the route source
index and attaching every origin to the membership of `P` would nevertheless
attach `O(Q)` to the wrong presentation.  Placing the route manifest and the
membership beside one another as sibling roots proves neither the selection
nor the edge.

Therefore closure presence is necessary provenance evidence but is not a
typed origin-to-membership proposition.  Treating it as one would violate ADR
0041's prohibition on authority transitivity across claim types and ADR
0042's pure-membership boundary.

## Recommended two-layer boundary

### Layer A: proposal-origin support for release assembly

Add one authority-free, content-addressed
`category-membership-proposal-origin-support@v1-candidate` proposition per
qualified route and membership.  Its exact body should bind:

- the membership reference;
- the matching assurance and route-manifest references;
- the category level and route;
- the exact selected proposal reference;
- the complete canonically ordered set of proposal-origin references owned by
  that selected proposal in the exact source bundle; and
- exact selected-origin count and accounting digest.

Validation must resolve the complete route source closure, identify the
level-specific selected proposal through the already validated scalar or A1
receipt root, reconstruct the bundle's exact proposal-to-origin assignment,
and require equality with the supplied support set.  It performs no category
algebra and grants no validity, identity, equivalence, admission, current-view,
writer, or product authority.

For a scalar `F` membership, the selected fusion proposal supplies the origin
set.  For a scalar `R` membership, the selected braided proposal supplies it;
the exact `F` membership parent retains the fusion origins separately.  For
the current A1 route, its selected complete braided proposal may support both
the `F` and `R` memberships through two differently typed membership-support
records.  Reusing one origin reference at two category levels does not merge
the two propositions.

When two routes produce a byte-identical presentation, assembly retains one
membership, both assurances, and both route-specific support records.  It
coalesces only an exact repeated support obligation with the same membership,
assurance, route manifest, selected proposal, and complete origin set.  It
never chooses a first origin or hashes origins into membership identity.

### Layer B: optional scientific construction edges

A symmetry, WZW, gauging, condensation, or other mathematical construction is
a separately validated `internal_category_construction` edge from an exact
construction presentation to the already identified category.  It should use
the successor normalized-edge mechanism after its endpoint profiles and
independent construction replay are released.  Such an edge may consume Layer
A provenance but cannot be inferred from it.

Failure or absence of Layer B refutes no category validity or membership.
Failure of Layer A blocks release of the affected route/assembly occurrence as
lossless qualified provenance, but it does not turn the mathematical category
into an invalid object and does not erase another fully qualified route.

## Rejected alternatives

- **Treat complete route-closure presence as the edge:** it cannot distinguish
  selected from unselected proposal origins.
- **Add origin references to membership identity:** it remints one membership
  per route or machine and can turn provenance inequality into false category
  distinctness.
- **Place origins beside membership as sibling roots:** co-presence is not a
  typed proposition.
- **Require one preferred origin:** it discards valid independent discovery
  paths and makes assembly order-dependent.
- **Use the scientific construction-edge profile for raw proposal origins:**
  it promotes operational provenance into a mathematical construction claim.
- **Reuse the legacy mandatory-origin spine record unchanged:** it gives
  origin an invalid category-existence role and targets the wrong identity
  profile.

## Science-first and efficiency audit

### Audited verdict: accept with activation conditions

The two-layer decision is scientifically preferable to both transitive
closure inference and origin-bearing membership identity.  It preserves the
mathematical proposition while making the operational provenance relation
explicit and mechanically falsifiable.  The decision should therefore be
accepted for additive candidate implementation, subject to all of the
following conditions before immutable activation:

1. **Exact scope, not universal discovery completeness.**  A support record
   claims the complete origin set owned by one selected proposal occurrence
   in one exact proposal bundle and route closure.  It does not claim that all
   historically or mathematically possible origins of the category have been
   discovered.
2. **Derived equality, not caller assertion.**  Validation reconstructs the
   proposal-to-origin owner map from the complete exact bundle and requires
   exact set equality for the selected proposal.  A caller-supplied subset,
   schema-only scan, first-origin choice, digest-only witness, or cardinality
   check is insufficient.
3. **Independent projection replay.**  The current Julia independent replayer
   validates the complete bundle-origin ownership relation and confirms that
   the selected proposal occurs exactly once, but it does not yet derive the
   selected proposal's exact origin subset.  Immutable activation therefore
   requires a fresh-process replay that independently derives this projection
   from the archived bytes and compares it with every support record.  The
   existing independent owner-map parser should be extended rather than
   duplicating a third origin interpretation.
4. **No authority promotion.**  Support failure makes that route occurrence
   unresolved for lossless release assembly; it does not refute category
   validity, prove category distinctness, erase another qualified route, or
   alter membership identity.  Standalone membership verification must not
   require known origin.
5. **Operational and scientific origins remain different claim types.**  Raw
   proposal-origin support is not a WZW, symmetry, gauging, condensation, or
   other mathematical construction theorem.  A scientific construction edge
   needs its own proposition and independent replay, and its absence leaves
   membership intact.
6. **All qualified occurrences survive.**  Assembly retains every distinct
   route-specific support record.  It coalesces only byte-identical support
   obligations; it must not select a preferred route or first origin.
7. **No hidden bound.**  The selected origin set has no count, rank, level,
   time, memory, or route-family cap.  A future chunked or Merkle
   representation is admissible only if it preserves exact full-set semantics
   and independent replay.

These conditions make the claim stronger without expanding the Stage-I
scientific target: they establish exact provenance for categories that a route
does release, but they do not turn Stage I into a proof that every category or
every possible origin has been enumerated.

### Efficiency assessment

The required operation is structural rather than algebraic.  For a resolved
route closure with `A` archived artifacts, `P` proposal rows, and `S` support
records, an exact implementation can build a proposal-owner index once in
`O(A + P)` work and validate supports in `O(S)` plus traversal of the origin
references that must be retained.  No ideal, pentagon, hexagon, C6,
equivalence, or Gröbner computation belongs in this path.

The candidate implementation should:

- reuse the already resolved and byte-validated route closure within one
  transaction, with a process-local immutable proposal-owner index;
- emit one compact support record per exact route/level/selected-proposal
  obligation, containing all origin references, rather than one record per
  origin;
- reference the route manifest instead of copying its complete source index
  into every support record;
- persist only after the complete set has been derived, rather than writing or
  logging once per origin;
- run cheap schema, identity, ownership, level, route, and set-equality checks
  before any downstream expensive release work; and
- run the independent fresh-process projection replay at the release gate,
  while allowing downstream assembly to consume its receipt rather than
  repeatedly reparsing the same closure.

This index is a time improvement with modest transient memory, not a
time-for-space truncation.  If measurements later show that reparsing is
cheaper in a particular workload, either representation is acceptable only
when it is byte-for-byte and proposition-for-proposition equivalent.  The
8-GB diagnostic envelope may expose accidental repeated parsing or copying,
but it is not an admission bound.  No performance optimization may drop
origins, replace exact references by a digest alone, merge route occurrences,
or weaken independent replay.

The route manifest already carries the complete source inventory.  Replacing
that inventory with a referenced or chunked exact index may deserve a separate
future audit, but changing the established manifest profile is not necessary
for this decision and must not be smuggled into its implementation.

## Required adversarial controls

1. Two routes over one byte-identical presentation produce one membership,
   two assurances, two route-specific support records, and the exact union of
   their origin occurrences.
2. A two-proposal bundle attaches only the selected proposal's origins; the
   unselected proposal and its origins remain archived and accounted but are
   not attached to this membership.
3. Missing, duplicated, extra, unrelated, wrong-owner, wrong-level,
   wrong-route, and crossed-assurance origins fail closed.
4. An equal-address/unequal-byte origin or support record propagates identity
   collision rather than ordinary rejection, equality, or distinctness.
5. Changing only an origin or route changes the support identity and possibly
   the assurance, but never the mathematical identity, membership, or pair
   disposition.
6. The same A1 origin may support its exact `F` and `R` memberships only through
   two level-specific supports, with the exact `R`-to-`F` membership parent
   unchanged.
7. Support construction and downstream assembly run with solver, ideal,
   pentagon, hexagon, C6, C7, and category-equivalence entrypoints fatal.
8. An absent or failed optional scientific construction edge leaves a proved
   membership intact and cannot remove its operational proposal provenance.

## Human decision and candidate implementation checkpoint

The recommendation was accepted with all activation conditions. Acceptance
authorizes only an additive release-candidate implementation, an independent
projection-replay extension, and adversarial controls. It does not authorize
immutable activation, in-place candidate promotion, or any current-view,
writer, product, census, external-union, scientific-construction, or genesis
claim.

The candidate implementation now has the following boundaries:

- identity-registry v19 adds separate membership-origin-support and exact
  partition-coverage identities over the unchanged v18 base;
- the additive 85-profile registry preserves the 83-profile qualification
  predecessor and adds only the two Layer-A support profiles;
- Python derives every selected owner set from the exact route source and
  joins it through the exact membership/admission/primary-presentation chain;
- the aggregate covers every direct selected-scope membership/assurance pair
  and its exact `R`-to-`F` parent pair, coalescing only an identical pair, so
  the present matched scalar/A1 case retains four typed `F/R` supports;
- no public support builder accepts origins, a digest in place of origins, or
  a caller-controlled projection cache;
- a new Julia fresh-process candidate reuses the fixed independent CR-1
  archive reader, requires the support root to equal the archive assembly/
  runtime-selected legacy root, and derives only the selected proposal's
  owner subset; the 30-profile archive is a projection of the relevant CR-1
  subgraph rather than the support's successor source manifest; and
- all candidate and replay records explicitly retain false release,
  scientific-construction, immutable-activation, current-view, writer, and
  product authority.

Structural Python controls, exact 85-profile registry controls, and the Julia
selected-owner/archive-root mutation controls are green. The
current-byte full scalar/A1 vertical, typed replay integration, and successor
Runtime review remain activation blockers and must be recorded as such until
their evidence is complete.
