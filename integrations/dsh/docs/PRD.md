# autoTQFT on DeepSeek Harness — product requirements

**Status:** accepted requirements, revision 3 with implementation status
(section 16), 2026-09-06, branch `dsh-support`, under
[ADR 0054](../../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md).
Phases 1 through 3 are authorized as a secondary lane; Phases 4 and 5
remain unscheduled. No scientific authority changes. Revision 1 assumed autoTQFT would build a harness kernel.
Revision 2 replaced it with the existing DeepSeek Harness (`dsh`) at a
pinned version, integrated through a Python MCP server. Revision 3 makes the
integration TypeScript-native: Cordis plugins inside dsh, with Python kept
where the science lives. Facts about dsh come from the project skill
[`.agents/skills/deepseek-harness`](../../../.agents/skills/deepseek-harness/SKILL.md)
and are not restated here.

**Owner of this document tree:** `integrations/dsh/`. Main repository
documents keep their owners. Decisions and dates are in
[DECISIONS.md](DECISIONS.md).

## 1. Purpose

Make dsh the native agent platform of autoTQFT: where a model proposes,
explores, requests validation, and proposes programs, with every autoTQFT
capability exposed as a dsh tool, skill, or policy plugin. autoTQFT keeps
every scientific decision:

> dsh, its plugins, the model, a session, a tool call, or a proposed program
> is a method. Methods have no validity authority. Only the existing exact
> completion, qualified verification, identity, and evidence owners decide
> outcomes, and they decide them exactly as they do today.

dsh supplies the agent loop, session log, tool registry with its guarded
pipeline, skills, sandboxing, subagents, workflows, Web UI, and launchers.
autoTQFT supplies a small TypeScript plugin tree (tools, policy, worker
bridge, run surface, accounting), a Python worker that fronts the existing
scientific owners, program manifests, skills, and two contracts.

## 2. Problem statement

Unchanged from revision 2: proposal breadth is blocked by harness shape,
structured constructions are not first-class methods, method comparison
needs one denominator, model access is machine-local, and the repository
must not own a harness. Revision 3 adds: the integration language follows
the platform. dsh is a TypeScript plugin tree, its extension points are
typed TypeScript events and services, and a bridge protocol in between
(MCP, hooks) would discard exactly the guarantees those seams give
(typed decisions, `restrict()`, `guard()`, replayable presenters, effect
disposal). Python stays the language of the scientific vertical.

## 3. Constraints inherited from the repository

| Invariant | Response in revision 3 |
|---|---|
| No second framework | dsh is external and pinned; the autoTQFT plugin tree registers on documented dsh extension points only |
| One owner per stage | stage owners unchanged; the Python worker calls only public entrypoints (`autotqft.evidence.finite_symmetry.run_real`, the candidate envelope, program modules) |
| Proposal origin has no validity authority | every tool's canonical output carries `authority = untrusted_proposal_only_no_verdict_no_writer`; no tool can write a verifier receipt, identity, retained root, admission, or writer state; the worker exposes no such verb |
| No generic durable supervisor; `tmux` owns durability | the run surface is one dsh process started inside a named `tmux` session; the plugin tree never spawns supervisors |
| Never hot-patch a running frozen task | run profiles use `patchReload: startup`; the manifest binds bundle digests, the program manifest digest, the tool roster, and the worker's module digests; drift is the typed terminal `profile_drift` |
| Fresh external writable roots | one fresh `DSH_HOME` and one empty workspace per run under the work root; the repository is never the workspace |
| External records never seed a source-blind proposer | empty workspace; base tools for bash, filesystem, search, web, subagents, and workflow disabled by the bundle; `ctx.tools.restrict()` shows only the program's allowlist; `ctx.tools.guard()` denies the rest monotonically; the worker refuses any verb whose declared firewall class exceeds the program's |
| Python-first control plane (ADR 0052) | **explicit exception recorded in ADR 0054:** control code that lives inside dsh is TypeScript because dsh is; the run manifest, contracts, and every scientific owner remain Python-side or language-neutral JSON |
| Lifecycle inventory | `.ts` sources under `integrations/dsh/` receive lifecycle classes; the inventory gate learns the extension in Phase 1 |
| Privacy | `DSH_HOME` outside the repository; credentials from the machine-local environment; `DSH_TELEMETRY_DISABLED` always set |
| Trust does not attach to a vendor | the model route is a manifest fact; no DeepSeek model is used on this machine |

