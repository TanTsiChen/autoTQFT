# Numerical size roles and low-energy ED requirements

The small dense controls in the
[first numerical round](deterministic-first-numerical-round-2026-09-08.md)
qualify finite observations and the execution path. They do not supply adequate
two-dimensional gap/GSD scaling evidence. This correction separates requested
scientific sizes from implementation checks and preserves the resulting
unfulfilled research requirements. It adds no eigensolver or lattice grammar.

## Executable correction

The numerical policy accepts an optional `first_round.size_plan`: an ordered
array of objects containing a positive integer `shape` and a `smoke` or
`spectrum` role. Shapes must be unique and match the physical model's spatial
dimension; smoke entries precede spectrum entries. Couplings and boundary
conditions remain fixed. The standalone preparation CLI reads this array with
`--size-plan`; the task still contains only the normalized physical model and
numerical policy. No target information enters size planning or analysis.

Without an explicit plan, the former baseline/+1/+2 sequence remains available
as smoke checks. Its observations remain in the archive but do not enter the
automatic scientific size series. Every requested spectrum size survives
preflight refusal or an execution limit. Reports and the standalone terminal
summary distinguish requested and computed spectrum counts and size coverage.
Two or more qualified spectrum points produce a raw series, never a completed
scaling assessment. The role label alone does not certify scientific adequacy.

All 65 focused Python tests pass across the first-round, numerical-program,
study-handoff, reference-study and numerical-input modules. The four added
controls cover unfulfilled larger sizes, explicitly labelled tiny spectrum
points without a scaling claim, run-budget exhaustion and invalid plans before
task creation. The first-round suite now contains 21 cases. The TypeScript
build and all 33 DSH cases pass. The seven composition cases include the actual
worker and scripted guide-following caller, without real LLM inference or
credentials.
Lifecycle, development-entry and validation-policy checks pass. This is
focused integration qualification, not a new whole-theory gate.

## Retained coverage control

External work key `scientific-size-coverage-jc558ect` retains a fresh study of
the unchanged original honeycomb proposal, its task/run artifacts, source
bindings, raw arrays and qualification summary. The integration working tree
is based on `dc2f13e3`; that base commit alone does not contain this correction.

| Requested shape | Role | Full dimension | Actual outcome |
| --- | --- | ---: | --- |
| 2-by-2 | smoke | 256 | Dense eigensystem and finite observations computed |
| 3-by-3 | spectrum | 262144 | Preflight dimension-budget refusal |
| 3-by-4 | spectrum | 16777216 | Preflight dimension-budget refusal |
| 4-by-4 | spectrum | 4294967296 | Preflight dimension-budget refusal |

Only the dimension-256 case ran. The control used dimension/cell/run limits
256/16/4, tolerance 1e-9, allocation ratio 0.1 and probe-element limit 1000000.
These are test settings, not production limits. The shapes deliberately exercise
unfulfilled requests; they are not an adopted sufficient research grid.

The driver froze with `size_coverage: incomplete`, three requested and zero
computed spectrum sizes, and `scaling_assessment: not_performed`. The scientific
series is empty; the smoke result remains accessible. Bulk gap and topological
GSD remain unassigned. The handoff successfully reopened all 12 bound files,
including the array archive. No original proposal or previous study was changed.

## Current hu source review

The contributor fork `liangdonghu/autoTQFT`, branch
`hu/lattice-numerics-architecture`, was checked at remote head
`24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d`. Its sole commit after the previous
`7c6329ed` audit fixes test subprocess project inheritance; it does not change
the solver or estimator findings below. Source inspection used immutable Git
objects without checking out or modifying contributor branches.

| Boundary | Inspected implementation and status |
| --- | --- |
| Low-energy method | The [eigensolve stage](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/library/ed/stages/eigensolve.md) specifies matrix-free iterative Hermitian solving per sector, requested states, restarts, residuals, locking and incomplete outcomes. The ED environment declares KrylovKit and LinearMaps. |
| General reusable solver | The [registry](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/library/ed/implementations/registry.toml) still marks generic matrix-free action, sectorwise Lanczos, reconstruction and multi-size campaigns `specification_only`, with empty entry points. The ED example index promotes no example. |
| Actual integration calculation | The [anonymous worker](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/harness/test/integration/planned_execution_summary.jl#L8) builds a binary occupation-diagonal density model. It either sorts the complete diagonal or calls `eigen(Symmetric(matrix))` for a dense representation, checking residuals. This is executable numerical work, not an exercised generic Lanczos implementation. |
| Resource planning | [Feasibility.jl](https://github.com/liangdonghu/autoTQFT/blob/24acc8ccd0fd9921d3e36d7e6fe5e3f1fb6f513d/lattice_numerics/harness/src/campaign/Feasibility.jl#L347) is executable and registered experimental. It includes a working vector, declared Krylov vectors, retained states, optional common-basis reconstruction, fixed overhead and a safety factor. Explicit estimates and measured smoke calibration cannot reduce declared storage floors. |

The estimator's default vector-storage formula does not automatically count
two sparse H matrices, sparse index arrays or construction buffers. An explicit
sparse implementation must supply those costs through a derived estimate;
the vector floor alone is insufficient. Its default work-unit proxy also does
not model a particular Hamiltonian action's term/connectivity cost. Method-
specific estimates and measured calibration remain necessary.

Hu's method-planning/runtime path permits external packages and run-local
implementations, as established by the earlier
[fork review](lattice-ed-fork-execution-review-2026-09-04.md). Specification-only
registry status does not mean such executions are impossible. The present
inspection does not claim to inventory uncommitted work or external run-local
programs; it establishes what this remote revision contains and what our
connected consumer actually runs.

## Consequence for the next numerical increment

The connected [`dense_reference.py`](../../prototype/autotqft/realization/dense_reference.py)
assembles a complete complex matrix and calls `numpy.linalg.eigh`, retaining
all eigenvectors and complete-matrix diagnostics. It is suitable for independent
small controls. At dimension 262144 the matrix alone occupies 1 TiB, although
one complex128 vector occupies only 4 MiB. Its resource ceiling cannot stand in
for a low-energy ED feasibility estimate.

The [numerical protocol](../design/first-round-numerical-protocol.md#memory-and-low-energy-state-coverage)
now records the approximately 32 GB planning scenario, two explicit sparse H
copies plus simultaneous vectors, phase-specific peak costs, matrix-free and
shift-invert differences, and state-window/degeneracy coverage. This remains a
numerical planning requirement, not a new lattice-contract field or an already
implemented budget estimator.

Qualify a low-energy consumer and its actual partial-spectrum coverage before
adapting the first-round screen and observation routines. The needed spectral
result includes candidate ground manifolds and exterior excited levels without
a target-selected state count. Residual convergence alone does not establish
that a degenerate eigenspace or the global lowest spectrum is complete. Use
scientific geometry/size requirements and measured resource costs to decide
which larger sizes to run, retaining unresolved requests. No large ED solve,
finite-size fit or phase conclusion was performed in this correction.
