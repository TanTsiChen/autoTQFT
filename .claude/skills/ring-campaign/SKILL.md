---
name: ring-campaign
description: Launch, resume or smoke-test an autoTQFT production/certificate campaign (ring_pipeline.py or s2_campaign.py) with the correct jobs/budget/isolation flags. Use whenever running rings through the pipeline, minting spines/edges, or running strata/hexagon certificate sweeps - the harnesses are named in the plan (parallelism rule 9), never improvised.
---

# Running a campaign

Both drivers implement the general parallelism rules (docs/design/ring-pipeline.md): process-
per-item isolation (Singular's kernel is not thread-safe — the process IS the correctness
grain), single-writer output, honest TIMEOUT/MEM lanes, idempotent resume. Serial runs are
for validation-scale smoke tests only.

Environment (both): `JULIA_BIN` (default julia), `JULIA_VERIFY_PROJECT` (default
prototype/jl). `JULIA_DEPOT_PATH` passes through in both drivers; `JULIA_SYSIMAGE` is
honored by both drivers when set (each adds `-J`).
Sysimage: check `prototype/jl/latest_sysimage.sh`. Python side: `python3` from PATH
(machine-local setup lives in gitignored `.autotqft/env.local`, never in committed files).

Solver-lane env vars (read by the Julia core, `prototype/jl/src/Solve.jl` — these change
the pentagon engine/presolve lane): `AUTOTQFT_PENTAGON_ENGINE` (default `singular`;
`msolve` = the UNTRUSTED proposer lane), `AUTOTQFT_PENTAGON_PRESOLVE`,
`AUTOTQFT_PRESOLVE_BUDGET`, `AUTOTQFT_PRESOLVE_MAX_POPS`,
`AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS`, `AUTOTQFT_PRESOLVE_UNITS` (`0` = kill switch),
`AUTOTQFT_MSOLVE_DRYRUN`, `AUTOTQFT_PRESOLVE_STATS_ONLY`. WARNING: campaigns inherit
exported shell state, so production launches must leave ALL of these unset.

## Production chain — `prototype/ring_pipeline.py`

```
python3 ring_pipeline.py --run <run_dir> [--jobs N] [--budget SECONDS|0] [--no-ingest] \
                        [--mem-envelope-gb G] <spec.json | dir> ...
```

- Intake is spec@v1 (partial layers OK: N-only / N+F / N+F+R). One in-process Julia run per
  ring: rung-0 gate → verify present layers → solve missing → certify → R4 → classify.
- `--jobs 0` = auto. `--mem-envelope-gb` arms the rule-9a worker-process-tree RSS
  watchdog (breach → honest MEM_BUDGET quarantine, not an OOM crash). Use it for an
  intentional pressure profile; `0` disables it, especially during final validation.
  The OOM catastrophe is why explicit host protection exists, not a reason to make one
  envelope a scientific boundary. The portable aggregate is conservative for fork-shared
  pages.
- A positive `--budget` is also an operational watchdog and `--budget 0` disables it.
  Any resource-stopped item remains in the active residual set; whole-set closure requires
  zero residual.
- In the manifest-bound C4 lane, `AUTOTQFT_C4_BOUNDED_STAGE_BUDGET` limits only the
  forked bounded Gröbner proposer. Expiry falls through to the general exact solver and has
  no scientific meaning. Do not describe this as a general per-stage budget.
- The manifest pins initial and fallback presolve queue-pop counts for a reproducible exact
  prefix. The wall-clock presolve budget is only a host-protection backstop; neither stop is a
  mathematical bound or a negative result. The corrected C4 v2 manifest currently uses 120,000
  pops after `R7_029` passed 100,000 before reaching its exact fixpoint; this is a calibrated
  operational value, never a permanent scientific cap. Zero disables the presolve
  wall-clock or queue-pop control; a partial exact trace still falls through to the
  complete solver.
