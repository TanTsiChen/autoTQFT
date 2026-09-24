# Optional compression of native MPS physical permutations

The existing MPS physical-action tool now accepts an explicit
`permutation_max_bond`. On the original Hu honeycomb candidate states, a
measurement bond cap of 1,024 reduces native action time from 122.768 to
29.374 seconds and measured peak RSS from 3.018 to 0.954 GB. Its complete
complex projected matrix differs from the untruncated reference by
3.8004e-5 in the largest entry. This is a useful measurement cost/accuracy
option, not improved DMRG states or a completed modular-data extraction.

Implementation is `931649869021492c9ff6aeff13f1f78e97daf5b9`; the
experimental baseline is `37e1ef56911fe60acc09c75e10845e1b7c2d3654`.
Compact evidence is retained under `WORK/numerical-mps-compression-6ml2uzuj`.

## Contributor experience and adopted scope

The [earlier contributor review](numerical-honeycomb-mps-t-2026-09-22.md)
identified Xiao's finite-bond physical swaps as a candidate method. This unit
inspects the immutable `dmrg_calculateT.jl` at
`1c09ca95023bf9ad6776cba8b36c165e2d3fe541`, then tests the idea on the same
states with the established native TeNPy backend. The contributed maximum
bond 512 and its doubling are matched controls, not model defaults.

The installed TeNPy 1.1.1 implementation owns SVD truncation, canonicalization
and overlaps. Its `trunc_cut` is an amplitude criterion whose square enters
discarded-weight selection; the numerical value of an ITensor cutoff is not
copied as an equivalent native tolerance. Preliminary cutoff-only controls
remove negligible weight and provide no useful time or memory improvement.
The public increment therefore adds only the explicit bond parameter, not a
second compression algorithm or a package-independent cutoff translation.

The parameter limits the split bond after each adjacent swap. Existing input
bonds and exact local gates can be larger. It applies only to native MPS
physical-action permutations; TEE, MES optimization and the DMRG solve are
unchanged. Omission retains every nonzero singular value. Every operation
uses float64/complex128; source MPS tensors remain immutable. Original
fermionic grading and physical gather-order conventions are preserved.

Planning includes source operators/tensors, intermediate states and the full
matrix workspace before a native SVD is truncated. The selected capped
requirements are 5.187 and 16.558 GB for caps 512 and 1,024. These remain
conservative dense bounds, larger than the observed charge-block storage;
this experiment does not qualify a tight peak predictor. Requirements serve
concurrent execution and do not select a scientific cap or terminate work.
The allowed physical scope is 32 GB. No scheduler, state format, source lock,
target-dependent rule or automatic model/size policy is added.

## Matched Hu physical-action measurement

Reuse the original honeycomb hard-core-boson 4x4 torus, 32 sites, N=8,
two retained chi512 MPS, saved MES coefficients and the literal Q action.
There are 220 adjacent swaps per image. The original physical-coordinate
receiving already establishes its direction, `Q = T0^-1 S0^-1`; this unit
does not infer it from fitted overlaps or supply expected anyon data.

The states, candidate order, complex MES coefficients, Hamiltonian and
geometry are identical across variants. Each run has a four-thread
environment established before native imports. Runs are serial, using the
same environment and source checkout without state, environment or checkout
copies. No new ground-state solve or enlarged lattice is requested.

| Measurement route | Native time | Driver including loading | Peak RSS | Maximum complex-entry error | Image leakage estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Untruncated baseline | 122.768 s | 123.162 s | 3.018 GB | reference | 0.046973 |
| Native cap 512 | 11.288 s | 12.042 s | 0.599 GB | 1.0086e-3 | 0.087001 |
| Native cap 1,024 | 29.374 s | 30.124 s | 0.954 GB | 3.8004e-5 | 0.044688 |

The untruncated baseline reproduces the independently qualified original
matrix to 3.31e-15 in Frobenius norm. Production capped matrices and both
Gram matrices exactly reproduce their experimental counterparts. The source
Gram is unchanged. These are individual measured runs, not universal speedup
or peak-memory guarantees. For cap 1,024, the observed speedup is about 4.18
for the native operation and 4.09 including state loading.

