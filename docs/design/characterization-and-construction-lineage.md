# Characterization, derived facts, and construction lineage

**Audience:** verifier, knowledge-base, symmetry-lane, and validation builders
**Status:** design review; semantic split, normalized claim storage, edge
ontology, legacy disposition, and public-view policy fixed by ADRs 0025,
0028–0031; the proposal-only profile/core-vocabulary registry and typed
claim/assessment/attempt record mechanism are implemented, while released
validators, writers, edges, migration, views, and product activation remain
open
**Owner:** `T-KB-CHAR`
**Purpose:** remove the ambiguous catch-all `characterization`/`derived`
placement before the genesis migration

## Audit finding

The 2026-07-26 canonical snapshot contains 5,560 object files:

- 5,235 `kb-entry@v1` and 325 `kb-entry@v2`;
- 69 entries with `characterization`, all legacy GH-derived family tags
  written by `kb_ingest.ingest_families` at fingerprint-match strength;
- 5,029 entries with `derived`, including 200 v2 entries;
- 18 v2 entries with nonempty history;
- 225 v2 entries with null `gauge_class`; and
- all 325 v2 entries with null `spine_id`.

The v2 JSON schema currently permits optional opaque `characterization` and
`derived` objects. Existing design prose alternatively places
characterization in the envelope, typed payload, or spine. None is a valid
single destination because the names conflate different scientific subjects
and evidence levels.

## Required semantic split

| Kind | Scientific subject | Product treatment |
|---|---|---|
| intrinsic category property | exact category spine under the released equivalence | typed R5 claim, with checker/evidence and precise scope |
| braided, pivotal, spherical, balanced, ribbon, or unitary-dependent property | the corresponding refinement child, not an unrefined parent | typed profile-specific claim |
| presentation-derived exact quantity | the precise typed presentation and conventions from which it was derived | typed derived claim or reproducible materialized view; never an unscoped envelope blob |
| construction/family lineage | a parameterized construction or richer TQFT presentation linked to the category spine | first-class construction edge; multiple lineages may target one spine |
| external-source family label or fingerprint match | one source-local record and validation mapping | validation annex only; never product characterization |

A family name is not automatically an intrinsic category property. A WZW,
quantum-group, coset, gauging, or condensation presentation can retain global
form, level, anomaly, central-charge lift, or realization-seed information that
does not survive a category-only merge. Conversely, a proved categorical
property must not remain duplicated on arbitrary labeled members of an
equivalence orbit.

## Authority rules

1. R5 characterization remains part of the exact complete-and-verify engine.
   Each promoted fact names its proposition, subject type, premises, checker,
   assurance grade, and evidence.
2. A derived cache is not evidence. It is either reproducible from pinned
   claims and presentations or retained as an explicitly graded claim.
3. Construction lineage is many-to-one and never participates in object
   deduplication by name or modular fingerprint.
4. External GH/Kac/AnyonWiki assertions stay source-local. The current 69 GH
   fingerprint tags are debug-era validation data and must migrate to the
   annex, not to product spines.
5. A mathematically identical family name may appear in the blind product only
   when our own frozen constructor or proof establishes the construction edge;
   the external source is then comparison evidence, not its provenance.
6. Category-spine equivalence does not merge richer TQFT presentations or
   transfer realization seeds without the relevant profile-level equivalence
   proof.
7. External native-profile reproduction is a validation-annex claim, not
   product characterization or category identity. A source record may be
   reproduced by several exact product categories while those categories
   remain distinct spines; the product itself still has one spine per exact
   equivalence class.

## Migration obligations

Before archival disposition and the independent empty-state genesis:

1. inventory every current `characterization` and `derived` shape and bind each
   row to one semantic kind above;
2. freeze typed claim/edge contracts and their allowed subjects;
3. route source-derived tags into the validation annex with their original
   source record, match level, and common-mode provenance;
4. independently regenerate product construction edges from the internal
   symmetry/construction manifests;
