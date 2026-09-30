# Extension points relevant to autoTQFT (condensed from `docs/cookbook/extension-cookbook.md`, `docs/cookbook/adding-a-tool.md`, `packages/mcp/mcp-client/README.md`, `docs/subsystems/skills.md`, `packages/hooks/*/README.md`, `docs/subsystems/subagent.md`, `docs/subsystems/workflow.md`, `packages/extensions/tool-cordis/README.md`, `docs/tool-catalog.md` at `dsh-v0.1.2-rc.1`)

These are upstream capabilities, not the enabled autoTQFT tool roster.
The [project bundle](../../../../integrations/dsh/packages/bundle/cordis.patch.yml)
disables generic shell/filesystem/web/delegation/workflow tools and serves
the selected program through native plugins. Method research uses the
existing confined Python worker path, not runtime plugin installation.

## Feature → mechanism map (from the architecture)

| Goal | Mechanism |
|---|---|
| model provider | adapter on `ctx.llm` (`LlmAdapter` subclass via `registerAdapter`) |
| model-facing capability | `ctx.tools.register(defineTool(...))`; schema joins prompt assembly |
| per-session capability set | agent preset (`packages/preset`), service rows need an `isolate` realm |
| human command | `ctx.commands` |
| background work | `ctx.jobs.start(...)`; `job_list`, `job_output`, `job_kill` tools |
| filesystem policy | `ctx.fs` provider or `fs/*` listeners |
| process confinement | `ctx.sandbox` backend |
| intercept request/tool/turn | `agent/*`, `tools/*` events; `agent/turn-stopping` |
| model-facing context | `agent.inject()` |
| durable state | extend `SessionEventMap`, render and replay from the log |
| hooks (Claude Code or Codex config) | `dsh-hooks-claude-code`, `dsh-hooks-codex` bridges |
| MCP | one `dsh-mcp-client` row per server |
| skills | section plus tool registration; `inject()` skill content on invocation |
| scheduled tasks | `dsh-schedule` tools; timer fires `followup()` when idle |
| plugin hot reload | every registration is an effect, vendored HMR |

## Tools

Register with `ctx.tools.register(defineTool({ name, description, parameters,
output: { schema, render, presentationMeta? }, execute(args, exec) }))`.
Arguments are validated against the parameter spec before `execute`; the
canonical return value must match `output.schema` and is snapshotted as
lossless JSON; `output.render` produces model-facing content; throwing or an
invalid value means `isError`. Honor `exec.signal`. Use `exec.agent.inject()`
for durable follow-up context. Long work registers through
`ctx.jobs.start({ kind, label, owner: exec.agent, run })` and returns
`{ kind: 'background', jobId }`. Raw JSON-Schema `ToolDefinition`s are
accepted directly (how MCP tools arrive). Policy lives outside the tool:
`tools/pre-execute` returns `allow`, `deny { reason }`, or `ask`;
`ctx.tools.guard()` is a monotonic final deny; `tools/execute` wraps
dispatch; `tools/post-execute` transforms; `tools/result` observes.
`presentCall`/`presentResult` must be pure.

PTC mode (`DSH_TOOLS_MODE=ptc|both`): the model writes code that calls
`await tools.<name>(args)`; calls re-enter the guarded pipeline; the outer
`run_code` result is logged.

Shipped tools (`docs/tool-catalog.md`): `bash`/`pwsh` (sandboxed, with
`run_in_background`), persistent `bash`, `str_replace_editor`, `read`,
`write`, `edit`, `read_image`, `glob`, `grep`, `web_search`, `web_fetch`,
`terminal_*`, `subagent`, `subagent_fork`, `list_subagent_models`,
`send_message`, `interrupt_agent`, `list_agents`, `job_*`, `todo_write`,
`workflow`, `ralph`, `skill`, `session_*` query tools, `create_goal`,
`get_goal`, `update_goal`, `schedule_*`, `lsp`, `ask_user_question`,
`exit_plan_mode`, `run_code`, and the opt-in `cordis_*` toolset.

