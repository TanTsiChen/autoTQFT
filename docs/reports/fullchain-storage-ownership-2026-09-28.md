# Full-chain storage ownership and receiving

Date: 2026-09-28. Published base: `c802a207`.

## Decision and scope

PR #95 closed without merging. This delivery independently addresses its
full-chain responsibility: category references, construction-history input
registration, and task composition. The resulting contract is in
[lattice proposer storage ownership](../design/lattice-proposer.md#storage-ownership-and-task-preparation).
Numerical state retention, continuation ownership and execution isolation
belong to the separate numerical delivery in PR #98.

The demonstrated defect is repeated packaging of already retained inputs.
It warrants bounded producer/consumer changes, not a replacement storage
system. A role's independent input snapshot still has an execution and
retention purpose. Unchanged bytes alone do not make that copy disposable.

## Resulting path

- `lattice_program.propose` binds the complete existing category resource in
  each proposal revision. `study_handoff.reopen_proposal` checks that exact
  resource, its task manifest and the original publicly reopened category.
  Earlier embedded target assertions remain checked without archive rewrites.
- `construction_research.construction_inputs` composes retained research with
  the destination's existing resources. Exact payloads of the same file
  representation are registered once. Changed history indices retain their
  original bytes; version links, checks, failures and research denominators
  remain readable. Program recall does not depend on a history filename.
- Check feedback, numerical-comparison feedback and construction feedback
  compose values and then call the existing task writer once. The automatic
  driver no longer writes an intermediate `feedback-base`. Importing several
  completed research runs also writes only the final task, after validating
  all selected input views.
- Completed-step recovery checks output placement once at its entry, before
  writes or role launches, against the original step, selected source owners
  and existing role outputs. Read-only input composition does not silently
  drop that original-source protection.
- Prepared tasks and launched roles remain independent ordinary-file
  snapshots. Role-scoped resources and all scientific checks are unchanged.
  There is no new object directory, cleanup service, path-reference protocol,
  retention quota or numerical-state owner.

The category serialization change from #95 is intentionally not carried over.
The existing task producer and operator inventory still use the same encoding;
an actual proved-category control confirms the category, task and role have
the same thread binding. Filesystem clone helpers are likewise outside this
delivery; it has no dependency on PR #98's implementation.

## Measured scope

A four-round public-worker control compares the published registration
function with the new one using the same task writer and readers. A supplied
229,376-byte reference has the following counts:

| Round | Published task bytes | New task bytes | Registrations in each task, before / after | Retained principles |
| --- | ---: | ---: | --- | ---: |
| 1 | 463,006 | 233,370 | 2 / 1 | 1 |
| 2 | 472,075 | 241,324 | 2 / 1 | 2 |
| 3 | 484,150 | 252,284 | 2 / 1 | 3 |
| 4 | 499,230 | 266,249 | 2 / 1 | 4 |

Across the complete disposable workflow, copies of that unchanged reference
fall from 16 to 9. The remaining files belong to the original task, four final
tasks and four independent roles. Claims, decisions and dependency bytes
agree. Each variant preserves its own original records and all four versions.
These are logical file counts and bytes, not exclusive filesystem allocation
or promised disk recovery.

A read-only control over an existing proposal found 26,383,359 serialized bytes
with an independently retained 26,125,552-byte category input. Expressing the
same complete target through the existing resource binding requires 178,011
proposal bytes. The original archive was not rewritten. A committed
multi-revision control additionally verifies that proposal size does not grow
with this repeated category payload and exact category data remain readable.

## Validation and limits

- 201 affected Python tests ran in 20.988 seconds: 199 passed; two optional
  PDF-renderer/confinement controls skipped. The modules cover lattice
  proposal, construction research, handoffs, check feedback, operator inventory,
  research tools and independent checks. Existing assertions are retained.
- Four selected public controls passed: real complete-category intake, the new
  category-reference/operator-thread join, optional-diagnostic unavailability,
  and a two-round numerical/comparison/lattice-feedback loop. The category
  constructor/verifier produces actual positive evidence; target-reopening
  starts no backend. The numerical loop uses real tiny ED with scripted
  research decisions and retains `INSUFFICIENT_DATA`.
- TypeScript build and seven CLI/DSH integration controls passed. They execute
  real workers with scripted models, including lattice authoring/feedback,
  target-blind numerical execution and retained-state measurement. Nineteen
  unrelated cases in the selected files were not run. No live LLM experiment
  or new physical-phase qualification is claimed.
- Storage-specific controls cover complete-category references, rejected
  missing/substituted/conflicting targets, unchanged old embedded assertions,
  four-round history and failed-program recall, task movement/source removal,
  independent inodes, read-only feedback composition and changed-source
  rejection before collection publication, and recovery outside every declared
  evidence owner. Ledger, lifecycle and whitespace
  checks pass.

Post-commit review caught an output-placement regression in the first candidate:
after removing the intermediate writer, completed-step recovery could create
new files inside its original research owner. A public probe distinguished the
base refusal from the new successful continuation. Publication was stopped
before any remote push. Placement now belongs to the recovery entry, rather
than depending on a later task writer; a focused control checks refusal before
any write and retains ordinary recovery coverage. The first adverse test also
included unrelated prior fixture roots; it was corrected to the actual selected
owners. This is an explicit dependency boundary, not a global archive scan.

These checks establish the named transport and storage semantics. The ordinary
native Git publication gate remains required and its outcome belongs to the
PR. They do not qualify arbitrary autonomous research, a new category, a
physical phase, numerical release readiness or automatic scientific-data
deletion.

## Work-unit retention and handoff

- Evidence: committed executable regressions and this report; compact local
  logs and the before/after driver are under
  `WORK/fullchain-storage-q0tv8g1i`.
- Source/environment: this independent PR on `c802a207`; reuse of the existing
  qualified Python/numerical/Julia and DSH dependencies. No environment or
  credential copy is published.
- Validation/failures: the results, stopped pre-publication gate, repaired
  recovery-placement regression and explicit skips above; no scientific
  failure is converted into success or rejection by this change.
- Consumers: existing original research roots and the separate numerical
  delivery retain their owners. No receiver is asked to retire an existing
  archive. New task resources do not depend on a previous task's pathname.
- Temporary material: bounded tests own and remove their fixtures. No bulk
  cleanup, numerical-state deletion or automatic removal of prepared tasks
  occurs. Filesystem sharing and further snapshot-lifetime changes require
  their own demonstrated need and consumer review.
