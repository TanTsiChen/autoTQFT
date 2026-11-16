# Ground energy of the periodic Fibonacci bilayer

The two results submitted for collaborator review concern identity-periodic boundaries and lambda=1, with all eight physical states on every rung.
They are complete finite-system SOS bounds. The squares may act on the entire lattice.
The proof status is **PROVED, independent specialist review pending**.

| Torus | Certified total-energy interval in J_ref units | Width |
|---|---|---:|
| 3x3 | [−29.449753256776, −29.449753241736711] | < 1.5040e-8 |
| 3x4 | [−47.8768295235574, −47.8768295221328] | 1.4246e-9 |

[Original compact evidence](evidence/README.md) and [publication checks](journal/publication-check-20261116.md) accompany the proofs below.
No external 3x4 ED reference enters the certificate, and energy agreement does not establish a phase or an excitation gap.

For the periodic 3x3 Fibonacci spin-(3/2,1/2) bilayer at lambda=1, the complete-system SOS lower bound is **−29.449753256776** in units of J_ref. The matched numerical ED total energy is −29.449753241745466 (residual 9.3146534380855954e-9). Their absolute difference is **1.5030534 × 10⁻⁸**, meeting both the current 1e-4 target and the earlier 1e-6 target.

An independent physical Rayleigh quotient bounds the other side. The physical ground energy obeys the following interval, rounded outwards.

    −29.449753256776 ≤ E₀/J_ref ≤ −29.449753241736711.

The width using the exact Rayleigh quotient is below 1.5040 × 10⁻⁸. The construction reads the Hamiltonian, two integer trial vectors and the reference-layer frames. The ED benchmark enters only the final comparison.

## Complete-system SOS

A single density on all nine rungs gives all of the previous shared-row and six-spin marginal equalities by partial trace. Completing the interlayer Fourier spin squares supplies two reference layer Hamiltonians and a positive remainder. A verified finite-rank lower comparison limits the number of levels below −29.425 to two across all nine momenta. Two disjoint, entirely lower spectral-inclusion intervals exhaust that count. Temple's inequality applied to the lower trial gives the certified rational shift −3681219157097/125000000000. The certificate represents positivity at the complete finite operator-algebra SOS level. Its square root acts on the entire lattice. [Proof and arithmetic enclosures](journal/global-spectral-proof.md).

## Ceiling for the preceding local relaxation

