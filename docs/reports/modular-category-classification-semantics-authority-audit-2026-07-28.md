# Modular-category classification semantics and authority audit — 2026-07-28

**Audience:** theory developers, scientific reviewers, and Stage-I release
reviewers

**Status:** bounded audit complete; MC-1 through MC-6 accepted in
[ADR 0025](../decisions/0025-open-world-faceted-modular-category-atlas.md),
[ADR 0026](../decisions/0026-same-child-umtc-profile-join.md),
[ADR 0027](../decisions/0027-stage-i-core-characterization-vocabulary.md),
[ADR 0028](../decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md),
[ADR 0029](../decisions/0029-stage-i-construction-and-relation-ontology-v1.md),
[ADR 0030](../decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md),
and [ADR 0031](../decisions/0031-native-profile-external-record-reproduction-and-union-closure.md);
no profile, schema, ruleset, migration, query, or product authority changed

> **ADR-0047 successor correction (2026-08-20):** the open-world atlas
> semantics remain valid, but Stage-I no longer treats literature review as a
> discovery completeness conjunct. `THREE_DATABASE_UNMATCHED` is finite and
> relative to AnyonWiki, GHY, and finite Kac; literature matches remain curated
> characterizations and literature knowledge may inform untrusted proposals.

> **Implementation-entry note (2026-07-28):** the subsequent
> [MC-1 through MC-6 science-first goal-alignment
> audit](mc1-mc6-science-first-goal-alignment-audit-2026-07-28.md) clears MC-1
> through MC-6 as designs under explicit implementation obligations. ADR 0031
> resolves the previously open rule for a genuinely underdetermining external
> record by separating native-profile reproduction from exact category
> mapping. Exact snapshot continuity from pre-genesis qualification into
> genesis and all implementation/product evidence remain required. This
> report's acceptance record does not waive those blockers.

**Owner:** `T-KB-CHAR`

**Purpose:** determine what autoTQFT may rigorously mean by a modular-category
classification, identify current semantic overloading, and order the work needed
before clean product genesis

## 1. Executive conclusion

The repository has the right scientific foundation for a classification atlas:
the exact verifier now separates fusion and braided parents from refinement
children, separates pseudo-unitarity from compatible unitarity, treats
fingerprints as non-identifying evidence, and keeps construction and external
source provenance outside category identity. Those decisions are substantially
stronger than the historical knowledge-base schema.

The current knowledge base is nevertheless **not a release-ready modular-category
classification**. Its physical representation still combines several different
propositions in `classification.type`, `derived`, and `characterization`:

1. a categorical profile and a verifier outcome;
2. an intrinsic category property and a property of a pivotal, ribbon, or
   unitary refinement child;
3. an exact invariant and a display-only numeric projection;
4. a construction lineage and a fusion-rule pattern;
5. an external-source label and an internally proved construction; and
6. a finite-catalogue no-match result and scientific novelty.

The accepted semantic target is an **open-world, faceted Modular Category
Atlas**, not an allegedly exhaustive tree of named classes. A category or refinement child
may satisfy many predicates and carry many construction and relation edges.
Enumerative classification theorems apply only in their explicit domains and
under their stated equivalence relations. `UNRESOLVED` is an epistemic state,
not a mathematical class, and `OTHER`, `EXOTIC`, or `NOVEL` must not be used as
complement classes.

This audit does not authorize a database rewrite. It identifies the science
decisions that must precede a successor ruleset and the one-shot, lossless
genesis migration. Candidate discovery at an already released local profile
does not need to wait for every future atlas predicate. Product activation and
publication of current classification counts do require the minimum typed atlas
and migration described below.

## 2. Scope and method

The audit followed fields from definition to producer and consumer across:

- `prototype/characterize.py` and its caller `prototype/discover.py`;
- the authoritative Julia classifier in `prototype/jl/src/Verify.jl` and the
  strict ring-result producers and replayers;
- `prototype/classification_semantics.py`, `prototype/db_schema.py`, the KB
  assemblers, ingesters, indexes, external-validation consumers, and discovery
  source-universe builders;
- `prototype/schemas/kb_entry.schema.json` and
  `prototype/schemas/kb_entry_v2.schema.json`;
- `kb/registry/profiles.json` and
  `prototype/discovery_claim_registry.json`;
