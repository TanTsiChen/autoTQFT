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

The implementation was followed by entrypoint and actual-agent qualification
through 2026-09-20. Later read-only theory checkpoints observed `2e5e151a`
and `c004cdd1`; none of that session's new source or coordination changes is
imported here. The numerical owner's source remains at `116b1b83`, with its
local reports and coordination edits preserved separately.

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

The default-thread/capacity entrypoint fix at `599556d4` passes all 30
numerical-job tests and 73 study/handoff tests. This includes a real submitted
solve with omitted connection capacity/threads and a one-byte policy prior.
A second actual `gpt-6-astra` / `max` numerical agent runs through that corrected
public research launcher on the clean fix commit. It completes 62 tool calls,
both ED and finite DMRG, five measurements and four analyses in 463.653 seconds,
with zero tool errors. The trusted connection keeps the pool's 1 GiB capacity,
resolves two threads per job, and preserves the one-byte policy prior. Its
55 original files / 3,893,292 bytes reopen unchanged, with new solves and native
state loads forbidden. These are controlled small calculations, not production
capacity defaults.

The fresh full-chain E2E on clean `f359dda8` is a **targeted, constrained
integration regression** for the resource-semantics changes. It runs
independently of the later entrypoint correction. Its task explicitly asks for
finite low-energy, local-correlation and pure-state entropy evidence; it does
not ask the numerical role to complete a representative autonomous TQFT
identification study. The retained inputs and driver establish these limits:

| Input or control | Actual scope |
| --- | --- |
| Category and lattice research | Known verified rank-four category calibration; a known construction is permitted. The lattice proposer selects the familiar toric-code Hamiltonian and labels its prior knowledge. |
| Numerical question | Low-energy, local-correlation and pure-state entropy evidence; no target category or expected observable values supplied. |
| Explicit numerical scope | `max_dimension=1024`, `max_cells=16`, `max_runs=3`; these constrain this regression, not ordinary scientific studies or production. |
| Resource configuration | A 1 GiB numerical prior and a separate 2 GiB execution pool; the prior is not a refusal threshold. |
| Continuations | `--max-rounds 0`, `--max-research-rounds 1`, `--max-check-rounds 2`: one numerical study, no additional numerical-study round, and one shared construction-research continuation. |

The numerical role completes unrestricted 2x2 ED and exact flux-free-sector ED
on 2x3 and 3x3, with solved dimensions 256, 128 and 1024. Ten measurements and
seven analyses include five correlation/structure-factor analyses, local-region
tests and ordinary entropy comparisons. The two larger spectra remain
sector-only numerical evidence; an analytic complement is recorded separately.
There is no DMRG in this nine-role episode. The two separate ED/DMRG agent
regressions above must not be attributed to it. No thermodynamic extrapolation,
TEE, MES, S/T or chiral-central-charge measurement is claimed.

All nine actual role sessions complete in 5,556.004 seconds, including the
automatically requested construction-check/feedback continuation. The numerical
role makes one corrected invalid JSON-selector request; the other roles have
no tool errors. The independent comparison retains finite support, insufficient
data, competing explanations and analysis sensitivity separately.
The construction check identifies a scalar-phase defect in a proposed logical-
distance argument; the lattice proposer records its correction without claiming
that the successor has already been independently checked. It then chooses
`stop_kind=pause`, retaining the candidate and all evidence, with no construction
continuation left. This is an operational pause within the configured scope,
not evidence of unconstrained scientific completion or a negative phase verdict.

This regression qualifies the exercised handoffs and repaired resource behavior.
It does not establish autonomous selection of useful larger ED/DMRG sizes,
converged topological observables, or a numerical identification of a low-energy
TQFT. A representative scientific E2E remains separate work under the existing
research loop: select observations that discriminate the remaining hypotheses,
increase size or improve the method when scientifically useful, and preserve
inapplicable measurements, refutations, alternatives and insufficient evidence.
Neither correlation output nor a successful process closes that obligation;
no fixed list of measurements or favorable phase result is prescribed.

