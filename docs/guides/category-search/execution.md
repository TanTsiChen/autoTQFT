# Run the calculation

[Agentic category research](../category-search.md) · [Documentation](../../README.md)

## Execution permissions and resources

The launch owner may set `AUTOTQFT_METHOD_EXECUTION` to JSON with required
`backends` (a nonempty subset of `["python","julia"]`), `seconds`,
`memory_bytes` and `output_bytes` (positive integers). For example:

```sh
export AUTOTQFT_METHOD_EXECUTION='{"backends":["python","julia"],"seconds":180,"memory_bytes":4294967296,"output_bytes":8388608}'
```

Set it **before** the launcher. These example 3-minute/4-GiB/8-MiB limits
are per method execution, not host limits or a recommended allocation for every
matrix problem. Omission keeps Python-only 60 seconds/2 GiB/1 MiB;
each call's `seconds` defaults to `min(30, grant)`, and cannot raise the grant.
Runtime probing, preparation and confined execution share this wall budget;
an exhausted budget cannot start generated code. Process cleanup may take a
small additional time. Missing or malformed runtime observations are execution
nonresults, not category rejections.
For a `resource_stop`, read `reason` and the recorded execution: they distinguish
observed wall, sampled RSS/temporary storage, output allowance and CPU/file-size
signal stops. Signal diagnostics name the configured allowance, not a measured
proof of exhaustion. An unexplained `SIGKILL` is not evidence of an out-of-memory
condition. Missing historical causes stay unknown; reading them does not rerun
or rewrite the experiment.
Optional `max_literal_degree` and `max_literal_bits` default to 64 and 256.
A complete degree-128/393-bit output needs at least those larger literal
limits and enough output space for its full spec and auxiliary inputs.
Use `describe.execution_grant` and `describe.limits` before execution.
Category statements separately declare `max_rank`; there is no hidden
rank-16 ceiling. None of these operational bounds is a mathematical limit.

