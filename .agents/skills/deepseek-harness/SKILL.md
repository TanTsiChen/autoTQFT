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
uses this one and contributes plugins, tools, skills, and hooks to it.

This skill records what was read from the pinned source checkout. The
reference files are condensed from the repository documentation at that
version. When a reference and the checkout differ, the checkout wins; update
the reference in the same change.

## Pinned version

| Coordinate | Value |
|---|---|
| Git tag | `dsh-v0.1.2-rc.1` |
| Commit | `a66e4702047846cdaa10c66c9d3df3951f5ea70d` (2026-09-03) |
| npm | `@deepseek-ai/dsh@0.1.2-rc.1` |
| PyPI | `deepseek-harness-sdk==0.1.2rc1` and `deepseek-harness-runtime-bin==0.1.2rc1` |
| Node | `^22.19.0 || >=24.0.0`; pnpm `11.7.0` via Corepack |
| Python SDK | `>=3.10`, `pydantic>=2.12,<3` |

Machine-readable copy: [references/pin.json](references/pin.json). The
source checkout lives outside the repository at the path named by
`AUTOTQFT_DSH_CHECKOUT` in `.autotqft/env.local`; never commit that path.
Newer tags exist (`dsh-v0.1.3-alpha.1` was one day later) and are not
published to npm or PyPI; do not float. Bumping the pin is a reviewed change:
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

- autoTQFT capabilities reach the model as **tools** through a Python MCP
  server mounted by `@deepseek-ai/dsh-mcp-client` rows in an autoTQFT bundle;
  tool names become `mcp__autotqft__<tool>`.
- Procedural knowledge reaches the model as **skills** under
  `.agents/skills/` (rank 200) or `.dsh/skills/` (rank 100); this file is one.
- Policy gates (source firewall, verifier budget, no-writer rules) run as
  **hooks** through `@deepseek-ai/dsh-hooks-claude-code` over a `hooks.json`,
  or as a native Cordis hook plugin on `tools/pre-execute`.
- Runs are driven headless (`dsh --profile <autotqft-profile> "<task>"`) or
  from Python through `deepseek_harness.DeepSeekHarness`; the session JSONL
  under `$DSH_HOME` is the accounting source for autoTQFT's run manifest.
- Scientific authority never moves: dsh proposes and requests, autoTQFT's
  completion/verification/identity/evidence owners decide.

Design and requirements for that integration live in `dsh/docs/` of this
repository, not in this skill.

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

- [references/architecture.md](references/architecture.md): Cordis, layers,
  turn flow, events, session log, core services, package map.
- [references/cli-profiles-config.md](references/cli-profiles-config.md):
  `dsh` commands and flags, `DSH_HOME` layout, environment variables,
  permission and sandbox modes, telemetry, `settings.yaml` provider routes.
- [references/python-sdk.md](references/python-sdk.md): install, the
  `DeepSeekHarness` API, `RunResult`, patches, the JSON-RPC method set.
- [references/extension-points.md](references/extension-points.md): tools,
  MCP client, skills discovery and format, hooks bridges, subagents,
  workflow, jobs, dynamic Cordis tools, headless runner.
- [references/plugin-authoring.md](references/plugin-authoring.md): the
  out-of-tree bundle manifest, patch file, minimal plugin, `defineTool`
  contract, and in-repo package invariants.
- [references/ecosystem.md](references/ecosystem.md): community skill packs
  and guides found on 2026-09-06, their licenses, and where they are stale.
