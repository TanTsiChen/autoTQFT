# Replaying the final 3x3 and 3x4 physical intervals

Set `RUNS` to the directory containing the original run folders listed below, `PY` to the qualified Python executable with NumPy and SciPy, and `WORK` to a fresh external writable review directory.
Run the commands from `research/fibonacci-bilayer-sos`.
Use binary64 NumPy/SciPy arithmetic and set the BLAS/OpenMP thread counts before importing them.
The original arrays are separate from this Git checkout, as explained in [the evidence index](../evidence/README.md).

```sh
export OPENBLAS_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 OMP_NUM_THREADS=4
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$WORK/3x3/index-certificate" "$WORK/3x4"
cp "$RUNS/fibonacci-accuracy-20261114/global-problem.json" "$WORK/3x3/"
cp "$RUNS/fibonacci-accuracy-20261114/global-receipt.json" "$WORK/3x3/"
cp "$RUNS/fibonacci-accuracy-20261114/spectral-intervals.json" "$WORK/3x3/"
ln -s "$RUNS/fibonacci-accuracy-20261114/full-band" "$WORK/3x3/full-band"
ln -s "$RUNS/fibonacci-accuracy-20261114/trial-0.npy" "$WORK/3x3/trial-0.npy"
ln -s "$RUNS/fibonacci-accuracy-20261114/trial-1.npy" "$WORK/3x3/trial-1.npy"
"$PY" -B -u global_spectral.py "$WORK/3x3" --rebuild
"$PY" -B -u singlet_tight_certificate.py \
  "$RUNS/fibonacci-3x4-singlet-1e8-20261115/trial" \
  "$RUNS/fibonacci-3x4-singlet-accuracy-20261115/index-v2/full-B/receipt.json" \
  "$RUNS/fibonacci-3x4-coupled-20261115/final-norm/full-B/receipt.json" \
  "$RUNS/fibonacci-3x4-singlet-accuracy-20261115/replay.json" \
  "$WORK/3x4/replay.json"
```

The 3x3 command reconstructs the full reference audit, all nine Schur comparisons and the exact integer residuals.
The 3x4 command recomputes the full final-trial residual and centered Rayleigh enclosure, with the original C19 sector and C21 second-level certificates as explicit prerequisites.
It does not repeat the earlier construction of those two certificates.
Their derivation and full-chain replay are described in [the coupled proof](rectangular-coupled-proof.md) and [the second-level proof](rectangular-singlet-residual.md).
Run each command into fresh outputs, preserving the original completed records.
The accepted exact endpoints must match the compact receipts in `../evidence`.

Small controls need no external wavefunction archive.

```sh
c++ -std=c++17 -O3 -shared -fPIC integer_residual.cpp -o "$WORK/integer-residual.dylib"
"$PY" -B checks.py "$WORK/integer-residual.dylib" -v
"$PY" -B singlet_coordinate_check.py
"$PY" -B singlet_precision_check.py -v
```

On platforms using a `.so` shared-library extension, use that extension in both the build output and the test argument.
The local control suite covers 33 regression tests, three coordinate/operator comparisons and two precision tests.

# Replaying the 3 by 3 Fibonacci bilayer calculation

The input model and the retained inquiry 0020 comparison come from the
same example revision, `e588827a38176f6d071f2a6263d869b7b1fc9237`.
Only `input/model.json` and `input/physical_conditions.json` are needed
for the SOS. The ED comparison is `input/ed_0020.tsv`, first data row.

The external run directory is the sibling checkout storage at
`autoTQFT-data/work/runs/fibonacci-sos-20261114`. Its
`rotation-source/SHA256.json` identifies the exact source snapshot for
the rotation-averaged strip certificate. Its `refined-strips` directory
contains the problem, certificate, compressed integer factors, construction
timing and replay receipt. The earlier levels are in `plaquette`,
`layer-squares`, `mode-squares`, `strip-layers` and `rotation-strips`. The Fourier and
strip problems have different exact decompositions of the same physical
Hamiltonian. There is one receipt per complete level.

