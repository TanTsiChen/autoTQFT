# Unrestricted low-energy assessment of the retained 32-site torus

## Finding and qualification level

**The evidence supports ground charge N=8 and an isolated two-level low-energy window on the specified torus.** Its energies are −0.756737752784 and −0.750561445410. The nearest exterior states have N=7, not N=8. This is a **numerically qualified finite-system conclusion, conditional on the documented many-body eigenvalue-index assessments**; it is not a rigorous all-charge spectral certificate or a topological-phase identification.

The charge comparison now covers every N=0,…,64. Under those numerical premises, none remains unresolved for exclusion from the window. Actual minima in 53 bound-only sectors remain unknown and are explicitly marked as such in `charge_coverage_final_conditional.tsv`. The analytic bounds and conditional numerical exclusions must not be conflated. [2–5]

## 1. Fixed physical problem and methods

The geometry remains the periodic 4×4-cell, 32-site honeycomb torus with periods (4,0),(0,4), shortest circumference 4√3. Parameters are t1=1, t2=3/5, t3=−29/50, phi=2π/5, h=23/10, U=V=0. Every site retains all three ordinary spin-one states. Both matrix elements of B=S−/√2 are one; B†B=n−D, where D=n(n−1)/2. All 192 lifted forward hopping occurrences and their adjoints, including periodic crossings, are retained. Physical conditions remain `charges=[]`. The audit matches the supplied retained 32-site instance. [1]

Charge/momentum blocks are computational decompositions, not physical filling restrictions. Likewise, the finite-chain MPS representation uses the periodic physical Hamiltonian, not an open cylinder. No smaller-geometry spectrum was replayed or transferred. Original states were reused read-only; all new states and records have separate paths.

The numerical work combines retained and independently initialized MPS refinement, complete fixed-charge coefficient reconstruction for accuracy tests, and matrix-free smallest-algebraic ED searches. The latter use the full physical action, rather than a variational subspace assembled from the MPS. The four coefficient-preserving spatial-C3/inversion momentum classes 00,01,02,12 have multiplicities 1,6,3,6 and exhaust all 16 momenta. The largest directly treated charge, N10, has 743,063,056 configurations and largest momentum block 46,443,940. Operator/action and solver-workspace checks are documented separately from spectral-index assessment. [3,4]

### Spectral evidence versus index assumptions

A residual controls proximity to an eigenpair, **not its lowest index**. Numerical index support here consists of full physical blocks, exhaustive momentum coverage, cold smallest-algebraic searches, action/symmetry checks, and independent critical searches:

* **N7:** two roots per representative class; independent searches cover all classes, with additional workspace checks on the critical 02 class. Reported energy agreements are at approximately 10⁻¹³ or better.
* **N8:** three roots per class; an independently seeded, altered-workspace k00 search returned four. Common energies agree within 2.03×10⁻¹³; the low-pair subspace difference is 1.12×10⁻⁸. The rank two was inferred from the observed gap, not imposed as the requested count.
* **N9:** all four minima are available. The critical k00 ray agrees across GD and LOBPCG to 3.91×10⁻¹⁴ in energy, with matching ray. The other classes have one completed search each; no enlarged returned N9 window is claimed.
* **N10:** all four minima are available. The critical k00 search was repeated with a different native cold seed, ncv24→16 and requested/returned count1→2. The first ray agrees to 3.20×10⁻¹³ in energy and 1.23×10⁻⁸ in direct phase-aligned norm. The other classes have one completed search each. These two searches share GD and the action implementation. A separate runtime audit confirms that the seed-setting sequence changes the native random stream; no Gaussian/Haar initialization or statistical confidence level is asserted.

All used returned physical residuals are below 10⁻⁸. There is **no formal many-body interval or inertia proof**. The following conditional comparisons adopt these numerical lowest-index assignments and a 10⁻⁷ downward allowance for sector inputs. That allowance does not prove that a lower eigenvalue was not missed. Neither positive returned energies, small residuals nor variational upper estimates alone were used as competing-sector lower bounds. [3,4]

