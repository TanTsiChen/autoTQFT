# Local command execution

`local` runs ordinary commands. The caller decides the scientific work, its
dependencies and whether independent submissions should run concurrently. The
runner checks declared memory/thread occupancy against the operator-configured
shared allocation; insufficient temporary capacity leaves a command waiting.
It does not choose scientific work, prioritize experiments or enlarge resources.
Callers sharing an allocation use the same pool directory; another directory
does not provide another allocation of the same physical memory.

The small public surface is:

- `configure(directory, memory_bytes=..., threads=...)`: operator/runtime setup
  from the authorized host allocation. It is not a research-agent planning step.
- `submit(directory, name, command, cwd=..., memory_bytes=..., threads=..., env=...)`:
  one named argument-list command. Returns an ordinary job directory.
- `inspect(job)`: status, request, current allocation/occupancy, log path and
  available execution costs, with driver liveness and this job's resource hold.
- `stop(job, force=False)`: request explicit process-group termination and return
  its current inspection. A request is not confirmation that the process exited.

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

Completed commands retain elapsed time, CPU time and the operating system's
child RSS high-water mark in their small job record. Inspection after reconnect
reads that same record without loading scientific states.
For a single-process numerical command this supplies a useful measured peak;
it is not a simultaneous sum for commands running several child processes.
An unstarted command has no invented zero-cost observation. Costs inform a
reviewed estimate for a comparable operation; C never automatically shrinks a
reservation from low current RSS. Retain needed cost observations alongside
research notes before deleting an operational job directory.

Each job runs in an independent POSIX session, inheriting the submitting
process's environment without saving a copy of that environment. Explicit
`env` overrides apply to the command; numerical thread variables then follow
its allocation before numerical imports. These settings and declared CPU
occupation are distinct from an enforced process-wide CPU limit. Small native
kernels can remain serial; CPU time and thread counts alone do not establish
useful parallel speedup. The command must remain in the
foreground, wait for its compute children and keep them in its process group.
Deliberately detached services or remote workers need their own execution backend.

One detached driver owns the job's process group and runtime state. Its identity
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

The pool lock serializes allocation changes, submissions and admission. Inspection
and stop do not acquire it or rewrite running state, so a suspended lock owner
cannot prevent its own cancellation. Inspection reads atomic records and current
liveness; it is an observation, not a transactional admission decision. Normally
the recorded driver's liveness answers occupation directly. At foreground exit
or after driver loss, C checks OS group membership using PID, group and process
status only. Zombies count as exited, while surviving computation remains
charged. This adds no process-tree watcher, RSS sampler or scheduling service.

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
can run directly without C. This replacement has focused execution qualification;
autonomous agent/host integration and release acceptance remain separate.

Running jobs keep their producing execution implementation. Do not switch a
live pool created by the earlier two-group/lease runner to this implementation;
finish or explicitly stop those jobs through their original source, then use a
fresh pool. Scientific files need no conversion or operational job directory.
