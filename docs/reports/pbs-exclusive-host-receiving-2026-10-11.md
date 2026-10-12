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

