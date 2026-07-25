# The ring pipeline — one mechanical chain from intake to DB

Status: agreed design (2026-07-20); orchestrator v0 BUILT the same day (`prototype/ring_pipeline.py`
+ `prototype/jl/ring_runner.jl`, contract `prototype/schemas/ring_result.schema.json`, ingest tail
`kb_ingest.ingest_ring_result`) and smoke-validated end to end (N-only intake -> 4 certified
F-classes -> R4 certificate -> 2 gauge classes -> 16 classified braidings -> 20 KB entries;
gate-failure intake -> quarantine; re-run fully idempotent). Batch parallelism landed
(`ring_pipeline --jobs`, ring-grain worker pool with a serialized ingest tail). Not yet
wired: ledger/report refresh station, F_PRESENT-lane ingest. Governing rule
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
- **completion-EMPTY** — a valid based ring with a globally certified empty categorification
  locus: a **theorem** ("this ring admits no categorification") and first-class **product**
  content. An engine-side inconsistent pentagon ideal (`dim = -1`) is only the candidate that
  starts this proof route.
  **C4 ruling (lead, 2026-07-24; ledger T-ASYS4 seq 89):** `EMPTY` is admitted only from a
  globally scoped, independently replayed no-completion certificate. A bare engine `dim=-1`,
  msolve UNSAT, or presolve contradiction is candidate evidence and routes to `UNRESOLVED`;
  only a certificate-capable branch materializes typed `PentagonEmptyCandidate` for admission.
  No engine status is itself product evidence. The same rule applies to the historical
  full-system lane and the knife lane.
- **UNSUPPORTED** (multiplicity > 1, until that capability lands) and **UNRESOLVED**
  (budget/frontier walls) are honest, resumable lanes — never silent drops.

Completions are a **set** with a completeness certificate (R4): "all k completions" is a claim the
pipeline proves, not asserts. The KB records parent -> children.

### R4 under the presolve knife: localized completeness (design, 2026-07-24; implementation pending)

The pointed-sector knife (Presolve.jl unit-binomial rule) enumerates solutions of the pentagon
ideal **localized at the unit variables** U = {1x1-admissible-block F-symbols}. The plain
`vdim(full ideal) == extracted` certificate then honestly degrades (extracted omits degenerate
branches counted by vdim), so the certificate MIGRATES to the reduced ring via this chain:

1. **M1-unit theorem** — on every genuine fusion-category solution every 1x1-block F-symbol is
   invertible (the checker's M1 predicate), hence nonzero: localizing at U loses NO category
   solution; what it removes is exactly the degenerate material M1 rejects (and bubble
   saturation removes today).
2. **Exactness chain** — every knife elimination (solitary-linear or unit-binomial) is a
   bijective solution-set transformation over the localization, realized constructively by the
   reverse trace; denominator clearing multiplies generators by unit monomials, so the cleared
   reduced ideal J on the kept variables satisfies V(J) ⊇ (localized variety), with equality for
   J_sat = J : (∏ kept units)^∞.
3. **Certificate on the reduced ring** — completeness = `vdim(J_sat) == #distinct reduced
   solutions`, computed where it is affordable (R6_012: 264 variables instead of 2979). Same
   radicality caveat as the plain method: equality certifies; inequality degrades to
   not-certified-here, never to a silent claim.
4. **Per-solution trust unchanged** — every extended solution is checker-certified
   individually; a zero under a negative trace exponent marks the candidate spurious (V(J)
   minus V(J_sat) debris) and it is dropped, counted in the log, never certified.

Implementation increment: the localized EMPTY witness/replayer has landed under C4 (below);
the presolve-aware positive `pentagon_completeness` path remains pending (build J in the reduced
ring, saturate by the kept-unit product, vdim there). Positive-completeness witnesses must also
hash-bind the knife parameters + trace so the replayer rebuilds J deterministically. Trust
ordering (corrected 2026-07-24 — an earlier phrasing wrongly called the engine count
"trusted"): the trust terminus is the KNIFE-BOUND WITNESS REPLAY (the replayer rebuilds J
from N + knife parameters + trace hash and re-derives the count engine-free); until that
witness class lands, Singular's reduced-ring vdim is an **engine-cited residual** (same
class as the full-system T1 residual, same closure path), and msolve's parametrization
degree is **untrusted corroboration**. witness-replayed > engine-cited >
untrusted-corroboration — the repo-wide trust vocabulary, unchanged by the knife. Scale card before coding it: J_sat Groebner cost at the reduced size is unread
— one bounded probe first; if walled, completeness defers honestly while per-solution
certificates still land. Known property, not a bug: knife floors are greedy-order-dependent
(R3_003: 64->19 linear-only vs 64->27 with units enabled — different fixpoints, identical
certified content), so the floor is an engineering number, never a semantic one.

