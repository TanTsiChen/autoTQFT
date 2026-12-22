# A265 · Charge selection in a six-ion chiral bilayer

**Thread A, Round 14.** Slow down the two opposite-link exchanges in A252. This leaves the exact symmetry intact and puts its electric energy **two orders below** the chiral gap. The ratio of the two gaps can now be used in a proof. A bare four-link flip still omits the spin swap on the full low block. On the chiral vacua its first-order action is a *positive multiple of the full gauge transformation*. The proof must control both its matrix elements out of the vacua and every other term at the same order.

**Result.** Write \(t=\lambda D,\ j=\lambda^2D\). There exists \(\lambda_0>0\) such that for every fixed \(0<\lambda<\lambda_0\), on all sufficiently large square tori with \(4\mid L\), the physical Hamiltonian (1) has
\[
 E_{15}-E_1=O_\lambda(D L^{-\infty}),\qquad
 E_{16}-E_{15}>\frac{\kappa}{8}D\lambda^4>\frac{D\lambda^4}{8000}.
\]
Here \(O(L^{-\infty})\) means every inverse power with its own constant. The bound holds on the whole comparison path (3) in the **full spin space**. At fixed ratio the low band is connected by local spectral flow to ordinary gauging of two positive Ising layers. The interpretation is **R1, K = 4, L1, prime**, rank 15, global FP dimension 64 and \(c_-=1\), with the Kitaev and finite-gauging inputs of §7. The proof of separation uses neither identification input.

