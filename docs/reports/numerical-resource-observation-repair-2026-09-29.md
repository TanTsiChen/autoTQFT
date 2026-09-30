# Resource observations and numerical job inspection

## Result and ownership

The PR #108 follow-up receives the numerical owner's test correction
`12e7b543` unchanged and repairs aggregate inspection at `d12b0bc0`.
The corresponding combined full-chain commits are `c4cce5f8` and `e67d96d8`.
No numerical method, source binding, execution restriction or research decision
is changed. The numerical owner's separate scientific campaign is outside this
publication.

The resulting chain has three responsibilities:

1. Preview reports requested limits, unchanged numerical policy and observed
   resources. It neither reserves capacity nor judges a selected job's admission.
2. Inspection reads the actual jobs, then attaches optional resource diagnostics.
   Resource observations becoming unavailable do not hide those job views.
3. Submission checks the frozen request against current capacity and explicit
   restrictions. Missing required observations leave that same request prepared;
   the existing harness can retry it. No missing value implies free capacity.

The change removes the aggregate inspection branch that made resource failure
fatal whenever any job remained uncollected. Job reads stay outside the resource
exception handler, so missing or malformed job evidence still fails. Recognized
resource observation failures return a sanitized `execution_resources_unavailable`
nonresult. The harness needs no new recovery layer or admission logic.

## Cause and affected consumers

The original resource preview combined observation, policy mutation and
eligibility decisions. The later separation left some consumers behind.
`8347d084` had added a partial-study assertion against the old preview admission
field; removal of that duplicate verdict in `396e1419` missed this test.
`12e7b543` migrates its observation assertions while preserving actual submission,
deferred-state, frozen-request, no-reservation and unchanged-policy controls.
The earlier common-gate pass did not cover that specialist test.

Aggregate inspection has a related pre-existing boundary defect: it gathers
valid job views, but discards them if fresh host resources cannot be observed.
`317b0c1c` made that diagnostic optional only for fully collected studies.
Public controls reproduce valid pending and completed-uncollected jobs losing
their aggregate view; the automatic review function consequently exits before
retry or review. Individual job reads and direct collection still work.
This interrupts autonomous continuation without invalidating numerical results
or stopping already detached computation.

The repair addresses the responsibility itself rather than adding another
case-specific waiting rule. Existing archived-collection behavior is preserved.

## Validation

| Clean source | Python checks | Harness checks | Actual public chain |
| --- | --- | --- | --- |
| Main-based repair `d12b0bc0` | 74 passed, no skips | 7 selected checks passed | Original Worker/C request waits for host observation, then resumes, computes, collects and reopens. |
| Combined receiving `e67d96d8` | 76 passed, no skips | 7 selected checks passed | Same path passes with the newer numerical review/continuation interface. |

Both TypeScript builds and source-lifecycle checks pass. The harness selection
does not run the unrelated composition cases. The affected Python scope includes
the complete partial-study module, execution capacity and failure controls,
retained collection/history, selected measurement consumers and comparison
handoffs. The two extra combined checks belong to the separately received
numerical capabilities rather than this PR's base.

New public fault controls cover OS errors, invalid resource samples and observer
timeouts. They confirm no reservation during observation failure, no loss of
completed collections, and unchanged job/request identity after recovery.
Missing and malformed job-state files still fail before resource diagnostics;
the harness also preserves actual worker-loss errors.

The cross-language control calls the unchanged compiled harness function and a
real public Python Worker with one four-dimensional C calculation. On each
source it obtains an unavailable resource view, performs three review callbacks,
retains one original job/request, and collects exactly one result after the
observer recovers. The callbacks are scripted: this is a deterministic execution
integration test, not a live-model research or topological-phase qualification.

An initial new test incorrectly expected the later prepared-job review
acknowledgement on the older main base. That test assumption was corrected;
production review behavior was not changed to make it pass. Small scripts,
logs and original validation records are retained under work key
`fullchain-capacity-receiving-0cvhldan/repair-validation-20260929`.
Publication-gate and remote-head results are recorded separately after the
ordinary push; the checks above do not themselves claim a remote update.


## Real numerical-agent receiving