### C4: proof admission for localized EMPTY (ruled and implemented 2026-07-24)

Write `I` for the UNGAUGED pentagon ideal, `U` for the M1-backed 1x1-block variables,
`P` for the gauge pivots, `J` for the denominator-cleared reduced ideal, and `Lambda`
for the product of the kept variables used by the localization. Two global proof routes
are admissible:

1. **Ungauged localized route:** replay `Lambda^s in J`. No gauge-stratum obligation remains.
2. **Gauge-slice route (the current production route):**
   - replay `1 in J`, or `Lambda^s in J` when saturation is required;
   - pivots in `P intersect U` are nonzero by M1;
   - for every pivot in `P minus U`, replay emptiness of the UNGAUGED
     `{pentagon, pivot=0, bubble!=0}` locus. Bubble nondegeneracy is conservative but sound:
     every genuine category lies in it.

For the knife route the witness stores the exact elimination trace in original variable
indexing. The replayer independently rebuilds the original generators from `N`, verifies every
solitary-linear or M1-unit-binomial elimination, checks that every Laurent denominator is an M1
unit, reconstructs and hash-binds `J`, then checks the membership identity. Thus a presolve
contradiction may prove EMPTY only through the same replayed identity; the raw flag never
promotes itself.

The typed boundary is:

- `PentagonSolved(solutions, evidence)`;
- `PentagonEmptyCandidate(evidence, proof_context)`;
- `PentagonProvedEmpty(global_proof)`;
- `PentagonUnresolved(reason, evidence)`;
- `PentagonInvalidRing(outcome, detail)`.

`ring_result@v2` permits `pipeline_status=EMPTY` only with
`pentagon.status=PROVED_EMPTY`, global scope, an exhaustive pivot partition, and replayed witness
references. Python schema validation, KB ingest, spine minting, and the coverage audit each
enforce the admission independently. Historical NOCAT records remain debug evidence but are not
definitive coverage until re-certified under C4.

The historical upgrade is a two-phase committed campaign, not an ad-hoc sweep. The
`c4_nocat_v1` manifest fixes all 24 ring/spec/N-payload identities and a serial resource
envelope. `ops launch nocat` snapshots `HEAD` and runs with ingestion disabled. Harvest is
refused unless all 24 current-contract artifacts are present exactly once and every witness hash,
global pivot manifest, and N payload passes validation; only then does the single writer append
rules@0.2 and upgrade the entries. Resume uses the same snapshot and run directory.

## Modes

- **production**: search `N` in; no recognition station anywhere (solver output is born exact);
  every product entry self-justified by our chain, `f_r_origin=solver`.
- **answer-key**: external numerics -> recognition -> exact comparison against our own results;
  everything lands in the **validation annex** (union ledger, grade fixtures, reports), never the
  product DB.

## Parallelism (agreed rules, 2026-07-20)

