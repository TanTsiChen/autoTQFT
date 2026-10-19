# Remote access waits without repeated inference

Implementation: `5ef83695acf61767b592054cb1fd6826879155a9`.
Tracking: [issue #337](https://github.com/TanTsiChen/autoTQFT/issues/337).

## Defect and ownership

The persistent research caller previously waited until a saved review time and
then launched the model even when the remote file owner was still unreachable.
The model discovered the same outage and requested another pause. These turns
added no scientific observation or decision.

The existing host now performs one bounded directory read through the original
file-owner interface before remote file-role inference. An absent owner reply
returns another operational wait to the existing caller. No new invocation or
native conversation is created. During an active turn, a lost reply records a
local pause and concludes that turn directly. No failed operation is replayed.
After access returns, the same conversation inspects original jobs and files.

The remote interface is unchanged. PBS and the scientific code remain owners
of accepted computations and their results. Reachable-owner errors and failed
scheduler observations retain their separate meanings. The private transport
configuration owns connection and liveness detection; persistent access or
authentication failures still require operator repair. There is no new daemon,
job registry, scheduler policy or scientific retry decision.

## Validation

- 67 Python tests passed on the final implementation, covering the host,
  remote file control and native access waiting. The 22 unchanged invocation
  supervisor tests also passed during this work unit.
- 18 TypeScript and native DSH file-role controls passed. The TypeScript build
  and source-lifecycle check passed.
- A lost write reply retained its original effect without replay. A separate
  controlled PBS submission lost its reply after admission; the original command
  executed once, with one submission and no stop or replacement.
- A real `gpt-6-astra` / `max` file-role run encountered controlled reply loss
  after writing its report. Four subsequent access probes made zero model
  invocations. Re-entry used the same native session, read the existing file and
  delivered it without repeating the write. The run submitted no commands and
  left its supplied observation unchanged.
- A read-only probe of an existing campaign's actual file-owner grants returned
  unavailable after approximately ten seconds, without starting inference or
  submitting a command. This does not establish the cause of the network fault.

The real-agent control used a subprocess file owner and an intentionally lost
reply, rather than disrupting a cluster connection. It qualifies the operational
recovery path, not numerical science or native-site availability. Existing
scientific campaigns still use their frozen source snapshots; this change does
not silently patch them. Their original numerical and feedback obligations, and
issue #337's live continuation qualification, remain open.

## Review correction: preserve inference accounting across access waits

Correction: `4ba86fc5301c78aa2d62c2f7a28f559307f00c3b`.

The independent reviews reproduced a composition defect: both a normal research
pause and an access-only observation returned `research_pending`. The latter
replaced the caller checkpoint without its inference retry count and backoff.
Alternating provider failures with unavailable access could therefore bypass
the existing bounded retry allowance. The original isolated recovery tests did
not cover that sequence.

The host now explicitly reports when no inference was attempted. The existing
caller preserves its same-stage failure streak and next-review constraint for
that observation; it neither charges another failure nor resets the allowance.
Normal research activity still resets the streak, and a different stage does
not inherit it. This adds no retry controller, command replay or scientific
policy. Review of the file-role and Worker callers found no other access-only
return requiring this correction; committed pauses, deliveries, explicit
interruption and nonretryable errors retain their existing meanings.

Validation on the corrected implementation:

- 71 invocation/host tests and 19 real-subprocess remote-file controls passed.
  They cover consecutive failures, restart, one-step re-entry, saved deadlines,
  stage separation, successful-turn reset and exhausted-allowance handling.
- Both native DSH access controls passed. In the mixed-failure control, one
  allowed retry still stops after the second failed invocation despite repeated
  access outages and caller reconstruction. Explicit re-entry resumes the same
  session and delivers the original file, with exactly one original write.
  The test observes provider activity rather than assuming the external
  runtime makes only one stream attempt per invocation.
- A fresh real `gpt-6-astra` / `max` run on the correction commit passed:
  four unavailable-access probes made zero model invocations; two native
  invocations shared one session and delivered the once-written report.
  The original input was unchanged and no command was submitted.
- TypeScript compilation, source-lifecycle, ledger and diff checks passed.

Initial local test commands omitted required launcher configuration or used
the wrong module entrypoint; corrected configured runs passed. The first new
native assertion also assumed one provider stream per failed invocation; the
qualified runtime can retry internally. The final control checks the actual
invariant: probes add no provider activity and the caller's invocation allowance
remains bounded. These tests do not qualify live-site recovery or a physical
model, and existing frozen campaigns have not been migrated.

## Redesign: access recovery is not scientific attention

Implementation: `9697e91de2e1ad7a3cfe5e9a582fdde45d24907c`.

The live-campaign audit exposed a responsibility error beyond the corrected
retry accounting: older agents had chosen hour-scale `research_pause` intervals
for SSH outages, and callers honored those intervals after access returned. The
previous adapter also encoded automatic access failure as a research pause and
still advertised outages as an agent-selected pause reason. Passing its bounded
retry tests did not establish the correct operational boundary.

The resulting chain is now:

```text
absent file-owner reply
  -> adapter retains access-failure.json and concludes the native turn
  -> existing caller probes access every 30 seconds without inference
  -> original conversation resumes and inspects original jobs/files

scientific research_pause
  -> pending.json with the agent's next scientific review time

retryable inference failure
  -> existing bounded provider retry allowance and deadline
```

The access cadence does not inherit the scientific fallback or grow after
repeated failures. Failed operations are never automatically replayed. The
adapter no longer invokes the scientific pause tool on access failure; subsequent
tools cannot keep acting after the handoff. Scientific pauses, delivered products,
explicit interruption and provider retry accounting retain their own meanings.
This changes the file-role adapter and its existing caller, not PBS, numerical
methods, category acceptance or a new supervision service.

Old untyped pauses require explicit receiving of the selected original context.
Do not guess their cause from text or shorten all scientific waits. The existing
`--resume-run` entry supports that receiving with unchanged grants and original
pause bytes. Stop the old idle caller and acquire exclusive ownership first;
never rerun preparation or leave two callers able to resume the same work.

Validation on the implementation head:

- 73 invocation/host controls and 19 subprocess remote-file controls passed.
- Three native DSH recovery controls passed, including explicit receiving of
  an earlier two-hour pause, same-session continuation, unchanged original
  files, lost-reply reconciliation and the bounded mixed provider/access sequence.
- Eighteen TypeScript/native file-role controls, the TypeScript build, lifecycle,
  ledger and diff checks passed.
- A fresh actual `gpt-6-astra` / `max` operational run passed with a two-hour
  scientific fallback: access failure still selected a 30-second probe interval,
  four failed probes invoked no model, and two native invocations retained one
  conversation and one report write. The supplied input stayed unchanged and
  no command was submitted.

The actual-model run used controlled subprocess reply loss, not a numerical
calculation or deliberate cluster interruption. Initial test invocations used
an incorrect module name or working directory; corrected configured runs supply
the passing counts above. A separate read-only probe of an original campaign
again timed out, so stable live-site recovery is not claimed. Receiving the old
background callers and completing their original scientific questions remain
separate obligations under issue #337; this report does not mark them complete.
