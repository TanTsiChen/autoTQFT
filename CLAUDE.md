# CLAUDE.md — agent session router

This file routes; it owns no rules. Every rule below links its owner — read the owner before
acting on the summary.

## Boot order

1. `python3 scripts/task_ledger.py show` + [tasks/checkpoint.json](tasks/checkpoint.json) —
   where execution stands ([tasks/README.md](tasks/README.md)).
2. [docs/ROADMAP.md](docs/ROADMAP.md) — THE canonical map: scope, stages, status, the problem
   register (named walls W1–W7, trust residuals, engineering debts).
3. [STATUS.md](STATUS.md) — finer phase history only (superseded as the stage map).
4. [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md) — working style and proof boundaries.

**Known-stale prose (audit 2026-07-22; ledger AUD-10/AUD-11):** the unitarity-verdict
semantics suffered retraction bleed in THEORY_AND_REALIZATION_CONTRACTS.md,
CREDIBILITY_GRADING.md, SCIENCE_OVERVIEW.md and STATUS.md §L5. Authority there is
[ADR 0011](docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md) +
`prototype/jl/src/Verify.jl`: the verifier CLASSIFIES; `DISPROVED` = inconsistent only;
non-unitary objects are catalogue entries, never rejections.

## Invariants (hooks enforce 1 and 2 mechanically)

1. **Mechanized data path** — `kb/`, `rings/`, `prototype/fixtures/`, `tasks/ledger.jsonl`
   are written only by their committed writers; no hand edits, no LLM in the data path.
   Owner: [docs/ROADMAP.md](docs/ROADMAP.md) §3 + docs/design/ring-pipeline.md. Writers: the
   kb-ingest and ring-campaign skills; the ledger CLI.
2. **All focused suites pass before push** (the pre-push hook runs them, ~30 s). Commit/push
   cadence owner: [docs/REPOSITORY_GOVERNANCE.md](docs/REPOSITORY_GOVERNANCE.md).
3. **No verdict collapse** — TIMEOUT, unsupported input and implementation failure are
   operational states, never refutation or acceptance; failure to find a witness is not a
   refutation. Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
4. **No silent truncation** — a hidden top-k/cap/clip is truncation, not optimization.
   Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
5. **Refutation prior** — on any mismatch vs an external corpus, the first hypothesis is
   our-side error; run the refutation-dossier skill's ladder before drafting any refutation.
   Owner: [docs/ROADMAP.md](docs/ROADMAP.md) §2.
6. **NO-LEAK coverage** — a red `python3 prototype/coverage_audit.py` blocks step closures
   and the DONE gate; its red list IS the todo inventory.
7. **Two human gates only** (rule evolution; genesis). LLMs propose, critique and explain;
   they never issue scientific verdicts. Owner:
   [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).

## Environment

The repo commits CONTRACTS, never machines: no interpreter path, venv/conda name, or host
detail is checked in.  Machine-local setup lives in gitignored `.autotqft/env.local`
(sourced by the gate script when present — ops meets it via ship -> suites; may export
`AUTOTQFT_PYTHON`).

- Python: `python3` from PATH (or `AUTOTQFT_PYTHON`); prototype suites are stdlib+sympy.
- Julia exact core: `prototype/jl` (Manifest-pinned; deps = Singular/Nemo/Hecke, not full
  Oscar). `JULIA_BIN`, `JULIA_VERIFY_PROJECT`, `JULIA_SYSIMAGE` (see
  `prototype/jl/latest_sysimage.sh`).
- External corpora are LOCAL and env-located, never vendored: `ANYONWIKI_DIR`,
  `GANNONHOEHN_DIR`, `KAC_BIN`. Production runs leave `ANYONWIKI_DIR` unset (the five
  firewalls, ROADMAP §2).
- Lean lane: `prototype/lean` (lake, toolchain-pinned).
- There is deliberately no TODO.md; coordination = tasks/ ledger + STATUS.md.

## Commands

- Ops verbs (orchestration face, docs/design/agent-harness.md): `python3 prototype/ops.py
  status | launch | campaign | ship | audit | query` (harvest stays with the kb-ingest
  skill; an ops verb for it is planned, not yet implemented)
- Focused suites (= the pre-push gate, one script, also run by ship):
  `./scripts/prepush_suites.sh`
- Coverage: `python3 prototype/coverage_audit.py [--json out.json]`
- Privacy: `./scripts/privacy_scan.sh incremental` — the pre-push content scan (verified
  frontier: only new blobs re-scanned; ruleset change / missing frontier / missing tip ⇒
  cold full rescan; weekly CI re-runs `all`). Scope includes COMMIT MESSAGES and the
  conversation-bleed tripwire (committed content and messages are English-only; CJK is a
  finding; five pre-tripwire commits + six historical blob versions are named debt in the
  scanner). Per-file
  `file <path>` via the post-edit hook; self-test `./scripts/test_privacy_scan.sh`. Both
  scans run inside `prepush_suites.sh`, so hook and ship pushes meet them mechanically.
- Ledger: `python3 scripts/task_ledger.py show | add | set | note | validate`
- Dashboard (read-only status view): `python3 scripts/dashboard.py build | serve | json`

## Harness

Skills: `ring-campaign` (launching any pipeline/certificate campaign), `witness-replay`,
`kb-ingest`, `refutation-dossier`. Agents: `claims-audit` (counts vs artifacts, run after
harvests and before closures), `docs-consistency` (after doc-heavy or ADR commits),
`campaign-babysitter` (spawn at launch for any campaign expected to run more than a few
minutes). Hooks live in `.claude/settings.json` + `scripts/hooks/` (data-path guard,
pre-push gate, per-file privacy lint).
