# Referee report on A265 and A266

Line references are to [A265](../A/FLAGSHIP_PHYS3.md) unless prefixed by [A252](../A/FLAGSHIP_PHYS2.md). I take the 19:07 [workflow checks](../tools/CHECKS.md) on [the physical table](../A/results/phys3_pairs.json), Gauss conjugation of the scale groups and signed face permutations as given. The six four-level ions per cell, 38 pair rows, eight single-ion rows and magnitudes \(D,t=\lambda D,j=\lambda^2D,2j\) refer to the Hamiltonian, with the pulse and isolation qualifications in lines 52–54. The comparison path itself need not be two-body.

## 1. Returning clusters and electric term

**Lines 58–84.** The representation law for the commuting even face words, with phase fixed by the unsigned basis action, gives commuting involutions also on overlapping stars. The other shared factors are identical link flips and diagonal transmission signs on independent internal bits. The \(G_v\) term can be left out of the expansion since all the rotations may be chosen to commute with it. A transmission has to be undone on the very same edge. An opposite pair changes the four surrounding face parities. Through degree three these conditions leave just the direct term and the return at cost 2. For \(e=(v,r;w,k)\),
\[
- L_e^2/2=-2+P_{vr,0}P_{vr,1}+P_{wk,0}P_{wk,1}-Z_e P^-_{vr}P^-_{wk}.
\]
Every port occurs once. The two channels then select the same or the opposite destination with coefficient \(-2\), leaving the scalar \(-4s^2 N\). The identity holds with arbitrary edge signs.

**Lines 86–98, (4).** In the Schur complement let \(R\) be the positive reduced inverse. For the part with no electric flip, write \(H_2=W_s-s^2 PVRVP\) on \(P\). The energy dependence at the required order puts \(1+\lambda^2 s^2 PVR^2VP\) on the right of the generalized eigenvalue equation. Symmetric normalization therefore adds \(-s^2\{PVR^2VP,H_2\}/2\) at order four. The other two contributions are \(s^2 PVR W_s RVP-s^4 PVRVRVRVP\). This calculation fixes a basis convention. Relative to the canonical isometry from \(P\), the successive rotations have zero internal skew through order two, since \(P S_n P=0\) for each eliminated-frequency generator and \(P S_1^2 P\) is Hermitian. Thus no order-two basis change commutator with \(H_2\) is missing.

With the outer powers of \(s\) suppressed, a direct term \(W_s\) gives \(L W_s L/4-\{L^2,W_s\}/8\). Normalization of the two-link part gives \((\sum L_e^2)^2/8\). A four-transmission history avoiding the kernel internally must have two distinct active edges after the second step. Its costs are \(2,4,2\). For unordered letters \(a,b\) the words \(abab,baba,abba,baab\) each acquire \(-1/16\). The two consecutive-square words each have \(+1/8\), and a repeated single letter has \(+1/8\). These agree with [the word table](../A/results/phys3_words.json), including the cancellation for disjoint supports. A single \(U\) cannot contribute even with two transmissions.

**Lines 100–119, (5)–(6).** The four-face syndrome fixes the centre uniquely. Each of the four strong spins has ground weight \((1+9/\sqrt{85})/2\) from the two unit Bloch directions. For the twelve intermediate \(X\)-spins the ground overlap product per spin is \(d=(1+1/\sqrt5)/2\). On turning, exactly eight excited overlap products change sign. Indeed flipping distinct sides at an even face reverses two of the four final fields, and the unique row with intermediate field \(\pm4\) retains its original field at both ends. Exciting \(h,k\) spins of the two types gives cost \(4(4\sqrt5-\sqrt{17}-3)+2\sqrt{17}h+2k\). No intermediate state in this sum is in \(P\).

I convolved these overlaps and divided by the costs in \(\mathbb Q(\sqrt5,\sqrt{17})\) in [check_electric.py](check_electric.py). Both entries of the vertex table agree exactly after the two orders and the minus sign of the reduced resolvent. Squaring positive quantities gives
\[
 10088833 < 10^{10}(2b_1)<10088834,\qquad 1/1000<2b_1<1/900.
\]
Run `. ../theory.env && "$AUTOTQFT_PYTHON" -B check_electric.py` from REF6. The scalar is \(-2s^4 b_0N\) at degree four. The turn flips the links with **identity on matter**, so the nonconstant operator is \(-s^4\kappa B_v\) per vertex, extended by \(B_v=S_vG_v\). Substituting \(G_v\) directly in the effective Hamiltonian would be erroneous. The manuscript avoids that substitution.

**Item 1 verdict — SOUND.** Combining the terms gives, in \(D\) units on \(P\),
\[
 H_{\mathrm{eff}}^{(\le4)}
 =\lambda^2\left[K-4s^2N-\kappa(1-s^2)\sum_v G_v\right]
 +\lambda^4\left[A_s-2s^4 b_0N-\kappa s^4\sum_v S_vG_v\right].
\]

## 2. The unpenalized comparison — SOUND

**Lines 123–132 and A252 lines 287–315.** The factor in the spin hopping is 2. Moving a matter Majorana through the second bond Majorana gives \(+2iu_e\eta_v\eta_w\), where \(\eta\) is the selected matter line. Thus the free contributions are \(-2\epsilon\) per pair and \(4\epsilon\) per excitation in slow units. In each direction the orthogonal source and target lines tile the modes into dimers even for branched transport. Adding the onsite block gives \(\|A\|\le3\), also for open restrictions.

Here is my check of the flux constant. Use frequency \(q>0\). Signed frames at the two disjoint far boundaries set stored transports to \(I,-I\). Reflect the far half, transpose reversed normal transports and act with \(R_x=X\) or \(R_y=Z\) on matter. For \(T_\mu=(R_\mu+E)/2\), conjugation negates \(E,T_\perp\) and sends \(T_\mu^t\) to \(T_\mu\). The off-diagonal block \(K_c\) uses \(T_\mu R_\mu,T_\mu^tR_\mu\), both projections. The two open diagonal blocks are \(C_1,C_2^t\), \(C_i=qI+A_i\). The reflected comparisons may change holonomies and switch configurations.

