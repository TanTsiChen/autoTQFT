# KB schema & implementation design

**Audience:** engineering contributors
**Status:** historical design and successor claim/edge,
migration/query/external-union requirements from ADRs 0028–0033; obsolete
proposal implementations are retired and product activation is unimplemented
**Purpose:** the concrete entity model, file/table structures, identity design, and write mechanics
of the knowledge base — the level below the ADRs' principles.

**On this page**

- [Current research boundary](#current-research-boundary)
- [1. Entity model (domain-driven)](#1-entity-model-domain-driven)
- [2. Canonical layer (git text; ADR 0014)](#2-canonical-layer-git-text-adr-0014)
- [Retired proposal-only Atlas registry snapshot](#retired-proposal-only-atlas-registry-snapshot)
- [3. Derived index (SQLite, uncommitted; rebuilt from canon)](#3-derived-index-sqlite-uncommitted-rebuilt-from-canon)
- [4. Write mechanics](#4-write-mechanics)
- [5. Historical build plan (gap → wave)](#5-historical-build-plan-gap--wave)
- [6. Independent-review refinements (2026-07-20)](#6-independent-review-refinements-2026-07-20)
- [7. Product/annex separation (ruling 2026-07-20): the GENERATED DB carries NO external data and NO external source tags](#7-productannex-separation-ruling-2026-07-20-the-generated-db-carries-no-external-data-and-no-external-source-tags)

## Current research boundary

Reviewed: 2026-09-25. The entity tables, DDL and product/genesis requirements
below do not describe an active writer or prerequisites for ordinary matrix
research. The current path checks complete exact N/F or N/F/R through the
[qualified verifier](../../prototype/autotqft/verification/category.py) and
retains its actual evidence through the
[complete-proof owner](../../prototype/autotqft/evidence/category_record.py).
Optional original construction information, research provenance and identity
retain their separate scopes; compact v4 archives are read-only.
An unresolved identity may remain unresolved in a valid research result;
it is not a duplicate-free product catalogue entry. Supplied-data studies and
source-blind production retain distinct input/provenance contracts.

Historical records remain evidence at their producing revisions, not a reason
to preserve every old runtime or require every new candidate to carry a product
registry/migration envelope. Necessary packaging conversion preserves complete
scientific values and original data without a perpetual compatibility layer.
Validate at the owning boundary; ordinary development does not require a
current-code hash lock. Future product/annex admission, migration, independent
union closure and one guarded writer remain separately scoped obligations in
the ADRs and [roadmap](../ROADMAP.md#remaining-task-ledger-routing), not completed
capabilities or additional universal M3 gates.

The [theory package reconstruction](theory-development-execution-plan.md#framework-mainline-reconstruction-study)
plans independently usable category data and retained research/method results,
not the implementation of the product tables below. Useful findings need their
stated assumptions/evidence and method source needs recoverable code and a
reproduction entry; neither must be packaged as a proved category. Storage
organization remains for discussion before any migration.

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

**Scientific distinctions retained by the product design:**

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

## Retired proposal-only Atlas registry snapshot

P1-R123 retires the closed MC1--MC4 profile, subject/artifact, claim-contract,
and validator-component registry executables, their focused controls, and
their directly owned v1 proposal/schema bytes. Their executable dependency
graph was internal to the cluster; no live scientific stage, ordinary gate,
retained result, released validator, writer, or product path consumed it.

The exact profile, parent, ribbon-lineage, same-child, artifact-role, and
open-world requirements remain design constraints in the accepted ADRs. Later
frozen candidate snapshots and reports remain historical observations at
their producing Git revisions; they are not a current component registry,
replay API, or database. A future product increment must compile the minimum
approved contract from live retained results rather than restore this proposal
framework.

The separate physical DAG codec, successor assembly/session and composite
admission/runtime sources were also retired at `983573062`. Their historical
CR-1 artifacts do not select a current runtime or require its restoration.
Retiring that orchestration neither removes the retained mathematical
obligations nor admits historical assertions as current proofs. Git retains
the producing source. The obsolete downstream scalar/A1
release Runtime and its projection/audit graph likewise were removed rather
than refreshed. Do not queue these already completed retirements again.

P1-R73 retired the separate proposal-only MC-4 claim-record/state/release/
assembly and MC-5 edge-registry/record/catalog implementations as one closed
consumer cluster. Claim/state/release/assembly and edge registry/record
controls passed before retirement, but the cluster had no current scientific
consumer, ordinary-gate entry, released validator,
writer, or product authority. Git retains their executable history. The A1 S1
complete N/F/R, pentagon/hexagon, family, ordinary-identity, persistence, and
dual-origin controls remain; only their redundant projection into the retired
edge vocabulary was removed. No canonical record, stored category, released
evidence, or database was rewritten.

The former proposal-only MC-6 migration/public-query implementation and its
private policy registry were retired after a whole-consumer audit found only
synthetic roots and no current caller, gate, retained result, released
component, writer, or product authority. ADR 0030 remains the historical
design record. P1-R110 likewise retires ADR 0023's independently selected
proposal-only `migration_universe` scanner after its synthetic control passed
but no current consumer, released manifest, or product root existed.
Exactly-once all-root accounting remains a binding ADR 0023 requirement, not a
current executable capability. If a later human P3/M4 review selects public
views or explicit-domain counts, its minimum consumed implementation starts
from the live retained-result boundary, every then-authoritative root, and the
approved scope rather than reviving either retired proposal framework.

The unused identity-domain and subject/artifact declaration versions, and their
private spine/origin schemas, are also retired. They had no remaining loader;
the current identity algorithms own their mathematical domains directly.
Historical A1 provenance and the matrix/refinement mathematical fixtures remain
unchanged and recover their original declarations from producing Git source.
An old declaration named `current` or `release-candidate` is not an active
registry or a reason to restore one. See the [retirement checks](../reports/p1r-release-target-review-2026-09-21.md#retired-identity-declarations-and-engineering-obligations--2026-09-26).

Product activation remains explicitly unimplemented. A selected future scope
must supply released content-bound validation, complete operational-outcome
accounting, exact conflict/current-view semantics, real migration
dispositions, and one guarded writer over live retained results. Scientific
validity, lifecycle, availability, and policy coverage remain orthogonal; no
event is not a `VALID` baseline. None of these requirements justify keeping or
restoring a proposal-only parallel product framework.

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

- **Historical write boundary:** the unavailable legacy ingestion command,
  snapshot assembler and their exclusive refusal/fixture tests are retired.
  There is no current S2/R4/family-grade, C4 registry or native category
  ingestion service. Historical records retain their original payloads,
  validity events and evidence. The debug validity writer/fold, SQLite builder,
  fixed-union coverage report and dashboard are retired as one consumer group;
  their qualified source is recoverable at Git revision `2f4b2097`.
  The six exact invalidations and 18 still-unreviewed historical NOCAT
  assertions keep their dispositions; retirement is not proof admission.
  A future successor writer must consume current complete scientific evidence
  and the selected immutable claim/assembled-revision contract, not reactivate
  the retired debug transaction framework. Neither canon depends on the index.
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
- **Concurrency:** a selected future canonical writer must preserve atomic
  publication and consistent event ordering. This is not an active ingestion
  service or a reason to restore the retired debug SQLite/index stack.

## 5. Historical build plan (gap → wave)

This table records the original debug-era implementation plan, not current
scientific completeness or product readiness. Current state and priorities
belong to [status](../../STATUS.md) and [roadmap](../ROADMAP.md).

| Missing piece | Lands with |
|---|---|
| `spine/` + spine-id minting + `kb_index.py` (the DDL above) | Landed in the debug era; original records remain, mint/index tools are retired |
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

Here `f_r_origin=solver` is the historical field spelling for independently
generated product data, not a requirement to rerun a generic polynomial solver
instead of using a qualified construction or generated mathematical method.
Current research records preserve their actual construction, supplied-input
and model/method provenance; they do not acquire product status through this
legacy label. Product-scoped successor fields must follow the selected live
consumer and accepted scientific policy, not preserve an obsolete encoding.

Consequences:
- Historical debug reports recorded rank-1..5 validation sweeps and 279
  recognized entries. Those summaries are not current proofs of complete
  categorification coverage or permission for a supersession wave. Current
  coverage requires the scoped complete F/R-family evidence described in the
  [roadmap](../ROADMAP.md); historical occurrences and current product
  admission remain distinct.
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
