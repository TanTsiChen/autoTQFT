# Explicit PBS access for ordinary-file research

## Outcome and boundary

Base main: `609b608ef6b71979b01dfe86d4c5d47359b58562`.
This is the first shared-host implementation unit of
[issue #247](https://github.com/TanTsiChen/autoTQFT/issues/247), not its complete
remote scientific qualification. Independent review remains required.

Current receiving follows the [finite publication boundary below](#shared-path-publication-boundary--2026-10-15).
The earlier dated runtime and draft-status observations are historical; the
later matching-host MKL controls supersede the missing-alignment item. General
remote-agent deployment remains a separate #247 delivery.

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
- The host lists and reopens only this workspace's original C jobs. For PBS,
  a repeated submission with the same name and inputs observes that job;
  altered requirements require an explicit different submission. Local C
  allows resource corrections while a command is waiting. Concurrent callers
  do not create a second computation.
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

## Linux local-thread correction

Independent review of `08b92f3b3` reproduced a local-backend regression: changing
a waiting command from four threads to two changed Linux `--setenv` arguments.
C correctly rejected a different command under the original name. The host
had mixed a mutable resource requirement into immutable command identity;
this was not a PBS scheduling defect or an incorrect thread-variable value.

The host now generates a stable confinement command. A short POSIX shell
exec forwards only the named library-thread variables that C supplies at actual
startup, after clearing the sandbox environment. Operator environment values
and paths stay literal arguments; no research text is interpolated as shell
code. Static thread overrides cannot replace the current C request. The host
does not read C's private request files, reserve resources, or own another
launcher lifecycle. C's identity checks and PBS's immutable submission rule
remain unchanged. No execution-core or scientific-core code is changed.

The new local regression fails before the correction and passes afterward.
It covers waiting memory and thread corrections, actual child startup with all
seven thread variables set to the revised value, exclusion of an ungranted
controller variable, literal shell metacharacters, rejection of changed source
or environment, one-execution reuse, and refusal to revise a finished job.
The separate Linux-argument PBS control preserves effective thread settings
and refuses a changed submitted requirement. These two portable controls use
real local execution/scheduler-fixture processes and a bubblewrap argument
fixture; they do not claim namespace qualification.

On the corrected source, all 118 affected Python tests pass without skips.
All five native DSH file-host controls pass, covering absolute/relative local
grants, PBS-fixture delivery, and plain/pause re-entry. No new live-model
campaign is needed for this launch-boundary correction.

Two additional actual Linux bubblewrap launches use the corrected host and
current PBS module in a disposable setup directory. The identical command
receives one and then two threads at startup; all seven variables are checked.
Selected reads, denied original writes, hidden unselected files and parent
environment, network isolation, confined child Python and literal environment
values all pass. The existing Linux setup runtime lacks `psutil`, so the real
local-pool transition is tested in the portable control above, not asserted
for that setup runtime. No runtime packages are installed or shared deployment
files changed. This small setup control is not an actual PBS compute allocation
or native remote scientific qualification.

Review of the adjacent local/PBS command builders and host consumers found no
other copy of this mutable-requirement/command-identity mistake. Independent
rereview of the updated PR and the original native site/placement obligations
remain open; no merge, release, or scientific issue closure is implied.

## Confinement-launcher selection correction

Independent review of `f632fd13a` found a P1 host-boundary defect. A relative
`bubblewrap` override or relative PATH entry could resolve in the controller
but execute from the scientific workspace. An identically named workspace
program then ran before confinement. The receiving reproduction confirmed an
outside-workspace sentinel write; without a shadow program, the selected
launch failed. Earlier tests used absolute launcher paths and did not exercise
this configuration-to-execution transition.

The repair makes executable selection part of configuration intake. Direct
file tools, episode runtime retention and DSH grant preparation bind the
launcher to an absolute physical location before changing directories. They
preserve an unavailable PATH selection as explicit absence, rather than search
again in a later directory. A launcher within the writable workspace is refused
at execution. Launcher availability is checked only for new execution; reads,
reports, pause and original-job inspection do not acquire that dependency.
Python virtual-environment paths keep their existing entry-point semantics.
The scientific packages, local/PBS execution cores, command identity and thread
revision rules are unchanged. No new registry, scheduler or host policy layer
is introduced.

The new regression controls fail before repair and pass afterward. They cover
relative overrides, relative PATH lookup, the default name, absolute paths,
symlink selection followed by alias retargeting, workspace shadows, missing
launchers and continuation from another directory. Actual local C commands
execute once through the intended launcher. Frozen missing selections still
allow report reuse, but never acquire a later workspace executable.

Validation of the correction:

- All 175 selected Python tests pass after supplying the qualified launcher
  environment. The initial run passed 174 tests; the native-preflight test's
  three role subcases failed because its launcher environment was not supplied.
  That unchanged test passes with the required environment. No optional skips.
- Six TypeScript grant tests and the TypeScript build pass. All five native
  scripted DSH file-host cases pass, including relative grants, PBS-fixture
  delivery, and plain/pause re-entry.
- Five actual Linux bubblewrap launches pass for the relative, PATH, default,
  retargeted-alias and absolute selections. After cwd and PATH change, each uses
  the original launcher and never executes the workspace shadow. Selected
  reads, denied original writes, hidden unselected files and parent environment,
  network isolation, child Python, literal values and all seven thread variables
  remain correct. The setup uses a disposable directory and does not change
  shared deployment files or install runtime packages.

The follow-through audit covered saved runtime/grants, direct and native host
entrypoints, Linux/macOS command builders and local/PBS consumers. This is the
implementation author's review, not independent approval. No live-model
campaign or actual PBS compute allocation was run for this launch-path repair;
native placement and separate theory/numerical remote receiving remain open.

## Execution and parallel boundary audit

The additional receiving audit follows ordinary calls through both backends,
scientific operations and the shared host. It is not another scheduler design.

| Owner | Responsibility and excluded authority |
| --- | --- |
| Scientific operations | Exact category predicates, Hamiltonian actions, solves and observations. Direct calls need no C, PBS or host session. |
| Research caller | Select the question, useful method, command and resource requirements in its separately qualified theory or numerical environment. |
| Shared file host | Granted files, confinement, explicit backend selection, original-job lookup and delivery. No estimates, scientific verdicts or placement policy. |
| Local C / PBS | Effective command requirements and execution facts. Local C admits declared occupation; native PBS owns remote allocation. Neither chooses a scientific method. |
| Site/operator | Physical assignments, actual capacity and qualified isolation. Theory and numerical hosts/environments remain separate; profile names alone do not establish isolation. |

Two boundary defects were reproduced. First, the Linux local command builder
imported PBS merely for thread-variable names. With PBS import disabled, a
real local waiting-command control failed before submission. The host now uses
only the selected backend's thread settings. The repaired control executes,
corrects waiting requirements and reads the original result with PBS unavailable;
the reciprocal PBS control runs with the local backend unavailable.

Second, combining the previous host with the pending #251 implementation
accepted the same original shared job after the profile requested whole-host
exclusivity. Its retained request still said nonexclusive. The cause was a
host-owned reconstruction of a subset of the backend's request. The correction
moves effective request construction into one private PBS function, used by
submission and the pure public `pbs.same_command(...)` comparison. The comparison
performs no I/O and adds no plan, record type, registry or controller. The host
delegates request equivalence without maintaining PBS-specific fields or defaults.
The separately received #251 placement field belongs in this same PBS owner;
its native site qualification remains open.

All 175 affected host, execution and invocation tests pass without skips after
the correction. Existing command environment, literal argv, locale, signal,
ownership, waiting-thread and uncertain-submission controls remain intact.
Eight actual real/complex compiled-row controls pass with execution, Worker
and realization imports forbidden, including one-versus-two-thread equality.
The theory public serial/parallel control likewise passes with those imports
forbidden: 18 scalar/matrix/genuine-multiplicity positive and adverse N/F/R
verifications at one and four Julia threads retain identical checks and cold
proof readability. The native control takes 42.271 seconds; it is not another
large performance benchmark or a remote allocation.

The parallel kernels contain no PBS allocation, host-role or scientific-target
policy. Numerical library settings are per command; Julia worker selection
belongs to the explicit exact-runtime environment. Their qualifications do not
imply that PBS enforces physical limits. The site obligations in #246/#251,
heavy-theory receiving #250 and numerical core-choice research #248 stay separate.
No theory/numerical runtime or dataset is copied for this audit.

## Receiving on the merged physical-input base

PRs #262, #267 and #271 are merged at `5a9278602`. That tree is identical to
the reviewed/tested combined physical-input head `09ad9bfa9`. All 21 constrained
kagome and translation tests pass on actual main, in separate native-scalar
processes. They check physical supports, Hamiltonian actions, complete small
spectra, momentum reconstruction, saved states and physical-region measurements;
they do not establish a new phase, thermodynamic scaling or constrained MPS.

This PBS receiving preserves that main prefix and numerical/lattice source
unchanged, replaying the eight host events through the ledger writer. Its PBS
and file-host implementation is identical to the 175-test correction at
`28c971386`; all 80 affected file-host, research-handoff and invocation tests
also pass on the composed source without skips. The exclusive-placement
composition and its historical-request controls remain separately reviewed
in #251. No live-model campaign, actual remote allocation or numerical issue
closure is claimed. Independent review of the updated PBS heads remains required.

## Numerical receiving on current main — 2026-10-14

The numerical owner composed `ca40cf873` with merged main `9035dbb03` in an
isolated receiving worktree. This resolves the documentation, tool-description
and coordination conflicts. Main's ready-script prerequisite guidance and
transitive runtime-grant instructions are retained alongside optional PBS
execution. The accepted main ledger prefix is unchanged; all nine incoming
event contents were replayed through the official writer, and both parents'
completed checkpoint histories remain present. Scientific operations and role
instructions match main; PBS command and file-host implementations match the
incoming qualified source. No solver, estimate, physical tolerance or research
method has been changed.

The composed source passes all 176 affected Python execution, file-host and
research-invocation tests without skips. The TypeScript build and all eleven
selected DSH controls pass, including five actual launcher cases: absolute and
relative local grants, PBS-fixture delivery, and plain/pause re-entry. Commands
and confinement are real in these controls; scheduler responses and model
inference are fixtures. These results qualify composition, not live-cluster
scientific operation. The common development gate, source lifecycle, 392 scoped
documentation links, preserved parent histories and whitespace checks also pass.

The latest [site-owner evidence](https://github.com/TanTsiChen/autoTQFT/issues/246#issuecomment-6158697879)
qualifies ordinary whole-resource reservation for a separate theory deployment.
It does not qualify the numerical destination or its native research host.
Operating guidance now distinguishes the required assigned-site qualification
from optional whole-host exclusivity in #251. That optional mechanism must not
become a universal prerequisite for otherwise qualified numerical work.

Actual numerical receiving was attempted through the existing numerical-only
deployment. The configured login transport timed out before scheduler or node
observations could be obtained. No compute job was submitted, no environment or
site configuration was changed, and no live agent or native allocation result
is claimed. The remaining native test is bounded: a standard physical-contract
input, one small two-dimensional solve, a separate saved-state measurement and
original-job re-entry after controller/inference interruption. Use the assigned
numerical runtime and compute host, independently of theory. A six-model phase
campaign is not a prerequisite for this command/file boundary.

The corrected PR remains a draft for independent review and native receiving
under #247/#246. Original completed real-agent and scientific evidence above
retains its stated scope. Local test logs and connection diagnostics are retained
with this work unit; no original state archive was copied, and no background
scientific calculation was started.

## Native numerical retry and virtual-environment mounts

SSH and scheduler access recovered. A read-only observation confirmed the
assigned numerical host was idle and distinct from the theory assignment.
The original runtime and shared files were reused; all computation below ran
inside actual PBS allocations, never on a login host.

The first launch reproduced a host defect before numerical imports: the Linux
command mounted the granted virtual-environment directory and then separately
mounted its Python symlink. Bubblewrap rejected that redundant destination.
An actual compute-node comparison failed with the original mounts and started
the selected virtual environment after removing the redundant interpreter
mounts. The correction omits descendants already supplied by a granted
read-only directory. It preserves the original Python path, virtual-environment
identity, file grants and isolation; no interpreter substitution or unrestricted
fallback is introduced. The new portable regression fails before the correction
and passes afterward. All 25 file-host/PBS-host tests and five DSH launcher and
re-entry controls pass without skips. DSH inference and scheduler fixtures in
those local controls remain distinct from the actual allocations below.

A subsequent native import exposed an incomplete operator grant: MKL library
symlinks pointed outside their granted directory. Selecting that existing
library root fixed the configuration; no package was installed or changed.
Failed command records remain intact and neither startup failure became a
scientific conclusion. Native execution uses the scientific source at
`b9ba3ed7d`, with a separately frozen copy of the corrected host file. The
retained work unit records its exact bytes and the complete private grants.

The bounded physical-contract control is a periodic 2 by 3 transverse-field
spin Hamiltonian, dimension 64. The actual double-real SLEPc block LOBPCG solve
returns four requested eigenpairs. A fresh controller observes that same
running job after the submitting controller exits, then allows it to proceed.
Independent full diagonalization of a separate bit-action Hamiltonian agrees
with all four energies to `5.4e-15`; the largest independently evaluated
residual is `9.6e-9`, within the requested `1e-8`. The fourth level is degenerate
at the request boundary, so this control does not assert complete coverage of
that final multiplet or compare a uniquely defined four-state projector.

A separate PBS command loads the original saved vectors and measures one
physical-site entropy: `0.6903203408520536` nats. Direct reduced-density-matrix
diagonalization agrees to `1.2e-16`, and the saved state bytes are unchanged.
This is ordinary entropy, not TEE or phase evidence. Both commands request two
threads; the solve and measurement reserve 1 GiB and 512 MiB respectively.
These are occupation declarations, not measured peaks or production defaults.
Re-entering the successful solve with its original name and requirements
returns the same completion receipt without adding or changing a request.
Both scientific commands have finished; this receiving unit leaves no pending
computation. A 3,456-byte state copy supports independent local checking;
original remote arrays and failed-command diagnostics remain at their owners.

Qualification remains deliberately limited. The selected historical environment
loads MKL for PETSc/SLEPc but OpenBLAS for NumPy/SciPy; all observed thread pools
have two threads. The required Intel/MKL environment alignment must therefore
be completed before claiming full production-runtime qualification. No live
remote model-inference campaign was run. Native agent/controller re-entry,
independent review of this correction and the separately owned theory/site
obligations remain open. Optional exclusive-host qualification in #251 and the
six-model release obligation #136 are unchanged.

## Shared-path publication boundary — 2026-10-15

Independent numerical and full-chain receiving agree that this PR can publish
the shared-filesystem adapter without absorbing the remaining heterogeneous
controller/remote-entry work in #247. The host owns file grants, confinement and
delivery; C/PBS owns original command requests and execution observations;
PBS owns allocation. Neither scientific core gains a scheduler dependency.
Theory and numerical environments, physical assignments and instructions remain
separate. Optional exclusive-host placement #251 is closed as deferred and is
not a prerequisite for this adapter.

Later retained native records bind the published host at `60599b6ee` to SHA-256
`90f1ac2e278d886ad75cf7db99e67adbd6a384f98e589ccd2d27dc6735848038`.
They use the existing MKL-backed numerical runtime and actual PBS allocations.
The 64-dimensional double-real solve returns four pairs with residuals at or
below `9.56e-9`; separate full-diagonalization receiving agrees within
`5.4e-15`. The selected boundary level remains degenerate, so these checks do
not establish complete final-multiplet coverage. The separate original-state
measurement gives entropy `0.6903203408520537` nats, agreeing with a direct
reduced-density calculation within `2.3e-16`. Original state bytes remain
unchanged. A fresh controller observes the running job, and repeated receiving
returns its same completion without changing original requests. This supersedes
the earlier missing-MKL observation at this bounded runtime scope; it does not
qualify every numerical environment or a topological phase.

The current composition preserves accepted main through #294 and both task
histories. It retains #303's same-role native-session continuation alongside
PBS grants; the combined grant test checks that a resumed file role retains
the selected PBS destination. No new numerical algorithm or host controller
is introduced by composition.

All 178 affected Python execution, file-host and research-invocation tests pass
on this composition, as do the TypeScript build and 13 file-host tests,
including actual native launcher and continuation controls. The scheduler and
model responses in those developer controls remain fixtures. The native PBS
scientific qualification is the separately bound original evidence above;
unchanged large calculations and live-model episodes were not repeated.

Later real-agent campaigns use a separate remote-helper composition with four
additional host/test files. They are not E2Es of this published entry. That
delivery and its bounded live-agent solve, interruption/re-entry, separate
retained-state measurement and readable result remain explicit work under
#247. The original evidence is reused by reference; no state archives, large
solves or nine-model campaign are duplicated for this publication.
