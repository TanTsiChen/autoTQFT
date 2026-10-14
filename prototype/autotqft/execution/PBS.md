# PBS command execution

This optional backend submits ordinary single-node foreground commands through
OpenPBS/PBS Professional. PBS owns queueing, placement and release. Research
chooses computations, resource requirements and concurrency. The adapter does
not import numerical methods, interpret scientific results, reserve future
experiments, copy scientific data or implement a second scheduler. Its interface
does not depend on a particular cluster, model or agent host. Multi-node MPI
solves and Torque compatibility are not qualified by this backend.

The same interface serves theory and numerical work. A caller can submit an
existing exact pentagon/hexagon verifier or an ED/DMRG command with its own
qualified environment and resource estimate. Mathematical runtime adapters,
proof formats and numerical state formats remain with their scientific owners.
Read a retained scientific result to determine its meaning; neither a PBS exit
code nor a log line substitutes for that result. Explicit runtime settings such
as Julia threads or worker counts belong to the command and must fit its CPU
request; BLAS environment settings alone do not configure every runtime.

Local execution remains the default. Loading or merely having a private cluster
profile does not route calculations to PBS. The research caller explicitly
selects an authorized cluster and submits there; no local resource shortage,
failure or resource estimate triggers an automatic remote fallback.

## Private site configuration

Use one operator-owned JSON file with a `clusters` mapping. All callers can point
to that same file, including an external path shared by local worktrees. The
portable format is illustrated in
[clusters.example.json](../../../.autotqft/clusters.example.json).
A workspace-local instance is `.autotqft/clusters.local.json`; it is ignored and
must never be committed, including by force. Restrict its file permissions to
the intended operators. Keys and authentication remain in ordinary SSH setup;
the profile contains no password or private key material.

| Profile field | Meaning |
| --- | --- |
| `ssh_hops` | Ordered SSH destinations/aliases. Each subsequent SSH runs on the preceding host. Empty means execute PBS commands locally; one configured OpenSSH alias may instead own ProxyJump, ports and keys. |
| `pbs_bin` | Directory containing native PBS commands, or empty to use PATH. |
| `launcher_python` | Compute-side Python 3 for the standard-library command launcher; defaults to `python3` in the original job PATH. An explicit path selects a site-installed interpreter. It is independent of the scientific runtime. |
| `queue` | Optional native queue; omission uses the site's default. |
| `login_hosts` | Required physical login/submission hostnames, which are excluded from computation. |
| `compute_host` | Required physical hostname from PBS node resources. One destination per profile; never an SSH alias or login host. |
| `exclusive_host` | Optional boolean. `true` requests native `place=exclhost` for every command using this profile. Omission/`false` leaves sharing to site defaults; it does not force shared placement. |
| `account`, `project` | Optional native accounting/project strings. |
| `work_root` | Absolute shared directory for small operational job records and logs. This is not the numerical state workspace. |
| `walltime_seconds` | Optional operator-selected PBS walltime request. If absent, supply it for the command. No repository-wide duration is assumed. |

Site names, hops, queues, accounts, paths and actual resource allocations are
private configuration. The committed example uses only reserved synthetic
names. CI uses the existing privacy scanner to reject forced local profiles,
private IP literals, SSH destinations and identifying PBS fields in copied
configuration/logs. Its fixtures use synthetic values; diagnostics print rule
and line identifiers, not the matching value. This plaintext lint cannot prove
that an arbitrary alias or a binary archive contains no private information;
review outgoing content as required by the repository privacy policy.

## Physical host separation

Login/submission nodes only submit and inspect jobs or stage files. Scientific
programs run in PBS allocations. Theory and numerical computations have
different physical destinations, configured by the operator in this common
private file. A different queue, job directory or resource pool is insufficient.
This remote-host isolation rule does not apply to the local development
machine; local theory and numerical tasks may share its authorized allocation.

