# Numerical resource semantics: implementation and receiving handoff

## Decision and scope

Resource estimates describe the requirements of a scientific calculation. They
are not budgets, acceptance rules or process termination thresholds. Ordinary
correlation and structure-factor postprocessing runs directly. Actual execution
capacity and explicit study restrictions remain separate at the existing C
boundary. No new scheduler, daemon, admission service or agent role is added.

This receiving starts at published PR #53 head `116b1b83`. It implements the
four findings in the numerical session's resource-semantics audit: consumer
refusal thresholds, adaptive-window interruption, skipped waiting jobs, and
terminal refusal of overestimated requests. It also removes accumulated past
solver estimates from later measurement residency. Prior PR #53 fixes and
author history remain intact. Theory development is read-only and belongs in
a separate PR; the observed concurrent theory head is `c69eaa54`.

The preceding review request to add independent correlation admission is
withdrawn. Adding a second quota layer would repeat the underlying design
error. Historical review reports and results keep their then-current claims.
The controlling contract is [local resource planning](../design/numerical-input.md#local-resource-planning).

## Changes and boundaries

| Owner | Behavior after this change |
| --- | --- |
| Numerical planning, ED and DMRG | `memory_bytes` is a prior estimate. An estimate alone no longer refuses compilation, sector construction, a solve, native reference work or adaptive spectral-window growth. Exact physical checks, supported methods, double precision, selected state/dimension scopes and numerical quality checks remain. |
| Saved states and measurements | State loads and contractions do not spend a per-call quota. Measurement and correlation priors may be omitted. Original frame/column identities, individual source quality, parity diagnostics, history bindings and unavailable physical values are preserved. |
| Complete-calculation cost | A selected measurement/analysis reports `resource_estimate.calculation`: the maximum of its stage and known source-solve estimates. Its stage includes concurrently loaded states and required workspace. Sequential peaks are not added. Released theoretical solver workspaces are not accumulated as resident data. |
| C submission | Computed whole-job requirements include the driver and supplied context. Configured study/pool capacity and current host availability are distinct. An over-capacity estimate remains `PREPARED` with `memory_requirements_need_review`; it does not mint a terminal scientific or execution failure. |
| Existing research harness | Temporarily waiting jobs are reconsidered by resubmitting the same frozen plan. Requirements needing review are exposed to the numerical agent. Existing review cadence prevents repeated immediate model reminders. No job is replaced merely because capacity was occupied. |

Before dispatch, `submit(plan, memory_bytes=...)` may correct the requirement
estimate after inspecting its components or comparable measurements. C retains
the original request bytes and records revisions separately. The physical
model, method, solver parameters, source, thread settings and job identity stay
fixed. After dispatch the reservation is fixed. Reconnection and resubmission
consume no additional solve slot. Runtime estimate overruns remain observations;
they do not kill computation. Child-only thread environments and detached
compute ownership preserve independence from agent/network/provider lifetime.

The final entrypoint review found two additional integration defects. A default
thread selection compared two absent ceilings, raising `TypeError` before job
creation. The research-loop CLI also passed the numerical policy's memory prior
as execution capacity. Both are repaired: the default connection uses configured
pool capacity and resolves threads at submission; `--memory-capacity-bytes`
selects an optional separate operator restriction. A one-byte numerical prior
remains a prior through the public launcher and actual detached solve.

This does not promise an exact RSS upper bound. C arranges concurrent execution
using reservations and observations; it is not an OS memory-limit mechanism.
An arbitrary small revised estimate is not evidence that a large task fits.
Unknown historical costs remain unknown, and unselected future measurements
are outside a current estimate. Large measurements still need an appropriate
execution method; ordinary correlation postprocessing does not require a new
submission layer. The full-ket ED/MPS overlap route respects the declared
`max_dimension` scope and addressable indexing; ordinary tensor contractions
do not expand that ket.

The legacy small-system indexed-reference function retains explicit zero as
an opt-out; positive memory hints do not silently disable checking. Existing
mathematical domain and complete-denominator controls are unchanged. Optional
representation/cache choices can use a prior to prefer equivalent storage;
they cannot omit terms, lower precision or truncate the requested spectrum.

## Validation

At implementation commit `f359dda8`, all 515 selected Python tests pass with
the configured native runtimes; none is skipped. Coverage includes native iterative ED, all supported
local-space MPO controls, DMRG, retained measurements, sector unions, history,
scientific precision, public study consumers and actual detached jobs. All 18
DSH composition tests pass, including waiting-request retry and compute
survival after agent disposal.

New controls use actual small ED/MPS calculations. Very small priors and
omitted measurement priors preserve spectra/observables and original state
bytes. Changed growth estimates preserve requested native spectral results.
A real C task first waits under an overestimate, then executes after correction
with the same frozen request. Scientific nonresults, precision failures,
unsupported inputs and corrupted evidence still fail their owning checks.

Initial runs are retained: old refusal assertions failed under the intended
new semantics; one combined-process invocation selected incompatible PETSc
scalar runtimes, one selector named a nonexistent test module, and an initial
host invocation lacked the current Julia project. Corrected isolated module
runs and configured composition tests resolve those invocation failures.
Tests that used fake allocation refusals now exercise actual unsupported
contractions or explicit scope limits while preserving their source/failure
assertions.

An actual `gpt-6-astra` / `max` numerical agent completed 64 tool calls on the
same clean implementation head. It independently ran full ED and finite DMRG
on a four-spin, dimension-16 model with a one-byte memory prior. Ground energies
agree to double-precision roundoff; six measurements and five analyses completed.
One ED-only prefix request sent to an MPS measurement was correctly refused and
the agent corrected it. A read-only receiving audit reopened the results with
replacement solves and state-array loads forbidden: all 69 original files
remained unchanged. This is an operational calibration, not a new model discovery
or proof of a bulk topological phase.

The default-thread/capacity entrypoint fix passes all 30 numerical-job tests,
including a real submitted solve with omitted connection capacity/threads and a
one-byte policy prior. Full-chain E2E and final publication checks remain pending
at this source checkpoint and will be recorded before publication.

Local drivers, logs and failed attempts are retained under
`WORK/fullchain-resource-semantics-wnKY3OrV`. Existing numerical and DSH runtimes
are reused; no environment copies, credentials or machine-local configuration
are part of this PR.

## Numerical-session review

Review the existing owners rather than adding another resource framework:
[numerical consumers](../../prototype/autotqft/realization/numerical_program.py),
[ED](../../prototype/autotqft/realization/low_energy.py),
[MPS](../../prototype/autotqft/realization/mps.py),
[C submission](../../prototype/autotqft/realization/numerical_jobs.py),
[C execution](../../prototype/autotqft/realization/numerical_execution.py), and
[the harness](../../integrations/dsh/packages/bundle/src/run-surface.ts).

Confirm that estimates have useful major components and stage lifetimes, that
real supported-method/precision constraints remain, and that missing resources
or evidence never becomes a phase verdict. Calibrate materially inaccurate
components when actual work exposes them; precise peak prediction is not a
separate release prerequisite. New numerical capabilities remain owned by the
numerical session, with full-chain receiving public consumers and feedback.