## 4. Goals and non-goals

Goals G1–G6 stand. Non-goals: no fork or vendoring of dsh; no dynamic
Cordis toolset in a science profile; no verification, identity, retention,
admission, release, or novelty inside dsh; no dsh telemetry; no bash in a
proposing run; no Python-side harness code.

## 5. Vocabulary

| Term | Meaning here |
|---|---|
| **plugin tree** | the TypeScript packages under `integrations/dsh/packages/`: `worker`, `tools`, `policy`, `accounting`, `run-surface`, and the `bundle` that composes them |
| **bundle** | `@autotqft/dsh-bundle`: `dsh.bundle.patch` mounting the tree and disabling base tools |
| **profiles** | `autotqft-run` (base + bundle + run surface, startup patches, accounted), `autotqft-web` (base + web-app + bundle, live patches, exploratory, never accounted) |
| **worker** | `autotqft.dshworker`: one Python process per session, spawned by the `worker` plugin through `ctx.subprocess`, speaking newline-delimited JSON-RPC on stdio, dispatching verbs to program modules and the public evidence bridge |
| **program** | one proposal method on one coordinate: a `program.json` (`autotqft-program@v1`), worker verbs, and a skill |
| **tool** | a `defineTool` registration in the `tools` plugin, one per program verb, named `autotqft_<program>_<verb>`; schemas derived from the program manifest |
| **policy** | the `policy` plugin: `tools/pre-execute` decisions, `restrict()`, `guard()`, budget counters |
| **run surface** | the `run-surface` plugin: parses `dsh --profile autotqft-run "<task>"`, creates one Agent, folds `session/event` and `tools/result` into the manifest, exits with the outcome |
| **launcher** | `pnpm autotqft-run --program <name> --run-root <dir> "<task>"`: a TypeScript script in the workspace that prepares `DSH_HOME`, profile, route, workspace, and run root, refuses to run outside `tmux`, and execs the run profile |
| **run manifest** | `autotqft-dsh-run@v1`, written last into the run root |

## 6. Architecture

```text
tmux session
└─ dsh --profile autotqft-run "<task>"          fresh $DSH_HOME, empty workspace, DSH_TELEMETRY_DISABLED=1
   ├─ @deepseek-ai/dsh-base (llm-pi-ai relay route, session log, sandbox, approval)
   ├─ @autotqft/dsh-bundle  (patch: disable base tools; insert rows below)
   │   ├─ worker        ctx.autotqftWorker   spawns python -B -m autotqft.dshworker via ctx.subprocess; JSON-RPC stdio
   │   ├─ tools         ctx.tools.register(defineTool(...)) per program verb; execute → worker.call(verb, args)
   │   ├─ policy        tools/pre-execute + restrict() + guard(); validate budget; typed denials the model sees
   │   ├─ accounting    tools/result + session/event listeners → run ledger; joins worker ledger by candidate id
   │   └─ run-surface   cmdlineArgs → one Agent → quiescence → manifest written last → exit code
   └─ skills: .agents/skills/{deepseek-harness, program-*}

python -B -m autotqft.dshworker  (Python, one per session)
   verbs: describe, stratum, propose, materialize, validate, list_retained, propose_program
   calls only: autotqft.search.programs.<name>, autotqft.search.candidate,
               autotqft.evidence.finite_symmetry.run_real (completion → verification → identity → evidence)
```

Repository layout:

