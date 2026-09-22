# PR #62 numerical review repair — 2026-09-22

PR #62 was independently reviewed at `27617f26`. Three findings are real
execution defects; the fourth is a test-only path comparison defect. The
initial implementation repair is `ec00a578`; joined implementation `ad9f7c27`
also repairs the same optional-counting path in compressed ED measurements. This work does not change the Hamiltonian,
state solver, selected observable, physical comparison or scientific verdict.

## Reproductions and ownership

| Finding | Reproduction and consequence | Final responsibility |
| --- | --- | --- |
| Exponential optional charge counting | A 32-site bond-one MPS with additive local charges `[0, 2**i]` and total charge zero triggers enumeration before a single-swap entropy measurement. The regression control intercepts the counter instead of allocating the exponential domain. | MPS estimates use a conservative unrestricted rank bound unless a cheap upper bound shows that exact charge counting is small. Native states and contractions are unchanged. |
| Frozen temporary capacity | A request estimating 256 MiB, prepared with either no explicit ceiling or a 512 MiB ceiling while the pool has 128 MiB, remains prepared after the pool grows to 512 MiB. The same defect occurs at study connection preparation. | Connection/job requests preserve only explicit ceilings. Preview and admission read current capacity. Reconnection and resubmission preserve the same scientific request and job identity. |
| State loading before a known scope refusal | A historical four-coordinate ED/MPS comparison under `max_dimension=3` calls both state-loading paths before refusal. Loader guards reproduce the wrong order without large arrays. | Read the coordinate count from bound summary metadata first, including reconstructed symmetry blocks; load states only for an in-scope comparison. |
| Interpreter path spelling | Job preparation normalizes the interpreter path while the test compares against an unnormalized spelling containing `..`. | Normalize the expected path in the test, preserving the actual per-job interpreter behavior. |

The first three can obstruct valid research or waste memory; these probes do
not show a wrong completed observable or a physical refutation of a candidate.

## Simplified implementation

The optional MPS and compressed-ED optimization uses one shared crossover
and a cheap bound on its own computational cost,
not on the measurement. `charge_table_size_bound` uses additive charge intervals
and their common integer spacing, parity cardinalities, and product dimensions.
The bound covers every subsystem and factor ordering, remains unchanged under
nonzero integer charge rescaling and local offsets, and enumerates no states.
The 65,536-counter-entry crossover chooses whether to attempt exact tightening;
above it the existing unrestricted estimate remains valid. It is neither a
physical-size limit nor a user resource quota. Exact scientific sector counting
retains its complete accounting and unchanged algorithm.

C retains the existing prepare/submit/inspect/collect chain. An omitted memory
ceiling remains `null` in new connection and job requests. Preparation validates
explicit values without demanding a live host observation. A temporarily small
pool does not invalidate the connection or policy; admission defers the job,
and a later explicit submission observes the new capacity. A genuinely explicit
128 MiB ceiling continues to prevent dispatch of a 256 MiB request even after
pool growth. No queue, daemon, new policy schema, resource manager or automatic
scientific retry was added.

The numerical method's memory prior is no longer implicitly populated from the
execution ceiling. An intermediate regression exposed a null prior entering
policy validation after the ceiling change; removing that cross-purpose copy
restores the shorter ownership chain. Preserve the failed control log instead
of reporting the first attempted repair as successful.

Completed and historical requests retain their original bytes and restrictions;
this repair does not guess whether an old recorded numerical ceiling was
originally intended by a caller or inherited from an old pool.

## Qualification

The pre-repair controls fail on all three production defects and the upstream
connection variant. After the complete consumer repair, nine targeted controls
pass in 6.587 seconds (7.115 seconds including interpreter startup), with a
211,550,208-byte maximum child RSS. They include actual tiny ED jobs through
wait/reconnect/submit/collect/reopen, a native bond-one MPS measurement, the
explicit-ceiling negative control, ordinary fixed-charge estimate tightening,
and an independent finite enumeration of the cheap charge-domain bound.

