# Shared Worker lifetime: implementation and receiving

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
