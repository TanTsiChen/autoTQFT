# Full-H relaxation of the plaquette bilinear at λ=1
## Identity-periodic 3×3 spin-(3/2,1/2) bilayer

### Assessment

The numerical low-energy organization is **singlet-first, with a lowest K=0 pair**, rather than a magnetic state overtaking it. The lowest state has total spin S=0 and active C4 eigenvalue **+i**; the next has S=0 and C4=−i. Their width is **0.018491012 E0**, and the separation from the upper member to the next, axis-momentum singlet is **0.095271312 E0**. The lowest triplet lies **0.205052758 E0** above the lowest singlet. Independent cold M=1 searches reproduce the magnetic competitors found in M=0. [R3–R5]

The old product-span calculation remains qualitatively informative about nonuniform spatial exchange, but **does not predict the relaxed ordering or binding**. Full-H relaxation reverses the old +i/−i ordering, produces appreciably stronger interlayer binding, and gives nonzero spatial action where a historical total-momentum compression was zero. This is not an adiabatic identification of old and new eigenbranches. [O3,R4,R5]

These statements have numerical lowest-index support, not rigorous spectral enclosure. They concern this finite torus and this coupling only; they establish neither bulk magnetic order nor a topological phase.

## 1. Physical definition and implementation

All energies below are in E0 units. The Hamiltonian solved was

\[
H/E_0=\sum_{\rm NN}\mathbf S_i\cdot\mathbf S_j
+\tfrac12\sum_{\rm NNN}\mathbf S_i\cdot\mathbf S_j
+\tfrac3{20}\sum_T\chi_S
+\sum_{\rm NN}\mathbf s_i\cdot\mathbf s_j
+\sum_T\chi_s+V,
\qquad
V=\tfrac1{16}\sum_p\Big(\sum_{i\in p}\mathbf S_i\Big)\cdot
\Big(\sum_{j\in p}\mathbf s_j\Big).
\]

The periods are (3,0),(0,3), with identity periodic boundaries, zero field, and exactly `{"charges":[]}`. Each rung retains all eight states. The physical dimension is 8^9=134,217,728; tensor factors are ordered y, x, A, B, with descending local m and bosonic parities. There is no rung, layer-spin, singlet, or historical-parent projection. M=0 and M=1 are computational coordinates, not physical ensemble constraints. [O1,R1]

The four clockwise triangles per lifted square (a,b,c,d) remain (a,c,b), (a,d,c), (a,d,b), (b,d,c). All original occurrence multiplicities and the whole-square rule for the new interaction are preserved, including all sixteen A/B corner pairs and same-rung pairs. The torus has 18 NN bonds per layer, 18 A-layer NNN bonds, 36 triangles per layer, and 9 squares: 1,026 Cartesian occurrences altogether. No old mixed interaction, counterterm, or subtraction of V0 was included.

Only the supplied mechanical reference's instance shape was changed from 4×4 to 3×3. The resulting `model_lambda1_3x3.json` exactly matches the granted historical measurement definition, SHA-256 `7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97`. This equality establishes the definition, not solver correctness. All manifest hashes and byte counts matched. [R1]

The new action was assembled from the current explicit Cartesian model using maintained lattice interpretation and numerical product-row primitives. Conserved ladder-product forms were checked against complete small-support Cartesian matrices; the maximum difference was 2.78×10^−17. Complete occurrence sets preserve translations and proper C4 rotation. Local SU(2) commutator defects were at most 2.22×10^−16. Independent explicit Cartesian row evaluations, whole-square pair-kernel construction, random Hermiticity tests, and a C4/action commutator test checked the implementation beyond model equality. The sampled Cartesian-action discrepancies were at most 1.40×10^−17. These are proportionate implementation checks, not an independent dense diagonalization. [R1,R2]

The exact supplied magnetization indices and translation maps were reused, never regenerated. Charge checks, isometry/phase checks, and independent integer translation-character counts agree with their complete block dimensions:

| Computational block | K=00 | Axis representative K=10 | Diagonal representative K=11 |
|---|---:|---:|---:|
| M=0 | 1,596,620 | 1,596,528 | 1,596,528 |
| M=1 | 1,541,580 | 1,541,580 | 1,541,580 |

