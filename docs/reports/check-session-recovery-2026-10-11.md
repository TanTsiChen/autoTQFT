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
