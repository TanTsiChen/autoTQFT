# Verification packet C21

```json
{
  "id": "C21",
  "created": "2026-11-15T01:50:21",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "1aabadb1e3e06cf181774c2c5ba73a01848fb1232ce42c3e335095f950c654dc",
    "../CONTRACT.md": "aef1d2065c0ce4fe629c29304c08f6871a5ca19573e9603f5a76423df1491d75",
    "../../../../autoTQFT-data/work/runs/fibonacci-3x4-singlet-accuracy-20261115/replay.json": "4d555748305d8f6893f438b5b6862105924b3fab776475fff6158f75e15765ff",
    "../journal/rectangular-singlet-residual.md": "00c2ec31ec933dfded4ffbe37c1734bd51eaea2f2cd367e16cdd6ceed43d8a2b",
    "../singlet_residual_certificate.py": "237869896cb86638f82d7f48bdf4ec62ea08774d52332eec5a9f3043610dcfc9",
    "../singlet_coordinates.py": "c32020be9e40d0519f4a5a3aa7f4bbf4208d1911132db600baa451bd065e5f34",
    "../b_singlet_space.py": "49e3e92ab9452d1d7a41b6dd1019b77df88087c7d74c2ec7c5c52838a9aa199f"
  },
  "focus": null
}
```

## Instructions

You are an independent referee. You have not seen how this result was found and
you have no stake in it. Decide whether the PROOF establishes the CLAIM exactly as
stated, using only the CONTEXT supplied and standard results you can name.

Mode: contract -- The CONTEXT includes the project's CONTRACT. Decide whether the CLAIM answers that contract: same problem class, same access model and counted resources, no added promise, oracle, ancilla, memory or subclass, the comparator matched under the same resources, and every standing correction respected. A correct theorem that answers a different question is FAIL with the mismatch named.

Check in particular:
1. Quantifiers, domains, parameter ranges and the order in which parameters are chosen.
2. Normalization and conditioning: the same object is normalized the same way where it
   is used; conditional, joint and averaged statements are not interchanged.
3. Every imported theorem: its hypotheses hold here (name the theorem and source).
4. Soundness, completeness and cost separately: the procedure is correct when it
   succeeds, it starts and succeeds under the stated promises, and every resource
   (queries, time, samples, gates, memory, failure probability) is accounted for.
5. Edge cases and boundary regimes the claim covers.
Where a computation can be checked mechanically, check it (symbolic algebra, a small
numerical instance, or an exact finite case) and say what you ran.

Return ONLY a JSON object of this form:
{
  "id": "<packet id>",
  "verdict": "PASS | FAIL | GAP | UNSURE",
  "first_issue": {
    "location": "file:line",
    "statement": "the inference that fails",
    "why": "...",
    "counterexample_or_check": "..."
  },
  "other_issues": [
    {
      "location": "...",
      "severity": "major | minor",
      "note": "..."
    }
  ],
  "checked": [
    "parts or interfaces actually verified, with any computation run"
  ],
  "not_checked": [
    "parts not verified and why"
  ],
  "confidence": "high | medium | low",
  "input_sha256": {
    "<file>": "<hash copied from the packet header>"
  }
}

Rules: report the FIRST failing step precisely (file, line, the exact inference). A
missing argument is GAP, a false statement is FAIL with a counterexample or reason.
List what you did not check. Do not soften the verdict to be polite, and do not
reject the claim for style.


## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 1aabadb1e3e06cf1

