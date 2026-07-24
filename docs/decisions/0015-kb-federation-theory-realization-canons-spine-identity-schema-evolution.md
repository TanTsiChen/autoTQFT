# 0015 — KB federation: independent theory & realization canons, correspondence edges, spine identity, envelope/payload schema evolution

**Status:** accepted
**Date:** 2026-07-20
**Builds on:** [0004](0004-tqft-boundary-and-realizations.md) (lattice = primary realization), [0005](0005-realization-production-topology.md) (object-spined KB; identity-exact vs realization-numerical factorization), [0009](0009-verifier-scope-and-phased-roadmap.md) (typed-open union: unify the interface, not the data schema), [0013](0013-scope-axes-v1-deliverable-master-ordering-and-certificates.md) (lane-relative verification; realization phase), [0014](0014-kb-storage-canonical-text-ledger-plus-derived-query-index.md) (canonical text + derived index)

## Context

Two requirements fixed by the project lead: (1) the theory-side DB's STRUCTURE will keep evolving
(multiplicity turns F tensor-valued; fermionic adds q-type/parity data; G-crossed adds group-action
data; higher dimensions change the data model outright); (2) the theory-side DB and the
realization-side DB must be INDEPENDENT, yet build explicit correspondences that are reflected in
the final DB. Both land on the storage layer of 0005's design.

## Decisions

### D1 — Schema evolution: a stable ENVELOPE + profile-TYPED payloads

0009's "unify the interface, not the data schema" applies to storage. Every KB record =
- the **envelope** (profile-independent, stable): `id, phase, classification, grades, provenance,
  history, characterization`;
- the **payload** (profile-typed, independently versioned): `object@umtc-v1` today;
  `object@umtc-mult-v1`, `object@super-v1`, … arrive as NEW payload types.

A new profile never breaks existing entries. Payload-format migration is a SUPERSESSION event
(append-only: the old record stays, the new one names what it supersedes) — the event-log
philosophy natively carries structural evolution. The derived index (0014) makes evolution cheap:
its schema regenerates at will.

### D2 — Two independent canons; correspondence edges are first-class realization-side evidence

- `kb/` — the THEORY canon (exists): exact payloads, the exact→Lean verification bar, produced by
  the exact solver/classifier loop.
- `kb-real/` — the REALIZATION canon (built in the R phase): its own schemas and event log,
  Hamiltonian/lattice/numerical payloads with method + error provenance, the numerical-scoped bar
  ([lane-relative]; never conflated with exact).
- **Correspondence edges** are first-class records: `{model, theory-spine-id, evidence (e.g. the
  numerically extracted (S,T,c) fingerprint-matched at stated tolerance), grade}`. Their CANON is
  the realization side (they are numerical-lane evidence produced there); the theory side carries
  only DERIVED back-references (regenerable, zero trust weight).
- **The final DB is the object-spined UNIFIED VIEW** (the 0014 index joins both canons + edges):
  each theory object lists its realizations and vice versa. **Trust flows one way:** a numerical
  edge never mutates a theory record's grade.

### D3 — Stable SPINE identity is a prerequisite for correspondence

Current ids are corpus-relative and pre-dedup (`AW:<ring>/<cat>`, `SOLVED:<ring>/<k>`). Edges must
anchor on canonical OBJECT identity: *[granularity refined by ADR 0016 D1/D5
(same date): the spine id is the content hash of the COARSER `Aut(N) ⋉ Gauge`
ORBIT; the R3 gauge-class kernel-invariant machinery is a COMPONENT of the orbit
construction, not the identity itself (0016 D2: gauge classes alone do not decide
membership). The implementation (prototype/jl/src/Spine.jl) follows 0016.]* a content-derived **spine id** per R3 gauge class (kernel-
invariant machinery, GaugeClasses.jl), with orbit and reverse-pair relations recorded alongside.
Entries carry spine membership; edges point at spine ids only. This promotes the KB-side R3-dedup
materialization (already queued with the braided-children ingestion wave) to a prerequisite of the
realization phase.

## Consequences

- The braided-children/dedup ingestion wave now also mints spine ids (and the derived index gains
  the spine + edge tables).
- `kb-real/` and the edge schema (`kb-real-entry@v1`, `edge@v1`) are R-phase deliverables; their
  designs reuse this ADR, not new ones.
- The v1 catalogue release ships the theory canon + views; the "final DB" in the sense above first
  materializes when the R phase produces its first edges.
