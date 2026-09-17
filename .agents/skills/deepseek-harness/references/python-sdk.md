# Python SDK (condensed from `python/README.md`, `python/sdk/README.md`, `docs/user/guide/python-sdk.md`, `python/sdk/src/deepseek_harness/api.py`, `packages/sdk/protocol/README.md` at `dsh-v0.1.2-rc.1`)

## Packages

| Dist / module | Role |
|---|---|
| `deepseek-harness-sdk` / `deepseek_harness` | high-level turns API and lower-level JSON-RPC client |
| `deepseek-harness-runtime-bin` / `deepseek_harness_runtime` | bundled `dsh` CLI executable and native sidecars, exact same version |

```sh
python -m pip install "deepseek-harness-sdk==0.1.2rc1"
```

Wheels exist for linux-x64, linux-arm64, macOS 14+ arm64 and x64, win-x64.
No system Node.js is needed to run; `pnpm` is needed only for
`dsh plugin` package management.

## API surface

```py
from deepseek_harness import DeepSeekHarness

with DeepSeekHarness(
    dsh_home="/abs/isolated-dsh-home",   # required, or non-empty DSH_HOME in the child env
    cwd="/abs/workspace",                # agent workspace; runtime_cwd selects the subprocess cwd
    provider="deepseek-official",
    model="deepseek-v4-flash",
    reasoning_effort="max",              # optional, adapter-owned identifier
    max_tokens=49_152,                   # optional per-request output cap
    profile="sdk",                       # or "sdk-minimal" or a custom profile with a JSON-RPC server row
    patches=("/abs/first.patch.yml",),   # ordered --patch overlays for this launch
    # base-URL and API-key override parameters also exist; prefer the DEEPSEEK_* environment variables
    env={},                              # extra child environment
    initialize_timeout_seconds=30.0,
    request_timeout_seconds=None,        # turns unbounded unless set
    shutdown_timeout_seconds=1.0,
    dsh_bin=None,                        # another dsh executable, same profile grammar
) as harness:
    result = harness.run("prompt text or content blocks", session_id="run-001")
```

`DeepSeekHarnessConfig` holds those fields. `DeepSeekHarness` starts lazily,
reuses the runtime until `close()`, exposes `client` (`HarnessClient`),
`start()`, `close()`, `start_session(session_id)` returning a `Session` with
its own `run()`. Reusing a harness and session id continues the durable
conversation.

`RunResult(session_id, final_response, finish_reason, events, notifications)`:
`final_response` is the last committed root-session assistant text in the
run's activity interval; `finish_reason` is the `kind` of the last root
`turn/end` (`completed`, `max-tokens`, `error`, or `None`); `events` holds
root-session events only; `notifications` holds root and known descendants in
wire order. A `turn/end` without a string `data.reason.kind` raises
`SdkProtocolError`. `on_notification` callbacks receive live notifications.

Initialization sends provider, model, reasoning effort, and max tokens; a
missing adapter, unavailable model, or unsupported effort fails before any
prompt runs. There is no complete-config fallback.

## Persistent customization

```sh
export DSH_HOME=/abs/isolated-dsh-home
dsh --profile sdk --dump-default-config >/dev/null      # initialize the shipped profile
dsh plugin --profile sdk add file:/abs/my-plugin-bundle  # install an out-of-tree bundle
```

The `file:` form installs into the profile package tree so peer imports
reach the bundled installation fallback. Edit
`$DSH_HOME/profiles/sdk/cordis.patch.yml` for persistent row changes or pass
`patches=` for per-launch changes. A custom `profile` must retain
`@deepseek-ai/dsh-sdk-app` or another `@deepseek-ai/dsh-sdk-jsonrpc-server`
row.

## JSON-RPC protocol (newline-delimited JSON-RPC 2.0 over stdio)

| Direction | Method | Payload |
|---|---|---|
| client→server | `initialize` | `InitializeParams` → `InitializeResult` (`serverInfo.name` is `deepseek-harness-sdk-runtime`) |
| client→server | `session/prompt` | `SessionPromptParams` → `SessionPromptResult { messageId }` (durable enqueue receipt, not a result) |
| client→server | `shutdown` | `{}` |
| server→client | `session.event` | every session event in the runtime, unfiltered |
| server→client | `session.status` | whole-agent `running`/`idle` transition |
| server→client | `subagent.started` | |
| server→client | `subagent.finished` | in-process runs only; may carry `lastAssistantMessage` |

Prompt content accepts durable content blocks plus
`{ type: "image", data, mimeType }`. Frames with both `id` and `method` are
requests, `id` alone responses, `method` alone notifications; malformed
lines are ignored; unknown methods answer `-32601`.

## Operational notes for autoTQFT

- Always pass an explicit fresh `dsh_home` under the machine-local work root
  and a disposable `cwd`; the SDK never discovers `~/.dsh`.
- The root session JSONL under `$DSH_HOME` is the durable record of every
  model-visible input and tool result; derive run accounting from it rather
  than from stdout.
- `sdk-minimal` pins `danger-full-access` and mounts no approval service.
  Use the full `sdk` profile with a custom bundle for gated runs.