Set RUN to the external run directory. From the research folder on macOS,
with Python, NumPy and SciPy in the active environment, run

```sh
c++ -std=c++17 -O3 -shared -fPIC integer_residual.cpp -o "$RUN/build/replay.dylib"
python -B checks.py "$RUN/build/replay.dylib" -v
VECLIB_MAXIMUM_THREADS=4 python -B certificate.py verify \
  "$RUN/refined-strips" --kernel "$RUN/build/replay.dylib"
python -B ceiling.py verify "$RUN/strip-ceiling"
python -B ceiling.py verify "$RUN/weight-refinement"
```

The first verification recomputes each shifted Gram from the model, checks
all saved triangular witnesses and demands equality to the saved receipt.
The last two commands run rational variational checks on the five-
and eight-weight relaxation ceilings. The ceiling uses no global wavefunction.
All verifiers ignore ED data. A fresh build requires a new output directory:
replace `verify` by `build`, set `--family rotation-strips` and pass
`--weight` using the exact comma-separated list in
`refined-weights.txt`. Construction and replay of the final level ran
in the same frozen lower-bound source as the first rotation-averaged level.
The refined weights came from independent component Rayleigh cutting planes.
The search froze its source in `dual-frozen` and retained the nine-trial
mixture in `weight-refinement`. Detailed elapsed time and high-water memory are in
`refined-run.log`. Each level uses the physical dimension 8^9 globally;
the actual cluster and momentum dimensions enter the corresponding receipt.

These are research-side finite-matrix SOS certificates. The historical
SDP branch at `757bae85f48083cddeaa0c86d957772621e6d4b4` accepts Pauli,
complete-particle, and Krylov problem schemas. This mixed-spin cluster
certificate and its verifier live in this research directory.

## Complete adjacent parallel strip consistency

The new retained run directory, named OVERLAP below, is the sibling data path
`autoTQFT-data/work/runs/fibonacci-overlap-20261114`. Its `lower-source`
and `ceiling-replay-source` directories have SHA-256 manifests. The latter
checks every row difference entry using the conserved magnetic weight and
a per-block integer accumulation bound.

```sh
python -B checks.py "$OVERLAP/overlap.dylib" -v
VECLIB_MAXIMUM_THREADS=4 python -B "$OVERLAP/lower-source/certificate.py" verify \
  "$OVERLAP/lower" --kernel "$OVERLAP/overlap.dylib"
VECLIB_MAXIMUM_THREADS=2 python -B "$OVERLAP/ceiling-replay-source/overlap_ceiling.py" \
  verify "$OVERLAP/cover-cuts"
python -B compare.py "$RUN" comparison.json --overlap "$OVERLAP"
```

`lower-weights.txt` gives the sixteen rational coefficients of the lower
witness. To regenerate the numerical proposals, run `overlap_search.py`
with a fresh directory, the preceding run's `refined-weights.txt` and
`--iterations 68`. The exact lower build uses the family
`adjacent-row-consistency`. The ceiling build uses `overlap_ceiling.py build`
with a fresh directory and `--cap -29.64`. Construction takes the model
and physical conditions as inputs. The comparison command binds the separate
ED reference only after both receipts exist. Search and replay timings are
in `lower.log`, `cover.log` and
`full-replay.log`.

## Complete layer-strip and adjacent-strip consistency

Set LAYER to the sibling run directory
`autoTQFT-data/work/runs/fibonacci-layer-marginals-20261114`. Two frozen
lower sources give the exchange/chirality and the four-spin refinements.
The winning weights are in `quartic-weights.txt`, and the 21 factors and
model-bound receipt are in `quartic`. Reopen them and the independent
integral physical trial from the research directory.