## 2. Ground charge, rank and all-charge coverage

### Direct numerical minima

| Charge | Lowest momentum class | Sector minimum estimate |
|---|---|---:|
|7|02,20,22|−0.687104938780|
|8|00|−0.756737752784|
|9|00|−0.334555070325|
|10|00|+0.076610207636|

For completeness, the N10 representative minima are +0.076610207636 (00), +0.103114317135 (01), +0.084823713989 (02), and +0.104734783102 (12). The independent k00 window also returned +0.084671892074; that second root is not being promoted to an independently qualified full-sector excitation gap. [3,4]

### Applicable bounds on this same geometry

Write H=K+hN and fN=min spec(K|N). Exact rational radical enclosures of all 16 two-by-two one-body Bloch blocks give

    lambda_min = −3(√5−1)/10 − √10441/50 ≈ −2.414444624854171925.

The coefficient-rounding comparison is also bounded. The conservative certified value lambda_safe=−2.4144446249541724 applies to both the nominal and saved-floating coefficient graphs. Positivity of T−lambda_safe I, B†B=n−D≤n, and hopping-only particle-hole symmetry imply

    E_N ≥ h_lower N + lambda_safe min(N,64−N).

Here h_lower is the smaller of the exact nominal and saved-floating fields. This **analytic weak bound excludes N0…6 and N33…64 below −0.75**, independently of many-body index assumptions. In particular, its N6 bound is −0.686667749725. [2]

The reused auxiliary-r-particle theorem specializes to

    f_N ≥ (N/r) min(f_r,lambda_safe(r−1)),  N≥r,
    f_N = f_(64−N).

Its auxiliary two-hard-core-flavor construction embeds the complete physical spin-one triplet and adds a dark singlet only for the lower-bound proof. It is not a physical hard-core truncation. Singlet sectors have at most r−1 active particles; the r-particle reduced-density-matrix identity supplies the N/r factor. The full-field particle-hole energies shift by h(64−2N), rather than remaining equal. [2]

The qualified N10 numerical input now closes the distant-charge comparison. Its conditional lower input is L10≈0.076610107636. The physical f10 branch is below the dark-singlet branch, giving

    E_N ≥ (N/10)L10 + N(h_lower−h_upper),  N≥10,

conditional on that input. Exact rational propagation gives lower estimates 0.0842711184 at N11, 0.1608812260 at N21 and 0.2451523444 at N32. **Exact propagation does not certify the many-body premise.** [5]

| Charges | Final coverage of the low window |
|---|---|
|0…6,33…64|Excluded below −0.75 by the certified weak bound|
|7,9,10|Excluded using separately assessed numerical sector minima|
|11…32|Excluded conditionally by the r10 bound|
|8|Two leading levels, with separately assessed neutral exterior|

Every individual charge, bound provenance and actual-minimum status is listed in the TSV. Actual minima remain unassessed for **N2…6, N11…53 and N58…62**. N0,1,63,64 have analytic scalar/one-body assignments; N54…57 inherit numerical assignments from N10…7 by particle-hole symmetry. Thus low-window exclusion is complete under the stated numerical premises, but most sector minima were not solved. Without those premises, the analytic weak bound alone still leaves N7…32 unresolved.

### Three distinct separations

Let E0=−0.7567377527844457 and E1=−0.750561445410213. The internal splitting is **0.006176307374**: the finite-system ground ray is numerically nondegenerate, while the isolated low-energy *window* has rank two.

| Exterior of the pair | Lowest energy | Above E0 | Above E1 |
|---|---:|---:|---:|
|Neutral, N8|−0.513669190712|0.243068562072|0.236892254698|
|Different charge, N7|−0.687104938780|0.069632814004|0.063456506630|
|Unrestricted exterior|−0.687104938780|0.069632814004|0.063456506630|

