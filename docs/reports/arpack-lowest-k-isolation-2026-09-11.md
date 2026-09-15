# Lowest-k correctness and explicit SciPy isolation

The retained AKLT discrepancies are incorrect solutions to the requested
lowest-k problem. Correct ground states do not excuse omitted excited-state
multiplicities within that requested window. This follow-up to the
[parameter review](arpack-parameter-and-scope-review-2026-09-11.md) isolates
the failing calls from project and QuSpin code. Source tracing uses
`f1c5c2ce`; this review changes no solver behavior.

## Required result

Sorted lowest-k energies must agree with the first k complete-diagonalization
energies, including multiplicities. Every fully included degenerate cluster
must span the complete reference eigenspace; individual vectors may rotate
within that space. If k cuts a cluster, energy agreement is still required,
but whole-cluster comparison requires completing it. Small residuals,
orthogonality and convergence flags are necessary checks, not substitutes for
this requirement. The same criterion applies to all project block solvers.

## Independent reproduction

Evidence is retained under work key `numerical-arpack-isolation-yyqo_wyt`:
`isolate.py`, `scipy-1.16/`, `scipy-1.18/` and their logs. Twenty calls use
NumPy 2.5.1 and SciPy 1.16.3 or 1.18.0, with a four-thread environment request.
These are small correctness controls, not performance measurements. Original
input matrices, full reference frames, returned frames, initial vectors,
parameters, versions and script digest survive.

The script imports no project or QuSpin code and passes an explicit CSR matrix
or ndarray directly to `scipy.sparse.linalg.eigsh`, without a custom action or
LinearOperator. All matrices and eigenvectors use float64. Inputs are finite
and exactly symmetric. Complete references use Hermitian dense EVD, also
checking energies through NumPy's eigvalsh; these APIs share the EVD family
and are not claimed to be independent algorithms.

Three inputs are used: the exact retained six-site open AKLT matrix, an
independent construction from an explicit real 9-by-9 spin-1 bond and Kronecker
products, and a diagonal sum of six local Sz-squared terms. The independent
AKLT construction differs from the retained entries by at most 2.67e-15;
each input is compared with its own complete diagonalization.

With k=12, ncv=64, which=SA, tol=1e-12, maxiter=4000 and initial seed 9222,
the failing AKLT calls return the following physical spectrum after undoing
the uniform energy shift:

| Energy | Exact first-12 multiplicity | Returned multiplicity |
| --- | --- | --- |
| 0 | 4 | 4 |
| 0.79690246356089 | 5 | 4 |
| 0.81855381397646 | 3 | 3 |
| 0.86485722760640 | 0 | 1 |

All twenty calls return normally. Both SciPy versions give the same pass/fail
pattern in these explicit controls:

| Input and settings | Result in each version |
| --- | --- |
| Retained AKLT, CSR, k=12/ncv=64 | Incorrect lowest 12 |
| Retained AKLT, ndarray, k=12/ncv=64 | Correct energies and complete clusters |
| Independent AKLT, CSR or ndarray, k=12/ncv=64 | Incorrect lowest 12 in both forms |
| Either AKLT CSR, k=24/ncv=128 | Correct first 24 and all complete clusters |
| Independent diagonal, CSR or ndarray, k=1/ncv=64, no shift | Returns E=1 instead of the unique E=0 ground state |
| Independent diagonal CSR, H+I or H-7I, k=1/ncv=64 | Correct ground energy and eigenspace |

The incorrect AKLT first-12 energy error is approximately 0.0463034, despite
original-H residuals below 7.5e-14. Every returned AKLT ground subspace passes;
the missing first-excited direction fails the requested cluster comparison.
Successful first-24 calls have energy error below 8.6e-14 and maximum
complete-cluster subspace error below 8.5e-13, measured as the spectral norm
of V-U(U-transpose V) for orthonormal returned/reference cluster frames.

This excludes our Hamiltonian helpers, matrix-free action, QuSpin wrapper and
observation code as causes of these reproduced failures. It identifies a
failure of the standard SciPy/ARPACK call on the stated input/settings. The
CSR/ndarray contrast also prevents claiming a universal result for that
physical model: roundoff-level changes in construction or action can change
the outcome. The precise AKLT internal failure mechanism remains unlocalized.

The exact-zero diagonal case has a separate source-supported mechanism:
[dgetv0](https://github.com/scipy/scipy/blob/v1.18.0/scipy/sparse/linalg/_eigen/arpack/arnaud/src/arnaud_s_double.c#L1552)
first maps the initial residual into range(OP), removing the null coordinate.
The prior action trace observes that removal. Uniform shifts retain that
coordinate and recover the correct answer here. This observation is not an
explanation of the nonzero shifted AKLT multiplicity failure.

## How the current code obtains several states

The main sparse/matrix-free path calls SciPy LOBPCG with a block of initial
vectors and largest=False on the original Hamiltonian. It supplies no Y
constraint. Ground and excited states are found together through block
Rayleigh-Ritz optimization; they are not obtained by successively subtracting
previous eigenstates. [SciPy's Y argument](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.lobpcg.html)
would explicitly impose an orthogonal complement, but these calls do not use
it. See [the native call](../../prototype/autotqft/realization/low_energy.py).

Adaptive mode can also invoke the project's existing
[block residual Rayleigh-Ritz fallback](../../prototype/autotqft/realization/block_ritz.py).
That fallback orthogonalizes new search directions against its current basis
and diagonalizes the small Q-dagger H Q matrix with Hermitian eigh. It does
not permanently remove accepted physical eigenstates. It is a custom fallback,
not another name for the standard SciPy LOBPCG routine.

The external ARPACK control requests k states in one eigsh call. On these
real symmetric matrices it uses
[implicitly restarted Lanczos](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html).
The uniform H-sI shift changes only the energy origin; no state-dependent
deflation or shift-invert is used.

The separate [complement diagnostic](../../prototype/autotqft/realization/spectral_guard.py)
does apply P-perp H P-perp + M Q Q-dagger, where Q contains retained states
and P-perp=I-Q Q-dagger. That operation tests outside the retained span and
penalizes its known directions. It does not produce the accepted eigenstates
and does not by itself establish lowest-k correctness. Enlarging ARPACK's
allocation repairs the tested cases, not a universal policy. Any replacement
or extra diagnostic still needs its own complete-prefix and subspace tests.
