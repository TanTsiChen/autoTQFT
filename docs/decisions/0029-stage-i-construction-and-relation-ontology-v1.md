# 0029 — Stage-I construction and relation ontology v1

**Status:** accepted scientific-design decision, 2026-07-28; proposal edge
registry/schema, MC-4 claim adapters, global selected-run catalog controls, and
a real A1 construction binding are implemented; released content-bound
profile validators, migration, and product activation remain deferred

**Builds on:**
[ADR 0010](0010-db-answer-key-closed-loop-and-tower-frontier.md),
[ADR 0016](0016-catalogue-equivalence-convention.md),
[ADR 0019](0019-dual-discovery-coordinates-and-symmetry-lineage.md),
[ADR 0023](0023-collision-safe-canonical-scientific-identity.md),
[ADR 0025](0025-open-world-faceted-modular-category-atlas.md),
[ADR 0027](0027-stage-i-core-characterization-vocabulary.md), and
[ADR 0028](0028-normalized-immutable-claim-ledger-and-assembled-view.md)

**Evidence review:**
[Modular-category classification semantics and authority audit](../reports/modular-category-classification-semantics-authority-audit-2026-07-28.md)

## Context

The faceted Modular Category Atlas needs first-class construction lineage and
scientific relations without confusing either with category identity. The
current debug KB has only a generic binary `relations[{kind, other}]` surface,
and the normalized-record proposal proves endpoint and evidence integrity but
deliberately uses synthetic relation profiles. Neither surface says what a
relation means, which endpoint level it concerns, which equivalence it uses,
or which algebraic transformation must be replayed.

That ambiguity is scientifically unsafe. A family label may name a
construction presentation without identifying a category. A reverse braided
category is not the opposite category or a coefficient-field conjugate. A
Kronecker pattern in modular data is not a Deligne-product equivalence. An
external fingerprint match is not product provenance. Conversely, an exact
construction or relation should remain first-class evidence even when several
construction paths reach the same category spine.

MC-5 therefore fixes the first ontology and its authority boundary before any
successor edge schema or migration is released.

## Decision

### D1 — Admit only registered, role-typed immutable edge propositions

Every construction, relation, or validation-mapping edge is one immutable
positive scientific proposition under a released edge profile. Its canonical
body contains at least:

- a versioned edge-profile identifier;
- an exact ordered list of endpoint records, each with a registered role and a
  complete canonical identity envelope;
- the exact categorical or presentation profile of every endpoint;
- the claimed equivalence profile and all conventions and parameters needed
  to interpret it;
- a canonical semantic context and logical edge key;
- exact evidence references and registered replay outcomes; and
- its content-derived edge-record identity and any explicit immutable
  supersession references.

The edge registry fixes endpoint roles, cardinalities, admissible subject
profiles, permutation rules, direction, symmetry, involution or transitivity
properties, allowed implications, conflict rules, and evidence validators.
Unknown profiles and unregistered inferences fail closed. A free-form relation
name has no product authority.

Binary relations use the same endpoint-list form as higher-arity operations.
This is required for Deligne products, whose proposition has one output and a
multiset of factors. The physical file layout may bundle edges, but every
logical edge remains independently addressable, replayable, conflictable, and
item-accounted as required by ADR 0028.

Only a proved positive edge is admitted. A rejected candidate edge, failed
witness search, timeout, unsupported transformation, or incomplete endpoint is
an assessment record, not a negative relation claim. Absence of an edge means
unknown unless a separately released closed-domain certificate proves the
negative proposition.

### D2 — Exact equivalence resolves identity; it is not a catalogue relation

Within one released object and equivalence profile, two exact presentations
proved equivalent resolve to one canonical spine. The proof becomes
membership/identity evidence and, when needed, triggers an immutable remint or
superseding assembled revision. The released atlas does not retain two such
spines connected by an `equivalent_to` edge.

This rule applies only at the exact profile proved. Two richer construction or
TQFT presentations may target the same braided-category spine while remaining
distinct at a profile that retains global form, central-charge lift, anomaly,
spin structure, invertible-phase stacking, or realization seeds. Exact
equivalence at a richer profile would be resolved under that richer profile's
own identity rule.

