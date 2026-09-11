---
name: program-numerical-study
description: Plan, execute and analyze a physical-model study through the numerical role's registered complete-spectrum and partial-spectrum consumers.
---

# Numerical study

Use `autotqft_numerical_study_describe` and `read` to inspect the complete
physical model and numeric resource policy. Follow pagination to the end.
Only registered resources are available; references are data, not file access.
Source metadata, category data, proposer arguments and target-aware analyses
are outside this session. General prior knowledge is not a measured result.

When `describe.review_only` or `guide.review_only` is true, this session is a
scheduled operational review of an existing computation. Read the physical
inputs and previous review notes. Follow `guide.next` to read **all** pending
log pages at the supplied cursors; the snapshot ends are fixed for this review.
Then inspect current state and acknowledge with `control(action="review")`,
specific `review_notes` and a positive next review interval. Explain startup,
solver progress, failures and uncertainty using the actual observed values;
do not infer convergence or coverage from liveness or a candidate residual.
After `guide.review_completed`, end the session. Do not plan, submit, collect,
analyze, stop or cancel in this context. Report needed interventions in the
notes for the numerical controller. Empty output requires another observation,
not a claim that numerical initialization succeeded. Newly appended output is
reviewed in the next session. A final terminal review is still operational;
independent collection and scientific analysis retain their existing roles.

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
After submission, review initialization promptly: inspect driver/stage launch,
allocation and numerical output. Process liveness alone does not confirm a
successful numerical startup. Call `progress` for every new page of each stage's
log, starting at offset zero and continuing at `next_offset`; retain that cursor
for the next review. The bounded `inspect` tail is only a recent preview.
Inspect residuals, method/stage movement, counts, expansions and actual resource
use. Candidate residual samples may describe different Ritz candidates, and
are not independent convergence or coverage checks. Unparsed native log lines
are counted and remain available to the operator; missing diagnostics cannot
be treated as convergence, stagnation or successful initialization.

`control` supports `review`, `stop` at a whole-stage boundary, and explicit
`cancel` of the job's own processes. A review requires `review_notes` naming
the inspected output/log pages, observations, limitations and the reason to
continue. Bind the motivating observation's timestamp and select the next
`review_after_seconds`, or retain the prepared review cadence. Initialization
usually warrants closer checks than steady progress. Periodic review is a
numerical responsibility; do not clear reminders without reading outputs.
The configured default is 300 seconds, independent of estimated completion.
Arrange a reviewing session before leaving a long job pending; the executor
does not launch an LLM. Trusted preparation can register the separate persistent
review service; `inspect.review_agent` reports its state. A reviewing failure
retries inference independently of the compute driver. Basic C sampling is not
a numerical agent assessment.
Neither overdue review nor exceeding a memory/time estimate justifies killing
the job. `wall_seconds` is an optional cost estimate and can be unknown.
There is no solver resume, live parameter change or reboot recovery.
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
candidate counts do not fix the multiplicity at later sizes. With the optional
`low_energy` policy, complete dense pilots are used within the declared pilot
dimension; other feasible instances use the qualified matrix-free consumer.
The guide transfers candidate counts plus exterior padding only between the
same physical definitions/couplings/boundaries and shape parity. This is an
allocation heuristic, not a commensurability theorem. It retains every pilot
prefix and uses bound summaries, including compatible blind history, without
recomputing completed arrays. With no compatible pilot, the explicit initial
count applies. An unresolved or unaffordable pilot request remains visible.
The deterministic solver can expand its window within the frozen maximum;
an unresolved window stops further size growth. Inspect all failed starts and
expansions, even when earlier returned states passed their pair checks.
An optional `minimum_count` asks the solver to observe a larger window before
stopping at a stable smaller candidate. A pilot can raise the initial count
above that horizon; both the configured and effective settings remain visible.
Failed blocks may grow within the same allocation without accepting their states.
Pilot choices, solver/window selection, size growth and initial scaling analysis
belong to this numerical role. A proposer request for more evidence does not
set those choices or admit target-aware rationale. The continuation preparer
can supply complete original blind history for an unchanged physical model;
changed models start fresh, with their prior evidence retained outside this
session. Use only the current registered inputs and tools. No adaptive solver
is implied by a continuation request alone. Preserve each frozen study separately;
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

The default capability is the existing dense reference. It checks exact
Hermiticity, converts scalars, solves the complete finite matrix and checks
eigenvector coverage, residuals and orthonormality. The optional low-energy
route compiles local-product Hamiltonian action and retains returned states,
residuals, orthonormality, independent-start and expanded-block diagnostics.
Its original `low-energy/` archive has no global Hamiltonian matrix. Complete
pilots retain the established dense format. A returned Ritz frame has
`coverage: unresolved` and no indexed ordered-energy error estimate. Empirical
stability cannot rule out missing lowest states or multiplicities. Per-frame
conditional prerequisites must not borrow coverage from a smaller full pilot.
There is no infinite-space projection, arbitrary code execution or phase classifier.
Unsupported inputs and exhausted budgets are operational nonresults.

Use `run` on a frozen plan. Inspect `spectrum.json`, quality, costs and all
relevant entries in `prefixes.json`, which describes every returned prefix without
selecting a desired multiplicity. Preserve raw results and unsuccessful runs.
Distinguish a finite candidate manifold's internal splitting from its exterior
isolation. A finite gap, a level count or a familiar formula does not establish
topological order. The first-round guide supplies size comparisons; subsequent
studies may specify other feasible comparisons using physical inputs. State
explicitly when the available study cannot support
scaling, boundary interpretation, local indistinguishability or classification.
First-round ordinary EE/ES are measured eigenvector properties on explicit
physical regions, with graded fermionic regrouping. They are not TEE or an
identified edge CFT. For a partial frame, these probes require explicit
`allow_empirical_observables` and a stable empirical subspace, and retain that
scope. Otherwise they are deferred; the spectrum remains inspectable.
Full onsite projected matrices test only the specified
operator support; q=1 scalar projection is vacuous. No modular or chiral
measurement is implemented by this reference. Do not invent missing results.

Use `analyze` to freeze observations, limitations and next questions. This
binds every attempted run, including failures, and closes mutation/execution
for this session. Later comparison or target-informed studies consume these
unchanged results separately. The analysis is a research interpretation;
it neither alters numerical quality nor admits a candidate to a scientific DB.