On clean joined `ad9f7c27`, all 396 affected tests pass in 179.953 seconds. The entire
suite is invoked with an interpreter spelling containing `..`, so the path
regression is exercised alongside native/public MPS, observables, numerical
jobs, execution, conserved sectors and handoff consumers.

Five original studies reopen 781 unchanged files and 35 jobs, including the
original failed job. The completed seven-role scientific episode reopens 7,503
unchanged files / 2,230,963,847 bytes with its final lattice pause and all four
assessment axes unchanged: insufficient data, no directional evidence, no valid
comparison and analysis-sensitive robustness. These receiving stages prohibit
new processes, solves, state-array loading and runtime queries as appropriate
to each reader. The complete qualification driver takes 227.701 seconds and
peaks at 2,509,291,520 bytes of child RSS.

The execution controls are targeted public-interface end-to-end tests. Reading
the completed seven-role research episode tests current consumers of original
full-chain evidence. Neither is a new LLM scientific campaign, a new lattice
proposal or an upgrade to the retained insufficient-data phase assessment.

Local evidence: `WORK/lattice-post60-research-rk4fnv9y/pr62-review-repair`.
Original states, failed attempts and source-bound research archives remain
unchanged. Test-owned temporary directories follow their existing cleanup;
this repair adds only small drivers, logs and results outside the repository.

The consumer audit reproduces the same unbounded optional count in the old ED
`storage_estimate` using one retained coordinate in a 32-site ambient product
space. The shared fallback now covers entropy, TEE and MES estimates; ordinary
entropy of that retained pure state computes as zero. Four focused ED/MPS
fallback and existing tight-estimate controls pass in 0.857 seconds. The 396-test joined
qualification above includes this additional consumer repair.

## Receiving and publication boundary

Numerical `fb4ca55e` adds a separate retained-MES comparison capability and is
not included in this repair. Ongoing theory/Jiaqi work also remains separate.
Numerical owners can review/adopt the repair through its normal source history;
there is no new numerical/lattice contract to implement. The publication head
must pass the ordinary Git gate and be independently reviewed before merge.
Publication and subsequent remote checks are recorded on
[PR #62](https://github.com/TanTsiChen/autoTQFT/pull/62) against the actual outgoing
head. This report records the qualified implementation rather than claiming a
new scientific run on a later documentation commit.

## Follow-up review of supported consumers

The independent follow-up at published `c8c65ba5` withdrew the proposed
single-site MPS overlap finding after checking the supported scientific route.
The native two-site DMRG producer uses at least three physical factors and
directs smaller inputs to ED. A manually constructed one-site helper input
demonstrated changed behavior, but no affected supported workflow or scientific
claim was identified. No special-case contraction or new support obligation is
added. Issue triage first establishes the affected scientific proposition,
evidence or meaningful research path before deciding that a behavior difference
needs implementation work.

The real follow-up defect is an obsolete assertion in the partial-study tests:
both above-pool memory and thread requests still expected connection preparation
to fail. Both subcases fail on `c8c65ba5`. Test correction `8347d084` instead
checks the existing connection, preview and submission chain: explicit values
survive preparation, a valid experiment remains available, admission leaves its
job prepared without a reservation, and no numerical result is manufactured.
The original physical task and solver policy remain unchanged. Only the test
changes; production code and scientific contracts are identical to `c8c65ba5`.

All 31 partial-study tests and three existing execution controls pass on clean
`8347d084`: 34 tests in 14.479 seconds, 14.903 seconds for the full driver, with
161,447,936-byte maximum child RSS. This includes tiny native partial solves,
collection and blind history, plus actual ED resubmission after pool growth and
the explicit-ceiling negative control. The previous 396-test qualification
retains its original scope; this new run covers the previously omitted consumer
suite. There is no new LLM scientific campaign or physical phase conclusion.

Local evidence is under the existing repair root in `followup-capacity-tests`
and `qualification-03`. The original failing test output and the withdrawn
finding remain available. The [independent follow-up](https://github.com/TanTsiChen/autoTQFT/pull/62#issuecomment-5785447889)
and subsequent publication comments distinguish the withdrawn helper claim from
the repaired test mismatch. Later numerical capabilities and theory/Jiaqi work
remain outside this correction.
