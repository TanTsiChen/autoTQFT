# Numerical history storage: scientific-path review and repair

This review follows PR #95 at `436b7194`, including its two independently
confirmed inline findings. The scope is actual numerical state reuse and
evidence lifetime, not additional storage reclamation or a scientific release.

## Findings and impact

| Finding | Reproduced behavior | Scientific-path consequence |
| --- | --- | --- |
| Portable history lost run metadata | A valid `history.json` plus `frames/` input reports available states but ED/MPS entropy fails while reading the spectrum. Historical MPS warm-start planning also fails. The small ED probe succeeds on PR base `a115350a`. | A real blocker for measuring supplied states and refining the retained MPS. The failure does not establish anything about a Hamiltonian's phase. |
| Unmeasured historical export did not validate arrays | Corrupt registered arrays are copied, and missing registered arrays are skipped, while export and reopened-view equality succeed. Native MPS reproduces the same defect as ED. | A falsely successful independent archive can justify retiring the only good owner. Subsequent measurement/recovery fails; no silent wrong observable was demonstrated. |
| Repeated history handoff inferred omission from absence | Deleting a previously supplied ancestor's state permits another `prepare_task` to silently omit that frame. This also reproduces on the PR base. | A pre-existing loss of measurement/refinement capability, incorrectly presented as intentionally text-only history. It is not an additional new PR regression. |
| Continuation revalidated superseded input locations | After independently exporting an unfinished ED/MPS study, deleting the old source state makes `Worker(..., numerical_context=export)` fail in task intake even though the export contains the correct state. C connection/preview shared that unnecessary read. | A real continuation blocker after moving ownership. The same physical task text should identify the study without making unused old staging paths live dependencies. |

`describe.history` also used file existence alone and could not distinguish
deliberate omission from loss of supplied files. This is a manifestation of the
third finding, not an independent numerical algorithm defect.

## Why the defects appeared

The original storage motivation was sound: whole-catalogue measurement inputs,
whole-study continuation copies and repeated state staging amplified disk use
without adding scientific evidence. Retaining original owners locally and
copying only at independent-lifetime boundaries remains appropriate.

The error was an incomplete ownership transition. Historical text became a
virtual view while state readers still expected a complete physical archive.
Availability was inferred from whatever remained on disk instead of the
accepted selection. A lazy history reader was then used as if it verified
every payload of an independent export. Finally, initial task intake was
repeated at continuation and C-connection boundaries that no longer consumed
the initial frames. These are design mistakes at the storage/execution
boundaries; adding unrelated hashes or restoring full snapshots would not
correct those responsibilities.

Earlier controls mostly consumed historical states before export, which caused
derived-evidence readers to check arrays incidentally. They did not qualify
unmeasured history or the independent `frames/` intake. Passing those suites
was insufficient evidence for the broader lifetime claim.

## Resulting responsibilities

1. **Initial intake:** validate selected frames and retain their accepted
   selection in the existing local location map. Local references keep their
   original owners. Independent frames receive only the original run metadata
   needed by the existing archive readers, alongside their bound arrays.
2. **Research and execution:** continuation uses the accepted study's owners;
   the original task text still has to match. C connection and resource preview
   do not consume state payloads. Selected solve/measurement preparation and
   collection retain their existing complete dependency checks.
3. **Availability and re-handoff:** an absent selection is text-only history;
   a missing selected file is evidence loss. `describe` reports the distinction,
   and re-handoff cannot silently downgrade a supplied frame.
4. **Independent export:** portable intake and export share one frame-retention
   implementation. It validates copied arrays against their original bindings,
   including unmeasured frames, preserves selected run metadata and relative
   ownership locations, then uses the existing public reopen check before
   atomic publication. Failed publication leaves no destination archive.

The complete historical text remains in its existing container; unrelated
measurements are not materialized again. There is no new scientific identity,
schema, storage service, resource quota or agent-side instruction framework.
Hamiltonians, state precision, solvers, measurements and phase criteria do not
change. Availability inspection checks presence; actual consumption performs
the existing byte and scientific checks.

## Audit coverage and limits

The review traces task preparation/intake, local continuation, ED dense and
partial-spectrum readers, native MPS warm-starts, selected MES/sector source
resolution, C preparation/collection/reconnection, public reopening/reporting,
export and owner retirement. The new controls use actual small ED/MPS states
and public Worker/C calls, including failures injected before publication. A
long LLM scientific E2E would not add the missing storage assurance and was not
started for this repair.

Tests include unmeasured and measured history, local references and portable
files, intentional text-only history, selection of only one of two native
states, relocation, missing/corrupt sources, copied-byte corruption, ordinary
copy fallback, C measurement equality and MPS warm-start execution. The initial
matrix-free test input omitted its required pilot setting; it was corrected
before that path's successful qualification. This was a fixture error, not a
solver finding. Detailed validation results are recorded below.

A research-stage branch may retain pending C jobs; exporting accepted evidence
does not migrate those processes or retire their original pool. Existing
reconnection requires the original C connection. Completed scientific export
and active-job migration are different operations; this repair adds no process
snapshot mechanism.

Earlier independently packaged archives without a recorded frame selection
remain readable through their existing local files. No program can recover
whether an already missing, never-inventoried file was deliberately omitted or
lost. The explicit selection applies at new intake/export; original evidence
and external retention records remain necessary when assessing old cleanup.
No original owner is retired by these tests or by a successful report read.

## Validation and retention

On clean executable source `9bd9d7a690a4f064e206011ef88099c1df4ab642`:

- All **289 affected tests pass** in 173.890 seconds, covering numerical jobs,
  numerical research tools, public handoff, execution and resource reading.
  Six new public-path tests include the positive and adverse combinations above.
- The complete ordinary **G0/G1 gate passes** in 2,443.756 seconds, including
  its shared Worker controls and final native scientific kernel. Both stages
  exit zero; the source stays clean and unchanged throughout qualification.
- An original completed study reopens all **297 resources**, with unchanged
  ledger and physical-input bytes. Another original study (`case-005`) is
  rejected for its later `modular_s` measurement-comparison capability on both
  the repair and PR base. This matches the receiver's already documented
  [capability boundary](storage-producer-review-handoff-2026-09-27.md#numerical-storage-receiving)
  and is not a storage regression or a successfully received study.

An extra whole `dshworker_test` invocation was initially included with focused
tests. It entered unrelated theory construction and duplicated coverage already
owned by the ordinary gate, so that invocation was interrupted and not counted
as passing evidence. The five affected suites were then rerun independently;
the complete G0/G1 gate ran separately. This preserves the distinction between
scoped dynamic storage testing, required repository checks and scientific E2E.

Compact commands, successful and failed controls, original-reader comparisons
and completion records are retained under
`WORK/numerical-storage-repair-mjrobekp/pr95-*`. Small tests use disposable
directories and clean them after success or failure. The existing numerical
environment is reused. The compute and observer processes have exited. Keep
the repair checkout for receiving review; its actual source remains recoverable
from Git afterward. No original scientific state or active-job owner was
deleted, and no new model research or large state archive was created.

The repair branch is `fix/numerical-history-storage-20260928`, based directly on
PR #95's reviewed `436b7194`. Later numerical capability and performance edits
remain separate. Documentation/task closeout does not change the qualified
executable source. No remote publication or original-owner retirement is part
of this delivery. The overall autonomous numerical scientific release remains
open.
