# ED double precision and Hermitian solver audit

The numerical implementation now enforces double precision and preserves real
arithmetic for Hamiltonians proved real symmetric. The audit also finds that
the custom residual-search fallback has not established a general cost
advantage over applicable standard libraries. Further custom expansion and
larger physical launches are deferred until that comparison is resolved.

This work uses `research/numerical-vectors` from `4b979acd`, with the preceding
finite-size and Majorana-count increments. It preserves the active full-chain
tree and previous scientific outputs. It does not change the physical input,
remove terms or sectors, lower precision, or classify a phase.

## Actual algorithm and arithmetic audit

| Calculation | Actual algorithm | Arithmetic and disposition |
| --- | --- | --- |
| Complete dense physical spectrum | NumPy `eigh` | Hermitian algorithm; exact real action now enters as `float64`, complex Hermitian action as `complex128`. |
| Small indexed sparse fallback and index guard | SciPy `eigh`, EVR | Hermitian indexed solve. Real CSR and real starts replace the former unconditional complex representation. |
| Ordinary matrix-free block solve | SciPy `lobpcg` | Standard block Hermitian eigensolver. Exact-real compilation already used real native work; returned real states now stay real through checks and storage. |
| Custom residual fallback | Block residual expansion and Hermitian projected `eigh` | Not a custom Lanczos implementation. Existing qualified behavior remains; no expansion or claim of superiority follows from this audit. |
| Complete reference blocks and Majorana coordinates | Hermitian `eigh` | A Clifford block or `iA` can itself be complex Hermitian even when the original physical action is real. These are different represented matrices; imaginary components cannot be discarded. |
| Entanglement | Schmidt SVD | Rectangular coefficient-matrix SVD, not a general eigensolver applied to H. |
| Complementary-spectrum diagnostic | Polynomial actions and projected `eigvalsh` | Its existing complex-Gaussian probe distribution remains distinct from physical eigensolver arithmetic. |

No production physical ED path in the audited realization owners calls general
`eig` or `eigs` for its Hamiltonian. This does not excuse the unnecessary real
to complex conversions that were present in the dense/sparse paths.

SciPy's [versioned `eigsh` contract](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.eigsh.html)
supports `LinearOperator`. Real symmetric input uses implicitly restarted
Lanczos. Complex Hermitian input delegates to general `eigs`; the present
ARPACK comparison therefore explicitly refuses complex input. SciPy
[`lobpcg`](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html)
is the standard block Hermitian comparator for both arithmetic types.

## Precision changes and qualification

`numerical_precision` rejects non-double floating inputs before casting,
including native solver/preconditioner outputs, matrix-free actions, state
comparisons, observable inputs, exact-count coordinate proposals and archive
publication. A `float32` value widened to `float64` has already lost information;
that conversion is not accepted as a repair. Exact integer/rational proof
arithmetic and index/mask arrays retain their exact types.

Dense and sparse assembly determine reality from the complete exact action.
The matrix-free compiler retains its exact canonical-product reality test,
including real products of locally complex Y operators. All three physical
routes are exercised through actual library calls: matrix, initial state,
returned state and energy dtypes are checked. Non-Hermitian inputs remain
explicitly refused. Complex observables and deliberately complex basis
rotations can still act on a real eigensystem.

New real matrix-free archives preserve `float64` states; historical
`complex128` archives remain readable. Low-precision arrays are refused before
an output directory is created. No completed archive is rewritten. The existing
conservative memory proxies remain unchanged; they are not evidence that a
larger computation fits.

All 249 affected solver, adaptive, observable, archive and C/shared-consumer
tests pass on the frozen audit source in 58.82 seconds. An initial test used
the archive reader's tuple as a result object; that test call was corrected.
Two fake operators now declare their existing double dtype, and a frozen
execution fixture includes the new transitive numerical source. A legacy
complex-rotation control now allocates a complex buffer explicitly before
applying its complex unitary to newly real eigenvectors. Its original
covariance requirement is unchanged. Original failed logs remain retained.

Frozen G0/G1 passes in 292.30 seconds, with maximum RSS 3,124,690,944 bytes
and zero swaps. This is the ordinary development gate, not a new scientific
release or solver-policy qualification.
Three original 32-state physical archives, including the old strict 3-by-3
repeat, reopen with all eigensolver entrypoints disabled. All twelve archive
files remain byte-identical; their historical complex double states remain
valid without reminting evidence.

## Standard-library physical comparison

The exact previous 2-by-4 and 3-by-3 physical and options bytes are inputs to
`nexec-fefe7a74922940258073f6b30fb12b38`. Every solve uses the complete physical
Hamiltonian, including weak fields, real double arithmetic, 32 requested
states and the existing final residual/subspace thresholds. There is one
thread and a 16-GiB allocation, with sequential independently recorded stages.

ARPACK uses `which='SA'`, 65 or 129 Lanczos vectors and no shift-invert or
reference preconditioner. Standard LOBPCG uses 64 working columns and the
existing complete-reference preconditioner. Both receive `maxiter=160` and
native `tol=5e-10`, but these parameters have different iteration/stopping
meanings; the final physical checks are common. The figures are observed local
costs, not portable bounds or a comparison of whole adaptive policies.

