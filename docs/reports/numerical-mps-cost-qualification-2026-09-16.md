# Finite MPS resource planning

This unit follows fixed-sector qualification `957a54fa`. It adds method-side
cost estimates to the existing finite TeNPy implementation. It does not yet
connect the numerical research tools or qualify an actual C-managed DMRG job.
Evidence uses work key `numerical-mps-cost-IXBoFTor`.

## Count the complete supported path

`mps.storage_estimate` constructs the same checked local products and native MPO
as the solver, without starting sweeps or allocating a full ket. Before native
MPO grid construction, the graph supplies its local tensor dimensions. The
shared compiler retains its existing intermediate object-size estimates,
including intermediate cancellation and local-overlap caches; planning no
longer infers that peak from the final Hamiltonian alone.

The solve estimate includes MPS tensors and Schmidt data, the actual stored
MPO blocks, left/right environments, local contraction intermediates, combined
effective actions, native Lanczos vectors and projected matrices, dense local
Hermitian solves, SVD or the native density-matrix mixer, native statistics,
warm-start retention/copying, final energy/prefix diagnostics and native HDF5
persistence. Bond limits respect the physical left/right dimensions and an
explicit bond schedule. Unknown charge populations use dense bond bounds;
product-state sparsity is not extrapolated to a converged state.

The installed TeNPy 1.1.1 implementation was read directly. Its approximate
`estimate_RAM` does not account for the complete Lanczos cache, which defaults
to `N_max` vectors. The new estimate includes both `N_max` and an explicitly
smaller native `N_cache`. It also accounts for native default switching to a
dense solve at small local dimension, including earlier small bonds. This is
resource counting around standard methods, not a new eigensolver.

`mps.measurement_estimate` separately covers the existing ordered local/string
expectation, normalized overlap and prefix-entropy contractions. It uses the
arithmetic of the state and selected operator; a complex observable on a real
state can require complex contraction workspace. Arbitrary-region density
matrices, variance, TEE, MES and modular actions require their own future
allocations and are not claimed by this estimate. The whole MPS still resides
in RAM; HDF5 persistence is not disk-backed sweeping.

The estimates expose their components, a 256 MiB optional-runtime allowance
and 25% allocator headroom. They target a useful upper planning margin, not a
theorem about every allocator or dependency runtime. They do not inspect free
host RAM, invent a walltime forecast or stop a running computation. The caller
retains responsibility for admission against the maximum authorized capacity.
The original native estimate remains a separate diagnostic.

## Representative observations and adverse checks

Four fresh-process observations allocate four library threads before imports.
They observe planning, native solve, HDF5 save/reopen, a full-chain string word
and prefix entropies. The last observation reopens an earlier completed MPS
and increases its bond cap from 32 to 64. No ED spectrum is recomputed.

| Selected workload | Planned peak / observed process peak | Ratio | Path elapsed |
| --- | --- | ---: | ---: |
| Real spin-1/2, 16 factors, chi=32 | 341.9 / 238.9 MB | 1.431 | 1.917 s |
| Complex fermion, 16 factors, N=8, mixer | 345.8 / 237.5 MB | 1.456 | 2.533 s |
| Complex finite boson, 12 factors, N=6, mixer | 353.4 / 226.1 MB | 1.563 | 3.149 s |
| Retained real MPS, chi=32 to 64 | 353.3 / 241.4 MB | 1.464 | 1.066 s |

Times are single method-path observations after imports and input preparation
(including initial MPS reopening for the warm case), not comparative solver
performance or full research-feedback latency claims. Parent-process elapsed
times are also retained. RSS includes the whole process. These
deliberately short solves retain `native_sweep_stable=false`; cost qualification
does not certify the states or any phase. The path exercises native local
Lanczos up to its declared 40 iterations. It is a representative development
check, not a compulsory test for each new physical size or a large-bond RSS
calibration.

An initial 128 MiB runtime allowance underestimates the first process peak
(174.1 MB planned, 238.4 MB observed), despite the small tensor workspaces.
That failed observation is retained. Raising the optional-runtime allowance
to 256 MiB addresses this measured dependency/import overhead. Warm-start
experiments also expose native integer metadata after HDF5 reopening; cost
records now normalize exact dimensions to JSON integers without changing
physical floating precision. Failed attempts and their earlier states remain
unchanged.

All 54 selected affected tests pass, including native cache/dense-workspace
choices, planned schedules, retained states, refused unsupported local methods,
compiler allocation before grid construction, and the previous small-ED,
charge/JW and translation-consumer checks. The final shared sector-validation
refactor has a separate focused check. Structural inventories and scoped source
review accompany the unit. The earlier full G0/G1 attempt remains blocked by
the execution environment's denied Julia `ps` call; the PETSc `getdomainname`
regression and completed ED job's public C collection remain separately pending.
No restricted operation is bypassed or reported as passing.

The next dependency is the existing minimal C execution and result-reading
boundary, then the same numerical research role choosing useful ED/DMRG
experiments within reasonable effort. Cost capability alone does not complete
that integration or the joint research release.
