# Running and resuming large calculations

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Plan resources before starting a large calculation. Keep the software revision, inputs and state files available for independent review and continuation.

| Computing task | Topics |
| --- | --- |
| **[Run a large calculation](#heavy-computations)** | Direct and remote execution for category research |
| <a id="safe-copy-rule"></a>**[Move results safely](execution/transfer.md)** | Copy and verify the selected inputs and outputs |
| <a id="close-completed-work-without-retaining-every-working-copy"></a><a id="export-a-numerical-study-with-selected-states"></a><a id="memory-budget-and-host-safety"></a>**[Export a study](execution/export.md)** | Retain selected states and close completed work |
| <a id="memory-estimates-and-host-capacity"></a><a id="visible-process-durability"></a><a id="observability-before-launch"></a><a id="minimal-resume-boundary"></a><a id="controlled-concurrency"></a>**[Plan and monitor resources](execution/resources.md)** | Memory, progress, resumption and concurrency |

## Heavy computations

A route is known-long when prior runs reached long wall time, it enters an
opaque or unbounded algebra stage, or it covers a large exact denominator.
Roughly thirty minutes is an escalation reference, not a timeout. Inspect prior
logs and the transitive backend before launch; a renamed wrapper does not make
the same heavy stage new or cheap.

## Direct theory research execution

For an authorized external researcher, qualify the environment at the actual
command boundary, not only in the parent agent terminal. Keep the selected
interpreter, package path where needed, exact-runtime paths and thread settings
in one private shell environment file. Reuse it from the agent's existing local
launcher and mathematical commands; do not reconstruct these settings for each
experiment. Use absolute paths when changing working directories. An installed
package may need no `PYTHONPATH`. Do not export credentials into this file or
apply a controller's local paths to remote jobs.

For example, with `THEORY_ENV` naming that already-qualified local file:

```sh
. "$THEORY_ENV"
"$AUTOTQFT_PYTHON" -B path/to/selected_experiment.py
```

A detached child must source the same file **inside its command shell**; a
running tmux server need not inherit the caller's environment. Qualify a new
or changed setup with a bounded actual public mathematical call through that
child, including an adverse input, before expensive work. Missing packages or
paths are startup failures, not mathematical rejection. Do not reinstall,
requalify or hash-lock an unchanged environment for each probe. Preserve actual
experiment source and use independent output locations.

After the agent selects a bounded deterministic procedure, run its decided
stages in an ordinary program/loop. Short computations do not each need a
detached session and separate model turns for preparation, launch and readback.
New scientific choices, independent checks and unexpected failures remain
decision points; this is not a compulsory batch or research route. Known-long
work retains the existing durable execution and internal-progress rules.

Keep complete evidence in files. Return scope, result/nonresult, changed
diagnostics and precise artifact references first; read details when needed.
Avoid concatenating whole instructions, growing history and source into a
truncated tool result. Context recovery must restore current instructions,
decisions and accepted jobs without automatically dumping all prior material.
Use existing wait/control facilities for unchanged running work; distinguish
human-visible monitoring from a model invocation. Neither less output nor a
cached-token counter by itself proves improved scientific efficiency.

This is the native/direct theory caller's operating boundary, not a new
launcher, memory service or scheduler. It does not widen a confined host's
tools/grants or presume a DSH/Worker defect. Qualify those consumers separately
before changing a shared adapter. See #425/#426 for the original failures and
the still-required actual-research efficiency comparison.

## Remote execution handoff for theory research

An external theory researcher may call the mathematical tools directly and
use an authorized ordinary SSH/PBS route. A configured cluster profile does
not route its commands remotely. At startup or a receiving boundary, point
the researcher directly to the [PBS operating interface](../../prototype/autotqft/execution/PBS.md#ordinary-use)
and the current **private** deployment handoff, not merely an old campaign
directory. Notify already-running sessions at an ordinary work-unit boundary;
do not interrupt or migrate their current computations to receive instructions.

Use the existing task/launch note, without adding a manifest, launcher or
registry. Supply the selected controller and profile locator, remote scientific
source/runtime and supported scope, writable experiment location, allocation
coordination and actual access grant. Keep credentials out of the handoff and
concrete site settings out of committed/public text. Reuse suitable qualified
source and environments; controller availability does not qualify every local
constructor on a remote runtime. A different source or host needs only the
affected qualification, not an automatic full setup replay for each job.

The theory researcher chooses local versus remote execution from the scientific
command, observed cost and available authorized resources. Follow PBS's
[physical-host and occupancy rules](../../prototype/autotqft/execution/PBS.md#shared-host-observations-and-access)
and coordinate aggregate capacity across concurrent researchers. Name the
authorized alternative destinations, not only the first qualified host.
Use command-specific resource estimates for shared-host work; completion,
search, root encoding and uncertain memory do not by themselves require an
entire host. Any concrete isolation requirement is explicit and stays outside
mathematical input and acceptance predicates. Distinguish
the predicted job footprint from any larger scheduler reservation used for
site-specific admission isolation. Within a granted allocation, routine status
reads and result retrieval need no repeated approval unless the grant says
otherwise. A concrete resource/access blocker should be reported while useful
bounded research continues; remote execution is not a prerequisite for all work.

The operational chain is:

1. Select the useful command and qualified remote runtime; stage only necessary
   inputs/methods in a fresh output workspace. Set the actual remote paths,
   threads, memory and adequate PBS walltime explicitly. Do not inherit the
   controller machine's Julia/project paths or another role's solver settings.
2. Submit the foreground command once with `pbs.submit`. Retain its returned
   **job directory**, native job ID and scientific output location in the
   existing checkpoint. The scheduler owns computation independently of the
   inference/SSH connection; the submission host does not run the science.
3. Call `pbs.inspect` and `pbs.tail` on that same directory at a task-appropriate
   cadence. Check internal scientific progress and available compute-resource
   observations, not just scheduler liveness. After a lost reply or reconnect,
   inspect the original record and queue before considering resubmission.
   Unavailable observation is not a failed computation or mathematical rejection.
4. Separate command exit, scheduler release and scientific result. Transfer the
   selected outputs using ordinary file-transfer tools; for retained categories,
   use the qualified `autotqft.evidence.category reopen` reader on the original
   proof. Neither exit zero nor a log's success line proves category validity or
   novelty. Preserve necessary results/source before retiring disposable staging;
   do not duplicate a whole campaign or retain an idle allocation for its files.

These instructions do not grant a confined DSH host ordinary shell/network
access. Use that host's actually exposed tools and grants, or report its missing
capability to the shared-host owner; do not bypass confinement. See the
[host access boundary](../../prototype/autotqft/execution/PBS.md#scientific-callers-and-host-access).
Conversely, an already-authorized external SSH/PBS researcher need not wait for
a different host's adapter. Mathematical tools and proof readers stay independent
of PBS/SSH/DSH. No new scheduler, remote fallback or recovery supervisor is added.

For receiving, distinguish instructions delivered, actually read, successful
read-only access, and actual submitted science with result readback. Do not claim
the latter from a documentation change or submit redundant test jobs for every
researcher. Use the next justified scientific command to assess real uptake.
