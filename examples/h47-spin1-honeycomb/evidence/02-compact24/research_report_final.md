# Unchanged honeycomb Hamiltonian under genuine circumference growth

## Final scoped assessment

**The correlated, field-selected quarter-filled two-level regime survives the controlled increase of shortest circumference from 5.196 to 6 on a new 24-site torus.** Fresh charge-sector spectra and a source-qualified bound resolve the unrestricted charge numerically. Isolation and coherent bond/current indistinguishability survive, and checked cut-dependent entanglement/interference remains compatible with a two-sector Abelian intrinsic-order interpretation. This is positive finite-system evidence, not proof of a thermodynamic phase or a unique anyon theory.

**The further 32-site, circumference-6.928 test is suggestive but incomplete.** Its lowest prepared state is quarter-filled and nearly uniform, with substantially reduced variance after MPS refinement. However, its unrestricted ground charge and neutral manifold rank remain unresolved. No positive evidence for an ordinary competing ground-state phase follows from those missing results.

This report closes the present role. `compact12_results.md` supplies the detailed companion assessment; all numerical arrays remain at their original paths. [1–9]

## 1. Unchanged physical definition and controlled geometry

Every site retains the full ordinary, ungraded C3, with n=diag(0,1,2), D=diag(0,0,1), and B=|0><1|+|1><2|=S−/sqrt(2). Both lowering amplitudes remain one. Couplings and field remain t1=1, t2=3/5, t3=−29/50, phi=2π/5, h=23/10 and U=V=0. All energies include hN in the supplied convention, with vacuum energy zero. Physical conditions remain `charges: []`; computational charge sectors do not impose a physical filling. No local-state, band or hard-core projection was introduced. [1]

Lengths use nearest-neighbor distance one. Periods are expressed in the supplied primitive-cell coordinates.

| Geometry | Sites | Periods | Shortest circumference | Charge information |
|---|---:|---|---:|---|
| Reused 3×2 | 12 | (3,0),(0,2) | 3.464102 | selected N=3, density 1/4 |
| Reused 3×3 | 18 | (3,0),(0,3) | 5.196152 | selected N=4, density 2/9 |
| Reused 4×3 | 24 | (4,0),(0,3) | 5.196152 | selected N=6, density 1/4 |
| **New compact 12-cell torus** | **24** | **(2,2),(−2,4)** | **6** | **selected N=6, density 1/4** |
| **New 4×4** | **32** | **(4,0),(0,4)** | **6.928203** | **lowest prepared N=8; selection unresolved** |

The compact torus increases circumference by 15.47% relative to 4×3 at **fixed area**, not by area scaling. The 4×4 then increases circumference by another 15.47% and area by one third. Quarter filling is commensurate on 12, 24 and 32 sites, but not on 18 sites. The reused 3×3 doublet/nine-level structure at density 2/9 is therefore not an interchangeable quarter-filled vacuum-space test. [2–4,7]

The compact quotient is represented exactly by a three-cell supercell with columns (1,1),(−1,2), six sites per supercell and shape (2,2). All 144 forward hopping occurrences and one adjoint each were retained, without minimum-image replacement or deduplication. Literal/native N=1 action differed by 1.33×10⁻¹⁵; sampled N=2,4 matrix-free/native actions agreed within 1.61×10⁻¹⁵. The 4×4 source changes **only** the original instance shape, verified by exact JSON comparison. Its literal/native N=1 agreement was 1.54×10⁻¹⁵. [3,7]

Completed prior reports, state-derived measurements and the qualified charge bound were reused rather than replayed. Prior state arrays remained read-only; no new old-geometry solve or redundant measurement was required. Earlier parameter/boundary controls were not extended. The original model SHA256 is `059ca448290a52e5eca058f5d6e93a3dd030fef1ea1a657d99057a9fb155c8a5`. Original text bindings and new measurement hashes are retained. [1,2,8]

## 2. Compact torus: unrestricted charge and an emerging two-level space

