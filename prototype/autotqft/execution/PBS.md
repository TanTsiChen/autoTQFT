# PBS command execution

This optional backend submits ordinary single-node foreground commands through
OpenPBS/PBS Professional. PBS owns queueing, resource reservations and release.
The common adapter freshly observes and selects a permitted host for each new command. Research
chooses computations, resource requirements and concurrency. The adapter does
not import numerical methods, interpret scientific results, reserve future
experiments, copy scientific data or implement a second scheduler. Its interface
does not depend on a particular cluster, model or agent host. Multi-node MPI
solves and Torque compatibility are not qualified by this backend.

The same interface serves theory, numerical and full-chain work. A caller can submit an
existing exact pentagon/hexagon verifier or an ED/DMRG command with its own
qualified environment and resource estimate. Mathematical runtime adapters,
proof formats and numerical state formats remain with their scientific owners.
Read a retained scientific result to determine its meaning; neither a PBS exit
code nor a log line substitutes for that result. Explicit runtime settings such
as Julia threads or worker counts belong to the command and must fit its CPU
request; BLAS environment settings alone do not configure every runtime.

<details>
<summary><strong>Check whether a command can run on the selected site</strong></summary>

## Project-wide submission boundary

`autotqft.execution.pbs` is the shared owner of PBS command submission, native
placement requests, job identity, inspection, adjustment, cancellation and
execution receipts. All scientific roles and direct callers use this owner;
host integrations expose it without implementing another PBS client or
per-domain admission/recovery policy. This is one implementation and one native
scheduler authority per allocation, not a new central agent or project daemon.

Scientific callers supply the command, working directory, selected environment,
required resources and authorized destination. They own workload estimates,
method choices and interpretation of results. The common operator configuration
owns site routes, destination grants and qualified placement rules. Theory and
numerical environment setup and physical-host assignments remain separate;
separate profiles do not justify separate submission mechanisms. Shared
execution does not grant access to another role's scientific inputs or outputs.

Both ordinary command backends accept optional `submit_before`, an absolute Unix
timestamp supplied by the caller. An unchanged original is matched first. A new
local command checks the deadline under the existing pool publication lock; PBS
checks again in the actual control process before claiming its job directory.
Expiry raises `AdmissionExpired`, without a new submission. The hosted file
adapter exposes this as `allocation_expired` and forwards its caller restriction
to a remote file owner. Any stricter owner restriction also applies. Host clocks
must be synchronized for this absolute-time deployment contract. The control
endpoint uses `date` and `awk`, without requiring compute-side Python there.
Its second-resolution check rounds a fractional deadline down, so admission
may close less than one second early.

