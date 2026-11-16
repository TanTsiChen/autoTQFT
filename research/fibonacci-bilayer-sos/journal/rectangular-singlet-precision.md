# Precision of the physical 3 × 4 singlet certificate

On the periodic Fibonacci bilayer at λ = 1, the ground energy satisfies

    −47.8768295235574 ≤ E₀/J_ref ≤ −47.8768295221328.

The exact rational width is 7123/5,000,000,000,000 = 1.4246 × 10⁻⁹.

The 3 × 4 certificate uses the physical second eigenvalue bound β = −47.676527265 in the zero-momentum singlet.
The other spin and momentum sectors have a common lower bound of −47.78995093.
Energies here are total energies divided by J_ref.
The complementary square, the conventions for spin coupling, the periodic Hamiltonian and its exact Fourier coefficients are given in the [preceding proof](rectangular-singlet-residual.md).

## Refining the physical trial

The search starts from the previous trial at −47.87682871508996.
At each step all Schmidt columns of the current state remain in the next trial space.
The dominant singular directions of the full residual in each spin and momentum block and their first three bare A-layer Krylov iterates enlarge this space.
A Ritz calculation determines the new coefficients, and the full physical action gives the stopping test.

| Refinements | A columns in the new Ritz space | Full residual norm |
|---:|---:|---:|
| 0 | previous trial | 3.272762681 × 10⁻³ |
| 1 | 2,080 | 5.444512733 × 10⁻⁴ |
| 2 | 2,610 | 1.355685575 × 10⁻⁴ |
| 3 | 2,704 | 4.738272689 × 10⁻⁵ |
| 4 | 2,459 | 1.425390881 × 10⁻⁵ |

Counting all 71 occupied spin and momentum blocks gives 923 Schmidt columns in the final trial, with layer spins from zero through five.
The physical singlet sector has dimension 14,011,136.
The independent action also includes outgoing layer spin six.
For example, its contribution to the unpadded residual norm is 3.7393 × 10⁻⁹.
The four refinements and their residual checks took 631.58 seconds, with a measured peak resident set of 24,415,862,784 bytes.
[Refinement code](../singlet_refinement.py).

## Centered quadratic form

Let Xₐ be the coefficient matrix of one pair of opposite layer momenta and equal layer spin.
Its entries are the binary64 numbers obtained by multiplying the two saved Schmidt factors.
These entries define the trial before its A spin projection.
The definition requires no accuracy assumption about how the variational search generated the factors.
The exact B coordinates use the isometric polar factors of the projected B frames.
Let K denote the unprojected, Hermitian highest-weight action formed with these exact B frames, including the shift −zI.
Writing P for the direct sum of exact highest-weight projections on A, the projected operator PKP is the exact centered physical Hamiltonian in the coupled singlet coordinates.
The unnormalized centered trial numerator is ⟨PX,KPX⟩.

The verifier evaluates the real part of ⟨X,KX⟩ block by block.
A non-diagonal Hermitian pair contributes twice the real part of its single directed matrix element.
For an edge a→d acting through A and B matrices, an error ε in its action on Xₐ contributes at most ||X_d||_F ε to the quadratic form.
Consequently even the roundoff on an edge between weakly populated sectors carries both trial weights.
Bare terms are handled separately on each occupied block.
Within a block the calculation applies H_A to X, adds the bare B action and subtracts zX before taking the inner product.
An independent calculation applies every directed edge, including those landing outside the support of X, to bound the full residual norm.

## Certified arithmetic

Use u = 2⁻⁵³ and gₙ = 8nu/(1−8nu).
For a complex matrix product with inner dimension n, the entrywise error is bounded by gₙ times the product of the absolute operand matrices.
The induced norm of an entrywise absolute sparse matrix is at most the square root of its largest row sum times its largest column sum.
Observed sparse shapes and the integer Hamiltonian quadrature bounds from the [coordinate replay](../singlet_residual_certificate.py) apply throughout.
The endpoints are rounded outwards with rational arithmetic.

