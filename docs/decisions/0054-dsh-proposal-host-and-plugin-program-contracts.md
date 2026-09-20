# 0054 — Adopt DeepSeek Harness as the proposal host; program and run contracts

**Status:** accepted human platform decision, 2026-09-06, on branch
`dsh-support`; Phases 1 through 3 of the requirements are authorized as a
secondary lane behind P1-A and P1-R. No scientific, verifier, identity,
release, writer, or product authority changes. The typed proposal
interface's prohibition is narrowed as D1 states.

**2026-09-15 implementation amendment:** D10's independent zero-tool capability
is retained through `autotqft.backends.proposal` local/API contracts. The
completed S1 task, response assembler, launcher/persona special cases and
fixed prompt gate are retired under the current P1-R contraction. Original
calibration evidence and its producing source remain unchanged. New questions
declare their own comparison boundaries; the older fixed-task completion
conditions below describe the original phase exit, not today's gate. See
integration decision 86 and the [execution-owner report](../reports/theory-execution-owner-contraction-2026-09-15.md).

**Builds on:**
[ADR 0019](0019-dual-discovery-coordinates-and-symmetry-lineage.md),
[ADR 0051](0051-complete-category-proposal-portfolio-and-rapid-verified-search.md),
[ADR 0052](0052-python-first-control-plane-and-native-exact-backend-boundaries.md),
and
[ADR 0053](0053-scientific-mainline-repository-contraction.md)

**Requirements and decision log:**
[integrations/dsh/docs/PRD.md](../../integrations/dsh/docs/PRD.md),
[integrations/dsh/docs/DECISIONS.md](../../integrations/dsh/docs/DECISIONS.md).
**Platform facts and pin:**
[`.agents/skills/deepseek-harness`](../../.agents/skills/deepseek-harness/SKILL.md).

## Context

The live proposal surface is one direct, tool-free, fixed-prompt request
over four pointed-V4 matrix codes. Every further proposal method the roadmap
names needs its own bespoke runner, and none of the physics-inspired
constructions on retained categories is an executable method. ADR 0051 D2
and D3 require methods to be compared under one downstream chain with one
accounting denominator, which needs one host. P1-R108 removed the last
generic agent-adapter cluster for lack of consumers, and the
minimal-implementation rule forbids building a framework before a second
use.

DeepSeek Harness (`dsh`) is an existing open-source, MIT-licensed agent
harness: a TypeScript plugin tree on the Cordis framework with a guarded tool
pipeline, durable session log, skills, sandboxing, subagents, workflows, a
Web UI, a headless launcher, and a Python SDK. It is in developer preview
with announced breaking changes. Using it removes the need to own a harness
at the cost of pinning a fast-moving dependency and writing the integration
in its language.

## Decisions

### D1 — Adopt dsh at a pinned version as the sole proposal host

autoTQFT uses dsh, pinned at `dsh-v0.1.2-rc.1` (commit `a66e4702`, npm
`0.1.2-rc.1`, PyPI `0.1.2rc1`), as its native agent platform. The pin and
its bump procedure are owned by the project skill. autoTQFT builds, forks,
vendors, or patches no harness. The prohibition in the typed proposal
interface narrows to: no scheduler, subagent, or vendor surface is
load-bearing *for validity*.

### D2 — Validity authority is unchanged

dsh, every plugin, program, session, tool call, model response, and proposed
program is a method carrying the literal
`untrusted_proposal_only_no_verdict_no_writer`. Nothing inside dsh can
construct a verifier receipt, identity, retained root, admission, release,
writer, or product state. Completion, verification, identity, and evidence
keep their owners and semantics and are reached only through the public
evidence bridge.

### D3 — The integration is TypeScript inside dsh; science stays Python

