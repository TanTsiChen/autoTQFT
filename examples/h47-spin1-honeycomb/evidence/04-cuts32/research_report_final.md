# Fixed-torus coherent entanglement: winding, width and termination

## Assessment

**Coherent entanglement interference persists on every tested partition, but a cut-independent set of entropy-favored rays is not established.** Narrowing the original strip preserves its two favored directions extremely well. Changing its boundary termination preserves an approximately corresponding pair but **reverses their entropy ordering**. A physically inequivalent winding partition produces appreciably nonorthogonal minima and different overlaps. These changes are much larger than the measured numerical uncertainties.

The favored phases track the independently measured **local bond/nematic action** and which nearest-neighbor bonds cross the boundary. This is positive finite-system information about the retained space, not a demonstration of spontaneous nematic order or a universal modular matrix. [3–5]

## 1. Unchanged physical problem and inherited qualifications

The actual system is the **periodic 4×4-cell, 32-site honeycomb torus**, with periods (4,0),(0,4), primitive vectors a1=(√3/2,3/2), a2=(−√3/2,3/2), and A=(0,0), B=(0,1). Parameters remain

    t1=1, t2=3/5, t3=−29/50, phi=2π/5, h=23/10, U=V=0.

Each site has the full ordinary, ungraded C³ basis. The lowering operator B=S−/√2 has both nonzero amplitudes equal to one. The Hamiltonian retains hΣn, every supplied D1/D2/D3 hopping occurrence and its adjoint: 192 forward hoppings plus 192 adjoints. Nothing was replaced by canonical-boson, hard-core, band-projected or minimum-image dynamics. Physical conditions are **charges=[]**. Only the spatial partition changes. The question's explicit 4×4 instance overrides the family's 3×3 starting sample in model.json. [1]

The input audit found exact JSON equality with the retained 4×4 instance and verified all supplied history/state byte bindings. Original arrays were read in place, not copied or overwritten. The earlier numerical assessment supports a two-level window at

    E0 = −0.7567377527844457,
    E1 = −0.7505614454102130,

both in computational N=8, momentum (0,0). N=8 is **not an imposed physical filling**. The inherited unrestricted exterior separation above E1 is approximately 0.06345651; the neutral exterior separation is approximately 0.23689225. These assignments retain the original all-charge bounds and numerical lowest-index qualifications. They are not formal many-body interval/inertia certificates. Small residuals alone do not establish those indices. No charge search or energy solve was repeated. [2]

The original pair has physical residuals about 8.8×10⁻⁹. A fresh read-only comparison with the independently computed retained pair gives phase-aligned ray differences 8.16×10⁻⁹ and 7.65×10⁻⁹, and direct subspace difference 1.12×10⁻⁸. The cleaner ED pair, rather than approximate MPS endpoints, supplies the present coherent frame. [3]

## 2. Actual spatial partitions

Factor index is **i=2(4y+x)+s**, with s=0 for A and s=1 for B; coordinates below are modulo four. Every region and its complement is connected on the nearest-neighbor honeycomb mesh and winds once along the stated cycle. All are bands with **two winding boundaries**, not disks. Exact factor lists, lifted boundary bonds, continuum-band definitions and symmetry checks are retained in `cut_definitions.json`. [1,3]

| Label | Region, all x unless otherwise stated | Winding cycle | Sites | Boundary length, each | Region/complement normal widths | Crossing D1,D2,D3 occurrences |
|---|---|---:|---:|---:|---:|---:|
|strip16|A,B at y=0,1|(1,0)|16|4√3|3 / 3|8,32,24|
|strip8|A,B at y=0|(1,0)|8|4√3|1.5 / 4.5|8,32,24|
|termination16|A at y=0,1; B at y=3,0|(1,0)|16|4√3|3 / 3|16,32,16|
|diagonal16|A,B where (x−y) mod 4 is 0 or 1|(1,1)|16|12|√3 / √3|16,64,32|
|rotated16|Physical C3 image of strip16|(−1,1)|16|4√3|3 / 3|8,32,24|

Widths refer to the explicitly chosen continuum boundaries in intersite gaps, not a measured correlation length. Crossing counts count forward occurrences once; their adjoints remain present.