5. migrate refinement-dependent and intrinsic facts to the correct subjects;
6. make opaque catch-all fields invalid in the released entry schema, or
   restrict them to typed references whose targets validate;
7. rebuild the derived index and verify that no information or occurrence was
   silently dropped; and
8. add negative tests for source-to-product leakage, parent/child subject
   confusion, fingerprint-as-identity, and lineage transfer across a
   category-only collision.

## Physical-schema status

[ADR 0028](../decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md)
fixes the canonical storage boundary: typed scientific claims live in an
immutable normalized claim ledger, primary coordinates and larger witnesses
remain immutable content-addressed artifacts, and object-centric summaries are
deterministic assembled views. Cheap deterministic quantities may be exposed
in those views, but the view is not their scientific authority.

[ADR 0029](../decisions/0029-stage-i-construction-and-relation-ontology-v1.md)
fixes the edge boundary: construction and category relations are registered,
role-typed immutable propositions on exact endpoints; exact equivalence resolves
identity; and external mappings remain validation-annex records.

[ADR 0030](../decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md)
fixes the remaining migration and public-view boundary. The ADR 0023 all-root
inventory must enumerate every historical `classification`,
`characterization`, `derived`, family, relation, profile, and index occurrence
as a semantic item separate from any identity remint. Each receives one
explicit current, derived-view, annex, historical, invalidated, diagnostic, or
unresolved disposition; genesis requires zero migration-unresolved item, while
mathematical unknowns may remain honestly historical-only. Product-scope and
external-union obligations still require independent current evidence.

[ADR 0031](../decisions/0031-native-profile-external-record-reproduction-and-union-closure.md)
fixes the external validation semantics used by those views. Every source
record has an immutable native claim profile; reproduction from a complete
exact blind-product subject, exact category mapping, compatibility-fiber
coverage, scientific error, and source integrity remain distinct annex claims.
This non-identifiability never relaxes exactly-once product category identity.

The successor default query is `current_admitted`; historical assertions,
nonterminal assessments, and the validation annex are separate opt-in views.
The old flat classification and opaque catch-all fields retain only
compatibility or historical authority.

The current implementation slices are proposal-only. The
`prototype/atlas_profile_registry.py` registry and its JSON/schema make the
accepted subject/profile DAG, same-child UMTC conjunction, open-world
semantics, six predicates, and seventeen subject-typed data definitions
executable. Ribbon now has both the balanced and induced spherical exact-parent
premises; the discovery obligation graph consequently includes the pivotal /
spherical branch for a ribbon claim. The immutable ADR 0023 proposal-4 identity
registry was not edited: `prototype/identity_domain_registry_successor.py`
binds its portable content hash and supplies one successor resolution surface
for the new Atlas identities. Old artifacts therefore retain their old registry
binding and are not silently rekeyed.

`prototype/atlas_subject_artifact_registry.py` declares proposal identity,
parent-extractor, required-artifact, endpoint/common-parent, and metric
same-child policy tokens for the N -> F -> R, F -> pivotal, and
R + induced-pivotal + Drinfeld-lineage -> balanced paths.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
This is a profile-specific checklist, not a global "some nonempty artifact" heuristic
and not yet an unambiguous released validator specification: exact extractor
paths, role coalescence/cardinality, connected additional-artifact semantics,
and content-bound validator/verdict bindings remain open. The real scalar Z3
fixture control remints spherical and ribbon wrapper identities with no copied
coordinates and structurally checks its stated parents/lineage; it is not an
independent F/R or Drinfeld derivation.

The human-reviewed ribbon identity rule is now frozen at proposal v2. Its
mathematical subject key is exactly the balanced child plus the induced
spherical child. Drinfeld lineage is not an identity coordinate: it is a
separate mandatory exact relation/admission premise, so alternative valid
proof histories cannot split one ribbon category. Minting and validation still
replay the complete convention-locked lineage and its exact balanced,
induced-pivotal, and spherical endpoints. The compatibility-only v1 remint
first matches every old key reference, including lineage, against that
validated artifact and only then produces the unique v2 identity. The
superseded v1 profile is not current, and neither proposal version has product
authority.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->