During deployment, owners check that their private theory and numerical host
assignments are disjoint, resolving physical identities across SSH aliases and
configuration files. Repeat that check when assignments change. Multiple
profiles may describe the same assigned host with different queues or command
settings; their names and grouping in a file do not establish role isolation.
`load` reads and validates only the selected profile. Its compute destination
cannot be one of its declared login hosts. Cross-session assignment is a
deployment responsibility, not a profile-loader check or a role registry in C.
Owners submit only to their assigned hosts.

Submission includes the native `select=...:host=...` constraint. Research selects
an idle authorized host before submission as described below. PBS can still
queue an accepted request if availability changes; it is never replaced with a
login or other owner's host. Before the scientific command starts, the foreground script requires a
PBS allocation and checks the actual hostname. It retains that observation for
inspection even on sites without completed-job history. Site routing changes
that violate the assignment therefore cannot silently start science elsewhere.
Hostnames use the PBS physical host identity; short and qualified forms of the
same hostname are treated alike. Keep assignments consistent across sessions;
this file is configuration, not a second scheduler or a substitute for site
access controls.

On a site that supports native whole-host exclusion, an operator can select
`exclusive_host: true` in the assigned profile. This requests the entire physical
host, including its other vnodes, without increasing the command's declared
memory or thread requirement. It is an optional mechanism, not the only way to
qualify one-job-per-host placement. A different site-qualified reservation can
use the ordinary request interface; C does not translate between policies or
invent resource estimates. Theory and numerical owners select their separate
qualified profiles and resources. Neither command text nor a numerical method
is used to infer a role or placement policy.

The original request records `exclusive_host`; inspection retains the site's
effective `Resource_List.place`. Qualify node `sharing` attributes and placement
hooks too: they can override a request. A refused exclusive request is never
retried as shared. Existing installations must update the adapter before adding
the optional field to a shared private profile. Do not change another session's
profile or site policy as part of ordinary research.

PBS request comparison treats an absent historical `exclusive_host` field as
false: no exclusive placement was requested. It neither rewrites the original
request nor infers isolation from that absence. A changed placement requirement
cannot reuse the old job; inspection still reads its original execution facts.

## Shared-host observations and access

Deployment qualifies each owner's runtime, host assignment and site behavior;
routine jobs reuse that setup. Requalify the relevant part after a setup change
or contrary observations, rather than reinstalling or repeating full scientific
environment controls for each submission. Routine reviews check the current
allocation, occupancy and command progress as needed. Profile loading performs
no host probing, package installation or scientific qualification.

Before submitting a new remote scientific job, select an actually idle,
authorized compute node. If a computation is already running there, whether
inside or outside PBS, do not submit to that node even if resources remain.
Choose another idle authorized node or wait and inspect again. This refers to
computation, not routine system services or a requirement for exactly zero load.
Unavailable host observations leave occupancy unknown; a `free` scheduler state
alone does not establish an idle host. Resolve that observation through a
site-permitted source rather than treating unknown occupancy as either idle or
physical infeasibility. This placement decision belongs to the caller, not a
new scheduling or process-classification loop in C.

Other users may start processes outside PBS at any time, including after our
allocation begins. Scheduler reservations and a `free` node status describe
PBS accounting, not guaranteed physical isolation. A pre-start observation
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
allocation there. Direct compute-node SSH is neither a submission prerequisite
nor a liveness test. Query the scheduler and available site-provided host
observations through the submission host; use shared logs for running work.
Obtain local mount, memory and process observations inside the assigned job,
or through site-permitted access during that allocation. An access refusal
alone does not establish that the node is down or the job failed. Do not bypass
the access restriction. Stage small progress observations for later inspection
and retain needed scientific outputs before the allocation ends.

## Qualify actual compute capacity

Setup qualification compares three different facts: the scheduler's configured
capacity, the selected allocation, and the operating system's effective limits.
Keep observations timestamped in private operations records. They are not new
scientific input fields or a resource-estimation subsystem in C.