The whole completed episode reopens through the public readers with new solves
and native-state loads forbidden. All 2,236 original files / 128,380,847 bytes
remain unchanged, the regenerated report is byte-identical, and all source/model
bindings and target-blind numerical inputs are checked. This is a fresh E2E on
`f359dda8`; the later launcher fix is separately exercised on `599556d4` above.
Do not describe the old episode as a fresh experiment on a subsequent commit.

The first native publication gate at `5addd6cf` found stale numerical entries
in the boundary registry: they still required the removed memory-refusal
branches and had not registered the separate connection-capacity option. The
registry now describes requirements, actual execution capacity and retained
measurement scope consistently with the implementation. Stable entry IDs and
unrelated theory boundaries are preserved; no gate is skipped or weakened.

The publication candidate adds qualification, documentation, task records and
these numerical boundary-registry corrections after `599556d4`; numerical code
and scientific-role instructions are unchanged. The normal Git pre-push hook
runs G0/G1 on that exact clean commit.
The PR records its outcome, the remote SHA and the subsequent read-only E2E
reopening on the published consumer. Numerical-session review remains a separate
handoff; this update does not merge the PR or declare a new physical result.

Local drivers, logs and failed attempts are retained under
`WORK/fullchain-resource-semantics-wnKY3OrV`. Existing numerical and DSH runtimes
are reused; no environment copies, credentials or machine-local configuration
are part of this PR.

The temporary entrypoint-fix checkout is removed after integration and after its
workers finish. Its commit remains in Git; the existing runtimes are reused and
the small drivers, logs, receipts and original scientific results remain outside
the source checkout. No other session's worktree or local records are cleaned
as part of this receiving.

## Numerical-session review

**Post-merge update, 2026-09-20:** numerical-session independent review at
`cfcd38ee` is complete, with 517 numerical/job tests, two selected harness
controls and an additional actual DMRG-to-TEE execution probe passing. The
[review comment](https://github.com/TanTsiChen/autoTQFT/pull/53#issuecomment-5747949219)
reports no new must-fix regression and preserves the heavy retained-measurement
execution boundary. PR #53 merged at `4dd16688`, including the final
documentation/comment clarification `bc66e577`. The next scoped numerical
actions are in [the roadmap](../ROADMAP.md); this does not upgrade the original
constrained E2E into a general autonomous-research qualification.

At the original handoff, merge awaited numerical-session independent review.
The receiving report then available covered `116b1b83`, before the following
increment through `cfcd38ee`:

| Commit | Review subject |
| --- | --- |
| `f359dda8` | Requirement/capacity separation, numerical consumers and waiting-job continuation. |
| `599556d4` | Default thread/capacity handling at public research entrypoints. |
| `5addd6cf` | Qualification evidence, documentation and coordination records. |
| `cfcd38ee` | Numerical boundary-registry alignment; no new numerical algorithm. |

The full-chain closeout inspection found no additional actionable defect in
the reviewed estimate/capacity, retained-source or continuation changes. It
identified the misleading E2E scope wording corrected above and a stale harness
comment about submission, corrected to describe same-request retry. This is
full-chain review, not numerical-session acceptance. The clarification leaves
scientific execution unchanged and retains the original test artifacts.
Numerical-session review must name its reviewed commit and findings; passed
full-chain tests and remote checks do not replace it. That pre-merge review
requirement is now satisfied by the separately recorded review above.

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

Review in this order:

1. Trace the public research launcher, plan and submit boundary: prior estimates,
   configured capacity, current availability and explicit restrictions have
   different meanings. An omitted thread ceiling must remain valid.
2. Check complete-calculation accounting using the actual representations and
   stage lifetimes. Unknown history and unselected future work stay explicit;
   released workspaces do not accumulate as resident storage.
3. Check adaptive state-window coverage, saved-state identity and measurement
   precision through the existing numerical owners. Removing a resource refusal
   must not remove a physical or quality check.
4. Check unchanged-request waiting, estimate correction and detached execution.
   Do not restore per-analysis quotas or turn cost uncertainty into a physical
   rejection. Frozen older drivers retain their recorded implementation;
   completed evidence is not rewritten under the new semantics.
