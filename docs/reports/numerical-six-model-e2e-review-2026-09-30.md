# Six-model numerical E2E evidence review

All six research episodes have returned a frozen analysis and collected their
jobs. Their original studies reopen through the public reader. This establishes
operational completion and readable evidence, not six-model scientific release
acceptance. The review finds one reproduced measurement-comparison defect, a
stale resource-authority input, and an unassessed feasible measurement route.
There is also useful positive scientific evidence that must not be discarded
for failing a machine-precision or thermodynamic-proof standard.

This report is developer/evaluator evidence. The model identities and literature
comparisons below must not enter ordinary blind numerical research inputs.
The initial evidence review required no contributor branch refresh, new solve,
state-archive copy or modification of an original analysis. Follow-up
qualification below also uses small temporary public-tool controls, separate
from the original research episodes.

## Scope and qualification

The campaign began at `999e00a4c8324ca32c00a0cfb256093a084b17fa`.
Resource-repair continuations ran at
`e4abe174adffd119acc52cc3bb683fa0eebd2b8b`. This is a continued campaign,
not six fresh autonomous episodes on one final common head. The relevant
measurement/precision implementations are unchanged on numerical development
head `1cc302c2cfc7d6f23516744be177bb151f2ab2d7`.

| Case | Final invocation | Retained solve records | Measurements | Size analyses | Scientific assessment |
| --- | --- | ---: | ---: | ---: | --- |
| Toric fixed point | run-001 | 5 | 17 | 9 | Earlier finite fixed-point acceptance retained; independent entropy and S/relative-T evidence present. |
| Honeycomb hard-core boson | run-005 | 15 | 54 | 21 | Strong finite two-state topological-candidate evidence and usable conditional modular estimates; comparison defect and interpretation follow-through remain. |
| Checkerboard hard-core boson | run-002 | 40 | 18 | 13 | Finite four-state candidate and conditional S; existing 4x5 cut route was omitted. |
| Honeycomb spinless fermion | run-004 | 13 | 53 | 25 | Qualified small ED observations; larger MPS state/manifold reliability remains unresolved. |
| Ordered gapped Ising | run-002 | 6 | 10 | 5 | Earlier conventional-order screening acceptance retained. |
| High-field gapped Ising | run-002 | 4 | 9 | 10 | Earlier paramagnetic screening acceptance retained. |

Counts describe retained attempts, including failures, and are not success
metrics. All six final analyses reopen with no pending job. The prior three
control acceptances are reused evidence, not newly repeated calculations.
The campaign's old `latest-review.json` still described unfinished episodes at
the start of this audit; the current audit uses final invocation ledgers and
public readers instead of that operational cache.

New validation in this review comprises six public reopens; independent physical
rotation replay for all three non-exact Hu models; two reproductions of the HCB
comparison refusal; two estimates for checkerboard's retained-state MES route;
and 29 selected arithmetic, finite-overlap, rank, parity, ED/native-MPS and
physical-interpretation controls. All 29 controls pass. The independent HCB
probe still fails as described below; passing controls do not cover that defect.

## Reproduced findings

### Same-frame comparison rejects normal contraction differences

HCB measurements `m0047` and `m0054` use the same retained 4x4 physical span,
cut and C6 action, with independently refined MES bases. The production
comparison refuses them both with and without the original raw-action Gram:
`The supplied cross overlaps are inconsistent with the physical Gram matrices.`

The joint Gram minimum eigenvalue is `-8.97e-13`, against an allowance of
`2.17e-13`. Independently contracted physical Grams differ from reconstruction
through the source-coordinate metric by about `9.37e-13`. Using a consistent
metric for the diagnostic matches the column permutation and gives a maximum
action-entry change of `8.15e-15`. An independent replay from the original
10,518,300-coordinate states reproduces the same contraction discrepancy.

`numerical_program._compare_actions` supplies roundoff estimates for the small
MES coefficient arrays but omits the original large physical contractions.
`topological_observables.match_physical_rays` then treats the resulting mismatch
as incompatible physical evidence. This blocks a valid refinement comparison;
it does not show that the original S/T arithmetic is wrong.

Correct the owning comparison path's metric/error accounting and test it on
these actual retained inputs, together with inconsistent-Gram negative controls.
Do not use a finite-size physical tolerance to excuse arbitrary inconsistency,
whiten the measured minima, or weaken solver/state-quality requirements.

### Current resource authority was not conveyed consistently

The execution pool was raised from a historical 32 GB to an authorized 40 GB,
but the original registered `resources.json` research reference still stated
32 GB. All three continued Hu agents explicitly treated that older statement
as their authorization. The local launcher recorded an operational notice but
did not deliver it through the supported research/operational input route.

This is an operational-context receiving defect. An immutable past research
input cannot also be the only source of current resource authorization. Convey
the current allocation through the existing execution/continuation context,
while preserving original scientific inputs; do not add a resource manager.
The agent should be evaluated against the information it actually received.

The discrepancy does not explain every stopping decision: the proposed larger
ED examples also need workspace and multiple vectors and can exceed 40 GB.
Conversely, the fermion variance contractions did finish after requirement
review: their sampled process-tree peaks were about 21.45 and 21.51 GB. An
estimate is a concurrency requirement, not scientific infeasibility evidence.

### Checkerboard stopped without assessing an existing-state S route

The agent solved all 20 momentum blocks of the 4x5, five-particle system,
selected a four-state candidate union, and measured local, density and finite
KP evidence. Its MES/S extraction remains on 4x4; its additional 3x4 MES cut
is thin. The final discussion emphasizes the cost of a larger square torus
with C4 symmetry, but does not assess complementary cuts of the already saved
4x5 candidate span.

The existing public estimator accepts both 20/20 and 16/24 site partitions
of that span. Their measurement estimates are 2.40 and 2.42 GB, before the small
live research catalogue, and reuse four archived momentum frames. Planning
takes about 0.06 seconds per cut. These are estimates, not measured peaks or
promises of an accurate MES basis. No new ED is needed to test this route.

