# Unrestricted spin-one honeycomb: finite field selection and correlated low-energy evidence

## Assessment

The changed, unit/unit upper ladder **does support a correlated field-selected finite low-energy regime**. It does not reproduce the canonical-weight history. At the supplied 3×3 point the numerical unrestricted ground charge is **N=4**, with a ground doublet and a wider, complete nine-state neutral band. That band is not a ninefold ground degeneracy and is appreciably locally distinguishable.

An informative even-cell continuation, chosen because the first geometries selected different densities, gives a stronger candidate: on **4×3 cells the unrestricted ground charge is N=6**, and two low singlets are separated from the remaining neutral spectrum. Coherent local measurements, cut variation, entropy extrema and conditional three-cut interferometry supply positive finite evidence compatible with two-sector Abelian intrinsic order. They do **not** establish a thermodynamic phase, a unique anyon identification, chirality, or a measured Dehn-twist matrix. Ordinary kinetic and microscopic-symmetry effects remain important, especially on the smallest and odd-cell samples.

All physical charges are numerically resolved at h=2.3 on the four reported periodic seed-hopping samples, using exact algebraic bounds with explicitly qualified numerical spectral inputs. Central charge minima on 3×3 and 4×3 were bounded, not solved. This report closes a finite study, not the continuing research program.

## 1. Physical definition and action audit

The originals are `source_originals/question.json`, `source_originals/model.json` and `source_originals/physical_conditions.json`. Every site is the full ungraded C3, with n=0,1,2, m=n−1,

    B = |0><1| + |1><2|,   D=|2><2|,
    B†B=n−D,   [B,B†]=I−n,   B³=0.

Conditions remain `charges: []`. Charge and momentum sectors below are exact computational blocks, not physical projections. No local level or coefficient band was removed.

Use a1=(√3/2,3/2), a2=(−√3/2,3/2), A at R, B at R+(0,1), with factor order y,x,A/B. The literal source IDs are b0/b1. The cell area is +3√3/2. The directed displacement sets are

- D1: (0,0), (−1,0), (0,−1), from A to B;
- D2: (1,0), (−1,1), (0,−1), within each sublattice;
- D3: (−1,−1), (1,−1), (−1,1), from A to B.

Writing K=Σij T_ij B†_i B_j, each directed hopping has coefficient −t1, −t3 or −t2 exp(i ε_s φ), ε_A=+1, ε_B=−1, followed by exactly one adjoint. H=K+hN+UΣD+VΣ_D1 n_i n_j. Onsite and density terms are undoubled. For destination j and source i,

    J B†_j B_i + hc
      = Re(J)(Sx_j Sx_i+Sy_j Sy_i)
        + Im(J)(Sx_j Sy_i−Sy_j Sx_i).

The onsite expression is (U/2)Sz²+(h+U/2)Sz+hI; density products retain their fields and constants. Thus the periodic spin-balanced field is h=−U/2−3V. Coefficient conjugation alone is not spin time reversal.

The seed hoppings and field are exactly t1=1, t2=3/5, t3=−29/50, φ=2π/5, h=23/10, U=V=0, with identity seams. All lifted occurrences were retained, including folded parallel edges. For example, periodic 2×2 has 48 forward hopping occurrences but only 28 distinct unordered pairs; they were not deduplicated. Open y omits absent-endpoint words, leaving every remaining C3 intact.

**Independent checks:** local identities were exact; the spin-bilinear check differed by 2.2×10⁻¹⁶. Literal, interpreter-column and native actions on periodic/open 2×2 charge blocks agreed within 7.6×10⁻¹⁵. The U,V antiunitary scalar identity differed by 7.0×10⁻¹⁵. The counterclockwise D2 triangle products were 0.80901699±0.58778525i, as required by −exp(±3iφ); the six real nearest-neighbor signs give hexagon product +1. Reversing φ conjugated the tested actions. See `validation.json` and `honeycomb_tools.py`.

### History compatibility

Only matching N1 energies were reused from the selected canonical-weight honeycomb records, at 2×2, 3×2, 3×3 and 4×3. Native old/new N1 actions, geometry, energy offsets and analytic Bloch values were checked; no historical arrays or N≥2 spectra/bounds were transferred. The historical inquiry was still active, and its completed texts were treated as interim observations. The square study supplied no spectrum or phase assignment: its useful equal-ladder binding statement was independently rederived for this graph. Bindings and original record paths are in `compatible_N1_records.json`, `compatible_N1_43.json`, `N1_source_and_Bloch_audit.json` and `source_binding_v2.json`.

