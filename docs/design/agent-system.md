# The agent SYSTEM (the autonomous work loop; the lead's direction 2026-07-23)

docs/design/agent-harness.md owns WHAT agents may do (contracts, lanes, roles, the
judgment-vs-mechanism split).  THIS document owns the loop that makes agents RUN: the
project's orchestrator as committed machinery instead of a human-driven chat session.
The north star requires the framework to produce the DB autonomously; that is a property
of a SYSTEM, not of any model.  Provider/vendor choice is incidental everywhere below.

## The loop

```
schedule   pick the next executable task from the ledger (single task source)
session    load the task's profile prompt, run it on an untrusted executor backend
adjudicate the per-kind mechanical validator issues the verdict (never the agent)
advance    state moves ONLY through committed writers (ledger CLI; proposals inbox)
supervise  budgets, watchdogs, retries                       (increment 2)
human gate decisions for the lead queue asynchronously; the loop never blocks on
           a human and never publishes (ship stays an explicitly invoked verb)
```

## Scheduling: the ledger is the only queue

There is no second task store.  An agent-executable task is an ORDINARY ledger task
carrying an `exec:` note whose payload is an agent-task@v1 directive:

    exec: {"kind": "propose-lattice-model", "params": {"target": "..."}}

Eligibility: state `queued`, every `depends_on` closed, directive well-formed with a
registered kind.  Order: creation order (FIFO by create seq) — the standing
work-the-queue-in-order rule, mechanized.  A malformed or unknown directive is reported
as BAD_DIRECTIVE and skipped VISIBLY (never silently dropped).  Leases/in-progress
marking for concurrent steps are increment 2; increment 1 is single-step.

## Sessions: executor backends are zero-trust plumbing

One interface (`system prompt + task prompt + budget -> text`), pluggable backends, the
CAS-backend pattern (untrusted, engineering-optimal, swappable):

- `claude-cli` — headless `claude -p` (the validated first backend);
- `openai-compat` — any OpenAI-compatible chat endpoint; endpoint/model/key come from
  the machine-local environment (`AUTOTQFT_AGENT_ENDPOINT`, `AUTOTQFT_AGENT_MODEL`,
  `AUTOTQFT_AGENT_API_KEY` via `.autotqft/env.local`), never committed;
- `fake` — deterministic output from a file; the hermetic test backend;
- a pi-class minimal agent runtime is the ADOPTION slot for tool-using sessions
  (commodity loop/provider maintenance we do not hand-roll); it plugs in as one more
  backend behind this interface when a task kind needs tools.

The profile's system prompt is the GENERATED surface (`harness/generated/<p>.system.md`)
— single source discipline: the loop consumes what gen_adapters emits, so any vendor
runner and this system read identical prompts.

## Adjudication: verdict discipline

Per-kind mechanical adjudicators; the agent's text is never the result.  Verdicts do not
collapse (owner: PROJECT_CONTINUITY.md): `ACCEPTED` / `REJECTED_CONTRACT` (validator said
no) / `PARSE_ERROR` / `TIMEOUT_BUDGET` / `RUNNER_ERROR` — the last three are operational
states, never acceptance or refutation.  A rejected or failed run leaves the task OPEN
with a ledger note naming the verdict; retry policy is supervision (increment 2).

## Recorded, not replayed

Every session is recorded like a campaign run: the full transcript (system prompt, task
prompt, raw output) lives in the machine-local work dir
(`$AUTOTQFT_WORK/agent_runs/<run_id>/`); the committed side is the artifact plus a run
manifest (`agent-run@v1`: task, kind, profile, backend, model, timings, sha256 of
prompt/output/artifact, verdict, adjudicator).  Manifests carry run ids and repo-relative
paths only — never machine-local absolute paths.

## State advance

The loop hand-writes NOTHING: ledger moves through `scripts/task_ledger.py` (the
committed writer; `done` only with evidence), accepted artifacts land in the
`proposals/` INBOX — non-canonical, agent-writable by design (the proposer profile's
`writable` tree), deliberately OUTSIDE the guarded data path.  Promotion out of the
inbox (into kb/rings/fixtures) is a separate, downstream, guarded step; the loop never
performs it and never commits or pushes.

## Task kinds (registry as of increment 2)

| kind | profile | tools | adjudicator | destination | attempts |
|---|---|---|---|---|---|
| propose-lattice-model | proposer | none | `lattice_contracts.validate_lattice_model` | `proposals/lattice_models/` | 3 |
| audit-claims | claims-audit | Read/Glob/Grep/Bash | `report_contracts.validate_audit_report` | `proposals/audits/` | 2 |
| audit-docs-consistency | docs-consistency | Read/Glob/Grep/Bash | `report_contracts.validate_audit_report` | `proposals/audits/` | 2 |

Registering a kind = (profile, prompt template, adjudicator, destination, tool set,
budget, attempt budget).  The registry is code (`harness/system/agent_system.py`); a
contract-ified task descriptor comes when a third family of kinds exists to generalize
over.  Audit kinds emit audit-report@v1 documents whose `verdict_scope` is the LITERAL
`advisory` — the constitution's no-LLM-verdicts rule encoded in the contract itself; the
adjudicator additionally cross-checks the report's audit name against the kind's mandate.

## Supervision (increment 2)

- **Leases**: every attempt marks the task `in_progress` with an `agent-lease` note
  before the backend runs, and resolves it after (done / back to queued / blocked).
  Stale leases (TTL, default 2h) are RECLAIMED with a visible note — `reclaim()` at loop
  start and on demand; never silently stolen.
- **Retry & escalation**: a failed attempt returns the task to `queued` (retryable);
  when a kind's attempt budget exhausts, the task escalates to `blocked` with a
  `HUMAN-GATE:` note.  `gate()` lists that queue — the async human gate in minimal form:
  the loop parks the decision and moves on, it never waits on a human.
- **Backend failure**: `loop()` aborts after two consecutive RUNNER_ERROR results
  (backend down) instead of burning attempt budgets; TIMEOUT_BUDGET and RUNNER_ERROR
  attempts do count toward escalation, so a flaky backend surfaces at the gate rather
  than looping forever.
- **Tool-using sessions**: a kind's tool set rides the claude-cli backend's allowed-tools
  surface (sessions run from the repo root); the openai-compat backend REFUSES tool
  kinds as a named unsupported input (never a silent degradation).  The adopted pi-class
  runtime backend will widen this.

## Increment ladder

1. **Single-step closed loop** — DELIVERED; live-fire evidence: task A-LW-001 closed
   end-to-end (Levin-Wen Fibonacci lattice-model@v1, adjudicated ACCEPTED).
   Surface: `python3 prototype/ops.py agent next | step | enqueue`.
2. **Loop + supervision + audit kinds** — DELIVERED (this section); surface adds
   `agent loop | gate | reclaim`.
3. Concurrency across lanes, richer human-gate queue semantics, the adopted runtime
   backend for tool sessions, cluster backends.

## Trust frame (unchanged, stated once)

The system and every agent on it are UNTRUSTED infrastructure; correctness lives in
contracts + validators + git hooks + CI.  The loop holds no authority the repo doesn't
grant any other process: it cannot bypass the data-path guard, cannot ship, and its
verdicts are exactly its validators' verdicts.
