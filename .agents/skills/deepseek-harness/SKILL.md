---
name: deepseek-harness
description: Facts and operating rules for DeepSeek Harness (dsh), the pinned external agent harness autoTQFT builds on. Use whenever a task mentions dsh, DeepSeek Harness, Cordis plugins, dsh profiles/bundles/patches, the deepseek-harness Python SDK, MCP-in-dsh, dsh skills or hooks, or the autoTQFT dsh integration. Load before designing or reviewing anything that touches dsh; never answer dsh questions from memory.
---

# DeepSeek Harness (dsh) for autoTQFT

dsh is an open-source agent harness by DeepSeek AI, MIT licensed, in
developer preview with explicitly announced compatibility-breaking changes.
It is a TypeScript/Node application on the Cordis plugin framework where every
part of the product, including the model adapter, tool registry, session log,
and agent loop, is a replaceable plugin. autoTQFT does not build a harness; it
uses this one through native plugins, program tools and skills.

This skill records the pinned upstream behavior and the actual project
integration. References keep the boundaries needed here and route detailed API
questions to that revision's source. When a reference and the selected source
differ, the source wins; correct the reference without inventing project
capabilities from an upstream service catalogue.

## Pinned version

| Coordinate | Value |
|---|---|
| Git tag | `dsh-v0.1.2-rc.1` |
| Commit | `a66e4702047846cdaa10c66c9d3df3951f5ea70d` (2026-09-03) |
| npm | `@deepseek-ai/dsh@0.1.2-rc.1` |
| PyPI | `deepseek-harness-sdk==0.1.2rc1` and `deepseek-harness-runtime-bin==0.1.2rc1` |
| Node | `^22.19.0 || >=24.0.0`; pnpm `11.7.0` via Corepack |
| Python SDK | `>=3.10`, `pydantic>=2.12,<3` |

Machine-readable copy: [references/pin.json](references/pin.json). Reuse an
existing external source checkout when available; the optional local
`AUTOTQFT_DSH_CHECKOUT` setting may name it. If unavailable, read the declared
revision's upstream files directly; do not create a retained checkout merely
to read documentation or mistake an unset path for the current repository.
Keep machine-local paths out of commits. Do not float to another version.
Bumping the pin is a reviewed change:
re-read the diff of every reference source, update the references, and
re-run the autoTQFT dsh integration checks.

## Mental model in ten lines

1. A running dsh is a **plugin tree** composed at boot from ordered layers.
2. A **profile** is a directory under `$DSH_HOME/profiles/<name>` naming an
   ordered list of **bundles** plus the user's own `cordis.patch.yml`.
3. A **bundle** is an npm package whose `package.json` declares
   `dsh.bundle.patch`, a YAML patch that inserts or replaces plugin rows.
4. Layers apply in order: each bundle patch, the profile patch, the home
   patch, then `--patch` overlays. Later layers win per row and a patch
   replaces a row's whole `config`.
5. A **plugin** is a module exporting `apply(ctx)` with optional `name`,
   `inject`, and `Config`; every registration is a reversible effect.
6. Plugins talk through **services** on `ctx.<key>` and **typed events**
   (`emit`, `waterfall`, `parallel`, `serial`, `bail`).
7. **Model-visible means logged**: anything a model request sees is derived
   from the append-only session JSONL log.
8. Shipped profiles: `web`, `headless` (one-shot task), `sdk` (JSON-RPC over
   stdio), `sdk-minimal`, `acp`.
9. `dsh plugin --profile <name> add <pkg>` installs out-of-tree bundles with
   pnpm; `--dump-config` previews the composed tree without booting.
10. The Python SDK launches `dsh --profile sdk` as a subprocess and requires
    an explicit `dsh_home`; it never reads `~/.dsh` silently.

## How autoTQFT uses dsh

- autoTQFT is one out-of-tree npm bundle, `@autotqft/dsh-bundle`
  (`integrations/dsh/packages/bundle`), whose patch disables every base
  tool that reaches the shell, filesystem, web, subagents, or workflows and
  inserts native Cordis plugins: a Python **worker bridge** (one serial
  `autotqft.dshworker` per research run, independently owned by tmux, with
  short file-based admission/observation calls),
  **tools** derived from program manifests (`autotqft_<program>_<verb>`),
  a native **policy** (per-agent `restrict`, `guard`, `tools/pre-execute`
  denials, optional caller-selected count limits, an always-denied canary), and
  **accounting**. There is no MCP server and no hooks bridge.
  Releasing a DSH connection does not cancel accepted computation; the direct
  stdio entry remains available to synchronous callers.
