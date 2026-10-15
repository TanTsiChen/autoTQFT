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

## Ordinary whole-resource reservation — 2026-10-14

**The theory destination now passes one-scientific-task-per-physical-host
admission using ordinary PBS resource requests, without `exclhost`.** The earlier
refusal was specific to that placement flag, not evidence that capacity-based
serialization was impossible. Treating the flag as a hard dependency was an
unnecessary deployment restriction. The operator explicitly authorized testing
the required outcome through ordinary resource allocation instead.

Read-only preflight identified two existing CPU pools sharing one schedulable
memory resource on the assigned theory host. Requesting all CPUs of only one
pool would not cover the other. Reserving the complete shared allocatable
memory, with the primary pool's allowed CPU request, covers both pools because
the project's PBS submission boundary requires positive memory for every job.
The reservation uses scheduler capacity with system headroom, not total physical
nameplate memory or a claim about expected scientific demand.

The native control reused the existing clean controller at `dac018eda` and the
qualified theory interpreter. Both requests explicitly left native exclusivity
disabled. It neither required the extension nor executed mathematical source.
No checkout/environment was copied and no site settings or stored profile were
changed. The competitor used the site's already enabled second CPU queue on
the same assigned host, for this harmless control only.

1. A small holder reserved the shared allocatable memory and reported its
   actual compute hostname, allowed CPUs, memory and limit observations. Its
   program only waited for a release file, with a bounded fallback exit.
2. A second tiny command requested positive memory in the other CPU pool.
   While the first command was running, the scheduler left the second waiting
   with `Not Running: Insufficient amount of resource: mem`; it had no execution
   record despite that pool's available CPUs. The native vnode snapshot and
   both original requests are retained.
3. Releasing only our holder allowed both jobs to finish with exit zero.
   Actual compute timestamps put the second start after the holder's finish,
   on the same physical host. The holder's measured peak RSS was **13.75 MiB**;
   reserving the memory did not consume it.
4. A subsequent independent readback checked the original receipts and fresh
   node accounting: both CPU pools were free, neither job remained, and assigned
   CPUs and shared memory had returned to zero.

This is a real two-job admission/release check, not a timing benchmark or an
OOM stress test. It covers project jobs using the same positive-memory scheduler
accounting; it cannot fence processes bypassing PBS or unrelated submissions
that evade that accounting. The numerical destination was not used or qualified.

### Effective limits and finite remaining work

Inside the holder, the observed service cgroup had no finite memory limit or
CPU quota, the allowed CPU set was broader than the requested pool allocation,
and the address-space limit was unlimited. Therefore **scheduler reservation
is established, but job-specific OS hard-limit enforcement is not**. No test of
PBS over-limit polling/termination was performed; these observations cannot
prove that such a separate mechanism is absent. Do not infer hard limits from
the request or use the whole-node allowance as a measured requirement.

#250 no longer depends on obtaining `exclhost` or changing site administration.
Its next step is a bounded complete-input scientific command on this received
allocation, with selected source/thread settings, internal progress,
process-tree memory observations and original-proof reopening. Reuse the
unchanged runtime/counterexample qualifications above. Run a larger retained
control only if it answers a missing resource question. No automatic C12 or
rank-24 restart, scheduler implementation or unlimited heavy submission follows.
The absence of a demonstrated OS cap is an explicit operational boundary, not
another blanket reason to postpone the bounded control.

The shared owner receives the ordinary allocation evidence under #246 and
decides the separate disposition of optional #251 and other destinations.
Confined research-host integration #247/#259 is unaffected. The actual
controller needs no production patch for this result, and scientific tools,
original proofs and running research sources remain unchanged.

Private reproduction scripts, original requests/receipts, native observations
and final readback remain at
`WORK/shared-cluster-receiving-20261011-kw9tp11_/whole-resource-20261014-svKQD9i3/`
(`preflight.py`, `qualify.py`, `postcheck.py` and their local JSON records).
They reuse the adjacent controller source and private theory deployment.
Do not blindly rerun the submission script: the completed pair is the evidence;
its receipt guard prevents submitting that same attempt again. Concrete hosts,
accounts, queue names and site capacities stay outside publication.

