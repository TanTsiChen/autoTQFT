# Task ledger

`tasks/` preserves operational coordination. It is not a scientific-claim
database and it does not own current priority.

## Files

- `ledger.jsonl` is the append-only event stream. Use
  `scripts/task_ledger.py`; do not hand-edit it.
- `checkpoint.json` is mutable session-recovery scratch for one broad in-flight
  task. It may contain a detailed backlog accumulated across earlier
  milestones. It is not attempt-resume state for scientific computation and
  does not override the roadmap.

Current facts are summarized in [STATUS.md](../STATUS.md), and execution order
is owned by [the roadmap](../docs/ROADMAP.md). Detailed open obligations remain
in the ledger/checkpoint until explicitly completed, superseded, or moved into
a reviewed successor task. Review stale tasks against the current release
scope: historical task status does not make an old implementation or experiment
a perpetual first-release requirement. Record the disposition and any surviving
scientific duty; do not silently discard current obligations.

## Ledger commands

```sh
python3 scripts/task_ledger.py show
python3 scripts/task_ledger.py validate
python3 scripts/task_ledger.py add TASK_ID "title"
python3 scripts/task_ledger.py set TASK_ID in_progress
python3 scripts/task_ledger.py note TASK_ID "bounded evidence or finding"
python3 scripts/task_ledger.py set TASK_ID done --evidence "artifact/test/commit"
```

Run `python3 scripts/task_ledger.py <verb> --help` for exact options. Task IDs
are never reused and events are never removed.

## State semantics

- `queued`: accepted work not currently active;
- `in_progress`: the current workflow is advancing it;
- `blocked`: a named external/human/technical condition prevents progress;
- `done`: its stated operational deliverable has evidence; and
- `superseded`: a named successor owns the remaining obligation.

A task state is not a mathematical verdict. Attempt exhaustion, process exit,
or a worker reporting success cannot close a scientific task unless the task's
required terminal evidence exists.

## Checkpoint boundary

The checkpoint helps a new session recover broad coordination context. It may
list completed milestones and remaining obligations. For the selected unit,
record its outcome, choice over an alternative, ending/reconsideration condition
and next decision under the [shared rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
Use the existing fields, not another task schema. For theory P1-A/P1-R, name
the framework outcome and how any selected research study investigates or
qualifies it; independent scientific output is not automatically a new release
duty. An unfinished case is not a default resume instruction. The checkpoint
does not:

- authorize reuse of partial solver/compiler/verifier state;
- keep a process alive;
- make a safe copy removable;
- supersede a released artifact or completed database; or
- serialize all parallel work behind one item.

Scientific resume is implemented only by the owning route at whole validated
units under identical bindings. Heavy process durability is provided by a
visible `tmux` session.

## Reconciliation

When task state materially changes:

1. append the event through the ledger CLI;
2. update the checkpoint if it is the active broad task;
3. update `STATUS.md` only for a compact current fact;
4. update the roadmap only if priority, dependency, or milestone order changed;
5. retain detailed evidence in a dated report when needed.

If the ledger/checkpoint and roadmap disagree, preserve the detailed tasks and
repair the current coordination view. Do not delete an inconvenient obligation
or silently make it a universal blocker.