- Procedural knowledge reaches the model as **skills**: one
  `.agents/skills/program-<name>/SKILL.md` per program. The launcher copies only
  the selected program skill into `$DSH_HOME/skills`, or the category
  skills for category free exploration, because the workspace is empty scratch.
  The bundle disables default skill discovery and automatic AGENTS/CLAUDE
  loading; the explicit copied directory is the only filesystem skill root.
- `method-development` (served alone or in free exploration) executes a
  model-proposed method inside the worker's confined execution backend and
  sends complete scalar or matrix N/F or N/F/R data directly to the shared exact
  verifier and independent proof writer, without construction-parameter or
  result-archive wrapping. Methods and research reports remain untrusted; the
  worker does not certify a method
  version or its declared domain. Local execution/revision and authorized
  prior-run source reuse use the existing
  [method program skill](../program-method-development/SKILL.md).
  `--method-roots` grants access to selected prior research, not inherited
  validity; every new category needs full verification. Generated code cannot
  install trusted tools, programs or constructors.
- Category profiles: `autotqft-run` (accounted one-shot surface that writes
  `autotqft-dsh-run@v1` last) and `autotqft-web` (the dsh browser surface
  with the `autotqft` agent preset and approval-gated validation).
  Their source-blind tool roster is a selected research exposure, not the
  whole theory package. An omitted total count limit adds none; explicit
  experiment allocations and validation limits remain independent. Per-call
  batch bounds and actual execution grants still apply. For ordinary files
  and direct mathematical calls use `autotqft-files`/`research-files` or an
  external research host with its explicitly selected environment and tools.
  This is not permission to expose held-out data or install trusted code.
- `autotqft-files` is a file/command adapter without a scientific Worker or
  category slot accounting. The operator selects ordinary inputs, writable
  research workspace and read-only runtimes. On macOS, child execution is
  permitted from the workspace and granted runtimes; descendants inherit
  the same file/network confinement. Linux uses qualified bubblewrap. A
  file grant alone does not qualify the environment; test actual native tools.
  `pause` schedules later research review; `finish` delivers a scoped report,
  possibly unresolved, without scientific acceptance or cancelling commands.
- `autotqft-lattice` serves only `lattice-proposal`: prepared-input retrieval,
  draft authoring, definition checks, frozen versions and proposer responses.
  Its worker also serves public arXiv search/fetch and confined Python proposal
  calculations through `lattice_research`. General base tools stay disabled.
  The first calculation backend is macOS Seatbelt with denied private reads,
  network and child processes; this is separate from the pinned DSH sandbox's
  write-only confinement. Other platforms return unavailable. These diagnostics
  do not become independent checks or qualified numerical evidence.
  Category slot/allocation controls are inapplicable; lattice outcomes occupy
  their own run-manifest field. This tool boundary does not establish an OS
  sandbox or numerical input isolation. See the repository's lattice
  proposer design and operating commands for the current qualification scope.
- `autotqft-numerical`/`numerical-study` is recovery-only for already admitted
  Study work. It may inspect, collect, review or retry the same original job;
  it does not admit fresh Study research, experiments or measurements. New
  numerical research uses ordinary physical files and the independent
  numerical package. Scientific input isolation and target-aware comparison
  remain with their respective consumers, not a category profile or quota.
- `autotqft-operator` serves only the web-only `operator` role: a current-format
  inventory over directories of run roots, a fixed transition table that prepares
  the next role's input through the existing prepared-task writers, and a
  `dispatch` verb that the policy always routes to the approval panel (`ask`);
  after Allow once it starts `launch.js` for that role in a fresh tmux session.
  It composes only in ask mode, writes no run manifest, passes no free text to a
  blind role, and dispatched roles inherit the launch's route/model/effort and
  `--patch` overlay. The pinned tool DSL refuses an `enum` parameter without a
  declared `type`; `operator-role.smoke.test.ts` compiles the operator verbs.
- `--route openai-codex` optionally mounts a read-only local Codex login source
  for the existing pi-ai provider. Home selection stays in the local environment;
  this imports no Codex agent context and copies no auth into DSH. Model/effort
  and any backup-account order are local choices. See the operating guide.
- Scientific authority never moves: generated methods and findings remain
  untrusted; qualified checkers decide only their declared propositions.
  Complete category validity, scoped equivalence, novelty and physical
  qualification remain different claims. The exact verifier does not decide
  novelty; an agent may research and report its evidence and limitations.

