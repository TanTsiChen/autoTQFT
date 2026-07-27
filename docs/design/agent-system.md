# The agent SYSTEM (the autonomous work loop; the lead's direction 2026-07-23)

docs/design/agent-harness.md owns WHAT agents may do (contracts, lanes, roles, the
judgment-vs-mechanism split).  THIS document owns the loop that makes agents RUN: the
project's orchestrator as committed machinery instead of a human-driven chat session.
The north star requires the framework to produce the DB autonomously; that is a property
of a SYSTEM, not of any model.  Provider/vendor choice is incidental everywhere below.

**Implementation correction (2026-07-26):** increments 1--3 below implement a
deterministic execution and adjudication kernel. Creation-order FIFO is not the
required strategic controller. The target has one main agent nominate eligible
actions through a constrained action contract; whether candidate generation is
performed by that agent or a specialized subagent remains experimental. The
controlling design is
`agentic-theory-control-and-proposal-experiments.md`.

## The loop

```
schedule   current: pick the next executable task FIFO; target: main agent nominates an eligible action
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
registered kind. The current order is creation-order FIFO. This is the safe
deterministic kernel and fallback, not the final control policy. The target
`main-agent-action@v1` path presents typed eligible state to one main agent,
accepts a nominated action, then rechecks eligibility, capabilities, locks,
budgets, frozen-run identity, and postconditions mechanically. A malformed or
unknown directive is reported as BAD_DIRECTIVE and skipped VISIBLY (never
silently dropped). Leases/in-progress marking for concurrent steps are
increment 2; increment 1 is single-step.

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
inbox (into kb/rings/fixtures) is a separate, downstream, guarded step the loop never
performs.  The loop never pushes; it commits ONLY via the harvest-commit verb kind under
the publication ruling below (post-ACCEPTED, through the ordinary native hooks)
(pending — increment 4; until it lands the chain stops at ready-to-ship).

## Task kinds (registry as of increment 3)

| kind | profile | executor | adjudicator | destination | attempts |
|---|---|---|---|---|---|
| propose-lattice-model | proposer | session (no tools) | `lattice_contracts.validate_lattice_model` | `proposals/lattice_models/` | 3 |
| audit-claims | claims-audit | session (Read/Glob/Grep/Bash) | `report_contracts.validate_audit_report` | `proposals/audits/` | 2 |
| audit-docs-consistency | docs-consistency | session (Read/Glob/Grep/Bash) | `report_contracts.validate_audit_report` | `proposals/audits/` | 2 |
| campaign-retry-wave | orchestrator | verb (zero LLM) | `ops.py campaign resume` + registry pid-live postcondition | `proposals/ops/` | 2 |
| harvest-validate | orchestrator | verb (zero LLM) | default whole-set mode: accounting green + zero deferred/quarantine + events.jsonl seq contiguity; explicit partial-checkpoint mode is non-closure | `proposals/ops/` | 2 |
| wall-digest | orchestrator | verb (zero LLM) | `wall_digest.digest` — mechanical triage of a campaign's unresolved tail: every quarantined ring attributed to a named wall or honestly UNATTRIBUTED | `proposals/ops/` | 2 |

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
  the loop parks the decision and moves on, it never waits on a human. This is
  an operational attention queue, not a scientific terminal state or permission
  to abandon feasible work. It cannot support `done`, whole-set closure, or a
  negative verdict; a new exact route, disabled/raised watchdog, or different
  hardware must keep the obligation live.
- **Backend failure**: `loop()` aborts after two consecutive RUNNER_ERROR results
  (backend down) instead of burning attempt budgets; TIMEOUT_BUDGET and RUNNER_ERROR
  attempts do count toward escalation, so a flaky backend surfaces at the gate rather
  than looping forever.
- **Tool-using sessions**: a kind's tool set rides the claude-cli backend's allowed-tools
  surface (sessions run from the repo root); the openai-compat backend REFUSES tool
  kinds as a named unsupported input (never a silent degradation).  The adopted pi-class
  runtime backend will widen this.

## Theory-side autonomy (increment 3): verb kinds

The system's DRIVING GOAL (the lead's ruling, 2026-07-23) is the TQFT theory side running
fully autonomously first; the framework grows to the whole project from that spine. The
currently registered theory campaign-lifecycle actions are **verb kinds** —
deterministic execution of committed ops verbs with mechanical postconditions,
no LLM and no backend, with `backend: "verb"` in the manifest. This describes
the present worker kinds; it neither supplies the missing main-agent controller
nor bans untrusted theory-proposal session kinds.

- **ready predicates + WAITING**: a verb kind may declare `ready(task, directive)`;
  a not-yet-ready task (campaign still live) is a VISIBLE `WAITING:` skip at scheduling
  time — no lease taken, no ledger churn, no attempt burned.  `agent loop --poll N`
  sleeps N seconds and re-checks while tasks are WAITING; with poll unset, the loop
  exits and reports who is waiting.
- **campaign-retry-wave**: runs
  `ops.py campaign resume <id> --budget <B> [--mem-envelope-gb <G>]` with the
  budget governed by the ESCALATION-AS-DIAGNOSIS policy (lead ruling, 2026-07-24;
  the balance: on the theory side a timeout may genuinely be compute-bound, so
  discrimination comes first and attribution is the off-switch): transient/
  environmental retries re-run at the SAME budget; an UNATTRIBUTED TIMEOUT_BUDGET
  enters a bounded deterministic escalation ladder (x2 per rung, at most 2 rungs,
  parameters recorded in the verb params, per-campaign tunable) whose purpose is to
  DISCRIMINATE compute-bound from wall-bound; a top-rung timeout is handed to
  wall-digest for attribution, and an ATTRIBUTED-to-a-named-wall task NEVER
  re-enters that blind ladder (the 2026-07-23 stop ruling is the precedent:
  diagnosed walls do not get budget-doubled mechanically). Attribution is only
  the off-switch for blind escalation, never for the scientific obligation: the
  item routes to algorithm work, an explicitly disabled/raised watchdog,
  different hardware, or the operational attention queue and remains open.
  Resources beyond the diagnostic ladder arrive as explicit parameters of a
  NEW task —
  memory-envelope escalation is likewise explicit verb data, used for an attributed
  `MEM_BUDGET` outcome and never interpreted as a change in theorem scope;
  ring_pipeline's idempotent resume re-runs exactly the TIMEOUT/UNRESOLVED rings on the
  SAME snapshot code and run dir; postcondition: the resumed campaign is LIVE in the
  registry.  Items live in the machine-local registry, never in the committed ledger
  (no machine paths in canon).
- **harvest-validate**: mechanizes the kb-ingest playbook's post-ingestion checks
  (production ingest is inline in ring_pipeline). Its default
  `whole_set_closure` scope requires accounting GREEN, zero named-deferred
  items in the audited sets, zero quarantine, and
  `audited_scope_complete`. This is eligibility for the declared campaign
  scope, not a Track-T or whole-project completion claim. An explicitly
  requested `allow_partial_checkpoint` may record an accepted accounting
  checkpoint, but the artifact states that it is not scientific closure. A red
  list is the todo inventory and blocks either mode. `kb/events.jsonl` must satisfy its
  REAL seq invariant — monotone non-decreasing with the distinct seqs a gapless
  1..max range (intent+commit pairs legitimately share a seq; line-number == seq is
  the task_ledger convention, not this file's — a checker that assumed it false-red
  flagged a healthy log on first live fire, caught via the refutation prior); the
  artifact records the remaining quarantine tally and residual count — the
  input to the next wave decision, never a closure waiver.
- **The publication boundary (the lead's ruling, 2026-07-23)**: the loop HAS local
  data-COMMIT authority — after harvest-validate returns ACCEPTED, a commit verb kind
  commits the kb delta through the ordinary native hooks with a mechanically generated
  message; the ACCEPTED verdict carries machine-attestation semantics through a
  DISTINCT guard path (lead ruling, 2026-07-24): the commit verb kind does NOT
  export AUTOTQFT_DATA_COMMIT=1 (that would silently convert the human
  acknowledgment into an automatic one); instead the pre-commit guard gains a
  second acceptance mode, AUTOTQFT_MACHINE_COMMIT=<manifest-hash>, verified
  against the adjudicator's ACCEPT manifest which must cover every staged
  file — the audit trail permanently distinguishes "human acknowledged" from
  "machine attested with evidence".  PUSH
  stays outside the loop: publication to the shared remote remains an explicit
  orchestrator action until capability graduation (criterion FIXED, lead ruling
  2026-07-24): TEN consecutive fully-clean supervised cycles — clean = zero lease
  expiries, zero adjudication rejections, zero gate escalations, and a green
  accounting-green audit after each cycle, all ledger-auditable — make the case
  MECHANICAL; the graduation act itself is a rule-evolution-gate event (the lead
  flips the flag). The machine builds the dossier; the flip stays human.  Local commits observe the
  governance unpushed-commit ceiling; reaching it parks the loop at the gate.

A full theory-side cycle is now an ordinary ledger chain (depends_on ordering):
retry-wave -> harvest-validate -> audit-claims; `agent loop --poll 600` drains it
unattended once the running campaign exits.

## The algorithm-evolution lane (theory side; increment-4 scope)

The walls register and the TIMEOUT honest lanes are not just retry queues — they are the
DEMAND QUEUE for algorithm evolution, the AI role that attacks both checker capability
and operational scaling without confusing either with theorem scope. The lane's shape, approved
2026-07-23:

```
wall-digest          (verb kind, zero LLM): aggregate quarantine + stage timings into a
                     mechanical wall profile (where the budget burns, how it scales)