```text
integrations/dsh/
  README.md  docs/PRD.md  docs/DECISIONS.md
  package.json  pnpm-workspace.yaml  tsconfig.json  vitest.config.ts   # workspace root; lib/ and node_modules/ ignored
  packages/bundle/        package.json (dsh.bundle.patch), cordis.patch.yml
  packages/worker/        ctx.autotqftWorker service: spawn, JSON-RPC, disposal
  packages/tools/         defineTool registrations from program manifests
  packages/policy/        firewall and budget
  packages/accounting/    run ledger and manifest writer
  packages/run-surface/   command line and one-shot Agent driver
  contracts/              autotqft-program.v1.schema.json, autotqft-dsh-run.v1.schema.json, examples/
prototype/autotqft/dshworker.py            Python worker (live-core), imports public owners only
prototype/autotqft/search/programs/<name>/ program.json, program module, SKILL.md source
.agents/skills/program-<name>/SKILL.md     copied from the program directory by a committed generator
```

Lifecycle: `worker`, `tools`, `policy`, `accounting`, `run-surface`,
`bundle`, and `dshworker.py` are `live-core`; experiment programs are
`claim-scoped`.

## 7. Bundle and profiles

`packages/bundle/cordis.patch.yml` (rows fixed in Phase 1 against the pinned
base):

```yaml
- id: system-prompt
  config:
    persona: >-
      You are an untrusted proposer inside autoTQFT. You propose parameters,
      structured data, and programs. You never decide validity. ...
- { id: tool-bash, disabled: true }
- { id: tool-pwsh, disabled: true }
- { id: tool-fs, disabled: true }
- { id: tool-fs-search, disabled: true }
- { id: tool-str-replace-editor, disabled: true }
- { id: web, disabled: true }
- { id: tool-subagent, disabled: true }
- { id: tool-subagent-fork, disabled: true }
- { id: tool-workflow, disabled: true }
- { id: tool-ralph, disabled: true }
- { id: session-title-llm, disabled: true }
- insert:
    - id: autotqft-worker
      name: '@autotqft/dsh-worker'
      config:
        python: !!js process.env.AUTOTQFT_PYTHON
        checkout: !!js process.env.AUTOTQFT_CHECKOUT
        runRoot: !!js process.env.AUTOTQFT_RUN_ROOT
        program: !!js process.env.AUTOTQFT_PROGRAM
    - id: autotqft-tools
      name: '@autotqft/dsh-tools'
      inject: [autotqftWorker, tools]
    - id: autotqft-policy
      name: '@autotqft/dsh-policy'
      inject: [autotqftWorker, tools]
    - id: autotqft-accounting
      name: '@autotqft/dsh-accounting'
      inject: [autotqftWorker, sessions]
```

`autotqft-run` adds `- id: autotqft-run-surface` with `inject: [cmdlineArgs,
agents, autotqftAccounting]`. `autotqft-web` stacks `dsh-web-app` and the
bundle, keeps live patches, and re-enables read-only `read`, `glob`, `grep`
over a frozen snapshot of the checkout from which `rings/`, `symmetry/`,
`kb/`, and `sources/` have been removed; it registers no run surface and
nothing born there is source-blind.

Model route: an `llm-pi-ai` entry in `$DSH_HOME/settings.yaml` written by
the operator or the launch script from `.autotqft/env.local` values: route
`relay-anthropic` (`api: anthropic-messages`) and, when configured,
`relay-openai` (`api: openai-completions`), each with `baseURL` and
`apiKeyEnv`. The manifest records route and model. The base `deepseek-official`
route stays mounted, keyless, and unselected.

## 8. Programs on dsh

Program scope, constructor state, and verifier-domain caveats are unchanged
from revision 1 (rings; symmetry root datum/global form/level; finite
symmetry + cohomology; gauging; extensions; sandwich as both stacking and
SymTFT sandwich; orbifold; free exploration; program proposal).

Mechanism: `program.json` declares coordinate, firewall class, output
profile, constructor state, denominator, theorem dependencies, worker verbs
with their Python module and function, and the dsh tools the program may
see. A verb's canonical output is small: record ids, run-root relative
paths, typed outcomes, and identity status. Candidate documents and
materialized exact data are written to the run root and never returned into
the model context. The `tools` plugin derives one `defineTool` per verb, with
`output.schema` from the manifest and a `generic` card presenter. The
`policy` plugin derives the `restrict()` set and budget from the same file.
The skill tells the model how to use the tools and what it must not claim.
Free exploration is a program manifest whose verbs union every
constructor-backed program's verbs under one budget. `autotqft_list_programs`
lists every manifest with its constructor state; programs without a
constructor register no propose/materialize/validate tools. Retained roots
are source-blind-safe knowledge: `list_retained` exposes ids, family, rank,
and identity class only. `propose_program` writes `program.json`, `SKILL.md`,
and Python source under `program-proposals/` in the run root; dsh loads
nothing from there and the dynamic Cordis toolset is not mounted.