`orbit_with` is therefore identity evidence under ADR 0016 rather than a
scientific relation between released category objects. Reverse, Deligne
product, and future Witt or Morita relations remain edges because they are not
the selected entry equivalence.

### D3 — The first Stage-I construction profile is internal category construction

The first construction profile is
`internal_category_construction@v1`, with endpoint roles
`construction_presentation` and `category_output`. The name deliberately does
not use `realization`, which is reserved in this repository for physical or
numerical Track-R realizations.

The edge asserts that an internally specified, content-bound construction
presentation produces the exact target category or refinement child under the
named equivalence profile. A category-level edge requires complete exact
`N/F/R` whenever the target is braided, modular, or unitary modular, plus all
refinement coordinates required by the claimed target. A based-ring match,
family string, theorem name, `S/T` data, or fingerprint cannot be promoted to
this edge.

The first released validator is intended for the existing positive-chiral A1
WZW constructor. Its formula convention is already source-bound and its
current finite manifest independently reconstructs and exactly verifies every
stored `N/F/R` coordinate before ordinary identity resolution.
<!-- scientific-ref: Bonderson_SU2k_q6j_FR@caltech_thesis_2007 -->
That formula source does not establish a construction edge by citation: the
edge is established by the internal exact constructor, independent replay,
general verifier, and exact target-identity path.

The ontology is not A1-specific. Later construction profiles may cover other
root data, Drinfeld doubles, cosets, gauging, condensation, or other exact
constructions after their own inputs, conventions, target levels, and replay
contracts are accepted. Multiple independently proved construction edges may
target the same category spine and must all remain visible.

A construction edge proves one presentation-to-category proposition. It does
not prove completeness of a parameterized family. Family coverage remains a
separate finite manifest or theorem-domain claim with exact item accounting.

### D4 — Braided reverse and ribbon reverse are distinct typed operations

The v1 ontology reserves separate profiles
`braided_reverse_operation@v1` and `ribbon_reverse_operation@v1`, each with
`input` and `output` endpoint roles. EGNO Definition 8.1.4 fixes the reverse
braiding convention as
`c_rev(X,Y) = inverse(c(Y,X))`; the ribbon profile additionally binds the
inverse-twist convention and every resulting refinement coordinate, then
rechecks the ribbon axioms exactly.
<!-- scientific-ref: EGNO_reverse_braiding_deligne_product@tensor_categories_2015 -->

An admitted reverse edge must materialize or losslessly resolve the complete
exact transformed `F/R` presentation and every claimed refinement coordinate,
pass the ordinary exact verifier, and resolve the output under the released
identity rule. A formula applied only to twists or modular data is
insufficient. The registered operation is involutive up to the named exact
equivalence; its validation suite replays the second application rather than
assuming involution from the edge name.

The operation is directed in canonical storage. A symmetric `reverse_of`
query is a deterministic projection. A self-reverse object is recorded only
when the transformed output is proved exactly equivalent to the input; in that
case the operation edge may have the same canonical spine at both endpoint
roles.

Neither reverse profile implies coefficient-field or categorical Galois
conjugation, opposite-category identity, complex conjugation of a selected
numeric embedding, or a transfer of arbitrary optional claims. Every allowed
transformation of dependent claims must be registered and replayed separately.

### D5 — Deligne product is a role-typed higher-arity equivalence

The v1 Deligne-product family uses one `product` endpoint and a canonical
multiset of `factor` endpoints with multiplicities preserved. Distinct
monoidal, braided, and ribbon equivalence scopes receive distinct released
profile identifiers; a generic name cannot hide which structure was proved.
The Deligne-product and reverse conventions are grounded in EGNO Sections
1.11, 4.6, 8.1, and 8.10.
<!-- scientific-ref: EGNO_reverse_braiding_deligne_product@tensor_categories_2015 -->

Factor permutation does not create a new logical product edge, but repeated
factors are not deduplicated. Raw constructor order may remain in evidence;
the scientific factor multiset is canonical.

