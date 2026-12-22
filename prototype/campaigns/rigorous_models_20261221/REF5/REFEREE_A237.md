# Referee report on A237, A236 and A240

Locations refer to `../A/FLAGSHIP_PHYS.md` and the steps and units in `../A/results/phys_model.json`. I take the local checks in `../tools/CHECKS.md` at 17:08 as given. I use the specified torus with periods \(La,Lb\). For instance, A237 has \(2L^2\) corners, which matters for both parity and the splitting estimate.

The exact coefficient check can be replayed in REF5 with `. ../theory.env && "$AUTOTQFT_PYTHON" -B certify_a.py`.

## 1. Reduction, physical projection and counting — SOUND

**§2, lines 61–84, and §6, lines 191–198.** Put \(\eta_j=v_j^t\chi\). Moving the first matter Majorana past the second bond Majorana gives \(-JP_iP_j=+iJu_e\eta_i\eta_j\) on an oriented edge. The onsite term is \(iJm_rc_rd_r\). The two antisymmetric entries per pair in (2) then give vacuum contribution \(-J\epsilon\) and occupation cost \(2J\epsilon\), with no further factor of two. Either direction separately pairs orthogonal onsite lines into dimers, hence has operator norm one at arbitrary signs. The mass adds at most one. In a flat gauge the forward and reverse blocks give \(iS_\mu\sin k_\mu+E\cos k_\mu\). The three generators anticommute, giving (3).

For a connected sheet with \(N\) vertices, the \(2N\) bond modes give one line per sign assignment. The incidence map over \(\mathbb F_2\) has kernel the two constant vertex functions. The orbit invariants are \(N-1\) independent plaquettes (the sole relation is their total product) and two periods. Equivalently, a quotient of two sign fields with identical invariants is exact by path integration. There are \(2^{N+1}\) orbits, including all curved fields. This argument uses the stored signs on both traversals.

Group the slots of \(\prod u\) at each source as \(1,2_{+x},3,4_{+y}\). Restoring slots 2 and 4 multiplies by \(\operatorname{sgn}(U_x)\operatorname{sgn}(U_y)\). The link phase \(i^{2N}=(-1)^N\) cancels the sign from \(\prod Q=(-1)^NP_f\), giving precisely (9). On the allowed stabilizer parity the gauge projector has squared output norm \(2^{1-N}\) on a unit vector in a fixed representative, by orthogonality of distinct link lines. It annihilates the opposite parity. This works even with matter zero modes. Thus \(2^{N+1}2^{N-1}=4^N\) per sheet at fixed centers. For \(q\) components each has its own stabilizer, and summing over center configurations gives \(8^{qL^2}\) states. Translations act on states and impose no quotient.

Both site-shift signs are positive on the specified even rectangles. An entire flat seam has even length, so (9) requires even parity separately on each sheet. Starting at \(m>2\) the vacuum is empty up to gapped continuation. A self-inverse momentum has one complex level with signed coefficient \(m+\cos k_x+\cos k_y\). Down to \(+1\) there is one crossing at \((\pi,\pi)\), and down to \(-1\) two more at \((0,\pi),(\pi,0)\). Only the fully periodic grid contains any of these points. Its vacuum fails at either sign. The other three pass. At \(|m|=1\), \(\epsilon\ge1\), so the rejected sector costs at least \(2J\) and excitations of an accepted sector at least \(4J\) relative to their respective free vacua. This yields \(2\cdot3^q\) candidates, subject to the energy comparison below. A rewired \(pL\times L\) component in §8 has just one test by the same argument.

## 2. Reflection with a chiral band — SOUND

**§3, lines 88–118, especially (4).** The internal transformation matters. Since \(S_\mu\) anticommutes with \(E\) and \(S_\perp\), the reflected normal block \(-uT_\mu^t\) becomes \(-uT_\mu\), the transverse block \(uT_\perp\) becomes \(-uT_\perp\), and \(mE\) becomes \(-mE\). Thus the **entire** transformed right block is \(C^t\) with the copied masses unchanged in \(C\), even for independent inhomogeneous masses.