This admission restriction adds no site policy or scientific decision to C.
It does not expire an accepted queued job, cancel a running command, or change
native `walltime_seconds`. Original-job inspection, reuse and explicit stopping
retain their existing contracts. A native control failure remains a control
failure, even when a time restriction was selected. Caller renewal and cumulative
investment remain with [research allocation](../../../docs/guides/research-control/allocation.md#research-time-allocation).

The boundaries apply to direct and hosted callers alike:

| Owner | Responsibility |
| --- | --- |
| Scientific caller | Chooses the work, exact input/runtime eligibility, sharing policy and predicted demand; decides continuation, revision or stopping at scientific checkpoints. |
| Operator configuration and hosted file adapter | Authorize destinations, routes, programs and file grants. The hosted adapter checks observer program paths against its writable workspace and translates grants into the common interface. |
| `execution.pbs` | Reopens originals, obtains fresh facts for each new command, selects among eligible destinations and submits once; preserves identity during inspection or explicit adjustment. |
| `execution.placement` | Collects compute-origin facts and evaluates the declared physical/native requirements, including the actual-host check before payload startup. |
| SSH | Transports bounded control calls through existing authorized access. A configured connection address is preserved independently of normalized host identity. |
| Native PBS | Owns queueing, concurrent allocation, reservation and release. Its accounting cannot establish absence of work launched outside PBS. |

Observation is a read-only control operation. Its own qualified transport must
not appear as competing research, but its CPU and memory use remain in physical
totals. A failed startup check records an operational nonresult before the
payload starts; it neither decides a scientific conclusion nor submits a
replacement. These responsibilities require no new site queue, label, project
daemon, node lock or administrator-managed selector.

An idle-host observation is a snapshot, not a resource acquisition. Concurrent
callers can both observe idle and submit; the qualified PBS allocation must
prevent incompatible commands from running together. Ordinary numerical and
full-chain commands share hosts using their declared CPU and memory requirements.
Any explicitly required isolation must cover every relevant queue and CPU pool
on the physical host; do not reserve an entire host merely to submit a command.
Represent predicted demand, any larger scheduling reservation, actual thread
settings and observed use distinctly. Do not inflate scientific cost estimates
to encode isolation, or maintain per-agent host locks and reservation ledgers.
PBS owns waiting and release; access recovery inspects the original accepted
job rather than submitting a replacement after a lost reply.

The [execution policy](../../../docs/guides/environments.md#theory-environment-setup)
requires command-specific resource planning. Uncertain peak memory is not a
reason to reserve a host's entire memory. A caller may declare a justified
isolation requirement explicitly; no role or algorithm classifier belongs in
the common executor.

The shared command owner is implemented. Uniform concurrent-admission receiving
across the actual destinations remains under issue #246. Theory's qualified
[ordinary reservation](../../../docs/reports/theory-cluster-receiving-2026-10-11.md#ordinary-whole-resource-reservation--2026-10-14)
is site evidence, not automatic qualification of every numerical destination.
Acceptance uses two independent callers through this common entry, with distinct
environments/workspaces, submitting harmless commands concurrently to the same
physical host. Check nonoverlapping execution, release and subsequent progress,
including different vnodes/CPU pools and original-job reconnection after client
loss. Separate theory/numerical destination grants remain enforced. Processes
outside PBS and OS resource caps retain their separate site-level boundaries.

The [shared-admission receiving](../../../docs/reports/shared-cluster-admission-receiving-2026-10-17.md)
qualifies the optional reservation through seven real native commands on two
authorized destinations, including cross-pool contention and hosted re-entry.
Automatic initial node-pool placement and wider deployment remain separate.

Direct callers restrict each command's `compute_hosts` to destinations where
its exact inputs, workspace and runtime are available. The hosted
`research_run` operation exposes the same restriction as `eligible_destinations`,
a nonempty subset of the names returned by `research_site`. Include the initially
selected `destination`, when explicitly supplied. For example, a follow-up
using a state retained only at `default` supplies
`eligible_destinations=["default"]`. Omission preserves all of the invocation's
granted destinations, so it is appropriate only when the command can use them.

The common PBS owner retains the resulting host set in the original request;
its existing startup and queued-job adjustment checks enforce that set.
`research_job` reports the original `eligible_destinations` using the current
grant names. Re-entry or a changed grant cannot widen the original job, and
repeating its name with different eligibility refuses reuse. A new command may
use another destination after the caller establishes the exact input's
availability there. The executor neither inspects scientific arrays nor copies
them; identical path strings do not establish availability. This restriction
also bounds the initial per-command selection; it never copies inputs.

Role access to retained history does not require mounting all of that history
into each command. Hosted `research_run` can select `read_paths`, a list of
files or directories within the role's existing read-only grants. An empty
list uses only the writable workspace and configured runtime. Omission retains
all read grants, including for existing callers. Other history stays available
through `research_read`; selecting command inputs grants no additional access.
Selection checks a symlink's resolved target against those grants. Linux
commands retain the selected pathname's traversal entries, including intermediate
links and ordinary directories used before `..`. Link contents are captured when
building the command; entries already supplied by a selected directory or the
workspace keep their mounted form. Other existing traversal directories are
created empty, without mounting their contents. This follows explicitly selected
paths, not every link inside a selected directory or a script's inferred inputs.
The resolved data target remains a required mount; missing data or missing
traversal components are not repaired by granting more inputs.
The selected paths are part of the original command, so repeating a job with
a different effective selection refuses reuse rather than changing it.

Prepare the writable workspace and actual command inputs for the intended
destinations. For example, a command that uses shared inputs can omit unrelated
node-local history from `read_paths`; a command using the original node-local
state still needs its owner in `eligible_destinations`, or a separately prepared
and verified copy of the needed material. Required missing inputs remain errors.
The file owner does not infer dependencies, silently drop selected mounts, copy
state arrays, or widen the invocation's authorized pool. Existing jobs retain
their original workspace, input selection and eligible hosts.

The caller explicitly selects the executor under the
[test execution boundary](../../../docs/guides/testing.md#choosing-test-execution).
Known-light local checks do not require PBS merely because they contain numerical
operations. Loading a private profile alone does not route work; no local
resource shortage, failure or resource estimate triggers automatic fallback
between executors.

</details>

<details>
<summary><strong>Configure a site and reserve resources</strong></summary>

## Private site configuration

Use one operator-owned JSON file with a `clusters` mapping. Theory, numerical
and full-chain callers must resolve the same local configuration authority for
a deployment, not independently editable copies in their worktrees. Full-chain
owns its audit and maintenance together with the shared execution implementation;
scientific owners supply policy requirements and runtime qualification. Multiple
profiles within that common source may describe different authorized resources
or policy selections. The portable format is illustrated in
[clusters.example.json](../../../.autotqft/clusters.example.json).
The existing filename is `.autotqft/clusters.local.json`; it can instead live at
one external operator-owned path referenced by every worktree. Audit active
readers before moving it. Existing job requests retain their original settings;
they are not competing mutable configuration copies. The real file is private
and must never be committed, including by force. Restrict its file permissions to
the intended operators. Keys and authentication remain in ordinary SSH setup;
the profile contains no password or private key material.

| Profile field | Meaning |
| --- | --- |
| `ssh_hops` | Ordered SSH destinations/aliases. Each subsequent SSH runs on the preceding host. Empty means execute PBS commands locally; one configured OpenSSH alias may instead own ProxyJump, ports and keys. |
| `pbs_bin` | Directory containing native PBS commands, or empty to use PATH. |
| `launcher_python` | Compute-side Python 3 for the standard-library command launcher; defaults to `python3` in the original job PATH. An explicit path selects a site-installed interpreter. It is independent of the scientific runtime. |
| `queue` | Optional native queue; omission uses the site's default. |
| `login_hosts` | Required physical login/submission hostnames. Computation there is refused unless the selected destination has explicit `allow_login_compute: true` authorization. |
| `compute_host` | Legacy single-host spelling of the `default` destination. It grants a candidate, not a preferred node for new commands. Never an SSH alias. A dual-role login host still needs an explicit destination entry and authorization. |
| `destinations` | Named operator-authorized physical hosts. Each entry has `compute_host`, optional compute-side `ssh_hops` from the PBS control host, and qualified reservation settings. Omitted node hops use the original configured hostname, including its domain; an explicit empty list means this control endpoint is the actual compute host. Normalized short identity does not replace the connection address. |
| `observation` | Required for new placement: qualified actual-node collection settings. Absence still permits original-job reads/reuse, but cannot qualify a new submission. |
| `sharing_modes` | Permitted ordinary requirements, `exclusive` and/or `shared`; the first is the default. Omission permits only `shared`, using declared demand. Isolation requires an explicit policy; C does not classify programs. |
| `account`, `project` | Optional native accounting/project strings. |
| `work_root` | Absolute shared directory for small operational job records and logs. This is not the numerical state workspace. |
| `memory_reservation_bytes` | Optional positive minimum for explicit isolation and retained originals. A new shared command refuses a minimum that increases its native allocation beyond KiB-rounded demand. This field is neither estimated consumption nor a runtime cap. |
| `walltime_seconds` | Optional operator-selected PBS walltime request. If absent, supply it for the command. No repository-wide duration is assumed. |

Site names, hops, queues, accounts, paths and actual resource allocations are
private configuration. The committed example uses only reserved synthetic
names. CI uses the existing privacy scanner to reject forced local profiles,
private IP literals, SSH destinations and identifying PBS fields in copied
configuration/logs. Its fixtures use synthetic values; diagnostics print rule
and line identifiers, not the matching value. This plaintext lint cannot prove
that an arbitrary alias or a binary archive contains no private information;
review outgoing content as required by the repository privacy policy.

## Admission reservation

The caller's `memory_bytes` estimates the complete command's peak, including
its headroom. Ordinary shared commands request that demand rounded up to KiB.
This is enforced by the common submission owner for direct and hosted callers,
not only by recommended local profiles. A copied profile or destination
`memory_reservation_bytes` that would increase this native allocation causes an
actionable configuration diagnostic for that candidate before calling `qsub`.
Other qualified authorized destinations remain selectable. An explicitly
selected invalid destination, or a pool with no qualified destination, returns
`PlacementUnavailable`; hosted callers receive `not_submitted` with the same
per-destination facts. No original is created. Correct the operator minimum;
do not lower the scientific estimate or change sharing mode just to evade the
error. Native queue constraints still
qualify the actual allocation and are not silently converted into larger
scientific demands.

An explicitly selected isolation policy may use the larger configured
reservation. Submission retains demand and reservation separately.
Native eligibility checks use that same
rounded allocation for queue minima, maxima and available capacity. Advertised
vnode memory is rounded down to whole MiB, as in the
[OpenPBS scheduler](https://github.com/openpbs/openpbs/blob/v23.06.06/src/scheduler/node_info.cpp#L504-L506), before
checking remaining capacity or an explicit whole-host reservation. Assigned
memory and the command request are not rounded down. This also applies when
CPU vnodes reference a separate memory owner. Physical occupancy checks retain
the declared demand. A host-only adjustment checks and
preserves the original native allocation, including its units; it does not
round or change that allocation. A request larger than the profile minimum is
not clipped. `threads` and the scientific runtime's explicit thread choices
retain their existing meaning; reserving a host's memory does not ask the code
to use every CPU or consume that memory.

Whole-host isolation through this field requires a qualified consumable shared
by all relevant vnodes/CPU pools on every authorized destination. Use the site's
schedulable allowance, including system headroom, rather than physical nameplate
memory. Qualification must show a second positive-memory command waits and
subsequently progresses after release. A smaller reservation merely reserves
that amount; it cannot be called whole-host isolation. Outside-PBS processes and
OS hard limits remain separate. Uncertain memory by itself does not justify
whole-host isolation. Profiles selecting ordinary shared admission omit this
minimum. The executor neither classifies a verifier nor chooses a
scientific sharing policy.

Direct `submit` and hosted `research_run` use the same request construction.
`research_job` exposes declared `requirements` separately from `reservation`
and native `resources`/`usage`. Job inspection uses the original retained
request even if a profile later changes. Repeating a name with different
effective allocation refuses reuse; it never edits, resubmits or terminates the
old calculation. A no-op minimum equal to or below the declared demand does
not change effective allocation or rewrite original receipts. Accepted originals
are matched before the new-submission policy check: an earlier shared command
with a larger retained reservation remains readable and reusable, without
fresh placement or another submission. Host-only adjustment still preserves
its original allocation and target requirements.

Operator deployment resolves the common profile once into each launch's fixed
grants; those grants and accepted requests are immutable runtime evidence.
Updating the common authority is not permission to rewrite running launches.
Before adding a new profile field to active selections, qualify their controllers;
older frozen controllers may not accept the new field. Separate selections in
the same authority can stage the cutover without cloning the authority.

</details>

<details>
<summary><strong>Choose hosts and check access</strong></summary>

## Physical host separation

For this remote backend, login/submission nodes only submit and inspect jobs or
stage files; scientific programs run in PBS allocations. The operator configures
authorized destinations in the common private file and may require disjoint
hosts for different callers.
Where that policy applies, different queues or directories do not establish
physical separation. The common adapter does not require theory/numerical host
partitioning at every site. Existing private assignments remain in force until
the operator changes them; this distinction grants no additional destinations.

During deployment, check the required separation, resolving physical identities
across SSH aliases and configuration files. Repeat that check when assignments change. Multiple
profiles may describe the same assigned host with different queues or command
settings; their names and grouping in a file do not establish role isolation.
`load` reads and validates only the selected profile. Its compute destination
needs explicit destination-level `allow_login_compute: true` to overlap a declared
login host. Such a profile permits only `shared` execution and must configure
positive `observation.cpu_headroom_cores` and `memory_headroom_bytes`. The login
route is still recorded truthfully; do not remove a host from `login_hosts` to
evade the default refusal. This authorization grants no other login destination.
Hosts prohibited by the operator remain outside the destination allowlist.
Cross-session assignment is a
deployment responsibility, not a profile-loader check or a role registry in C.
Owners submit only to their assigned hosts.

For each new command, `submit` first checks for an unchanged original request.
Only a genuinely new request proceeds to placement. It intersects the profile's
authorized hosts with the command's input/runtime locality and any explicit
`destination`, obtains compute-origin observations through bounded parallel
probes, then reads native site capacity. Each candidate must satisfy both
native and physical checks. Eligible ties are distributed without a persistent
preferred node. Every later new command observes again.

An original predating placement intents may reuse an explicit destination when
its configured physical host is the retained host and the command, permissions
and reservation are unchanged. Renaming that destination does not change the
physical subject. Re-entry does not observe nodes, rewrite the request or submit
again; a changed host or newly explicit sharing requirement needs a new command.

If waiting for peers or native queries expires a previously valid physical
observation, selection refreshes only those expired destinations once, then
reads native capacity again. Slow valid peers whose facts are still fresh are
not repeated; failed peers are not retried. Expired native capacity alone needs
only a native refresh. Every selected node still needs fresh physical and native
facts after this bounded refresh; there is no unbounded polling loop or
observation reuse across new commands.

The adapter sends one ordinary `select=...:host=...` request for the chosen host.
Two callers can still observe the same available node; PBS reservations own
that race and may queue one original. No project capacity lock, placement daemon,
automatic retargeting or duplicate submission is introduced. Existing queues
and permitted SSH routes suffice; this path requires no new site labels.

If no candidate qualifies, the adapter first rechecks the original request:
another same-name caller may have submitted during observation. A matching
original is reused; a changed request is refused, and unreadable or incomplete
original records remain control uncertainty. Only confirmed absence returns
`PlacementUnavailable` with per-destination facts to direct callers, or
`not_submitted` to hosted callers. This path creates no job directory, so a
later explicit attempt can observe again. This differs from an uncertain
`qsub`: after preparation, preserve the original directory and inspect it
rather than selecting another host or submitting again. Atomic directory
creation prevents concurrent same-name submissions from creating two jobs.

Before the payload starts, its retained launch script checks the PBS allocation,
actual hostname and a fresh compute-local observation using the frozen original
settings. A failed startup check writes `startup.json`, exits with code 125 and
leaves `command_exit.started_at` null. The payload did not start; this is no
scientific conclusion and does not authorize an automatic replacement. The
check never terminates an already-running payload. Existing frozen scripts and
receipts are not rewritten. Physical identity comparisons treat short and
qualified spellings of the same hostname alike. The configured native PBS
host selector and SSH address retain their original spelling: `qsub` and
`qalter` send the configured selector exactly. An explicit queued adjustment
can correct an earlier shortened selector on the same physical host; an exact
selector match is an observation-only no-op.

## Shared-host observations and access

Deployment qualifies each owner's runtime, host assignment and site behavior;
routine jobs reuse that setup. Requalify the relevant part after a setup change
or contrary observations, rather than reinstalling or repeating full scientific
environment controls for each submission. Each new placement decision refreshes
the selected candidates' actual compute-node occupancy as well as PBS allocation
records. Observing a previous task, profile or controller is not that check.
Routine progress reviews continue to inspect allocation, occupancy and command
progress as needed. Profile loading performs no host probing, package installation
or scientific qualification.

CPU affinity and host capacity are distinct observations. `cpu_count` and
`busy_cpu_cores` describe the collector's usable CPUs; `host_cpu_count` and
`host_busy_cpu_cores` describe the whole physical host, including work outside
PBS and outside that affinity. The workload must fit its usable CPUs. Positive
`cpu_headroom_cores` additionally requires spare whole-host capacity after the
workload, without enlarging its PBS request. This remains true at startup when
PBS confines a job to its requested CPUs. Custom observers must supply a valid
host total for positive headroom; missing facts are unavailable. Older retained
zero-headroom specifications remain readable without that field.

Supply the command's resource request under the selected execution policy.
Shared-host and whole-host requests use this same submission interface; C adds
no scientific estimator or role classifier. Account for all simultaneously
resident processes and required headroom. A whole-host reservation may exceed
predicted demand, and neither value proves runtime enforcement.

For every new command, use current observations originating on each candidate
physical compute node to decide whether it can accept that command. Check CPU
activity and computational processes, usable/available memory and memory pressure,
and the task's resource and isolation requirements. Include processes outside
PBS. The observation must identify the actual compute host, its time and any
coverage limitation; information from the login/controller host is insufficient.
Routine system services do not require exactly zero load. PBS reservations and
native state remain necessary allocation evidence but cannot replace this check:
native `free` is not evidence of physical idleness.

The access method is site-specific; obtaining the compute-local information is
required. Reuse permitted read-only access or qualified existing telemetry, with
no requirement for new PBS labels, queues or a privileged monitoring service.
An absent, failed, stale or incomplete observation cannot qualify a node as
available. Select another fully observed eligible node or report that availability
cannot be confirmed; do not fall back to the default host or scheduler-only data.
Unconfirmed availability is not scientific failure or physical infeasibility.
Observation and job control belong at the common execution boundary.

`pbs.observe` and `pbs.submit` share the same observation implementation.
Responses are validated on arrival, before waiting for other destinations.
Native capacity is obtained after collection, so a slow valid peer cannot
expire that shared snapshot during collection. Only independently valid
physical responses which expired while waiting qualify for the one bounded
refresh. Invalid identity, coverage or clocks do not qualify a peer for another
probe in that selection attempt.

Additional queue/default-chunk and retained native constraints use existing
resource types read with `qmgr -c 'list resource ...'` on the selected server.
Numeric consumables compare available minus assigned capacity, including an
indirect resource's owner; Boolean and string labels retain native matching
semantics. String matching is case-sensitive. Missing definitions, unsupported
types or ambiguous JSON label encodings cannot qualify placement. This is a
read-only status operation, requiring no new resource, queue or administrator
setting; PBS continues to decide scheduling and concurrent reservations.

The standard-library Linux collector reads per-CPU counters, visible process
state, `MemAvailable` and PSI memory pressure on the actual compute host. It
reports host identity, sampling times and coverage, including visible procfs
restrictions. Site qualification must establish that the access route exposes
the physical host rather than a restricted namespace. Missing PSI or incomplete
process visibility remains unavailable, not idle.

Observation settings control the short sample interval (default 0.2 seconds),
maximum age (30 seconds), parallel probes (8), idle CPU allowance (0.25 cores),
CPU headroom (0 cores), memory headroom (0 bytes beyond the caller's allowance),
and maximum memory pressure (0.01 as a fraction). These are placement settings, not scientific
budgets or process termination thresholds. A whole-host command must have no
unqualified resident processes and remain within the idle CPU allowance; a
shared command needs sufficient CPU and memory headroom. All modes check
coverage, freshness, identity and pressure.

Deployment and campaign expansion must use the same declared sharing mode for
physical and native eligibility. An `exclusive` physical check combined with a
`shared` native check incorrectly excludes occupied hosts that have capacity
for the next shared command. Resident processes remain observed; their presence
alone is not a shared-capacity refusal. Use the command's memory and CPU demand,
not whole-host idleness or an estimate for all future work in a research episode.
The configured default is the first permitted `sharing_modes` entry; an explicit
mode must be permitted by that profile. Site observations do not reserve capacity
or qualify an unspecified future command. Ordinary `submit` reobserves and checks
both kinds of capacity with the same request, including after deployment checks.

`cpu_headroom_cores` is additional unused physical CPU capacity required after
the declared command demand; it is distinct from the small idle-measurement
allowance. CPU and memory headroom are checked at placement and again at actual
startup, without increasing the PBS request or changing scientific demand.
These observations are not an atomic capacity lease or an enforced process
limit. Qualify aggregate native allocations and outside-PBS load for dual-role
hosts, and preserve their interactive/control capacity; the adapter does not
create queues, reserve a second scheduling pool or claim a hard resource limit.

Qualified `service_uids` and exact `service_cgroups` may exclude system services
from the resident-process count. Their CPU and memory use still contributes to
the physical totals. The research/observer UID cannot be excluded. Cgroup
exceptions match exact kernel-reported membership, without descendant matching
or process-name classification. Qualify only service units, such as a user
manager's init scope, never the research user's slice or scientific job groups.
This accommodates ordinary login services without hiding sibling computations.
The collector itself and qualified control transport are excluded from the count.
Concurrent standard collectors from the same account are recognized by their
interpreter identity, exact control invocation and bounded process age. A
configured observer calling the supplied collector also recognizes concurrent
invocations of that same selected program, as described below. They
do not count as competing research processes; their CPU use remains visible.
Their short dedicated transport is checked independently of whether the current
collector started through SSH or PBS. A shell must use the account's login-shell
or `/bin/sh` executable identity and invoke the child's complete argv through
`-c`, optionally with `exec`. A non-PTY OpenSSH session must have the exact
account invocation, kernel UID/comm and a root-owned privilege-separation
parent. SSH executable reads may be denied; the latter checks do not require
them. Only the same account's short processes with solely that control child
are excluded. Other children, older processes, arbitrary wrappers, changed
commands and research Python parents remain visible. Unsupported transports
need site qualification rather than a broad SSH, shell, name or user exception.
The same checks apply to the current collector's ancestors, stopping at the
first unqualified process. At PBS startup, the generated shell supplies its
actual script operand (including a native spool path). Only that immediate,
dedicated shell with the qualified executable identity gains the startup
exception. Its age includes waiting for the original request's visibility,
so it does not use the short-transport age cutoff. The fresh controller,
exact script, account and sole control child remain required; other ancestors,
older ordinary transports and competing children remain visible. Ordinary
compute-local observation never exempts a research caller.
This operational identification is not adversarial process attestation.


A destination may instead select `observer: ["/absolute/operator/program"]` on
the actual compute host: one executable program with no configured operands.
It receives one JSON observation-settings argument and must
produce the same structured facts; a text assertion of idleness is insufficient.
This is a qualified site adapter, not an agent-supplied command. Standard
collection needs no site-specific installed script: source travels through the
existing control transport, and the startup script retains its own exact copy.
An executable script with an operator-owned shebang/runtime is supported.
When it calls the supplied `collect()` directly, the startup owner passes private
invocation context through that observer's environment. The collector matches
its immediate parent by PID, complete generated invocation, executable identity,
account and bounded age, then qualifies the identified generated shell by the
same dedicated-child rule. This context is confined to the observer subprocess;
it is absent from the scientific payload. Extra wrappers or research ancestors
gain no exception. Missing or mismatched context leaves those processes visible.
The one JSON settings argument and structured observation interface are unchanged.
Both preflight and startup declare the selected program and settings privately
to that observer subprocess. The collector checks this declaration against its
actual procfs command, including the shebang invocation. Peers must have the
same executable/interpreter, account and program invocation prefix, one valid
observation-settings argument, and a process age within the control lifetime.
Their settings may differ between callers. Dedicated shells may invoke the
declared program through its private environment or execute its observed argv;
the existing sole-child and shell-identity checks still apply. Different
programs, extra operands, malformed policies, unrelated descendants and missing
or mismatched declarations remain visible. The program declaration does not
reach the scientific payload and does not establish adversarial attestation.

Generic `[python, script, ...]`, shell commands and configured extra arguments
are refused at the shared boundary, including startup. Site parameters and
dependencies belong to the trusted adapter, outside the research workspace;
the executor does not parse arbitrary interpreter grammars or authorize programs
from strings that an interpreter might treat as code. This restriction concerns
the privileged observer, not the scientific payload's ordinary literal argv.
The hosted adapter checks every observer path alias and ancestor against the
writable workspace and retains the canonical command in the startup script.
The qualified shared runtime must give that canonical path the same meaning
on the file owner and each compute destination. An operator-owned alias cannot
pass through a workspace-controlled link, even when its present target is
outside the workspace. Missing retired observers do not block original reads.
Original-job reuse and reads do not depend on observer availability. Collection
settings and routes can change without rewriting an accepted job; changed
command, eligibility, reservation or sharing requirements need a new name.

Other users may start processes outside PBS at any time, including after our
allocation begins. Scheduler reservations and a `free` node status describe
PBS accounting, not guaranteed physical isolation. Even a native PBS reservation
cannot exclude processes that bypass its controls. A pre-start observation
cannot establish availability for the rest of the calculation. During ordinary
progress reviews, the research agent considers actual memory pressure, CPU/load
observations and numerical output together, rather than interpreting contention
as a solver failure or a lack of convergence.

Once our computation is running, later arrivals do not grant other work priority
over it. Do not automatically pause, reduce threads, relinquish
an allocation or cancel our job to accommodate it. An adjustment needs an
observed consequence for our execution and a scientific or operational reason;
protect useful states if recovery becomes necessary. Continue to submit through
PBS and respect the granted allocation. Enforced isolation belongs to the
cluster's access controls and resource limits, not another scheduler, automatic
yield policy or resource-management loop in C.

Some sites permit SSH to a compute node only while the user has an active PBS
allocation there. Direct compute-node SSH is one possible observation transport,
not a required implementation or a liveness test. Use existing permitted telemetry
originating on the selected node when direct access is unavailable. If no permitted
route can provide the required current information, report availability as
unconfirmed instead of declaring the node idle from PBS records. Do not bypass
access restrictions. Within an allocation, inspect the actual compute-side mount,
memory and processes and retain small observations for later inspection. An access
refusal alone does not establish that the node is down or the job failed. Retain
needed scientific outputs before the allocation ends.

</details>

<details>
<summary><strong>Submit and inspect jobs</strong></summary>

## Ordinary use

The caller establishes exact input/runtime access and declares the eligible
hosts. The common owner checks current physical and native availability and
selects anew for this command. Qualify the site's observation routes and
reservation policy before enabling new submissions; actual caller deployment
and receiving remain under #346 and #246.

```python
from autotqft.execution import pbs

cluster = pbs.load(".autotqft/clusters.local.json", "example")
job = pbs.submit(
    cluster, "experiment_001",
    ["/shared/example/environment/bin/python", "-u", "calculation.py"],
    cwd="/shared/example/research/experiment_001",
    memory_bytes=8 * 2**30, threads=4,
    # Set walltime_seconds here if the private profile has no suitable value.
)
state = pbs.inspect(cluster, job)
print(pbs.tail(cluster, job))
# pbs.stop(cluster, job)  # Explicit native qdel when the researcher chooses.
```

The memory/thread values above are illustrative, not defaults. Requirements
belong to this command. The adapter requests one PBS chunk with memory demand
or the profile's larger admission reservation, rounded up to KiB, and the supplied
thread count; standard numerical thread variables
are set before the program starts, including `MKL_NUM_THREADS` and
`OMP_NUM_THREADS`. Here `threads=N` requests `ncpus=N` and `ompthreads=N` while
configuring each supported library; it is not proof of a job-wide CPU quota.
Actual CPU enforcement depends on site configuration. See the
[shared thread semantics and runtime qualification](README.md#cpu-and-thread-semantics).
Only explicit environment overrides enter
the script. The adapter never uses `qsub -V` to export the control environment.
Compute nodes need the selected Python 3 launcher. It starts with `-I -S`
before applying command overrides, uses only the standard library, and replaces
itself with the requested external program. It imports no scientific package
and neither waits for nor retries an executed program. The command keeps its
original argument list, working directory and environment; its PATH is searched
through actual execution attempts, including fallback after an unavailable
interpreter. The launcher restores Python's ignored native-child signals and
the job's original `LC_CTYPE` presence/value before applying explicit command
overrides; Python's own startup locale is not exported to the command.
Startup failures remain failed operational receipts. The parent
shell writes receipts using its original control environment. This launch
requirement does not select or combine the theory and numerical environments.
Before opening its output log, the shell waits for its already-published
original request to become readable on the compute-side shared mount, with at
most thirty one-second sleeps. This is a startup visibility grace, not a
scientific deadline, a retry of the command, or proof that every filesystem
operation returns within that time. It neither creates a replacement directory
nor stages scientific inputs. Persistent absence stops before the payload with
exit code 125 and an explicit native PBS diagnostic.

If the shared exit receipt cannot be written, the shell also emits the original
job ID, exit code and command timing to its retained native PBS stderr. A null
start distinguishes a pre-command failure; a later receipt-write failure does
not erase an actual command start or change its exit code. The native diagnostic
descriptor is closed before the scientific command. PBS keeps native output
under the existing `-k oe` behavior; site-native output may therefore supply
positive failure evidence even without job history. This is not a second
shared job registry: ordinary inspection still reports `unknown` when it has
neither a readable shared receipt nor a terminal native record. An operator's
separate native-output observation must be retained with the original identity;
missing records never authorize resubmission. See
[issue #400](https://github.com/TanTsiChen/autoTQFT/issues/400) for native receiving
and filesystem qualification limits.
The supplied demand already includes the scientific caller's reviewed process
allowance; the adapter adds no second margin and runs no estimator. PBS may
enforce this resource as a memory limit according to site configuration
([PBS User Guide, resource limits](https://help.altair.com/2024.1.0/PBS%20Professional/PBSUserGuide2024.1.pdf)).
This external limit is distinct from the local runner's occupation accounting.
Review actual execution requirements and the site's limits before submission;
an externally terminated job is an execution failure, not evidence against the
physical model. No automatic resource or scientific-parameter adjustment is
introduced by this adapter.
Supply a qualified interpreter/runtime and already-staged inputs on storage
visible to eligible compute nodes. Its math-library backend must match those
compute hosts, independently of the submitting machine's CPU or Python
environment; its preparer follows
[numerical environment setup](../../../docs/guides/environments/numerics.md#numerical-environment-setup).
Ordinary transfer tools remain sufficient;
there is no project-owned scientific archive or transfer protocol here.

</details>

<details>
<summary><strong>Set up storage for numerical work</strong></summary>

## Shared storage and numerical workspaces

Check the submission host's mounts and verify compute-node paths from inside
the PBS allocation before numerical I/O. A directory named `home` is not
universally local, and a submission host's mount table does not describe a
compute node. Identical shared path names on different clusters need not refer
to the same filesystem. Concrete paths and mount observations belong in private
site configuration/operations records.

| Data | Placement and use |
| --- | --- |
| Qualified source and packages | Shared, predominantly read-only; reuse a suitable frozen source for long work. A fresh numerical workspace does not require another complete Git checkout or environment copy. |
| PBS records, progress logs and small numerical summaries | Shared, so the controlling agent can inspect them without reading state arrays. Keep log volume reasonable. |
| Active wavefunctions, eigenvectors, MPS, numerical scratch and repeated checkpoints | A fresh workspace on the allocated node's verified local storage. Use that node's home when it has been verified local. |
| Scientific outputs selected for retention or reuse | Publish small results with the retained state's actual host and path. Keep needed large states in that node's local data directory unless the operator deliberately selects a separate archive destination. Shared storage is not the default state archive. |

The numerical command prepares its workspace after PBS assigns a host, resolves
that host's home, stages needed inputs once, and directs state files and temporary
files there. Its initial `cwd` may be the shared bootstrap directory in the
example above; that does not make it the scientific output directory. The
command changes directory or passes explicit local output paths before solving.
Keep the existing numerical file formats. C continues to accept an ordinary
command and does not acquire a state-transfer, retention or placement controller.

For the ordinary-file host, select an absolute `working_root` storage base
on verified node-local storage. The shared file adapter derives a separate data
namespace from each research workspace and creates a directory for each original
command there after placement. Default numerical/comparison roles and separate
episodes therefore do not share an implicit data grant, even with one runtime
configuration. The adapter starts the confined Python
there, and supplies `AUTOTQFT_WORKDIR`. `HOME` and `TMPDIR` use its `.tmp`
directory. `AUTOTQFT_WORKSPACE` retains the shared workspace for code, compact
progress and reports. The command may write both locations; this is an explicit
storage interface, not a file-size classifier or automatic garbage collector.
Job details return `working_directory`; combine it with the observed execution
host, not just the initially requested destination. Existing originals retain
their original locations when this option is added, changed or removed for
future submissions. Receiving the same request retains its original bootstrap
and storage identity; it does not grant that old directory to new commands.
Changed command arguments and requirements still fail original-request matching.

Later commands can select needed paths under their own workspace data namespace with
`research_run.read_paths`. These mounts are read-only and are checked on the
execution node; the whole data root is not mounted by default. Select only
destinations holding those inputs using the existing `eligible_destinations`.
Data from another workspace, including another role or episode, requires an
explicit read grant. The storage base itself is not an implicit read grant.
All selected inputs are resolved against their grants on the execution node,
including explicitly granted producer data outside the consumer's namespace.
The adapter opens authorized objects without following replaceable path
components and retains their descriptors through bubblewrap's FD mounts.
Input aliases and empty traversal directories are rebuilt from the execution
node's layout. Supported in-grant aliases retain their selected pathnames;
unselected directory contents are not added to make those names traversable.
Use a qualified
bubblewrap runtime supporting `--ro-bind-fd` and `--bind-fd` for fresh commands
with selected data or node-local working directories. Original job inspection
does not require these capabilities. Holding a descriptor protects object
selection, not a snapshot of bytes being modified in place; choose ready
producer outputs for scientific consumption. No array copy or content hash is
required for mounting. A submission host
cannot read an unmounted compute-local state through `research_read`; publish
small observations to the shared workspace. No automatic data movement or new
placement service is introduced.

Before an expensive job exits, retain the results and any state needed for
future measurements, continuation or independent checking. Verify a necessary
copy before retiring its original; choose recovery checkpoints according to
recomputation cost. A later PBS job may run on another node and must not assume
the same home contains the previous state. Stage the selected retained state
once for that new command, or select its existing host. Shared storage may be
used for an explicitly selected transfer, with a removal plan; it is not the
working filesystem for repeated large-state I/O.

Retire disposable staging and scientifically unneeded intermediate states when
their consumers finish. On failed transfer or unresolved scientific use, retain
the original for recovery. PBS resource release and data retirement are separate:
do not keep an idle compute allocation merely to preserve files, and do not
delete the only useful state merely because a command ended.

Each new command needs a fresh name/directory. Repeating an unchanged named
submission returns its existing directory without another `qsub`; changed
commands or requirements are rejected under that name. It retains the command request,
script, PBS ID, live output log and a small command-exit receipt. The receipt
is useful on sites without job history and claims only a process exit. Scientific
outputs live outside that directory and remain readable after its retirement.
New command-exit receipts also include `started_at` and `finished_at` epoch
seconds for the foreground command. These provide second-resolution elapsed
observations when scheduler history is unavailable, not measured CPU use,
resource enforcement or a research limit. A pre-start failure has a null start;
older receipts and interrupted jobs can lack timing. Preserve that uncertainty
instead of substituting requested walltime or queue residence time.

`inspect` and `inspect_many` attach the same `cost` interpretation for direct
callers and hosts. Final native F/X walltime is preferred when available. While
native R/E accounting is still changing, valid completed-command timestamps
supply the duration; without them, the native walltime remains partial even if
the exit code is known. Raw native `cput` is `scheduler_cpu_seconds`, while
`measured_cpu_seconds` stays unknown until site qualification establishes
whole-command coverage (#246). Command completion, scheduler release and cost
completeness are distinct. A cost observation can remain usable while scheduler
access is unavailable, without claiming that PBS released the allocation.

The existing Linux launcher also records optional process-tree samples in
`process-usage.json`, outside the payload's confinement. Both direct and hosted
cost readers expose the same sampled CPU and RSS, coverage and errors described
in the [common cost contract](README.md). This observes the actual compute-side
descendants without granting research access to additional paths. It does not
establish complete CPU accounting or exact peak RSS; #246 remains open. Damaged
or absent sampling data affect only this optional observation, not the original
request, command exit, elapsed/slot-time or other jobs. Sampling neither retries
nor stops scientific work and does not consult its numerical estimates.

`inspect_many(cluster, directories)` reads the supplied original records and
queries native IDs in groups of at most 128, preserving the full input order and
denominator. Each group uses one small-record control call, one live query and
an optional history query for absent IDs. A nonzero multi-ID `qstat` may still
contain valid observations; retain them while marking unavailable operands
explicitly. No cache, second job database or automatic retry is added. Hosts
read `requests(cluster)` to discover originals at the execution owner, then
filter workspaces before calling this API; PBS execution does not own their
file grants. `requests(cluster, directories, allow_missing=True)` can distinguish
absent directories when resolving caller names; an incomplete original or a
failed read remains unavailable. This check is at the execution owner and is
not atomic admission; `submit` still owns original-job concurrency.
`requests(cluster, directories)` reads selected originals before
named inspection or mutation. It uses the same batched record reader. A failed
record is reported for its original job; failed transfers invalidate only their
own batch. Healthy jobs and other batches retain their observations and costs.
Every file payload and its read status is encoded before batch framing, then
decoded independently. Invalid UTF-8 or NUL in one machine record cannot break
other originals' frames. Requests, job identities and machine facts remain
strictly decoded and validated; submission diagnostics and output use replacement
decoding for display. A binary submission warning does not invalidate an otherwise
valid completed command. Encoding success cannot hide a failed file read.
Invalid receipt identities remain unavailable and cannot authorize adjustment.
Malformed native output retains its parse error, native exit code and bounded
stderr. Inspections also return at most the last 16,000 output bytes, decoded
with replacement for incomplete UTF-8; a log read failure is `output_error`
and does not discard a valid execution observation. Shell, `find`, `tail` and
`base64` must be available at the control owner; no control-side Python is needed.
`autotqft.execution.usage(observations)` aggregates these costs and
marks missing/unfinished observations partial. Preserve needed small records
before retirement; this is not lifetime accounting or a spending limit.

Calls may use a fresh client process: reconnect by passing the same profile and
returned directory to `inspect`, not by resubmitting. If submission loses its
response, inspect the expected directory and the native queue. Uncertainty does
not authorize another submission. A repeated name cannot overwrite or launch a
second job.

Request comparison uses the effective host authorization: an omitted
`compute_hosts` means the original single compute host, and host spelling,
list order or duplicate entries do not change that permission. Retained request
bytes are not rewritten. A genuine permission or command/requirement change is
still rejected under the original name.

Explicit environment overrides apply only to the scientific child command.
The wrapper retains its own utility search path and the scheduler's original
job identity when writing the receipt. HUP, INT and TERM produce nonzero exits;
an interrupted foreground command cannot acquire a successful fallback receipt.
An uncatchable kill or node loss can leave no receipt and remains unknown when
the scheduler also has no terminal record.

The script writes its live command output directly to the shared operational
directory. Native `qsub -k oe` keeps PBS's bootstrap output on the execution host;
it avoids an unnecessary PBS copy-back of an otherwise empty scheduler stream
before resources can be released. Bootstrap failures that precede the script's
log redirection retain their native PBS diagnostics on that host. This uses
ordinary PBS behavior, not a site-specific transfer service. Do not assume that
PBS's direct-write mode works merely because a path is shared: some sites require
an administrator's path mapping for that separate facility.

`cluster.run(arguments)` provides short text control calls through the configured
transport, with a 30-second limit on the entire call, including command execution
and response transfer. Use it for status, small metadata and short staging
commands. Transfer state archives and large result files with ordinary binary
file-transfer tools through the site's configured SSH access; do not turn them
into a large captured text/base64 response. Scientific reading and measurement
of those states belong in the compute allocation.

This control limit is independent of the PBS computation. A failed transfer or
lost response does not establish that the submitted calculation failed; inspect
its existing record before deciding on another action. Submissions are not
automatically retried. PBS rerunning is disabled for these ordinary commands.

</details>

<details>
<summary><strong>Run a calculation through the scientific interface</strong></summary>

## Scientific callers and host access

For external theory research, the [startup handoff](../../../docs/guides/execution.md#remote-execution-handoff-for-theory-research)
connects this interface to the selected private deployment and scientific-result
reader. It adds no execution adapter or authority to a configured profile.

Theory and full-chain sessions use this same public command interface. The
controller needs its private profile and ordinary SSH access; the submitted
process needs its own qualified runtime, source and inputs. Qualification covers
the actual child processes, not just imports in the controller. Scientific
owners retain separate environment instructions, tasks and receiving evidence:
see [theory environment setup](../../../docs/guides/environments.md#theory-environment-setup)
and [numerical environment setup](../../../docs/guides/environments/numerics.md#numerical-environment-setup).
Neither scientific environment is defined by the other's installation. They
may reuse suitable common dependencies without inheriting each other's solver,
verifier or research configuration. C receives an ordinary command and does not
translate scientific tasks or qualify their conclusions.

Availability of this library does not silently change a host's permissions.
The `research-files` adapter selects PBS only when its operator grants include
one explicit `pbs` profile, instead of `pool`. That value contains only the
selected profile's fields from the private `clusters` mapping, not the mapping
or credentials. Ordinary file tools and scientific APIs stay unchanged. The
controller and allocation must see the same absolute workspace, input, runtime
and operational paths; running the controller on a submission host with shared
storage is one suitable deployment. The compute runtime must support the
controller's confinement platform; heterogeneous controller/compute path or OS
translation is not implemented. This adapter does not mount filesystems,
map remote paths, synchronize workspaces or copy states on reconnection.

The host retains the original grants outside writable research files. Its
`run` submits an ordinary confined command; `job` uses this workspace's original
C directories for inspection and explicit stop. Repeating the same name and
command observes that submission only when the effective requirements still
match, including the initially selected compute host and walltime. Different
commands or requirements need a new name. Placement adjustment uses the original
job as described below; it does not create a new command. `job()` reads the original request and
remains available after these profile values change. PBS submission owns
creation of a fresh operational work root on the granted shared filesystem;
the preconfigured-pool requirement belongs only to local execution.
Inventory, requests, receipts and bounded output are read through the configured
execution owner. A configured root may be a directory symlink; the execution
owner follows it and requires a directory. A broken link or non-directory root
is an observation failure, not an empty inventory.
A shared path does not imply immediate visibility through the
file host's filesystem client. Named inspection, reuse, stop and adjustment use
the configured owner-side root without substituting its host-local canonical
path. Local canonicalization still checks workspace/grant separation.
The host checks workspace authorization before
native inspection, output observation or mutation; local existence/glob checks
cannot establish that an original PBS command is absent. An unreadable request
whose workspace cannot be established makes the listing incomplete without
exposing another workspace's execution. Missing/unavailable inventory is not a
complete zero-cost observation; a root that has not yet been created can still
be created by the first explicit submission. Repeating the unchanged name
continues to inspect that original command.
The executor validates consumed request, receipt and native-record fields per
original. A malformed record leaves that job unavailable, retaining healthy
jobs and their known costs; an attributable malformed request still contributes
to the incomplete denominator. Unattributable requests instead make inventory
incomplete without exposing their contents. Status/cost observation can omit
log reads with `include_output=False` on `pbs.inspect` or `pbs.inspect_many`.
The file host's `usage()` takes that path for every authorized original;
ordinary `job()` observation retains bounded output.
The selected local `job(names=[...])` adapter likewise retains healthy rows when
another selected original cannot be read. It returns a partial batch with a
per-original unavailable diagnostic. Failed workspace authorization exposes no
request, execution facts or output, and does not authorize mutation or resubmission.
Selected local reads use `local.inspect(..., include_pool=False)` so an unreadable
active peer cannot hide a healthy original through aggregate occupation reads.
The omitted pool view is not zero occupation; ordinary inspection and resource
admission retain their complete accounting requirements.
A lost control response returns `observation_unavailable`; a submitted
directory with no known PBS identity remains `submission_unknown`. Neither
authorizes another solve. An original completion receipt can recover a lost
submission identity without submitting again or modifying the receipt.
Native control failures include a bounded private diagnostic, separate from
the scientific command's exit code. Submission stderr is retained in the
original operational directory, so an interrupted client does not lose the
reason for a refusal. A diagnostic alone does not prove an uncertain submission
was rejected and never authorizes an automatic retry.

If the file owner remains reachable but a scheduler query fails while the
original directory remains readable,
`job` returns `observation_unavailable` together with any validated
`command_exit`, execution observation and output tail. Those facts remain
usable for reading and assessing the original result; they do not establish
the current allocation state or resource release. An unavailable observation
cannot authorize placement adjustment. Site observation also keeps the
independent occupancy probe available when a PBS query fails.
This is an observation edge case, not evidence that the scientific command
failed. If transport to the file owner is unavailable, report that control
failure and inspect the same originals after access returns; the fallback does
not promise remote-file access during a connection outage.
Each native query and occupancy probe owns its timeout. Remote file transport
does not impose the same deadline again on their aggregate operation; that would
discard the fallback reply and longer multi-query observations. Operator SSH
connection/liveness settings bound unavailable transport independently.
The remote file-control boundary likewise retains bounded native startup or
transport refusals without exposing the control argv. `research_pause` belongs
to the calling host: saving its reason and next review time does not contact
the remote file owner or PBS, and therefore remains available during an outage.
That handoff neither accepts scientific results nor changes an existing job.
An optional pause `review_jobs` list selects original execution names for
earlier result attention. The existing research caller pulls a read-only
`job(names=[...], details=False)` batch through this same owner. It authorizes
only the selected originals and reuses C's request and observation readers;
other workspaces and unselected jobs are not inspected. This disposable
background pull has a caller-owned short deadline, separate from ordinary
file operations and their native query limits. Failure preserves the originals
and the scientific review deadline; it is not command failure. The
[caller contract](../../../docs/INSTALL_AND_OPERATE.md) owns the attention
schedule and same-context continuation, not PBS. No callback or persistent
remote connection is required.
Only selected execution facts and scientific log tails enter the tool result;
the native scheduler comment, queued time, holds, resources (including `select`)
and execution evidence are included so persistent waiting can be diagnosed.
`submitted_destination` describes the original request; `destination` comes
from the native selection or actual execution observation and is unknown when
neither is available. Profiles and scheduler identities are not needed by
the research tools. Native site observations are private operational context;
do not copy their host identities or unrelated job records into scientific
reports or public handoffs.

Hosted destinations come from the same `pbs.destinations` profile used by
direct callers. The legacy outer `pbs_destinations` spelling is translated once
into that common profile; declaring the same name in both locations is refused.
The legacy free-text `pbs_observer` does not qualify new submissions. Migrate
active callers to the common structured observation settings before submitting
new work; original queries remain available.

`research_site()` lists grants, with no preferred destination.
`research_site(destination=...)` projects the common native and compute-origin
observations. It retains queue/server defaults, individual vnodes, indirect
resources and independent physical facts when native queries fail. A diagnostic
is dated evidence; `run` always makes its own fresh placement observation.
The host owns file grants and confinement, and supplies the command's eligible
names. It has no separate availability decision, reservation cache or job registry.

The operator qualifies shared paths, exact inputs, runtime and confinement on
each destination. A follow-up needing node-local states must restrict eligibility
to their owner unless availability elsewhere is established. Selection cannot
copy or relocate scientific data. Qualified `whole_host_memory_bytes` on each
destination reserves the site's shared consumable for `exclusive` commands;
`memory_reservation_bytes` cannot inflate a new shared command. Its retained
meaning still applies to accepted originals. Demand and reservation remain
separate in the original request and cost interpretation.

Persistent queueing calls for diagnosis, not only longer review intervals.
Research distinguishes temporary contention from incompatible queue/vnode
configuration, then chooses an eligible, actually idle authorized destination
or identifies the missing observation. Use
`research_job(name=original, destination=selected)` to adjust an unstarted queued
job. C calls native `qalter -l select=...` for the same PBS ID, changing only its
host and preserving all other requested resources. Do not stop the job first
or submit a replacement. The original request, command and host authorization
stay intact; PBS owns the effective selection. A lost reply is resolved by
inspecting that original job. An already-applied adjustment is an observation.
Before any move, the unchanged native allocation must cover the target minimum
retained in the original placement intent, including shared commands. Reducing
the current profile minimum cannot erase that requirement; an insufficient
allocation is refused without resizing or rewriting the original job. Legacy
requests without that intent still have to cover the current qualified target
reservation.
Queue and server checks use the original job's observed native attributes,
including its current server after routing, rather than current submission
defaults. Missing queue/server evidence refuses the adjustment. The shared
profile is unchanged; the native edit still changes only the host operand.
When native PBS refuses the adjustment, the result includes its bounded
`adjustment_error` and the observed original job status. A transport failure is
instead uncertain; it cannot establish whether the adjustment was applied.

The direct API is `pbs.retarget(cluster, job_directory, destination=name)`.
The same fresh native/physical checks apply before an actual queued-host change;
a refusal preserves the original and returns `adjustment_error`. An already
applied change returns its original observation without probing again. Submission
must already have authorized the destination through `compute_hosts`; the file
host supplies its operator-granted destinations automatically. An older
single-host command cannot silently acquire new launch permissions.
Pending deletion, unknown submission and prior native or wrapper execution
evidence prevent a placement change. PBS rejects an edit if execution starts
after the preliminary observation. Running, completed or failed scientific
work requires inspection of its actual outputs before deciding new work; it
does not use a queued-placement recovery route. C owns no replacement registry,
automatic retry, data migration, scientific decision or second scheduler.

Qualify placement adjustment through native queued/held jobs before deployment,
including reply loss, start races, retained job identity, correct destination,
and unchanged command/output ownership. Sites may refuse changes; retain the
original job and report that native failure rather than submitting another one.

Linux file execution requires a site-qualified `bubblewrap` command (default
`bwrap`, overridable in private grants). Configuration intake resolves a relative
path or PATH-selected name to its absolute physical location before changing
directories. The selected launcher must be outside the writable workspace.
Saved grants preserve that location or its explicit absence; execution never
searches again from the research directory. An unavailable launcher prevents
new execution, not existing-file, report or job inspection. It mounts selected originals and
runtimes read-only, the scientific workspace writable, and uses private process
and network namespaces with an explicit environment. Granted child runtimes
stay inside that confinement. There is no unconfined fallback. The existing
macOS Seatbelt path retains its own qualification. Files and reports remain
readable independently of a retired execution/runtime installation.

C supplies library thread variables when it starts a command. The Linux host
forwards those named values into the cleared sandbox environment at that time;
it does not encode the requested thread count into the stored command identity.
A waiting local-pool job can therefore correct its requirements through the
existing local interface. Submitted PBS requests retain the immutable reuse
rule above. Neither backend inherits arbitrary controller environment variables
into the Linux sandbox.

`pbs.submit(...)` alone compares a repeated named request with its retained
command, environment, requirements and launch authorization. Matching requests
return the original directory; changed requests are refused without modifying
it. The host maintains no second comparison or PBS-field/default registry.
Each backend owns its request semantics. Linux confinement forwards the thread
settings of the selected backend and does not import the unselected backend.

This host increment does not establish site isolation or autonomous remote
scientific qualification. Before use, qualify shared paths and confinement on
the actual allocation and apply the placement/observation requirements above.
Theory and numerical owners supply separate runtime grants and receiving tasks;
a successful local scheduler fixture or login-side sandbox probe is not a
complete-category or numerical remote receiving test. Issue #247 is closed at
its received hosted-capability scope; it does not qualify every deployment.
Issues #346/#246 retain per-command placement, actual physical assignments and
site qualification. Optional whole-host exclusivity in #251 is a deferred capability,
not a prerequisite for every numerical deployment; qualify the selected site's
actual reservation and isolation behavior. Local use requires no PBS profile,
SSH access or bubblewrap installation on macOS.

</details>

<details>
<summary><strong>Check walltime, completion and qualification</strong></summary>

## Walltime, completion and release

PBS walltime is an enforceable external execution limit, distinct from a research
review interval or cost forecast. Select a generous duration from the operation's
known behavior and site policy. Neither a forecast nor agent review should be
converted into a short hidden deadline. The adapter requires an explicit request
or private site default and does not silently clip it to a site's maximum.
Hosted `research_run` accepts the same optional `walltime_seconds` as direct
`submit`; omission uses the operator profile. Repeat the chosen duration when
re-entering that command. A different duration is a changed request, not an
instruction to alter or replace the original job. The local executor rejects
this PBS-only option because it does not enforce a walltime limit. Selecting a
duration does not change the configured queue or qualify a different queue.
Queue/server limits and site hooks can still affect acceptance or effective
resources. Read the accepted `resources.walltime` in `inspect` and compare it
with `request.walltime_seconds`; the latter remains the original request.

PBS does not wait until that duration to release a normally finished job.
Programs must stay in the foreground and wait for their compute children.
`inspect` distinguishes command completion (`command_exit`) from native PBS
cleanup (`status="exiting"`); final release follows native PBS lifecycle.
Check long or quiet jobs and their numerical logs at appropriate intervals.
If more time is scientifically warranted, an explicit
`set_walltime(cluster, job, seconds)` calls native `qalter`, subject to site
permission, and returns the effective inspection. There is no automatic timer,
extension loop, checkpoint policy or scientific stopping decision in C.
Some sites forbid a normal user from increasing a running job's walltime. Such
a refusal leaves that computation alone; do not rely on late extension as the
ordinary plan. Choose sufficient time before submission and review its progress.

Missing job history or a missing receipt is not a successful calculation. A lost
node, forced termination or failed scheduler query remains unknown/failed at its
actual scope. Available native accounting is reported without manufacturing
missing RSS/cost observations. Raw inspection records and paths are private;
publish only reviewed, sanitized scientific and execution observations.

Native semantics are documented in
[qsub](https://github.com/openpbs/openpbs/blob/master/doc/man1/qsub.1B),
[qstat](https://github.com/openpbs/openpbs/blob/master/doc/man1/qstat.1B) and
[PBS resources](https://github.com/openpbs/openpbs/blob/master/doc/man1/pbs_resources.7B).

## Qualification, 2026-10-08

Twenty-four portable PBS controls and all 47 existing local-command controls pass.
The PBS fixtures execute the generated foreground shell script; they also cover
reconnection, lost submission acknowledgements, explicit resources/threading,
failed commands, cancellation, missing history, native cleanup and refused
walltime changes. They do not emulate scheduler enforcement.
The existing privacy scanner also passes 26 self-test controls, the affected
working-file scan and a cold current-HEAD history scan under the expanded rules.

Real PBS receiving separately exercised normal completion, a nonzero exit and
explicit cancellation. A fresh client recovered all three outcomes; native node
inspection confirmed that none retained a compute allocation. The generous
walltime request was accepted without forcing the short commands to remain
allocated. The receiving site disables completed-job history and refuses user
extensions of running jobs, which validates the receipt fallback and the need
to choose sufficient walltime at submission.

The same receiving exposed delayed resource release during native log copy-back.
Using the shared command log and native keep-files option above removed that
unnecessary transfer; the short keep-files control had already left the queue
at its first post-completion inspection. Site-specific configuration and raw
probe records remain in private work storage. This qualifies command execution
and release, not an installed remote ED/DMRG runtime or scientific equivalence
with local calculations. Those require a separate runtime and numerical control
before moving a scientific workload.

Follow-up mount inspection on a real allocated node confirmed a network shared
filesystem and a separate local home filesystem. This observation qualifies the
selected site's workspace choice, not a universal assumption about cluster
homes. A disposable 256 KiB control then staged an input, repeatedly accessed a
file only in the node-local workspace, retained one selected copy on shared
storage, verified its bytes from the submission host, and removed its temporary
workspace. This tests placement, handoff and cleanup, not numerical-state
correctness or storage throughput. Raw paths and infrastructure details remain
private.

The [theory-consumer qualification](../../../docs/reports/shared-pbs-theory-qualification-2026-10-08.md)
runs five actual scalar exact-verifier controls: positive NF and parent-dependent
NFR, pentagon and hexagon counterexamples, and an unresolved missing-runtime
case. Original records exactly match local baselines and reopen independently
of the producing computation. Separate placement controls observe distinct
remote theory/numerical hosts and exclude login. This does not qualify remote
Julia/matrix verification or an ED/DMRG runtime.

## Queued-placement qualification, 2026-10-16

The research-agent recovery control for [#322](https://github.com/TanTsiChen/autoTQFT/issues/322)
uses the production file tools and ordinary host instructions, a controlled PBS
queue-label mismatch, and an actual confined file-processing command. A real
agent inspected the original job, both authorized destinations, supplied load
observations and original inputs; adjusted that same queued job; inspected its
output; and delivered the result. Independent receiving verified the output
bytes. There was one submission, one adjustment, no deletion and one execution.
The task supplied no recovery recipe or expected scientific answer. This is a
controlled agent qualification, not an independent audit of a production site's
occupancy or proof of universal autonomous cluster management.

A separate native-site control used the public C submission, adjustment and
inspection APIs. A test-side native hold made the queued transition reproducible.
After an accepted adjustment with a deliberately lost client reply, reconnection
preserved the original PBS ID, command, resources and host authorization. The
original command ran once at the adjusted destination; changing its placement
after execution began was refused. No existing scientific job was changed.

The expanded 166-test Python host/continuation/file/PBS selection and the final
73-test file/PBS selection passed, as did TypeScript compilation and 16 native
DSH controls. Eighty-five file/PBS controls also passed on a Linux compute
allocation with the qualified confinement runtime. Adverse controls include
simultaneous adjustments, native startup races and refusals, unknown submission,
prior execution without wrapper receipts, pending deletion, unavailable inputs,
fixed launch permissions, inherited server defaults, server-qualified queues
and owner-local occupancy wrappers with remote PBS transport. This qualifies
queued-job recovery, not live migration, numerical convergence or a new ED/DMRG
campaign. Private raw observations remain outside the repository.

Updated-head receiving additionally reproduced a nested-deadline failure: the
remote file caller stopped at 30 seconds before the native PBS query's own
timeout handler could return retained command evidence or run the occupancy
probe. Removing that duplicate aggregate deadline preserves the existing
per-query limits and operator-owned transport liveness. Actual-duration JSON
subprocess controls now receive the original completed-command receipt and
output after a stalled query, receive an independent occupancy observation after
the same failure, and complete three successful queries whose combined duration
exceeds 30 seconds. All 112 file/PBS/remote-owner controls pass. These controlled
observations add no live-site or numerical scientific qualification.

</details>
