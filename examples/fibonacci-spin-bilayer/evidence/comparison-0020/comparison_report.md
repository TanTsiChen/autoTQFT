# Independent comparison: relaxed plaquette bilayer at λ=1

## Assessment

**The original numerical assessment is supported at its stated finite scope.** On the identity-periodic 3×3 torus, the returned low-energy organization is singlet-first, with a separated lowest K=0 pair and independently reproduced magnetic competitors. Full-H relaxation retains consequential nonuniform interlayer exchange, but reverses the historical pair's rotation ordering and invalidates confinement to the recorded mother-product span. [N1–N5,H1]

**The lowest pair is a positive finite spectral signature compatible with the selected two-sector torus question—not an identification of Fibonacci order.** The selected target remains the **bosonic, given-braiding chiral Fibonacci theory**, not its doubled state-sum center and not a fermionic spin extension. Neither realization nor exclusion of that target follows. Intrinsic order, its classification, and competing bulk physics remain unresolved. [C1,C2,B1]

This is documentary, target-aware comparison of completed observations, not independent numerical replication. No command, eigensolve, state contraction, category reproof, or finite-quantity helper was run; numerical arrays remain at their original paths. Values below are retained observations, rounded for presentation. Physical multiplicities use the recorded spin labels and checked momentum-star symmetries. The accompanying `comparison_evidence.tsv` links key comparisons to their original files.

## 1. Match the actual physical problem before matching the target

In E0 units the solved Hamiltonian is

\[
H/E_0=\sum_{\rm NN}\mathbf S_i\!\cdot\!\mathbf S_j
+\tfrac12\sum_{\rm NNN}\mathbf S_i\!\cdot\!\mathbf S_j
+\tfrac3{20}\sum_T\chi_S
+\sum_{\rm NN}\mathbf s_i\!\cdot\!\mathbf s_j
+\sum_T\chi_s+V,
\qquad
V=\tfrac1{16}\sum_p\mathbf A_p\!\cdot\!\mathbf B_p,
\]

where A has microscopic spin 3/2, B spin 1/2, and each block spin sums the four corners of its square. This is **λ=1** in H(λ)=HA+HB+λE0V. The four clockwise ordered triangles of a lifted square (a,b,c,d) are (a,c,b), (a,d,c), (a,d,b), (b,d,c). Each square contributes all sixteen A-corner/B-corner pairs, including four same-rung pairs, with all three Cartesian components and no extra adjoint. Periodic anchor multiplicities are retained. No old mixed interaction, independent onsite coupling, or subtraction of the uniform part of V is present. [P1,N6]

The measurement geometry has periods **(3,0),(0,3)**, nine rungs, identity-periodic boundaries, no punctures or boundary terms, and full dimension **8^9=134,217,728**. The supplied 4×4 λ=1 instance is only a mechanical definition reference. The prior 3×3 definition enumerated V but was not a prior finite-H solve. The original definition audit records exact agreement of the new 3×3 model with that definition, unchanged mothers, and 1,026 Cartesian occurrences. Those checks establish definition consistency, not solver correctness. [P1,N6,H1]

The physical conditions are exactly `{"charges":[]}`: zero field, all eight rung states, no fixed rung spin, layer charge, singlet restriction, or parent-frame projection. Factor order is y, x, A, B with descending local magnetic quantum numbers and even microscopic parities. M=0 and M=1 are computational coordinates, not ensemble restrictions. Simultaneous SU(2), translations and proper C4 survive; generic independent layer rotations do not. The mother chiralities explicitly break time reversal and orientation reversal. Spin rotations and spatial rotations are distinct. [P1,P2]

Thus the geometry has the topology relevant to a closed-torus prediction. It does **not** establish the prediction's other premise: a gapped topological regime with finite-size effects controlled. On this odd torus each uncoupled layer can carry half-integer total spin; the coupled rung representation is 3/2⊗1/2=1⊕2, so full-system total spins are integer. Historical layer-doublet multiplicities must not be mistaken for anyon sectors. [H1,P2,C2]

## 2. What the relaxed spectrum actually shows