The six-file follow-up passes scoped outgoing privacy, all 671 relative
Markdown references, checkpoint parsing, task-ledger validation, unchanged
published ledger-prefix and diff checks. It changes only documentation/task
state; no native scientific battery or live-agent E2E was rerun for this unit.

## Bounded native progress and memory qualification — 2026-10-14

**Theory's finite #250 owner qualification now passes.** This completes the
small scientific control following the ordinary allocation test, not a general
memory predictor, arbitrary high-rank completion or joint release. The receiving
record awaits independent publication review; computation is not waiting for
`exclhost` or new site administration.

The existing complete A4 fixture supplies rank four, genuine multiplicity two,
19 nonzero fusion entries, 123 F blocks and 15 R blocks in **8,424 bytes**.
This is a known symmetric category, not a new category or a UMTC claim.
The earlier retained parallel snapshot differs from the current selected
verifier in three files, so it was not silently reused as current science.
Only the verifier's 24 necessary source files (**556,283 bytes**) were staged
from `c1c7c4e0b`, without a complete checkout or environment copy. The qualified
theory Python/Julia installation and existing process-tree measurement program
were reused. No scientific implementation, shared adapter or site setting changed.

One ordinary PBS command used the received full shared-memory reservation and
an explicit four-thread Julia setting. It ran public complete verification,
proof retention and reopening, then returned its allocation. Actual results:

- Complete **N/F/R: PROVED**, including intake, fusion and braiding; whole path
  **27.680 s**, with 27.654 s in the public verification call.
- **1,846/1,846 pentagon** predicates and **356/356 hexagon** predicates completed.
  The 101 structured events expose reconstruction, invertibility, coefficient
  work and equation phases. Pentagon traversal used four workers; the selected
  mutable relative-field hexagon arithmetic correctly retained its qualified
  one-worker fallback despite the four-thread runtime capacity.
- Process-tree RSS sampled 134 times, with no observation errors, reached
  **1,585,942,528 bytes (1.477 GiB)**. This is a sampled sum of process RSS,
  including children, not an exact instantaneous peak or unique physical-page
  count. It is not the whole-node reservation or an estimate for another input.
- The scheduler command exited zero. Native readback found both CPU pools free,
  no assigned jobs/CPUs and no assigned memory on their shared resource owner.
- A fresh local consumer, with verification/backend/execution imports forbidden,
  reopened the **754,693-byte** original proof, matched its full supplied input,
  checked all selected source bytes and retained native runtime, and read the
  original counters. All four received result files remained unchanged.

The native stream also contains 14 nonblank CAS diagnostic lines. An initial
local receiving parser incorrectly attempted to decode every stderr line as
JSON; the corrected reader separates structured events from that retained text.
No scientific process was repeated and no original record was rewritten. The
receipt records Julia 1.12.6, Nemo 0.56.1 and Hecke 0.39.21; these are observed
runtime facts, not new version locks.

Earlier unchanged wrong-F/wrong-R, unavailable-runtime, original-record and
parallel-workload qualifications remain at their original scopes. The larger
rank-17 measurement is not rerun: this control supplies the missing current
native progress/memory observation under the received allocation. There is no
new supported-core defect or justification for a larger benchmark sweep here.

The prior limit observation still applies: the request establishes admission
serialization, not a proved OS hard cap, and PBS over-limit termination was not
tested. Future commands need their own useful workload assessment and current
occupancy; no universal symbolic-memory forecast or safety claim follows.
Other destinations, confined-host integration and automatic goal recovery retain
their actual owners. No retired C12/rank-24 calculation was restarted.

The active campaign's private remote note now replaces its stale placement-flag
hold with these qualified facts. Its existing per-command authority is
unchanged, and caller acknowledgement is not claimed or made a qualification
gate. Current generic verifier source is available separately from its frozen
research/construction tools; no running source or method choice was altered.

Private command/source locators, preflight, original completion/release records,
measurement program reference, received proof/progress and cold-reader receipt
remain at
`WORK/shared-cluster-receiving-20261011-kw9tp11_/native-memory-20261014-fjRstgIN/`.
The small remote selected-source snapshot is retained for subsequent qualified
verification; no second environment, whole checkout or transfer archive remains.
The source is also recoverable from the declared Git commit and retained proof.
Concrete configuration and raw infrastructure observations stay local.

