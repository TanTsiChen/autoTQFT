# A full-sector residual certificate for the periodic 3 × 4 Fibonacci bilayer

At λ = 1, in units of total energy divided by J_ref, the physical ground energy satisfies

    −47.8768838752 ≤ E₀/J_ref ≤ −47.8768270899.

The rational endpoints have difference 0.0000567853.
Each calculation uses the same twelve-rung Hamiltonian with both periodic translations.
The preceding certificate places every ground state in the zero-momentum total singlet sector and gives every other sector the lower bound −47.78995093.
[Previous sector certificate](rectangular-coupled-proof.md).

## Counting the first excited level in the selected sector

Take the first two zero-momentum singlets of the A reference layer times all fourteen zero-momentum singlets of B.
The preceding positive-remainder comparison gives a lower matrix for the Schur complement on these 28 columns.
Its complementary reference has energy above −47.67651914.
For a test energy z below this floor, congruence with the strictly positive complementary block identifies the number of negative eigenvalues of the comparison operator with that of its Schur complement.
If the second eigenvalue of the lower matrix, in increasing order and including multiplicities, exceeds its operator-error allowance, the comparison has at most one eigenvalue below z.
Operator ordering and the min–max principle transfer the same count to the physical Hamiltonian.
The audited threshold rounded down is β = −47.676527265.
A physical trial has energy below β.
This proves both existence and uniqueness below β in this sector.
[Index test](../b_singlet_space.py).

## Spin coupling and a physical variational trial

Write F_q^α = Σⱼ exp(iq·j) Sⱼ^α/√12 in each layer.
The interlayer exchange is Σ_q c_q F_A,q · F_B,−q.
The nine nonzero coefficients follow by the exact character transform of the twelve-site kernel.
In a total singlet the layer spins agree.
For each spin s choose a highest-weight multiplicity vector in each layer.
Lowering generates its magnetic partners with the positive ladder convention.
Pair the two multiplets by summing their (m,−m) products with coefficients (−1)^(s−m)/√(2s+1).
This is an isometry from the tensor product of the two multiplicity spaces.
Opposite layer momenta impose zero total momentum.

In this representation a spin-preserving exchange between highest weights has coefficient −(s+1)/s times the two longitudinal F^z matrix elements for s>0.
Indeed a vector operator within a spin-s multiplet is a multiplicity matrix times the angular momentum, its highest longitudinal matrix element is s times that matrix, and J_A·J_B = −s(s+1) on the singlet.
The coefficient for a transition from s to s+1 is −√[(2s+3)/(2s+1)]/2 times the two raising matrix elements.
To see the normalization, take the output magnetic pair (s+1,−s−1).
Only F_A^+ F_B^−/2 acting on the input pair (s,−s) reaches it.
A rotation by π about the y axis maps a highest weight to a lowest weight and F^+ to −F^−.
The ratio of the two singlet coefficients at these extreme pairs gives the square root in the formula.
The reverse transition is the adjoint.
The rank-one selection rule exhausts the possible output layer spins.
The uniform exchange contributes −s(s+1)/12.

The trial uses all B multiplicities and adaptive A-layer directions.
After expanding from the bare-layer product, three Ritz calculations used 1, 37 and 589 A columns.
The final coefficient arrays have total Schmidt rank 544 across 36 spin and momentum blocks.
Their A and B spins run from zero to two.
The complete zero-momentum physical singlet sector has dimension 14,011,136.
The centered-action test includes every output from these arrays, including spin three.
In the first contraction its spin-three sector alone has residual norm 0.000902197 to the displayed precision.
Disjoint spin and momentum blocks add in squared norm.
[Trial construction](../singlet_ritz.py) and [highest-weight matrices](../singlet_coordinates.py).

## Certification of the Rayleigh quotient and the full residual

The independent verifier first expands the stored pairs of factors into binary64 matrices X.
It takes the resulting entries of X as the definition of the trial.
On the A side the exact physical trial uses P_s X, where P_s projects onto the kernel of J_+ at magnetic weight s.
Every larger spin has J₋J₊ ≥ (2s+2)I there.
Thus the A projection distance is bounded by the root sum of ||J₊X||²/(2s+2) over all blocks.
On the B side project each supplied frame V to the same kernel and use the isometric polar factor of P_s V.
If the measured Gram error is η and the leakage norm is δ, the distance to this exact frame is at most δ+2(η+δ²) for η+δ²<1/2.
The exact difference of consecutive magnetic-weight dimensions equals the number of frame columns in each momentum.
Hence these polar frames exhaust the outgoing B spaces.
The measured bounds on the A distance and the largest B frame distance are 2.46 × 10⁻¹⁰ and 1.34 × 10⁻¹⁰, rounded up.

For z = −47.87682871508996, let Y denote the computed unprojected centered action.
The normalized trial mean is determined by its centered numerator.
The full physical residual is bounded using one range vector W per outgoing block.
With p = J₊/√12, the identity P_s(Y−p†W) = P_sY holds for every W.
Consequently ||Y−p†W|| bounds the projected residual from above.
The construction chooses W to remove the possible s+1 and s+2 components.
Certification needs only the stored floating-point value obtained for W during replay.
This argument also covers the magnetic-weight components produced by roundoff.

The arithmetic uses the following absolute bounds, all in standard orthonormal orbit coordinates.