algorithm-proposal   (session kind, ADVISORY like audit reports): reads the digest +
                     code; emits algorithm-proposal@v1 — bottleneck hypothesis, method,
                     certificate form, validation plan, control set, and a mandatory
                     FALSIFIER (no falsifier, no queue entry)
implementation       (normal engineering flow: code + tests + gates)
knife-trial          (verb kind): control-set campaign with a twin gate — known-good set
                     reproduces the trusted path 100% AND certificates replay; the
                     regression half is mandatory (accelerators die by silently going
                     wrong on known-good cases)
```

Two safe insertion slots, and only two: (a) certificate-producing accelerators (the new
method emits witnesses the OLD trusted checker replays — the W7 knife pattern; trust
base unchanged, adoption = engineering); (b) untrusted proposers behind the existing
verifier (the CAS-backend pattern).  Forbidden: accepting a method because it
terminates.  A NEW certificate form or rule semantics = rule evolution = human gate 1.
AI never adjudicates "this wall is honestly hard": deferred items stay
NAMED-DEFERRED and scientifically open until a mechanical result closes them.
Trial watchdogs queue behind production (the standing CPU-contention rules)
and may be disabled when the unchanged exact obligation requires it.

## Increment ladder

1. **Single-step closed loop** — DELIVERED; live-fire evidence: task A-LW-001 closed
   end-to-end (Levin-Wen Fibonacci lattice-model@v1, adjudicated ACCEPTED).
   Surface: `python3 prototype/ops.py agent next | step | enqueue`.
2. **Loop + supervision + audit kinds** — DELIVERED; surface adds
   `agent loop | gate | reclaim`.
3. **Theory-side campaign lifecycle as verb kinds** — DELIVERED (this section);
   surface adds `agent loop --poll N` and `campaign resume`.
4. **Harvest-commit verb kind** (the publication ruling above), **wave-iteration
   policy** (spawning the NEXT retry wave from the previous wave's quarantine tally),
   **the remaining algorithm-evolution lane kinds** (algorithm-proposal /
   knife-trial — wall-digest has landed, see the verb-kinds table; first real
   target: W1, the Groebner-timeout wall of the ROADMAP register — the
   field-build frontier is a different, separately named wall), step-closure kinds.
5. **Main-agent control** — `main-agent-action@v1`, typed eligible-state view,
   guarded nomination, deterministic fallback, recorded decisions, and bounded
   delegation. Then run the factorized theory-proposal experiment; add a
   permanent specialized proposer only if the experiment supports it.
6. Concurrency across lanes, richer human-gate semantics, the adopted runtime backend
   for tool sessions, cluster backends.

## Trust frame (unchanged, stated once)

The system and every agent on it are UNTRUSTED infrastructure; correctness lives in
contracts + validators + git hooks + CI.  The loop holds no authority the repo doesn't
grant any other process: it cannot bypass the data-path guard, cannot ship, and its
verdicts are exactly its validators' verdicts.
