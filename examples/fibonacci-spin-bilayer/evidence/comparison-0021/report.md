# Independent comparison: saved-pair band entanglement and cycle information
## Plaquette spin-(3/2,1/2) bilayer, λ=1, identity-periodic 3×3 torus

### Assessment

**The original numerical assessment is supported at its stated finite scope.** The saved lowest singlet pair supports two isolated Rényi-2 entropy minima on each of two geometrically justified perpendicular bands. These are useful, reproducible finite candidates, but their within-cut overlap is **0.02541969**, not zero. C4 relates the two cuts, so their agreement checks symmetry and contraction consistency rather than supplying independent finite-size evidence. [N1–N4]

The selected target remains **bosonic chiral Fibonacci with the supplied braiding**, not its state-sum center or a fermionic spin extension. Under either explicitly retained common-vacuum hypothesis, the phase-fixed two-cut representative has a largest complex-entry difference of **0.08009981** from the predicted Fibonacci S and a Frobenius difference of **0.10542367**. These are descriptive differences between finite arrays, **not errors on an established modular S or a rejection of a bulk phase**. No vacuum identification, complete topological ground space, relative topological spin, or Dehn twist has been established. [C1,C2,D1]

The separated finite pair and resolved entanglement structure remain positive observations compatible with investigating the selected target. They neither identify intrinsic order nor exclude it. Conventional collective physics, other intrinsic order, and the proposed condensed order remain unresolved.

**Scope:** independent target-aware assessment of completed records, not independent numerical replication. One text-only script checked document associations and evaluated scalar differences from already recorded matrices. No state array was loaded, no new state contraction or eigensolve was performed, and no category was re-proved. Original arrays and exact category encodings remain unchanged. [D1]

## 1. Match the physical problem and geometry first

In E0 units the actual solved Hamiltonian is

\[
H/E_0=\sum_{A,\mathrm{NN}}\mathbf S_i\cdot\mathbf S_j
+\tfrac12\sum_{A,\mathrm{NNN}}\mathbf S_i\cdot\mathbf S_j
+\tfrac3{20}\sum_{A,T}\chi_{ijk}
+\sum_{B,\mathrm{NN}}\mathbf s_i\cdot\mathbf s_j
+\sum_{B,T}\chi_{ijk}
+\tfrac1{16}\sum_p\Big(\sum_{i\in p}\mathbf S_i\Big)\cdot\Big(\sum_{j\in p}\mathbf s_j\Big).
\]

A has microscopic spin 3/2 and B spin 1/2. For lifted square corners (a,b,c,d), the clockwise chirality triples are **(a,c,b), (a,d,c), (a,d,b), (b,d,c)**. Each interlayer square contributes all sixteen ordered A/B corner pairs, including same-rung pairs. All periodic occurrence multiplicities remain: 18 NN bonds per layer, 18 A NNN bonds, 36 triangles per layer and nine squares. No old mixed interaction, independent rung coupling, or subtraction of uniform exchange was added. [P1,N2,H1]

The periods are **(3,0),(0,3)** with identity identifications, zero field and `charges=[]`. All eight states per rung remain; there is no physical singlet, layer-spin or parent-frame projection. M=0 and M=1 are computational blocks, not imposed ensembles. The full dimension is 8^9=134,217,728. The supplied 4×4 instance is only a mechanical definition reference; the original audit matches the solved 3×3 definition after the shape change. That binds the definition, not numerical accuracy. [P1,N2,H1]

The factor convention is j=2(3y+x)+layer, with A=0, B=1, descending local m and even microscopic parities. Both layers are included together in each cut:

| Cut | Region factors | Complement factors | Oriented reference boundary and cycle |
|---|---|---|---|
| Row y=0 | 0,1,2,3,4,5 | 6–17 | Band y∈[−1/2,1/2] mod 3; lower boundary tangent +x; a=(1,0) |
| Column x=0 | 0,1,6,7,12,13 | 2,3,4,5,8,9,10,11,14,15,16,17 | Band x∈[−1/2,1/2] mod 3; right boundary tangent +y; b=(0,1) |

