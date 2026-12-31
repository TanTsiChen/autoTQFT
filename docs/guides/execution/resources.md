# Plan and monitor resources

[Running and resuming large calculations](../execution.md) · [Documentation](../../README.md)

## Memory estimates and host capacity

Keep machine capacities and spare-memory settings in local deployment
configuration. There is no repository-wide RAM amount, spare-memory amount
or reserved fraction. A shared development machine can leave more room for
other work than a dedicated production node. Configure a production pool from
the granted execution-node allocation and necessary system headroom, not by
copying a development pool. A pool's capacity covers all concurrent task trees
together; it is not a separate allowance for each task. The numerical agent
plans against that stable authorized capacity; current availability determines
when a selected calculation can start.

Estimate the complete solver/measurement path and its peak simultaneous
storage, with reasonable uncertainty margins. Estimates coordinate concurrent
execution; they do not set scientific scope or runtime termination thresholds.
Configure actual capacity through the existing local execution inputs without
encoding hardware in the lattice contract. Local resource unavailability does not
establish production infeasibility or reject a candidate. Before a production
launch, reassess the complete workload against its actual allocation; local
implementation tests need not reproduce the production size.

Within the selected allocation, prioritize time complexity and complete-workload
elapsed time over a smaller RSS peak. Use additional memory when a fixed-workload
comparison demonstrates a net time benefit, including preparation, verification
and cleanup. Prefer mathematical reduction and removal of repeated work;
do not add speculative caches or trade substantial time for already-safe space.
Track memory growth so a faster small case does not hide infeasible scaling.

Record bytes and units explicitly: GB is decimal and GiB is binary. Distinguish
the requirement estimate, authorized capacity, temporary availability,
a comparison's optional performance target, and any actual
host-protection stop. A safety stop needs a task-specific safety reason; a benchmark
target does not supply one. Review the aggregate of concurrent task trees,
OS/development needs, RSS trend and compression/swap pressure, not only one
worker's peak. Reduce concurrency before proliferating memory-saving machinery.

RSS alone can conceal compressed or swapped native allocations. When memory
growth is suspect, also inspect the platform's footprint and compression/swap
accounting. Keep current usage, recorded peak and merely reserved virtual
address space distinct. A later garbage-collection drop does not erase an
excessive peak; a large virtual reservation alone is not physical exhaustion.

Old 3/8/12-GiB experiments keep their original cost outcomes and immutable
outputs. Those targets do not block current complete-chain qualification.
Do not reuse a stopped experiment's launcher unchanged if it embeds such a
limit; prepare the selected next run with its current authorized allocation instead.
The retained ring/campaign CLIs default optional memory stops to zero (off);
leave that contract intact rather than installing a new global watchdog.
New bounded comparisons still declare their time budget and terminal question;
changing memory policy does not authorize unlimited retries or old-job restarts.

## Visible process durability

For local work outside a batch scheduler, run the computation itself in a
descriptively named `tmux` session. Use one session per task and name its windows
or panes `compute` and `progress`. Running only the controlling client in `tmux`
is insufficient.

