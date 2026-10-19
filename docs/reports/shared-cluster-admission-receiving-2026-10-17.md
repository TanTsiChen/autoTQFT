# Shared PBS admission receiving

Date: 2026-10-17. Owner: full-chain. Implementation source: `03b1d9a7e`.
Related work: [#346](https://github.com/TanTsiChen/autoTQFT/issues/346) and
[#246](https://github.com/TanTsiChen/autoTQFT/issues/246).

## Received boundary and implementation

The [theory handoff](shared-cluster-policy-handoff-2026-10-17.md) is received as
requirements and deployment evidence, separately from its unrelated research
branch. Theory, numerical and full-chain callers share
[`autotqft.execution.pbs`](../../prototype/autotqft/execution/pbs.py).
Scientific owners select their execution requirements and qualify their own
runtimes. Full-chain maintains the common configuration and command boundary.
The executor does not classify scientific roles, estimate mathematical costs,
inspect state formats or manage another queue.

An optional private profile field, `memory_reservation_bytes`, now separates
admission reservation from a command's declared `memory_bytes`. Native submission
requests the larger amount, with the existing KiB rounding, while preserving
both meanings in the original request. The field is a minimum allocation,
not a demand ceiling or a promise of OS enforcement. Threads keep their existing
meaning and are not inflated to encode isolation. Omitting the field preserves
ordinary shared-resource submission.

The host delegates the same request to the common owner and returns
`requirements`, `reservation`, native `resources` and observed `usage`
separately. A changed reservation cannot silently reuse a job name; original
inspection continues to use its saved request. An equivalent minimum does not
rewrite an old receipt or create another command. No per-domain submitter,
role switch, lease registry, process monitor or scheduler was added.

## Validation

Portable qualification passed 91 Python PBS/host controls without skips,
eight DSH tool controls, the TypeScript build, lifecycle inventory, scoped privacy
checks and the common development gate. Coverage includes requirement/reservation
separation, larger demand, invalid profile fields, unchanged allocation,
changed-profile refusal, original-job reading, native launcher behavior and
the existing recovery/retargeting consumers.

Seven fresh harmless jobs passed through the real remote PBS service on two
already authorized physical destinations. All control source bytes match the
clean implementation commit; these runs did not copy numerical arrays or build
another environment.

| Native control | Observed outcome |
| --- | --- |
| Two concurrent whole-host submissions from independent control clients | One ran while the other waited; actual program timestamps do not overlap. The waiter completed after release. |
| Whole-host reservation versus a hosted command in the other CPU pool | The other pool had CPU capacity but waited on the shared memory reservation, then completed. |
| Two hosted partial-host commands | Both were observed running; their actual execution intervals overlap. |
| Hosted whole-host request and re-entry | The tool returned the small declared demand separately from the larger reservation. Re-entry retained the original job ID, request and completion. |

All seven commands exited zero. Native readback found no remaining test jobs or
CPU/shared-memory assignments; indirect memory references still point to the
common owner. An independent cold read checked the seven original requests,
job/exit identities, program results, thread settings and source bytes. Control
program peak RSS was below 11 MiB; the reservation did not allocate or consume
the host's full memory.

The auxiliary CPU-pool control used the numerical destination and an explicit
test selection. Theory controls used its original permitted work pool; its
policy was not relaxed. These are native execution/host E2E controls, not
mathematical-verifier, ED/DMRG or live-agent scientific release qualification.
No existing research job or scientific input was changed. They qualify the
two tested destinations and policy settings, not every configured host or
outside-PBS process isolation.

Private original requests, native observations, source bindings, cold-reading
results and reproduction scripts remain under
`WORK/shared-cluster-boundary-20261017-se51eek6/`. The scripts refuse repeated
submission of their original attempt. Read the retained records first; do not
replay completed controls merely to consume this report.

## Configuration and remaining receiving

The bounded inventory found one actual profile authority. Its existing location
is retained because active callers already reference it. Derived fixed launch
grants and original job requests are runtime evidence, not independently editable
configuration authorities. No live profile, running controller or accepted
request was rewritten. Old frozen controllers must be qualified for the new
optional field before it is added to their selected profiles; do not migrate
running research by editing its grants in place.

**Automatic initial placement within an authorized node set remains open.**
The actual site's current labels distinguish CPU pools, not the existing
theory/numerical host grants. Native resource observations contain otherwise
matching vnodes outside each grant. Removing the `host` constraint would
broaden eligibility. An idle observation or startup allowlist is not a native
resource reservation or an equivalent placement constraint.

The next common boundary work needs a site-qualified native selector or queue
whose eligible set matches the authorized hosts. Site administration must supply
that capability when it is absent; do not compensate with a project scheduler,
an agent-side lock or broader grants. The current fixed-host path remains usable.
Only then add the thin native pool request through the same owner and qualify
concurrent placement on different eligible hosts. A follow-up consuming node-local
ED/MPS arrays or exact intermediates must narrow its destinations to their owner
unless availability elsewhere is established. Equal path spelling is not equal
data; the executor does not copy data or inspect scientific formats.

Theory receives the common controller and retains its complete-verifier sharing
exception and whole-host construction/search policy. Numerics receives the same
mechanism under its own execution policy and runtime qualification. Full-chain
receives their direct/hosted callers without changing scientific code or active
campaigns. Both issues remain open for the remaining native pool, deployment and
caller receiving work; this bounded repair does not close either issue wholesale.
