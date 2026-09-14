# Generic ED memory planning and production use at new sizes

This increment tightens parameterized ED resource estimates and removes an
ambiguous requirement to repeat progress qualification before each long run.
Supported new sizes use the ordinary implementation directly. Historical
pilots remain optional; no same-size benchmark, reference solve or cost trial
is an admission requirement. Per-result convergence, precision and coverage
checks retain their scientific role.

Evidence is retained under work key `numerical-memory-planning-v4r_jnwr`.
None of the eighteen scientific runs was repeated. Original physical inputs, spectra and
measurements remain unchanged. This is a methods/cost qualification, not a
new phase result or an integrated full-chain release.

## Changes

- Adaptive history uses the configured doubling ladder when the initial
  width bounds the exterior window and optional counting cannot change the
  start. Thus 4-to-6 and 4-to-8 reserve the preceding width four, rather than
  five or seven. Fixed requests charge no previous frame. Larger exteriors
  and count-adjusted starts retain a conservative possible-path envelope.
- COO construction and raw Hermiticity checking happen successively.
  Their live peaks are maximized; the resulting assembly workspace remains
  separately reserved for allocator retention during solving. A lifetime
  control observes that the COO buffers are gone before the Hermiticity call.
  Logical deallocation does not promise an immediate RSS decrease.
- Native retention follows the actual double scalar type. A real request
  reserves half an additional estimated solver workspace; a complex request
  retains two. The returned-frame, previous-window, native basis, projected
  solve, reference and complementary-probe allocations remain accounted for.
  Native algorithms, accuracy requirements and spectral decision rules are
  unchanged. Tighter estimates can admit a representation or window that the
  earlier estimate would have refused.

## Allocation evidence

Fresh real and complex controls use the same 65,536-dimensional diagonal
Hermitian action, k=16, two LOBPCG/GD sequences, 32 iterations per native call,
and four allocated library threads in independent processes. These are bounded
allocation observations; partial returns establish no spectral correctness.

| Arithmetic | Measured process peak GB | Previous estimate GB | Revised estimate GB |
| --- | ---: | ---: | ---: |
| float64 | 0.802 | 2.238 | 1.215 |
| complex128 | 3.832 | 4.257 | 4.257 |

Both paths retain memory after native destruction and garbage collection.
The complex allowance remains necessary in this control; applying it equally
to real arrays was excessive. The new estimate also covers the older complex
allocation record. These observations qualify a practical allowance, not a
portable mathematical memory bound.

Eighteen retained larger requests are re-planned from their original physical
inputs without loading state archives or calling an eigensolver. They cover
dimensions 32,768 through 1,048,576, real/complex actions, CSR/matrix-free
representations, default/robust calls, reused/cold expansions, interacting
torus and number/parity-sector cases. Every revised estimate covers the
recorded process peak. Representative comparisons use decimal GB:

| Request | Original recorded estimate | Revised estimate | Original process peak |
| --- | ---: | ---: | ---: |
| Complex chain, D=262,144, 4-to-8 reuse | 14.289 | 11.109 | 9.252 |
| Checkerboard, D=658,008, fixed six | 24.551 | 21.704 | 15.019 |
| Checkerboard, D=658,008, 4-to-6 | 28.882 | 25.263 | 18.796 |
| Real CSR, D=1,048,576, robust 4-to-8 | 28.719 | 16.815 | 6.392 |
| Earlier complex underestimation, D=524,288 | 20.322 | 35.898 | 25.355 |

The checkerboard adaptive job's separately sampled C process-tree peak is
18.831 GB. Grants, planning estimates and measured peaks remain distinct.
The last table row deliberately preserves its historical inadequate estimate;
the later allocator reserve is retained in the revised calculation.

## Validation and limits

New controls cover planning at previously unused sizes with both dense and
native trial solvers disabled, growth-path envelopes including changed starts
and wide exteriors, real/complex arithmetic, and the sparse assembly lifetime.
Affected public planning, sparse/sector representations and execution consumers
pass together with their existing numerical correctness controls: 207 tests
in 109.635 seconds with four allocated library threads. The original two-stage
checks also pass. The first lifetime test failed because its Mock retained
the arrays being observed; using a non-retaining wrapper fixes the test and
leaves the physical implementation unchanged.

The ordinary G0/G1 gate passes on the frozen final executable source in
238.804 seconds, peak child RSS 2.773 GB, with four allocated threads.
Current executable/dependency bytes match that snapshot. Documentation
privacy and ledger validation pass; workers and their observer have ended.

Some estimates remain substantially above successful-run RSS: planning covers
the configured maximum window, larger robust workspace and conservative
retention even when a run finishes with less live storage. This is not an
accurate point prediction. A discrepancy motivates review of array accounting
and allowances, not a mandatory trial at each new size, a size whitelist, an
automatic estimator-training system, or a walltime/RSS termination threshold.
No production benchmark catalogue or new controller is introduced.
