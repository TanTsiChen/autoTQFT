# Completed compact-12-cell circumference test

## Scope and provenance

This is a completed numerical assessment of a new 24-site torus, not a thermodynamic claim. The physical source is `source_inputs/model.json` with `source_inputs/physical_conditions.json` (`charges: []`), bound to originals by `reused_text_bindings.json`. The local space is the full ungraded C3: n=diag(0,1,2), D=diag(0,0,1), B=|0><1|+|1><2|. All couplings remain t1=1, t2=3/5, t3=-29/50, phi=2pi/5, h=23/10, U=V=0. Numerical charge blocks do not impose a physical filling. No parameter/boundary control was replayed.

The new periods in original primitive-cell coordinates are (2,2),(-2,4), Cartesian (0,6),(-3sqrt(3),3). A three-cell supercell with columns (1,1),(-1,2) and shape(2,2) represents precisely this quotient. The period determinant is12 and the shortest physical circumference is6. The reused rectangular4x3 has12 cells too, but shortest circumference3sqrt(3)=5.1961524. Thus this is genuine15.47% circumference growth and reduced anisotropy at fixed area, NOT area scaling. Both selected charges are6, density1/4. The old3x3 selects4/18=2/9 and is not an interchangeable vacuum-space sequence.

`preparation.json`, `geometry_tools.py`, and the saved physical/h0 instances document the exact mapping and occurrence audit. All144 forward hopping occurrences and one adjoint each remain; no minimum-image deduplication occurred. The coefficient/native N1 action difference was1.33e-15 and random N2/N4 matrix-free/native action differences were at most1.61e-15. The sixfold coefficient minimum is lambda=-2.4162999691064493.

## Charge and spectral observations

`compact12_spectral_assessment.json` is the all-charge comparison; raw block records are `compact12/N##_k##.json` with arrays in the corresponding `_states.npz`. Native SLEPc GD at absolute residual target1e-8 was used in every one of the four supercell momentum blocks, with complete dense solves for small blocks. Four low pairs were requested for N2..6; N7 requested only a minimum. Some N4 higher windows returned partially; all block minima were obtained. All N6 requested pairs returned. Window completeness is numerical below every last-returned-energy guard, not a rigorous inertia proof.

Fresh h0 minima f_N (N=0..7) are:

| N | f_N |
|---:|---:|
|0|0|
|1|-2.4162999691064493|
|2|-4.832599938212901|
|3|-7.235064375428574|
|4|-9.627853186084842|
|5|-11.993284813660681|
|6|-14.361783387719898|
|7|-16.230679360421245|

The source-qualified auxiliary bound (`reused_history/few_particle_bound.md`, checks alongside it) is f_N >= (N/r)min(f_r,lambda(r-1)) for N>=r. It is a theorem about the unprojected equal-ladder problem; its auxiliary singlets are only proof devices. Fresh r7 and the exact U=V=0 antiunitary f_(48-N)=f_N exclude all uncomputed charges. A conservative1e-7 allowance is applied to numerical inputs. This allowance is not an interval enclosure or proof of the lowest Ritz index. Old geometry's numerical f_r was NOT transferred.

At h=2.3 the unrestricted numerical ground has N=6, total Sz=-18, E0=-0.561783387719899. The closest other charge is N5, gap0.068498574059218 (lower estimate0.0684984740592185). The worst uncomputed central lower energy is-0.4480438643014182 at N24, safely higher. A sufficient field interval is(2.2936811431434174,2.3669650008175283); its lower endpoint is a bound, not a measured transition. Its upper competitor is N4, not N5: f5 is0.001533473241688 above the N4/N6 chord. Adjacent-charge tests alone would be insufficient; this small even/odd effect is not proof of pair order.

Two low singlets emerge without fixing rank. Both are in supercell k00, with h0 energies-14.361783387719898,-14.359679943652479 and residuals8.77e-9,6.07e-9. Their width is0.00210344406741925. The next neutral group is a triplet across k01,k10,k11, separated from the top of the two-ray window by0.241799975293015. The unrestricted exterior gap is0.066395129991799 (lower estimate0.066395029991799). Saved q=1 and larger-window comparisons are retained. This is a credible finite q2 space, not an exact degeneracy.