The lowest returned energy is **−29.449753241745466 E0**. Momentum labels are integers modulo three with active translation eigenvalues exp(+2πikμ/3). C4 is the active map (x,y)→(−y,x). The four axis momenta form one star, and the four diagonal momenta another; a single nonzero-momentum ray is not also assigned a C4 eigenvalue. [N1,N2,N6]

The following M=0 levels are within the original common numerical coverage frontier. The last column counts spin components and momentum partners, not additional independently solved roots.

| Momentum/star | ΔE/E0 above lowest | S | C4 at K=0 | Physical multiplicity |
|---|---:|---:|:---:|---:|
| 00 | 0 | 0 | +i | 1 |
| 00 | 0.018491012 | 0 | −i | 1 |
| Axis | 0.113762324 | 0 | — | 4 |
| Axis | 0.128540848 | 0 | — | 4 |
| Diagonal | 0.142461980 | 0 | — | 4 |
| 00 | 0.205052758 | 1 | −1 | 3 |
| 00 | 0.224053157 | 1 | +1 | 3 |
| Diagonal | 0.248863060 | 1 | — | 12 |
| Axis | 0.250729678 | 1 | — | 12 |
| Axis | 0.263488040 | 1 | — | 12 |

[N2,N3]

Keep three different separations distinct:

- **Lowest pair:** width **0.018491012 E0**; exterior separation from its upper member to the next singlet **0.095271312 E0**. The lowest state is numerically nondegenerate. C4 does not require the +i and −i states to be degenerate.
- **Singlets before magnetism:** **14 singlet rays**, counting momentum stars; width **0.142461980 E0**; separation from their highest member to the first triplet **0.062590779 E0**. The width exceeds that separation. This is an ordering statement, not a uniformly quasi-degenerate fourteen-state manifold.
- **Lowest magnetic excitation:** **0.205052758 E0 above the lowest singlet**, not the pair's exterior separation. The next K=0 triplet is 0.019000399 E0 higher; the next diagonal-star triplet is another 0.024809903 E0 higher. The five triplet rows in the table represent fourteen spin multiplets, or 42 spin components. M=1 reproductions are not additional species or multiplicities.

These numbers are descriptive finite spectral information, not a rank-selection rule or a bulk gap. No width/gap threshold has been imposed. [N1,N2]

Additional accurate returns remain useful but lie beyond the common frontier: a K=0 singlet at −29.185110671, diagonal singlets at −29.137456372 and −29.054020963, and an M=1 diagonal triplet at −28.986651116. The last has no saved M=0 partner in the returned window; that is not a disagreement. [N1–N4]

### Accuracy is not coverage

The original complex128/float64 matrix-free generalized-Davidson searches requested six roots in each M=0 representative and returned **5,4,4**; the three independent cold M=1 searches each returned **2/2**. M=0 safe stops retained converged prefixes after the numerical question's singlet and magnetic exterior were resolved. Unreturned higher targets were not promoted to eigenvalues. [N1,N3]

Across all nineteen computational returns, the original records give:

| Diagnostic | Maximum |
|---|---:|
| Recomputed H residual | 9.95×10^−9 E0 |
| Gram Frobenius defect | 6.63×10^−15 |
| Independently accumulated norm-squared defect | 1.03×10^−13 |
| Full S² eigenray residual | 2.01×10^−8 |
| Compatible C4 eigenray residual | 5.57×10^−9 |
| Translation eigenray residual | 1.50×10^−16 |
| Energy-component sum discrepancy | 4.60×10^−12 E0 |

The five magnetic levels shared by both M windows agree in energy within 1.89×10^−13 E0, scalar means within 1.19×10^−10, and real-space correlations within 9.37×10^−10. These are independent-start consistency checks using the same Hamiltonian implementation, not a separate backend validation or a newly certified error bar. [N3,N4]

The implementation has original supportwise Cartesian/ladder checks, independent sampled Cartesian action comparisons, Hermiticity and symmetry checks. Together with cold smallest-energy searches, all momentum stars and converged exterior levels, this supports the reported finite ordering. But **complete symmetry coordinates do not certify lowest-eigenvalue indices**. There is no rigorous spectral enclosure excluding omitted lower levels. M=1 independently checks magnetic indexing, not the singlet catalogue; residuals alone locate some nearby spectrum, not necessarily the lowest spectrum. The common M=0 frontier is −29.186265202 E0. Extra printed digits do not remove these limitations. [N1,N3,N4,N6,G1]

