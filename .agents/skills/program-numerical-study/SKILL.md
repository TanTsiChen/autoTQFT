---
name: program-numerical-study
description: Choose physical numerical experiments, inspect retained spectra and states, and freeze a blind analysis through registered tools.
---

# Numerical study

Use `autotqft_numerical_study_describe` and `read` to inspect the complete
physical model and numeric resource policy. Follow pagination to the end.
Only registered resources are available; references are data, not file access.
New measurements bind their run's complete original spectral view through
`spectral_evidence_reference`; read that catalogue resource for prefix and
coverage uncertainty. Historical measurements may embed that view instead.
Source metadata, category data, proposer arguments and target-aware analyses
are outside this session. General prior knowledge is not a measured result.

When `describe.history` is nonempty, inspect the original frozen blind analyses
and all attempts through the listed `history/s...` resources. Earlier studies
retain their actual instances, parameters, errors and failed attempts. They
are not independent repeats or target-aware feedback. History binds the same
physical model; it does not grant arbitrary access to old raw arrays.

## Choose and freeze individual experiments

Choose a numerical question after
reading H and the available evidence. `plan` freezes the shape, boundaries,
declared parameter values, method and rationale for one experiment. Omitted
instance values retain the supplied values. Definitions and local operators
cannot change here. Never choose a desired multiplicity from a target.

`method` is `auto`, `dense` or `matrix_free`. A `low_energy` object selects the
initial/max counts, solver and memory options for this experiment; otherwise
the policy defaults apply. Matrix-free execution requires explicit low-energy
allocations. The complete dense reference checks exact Hermiticity, residuals
and the full eigenbasis. The low-energy consumer retains returned pairs,
independent starts, expanded-block and spectral-count evidence. All physical
floating work uses float64/complex128 and the Hermitian solver appropriate to
H. A partial frame never becomes complete by relabelling it.

Compatible complete dense spectra can inform the initial low-energy count,
including through bound blind history. Keep every pilot prefix and competing
cluster. This is an allocation heuristic, not proof of later multiplicity or
commensurability. The solver can expand within its frozen maximum. Inspect
failed starts and expansions even when earlier returned pairs passed checks.
An unresolved window, failed experiment or resource deferral does not prevent
a separately justified next experiment. The agent chooses that follow-up;
`guide` lists operations and attempts without choosing a research strategy.

Use synchronous `run` only for bounded experiments. A tool timeout or cancelled
request does not acknowledge that computation stopped, and plugin disposal
terminates its worker. A worker ledger is not a solver checkpoint.

## Persistent execution through C