## 2. Numerical coverage and accuracy

| Instance | Direct physical-charge work | Remaining charge coverage |
|---|---|---|
| 2×2 torus, M=8 | Complete dense spectra N=2…8; N0 analytic, matching N1 reused | Exact spin antiunitary supplies N=9…16 |
| 3×2 torus, M=12 | All six momenta, N=2…12; complete blocks if dimension≤256, otherwise four low pairs | Antiunitary supplies N=13…24 |
| Supplied 3×3 torus, M=18 | All nine momenta, N=2…6; same dense/four-pair rule | Few-particle bounds and reflection cover every other charge at the stated field |
| 4×3 torus, M=24 | All twelve momenta, N=2…6; then one minimum per momentum at N=7 | Few-particle bounds and reflection cover every other charge at the stated field |
| Three 2×2 controls | Complete independent spectra through N=8, with compatible reuse where unchanged | Reflection supplies the upper half |

The controls are U=−3, t3=0, and open y, each separately changing only the stated seed parameter/boundary. No parameter or size grid was imposed.

The qualified `Hamiltonian.translations` coordinates and native SLEPc GD solver were used for iterative blocks, normally requesting four pairs at absolute residual tolerance 10⁻⁸ and maximum 800 iterations. Positive translations have eigenvalues exp(+2πik/L). Full physical columns were expanded and saved before measurement. The sum of momentum dimensions was checked against every charge dimension. The largest directly studied charge support was 1,621,224 at M=24,N=7; its blocks have dimension 135,102.

Group tolerance was 10⁻⁸. A returned neutral group is called complete only below the last-returned-energy guard of **every** incomplete momentum block, or within a fully diagonalized spectrum. The N7 one-pair calculation was for charge competition only: no complete N7 neutral multiplicity is claimed. Useful N4 and N6 windows below have exterior guards. The retained diagnostics contain no partial pair returns. Residuals were at or below the requested approximately 10⁻⁸ scale; this is **not** a rigorous lowest-index/inertia certificate or an interval enclosure. Global numerical bounds use a conservative 10⁻⁷ energy allowance. See `spectral_quality.json`, `torus43_spectral_quality.json`, and the individual block records.

A specialized equal-ladder matrix-free action was validated before the larger continuation. It uses the same qualified orbit coordinates, summed literal coefficients and native solver; fixed-charge ternary ranking is evaluated through temporary prefix sums, without a cached many-body transition matrix. Production asserts that no small nonzero coefficient is discarded. Random-column comparisons with the original native action were below 3.8×10⁻¹⁵, including the largest new support. Each new block's lowest returned vector also passed the original native residual check. At the measured 3×3 N6 benchmark, action time improved from 0.0396 to 0.00823 seconds; this action timing, not scheduler CPU accounting, motivated its use. See `equal_ladder_fast.py`, `fast_action_audit.json`, `large_action_audit43.json`.

## 3. Unrestricted field selection

Let f_N be the lowest h=0 energy and E_N(h)=f_N+hN. Gaps below are to the lowest **other physical charge**, not to a selected adjacent block.

| Periodic shape | Selected N; total Sz | E0 at h=2.3 | Other-charge gap; competitor | Field interval selecting this N |
|---|---:|---:|---:|---|
| 2×2 | 2; −6 | −0.143285923934 | 0.070824744184; N1 | (1.949534209842, 2.370824744184), full numerical envelope |
| 3×2 | 3; −9 | −0.265101068919 | 0.071587606181; N2 | (1.956032892799, 2.371587606181), full numerical envelope |
| 3×3 | 4; −14 | −0.367907109315 | 0.063042461764; N3 | (2.239087738658, 2.363042261764), sufficient bound interval |
| 4×3 | 6; −18 | −0.552199503342 | 0.062475828923; N5 | (2.295085933242, 2.362475628923), sufficient bound interval |

The densities N/M are 1/4,1/4,2/9,1/4: they were outcomes, not imposed fillings. The bound intervals' lower endpoints are **not measured transition fields**. In particular the 3×3 and 4×3 full field envelopes remain unknown away from certified intervals. Their central charges are resolved as competitors at h=2.3, not spectrally characterized. All 3×2 charges have open intervals; 2×2 skips N3 and its reflected partner. Its N2 lower-field transition is directly to N4, illustrating why adjacent comparisons alone are insufficient. `field_intervals.tsv` retains the complete small-system envelopes.

