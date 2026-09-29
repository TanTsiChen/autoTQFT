# Numerical storage lifecycle: root causes and receiving boundary

The repeated PR #98 findings arise from incomplete separation of invocation,
execution, scientific evidence and state-payload lifetimes, followed by an
incomplete migration of their consumers. They are not evidence of an ED/MPS
solver error. The demonstrated consequences include duplicated storage and
I/O, lost request history, damaged archive accounting and blocked continuation
or review of valid computations.

This full-chain review compares published main `5013dbf9`, the pre-change
numerical path at `5ff726a2`, and numerical delivery `317b0c1c`. The latter is
also the confirmed remote PR #98 head at this review boundary. Its earlier
`6a41917c` archived-producer defect is repaired in the selected tested paths.
The initial audits changed no numerical implementation, other owner's worktree,
original scientific archive or remote PR. The subsequent receiving integration
below combines this delivery with published main. These checks do not qualify
an autonomous numerical release.

## Concrete problems and their present disposition

| Problem | Root cause and evidence | Disposition at `317b0c1c` |
| --- | --- | --- |
| Repeated copies of complete studies and retained states | The September 11 continuation implementation in `5958c7dd` copies the complete numerical directory for a fresh invocation. Collection and historical-frame intake also create copies. Invocation isolation consequently duplicates scientific ownership. | Ordinary continuation shares one scientific owner; independent execution inputs and explicit exports remain separate. Shared-study and retirement controls pass. This does not quantify production-wide space savings. |
| Historical results restored through live C producers | `connect()` constructed `StudyJob` before consulting restored collection status; the ordering is present in `71b6079f`/`5958c7dd`. Independent export removed a storage dependency without removing the connection/inspection dependency. | The delivery restores checked collections without opening retired producers and reconnects uncollected jobs through their original C identities. Mixed ED/MPS continuation and aggregate inspection controls pass. |
| Only part of a checkpoint used for writer handover | The initial PR #98 check compared `numerical_study`; failed tool requests belong to the surrounding worker checkpoint. An error-only later invocation could therefore be lost. | `check_current` compares the complete accepted checkpoint bytes. This review checks that implementation and reruns the writer/process-loss control; the sender's separate error-only control retains its own qualification scope. |
| New output placed inside actual evidence owners | Old guards treated the invocation path as the data location. Shared studies and historical references instead point to other owners, sometimes inside a larger immutable C/archive container. | Shared owner resolution is used before output creation. Selected owner-protection controls pass. Main's additional non-numerical recovery owners must also survive integration, as described below. |
| Pending execution dependencies lost across exports | Scientific job records survived serialization, but their original operational locations did not. Reopened record equality concealed the missing dependency. | Export preserves uncollected locations through repeated exports; it does not migrate live jobs. Pending solve/measurement and missing-location controls pass. |
| Redundant full-state scans | Newly added availability checks repeated the byte checks already owned by the actual state loader or boundary reader. | Availability, metadata estimation and payload validation have separate responsibilities. The selected dense, matrix-free and native MPS read-count controls pass; independent execution and later consumption retain separate checks. |
| Optional state retirement confused with damaged evidence | Earlier complete-result reading required the recorded state payload. Simply removing files could either invalidate usable result records or be mistaken for harmless omission. | Explicit export records deliberate omission against original bindings. Missing/corrupt registered payloads remain errors; state-dependent operations cannot use an omission as a state. Selected omitted/corrupt historical-state controls pass. |

The first two rows are clear earlier architectural debt. Several later rows
are migration errors introduced while changing that architecture. Calling all
of them either old bugs or newly introduced bugs loses the useful distinction.
The original copy-based workflow supported bounded studies, but its assumptions
were carried into repeated autonomous research without a complete lifecycle
contract for all consumers.

## Minimal meaning of the existing records

The implementation needs these distinctions, not another manager, registry,
job namespace or research controller:

