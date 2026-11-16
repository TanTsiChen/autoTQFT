# Verification packet C22

```json
{
  "id": "C22",
  "created": "2026-11-15T02:09:38",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "b67f08a6bcf807a94adb0179e2620b3fac5811e2c861638bfab7e24cf7c815b1",
    "../CONTRACT.md": "2a3e6650a96ef790a33c2c5a8d29b817efb5e18e496b781810fcee3e0a0d576a",
    "../../../../autoTQFT-data/work/runs/fibonacci-3x4-singlet-1e8-20261115/replay.json": "1e8241afc29213fb3e34490644ec3dfbb2cc5b86ce2637fb4fe3442622da8150",
    "../journal/rectangular-singlet-precision.md": "5eaf50f5637dc5951624a63d61b036127280be9e1bd13e4cff153619b0249d7d",
    "../singlet_precision.py": "d03cd2df104283cf430147eb9c6348a4890c0f84a313a9bbd096b0799bc63383",
    "../singlet_tight_certificate.py": "218244e14614075424fa84991bf6ddad9ac5d129450111d626349e87c42914c3"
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
`../RESULTS.md`  sha256 b67f08a6bcf807a9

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
 89  | 3x4 | −47.8768295235574 | −47.8768295221328 | 0.0000000014246 |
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
116
117
118  ### Certified 1e-8 total-energy accuracy on 3x4
119
120  At λ = 1 the full physical ground energy lies in [−47.8768295235574, −47.8768295221328] in units of J_ref. Its width is exactly 1.4246 × 10⁻⁹. Four refinements of the earlier physical trial reduce the full-sector residual to 1.425390881 × 10⁻⁵. A separate verifier bounds the normalized physical variance by 2.32820 × 10⁻¹⁰ and the centered Rayleigh numerator error by 1.311 × 10⁻¹⁰. The established second-level count and complementary square give the SOS lower endpoint. The variational upper endpoint uses the same twelve-rung Hamiltonian. [Derivation, trial and replay](journal/rectangular-singlet-precision.md).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 2a3e6650a96ef790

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
37  - 2026-11-15. Tighten the periodic 3x4 certification to an absolute total-energy width of 1e-8 in J_ref units. Reuse the previously certified physical sector and assess the gap between the SOS lower and variational upper endpoints.
```

## CONTEXT: replay.json
`../../../../autoTQFT-data/work/runs/fibonacci-3x4-singlet-1e8-20261115/replay.json`  sha256 1e8241afc29213fb