The spatial convention assigns each rung its centered unit square. Each region is a three-rung cylinder and its complement a six-rung cylinder; there are **two interfaces of length three**, not a disk boundary. The other boundary has opposite induced orientation; complements reverse the orientations. The cycles intersect +1 and the regions share rung (0,0). Active C4:(x,y)→(−y,x) maps the row and its chosen boundary to the column and its chosen boundary, with homology (a,b)→(b,−a). This is genuine geometric information, but not yet a mapping-class representation on a complete topological space. [N3]

## 2. Inherited spectral support and actual entropy observations

Only columns 0 and 1 of the original `M0_k00_vectors.npy` were used. Their selection followed the completed spectrum, not a desired categorical rank. [N2,H1]

| Source column | E/E0 | Original H residual/E0 | Recorded labels | C4 eigenray residual |
|---|---:|---:|---|---:|
| 0 | −29.449753241745466 | 9.314653438×10⁻⁹ | S=0, K=00, C4≈+i | 4.361548491×10⁻⁹ |
| 1 | −29.431262229652411 | 9.775877627×10⁻⁹ | S=0, K=00, C4≈−i | 4.420057733×10⁻⁹ |

The pair width is **0.018491012 E0**. Its upper member is **0.095271312 E0** below the next singlet, while the lowest magnetic excitation is **0.205052758 E0** above the lower member. These different separations must not be conflated. The original cold M=0 searches covered the three C4 momentum stars and returned 5,4,4 of six requested roots; independent M=1 searches returned two roots per representative and reproduced the magnetic competitors. This supports numerical lowest-index ordering, not rigorous enclosure. M=1 does not independently certify the singlet catalogue. The present contractions neither complete that catalogue nor improve the original state accuracy. [H1,H2]

The pair is a diagnostic span, not a presumed exhaustive ground projector. Additional singlets are retained in the original spectrum; the fourteen singlet rays below magnetism, including momentum partners, do not form an established fourteen-fold ground manifold. Neither an exactly twofold finite degeneracy nor a universal width/gap threshold is required by the target. [H1,C2]

The original search minimized **S2=−log Trρ² in nats over all complex rays**, using ordinary QR coordinates for the source span, not orthogonalization of entropy candidates. Twenty starts per cut were followed by analysis of the full Bloch-sphere purity quadratic, stationary equations, tangent Hessians and independent contraction/SVD checks. Both cuts yielded two minima, two saddles and two maxima. Six starts per cut stopped by a step-size rather than gradient criterion; the additional stationary analysis supports the two isolated basins without pretending every optimizer return was exactly stationary. The smaller local-minimum barrier is about 0.00463636 nats. These are floating-point landscape checks, not interval-certified extrema. [N1,N4]

| Cut | Candidate, ordered by S2 | S2, nats | S1 at the S2 candidate, nats | Starts in basin |
|---|---|---:|---:|---:|
| Row | 0, global minimum | 4.299054540631 | 4.940452545934 | 14/20 |
| Row | 1, local minimum | 4.376780954094 | 4.947333886077 | 6/20 |
| Column | 0, global minimum | 4.299054540732 | 4.940452546067 | 17/20 |
| Column | 1, local minimum | 4.376780954276 | 4.947333886162 | 3/20 |

S1 was **not minimized independently**. Candidate 1 was found as an unconstrained local minimum, not manufactured in candidate 0's orthogonal complement. The independent original contraction/SVD S2 discrepancies are at most 1.78×10⁻¹⁵; that tests arithmetic on the supplied arrays, not physical entropy errors relative to exact states. [N4]

The candidate Gram diagonals differ from one by at most 1.6×10⁻¹⁵, but

- G_row[0,1]=0.0254196886624−2.891763163×10⁻⁹i;
- G_column[0,1]=0.0254196858093−2.752329293×10⁻¹⁰i.

Thus the candidates span the selected pair but are **not an orthonormal MES basis**. This is resolved finite nonorthogonality, much larger than contraction and restart differences. It is not a theorem against an asymptotic topological MES basis. [N4,N5]

## 3. The separately supplied category interpretation

