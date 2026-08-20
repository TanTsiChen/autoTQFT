# 0025 — Open-world faceted Modular Category Atlas semantics

**Status:** accepted scientific-design decision, 2026-07-28; successor schema,
ruleset, migration, query, and product activation remain deferred

**Builds on:** [ADR 0011](0011-verifier-as-classifier-scope-hierarchy-julia-engine.md),
[ADR 0015](0015-kb-federation-theory-realization-canons-spine-identity-schema-evolution.md),
[ADR 0016](0016-catalogue-equivalence-convention.md),
[ADR 0017](0017-categorical-profile-separation-and-restart-semantics.md),
[ADR 0019](0019-dual-discovery-coordinates-and-symmetry-lineage.md), and
[ADR 0024](0024-claim-calibrated-verification-lanes.md)

**Evidence review:**
[Modular-category classification semantics and authority audit](../reports/modular-category-classification-semantics-authority-audit-2026-07-28.md)

## Context

The historical knowledge-base envelope stores categorical profiles, verifier
outcomes, operational states, intrinsic properties, derived values,
construction labels, external matches, and catalogue no-match diagnostics in
a small number of flat fields. Those propositions have different subjects,
equivalence invariance, quantifiers, and evidence requirements. Extending the
same string vocabulary would make a query result depend on storage history
rather than on a precise mathematical claim.

Modular categories also do not form a useful mutually exclusive tree of named
families. A single exact object may simultaneously be pointed, integral,
prime or decomposable, produced by one or more constructions, related to other
objects under several inequivalent notions of equivalence, and covered by
classification theorems with different hypotheses. A finite named catalogue
does not define a mathematically meaningful complement.

The project therefore needs a semantic model that can express exact local
claims, finite-domain classification results, and open-ended scientific
extension without weakening any claim or pretending that the global
classification problem is closed.

## Decision

### D1 — The atlas is an open-world typed claim graph

The product theory view is an open-world, faceted Modular Category Atlas. Its
authoritative unit is a versioned typed claim or edge bound to an exact
subject, not one mutually exclusive `classification.type` string.

Absence of a claim means only that the proposition is not established in that
record. It never means mathematical falsity. A negative claim requires its own
exact proof or certificate. Closed-world inference is allowed only inside an
explicit theorem or census domain whose hypotheses, equivalence relation,
coverage quantifier, and complete replay are bound to the inference.

### D2 — Six facets remain semantically independent

The atlas separates:

1. **categorical profiles** — the exact axioms and additional structures
   proved for a parent or refinement child;
2. **intrinsic predicates** — exact properties on the lowest subject for which
   they are defined and invariant;
3. **construction lineage** — typed edges from parameterized constructions or
   theorem applications to exact category objects;
4. **categorical relations** — typed exact relations between objects;
5. **theorem or census coverage domains** — quantified statements about a
   declared finite or structured universe; and
6. **epistemic and provenance state** — why a claim is currently admissible,
   unresolved, superseded, historical, or pending replay.

No facet silently supplies another. In particular, a construction name is not
a categorical profile, an external-source label is not internal construction
lineage, and a theorem-domain result is not a universal attribute copied to
objects outside its hypotheses.

### D3 — Every claim binds its exact mathematical subject

A claim identifies whether its subject is a based ring, fusion parent,
braided parent, pivotal or spherical child, balanced or ribbon child, modular
child, ribbon child carrying a compatible-unitarity witness, construction
presentation, theorem domain, or another released subject kind.

Claims do not move between a parent and its children, or between distinct
children, without an explicit released implication or identity edge. A
profile conjunction on a child requires evidence that all conjuncts concern
the same exact child. The particular UMTC conjunction is left to MC-2; this ADR
does not define or release it.

### D4 — Named families and properties may overlap

WZW, pointed, group-theoretical, Drinfeld-center, weakly integral, prime,
Witt-related, fixed-rank, and other scientifically defined predicates,
constructions, and relations may overlap. They are not forced into a total
partition, and no catch-all `OTHER` or `EXOTIC` class is inferred from failure
to establish one of them.

