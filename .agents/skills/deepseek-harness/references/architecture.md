# dsh architecture (condensed from `docs/architecture.md`, `docs/cordis-primer.md`, `AGENTS.md` at `dsh-v0.1.2-rc.1`)

## Cordis in five ideas

- A plugin is an object implementing `apply(ctx)`: a function with optional
  `inject` and `Config` fields, an object with an `apply` method, or a
  `Service` subclass. Function plugins have no default export; service
  packages default-export their service class.
- A context is a repository of services. A service claims a stable `ctx.<key>`
  (`ctx.tools`, `ctx.llm`, `ctx.sessions`); other plugins find services by key.
- `inject` declares required services; a plugin waits until they exist, so
  load order comes from dependencies, not list position.
- Typed events use TypeScript declaration merging. Dispatch modes: `emit`
  (observe, no return), `waterfall` (around-middleware, listeners must call
  `next()` to delegate), `parallel` (awaited fan-out), `serial` (awaited in
  order, returns), `bail` (stop at first bail value).
- Registrations are reversible effects through `ctx.effect()` or `ctx.on()`;
  unload and hot reload unwind them.

Loader configuration: `cordis.yml` and patch files are YAML lists of rows
`{ id?, name, inject?, config?, disabled? }`. `!!js` expressions are allowed
under `config` and `disabled` only (`!!js process.env.X`,
`!!js ctx.someService.value`); other metadata stays literal.

## Profiles, bundles, layers

- A profile lives at `$DSH_HOME/profiles/<name>` with `package.json`
  (`dsh.profile.bundles`, `dsh.profile.patchReload: live|startup`, pnpm
  dependencies) and `cordis.patch.yml`.
- A bundle is an npm package with `dsh.bundle.patch` pointing at its patch.
- In-box bundles: `@deepseek-ai/dsh-base` (model adapters, tools,
  persistence, sandbox and approval policy, settings, credentials,
  telemetry), `dsh-web-app`, `dsh-headless`, `dsh-sdk-app`, `dsh-acp-app`,
  and the standalone `dsh-sdk-minimal` (does not apply base).
- Layer order over an empty root: each bundle patch in profile order, the
  profile `cordis.patch.yml`, the home `$DSH_HOME/cordis.patch.yml`, then
  `--patch` overlays in argv order. Later wins per row; a patch replaces the
  targeted row's entire `config` (restate every kept key) or inserts rows.
- `web` uses live patch reload; `headless`, `sdk`, `sdk-minimal`, `acp`
  apply layers once at startup. Custom profiles default to live.
- Only `dsh --profile <name>` launches supported Node applications. Package
  bins, demos, and direct in-process mounting are not launchers.

## Core services

| Package | Owns | `ctx` key |
|---|---|---|
| `core/session` | append-only `SessionEvent` log and in-memory store | `ctx.sessions` |
| `core/system-prompt` | prompt-section and tool-schema assembly | `ctx.systemPrompt` |
| `core/tools` | scoped tool registry and guarded execution pipeline | `ctx.tools` |
| `core/agent` | `Agent` interface, live registry, `agent/*` events | `ctx.agents` |
| `core/agent-loop` | default driver | `ctx.agentLoop` |
| `core/scope` | per-agent scoped registration | library |
| `llm/llm` | message and stream vocabulary plus adapter seam | `ctx.llm` |
| `webhook/webhook` | authenticated delivery dispatch | `ctx.webhookRuntime` |

Other seams named in the extension map: `ctx.shell` (bash executor),
`ctx.terminals` (persistent PTY), `ctx.subprocess`, `ctx.fs`, `ctx.sandbox`,
`ctx.commands` (human slash commands), `ctx.jobs` (background work),
`ctx.subagents`, `ctx.workflowEngine`, `ctx.skills`, `ctx.goals`,
`ctx.compaction`, `ctx.approval`, `ctx.userQuestions`, `ctx.sessionTitle`,
`ctx.sessionProjections`, `ctx.dynamicCordisRunner`, `ctx.cordisInspect`.