```
  1  {
  2    "arithmetic": {
  3      "center": -47.87682952226433,
  4      "linear_imag": 1.6691020078847587e-16,
  5      "linear_real": 4.1484255557449155e-13,
  6      "mean": {
  7        "A_assembly": 1.5060069905227264e-12,
  8        "A_distance": 4.292569424221799e-13,
  9        "B_assembly": 2.6875389974302387e-13,
 10        "B_distance": 3.8712866591420355e-12,
 11        "bare_error": 1.1634088079138322e-10,
 12        "computed": 4.148440313530633e-13,
 13        "exchange_error": 1.470335968976742e-11,
 14        "raw_mean_error": 1.3106424049425505e-10
 15      },
 16      "mean_error": 1.3108213855562684e-10,
 17      "norm_lower": "499999999985013/500000000000000",
 18      "norm_upper": "1000000000030027/1000000000000000",
 19      "numerator_residual_upper": "953651873/62500000000000",
 20      "pieces": {
 21        "0-00": 2.2690585660773386e-06,
 22        "0-01": 1.2848459960616968e-07,
 23        "0-02": 3.7770252433045545e-07,
 24        "0-03": 1.2848459960419702e-07,
 25        "0-10": 2.3676585053820723e-07,
 26        "0-11": 1.1769576255989543e-07,
 27        "0-12": 2.4512374420148287e-07,
 28        "0-13": 1.1768698030393874e-07,
 29        "0-20": 2.3676585054235644e-07,
 30        "0-21": 1.1768698030548873e-07,
 31        "0-22": 2.4512374420056246e-07,
 32        "0-23": 1.1769576256137224e-07,
 33        "1-00": 2.2956465009615618e-06,
 34        "1-01": 4.612783597162785e-06,
 35        "1-02": 2.1447329404511052e-06,
 36        "1-03": 4.612783597017874e-06,
 37        "1-10": 2.3910940736943737e-06,
 38        "1-11": 4.149161566741871e-06,
 39        "1-12": 2.5459791858559294e-06,
 40        "1-13": 4.127014012855399e-06,
 41        "1-20": 2.3910940735923736e-06,
 42        "1-21": 4.1270140128083185e-06,
 43        "1-22": 2.545979185855228e-06,
 44        "1-23": 4.14916156669388e-06,
 45        "2-00": 2.492307416806687e-06,
 46        "2-01": 1.2346425503813734e-06,
 47        "2-02": 2.2114493085678753e-06,
 48        "2-03": 1.2346425503849347e-06,
 49        "2-10": 2.8393305148114864e-06,
 50        "2-11": 1.5433720960754024e-06,
 51        "2-12": 2.446525661125516e-06,
 52        "2-13": 1.544647512756705e-06,
 53        "2-20": 2.8393305148110023e-06,
 54        "2-21": 1.54464751275591e-06,
 55        "2-22": 2.4465256611254054e-06,
 56        "2-23": 1.543372096075552e-06,
 57        "3-00": 1.6641831515992586e-07,
 58        "3-01": 2.339860681425131e-07,
 59        "3-02": 1.5488217381031824e-07,
 60        "3-03": 2.3398606814255646e-07,
 61        "3-10": 1.5821821768892148e-07,
 62        "3-11": 2.1315225447674222e-07,
 63        "3-12": 1.4873702644391827e-07,
 64        "3-13": 2.1286507018805265e-07,
 65        "3-20": 1.5821821768880832e-07,
 66        "3-21": 2.1286507018808998e-07,
 67        "3-22": 1.4873702644405422e-07,
 68        "3-23": 2.1315225447711425e-07,
 69        "4-00": 5.890762373419431e-08,
 70        "4-01": 3.56544140396773e-08,
 71        "4-02": 5.104164948654492e-08,
 72        "4-03": 3.565441403973036e-08,
 73        "4-10": 4.770710969350503e-08,
 74        "4-11": 3.758465759655649e-08,
 75        "4-12": 5.045332122878373e-08,
 76        "4-13": 3.748941800590925e-08,
 77        "4-20": 4.770710969366538e-08,
 78        "4-21": 3.748941800595295e-08,
 79        "4-22": 5.045332122873721e-08,
 80        "4-23": 3.7584657596499476e-08,
 81        "5-01": 3.5038921332655657e-09,
 82        "5-02": 3.72809422844552e-09,
 83        "5-03": 3.5038921332662113e-09,
 84        "5-10": 3.21775092052712e-09,
 85        "5-11": 3.2248402573963213e-09,
 86        "5-12": 3.6330359702679756e-09,
 87        "5-13": 3.2236373278983662e-09,
 88        "5-20": 3.217750920526974e-09,
 89        "5-21": 3.223637327899337e-09,
 90        "5-22": 3.633035970266447e-09,
 91        "5-23": 3.224840257397062e-09,
 92        "6-00": 3.739254366991847e-09
 93      },
 94      "projected_residual": 1.4253908808354642e-05,
 95      "range_witness_norm": 0.03339057241649042,
 96      "raw_norm": 0.01968191736878366,
 97      "residual_error": 1.0045211581095736e-06
 98    },
 99    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
100    "index": "2543c31e1841df7e69c8959925dbb336d83de8ead3e79412ec66b8cd72aed5e2",
101    "lower": "-239384147617787/5000000000000",
102    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
103    "outside_sector_lower": "-4778995093/100000000",
104    "previous": "4d555748305d8f6893f438b5b6862105924b3fab776475fff6158f75e15765ff",
105    "scope": "global-ground-energy",
106    "second_lower": "-9535305453/200000000",
107    "sector": "00:0",
108    "sector_certificate": "5983138573d01ffe1d29ab8b8812cb0c2e999c31f0d861d4822ee3946b42b777",
109    "shape": [
110      3,
111      4
112    ],
113    "square_steps": [
114      "-478768295235577/10000000000000",
115      "-239384147617787/5000000000000",
116      "-239384147617787/5000000000000",
117      "-239384147617787/5000000000000",
118      "-239384147617787/5000000000000",
119      "-239384147617787/5000000000000"
120    ],
121    "target": "1/100000000",
122    "target_met": true,
123    "trial": "f7f46de5e5cdd6d3b45fb452885144d9ff573b28df2af3929e8206ae599dba54",
124    "units": "total/J_ref",
125    "upper": "-29923018451333/625000000000",
126    "variance_upper": "909451894876408129/3906249999882914062500000000",
127    "width": "7123/5000000000000"
128  }
```

