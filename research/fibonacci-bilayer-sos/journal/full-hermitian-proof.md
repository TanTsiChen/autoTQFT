# A feasible ceiling for the complete 3 by 3 relaxation

Let L be the supremum of the SOS lower objective over all Hermitian matrices on the shared row and the A- and B-layer parts of a strip. Their dimensions are 512, 4096 and 64. Each normalized positive feasible primal family bounds L from above by weak duality. The following construction gives such a family in both lattice directions.

## Geometry and parent

The spatial group G consists of nine translations and four rotations. Its 36 elements take the horizontal two-row strip S to six distinct supports. Each support has a stabilizer of size six. The strip contribution to the total energy has weight nine. With both intralayer Hamiltonians assigned to the nine-spin layers, the strip operator h is a sum of cross-layer exchanges. Write a for the inherited horizontal-minus-vertical cross-layer redistribution. The base strip has ||h|| ≤ 5/4 since its nonnegative exchange coefficients sum to one. The verifier reconstructs h and a from the exact periodic Hamiltonian. Their spatial averages are the physical interlayer interaction divided by nine and zero, respectively.

Write x and w for the retained physical kets, with the positive divided-power metric on each spin. Set n = ⟨x,x⟩ and let P = |x⟩⟨x|/n. The verifier checks both primitive translations and a quarter turn on x as identities of Gaussian integers. The projector P is invariant. Its energy E is the exact physical Rayleigh quotient. Let

    Z = Tr_outside_S (|w⟩⟨x| + |x⟩⟨w|)/n,
    W = |w⟩⟨w|/n,        r = Tr W.

The uncorrected change of the representative strip is −t Z. The complete-layer densities initially use the marginals of P. A group-equivariant assignment embeds each stabilizer-averaged strip change into all six supports.

## Exact correction of the matrix equalities

Let A and B be the two same-layer marginals of Z and let z = Tr Z. Use I_A and I_B to denote the **normalized** identities on the two six-spin factors. The operator

    C = A ⊗ I_B + I_A ⊗ B − z I_A ⊗ I_B

has the same two layer marginals as Z. Hence Z−C has both layer marginals zero. Its two end-row reductions differ by a Hermitian matrix D. Each single-species reduction of D vanishes. With I the normalized identity on a whole row, define

    J(D) = (D ⊗ I − I ⊗ D)/2.

Its two end reductions differ by exactly D, and both single-species six-spin marginals vanish. The operators h and a have the same exchange coefficients within the two ends. Their expectations on J(D) vanish since the cross-row terms trace against a traceless spin on the other end. Their expectations on C vanish since every cross exchange traces against a normalized identity on one species.

The norm of D has a sharper bound than the triangle inequality on Z−C. Identify the two ends in the same lattice frame. If D₀ is the difference of the raw row marginals of Z, then

    D = (Id − E_A)(Id − E_B) D₀,

where E_A replaces the A part of a row by its normalized identity and E_B replaces its B part. These maps are commuting orthogonal projectors for the Hilbert–Schmidt inner product. Thus ||D||₁ ≤ √512 (||Z_left||₂ + ||Z_right||₂). This argument also handles the trace term in C. The verifier computes all four squared Hilbert–Schmidt norms as exact rationals, including their imaginary entries.

To cancel the remaining scalar a, place a polarized A spin at site 0 of the first row and a polarized B spin at site 3 of the second. Use a sign variable ± with equal probabilities at each site. Let N be half the difference between the joint states with equal and opposite signs, keeping the other spins maximally mixed. Then ||N||₁ = 1, both species marginals and both row marginals of N vanish, and |Tr a N| = |(3/4) a₀₃| = 1/4. Put

    Q = C + J(D) + N (Tr a Z)/(Tr a N),       K = Z − Q.

The two single-species reductions of K vanish, its trace vanishes, its two end reductions agree, and Tr a K = 0. The signed variation −t K consequently preserves all complete matrix equalities, including the separate previously retained scalar redistributions. The layer-only redistributions cancel against the matching layer reductions. Averaging over the strip stabilizer preserves these identities. Reversing a strip interchanges the two end reductions and applies the same coordinate permutation to both.

An upper bound q on ||Q||₁ is the sum of √4096 ||A||₂, √64 ||B||₂, |z|, √512 (||Z_left||₂ + ||Z_right||₂), and 4 |Tr a Z|. The contribution of Q to Tr h K costs at most (5/4) 4 |Tr a Z|.

## Positivity at finite t

Add to the global parent P the positive operator

    F = t²/6 ∑_{g∈G} g W g†.

It has trace p = 6t²r. In the reduction to S, its six stabilizer terms cover the averaged perturbation −t Z. Indeed, P − t(|w⟩⟨x| + |x⟩⟨w|)/n + t²W is the positive rank-one operator |x−tw⟩⟨x−tw|/n. The other group terms are positive. The spatial invariance of P gives the same argument on every strip.

Extend |Q| to a positive global operator by tensoring it with the normalized identity on the third row. Add t times the sum of its 36 translated and rotated copies to the parent. On any one strip, the stabilizer terms dominate the magnitude of its averaged t Q correction, because |Q| ± Q are positive. The added global trace is at most m = 36tq. Fill any unused mass up to m with a global maximally mixed state. The two full-layer densities are the reductions of this padded global parent. Each strip also gets its local −t K correction. Dividing all densities by 1+p+m gives positive trace-one matrices with the three required equalities in every placement. The row correction leaves a common end marginal for consecutive parallel strips. The shared-row equations here pair adjacent parallel strips in each of the two lattice directions.

## Energy and verification

The exchange norm for spins s ≤ S is s(S+1). Each scalar-chirality term has norm at most six times the product of its three spins. Summing the absolute physical coefficients with these factors gives Hcap = 262.35. The constructed family has total energy at most

    U = [E − 9t Tr(h Z) + 45t |Tr(a Z)| + Hcap (p+m)]/(1+p+m).

All quantities on the right are rational or are bounded above by explicitly rounded dyadic square roots. The denominator is exact because the padding was filled to the stated mass. The verifier recomputes E, the two transition energies, the norms and the four squared marginal residuals using the integer arrays and the physical Hamiltonian. The sign of the target comparison uses the exact fraction U. The local family need not have a global positive extension. Its energy bounds the optimum of the stated relaxation.
