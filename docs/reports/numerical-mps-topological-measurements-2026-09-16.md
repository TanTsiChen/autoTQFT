# Finite MPS TEE, MES and physical modular measurements

This numerical increment adds three separate measurement routes to retained
finite MPS. It extends the existing `measure` tool and shared ED entropy/MES
analysis; it adds no solver, scheduler, scientific role or compulsory bundle.
The preceding basic ED/DMRG delivery `5d2532e8` was received by full-chain,
whose receiving tests remain separately owned. That acceptance does not cover
this later increment.

## Supported scope

| Route | Implementation and evidence | Physical limits |
| --- | --- | --- |
| Region EE/ES and TEE | Graded rearrangement into a physical region and its exterior, native Schmidt SVD, shared KP or LW subtraction. All terms, spectra, norms and rearrangement costs remain available. | A finite subtraction is not thermodynamic gamma. Disk/annulus shape, boundary distance, width, correlation length, state and observable convergence need evidence. |
| MES | Explicit same-model, same-native-sector candidate MPS; actual Gram matrix; standard Hermitian orthonormalization of the input span; native left/right cross-overlap environments; shared SciPy BFGS search on a cached q^4 purity tensor. | Independent variational candidates do not certify a complete ground space. Search completeness is not proved. Finite overlap between different minima remains measured, without orthogonalizing the minima. |
| S/T routes | Two-/three-cut MES interferometry with the actual candidate Gram metric; physical graded permutations and explicit contiguous parity-even, charge-preserving unitary gates; subspace leakage and Gram checks; existing conditional generator decomposition. | The caller supplies a justified operation, oriented cycles and framing. A generic rotation/translation is not automatically S or T. No generic adiabatic MPS transport, cross-native-sector gate expansion or automatic anyon/vacuum identification. |

All physical numbers and contractions use binary64 real or complex double
arithmetic. QuSpin is not a production dependency. TeNPy 1.1.1 supplies native
canonicalization, swaps, sums, gates and environments; SciPy supplies the
existing optimizer and small Hermitian matrix operations. The actual installed
implementations were inspected, including
[`swap_sites`, `add` and `apply_local_op`](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.networks.mps.MPS.html)
and [`MPSEnvironment`](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.networks.mps.MPSEnvironment.html).

## Numerical choices

The shared geometry's factor order remains the sole coordinate convention.
A region and its exterior each preserve that order. Adjacent native swaps
receive the explicit physical parity sign: generic native `Site` objects must
not infer a second JW convention. Original MPS, Hamiltonians and archives are
unchanged. No production measurement expands a complete ket.

The first supported measurement path keeps every nonzero singular value;
there is no default bond cap or measurement compression. Forecasts propagate
each intermediate rank and include native SVD work, copies, candidate sums
and overlap storage. An exact MPS sum may have the sum of the input bonds.
Forecasts use native stored dimensions rather than exact-arithmetic rank. A
random complex product state exposed that zero-truncation SVD retains a
roundoff-sized singular value (about 9.4e-17); its stored bond grows from one
to two. A proposed smaller Kronecker-rank forecast was therefore withdrawn
before delivery. The regression preserves this case and a graded swap that
physically entangles parity-mixed products. A 24-site, dimension-2^24 prefix
region and candidate-sum control fits 512 MiB without a full ket. General
rearrangements can need much more native storage, even when some of their
new singular values are small. Native SVD workspace is bounded by matrix shape.
Such rearrangement can be impractical despite a cheap DMRG solve. Requests
must then choose another applicable route or a larger justified allocation;
they do not silently lower accuracy. Explicitly controlled compression remains
a later extension when a demonstrated measurement needs it.

Source inspection and a rank-deficient control found that disabling native
swap truncation retains exactly zero Schmidt values. A later A-form conversion
then divides by zero. A native canonical SVD with cutoff zero removes exactly
those null legs before further inverse-gauge contractions. No nonzero Schmidt
value is thresholded. Canonical defects and native discarded weight remain
reported; source arrays stay immutable.

For MES, write each candidate as a Schmidt sum on the rearranged cut. Native
left/right cross-overlap matrices give
`Tr(rho_ij rho_kl) = Tr(R_ij L_jk R_kl L_li)`, with the Schmidt weights
included in `R`. Thus optimizer work depends on q instead of repeatedly
constructing a full ket or physical-region density matrix. Each retained
stationary point is independently checked by a native uncompressed MPS sum
and its Schmidt spectrum. Near-dependent or unresolved candidate frames are
refused, rather than silently dropping a state. Output coefficients refer to
the original normalized candidates; their Gram metric and input-frame
orthonormalization are retained.

Physical MPS projection uses contracted source/image Gram matrices and cross
overlaps. Squared span leakage subtracts close quantities, so a
conditioning-dependent binary64 allowance is retained and its upper estimate
controls acceptance. A request below that overlap precision floor remains
unresolved. It is not reported as a machine-zero direct-vector residual.
Neither this calculation nor phase fixing repairs a nonorthogonal MES frame
or leaking action. Only source candidates are normalized. Intermediate
canonicalization preserves accumulated physical-action norms: twelve gates
that individually pass a 1e-6 unitary tolerance accumulate a 2.4e-6 norm
defect and must fail the final map checks. A regression caught and removed
intermediate normalization that previously hid this defect.

