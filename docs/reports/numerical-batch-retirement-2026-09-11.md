# Retirement of the fixed numerical batch

## Scientific reason

The previous delivery separated individual numerical tools from `first_round`
but left the optional recipe executable. Review at `71b6079f` reproduced a
remaining failure with an actual real-double, dimension-four eigensolve: the
batch declared two FSS sizes, one exceeded its cell budget, and the guide kept
requesting a comparison whose coordinates could not match the created plans.
It also refused to freeze the incomplete analysis. The spectrum was retained;
the failure was in workflow policy, not eigensolver accuracy.

The original recipe made a useful finite integration experiment reproducible
without an LLM. Promoting its fixed sequence, bundled observations and stopping
rules into general worker and C behavior was unnecessary. No independent
scientific calculation required the recipe after the tool decoupling.

## Removed and retained responsibilities

- Delete `first_round.py`, its command-line driver, policy schema, automatic
  shape sequence, forced research order, bundled observations and Boolean
  readiness checklist for unimplemented physical measurements.
- Delete the batch-specific C preparation, reconnect, guide and collection
  branch. C connects a research context to a pool; each selected experiment
  is submitted and collected through the existing per-plan path.
- Move the unchanged estimator implementation from
  `first_round_observables.py` to `observables.py`, without a forwarding wrapper.
  Dense/partial solves, spectral support, state precision, interval counts,
  geometric comparison and conditional FSS retain their mathematical owners.
- Keep old batch report and embedded/linked prefix readers in
  `numerical_program` and `study_handoff`. Fresh preparation rejects retired
  policies and flags rather than silently changing their scientific meaning.
  Original archives and old jobs' frozen source are preserved.

No replacement research module, scheduler, service, production recipe or schema
version is introduced. A research or test script can call the existing public
operations in its own explicitly selected sequence. The production `guide`
lists available operations and attempts; it does not choose the next experiment.

## Missing sizes, observations and allocation

Individual plans now retain a cell-budget refusal without expanding the
requested geometry. That record has no computed Hilbert-space dimension and
makes no claim that the physical model is defined on the refused shape.
Parameters are normalized on the supplied input shape; the requested shape
and refusal remain explicit. The original plan survives collection and
historical reading. `compare_sizes` includes unavailable or uncomputed selected
plans and freezes their missing evidence with any declared conditional fit.
Neither missing sizes nor an independently failed observation blocks freezing
an incomplete scientific analysis. Submitted jobs still require collection so
the analysis cannot omit their actual outcomes.

The review also found a concrete memory-connection omission: a dense task
without its own `memory_bytes` did not consume the connected C grant during
planning. Connected planning now uses that allocation, and submission refuses
a grant smaller than a ready plan's peak estimate. Low-energy suballocations
remain explicit. This is pre-launch consistency, not an RSS termination rule.
A significant runtime underestimate must be investigated as an estimate,
configuration or implementation problem. Dimension, representation, dtype,
requested/working states, temporaries and parallelism supply the estimation
inputs. The intended estimate is a reasonable conservative upper bound, not
an accurate prediction of peak RSS. Representative measurements must check
for omitted workspace and excessive conservatism. Existing empirical workspace
proxies remain to be qualified against that goal; this change does not qualify
every estimator across large sizes.

The former numerical test giving a job one byte only exercised intentional
underallocation. It is removed from the ED integration controls; C retains its
own fault-injection coverage of nonterminating estimate overruns. The numerical
successor checks an estimated dense plan, refusal of an undersized grant before
job creation, and actual computation within the supplied allocation.

## Qualification

The retained work key is `numerical-batch-retirement-3w7pe96t`. The initial
reproduction is retained separately as `numerical-first-round-recheck-w16t8dna`.
Tests exercise actual public workers and double-precision numerical kernels.
Scripted DSH models check interfaces and isolation, not autonomous research
quality. No real LLM invocation or large-size solver benchmark is claimed.

The scientific controls formerly hosted by the recipe test move to
`spectral_window_test`, `observables_test` and numerical-program controls.
Existing adversarial gap tests remain present. Tests enforcing the retired
recipe's restrictions are removed or rewritten around the actual public
operations. Complete/partial C reconnection, provenance corruption, review,
pagination, explicit parallel grants and original blind history remain tested.

Preliminary controls passed the 25 corrected gap/research/cancellation cases,
TypeScript build and all 47 DSH tests. The preceding 127-test invocation exposed
an overstrict new provenance check for cancelled jobs; its correction permits
an operational nonresult without inventing a scientific completion record.
Four pre-existing C collections, including two partial spectra, reopen with
both ED entry points disabled and all 476 original files unchanged.

The final qualification used immutable combined source
`e4be256be0b8471429e87fe94c385890bae74ea8`, based on the previously qualified
full-chain `06dd03cb` composition. That worktree's independent ongoing
development was preserved. Each suite ran in a separate retained output root
with visible progress. Numerical host controls used four threads; submitted C
jobs retained their explicit two- or four-thread grants.

| Check | Result | Whole-command elapsed time |
| --- | --- | --- |
| Numerical tools, solvers, execution, history and affected lattice/feedback consumers | 280 tests passed | 94.592 s |
| TypeScript build and complete DSH composition tests | Build passed; 47 tests across six files passed | 62.301 s |
| Ordinary G0/G1 development gate | Passed | 272.390 s |

Seven original collections reopen with both ED entry points disabled. These
include dense and partial computations, embedded and linked historical batch
prefixes, and an ordinary per-plan study with independent observations and
size analysis. All 824 original collection/pool files have identical hashes
before and after reading. No spectrum is recomputed or archive rewritten.

The 26 delivered runtime, role and test paths match the qualified snapshot
apart from trailing whitespace removed from the new observable test, including
the absence of the three retired source paths. All executable test statements
are unchanged. The three changed numerical registry entries also match. The renamed observable implementation
is byte-identical to its predecessor, and every original adversarial gap-test
class is unchanged. These checks are retained with the qualification logs;
the final documentation and task-state updates do not change executable source.

## Remaining scope

Unattended scientific review wakeups and unfinished agent-local context recovery
remain separate work in the existing harness. C reconnects submitted jobs; it
does not reconstruct an agent's unfinished reasoning or local observations.
This retirement supplies no new bulk gap, phase result, solver policy, DMRG
implementation or qualification of large-size memory upper bounds.