A displayed taxonomy may organize profiles or relations for navigation, but
the display hierarchy carries no additional mathematical implication beyond
released typed edges.

### D5 — Construction, pattern, and external validation are distinct

An internal construction edge requires either a replayed constructor bound to
the exact output object or a checked theorem application whose hypotheses and
object identification are explicit. Fusion-rule patterns and invariant
fingerprints are typed diagnostics and may nominate such work, but they do not
establish construction lineage or category identity.

External database labels and matches remain source-local validation evidence.
They enter the validation annex and cannot mint blind-product construction
edges. Category-coordinate and symmetry-coordinate outputs merge only through
the exact equivalence contract already required by ADR 0019.

### D6 — Relation edges declare their equivalence or relation notion

Every categorical relation edge names the exact relation proved. Based-ring
isomorphism, monoidal equivalence, braided equivalence, ribbon equivalence,
categorical Morita equivalence, Witt equivalence, and construction lineage are
not interchangeable. A fingerprint collision or modular-data match never
creates any of these edges by itself.

### D7 — Epistemic states and novelty are not mathematical complement classes

`UNRESOLVED`, `NOT_EVALUATED`, operational failure, historical assertion, and
pending review are epistemic or workflow states, not category classes.
Likewise, failure to match a versioned finite family catalogue is recorded as
a scoped diagnostic, not as `NOVEL` membership.

This does not prohibit a scientifically reviewed novelty claim. A scoped
novelty claim remains a separate evidence-bearing proposition governed by ADR
0024: it requires exact candidate-centered equivalence disposition over every
frozen finite reference universe and an explicitly bounded, human-reviewed
open-literature audit. It never becomes the complement of the atlas's current
named families.

> **Successor scope correction (2026-08-20):**
> [ADR 0047](0047-three-database-relative-discovery-and-literature-knowledge.md)
> replaces the literature-audit conjunct for the Stage-I discovery metric.
> `THREE_DATABASE_UNMATCHED` is finite and relative only to the authenticated
> AnyonWiki, GHY, and finite-Kac category-reference scopes. Literature matches
> remain curated, provenance-bearing atlas characterizations and literature
> remains essential proposal knowledge, but open-world coverage is not an
> admission blocker or a mathematical complement class. The D7 text above is
> retained as the historical ADR-0024-era rule.

### D8 — Historical assertions and current effective claims remain distinct

Migration preserves historical bytes and asserted labels losslessly. Public
query surfaces distinguish historical assertions, current effective claims,
and absent or unresolved claims. No legacy field-less label is silently
promoted to a current typed profile or predicate.

The successor ruleset, storage representation, migration manifest, and query
contract must implement this distinction, but their exact forms remain open
until MC-2 through MC-6 are decided. This ADR authorizes no rewrite of current
canonical objects.

### D9 — Claim scope controls required atlas population

A Stage-I candidate must populate every facet required by the exact claim it
makes, including its profile, evidence, replay, equivalence, and novelty
obligations. It need not compute every registered or future atlas predicate.

Finite-window census, symmetry-family coverage, external-union validation,
and clean product genesis retain their own complete coverage obligations. The
open-world model neither weakens those closed-domain claims nor turns them
into a claim of an absolute census of all modular categories.

## Consequences

- The existing flat `classification.type`, `derived`, and `characterization`
  fields remain historical/debug migration inputs rather than the successor
  product ontology.
- Profile, predicate, construction, relation, theorem-domain, and provenance
  records require separate typed contracts even if a derived query presents
  them together.
- The rank/category and symmetry/construction discovery lanes both remain
  mandatory and scientifically distinct.
- Stronger characterization work is preserved, but it cannot block a lower
  Stage-I claim unless that work is a necessary obligation of the selected
  claim.
- Exact complete classifications inside declared domains remain first-class
  results. Only unqualified global closure and implicit complement classes are
  prohibited.
- MC-2 must decide the same-child UMTC conjunction. MC-3 must freeze the
  Stage-I core predicate vocabulary before a successor atlas schema or ruleset
  is released.
