---
name: kb-ingest
description: The only sanctioned write path into kb/ - append-only event-sourced ingestion of run artifacts, snapshot assembly, and index regeneration. Use whenever run results need to land in the KB, or the KB needs reassembly/reindexing. Never hand-edit kb/ files (the guard hook blocks it).
---

# Writing to the KB

kb/ is the historical object-spined debug/validation DB (kb/README.md), not the
released product DB: one complete record per object, append-only events,
supersession never erasure, idempotent deterministic ingestion. All writes
go through the committed writers below — a hand edit breaks the event log's integrity story
even when the content is right (the guard hook enforces this; if a writer is wrong, fix the
writer and re-run it).

## Incremental upgrades — `prototype/kb_ingest.py` (the living DB)

```
python3 prototype/kb_ingest.py r4 <r4_certificates.json>
python3 prototype/kb_ingest.py families <gh_grades.json>
python3 prototype/kb_ingest.py braidings <sweep.log> <outdir>
python3 prototype/kb_ingest.py ring-result <ring_result.json> <specs_dir>
```

- `r4` — ring-level R4 completeness certificates -> `grades.completeness` on the ring's
  SOLVED entries.
- `families` — R5 Tier-C family tags from the committed GH one-by-one grades
  (fingerprint-level match, necessary-not-sufficient; Kac-common-mode flag recorded).
- `braidings` — RETIRED transitional log-bridge (pre-JSONL hexagon-sweep logs); kept only
  to replay archived historical sweeps, warns on use — forward ingestion is `ring-result`.
- `ring-result` — the ring_pipeline tail: one native ring result -> debug KB
  (positive SOLVED parents per certified F-class, R4 grade, and braided child
  entries). A producer `EMPTY` has no independent certificate-content replay;
  native ingestion therefore fails closed as `NOCAT_NO_INDEPENDENT_REPLAY` and
  cannot mint a NOCAT theorem. Plan-then-commit, idempotent, callers serialize.

- Every change appends an intent+commit event pair to kb/events.jsonl pinned by artifact
  sha256; touched entries accumulate `history` items. Re-running the same artifact is a
  no-op (idempotent) — safe to re-attempt after crashes.
- The writer hard-fails if `kb/registry/profiles.json` `current` differs from its RULESET
  constant — that means code and canon disagree about the guarantee vocabulary: release the
  rule-set first, do not patch around it.
- `KB_DIR` overrides the target (tests only). Normal production ingestion happens inside
  `ring_pipeline.py` automatically; call kb_ingest directly only for standalone artifacts.

## Snapshot / index

`kb_assemble.py` is the historical debug/validation snapshot builder; its
optional external variables attach answer-key provenance and therefore make it
ineligible as the final product-DB path. Genesis production uses the
union-blind ring pipeline with every external variable unset and emits no
external source tags.

```
python3 prototype/kb_assemble.py <specs_dir> kb    # from-scratch snapshot builder
  env: CORPUS_SHA, REPORT, GANNONHOEHN_DIR (optional)
python3 prototype/kb_index.py                      # regenerate index views
```

Assembly is deterministic (sorted keys, content-derived hashes, no timestamps): re-assembly
of unchanged inputs must be a zero-diff — if it isn't, that's a finding.

## After ingestion

1. `python3 prototype/coverage_audit.py` (consults KB entries as canon-ring evidence).
2. Sanity: `python3 -c` spot-checks — events.jsonl seq contiguous, new entries validate against
   prototype/schemas/kb_entry*.schema.json (the audit agents do this at scale).
3. Commit the KB delta as its own coherent commit (debug phase: stable checkpoints only).
Remember index.json is a curated 514-entry subset, not the object total (see ledger AUD-8).