The reported postprocessing list/array error was followed by corrected text analysis using retained results. It was not an eigensolve failure, and has no physical significance. [N1]

## 3. What survives—and what fails—of the old spatial account

The historical 64 directions were an eight-by-eight product frame, not an exhaustive certified mother-ground projector. Its Gram-aware minimum compressed V was **−0.213096781743**, in a K=0, C4=−i singlet; the nearby +i value was **−0.212233446791**. The new full-H pair orders **+i below −i**. This reverses the old compression ordering, but does not identify adiabatically connected branches or a level crossing along an unmeasured λ path. [H1,N1,N2]

The full-H lowest state's **⟨V⟩=−0.324104527** is more negative than the entire recorded compression's minimum. Within the documented numerical accuracy, a normalized state confined to that recorded span cannot reproduce it. The numerical report's conclusion that confinement is inadequate is therefore justified. This is not a measured parent-overlap probability, nor a distance to an unknown exact mother projector. The source-frame estimate −29.394543170 E0 lies 0.055210072 E0 above the relaxed result, but was never a controlled finite-λ prediction or an exact branch slope. [N1,N2,H1]

For interpretation only, decompose

\[
V_0=\mathbf S_{A,\mathrm{tot}}\cdot\mathbf S_{B,\mathrm{tot}}/9,
\qquad V_\perp=V-V_0.
\]

**Both remain in H.** The bare kernel is f(q)=cos²(qx/2)cos²(qy/2), with values 1,1/4,1/16 at zero, nonzero axis and diagonal internal transfers on this grid. Internal q is not the state's total momentum K. [P2,H1]

| Actual state | ⟨V0⟩ | Axis-q contribution | Diagonal-q contribution | ⟨V⟩ |
|---|---:|---:|---:|---:|
| Lowest singlet, +i | −0.085860169 | −0.066296854 | −0.171947504 | −0.324104527 |
| Second singlet, −i | −0.084763373 | −0.053021882 | −0.149879544 | −0.287664799 |
| Lowest triplet, −1 | +0.023889760 | −0.057372810 | −0.079663480 | −0.113146529 |

[N2,N5]

Consequently, nonuniform exchange remains consequential after relaxation: the ground-state value **⟨Vperp⟩=−0.238244358** exceeds the uniform contribution in magnitude, and diagonal internal transfers remain important. The historical 99.0653% figure described a **squared Frobenius norm of a compression**, not a percentage of these state expectations. The lowest total-diagonal-K singlet now has **⟨Vperp⟩=−0.089019452**, where the old compression was zero. Neither old zeros nor the bare kernel implied absent full-space action. The 3×3 grid still contains no π and cannot test π-line cancellation. [N1,N2,H1]

Ordinary spin physics also changes. In the lowest singlet, both layer-spin means are **0.772741519**, with variance **0.068113792**, rather than a pure layer-spin-1/2 value 3/4. The inferred mean rung weights are approximately 0.547345 in J=1 and 0.452655 in J=2. Centered HA, HB and V action norms are physical fluctuations, not uncertainties on their means. The lowest triplet gains about 0.005905 E0 in combined mother energy relative to the ground state but loses about 0.210958 E0 of interlayer binding. Thus uniform doublet locking alone does not explain the observed magnetic separation. [N1,N2,N5]

Historical uncertainty remains historical: A's generated-frame H residual reached 7.43×10^−10 E0 and only eight roots per 3,364-dimensional representative block were returned; B had all fourteen roots in each corresponding fourteen-dimensional block, with frame residuals up to 6.68×10^−15 E0. The new result neither completes that old catalogue nor measures the old projector's exterior response or susceptibility. It directly answers a different finite-H question. [H1]

## 4. The category and the explicitly selected interpretation

