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

Affected checks passed:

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
