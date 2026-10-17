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