## PROOF: rectangular-singlet-precision.md
`../journal/rectangular-singlet-precision.md`  sha256 5eaf50f5637dc595

```
  1  # Precision of the physical 3 × 4 singlet certificate
  2
  3  On the periodic Fibonacci bilayer at λ = 1, the ground energy satisfies
  4
  5      −47.8768295235574 ≤ E₀/J_ref ≤ −47.8768295221328.
  6
  7  The exact rational width is 7123/5,000,000,000,000 = 1.4246 × 10⁻⁹.
  8
  9  The 3 × 4 certificate uses the physical second eigenvalue bound β = −47.676527265 in the zero-momentum singlet.
 10  The other spin and momentum sectors have a common lower bound of −47.78995093.
 11  Energies here are total energies divided by J_ref.
 12  The complementary square, the conventions for spin coupling, the periodic Hamiltonian and its exact Fourier coefficients are given in the [preceding proof](rectangular-singlet-residual.md).
 13
 14  ## Refining the physical trial
 15
 16  The search starts from the previous trial at −47.87682871508996.
 17  At each step all Schmidt columns of the current state remain in the next trial space.
 18  The dominant singular directions of the full residual in each spin and momentum block and their first three bare A-layer Krylov iterates enlarge this space.
 19  A Ritz calculation determines the new coefficients, and the full physical action gives the stopping test.
 20
 21  | Refinements | A columns in the new Ritz space | Full residual norm |
 22  |---:|---:|---:|
 23  | 0 | previous trial | 3.272762681 × 10⁻³ |
 24  | 1 | 2,080 | 5.444512733 × 10⁻⁴ |
 25  | 2 | 2,610 | 1.355685575 × 10⁻⁴ |
 26  | 3 | 2,704 | 4.738272689 × 10⁻⁵ |
 27  | 4 | 2,459 | 1.425390881 × 10⁻⁵ |
 28
 29  Counting all 71 occupied spin and momentum blocks gives 923 Schmidt columns in the final trial, with layer spins from zero through five.
 30  The physical singlet sector has dimension 14,011,136.
 31  The independent action also includes outgoing layer spin six.
 32  For example, its contribution to the unpadded residual norm is 3.7393 × 10⁻⁹.
 33  The four refinements and their residual checks took 631.58 seconds, with a measured peak resident set of 24,415,862,784 bytes.
 34  [Refinement code](../singlet_refinement.py).
 35
 36  ## Centered quadratic form
 37
 38  Let Xₐ be the coefficient matrix of one pair of opposite layer momenta and equal layer spin.
 39  Its entries are the binary64 numbers obtained by multiplying the two saved Schmidt factors.
 40  These entries define the trial before its A spin projection.
 41  The definition requires no accuracy assumption about how the variational search generated the factors.
 42  The exact B coordinates use the isometric polar factors of the projected B frames.
 43  Let K denote the unprojected, Hermitian highest-weight action formed with these exact B frames, including the shift −zI.
 44  Writing P for the direct sum of exact highest-weight projections on A, the projected operator PKP is the exact centered physical Hamiltonian in the coupled singlet coordinates.
 45  The unnormalized centered trial numerator is ⟨PX,KPX⟩.
 46
 47  The verifier evaluates the real part of ⟨X,KX⟩ block by block.
 48  A non-diagonal Hermitian pair contributes twice the real part of its single directed matrix element.
 49  For an edge a→d acting through A and B matrices, an error ε in its action on Xₐ contributes at most ||X_d||_F ε to the quadratic form.
 50  Consequently even the roundoff on an edge between weakly populated sectors carries both trial weights.
 51  Bare terms are handled separately on each occupied block.
 52  Within a block the calculation applies H_A to X, adds the bare B action and subtracts zX before taking the inner product.
 53  An independent calculation applies every directed edge, including those landing outside the support of X, to bound the full residual norm.
 54
 55  ## Certified arithmetic
 56
 57  Use u = 2⁻⁵³ and gₙ = 8nu/(1−8nu).
 58  For a complex matrix product with inner dimension n, the entrywise error is bounded by gₙ times the product of the absolute operand matrices.
 59  The induced norm of an entrywise absolute sparse matrix is at most the square root of its largest row sum times its largest column sum.
 60  Observed sparse shapes and the integer Hamiltonian quadrature bounds from the [coordinate replay](../singlet_residual_certificate.py) apply throughout.
 61  The endpoints are rounded outwards with rational arithmetic.
 62
 63  For a supplied B frame V, the verifier bounds the Gram defect by the computed ||V†V−I||_F plus gₙ||V||²_F and the identity-subtraction allowance.
 64  The exact raising gap at magnetic weight s is 2s+2 for J₋J₊ on the orthogonal complement of the highest weights.
 65  This gives a bound l on the distance to that subspace from the measured raising residual.
 66  If the Gram defect bound is h, the displacement to the exact isometric polar frame is at most l+2(h+l²).
 67  Each momentum has the full number of B highest weights.
 68  For a sparse spin transfer the normalized site-space absolute norm caps are 7 and 3.5 on A and B raising maps.
 69  The longitudinal caps are 5.2 and 1.74.
 70  Each local symbol, its orbit normalization and coalescing at most twelve contributions cost at most 128u times the corresponding site-space cap.
 71  Application to a vector incurs the additional twelve-term dot-product allowance.
 72  Compressing the B map propagates the two frame displacements, the local matrix error and its dense matrix-product error in order.
 73  The A action then uses this B error and the row and column sums of the computed B compression.
 74  The verifier records separate bare-layer, exchange, and spin-projection allowances. [Quadratic-form arithmetic](../singlet_precision.py).
 75
 76  Put e = X−PX and let d bound ||e|| in the direct-sum Frobenius norm.
 77  Each block contributes at most 12||F⁺₀Xₐ||²_F/(2s+2) to d², including its measured spin-action error.
 78  The correction to the centered numerator is
 79
 80      ⟨PX,KPX⟩ − ⟨X,KX⟩ = −2 Re⟨e,KX⟩ + ⟨e,Ke⟩.
 81
 82  Thus its absolute value is at most 2d||KX||+1000d².
 83  The independent residual replay supplies an upper bound on the unprojected ||KX||, and the previous operator estimate gives ||K||<1000.
 84  The exact squared norm of the projected trial is ||X||²−||e||².
 85  These two estimates enclose its normalized physical Rayleigh mean μ.
 86  The centered residual norm divided by the lower trial norm bounds the standard deviation about μ as well.
 87
 88  For a prior energy lower bound L and a certified variance v, the square on the orthogonal complement yields the lower endpoint
 89
 90      μ_lower − v/(L+β−2μ_upper),
 91
 92  provided the displayed denominator is positive.
 93  Inserting the resulting lower bound back into the denominator preserves the certificate.
 94  The global variational upper endpoint is μ_upper rounded up.
 95  The new construction uses the same finite-system SOS on twelve rungs.
 96  [Verifier and rational endpoints](../singlet_tight_certificate.py).
 97
 98  ## Physical enclosure and replay
 99
100  For the final trial the measured centered residual is 1.42539088084 × 10⁻⁵.
101  Its certified upper bound after normalization is 1.525844 × 10⁻⁵, rounded upwards.
102  The physical variance is therefore at most 2.32820 × 10⁻¹⁰.
103  The inherited second-level lower bound and the trial energy differ by more than 0.20030.
104  For the real centered numerator, the bare-layer and interlayer arithmetic errors are at most 1.164 × 10⁻¹⁰ and 1.471 × 10⁻¹¹, respectively.
105  The full numerator error including spin projection is below 1.311 × 10⁻¹⁰.
106  Starting at −47.8768838752, the first two square completions give the downward-rounded lower endpoints −47.8768295235577 and −47.8768295235574.
107  The outward-rounded Rayleigh upper bound is −47.8768295221328.
108  The other spin and momentum sectors lie above both endpoints.
109
110  The input manifest and receipts are in `autoTQFT-data/work/runs/fibonacci-3x4-singlet-1e8-20261115`.
111  Search and certification compute the physical action in different contraction orders.
112  The run includes its binary64 trial, initial sector and model bindings, arithmetic allowances and endpoint receipts.
113  The first evaluation of the physical certificate took 169.77 seconds and used a peak resident set of 17,097,605,120 bytes.
114  A second process using two threads reproduced the rational endpoints in 169.30 seconds.
115  The previous trial with the refined scalar verifier gives an interval of width 5.35216733 × 10⁻⁵.
116  This comparison quantifies the part of the improvement from refining the physical trial itself.
117  [Trial and arithmetic controls](../singlet_precision_check.py).
```