The N7 assignment is supported against **all other charges**, not merely N9: their lower bounds exceed the N7 upper comparison value by at least 0.000437089055, with N6 limiting this margin. N9 lies 0.422182682459 above E0. After the stated allowances, conditional lower separations above E1 are 0.236892054698 for the neutral exterior and 0.063456306630 for the unrestricted exterior. The latter is not the ground-to-first-excitation gap; that is the internal splitting. [5]

## 3. Preparation reliability and observable stability

The retained χ1024 state was continued to χmax2048. An independent seeded product preparation was separately optimized through χ512,1024,2048. Their full N8 coefficient reconstructions contain all 49,721,892 configurations without momentum projection. Hamiltonian action, variance and overlaps were measured independently of sweep-energy convergence; the reconstruction method reproduced the retained original native variance. [6]

| Quantity | Retained χ1024 | Refined χ2048 | Independent χ2048 |
|---|---:|---:|---:|
|Energy|−0.7557438499|−0.7567299706|−0.7567299335|
|Variance|0.00375077|7.28165×10⁻⁵|7.28142×10⁻⁵|
|Residual norm|0.0612435|0.00853326|0.00853312|
|First ED-ray weight|0.8983752|0.9995672|0.9995611|
|Second ED-ray weight|0.1015511|0.00043238|0.00043849|
|Outside-pair weight|7.3744×10⁻⁵|4.5344×10⁻⁷|4.5407×10⁻⁷|

Both refinements greatly improve span and ray fidelity. Nevertheless, native sweep stability remained **false** after 21 and 25 actual sweeps respectively; near-machine-precision canonical normalization is not eigenstate convergence. Their residuals still exceed the intrapair splitting. The endpoints overlap by 0.999999986316; their preparation-Gram eigenvalues are approximately 1.37×10⁻⁸ and 1.999999986. They reproduce essentially the **same direction**, not two independent manifold states. The rank evidence comes from ED and its independent enlarged window.

The remaining small coherent partner admixture matters for observables. At χ2048, maximum lifted-bond/current deviations from the first ED ray are about 3.2×10⁻⁴/1.9×10⁻⁴, but only about 7.3×10⁻⁶/3.8×10⁻⁶ from each state's own normalized low-space projection. Density deviations are below 1.8×10⁻⁶. The independent endpoint's physical-strip S2 is 2.4430835 versus 2.4430375 for its projection and 2.4746272 for the first ED ray. Reproducibility therefore coexists with a shared coherent-direction/finite-bond-dimension bias. Small outside-space weight does not guarantee first-ray entropy accuracy. Lower-χ retained and independent preparations likewise favored similar mixed, lower-entropy directions.

No further MPS refinement was needed for this scoped assessment: the cleaner ED pair supplies the coherent-space reference, while the MPS endpoints remain characterized at the accuracy above. Their variational energies never supplied competing-charge lower bounds. [6]

## 4. Coherent local action and conventional-order diagnostics

The full two-by-two projected operator matrices, including offdiagonals, were measured rather than comparing only eigenray expectations. The physical energy contraction agrees within 3.3×10⁻¹⁴ and the coherent continuity check within 2.1×10⁻¹⁰. Both rays have momentum00 and inversion +1; spatial rotation eigenvalues are 1 and exp(2πi/3), with measured symmetry leakage below 9×10⁻⁹. [7]

* **Density:** P n_i P≈0.25P, coherent width below 2.95×10⁻¹¹. This follows from fixed charge, translation and sublattice-exchanging inversion; it is not a test of the entire local algebra.
* **Onsite double occupancy:** P D_i P has width 2.26579×10⁻⁵. The two one-site reduced density matrices differ by trace distance about 4.5316×10⁻⁵. Thus even the onsite algebra is not exactly indistinguishable at this size.
* **Bonds:** operator-norm deviations from their scalar parts are approximately 0.008911, 0.005663 and 0.003316 for representative D1,D3,D2 bond energies. They have genuine coherent-phase sensitivity.
* **Currents:** D1/D3 projected currents are around numerical noise; representative D2 directional-current width is about 0.013875. The signed loop probe has eigenray means −0.02786758 and −0.01750362. Its diagonal distinction is different from a transition susceptibility.