With arbitrary Hermitian multipliers on the 512-dimensional shared row, the 4096-dimensional A marginal and the 64-dimensional B marginal, the preceding local level has optimum at most −29.45013730815144, rounded up. Its total-energy difference to the ED benchmark is at least 0.00038406640597596. The exact physical energy of the positive quadratic correction improves the earlier ceiling of −29.449761594121. This proves that the original local level cannot reach the current 1e-4 target. [Local feasible-family construction](journal/full-hermitian-proof.md) and [sharper local ceiling](journal/global-spectral-proof.md#ceiling-on-the-preceding-local-relaxation).

The best independently replayed SOS lower certificate at the preceding local level was −30.1258470513068516689. A 17-evaluation unrestricted numerical search attained −30.097246605991245 at that level.

## Tightening the lower bound

| SOS decomposition | Global lower bound | Difference from ED |
|---|---:|---:|
| Four-rung plaquette | -48.017601 | 18.567848 |
| Full layers with a common plaquette-square weight | -30.986422 | 1.536668 |
| Full layers with three Fourier-star weights | -30.946609 | 1.496855 |
| Full layers and a translated six-rung strip | -30.599359 | 1.149605 |
| Average of rotated strips with axial couplings | -30.352227 | 0.902473 |
| Rotated strips, weights refined by component Rayleigh cuts | -30.299681 | 0.849927 |
| Full shared-row consistency, eight chirality multipliers in the lower witness | -30.266877 | 0.817123 |
| Added whole-layer/strip consistency, exchange and chirality multipliers | -30.161741 | 0.711987 |
| Added six disjoint-exchange product multipliers | -30.125848 | 0.676094 |
| Complete global state, all nine momenta and the certified spectral count | **-29.449753256776** | **1.5030534 × 10⁻⁸** |

All table bounds round down. The differences use the exact rationals.
The preceding local primal requires agreement of the entire shared row (dimension
512), the six A spins (4096) and the six B spins (64), in both directions.
The previous constructive search used 29 independent scalar directions after reduction.
The floating trial at the best retained coefficients was -30.125387116203036.
Gram repair and rationalization account for about 0.000460 of the gap.

A separate exact certificate for the 29-dimensional scalar multiplier space
gives an upper limit of -29.641093804086830 (rounded upward). Thirty
compatible affine energy inequalities give positive rational weights whose
29 slopes cancel. Thus all multipliers in this search space leave a
difference from ED of at least 0.19134056234136. The argument imposes
29 scalar constraints on the trial mixture. It supplies no upper limit
below ED for arbitrary Hermitian multipliers.

The old -29.640123026717138 ceiling was proved for the parallel-strip
relaxation before either whole-layer/strip constraint was added. It
remains a historical comparison for that level. The full-matrix formulation,
the lower-witness construction and the complete-marginal upper witness are
given in the [layer-strip proof](journal/layer-proof.md).

## Verification and cost

SU(2) invariance allows the complete component weight spaces M=1/2 in
each layer and M=0 on the strip. Translation characters give nine A-layer
blocks of dimension 3364, nine B-layer blocks of dimension 14 and three
strip blocks of dimensions 11384, 11370 and 11370. The full 3 by 3
Hamiltonian has 207 scalar terms after wrapping and collecting multiplicities.
Verification rebuilds the entire coefficient map and checks every saved
Gaussian-integer triangular factor. Directed dyadic enclosures of sqrt(3)
and the exact residual row bounds make each Gram positive after repair.
The previous suite of sixteen tests covers the physical Hamiltonian, complete
marginal maps, arbitrary complex coherences, pair-product actions and
cancellation, charge reductions and the integer Rayleigh contraction.

The two searches took 134.76 and 213.53 seconds. The first layer-consistent
Gram construction and replay took 198.53 and 134.46 seconds. The four-spin
refinement took 211.94 and 143.06 seconds. Peak resident memory of the
refinement was 11954782208 bytes in construction and 7145701376 bytes in
replay. The exact physical trial replay took 7.58 seconds. The scalar ceiling construction and replay took 66.67 and 19.47 seconds. The physical
dimension is 8^9. The 17-evaluation full-matrix bundle took 68.97 seconds. The complete ceiling verification took 97.92 seconds and 2,729,852,928 resident bytes on replay. A fresh independent replay of the earlier lower factors took 134.24 seconds. All witnesses were constructed independently of the ED states and energy. Independent specialist review is pending.

The complete magnetic space has 14,368,844 states. The largest momentum contains 1,596,620. The finite Schur comparison uses 302 to 308 columns per momentum with the entire complement included. Construction of the single-layer frames took about 27 seconds, the first nine-sector assembly about 149 seconds, the integer trial preparation 99 seconds and the first exact residual pass 102 seconds. The final input-to-bound replay took 300.94 seconds, with a peak resident set of 14,492,827,648 bytes. The expanded twenty-test suite also checks finite-rank shorting, Schur inertia, the spectral variance sum, polar error bounds and a direct lattice translation transfer.

[Machine-readable comparison](comparison.json) · [Model](input/model.json) ·
[Retained ED](input/ed_0020.tsv) · [Reproduction](journal/reproduction.md).

## Certified physical intervals on 3x4 and 4x4

Both instances differ from the pinned Hamiltonian only in the two periods. All energies below are total energies in units of J_ref. Endpoints are rounded outwards. The interval width uses the exact rational endpoints.

| Torus | SOS lower bound | Variational upper bound | Total width (upper bound) |
|---|---:|---:|---:|
| 3x4 | −47.8768295235574 | −47.8768295221328 | 0.0000000014246 |
| 4x4 | −73.013704758 | −61.526274019 | 11.487431 |

On each plaquette let S and s denote the sums of its four A and B spins. Writing the square of √α S + s/(32√α) gives the interlayer term S·s/16. Subtracting the sum D of these squares leaves a reference operator H₀ that is a sum of A strips, the entire B layer and a scalar. On 3x4 the four A strips each contain three consecutive rows and wrap around the three-site circumference, with α = 3/176. Bounding each strip separately gave −52.993011925 and a trial product of disjoint pieces gave −45.842265259. On 4x4 the four A strips each contain two columns and wrap around the four-site circumference, with α = 33/1024. Exact coefficient accounting and integer Gram residuals give the corresponding 4x4 entries above.

The interlayer Fourier coefficient at momentum (2πp/Lx, 2πq/Ly) is cos²(πp/Lx) cos²(πq/Ly). Nine momenta have nonzero coefficients on each torus. For the complete A layer, resolving total spin and both translation momenta gives maximum multiplicities of 21,554 on 3x4 and 3,165,696 on 4x4. One dense complex128 eigenvector matrix for these largest blocks occupies 6.92 GiB and 145.83 TiB respectively. The memory figures concern the reference layer alone. No external 3x4 ED result exists for this comparison. The difference between the independent physical bounds measures the certified total-energy accuracy. [Certificate construction and dimension counts](rectangular_tori.py).

### Four overlapping strips and a positive interlayer remainder on 3x4

For a translated A strip h, the spectral theorem gives h ≥ tI − (tI−h)₊. At t = −8.45 the strip spectrum below the threshold consists of 82 spin multiplets, counted separately in the three momenta. All other levels are bounded through complete spectral frames of dimension 10,092. Adding the missing row lifts the low strip space into the complete A layer. The sum of the four translated positive parts has the same nonzero spectrum as the Gram matrix of their weighted columns. This Gram includes the contractions between adjacent strips and between opposite strips. Vertical translations split it into four blocks of dimension 3,322. Its largest eigenvalue, including arithmetic and eigenvector errors, is at most 2.919677031. Hence the full A contribution is at least 4t − 2.919677031. With the complete B layer and the scalar shift this gives H₀ ≥ −50.033528495 I. [Four-strip verifier](four_row_bound.py).

Each plaquette p and its diagonal translate q share exactly one rung. In their two squares, the other three spins of each species enter only through their collective spin. For species A these spins can have total spin 1/2, 3/2, 5/2, 7/2 or 9/2. For B the possibilities are 1/2 and 3/2. Interchanging p and q leaves 55 unordered pairs of sectors. Their complete spectral audit gives Dₚ + D_q ≥ 0.04563094898 I. Each plaquette occurs twice in the twelve translated inequalities, giving D ≥ 0.27378569389 I. Adding this to the four-strip reference bound gives the earlier physical endpoint −49.759742802, rounded down. [Interlayer square verifier](plaquette_pair.py).

The upper witness starts with the product density ρ of two independently spin-averaged complete-layer trial vectors. Its energy is −47.85317678508 to the displayed precision. The interacting trial is (I+aV)ρ(I+aV), normalized by its trace, where V is the physical interlayer coupling and a is a saved rational number. The layer correlation functions determine Tr(ρV²) and Tr(ρV³) exactly, including all repeated-site commutators. The layer double commutator and the measured layer residuals bound the remaining term Tr(ρV H₀ᵇ V), where H₀ᵇ denotes the sum of the two bare layer Hamiltonians. The resulting variational upper endpoint is −47.873550116, rounded upwards. [Layer commutator and residuals](whole_layer_upper.py) and [cubic moment contraction](strong_residual.py).

At the fixed α = 3/176, separate minimization can yield at most −49.144599386, rounded upwards. A full-layer product bounds the minimum of H₀ from above by −49.70526325134, while a product over three independently spin-averaged columns bounds the minimum of D from above by 0.560663864762. These trials refer to two different operators and can be used simultaneously to cap the sum of their separate minima. This ceiling measures the limitation of that decomposition. It leaves the jointly coupled spectrum and the 1e-4 target open. [Two variational ceilings](four_row_cap.py).

### Joint physical comparison on 3x4

The 3x4 sector bounds include all twelve momenta and all physical total spins. Complete A-strip counts identify the low multiplets of the reference layers. Retaining their coupling to the positive square remainder gives a sectorwise Schur inequality. In the zero-momentum singlet sector, keeping two low A singlets together with all fourteen B singlets gives the lower bound −47.902143790. Scalar transfers preserve the separate layer spins. Interlayer exchange instead creates a triplet in each layer, so its complementary inverse can be bounded separately in the corresponding momentum channels. The competing (0,π) singlet sector is bounded below by −47.696223797 using one additional A singlet at (0,π). Every sector outside zero momentum and total spin zero has energy at least −47.78995093. The variational upper bound therefore places the entire ground eigenspace in the zero-momentum singlet sector. These bounds establish positivity on the complete finite Hilbert space. The corresponding SOS squares can have support on all twelve rungs. [Proof, sector coverage and arithmetic verification](journal/rectangular-coupled-proof.md).

Three independently weighted transfer operators lower the certified physical Rayleigh upper bound to −47.8753812883, rounded up. This earlier interval had width at most 0.026762501674 in total-energy units. A separate DMRG calculation produced −47.83317835 at bond dimension 512. Its energy is above the certified variational endpoint and does not enter the interval. [Variational certificate](fourier_trial.py) and [finite-MPS calculation](bilayer_dmrg.py).


### Certified 1e-4 total-energy accuracy on 3x4

Counting the second eigenvalue in the zero-momentum singlet Schur comparison gives β = −47.676527265. Three variational calculations, with 1, 37 and 589 A-layer columns and complete B-layer spin multiplicities, produce a physical trial centered at −47.87682871509. Applying H−z over the full physical spin sector gives a residual norm below 0.00327415, including floating-point errors and every outgoing spin and momentum. The certified variance together with β bounds the Hamiltonian on the orthogonal complement of the trial. Completing the square gives the lower bound −47.8768838752. The independent Rayleigh upper bound is −47.8768270899. The interval has width 0.0000567853 in total-energy units, below the requested 0.0001. The squares can act on all twelve rungs. [Derivation, numerical checks and replay](journal/rectangular-singlet-residual.md).


### Certified 1e-8 total-energy accuracy on 3x4

At λ = 1 the full physical ground energy lies in [−47.8768295235574, −47.8768295221328] in units of J_ref. Its width is exactly 1.4246 × 10⁻⁹. Four refinements of the earlier physical trial reduce the full-sector residual to 1.425390881 × 10⁻⁵. A separate verifier bounds the normalized physical variance by 2.32820 × 10⁻¹⁰ and the centered Rayleigh numerator error by 1.311 × 10⁻¹⁰. The established second-level count and complementary square give the SOS lower endpoint. The variational upper endpoint uses the same twelve-rung Hamiltonian. [Derivation, trial and replay](journal/rectangular-singlet-precision.md).
