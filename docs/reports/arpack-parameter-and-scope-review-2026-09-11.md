# ARPACK parameter and claim-scope review

This review corrects an overly broad interpretation of retained reference
failures. They do not establish that ARPACK is generally unreliable, often
misses ground states, or should be replaced by the project's additional
polynomial coverage diagnostic. No production method changes in this review.

Repository helpers are read at `c0833198`. Evidence is retained under the external work
key `numerical-arpack-scope-6ncumiam`: `review.py`, immutable `inputs/`, the
`scipy-1.16` and `scipy-1.18` runs, `restart-rng-check`, and
`scope-summary.json`. The original seven-space evidence remains unchanged.

## What the original failures meant

All six scalar-reference spectral mismatches in the preceding
`topological-02` cohort retained the correct four ground energies: the three
fermion/spin-3/2 toric encodings and open AKLT lengths 6, 8 and 10. The
mismatches concerned excited-state multiplicities. They must not be described
as six missing-ground-state examples.

The separate diagonal H=sum(Sz_i squared) control did omit its unique exact
zero-energy ground state. That is a distinct operator/initialization case.

## Same-input parameter controls

Four real symmetric inputs use float64 throughout: six-site open AKLT built
independently with QuSpin, the diagonal product control, a real tridiagonal
chain with random onsite terms, and the identity. Complete Hermitian dense
references are retained. The reconstructed AKLT matrix also validates the
original complete QuSpin eigenbasis, with maximum residual 2.35e-14.

Each runtime executes the same 36 explicit controls, using NumPy 2.5.1 and
SciPy 1.16.3 or 1.18.0, with a four-thread allocation. Both read exactly the
same CSR matrices, dense references and initial vectors. All calls use `SA`,
`tol=1e-12`, and `maxiter=4000`. This is 72 parameter controls on four inputs,
not 72 independent model samples or a population failure-rate estimate.

| Comparison across both versions | Result |
| --- | --- |
| AKLT four-dimensional ground space, five k/ncv settings and three initial vectors per version | 30/30 agree with the complete ground subspace; overlap metric error at most 3.89e-15 |
| AKLT k=24, ncv=128 | 6/6 agree with all first 24 dense eigenvalues |
| Nondegenerate chain, first 12 eigenpairs | 18/18 agree with the complete reference |
| Identity, eight requested orthonormal copies | 6/6 return the requested copies; no claim to return its entire 128-dimensional eigenspace |
| Diagonal zero-energy control without an energy shift, k=1 | 6/6 omit the exact zero state |
| Same diagonal control with H+I or H-7I, restoring physical energies | 12/12 recover the correct ground state |

For AKLT, requesting 12 states with the default ncv still misses an excited
copy in all six calls. Increasing ncv alone is not a universal remedy, and
k=24/ncv=64 has one incomplete excited prefix in the newer runtime. The
successful k=24/ncv=128 settings are a bounded control, not a new global
allocation policy. Original returned arrays and every failed comparison remain
available. Short runtimes are not a general performance ranking.

## Mechanisms and version boundaries

SciPy's real-symmetric `eigsh` uses implicitly restarted Lanczos; it supports
multiple returned eigenvectors. The bare exact-arithmetic single-vector Krylov
space has at most one projected direction in each exactly degenerate
eigenspace. That observation alone does not describe all of ARPACK: its
implementation can generate new directions on breakdown, and finite-precision
iterations can resolve additional copies. The identity control explicitly
demonstrates why “ARPACK cannot return degeneracies” would be incorrect.
See the [SciPy eigsh documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html).

For the diagonal control, the first observed operator application eliminates
the initially nonzero coordinate of its null eigenvector exactly. The
[version-pinned SciPy implementation](https://github.com/scipy/scipy/blob/v1.18.0/scipy/sparse/linalg/_eigen/arpack/arnaud/src/arnaud_s_double.c#L1524)
forces the starting residual into range(OP). H+I and H-7I retain the missing
coordinate and fix this case. These are ordinary energy-origin shifts, not
shift-invert or physical perturbations. The same behavior occurs in the
older Fortran-based SciPy runtime; it is not specific to the C rewrite.

SciPy 1.17 introduced a
[C rewrite and external random-generator support](https://docs.scipy.org/doc/scipy/release/1.17.0-notes.html).
The original qualification fixed v0 but did not explicitly set this new rng
argument. The new controls bind it where available. A separate traced test
varies only that generator: the original six-site AKLT k=12/ncv=64 call uses
zero internal random draws and retains the same discrepancy. Unbound internal
randomness is therefore not the cause of that particular failure. Older
SciPy exposes no equivalent rng argument; its results retain their actual
version and complete call sequence.

## Consequence for numerical development

Retain standard Hermitian ARPACK as a serious accuracy/cost baseline. First
qualify ordinary window growth, ncv choices, energy shifts where applicable,
and actual symmetry-sector handling on the same physical workloads. Compare
standard block methods when full multiplet recovery requires it. Neither a
small residual nor a repeated successful parameter setting establishes
universal multiplicity coverage.

The earlier failures justify targeted controls. They do not establish the
necessity or cost-effectiveness of a mandatory independent Chebyshev probe,
nor superiority of the current custom coverage policy. That extra layer needs
its own demonstrated incremental value against well-configured standard
methods before further complexity is justified.