Let f_N be the minimum of the hopping Hamiltonian K at charge N, so E_N=f_N+2.3N. Fresh calculations covered all four supercell momentum blocks at N=2,…,7, with N=0 and the coefficient spectrum supplying the smaller sectors. Four low pairs per block were requested through N=6, and a minimum at N=7. The N=6 support has 412,896 configurations. Native SLEPc GD used an absolute residual target 10⁻⁸, with complete dense solves for small blocks. Some N=4 higher windows returned partially, but every block minimum was obtained; no complete higher N=4 spectrum is claimed. [3,4]

The reused theorem is

> f_N ≥ (N/r) min(f_r, λ(r−1)), for N≥r,

where λ is the lowest hopping-coefficient eigenvalue. It applies to the full equal-ladder problem; auxiliary singlets in its proof are not physical projections. Fresh λ=−2.4162999691064493 and f_7=−16.230679360421245, together with the exact U=V=0 antiunitary relation f_(48−N)=f_N, exclude the uncomputed charges. No numerical f_r was transferred from another geometry. A conservative 10⁻⁷ numerical allowance was used; it is **not** an interval enclosure or proof of the lowest Ritz indices. Small residuals alone do not establish those indices. [2,4]

At h=2.3 the unrestricted numerical selection is **N=6**, total Sz=−18, E0=−0.561783387719899. The closest different-charge minimum is N=5, higher by 0.068498574059218; the allowance-adjusted lower estimate is 0.068498474059218. The worst uncomputed central-charge lower estimate is −0.448043864301418 at N=24, safely above E0. [4]

A sufficient field interval is (2.2936811431, 2.3669650008). Its lower endpoint is a bound, not a measured transition. Its upper competitor is N=4, not N=5: f_5 lies 0.0015334732 above the N=4/N=6 chord. Adjacent-charge comparisons alone would miss this competition. The small even/odd effect is not evidence of pair condensation. [4]

The two lowest neutral levels both occur at supercell momentum (0,0), with residuals 8.77×10⁻⁹ and 6.07×10⁻⁹. The next neutral group comprises three nearly degenerate levels in the other three momentum blocks. Rank was not fixed before inspecting the separations:

| Quantity | Reused 4×3 | New compact torus |
|---|---:|---:|
| Two-level width | 0.001399515 | 0.002103444 |
| Neutral exterior separation, from the window top | 0.229824159 | 0.241799975 |
| Unrestricted exterior separation, from the window top | 0.061076314 | 0.066395130 |

The one-level window has only the 0.002103444 separation to its neighbor. Enlarging beyond two reaches a much broader neutral group, with different-charge states already intervening below it. The two-level window and its first neutral exterior lie below the conservative incomplete-block energy guards. This is a credible finite low-energy space, not an exact ground-state degeneracy. The splitting **increases** with the geometry change; its collapse has not been demonstrated. “Singlet/triplet” in the companion notes denotes spectral multiplicity, not SU(2) spin quantum numbers. [2,4]

## 3. Coherent local action and competing-order diagnostics

The compact-torus measurements retained full W†OW matrices, including off-diagonal entries. The scalar defect is the operator norm of W†OW−Tr(W†OW)I/2. [5]

| Maximum scalar defect | Reused 4×3 | New compact torus |
|---|---:|---:|
| Density | 0.005900 | 2.08×10⁻¹⁰ |
| Bond | 0.011705 | 0.008842 |
| Current | 0.013456 | 0.008176 |

Bond/current distinguishability decreases but remains finite. Nearly scalar density action is insufficient by itself. A one-ray scalar defect is zero by definition and is not a topological-order diagnostic.

On the lowest ray, total double occupancy is 0.01077336. The largest eigenvalues of rho_B=<B†_i B_j>, pair correlation <(B†_i)² B_j²>, and connected density covariance are 0.66608580, 0.000883684 and 0.27953668. Coherent continuity error is below 1.7×10⁻¹⁰ and the energy contraction agrees within 4×10⁻¹⁵. These finite observations reveal no conventional condensate, density-ordered or pair-ordered ground phase, but do not exclude such order in the thermodynamic limit. A uniform finite-size state can hide symmetry breaking; there is no scaling proof here. Low double occupancy was measured, not imposed. [5]

