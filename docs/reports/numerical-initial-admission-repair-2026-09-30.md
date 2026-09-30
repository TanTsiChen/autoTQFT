# Numerical initial admission: repair and receiving

## Result and boundary

PR #108's initial omitted-thread submission regression is repaired by
`41358214`. Follow-up `844ff83a` retains the actual admitted allocation in the
terminal execution result. The combined full-chain equivalents are `35a6cf8f`
and `88563d1b`. These changes affect shared execution, not an ED/DMRG method,
measurement formula, physical interpretation or scientific acceptance rule.
The numerical owner's ongoing scientific campaign and the theory updates are
separate receiving units.

The resulting chain is:

```text
physical task and selected calculation
  -> freeze request, including explicit threads or omission
  -> observe capacity and admit at submission
  -> retain one concrete allocation for all stages
  -> collect scientific evidence and terminal execution observations
  -> export independently of the original execution pool
```

Preparation does not sample current host capacity. Submission alone resolves
omitted threads and decides whether the selected job can start. Missing host
observations or a busy pool leave the same request prepared, with no reservation;
the existing harness can retry it. An explicit thread request remains explicit.
Admitted stages use their reservation even if the pool subsequently changes.
The terminal result retains that actual allocation alongside cost observations.
The original request is never rewritten to disguise a changed allocation.

## Cause and whole-path review

The prior preview correction correctly preserved omitted caller ceilings. It
exposed an older dependence of `LocalExecution.prepare()` on `resources()` for
default thread selection. If that observation failed, no request or job existed
for the retry harness. Shared `numerical_jobs._submit()` made the defect affect
both solves and persistent measurements. The two independent PR reviews concern
this same issue, not separate numerical failures.

The earlier receiving controls covered omitted threads with successful
observation and observation failure after preparation. Their intersection was
missing. The previous real-agent episode explicitly requested one thread and
therefore did not establish the newly reported boundary.

The repair removes preparation-time default selection and its duplicated
observation record. It uses the existing reservation owner at submission, without
a new queue, fallback-thread policy, exception wrapper or harness recovery layer.
The review followed CLI/operator omission, connection preparation, shared solve
and measurement submission, inspection, harness retry, detached stages,
collection and independent export. It also checked explicit ceilings, busy and
resized pools, unavailable observations, reconnection and real numerical methods.

That review identified one consequential follow-up: independent exports retain
the execution request and terminal result, but not the original pool reservation.
After default selection moves to admission, a request containing `threads: null`
cannot document the actual grant. `844ff83a` therefore records it in the existing
terminal result; the existing exporter carries it without another archive format
or reader. Old scientific results are unchanged. No other actionable defect was
established within this affected scope.

Unavailable observations remain operational nonresults. Invalid job evidence
still fails its own checks; it is not swallowed as a missing resource sample.
Numerical memory requirements, actual capacity and an optional explicit caller
ceiling remain distinct. No lightweight postprocessing admission or phase verdict
is introduced.

## Verification

| Source and scope | Result |
| --- | --- |
| Final PR code `844ff83a`: complete execution, partial-study and operator modules plus selected shared job controls | 100 tests passed without skips, 65.613 seconds. |
| Combined code `88563d1b`: same scope plus separately received controls | 105 tests passed without skips, 68.172 seconds on the same source bytes before the commit. |
| PR and combined interfaces after the admission repair | Both TypeScript builds and seven selected harness checks on each source passed. |
| Actual public Worker/C through the unchanged compiled harness on final `844ff83a` | First omitted-thread job waits, is retried, computes, collects and reopens; one original request and one result, 2.012 seconds. The review callbacks are scripted, not a model. |
| Actual dense ED, sparse ED, matrix-free ED and native DMRG on `41358214` | All four dimension-64 controls computed and reopened. Each solve and subsequent persistent entropy measurement recovered from initial omitted-thread observation failure; eight collected jobs, 11.289 seconds total. |

Regression controls cover OS errors, malformed observer values and observer
timeouts; explicit and omitted threads; pool occupancy and growth; preserved
request bytes; invalid evidence; and independent export. A two-stage native
NumPy calculation keeps its two-thread environment after the pool is reduced
to one thread. Export controls verify the terminal allocation after original
execution ownership is removed from the reader's dependencies.

Source-lifecycle, intended-file privacy and whitespace checks pass. No full
pre-push or release qualification is claimed for these new commits; the previous
publication gate belongs to `d004b4c9`.

## Real-agent receiving