A fresh real `gpt-6-astra` / `max` numerical invocation on the published code
`d004b4c9` completes in 965.927 seconds (963.425 seconds within the recorded
DSH run). The public numerical role and compiled harness are unchanged. No
model replies, numerical results or scientific decisions are scripted.
The physical-only input is the zero-field toric-code Hamiltonian with its
benchmark name and expected answers withheld. No previous study or states are
supplied. Recognizing its stabilizer structure from the definition is allowed.
The task explicitly selects bounded development integration, not an unrestricted
scientific campaign. Its finite-scope and capacity settings are local test
choices, not repository defaults or production restrictions.

A local interpreter shim changes only the research worker's host-observation
function: it raises a controlled OS error for 180 seconds after the first job
is prepared, then restores the actual observer. It changes neither repository
bytes, inference, numerical computation nor another session's resources. The
connection omits an additional memory ceiling and explicitly permits one thread;
the test pool allows two threads and 4 GiB in aggregate.

During this interval the actual agent receives five successful aggregate
inspections containing valid job views and an explicit resource nonresult.
The first job remains prepared without a scientific rejection. After recovery,
that same request executes and is collected; its original byte binding and
all physical/policy inputs remain unchanged. This run retries within an active
agent turn. Automatic retries while the model is idle retain the separate
scripted Worker/C qualification above; this experiment does not claim to
independently exercise that distinct timing path.

The agent starts from the input's default 2x2 instance, then chooses subsequent
geometries, a sector and measurements. No follow-up size sequence or
model-specific measurement recipe is supplied:

| Experiment | Numerical scope | Retained result |
| --- | --- | --- |
| 2x2 periodic lattice | Complete unrestricted dimension 256 | Four lowest states near -8 and the next energy near -4; finite matrix checks pass. |
| 3x2 periodic lattice | Complete unrestricted dimension 4096 | Four lowest states near -12 and the next energy near -8; finite matrix checks pass. |
| 3x3 periodic lattice | Complete selected plaquette sector, dimension 1024 within physical dimension 262144 | Four lowest states near -18 and a within-sector separation near 4. The other 255 sectors remain numerically uncomputed. |

Three measurements return computed results: full local-region transition
algebras on the latter two systems and projected physical products on the 3x3
span. The agent compares short contractible supports with winding supports,
retains a size analysis and a sector analysis, and freezes an evidence-bound
initial assessment. The sector union explicitly retains absent global
coverage; the analysis does not promote its block gap to a measured global
gap. Its separate analytic stabilizer bound remains labelled analytic.
The study measures neither TEE nor S/T and does not establish a thermodynamic
extrapolation, a perturbed phase, a complete TQFT-data extraction, new model
construction or database admission. Those are not qualification claims of this
resource repair.

The run preserves three corrected invalid requests: an allocation above the
explicit thread ceiling, premature collection, and an attempt to supply frozen
submission settings again. They are operational errors, not numerical failures
or independent experiments. There is no `implementation_failure`; all four
persistent jobs (three solves and one measurement) succeed and are collected.
The remaining two compressed measurements execute directly. The agent also
makes repeated foreground polling calls during the outage; this records an
efficiency limitation of this episode, not evidence that the idle harness was
used or that another scheduler is required.

Independent public reopening validates 31 logical evidence files and the three
retained state frames in 0.316 seconds. It preserves the original input and
first-request bindings, precision, missing-sector scope and request errors.
The final ledger binding is
`8205f5d57d7cf5638bb8782fd815838418986a5c0346eaf6dedc0eb35838cbf1`.
No additional production repair is required by this experiment.

Evidence is retained under work key
`fullchain-capacity-receiving-0cvhldan/real-agent-20260929`: the original
`run-001` invocation, complete `retained-study` archive, operational job records,
fault/decision audit and validation results. The public exporter retains every
state once. The existing host-only study reference moves the original
invocation to this independent owner; scientific bytes and the worker ledger
are unchanged. Both public readers return the identical study after the old
C pool and invocation staging are retired. This removes 572,967,631 logical
bytes of staging while retaining the independent result; it is not a measured
physical disk-space saving. Qualified dependencies are reused. Reviewers and
future measurement consumers use the original public invocation or complete
archive; no unfinished job depends on the retired pool. Producing source is
recoverable at `d004b4c9`; expanded source and runtime caches can retire once
receiving/publication users end.