The integration is a pnpm workspace under `integrations/dsh/` of native
Cordis plugins: `bundle`, `worker`, `tools`, `policy`, `accounting`, and
`run-surface`. This is an explicit, bounded exception to ADR 0052's
Python-first control plane: control code that lives inside dsh follows dsh's
language because its guarantees (typed decisions, `restrict()`, `guard()`,
effect disposal, replayable presenters) exist only there. The run manifest
and program manifest are language-neutral JSON. The Python worker
`autotqft.dshworker` and every scientific owner remain Python.

### D4 — One Python worker per session over stdio JSON-RPC

The `worker` plugin spawns `python -B -m autotqft.dshworker` once per session
through `ctx.subprocess`, speaks newline-delimited JSON-RPC, and disposes it
to quiescence with the plugin. The worker dispatches program verbs to
`autotqft.search.programs.<name>` modules and routes validation through the
public evidence bridge. It opens the run root read-write, the checkout
read-only, and nothing else, and it exposes no verb that could write
scientific state. A raising verb becomes a typed `isError` tool result
without traceback bytes; tracebacks stay in the worker ledger.

### D5 — Programs are manifests; tools and policy derive from them

A program is `program.json` conforming to `autotqft-program@v1`
(`integrations/dsh/contracts/`): one coordinate, a firewall class, an output
profile, constructor state, a denominator, theorem dependencies, worker verbs
with Python module and function and an output schema, and the dsh tools the
program may see. The `tools` plugin derives one `defineTool` per verb; the
`policy` plugin derives the visible set, denials, and budget. Verb outputs are
record ids, run-root paths, typed outcomes, and identity status; exact
bytes stay in the run root. Where a constructor is absent or the output
leaves the qualified verifier domain, the verb returns the typed nonresult
`unsupported` with a reason.

### D6 — Native firewall and budget

Proposing runs use an empty scratch workspace. The bundle disables base
rows for shell, filesystem, search, web, subagents, and workflow. The
`policy` plugin restricts the visible tools to the program's allowlist,
denies on `tools/pre-execute` any call outside it, any verb whose firewall
class exceeds the program's, and any validation beyond budget, and makes the
first two monotonic with `ctx.tools.guard()`. Budget counters are plugin
state checkpointed to the run root and never resumed. A run starts only
after a canary denial proves the policy is active.

### D7 — The run surface is a dsh profile; the manifest is written last

A TypeScript launcher in the workspace prepares a fresh `DSH_HOME`, the
profile, the route, an empty workspace, and the run root, refuses to run
outside a named `tmux` session, and execs
`dsh --profile autotqft-run "<task>"`, which boots base, the bundle, and the
run surface with startup-only patches and telemetry disabled. The `accounting` plugin folds durable
session events and tool results into a ledger; the worker keeps a ledger by
candidate id; the run surface joins them, copies the session JSONL, writes
`autotqft-dsh-run@v1` last, and deletes the per-run `DSH_HOME`. Method labels carry the feedback-round
count and configured tools; yield is compared only within one label, and
verifier CPU is reported separately. Ledger disagreement is the typed
terminal `accounting_mismatch`; bundle or manifest digest drift is
`profile_drift`. `autotqft-web` is exploratory, reads only a frozen snapshot with
external-source data removed, and is never accounted.

### D8 — Model route

No DeepSeek model is used. The route is the operator's relay through
`llm-pi-ai` (`anthropic-messages`, and `openai-completions` when configured)
declared in `$DSH_HOME/settings.yaml`; the manifest records route and model.

### D9 — Model-proposed programs are quarantined files

`propose_program` writes a manifest, skill, and Python source under the run
root. dsh loads nothing from there, the dynamic Cordis toolset is not
mounted in any science profile, and a human moves the proposal into the
repository as ordinary reviewed source with lifecycle and tests.

### D10 — The standalone S1 runner is retained as an independent control

`autotqft.search.pointed_bicharacter_proposer` stays claim-scoped as the
only tool-free calibration arm and the independent request implementation.
The dsh finite-symmetry LLM arm runs with tools on and is a distinct method
label; a focused control requires its task prompt and stratum bytes to equal
the standalone runner's, while its system prompt necessarily differs.

