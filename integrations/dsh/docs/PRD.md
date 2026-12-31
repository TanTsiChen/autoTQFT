# autoTQFT on DeepSeek Harness — product requirements

This is the maintained integration requirement boundary under
[ADR 0054](../../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md),
not a second P1-A/P1-R task queue. The [repository roadmap](../../../docs/ROADMAP.md#first-matrix-research-release)
owns current release scope; [Status](../../../STATUS.md) records qualified
capability and receiving. Section 16 and [DECISIONS.md](DECISIONS.md) preserve
dated phase history, not outstanding work or current command instructions.
The integration uses TypeScript-native Cordis plugins and the existing Python
scientific owners. Facts about dsh come from the project skill
[`.agents/skills/deepseek-harness`](../../../.agents/skills/deepseek-harness/SKILL.md)
and are not restated here.

<details>
<summary><strong>Contents</strong></summary>

- [1. Purpose](#1-purpose)
- [2. Problem statement](#2-problem-statement)
- [3. Constraints inherited from the repository](#3-constraints-inherited-from-the-repository)
- [4. Goals and non-goals](#4-goals-and-non-goals)
- [5. Vocabulary](#5-vocabulary)
- [6. Architecture](#6-architecture)
- [7. Bundle and profiles](#7-bundle-and-profiles)
- [8. Programs on dsh](#8-programs-on-dsh)
- [9. Firewall and budgets (native)](#9-firewall-and-budgets-native)
- [10. Accounting and the run manifest](#10-accounting-and-the-run-manifest)
- [11. One candidate, traced](#11-one-candidate-traced)
- [12. Requirements](#12-requirements)
- [13. Delivery phases](#13-delivery-phases)
- [14. Risks](#14-risks)
- [15. Nonclaims](#15-nonclaims)
- [16. Implementation status (2026-09-07)](#16-implementation-status-2026-09-07)
  - [Operator surface (2026-09-16)](#operator-surface-2026-09-16)

</details>

**Owner of this document tree:** `integrations/dsh/`. Main repository
documents keep their owners. Decisions and dates are in
[DECISIONS.md](DECISIONS.md).

New category runs take an explicit question. The completed S1 calibration
supplies no current task verb, launcher flag, persona override or pinned prompt
gate. Retired prompts and workflows remain at their producing revision, not
as requirements to recreate them before the matrix research release.

## 1. Purpose

Use dsh as the integrated agent host where a model proposes, explores, requests
validation and develops mathematical methods. Expose useful research operations
through tools and skills without making the host, a program catalogue or a
tool per mathematical function compulsory for direct scientific use. autoTQFT
keeps every scientific decision:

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

Expose structured construction and generated mathematical methods through
one confined research surface without owning a second harness. Keep method
provenance, complete outcomes and permitted information inspectable, and keep
model transport separate from scientific acceptance. The integration follows
dsh's typed plugin interfaces; Python retains the scientific stage owners.
Existing capabilities are not missing merely because the original motivation
described them as blocked. New tools or architecture need a demonstrated
research or execution gap.

## 3. Constraints inherited from the repository

| Invariant | Response in revision 3 |
|---|---|
| No second framework | dsh is external and pinned; the autoTQFT plugin tree registers on documented dsh extension points only |
| One owner per stage | research programs resolve their inputs and call independent mathematical operations, the shared complete verifier and proof writer; direct mathematical calls and product reads require no Worker |
| Proposal origin has no validity authority | tool outputs carry `authority = untrusted_proposal_only_no_verdict_no_writer`; validation delegates to the qualified exact owners, which alone produce proofs, scoped identity and retained categories. No tool accepts a model-supplied verdict or activates a product writer |
| No generic durable supervisor; `tmux` owns durability | the run surface is one dsh process started inside a named `tmux` session; the plugin tree never spawns supervisors |
| Never hot-patch a running frozen task | run profiles use `patchReload: startup`; the host compares its installed configuration patches and actual tool exposure with the selected checkout/program declarations. `profile_drift` concerns that host boundary, not a worker/program source-hash lock or proof of source immutability |
| Fresh external writable roots | one fresh `DSH_HOME` and one empty workspace per run under the work root; the repository is never the workspace |
| External records never seed a source-blind proposer | empty workspace; base tools for bash, filesystem, search, web, subagents, and workflow disabled by the bundle; `ctx.tools.restrict()` shows only the program's allowlist; `ctx.tools.guard()` denies the rest monotonically; the worker refuses any verb whose declared firewall class exceeds the program's |
| Python-first control plane (ADR 0052) | **explicit exception recorded in ADR 0054:** control code that lives inside dsh is TypeScript because dsh is; the run manifest, contracts, and every scientific owner remain Python-side or language-neutral JSON |
| Lifecycle inventory | executable integration sources are classified by the current repository inventory; program manifests are contracts, not executable source-count entries |
| Privacy | `DSH_HOME` outside the repository; credentials from the machine-local environment; `DSH_TELEMETRY_DISABLED` always set |
| Trust does not attach to a vendor | the actual route, model and effort are recorded facts, not mathematical authority or a required vendor |

## 4. Goals and non-goals

Expose the current research capabilities through the existing worker and
host, with explicit information access, complete attempt accounting and useful
typed feedback. The repository roadmap owns scientific release acceptance.
Non-goals: no fork or vendoring of dsh, parallel agent harness, dynamic trusted
tool installation by generated code, scientific acceptance inside dsh,
telemetry, or unrestricted shell access for a category proposer.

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
tmux session (compute + progress windows)
└─ node integrations/dsh/packages/bundle/lib/launch.js --mode run ...   fresh $DSH_HOME, empty workspace, DSH_TELEMETRY_DISABLED=1
   └─ dsh --profile autotqft-run [--patch overlay] "<task>"
      ├─ @deepseek-ai/dsh-base (llm-pi-ai relay route, session log, approval)
      ├─ @autotqft/dsh-bundle  (one npm package; patch disables base rows and inserts the modules below)
      │   ├─ worker        ctx.autotqftWorker   spawns python -B -m autotqft.dshworker via ctx.subprocess; JSON-RPC stdio
      │   ├─ tools         ctx.tools.register(defineTool(...)) per program verb; execute → worker.call(verb, args)
      │   ├─ policy        restrict() per agent + guard() + tools/pre-execute; slot and validation budgets; allocation caps; canary
      │   ├─ accounting    tools/result + session/event listeners → run ledger
      │   ├─ run-startup   the task positional of the accounted surface
      │   ├─ run-surface   canary → one Agent → quiescence → ledger join → contract check by the worker → manifest written last → exit code
      │   └─ web-workspace scratch workspace registration for the browser surface
      └─ skills: $DSH_HOME/skills/program-* copied from .agents/skills/

python -B -m autotqft.dshworker  (Python, one per dsh process)
   methods: hello, list_programs, ledger, validate_run_manifest, <program>.<verb>
   verbs:   describe, stratum, parameter_orbits, propose, validate, list_retained;
            generated methods use propose_method, run_method, feedback and revision
   calls: autotqft.search.programs.<name>
          structured parameters → search.execution.resolve_parameter → complete data
          complete method/stacking data → shared closed verifier → independent proof
          optional identity and provenance → research records, not another category product
```

Repository layout:

```text
integrations/dsh/
  README.md  docs/{PRD,DECISIONS,OPERATOR_GUIDE,DEVELOPER_GUIDE,TROUBLESHOOTING}.md
  package.json  pnpm-workspace.yaml  tsconfig.json  vitest.config.ts   # workspace root; lib/ and node_modules/ ignored
  packages/bundle/        package.json (dsh.bundle.patch, subpath exports), cordis.patch.yml, src/*.ts, tests/
  packages/bundle/tests/fixtures/   keyless scripted model (mock-llm.js) and patch overlays for the composition smoke
  profiles/               autotqft-run and autotqft-web profile patches; agent-presets/autotqft
  contracts/              autotqft-program.v1.schema.json, autotqft-dsh-run.v1.schema.json, examples/
  e2e/dsh_e2e.py          interactive browser end-to-end test (claim-scoped)
prototype/autotqft/dshworker.py                Python worker (live-core), imports public owners only
prototype/autotqft/search/programs/<name>/     program.json and verbs.py (all live-core)
.agents/skills/program-<name>/SKILL.md         hand-maintained program skills, copied into each run's $DSH_HOME
scripts/dsh_yield_report.py, scripts/dsh_allocation_controller.py   yield by method label; allocation per ADR 0051 D3
```

The [lifecycle inventory](../../../scripts/source_lifecycle_inventory.csv)
owns executable classification. Bundle/worker owners and their controls have
distinct roles; manifests remain reviewed contracts, not executable modules.

## 7. Bundle and profiles

`packages/bundle/cordis.patch.yml` against the pinned base: the persona row
(untrusted proposer using the selected question and program), disabled
rows for every shell, filesystem, web, subagent, workflow, goal, jobs,
messaging, agent-listing, and plan-mode tool, and one `insert` block with
the rows `autotqft-worker`, `autotqft-tools`, `autotqft-policy`, and
`autotqft-accounting` named `@autotqft/dsh-bundle/<module>`. Row configs
read the launcher's environment (`AUTOTQFT_PYTHON`, `AUTOTQFT_CHECKOUT`,
`AUTOTQFT_RUN_ROOT`, `AUTOTQFT_PROGRAM`, `AUTOTQFT_POLICY_MODE`,
`AUTOTQFT_SLOTS`, `AUTOTQFT_ALLOCATION`). A row is overridden by `id` with
its whole `config`, never renamed.

`profiles/autotqft-run.cordis.patch.yml` adds `autotqft-run-startup` and
`autotqft-run-surface` (task, profile, `DSH_HOME`, tmux session name).
`profiles/autotqft-web.cordis.patch.yml` composes `@deepseek-ai/dsh-web-app`
before the bundle, mounts the `autotqft` agent preset, registers the empty
scratch workspace, and routes `validate` through the approval panel; it has
no filesystem rows and writes no manifest.

Model route: `llm-pi-ai` entries in `$DSH_HOME/settings.yaml` written by the
launcher from environment variable names only: `relay-anthropic`
(`anthropic-messages`) and `relay-openai` (`openai-responses`, the relay is
Responses-native), each emitted only with at least one model. A `--dsh-patch`
overlay may register a keyless adapter instead (the composition smoke's
`autotqft-mock`). The manifest records route, model, and reasoning effort.

## 8. Programs on dsh

Program names do not define mathematical capability or required future
constructors. Use the [current program map](../README.md#programs) and actual
`list_programs` / `describe` responses. The bounded symmetry, original-parent
gauging, pointed extension and complete scalar/matrix composition routes have
different domains. Gauging is not a synonym for boson condensation; orbifold
is unsupported, not an implemented composition. Constructions beyond the menu
use the generated-method interface, with ordinary complete verification.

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
constructor have no validation tool; their proposal-only verb, when exposed,
returns `unsupported`, not a category. The redundant unverified `materialize`
verb is retired. `list_retained` exposes permitted complete roots with their
recorded validity and identity scope, plus optional exact structure. Retention
does not establish source-blindness: the launch owner must select inputs under
the study's declared information boundary, including literature-derived data.
The tool's firewall class controls access, not the information content of those
inputs. Free exploration adds no separate program-draft
store or dynamic tool installation. Its former nonexecuting manifest/skill/
source quarantine is retired; historical experiments use their producing
revision without rewriting their retained data.
The `method-development` program (ADR 0057, decisions 88 to 94) is the one
lane in which model-written code runs: `propose_method` freezes a statement
and Python source as a version, `run_method` executes it inside the
confined worker backend and records each emitted scalar or matrix N/F or N/F/R
input with its exact data and requested profile, without a synthetic construction
parameter or second category archive; the shared
`validate` decides it, `feedback` returns typed diagnostics with the first
failing equation, and `revise_method`/`conclude_method` record a changed method
or an explicit conclusion. Existing run allocations and execution grants bound
research; there are no extra method/version/per-version experiment quotas.
Every admitted experiment is one proposal slot. `list_methods` reads the index
of each run root named by `--method-roots` (never the run's own). `read_method`
inspects selected source, assumptions and feedback; `apply_method` copies the
selected execution inputs once per receiving run. Missing explanatory notes
do not block execution. Execute under the current grant and independently
validate every category output. There is no qualification certificate, source digest comparison or
historical-proof reopening prerequisite. Prior outcomes remain feedback;
selected original reports may be used as method or exact-witness inputs, without
executing their producer or inheriting a scientific verdict.
Explicit withdrawal blocks reuse. Generated code never becomes a tool,
program or constructor.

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
- **Budget:** a caller may select a total experiment allowance
  (`--slots`); without it no total is inferred from a per-call maximum.
  A `propose` call is admitted within an explicitly selected allowance's remaining
  slots and charged for the candidates the worker actually wrote, or for
  declared `slots_charged` in method experiments, including nonresults. A
  pre-admission refusal spends no slot. The optional validation/comparison
  allowance is independent and absent by default. Omitted total limits are
  recorded as `null`; execution grants remain separate. With an allocation
  document and explicit total slots the policy also caps deterministic and
  model-selected proposals separately. Counters are `policy` plugin state,
  checkpointed to `policy/budget.json` after every change, never resumed
  across runs. The tool-free standalone runner has no validation by
  construction.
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
run root is self-contained. Before writing, the surface asks the worker to
check the manifest against the committed contract; a missing ledger, an
undigested patch, or a contract violation is the typed terminal
`accounting_mismatch`. The manifest records observed source commit/dirty-tree/
kind facts (nullable when unavailable), dsh version and pinned tag, profile,
installed configuration-patch digests, program name/version, worker
module/Python version/exit state, the allowed tool roster and the registry's
tool names, route, model and effort, the task digest, firewall facts,
budgets (slots, validations, allocation), session facts, validation requests
with stage, `verification_proved`, and policy decisions, candidates with
ADR 0051 outcomes and producer rulesets, terminal state, and false
authority flags. It does not record or enforce worker/program source digests.
Configuration-patch equality and a conforming manifest do not certify source
immutability, complete mathematics or receiving. Completed method attempts and
category proofs have their own readers; missing final session accounting does
not invalidate them or supply a resumable session.
An omitted informational wall allowance is also `null`, not an invented
one-hour budget. The surface does not enforce that field; actual elapsed time
is `terminal.seconds`, and real command deadlines belong to execution.

## 11. One candidate, traced

1. Inside a named `tmux` session the operator runs
   `node packages/bundle/lib/launch.js --mode run --program finite-symmetry
   --slots 4 --run-root <dir> "<reviewed question>"`; the
   launcher creates the run root, a fresh `DSH_HOME` with the `autotqft-run`
   profile and relay route, and an empty workspace, then execs
   `dsh --profile autotqft-run "<task>"`.
2. Boot: `worker` spawns the Python worker (which validates every program
   manifest against the contract), `tools` registers
   `autotqft_finite_symmetry_{describe,stratum,parameter_orbits,propose,validate}`,
   `policy` restricts and guards, `run-surface` runs the canary, records the
   registry's tool names, then creates one Agent with the task.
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
| FR-7 | Preserve the actual task and method label for each run. Any new matched comparison declares its allowed information and deterministic floor; the fixed S1 byte-equality experiment and its runtime gate are retired. Tool-free and tools-on observations remain distinct. | M |
| FR-8 | `autotqft-web` profile for exploration; cannot write a manifest | S |
| FR-9 | Advertise the actual selected construction/composition domains; supported routes use shared complete verification, and unsupported operations return typed nonresults. Catalogue names alone create no constructor or release duty. | S |
| FR-10 | Free-exploration union of supported constructors and the executable method-development loop; no separate inert program quarantine | S |
| FR-11 | Yield report over manifests by `(program, method label)`, a Python script under `scripts/` | S |
| FR-12 | Allocation controller per ADR 0051 D3 | C |
| FR-13 | Method-development loop: confined experimental execution, typed feedback, bounded revision and authorized untrusted-source reuse; every category independently validated | S |
| NFR-1 | Phase 1 TypeScript under roughly 1,500 lines in one package of subpath modules; Python worker under 400 lines; two contracts | M |
| NFR-2 | The launch owner runs known-long workloads from suitable frozen source in named `tmux`, with qualified internal progress. The launcher retains its tmux check, with an explicit override for bounded local probes. A served program's `heavy` flag describes possible work; it neither blocks small calls nor certifies cost or source immutability. Follow the repository's operating rules, not a new source/version lock. | M |
| NFR-3 | No credentials, endpoints, or personal paths in tracked files; telemetry hard-disabled | M |
| NFR-4 | Every `.ts` and `.py` source classified; a pin test compares installed dsh versions to `pin.json`; G0/G1 passes; the TypeScript tests are the claim-scoped G2 selector `g2-dsh-bundle-vitest` run explicitly when `integrations/dsh` changes (decision 47) | M |
| NFR-5 | Package tests per dsh conventions: unit tests over the real tool registry, and a composition smoke that boots the real profile through the pinned CLI with the real bundle, the real worker, and a keyless scripted model, then asserts the worker process tree is disposed | M |
| NFR-6 | A reviewer traces one candidate from manifest to retained root via session log and worker ledger | M |

## 13. Delivery phases

The original numbered MVP phases are historical, not the current execution
plan. Their evidence remains in section 16 and the linked dated reports. Do
not restart the frozen S1 comparison, restore its byte-equality gate, keep
implemented programs unsupported, or build a duplicate orbifold operation to
fill an old phase table.

Current delivery follows the [first matrix research release](../../../docs/ROADMAP.md#first-matrix-research-release)
and its [task-scope reconciliation](../../../docs/ROADMAP.md#first-release-task-scope).
Use qualified complete matrix/method studies at their actual scopes and finish
changed consumers, maintainability and receiving. A new model study, operation
or allocation controller needs a concrete capability/qualification gap, not an
unclosed historical phase label or merely another interesting theory case.
This development allocation does not restrict authorized runtime research.
Full-chain owns host integration; theory owns category meaning
and qualification. This revision changes guidance, not execution permissions,
scientific predicates or acceptance of later implementation increments.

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

Host integration alone certifies no category, qualifies no verifier, chooses
no permanent method share and establishes no novelty or product authority.
Every scientific result and receiving decision needs its own actual evidence;
the historical phase observations below retain their original limited scope.

## 16. Implementation status (2026-09-07)

Evidence and run roots are listed in `docs/reports/dsh-phase-exit-2026-09-07.md`;
decisions 69 to 82 record the changes.

Met on this machine (branch `dsh-support`):

- ADR 0054 Phase-1 completion conditions: contracts enforced at runtime by
  the program registry and the worker's manifest check; the composition
  smoke (real profile, real bundle, real worker, keyless scripted model)
  with its drifted variant ending as `profile_drift`; one real four-slot
  relay run inside tmux under the frozen S1 request with a conforming,
  contract-checked manifest and a visible canary denial; the S1
  byte-equality control as a G1 entry over the shared task module; the
  ordinary gate entries and lifecycle rows.
- Phase 3 exit: an accounted `extension` run (Z2 x Z4) with its rank-8
  retained root kept in the run root. The deliverable remains partial:
  extension is the existing pointed-out constructor, gauging has no
  constructor, orbifold is not a composition (decision 55).
- Phase 4 exit: an accounted `free-exploration` run manifest with a retained
  finite-symmetry root and the quarantined proposal `near-group-z3` on disk.
- Phase 5 exit: the allocation controller's first change (1 deterministic,
  3 model-selected slots of 4) from two four-slot calibration runs, enforced
  by the policy in a third accounted run.
- Budgets and outcomes: the proposal budget is the task's slot count and is
  charged on results; outcome classes default to `unresolved`; the manifest
  carries stage, `verification_proved`, producer rulesets, the task digest,
  the registry's tool names, and the allocation.

- Phase 2 exit: an accounted `stacking` run took the rank-16 Deligne
  product of the V4 root with itself through the full chain to a retained
  root reopened by the evidence owner, after four exact kernel replacements
  each qualified against the implementation it replaced (decisions 82 to
  85). The MVP acceptance demo of decision 38 is complete.

Known limits, recorded honestly:

1. Gauging (program 4) stays proposal-only: a boson-condensation
   constructor needs pointed profiles for the quotient groups that do not
   exist yet.
2. Completion of a rank-32 product takes about five minutes of Python.
3. Identity `distinct`/`duplicate` in the manifest is within-run only;
   off-stratum slots without a record id are counted in the worker ledger
   only.
4. The standalone S1 runner has never run for real, so execution-order
   step 6 compares the dsh arm only with deterministic enumeration of the
   same stratum (the shared code `0010` reaches the same identity in both
   arms).
5. A rank-16 stacking validation takes about thirteen minutes (verifier
   about 35 s; the identity kernel's automorphism census and Python
   re-derivation dominate); the e2e stacking step keeps a 240 s identity
   budget and so ends as the typed nonresult by design.

### Operator surface (2026-09-16)

Decisions 86 to 90 add the web-only `operator` role: a read-only inventory over
directories of run roots, a fixed transition table that prepares the next
role's input through the existing prepared-task writers, and an approval-gated
`dispatch` that starts one role in a fresh tmux session. Keyless controls
(`operator_program_test.py`, the worker operator case, the policy ask/deny
cases) and the composition smokes pass on this checkout. One real-route
episode dispatched from the inventory through feedback is recorded in
`docs/reports/dsh-operator-episode-2026-09-16.md`: eight dispatches, every
role manifest written, approvals scripted rather than human. The surface is
qualified for its mechanism; the human-approved decision step is not yet
exercised. The same episode fixed four real-model interface tolerances in the
lattice, comparison and operator verbs.
