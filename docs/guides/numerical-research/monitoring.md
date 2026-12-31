# Monitor a calculation

[Numerical research sessions](../numerical-research.md) · [Documentation](../../README.md)

## Transport and recovery

An operator-qualified transport handoff may resume the same native context.
In the new grants, set `remote.command` to the qualified new argument list and
`remote.previous_commands` to the exact earlier argument lists being replaced.
The common `execution.grants` check is used by the episode caller, invocation
preparation and the native launcher. It permits only this explicit transport
change; local and remote workspace, read paths, runtime, execution and every other grant must
remain equal. An unrelated permission change still requires a separate context.
Prior episode/runtime files and invocation grants are immutable; create the
next invocation with the new operator configuration. If access failed before
an invocation started, retain its prepared grants and use a fresh preparation
record for the authorized new transport. Repeated access failures with unchanged
grants reuse that preparation. Preparation alone creates neither a new native
conversation nor a scientific job; any earlier native context is still resumed.

Changing a route is not evidence that files or accepted jobs are present there.
Qualify the same original file owner and execution backend first. A move to a
different site additionally requires an idle original caller, an inventory with
no unresolved or accepted jobs to lose, byte-checked scientific inputs/workspace
and qualified runtime visibility on the new eligible nodes. Disable new
submissions through the old owner before resuming. Preserve the original
conversation, physical inputs and scope; path spelling alone proves no locality.
The handoff neither copies data nor retries a scientific command automatically.

Before starting or resuming an ordinary-file role, the persistent research caller
reads one directory entry through the original local or remote file-owner
interface. Invalid local grants, such as a missing `pool` or `pbs` selection,
fail before inference. This read does not allocate resources or qualify command
execution; existing-file research does not require a command allocation.

Remote-access waiting does not require inference. If no complete owner reply arrives,
the existing caller retains an operational wait and probes again after 30 seconds,
without creating another model invocation. This fixed access cadence does not
grow with failures or use the agent's scientific review interval. During a model
turn, the same absent-reply condition writes `access-failure.json` with the
operation and original diagnostic, then concludes the turn directly. It does
not call `research_pause` or create its `pending.json`. The caller interprets
that access handoff, including after restart; it owns the next probe time.
Authentication/configuration failures can also make the owner unavailable;
retain their diagnostics for operator repair rather than assuming every outage is
transient. No failed operation is automatically replayed. Once access returns,
the original conversation checks original jobs/files before deciding how to proceed,
including when a submission or write may have succeeded before its reply was lost.
Errors returned by a reachable owner, PBS query failures and scientific decisions
remain separate. Already received scientific products need no new connection.

