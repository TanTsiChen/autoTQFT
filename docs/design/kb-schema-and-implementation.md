# KB schema & implementation design

**Audience:** engineering contributors
**Status:** adopted design (executes ADR 0003/0005/0014/0015)
**Purpose:** the concrete entity model, file/table structures, identity design, and write mechanics
of the knowledge base — the level below the ADRs' principles.

## 1. Entity model (domain-driven)

Theory domain:

| Entity | What it is | Identity |
|---|---|---|
| `FusionRing` | the N tensor (labels, duals, rank) | ring id (corpus-relative) + iso-class relation |
| `Categorification` (F-object) | (ring, F-table) | entry id (labeled, pre-dedup) → spine membership |
| `BraidedObject` (R-object) | (F-object, R-table); child of an F-object | entry id + `parent` → spine membership |
| `SpineObject` | the canonical object: an `Aut(N) ⋉ Gauge` ORBIT — the catalogue entry per ADR 0016 (equivalence@v1; = monoidal/braided equivalence in the mult-free skeletal scope); reverse/conjugate/Witt partners are EDGES | **spine id = content hash** per ADR 0016 D5 (canonical N + the orbit's invariant vector [+ R-orbit invariants for children]); representative chosen deterministically |
| `ModularStructure` | fingerprint-level object (rank, twist multiset, c, optional S) — what external DBs list without F/R | exact rational fingerprint |
| `Family` | named construction (WZW g_k, Drinfeld double, TY, …) | name; membership edges carry evidence level |
| `Profile` | an axiom set of the open registry (ADR 0011) | registry key + version |

Evidence domain: `Run` (engine pins + code commit + artifact sha), `Verdict` (one check outcome:
type, outcome, run, seq), `Event` (append-only change), `Artifact` (content-addressed file).
Source domain: `Source` (AW/GH/Kac + version pins), `SourceEntry` (one external-DB row + raw hash).
Realization domain (R phase): `Model`, `RealizationEdge` (model × spine × numerical evidence × grade).

**Three hard design points forced by the domain:**

1. **Identity is LAYERED and must not collapse:** labeled gauge class ⊂ automorphism orbit ⊂
   fingerprint. Corpus comparisons consume orbits; realization edges consume spines; matching
   consumes fingerprints. Therefore identity = spine records + explicit RELATION edges
   (`reverse_of`, `orbit_with`, `conjugate_of`) — never merged ids.
   (Implemented status: spine records carry only `reverse_of`; `orbit_with`,
   `conjugate_of` and the Witt kinds named here and in the entity table above are
   design-level vocabulary, not yet emitted.)
2. **A fingerprint match is EVIDENCE, never equality** (Mignard–Schauenburg): every match row
   carries `level ∈ {fingerprint, S-matrix, ring-iso}`; nothing in the schema permits silently
   treating fp-equality as object-equality.
3. **Self-contained entries vs check-granular evidence:** entries keep a MATERIALIZED summary
   (classification + grades — the audit-facing current state) while the event log carries the full
   check-level history with run pins. Entry = state + summary; events = the fine-grained truth.

## 2. Canonical layer (git text; ADR 0014)

```
kb/
├── registry/profiles.json        the open profile registry, materialized (axiom sets, versions)
├── rings/<ring-id>.json          FusionRing records (N payload; ring-level verdict summary)
├── objects/<entry-id>.json       F- and R-objects: ENVELOPE + TYPED PAYLOAD (ADR 0015 D1)
│     envelope: id, phase, spine, parent, classification, grades, provenance, history,
│               characterization [destination pending a ruling — three docs name three
│               destinations (the envelope here; the payload in kb-entry-v2-bundle.md;
│               spine/ below) and the implementation dropped the field]
│     payload:  "object_schema": "umtc-v1" (F/R algnum tables) — new profiles arrive as NEW
│               payload types ("umtc-mult-v1", "super-v1", …), never breaking old entries
│     NORMALIZATION (a deliberate deviation from naive per-record self-containment): a CHILD
│     record (an R-object) stores its OWN payload (R) + a parent reference + the PARENT PAYLOAD'S
│     sha256 — never a copy of the parent's F-table (512 braidings × a 343-entry exact table
│     copied 512× is noise, not auditability). "Self-contained" is defined at the OBJECT-CHAIN
│     level: child + its parent chain, integrity pinned by the payload hashes.
├── spine/<spine-id>.json         members[], relations[{other, kind}], minted_by (run pin);
│     characterization/families MIGRATE here when spine lands (family identity is a gauge-class
│     invariant — its current placement on entries is provisional) [characterization
│     destination pending a ruling — see the envelope note above; cf. kb-entry-v2-bundle.md]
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

## 4. Write mechanics

- **Committed narrow writers:** ordinary state changes use `kb_ingest` — per change: append event
  → rewrite the entry (validated) → update the index (droppable). Evidence-validity corrections
  use `kb_validity`; they append a payload- and evidence-byte-bound assessment without rewriting
  the historical object. The canon never depends on the index.
- **Ids:** entry ids stay namespaced/readable (`AW:<ring>/<cat>`, `SOLVED:<ring>/<k>`,
  `…/R<j>` children); **spine ids are content hashes** minted by dedup runs (deterministic,
  label-independent — the anchor for realization edges, ADR 0015 D3).
  [Open point: production writes carry no external source tags (§7); whether
  `AW:`-namespaced ids remain valid for NEW writes after the supersession wave is
  an open question, not yet ruled.]
- **Evolution:** payload-version migration = a NEW record + `supersedes` pointer + an event; old
  records never mutate (errata, not erasure). A later counterexample likewise appends a validity
  event; current views fold it and retain the original assertion as audit history.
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
- **The union bar's operational reading** (independent position, overridable): completion = every
  union entry graded one-by-one + 100% of IN-REACH entries reproduced-or-mechanically-explained +
  the reach window itself versioned and expanding per the roadmap. Unbounded-rank reproduction (GH
  reaches rank 100+) is the ongoing program, not the genesis gate.

## 7. Product/annex separation (ruling 2026-07-20): the GENERATED DB carries NO external data and NO external source tags

The product DB (post-genesis records and release snapshots) is 100% self-justified by OUR
verification chains: `provenance` references only our runs/engine pins; `f_r_origin` is `solver`
(recognition-from-external-numerics RETIRES from the production path — it remains a VALIDATION tool
for matching). All external references — corpus SHAs, GH/Kac matches, source-entry links — live in
the **validation annex** (the union ledger, the one-by-one grade fixtures, closed-loop reports),
never in product records. The current debug-phase `kb/` legitimately carries validation metadata;
at genesis it is STRIPPED into the annex.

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