M=0 contains a component of every allowed integer-S multiplet; M=1 contains every S≥1 multiplet. Checked C4 symmetry relates the four axis momenta and separately the four diagonal momenta, so these three representatives cover all nine momenta. [R2]

## 2. Returned spectrum and spatial labels

Momentum coordinates are integers modulo three, with active translation eigenvalues exp(+2πikμ/3). C4 means the active rotation (x,y)→(−y,x). A nonzero-momentum ray is not simultaneously assigned a C4 eigenvalue: rotation moves it around its four-member momentum star. “Star size” below is spatial multiplicity; a spin-S multiplet additionally has 2S+1 components.

The table gives the M=0 returns through the common numerical coverage frontier. ΔE is measured from the lowest returned energy, −29.449753241745466. [R3–R5]

| Momentum/star | E/E0 | ΔE/E0 | S | C4 at K=0 | Star size |
|---|---:|---:|---:|:---:|---:|
| 00 | −29.449753242 | 0 | 0 | +i | 1 |
| 00 | −29.431262230 | 0.018491012 | 0 | −i | 1 |
| Axis | −29.335990918 | 0.113762324 | 0 | — | 4 |
| Axis | −29.321212394 | 0.128540848 | 0 | — | 4 |
| Diagonal | −29.307291262 | 0.142461980 | 0 | — | 4 |
| 00 | −29.244700483 | 0.205052758 | 1 | −1 | 1 |
| 00 | −29.225700085 | 0.224053157 | 1 | +1 | 1 |
| Diagonal | −29.200890181 | 0.248863060 | 1 | — | 4 |
| Axis | −29.199023564 | 0.250729678 | 1 | — | 4 |
| Axis | −29.186265202 | 0.263488040 | 1 | — | 4 |

Additional accurate M=0 returns are a K=00, C4=+1 singlet at −29.185110671, and diagonal-star singlets at −29.137456372 and −29.054020963. They are outside the common frontier and do not complete the global spectrum at those higher energies. Their actual measurements are retained rather than discarded. The second M=1 diagonal root is a triplet at −28.986651116; it lies beyond the returned M=0 window, so absence of a saved M=0 partner is not a discrepancy.

### Widths and external separations

- **Lowest K=0 pair:** width 0.018491012; external separation 0.095271312, measured from its upper member to the next singlet. The lowest state is numerically nondegenerate; C4 alone does not enforce +i/−i degeneracy.
- **All singlets preceding the first magnetic multiplet:** 2+8+4=14 rays after including momentum stars. Their width is 0.142461980; the separation from their highest member to the first triplet is 0.062590779. The width exceeds that external separation. Thus “fourteen singlets below magnetism” is a descriptive ordering, not evidence for a uniformly quasi-degenerate fourteen-dimensional manifold.
- **Lowest magnetic competitors:** the first two triplets are at K=0 with C4=−1,+1. Their separation is 0.019000399, followed by a 0.024809903 separation to the lowest diagonal-star triplet. The diagonal and axis magnetic minima are themselves separated by 0.001866617.

No manifold rank or degeneracy was imposed to obtain these descriptions. [R5]

## 3. What relaxation changes relative to the recorded span

The historical source energies sum to −29.181446387915738. Its smallest recorded V compression was −0.213096781743, in a K=0, C4=−i singlet; the nearby +i singlet had V=−0.212233446791. The full-H lowest pair instead orders **+i below −i**, with a much larger opposite splitting. Same labels do not prove same eigenbranches or parent membership. [O2,O3]

Measured components of the actual new states are:

| State | ⟨HA/E0⟩ | ⟨HB/E0⟩ | ⟨V⟩ |
|---|---:|---:|---:|
| Lowest singlet, +i | −23.353285784 | −5.772362931 | −0.324104527 |
| Second singlet, −i | −23.363801314 | −5.779796117 | −0.287664799 |
| Lowest triplet, −1 | −23.354789047 | −5.776764907 | −0.113146529 |

The lowest state's mother-energy expectations exceed the respective **recorded source values** by 0.032532204 and 0.023265469, while its interlayer expectation is substantially more negative than the historical compressed minimum. A normalized state confined to that recorded approximate span cannot reproduce ⟨V⟩=−0.324104527, within the documented numerical accuracy of that compression. This establishes the inadequacy of confinement to that span; it does **not** measure a parent-overlap probability or distance to an unknown exact ground projector.