```
  1  # Ground energy of the periodic Fibonacci bilayer
  2
  3  For the periodic 3x3 Fibonacci spin-(3/2,1/2) bilayer at lambda=1, the complete-system SOS lower bound is **−29.449753256776** in units of J_ref. The matched numerical ED total energy is −29.449753241745466 (residual 9.3146534380855954e-9). Their absolute difference is **1.5030534 × 10⁻⁸**, meeting both the current 1e-4 target and the earlier 1e-6 target.
  4
  5  An independent physical Rayleigh quotient bounds the other side. The physical ground energy obeys the following interval, rounded outwards.
  6
  7      −29.449753256776 ≤ E₀/J_ref ≤ −29.449753241736711.
  8
  9  The width using the exact Rayleigh quotient is below 1.5040 × 10⁻⁸. The construction reads the Hamiltonian, two integer trial vectors and the reference-layer frames. The ED benchmark enters only the final comparison.
 10
 11  ## Complete-system SOS
 12
 13  A single density on all nine rungs gives all of the previous shared-row and six-spin marginal equalities by partial trace. Completing the interlayer Fourier spin squares supplies two reference layer Hamiltonians and a positive remainder. A verified finite-rank lower comparison limits the number of levels below −29.425 to two across all nine momenta. Two disjoint, entirely lower spectral-inclusion intervals exhaust that count. Temple's inequality applied to the lower trial gives the certified rational shift −3681219157097/125000000000. The certificate represents positivity at the complete finite operator-algebra SOS level. Its square root acts on the entire lattice. [Proof and arithmetic enclosures](journal/global-spectral-proof.md).
 14
 15  ## Ceiling for the preceding local relaxation
 16
 17  With arbitrary Hermitian multipliers on the 512-dimensional shared row, the 4096-dimensional A marginal and the 64-dimensional B marginal, the preceding local level has optimum at most −29.45013730815144, rounded up. Its total-energy difference to the ED benchmark is at least 0.00038406640597596. The exact physical energy of the positive quadratic correction improves the earlier ceiling of −29.449761594121. This proves that the original local level cannot reach the current 1e-4 target. [Local feasible-family construction](journal/full-hermitian-proof.md) and [sharper local ceiling](journal/global-spectral-proof.md#ceiling-on-the-preceding-local-relaxation).
 18
 19  The best independently replayed SOS lower certificate at the preceding local level was −30.1258470513068516689. A 17-evaluation unrestricted numerical search attained −30.097246605991245 at that level.
 20
 21  ## Tightening the lower bound
 22
 23  | SOS decomposition | Global lower bound | Difference from ED |
 24  |---|---:|---:|
 25  | Four-rung plaquette | -48.017601 | 18.567848 |
 26  | Full layers with a common plaquette-square weight | -30.986422 | 1.536668 |
 27  | Full layers with three Fourier-star weights | -30.946609 | 1.496855 |
 28  | Full layers and a translated six-rung strip | -30.599359 | 1.149605 |
 29  | Average of rotated strips with axial couplings | -30.352227 | 0.902473 |
 30  | Rotated strips, weights refined by component Rayleigh cuts | -30.299681 | 0.849927 |
 31  | Full shared-row consistency, eight chirality multipliers in the lower witness | -30.266877 | 0.817123 |
 32  | Added whole-layer/strip consistency, exchange and chirality multipliers | -30.161741 | 0.711987 |
 33  | Added six disjoint-exchange product multipliers | -30.125848 | 0.676094 |
 34  | Complete global state, all nine momenta and the certified spectral count | **-29.449753256776** | **1.5030534 × 10⁻⁸** |
 35
 36  All table bounds round down. The differences use the exact rationals.
 37  The preceding local primal requires agreement of the entire shared row (dimension
 38  512), the six A spins (4096) and the six B spins (64), in both directions.
 39  The previous constructive search used 29 independent scalar directions after reduction.
 40  The floating trial at the best retained coefficients was -30.125387116203036.
 41  Gram repair and rationalization account for about 0.000460 of the gap.
 42
 43  A separate exact certificate for the 29-dimensional scalar multiplier space
 44  gives an upper limit of -29.641093804086830 (rounded upward). Thirty
 45  compatible affine energy inequalities give positive rational weights whose
 46  29 slopes cancel. Thus all multipliers in this search space leave a
 47  difference from ED of at least 0.19134056234136. The argument imposes
 48  29 scalar constraints on the trial mixture. It supplies no upper limit
 49  below ED for arbitrary Hermitian multipliers.
 50
 51  The old -29.640123026717138 ceiling was proved for the parallel-strip
 52  relaxation before either whole-layer/strip constraint was added. It
 53  remains a historical comparison for that level. The full-matrix formulation,
 54  the lower-witness construction and the complete-marginal upper witness are
 55  given in the [layer-strip proof](journal/layer-proof.md).
 56
 57  ## Verification and cost
 58
 59  SU(2) invariance allows the complete component weight spaces M=1/2 in
 60  each layer and M=0 on the strip. Translation characters give nine A-layer
 61  blocks of dimension 3364, nine B-layer blocks of dimension 14 and three
 62  strip blocks of dimensions 11384, 11370 and 11370. The full 3 by 3
 63  Hamiltonian has 207 scalar terms after wrapping and collecting multiplicities.
 64  Verification rebuilds the entire coefficient map and checks every saved
 65  Gaussian-integer triangular factor. Directed dyadic enclosures of sqrt(3)
 66  and the exact residual row bounds make each Gram positive after repair.
 67  The previous suite of sixteen tests covers the physical Hamiltonian, complete
 68  marginal maps, arbitrary complex coherences, pair-product actions and
 69  cancellation, charge reductions and the integer Rayleigh contraction.
 70
 71  The two searches took 134.76 and 213.53 seconds. The first layer-consistent
 72  Gram construction and replay took 198.53 and 134.46 seconds. The four-spin
 73  refinement took 211.94 and 143.06 seconds. Peak resident memory of the
 74  refinement was 11954782208 bytes in construction and 7145701376 bytes in
 75  replay. The exact physical trial replay took 7.58 seconds. The scalar ceiling construction and replay took 66.67 and 19.47 seconds. The physical
 76  dimension is 8^9. The 17-evaluation full-matrix bundle took 68.97 seconds. The complete ceiling verification took 97.92 seconds and 2,729,852,928 resident bytes on replay. A fresh independent replay of the earlier lower factors took 134.24 seconds. All witnesses were constructed independently of the ED states and energy. Independent specialist review is pending.
 77
 78  The complete magnetic space has 14,368,844 states. The largest momentum contains 1,596,620. The finite Schur comparison uses 302 to 308 columns per momentum with the entire complement included. Construction of the single-layer frames took about 27 seconds, the first nine-sector assembly about 149 seconds, the integer trial preparation 99 seconds and the first exact residual pass 102 seconds. The final input-to-bound replay took 300.94 seconds, with a peak resident set of 14,492,827,648 bytes. The expanded twenty-test suite also checks finite-rank shorting, Schur inertia, the spectral variance sum, polar error bounds and a direct lattice translation transfer.
 79
 80  [Machine-readable comparison](comparison.json) · [Model](input/model.json) ·
 81  [Retained ED](input/ed_0020.tsv) · [Reproduction](journal/reproduction.md).
 82
 83  ## Certified physical intervals on 3x4 and 4x4
 84
 85  Both instances differ from the pinned Hamiltonian only in the two periods. All energies below are total energies in units of J_ref. Endpoints are rounded outwards. The interval width uses the exact rational endpoints.
 86
 87  | Torus | SOS lower bound | Variational upper bound | Total width (upper bound) |
 88  |---|---:|---:|---:|
 89  | 3x4 | −47.8768838752 | −47.8768270899 | 0.0000567853 |
 90  | 4x4 | −73.013704758 | −61.526274019 | 11.487431 |
 91
 92  On each plaquette let S and s denote the sums of its four A and B spins. Writing the square of √α S + s/(32√α) gives the interlayer term S·s/16. Subtracting the sum D of these squares leaves a reference operator H₀ that is a sum of A strips, the entire B layer and a scalar. On 3x4 the four A strips each contain three consecutive rows and wrap around the three-site circumference, with α = 3/176. Bounding each strip separately gave −52.993011925 and a trial product of disjoint pieces gave −45.842265259. On 4x4 the four A strips each contain two columns and wrap around the four-site circumference, with α = 33/1024. Exact coefficient accounting and integer Gram residuals give the corresponding 4x4 entries above.
 93
 94  The interlayer Fourier coefficient at momentum (2πp/Lx, 2πq/Ly) is cos²(πp/Lx) cos²(πq/Ly). Nine momenta have nonzero coefficients on each torus. For the complete A layer, resolving total spin and both translation momenta gives maximum multiplicities of 21,554 on 3x4 and 3,165,696 on 4x4. One dense complex128 eigenvector matrix for these largest blocks occupies 6.92 GiB and 145.83 TiB respectively. The memory figures concern the reference layer alone. No external 3x4 ED result exists for this comparison. The difference between the independent physical bounds measures the certified total-energy accuracy. [Certificate construction and dimension counts](rectangular_tori.py).
 95
 96  ### Four overlapping strips and a positive interlayer remainder on 3x4
 97
 98  For a translated A strip h, the spectral theorem gives h ≥ tI − (tI−h)₊. At t = −8.45 the strip spectrum below the threshold consists of 82 spin multiplets, counted separately in the three momenta. All other levels are bounded through complete spectral frames of dimension 10,092. Adding the missing row lifts the low strip space into the complete A layer. The sum of the four translated positive parts has the same nonzero spectrum as the Gram matrix of their weighted columns. This Gram includes the contractions between adjacent strips and between opposite strips. Vertical translations split it into four blocks of dimension 3,322. Its largest eigenvalue, including arithmetic and eigenvector errors, is at most 2.919677031. Hence the full A contribution is at least 4t − 2.919677031. With the complete B layer and the scalar shift this gives H₀ ≥ −50.033528495 I. [Four-strip verifier](four_row_bound.py).
 99
100  Each plaquette p and its diagonal translate q share exactly one rung. In their two squares, the other three spins of each species enter only through their collective spin. For species A these spins can have total spin 1/2, 3/2, 5/2, 7/2 or 9/2. For B the possibilities are 1/2 and 3/2. Interchanging p and q leaves 55 unordered pairs of sectors. Their complete spectral audit gives Dₚ + D_q ≥ 0.04563094898 I. Each plaquette occurs twice in the twelve translated inequalities, giving D ≥ 0.27378569389 I. Adding this to the four-strip reference bound gives the earlier physical endpoint −49.759742802, rounded down. [Interlayer square verifier](plaquette_pair.py).
101
102  The upper witness starts with the product density ρ of two independently spin-averaged complete-layer trial vectors. Its energy is −47.85317678508 to the displayed precision. The interacting trial is (I+aV)ρ(I+aV), normalized by its trace, where V is the physical interlayer coupling and a is a saved rational number. The layer correlation functions determine Tr(ρV²) and Tr(ρV³) exactly, including all repeated-site commutators. The layer double commutator and the measured layer residuals bound the remaining term Tr(ρV H₀ᵇ V), where H₀ᵇ denotes the sum of the two bare layer Hamiltonians. The resulting variational upper endpoint is −47.873550116, rounded upwards. [Layer commutator and residuals](whole_layer_upper.py) and [cubic moment contraction](strong_residual.py).
103
104  At the fixed α = 3/176, separate minimization can yield at most −49.144599386, rounded upwards. A full-layer product bounds the minimum of H₀ from above by −49.70526325134, while a product over three independently spin-averaged columns bounds the minimum of D from above by 0.560663864762. These trials refer to two different operators and can be used simultaneously to cap the sum of their separate minima. This ceiling measures the limitation of that decomposition. It leaves the jointly coupled spectrum and the 1e-4 target open. [Two variational ceilings](four_row_cap.py).
105
106  ### Joint physical comparison on 3x4
107
108  The 3x4 sector bounds include all twelve momenta and all physical total spins. Complete A-strip counts identify the low multiplets of the reference layers. Retaining their coupling to the positive square remainder gives a sectorwise Schur inequality. In the zero-momentum singlet sector, keeping two low A singlets together with all fourteen B singlets gives the lower bound −47.902143790. Scalar transfers preserve the separate layer spins. Interlayer exchange instead creates a triplet in each layer, so its complementary inverse can be bounded separately in the corresponding momentum channels. The competing (0,π) singlet sector is bounded below by −47.696223797 using one additional A singlet at (0,π). Every sector outside zero momentum and total spin zero has energy at least −47.78995093. The variational upper bound therefore places the entire ground eigenspace in the zero-momentum singlet sector. These bounds establish positivity on the complete finite Hilbert space. The corresponding SOS squares can have support on all twelve rungs. [Proof, sector coverage and arithmetic verification](journal/rectangular-coupled-proof.md).
109
110  Three independently weighted transfer operators lower the certified physical Rayleigh upper bound to −47.8753812883, rounded up. This earlier interval had width at most 0.026762501674 in total-energy units. A separate DMRG calculation produced −47.83317835 at bond dimension 512. Its energy is above the certified variational endpoint and does not enter the interval. [Variational certificate](fourier_trial.py) and [finite-MPS calculation](bilayer_dmrg.py).
111
112
113  ### Certified 1e-4 total-energy accuracy on 3x4
114
115  Counting the second eigenvalue in the zero-momentum singlet Schur comparison gives β = −47.676527265. Three variational calculations, with 1, 37 and 589 A-layer columns and complete B-layer spin multiplicities, produce a physical trial centered at −47.87682871509. Applying H−z over the full physical spin sector gives a residual norm below 0.00327415, including floating-point errors and every outgoing spin and momentum. The certified variance together with β bounds the Hamiltonian on the orthogonal complement of the trial. Completing the square gives the lower bound −47.8768838752. The independent Rayleigh upper bound is −47.8768270899. The interval has width 0.0000567853 in total-energy units, below the requested 0.0001. The squares can act on all twelve rungs. [Derivation, numerical checks and replay](journal/rectangular-singlet-residual.md).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 aef1d2065c0ce4fe

```
 1  # Fibonacci spin bilayer SOS contract
 2
 3  ## Problem
 4  Compute independently certified ground-energy lower bounds for the identity-periodic Fibonacci spin-(3/2,1/2) plaquette bilayer, with all eight states per rung, no imposed physical charges and the retained coupling lambda=1. After the completed 3x3 calculation, assess extending the same total-energy accuracy to 3x4 and 4x4.
 5
 6  ## Access and resources
 7  Read the exact model from the autoTQFT example. Construct certificates from the Hamiltonian alone. Count construction and replay work and state the actual operator support or sector dimensions. Any symmetry restriction must cover the full physical ground energy.
 8
 9  ## Comparator