| Situation | Required source of authority | Permitted subsequent operation |
| --- | --- | --- |
| Prepared/running/terminal but uncollected computation | Original C request, location and eventual output | Inspect or collect that same job. A temporarily missing producer is a nonresult; never replace it silently. |
| Collected result still retained at its original C output | Accepted scientific bindings plus that retained output | Read and measure from the existing owner. Its files cannot be retired while consumers still depend on them. |
| Collected result independently exported with selected states | Checked local archive, original identities and retained payloads | Reopen, measure and compare without contacting the old producer. Historical terminal facts are distinct from a live progress observation. |
| Collected result exported without states | Checked result/quality/measurement records and explicit omission metadata | Continue supported result analysis and comparison. New operations requiring absent states remain unavailable. |
| Mixed exported checkpoint | Independent archived collections plus the remaining original C dependencies | Restore each entry according to its own state. The entire checkpoint is not a migrated execution or wholly independent portable job. |

The scientific record identifies the original experiment, selected state,
quality and evidence. The connection identifies an execution that may still
need service. A location map locates those existing objects. None substitutes
for another's validity or adds a new scientific identity.

`StudyJob.collected` now derives from the retained ledger rather than a second
mutable flag. A restored collection's repeated submit/collect acknowledges a
previously accepted result; its response states that it is not a fresh numerical
check. Actual state consumption and public evidence reopening still validate
their bound sources. A copied binding alone does not recover a missing state.

## Why the earlier tests missed the failures

The qualification often exercised stages individually or kept every original
owner alive. It checked pending export/reopen and complete-archive independence,
but missed retiring one completed producer while another job still needed C.
Some tests compared reopened scientific records without trying the next
operation; those records did not describe every operational dependency.

A normal research study can contain completed solves, pending measurements,
cancelled attempts and retained warm-start states simultaneously. This is not
an exotic numerical size or Hamiltonian. The decisive control is a short
sequence: compute and collect one result, retain another pending operation,
export, retire only the now-independent producer, then continue, inspect and
finish the original remaining operation. The same scope needs corruption and
missing-pending-source controls. Hundreds of unrelated passing assertions do
not establish this transition.

An ordinary real-agent E2E that retains all original directories cannot be
expected to expose this lifetime defect. The PR #99 real-agent run tested its
declared full-chain storage paths on `5013dbf9`; it did not qualify PR #98.
No further large physics run is needed to reproduce a deterministic lifecycle
failure. Actual host composition and autonomous scientific judgment remain
distinct validation scopes.

## Receiver checks

This review used a clean detached source at
`317b0c1c47ff7164282474eae20b61c41dcdc628`, the existing qualified numerical
environment and two threads per test job. Nine existing public Worker/C tests
passed, with no skips, in 33.300 test seconds /33.815 whole-process seconds:

- mixed archived collections with pending dense ED, matrix-free ED and native
  MPS measurements, an independent solve and an MPS warm start;
- repeated pending measurement/solve exports and cancellation nonresults;
- one payload check per actual state operation;
- missing unmeasured historical evidence versus deliberate omission;
- shared-study retirement, process-loss/stale-writer recovery and original
  pending-job/output ownership;
- lost pending-location refusal and recovery through the original connection.

The source remained unchanged. These are independently rerun existing tests,
not nine independent algorithms or a new physics campaign. In that initial
unit, the sender's nine actual-host composition checks were reviewed as recorded
evidence, not rerun. The supplementary remote-head audit below adds one actual
host control and new lifecycle probes. The full affected suite, common
publication gate, merged-main controls and real-model E2E were not rerun here.

## Supplementary audit of the published remote head

The subsequent remote-head check again resolves PR #98 to `317b0c1c`; published
main remains `5013dbf9`. A fresh detached checkout was used without numerical
production changes or mutation of the sender's worktree. The latest remote
review and sender qualification were read, including their separate full-suite
results. Those recorded runs are not counted as this receiver's reruns.

Three new tiny public Worker/C controls pass, one each for dense ED,
matrix-free ED and native MPS. Each uses four spin-half factors and two threads,
then exercises the same complete sequence:

1. Compute and collect a state, measure its entropy and prepare a detached
   measurement of that same state; export the mixed checkpoint.
2. Restore the checkpoint while the old producer still exists, then retire
   only that producer. Aggregate inspection, a new direct measurement and the
   original pending computation still work. The entropy is unchanged.