The separately bound `prototype/atlas_claim_contract_registry.py` and
`prototype/atlas_claim_record.py` add collision-safe logical claim keys
(`CK`), proved-value claims (`CL`), nonterminal epistemic assessments (`AS`),
operational attempts (`AT`), and exact evidence-replay results (`ER`). A false
value is a proved exact value, never an absence, timeout, failed attempt, or
unresolved assessment. Within a caller-supplied proposal record set, same-key
equal values are retained and unequal values produce a structural exclusive-
value conflict candidate even when one record nominally supersedes another.
It becomes a scientific conflict only after both CLs have guarded admission
and current-validity receipts. Required profile references and the
same-ribbon-child UMTC identity join are mechanically checked relative to the
supplied proposal callbacks; those callbacks have no admission authority.

Evidence replay binds the complete claim key and exact value, method, primary
artifacts, and exact semantic projection of every premise. It does not copy a
premise's entire evidence history into each descendant replay result: the
enclosing claim retains the complete premise identity and reruns the supplied
proposal callbacks over its referenced evidence. A declared logical locator token, rather
than an absolute machine path, is resolved by a caller-supplied proposal
callback; it is not yet a released, content-bound locator registry. Each
record currently requires exactly one reference intended to name an assurance
bundle. The proposal mechanism does not yet prove that the referenced object
is an `AB` identity or validate its internal support/accounting closure;
independent proof paths are intended to produce independent compatible CL
records after that validator exists.
The semantic projection removes ER-local copying of premise evidence, but the
logical CL graph still contains complete parent envelopes.
`prototype/atlas_claim_bundle.py` supplies a proposal-only physical codec. A
fully tagged exact-JSON wire language avoids in-band sentinel ambiguity; each
reachable complete envelope is physically stored once; bundle-local ordinals
have no scientific semantics; and hashes are integrity/lookup aids only. A
`root_index` records caller-selected roots, while `logical_item_index` and a
layout-neutral digest account for every reachable CL/AS/AT envelope. Public
unpack performs a fresh canonical-pack closure audit. This proves only the
internal physical closure of the supplied bundle: an independently replayed
expected-item manifest/run receipt must still prove that the producer did not
omit an entire run output, and typed CL/AS/AT validators must still establish
scientific validity before admission.

The validity audit also fixes the next contract boundary. A claim is not VALID
merely because no event exists: an exact guarded-writer admission/release
receipt establishes the baseline. Validity, lifecycle, byte availability, and
current-policy coverage remain separate axes. The present one-reference rule
is only the intended slot for a future complete assurance bundle; it is not
that validator. Independent proof paths will be independent compatible CLs. A future
validity event must bind one exact target envelope, predecessor/head,
transition, cause and complete impact proof; sibling heads, no-op transitions,
timeouts, retractions, and nominal supersession cannot silently invalidate a
scientific claim.

None of these slices can self-release, issue a product verdict, or write the
KB. MC-4 still requires released subject/primary-artifact and assurance-bundle
validators, a release-manifest-bound logical locator/parser/replayer chain,
content-bound proposition validators, exact validity/dependency/lifecycle,
availability, and policy-coverage events and folds, expected-run manifest
comparison, a complete lossless mapping of every existing operational outcome
(including resource and runner states), assembled-revision integration, and a
guarded writer. MC-5
then supplies released role-typed,
higher-arity construction/relation edges; MC-6 applies the resulting record and
edge contracts to the complete real legacy-root census, dispositions, remint,
and separated public views. These steps may proceed in bounded parallel where
their inputs are frozen, but no persistent edge, disposition, or product view
may bypass the unfinished MC-4 authority chain.
