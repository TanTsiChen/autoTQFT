# Move results safely

[Running and resuming large calculations](../execution.md) · [Documentation](../../README.md)

## Safe-copy rule

Run a known-long task from one clean, immutable checkout or equivalent frozen
snapshot. Keep its output outside the checkout and keep the primary `main`
worktree available for development. Reuse a suitable immutable source and
qualified environment across compatible runs before creating another copy;
give each run its own writable output root. A different source or environment
needs its own explicit qualification, not a default copy of every runtime.
Treat reused dependency installations as read-only. Before an install or
upgrade, resolve environment and dependency-directory symlinks and identify
their owner; a local `node_modules` name may refer to another session's shared
installation. Use a separate owned installation when dependencies must change,
or coordinate the shared update before writing to it.
Store the sole frozen snapshot under persistent local work storage, for example
`$AUTOTQFT_WORK/checkouts/<task>-<commit>`. Do not use a system temporary
directory for the only copy of a known-long task's checkout; temporary
checkouts are reserved for bounded disposable gates and probes.

After loading machine-local configuration inside a safe copy, resolve and
check `AUTOTQFT_DATA`, `AUTOTQFT_WORK`, `JULIA_DEPOT_PATH`, and
`JULIA_VERIFY_PROJECT` explicitly. Each must name the intended existing
external directory or that safe copy's Julia project; a path derived from the
primary worktree's current directory is not a valid binding.

Before launch, record:

- exact commit and clean tree;
- task name and complete command;
- frozen inputs and fresh output root;
- expected result/root artifact;
- progress source and watcher command;
- local resume boundary, if one exists; and
- measured CPU/memory concurrency budget.

Use the existing launcher, log and task record for this information; a separate
report or complete run for every development version is not required. Retire
superseded self-owned experiments under the
[rapid-iteration boundary](../../../PROJECT_CONTINUITY.md#isolate-heavy-work).

Do not remove the checkout until all worker, verifier, replay, and terminal
assembly consumers have finished. Check process commands, working directories,
and `tmux` panes before cleanup.

Receiving a reviewed tool repair does not require editing a running source.
At an idle boundary, select a suitable immutable reviewed successor for future
calls, reuse the qualified environment, and check affected positive, adverse,
operational-failure and original-read behavior. Give the researcher the actual
selected path and supported call. Keep producing sources and original records
recoverable; an old script's hardcoded path does not select the new tool. A
better diagnostic cannot recover an old discarded exit status or by itself
justify restarting an expensive scientific nonresult.

For an external research host's stalled native goal, inspect its terminal event
and actual live/retained work before resuming. Distinguish inference failure
from missing input, permission, resource decisions, trusted-tool repair and an
explicit user stop. Use the existing host continuation with the same selected
model/account and workspace; do not edit its goal database, duplicate admitted
work or install a theory supervisor. An authorized bounded retry is not a
general recovery qualification. Persistent or unknown failure needs an
actionable report, not an unlimited loop; a live PID does not prove progress.

For a native Codex research entry, the optional project-owned
[`inference_wait.py`](../../../integrations/codex/inference_wait.py) forwards inference
through its supported HTTP/SSE provider interface. Select the original inference
base URL explicitly; do not replace an existing gateway or account endpoint by
guessing a default:

```sh
python integrations/codex/inference_wait.py \
  --upstream "$AUTOTQFT_INFERENCE_BASE_URL" \
  -- codex -C "$AUTOTQFT_RESEARCH_WORKSPACE"
```

The wrapper owns a loopback forwarder for that native process. It uses a private
native TUI host, forwards request/response bytes without inspecting scientific
content, and never changes goal state, launches tools or resubmits calculations.
The default OpenAI entry uses a custom provider with native OpenAI authentication,
because the built-in provider cannot be overridden. Model selection and the
existing native login remain unchanged. An existing custom Responses provider
can be selected with `--provider`; its authentication configuration is retained.
The adapter selects that provider as well as its waiting endpoint. Supply the
provider selection through `--provider`, not a second native `model_provider`
command-line override; model, permissions and other native settings remain native.
Ordinary `codex app-server --stdio` and `codex exec` entries are also supported.
Do not supply conflicting native transport overrides or attach a remote host.

Before forwarding HTTP 500/502/503/504 or connection reset/refusal/timeout, this
entry waits 10, 20, 40, then 60 seconds on consecutive inference failures. A
successful HTTP inference response resets this wait; a longer `Retry-After`
remains binding. The forwarder makes exactly one upstream call per incoming
request. The native streaming retry loop remains the sole retry owner, with
five retries by default; its nested HTTP retries are disabled to avoid multiplying
that allowance. `--retries` configures the native allowance. `--delay`, `--max-delay`
and `--timeout` configure pacing and the upstream socket timeout (300 seconds
by default). Native cancellation ends a pending wait. The final failure is also
paced before native exhaustion handling; waiting is not a success disposition.
Diagnostics contain status, timing and failure counts, not credentials or bodies.

Other HTTP errors, including quota/authentication errors and HTTP 429s,
pass through without added waiting. Their native classification and retry policy
are unchanged. After response headers have been delivered, this adapter never
replays the stream; native streaming recovery and user controls remain native.
Compaction and other endpoints are forwarded without this retry policy. The
entry selects SSE and does not implement a second WebSocket client. It does not
watch an already running session or reactivate an already blocked goal. See the
[native and project-caller qualification](../../reports/host-inference-backoff-2026-10-14.md).

---

[Running and resuming large calculations](../execution.md) · [Next · Export a study](export.md)
