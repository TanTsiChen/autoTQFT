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
