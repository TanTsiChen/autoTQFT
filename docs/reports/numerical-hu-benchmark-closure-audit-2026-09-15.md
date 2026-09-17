# ED coverage of the selected Hu model benchmarks

This audit corrects the numerical development priority after the user
reaffirmed Hu's model set as the project's scientific benchmark set. It
reviews source definitions and retained qualification reports; it runs no
new ED, MES optimization or scientific-role experiment. Kernel correctness,
named-model reproduction and open-ended model research have different
completion boundaries. Passing the first does not complete the second.

Follow-up correction: the [2026-09-16 raw-result receiving](numerical-hu-benchmark-receiving-2026-09-16.md)
finds existing honeycomb 4x4 MES and rotation measurements that this report-only
audit missed. Their original spectral coverage remains unresolved. Use that
receiving report for current benchmark progress; the table below records the
earlier assessment. The subsequent user size review also corrects this audit's
mandatory paper-size requirement: fermion 4x6 is a deferred literature/scale
target, while representative model qualification and version closure precede
DMRG. Selecting the benchmark models did not require every published size.

## Sources and retained delivery

Remote heads were checked on 2026-09-15: the repository branch
`hu/lattice-numerics-architecture` is
`56a6453184ce96c776026b6634668535b87c01af`; the corresponding fork branch is
`8b42e38563427beb07d4c484e061ae4c5a901449`. Their model subtrees are identical.
The [four-model index](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/INDEX.md)
separates physical profiles from reference expectations. Its three FCI
benchmarks cite [Zhu, Sheng and Haldane](https://arxiv.org/html/1305.2255v1).

The inspected ED delivery is `eb85e947`, locally received by the full-chain
branch at `81ab4ad5`. The numerical development checkout is `5194f114`, which
also contains the first finite MPS method. This audit preserves those actual
test results and receiving facts. It does not extend their scope to completed
reproduction of all four selected model benchmarks.

## Evidence by model

| Model and selected target | Retained evidence | Outstanding benchmark scope |
| --- | --- | --- |
| Toric code | Seven finite-space encodings on 2x2 and spin-1/2 on 3x3 have physical-frame entropy/MES/action controls against independent references. Later exact stabilizer-rank checks give disk KP gamma=ln(2); microscopic rotation/shear controls reproduce S and relative twists. | Reuse these qualified representative calculations. The separate Hu 4x4 production profile is not claimed as executed. Seven encodings of one order do not replace the three interacting FCI benchmarks. |
| Checkerboard hard-core boson, 4x5 cells, five particles | The actual dimension-658008 request completes adaptive four-to-six-state solving with empirical q=4 support. Retained MES, strings and entropies have independent same-state checks. The raw two-cut overlap was compared with the published finite S, preserving nonorthogonality and all allowed label choices. | Bind each retained result to the exact profile, cuts and selected reference objective. Complete the acceptance accounting without rerunning already qualified results. Preserve empirical spectral coverage and distinguish a finite S comparison from T extraction. |
| Honeycomb hard-core boson, 4x4 cells, eight particles | Smaller interacting calculations qualify Hamiltonians, states, geometry and measurements. In particular the tiny 2x2 example fails the proposed two-state modular interpretation; that is a useful finite-size control. | The reference-size MES/S/rotation-twist experiment has not been reproduced. Review the current generic charge/momentum representation and complete solve-plus-measurement cost, then perform the applicable benchmark. Smaller-size nonresults do not discharge this requirement. |
| Honeycomb spinless fermion, 4x6 cells, eight particles | Smaller sizes have independent spectra and fermionic measurement checks; later 5x3 calculations extend finite geometry/entropy evidence. | The reference-size three-state MES/S experiment has not been reproduced. Its execution and measurement feasibility require review under the existing development memory budget. This rectangular profile supplies no T reference. |

Evidence comes from the [initial benchmark review](hu-lattice-modular-benchmark-review-2026-09-13.md),
[sector and physical-measurement report](numerical-sector-modular-ed-2026-09-13.md)
and [scientific measurement closure](numerical-ed-science-closure-2026-09-14.md).
This audit reads those reports; it does not relabel their checks as newly
rerun validations or claim to have reopened every original result.

The checkerboard comparison is substantive existing progress. Its reported
maximum element error 0.014963 and Frobenius error 0.032297 are below the Hu
finite-S oracle's respective 0.04 and 0.08 limits. The reported raw unitarity
defect 0.040059 is below 0.08. These arithmetic comparisons do not by
themselves assert that every profile objective, Gram-conditioning check and
source binding has now been accepted. The original partial run and the later
qualified adaptive successor must retain their separate spectral statuses.

## Measurement identity and acceptance

The reference experiment determines what is compared. Match the Hamiltonian,
couplings, filling, boundaries, geometry, chain/JW convention, cuts and action
direction before interpreting a disagreement. Published finite data,
independent numerical references and ideal TQFT matrices are distinct
comparison objects; the honeycomb boson reference explicitly includes a
Lowdin-processed cross-implementation quantity. Preserve the raw measurement
and any separately declared processing rather than silently substituting one
for another.

The paper's torus Renyi-2 entropy contrast, S_max-S_min, is a different
observable from a disk KP or annulus LW subtraction. Its stated Laughlin
comparison is ln(m), with the geometry/boundary convention exposed. A KP
implementation test cannot be counted as reproduction of that contrast.
Computing the contrast also needs an adequately checked maximum, not only
the current MES minima. It remains a selected benchmark question, not a
requirement to invent a universal entropy optimizer or demand every estimator
for every model.

Finite MES nonorthogonality and finite matrix deviations must be compared
with the actual reference precision and finite-size data. Exact-unitarity or
machine-precision checks must not become an unexamined veto of an otherwise
meaningful finite benchmark. Conversely, fitting the ideal answer, repairing
raw matrices or hiding leakage cannot establish agreement. Audit the existing
status consumers against this distinction during reproduction.

Expected state counts and modular answers remain evaluator-side. Developers
may inspect reference definitions to build and assess the benchmark, while
raw production solving and any blind research-role inputs retain their
established physical-input boundary. No construction recipe is passed to the
lattice proposer. Hu's historical outputs guide comparison; they are not an
executable numerical reference or an automatic authority over a discrepancy.

The user's receiving boundary also applies to Xiao's DMRG work. Compatible
ideas may be reused after reviewing their assumptions and scientific purpose;
already explicitly agreed decisions retain their agreed authority. Suspected
conflicts require review before considering adoption or a reconstructed
implementation, and established conflicts cannot enter unchanged. Benchmark
sets can directly supply evaluation inputs, while verified prior experiments
and lessons accumulate with their original scope. None of these forms of
reuse imports a contributor's whole architecture, harness or target exposure
policy. The durable rule is in [project continuity](../../PROJECT_CONTINUITY.md#review-contributed-numerical-methods-and-reuse-verified-evidence).

## Planning correction

The current [roadmap](../ROADMAP.md) makes completion of this named benchmark
set the next numerical development unit, before additional DMRG development.
First reuse and account for toric/checkerboard evidence, then address the
honeycomb boson rotation benchmark and fermionic MES/S benchmark. Genuine
resource limits remain explicit uncompleted objectives; they cannot be
converted into a passing benchmark or removed under an optional-research label.
Review existing general reductions and whole-path costs before deciding what
fits. No oversized job, repeated qualification of every new size, new
eigensolver or model-specific production shortcut is implied.

The immediate audit changes documentation and task accounting only. The
previous finite ED P1 implementation and bounded research-judgment checks
remain valid; broad scientific benchmark closure is still open. The delivered
MPS method is preserved, with its convergence/execution work queued behind
this correction. Ordinary lattice research using already received ED remains
independent of the numerical developer's benchmark work.