### D11 — Scheduling and layout

Phases 1 through 3 of the requirements plus free exploration and
`propose_program` from Phase 4 are scheduled toward the MVP, as a secondary
lane behind P1-A and P1-R; the MVP acceptance demo is fixed in the
requirements. The architecture gains an `integrations/dsh` row outside the
stage table; the lifecycle inventory classifies `.ts` sources; the ordinary
gate runs the workspace tests as one G1 entry only when `integrations/dsh`
changes; the yield report is a Python script under `scripts/`.

## Open human decisions

- npm scope `@autotqft/dsh-*` and worker module name `autotqft.dshworker`.
- Whether `ask_user_question` is denied in accounted runs (drafter: yes).

## Execution order

1. Accept or amend this record; close the open decisions.
2. Land the contracts and examples (done in draft) and the documentation
   tree under `integrations/dsh/`.
3. Land the pnpm workspace, bundle, worker, tools, policy, accounting, and
   run surface with the finite-symmetry program, the Python worker, the
   `.ts` lifecycle support, and the pin test in one increment.
4. Amend the typed proposal interface, architecture, install/operate,
   lifecycle inventory, and gate entries in the same change.
5. Run package tests, the Loader composition smoke, the S1 byte-equality
   control, the complete finite-symmetry vertical, privacy, lifecycle,
   entry-inventory, and gate-policy checks.
6. With the relay configured, run the four-slot calibration through
   `autotqft-run` and compare its manifest and retained roots with the
   standalone runner's historical artifacts.

## Completion conditions

Phase 1 is complete when: both contracts validate their examples and are
enforced by the worker and plugins; scripted mock-model tests with the real
registry pass and one real four-slot relay run produces a conforming
manifest with a visible canary denial and a demonstrated
`profile_drift`; the dsh finite-symmetry arm's task prompt and stratum bytes equal the
standalone runner's;
the ordinary gate passes with `.ts` sources classified; and documentation
names dsh as the single proposal host beside the direct stage entrypoints.

## Nonclaims

This record adopts a host and fixes contracts. It does not certify any
category, qualify or extend any verifier, choose a method share, establish
novelty, activate a writer, release a product, add a scheduler with validity
authority, or reprioritize running computations.

## Amendments (2026-09-07)

Recorded after the Phase 1 completion review; the decisions above are kept
as accepted, and the integration's decision log (`integrations/dsh/docs/DECISIONS.md`)
holds the details.

- D7: `autotqft-web` runs on an empty scratch workspace with no filesystem
  rows instead of a frozen snapshot of the checkout (decision 57); nothing
  born there is accounted or source-blind.
- D8: the OpenAI-compatible relay route speaks `openai-responses`, not
  `openai-completions` (decision 52).
- D11: the TypeScript tests are the claim-scoped G2 selector
  `g2-dsh-bundle-vitest`, not a conditional G1 entry (decision 47); the
  worker test, the S1 byte-equality control, the yield report test, and the
  allocation controller test are ordinary G0/G1 entries.
- D9 (2026-09-17): [ADR 0057](0057-experimental-execution-and-scoped-reuse-of-generated-methods.md)
  adds an experimental lane beside quarantine for the `method-development`
  program: a model-proposed method executes only inside the confined worker
  backend, its output enters the chain as data through the presented-scalar
  passthrough family, the worker alone qualifies a version, and reuse is
  scoped to an explicitly authorized method root (decisions 88 to 92).
  Quarantine and reviewed adoption into trusted source are unchanged.
- Completion conditions: the S1 byte-equality control is
  `prototype/autotqft/search/finite_symmetry_task_control_test.py` over the
  shared frozen request module (decision 73); `profile_drift` is
  demonstrated by the composition smoke's drifted overlay (decisions 74
  and 75); contracts are enforced at runtime by the worker and the registry
  (decision 70); evidence runs are launched inside named `tmux` sessions
  (decision 80).