## 4. Cut-dependent entanglement and conditional interference

Rényi-2 minimization used the full complex two-dimensional span, 16 seeded starts, and literal connected winding regions. The three principal 12-site half-bands wind along (1,0), (−1,1), (0,1) in the torus-period basis. Raw nonorthogonal rays and overlaps were retained, without orthogonality constraints or unitary repair. Purity-quadratic extrema on the Bloch sphere and independent Schmidt contractions checked the optimization. The smallest positive minimum curvature was 0.79578, maximum tangent gradient 5.3×10⁻⁹, and Schmidt agreement better than 9×10⁻¹⁶. [6]

Each principal cut has minimum S2≈2.09264709, a second local minimum at 2.20906090, and maximum-minus-minimum contrast 0.74472000 nats. The minimum rays have absolute overlap 0.022021, not zero. A termination shift leaves the contrast unchanged within 4.1×10⁻⁹. A nominal width-5/12 cut selects exactly the same sites as the half-band and is **not independent evidence**. A genuinely different connected eight-site width-1/3 band instead has contrast 0.61252711 and ray overlap 0.0151085. Its corresponding rays overlap principal rays by 0.999900 and 0.999974. Ray identification is fairly stable while the contrast has real width dependence. This contrast is not independently measured topological entanglement entropy. [6]

The unflipped conditional three-cut estimate is approximately

```
S = [[ 0.692572+0.045348i,  0.707845-0.045240i],
     [ 0.710733-0.044016i, -0.707652+0.088625i]].
```

Its unitarity defect is 0.05437, **worse** than the roughly 0.02 primary value on reused 4×3. Across retained label branches, defects range 0.05436–0.13874; replacing one cut by the narrower band gives 0.04254–0.12386. Conditional nontrivial relative-spin branches are near either sign of i. Vacuum, label and attachment alternatives were retained, not selected by resemblance to a known theory. Raw dimension estimators can be complex and were not rounded into a category. These are conditional finite interference estimates, not a measured Dehn twist, full T, unique chirality, framing phase or independent TEE. [2,6]

## 5. Larger area and circumference: the 4×4 MPS continuation

The full N=8 support contains 49,721,892 configurations before translation reduction. Finite complex128, charge-conserving TeNPy 1.1.1 MPS calculations provided a useful continuation without a dense full ket. **All physical torus bonds remain periodic**, despite the finite MPS chain representation. Reproducible product seeds at N=7,8,9 used full three-state sites; initial absence of doublons is not a local-state restriction. [7]

Cold preparations reached chi=256. The two lowest prepared charge competitors continued to chi=512, and N=8 to chi=1024, reusing saved rays rather than independent starts. Requested sweep caps were 16,12,8; actual returns were 17,13,9. None met its native sweep-stability criterion. States were saved before measurements. Final canonicalization is a gauge/preparation step, not an improvement of the physical ray or a convergence certificate. [7]

| N | chi | Variational energy | Variance Re(<(H−E)²>) | Prefix-16 S2, nats |
|---:|---:|---:|---:|---:|
|7|256|−0.681024961|not measured|0.77675310|
|7|512|−0.685276576|0.003363508|0.84915239|
|8|256|−0.730100176|0.143328401|1.82976984|
|8|512|−0.750948352|0.034804202|2.03138845|
|8|1024|−0.755743850|0.003750765|2.11311519|
|9|256|−0.249113089|not measured|1.16743562|

The region is the first 16 physical sites in y,x,A/B order, a winding half-torus band. These are **single-ray entropies**, not minima over a demonstrated low-energy space.

