# Full-chain P0 receiving and publication, 2026-09-30

## Recovery smoke runner review repair

Independent review of `73a3a705` found that the recovery assertions passed while
the grouped test process failed. Consecutive synchronous CLI cases starved
Vitest's task-update acknowledgements; the per-test timeout did not control that
RPC deadline. A receiving-side reproduction with a 250 ms Python startup delay
took 67.6 seconds: all four cases passed, but the command exited 1.

The recovery suite now yields to the event loop between cases, using the same
`beforeEach` pattern as the existing composition suite. The identical delayed
control takes 71.1 seconds and exits 0 with all four cases passing. Assertions,
case selection, process/test timeouts and production recovery code are unchanged.
TypeScript compilation and all 32 policy/drift/pin tests pass. Publication-head
combined controls and ordinary gate results are recorded on PR #106. This is
test-runner qualification, not another scientific campaign or new recovery owner.

## Recovery integrity and identity review repair

Review of #106 at `a2e05af5` confirmed three recovery defects. A selected audit
of the same complete path reproduced a fourth. The source invocations were
preserved; corruptions were injected into disposable copies.

| Defect | Scientific or operational consequence | Owning repair |
| --- | --- | --- |
| Only model/source components were bound, not the entire proposal envelope. | Changed explanations and assembly assumptions could reach both recovery and target comparison. | The existing lattice checkpoint binds complete payload bytes. Recovery and ordinary proposal consumers share its checked reader. |
| Restoration rebuilt the catalogue in validation order. | An outstanding `describe` cursor skipped resources while reporting completion. | Publication records the original ordered resource references; restoration preserves that order. |
| Restoring already normalized image bytes called fresh image admission. | A valid image above the native soft compression target was recompressed, changing its identity and refusing an intact session. | Use the pinned native `commitPreparedImageFile` and ordinary image reader to import and validate the exact retained bytes without rerendering or normalization. |
| Native conversation and worker checkpoint were checked separately. | Substituting an actual earlier checkpoint restored fewer completed units than the retained conversation described. | The native invocation binds its final lattice worker checkpoint; recovery checks that binding before restoring the scientific store. |

These were incomplete ownership joins, not missing physical criteria. The repair
adds an ordered reference list to the existing lattice ledger and its digest to
the existing lattice invocation manifest. It adds no storage service, scheduler,
new research stage or scientific acceptance rule. Other roles do not acquire
checkpoint-hashing work from this lattice recovery change. The model still sees
paged resources rather than a duplicate full catalogue in its feedback field.

Successful worker commits remain authoritative if a tool acknowledgement is
lost. Recovery does not count acknowledged tool results or replay completed
calculations to infer the checkpoint. Failed publication leaves diagnostic files
in the original attempt but removes their unregistered entries from the live
catalogue. Partial drafts remain editable and untrusted. The stale-checkpoint
control injects mixed evidence; it does not show ordinary network failure rolling
back an atomic checkpoint.

Ordinary historical completed-result readers preserve their recorded checks and
bytes. Attempt recovery requires complete recorded bindings; older experimental
interrupted runs without them use their producing revision. Missing bindings are
not retroactively invented by hashing whichever files happen to be present.

Qualification covers 249 distinct Python cases across the lattice program,
handoff, construction research, PDF/research tools and category-input consumers.
The combined numerical-environment invocation passed with two optional PDF
skips; both then passed in the existing PDF environment. Four actual native DSH
recovery controls pass, covering complete and lost acknowledgements, original
pagination, mixed checkpoints, repeated image references, two successive
resumptions, soft byte/pixel targets, retired predecessors and damaged images.
The shared composition control also checks altered proposal explanations through
the actual launcher before continuing the intact original invocation.

The 55-case composition run initially passed 54 cases and failed one partial-ED
supervision case. The PDF environment lacks PETSc/SLEPc, so that case correctly
retained an unavailable solver result. Its focused rerun passed in the existing
qualified numerical environment, including actual solve, measurement and
continuation. Both outcomes remain recorded; this is combined coverage, not one
all-passing invocation. The 32 policy/drift/pin checks and TypeScript compilation
pass. These are scripted native host/worker tests with actual small numerical
work, not a fresh autonomous scientific campaign or general release
qualification. Exact publication-head verification and gate results are recorded
on PR #106.

The audit also followed the existing research-history, numerical continuation,
job and comparison consumers. No additional reproducible recovery defect was
established in those owners; they retain their separate lifecycles. Existing
qualified environments were reused without modifying another session. Temporary
synthetic roots are closed after examination; bounded logs and source retain the
qualification and failures. Theory `d746e0e8` and numerical `9412ece80` were
observed but are not received by this repair. #104 is already merged at
`045839e6`; #106 remains open for independent review, with no automatic merge.