10  Use the retained same-instance ED value for 3x3. For 3x4 there is no external ED result. Compute from the Hamiltonian and compare the independent lower and variational upper bounds in units of J_ref. The active minimum accuracy is 1e-4 in absolute total energy. The stricter 1e-6 benchmark remains recorded for the previous hierarchy.
11
12  ## What the user values
13  Tighter independently replayable SOS bounds for the discovered model and a quantitative comparison to ED.
14
15  ## Standing corrections
16  - 2026-11-14. Prioritize only 3x3 in the current calculation.
17  - 2026-11-14. Enforce equality of the full reduced density matrices on the overlap of adjacent strips and test the 1e-6 total-energy target. Treat a selected list of observables as a restricted dual search, never as the full constraint.
18
19  - 2026-11-14. Keep the existing shared-row constraints and require each entire layer to agree with the strip on the full corresponding six-spin density matrix. Evaluate 1e-6 in total energy on the same 3x3 instance.
20
21  - 2026-11-14. Use the full Hermitian multiplier space for all three retained matrix overlap identities. A negative 1e-6 verdict requires an upper certificate on the full relaxation strictly below the target band.
22
23  - 2026-11-14. Continue improving the actual 3x3 SOS lower bound to an absolute total-energy difference of at most 1e-4. Preserve the existing local consistencies on any strengthened level and report any change of hierarchy.
24
25  ## Scope limits
26  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
27
28  ## Amendments
29  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
30  - 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
31  - 2026-11-14. Strengthen the shared-row level by enforcing complete A- and B-layer six-spin marginal consistency in both strip orientations.
32  - 2026-11-14. Run the unrestricted Hermitian relaxation on 3x3 and distinguish a conclusive ceiling for this relaxation from scalar-subspace ceilings.
33  - 2026-11-14. Assess both 3x4 and 4x4 at the same coupling, boundaries and absolute total-energy benchmark. Distinguish a replayable starting bound from evidence of 1e-4 accuracy.
34  - 2026-11-14. Prioritize the periodic 3x4 calculation, with the same 1e-4 target in absolute total energy. Defer further 4x4 runs.
35  - 2026-11-15. The user confirms that no 3x4 ED file or energy is available. Calculate the 3x4 result independently and judge certification by the width of the physical total-energy interval.
36  - 2026-11-15. Use the certified exclusion of other physical sectors to focus the 3x4 computation on the zero-momentum total singlet. Compare the SOS lower and independent variational upper endpoints against an absolute total-energy width of 1e-4.
```

## CONTEXT: replay.json
`../../../../autoTQFT-data/work/runs/fibonacci-3x4-singlet-accuracy-20261115/replay.json`  sha256 4d555748305d8f68

```
 1  {
 2    "arithmetic": {
 3      "A_projection_distance": 2.4568978499262453e-10,
 4      "B_polar_distance": 1.336987200811233e-10,
 5      "center": -47.87682871508996,
 6      "centered_mean_error": 1.6250983699659824e-06,
 7      "linear_imag": -1.606920309830811e-16,
 8      "linear_real": 5.626089549526754e-13,
 9      "norm_lower": "24999999999/25000000000",
10      "norm_upper": "25000000001/25000000000",
11      "numerator_residual_upper": "32741423/10000000000",
12      "pieces": {
13        "0-00": 0.0018468712292761488,
14        "0-01": 6.857481155113281e-05,
15        "0-02": 0.0003067222152959357,
16        "0-03": 6.857481155113516e-05,
17        "0-10": 0.00013941976049642227,
18        "0-11": 8.952840000682167e-05,
19        "0-12": 0.0001065371793450341,
20        "0-13": 8.960836677229514e-05,
21        "0-20": 0.00013941976049641313,
22        "0-21": 8.960836677229671e-05,
23        "0-22": 0.00010653717934504011,
24        "0-23": 8.952840000683014e-05,
25        "1-00": 0.0003187002374023654,
26        "1-01": 0.0008674323018230619,
27        "1-02": 0.0003156781942679392,
28        "1-03": 0.0008674323018232188,
29        "1-10": 0.0004103892098983782,
30        "1-11": 0.0007412102220567944,
31        "1-12": 0.00042407556859734515,
32        "1-13": 0.0007387726069632815,
33        "1-20": 0.000410389209898395,
34        "1-21": 0.0007387726069633788,
35        "1-22": 0.00042407556859725575,
36        "1-23": 0.0007412102220568545,
37        "2-00": 0.000319857878509666,
38        "2-01": 0.0004507629747995753,
39        "2-02": 0.0003111942355600326,
40        "2-03": 0.0004507629747995206,
41        "2-10": 0.0003547721796617935,
42        "2-11": 0.0003935187411900908,
43        "2-12": 0.0003303204609602011,
44        "2-13": 0.00039418919390058843,
45        "2-20": 0.0003547721796617908,
46        "2-21": 0.0003941891939006568,
47        "2-22": 0.00033032046096020213,
48        "2-23": 0.000393518741190132,
49        "3-00": 0.00016973985221718446,
50        "3-01": 0.00038210986180589937,
51        "3-02": 0.00016053731020391397,
52        "3-03": 0.00038210986180590225,
53        "3-10": 0.00017255510895365138,
54        "3-11": 0.00029637271986617355,
55        "3-12": 0.00016802129175889205,
56        "3-13": 0.0002963721736595538,
57        "3-20": 0.00017255510895365417,
58        "3-21": 0.0002963721736595564,
59        "3-22": 0.00016802129175889975,
60        "3-23": 0.0002963727198661753
61      },
62      "projected_residual": 0.003272762680978697,
63      "range_witness_norm": 0.03339401275649526,
64      "raw_norm": 0.01995291471827677,
65      "raw_operator_error": 1.1337087200924601e-06,
66      "residual_error": 1.3796091744705797e-06
67    },
68    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
69    "index": "2543c31e1841df7e69c8959925dbb336d83de8ead3e79412ec66b8cd72aed5e2",
70    "lower": "-14961526211/312500000",
71    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
72    "outside_sector_lower": "-4778995093/100000000",
73    "previous": "5983138573d01ffe1d29ab8b8812cb0c2e999c31f0d861d4822ee3946b42b777",
74    "scope": "global-ground-energy",
75    "second_lower": "-9535305453/200000000",
76    "sector": "00:0",
77    "shape": [
78      3,
79      4
80    ],
81    "square_steps": [
82      "-478768916033/10000000000",
83      "-478768838773/10000000000",
84      "-14961526211/312500000",
85      "-14961526211/312500000",
86      "-14961526211/312500000"
87    ],
88    "target": "1/10000",
89    "target_met": true,
90    "trial": "c88af9c5297ab7807ed403c24c4054a9898f2b54dcc79dea006a8e451f442b59",
91    "units": "total/J_ref",
92    "upper": "-478768270899/10000000000",
93    "variance_cap": "82461598466533/7692307692000000000",
94    "width": "567853/10000000000"
95  }
```

## PROOF: rectangular-singlet-residual.md
`../journal/rectangular-singlet-residual.md`  sha256 00c2ec31ec933dfd

```
  1  # A full-sector residual certificate for the periodic 3 × 4 Fibonacci bilayer
  2
  3  At λ = 1, in units of total energy divided by J_ref, the physical ground energy satisfies
  4
  5      −47.8768838752 ≤ E₀/J_ref ≤ −47.8768270899.
  6
  7  The rational endpoints have difference 0.0000567853.
  8  Each calculation uses the same twelve-rung Hamiltonian with both periodic translations.
  9  The preceding certificate places every ground state in the zero-momentum total singlet sector and gives every other sector the lower bound −47.78995093.
 10  [Previous sector certificate](rectangular-coupled-proof.md).
 11
 12  ## Counting the first excited level in the selected sector
 13
 14  Take the first two zero-momentum singlets of the A reference layer times all fourteen zero-momentum singlets of B.
 15  The preceding positive-remainder comparison gives a lower matrix for the Schur complement on these 28 columns.
 16  Its complementary reference has energy above −47.67651914.
 17  For a test energy z below this floor, congruence with the strictly positive complementary block identifies the number of negative eigenvalues of the comparison operator with that of its Schur complement.
 18  If the second eigenvalue of the lower matrix, in increasing order and including multiplicities, exceeds its operator-error allowance, the comparison has at most one eigenvalue below z.
 19  Operator ordering and the min–max principle transfer the same count to the physical Hamiltonian.
 20  The audited threshold rounded down is β = −47.676527265.
 21  A physical trial has energy below β.
 22  This proves both existence and uniqueness below β in this sector.
 23  [Index test](../b_singlet_space.py).
 24
 25  ## Spin coupling and a physical variational trial
 26
 27  Write F_q^α = Σⱼ exp(iq·j) Sⱼ^α/√12 in each layer.
 28  The interlayer exchange is Σ_q c_q F_A,q · F_B,−q.
 29  The nine nonzero coefficients follow by the exact character transform of the twelve-site kernel.
 30  In a total singlet the layer spins agree.
 31  For each spin s choose a highest-weight multiplicity vector in each layer.
 32  Lowering generates its magnetic partners with the positive ladder convention.
 33  Pair the two multiplets by summing their (m,−m) products with coefficients (−1)^(s−m)/√(2s+1).
 34  This is an isometry from the tensor product of the two multiplicity spaces.
 35  Opposite layer momenta impose zero total momentum.
 36
 37  In this representation a spin-preserving exchange between highest weights has coefficient −(s+1)/s times the two longitudinal F^z matrix elements for s>0.
 38  Indeed a vector operator within a spin-s multiplet is a multiplicity matrix times the angular momentum, its highest longitudinal matrix element is s times that matrix, and J_A·J_B = −s(s+1) on the singlet.
 39  The coefficient for a transition from s to s+1 is −√[(2s+3)/(2s+1)]/2 times the two raising matrix elements.
 40  To see the normalization, take the output magnetic pair (s+1,−s−1).
 41  Only F_A^+ F_B^−/2 acting on the input pair (s,−s) reaches it.
 42  A rotation by π about the y axis maps a highest weight to a lowest weight and F^+ to −F^−.
 43  The ratio of the two singlet coefficients at these extreme pairs gives the square root in the formula.
 44  The reverse transition is the adjoint.
 45  The rank-one selection rule exhausts the possible output layer spins.
 46  The uniform exchange contributes −s(s+1)/12.
 47
 48  The trial uses all B multiplicities and adaptive A-layer directions.
 49  After expanding from the bare-layer product, three Ritz calculations used 1, 37 and 589 A columns.
 50  The final coefficient arrays have total Schmidt rank 544 across 36 spin and momentum blocks.
 51  Their A and B spins run from zero to two.
 52  The complete zero-momentum physical singlet sector has dimension 14,011,136.
 53  The centered-action test includes every output from these arrays, including spin three.
 54  In the first contraction its spin-three sector alone has residual norm 0.000902197 to the displayed precision.
 55  Disjoint spin and momentum blocks add in squared norm.
 56  [Trial construction](../singlet_ritz.py) and [highest-weight matrices](../singlet_coordinates.py).
 57
 58  ## Certification of the Rayleigh quotient and the full residual
 59
 60  The independent verifier first expands the stored pairs of factors into binary64 matrices X.
 61  It takes the resulting entries of X as the definition of the trial.
 62  On the A side the exact physical trial uses P_s X, where P_s projects onto the kernel of J_+ at magnetic weight s.
 63  Every larger spin has J₋J₊ ≥ (2s+2)I there.
 64  Thus the A projection distance is bounded by the root sum of ||J₊X||²/(2s+2) over all blocks.
 65  On the B side project each supplied frame V to the same kernel and use the isometric polar factor of P_s V.
 66  If the measured Gram error is η and the leakage norm is δ, the distance to this exact frame is at most δ+2(η+δ²) for η+δ²<1/2.
 67  The exact difference of consecutive magnetic-weight dimensions equals the number of frame columns in each momentum.
 68  Hence these polar frames exhaust the outgoing B spaces.
 69  The measured bounds on the A distance and the largest B frame distance are 2.46 × 10⁻¹⁰ and 1.34 × 10⁻¹⁰, rounded up.
 70
 71  For z = −47.87682871508996, let Y denote the computed unprojected centered action.
 72  The normalized trial mean is determined by its centered numerator.
 73  The full physical residual is bounded using one range vector W per outgoing block.
 74  With p = J₊/√12, the identity P_s(Y−p†W) = P_sY holds for every W.
 75  Consequently ||Y−p†W|| bounds the projected residual from above.
 76  The construction chooses W to remove the possible s+1 and s+2 components.
 77  Certification needs only the stored floating-point value obtained for W during replay.
 78  This argument also covers the magnetic-weight components produced by roundoff.
 79
 80  The arithmetic uses the following absolute bounds, all in standard orthonormal orbit coordinates.
 81
 82  - The Fourier tables contain integer pairs for rational and √3 parts.
 83    A raising matrix entry is assembled from at most twelve one-site transitions on an orbit representative.
 84    The square-root amplitude includes the source-to-destination orbit-size ratio.
 85    Each orbit column has at most twelve raising transitions.
 86    The adjoint has at most twelve lowering transitions per column, which gives the same row bound.
 87    The uncompressed site-space absolute norm bounds the orbit-space absolute operator norm by compression onto the positive orbit vectors.
 88    It is at most 7 for A raising, 5.2 for A longitudinal, 3.5 for B raising and 1.74 for B longitudinal.
 89    This also bounds adjoint actions.
 90    The bare Hamiltonians use exact integral quadratures.
 91    The certified assembly error is below 10⁻⁹ in operator norm.
 92    The verifier checks an absolute row and column sum at most 350 in each applied bare block and at most 160 entries in a bare row.
 93  - For complex binary64 dot products of length n the componentwise error is bounded by γ = 8nu/(1−8nu), with u = 2⁻⁵³.
 94    Sparse spin actions use at most twelve terms per matrix row.
 95    B-frame contractions have inner dimensions at most 80, with at most 26 highest-weight columns.
 96    The absolute norm of a frame is at most its Frobenius norm, below √26(1+10⁻⁵).
 97    A bare B compression, including both frame operations, costs less than 4 × 10⁻⁹ times the input norm.
 98    This uses γ at n=80 times 350·26 for each of the two products, plus the certified assembly error.
 99    For a spin transfer, two such B-frame operations, its local spin action, the A spin action and the final multiplication by the B matrix cost less than 3 × 10⁻⁹ per input norm and unit Fourier coefficient.
