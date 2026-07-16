# ADR 0003 — The first slice uses simplified pre-ledger persistence

**Audience:** slice implementers, knowledge-base and integrity contributors
**Status:** accepted
**Purpose:** fix how the first based-ring slice stores its records

## Context

The first based-ring slice must store scientific records — presentations,
verdicts, evidence, and a replayable trail — to satisfy the T0 tasks in
[project status](../../STATUS.md). The integrity design
([write protocol](../WRITE_PROTOCOL_AND_INTEGRITY.md);
[verifier trust](../VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) §9.1) routes every
authoritative write through a full ledger and a one-time genesis bootstrap. Building
that whole layer before a single based ring has been checked would invert the
vertical-slice method and pour effort into machinery no current workload needs.

## Decision

The first slice persists records through a **simplified pre-ledger store** that
keeps the hard-to-retrofit invariants and defers the rest:

**Kept** (the load-bearing invariants):

- content-addressed immutable artifacts (canonical bytes → digest);
- an append-only record trail (claims and run records; corrections supersede,
  never mutate);
- provenance, and versioned bindings (schema / profile / checker versions);
- replayability (a claim's evidence can be re-derived from the stored artifact);
- explicit scientific outcome (`PROVED`/`DISPROVED`/…) and operational run state.

**Deferred** (built when a real workload needs it):

- the one-time genesis bootstrap;
- Byzantine tamper-evidence (hash-linked commits, writer attestations,
  compare-and-swap heads);
- privacy-admission receipts and the admission-control envelope;
- idempotency keys and concurrent-writer conflict resolution;
- the release/publication acceptance gates.

**Migratability is required:** because artifacts are content-addressed and
records carry provenance and versions, they can later be ingested into the full
ledger — the ledger wraps them without changing their digests or meaning. The
pre-ledger store is a replaceable prototype mechanism; the invariants it
preserves are not.

## Consequences

- Unblocks the T0 storage-dependent tasks (a based-ring claim, its evidence, a
  query, and a dossier have a concrete home and a replay path).
- The prototype store is files plus an append-only log; it is not authoritative
  release infrastructure and issues no `VERIFIED`/release claim.

## Revisit trigger

Adopt the full ledger and genesis when the first authoritative release, a
shared/multi-writer ledger, or scale actually requires them — not before.
