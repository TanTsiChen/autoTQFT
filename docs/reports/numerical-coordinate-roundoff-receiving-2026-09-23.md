# Candidate-coordinate precision review of PR #64

## Scope and confirmed findings

The two independent comments on PR #64 reviewed `11575272` and confirmed the
same conditioning defect, not two independent bugs. Both the
[first finding](https://github.com/TanTsiChen/autoTQFT/pull/64#issuecomment-5788457086)
and its [independent confirmation](https://github.com/TanTsiChen/autoTQFT/pull/64#issuecomment-5788515426)
are included in this receiving. Local merge `1bf369a9` first receives published
PR #63 (`21eef64c`) and reconciles only the two current documentation conflicts.
Production repair is `d019244f`; later qualification prose changes no executable
source. Original contributor commits and both parent histories remain intact.

| Confirmed path | Evidence and scientific effect |
| --- | --- |
| Retained MES action comparison | Candidate Gram condition about 4,446 in a four-spin native control. Accepted MES and action data can fail Hermiticity or joint-Gram positivity checks when the allowance sees only final near-unit Grams. Valid finite comparisons become unavailable. |
| Native action projection | Three of eight independently generated controls raise a negative squared-leakage exception before comparison. The same candidate-coordinate cancellation is absent from the existing inverse/leakage allowance. Direct physical vectors agree. |
| Retained MPS span correlations | One of two selected controls returns `inconsistent_even_hermitian_moments` from amplified imaginary roundoff after the span projection. These are valid even Hermitian observables, not a state or Hamiltonian defect. |

No solver or candidate-state error was established. These failures affect
measurement availability and can misdirect a numerical role into unnecessary
refinement or an incorrect interpretation of a failed check. They do not
establish or refute a TQFT. Other inspected paths are not labelled defects
without a reproduction: direct ED vectors do not use this ill-conditioned
coordinate contraction; MES optimization retains its direct-purity control;
metric-factorized S overlaps retain their explicit requested precision.

## One shared numerical rule

The existing numerical precision module now owns a small entrywise estimate
for `C_left† G C_right` in normalized original candidate coordinates. If
`l_i = sum_k |C_left[k,i]|` and `r_j = sum_k |C_right[k,j]|`, its floating scale
is `32 epsilon max(n_left,n_right) l_i r_j`. This accounts for cancellation
hidden by a near-unit final Gram matrix. The arithmetic margin is an empirical
binary64 estimate, not a certified native tensor-contraction error bound. The
[input-error distinction in the LAPACK guide](https://www.netlib.org/lapack/lug/node73.html)
explains why prior contraction error must accompany subsequent linear algebra.

The existing consumers propagate that estimate through their own mathematics:

- Action comparison checks each Gram's Hermiticity with its own allowance and
  joint positivity with the norm of the two-by-two block error matrix. The same
  uncertainty accompanies phase/matching and finite ray-distance diagnostics.
- Native projection carries the entry errors through the Gram inverse and
  `Tr(H - M† G^-1 M)`, including the inverse-perturbation denominator. Its
  reported leakage upper estimate increases when precision is uncertain.
- Correlations carry the operator and metric errors into normalized span traces,
  then scale each first/second moment by its own operator norm. The connected
  structure factor also includes the inherited first-moment error. A pure
  candidate does not inherit the conditioning of an unused span.

There is no new policy, model-specific route, agent instruction, schema,
resource admission, tensor load or eigensolver. Raw matrices and coefficients
remain unchanged. Comparison tolerances are not enlarged, and materially
inconsistent overlaps/moments still fail. Existing completed analyses reopen
with their recorded results rather than being recomputed under today's code.

## Precision limits and validation

Evidence is retained under `WORK/pr64-conditioning-krpdyleg`. Initial public
regression attempts exposed incomplete test metadata, normalized-document,
geometry and operator-name mistakes in the new fixture; their logs are kept,
and they are not production failures or passing evidence. The corrected
39-test focused set passes. The public control supplies declared exact native
candidates for H=0; it does not claim that DMRG discovered those states.
Actual serialization, MES, action, correlation, comparison and historical
readers execute.

At the original `1e-5` leakage tolerance, all eight repaired native controls
retain their data and compare successfully, but their propagated leakage upper
estimate is about `1.59e-5`. Their projection precision check therefore remains
unsatisfied. A separately declared `1e-4` control passes; no threshold is
changed implicitly. Direct physical-vector projection differences are at most
`4.03e-13`. Forty independent contraction controls, spanning one
to seven columns, coefficient separations from one to 0.001 and actual leaking
and invariant spans, preserve the directly calculated leakage within the
reported upper estimate. This is bounded numerical qualification, not a
universal roundoff theorem.

On frozen repair `d019244f`, all 524 affected tests pass in 270.217 seconds
including native MPS, ED, numerical jobs, measurements, precision, public
category consumers and study handoffs. The whole six-stage qualification takes
336.291 seconds and peaks at 2,506,620,928 child RSS bytes. The original C4
category and actual lattice-worker consumers still pass. Original retained
Hu checkerboard and honeycomb comparisons preserve their respective pass/fail
outcomes at the original `1e-4` empirical tolerance and their source leakage
limitations. Five studies reopen 781 files and 35 jobs, including the original
failed job. The complete prior scientific E2E reopens 7,503 unchanged files
(2,230,963,847 bytes), preserving its stop and insufficient-evidence assessment.
No new LLM run, solve or physical-state load occurs during those historical
receiving stages; the regression suite separately performs small actual
measurements and solves. The publication record on PR #64 owns the final
outbound head, native push gate and remote checks.

## Numerical-owner handoff and remaining work

The numerical owner has subsequent local `8f3d98fd` work for explicit native
permutation compression and relative-twist comparisons. It is not included in
this PR or qualified by this receiving. Its relative-twist path reuses the same
`_compare_actions` entry and should receive the coordinate propagation when
integrated; retain the original compression and source-precision diagnostics.
Do not overwrite these fixes with the older copies of the shared modules.
Theory's later local search/refactoring remains on its own branch and outside
this numerical publication.

This review closes concrete measurement-consumer defects. It does not finish
autonomous phase-region research, establish a lattice phase, qualify generic
S/T extraction or turn arithmetic uncertainty into a scientific negative.
PR #64 remains for independent review; merging is a separate user decision.