These grants apply only to category method research, not exact verification
or lattice/numerical execution. Julia additionally needs the configured
`JULIA_BIN`, `JULIA_VERIFY_PROJECT` and explicit `JULIA_DEPOT_PATH`.
Generated Python/Julia uses only the supplied files and advertised installed
libraries: no network, child processes, package installation, host checkout,
credentials or writes to trusted source. The optional Python kit and Julia
codec, field and construction helpers perform mathematics and assembly, not
verification. For a finite-abelian near-group source, follow
`describe.conventions.native_near_group_construction`: the recorded constructor
accepts the exact source document and emits complete normal-gauge N/F through
`SpecIO.matrix_spec`. Return the spec and applicable auxiliary source/coordinates,
then call ordinary `validate`. No host verifier is included or imported by the
method. Reuse keeps the selected version's actual helper files, not today's
bundle. No backend failure permits an unrestricted fallback. Select the
method grant from the execution host's actual authorized resources and the
aggregate concurrent workload, following the [time-first resource policy](../execution/export.md#memory-budget-and-host-safety).
There is no repository-wide memory amount. The explicit per-method grant
remains an execution boundary, distinct from a resource estimate or the
host's capacity; changing it is a launch-owner decision, not a permission
the generated method can grant itself.

Both languages have disposable private `HOME`/`TMPDIR` storage for ordinary
installed-library work. It is not a result channel: only declared outputs are
returned, and the private area is removed after success or failure. Its sampled
disk charge shares the existing per-file output-byte ceiling (at least 4 KiB
per entry); exceeding it is a resource stop, never a mathematical rejection.
Inputs, installed packages and the host remain read-only. Selecting a Julia
project selects its already installed packages; it does not permit installation,
network access or child processes. Qualify a selected optional package through
the actual confined method before relying on it. Confined Julia uses
`--compiled-modules=existing --pkgimages=existing`: compatible installed caches
may be read, but this call does not create or update them. A disposable read-only
depot view exposes package/artifact trees and the selected manifest packages'
current-runtime caches, not the whole host depot. Unexposed or absent caches
fall back to in-process source compilation under the same deadline and limits;
no precompilation child or unrestricted retry is permitted. Execution records
report `package_caches=existing_read_only`; this is runtime policy, not proof
that every import hit a cache, a science-result cache or attempt resume.
Install/precompile environments outside research execution when needed.
Use one selected project with the normal exact-verifier dependencies plus the
research library; the operator
must not need to switch projects between proposal, construction and validation.
Import only the library needed by the method. An umbrella package that starts
unneeded external tools is not a reason to expand execution permissions.

## Worker requests and interruption

The shared Worker bridge waits up to 30,000 ms for a request's result by
default. This is an **observation wait**, not a scientific computation deadline.
A longer operation returns `kind: worker_operation` and its identifier. Use
`autotqft_operation` with `action: wait` (optional `wait_ms`, default 60,000)
or `action: status` to retrieve that same result. Omit the operation only with
`status` to recover the current or latest operation after losing its reply.
Read-only status sampling itself respects the observation limit and cancellation,
including while waiting for the transport lock. A zero wait makes one bounded
status sample without polling. An unavailable sample leaves the original
operation intact; it does not establish computation failure. A positive wait
retries unavailable samples within that same deadline; cancellation covers both
the status subprocess and the retry wait. Synchronous callers use the same
observer, not a second retry loop. Retained completion remains readable even
when process observation is unavailable. Repeated observation
neither re-executes the calculation nor charges another proposal/validation attempt.
An already busy Worker refuses new calculations before admission; it does not
quietly execute an expired queued request later.
Once submission begins, cancellation waits for admission to be resolved. Mutating
controls cannot be abandoned like read-only status queries. If a submission reply
is lost, the transport checks the original operation against the same method and
arguments before delivering its retained receipt; changing that request under
the same identifier remains invalid.

`action: stop` explicitly requests interruption at the scientific Worker.
It reports `stopping` until dispatch and its native-child cleanup have returned.
Stopping is an operational nonresult, never category nonexistence or invalidity.
A completed proof retains its own mathematical authority. Native code must
return control or respond to interruption for cleanup to finish; the adapter
adds no automatic force-kill deadline.
If signal delivery fails after recording `stopping`, repeat `stop` for the same
operation. Delivery is retryable; the Worker consumes the interruption once,
so repeated signals cannot interrupt native-child cleanup or result publication.
Only the current attached connection may interrupt running work; a released or
replaced connection cannot stop its successor's operation. Completed-result
retrieval remains read-only and does not require a live execution owner.

The Worker runs in its own local tmux session. Releasing the DSH connection or
losing inference does not kill admitted work. After completing it, the Worker
exits when its connection was released or its owning client has exited.
The original reply and scientific evidence remain readable. A connection can
reattach to a live Worker, or read completed replies after it exits. Starting
new work after exit requires a fresh research invocation; this is not an
automatic restart of interrupted mathematics or full conversation recovery.
Machine shutdown is outside tmux durability. Original evidence and the exact
source/environment must be checked before any replacement calculation.

Operation completion and owner health are distinct. Local transport status reports
`owner_state`: `running`, `closing`, `closed` or `failed`. A closing owner no
longer admits work, even while its process is cleaning up. An unexpected idle
exit does not erase an already completed result, but is not ordinary disposal.
The read-only `owner_alive` observation separately reports whether the recorded
process identity is still alive. A terminal cleanup record alone does not prove
process exit. Final joining waits for actual exit, including after failed cleanup,
without replacing that observation with a fixed sleep or a second PID-only check.

The local `worker/owner.json` closure record retains the deciding observation:
connection release, unavailable client identity, client-observation failure or
Worker failure. It preserves the connection at that point and distinguishes
an absent process, a changed creation time, a non-running process and a zombie;
cleanup failure is recorded separately. A later attach/detach does not replace
this evidence. These are process observations, not inferred upstream causes or
scientific conclusions. An absent closure record does not establish a cause;
a successful fresh invocation cannot establish why an earlier owner closed.

The accounted surface settles accepted work before numerical supervision,
including follow-up turns, and joins the writer before sealing its manifest.
If status observation is unavailable it waits rather than freezing a potentially
changing ledger. This is observation retry, never automatic scientific rerun.
Startup passes the filtered environment over a private one-use Unix socket,
not tmux command arguments or a retained environment file.
The adapter selects the configured Python command once from the caller's PATH
and checkout, preserving virtual-environment symlinks. The selected path is used
for both startup and subsequent controls; tmux's server PATH does not choose a
different runtime. Startup diagnostics enter `worker.log` before the scientific
module loads. A missing command or confirmed early process exit reports a
startup failure; unavailable observation alone does not establish an exit.
The 30-second readiness wait bounds only the caller's wait. Disposal still owns
eventual startup and connection release; it waits for actual startup or confirmed
failure and retries a failed detach for that same connection. Finalization and
explicit disposal share this release operation. A later connection cannot be
released by retrying an older connection's detach. Cleanup can therefore remain
pending while startup or release is unavailable; it must not falsely report
completion or terminate accepted science to meet the observation limit.

The local control entry is `python -B -m autotqft.worker_transport <run-root>`;
it reads a JSON action from stdin and returns exact JSON. A read-only example
is `{"action":"status","operation":"<operation-id>"}`. Access is rooted in
the selected research directory; the model-facing tool cannot choose another
role's directory. Pending operations live in `worker/active.json`; completed
replies live in `worker/operations/`. These are delivery records, not category
proofs or an additional scientific database. `worker.log` retains progress.

The existing `--dsh-patch <file>` startup overlay can set `requestTimeoutMs` on
the `autotqft-worker` row. Preserve that row's interpreter, checkout, run-root
and program bindings. Changing it changes how long a tool waits, not the
allowed mathematical computation. Method execution grants and
`--identity-budget <seconds>` retain their own explicitly scoped semantics.
See the [implementation and acceptance boundary](../../reports/shared-host-lifetime-2026-10-09.md).

---

[Agentic category research](../category-search.md) · [Next · Interpret the results](results.md)
