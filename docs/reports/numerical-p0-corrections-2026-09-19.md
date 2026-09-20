# Numerical P0 measurement corrections

This report delivers the numerical-owner repairs for the four PR53 findings
and the two physical-semantics defects in the
[measurement audit](numerical-topological-data-method-audit-2026-09-18.md).
The production changes are `7ca5e680`, `3d5b4363` and `583630a4`, based on the
reviewed `e5383be0` numerical implementation. Evidence lives under
`WORK/numerical-p0-corrections-b0h5cgst`; full-chain receiving and publication
remain separately owned. This is a correctness and consumer qualification,
not a new scientific-agent episode or a phase-identification result.

## Corrected behavior

| Finding | Implementation and evidence |
| --- | --- |
| Origin-dependent Fourier sum | Subtract exact physical positions before float64 conversion, retaining the reference factor and convention. Three-site GHZ results are unchanged at origins zero, `10^16` and `-10^20`, including the vanishing reciprocal-fraction `1/3` mode. |
| Wrong units in reality admission | First-moment allowances scale linearly with each local operator norm; second moments and Fourier allowances scale quadratically. Complex-state controls at operator scales `1`, `1e-6` and `-1e6` pass, while injected inconsistent imaginary moments are rejected. |
| Output omitted from memory admission | Count every requested momentum result, copied requests and serialization before evaluation. Both a rejected low allocation and a complete admitted 20,000-point result are exercised through the public tool. |
| Broken text-only history links | Preserve the logical measurement identity but link to the existing history container when no individual measurement file exists. Resolve both endpoints before computing relative paths, including a symlinked base directory. Rendered public-report links are checked on disk. |
| MPS parity used expectation error instead of amplitude | Contract both parity components using standard double-precision QR and compare the normalized minority amplitude with the state tolerance, as in ED. Do not obtain a small amplitude by subtracting a nearly unit expectation. |
| Mixed-parity MPS entropy appeared physical | Physical entropy and spectra are null; the unchanged mathematical result remains under `schmidt_diagnostic`. TEE retains a null physical gamma, MES refuses an unresolved physical sector, and public retention/history preserves that distinction. |

The MPS parity contraction expands one native site tensor at a time. A QR
factor retains each prefix sector's norm with a row count bounded by the
current bond. It uses existing tensor/workspace admission and never creates
a full physical ket, projects the source or changes its tensors. All physical
arithmetic remains float64 or complex128.

Self-review also reproduced an amplification at MES candidate normalization:
two nearly parallel candidates individually have minority amplitudes zero
and `5e-9`, yet their normalized span contains a component of approximately
`5e-7`. The original `1e-8` admission accepted that span. The repair bounds
each orthonormal column's minority amplitude from the source amplitudes and
combination coefficients. If the bound is inconclusive, it measures the
actual native combination using existing exact MPS summation. The bound
alone cannot reject a valid cancellation; a separate positive control checks
that case. A heterogeneous fermion/boson control also checks that the local
parity definitions follow the physical factors through the region permutation;
the new check must not interpret rearranged tensors in the original site order.
The existing superposition estimate covers the sequential work.

## Dynamic qualification

The clean source snapshot is frozen while its workers run, with four threads
configured through the job environment and separate computation/progress
windows. Small native calls need not use all allocated threads. The selected
suite includes observables, MPS observables, topological observables, native
MPS, numerical public tools, numerical inputs, history and numerical jobs.

The final `583630a4` snapshot passes 309 focused tests in 96.32 seconds,
with a 457,965,568-byte child RSS maximum. Retained Hu/public-cost receiving
passes in 5.54 seconds. Ordinary G0/G1 passes in 311.36 seconds, with a
2,613,592,064-byte child RSS maximum. RSS records use the cumulative maximum
of completed driver children, not an isolated attribution to each stage.
The terminal record is `checks/terminal-03.json`; the corresponding driver,
receiving script and logs retain the `-03` suffix. Workers and watcher exit
at the terminal boundary. One retained checkout and its evidence occupy
approximately 135 MiB; the original Hu archives were read in place.

The parity grid includes spinless and spinful fermions, both majority sectors,
complex pure states and minority amplitudes from zero through equal parity amplitudes.
ED/MPS entropy comparisons include contiguous and disconnected regions.
Tests prohibit full-ket expansion in the production parity path and check
unchanged source tensors. The public parity-unresolved pure-state test performs an actual tiny
DMRG run and then injects a controlled inaccurate state at the load boundary;
it does not claim that the solver produced that injected state.

Actual retained Hu receiving reopens all nine optimized MPS archives from the
three interacting models and compares two physical regions per state with
independent full-state, graded-permutation/SVD contractions. Full-state
expansion is restricted to this developer reference at dimension at most
65,536. Production retains native contractions. Maximum entropy discrepancy
is `8.62e-13` nats; the parity amplitudes agree. All 230 original numerical
files checked remain byte-identical. Reopening is guarded against fresh
ED/DMRG solves.

The actual one-site correlation probe retains the full requested grid:

| Quantity | Result |
| --- | --- |
| Requested momenta | 20,000 |
| 2 MiB allocation | unavailable before Fourier output generation |
| 128 MiB allocation | computed, all 20,000 results retained |
| Planned peak | 112,376,526 bytes |
| Measured incremental Python allocation peak | 53,945,360 bytes |
| Saved analysis JSON | 7,073,885 bytes |

The measured allocation uses `tracemalloc` around the analysis, starting after
the request exists. It is not process RSS or a proof of an allocator-level
bound. The estimate includes margin for request/result copies and serialized
output; it is neither a termination threshold nor a reason to clip the grid.
The result is frozen and reopened through the public study reader.

An initial external probe omitted the required `quality_tolerance` policy
field and stopped before its cost solve. Its failed log is retained; the
corrected probe uses a new output root and the same unchanged production
source. No validation rule was weakened. Preliminary and final attempts
retain distinct scripts, logs and terminal records.

## Delivery boundary

The fixes change fresh measurement/analysis behavior and report rendering.
Completed scientific records remain immutable and are read as their original
evidence; reopening alone does not requalify an older parity check, Fourier
calculation or cost estimate. A corrected measurement is a new explicit
operation. Existing Hu results are compatibility inputs, not reminted results.

Full-chain should receive the three production commits, the contract clarification
and this qualification record, then run its affected shared consumers on the
chosen receiving head before updating PR53. At the remote check during this
work, PR53 remained open at `e5383be0`; no remote PR change is claimed here.

Scientific-focus review: these repairs protect finite-state quantities,
physical admission and inspectable evidence. They add no eigensolver,
controller, mandatory loop construction or research instruction framework.
Structure factors remain optional conventional-order diagnostics; they are
not TQFT target data. Gap/splitting and geometry/size evidence keep priority.
Passing these controls does not identify a thermodynamic phase or establish
the physical assumptions of TEE, MES or modular extraction for every model.