### Distant-charge bound

Two independent identities are useful. First,

    K+U Dtot−λN = B†(T−λI)B+(U−λ)Dtot,

where λ=min eig(T). Second, C reverses n=0,1,2 and, combined with complex conjugation, gives on the periodic degree-three graph

    f_(2M−N)=f_N+(U+6V)(M−N).

For V=0 the reflection also holds on the open graph. Scalar constants are included. The complex 3×3 action was additionally checked directly between N4 and N32.

A stronger hopping-only inequality was derived and independently tested. Embed each C3 as the symmetric triplet of two hard-core spin halves **solely as a proof device**, with B=(σ⁻a+σ⁻b)/√2. The auxiliary coefficient matrix is T⊗ones(2,2)/2; a local singlet is dark and carries one charge. If g_r is the unrestricted auxiliary r-particle minimum, then

    g_r ≥ γ_r = min(f_r, λ(r−1)),
    f_N ≥ (N/r) γ_r,  N≥r.

The second inequality follows from the supported r-particle reduced density matrix and the one-body hopping sum. It makes no convexity, canonical-weight or band-projection assumption. Independent auxiliary dense r=2,3 calculations reproduced the triplet action and tested the inequalities against all complete 2×2 charges. The derivation and checks are in `few_particle_bound.md` and `few_particle_bound_checks.json`.

For 3×3, f6=−13.638378350175104 and γ6=f6. At h=2.3 its bound is positive for all N≥6 before reflection; every distant competitor is excluded. For 4×3, f7=−16.2352592088308 and γ7=f7. Although E7=−0.135259208831 is negative, finite N≤24 suffices: the worst central lower estimate is −0.463746201706 at N24, still 0.088453301636 above the N6 ground estimate. Reflection handles the upper half. This also establishes that the measured N5 charge gap is smaller than every uncomputed-charge lower gap. There was consequently no scientific need to solve N8 or the large central blocks. These applications inherit the numerical lowest-state qualification described above. See `seed33_global_field.json` and `torus43_global_field.json`.

### Exact dilute construction, distinct from the h=2.3 regime

On 3×3 the minimum modes are A at k=(2,1) and B at k=(1,2), with equal magnitude on their respective nine sites. Here λ=−2.408870182891889 and the next coefficient separation is δ=0.011121238569318. At h=−λ the zero group has charge multiplicities **N0:N1:N2 = 1:2:1**, not a fourfold neutral group. The unique N2 state places one particle in each disjoint-sublattice mode; its checked residual is 2.20×10⁻¹⁵, overlap with the saved ED ray is 1 to numerical accuracy, and Dtot=0.

A collective-spin inequality gives a sufficient all-charge N2 interval

    2.40763448971752 < h < 2.408870182891889.

At its midpoint the charge-changing gap is 0.000617846587184, attained by N1. The reflected saturation boundary has charges 34,35,36 with multiplicities 1,2,1. The algebraic construction and evaluated numerical premises are explicit in `spin_bound_derivation.md` and `seed33_exact_onset_checks.json`. A fixed-two-particle plateau is not a finite-density phase.

## 4. Complete useful neutral groups

The exterior gaps in this table are measured from the **top** of the listed window. “Unrestricted” includes charge-changing states. A low window need not be an exactly degenerate ground space.

| Shape, N | Window q | Width | Neutral exterior gap | Unrestricted exterior gap |
|---|---:|---:|---:|---:|
| 2×2,2 | 3 | 0.004926710433 | 0.564806113864 | 0.065898033750 |
| 3×2,3 | 2 | 0.000750371838 | 0.175093122463 | 0.070837234343 |
| 3×3,4 | 2 | <4×10⁻¹⁵ | 0.002553746568 | 0.002553746568 |
| 3×3,4 | 8 | 0.002553746568 | 0.017219505394 | 0.017219505394 |
| 3×3,4 | 9 | 0.019773251962 | 0.151567214096 | 0.043269209801 |
| 4×3,6 | 2 | 0.001399514780 | 0.229824158559 | 0.061076314144 |

On 2×2 the true ground is a singlet followed by a doublet. On 3×2 the two low singlets are k00 and k01. On 4×3 they are k00 and k20; the true finite ground is the k00 singlet, not an exact doublet.