Write \(X_i=K_c C_i^{-1}K_c\). Schur elimination cancels the open determinants in the ratio of the original determinant to the geometric mean of the two copy determinants. This ratio is the absolute determinant of the overlap of the two orthonormal graph frames of \(X_i\). The complementary overlap is
\[
 D_c=(1+X_1 X_1^t)^{-1/2}(X_2-X_1)(1+X_2^t X_2)^{-1/2}.
\]
The log gain is \(-\frac12\log\det(1-D_c^tD_c)\ge\|X_2-X_1\|_F^2/[2(1+q^{-2})^2]\). This uses only \(\|C_i^{-1}\|\le1/q\). Each bad seam square has unequal tangential transports at Frobenius distance at least 2. On either selected matter line the absolute tangential matrix element is \(1/2\). Expanding \(C_i^{-1}=q^{-1}I-q^{-2}A_i+q^{-2}A_i^2 C_i^{-1}\) gives block norm at least \(q^{-2}-18\sqrt2 q^{-3}\ge1/(2q^2)\) for \(q\ge64\). Both orientations contribute disjoint entries, so the log gain is at least \(1/(16q^4)\) per such face.

The log gain is nonnegative at all lower frequencies. Each skew pair gives \(\int_0^\infty \log(1+\epsilon^2/q^2)\,dq=\pi\epsilon\) by integration by parts, also at zero by continuity. Thus integration divided by \(\pi\) gives at least \(1/(48\pi\,64^3)>2^{-26}\) per seam defect. All nonseam defects copy exactly in the mean, including permutation curvature. A maximizer of \(\mathcal F+2^{-26} b\) with any defect can be strictly improved in the mean by a cut through that defect. This proves the needed bound without assuming a fermion gap at a vortex or using the stronger A252 (11a).

**Lines 133–145 and A252 lines 324–353.** For a flat cover the Fourier square is \(\sin^2 k_x+\sin^2 k_y+(1+\cos k_x+\cos k_y)^2\). The binomial series around 5 has absolute nonconstant weights summing to one. The individual Fourier degrees at power \(n\) are at most \(n\), and every nonzero period has sup norm at least \(L\), also for the shear. Two tails over \(2L^2\) modes with energy factor 2 cost at most \(8\sqrt5 L^2(4/5)^L<w_L\).

The product of site constraints on each component is
\[
  \operatorname{sgn}(\pi_x)\operatorname{sgn}(\pi_y)
  \left(\prod_{i,\mu}u_{i\mu}\right)\prod_i(-ic_i d_i).
\]
The two permutation signs come from returning the target slots 2 and 4 to their sites. Each shift has \(L\) or \(2L\) cycles of a common length, each with the same sign holonomy, so flat physical matter parity is even. Connectivity leaves just the constant sign stabilizer per component. Only the trivial sign character admits the crossing at \((\pi,\pi)\) on decreasing mass from \(m>2\) to 1. It fails parity. There are three surviving vacuum lines per component.

On a connected lift, \(L\) steps of a switched signed shift implement deck exchange up to onsite signs. All allowed momenta on a passing grid occur in nonreal conjugate pairs, since a real character would be trivial on the even periods. On each real two-plane the dimer shift can be rotated to identity commuting with the deck action and retaining unit singular values. The empty or fully occupied two-mode limit has eigenvalue \(+1\) under that proper rotation. The matter mass can be taken to the atomic limit on this grid as well. The signed second quantization reduces to ordinary permutation after the even onsite projections. This rules out a lost deck-odd vacuum, including for \(p=(1,1)\).

The three counts descend by covariance under sign changes and exchange. The odd-face pin costs \(4\sqrt5-\sqrt{17}-3>1\), with spin excitations and wrong doublets costing at least 2 each. The low modes omitted in curved configurations contribute nonnegatively. In particular
\[
 H_*-E_*\ \ge\ N_f+2^{-25}b+4(1/4)N_>\ \ge\ 2^{-25} C_0 .
\]
An odd switch face can count in both \(N_f\) and \(b\) since these costs come from separate Hamiltonians. For \(C_0=0\) the cover is flat and all positive modes are counted, giving the upper bound in (8). For each of the four permutation handles there are \(2^{N-1}\) flat switch strings. The kernel before Gauss selection has dimension \((9+3+3+3)2^{N-1}\). The gradient average retains the simultaneous-swap invariant part, of dimension \(6+3+3+3=15\).

**Lines 147–155.** The swap identity on two identical passing sheets gives \(c_L=\operatorname{tr}\rho_v^2\ge(\operatorname{tr}\rho_v)^2/4=1/4\), independent of \(v\) since the twist vacuum line is translation invariant. The extension to operator norm across all covers needs item 3 below.

## 3. The two disk bounds

### Nested tests, lines 175–190 — SOUND

Use one common function \(g\) in all backgrounds. At distance \(\delta\) from a bump endpoint the Cauchy bound on derivative \(k\) has the form \(k!(C/\delta)^k e^{-c/\delta}\). Taking the supremum gives \(C^{k+1}(k!)^2\). Integration and composition with \(3\cos\theta\) preserve the order. Integrating by parts \(k\) times with \(k\) a small constant times the square root of Fourier degree gives the stated Chebyshev tail, with a reduced exponent constant after summing. A degree-\(\ell\) polynomial in \(iA\) propagates by at most \(\ell\) base bonds. When comparing a column on a straight patch to the same column in a flat sample, the polynomials coincide on that column up to the distance to the first changed bond. The two errors are bounded in vector norm by the two uniform approximation errors, with **no volume factor**. No approximation to the sharp projector of a curved sample enters.