## Event domains

- Session events: durable facts appended to the log and broadcast through
  `session/event`. `turn/*`, `step/*`, `user/message`, `assistant/message`,
  `assistant/attempt`, `tool/call`, `tool/result` are durable.
- Agent events (`agent/*`): live interception with an `Agent` handle:
  `agent/session-start`, `agent/pre-step`, `agent/request`, `agent/assistant-stream`,
  `agent/request-error`, `agent/turn-stopping`.
- Capability events attach policy to seams: `fs/*`, `tools/*`, `telemetry/*`.
- Waterfalls: `agent/pre-step`, `agent/request`, `llm/stream`,
  `tools/pre-execute`, `tools/execute`, `tools/post-execute`. Listeners must
  call `next()` to delegate. `agent/turn-stopping` is serial with no `next()`.
- `tools/result` observes the immutable final outcome. `ctx.tools.guard()`
  adds a monotonic final denial. `ctx.tools.restrict()` filters the visible
  tool set consistently across presentation, lookup, and execution.

## Turn flow

A step is one model request plus the tools it calls; a turn is zero or more
steps. Sequence: `turn/start` → claim input → assemble prompt sections and
tool schemas → `agent/pre-step` (may rewrite or reject) → `step/start` →
append `user/message` → derive model history from the log → `agent/request`
→ `llm/stream` → `agent/assistant-stream` → `assistant/message` or
`assistant/attempt` → `tool/call*` → `tools/pre-execute` → `tools/execute` →
`tools/post-execute` → `tool/result*` → `step/end` → next step or
`agent/turn-stopping` → `turn/end` (`data.reason.kind` is `completed`,
`max-tokens`, `error`, ...).

Input reaches the driver through one inbox: `agent.followup()` wakes it,
`agent.steer()` steers, `agent.inject()` appends durable context that the
next admitted request sees but does not wake an idle agent.

## Session log invariant

Model-visible means logged. `deriveMessages()` projects model history from
the log; forks, resume, transcripts, telemetry, and persistence derive from
durable settlements. A new model-visible input requires a new session event
type in `SessionEventMap`. JSONL sessions live under `$DSH_HOME` per profile
(`session.jsonl[.zstd]` for v0, `session.vN.jsonl[.zstd]` afterwards); a
newer generation is published beside the source, never in place.

## Package groups (`packages/<group>/<pkg>`, npm `@deepseek-ai/dsh-<pkg>`)

`core`, `api`, `typert`, `llm` (`llm-deepseek`, `llm-pi-ai`), `e2b`, `shell`,
`subprocess`, `terminal`, `fs`, `lsp`, `skill`, `web`, `compaction`,
`context`, `subagent` (`spawn-in-process`, `fork-in-process`, `acp`, `codex`,
`claude-code`, `dsh-sdk`), `bundle`, `workflow`, `webhook`, `todo`, `plan`,
`preset`, `guard`, `extensions` (`tool-cordis`, `cordis-host-runner`),
`hooks` (`hook-protocol`, `hooks-claude-code`, `hooks-codex`), `session`,
`identity`, `settings`, `credentials`, `acp`, `interaction`, `boot`, `sdk`
(`protocol`, `client`, `server`), `mcp` (`mcp-client`), `jobs`, `schedule`,
`sandbox`, `experimental`, `support`, `util`. `vendor/` holds pinned Cordis
source; `python/` holds the SDK and runtime wheel; `native/` the Landlock
addon; `apps/cli` the `dsh` launcher; `apps/web` the browser client.

## Capability seams

A seam has three roles: Service Definition (interface), Service Provider
(implementation), Consumer (often a model-facing tool). Swapping one provider
moves the whole product: pointing filesystem and subprocess providers at a
remote sandbox moves Bash, PTY, and LSP with them. A capability is complete
only with all three roles.