The two cuts touch disjoint sets of right vertices. Fixing the stored signs to \(+\) and \(-\) respectively gives left-to-right blocks
\[
T_\mu S_\mu=(I+ES_\mu)/2,\qquad T_\mu^tS_\mu=(I-ES_\mu)/2 .
\]
Both are projections since \(ES_\mu\) is a symmetric involution. In particular the reverse seam does not introduce a negative eigenvalue of \(K\). In a common eigenbasis of \(K\), Schur elimination gives
\[
\det B\,\det C\,\det(I+C^{-t}K B^{-1}K).
\]
In a principal minor on \(J\), expand through \(I\) in the middle. The factors are \(k_Ik_J\det(C^{-1})_{I,J}\det(B^{-1})_{I,J}\). This proves the real inner product (4), including when \(K\) has a kernel. The two norms squared really are the two copy determinants. For \(s>0\) all full determinants are positive products of \(s^2+\epsilon^2\). Logarithms are legitimate and the normalized integral is \(\pi\epsilon\) per pair before division by \(\pi\), also at zero.

On undoing the reflection, each seam square has equal transverse signs and equal normal signs. Its product is positive. This proof can change holonomies. It needs neither an orientation-preserving matter rotation on a physical quartet nor a reflected configuration of the actual centers. It bounds the free vacuum in the enlarged optimization. Projection can only raise its energy.

## 3. Simultaneous estimate and finite-size gap — SOUND

**§4, lines 122–135.** With reward \(M/16\), a maximizer reflects to two maximizers because the reward averages exactly. Minimize the combined number of unequal adjacent masses and negative faces among them. In the mean, interior defects are counted once and cut defects disappear. Both directions are available, so this choice has no defects. The secondary minimization need only produce one constant flat maximizer.

On each twist grid, writing \(c_i=\cos k_i\),
\[
\lambda=2+m^2+2m(c_x+c_y)+2c_xc_y .
\]
The nonconstant terms average to zero even after multiplication by \(S=\sum_i\sin^2 k_i\), by separate Fourier sums of orders at most three. Thus \(\overline S=1\), \(\overline{S\lambda}=2+m^2\). At \(S>0\) the second derivative of \(\sqrt\lambda\) is \(S/\lambda^{3/2}\). The other points contribute nonnegative measures. For \(|m|\le1\) Jensen gives \(f''\ge(2+m^2)^{-3/2}>1/6\). The shift by \((\pi,\pi)\) permutes each twist grid and reverses the mass in the dispersion. Thus \(f(m)-m^2/12\) is even and convex on this interval, hence nondecreasing on \([0,1]\), including at cusps. This gives a loss at least \((1-m^2)/12\ge1/16\) for every uniform mixed option. The zero-reward extension to arbitrary finite mass sets in \([-1,1]\) follows too.

**§4, lines 137–148.** Reflecting at a block boundary sends block index \(i\) to \(2j-1-i\) modulo an even length in blocks. This reverses both parity and the within-block coordinate, so the alternating label is preserved. Both seams lie on block boundaries. A crossing face is unmarked and becomes positive, and newly adjacent labels agree. Every unmarked face and every unequal pair can be hit by at least one such cut. The same tie-break therefore forces constant labels and positive unmarked faces. A nonzero marked reward then forces a single saturated mass everywhere and exactly \(N/4\) negative marks. The required loss is \((4/25)(N/4)=N/25\). With no marked reward, the first maximization suffices. Averaging the four tilings charges each clean negative face \(1/25\) while retaining the full mixed reward. There is no separate flux lower bound assumed in a disordered mass background.

**§5, lines 152–187.** The vertical sign changes horizontally exactly across the specified even-even marks. Quotients with the same flux have only gauge and the two twist freedoms. The bipartite sign reverses the hopping and a subsequent overall minus sign reverses only the mass. For \(B=-A^2\), \({\cal F}/N=(2N)^{-1}\operatorname{Tr}\sqrt B\). The square-root binomial coefficients \(w_j>0\) sum to one. Truncation from above is valid even at a zero eigenvalue. Only the flat term needs a lower estimate, with subtracted tail
\[
t_K=3\,4^{-K}{2K\choose K}(8/9)^{K+1},
\]
using the telescoping residual \(1-\sum_{j=1}^K w_j\). Since \(2K=64<L\), no polynomial trace distinguishes twists, including in the magnetic cell.

