# PR53 numerical consumer receiving

Receiving commit **`e58065db`** merges numerical commits `c3f19340`, `0ecea99c`
and their qualification record `cb8d32c4` onto published PR53 head `04c828ea`.
Original numerical commits remain in the merge history. The existing solve-slot
accounting and three-session agreement are preserved. Concurrent theory work
was inspected at `b8e5e14d` and remains outside this numerical/full-chain PR.

## Accepted behavior and scope

- Entropy comparisons recover the retained `schmidt_diagnostic` value for
  parity-unresolved pure ED/MPS states. Physical `value_nats` remains null;
  diagnostics do not enter physical spreads or convergence agreement.
  Completed comparisons keep their original values, including historical nulls.
  A fresh comparison can recover a diagnostic from the unchanged measurement.
- Native MPS solver summaries identify their prefix entropies as mathematical
  Schmidt diagnostics without a physical fermion-parity qualification. The
  entanglement measurement still owns that check. No solver or entropy formula
  changes, implicit sector mixing, or automatic state rotation is introduced.
- Correlation estimates include serialized sources, expanded Python records,
  conversion work, requested outputs and serialization. Each source is counted
  before it is decoded. Optional call-level `memory_bytes` records a prior
  estimate; it no longer pretends that this number is a granted allocation.
  A smaller prior estimate does not change the requested observable.

The last change repairs missing requirement accounting and the prior-estimate
semantics. It does **not** establish complete capacity admission before source
decoding: requirements are accumulated during source traversal, and the tool
returns its aggregate estimate with the result. No qualified host-capacity
admission or deferral precedes this analysis yet. Accordingly, the original
review's stronger worker-memory-admission concern is not declared closed by
removing an estimate threshold. Explicit user restrictions and actual capacity
remain real constraints; they must be connected at the existing execution
boundary. Do not use this receipt as authorization for an unbounded analysis.

Broader correction remains under `T-NUMERICAL-ESTIMATE-EXECUTION-SEPARATION`:
separate requirement estimates, reservations and real capacity in their actual
callers; preserve scientific inputs and finite-state precision; and review
deferred work through the existing harness. The default `reviewNumericalJobs`
still excludes `PREPARED`. The preserved explicit resubmission controls do not
qualify automatic continuation. No new scheduler, daemon or agent role is added.

## Independent qualification on the combined source

All **386 actual tests** pass across observables, native MPS, topology, public
numerical tools, input/history, jobs, conserved/translation sectors and local
execution. The command also contained the nonexistent `comparison_program_test`
selector, so its overall exit was nonzero; this was an invocation error, not a
passed test or a product failure. Existing `study_handoff_test` in that same
batch owns the comparison consumer controls and passes. The complete invocation
took 152.200 seconds, with a maximum child RSS of 421,232,640 bytes; this is not
the sum of concurrent processes or an exact universal memory bound.

The q=256 public correlation probe is repeated with recorded allocations:
the corrected estimate is **112,921,692 bytes**, including **82,841,624 bytes**
for decoded source storage, versus **14,685,606 bytes** of newly traced Python
allocation at artifact storage. Existing catalogue bytes are outside that
incremental trace. The complete-frame onsite projector has raw moment 0.5 and
connected moment 0.25. The tests also retain every output of a 20,000-momentum
request, use a one-byte prior estimate without changing the result, and analyze
text-only history without a caller estimate or a new state load. These are
representative accounting checks, not certified RSS bounds.

Native MPS and public ED controls recover the nonzero diagnostic
`0.6534181947937017` nats while physical entropy stays null. Ordinary charge
superpositions remain pure and are not assigned the fermionic parity
restriction. Existing solve-slot, waiting, reconnection and same-job retry
controls pass on the combined source.

The original actual nine-role E2E is reopened through the current report and
evidence consumers with guards prohibiting new solves and native-state loads.
All **2,105 files / 91,855,116 bytes** remain unchanged. Report content matches
the original after accounting for relative links from the new output directory;
every emitted local evidence link resolves. This is historical E2E compatibility,
not a new nine-role scientific-agent run. The first local probe incorrectly
compared report bytes without rebasing those links; its corrected check changes
only the probe, not production rendering or historical evidence.

The DSH policy and composition/check-role controls also pass: **31 passed,
one optional PDF skip**. An initial host-test attempt lacked the required local
work/runtime configuration and was interrupted; its log is retained. The
correctly configured composition/check-role batch passes in 64.338 seconds.
Lifecycle, development-gate inventory, validation-policy, staged privacy and
ledger checks pass. The current ledger prefix is unchanged and all five incoming
event bodies are replayed through the formal writer with new sequence numbers.
Native publication gates remain a separate check of the final publication head.

## Actual numerical-agent consumer

A real `gpt-6-astra` / `max` numerical-study role completes on clean receiving
commit `e58065db` in 195.653 seconds (196.959 seconds including the driver).
It makes 34 tool calls, writes two retained-data analyses, and creates no plans,
solves or new measurements under `max_runs: 0`. Input is text-only history from
a dimension-16 zero-Hamiltonian control. Its parity-unresolved pure vector is an
explicit coefficient selection in the real saved complete ED frame; no solver
state was injected. This is a consumer experiment, not a candidate discovery.

The agent obtains raw/connected onsite structure factors 0.5/0.25 and explains
the difference between projector-ensemble variance and the individual columns.
The entropy comparison preserves diagnostic 0.6534181947937017 nats for both
cuts, physical nulls, and no physical spread/agreement. The agent also reads
the Renyi-2 diagnostic 0.6176687193840396 nats and correctly states that the
comparison API supports entropy/gamma, not a separate Renyi-2 comparison;
its Renyi-2 comparison is an inspection of the saved scalars. It makes no
physical entropy, phase, new independent-repeat or convergence claim.

The correlation estimate is 2,314,799 bytes despite the agent's smaller
1 MiB prior. Its final analysis distinguishes estimated requirements from
reservations, grants, measured RSS and actual capacity. This favorable small
case does not exercise or repair the remaining capacity-admission gap.
Guarded reopening of the control and agent run preserves all 42 files /
1,610,279 bytes without solving or loading states. The actual input, manifests,
tool session and audit are retained. This one-role test and historical full-chain
reopening have distinct scopes; neither is relabeled a fresh nine-role E2E.

## Evidence and storage

Small drivers, logs and receipts are retained under
`WORK/fullchain-consumer-receiving-o7l3teol`, where `WORK` is the shared external
work root. The existing joint numerical runtime is reused; no environment,
complete study tree or original numerical archive is copied. Bounded test
fixtures clean their temporary state. The sixteen-dimensional control and its
small actual agent run remain as the evidence for this receiving unit.

The author's broader scientific audit remains in
[numerical symmetry consumers](numerical-symmetry-consumer-audit-2026-09-19.md).
Publication of a receiving commit and remote-head validation are distinct from
author-local qualification and from merge readiness of the complete PR.