## PROOF: singlet_precision.py
`../singlet_precision.py`  sha256 d03cd2df104283cf

```
  1  """Certified centered quadratic form using sector weights and a posteriori binary64 errors."""
  2  import math
  3  import numpy as np
  4
  5  from singlet_coordinates import ZERO, add, neg, coefficients
  6  from singlet_residual_certificate import dot, norm
  7
  8  U=2.**-53
  9
 10
 11  def gamma(n):
 12      t=8*n*U
 13      return t/(1.-t)
 14
 15
 16  def upper_norm(x):
 17      return norm(x)*(1.+2e-12)+1e-290
 18
 19
 20  def matrix_cap(a):
 21      """An upper bound on the absolute operator norm, for a sparse or dense matrix."""
 22      if not a.shape[0] or not a.shape[1]:return 0.
 23      ab=abs(a)
 24      rows=float(np.max(np.asarray(ab.sum(axis=1))))
 25      cols=float(np.max(np.asarray(ab.sum(axis=0))))
 26      return math.sqrt(rows*cols)*(1+2e-12)+1e-290
 27
 28
 29  def sparse_cap(h):
 30      a=matrix_cap(h)
 31      n=max(np.diff(h.indptr),default=0)
 32      return a,gamma(n)*a
 33
 34
 35  def frame_errors(b):
 36      out={}
 37      for (s,k),v in b.u.items():
 38          n,m=v.shape
 39          if not m:continue
 40          if n>80 or m>26:raise ValueError('unexpected B dimensions')
 41          vnorm=upper_norm(v)
 42          gram=v.conj().T @ v
 43          eg=(upper_norm(gram-np.eye(m))+gamma(n)*vnorm**2+5*U*(vnorm**2+math.sqrt(m)))
 44          leak=0.
 45          if s<6:
 46              p=b.layer.plus(s,k,ZERO)
 47              # Assembly and coalescing of up to twelve site symbols, then a
 48              # twelve-term sparse dot. The unnormalized site-space cap is 3.5.
 49              leak=math.sqrt(12./(2*s+2))*(upper_norm(p @ v)+(128*U+gamma(12))*3.5*vnorm)
 50          out[s,k]=leak+2*(eg+leak*leak)+5*U
 51          if out[s,k]>1e-6:raise ValueError('B polar frame')
 52      return out
 53
 54
 55  def b_compression(b,src,dst,q,kind,frame_dist):
 56      s,k=src;t,kp=dst
 57      v=b.u[s,neg(k)];w=b.u[t,neg(kp)]
 58      if kind=='z':
 59          work=b.layer.z(s,neg(k),neg(q),v)
 60          absop=1.74
 61          op_error=(128*U+gamma(12))*absop
 62          multiplier=-(s+1)/s
 63      else:
 64          op=b.layer.plus(s,neg(k),neg(q))
 65          work=op @ v;absop=3.5
 66          op_error=(128*U+gamma(12))*absop
 67          multiplier=-.5*math.sqrt((2*s+3)/(2*s+1))
 68      prod=w.conj().T @ work
 69      c=coefficients()[q]*multiplier
 70      bm=c*prod
 71      nw=upper_norm(w);nv=upper_norm(v);nwork=upper_norm(work)
 72      source_error=frame_dist[s,neg(k)]
 73      dest_error=frame_dist[t,neg(kp)]
 74      # True polar frames are isometries. Intermediate matrix roundoff uses
 75      # Frobenius absolute operands. Only the source operator is sparse.
 76      err=absop*(dest_error+source_error+dest_error*source_error)
 77      err+=(1+dest_error)*op_error*nv+gamma(w.shape[0])*nw*nwork
 78      berr=abs(c)*(err+12*U*(upper_norm(prod)+err))
 79      return bm,berr
 80
 81
 82  def precise_mean(la,b,xx,z):
 83      bd=frame_errors(b);qcs=coefficients()
 84      nx={a:upper_norm(x) for a,x in xx.items()}
 85      vals=[];errs=[];abs_bare=[];a_leak2=[];details={}
 86      for (s,k),x in xx.items():
 87          h=la.h(s,k); hcap,hround=sparse_cap(h)
 88          if hcap>350 or la.h_error>1e-9:raise ValueError('A matrix cap')
 89          h_assembly=la.h_error
 90          hb=b.layer.h(s,neg(k)).toarray()
 91          bhcap=matrix_cap(hb); v=b.u[s,neg(k)]
 92          nv=upper_norm(v);rho=bd[s,neg(k)]
 93          hv=hb @ v
 94          bm=v.conj().T @ hv
 95          # Keep induced operator norms for the middle factor, including its
 96          # measured assembly error. Frobenius factors bound entrywise products.
 97          hb_error=bhcap*(2*rho+rho*rho)
 98          hb_error+=(1+rho)*(b.layer.h_error*nv+gamma(len(hb))*bhcap*nv)
 99          hb_error+=gamma(len(hb))*nv*upper_norm(hv)
100          xnorm=nx[s,k]
101          centered=h @ x+x @ bm.T-z*x
102          contribution=dot(x,centered).real
103          vals.append(contribution)
104          arithmetic=(hround+h_assembly+hb_error+gamma(bm.shape[0])*matrix_cap(bm)
105                      +12*U*(hcap+matrix_cap(bm)+abs(z)))*xnorm
106          err=xnorm*arithmetic+2e-12*xnorm*upper_norm(centered)
107          errs.append(err);abs_bare.append(err)
108          p=la.plus(s,k,ZERO)
109          le=math.sqrt(12./(2*s+2))*(upper_norm(p @ x)+(128*U+gamma(12))*7*xnorm)
110          a_leak2.append(le*le)
111      details['bare_error']=math.fsum(abs_bare)
112      bterms=[]
113      for (s,k),x in xx.items():
114          a=(s,k)
115          for q in qcs:
116              kp=add(k,q)
117              for tt,kind in ((s,'z'),(s+1,'up')):
118                  d=(tt,kp)
119                  if d not in xx or (kind=='z' and (not s or a>d)) or (kind=='up' and q==ZERO):continue
120                  y=xx[d]
121                  bm,be=b_compression(b,a,d,q,kind,bd)
122                  if kind=='z':
123                      work=la.z(s,k,q,x);acap=5.2
124                  else:
125                      work=la.plus(s,k,q) @ x;acap=7.
126                  action=work @ bm.T
127                  multiplicity=1 if d==a else 2
128                  vals.append(multiplicity*dot(y,action).real)
129                  op_error=(128*U+gamma(12))*acap
130                  bcap=matrix_cap(bm)
131                  # ||exact B map|| <= ||stored B||+be.
132                  er=(op_error*(bcap+be)+acap*be)*nx[a]
133                  er+=gamma(bm.shape[1])*bcap*upper_norm(work)
134                  er=nx[d]*er+2e-12*nx[d]*upper_norm(action)
135                  bterms.append(multiplicity*er)
136      errs.extend(bterms)
137      da=math.sqrt(math.fsum(a_leak2))*(1+1e-12)+1e-19
138      raw_error=math.fsum(errs)*(1+1e-10)+2e-14
139      details.update(exchange_error=math.fsum(bterms),A_distance=da,B_distance=max(bd.values()),
140                     A_assembly=la.h_error,B_assembly=b.layer.h_error,
141                     computed=math.fsum(vals),raw_mean_error=raw_error)
142      return details
```

