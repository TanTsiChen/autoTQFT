# PBS exclusive-host receiving — 2026-10-11

## Scope and implementation

This issue #246 increment follows the repaired #227 head `15cc21706`.
An optional operator-owned `exclusive_host` boolean requests native
`place=exclhost`. The command keeps its actual CPU/memory request; no artificial
whole-node resource estimate is constructed. The original request and effective
PBS placement remain independently inspectable.

There is no role inference, new queue, lease, resource estimator or scientific
decision in the adapter. A refused exclusive request is not retried as shared.
Theory and numerical owners retain separate assigned physical destinations,
commands and qualified runtimes. Existing private profiles remain unchanged;
operators can enable the field after deploying the supporting adapter.

The [PBS operations contract](../../prototype/autotqft/execution/PBS.md)
now specifies native vnode inspection, observations inside the compute
allocation, reconciliation of configured capacity with effective limits, and
a two-command exclusivity control. A host summary alone is insufficient:
`pbsnodes -av` exposes individual vnodes, while `-a` can summarize differing
states as `<various>`. Native placement and site enforcement remain distinct.

## Completed checks

All 82 local/PBS execution tests pass, including the generated foreground
scripts, explicit exclusive/default placement, unchanged command requirements,
native inspection, a rejected exclusive request without fallback, wrong-host
refusal, signal receipts, reconnection and local execution.

A read-only site inspection found a theory computation on a host whose PBS
summary was `free`; no competing control was submitted there. A separate short
control was accepted on the other assigned destination but did not start.
Individual vnode inspection then showed `offline`/`Stale,offline` states.
Its existing PBS job was explicitly withdrawn and inspection confirmed
`stopped` with no execution observation. No cluster settings or other jobs were
changed.

The operational records and the bounded two-command control remain in the
existing private shared-cluster receiving work unit. They contain no new
scientific results and are not copied into Git.

## Outstanding qualification and handoff

The real two-command exclusivity control has **not passed**: the first command
never acquired an allocation. Once an assigned destination is available and its
site configuration is stable, run that control, inspect effective placement
and every vnode of the physical host, and confirm that the second command only
starts after the first exits. Observe actual CPU/cgroup/memory limits inside
that allocation. Reuse the existing environment and small control; do not
repeat a scientific calculation to establish placement.

Issue #246 remains open for this real-site qualification and coordinated
operator-owned host assignments. The implementation alone does not establish
physical isolation, exclude non-PBS processes or correct scheduler capacities.
Issue #247 separately owns hosted-agent access; this increment does not grant
networking to confined research scripts. Scientific runtime qualification,
thread selection and mathematical parallelism retain their respective owners.

## Merged prerequisite and current receiving

PR #227 is merged at `ea5e644f67903a5c90fc3a76b519a376cccc97c4`.
Its tree equals independently reviewed head `5c01d4e4d`; all 29 PBS controls
also pass on the actual merge. The local receiving branch has advanced to that
merge without changing another session's checkout or a running source.

This extension now receives that main commit through a normal merge. Both
exclusive-placement tests and main's selected-profile tests are retained. The
main ledger prefix stays unchanged; the two exclusive-host events are replayed
through the official writer. All 31 PBS controls pass on this composition.
The optional `exclusive_host` setting is still the only new execution behavior;
the selected-profile and deployment-assignment boundary from #227 is preserved.

