# ED and DMRG memory estimates: lifetimes and selected symmetry

## Outcome and boundary

This increment corrects whole-job memory estimates for ED, finite TeNPy DMRG
and retained-MPS measurements. The previous estimates carried released
workspaces into later stages and treated many conserved native tensors as
dense. Retained-MPS planning also reused the former solve's maximum bond cap
instead of the saved tensors.

The agent continues to select method, geometry, symmetry/sector, requested
states, bond parameters and measurements. The numerical backend estimates
that request; C receives the estimate for concurrent placement. No solver,
precision, scientific stopping rule, production memory ceiling or dynamic
reservation protocol is introduced. An estimate is neither a scientific
budget nor a process termination threshold. Temporary lack of execution
capacity remains a waiting condition.

The publication branch starts at published main `6b107f5a`, after PR #108.
It excludes the receiving branch's unpublished interpretation, research-agent,
cooperative stopping and physical-action optimizations. Estimates follow the
algorithms actually present on this publication branch. In particular, native
chain inversion and choosing an entropy region's complement are not assumed.

## Accounting

The governing structure is the maximum of simultaneously live data and
workspace over sequential stages, with explicit runtime/allocator headroom.
Logical deallocation is not proof that native allocators return pages to the
OS. Conversely, a historical peak is not another permanently live array.

### ED

* Use the selected sector dimension and actual real/complex double arithmetic.
  Complete selected-sector ED shares its phase calculation between planning
  and execution, including momentum-induced complex arithmetic and physical
  state reconstruction.
* Retain CSR matrices, basis indices and physical states where required. Count
  coalesced monomial gather positions for final CSR storage without assuming
  cancellation. Raw COO transitions and complex Hermiticity work remain
  separately bounded during assembly.
* Cover the configured maximum window and standard robust recovery even when
  the default method may succeed earlier. Earlier destroyed EPS search bases
  and released COO buffers do not accumulate as live workspaces.

For scalar width `s`, selected dimension `N`, working window `k`, previous
physical window `p`, native basis limit `b` and iteration allowance `I`, the
core iterative workspace is

`W = s*N*(4*b + 16*k + p + 4) + 128*max(3*k, b)^2 + 16*k*(I + 4)`.

The GD basis limit is `min(N, max(64, 16*k))`. Matrix actions, chunk scratch,
references, CSR storage and reconstruction are counted separately. The shared
native allocator allowance remains `W/2` for real and `2*W` for complex
arithmetic. Changing-width paths retain an additional quarter of the largest
solver/allocator/action workspace. These are empirical allowances, counted
once rather than once per destroyed search basis. Complementary checks have
their own phase maximum.

The audit followed SLEPc 3.25.1 Davidson/LOBPCG allocation and destruction
paths and the project's native adapter. A retained complex allocation control
stayed near 3.82 GB after native object destruction, supporting the need for
allocator headroom. That observation is not a portable RSS theorem.

### Finite DMRG

For each prefix and charge `q`, unknown future bond populations satisfy
`chi_q <= min(chi_max, d_L,q, d_R,Q-q)` and `sum(chi_q) <= chi_max`.
The estimator bounds allowed contractions under both constraints; it never
assumes the initial product state's sparsity survives future sweeps. Sum,
parity and joint sectors use the same calculation. If physical charge counting
is too large, the estimate retains conservative dense/rank bounds.

MPS tensors, environments, two-site search vectors, MPO contractions and
combined effective operators use these allowed blocks. Finite sweeps hold one
chain of environments plus a temporary update environment, not two complete
dense chains. Default local dense ED uses the bond dimensions compatible with
its actual switching threshold. Lanczos, SVD/mixer and final processing
workspaces are sequential; warm states, orthogonality references, native
statistics and genuinely concurrent data remain counted.

The overall formula is
`1.25 * max(compilation, runtime + resident + max(local_solve, result_processing))`.
Native TeNPy 1.1.1 `Sweep.update_env`, `free_no_longer_needed_envs`,
`TwoSiteH.matvec`, `combine_Heff` and `to_matrix` were traced. Regression
controls intercept actual tensors in combined/uncombined sweeps with sum,
parity and joint charges rather than merely checking formula output.

### Retained MPS measurements

Read block shapes, charge labels, operator sizes and diagnostic lengths from
HDF5 metadata before loading amplitudes. Compression and the former requested
bond cap do not determine resident tensor size. Saved site operators remain
included. Planning does not deserialize or repeatedly hash the full state.

| Path | Principal simultaneous allocations |
| --- | --- |
| Energy variance | Centered double-MPO charge-block contraction; old/new tensors and packing intermediates. |
| Region entropy / TEE | Original source, preparation copy allowance, current rearranged MPS and local QR/SVD. Regions execute sequentially and release their state before the next preparation. |
| MES | Prepared candidates, native uncompressed sums, Gram metric, dense pair-cut matrices and purity tensor. The temporary sum used for parity qualification is released before cut matrices accumulate. |
| Physical S/T operations | Original candidates, canonical source copies, retained images, one in-progress image copy, local gates/SVD and pairwise overlap workspace. |