## Combined repair qualification

The receiving merge `b7fea202` includes the repaired #104 head `3e3504d1`
and the #106 recovery implementation `c60edb18`. It preserves #104's 3,874
canonical ledger events as an exact prefix and replays the five #106 events
with the official writer, retaining their contents. The original merge attempt
correctly hit the append-only guard when it used the later branch as first
parent; receiving from the earlier publication preserves that rule without a
hook bypass or history rewrite.

All **194 combined Python tests** pass, followed by one additional committed
whole-episode regression (**195 distinct tests**). That regression exercises
an accepted numerical pause followed by a failed launcher, resumed small ED,
completed independent comparison, an interrupted lattice response, and recovery
to a complete episode without changing or repeating its numerical/comparison
evidence. All **55 host composition controls**, the existing native lattice
session recovery control (**56 host tests total**), and TypeScript compilation
pass. The three exact-category host controls use the qualified joint runtime;
the other 52 use the numerical runtime. These are focused actual pipeline
tests, not an autonomous scientific campaign or release qualification.

Publish #104 first and then #106 through their exact clean-head ordinary gates.
Independent review of each repaired head precedes their respective merge; #106
continues to depend on #104. The exact publication heads and gate outcomes are
recorded on the PRs. No additional long scientific E2E is needed for these
storage/execution changes. The numerical benchmark campaign remains independent.

## Checkpoint recovery review repair

Independent PR #106 reviews reproduced interruption after writing a proposal or
response but before registering it in the checkpoint. The existing completed-run
reader rejected the extra file; simply relaxing that reader would still allow
the old restoration loop to import the uncommitted file and obstruct the next
publication. The earlier partial-research control covered only one record kind.

The existing handoff reader now has an explicit checkpoint-recovery mode. It
checks the original input and all registered units, returns the selected checked
bytes and worker record, and leaves unregistered work in its original attempt.
The session restores those bytes without independently rediscovering files or
rereading them after validation. Editable drafts are separate. Valid proposal
units also require their model/source/input-consistent proposal and readable
definition; a recorded invalid definition remains a valid historical nonresult.
Ordinary completed-run inventory checks remain strict. This introduces no new
storage format, scheduler, checkpoint service or scientific acceptance rule.

All **191 affected Python tests** pass, including interrupted payload and record
writes, next-proposal/next-response execution after restoration, unchanged
originals, missing/corrupt registered evidence, and retained invalid definitions.
Five selected actual DSH/Worker controls pass. The two new controls begin with
a real interrupted native session, inject unregistered publication files, resume
the original session ID and conversation, publish another proposal and response,
and reopen the complete result. Initial control setup errors (using the numerical
context flag and a worker-only checkpoint without a native session) were corrected;
they are not production defects. TypeScript compilation passes. Combined-head
qualification and the ordinary publication gate are recorded on PR #106.

PR #102 has merged with its independently reviewed tree unchanged. The repaired
#104 subsequently merged at `045839e6`; #106 remains the open receiving boundary.
This recovery increment preserves
the numerical owner's independent E2E and resource-observation work. Test roots
are disposable and cleaned; source, qualification logs and original failure
reproductions remain recoverable in Git and the local work-unit record.

## Scope

P0 closes the fixed public baseline and its already qualified receiving stacks.
It preserves separate theory and numerical/full-chain PRs and original authors.
The later theory cutoff is `7ca94e83`; active owner worktrees and the numerical
owner's uncommitted scientific campaign are excluded. This is not M3, whole
P1-R, a scientific database admission or a general autonomous-discovery claim.

## Receiving decisions

- PR #109: merged at `115d5ca9`, with the reviewed tree unchanged. Sixty
  selected merged-head ED/native-MPS/execution controls pass, including actual
  small jobs, retained-state reads, charge/mixer forecasts and omitted-ceiling
  recovery. A memory forecast is neither a phase criterion nor an RSS guarantee.
- PR #100: receiving head `1cbda591`, merged at `6c6b05ba`. Ninety-five focused
  category/task/Worker/runtime controls pass. The complete original D(A4), A2
  Galois and affine proof inputs preserve all 66 observed files without new
  construction or verification. The ordinary exact-head gate and both remote
  privacy checks pass.