The historical source-energy sum plus minimum compression is −29.394543170. The new lowest energy is lower by 0.055210072. This is a comparison with a frozen approximate source-frame estimate, not a controlled finite-λ prediction or an eigenbranch slope.

The ground state's centered action norms are σ(HA/E0)=0.211876, σ(HB/E0)=0.223657, and σ(V)=0.401763. These are physical operator fluctuations, not numerical uncertainties of their means. They coexist with a total-H residual below 10^−8. Both layer-spin means are ⟨SA,tot²⟩=⟨SB,tot²⟩=0.772741519, with variance 0.068113792, rather than a pure layer spin-1/2 eigenstate. The on-rung correlation also implies appreciable weights in both allowed rung sectors: approximately 0.547345 for J=1 and 0.452655 for J=2. No rung projection was made. [R4,R5]

### Uniform and spatial exchange

For interpretation only, write
\[
V_0=\mathbf S_{A,\mathrm{tot}}\cdot\mathbf S_{B,\mathrm{tot}}/9,
\qquad V_\perp=V-V_0.
\]
Both terms remain in the physical H. With the per-rung structure factor defined below,
\[
\langle V\rangle=\sum_q\cos^2(q_x/2)\cos^2(q_y/2)\,S_{AB}(q).
\]
Here **internal transfer q is not total state momentum K**.

| Actual state | Uniform contribution | Nonzero axis-q contribution | Diagonal-q contribution |
|---|---:|---:|---:|
| Lowest singlet | −0.085860169 | −0.066296854 | −0.171947504 |
| Second singlet | −0.084763373 | −0.053021882 | −0.149879544 |
| Lowest triplet | +0.023889760 | −0.057372810 | −0.079663480 |

Thus the ground-state nonuniform contribution is −0.238244358, stronger than its uniform contribution, and diagonal internal transfers remain important. This qualitative feature of the old spatial account survives relaxation. Historical compressed Frobenius norms and these state expectations are different quantities and should not be compared as percentages of the same observable.

A particularly direct change is the lowest **total-diagonal-K singlet**: its actual ⟨Vperp⟩ is −0.089019452, despite zero Vperp in the old compression at that total momentum. A zero compression never implied absent full-space action. [O3,R4,R5]

## 4. Magnetic competition and correlations

The lowest triplet gains about 0.005905 in combined mother energy relative to the lowest singlet, but receives 0.210958 less interlayer binding, leaving the 0.205053 excitation gap. Both the uniform total-spin contribution and nonuniform spatial exchange matter; V0 alone does not account for the gap. The independently obtained M=1 minima occur at K=0, diagonal, and axis with gaps 0.205052758, 0.248863060, and 0.250729678, respectively. All six M=1 returned states are S=1. No higher-spin state was found below these magnetic minima, subject to the numerical index limitation below.

For actual-state scalar magnetic correlations, the convention is
\[
C_{XY}(r)=\tfrac19\sum_i\langle\mathbf J_X(i)\cdot\mathbf J_Y(i+r)\rangle,
\qquad S_{XY}(q)=\sum_r e^{iq\cdot r}C_{XY}(r).
\]
No disconnected part was subtracted. The ground state's nearest-neighbour correlations are approximately −1.263281 for AA and −0.175013 for BB; diagonal correlations are +0.347246 and +0.008978. Its AB correlations are −0.344690 on-rung, +0.135936 at axial separations, and −0.071228 at diagonal separations.

Ground-state Fourier values below are explicitly averaged over each nonzero q-star; the raw individual values and numerical anisotropies remain saved.

| Per-rung structure factor | q=0 | Axis q | Diagonal q |
|---|---:|---:|---:|
| AA | 0.085860 | 1.792227 | 6.623808 |
| BB | 0.085860 | 0.557032 | 1.109003 |
| AB | −0.085860 | −0.066297 | −0.687790 |
| Total, AA+BB+2 Re AB | ≈0 | 2.216665 | 6.357231 |