- C4 has 18 historical targets plus six exact-positive invalidations. The
  frozen computation produced 18 engine-side `EMPTY` results after an
  operational 8-GiB stop and same-snapshot 10-GiB resume, but the consumer
  cannot independently replay the certificate content. All 18 NOCAT rows are
  therefore `UNDER_REVIEW`, excluded from product authority and pending
  successor replay/remint. The six exact positives remain authoritative
  invalidations. The envelope change had no scientific meaning and changed
  neither the proposition nor the evidence threshold.
- In `toric-branch-witness@v3`, `branch_partition_exhaustive=false` is intentional: the replayer
  checks one exact identity in the complete transformed localized ideal instead of claiming an
  exponential branch table. Finite-field support is proposal-only; exact `QQ` re-solving and
  independent replay are mandatory.
- `--no-ingest` for dry runs; otherwise KB ingestion happens serially in the main thread.
- Production runs leave every external-source input unset:
  `AUTOTQFT_EXTERNAL_DB_ROOT`, `ANYONWIKI_DIR`, `GANNONHOEHN_DIR`,
  `KAC_ARCHIVE`, `KAC_BIN`, `KAC_SOURCE_CAPTURE`, and
  `KAC_VALIDATION_DERIVED` (seven firewall variables: external data never
  enters or steers production). Only validation or source-capture runs set the
  relevant variables.
- Legacy `ring_pipeline.py` ingestion writes the debug KB only. It is not the
  new product current-view/writer. An authority-free common-writer candidate
  is implemented for complete causal packages and passes a real two-package
  existing-identity extension. Product activation still requires authenticated
  release/bootstrap, unsupported-profile no-write behavior, canonical
  scientific-root comparison, and writer activation.
- Resume = re-run the same command: terminal rings (OK/GATE_FAILED/UNSUPPORTED/EMPTY) are
  skipped, UNRESOLVED/TIMEOUT re-run, ingestion re-attempts idempotently.
- Resume only through the selected driver's own conservative contract, normally
  by re-running the identical command against the same campaign root so that
  root-last terminal items are skipped. Run the frozen command itself in visible
  `tmux`; no generic detached campaign registry is a resume authority. A
  `MEM_BUDGET` outcome is a reason to improve the exact algorithm or raise the
  operational envelope, never to narrow the proposition or evidence threshold.

For the retained historical-NOCAT claim, the manifest-bound foreground entry
is `python3 prototype/nocat_recert.py run --manifest <manifest> --spec-dir
<spec-dir> --run <run-dir>`. Run that command from its frozen safe copy inside
`tmux`; re-running it against the same root is the only resume operation.

## Certificate campaigns — `prototype/s2_campaign.py`

```
python3 s2_campaign.py --mode ring|hex|spine|edges --results <results.jsonl> \
                      --code <snapshot-prototype-dir> [--jobs 0] [--budget SECONDS|0] <items...>
```

- `--code` points at a CODE SNAPSHOT (rule 10: campaigns launch from a snapshot, never the
  mutable working tree). Governed positive-strata runs additionally bind each declared
  spec hash. Items are spec files for ring/hex, RING IDS for spine/edges.
- Per-item budget expiry appends a resumable TIMEOUT_BUDGET row; relaunch skips non-TIMEOUT
  keys. `WITNESS_DIR` passes through for witness emission.

## After any campaign

1. `python3 prototype/coverage_audit.py` — a red audit blocks a closure only
   when its declared complete denominator contains those leaks; its red list
   remains part of the full todo inventory. Green is only accounting
   completeness; named-deferred or operational residuals required by the
   selected claim still block that claim.
2. Witness sweeps → the witness-replay skill.
3. Update `tasks/` (ledger state + checkpoint): ledger updates go through
   `python3 scripts/task_ledger.py` ONLY (hand edits are hook-blocked). Reconcile
   STATUS/ROADMAP if a milestone moved — a docs edit through the normal review path.
   Never hand-edit kb/, rings/ or fixtures — the drivers write them.
4. For long runs, monitor the real process and coarse durable outputs while
   continuing nonconflicting work. Use the available babysitter profile when
   useful, but do not build an extra monitoring system or add frequent
   scientific-loop file writes merely to observe progress.