For comparison, the reused4x3 q2 width was0.001399514780 and its neutral/unrestricted exterior gaps0.229824158559/0.061076314144. The new splitting increases; there is no monotonic topological-degeneracy extrapolation. Isolation survives and slightly improves.

## Coherent local action and competing-order diagnostics

`compact12_observations/candidate_q2.json` retains full W†OW matrices, not just diagonal expectations. Scalar defects are operator norms of W†OW-Tr(W†OW)I/2. Max density/bond/current defects are respectively2.07568e-10/0.0088417351/0.0081764440, versus0.005900/0.011705/0.013456 on reused4x3. The nearly zero density defect is not enough alone; finite bond/current distinctions persist. A one-ray scalar defect is zero by definition.

On the ground ray Dtot=0.0107733604; largest eigenvalues of rhoB=<B†_i B_j>, rho_pair=<(B†_i)^2 B_j^2>, and connected n covariance are0.6660857981,0.0008836838,0.2795366793. Spin transverse/pair quadrupolar correlations have factors2/4. Energy contraction agrees within4e-15 and coherent continuity checks are below1.7e-10. Full C3 is retained despite low double occupancy. These finite measurements provide no positive evidence for conventional condensate, density or pair long-range order, but do not exclude such order in the thermodynamic limit.

## Cut-dependent entanglement and interference

`compact12_entropy/` contains literal regions, physical winding/connectivity checks, complex coefficients, raw Grams/overlaps and all branches. Renyi-2 searches used16 seeded starts over the full complex q2 span, with no forced orthogonality or unitary repair. Global extrema were checked through the purity quadratic on the Bloch sphere and independent Schmidt contractions. The smallest positive local-minimum tangent curvature was0.79578; maximum tangent gradient5.3e-9; Schmidt agreement was below9e-16. Numerical optimization errors are far below the finite defects.

The three connected12-site half-bands along cycles(1,0),(-1,1),(0,1) each have S2 minimum2.09264709, second local-minimum entropy2.20906090, and maximum-minus-minimum0.744719997. The distinct minima have absolute overlap0.0220210, not zero. A termination shift gives the same contrast within4.1e-9. A proposed width5/12 samples IDENTICAL sites to1/2 and is not independent evidence. The genuinely distinct connected8-site width1/3 diagonal band instead has contrast0.612527113 and minimum-ray overlap0.01510851. Its corresponding rays overlap primary rays by0.999900 and0.999974. Thus rays are fairly stable while entropy contrast is visibly width dependent. The contrast is not independently measured topological entanglement entropy and was not fitted to ln2.

The unflipped conditional three-cut S is approximately

    [[ .692572+.045348i,  .707845-.045240i],
     [ .710733-.044016i, -.707652+.088625i]].

Its unitarity defect is0.05437, larger than the roughly0.02 earlier4x3 primary value. Across retained label branches, primary unitarity defects range0.05436..0.13874; substituting the8-site cut gives0.04254..0.12386. Conditional nontrivial relative spins lie near either sign of i, depending on retained vacuum/label/attachment hypotheses. No branch is selected merely because it matches a known theory. These are finite, conditional interference estimators, not an independently measured Dehn twist, full T, unique chirality or framing phase. Raw dimension estimators can be complex; they were not rounded to a category.

## Interpretation

This controlled circumference increase preserves the field-selected quarter-filled, well-isolated correlated two-ray regime and improves coherent bond/current indistinguishability. It is additional positive finite evidence compatible with the earlier two-sector Abelian intrinsic-order interpretation. It does not resolve that interpretation uniquely: splitting does not collapse, the three-cut unitarity defect worsens, and real width dependence remains. The next useful questions require area as well as circumference growth, independently accurate state preparation, unrestricted charge comparisons and neutral-space coverage; merely tightening these already-small ED residuals would not answer them. See `compact12_digest.json` for numerical summaries and `reused_history/research_report.md` for the dated prior results with their original qualifications.
