# Finite noncontractible-band entanglement of the saved λ=1 pair
## Unchanged identity-periodic 3×3 spin-(3/2,1/2) bilayer

### Assessment

The recorded two-state span has **two isolated Rényi-2 entropy minima on each perpendicular full-rung band**: one global minimum and one higher local minimum. Their within-cut overlap magnitude is **0.02541969**, measurably nonzero. They are retained as finite entropy candidates, not repaired into an orthonormal MES basis. The column candidates agree with the rotated row candidates within the inherited numerical accuracy. Thus the two cuts provide a useful symmetry/contraction check, **not independent finite-size evidence**. [R3–R6]

The raw perpendicular-cut overlap, in the coefficient gauge specified below, is approximately

\[
X_{21}=\langle M_2|M_1\rangle\simeq
\begin{pmatrix}
-0.564613589&0.810736375\\
0.810736376&0.605830919
\end{pmatrix}.
\]

Its full measured complex values, magnitudes, Grams and anchor alternatives are retained. This is a finite, nonorthogonal candidate-frame overlap; it is **not an established modular S**. No Dehn twist or relative topological spin was measured. A term-complete, explicitly conditional shear experiment and its substantial workload are specified separately, without executing or authorizing it. These limitations neither reject intrinsic order nor identify a bulk phase. [R6,R8]

## 1. Fixed physical problem and inherited state accuracy

The Hamiltonian is exactly the supplied λ=1 definition, in E0 units:

\[
H/E_0=\sum_{A,\mathrm{NN}}\mathbf S_i\!\cdot\!\mathbf S_j
+\tfrac12\sum_{A,\mathrm{NNN}}\mathbf S_i\!\cdot\!\mathbf S_j
+\tfrac3{20}\sum_{A,T}\chi_{ijk}
+\sum_{B,\mathrm{NN}}\mathbf s_i\!\cdot\!\mathbf s_j
+\sum_{B,T}\chi_{ijk}
+\tfrac1{16}\sum_p\Big(\sum_{i\in p}\mathbf S_i\Big)\!\cdot\!\Big(\sum_{j\in p}\mathbf s_j\Big).
\]

Here χ is the ordered scalar chirality. For lifted square corners (a,b,c,d), the four clockwise triples are (a,c,b), (a,d,c), (a,d,b), (b,d,c). All occurrence multiplicities remain: 18 NN bonds per layer, 18 A NNN bonds, 36 triangles per layer, nine squares with all sixteen A/B corner pairs, including same-rung pairs. No uniform-exchange subtraction or other interaction was introduced. [O1,O2]

Periods are **(3,0),(0,3)**, with identity identifications, zero field and `charges=[]`. Each rung retains all eight states. The tensor order is y,x,A,B, with descending local m and bosonic parities; factor j=2(3y+x)+layer. The full dimension is 8^9=134,217,728. The supplied 4×4 instance was used only as a mechanical definition reference: replacing its shape by [3,3] exactly reproduces the already-solved model. Its SHA-256 is `7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97`. Every supplied manifest hash and byte count matched. Hash agreement binds provenance, not accuracy. [R1]

Only original `M0_k00_vectors.npy` columns 0 and 1 were selected. Their original observations are:

| Source column | E/E0 | Original H residual/E0 | Recorded spin, momentum | Recorded active C4 residual |
|---|---:|---:|---|---:|
| 0 | −29.449753241745466 | 9.314653438×10⁻⁹ | S=0, K=(0,0), C4≈+i | 4.361548491×10⁻⁹ |
| 1 | −29.431262229652411 | 9.775877627×10⁻⁹ | S=0, K=(0,0), C4≈−i | 4.420057733×10⁻⁹ |

The original pair width is 0.018491012 E0, separation from its upper member to the next singlet is 0.095271312 E0, and the first magnetic separation from its lower member is 0.205052758 E0. These retain the original **numerical lowest-index support, not rigorous enclosure**: cold M=0 searches covered the three C4 momentum stars, with independent M=1 magnetic comparisons. The K=00 search requested six roots and returned five; the present contraction does not complete that catalogue. The selected pair is a diagnostic span, not an imposed physical ensemble or a presumed exact ground-space rank. [O2–O4]

The original 14,368,844 M=0 product indices and K=00 coordinate map were reused exactly:

    psi[indices[p]] = amplitudes[p] * V[columns[p], 0:2], invalid columns zero.

