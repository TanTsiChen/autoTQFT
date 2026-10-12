# Complete exact verifier block parallelism

Issue: [#249](https://github.com/TanTsiChen/autoTQFT/issues/249).
Implementation baseline: `e0a501f2a597fdc86796484660d73d928e52dbae`.
Publication base: reviewed main `07c9c6561`.
Status: implementation and selected qualification complete; standalone review
candidate, with independent review, merge and receiver adoption still separate.
This is a finite verifier-efficiency repair,
not a new research framework or completion of the joint release.

## Scope and resulting chain

The unchanged public path is complete supplied N/F or N/F/R -> exact verification
-> original evidence -> cold read. Existing splitting-basis, tensor and qualified
source reductions remain available. Verification of supplied data neither solves
missing F/R nor requires a constructor, family label or research route.

The scalar and matrix pentagon/hexagon traversals use one in-process block
iterator. `EquationBlocks.jl` owns only bounded worker admission, private scratch,
joined errors and progress aggregation. The mathematical kernels own every
predicate. There is no equation-level subprocess/PBS job, saved partial proof,
global result cache or new scheduling protocol.

Scalar blocks fix an `(a,b)` pair and keep the remaining label loops inside
the kernel, retaining every original predicate, including support-certified
zero equalities. Matrix blocks are complete input rows, not only object-label
blocks: a dominant high-multiplicity object can use several workers without
repeating each row's prefix contraction for every output entry. The existing
strict-unit identities remain mathematically justified reductions, not omitted
tests. R inverses, associator preparation and coefficient-field selection remain
serial; requesting more CPUs is not a promise to parallelize those operations.

The existing `JULIA_NUM_THREADS` job environment selects the default Julia pool;
one means serial. Python's small scalar specialization stays native-free.
No new public mathematical parameter or input format is required. Progress
records phase counts, coordinates when observed, requested/actual worker counts
and failures. A completed phase reports the complete count; intermediate counts
need not follow serial equation order. Runtime metadata records thread capacity,
not achieved CPU utilization.

## Arithmetic and ownership review

The inspected Nemo/Hecke implementation distinguishes readonly exact operands
from mutable arithmetic. QQbar, rational and absolute simple-number-field
operations used here allocate their results and can share the validated input.
Hecke relative-field `iszero` and equality call `reduce!` on operands. These
retain the original serial route; they are not rejected, silently converted or
copied wholesale per worker. This qualification covers the selected operations
and tested environment, not every operation supplied by those libraries.

The full N/F/R tables are shared read-only. Each worker owns its RHS column
index, row-local prefix/product caches and progress counter. Private indexes may
overlap in their referenced columns, so memory is measured, not assumed constant.
Only iterator admission and coarse progress publication take shared locks; exact
equations do not take a global arithmetic lock. Every started worker joins before
return. Exceptions, including one concurrent with a mathematical counterexample,
remain operational failures. A concrete counterexample keeps its actual
coordinate; an incomplete traversal cannot return a positive proof.

Source packaging is part of the actual caller path. The complete verifier,
scalar completion, scalar coverage and scalar quotient each include the new
mathematical execution dependency in their existing selected-source snapshots.
This does not make any of those optional research tools a verifier dependency.
Original proofs and running research sources are unchanged.

## Qualification and failures found during development

- New native tests cover exact-once traversal, yielding private scratch, an empty
  domain, counterexamples, initializer/iterator/worker exceptions, a concurrent
  counterexample plus exception, observer failure, aggregate progress and serial
  arithmetic fallback. Scientific controls include complete scalar NF/NFR and
  genuine-multiplicity A4, both hexagon orientations, and invertible false F and R.
  The current four-thread run passes 73 assertions.
- A first implementation exposed Julia closure capture across worker scratch;
  yielding ownership controls reproduced it. Explicit callback/task locals remove
  that sharing. Those controls now pass, including one-thread execution.
- The first expanded remote run failed seven assertions and three expressions
  in the existing progress suite. Fixed event offsets selected the new thread
  configuration event as if it were completed mathematical work. Tests now select
  phase boundaries and actual event meaning. Review also corrected loss of
  worker progress details and the already-paced hint during aggregation; forced
  paced-publication tests preserve those fields without waiting fifteen minutes.
  The rerun passes all 42,897 assertions, locally and remotely.
- Existing matrix hexagon/storage/support tests pass remotely: 6,842 assertions,
  including scalar embedding and an independently constructed braided Rep(A4).
- Existing public category controls pass 45 tests; all six selected-witness
  tests pass, including generic fallback, false F/R, conditional R over original
  NF and complete D(A4). The new public serial/four-thread batch comparison passes
  six scalar/matrix positive/adverse inputs in each configuration, with matching
  mathematical checks and original-byte cold reads.
- The bounded common development gate and lifecycle/diff checks pass. The entire
  release qualification, live-agent research and arbitrary arithmetic backends
  are not requalified by these tests.
- Actual isolated scalar N -> F -> R completion, F/R coverage with its refusal
  controls, and both scalar quotient progress routes pass. Their original
  selected-source snapshots include the new dependency; a checkout-local import
  alone would not have checked that boundary.

The original failed-run logs are retained alongside the corrected qualification,
not converted to passing evidence. A separate test-authoring assertion initially
looked for human-readable worker fields in the public JSON events; it was corrected
to inspect their structured fields and rerun successfully.

## Complete-path measurements

The remote qualification reuses the shared PBS adapter and previously qualified
theory Python/Julia environment. Each batch uses one job with four CPU slots; the
batches run sequentially. The within-batch comparisons run
the original serial baseline and new one/two/four-thread configurations
sequentially. Each case goes through the public process boundary, full verification,
evidence retention and cold reopening. Inputs and original proofs are not changed.
All 23 original files selected by the public verification path match the stated
baseline in the reused source, not just its three most visible entry points.

Controls are a small Python C2 object, native scalar C10, complete A4 and affine
representation categories of ranks 5 and 7 (maximum multiplicities 3 and 5).
Their native whole-path times are dominated by startup/preparation, so a further
rank-17/max-15 complete affine representation category is selected as a bounded
performance workload, not a new-category claim or a search campaign.

Record whole-path wall time, child CPU, exact phase counts/times and process-tree
RSS sampled every 0.2 seconds. Sampled RSS is not an exact instantaneous peak.
The first summary collector selected display-envelope count fields even though
the public driver emits direct structured counters; analysis reads the original
retained event lines to recover the correct totals and worker configuration.
Timing and memory samples are unchanged. No performance threshold changes a
scientific outcome. Remote allocation is a per-job qualification request, not
a repository-wide memory cap or a proof-domain limit.

The first large run checks all 20,190,001 pentagon and 156,226 hexagon predicates:
original serial 122.911 s; new one/two/four-thread 134.919/86.688/64.618 s.
All return complete PROVED N/F/R and reopen their original records. This exposes
a 9.8% new serial whole-path overhead as well as a useful multithread result.
A bounded follow-up removes an unnecessarily captured inner contraction accumulator
and gives its temporary factors their own local scope. The warmed rank-7 kernel
then allocates 209,771,216 rather than 232,653,888 bytes per complete call (9.8%
less); three calls each pass. This is cumulative allocation, not resident memory
or a claim that all elapsed differences have that cause. Worker progress also
initializes from the immutable phase start, avoiding a concurrent read of another
worker's mutable last-publication time. The final native progress suite, new
parallel/adverse suite and public serial/parallel comparison all pass again;
no running source was edited.

Final-source rank-17/max-15 results, including full proof retention and cold read:

| Execution | Whole path (s) | Pentagon (s) | Child CPU (s) | Sampled tree RSS (GiB) |
| --- | ---: | ---: | ---: | ---: |
| Original serial | 122.911 | 86.542 | 125.564 | 2.120 |
| Final, 1 thread | 125.636 | 89.392 | 128.310 | 2.190 |
| Final, 2 threads | 87.415 | 53.217 | 143.371 | 2.040 |
| Final, 4 threads | 61.142 | 27.887 | 143.083 | 2.048 |

All four complete N/F/R records have identical original input and mathematical
checks. Both predicate totals agree exactly; all three final records retain the
actual final selected source. Four threads give 2.01x observed whole-path speedup
over the original, and 3.10x in the pentagon phase; total child CPU increases about
14%. Final serial overhead is 2.2% in this pair. There is no replicated whole
input per worker or observed proportional RSS increase here. These are single
sequential measurements on a shared scheduled host, not a universal scaling law,
an exact peak bound, or exclusive-host qualification. The three profiling jobs
finish with scheduler exit zero; the earlier failed control job remains recorded.

Small-control whole-path times in the first comparison are about 17–29 s for
native cases; the original equation phases each take under 0.3 s. The new serial
whole path is 1.2–2.5% slower in these single runs. The unchanged Python C2 path
takes under 0.6 s; its variation is not a threaded-kernel gain. Cold startup,
compilation, allocation/GC and serial preparation limit whole-path speedup and
make these small cases insufficient performance evidence by themselves.

## Receiving and remaining boundary

The finite implementation/testing outcome is ready for independent review.
The standalone publication selects only #249's kernels, affected selected-source
callers, controls, inventory and operating/qualification documentation. It does
not publish the development tree's unrelated research-recovery records or other
owners' in-flight work. Review the actual proposed head and affected consumers;
publication and receiving are separate from local completion.
The shared owner keeps PBS/host allocation and scheduling; #246/#247/#250 are not
silently closed by verifier threading. Do not hotpatch the independent research
campaign, restart retired C12/rank-24 work or claim a new category from these
known-family controls.

Local evidence is in the external `theory-verifier-parallel-*` qualification
units, with selected source, input bytes, original CATEGORY records, progress,
test logs and scheduler observations. Private deployment/auth files remain local
and are not part of this report or the deliverable. After independent receiving,
retain the needed reports, inputs/proofs and tested source or recoverable diff;
retire duplicate transfers and temporary checkouts under the existing lifecycle
rules, not by creating a new permanent evidence service.

## Standalone publication qualification

The publication is assembled from reviewed main `07c9c6561`, preserving the
upstream numerical/full-chain changes rather than publishing the older combined
development branch. The changed mathematical and direct-consumer sources match
the final measured implementation. Existing credentials, cluster configuration,
qualified environments and raw scheduler records remain local. The source below
is the publication checkout; commands reuse its configured environment:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
    --project="$JULIA_VERIFY_PROJECT" prototype/jl/verify_parallel_test.jl
"$JULIA_BIN" --startup-file=no --history-file=no --threads=4 \
    --project="$JULIA_VERIFY_PROJECT" prototype/jl/verify_parallel_test.jl
"$JULIA_BIN" --startup-file=no --history-file=no --threads=4 \
    --project="$JULIA_VERIFY_PROJECT" prototype/jl/verify_scalar_progress_test.jl
"$JULIA_BIN" --startup-file=no --history-file=no --threads=4 \
    --project="$JULIA_VERIFY_PROJECT" prototype/jl/matrix_hexagon_test.jl
"$AUTOTQFT_PYTHON" -B -m unittest -v \
    autotqft.verification.category_test.CategoryCoreTest \
    autotqft.verification.category_test.NativeCategoryCoreTest \
    autotqft.verification.category_test.NativeMatrixWitnessTest
```

On the publication tree, all commands above pass: 51 one-thread block assertions,
73 four-thread block assertions, 42,897 progress assertions, 6,842 matrix-hexagon
assertions, and 52 public/selected-witness tests in 542.354 s with no skips. The
complete D(A4) control passes both generic and splitting proof routes. These are
fresh publication-tree regressions; the remote timings above remain the original
fixed-input measurements, not a benchmark rerun under another source label.

The ordinary pre-push hook runs the common development gate on the clean final
commit. Independent review remains required before merge; neither these focused
tests nor the performance samples establish full release or live-agent research
qualification.

## Scalar granularity correction — 2026-10-12

The independent review of PR #255 identified a real efficiency regression on
complete pointed scalar inputs: dispatching each label quintuple created almost
one work item per cheap predicate. The serial callback/iterator allocation and
parallel admission/publication locks could cost more than the equations.

The mathematical owner now groups the remaining scalar label loops under each
`(a,b)` pair, for both pentagon and hexagon traversal. The equations, traversal
order within a block, support-certified zero predicates, exact total counters
and first counterexample are unchanged. `EquationBlocks.jl` still owns only
bounded admission, private progress/scratch and joined failures; it needs no
new batching policy, size threshold or alternate verifier. Matrix input-row
blocks retain their existing prefix reuse and are unchanged.

A complete cyclic rank-six regression checks the full positive pentagon and
both hexagon denominators in one/four-thread execution, then checks the same
first counterexample with multiple failing blocks. All **59 one-thread and
85 four-thread block assertions** pass. The **42,897 exact-progress assertions**
and **39 selected public consumer tests** pass without skips. The public
selection includes complete/adverse scalar and genuine-multiplicity inputs in
both thread configurations, original-byte cold reads and native failure
classification.

The original review's C32 workload was repeated through
`verify_record(..., braided=False)`, retaining the original record and
reopening it. Complete N uses cyclic addition; every admissible nonunit F is
one, and R is empty. All three configurations return the same positive checks,
original input and **33,554,432 pentagon predicates**.

| Source / threads | Complete public path, seconds | Pentagon phase, seconds |
| --- | ---: | ---: |
| Main `07c9c6561`, 1 | 33.062 | 5.468 |
| Corrected scalar blocks, 1 | 33.656 | 5.549 |
| Corrected scalar blocks, 4 | 28.935 | 1.630 |

The corrected serial path is near the baseline in this sequential shared-host
sample; the former large regression is absent. Four threads improve the
pentagon phase and the complete public path. These are measurements, not a
universal speedup guarantee. The smaller C16 public control also preserves all
1,048,576 predicates and cold reads; its roughly 12–13.5 seconds total is
dominated by startup and surrounding work.

Separate warmed C16 calls give about 0.43–0.45 seconds for corrected serial
execution and 0.30 seconds for four threads, including associator preparation.
Steady cumulative allocations return to about **61 MB** in both modes, compared
with about **883 MB / 1,957 MB** on the reviewed serial/four-thread implementation.
These are cumulative allocations, not peak RSS. No timing threshold or rank
special case is added to the verifier or its scientific tests.

The same-cause audit includes both scalar traversals, matrix row granularity,
progress/counterexample behavior and the public original-record consumers.
Matrix kernels and the shared admission engine were not changed. The original
remote multiplicity benchmark remains evidence from its producing revision;
it was not rerun or relabeled as a new measurement. This correction does not
qualify the full release, live-agent research or PBS site behavior. Updated-head
independent review and merge remain separate.

## Matrix granularity follow-through — 2026-10-12

The later independent review of `39d8cb8fe` also measured a cheap matrix-encoded
C32 input. Although its conclusions reported no additional actionable finding,
its numbers exposed the analogous serial overhead: 45.18 s on the base versus
48.39 s on that head, with pentagon time increasing from 5.16 s to 8.84 s.
The already corrected scalar path does not qualify this different encoding.

A bounded allocation probe reproduces the cause on complete matrix C16.
Warmed cumulative allocation is about 1.403 GB on that head versus 0.454 GB
on the original serial base. Sampled allocation stacks locate the added work
in the deeply nested per-row iterator states. These are cumulative allocations,
not resident-memory peaks or a mathematical complexity lower bound.

The matrix pentagon now dispatches one fixed first fusion vertex `(a,b,f,m1)`.
Its other input-row loops execute inside that block. This partitions exactly
the same row domain: each original row has one such vertex, and retains all
its output coordinates and contraction indices. Row-local prefix/product reuse
and worker-local column indexes are unchanged. Distinct `m1` basis vectors
remain separate blocks, providing parallel work in the rank-17 control;
this does not promise balanced blocks for arbitrary fusion rules.
The warmed C16 allocation returns to about 0.454 GB.
The matrix hexagon's independent label ranges use a standard Cartesian product,
with reversed bindings to retain their existing traversal order and avoid
nested outer iterator states. No second mathematical verifier is introduced.

Pentagon traversal now orders the first vertex before the remaining labels.
Serial and parallel runs select the same first counterexample in that order;
when several counterexamples exist, its coordinate need not equal the previous
version's first coordinate. Every reported coordinate is an actually checked
failure. This does not rewrite or invalidate an original retained proof.

The public thread setting remains explicit. There is no rank/multiplicity
threshold, auto-tuning experiment, new scheduling interface or scientific
admission policy. Arithmetic that mutates shared operands still stays serial.
The shared admission/progress implementation and all selected-source callers
remain unchanged.

Qualification passes 70 one-thread and 101 four-thread native block assertions,
42,897 exact-progress assertions and 6,842 matrix-hexagon assertions: 49,910 in
total. The 52 selected public/selected-witness tests pass without skips in
529.497 s. The expanded public batch exercises scalar, one-dimensional matrix
and genuine-multiplicity inputs, each with valid, false-F and false-R cases in
both thread configurations. Complete counts, strict-unit accounting, original
input immutability and cold reads remain covered. D(A4) passes both generic
and splitting proof routes. No live agent or broader release is qualified.

Fresh complete-path comparisons use the original `07c9c6561` sources and a
fixed snapshot of this correction, the same supplied inputs, the same local
environment, and sequential runs. Every call executes public verification,
retains its original record and cold-opens it. For each of the three inputs,
the original input, outcome and mathematical checks agree across configurations.
The exact pentagon totals
are 33,554,432 for scalar C32, 1,048,576 for matrix C32 and 20,190,001 for
rank-17/max-15; the last also checks all 156,226 hexagon predicates.

| Input / execution | Whole path (s) | Pentagon (s) | Child CPU (s) | Sampled tree RSS (GiB) |
| --- | ---: | ---: | ---: | ---: |
| Scalar C32 / original serial | 33.524 | 5.374 | 36.814 | 1.903 |
| Scalar C32 / corrected serial | 33.660 | 5.647 | 37.188 | 1.894 |
| Scalar C32 / corrected four threads | 55.008 | 1.649 | 65.916 | 1.575 |
| Matrix C32 / original serial | 44.984 | 5.110 | 49.207 | 6.218 |
| Matrix C32 / corrected serial | 44.143 | 4.737 | 48.512 | 5.876 |
| Matrix C32 / corrected four threads | 39.794 | 1.969 | 52.313 | 7.328 |
| Rank-17/max-15 / original serial | 109.013 | 84.940 | 116.430 | 2.633 |
| Rank-17/max-15 / corrected serial | 112.168 | 87.453 | 120.463 | 2.597 |
| Rank-17/max-15 / corrected four threads | 47.447 | 24.786 | 119.956 | 2.448 |

These are single sequential shared-host samples, not exact peak-RSS bounds or
universal speedups. The heavy matrix whole path improves by 2.30x with four
threads, with about 3% more child CPU. Matrix C32 improves too, while using
more sampled memory; serial differences and all original measurements remain
visible. The anomalous scalar four-thread whole-path result is retained, not
discarded because its pentagon phase improves. Two further calls on the same
fixed source take 30.160 and 29.197 s, with pentagon times about 1.62 and 1.61 s;
an intervening call on `39d8cb8fe` takes 28.899 s. All preserve the same original
input, checks and 33,554,432 predicates. Added arrival timestamps put about
27--28 s before the pentagon in the corrected repeats; retention and cold read
each take less than 0.01 s. The 55 s sample had no absolute arrival timestamps,
so its specific extra pre/post-phase cause is not established. The large
whole-path anomaly did not recur, but these controls do not promise stable
startup latency or a universal scalar speedup.

Original reports and measurements above keep their producing-source scope;
they are not relabelled as qualification of this matrix change. This unit does
not requalify live-agent research, arbitrary arithmetic backends, the complete
release or a PBS site. Its updated head needs independent review before merge.
