# The ring pipeline — one mechanical chain from intake to DB

Status: agreed design (2026-07-20); orchestrator v0 BUILT the same day (`prototype/ring_pipeline.py`
+ `prototype/jl/ring_runner.jl`, contract `schemas/ring_result.schema.json`, ingest tail
`kb_ingest.ingest_ring_result`) and smoke-validated end to end (N-only intake -> 4 certified
F-classes -> R4 certificate -> 2 gauge classes -> 16 classified braidings -> 20 KB entries;
gate-failure intake -> quarantine; re-run fully idempotent). Not yet wired: ledger/report refresh
station, F_PRESENT-lane ingest, batch parallelism. Governing rule
(the mechanization ruling): the entire data path is mechanical — no human and no LLM plays any role
inside it, **including data transfer**. Stage boundaries are versioned structured artifacts
(`spec@v1`, `verdicts@v1`, `kb-entry@v1`), never prose or logs.

## The interface

One typed intake, three producers:

- **search enumerator** (production mode) — proposes new based rings `N`;
- **external-DB adapters** (answer-key mode) — AnyonWiki / Gannon–Höhn / Kac entries, converted;
- **human** — hand-authored candidates.

A producer's only obligation is to emit a valid, possibly **partial-layer** `spec@v1` (any of
`N` / `N+F` / `N+F+R` / object-level `S,T`) with a source stamp. Schema validation is the first
door: malformed input bounces as `INPUT_INVALID` and never enters the chain. Early R3 identity
dedup: the same object arriving from several producers is processed once.

## The chain (verify-first, propose/verify at every layer)

```
intake: schema gate -> source stamp -> R3 dedup
  |
  v
verify the PRESENT layers                      <- nothing is trusted, layer 0 included
  N        : rung-0 based-ring axioms (unit, pairing/duality, associativity, Frobenius)
  +F       : pentagon + M1 associator invertibility
  +R       : both hexagons
  S,T only : modular-data admissibility (no F/R to check yet)
  any present layer fails -> intake-DISPROVED (see verdict semantics)
  |
  v
solve the MISSING layers, certifying each proposal before the next layer solves
  no F : pentagon solver  -> checker certifies every candidate F   -> R4 completeness certificate
  no R : hexagon solver (per certified F) -> checker certifies every R -> classifier (type lattice)
  S,T only : Verlinde -> N -> the two solves above -> ROUND-TRIP: derived S/T must match the input
  (the solvers themselves are fail-closed: they refuse an N the rung-0 checker has not passed)
  |
  v
tail: classifier verdicts -> R4 -> R3 (gauge-class kernel invariants -> spine dedup)
      -> R5 characterization -> KB ingest (intent-event-first) -> ledger/report refresh
```

## Verdict semantics (two very different "negatives")

- **intake-DISPROVED** — the data violates an axiom of a layer it claims: not a well-defined
  object. Goes to the **annex/quarantine**, attributed to its source (search bug evidence /
  external-DB finding / report back to the human). Never product content.
- **completion-EMPTY** — a valid based ring whose pentagon ideal is inconsistent (`dim = -1`):
  a **theorem** ("this ring admits no categorification") and first-class **product** content.
- **UNSUPPORTED** (multiplicity > 1, until that capability lands) and **UNRESOLVED**
  (budget/frontier walls) are honest, resumable lanes — never silent drops.

Completions are a **set** with a completeness certificate (R4): "all k completions" is a claim the
pipeline proves, not asserts. The KB records parent -> children.

## Modes

- **production**: search `N` in; no recognition station anywhere (solver output is born exact);
  every product entry self-justified by our chain, `f_r_origin=solver`.
- **answer-key**: external numerics -> recognition -> exact comparison against our own results;
  everything lands in the **validation annex** (union ledger, grade fixtures, reports), never the
  product DB.

## Parallelism (agreed principle, 2026-07-20)

**The parallel unit is `object × branch`; the serial unit is the trust chain within one branch;
set-level certificates are within-ring barriers.**

- **Iron rule (trust construction, not a scheduling preference):** within one object's one branch,
  layer N+1 never starts before that branch's layer-N CERTIFICATION — the checker's pass is the
  next layer's entry ticket. Never relaxed.
- Sibling branches within a layer are mutually independent (a ring's k certified F-tables each
  license their own hexagon solve; each F's braidings verify independently). Branch-grain
  parallelism is therefore LEGAL; the current implementation deliberately stops at ring-grain
  processes (Singular's kernel is not thread-safe; process isolation is the correctness grain,
  and campaigns have enough rings to saturate cores). Branch-grain subprocesses are the second
  knife if a single dense ring ever dominates.
- Pipelining across objects at different layers is legal and is what `--jobs` does.
- Within-ring barriers: R4 completeness and gauge-class partition are SET-level statements —
  they wait for ALL of the ring's extracted/certified F's. Conversely hex_i needs only
  certify_i, not its siblings: the true per-ring structure is a DAG per branch, not a global
  per-layer barrier.
- KB ingestion stays serialized in the orchestrator's main thread (events.jsonl seq is
  read-modify-write); workers only produce artifacts.

## The autonomy loop and the only human gates

Final coupling: the search enumerator **reads the DB/ledger frontier** to choose its next
proposals — search -> intake -> pipeline -> DB -> search. Anomalies flag-and-continue into
quarantine; the pipeline never halts for a human. Exactly two gates live OUTSIDE the data path:

1. **rule/semantics evolution** — human-gated, version-stamped; the pipeline never silently
   changes its own judgment criteria;
2. **genesis/promotion** — debug KB -> ledger under frozen rules.

## Stations (all built)

| station | code |
| --- | --- |
| intake schema gate | `prototype/db_schema.py` (spec@v1 / verdicts@v1) |
| rung-0 based-ring gate | `prototype/jl/src/Verify.jl` `verify_based_ring` (+ fail-closed in both solvers) |
| pentagon solver | `prototype/jl/src/Solve.jl` `solve_pentagon` |
| F certification | `Verify.verify_fusion_category` (rung 0 + pentagon + M1) |
| hexagon solver | `Solve.solve_hexagon` (cyclotomic tier 1; Hecke tier 2 pending) |
| R certification + classifier | `Verify.verify_modular` (type lattice, ADR 0011) |
| R4 completeness | `Solve.pentagon_completeness` (in-process vdim / radical) |
| R3 gauge/orbit identity | `prototype/jl/src/GaugeClasses.jl` (kernel invariants, orbits) |
| R5 characterization | `prototype/kb_assemble.py` |
| ingest | `prototype/kb_ingest.py` (intent-event-first) |
| ledger / report | `prototype/union_ledger.py`, `prototype/gen_verifier_report.py` |
| batch envelope | `prototype/jl/verify_batch.jl` (verdicts@v1) |

## The orchestrator (next build)

`ring_pipeline`: one command running the loop body above with per-stage budgets, quarantine,
idempotent resume, and native JSONL artifacts at every boundary. First full execution target:
`FR_8_1_0_1` when its sweep data lands.
