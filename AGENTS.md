# AGENTS.md — agent session router (vendor-neutral)

This file routes; it owns no rules. Every rule below links its owner — read the owner before
acting on the summary. It is written for ANY agent harness (Claude Code, Codex-style CLIs,
API-driven runners, humans): the framework is the REPOSITORY — contracts, verbs and gates —
and every model is an untrusted client of it. CLAUDE.md is a pointer to this file; other
harnesses read it directly.

## Boot order

1. `python3 scripts/task_ledger.py show` + [tasks/checkpoint.json](tasks/checkpoint.json) —
   where execution stands ([tasks/README.md](tasks/README.md)).
2. [docs/ROADMAP.md](docs/ROADMAP.md) — THE canonical map: scope, stages, status, the problem
   register (named walls W1–W7, trust residuals, engineering debts).
3. [STATUS.md](STATUS.md) — finer phase history only (superseded as the stage map).
4. [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md) — working style and proof boundaries.

**Verdict-semantics authority:**
[ADR 0011](docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md) +
`prototype/jl/src/Verify.jl`: the verifier CLASSIFIES; `DISPROVED` = inconsistent only;
non-unitary objects are catalogue entries, never rejections. (The 2026-07-22 retraction
bleed in THEORY_AND_REALIZATION_CONTRACTS.md, CREDIBILITY_GRADING.md, SCIENCE_OVERVIEW.md,
STATUS.md §L5 and prototype/README.md was cleaned in the 2026-07-23 full-corpus doc audit;
the legacy sympy lane's historical L5 gate is annotated as superseded E3-oracle behavior.)

## Invariants (enforced mechanically at commit/push/CI; see "The vendor-neutral frame")

1. **Scientific correctness strictly dominates performance and resource use** — an
   optimization may preserve or strengthen the scientific contract, never narrow its
   proposition, exactness, required coverage, independent replay or fail-closed semantics.
   Resource exhaustion remains `TIMEOUT`, `UNRESOLVED` or incomplete work; it never lowers
   the evidence bar. Owner:
   [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).
2. **Mechanized data path** — `kb/`, `rings/`, `prototype/fixtures/`, `tasks/ledger.jsonl`
   are written only by their committed writers; no hand edits, no LLM in the data path.
   Owner: [docs/ROADMAP.md](docs/ROADMAP.md) §3 + docs/design/ring-pipeline.md. Writers: the
   kb-ingest and ring-campaign playbooks; the ledger CLI.
3. **All focused suites pass before push** (the pre-push gate runs them, ~1 min). Commit/push
   cadence owner: [docs/REPOSITORY_GOVERNANCE.md](docs/REPOSITORY_GOVERNANCE.md).
4. **No verdict collapse** — TIMEOUT, unsupported input and implementation failure are
   operational states, never refutation or acceptance; failure to find a witness is not a
   refutation. Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
5. **No silent truncation** — a hidden top-k/cap/clip is truncation, not optimization.
   Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).
6. **Refutation prior** — on any mismatch vs an external corpus, the first hypothesis is
   our-side error; run the refutation-dossier playbook's ladder before drafting any
   refutation. Owner: [docs/ROADMAP.md](docs/ROADMAP.md) §2.
7. **NO-LEAK coverage** — a red `python3 prototype/coverage_audit.py` blocks step closures
   and the DONE gate; its red list IS the todo inventory.
8. **Two human gates only** (rule evolution; genesis). LLMs propose, critique and explain;
   they never issue scientific verdicts. Owner:
   [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).
9. **Every finite bound has a declared semantic type** — it is either part of the stated
   finite proposition, a lossless/exact transformation, a proposer-only search control, or
   an operational stop. Only the first two may support a terminal scientific verdict.
   Every proposer/operational miss remains explicit and has a tested fail-closed path.
   Owner: [docs/PROJECT_CONSTITUTION.md](docs/PROJECT_CONSTITUTION.md).
10. **Positive witnesses and replay admission are monotone** — one independently verified exact
    object immediately defeats a conflicting `NONE`/`NOCAT` claim, even if later enumeration
    work is incomplete. An exact engine-side count remains useful evidence, but a
    release-facing completeness grade requires its declared theorem or independently replayed
    witness path. Owner: [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md).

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
- There is deliberately no TODO.md; coordination = docs/ROADMAP.md + the tasks/
  ledger (STATUS.md = finer phase history).

## Commands

