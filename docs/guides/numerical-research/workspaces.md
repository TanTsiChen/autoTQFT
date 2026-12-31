# Prepare the workspace

[Numerical research sessions](../numerical-research.md) · [Documentation](../../README.md)

## Python environments and shared storage

The selected Python environment can use `.pth` files, editable installs or
native libraries outside its own prefix, including symlink targets. Grant those
actual dependency roots in `runtime_paths`; `sys.prefix` alone may not cover the
installed runtime.
On macOS the selected Python, granted runtime executables and workspace programs
may create children; descendants inherit workspace-only writes, read-only inputs
and runtimes, and network denial. Data-only read grants do not grant executable
paths. This supports native theory tools as well as in-process numerical
libraries, without a new scientific Worker or per-domain executor. Linux uses
the existing read-confined bubblewrap namespace for its child runtimes.
These are foreground commands: they must wait for their children and keep them
in the owning runner's process group. For retained theory verification inside
such a command, use `verify_record(..., new_session=False)` or
`CategoryVerificationSession(new_session=False)`; direct `verify` already
offers `native_new_session=False`. Independent calls keep their own group by
default. The raw-input and structured category CLIs already select the shared
group for their verification stage. The ordinary `category_braid.verify` and
joined `centre_braid.verify` APIs also expose `native_new_session=False`; their
CLIs select it, and coefficient constructors retain the foreground group by
default. File/network confinement alone does not prevent arbitrary programs
from detaching a process session; general C ownership of those descendants is
tracked separately in [#519](https://github.com/TanTsiChen/autoTQFT/issues/519).
When preparing or changing this host configuration, check the selected native
operation through an actual confined command. Successful imports or a solve
in the operator's unrestricted shell do not qualify the child environment.
Reuse that check for unchanged jobs; do not benchmark every submission or
grant the whole home directory. Repair a missing dependency grant at the
operator boundary, preserving completed scientific outputs and failed-command
records. It is not a physical failure or a reason to change solver algorithms.

Optional PBS use follows the [shared-file host boundary](../../../prototype/autotqft/execution/PBS.md#scientific-callers-and-host-access).
Select only the assigned private cluster profile as `pbs`; do not pass a whole
cluster catalogue. The controller and compute node share control records,
scripts and publication paths; `working_root` is resolved on the execution node.
The adapter performs no transfers or automatic local-to-remote routing. Linux
execution needs qualified bubblewrap/user namespaces; neither a missing runtime
nor a failed transport permits unconfined execution. Theory and numerical roles
use separate granted environments and physical host assignments. Deployment
qualifies actual capacity, occupancy, placement and confinement; subsequent
research reviews the relevant current observations without repeating setup.
Scheduler requests and recorded usage are not proof of physical capacity or
enforcement. Inspect the original job after a control interruption; do not
rename and resubmit an uncertain calculation. Bounded native remote agent
receiving closed #247; per-command placement and site-capacity/accounting
receiving remain under #346/#246. Optional whole-host exclusivity in #251
is deferred; do not make that mechanism a
universal prerequisite for an otherwise qualified numerical allocation.

## Remote workspaces

For local inference with a remote scientific workspace, select an optional
`remote` file owner in the local grants. Its `workspace` and `read_paths` are
absolute remote paths; `command` is an operator-supplied argument list beginning
with an absolute local executable, normally SSH invoking `research_files.py`
with a remote grants file. The remote file owner applies the existing grants,
confinement and execution backend. Configure `working_root` in that remote
grants file; the local transport does not duplicate the storage setting.
Keep that configuration and any symlinks
used to locate it outside the writable research workspace. The Python file
owner checks this separation before serving operations, independently of the
local launcher's configuration checks. Local `workspace` is a separate receiving
directory and local `python` runs only the control adapter. Remote paths are
not resolved on the local machine. Stage selected source and inputs separately
before launching; this interface does not deploy environments or mirror runs.

After staging, check the exact local grants through their actual file owner:

```sh
"$AUTOTQFT_PYTHON" -B integrations/dsh/research_files.py \
  /path/to/private/file-grants.json --check-execution
```

This deployment check reuses ordinary directory, original-job inventory and
site observations. It reaches the owner's configured PBS control hop and each
authorized compute observer; a successful SSH connection from a different
machine is insufficient. Missing host trust, unreachable control and incomplete
observations fail with their native diagnostic. Busy hosts and occupied native
resources do not fail this access check: submission still checks current capacity.
Provision only independently verified public host identities in operator-owned
trust configuration; keep strict checking enabled. No site queue/label change
is required. The check launches no inference or payload and does not change
original requests, jobs or grants. Retain its dated result privately, reuse it
until setup changes or contrary evidence appears, and separately qualify the
scientific runtime and confinement. It is not another per-turn research gate.

When selecting capacity for additional research, distinguish successful access
qualification from eligibility for the next command. For ordinary shared work,
inspect both actual occupancy and PBS capacity against that command's declared
memory, threads and sharing mode. Do not require an empty host or combine an
exclusive physical check with shared native eligibility. Existing resident work
must remain visible in the capacity assessment. Follow the [shared placement
contract](../../../prototype/autotqft/execution/PBS.md#shared-host-observations-and-access) and
let the existing submission owner recheck current capacity for every new command.

Ordinary read, write and job operations are forwarded through the existing JSON
interface. On `finish`, only the explicitly selected completed UTF-8 report and
records are received locally, checked against their remote byte bindings. The
file owner validates UTF-8 for both the main report and selected records before
returning those bindings; local delivery and remote reuse follow the same rule.
Completed tabular text, such as TSV, uses this same path; eligibility does not
depend on a filename extension. Each selection must resolve to a regular file
inside the research workspace. Invalid selections identify the offending entry
and the reason, including unreadable files or invalid UTF-8. This does not make
state arrays or mutable progress eligible scientific delivery records.
Machine receiving batches at most 64 original files and one MiB of UTF-8 text
(plus a final code point) per remote call. This internal transfer requires the
matching file adapter at the receiving host and remote owner; qualify both when
deploying it. Interactive reads keep their existing page limit. Each complete
file is checked against its original binding before exclusive publication;
after interruption, already received files are checked and reused. This does
not introduce an archive, persistent transfer session or scientific replay.
The delivery retains their remote originals. State arrays and mutable progress stay
remote. Authentication stays with the local inference host; the remote control
command receives no model credentials. Reconnection uses the same remote grants,
workspace and original jobs. A control failure does not authorize another solve.
This optional transport adds no scheduling or scientific decision layer.

---

[Numerical research sessions](../numerical-research.md) · [Next · Monitor a calculation](monitoring.md)