The finite-grid antiferromagnetic pattern is broadly similar to the **recorded frame-averaged controls**, whose AA/BB diagonal-q values were 6.642285/1.112533 and NN correlations −1.269650/−0.176400. The derived mean clockwise chiralities are −0.692489 (A) and −0.072837 (B), compared with recorded means −0.686845 and −0.072790. New chiralities here are obtained by subtracting measured exchange energy from mother energy and dividing by the 36 triangle occurrences, not by separately measuring every triangle.

These comparisons concern different finite density matrices, not a tracked response of an exact parent ground space. Short-range AF correlations and a finite singlet–triplet gap on a 3×3 torus neither establish nor exclude thermodynamic magnetic order. The grid contains no π momentum. [O2,R4,R5]

## 5. Accuracy, coverage, and stopping decision

The searches used maintained complex128/float64 matrix-free generalized Davidson, SLEPc 3.25.1 / PETSc 3.25.4, with absolute residual target 10^−8, no preconditioner, and fresh random starts. The three M=0 searches initially requested six roots each (basis limit 96), then deliberately returned useful converged prefixes. Independent M=1 searches requested two roots each (basis limit 64), with different starts and no retained M=0 columns. There was no old endpoint replay or precision ladder. [R3,R6]

| Search | Requested | Returned | Final iterations | H actions |
|---|---:|---:|---:|---:|
| M0, 00 | 6 | 5 | 300 | 1642 |
| M0, 10 | 6 | 4 | 288 | 1583 |
| M0, 11 | 6 | 4 | 265 | 1451 |
| M1, 00 | 2 | 2 | 180 | 346 |
| M1, 10 | 2 | 2 | 183 | 352 |
| M1, 11 | 2 | 2 | 199 | 384 |

The M=0 native safe stops were scientific coverage choices: the retained roots already resolved the lowest singlets and their magnetic exterior, whereas unreturned higher targets were unnecessary for this question. One additional K=0 root converged before its stop checkpoint and was retained. No unconverged Ritz candidate was promoted to a measured level.

Across all 19 returned computational rays:

- Maximum recomputed absolute H residual: **9.95×10^−9 E0**.
- Maximum Gram Frobenius defect: **6.63×10^−15**; independently accumulated norm-squared defect: **1.03×10^−13**.
- Maximum full S² eigenray residual: **2.01×10^−8**.
- Maximum translation eigenray residual: **1.50×10^−16**; compatible K=0 C4 residual: **5.57×10^−9**.
- Energy-part sum discrepancy: **4.60×10^−12 E0**; Fourier/direct V discrepancy: **4.42×10^−14**; correlation/direct total-spin consistency: **4.85×10^−12**.

For the five magnetic levels present in both M windows, energies agree within 1.89×10^−13, scalar means within 1.19×10^−10, and real-space correlations within 9.37×10^−10. K=0 C4 labels also agree. This is an independence/consistency check, not an improved certified error bar. [R5]

**Basis completeness and eigenvalue-index coverage are different.** The symmetry-block dimensions and unprojected physical space are checked. The cold smallest-energy searches, all three momentum stars, converged exterior roots, resolved spin labels, and independent magnetic searches provide adequate numerical support for the low-energy organization described here. The common M=0 returned frontier is −29.186265202, above the singlet group and the first magnetic competitors. Nevertheless, no inertia calculation, interval bound, or other rigorous certificate excludes an omitted lower eigenvalue. In particular, M=1 independently checks magnetic indexing, not the singlet catalogue. Residuals alone certify proximity to some spectrum, not lowest-index membership or distance to an exact eigenstate without isolation assumptions. Extra stored digits document observations.

A text-only postprocessing attempt encountered a Python list/array conversion error after writing the combined spectrum summary. A separate corrected text analysis completed; no eigensolve or state measurement failed or was repeated for that reason. All original scientific arrays and records were preserved.

## 6. Historical and physical limits

The historical A frame's maximum H residual remains 7.43×10^−10, and its lowest-root coverage was incomplete: eight roots had been returned in each 3,364-dimensional representative M=1/2 block. The corresponding B blocks had all fourteen roots, with frame residuals up to 6.68×10^−15. These facts do not make the 64 product directions an exhaustive mother ground projector. This work neither improved nor completed that old catalogue. [O2,O3]