No symmetry-coordinate regeneration or Hamiltonian action was performed. The expanded source Gram has diagonals 1.0000000000000016 and 1.0000000000000029, and off-diagonal −2.184193039×10⁻¹⁶−2.220793333×10⁻¹⁶i. The original momentum-coordinate Gram is separately retained. All calculations used complex128/float64. New contractions do not improve the original state residuals or establish exact-state fidelity. [R1,R2]

## 2. Actual cuts and oriented geometry

Use the positively oriented continuum torus R²/(3Z)² and unit square spatial cells centered on each rung, with both layers together. The cuts avoid all factors.

| Cut | Selected factor indices | Complement | Continuum band and oriented reference boundary | Cycle |
|---|---|---|---|---|
| 1: row y=0 | 0,1,2,3,4,5 | 6–17 | y∈[−1/2,1/2] mod 3; lower boundary tangent +x | a=(1,0) in period coordinates |
| 2: column x=0 | 0,1,6,7,12,13 | 2,3,4,5,8,9,10,11,14,15,16,17 | x∈[−1/2,1/2] mod 3; right boundary tangent +y | b=(0,1) |

Each region is a three-rung cylinder, and its six-rung complement is also a cylinder of width two. There are two interfaces of length three. The other boundary has the opposite induced orientation, and the complement reverses both boundary orientations. The chosen cycles have intersection **+1**; the sampled regions share the rung (0,0). Full coordinate lists and embeddings are in `cut_geometry.json`. [R2]

Active C4:(x,y)→(−y,x) maps the row band and its selected oriented boundary to the column band and its selected boundary. On homology it sends (a,b)→(b,−a), with matrix [[0,−1],[1,0]]. This establishes the geometric relation; it does not establish a mapping-class representation on an exhaustive ground space.

## 3. Full complex-ray search and contraction checks

The objective was **S2=−log Tr(ρ_A²), in nats**, over all complex rays of the recorded pair. No orthogonal-complement constraint was used. The maintained `mes.minimize_entropy` used cached purity, ordinary pivoted QR of the source span, 20 starts per cut, gradient tolerance 10⁻¹⁰ and maximum 600 iterations. Starts were the six Pauli-axis rays and fourteen seeded complex Gaussian rays (seed 210021), in the original source coordinates. [R3,G]

The ordinary QR frame is approximately Q=(−ψ1,ψ0); the exact map Q=ΨA, QR Gram and reconstruction residual are saved for each cut. The reconstruction residual is 2.11×10⁻¹⁶. **Only the source coordinates were orthonormalized**, never the entropy candidates. Every start, returned coefficient, optimizer status, objective, direct check and candidate overlap is retained. Six of twenty attempts on each cut stopped by the optimizer's step-size criterion rather than its gradient criterion. The largest returned ray gradients were 1.36×10⁻⁸ (row) and 1.41×10⁻⁹ (column); these were not silently treated as exact stationarity. [R3]

To resolve the landscape beyond restart clustering, an independent physical-index contraction built the two-column Schmidt blocks by octal rung digits and the reused M=0 support. It used no ambient 8^9 ket and no new support/translation campaign. There are thirteen blocks; the largest is 92×34,124 per column. Cross-RDMs give the full purity as

\[
P(r)=\alpha+\beta\cdot r+r^T D r,\qquad |r|=1,
\]

where r is the Bloch vector in Q coordinates. The complete stationary equations were analyzed using their degree-six secular polynomial, independent 384-start root solves, tangent Hessians and a 20,001-point sphere grid. Both cuts yielded two minima, two saddles and two maxima, not a flat family. The global purity maximum also has a positive dual margin λ−λmax(D)≈2.5400×10⁻⁴ in the floating-point quadratic model. These are strong numerical landscape checks, not interval-certified roots or exact-state claims. [R4,R5]

Independent checks included maintained cached-versus-direct contractions for every optimizer return, the separate digit/charge block construction, and native SVDs at both distinct minima and two nonoptimized control rays. S2 discrepancies were at most **1.78×10⁻¹⁵**. This checks contraction arithmetic on the supplied arrays; it is not a physical entropy error bar. All four cross-RDM blocks per charge and the full quartic/Bloch coefficients remain available. [R4]

### Observed minima

Labels 0 and 1 below mean ascending S2, not vacuum/anyon labels. S1 was measured at representative **S2** minima, not minimized independently.

| Cut | Candidate | S2 (nats) | S1 at S2 candidate (nats) | Restarts in basin |
|---|---|---:|---:|---:|
| Row | 0, global minimum | 4.299054540631 | 4.940452545934 | 14/20 |
| Row | 1, local minimum | 4.376780954094 | 4.947333886077 | 6/20 |
| Column | 0, global minimum | 4.299054540732 | 4.940452546067 | 17/20 |
| Column | 1, local minimum | 4.376780954276 | 4.947333886162 | 3/20 |

