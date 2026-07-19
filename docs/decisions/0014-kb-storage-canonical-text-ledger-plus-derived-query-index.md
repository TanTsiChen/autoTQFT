# 0014 — KB storage: a canonical git-text ledger + a derived (uncommitted) query index

**Status:** accepted
**Date:** 2026-07-20
**Builds on:** [0003](0003-pre-ledger-persistence.md) (content-addressed, append-only, replay), [0005](0005-realization-production-topology.md) (object-spined KB), [0012](0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md) (versioned validated contracts), [0013](0013-scope-axes-v1-deliverable-master-ordering-and-certificates.md) (evidence policy, genesis)

## Context

The KB went structured (kb-entry@v1 records) and dynamic (append-only events, idempotent
ingestion). The question "JSON files, or something like SQL?" forces the storage architecture
decision before the braided-object wave (thousands of child entries, then 10^5+ in the auto-search
era) arrives. The requirements pull in two directions: the evidence side needs text, diffs, git
history, per-entry audit, exact arbitrary-precision payloads (minpoly+root algebraic numbers that
fit NO native SQL type), schema-on-read flexibility during rapid evolution, and deterministic
content-addressed re-generation; the query side needs indexes, joins, aggregate audits, and the
autonomous loop's high-frequency fingerprint/dedup lookups, where a full-directory scan stops
scaling.

## Decision

**Two layers with strictly separated roles:**

1. **The CANONICAL layer is git-committed text** — `kb/objects/*.json` (kb-entry@v1, jsonschema-
   validated, sorted keys, content-derived hashes) + `kb/events.jsonl` (append-only, run-pinned) —
   exactly the 0003 pre-ledger shape. This is the trust/audit layer: diffs are the correction
   trail, supersession never erasure, replayable into the ledger at genesis. A BINARY database as
   canon is rejected: it kills diff/audit/merge and native types cannot hold the exact payloads.

2. **The QUERY layer is a DERIVED SQLite index, NOT committed** — `kb/index.sqlite` (gitignored),
   rebuilt deterministically from the canonical records (full rebuild or incremental from events):
   the relational skeleton only (entries: id/rank/type/grades/phase; fingerprints; families;
   parent-child edges; source back-references), with exact payloads staying in the canonical
   records. Zero trust weight (regenerable at will), zero redistribution/merge concerns. This is
   the same canonical-vs-derived pattern the project already runs everywhere (propose/verify;
   ledger-as-view).

**Scale mitigations stay inside the canonical layer:** shard `objects/` by namespace/ring prefix
when counts demand it; move oversized payloads (multiplicity-era F-tensors) into content-addressed
blobs referenced by hash (0003's artifact store). If the production era outgrows SQLite, the query
layer alone upgrades (e.g. Postgres) — the canonical layer never changes role; that re-evaluation
belongs to the post-completion stack review (0013 D6, optimal-path not minimal).

## Consequences

- `kb/index.sqlite` is built by an indexer (`kb_index.py`, arriving with the braided-children
  ingestion wave, which needs the fingerprint lookups anyway) and is `.gitignore`d.
- Audits and the autonomous loop query the index; anything they assert cites the canonical records.
- Ingestion order per change: canonical record + event first, index update second (the index may
  always be regenerated; the canon never depends on it).
