# Retained initial spaces for adaptive ED expansion

The adaptive solver now supplies the preceding valid state frame, together
with fresh random directions, to the existing SLEPc initial-space interface.
Previously every larger request started from a wholly random block. The
Hamiltonian, requested counts, native algorithms and scientific tolerances
are unchanged. Iteration, locking and restart remain in SLEPc. This change
reuses eigenvectors as guesses; it does not resume a native Krylov workspace
or append old vectors to a separately computed tail.

## Calling policy

For a retained frame with `p` actual columns and a new request for `k > p`,
the initial block contains those `p` vectors and `k-p` random directions.
The existing double-precision QR preserves the retained span. Failed and
empty frames supply no vectors. A valid partial frame remains explicitly
partial even when it supplies an initial guess.

Same-width independent comparisons keep their fresh random initial blocks.
Their seeds and number of calls remain unchanged. Expansion consistency is
recorded as using the preceding reference, without independent-start credit.
Standard recovery keeps the same initial-space construction and still checks
the entire returned frame. The existing allocation already includes the old
frame, initial blocks, QR and native workspaces. No new solver, public setting,
physical contract or controller is introduced.

The pinned LOBPCG initialization and Davidson `dvdinitv.c` were inspected:
both consume the supplied block through
[EPSSetInitialSpace](https://slepc.upv.es/release/manualpages/EPS/EPSSetInitialSpace.html).
That behavior must be checked for the selected method; the interface alone
does not imply that every SLEPc method consumes multiple initial vectors.

## Correctness controls

Both real-double and complex-double native suites pass: 22 tests each.
New complete-diagonalization controls expand `4 -> 8 -> 16` through ordinary
spectra, a seven-fold ground cluster and a nine-fold excited cluster. Separate
eight-dimensional rotated doublet controls expand `3 -> 5 -> 6`. Comparisons
check ordered energies with multiplicity and complete or cut reference
subspaces, not just residuals. The existing native suite's physical residual,
energy and subspace thresholds remain `1e-10`, `1e-8` and `2e-7`, respectively;
these controls request a native absolute residual of `1e-12`.

The adaptive, qualification, archive and spectral-window suites pass all 122
tests. One additional recovery control passes, establishing that a failed
expanded native frame is rejected and the standard recovery receives the
same retained initial space. There are 167 passing test methods in total.
The tests also check independent random comparisons, failed-frame exclusion,
partial returns, inaccurate subspaces and preservation of the seed schedule.

An exploratory stricter `1e-12` physical-residual control measured
`1.078e-12` after a native LOBPCG convergence return; the physical check
correctly rejected it. Standard GD with the same retained initial space
passes that unchanged `1e-12` requirement. Production tolerances were not relaxed. Initial test
fixture metadata and a benchmark-only missing dependency were corrected
before qualification; the corrected observer failure control also executes.

Both cold and reused `2x2` physical requests return sixteen states and pass
comparison with the complete 256-dimensional diagonalization. Their short
timings are not used as performance evidence.

## Matched 3x3 request

The existing weak-field torus input has dimension 262,144. Both runs use the
same physical document, robust GD, `8 -> 16` window, two starts, seed 42610,
pair tolerance `1e-10`, subspace tolerance `1e-7`, native iteration allocation,
automatic representation and preconditioner, four-thread allocation and
16-GiB planning budget. Execution selects the same sparse representation.
The baseline disables only initial-state reuse in the calling adapter.
Both runs execute sequentially from the same frozen source and runtime.

| Measured quantity | Cold initialization | Retained initialization |
| --- | ---: | ---: |
| Expanded primary call: native iterations | 444 | 430 |
| Expanded primary call: Hamiltonian vector actions | 6,239 | 5,968 |
| Expanded primary call: seconds | 101.655 | 93.214 |
| Complete solve and window assessment: seconds | 335.976 | 326.566 |
| Process peak RSS, decimal GB | 3.463 | 3.461 |

The other three native calls are unchanged in requested counts and work.
The expanded call uses 4.34% fewer Hamiltonian vector actions. Complete
elapsed time falls 2.80% in this one matched pair; it includes the unchanged
independent checks and spectral assessment. Shared-host timings do not
establish a universal speedup, and reuse does not make a larger request cost
only the additional states.

All sixteen energies agree with the retained independent 32-state reference:
maximum discrepancy is `5.91e-12` for reuse and `3.91e-13` for cold. The
four-state low-energy span discrepancies are `9.89e-12` and `1.79e-11`.
Both pass the energy and four-state-span comparisons. The independent exact
count supports that four-state band; a 32-state sparse reference does not
certify the entire spectrum. This is not a thermodynamic degeneracy claim.

One evidence difference remains explicit. Both first-five spans agree with
the supplied reference to about `9e-11`. However, reuse produces a weaker
empirical exterior-separation estimate (`0.001294` versus `0.005599`). Its
internal five-state leakage estimate is consequently `1.042e-7`, just above
the requested `1e-7`, versus `2.478e-8` for cold. The reuse run supports `q=4`
and retains `q=5` as precision-unresolved; cold supports both. This is a
subspace-precision evidence limitation, not an observed incorrect lowest-k
spectrum or a truncated requested frame. Reference agreement does not rewrite
the internal result. A study needing that additional claim must obtain more
precision or stronger separation evidence under the existing scientific
workflow. The two fine-direction reference discrepancies in the cold frame
are also retained; neither run acquires a general eigenstate guarantee.

## Retained evidence

The external work key is `numerical-window-reuse-knx5cjij`. It retains base
commit `047db0c6`, `source-v1`, the exact change patch and source hashes,
inputs, native progress, both pilot frames, both large frames, independent
assessment and all test logs. The final production statements match the
frozen experiment source; the subsequent production edit changes only its
docstring. `source-comparison.json` records that check. Completed original
study artifacts and independent references are unchanged. Ordinary development
G0/G1 passes in 261.932 seconds; its frozen source and results are retained
separately in `gate-source`, `gate-result.json` and `gate.log`. Final
documentation links, whitespace and privacy checks pass.