Tangent S2 Hessian eigenvalues, in unit Bloch-angle coordinates, are approximately (0.09759343,0.11711654) at candidate 0 and (0.02460243,0.04559901) at candidate 1. The smaller barrier from candidate 1 to a saddle is 0.00463636 nats. Thus the second candidate is independently found and isolated, not created by requiring orthogonality. The global S2 maximum is about 4.3905634405, giving a finite contrast 0.0915088999; this is not a measured TEE or log D. [R5,R6]

No S1 optimization was added: the selected S2 landscape and candidate correspondence are resolved, and an entropy-order change would define a different finite observable rather than certify a topological basis.

### Coefficients and nonorthogonality

Write M1=ΨC1 and M2=ΨC2, with Ψ the unchanged original columns (0,1). Each displayed ray has its first original coefficient positive real. The refined stationary coefficients are

\[
C_1\simeq\begin{pmatrix}
0.466576045&0.896055501\\
-0.851192612+0.240370404i&0.427233771-0.120647606i
\end{pmatrix},
\]
\[
C_2\simeq\begin{pmatrix}
0.466576045&0.896055500\\
0.851192614-0.240370400i&-0.427233772+0.120647608i
\end{pmatrix}.
\]

The exact coefficients and all unrefined optimizer candidates are retained. Gram diagonals differ from one by at most 1.6×10⁻¹⁵. The off-diagonal entries are

- G1[0,1] = **0.0254196886624 − 2.891763163×10⁻⁹ i**;
- G2[0,1] = **0.0254196858093 − 2.752329293×10⁻¹⁰ i**.

The 0.02542 nonorthogonality is vastly larger than the contraction/optimizer discrepancies. These two independent rays span the recorded pair, but do not constitute an exactly orthonormal MES basis. That finite result is preserved. [R5,R6]

## 4. Raw perpendicular-cut overlap and anchor ambiguity

The full complex overlap in the above gauge is

\[
X_{21}=\begin{pmatrix}
-0.564613588630+3.990055862\!\times\!10^{-9}i &
 0.810736374521+8.890592850\!\times\!10^{-10}i\\
 0.810736376192-2.277936603\!\times\!10^{-9}i &
 0.605830918814-3.080941560\!\times\!10^{-10}i
\end{pmatrix}.
\]

Its magnitudes, to the displayed precision, are

\[
|X_{21}|=\begin{pmatrix}0.564613588630&0.810736374521\\0.810736376192&0.605830918814\end{pmatrix}.
\]

The singular values are 1.0204979373 and 0.9792806071, and ||X†X−I||F=0.058284362. However, **this is not a separate subspace-leakage measurement**: the metric identity X†G2⁻¹X=G1 holds to 3.00×10⁻¹⁶, as expected for two nonorthogonal frames of the same selected span. No polar repair was made. [R6]

For an illustrative **anchor (row 0,column 0)**, phase fixing only gives

\[
R_{00}(X)\simeq\begin{pmatrix}
0.564613588630&0.810736374521\\
0.810736376192&-0.605830918814+3.551575359\!\times\!10^{-9}i
\end{pmatrix}.
\]

This representative assumes candidate 0 in each cut is the chosen phase anchor. Treating it as the vacuum/Abelian anchor is an **additional, unestablished hypothesis**. All four anchor choices and their actual left/right phases are saved, including the alternative candidate-1 anchor. No anchor or permutation was selected by proximity to an expected matrix. Minimum anchor magnitudes are 0.56461 or 0.60583, so this is not a nearly-zero-anchor instability. Anyon labels remain unidentified despite the robust entropy-order/C4 correspondence.

Across 4,284 combinations of independent optimizer returns with the same basin labels, the maximum change was 1.43×10⁻⁷ in the raw overlap and 1.68×10⁻⁷ in the anchor-00 phase-fixed representative (Frobenius norms). This is restart sensitivity, not a confidence interval for state errors or finite-size corrections. The refined matrix above uses the small-array stationary solutions, without altering the physical span or repairing its candidate Gram. [R6]

A conditional MES-to-S interpretation would require an appropriately isolated and complete topological manifold, suitable flux-sector minima, oriented cycle and anyon-label conventions, and controlled finite-size corrections. Those premises are not established by the selected span's dimension, its nearly symmetric overlap, or this phase fixing. The result is useful finite overlap information without an exact modular-matrix claim.

## 5. Recorded active C4 versus cut overlap