The original 3×3 N4 ground doublet is k12/k21 at f=−9.567907109315. A sextet at k01,k02,k10,k11,k20,k22 follows, then a k00 singlet. Their ranks were discovered from all-momentum spectra, not prescribed. Explicit physical C3 and inversion permutations close these spaces and relate the ordinary symmetry multiplets. They are **microscopic lattice symmetries, not modular S or T**. This organization explains why a nine-state low band cannot simply be called nine ground sectors. It does not exclude coexisting intrinsic correlations.

`final_evidence_tables.json` gives each window's exact source NPZ path, column, momentum and h=0 energy. Raw blocks are in `torus22/`, `torus32/`, `seed33_dilute/`, `torus43/` and `torus43_charge7/`; arrays remain at those original numerical paths.

## 5. Physical correlations and coherent local action

For an orthonormal window W, the reported scalar defect is

    ||W† O W − Tr(W† O W) I/q||₂.

Full matrices, including off-diagonal coherent action, were retained. A one-ray defect is identically zero and is not evidence of indistinguishability. Here bond and current defects refer to each literal hopping's Hermitian kinetic term and current into its destination.

| Physical window | max density defect | max bond defect | max current defect |
|---|---:|---:|---:|
| 2×2 N2, q3 | 1.1×10⁻¹⁵ | 0.499705 | 0.285485 |
| 3×2 N3, q2 | 0.002898 | 0.171417 | 0.183589 |
| 3×3 N4, q2 | 0.016273 | 0.053746 | 0.084185 |
| 3×3 N4, q9 | 0.211389 | 0.330467 | 0.249095 |
| 4×3 N6, q2 | 0.005900 | 0.011705 | 0.013456 |

Uniform mixed densities plainly do not imply a locally scalar space. The 3×3 individual ground ray has sublattice densities spanning 0.205949–0.238495, even though the doublet mixture is uniform. Bond/current distinctions are much smaller in the 4×3 candidate than in 3×2, but density defects are not monotonically decreasing; this is not a finite-size extrapolation.

The measured matrix is ρB_ij=<B†_i B_j>; transverse spin correlations are 2ρB. Pair quadrupolar correlations are 4ρpair, with ρpair_ij=<(B†_i)² B_j²>. TrρB=N−Dtot and Trρpair=Dtot were checked. Connected Sz covariance equals connected n covariance. On the 4×3 ground ray, Dtot=0.00988269, the largest ρB eigenvalue is 0.805015, the largest ρpair eigenvalue is 0.00078745, and the largest connected-density eigenvalue is 0.277443. These finite values do not establish transverse, density or quadrupolar long-range order. The 3×3 ground ray has Dtot=0.00471682 and largest ρB occupation 0.551988.

A measurement-only analytic lower-coefficient-band projector finds 0.00430268 of the 4×3 ground ray's B-correlation trace outside that band. This is not a physical band projection or an effective-Hamiltonian solve. With the stated ρ convention, energy/populations contract with ρB transpose, not ρB itself; the 4×3 energy check is 1.4×10⁻¹⁴. Coherent continuity checks are below 8×10⁻¹⁰ over the reported windows. See `observations/`, `finite_kinetic_diagnostics.json`, `final_evidence_tables.json`, and `physical_observables.py`.

## 6. Entropy and conditional three-cut evidence

The better-isolated even-cell two-state windows motivated additional measurements, rather than treating shape sensitivity as a negative phase verdict. All searches use the original full-C3 physical columns. Each cut used 16 independent seeded complex starts, the full-span Renyi-2 objective, and direct checks of the cached contraction. No orthogonal-complement search, forced orthogonalization of candidate rays, or theoretical-value fitting was performed.

Cuts are sampled physical torus bands, including basis offsets. Their regions and complements are each connected on the lifted length-one honeycomb spatial graph with the stated winding; the continuum bands have two boundaries. The 4×3 primary cuts have 12 sites each. The thinner y and diagonal cuts have 9 and 10 sites respectively. Exact normals, offsets, widths, physical factor lists and winding records accompany every measurement. These checks do not certify a bulk-width regime.

| Instance/cycle | S2 maximum−minimum | Absolute overlap of the two distinct local-minimum rays |
|---|---:|---:|
| 3×2, (1,0) | 0.330053 | 0.06755 |
| 3×2, (0,1) | 1.539278 | 5.2×10⁻¹⁰ |
| 4×3, (1,0) | 0.634601 | 4.9×10⁻¹⁰ |
| 4×3, (0,1) | 0.687909 | 0.00701 |
| 4×3, (−1,1) | 0.603900 | 0.00447 |
| 4×3, thinner (0,1) | 0.678364 | 0.00364 |
| 4×3, thinner (−1,1) | 0.602542 | 0.02034 |