100    The bound follows by using 7 and 3.5 for the local absolute norms, 26 for a pair of frames, 2 for the recoupling coefficient, and the same γ for each product.
101    The induced direct-sum bound sums each single-transfer bound once per incoming spin and momentum.
102    Each direction is a partial shift of these labels.
103    With at most 27 incoming terms, summation and both bare terms fit inside 10⁻⁶ times the full input norm.
104    The separate B Gram allowance is 3 × 10⁻¹¹, and the raising leakage allowance is 3 × 10⁻¹¹ before rescaling by √[12/(2s+2)].
105    Powers, orbit indices and the integer quadratures use integer arithmetic.
106  - For displacement bounds the unprojected centered action has norm below 1000.
107    A direct term count bounds the bare A and B Hamiltonians by 387 and 90, using pair norms at most 3S² and chirality norms at most 6S³.
108    The absolute recoupling coefficients are at most 2 within one spin and √3/2 across spins.
109    The Fourier coefficients sum to 3.
110    The longitudinal exchange then costs at most 54 and the two raising directions together cost less than 125.
111    Including |z|<49 leaves room inside 1000.
112    Replacing an exact B frame by one at distance δ in both bra and ket costs less than 1000δ in the centered action, using twice the sum of the B bare and exchange bounds with the factor 1+δ.
113    Moving the A trial by distance d costs at most 1000d in residual norm and 1000d(2||X||+d) in the centered numerator.
114    Final inner products use blocks of 1024 terms and an accurately rounded scalar sum.
115    Their relative squared-norm allowance is 3 × 10⁻¹¹.
116    For the last subtraction Y−p†W an absolute allowance of 2 × 10⁻¹⁰(1+||Y||+||W||) covers assembling and applying p† and the subtraction.
117
118  The two full contractions give unpadded residual norms 0.003272762680979 to the displayed precision.
119  After the action, spin, norm and arithmetic allowances, the squared normalized residual about z is at most 0.000010720008, rounded up.
120  This also bounds the variance about the physical Rayleigh mean μ.
121  Its certified upper bound is −47.8768270899.
122  [Independent residual replay and outward arithmetic](../singlet_residual_certificate.py).
123
124  ## Completing the square on the physical sector
125
126  Let ψ be the exact normalized trial and let L be a certified lower bound in its physical sector.
127  For every unit y perpendicular to ψ, the trace of H on their two-dimensional span is at least L+β by the min–max principle.
128  Hence QHQ ≥ γQ for Q = I−|ψ⟩⟨ψ| and γ = L+β−μ_upper.
129  Write r = QHψ and let v bound ||r||².
130  For γ>μ_upper, put c = μ_lower−v/(γ−μ_upper).
131  The quadratic form of H−cI on aψ+y has the exact decomposition
132
133      (γ−c) ||y+a r/(γ−c)||²
134        + ⟨y,(QHQ−γQ)y⟩ + |a|² [μ−c−||r||²/(γ−c)].
135
136  All three terms are positive semidefinite.
137  This gives a finite-system SOS by taking the positive square root of the middle block.
138  Its support can include all twelve rungs.
139  Starting from L = −47.902143790, the successive downward-rounded lower endpoints are −47.8768916033, −47.8768838773 and −47.8768838752.
140  Each lies below the previously certified lower bound on every other spin or momentum sector.
141  The variational upper endpoint and the lower certificate together give a physical total-energy width of 567853/10¹⁰.
142
143  The immutable run is `autoTQFT-data/work/runs/fibonacci-3x4-singlet-accuracy-20261115`.
144  It contains the final trial, the second-level certificate, both independent full-action contractions and the replay scripts.
145  The Cartesian check uses two independent four-spin-half layers to exercise all three recoupling transitions.
146  Direct physical-site Fourier matrix elements on the twelve-site layers also check the orbit phases, the spin-three-half amplitudes and the real-space exchange normalization.
147  [Coordinate controls](../singlet_coordinate_check.py).
```

## PROOF: singlet_residual_certificate.py
`../singlet_residual_certificate.py`  sha256 237869896cb86638

```
  1  """Replay the physical Rayleigh quotient and complementary-square bound with outward errors."""
  2  import argparse
  3  from fractions import Fraction as F
  4  import json
  5  import math
  6  from pathlib import Path
  7
  8  import numpy as np
  9  from bilayer import ROOT
 10  from certificate import save, sha
 11  from rectangular_tori import instance
 12  from singlet_coordinates import Layer, SmallLayer, MOMENTA, ZERO, neg, add, coefficients
 13  from singlet_ritz import read_trial, label
 14
 15  CAP=1000.0  # centered, unprojected highest-weight extension (see residual proof)
 16
 17
 18  def dot(x,y):
 19      """Short complex inner products followed by correctly rounded scalar accumulation."""
 20      u=x.ravel();v=y.ravel();n=len(u)//1024*1024
 21      a=np.vecdot(u[:n].reshape(-1,1024),v[:n].reshape(-1,1024))
 22      a=np.append(a,np.vdot(u[n:],v[n:]))
 23      return complex(math.fsum(a.real),math.fsum(a.imag))
 24
 25
 26  def norm(x):
 27      return math.sqrt(max(0.,dot(x,x).real))
 28
 29
 30  def outward(x,up,places=11):
 31      a=F.from_float(float(x))*10**places
 32      return F(math.ceil(a) if up else math.floor(a),10**places)
 33
 34
 35  def checked_inputs(folder,index,global_lower):
 36      idx=json.loads(index.read_bytes()); old=json.loads(global_lower.read_bytes())
 37      model=folder/'model.json'
 38      if (json.loads(model.read_bytes())!=instance(3) or idx['model']!=sha(model)
 39          or old['model']!=idx['model'] or idx['conditions']!=sha(ROOT/'input/physical_conditions.json')
 40          or old['conditions']!=idx['conditions'] or old['shape']!=idx['shape'] or idx['shape']!=[3,4]
 41          or idx['units']!=old['units'] or idx['units']!='total/J_ref'
 42          or idx['scope']!='physical-sector-eigenvalue-count' or idx['sector']!='00:0'
 43          or old['scope']!='global-ground-energy' or set(old['sectors'])!=
 44              {f'{x}{y}:{s}' for x,y in MOMENTA for s in range(25)}
 45          or idx['bindings']!=old['bindings']):
 46          raise ValueError('unmatched physical index, model, or full-sector bound')
 47      other=min(F(v) for k,v in old['sectors'].items() if k!='00:0')
 48      return idx,old,other
 49
 50
 51  def b_error(b):
 52      distance=0.
 53      for (s,k),u in b.u.items():
 54          n,m=u.shape
 55          if n>80 or m>26 or not np.all(np.isfinite(u)):
 56              raise ValueError('B frame outside arithmetic envelope')
 57          if not m:continue
 58          gram=norm(u.conj().T @ u-np.eye(m))+3e-11
 59          leak=0. if s==6 else math.sqrt(12./(2*s+2))*(norm(b.layer.plus(s,k,ZERO) @ u)+3e-11)
 60          if gram>.00001 or leak>.00001:raise ValueError('B spin and normalization error')
 61          distance=max(distance,leak+2*(gram+leak**2)+2e-13)
 62          if n:
 63              h=b.layer.h(s,k)
 64              if max(np.asarray(abs(h).sum(axis=1)).ravel())>350 or max(np.asarray(abs(h).sum(axis=0)).ravel())>350:
 65                  raise ValueError('B Hamiltonian outside the absolute matrix cap')
 66      return distance
 67
 68
 69  def raw_action(la,b,xx,z):
 70      # This replay applies each local A map to the expanded X coefficient matrix;
 71      # it reconstructs both directions and every Fourier coefficient from scratch.
 72      allq=coefficients();pieces={}; data=[]; raw_norms=[]; tests=[]
 73      for t in range(7):
 74          for kp in MOMENTA:
 75              dest=(t,kp);frame=b.u[t,neg(kp)]
 76              if not frame.shape[1]:continue
 77              terms=[]
 78              for (s,k),x in xx.items():
 79                  q=add(kp,neg(k)); c=allq.get(q,0.)
 80                  if not c or abs(t-s)>1 or (s!=t and q==ZERO) or (s==t==0):continue
 81                  input_b=b.u[s,neg(k)]
 82                  if s==t:
 83                      ba=b.layer.z(s,neg(k),neg(q),input_b)
 84                      bm=frame.conj().T @ ba
 85                      terms.append(('z',s,k,q,-c*(s+1)/s*bm))
 86                  elif t==s+1:
 87                      bm=frame.conj().T @ (b.layer.plus(s,neg(k),neg(q)) @ input_b)
 88                      terms.append(('up',s,k,q,-.5*c*math.sqrt((2*s+3)/(2*s+1))*bm))
 89                  else:
 90                      bm=frame.conj().T @ (b.layer.plus(t,neg(kp),q).conj().T @ input_b)
 91                      terms.append(('down',s,k,q,-.5*c*math.sqrt((2*t+3)/(2*t+1))*bm))
 92              if dest in xx:
 93                  x=xx[dest]
 94                  ha=la.h(t,kp)
 95                  if max(np.asarray(abs(ha).sum(axis=1)).ravel())>350 or max(np.asarray(abs(ha).sum(axis=0)).ravel())>350:
 96                      raise ValueError('absolute sparse row or column cap')
 97                  y=ha @ x+x @ b.h[t,neg(kp)].T-z*x
 98              elif terms:
 99                  y=np.zeros((la.dim(t,kp),frame.shape[1]),complex)