The reused original projected action on Ψ, including its tiny nonideal entries, is

\[
\Psi^\dagger C_4\Psi=\begin{pmatrix}
-2.938507841\!\times\!10^{-18}+1.0000000000000004i &
-7.360388340\!\times\!10^{-14}+1.643466179\!\times\!10^{-13}i\\
7.361361412\!\times\!10^{-14}+1.643689525\!\times\!10^{-13}i &
2.352834344\!\times\!10^{-19}-1.0000000000000029i
\end{pmatrix}.
\]

The eigenray residuals remain those in Section 1; the original fourth-power residuals were zero in its implemented permutation convention. The calculation used this raw matrix and the original Gram, **not idealized ±i labels**. [O3,R1,R6]

Its active projection in the row-candidate frame is

\[
B_1=M_1^\dagger C_4 M_1\simeq
\begin{pmatrix}
-1.30824\!\times\!10^{-17}-0.564613588072i&
-2.891789130\!\times\!10^{-9}+0.810736374917i\\
2.891789116\!\times\!10^{-9}+0.810736374917i&
1.37619\!\times\!10^{-18}+0.605830920547i
\end{pmatrix}.
\]

Matching the independently obtained column rays to projected C4 images uniquely favors the identity label permutation. Their phase factors are approximately i; projected ray residuals are 2.21×10⁻⁹ and 2.26×10⁻⁹. Full physical-image accuracy still includes the inherited C4 residuals (a coefficient-weighted bound is about 6×10⁻⁹ per candidate), so these small projected residuals are not a new full-space accuracy certification. The wrong label swap gives residuals about 1.396 per ray. Over 1,000 random rays, the row and rotated-column S2 landscapes agree within 4.40×10⁻¹⁰. [R6]

Let M2′ be the column frame after this recorded phase/label matching, so M2′≈C4 M1. Then