The maxima were actually measured, not inferred from finding minima: in a two-ray span the reduced purity is a quadratic on the Bloch sphere. Numerical extrema have explicit a posteriori quadratic bounds and independent Schmidt checks. Cache/direct differences are ≤8.9×10⁻¹⁶; extremal Schmidt S2 checks differ by ≤1.6×10⁻¹⁵. All searches reported native success. A separate physical two-tangent-direction Hessian audit found isolated local minima, minimum curvature 0.4227 and maximum tangent-gradient norm 6.1×10⁻⁹. Some local minima have different entropies: on 4×3 the x-cut values are 2.647510 and 2.827711. Thus a pair of stationary rays was not silently promoted to equal-entropy sectors.

For a complete Abelian MES space under suitable boundary assumptions the torus contrast can approach log(q); it is **not** single-disk topological entanglement entropy. The large 3×2 anisotropy demonstrates finite-cut effects. The 4×3 contrasts are closer to log(2)=0.693147, but the diagonal deficit and unequal minima remain. No KP/LW constant, circumference-intercept fit or independent bulk D was measured.

On 4×3, the raw x/y overlap magnitudes are

    [[0.709581, 0.709581],
     [0.704624, 0.704624]].

Changing the x-cut termination returns the same rays to numerical accuracy. The primary/thinner y-cut corresponding ray overlaps are 0.999979 and 0.999921; all other raw overlaps and nonorthogonal Gram matrices remain available.

Three-cut interferometry was then evaluated with oriented cycles b1=(1,0), b2=(−1,1), b3=b1+b2=(0,1), intersection +1. The formula requires the same complete candidate span and an Abelian first-label hypothesis on each cut. All eight label permutations and all four vacuum/attachment choices were retained for each diagonal width; none was selected by agreement with a target. For the unflipped primary-cut ordering, one conditional S estimate is

    [[ 0.717095−0.008022i,  0.693933+0.007966i],
     [ 0.701942+0.008058i, −0.715089−0.008002i]].

Its unitarity defect is 0.01999 and symmetry defect 0.01133. Across primary-cut label branches, those ranges are 0.01992–0.02015 and 0.01133–0.01162. Thinning the diagonal increases unitarity defects to 0.03813–0.05125. These finite defects were not repaired. Conditional nontrivial relative-spin phases span both signs near ±i: primary branches have |Im|=0.99881–0.999998 and Re between −0.04821 and +0.04879; the thinner-cut real range expands to −0.06577…+0.06842. Vacuum/attachment ambiguity is therefore retained. These are conditional relative-spin estimators, **not** an independently measured Dehn twist, common framing phase or central charge.

This combination is positive finite evidence compatible with a two-sector Abelian candidate, stronger than a band count or a uniform mixture alone. It does not uniquely classify the Hamiltonian's bulk order. Sources: `entropy32_43/summary.json`, the eight individual cut records, `entropy32_43/three_cut_branches.json`, `entropy_local_curvature.json`, and the qualified `entanglement.md`, `mes.py`, `modular.py`. The formulas' assumptions are those documented there; no supplied source-paper phase answer was used.

## 7. Independent controls and competing mechanisms

At h=2.3 on 2×2:

| Changed instance | Ground N | E0 | Other-charge gap | Relevant observation |
|---|---:|---:|---:|---|
| U=−3 | 4 | −1.039661917058 | 0.080068208003, to N6 | N5 costs 0.167601489172; all open plateaus have even N |
| t3=0 | 4 | −4.034505105228 | 0.198646097612 | Neutral gap 3.795751702419; very different kinetic spectrum |
| Open y | 2 | −0.164330576126 | 0.077133593422 | Neutral gap 0.240147157697; periodic near-multiplet is absent |

For U=−3, f2−2f1=−0.42840772. At V=0 the equal-ladder identity gives the independently rederived criterion for two-particle binding: it occurs iff U<λ. Binding alone does not prove a pair phase or exclude larger clusters; here actual all-charge envelopes, including N6, were computed. Keeping h fixed in the n convention also changes the linear spin field when U changes. The t3 and boundary controls likewise change physical instances, not merely numerical settings; they do not locate phase boundaries.