For the first ray, total double occupancy is 0.01320395, the largest B-correlation eigenvalue is 0.84030088, the largest pair-correlation eigenvalue is 0.00073565, and the largest connected density-covariance eigenvalue is 0.27459835. Importantly, Tr rho_B=N−⟨D_total⟩≈7.98679605, **not N**. The ratio rho_max/N=0.10521126 is reported with this noncanonical B normalization, not as an assumed canonical condensate sum rule. Small double occupancy does not justify removing the physical n=2 state.

The D1 nematic matrices permit coherent extrema ±0.01095373, although each spatial-C3 eigenray has vanishing nematic mean. The full first-ray nematic variance is 0.04750596; the low partner carries only 0.2526% of it. A complementary full-k00 resolvent calculation, not a two-state approximation, gives static nematic susceptibility **2.8856517**, of which the partner supplies **21.54%**. The full signed-loop susceptibility is **0.31094545**, with negligible partner contribution, consistent with the spatial-C3 selection rule. The convention is H(eta)=H−16 eta·O and chi=32 Re Σ⟨0|O|m⟩⟨m|O|0⟩/(Em−E0). [7,8]

CG residuals were at most 1.82×10⁻¹⁰. Its algebraic brackets address iterative error only, not spectral-input/index uncertainty or floating arithmetic. These are linear conjugate-field responses, not transport stiffness, full flux curvature or Berry invariants. The measured finite-size correlations and responses neither establish nor exclude thermodynamic conventional order.

**Spin time-reversal clarification:** imaginary DM bilinears alone are invariant under physical spin time reversal, which sends B→−B† and n→2−n; coefficient conjugation alone is a different operation. Here the nonzero linear spin field h+U/2=2.3 breaks physical spin time reversal. The measured magnetization current i[K,n] is even under that operation, so its nonzero value is not a spontaneous-time-reversal order parameter. This corrects the interpretation in the earlier static-response note; numerical measurements are unchanged. [1,7,8]

## 5. Conditional physical-cut entanglement/interference

For the physical half-torus strip containing all x, y=0,1 and both sublattices, the complete coefficient matrices were charge-blocked across its two boundaries. This is a physical spatial cut, not a momentum partition. The purity tensor Tr(Ma Mb† Mc Md†) determines S2 throughout the numerically qualified pair; direct coherent checks agree within 8.4×10⁻¹⁷. [9]

The eigenray S2 values are **2.47462724 and 2.78544204 nats**. Within this pair, the entropy landscape has minima **2.07462313 and 2.42555890**: the first is the global minimum in that landscape, the second only local. Their directions are approximately, not exactly, orthogonal (overlap magnitude 0.00424737). At equal eigenray weights, varying coherent phase gives S2≈2.26372…2.92844. The incoherent reduced-mixture value 2.91325 is not pure-state bipartite entanglement.

These results expose interference and the entropy-favored direction seen by lower-χ preparations. Unequal minima and spatial-C3-transport overlaps around 0.71 do not by themselves identify anyon sectors or a modular matrix. No independent second-cut measurement or full modular data is claimed. Entanglement followed neutral-space qualification and did not supply the all-charge conclusion.

## 6. Scope, limitations and useful next work

The new evidence resolves the retained-size low window and its competing charges **at the stated numerical-qualification level**, and quantitatively separates normalization, sweep stability, variance, span fidelity, ray fidelity and observable bias. Coherent density scalarity does not extend to onsite D, bonds or currents. The results do not establish a locally indistinguishable topological manifold or a thermodynamic phase.

