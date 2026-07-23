# tasks/ — the machine-readable coordination ledger (pre-ledger form)

**Status:** operative; the minimal `TaskStateRecord` form anticipated by the
documentation guide's "until a structured task ledger exists" conditional and
registered in [core model](../docs/CORE_MODEL.md) §4. At ledger genesis these
events replay into the ADR 0003 store like every other record class.

## Files

- **`ledger.jsonl`** — append-only task events (`create` / `state` / `note`), written ONLY
  through [`scripts/task_ledger.py`](../scripts/task_ledger.py) (the PreToolUse guard hook
  blocks hand edits). States and maintenance rules are STATUS.md's, mechanized: ids never
  reused, `done` requires evidence, `blocked` records its blocker, `superseded` records its
  successor, nothing is deleted.
- **`checkpoint.json`** — the lightweight resumable checkpoint of
  [Project Continuity](../PROJECT_CONTINUITY.md) ("Lightweight resumable checkpoint"): the
  ONE in-flight multi-step task's completed/remaining obligations and base commit, so a fresh
  session resumes from durable state. Mutable scratch — overwrite freely, `null` it when the
  work lands. Authoritative only until reconciled into the ledger/STATUS.

## Session protocol

Boot: `python3 scripts/task_ledger.py show` + read `checkpoint.json`.
During work: `set <id> in_progress` when starting, `note` for material findings.
Before ending a session mid-task: update `checkpoint.json`.
Closing: `set <id> done --evidence "<commit/artifact/test>"`.

docs/ROADMAP.md is the human coordination view (STATUS.md retains phase history); if this
ledger and those disagree, reconcile there (the ledger records execution state, not
scientific verdicts).