The six-file documentation/task update passes scoped privacy, 674 relative
Markdown references, checkpoint parsing, official ledger validation, unchanged
published ledger prefix and diff checks. Native proof receiving above is the
affected scientific check; this does not claim a full release gate or live-agent
research validation.

## Full-chain composition receiving — 2026-10-14

The separate theory publication is composed on merged main `f61f591c8`, after
the numerical entry/help receiving stack. Scientific and host implementations
remain unchanged. Accepted main ledger bytes and both completed histories are
preserved; incoming events are replayed through the official writer.

The current cold reader reopens the original complete A4 N/F/R proof with
verification, backend and execution imports forbidden. Its 24 selected source
files, all 1,846 pentagons and 356 hexagons, 101 progress events and 134 memory
samples agree with the original receipt. Nine original scientific/operational
evidence files remain unchanged. The two-command reservation record still
supports ordinary same-host serialization and release at its recorded scope.
This performs no new verifier call, inference, remote submission or host probe.

The earlier independent mathematical review and actual research evidence retain
their own scope; this composition supplies no new categorical premise or core
method adoption. Independent review of the updated head remains required before
merge. Theory owns finite #250 disposition; numerical destination qualification,
optional #251 placement and #259 confined-host receiving remain separate.

## Full-chain receiving and main composition — 2026-10-14

The full-chain receiver reviewed the increments through `d0963cca4`, including
the ordinary reservation and native control added after the prior independent
review of `08e9b8b4c`. A fresh reader on merged scientific source forbids
verification, backend and execution imports. It reopens the original complete
A4 proof, checks all 24 original source files against their recorded commit,
all equation/progress counts and the sampled memory record. Nine original
proof/observation/request/release files remain byte-identical. No job is
submitted and no mathematical verification is repeated.

The original allocation observations confirm that the competing job waited
and then started after release on the same physical host. The retained
post-release observations show returned resources; they are not a fresh
statement about present host availability. The OS-cap, other-destination,
known-category and sampled-RSS limitations above remain unchanged.

This seven-file theory publication is composed onto main `fdf23bdc1` after
reviewed numerical #280 -> #281 -> #283 -> #284. Scientific and host sources
are unchanged. Main's ledger prefix is preserved and all fifteen incoming
events are replayed through the official writer; both completed checkpoint
histories remain. Updated-head independent review is still required before
merge. Original partial-mathematics E2E and its independent checks retain
their previous scope, with no new inference or full release claim.

Local read-only receiving scripts and the receipt are in
`WORK/fullchain-publication-20261014-872fzaiy/`; private operational data
remain with their original owner.

## Current-main coordination composition — 2026-10-15

The independent review and both receiving sessions accept the scientific and
evidence scope of `0fcf13f9b`; their remaining finding is the task-record merge
conflict. This composition receives main `71277bfdb`, including the separately
merged #300 physical-input correction. Only the seven theory documentation and
coordination files differ from that main. All executable sources, mathematical
claims and original scientific evidence remain unchanged.

The complete 4,394-event main ledger prefix is preserved byte-for-byte. Its
seventeen missing incoming theory events are replayed through the canonical
writer, yielding 4,411 events. All incoming event contents and all 81 distinct
completed checkpoint entries from the two parents are retained. Existing
full-chain obligations remain visible; the current theory unit ends at this
finite publication, not at another native computation or framework rewrite.

Ledger validation, parent-history containment, checkpoint parsing, the exact
seven-file outbound scope, 623 relative file links, source lifecycle, scoped
privacy and whitespace checks pass. The #300 production correction and its
regressions match main exactly. This is a coordination-composition check, not
a new independent mathematical audit, verifier replay or resource probe.

Publish the composed head through the ordinary common gate for independent
review of this final delta before merge. Theory-owned #250 remains open until
accepted publication. Its finite qualification is complete; no resource wait,
larger benchmark, optional #251 placement or joint #136 release is introduced.

Main subsequently received the independently reviewed #303 continuation at
`603a1adb6`. The final composition preserves that implementation without any
theory-source adaptation. Its accepted 4,396-event main prefix is unchanged;
the same seventeen theory events and the preceding composition note are
replayed through the writer. Both parents' 81 distinct completed entries remain.
This updates only the coordination composition and its record, not any of the
received mathematical propositions. Review the final published head; the
earlier composition is not a second scientific qualification requirement.