For native blocks of shapes `(m_q, n_q)`, local QR/SVD allowance is
`16*(12*sum(m_q*n_q) + 8*sum(min(m_q,n_q)^2))` bytes. It covers local
reblocking, factors and standard LAPACK recovery; it is not multiplied by
chain length. Dense parity QR and MES cut matrices retain dense bounds because
those arrays really are formed. Candidate-pair overlap environments execute
one pair at a time. Full pre-truncation SVD work counts even with an explicit
permutation bond cap.

Native `MPS.copy`, `canonical_form_finite`, `swap_sites`, `add`,
`apply_local_op`, `norm_test`, `MPSEnvironment`, conserved QR/SVD and the
standard `gesdd`/`gesvd` recovery path were inspected. Whole-chain multipliers
of eight or twelve are replaced by explicit copies and local workspaces.

A provisional live-array estimate of 1.493 GB underestimated a bond-256 TEE
control. Tracing covered the actual 0.438 GB maximum MPS payload, but traced
live allocations peaked at 0.672 GB while RSS reached 1.752 GB. Native
allocations and retained allocator pages need additional headroom; the trace
does not identify every untraced page as fragmentation. The final formula is
`1.25 * (runtime + resident + maximum_live_stage + recycled_workspace)`.
Changing-shape swaps/sums reserve one largest working-MPS footprint for
recycled workspace across the whole measurement, not once per region or swap.

## Validation and limits

Before isolation, complete real C runs qualified the following estimates.
All values are decimal GB; measured peaks include the complete job processes.

| Calculation | Method estimate | Observed peak | Elapsed |
| --- | ---: | ---: | ---: |
| Real sparse ED, dimension 1,048,576, robust window 4 to 8, two starts | 10.781 | 6.107 | 222 s |
| Retained Hu honeycomb fermion, 48 sites, charge 8, warm bond 512 | 6.506 | 4.283 | 763 s |
| Same family, retained bond-256 centered variance | 9.363 | 7.557 | 58 s |

ED energies agree with the retained reference within `2e-8`; its largest
relative residual is `9.7242e-10`, below the requested `1e-9`. The variance
remains `0.0607334244476184`. The short warm continuation tests allocations,
not scientific convergence. Eighteen retained larger ED runs also remain
covered, including complex conserved dimension 658,008: corrected fixed-six
estimate 16.330 GB versus measured 15.019 GB. These are retrospective checks
with unchanged numerical kernels, not new solves of every size.

On the isolated publication branch, 296 distinct affected Python tests pass
across ED, symmetry, MPS measurements, public studies and C jobs. This includes
full small-matrix comparisons, native allocation tracing, metadata-only
preflight, compressed/legacy HDF5, real/complex CSR storage and unchanged
scientific requests through execution. An added CSR test initially called the
wrong adapter name; its two subcases passed after correcting the test to use
the actual public sparse-matrix entrypoint. No production fix was needed for
that fixture error. The final retained-MPS consolidation is rechecked with its
complete native module; overlapping selections are not added to this count.

Four additional real C controls use frozen publication-branch numerical
sources, the existing qualified runtime, independent outputs and two configured
numerical threads. They reuse the same 48-site, charge-8 Hu fermion MPS:

| Retained-state control | Method estimate | Whole-job peak | Elapsed |
| --- | ---: | ---: | ---: |
| Bond-256, dispersed six-site KP subtraction | 2.040 | 1.839 | 26.3 s |
| Bond-512, same KP regions | 5.661 | 3.715 | 105.5 s |
| Two bond-256 candidates, MES and direct purity checks | 0.808 | 0.688 | 8.3 s |
| Two bond-256 candidates, reversible permutation and local unitary projection | 0.861 | 0.448 | 4.2 s |

TEE changes by at most `4.67e-15` nat against the retained reference. MES cached
purity agrees with independent uncompressed native sums within `3.34e-15`;
the physical-action matrix agrees with its known action on the constructed
span within `1e-10`. The two candidates are related by an onsite unitary for
this contraction control; they are not asserted ground states or measured
modular data. No full scientific E2E was restarted for this correction.
The final metadata-reader consolidation leaves these contraction algorithms
and numerical memory formulas unchanged.

Reasonable excess remains: a job may never reach its maximum window or robust
path; future DMRG block populations are unknown; exact permutations may grow
intermediate ranks. Representative measured coverage is required to support
these estimates, but it does not prove an OS/allocator upper bound for every
future run. No universal estimate/peak ratio or per-size calibration is imposed.

An earlier assessment of five non-exact Hu ED trajectories found at most about
2.1% memory-time savings from phase-dependent reservation release. It did not
justify a new negotiation system. Static lifetime correction and a whole-job
estimate remain the implemented design.

## Evidence and lifecycle

Local evidence is retained under `WORK/numerical-memory-lifetimes-ga8xjqpo/`:
`validation-summary.local.json`, `recheck-final.json`,
`publication-measurement-validation.local.json`, focused logs, benchmark
scripts and C job bindings. All four publication controls collect successfully
through C and have released their reservations. The original retained eigenstates/MPS, their
scientific provenance and ongoing six-model E2E source are unchanged. The
measurement controls derive new outputs from saved states; no new ground-state
search is necessary for them. C owns immutable benchmark inputs and outputs.

This delivery qualifies memory estimation, not autonomous six-model acceptance
or thermodynamic topological conclusions. Larger ordinary production sizes
consume the formulas directly. The local concurrent test allocation is not a
production capacity limit.