1. Through the configured submission endpoint, inspect native `qstat -f -F json`
   and `pbsnodes -av -F json`. Identify all vnodes for the assigned physical host;
   record configured/assigned CPU and memory resources, jobs, state and sharing.
   The host summary from `pbsnodes -a` can combine different vnode states as
   `<various>`; it is insufficient for this check.
   `free` can coexist with a running job. Keep theory and numerical assignments
   disjoint by actual host identity, even when SSH aliases or queues differ.
2. Submit a short observation command to that assigned host. On a Linux compute
   environment, the following ordinary shell commands expose the relevant
   facts; run them inside the allocation, not merely through `Cluster.run()`
   on a login endpoint:

   ```sh
   hostname -s
   lscpu -e=CPU,CORE,SOCKET,ONLINE
   sed -n '/^Cpus_allowed_list:/p;/^Mems_allowed_list:/p' /proc/self/status
   sed -n '/^MemTotal:/p;/^MemAvailable:/p' /proc/meminfo
   cat /proc/self/cgroup
   findmnt -rn -t cgroup,cgroup2 -o TARGET,FSROOT,FSTYPE,OPTIONS
   ulimit -a
   ps -eo pcpu,rss,comm --sort=-pcpu
   ```

   Resolve the process's cgroup paths against those mounts. For cgroup v2, read
   `cpu.max`, `cpuset.cpus.effective`, `memory.max`, `memory.high` and
   `memory.current` in that group and applicable ancestors. For v1, inspect the
   corresponding CPU quota/period, cpuset and memory controller limits. Missing
   files mean unavailable observations, not unlimited resources. Distinguish
   online logical CPUs, unique online socket/core pairs, the allowed CPU set
   and any CPU quota. Physical RAM, transient available memory, a job request
   and an effective memory ceiling likewise have different meanings;
   `memory.high` is a pressure threshold, not the hard ceiling `memory.max`.
3. Reconcile discrepancies with the authorized site operator. A lower PBS
   capacity can be intentional; never increase it merely to match hardware.
   Overadvertised capacity or an ineffective requested isolation policy needs
   a site correction or a qualified restricted destination before expensive
   work. Do not silently reduce a scientific request to make it fit. An
   unresolved observation or temporary occupation is an execution condition,
   never a negative mathematical or physical result.
4. Qualify exclusivity with two harmless commands: keep one exclusive command
   running, submit a small otherwise admissible command to the same host, and
   verify that it stays queued without starting. Release the first command and
   verify the second then starts. Inspect all relevant vnodes and retain the
   actual allocation observations. This controlled conflict is a setup test,
   not permission for competing scientific submissions. It does not establish
   isolation from processes started outside PBS.

Repeat setup qualification after relevant site/runtime changes. Routine progress
review reads the existing job and selected pressure/convergence observations;
it does not repeat this entire audit or introduce an automatic cancellation loop.
Theory and numerical runtime qualification remain separate after this shared
execution check.