* **Width test:** strip8 is genuinely narrower, not a translated/complementary half-strip.
* **Termination test:** termination16 has the same winding and nominal width as strip16 but changes the microscopic termination. The original boundaries leave boundary sites with two internal nearest neighbors; the changed termination has boundary sites with one internal nearest neighbor. Its doubled D1 crossing count rules out equivalence by a lattice isometry or complement exchange.
* **Inequivalent winding:** diagonal16 has a different cycle length and crossing geometry, so it is not a spatial rotation of strip16. Its exact index list is `[0,1,2,3,10,11,12,13,20,21,22,23,24,25,30,31]`.
* **Symmetry control only:** C3 maps A(x,y)→A(−x−y,x), B(x,y)→B(−x−y−1,x). The independently contracted rotated16 indices are `[0,5,6,7,11,12,13,14,17,18,19,20,24,25,26,31]`. This control is not counted as an independent width/termination test.

The original and narrow index lists are respectively 0…15 and 0…7; termination16 is `[0,1,2,3,4,5,6,7,8,10,12,14,25,27,29,31]`.

**Geometric limitation:** these are informative microscopic comparisons, not well-separated bulk-boundary limits. The inequivalent band is only √3 wide, and the narrow strip only 1.5, while physical hopping reaches distance 2. Even the width-3 half-strip has no demonstrated separation large compared with the correlation length. This limits universal interpretation, not the validity of the finite entropies.

## 3. Measurement and accuracy

All new contractions use **complex128, all 49,721,892 N=8 configurations, and no Schmidt truncation**. For each partition, complete charge-block coefficient matrices determine

    T_abcd = Σ_q Tr(M_a M_b† M_c M_d†),
    S2(c) = −log[Σ_abcd c_a c_b* c_c c_d* T_abcd / (c†Gc)²].

The streamed mapping avoids constructing a large generic support graph. It was checked against the public `vectors.schmidt_blocks` and `vectors.entropy` operations on random complex, full-C³ N=2 arrays on the same 32 sites; this is an algorithm check, not a transferred N=2 spectrum. The original-strip coefficients reproduce the saved coefficients exactly. Production coherent-purity checks agree within 7.8×10⁻¹⁷; primary physical Grams differ from identity by less than 10⁻¹⁵. [3]

The purity is a quadratic function of the unit Bloch vector of the **entire retained two-dimensional space**. Both minimization and maximization used 518 starts, followed by stationarity refinement and tangent-curvature checks. Each cut yielded two entropy minima, one maximum and one saddle; no minimum count or orthogonality was imposed. Positive Lagrange-multiplier margins relative to the quadratic's extreme eigenvalues support the reported global extrema numerically. This is not an interval-arithmetic proof of stationary-point completeness. The full sphere here means CP¹ of the retained pair, not the full many-body Hilbert space. [4]

Further checks:

* Independent direct rotated-cut tensor versus symmetry transport: maximum difference **4.39×10⁻¹¹**. The inherited C3 subspace leakage is 8.63×10⁻⁹.
* Repeating the inequivalent-cut contraction with the independent retained pair changes tensor entries by at most **8.35×10⁻¹²**, the two minimum entropies by at most **7.65×10⁻¹⁰**, and their phase-aligned coefficient directions by at most **2.92×10⁻⁹**.
* The measured basis difference supplies a conservative all-ray continuity comparison between the two retained preparations: about **5.4×10⁻⁷ to 5.2×10⁻⁶ nats**, depending on cut. This is not a rigorous error bound relative to unknown exact eigenstates or a test against shared-method bias.

No new reliability problem was found. Numerical precision, inherited spectral-index uncertainty and finite physical geometry remain distinct limitations.

## 4. Full retained-space entropy landscapes

All values are **Renyi-2 entropies in nats**. Minimum 0 is global; minimum 1 is only local. The overlap column is the magnitude of their raw mutual Gram offdiagonal. [4]

| Cut | S2 minimum 0 | S2 minimum 1 | Full-space S2 maximum | Maximum−minimum | Mutual overlap magnitude |
|---|---:|---:|---:|---:|---:|
|strip16|2.07462313|2.42555890|2.93732079|0.86269766|0.00424737|
|strip8|2.04401331|2.38539705|2.74568435|0.70167104|0.00390075|
|termination16|3.31454178|3.32192436|3.94346632|0.62892453|0.00795618|
|diagonal16|4.75160403|4.77941525|5.00817648|0.25657245|0.10947663|
|rotated16|2.07462313|2.42555890|2.93732079|0.86269766|0.00424737|

