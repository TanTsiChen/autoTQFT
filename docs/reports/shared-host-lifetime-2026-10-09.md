# Shared Worker lifetime: implementation and receiving

## Independent main publication — 2026-10-10

The user requested separate review and repair boundaries for the shared host
and the lattice research core. This publication starts at main `33e00776f` and
extracts only the shared-host changes reviewed in #213, from `05be810a6` through
`5f2dd10fd`. Those original commits and their authorship remain in Git; this
assembled delivery preserves their author. #213 merged into #211's branch,
not main. The lattice products, storage selection, decision API and research
loop remain in #211, based on this prerequisite publication.

Python's transport and the DSH Worker implementation are unchanged from the
reviewed source. The two consumer adjustments preserve main's actual scope:
Worker construction has no unpublished research-products argument; terminal
tool delivery handles the existing numerical/comparison operations. The new
lattice decision and check-report terminal cases, including their two tests,
stay with #211. This is a publication split, not a compatibility layer, new
scientific policy or acceptance of the pending numerical reconstruction.

Validation on the main-based assembly:

- All 18 Python transport controls pass (10.951 seconds).
- All 71 distinct DSH lifetime/policy/drift controls pass: 39 lifetime controls
  and 32 policy/drift controls. An initial selection also included the two
  unpublished lattice terminal cases; both remain in the lattice publication
  rather than being asserted against an API absent from main.
- All 21 selected real-launcher cases pass (161.86 seconds), including complete
  scalar/matrix proof retention, initial/follow-up numerical supervision, paused
  jobs, frozen comparison/history, current lattice feedback and interrupted
  proposal/response recovery. The other 58 cases were unselected, not failed.
- The TypeScript build passes. Dependencies and Python runtime are reused;
  no credentials, local configuration or runtime copies enter the delivery.

These are actual local DSH/Worker executions with a scripted model. They do
not claim a fresh live-model campaign or full release qualification. Earlier
independent scientific receiving remains scoped to its named source below.
Compact split logs live under `WORK/shared-host-lifetime-20261009-09hcswhn`.
This independent publication and #211 still require their own review; no main
merge or issue #171 closure is authorized by the split.

## PR #213 corrective unit

Independent reviews of `d43ba8a15` found additional shared-lifecycle defects;
the earlier theory receiving is limited to its recorded controls and is not
overall publication acceptance. Theory prepared the user-assigned corrective
unit in an isolated branch from that head. Full-chain receives that fixed
correction and its affected consumers on the PR branch. The scope is the
existing shared transport, adapter and caller: safe startup, atomic admission
and observation, supervision ordering, and truthful finalization/exit reporting.
Audit analogous transitions and qualify controlled interleavings through actual
consumers. No mathematical verifier, numerical method, second job registry or
new research controller belongs in this repair. Its ending condition is fixed
reported/analogous defects with targeted and consumer controls, not another
whole-framework reconstruction. Implementation and validation follow below.

Correction source: the isolated delivery on
`fix/shared-host-review-theory-20261009`, based on
`d43ba8a155e5c9c5c84e26178909d84e776b88fa`. Full-chain receives the three
production files unchanged; the receiving record below extends the owner's
qualification rather than changing its scientific implementation.