The complete exact presentation has labels 1,τ and fusion **τ⊗τ=1⊕τ**. Its retained NFR verification reports complete intake, pentagon and both hexagon checks as `PROVED`. The category export itself leaves physical interpretation unassessed and category identity computation unperformed. Those qualifications are not overwritten by recognizing the fusion rule. [C1]

The separate `interpretation.json`, profile `self-dual-scalar-positive-ribbon@v1`, supplies the positive unitary/ribbon bosonic-modular interpretation in 2+1 dimensions. It records F/R isometry, positive-dimension, duality, balancing and modular checks, without reverifying coherence. Its presentation/proof references match the retained originals; the present byte/reference checks confirm this association, not the algebraic theorem anew. [C2,D1]

With φ=(1+√5)/2, its supplied convention is

\[
d=(1,\phi),\qquad D=\sqrt{1+\phi^2}=1.902113032590\ldots,
\]
\[
S=\frac1D\begin{pmatrix}1&\phi\\\phi&-1\end{pmatrix}
=\begin{pmatrix}0.525731112119&0.850650808352\\0.850650808352&-0.525731112119\end{pmatrix},
\]
\[
T_{\rm top}=\operatorname{diag}(1,e^{4\pi i/5}),\qquad c_-=14/5\pmod8.
\]

T here omits an absolute framing phase. No absolute central-charge lift or invertible-sector identification is supplied. Only the unit is transparent, and the invertible-object group is trivial. These category facts assign no microscopic SU(2), momentum or C4 labels. [C1,C2]

| Subject | Selection and conditional prediction |
|---|---|
| **Given-braiding bosonic Fibonacci** | **Selected.** The S and twists above; closed vacuum torus dimension two. |
| State-sum of the underlying fusion category | **Not selected.** Its bulk is the Drinfeld center; for this modular input the doubled C⊠C^rev has four torus sectors, a different subject. |
| Fermionic spin extension | **Not selected.** Additional fermionic/spin-structure and extension choices are not provided. Half-integer microscopic spins and C4 eigenvalues ±i do not supply them. |

The selected branch is explicit in the receiving brief and construction, not selected by agreement with the data. No center or fermionic prediction is substituted when interpreting finite ambiguities. [B1,L1]

The conditional surface formula dim H(Σg)=Σa(da/D)^(2−2g) assumes a gapped topological regime on a closed connected oriented vacuum surface without punctures, defects or boundaries. Torus topology is appropriate here, but the topological-regime premise and finite-size control are not established. The prediction does not require exact finite-lattice degeneracy. [C2]

## 4. Raw overlap, C4, and the limited target comparison

The original gauge makes each ray's first coefficient in the original source pair positive real. With M1 the row frame and M2 the column frame, the recorded overlap is

\[
X_{21}=M_2^\dagger M_1=
\begin{pmatrix}
-0.564613588630+3.990055862\times10^{-9}i & 0.810736374521+8.890592850\times10^{-10}i\\
0.810736376192-2.277936603\times10^{-9}i & 0.605830918814-3.080941560\times10^{-10}i
\end{pmatrix}.
\]

Its singular values are 1.0204979373 and 0.9792806071, with ||X†X−I||F=0.058284362. However, X†G_column⁻¹X=G_row holds to 3.00×10⁻¹⁶: both nonorthogonal frames span the same selected space. **The ordinary unitarity defect is not an independent leakage measurement.** No polar repair or candidate orthogonalization is justified by it. [N5,M1]

Using the full original projected C4 matrix and its Gram, not idealized ±i labels, the original analysis finds the same-basin row/column ray correspondence. The phase factors are approximately i; projected ray residuals are 2.21×10⁻⁹ and 2.26×10⁻⁹. Physical-image errors still include the inherited C4 residuals. Swapping the basin labels gives residuals about 1.396 per ray. Across 1,000 rays the symmetry-related S2 landscapes agree within 4.40×10⁻¹⁰. [N2,N5]

After that measured phase matching, M2′≈C4 M1, so

