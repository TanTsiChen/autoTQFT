# General MPO compilation: unchanged-input qualification

The numerical owner receives `T-NUMERICAL-GENERAL-MPO-COST` from the full-chain
handoff, starting at `957005d3`. The original 3x3 periodic and open physical
inputs now pass their 8 GiB MPS preflight. The periodic request also completes
through the existing durable C job and reopens as a finite variational result.
This resolves a compiler/consumer capability problem; it does not establish a
converged ground state, a ground manifold, a gap or a TQFT.

Evidence and frozen sources are retained in
`WORK/numerical-mpo-compilation-fws4u4zh`. Original inputs remain under
`WORK/fullchain-candidate-evolution-zaaka4nb/followthrough-recovery-01/numerical-run`.
No lattice proposal is regenerated, no boundary is silently changed, and no
category data or research MPO is required by the numerical interface.

## Diagnosis and repair

The instrumented original periodic preflight takes 344.308 seconds and refuses
before native tensor construction. Its measured peak RSS is 370,769,920 bytes,
not an OOM. Exact compilation takes 228.391 seconds, including 108.328 seconds
spent repeatedly scanning accumulated terms for a storage proxy. Matrix
canonicalization across compilation and Hermiticity takes 139.410 seconds;
site-operator registration takes 83.537 seconds. These nested timings are not
additive. Native graph construction itself takes only 0.422 seconds.

Occurrence-specific operator names prevent TeNPy's graph from sharing equal
local prefixes/suffixes. Reusing names alone reduces the maximum bond from
8,108 to 3,062, but still estimates 36,021,101,568 compilation bytes. That
intermediate refusal is retained; it is not reported as a successful repair.

The final change remains within the existing physical compiler and native MPS
adapter:

- Maintain the same symbolic storage count incrementally, including exact
  cancellations. Memoize exact local normalization with a bounded standard
  per-stage LRU cache and an explicit storage reserve. Rational entries retain
  their already canonical form. Cache eviction repeats work; it drops no term.
- Register each shared native local operator once per site. Use TeNPy's public
  `OnsiteTerms`/`MultiCouplingTerms` and its `middle_op` split. The former spatial
  midpoint can leave nearly every operator of a long coupling on one side.
  Geometry, physical ordering and JW strings are already fixed by the shared
  compiler; the native adapter adds none.
- Estimate Python grid slots separately from occupied native blocks. TeNPy's
  graph creates unbunched virtual legs, and `grid_outer` allocates occupied
  blocks rather than a dense virtual-by-physical tensor. Keep metadata, copy,
  runtime and allocator margins. Symbolic object estimates remain conservative;
  neither the estimate nor the measured RSS is a portable RSS theorem.
- Expose term counts and native term/graph/build progress during public planning
  and job execution. A construction refusal includes estimated/allotted bytes,
  term/operator counts, maximum bond and occupied/total grid slots. Progress
  records contain physical counters, not target-aware context.

There is no model-name branch, approximate MPO truncation, new eigensolver,
controller, physical contract or required executable-MPO input. The supplied
research representation with maximum bond 464 is not imported: the generic
native route now admits the original request. No minimum-bond claim is made.

## Original-input costs and physical action

Both plans retain 18 six-dimensional factors and the full dimension
`101559956668416`. All approximate arithmetic is `float64` for these proved-real
Hamiltonians. Periodic and open remain distinct physical instances.

| Quantity | Periodic original | Periodic repaired | Open original | Open repaired |
| --- | ---: | ---: | ---: | ---: |
| Canonical tensor products | 10,423 | 10,423 | 4,633 | 4,633 |
| Maximum graph bond | 8,108 | 818 | 2,318 | 380 |
| Python grid slots | 615,896,268 | 3,980,628 | 53,990,064 | 920,364 |
| Compilation estimate, bytes | 574,941,369,984 | 3,654,558,400 | 51,758,476,608 | 1,718,981,280 |
| Preflight elapsed, seconds | 344.308 | 29.060 | 118.512 | 11.827 |

The old diagnostics time nested functions; the changed preflight uses the public
method request. These are observed complete-path costs, not a precision
microbenchmark or a hardware/parallel speedup claim. A second compilation,
as needed by a fresh compute worker, takes 29.434 and 12.015 seconds. Both calls
are included explicitly; no cross-process compiler cache is claimed. With the
observed reduction, a new persistent MPO artifact or controller is not justified
for this delivery. Planning still compiles synchronously, now with visible
progress; that remaining latency is an explicit implementation limit.

For each boundary, eight specified product columns compare the native MPO with
the independent literal Hamiltonian interpreter. Every nonzero output amplitude
is checked, and an uncompressed native MPO-on-product-MPS contraction supplies
the full column norm to check outside-support error. Maximum amplitude errors
are `1.78e-15` and `8.89e-16`; maximum absolute signed outside-support norm-squared
differences are `5.69e-14` and `7.11e-15`. No full physical vector or matrix is
allocated. These are complete actions on the selected columns, not enumeration
of all `6^18` columns. Qualification peaks, including repeated compilation and
column contractions, are 1,069,432,832 and 473,071,616 RSS bytes.

## Durable execution and preserved evidence

The unchanged periodic `chi_max=8`, `max_sweeps=4`, seed-1701 request is planned,
submitted, monitored, collected and reopened through ordinary numerical/C
interfaces. Four threads and the original 8 GiB job allocation are declared;
the developer pool is 32 GiB. Walltime is a review estimate, not a kill rule.
Startup, compiler output, sweeps and state persistence are inspected.

Public planning takes 31.531 seconds; the C job takes 44.130 seconds and the
whole plan-to-reopen check takes 77.677 seconds. C observes a peak process-group
RSS of 883,310,592 bytes against a 4,648,314,336-byte execution estimate. The
native solver records five sweep rows: TeNPy 1.1.1 tests `sweeps > max_sweeps`
in its stopping criterion. The four-sweep option is unchanged. `native_sweep_stable` remains
false. The result is retained as one variational state with explicit uncertainty,
not promoted to a ground-state result. The reservation is released. Small local
blocks and serial symbolic compilation need not consume the whole thread ceiling;
this check makes no parallel-performance claim.

All three original unavailable attempts reopen with compilation and solving
prohibited. A fresh zero-solve-slot worker receives those refusals without target
data. All 14 original files, totaling 6,034,160 bytes, remain unchanged. New
successful compilation and execution do not rewrite those historical attempts.

## Qualification and delivery boundary

All 192 native/public controls pass in 83.529 seconds. They include small complete
Hamiltonian comparisons, all seven finite local-space families, real/complex and
graded/charged actions, long-range shared factors, MPS measurements, ED spectral
consumers, history and durable jobs. New focused controls verify complete
long-range action, diagnostic refusal before grid allocation, public progress
projection and incremental counts through cancellation. A faulty external test
driver initially recursively executed tests under multiprocessing spawn; that
attempt is retained and excluded. Adding its missing main guard fixes the driver,
without changing production code or accepting its errors as numerical failures.

Final ordinary G0/G1 passes in 337.013 seconds with a 2,662,187,008-byte peak
child RSS. All six changed source/test files match the qualified frozen source;
final documentation, ledger and outbound reviews pass. Full-chain `9da60b48`
contains the prior numerical delivery and has unchanged versions of the three
affected implementation modules. Receiving this new repair and publication
remain separate owner actions. Scientific-focus review: this unit
unblocks an observed physical-model consumer using general standard-library
construction; it does not start a new phase-research campaign or require a
benchmark for every larger geometry.
