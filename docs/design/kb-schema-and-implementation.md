# KB schema & implementation design

**Audience:** engineering contributors
**Status:** adopted historical design with successor claim/edge and
migration/query/external-union boundaries from ADRs 0028–0033; proposal
claim/edge/disposition/view mechanisms implemented, released product authority
deferred
**Purpose:** the concrete entity model, file/table structures, identity design, and write mechanics
of the knowledge base — the level below the ADRs' principles.

## 1. Entity model (domain-driven)

Theory domain:

| Entity | What it is | Identity |
|---|---|---|
| `FusionRing` | the N tensor (labels, duals, rank) | ring id (corpus-relative) + iso-class relation |
| `Categorification` (F-object) | (ring, F-table) | entry id (labeled, pre-dedup) → spine membership |
| `BraidedObject` (R-object) | (F-object, R-table); child of an F-object | entry id + `parent` → spine membership |
| `SpineObject` | the canonical object: an `Aut(N) ⋉ Gauge` orbit — the catalogue entry per ADR 0016; exact-equivalent presentations merge, while nonidentity operations use released typed edges | **spine id = content hash** per ADR 0016 D5 (canonical N + the orbit's invariant vector [+ R-orbit invariants for children]); representative chosen deterministically |
| `ModularStructure` | fingerprint-level object (rank, twist multiset, c, optional S) — what external DBs list without F/R | exact rational fingerprint |
| `ConstructionPresentation` | an internally specified parameterized construction or richer TQFT presentation linked to its exact category output | released construction profile + complete canonical parameters and conventions |
| `FamilyManifest` | one finite or theorem-scoped set of construction presentations with separate coverage semantics | content-bound manifest identity; never inferred from the existence of one construction edge |
| `EdgeCatalogScope` | the exact required/optional edge keys and proof-support keys selected by one finite run; not a universal relation census | independently replayed content-derived scope identity |
| `EdgeCatalogRevision` | one global conflict-free current view of all selected edge CLs plus AS/AT disposition, support claims, gates, and product/annex projections | immutable content-derived revision with closed supersession history |
| `MigrationOccurrenceDisposition` | one reviewed identity- or semantic-occurrence treatment over an exact ADR 0023 MUI; never current-claim authority | exact occurrence, kind, disposition, successor links, review evidence, and validator component |
| `MigrationDispositionManifest` | the exactly-once disposition of every MUI in one bound all-root universe | immutable zero-omission set; zero unresolved is a separate genesis-ready condition |
| `PublicQueryScope` | the independently replayed complete record selection for one frozen product/migration snapshot | exact current, assessment, and annex selections plus content-bound validator components |
| `PublicViewSnapshot` | deterministic mutually scoped current/history/nonterminal/annex projections | exact query scope plus migration manifest; never a second claim authority |
| `PublicCountReport` | true/false/unknown/conflict count for one exact claim over one declared finite subject domain | exact view snapshot, theorem/domain manifest, complete subject partition, and admitted support |
| `Profile` | an axiom set of the open registry (ADR 0011) | registry key + version |

Evidence domain: `Run` (engine pins + code commit + artifact sha), `Verdict` (one check outcome:
type, outcome, run, seq), `Event` (append-only change), `Artifact` (content-addressed file).
Source domain: `Source` (AW/GH/Kac + version pins), `SourceEntry` (one external-DB row + raw hash),
`NativeClaimProfile` (complete source-derived assertion/integrity inventory),
`ExternalReproduction` (record to exact blind-product subject at the native profile), and
`ExternalCategoryMapping` (the separate stronger exact-identity claim).
Realization domain (R phase): `Model`, `RealizationEdge` (model × spine × numerical evidence × grade).

**Three hard design points forced by the domain:**

1. **Identity is layered but exact equivalence must collapse presentations:** labeled tables and
   gauge representatives resolve into one `Aut(N) ⋉ Gauge` spine under the selected released
   profile. `orbit_with` is identity evidence, not a relation between released objects. Adjacent
   operations such as reverse remain registered typed edges; Galois, opposite, Witt, and Morita
   relations gain no authority until their own profiles release. Fingerprints remain only a
   matching layer.
2. **A fingerprint match is EVIDENCE, never equality** (Mignard–Schauenburg): every match row
   carries `level ∈ {fingerprint, S-matrix, ring-iso}`; nothing in the schema permits silently
   treating fp-equality as object-equality.
   <!-- scientific-ref: Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2 -->
3. **Assembled object views vs check-granular evidence:** historical entries keep a materialized
   summary, but the successor product follows ADR 0028: immutable typed claims and evidence-bearing
   assessments are canonical, an immutable assembled revision closes their references, and the
   object-centric sheet is a deterministic view. A view or event fold cannot become a second
   scientific authority.
4. **External reproduction is not product identity:** every product category occurs exactly once
   under its released exact equivalence. One underdetermining source record may have several
   native-profile reproduction edges to distinct spines without merging them or acquiring an exact
   category mapping. Record disposition, mapping, compatibility-fiber coverage, scientific error,
   and source integrity remain separate annex records and public counts.
5. **Edge conflicts are global by logical key, not local by endpoint spine:** the edge CL is the
   edge-record identity. A selected finite run places all values for one exact edge key into one
   global fold, retains equal proofs, blocks unequal outputs, and only afterward separates product
   construction/relation edges from external validation-annex mappings. The scope closes that run's
   item accounting and does not claim all possible relations have been enumerated.
6. **Migration accounting, current authority, and public projection are different operations:** an
   identity remint or semantic disposition preserves and explains a legacy occurrence but cannot
   admit a current claim. The current view is populated only from an independently validated
   product snapshot; migration occurrences project to history, nonterminal, or annex. A count is
   scientific only relative to an explicit finite subject domain and exact epistemic-state fold.

## 2. Canonical layer (git text; ADR 0014)

```
kb/
├── registry/profiles.json        the open profile registry, materialized (axiom sets, versions)
├── rings/<ring-id>.json          FusionRing records (N payload; ring-level verdict summary)
├── objects/<entry-id>.json       historical/debug F- and R-object ENVELOPE + TYPED PAYLOAD
│     envelope: id, phase, spine, parent, classification, grades, provenance, history;
│               successor product revisions reference normalized claims/artifacts per ADR 0028,
│               while the current opaque characterization/derived fields are migration-only
│     payload:  "object_schema": "umtc-v1" (F/R algnum tables) — new profiles arrive as NEW
│               payload types ("umtc-mult-v1", "super-v1", …), never breaking old entries
│     NORMALIZATION (a deliberate deviation from naive per-record self-containment): a CHILD
│     record (an R-object) stores its OWN payload (R) + a parent reference + the PARENT PAYLOAD'S
│     sha256 — never a copy of the parent's F-table (512 braidings × a 343-entry exact table
│     copied 512× is noise, not auditability). "Self-contained" is defined at the OBJECT-CHAIN
│     level: child + its parent chain, integrity pinned by the payload hashes.
├── spine/<spine-id>.json         historical members[], generic relations[], minted_by surface;
│     successor revisions reference normalized claims plus role-typed construction/relation
│     edges under ADRs 0028/0029; external-source mappings never enter the product spine
├── sources/manifest.json         source pins (SHIPPED at repo root as sources/manifest.json,
│     not under kb/ — the drawn placement here is the original sketch)
├── events.jsonl                  append-only state transitions, run-pinned (exists)
└── validity_events.jsonl         append-only evidence-validity assessments, payload- and
                                  evidence-byte-bound (exists)

kb-real/   (R phase; same pattern: models/, edges/, events.jsonl; numerical-scoped bar)
```

Conventions: sorted keys, no timestamps, content-derived hashes → unchanged inputs re-emit zero
diffs. Sharding: `objects/` splits by ring prefix when counts demand; oversized payloads
(multiplicity-era F-tensors) move to content-addressed blobs referenced by sha (ADR 0003).

The characterization/derived semantic split and genesis migration are owned by
[`characterization-and-construction-lineage.md`](characterization-and-construction-lineage.md).
The successor normalized claim ledger and assembled-view boundary are fixed by
[ADR 0028](../decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md).
The role-typed construction/relation and validation-annex edge ontology is
fixed by
[ADR 0029](../decisions/0029-stage-i-construction-and-relation-ontology-v1.md).
Its global selected-run conflict and assembly boundary is fixed by
[ADR 0033](../decisions/0033-global-selected-run-edge-catalog-assembly.md).
Legacy semantic disposition, separated public views, and the pre-genesis /
blind-genesis / post-freeze validation order are fixed by
[ADR 0030](../decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md).
Native-profile record reproduction, exact category mapping, compatibility-
fiber coverage, source-integrity disposition, and final-union closure are fixed
separately by
[ADR 0031](../decisions/0031-native-profile-external-record-reproduction-and-union-closure.md).

## Retained claim-scoped implementation snapshot

`prototype/atlas_profile_registry.py` and its proposal JSON/schema implement
the first executable MC-1 through MC-3 registry slice. It freezes the exact
subject/profile DAG, dual-parent ribbon path, same-child UMTC join,
open-world semantics, six core
predicates, and seventeen core data definitions without issuing a claim,
verdict, or KB write. It is intentionally incapable of self-release and does
not modify the append-only historical profile registry.
The immutable proposal-4 identity registry remains byte-for-byte unchanged;
the content-bound successor proposal resolves the currently enumerated Atlas
domains from a portable base hash. The subject/artifact contract declares
exact subject parents, required N/F/R/pivotal/balanced artifact types, their
exact endpoint/join profiles, and the compatible-unitary metric same-child
binding. Those relations are not enforced by released artifact validators yet.
The human-reviewed proposal-v2 ribbon identity binds only the exact balanced
and induced spherical children; convention-locked Drinfeld lineage remains a
mandatory exact relation/admission premise, not an identity coordinate. A real
scalar refinement fixture control remints spherical/ribbon view identities,
structurally checks both ribbon parents and lineage, and proves that a
superseded v1 proposal key remints only after every stored endpoint and lineage
reference agrees with the validated artifact. It does not independently
reconstruct F/R coherence, v1 is no longer a current registry profile, and no
wrapper has product authority. General primary-artifact value validators and
matrix support remain open.
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
`prototype/atlas_claim_contract_registry.py`,
`prototype/atlas_claim_record.py`, and their proposal schemas implement the
next MC-4 mechanism slice: immutable CK/CL/AS/AT/ER/AB records, exact Atlas-entry
binding, proposal-callback subject/dependency resolution, declared logical
artifact locator plus parser/replayer role separation, same-child profile joins, and
exclusive exact-value conflict detection. Each v2 CL/AS/AT record binds one
validated proposal-only AB v1. Its single evidence reference names one
self-contained complete proof-artifact package; the AB binds the exact
assertion and outcome, freshly replays the package bytes, verifies the
evidence/replay bijection, and checks layout-neutral support accounting.
Independent proof paths remain independent compatible records. This does not
establish expected-run output completeness, released validation, or admission.
Replay results bind
complete claim semantics while referring to premise proof records through
exact semantic projections. This removes ER-local duplication. The proposal
`atlas_claim_bundle.py` now stores the supplied complete-envelope graph as a
canonical collision-safe, fully tagged exact-JSON DAG pack. It separately
indexes declared roots and every reachable CL/AS/AT, checks a layout-neutral
contained-item digest, and rejects noncanonical/unreachable physical nodes;
hashes never decide equality and bundle-local ordinals never enter scientific
IDs. This internal accounting cannot prove that the producer supplied every
record expected from a run; the guarded writer must compare it with an
independently replayed expected-item manifest/receipt.
`atlas_claim_state.py` adds proposal-only exact validation-suite and
admission-receipt identities, a dependency-closed admission manifest with
monotone parent lineage, explicit predecessor-chained validity and lifecycle
events, complete current-manifest dependency-impact proofs, and a deterministic
state fold. It rejects no-op and sibling transitions, refuses removal of an
inherited receipt, requires impact recomputation when new dependents enter the
manifest, keeps lifecycle retraction from changing scientific validity, and
does not let an operational record alone establish terminal validity.
Transaction-local reuse compares complete canonical bytes and never persists a
verdict cache.
`atlas_release_gate.py` closes the next proposal mechanism boundary. An
independently replayed expected-run manifest names both the exact producer
roots and the complete logical CL/AS/AT closure; its receipt freshly unpacks a
physical bundle and requires exact equality of both sets. Availability and
current-policy coverage use separate exact, scope-specific predecessor chains.
No event means `NOT_ESTABLISHED`; no-op and sibling heads reject; neither axis
changes scientific validity. Availability covers all admitted historical
claims and each claim's complete AB/primary-artifact/dependency resource
closure. The current-policy manifest independently fixes a complete
object-scoped required/optional claim-key partition. Every active effectively
valid record is retained and must pass coverage, including records with
unequal exclusive values; a policy fold cannot select one preferred proof path
or resolve a scientific conflict. `atlas_assembly.py` performs that separate
exact-value fold, retaining all equal-value proofs and emitting typed conflict
groups for unequal values. Its assembled revision cross-checks every admitted
CL and in-scope AS/AT key against policy scope, proves that policy current
claims equal the complete ACTIVE/effectively-VALID state set, and binds the
complete normalized-edge history, state/availability/policy folds, expected
receipts, artifacts, and assembled supersession closure. A separately replayed
exact spine-scope manifest prevents producer-selected subset release. The
guarded-writer proposal requires exactly one active assembled head per expected
spine and returns `NO_WRITE_PROPOSAL_ONLY`; it never writes the KB.
`atlas_edge_profile_registry.py` and `atlas_edge_record.py` implement the MC-5
proposal semantics and MC-4 adapters. Exact endpoint roles, equivalence scope,
Deligne multiplicity, reverse-operation distinctions, construction witnesses,
and external mapping isolation are registry-bound; failed candidates remain
AT records. `atlas_edge_catalog.py` then binds one independently replayed
selected-run key partition, requires an exact CL/AS/AT disposition for every
selected edge key, reuses the complete MC-4 gates and global conflict report,
and emits disjoint current product-edge, external-annex, and non-edge-support
projections. Its immutable history requires one global active revision and
replays each predecessor with that predecessor run's exact proposal context.
The edge writer also returns `NO_WRITE_PROPOSAL_ONLY`; finite selected-run
closure does not assert universal relation completeness.

`atlas_migration_policy_registry.py` and `atlas_migration_views.py` implement
the proposal-only MC-6 boundary over the same ADR 0023 universe. The
content-bound proposal registry freezes the admitted profile and routing/count
semantics; callbacks under those profiles independently classify each MUI as
an identity or semantic occurrence. Immutable disposition records
carry exact review evidence and required successor references without granting
current authority; and one manifest proves exactly-once coverage. A separate
independently replayed record scope and deterministic fold build the four
public views. Current records cannot be supplied by migration projection,
annex/history leakage fails closed, and explicit-domain count reports require
current admitted support for both proved truth and proved falsity. The tests
use synthetic roots. Real-root census/disposition, released content-bound
classifiers and validators, exact count-domain membership and claim/support
correspondence, remint, citable snapshots, and product writers remain open.
The proposal registry does not itself content-bind or release a callback.

The slice remains explicitly non-authoritative pending released content-bound
subject/artifact/assurance/proposition/evidence/admission/state validators,
released availability/policy/expected-run validators, a complete lossless
mapping from all existing campaign operational
statuses into AT/AS records and the released guarded product writer. The
assembly/conflict/scope/writer-candidate code is proposal validation only;
released content-bound implementations remain open. No-event is not a VALID baseline, and lifecycle,
availability, policy coverage, and scientific validity remain orthogonal.

The discovery claim
registry now also encodes no-ingest external route qualification, both
scientific-coordinate parents of blind genesis, exactly-once product identity,
and the separation of native-profile reproduction from exact external
mapping. Released edge profiles and witnesses, guarded writers, assembled
views, real
migration dispositions, and product activation remain open.

## 3. Derived index (SQLite, uncommitted; rebuilt from canon)

```sql
entries(id PK, object_schema, phase, ring, rank, profile, class_type, spine_id, parent_id, payload_sha);
fingerprints(entry_id, rank, fp_rounded);            -- INDEX (rank, fp_rounded): the dedup hot path
verdicts(entry_id, check_type, outcome, run_sha, seq);
spine(spine_id PK); spine_members(spine_id, entry_id); spine_relations(a, b, relation);
families(spine_id, name, via, level, kac_common_mode);
source_entries(source, source_id, kind, raw_sha); union_members(fp_key, source_entry);
edges(model_id, spine_id, evidence_sha, grade);      -- R phase
```

Zero trust weight: every table regenerates from the canonical records; audits cite canon, query via
index.

This DDL describes the historical/debug index, not the successor public API.
Under ADR 0030, released queries select explicit `current_admitted`,
`historical_asserted`, `nonterminal_assessments`, or `validation_annex` views
from a citable snapshot. `class_type`, `class_type_asserted`, the committed
`index.json`, and arbitrary read-only SQL remain compatibility/debug surfaces
and cannot define a public scientific count or claim.

ADR 0031 requires the validation-annex view to keep source-record disposition,
field-comparison grade, native-profile reproduction, exact category mapping,
compatibility-fiber status, scientific-error dossier, and source-integrity
dossier in separate typed projections. A single green union flag or category
count cannot replace those projections.

## 4. Write mechanics

- **Committed narrow writers:** the current debug-era path uses `kb_ingest` — per change: append
  event → rewrite the entry (validated) → update the index (droppable). Evidence-validity
  corrections use `kb_validity`; they append a payload- and evidence-byte-bound assessment without
  rewriting the historical object. The successor writer must instead append the immutable records
  and assembled revision required by ADR 0028. Neither canon depends on the index.
- **Ids:** entry ids stay namespaced/readable (`AW:<ring>/<cat>`, `SOLVED:<ring>/<k>`,
  `…/R<j>` children); **spine ids are content hashes** minted by dedup runs (deterministic,
  label-independent — the anchor for realization edges, ADR 0015 D3).
  [Open point: production writes carry no external source tags (§7); whether
  `AW:`-namespaced ids remain valid for NEW writes after the supersession wave is
  an open question, not yet ruled.]
- **Evolution:** payload-version migration = a NEW record + `supersedes` pointer + an event; old
  records never mutate (errata, not erasure). A later counterexample likewise appends a validity
  event; current views fold it and retain the original assertion as audit history.
- **Legacy disposition:** identity remint and semantic migration are separate
  all-root items. Every legacy classification, characterization, derived,
  family, relation, profile, and index occurrence receives exactly one ADR
  0030 disposition. Zero migration-unresolved items is required at genesis,
  but it neither turns unknown mathematics into a false/true claim nor supplies
  product coverage.
- **Validation:** envelope schema + one schema per payload type + spine schema; jsonschema on every
  write.
- **Concurrency:** single-writer discipline now (events serialize); SQLite transactions arrive with
  the index; parallel ingestion workers, if ever needed, funnel through the event append.

## 5. Build plan (gap → wave)

| Missing piece | Lands with |
|---|---|
| `spine/` + spine-id minting + `kb_index.py` (the DDL above) | LANDED (spine canon wave; kb/spine/ + kb_index.py exist) |
| `rings/` records under kb/ | a small standalone wave (still missing; the self-enumerated lists ship at repo-root `rings/`) |
| `registry/profiles.json` | LANDED (kb/registry/profiles.json, rules@0.1) |
| explicit `object_schema` payload field | additive schema patch (with the spine wave) |
| `sources/manifest.json` | LANDED at repo root (task #41) |
| `kb-real/` + `edge@v1` | the R phase (designs reuse this document; now Track R of Stage I) |

## 6. Independent-review refinements (2026-07-20)

- **Two-canon vs one-canon-two-lanes (ADR 0015 revisit trigger):** the load-bearing requirements
  are per-claim lane tagging, one-way trust, separate schema families/namespaces, and big numerical
  artifacts out of git — all satisfiable by EITHER architecture. The two-canon choice stands for
  its option value (kb-real needs no design until the R phase), with an explicit revisit trigger:
  if cross-canon global ordering / referential integrity becomes a real problem early in the R
  phase, collapse to one canon with two lanes WHILE kb-real is small (cheap then, expensive later).
- **Citable releases:** a live view is not citable. The release mechanism is a VERSIONED SNAPSHOT
  EXPORT of the unified view at milestones ("autoTQFT DB vX") — a first-class deliverable alongside
  the living canon.
- **Envelope stability is aspirational, not frozen:** the envelope evolves slowly and additively
  (grades gained keys twice this week); the payload evolves structurally. The distinction is
  evolution RATE and breakage, not immutability.
- **The historical union-bar reading is superseded by ADR 0031:** every source record still receives
  exactly-once disposition, but final closure is now expressed through its immutable native claim
  profile. Reproduction from a complete exact blind-product subject, exact category mapping,
  compatibility-fiber exhaustion, scientific error, and source integrity are not collapsed.

## 7. Product/annex separation (ruling 2026-07-20): the GENERATED DB carries NO external data and NO external source tags

The product DB (post-genesis records and release snapshots) is 100% self-justified by OUR
verification chains: `provenance` references only our runs/engine pins; `f_r_origin` is `solver`
(recognition-from-external-numerics RETIRES from the production path — it remains a VALIDATION tool
for matching). All external references — corpus SHAs, GH/Kac matches, source-entry links — live in
the **validation annex** (the union ledger, the one-by-one grade fixtures, closed-loop reports),
never in product records. The current debug-phase `kb/` legitimately carries validation metadata;
at genesis those occurrences are archived and dispositioned to the annex. A
debug record does not become a product record by stripping fields.

Consequences:
- The re-derivation needed to make every entry solver-origin is largely DONE: the ranks-1..5
  validation sweeps solved every ring from N alone (certified complete); a supersession wave
  replaces the 279 recognized entries with their solver-produced equivalents (R3-matched).
- E3 in product records is justified by OUR OWN independent lanes (the sympy ladder, dual-engine
  recomputation); external-DB agreement stays annex-side evidence.
- Family names (mathematical identities, e.g. "WZW A1 level 1") may appear in the product, but
  their evidence must cite our own derivations (Kac self-recompute, own constructions) — GH-cited
  tags are annex-bound.
- Testing against external DBs (the union bar) is unaffected: testing FROM them ≠ building WITH them.

ADR 0030 makes that data flow an ordered campaign contract. Before clean
genesis, a no-ingest three-source-union campaign exercises every legitimate
source-shaped solver/verifier route and records exactly-once route status. The
product is then generated from an empty state without external or legacy answer
inputs or row-directed scheduling inside that run. Only after that output is
frozen does the annex perform record-level comparison; a detected product
defect forces a governed correction and a new empty-state run, never an
in-place patch.

ADR 0031 fixes that comparison's proposition. The annex rederives every
authenticated native scientific assertion from complete exact product
subjects, records exact or precision-certified field agreement, and separately
stores exact category mappings and strict dossier dispositions. External
non-identifiability never permits duplicate product categories: each released
product domain remains exactly once under its declared exact equivalence.
