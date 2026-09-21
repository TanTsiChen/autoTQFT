# Retained-state measurements through the existing execution tool

The numerical increment on merged main `4dd16688` lets selected expensive
measurements reserve their future workspace through C after their source
solves have completed. The scientific measurement implementations, original
state coordinates, precision and interpretation remain shared with direct
measurement. This closes the execution gap observed during the PR #53 review;
it does not add a phase classifier, numerical algorithm or scheduler.

## Implementation and scientific boundary

`estimate_measurement` takes ordinary measurement parameters. ED uses its
existing frame/workspace estimate. Native MPS entanglement, TEE, MES and
mapping actions use the same cost formulas as their contractions, with saved
bond dimensions and retained operator/storage metadata instead of loading
the states. A fresh job does not inherit the research process's allocator
history; its text context and native workspaces are accounted separately. Estimates arrange concurrent work with spare capacity; they are
neither scientific selection rules nor process termination thresholds.

`submit(measurement=...)` freezes the selected request, its original text
evidence and only the needed binary archives. C streams file inputs instead
of constructing archive-sized byte strings in the research worker. Its
existing reservation, waiting, observation, review, control and collection
mechanisms serve both solves and measurements. A returned job identifier is
an execution handle; it never identifies a physical state or sector column.
The harness retries the same temporarily waiting job. Collection imports the
producer's unchanged scientific JSON into the ordinary measurement catalogue,
without another solve or solve-slot charge. Cancelled/failed jobs provide
operational evidence, not a new measured quantity.

The saved-source reader was moved to the existing resource-reading owner so
the numerical compute closure need not import category/proposal machinery
merely to read a bound array. Low-energy archives retain their manifest and
physical definition along with their states. The handoff reader checks the
original execution and measurement bindings; historical states and incomplete
research contexts keep their existing interfaces. Small saved-matrix overlap
and correlation postprocessing remains direct. Native products, variance and
trial-comparison dispatch are outside this selected heavy-measurement scope;
their existing direct tools remain available.

## Dynamic qualification

Evidence is retained under `WORK/numerical-p1-measurement-i618bcsa`.
The initial frozen source is recorded by its base and patch digest in
`source-record.json`; later focused controls retain their separate logs.
No reference Hamiltonian or MPS archive is overwritten.

| Control | Checked behavior |
| --- | --- |
| ED contraction while the pool is occupied | The same job waits, reconnects and completes; entropy equals direct measurement, without another eigensolve. |
| Historical ED measurement with zero new-solve allowance | Original frame reuse, complete collection and downstream reopening succeed. |
| Actual finite DMRG followed by native TEE | Preflight does not deserialize MPS; C performs non-prefix rearrangements; direct and persistent contractions agree and the source archive is unchanged. |
| Two actual MPS candidates, MES and saved-basis action | Original candidate metric, retained search alternatives and saved coefficients survive the persistent path; results agree with direct measurement. The symmetry-breaking control makes no intrinsic-order claim. |
| Joint charge/momentum-sector ED union | Measurements retain the original selected columns and sector evidence without a bookkeeping anchor. An explicitly stopped second measurement adds no scientific result. |
| Native file input | Preparation streams the source; subsequent changes to the original file do not change the frozen compute input. |

The initial frozen implementation `c3a9ce7f` passes all 354 tests in the eight
affected Python modules and four selected DSH controls, including actual
persistent reconnect and unchanged-job retries. Together these take 184.19
seconds, with maximum child-process RSS 323,584,000 bytes. All Python controls
run with the complete runtime; 15 unrelated DSH controls are deselected by the
explicit test-name filter. The same frozen implementation passes G0/G1 in
384.21 seconds, with maximum child-process RSS 2,770,092,032 bytes.

Earlier development failures remain recorded: a retained-MPS mismatch lost
its specific diagnostic, and low-energy archive staging omitted required
metadata. Both are corrected before final qualification. Launcher attempts
without the configured runtime/PATH remain environment failures. Native
libraries receive two threads for these small correctness controls;
production allocation remains chosen per C job.

## Review and next boundary

The implementation reuses one job lifecycle and one scientific measurement
path. No new role, management layer, per-model policy, mandatory measurement
stage, target disclosure, precision change or estimate-based refusal was
introduced. Development corrected missing compute dependencies and incomplete
low-energy archive staging. Actual-role receiving then exposed a manifest
schema omission for the existing measurement job keys; `0011bf3d` corrects
that boundary and adds actual-harness finalization coverage.

[P1-2 through P1-4 receiving](numerical-p1-judgment-closeout-2026-09-20.md) is
now locally complete: actual Hu honeycomb-boson decisions, independent
same-state measurements, original history/report/comparison/feedback, fresh
scripted finalization and corrected-source G0/G1 pass. The original actual
role's failed final manifest is retained unchanged; successful receiving does
not relabel it. Existing Hu-model and separate TEE/MES/S/T controls are reused
at their qualified scopes. Owner acceptance and remote publication remain
separate from this local capability closure.