- the category/symmetry origin and normalized-edge proposals; and
- the accepted profile, equivalence, refinement, and claim-calibrated ADRs.

The object inventory was replayed directly from all canonical `kb/objects/*.json`
files. This was a read-only semantic audit. It did not edit canonical objects,
release a ruleset, implement a classifier, change a verifier verdict, or infer a
scientific conclusion from an external database.

The normative repository authority order used here is:

1. ADR 0017 for pseudo-unitarity, compatible unitarity, historical-label
   interpretation, and restart semantics;
2. ADRs 0018 and 0022 for parent/refinement-child subjects and child-specific
   compatible unitarity;
3. ADR 0016 for exact entry equivalence and the prohibition on fingerprint
   identity;
4. ADR 0024 for claim-calibrated execution and distinct completeness
   dimensions; and
5. `docs/design/characterization-and-construction-lineage.md` for the already
   fixed product/validation semantic split.

## 3. Mechanical inventory of the current KB

### 3.1 Object and profile state

The canonical debug KB contains 5,560 object files:

| Shape | Count | Audit meaning |
|---|---:|---|
| `kb-entry@v1` | 5,235 | historical envelope; no `classification.profile` |
| `kb-entry@v2` | 325 | 201 stamped `modular@v1`, 124 stamped `fusion_cat@v1` |
| v2 under `autotqft-rules@0.1` | 307 | historical pre-C4 ruleset |
| v2 under `autotqft-rules@0.2` | 18 | current C4 no-categorification admissions only |

The largest raw `classification.type` populations are 2,762 `premodular`,
2,157 `UMTC`, 335 `pentagon_PROVED`, 160 `symmetric`, 50 `fusion`, and 39
`MTC_nonunitary`. The compatibility boundary correctly reinterprets all 2,157
historical `UMTC` rows as
`LEGACY_UMTC_CLAIM_REQUIRES_REVERIFICATION` and all 39 historical
`MTC_nonunitary` rows as
`LEGACY_NONUNITARY_MTC_CLAIM_REQUIRES_RIBBON_REVERIFICATION`. Therefore these
raw strings are **not current UMTC or non-unitary-MTC counts**.

The same compatibility function currently passes `premodular`, `symmetric`,
and their historical non-unitary variants through unchanged. The new verdict
validator requires explicit pseudo-unitarity, refinement, twist, and
Müger-center fields for these stronger meanings, but the canonical rows carry
none of them. These labels may be replayable from their full historical
presentations; they are not thereby current typed counts. The successor
migration must either re-verify them at the precise parent/child profile or
mark them as historical assertions requiring review.

The committed `kb/index.json` is a 514-row curated historical subset and still
publishes raw labels. The rebuildable SQLite index produced by
`prototype/kb_index.py` instead stores both asserted and effective labels.
This is a consumer-semantics split: a user can receive different scientific
language depending on which index surface is queried.

### 3.2 `derived` and `characterization`

Exactly 5,029 entries carry `derived`; every one has the single shape
`{"twist_h": ...}`. No current canonical entry contains the structured
pseudo-unitarity, unitarizability, refinement, exact twist, or exact Gauss
evidence that the successor semantics require. The stored `twist_h` values are
numeric display/fingerprint data and cannot establish identity or a current
profile.

Exactly 69 v1 entries carry `characterization`. They contain 189 family-tag
occurrences, all at `fingerprint-match` strength:

- 136 are marked Kac-common-mode; and
- 53 are marked not Kac-common-mode.

Every one of these tags was written from Gannon--Hoehn--Yamauchi validation
matches by `kb_ingest.ingest_families`. None is an internally proved WZW,
finite-group, Ising, Lee--Yang, or other construction lineage. There are no
materialized `novel_candidate` fields in the KB.

### 3.3 Current producers and consumers

