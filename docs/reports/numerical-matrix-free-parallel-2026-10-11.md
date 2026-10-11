# Shared-memory matrix-free ED qualification

This work addresses [issue #241](https://github.com/TanTsiChen/autoTQFT/issues/241).
The scientific input, standard SLEPc solvers, requested accuracy, charge
coordinates, fermionic signs and momentum conventions are unchanged.

## Implementation boundary

`numerical.binary_rows` compiles the existing independent output-row loop with
Numba `prange` and `parallel=True, fastmath=False`. A worker initializes and
accumulates its own complete output rows. Input vectors and coordinate tables
are shared read-only; there is one output array, with the original accumulation
order within each row. The compiler and its native thread pool are reused,
without creating a Python pool for each Hamiltonian action.

The compiled representation covers fixed-population binary supports, including
ordinary momentum reduction. Other supports and local spaces retain the
existing NumPy action, as do small problems below the existing compilation
threshold. Numba remains optional. Neither the eigensolver nor symmetry
enumeration was replaced, and no dense/CSR many-body Hamiltonian was introduced.

The caller sets `NUMBA_NUM_THREADS` before importing Numba. BLAS settings alone
do not configure its thread pool. The numerical implementation takes arrays and
coordinate tables; it neither imports an execution backend nor chooses a host,
scheduler or thread allocation. Local/PBS thread-environment propagation is a
separate execution delivery. See the native [parallel-loop](https://numba.readthedocs.io/en/stable/user/parallel.html#explicit-parallel-loops)
and [thread-count](https://numba.readthedocs.io/en/stable/user/threading-layer.html#setting-the-number-of-threads)
semantics.

## Original combined qualification

Before separating numerical and execution publication, the selected checks
comprised 147 passing test executions:

- Eight compiled-action controls and 74 local/PBS execution controls. They
  include real and complex actions, JW signs, short translation orbits,
  charge-plus-momentum reduction, cross-byte and near-full 63-site ranking,
  vector/block inputs, C/Fortran/strided views, unchanged inputs, and optional
  NumPy fallback. One-, two- and four-thread actions agree exactly in these
  controls.
- Eleven native solve controls in each of separate real-double and
  complex-double processes. Default LOBPCG and robust GD are compared with full
  diagonalization. A disconnected-ring control recovers the complete twofold
  ground space, not just accurate individual residuals.
- Thirty Hamiltonian and thirteen translation controls, including retained
  states and detached measurements.

The local and PBS thread controls start actual Python children and inspect
Numba's initialized pool, including overriding a conflicting supplied setting.
The broader kernel tests exercise actual parallel numerical work.

An initial combined regression invocation incorrectly preloaded real PETSc
before a test requiring complex PETSc. It was corrected to use the documented
separate processes; no production scalar conversion was added.

Source-lifecycle checks, the 28-case privacy self-test and the changed-file
privacy scan pass. The original aggregate-base publication command stopped at inherited historical
privacy findings; that run is not reported as passed. The independent current-main
assembly below excludes that aggregate ancestry.

## Larger physical workloads

The source baseline is `e8a5f6d538d2c9a755f69c3b7f17b1b7e44d68b2`.
The candidate kernel's SHA-256 is
`be92eb60e706f8b96ec05a65de49c86aa787a827477c6102b54c4c8252e02e44`.
An immutable source/input snapshot, exact benchmark scripts, job records and
raw observations are retained in the external numerical parallelism work unit.
No existing research job or its source was changed.

The physical workload is the honeycomb spinless-fermion benchmark with
nearest hopping `-1`, further hoppings `0.58` and
`-0.6 exp(±0.4π i)`, density interaction `1`, and site filling `1/6`.
The input remains an ordinary lattice contract, using the independently checked
supercell converter. The 36-site torus repeats supercell rows `(1,1),(-1,2)`
`2×3` times; the 42-site torus repeats `(1,2),(-1,5)` `3×1` times.
The 36-site case has six particles, charge dimension 1,947,792 and
momentum `(0,0)` block dimension 324,516.
The 42-site action case has seven particles, charge dimension 26,978,328 and
momentum `(0,0)` block dimension 8,992,776.

### Fixed-iteration development-host control

Both calls request three states with cold LOBPCG, seed 184, absolute residual
`1e-8` and 800 maximum iterations. Both return only two states. This is a
matched partial-return control, not a full-window convergence pass.
The two recomputed residuals are approximately `1.22e-7` and `1.58e-7`
in both versions, above the request; the existing diagnostics correctly report
both as unmet. Matching versions alone does not qualify that requested accuracy.

| Quantity | Original serial action, 4 declared threads | Parallel action, 4 threads |
| --- | ---: | ---: |
| Solve time, including returned-pair checks | 552.184 s | 188.970 s |
| Time inside Hamiltonian actions | 505.263 s | 142.240 s |
| Remaining solve time | 46.921 s | 46.730 s |
| Process CPU time / solve elapsed time | 0.998 | 3.145 |
| Peak RSS through the solve | 914,227,200 B | 916,406,272 B |

The whole solve invocation accelerates 2.92×; Hamiltonian actions accelerate
3.55×. Returned energies are identical, and the returned-span difference
`norm(V_parallel - V_serial @ (V_serial† @ V_parallel))` is
`4.07e-14`. This shared-host run is corroborating evidence; the isolated
compute-node comparison is recorded separately.

### Complete-return control

With 1200 permitted iterations, the old
LOBPCG returns all three pairs at iteration 832, but one recomputed residual
is `3.19e-8`, above its `1e-8` request despite the native convergence estimate.
The final check again correctly reports this. Qualification therefore uses an
explicit same-H standard GD refinement after LOBPCG, in both implementations.
The original LOBPCG result is retained and reused for its baseline refinement.
This does not add an automatic fallback or change production accuracy defaults.

All three runs return the requested three states, each with an independently
recomputed absolute residual below `1e-8` and a passing orthonormality check.
All run sequentially on one otherwise idle PBS compute node, using the same
qualified MKL/native environment and physical inputs.

| Quantity | Original serial action, 12 declared threads | Parallel action, 4 threads | Parallel action, 12 threads |
| --- | ---: | ---: | ---: |
| LOBPCG plus explicit GD, including returned-pair checks | 924.168 s | 293.300 s | 218.284 s |
| Hamiltonian actions within those calls | 873.132 s | 251.976 s | 165.461 s |
| Remaining solve time | 51.036 s | 41.324 s | 52.822 s |
| Peak RSS through the calls | 1,444,143,104 B | 1,497,387,008 B | 1,441,484,800 B |
| Maximum final absolute residual | 9.17e-9 | 9.75e-9 | 9.17e-9 |
| Whole solve speedup | 1.00× | 3.15× | 4.23× |

Times include the initial cold solve even when its output was retained before
the baseline refinement; they do not substitute the shorter refinement-only
process time. Peak RSS for that baseline is the larger of its initial and
refinement process peaks. Construction and file export are separate from these
solve timings.

The twelve-thread case holds BLAS settings fixed against the old action and
returns identical energies and a matching subspace to floating-point precision;
its returned-span difference is `2.12e-15`. The four-thread case also changes
BLAS thread settings, so its
native numerical trajectory can differ: its maximum energy difference is
`7.64e-14`, and returned-span difference is `9.82e-8`, with the requested residuals
met. This distinction prevents attributing every iteration/time change to the
Hamiltonian kernel alone. The local matched four-thread control above isolates
that change separately.

### Larger-action control

The 42-site control passes all eighteen mode/thread/width combinations. Each
performs three actions, keeping its first-call timing separate; the table shows
the mean of its two subsequent calls in seconds. Input arrays are the same
seeded complex128 columns, shared across thread counts. Every call agrees
element-for-element with the original serial action (`maximum_error = 0`).

| Action | Threads | One column | Five columns | Fifteen columns |
| --- | ---: | ---: | ---: | ---: |
| Original serial | 1 | 11.675 | 21.202 | 42.193 |
| Parallel kernel | 1 | 12.192 | 21.636 | 43.029 |
| Parallel kernel | 2 | 6.624 | 12.253 | 24.487 |
| Parallel kernel | 4 | 3.600 | 6.782 | 13.723 |
| Parallel kernel | 8 | 1.937 | 3.748 | 7.751 |
| Parallel kernel | 12 | 1.766 | 3.230 | 6.430 |

Eight threads accelerate these actions 5.44–6.03×; twelve accelerate them
6.56–6.61×. CPU time/elapsed time is about 7.1–7.3 at eight threads and
9.4–10.0 at twelve, corroborating actual multicore use. The one-thread parallel
kernel is about 2–4.4% slower here; the gain is from useful concurrent work,
not a claim that the new kernel improves every execution configuration.

The entire action-control process takes 1051 seconds, including coordinate
construction, random inputs, initial calls, comparisons and all repeated calls.
Peak RSS reaches 2.302, 4.031 and 8.369 GB for widths 1, 5 and 15 respectively
(decimal GB). This is the process high-water mark in one sequential test, not
an independent per-thread memory measurement. No Hamiltonian matrix is stored.

These are fixed development experiments, not new production defaults or
per-size admission tests. They do not requalify every physical model or imply
that a thread allocation makes other matrix-free representations parallel.

The parallel row loop creates no arrays proportional to
`threads × Hilbert-space dimension`. Existing vector, output and coordinate
storage therefore remains unchanged; native thread-runtime overhead belongs
to the process allowance. The larger action reference intentionally retains
both reference and candidate outputs for comparison, so its process peak is
not an estimate for a production eigensolve.

## Closeout

The existing row action now provides measured shared-memory acceleration while
retaining the same standard solve interface and numerical checks. The control
job exits successfully and releases its PBS allocation. The original long
research job remains on its unchanged source and requests.

The external work unit retains the source/input snapshot, final change patch,
test logs, benchmark scripts, requests, numerical JSON, comparison records and
native runtime details. Selected state arrays remain in the local test output
and compute-node benchmark directories; the large action arrays are temporary
and leave memory when the test process exits. Private host profiles and
operator-specific thread choices stay outside the repository. This is local
implementation/qualification closeout; no publication or whole numerical
release is claimed.

## Earlier combined publication

The earlier combined publication built on PBS #227 head `561886833`, which had
received merged main `aae848e5a`. That review included the parallel-action change,
thread propagation, their controls and guidance. Main's corrected local C
lifetime implementation was preserved; no old execution file was copied over it.

The kernel bytes exactly match the SHA-256 above, retaining the large-workload
measurements at their actual source. Current-assembly qualification covers all
eight compiled-action, 30 Hamiltonian and 13 translation controls; 11 standard
ED solve controls in each real/complex process; 16 existing finite-DMRG
composition controls; and 80 local/PBS execution controls. All pass. One initial
combined kernel-test process loaded real PETSc before a complex translation
solve; that consumer was rerun in a separate process, with no production change.
Source-lifecycle and the common development gate qualify this scoped assembly.

These results retain their producing source and scope; they do not qualify a
later publication merely because it includes the same report.

## Numerical-only publication

The successor numerical publication starts directly from main `ea5e644f6` and
selects only `numerical.binary_rows`, its action and solve controls, the numerical
README and this report from original commit `054e13941`. The three Python files
are unchanged. The execution environment increment is published separately;
neither that increment nor the PBS command repair is a numerical dependency.

Direct qualification supplies the standard thread environment before Python
starts and exercises the numerical path with the execution package unavailable.
Numerical acceptance concerns physical actions, eigenpairs, residuals and
subspaces. Execution acceptance concerns the requested child environment.
For managed runs, receive that environment support before enabling parallel jobs
so the existing declared thread allocation also configures Numba's pool. This
deployment ordering does not require scheduler knowledge in the numerical core.

Original active jobs retain their frozen runtime and inputs. No new larger
performance claim follows from the publication split; the original timings above
continue to refer to their original workloads and source. Current-head validation
is recorded in the successor PR.
