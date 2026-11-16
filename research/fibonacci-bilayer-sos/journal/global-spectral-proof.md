# Complete 3 by 3 SOS and the ground energy

The result concerns the original periodic Fibonacci bilayer at unit coupling. Let H be its Hamiltonian in units of J_ref. The complete positive-density relaxation adds one common physical density operator whose partial traces are the existing whole-layer and strip variables. All shared-row and six-spin constraints still hold. Its dual asks for H−L I to be positive on the complete finite Hilbert space. The following calculation certifies

    H ≥ −(3681219157097/125000000000) I.

The nine rungs have dimension 8 each. Every total-spin representation contains magnetic weight zero, since the sum of the eighteen site spins is an integer. H commutes with joint SU(2) rotations by its verified exchange and scalar-chirality decomposition. Consequently its full spectrum occurs in the weight-zero representation, of dimension 14,368,844. All nine translation momenta in this space are included.

## A reference operator with a positive remainder

For each Cartesian spin component, the physical interlayer coupling matrix has the three Fourier-star eigenvalues 1, 1/4 and 1/16. They follow by exact Fourier inversion of its nine-by-nine periodic coefficients. For each star with transfer f choose weight w, respectively 1/2, 9/130 and 4/313. Completing the square of the two layer spin operators with coefficients √w and f/(2√w) gives H = H₀ + D with D ≥ 0. Conjugate pairs of momenta are taken together. H₀ is the sum of two single-layer operators and a scalar. The on-site spin-square contribution to the scalar is included.

Let F be the tensor product of exact unitary polar factors of the stored single-layer frames in their translation and magnetic blocks. Diagonal E consists of sums of the two stored layer energies and the scalar. The reference audit bounds ||F† H₀ F − E|| by δ. Thus in these coordinates

    H ≥ E − δ I + D,       D = F† (H−H₀) F ≥ 0.

Here and below H on the left is in F coordinates. The upper bound δ is less than 0.000002. All product energies, including the ones outside the following finite correction, are retained.

## Bounding the number of eigenvalues below a fixed level

Work in one total momentum. Fix z at the stored binary64 representation of −29.425 and select the columns P of the coordinate basis with stored E below the −28.7 cutoff. Let Q project onto the other coordinates. Let B = DP and T = P†DP. Interval estimates give T > 0 in each sector. Projection onto the range of D^(1/2)P gives D ≥ B T⁻¹ B†. This gives the operator lower comparison

    H − z I ≥ E − (z+δ)I + B T⁻¹ B†.

The Q diagonal block of E−(z+δ)I has positive lower bound about 0.725. Eliminate Q by a Schur complement and the finite-rank inverse identity. The negative index of the lower comparison equals that of

    P† E P − (z+δ)I + T [T + B† Q (E−z−δ)⁻¹ Q B]⁻¹ T.

Only Q coordinates occur inside the inverse of E−z−δ. This formula requires both T and the bracketed matrix to be positive. Their positive spectral margins are checked. By eigenvalue monotonicity, any upper bound on this negative index bounds the number of eigenvalues of the physical H below z. There are 302 to 308 selected product columns per momentum. Every omitted column contributes through the complete complement. Comparison of the unweighted compressed first and second moments with an independent physical-space contraction agreed to within 5 × 10⁻¹³ in their spectra for the three inequivalent momenta.

The sector (0,0) has at most two eigenvalues below z. Its third finite eigenvalue has verified positive margin greater than 0.15. Every other momentum has no eigenvalues below z. Its lowest verified margin exceeds 0.064. The full count is at most two.

## Arithmetic bounds

Each complex binary64 number in a saved frame is a specific dyadic rational. The computed Fourier entries are square roots of the positive integer orbit lengths and the three explicit cube roots of unity. The single-spin and reference Hamiltonian coefficients are rebuilt from rational physical coefficients and the divided-power metric. All errors discussed here are deterministic norm bounds for binary64 arithmetic with unit roundoff 2⁻⁵³.

For a complex dot of length n use γ₈ₙ₊₁₆, where γ_j = ju/(1−ju). The componentwise matrix-product estimate is γ |A| |B|, with entrywise absolute values. The Frobenius bound uses || |A| ||₂ ≤ √(|| |A| ||₁ || |A| ||∞) and ||B||_F. The verifier also inflates each nonnegative norm reduction, including the final scalar operations. The added absolute allowances also dominate a possible subnormal rounding error accumulated over these finite matrix sizes. The sparse row counts cover coefficient assembly and the disjoint Fourier supports, which have at most nine entries each.

