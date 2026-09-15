# Eigensolver correctness, native search and larger matrix-free controls

This review localizes the retained incorrect ARPACK lowest-k result, strengthens
the existing qualification checks, and compares standard methods with the
existing custom fallback. Production solver selection and adaptive policy are
unchanged. Source change `e84bc4bd` is byte-identical in its three affected
modules to the tested snapshot `c0d0b80d`.

Evidence lives under work key `numerical-eigensolver-foundation-0csodv7l`.
The frozen `source/`, experiment scripts, input/reference and returned frames, warnings,
comparisons and logs remain. The [preceding isolation](arpack-lowest-k-isolation-2026-09-11.md)
separately establishes reproduction without project or QuSpin code.

## What failed inside the native search

`arpack-trace-final/` inspects SciPy 1.18's final Lanczos basis before native
eigenvector extraction, then independently diagonalizes Q-transpose H Q.
The traced and ordinary public calls return identical energies and the same
eigenspace. For AKLT6, k=12/ncv=64/tol=1e-12, the final basis is orthonormal
to 1.36e-14. It contains four accurate directions in the five-dimensional
first-excited eigenspace. Its fifth principal overlap is only 0.722287.
Independent Rayleigh-Ritz extraction from that basis repeats the incorrect
lowest-12 spectrum. Increasing ncv to 128 at the same tolerance still misses
the direction in this seed, with fifth overlap about 1.10e-5.

