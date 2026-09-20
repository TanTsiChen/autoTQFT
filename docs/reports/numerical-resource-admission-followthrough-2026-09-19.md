# Resource admission and scientific continuation

## Scope

This scoped full-chain change is based on `cd240642` and its local receiving
worktree. It addresses whether incorrect cost estimates or temporary resource
occupation can unnecessarily stop a numerical inquiry. It does not qualify a
new physical candidate, a general memory estimator or autonomous agent judgment.
Numerical delivery `cb8d32c4`, including the correlation-decoding and entropy
consumer repairs, remains separately owned and awaits independent receiving.
Concurrent theory advanced from `ad954dd7` to `3db0a7be` during this work unit;
its separate contract/refactoring changes are not imported.

## Findings and change

C already keeps a temporarily inadmissible request `PREPARED`, without a
terminal numerical result. Explicit resubmission admits the same frozen request
once capacity is available. Running stages are not killed merely for exceeding
estimated time or memory. Actual host exhaustion and explicit intervention
remain separate possibilities.

Numerical preflight can refuse a request whose estimated demand exceeds its
allocation. That protects admission but makes overestimation consequential:
an executable scientific observation can be excluded. The public-path probe
uses a dimension-16 model with an injected high estimate, then restores the
estimator and computes the same model under the same allocation. This tests the
failure mechanism, not accuracy of every existing estimate.

Previously, recording such nonresults through `run` consumed `max_runs`. Three
recorded refusals could exhaust a three-experiment study without one solver
call. Synchronous and persistent admission now share derived accounting:

| Frozen request / operation | Solve-slot accounting |
| --- | --- |
| Preflight unavailable, retained as a nonresult | No solve slot; retain the full request and reason. |
| Ready request passed to `run` | One committed slot, including later execution failure or unavailability. |
| Ready request submitted to C | One committed slot, including a temporary resource wait. |
| Reconnect, resubmit or collect that same C request | Reuse its slot; do not allocate another job or solve. |
| New ready experiment after all slots are committed | Refuse the new computation; retain its uncomputed plan. |

`Session.experiment_budget` derives these counts from frozen plans and existing
runs/jobs. `describe` and `guide` expose the same view. There is no new mutable
counter, archive schema or rewrite of completed evidence. Reserving a slot for
a waiting ready request prevents concurrent submissions from exceeding the
authorized number of computations. Its wait remains a scheduling condition,
not a physical result.

The existing numerical input contract and role instructions now state how to
distinguish authorized capacity, estimated demand and current availability.
Temporary occupation alone does not justify changing the physical geometry,
precision or method. Method/whole-job estimates and comparable measured costs
support reassessment; sampled RSS or an unfinished stage is not a full-path
peak guarantee. No automatic cost-learning model or estimate-bypass path is
introduced.

## Qualification

Two bounded batches pass: 9/9 targeted tests and 34/34 integration tests,
covering **39 distinct tests** after accounting for overlap. The second batch
includes the entire numerical-jobs suite and selected research/history/handoff
controls. They exercise:

- Three injected preflight refusals with one solve slot, checkpoint restoration,
  successful unchanged-model computation after estimator restoration, and
  enforcement of the remaining solve limit.
- Zero solve slots with retained preflight nonresults and no solver invocation.
- Persistent collection of a refused preflight followed by a real solve under
  the same one-slot policy; resubmission preserves the original job identity.
- Three deferred submissions, checkpoint restoration, resource release and
  successful execution of the identical request. There is no duplicate launch
  or hidden change to its allocation or numerical inputs.
- Shared accounting for pending C jobs and direct runs; admitted failures remain
  charged. History, finite-size nonresults and target-blind follow-up retain
  their original evidence and context boundaries.
- Running stages complete despite exceeded cost estimates; observed memory
  excess affects admission of additional jobs without killing the current one.

Source lifecycle, development-gate inventory, validation-policy, whitespace and
selected-file privacy checks pass. These are deterministic public-interface and
real local-job controls, not a new LLM E2E. They do not establish how frequently
an agent will reconsider a poor estimate or choose a useful next experiment.

## Receiving boundary

C remains a small execution/admission tool. `PREPARED` is not an automatically
managed queue. The existing harness or numerical agent must restore its
checkpoint/connection and explicitly resubmit the same task. Once dispatched,
the computation progresses independently of that agent. No daemon, scheduler,
extra research role or numerical method is added.

Publication review also confirms a remaining default-harness gap:
`reviewNumericalJobs` in `integrations/dsh/packages/bundle/src/run-surface.ts`
excludes `PREPARED` jobs from its follow-up loop. The explicit resubmission
controls above do not qualify automatic reconsideration of deferred work.
That harness repair and broader estimate-versus-capacity semantics remain
separate open work; this solve-slot correction does not close them.

The coupled numerical memory/measurement repairs require their own receiving
and affected-consumer validation before PR #53 closes. This scoped change does
not claim those fixes or a new release. Subsequent agent E2E should assess
research choices under resource uncertainty without interpreting resource
nonresults as evidence against a candidate.