The cap-1,024 matrix passes the previously selected 1e-4 entry comparison;
cap 512 fails it. Nevertheless, cap 1,024 changes leakage by about 2.285e-3.
A matrix-element test alone would not qualify the physical subspace action.
An intentionally coarse cap 16 is faster but gives a 0.661 maximum-entry
error and is retained as a negative result. Cutoff-only values 1e-12 and
1e-8 take about 139 seconds and about 3.05/3.08 GB, with no material benefit.
This finite comparison closes the selected method question; it does not
justify an unbounded parameter sweep or adopt any of these bonds as a default.

## Accuracy and scientific interpretation

After nonzero truncation, native canonicalization restores the gauge without
further truncation or norm repair. The physical image includes the native
stored norm. The result keeps the complete projected matrix, source/image
Grams, normalization and leakage diagnostics, and per-candidate sums of
discarded weights. These sums are diagnostics, not certified errors of the
final observable, particularly after a nonorthogonal coefficient combination.

The result status is `approximate_physical_projection` when a swap discards
weight. `compressed_image_checks_status` records checks on those approximate
images; it does not establish preservation of the original physical action.
The existing generator decomposition retains finite candidates with no
qualified conditional count or selected top-level S/T. The existing
`compare_measurements(quantity="action_matrix")` carries the approximation
diagnostics through physical-frame comparison and text-only history.

Thus a caller can refine an actual observable using the same public tool,
while distinguishing measurement approximation from source-state convergence,
candidate coverage, finite-size effects and physical modular applicability.
The original Hu leakage, MES nonorthogonality, unresolved interpretation and
unset S/T remain unresolved. This unit does not establish new topological data.

## Validation, corrections and lifecycle

All 326 affected tests pass in 158.350 seconds. They cover native measurements,
ED/MPS comparisons, topological postprocessing, public requests, C jobs,
history and receiving. New controls include seven finite local spaces:
spinless/spinful fermions, hard-core and finite truncated bosons, and
spin-1/2, spin-1 and spin-3/2. Independent full vectors check graded actions,
complex and nonorthogonal coefficients, complete overlap/image Gram matrices,
unchanged sources and double precision. Strong truncation remains approximate;
untruncated or nonbinding caps recover the complete reference.

An actual small C measurement is submitted, executed, reconnected and
collected with its approximation scope intact. A separate public measurement
control rejects the coarse observable comparison, recovers agreement on bond
refinement and reproduces both outcomes from text-only history without tensor
loading. Memory controls retain the original states and pre-truncation SVD
workspace; an explicit cap is never mistaken for smaller input storage.

Two initial developer reference mistakes remain recorded. The small-ket
helper omitted the separate native `state.norm`, so its initial normalized
tensor norms are not full-state norms. The corrected committed controls use
the complete physical vector; the initial Hu matrix benchmarks used native
overlap and were unaffected. A first cost fixture had an unchanged input peak
and therefore could not demonstrate a lower forecast; the corrected fixture
exercises actual intermediate-rank growth. The original failed test log is
retained. Early monkeypatch outputs retain inherited exact-scope strings and
are explicitly experimental records, not public production measurements.
Production outputs carry the qualified approximation semantics above.

Ordinary G0/G1 pass on the implementation source in 434.947 seconds.
Original honeycomb and checkerboard studies reopen 175 and 206 public files
in 8.553 seconds with solve and tensor-loading functions disabled. The 31
selected original measurement/analysis/ledger files and both source HDF5 files
remain unchanged. Original source precision, physical conventions and unresolved
scientific outcomes remain intact.

The compute and passive-observer sessions have exited. Retain the compact
scripts, measurements, negative controls, corrections and logs under the work
key above; source revisions remain reachable in Git and the qualified runtime
is reused. No derived MPS, duplicate source checkout or environment is retained.
Ordinary test staging is removed by the tests. Retire only the superseded
report draft after copying the finished report into this repository; no
original scientific evidence is deleted. The retained work unit occupies about
2.7 MB. Full-chain receiving and remote publication remain separate.

No new scientific LLM role runs in this unit. Actual public tool execution is
qualified; autonomous selection of this new option and a general learning
benefit are not claimed. Next research choices remain with the numerical
agent. Further developer extension requires a concrete unsupported operation,
correctness defect, measured cost obstacle or consequential judgment question;
replica-SWAP, broader transport and disk-assisted sweeping are not automatic
release requirements.