```sh
python -B checks.py "$LAYER/quartic.dylib" -v
VECLIB_MAXIMUM_THREADS=4 python -B "$LAYER/lower-source/certificate.py" verify \
  "$LAYER/lower" --kernel "$LAYER/replay.dylib"
VECLIB_MAXIMUM_THREADS=4 python -B "$LAYER/quartic-source/certificate.py" verify \
  "$LAYER/quartic" --kernel "$LAYER/quartic.dylib"
python -B layer_trial.py "$LAYER/physical-parent"
python -B compare.py "$RUN" comparison.json --overlap "$OVERLAP" --layer "$LAYER"
```

Each lower manifest binds the same model and physical conditions. Search
weights are proposals. Verification only uses the model, coefficient list,
and triangular integer factors. The physical trial stores the exact kets,
their magnetic labels and the Gaussian-integer bipartite coupling in
`physical-parent`. Its normalized Rayleigh quotient supplies a fully
feasible point for the strengthened relaxation.


The restricted scalar ceiling has its own frozen source and 30 retained
triples. Run the following fresh replay for the 29-dimensional subspace.

```sh
python -B "$LAYER/scalar-bundle-source/layer_ceiling.py" verify "$LAYER/scalar-bundle"
```

`scalar-bundle.log` records the successful stabilized search and replay.
`scalar.log` records a preceding search which exhausted its trial budget.
No result from that unfinished search was used. This ceiling applies only
to the specified scalar multipliers.

## Complete Hermitian multiplier ceiling

Set FULL to the dated run folder and PY to the Python environment used by the preceding replay. The ceiling input is the full-ceiling directory containing manifest.json, parent-integer.npy and tangent-integer.npy. The verifier accepts these inputs without the numerical Krylov or bundle vectors. It recomputes the complete matrix residuals in the magnetic basis, checks the three exact spatial identities on the parent, applies the positive repair bound and compares its receipt with the stored one.

```sh
export FULL=${RUNS}/fibonacci-full-hermitian-20261114
export PY="${PY:?set PY to the qualified Python executable}"
VECLIB_MAXIMUM_THREADS=5 OPENBLAS_NUM_THREADS=5 "$PY" -B "$FULL/physics-source/tangent_certificate.py" "$FULL/full-ceiling"
"$PY" -B compare.py "$RUN" comparison.json --overlap "$OVERLAP" --layer "$LAYER" --full "$FULL"
```

The full matrix search can be repeated with matrix_dual.py, a fresh output folder and the retained quartic-weights.txt seed. The compact exact upper proof uses an independent compatible primal family. The accepted artifacts and their two integer vector hashes are in full-ceiling/receipt.json and manifest.json. The original best-full-matrix.npz contains the numerical multipliers.

## Complete-system lower certificate

The dated run stores the exact input bindings in global-problem.json, two integer trials in trial-0.npy and trial-1.npy, and the full single-layer frames in full-band/. Run the frozen verifier to rebuild all 180 layer-weight/momentum files and their checks, the nine full-complement Schur matrices, the integer Rayleigh residuals and the level count. The near-ground intervals remain disjoint under the directed upper rounding of both residuals. Its output is global-receipt.json. A complete execution takes several minutes. The compact receipt-assembly pass consumes the already verified intermediate arrays.

```sh
export ACC=${RUNS}/fibonacci-accuracy-20261114
"$ACC/replay-global.sh" --rebuild
"$PY" -B "$ACC/source/tangent_energy.py" "$FULL/full-ceiling" "$ACC"
"$PY" -B checks.py "$LAYER/quartic.dylib" -v
"$PY" -B compare.py "$RUN" comparison.json --overlap "$OVERLAP" --layer "$LAYER" --full "$FULL" --accuracy "$ACC"
```

The certificates assume the ordinary binary64 model for matrix products. The exact integer variance and final lower/upper endpoint arithmetic use guarded integer summation and rational numbers. The numerical ED file is read by compare.py only.