## PROOF: singlet_tight_certificate.py
`../singlet_tight_certificate.py`  sha256 218244e146140754

```
 1  """Outward 3x4 total-energy endpoints from a centered mean and a separate norm certificate."""
 2  import argparse
 3  from fractions import Fraction as F
 4  import json
 5  import math
 6  from pathlib import Path
 7  import time
 8
 9  import numpy as np
10  from certificate import save,sha
11  from singlet_coordinates import Layer,SmallLayer
12  from singlet_ritz import read_trial
13  from singlet_precision import precise_mean
14  from singlet_residual_certificate import CAP,checked_inputs,norm,outward,raw_action
15
16
17  def endpoints(prior,other,beta,z,nlo,nhi,centered,err,r):
18      if not nlo>0 or nhi<nlo or r<0 or err<0:raise ValueError('invalid input interval')
19      fl=outward(centered-err,False,15)
20      fu=outward(centered+err,True,15)
21      mu_lo=z+min(fl/nlo,fl/nhi)
22      mu_hi=z+max(fu/nlo,fu/nhi)
23      if not mu_lo<=mu_hi<min(other,beta):raise ValueError('unresolved ground sector')
24      var=r*r/nlo
25      lower=prior; steps=[]
26      for _ in range(6):
27          gap=lower+beta-2*mu_hi
28          if gap<=0:raise ValueError('insufficient complement')
29          lower=max(lower,F(math.floor((mu_lo-var/gap)*10**13),10**13))
30          steps.append(str(lower))
31      lower=min(lower,other)
32      upper=F(math.ceil(mu_hi*10**13),10**13)
33      if upper<lower:raise ValueError('inconsistent physical enclosure')
34      return lower,upper,var,steps
35
36
37  def verify(folder,index,global_lower,previous):
38      idx,base,other=checked_inputs(folder,index,global_lower)
39      previous_cert=json.loads(previous.read_bytes())
40      if (previous_cert['index']!=sha(index) or previous_cert['previous']!=sha(global_lower)
41          or any(previous_cert[k]!=base[k] for k in ('model','conditions','units','scope','shape'))
42          or previous_cert['sector']!='00:0'
43          or F(previous_cert['upper'])-F(previous_cert['lower'])!=F(previous_cert['width'])):
44          raise ValueError('different previous physical certificate')
45      z,frames,trial=read_trial(folder/'trial.npz')
46      if not -49.<z<-46.:raise ValueError('center or model outside arithmetic envelope')
47      la=Layer(4); b=SmallLayer(Layer(2),frames)
48      xx={a:np.ascontiguousarray(u @ c) for a,(u,c) in trial.items()}
49      del trial
50      if any(not np.all(np.isfinite(x)) for x in xx.values()):raise ValueError('nonfinite trial')
51      xm=math.sqrt(math.fsum(norm(x)**2 for x in xx.values()))
52      if not .99<xm<1.01:raise ValueError('invalid trial scale')
53      start=time.monotonic()
54      mean=precise_mean(la,b,xx,z)
55      print('weighted quadratic form',mean, 'elapsed',round(time.monotonic()-start),flush=True)
56      obs=raw_action(la,b,xx,z)
57      da,db=mean['A_distance'],mean['B_distance']
58      xn=xm*(1+1e-11)
59      if max(da,db)>1e-7:raise ValueError('physical frame leakage')
60      # Use the independently bounded coarse action for the variance. Its
61      # norm, and not the global Hamiltonian norm, controls the linear error
62      # of projecting the centered Rayleigh numerator onto exact A spin.
63      raw_error=(1e-6+CAP*db)*xn+1e-11
64      raw_norm=obs['raw_norm']*(1+3e-12)+raw_error
65      err_mean=mean['raw_mean_error']+2*da*raw_norm+CAP*da*da+1e-15
66      err_res=raw_error+CAP*da+2e-10*(1+obs['range_witness_norm']+obs['raw_norm'])
67      if (abs(obs['linear_imag'])>raw_error*xn+1e-11
68          or abs(mean['computed']-obs['linear_real'])>raw_error*xn+err_mean
69          or not math.isfinite(err_mean+err_res)):
70          raise ValueError('inconsistent centered actions')
71      nlo=outward(xm*xm*(1-3e-11)-da*da,False,15)
72      nhi=outward(xm*xm*(1+3e-11),True,15)
73      r=outward(obs['projected_residual']*(1+1e-10)+err_res,True,15)
74      beta=F(idx['at_most_one_below'])
75      lower,upper,var,steps=endpoints(F(previous_cert['lower']),other,beta,F.from_float(z),
76                                      nlo,nhi,mean['computed'],err_mean,r)
77      target=F(1,10**8)
78      return dict(scope=base['scope'],shape=base['shape'],units=idx['units'],sector='00:0',
79                  model=idx['model'],conditions=idx['conditions'],index=sha(index),previous=sha(previous),
80                  sector_certificate=sha(global_lower),trial=sha(folder/'trial.npz'),
81                  lower=str(lower),upper=str(upper),width=str(upper-lower),target=str(target),
82                  target_met=(upper-lower<=target),second_lower=str(beta),outside_sector_lower=str(other),
83                  variance_upper=str(var),square_steps=steps,
84                  arithmetic=dict(mean=mean,center=z,mean_error=err_mean,residual_error=err_res,
85                                  norm_lower=str(nlo),norm_upper=str(nhi),numerator_residual_upper=str(r),**obs))
86
87
88  if __name__=='__main__':
89      p=argparse.ArgumentParser(description=__doc__)
90      for key in ('folder','index','global_lower','previous','output'):p.add_argument(key,type=Path)
91      a=p.parse_args()
92      result=verify(a.folder,a.index,a.global_lower,a.previous)
93      save(a.output,result)
94      print('global physical interval',float(F(result['lower'])),float(F(result['upper'])),
95            'width',float(F(result['width'])),'passes',result['target_met'],flush=True)
```