Remaining limitations are principally **numerical certification** (no rigorous many-body lowest-index certificate), **preparation-related** (the measured residual partner admixture in χ2048 MPS), and **finite-size physical interpretation**. Bound-only sector minima and higher excitation spectra were not computed because they were unnecessary for the conditional low-window exclusion. There is no outstanding running calculation or unresolved capacity failure behind this assessment. Two earlier postprocessing errors were repaired/reused without repeating completed state or spectral solves; empty partial returns were never accepted as minima.

If proof-level exclusion is required, rigorous many-body index/lower-bound certification is the priority. Further MPS refinement would test first-ray observable bias; additional physical cuts, perturbation responses or size studies could address topological versus conventional interpretation. These are useful future questions, not work still scheduled here, nor prerequisites for reporting the present finite-system evidence.

## Sources and reproducibility

Paths are workspace-relative unless prefixed `inputs/`, which denotes the supplied read-only input bundle. Original retained-state paths remain recorded in the measurement/projection records. All state, coefficient and response arrays remain at their original numerical paths and are not part of the text receipt. Earlier notes' pending-charge statements are superseded by [5].

1. **Physical definition/audit:** supplied `inputs/question.json`, `inputs/model.json`, `inputs/physical_conditions.json`, `inputs/matching-blind-history.json`; `instance_44.json`, `input_audit.json`, `physical_conditions.json`.
2. **Bounds:** supplied `inputs/history/completed-study/reused_history/few_particle_bound.md`; `all_charge_bound_method.md`, `one_body_exact_certificate.json`, `one_body_bound_certificate.md`, `weak_all_charge_certified.tsv`; construction in `34_exact_one_body_bound.py` and `study_common.py`.
3. **Primary spectra/action:** `ed44/N7_gd2/summary.json`, `ed44/N8_gd3/summary.json`, `ed44/N9_independent_gd24/summary.json`, `ed44/N10_gd24_1/summary.json`; `ed_action_checks.json`, `momentum_symmetry.json`, `equal_ladder_44.py`.
4. **Index/search checks:** `gd32_qualification.json`, `gd16_qualification.json`, `ed44/N7_independent_gd24/summary.json`, `independent_ED_comparisons_01.json`; `ed44/N8_independent_gd32_4/k00.json`, `ed44/N9_lobpcg1/k00.json`, `ed44/N10_independent_gd16_2/k00.json`; `N10_k00_independent_comparison.json`, `native_seed_context_qualification.json`; `N8_coverage_qualified_numerical.md`, `N9_coverage_qualified_numerical.md`, `N10_coverage_qualified_numerical.md`, `native_gd_window.py`.
5. **Final unrestricted comparison:** `39_final_charge_coverage.py`, `charge_coverage_final_conditional.json`, `charge_coverage_final_conditional.tsv`, `charge_coverage_final_assessment.md`.
6. **Preparations:** `full_accuracy_old_N8_chi1024.json`, `full_accuracy_ret_N8_chi2048.json`, `full_accuracy_ind_N8_chi2048.json`; `projection_old_N8_chi512.json`, `projection_old_N8_chi1024.json`, `projection_ind_N8_chi512.json`, `projection_ret_N8_chi2048.json`, `projection_ind_N8_chi2048.json`; `N8_endpoint_overlap.json`, `N8_ind2048_endpoint_summary.json`, `preparation_observable_comparisons_02.json`, `retained2048_assessment.md`, `independent2048_assessment.md`, and the original endpoint solve/measurement records cited there.
7. **Coherent/order probes:** `coherent_probe_qualification.json`, `N8_k00_coherent.json`, `N8_k00_symmetry_order.json`, `N8_local_order_interpretation_v2.md`.
8. **Full response:** `N8_full_static_response.json`, `N8_static_response_assessment_v2.md`, `static_response_v2.py`.
9. **Physical cut:** `cut44_k00_prefix16/definition.json`, `N8_physical_cut_interference.json`, `half_coefficient_qualification.json`; method in `25_conditional_cut_interference.py`.