The original eigenray entropies are 2.47462724 and 2.78544204; the diagonal-cut values are 4.87886395 and 4.93921784. Thus coherent optimization matters on both cuts. The minima remain unequal, and diagonal16's approximately 0.1095 mutual overlap is real finite nonorthogonality, not optimizer noise.

**Restricted scans are different:** at equal eigenray weights the original-strip phase range is only 2.26371091…2.92844201, and the diagonal-cut range 4.78004311…4.97003042. These are not full-space extrema. Likewise, the equal incoherent mixture has diagonal-cut reduced S2=5.18184155, above the largest pure-state value in the retained space. That reduced-mixture entropy is not pure-state bipartite entanglement. Complete phase-scan and mixture records are retained separately. [4]

## 5. Stability of the actual rays

Below, rows are strip16 minima and columns are the other cut's minima, **each ordered by its own entropy**. These are magnitudes of measured raw overlaps, not squared fidelities or fitted unitary matrices:

    strip16† strip8       = [[0.99999120, 0.00029334],
                            [0.00005329, 0.99999218]]

    strip16† termination16 = [[0.00173966, 0.99995299],
                              [0.99998208, 0.01394286]]

    strip16† diagonal16  = [[0.75171926, 0.71618482],
                            [0.65755950, 0.70009079]].

The width test therefore preserves both directions to overlap above 0.99999. The termination test retains a nearly corresponding pair **after exchanging their entropy order**, but the two global minima overlap only 0.00173966. The changed termination's entropy preference is small, 0.00738257 nats, yet well resolved compared with the measured errors. The inequivalent winding does not preserve the original rays. [4]

There is useful additional structure: diagonal16 minima overlap the *oppositely ordered* rotated16 minima by 0.99480851 and 0.99999385. Thus geometric inequivalence does not make all favored directions unrelated; the preferred bond/nematic axes still organize them. However, their ordering, polar weights, nonorthogonality and entropy contrasts change.

`cross_cut_comparisons.json` retains **all complex cross-overlaps**, and each landscape retains the complex minimum Gram and original-frame coefficients. For example, the unfitted strip16-bra/diagonal16-ket matrix is

    [[ 0.67588547−0.32902989i, 0.69406246+0.17662957i],
     [−0.12376281+0.64580745i, 0.60822596−0.34668185i]].

All these frames lie in the same retained space by construction. Nonorthogonality must not be relabeled subspace leakage, and changing coordinates must not be relabeled stability of individual rays. No orthogonalization, polar-unitary repair, anyon labeling or desired-matrix fit was applied.

## 6. Relation to measured bond/nematic action

Let b0,b1,b2 denote the uniform per-cell physical D1 bond energies in directions (0,0),(−1,0),(0,−1). The reused coherent operators are

    Nx = b0 − (b1+b2)/2,
    Ny = √3(b1−b2)/2.

Their projected eigenvalue half-width is approximately 0.01095373. In the original energy frame, `(Nx)01=−0.00662739718−0.00872133728i` and `(Ny)01≈−i(Nx)01`; their diagonal expectations are near zero. Consequently, the energy/symmetry rays have negligible nematic mean while coherent combinations need not. These are previously measured matrices for the identical Hamiltonian and states, not inferred from entropy. [5]

A non-fitted comparison fixes an anisotropy operator from the cut itself: weights are proportional to the D1 crossing counts minus their mean. The global entropy minima have positive expectation along this geometric anisotropy, whereas the secondary minima have the opposite sign. The global minima's nematic expectations are:

| Cut | ⟨Nx⟩ | ⟨Ny⟩ | Nematic angle |
|---|---:|---:|---:|
|strip16|−0.00442502|−0.00766435|−120°|
|strip8|−0.00445193|−0.00771097|−120°|
|termination16|+0.00441376|+0.00764486|+60°|
|diagonal16|−0.01001171|approximately 0|180°|
|rotated16|+0.00885003|approximately 0|0°|

The secondary minima point oppositely, with unequal magnitudes. Each global minimum has **less-negative crossing D1 bond energy than its secondary minimum**. For example, strip16 gives −0.27512510 versus −0.28097879 per crossing D1 bond; termination16 gives −0.27205043 versus −0.28401230. The entropy preference therefore follows a weaker-crossing-bond anisotropy in this measured set. [4,5]