- Ops verbs (orchestration face, docs/design/agent-harness.md): `python3 prototype/ops.py
  status | launch | campaign | ship | audit | query | conformance | agent` (harvest stays
  with the kb-ingest playbook; an ops verb for it is planned, not yet implemented)
- Agent system (the autonomous work loop; owner docs/design/agent-system.md): `agent
  next | step | enqueue | loop [--poll N] | gate | reclaim` — scheduler over ledger
  `exec:` tasks -> executor (session kinds on an untrusted backend: claude-cli |
  openai-compat | fake; VERB kinds run committed ops verbs deterministically, zero LLM)
  -> mechanical adjudication -> ledger advance; accepted artifacts land in the
  `proposals/` inbox (non-canonical, unguarded by design); lease/retry supervision
  escalates exhausted tasks to the blocked HUMAN-GATE queue (`agent gate`); WAITING
  tasks (campaign still live) are visible skips, polled by `--poll`.  The theory-side
  campaign lifecycle chains as verb kinds: retry-wave (`campaign resume`) ->
  harvest-validate -> audit-claims -> local KB commit (RULED; the commit verb kind is
  increment-4 work, pending — until it lands the chain stops at ready-to-ship; the
  loop's authority ends at the local commit either way: PUSH stays outside the loop;
  ruling + details in docs/design/agent-system.md).
- One-command contributor check (any harness, any model):
  `python3 prototype/ops.py conformance`
- Focused suites (= the pre-push gate, one script, also run by ship):
  `./scripts/prepush_suites.sh`
- Coverage: `python3 prototype/coverage_audit.py [--json out.json]`
- Privacy: `./scripts/privacy_scan.sh incremental` — the pre-push content scan (verified
  frontier: only new blobs re-scanned; ruleset change / missing frontier / missing tip ⇒
  cold full rescan; weekly CI re-runs `all`). Scope includes COMMIT MESSAGES and the
  conversation-bleed tripwire (committed content and messages are English-only; CJK is a
  finding; five pre-tripwire commits + six historical blob versions are named debt in the
  scanner). Per-file `file <path>` via the post-edit hook; self-test
  `./scripts/test_privacy_scan.sh`. Both scans run inside `prepush_suites.sh`, so hook and
  ship pushes meet them mechanically.
- Ledger: `python3 scripts/task_ledger.py show | add | set | note | validate`
  (committing ledger/data-tree changes needs the explicit `AUTOTQFT_DATA_COMMIT=1`
  acknowledgment — the pre-commit guard asks for it).
- Dashboard (read-only status view): `python3 scripts/dashboard.py build | serve | json`

## The vendor-neutral frame

The framework survives model/vendor change because nothing load-bearing lives in a vendor
surface. Single source, generated adapters; enforcement never relies on the agent's honor:

- **Profiles** — [harness/profiles/](harness/profiles/) is the ONE source for every agent
  role and subagent (description + tool policy + ops-verb whitelist + system prompt).
  `python3 harness/gen_adapters.py` regenerates the vendor surfaces (`.claude/agents/*` and
  `harness/generated/*.system.md` for API-driven runners); `--check` fails on drift and runs
  inside conformance. Edit profiles, never the generated files.
- **Enforcement ladder** — (a) CI + branch protection: authoritative, vendor-proof;
  (b) native git hooks (`scripts/githooks/`, one-time `./scripts/install_githooks.sh`):
  pre-commit data-path guard + append-only ledger check, pre-push gate — active for ANY
  process using git; (c) per-vendor niceties (`.claude/settings.json` hooks) are UX only
  and carry no correctness.
- **Contracts** — free-form agent reasoning necks down at versioned contracts
  ([harness/contracts/](harness/contracts/) for the realization side, `prototype/db_schema.py`
  for the theory side); validators judge, models propose.

## Harness surfaces (generated / adapter level)

Playbooks (Claude-skill form under `.claude/skills/`, content vendor-neutral):
`ring-campaign` (launching any pipeline/certificate campaign), `witness-replay`,
`kb-ingest`, `refutation-dossier`. Agent profiles (source in harness/profiles/):
`claims-audit` (counts vs artifacts, run after harvests and before closures),
`docs-consistency` (after doc-heavy or ADR commits), `campaign-babysitter` (spawn at launch
for any campaign expected to run more than a few minutes). Claude-specific hooks live in
`.claude/settings.json` + `scripts/hooks/` (data-path guard, pre-push gate, per-file
privacy lint) — the same rules the vendor-neutral git hooks enforce for everyone else.
