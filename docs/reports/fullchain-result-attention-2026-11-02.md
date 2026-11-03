# Selected-result attention qualification

Date: 2026-11-02 (local research day; checks continued on November 3 UTC).
Issue: [#634](https://github.com/TanTsiChen/autoTQFT/issues/634).
Base: `ae8c547aefc68de657c2cda13501a3ce97c23663`.
Owner: full-chain caller and role exposure, with the existing shared file owner.

## Observed problem

A selected audit of five recent inquiries found 74 terminal command receipts.
Median completion-to-first-terminal-observation latency was 82.5 seconds;
16 observations exceeded five minutes, seven exceeded ten minutes, and six
exceeded thirty minutes. All six longest observations overlapped controller
suspend windows. These are per-command observation delays, not additive
campaign idle time: other accepted commands continued in parallel.

There was also a separate awake-controller defect. A 106-second measurement
finished before its researcher committed a 600-second pause; its first terminal
observation came about 10.5 minutes after completion. A selected residual check
was received nine minutes after completion during another ten-minute pause.
The timer itself worked: 24 of 26 due invocations returned within seven seconds
of their scheduled time. The missing capability was selected-result attention
before that time, including a result completing just before pause publication.

The audit and original execution records remain private operational evidence.
This sample does not establish a whole-history throughput estimate or a
scientific result.

## Implemented boundary

The [operating contract](../INSTALL_AND_OPERATE.md) owns the interface and
schedule. A researcher can select original execution names in a pause. The
existing caller reads only those originals through the existing file owner,
without inference, and resumes the same native context when a selected command
finishes or fails. A validated payload-exit receipt can warrant review even if
scheduler observation is unavailable; it does not prove resource release.

Each disposable pull has its own short deadline. Connection failure, partial
observation and timeout preserve the original commands and scientific review
time. There is no remote callback, persistent SSH requirement, second job
registry, submission policy or new scientific stopping rule. The same caller
retains provider backoff, interruption, allocation expiry and receiving duties.
Timer-only pauses retain their behavior.

Original binding reads still run through their existing readers. They do not
reverify a category or launch a numerical solve. Reopening the current H47
candidate in a read-only control took approximately 0.073 seconds; this is one
measurement, not a bound for every possible retained category.

## Qualification

Before independent review, the following affected checks passed:

- Research host: 94 tests across its unchanged controls and seven new early
  attention controls; invocation caller: 34 tests.
- File-owner, PBS adapter and remote control: 185 tests, with four optional
  native-runtime tests skipped.
- Native continuation: 16 tests through the configured DSH adapter.
- TypeScript tool surface, records and native smoke checks: 38 tests; the
  TypeScript build passed.
- The selected full-chain gate passed all 80 controls. The common development
  gate remains required by the native push hook on the exact committed head.

The new composed controls exercise actual retained command records and file
owners. They cover completion after pause, failure before pause, cold caller
restart, partial/unselected observations, validated receipts during scheduler
unavailability, and a timeout crossing the original review deadline. A real
transport subprocess refuses two requests and then reconnects: the original
result is received without another submission or intervening model turn.
Another actual transport stalls with a child process; the query deadline stops
only the local observer group while the original command continues.

The native completion control runs one original command and resumes the same
numerical native session before its selected 120-second review time, preserving
the original question. Its role choices are scripted transport controls, not
autonomous scientific acceptance. The unchanged base fails the added completion
control because the selected-job pause is not propagated.

## Review correction

Independent reviews of `cb118f7950abf3b195b5cb556bab41cd7d398957` identified two
defects under #634. The local mixed-batch defect appears in both reviews; it is
one issue, not two independent failures.

The local selected batch previously promoted one unreadable original into a
whole-query exception. Actual file-owner and Host controls reproduced missed
early receiving with either a malformed request or a malformed state beside a
completed command. The correction preserves healthy observations alongside
per-original unavailable diagnostics. Unreadable and foreign requests expose
no execution facts or output; they authorize neither mutation nor replacement.
Single-name recovery and command-control paths keep their existing behavior.

A composed review found the same coupling one level deeper: `local.inspect`
also read aggregate occupation, so an unreadable active peer still hid a
healthy original. Selected attention now uses optional original-only inspection
from the shared executor. It retains the original status and cost while omitting
the pool resource view. Default inspection and resource admission remain
unchanged; unavailable accounting is never reported as zero occupation.

The second defect was a lifetime mismatch. Default SIGTERM bypassed Python
exception cleanup, leaving the detached read and its transport without their
query deadline owner. Each disposable observer now reads one lifetime pipe
whose write end belongs only to its caller. Closure ends that local observation
group even when Python cleanup cannot run. This uses the same observation
process, with no permanent monitor or process-global signal handler. Query
timeouts, accepted-command lifetimes and scientific review times remain separate.

Added actual-process controls cover SIGTERM from a normal and threaded caller,
SIGINT, forced caller loss and interruption before the created process handle
is returned. Accepted original computation continues. Mixed-result receiving
uses the actual file-owner subprocess and the same native context; the original
pause remains byte-identical and the original command executes once. Malformed,
missing and wrong-shaped records, foreign requests and active-peer coupling are
covered separately. Fourteen focused controls pass after the composed repair.

Affected-path validation of that first correction ran 390 local-execution,
caller, host, file-owner,
PBS-adapter and remote-control tests: 379 passed and 11 platform/optional-runtime
controls were skipped. All 16 native continuation tests and all 80 selected
full-chain gate checks passed. The unchanged TypeScript sources retain the
earlier build/surface qualification; the native receiving path was exercised
again with the repaired Python owner. Implementation review covered original
identity, workspace authorization, aggregate-resource nonclaims, process-start
handoff, caller termination and ordinary deadline preservation. These checks
do not establish live scientific adoption or unexercised platform behavior.

## Field-shape and projection correction

The next independent reviews of `d72bda1de7c895f76305cbaf4378ad49e1aabf20`
identified one remaining local isolation defect, reported twice under #634.
An authorized retained request with `command: []` passed the reader and raised
`IndexError` during script projection. The selected batch caught only an
enumerated subset of ordinary exceptions. Its file-owner process consequently
returned no JSON, and the Host recorded a whole-query parsing failure instead
of receiving a separately completed original. Both batch orders reproduce this
on the reviewed revision. Submission already refused such command arguments;
the gap was the retained-record observation boundary.

Local submission and inspection now share the existing argument validation.
Invalid fields fail before metadata projection; supported argument lists and
tuples, including empty-string arguments, keep their behavior. Selected local
batches isolate ordinary exceptions across each original's read, authorization
and compact projection, preserving healthy rows and bounded per-original
diagnostics. Review of the composed path also reproduced a failure in compact
projection outside the previous catch boundary; that step is now inside it.
`KeyboardInterrupt` and `SystemExit` propagate. Failed originals expose no partial
execution facts, and no record is repaired, resubmitted or declared scientifically
failed by this observation path. Pool admission and observer lifetimes retain
their existing owners.

Seven focused controls passed after repair. They include six invalid-command
shapes through the actual file-owner CLI in both orders, unchanged retained
bytes, valid empty arguments, unexpected ordinary failures, control exits and
projection failure. Two composed Host controls receive the healthy completion
before the saved review time in the same context, with the pause unchanged and
one original command execution. The execution marker appends on each actual
run, so duplicate execution cannot overwrite the evidence. The new adverse
controls fail before their respective repairs; the valid-argument control
already passed. These controls use scripted research decisions, not live-agent
scientific acceptance.

The corrected paths passed the complete affected selection: 396 tests, with
385 passes and 11 platform/optional-runtime skips. All 16 native continuation
tests and all 80 selected full-chain gate controls passed. Lifecycle inventory
and diff integrity checks passed. TypeScript sources remain unchanged from the
earlier build/surface qualification. This session reviewed the complete repair
diff and composed receiving path; independent review of the corrected PR and
live adoption remain separate.

## Observer startup correction

Independent review of `d3e1401854a970ea94daef389e1f1ff8a7a4bb58` reproduced a
failure in the stalled-observer regression under a fresh CPython 3.12 environment
with the pinned requirements. Its 0.4-second query deadline expired during
imports, before the transport created its test child. The failure therefore
did not exercise descendant cleanup. A two-second diagnostic control passed
the unchanged cleanup and original-command assertions; this did not establish
a defect in the production 15-second deadline.

The observer had imported the complete research host to obtain its lifetime
watcher, bringing in lattice, SymPy and category/handoff dependencies before a
read-only query. The existing file-owner entry now installs that watcher before
reading grants or the request. The caller retains its private process group,
exclusive lifetime writer and whole-query deadline. The observer entry accepts
selected read-only job requests only, preventing this lifetime from being used
for submissions or command mutation. Ordinary file operations, accepted commands,
per-original isolation and the original scientific review keep their existing
boundaries. No persistent process or new observation framework is added.

The timeout regression allows five seconds for complete startup and observation,
including an explicit one-second transport startup delay. It still requires an
actual child, timeout, descendant cleanup and a surviving original computation.
Caller-loss controls first receive transport/child readiness, then terminate
the caller well before a separate 30-second query deadline. This prevents the
query timeout from competing with the intended termination control. A new actual
Host/file-owner control disables scientific imports in the child and still
receives the original completed result. It fails on the earlier implementation.
Additional CLI controls refuse submissions, unselected reads and command mutation
through the observation entry.

The first focused selection passed all 21 controls. The final affected selection
ran 398 tests in the retained CPython 3.12 environment with pinned requirements,
with no failures or errors and 11 reported skips for Linux-only behavior and the
optional Numba runtime. All 16 native continuation tests passed without skips,
including selected-result receiving in the original native role. All 80 selected
full-chain gate controls passed. The tested implementation/test hashes were
checked before publication; source-lifecycle, ledger and diff checks passed.
Unchanged TypeScript sources retain their earlier build and 38-check evidence.
The implementing session reviewed the final code and analogous lifecycle paths;
independent review of the new commit and measured live adoption remain separate.

## Remaining acceptance

No live scientific source, credentials, original commands or retained pauses
were changed during this qualification. Independent PR review and safe adoption
remain separate from these tests. Both the caller and selected file-owner source
must expose the new interface. Use the existing source/transport handoff at a
role boundary, preserve the native conversation and jobs, and let the researcher
select useful result dependencies in a new pause.

Measure actual completion, first selected observation and first useful follow-up
after adoption. Keep #634 open for that evidence. This fix does not wake a
suspended control computer or establish the broader no-heartbeat adoption claim
tracked in [#629](https://github.com/TanTsiChen/autoTQFT/issues/629).