This does **not** make an entropy minimum an exact nematic eigenray: squared overlaps with the positive eigenray of the cut-defined anisotropy are only about 0.903–0.957. Nonzero population imbalance in the energy basis remains important. Nor does this association prove that nearest-neighbor bonds alone determine the entropy; all physical amplitudes and longer-range interactions were retained.

The measured coherent bond sensitivity provides a concrete local contribution to the finite entanglement structure. It does not establish thermodynamic symmetry breaking: the finite energy rays are distinct C3 eigenrays, and no size scaling or symmetry-breaking limit was taken. Conversely, approximately scalar projected density is insufficient to claim local indistinguishability when the measured bond operators are non-scalar.

## 7. Resolved scope and missing physical evidence

The requested fixed-size comparisons were performed: an independently evaluated inequivalent winding cut, a genuine width change, a genuine termination change, and a separately identified symmetry control. Raw minima, unequal entropies, nonorthogonal Grams, complex cross-overlaps and uncertainty checks are preserved.

What remains unsupported is a **universal interpretation** of these rays. The cut-dependent contrasts and termination-dependent ordering cannot simply be converted into a quantum dimension or modular matrix. Two entropy minima are not, by themselves, two orthogonal topological sectors. These limitations do not reject a thermodynamic phase; this torus lacks demonstrated bulk boundary separation.

Useful distinguishing evidence would be scaling of coherent local bond action and entropy-ray stability with genuinely separated boundaries, together with the low-window spectrum; a weak conjugate nematic-field study could test the local competing explanation. If entropy-order-independent identification is intended, a separately optimized von Neumann comparison would test that additional premise. Appropriate modular data would additionally require justified oriented cycles, sufficiently stable physical frames and labeling assumptions. Rigorous lowest-index certification would address a different, inherited numerical limitation.

No larger-size campaign, new charge search, new MPS optimization or von Neumann-minimum search was undertaken: the first three are outside this focused task, and S2 was chosen to match and extend the retained coherent analysis exactly. No capacity failure or unperformed calculation is used as physical counterevidence. This assessment ends the present research; no further work is scheduled.

## Sources and reproducibility

`O` below denotes the supplied read-only original scientific workspace:

`data/03-charge32`.

1. Supplied `inputs/model.json`, `physical_conditions.json`, `question.json`, `matching-blind-history.json`, `original-state-bindings.json`; new `input_state_audit.json`, `instance_44.json`, `cut_definitions.json`. The input bundle is `data/04-cuts32/inputs`.
2. **Inherited spectral evidence:** `O/research_report_final.md`, `O/charge_coverage_final_assessment.md`, `O/charge_coverage_final_conditional.json`; `O/ed44/N8_gd3/summary.json`, `O/ed44/N8_independent_gd32_4/k00.json`, `O/independent_ED_comparisons_01.json`, `O/ed_action_checks.json`. Earlier pending-sector statements in historical intermediate notes are superseded by the original final assessment, not by a new solve here.
3. **New contraction/reuse evidence:** `retained_pair_recheck.json`, `cut_method_qualification.json`, `measured_strip16.json`, `measured_strip8.json`, `measured_termination16.json`, `measured_diagonal16.json`, `measured_rotated16.json`, `measured_diagonal16_independent.json`; original strip reference `O/cut44_k00_prefix16/definition.json` and `O/N8_physical_cut_interference.json`.
4. **New interpretation records:** `landscape_strip16.json`, `landscape_strip8.json`, `landscape_termination16.json`, `landscape_diagonal16.json`, `landscape_rotated16.json`, `landscape_diagonal16_independent.json`, `cross_cut_comparisons.json`, `cut_summary.tsv`, `assessment_records.json`, `assessment_observations.md`.
5. **Reused coherent physical probes:** `O/N8_k00_coherent.json`, `O/N8_k00_symmetry_order.json`, `O/coherent_probe_qualification.json`, `O/momentum_symmetry.json`; original method `O/coherent_probes_44.py`.

New reproducible methods: `01_audit_geometry.py`, `cut_tools.py`, its mapping-batch revision `cut_tools_v2.py`, `02_measure_cuts.py`, `03_analyze_landscapes.py`, `04_assessment_records.py`. The accepted numerical API's README, ED research and entanglement guidance were read; public physical-region and vector operations were used for geometry and qualification. Original numerical arrays remain at their bound original paths; the receipt contains completed text records only.