For every stored square frame V with energy vector e, the verifier bounds ||V†V−I|| by ε and ||H_layer V−V diag(e)|| by ρ. The exact unitary polar factor is within ε of V. Its reference diagonalization error is at most (ρ + 2 max|e_i| ε)/(1−ε). Summing the two layer errors and enclosing the scalar gives δ. All the single-layer coordinates that can occur at total weight zero are accounted for directly, including negative magnetic weights.

A spin matrix element between momentum eigenstates acquires a translation phase. Combining the two phases in each physical exchange gives nine times the exact Fourier transfer at their momentum difference. A raising/lowering contribution carries a further factor 1/2. The verifier computes all target magnetic blocks and full output coordinates of the selected columns of D, with exact zero elsewhere from spin and momentum selection. For each single-site compressed transfer it bounds sparse-assembly error and two matrix-product errors. The one-spin norms are bounded by 2 and 1 on the two species. The absolute physical intralayer term sums are below 210 and 45. The tensor polar-coordinate error is bounded once on the whole operator. This gives an operator bound b on the error of the computed columns of B. The same b bounds the error of their P block T before symmetrization.

For the Q block put A = Q B / √(E−z−δ), interpreted row by row. If a bounds the Frobenius norm of the computed weighted matrix, the weight error is bounded by b/√g + a(δ+2 × 10⁻¹²)/(2g), up to the explicitly added division-roundoff allowance, where g is the positive complement margin. A perturbation η of A changes its Gram matrix by at most 2aη+η². The verifier adds the sum of the separate finite-block Gram multiplication and accumulation errors. The solve is checked by its full residual and a certified positive lower bound for its coefficient matrix. The finite Hermitian eigenvalues are enclosed from the complete eigensolver residual and Gram error via the same polar-factor argument. These bounds appear separately in every sector of the receipt. The total perturbation of each finite index matrix is less than 0.001.

## Locating the two eigenvalues and obtaining the SOS shift

For each of two independent Gaussian-integer trial vectors the verifier computes its norm, its Rayleigh energy e and the variance v = ⟨H²⟩−e² as exact rational numbers in the divided-power basis. The positive square root of v is rounded upwards. The spectral theorem places an eigenvalue in [e−√v,e+√v]. Both intervals are strictly below z and they are disjoint. The count just proved therefore identifies the lowest two eigenvalues, including multiplicity. No hypothesis about the ground state's momentum or a numerical ED gap enters the count.

Let β be the lower endpoint of the upper interval. For the lower trial, e < β ≤ λ₂. On the physical spectrum, (H−λ₁)(H−β) is positive semidefinite. Taking the trial expectation yields Temple's lower bound

    λ₁ ≥ e − v/(β−e).

The verifier rounds this rational down and adds 10⁻¹² of strict slack. The reported lower endpoint is −29.449753256776. The same trial gives a physical upper bound, and their interval width is below 1.5040 × 10⁻⁸.

The complete finite operator algebra represents the shift as S†S for S = √(H−L I). The positive shift and an operator norm bound also fully specify S by a convergent binomial series. For example, set A=H−L I and S = √512 [I − Σ_{j≥1} c_j (I−A/512)^j], with c_j = (−1)^(j+1) binomial(1/2,j). The bounds 0 < A < 512 I ensure convergence in norm. The stored certificate verifies positivity by spectral count, residuals and square completion, avoiding a dense square-root matrix. This operator can use all nine rungs.

## Ceiling on the preceding local relaxation

For the C11 local feasible family, use the exact physical Rayleigh energy of the quadratic padding ket w instead of the absolute Hamiltonian norm bound. It equals −22.61050718917249 to the displayed precision. The orbit sum of the linear repair can be divided by the size-six stabilizer, since its six stabilizer terms already dominate the representative averaged correction. With the notation of the C11 proof the global trace masses now are p=6t²r and m=6tq. The bound becomes

    [E − 9t Tr(h Z) + 45t |Tr(a Z)| + p E_w + m Hcap]/(1+p+m).

The positive family and all complete consistency equations are unchanged in scope. At the retained rational step the ceiling is −29.45013730815144, rounded upwards. Its minimum difference to numerical ED exceeds 0.00038406640597.
