# Shared Worker lifetime: independent theory receiving

## Disposition and source

**Theory receiving accepts corrected source
`75ea1281ca99b97fbf268c151807ed5740001981` at the scope below.** The original
P2 is independently fixed; no further actionable issue was identified in the
reviewed correction. Independent PR review, integration/publication and issue
closure remain full-chain responsibilities, not outcomes of this receiving.

Initial delivery `05be810a60f2be960cb2a51bec49a659fdfb8bf9`, based on `e6a654f56`
on `fix/shared-host-lifetime-20261009`, was not accepted because of the P2
recorded below. The corrected delivery is its direct successor. This review
reads and tests fixed source; it neither changes the shared implementation nor
merges it.
The sender report is `docs/reports/shared-host-lifetime-2026-10-09.md` in that
delivery. Full-chain retains implementation/integration ownership of #171;
theory supplies scientific receiving under the
[agreed handoff](theory-p1r-owner-handoff-2026-09-30.md#shared-host-lifetime-handoff-171--2026-10-09).

The design separates waiting from computation without changing mathematical
acceptance: one existing scientific Worker under tmux, a transport operation
record, independent observation, and the existing scientific evidence owners.
Not stacking the DSH jobs registry on this transport is justified by its lack
of an independent compute lifetime. No separate theory task system is needed.
The initial failure below concerns partial-operation accounting, not a false category
proof or a reason to reopen the completed theory reconstruction.

## Initial P2 — retain accounting for completed inputs when a later input is stopped

On `05be810a6`, the actual adapter admits a two-input `run_method` with two proposal slots.
Input one writes a valid untrusted research report; input two sleeps. After
the first experiment is checkpointed, `autotqft_operation` explicitly stops the
second. The Worker retains the completed first experiment and correctly returns
an operational `unresolved` reply, but the host refunds the entire admission:

```text
completed_experiments = 1
first_classification = research_report
proposal_slots_used = 0
pending_proposals = []
```

The receiver assertion that the completed retained input remains charged fails
(`0 != 1`). Repeating such partial batches can spend real research attempts
without consuming their declared allocation. The first result is not lost;
no completed mathematical outcome is invented by this reproduction.

The cause crosses the existing owners:

- `policy.ts:285–299` removes the reservation and returns without charging on
  every error, assuming an error means no committed work.
- `worker_transport.py:173–189` preserves the Worker checkpoint but returns only
  a generic stopped-operation error, without partial-result accounting.
- `method_development/verbs.py:1154–1166` correctly checkpoints each whole
  experiment before starting the next. The normal `slots_charged` result is
  returned only after the whole batch finishes.

The first two paths are under `integrations/dsh/packages/bundle/src/` and
`prototype/autotqft/`, respectively; the third is under
`prototype/autotqft/search/programs/`. Line numbers refer to the reviewed head.
`apply_method` uses the same per-input execution and settlement path; other
multi-item proposal verbs also merit the same interrupted-prefix control.
Those are shared-cause follow-ups, not additional independently reproduced bugs.

The requested correction was to settle an admitted operation from its existing committed
attempt/result accounting even when the remainder stops or fails. Repeated
observation/reconnection must not double charge; refusal before admission must
stay uncharged. Do not count an acknowledgement as an output, discard completed
work, add a second experiment registry, or special-case this one method in the
host. The interrupted input's charging policy must remain explicit and consistent
with the existing attempt contract; at minimum the completed prefix cannot vanish.

## Initial independent validation

| Check | Observed result |
| --- | --- |
| `autotqft.worker_transport_test` | 9 passed, 5.734 s; real persistent process, native GIL-held control, child cleanup, reconnect and lifetime races. |
| DSH `worker-lifetime`, `policy`, `drift` tests | 43 passed, 17.11 s; actual tool delivery, allocation and role controls. |
| Seven theory handoff boundary tests | 7 passed, 2.023 s; complete NF/NFR, deadline cleanup and typed operational outcomes. |
| Bundle TypeScript build | Passed. |
| Additional partial-batch stop probe | Reproduced the P2 above through real tools, confined Python execution and the persistent Worker. |
| Additional scientific receiving probe | Passed through the actual changed adapter, as scoped below. |

All **59 existing tests** passed without skips. The seven boundary test names
are in the linked sender handoff. The additional scientific probe supplies real
scalar and matrix-indexed C2 NF/NFR data and real structured NF/NFR subcategory
parameters. Controlled pauses force deferred replies; constructors, verifiers
and evidence writers execute normally. All six positive paths return `PROVED`;
an invalid R control returns `DISPROVED`. A backend failure and explicit stop
before verification remain `unresolved`; a subsequent constructed NFR succeeds.
Repeated reads do not rerun verification or charge again. Ten admitted validation
requests settle once. Eight original records reopen with constructor/verifier
execution and subprocess launch forbidden; six initial proof files remain
byte-identical.

These are scripted receiving controls, not live-agent research, a full release
gate, a new mathematical qualification, or general high-multiplicity coverage.
The matrix controls use small multiplicity-one data. Existing unchanged large
proof qualifications are not rerun. The first partial-stop probe had invalid
receiver-only statement metadata and was refused before dispatch; correcting
that fixture produced the accounting reproduction above. Production source was
not changed to accommodate a test.

## Reproduction and retained material

Compact receiving material is retained at
`WORK/shared-host-lifetime-20261009-09hcswhn/theory-receiving-IAjUNzRc`:
`partial-stop.mjs`, `partial-stop-rerun.log`, `science-worker.py`,
`science-paths.mjs`, `science-paths.log`, and their controlled run evidence.
After loading the qualified local environment and building the selected bundle,
run `node "$PROBE_DIR/partial-stop.mjs" "$CHECKOUT"` and
`node "$PROBE_DIR/science-paths.mjs" "$CHECKOUT"`. The former fails with the
accounting assertion on `05be810a6` and passes on `75ea1281c`; the latter passes
on both reviewed heads.

The receiver reused the delivered source/environment and created no checkout or
DB copy. The initial roughly 3.5 MiB of probes and run evidence, plus compact
fix/rereceiving outputs, remain for owner reproduction and publication review;
release that temporary dependency when those consumers finish.
Probe processes have exited. The ongoing independent research source and process
were not modified or stopped.

## Corrected-source rereceiving — 2026-10-09

On `75ea1281c`, the scientific Worker counts completed work from its existing
candidate/experiment ledger, with a method's candidate and experiment counted
once. The transport retains the per-operation difference even on stop/failure;
the host settles from that count instead of parsing scientific replies or
interpreting their error flag. Unfinished inputs acquire no invented disposition.
This fixes the shared responsibility without a second experiment registry or
a method-specific host exception. Mathematical writers/verifiers are unchanged.

Independent reruns on this fixed source:

- **20 Python tests pass**, without skips, in 8.702 s: all 11 transport controls,
  two existing completed-prefix owner controls, and the seven theory boundaries.
- **46 DSH tests pass**, without skips, in 23.29 s: worker lifetime, policy and
  role drift. Includes actual method run/reuse, completed failed attempts,
  reconnect, repeat observation, original-request replay and remaining allocation.
- The original receiver `partial-stop.mjs` passes unchanged: one completed
  report, one charged proposal slot, no pending reservation, and an operational
  `unresolved` stop reply. Its original failing log remains available.
- The original `science-paths.mjs` passes unchanged: six complete positive
  scalar/matrix/constructed NF/NFR paths, invalid R, backend failure, explicit
  stop and subsequent verification; ten validation requests settle once, eight
  original records reopen without calculation, and six initial proofs are
  byte-identical.
- TypeScript build and fixed-source diff checks pass; the source remains clean.

The first Python command used a nonexistent receiver-selected test class name;
12 tests passed and one test failed to load. The corrected 20-test command above
passes in full. No production/test source or assertion was changed for receiving.
These are **66 distinct existing tests plus two receiver probes**, not the full
gate or live-agent qualification. The scientific scope/limits stated above remain.
Logs are `receiving-75ea-python-rerun.log`, `receiving-75ea-dsh.log`,
`receiving-75ea-partial-stop.log` and `receiving-75ea-science-paths.log` in the
same compact receiving directory; no additional source/environment copy was made.

The theory review/receiving duty is complete. Full-chain may now proceed with
independent PR review and publication of this fixed shared-adapter unit, keeping
#171 open until its remaining integration/closure conditions are met. This is
not a numerical/lattice acceptance, a new research result or joint release.

## Startup and observation ownership correction — 2026-10-10

Baseline: PR #213 at `d32adcd3f6bc2de21e59c5339348175466ac91da`.
The earlier receiving above does not qualify later lifecycle changes. A unified
audit reproduced three failures with real Workers: a 32-second startup survives
the 30-second readiness timeout but loses its release owner; a transient detach
failure also leaves a disposed connection unreleased; cancellation during the
synchronous caller's retry backoff takes another 4.952 seconds. The first two
are one release-ownership defect, not independent scientific failures. The
late-start case confirms the [independent PR review](https://github.com/TanTsiChen/autoTQFT/pull/213#pullrequestreview-5479740872).
The baseline's 86 selected passing tests do not negate these reproductions.

Theory is the sole editing owner of this bounded correction in an isolated
worktree based on the delivered head; full-chain retains integration and
publication ownership. The older dirty correction worktree is preserved.
The environment and dependencies are reused, not copied. No research process,
scientific data, verifier, numerical method or external DSH package is changed.

Implementation scope and ending condition:

1. Separate the caller's readiness wait from actual startup completion. Keep
   responsibility for the same connection until release succeeds; disposal and
   finalization share that responsibility. Definitive startup failure does not
   create an endless detach retry, and late disposal cannot release a successor.
2. Give operation observation one deadline and cancellation-aware retry wait.
   Remove the synchronous caller's second polling loop. Keep original admission,
   once-only accounting and retained results authoritative; observer failure is
   not computation failure. Mutating controls are not killed by an observer's
   deadline or signal.
3. Test the real late-start, detach-failure and backoff-cancellation boundaries,
   plus the existing launcher, supervision, finalization and scientific receiving
   controls. Review the resulting ownership chain, then hand off the local
   correction. Publication, independent review, merge and issue closure remain
   separate; no new manager, operation registry or scientific deadline is needed.

This unit takes precedence over adding another scientific method because these
shared connection failures can strand otherwise valid research. Stop at the
qualified adapter correction rather than expanding the mathematical framework.
**Local implementation and qualification are complete; full-chain receiving and
publication remain pending.** The reviewed source is the local working-tree
diff on the baseline above, not a new published commit. Remote PR #213 still
has the baseline head; its known startup defect is not fixed remotely by this
local result.

### Resulting responsibility chain

| Responsibility | Single owner and resulting behavior |
| --- | --- |
| Startup and release | `worker.ts` keeps actual startup separate from the 30-second readiness wait. One cached release operation serves disposal, explicit shutdown and terminal joining. It waits for actual startup or confirmed failure and retries its own idempotent detach, including lost acknowledgements. Preflight refusals do not release another connection. |
| Operation observation | `observe()` owns one wait deadline, cancellable status sampling and retry pacing. The caller's separate retry loop is removed. Retries back off process-status requests while still checking retained completion and cancellation. A zero wait remains one bounded sample. |
| Admission, connection and process facts | `worker_transport.py` remains the atomic owner. Its existing process-identity check supplies `owner_alive` separately from the recorded `owner_state`. Admission, request binding, explicit stop and scientific execution are unchanged. |
| Finalization | The existing `drain(true)` releases once and waits for actual process exit before the run surface seals the ledger. Observation loss remains pending; cleanup failure remains a failed invocation without erasing completed science. The run surface needs no new branch or protocol. |

The process-lifetime distinction was caught by actual-consumer testing, not
inferred from passing unit tests. The first local refactor removed the old
100 ms disposal sleep; three CLI controls then returned while Python was still
briefly alive despite its `closed` record. Two controlled delayed-exit cases
reproduced this for orderly and failed cleanup. Restoring a fixed sleep would
mask the boundary. The final correction observes actual exit at the existing
Python transport owner instead. `owner_alive` is read-only transport metadata,
not a new persistent record or scientific acceptance condition. No second
PID-only liveness implementation is introduced in the adapter.

### Final validation and limits

The initial four added regression cases fail before the correction: cancellation
takes another 4.942 seconds; detach failure leaves `released: false`; different
release callers repeat the action; late startup is not released before disposal
returns. They pass after correction. Additional controls cover disposal before
readiness, missing interpreter, wrong role, occupied connection, lost attach
acknowledgement, successor ownership, fixed observation deadline and completed
results during status outages. The cancellation regression requires return
within one second while the original method is still running.

| Final check | Result |
| --- | --- |
| Python transport suite | **18 passed**, 10.584 s; includes terminal-record/process-exit separation, observation failure, cleanup failure, original request identity, native-GIL control, explicit stop and completed-prefix accounting. |
| DSH lifetime, policy and drift suites | **73 passed**, 98.78 s: 39 lifetime, 19 policy, 15 drift. No cases skipped in these three suites. |
| Actual scripted CLI consumers | **14 passed**, 96.95 s; configured/PATH startup, exact method run/reuse allocation, complete scalar/matrix NF/NFR, process loss, initial/follow-up numerical supervision, observation outage, failed cleanup and delayed process exit. The other 67 composition cases were unselected. |
| Original scientific receiving probe | Passed unchanged: six positive complete supplied/constructed scalar/matrix NF/NFR paths, invalid R, operational backend failure, explicit constructor stop and subsequent successful verification. Ten validations settle once; eight original records reopen without construction, verification or subprocess launch; six initial proof files are byte-identical. |
| Original interrupted-prefix probe | Passed unchanged: one retained report, one charged slot, no pending proposal, and an operational `unresolved` stop reply. |
| Build and repository checks | TypeScript build, ordinary common development gate, lifecycle, privacy, task-ledger and diff checks pass. |

This is **105 distinct targeted tests plus two original receiving probes and the
ordinary common gate**. It is not all 81 composition cases, a full release gate,
live-model research, reboot recovery or renewed general high-multiplicity
mathematical qualification. The small matrix receiving controls retain their
original multiplicity-one scope. No verifier, mathematical predicate, original
DB, scientific method or running research source was changed.

### Local handoff and lifecycle

The isolated source is
`WORK/shared-host-lifetime-20261009-09hcswhn/lifecycle-refactor`, branch
`fix/shared-host-lifecycle-ownership-20261010`, based on `d32adcd3`.
Take the two production files (`worker.ts` and `worker_transport.py`) together
with their three affected test files and operating guidance. Reconcile status,
roadmap and task records through their existing owners/writer; do not replace
unrelated full-chain work. There is no external DSH-package change, environment
delivery, new task manager, science restart, forced process termination or new
computation deadline. Full-chain's original delivery worktree remains clean.

Compact original receiving outputs remain in
`WORK/shared-host-lifetime-20261009-09hcswhn/theory-receiving-IAjUNzRc`, at
`science-paths-s1K5WF` (about 3.3 MiB) and `partial-stop-KxaaOq` (128 KiB).
The existing probe scripts use the selected checkout's generated bundle; no
probe source or environment was copied. Test-owned processes have exited and
ordinary temporary fixtures were cleaned. Keep this isolated uncommitted source
and these two small receiving outputs until full-chain has recorded its source
and completed receiving; then retire the temporary dependency under the existing
work-unit retention rule. The earlier dirty worktree and original audit evidence
are preserved, not silently overwritten or removed.

Next: full-chain reviews the coupled diff and actual consumer evidence, publishes
the correction to #213, and obtains independent review of that resulting head.
No commit, push, merge, issue closure or acceptance on the receiver's behalf is
part of this local handoff. The finite correction is concluded here; unrelated
mathematical research and joint release retain their own owners and criteria.

## Full-chain receiving of the ownership correction — 2026-10-10

Full-chain reviewed the coupled delivery against `d32adcd3f` and the additional
[late-start independent finding](https://github.com/TanTsiChen/autoTQFT/pull/213#discussion_r4238249435).
The earlier no-findings review does not cover that reproduced boundary. The
receiver accepts the two production files, three affected test files and
operating guidance unchanged from `lifecycle-refactor`; the report above is
preserved and this receiving record is appended. Original ledger events are
replayed through the official writer without replacing the full-chain checkpoint.

The resulting ownership is appropriately scoped: one actual startup/release
responsibility survives the caller's readiness timeout; one observer owns its
deadline, cancellation and retry pacing; Python reports process identity and
liveness; the existing run surface joins the writer before sealing. The caller's
duplicate polling loop and fixed disposal sleep are removed. No new scientific
rule, persistent lifecycle registry or external DSH-package change is introduced.
No further actionable defect was confirmed in the inspected delivery.

Independent validation on the receiving source:

| Selection | Result and scope |
| --- | --- |
| Python transport | All **18** cases pass in 10.823 s. Includes explicit stop/cleanup, original request identity, delayed process exit and observation failure. |
| DSH lifetime/policy/drift | All **73** cases pass in 100.41 s. Includes actual 32-second startup, disposal before readiness, lost attach/detach acknowledgements, successor ownership, cancelled retry waits and original accounting. |
| Actual launcher consumers | **20** selected cases pass in 159.80 s; the other 61 are unselected. Includes method run/reuse, complete scalar/matrix category evidence, configured/PATH startup, initial/follow-up numerical supervision, pause/continuation, frozen comparison/history, delayed orderly/failed exit and lattice authoring/recovery. |
| Unchanged original scientific probe | Six complete NF/NFR positives, invalid-R rejection, backend nonresult, explicit stop and subsequent verification pass. Ten validations settle once, eight original records reopen without computation, and six initial proof files remain byte-identical. |
| Unchanged original interrupted-prefix probe | One completed report stays readable and charged once; the interrupted remainder is unresolved with no pending reservation. |
| Build and structural checks | TypeScript build and diff checks pass. The native common gate remains required when publishing the committed head. |

These are **111 distinct selected tests plus two receiving probes**, not a full
release gate or live-model research run. Launcher inference is scripted; its
Worker and scientific operations are real. The matrix controls retain their
small multiplicity-one scope. Unrelated mathematical research and numerical
reconstruction were not received or rerun.

Compact `pr213-lifecycle-receiving-*` logs and source-byte bindings remain in
the existing external work unit. The receiver's only retained scientific probe
outputs are `science-paths-rGLGJo` (about 3.3 MiB) and `partial-stop-B0OCXF`
(128 KiB) under the existing receiving directory. Their processes have exited;
ordinary temporary tests cleaned their fixtures. No new checkout, environment
copy or database snapshot was created. The delivered dirty worktree is preserved.

The implementation receiving duty is complete. Publish this correction to #213
and obtain independent review of that new head; #211's dependency and #171's
remaining integration/closure are separate. Nothing is automatically merged.


## Merge closeout — 2026-10-10

The user authorized merging PR #213 after independent review. Three reviews of
`5f2dd10fd70c67416e1a4ded7247ca12683d1ce6` found no actionable issue:
[105 selected tests](https://github.com/TanTsiChen/autoTQFT/pull/213#issuecomment-6100386615),
[the second review](https://github.com/TanTsiChen/autoTQFT/pull/213#issuecomment-6100393409)
and [106 selected tests](https://github.com/TanTsiChen/autoTQFT/pull/213#issuecomment-6100397950).
Their selections overlap and are not summed.

PR #213 merged at `d2bd7cf7318a6c7a088989a9997d0169084cc505` into its declared
base, `publish/lattice-research-core-20261009`. The complete merge tree is
identical to the independently reviewed head. This is a merge into #211's
publication branch, not `main`: #211 has not yet received independent review.
Its lattice changes retain that separate review obligation. Issue #171 remains
open until main integration and its closure decision.

Bounded checks on the actual merge commit:

- **18 Python transport tests passed** in 10.948 s.
- **Nine actual-launcher cases passed** in 128.94 s: exact method input/reuse;
  complete scalar evidence; complete matrix NF and NFR with identity uncomputed;
  accepted numerical pause and original-job continuation; frozen comparison and
  retained-history continuation; pending numerical operations before initial and
  follow-up supervision; and lattice authoring/feedback. The other 72 composition
  cases were deliberately unselected.
- TypeScript build, tree equality and both remote privacy checks passed.

All selected cases passed without a repair. Launcher inference was scripted;
Worker, scientific tools, execution and retained evidence paths were real.
These checks reuse the preceding scientific qualification and do not claim a
live-model campaign, full scientific release, reboot survival or numerical
reconstruction receiving.

The source checkout was reused for closeout; no new checkout, environment or DB
copy was created. Compact `pr213-merged-*` logs remain in the existing external
work unit. Test fixtures cleaned their temporary outputs. The two original
scientific receiving outputs and source/environment bindings remain as described
above. The isolated owner delivery is no longer a full-chain receiving
dependency: its accepted implementation is recoverable from `5f2dd10fd` and the
merge. Its owner may retire temporary source under the existing retention rule;
this closeout does not delete another session's work.

The finite shared-host implementation/receiving task is complete. Main
integration belongs to #211's review, followed by consequential lattice
construction and separately delivered numerical work. No further lifecycle
redesign or unrelated mathematical campaign is required by this closeout.

## Theory closeout of the merged delivery — 2026-10-10

Theory checked the remote merge and the receiver's closeout at `c56c03fa4`.
The two production files, three affected test files and operating instructions
in the local owner delivery are byte-identical to accepted `5f2dd10fd`.
The complete `d2bd7cf73` merge tree equals that reviewed head; the receiver's
later closeout changes only documentation and task records. The independent
106-test review and the receiver's post-merge checks above apply to that code.

This concludes theory's bounded shared-host implementation and receiving.
It does not merge #211, close #171, receive numerical reconstruction, or finish
the joint release. At this checkpoint, remote main remains `8f468f285`;
the theory development branch already includes it. The unreleased #211 lattice
implementation is not silently imported into theory to claim baseline alignment.
When #211 is independently reviewed and merged, receive that main increment
and reconcile its shared records without repeating unchanged science.

The local Status, Roadmap, task checkpoint and existing handoff now reflect this
boundary. Compact reproductions, logs and original proof outputs remain in the
existing work unit. The delivered temporary checkout is no longer an integration
dependency; its implementation is recoverable from the accepted Git source.
Active research, original scientific records and other-owner worktrees are
unchanged. No new mathematical or live-agent qualification is claimed.

The owner checkout `lifecycle-refactor` was then retired (about 97 MiB), after
confirming no process/pane used it and no unique untracked research output was
present. The full uncommitted diff, including local coordination records, is
retained in `WORK/shared-host-lifetime-20261009-09hcswhn/lifecycle-owner-uncommitted.patch`;
its reverse application was checked against the original checkout before removal.
Recover it on source `d32adcd3f` if needed; the accepted implementation itself is
already in `5f2dd10fd`. Shared environment/dependency symlink targets, the receiver
checkout, earlier dirty audit checkout and original scientific outputs were
not removed. No running research was stopped. The theory-side ordinary common
development gate, task-ledger validation, scoped privacy and diff checks pass.
That local coordination gate is not a second post-merge scientific qualification.
