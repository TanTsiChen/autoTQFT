# Theory cluster receiving

This report receives the complete-category path through PR #227's ordinary PBS
interface. It does not qualify numerical solvers, choose a lattice model or
accept a scientific research campaign. Shared source identities and execution
checks are in the [command-boundary report](shared-cluster-receiving-2026-10-11.md).

## Theory-owned environment

Theory selects its own Python dependencies and exact Julia runtime/project/depot.
The independent deployment uses the existing theory-owned CPython distribution,
a fresh Python environment with the pinned requirements, and the current Julia
manifest. It inherits no numerical environment or native solver configuration.
The Julia binary is checked against its official release digest. Package setup
runs on an authorized theory compute host, separately from numerical tasks.
Concrete assignments, paths and commands remain in private theory records.
The [theory setup instructions](../INSTALL_AND_OPERATE.md#theory-environment-setup)
own the operational boundary.

The first control attempt exposed a deployment error: dependencies added only
through a parent `PYTHONPATH` overlay disappeared from the verifier's isolated
child. The public call raised an operational execution error before a proof
could be produced; it did not refute the input. Installing dependencies for the
selected interpreter restored the complete child path. The subsequent independent
theory environment removes the temporary numerical-interpreter dependency.
No verifier isolation, source binding or mathematical predicate is weakened.

## Scientific controls and consumers

The local baseline runs seven public `verify_record` controls using complete
original inputs: the existing scalar `category_test.c2` control and the
[rank-four/max-multiplicity-two matrix fixture](../../prototype/fixtures/mult_control_a4.spec.json).
It retains four `PROVED`, two `DISPROVED` and one `UNRESOLVED` record:

| Control | Local and final remote result |
| --- | --- |
| Scalar complete N/F | `PROVED` |
| Same parent with complete R | `PROVED` |
| Wrong F counterexample | `DISPROVED` |
| Wrong R counterexample against proved N/F | `DISPROVED` |
| Matrix complete N/F, genuine multiplicity two | `PROVED` |
| Same matrix parent with complete R | `PROVED` |
| Matrix input without the declared native runtime | `UNRESOLVED` |

The final independent environment obtains all seven expected remote results and
cold-reopens its original records. Matrix NF takes 21.19 s and dependent NFR
23.86 s in this bounded control; package installation is separate from these
scientific timings. PBS reports the command completed successfully.

Fifteen original files (2,965,104 bytes) transfer once and match the retained
remote bytes. A fresh local consumer checks the original mathematical inputs,
executed source bytes, scopes and stage outcomes against the local baseline.
All four positive records export readable category-to-lattice views with C and
category execution imports forbidden. No proof rerun or producing PBS job is
needed to consume the records. The repaired intermediate deployment remains a
separate attempt; final qualification belongs to the theory-owned environment.

The matrix control is a known symmetric category, not a new category, UMTC or
physical TQFT claim. Positive category records qualify their declared exact
scope; they do not automatically supply a physical interpretation. Inputs,
original records and private runtime observations remain separately retained
under `WORK/shared-cluster-receiving-20261011-kw9tp11_`.

## Existing research caller handoff — 2026-10-13

The active external theory campaign had not received the remote deployment
handoff. Its instructions still described local tmux computation and pending
heavy-work reassessment; its frozen scientific source predates the PBS module.
Repository-level receiving therefore did not imply availability in that
agent's instructions. This is an operational handoff gap, not a missing
mathematical operation or a reason to couple execution into the verifier.

The owner supplied a private execution note and corrected the campaign's
current instructions, including its permitted non-secret configuration reads.
The note reuses the existing theory environment and repaired ordinary PBS
controller separately from the frozen scientific tools. It does not copy a
checkout/environment, launch another agent, change authentication, install a
supervisor or alter any original proof. Actual remote mathematical source and
the local campaign's source remain separately identified; neither gains later
verifier capabilities merely because the controller is newer.

Owner read-only calls reached the configured scheduler, selected the assigned
theory node from the returned node list, found no assigned PBS jobs and checked
that the retained Python, Julia, project and mathematical source paths exist.
These observations establish control access and path availability only: they
do not rerun environment qualification, prove physical occupancy or settle
the exclusive-placement refusal. No job was submitted. The agent subsequently
acknowledged and read the note at a completed work-unit boundary. A remote
context-compaction connection failure then stalled its goal before its own
access check. One explicit native-goal continuation completed context compaction
and restored actual tool calls, including reads of the private deployment and
controller. This is observed manual recovery, not automatic-recovery
qualification. The caller subsequently completed its own selected-node and
queue queries at 2026-10-13 21:14 UTC. Both exited successfully; its private
`data/remote-readonly-access-20261013-v1.local.json` receipt records no submitted
scientific command and no established physical occupancy or exclusive placement.
The owner checked that receipt on 2026-10-14 UTC. The finite caller-access
handoff is complete, with the raw deployment and scheduler observations kept
local. It does not qualify the separate confined-host adapter.

Heavy-site #250 and shared placement #246/#251 remain open; the confined-host
remote exposure #247/#259 is separate from this authorized ordinary caller.
Known-light scientific work continues. Any proposed heavy command still needs
the documented actual resource boundary, not an exact symbolic-memory oracle,
a restored local-size cap or repeated submission to work around a site refusal.

The ordinary common development gate, scoped outgoing privacy check, task
ledger validation and diff checks pass. This operational/documentation unit
does not change a scientific implementation or repeat a native qualification.
Original results, frozen mathematical source and other sessions are unchanged.

## Theory review of the updated PBS heads — 2026-10-13

**No actionable defect was reproduced in the reviewed increment.** This is a
bounded theory-side review of execution and receiving boundaries, not a merge,
native deployment qualification or acceptance of an entire remote research
system. Both PRs remain draft.

| Review subject | Exact source and comparison |
| --- | --- |
| #259 shared-file host/request ownership | `ca40cf87325e9db0beb6433c4dc7ba8d1058b7b8`, with the increment since independently reviewed `18be79e8e7df3e780e23b78fe71c1d7b271831ca` traced through its callers |
| #251 placement extension | `dac018eda8632842ad4482601ab9e6b20debd3f1` against its declared #259 base `ca40cf87325e9db0beb6433c4dc7ba8d1058b7b8` |

The corrected chain gives PBS one effective-request constructor, shared by
submission and a pure retained-request comparison. The file host delegates
that comparison rather than knowing a second list of PBS fields. The placement
extension adds its field at that same owner. Original requests without the
field retain their nonexclusive-request meaning for comparison; they are not
rewritten or treated as proof of physical isolation. Changed placement in
either direction requires a new command rather than falsely reusing an old
calculation. Original inspection remains available.

The selected backend supplies the Linux thread-variable names. Local execution
works with PBS unavailable, and the reciprocal PBS control works with the local
backend unavailable. Scientific runtimes, exact predicates, category records
and original-proof readers do not acquire a scheduler or host dependency. Those
theory implementations are unchanged in both reviewed increments, as is the
TypeScript host source since the earlier independent #259 review.

Fresh validation reuses the existing clean source checkouts and theory Python
environment, without a new checkout, environment installation or scientific run:

- On #259, `autotqft.execution.local_test`, `autotqft.execution.pbs_test`,
  `research_files_test`, `research_pbs_test` and
  `autotqft.realization.research_host_test`: **156 pass, two skip**, 97.439 s.
- On #251, `autotqft.execution.pbs_test` and `research_pbs_test`:
  **54 pass, one skip**, 70.650 s. These include both directions of changed
  placement, unchanged historical requests and refusal without shared fallback.
- All three skipped executions are optional Numba thread controls; Numba is
  absent from this theory Python environment. They are not failed theory
  controls or native numerical qualification. The counts above include repeated
  controls at the two different heads, not 210 distinct tests.
- Four additional groups pass through the #251 public file/PBS path: request
  comparison with all control I/O forbidden; changed environment, memory and
  thread refusal; unavailable status followed by recovery of the original
  completion; and exactly one real command with unchanged original request
  bytes. The command creates a once-only sentinel, and the scheduler fixture
  records exactly one submission. No production source is patched by these
  probes.
- Both reviewed checkouts retain their original HEAD and clean tracked state;
  both incremental diff checks pass. Tests use fresh disposable output roots.
- The theory worktree's ordinary common development gate, four-file outgoing
  privacy scan, checkpoint parsing, task-ledger validation and diff checks pass
  for this receiving record. This is not the full release gate.

The Python commands use `PYTHONPATH=prototype:integrations/dsh`,
`PYTHONDONTWRITEBYTECODE=1` and the configured interpreter with
`-B -m unittest` and the module selections above. Scheduler fixtures execute
real detached confined commands; they do not emulate actual allocation,
enforcement or native Linux namespaces. No live-model E2E, remote submission,
native scientific battery or full release gate was rerun. Earlier scientific
qualifications retain their original sources and scopes.

### Disposition and next development boundary

There is no demonstrated correction to implement in the reviewed code, and no
reason to introduce a theory-specific executor or hold all local scientific
research until the remote backlog is empty. This finite code-review unit ends
here. The remaining owners and conditions are:

1. The shared/site owner resolves the recorded placement refusal and qualifies
   actual allocation, exclusion and effective limits for #246/#251. The confined
   remote host has its own shared-path and namespace qualification under
   #247/#259. Passing fixture tests does not close either obligation.
2. Theory reuses its prepared inputs and qualified environment for #250 once
   that supported allocation exists. Use a small complete-input control first;
   the retained larger control is needed only for a missing resource behavior.
   No automatic C12/rank-24 restart, shared fallback or repeated serial/parallel
   sweep follows from this review.
3. The existing external caller's read-only access handoff is complete as recorded
   above. Preserve the distinction between its inference/compaction interruption
   and scientific or cluster failure. Native-goal recovery remains #233, not a
   new theory daemon or a reason to repeat the completed access check.
4. Return development attention to consequential high-rank/genuine-multiplicity
   capability gaps exposed by actual research. A campaign's next theorem does
   not automatically become a maintained tool or release prerequisite. Numerical
   and full-chain implementations remain with their owners.

The 2026-10-14 local documentation closeout passes the ordinary common
development gate, six-file outgoing privacy scan, 583 relative links/anchors,
checkpoint and unchanged ledger-prefix checks. No new remote check or job was
needed. The separate [omega12 scientific receiving](theory-research-products-receiving-2026-10-12.md#independent-omega12-linear-and-gauge-receiving--2026-10-14-utc)
does not form a deployment prerequisite. The shared receiver needs only this
operational disposition; it need not adopt the partial mathematics or its audit
programs. Independent remote review/publication of the local records remains
separate from their completed owner checks.