100              else:
101                  continue
102              if y.shape[0]>150000 or len(terms)>27:raise ValueError('arithmetic shape')
103              for kind,s,k,q,bm in terms:
104                  x=xx[s,k]
105                  if kind=='z':v=la.z(s,k,q,x)
106                  elif kind=='up':v=la.plus(s,k,q) @ x
107                  else:v=la.plus(t,kp,neg(q)).conj().T @ x
108                  y+=v @ bm.T
109              if dest in xx:tests.append(dot(xx[dest],y))
110              raw_norms.append(norm(y)**2)
111              # w is just a floating-point witness for a vector in range F_-.
112              # Its accuracy as a solution does not enter the certificate.
113              pp=la.plus(t,kp,ZERO)
114              a=pp @ y
115              rr=la.plus(t+1,kp,ZERO)
116              w=(12./(2*t+2))*(a-(12./(2*(2*t+3)))*(rr.conj().T @ (rr @ a)))
117              v=y-pp.conj().T @ w
118              pieces[label(dest)]=norm(v)
119              data.append((norm(y),norm(w),pieces[label(dest)]))
120      obs=dict(linear_real=math.fsum(x.real for x in tests),linear_imag=math.fsum(x.imag for x in tests),
121               raw_norm=math.sqrt(math.fsum(raw_norms)),projected_residual=math.sqrt(math.fsum(v*v for a,b,v in data)),
122               range_witness_norm=math.sqrt(math.fsum(b*b for a,b,v in data)),pieces=pieces)
123      return obs
124
125
126  def verify(folder,index,global_lower):
127      idx,old,other=checked_inputs(folder,index,global_lower)
128      z,frames,trial=read_trial(folder/'trial.npz')
129      if not -49<z<-46 or not np.isfinite(z):raise ValueError('center outside arithmetic envelope')
130      la=Layer(4); b=SmallLayer(Layer(2),frames)
131      db=b_error(b)
132      xx={a:np.ascontiguousarray(u @ c) for a,(u,c) in trial.items()}
133      if any(not np.isfinite(x).all() for x in xx.values()):raise ValueError('nonfinite trial')
134      xm=math.sqrt(math.fsum(norm(x)**2 for x in xx.values()))
135      if not .99<xm<1.01:raise ValueError('trial scale')
136      xn=xm*(1+1e-11)
137      da=math.sqrt(math.fsum((12./(2*s+2))*(norm(la.plus(s,k,ZERO) @ x)+1e-10*norm(x))**2
138                             for (s,k),x in xx.items()))+1e-12
139      obs=raw_action(la,b,xx,z)
140      # The direct-sum sparse/dense roundoff bound includes H_A,H_B,all 27
141      # incoming terms, their accumulation and the final projection onto range.
142      raw_error=(1e-6+CAP*db)*xn + 1e-11
143      projection_error=2e-10*(1+obs['range_witness_norm']+obs['raw_norm'])
144      inner_error=4e-12*xn*obs['raw_norm']+1e-11
145      err_mean=raw_error*xn+CAP*da*(2*xn+da)+inner_error
146      err_res=raw_error+CAP*da+projection_error
147      if (abs(obs['linear_imag'])>err_mean or not np.isfinite(err_mean+err_res)
148          or max(da,db)>1e-6):raise ValueError('uncertified centered action')
149      nlo=outward(xm*xm*(1-3e-11)-da*da,False)
150      nhi=outward(xm*xm*(1+3e-11),True)
151      if nlo<=0:raise ValueError('zero projected trial norm')
152      fl=outward(obs['linear_real']-err_mean,False);fh=outward(obs['linear_real']+err_mean,True)
153      zz=F.from_float(z)
154      mu_lo=zz+min(fl/nlo,fl/nhi);mu_hi=zz+max(fh/nlo,fh/nhi)
155      r=outward(obs['projected_residual']*(1+1e-10)+err_res,True)
156      var_cap=r*r/nlo
157      beta=F(idx['at_most_one_below'])
158      if mu_hi>=beta or mu_hi>=other:raise ValueError('physical ground not isolated')
159      # In the plane spanned by the trial and any unit y perpendicular to it,
160      # the trace is at least L+beta. Complete the scalar-vector square.
161      lower=F(old['sectors']['00:0']);steps=[]
162      for _ in range(5):
163          gamma=lower+beta-mu_hi
164          if gamma<=mu_hi:raise ValueError('insufficient complementary coercivity')
165          proposed=mu_lo-var_cap/(gamma-mu_hi)
166          lower=max(lower,F(math.floor(proposed*10**10),10**10))
167          steps.append(str(lower))
168      upper=F(math.ceil(mu_hi*10**10),10**10)
169      if lower>upper:raise ValueError('reversed energy interval')
170      lower=min(other,lower)
171      result=dict(model=idx['model'],conditions=idx['conditions'],scope='global-ground-energy',shape=[3,4],
172                  units='total/J_ref',sector='00:0',lower=str(lower),upper=str(upper),width=str(upper-lower),
173                  target=str(F(1,10000)),target_met=(upper-lower<=F(1,10000)),second_lower=str(beta),
174                  outside_sector_lower=str(other),square_steps=steps,variance_cap=str(var_cap),
175                  index=sha(index),previous=sha(global_lower),trial=sha(folder/'trial.npz'),
176                  arithmetic=dict(A_projection_distance=da,B_polar_distance=db,center=z,norm_lower=str(nlo),
177                                  norm_upper=str(nhi),centered_mean_error=err_mean,residual_error=err_res,
178                                  numerator_residual_upper=str(r),raw_operator_error=raw_error,**obs))
179      return result
180
181
182  if __name__=='__main__':
183      p=argparse.ArgumentParser(description=__doc__)
184      for key in ('folder','index','global_lower','output'):p.add_argument(key,type=Path)
185      a=p.parse_args();res=verify(a.folder,a.index,a.global_lower)
186      save(a.output,res)
187      print('global physical interval',float(F(res['lower'])),float(F(res['upper'])),
188            'width',float(F(res['width'])),'target met',res['target_met'],flush=True)
```

## PROOF: singlet_coordinates.py
`../singlet_coordinates.py`  sha256 c32020be9e40d051

```
  1  """Coupled highest-weight coordinates for the physical spin-zero bilayer at k=(0,0)."""
  2  from functools import lru_cache
  3  from itertools import product
  4  import math
  5  import numpy as np
  6  from scipy.linalg import null_space
  7  from scipy.sparse import coo_matrix
  8  from full_layer_trial import orbit, integer_action, bare_layers
  9  from rectangular_tori import _COS_R, _COS_S, _SIN_R, _SIN_S
 10  from strip_index import orthogonal
 11  from whole_layer_upper import transfer
 12
 13  MOMENTA = tuple(product(range(3), range(4)))
 14  ZERO = (0, 0)
 15  ROOTS = (_COS_R + np.sqrt(3.) * _COS_S + 1j * (_SIN_R + np.sqrt(3.) * _SIN_S)) / 2
 16
 17
 18  def add(k, q):
 19      return ((k[0] + q[0]) % 3, (k[1] + q[1]) % 4)
 20
 21
 22  def neg(k):
 23      return ((-k[0]) % 3, (-k[1]) % 4)
 24
 25
 26  def angles(k):
 27      return np.array([(4*k[0]*x+3*k[1]*y) % 12 for x,y in MOMENTA])
 28
 29
 30  def local_angles(q):
 31      return np.array([(4*q[0]*(i%3) + 3*q[1]*(i//3)) % 12 for i in range(12)])
 32
 33
 34  def coefficients():
 35      rows = transfer()
 36      if any(rows[i][j] != rows[0][(j%3-i%3)%3 + 3*((j//3-i//3)%4)]
 37             for i in range(12) for j in range(12)):
 38          raise ValueError('interlayer kernel is not a torus convolution')
 39      # Use the four integral Fourier quadratures. On this torus all coefficients are rational.
 40      from fractions import Fraction
 41      result = {}
 42      for q in MOMENTA:
 43          idx = local_angles(q)
 44          parts = [sum(w*int(a[t]) for w,t in zip(rows[0],idx))/2
 45                   for a in (_COS_R,_COS_S,_SIN_R,_SIN_S)]
 46          if any(parts[1:]):
 47              raise ValueError('the exchange kernel has a non-rational Fourier coefficient')
 48          if parts[0] != Fraction(0):
 49              result[q] = float(parts[0])
 50      return result
 51
 52
 53  class Layer:
 54      def __init__(self, d):
 55          self.d = d
 56          self.terms = bare_layers()[0 if d==4 else 1]
 57          self.h_error = 0.
 58
 59       @ lru_cache(None)
 60      def basis(self, s):
 61          return orbit(self.d, magnetic=s)
 62
 63       @ lru_cache(None)
 64      def selection(self, s, k):
 65          reps, ds, powers, pos, arg, stabilizer, size = self.basis(s)
 66          ids = np.flatnonzero(~np.any(stabilizer & (angles(k)[:,None]!=0), axis=0))
 67          lookup = np.full(len(reps), -1, dtype=np.int32)
 68          lookup[ids] = np.arange(len(ids),dtype=np.int32)
 69          return ids,lookup
 70
 71      def dim(self, s, k):
 72          return len(self.selection(s,k)[0])
 73
 74       @ lru_cache(None)
 75      def h(self, s, k):
 76          parts,den,w = integer_action(self.d,self.terms,self.basis(s),k)
 77          h, err = orthogonal(parts,den,w)
 78          self.h_error = max(self.h_error, err)
 79          if err > 1e-9 or np.max(np.diff(h.indptr))>160:
 80              raise ValueError('unresolved bare-layer matrix')
 81          return h
 82
 83       @ lru_cache(None)
 84      def zentries(self, s, k, q):
 85          src, _ = self.selection(s,k)
 86          _,dst = self.selection(s,add(k,q))
 87          digits = self.basis(s)[1]
 88          # Each sum has twelve terms. Stabilizers forbidden in the destination cancel.
 89          z = ((self.d-1)/2-digits[src])  @  ROOTS[local_angles(q)] / np.sqrt(12.)
 90          keep = dst[src]>=0
 91          return dst[src[keep]],np.flatnonzero(keep),z[keep]
 92
 93      def z(self, s, k, q, x):
 94          if q == ZERO:
 95              return x * (s/np.sqrt(12.))
 96          dst,src,values = self.zentries(s,k,q)
 97          y=np.zeros((self.dim(s,add(k,q)), x.shape[1]),dtype=complex)
 98          y[dst]=values[:,None]*x[src]
 99          return y
100
101       @ lru_cache(maxsize=144)
102      def plus(self, s, k, q):
103          reps,ds,powers,_,_,_,sizes = self.basis(s)
104          _,_,_,pos,arg,_,dsizes = self.basis(s+1)
105          src,_ = self.selection(s,k)
106          kp=add(k,q)
107          dst,lookup=self.selection(s+1,kp)
108          kp_angles=angles(kp)
109          q_angles=local_angles(q)
110          rows=[]; cols=[]; data=[]
111          for j in range(12):
112              digits=ds[src,j]
113              ix=np.flatnonzero(digits>0)
114              codes=reps[src[ix]]-powers[j]
115              orbit_id=pos[codes]
116              if np.any(orbit_id<0):
117                  raise ValueError('raising left its magnetic weight')
118              row=lookup[orbit_id]
119              keep=row>=0
120              ix=ix[keep]; codes=codes[keep]; orbit_id=orbit_id[keep]
121              n=digits[ix]
122              phase=ROOTS[(q_angles[j]-kp_angles[arg[codes]])%12]
123              values=phase*np.sqrt((sizes[src[ix]]*n*(self.d-n))/(12.*dsizes[orbit_id]))
124              rows.append(row[keep]); cols.append(ix); data.append(values)
125          return coo_matrix((np.concatenate(data),(np.concatenate(rows),np.concatenate(cols))),
126                            shape=(len(dst),len(src))).tocsr()
127
128      def highest(self, s, k, x):
129          """Remove higher-spin components; every subtracted column is in range(J_-)."""
130          if self.dim(s,k)==0 or s==6*(self.d-1):
131              return x
132          # On spin s+1 and s+2 the two nonconstant terms cancel the input exactly.
133          p=self.plus(s,k,ZERO)
134          a=p @ x
135          if s+1<6*(self.d-1):
136              r=self.plus(s+1,k,ZERO)
137              a=a-(12./(2*(2*s+3)))*(r.conj().T @ (r @ a))
138          return x-(12./(2*s+2))*(p.conj().T @ a)
139
140      def purify(self,s,k,x):
141          """Orthogonally project discovery columns using the gapped raising map."""
142          if self.dim(s,k)==0 or s==6*(self.d-1):
143              return x
144          p=self.plus(s,k,ZERO)
145          adj=p.conj().T.tocsr()
146          for _ in range(2):
147              y=p @ x
148              if np.linalg.norm(y)<1e-12:
149                  break
150              # All nonzero squared singular values of F_+ are
151              # (j-s)(j+s+1)/12. CG solves columns independently.
152              w=np.zeros_like(y)
153              v=y.copy()
154              rr=np.sum(abs(y)**2,axis=0)
155              for j in range(45):
156                  active=rr>1e-29
157                  if not np.any(active):
158                      break
159                  a=p @ (adj @ v)
160                  den=np.sum((v.conj()*a).real,axis=0)
161                  scale=np.divide(rr,den,out=np.zeros_like(rr),where=active & (den>0))
162                  w+=v*scale
163                  y-=a*scale
164                  new=np.sum(abs(y)**2,axis=0)
165                  beta=np.divide(new,rr,out=np.zeros_like(rr),where=active)
166                  v=y+v*beta
167                  rr=new
168              x=x-adj @ w
169          if np.linalg.norm(p @ x)>3e-10*max(1.,np.linalg.norm(x)):
170              raise ValueError('highest-weight purification did not converge')
171          return x
172
173
174  class SmallLayer:
175      def __init__(self,layer,frames=None):
176          self.layer=layer
177          self.u={}
178          self.h={}
179          for s in range(7):
180              for k in MOMENTA:
181                  key=(s,k);n=layer.dim(s,k)
182                  if frames is not None:
183                      u=frames[key]
184                  elif not n or s==6:
185                      u=np.eye(n,dtype=complex)
186                  else:
187                      u=null_space(layer.plus(s,k,ZERO).toarray(),rcond=1e-12)
188                  h=layer.h(s,k).toarray() if n else np.empty((0,0),complex)
189                  if frames is None and u.shape[1]:
190                      _,v=np.linalg.eigh(u.conj().T @ h @ u)
191                      u=u @ v
192                  self.u[key]=np.ascontiguousarray(u)
193                  self.h[key]=u.conj().T @ h @ u
194          for (s,k),u in self.u.items():
195              expected=layer.dim(s,k)-(layer.dim(s+1,k) if s<6 else 0)
196              if u.shape!=(layer.dim(s,k),expected):
197                  raise ValueError('incomplete highest-weight frame in one B momentum')
198          if [sum(self.u[s,k].shape[1] for k in MOMENTA) for s in range(7)]!=[132,297,275,154,54,11,1]:
199              raise ValueError('incomplete B spin multiplicities')
200
201      def transitions(self,active):
202          """All ordered spin-preserving channels, and the upward half of spin-changing channels."""
203          out=[]
204          for s,k in active:
205              b=self.u[s,neg(k)]
206              for q,c in coefficients().items():
207                  kp=add(k,q); qb=neg(q)
208                  if s and (s,kp) in active:
209                      dest=self.u[s,neg(kp)]
210                      bmat=dest.conj().T @ self.layer.z(s,neg(k),qb,b)
211                      out.append(('z',(s,k),(s,kp),q,-c*(s+1)/s*bmat))
212                  if q!=ZERO and (s+1,kp) in active:
213                      dest=self.u[s+1,neg(kp)]
214                      bmat=dest.conj().T @ (self.layer.plus(s,neg(k),qb) @ b)
215                      out.append(('+',(s,k),(s+1,kp),q,-.5*c*math.sqrt((2*s+3)/(2*s+1))*bmat))
216          return out
```

## PROOF: b_singlet_space.py
`../b_singlet_space.py`  sha256 49e3e92ab9452d1d

```
 1  """Physical singlet comparison with both low reference singlets of A and the full B(00) singlet space."""
 2  from fractions import Fraction as F
 3  import json
 4  import numpy as np
 5  from bilayer import ROOT
 6  from certificate import save,sha
 7  from four_row_bound import downward
 8  from strip_index import orbit_frame,expand_frame
 9  from strip_schur_count import audit_dense
10
11
12  def b_transition(act,parts,ham,tag,initial,total):
13      geo=orbit_frame(act.states,2,12,3,4);x,y=map(int,tag)
14      dst=((total[0]-x)%3,(total[1]-y)%4);kid=f'{dst[0]}{dst[1]}'
15      frames=expand_frame(geo,total,initial);q=parts[kid][1][0]
16      h=ham[kid][0];v,u=np.linalg.eigh(q.conj().T @ h @ q);f=expand_frame(geo,dst,q @ u)
17      digits=(act.states[:,None]//(2**np.arange(11,-1,-1)))%2
18      ph=np.exp(-2j*np.pi*np.array([x*(i%3)/3+y*(i//3)/4 for i in range(12)]))
19      z=frames*(((.5-digits) @ ph)/np.sqrt(12))[:,None]
20      return v,f.conj().T @ z
21
22
23  def calculate(folder,base,rc,trial,vc,matA,angles,ea,bh,bd,bf,parts,ham,act,shift,d,model,build,bindings,total,second_level=False):
24      import scalar_krylov
25      if build:folder.mkdir(exist_ok=False);save(folder/'model.json',model)
26      if base['model']!=sha(folder/'model.json') or base['conditions']!=sha(ROOT/'input/physical_conditions.json'):
27          raise ValueError('different product-space model')
28      n=bf.shape[1];I=np.eye(n);eye=np.eye(2*n);bvals,bu=np.linalg.eigh(bf.conj().T @ bh @ bf)
29      tx=bf @ bu;bb=tx.conj().T @ bd @ tx
30      # Every B(00) singlet is retained. Its scalar self-energy stays in P.
31      t=np.kron(matA,I)+np.kron(np.eye(2),bb)-float(shift+d)*eye
32      p0=np.diag(np.repeat(np.array(list(map(float,ea))),n)+np.tile(bvals,2)+float(shift+d)-1e-6)
33      hq=[]
34      for ka,byspin in rc.items():
35          kx,ky=map(int,ka);kb=f'{(total[0]-kx)%3}{(total[1]-ky)%4}'
36          for s,(_,_,eb) in parts[kb].items():
37              af=F(byspin[str(s)][2 if (ka=='00' and s==0) else 0])
38              hq.append(af+eb+shift+d)
39      ef=float(min(hq));scalar_floor=F(rc['00']['0'][2])
40      ch=[]
41      for tag,mult,sec in vc:
42          ener,bmat=b_transition(act,parts,ham,tag,tx,total)
43          if max(abs(ener-sec.bvals))>1e-7:raise ValueError('different B vector output ordering')
44          ch.append((tag,mult,sec,bmat))
45      tag_total=''.join(map(str,total));eta=.0004;eps=np.linalg.norm(angles)+2*parts[tag_total][0][1]+3e-8
46      terr=2*(9+5)*eps+3e-6
47      lo=min(base['sectors'].values(),key=lambda u:F(u));lo=float(F(lo))-1e-5;hi=ef
48      for _ in range(40):
49          z=(lo+hi)/2
50          if z>=ef-1e-7:hi=z;continue
51          weight=np.zeros_like(t,dtype=complex)
52          for j,eb in enumerate(bvals):
53              off=float(shift+d)+eb-1e-6;floor=float(scalar_floor)+off
54              ids=[j,j+n]
55              weight[np.ix_(ids,ids)]+=scalar_krylov.upper(z,off,floor,trial)
56          gap=ef-z-1e-7
57          for tag,mult,sec,bmat in ch:
58              # Evaluate the two-column A resolvent once for each outgoing B
59              # eigenline. The positive outer product acts in the retained B
60              # space. Keeping the full B bra and ket retains coherent mixing.
61              g=sec.unweighted(z,float(shift+d))
62              for gram,row in zip(g,bmat):
63                  weight+=(1+eta)*3*mult*np.kron(gram,np.outer(row.conj(),row))
64          weight+=((1+1/eta)*(45*eps)**2+2e-5)*eye/gap
65          pred=t+weight
66          x=np.linalg.solve(pred,t)
67          val=p0-z*eye+t @ x+x.conj().T @ t-x.conj().T @ pred @ x
68          ev,er=audit_dense((val+val.conj().T)/2)
69          # The input error multiplies the operator norm of X. A complete
70          # audited Gram spectrum gives a small certified norm even when
71          # the number of retained columns is large.
72          xx=x.conj().T @ x;vv,xe=audit_dense((xx+xx.conj().T)/2)
73          nx=np.sqrt(max(0.,vv[-1]+xe+1e-9))
74          slack=terr*(2*nx+nx**2)+3e-6*(1+nx**2/gap)+er
75          if ev[int(second_level)]>=slack:lo=z
76          else:hi=z
77      lower=downward(lo,9);sectors=dict(base['sectors']);key=tag_total+':0';sectors[key]=str(max(F(sectors[key]),lower))
78      rec=dict(model=base['model'],conditions=base['conditions'],scope='global-ground-energy',units='total/J_ref',shape=[3,4],
79               lower=str(min(map(F,sectors.values()))),sectors=sectors,singlet=str(lower),B_dimension=n,complement=ef,
80               bindings=bindings,spin_count=bindings['spin'],sector=key)
81      if second_level:
82          rec=dict(model=base['model'],conditions=base['conditions'],scope='physical-sector-eigenvalue-count',
83                   units='total/J_ref',shape=[3,4],sector=key,at_most_one_below=str(lower),
84                   B_dimension=n,complement=ef,bindings=bindings)
85      if build:save(folder/'construction.json',rec)
86      else:
87          if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('full B-singlet shorting changed')
88          save(folder/'receipt.json',rec)
89      if second_level:
90          print('physical second level >=',float(lower),'complement',ef,flush=True)
91          return
92      print('full B singlets with two low A singlets',n,'physical singlet',float(lower),'global',float(F(rec['lower'])),flush=True)
```
