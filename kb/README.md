# kb/ — the structured knowledge base (the object-spined verified DB)

**Status: `phase = debug` — a debug-phase snapshot, NOT a released scientific capability.**
The verifier is still being validated against the known third-party answer key; every entry here is
re-graded at the **ledger genesis** (genesis = the human gate at ROADMAP I.h: after the enumerator,
constructive completeness certificates, multiplicity, and the E2E clean-room replay; rules frozen,
evidence replayed into the ledger).

## What this is

ONE complete, self-contained record per object (`objects/<ring>__<cat>.json`, schema
[`kb-entry@v2`](../prototype/schemas/kb_entry_v2.schema.json) — live entries stamp v2;
[`kb-entry@v1`](../prototype/schemas/kb_entry.schema.json) is historical) (current entries are pre-dedup slice
candidates; genesis maps them into `Aut(N) ⋉ Gauge` orbit entries per ADR 0016 D7) + an
[`index.json`](index.json):

- the **full exact data payload** — fusion ring `N`, F/R symbols as exact algebraic numbers
  (minpoly + root, the `spec@v1` convention) — *in* the record, regardless of origin;
- **derived invariants** (twist multiset `h_a`), the **classification** on the type lattice
  (ADR 0011), **grades** (closed-loop round-trip vs the DB oracles; Gannon–Höhn third-oracle
  matches with Kac-independence flags);
- **provenance** — where each datum came from (`recognized` from a corpus's numerics, pinned by the
  corpus git SHA + the spec's sha256, or `solver`-produced by our engine) and the engine pin.

Provenance **tags origins; it never limits coverage** — this is a complete database, not a delta on
external DBs. External corpora themselves stay LOCAL (no redistribution); entries cite them by pin.
Exact values here are OUR verified reconstructions (an external 63-digit decimal is an approximate
claim; the entry's minpoly+root is an exactly verified fact) — different epistemic status, source cited.

## Dynamic semantics (the living database)

The KB is DYNAMIC, not a snapshot: run artifacts flow in as incremental upgrades via
`prototype/kb_ingest.py`. Every change appends an event to [`events.jsonl`](events.jsonl)
(committed; run-pinned by artifact sha256) and the touched entries accumulate `history` items —
**supersession, never erasure**. Ingestions are idempotent and deterministic given the same
artifact sequence. `kb_assemble.py` remains the from-scratch snapshot builder; the union ledger and
baselines are derived views. At the ledger genesis the event log replays into the ADR 0003 store
and every entry re-grades under the frozen rule set.

Later evidence can also invalidate the evidence path of an immutable historical assertion.
[`validity_events.jsonl`](validity_events.jsonl) is the append-only registry for that orthogonal
state. Consumers fold it by exact subject ID and payload hash; an identity mismatch, changed
evidence byte, noncontiguous sequence, or malformed event is an integrity failure. An
`INVALIDATED` object remains available as audit history but is excluded from current scientific
coverage and product views.

Validity events are written only through the narrow committed writer
`prototype/kb_validity.py`. Its current NOCAT action requires a same-ring, same-`N` exact
positive witness and its family-specific exact verification before appending an idempotent,
content-derived event. A witness may be a complete F-symbol fixture checked by Julia or a
constructive fusion-category realization whose parent fusion rules and tensor-closed simple set
are recomputed exactly. The `R6_013` F-symbol event and the `R6_015` `Rep(D(S3))` realization
correct false historical NOCAT assertions without editing or deleting the original objects.

## Storage architecture (ADR 0014)

Canonical = THIS git-text ledger (objects + state events + validity events: audit, diffs, replay,
exact payloads).
Query = a DERIVED SQLite index (`index.sqlite`, gitignored, deterministically rebuilt; the
relational skeleton only). Audits and the autonomous loop query the index; every assertion cites
the canonical records. Binary-as-canon is rejected (kills diff/audit/merge; native types cannot
hold minpoly+root payloads).

## Regeneration (deterministic)

```
python3 prototype/kb_assemble.py <specs_dir> kb
  env: CORPUS_SHA (AnyonWiki git SHA), REPORT (closed-loop report), GANNONHOEHN_DIR (optional)
```

Sorted keys, content-derived hashes, no timestamps — re-assembly of unchanged inputs is a zero-diff.
Evidence-commit cadence: debug phase = stable checkpoints only; post-genesis = every completed run
(append-only supersession, errata not erasure).