## MCP client (`@deepseek-ai/dsh-mcp-client`)

One row per server; tools register as `mcp__<serverName>__<tool>`; only
tools are bridged, not resources or prompts. `serverName` matches
`[A-Za-z0-9_-]{1,32}`.

Each server command is trusted executable code outside the agent sandbox;
nothing is enabled by default. The CLI ships the client package as a
dependency for patch layers. autoTQFT implements no MCP server and needs no
MCP bridge for its existing scientific programs. If a separate integration
actually requires one, use the
[pinned upstream configuration](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/packages/mcp/mcp-client/README.md),
not a hypothetical autoTQFT server command.

## Skills

Provider registry `ctx.skills`; local provider scans, in rank order:
`<projectRoot>/.dsh/skills` (100), `<projectRoot>/.agents/skills` (200),
`Config.customSkillDirs` (300), `<dshHome>/skills` (400),
`<agentsHome>/skills` (500), bundled (600). Project root is the nearest
ancestor with `.git`. Skill names are kebab-case; a skill is
`<name>/SKILL.md` or a flat `<name>.md`; no recursive discovery. Frontmatter
needs at least `name` and `description`; the model catalog shows only those
two. Chokidar watches roots; model `write`/`edit` of catalog-relevant paths
invalidates the catalog. The `skill` tool injects the body on invocation.
The same `SKILL.md` format is read by Claude Code, Codex, and dsh.

## Hooks bridges

`@deepseek-ai/dsh-hooks-claude-code` mounts a Claude Code `hooks.json` (or a
settings file's `hooks` key); `@deepseek-ai/dsh-hooks-codex` mounts a Codex
`hooks.json`. Only command hooks run (`http`, `mcp_tool`, `prompt`, `agent`
handlers are skipped with a warning). Events: session start, prompt
submitted, before and after a tool runs, run about to stop, subagent start
and end (Claude Code only for the last two and for `ask`). Exit code 2
blocks with the stderr message shown to the model; any other exit code is a
non-blocking failure. A hook can attach context or force continuation.

```yaml
- name: '@deepseek-ai/dsh-hooks-claude-code'
  config:
    configPath: ./.claude/hooks.json
    pluginRoot: ./.claude/plugins/my-plugin
```

Bespoke policy with no reference-tool equivalent belongs in a native Cordis
hook plugin on `tools/pre-execute`.

## Subagents and workflow

`ctx.subagents` is a named-provider registry: `spawn-in-process`,
`fork-in-process`, `acp`, `codex`, `claude-code`, `dsh-sdk`. `dsh-tool-subagent`
exposes one configured provider to the model; capability flags
(`agentOptions`, `outputSchema`, `depthLimit`, `toolFilter`, `persona`) are
checked before start and unsupported requests fail loud. The Codex and
Claude Code providers are separate optional bundles installed with
`dsh plugin`. `ctx.workflowEngine` runs a model-written orchestration script
(`meta { name, description, whenToUse?, phases? }`, `args`, `return`) in a
worker thread; result `stopReason` is `completed | cancelled | error`.
Experimental Agent Teams is a private opt-in seam.

## Dynamic Cordis tools (`@deepseek-ai/dsh-tool-cordis`)

Opt-in, not in any shipped tree; needs `@deepseek-ai/dsh-cordis-host-runner`.
Seven tools: `cordis_inspect_list`, `cordis_inspect_query`,
`cordis_inspect_self`, `cordis_define`, `cordis_run`, `cordis_stop`,
`cordis_undefine`. Model-written packages live only in process memory,
vanish on restart, never write repository files, and run with
bash-equivalent trust (the vm sandbox is not a security boundary). This is
the mechanism by which a model can extend its own runtime temporarily;
promotion to a real plugin is an ordinary development change.

## Headless runner

`dsh --profile headless "task"`: one fresh persisted agent, waits for
quiescence, prints the last non-empty assistant text, exit 0 on `completed`.
Config field `task` only. The invoking directory is the workspace root.
Suitable for scripted runs inside `tmux`; the session JSONL remains the
record.