\[
(M_2')^\dagger M_1\approx M_1^\dagger C_4^\dagger M_1,
\]

**the adjoint of the active projection**, not M1†C4M1. The recorded discrepancy is 3.16×10⁻⁹ in Frobenius norm. The rotation and cut overlaps are therefore not two independent modular determinations. C4's homology exchanges the cycles, but its finite microscopic action still lacks a demonstrated identification with a topological mapping-class action. [N5,M1]

### Explicit hypotheses, not a fitted S

The original record preserves all four phase-anchor choices. For anchor (0,0), phases alone give

\[
R_{00}(X)\simeq
\begin{pmatrix}0.564613588630&0.810736374521\\0.810736376192&-0.605830918814+3.551575359\times10^{-9}i\end{pmatrix}.
\]

The phase operation does not change magnitudes, orthogonality or the physical interpretation. Calling candidate 0 the vacuum in both cuts is an **extra hypothesis**, not a consequence of its lower entropy. Candidate 1 is also retained as the common-vacuum hypothesis, using the already recorded (1,1) anchor and joint target order (τ,1). Neither is preferred. [N5,D1]

| Common vacuum hypothesis | Target labels in measured order | Maximum complex-entry difference | Frobenius difference |
|---|---|---:|---:|
| Candidate 0 in both cuts | (1,τ) | 0.0800998067 | 0.1054236688 |
| Candidate 1 in both cuts | (τ,1) | 0.0800998067 | 0.1054236688 |

These compare complete complex representatives with the supplied S in the stated order; no rephasing, permutation search, symmetrization or fit was performed in this comparison. The off-diagonal anchor records (0,1) and (1,0) remain preserved; they are not common-vacuum assignments if the measured same-basin C4 correspondence is used. That ray correspondence itself is not an anyon-label identification. [D1]

The magnitudes show the same qualitative off-diagonal dominance as the target, but differ visibly: measured diagonal magnitudes 0.564614 and 0.605831 versus target 0.525731; off-diagonals 0.810736 versus 0.850651. Across 4,284 original restart-frame comparisons, the maximum phase-fixed change was 1.68×10⁻⁷. Thus these finite differences are not explained by that measured restart sensitivity. **Restart sensitivity is not a confidence interval for state errors or finite-size corrections**, and no physical acceptance tolerance is imposed. The data do not equal ideal Fibonacci S as recorded, but neither is there an established S measurement whose bulk value has been disproved. [N5,D1]

The target S is real and S⁻¹=S. Its reverse-braiding partner has the same S. Consequently these overlaps cannot select Fibonacci chirality, even if their S interpretation were otherwise established; numerical comparison also cannot validate an incorrectly reversed bra/ket convention. The geometry and operation conventions must remain explicit. Rotation eigenvalues ±i are not the target twists, nor are they a contradiction obtained by comparing different observables. [C2,M1]

The optional `comparison_program` modular helper requires an extracted S or a retained justified generator interpretation, not an uninterpreted action/two-cut array. We did not fabricate such an observation. The table above is explicitly a conditional finite-array comparison, not a helper-certified extraction. No quantum dimensions were inferred from its rows. [M2,D1]

## 5. Entropy and twist quantities that are not measured

**TEE:** the supplied disk prediction is γ=log D≈0.642965390638 nats in Sdisk=α|∂A|−γ+corrections, with large region/complement and controlled boundary corrections. The actual regions are narrow noncontractible two-interface bands. No disk subtraction, matched-boundary intercept or independent TEE estimate is supplied. The S2 candidate splitting is about 0.0777264135 nats and the full same-cut S2 contrast about 0.0915088999 nats; neither is γ. In particular, the complete-Abelian-space contrast formula is not applicable to an unqualified non-Abelian diagnostic span. S1 values at S2 minima do not change this. Missing TEE is not a negative measurement. [C2,N4,D1,M1]

**Third cut:** none was contracted. Under the declared square-cell convention, three diagonal rungs touch only at corners and are not a non-pinched sampled cylinder. The original decision explains why a simple (1,1) edge-connected winding requires at least six cells, leaving insufficient cells for two disjoint such bands on nine rungs. This limits that sampling convention, not every possible physically justified mesh or twist route. There are no qualified X23 and X31 matrices and no retained three-cut phase ratio. [N6]

**T and chirality:** no measured conditional relative-spin branch follows from these two-cut data. Even the target's trivial Abelian-object group cannot supply the missing phases or identify the measured vacuum. Choosing Fibonacci fusion and then assigning θτ=e^{4πi/5} would be theory input, not a lattice result. C4 alone supplies no Dehn twist. Neither absolute framing phase nor chiral central charge was measured. These omissions do not impose a complete-S+T gate on useful finite evidence. [N1,N6,C1,C2,M1]

The retained twist plan is substantive preparation, **not executed evidence**. It specifies F±:(x,y)→(x±y,y), Hminus=P−H0P−†, H(t)=(1−t)H0+tHminus, and closure R=P+, requiring R H(1) R†=H0. It moves every mother NN/NNN occurrence, each ordered chirality product, and all sixteen interlayer pairs with the complete lifted square. It preserves signs and multiplicities instead of guessing a site permutation while keeping incompatible terms. [N6]

The plan correctly requires a physically marked shear/rebonding construction, isolated-low-space/exterior tracking across all nine interior momentum blocks, raw chronological links Q[j+1]†Q[j], and explicit closure Q0†R Qend with leakage and refinement checks. Its linear interpolation is not presumed gapped or automatically modular. The transport helper only composes supplied links; its link polar factors do not authorize repair of a final measured matrix. Nonuniversal geometric/common phases, finite splitting and the relative-spin interpretation remain separate issues. [N6,M1]

The stated 16-step mesh plus 32-step refinement entails **285 proposed block solves requesting 1,140 columns**, approximately 29.1 GB of retained columns before other storage, as well as definition, coordinate, overlap and closure work. These are a future workload specification, not completed work or authorization. The concrete missing capability is a validated oriented physical path, not matrix multiplication. A useful next decision, if separately authorized, is whether that construction can be justified and yield discriminating cycle information before committing to its solves. No continuation is scheduled here. [N6]

## 6. Alternative physics, contribution, and conclusion

The earlier full-H observations remain relevant: the ground state's ⟨V⟩=−0.324104527 and nonuniform component ⟨Vperp⟩=−0.238244358 show consequential interlayer exchange beyond uniform layer-doublet locking. Relaxation reversed the old compressed +i/−i ordering and exceeded the binding achievable within the recorded mother-product span. This invalidates confinement to that approximate span, not persistence of a putative phase or adiabatic ancestry. It does not identify an anyon condensate. [H1,H3]

There is positive ordinary finite structure: AA/BB nearest-neighbour correlations about −1.263281/−0.175013, strong finite-grid diagonal-q correlations, and mixing of both allowed rung spins J=1,2. The singlet-first spectrum means no returned magnetic competitor overtakes the pair at this point, within the numerical-index qualification. It does not exclude thermodynamic magnetic order; those correlations likewise do not prove it. Collective singlet formation, magnetic or bond ordering, gapless behavior and alternative intrinsic order remain live explanations. Conventional correlations or local differences may coexist with topology. [H1]

The actual bilinear kernel cos²(qx/2)cos²(qy/2) acts at **internal transfer q**, not at a state's total momentum K. The 3×3 grid has no π momentum, so its bare π-line zeros were not tested. The construction check also retains important limits on simplistic conventional accounts: 3/2⊗1/2=1⊕2 has no rung singlet; physical rung spin is not locally conserved by these unmatched mothers; an isolated positive square term favors total spin 4, and overlapping squares do not commute. None of these facts solves the full coupled model or excludes collective conventional physics. [L1,H1]

The supplied primary-equation reviews attribute the known mothers and exchange/frustration precedents; their phase regions do not transfer automatically to this unequal-spin chiral bilayer. The conditional route SU(2)3=Fib(+)×anti-semion with a cancelling +i semion auxiliary remains a known theoretical mechanism, not a demonstrated microscopic condensation here. The possible contribution remains the unestablished coupled implementation or useful spatial-exchange control, not the invention of generic exchange, frustration or condensation. This report uses the supplied literature reviews, not a fresh search or independent reading of those primary papers. [L1,B1]

**Conclusion:** retain the numerical report's finite claims and its unresolved classification. The two-cut study adds well-resolved entropy candidates and a physically consistent rotation/cut relation. It does not yield a uniquely labelled modular S or T; its observed nonorthogonality and target-array discrepancies must remain visible. Neither replacing the selected target by its center, assigning a fermionic extension, nor repairing the finite matrix is warranted. The bounded comparison is complete without a bulk no-go, phase certification, or automatic new calculation.

## Sources and retained comparison records

The following are the actual supplied files used. Earlier sources referenced *inside* these documents were not thereby treated as independently inspected evidence.

- **[P1] Physical definition/question:** `retained/inquiry-0021/inputs/{model.json,physical_conditions.json,question.json}`.
- **[N1] Original assessment:** `retained/inquiry-0021/workspace/report.md`.
- **[N2] Original provenance and inherited observations:** same numerical workspace, `saved_input_audit.json`. It identifies original state columns, support/maps, expansion convention, hashes, source Gram and full complex C4 action. Underlying arrays remain `retained/inquiry-0020/workspace/{M0_k00_vectors.npy,M0_k00_energies.npy}` and `retained/inquiry-0006/workspace/{M0_indices.npy,k00_coordinates.npz}`; none was reread or modified by this comparison.
- **[N3] Actual cut geometry:** same 0021 numerical workspace, `cut_geometry.json`.
- **[N4] Finite entropy and candidate diagnostics:** same workspace, `finite_observable_summary.json`; independent contraction construction and checks are recorded in `row_independent_contraction.json` and summarized for both cuts in the original report/finite summary. Original coefficients, QR maps, searches and landscape records retain their source locators in [N1].
- **[N5] Raw overlap, anchors and rotation comparison:** same workspace, `two_cut_overlap_analysis.json` and `finite_observable_summary.json`.
- **[N6] Unexecuted/omitted routes:** same workspace, `third_cut_decision.md` and `dehn_twist_plan.md`.
- **[H1] Original full-H assessment/definition:** `retained/inquiry-0020/workspace/{report.md,definition_audit.json}`.
- **[H2] Original spectral accuracy and coverage:** same 0020 workspace, `{M0_k00_spectrum.json,accuracy_summary.json,finite_H_results.tsv}`.
- **[H3] Supplied historical comparison:** `retained/inquiry-0021/comparison-inputs/{finite-plaquette-comparison.md,compact-spatial-response-comparison.md}`; historical compression statements retain that documentary scope.
- **[C1] Exact categorical subject and retained verification:** same comparison-input directory, `{category.json,retained-complete_presentation.json,retained-verification_record.json,construction-context.json}`. Presentation SHA-256: `4122577868be23827c207bf2bd1f8482bceb0f51737374156eaf73e6007b34ca`; verification SHA-256: `3a39d21e0ccab18ea882137ee76246c06d5b67432ad8cb9d02b1a6ed0fcdb914`.
- **[C2] Separate conditional physical interpretation:** same directory, `interpretation.json`.
- **[B1] Selected branch and method scope:** same directory, `{receiving-brief.txt,accepted-purpose.txt,modular-method-owner-review.txt}`. The method review cites Zhang–Grover–Vishwanath, arXiv:1412.0677v2; Li–Mong, arXiv:2203.04329v1; and You–Cheng, arXiv:1502.03192v1. Those papers were not freshly retrieved here.
- **[L1] Construction and contribution qualifications:** same directory, `{plaquette-primary-model-comparison.txt,plaquette-author-derivation.md,plaquette-check-owner-qualification.txt}`. These retain the equation-level mother/frustrated-bilayer comparisons and restricted algebraic checks; they are not modular correspondence certificates.
- **[M1] Maintained method conventions:** `autotqft-source/prototype/autotqft/numerical/{README.md,entanglement.md,modular.py}`.
- **[M2] Optional comparison-helper boundary:** same source root, `autotqft/realization/comparison_program.py`, especially `_prediction_parts`, `modular_quantity_comparison` and `finite_quantity_comparison`.
- **[D1] Completed comparison-only records in this workspace:** `frozen_quantity_comparison.json` (source text hashes, category association, all original anchors and both explicit common-vacuum comparisons), `conditional_overlap_differences.tsv` (full complex entry differences), and `compare_frozen_text.py` (deterministic scalar/documentary calculation). These are derived comparisons, not new physical measurements.