3. Corrupt the independently archived state after restoration and after the
   detached computation succeeds. First collection refuses the damaged source,
   leaves the job uncollected, and a new measurement produces no computed
   result. Public reopening also rejects the damaged archive.
4. Restore the original test bytes and collect the same pending request. The
   entropy again equals the original measurement, the request identity is
   unchanged, no replacement job exists, and another independent export reopens
   with equal scientific records.

These controls pass in **8.959 test seconds / 9.439 process seconds**. They
distinguish acknowledgement of an old accepted collection from a new claim
based on current retained files. The archived-collection fast path does not
bypass the checked state-consumption or first-collection boundaries in these
tested paths.

The actual DSH host/bundle/Worker/C control for reviewing and collecting a
remaining job after archived-producer retirement also passes: **one selected
test, 4.985 test seconds / 5.489 process seconds**. The other 28 composition
tests were not selected. This uses a scripted, keyless model to exercise host
control flow; it is not an autonomous scientific judgment benchmark. TypeScript
compilation, lifecycle inventory and whitespace checks pass. Tracked source
remains unchanged.

No additional actionable defect was established. The repaired ordering matches
the minimal ownership distinction above and needs no additional storage layer.
This audit does not eliminate the two main-integration conflicts below or
qualify their as-yet-unbuilt combined head. No remote comment, merge or push was
performed.

## Integration resolution and ownership

Numerical methods owns the coherent result/state/execution lifecycle delivery.
Full-chain owns its acceptance by research routing, comparison, feedback and
operator recovery. This review found no additional actionable defect in the
selected repaired paths and does not request another storage redesign.

A merge-tree preview of `5013dbf9` with `317b0c1c` identified two conflicts.
The user subsequently authorized receiving and merge. The isolated receiving
tree resolves them as follows:

1. `prototype/autotqft/realization/research_loop.py`: main's
   `continue_completed_step` protects the original step, category/proposal,
   comparison/check/feedback runs and research origin. The numerical side
   additionally resolves the actual owners behind a numerical run. The merged
   path protects their union through the existing output-isolation check before
   creating output. It preserves the fresh destination rule and does not repeat
   the numerical solve. The existing regression checks all original owners and
   unchanged source bytes; only its refusal-message pattern is generalized to
   cover the shared check. No new abstraction is introduced.
2. `tasks/ledger.jsonl`: the 3,465-event published main prefix is preserved
   byte-for-byte. Nineteen numerical events and two receiving-audit notes are
   replayed through the official writer before recording integration results.
   The active checkpoint records receiving without discarding prior work.

The combined implementation passes **444 Python tests without skips in
263.155 test seconds**, covering numerical jobs, numerical program, handoff,
execution, native MPS, construction research, lattice proposal, category handoff
and the historical category-reference regression. Both original numerical and
non-numerical owner guards pass, as do #99's reimported feedback and immutable
history controls. The three supplementary lifecycle probes pass again in
9.574 process seconds. **Nine actual scripted DSH/Worker/C controls** pass in
32.27 test seconds / 32.761 process seconds; the other 20 composition tests
are not selected. TypeScript, lifecycle, ledger and whitespace checks pass.
The source remains unchanged throughout these checks. Native gated publication
must succeed on the resulting commit before the authorized remote merge.

The separate full-chain P0 remains: an explicit latest continuation selection,
normal research pause with pending work, and a reasoned no-experiment research
nonresult. Those are research-control transitions, not justification for more
storage policy. Likewise the explicit next numerical question belongs to the
parameter-research handoff, outside this repair. Theory advanced separately to
`e588db51` during this receiving boundary; that increment is not accepted by
this numerical-storage test source.

## Evidence retention

Compact test logs, launcher, exact source identity and merge preview are kept
in `WORK/fullchain-storage-root-cause-5ganmazd`; supplementary probe and host
logs are in `WORK/fullchain-pr98-head-audit-n784nw6_`. Combined-source checks and
publication logs belong to `WORK/fullchain-pr98-merge-17454llk`. Disposable test
states and C jobs are cleaned through their test owners. Temporary source
checkouts are retired after their consumers finish; Git retains the tested
commits. No
scientific campaign, credential/configuration file or other session's data is
copied or removed.