| Surface | Current role | Authority finding |
|---|---|---|
| `Verify.verify_modular` | exact parent classifier and canonical pseudo-unitary refinement diagnostics | current local scientific authority for strict ring results; deliberately never promotes pseudo-unitarity to UMTC |
| `ring_runner.jl` and `braided_result_replay.jl` | persist and replay exact classifier rows | correctly state `fusion_and_braided_parents_only_no_refinement_children` |
| `db_schema.validate_verdicts` | enforces current exact row consistency | strong profile-field gate for new verdict artifacts |
| `classification_semantics.py` | historical-label compatibility | correctly downgrades legacy UMTC and non-unitary-MTC strings, but it is not a complete atlas ontology |
| `kb_assemble.py` / `kb_ingest.py` | debug KB writers | preserve legacy envelope shapes; not suitable as the final atlas writer |
| `kb_index.py` / `ops.py query` | effective query view | use the compatibility boundary and are safer than raw JSON index consumers |
| `characterize.py` | draft R5 helper used by legacy `discover.py` | diagnostic prototype, not product-authoritative and not the current Julia verifier path |
| `ingest_families` | external GHY fingerprint tags | validation-annex producer incorrectly targeting the legacy product-shaped field |
| discovery claim registry | planning-only profile DAG | scientifically well separated, but lacks the UMTC conjunction node |
| A1 symmetry artifacts and typed origins | internally replayed construction evidence | correct basis for future construction edges; not a category class and not yet a product ontology |

## 4. Target: an open-world faceted atlas

The atlas should use independent typed records rather than one mutually
exclusive class label.

| Facet | Question | Required subject and authority |
|---|---|---|
| categorical profile | Which axioms and additional structures have been proved? | exact parent or refinement-child identity under a released profile DAG |
| intrinsic predicates | Which exact properties hold or fail? | the lowest precise subject on which the predicate is invariant |
| construction lineage | By which parameterized construction was this object obtained? | a construction presentation and exact edge to the category spine |
| categorical relations | How is it related to other exact objects? | typed edge with a named equivalence or relation, never a fingerprint collision |
| theorem coverage | Which finite or structured universe has been classified? | theorem statement, hypotheses, equivalence, source locator, and exact domain |
| epistemic/provenance state | Why may the claim be believed now? | checker, ruleset, evidence artifact, replay, source role, and blocker |

This design is deliberately not a tree. WZW, pointed, group-theoretical,
Drinfeld-center, weakly integral, prime, Witt-trivial, and rank-five can overlap
without any one label becoming the object's identity. Construction names are
many-to-one edges. Theorem coverage is a proposition about a domain, not an
attribute copied indiscriminately to every object named in a paper.

Every promoted claim or edge needs at least:

- a versioned proposition identifier and status;
- an exact subject kind and collision-safe subject identity;
- the equivalence or relation under which it is invariant;
- all premises, conventions, and quantifiers;
- the checker/ruleset and content-bound evidence with replay state;
- any external theorem reference with version and locator; and
- an explicit blocker when the proposition is unresolved.