Fresh read-only observations find the two assigned destinations available,
with no allocated PBS jobs and no computational occupancy observed. Earlier
offline/stale observations remain historical evidence. The next bounded unit
is the original two-command exclusivity control and compute-allocation readback,
run separately on each assigned destination. This takes priority over hosted
remote exposure (#247), whose usable execution prerequisite is not yet fully
qualified. End this unit after those observations or a concrete site refusal;
do not expand C into a scheduler or reconfigure the site to obtain a pass.

These observations do not themselves establish exclusivity or qualify a new
scientific campaign. The PR remains draft pending the actual receiving controls
and independent review. Theory's in-progress exact-verifier parallelism remains
with its owner; no uncommitted theory or numerical source is imported here.

## Site-policy outcome on the merged base

The bounded controls used committed source `282724a6c`, with separate original
job directories and runtime selections for theory and numerics. Both first
submissions returned native exit status 32 before returning a job identifier.
Neither controller automatically resubmitted its original command. Inspection
of those original directories and the queue found no started control.

A separate minimal, non-scientific submission retained the native diagnostic:
whole-host exclusivity conflicts with the site's CPU-pool arrangement and an
administrator-provided exclusive-host job is required. It also retained the
requested exclusive placement without falling back to shared execution.
This is a site-policy refusal, not a category/numerical result or a reason to
add a scheduler, modify site configuration or inflate resource requests in C.

Consequently the two-command exclusivity control and in-allocation capacity
observations remain unqualified. PR #251 stays draft; issue #246 requires the
authorized site owner to provide and qualify a supported exclusive allocation.
The code/publication update keeps the reviewed #227 boundary intact and the
common development gate passes on the combined source. Native receipts and
diagnostics remain in the existing private work unit; no new scientific output
or whole-study copy is created.

The next independent full-chain unit is PR #242's research attention and
same-role continuation review. Its local command/re-entry checks do not depend
on this site's exclusive-placement capability. Hosted remote access (#247)
still needs its own qualified execution and domain receiving before a broader
autonomous-remote claim.
# Shared external-command correction

This draft receives PR #252's correction to external executable lookup through
an ordinary merge. All 32 PBS tests pass on the combined source, including the
new builtin-collision controls and the unchanged exclusive-placement controls.
The original histories are preserved and the five existing owner events are
replayed through the ledger writer after the main-based prefix. This adds no
site qualification: the recorded native refusal and draft status are unchanged.

## Current-main prerequisite receiving — 2026-10-12

The draft now receives main `609b608ef`, including the final reviewed #252
command bootstrap and #258 local-command environment correction. Both earlier
histories remain ancestors. Main's append-only ledger is the preserved prefix;
the five original exclusive-placement events are replayed by the ledger writer.

The only code conflict combines the independent `launcher_python` and
`exclusive_host` profile options. The current native PATH lookup, signal and
locale behavior remains unchanged. All **97 local/PBS execution tests** pass
without skips in 79.447 seconds on the composed source, including literal
option-prefixed executables, failed-shebang PATH continuation, signal/locale
preservation, environment isolation and exclusive-placement refusal.

Retarget this draft to main. The old command defects identified in its
prerequisite reviews are resolved; there is no new placement implementation,
live PBS submission or site-configuration change. The recorded native CPU-pool
refusal remains the actual qualification limit. Keep #251 draft and #246 open
until a supported allocation permits the original placement/observation tests.
The ordinary-file host in separate draft #259 keeps its own review and native
theory/numerical receiving obligations; it is not imported here.

## Shared-host boundary receiving — 2026-10-12

This draft now follows the separately scoped #259 host boundary correction.
Submission and retained-command comparison share the PBS owner's effective
request construction. Adding exclusive placement extends that owner; the host
contains no placement-specific comparison, role inference or scheduler policy.
The updated dependency makes the consumer qualification reviewable without
including a numerical core or theory environment change.

A real-command scheduler-fixture probe reproduced false reuse when the old
host changed an original shared profile to exclusive. The corrected composition
rejects both shared-to-exclusive and exclusive-to-shared reuse while preserving
inspection of the original job and all its request bytes. PBS itself interprets
the missing field in pre-extension requests as the original nonexclusive
request; repeated observation remains available without another submission.
This default is applied only for comparison, not written back into evidence.

All **124 execution and file-host tests** pass without skips on this composition,
including the two public reuse controls, selected-backend import isolation,
actual detached commands, Linux argument confinement, uncertain submissions,
literal command lookup and unchanged locale/signal/environment controls.
The scheduler is replaced by the fixture; this is not native site qualification
or a live-agent scientific run. No scientific inputs, formulas or solvers change.

Keep #251 draft for independent rereview and the existing actual-site obligation.
The CPU-pool refusal remains unresolved: the site owner must supply a supported
exclusive allocation before the two-command control and compute observations.
No private profile, host assignment, scheduler configuration or live job was
changed for this receiving. Theory and numerical owners retain separate runtime
and physical-host acceptance; local research remains independent of this limit.

The final receiving follows #259 head `ca40cf873`, whose base is merged main
`5a9278602`. Its PBS and shared-file implementation/tests remain identical to
the 124-test placement composition; all four focused public reuse and native
placement-request controls also pass on the final combined tree. Main's
coordination prefix is preserved and the seven placement events are replayed
through the formal writer. The PR's review diff contains only this placement
extension, its consumer controls, documentation and coordination.

## Numerical receiving of the updated dependency — 2026-10-14

This draft now follows #259 at `b9ba3ed7d`, including merged main `9035dbb03`.
The only conflicts were checkpoint and ledger composition. The accepted parent
ledger remains the exact prefix, all eight incoming event contents were replayed
through the official writer, and both completed checkpoint histories survive.
The placement implementation and its tests are byte-identical to `dac018eda`;
no new allocation policy, scientific code or default is introduced.

All 124 affected local/PBS execution and file-host tests pass without skips on
the composed source, including original-request reuse in both directions,
historical requests without the optional field, real detached commands and
failed exclusive requests without fallback. These use a scheduler fixture and
do not qualify actual exclusive placement.

The [updated site-owner evidence](https://github.com/TanTsiChen/autoTQFT/issues/246#issuecomment-6158697879)
establishes ordinary whole-resource reservation for a separate theory
deployment. Current operating guidance therefore treats `exclusive_host` as
one optional mechanism, not the universal implementation of one-job-per-host
placement. Numerical assignments, environments and receiving remain separate;
neither theory's result nor these tests qualify the numerical destination.

The numerical login transport was unavailable during #259 receiving, before
node observations or submission. No new remote job, profile change or scheduler
change is made here. This PR stays draft for independent review and its own
native-placement qualification. The earlier site refusal remains historical
evidence; a new supported-site result is required before claiming this optional
capability works on that site. Local research and otherwise qualified ordinary
PBS execution do not wait for it.