## Ordinary use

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
belong to this command. The adapter requests one PBS chunk with the supplied
memory rounded up to KiB and thread count; standard numerical thread variables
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
The supplied memory already includes the scientific caller's reviewed process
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
[numerical environment setup](../../../docs/INSTALL_AND_OPERATE.md#numerical-environment-setup).
Ordinary transfer tools remain sufficient;
there is no project-owned scientific archive or transfer protocol here.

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
| Scientific outputs selected for retention or reuse | Publish small results and copy selected large state archives to shared storage at meaningful handoff/checkpoint boundaries, rather than after every update or measurement. |

The numerical command prepares its workspace after PBS assigns a host, resolves
that host's home, stages needed inputs once, and directs state files and temporary
files there. Its initial `cwd` may be the shared bootstrap directory in the
example above; that does not make it the scientific output directory. The
command changes directory or passes explicit local output paths before solving.
Keep the existing numerical file formats. C continues to accept an ordinary
command and does not acquire a state-transfer, retention or placement controller.

Before an expensive job exits, retain the results and any state needed for
future measurements, continuation or independent checking. Verify a necessary
copy before retiring its original; choose recovery checkpoints according to
recomputation cost. A later PBS job may run on another node and must not assume
the same home contains the previous state. Stage the selected retained state
once for that new command. Shared storage remains available for these deliberate
transfers; it is not the working filesystem for repeated large-state I/O.

Retire disposable staging and scientifically unneeded intermediate states when
their consumers finish. On failed transfer or unresolved scientific use, retain
the original for recovery. PBS resource release and data retirement are separate:
do not keep an idle compute allocation merely to preserve files, and do not
delete the only useful state merely because a command ended.

Each submission needs a fresh name/directory. It retains the command request,
script, PBS ID, live output log and a small command-exit receipt. The receipt
is useful on sites without job history and claims only a process exit. Scientific
outputs live outside that directory and remain readable after its retirement.
Calls may use a fresh client process: reconnect by passing the same profile and
returned directory to `inspect`, not by resubmitting. If submission loses its
response, inspect the expected directory and the native queue before replacing
the command. A repeated name cannot overwrite or launch a second job.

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

## Scientific callers and host access

Theory and full-chain sessions use this same public command interface. The
controller needs its private profile and ordinary SSH access; the submitted
process needs its own qualified runtime, source and inputs. Qualification covers
the actual child processes, not just imports in the controller. Scientific
owners retain separate environment instructions, tasks and receiving evidence:
see [theory environment setup](../../../docs/INSTALL_AND_OPERATE.md#theory-environment-setup)
and [numerical environment setup](../../../docs/INSTALL_AND_OPERATE.md#numerical-environment-setup).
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
match, including the profile's selected compute host and walltime. Different
commands or requirements need a new name; inspect and explicitly stop an old
job before replacing its calculation. `job()` reads the original request and
remains available after these profile values change. PBS submission owns
creation of a fresh operational work root on the granted shared filesystem;
the preconfigured-pool requirement belongs only to local execution.
A lost control response returns `observation_unavailable`; a submitted
directory with no known PBS identity remains `submission_unknown`. Neither
authorizes another solve. An original completion receipt can recover a lost
submission identity without submitting again or modifying the receipt.
Only selected execution facts and scientific log tails enter the tool result;
raw profiles, scheduler identities and native site diagnostics remain private.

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

`pbs.same_command(...)` compares a retained request with the effective command,
environment and resource requirements without I/O. Submission and comparison
share one private request constructor; the host maintains no PBS fields or defaults.
Each backend owns its request semantics. Linux confinement forwards the thread
settings of the selected backend and does not import the unselected backend.

This host increment does not establish site isolation or autonomous remote
scientific qualification. Before use, qualify shared paths and confinement on
the actual allocation and apply the placement/observation requirements above.
Theory and numerical owners supply separate runtime grants and receiving tasks;
a successful local scheduler fixture or login-side sandbox probe is not a
complete-category or numerical remote receiving test. Issue #247 retains those
obligations. Issue #246 owns actual physical assignments and placement
qualification. Optional whole-host exclusivity in #251 is a separate capability,
not a prerequisite for every numerical deployment; qualify the selected site's
actual reservation and isolation behavior. Local use requires no PBS profile,
SSH access or bubblewrap installation on macOS.

## Walltime, completion and release

PBS walltime is an enforceable external execution limit, distinct from a research
review interval or cost forecast. Select a generous duration from the operation's
known behavior and site policy. Neither a forecast nor agent review should be
converted into a short hidden deadline. The adapter requires an explicit request
or private site default and does not silently clip it to a site's maximum.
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
The [pbsnodes manual](https://github.com/openpbs/openpbs/blob/master/doc/man8/pbsnodes.8B)
defines the distinction between host summaries and individual vnodes.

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
