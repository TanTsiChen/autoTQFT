# Shared command execution

Use `autotqft.execution` to submit, observe and recover commands shared by
theory, lattice and numerical research. A scientific caller chooses the
calculation, supplies its environment and resource requirements, then
interprets the output. Jobs sharing a local allocation use its configured
resource pool.

**On this page**

- [CPU and thread semantics](#cpu-and-thread-semantics)
- [Command interface](#command-interface)

- For local tests, follow [test execution](../../../docs/guides/testing.md#choosing-test-execution).
- For larger studies, plan [numerical resources](../numerical/resource-requirements.md)
  and [long-running work](../../../docs/guides/execution.md#heavy-computations).
- For a cluster deployment, check the [PBS instructions](PBS.md) and
  the visibility of the submitted files from the compute host.
- For an interrupted run, identify the [resume boundary](../../../docs/guides/execution/resources.md#minimal-resume-boundary)
  before restarting. A completed command can still have an unresolved
  scientific result.

Operator configuration assigns theory and numerical computation to different
physical hosts on remote machines, including clusters. Deployment owners check
those assignments; loading a profile does not validate cross-role separation.
This separation does not apply to the local development machine: local tasks
may coexist within its shared authorized resource allocation. The two uses
share this implementation.

The caller selects the executor explicitly using the
[test execution boundary](../../../docs/guides/testing.md#choosing-test-execution)
and the command's authorized resources. Known-light numerical regression tests
may run locally; a numerical module label does not require PBS. Loading a cluster
profile does not route work, and a failed or waiting command does not trigger
fallback to another executor. PBS owns scheduling at the remote destination;
the local occupancy pool is not layered over it. Ordinary local tests need no
new submission wrapper.
An idle-host probe informs the caller but acquires no resource. Qualified native
admission must protect concurrent submissions. Initial submission currently
selects one authorized host; native pool selection remains under #346.
PBS accounting need not include other users' processes. Once our job is running,
later arrivals do not cause automatic yielding of our authorized resources.
Compute-node SSH may require an active allocation;
see [shared-host observations and access](PBS.md#shared-host-observations-and-access).

`local` runs ordinary commands. The caller decides the scientific work, its
dependencies and whether independent submissions should run concurrently. The
runner checks declared memory/thread occupancy against the operator-configured
shared allocation; insufficient temporary capacity leaves a command waiting.
It does not choose scientific work, prioritize experiments or enlarge resources.
Callers sharing an allocation use the same pool directory; another directory
does not provide another allocation of the same physical memory.

Memory estimation belongs to the scientific operation, outside C. Submit one
complete command requirement, already including its process/allocator allowance.
C uses exactly those bytes for occupancy; it does not inspect H, symmetry,
state counts or bond dimensions, call an estimator, add a second margin, or
shrink the requirement from observed RSS. A workspace-only helper result needs
its caller's resident inputs and process overhead before submission. If a
script combines operations, its caller accounts for their actual overlapping
data and the largest sequential workspace, rather than summing separately
padded operation totals. Only work actually included in that command counts.
Later solve/refinement/measurement commands obtain their own requirements.

## CPU and thread semantics

The convenience argument `threads=N` declares N CPU slots and sets the supported
numerical thread environment variables before command startup. Distinguish:

| Quantity | Meaning |
| --- | --- |
| Declared CPU slots | What the local pool accounts for or PBS is asked to allocate; not a measured thread count or physical-core assignment. |
| Library thread setting | Configuration of each applicable runtime, such as `MKL_NUM_THREADS` for MKL or `OPENBLAS_NUM_THREADS` for OpenBLAS; multiple copies need not share one pool. |
| Enforced CPU limit | An OS/scheduler restriction, if configured; neither environment variables nor a PBS resource request prove it exists. The local runner adds no CPU quota. |
| Observed CPU use | CPU time over elapsed time for the same measured scope; includes busy waiting. Live thread counts also include sleeping workers. Neither is useful-work speedup. |

The selected command's interpreter and installed libraries determine its
backend. The person or agent preparing that environment owns
[platform selection and native-runtime qualification](../../../docs/guides/environments/numerics.md#numerical-environment-setup).
C sets per-job thread variables; it neither selects nor qualifies the backend.
This includes `NUMBA_NUM_THREADS` for compiled matrix-free Hamiltonian actions;
BLAS/OpenMP variables alone do not set Numba's pool size. Configure it before
the child imports Numba, just like the other numerical runtimes.
Remote submission does not inherit the controller's math library. ED/DMRG APIs
and double-precision requirements stay the same across qualified platforms.

Independent/nested pools may exceed the declared CPU occupation. Review their
actual runtime behavior and, when needed, native scheduler enforcement. Use a
fixed numerical workload to assess changes; an unmatched sweep-time change or
a high CPU percentage does not justify a permanent single-thread default.

## Command interface

The small public surface is:

- `configure(directory, memory_bytes=..., threads=...)`: operator/runtime setup
  from the authorized host allocation. It is not a research-agent planning step.
- `submit(directory, name, command, cwd=..., memory_bytes=..., threads=..., env=...)`:
  one named argument-list command. Returns an ordinary job directory.
- `request(directory, name)`: read an original request under submission's
  publication lock. Only a genuinely absent directory returns `None`;
  incomplete or unreadable originals remain errors. This does not reserve a name.
- `inspect(job, include_pool=True)`: status, request, current allocation/occupancy,
  log path and available execution costs, with driver liveness and this job's
  resource hold. `include_pool=False` omits aggregate allocation/occupancy reads
  so original-result attention does not depend on other jobs' readable records.
  Omission establishes no spare capacity and does not change admission checks.
  Retained command arguments must satisfy the same validation as submission;
  inspection rejects invalid arguments without rewriting the original.
- `stop(job, force=False)`: request explicit process-group termination and return
  its current inspection. A request is not confirmation that the process exited.

<details>
<summary><strong>Inspect memory, CPU coverage and costs</strong></summary>

Both local and PBS inspections include an execution-owned `cost` observation.
`autotqft.execution.usage(observations)` summarizes those original jobs, retaining
unknown and unfinished entries in `incomplete_jobs`. The file host selects its
authorized workspace jobs and exposes this result; it does not reinterpret
native states, timing precedence or CPU coverage. Repeated observations replace
the same evidence, rather than accumulating another charge ledger. Direct PBS
callers can use `pbs.inspect_many(cluster, directories)` for a complete batched
observation without serial per-job control requests. Both PBS inspection calls
accept `include_output=False` to omit log reads while preserving status, cost
and the supplied denominator. The file host's `usage()` uses this path; job
inspection still supplies bounded output. Malformed records are isolated per
original, including valid JSON with unusable field shapes.

Whole-command CPU coverage is not established by either backend's raw counters.
`executor_cpu_seconds` preserves local OS waited-child accounting;
`scheduler_cpu_seconds` preserves native PBS accounting. In particular, a Linux
confined command can finish with substantial payload CPU use while its outer
launcher contributes almost none to these counters. `measured_cpu_seconds`
therefore remains unknown, with the limitation in `cpu_measurement_scope`.
Local `usage` retains its original user/system CPU fields and `max_rss_bytes`;
the latter is a child high-water mark, not concurrent process-tree peak memory.
Complete elapsed/CPU-slot observations do not qualify either payload measure.
This interpretation also applies when rereading completed originals; it changes
neither their retained bytes nor command execution, confinement or lifetime.

New Linux commands also retain optional `process-usage.json` observations.
The existing execution owner follows the foreground command and observed
descendants using procfs, including children created by threads and observed
children that later change parent/session. `sampled_cpu_seconds` sums each
process's own observed CPU counter once; it is a lower bound that can miss
short-lived work. `sampled_peak_rss_bytes` is the largest RSS sum in one sweep,
not the sum of individual historical maxima. Sweeps are non-atomic, shared
pages count in each process, and between-sample peaks can be missed. Neither
field replaces `measured_cpu_seconds` or establishes an exact memory peak.
The attached `process_observation` reports interval, largest sweep duration,
observed process count and read errors. Unavailable/too-short observations stay
unknown, not complete zero. The observer excludes itself and unrelated work;
its own small execution cost is outside these payload samples. Missing or
malformed telemetry does not invalidate a healthy original execution record.
No site changes, new service, scientific resource limits or stopping policy
are involved. Use these observations alongside declared requirements and
scientific progress; cold runtime preparation is part of the command being
observed, not a reusable warm-call allocation default.

Costs inform checkpoint decisions alongside scientific evidence. Research owns
whether a further computation can resolve an important uncertainty and whether
to continue, change method or subject, or deliver a scoped assessment. Explicit
operator allowances remain constraints; smaller budgets or command completion
are not scientific objectives or evidence of physical identification.

</details>

<details>
<summary><strong>Repeat submissions and check resource use</strong></summary>

Repeating the same named submission returns the existing job. Reconnection uses
`inspect`; it does not solve again. A waiting command can correct its resource
estimate through the same submission without changing the command or environment.
Changed science is a new named command. Finished jobs release their occupation.
A numerical method's partial return can still be a successful process exit;
the agent reads the numerical diagnostics to interpret it.

Only submit commands that are ready to execute. If B needs A's output or a
decision about it, the caller submits B after that prerequisite; submission
order is not a dependency or priority declaration. An explicitly submitted
independent command may run while another waits. An unstarted request occupies
no resources and does not prevent analysis of existing scientific data. If
research changes which work should run next, withdraw the superseded waiting
command explicitly rather than leaving it eligible to start later.

`occupied_resources` means other commands currently hold the required capacity.
`request_exceeds_allocation` needs review of the estimate or authorized allocation;
waiting for this pool to become idle cannot fix it. Neither status establishes
physical infeasibility. The host/agent reviews the actual cause and available
numerical evidence instead of merely lengthening a polling interval. C does not
weaken numerical settings, override authorization or choose another method.
Once that cause and the next action are recorded, a research invocation can
return with work pending. Resource observation does not require an active LLM
turn; the host/operator arranges a later review. Resuming that review inspects
existing jobs before any submission. This adds no automatic retry or decision
layer to C, and a resource wait is not a completed scientific assessment.

Completed commands retain elapsed time, CPU time and the operating system's
child RSS high-water mark in their small job record. Inspection after reconnect
reads that same record without loading scientific states.
For a single-process numerical command this supplies a useful measured peak;
it is not a simultaneous sum for commands running several child processes.
An unstarted command has no invented zero-cost observation. Costs inform a
reviewed estimate for a comparable operation; C never automatically shrinks a
reservation from low current RSS. Retain needed cost observations alongside
research notes before deleting an operational job directory.

</details>

<details>
<summary><strong>Job isolation and recovery</strong></summary>

Each job runs in an independent POSIX session, inheriting the submitting
process's environment without saving a copy of that environment. Explicit
`env` overrides apply to the command; numerical thread variables then follow
its allocation before numerical imports. Apply these settings only at final
exec: the controller's Python runtime starts the driver and command bootstrap,
while the selected program owns its Python home, module path and startup hooks.
The original `LC_CTYPE` presence/value crosses control-process startup without
exporting Python's coerced locale. This transient value is not a saved copy of
the ambient environment. The command must remain in the
foreground, wait for its compute children and keep them in its process group.
Deliberately detached services or remote workers need their own execution backend.

On a qualified Linux installation, `configure(..., bubblewrap="bwrap")` selects
PID-namespace ownership for new commands. The executable is resolved at
configuration, outside the command's working-directory change; a missing or
unusable selection never authorizes a group-only or unconfined retry. This
selection is retained when only allocation sizes are reconfigured. Existing
originals keep their recorded execution choice and are never migrated or
restarted by configuration. A new pool without this selection retains the
cooperative process-group contract above; that contract does not enforce
ownership of descendants which create a different group or session.

The Linux owner is a registered namespace init. Its host-visible identity and
namespace are published before the payload gate is released, and occupation
includes that identity even after driver/launcher loss. Necessary native
children can create groups or sessions inside it. A gentle stop signals the
owned namespace's processes and retains occupation while computation survives;
a force stop kills its init, which terminates the remaining namespace processes.
An early foreground return with surviving children remains interrupted and
charged. The original command's native return status is recorded separately
from the owner: ordinary exit 137 is not relabelled as SIGKILL, and an unavailable
command status is not reconstructed from the launcher's shell encoding.
This is a command-lifetime boundary, not a file/network grant, an OS resource
quota or ownership of work delegated to an external service. Files/PBS consumers
retain their own confinement and actual backend qualification. It does not
qualify arbitrary macOS descendants or a site's PBS termination semantics.

In cooperative mode, a detached driver owns the job's process group and runtime state. Its identity
is registered before a scientific child can start. The exec bootstrap inherits
that group and checks cancellation/driver loss immediately before native exec;
it takes no pool lock and writes no job state. No inherited lease or second
command-group registration is needed. Group ownership also preserves occupation
when a program closes inherited descriptors or its leader dies before its
compute children. An interrupted driver is reported as `interrupted`,
even if computation is still running. `resources_held` refers to this job;
`occupied` is the whole pool. A waiting job holds no numerical allocation.
Explicit stopping still reaches the recorded group after driver loss. Signals
are checked against process identity, including PID reuse. A force request cannot
be downgraded by a later gentle request; signal errors remain visible. A gentle
stop leaves the driver to collect the actual exit. A forced stop also ends the
driver, so a paused driver cannot strand the allocation. `stop_requested` records
intent separately from observed execution status. An interrupted/still-running
group keeps its resource hold; once it exits, an unfinished cancelled job reports
`stopped`. Unavailable exit codes and costs remain absent. Inspect again to
confirm release.
Lost exit status is not reconstructed as success or
invented cost data. A parent's exit with surviving compute children is likewise
reported as interrupted and remains controllable and charged.
If the final process observation fails, C retains any already observed native
exit status, usage and earlier execution error, records a separate
`finalization_error`, and reports `interrupted`. These retained facts do not
establish resource release or complete cost coverage; later inspection and
admission still require the ordinary liveness checks.

The pool lock serializes allocation changes, submissions and admission. Inspection
and stop do not acquire it or rewrite running state, so a suspended lock owner
cannot prevent its own cancellation. Inspection reads atomic records and current
liveness; it is an observation, not a transactional admission decision. Normally
the recorded driver's liveness answers occupation directly; a configured Linux
namespace owner is also checked by its registered process identity. At foreground exit
or after driver loss, C checks OS group membership using PID, group and process
status only. Zombies count as exited, while surviving computation remains
charged. These liveness checks add no process-tree watcher, RSS sampler or scheduling service.

A host restart or interrupted driver needs inspection before an explicit
replacement; C does not automatically retry science. Repeated submissions do
not revive stopped/interrupted work. The host/agent revisits logs, including
quiet and waiting work. `driver_log` identifies execution-side startup failures;
`log` is the command's output. Routine inspection reads no scientific payload.
There is no wall-time kill, phase manager, dependency graph or scientific result
collection. No affinity/chip-specific scheduling is added.

Scientific input/output paths belong to the command. Keep scientific outputs
outside the operational job directory. C neither copies nor hashes those data
and does not freeze source. Use suitable immutable source for long
runs under the repository execution policy. Completed scientific files remain
usable after their producing job directory is removed. Small reads and analysis
can run directly without C. Focused qualification includes actual ED and native
DMRG solve/continuation/measurement compositions. These controls do not establish
general autonomous agent/host integration or release acceptance.

Running jobs keep their producing execution implementation. Do not switch a
live pool created by the earlier two-group/lease runner to this implementation;
finish or explicitly stop those jobs through their original source, then use a
fresh pool. Scientific files need no conversion or operational job directory.

</details>