At the balanced seed field h=0, complete small envelopes select N=M. The 2×2 and 3×2 ground states are singlets with charge gaps 0.552546 and 0.300755 and neutral gaps 0.688488 and 0.359457. Their larger double-occupancy and pair correlations are separately retained, not extrapolated from the dilute states. No V-dependent phase diagram was attempted. Sources: `controls/*/summary.json`, `field_intervals.tsv`, `finite_result_digest.json`, and the balanced observation records.

## 8. Reproduction, costs and limitations

### Sources and state identities

- Frozen question/model/conditions/history selection: `source_originals/`. Model SHA256: `059ca448290a52e5eca058f5d6e93a3dd030fef1ea1a657d99057a9fb155c8a5`.
- Literal and native validation: `validation.json`, `N1_source_and_Bloch_audit.json`, `fast_action_audit.json`, `large_action_audit43.json`, `microscopic_symmetry.json`.
- Original energies and state coordinates: per-charge/per-momentum JSON and NPZ in the five spectral directories listed in Section 4 and the control directories. `final_evidence_tables.json` identifies every measured window and selected column. Entropy records give coherent coefficients relative to those original columns; no arbitrary new phase convention is needed to reconstruct them.
- Full field/bound records: `torus22/summary.json`, `torus32/field_summary.json`, `seed33_global_field.json`, `torus43_global_field.json`, and the two derivation notes. The older `seed33_dilute/field_summary.json` used a weak bound and is explicitly superseded for global competition, not altered.
- Reproduction code: `honeycomb_tools.py`, `momentum_study_v2.py`, `physical_observables.py`, `equal_ladder_fast.py`, `fast_momentum_study.py`, `q2_entropy.py`, and numbered scripts 01b through 14 (including the named adapters). Run only the scientifically needed fresh work in a new workspace; existing completed solves must not be replayed in this one.
- Content hashes, sizes and original numerical paths: `evidence_bindings_final.json`, with `evidence_binding_supplement.json` binding the last curvature audit. They include the selected read-only numerical/lattice source and guidance, code, completed text results and original numerical arrays. Numerical arrays remain remote at their original paths. Package versions and thread settings are recorded in `source_binding_v2.json` and `final_evidence_tables.json`.

The original stable command name, script, status, declared threads, elapsed time, memory estimate and sampled RSS for **all 18 commands** are in `command_costs.tsv`. Retained running observations total **5,722 CPU-slot seconds**, including **32** for four failed commands. The sum of command elapsed times is 1,905 seconds; overlapping commands mean this is not research wall-clock duration. CPU slots are declared threads times observed running duration, not measured payload CPU. Whole-command CPU is unknown; unqualified scheduler CPU was not used. The largest sampled process-tree RSS was 1,179,635,712 bytes; sampling can miss peaks and double-count shared pages. Queue/access waiting and requested walltimes are not computation cost. No work remains running or scheduled in this role.

Four operational/code-adapter failures are preserved: a NumPy-integer product-label mismatch; a one-dimensional expansion test after one correct saved block; a SymPy scalar passed instead of the geometry expression AST; and human A/B names passed instead of source basis IDs. The saved block was recovered without replay. Both entropy adapters failed before any entropy search. Corrections changed adapters/tests, not the Hamiltonian. A temporary unsubmitted-capacity observation on the original 3×3 command was resolved using the same submission label. None of these is scientific counterevidence.

### Supported finite stop and useful future work

This study answered the supplied field point, compared distant charges, exposed ordinary symmetry/geometry effects, executed independent controls, and followed the promising even-cell candidate through coherent and cut-sensitive diagnostics. The remaining uncertainty is chiefly **physical finite-size and identification uncertainty**, not an optimizer receipt or an unresolved h=2.3 charge. Further tightening current residuals would not remove percent-level cut/Gram defects or supply a bulk limit. A broader parameter grid was not scientifically required.

The most useful next work is a targeted even-cell sample with a larger shortest physical circumference (or a qualified matched-cylinder MPS study), with unrestricted charge selection again checked rather than fixing N/M in advance. It should test low-window isolation, local-action scaling and the observed cut/entropy trends. A physically specified, gapped twist/shear path with independently checked endpoint identification could test a genuine modular action and resolve some label/chirality ambiguities. A separate bulk-region entropy study could supply independent entropy evidence. Neither is claimed here. Central-field behavior on the two larger tori, finite-temperature response, thermodynamic conventional order, a parameter-space phase boundary and a unique topological theory remain unestablished.