The supplied exact presentation has labels 1,τ, fusion **τ⊗τ=1⊕τ**, and complete N/F/R coordinates. Its retained verification records intake, pentagon and both hexagon checks as `PROVED`, scope NFR. This is algebraic evidence, not a microscopic realization certificate. The category export itself records physical interpretation as unassessed and identity computation as not performed. [C1]

The **separately supplied** `interpretation.json`, profile `self-dual-scalar-positive-ribbon@v1`, supplies a positive unitary/ribbon, bosonic-modular interpretation in 2+1 dimensions. Its presentation and verification references match those in the category export. It checks the stated F/R isometries, positive dimensions, ribbon/balancing and modular relations, while explicitly not reverifying coherence. This comparison preserves those exact records and their qualifications. [C2]

In the supplied orientation and topological-T convention, writing φ=(1+√5)/2,

\[
d=(1,\phi),\quad D=\sqrt{1+\phi^2},\quad
S=D^{-1}\begin{pmatrix}1&\phi\\\phi&-1\end{pmatrix},\quad
T_{\rm top}=\operatorname{diag}(1,e^{4\pi i/5}),\quad c_-=14/5\pmod8.
\]

These are symbolic readings of the supplied exact prediction, not extracted lattice measurements. Only the unit is transparent. No absolute framing phase, absolute central-charge lift or invertible-sector identification is supplied. The category's trivial invertible-object group and universal grading do not assign microscopic SU(2), momentum or C4 quantum numbers. [C1,C2]

The subjects must remain separate:

| Branch | Status here | Conditional subject |
|---|---|---|
| Given-braiding bosonic chiral Fibonacci | **Selected explicitly** | Two vacuum sectors on a closed torus; the S and twists above |
| State-sum of the underlying fusion category | **Not selected** | Drinfeld-center bulk theory; for this modular input, the doubled category with reverse-braiding partner, with four torus sectors—not the same target |
| Fermionic/spin extension | **Not selected** | Would require additional fermionic/spin and extension choices; none follows from half-integer microscopic spins or C4 eigenvalues ±i |

[B1,P3,C1,C2]

The interpreted closed-surface formula is dim H(Σg)=Σa(da/D)^(2−2g), under a gapped topological regime on a closed connected oriented vacuum surface without defects, punctures or boundaries. It predicts genus-one dimension two, **not exact twofold degeneracy on this finite lattice**. The disk entropy prediction is γ=log D in Sdisk=α|∂A|−γ+corrections, requiring region and complement large compared with the correlation length and controlled boundary corrections. No such entropy measurement is supplied here. [C2]

## 5. Target-aware comparison without an invented correspondence

| Question | Available evidence | Supported conclusion |
|---|---|---|
| Selected two-sector torus space | Correct torus topology; resolved lowest singlet pair, measured width and exterior separation | Compatible positive finite spectral signature. Not a demonstrated topological ground space; neither the unique lowest level nor additional excited singlets refutes the conditional prediction. |
| Fibonacci fusion, dimensions and modular S | Spin/momentum labels and scalar correlations; no physical anyon basis or justified modular extraction | Unresolved. Ordinary SU(2) multiplets are not categorical fusion channels. |
| Twists and chirality | Explicit microscopic chirality; C4 eigenvalues +i,−i; derived chirality expectations | Broken time reversal is compatible with a chiral target but does not measure θτ or c−. C4 is not a Dehn twist, and no modular-S identification is established. |
| γ=log D | No relevant entropy subtraction or large-region control | Unmeasured, not contradicted. |
| Condensation leaving pure Fibonacci order | Stronger interlayer binding and resolved spatial exchange after relaxation | An active microscopic mechanism, not evidence identifying a condensate or its surviving anyons. |

The two-dimensional size of the lowest pair does not license relabelling its rays as vacuum and τ, fitting a phase to its C4 action, or treating ±i as semion/anti-semion twists. Even a torus rotation exchanging cycles requires a physical identification of its action on a suitable topological space; ordinary rotation labels alone do not supply it. No chirality reversal, vacuum choice, permutation or rephasing has been fitted to the target. [N1,N2,C2,G1]