I independently checked (7)–(8) with exact integers and rationals in [certify_a.py](certify_a.py). For flat signs the mean of \((1+\cos k)^j\) is \(2^{-j}{2j\choose j}\), giving the printed flat sum. For the marks I used a \(2\times4\) cell with vertical signs positive and horizontal signs negative only at even \(x\), \(y=1,2\bmod4\). It has the same marked faces. Keeping the cell translations as formal monomials, the squared coefficient norm of \((2A)^j e\) gives the return coefficient of \((4B)^j\). No torus closure or eigenvalue estimate enters. All 66 moments agree with `phys_moments.json`, including the second moments \(224,232\). In particular my rational result satisfies
\[
40399 < 10^6\left[
3\sum_{j=1}^{32}w_j\sum_{k=0}^j{j\choose k}
\frac{h^{\rm mark}_k-h^{\rm flat}_k}{(-36)^k}-t_{32}\right]<40400 .
\]
This suffices for the required \(1/25\), including every Wilson twist.

**§1, lines 39–43, §4, line 148, and §6, lines 198–202.** For nonconstant centers the disagreeing edges form a nonempty even subgraph. A cycle has at least four distinct vertices on these tori, all mixed. This counts across sheets, giving \(J/4\) in total. For constant centers every negative face is clean, and their number must be even on each sheet, giving \(2J/25\) if any occur. Together with the projection costs this bounds all states outside the candidate band relative to the sum of the best free flat energies.

In the expansion about 5 each power \(n\) has separate Fourier degrees \(\le n\), so all grids agree below \(L\). Each omitted tail costs at most \(JN\sqrt5(4/5)^L\). Include both tails, sum over sheets and use \(2\sqrt5<6\). Even for \(q=4\),
\[
B_L/J\le24 L^2(4/5)^L \le24(84)^2(4/5)^{84}<1226/10^6<1/500 .
\]
The ratio at successive integers is \((4/5)(1+1/L)^2<1\). Hence the gap **above the top** is \(>2J/25-J/500=39J/500\). This is a band separation. The antiperiodic grid in each direction actually attains the reference. In \(\sqrt{a+b\cos k}\), \(a>|b|\), every nonconstant even cosine coefficient is negative for \(b\ne0\), since only even binomial terms contribute and have negative sign. A half-step shift flips the odd multiples of the even length, improving the sum strictly on some lines in each direction.

The optional interval in line 202 also checks. For \(\rho=4g/J\) with \(|\rho-1|\le1/100\), \((2+(101/100)^2)^3<36\) maintains the curvature estimate. The mixed loss is at least \((\rho^2-(\rho/2)^2)/12=\rho^2/16>3/50\). The saturated onsite change has norm \(|\rho-1|\), so each singular value shifts by at most that amount at fixed signs. Comparing both backgrounds leaves \(40399/10^6-2/100>1/50\) per site for the marks. The flat singular interval \([99/100,301/100]\) gives \(|1-\lambda/5|<5/6\). The width at \(L=120\) is below \(109J/10^6\) and decreasing, giving the stated \(19J/500\) bound from \(2J/50\).

## 4. Identification of the anyons — SOUND at the stated Kitaev standard

**§7, lines 206–217.** Equation (6) supplies a lower cost. The independent upper bound for separating fluxes also works. For \(C=I+A^2/9\) the contractible flat patch fixes the diagonal moments up to order \(h\), each computed by walks of length at most \(2h\). For \(j>h\), \(0\le C^j\le C^h\). Thus on that root both diagonal moments, even for a gapless vortex core, belong to \([0,(8/9)^h]\). Their difference in absolute value is bounded by the same upper endpoint. The binomial tail costs at most \(3(8/9)^h\). Summation gives a constant per negative face since \(\sum_d(d+1)(8/9)^{\lfloor d/8\rfloor}<\infty\), plus the stated size tail. Parity costs at most \(6J\) per component. A local \(ib_jc\) toggles the corresponding stored sign and the matter parity, respecting (9). These facts support deconfinement. An arbitrary bare cut operator need not produce the lowest state at its endpoints.

A disk cannot change a flat holonomy without changing plaquettes, since representative cycles can be chosen outside it. After local gauge alignment the flat covariances on the disk agree up to exponentially small tails by the convergent inverse-square-root expansion. Center-changing terms have zero diagonal expectation. With the minimizing double-antiperiodic sector established above, subtracting the local expectation removes the only low-band matrix element, giving the stated commutator bound without subtracting \(B_L\).

