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
honored by s2_campaign.py ONLY (it adds `-J`) — ring_pipeline.py does not use a sysimage.
Sysimage: check `prototype/jl/latest_sysimage.sh`. Python side: `python3` from PATH
(machine-local setup lives in gitignored `.autotqft/env.local`, never in committed files).

Solver-lane env vars (read by the Julia core, `prototype/jl/src/Solve.jl` — these change
the pentagon engine/presolve lane): `AUTOTQFT_PENTAGON_ENGINE` (default `singular`;
`msolve` = the UNTRUSTED proposer lane), `AUTOTQFT_PENTAGON_PRESOLVE`,
`AUTOTQFT_PRESOLVE_BUDGET`, `AUTOTQFT_PRESOLVE_UNITS` (`0` = kill switch),
`AUTOTQFT_MSOLVE_DRYRUN`, `AUTOTQFT_PRESOLVE_STATS_ONLY`. WARNING: campaigns inherit
exported shell state, so production launches must leave ALL of these unset.

## Production chain — `prototype/ring_pipeline.py`

```
python3 ring_pipeline.py --run <run_dir> [--jobs N] [--budget 1800] [--no-ingest] \
                        [--mem-envelope-gb G] <spec.json | dir> ...
```

- Intake is spec@v1 (partial layers OK: N-only / N+F / N+F+R). One in-process Julia run per
  ring: rung-0 gate → verify present layers → solve missing → certify → R4 → classify.
- `--jobs 0` = auto. `--mem-envelope-gb` arms the rule-9a RSS watchdog (breach → honest
  MEM_BUDGET quarantine, not an OOM crash — set it; the OOM catastrophe is why it exists).
- `--no-ingest` for dry runs; otherwise KB ingestion happens serially in the main thread.
- Production runs leave `ANYONWIKI_DIR` UNSET (the five firewalls: external data never enters
  nor steers production). Only validation runs set it.
- Resume = re-run the same command: terminal rings (OK/GATE_FAILED/UNSUPPORTED/EMPTY) are
  skipped, UNRESOLVED/TIMEOUT re-run, ingestion re-attempts idempotently.

## Certificate campaigns — `prototype/s2_campaign.py`

```
python3 s2_campaign.py --mode ring|hex|spine|edges --results <results.jsonl> \
                      --code <snapshot-prototype-dir> [--jobs 0] [--budget 1800] <items...>
```

- `--code` points at a CODE SNAPSHOT (rule 10: campaigns launch from a snapshot, never the
  mutable working tree). Items are spec files for ring/hex, RING IDS for spine/edges.
- Per-item budget expiry appends a resumable TIMEOUT_BUDGET row; relaunch skips non-TIMEOUT
  keys. `WITNESS_DIR` passes through for witness emission.

## After any campaign

1. `python3 prototype/coverage_audit.py` — a red audit blocks step closure (NO-LEAK rule);
   its red list IS the todo inventory.
2. Witness sweeps → the witness-replay skill.
3. Update `tasks/` (ledger state + checkpoint): ledger updates go through
   `python3 scripts/task_ledger.py` ONLY (hand edits are hook-blocked). Reconcile
   STATUS/ROADMAP if a milestone moved — a docs edit through the normal review path.
   Never hand-edit kb/, rings/ or fixtures — the drivers write them.
4. For runs longer than a few minutes, spawn the `campaign-babysitter` agent on the run
   directory/results file at launch time.