The first fresh `gpt-6-astra` / `max` numerical episode runs on clean `41358214`.
Only a local worker-observer shim is modified: the first actual preparation
starts a 45-second observation outage. Inference, model choices, source bytes,
numerical results and detached compute environments are unchanged. Thread and
additional memory ceilings are omitted. The pool's two threads and 4 GiB, and
the finite test scope, are local integration choices, not production defaults.

The physical-only input is the zero-field toric-code Hamiltonian with generic
labels, no supplied expected answers and no history. The model may recognize
its algebra from its complete definition. The first submission returns a
prepared job rather than a tool refusal. After recovery, the same request is
admitted with two threads and completes. The episode then independently chooses
a second geometry and three retained-state measurements:

| Calculation | Scope and result |
| --- | --- |
| Complete ED on the 2x2 periodic instance | Dimension 256; four lowest states near -8 and a separation near 4. |
| Complete ED on the 3x2 periodic instance | Dimension 4096; four lowest states near -12 and a separation near 4. |
| Two local-region transition-algebra measurements | Contrasts complete onsite/contractible supports with winding supports in the selected four-state subspaces. |
| Physical operator products on the 3x2 span | Tests supplied stabilizer and winding actions, including ordered crossing-loop products. |

All five persistent jobs succeed and are collected. The 664.919-second launch
has no recorded request errors. Public reopening verifies 24 logical evidence
files, both state frames, the original input/request bindings and the frozen
analysis. The analysis distinguishes complete finite spectra from two-dimensional
asymptotic evidence: the shortest cycle remains two. TEE and modular S/T were not
measured. This execution test does not qualify a complete TQFT identification,
a perturbed phase, a new lattice construction or database admission.

An independent export retains both original states once. Public readers return
the same study before and after its duplicate execution staging is retired;
845,373,925 logical bytes of staging are removed. Operational records, including
the original reservation, are kept separately. This is not a measured physical
disk-space saving.

### Final-head retained-state continuation

A second real `gpt-6-astra` / `max` episode on clean final implementation
`844ff83a` uses the first study's original states and history. Its explicit
measurement-only scope permits no new solves. It chooses a Renyi-2 MES search
on one wrapping cut of the 3x2 four-state span, using 32 starts. A separate
45-second observer fault starts before the first actual measurement preparation.
The same request waits, recovers with two threads, computes and is collected.
Its terminal result retains the actual two-thread/640 MiB allocation. The
measurement itself takes 1.219 seconds; the complete agent launch takes
510.960 seconds with no recorded request errors.

Execution succeeds, but the MES result is scientifically `unresolved`: three
qualified repeatedly found minima do not establish a complete four-vector
basis. The agent preserves the unsuccessful stationarity checks and distinguishes
this optimization limitation from spectral coverage, ground degeneracy and the
operational outage. It does not fill the remaining direction from the expected
model or turn this result into a phase refutation. No MES-kernel regression is
established by this control; precision refinement belongs to a separate selected
scientific inquiry.

Public reopening checks all 32 logical evidence files. Independent export
preserves the measured result, original history, request identity and terminal
allocation. It explicitly omits the two historical state arrays from this
follow-up archive; both remain unchanged in the preceding complete state owner.
No new states were produced. Reopening remains identical after another
288,881,797 logical bytes of owned staging are retired. This avoids a second
copy of the historical arrays while preserving the declared evidence scope.
The combined `88563d1b` consumers also reopen both original invocations and their
exports identically after original pool retirement, without repeating a solve.

## Evidence and handoff

Compact controls and logs use work key
`fullchain-capacity-receiving-0cvhldan/initial-admission-repair-20260929`.
The first live invocation, independent state owner and original execution records
use `fullchain-capacity-receiving-0cvhldan/initial-admission-agent-20260929`.
The final-head continuation and its text-only follow-up archive use
`fullchain-capacity-receiving-0cvhldan/allocation-followup-agent-20260929`.
Production dependencies are reused. Account choices, credentials, absolute host
paths and local configuration remain outside published evidence.

The original first-submission failure is reported independently
[here](https://github.com/TanTsiChen/autoTQFT/pull/108#discussion_r4140357151)
and [here](https://github.com/TanTsiChen/autoTQFT/pull/108#discussion_r4140361730).
At the final remote check PR #108 still points to `d004b4c9`. These implementation
and receiving commits are local publication candidates, not a remote update or
merge. The ordinary publication hook and independent review still apply. Reviewers should use that reproduction and the omitted-thread public
controls, rather than treating the earlier explicit-thread episode as coverage
of first submission. No other session's source, active computation or retained
scientific evidence was modified.