An admitted edge reconstructs the complete exact product coordinates at the
claimed level and proves an exact equivalence to the output. A subcategory
route must identify the exact full subcategory and its exact embedding and
centralizer data; a direct construction route must identify the canonical
factor embeddings. In either case the complete product equivalence, not a
dimension, fusion-ring, `S/T` Kronecker, or fingerprint coincidence, is the
edge proposition.

For modular categories, Mueger Theorem 4.2 supplies the theorem pattern in
which a full modular subcategory and its centralizer yield a ribbon
factorization. Definition 4.4 and Theorem 4.5 define prime modular categories
and give finite prime-factor existence, while Remark 4.6 warns that the
factorization need not be unique.
<!-- scientific-ref: Muger_modular_centralizer_factorization@arxiv_math_0201017v1 -->
The source does not certify any repository factorization until all of its
hypotheses and the exact equivalence have been replayed.

`factor_of` is a derived projection of an admitted product edge, not a second
authority record. `prime` is a separate typed predicate. It requires an exact
theorem-domain or exhaustive certificate ruling out every nontrivial
factorization in its stated scope; it is never inferred from the absence of a
product edge. One admitted factorization also does not claim that every
factorization or every prime decomposition has been enumerated.

### D6 — External mappings remain typed validation-annex propositions

The first validation-annex mapping profiles are:

- `external_record_exact_category_mapping@v1`, for an authenticated external
  record that can be reconstructed to an exact category subject and proved
  equivalent under a named released profile; and
- `external_record_invariant_agreement@v1`, for an explicitly named exact or
  numerical invariant agreement under fully recorded conventions.

Most source records do not contain complete `F/R`, so they cannot acquire an
exact category mapping merely because their available fields agree. Mignard
and Schauenburg give pairwise braided-inequivalent modular categories sharing
the same modular data, which mechanically forbids treating even complete
`S/T` agreement as category identity.
<!-- scientific-ref: Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2 -->
Such agreement remains useful, explicitly non-identifying validation evidence.

Both mapping profiles live only in the validation annex. Source-local records
remain distinct even when they map to one product subject. A mapping cannot
mint product origin, internal construction lineage, an intrinsic predicate, or
source-supplied fields that are absent from the captured source. Unresolved
parses, missing fields, broken locators, candidate matches, and disagreements
remain source-local assessments or strict external-error dossiers under their
own rules.

### D7 — Existing generic edges gain no authority by reinterpretation

Historical `relations[{kind, other}]`, current `reverse_of` rows, synthetic
normalized-edge controls, and already promoted A1 construction/cross-path
records remain evidence-bearing historical or proposal surfaces. Acceptance
of this ADR does not silently reinterpret them as v1 ontology edges.

Migration must disposition every occurrence. An edge enters the successor
product or annex only after it is reminted with exact role-typed endpoints,
the released profile and equivalence scope, complete replay evidence, and the
ADR 0028 assembled-record closure. Anything weaker remains historical,
validation-only, or unresolved without information loss.

### D8 — Deferred relation families remain open, not negatively classified

Coefficient-field/categorical Galois action, opposite category, Witt class,
Morita/center relations, gauging, extension, condensation, and coset relations
are not v1 product edge profiles. A twist-vector Galois signature or a named
construction pattern cannot stand in for their future exact contracts.

They remain scientifically valuable open extensions. Each may be added by a
successor decision after fixing its exact endpoint levels, transformation or
theorem hypotheses, equivalence, evidence replay, implication rules, and
adversarial controls. Deferral is neither a false claim nor permission to
delete stronger existing research implementations.

### D9 — Relation capability and relation completeness are separate gates

The ontology permits a proved edge to be retained immediately. It does not
make exhaustive relation enumeration part of every Stage-I object check.
Consistent with ADR 0027:

- complete exact `N/F/R` and required refinement data remain primary;
- A1 construction lineage closes only its selected family manifest;
- reverse or Deligne edges are admitted when proved but are not Stage-I core
  predicates unless a selected claim explicitly requires them;
- absence of a construction or relation edge is unknown;
- an edge does not close family coverage, all-factorization coverage, the
  external three-database union, or a novelty claim; and
- any stronger census claim must carry its own closed theorem or finite
  manifest and zero-residual accounting.

This separation prevents expensive optional characterization from blocking a
valid local category while preserving every completeness obligation of a
claim that actually asserts such coverage.