The known conceptual route is conditional: in the stated positive conventions, SU(2)3=Fib(+)×anti-semion, whose Abelian factor has spin −i; a +i semion auxiliary can supply a composite boson-condensation route. The actual mother orders, their oriented chiralities and the physical condensation process must still be established. Matching clockwise microscopic signs, a singlet pair or strong exchange supplies none of these identifications. The supplied primary-equation review attributes the route to prior work rather than claiming a new categorical mechanism. [B1,P3]

No optional finite-quantity helper was needed to restate the reported finite separations. Such a helper would not certify spectral ordering, establish a ground-space/anyon correspondence or turn a raw C4 matrix into modular data. There is no applicable measured entropy or modular quantity here to compare entrywise. [G1]

## 6. Alternative physics and contribution remain live

There is positive conventional **finite** information: antiferromagnetic short-range correlations, rung-sector mixing and interlayer exchange binding. With the original per-rung convention CXY(r)=N^−1Σi⟨JX(i)·JY(i+r)⟩ and SXY(q)=Σr exp(iq·r)CXY(r), the lowest state's AA/BB nearest-neighbour correlations are approximately **−1.263281/−0.175013**. Diagonal-q star-averaged AA/BB structure factors are **6.623808/1.109003**, close to the recorded frame-averaged controls **6.642285/1.112533**. These compare different finite density matrices, not tracked exact parent states. Derived mean clockwise chiralities are **−0.692489** and **−0.072837**; these were obtained by subtracting exchange contributions from mother energies, not separate triangle measurements. [N1,N2,N5]

The supported statement is that no magnetic multiplet overtakes the singlets at this point, subject to the stated index limitation. A finite singlet ground state and singlet–triplet separation do **not** exclude thermodynamic magnetic order; nor do these short-range correlations establish it. Bond ordering, collective multiplet locking, a gapless regime, persistence of putative mother-product order, another topological order, or the selected condensed order remain possible. Conventional structure can coexist with intrinsic order. No full local-operator-matrix or local-indistinguishability test on the relaxed pair was supplied; differences in scalar means are not a phase verdict. [N1,G1]

The independent construction check gives useful constraints on overly simple accounts: an isolated positive square term has minimum −7/8 at (jA,jB,J)=(6,2,4), **not a singlet**; overlapping squares do not commute; the actual unmatched exchanges do not conserve rung Ti²; and the physical rung has no singlet. This rules out importing the usual independent-rung-singlet/conserved-rung solution, not conventional collective physics. The isolated-square spin-4 preference does not contradict the observed finite singlet because the full problem also contains overlapping exchange and the mothers. Bare π-line zeros are neither all-orders decoupling nor an anyon selection rule. [P2]

Contribution claims remain scoped. The supplied equation-level reviews attribute the known mothers to Luo et al. (arXiv:2212.14223v1) and Nielsen et al. (1304.0717v2), with relevant B-family qualifications from Zhang et al. (2401.07461v2); geometric-frustration and generated-coupling precedents to Rösch–Vojta (cond-mat/0702157v2; 0705.1351v4); and conserved-rung/mixed-spin comparisons to Stapmanns et al. (1805.11017v2) and Ivanov–Richter (cond-mat/0404703v1). Their lattices, representations, interactions and established phase regions are not interchangeable with this model. This report uses the supplied primary-model reviews, not a fresh search or independent reading of those papers. [P3]

The plausible contribution is therefore the still-unestablished short-range unequal-spin chiral implementation, or useful spatial-exchange control—not invention of exchange, frustration or condensation. The supplied product-rung support/Schmidt-rank obstruction distinguishes specified literal operators under restricted maps; it does not prove general circuit or phase inequivalence, and some unsupplied historical-family premises remain unresolved. Earlier Q/R/F/G/C/onsite findings retain their separate subjects and are neither erased nor transferred to this Hamiltonian. [P2,P3,B1]

## 7. Completion and useful unresolved questions

The chosen finite-H uncertainty has been substantially answered: spatial exchange remains informative after relaxation, magnetic competitors are resolved, and the old frame is not an adequate confinement ansatz. These positive results survive the unresolved phase classification.

