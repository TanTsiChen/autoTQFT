# Research record publication after local storage failure

Related issue: [#349](https://github.com/TanTsiChen/autoTQFT/issues/349).

## Reproduction and cause

The original campaign retained local `ENOSPC` failures while its accepted remote
commands survived. Those logs do not identify the failed file. A separate control
on main `61961923f` established a concrete recovery defect: a failed write left an
18-byte `numerical-report.json`; reentry then tried to parse that incomplete final
record and failed, although the original `delivered.json` and report were intact.

The receiver treated existence of a final filename as a complete commitment, but
the writer exposed that filename before completing the write. Native-session
offset updates could similarly truncate their previous usable record. This is a
local publication failure, not a scientific rejection or an unknown PBS result.

## Ownership and repair

- The existing Python research host stages and flushes each immutable record,
  then publishes it with an exclusive link. It cannot replace an existing record.
- The DSH adapter uses a small filesystem helper for its handoff, access-failure,
  turn and native-session records. New immutable records use exclusive publication;
  updates replace the previous record only after the complete write and flush.
- The finish/pause tool marks its invocation returned only after publication
  succeeds. Retrying a failed local handoff reads the original scientific files;
  it does not submit a new command.

The existing caller already replaces its continuation checkpoint after writing a
temporary file. The remote-result receiver already validates staged bytes before
exclusive publication. These owners are retained without another transaction
layer. Native conversation persistence remains DSH-owned; this change does not
patch DSH, change research decisions, add a supervisor or retry policy, or alter
PBS, solver execution, scientific evidence bindings or grant scope.

## Validation

On the repaired source:

- 80 Python research-host/invocation tests pass. New fault controls cover numerical
  and comparison receiving, each at receipt and continuation publication. After
  injected partial-write failure, reentry receives the original delivery with one
  role launch in total. Changed original scientific bytes remain rejected.
- 42 selected DSH tests pass, including six new controls for exclusive records,
  partial writes, flush failure, preserved native-session context and actual
  finish-tool reentry through the Python file owner. No execution pool is created
  by the finish reentry control.
- All 10 actual native-launcher file-research smoke cases pass in 114.56 seconds.
  They exercise local/remote grants, PBS command fixtures, unavailable-owner pause
  and native conversation continuation. They execute transport marker commands,
  not scientific computations or a live-model research campaign.
- TypeScript build, source lifecycle and whitespace checks pass.

The initial Python suite invocation omitted the qualified launcher environment and
also selected a nonexistent test module. The correctly configured affected suite
was rerun in full and passed; no production change was made for those invocation
errors. Temporary test files are removed by their fixtures.

## Remaining qualification

These controls establish failure-safe local record publication, not immunity to
an unwritable host or abrupt storage-device loss. An already corrupt retained
record is still refused; no automatic repair, deletion or scientific replay is
introduced. Recovery of the affected original long episodes remains part of
#349, separately from producer-side storage retirement in #351. The original
campaign's failed-file identity is still unknown. Independent review of this
implementation is required before adoption by later research invocations.

## Publication and cleanup correction

Independent review of PR #364 at `7b9d00e6b` reproduced an additional boundary
error: `delivered.json` was complete, but a staging-cleanup `EIO` escaped from
`finally`. The actual finish tool did not conclude its turn; a second finish
failed with `EEXIST` while other tools remained usable. Full-chain receiving
independently reproduced this for both finish and pause.

The same ownership error was present in Python's receiving-record cleanup and
in remote text transfer. The latter also masked an original byte-binding or
overwrite refusal with the later cleanup error. New subprocess controls failed
on those paths before the correction.

The existing owners now keep three responsibilities separate:

1. Writers complete and flush staged records; the remote text receiver checks
   the original byte binding before publication. Publication errors still fail.
2. Exclusive link or replacement is the commitment. The adapter then concludes
   the invocation, and the Python receiver returns the checked original result.
3. Staging cleanup is best effort. Failure emits an errno/code-only operational
   warning; it neither revokes success nor masks the original failure. A small
   staging file may remain for its existing work-unit owner to remove.

No new persistent success flag, recovery service, scientific retry, policy,
permission or evidence format is introduced. Existing immutable records remain
exclusive; a different report cannot replace a received original. Scientific
bindings and original-file readers still determine admissibility. Native
conversation persistence stays with DSH, invocation scheduling with the existing
caller, and accepted commands with C/PBS.

Correction validation includes 82 Python host/invocation tests, 21 remote
file-control tests and 50 selected DSH tests, all passing. The tests cover
post-publication cleanup failure, simultaneous publication/cleanup failures,
unavailable diagnostic output, original corruption/overwrite refusals, actual
finish and pause tools, and numerical/comparison reentry with one role launch.
The 10 native-launcher controls pass; the two remote delivery cases are rerun
after the remote-text correction. These are operational integration controls,
not a new live-model scientific campaign or recovery of the original long
episodes. Updated-head publication is followed by a separate boundary review.