The residual norm in (11) follows from the left singular cutoff. Let \(M_r\ge1\) bound the norm of a preimage under \(J\), supported in \(B(x,2r)\), for a unit vector in the accumulated range. Write the vector as an old component plus \((1-P')Jv_0\), \(\|v_0\|\le r^{100}\). The old component minus \(P'Jv_0\) has norm at most \(1+r^{100}\). Hence
\[
 M_r\le r^{100}+(1+r^{100})M_{r/2}\le(1+2r^{100})M_{r/2}.
\]
The product over dyadic radii is \(e^{O(\log^2(2+r))}\). For \(d(x,j)>4r\), the bound \(Cr M_r e^{-c\sqrt{d(x,j)/2}}\) on each entry of a unit range vector is dominated by a summable stretched exponential \(k(d(x,j))\), uniformly in \(r,L\). Taking the supremum over unit range vectors yields
\[
 \|p_{x,r} f\|\le\|1_{B(x,4r)} f\|+(k*|f|)(x)
\]
for \(f\) in the counted space. Square, sum and use bounded ball overlap and the \(\ell^1\) convolution bound. Outside the counted space the projections vanish. This proves the second half of (11).

In the positive subspace the map \(p\mapsto d\Gamma(p)\) preserves form order by diagonalization of positive differences. The complement of the empty test is bounded by \(d\Gamma(p)\). Empty tests nest because their one-body spaces increase. They are even, diagonal in the dimer labels, and covariant under both kinds of frame change, including at cutoff ties. They need neither commute across centres nor commute with the matter energy. The other tests at a fixed centre commute with them. Gauge permutations of the face spins preserve the test on **all** spins of that face. The failed fast, face and charge tests have multiplicity \(O((1+r)^2)\) on summing in \(x\). This gives (12) after physical projection even in the presence of zero modes.

### Off-diagonal switches and signs, lines 192–214 — SOUND

There are two independent issues here. A probe could see exterior boundary data after gauge fixing, and summing many returning changes of frame could destroy its norm bound. I find neither happens. The following specifies how I take the compressions in (13).

1. In row \(+\), first twirl the probe by the \(G_v\) meeting it. The tested charges make this exact in compression. The actions commute, so an initially disjoint action is still a symmetry of the average. This costs only a fixed collar. Undo the controlled face dressing and compress the affected pins, keeping the switch bits. This includes any overlaps from changing a switch without rotating a nearby face spin. Equivariance and the positive spinor convention leave no phase in the **gauge action** on the pinned states. In row \(0\) the required symmetries are already present and the probe is diagonal in the switch bits.
2. Surround the support and its collar by the interior \(I\) of a filled box with a connected outer boundary in the tested region. Fix the links not incident to \(I\). The difference of two allowed fillings is flat, zero on the boundary, hence the gradient of a unique potential zero there, extended by zero outside. A potential on \(I\) fixing all links must vanish. On the interior invariant space with these exterior labels, set \(E_z\) equal to a representative label projection. The inverse of restriction to the representative, with normalization, is
\[
 V_z=2^{-|I|/2}\sum_f U_f E_z,\qquad
 V_z^\dagger V_z=E_z,\qquad
 V_z^\dagger O V_z=\sum_h E_z O U_h E_z.
\]
Indeed the ranges in the first sum are orthogonal, and invariance of \(O\) reduces the two group sums to one. The last operator has norm at most one on the **whole** representative space. Only gradients supported on touched links survive. A surviving potential vanishes on the outer collar, even if there are holes in the probe support. Thus its action is within the filled probe box. After straightening, the operator on the quartets is independent of exterior links. Row \(0\) instead uses ordinary direct-sum compression in \(z\) and covariance to straighten. Without switch diagonality this last argument would fail at arbitrary charge.
3. Now lift the quartet operator into the onsite even algebra. For example the four \(i b_j c\) give a representation of the same full matrix algebra on each parity block, so the extension is isometric also for joint probes. Use the same orbit calculation with the two interiors of the lifted box, the dimer labels and the local parities \(D_i\). One may fix exterior signs on the enlarged space, retaining the interior constraints. The two collars are separately connected in the straight patch. Integration on **each disk** gives the two supported potentials, even if the exterior joins the sheets, contains branch points, or carries arbitrary low modes. No assumption of two global components or of a freely chosen global parity is involved.
4. In a fixed dimer line a Majorana monomial in \(O U_h\) with a single endpoint of any dimer vanishes by anticommutation with that dimer sign. Every surviving pair gives just a local signed scalar, leaving even matter degree. In particular there is no ordering sign from remote occupied modes. This identifies the operator by linearity. Its norm bound comes from the isometry **before** expanding into monomials. Global constraints can only restrict the vectors in that estimate.

For both reductions, fixing exterior labels commutes with the interior averaging and with the remaining label-diagonal tests. A test \(P_t\) of the latter kind intertwines as \(P_tV_z=V_zP_t E_z\) by covariance. One uses the interior charge conditions to make the isometry, and can drop boundary charge or parity constraints that would mix exterior labels. One must still keep the entire nonlocal empty-mode condition. To compare columns below, straighten a larger contractible box, for instance through radius \(5r\) inside \(10r\). This can be done by relabeling even the fixed exterior near the box. It maps the tests covariantly and gives the same inner probe because the probe is invariant under the corresponding transformations. All surviving potentials fit inside radius \(r\) for large \(r\). Thus the two-step reduction gives a common even CAR probe of norm at most one. The estimate on each exterior block passes to arbitrary superpositions by orthogonality, with no factor for the number of blocks.

### CAR unit ball, lines 216–234 — SOUND

For the atomic block \(iE\), the positive eigenvector is \((1,-i)^t/\sqrt2\), giving annihilator \((c+id)/2\) in the stated convention. For general complex vectors the anticommutator gives \(\|a(v)\|\le\|v\|\), including differences between spectral spaces. On a normalized passing vector and for \(j\in B(x,2r)\),
\[
 \|a_c(P_* e_j)\psi\|
 \le \|(P_*-J)e_j\|+\|(1-p_{x,r})Je_j\|
 \le C e^{-c\sqrt r}+r^{-100}=:\delta_r.
\]
The first comparison uses the entire common base coordinate space after relabeling. It is insensitive to the topology of the complement. The omitted term \(a_c(p_{x,r}J e_j)\psi\) vanishes by emptiness.

Take the anticommuting auxiliary copy in its flat vacuum. In the formula for \(\mathcal J\) the first ordered product yields \(c^t P_*D_BP_* d/2\). Moving the second copy through the first in the subtracted product adds the complex conjugate matrix. Hence the factor \(1/2\) and skew sign are correct. The first product kills the auxiliary vacuum and the second costs at most \(\delta_r\) per coordinate, giving vector displacement at most \(Cr^2\delta_r\) under the quarter rotation by integrating its derivative. This is a vector estimate with arbitrary spectators.

Since \(P_*+\overline{P_*}=1\), \(0\le R\le1\) and \(\|(1-R)e_j\|\le C e^{-c'\sqrt r}\) on the inner ball by decay of the two flat columns outside \(B\). The scalar Lipschitz bounds for sine and cosine relative to their values at 1 apply by spectral calculus. Thus the rotated and desired frames \(U,V\) differ by at most \(C r e^{-c'\sqrt r}\) in norm by summing squared column errors. For
\[
 M=VU^t+(1-VV^t)(1-UU^t)
\]
one has \(MU=V,\ M^tV=U,\ \|M-I\|\le2\|U-V\|\). For large \(r\) the orthogonal polar factor exists, takes \(U\) to \(V\) and is a proper rotation. Its skew log is supported on a span of dimension \(O(r^2)\). The Majorana lift of a skew log \(X\) has generator norm at most \(\|X\|_1/4\) by real two-plane decomposition. Consequently an **exact** exchange of the inner generators up to common sign is available at extra operator norm cost \(O(r^3 e^{-c'\sqrt r})\). This removes any dependence on the number of terms in a CAR expansion.

Even probes ignore the common sign. Comparing the displaced joint vector with the initial one gives an expectation error bounded by \(C(r^2\delta_r+r^3 e^{-c'\sqrt r})\), also for the chosen reference vacuum. Taking the difference and then real and imaginary parts proves (13) in norm. The estimate holds for all passing vectors, which controls off-diagonal matrix elements without summing a matrix of individual bounds. For exact vacua the entire positive space is empty, so \(r^{-100}\) can be dropped. A small fixed fraction of \(L\) gives superpolynomial scalar compression. In particular
\[
 \|\Pi_0 B_v \Pi_0-c_L G_v\Pi_0\|=O(L^{-\infty})
\]
follows by applying row \(0\) to \(S_v\), then multiplying by \(G_v\). This does not bound the leakage of the unfiltered \(B_v\).

### Form estimate, lines 236–238 — SOUND

Let \(Y=Y_x-y_x\). Exact commutation with \(\Pi_i\) makes \(\|Y\Pi_i\|=\|\Pi_iY\Pi_i\|\). Truncate at a small fraction of \(L\), dephase and twirl when needed in row \(0\), and use the preceding scalar bound to obtain \(O(u L^{-30})\). The truncation itself need not commute with \(\Pi_i\). A truncation \(Y_r\) to radius \(r/2\) therefore has \(\langle Y_r^\dagger Y_r\rangle_i\le C u^2 r^{-60}\). Equation (13) for the square adds at most \(C u^2r^{-90}\), so \(\|Y P^i_{x,r}\|\le C u r^{-30}\) after restoring the tail.

Write \(Q_r=1-P^i_{x,r}\). Then \(\|Y-Q_rYQ_r\|\le2\|YP^i_{x,r}\|\). The dyadic difference \(Q_{2r}YQ_{2r}-Q_rYQ_r\) is supported on \(Q_{2r}\) on both sides by nesting. Its absolute form is bounded by \(C u r^{-30}Q_{2r}\). The first scale costs \(C u Q_1\), so (12) gives a convergent sum bounded by \(C'u C_i\). At the last scale the residual norm over all centres is \(O(u L^{-28})\), sufficient for (10). Multiplication **after centring** by an individual \(G_{v(x)}\) preserves the norm, support projection and Hermiticity of each row \(0\) increment, even with different choices at different centres. This step would be unjustified for a general off-diagonal probe with unrestricted charges.

**Item 3 verdict — SOUND.** The distinction between rows \(0\) and \(+\) is essential. I find no missing locality hypothesis on a sharp spectral projection and no assumption of a gap of the curved one-body Hamiltonian.

## 4. Uniform stability and the physical spectrum

### Local reduction, lines 242–267 — SOUND

The chiral reference has no demonstrated frustration-free decomposition with the local gaps needed by a frustration-free stability theorem. Commuting-projector stability does not cover it either. The local Schrieffer–Wolff reference supplies a method. The actual stability argument is the comparison proved here using (8), (10), (14) and (15). I checked those steps directly.

* Resolve each finite-support term against the commuting fast summands touching it. All disjoint fast summands commute also with those projections. The frequency pieces are therefore genuine eigenoperators for the full commutator. For \(S_n=\sum_{\omega\ne0} X_\omega/\omega\), one has \(S_n^\dagger=-S_n\) and \([S_n,H_f]=-\sum_{\omega\ne0} X_\omega\). The zero frequencies are retained. For any fixed number of steps there are finitely many possible local patterns and frequency differences. The nonzero minimum can be extremely small but is independent of sufficiently large \(L\), \(s\), and \(\lambda\). The maps preserve gauge invariance. Individual velocity terms can also be averaged, since adding a fixed collar to connected supports preserves the interaction bound at a reduced exponent.
* For overlapping sets with a fixed site in the first, sum the second interaction through the sites of the first. The loss is bounded by \(\sup_k k e^{-(\mu-\mu')k}\le1/(\mu-\mu')\). Counting both placements and the factor 2 for a commutator gives line 265. Splitting this loss among \(n\) brackets gives \(n^n/n!\le e^n\) in the exponential series. Allocate a positive exponent budget to each of the finitely many rotations. This gives a common positive analyticity radius in the weaker norm, hence a uniform Taylor remainder, without expanding in the extensive operator norm.
* The low-degree cancellation must be local. Take independent formal coefficients on whole local transmission, flip and direct terms. The Schur calculation in item 1 holds coefficient by coefficient, with the rung cancellation postponed. Commutator words at fixed degree and their frequency collars are bounded in range. The Hermitian differences from the extended return expressions, grouped per monomial, commute with \(H_f\) and have zero \(P\)-compression. Thus each annihilates \(P\). One direct check of the local implication is to undo the face dressing. On the enlarged support a basis with good pins has \(T^z=+1\), fixed face spins and flat switch bits. In a filled contractible box containing the support and a collar one extends any such switch pattern on the support by extending its vertex potential. The matter inputs are unrestricted. Every needed local basis input thus occurs in a global product input killed by the transformed difference. This proves two-sided local annihilation also when the distant exterior is defective. Mere cancellation of a sum on global flat configurations would not suffice.
* If \(P_{\rm box}\) is this local pin projector, then \(\pm X\le\|X\|(1-P_{\rm box})\) for the grouped difference, and the last projection is bounded by the sum of failed pins in the box. Bounded overlap gives \(\pm D_f\le C\lambda H_f\) in fast units. Degrees 5 through 119 of the commuting part have strength \(O(\lambda^3)\) after division by \(\lambda^2\). The exact remaining interaction begins at \(120-2=118\) in slow units. The extra rotations are used to estimate leakage, with no fitted high-order amplitudes. The exact effective Hamiltonian selecting the phase is computed through degree four.

### Filter, locality and sector restriction, lines 271–292 — SOUND

On finite tori take \(h\) as specified and write \(\omega=E_m-E_n\). For matrix elements from the isolated band to its complement in the neutral sector, \(-i\mathcal Q(V)_{mn}=-V_{mn}/\omega\), giving the projector derivative by differentiating the eigenprojection equation. Cross-charge entries vanish by symmetry even at exact degeneracies. The generator is Hermitian before multiplication by \(-i\). Differentiation gives
\[
 V-i\,\mathrm{ad}_H\mathcal Q(V)=h(\mathrm{ad}_H)V .
\]
For each invariant source the filtered operator has zero entries between band and complement. Its pullback therefore commutes with the initial band projection. No full-space separation is assumed on path I. Restricting the **dynamics used for locality** to the neutral sector would not have this justification.

The inverse Fourier kernel of \(h\) is Schwartz with integral one. The antiderivative for the quotient has a bounded jump and rapid decay on both sides, hence finite absolute moments of every order. The following bounds verify the volume and parameter dependence in (16).

* The connected support norm bounds the two-site sum by \(M e^{-\mu d}\). One can use \(e^{-\alpha d}(1+d)^{-4}\) with \(0<\alpha<\mu\) as the Lieb–Robinson weight. Its sum and convolution constant are bounded uniformly by quadratic ball growth, the triangle inequality and splitting at half the distance. These are the time-dependent spin bound hypotheses in [BMNS, Theorem 4.6](../A/refs/r3_1102.0842.txt). All finite-volume interactions here are continuous, with the bounds uniform in interpolation time. Grouping by centres gives input truncation cost \(C u e^{-\mu' r/4}\).
* Evolve the truncated input for \(|t|\le r/(cM)\). The conditional expectation error on the radius-\(r\) ball is bounded by a polynomial in \(r\) times \(C u e^{C M|t|-c' r}\), from summing outside commutators. Choose \(c\) large. For later times use the norm bound and the \(m\)-th kernel moment. The result is \(C_m u(1+M)^m(1+r)^{-m}\) for either filter.
* With \(b_{48}=u(1+M)^{48}\), integer shells of the flow generator have two-site sum at most \(C b_{48}\sum_{r\ge d/2}(1+r)^{2-48}\le C' b_{48}(1+d)^{-44}\). This polynomial weight is summable and convolution bounded on all these tori. The estimates apply to the supremum of each shell norm over the time interval. At \(b_{48}\le1\) the time-one Lieb–Robinson constant is bounded uniformly. For a filtered source truncated to the inner quarter of a ball, the support factor is \(O((1+r)^2)\) and the exterior weight sum is \(O((1+r)^{-42})\). Repeating a pullback keeps at least power 30, with strength \(O(b_{48})\). No second factor \((1+M)^{48}\) is needed. At fixed parameters one can increase the powers with finite, parameter-dependent constants.

### Slow interpolation and restoration, lines 294–342 — SOUND

On path I, \(M=O(1)\) and the velocity has strength \(O(\lambda^2)\). Inside the all-positive sector (8) starts the gap bootstrap at \(a_*-w_L\). At time zero the Gauss term drops out of the commutator dynamics of invariant inputs. Also \(G_v\) factors through the filter, since it commutes with \(H_*\). Applied to each grouped summand of \(A_s\) and to \(S_v\), the initial filter retains switch diagonality and invariance. It gives commutation with \(\Pi_0\) by the gap \(a_*-w_L\) of \(H_*\) across **all** charges. The \(S_v\) expectation is exactly \(c_L\). This is the point where the unpenalized comparison is needed.

For a bounded, fixed-support input, the Duhamel commutator with the velocity summed inside the time-\(t\) cone costs \(O(\lambda^2(1+|t|)^2)\). Outside a slightly larger cone the exponential tail is summable. Integrating in time adds at most one power, then the filter moment is finite. Pullback costs another \(O(\lambda^2)\) in norm from the summable generator commutator with the filtered input. For the resulting difference take the minimum of the \(O(\lambda^2)\) norm bound and a radius tail \(O((1+r)^{-60})\) for the two terms separately. The latter follows by using higher moments on I, where \(M\) is bounded. The minimum is at most \(C\lambda(1+r)^{-30}\). The prefactor \(\lambda^2\) therefore leaves \(O(\lambda^3)\) strength. Both summands commute with \(\Pi_+\) in the initial frame. The \(T\) sources also cost \(O(\lambda^3)\).

After subtracting the aligned scalar, the initial and induced contributions to \(n_G\) are \(2\kappa(1-s^2)\) and \(2\tau\kappa s^4 c_L\lambda^2\). In particular the sign favours positive charge. The centred leading sources cost \(C\lambda^2 C_0\) by row \(0\), **including** the centred swap multiplied by \(G_v\). Only the difference and \(T\) need \(C\lambda^3(C_0+n_G)\) by row \(+\). This gives (19) and upper energy \(w_L+O(\lambda^2 L^{-20})\) on \(\Pi_+\) in the same scalar convention. On the neutral complement \(C_0\ge1\) and \(n_G=0\). The separation improves strictly on \(a_*/2\) for small ratio and large \(L\), closing the continuity argument even at \(s=1,\tau=0\), where other charges can be degenerate. At \(\tau=1\) the charge coefficient before errors exceeds or equals \(\kappa\lambda^2/2\) by \(c_L\ge1/4\) and
\[
 (1-s^2)\big(2-(1+s^2)\lambda^2/2\big)\ge0 .
\]

Every Hamiltonian and the total generator on I commute with \(H_f\), so the transported band is in \(P\). The restoration is bounded below by \((\lambda^{-2}(1-C\lambda)-1)H_f\ge0\) and annihilates \(P\). No propagation for a large restoration velocity is required. On II the filter still uses the neutral gap. Its strength estimate after both pullbacks is
\[
 O(\lambda^{118})(1+O(\lambda^{-2}))^{48}=O(\lambda^{22}).
\]
The full restored interaction has the required \(M=O(\lambda^{-2})\) by (14). Row \(+\) therefore adds \(C\lambda^{22}(C_0+n_G)\) and a tail \(O(\lambda^{22} L^{-20})\). The same neutral bootstrap works.

Choose the ratio once so the total losses are below \(a_*/4\) against \(C_0\) and \(\kappa\lambda^2/8\) against \(n_G\), with \(\kappa\lambda^2<a_*\). Then the complement costs at least \(3\kappa\lambda^2/8\) before tails, since the counts commute, are integral and have common kernel \(\Pi_+\). Subtracting \(w_L\) and both sides' tails still leaves strictly more than \(\kappa\lambda^2/8\) for large \(L\). The constants can be chosen uniformly in \(s\).

For clarity on quantifiers, one should **not** require absorption of an infinite family of high-moment constants. After the fixed-power bootstrap, compress (15) to the transported band in the initial frame. At each fixed ratio each pulled-back velocity source admits arbitrarily high tail powers. Truncate at a small fraction of \(L\) and use exact-vacuum scalar compression from item 3. The nonscalar part remains \(O_\lambda(L^{-\infty})\) even after summing \(O(L^2)\) centres and integrating both paths. The restoration vanishes on the band. This proves the bandwidth claim at the very same ratio.

**Item 4 verdict — SOUND.** Undoing the rotations and multiplying by \(j\) gives \(E_{16}-E_{15}>\kappa D\lambda^4/8>D\lambda^4/8000\) along (3) on the full tensor product. No direct invocation of an open-boundary local gap or a frustration-free stability result is needed. This is an existential smallness result.

## 5. Phase and torus data — SOUND at the stated physical standard

**Line 346, spectral flow.** At fixed ratio one can now use a filter for the *full* separation in physical units on (3). The original interaction and its derivative are finite range, differentiable and uniformly bounded in local strength on these periodic lattices. Truncating a pulled-back fixed local probe at \(L^{1/4}\) costs \(O_\lambda(L^{-\infty})\). The exact-vacuum version of (13) gives the same accuracy for the compressed probe at the start.

There is a scope issue worth clarifying. BMNS Assumption 4.3 for every finite restriction is stronger than a gap on large tori. The thermodynamic statement here works for limits of the periodic bands. For a fixed local input, the dynamics of (3) at bounded real times converge uniformly in \(s\) by the exponential bound applied to terms near the remote periodic seam. Truncating the filter time and then removing the truncation gives convergence of every fixed generator source. The summable shell estimate from item 4 lets one first restrict the flow on a local probe to a large fixed box with uniformly small error, then pass to the limit in that box. The inverse flows converge the same way. Thus the limiting automorphism identifies the weak limits of the torus bands. There is no step requiring a uniform gap on open chiral samples.

**Lines 348–356, A252 lines 368–423.** At \(s=0\) removing the face dressing pins product ancillas. The positive Gauss average then acts by the ordinary spin swap and a switch gradient. Adding an elementary odd-face penalty and flattening ancillary excitation energies to positive pin costs preserves the projector and gap by (8) and the commuting counts. The exchange defect is deconfined in the reference. Indeed for \(C=1+A^2/9\) the flat patch fixes the diagonal moments through order \(h\) when walks of length \(2h\) fit. In \(0\le C\le1\) all later diagonal moments are bounded by the \(h\)-th, at most \((8/9)^h\) there. The binomial tail in the local square root costs at most \(3(8/9)^h\). Taking \(h\) proportional to distance from defects capped at \(L/8\) and summing costs a constant per endpoint plus an exponentially small size tail. Projection costs at most one matter occupation per component and a possible exchange charge for the simultaneous swap. Switch \(Z\)-strings change the two endpoint charges without string energy.

For the two independent sheets the negative projectors have the degree computed in [A234 §7](../A/FLAGSHIP_PHYS.md) and reviewed in [REF5](../REF5/REFEREE_A237.md). The three preimages at positive middle axis contribute \(-1+1+1=1\) in both copies. The two parity gauge constraints remain independent. I use the requested Kitaev identification of each parity-gauged band and ordinary finite permutation gauging including the defect sewing rule. With fixed switch background the bonds literally put the copies on the indicated cover. Temporal identifications in the Gauss average are the same permutations with positive weight. There is no separate symmetry-protected sign system. These are the microscopic reasons for the canonical permutation extension under that input. Neither the small bandwidth nor the category verifier establishes that physical dictionary by itself.

The ordinary permutation count gives six diagonal resolutions \((a,a)_\pm\), of dimension \(d_a^2\), and three unequal-pair objects of dimension \(2d_a d_b\). The defect sector adds two objects of dimension \(2d_a\) for each seed label \(a\). The canonical defect weights are \(h_a/2+1/32\) and their half-unit translates for \(h_a=0,1/2,1/16\). This yields four invertibles, seven objects of dimension 2 and four of dimension \(\sqrt8\). The global dimension is \(4+28+32=64\). For \(z=e^{2\pi i/64}\) the Gauss sum is \(8z^8\), giving \(c_-=1\bmod 8\). The representative 1 uses the two positive layers and ordinary finite gauging.

**Which extension.** There is no independent fractionalization choice because the two seed fermions form the induced exchange module, whose positive-degree cohomology vanishes. The two \(H^3\) choices cannot be told apart by rank. In the supplied category the centralizer of the exchange boson \(K\) consists of \(I,J,K,L,Y_2,Y_4,Y_6,D,E\). Condensing \(1+K\) identifies the three pairs \((I,K),(J,L),(Y_2,Y_6)\) and splits \(Y_4,D,E\) in two each. The \(Y_4\) pieces are fermions. Each \(D\) piece has dimension \(\sqrt2\), twist \(z^4\), and a unique nonunit invertible stabilizer by the dimension of \(s s^*\). The image of \(J\) takes \(D\) to \(E\), excluding it. The stabilizers are different fermions because the two resolutions are exchanged along with the fermions. Duality preserves stabilizers and twist, so each piece is self-dual. The two pieces multiply to the dimension-two object of twist \(z^8\), since an invertible summand would identify their stabilizers. Balancing gives trivial mutual monodromy. The resulting two nondegenerate Ising factors exhaust dimension 16 and have the same chirality.

The additional test in A252 §7.1 is consistent. In the signed-link embedding the dimer condition is the maximum of the two-port contraction. Simultaneous real rotation of ports and matter and conjugation of the link matrices preserve that condition, the hopping and flatness. The rotation by \(\pi/4\) exchanges the permutation character \(h\) and sign product \(\ell\). The odd-odd encoding requires the minus sign in the recorded exterior swap. With that sign, exchanging the recording and spectator bits exchanges the two character constraints, and endpoint flips map the open \(h\) line to the open \(\ell\) line. Even total onsite parity ensures locality on decoding. Their differing closed actions preclude identifying them. In the ribbon interpretation this moves \(K\) to a different boson. Of the four \(\sqrt8\) objects, \(K\) fixes \(D,E\), \(L\) fixes \(P,Q\), and \(J\) fixes none. The alternative cocycle negates the squared twists of \(P,Q\) while leaving those of \(D,E\) unchanged, preventing such a braided symmetry. The test applies at the reference. It requires no microscopic normalizer symmetry along the whole path.

**Primeness and an independent two-handle test, lines 346, 354.** I used [check_handles.py](check_handles.py) on the 15-object fusion and braiding tables in [the cited file](../A/results/phys2_swap.spec.json). It computes the twists from the ribbon traces, checks dimensions and balancing on every channel, and tests all subsets containing the unit for product closure. The arithmetic is in \(\mathbb Z[z]/(z^{32}+1)\). All simples are self-dual. The proper nontrivial closed subsets have the following centres, using \(\theta_c/(\theta_a\theta_b)=1\) for every output \(c\) to test centrality.

| Rank | Number | Müger centre |
|---|---:|---|
| 2 | 3 | Each entire pair |
| 4 | 1 | All invertibles |
| 5 | 1 | Entire rank-five subcategory |
| 7 | 1 | All invertibles |
| 9 | 2 | \(\{I,K\}\) and \(\{I,L\}\) |
| 11 | 1 | \(\{I,J\}\) |

The Müger centre of the whole category is trivial. Including the trivial and full subsets gives eleven subcategories. There is no proper nontrivial modular factor. I matched the input file's SHA-256 to the supplied [NFR certificate](../A/results/phys3_verify.log) and use that certificate for associativity and braiding coherence. I did not rerun its full verifier.

The handle observable needs special care. In A252 (6a) the pair of Clifford factors at a visited vertex gives the two port pairs with a minus sign. Those signs cancel on an even cycle. On a link \(u_{e0}u_{e1}=z_e b_{vj,0}b_{vj,1}b_{wk,0}b_{wk,1}\). With \(T^z=+1\) the loop therefore measures **the determinant \(h\ell\)**. The permutation alone measures \(h\). In the disconnected case the determinant bits \(d\) add the two nonzero sign twists of an unordered pair. In a connected cover with switch bits \(p\ne0\), a switched handle has determinant \(-\chi(2L\hat\mu)\), where \(2L\hat\mu\) is nonzero modulo twice the cover period lattice. Two of the three admissible characters are negative there. A commuting unswitched handle is scalar and two switched handles agree up to sign. Thus \(d=00\) twice and \(d=p\) once.

Independently, in the categorical torus basis a core line \(g\) fuses and a transverse line \(k\) measures monodromy. For \(I,K,L,J=1,h,\ell,h\ell\) in that order the traces are
\[
 T_{gk}=\sum_{x:\,gx=x}\frac{\theta_{kx}}{\theta_k\theta_x}
 =\begin{pmatrix}
 15&3&3&7\\3&3&-1&-1\\3&-1&3&-1\\7&-1&-1&7
 \end{pmatrix}_{gk}.
\]
In particular \(J\) is the unique nontrivial character line of trace 7, while exchange and its normalizer image have trace 3. Fourier inversion of these commuting binary observables in the script agrees entry by entry with the cover calculation.

| \(p\) vs. \(d\) | 00 | 01 | 10 | 11 | Total |
|---|---:|---:|---:|---:|---:|
| 00 | 3 | 1 | 1 | 1 | 6 |
| 01 | 2 | 1 | 0 | 0 | 3 |
| 10 | 2 | 0 | 1 | 0 | 3 |
| 11 | 2 | 0 | 0 | 1 | 3 |
| Total | **9** | **2** | **2** | **2** | **15** |

Along (3) the dressed loop survives. Even port products flip precisely the selected axes in both layers. Signs cancel on a bond and are compensated by \(T^z\) for a transmission. The selective flip commutes with \(T^z\), and each swap preserves the two-sheet port product. Integer ranks in the isolated band for the face and determinant projectors are consequently constant. Only the column totals are claimed away from the reference. Run `. ../theory.env && "$AUTOTQFT_PYTHON" -B check_handles.py` from REF6.

**Item 5 verdict — SOUND** with the two stated physical inputs. An independent reconstruction of every infinite-volume sector from the spin algebra remains outside this conclusion.

## 6. A266 — SOUND

**Lines 358–377, (21)–(22).** Relative to the A265 table the [A266 table](../A/results/phys3_half.json) changes only the two opposite-pair coefficients and the two \(Q\) coefficients, apart from the card and scale definitions. In the first-order perturbation every \(V\) changes one transmission bit and every \(U\) changes the four-face syndrome. A mixed second-order return is impossible. At fixed \(\gamma\) the \(VV\) contribution completes \(K'-4s^2N\) with the direct term, and \(UU\) gives \(-s^2\gamma^2(2 b_0 N+\kappa\sum_v B_v)\). The direct \(-\kappa(1-s^2)\sum_vG_v\) is unchanged. This proves (22) including its sign and normalization.

**Line 379.** Halving the \(Q\) coefficient gives \(m=1/2\) in the one-body matrix. The squared dispersion is separately affine in the two cosines with corner values \((m+2)^2,m^2,m^2,(m-2)^2\). For \(1/2\le m\le1\) it lies in \([1/4,9]\), so expansion about 5 has ratio at most \(19/20\). At half mass the upper endpoint is \(25/4\), giving ratio \(12/13\) about \(13/4\). Thus one may use \(24L^2(19/20)^L\) uniformly. The occupied projector degree and the parity crossing are unchanged. The open skew norm is at most \(2+m\le3\) and the same reflection and tangential block inequalities hold. At the flat minimum \(\epsilon=1/2\) the smooth cutoff already equals one by continuity. This gives (8) and the disk estimates with the same charge-independent cost constant. Along a comparison with full Gauss energy the mass can be varied through this interval while retaining the gap.

**Lines 381–392.** The stronger uniform claim needs more than a bare \(O(\lambda)\) slow error. For \(U\)-centres with odd multiplicity let the binary array be \(q\). Zero syndrome says \((1+S_x)(1+S_y)q=0\) with the two lattice shifts. Summing rectangular differences gives \(q_{ij}=q_{i0}+q_{0j}+q_{00}\). If the row function is nonconstant, each column contains a one. Otherwise a nonzero array contains a whole column of ones. Hence the minimum nonzero weight is \(L\). Three \(U\)'s cannot return, even with repeated centres. The transmission condition requires an even number on each edge and a direct term repairs neither syndrome. This proves zero third-order compression.

At fourth order the terms with no \(U\) give exactly the primed (4). A single \(U\) cannot return. As in item 4, these zero-compression differences can be included in the fast form estimate. The remaining degree-four commuting terms have at least two powers of \(\gamma\) and denominators independent of \(\gamma\). Leaving them in \(T'\) after division by \(\lambda^2\) costs at most
\[
 C(\lambda^2\gamma^2+\lambda^3)\le 2C\gamma^3
 \qquad(0<\lambda\le\gamma<1).
\]
On I use row \(0\) for \(\lambda^2 A'_s\) and the centred swap with coefficient \(-\kappa s^2\gamma^2\). The velocity is \(O(\gamma^2)\), so the same interpolation of norm and tails bounds the charge-sensitive differences by \(O(\gamma^3)\). Using the half-mass purity lower bound gives
\[
 2\kappa(1-s^2)+2\kappa s^2\gamma^2 c_L-\kappa\gamma^2/2
 \ \ge\ \kappa(1-s^2)(2-\gamma^2/2)\ge0.
\]
Path II adds a loss bounded by \(C\lambda^{22}\le C\gamma^{22}\). Taking \(\gamma_0\) small, then \(L\) large at fixed parameters, gives the same width conclusion and separation \(>\kappa j\gamma^2/8>f^2/(8000D)\).

The \(O(\lambda)\) statement on lines 377 and 392 applies to the remaining **slow** terms after separating the fast form errors. In that reading, for fixed small nonzero \(\gamma\) one may take \(\lambda\) sufficiently small compared with \(\kappa\gamma^2\) and use only (22) for phase selection. The bare \(B_v\) still needs the charge-selection proof. At \(\gamma=\lambda\), \(f=j\) and the electric splitting first appears at fourth order. The four magnitudes then collapse to three. The manuscript makes this qualification correctly.

## Overall verdict on the headline — SOUND

For each sufficiently small **fixed** positive \(\lambda\) and all sufficiently large tori with \(4\mid L\), I find the stated 15-state band in the full spin space along (3), with width \(O_\lambda(DL^{-\infty})\) and gap above its top strictly larger than \(D\lambda^4/8000\). The prime rank-15, FP dimension 64, \(c_-=1\) exchange gauging survives at the stated Kitaev and ordinary finite-gauging standard. The spectral proof is independent of those classification inputs.

I accept R1/L1 at \(K=4\) for A265 and \(K=2\) for A266 with fixed small nonzero drive fraction, where \(K\) denotes the first effective order selecting the complete phase. The proof additionally bounds a finite sequence of rotations through degree 119. A266 gives \(>f^2/(8000D)\) for the stated fixed \(0<\lambda\le\gamma<\gamma_0\), including the fourth-order boundary. The thresholds are existential. This gives no certification of the old A252 ratios, a moderate experimental drive, or finite-period simulation errors.