- Theory #101, #103 and #105 merge at `1f097713`, `71c5ea7b` and
  `2c497ae0`. Their updated heads are `da22665f`, `372b22c7` and `5f581051`.
  Focused history, native scalar and original-report/DSH checks pass; each exact
  clean-head ordinary gate and remote privacy check passes. Complete counts,
  native witness predicates and original evidence are preserved.
- The numerical combination retains optional physical interpretations and native
  inversion alongside the newer execution/capacity and allocation-lifetime code.
  One integration correction transports charge layouts through tensor reversal;
  two obsolete workspace assertions now test the actual lifetime semantics.
  All 591 distinct selected Python tests have passing results. Forty-eight
  actual scripted DSH/Worker controls pass, followed by six selected combined
  theory/numerical host checks and TypeScript compilation. Failed local test
  selections and the original stale assertion remain in the retained logs.

## Scientific scope and next work

Complete category proofs remain usable when identity or physical interpretation
is unavailable. Supplied construction information, an optional diagnostic and
experimental method reports have no independent validity authority. Numerical
research receives physical inputs, retains its own observations and hypotheses,
and passes frozen evidence to separate target comparison. Intrinsic-order
support, original-target compatibility and TQFT identification are separate
outcomes; an unidentified possible topological phase is not discarded merely
for failing the original target.

After publication, F-R2 connects supplied exact matrix metric/ribbon witnesses
through the existing parent/native/interpretation/task/comparison owners. It
requires original positive, weighted-metric, degenerate and adverse controls;
it does not require arbitrary completion, automatic unitarization or a complete
center. Lattice construction then continues with consequential independent
feedback and reusable research tools, retaining both exact and interacting
low-energy approaches. Active numerical scientific qualification remains with
its owner and is received at a committed, independently checked boundary.

## Storage and assurance

Reuse existing qualified environments, original scientific inputs and idle
owned sources. Original proofs/reports are read in place; temporary task/worker
copies close after consumption. Long native checks run from unchanged sources
with persistent logs and an independent compute owner. Coordination events are
replayed with the canonical writer after the published prefix; another session's
checkpoint never replaces the current receiver's state. Fresh public tests and
historical qualifications retain their distinct source and proposition.

## Review and next-owner handoff

| Delivery | Publication / review boundary |
| --- | --- |
| Numerical interpretation and shared execution | PR #102, `d913cfa7`; exact-head ordinary gate passes in 883.317 s. Independently reviewed and merged at `37ce41c7` with unchanged tree. |
| Questions, pause/continuation and navigation | PR #104, `3e3504d1`; independent review reports 253 Python controls, two actual native pause controls and TypeScript passing. Exact-head ordinary gate and remote checks pass. Merged at `045839e6`. |
| Lattice conversation recovery and bounded research | PR #106 follows #104. Combined whole-unit controls and original scientific-record reopening pass. The native image recovery repair above adds successive-resume and adverse controls; the exact publication hash and gate are recorded on the PR. Await independent review of the updated head. |
| Later theory helpers | PR #111, `b2f71f33`; 27 combined method controls and exact-head ordinary gate pass. Separate theory review. |
| Later theory research tools | PR #112, `3c1bbd1d`; 85 Python tests, ten cyclic controls, affected native suites and original category/task/Worker reads pass. Exact-head ordinary gate passes. Separate theory review. |
| Later theory scientific records | Separate documentation PR after #112, fixed sender cutoff `7ca94e83`; 20 original reader/control programs and two complete new category consumers pass. No production predicate or new database copy. |

The user requires independent review for the numerical/full-chain stack.
Receiver tests and this report do not satisfy that review or authorize merging
#106. PRs #102 and #104 are independently reviewed and merged. P0 implementation,
receiving, validation and publication are delivered; remaining main integration
waits for independent review of the repairs. Later theory PRs likewise remain
reviewable, unmerged deliveries.

Review numerical/full-chain PRs in order **#102 → #104 → #106**; review the
separate theory stack **#111 → #112 → scientific records** against each declared
base. The stacks share coordination files. At a later authorized merge, preserve
the first merged ledger prefix and replay the other events with the official
writer; retain both completions and review the actual resulting head. Never
replace it with a sibling checkpoint or use a prior head's review as current.

The numerical owner continues its independent scientific campaign and delivers
at a committed boundary. Current uncommitted work is excluded. Full-chain next
implements F-R2 with theory co-review, then returns to consequential lattice
construction/parameter-region research and the P1-1 → P1-3 → P1-2 loop, with
P1-4 at scientific boundaries. Separate intrinsic-order, original-target and
other-TQFT outcomes remain required. No compulsory quantum-double/Levin–Wen
ansatz or unrestricted parameter scan is added.
