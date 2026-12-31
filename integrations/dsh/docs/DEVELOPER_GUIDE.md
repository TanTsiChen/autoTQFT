# Developer guide: autoTQFT on DeepSeek Harness

The integration supports research with ordinary files and programs with a
fixed set of Worker operations. The [program guide](programs.md) lists both
interfaces. This guide describes how a call reaches the scientific code and
where a developer can inspect the result. Requirements
are in [PRD.md](PRD.md), decisions in [DECISIONS.md](DECISIONS.md),
operation in [OPERATOR_GUIDE.md](OPERATOR_GUIDE.md), and dsh facts in the
project skill `.agents/skills/deepseek-harness/`.

<details>
<summary><strong>Contents</strong></summary>

- [1. Layout](#1-layout)
- [2. How a session is composed](#2-how-a-session-is-composed)
- [3. The worker protocol](#3-the-worker-protocol)
- [4. Programs](#4-programs)
  - [4.1 Adding a program](#41-adding-a-program)
- [5. Policy and budget](#5-policy-and-budget)
- [6. Accounting and the run manifest](#6-accounting-and-the-run-manifest)
- [7. Validation outcomes](#7-validation-outcomes)
- [8. Tests and gates](#8-tests-and-gates)
- [9. Conventions](#9-conventions)

</details>

Development follows the repository's
[task-selection rule](../../../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
Its release/allocation decisions are not additional runtime experiment quotas,
tool permissions or scientific verdicts; do not implement a second supervisor
to enforce them through the research worker.

## 1. Layout

```text
integrations/dsh/
  package.json, pnpm-workspace.yaml, tsconfig*.json, vitest.config.ts
  packages/bundle/                @autotqft/dsh-bundle (one npm package, subpath exports)
    cordis.patch.yml              bundle patch: persona, disabled base rows, inserted autotqft rows
    src/protocol.ts               shared vocabulary (authority literal, verb roles, tool naming)
    src/research-files.ts         approved scientific files and command tools
    src/files-run.ts              ordinary-file research sessions
    src/worker.ts                 ctx.autotqftWorker: Python worker bridge (spawn, JSON-RPC, log, lifetime)
    src/exact-json.ts             integer-preserving reads and model-input leaf decoding at this boundary
    src/tools.ts                  one defineTool per served verb + autotqft_list_programs
    src/policy.ts                 restrict/guard/pre-execute firewall, budget, canary
    src/accounting.ts             session and tool-result ledger
    src/run-startup.ts            command line for the accounted surface
    src/run-surface.ts            the accounted one-shot surface and the run manifest
    src/web-workspace.ts          pre-registers the scratch workspace on the browser surface
    src/launch.ts                 the launcher (profile install, settings, run root, exec dsh)
    src/codex-home-auth.ts        optional read-only local Codex credential source; no model tools
    tests/                        vitest: policy/tools, drift, version pin, fake worker
  profiles/
    autotqft-run.cordis.patch.yml    profile patch for accounted runs
    autotqft-web.cordis.patch.yml    profile patch for the browser surface
    autotqft-lattice.cordis.patch.yml  fresh lattice proposer role
    autotqft-files.cordis.patch.yml    ordinary-file research
    autotqft-check.cordis.patch.yml    independent proposal check
    autotqft-numerical.cordis.patch.yml retained Study recovery
    autotqft-comparison.cordis.patch.yml frozen evidence
    autotqft-operator.cordis.patch.yml browser operator
    codex-home-auth.cordis.patch.yml  optional native Codex auth overlay
    agent-presets/autotqft/          the browser session's agent preset (persona, skills, todo)
  contracts/                      autotqft-program@v1, autotqft-dsh-run@v1 (+ examples)
  programs/lattice-proposal/       lattice manifest, outside the category union
  programs/proposal-check/        independent proposal review
  programs/numerical-study/        recovery of existing numerical jobs
  programs/operator/               web inventory, preparation and dispatch
  programs/target-comparison/      separate frozen-evidence comparison manifest
  e2e/dsh_e2e.py                  interactive end-to-end driver
  docs/                           PRD, decisions, guides
prototype/autotqft/
  dshworker.py                    the worker (live-core)
  search/programs/                program registry, manifests, verbs, validate, retained inventory
  realization/research_host.py   proposal, numerical and comparison sessions
  realization/lattice_task.py     public-reader research input snapshots
  realization/lattice_program.py scoped draft/check/submit/feedback tools
  realization/comparison_program.py frozen target-aware interpretation tools
  realization/study_handoff.py   proposal/study joins and continuation inputs
scripts/dsh_yield_report.py       yield report over run manifests
scripts/dsh_bundle_vitest.sh      G2 selector: tsc + vitest
.agents/skills/program-*/         one skill per program (copied into each run's $DSH_HOME/skills)
```

Lifecycle: every `.ts` and `.py` above is classified in
`scripts/source_lifecycle_inventory.csv` (`live-core` for owners,
`claim-scoped` for tests and the e2e driver).

## 2. How a session is composed

dsh boots a plugin tree from ordered layers: the base bundle, then each
installed bundle's patch, then the profile's patch. The launcher creates a
fresh `$DSH_HOME` under the run root and installs the profile with
`dsh plugin --profile <name> add <packages>`:

The [launcher](../packages/bundle/src/launch.ts) chooses a
[profile](../profiles) from the requested program and mode. All profiles load
`@deepseek-ai/dsh-base` followed by the autoTQFT bundle. Browser profiles
also load `@deepseek-ai/dsh-web-app` before the autoTQFT bundle.

| Profile | Role |
| --- | --- |
| `autotqft-files` | Research with granted files and commands |
| `autotqft-run` / `autotqft-web` | Category research in a headless or browser session |
| `autotqft-lattice` / `autotqft-check` | Model proposal or independent review |
| `autotqft-comparison` | Comparison of frozen numerical records |
| `autotqft-numerical` | Recovery of an existing Study |
| `autotqft-operator` | Browser inventory and approved dispatch |

### Ordinary-file sessions

For a new numerical study, [`research_host.py`](../../../prototype/autotqft/realization/research_host.py)
launches `research-files` with the physical inputs. It starts a separate
comparison session after the numerical assessment is delivered. That session
can read both the assessment and the target materials. To trace an episode,
inspect the two workspaces, their grants and the original reports. A comparison
can resume independently of the numerical calculation.

The [file profile](../profiles/autotqft-files.cordis.patch.yml) disables the
Worker bridge, Worker tools, policy and accounting plugins. Its own
[file tools](../packages/bundle/src/research-files.ts) and
[run surface](../packages/bundle/src/files-run.ts) handle access to scientific
files, detached jobs, pauses and delivery. See [workspace setup](../../../docs/guides/numerical-research.md#ordinary-file-numerical-research).

### Worker sessions

The bundle patch replaces the base persona, disables every base row that
could reach the shell, filesystem, web, subagents, workflows, goals, or the
title model (`tool-bash`, `tool-pwsh`, `tool-fs`, `tool-fs-search`,
`tool-str-replace-editor`, `web`, `web-search-deepseek`, `web-fetch-http`,
`tool-web`, `tool-subagent`, `tool-subagent-fork`, `tool-workflow`,
`tool-ralph`, `tool-goal`, `session-title-llm`), and inserts four rows:
`autotqft-worker`, `autotqft-tools`, `autotqft-policy`, `autotqft-accounting`.
Row configs read the launcher's environment (`AUTOTQFT_PYTHON`,
`AUTOTQFT_CHECKOUT`, `AUTOTQFT_RUN_ROOT`, `AUTOTQFT_PROGRAM`,
`AUTOTQFT_POLICY_MODE`). `patchReload` is forced to `startup`.

Two dsh facts shape this: a non-insert patch row whose `name` differs from
the target row is skipped with a warning (so a row is overridden by config
or disabled, never renamed), and the whole `llm-pi-ai` settings section is
refused without a diagnostic when any hand-declared route has an explicitly
empty `models` list (so the launcher emits a route only when it has a
model).

On the browser surface, dsh composes each session's agent from a preset.
The `autotqft` preset (`profiles/agent-presets/autotqft/agent.cordis.yml`)
mounts the persona, `skill-filesystem`, `tool-skill`, and `tool-todo`; the
`autotqft_*` tools are registered process-wide by the bundle and restricted
per agent by the policy. The launcher copies the preset into
`$DSH_HOME/.agent-presets/autotqft/` and only the selected program skill into
`$DSH_HOME/skills/`. Category free exploration receives category program skills;
the lattice role is excluded from that union.

Settings written by the launcher (`$DSH_HOME/settings.yaml`): the servable
relay routes under `llm-pi-ai.providers` (route `relay-anthropic`, protocol
`anthropic-messages`; route `relay-openai`, protocol `openai-responses`
with a model entry advertising `reasoningEfforts {low, medium, high}`),
`agent-default-model` with the selected route, model, and reasoning effort,
and on the browser surface `agent-presets.default`.

## 3. The worker protocol

The DSH dependency stays unmodified: no fork, package patch or global JSON
monkey patch. Its ordinary JavaScript numeric path is not an arbitrary-precision
integer transport. Our boundary handles exact scientific payloads as follows:

- Model-facing `parameters` remain arrays of objects. Inside an object payload,
  encode an exact integer beyond the JS safe range as
  `{"$integer":"9007199254740993"}`. The tools plugin decodes that leaf immediately
  before the existing worker RPC; Python receives an ordinary JSON integer.
  Typed numeric controls such as `slots`, `version` and `seconds` keep their
  existing schemas and use ordinary small numbers. Program schemas, mathematical
  inputs, native Python APIs and completed data formats do not change.
- Only singleton `$integer` and `$literal` objects are reserved in model tool
  input. `{"$literal":{"$integer":"a literal property"}}` passes the inner object
  literally; its child values still use the same recursive encoding. Strings,
  arrays and ordinary objects otherwise retain their meanings. Malformed markers
  and bare numbers that arrive outside the safe integer range are refused before
  worker dispatch. This does not implement arbitrary-precision floating-point
  arithmetic; use existing generated calculations or file inputs for data that
  cannot be expressed through the ordinary numeric controls.
- The Python wire protocol remains structured JSON-RPC. Its JS reader preserves
  unsafe integer tokens with native raw-JSON values, used only inside our bridge
  and run assembly. The tools plugin renders exact JSON text **before** handing
  content blocks to DSH's snapshot layer. No raw-number object enters that layer.
  Original scientific files remain the authority; result text is a faithful view,
  not another proof. PDF image handling remains limited to its source-reader tools.
- Model-visible instructions explain the leaf encoding. Results contain ordinary
  exact JSON text; a model copying a large integer into another tool call must
  encode it. Existing `input_files` and retained-result/report references are
  preferable for large tables and avoid transcription. History stores the encoded
  calls and exact result text, so provider history reconstruction does not parse
  mathematical integers as JS numbers. Run assembly uses the same exact reader
  for both the live worker ledger and its on-disk fallback.
- Python's configured integer-conversion limit remains an execution capability.
  When decoding a request exceeds it, the worker retains the request id and
  returns a recorded `unsupported` refusal before any program dispatch. Later
  requests remain usable; no partial parameters, experiment or scientific
  rejection are produced. The boundary uses the selected runtime's conversion,
  rather than imposing a separate fixed digit limit in JavaScript.

Qualification covers the installed provider's stream finalization and both
history routes, the real DSH snapshot, and a real worker's `run_method` /
`apply_method` / `feedback` path. A 1-deterministic/3-model allocation must still
admit and charge two structured model inputs correctly. Refusing an unsafe bare
input must create neither an experiment nor a scientific conclusion.

In a Worker session, `ctx.autotqftWorker` starts one Python process:

```text
<AUTOTQFT_PYTHON> -B -m autotqft.dshworker --run-root <run root>
```

The trailing marker is ignored by Python; it lets an operator find the
process tree by run root. Environment: `PYTHONPATH=<checkout>/prototype`,
`AUTOTQFT_RUN_ROOT`, `AUTOTQFT_PROGRAM`, `PYTHONDONTWRITEBYTECODE=1`, and
when set `AUTOTQFT_IDENTITY_WALL_SECONDS`, `AUTOTQFT_RETAINED_ROOTS` and
`AUTOTQFT_METHOD_ROOTS`. Method-development/free-exploration additionally
receive the launch-owned `AUTOTQFT_METHOD_EXECUTION` grant and selected native
environment. These host settings are not forwarded to generated source; see
the [method operating boundary](../../../docs/guides/category-search.md#generated-category-method-research).
For `lattice-proposal`, `AUTOTQFT_LATTICE_TASK` names the prepared resource
snapshot; the launcher removes category retained-root/identity settings.

Transport: newline-delimited JSON-RPC 2.0. The worker serves on a private
duplicate of its original stdout and redirects ordinary stdout onto stderr,
so a stray print never corrupts a frame; the bridge pipes stderr to
`<run root>/worker.log`. The worker's reader reasserts blocking mode on its
descriptors before every read because an exact backend child sharing a
descriptor can flip it to non-blocking, which otherwise reads as a false
end of input.

| method | params | result |
|---|---|---|
| `hello` | none | module, Python version, checkout commit/kind, dirty flag, selected program, served programs with advertised verbs; no source hash or immutability certification |
| `list_programs` | none | every manifest: name, coordinate, constructor state, firewall class, verbs, served flag |
| `<program>.<verb>` | the verb's JSON arguments | the verb's canonical result (always carries `authority`) |
| `ledger` | none | candidates, validations, program proposals, typed errors (tracebacks omitted) |
| `shutdown` | none | `{ok: true}`, then the process exits |

Errors: `{code, message, data: {class, reason}}` with class one of
`invalid_request`, `unsupported`, `unresolved`, `budget_exhausted`, `investment_required`,
`implementation_failure`; codes `-32010` (typed refusal) and `-32011`
(implementation failure; the traceback stays in the on-disk ledger). The
bridge adds `-32000` (worker exited or could not be spawned), `-32001`
(request timer, default 3,600,000 ms), and `-32002` (the caller's
cancellation signal). A refusal is raised in verbs as `WorkerRefused(cls,
reason)`; the server recognizes it by shape so the class survives the
`python -m` entry point (the module runs as `__main__` and re-enters through
the package module).

`investment_required` refuses new work in an owner-controlled inquiry while
preserving original receiving. It is an operational nonresult, not a scientific
verdict; the decision and scope remain with the protected consumption owner.

The existing `autotqft-worker.config.requestTimeoutMs` controls the bridge
timer. Timeout/cancellation drops that reply as `unresolved`; it does not
itself terminate Python or an exact kernel. This is separate from the confined
method's execution limit and from the identity subprocess budget.

The worker checkpoints `worker/ledger.json` after every request, before each
validation starts, and after every completed method experiment or structured
proposal slot. A later-input interruption therefore does not hide the complete
prefix. The run surface reads this ledger over the protocol and falls back to
that file; final session accounting is not required to read completed method
records or independently retained category proofs. This is not partial-solver
resume or reconstruction of an interrupted agent session.

## 4. Programs

A category program is a directory under `prototype/autotqft/search/programs/`
holding `program.json` (`autotqft-program@v1`) and a verbs module. The
registry reads every manifest at worker start, checks the schema literal
and the authority literal, and binds each verb to its module function. A
verb is a plain function `verb(params, worker, program)` decorated with
`@parameters(<JSON Schema>)`; its first docstring line becomes the tool
description.

| manifest field | meaning |
|---|---|
| `coordinate` | `category`, `symmetry`, `lattice`, `numerical`, `comparison`, `check` or `operator`; realization roles and the operator run separately |
| `firewall_class` | Tool-access class, not an attestation about prompt or input provenance: `source_blind` or `literature_informed` for category/proposal methods; `target_blind` for numerics and `target_aware` for comparison. Numerical/comparison verbs accept only their own class or `none`, not another role's equally ranked class |
| `constructor_state` | `exists` for a supplied constructor/consumer; `proposal_only` for unsupported category programs or lattice authoring without a fixed constructor |
| `verbs[]` | Binding and tool schemas; lattice uses author/check/propose, numerics uses create_experiment/run/analyze, comparison uses assess, and category verification remains separate |
| `allowed_dsh_tools` | dsh tools the program may see (`skill`, `todo_write`); shell, file, web, delegation, and workflow tools are forbidden by the schema |
| `skill` | `.agents/skills/program-<name>/SKILL.md` |
| `denominator`, `output_profile`, `theorem_dependencies`, `backends`, `heavy` | declared scope; `heavy` advertises possible work, not the selected computation or source immutability. It does not block a session. The launch owner applies known-long rules to every selected workload, including those served by `heavy: false` programs |

Tool names: `autotqft_<program with dashes as underscores>_<verb>`, plus
`autotqft_list_programs` and the policy canary `autotqft_policy_canary`.
The tools plugin projects each verb's parameter schema onto the dsh value
DSL (keys `type`, `description`, `title`, `enum`, `const`, `items`,
`properties`, `additionalProperties`, `default`, `examples`; range and
length constraints stay worker-side). Verb outputs are ids, run-root
relative paths, typed outcomes, and identity status for category programs.
The lattice role also returns prepared text, readable physical definitions and
scoped authoring diagnostics.

`lattice-proposal` reuses `Program` with the manifest under
`integrations/dsh/programs/lattice-proposal`, binding verbs in the realization
owner. It is served alone, not added to the category registry. Its decorator
checks full RPC arguments as well as the tool projection; no arbitrary path
argument reaches a filesystem reader. `lattice_task.prepare_lattice_task`
reopens category evidence through the public exporter; session initialization
copies bound task bytes. Draft writes and immutable submissions use distinct
namespaces. Inputs and revisions cannot be overwritten through agent tools.

The lattice proposer calls `decide` once to select further research, an
independent check, a numerical study or a stop. `proposal-check` receives a
frozen revision through `AUTOTQFT_CHECK_TASK`. The proposer can use the
returned report to prepare another revision.

For existing studies, two programs provide access to the original evidence.

- `numerical-study` requires `AUTOTQFT_NUMERICAL_TASK` and the original
  `AUTOTQFT_NUMERICAL_CONTEXT`. It can inspect, collect and analyze
  previously admitted work. The [launcher](../packages/bundle/src/launch.ts)
  and [Worker](../../../prototype/autotqft/dshworker.py) reject a fresh Study.
  The `numerical_study` record keeps the original physical scope and any
  unresolved coverage.
- `target-comparison` receives a catalogue prepared by `study_handoff`
  through `AUTOTQFT_COMPARISON_TASK`. It exposes `describe`, `read`,
  `compare_quantity` and `assess`. It can compare selected quantities in
  frozen evidence and retain one assessment. The `target_comparison`
  record binds the inputs and assessment. Neither program consumes
  category slots or runs category verification.

The continuation preparer adds one bound `predecessor` resource to the existing
lattice input catalogue. The worker resolves it as `previous`, outside the new
revision list. A response or successor binds its original model/source and
origin; required feedback includes both the original blind analysis and separate
assessment. It does not fabricate a new proposal when the model is unchanged.

The bundle disables automatic AGENTS/CLAUDE instruction loading and default
skill discovery. The filesystem skill provider sees only the fresh DSH home's
explicitly copied role skills. User, project and bundled skill roots are not
ambient inputs. Custom host overlays remain trusted configuration: enabling
new loaders, tools or supplied-code execution requires fresh qualification.

The existing run schema has a separate `lattice_proposal` field for input
binding, revision summaries and response count, with the detailed worker
ledger referenced. Lattice sessions must have empty category `candidates` and
`validation_requests`, zero category slots and no category allocation. The
program cannot interpret a definition-valid proposal as a verified category
or phase. The [lattice design](../../../docs/design/lattice-proposer.md#executable-authoring-connection)
states remaining research and role-isolation qualification.

`operator` (`integrations/dsh/programs/operator`, owner
`autotqft.realization.operator_program`) is the web-only operations helper.
The contract fixes its coordinate `operator`, class `literature_informed`,
output profile `operator-dispatch`, roles `describe`/`knowledge`/`author`/
`dispatch`, and forbids the `dispatch` role everywhere else. `Session`
scans `AUTOTQFT_OPERATOR_ROOTS` (colon-separated) plus its own
`operator/tasks` and `operator/runs`; `scan()` classifies immediate children as
`dsh_run` (`launch.json`, optional `autotqft-dsh-run@v1` manifest, worker
ledger), `prepared_task` (`inputs.json`), `numerical_task`, `execution_receipt`,
`retained_category` (independent `RECEIPT.json` proof or original
`RESULT.json` + `SPEC.json` archive) or `unreadable`. A category marker triggers
the public proof reader; its presence alone grants no validity. Threads group
rows by the sha256 of their bound `category.json`. The
[transition table](../../../prototype/autotqft/realization/operator_program.py)
allows `category_search`, `lattice_task`, `proposal_check`, `check_feedback`,
`comparison` and `feedback`. Prepared inputs use the existing `lattice_task`,
`proposal_check_program` and `study_handoff` writers. The operator can
inspect earlier numerical tasks and receipts. New numerical research goes
through the [ordinary-file host](../../../docs/guides/numerical-research/proposals.md).
Every model-supplied path passes `confine()`. `dispatch` assembles the
`launch.js` argv in code (fixed task sentences, the launch's own route/model/
effort) and hands it to `tmux_spawn`, which sources `.autotqft/env.local`
inside the new tmux session; the worker environment carries no credentials.
Records: `operator/tasks/NNNN-<transition>.json`, `operator/dispatches/NNNN.json`
and the `operator` ledger field. No run manifest is written.

Check arguments against the selected transition or decision. For example,
a lattice `decide` request with `action=stop` requires `stop_kind`.
The operator records inputs that do not apply to a transition in
`ignored_inputs`. A comparison refusal identifies the failing field.

Worker selection: `AUTOTQFT_PROGRAM=<name>` serves that one program;
`free-exploration` serves every `constructor_state: exists` program plus
the `free-exploration` manifest itself (`describe`). Its registry-owned view
adds no second code-proposal store: generated research uses method-development.
`method-development` (`programs/method_development/`) is constructor-backed
through the shared complete presented-data profiles: its `run_method` and
`apply_method` verbs carry role `propose` and write ordinary candidates,
or return a declared untrusted research report. `validate` uses the shared
exact owner for a candidate, not a method qualification/revocation workflow.
Version source/helpers and experimental outputs live under
`<run root>/method-experiments/`; method/attempt accounting lives in the worker
ledger. Emitted categories use the ordinary candidate and proof/evidence
owners, not a separate method archive. Generated code executes only through
`autotqft.backends.confined.isolated_python` or the explicitly granted
`autotqft.backends.julia_process.isolated_julia`; both share one confined process
lifecycle. `AUTOTQFT_METHOD_EXECUTION` is a launch-owned backend/time/memory/output
grant, passed only to category research workers. It changes neither lattice
diagnostic defaults nor a generated process's filesystem/child/network authority.
Python versions retain the generated source and `kit.py.txt`; Julia versions
retain their source and selected exact JSON helpers. The current small driver
assembles these inputs at execution, without a duplicate stored program or
version hash gate. Generated parsing and top-level code run only in confinement.
`run_method` and `apply_method` return `slots_charged`
(every admitted experiment), which the policy charges instead of the
candidate count. `AUTOTQFT_METHOD_ROOTS` (`--method-roots`) authorizes named
earlier roots. `list_methods` reads each run index once; `read_method` inspects
selected untrusted source, helpers, recorded feedback, rationale and lineage
without proof replay. An unavailable explanatory note does not gate execution.
Selected original reports from these roots also feed confined method inputs and
exact witness checking through one report reader; they remain untrusted data.
For method inputs, an explicit `input_path` also selects ordinary JSON within
the current or authorized research root, without manufacturing a finding.
The method guide owns the same relative-file, byte and lifecycle boundary.
The launch allocation and execution grants bound work, without separate method,
version or per-version experiment quotas. `apply_method` copies the selected inputs once and uses
the destination's own execution grant. `propose_method` may name an explicit
predecessor for explicitly supplied local source and statement, without altering the
original or inheriting its grant or verdict. Explicit withdrawal blocks
unchanged application, not inspection. Operational method state has one owner
in `worker/ledger.json`; the [method guide](../../../docs/guides/category-search.md#generated-category-method-research)
describes retained-parent/report inputs and these public operations.
The statement selects complete scalar/matrix N/F or N/F/R; successful intake
does not construct a second expected-coordinate set. Missing-coordinate
examples remain available for incomplete scalar and matrix outputs. Full matrix
proofs and negative feedback use the existing exact owners. Identity and public
receiving are not implied. A complete positive proof qualifies its category,
not an experimental method's domain; unresolved identity is not distinct-category
yield. Every new category output still needs full verification.

### 4.1 Adding a program

An experimental mathematical method normally uses the existing method-development
program; neither a new mathematical function nor complete data needs a new DSH
program or constructor-family entry. Add a program for a justified distinct
tool/domain boundary, not to register every research method.

1. Create `prototype/autotqft/search/programs/<name>/` with `__init__.py`,
   `program.json`, and `verbs.py` (or reuse `programs/unsupported.py` for a
   proposal-only program). A named structured constructor uses a research
   parameter adapter under `autotqft.search` and its entry in
   `search.execution.FAMILIES`. Mathematical operations belong below that
   dispatch, take mathematical inputs and do not import the research adapter.
   Update the candidate parameter contract only where that program uses it.
   Verification and proof reading operate on complete data and do not derive
   authority from the family table. Expose only the genuinely supported subset;
   do not recreate deleted completion wrappers or duplicate route tables.
2. `propose` writes `candidates/NNNN-parameter.json` and the
   `theory-candidate@v1` envelope `NNNN-candidate.json` through
   `autotqft.search.candidate.build_parameter_candidate`, appends a record
   with `ordinal`, `program`, `candidate_record_id`, `artifact`, and
   `outcome: proposed` to `worker.ledger["candidates"]`, and returns the
   records. There is no separate unverified `materialize` tool. `validate` is
   shared: `autotqft.search.programs.validate.validate_candidate`.
3. Write `.agents/skills/program-<name>/SKILL.md` with YAML front matter
   (`name`, quoted `description`) that tells the model how to use the tools
   and what it must not claim.
4. Classify every new source in `scripts/source_lifecycle_inventory.csv`
   (`live-core`), extend `prototype/autotqft/dshworker_test.py`, and add a
   plan entry to `e2e/dsh_e2e.py` with the operator's request and the
   expected outcome.
5. Run `dshworker_test.py`, the evidence test, `./scripts/dsh_bundle_vitest.sh`,
   the source lifecycle check, and one e2e program. The ordinary push sequence
   is owned directly by `scripts/prepush_suites.sh`, without a mirrored list.

## 5. Policy and budget

`autotqft-policy` builds the allowlist from the served programs (their
verbs within firewall class, their `allowed_dsh_tools`, and the listing
tool), then:

- restricts every agent's visible tool set on `agent/session-start`
  (`agent.ctx.tools.restrict`); dsh forbids a context-global restriction;
- installs `ctx.tools.guard` and a `tools/pre-execute` listener that deny
  the canary, any tool outside the allowlist, and any verb above its
  program's firewall class;
- admits a `propose` call only within the run's remaining proposal slots
  when explicitly configured (`slots` from `AUTOTQFT_SLOTS`); omission adds no
  total count limit. It charges each admitted call on `tools/result` for the
  candidates the worker wrote, or the explicit `slots_charged` returned for
  method experiments, including nonresults. A pre-admission refusal spends no
  slot; a failed admitted experiment is not a free attempt;
  with an `autotqft-dsh-allocation@v1` document (`allocation`, requiring an
  explicit total slots allowance) it also caps
  deterministic and model-selected proposals separately (a call is model
  selection when any argument is an array);
- charges `validate` calls against the validation budget
  (`maxValidationRequests`, independent and absent by default) and denies beyond it as
  `budget_exhausted`, recording the refused candidate id;
- in `ask` mode (browser surface) returns `ask` for `validate`, which dsh
  routes to the approval panel;
- returns `ask` for every `dispatch`-role tool and refuses to compose the
  `operator` coordinate at all outside `ask` mode, so a dispatch can only
  happen after a human's Allow once (the runtime turns an unanswered `ask`
  into a denial);
- checkpoints `policy/budget.json` after every change and provides
  `ctx.autotqftPolicy {budget, maxValidations, slots, allowed, allocation}`.

The accounted surface executes the canary before the task and refuses to
run unless it is denied.

## 6. Accounting and the run manifest

`autotqft-accounting` folds `session/event` and `tools/result` into a ledger
(assistant messages, tool calls with seconds and policy decision, turn end
kind, event count). `autotqft-run-surface` then:

1. waits for the loader and the worker, records the observed checkout facts
   and served programs, and requires the policy canary to be denied;
2. creates one agent with the default model selection (provider, model,
   reasoning effort), sends the task, waits for idleness;
3. exports the in-memory session log to `session/session.jsonl` (plus the
   backend copy) and the tool ledger to `session/tool-ledger.json`;
4. reads the worker ledger (protocol, else disk), digests the installed
   bundle patches and the installed profile patch, compares them with the
   checkout's, compares the allowed roster with the manifests, and compares
   the registry's tool names (captured at canary time) with the roster plus
   `permittedBaseTools` (`profileDrift`); then builds the
   `autotqft-dsh-run@v1` body: driver, source, dsh (version, pin, profile,
   installed configuration-patch digests, roster, registered tools, route,
   model, effort, worker module/Python version/exit state), program and method
   label (feedback round count = allowed validations), firewall, budget (slots, validations, proposal
   counters, allocation), session counters with the task digest,
   `validation_requests` (stage, `verification_proved`), `candidates` (with
   within-run identity `distinct`/`duplicate`, producer ruleset and kind),
   and `terminal` (`completed`, `failed`, `interrupted`, `profile_drift`,
   `accounting_mismatch`; wall seconds, process CPU, peak RSS, verifier CPU
   from the worker's child-process usage);
5. asks the worker to check the body against the committed contract
   (`validate_run_manifest`); a violation is written to
   `session/contract-violations.json` and the terminal becomes
   `accounting_mismatch`;
6. writes `autotqft-dsh-run.json` last and exits 0 only for `completed`.

The source commit, dirty-tree flag and checkout kind are observed values,
possibly null, not a frozen-source attestation. Worker/program source hashes
are neither emitted nor enforced. Host configuration-patch comparison remains
implemented; it must not be confused with a version lock on theory code or
the byte binding of a complete mathematical proof. The launcher deletes the
per-run `DSH_HOME` after the manifest exists unless `--keep-home`.

## 7. Validation outcomes

`validate_candidate` resolves structured parameters through
`search.execution.resolve_parameter`; complete method or stacking data bypass
construction. Both use the same closed verifier and retain one independent
proof under `verification/NNNN`, with optional construction information and no
second RESULT archive. Research provenance and optional identity remain in the
run. The attempt holds its actual stage, typed execution and successful writer
return. The verb uses that state, not exception-carried verifier verdicts or
rediscovered output files.
The implementation owner is
[`search.programs.validate`](../../../prototype/autotqft/search/programs/validate.py),
not this explanatory table. Without a successfully retained positive proof,
operational runtime/resource failures take precedence over a domain or rejection
cause in the same exception chain. A later optional-identity failure cannot
negate an already retained positive category.

| operation result or failure | outcome | stage |
|---|---|---|
| an operational runtime/resource failure before successful proof retention, other than the explicit construction-domain type | `unresolved` | actual attempt stage |
| `ConstructionUnsupported` | `unsupported` | actual attempt stage, normally completion |
| bound verifier receipt outcome `UNSUPPORTED` | `unsupported` | actual attempt stage, normally verification |
| bound verifier receipt outcome `UNRESOLVED`, `IMPLEMENTATION_FAILURE` or `INPUT_INCOMPLETE` | `unresolved` | actual attempt stage |
| an input owner's `ParameterRejected`, or a bound verifier receipt outcome `DISPROVED` or `INPUT_INVALID` | `verifier_rejection` | actual attempt stage |
| anything else, including an untyped failure whose message says "unsupported" or "DISPROVED" | `unresolved` | actual attempt stage; diagnostic text does not select it |
| retained complete positive proof and computed identity | `verifier_positive_identity_terminal` | retention |
| retained complete positive proof but identity not computed, including a later identity failure | `verifier_positive` | retention, or the recorded later failure stage |

The existing parameter checks alone raise `ParameterRejected`; the completion
router does not rerun them. Failures while constructing or decoding generated
data, including `ValueError`, `TypeError` and `KeyError`, are operational
nonresults, not evidence against a valid input. Method feedback calls a typed
input refusal `contract_rejection`, not `mathematical_counterexample`; only a
bound complete `DISPROVED` receipt supports the latter. After fixing the
runtime, the same input can be tried again without inheriting a refutation.

For every attempt, `verification_proved` comes from this attempt's
successfully returned closed-proof writer. That writer validates and reopens
its output; the Worker does not repeat that read or adopt a pre-existing path.
A writer failure is not success merely because files exist. Subsequent
independent consumers reopen the original proof at their own boundary. `complete_verification_root` is retained in the
worker and run manifests. Its presence alone conveys no verdict; the checked
receipt determines complete validity, separately from identity. A browser case
requiring computed identity selects the original validation occurrence instead
of expecting identity inside the category product. The reason string is the
deepest owner-typed message plus the foreign exception's class name; it never
carries paths or commands. Verifier
CPU is the delta of `RUSAGE_CHILDREN`. For an explicit
`AUTOTQFT_IDENTITY_WALL_SECONDS`, the identity owner applies one process
deadline to Python canonical-N preparation and native exact execution through
the shared process executor; exhaustion surfaces as
`CompleteScalarIdentityUnavailable`. It does not bound completion,
verification or all later Python result checks.

The retained-root inventory (`programs/retained.py`) reads independent proofs
through `closed_object` and original archives through their scoped reader.
Only complete positive evidence is listed; directory names or summary tokens
grant no validity or identity.

## 8. Tests and gates

Use the [test selection script](../../../scripts/prepush_suites.sh) from the
repository root. The [integration checks](checks.md#checks) give the
environment requirements and commands for individual tests.

| What to check | Selection |
| --- | --- |
| Source lifecycle, scientific ownership and a selection of Worker controls | `--common` (default) |
| Presented scalar and matrix data, evidence ownership and selected Worker and method-development tests | `--theory` |
| All tests in the Worker and method-development modules, including confined execution where available | `--theory-regressions` |
| Operator inventory, path restrictions, dispatch, yield and allocation | `--fullchain` |
| Local and API transport, zero-tool traces and output validation | Focused `autotqft.backends.proposal_test` check |
| DSH policy, tools, approval, budgets, composition, drift and the CLI version pin | `./scripts/dsh_bundle_vitest.sh` with scripted models |
| Interactive research with a live model | [End-to-end test](checks.md#interactive-end-to-end-test) for the selected programs |

The last three checks run separately. For changes that cross scientific and
integration boundaries, see [test selection](../../../docs/guides/testing.md#development-gate-and-domain-checks).

The integration selector binds Python fixture and readback imports to its own
checkout before running the suite. An environment reused from another session
must not make these consumers silently test a different source revision.

The version pin test reads `.agents/skills/deepseek-harness/references/pin.json`
and checks the workspace's `@deepseek-ai/dsh-*` devDependencies, the
launcher's install spec, the run surface's defaults, and, when
`AUTOTQFT_DSH_BIN` is set, the installed CLI.

## 9. Conventions

- Names only: no credential, endpoint, base URL, personal path, or private
  model alias enters a tracked file; the privacy scan runs before every
  commit and the post-edit hook flags findings immediately.
- `DSH_HOME`, run roots, and workspaces live outside the checkout.
- Every canonical result carries the authority literal
  `untrusted_proposal_only_no_verdict_no_writer`; verbs delegate scientific
  decisions and proof/retention writes to the qualified owners. A model-written
  result is not a verifier receipt or authority to publish a category.
- A typed nonresult is never turned into acceptance or refutation; the
  classification owner linked in section 7 determines outcomes; this guide
  does not supply a second classifier.
- Keep dsh facts in the project skill; when the pinned checkout and a
  reference disagree, the checkout wins and the reference is updated in
  the same change.