An older invocation may have an untyped `pending.json` whose reason describes
an outage. Do not infer execution authority from that prose, rewrite the original,
or shorten every scientific pause. An operator can receive a specifically
diagnosed old pause through the existing [`--resume-run` procedure](resuming.md#resuming-a-session),
after stopping its old caller at an idle boundary and obtaining exclusive
ownership. Keep the original grants, conversation, workspace and jobs, use a
fresh invocation directory, and return its disposition to the same caller's
checkpoint before further supervision. New access failures then use the
operational handoff. Do not relaunch the campaign's preparation script as a new
inquiry or leave a second sleeping caller able to resume independently.

The operator control command owns transport connection and liveness limits. For
SSH, configure `ConnectTimeout`, `ServerAliveInterval` and `ServerAliveCountMax`
in the private command or SSH configuration. These detect unavailable access;
they are not a deadline for a responsive remote file owner. Each native PBS
control query and independent occupancy probe retains its own 30-second limit.
The enclosing file operation has no duplicate total timeout: a site observation
can compose several queries and a probe, and a job listing can inspect several
original jobs. Let their results, including timeout diagnostics and retained
command receipts, return to the caller. Do not replace this with a larger fixed
whole-operation timeout or a scientific-computation deadline.

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program research-files --file-config "$RESEARCH_GRANTS" \
  --run-root "$INVOCATION_ROOT" \
  "Read the supplied physical input and investigate its low-energy physics."
```

## Monitoring scientific progress

The selected scientific functions are imported by ordinary scripts. The agent
reads and writes files, explicitly submits and inspects commands, requests a
later review with `pause`, or delivers a report with `finish`. A normal model
return without `finish` is not scientific delivery. A pending return names the
next attention time even when no numerical output has changed. Stopping the
inference host does not stop an accepted calculation.

For scientific review, the agent chooses the attention interval using actual execution stage, recent
progress duration and the next possible decision or intervention. Review new
initialization sooner; stable long iterations can justify a longer interval.
Save the reason with the latest observation, original job/output references and
next action in the existing pause record. The next invocation receives that
same-role handoff and checks original jobs and changed output first; full notes
and method help remain available on demand. There is no automatic stage
classifier, walltime stop or numerical accuracy change in this mechanism.
The caller retains an absolute wall-clock review time and rechecks it during
local sleep segments of at most 30 seconds. This prevents a long relative wait
from delaying an overdue review after controller suspend, and honors the saved
deadline after a clock correction. These local clock checks do not invoke
inference. Accepted remote calculations continue independently. A suspended
controller cannot observe or receive them: run unattended research on an
authorized control host that remains awake. `tmux` and a shorter review interval
do not prevent system suspend; no remote callback or credential migration is
implied.

When particular original commands can enable a useful decision before that
deadline, include their returned execution names in `research_pause`'s optional
`review_jobs` list. The existing caller immediately checks those selected
originals and, while waiting, schedules another read-only pull 30 seconds after
each observation, without inference. A background pull is bounded to 15 seconds
or the remaining review/allocation time, whichever is shorter. Completed, failed or stopped commands,
or a validated payload-exit receipt, permit an earlier same-context review;
they do not establish scientific acceptance or scheduler resource release.
Select needed pending results, not peers or already-consumed results. Omission
or an empty list preserves timer-only review. This also covers a short command
that finished between its last observation and committing the pause.

These observations use fresh, independent requests to the existing file owner;
they do not require remote push, a callback listener or a continuously connected
SSH session. A lost reply, stalled pull or unavailable per-job observation
preserves the original commands and scientific deadline. Selected local batches
retain readable results alongside per-original unavailable diagnostics; an
unreadable or foreign request exposes no execution details. This isolation covers
each selected original's read, authorization and result projection, including
valid JSON with invalid command arguments. Ordinary failures keep their existing
bounded diagnostic; control exits such as `KeyboardInterrupt` and `SystemExit`
propagate. Pending records retain
the latest observation/diagnostic and the next `observe_at`; the same caller
retries without model turns. A validated result can be received after reconnecting.
The original timed scientific review remains due even without a result change.
Provider retry waits and explicit interruption retain their separate authority;
completion attention never bypasses them. The background-query timeout applies
only to this disposable read, not submissions, other file operations or accepted
calculations. Query timeout or loss of the caller ends only the local observer
process group. Each disposable observer holds the read end of a lifetime pipe;
the caller alone holds its write end. Closing that end, including automatic
closure on caller termination, ends the observation without changing signal
handlers or stopping accepted commands. No additional persistent monitor runs.
The observer starts directly in the existing file-owner entry, without loading
the scientific research host or symbolic dependencies. Its lifetime watcher is
installed before reading grants or the request. This entry permits selected
read-only job queries only; ordinary file operations keep their existing entry.
Interpreter and transport startup remain inside the query deadline.
Adoption requires this interface on both the calling source and the selected
file-owner source. Move an existing inquiry at a safe role boundary using the
normal source/transport handoff, preserving its native context and original
jobs; do not hot-edit its frozen runtime. Earlier timer-only pauses remain
unchanged until the researcher selects a new pause.

Network-access waiting is not a scientific review decision and must not be
scheduled with `research_pause`.

---

[Numerical research sessions](../numerical-research.md) · [Next · Resume a calculation](resuming.md)