The reports are [first independent review](https://github.com/TanTsiChen/autoTQFT/pull/213#pullrequestreview-5477113039),
[additional lifecycle probes](https://github.com/TanTsiChen/autoTQFT/pull/213#issuecomment-6092711183)
and [privacy/idle-loss review](https://github.com/TanTsiChen/autoTQFT/pull/213#pullrequestreview-5477131952).
Their overlapping findings reduce to six real P2 issues. The same-chain audit
also reproduces stale-connection stop authority and tests failure during cleanup.

| Defect / analogous transition | Single owning correction |
| --- | --- |
| Numerical supervision reads while an initial or follow-up turn's accepted tool is still running | The existing run surface drains accepted operations before the supervisor reads. Numerical retry policy and methods are unchanged. |
| Observation outage is treated as execution loss, freezing a changing checkpoint | Observation is retried without resubmission. Finalization releases and joins the sole writer, including its cleanup, before binding the final checkpoint. Unavailable observation is not a terminal state. |
| Reconnect/drain checks `active.json` before reading a file that completion can remove | Both use the existing locked status snapshot. The direct result reader already retries the completed record when the active slot disappears. |
| A live PID accepts work after its loop has decided to exit | The transport marks the owner `closing` under the admission lock. New work is refused; retained results remain readable. |
| Inherited proxy credentials enter tmux argv and launch-error text | A private, one-use local socket passes the environment to an isolated bootstrap. No environment values enter argv, retained files or a second task system. Temporary bootstrap material is removed after startup/failure. |
| Idle process loss or failed cleanup can look like ordinary disposal | Owner lifecycle (`running`, `closing`, `closed`, `failed`) is independent of the last operation's mathematical reply. Only successful orderly cleanup records `closed`; completed results survive an operational failure. |
| A replaced connection can stop its successor's operation | Submit and a mutating stop share one connection/owner-admission check. Read-only retrieval and completed-stop replay remain available. |

Only `worker_transport.py`, the DSH `worker.ts` adapter and its `run-surface.ts`
caller change production behavior. There is no new agent-visible tool, role
registry, scientific timeout, verifier rule, numerical algorithm or dependency
patch. Ordinary stdout/stdin Worker behavior is unchanged. The startup socket
is only an ephemeral environment handoff; tmux remains the execution owner.
Scientific proof records are not transport state and are not migrated.
Reconnect no longer scans completed replies to look for an active operation;
drain does not reparse receipts already settled by that connection. These reuse
the existing status/settlement owners, not another cache or accounting registry.

### Corrective validation

| Executed selection | Result / limit |
| --- | --- |
| Before/after controlled owner transitions | All four new controls fail on the reviewed source; all 15 transport tests pass after repair. Covers closing admission, stale-connection stop, idle loss and cleanup failure. |
| Final DSH adapter/policy/drift and native launcher selections | 68 distinct cases pass: 18 lifetime, 19 policy, 15 drift and 16 selected native-launch cases. Other 62 composition cases are deliberately unselected, not claimed. Includes initial/follow-up numerical turns, observation outage, idle/cleanup loss, lattice recovery, full NF/NFR proof retention, original accounting, preserved paused jobs and frozen comparison/history continuation. |
| Private startup | Actual tmux launch and deliberate name collision pass with a synthetic proxy credential absent from both retained command and launch-error text. The bootstrap also passes with the configured long temporary path; its short private Unix socket avoids the platform path limit. No real credential inventory or exposure claim is made. |
| Unchanged independent scientific receiving probe | Six complete scalar/matrix/constructed NF/NFR positives, invalid R negative, backend nonresult, stop and successful next verification pass. Ten validation requests settle once; eight original records reopen without computation and six original proof files remain byte-identical. |
| Unchanged independent partial-stop probe | The completed first method report remains readable and charged once; the unfinished second attempt is `unresolved`, with no leaked reservation. |
| Complete Python Worker/method regression | All 171 tests pass in 1860.924 seconds, with no skips: 15 transport, 60 Worker and 96 method-development controls. Includes native matrix comparison, witness/replay and original scientific-owner tests. The 15 transport cases above are included, not additional. |
| TypeScript, common development gate, privacy and lifecycle | Pass on the corrective implementation. No test assertion, mathematical predicate or gate selection was weakened. |

The broader audit covers startup/failed startup, attach/detach/replacement,
submission and lost acknowledgement, stop/child cleanup, retained-result
accounting, initial/follow-up supervision, late ledger/contract calls, final
manifest binding, and original scientific reads. A process status is not a
scientific verdict. The controls do not claim live-model, all-role/full-release,
machine-crash continuation or arbitrary high-multiplicity qualification.

The corrective checkout reuses the existing qualified interpreter and DSH
dependencies. Compact logs are retained with the existing receiving material at
`WORK/shared-host-lifetime-20261009-09hcswhn/theory-receiving-IAjUNzRc`.
Test-owned ephemeral runs are removed; unchanged independent science probes
retain their small proof outputs for receiving. At the owner's handoff, this
unit was locally qualified but not yet received or published. The next section
records the subsequent full-chain receiving; ongoing research sources remain
unchanged. PR #213 and issue #171 remain open; local tests do not close either.

### Full-chain corrective receiving — 2026-10-10

The receiver audited all three independent reports against the delivered code,
then installed the correction on the PR checkout based on `d43ba8a15`. The three
production files match the owner's delivery exactly. No further actionable
defect was established in the inspected admission, observation, supervision,
shutdown and result-accounting paths. This is bounded receiving, not a claim
that every possible interleaving has been exhausted.

| Independently executed selection | Result / limit |
| --- | --- |
| Python transport and completed-prefix controls | 17 pass: all 15 transport cases and the Worker/method interrupted-prefix controls. |
| DSH adapter, policy and drift | All 52 pass: 18 lifetime, 19 policy and 15 drift cases. |
| Actual launcher and affected consumers | All 14 selected cases pass, including initial/follow-up numerical supervision, observation outage, idle/cleanup failure, original category proofs, lattice recovery, numerical pause/continuation and frozen comparison/history. Inference is scripted; the launcher and scientific tools are real. |
| Inference loss after an admitted terminal operation | Separate pause and completed tiny-ED analysis controls retain readable original products and a closed writer. The invocation correctly retains its inference failure. Existing full-chain readers distinguish that failure from a valid pause or frozen analysis; neither result is rewritten as a scientific rejection. |
| Original scientific and partial-stop receiving probes | Both unchanged probes pass again on the receiving source. The six positive NF/NFR results, invalid-R control, operational nonresults, original-proof reads and once-only completed-prefix accounting retain their recorded meanings. |
| Build and publication checks | TypeScript build, common development gate, privacy, lifecycle and changed-document link checks pass. The expensive 171-case owner suite is reused from its recorded execution; it is not claimed as a second receiver run. |

Counts overlap the owner's qualification and must not be added to it. Receiver
logs are compact `pr213-fullchain-*` files under
`WORK/shared-host-lifetime-20261009-09hcswhn`; only the small scientific probe
products are retained alongside the existing receiving material. No live model,
numerical reconstruction, full release, machine-crash recovery or new category
research is qualified here. The correction is ready for an updated PR head and
independent review; merging and issue closure remain separate decisions.

### Startup command correction — 2026-10-10

[Independent review of `a66cad6c4`](https://github.com/TanTsiChen/autoTQFT/pull/213#issuecomment-6093681840)
reproduced a new startup regression: the private environment bootstrap passed
a bare Python command to `execve`, which does not search PATH. Earlier receiving
used an absolute interpreter. Many transport controls also attach to an already
started Worker; their passing results do not qualify the real startup boundary.

The root is inconsistent command selection across the caller, tmux, bootstrap
and later control processes. Merely adding another PATH lookup in the bootstrap
would still let the caller and tmux server select different interpreters. The
adapter now selects the command once using its caller environment and checkout,
then uses that absolute path for startup and all controls. Symlink spelling is
preserved so a virtual environment is not replaced by its base interpreter.
Relative commands, relative PATH entries and command names containing spaces
keep normal argument semantics. No machine-local setting is added to the repo.

The same audit covered failure delivery. The bootstrap opens the existing
`worker.log` before importing the scientific Worker. Before the owner handshake,
confirmed disappearance of tmux's launched process reports startup failure
without waiting out the observation window. An unavailable process observation
does not imply exit. Readiness still comes only from the existing owner record;
this transient startup check supplies no admission authority or new registry.

| Boundary reviewed | Owner / disposition |
| --- | --- |
| Interpreter selection and environment | The DSH adapter selects one command; the existing private socket carries filtered environment values. No environment values enter tmux argv or a retained environment file. |
| Startup and diagnostics | The adapter waits for the owner handshake. Missing commands fail before launch; an import failure retains its diagnostic and reports early process exit. |
| Admission, stop and execution state | Existing locked Python transport remains authoritative. The prior closing/stale-connection corrections are unchanged. |
| Observation and settlement | Existing adapter result retrieval and once-only accounting remain unchanged. A missing observation does not resubmit work or prove execution failure. |
| Supervision and finalization | Existing run surface drains accepted work and joins the writer before sealing. Initial/follow-up numerical calls and retained lattice evidence remain affected consumer checks. |

The only changed production file in this additional correction is `worker.ts`.
No mathematical verifier, scientific instruction, numerical executor, DSH
dependency or operating-system compatibility layer is changed.

Validation on the corrected source:

- Both new PATH/default-command controls fail on `a66cad6c4` after about 30
  seconds, then pass after correction.
- All 58 DSH lifetime/policy/drift tests pass. The six added cases cover default
  and custom PATH commands, relative and absolute paths, later PATH changes,
  unavailable startup observation, thread-environment delivery, missing commands
  and module-load failure. Actual tmux startup and synthetic proxy privacy checks
  pass; no real credentials are inspected.
- All 17 focused Python transport/interrupted-prefix controls pass. The earlier
  complete scientific receiving remains recorded evidence, not rerun coverage.
- All 15 selected actual-launcher cases pass, including both configured and
  PATH-resolved public CLI runs, complete category proofs, numerical supervision,
  pause/continuation, frozen comparison/history and lattice recovery. The other
  64 composition cases were not selected. Inference is scripted; scientific
  operations run normally.
- TypeScript build, common development gate, privacy, lifecycle, ledger and
  changed-document link checks pass. The native push gate remains the required
  publication check on the committed head.

Compact `pr213-startup-*` and `pr213-default-startup-before.log` logs remain in
the same external work unit. No new large research product or source snapshot
was created. Independent review of the corrected PR head is still required;
no merge, issue closure or numerical reconstruction receiving is authorized here.

### Control-boundary correction — 2026-10-10

[Independent review of `739cb0109`](https://github.com/TanTsiChen/autoTQFT/pull/213#discussion_r4236489608)
found that an in-flight status subprocess could outlive observation expiry or
cancellation. The subsequent whole-path audit also reproduced a typed failure
after admission hiding its receipt, and a failed stop delivery becoming
permanently `stopping`. These transitions were introduced with the original
independent transport in `05be810a6`; they are not effects of the later PATH fix.
The audit found no incorrect mathematical result, but lost operation identity
or ineffective cancellation can obstruct research and mislead its caller.

The common design error was treating a control call's success as equivalent to
its durable effect. Admission, observation, signal delivery and scientific
completion are different facts. The repair separates those responsibilities in
the existing owners, without another registry, scheduler or result format.

| Boundary | Correction |
| --- | --- |
| Observation and cancellation | The DSH adapter bounds/cancels the actual read-only status subprocess, including a no-ID status query. It rereads any completed receipt before reporting observation unavailable. Ending this observer never signals the scientific Worker. |
| Submission and lost acknowledgement | Python returns the already admitted receipt without requiring another fallible process observation. After either a typed or untyped reply failure, the adapter asks the same transport to check the retained receipt against the original method/arguments. Request identity is calculated only by Python; mismatched reuse stays invalid. |
| Stop intent and delivery | A retained `stopping` request permits signal redelivery through the existing connection check. The Worker consumes interruption before unwinding, so another stop cannot interrupt native-child cleanup or checkpoint/result publication. |
| Finalization and accounting | Existing run-surface ownership is unchanged. It still waits for the sole writer to finish and settles the original retained charge once; observation failure is neither a science failure nor permission to freeze an active writer. |

Mutating controls are deliberately not given the read-only cancellation rule.
Submission must resolve admission, or reconcile its original receipt, before
its caller can release ownership. Cancelling while submission waits for the
lock therefore does not promise immediate return or cancellation of the job.
The public operation remains recoverable and is not resubmitted automatically.
No scientific deadline, mathematical predicate, numerical implementation or DSH
dependency changes in this correction.

Validation on the corrected source:

- **19 focused Python tests pass:** all 17 transport cases and two existing
  interrupted-prefix accounting cases. Both failed process observation and
  failed signal delivery are exercised after stop intent is written, followed
  by repeated stop during real child cleanup and successful subsequent work.
- **62 DSH tests pass:** 28 lifetime, 19 policy and 15 drift cases. Added controls
  use real locked status subprocesses, cancelled no-ID lookup, and typed/untyped
  lost submission acknowledgements. They preserve original request identity,
  one proposal, one charge and no outstanding reservation after completion.
- **14 additional actual-process probes pass:** four wait/cancel controls and
  ten admission, stop, identity, detach and finalization controls. With a lock
  held for 2.5 seconds, the 1-second wait returns in about 1.01 seconds and a
  cancellation at 52 ms returns in 53 ms. The same calculations finish once
  with unchanged replies. A fault injected after the admission write recovers
  the operation ID and reservation; a pre-admission failure executes nothing.
- **15 selected actual-launcher cases pass**, covering configured/PATH startup,
  complete category proof retention, initial/follow-up numerical supervision,
  outage/loss/cleanup failure, pause/continuation, frozen comparison/history and
  interrupted lattice authoring. The other 64 composition cases are unselected.
  Inference is scripted; the launcher, Worker and scientific tools are real.
- TypeScript build and diff checks pass. The ordinary native push gate remains
  required for publication of the committed head. Unchanged earlier scientific
  qualification is reused, not counted again as a new run.

An initial supplementary command named a nonexistent method-test class; the
existing Worker case passed and the corrected method selection passed. One
receiving probe initially compared two 50-ms heartbeat samples across a 50-ms
cancellation; it now checks bounded response latency and subsequent progress
separately. Production behavior and scientific assertions were not weakened.

Compact before/after scripts and logs remain as `pr213-control-*` and
`pr213-observation-*` in the existing external work unit. Temporary probe runs
were removed; no additional checkout or scientific database copy was created.
This source is ready for updated PR publication and independent review, not
automatic merge, issue #171 closure or numerical-reconstruction receiving.

## Original implementation and receiving

Issue #171 concerns the shared caller, not category validity. The original
bridge removed a pending waiter on timeout or cancellation while the serial
Worker continued dispatch. A second call could expire in the pipe and still
execute later. Its eventual reply had no receiver. Retrying could therefore
repeat work and distort research accounting.

This unit starts from `e6a654f56`, including the received #212 ownership repair
and the independently reviewable #211 lattice publication. Full-chain owns
this shared adapter. Theory owns its scientific acceptance. This delivery
does not receive the numerical reconstruction or merge either publication.

## Selected boundary

| Responsibility | Owner |
| --- | --- |
| Construction, verification, methods and original scientific products | Existing scientific operations and their evidence readers |
| Serial research state and dispatch | The existing Python `Worker`, exactly one per run |
| Local process lifetime | tmux, already required for local long computations |
| Atomic admission, later-result access and explicit interruption | `worker_transport`, a small file-based transport around that Worker |
| Tool waiting, role visibility, allocation and terminal-turn delivery | Existing DSH bundle adapter |

There is one active command. Admission atomically publishes `worker/active.json`;
a competing command is refused before dispatch. Short control processes can
read status or request interruption even while native mathematics holds the
scientific process's GIL. The scientific Worker writes its usual checkpoint
and a completed RPC reply, then releases the active slot. Request parameters
are removed from the delivery record after completion; scientific owners retain
their own inputs and evidence. No calculation or proof is copied into a new
research store.

The same operation identifier always refers to the original request. Repeating
observation does not repeat construction or verification. A failed submission
reply is resolved against the atomic admission record. Waiting cancellation
only stops observation. Explicit stop interrupts the actual scientific
dispatch, whose existing `finally` blocks own native children and staging.
The adapter reports stopping until that dispatch returns. Completion wins over
a later stop; retained mathematical evidence is never deleted or downgraded.

The theory handoff exercised the DSH jobs registry as a reuse candidate; this
implementation also reviewed its actual ownership and disposal behavior. It
owns process-local task observation and invokes producer cancellation during
disposal; it does not supply the independent execution and retained reply needed
here. Adding it on top would create a second operation registry without solving
this boundary. The bundle therefore exposes one role-scoped
`autotqft_operation` tool over the retained operation, while keeping the general
jobs catalogue disabled. No DSH dependency is patched.

The separately delivered command executor is not a dependency of this repair.
There is no new resource scheduler, parallel scientific Worker, numerical pool,
or compute deadline. The synchronous stdio entry uses the same dispatch/error
function and remains available to direct callers.

## Host and accounting behavior

An ordinary model-facing tool returns its actual result when available. After the configured
wait (30 seconds by default), it returns an identifiable operation. The model
may observe or wait for it, or explicitly request stop. A status request without
an identifier recovers the current or latest operation after lost delivery.
This is transport state, not a positive proof, rejection or completed proposal.
Internal synchronous consumers still receive their actual result or a typed
nonresult carrying the original operation; a handle cannot masquerade as data.

Proposal allocation reserves admitted requests and settles from the existing
Worker ledger's completed work. The transport retains that count with the reply;
success, failure and explicit stop use the same settlement path. A method
candidate and its experiment count as one attempt. A completed report or typed
failed experiment also counts; an unfinished input without a whole-attempt
disposition is not charged or given an invented result. Deferred completion and
repeated reads cannot charge twice. Accepted validation is counted once, and
refused admission does not consume validation allocation. The policy checkpoint
retains pending settlement across reconnection. Delayed check reports, lattice
decisions, numerical pauses/analyses and comparison assessments preserve their
original terminal-turn semantics.

Before freezing a final run manifest, the host observes accepted operations
without requiring another inference call. A released or failed host does not
kill the independently running Worker. The Worker finishes accepted work and
then exits when released or when its client has died. A receiver can reattach
while it runs and can read completed replies after it exits. Only one live
connection may submit. After exit, further scientific work uses a fresh
invocation and the existing evidence/product interfaces.

This is not automatic recovery of an entire category conversation, restart
after reboot, or checkpointing inside a mathematical algorithm. Native code
must yield to interruption for graceful stop to complete; this unit adds no
automatic escalation or universal scientific deadline. An unavailable
observation remains unavailable; it does not imply stopped computation.
An unexpectedly lost process produces an interrupted operation,
never an invented mathematical outcome or an automatic replacement calculation.
The host still retains its session and the original Worker checkpoint on that
failure path. Repeating stop does not interrupt cleanup a second time.

## Validation and handoff

The retained-control regressions exercise busy refusal, repeatable exact
replies, changed-request refusal, disconnection, reconnection, explicit stop,
nested child cleanup, completion races, role isolation and a native call that
holds the GIL. Actual DSH tool controls cover acknowledgement versus allocation,
small genuine category verification, cancelled waiting, lost submission reply,
host disposal and later retrieval, final accounting and path isolation.
Separate tool-consumer controls cover each delayed terminal action.

The current validation results and exact receiving commit are recorded at
closeout below. Passing these controls does not close #171 by itself or qualify
all scientific operations for interruption. Theory should receive the fixed
adapter and test supplied and constructed complete N/F and N/F/R through it,
including original-proof reopening, operational nonresults and a subsequent
request. Use small proofs and controlled stalls. C12 or another large unchanged
campaign is not an acceptance requirement. Full-chain retains responsibility
for other-role consumers and independent PR review.

## Initial local qualification — 2026-10-09

The initial fixed source is `05be810a6` on `fix/shared-host-lifetime-20261009`, based on
`e6a654f56`. It is separate from the still-open lattice publication #211 and
contains no numerical reconstruction increment. Receiving must name a fixed
commit rather than consume subsequent moving work.

| Validation | Result |
| --- | --- |
| Real persistent Worker controls | 9 pass, including host-process loss, native GIL-held work, repeated stop during child cleanup, reconnection and subsequent dispatch. |
| Selected existing science/stdio boundary controls | 11 pass, including the theory handoff's seven controls, original bound proof outcomes and exact-integer refusals. |
| Actual DSH tool runtime, allocation policy and profile drift | 43 pass; includes a small genuine category proof, cancelled tool delivery, unavailable observation versus process loss, and retained result accounting. |
| Real native launcher on the final production implementation | 8 pass: exact method run/reuse, two integer controls, complete category proof reopening, numerical pause/continuation, ordinary turn, lost Worker with retained session, and lattice authoring/feedback. The model is scripted; scientific tools execute normally. |
| Frozen numerical comparison and restricted history continuation | Passes through the same adapter; existing numerical ownership and evidence remain unchanged. |
| TypeScript build and ordinary common gate | Pass. The new process controls are selected only by explicit `--fullchain`; default gate scope is unchanged. |

The first local dispatch extraction dropped the stdio integer-refusal error
entry; the existing adverse test detected it, and the shared behavior is
restored. The gate initially rejected the new explicit suite invocation's
missing verbose flag; its existing command convention was restored. No test,
adverse assertion or scientific predicate was removed.

These are adapter integration controls, not a fresh autonomous LLM study or
the full theory battery. The subsequent independent receiving and correction
are recorded below. Issue #171 and publication #211 remain open; neither is
merged by this local delivery.

## Independent receiving and completed-prefix correction — 2026-10-09

Theory's [independent receiving report](shared-host-lifetime-theory-receiving-2026-10-09.md) reviewed
`05be810a6` and found one real P2: stopping the second input of a two-input
method run retained the first report but refunded the whole allocation. We
reproduced the receiver's failing assertion on that source before changing it.
The report found no false category proof; mathematical validity and this
operational accounting remain separate.

The cause was the host's assumption that a failed reply meant no completed
work. Method owners already checkpoint whole attempts, but their normal return
count was absent when a later input stopped. The correction reads the existing
Worker candidate and experiment records before and after dispatch and retains
their count difference with the operation. Policy settles only from that
original count. Tool delivery releases reservations only for requests that
were never admitted. It no longer parses scientific replies or guesses a charge
from the error flag. Original-request replay cannot reserve or charge again.
No second attempt registry, method-specific host branch, scientific writer or
verifier change is introduced.

| Validation on the corrected implementation | Result |
| --- | --- |
| Supplied independent partial-stop reproduction | Pass: one retained report, one charged attempt, no pending proposal reservation; the stop remains operational `unresolved`. |
| Persistent Worker and existing prefix-retention controls | 13 pass: 11 transport tests and two existing scientific-owner tests. Covers ordinary proposal prefixes after stop/failure, candidate/experiment double counting, and original retained attempt semantics. |
| Actual DSH tool, policy and drift controls | 46 pass. New controls cover `run_method`, `apply_method`, completed failed attempts, reconnection, repeated observation, original-request replay and remaining allocation. |
| Actual native launcher | 11 selected cases pass, including accepted/refused method reuse, exact input transport, proof reopening, crash retention, numerical pause/continuation and lattice authoring/feedback. Other cases were not selected. |
| Supplied scientific receiving reproduction | Six positive complete NF/NFR paths remain `PROVED`; invalid R remains `DISPROVED`; backend failure and explicit stop remain `unresolved`; subsequent verification succeeds. Ten validation requests settle once, eight original records reopen without calculation, and six original proof files are unchanged. |
| TypeScript build, common development gate and lifecycle inventory | Pass. No existing assertion or test selection is weakened. |

These controls use real tools and scientific execution with scripted calls,
not a paid/live-model campaign or general high-multiplicity qualification.
Replaying the receiver's material here is implementation verification, not a
replacement for independent theory rereceiving.

The correction is `75ea1281c`, directly after `05be810a6`. At that delivery,
independent theory rereceiving and publication review remained pending.
Compact before/after logs and
the unchanged receiver scripts remain under
`WORK/shared-host-lifetime-20261009-09hcswhn`; test-owned temporary runs are
removed. Receiver-owned material stays available until receiving releases its
dependency. No extra checkout or proof/database copy was created for this fix.

## Independent acceptance recorded — 2026-10-09

Theory independently accepts fixed implementation `75ea1281c` in the
[corrected-source receiving](shared-host-lifetime-theory-receiving-2026-10-09.md#corrected-source-rereceiving--2026-10-09).
All 20 selected Python tests and 46 DSH tests pass without skips. Both unchanged
receiver probes pass: completed prefixes settle once, mathematical outcomes
retain their original meanings, and original complete proofs reopen without
calculation. No further actionable issue was identified in that correction.
Full-chain checked the retained logs against the report and fixed source.

This receiving-record update changes documentation and coordination only.
The report and its theory handoff are imported unchanged; scientific source,
fixtures and runtime configuration remain identical to the accepted commit.
Theory's bounded receiving duty is complete and need not repeat without an
affected change. Independent PR review, publication and #171 closure remain
open. These controls do not claim a live-agent campaign or joint release.

## Expanded inference-recovery receiving — 2026-10-10

Independent review of PR #216 at `5a2f6339d` found no actionable issue within
its selected scope. Full-chain receiving repeats 18 Python transport tests,
71 DSH lifetime/policy/drift tests, six actual-launcher controls and the build;
all pass. The transport implementation remains identical to the previously
reviewed delivery. These checks use scripted models and real tools/processes.

Widening the launcher selection exposes an unqualified fixture boundary in
three existing inference-recovery cases. The numerical mock rewinds its
scientific script step after the injected outage or progress pagination, then
uses that step as a new tool-call ID. A recovered inspection/progress request
therefore reuses an ID already bound to a different request. The Worker
correctly refuses it; the mock loops instead of collecting the completed job.
The interrupted test run is retained as a failure, not counted as a pass.

Each newly emitted mock call now receives a fresh UUID; retransmission of the
same emitted call keeps that ID. No production request check, supervision
policy, scientific result or test assertion changes. Other scripted adapters
do not rewind a step in these selected paths. Existing Worker tests continue
to reject a changed request under the same ID.

All three affected real-job cases pass after this correction: complete ED,
partial-spectrum ED and resource-wait-to-execution recovery. They inspect and
review the original job, recover after the injected inference outage, collect
its result, measure retained states, run a second tiny finite control and
freeze analysis without changing or resubmitting the original computation.
The partial-spectrum case initially fails in the theory environment because
PETSc/SLEPc is absent; the retained result correctly says `unavailable`.
The same case passes in the existing qualified numerical environment.
That environment correction changes neither solver settings nor the test.

Compact successful and failed logs remain under
`WORK/fullchain-receiving-review-20261010-4oil5ikz`. Test-owned computations
are cleaned after diagnosis. No new live-model study, numerical rebuild,
scientific release or PR merge is claimed. This fixture correction belongs to
#216; #211 receives it as a prerequisite without importing numerical-owner
implementation changes.