\[
(M_2')^\dagger M_1\approx M_1^\dagger C_4^\dagger M_1=B_1^\dagger,
\]

with a measured matrix discrepancy 3.16×10⁻⁹. It is **the adjoint**, not B1. In the initial coefficient gauge M2′≈iM2, hence this matched overlap is approximately −iX21. No conjugation was chosen to match a proposed theory.

The physical rotation explains why the two landscapes agree. Its homology action has the usual S-shaped cycle matrix, but a microscopic C4 action on this finite diagnostic span is not automatically a modular S action on topological ground states, and supplies no T.

## 6. Third cut and relative-spin limits

**No third cut was contracted.** Under the same square-cell spatial convention, the obvious three-rung diagonal selection consists of cells touching at corners, not a non-pinched sampled cylinder. A continuum diagonal strip alone does not cure that sampling issue. A simple square-cell winding (1,1) needs at least six cells; two disjoint non-pinched sampled bands of that winding would exceed nine cells. This is a limitation of the declared spatial sampling, not a theorem excluding every alternatively justified continuum mesh. A new oblique mesh was not introduced just to qualify a desired third cut. The detailed decision is retained. [R7]

Consequently there are no qualified X23 and X31 data to insert into the three-cut formula, no retained three-cut right-phase ratio, and **no measured conditional relative-spin branch**. With these data alone θ1/θ0 is not determined. Inferring spins from a chosen rank-two category or fusion model would add theoretical assumptions absent from this measurement. The ratio of the recorded C4 eigenvalues is a rotation observation, not a Dehn-twist ratio. Framing phase and chiral central charge are likewise unmeasured.

## 7. Prepared next twist construction, and why it was not run

`dehn_twist_plan.md` specifies an auditable candidate experiment for **this H**, not a generic shear slogan. Its endpoint identification is the active F+:(x,y)→(x+y,y), with (a,b)→(a,a+b). It proposes an inverse-shear rebonding endpoint Hminus=P−H0P−† and a complete interpolation H(t)=(1−t)H0+tHminus, closed by R=P+. Every mother exchange, every ordered chirality product and every one of the sixteen interlayer corner pairs per square is moved with the whole lifted occurrence. The endpoint covariance R H(1) R†=H(0), marked-cycle/sign convention and physical shear interpretation require independent validation. The interpolation is **not presumed gapped or automatically modular**. [R8]

The plan includes all nine interior momentum blocks because C4 need not survive the path; an initial four-root window in each, original-residual-scale checks, direct low-space/exterior tracking, raw chronological links Q[j+1]†Q[j], and explicit closure Q0†R Qend with leakage checks. It distinguishes finite splitting, path discretization, state accuracy and common nonuniversal phases. The maintained transport helper only multiplies supplied links; it does not certify any of those premises. No final overlap or closure would be polar-repaired.

For specificity, a 16-interval mesh and its 32-interval refinement, reusing validated endpoints, require **279 primary interior block solves plus six independent K=00 repeats: 285 solves requesting 1,140 root columns**. Retaining all requested columns would occupy approximately 29.1 GB before maps/checkpoints; a 96-column search basis alone is about 2.45 GB per block, not a whole-command resource estimate. The plan enumerates the validation, overlap, closure and refinement work as well as the missing coordinate inputs. Future resources must be freshly estimated; no path-time forecast is inferred from these small contractions.

The concrete method gap is the absence of an identified maintained primitive that constructs and certifies the **oriented physical shear/rebonding path**, including chirality, square domains and continuously marked geometry. Ordinary finite definitions and overlap composition are supported, but do not supply that missing physical construction automatically. This specification is useful preparation, not an executed Dehn twist, a guaranteed extraction route, or authorization for a successor. New path eigensolves, guessed shear actions, size/coupling scans and higher-precision work were outside this inquiry and were not run.

## 8. Scope and retained evidence

This work completes the requested retained-state observable at fixed H/geometry: two geometrically justified band contractions, full complex-ray S2 searches, independent numerical checks, raw nonorthogonal candidate overlaps and a physically checked C4 cut relation. The unresolved issues are physical ground-space completeness, anyon/vacuum identification, finite-size control, a qualified third sampled band, and a measured twist. None is supplied by additional digits in the present contractions.

### Actual original sources

- **[O1]** `retained/inquiry-0021/inputs/{model.json,physical_conditions.json,question.json}`: supplied physical definition, fixed-geometry question and artifact manifest.
- **[O2]** `retained/inquiry-0020/workspace/{model_lambda1_3x3.json,definition_audit.json,report.md}`: solved physical instance, original definition/count audit and historical numerical scope. Earlier artifacts merely referenced by that report were not accessed.
- **[O3]** Same original workspace: `M0_k00_vectors.npy`, `M0_k00_energies.npy`, `M0_k00_spectrum.json`, `M0_k00_measurements.json`: selected columns, energies, original residuals, source Gram and full complex C4 action.
- **[O4]** Same original workspace: `finite_H_results.json`, `finite_H_results.tsv`, `accuracy_summary.json`, `coordinate_character_counts.json`: retained original spectral-coverage context. Exact reused physical indices and coordinate map are `retained/inquiry-0006/workspace/M0_indices.npy` and `k00_coordinates.npz`.
- **[G]** Granted maintained source under `autotqft-source/prototype/autotqft/`: numerical `README.md`, `ed-research.md`, `entanglement.md`, `resource-requirements.md`, `mes.py`, `vectors.py`, `schmidt.py`, `basis.py`, `modular.py`; lattice `geometry.py`. These define numerical conventions, not the missing physical modular premises.

### New completed records (relative to this workspace)

- **[R1]** `saved_input_audit.json`, produced by `audit_saved_inputs.py`: exact-file hash bindings, physical basis, selected-source observations and C4 values.
- **[R2]** `cut_geometry.json`, `expansion_checks.json`: actual factors, complements, continuous embeddings, orientation/intersection and expansion Grams.
- **[R3]** `search_initial_coefficients.json`, `row_search.json`, `column_search.json`: every native search attempt, coefficients, QR maps, Grams, overlaps and direct checks. Implementation: `contract_two_cuts.py`.
- **[R4]** `row_independent_contraction.json`, `column_independent_contraction.json`: independent contraction, quartic/Bloch coefficients and SVD checks. Cross-RDM arrays remain at `row_cross_rdm_blocks.npz`, `column_cross_rdm_blocks.npz`.
- **[R5]** `row_landscape.json`, `column_landscape.json`: all small-array stationary-search attempts, extrema, curvatures and full coefficients. Implementation: `analyze_two_cuts.py`.
- **[R6]** `two_cut_overlap_analysis.json`, `finite_observable_summary.json`, `entropy_candidates.tsv`: raw complex matrices, all candidate cross-overlaps, magnitudes, anchor phases, C4 matching and sensitivity. Summary implementation: `summarize_observations.py`.
- **[R7]** `third_cut_decision.md`: explicit geometry-based decision not to contract a third cut.
- **[R8]** `dehn_twist_plan.md`: conditional term-complete future construction, validation gap, endpoint convention and finite initial workload; not an executed path result.

Original numerical arrays remain unchanged at their granted paths. No historical helper entrypoint was executed. All new jobs completed; no further research is scheduled by this assessment.
