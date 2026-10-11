# Research delivery reception: bounded implementation

## Scope and root cause

This is the full-chain reception part of
[issue #234](https://github.com/TanTsiChen/autoTQFT/issues/234), based on the
ordinary-file host in #231, now received at `2a42dd1fa`. Its prerequisite
includes the independently reviewed C correction `11b15ec0d` from #224.
The incremental scope of this PR remains delivery reception; it does not
implement or republish the command-lifetime correction.

The repeated failures have a shared cause: the callers independently decided
whether a role had finished. Some discarded a committed scientific product
after a nonzero process return; another advanced after explicit interruption.
The process return, scientific delivery and permission to continue were
conflated. Changing one role's guard left the other callers inconsistent.

The replacement keeps one short host-side reception function and the existing
domain readers. It does not centralize scientific research, introduce another
recovery registry or change any category, lattice, numerical or check product.

## Ownership and complete call path

| Responsibility | Owner |
| --- | --- |
| Check original inputs, selected product and evidence | Existing domain reader |
| Invoke once; interpret delivery alongside terminal interruption | `research_invocation.invoke` |
| Choose research, check, study or stop | Lattice proposer's original decision |
| Route the selected work | `research_loop.run_lattice_research` |
| Revisit unfinished ordinary-file research | Existing host attention loop |
| Own accepted command lifetime and occupied resources | C; separate numerical delivery |

Reception is `invoke -> domain read -> operational disposition -> routing`.
The caller cannot infer delivery from a file's existence or a zero exit code.
Conversely, a post-commit process failure does not invalidate a product that
its original reader accepts. Abnormal returns remain visible in host logging.
Explicit interruption wins over automatic progress but not over preservation.
Authorized later reuse calls the domain reader directly rather than replaying
the producing invocation's interruption.

The changed consumers are initial lattice launch, material and candidate checks,
lattice feedback, ordinary-file numerical/comparison reports, the maintained
Study-format driver and its continuation entry. The legacy driver does not
become a dependency of the ordinary-file numerical implementation. The batch
caller, report and CLI also preserve the operational disposition: a child
interruption cannot silently start the next independent request.

A completed native Worker turn without a decision does not have a supported
session-resume operation. It returns an actionable selection boundary instead
of scheduling a futile retry. Ordinary-file research still revisits unfinished
work, including a normal return without delivery; its workspace and named C
commands remain the continuity mechanism. This respects existing adapter
capabilities rather than widening native recovery or prescribing more science.

The macOS smoke fixture correction belongs to prerequisite #231. It is no
longer part of this incremental diff. Production grant semantics are unchanged.

## Validation

| Check | Result |
| --- | --- |
| Five affected Python modules: proposal-check feedback, construction research, research host/invocation and study handoff | 222 tests pass, including actual small ED computations and original-evidence checks. |
| Native DSH continuation | Six tests pass. The added two-outcome control commits actual lattice feedback, injects a late outer failure or interruption, and checks continuation and explicit reuse. |
| Ordinary-file adapter and smoke controls | Six TypeScript tests pass, including absolute and relative runtime grants. |
| TypeScript build and source lifecycle inventory | Pass. |

The first expanded run caught a role mismatch introduced while joining the
legacy comparison reader: it was initially passed the lattice task grammar.
The corrected caller uses the comparison reader's own role. The first native
control also incorrectly applied a one-stage repair fixture to its second
feedback stage; the corrected control uses the normal checked successor path.
The initial failed logs and successful reruns are retained locally. These were
test-stage corrections, not published scientific results. The final common
push gate belongs to publication and is recorded separately.

The controls use actual product writers/readers, small ED solves and real
native DSH/Worker processes. Model choices in the native controls are scripted.
They test delivery, continuation and evidence preservation, not autonomous
construction quality or a topological phase. The transcribed density-model
control exercises a failed check, a consequential repair and a fresh check;
the category value in that fixture is explicitly transport-only.

## Remaining receiving boundary

C's cancellation/ownership correction passed separate real-process tests and
full-chain receiving at `11b15ec0d`. The next qualification joins the numerical
APIs, C and this host for bounded ordinary research and a live-agent study. The current
work does not qualify that combined release or close all of #234. It changes
neither numerical solver results nor theory verification, and it makes no
TQFT or novelty claim.