The atlas must distinguish based-ring isomorphism, monoidal equivalence,
braided equivalence, ribbon equivalence, categorical Morita equivalence, and
Witt equivalence. None may inherit a conclusion proved only under another.
The fact that modular data are not a complete category invariant is not merely
a database precaution: arbitrarily many inequivalent modular categories can
share modular data, as shown by
[Mignard--Schauenburg](https://arxiv.org/abs/1708.02796).

Enumerative classification theorems fit naturally as domain records. For
example, fixed-rank finiteness does not itself enumerate a rank, while the
rank-five and weakly-integral-through-rank-seven results have much more specific
domains and conclusions; see
[rank finiteness](https://arxiv.org/abs/1310.7050),
[rank-five classification](https://arxiv.org/abs/1507.05139), and
[weakly integral classification](https://arxiv.org/abs/1411.2313). The atlas
must encode those differences rather than derive a universal named-family
taxonomy from them.

## 5. Scientific findings

### F1 — Release-blocking: `classification.type` is not one proposition

The field mixes profile nodes (`UMTC`, `premodular`, `fusion`), operational
states (`INPUT_INCOMPLETE`, `UNSUPPORTED`), a local proof result
(`pentagon_PROVED`), a quantified negative (`no_categorification`), and legacy
review states. A single string cannot bind the correct subject, proof,
equivalence, or completeness quantifier. The historical asserted value must be
preserved, but the successor product must use typed claims and operational
records rather than extending this string namespace.

The compatibility boundary solves the most dangerous historical UMTC and
non-unitary-MTC cases, but it is not a general profile migration: field-less
`premodular`, `symmetric`, and non-unitary lower-rung labels still pass through.
That is acceptable only as debug-era compatibility, not as genesis authority.

### F2 — Release-blocking: the active KB ruleset retains superseded profile semantics

`autotqft-rules@0.2` correctly added the C4 no-categorification admission rule,
but inherited `modular@v1`, whose predicate list includes pseudo-unitarity and
whose verdict vocabulary still contains historical `UMTC` and
`MTC_nonunitary`. Existing rulesets are append-only evidence and must not be
edited. A successor ruleset must encode the accepted parent/child profile DAG
and current type semantics before genesis.

### F3 — Release-blocking for a UMTC claim: the conjunction node is absent

The planning registry has sibling nodes `modular_category` and
`compatible_unitary_ribbon_category`. A UMTC claim is their conjunction on the
**same exact ribbon child**, not merely the union of evidence concerning a
common parent. ADR 0026 now accepts the successor node
`unitary_modular_tensor_category` with both parents plus an explicit same-child
identity obligation. This is a universal profile node, not a
Kac--Moody-specific class; registry implementation remains open.

### F4 — Release-blocking for product lineage: all current family tags are external matches

The 189 current tag occurrences are useful validation evidence and must be
preserved losslessly, but they belong in the validation annex. A blind product
may acquire a WZW or other construction edge only from an internally replayed
constructor or a theorem application bound to the exact constructed object.
The symmetry A1 artifacts already provide the right provenance shape for that
future path.

### F5 — High risk: `named_family` and `NOVEL` combine three different statements

`characterize.py` recognizes a few fusion-rule patterns, including rank-one,
pointed, Fibonacci-type, and Ising-type cases. These are not equivalent to
construction lineages. Its fallback string explicitly says only “not in this
catalogue”, but the key name `NOVEL` and the older design prose make accidental
promotion likely. Replace the output with a versioned
`fusion_rule_pattern_match` or `catalogue_no_match` diagnostic. Scientific
novelty remains owned by exact candidate-centered reference disposition and
human-reviewed open-literature audit.

### F6 — High risk: several R5 facts have the wrong or implicit subject

Rank, fusion rules, FP dimensions, pointedness, integrality, weak integrality,
and self-duality are based-ring or fusion-parent facts. Twists, fermions,
bosons, Gauss phase, and central charge require a particular balanced/ribbon or
modular child. Compatible unitarity is child-specific. Deligne decomposition is
a modular-category relation. The draft R5 record places all of them under one
pseudo-unitary-MTC object without persistent child identities.

### F7 — High risk: predicate names are sometimes stronger or less precise than the check

1. **Weak integrality.** The standard definition is
   `FPdim(C) in Z`. The draft checks that every simple FP dimension squared is
   integral, using canonical dimensions on the pseudo-unitary branch. This is a
   theorem-equivalent criterion for a fusion ring, but the definition and the
   criterion must be recorded separately. EGNO, Definition 3.5.5 and
   Proposition 3.5.7, give the relevant definition and square-root structure in
   [*Tensor Categories*](https://math.mit.edu/~etingof/egnobookfinal.pdf).
2. **Condensable boson.** The current check proves the existence of a
   nontrivial self-dual invertible simple with twist `+1`. It does not emit or
   verify a connected commutative separable algebra. Anyon condensation is
   formulated in terms of such an algebra; see
   [Kong](https://arxiv.org/abs/1307.8244). Rename the primitive predicate to
   the exact object-level statement. Promote a condensable-algebra claim only
   through an explicit algebra or a theorem-application certificate that
   constructs and verifies it.
3. **Abelian.** `pointed && commutative_fusion` is a precise statement that the
   fusion rules form a finite abelian group in this braided setting.
   “abelian anyons” is acceptable display language, not a canonical predicate
   or family name.
4. **Fusion fingerprint.** `identity.canonical_form` is an exact canonical
   based-ring key under relabeling, not merely a heuristic fingerprint. It
   should be named and typed accordingly, without upgrading it to fusion- or
   braided-category identity.

### F8 — High risk: factorization output is below the claimed certificate boundary

The draft exhaustively scans fusion- and dual-closed simple subsets and tests
the corresponding unnormalized-S submatrices. This is a reasonable core for a
modular-subcategory search. Müger's decomposition theorem states that a full
modular subcategory has a modular centralizer and yields a ribbon product
decomposition; see
[Müger](https://arxiv.org/abs/math/0201017).

For a positive factorization claim, the persistent record must identify the
subcategory, compute its centralizer, and bind the product equivalence. For a
prime claim, it must persist complete candidate-subcategory accounting and
every exact nondegeneracy decision. The current `factor_labels` plus Boolean
does neither, and the code has no nearby scientific-reference binding. Keep the
algorithm as a diagnostic/proposal primitive until that certificate closes.

### F9 — Medium risk: the twist Galois result is correctly caveated but badly positioned

The code explicitly says that it computes only the orbit of the twist
multiset under cyclotomic automorphisms. It does not compute a categorical
Galois orbit and can collide across distinct `F/R` categories. Preserve it as a
typed `twist_field_galois_fingerprint` on the exact ribbon presentation. Do not
turn it into a category relation without an exact category-equivalence or
distinctness decision.

### F10 — Release assurance gap: R5 dependencies are not reference-closed

The current reference policy is sound, but `characterize.py` has no
`scientific-ref` bindings for weak-integrality equivalence, Müger
factorization, or the bridge from a twist-one invertible object to a
condensation statement. `identity.py` and schema prose also invoke the
Mignard--Schauenburg boundary by surname only. These sites must be backfilled
before their propositions support a released atlas claim. A citation does not
replace the exact checker or its hypotheses.

## 6. Field and tag disposition matrix

`KEEP` below means keep the scientific proposition, not necessarily the current
storage field. Historical bytes remain immutable in every case.

| Current surface | Exact proposition or problem | Disposition for successor product |
|---|---|---|
| `classification.type` | overloaded asserted tag | **REPLACE** with typed profile/predicate claims; preserve as `legacy_asserted_type` in migration evidence |
| `classification.profile` | checker-profile name, absent on all v1 rows | **REPLACE** with released claim-profile id plus exact subject; never infer for field-less rows |
| `modular@v1` in rulesets 0.1/0.2 | historical pseudo-unitary modular branch | **KEEP IMMUTABLE AS HISTORY**; add a successor ruleset rather than editing it |
| discovery `modular_category` | modular ribbon child | **KEEP** after product release and exact child identity binding |
| discovery `compatible_unitary_ribbon_category` | one compatibly unitary ribbon child | **KEEP** after product release and atomic child witness |
| absent UMTC join | same ribbon child is modular and compatibly unitary | **ACCEPTED, IMPLEMENTATION OPEN** under ADR 0026 with an exact same-child conjunction obligation |
| `derived.twist_h` | numeric sorted twist display/fingerprint | **DEMOTE** to non-authoritative materialized view; never identity/equality evidence |
| exact twist, Gauss, and central-charge fields | exact ribbon/modular-child invariants | **KEEP**, typed by child, conventions, and source presentation |
| `pseudo_unitary` | intrinsic global-dimension equality | **KEEP** on the fusion parent with exact evidence |
| `unitarizability` | currently conflates parent and child questions | **REPLACE** by `parent_unitarizability` and typed `child_compatible_unitarity` per ADR 0022 |
| `spherical_structure` / `ribbon_structure` on a parent row | existence diagnostic for a distinguished child | **DEMOTE/MIGRATE** to explicit child-existence and child-identity claims; not a child census |
| Müger-center kind and simple labels | exact double-braiding center | **KEEP** on the braided parent; modularity remains a ribbon-child profile claim |
| `characterization.families` | external GHY fingerprint matches | **MOVE** losslessly to source-local validation edges |
| `kac_common_mode` | common-generation dependence | **REPLACE** Boolean with typed shared-provenance evidence; retain every source occurrence |
| `novel_candidate` / `NOVEL` | finite catalogue no-match | **DEMOTE/RENAME** to versioned diagnostic no-match; forbidden as product class or novelty verdict |
| R5 `rank` | number of simple objects | **KEEP** on based ring/category spine |
| R5 `FPdim` | total FP dimension, currently ambiguously named | **RENAME** `fp_global_dimension` |
| R5 quantum dimensions | FP dimensions on this branch | **RENAME/TYPE** as `simple_fp_dimensions`; keep ribbon categorical dimensions separate |
| `pointed`, `integral`, `self_dual`, `commutative_fusion` | exact fusion-rule predicates | **KEEP** with definitions and evidence |
| `weakly_integral` | standard total-FPdim property via equivalent per-simple-square test | **KEEP/REDEFINE PRECISELY**; record definition and theorem-backed criterion separately |
| `abelian` | pointed with commutative Grothendieck ring | **RENAME** to the exact algebraic predicate; display alias optional |
| `has_fermion` | order-two invertible simple with twist `-1` | **KEEP/TYPE** on an exact ribbon child and identify the simple object |
| `has_condensable_boson` | only an order-two twist-`+1` simple is checked | **RENAME** primitive; add condensable-algebra claim only with algebra/theorem evidence |
| `factorization.prime` | no proper nontrivial modular subcategory | **KEEP AS TARGET**, but require exhaustive persistent certificate on modular child |
| `factor_labels` | presentation labels of one detected subcategory | **REPLACE** with exact subcategory, centralizer, and product-equivalence identities |
| `twist_galois_signature` | twist-multiset cyclotomic fingerprint | **RENAME/TYPE**; never a categorical Galois orbit by itself |
| `named_family` | fusion-rule pattern, construction, or no-match string | **SPLIT** into pattern evidence, construction edge, external label, and no-match diagnostic |
| symmetry family/member/origin identities | exact internal construction provenance | **KEEP** as construction edges after released validation and exact category merge |
| GH match grades and closed-loop fields | external validation evidence | **KEEP IN ANNEX**, never intrinsic classification or product lineage |

## 7. Minimum Stage-I atlas contract

### 7.1 For one discovery candidate

A candidate may be admitted at the exact profile it claims without running an
unrelated global classification programme. It needs:

1. one exact parent/refinement-child identity and complete coordinates for the
   claimed local profile;
2. all profile-ancestor checks from the released DAG;
3. fresh independent replay;
4. exact candidate-centered equivalence and reference disposition for any
   novelty claim; and
5. typed R5 claims only for properties actually asserted in the result.

If the desired claim is `MTC_pseudounitary`, the unimplemented UMTC join does
not block it. If the desired claim is UMTC, implementing and satisfying the
accepted same-child modular/unitary join is a genuine blocker. A finite
family-catalogue no-match can prioritize the candidate but contributes no
novelty authority.

### 7.2 For product genesis and external-union validation

Before the clean own-DB restart, the project needs:

1. the accepted open-world atlas semantic model from ADR 0025 and the accepted
   Stage-I primary-data/core-characterization contract from ADR 0027;
2. a successor append-only profile/ruleset registry implementing the accepted
   same-child UMTC join from ADR 0026;
3. typed claim and edge schemas with exact subject/equivalence/evidence fields;
4. product-authoritative validators and a single guarded writer;
5. a lossless migration disposition for every legacy classification,
   `derived`, characterization, source tag, and index occurrence;
6. re-verification or explicit historical-review status for every old profile
   assertion;
7. migration of all GHY family tags to the validation annex;
8. independent regeneration of product construction edges from internal
   constructors or checked theorem applications;
9. rebuilt indexes that expose asserted history separately from effective
   current claims; and
10. negative tests for source leakage, parent/child confusion, false UMTC
    joins, fingerprint identity, relation-equivalence confusion, and silent
    no-match-to-novelty promotion; and
11. the ADR 0030 no-ingest pre-genesis qualification campaign over all three
    complete source-local inventories, with exactly-once route accounting and
    no known release-blocking solver/verifier defect left unexplained.

This minimum does **not** require autoTQFT to solve the unknown global
classification of modular categories, implement every property in the
literature, or force every stronger R5 research lane into one-object discovery.
The open registry lets later predicates and theorem domains be added without
changing existing meanings.

## 8. Human decision docket

These are rule decisions, not conclusions silently made by this audit. MC-1
through MC-6 have now been accepted.

1. **MC-1 — Atlas semantic model — ACCEPTED 2026-07-28.**
   [ADR 0025](../decisions/0025-open-world-faceted-modular-category-atlas.md)
   establishes the open-world faceted model: profile claims, intrinsic
   predicates, construction edges, relation edges, theorem-domain records,
   and epistemic/provenance state; it prohibits an exhaustive named-class tree
   and complement classes such as `NOVEL`.
2. **MC-2 — UMTC profile join — ACCEPTED 2026-07-28.**
   [ADR 0026](../decisions/0026-same-child-umtc-profile-join.md) defines
   `unitary_modular_tensor_category` as the same canonical ribbon child
   satisfying both modularity and child-compatible unitarity, with an explicit
   exact same-child obligation.
3. **MC-3 — Stage-I core characterization vocabulary — ACCEPTED 2026-07-28.**
   [ADR 0027](../decisions/0027-stage-i-core-characterization-vocabulary.md)
   retains complete exact `N/F/R` and refinement coordinates as the primary
   category data, freezes subject-typed core invariants and predicates for
   Stage-I product rows, and keeps stronger R5 work as rigorous non-core
   enrichment rather than deleting it or making it a local-profile gate.
4. **MC-4 — Physical claim storage — ACCEPTED 2026-07-28.**
   [ADR 0028](../decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md)
   separates spine identity, primary coordinates, immutable scientific claims,
   nonterminal assessments, evidence, and assembled record revisions; inline
   object sheets and SQL remain deterministic derived views. This storage
   decision does not alter MC-1 through MC-3 semantics.
5. **MC-5 — Construction and relation ontology v1 — ACCEPTED 2026-07-28.**
   [ADR 0029](../decisions/0029-stage-i-construction-and-relation-ontology-v1.md)
   admits only registered role-typed immutable edge propositions, resolves
   exact equivalence through identity, requires complete exact coordinates for
   category-level construction, reverse, and Deligne-product claims, and keeps
   external mappings in the validation annex. Deferred relation families and
   absent edges remain unknown rather than false.
6. **MC-6 — Legacy migration and public-query policy — ACCEPTED 2026-07-28.**
   [ADR 0030](../decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md)
   separates legacy identity and semantic dispositions, makes
   `current_admitted` the default public science view while retaining distinct
   history, assessment, and validation-annex views, and fixes the validation
   sandwich: no-ingest three-source qualification, empty-state source-blind
   genesis, then post-freeze record-level union comparison.
   [ADR 0031](../decisions/0031-native-profile-external-record-reproduction-and-union-closure.md)
   completes MC-6's final-union rule: every record receives a native claim
   profile; complete exact blind-product witnesses reproduce its authenticated
   assertions; exact category mapping and compatibility-fiber exhaustion stay
   separate; and zero unresolved records remains mandatory without weakening
   the exactly-once product equivalence contract.

## 9. Recommended implementation order after the decisions

1. MC-1 through MC-6 are accepted in ADRs 0025 through 0031. Implement their
   registered profiles and schemas without altering the accepted scientific
   semantics.
2. Add a successor ruleset/profile registry; do not edit rulesets 0.1 or 0.2.
3. Define typed claim, construction-edge, relation-edge, theorem-domain, and
   validation-annex contracts, including native-profile reproduction,
   field-comparison grades, exact mapping, compatibility-fiber status, and
   source-integrity dispositions.
4. Move release-facing R5 production onto the exact Julia authority and add an
   independent persistent replay; retain `characterize.py` only as a clearly
   diagnostic compatibility path until retired.
5. Correct and reference-bind the weak-integrality, boson, factorization,
   Galois-fingerprint, family-pattern, and exact based-ring-key propositions.
6. Implement MC-4 and MC-5 with adversarial subject/equivalence tests.
7. Generate an all-root identity and semantic legacy disposition without
   editing canonical history; dry-run and independently replay the remint and
   all four public views.
8. Run the complete no-ingest three-source-union-driven solver/verifier
   qualification campaign. Resolve every unexplained executable-path defect
   without weakening the proposition; retain genuinely underdetermining
   source records under their exact nonterminal mapping status.
9. Execute the empty-state source-blind genesis, freeze it, perform record-level
   three-source native-profile validation, separately report exact category
   mappings and dossier dispositions, close every in-scope residual, and
   repeat the complete blind-build/post-freeze-validation gate. The product
   itself remains exactly once under its released equivalence.

The GHY residual-resolution rule and any external-error dossier remain separate
source-annex decisions. They may supply validation edges after their own strict
review, but they neither define this atlas nor alter the accepted MC-1 through
MC-6 semantics.

## 10. Audit verdict

The project has not taken a wrong scientific direction; it has outgrown an
early flat classification schema. The exact verifier and accepted ADRs already
contain most of the necessary semantics. The remaining risk is primarily at
the persistence and public-query boundary, where historical tags can still be
read as current mathematical classes and where external fingerprints can still
occupy a product-shaped family field.

The next action is implementation of the accepted successor registry, claim
and edge contracts, semantic all-root inventory, public views, and validation
qualification gate. No current compatibility field or query acquires
authority in the meantime. Expanding the atlas to every known family before
the Stage-I core closes would be scope drift; refusing a necessary predicate
merely because it is difficult would be equally unsound.
