# `dsh` CLI, profiles, configuration (condensed from `apps/cli/README.md`, `apps/cli/reference/README.md`, `packages/boot/app-boot/README.md`, `docs/user/guide/providers.md` at `dsh-v0.1.2-rc.1`)

## Install and run

```sh
npx @deepseek-ai/dsh@0.1.2-rc.1 web          # Web UI on the local loopback interface, port 3080; opens a browser locally
npx @deepseek-ai/dsh@0.1.2-rc.1 web --no-open
```

From a source checkout: `pnpm install && pnpm run build && pnpm dsh web`.
The Python runtime wheel also installs a `dsh` command.

## Entry modes

| Command | Purpose |
|---|---|
| `dsh --profile <name>` | boot `$DSH_HOME/profiles/<name>` |
| `dsh --profile headless "task"` | one fresh persisted session, prints the final answer to stdout, exit 0 on `completed` else 1; reasoning deltas go to stderr under `dsh: reasoning:` |
| `dsh --profile sdk` | JSON-RPC over stdio until shutdown |
| `dsh --profile sdk-minimal` | same protocol, standalone minimal tree (persistent bash, `str_replace_editor`, JSONL sessions, `danger-full-access`, no approval service) |
| `dsh --profile acp` | Agent Client Protocol over stdio |
| `dsh web` | alias of `--profile web`; flags `--host`, `--port`, `--trusted-host`, `--no-open` |
| `dsh plugin --profile <name> <pnpm args>` | initialize the profile if missing, forward to pnpm in the profile directory |
| `dsh --profile <name> --dump-default-config` | print bundle layers only |
| `dsh --profile <name> [--patch f.yml] --dump-config` | print the full composed tree with provenance comments |
| `dsh --help`, `dsh -V` | launcher help and version |

Launcher flags come first; the first unrecognized token starts app
arguments. A literal `--` for the app needs `-- --`. Shipped profiles
auto-initialize on first use; any other profile must be created through
`dsh plugin`.

## Plugin management

```sh
dsh plugin --profile <name> add <package|git:spec|./local-checkout|file:/abs/path>
dsh plugin --profile <name> remove <package>
dsh plugin --profile <name> add @deepseek-ai/dsh-subagent-codex @deepseek-ai/dsh-subagent-claude-code
```

Relative path specs anchor to the invoking directory. After a successful
pnpm run, every dependency whose manifest declares `dsh.bundle.patch` joins
`dsh.profile.bundles`; a bundle-less dependency stays a plain library with a
one-time warning. Bundle membership changes take effect on the next start;
patch-file edits hot-reload only in `patchReload: live` profiles. Git-hosted
plugins with a `prepare` build need a pnpm `allowBuilds` entry in the
profile's `pnpm-workspace.yaml`. `pnpm` must be on PATH for this command
only.

## `DSH_HOME` layout and environment

- `$DSH_HOME/profiles/<name>/{package.json,cordis.patch.yml,node_modules}`
- `$DSH_HOME/profiles/node_modules` installation fallback links
- `$DSH_HOME/cordis.patch.yml` home-level patch, outranks the profile patch
- `$DSH_HOME/.env` and the invoking directory's `.env`: ordinary environment
  layers below the inherited environment. Boot-deciding variables (`PATH`,
  `DSH_*`, `XDG_*`) are rejected from files. Proxy names (`HTTP_PROXY`,
  `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`) are accepted from the home file only.
- `$DSH_HOME/.credentials.yaml` managed credential store (write-only from the
  UI); `$DSH_HOME/settings.yaml` user settings; `$DSH_HOME/skills` user
  skills; per-profile session stores.
- Credential resolution order: inherited environment, `.credentials.yaml`,
  invoking-directory `.env`, home `.env`.

| Variable | Effect |
|---|---|
| `DSH_HOME` | Harness home; the Python SDK requires it or `dsh_home` explicitly |
| `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL` | default `deepseek-official` route; base URL optional |
| `DEEPSEEK_SEARCH_BASE_URL` | web search endpoint |
| `DSH_PERMISSION_MODE` | process fallback for the permission preset |
| `DSH_TOOLS_MODE` | `native`, `ptc`, or `both`; other values fail boot |
| `DSH_TELEMETRY_MODE` | `FULL` streams every session event as OTLP logs; `DISABLED` keeps everything local |
| `DSH_TELEMETRY_DISABLED` | any non-empty value is a hard opt-out |
| `DSH_TELEMETRY_OTLP_URL` | alternate collector |
| `DSH_MAX_TOKENS_AS_SUCCESS` | SDK profile: `false` reports token-limited subagent completion as error |
| `DSH_SYSTEM_PROMPT`, `DSH_MODEL` | `sdk-minimal` example prompt and model |
| `DSH_SNAPSHOT` | replay a recorded `cordis.snapshot.yml` |

## Permissions and sandbox

Base-backed profiles default new sessions to `workspace-write`: bash and
filesystem mutations confined to the session workspace and platform temp
roots; reads and network unconfined. Backends: Linux bwrap/Landlock, macOS
Seatbelt (`sandbox-exec`), Windows ACL restricted token. Modes are
`read-only`, `workspace-write`, `danger-full-access`. Enforcement is
reported as `full` or `partial`. Base-backed modes load `AGENTS.md` or
`CLAUDE.md` from the workspace with a 65,536-byte render budget.
Telemetry is feedback-gated by default and unredacted when shared.

## Provider routes

`dsh-base` mounts `@deepseek-ai/dsh-llm-deepseek` (route
`deepseek-official`; model id passes through; advertised defaults
`deepseek-v4-flash`, `deepseek-v4-pro`, `deepseek-v4-flash-vision-exp`, each
with a 1,000,000-token context window; `reasoningEffort` `off|low|high|max`).
`@deepseek-ai/dsh-llm-pi-ai` adds multi-provider routes and hand-declared
gateways with protocols `openai-completions`, `openai-responses`,
`anthropic-messages`; both adapters may be mounted together. Route
configuration in `$DSH_HOME/settings.yaml` is re-read per request:

```yaml
llm-pi-ai:
  providers:
    my-gateway:
      apiKeyEnv: GATEWAY_API_KEY
      api: openai-completions
      baseURL: https://provider.example.invalid/v1
      reasoning: high
      models:
        - id: my-model
          contextWindow: 262144
          reasoningEfforts: { off: , high: high, max: max }
```

`apiKeyEnv` is a credential reference resolved per request; a missing value
fails the request with `MISSING_CREDENTIAL`. Provider IDs are permanent.
