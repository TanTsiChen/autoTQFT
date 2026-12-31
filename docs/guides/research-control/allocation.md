# Allocate research time

[Controlling a research session](../research-control.md) · [Documentation](../../README.md)

## Research time allocation

Select `research_host --time-allocation <operator-allocation.json>` or
`Host(..., time_allocation=allocation)` to bound admission of additional work.
Use finite nonnegative Unix timestamps, with strictly increasing deadlines:

```json
{"started_at": 2000000000, "deadline": 2000003600, "previous_deadlines": []}
```

These illustrative timestamps are not a recommended duration. Choose the window
from the next useful investigation and its solve-plus-measurement cost. Keep it
in operator configuration, separate from runtime/site grants and scientific
inputs. The host derives each role's `time_allocation` grant from this single
selection. Direct ordinary-file callers can select the same grant. Related
roles and commands share the absolute deadline; it is not multiplied by
parallelism or reset by a new invocation/output directory. No selection leaves
existing behavior unchanged. This window measures elapsed calendar time;
queue/access waiting remains distinguishable from observed computation cost.

The original caller/episode retains `time-allocation.json`. Recovery inherits
it when no new selection is supplied. `--continue-research` carries it, the
original question and blind history into the new routing output. To extend the
example, retain `started_at`, append `2000003600` to `previous_deadlines`, and
choose a later `deadline`. Supply that new selection explicitly. Dropping the
allocation, changing its start or discarding earlier deadlines is not renewal.
Invocation grants and scientific originals stay immutable; the current caller
binding records the authorized extension. Resume one controller for the original
work; this interface does not coordinate competing controllers across outputs.

At expiry the caller returns `research_allocation_expired`; `research_run`
returns `allocation_expired` for a genuinely new command. Original commands can
still be inspected or re-entered unchanged. Reading/writing evidence, final
delivery and authorized stopping remain available. An existing ordinary-file
role may resume to receive its jobs and report available evidence, with new
commands refused. Its unresolved return does not automatically launch more
inference after expiry. New comparison and proposer invocations also need an
allocation; an already committed report/decision remains readable without one.

An admitted role invocation or command may finish after the deadline. Queued
jobs retain their original identity and native limits. This is an admission
boundary, not a hard route-lifetime cutoff or a command cancellation timer.
Use scientific checkpoints and the existing stop interface for an accepted job
that no longer merits completion; numerical accuracy and physical conclusions
are not changed by time expiry. The command backend does not choose investments.

If input validation reaches the deadline before a new episode is created, the
caller retains a `research_allocation_expired` result with its selected decision,
question and blind history. Explicit renewal uses `--continue-research` because
there is no new episode to recover. Direct `Host.prepare` callers receive
`AdmissionExpired`, a `ValueError` subtype, for this specific refusal. Actual
input or retention errors remain failures even when the allocation also expires;
they must not be recast as safe admission deferrals.

For an unfinished episode use `--continue-episode` with the explicit extension.
Expiry retains the episode and stage in the caller result, including when an
invocation returns pending or a provider retry is waiting. `--continue-research`
refuses that unfinished episode; renewal does not create a replacement workspace.
A same-stage admission refusal performs no inference and retains its failure
count, first failure time and retry deadline, even when that retry is already due.
Renewing time does not renew exhausted inference retries. A successful delivery
or transition to another stage keeps its existing retry semantics.

For a completed routing boundary use `--continue-research`. If expiry interrupts
a multi-check/feedback round, receive the retained stage using its saved task,
original host and `Host.receive` before routing the resulting decision. This
partial-round recovery currently requires explicit operator receiving rather
than one-command CLI renewal. The CLI refuses to restart it as a fresh inquiry;
completed checks must not be silently repeated. Inspect retained request/result
records for the completed and remaining stages. A prepared check or feedback
stage retains its allocation even when expiry refuses its first invocation.
Receiving that saved stage without a new selection inherits the original
deadline; it requires explicit renewal to admit work. This persistence creates
only a caller container, not an invocation. Existing deliveries remain readable
after expiry, and normal one-shot launches still use fresh invocation roots.

Qualify the changed controller and remote file owner together before adoption;
an older owner may not accept the admission argument. Use synchronized host
clocks. Adopt through an explicit handoff preserving original jobs, workspaces,
question and evidence. Do not rewrite active frozen runtime files. Actual-agent
adoption and measured search benefit require separate evidence; synthetic
admission/recovery controls do not establish improved scientific throughput.

The ordinary file host exposes `research_usage` (directly, `Files.usage()`) to
observe retained jobs in its workspace. It reports declared threads times
observed running duration as CPU-slot seconds. Local executor CPU observations
retain their stated accounting scope. Native PBS `cput` is exposed separately as
`scheduler_cpu_seconds`: the tested site's session accounting can omit a confined
payload, so whole-command `measured_cpu_seconds` remains unknown until that
coverage is qualified under #246. Preserve the raw report without treating even
a nonzero value as complete payload usage or calibrating cost from it. A complete
slot-time observation does not qualify payload CPU or RSS coverage.
When a command has exited but PBS accounting is still nonterminal, valid retained
command timestamps supply its completed duration at one-second resolution.
Without those timestamps, the observed scheduler walltime remains partial even
when an exit receipt exists. Terminal PBS accounting can supply the final native
running duration. Requested walltime, queue delay and access waits are
not consumed computation. Running or missing observations make the total
partial; a retired/unavailable execution root is not zero cost. Repeated reads
replace observations for the same execution-root/job identity, never add another
charge. Retain the small observation before retiring job records if it is needed
for later calibration. This tool sets no quota, makes no scientific decision,
and is not a dependency of a scientific report or lightweight postprocessing.
PBS inventory and original records come from the execution owner, with workspace
authorization at the file host. A stale local mount cannot remove jobs from the
denominator. Unattributable requests make the inventory explicitly incomplete;
inventory failure makes usage unavailable. Per-job read errors preserve healthy
observations and known costs, and malformed native replies retain their exit
status and diagnostic. Consult the [PBS observation boundary](../../../prototype/autotqft/execution/PBS.md#scientific-callers-and-host-access)
before recovering an original command after an observation failure.
Initial allocation and explicit extension remain caller choices. Calibrate them
against scientific progress and actual costs across both testsets before
claiming a general high-throughput default; no CPU-hour default is introduced.

After inspecting an exhausted inference allowance and resolving the cause,
`--continue-episode ... --retry-inference` explicitly renews that allowance.
It does not bypass a pending wait. This policy belongs to the project file-host
caller; it does not change an external Codex native goal's lifecycle or qualify
automatic recovery of a stalled native goal (issue #233).
The predecessor `research_loop` CLI now only inspects retained steps and
continues comparison/feedback after a whole frozen numerical result. It cannot
prepare or launch new Study research. Original records retain their declared
support and readers; no physical condition is dropped to enter an older format.

---

[Controlling a research session](../research-control.md)