### D10 — Activation requires adversarial semantic controls

No edge profile reaches product authority until schemas, registries, writers,
validators, exact replay, migration, and independent review jointly establish
at least:

1. exact endpoint-envelope and parent/refinement-child resolution;
2. rejection of unknown profiles, wrong endpoint roles, duplicate logical
   keys, incomplete evidence, and cross-profile equivalence substitution;
3. A1 positive replay from complete `N/F/R` plus rejection of a family-label,
   based-ring, modular-data, or external-source shortcut;
4. correct reverse transformation, second-application involution replay,
   self-reverse identity proof, and mutations of `R` or ribbon data;
5. canonical Deligne factor permutation with multiplicity retention, complete
   product-coordinate replay, exact output equivalence, and rejection of
   dimension-, ring-, or `S/T`-only matches;
6. proof that exact-equivalent presentations merge through identity rather
   than surviving as an `equivalent_to` relation;
7. separation of admitted positive edges from failed or unresolved attempts;
8. zero source-to-product leakage for every external mapping profile;
9. conflict blocking and deterministic assembly under ADR 0028; and
10. lossless item-accounted disposition of every historical edge occurrence.

## Rejected alternatives

- **A free-form binary `kind` field:** it cannot enforce endpoint roles,
  arity, categorical level, equivalence, or algebraic semantics.
- **Treat exact equivalence as an edge:** it duplicates one catalogue object
  and makes exactly-once identity query-dependent.
- **Treat a construction name as an intrinsic class:** different
  presentations may reach one category, and richer presentation data may not
  survive a category-only merge.
- **Infer category relations from modular fingerprints:** modular data are not
  a complete invariant and cannot replace `F/R` equivalence.
- **Infer `prime` or `not_related` from missing edges:** the atlas is
  open-world; absence is not a proved negative.
- **Release every anticipated relation now:** names without exact contracts
  create false authority and make later correction harder.
- **Discard deferred or stronger relation work:** optional for Stage-I core
  does not mean scientifically invalid or permanently out of scope.

## Consequences

- Construction/TQFT presentations, category identity, scientific relations,
  physical realizations, and external mappings now have nonoverlapping roles.
- The successor physical schema must support role-typed endpoint lists rather
  than only generic binary relation rows.
- Existing A1 construction evidence has a defined remint target but no new
  authority until the released profile and migration close.
- Reverse and Deligne product can become rigorous atlas facets without being
  forced into the Stage-I core characterization gate.
- External matches remain valuable while being unable to contaminate the
  blind product.
- MC-6 can now decide how every historical string and edge occurrence remains
  publicly visible beside successor effective claims during the one-shot
  genesis migration.

## Implementation annotation — 2026-07-29

The proposal runtime now registers all eight v1 profiles and their exact
endpoint roles, canonicalizes Deligne factor multisets without deleting
multiplicity, distinguishes braided from ribbon reverse, and rejects
unregistered equivalence levels, family-label shortcuts, negative-by-absence
semantics, and external-source product provenance. An edge key is the exact
subject of an MC-4 claim and its positive role-typed result is the exact claim
value; the CL itself is the immutable edge-record identity. Independent equal
proofs remain separate CLs, while unequal results under one key enter the MC-4
typed conflict path.

The positive-chiral A1 level-1 integration binds the already fresh complete
`N/F/R` construction, independent formula replay, general pentagon/hexagon
verification, and ordinary exact identity resolution to an
`internal_category_construction@v1` proposal witness. It does not infer the
edge from a family label or modular data and does not grant product authority.

Per-spine assembly alone was found insufficient for construction or other
edges whose disputed result could choose a different output spine. ADR 0033
therefore adds one independently replayed selected-run edge scope, a global
conflict-free catalog revision, strict product/validation-annex projections,
closed supersession history, and a nonmutating one-global-head writer guard.
The scope closes exact CL/AS/AT disposition for the selected run only; it does
not assert enumeration of every possible relation. All of these mechanisms
remain proposal callbacks. Released content-bound validators, lossless
historical migration, real reverse and Deligne mathematical replay, and the
actual guarded product/annex writers remain open.