## 9. Firewall and budgets (native)

- **Workspace:** empty scratch directory per run.
- **Visible tools:** `ctx.tools.restrict()` inside the run's Agent scope to
  the program's `allowed_dsh_tools` plus its own `autotqft_*` tools.
  `ask_user_question` is never in the set for accounted runs because no
  human answers an SDK or one-shot session. Base
  rows for shell, filesystem, web, subagent, and workflow are disabled by the
  bundle, so even a restrict failure exposes nothing dangerous.
- **Denial:** `tools/pre-execute` returns `deny` for any call outside the
  allowlist, any verb whose firewall class exceeds the program's, and any
  `validate` beyond budget; `ctx.tools.guard()` makes the first two
  monotonic. Denials are `tool/result` errors the model sees and the log
  keeps.
- **Budget:** counters (slots, validation requests, verifier CPU seconds,
  wall seconds) are `policy` plugin state, checkpointed to the run root after
  every change, never resumed across runs. Default validation budget equals
  the slot count; the verifier CPU cap comes from the program manifest. The
  tool-free standalone runner has no validation by construction.
- **Worker containment:** the worker runs with the dsh process's privileges
  outside the sandbox; it opens the run root read-write, the checkout
  read-only, and nothing else; the repository's data-path guard applies to
  it through the same Python entry.
- **Worker errors:** a raising verb becomes an `isError` tool result with
  an ADR 0051 class and a one-line reason; tracebacks stay in the worker
  ledger and never reach the model or the session log.
- **Canary:** the run surface issues one deliberately disallowed tool call
  through `ctx.tools.execute` before the task and requires a denial; a run
  without a working policy never starts.

## 10. Accounting and the run manifest

The `accounting` plugin folds durable events into a ledger: model calls from
`assistant/message` and `assistant/attempt`; tool calls and results from
`tool/call` and `tool/result`; feedback rounds as the count of allowed
`validate` executions; turn outcome from `turn/end`. The worker keeps its own
ledger of candidates and validations by candidate record id. The run surface
joins the two, copies the session JSONL into the run root, writes
`autotqft-dsh-run@v1` last, and then deletes the per-run `DSH_HOME` so the
run root is self-contained. A disagreement between ledgers is the typed
terminal `accounting_mismatch`. The manifest binds source commit, dsh
version and pinned tag, profile, bundle names and digests, program manifest
digest, worker module digests, tool roster, route and model, firewall
facts, budgets, session facts, validation requests with policy decisions,
candidates with ADR 0051 outcomes, terminal state, and false authority flags.

## 11. One candidate, traced

1. Inside a named `tmux` session the operator runs
   `pnpm autotqft-run --program finite-symmetry --run-root <dir> "<task>"`;
   the launcher creates the run root, a fresh `DSH_HOME` with the
   `autotqft-run` profile and relay route, and an empty workspace, then
   execs `dsh --profile autotqft-run "<task>"`.
2. Boot: `worker` spawns the Python worker, `tools` registers
   `autotqft_finite_symmetry_{describe,stratum,propose,materialize,validate}`,
   `policy` restricts and guards, `run-surface` runs the canary, then creates
   one Agent with the task.
3. The model reads the skill, calls `describe` and `propose` (four slots);
   the worker writes four `theory-candidate@v1` documents to the run root.
4. The model calls `validate` on one candidate; `policy` allows it (budget
   remaining); the worker routes it through the public evidence bridge and
   returns the typed terminal outcome; `accounting` records CPU and outcome.
5. `turn/end`; the run surface joins ledgers, copies the log, writes the
   manifest last, disposes the Agent and worker, deletes the run's
   `DSH_HOME`, and exits 0 for `completed`.