Design, requirements, and guides live in `integrations/dsh/docs/` of this
repository, not in this skill.

## Facts verified against the pinned checkout during the integration

- A hand-declared `llm-pi-ai` route with an explicitly empty `models: []`
  makes dsh refuse the whole settings section without a diagnostic; the
  first request fails with `NO_ADAPTER`. Emit a route only with a model.
- The OpenAI-compatible protocols use the official SDK: `openai-completions`
  appends `/chat/completions` to `baseURL`, `openai-responses` appends
  `/responses`. A model entry may declare `reasoningEfforts {level: wire}`;
  `agent-default-model.reasoningEffort` selects one and the agent carries it.
- A non-insert patch row whose `name` differs from the target row's name is
  skipped with a `patch: name mismatch ... skipping` warning; override rows
  by `config` or `disabled`, never by renaming.
- `ctx.tools.restrict()` is agent-scoped only: apply it on
  `agent/session-start` through `agent.ctx`. `ctx.tools.guard()` and
  `tools/pre-execute` are global. `tools/pre-execute` may return `ask`,
  which the web surface routes to its approval panel ("Waiting for
  approval", buttons "Allow once" and "Reject").
- The value-schema DSL of `defineTool` rejects `minimum`/`maximum` and
  similar keywords; project parameters onto `type`, `description`, `enum`,
  `items`, `properties`, `additionalProperties`, `default`, `examples`.
- The `timeout-policy` guard only affects tools that declare `timeoutMs`;
  an undeclared tool is never cut off by it.
- The web bundle disables the base per-agent tool rows and composes each
  session's agent from a preset (`$DSH_HOME/.agent-presets/<id>/agent.cordis.yml`;
  `agent-presets.default` names it). Root-registered tools stay visible to
  every agent. The web bundle prints one `dsh web:` line with a one-time
  token; `--no-open` suppresses the browser. Session-log export exists in the
  UI. The composer is a `div role=textbox` whose accessible name is the
  placeholder; the stop control is "Stop generating"; the first visit shows
  an onboarding notice with a "Continue" button.
- `ctx.subprocess.spawn` puts the child in its own process group; killing
  the parent's tmux session does not stop it. A child that shares a
  standard descriptor can flip it to `O_NONBLOCK` for the parent too.
- The Loader resolves profile packages with `nodeLinker: hoisted`, so a
  bundle's transitive plugin packages are resolvable from the profile.

## Rules when working with dsh in this repository

- Read the pinned checkout, not the live `master`, and cite paths with the
  tag. The public docs site renders client-side and returns nothing to
  fetchers; use the in-repo `docs/` tree.
- Treat `SAFETY.md` as binding: dsh executes model-generated commands and
  loads third-party plugins. Run it with an isolated `DSH_HOME`, an isolated
  workspace, least privilege, and never with autoTQFT's canonical data as the
  writable workspace.
- Credentials come from the environment or `$DSH_HOME/.env`
  (`DEEPSEEK_API_KEY`, optional `DEEPSEEK_BASE_URL`); never commit them and
  never echo them. autoTQFT's own provider variables stay in
  `.autotqft/env.local`.
- Telemetry is feedback-gated by default and has no redaction; set
  `DSH_TELEMETRY_DISABLED=1` for scientific runs.
- Third-party dsh plugins are unaudited executable code. Read the source
  before adding one to a profile.
- Do not vendor dsh source into this repository. Pin, install, and reference.

## Reference routing

Load only what the task needs.

- [references/architecture.md](references/architecture.md): upstream composition
  versus the actual project launcher, worker, scientific owners and accounting.
- [references/cli-profiles-config.md](references/cli-profiles-config.md):
  inspect the selected CLI/configuration; project run commands, local settings
  and permission boundaries versus upstream profile options.
- [references/python-sdk.md](references/python-sdk.md): optional upstream SDK
  entrypoints and lifecycle; not a second current project runner or release task.
- [references/extension-points.md](references/extension-points.md): tools,
  MCP client, skills discovery and format, hooks bridges, subagents,
  workflow, jobs, dynamic Cordis tools, headless runner.
- [references/plugin-authoring.md](references/plugin-authoring.md): the
  out-of-tree bundle manifest, patch file, minimal plugin, `defineTool`
  contract, and in-repo package invariants.
- [references/ecosystem.md](references/ecosystem.md): community skill packs
  and guides found on 2026-09-06, their licenses, and where they are stale.
