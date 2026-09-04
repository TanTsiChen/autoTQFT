# Characterization, derived facts, and construction lineage

**Audience:** verifier, knowledge-base, symmetry-lane, and validation builders
**Status:** accepted claim-scoped design under ADRs 0025 and 0028–0033. The
retained proposal mechanisms are not the live theory architecture, released
validators, writers, citable product views, or product authority. Current
priority and implementation state are owned by the [roadmap](../ROADMAP.md).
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

## Physical-schema contract and retained claim-scoped snapshot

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

[ADR 0033](../decisions/0033-global-selected-run-edge-catalog-assembly.md)
fixes their conflict and assembly boundary: the CL remains the edge-record
identity; every key selected by one finite run has an exact CL/AS/AT
disposition and enters one global conflict fold; equal proofs remain separate;
unequal outputs block; product and external-annex projections are disjoint;
and selected-run accounting does not claim universal relation completeness.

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

The retained implementation slices are proposal-only. The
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
and not yet a released validator specification. ADR 0032 and subject/artifact
proposal v10 now
separate local from mechanically compiled effective roles, require at least
one validated instance per role without an arbitrary upper bound, retain and
validate every distinct supplied artifact, restrict coalescence to exact
role/subject/endpoint obligations, and keep connected additional artifacts
non-substitutive. Roles bind exact-value applicability: a positive UMTC's
effective roles explicitly contain balanced coordinates and the compatible-
unitary metric, while a proved negative needs affirmative negative evidence
instead of that positive witness. Exact content-bound extractor
paths and released validator/verdict bindings remain open. At the proposal CL
boundary, typed caller-supplied callbacks now validate each registered
artifact instance, same/direct-parent subject binding, and connected
additional-artifact relation; complete value-applicable role coverage and all
distinct alternatives are retained, while duplicates and substitution are
rejected. The real scalar Z3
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

The retained `prototype/atlas_claim_contract_registry.py` is a legacy
contract datum used by the still source-bound upstream CR-1 differential; it is
not the current claim, release, or product path.

The physical DAG codec remains because upstream flat CR-1 candidate records
and historical artifacts bind its exact source and schema bytes. It has no
scientific, writer, or product authority and will be considered only with that
larger source-closed CR-1 cluster. The obsolete downstream scalar/A1 release
Runtime and its projection/audit graph were removed in P1-R74 rather than
refreshed.

P1-R73 retired the separate proposal-only MC-4 claim-record/state layer after
its claim, admission, validity, dependency-impact, and assembly controls
passed. The cluster had no current scientific consumer, released validator,
gate entry, writer, or product authority. Its executable history remains in
Git; no stored category or database was rewritten.

The proposal-only MC-4 release/assembly and MC-5 edge
registry/record/catalog layers were retired in the same P1-R73 cluster. Their
positive A1 control had merely rewrapped an already complete N/F/R,
pentagon/hexagon, and ordinary-identity result. Those scientific S1 controls
remain and pass without the retired edge projection. A later human-selected
product increment must start from live retained results and implement only the
minimum content-bound claim/admission/current-view/writer path required by its
approved scope; it must not revive this proposal framework as compatibility
plumbing.

The former proposal-only MC-6 public-view/count mechanism and its private
policy registry were retired after their synthetic controls passed but a
whole-consumer audit found no real-root run, current caller, retained result,
released component, writer, or product authority. The accepted ADR 0030 keeps
the historical semantics. P1-R110 also retires ADR 0023's separate
proposal-only `migration_universe` scanner after its synthetic all-root control
passed but no current or product consumer was found. ADR 0023's zero-omission
requirement remains binding: a later human-approved product increment must
implement the minimum consumed scanner/disposition boundary over every real
authoritative root and bind its exact view/count scope to live retained results
and released validators; it does not inherit either retired proposal graph.

No current theory-side module can self-release, issue a product verdict, or
write the KB. MC-4/MC-5 product work remains unimplemented until a selected
scope supplies released content-bound validators, complete operational-outcome
accounting, conflict/current-view semantics, and the actual guarded product and
annex writers. This open product work is outside the rapid verified-search
critical path and cannot be satisfied by restoring retired proposal code.