## 12. Requirements

| ID | Requirement | Pri |
|---|---|---|
| FR-1 | Bundle installs with `dsh plugin add ./integrations/dsh/packages/bundle`; `--dump-config` shows exactly the specified rows; the launcher prepares a run end to end and refuses outside `tmux` | M |
| FR-2 | Worker service spawns one Python process per session, speaks JSON-RPC, disposes to quiescence, fails loud on a missing interpreter or checkout | M |
| FR-3 | Tools for program 3 are derived from its manifest; every canonical output carries the untrusted-authority literal | M |
| FR-4 | Policy restricts, guards, and denies as in §9; denials appear as `tool/result` errors; canary required | M |
| FR-5 | Run surface writes a conforming manifest last, exit code by outcome, `accounting_mismatch` and `profile_drift` typed | M |
| FR-6 | Relay route through `llm-pi-ai`; route and model recorded; no DeepSeek credential needed | M |
| FR-7 | The dsh finite-symmetry LLM arm is a new method label (tools on); its task prompt and stratum bytes equal the standalone S1 runner's under a focused control; the standalone runner remains the only tool-free calibration arm | M |
| FR-8 | `autotqft-web` profile for exploration; cannot write a manifest | S |
| FR-9 | Program 6 stacking; programs 1, 2, 4, 5, 7 as `unsupported`-returning verbs | S |
| FR-10 | Free-exploration manifest and `propose_program` quarantine | S |
| FR-11 | Yield report over manifests by `(program, method label)`, a Python script under `scripts/` | S |
| FR-12 | Allocation controller per ADR 0051 D3 | C |
| NFR-1 | Phase 1 TypeScript under roughly 1,500 lines across five packages; Python worker under 400 lines; two contracts | M |
| NFR-2 | Heavy programs refuse to start outside a frozen snapshot and a named `tmux` session | M |
| NFR-3 | No credentials, endpoints, or personal paths in tracked files; telemetry hard-disabled | M |
| NFR-4 | Every `.ts` and `.py` source classified; a pin test compares installed dsh versions to `pin.json`; G0/G1 passes, with the TypeScript tests as one G1 entry run only when `integrations/dsh` changed | M |
| NFR-5 | Package tests per dsh conventions: unit with a scripted mock model and the real tool registry, a Loader composition smoke booting the bundle, and an HMR disposal test per registry | M |
| NFR-6 | A reviewer traces one candidate from manifest to retained root via session log and worker ledger | M |

## 13. Delivery phases

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 0 | ADR 0054 accepted; contracts with examples; this tree | schema examples validate; docs map links |
| 1 | workspace, bundle, worker, tools, policy, accounting, run surface, program 3, pin test, inventory `.ts` support | scripted mock-model tests with the real registry pass; one real four-slot relay run yields a conforming manifest; canary denial visible; S1 byte-equality control; gate passes |
| 2 | `autotqft-web`; program 6 stacking; programs 1, 2, 4, 5, 7 as `unsupported` | one stacked scalar candidate through the full chain; yield report |
| 3 | pointed-in, pointed-out constructors for gauging (boson-subgroup condensation) and extension (abelian group extension); 7 as composition returning `unsupported` | one gauged or extended pointed candidate with a terminal verifier outcome |
| 4 | free exploration and `propose_program` (pulled into the MVP) | one free-exploration run manifest; one quarantined program proposal written |
| 5 | allocation controller | first allocation change justified by terminal data |

Phases 1 through 3 plus the two Phase 4 items are scheduled toward the MVP,
as a secondary lane behind P1-A and P1-R. The MVP acceptance demo is one
accounted real relay run of program 3, one stacked candidate through the
full chain to a retained root, and a yield report over both manifests, with
the web profile booting for exploration.

## 14. Risks

- **Upstream churn.** Pin, bump procedure, pin test. Plugin APIs are
  pre-stable upstream; every bump re-runs the composition smoke.
- **Two toolchains.** pnpm/TypeScript joins Python/Julia. Mitigation: one
  workspace root, no build needed for Python, `lib/` ignored, gate runs
  `pnpm test` only when `integrations/dsh` changed.