## Qualification

The persistent work root is `WORK/numerical-mps-topology-rv5yfn2a`.
`source-01` freezes `5d2532e8` plus the retained patch and two new source files;
`source-05` is the final source after native-storage and whole-action norm qualification.
Runs configure four standard-library threads before imports. The model
receiving allocation is 4,000,000,000 bytes, within the authorized local
development capacity. Compute and a passive progress window run in tmux.

Twelve focused controls pass, including:

- small full-ED ground-state region entropy comparisons for spinless and
  spinful fermions, hard-core and finite-cutoff bosons, spin-1/2, spin-1 and
  spin-3/2;
- complex, disconnected and reordered graded regions, KP/LW combinations,
  unresolved parity, nonorthogonal and dependent input candidates, cached
  purity/direct sums/finite-difference gradients, and actual conserved charge;
- physical permutations, parity-even gates, charge-changing and nonunitary
  refusal, finite MES overlap and leakage below the Gram precision floor;
- toric S/T operations against full ED while forbidding an extended/full-ket
  `get_theta` in the MPS action;
- real public DMRG trials of a symmetry-breaking doublet, region/TEE/MES and
  derived modular measurements, followed by historical reuse with no solve;
- startup/failure observation and an observer that raises, without changing
  the numerical result;
- low-bond states in a dimension-2^24 physical space without an extended ket,
  a graded swap that physically entangles parity-mixed products, and random
  complex products whose zero-truncation SVD stores roundoff-sized values.

The final retained benchmark run completes in 5.457 seconds, with measured
process peak 304,562,176 bytes. This includes small reference-state preparation and
receiving; it is not a solver benchmark or autonomous research latency.

The combined source passes 260 affected ED/observables/MPS/history/C tests in
88.178 seconds. The final twelve-control run passes in 3.966 seconds, including
full Schmidt probabilities, additional spin-1/boson purity controls and native
storage bounds. Earlier frozen logs and results remain immutable. Final G0/G1 passes in
298.117 seconds with child-process peak 2,665,332,736 bytes; this is the
ordinary developer gate, not a physical phase verdict or release authority.
Source/dependency comparison, lifecycle/gate inventories, local documentation
links, privacy self-tests and the scoped outbound scan also pass.

| Reviewed physical case | Result |
| --- | --- |
| Toric 2x2, dimension 256 | Both cuts independently find four isolated MES, one candidate basis per cut, in 24 starts. The two-cut overlap magnitude differs from 1/2 by at most 8.36e-11. Explicit physical S and shear T agree with the previously qualified charge/flux reference within 3.34e-16 and 7.78e-16. The declared `U*S^-1` decomposition recovers the same conditional S and relative twists. |
| Toric 3x3, dimension 262144 | MPS KP subtraction gives gamma=0.6931471805599454. All seven region entropies match the retained independent stabilizer/ED control within 8.89e-16. Its largest method forecast is 482,378,450 bytes. This checks the estimator on the known flat-link reference, not autonomous state discovery or a new full ED solve. |
| Hu hard-core boson 2x2 | Three retained DMRG trials agree with independent same-state Schmidt calculations within 4.45e-16 and KP combinations within 7.78e-16. The largest selected entropy difference from the ED ground state decreases from 1.055 at chi=2 to about 1.20e-5 after chi=16 refinement. |
| Hu spinless fermion 3x2 | Same-state region entropy and subtraction errors stay below 4.45e-16 and 8.89e-16. The largest selected entropy difference from the ED ground state decreases from 1.721 at chi=2 to below 4.91e-8 after chi=16 refinement. |

The Hu comparisons retain original state hashes and original producer coverage;
no completed archive changes and no new Hu solve is made. Their tiny chosen
entropy subtraction is a contraction control, not a suitable disk/annulus
scaling family. Small energy errors do not erase the remaining entropy errors.
The Ising doublet is a useful negative control: MES and low multiplicity alone
do not establish intrinsic topological order.

Detailed final outputs are under `models-05/`: both toric MES searches, two-cut
overlap, physical S/T and generator projection, the seven-term KP measurement,
and six original Hu-state measurements. `report.json` records errors, cost and
bindings; `models-01/` retains the earlier receiving. Initial failures are retained in `core-01.log` through `core-03.log`
and `physical-public-01.log`: null Schmidt legs, coefficient-record shape and
native integer serialization were corrected without changing acceptance
tolerances. `physical-public-03.log` additionally exposed a progress event
starting after the first Gram contraction; start/failure now surround it.

## Receiving boundary and remaining scope

The public tool keeps each ordered `candidate_plans` run, its binary state,
summary and all selected MES dependencies. Existing history carries these
bindings into later measurements. C's frozen computation source inventory
includes the new MPS measurement owner. Existing ED requests and ordinary MPS
products, prefix entropy and trial comparisons retain their interfaces.

This delivery supplies finite estimators. A scientific study still has to
obtain and qualify appropriate states, vary bond dimension and starting states,
check region/geometry/width effects and judge whether a modular interpretation
is justified. Automatic discovery of a complete DMRG manifold, controlled
measurement compression, general MPS adiabatic transport, cylinder scaling
studies and autonomous choices using these new measurements are not qualified
by the developer controls. Full-chain receiving of this increment is separate.
