# Full-chain P0 receiving and publication, 2026-09-30

## Native image recovery review repair

Independent review of #106 at `a4bbd5e3` reproduced a missing native image object
after a PDF read and interruption. The original run already retained both the
rendered page and the normalized attachment. Recovery imported the native
transcript into a fresh private home without restoring these dependencies.

Fresh PDF views and restored images now use one archive writer. Recovery selects
the existing byte bindings from the checked transcript, checks and retains each
distinct image once, and imports the already normalized bytes through the native
attachment interface before resuming inference. The original attachment identity,
dimensions and transcript remain unchanged. The successor retains its own images,
so subsequent recovery does not depend on a retired predecessor. Unregistered
files stay in the original attempt; missing or changed bound images refuse
recovery. No PDF rerendering, new storage format or research-tool change is added.

The new native regression first failed on the unrepaired implementation with
`Attachment object is missing.` Both native recovery tests now pass, including
two successive continuations, repeated references, two distinct normalized page
images, retirement of the original directory, unchanged original records and
missing/corrupt image controls. The existing PDF/check-role controls and the
policy, drift and dependency-pin suites also pass: **36 host tests in total**,
without skips, plus TypeScript compilation. These use the actual DSH attachment
store, session persistence and confined PDF worker with a scripted model adapter;
they qualify recovery, not autonomous scientific decisions or a fresh live-model
campaign. A package-manager setup attempt stopped before testing; checks reused
the installed qualified dependencies without changing the shared environment.

Selected consumer review found one current native recovery entrypoint and one
shared PDF attachment producer for the lattice proposer and check role. Both use
the same retention owner after the repair. Temporary synthetic runs are removed;
bounded qualification logs and recoverable source remain in the local work record.
The exact-head ordinary push gate and remote result are recorded on #106. Its
updated head still needs independent review. #104 at `3e3504d1` has an independent
clear review and passing remote checks; neither PR is merged by this repair.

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
#104 must be reviewed and merged before #106. This recovery increment preserves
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
| Questions, pause/continuation and navigation | PR #104, `3e3504d1`; independent review reports 253 Python controls, two actual native pause controls and TypeScript passing. Exact-head ordinary gate and remote checks pass. Clear for an authorized merge; still open. |
| Lattice conversation recovery and bounded research | PR #106 follows #104. Combined whole-unit controls and original scientific-record reopening pass. The native image recovery repair above adds successive-resume and adverse controls; the exact publication hash and gate are recorded on the PR. Await independent review of the updated head. |
| Later theory helpers | PR #111, `b2f71f33`; 27 combined method controls and exact-head ordinary gate pass. Separate theory review. |
| Later theory research tools | PR #112, `3c1bbd1d`; 85 Python tests, ten cyclic controls, affected native suites and original category/task/Worker reads pass. Exact-head ordinary gate passes. Separate theory review. |
| Later theory scientific records | Separate documentation PR after #112, fixed sender cutoff `7ca94e83`; 20 original reader/control programs and two complete new category consumers pass. No production predicate or new database copy. |

The user requires independent review for the numerical/full-chain stack.
Receiver tests and this report do not satisfy that review or authorize merging
#104/#106. PR #102 is independently reviewed and merged. P0 implementation,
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
