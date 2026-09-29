# Numerical result and state lifecycle

Date: 2026-09-28. Base: `5ff726a2`. Scope: numerical study continuation,
calculation inputs, collected ED/MPS evidence and independent exports.
The PR #98 review repair starts from `a25c9e9b`, which includes main `c802a207`.

The audit at `6a41917c` reopened lifecycle closeout: retiring an independently
archived producer blocked continuation and whole-study inspection, including
due agent review. The [repair below](#archived-collection-repair-and-qualification)
separates restored accepted evidence from live C operations and qualifies the
actual host continuation. Native publication and the requested fresh remote-head
review are reported on PR #98. This is not a scientific-release qualification.

## Decision and boundary

PR #95 was closed without merging. This delivery replaces only its numerical
responsibility; category/proposer storage, operator thread identity and shared
category serialization belong to a separate full-chain review. Qualified
numerical continuation and selected-input controls from that work are reused,
with the lifecycle decision made explicit at the existing export boundary.

Scientific results and raw states have different lifetimes. Keep the physical
definition, geometry/basis conventions, parameters, energies, quality/coverage,
measurements, analyses and negative outcomes. Keep raw ED/MPS states when
further measurements, comparisons, initialization or rechecks need them.
Observed solve cost and size inform that decision; neither is an automatic
deletion rule. Correct execution isolation takes precedence over space savings.

## Resulting implementation

1. An unfinished study has one scientific owner and one live writer. Each
   continuation uses a fresh invocation/checkpoint; it does not copy all prior
   states. Occupied invocation directories and stale handovers are rejected.
   Completed studies remain frozen and enter later work as history.
2. Solves receive the physical definition and numerical policy. Detached
   measurements receive their selected original states and derived evidence,
   without the complete research catalogue. Collected C output remains at its
   original owner until independently exported.
3. `export_numerical(..., retain_states=...)` keeps all available states by
   default, selected experiment states with a list, or completed results with
   `[]`. It validates source evidence, omits unselected arrays before copying,
   reopens the independent destination, then publishes it. Original owners
   remain untouched. The destination must be outside all original owners,
   including referenced C output and historical-state directories. This
   operation does not migrate pending jobs.
4. A small packaging record distinguishes deliberately omitted states from
   missing or corrupt retained states. Existing scientific bindings and IDs
   stay unchanged. Result analysis, comparison and feedback remain available;
   remeasurement or warm starts require the original selected states. A fresh
   eigensolve cannot silently substitute for an old MES basis.
5. Available original C source snapshots travel with exported collections and
   remain checked against the original request. Older source bindings alone
   are not described as recovered code. Direct in-process work still needs
   creator-retained source and runtime information at closeout.
6. Required source/input/output isolation remains independent. Private file
   clones can share filesystem blocks; ordinary copies are the fallback.
   Writable inodes are not shared and numerical precision is unchanged.

`numerical_storage` owns location resolution, atomic publication and the writer
lock. Existing research, execution and handoff owners consume those functions;
there is no global garbage collector, new scheduler, scientific stopping rule
or model-specific retention policy.

## Initial implementation validation

All 286 focused tests passed in 191.068 seconds:

```sh
python -B -m unittest -f \
  autotqft.realization.numerical_jobs_test \
  autotqft.realization.numerical_program_test \
  autotqft.realization.study_handoff_test \
  autotqft.realization.numerical_execution_test
```

The lifecycle inventory, task ledger and whitespace checks also pass. The
ordinary repository G0/G1 push gate remains required; its publication outcome
is recorded on the PR rather than claiming an unexecuted gate here.

The focused suite exercises actual tiny dense ED, standard sparse low-energy
solves, native finite MPS and the persistent local C backend. Controls remove
disposable original owners after export, remeasure selected retained frames,
reuse MPS initial states, reopen completed finite TEE/MES/action results, and
pass results-only evidence through comparison and proposer feedback. The
category in the last transport control is a fixture; it does not qualify a
physical phase or category theorem.

Adverse controls include occupied invocation roots, nested export destinations
(including path aliases and referenced owners), process loss, stale
checkpoints, interrupted writes, corrupted or absent unmeasured historical
states, copy corruption before publication, lost source snapshots and ordinary
copy fallback. Collection still streams original arrays without deserializing
them and checks each selected scientific file once per collection operation.
Repeated reads of the small host location map are not extra state reads.

The numerical runtime uses Python 3.12.13, NumPy 2.5.1, SciPy 1.18.0,
TeNPy 1.1.1, h5py 3.16.0, petsc4py 3.25.4 and slepc4py 3.25.1,
with two configured threads per focused job. Existing compatible dependencies
are reused; source and output ownership remain separate.

This is a storage/execution qualification. It does not qualify autonomous
extraction on the six release benchmark models or declare the numerical first
release complete. No long scientific E2E is started for this bounded change.

## PR #98 repair and analogous-boundary audit

Both independent findings are real. An error-only continuation could replace a
newer accepted checkpoint and lose the failed request. Direct entanglement
measurements also performed two full state-binding scans for dense ED and
three for native MPS, instead of one. These findings concern research history
and repeated I/O; they do not demonstrate incorrect eigenvalues or observables.

The repair gives each existing boundary one responsibility:

- Writer handover compares the complete accepted checkpoint before reopening
  states or changing ownership. The restored view uses those same bytes.
  Ordinary historical reads need not be the latest writer checkpoint.
- State resolution checks whether a payload was supplied or deliberately
  omitted. Estimates inspect required metadata. Actual loaders validate the
  original state and retain their model, basis, dtype and sector checks. MPS
  loading also checks its original summary without rerunning its estimate;
  warm starts cannot accept missing or changed source metadata.
- One preparation, intake, reopening or export operation shares its checked
  reader through its existing consumers. No binary payload is cached. A new
  operation starts fresh, and an exported copy is independently checked.
- A repeated ED path point reuses its selected columns. It does not reload the
  full archive or change the ordered path, its links or physical operations.

The additional audit found the same repeated-read problem in history-task
preparation, portable intake, nested C-producer reopening and export. A real
history-preparation probe counted two scans of its source state; the regression
now requires one. The 12-point transport control uses two source experiments,
loads each once, releases each full archive before loading the next, and keeps
the original 12-point order. These are reuse improvements to existing paths,
not new transport or scientific-analysis capabilities.

The audit also traced error-only and normal continuation, current and historical
ED/MPS measurements, MES and sector dependencies, MPS initialization, C
submission/collection, and result-only exports. The worker persists checkpoints
before returning tool replies. Collection reopens original source evidence
before accepting results, including a repeated collection. Saved MES overlap
already consumes retained small matrices. Those responsibilities remain intact.
Independent executor validation and later scientific consumption remain
separate; the change introduces no cross-job cache or unverified read mode.

Validation after the repair:

- **343 affected tests passed in 212.299 seconds**, covering the four original
  modules plus `autotqft.realization.mps_test` (212.936 seconds including driver
  startup). Tests used actual small dense/sparse ED, native MPS and local C jobs.
- After the final MPS summary-preservation adjustment, **54 affected controls
  passed in 42.594 seconds** (43.097 seconds including startup): the complete
  native MPS module and the public ED/MPS read, intake and export control. These
  overlap the 343 tests; they are not 54 additional independent algorithms.
- Both runs retained their source diff and confirmed it was unchanged during
  execution. The ordinary clean-commit G0/G1 publication result belongs on the
  PR. No long LLM scientific campaign was launched.

The controls require one full state-binding check per direct ED/MPS measurement,
zero full-state scans for metadata estimates, and one check per distinct
source/destination during reopening, intake and export. Missing files, changed
bindings, corrupted states and unmeasured historical arrays remain adverse
controls. During development, regression testing corrected the distinction
between unsupplied history and lost registered files. A native MPS test also
still assumed a copied historical directory; it now resolves the actual retained
owner and executes the original overlap and variance checks.

## Actual-owner isolation audit

The independent review at `53fce56b` found a further real defect: preparation
protected the selected invocation path, but a continued invocation could read
its scientific data from another directory. A new task placed below that
directory changed the completed study's inventory and made it unreadable.
The earlier audit of read reuse did not qualify this combination of paths.

Small public-API controls reproduced analogous failures before their repair:

| Boundary | Reproduced consequence |
| --- | --- |
| History-task preparation in a shared study or original C result | The source study no longer reopens with its recorded accounting. |
| New invocation or execution receipt within a historical C frame owner | Collection reopening rejects added original outputs. |
| Reconnection from a C receipt into its original result directory | A fresh invocation is accepted but makes the earlier collected study unreadable. |
| Export into a prepared, uncollected C job's input | Export succeeds; the original job then fails its frozen-input check. |

These are evidence-integrity and execution failures. They can interrupt agent
research or leave an apparent successful preparation/export whose source is
no longer usable. The probes do not show changed eigenvalues, eigenvectors or
topological observables, and operational failure is not a physical rejection.
Ordinary external destinations remain valid. Tests use disposable originals;
no retained scientific campaign is modified to reproduce a failure.

The repaired responsibility is shared, rather than a separate path exception
in each caller:

1. `numerical_storage` resolves the actual scientific owners and checks a new
   output before any directory creation. Tasks add their selected historical
   frame locations; a continuation uses its accepted study's locations.
2. Task preparation, invocation startup, C connection/stage entrypoints,
   comparison/initial/follow-up handoffs, export and the numerical consumers
   in loop/recovery/cohort/report preparation use this same check. This includes
   higher-level parents, whose creation cannot wait for a child tool to refuse.
   The actual agent launcher calls the worker's read-only preflight before
   creating either its workspace or DSH home. Worker-only checks otherwise
   leave a write-before-refusal gap in the real launch path.
3. One job-attachment operation registers the existing C location as soon as
   a request is accepted or reconnected. Pending jobs are dependencies too.
   Collection alone validates and accepts scientific output. Already collected
   independent exports retain their own owners when reconnecting.
4. Mutable invocation/connection records and scientific data remain distinct.
   A connection outside scientific directories can be reused from an older
   invocation. New outputs cannot be placed in original state or C job trees.

No new storage format, controller, global path registry, extra state copy or
scientific decision rule is introduced. Location checks read small metadata;
the previous one-payload-check controls remain applicable. This is a review of
the numerical chain and its direct consumers, not an all-repository filesystem
sandbox or proof that arbitrary external host writes cannot damage evidence.

Full affected regression also caught an overly broad first version of the
compute guard: a standalone MPS request file and its separate output may share
a temporary parent. That arrangement does not modify an input. The correction
protects the actual declared file/task/frame owners; it does not classify every
input file's parent as an immutable tree. C's explicitly registered job trees
remain protected. A lost pending execution can still have its accepted research
records exported, without inventing results or relaxing collected-output checks.

The added regression controls execute actual small ED and C jobs, reuse the
original frame for entanglement, pass evidence through comparison and a real
scripted research loop, and verify normal continuation and exports. They check
that refused destinations do not exist and the original evidence still reopens.

Qualification of this increment:

- **354 affected Python tests passed in 220.600 seconds**: the five numerical
  modules above and five direct worker controls. This includes six added
  regression tests and actual dense/sparse ED, native MPS and C execution.
- The five separately retained before/after probes now reject conflicting
  outputs before writing; their original evidence remains readable.
- The final extraction of the shared invocation check for the launcher passed
  **18 affected Python controls in 11.855 seconds**, including the previous
  error-only checkpoint, single-payload-check and native MPS entrypoint tests.
  These are selected from the 354, not additional independent qualifications.
- TypeScript compilation passed. **Six selected real-launch composition tests
  passed in 21.916 seconds** using the real DSH host, Python worker and C backend
  with a keyless scripted model. They cover workspace/home isolation, inline
  and detached historical measurements, persistent experiment selection,
  reconnection, and computation surviving agent disposal for dense/partial ED.
  The other 20 composition tests were not selected.
- Each run retained its tested source diff and confirmed that it was unchanged
  during execution. The ordinary publication gate has not been rerun for this
  uncommitted increment; the earlier clean-head gate is not its qualification.

This bounded lifecycle qualification does not require a long model-driven
scientific benchmark or establish the numerical scientific release.

## Enclosing-container audit correction

The subsequent independent review found a gap still present in the unpushed
actual-owner repair: a history-only study records the frame directory but has
no job of its own. Protecting that directory did not protect the containing C
output. The previous 354-test result therefore did not establish closure of
this class of failures. Its adverse destinations were inside the recorded
owners, without the enclosing-container/sibling combination.

Seven actual ED/C probes exercised the previous local repair:

| Operation from history-only evidence | Previous outcome |
| --- | --- |
| Export beside the original `numerical/` directory | Accepted; original study reopening and C collection then failed. |
| Export beside `study/` within C `work/` | Accepted; ordinary study reopening passed, but full C collection failed. |
| Export into original C `source/` | Accepted; C rejected its changed frozen source inventory. |
| Prepare a second historical task, or start a fresh invocation, beside the frame directory | Both accepted; original study reopening and C collection then failed. |
| Create a connection in the same pool's original job | Already rejected; original evidence remained readable. |
| Export beside a frame in an independent exported collection | Accepted; the exported producer became unreadable. |

This distinction between the study reader and complete C accounting matters:
passing one reader is not evidence that the whole execution remains reusable.
The reproduced failures change storage accounting, not the computed energy or
observable. They can still interrupt research, collection and handoff after an
apparently successful operation. They cannot support a physical rejection.

The shared owner resolution now recognizes enclosing invocation/archive and C
containers from existing record locations along the selected evidence path.
It does not add fields to scientific records or host maps, copy more states,
scan payloads, or create a global directory registry. History-only references,
further history preparation, worker/host startup, connections, export and the
existing loop/report consumers use the same resolved boundaries. Numerical
stages retain their ordinary input-to-work execution inside their own C job;
mutable connection records outside scientific directories remain reusable.

The audit also confirmed a filesystem alias gap: on a case-insensitive
filesystem, two spellings can resolve to different path strings while naming
the same directory. Containment now checks existing device/inode identities as
well as resolved path containment. It does not impose case folding on other
filesystems. The public preparation regression covers actual spelling aliases
where the host supports them and retains the distinct-path case elsewhere.

Final qualification of the combined local increment:

- **356 affected Python tests passed in 231.950 seconds** (232.658 seconds with
  driver startup), including the five numerical modules and five worker controls
  above. New controls use actual dense ED, sparse ED and native MPS through C;
  both original and independently exported producers remain readable after
  refused writes. A different execution pool is used for the historical
  connection control so the result does not rely on protecting only the new
  connection's pool.
- All seven before/after probes now refuse before writing and preserve both
  original study reopening and original C collection. Two additional real
  launcher probes reject a workspace beside an original frame and a DSH home
  elsewhere in its C output before creating either destination.
- TypeScript compilation and **six selected real-launch composition tests**
  passed; the tests took 22.424 seconds. These retain real workers and C jobs
  with a keyless scripted model. The other 20 composition tests were not selected.
- Positive controls retain actual historical entanglement measurement after
  independent export without another solve, native warm starts, normal stage
  outputs, pending-job recovery, errors across continuation, explicit results-only
  exports and one full payload-binding check per direct measurement. Missing or
  corrupt registered evidence remains a failure, not a deliberate omission.
- Tested source was unchanged during each run. Lifecycle, ledger, whitespace
  and changed-file privacy checks pass. The combined increment remains local;
  publication and its ordinary G0/G1 gate are separate outstanding steps.

The reviewed chain covers actual numerical dependencies and their direct
consumers. Low-level state writers operate in their already selected fresh
calculation directories; this repair does not turn storage into a filesystem
sandbox or change the physical reliability criteria. Six-model autonomous
scientific-release qualification remains a separate obligation.

## Shared-root and frozen-input audit correction

An independent review of `1e38262f` found that continuing invocation A into B
protected B and `A/numerical`, but not the enclosing A directory. Actual dense
ED reproduced a results-only export under `A/archive` that reopened correctly
yet disappeared from its published location when A was moved away. Repeating
with all states retained gave the same outcome. An external sibling archive
survived and reopened unchanged. The defect concerns independent retention,
not changed eigenvalues or observables.

The analogous-boundary audit reproduced two additional paths on that head:

- Preparing a task from the original `inputs/model.json`, without a history
  argument, could write a new task into the original `runs/` inventory and make
  the original study unreadable.
- Both calculation entrypoints accepted fresh output directories within a
  selected C job's frozen `input/` or `source/`. Four actual subprocess probes
  returned successfully and then failed the original C inventory check.

The shared input-owner resolver now handles physical definitions, actual shared
roots and selected external dependencies consistently. Independent-output checks
include their enclosing invocation/archive/C containers. Existing task, worker,
launcher, export, comparison, follow-up, loop, recovery and report consumers use
that shared resolution. It reads directory metadata, not state payloads, and
adds no ownership registry or artifact format.

Calculation and independent retention have different output responsibilities.
A C calculation protects its frozen input/source trees while retaining its own
writable `work/`, even when the execution pool is hosted inside an invocation.
A first local implementation incorrectly inherited that outer invocation's
protection into C work; a real hosted-pool execution control exposed this and
the final resolver stops that calculation's enclosure at its C boundary.
Mutable connection reuse outside scientific directories remains permitted.
This does not authorize rewriting completed results or change C accounting.

Validation on the unchanged combined implementation:

- **358 affected Python tests passed in 217.972 seconds** (218.601 seconds
  including driver startup), covering the five numerical modules and five
  worker controls.
- TypeScript compilation and **seven selected real-launch composition tests
  passed**; the latter took 23.967 seconds. They exercise both historical and
  continuation startup, workspace/home rejection before writes, historical
  measurements inline and through C, reconnection and execution surviving agent
  disposal. The other 20 composition tests were not selected.
- The four before/after C subprocess probes now refuse before creating output
  and preserve complete frozen input/source inventories. The model-only
  preparation probe likewise preserves the original study after refusal.
- Actual dense ED, sparse ED and native MPS controls continue through A to B to
  C, reject exports nested inside A, and reopen/re-export external all-state
  and results-only archives after A is moved away. Fresh historical measurements
  consume the independent retained states without another solve.
- Comparison, initial/follow-up preparation, loop/cohort, recovery and report
  controls protect both the shared data directory and its enclosing invocation.
  The hosted-C positive control computes and collects successfully without
  changing its host's accepted scientific records. Existing mutable connection,
  pending execution, warm-start and single-payload-check controls also pass.

The first JavaScript build invocation requested dependency reinstallation;
that request was declined. Calling the existing TypeScript and Vitest entrypoints
completed qualification without reinstalling dependencies. Test studies and
created build outputs were removed; small reproduction and validation logs
remain with the work unit outside the checkout.

The audit covers the selected numerical dependencies and their direct
consumers. It is not a filesystem sandbox or a claim that unrelated host
writes are prevented. Scientific result binding, double precision, solver
selection, measurement criteria and model-blind research policy are unchanged.
The increment has completed focused qualification. Publication and independent
review are tracked separately; these storage controls do not qualify the
six-model scientific release.

## Dependency-preserving transition audit

The independent review of `917edfd1` found that an unfinished checkpoint kept
its pending job in the scientific ledger while export discarded the original
execution location. A second export could then write into that job's frozen
input. Earlier controls separately covered pending-job export/reopen and
completed-result re-export. They did not continue operations from the exported
pending checkpoint. Equal reopened scientific records therefore concealed a
lost operational dependency; passing those controls did not close the lifecycle
claim.

Four actual C before/after probes cover prepared solves, completed but
uncollected solves, prepared measurements, and completed but uncollected
measurements. All four reproduced the defect on the published implementation:
reopened records stayed equal, nested export succeeded, and the original C job
subsequently rejected its frozen source/input inventory. After the correction,
all four refuse before creating the destination and the original job remains
readable with its complete frozen inventory.

The implementation distinguishes responsibilities at the existing export
boundary. Each uncollected job keeps its original absolute location in the
existing storage map; its live source/input/work tree is not copied. Completed
collections and retained code are copied into the archive, removing their
original-pool dependency. Mixed checkpoints retain both correctly. A known
pending location remains recorded even if the job is temporarily unavailable.
If packaging has already lost that location, export refuses before making
parent/staging directories and directs the caller to reconnect the original C
execution. The existing reconnection restores the location without a new solve.
No additional storage registry, hash envelope, scheduler or lifecycle module
was introduced.

The audit traced the complete supported numerical path:

| Transition | Scientific or execution requirement | Checked behavior |
| --- | --- | --- |
| Prepare/submit/reconnect | Preserve the accepted C identity before results exist. | Existing connection attachment records the original owner; no replacement computation after continuation. |
| Continue accepted research | Preserve states, errors and the current writer; do not mutate another invocation. | Existing complete-checkpoint, writer, interrupted-write and occupied-root controls passed. |
| Export/re-export unfinished research | Preserve every remaining job dependency. | New dense ED, matrix-free ED and native MPS controls use three exports, temporarily remove/restore the producer, then resume and collect the same job from the exported checkpoint. |
| Collect an exported mixed study | Check original measured states and retain nonresults as nonresults. | A collected solve plus an uncollected measurement survives repeated export and reconnects. Successful results equal direct measurements; cancelled measurement remains unavailable. |
| Export completed evidence/select states | Remove dependence on the original pool only after retained results are independent. | All-state and results-only archives reopen/re-export after moving original jobs/pools away. History remeasurement on retained ED/MPS states reproduces the original entropy without another solve. |
| History, MES/sector and MPS reuse | Preserve original state/basis bindings, conventions, quality and availability. | Existing portable-history, omitted/corrupt-state, MES/sector source, MPS warm-start and single-payload-read controls passed. |
| Agent/consumer startup and derived output | Reject writes into scientific owners before creating workspace/home/staging. | New actual launcher control consumes a twice-exported pending checkpoint and rejects both invocation and home destinations in C input/source/work. Existing comparison/follow-up/loop/report controls passed. |

Qualification results: **361 affected Python tests passed in 229.174 seconds** (229.811 seconds including driver startup). TypeScript compilation and **eight selected actual-host composition controls passed** (27.267 seconds of tests). The other 20 composition tests were not selected. The tested source stayed unchanged throughout the combined run.

The first extended positive test run exposed an incorrect test expectation:
direct `measure` returns its resource reference directly, whereas C collection
returns it under `measurement`. Correcting the test caller required no runtime
API change. The final controls exercise complete operations from the exported
checkpoint, rather than comparing storage dictionaries alone.

This work qualifies the selected storage transitions and their consumers. It
does not establish the six-model autonomous scientific release, replace the
numerical accuracy controls, or claim that unrelated host mutation is prevented.
The audit found one shared production defect with the four reproduced execution
forms above; no further actionable defect was identified in the other inspected
transitions and selected controls. An unfinished checkpoint remains dependent on
its original live execution until collection; it is not a migrated job.

Temporary test studies, state payloads, generated JavaScript and the owned
link to the reused dependency installation are cleaned after qualification.
Small before/after probes, logs and the tested source diff stay with this work
unit outside the checkout. Shared environments and other running campaigns are
unchanged. Focused qualification is complete; publication and independent
review are tracked separately.

## Archived-collection and live-execution audit

The [independent continuation finding](https://github.com/TanTsiChen/autoTQFT/pull/98#discussion_r4127448653)
and its two confirmations concern a genuine remaining execution blocker.
`connect()` constructs `StudyJob` before consulting a restored collection;
that constructor always opens the original C job. The exported scientific
evidence is already independent, but the execution connection still treats
every historical entry as a live producer dependency.

The numerical audit on unchanged `6a41917c` confirms two affected boundaries:

1. **Continuation:** export a collected solve and a pending measurement,
   retire only the collected solve's original C directory, then continue with
   the original connection. The archive reopens and the pending job's complete
   prepared input still validates, but startup raises `Unknown execution job`.
   The same failure occurs with an archived collected measurement beside a
   pending solve, and with a pending native MPS warm start.
2. **Whole-study inspection:** continue while the original producer is still
   available, then retire it. `numerical-study.inspect({})` visits every
   `session.jobs` object, including collected ones, and fails on the retired
   producer. An explicit inspection of the pending job succeeds. This matters
   beyond an inconvenient query: `reviewNumericalJobs()` requests the whole
   view before filtering out collected entries, so this exception prevents the
   pending job from receiving its due agent review.

The second path remains relevant even if startup alone is repaired. The
retained/live distinction must survive later inspection and operation dispatch;
requiring all original C directories forever would defeat independent export.
No new incorrect energy, entropy, eigenstate or phase verdict was observed.
The proven effects are inability to continue research and interruption of the
review/reminder loop while valid numerical work remains runnable. These can
withhold usable results and quality review; they are not eigensolver failures.

### Actual focused evidence

Six disposable public-worker/C chains ran in **16.422 seconds**:

| Accepted evidence and remaining execution | Observed result after independent export and producer retirement |
| --- | --- |
| Dense ED solve plus pending entropy measurement | Reconnection and whole-study inspection fail; targeted pending inspection, execution and collection succeed after connecting before retirement. |
| Matrix-free ED solve plus pending entropy measurement | Same failure boundaries; local and detached entropy reproduce the original retained-state result. |
| Native MPS solve plus pending entropy measurement | Same failure boundaries; retained MPS remeasurement and original pending measurement collection succeed. |
| Collected measurement plus pending independent solve | Retiring the measurement producer also blocks reconnection and whole-study inspection; the pending solve itself completes and collects. |
| Native MPS solve plus pending MPS warm start | The prepared warm start remains intact and completes using its frozen inputs; connection and aggregate inspection still fail on the retired collected producer. |
| Completed results-only archive with original pool unavailable | Reopening and continuation without the obsolete connection succeed; omitted-state measurement is correctly refused and scientific analysis can still finish. |

The first five chains use repeated exports. Each control first demonstrates
failed continuation with the producer absent, then restores it solely to
establish the connection and removes it again before subsequent operations.
This isolates later operation behavior without patching production code or
editing the connection index. The retained local entropy is unchanged in all
five cases. Successful pending measurements equal direct measurements of the
same retained state. Pending solve/warm-start cases retain both accepted runs.
Completed archives continue to reopen after the tested producer has retired.

A separate **1.625-second** focused harness control executes the unchanged
exported `reviewNumericalJobs` function, transpiled from its source AST, against
a real numerical Worker and real C records. With the collected producer absent,
the calls stop at `ledger` then `numerical-study.inspect`, with **zero follow-up
callbacks**. Restoring only that producer makes the same function issue **one
due-review callback**. This is a real review-function/Worker composition check;
it is not a full DSH launch, model inference, or autonomous scientific campaign.

**18 selected existing controls also pass**, covering state validation and
omission, repeated export and owner isolation, pending-location recovery,
collection read/write failures, cancelled nonresults, measurement retries,
execution identity, transport reuse and lost-preparation acknowledgement.
The first test command selected the acknowledgement case from the wrong test
class: 17 controls passed and the remaining selector failed to load. Running
that unchanged case from `DirectJobsTest` passed. The original selection error
and corrected run are retained; no production repair was required for it.

### Responsibility review and repair scope

The common cause is a missing lifecycle distinction in the execution layer,
not missing state bytes in the independent archive. `session.ledger.jobs`
retains historical execution facts, while `session.jobs` holds C operations;
currently a collected entry is restored into both with a live `StudyJob`.
Export removed the storage dependency, but connection and observation did not
remove the corresponding execution dependency.

The smallest resulting scientific chain should use the existing accepted
collection reader for completed evidence and the existing C connection only
for executions that still need it. A repair must cover:

- Restore archived collections after validating their local evidence and
  original job/request identity, without calling a retired producer.
- Reconnect uncollected jobs with their original identities and locations;
  never silently replace a missing pending job with a new solve.
- Make aggregate inspection and the due-review loop independent of retired
  completed producers. Archived terminal facts are not live observations.
  Absent historical progress logs must not suppress another job's review.
- Preserve idempotent completed `collect`/submission retries and explicit
  operation behavior. Avoid a fix that merely removes an entry from startup
  and makes it disappear or launch again through a later verb.
- Keep corruption, altered bindings and deliberate state omissions distinct.
  Do not skip scientific checks to make continuation succeed.

The audit traced preparation, submission/reuse, continuation, collection and
retry, export/re-export, explicit/aggregate observation, periodic agent review,
ED/MPS state reuse, MPS warm starts, and downstream retained-result readers.
No additional actionable defect was established in those inspected paths.
In-place collections still legitimately depend on their original owner;
pending executions still depend on C; omitted states cannot support new state
measurements. Those are not the independent-collected-evidence defect above.

The prior transition tests retired the pool only after every job had been
collected. They therefore qualified complete archive independence but missed
partial retirement in a mixed study, and did not check the aggregate view used
by the review loop. Future qualification must retire each dependency when its
consumer actually becomes independent, then exercise the next public operation.
This is a test coverage correction, not a new storage or scheduling framework.

No full scientific E2E was started: these deterministic failures were reproduced
at the actual Worker/C and review-loop boundaries. A long Hu/Ising campaign
would add no diagnostic value for this defect. That audit made no production
repair; the subsequently authorized repair and its controls follow below.
All audit workers and observers exited; disposable ED/MPS states and C jobs
were cleaned. Only small scripts, logs and structured observations remain in
the local work unit, with recoverable source at `6a41917c` and the reused
qualified numerical runtime. Other campaigns and environments were untouched.

## Archived-collection repair and qualification

`connect()` restores accepted collections from the evidence already checked by
the ordinary continuation reader. It reconnects only uncollected executions to
their original C requests. No new storage format, scheduler or validation layer
is introduced. Collection status is derived from the existing ledger instead
of a second mutable flag.

Restored jobs stay visible as `retained_collection` facts. Their repeated
submit/collect calls acknowledge the original result without relaunching or
reopening its producer. Their historical live logs are explicitly unavailable;
that does not block another job's progress or review. Original collected states
remain checked by retained readers and measurement tools. Missing pending jobs,
changed connection identities and corrupted archived results or arrays still
refuse restoration. An unavailable pool can be reported without discarding a
completely collected archive.

The new public Worker/C control covers dense ED, matrix-free ED and native MPS
with a remaining entropy measurement, a collected measurement with a pending
independent solve, and a retained MPS with a pending warm start. It exports
twice, retires only the collected producer, continues through the original
connection, inspects all jobs, retries accepted operations and finishes the
same pending request. Entropy agrees exactly with the original control. A final
results-only archive still permits analysis with the entire old pool unavailable
and correctly refuses a new measurement requiring omitted states.

The affected Python run executed **363 controls**: 358 passed, while five old
read-counter controls failed only because they required an additional state
scan for a restored collection acknowledgement. The initial failure logs remain
retained. Those assertions now distinguish first collection from already
validated restoration; their corruption/refusal assertions are unchanged.
All five and the extended identity/corrupt-array control then passed in
**20.830 seconds**. The initial six selected continuation controls also passed.

A separate **2.495-second** actual Worker/C probe confirms that a missing
pending producer is refused without replacement, an archived cancellation stays
`unavailable` beside a successfully completed solve, and a complete archive can
continue new research through a different pool after the old pool is retired.

TypeScript compilation and **nine selected actual host composition controls**
passed; the latter took **29.632 seconds**. The added control launches the real
DSH host, bundle, Python Worker and C interface with a scripted model. After
retiring the accepted solve's producer, it yields to the ordinary review loop,
receives the due-review message, collects the original measurement, compares
its entropy with the retained direct measurement, and reopens the completed
study. It creates no replacement job. Existing owner-isolation, historical
measurement and interrupted-agent/durable-computation controls also pass.
This is focused execution qualification, not an autonomous physics campaign.

Test workers and observers have exited. Disposable states, C jobs and host
outputs were removed; small logs, scripts and the tested diff remain in the
local work unit. Source and runtime are recoverable, and unrelated campaigns
were not changed. PR #98 records the subsequent native push and independent
checkout validation of its actual published head.

## Work-unit retention

- Evidence: committed executable controls and this report; focused run logs
  remain in the creator's local work-unit output, outside the checkout.
- Source/environment: the isolated PR commit and the qualified runtime above;
  machine-local activation and credentials are not repository configuration.
- Validation and failures: the initial 286-test run and the later repair
  qualification above passed; the exact tested source and logs remain retained.
  Development exposed test instrumentation assumptions about host location
  reads; those controls now distinguish location resolution from scientific
  evidence, while retaining the single streamed-array check.
  A subsequent public-API probe caught a destination inside a referenced C
  owner reaching recursive copying. Publication was stopped before pushing;
  the common owner-containment check and actual C/history regression now reject
  it before writes. The fixed head requires a fresh ordinary publication gate.
- Consumers: no existing scientific campaign or other session's owner is
  retired by this delivery. A receiver must name any ongoing state dependency.
- Temporary material: each focused test owns and cleans its disposable studies,
  input staging and C jobs, including failure paths. No bulk historical cleanup
  or numerical-state deletion is performed by this PR.
