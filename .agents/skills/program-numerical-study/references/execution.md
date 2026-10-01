# Persistent execution, estimates and scientific supervision

Estimate requirements for the complete finite calculation: H, geometry/size,
ED/DMRG settings and selected measurements/postprocessing. Use the maximum
simultaneously resident data and workspace across stages, plus headroom;
sequential solving and analysis peaks do not add. Include states or process
workspace that actually remain resident, and update the estimate as the work
changes. Use it to arrange heavy tasks through C; routine lightweight analysis
needs no separate quota. An estimate overrun alone does not justify stopping
or refusing work. See the
[resource contract](../../../../docs/design/numerical-input.md#local-resource-planning).

Connected experiments report `execution_resource_estimate`, including the separate C
driver and supplied text context. Later measurements/analyses report
`resource_estimate.calculation`: the maximum of their stage and the known source
solve estimates, not their sum. Unknown historical estimates stay unknown.
Future observations that have not been selected are outside that cost scope.
The separate research agent is outside the C job. Live process RSS may inform a
later stage's resident baseline; released prior solve estimates are not added.

`create_experiment`, solver and measurement `memory_bytes` fields are prior estimates, not
limits. Measurement and correlation estimates may be omitted. Small priors do
not refuse contractions, shorten an adaptive spectral window or change the
model. Explicit method, state-count, dimension and solve-count scopes still
apply. ED/MPS overlap uses the declared `max_dimension` for its retained ED
coordinate count; ordinary MPS contractions do not. Keep a failed/unsupported representation
separate from a scientific conclusion or a lightweight correlation calculation.

Use synchronous `run` only for bounded experiments. A tool timeout or cancelled
request does not acknowledge that computation stopped, and plugin disposal
terminates its worker. A worker ledger is not a solver checkpoint.

When `describe.persistent_experiments` is true, trusted preparation has connected
this research context to a local C pool. It has not selected any experiment.
Use `submit` with a known `experiment_id` and optional threads, memory, wall-time estimate
and review interval. The submitted instance, solver options, source and job
thread settings are immutable. Before dispatch, a `PREPARED` job may be
resubmitted with a corrected `memory_bytes` requirement, supported by inspected
cost evidence. This reuses the same frozen scientific request and records the
revision; it does not grant more physical capacity. After dispatch the
reservation is fixed. A subsequent experiment can make different choices.
Use the job's recorded thread allocation. C sets each compute process's thread
environment before numerical libraries load; changing the agent's environment
does not resize a prepared job. See the
[parallelism boundary](../../../../docs/design/numerical-input.md#parallelism-and-lifecycle).
For a retained-state measurement with substantial workspace, use
`estimate_measurement` with the ordinary `measure` parameters, then pass that
same request as `submit.measurement`. ED measurements and native MPS
entanglement, TEE, MES, mapping actions and energy variance use their existing implementations.
Preflight reads saved dimensions/bonds and archive metadata without loading
the states. Variance planning also compiles the physical MPO, with compiler
progress; the potentially long double-MPO contraction runs in the detached job.
Collection adds the producer's unchanged measurement; it does not
solve again or consume a solve slot. Small postprocessing, including overlaps
of saved MES matrices and correlation analysis, stays direct.

Use `inspect`, `progress`, `control` and `collect` with a submitted `job` or solve `experiment_id` identifier;
`inspect` without one lists this context's jobs and numeric resource view.
No tool accepts paths, supplied code, arbitrary stages or another task's jobs.

A session can end pending. The trusted launcher can restore its checkpoint
with `--numerical-context` into a fresh run root under the same task. This
preserves unsubmitted experiments, completed attempts, measurements and size analyses;
read their original resources before selecting further work. Restoration
also exposes inherited request errors through `describe.prior_request_errors`;
they are historical failures, not additional errors in the current worker.
For a large JSON result, `read` accepts `json_path`, an explicit list of object
keys and array indices, such as `["quality"]` or `["costs", "operator"]`.
Inspect the energies, coverage, precision and cost fields relevant to the
question without paging through unrelated native iteration history. The
selected value retains the original resource binding and complete pagination;
raw whole-resource reads remain available for a deeper audit.
The C connection
alone restores submitted job identities, not the complete research context.
An unfinished C job also requires the same trusted connection. Inspect
or repeat `submit` for that same job to reconcile; never create a replacement
because the acknowledgement was lost. A deferred `PREPARED` request is not
queued. The existing harness retries it when resources were temporarily
unavailable; a restored session can also repeat `submit`. Do not spin on
submission. Keep the same task, experiment and C connection while waiting;
temporary occupation is not a reason by itself to shrink the physical study,
lower precision, change methods or reject a candidate. A pending checkpoint
retains this work for a later research turn. Collection preserves the complete
original output. Failed or
cancelled jobs remain operational nonresults and allow independent follow-ups.
`memory_requirements_need_review` is a pending estimate/capacity question, not
a terminal refusal. Inspect components and measured analogues, correct an
overestimate when justified, or retain the task for a suitable execution host.
An unchanged `waiting_for_resources` observation also needs this review: compare
the selected requirement, authorized capacity, competing reservations and host
headroom. A conservative estimate above observed headroom does not prove that
the calculation is physically infeasible. Do not lower an estimate merely to
fit; use the actual representation, workspace lifetimes and comparable completed
jobs, retaining spare capacity and the original scientific settings.

Collect every submitted job's result or operational nonresult before freezing
analysis. This is an evidence-completeness requirement, not an obligation to
wait indefinitely for a submitted calculation. If useful independent work is
exhausted and no credible release condition is known, decide whether to review
the requirement, seek a suitable allocation, or defer that unstarted attempt.
For explicit deferral, withdraw the unstarted attempt with
`control(action="stop", review_notes="...")`, then `collect` its
nonresult. Retain the missing scientific evidence in `limitations` and the
concrete continuation in `next_questions`. Completed states and observations
remain usable; a later study can select the deferred measurement from them.
Deferral neither refutes the candidate nor substitutes for a feasible necessary
calculation that an erroneous estimate is obstructing.

Review initialization promptly after submission: read allocation, driver/stage
movement and numerical output, not just process liveness. `progress` paginates
numerical events; use `next_offset` to investigate the relevant intervals,
including earlier stages when needed. The bounded `inspect` tail is a preview.
For a completed job, start with its retained quality, diagnostics and measurement
results; investigate iteration logs for a specific question or anomaly. Complete
log retention does not require reading every page into the agent context, and
draining logs is not a prerequisite for collection or scientific assessment.
Inspect residuals, expansions, counts,
method movement and resource use. Native candidate residual samples are not
full-frame convergence or coverage checks. Unparsed lines stay in operator
logs; missing diagnostics cannot imply successful initialization or convergence.
The existing run harness follows up when C reports a due review or an
uncollected terminal job. It polls operational state while the agent is idle;
it never records an assessment for you. Review waiting and running work on time
even without new output. Reassess elapsed waiting/computation time, requirements,
scientific value and useful independent work; submission order does not create
a scientific dependency. Preserve accuracy and the request's scientific
content while making those decisions. Record the evidence, decision and next interval.
Admission requests a new startup review even after a longer waiting interval;
use short intervals until numerical initialization is confirmed. A longer wait
should have an expected source of progress, such as a running job releasing its
allocation. Merely repeating an unchanged refusal and lengthening its review
interval is not a research decision. Useful independent work need not wait
for an unrelated job; a true prerequisite can justify waiting. Failed inference
is retried by the host while accepted computations continue. After recovery or
a trusted relaunch, inspect retained state before issuing new work.

`control` records `review`, requests `stop` at a whole-stage boundary, or
explicitly `cancel`s the job's owned processes. Finite DMRG also honors an
explicit stop after a completed native sweep iteration, performs native
cleanup and saves the current MPS. Initialization and the active iteration
finish first. Read `termination_reason` and the retained diagnostics: this
return does not establish convergence or ground-state accuracy. The existing
warm-start interface can refine it later; other methods retain whole-stage
stopping. C's boundary acknowledgement alone does not prove an early native
return, and cancellation still promises no saved MPS. Bind `observed_at` to the
observation and include inspected pages, observations, limitations and the
reason for the next decision in `review_notes`. Waiting jobs accept reviews too.
The same notes can explain an explicit stop or cancellation. Only `review`
schedules a next inspection. Choose `review_after_seconds` or retain
the prepared interval (default 300 seconds). Startup often needs closer review.
C records reminders and process samples. Restored collected jobs expose their
retained elapsed time, sampled peak and sampling limitations through `inspect`,
including after the original execution directory retires. These are empirical
cost evidence for comparable work, not an exact upper bound for another request.
The numerical agent or its existing harness owns follow-up timing and scientific
interpretation. There is no C LLM
service, solver resume, live parameter edit or reboot recovery. Missing review
or exceeding memory/time estimates never independently justifies cancellation.
An optional `wall_seconds` is a cost estimate and may be unknown. Small kernels
may use fewer threads than their grant; assess actual cost and numerical output.
Before treating a cost estimate as a reason to abandon an experiment, inspect
its method and whole-job components and any comparable measured costs. Sampled
RSS and partial progress are not full-path peak guarantees. Arrange execution within the
configured capacity and explicit restrictions, and retain an unresolved resource requirement
when no feasible next observation is available. Resource nonresults do not
refute a physical candidate.
