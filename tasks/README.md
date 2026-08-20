# tasks/ — the machine-readable coordination ledger

**Status:** operative; this is the repository's execution-state ledger and
implements the minimal `TaskStateRecord` form registered in
[core model](../docs/CORE_MODEL.md) §4. It is not the future authoritative
released-science ledger or its one-time genesis.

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

A broad task ID does not make all of its subpropositions universal blockers.
ROADMAP section 5 classifies work by the selected discovery, family, census,
external-union, or genesis claim. Preserve every open ledger item, but execute
it as a hard prerequisite only when the selected claim contains its proof
denominator.

The current active theory task is `T-EXT-OBJECT`: complete the scientific
content and successor profiles of all three external databases, then validate
the source-blind product against them. Unknown-category search becomes the
primary scientific target only after that correctness gate, but its source-
blind high-throughput implementation and profiling proceed now in parallel so
the product denominator can expand without idle development. It receives no
external rows or activation authority. Both the benchmark and a real discovery
remain required for Stage-I activation.
