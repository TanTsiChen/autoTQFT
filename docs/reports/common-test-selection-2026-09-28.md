# Common scientific tests and explicit program regressions

## Scope

This change organizes the common development checks while retaining the
existing regression tests and mathematical predicates. Its base is main
`5ff726a2`. No scientific implementation, solver, verifier, lattice contract,
runtime research policy or native Git hook is changed.

The shell gate remains the sole executable sequence. It selects individual
Worker/method tests for ordinary pushes and accepts
`--theory-regressions` to execute the complete two modules instead. Both modes
run the same other mathematical kernels and common joins. The parameter does
not select every theoretical experiment and cannot disable common checks.
Unknown options fail before any test, and test failures propagate.

The [governance](../REPOSITORY_GOVERNANCE.md#gate-applicability-contract) owns
when affected tests are mandatory; the [operating guide](../INSTALL_AND_OPERATE.md)
owns invocation. This report describes the coverage change and its limits, not
a second command inventory or an automatic dependency selector.

## Why change the selection

The old gate ran both whole mixed program modules on every push. At the
measured PR #95 head `0ee32344`, 43 Worker tests took 519.324 seconds and
39 method tests took 1093.799 seconds, within a 2390.014-second push. Their
specialized constructions, full matrix proofs, coefficient/splitting controls,
comparison, revision and reuse combinations are valuable scientific tests.
Adding them to a public-interface file had also added them automatically to
every unrelated push.

The receiving baseline has 43 Worker and 40 method tests. These counts describe
that baseline, not a count lock or an assurance metric. Earlier timing does not
measure the new selection. The remaining mathematical kernel was not removed
to achieve a runtime target.

## Preserved coverage

All existing test methods, fixtures and assertions in those two modules remain.
The Worker test file is unchanged. The method module adds a compact complete
matrix control; the original broad matrix, C7 and native-method batteries
remain executable through their original entries and the expanded option.
The existing class-method syntax trees are compared against the base during
this receiving review to detect accidental deletion or changed assertions.
This is a one-time review, not a new source/count-lock framework.

Every other pre-existing scientific entry in the shell gate and all three
Julia kernel bodies retain their scope. This includes exact arithmetic,
fusion rings, matrix equations, completeness, SAT identity, representation
controls and exact matrix equivalence. A matrix validity check does not replace
identity/equivalence or independent verification.

| Common responsibility | Selected evidence |
| --- | --- |
| Public Worker | Actual requests, advertisement, module entry, complete parameter denominators, typed failures, retries, manifest accounting and isolated operator access. |
| Method research | Real scalar verification/counterexample/revision, execution grants, optional feedback reads, refused input recovery, complete attempt accounting and confined execution. |
| Native complete matrix | Known rank-four Rep(A4), with genuine multiplicity two, traverses generated method execution, the actual complete verifier, feedback, retained category export and the actual lattice reader. Zero-F and zero-R inputs are disproved; only the original positive enters category handoff. |
| Coherence and independent mathematics | Existing scalar wrong-associator hexagon and pentagon controls remain selected, alongside the unchanged independent matrix-equation and Julia kernels. Zero-coordinate negatives alone do not establish coherence-check coverage. |
| Category and physical interpretation | Real verified category/task receiving, optional diagnostic unavailability, original-subject integrity, distinct physical predictions and the finite-lattice limits of genus predictions. |
| Physical model | Explicit local spaces/cutoffs, interacting tensor products, fermionic reorder signs, nonuniform complex couplings and a fresh numerical process using only the physical input. |
| Numerical evidence | Real tiny ED, spectral completeness and state precision, union/state-source attribution, actual finite entropy subtraction, target-aware size comparison and evidence preservation. |
| Information and research decisions | Default target withholding and explicitly informed histories, alternative assessments, checked revisions, two-round continuation and operational stopping. A mechanism counterexample is distinguished from a failed source-conformance claim. |
| Jobs and storage | Compute survives submitter loss; a prepared job can run after capacity returns; original ED source files are checked at collection; text-only history does not invent missing states. |

Existing operator controls already ran tiny dense ED indirectly, but their
category join is a transport fixture. The explicit category and numerical
controls above state their own scope; neither a mocked join nor a process exit
is represented as complete scientific qualification.

The compact matrix control uses a known symmetric representation category,
not a newly found category or a modular TQFT. Its identity remains uncomputed;
the lattice reader receives it with physical interpretation explicitly
unavailable. Original proof bytes remain unchanged across subsequent negative
attempts and reads, and read-only receiving is forbidden to start a backend.

## What remains specialized

The complete mixed program suites still cover detailed family dispatch,
products/subcategories, coefficient images, optional splitting certificates,
selected NF/NFR equivalence and partitions, large selected inputs, and native
method revision/reuse. Shared changes to their semantics or dependencies
require the affected full regressions and consumers. Constructor, completion,
verifier and identity owners retain their further mathematical tests.

High-rank/genuine-multiplicity performance, independent kernel qualification,
all numerical estimators and their adverse accuracy cases, native MPS,
real CLI/DSH composition and actual-model research keep their existing
affected-interface or release obligations. The ordinary selection does not
qualify all of these. Missing dependencies/skips must be reported with scope;
they are not successful native or agent checks.

Useful original regressions are not discarded merely because they are outside
the default selection. Repeated fixture names are not evidence of redundant
mathematics. A shared exact-value or evidence change may affect several
scientific owners; file paths alone do not select adequate testing.

## Review and validation

The hook controls exercise the actual shell with recording interpreters to
check default versus expanded selection, preservation of the other common
calls, unknown/help options and failure propagation. Those recorders test
dispatch only; real scientific execution is validated separately.

Qualification must run the complete two program modules, the actual common
selection and its physical/numerical consumers, and the unchanged native-hook
boundary on the candidate head. Record actual source revisions, outcomes and
skips rather than infer a pass from the earlier timing audit. Actual CLI/DSH
controls use their qualified environment and a scripted model; this task does
not require paid inference or claim autonomous research performance.

Per-run logs and actual qualification outcomes accompany the PR. No test-count,
elapsed-time or peak-memory target substitutes for scientific coverage. The
change introduces no scheduler, cached gate bypass, path selector, environment
downgrade, historical-data conversion or new test framework.

### Executed receiving checks

Implementation commit `2e7f2b51` passed the following checks in the qualified
Python/Julia environment:

| Check | Result |
| --- | --- |
| Selected nonnative public controls | 57 passed, no skips; repeated successfully from the gate's `prototype` working directory with its import path. |
| Selected native controls | 4 passed, no skips, 130.773 unittest seconds; includes the new complete multiplicity-two handoff. |
| Complete Worker and method modules | 84 passed, no skips, 1800.089 unittest seconds. This includes all original tests and the added public control. |
| Actual CLI/DSH receiving | TypeScript build and 7 selected scripted-model controls passed; 19 other cases were not selected. Covers accounting, lattice authoring, blind numerical execution, sector unions, historical states and operator advertisement. |
| Selection and preservation | Shell syntax, native-hook/scope controls, lifecycle inventory and diff checks passed. All 43 pre-existing method/class-fixture syntax trees match the base; the Worker file and Julia kernel are unchanged. |

These scopes overlap; their counts must not be added into a unique-test total.
The documentation closeout adds only this record and writer-owned task records.
The ordinary native-hook result is recorded on the PR for its final pushed head.
No actual-model research or full release qualification is claimed.

A final dependency probe reproduced that the new common job controls need
`psutil`, previously declared only in the optional numerical installation.
Its existing `7.2.2` pin moves to `requirements.txt` and the direct-dependency
check, without changing the qualified runtime used above. This declares the
shared observation dependency without requiring PETSc/SLEPc or TeNPy. The
first publication attempt was stopped before pushing to correct this omission;
it is not recorded as a scientific test failure or a completed gate.

At closeout the separate theory worktree had advanced to `92d67539`, including
its own matrix-assurance split. That unmerged increment and its mathematical
changes are not received by this PR. Its later integration must review the
common matrix selection against the newly separated tests while preserving
their stronger controls and avoiding redundant public paths. The full-module
option discovers the tests in whichever reviewed source is being checked.

### Theory receiving on the later refactoring base

The receiving merge joins published main `c802a207` with theory `74b8ad4c` on
`refactor/theory-matrix-closeout-20260922`. The remote main ref was checked
directly before receiving. Later theory constructors, verification, evidence
and original-reader changes remain intact; this is not full-chain acceptance
or remote publication of those theory increments.

The existing theory control
`test_complete_matrix_worker_proofs_and_negative_feedback` replaces the new
compact public fixture in the common selection. It covers complete NF and NFR,
missing-input feedback and revision, retained exact proofs, unknown identity,
actual lattice task/worker reads, and invertible wrong-F/wrong-R examples
rejected by pentagon/hexagon. The separate coefficient/splitting/reuse test
retains the zero-coordinate negatives and all its existing cases. This avoids
a parallel 67-line public chain without deleting an independent proposition.
The complete Worker and method files, including all 54 current method tests,
and the Julia common kernel are byte-identical to the theory base.

Actual receiving uses the common program/consumer block extracted directly
from its shell owner, on one reused frozen copy of the combined source:

- All 32 selected Worker/method controls pass without skips in 154.659 s.
- The 29 shared-consumer controls initially have three failures caused solely
  by the receiving environment's missing `psutil`. After that run exits,
  installing the already declared `psutil==7.2.2` and rerunning this block
  passes all 29 without skips in 11.809 s. The matrix block is not rerun.
- Shell dispatch/default/expanded/failure controls, environment contracts,
  lifecycle, 74 reference bindings and 20 privacy self-tests pass. The
  `igraph` dependency and direct Kac intake are preserved alongside `psutil`.

`WORK/theory-pr97-receiving.7vAwuD` retains the small launchers, source delta
and original/successful logs; the temporary source is reused from the previous
completed unit, then moved recoverably to local trash after all owned tasks
exit. Empty scratch is removed. Full program regressions, complete G0/G1, CLI/model research
and release qualification are not rerun or claimed. The census becomes
448 executable files /212,137 lines: net +164 over theory `74b8ad4c`, not P1-R
physical contraction. Pending theory receiving and the whole-responsibility
replacement plan remain open; no new framework or mathematical predicate is
introduced by this synchronization.

### Theory semantic review of the coverage proposal

The full-chain working draft `common-test-coverage-plan-2026-09-28.md` is
reviewed read-only against theory source **`cb964840`**. Its baseline is
`5ff726a2`; the draft describes proposed responsibilities, not a new accepted
selection. The principles agree with the current theory chain: select complete
scientific propositions and real consumers, preserve independent mathematics,
and distinguish a failed presentation from unavailable computation. Its
whole-module default is historical: the published selection and the theory
receiving above already address that organizational issue. This review does
not reopen the gate design or authorize further exclusions.

The current shared method control checks complete genuine-multiplicity-two
NF and NFR, missing-coordinate feedback and revision, exact retained subjects,
unknown identity, and actual category/task/worker reads. Its altered F and R
blocks remain invertible and preserve units; the asserted failures are the
pentagon and matrix hexagon, not merely shape or singularity. Optional
coefficient/splitting/reuse cases remain a separate scientific obligation.

The independent matrix-polynomial controls still compare the production path
join with complete Cartesian equations, including noncommutative fusion and
multiplicity three, unit positions and relabelling. They are not replaced by
the integrated method control. The fixed native kernel retains equivalence,
based-ring and completeness assertions, including the new fusion-stabilizer
counterexample. Complete validity does not discharge any of those identity
or completeness claims. Runtime failures remain nonresults; unavailable
optional interpretation does not erase a complete category or excuse changed
required evidence.

No actionable theory coverage gap was found in this bounded comparison.
No executable selection, assertion, tolerance, scientific predicate or
other-owner file is changed. The [combined-source qualification](theory-incremental-receiving-2026-09-24.md#combined-source-m3-qualification--2026-09-28)
records actual execution separately. The review does not qualify every
specialized experiment, live-model research, numerical method, independent
receiving or the whole release. Full-chain can reconcile its older draft with
this implemented source and the recorded receiving boundary, without creating
another coverage inventory or duplicating the matrix consumer.