| Input / standard configuration | Native seconds | Result |
| --- | ---: | --- |
| 2-by-4 ARPACK, ncv 65 | 16.41 | Native nonconvergence; 26/32 returned as partial diagnostics, not an accepted frame. |
| 2-by-4 ARPACK, ncv 129 | 13.54 | All 32 pairs pass; independently counted subspaces q=3,7,8,9,13,16,24 pass. |
| 3-by-3 ARPACK, ncv 65 | 81.75 | Native nonconvergence; 22/32 partial diagnostics. |
| 3-by-3 ARPACK, ncv 129 | 115.45 | All 32 pairs pass residual checks, but only 12 states lie below a threshold with independently proved count 18. Rejected for missing spectral coverage. |
| 2-by-4 LOBPCG, working 64 | 173.62 | Requested 32-pair frame fails residual checks. Native warnings and all arrays are retained. |
| 3-by-3 LOBPCG, working 64 | 204.87 | All 32 pairs pass, and q=18 passes the independent count/subspace check with leakage estimate 4.26e-6, below the unchanged 1e-5 requirement. |

The 2-by-4 ARPACK result is a useful standard-library candidate. Its 13.54
seconds cannot be divided into the previous approximately 190-second whole
adaptive run to claim a speedup: the latter includes multiple starts/windows
and different work. The 3-by-3 counterexample is decisive against accepting
this raw ARPACK configuration based on convergence alone. Its state
orthogonality error is approximately 1.46e-13; small residuals and excellent
orthogonality did not detect the six missing low states. The independent count
did detect them.
The successful 2-by-4 q=16 and 3-by-3 q=18 subspaces also agree with the
original qualified physical archives: mutual leakage is 1.85e-12 and 3.21e-8,
respectively, with maximum corresponding energy differences below 2.83e-13.
The rejected 3-by-3 ARPACK q=18 frame has leakage approximately sqrt(6)
against that original subspace, independently exposing the same six missing
directions. These comparisons consume identical physical definitions and
retained arrays; they do not rerun the old solver.

The complete six-stage physical audit is collected and released: 630.23
seconds, sampled peak RSS 5,020,434,432 bytes. The independent 64-solve control
audit is also collected and released. A C preparation attempt initially used
stage identifiers beginning with a digit; it was rejected before any science
started, and only those identifiers were corrected. The physical library
comparison uses the original main options; it does not qualify the separate
stricter repeat or replace the existing whole adaptive policy.

## Degenerate and near-degenerate controls

`nexec-c105702388dc4efc89b5cb06f78099ec` completes all 64 declared solves:
four known-spectrum families, four seeds 1100--1103, real and complex Hermitian
192-dimensional matrices. The families contain an exact 12-state multiplet,
a split 12-state band, nested 8/14-state bands and a small exterior separation.
Known full-basis constructions and retained oracle residuals check ordered
energies and entire required subspaces. These are floating matrix controls,
not exact lattice-model certificates or an unbiased performance sample.

| Configuration | Meets all declared energy/subspace requirements | Residual pass with failed coverage/subspace requirement |
| --- | ---: | ---: |
| Real ARPACK, ncv 33 | 0/16 | 16/16 |
| Real ARPACK, ncv 65 | 5/16 | 11/16 |
| Real LOBPCG, working 32 | 16/16 | 0/16 |
| Complex Hermitian LOBPCG, working 32 | 16/16 | 0/16 |

All matrices, oracle frames, returned arrays, native warnings and failures are
retained. These results do not estimate a universal library failure probability
or prove that every ARPACK configuration fails. They do rule out either tested
single-vector configuration as an unguarded degenerate-space solver. In exact
arithmetic, polynomials in H applied to one starting vector give at most one
direction in any fixed exact eigenspace; finite-precision recovery of further
directions cannot substitute a multiplicity check. Block methods supply
multiple starting directions without relying on that accident.

Representative runs, synthetic native failure and failed-observer numerical
array comparisons passed before each audit launch. The physical-driver
preflight preserves six arrays under observer failure; the control driver
preserves fourteen. All finite loops expose their complete denominators.
One passive watcher observes each C-owned compute process. No partial
iteration state is used as a resume boundary.

## Disposition and next work

The mandatory double-precision and real/complex arithmetic corrections are a
separate delivery from choosing a new default solver. Do not silently promote
raw ARPACK, weaken residual/coverage requirements, remove the qualified
fallback without a replacement, or infer that every previous ED component was
necessary. The audit supports these next steps:

1. Qualify standard block-Hermitian configurations on the retained physical
   and degenerate failures, including native restart/working-space choices.
2. Compare whole adaptive policies with identical scientific requirements,
   counting reference setup, operator columns, restarts, verification, wall
   time and peak memory. Use fresh cases after changing a policy.
3. Retain custom numerical kernels only where a documented standard-library
   gap and measured complete-path benefit remain. Keep physical compilation,
   adaptive allocation, complete coverage and error evidence as project owners.
4. Revisit 3-by-4 physical feasibility only after the qualified standard path
   and complete vector costs are understood. No new large physical solve is
   launched by this audit.

Local evidence is retained under work key `numerical-physical-vectors-9h2tqw3g`,
with the immutable source manifest, both C requests, complete logs and arrays.
The broader physical-cost task and actual full-chain receiving remain open.