**The rules are GENERAL — stated in execution-model terms, independent of any particular DB's
structure, any particular stage, and of the theory/realization split.** Current drivers are
INSTANTIATIONS of these rules and must cite this section; new structures (multiplicity lanes,
the realization side's tensor-network jobs, future external DBs, the search enumerator) get new
instantiations of the SAME rules, never new rules.

**Priority order (lead's ruling): result safety/correctness is the FIRST principle;
efficiency/speed is subordinate.** Parallel execution runs ONLY through committed
rule-embodying machinery — never ad-hoc per-occasion orchestration.

The general rules:

1. **Parallel unit = dependency-DAG independence.** Two work items may run concurrently iff
   neither consumes the other's outputs and they share no mutable state. The DAG — not any
   corpus's file layout — defines the unit.
2. **Serial unit = trust edges.** A proposal is consumable downstream only after its
   certification; certificates ARE the DAG edges. (Verify-before-consume, whatever the layers
   of the profile at hand are.)
3. **Isolation grain = evidence, not assumption.** Any engine with global mutable state gets
   OS-process isolation (Singular's kernel today; any future CAS or TN library is analyzed the
   same way before threading is ever considered).
4. **Partition safety.** Disjoint + exhaustive partition of the work set, asserted BEFORE
   launch; at merge, every item's result present EXACTLY once (overlap = hard error, missing
   coverage = hard error); failed workers name themselves; partial artifacts survive.
5. **Set-level operations are barriers.** Any statement quantifying over a whole set
   (completeness certificates, class partitions, dedup, ledgers, reports) waits for its full
   input set.
6. **Ordered mutable sinks have a single writer.** Append-only logs / seq-numbered stores are
   written by one serialized writer; workers produce immutable artifacts only.
7. **Determinism.** Results must be invariant under chunking choice, scheduling order, and
   worker count; anything order-dependent is canonicalized before emission.
8. **Boundary contracts.** Every parallel boundary passes schema validation, exactly like every
   serial one.
9. **Stations are BORN parallel (and budgeted).** A new mechanical station that sweeps a corpus
   (mint, certify, replay, classify, ...) is implemented against the committed budgeted driver
   from its FIRST full run — per-item process isolation, per-item budgets, resume markers,
   fragment sinks, single-writer merge. A bare serial sweep is permitted only as a smoke test
   on validation-scale inputs; launching one against a full corpus is a rule violation, not a
   shortcut. (Observed failure that fixed this rule: the first spine mint ran serial with no
   budget and no resume marker, and one ring ground a single core for ~2h.) The construction
   plan names each step's execution harness EXPLICITLY — "which driver" is part of the design,
   never an at-launch improvisation.
9a. **Memory is a budgeted resource, exactly like wall-clock.** Each campaign class carries a
   per-worker peak-RSS ENVELOPE from its own telemetry (p95 of recorded peaks); admission sets
   jobs = min(cpu rule, floor((total RAM - system reserve) / envelope)); workers get a GC
   heap-size hint; and the driver's WATCHDOG samples child RSS -- a child breaching its
   envelope is killed into an honest, resumable MEM_BUDGET row (the TIMEOUT lane's sibling;
   solo retry with the full-machine envelope), and a breached global available-memory floor
   PAUSES admission, never kills. Forced by the 2026-07-22 OOM crash that took the whole
   machine and every running campaign with it: a global catastrophe becomes a per-item named
   verdict.
9b. **A step "closes" at its QUANTIFIED claim, counted in the finest unit.** "29/30
   rings" hid 19.3% entry-level spine coverage (one ring held 81% of all entries). Progress
   accounting uses the deliverable's own quantifier -- entries, not containers -- and a step
   with ANY residue stays OPEN; residues move to named walls but never flip the step's state.
10. **Campaign isolation.** Long-running campaigns launch from CODE SNAPSHOTS pinned to a commit
   (`git archive <sha>`), never from the mutable working tree — a multi-phase campaign's later
   phases start fresh processes that would otherwise load mid-edit code, silently mixing two code
   versions inside one evidence artifact. Environment mutation (any package operation) happens
   only in campaign-free windows, and only on OVERLAY copies of the env (the production
   Project/Manifest never mutates while anything runs under it). Output files are exclusive to
   one campaign generation: on relaunch, previous writers are confirmed dead by literal PID
   before a results file is reused, and a mixed-generation file is truncated, never merged.
   Every campaign artifact records the code snapshot's commit sha.
   HOST-SIDE ADDENDUM (2026-07-21, empirically forced): the agent host's task tree reaps
   long-running background tasks on events unrelated to the task (observed: 16-min tasks
   killed while a 3.4h sibling completed; no OS memory kills logged). Campaigns expected to
   run beyond ~10 minutes therefore launch DETACHED from the host task tree (nohup/setsid,
   reparented to init) with a re-armable sentinel for self-monitoring; host-tree background
   tasks are for short jobs only. The resume machinery (markers, exclusive sinks) makes any
   surviving kill a bounded single-item loss, never a campaign loss.

Current instantiations (examples, not the rules): the categorification ladder's parallel unit is
`object × branch` with the trust chain serial within a branch (rules 1–2); R4/gauge-class are
within-ring barriers (rule 5); `ring_pipeline --jobs` = ring-grain worker pool with a serialized
ingest tail (rules 3, 6); `prototype/verify_parallel.py` + `merge_verdicts.py` = partitioned
batch classify with coverage-checked merge (rule 4).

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

## The orchestrator — built; standing execution targets

`ring_pipeline`: one command running the loop body above with per-stage budgets, quarantine,
idempotent resume, and native JSONL artifacts at every boundary. The first real campaign
execution happened on `FR_7_1_2_12` (N-only intake; honest TIMEOUT at
budget, resumable — and the run that established corpus finding #2's constructive-truth lane);
the standing execution targets are the answer-key adapters and the E2E clean-room replay (#45).
