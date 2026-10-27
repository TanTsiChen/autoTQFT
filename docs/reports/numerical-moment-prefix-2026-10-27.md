# Shared finite-MPS moment contractions

The local-product moment operation now reuses identical initial factor
sequences. This addresses the repeated work tracked in
[#609](https://github.com/TanTsiChen/autoTQFT/issues/609). It preserves every
Hamiltonian term, native charge blocks, double precision, state norms and
complex matrix elements. There is no state truncation, new solver, research
policy or physical acceptance threshold.

The motivating retained 36-spin study spent 40,556 seconds measuring the full-H
variance of a bond-8192 state after 35,225 seconds of refinement. Its 541
centered products cover 4,812 sites when counted independently. Those costs
justify investigating repeated contractions; they do not make variance
mandatory or qualify a speedup at that bond. The original study continues with
its unchanged source.

## Operation and memory boundary

TeNPy still owns local operators, MPOs, exterior environments and charge-block
tensor contractions. Its terms-sum expectation evaluates a single supplied
operator; it does not provide the inserted product times H used here. Native
`MPO.variance` remains a separate full-network alternative.

A small factor-prefix tree groups only identical initial sequences. Each
endpoint retains its original term index and coefficient; summation still uses
the original term order and `math.fsum`. Constants, overlapping supports,
complex local factors and native Jordan-Wigner strings are included. At a
branch, only the smaller completed input remains live. The largest remaining
continuation runs iteratively, avoiding a retained tensor for every site along
a long identity/JW string.

Execution and the existing metadata-only estimate consume the same tree. The
estimate includes native exterior caches and simultaneously held branch inputs,
including their actual charge shifts and complex promotion. Energy, centering
and loading remain separate stage peaks. No preceding solve is reserved.
`contracted_sites` now counts the shared product-site operations;
`term_support_sites` records their unshared summed support. Neither includes
exterior-environment construction.

An earlier alternative retained the expanded tensor with a physical leg across
branches. In the 18-spin kagome, bond-512 control, it reduced the complete call
from 4.51 to 1.38 seconds but increased traced allocation from 113.31 to
153.99 MiB. The selected smaller-prefix path took 1.77 seconds and 132.07 MiB
in that comparison. This trades some of the possible speedup for lower memory
occupation without changing the scientific calculation. Merely changing the
local operator contraction order gave only about 2–5% whole-call improvement.

## Review correction: completed-operation lifetimes

Independent review of `520217083` found a reference cycle in the nested
recursive traversal. The function captured itself and the native environment,
so returning a scalar result did not release the completed MPO cache. The
memory estimate's corresponding traversal also captured itself and retained
the supplied MPO and metadata. Native tensor contractions and numerical values
were correct; serial workspace reuse was not.

A separate 10-site complex hard-core-boson cross-moment probe confirmed this
with ordinary Python garbage collection enabled. Six serial calls left one or
two completed environments alive, each holding 103,200 bytes of cached arrays;
the original unshared implementation left none. The benchmark's previous
intervening `gc.collect()` hid this lifetime difference.

Both traversals now pass the recursive callable as a stack argument instead
of capturing themselves. This removes the ownership cycle without changing
contraction order, formulas, truncation, precision or memory allowances. Normal
returns and handled exceptions release the operation-owned references. As
usual, a caller retaining an exception traceback retains its referenced frames;
the failure controls handle and release that traceback before checking lifetime.

Two new regression tests cover 24 subcases: repeated variance and cross-moment
calls, their planning calls, and exceptional exits. Automatic cyclic collection
is disabled in these controls, so it cannot conceal retained objects. Every
subcase fails on the reviewed implementation and passes after correction.
The independent six-call probe with ordinary GC also leaves zero completed
environments after every corrected call, with identical matrix elements.

The public benchmark now measures three consecutive calls per allocation trace
and performs no intervening manual collection. This checks the claimed serial
workspace boundary rather than assuming that the previous call was released.
These lifetime checks concern live buffers, not immediate return of allocator
pages to the operating system.

## Physical and consumer controls

The 51 moment/memory tests and five retained low-space quality controls pass.
They include independent physical matrices and full residual vectors, native
variance, real and complex spin/boson/fermion operators, U(1), parity and
multiple charges, distinct sectors, unequal state ranks/norms/phases, constant
terms, reordered and duplicate products, saved-state reloading, observer
failure, nearly repeated rays and small residuals. Original tensors remain
unchanged. A 96-site periodic one-fermion product ray also gives the exact
energy zero and variance two, including its long native JW string.

The retained-span consumer checks full Ritz residuals, rather than only the
small projected eigenproblem. Passing these tests does not qualify arbitrarily
ill-conditioned coefficient combinations or the completeness of a particular
candidate low-energy space.

## Complete-call comparisons

Baseline modules are from `03db91c23d98e4d6fa45696a0e6566c38e4f241e`.
The benchmark uses the current physical interpreter and native libraries for
both routes. Prepare a seeded complex random ray in the stated sector, make a
native MPS, and compress it once to the requested bond with native SVD. Measure
that same represented state by both routes and independently with the
matrix-free physical Hamiltonian. This preparation is outside the timed call.

These are contraction controls, not ground-state calculations or literature
phase reproductions. In particular, the hard-core-boson and fermion controls
use six particles on eighteen sites to exercise charge blocks; this is not
their catalogue research filling. Hamiltonian parameters and periodic geometry
come from the named input; only the shape is changed.

Each time is the median of three complete calls in alternating order with one
library thread, using TeNPy 1.1.1, Python 3.12.13, NumPy 2.5.1 and SciPy 1.18.0
on arm64. A separate trace measures `tracemalloc` allocation over three serial
calls, alongside the metadata estimate. No manual garbage collection separates
calls. Allocation is not total process RSS. The estimate uses
`runtime_bytes=0` to compare tensor occupation, includes the existing allocator
headroom, and covers the traced peak plus retained input payload in every row.

| Input / geometry / population | Actual bond | Base → shared time (s) | Speedup | Base → shared traced peak (MiB) | Shared estimate (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 210 kagome, 2×3 cells = 18 spins, 9 up | 64 | 1.304 → 0.624 | 2.09× | 9.83 → 10.36 | 15.82 |
| Same | 128 | 1.935 → 0.810 | 2.39× | 26.11 → 27.76 | 45.67 |
| Same | 512 | 4.520 → 1.758 | 2.57× | 113.27 → 132.05 | 216.01 |
| 104 checkerboard HCB, 3×3 cells = 18 sites, 6 particles | 64 | 1.296 → 0.559 | 2.32× | 8.90 → 9.59 | 14.13 |
| Same | 128 | 1.813 → 0.725 | 2.50× | 23.15 → 24.90 | 40.56 |
| Same; requested cap 256 | 176 | 2.075 → 0.840 | 2.47× | 33.24 → 36.46 | 59.98 |
| 103 honeycomb fermion, 3×3 cells = 18 sites, 6 particles | 64 | 1.499 → 0.546 | 2.75× | 11.12 → 10.73 | 17.68 |
| Same | 128 | 2.303 → 0.796 | 2.89× | 30.52 → 30.65 | 52.94 |
| Same; requested cap 256 | 176 | 2.843 → 0.983 | 2.89× | 44.39 → 46.04 | 78.29 |

For these nine controls the new and baseline variances are identical. Their
absolute differences from the independent vector reference are at most
2.57e-13. Planning takes about 8–10 ms. Shared product-site counts fall from
1,638 to 642 for kagome, from 1,716 to 645 for checkerboard HCB, and from
1,638 to 618 for honeycomb fermion.

An initial private performance script mislabeled input 104 as honeycomb
fermion. The table corrects that label and does not turn those results into
fermion qualification. The actual honeycomb-fermion input 103 was then tested
separately, as shown above. The public script uses catalogue paths as identifiers.

Reproduce with the explicit benchmark script, outside the ordinary push gate:

```sh
PYTHONPATH=prototype OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
VECLIB_MAXIMUM_THREADS=1 "$AUTOTQFT_PYTHON" \
  harness/benchmarks/numerical/mps_moment_comparison.py \
  /path/to/baseline-source 210 /path/to/results.json --bonds 64 128 512
```

The baseline argument supplies the two unmodified `mps_moments.py` and
`mps_memory.py` modules; other dependencies are shared and unchanged by this
patch. Use case 104 or 103 for the other operator controls. The script retains
times, absolute differences, native bonds, allocations and complete estimates.

The remaining qualification is large-bond cost in an available compute
allocation and actual scientific consumer benefit. Small/moderate-bond speedups
are not extrapolated to bond 8192. No fresh autonomous campaign, phase result,
first-release acceptance or stopping-policy improvement is claimed here.

The common and numerical development gates, executable-source inventory,
scientific-reference checks and main-relative privacy scan pass. These checks
qualify this bounded implementation change, not the remaining research claims.
