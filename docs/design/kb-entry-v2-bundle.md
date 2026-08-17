# kb-entry@v2 schema-evolution bundle (construction step 3 — RULED, in implementation)

Status: RULED by the lead (2026-07-21), all four gate points: (1) the window vocabulary
(ruleset × reach[rung × completeness × budget × outcome] × engine pin × scope_caveats) —
APPROVED as proposed; (2) `residual_gauge ∈ {trivial | finite:<n> | unresolved}` — APPROVED;
(3) `autotqft-rules@0.1` with the proposed content — SIGNED OFF; (4) migration — **ONE-SHOT
BULK supersession wave AT GENESIS** (the lead's choice over touch-by-touch): new ingests write
v2 immediately; every surviving v1 entry receives its v2 successor in a single pre-release wave
so the published DB is schema-homogeneous. Sources consolidated: ADR 0015 D1 (envelope + typed
payloads, supersession migration), ADR 0016 (equivalence convention; D7 orbit entries), ADR
0014 (canonical text + derived index), the kb-schema design, and the S3 goal (the DB
self-describes its guarantee).

> **Successor boundary (2026-08-17):** this is the historical debug-KB v2
> bundle, not the autonomous theory-product contract. All current v1/v2 rows
> remain calibration/migration inputs without product authority. The causal
> scalar lane now terminates in a qualified family package and an authority-
> free current-view/writer candidate passes one Vec(Z2) package plus a real
> two-package rank-one existing-identity extension. A package-bound category
> router now sends the current scalar F/R profile to that writer and returns
> no-write `INDETERMINATE` for a well-formed unsupported profile before full
> package replay or product-state access; the first package in the real
> generation-two control traverses it. Release/bootstrap, symmetry-package
> routing, canonical scientific-root comparison, and activation remain open;
> unavailable or boundary-invalid package input now fails before state layout.
> The symmetry package has primary transport,
> subject-bound local validity and SP2 plus separately implemented per-member
> local-validity evidence. Its candidate C6 assurance join now binds exact
> primary/independent evidence without rerunning category algebra. Independent
> C7 now passes at strict candidate scope for four ranks 2--5, all eight F/R
> identities, all six rank-cardinality pair obstructions, and the unique level-
> 1 full-category cross-path. It is not a census. Released category admission,
> transitive release, qualification, and writer traversal remain open.
> Migration is required only for a
> selected released denominator or supported archive, not as unconditional
> work ahead of the new causal path. See the current
> [repository audit](../reports/repository-science-code-and-documentation-audit-2026-08-17-native-c7-checkpoint.md).

## What v1 looks like today (`kb/objects/*.json`)

Flat record: `id, phase, classification{type}, grades, history, object{N,F,R,labels,rank,unit},
characterization{families}, derived{twist_h}, provenance{engine, source, f_r_origin}, schema`.
Three structural gaps against the decided architecture:

1. no envelope/payload split (ADR 0015 D1) — profile evolution would break the record shape;
2. gauge/orbit identity is a bare slice index (`cat_k`) — ADR 0016 entries are Aut(N)⋉Gauge
   ORBITS with structure (representative, members, invariants), not slice candidates;
3. no window stamp — an entry cannot answer "under WHICH released rule-set, budgets and engine
   was this verified, and up to WHERE does its guarantee reach?" (the S3 bar: DB max grade =
   released rule-set coverage).

## Proposed kb-entry@v2

*(The implemented 2026-07-26 snapshot differs from this sketch: 18/325 v2
entries have nonempty `history`; `gauge_class` is nullable in practice
(225/325 entries null); all 325 `spine_id` values are null even though the
separate `kb/spine/` canon has landed; 200 v2 entries carry `derived`; and no v2
entry currently carries `characterization`, although the schema permits both
opaque optional fields. Their migration is owned by
`characterization-and-construction-lineage.md`.)*

```
{
  "schema": "kb-entry@v2",
  --- ENVELOPE (profile-independent, stable) ---
  "id": ..., "phase": "T",
  "spine_id": ...,                      # minted at step 4; null until then (explicitly)
  "parent_id": ..., "parent_payload_sha256": ...,   # object-chain normalization (kb-schema §2)
  "classification": {"type": ..., "profile": "modular@v1" | "braided@v1" | ...},
  "gauge_class": {                      # ADR 0016 D7, structured (replaces bare cat_k)
     "representative": "<member-id>",   # deterministic representative (D4 lex-canonicity)
     "members": ["cat_1", ...],         # slice indices in this orbit
     "orbit_size": k,
     "invariants_sha256": ...,          # the D3 invariant vector, content-addressed
     "residual_gauge": "trivial" | "finite:<n>" | "unresolved"
  },
  "grades": {...},                      # unchanged semantics
  "window": {                           # THE STAMP: the entry's self-described guarantee
     "ruleset": "autotqft-rules@<x.y>", # released rule-set version (registry/profiles.json pins
                                        #   the axiom/check set this version contains)
     "reach": {"rung": "modular", "completeness": "witnessed|engine|none",
               "budget_s": ..., "outcome": "full|timeout-partial"},
     "engine": {"stack": "julia-singular-nemo", "pin": <Manifest sha12>},
     "scope_caveats": ["multiplicity-free", "skeletal", ...]   # versioned-out claims, explicit
  },
  "provenance": {...}, "history": [...],   # unchanged; supersession events carry migration
  --- PAYLOAD (profile-typed, independently versioned) ---
  "payload": {"object_schema": "umtc-v1", "object": {N,F,R,labels,rank,unit}},
  "payload_sha256": ...
}
```

The original sketch placed `characterization`/`derived` in the payload. That
single destination is rejected by the later audit: intrinsic spine claims,
refinement-dependent facts, presentation-derived quantities,
construction/TQFT lineage, and external-source family matches have different
subjects and provenance. The required semantic split and still-open physical
schema are owned by
[`characterization-and-construction-lineage.md`](characterization-and-construction-lineage.md).

## registry/profiles.json (materialized, versioned)

*(The implemented `kb/registry/profiles.json` is authoritative and differs
structurally from this sketch: verdict types split into `lanes` plus a
classifier vocabulary instead of the flat `CLASSIFIED:*` list below.)*

```
{"schema": "profiles-registry@v1",
 "rulesets": {"autotqft-rules@0.1": {
    "profiles": {"based_ring@v1": [predicate ids...], "fusion_cat@v1": [...],
                 "braided@v1": [...], "modular@v1": [...]},
    "verdict_types": ["PROVED","DISPROVED","CLASSIFIED:nonmodular",
                      "CLASSIFIED:braided_nonspherical","UNRESOLVED","TIMEOUT","UNSUPPORTED","EMPTY"],
    "equivalence": "adr-0016@v1",
    "completeness_witness": "witness@v1"}},
 "current": "autotqft-rules@0.1"}
```

The registry is the referent of every `window.ruleset` stamp; releasing a new rule-set version =
adding a key (append-only), never editing an existing one.

## Migration (RULED: bulk supersession wave at genesis)

New ingests write v2 immediately. Existing v1 entries stay valid and untouched until GENESIS,
where a single bulk wave writes each surviving entry's v2 successor (supersession events naming
the superseded ids, per ADR 0015 D1 append-only philosophy) — the published DB is
schema-homogeneous v2. Rationale of the lead's choice: release-time homogeneity outweighs the
incremental-touch economy; #50's regeneration already re-derives most entries, and the genesis
wave catches the remainder. `validate` gains a v2 schema; ingest gains the v2 writer; the v1
reader survives only inside the genesis wave tooling.
