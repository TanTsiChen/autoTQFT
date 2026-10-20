# First PBS command and shared-directory visibility

Issue: [#400](https://github.com/TanTsiChen/autoTQFT/issues/400).
This is a shared execution correction, separate from the received MES objective
implementation in #401 and the placement rollout in #391.

## Observed failure and limits of the diagnosis

The original numerical inquiry's native PBS output shows that opening the
operational `output.log` failed because its directory was not visible. Writing
the exit receipt failed at the same boundary. This is positive evidence that
that invocation did not start its numerical payload; missing receipts alone
would not establish that fact. The retained original and completed independent
scientific comparisons are unchanged.

A current read from the submitting and compute hosts finds matching original
request and launcher bytes and inode numbers. The submitter accesses a local
filesystem; the compute host accesses its NFS export. This establishes the
producer/consumer storage relationship, not the duration or exact mechanism of
the original visibility failure. A separate metadata-only fresh/visible-parent
experiment encountered a control timeout and did not return a usable comparison.
Its timeout is not evidence of an NFS delay or failed scientific execution.

## Common-owner correction

The generated shell waits for its already-published original request to become
readable before opening the log. It makes at most thirty one-second sleeps,
then exits 125 before the payload if the request remains unavailable. A
filesystem call can itself block; this is a finite retry count, not a hard
wall-clock guarantee. No replacement directory, scientific input copy,
submission retry or scientific scheduling rule is added.

The shell retains its native stderr descriptor for receipt-write failures. Its
diagnostic contains the original PBS ID, actual exit code and existing command
timestamps. A pre-command failure retains a null start; a failure to write the
receipt after execution preserves the actual command result. The descriptor
is closed before the payload, so it does not become an extra scientific output
channel. Normal shared receipts retain their existing format.

Native output stays under the existing PBS `-k oe` policy; PBS keeps that output
on the execution host rather than honoring a different `-o` destination.
See the [PBS User Guide, section 3.3.5](https://help.altair.com/2021.1.3/PBS%20Professional/PBSUserGuide2021.1.3.pdf).
The shared reader does not silently scan user homes or create a second registry
to find it. With neither a shared receipt nor a terminal native record, it still
returns `unknown`. Separately read native output supplies only its actual,
identity-bound evidence and never authorizes automatic resubmission.

## Implementation validation

- All 70 PBS tests pass, including three new generated-shell controls. The
  same delayed-visibility control fails against the retained `0b8db514b` shell:
  it exits before visibility returns. The correction waits, executes once and
  retains the original request, ID and script through re-entry.
- Persistent absence, with an actual bounded wait, leaves the scientific marker
  absent and emits exit 125 with a null start. Restoring the original and
  re-entering returns it without another `qsub`. A separate next command works.
- A receipt-write failure after payload exit 7 preserves exit 7 and a real
  start in native diagnostics; the ordinary reader conservatively stays unknown.
- All 146 affected placement, hosted-file, PBS-host and remote-file controls
  pass, including the actual-duration transport interruption/re-entry controls.
  Together these are 216 Python cases. No TypeScript source changed; prior
  unchanged TypeScript/DSH validation is reused.

These are implementation and controlled-shell results, not live PBS startup
qualification or a fresh numerical scientific result.

## Native receiving and handoff

The original fault's compute host currently has a new numerical calculation,
confirmed through actual processes and native job state. It was not disturbed.
At 15:12 UTC, the existing qualified two-destination control profile reports
native capacity available on both destinations but actual physical occupation
busy on both. The common selector refuses a new exclusive command. This is
precisely why native PBS availability alone cannot establish an idle host.
Other observations also encountered transport failures; those do not establish
idle or busy status for the unobserved host.

The two older accepted native controls remain queued for native memory capacity,
with their original identities and producing source unchanged. No new native
job, retarget, cancellation or production-profile change was performed for this
unit.

Remaining receiving is the real fresh-root/visible-root startup comparison,
native failure-output observation with history disabled, interruption/re-entry,
and a subsequent independent command on the corrected source. Preserve each
accepted original if a client response is lost. Do not lower occupancy
requirements to obtain a passing run or modify an active scientific snapshot.
#400 remains open until the native boundary is qualified.

PR #391's unchanged `0b8db514b` received an
[independent no-finding review](https://github.com/TanTsiChen/autoTQFT/pull/391#issuecomment-6294077428),
including its three prior corrections and privacy check. That review does not
cover this new startup change or replace #346's final-controller and actual
three-side receiving. #246 whole-payload accounting remains separate.
