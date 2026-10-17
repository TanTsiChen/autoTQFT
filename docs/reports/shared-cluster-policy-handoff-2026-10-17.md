# Shared cluster execution and policy handoff

Date: 2026-10-17. Sender: theory. Receiver and implementation/maintenance owner:
full-chain. Status: ready for receiving review; shared placement implementation
and native qualification remain open.

The user assigns full-chain the audit, implementation and maintenance of the
project's common cluster configuration, submission/job-control mechanisms and
execution-policy plumbing. Theory and numerical owners define their scientific
execution requirements and validate their actual callers. Neither receives a
separate scheduler or independently maintained cluster configuration.

The implementation issue is [#346](https://github.com/TanTsiChen/autoTQFT/issues/346).
Physical/site qualification remains under
[#246](https://github.com/TanTsiChen/autoTQFT/issues/246).

## Accepted boundaries

One shared configuration source and the same `autotqft.execution.pbs` boundary
serve theory, numerics and full-chain. Each selected policy supplies ordinary
resource and placement requirements. Native PBS owns queueing and allocation.
This is a shared implementation, not a new central agent, approval service,
lease registry or second scheduler.

| Responsibility | Owner and boundary |
| --- | --- |
| Cluster connection, authorized destinations, queue/pool selection, site capacity and observation configuration | Full-chain maintains one operator-owned local authority for all three sides. Actual credentials stay in existing authentication facilities. |
| Scientific execution policy | Each scientific side defines its requirements. Full-chain audits and implements their common configuration/application path; no policy engines inside verifiers, constructors or solvers. |
| Submission, observation, original-job controls and reconnection | One shared execution implementation, independently of DSH or a particular scientific role. |
| Scientific programs, runtime qualification, inputs and results | Respective scientific owners. Different Python/Julia/numerical runtimes do not justify duplicate cluster configuration or submitters. |

The common executor must not infer a role or algorithm from command text. It
does not decide whether a command is a verifier, completion method or numerical
solve. Scientific resource estimators may supply requirements, but do not own
cluster admission. Existing host adapters may enforce caller grants and expose
common operations without introducing their own placement or job-state authority.

## Theory policy to implement

Only complete-input exact verification with a fixed check domain is eligible
for partial-host requests and shared-node execution. Estimate simultaneous
parent/child workspace, coefficient arithmetic, thread demand and headroom from
the actual operation and comparable measurements. Fixed predicate counts do
not make arithmetic constant-cost or provide an exact wall-time prediction.
An inadequately characterized verification may still use whole-host admission.

Completion, search, elimination and algebraic root encoding/isolation retain
one-task-per-physical-host admission. Fixed input or the word "exact" alone is
not an exception. In particular, the current canonical F export computations
are not supplied-data verifications and must not be resized to shared-node
requests under this policy. Short status queries and file inspection are control
operations, not scientific jobs requiring a whole-node allocation.

Whole-host admission reserves the site's qualified schedulable allowance across
overlapping CPU pools. It does not require scientific code to consume every
reserved byte or use every physical CPU, and it is not proof of OS enforcement.
The theory policy is not a restriction on numerical or full-chain policy.

At the present deployment, theory uses only the operator-selected default work
CPU pool, including short checks and data-processing jobs. The auxiliary pool
is not a theory fallback. Concrete queue names, capacities and core details
belong solely in the local configuration/handoff index. Pool quota and physical
performance/efficiency-core affinity must be distinguished.

## Confirmed state and gaps

The inspected source is `3b6644abe237980b70bc48303e7e3737236cfbb7`. Production
`qsub`/`qalter` calls in the inspected repository are centralized in
[`execution/pbs.py`](../../prototype/autotqft/execution/pbs.py);
[`research_files.py`](../../integrations/dsh/research_files.py) delegates to it.
No additional theory submitter is needed.

Current `submit()` always requests one selected physical host. Its optional
`compute_hosts` authorizes startup destinations and later retargeting; it does
not let PBS choose initial placement from that list. Agents independently
checking availability can select the same host and create unnecessary queueing.
Adding single-host profiles alone does not fix that race. The accepted
[#322](https://github.com/TanTsiChen/autoTQFT/issues/322) diagnostic/queued-recovery
capability remains useful, but does not close this new pool-placement scope.

The bounded inventory of existing worktree roots found one actual `clusters`
profile document. Other inspected cluster-receiving files contain handoff
locators, not independent profiles. This is not a complete inventory of inline
agent-host settings or remote deployment copies. Full-chain must identify their
active readers and distinguish derived launch settings from competing mutable
configuration authorities.

This unit added nine alternative theory profiles to the existing private file;
all ten theory profiles select the default work queue. New-host runtime
qualification and automatic multi-host placement have not been established.
No numerical profiles or existing accepted jobs were changed. Existing research
experiments can contain frozen host/resource assertions; do not retarget them
by rewriting their original inputs.

Native site inspection confirmed separate ordinary and auxiliary CPU quotas,
with memory shared per physical host. The available pool-status command reports
PBS allocations, explicitly not whole-machine occupancy. Site guidance also
states that runtime CPU/memory hard isolation is not configured. Do not describe
these observations as physical idleness, P-core binding or enforced memory caps.
The independent actual-occupancy command mentioned by the user has not yet been
identified and qualified in this unit.

## One local configuration authority

Use one shared local configuration source for cluster endpoints, authorized
host/pool selections, site resource accounting and optional observation tools.
All three sessions and their execution consumers must resolve that same source;
do not maintain one editable copy per worktree or science lane. Different
profile/policy selections within it are permitted. A small explicit reference
is sufficient; a configuration daemon or discovery framework is unnecessary.

The current file's location inside a numerical worktree does not make it
numerical-owned. Full-chain should decide whether to retain it by shared
reference or move it to a neutral operator-owned location, after auditing active
readers. Do not move/delete it first, leave stale launch scripts, or build a
second "unified" copy while the old one remains authoritative. Job receipts
recording their original request are evidence, not configuration copies to
rewrite. Keep required settings on the compute side so accepted jobs do not
depend on a live owner session or later mutable configuration reads.

The ignored `.autotqft/shared-cluster-policy-handoff.local.txt` in the sender
worktree names the current profile file, live research instructions, frozen
controller/runtime references and relevant local changes. It contains pointers
and operational facts, not a copied profile or credentials; it is not a new
configuration authority and must not be published.

## Receiving and implementation sequence

1. **Receive the boundary and inventory consumers.** Audit the existing local
   profile, inline host settings and direct/agent-host entrypoints. Confirm one
   shared configuration authority and preserve current grants and running work.
   Record full-chain ownership in the common operating/coordination instructions.
2. **Unify policy application.** Express ordinary resource and placement
   requirements through the common boundary. Preserve the theory verification
   exception without imposing it on numerics. Keep site-specific CPU pools and
   observation commands in shared local configuration, not scientific modules.
3. **Implement native pool placement.** Let PBS choose among authorized eligible
   destinations instead of relying on agent-side check-then-pin selection.
   First qualify how the actual site can express that pool. Removing a host
   constraint without an equivalent authorization boundary is not a repair.
   If site administration is required, report that bounded dependency rather
   than altering it without authority or inventing a project scheduler.
4. **Qualify observation and lifecycle.** Reuse native accounting; optionally
   attach a site-permitted physical-occupancy observation at the shared boundary.
   A scheduler-managed site must not require a bespoke monitoring script. On a
   mixed-use site, retain known untracked load and observation failures. An idle
   snapshot cannot reserve capacity or prevent later outside-PBS computation.
5. **Receive all affected callers and publish one coherent shared repair.**
   Theory supplies complete-verifier and whole-host-construction controls;
   numerical owners supply their own execution-policy controls; full-chain
   checks direct calls, hosted calls and shared configuration resolution. Do
   not restart a scientific campaign just to acknowledge this handoff.

## Acceptance and retained work

- Simultaneously submitted whole-host commands can use different eligible
  physical hosts instead of all being pinned to the original destination.
- Eligible partial-host commands can share resources while whole-host requests
  remain isolated under actual site accounting, including overlapping CPU pools.
- All three callers use the same configuration authority and implementation;
  distinct policy choices do not introduce duplicate submitters or role switches
  in the common executor.
- Unauthorized/login hosts and locally prohibited CPU pools are excluded.
  Missing optional monitoring, outside-PBS load and absent affinity/enforcement
  evidence remain distinguishable from scheduler allocation and scientific failure.
- Lost replies, queued/start races, reconnection and configuration-location
  changes preserve original job identity and outcomes. No blind resubmission,
  cancellation, permission expansion or edits to frozen scientific inputs.
- Portable fixture tests and real native-placement checks are reported
  separately. A theory-only test or documentation update is not shared closeout.

Existing controllers, source/runtime references and outputs remain available
until their consumers stop depending on them. This report authorizes no cleanup
of original research data or blanket migration of queued/running jobs.

## Delivered changes and validation

The sender has local documentation changes in `AGENTS.md`,
`docs/ARCHITECTURE.md`, `docs/FULLCHAIN_PARALLEL_WORK.md`,
`docs/INSTALL_AND_OPERATE.md` and `prototype/autotqft/execution/PBS.md`, plus this
report. They separate shared mechanisms, theory policy and private deployment.
No production execution or mathematical code was changed in this unit. Receive
this bounded batch, not unrelated research-branch changes. It is not yet a
published or accepted implementation commit.

The existing `autotqft.execution.pbs_test` and `research_pbs_test` suites ran
85 tests in 65.799 seconds: 84 passed and one optional Numba control was skipped
because that runtime was absent. These exercise portable command/host paths,
not new native multi-node placement. Whitespace and the scoped privacy scan
passed. The theory research-pool instructions were corrected locally and a
notice delivered to ten active terminals; this does not establish that every
researcher has consumed the notice or changed its next submission.

Full-chain receiving, implementation, native qualification and publication must
remain separate statuses in #346 and the existing handoff records. Theory
continues scientific work and caller qualification without building a competing
cluster implementation while this repair is received.

## Full-chain receiving

The [receiving report](shared-cluster-admission-receiving-2026-10-17.md) accepts
this requirements/documentation batch and records the separately implemented
reservation boundary and real native controls. Initial eligible-pool placement
and wider controller/profile receiving remain open; the sender validation above
retains its original scope.
