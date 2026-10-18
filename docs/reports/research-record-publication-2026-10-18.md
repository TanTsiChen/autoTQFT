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