For N=8, chi=256→512 lowers E by 0.02084818 and changes S2 by +0.20161861; chi=512→1024 lowers E by another 0.00479550 and changes S2 by +0.08172674. Absolute overlaps with preceding rays are 0.992745 and 0.991486. At chi=1024 the last sweep changes were ΔE=−1.21×10⁻⁵ and ΔS=0.001044, with maximum discarded weight 2.48×10⁻⁶. Improvement is substantial, but convergence of the ray and entropy has not been demonstrated. [7]

Variance used centered native MPO/local-product contractions: 417 terms and 3,760 contracted sites, without H|psi>, a double MPO or a full ket. Raw complex values are retained. The final N=8 variance is 0.003750765372113225−1.2924×10⁻¹⁵i, giving residual norm approximately 0.0612435. N=7 at chi=512 has residual norm 0.0579958. Those scales exceed the small-torus two-level splitting, but the smaller torus's gap must not be transferred as a bound. Variance constrains spectral weight around an expectation, not the lowest eigenvalue index or manifold coverage. [7]

### Unrestricted charge selection remains partial

The lowest prepared energy belongs to N=8. The difference from the best N=7 preparation is 0.0704672742, **not a certified charge gap**. The N=9 upper estimate is much higher, but is not a lower bound on that sector.

Fresh coefficient information gives λ=−2.414444624854173. For negative λ,

> K ≥ λ(N−D) ≥ λN,

and exact reflection f_(64−N)=f_N supplies the high-charge side. Against the best prepared upper bound, these inequalities exclude N=0,…,6 and N=33,…,64. The exclusion survives the recorded 10⁻⁷ downward allowance in λ; this floating-point allowance is not interval certification. **N=7,…,32 remain possible global charges under the available bounds.** No MPS upper estimate was substituted for f_r in the auxiliary lower-bound theorem. [7]

### Competing-state observations are not a ground-phase verdict

The final N=8 density range is 0.24989679–0.25008632, versus 0.24543595–0.25497245 at chi=256. Its total D is 0.01324924, largest rho_B eigenvalue 0.83133795, and largest density-covariance eigenvalue 0.27561124. Density nonuniformity largely disappears as preparation improves; the initial modulation is not persuasive evidence of a density-wave ground phase.

The N=7 chi=512 ray remains nonuniform, with density 0.14563159–0.27356918 and largest rho_B eigenvalue 0.98268163. The N=9 chi=256 ray has larger D (0.14948) and rho_B eigenvalue (1.88399). These are real observations on differently filled, incompletely prepared rays. They neither establish ordinary order in the unrestricted ground state nor demonstrate failure of the intrinsic-order interpretation. Pair correlations were not measured on 4×4. [7]

Only one preparation lineage per charge was studied. No independent N=8 seed, projected neutral search, neutral exterior gap, coherent local action of a multi-ray 4×4 space, or 4×4 MES interference was obtained. Declaring rank two from the earlier geometry, or treating an orthogonal partner against an unqualified reference as the next eigenstate, would overstate the evidence.

## 6. Interpretation and useful future work

1. **Positive change:** controlled circumference growth preserves the numerically field-selected quarter-filled isolated two-level space, reduces coherent bond/current distinctions, and yields checked cut-dependent rays and conditional interference. This strengthens finite evidence compatible with intrinsic order.
2. **Important countertrends:** splitting grows, principal interference unitarity worsens, and a genuinely narrower cut changes entropy contrast. These are finite-geometry effects, not residual/optimizer errors cured by tightening the completed ED solves.
3. **Larger-system limit:** simultaneous area and circumference growth admits a low-energy quarter-filled MPS ray with falling variance and density modulation. Remaining preparation dependence and incomplete charge/neutral coverage prevent upgrading that result to a demonstrated larger-torus two-sector phase.

Useful next work is an independently tested, more accurate 4×4 low-energy space: retained-state convergence and independent seeds; geometry-specific lower bounds strong enough to address N=7 and N=9,…,32; and neutral-window coverage without prescribed rank. Coherent local action and multiple physical-cut interference can then be interpreted on that space. Subsequent growth should use commensurate filling sequences while increasing **all shortest cycles**, not merely a long direction. A measured mapping-class operation and independent TEE estimate address separate missing questions; neither follows from the present interference fit.