Complementary-cut interferometry does not require a square C4 geometry; a
third suitable cut can address additional correspondence ambiguities.
This is a missed investigation with existing supported tools, not proof that
the missing S would necessarily converge. The general choice is to compare
useful measurements on retained states before deciding that a larger symmetry-
preserving lattice is the only informative continuation.
The method's symmetry-independent scope is described in the
[entanglement-interferometry paper](https://arxiv.org/abs/1412.0677).

## What the physical evidence supports

HCB has a clear finite two-level band on the larger tested tori. On 4x4 its
internal splitting is `0.01057`, the next returned separation `0.55925`, and
the selected local distinguishability is about `0.0091`. Relevant momentum
coverage also uses an explicitly argued C6 orbit reduction; it is not sixteen
independent full spectra. Independent MES searches give Renyi-2 minima
`2.0441459` and `2.3874172`. The physical C6 leakage is about `5.05e-11`, while
the finite MES Gram defect is `0.00985` and conditional S unitarity defect
`0.01697`. These are different kinds of quantities.

The original finite-HCB benchmark reports minima `2.044` and `2.388`,
nonzero MES overlap and approximate modular entries. Our results reproduce
that finite calculation closely. That comparison supports using the finite
estimates; it does not choose a vacuum or prove a bulk limit. The paper also
uses a torus maximum-minus-minimum entropy construction. That quantity cannot
be identified with our finite KP disk subtraction, nor inferred from the MES
minimum alone. See the
[original benchmark](https://arxiv.org/html/1305.2255v1).

The HCB agent correctly moved back to momentum ED when its 4x4 MPS was
insufficiently converged. It calibrated smaller MPS against ED and reused
completed MPS for refinement. Its final positive candidate discussion is
useful, but the original action-refinement comparison was blocked. Conditional
modular branches are not selected in structured final interpretation. That
absence is not itself lost data or a failed comparison route: the existing
analysis field represents a selected vacuum convention, while the original
measurement and target-aware comparator retain all branches. The non-precision
trajectory review below checks this distinction on actual HCB data.
Vacuum/label uncertainty must remain explicit; it need not erase independent
evidence for intrinsic order.

Checkerboard's four-state splitting/exterior separation improves from
`0.02460/0.05627` on 4x4 to `0.001258/0.08324` on 4x5. Its thin 2x6 low band
is strongly locally distinguishable, which the agent correctly separates from
the wider candidates. Independent replay confirms the saved 4x4 C4 action
and its approximately `5.4e-11` leakage. The finite MES Gram and S unitarity
defects are about `0.051` and `0.085`; they are not solver residuals. C4 alone
does not determine T. The omitted 4x5 cut study, rather than absence of a
larger C4 system, is the immediate follow-up.

Fermion research did start with small ED, compare several geometries and
perform a matched 3x3 ED/MPS calibration. The larger 4x6 MPS work used warm
refinement through bonds 128, 256 and 512, independent basins, and review of
the local Lanczos settings. The two final bond-512 energies differ by only
`5.54e-6`, but their variances are about `0.0303` and `0.0301`; bond-256 to
512 changes include about `0.0109` in energy and `0.212` nats in half entropy.
Close energies alone therefore do not establish the needed state accuracy.
The final unresolved assessment is defensible. It must not be repaired by
loosening linear-algebra/state criteria or demanding another large run solely
because this is a positive benchmark.

The small fermion C6 action, including Fock permutation signs, independently
replays within `1.3e-15` in its MES matrix. It supplies conditional small-frame
data, not qualification of the larger MPS or a complete torus ground manifold.
For all three non-exact cases, finite KP measurements were actually performed;
they do not establish a converged bulk entropy constant. This differs from
silently omitting independent entropy altogether.

The toric fixed point supports its finite intrinsic-order assessment with gap,
ground manifold, independent entropy and modular evidence. The two gapped
Ising controls correctly stop after conventional-order or unique-ground-state
screening; making them compute S/T would not improve this negative control.

## Precision audit prompted by this review

Solver accuracy and physical interpretation are separate requirements. This
review changes neither float64/complex128 requirements nor any ED, DMRG,
Lanczos, SVD, truncation, residual or state-quality setting. The suggested
`1e-8` to `1e-10` comparison scale is an example to investigate, not a new
global tolerance or permission to loosen state solving.

A production-source search found 604 matching occurrences in 32 realization
modules, including reference/qualification helpers, documentation and repeated
uses of the same threshold. They are not 604 independent scientific gates.
The retained source inventory and comparison-expression CSV are audit aids,
not a new runtime registry. The main paths fall into these different roles:

| Check family | Current role | Review disposition |
| --- | --- | --- |
| ED residuals, Hermiticity, normalization, ordered-energy and subspace checks | Qualify returned states and spectral evidence; native requests retain their own tolerances. | Preserve accuracy and failure evidence. A physical mismatch tolerance cannot override these checks. |
| DMRG local solver, truncation, sweeps, canonicality, energy/observable refinement | Distinct native termination and empirical state/measurement diagnostics. | Preserve settings; low energy change, small canonical defect and a stable entropy each establish different facts. |
| Gram consistency, rank, overlap phase and condition checks | Determine whether supplied contractions support the stated numerical operation. | Fix the reproduced missing contraction allowance. Machine-epsilon rank floors can be necessary; large physical Hilbert dimension and small projected matrix dimension are not interchangeable. |
| MES optimizer gradient, curvature, direct-purity and direction checks | Qualify a search result in a chosen state span. | Do not relax optimization to hide nonorthogonal finite MES or genuine shallow directions. Fixed curvature/difference thresholds remain candidates for separate conditioning/scale controls. |
| Physical action and two/three-cut diagnostics | Preserve raw matrices, leakage, finite Gram defects and conditional branches. | Existing finite-overlap statuses already allow imperfect estimates. A failed exact-like status is not itself a negative phase verdict. Some shared `tolerance` arguments deserve semantic separation; no blanket threshold replacement is justified. |
| TEE and modular target comparisons | Report differences and stated allowances, with finite-size limitations. | The TEE ULP term only supplements a stated numerical allowance; it is not a physical matching threshold. Modular discrepancy tolerance is explicitly distinct from an error bound. |
| Empirical refinement/size comparisons | State whether an observed change meets a caller-declared goal. | Choose goals for the physical distinction and observable sensitivity. Preserve the change and uncertainty even when a boolean is false. |

The 29 selected controls confirm, among other things, that a relaxed physical
projection tolerance does not alter rank or raw matrices, invalid Grams remain
invalid, nearly dependent MPS candidates need care, finite overlaps remain
visible, and a positive finite KP value alone is not a phase classifier.
There is no `np.spacing` physical acceptance rule in the searched production
realization code. The identified ULP uses concern subtraction/conversion
rounding. Thus the evidence does **not** justify claiming that every precision
check is too strict. It does justify correcting the specific false refusal
and reviewing how finite diagnostics influence agent decisions.

This is a source and selected dynamic audit, not exhaustive large-dimension
qualification of every threshold. Future controls must include changed scale,
matrix/frame size and conditioning, ordinary and adversarial cases, and actual
retained large ED/MPS contractions. A Frobenius norm needs a stated dimension
and normalization convention; changing it to a per-entry average can hide a
bad direction. Any relaxed consistency allowance must still reject differences
large enough to change the claimed numerical result.

## Follow-up: physical evidence before changing tolerances

A subsequent auxiliary-measurement experiment incorrectly treated separation
of tolerance roles as sufficient justification for stricter thresholds. Its
transport/Chern Gram and integrality changes, fixed link/branch thresholds,
correlation allowance change and associated tests were withdrawn. Passing 394
focused tests on that unadopted implementation does not justify those criteria.
The restored auxiliary kernels and caller match the original head; 37 affected
controls pass after withdrawal. Earlier agreed MES, TEE and same-frame comparison
work remains local and separate. No auxiliary threshold change was published.

The correction is to assess actual physical consequences before changing a
requirement. A user-selected physical precision goal must not become a new
universal gate. A looser request accepting an approximate input is not alone a
wrong result; the relevant questions are whether the computation is accurate as
reported and whether its uncertainty supports the claimed physical distinction.
State-solving and linear-algebra accuracy remain independent obligations.

Read-only replay of the six original studies found:

- 36 complete correlation selections produced 108 momentum values, all accepted
  by the existing checks. Another 28 selections lacked the complete requested
  moment set; these are missing measurements, not precision refusals.
- The honeycomb HCB fixed-particle ED spans at shapes 4x2 and 4x3 give connected
  zero-momentum structure factors `2.18e-16` and `-4.70e-16`. The existing
  allowances, `3.55e-13` and `5.33e-13`, already retain these numerical zeros.
  This is a physical conservation check, not a reason to tighten a threshold.
- Eighteen retained Hu-model ED MES measurements contain 371 evaluated direct
  purity checks. The largest relative discrepancy upper estimate is `2.27e-14`.
  Reapplying the proposed relative-purity rule to those retained values rejects
  no previously accepted minimum, and the changed orthogonality label rejects
  no recorded basis. This checks existing endpoints, not every new search.
- A new bounded native test uses the actual retained honeycomb HCB 4x4 DMRG
  candidates, both with maximum bond 128. Base and current MES searches on the
  same physical half-system cut each return one finite-overlap basis and the
  same two Renyi-2 minima (`1.66587513`, `2.12838811`). The Gram defect is
  `0.01377646` and remains visible; it is not forced below an arithmetic
  orthogonality threshold. Direct-versus-cached relative purity differences
  are at most `3.04e-15`. These are actual variational input states, not a
  newly certified complete ground span or a new phase conclusion. No ED/DMRG
  solve, additional size or copied state archive was needed.

The earlier changes still need an explicit reverse audit. In particular,
replacing `32*optimizer_tolerance` by fixed relative-purity and Gram-label
criteria changes effective requirements, sometimes making them stricter; it
must not be described as mere renaming. The tested physical inputs show no
lost result, but do not establish a universal numerical requirement. Inspect
ill-conditioned physical candidate spans and the consumers of unresolved or
finite-overlap results before further modification. Existing public MES
consumers accept both finite-overlap and numerically orthogonal bases.

The reverse audit separates agreed-but-unimplemented Hamiltonian arithmetic
changes, unchanged ED/DMRG solve and low-window checks, removed entropy
continuity bounds, implemented MES/overlap changes, pending S/T resolution
semantics, empirical comparisons and retained readers. Reuse actual physical
evidence and supplement it with focused contractions where needed. No source
diff or test count alone closes that audit, and no blanket precision tightening
is part of its acceptance criterion.

The first end-to-end change review records these separate dispositions:

| Stage | Change and observed consequence | Disposition |
| --- | --- | --- |
| Hamiltonian arithmetic and Hermiticity | The discussed construction-tolerance revision has not been implemented in this increment. Existing exact-real and conversion checks survive. | Do not report a discussion as a qualified implementation. |
| ED/DMRG solving and low-energy windows | No solver, residual, truncation, energy or gap threshold changed in these local precision edits. The six studies retain 68 computed ED and 14 variational DMRG runs. Their largest recorded ED Gram defect is `4.91e-13`; native canonical defects are at most `2.00e-14`. | These are original source-quality observations, not a new lowest-k or ground-state proof. Preserve state accuracy. |
| Entropy/TEE | The continuity-bound requirement and its downstream comparison fields were removed as agreed. The studies retain 24 TEE measurements with 52 finite state values. | No tighter physical matching criterion was introduced. Finite values still need state/region/size interpretation. |
| MES direct evaluation | Absolute `32*tolerance` became fixed relative `1e-8`; the effective requirement depends on both optimizer tolerance and purity. | This is a real change of acceptance, not only separation of names. Retained ED endpoints and the actual DMRG control show no loss; broader physical conditioning remains to be qualified. |
| MES basis orthogonality | `32*tolerance` became a fixed `1e-8` diagnostic. Raw nonorthogonal bases survive, and public consumers explicitly accept `finite_overlap_bases_found`. | Do not turn this numerical label into a required physical orthogonality gate. The real DMRG Gram defect `0.01377646` remains usable input. |
| MES curvature/rank | An analytic Hessian replaces a biased finite-difference estimate; numerical rank no longer depends on optimizer stopping. | The real DMRG base/current search returns the same minima. Shallow physical manifolds and direction uncertainty remain a dedicated qualification obligation. |
| S/T projection and interpretation | The physical-operation and projection defaults were not tightened in this increment. The pending distinction between detected leakage and unresolved arithmetic has not been implemented. | Preserve finite matrices and reopen this issue using actual physical actions; do not tighten the default to seek ideal modular values. |
| Cross-measurement, size and theory comparisons | The real HCB same-frame false refusal is corrected. Empirical comparison goals remain supplied by the research request; missing/ambiguous correspondence cannot claim agreement. | Keep the physically reproduced fix. Do not convert numerical comparison tolerance into TQFT validity. |
| Retained reading and auxiliary analyses | Readers preserve old evidence while ignoring retired allowance metadata. Auxiliary threshold changes were withdrawn. | Recovery and consistency do not add new physical requirements. |

This identifies the effective tightenings in the preceding edits and their
observed consequences. It does not assert that every pre-existing tolerance
has universal physical qualification, or that the remaining S/T and MES
conditioning obligations have been completed.

Compact probes and the unadopted source patch are retained in
`WORK/numerical-measurement-precision-audit-58x9t2ji`; original scientific owners
are unchanged. Native input states were loaded in memory and not copied to a
new archive. All computations launched for this follow-up have completed.

## Further physical qualification and open decisions

The S/T precision distinction is now tracked independently in
[#122](https://github.com/TanTsiChen/autoTQFT/issues/122). Actual retained
honeycomb HCB 4x4 native candidates, both at maximum bond 128, reproduce the
false failure for identity and global particle-number rotation. Gram
preservation errors are below `1.5e-15`; the roughly `5.33e-7` leakage upper
estimate reflects subtraction resolution. A local particle rotation on the
same candidates has leakage `0.22369`, providing a physical negative control.
These operations test projection arithmetic, not a modular interpretation of
particle rotation or ground-manifold completeness.

The local correction uses the existing squared-leakage allowance to distinguish
resolved preservation, detected failure and `unresolved_projection_precision`.
It retains the upper and central estimates, adds the floating lower estimate,
and preserves the matrices. The physical gate, ED/MPS projection defaults and
state-solving accuracy are unchanged. A raw modular decomposition remains
available with its original qualification; unresolved projection precision is
not automatically promoted to a qualified candidate. The public worker's
native measurements now reopen with the correct statuses. The documentation
also clarifies that unit-modulus relative twists are constructed and the
generator-product residual duplicates S-unitarity, rather than providing an
independent physical T check.

This unit passes 209 kernel/native/handoff tests and 157 public numerical/MPS
consumer tests. Native Hu-model actions were contracted again after the change;
real leakage remains failed and unresolved subtraction precision is labelled
accurately. Ordinary development checks still stop at the pre-existing missing
`Higham_floating_summation@1993` registry entry in unchanged
`translation_sectors.py`; this is not a complete gate pass. No new long E2E
was needed and no state archives were copied.

Further MES controls use actual retained Hu states:

- Toric-code local disk entanglement has no isolated MES and both base and
  current searches correctly retain no isolated basis. Its winding cut yields
  the same four minima and a complete basis on both implementations.
- The interacting HCB candidate span retains the same two minima under a
  mildly nonorthogonal change of input coordinates. Neither the new purity
  comparison nor the Gram label removes its finite-overlap MES basis.
- A deliberately ill-conditioned reparametrization of that *same* physical
  MPS span reveals a cache-construction limitation in both implementations.
  At input Gram condition `4.00e4`, the cached lowest entropy differs from the
  direct native result by `5.16e-8`; at `4.00e6` the difference is `6.75e-4`.
  The gradient check remains unresolved and only the higher-entropy minimum
  is accepted. The source states did not change physical span, and direct
  contractions remain much more accurate. This adversarial representation
  was not the original E2E input and does not explain all its unresolved
  outcomes.

The cache issue is recorded in
[#123](https://github.com/TanTsiChen/autoTQFT/issues/123). It requires stable
working coordinates/contractions with a measured time and memory tradeoff,
not an arbitrary loosening or tightening of a physical parameter. It is not
fixed in the projection increment. The tests do not establish universal optimal
values for MES purity consistency, ray matching, gradient or shallow-direction
precision.

Confirmed issues are linked from the umbrella
[#117](https://github.com/TanTsiChen/autoTQFT/issues/117): comparison roundoff
[#114](https://github.com/TanTsiChen/autoTQFT/issues/114), projection resolution
#122 and MPS cache stability #123. DMRG refinement and physical stopping remain
in [#118](https://github.com/TanTsiChen/autoTQFT/issues/118). The agreed
Hamiltonian arithmetic/Hermiticity changes still need implementation and
qualification. Empirical measurement, finite-size and target-comparison
precision remains a scientific choice justified by actual evidence, not a new
universal numerical gate. The full precision audit remains open.

Scripts, compact results, logs and recoverable local source are retained in
`WORK/numerical-measurement-precision-audit-58x9t2ji`. Original state owners are
unchanged. Temporary public-worker studies are cleaned on exit. The changes
are local; issue publication is not code publication or release acceptance.

## Precision responsibilities and agent controls

This follow-up audits active numerical producers, measurements, saved-result
consumers and the numerical-role instructions together. The earlier 604-match
inventory includes repeated uses and historical qualification helpers; it is
not a count of independent checks or proof that every value has been physically
qualified. The table records responsibility and current consequences. It is
review evidence, not a proposed runtime tolerance registry.

| Operation and current controls | Responsibility and consequence | Disposition |
| --- | --- | --- |
| Hamiltonian arithmetic and Hermiticity | Double precision, exact local algebra and conversion checks establish the represented operator before solving. A weak local imaginary term must not disappear under a large unrelated global norm. | Implement and physically qualify the previously discussed cheap realness/construction checks; the agreed construction scale `1e-10` is not yet installed. Do not reuse a physical comparison goal here. |
| ED returned eigenpairs and complete references | `quality_tolerance`, normally `1e-8` unless the study specifies stricter accuracy, controls residual/orthogonality checks. Residual scaling and Gram norms differ and are retained. The public refinement override cannot relax the study's baseline. | Preserve solve accuracy and small complete-spectrum references. A converged pair does not alone certify the lowest-k spectrum or multiplicities. |
| Spectral coverage, window and prefix accuracy | `subspace_tolerance` normally `1e-5` concerns numerical accuracy of a separated prefix. `ratio_limit` / `multiplet_ratio_max`, normally `0.1`, propose spectral candidates; they do not define physical degeneracy. Count/residual rounding is not finite-size physics. | Keep all retained prefixes, gaps and coverage scopes. Do not collapse these separate quantities into a single `tolerance` or a phase gate. |
| Sector union and finite-size assessment | Numerical sector coverage and ordering remain separate from candidate q. Fits use explicit models, ranges and assumptions, normally at least four points; a failed or unsupported fit does not erase individual gaps. | Competing q, geometry, filling and fit sensitivity belong to the scientific analysis. No universal finite-size acceptance tolerance is justified by this review. |
| Native DMRG convergence | In the qualified TeNPy backend, `max_E_err=1e-8` and `max_S_err=1e-5` are native sweep stopping defaults, not errors of the physical state or a selected region's entropy. Krylov `E_tol` and `P_tol` have distinct native meanings. | Preserve native option namespaces and algorithmic adaptation. Refine the state from actual energy, residual/variance, truncation and intended-observable evidence under #118. No automatic rule that every unknown requires tighter tolerances. |
| State preparation, canonical form and parity | Normalization/canonical preparation establish a valid representation; numerical defaults in native measurement paths are typically `1e-8`. Specific fermionic entropy routes also require resolved total parity. | Keep these checks and the already accepted preparation behavior. Canonicality does not prove a ground state; a parity-mixed pure state is not a mixed density matrix, and the restriction does not apply automatically to all other charges. |
| Entropies and TEE | Schmidt/entropy arithmetic measures the supplied states. Finite KP/LW combinations retain geometry and scale assumptions. | The agreed continuity-allowance mechanism and stale agent instructions about its propagation have been removed locally. Use actual state/region/size refinement; no positive-gamma or target-agreement gate is added. |
| MES search | `mes_options.tolerance`, default `1e-8`, is optimizer stopping/stationarity precision. Direct purity consistency, isolated directions, numerical independence and duplicate-ray detection are different checks. | Current local separation is qualified on actual ED and MPS controls, with no universal optimality claim. Keep #123 cache-conditioning work separate. Tighter optimization cannot repair a wrong cached objective. |
| Independent physical overlap/Gram comparisons | Physical contraction consistency has a local `1e-10` scale plus the applicable dimension/coordinate allowance. This is distinct from a finite overlap of different MES minima. | #114's actual same-frame refusal is corrected locally. Preserve real inconsistency and ambiguous correspondence; never orthogonalize reported minima to make them look ideal. |
| Saved MES overlaps and S extraction | `measure(kind="modular_s").tolerance`, default `1e-7`, currently reaches original metric validity/rank, normalized/common-span checks, phase anchors, inversion and finite modular diagnostics. | Confirmed mixed responsibility, now #124. Separate numerical input validity from finite-data assessment and clarify names. Do not choose new physical thresholds merely to simplify the interface. |
| Physical operations and projected S/T candidates | Physical unitary gates use `1e-9`; projection defaults are ED `1e-7`, MPS `1e-6`. Raw overlaps, Gram defects and leakage are retained. Candidate decomposition additionally uses phase/anchor and modular checks. | Keep the present defaults pending qualification. #122 locally distinguishes unresolved subtraction precision from detected failure. Product/phase identities are not independent evidence of T. Inspect the remaining coupled checks while fixing #124. |
| Measurement refinement and size comparisons | Optional `compare_measurements.tolerance` reports empirical spread or matrix-entry discrepancy, depending on quantity. Native `energy_tolerance` and `observable_tolerance` report selected pairwise agreement. | Preserve measured differences and correspondence, including when the requested agreement is not met. These controls neither loosen state accuracy nor certify convergence/phase identity. |
| S-derived dimensions and theory comparison | An optional S-entry error assumption is an explicit perturbation input; it is not inferred from a solver tolerance. Target comparison uses maximum absolute complex-entry discrepancy; normalized twist differences are chord distances. | Preserve ambiguity, assumptions and complex finite values. Comparison tolerance is not a measurement error bound, and matching a target is not the numerical agent's input or objective. |
| Auxiliary correlation, structure factor, transport and Chern | Moment reality/positivity, link rank and branch resolution have separate numerical meanings. Some transport/Chern helpers also reuse a generic tolerance. | Current actual correlation controls pass. The proposed auxiliary tightening remains withdrawn. Shared names alone do not prove another scientific failure; qualify a concrete affected physical route before changing it. These tools do not expand the release's topological-data scope. |
| Reopening and scientific delivery | Byte bindings and recomputation consistency protect existing evidence. Original numerical status, source precision and limitations survive interpretation. | Do not use a looser physical criterion to accept changed evidence. Existing interpretation already permits justified finite estimates with their source status; it is not a universal all-checks-pass gate. |

The useful boundary is between computational validity/accuracy and scientific
interpretation of the retained data. Measurement resolution connects them but
does not require another management subsystem. Failed arithmetic, missing
states and actual inconsistent evidence require a correction or another
qualified route. A finite physical deviation or an unresolved numerical upper
estimate must instead be described at its actual scope. Neither “everything
passed” nor “anything can be overridden” is a suitable default.

### New physical-input qualification

`precision_boundary_audit.py` replays all 68 computed ED spectra in the six
studies using screening ratios `0.01`, `0.1` and `0.3`. Every original spectrum,
prefix splitting and exterior-gap assessment is retained; no GSD is selected
automatically. Candidate lists happen to be unchanged for these inputs. This
does not establish universal ratio insensitivity.

A separate temporary public ED study measures a q=3 prefix inside the fourfold
toric multiplet. The spectrum correctly does not propose q=3 as an isolated
candidate; entanglement measurement nevertheless computes and reopens while
preserving its zero lower gap and unsupported-prefix diagnostic. This is a
control of measurement availability, not a claim that the cut multiplet is a
physical ground manifold. The existing interface therefore need not be
redesigned to allow every such retained-state observation.

The naming concern also has a concrete implementation consequence, recorded in
[#124](https://github.com/TanTsiChen/autoTQFT/issues/124). The same physical HCB
MES columns, reexpressed in normalized nonorthogonal candidate coordinates with
Gram condition about `4.00e4`, yield the same raw overlap to `7.73e-13` at
requested tolerances `1e-7` and `1e-3`. Increasing the tolerance to `1e-2`
instead refuses the source as linearly dependent because the same value enters
the Gram-rank check squared. A well-conditioned representation succeeds at all
four tested tolerances. This tests the algebra used by the public saved-MES
consumer; the repeated basis is not an independent two-cut S determination,
and this reparametrization was not the original E2E input. It demonstrates
mixed responsibility without attributing the original research outcome to it.

The trajectory inventory also retains all 15 planned native DMRG experiments
(14 returned variational states) and explicit measurement options. Agents
frequently requested MES optimizer precision `1e-9` to `1e-12`, tighter than
the current default, and explicitly adjusted native sweep/Krylov settings.
Those observations alone do not prove pointless tuning: local solver warnings,
finite-bond effects and search conditioning need different responses. The
existing native algorithm also adapts local residual criteria to truncation;
that is not the same as an agent arbitrarily reassigning parameters at each
step. Preserve the former and qualify the latter against actual diagnoses.

### Parameter exposure and naming direction

Use reliable computational defaults without requiring an agent to choose every
check. The agent should control the scientific question, sizes/geometries,
sectors, state count and justified refinement effort; it may override an
appropriate solver/search setting when retained evidence identifies a need.
Use existing request reasons and later comparisons to explain that change.
There is no new permission stage, tolerance scheduler, per-step parameter
manager or model-specific instruction.

Names should follow responsibility, not share a universal meaning merely
because their values are small. Public ambiguous fields should distinguish
optimizer stopping, projection accuracy and empirical comparison discrepancy;
existing explicit names such as `quality_tolerance`, `energy_tolerance` and
`observable_tolerance` need precise descriptions rather than gratuitous
renaming. Keep standard-library names inside `lanczos_params` and
`trunc_params`. A private helper's `tolerance` is acceptable when it has one
clear function. Do not add a separate exposed knob for every internal numeric
check.

For #124, first separate the mixed responsibilities, then make the public
parameter describe the one remaining adjustable purpose. Document the quantity,
absolute/relative norm and failure/diagnostic effect at the existing tool
boundary. Preserve historical requests and evidence on read; avoid two active
synonyms or a global alias framework. This audit has not renamed the public
API or changed its defaults.

The numerical-role instruction already explains several native criteria and
finite-estimate routes. The follow-up adds a short default-first,
evidence-driven clarification, removes stale TEE-allowance prose and describes
the meanings of the existing public accuracy/comparison fields. It also
distinguishes an unresolved MES stationary point from a flat direction or an
inconsistent cached objective; tighter optimizer stopping does not repair all
three. This does not add per-model tolerances, change defaults or rename APIs.
The shared modular-S field explicitly retains its current mixed meaning until
#124 is implemented, rather than claiming a separation that does not yet exist.
A focused agent test should pose an ordinary retained-state
scientific question, without telling it which knob to turn or the expected
TQFT. Evaluate whether it diagnoses the limiting source/search/measurement
error, uses a useful follow-up and preserves the original evidence. No long
E2E is needed to reproduce the present parameter coupling; autonomous
composition remains a later release qualification.

These conclusions justify separating the identified responsibilities, not
tightening all remaining checks. Construction arithmetic and #123/#124 still
need implementation and physical qualification; #114/#122 and the TEE removal
are local corrections. The precision audit and six-model release are not
complete.

### Downstream and larger-MPS qualification, 2026-10-01

The remaining consumer review traced saved MES and physical-action data through
interpretation, cross-measurement comparison, target comparison and reopening.
Ten actual retained generator measurements expose 33 extractable vacuum
branches: 16 carry `computed_conditional`, and 17 carry
`finite_overlap_estimate`. Every branch retains its original complex S,
relative twists where present and source status through
`interpreted_modular_data`. This exercises the selector, not the scientific
correctness of selecting every vacuum. The two Ising controls have no such
measurements and are not made to acquire them.

Reevaluating generator diagnostics on the same retained projections at
`1e-8`, `1e-6`, `0.01` and `0.05` does not change the extracted matrices or
discard branches for these inputs. Their finite deviations can reach the
analysis without changing solver accuracy or being forced into an ideal
modular matrix. These controls do not prove that every interpretation chosen
by a future agent will be justified.

A larger native contraction control reuses the original honeycomb fermion
4x6, 48-site, maximum-bond-512 MPS. Its archive is 66,590,808 bytes, and the
canonical defect before and after the test is `1.28e-14`. Five chain-prefix
entropies compute with the current `1e-8` measurement default. Physical-action
controls give:

| Action on that retained variational state | Retained evidence | Consequence |
| --- | --- | --- |
| Identity | Central leakage zero; upper estimate `2.38e-7`; unitarity defect `1.20e-14` | Default `1e-6` is resolved. A requested `1e-8` is correctly `unresolved_projection_precision`, not detected leakage. |
| Local particle-number phase of 0.37 radians | Leakage `0.13444`; lower and upper differ by about `4.21e-13` | Real failure of invariance of this one-state span remains detected at every tested threshold up to `0.05`. |

These are checks of physical contractions and their numerical interpretation;
the single variational state is not certified as a complete ground manifold,
and the phase operation is not identified with a modular generator. The
control loaded the original MPS once, created no full ket or state archive,
and changed neither the original state nor its recorded evidence. The load,
five-prefix measurement, identity and local-phase measurements took about
1.1, 1.1, 2.9 and 2.0 seconds respectively. Larger retained states therefore
provide inexpensive focused tests without restarting a long model study.

Thirty-four targeted kernel/native/public-consumer tests pass after the
description and instruction updates. They include genuine invalid-gate,
dependent-frame, leakage, finite-overlap, interpretation, target-comparison
and reopen controls. Source lifecycle and scoped privacy checks pass. The
ordinary development gate again stops at the unchanged unknown
`Higham_floating_summation@1993` reference in `translation_sectors.py`; a full
gate pass is not claimed. The
new instruction wording has not yet received a fresh scientific-agent
behavioral qualification; passing deterministic consumers is not that test.

This completes the present producer-to-consumer boundary review and its
selected physical controls. The outcome is a concrete correction list, not
closed implementation or universal threshold calibration:

1. Qualify and implement the already discussed Hamiltonian construction and
   realness boundary, independently of solver and physical comparison goals.
2. Correct #123's MES cache computation; a stricter or looser optimizer goal
   is not a substitute for evaluating the same physical objective accurately.
3. Separate #124's source-metric/frame validity from finite-data assessment,
   including the actual downstream callers. Then give each exposed parameter
   its unambiguous purpose; keep normal numeric internals and native adaptive
   rules with their existing owners.
4. Qualify agent decisions on ordinary retained-state questions, covering
   source-state error, search error, finite physical deviation and unresolved
   arithmetic. Judge the reason for its refinement or stopping, not whether
   it picked a prescribed tolerance or produced the expected TQFT.

No new numerical threshold was changed in this audit unit. The report does not
turn the unimplemented items into resolved issues or authorize a broader
numerical-management system. Compact scripts and results are
`precision_pipeline_audit.py`, `precision-pipeline-audit.json` and
`precision-boundary-consumer-tests.log` in the existing audit work directory.

## Independent precision issues, 2026-10-01

The remote issue inventory was checked against main `da53ed00`, including
closed issues to avoid duplicate reopenings. The affected computational
functions still match the pre-correction implementation. The historical audit
[#117](https://github.com/TanTsiChen/autoTQFT/issues/117) is superseded by the
independent items below; closing that umbrella means decomposition, not a
completed precision repair or release qualification.

| Issue | Independent responsibility | Evidence and current disposition |
| --- | --- | --- |
| [#114](https://github.com/TanTsiChen/autoTQFT/issues/114) | Compare independently contracted physical frames | Reproduced HCB false refusal; local correction, unpublished |
| [#122](https://github.com/TanTsiChen/autoTQFT/issues/122) | Distinguish unresolved projection precision from detected leakage | Reproduced native identity controls; local correction, unpublished |
| [#123](https://github.com/TanTsiChen/autoTQFT/issues/123) | Stabilize native MES purity-cache construction | Actual HCB same-span reparametrization; implementation pending |
| [#124](https://github.com/TanTsiChen/autoTQFT/issues/124) | Separate source-metric validity from finite S diagnostics | Actual HCB rays under changed candidate coordinates; implementation pending |
| [#126](https://github.com/TanTsiChen/autoTQFT/issues/126) | Keep MES candidate-state validity independent of optimizer stopping | Reproduced parity/normalization coupling; local correction, unpublished |
| [#127](https://github.com/TanTsiChen/autoTQFT/issues/127) | Separate cached/direct purity consistency from optimization | Reproduced control dependence and scale sensitivity; local correction, further qualification/delivery pending |
| [#128](https://github.com/TanTsiChen/autoTQFT/issues/128) | Resolve shallow MES curvature without fixed-step bias or a physical curvature floor | Exact physical product-ray and native controls; local correction, unpublished |
| [#129](https://github.com/TanTsiChen/autoTQFT/issues/129) | Keep MES basis rank and overlap labels independent of optimization | Reproduced unchanged-endpoint classification changes; local correction, unpublished |
| [#130](https://github.com/TanTsiChen/autoTQFT/issues/130) | Remove supplied trace-distance allowances from TEE interpretation | Agreed design correction, not an entropy-theorem error; local removal, unpublished |
| [#131](https://github.com/TanTsiChen/autoTQFT/issues/131) | Qualify inexpensive numerical realness selection at construction | Agreed design change; precise criterion and implementation pending |
| [#132](https://github.com/TanTsiChen/autoTQFT/issues/132) | Separate construction Hermiticity from solve/physical tolerances | Agreed absolute construction scale; convention and implementation pending |

Thus eight reproduced computational or qualification defects and three agreed
design changes have individual owners. The latter are not recast as observed
wrong eigenvalues. No independently tracked correction is closed merely
because its local tests pass. Existing matching issues were updated; none
needed replacement or reopening. Agent judgment and interface qualification
remain separately open in #118 and #119. The operational issues #115/#116
retain their original scopes.

Ten selected native/ED MES tests passed again in 0.826 seconds during this
decomposition. These verify local controls, not integration on remote main.
There was no new long E2E, state solve, tolerance change or scientific-state
copy. Existing withdrawn auxiliary tightening stays withdrawn; no universal
gap, physical modular-data or observable-accuracy gate is added. The earlier
full-gate reference-registry failure is not reclassified as a pass.

Issue drafts, published URLs, remote readback and the selected test log are
retained with the existing precision-audit work unit. Local source and
scientific archives keep their existing owners. The issue bodies contain
portable source/evidence references, without machine-local account settings.

## Non-precision trajectory review, 2026-10-01

This review reread fifteen retained initial/continuation session trajectories
across the six cases, including compressed interrupted-session records, public
tool arguments/results and final analyses. It inspects public decisions and
their outcomes, not just the existing issue summaries. It makes no new state
solve, changes no scientific artifact, and is not another autonomous E2E.

### Execution and continuation

- **Persistent waiting, #110.** Fermion `case-004/run-002` reviews at session
  sequences 16764, 18431 and 19191 observe the same unstarted variance request
  after approximately 46.6 minutes, 1.93 hours and 3.94 hours. The agent was
  awakened, inspected real evidence and performed useful independent
  correlations. The defect is not absent monitoring: after that work it kept
  increasing the next review interval without an effective resolution of the
  admission obstacle. The already documented actual contraction completed in
  about 221 seconds with a sampled process-tree peak of 21.45 GB. A generic
  deferral instruction alone cannot fix an estimator/admission rule that holds
  a physically feasible, scientifically useful task.
- **Stale authorization, #115.** Final HCB, checkerboard and fermion analyses
  explicitly follow the registered 32 GB description despite observing a
  40 GB execution pool. The updated operator authorization did not reach them
  through the supported operational input. Following an explicit older limit
  is understandable; higher observed capacity alone is not authority to ignore
  it. Historical scientific inputs and current execution authorization need
  different ownership through the existing continuation path.
- **Receiving status matters.** PR #108 (omitted preview ceilings) and #109
  (memory estimation) are merged. Issue #107's older body incorrectly described
  #108 as unmerged; the issue publication follow-up below corrects that status
  and closes the delivered preview-ceiling defect. Neither merge by itself
  establishes #110/#115's complete behavioral acceptance.
- **Inference interruptions are distinct.** Retained HCB trajectories include
  a usage-limit termination and a transport failure; checkerboard includes a
  provider access-verification failure, and fermion includes a usage-limit
  termination. These required continuations. They do not establish a numerical
  solver failure. Existing final evidence shows continuation and collection,
  but does not by itself qualify automatic recovery for every interruption.
  A session without a terminal event is not assigned a guessed failure cause.

### Research choices and interfaces

- **Missed retained-state route, #116.** Checkerboard completes the 4x5
  momentum-sector study and useful local/density/KP measurements, yet stops
  without assessing complementary MES cuts on that saved four-state span.
  Its stopping discussion instead emphasizes the prohibitive next square
  system. Existing public estimates for the two cuts are about 2.40/2.42 GB
  and reuse the archived states. This establishes an unassessed supported
  route, not a guarantee of an accurate S or a reason to force T extraction.
- **Repeated interface mistakes, #119.** The original calls reproduce guessed
  JSON members, text reads of unavailable resources, log-cursor misuse,
  incompatible ED/MPS selectors, unsupported persistent-estimator operations,
  malformed charge descriptions, inconsistent low-window counts, warm-start
  versus new-seed conflicts and resubmission after dispatch. Most recovered.
  The valid refusal of an invalid request is not a scientific corruption bug;
  repetition across roles warrants better discoverability and focused general
  agent qualification. Fermion stop/control requests also hit the previously
  identified review-field restriction, distinct from physical nonconvergence.
- **DMRG research capability, #118.** The difficult fermion trajectory does
  not simply choose parameters blindly. It calibrates against 3x3 ED, warm
  starts refinements, investigates local Krylov limits, compares independent
  basins and checks physical observables. The larger states still do not
  establish the required accuracy/manifold. Similar final energies do not
  remove the observed bond dependence and variances. Its unresolved conclusion
  is scientifically defensible; improving the information gained per chosen
  calculation remains a capability task, not proof of a defective default
  DMRG solver or a reason to weaken state accuracy.

### Clarification: unselected S/T is not necessarily missing delivery

The actual HCB `measurements/m0047.json` contains two finite modular branches.
The unchanged main-branch `interpreted_modular_data` consumer accepts one
selected branch and rejects selecting both under the same measurement. Its
documented purpose is a physically selected vacuum interpretation; the role
guide explicitly leaves unresolved choices unselected. HCB's omission of that
field therefore cannot simply be counted as agent failure to fill it.

A second read-only probe passed the original measurement directly to the
existing modular comparison consumer with no correspondence selected. Both
branches, their S/relative twists and original statuses survived. The result
correctly remained correspondence-unresolved. The evaluator-only comparison
fixture was not supplied to any numerical agent and did not establish a target
match. No new alternative-branch schema or forced vacuum choice is justified
by this observation. Use the existing raw-measurement route and keep selected
physical interpretation distinct from retained possibilities.

### Successful behavior and remaining release limits

This campaign does include small ED before the larger MPS studies, cross-size
analysis, actual entropy measurements for the non-exact Hu cases, warm starts,
and meaningful periodic job reviews. Toric corrected a winding-contaminated
entropy construction and produced a supported fixed-point assessment. The two
Ising controls appropriately stopped after conventional-order or paramagnetic
screening. These are successes, not absent TEE/S/T bugs. Checkerboard's C4
action alone not supplying T is an operation limitation, not a demand for a
stronger tolerance or a fabricated modular generator.

All six final analyses and job collections exist, but the campaign spans
different frozen sources and explicit recovery interventions. It cannot be
relabeled as six new autonomous successes on the final common head. The
remaining method/tool and research-decision units need focused physical and
general-role tests before a clean integrated release campaign. Long E2E
duration must not serialize unrelated development behind an unresolved model.

Compact read-only evidence is retained as
`review_nonprecision_trajectory.py`,
`final-review-20260930/nonprecision-trajectory-audit.json` and
`final-review-20260930/conditional-delivery-audit.json` under the existing
six-model campaign owner. The original traces and scientific states are not
copied or mutated. The read-only audit changes no scientific code or threshold
and makes no release claim; the subsequent issue publication is recorded below.

### Non-precision issue publication, 2026-10-01

The remote issue inventory and checked main `da53ed00` were reconciled before
publication. Existing owners #110, #115, #116, #118 and #119 retain their scopes
and receive the trajectory evidence or clarified acceptance. In particular,
#116 now explicitly distinguishes unresolved raw modular branches from an
optional selected physical interpretation; no missing-S/T defect is claimed.

Four independent obligations are newly tracked:

| Issue | Scope | Current status |
| --- | --- | --- |
| [#133](https://github.com/TanTsiChen/autoTQFT/issues/133) | Restored inspection omits retained execution costs | Reproduced interface defect; local correction in `1cc302c2`, not received in checked main. |
| [#134](https://github.com/TanTsiChen/autoTQFT/issues/134) | Stop/cancel rejects explanatory notes as though they scheduled a review | Reproduced interface defect; local correction in `1cc302c2`, not received in checked main. |
| [#135](https://github.com/TanTsiChen/autoTQFT/issues/135) | Recovery across inference-interruption boundaries | Capability/qualification task; existing pending-job retry and real Worker/C controls are acknowledged, not replaced by a new supervisor. |
| [#136](https://github.com/TanTsiChen/autoTQFT/issues/136) | Focused development and clean-head autonomous release acceptance | Test/acceptance task; continued historical studies do not become fresh six-case release evidence. |

Issue #107 is closed for the correction delivered in PR #108. Its separate
persistent-waiting and current-authorization obligations remain open as #110
and #115. Provider outages and a scientifically justified unresolved fermion
result are not labeled numerical solver defects. Publishing these issues
does not publish local code or close the numerical release.

Drafts, before/after remote records and publication URLs are retained under
`final-review-20260930/nonprecision-issues-20261001` in the existing campaign
owner. The publication reuses the retained audit, copies no scientific states,
and starts no new E2E. Portable issue text passes the privacy scan; scientific
tests are those explicitly recorded for each original finding and correction.

## Next work and release boundary

1. Review and publish the locally qualified HCB comparison and projection
   corrections, keeping their scope separate from the open MES cache,
   mixed-tolerance and construction-arithmetic work. Complete those focused correctness units
   before claiming a closed precision audit; preserve solver and state quality.
2. Correct delivery of current operational resource authorization through the
   existing continuation interface. Keep past research inputs immutable.
3. Use retained-state focused studies to test general route selection and
   finite interpretation, including checkerboard complementary cuts and HCB
   refinement delivery. Do not feed benchmark identities or target matrices
   to the agent. These are capability tests, not developer-led model research.
4. Evaluate physical precision goals separately from state solving. Accept
   supported finite conclusions, preserve genuine uncertainty, and stop when
   further effort has insufficient information value. Do not force every
   model to ideal numbers or withhold a useful conclusion merely for lack of
   thermodynamic proof.
5. Run the qualified clean-head autonomous release campaign only after these
   focused defects are addressed. Continue independent development during any
   long run. The current continued campaign cannot retroactively satisfy that
   release condition.

Original states and C outputs retain their original owners. New scripts,
logs, inventories and probe results are under
`WORK/numerical-six-model-xvwm3d2m/final-review-20260930` and adjacent
`review_*.py` audit scripts. They reuse the campaign's qualified source and
environment. No extra scientific-state archive is retained. This report and
the audit outputs do not rewrite the six original scientific conclusions.