This is a search/convergence failure of the requested lowest-k task; the
Python extraction and sorting do not introduce it. The native
[convergence test](https://github.com/scipy/scipy/blob/v1.18.0/scipy/sparse/linalg/_eigen/arpack/arnaud/src/arnaud_s_double.c#L921)
checks residual estimates of available Ritz pairs, and
[the stopping branch](https://github.com/scipy/scipy/blob/v1.18.0/scipy/sparse/linalg/_eigen/arpack/arnaud/src/arnaud_s_double.c#L708)
exits once enough such pairs have converged. That test does not establish
that an unresolved lower-energy multiplicity is represented. The exact
roundoff/restart trajectory explaining every missing direction has not been
proved. Neither a universal failure rate nor an implementation-wide defect
claim follows.

The first private-workspace inspection incorrectly interpreted SciPy's raw
column-major buffer using its Python array shape; its span diagnostics are
invalid. The next inspection fixed that layout but read Ritz-bound scratch
space after extraction. Both remain retained. Only `arpack-trace-final/`,
with checked layout and copies taken before extraction, supports the above
internal conclusion. These diagnostic mistakes did not change native calls
or the independently established wrong returned spectrum.

## Complete-reference qualification

`ed_qualification` now supplies `assess_eigenpairs` to check every requested
ordered energy and each resolved reference eigenspace, including excited
clusters. Unitary rotations inside a cluster are permitted. If k cuts a
cluster, the returned directions must lie inside its complete reference
space; equality with that larger space is not required. It rejects short
returns, duplicate directions, swapped nondegenerate states and the exact
zero-residual counterexample with an omitted excited copy.

The QuSpin topological controls use this same check for their compared
reference frame and every project-returned state whenever their complete
reference is available. Three fresh six-site open/periodic AKLT and product
controls pass. Open AKLT's original ARPACK frame remains explicitly failed,
while the block reference and project frame pass. This does not add a dense
oracle to production or change retained numerical archives.

The native comparison uses eight matrices: two rounding-distinct AKLT6
constructions, the diagonal product control, identity, a nondegenerate chain,
rotated multiplets, crowded multiplets and a complex Hermitian multiplet
control. Dimensions are 128, 256 and 729. Two exploration seeds and two
disjoint validation seeds give 224 planned comparisons. Twelve complex
ARPACK configurations are inapplicable to the selected Hermitian-only
comparison because SciPy delegates them to general eigs. All other methods
use real float64 or complex128 according to H.

`native-return-audit.json` compares the entire native request, including all
24 states when the native API requests 24. Earlier per-case reports also
retain the separate common first-12 comparison; success of that shorter
window must not be counted as success of a native 24-state request.
Energy tolerance is 1e-8, subspace tolerance 2e-7 and cluster resolution 1e-9.

| Method/configuration | Whole native request passing |
| --- | --- |
| ARPACK k=12, ncv=64, tol=1e-12 | 14/28 |
| ARPACK k=12, ncv=64, tol=0 | 22/28 |
| ARPACK k=24, ncv=128, tol=0 | 28/28 |
| LOBPCG k=12 | 27/32 |
| LOBPCG k=24 | 29/32 |
| PRIMME k=12, basis at most 128 | 32/32 |
| Custom block Ritz, 12 wanted and 24 working columns | 32/32 |

These are selected finite input/settings comparisons, not independent model
samples or population success probabilities. LOBPCG failures carry explicit
nonconvergence warnings, unlike ARPACK's normally returning wrong windows.
Changing LOBPCG's built-in restartControl to 4 does not repair all controls:
43/48 complete native comparisons pass over the original and fresh seed sets.
At most one native continuation from the retained whole 24-state block gives
48/48 full-reference passes, including 16 fresh-seed controls. Both attempts
survive. The continuation trigger uses the first-12 physical residual target;
all 24 requested states are nevertheless assessed afterwards. This is bounded
recovery evidence, not a universal convergence policy.

## Symmetry and larger inputs

`sector-control/` verifies zero cross-sector entries and enumerates all 13
total-Sz sectors of AKLT6. Each sector contributes its first min(12, dimension)
states; only tiny sectors use complete Hermitian eigh. Sorting their union
recovers the correct global first 12 and all included eigenspaces in 8/8
controls. The largest sector has dimension 141 instead of 729. No charge
sector is removed from the physical problem. This supports further use of
verified conserved quantities, not an automatic symmetry inference or a
general sector-solver implementation.

`large-native/` compares the same four methods on the actual parallel
matrix-free AKLT operator, at lengths 8 and 10 and seed 19003. The source
snapshot and original physical documents are frozen. Independent Kronecker
assembly checks the action on three vectors and the archived coordinate
convention. Every method passes the analytic four-state ground-space check
and the retained QuSpin first-12 energy/subspace comparison. The largest
subspace discrepancy is below 7.0e-11. All requested native energies, including
24 for ARPACK and LOBPCG, also match the retained partial reference within
2.24e-13. Complete large spectra are unavailable, so this is cross-comparison
and analytic ground evidence, not complete-spectrum certification.

| Native method | Dimension 6561, seconds / H-vector columns | Dimension 59049, seconds / H-vector columns |
| --- | --- | --- |
| ARPACK k=24/ncv=128/tol=0 | 3.82 / 588 | 39.68 / 763 |
| LOBPCG, 24-state block with at most one continuation | 6.64 / 3635 | 121.78 / 6015 |
| PRIMME k=12 | 2.73 / 1115 | 34.92 / 1369 |
| Custom block Ritz, 12 wanted / 24 working | 6.30 / 3445 | 89.55 / 4901 |

These are single-window native costs, excluding adaptive window growth,
independent starts, complementary probes and complete study I/O. Native
stopping criteria differ: LOBPCG/PRIMME use a 1e-11 absolute target, ARPACK
uses tol=0, and block Ritz uses conservative norm-scaled relative stopping.
All are assessed against the same physical comparisons. These measurements
are not a universal timing ranking; other development checks overlap part
of the run. No speedup against the earlier full adaptive study is claimed.

Four CPU threads and a 2 GiB operator allocation are requested. Large block
actions visibly use four workers; ARPACK scalar actions use one, and PRIMME's
observed block actions use one or two according to their column work. Total
worker time is 308.35 seconds, peak RSS 565903360 bytes. No reduced precision
or walltime/RSS termination is used.

## Implementation consequence and validation

Use the stronger whole-request criterion for numerical qualification. Do not
promote k=12 ARPACK on these degenerate windows merely because its residuals
are small, or adopt tol=0 as a general fix. Expanded ARPACK and native block
methods remain serious alternatives. Qualified conserved-sector handling and
standard-library continuation deserve priority over additional custom solver
machinery. This cohort demonstrates no accuracy/cost advantage of the custom
fallback over the applicable standard alternatives.

The production default and fallback remain unchanged pending matched full
adaptive-consumer qualification; this experiment alone does not justify a
global dependency or solver switch. Existing polynomial coverage diagnostics
still require a demonstrated incremental benefit. The 31 affected tests,
three fresh physical QuSpin controls, source lifecycle and privacy checks pass.
Ordinary G0/G1 passes on e84bc4bd in 264.22 seconds. All six fresh project
energy/state arrays equal the original three control outputs byte-for-byte.
The evidence manifest records 1172 saved arrays, with all 1156 floating-point
arrays in float64 or complex128; remaining arrays are exact integer indices
and charge labels.
The numerical and gate workers have finished.
