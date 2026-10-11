# Independent-check session recovery

## Observed failure and boundary

A live lattice construction study lost inference after eleven completed check
calculations and several drafts, before publishing its independent report.
The retained calculations remained useful, but native session recovery was
implemented only for the lattice proposer. Check drafts existed only in the
Worker's memory. Continuing that particular study required explicit selection
of the original materials for a new check inquiry; it did not qualify automatic
native recovery.

The missing responsibility is recovery of an unfinished check invocation.
It is not mathematical verification, a new scientific workflow, automatic
retry policy, or numerical job management. The existing native session and
Worker checkpoint provide the necessary owners.

## Implementation

The check Worker now keeps editable draft text in its single checkpoint state,
alongside the ordered bindings
of completed calculation/report resources. The launcher admits
`--program proposal-check --resume-run ...` through the same native transcript,
model/role, attachment, and fresh-output checks as lattice continuation. The
original request and registered bytes are checked before restoring scientific
resources; partial uncommitted files remain with their original invocation.
Resource ordering survives so an outstanding catalogue cursor remains valid.

The final invocation record binds the check checkpoint. Lost tool
acknowledgements do not erase committed operations. If a report was committed
before interrupted finalization, recovery delivers it without further
inference. Otherwise the model continues from its original transcript and
drafts without repeating completed calculations solely because of the outage.
Request errors are retained too.

Drafts remain untrusted working material. A report remains a scoped,
unqualified scientific product; recovery adds no mathematical authority.
Completed-product readers are unchanged and do not acquire a dependency on
Worker recovery state. Older interrupted check invocations without the new
checkpoint fields use explicit material selection, not fabricated commitments.

The output-root overlap check moves to the existing invocation owner, avoiding
a check-to-lattice-program dependency. Numerical execution and theory-native
recovery remain with their respective owners. No new controller, schema
version, compatibility runtime, or DSH-core patch is introduced.

## Validation

- All 90 affected Python tests pass, including original-material corruption,
  changed request/checkpoint, output overlap, partial publication, repeated
  continuation, draft/error preservation and completed-report controls.
- Seven native DSH controls pass: three new check recovery cases, three
  lattice recovery cases and the existing check-role launch. Three optional
  PDF controls skip because the selected Python environment lacks PyMuPDF.
  These use scripted inference with the real launcher, Worker, confinement,
  native transcript and product readers. They are not live-model scientific
  qualification.
- TypeScript build, source lifecycle, diff checks and the ordinary common gate
  pass. The final common gate takes about 17 seconds in this local run.

The first native test exposed a missing checkpoint hash in check finalization;
the finalization owner was corrected and all three cases were rerun successfully.
A subsequent stop-path probe reproduced uncommitted calculation files remaining
visible in the live catalogue when publication receives `OperationStopped`.
The same operation boundary now removes unregistered catalogue entries for
all exceptional exits while propagating stop unchanged, as lattice publication
already does. The regression preserves the original partial files and verifies
that recovery can commit the next complete calculation at its proper ordinal.
The first two local build commands failed at package-manager setup before
compilation; the existing compiler was then invoked directly, without changing
the shared dependency installation.

The ongoing scientific study keeps its original frozen source and evidence.
This repair does not retroactively make its explicit material reentry native
recovery, establish a phase, or close the broader research-loop review.

## Output commitment audit and correction

Independent review at `0bd72a883` finds a narrower interruption interval than
the initial test: resources are registered before the calculation is appended.
Recovery then sees output files for a calculation it considers unfinished and
reuses its occupied ordinal. It also finds that a legal report citing
`inputs/inputs.json` cannot recover, although the ordinary product reader accepts
that report. Both findings reproduce; passing ordinary recovery cases did not
qualify these boundaries.

The same commitment audit reproduces three failures on the original combined
source `307ddc285`: lattice candidate submission, research recording, and a
selected research decision can all expose an inconsistent checkpoint to an
interruption. Each subsequently fails public recovery. The audit observes
semantic records and resource membership at Python interruption boundaries;
it does not modify that frozen source or its scientific results.

The correction keeps the existing output owners and stored format. Each owner
stages the completed record, any selected decision, and the new ordered
bindings before one update to the dictionary already shared with Worker.
Payload retention precedes commitment. Partial files remain in the old
invocation; an acknowledged or unacknowledged committed unit is retained whole.
The lattice session now owns research commitment directly, eliminating the
base-class append followed by subclass registration and the separate decision
assignment. The unused registration-only method is removed; historical test
fixtures retain their original data through the same complete-update owner.
Check reporting adds only its newly published references instead of rehashing
all prior calculation payloads. No manager, journal, schema version, provider
change or scientific gate is added.

The recovery reader checks that check resources belong to exactly its committed
calculations/report. Its input view includes the original manifest; the report's
existing request binding and scientific subject stay unchanged. A malformed
old checkpoint is refused rather than promoted by guessing from partial files.
Ordinary completed-product reading retains its separate responsibility.

Focused controls exercise stops before and after the commit for calculation,
report, valid/invalid proposal, research and decision outputs; original bytes,
catalogue order, next ordinals and corrupted-evidence refusal are checked.
The native committed-report control now cites the input manifest and verifies
delivery without another model call. The same baseline interruption audit
finds no inconsistent output state on the corrected source and all three public
recoveries pass. These are engineering controls, not checker qualification or
new physical evidence.

Validation of this correction: 108 focused checks pass; the additional 189-case
consumer selection has 187 passes and two optional PDF skips. Seven native
launcher controls pass with three optional PDF skips, including the updated
manifest-citing, delivery-only recovery. The three old-source adverse output
probes fail recovery as expected and the three corrected-source controls pass.
The source-lifecycle and outbound checks pass. These scopes do not include a
fresh autonomous scientific campaign or full release qualification.