When `describe.persistent_experiments` is true, trusted preparation has connected
this research context to a local C pool. It has not selected any experiment.
Use `submit` with a known `plan` and optional threads, memory, wall-time estimate
and review interval. The submitted instance, solver options, source and job
allocation are immutable. A subsequent experiment can make different choices.
Use the job's recorded thread allocation. C sets each compute process's thread
environment before numerical libraries load; changing the agent's environment
does not resize a prepared job. See the
[parallelism boundary](../../../docs/design/numerical-input.md#parallelism-and-lifecycle).
Use `inspect`, `progress`, `control` and `collect` with the plan identifier;
`inspect` without one lists this context's jobs and numeric resource view.
No tool accepts paths, supplied code, arbitrary stages or another task's jobs.

A session can end pending. The trusted launcher can restore its checkpoint
with `--numerical-context` into a fresh run root under the same task. This
preserves unsubmitted plans, completed attempts, measurements and size analyses;
read their original resources before selecting further work. Restoration
also exposes inherited request errors through `describe.prior_request_errors`;
they are historical failures, not additional errors in the current worker.
The C connection
alone restores submitted job identities, not the complete research context.
An unfinished C job also requires the same trusted connection. Inspect
or repeat `submit` for that same plan to reconcile; never create a replacement
because the acknowledgement was lost. A deferred `PREPARED` request is not
queued; explicitly resubmit it later when resources permit. Do not spin on
submission. Collection preserves the complete original output. Failed or
cancelled jobs remain operational nonresults and allow independent follow-ups.
Collect every submitted job before freezing the research analysis.

Review initialization promptly after submission: read allocation, driver/stage
movement and numerical output, not just process liveness. `progress` paginates
numerical events; follow `next_offset`, including earlier stages when needed.
The bounded `inspect` tail is a preview. Inspect residuals, expansions, counts,
method movement and resource use. Native candidate residual samples are not
full-frame convergence or coverage checks. Unparsed lines stay in operator
logs; missing diagnostics cannot imply successful initialization or convergence.
The existing run harness follows up when C reports a due review or an
uncollected terminal job. It polls operational state while the agent is idle;
it never records an assessment for you. Record a short next interval until
numerical initialization is confirmed. Provider interruption leaves the
checkpoint and accepted computation available for a later trusted relaunch.

`control` records `review`, requests `stop` at a whole-stage boundary, or
explicitly `cancel`s the job's owned processes. Bind `observed_at` to the
observation and include inspected pages, observations, limitations and the
reason to continue in `review_notes`. Choose `review_after_seconds` or retain
the prepared interval (default 300 seconds). Startup often needs closer review.
C records reminders and process samples; the numerical agent or its existing
harness owns follow-up timing and scientific interpretation. There is no C LLM
service, solver resume, live parameter edit or reboot recovery. Missing review
or exceeding memory/time estimates never independently justifies cancellation.
An optional `wall_seconds` is a cost estimate and may be unknown. Small kernels
may use fewer threads than their grant; assess actual cost and numerical output.

## Observe retained states and compare sizes

Read each run's summary, quality, costs and all relevant `prefixes.json` pages.
Distinguish pair convergence, subspace accuracy, lowest-index/multiplicity
coverage, finite splitting/exterior gap, asymptotic assumptions and phase.
A stable Ritz frame can still have unresolved coverage. Never borrow coverage
from a smaller full pilot. Keep all competing candidate dimensions visible.

Use `measure` on a computed, retained plan. Explicitly choose `qs`, `kind`
(`local` or `entanglement`), `memory_bytes` and a numerical reason. Local probes
accept `factor_indices` and `pairs`; entanglement accepts ordered physical
`regions`. Defaults cover the existing full local/pair or standard-cut set;
select narrower supports when the scientific question only needs those.
These tools reuse the original arrays without diagonalization. They observe
the requested numerical prefixes even when ground-manifold coverage is
unresolved, and retain the source's spectral/subspace error scope. Read the
returned resource; a computed observation does not certify its prefix as a
complete ground space. Allocation refusals and estimator failures remain bound
records. Pair/onsite probes use the qualified parity-even local operator basis;
q=1 scalar projection is vacuous. Ordinary EE/ES include fermionic grading,
not TEE, an edge CFT, or modular/chiral measurements.

Use `compare_sizes` with explicit distinct-size `plans`, optionally `qs` and
`finite_size` assumptions. It requires the same definitions, parameters and
boundaries; include requested but unavailable sizes to expose missing coverage.
Without `qs`, every returned prefix enters the comparison. Without declared
length coordinates, models, ranges and remainder bounds, no scaling fit is
performed. The result is conditional on those assumptions and the actual
spectral errors. Neither a fit nor finite gaps establish a bulk phase. `guide`
and `analyze` do not repeatedly refit a stored assessment.

## Freeze the blind analysis

Use `analyze` to record observations, limitations and next questions. It binds
all attempted runs, separately requested measurements and size analyses,
including failures, and closes mutation in this context. Later experiments
need a fresh context with the appropriate original blind history. Only the
frozen evidence goes to a separate target-aware comparison. The analysis
changes no numerical quality or coverage and admits no phase or database record.