For a supplied B frame V, the verifier bounds the Gram defect by the computed ||V†V−I||_F plus gₙ||V||²_F and the identity-subtraction allowance.
The exact raising gap at magnetic weight s is 2s+2 for J₋J₊ on the orthogonal complement of the highest weights.
This gives a bound l on the distance to that subspace from the measured raising residual.
If the Gram defect bound is h, the displacement to the exact isometric polar frame is at most l+2(h+l²).
Each momentum has the full number of B highest weights.
For a sparse spin transfer the normalized site-space absolute norm caps are 7 and 3.5 on A and B raising maps.
The longitudinal caps are 5.2 and 1.74.
Each local symbol, its orbit normalization and coalescing at most twelve contributions cost at most 128u times the corresponding site-space cap.
Application to a vector incurs the additional twelve-term dot-product allowance.
Compressing the B map propagates the two frame displacements, the local matrix error and its dense matrix-product error in order.
The A action then uses this B error and the row and column sums of the computed B compression.
The verifier records separate bare-layer, exchange, and spin-projection allowances. [Quadratic-form arithmetic](../singlet_precision.py).

Put e = X−PX and let d bound ||e|| in the direct-sum Frobenius norm.
Each block contributes at most 12||F⁺₀Xₐ||²_F/(2s+2) to d², including its measured spin-action error.
The correction to the centered numerator is

    ⟨PX,KPX⟩ − ⟨X,KX⟩ = −2 Re⟨e,KX⟩ + ⟨e,Ke⟩.

Thus its absolute value is at most 2d||KX||+1000d².
The independent residual replay supplies an upper bound on the unprojected ||KX||, and the previous operator estimate gives ||K||<1000.
The exact squared norm of the projected trial is ||X||²−||e||².
These two estimates enclose its normalized physical Rayleigh mean μ.
The centered residual norm divided by the lower trial norm bounds the standard deviation about μ as well.

For a prior energy lower bound L and a certified variance v, the square on the orthogonal complement yields the lower endpoint

    μ_lower − v/(L+β−2μ_upper),

provided the displayed denominator is positive.
Inserting the resulting lower bound back into the denominator preserves the certificate.
The global variational upper endpoint is μ_upper rounded up.
The new construction uses the same finite-system SOS on twelve rungs.
[Verifier and rational endpoints](../singlet_tight_certificate.py).

## Physical enclosure and replay

For the final trial the measured centered residual is 1.42539088084 × 10⁻⁵.
Its certified upper bound after normalization is 1.525844 × 10⁻⁵, rounded upwards.
The physical variance is therefore at most 2.32820 × 10⁻¹⁰.
The inherited second-level lower bound and the trial energy differ by more than 0.20030.
For the real centered numerator, the bare-layer and interlayer arithmetic errors are at most 1.164 × 10⁻¹⁰ and 1.471 × 10⁻¹¹, respectively.
The full numerator error including spin projection is below 1.311 × 10⁻¹⁰.
Starting at −47.8768838752, the first two square completions give the downward-rounded lower endpoints −47.8768295235577 and −47.8768295235574.
The outward-rounded Rayleigh upper bound is −47.8768295221328.
The other spin and momentum sectors lie above both endpoints.

The input manifest and receipts are in `autoTQFT-data/work/runs/fibonacci-3x4-singlet-1e8-20261115`.
Search and certification compute the physical action in different contraction orders.
The run includes its binary64 trial, initial sector and model bindings, arithmetic allowances and endpoint receipts.
The first evaluation of the physical certificate took 169.77 seconds and used a peak resident set of 17,097,605,120 bytes.
A second process using two threads reproduced the rational endpoints in 169.30 seconds.
The previous trial with the refined scalar verifier gives an interval of width 5.35216733 × 10⁻⁵.
This comparison quantifies the part of the improvement from refining the physical trial itself.
[Trial and arithmetic controls](../singlet_precision_check.py).