No chi>1024 continuation or neutral-state search is scheduled in this role. The measured entropy changes and unresolved spectral/charge coverage delimit the assessment; another single-ray upper bound alone would not close those gaps. This is a scoped scientific stopping point, not a claim that further computation is impossible or that unavailable resources refute a phase.

## 7. Evidence retention and cost

New numerical states remain under `compact12/` and `mps44/`; prior read-only states were not overwritten. `measurement_manifest.json` hashes 125 completed source/code/text records and lists 30 retained array paths without copying the arrays. It predates this report and the cost receipt. Literal regions, complex coefficients, branch alternatives, local matrices and raw variances are retained in the cited records. [8]

The complete retained observation for the 24 commands was **29,565 CPU-slot seconds (8.2125 slot-hours)**. This is declared threads times running-command time, **not measured payload CPU**, and excludes the reused study. Whole-command CPU remains unknown. The largest sampled per-command RSS was 5.20 GB for the final variance; sampled RSS is not an exact peak. Native metadata helpers planned command-specific demand. All commands returned normally, but process success is not scientific acceptance. Per-command times and qualifications are in `cost_observation.md`. [9]

## Sources

Paths are workspace-relative; braces below denote existing files, not unperformed runs.

[1] `source_inputs/question.json` (including the physical definition), `source_inputs/model.json`, `source_inputs/physical_conditions.json`; provenance in `reused_text_bindings.json` and `source_inputs/matching-blind-history.json`.

[2] Reused originals: `reused_history/research_report.md`, `reused_history/final_evidence_tables.json`, `reused_history/torus43_global_field.json`, `reused_history/entropy32_43/summary.json`, `reused_history/entropy32_43/three_cut_branches.json`. Bound and checks: `reused_history/few_particle_bound.md`, `reused_history/few_particle_bound_checks.json`. Original finite and numerical qualifications remain in force.

[3] `preparation.json`, `geometry_tools.py`, `equal_ladder_geometry.py`, `compact12/instance_physical.json`, `compact12/instance_h0.json`.

[4] `compact12_spectral_assessment.json`, `compact12/scan_N2_N6.json`, `compact12/scan_N7.json`, individual `compact12/N##_k##.json` and coverage records; summaries in `compact12_results.md` and `compact12_digest.json`.

[5] `compact12_observations/ground_ray.json`, `compact12_observations/candidate_q2.json`; definitions/contractions in `compact_observables.py` and `05_measure_compact12_candidate.py`.

[6] Under `compact12_entropy/`: `cycle1.json`, `cycle2.json`, `cycle3.json`, `cycle1_offset.json`, `cycle2_thinner.json`, `cycle2_width_one_third.json`, `summary.json`, `curvature_checks.json`, `three_cut_branches.json`, `thin_three_cut_branches.json`. Methods: `q2_entropy.py`, `06_thinner_cut_and_curvature.py`.

[7] `mps44/instance_physical.json`, `mps44/plans_chi256.json`, `mps44/refinement512_plans.json`, `mps44/N8_chi1024_plan.json`, `mps44/N8_chi1024_variance_plan.json`, `mps44/onebody_and_weak_bounds.json`, `mps44/final_assessment.json`, `mps44/preparation_comparison.tsv`, `mps44/charge_bounds.tsv`. Underlying `mps44/N{7,8,9}_chi*_solve.json` and `_measure.json`; raw `mps44/N8_chi{256,512,1024}_variance.json` and `mps44/N7_chi512_variance.json`. Workflow: `mps44_prepare.py`, `mps44_refine.py`, `15_refine_N8_1024.py`, `20_variance_N8_1024.py`, `21_finalize_evidence.py`.

[8] `measurement_manifest.json`, `reused_text_bindings.json`.

[9] `cost_observation.md`, transcribed from final original-job and `research_usage` observations on 2026-11-02.