**Limits.** No exact microscopic Gauss energy was obtained within P. No assertion is made at \(\lambda=1/4\) or for [A252 (14)](FLAGSHIP_PHYS2.md#82-the-full-path). A265 has one fixed small perturbative ratio, no size-dependent hierarchy and no independent fourth-order control. The proof gives no usable numerical threshold. This satisfies the size-independent perturbative reading of O(1). If a certified moderate ratio is required, that stronger physical bar remains open. No L2 result.

**Lower order.** [A266 in §8](#8-a266--second-order-for-a-fixed-drive-fraction) uses the fourth magnitude for an adjustable drive. At a sufficiently small *fixed* drive fraction it gives the same prime phase at K = 2. The following comparison counts magnitudes after expansion into single-ion and pair forces. The splitting is the coefficient multiplying Q.

| Model | Splitting | Opposite pair | Controlled gap above the 15-state band |
|---|---:|---:|---|
| A252 | \(2j\) | \(t\) | Open at \(t/D=1/4\) |
| A265 | \(2j\) | \(j\) | \(> j^2/(8000D)\) at small fixed \(\lambda\) |
| A266 | \(j\) | \(f=\gamma t\) | \(> f^2/(8000D)\) for \(0<\lambda\le\gamma<\gamma_0\) |

[Terms](results/phys3_pairs.json) · [Fourth-order coefficients](results/phys3_words.json) · [Independent rotations and face solve](results/phys3_words.log) · [Prior work](NOVELTY_PHYS.md#round-14--implementing-the-full-exchange-generator)

## 1. Physical magnet

![Common six-ion cell, straight and crossed bonds, and the four incident switches](results/phys2_cell.png)

The [Round 13 geometry](results/phys2_cell.svg) applies unchanged. In the third panel A265 applies each opposite-link exchange at strength j, A266 at f.

Use the square lattice and internal levels of [A252 §4](FLAGSHIP_PHYS2.md#4-a252--a-six-ion-local-exchange-symmetry). This list defines the model independently. Each vertex v has two four-level ions \(a=0,1\) for the sheets. The two outgoing links each carry a four-level ion, with commuting internal Pauli pairs \((X,Z)\) and \((T^x,T^z)\). At the northeast face p put two four-level ions, each supplying two of the four internal spins \(A_{\mu p}\), in pairs (0,1) and (2,3). Thus the space is \((\mathbb C^4)^{\otimes 6L^2}\) with no constraint. On the sheet ions, writing two Pauli letters for an internal tensor product, use
\[
 Q=-ZZ,\quad P_1=XI,\quad P_2=-XZ,\quad
 P_3=(ZX-IY)/\sqrt2,\quad P_4=(ZY-IX)/\sqrt2.
\]
The directed links \(e=(v,r;w,k)\) use \((r,k)=(1,2)\) along x and \((3,4)\) along y. Define
\[
 P_{vr}^{\pm}=P_{vr,0}\pm P_{vr,1},\quad L_e=P^-_{vr}+Z_eP^-_{wk},
 \qquad F_e=X_e(1+T_e^z)/2 .
\]
In face order bottom, right, top, left, use \(M_{\mu l}=1-2\delta_{\mu l}\). At v write \(e^-_\nu,e^+_\nu\) for the incoming and outgoing edges along \(\nu\). With \(N=L^2\), set
\[
\begin{split}
 H_f&=(2+4\sqrt5)N-\sum_e T_e^z-
  \sum_{p,\mu}\left(A^x_{\mu p}+ A^z_{\mu p}\sum_l M_{\mu l} Z_{e_l(p)}\right),\\
 V&=-\sum_e T_e^x L_e,\qquad U=-\sum_{v,\nu=x,y}F_{e^-_\nu}F_{e^+_\nu},\\
 W&=-\sum_{e}P^+_{vr}P^+_{wk}-\sum_{v,r}P_{vr,0}P_{vr,1}+2\sum_{v,a}Q_{va},\\
 H_{\rm phys}&=D H_f+t V+j(W+U).
\end{split}\tag{1}
\]
The scalar in \(H_f\) fixes the energy origin. The two rows of U have coefficient \(-j\) in place of the old \(-t\). After expanding the sheet sums there are **38 pair rows and eight single-ion rows**. The four magnitudes are \(D,t,j,2j\). The matching \(j=t^2/D\) is a calibration. It permits rational settings throughout. The \(1/\sqrt2\) factors give the unit axes rotated by the square quarter-turn \(1,3,2,4\) [derived in A234](FLAGSHIP_PHYS.md#2-physical-algebra-and-exact-solution). There is no free irrational ratio. [Independent stencil test](results/phys3_check.log).

**Trapped-ion implementation.** A differential light shift D splits the two transmission doublets of each link. At the face ions use carrier fields D and signed state-dependent Ising forces of magnitude D against the switch levels. For t drive both transmission transitions with the same phase at the source and opposite phases at the target. Couple that force to the two sheet ions with opposite signs in their indicated compass bases. At j use equal-phase compass pairs for the symmetric channel, equal-port rung exchange and a pair of forces addressing only the lower transition F on opposite links. The sheet polarization is a \(2j\) on-site splitting. These are addressed qudit Mølmer–Sørensen or light-shift operations, e.g. [Low et al.](refs/phys_1907.08569.txt) and [Hrmo et al.](refs/phys_2206.04104.txt). They may require a sequence of matchings. The theorem concerns the Hamiltonian, with no finite-period simulation error. It assumes four coherent levels on one physical ion, and gives no simultaneous analog isolation or noise threshold. A conjugated pulse realizing a many-ion string would still count at its full support.

An implementation detail matters for these magnitudes. A closed motional loop on one addressed pair generates a phase proportional to \((A+B)^2\). For the selective transition \(F^2=(1+T^z)/2\) the one-ion part would shift the doublet gap. Two opposite geometric phases with relative force signs reversed give \((A+B)^2-(A-B)^2=4AB\) exactly since the single-ion axes commute across sites. This also isolates the ordinary pairs. Close the mode after each addressed pair, or shape independent pulses to cancel every interpair phase. A common force mode on a matching alone would introduce additional pairs, as [REF5 noted for A237](../REF5/REFEREE_A237.md). The echo is a realization of each prescribed pair exponential and does not justify treating the full noncommuting sum as exact at finite pulse period.

### Exact symmetries and the comparison

For an even word of signs \(\rho\) on the four links of a face, \(M\,{\rm diag}(\rho)M^t/4\) is a signed permutation. It acts on the four spins by permutation and X flips, with no phase in their Z basis. Denote this unitary by \(R_p(\rho)\). The rows of M and their negatives are precisely the eight odd sign words. This proves the assertion and the representation law. Write \(S_v\) for the full interchange of the two quartet ions. For a corner v of p, \(\rho(v,p)\) negates the two incident sides. Put
\[
 G_v=S_v\prod_{e\ni v}X_e\prod_{e\ {\rm out\ of}\ v}T_e^z
            \prod_{p\ni v}R_p(\rho(v,p)),\quad
 B_v=S_vG_v,\qquad n_G=\sum_v (1-G_v)/2.                            \tag{2}
\]
All \(G_v\) commute and square to one. At the source \(L_e\) changes sign along with \(T_e^x\), at the target the two changes inside \(Z_eP^-_{wk}\) cancel. F is invariant. The face sums are covariant by the signed permutation identity. Hence every group of terms in (1) commutes with every \(G_v\). The \(S_v\) also commute with every \(G_w\). The [dressed loops (6a)](FLAGSHIP_PHYS2.md#43-an-exact-family-of-loop-observables-in-the-physical-magnet) survive term by term.

At fixed \(Z=z\), even faces have four fields of magnitude 2, odd faces one of magnitude 4 and three zeros. With the constant shown, \(H_f\ge0\). The odd-face cost is \(4\sqrt5-\sqrt{17}-3>1\), and all spin excitation costs are at least 2. Its kernel P consists of flat z, all \(T^z=1\), and the unique positive ground spinors at every face, with arbitrary sheet states. Controlled single-spin rotations on the faces identify these spinors with common \(+X\) states, preserving Z. The angles can be chosen odd in the local field, hence equivariantly under (2). This finite-depth change of basis gives commuting pins and diagonal positive costs. In P, \(B_v\) simply flips the four links.

Define the transported spin operator for all switch assignments by
\[
 K=\mathcal L(Z)=2\sum_{v,a}Q_{va}-2\sum_{e,a}P_{vr,a}P_{wk,a\oplus(1-Z_e)/2}.
\]
The last notation means spectral control on Z. For \(0\le s\le1\) use the proof path
\[
 H(s)/D=H_f+s\lambda V+\lambda^2\{s^2(W+U)+(1-s^2)(K-\kappa\sum_vG_v)\}. \tag{3}
\]
The start is [A252 (10)](FLAGSHIP_PHYS2.md#6-the-comparison-hamiltonian-and-its-full-gap) up to the scalar and with the present j. The endpoint alone is the physical proposal. It is important that \(U\) occurs at \(s^2\lambda^2\). A252 (14) has \(s\lambda U\) and fixes \(\lambda=1/4\).

## 2. Exact calculation on the returning clusters

The explicit Gauss term commutes with everything in (3) and can be carried unchanged. Use \(W_s=s^2 W+(1-s^2)K\). In P the order-one and order-three coefficients vanish. A transmission must restore each \(T^z\). A single occurrence of U leaves odd faces. The second coefficient apart from Gauss is
\[
 W_s-\frac{s^2}{2}\sum_e L_e^2=K-4s^2 N.
\]
Indeed a single excited doublet costs 2. The two rung products from \(-L_e^2/2\) cancel W's local rungs and the remaining two channels give straight or exchanged bonds. This keeps both signs of a *single* edge.

For the fourth coefficient define the Z-diagonal operator
\[
\begin{split}
 A_s={}&-\frac{s^2}{8}\sum_e[L_e,[L_e,W_s]]+\frac{s^4}{8}\sum_e L_e^4\\
 &+\frac{s^4}{16}\sum_{\{e,f\}}\big\{
  2(L_e^2L_f^2+L_f^2L_e^2)
 -(L_eL_f)^2-(L_fL_e)^2-L_e L_f^2 L_e-L_f L_e^2 L_f\big\}.
\end{split}\tag{4}
\]
Distinct unordered pairs suffice. The brace vanishes on commuting inputs. The first sum needs only W or K terms meeting e. Each grouped local term is invariant under (2), since each \(L_e\) acquires only a sign.

**Derivation.** Use \(R=(1-P)H_f^{-1}(1-P)\) on the complement. In symmetric normalization the four-transmission word is \(-s^4PVRVRVRVP\). The other terms are \(s^2 PVR W_s RVP\) and
\(-\tfrac12\{s^2PVR^2VP,W_s-s^2PVRVP\}\) on P. These follow by expanding the complement resolvent and putting half the first energy derivative on each side. Equivalently eliminate each nonzero energy difference by commutator rotations in increasing degree. The first generator has no internal block, and the internal change of basis relative to symmetric normalization has no skew term through degree two. Indeed the second generator has zero P block and the square of the first is Hermitian. This matters because the second coefficient is nonscalar. On two distinct links the irreducible word uses denominators \(2,4,2\) and has either alternating or nested order. A single link has only the normalization contribution \(L_e^4/8\). This gives (4). No mixed word with one U can restore flatness. [Independent free-algebra rotations](scripts/phys3_words.py) retain noncommuting letters for up to three links and an arbitrary direct summand. The tests include the signs of both nested and alternating words.

**Electric part.** Two opposite-link flips at v change the four surrounding face signs. At the next move only that pair or the perpendicular pair at v restores them. Each intermediate contains **all sixteen face spins**. The answer is the same finite resolvent as [A252 (8)](FLAGSHIP_PHYS2.md#52-the-electric-matrix-element-on-four-faces) at the new order. For a standalone formula put
\[
 a=(1+9/\sqrt{85})/2,\quad d=(1+1/\sqrt5)/2,\quad
 f_r(x)=(d+(1-d)x)^{3-2r}(d-(1-d)x)^{2r}.
\]
Then for a return \(r=0\) or a turn \(r=1\) in a specified order,
\[
 b_r=\sum_{h=0}^4\sum_{k=0}^{12}
 \frac{\binom4h a^{4-h}(1-a)^h [x^k]f_r(x)^4}
 {16\sqrt5-(4-2h)\sqrt{17}-12+2k},\qquad
 1/1000<\kappa=2b_1<1/900 .                                       \tag{5}
\]
On each face the unique strong row goes from magnitude 2 to 4 and back without reversing. Of the three zero-field rows two have reversed final fields on a turn. Their overlaps with the negative X eigenstate acquire minus signs. These are the two polynomials above. The [independent solve](results/phys3_words.log) multiplies the intermediate field sum by \(\sqrt5\). Each individual summand then squares to 85 or 5. Averages of products on h strong and k weak slots close in \(5\cdot13\) coordinates. Solving the rational resolvent and contracting the final spinors gives the same coefficients without using the partial fractions.

Consequently the effective operator in units D, up to degree four including scalars, is
\[
 \lambda^2\left[K-4s^2N-(1-s^2)\kappa\sum_vG_v\right]
 +\lambda^4\left[A_s-2s^4 b_0 N-s^4\kappa\sum_v B_v\right].          \tag{6}
\]
There is a serious distinction between \(B_v\) and \(G_v\) here. Even at \(s=1\) the bare star in (6) sends a generic physical vacuum into excited sign sectors as well. The next sections explain why its leading charge coefficient is nevertheless enough.

## 3. The comparison with all gauge charges retained

Use energy units j for the slow problem. We need estimates **before** enforcing the exchange charge. Let
\[
 H_* = H_f+K,\qquad C_0=b+N_>+N_f,\qquad C_+=C_0+n_G .               \tag{7}
\]
Here \(N_f\) counts wrong T doublets, odd switch faces and excited A spins, counting an odd face once in addition to its spin excitations. In particular \(H_f\ge N_f\). The definitions of b and \(N_>\) are as follows.

At fixed Z, use six Majoranas at each **lifted** vertex, with \(i b_1 b_2 b_3 b_4 c d=1\), \(Q=icd\), and \(P_r=i b_r v_r^t(c,d)^t\). The matter lines are \(e_1,e_2,(e_1-e_2)/\sqrt2,(e_1+e_2)/\sqrt2\). Dimerizing the b's along the chosen links gives signs \(u=i b_{vr} b_{wk}\) with the routed endpoints. Combine the two signs and the permutation on each edge into a real signed permutation O. Then b in (7) counts **base faces with nonidentity signed holonomy**, including permutation curvature. In a fixed representative let A be the skew hopping matrix with onsite block \(I\otimes E\), forward blocks \(O\otimes v_r v_k^t\) and negatives of transposes on reverse steps, \(E_{12}=-E_{21}=1\). The energy on K is \(-2\mathcal F\) plus \(4\epsilon\) per occupied mode of \(iA\) at energy \(\epsilon>0\), with \(\mathcal F=\mathrm{Tr}|iA|/2\). Define \(N_>\) to count just the occupations at \(\epsilon\ge1/4\). Pair zero modes arbitrarily outside the tests. The number operator is spectral, independent of bases. All counts are covariant under sign gauges and interchange, and descend through the physical projection. They commute among themselves, with \(H_*\) and with the local charges. The tests make no assumption of a positive fermion gap in a curved background.

We use the following proved estimates from [A252 §§6.1–6.2](FLAGSHIP_PHYS2.md#61-reflection-for-two-colour-signed-transport). The rescaling of \(H_f\) causes no change since it commutes with K.
* \(\|A\|\le3\) and \(\mathcal F\le\mathcal F_* -2^{-26}b\), where the maximum is over flat signed fields. The proof normalizes both normal transports at a reflection cut. For a bad square the two remaining tangential matrices differ by Frobenius norm at least 2. Their compression to a normal matter line has factor \(1/2\). The graph determinant inequality for the two resolvents, integrated over frequencies above 64, then gains more than \(2^{-26}\) per bad seam square. Reflection copies all other defects in the mean. This version works even when the permutation field branches. The larger flat-switch estimate is unnecessary.
* On flat signed fields
\[
 \epsilon(k)^2=1+2(1+\cos k_x)(1+\cos k_y)\in[1,9].
\]
Any noncontractible lifted period has sup norm at least L. The power expansion around 5 has identical means for degrees below L, bounding the total vacuum spread by \(w_L=24L^2(4/5)^L\) in these units.
* On a connected lift the product of the parton conditions requires even matter parity. Each unsigned shift has an even number of cycles and each directional sign holonomy occurs an even number of times. Only the trivial sign twist contains the single mass crossing at \((\pi,\pi)\) from the positive atomic limit. The other three vacua survive. For nontrivial permutation handles the connected cover includes the sheared torus. Its deck interchange fixes each passing vacuum. In the signed-shift basis the momenta come in nonreal conjugate pairs, the two dimer rotations can be continued to the identity within their real planes, and the matter mass can be continued to the atomic limit without a crossing in these characters. The exterior lift of a site permutation reduces to ordinary swap after the local even-parity projections. For trivial permutation handles there are two ordinary components and nine ordered choices.

Consequently with \(E_*=-2\mathcal F_*\), \(a_*=2^{-25}\), and \(\Pi_0,\Pi_+\) the kernel projections of \(C_0,C_+\),
\[
 H_*-E_*\ge a_* C_0,\qquad
 0\le (H_*-E_*)\Pi_0\le w_L\Pi_0 .                                  \tag{8}
\]
Both comparison counts are at least one on their kernel complements. The first kernel includes a separate copy for every flat switch string. Its dimension is \(18\cdot 2^{N-1}\). The second averages each gradient orbit, including the simultaneous swap in its stabilizer. Its dimension is \(6+3+3+3=15\). In particular the all-positive sector has a gap of order one in j units even before a Gauss energy is applied. There is no local-indistinguishability claim for **arbitrary** probes of the first kernel.

**The matrix element which supplies the Gauss term.** Fix a straight-switch product of two identical passing physical vacua \(\Omega\) and put
\[
 c_L=\langle S_v\rangle_\Omega=\mathrm{tr}(\rho_v^2)\ge 1/4,          \tag{9}
\]
where \(\rho_v\) is the reduced state of a single quartet. Translation preserves this vacuum line on each sheet. The equality is the trace identity for ordinary interchange, and the inequality follows from the four levels. In the next section we prove, in operator norm,
\[
 \Pi_0 B_v\Pi_0=c_L G_v\Pi_0+O(L^{-\infty}).
\]
At fixed L this is an estimate, not an exact replacement. It follows from \(B_v=S_vG_v\) since \(S_v\) is a gauge-invariant, switch-diagonal probe. For example a swap in a disconnected sector with unequal sign twists need not have exactly the same expectation as (9). An extensive sum of vacuum expectations alone would give no control over transitions into the excited sectors.

## 4. Two disk estimates for a gauged chiral vacuum

This section adapts [Thread C, C188 §§9.1–9.4](../C/FLAGSHIP_PHYS2.md#9-c188-stability-with-mobile-flux-errors). The two changes are to treat signed covers with a local gauge average, and to keep **two different error bounds**. Only the smaller errors may cost a constant times the number of negative exchange charges.

Measure radii in base cells. A source of strength u has norm \(\le C u\) and approximants supported in radius r with errors \(\le C_m u(1+r)^{-m}\) for each fixed m used below. Take one or a bounded number of Hermitian sources \(Y_x\) per centre x. The estimates also hold with arbitrary higher fixed powers in the global tail.

| Inputs for each source | Cost operator C |
|---|---|
| commutes with \(\Pi_0\), all \(G_v\), and all \(Z_e\) | \(C_0\) |
| commutes with \(\Pi_+\) | \(C_+\) |

With \(y_x=\langle Y_x\rangle_\Omega\) in the first row, or expectation in one fixed positive-charge vacuum in the second,
\[
 \sum_x(Y_x-y_x)=D_1+D_2,\quad
 \pm D_1\le C' u C,\qquad \|D_2\|\le C' u L^{-20}.                    \tag{10}
\]
In the first row one can also multiply each centred term by any one \(G_{v(x)}\). The same form bound holds. The multiplied source need no longer be diagonal. We supply details because treating the perturbation as small compared with a *fixed* total gap would lose precisely this statement.

### 4.1 Nested tests with a bounded sum of failures

In each signed representative choose \(g\) smooth of Gevrey order two on \([-3,3]\), zero below \(1/4\), one above \(1/2\), \(0\le g\le1\), and put \(J=g(iA)\). A normalized integral of a rescaled \(\exp[-1/(x(1-x))]\) bump gives such a step. Its Chebyshev polynomials of degree l approximate it to \(C e^{-c\sqrt l}\), by integration by parts on \(g(3\cos\theta)\) with derivative bounds \(C^{k+1}(k!)^2\) and \(k\) proportional to \(\sqrt l\). These follow for the bump by Cauchy estimates in a disk of radius a small fraction of the distance to the nearer endpoint. By propagation, entries of J decay as \(C e^{-c\sqrt{\rm dist}}\). Columns at distance r from a change of background differ in norm by at most \(C e^{-c\sqrt r}\). Here and below use the two local sheet names on a straightened disk. The bounds refer to operator or column norms in the whole base coordinate space. On flat fields J is the positive spectral projection.

For each x and dyadic \(1\le r\le L/c_1\), with \(c_1\) a sufficiently large absolute constant, build a nested subspace of the counted positive modes. Start with zero. Given the previous subspace projection P', add the left singular space at singular values \(\ge r^{-100}\) of
\((1-P')J I_{B(x,2r)}\), using coordinate insertion on both lifts. Call the resulting projection \(p_{x,r}\). Use entire spaces at a tie. These definitions are covariant under every local signed frame. Then
\[
 \|(1-p_{x,r})J I_{B(x,2r)}\|\le r^{-100},\quad
 \sum_x p_{x,r}\le C(1+r)^2\mathbf 1_{[1/4,\infty)}(iA).            \tag{11}
\]
For the second bound every unit vector in the new subspace is \(Jv\) for v supported on \(B(x,2r)\) with norm at most \(\exp(C\log^2(2+r))\). The added part has the form \((1-P')Jv_0\) with \(\|v_0\|\le r^{100}\). Represent the older part and the subtracted projection by the preceding bound. The norm loss per dyadic step is at most \(1+2r^{100}\) starting with bound one. Thus every such unit vector has component at j outside \(B(x,4r)\) bounded by \(Ce^{-c'\sqrt{\mathrm{dist}(x,j)}}\), absorbing the logarithmic loss. For a test vector in the high space, its projection norm is bounded by its norm in that ball plus convolution of its absolute entries with this summable tail. Square and sum over x. This proves (11) without an assumption of localized orthogonal band orbitals.

Let \(P^0_{x,r}\) require zero failed fast pins, trivial signed plaquettes in \(B(x,10r)\), and no occupation of \(p_{x,r}\). Include all internal spins of each tested face. Let \(P^+_{x,r}\) impose also \(G_v=1\) there. The tests commute with every \(G_v\) by covariance, and are nested in decreasing order. The sharp mode tests need not be local operators. They are even and well defined on the physical space. Second quantization of (11) bounds the sum of the failures of the empty-mode tests, since each failure costs at least one occupation in that subspace. With bounded overlap of all other tests,
\[
 \sum_x(1-P^i_{x,r})\le C(1+r)^2 C_i,\qquad i=0,+.                  \tag{12}
\]

### 4.2 Local matrix elements, including off-diagonal switch operators

For an operator O of norm at most one in \(B(x,r/2)\), with switch diagonality and gauge invariance required only for row 0, the estimate is
\[
 \|P^i_{x,r}(O-\langle O\rangle_i)P^i_{x,r}\|\le C r^{-90}.          \tag{13}
\]
Expectations have the same reference choices as (10). Here are details of the reduction to a disk of ordinary fermions. All enlargements by a fixed collar fit within radius r for large r. Small r is covered by a constant.

1. Undo the controlled face rotations and compress the affected pin factors to their fixed products. This is contractive. On these factors the signs in the face transformations carry the positive states exactly, with no phase. In row 0 the operator is diagonal in the switch labels. Use the vertex symmetry to straighten the disk, leaving the same spin operator in every local frame after the corresponding relabeling. The exterior and the electric wavefunction may be arbitrary.
2. In row + the operator can change switches. Fix the exterior link values outside a box strictly containing its support. In the tested flat patch two matching exteriors can differ only by a gradient with potential zero on the exterior. This follows by integration in the box and fixing the constant on the connected collar. Localize that potential to the interior vertices, taking the boundary strictly outside the probe. The corresponding frame changes act freely on these links. With \(G_v=1\) on the interior, a normalized vector there has the isometric form
\[
   2^{-|I|/2}\sum_{f:I\to\mathbb F_2}|z_0+\partial f\rangle
          \prod_{v\in I} S_v^{f_v}\,|\psi\rangle ,
\]
in bit notation and with the pins suppressed. One may use a whole slightly larger box and fix the links not incident to its interior I. Conjugate O by this isometry on both sides. Choose the representative straight throughout the support by also choosing boundary frames. For differing boundary conventions, use the same straight frame on the support and its collar. More explicitly, one may first average O under all \(G_v\) meeting it, since those charges are fixed. This is contractive, preserves its compression, and enlarges support by a bounded collar. In this average O is covariant even under changes of the chosen boundary convention. The resulting matter operator has norm at most one. It is independent of exterior links because the local expression uses only the representative inside the support, with a uniform sum over interior potentials. Differences of potentials away from the support are fixed to zero in a matrix element. No sum of absolute values of Pauli coefficients is used.
3. With the switches straight, work in the six-Majorana representation of each quartet. A physical spin operator lifts to the even onsite algebras, with norm-preserving extension on the two parity blocks, for example by the same Clifford generators on both. On the tested sign-flat patch a matrix element of a local even word between different dimer labels vanishes unless their difference is a sign gradient trivial on the exterior, on **each** lift. This uses the two disks, even if outside they belong to the same sheet component. Undo the gradient by local parton constraints. Equivalently, fix exterior signs and use the isometry averaging the independent interior sign gauges, exactly as in step 2, with the commuting onsite parities \(i b_1 b_2 b_3 b_4 c d\) in place of swaps. The average is free because of the exterior collar. At fixed signs the b dimers have one state per bond. A surviving word, after the correction, uses either both ends of each affected dimer or neither. Its contraction leaves an even CAR operator on the two straight patches, with any sign depending only on the local labels, now straight. Constraints with support on the exterior can be left unimposed when taking its norm. In particular the operator on unrestricted patch fermions has norm at most one, by the isometry with open exterior and dimer compression. This reasoning works for the entire operator by linearity and contractivity. Local even words have no dependence on the ordering of exterior fermions. All steps intertwine the covariant mode tests. Thus expectations reduce to the same local CAR probe in each straight patch with arbitrary exterior spectators. Global identifications of the labels or constraints can only restrict the vectors tested.

For precision, the norm argument common to steps 2 and 3 can be written without choosing a phase convention for changing dimer states. Denote a fixed-label projection by \(E_z\) and the interior gauge action by \(U_f\). Its orbit isometry is \(V_z=2^{-|I|/2}\sum_f U_f E_z\), with a doubled interior in step 3. Orthogonality gives \(V_z^\dagger V_z=E_z\). For a probe commuting with these gauges,
\[
 V_z^\dagger O V_z=\sum_h E_z O U_h E_z,\qquad
 \|V_z^\dagger O V_z\|\le\|O\|.
\]
Only h with gradient on the links touched by O can contribute. Its potential vanishes outside the filled support box by the collar condition. In the sign case each \(OU_h\) acts entirely in that enlarged patch. Within \(E_z\) its dimer contraction is local, even if the tested cover is connected outside the patch. If \(P_{\rm test}\) is a covariant test diagonal in the labels, then \(P_{\rm test}V_z=V_z P_{\rm test} E_z\). For the first reduction use the charge constraints to form the isometry and take the remaining pin, curvature and mode tests for \(P_{\rm test}\). Boundary constraints can be relaxed for this upper estimate. Thus fixing an exterior does not turn the nonlocal mode condition into an unverified local assumption.

### 4.3 Uniformity on the CAR unit ball

Choose a straight flat two-sheet representative with passing twists placed away from the disk, in the same base coordinates. Write \(P_*\) for its positive one-body projection. With Majorana column c normalized by \(\{c_i,c_j\}=2\delta_{ij}\), use \(a_c(v)=v^\dagger c/\sqrt2\). For every vector \(\psi\) passing the disk tests, after the preceding reductions in any fixed representative,
\[
 \|a_c(P_* e_j)\psi\|\le C(r^{-100}+e^{-c'\sqrt r})\|\psi\|,
       \qquad j\in B(x,2r).
\]
Indeed \(J e_j\) is within the column error of \(P_*e_j\), and the component in \(p_{x,r}\) annihilates \(\psi\). This remains true for entangled exterior spectators.

To compare arbitrary bounded operators introduce a second anticommuting column d in the flat Gaussian vacuum. Set \(D_B=I_B I_B^*\), \(B=B(x,2r)\) and
\[
 R=P_*D_BP_*+\overline{P_*}D_B\overline{P_*},\qquad
 \mathcal J=\tfrac12 c^t R d
 =\sum_{j\in B}(a_c(P_*e_j)^\dagger a_d(P_*e_j)-
                a_d(P_*e_j)^\dagger a_c(P_*e_j)).
\]
The real symmetric contraction R differs from identity on each inner coordinate by \(O(e^{-c'\sqrt r})\) in column norm, since \(P_*+\overline{P_*}=1\). The norm of \(\mathcal J\) on the supplied joint vector is \(O(r^2(r^{-100}+e^{-c'\sqrt r}))\). Hence its rotation by \(\pi/2\) displaces that vector by at most \(\pi/2\) times the same bound. The rotation exchanges the inner Majoranas to the column accuracy above, by the cosine and sine of \(\pi R/2\). To correct all the columns simultaneously, for orthonormal frame matrices U,V use the orthogonal polar factor of \(VU^t+(1-VV^t)(1-UU^t)\). It sends U to V and is the identity off their joint span. Its distance from identity in norm is \(O(r e^{-c'\sqrt r})\) by the column bound. Its skew logarithm has trace norm at most rank times a constant times this error, hence \(O(r^3 e^{-c'\sqrt r})\). The quadratic Fock lift implements the correction with that order of norm error, uniformly for the unit ball. The overall sign of exchanged Majoranas is immaterial for even operators. Thus the probe expectation agrees with that of the auxiliary copy to (13), first for self-adjoint probes, then by taking Hermitian parts. The chosen physical vacuum has the same estimate. This second comparison includes the positive-charge isometry when needed.

For an exact vacuum take a disk of fixed small fractional radius of L. The input is already empty in all its positive modes, so only the column errors occur. This proves superpolynomial scalar compression on the indicated kernels, including off-diagonal matrix elements by polarization. It proves the use of (9) on every cover.

### 4.4 Form estimate

After scalar subtraction, commutation with \(\Pi_i\) promotes the preceding compression to \(\|Y_x\Pi_i\|\le C u L^{-30}\) by truncating at a small fraction of L. Truncations in row 0 can retain Z diagonality by dephasing and gauge invariance by the group average, losing only a fixed collar. Apply (13) to the squared norm operator of a radius-\(r/2\) truncation, whose vacuum expectation is \(O(u^2r^{-60})\). Thus \(\|Y_x P^i_{x,r}\|\le C u r^{-30}\). Telescope the operators \((1-P^i_{x,r})Y_x(1-P^i_{x,r})\) at successive dyadic radii. Each increment kills the larger-radius test space on both sides and has norm \(O(u r^{-30})\). The first term costs \(O(u)\). Sum with (12). The residual at the last radius costs \(O(u L^{-28})\) in total norm. This proves (10). Multiplying by a charge generator in row 0 preserves the bound because it commutes with the tests and the source. Larger powers follow by increasing the singular cutoff exponent and the truncation powers together.

## 5. Uniform reduction of the physical errors

We give details of the change of scales. They follow the local Schrieffer–Wolff method of [Bravyi–DiVincenzo–Loss §4](https://arxiv.org/abs/1105.0675) and the separation of fast terms in [Thread D §5](../D/FLAGSHIP_PHYS.md#5-uniform-stability-at-small-fixed-ratio) and [C188 §5](../C/FLAGSHIP_PHYS2.md#5-why-the-cubic-phase-survives-the-microscopic-errors). Here the fast terms overlap, their local energy differences need not be integers, the slow matter is chiral, and the smallest charged gap goes to zero **in the slow units**. The proof below addresses these distinctions. A commuting-projector stability theorem by itself does not apply.

Use the connected interaction norm
\(\|A\|_\mu=\sup_x\sum_{Y\ni x}e^{\mu|Y|}\|A_Y\|\)
with sets enlarged to connected sets on the base. Omit scalar multiples of identity from this convention. We will use a local unitary change of basis commuting with every \(G_v\) to put (3), in units j and up to scalars, in the form
\[
 \lambda^{-2}(H_f+D_f)+K-\kappa(1-s^2)\sum G_v
   +\lambda^2(A_s-\kappa s^4\sum S_vG_v)+T+E,                        \tag{14a}
\]
where, uniformly in s and L for sufficiently small \(\lambda\),
\[
\begin{split}
 [H_f,D_f]&=[H_f,T]=0,\qquad \pm D_f\le C\lambda H_f,\\
 \|D_f\|_\mu&=O(\lambda),\qquad \|T\|_\mu=O(\lambda^3),\qquad
 \|E\|_\mu=O(\lambda^{118}).                                        \tag{14b}
\end{split}
\]
All terms displayed commute with the charges. In particular the extension of \(B_v\) out of P used here is the full \(S_vG_v\) in (2).

Here is a proof of the normal form.

1. Work initially in D units. Conjugating a local coefficient X by the commuting \(H_f\) uses only the finitely many overlapping summands. Decompose into frequencies \([H_f,X_\omega]=\omega X_\omega\) using their joint spectral projections. At Taylor degree n remove the nonzero frequencies of its Hermitian coefficient by conjugating with \(\exp(\lambda^n\sum_{\omega\ne0}X_\omega/\omega)\). The exponent is anti-Hermitian. Every fixed degree has finite range, finitely many local input patterns and finitely many possible gaps. Exact resonances stay in the commuting part. The smallest *nonzero* local denominator at any fixed finite collection of degrees is positive independently of volume. No full-spectrum nonresonance or infinite-order expansion is invoked. Since \(H_f\) and the coefficients commute with every \(G_v\), so do the frequency maps applied to them. If necessary average local summands over the gauge group. Only a bounded collar is added because the vertex actions commute.
2. Each step is analytic at small ratio in a slightly weaker exponential norm. For \(0<\mu'<\mu\), summing intersections gives
\(\|[A,B]\|_{\mu'}\le4\|A\|_\mu\|B\|_\mu/(\mu-\mu')\).
Splitting the loss equally among n commutators, the factor \(n^n\) is absorbed by \(n!\) and an exponential constant. A fixed finite number of steps therefore gives uniform Taylor remainders. Through degree four, subtract (6) extended as in (14a), including its scalars. The differences commute with \(H_f\) and kill its kernel locally. To see locality of the cancellation, tag the original local summands by formal variables and collect connected words for each monomial before the substitution of the physical strengths. The transmission contributions agree with the uncombined \(W_s-\frac{s^2}{2}\sum L_e^2\) and (4), and each returning electric word with its own ordered coefficient in (5). One can group the two orders on the same support. Nonreturning words have zero compression. On a fixed enlarged box with no failed pins, each flat switch patch extends to a global flat one, by extending its vertex potential. The matter is arbitrary. An operator commuting with \(H_f\) commutes with the sum of its overlapping fast energies, since all other summands are disjoint. Include a collar containing those terms. Thus it cannot create a failed local pin from locally zero energy. Equivalently in the rotated basis one may compare local matrix elements between fixed labels with arbitrary flat extensions agreeing outside the word support. This proves the two-sided annihilation. The norm of each difference times the sum of the failed pins on the enlarged box is a form bound. Bounded overlap and \(H_f\ge N_f\) give the stated estimate on \(D_f\), the sum of these degree-one through degree-four errors in D units.
3. Continue eliminating nonzero frequencies of the *Taylor polynomials* through degree 119. Keep all their resonant terms of degree five and up in T after division by \(\lambda^2\). This gives (14b). The large finite exponent only pays for propagation in a later error estimate. There is no additional Hamiltonian scale, gadget stage or selection of any effective amplitude past **K = 4**. The estimates use the existence of finitely many denominators, with no claim of a useful value for the resulting smallness constant.

## 6. Gap along (3)

Fix s. All constants below are uniform in it. We use spectral flow **only for the large gap inside the all-positive charge sector**. The generator acts on the full lattice and the energy comparison on all other sectors is a form estimate. Projecting the Hamiltonian spatially onto a fixed charge sector before using a locality bound would require a separate justification.

### 6.1 Filter and locality

For a linear interpolation \(H_\tau\) with velocity V, assume a separation \(\ge a_*/2\) above the first 15 states **in that sector**. Take a smooth real even h, equal to one near zero, supported strictly in \((-a_*/2,a_*/2)\). Write
\[
 \mathcal F_\tau=h(\mathrm{ad}_{H_\tau}),\qquad
 \mathcal Q_\tau=\frac{1-h(\mathrm{ad}_{H_\tau})}{i\,\mathrm{ad}_{H_\tau}},
 \qquad U_\tau'=-i\mathcal Q_\tau(V)U_\tau,\quad U_0=1 .
\]
Use zero at zero for the quotient. The kernels in time have all absolute moments, using the antiderivative of the delta minus the first kernel for the quotient. The linear paths and their local velocities are gauge invariant. Hence this unitary commutes with the charges. Entrywise in energy,
\[
  (U_\tau^\dagger H_\tau U_\tau)'=U_\tau^\dagger\mathcal F_\tau(V)U_\tau.
                                                                        \tag{15}
\]
The unitary transports the positive-sector band, and for **each** gauge-invariant velocity source its filtered and pulled-back operator commutes with the initial band projection. Between different charges the matrix elements vanish exactly. Between this band and its complement *of the same charge* they vanish by support of h. This argument needs no small global bandwidth relative to the charge gap. See [Bachmann–Michalakis–Nachtergaele–Sims](refs/r3_1102.0842.txt) and [Nachtergaele–Sims–Young](refs/phys2_1705.08553.txt) for the spectral flow and locality framework.

For clarity the estimates used with (15) are given here. The base has bounded degree, quadratic ball volume and fixed on-cell dimension. If the exponential strength of H is at most \(M\ge1\) and the velocity strength is u, group the latter into exponentially decaying sources about individual cells. Filtered sources of either kind have radius-r approximants with error
\[
 C_m u(1+M)^m (1+r)^{-m}.                                             \tag{16}
\]
First truncate the input at \(r/4\). Up to \(|t|\le r/(cM)\), use the exponential Lieb–Robinson bound and conditional expectation on the ball, taking c sufficiently large. Beyond this time use the kernel moment. The exponential bound follows here from the commutator iteration, with the weighted interaction sum finite even after inserting a factor \(|Y|\) at a smaller exponent. The estimate is on the full tensor product. Use \(m=48\) for the small-parameter estimates. Telescoping the flow generator into shells gives a two-point interaction sum bounded by \(C u(1+M)^{48}(1+d)^{-44}\) for site distance d. Indeed the radius is at least \(d/2\) and there are \(O((1+r)^2)\) centres per radius. This weight is summable and convolution bounded by a constant times itself, by splitting at half the distance. For \(u(1+M)^{48}\le1\) the commutator series preserves the power for flow time one with bounded constant. Summing outside a ball costs two powers and truncating an input costs at most another two in support size. Conjugation by the flow and by an earlier flow therefore gives the power 30 used in (10), with size \(O(u(1+M)^{48})\). At each *fixed* ratio larger powers are available with ratio-dependent constants. These bounds suffice also for superpolynomial bandwidth.

### 6.2 A slow path and the charge energy

Temporarily use \(H_f\) in place of \(\lambda^{-2}(H_f+D_f)\) and omit E. Increase \(\tau\) from zero to one in
\[
 H_\tau^I=H_*-\kappa(1-s^2)\sum G_v+
     \tau\{\lambda^2(A_s-\kappa s^4\sum S_vG_v)+T\}.                \tag{17}
\]
The initial all-positive band is \(\Pi_+\), with separation at least \(a_*-w_L\) in that sector. All of (17), including the flow generator, commutes with \(H_f\).

The part of (15) linear in \(\lambda^2\), **per source**, is
\[
 \lambda^2\left[\mathcal F_*(A_s)-\kappa s^4
         \sum_v \mathcal F_*(S_v)G_v\right],\qquad
 \mathcal F_*=h(\mathrm{ad}_{H_*}).                                \tag{18}
\]
Indeed the initial Gauss energy commutes with the probes, and each \(G_v\) factors out of the filter. Here \(\mathcal F_*(A_s)\) is applied termwise. These filtered operators *before multiplication by G* are switch-diagonal, gauge invariant and commute with \(\Pi_0\) by (8). The exponentially narrow band has \(h=1\) throughout its internal differences for large L. The expectation for each swap in (18) is exactly \(c_L\).

To bound the error in (18), the T sources have size \(O(\lambda^3)\). With M bounded, changing the dynamics in a filter from \(\tau=0\) to \(\tau\) changes a fixed norm-one local input by \(O(\lambda^2)\) in norm after filtering. In the Duhamel integral the commutator sum is bounded by \(C\lambda^2(1+|t|)^p\) for a fixed p, using the trivial norm inside the linear light cone and exponential decay outside. All time moments are finite. Conjugating by \(U_\tau\) also changes this filtered input by \(O(\lambda^2)\) from the summable shell commutator bound. Radius tails for the difference are bounded by the separate estimates at any fixed power. Taking the geometric mean with the norm estimate gives strength \(O(\lambda)\) with radius power 30 or higher. Including the prefactor \(\lambda^2\) yields \(O(\lambda^3)\). This difference commutes with \(\Pi_+\) since both terms do. All these estimates are uniform on any initial interval with the postulated neutral separation.

Apply the **first row** of (10) to (18), pulling out the charge factors only after centring. Apply the **second row** to the difference and T. After integration and scalar shifts, in the initial frame the lower bound is
\[
 \begin{split}
 U_\tau^\dagger H_\tau^I U_\tau-\mathrm{scalar}
 \ \ge\ &(a_*-C\lambda^2-C\lambda^3) C_0\\
 &+\left[2\kappa(1-s^2)+2\tau\kappa s^4 c_L\lambda^2-C\lambda^3\right] n_G
        -O(\lambda^2 L^{-20}).
 \end{split}\tag{19}
\]
The scalar includes \(E_*\), the aligned energies and vacuum contributions. The upper bound on \(\Pi_+\) after this subtraction is \(w_L+O(\lambda^2L^{-20})\) because form errors in (10) vanish on the kernel. All powers of L can be increased as above. In the positive sector \(n_G=0\), so min-max improves the assumed separation to more than \(a_*/2\) at small fixed ratio and large L. Continuity closes this bootstrap. During this auxiliary path we do not claim a positive cost for other charges at \(\tau=0,s=1\).

At \(\tau=1\), (9) gives the uniform bound
\[
 2\kappa(1-s^2)+2\kappa s^4 c_L\lambda^2
 \ \ge\ \kappa\lambda^2/2\qquad (0<\lambda\le1).                   \tag{20}
\]
Subtract the right side and use \((1-s^2)(2-(1+s^2)\lambda^2/2)\ge0\). In particular all \(O(\lambda^2)\) terms of (4), however large compared to \(\kappa\lambda^2\), were charged only to \(C_0\) after centring. Charging them to \(C_+\) could have destroyed (20).

### 6.3 Restoring the physical fast energies

At the end of I add
\[
   (\lambda^{-2}-1)H_f+\lambda^{-2}D_f
       \ \ge\ [\lambda^{-2}(1-C\lambda)-1]H_f\ge0.
\]
The transported band is contained in P by commutation of the first flow with \(H_f\). Thus this addition kills it on both sides, preserves (19) and has no cost in a propagation estimate. Start path II by adding \(\tau E\) to this last Hamiltonian. Use the same neutral filter, now with \(M=O(\lambda^{-2})\) and \(u=O(\lambda^{118})\). Equations (15)–(16) give strength \(O(\lambda^{22})\) after both pullbacks. The sources commute with \(\Pi_+\) in the initial frame. By row two of (10) the additional form error is at most \(C\lambda^{22}C_+\), with tail \(O(\lambda^{22} L^{-20})\). The neutral bootstrap again closes. This uses no locality property of a sharp many-body spectral cutoff.

Choose the fixed ratio small enough that the losses in the \(C_0\) coefficient are less than \(a_*/4\), the losses against \(n_G\) are less than \(\kappa\lambda^2/8\), and \(\kappa\lambda^2<a_*\). Then take L large enough to absorb the tails and \(w_L\). On the complement of \(\Pi_+\) at least one of \(C_0,n_G\) is positive. Equations (19)–(20) and the band upper bound imply the claimed separation \(>\kappa\lambda^2/8\) in j units, uniformly for **every s in (3)**. At fixed ratio the band width is superpolynomial by taking larger tail powers. Undo the exact perturbative change of basis and restore j. This completes the spectral proof without dropping higher-order terms.

The argument uses a small ratio in two places. It must absorb the neutral errors compared with \(a_*\), and the charge-sensitive errors compared with \(\kappa\lambda^2\). For the original (14) the swap in the normalized matter Hamiltonian is already of order \(\lambda^0\). The first requirement no longer follows by shrinking \(\lambda\). Neither estimate in this proof licenses substitution of the old fixed couplings.

## 7. Topological interpretation

At fixed ratio (3) and its derivative are uniformly bounded finite-range interactions. The gap above a fixed rank, superpolynomial bandwidth and polynomial volume growth give quasi-local spectral flow on the tori and the usual thermodynamic identification of the phase. In particular a local probe can be pulled back and truncated at radius \(L^{1/4}\) with superpolynomial error. Section 4 at the initial projector then gives local indistinguishability at the endpoint. Since all terms also conserve the [dressed determinant loops](FLAGSHIP_PHYS2.md#43-an-exact-family-of-loop-observables-in-the-physical-magnet), the whole band stays in the positive face sector and has exact multiplicities \(9,2,2,2\) by the two handle signs for sufficiently large L. Continuity of ranks gives this statement without a microscopic conservation law for the individual exchange handles.

The initial projector has an explicit physical interpretation. Remove the positive spinor dressing by the controlled rotations of §1. On a disk the sum in §4.2 is uniform over gradients, with the actual spin-index permutation on each patch and no additional phase. A closed temporal and spatial contraction in a prescribed flat background glues the two copies along exactly those sheet identifications. On a circuit around a branch point a single sheet changes name. One may add a positive elementary permutation-flux penalty and flatten the ancillary energies without moving the projector or closing its gap. The remaining theory is the ordinary exchange gauging of two independently projected copies. The [separated-defect estimate of A252 §6.3](FLAGSHIP_PHYS2.md#63-local-nature-of-the-reference) also applies to this start.

The two physical inputs and the algebraic check play different roles.

1. For each layer use Kitaev's parity-gauging identification for a gapped odd-index Majorana band. In the conventions of [A234 §7](FLAGSHIP_PHYS.md) the positive mass-one band has degree \(+1\). The two local constraints are independent before exchange gauging. Thus the seed is \(\mathcal I_+\boxtimes\mathcal I_+\) and the exchange acts by actual permutation.
2. Use ordinary finite gauging of an onsite permutation, including sewing on covers with defect endpoints. The invariant sum glues the literal spin copies with no extra symmetry-protected weight. In particular the construction uses the canonical choice among the two possible \(H^3(\mathbb Z_2,U(1))\) classes. For an additional distinction see the [open-line test of A252 §§7.1–7.2](FLAGSHIP_PHYS2.md#71-selecting-the-extension-on-the-lattice). In its signed-link extension a real rotation by \(\pi/4\) normalizes the eight signed permutations and exchanges the permutation character with the product of signs. The stabilized vacuum symmetry moves the exchange boson. The other extension changes the squared twists of just the odd pair among the four \(\sqrt8\) objects, which obstructs this symmetry. The test is at the identical initial projector. No preserved normalizer symmetry at the perturbed endpoint is needed.
3. For the full target take the reflection orbifold of \(4\mathbb Z\) in the [C57 splitting gauge](../C/scripts/c57_symbols.py). The [braided input](results/phys2_swap.spec.json) is unchanged. The [fresh frozen verifier output](results/phys3_verify.log) is **PROVED, NFR**. Its [independent reader](results/phys3_data.log) checks twists, dimensions, every associator block, the exchange-charge centralizer and all eleven fusion subcategories. The proper nontrivial subcategories have nontrivial Müger centre, proving primeness. The [resolution after condensing the exchange charge](FLAGSHIP_PHYS2.md#72-complete-braided-target-and-independent-reader) recovers the two positive Ising theories with the two resolutions exchanged. Writing \(z=e^{2\pi i/64}\), the four invertibles have twist 1, seven dimension-two simples have twist \(z^{2m^2}\) for \(1\le m\le7\), and two pairs of dimension \(\sqrt8\) have twists \(\pm z^4\). Thus the global dimension is \(4+28+32=64\), the rank 15 and the chiral central charge 1 modulo 8. The two positive seeds give the representative 1.

This is an R1 identification at the conventional Kitaev and finite-gauging standard. It is not an independent construction of all transportable representations of the infinite spin algebra. The pentagons and hexagons alone would not identify a microscopic phase. Finite gauging here preserves weak integrality.

## 8. A266 · Second order for a fixed drive fraction

There is a lower-order region with the same support. Keep the ions and all operations in §1. Reduce the sheet splitting from \(2j\) to j, freeing a magnitude for the electric drive \(f=\gamma t\). The four magnitudes are now **\(D,t,j,f\)**, with \(j=t^2/D\). The drive is adjusted by the integrated pair-force strength. Define \(W'=W-\sum Q_{va}\), \(K'=K-\sum Q_{va}\). Use
\[
 \begin{split}
 H'_{\rm phys}/D &= H_f+\lambda(V+\gamma U)+\lambda^2 W',\\
 H'(s)/D &= H_f+s\lambda(V+\gamma U)
       +\lambda^2\{s^2 W'+(1-s^2)(K'-\kappa\sum_v G_v)\}.
 \end{split}\tag{21}
\]
[Physical file](results/phys3_half.json) · [Mass, reflection and return checks](results/phys3_half.log).

**Theorem.** For some \(\gamma_0>0\), at any fixed \(0<\lambda\le\gamma<\gamma_0\), (21) has a band of fifteen with superpolynomial width and gap \(>\kappa j\gamma^2/8>f^2/(8000 D)\) above its top on the same sufficiently large tori. For a fixed nonzero sufficiently small drive fraction the complete target first appears at **K = 2** in \(\lambda\). At the lower edge \(\gamma=\lambda\) it is a fourth-order effect and only three bare magnitudes occur. This distinction prevents assigning second order to a drive which itself scales as j. The theorem does not extend the drive fraction to one.

**Exact second coefficient.** In P the first is zero. The second, with both scales counted at fixed \(\gamma\), is
\[
 K'-4s^2N-2s^2\gamma^2 b_0 N
       -\kappa\sum_v\left[(1-s^2)G_v+s^2\gamma^2 B_v\right].         \tag{22}
\]
The same link and sixteen-spin calculations in §2 apply. A mixed word cannot restore the transmission doublet. At fixed \(\gamma\) the remainder in slow units is \(O(\lambda)\) by the normal form argument. In particular the K = 2 conclusion for \(\lambda\) sufficiently small at each fixed \(\gamma\) does not require computing any higher coefficient.

**Mass test.** At mass \(m=1/2\) the square of the flat dispersion is \(2+m^2+2m(a+b)+2ab\) with \(a=\cos k_x,\ b=\cos k_y\). It is affine in either variable at fixed other variable, so its range is \([1/4,25/4]\). The Chern sign, dimer projections and parity crossing are unchanged. For all \(m\in[1/2,1]\) the same lower bound holds, and the trace estimate uses a uniform binomial expansion, for example about 5 with ratio \(19/20\). At \(1/2\) one can use centre \(13/4\) and ratio \(12/13\). The two reflections still negate the onsite skew matrix and the unchanged cut blocks detect each defect. The norm bound 3 continues to hold. Hence (8) holds with a changed exponentially small width, and the cutoff in (11) works without moving it. This also supplies a gapped comparison from half to full mass under full Gauss projection, so §7 gives exactly the same theory.

**Uniformity down to \(f=j\).** To obtain the whole stated interval, group coefficients of the fast rotation by powers of \(\gamma\). The third-order compression vanishes. Both the total number of transmissions on each link and the total number of U moves must be even through degree three for a return. Indeed the U syndromes are the four faces around a vertex, independent of the chosen orientation. A sum of three cannot vanish. Over \(\mathbb F_2\) the kernel of the four-corner difference on the torus consists of a row function plus a column function, by summing the difference equation. Its nonzero words have weight at least L. An odd list of three vertices cannot have all even multiplicities. A single occurrence of W' or \(K'\) cannot repair either type of excitation. The zero compression is therefore included in the fast form bound, just as in §5.

The fourth coefficient with zero occurrences of U is exactly (4) with primed inputs. It is switch-diagonal. Terms with one U have zero compression. All remaining fourth-order terms have bounded local norm times \(\gamma^2\) in their coefficient, since there are only fixed finite clusters and costs at this order. This proves the following replacement in the slow path, up to scalars:
\[
 \lambda^2 A'_s-\kappa s^2\gamma^2\sum S_vG_v+T',
 \qquad \|T'\|_\mu\le C(\lambda^2\gamma^2+\lambda^3)\le C'\gamma^3.
\]
In §6.2 use \(\gamma^2\) as the velocity bound, (10) row zero for the leading sources and row + for the \(O(\gamma^3)\) errors. At the endpoint of the slow flow the coefficient of \(n_G\) before errors is at least
\[
 2\kappa(1-s^2)+2\kappa s^2\gamma^2 c_L\ \ge\ \kappa\gamma^2/2 .
\]
The final leakage costs \(O(\lambda^{22})\) as before. This closes both estimates uniformly. For the fixed-\(\gamma\) K = 2 proof one can instead put the entire \(O(\lambda)\) remainder in row + and require it to be small compared with \(\kappa\gamma^2\). The extra coefficient bounds enlarge the controlled region. All thresholds remain existential.

## 9. Tests, provenance and scope

The [Round 14 literature record](NOVELTY_PHYS.md#round-14--implementing-the-full-exchange-generator) compares both variants with bilayer gauging, slave genons, solvable Kitaev bilayers, C04, C57, C98, C113, C188 and earlier A models. The physical change from A252 is small. The proof of a controlled region is the point. The most important independent analytic check would be the two versions of (13) when a patch is straight but the full cover is connected and curved. The smallest open quantitative step is an effective smallness threshold in §§5–6. None of the finite calculations supplies that threshold.

Run **/bin/zsh scripts/phys3_run.zsh** from A. It sources the supplied environment and runs one job at a time with the frozen interpreter, bytecode disabled, and [Darwin timing fallback](scripts/measure.py). The wrapper records the Python return separately because the system timer prints elapsed time but lacks permission to read kern.clockrate. No numerical eigensolver, variational estimate or sampling of a physical spectrum is used.

| Test | What is checked |
|---|---|
| [Pair reader](scripts/phys3_check.py) · [log](results/phys3_check.log) | Independent stencil, gauge action, phase obstruction, 64 routing cases and electric incidence. |
| [Word reader](scripts/phys3_words.py) · [log](results/phys3_words.log) | Free words by successive commutator elimination, all 128 one-face histories and exact 65-coordinate projection of a 16-spin inverse. Compares the [closed formula generator](scripts/phys3_model.py). |
| [Disk checker](scripts/phys3_disk.py) · [log](results/phys3_disk.log) | Swap purity and both charge signs, 4,096 interior signed frames with fixed boundary, sixteen two-copy CAR masks and commuting handle classes. These are finite identities, not proofs of the analytic disk bounds. |
| [A266](scripts/phys3_half.py) · [log](results/phys3_half.log) · [real-space Pfaffians](results/phys3_coverhalf.log) | Laurent square and both cuts, three-drive tests, degree and twists. The [independent parity test](scripts/phys3_coverhalf.py) uses rectangular and sheared period bases at two sizes and three masses. |
| [Cover](results/phys3_cover.log) · [extension](results/phys3_symmetry.log) · [braided reader](results/phys3_data.log) | Fresh runs of the earlier independent readers of the unchanged reference, signed normalizer and category. |
| [Frozen kernel](scripts/phys3_verify.py) · [output](results/phys3_verify.log) · [resources](results/phys3_rss.log) | Byte identity of the target with C57, full pentagons and both hexagons. A foreground memory guard limits the verifier. |
| [Offline audit](results/phys3_audit.log) · [checksums](results/phys3_replay.sha256) | Resource use, literature coverage and reproduction of the three physical/coefficient files and ten mathematical logs. |

The [measured replay](results/phys3_replay.log) reproduced all 13 mathematical artifacts byte for byte. The largest stage was the verifier, 122.25 seconds on the internal timer and 1,178,828,800 bytes sampled aggregate peak RSS. The separate [documentation check](results/phys3_docs.log) verifies the card order, local file references and number of physical magnitudes. The finite tests do not check the infinite-volume estimates or establish priority.
