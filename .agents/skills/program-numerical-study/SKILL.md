---
name: program-numerical-study
description: Plan, execute and analyze a bounded physical-model study using the numerical role's registered finite reference consumer.
---

# Numerical study

Use `autotqft_numerical_study_describe` and `read` to inspect the complete
physical model and numeric resource policy. Follow pagination to the end.
Only registered resources are available; references are data, not file access.
Source metadata, category data, proposer arguments and target-aware analyses
are outside this session. General prior knowledge is not a measured result.

When `describe.history` is nonempty, inspect each original frozen blind
analysis and its full attempt accounting through the listed `history/s...`
resources. These are earlier numerical studies of the same supplied physical
model, with their actual instance/parameter settings and limitations retained.
They are not target-aware feedback, new calculations or independent repeats.
Use them to justify a useful next numerical question within the current policy;
do not choose a desired manifold size. Keep earlier failed attempts visible.
History resource names refer to the fixed catalogue, not upstream files.

When `describe.execution` is present, call `guide` first. Its fixed job already
binds this physical model, policy and optional blind history. `submit` requests
that same job; `inspect` observes it; `collect` reopens all original computation
records before any analysis. These tools take no code, paths, target or job
selection. The receipt and pool location stay in the trusted local environment.
The compute driver runs the declared sizes without further agent calls. A
session may finish pending; a fresh session with the same receipt reconnects
without creating another computation. Observation loss or a missing submission
acknowledgement never justifies a replacement job or a cancellation claim.
`control` supports only `stop` at a whole-stage boundary and explicit `cancel`
of the job's own processes. Bind the timestamp of the observation motivating
the action. There is no solver resume, live parameter change or reboot recovery.
The current fixed study is one stage, so `stop` cannot interrupt it between
sizes. Inspect typed progress and allocation; neither operational success nor
sampled memory proves convergence, numerical quality or a phase. Failed jobs
remain nonresults. If every size was refused before execution, there is no
initial scientific analysis to freeze. After successful collection, inspect the
original rules, every attempt and the complete computation before analyzing.

When `policy.first_round` is present and computation has been collected (or no
persistent job is configured), read `inputs/first-round.json` and call `guide`.
Execute its next command, inspect the returned evidence, then call
`guide` again. This fixes the instances, within-instance spectrum/local/entropy
order and stopping rules in code. Do not retune couplings, skip ready shapes,
change thresholds after seeing results or freeze early. Budget deferrals and
missing TEE/modular/chiral prerequisites remain explicit. Read all relevant
pages of each run's first-round observations before interpreting them.
The explicit size plan separates `smoke` and `spectrum` uses. Without a plan,
the default sequence is entirely smoke checks. Smoke observations cannot fill
missing scientific sizes; inspect `size_coverage` and the requested/computed
spectrum counts. Even a completed spectrum set does not establish adequate
size or scaling. Preserve the difference between frozen execution records,
finite-size-series data and a qualified gap/GSD scaling assessment.
Small full spectra also inform follow-up eigenpair/window planning: retain
competing low-energy clusters and exterior levels as pilot evidence. Their
candidate counts do not fix the multiplicity at later sizes. The current guide
does not implement adaptive low-energy requests; record this follow-up need
without changing its declared execution plan.
Pilot choices, solver/window selection, size growth and initial scaling analysis
belong to this numerical role. A proposer request for more evidence does not
set those choices or admit target-aware rationale. The continuation preparer
can supply complete original blind history for an unchanged physical model;
changed models start fresh, with their prior evidence retained outside this
session. Use only the current registered inputs and tools. No adaptive solver
is implied by a continuation request. Preserve each frozen study separately;
the new analysis binds earlier history and every current attempted run.
The explicit numerical policy limits are execution settings. A configured
persistent job additionally has a shared CPU/memory reservation and fresh host
headroom admission. This does not adapt the scientific size or solver policy.
Do not infer available RAM from total RAM or invent unregistered probes.
Without a persistent job, `run` is synchronous. A caller timeout/cancellation does not itself
acknowledge that a numerical calculation has stopped; a worker-ledger checkpoint
does not provide solver resume. Plugin disposal does terminate its worker, so
this path is only for bounded reference work. Long calculations require a
qualified compute-side executor that survives agent exit, control-network loss
and unavailable inference services; declared deterministic stages must not wait
for LLM calls. Failed submission/status requests require reconciliation, never
blind resubmission or inferred cancellation. Do not infer scheduling or restart
capabilities that the registered numerical tools do not expose.

Without that profile, `plan` supports a separately specified manual study.
Choose an instance and explain the numerical question before execution.
Omitted shape, boundaries or parameters retain their supplied values. Changes
may use only declared parameters and must satisfy the model's conditions.
Repeating cells does not assert translation symmetry
of H. Never assume a conserved charge or impose a sector without a qualified
implementation. The current consumer uses the complete finite product space.

The initial capability is the existing dense reference. It checks exact
Hermiticity, converts scalars, solves the complete finite matrix and checks
eigenvector coverage, residuals and orthonormality. It has no sparse solver,
infinite-space projection, arbitrary code execution or phase classifier.
Unsupported inputs and exhausted budgets are operational nonresults.

Use `run` on a frozen plan. Inspect `spectrum.json`, quality, costs and all
relevant entries in `prefixes.json`, which describes every prefix without
selecting a desired multiplicity. Preserve raw results and unsuccessful runs.
Distinguish a finite candidate manifold's internal splitting from its exterior
isolation. A finite gap, a level count or a familiar formula does not establish
topological order. The first-round guide supplies size comparisons; subsequent
studies may specify other feasible comparisons using physical inputs. State
explicitly when the available study cannot support
scaling, boundary interpretation, local indistinguishability or classification.
First-round ordinary EE/ES are measured eigenvector properties on explicit
physical regions, with graded fermionic regrouping. They are not TEE or an
identified edge CFT. Full onsite projected matrices test only the specified
operator support; q=1 scalar projection is vacuous. No modular or chiral
measurement is implemented by this reference. Do not invent missing results.

Use `analyze` to freeze observations, limitations and next questions. This
binds every attempted run, including failures, and closes mutation/execution
for this session. Later comparison or target-informed studies consume these
unchanged results separately. The analysis is a research interpretation;
it neither alters numerical quality nor admits a candidate to a scientific DB.