- **Worker containment.** Outside the sandbox; opens only run root and
  read-only checkout; canary and data-path guard.
- **Relay protocol.** Anthropic and OpenAI-compatible only; no DeepSeek wire
  extensions, no `web_search`. Acceptable.
- **Verifier domain, constructor mathematics, contraction pressure, Julia
  absence:** unchanged.

## 15. Nonclaims

Unchanged: no category certified, no verifier qualified or extended, no
method share chosen, no novelty, no writer, no product, no reprioritization
of running Z14, R4, or Z5 work.

## 16. Implementation status (2026-09-06, second session)

Done and verified on this machine (branch `dsh-support`):

- The five known defects of the first session are fixed: the worker exit
  after a validation (a backend child flipped the shared stdin to
  non-blocking; the worker's reader now reasserts blocking mode, decision
  50), stderr and stray stdout routed to `worker.log` and an on-disk
  `worker/ledger.json` with a manifest fallback (51), the program skills
  visible in a real run, and the manifest bound to real bundle digests, wall
  and CPU seconds, verifier CPU, and the run contract (54).
- Route serving: only routes with a model are emitted; `relay-openai` speaks
  the Responses protocol and advertises reasoning efforts; `--effort` is a
  launch parameter (52, 53).
- Programs: `finite-symmetry`, `extension` (Z2 x Z4 quadratic forms), and
  `stacking` are constructor-backed; `rings`, `symmetry`, `gauging`, and
  `orbifold` are proposal-only with a typed `unsupported` propose;
  `free-exploration` unions the constructor-backed programs and writes
  `propose_program` proposals into quarantine (55, 56).
- The stacked route is bound into the verifier's declared domain and the
  result schema; validation outcomes are classified from the exception chain
  with `stage_reached` and `verification_proved`; a declared identity wall
  budget exists (61 to 63).
- `autotqft-web` composes the dsh browser surface with the `autotqft` agent
  preset, a pre-registered scratch workspace, and approval-gated validation
  (57, 65).
- Interactive end-to-end test `e2e/dsh_e2e.py`: Playwright operates the
  browser like a person for every program in a named tmux session; one full
  run over all eight programs passed twice with the operator's relay model
  at high reasoning effort on the OpenAI-protocol relay; the retained report
  `e2e-reports/final-20260906-165450` records finite-symmetry 68 s and
  extension 79 s to a retained root reopened by the evidence owner, stacking
  371 s with the exact verifier proving the rank-16 product and identity
  `unresolved` under a 240 s budget, free exploration 166 s to a retained
  root plus the quarantined proposal `near-group-z3`, and the four
  proposal-only programs answering `unsupported` in 24 to 38 s; every run
  root, browser, tmux session, and worker process group was cleaned up
  (58, 66).
- Yield report `scripts/dsh_yield_report.py` (G0 entry); version pin test in
  the G2 vitest selector; ordinary gate green; privacy scan green.

Known limits, recorded honestly:

1. The exact SP2 identity kernel does not finish for rank-16 pointed
   products (the canonical orbit context over the rank-16 ring); stacking
   has no positive terminal until the kernel scales or a smaller-rank
   constructor exists.
2. Gauging (program 4) stays proposal-only: a boson-condensation constructor
   needs pointed profiles for the quotient groups that do not exist yet.
3. Completion of a rank-32 product takes about five minutes of Python
   (constructor and schema validation); acceptable for the demo, not tuned.
4. Identity `distinct`/`duplicate` in the manifest is within-run only;
   off-stratum slots without a record id are counted in the worker ledger
   only; the ledger join raises `accounting_mismatch` only for a missing
   ledger or digest (64).

ADR 0054 Phase-1 completion conditions not yet met, recorded as outstanding:

- the S1 byte-equality control (FR-7): no test yet asserts that a dsh
  calibration task prompt and the stratum bytes equal the standalone
  runner's; the dsh arm remains a separate tools-on method label;
- `profile_drift` is detected (decision 67) and unit-tested, but no real run
  has been deliberately drifted to demonstrate the terminal end to end.
