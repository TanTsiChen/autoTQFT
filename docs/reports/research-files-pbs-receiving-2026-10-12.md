# Explicit PBS access for ordinary-file research

## Outcome and boundary

Base main: `609b608ef6b71979b01dfe86d4c5d47359b58562`.
This is the first shared-host implementation unit of
[issue #247](https://github.com/TanTsiChen/autoTQFT/issues/247), not its complete
remote scientific qualification. Independent review remains required.

The ordinary-file host can select one operator-authorized PBS profile instead
of a local command pool. The existing read/write/run/job/pause/finish interface
remains; category verification, lattice products and numerical operations acquire
no scheduler dependency. The controller and allocation share exact file paths
and compatible confinement runtimes. No path-mapping service, workspace mirror,
state transfer, job registry or scientific scheduler is added.

The host owns grants, confinement and the selected projection of execution
facts. Existing C owns the original command directory, native submission,
inspection and explicit stop. PBS owns allocation and command lifetime. The
researcher still owns scientific choices. A completed command is not accepted
science, and an unavailable observation is not a failed calculation.

Theory and numerical deployments use separate environments, instructions,
scientific questions and physical assignments. This common command adapter does
not choose either role or route tasks by inspecting source text. A profile's
presence alone does not select PBS. Local execution remains independently usable.

## Implementation and recovery

- Operator grants contain only the selected `pbs` profile, or a local `pool`.
  Original configuration, invocation records and DSH home are excluded from the
  writable research workspace. The native prompt exposes the destination kind
  and selected scientific files, not the private cluster profile.
- Linux execution uses explicit [bubblewrap mounts and namespaces](https://github.com/containers/bubblewrap/blob/main/README.md#sandbox-security), an explicit environment, separate
  process/network namespaces and the original workspace. Selected child runtimes
  remain confined. Missing confinement has no unrestricted fallback. The macOS
  Seatbelt path remains separate.
- The host lists and reopens only this workspace's original C jobs. A repeated
  submission with the same name and inputs observes that job; altered command
  requirements require an explicit different submission. Concurrent callers do
  not create a second computation.
- A control failure retains the original job name, failing control operation
  and error type without returning private command arguments. When the original
  command has completed, its receipt can recover a lost submission identity.
  An unfinished ambiguous submission stays unknown and is not resubmitted.
  C publishes request metadata atomically before submission.
- Scientific arrays stay at their original locations. Reading a completed
  report does not require the producer, scheduler directory or retired runtime.
  Reconnection transfers no research tree or state archive.

## Validation

| Check | Result and scope |
| --- | --- |
| Affected Python tests | 91 pass: local and PBS file grants, actual detached commands, lost acknowledgement, concurrent re-entry, stop, original-state ownership, PBS command controls and the existing blind numerical/comparison/lattice handoff. |
| DSH unit checks and build | Five selected tests and the TypeScript build pass, including frozen PBS grants and exclusion of the source configuration from writable research files. |
| Native scripted host | Five cases pass: absolute/relative local grants, explicit PBS selection and two existing re-entry controls. The PBS case also passes after the final preflight change. These use real DSH and commands with a scheduler fixture. |
| Linux confinement | A bounded actual Linux setup probe passes selected reads, denied original writes, hidden unselected files and parent-process environment, isolated network, confined child Python and per-command threads. Bubblewrap 0.6.1 was checked against the package checksum in a private installation. This is a submission-side setup control, not compute-allocation qualification. |
| Real agent | One `gpt-6-astra` / `max` ordinary-file numerical role delivers the finite result and selected records using the actual host tools. Scheduler commands are fixtures; scientific computation and saved-state readback are real. |
| Independent numerical readback | The four retained energies agree with an independent bit-action Hamiltonian within `3.6e-15`; maximum independent residual is `2.0e-15`. A direct reduced-density calculation agrees with the saved-state single-site entropy, and the original state bytes are unchanged. |

The real-agent question deliberately selects one 2 by 2 periodic four-spin
Hamiltonian, dimension 16, with nearest-neighbor ZZ couplings and transverse X
field. No target category is supplied. It tests the command/file boundary,
not unconstrained size selection, topological identification or the complete
category-to-lattice research loop.

The agent submits four distinct commands: API inspection, attempted native ED,
a successful SciPy Hermitian prefix solve, and a separate original-state entropy
measurement. The initial native call cannot import PETSc because the test grants
omit the installed bindings' external dependency locations. The agent records
that operational limitation and uses SciPy for this small finite problem; it
does not interpret the failure as physical counterevidence or duplicate a
completed solve. Its ordinary one-site entropy is approximately
`0.690236978704468` nats, explicitly not TEE or a phase claim.

A separate developer control supplies the actual transitive native-runtime
grants and uses the supported GD method for the same small dimension. Native ED
and original-vector measurement then pass, with maximum independently computed
residual `1.1e-14`. The smallest space does not satisfy the default LOBPCG
block-size condition; the GD selection is explicit. These are runtime and
method qualification observations, not changes to the solver, automatic
fallback policy or new scientific admission rules.

## Remaining receiving

Keep #247 open. Before autonomous remote scientific use, qualify shared paths,
confinement, actual allocation observations and the assigned placement on the
compute nodes. [#246](https://github.com/TanTsiChen/autoTQFT/issues/246) and draft
[#251](https://github.com/TanTsiChen/autoTQFT/pull/251) retain site isolation and
placement obligations. No exclusivity or physical enforcement is inferred from
scheduler resource declarations.

Then receive the two scientific roles separately: complete-category verification
with original-proof reading, and a small two-dimensional numerical solve with
saved-state measurement. Include actual controller/inference interruption and
re-entry without repeating the accepted computation. The controls above do not
replace those native remote agent tests, and no remote scientific job was
submitted in this unit. Numerical issues remain open for numerical-owner review.

Only small implementation, test and report files are published. Authentication,
site profiles, raw operational logs, original scientific files and qualification
installation paths remain outside Git in the originating work unit.

## Concurrent request ownership correction

Independent review of `f1ee7aa6f` reproduced a real isolation defect. The host
validated an existing request in one branch, then checked directory existence
again when deciding whether to submit. A competing caller could create its job
between those observations. The second caller then skipped both submission and
ownership validation and received the first caller's status, script and output.
The same interleaving also accepted a different command in the same workspace.

Creation now uses C's exclusive directory creation, followed by one common
retained-request validation before inspection or stop. A concurrent creation
loss returns a control nonresult with the original name; it exposes no request
or scientific output. Re-entry checks workspace, command, environment and
requirements against the retained request. No new lock, registry, retry loop
or scheduler is introduced. Local C already checks request identity under its
pool lock; its submission and host observation paths were inspected and remain
unchanged.

Both cross-workspace and changed-command controls fail on the reviewed head
and pass after the correction. The regression also covers different thread
requirements. Each winner executes one actual confined command under the
scheduler fixture; the loser cannot observe its output or submit a second
computation. Existing same-workspace concurrency, lost replies, stop and cold
re-entry still pass.

All 92 distinct selected Python controls pass after supplying the required
launcher environment; the initially unconfigured native-preflight test was
rerun successfully for all three role subcases. The final ten PBS-host tests
also pass as one suite. Two selected DSH controls pass: frozen PBS grants and
the actual native PBS-host delivery (scheduler fixture). Eight unrelated DSH
cases were excluded by this selection. No new live-model campaign or actual
compute-node allocation was run. The corrected draft requires independent
review and retains the separate native site/placement obligations above.

## First-use and effective-request correction

Independent review of `672803e41` identified two further host-boundary defects.
The local pool's existence requirement had been applied to PBS, preventing C
from creating a fresh operational directory. Reuse also compared call arguments
without the selected profile's effective walltime and compute host, so a changed
request could return a different original allocation as if it matched.

The local backend retains its preconfigured-pool requirement. PBS submission
owns directory creation, including first use through the actual file-tool CLI.
There is one reuse comparison against the retained command request, including
effective walltime and selected host. A changed request needs a new name;
`job()` continues to inspect or explicitly stop the original job after profile
changes. No new state, lock, registry, scheduler or scientific policy is added.

The new controls fail on the reviewed head: first use raises before submission,
and both profile changes silently reuse the original request. After correction,
all 58 affected file-host, local-file and PBS command tests pass without skips.
Three additional actual-command controls cover other request fields during a
creation race, cross-workspace inspection/stop, and unavailable observation
followed by reuse without another submission. All pass. One selected native
DSH PBS-host delivery passes; four unrelated cases are deselected. Scheduler
commands are fixtures, while the confined commands and host entrypoints are
real. Original request bytes and one-submission identity are preserved.

The adjacent native-launcher grant and local-execution paths were inspected;
neither adds another PBS-root requirement. This is bounded integration
qualification, not a new live-model campaign or native compute-node test.
The corrected draft still requires independent review and the separate site
qualification above. No numerical issue is closed.