No old physical-state arrays or parent overlaps were reconstructed. The full-H observations show relaxation beyond the recorded compression, but do not quantify its weight or identify adiabatic branches. Only λ=1 and this geometry were solved. There was no coupling/sign scan, additional size, susceptibility, entropy/modular extraction, or phase-identification campaign.

If stronger conclusions were separately needed, useful missing evidence would be rigorous or additional independent singlet-index certification at this point, and separately authorized finite-size/coupling information for bulk claims. Neither is scheduled here. The scoped numerical assessment is complete.

## Sources and retained records

All new filenames below are relative to `retained/inquiry-0020/workspace`.

**Original sources**

- **[O1]** `retained/inquiry-0020/inputs/{model.json,physical_conditions.json,question.json}`: physical definition, scope, and exact artifact manifest. Numerical guidance and maintained implementation: `autotqft-source/prototype/autotqft/{numerical,lattice}`, including `numerical/README.md`, `ed-research.md`, `resource-requirements.md`, `ed.py`, `slepc_solver.py`, and `product_rows.py`.
- **[O2]** Granted original `retained/inquiry-0001/workspace/{model_3x3_g0.json,physical_conditions.json,control_spectra.json,control_layer_A_model.json,control_layer_B_model.json}` and `retained/inquiry-0004/workspace/{parent_projector_provenance.json,matching_control_summary.json}`. Control numerical statements above retain their original scope.
- **[O3]** Granted historical `retained/inquiry-0019/workspace/{report.md,measurement_definition_3x3.json,projected_operator_results.json,interpreted_bilinear_results.json,assembly_and_symmetry_checks.json,inherited_accuracy_and_coverage.json,labelled_K00_results.tsv}`. These describe the recorded compression, not prior finite-H states.

**New completed evidence**

- **[R1]** `model_lambda1_3x3.json`, `definition_audit.json`: exact instance, counts, checks, and original-file hash bindings.
- **[R2]** `action_validation.json`, `M1_action_validation.json`, `coordinate_character_counts.json`: reused-coordinate and new-action tests. Original M0 indices/maps remain in inquiry 0006; M1 indices/maps remain in inquiry 0012, at the exact paths recorded in R1/R3.
- **[R3]** `M0_k00_spectrum.json`, `M0_k10_spectrum.json`, `M0_k11_spectrum.json`, `M1_k00_spectrum.json`, `M1_k10_spectrum.json`, `M1_k11_spectrum.json`: energies, residual arrays, Gram matrices, requested/returned counts, solver diagnostics, starts, and array locators.
- **[R4]** The six corresponding `M0_k00_measurements.json`, `M0_k10_measurements.json`, `M0_k11_measurements.json`, `M1_k00_measurements.json`, `M1_k10_measurements.json`, `M1_k11_measurements.json`: actual-state spin/spatial actions, component fluctuations, complete scalar correlations and Fourier decompositions.
- **[R5]** `finite_H_results.tsv`, `finite_H_results.json`, `accuracy_summary.json`, `physical_comparison.json`: combined observations and explicit derived comparisons. The combined JSON records nearest same-spin M0 energies even outside the matching window; `accuracy_summary.json` explicitly marks the second M1 diagonal root as unmatched, not discrepant.
- **[R6]** Implementation: `bilinear_common.py`, `audit_action.py`, `audit_M1_action.py`, `coordinate_counts.py`, the six `solve_M0_00.py`/`solve_M0_10.py`/`solve_M0_11.py`/`solve_M1_00.py`/`solve_M1_10.py`/`solve_M1_11.py` entrypoints, and `measure_states.py`. Text analysis uses `summarize_results.py`, `final_analysis.py` (completed combined-summary phase), and corrected `complete_finite_analysis.py`.

Numerical arrays stay at `M0_k00_vectors.npy`, `M0_k10_vectors.npy`, `M0_k11_vectors.npy`, `M1_k00_vectors.npy`, `M1_k10_vectors.npy`, `M1_k11_vectors.npy`, with corresponding `_energies.npy` files. Their expansion into the physical space is `psi[indices[p]] = amplitudes[p] * vectors[columns[p]]`, with invalid coordinate columns zero. Mutable progress and stop files are not scientific result records.