**§7, lines 223–231.** First choose an orientation. With \(h=J\) fixed, all interpolated masses lie in \([-1,1]\). The zero-reward reflection bound puts the matter energy above or at the same reference, so each wrong center costs at least \(2h\) relative to that reference including the aligned field energy. The aligned Hamiltonian is unchanged throughout the interpolation. At the endpoint the sheets have independent physical tensor factors. Selection of a broken-symmetry vacuum is essential here. A uniform path opening a splitting from zero field within the full two-orientation band is unnecessary.

In the enlarged gauging \(D=(-i)^3b_1b_2b_3b_4cd\) is the local fermion parity. The two minus signs from \(D_i\) and the incident electric operator cancel on \(C_e\). Since \(C_e\) anticommutes with \(\ell^x_e\), the indicated quarter rotation gives \(V\ell^x_e V^\dagger=C_e\) and \(V^\dagger\ell^z_e V=u_e\ell^x_e\). The even generators commute across edges. In \(C_e=1\) the inverse transform reduces Gauss to \(D_i=1\) and fixes every ancillary qubit. A wrong dimer can be corrected with \(\ell_e^x\) at gain \(2\Lambda\) and hopping loss at most \(2J\). Correcting all gives a lower cost \(2J\) per defect at \(\Lambda=2J\). The ungauged dimers have strictly localized occupied bond orbitals and zero Chern number. No diagonal identification of the two gauge fields occurs.

**§7, lines 233–257, and §8, lines 261–272.** Since \(E=iY\), \(iA=-v\cdot\sigma\). With the sign of Kitaev (54) the negative projector has degree given by \(-\cos k_x\cos k_y\) at each positive middle-axis preimage. For \(+1\) the signed sum is \(-1+1+1=1\), and for \(-1\) it is \(-1\). Both sheets have the same oriented axes.

The external physics input is precisely odd-index parity gauging and the spin/chirality relation in Kitaev, *Ann. Phys.* **321** (2006), §§7–10, App. C, Table 1 and (96). It supplies the unpaired vortex mode, \(f\) charge, \(\sigma^2=1+f\) and \(\theta_\sigma=e^{i\pi\nu/8}\). The listed \(F,R\) specialize correctly at \(\nu=\pm1\). Neither the rank nor a pentagon test supplies this input. Given it, independent Gauss constraints and the pinned product prove the Deligne product in a **single** orientation. There are \(4,4,1\) simples of dimensions \(1,\sqrt2,2\), respectively, hence rank 9, global dimension 16 and \(c_-=\nu\bmod 8\). Gauging only combined parity would give even index and no such dimension-two simple. Translation takes the elementary cuts and charges to the opposite coset and preserves the selected centers, so it exchanges the factors. This inference concerns intrinsic order and the permutation of species. It needs no assumption about braiding at a crystalline defect core. The manuscript correctly disclaims an independent construction of the infinite-plane observable-algebra category.

## 5. Physical proposal — SOUND with a control caveat

**§1, line 37.** A balanced quartet involution is locally conjugate to \(X\oplus X\). Equal calibrated forces on two resolved disjoint transitions can therefore give that axis. For one addressed pair a closed motional loop generates a phase proportional to \((aP_i+bP_j)^2=(a^2+b^2)I+2abP_iP_j\). Relative force phase controls the sign and integrated geometric phase controls the magnitude. Conjugations and a product formula are consistent with the noncommuting axes.

A matching alone does **not** isolate parallel gates driven on one common mode. Squaring a sum over several pairs produces unwanted interpair terms. The safe implementation is sequential addressed pairs with motion closed after each, or independently shaped forces canceling those phases. “Bichromatic” should be understood per resolved transition. Low et al. and Hrmo et al. support qudit control and entanglement, without demonstrating this lattice-wide Hamiltonian. The text allows pair addressing and disclaims exact simultaneous analog isolation, so this qualification does not invalidate the proposal.

## Overall verdict — SOUND

For \(4\mid L,\ L\ge84\), \(g=J/4\) and the specified periods, the strict \(39J/500\) separation survives above **6, 18 and 162** states for A236, A237 and A240 respectively. The A237 conclusion \(\mathcal I_\nu\boxtimes\mathcal I_\nu\) with translation exchange survives at Kitaev's stated physical standard. The exact spectral argument is independent of that classification input. No robustness to arbitrary transverse perturbations or scalable analog implementation follows.