If separately authorized, the consequential next physical question would be whether the lowest pair represents topological sectors or finite exchange/orbital structure. A suitably justified retained-state local or noncontractible-cycle diagnostic could add information; none is automatic, and a two-state count alone does not establish its premises. If singlet indexing itself becomes decision-critical, an independent singlet-coverage check would address the limitation that M=1 cannot. Bulk claims require appropriately selected finite-size/coupling evidence, not merely more digits at this point. These are possible future questions, not scheduled work or mandatory gates. [N1,G1]

**Final scope:** retain the original finite numerical assessment and its positive target-compatible pair signature, without promoting them to intrinsic-order evidence sufficient for identification, a thermodynamic proof, or a target no-go. This comparison is complete; no new geometry, precision, entropy/modular study, solve or successor is dispatched.

## Sources

Paths below are the actual supplied originals. Source grouping is for citation only; no underlying result is replaced by this report.

- **[P1] Physical inputs:** `retained/inquiry-0020/inputs/model.json`, `physical_conditions.json`, and `question.json` (including its physical-definition and coordinate/history scope).
- **[N1] Original numerical assessment:** `retained/inquiry-0020/workspace/report.md`, especially §§1–6.
- **[N2] Combined observations:** same numerical workspace, `finite_H_results.tsv` and `finite_H_results.json` (state identities, energies, spin/spatial labels, component means and correlations).
- **[N3] Original solver records:** same workspace, `M0_k00_spectrum.json`, `M0_k10_spectrum.json`, `M0_k11_spectrum.json`, `M1_k00_spectrum.json`, `M1_k10_spectrum.json`, `M1_k11_spectrum.json`. Original vectors/energies remain at their recorded `.npy` locations; they were not loaded here.
- **[N4] Accuracy and action records:** same workspace, `accuracy_summary.json` and inspected `M0_k00_measurements.json` (including raw C4 action). The original assessment identifies the corresponding remaining per-block measurement records; aggregate comparisons here use N2/N4, not fresh measurements.
- **[N5] Physical interpretation of measured states:** same workspace, `physical_comparison.json`, particularly the lowest pair/triplet entries and explicit correlation/chirality conventions.
- **[N6] Definition and implementation audit:** same workspace, `definition_audit.json`. Its reported binding/action checks were received, not rerun.
- **[H1] Historical compact calculation:** `retained/inquiry-0019/workspace/report.md`, `projected_operator_results.json`, `labelled_K00_results.tsv`, and `inherited_accuracy_and_coverage.json`. These preserve the original frame's scope and uncertainty, not new full-H states.
- **[C1] Exact category:** `retained/inquiry-0020/comparison-inputs/category.json`, `retained-complete_presentation.json`, `retained-verification_record.json` (original check header), and `construction-context.json`. Presentation reference SHA-256 `4122577868be23827c207bf2bd1f8482bceb0f51737374156eaf73e6007b34ca`; verification reference `3a39d21e0ccab18ea882137ee76246c06d5b67432ad8cb9d02b1a6ed0fcdb914`.
- **[C2] Conditional physical interpretation:** same comparison-input directory, `interpretation.json`, including physical scope, exact modular data, closed-surface/entropy assumptions and limitations.
- **[P2] Independent construction reasoning and qualification:** same comparison-input directory, `plaquette-independent-check-reasoning.md`, especially §§1–5 and final boundaries; `plaquette-check-owner-qualification.txt`. These are supplied scoped checks, not new calculations here.
- **[P3] Construction and attributed primary-model comparisons:** same comparison-input directory, `plaquette-author-derivation.md`, `plaquette-primary-model-comparison.txt`, and `owner-primary-model-review.txt`. Literature statements are attributed to these supplied reviews.
- **[B1] Explicit branch and inquiry boundaries:** same comparison-input directory, `receiving-brief.txt`, `accepted-purpose.txt`, `finite-plaquette-owner-investment.txt`, and `compact-spatial-response-public.json`. These record scope and owner decisions, not extra numerical evidence.
- **[G1] Domain/method guidance:** `autotqft-source/prototype/autotqft/realization/comparison_program.py` (conditional comparison scope and correspondence requirements), and adjacent `autotqft/numerical/README.md`, `ed-research.md` (accuracy versus coverage; finite spectra; physical modular interpretation).
