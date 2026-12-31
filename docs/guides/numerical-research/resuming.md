# Resume a calculation

[Numerical research sessions](../numerical-research.md) · [Documentation](../../README.md)

## Resuming a session

The file host also continues the same native DSH conversation after an ordinary
pause, plain return or recoverable inference failure. Each invocation keeps a
fresh run directory and a `native-session.json` receipt with its session identity
and event offsets; the original private DSH home holds one growing log. It does
not copy every earlier transcript into each invocation. Keep that operational
home while this research is active. Completed scientific files and C jobs do
not acquire a dependency on the conversation. Invocations created before this
adapter have no native receipt and continue using their saved handoff.

For a direct continuation, select the unfinished file invocation with
`--resume-run`, the same `--file-config` grants, a fresh `--run-root`, and the
current review message. The launcher requires unchanged workspace and grants,
apart from the explicit operator [transport handoff](monitoring.md#transport-and-recovery).
Another role or input exposure starts a separate context. Prior tool results
are dated observations: inspect current jobs and changed files, and reread any
original needed for a scientific decision. The caller's attention schedule,
explicit-stop handling and original-job ownership remain unchanged.

The persistent caller, not the prompt, owns re-entry. `research_invocation.supervise`
honors the saved time across restart and without new output. A normal ordinary-file
response with neither pause nor validated delivery is scheduled again using
the configured fallback interval. Explicit interruption, nonretryable host
failure and final delivery remain separate outcomes. The [launcher command](monitoring.md#transport-and-recovery)
runs one invocation only: use the following caller or an equivalent persistent
caller for unattended research. Starting an invocation alone is not monitoring.
Pause notes are advisory: structured JSON notes are rendered as text. An invalid
attention record is retained with a visible diagnostic and uses the fallback
review interval; it must not strand research or bypass scientific delivery checks.
A pending record alone does not establish that its persistent caller is alive.
On restart, the file host honors a latest committed pause even if the outer
continuation checkpoint was not saved. A callback exception records
`stage_incomplete` before propagating its diagnostic; it does not leave an old
pending status or automatically retry scientific work. Process interruption
is recognized before reading auxiliary terminal metadata.

Keep that original caller running through a scheduled wait. Its local deadline
checks do not require outer model turns. Do not wrap it in a second polling loop
that emits an unchanged heartbeat to the model after every tool yield. Retain
monitoring in the caller's existing files; use the host's available wait/notification
facility to return for a result, error, due review or user intervention. If the
external tool host necessarily returns every yield to a model, record that as a
remaining host limitation; quieter output alone does not eliminate inference.
Do not use `--once` for unattended work unless its existing caller owns re-entry.
Quiet scientific commands still receive their selected reviews, and stopping a
monitor does not authorize stopping or resubmitting the accepted command.

## Job discovery and diagnostics

For routine original-job discovery, `research_job({})` returns compact fresh
observations for every authorized job, including failed and uncertain originals.
It keeps each script locator while omitting resource descriptions, successful
startup detail, duplicate telemetry and output tails. Status, failure diagnostics,
cost values and their qualifications remain visible; unknown cost is not zero. Select a returned name
for full metadata and output, or pass `details:false` with that name for a routine
status check without reading output. `names:[...]` selects a read-only batch of
returned original execution names, without enumerating other jobs or reading
output tails; it cannot combine with `name`, `stop` or `destination`.
`details:true` without a name or selected list returns full
inventory metadata without output tails. Stop or placement changes use detailed
inspection. `research_usage` retains complete execution-owned cost records and
accounting; these display choices do not cache state or alter original jobs.

Preparation, invocation and retained-result reading keep bounded failure details
in their existing local outcome records: `error_type`, `error_message`, and
available native `exit_code`, `errno` or `timeout_seconds`. A simultaneous
launcher failure is distinguished with the `launch_` prefix. Command arguments,
environment and stdout are not copied into these diagnostics. Native stderr and
validation messages may still identify private infrastructure; these operational
records are not public scientific products and require review before publication.
The details do not authorize retries or determine whether a remote action took
effect. Inspect the original prepared inputs and named work before re-entry;
continue completed numerical evidence through its original readers.

Both file and Worker hosts retain the same safe inference-cause facts. The
pinned pi-ai provider reports an undecorated `WebSocket closed <code>` failure
only when response completion was not observed. Selected transport/service
closures can therefore use bounded re-entry, including code 1000; this is not a
claim that every normal socket closure is a network outage. Protocol, payload,
policy, authentication and unclassified failures remain actionable. The
adapter preserves the original code and typed closure cause without retaining
raw provider diagnostics or changing the external provider implementation.
The exact unclassified Codex service-overload diagnostic likewise retains a
typed `service_overload` cause and uses the existing bounded server-error retry
path. An explicit conflicting status, authentication/quota code, decorated
message or other unclassified diagnostic does not acquire that retry authority.
The original `PI_AI_ERROR` code is preserved; no HTTP status is invented.
The retained numerical Worker caller also stops after five automatic follow-ups
in one consecutive inference-failure streak. A successful turn resets that
streak; a committed analysis or research pause takes precedence over exhaustion.
Exhaustion records that operator action is required, retaining the native cause
and original jobs. The shared receiver honors this disposition even when the
underlying failure class remains retryable. It persists `host_unavailable`
without a new retry deadline; restarting the outer caller does not renew the
Worker's exhausted allowance. Explicit `retry_inference=True` re-entry is
required after diagnosis. This bounds failed inference, not scientific research
turns or the lifetime of accepted commands.

For explicitly retryable inference errors, this caller retains the consecutive
failure count and next retry time in `continuation.json`. Repeated failures
double the wait, capped at 30 minutes; a longer provider `Retry-After` still
applies. The initial wait uses the configured fallback review interval. Different
retryable error codes share the same allowance, so alternating transport and
capacity errors cannot create an unlimited loop. A successful research turn
resets the streak; its requested scientific review time is not extended.
An access-only observation does not invoke inference and neither consumes nor
resets this allowance. The same caller preserves the current role's failure
count and backoff across these waits and restarts, without shortening a saved
retry deadline. A different research stage starts its own streak.
After five automatic retries, a further inference failure returns
`host_unavailable` with the original diagnostic and requires operator action.
Restarting the caller or polling with `--once` preserves the allowance and wait.
Unknown failures, authentication/input requirements and explicit interruption
remain separate stops; accepted C commands continue independently.

---

[Numerical research sessions](../numerical-research.md) · [Next · Connect a study to a proposal](proposals.md)
