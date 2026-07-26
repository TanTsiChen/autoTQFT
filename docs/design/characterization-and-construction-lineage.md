# Characterization, derived facts, and construction lineage

**Audience:** verifier, knowledge-base, symmetry-lane, and validation builders
**Status:** design review; semantic split fixed by existing authority
boundaries, physical schemas still open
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

## Migration obligations

Before the one-shot genesis supersession wave:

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

## Open physical-schema decisions

- whether typed claims live inline, in a canonical claim ledger, or in
  content-addressed artifacts referenced by entries;
- whether cheap deterministic quantities are materialized in entries or only
  in the derived index;
- the construction-edge subject hierarchy for category versus richer TQFT
  presentations; and
- the exact migration map for every historical `derived` key.

These storage choices remain replaceable. The semantic split and
product/annex boundary do not.
