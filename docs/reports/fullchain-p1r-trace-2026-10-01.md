# F-R3/F-R4: complete consumer trace and disposition

The baseline is merged main `2dd53d46`. The separate F-R2 input increment is
`b3cd8dc5`; this follow-through changes only operation-local readers in
`lattice.expressions`, `lattice_task` and `study_handoff`. It supplies the bounded
trace requested by the [theory packet](theory-p1r-owner-handoff-2026-09-30.md)
and informs the [joint implementation map](../design/fullchain-p1r-replacement-plan.md).
The numerical owner's supplied discussion section is received in its existing
[report](numerical-e2e-corrections-2026-10-01.md#numerical-contribution-to-the-joint-p1-r-discussion--2026-10-01).
Its reported Ising read measurements are supporting owner evidence, not
independently repeated results here. Theory's later documentation-only
`362409e7` agrees on these responsibilities; no additional theory implementation
is imported.

## Actual paths and selected changes

Nine existing controls exercise real finite ED entropy/modular observations,
retained MPS entropy, comparison, feedback, two-round continuation, revised
models, pause, incomplete feedback, and completed-step recovery with pending
jobs and prior errors. Both before/after selections pass. These are actual
Worker and numerical paths with scripted role choices, not live-model phase
qualification or a large-state performance campaign.

The trace follows the whole calls, including their child reads. It records
`Path.open` read calls and file sizes, not operating-system physical I/O or a
heap measurement. Counts inside nested calls overlap and must not be added
together as independent totals. The table gives the maximum reads for one
call within the same fixed selection:

| Public operation | Before | After | Maximum distinct paths, unchanged |
| --- | ---: | ---: | ---: |
| `prepare_comparison_task` | 67 | 64 | 64 |
| `reopen_comparison` | 44 | 43 | 43 |
| `feedback_inputs` | 48 | 47 | 47 |
| `inspect_episode` | 252 | 159 | 157 |
| `continue_completed_step` | 729 | 645 | 334 |
| `compare_quantity` | 0 | 0 | 0 |

The changes follow directly from the checked ownership boundaries:

- `read_task` parsed the manifest by reopening the path after reading its
  bound bytes. It now parses those same bytes with the existing exact-decimal
  JSON rules. The public file loader shares this parser; duplicate keys and
  nonfinite numbers remain errors.
- `reopen_proposal` had already checked and retained model bytes but loaded
  the file again to derive the physical input. It now derives from the checked
  bytes, preserving decimal expressions and the physical-only boundary.
- Both feedback readers first checked the complete lattice run, then reopened
  its task to obtain inputs already read in that operation. One private
  operation returns the checked result and inputs to these owning consumers.
  The public result, checkpoint behavior and serialized artifacts are unchanged.

There is no cache across operations. A later call must check current original
evidence again. Numerical binary validation remains with the numerical owner;
the trace records the same 56 numerical reopen calls and 689 read opens before
and after. Comparison calculations themselves read no new filesystem payload.
No timing improvement is asserted from these small profiled fixtures.

## Preserved state and scientific lifetimes

A lattice response records a scientific choice. A checkpoint records completed
worker units and request errors. A routing guide prepares the next isolated
role. DSH transport retains the invocation and attachments. A pending C job
belongs to its compute owner; a collected result can outlive that producer.
These are not duplicate records of the same proposition or lifetime. The trace
does not justify merging them, reintroducing dependence on retired producers,
or replacing independent numerical evidence checks with a shared cache.

The selected `run_loop` paths retain two proposer stops, one incomplete stage
and one numerical research pause. Five completed-step continuations retain
three frozen episodes and two deliberately incomplete stages. Revised models
continue to require their own checks and fresh numerical history; unselected
revisions and stops do not create numerical tasks. Research-only feedback
preserves the latest recovery source. These tests assert the relevant evidence
and actions, not only their status strings.

The broader affected selection passes **217 tests in 23.2 seconds**, without
skips: lattice interpretation, lattice program, study handoff, proposal-check
feedback and construction research. Existing changed-evidence, full proposal
binding, partial-artifact recovery, catalogue order and historical-resource
controls remain intact. The nine traced controls are a subset, not nine extra
distinct tests. Earlier parser-only qualification passed 163 tests; the final
selection supersedes it for the complete reader change.

## Receiving and remaining obligations

This closes the bounded F-R3/F-R4 responsibility-selection and demonstrated
reader-reuse work. It does not establish an all-input I/O benchmark, independent
numerical release, retirement of a runner, autonomous construction gain or
whole-P1-R contraction. Numerical methods' separate reopen probe finds
operation-local inventory/payload rereads; its small measured cost and distinct
validation purpose require that owner to select any further work. No such
change is made here.

Work unit `fullchain-p1r-matrix-uz2l5t7e` retains the trace scripts, before/after
records, focused logs and source census. Tests clean their transient fixtures;
the source branch and reused runtime remain the only source/environment owners.
The existing lifecycle inventory and physical newline-count convention give
458 sources /225,171 lines on main and 458 /225,327 after the consumer changes.
Do not add nested trace counts or treat the line increase as a science failure:
the unresolved release-scale decision is recorded in the joint plan.