- The Fourier tables contain integer pairs for rational and √3 parts.
  A raising matrix entry is assembled from at most twelve one-site transitions on an orbit representative.
  The square-root amplitude includes the source-to-destination orbit-size ratio.
  Each orbit column has at most twelve raising transitions.
  The adjoint has at most twelve lowering transitions per column, which gives the same row bound.
  The uncompressed site-space absolute norm bounds the orbit-space absolute operator norm by compression onto the positive orbit vectors.
  It is at most 7 for A raising, 5.2 for A longitudinal, 3.5 for B raising and 1.74 for B longitudinal.
  This also bounds adjoint actions.
  The bare Hamiltonians use exact integral quadratures.
  The certified assembly error is below 10⁻⁹ in operator norm.
  The verifier checks an absolute row and column sum at most 350 in each applied bare block and at most 160 entries in a bare row.
- For complex binary64 dot products of length n the componentwise error is bounded by γ = 8nu/(1−8nu), with u = 2⁻⁵³.
  Sparse spin actions use at most twelve terms per matrix row.
  B-frame contractions have inner dimensions at most 80, with at most 26 highest-weight columns.
  The absolute norm of a frame is at most its Frobenius norm, below √26(1+10⁻⁵).
  A bare B compression, including both frame operations, costs less than 4 × 10⁻⁹ times the input norm.
  This uses γ at n=80 times 350·26 for each of the two products, plus the certified assembly error.
  For a spin transfer, two such B-frame operations, its local spin action, the A spin action and the final multiplication by the B matrix cost less than 3 × 10⁻⁹ per input norm and unit Fourier coefficient.
  The bound follows by using 7 and 3.5 for the local absolute norms, 26 for a pair of frames, 2 for the recoupling coefficient, and the same γ for each product.
  The induced direct-sum bound sums each single-transfer bound once per incoming spin and momentum.
  Each direction is a partial shift of these labels.
  With at most 27 incoming terms, summation and both bare terms fit inside 10⁻⁶ times the full input norm.
  The separate B Gram allowance is 3 × 10⁻¹¹, and the raising leakage allowance is 3 × 10⁻¹¹ before rescaling by √[12/(2s+2)].
  Powers, orbit indices and the integer quadratures use integer arithmetic.
- For displacement bounds the unprojected centered action has norm below 1000.
  A direct term count bounds the bare A and B Hamiltonians by 387 and 90, using pair norms at most 3S² and chirality norms at most 6S³.
  The absolute recoupling coefficients are at most 2 within one spin and √3/2 across spins.
  The Fourier coefficients sum to 3.
  The longitudinal exchange then costs at most 54 and the two raising directions together cost less than 125.
  Including |z|<49 leaves room inside 1000.
  Replacing an exact B frame by one at distance δ in both bra and ket costs less than 1000δ in the centered action, using twice the sum of the B bare and exchange bounds with the factor 1+δ.
  Moving the A trial by distance d costs at most 1000d in residual norm and 1000d(2||X||+d) in the centered numerator.
  Final inner products use blocks of 1024 terms and an accurately rounded scalar sum.
  Their relative squared-norm allowance is 3 × 10⁻¹¹.
  For the last subtraction Y−p†W an absolute allowance of 2 × 10⁻¹⁰(1+||Y||+||W||) covers assembling and applying p† and the subtraction.

The two full contractions give unpadded residual norms 0.003272762680979 to the displayed precision.
After the action, spin, norm and arithmetic allowances, the squared normalized residual about z is at most 0.000010720008, rounded up.
This also bounds the variance about the physical Rayleigh mean μ.
Its certified upper bound is −47.8768270899.
[Independent residual replay and outward arithmetic](../singlet_residual_certificate.py).

## Completing the square on the physical sector

Let ψ be the exact normalized trial and let L be a certified lower bound in its physical sector.
For every unit y perpendicular to ψ, the trace of H on their two-dimensional span is at least L+β by the min–max principle.
Hence QHQ ≥ γQ for Q = I−|ψ⟩⟨ψ| and γ = L+β−μ_upper.
Write r = QHψ and let v bound ||r||².
For γ>μ_upper, put c = μ_lower−v/(γ−μ_upper).
The quadratic form of H−cI on aψ+y has the exact decomposition

    (γ−c) ||y+a r/(γ−c)||²
      + ⟨y,(QHQ−γQ)y⟩ + |a|² [μ−c−||r||²/(γ−c)].

All three terms are positive semidefinite.
This gives a finite-system SOS by taking the positive square root of the middle block.
Its support can include all twelve rungs.
Starting from L = −47.902143790, the successive downward-rounded lower endpoints are −47.8768916033, −47.8768838773 and −47.8768838752.
Each lies below the previously certified lower bound on every other spin or momentum sector.
The variational upper endpoint and the lower certificate together give a physical total-energy width of 567853/10¹⁰.

The immutable run is `autoTQFT-data/work/runs/fibonacci-3x4-singlet-accuracy-20261115`.
It contains the final trial, the second-level certificate, both independent full-action contractions and the replay scripts.
The Cartesian check uses two independent four-spin-half layers to exercise all three recoupling transitions.
Direct physical-site Fourier matrix elements on the twelve-site layers also check the orbit phases, the spin-three-half amplitudes and the real-space exchange normalization.
[Coordinate controls](../singlet_coordinate_check.py).
