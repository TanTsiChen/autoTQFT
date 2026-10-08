# One consumer for lattice research decisions

This local P1-1b increment follows the selected-check, candidate-product and
category-intake receiving units. It replaces repeated routing in the existing
full-chain reconstruction on base `3fd8be078`; it does not replace numerical
methods, the category verifier or DSH. It is not release qualification or a
claim of improved scientific discovery.

## Resulting flow and responsibilities

`lattice.research.decide` keeps its existing research/check/study/stop meanings.
`research_loop.run_lattice_research` is now their single execution consumer:

1. Read the committed decision and its original selected subject.
2. For research or an explicit check, deliver the selected materials and return
   the original evidence to a fresh lattice research context.
3. For study, resolve the explicit candidate. Receive existing model/source
   checks, or perform an allocated independent check and return its evidence.
   An unchanged candidate reuses that evidence; a successor needs its own.
4. Consume the next lattice decision at the same boundary, or return the checked
   candidate to numerical research. Preserve the stated reason for stopping.

The old `run_construction_research` and `run_candidate_checks` controllers are
retired. The outer `run_loop` prepares initial research, calls this consumer,
then delivers numerical research, independent comparison and lattice feedback.
It no longer recursively enters a second lattice controller or chooses a
successor from check outcomes. Standalone task preparers remain available; they
prepare selected scientific inputs and do not run a research loop.

This adds no model-family strategy, analytical gate, solver policy, registry or
host runtime. Operational allocations limit additional launches; they do not
judge a phase. Explicit missing check allocation returns
`candidate_checks_required`, rather than misreporting an execution failure.
Failed definition/source claims still require repair. Unavailable optional
mechanism checks do not establish a physical negative or require exact
solvability. Numerical hypotheses retain target-aware selection provenance,
while target answers and lattice research context stay outside blind numerics.

## Candidate continuity and original evidence

A targeted control exposed a boundary gap: selecting a candidate for analytical
checking preserved report materials but did not make the original candidate
selectable in the next context. That unnecessarily required model resubmission.

`study_handoff.candidate_inputs` now retains a candidate with explicitly supplied
evidence, including an empty check list for research before conformance. The
lattice adapter distinguishes that research context from actual check or
numerical feedback. A subsequent study still needs its own model/source checks;
the empty list grants no scientific authority. Invalid submissions remain
checkable research material, not valid physical study products.

The control now performs analytical feedback, a separate conformance check and
study selection on the same original model without resubmission. Another control
checks an invalid definition and pauses with its failure preserved. Existing
controls retain changed-model/source subjects, clear stale numerical questions,
preserve original numerical history only for the same physical model, and receive
a completed first check without rerunning it. Required feedback citations remain
bound to their original evidence, including when a successor is selected.

Both check entry paths use the selected report reader. A report carries its
selected calculation source, inputs, outputs and failures; unrelated calculations
remain with the producer invocation. One existing test performed an action but
did not cite it. Its fixture now explicitly cites that calculation and retains
the existing original-source assertions; the reader does not import every
producer calculation to satisfy the test.

DSH still owns recovery of an interrupted conversation and committed tool
delivery. This change does not introduce partial-computation replay, automatic
inference retries or a second checkpoint owner. Completed numerical stages keep
their existing independent receiving path. Historical routing reports remain
readable without changing their original bytes or paths.

## Validation

The final affected Python suite runs 249 tests: 247 pass and two optional MPS
cases skip in the selected environment. It covers proposal and check consumers,
construction continuation, category handoff, actual small dense ED,
comparison/feedback, changed parameters and questions, allocations, original
evidence integrity and interrupted-stage continuation. Existing scientific
assertions are preserved while current call sites use the unified entry point.

Four selected real DSH/Worker controls pass on the changed source after a fresh
TypeScript build. They use a scripted model and exercise the complete
check/numerical/comparison/lattice continuation, same-session resource cursors,
lost acknowledgements and delivery of a committed analytical decision without
another inference request. Seventy other DSH cases are intentionally unselected,
not claimed as passing. These controls do not measure autonomous research yield.
The unchanged recovered transcript and original-byte assertions still apply.

Source lifecycle and whitespace checks pass. Source and commands, the prior
working diff and compact logs are retained under
`WORK/lattice-routing-92io4anz`. Test-owned numerical arrays and DSH homes are
temporary; no production state archive or dependency environment was copied.
A further 42 construction/report controls pass after extending the no-candidate
report assertion. No live model invocation, broad release gate, push, PR or
merge is included.

## Remaining receiving work

The theory owner is clean at `4e1d5ead5` at this boundary; it has received the
earlier full-chain category-consumer correction. Later theory increments remain
separate from the accepted `040432d3` receiving unit.

The numerical owner has qualified independent finite comparison arithmetic and
its existing consumer, recorded through ledger event 4005 on its working tree.
That is a useful P1-1c receiving boundary, not six-model autonomous release.
Next receive the original numerical observations and empirical assessment into
the actual target-comparison/lattice-feedback consumer, with exact subjects,
parameter points and finite applicability preserved. Do not recreate old
Worker/study records around the new public results. Coherent measurement
dependencies must be received with that consumer.

The three soft task preferences, matched real-model research studies, remaining
numerical receiving, independent review/publication and the joint P1-R structural
and scale obligations remain open. The smaller routing chain is a framework
improvement, not evidence for a new Hamiltonian or low-energy TQFT.