For batch numerical work, the compute-side scheduler owns the complete driver
and solver process tree. Stage frozen inputs and dependencies there before
admission; SSH is only a control transport. Do not tie accepted work to a
foreground SSH process, agent heartbeat, provider credentials, streamed logs or
session cleanup. Follow the [execution lifetime boundary](../../design/numerical-input.md#execution-lifetime-and-backend-choice)
and qualify the chosen adapter with bounded disconnection/reconciliation
checks before a long launch. The local numerical connection is described
under [persistent numerical execution](../comparison.md#persistent-numerical-execution);
cluster adapters and solver resume require separate qualification.

The numerical agent may inspect intermediate diagnostics and request supported
stops or parameter changes through the separate
[live supervision boundary](../../design/numerical-input.md#live-supervision-and-interventions).
Keep the watcher read-only; the executor applies and records authorized controls.
Loss of the monitoring connection leaves the current plan and stopping rules
in effect.

The repository intentionally has no generic durable-supervisor service.
`tmux` supplies process lifetime and visibility; scientific recovery remains a
separate local contract. It survives a client disconnect but not a host reboot.
After a host interruption, first inspect the expected terminal artifact and
the task's declared whole-unit resume boundary; never infer resumability from a
live-looking progress log.

## Observability-before-launch

Before starting a known-long real run, exercise its progress path on the
smallest representative exact input and on a fake failure. Test the composed
producer-to-output path: independently passing pacing tests can still hide
events when two layers throttle them. Require:

- immediate entry and terminal events around every known expensive phase;
- an exact completed/total counter for finite loops;
- meaningful basis, queue, degree, protocol, or subphase movement for opaque
  symbolic algebra when available;
- elapsed time and exact input/output sizes on return; and
- byte-identical scientific output when the observation sink fails.

Publish a percentage only for a defensible finite denominator; any remaining-time
projection must state its measured basis and assumptions. A historical duration
or matching configuration label does not establish remaining work for opaque
algebra. A watcher may show resource movement but cannot repair an internally
opaque phase or establish liveness from a log alone.

The read-only progress renderer is:

```sh
"$AUTOTQFT_PYTHON" scripts/watch_operational_progress.py --help
```

Use its exact options recorded by the owning task. One watcher observes one
worker; it does not launch, supervise, resume, stop, or validate that worker.
Progress lines use ordinary JSON: raw UTF-8 and escaped text have the same
meaning, without Unicode normalization or a canonical-byte requirement. The
reader still rejects duplicate keys, non-finite numbers and malformed event
fields; counters remain typed integers and authority flags must remain false.
Opaque messages are preserved on read and control characters escaped for display.
The same command owns offline analysis; the separate analyzer is retired:

```sh
"$AUTOTQFT_PYTHON" scripts/watch_operational_progress.py --analyze \
  selected=/path/to/producer-progress.jsonl --json
```

This reads the opened file's observed prefix, so an active append is not an
error. Incomplete final JSON remains ignored, not accepted as an event. Online
follow resets its pending line and per-source histories after file replacement
or observed truncation; it must not join two runs merely because a path is
reused. Keep an independent output root for each run. Native long-line snapshots,
finite-loop denominators, rolling native-event trends and task-chosen report
intervals remain observational; neither queue motion nor a recent log timestamp
proves liveness, completion, a scientific verdict or a strategy winner. Opaque
Singular work has no global completion fraction or ETA. The separate label-based
terminal-calibration protocol and its `--configuration`/`--calibration` options
are retired. Historical commands remain replayable at their producing Git
revision, without a compatibility launcher in current main.

The generic exact C4 solver uses `AUTOTQFT_C4_EXACT_GB=std` by default.
Its other current choices are `slimgb`, `localized_m1_std` and
`subset_unit_then_std_v1`. The localized choice performs the checked M1/unit
reductions before a full standard-basis call; the subset choice is a bounded
unit-ideal proposal followed by the complete fallback on a miss. Neither
changes the requested equation domain, certificate replay or validity rule.
Incremental batch strategy names are retired, not aliases. Historical runs
use their recorded producing revision; do not restart one merely to replace
its strategy name. The full standard-basis path retains native Singular
protocol output when observation is enabled; it has no reliable global-work
percentage for an unfinished basis computation.

## Minimal resume boundary

Resume may reuse only a whole independently closed unit when all relevant
scientific inputs, source bytes, environment/runtime bindings, rules, and
denominators match. Reopen the unit before skipping it.

Do not persist or reuse partial Newton iterations, partial Singular bases,
incomplete compiler output, or interrupted verifier state. Complete compiler
artifacts may be immutable inputs to a later verifier, and completed retained
results/databases may be immutable inputs to later stages, but neither is
attempt-resume state. Invalidated code or data are never retained merely to
save computation.

## Controlled concurrency

Heavy tasks may run concurrently only when their checkouts and writable roots
are independent and measured CPU/memory headroom is adequate. Decide in
advance which task yields at a natural local checkpoint if pressure rises.

Do not launch background work merely to occupy idle cores. Every process must
have a named scientific or validation purpose, one visible owner, and one
progress surface. Core development continues in the primary worktree while
the admitted long tasks run.

---

[Running and resuming large calculations](../execution.md)
