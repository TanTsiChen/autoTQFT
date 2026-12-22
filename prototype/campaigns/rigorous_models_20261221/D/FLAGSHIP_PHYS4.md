# Four hexons for a chiral permutation gauging

## 1. Result

**D187.** Split each binary exchange link into an outgoing bit and an incoming bit. Put both outgoing bits of a vertex on one hexon and both incoming bits on another. A matter hexon on each of the two original D165 sublattices completes a cell. The two simultaneous electric flips on either gauge hexon cost just **one** two-end parity. This puts the scalar part of the exchange generator on a pair of islands. Its other fifteen terms fit on four. Precisely the same four-parity interaction routes the chiral bonds.

On an \(L\times L\) square torus of these cells, \(4\mid L,\ L\ge52\), take \(J>0\) and
\[
 5/8\le m\le11/8,\qquad J/8\le D\le J .
\]
The eigenvalues of the full tensor-product Hamiltonian, with multiplicities, satisfy

| Parameters | Width \((E_{15}-E_1)/J\) at most | Gap \((E_{16}-E_{15})/J\) greater than |
|---|---:|---:|
| Whole window | \(32 L^2(11/16)^L<1/2000\) | \(111/2000\) |
| \(m=1\) | \(32 L^2/2^L<10^{-9}\) | \(1/12\) |

This is **R0/L1 at the Kitaev and ordinary finite-gauging standard**. The positive orientation gives the prime permutation gauging of \(\mathcal I_+\boxtimes\mathcal I_+\), rank 15, global FP dimension 64 and \(c_-=1\bmod8\). The spectral bounds are independent of the topological identification. No perturbative generation of the electric charge energy, extra flatness penalty or background projection is used. The level count and gap refer to the autonomous four-state sites. The device assumptions in §7 are significant.

[Literal contact file](results/r11/d187.json) · [Independent algebra](results/r11/check_d11_cell.log) · [Price audit](results/r11/check_d11_prices.log) · [Braided verification](results/r11/d11_nfr.log) · [Prior art](NOVELTY_PHYS.md#round-11--chiral-layer-exchange-on-majorana-islands)

**Scope of P.** Each ring contact is one signed product of four individually selected two-end parities on four distinct hexons, with exactly the same absolute coefficient. No port reads a sum, a difference, a permutation or an identity offset for a ring. This is the microscopic contact convention of [D168](FLAGSHIP_PHYS3.md). The number of such contacts is large. If one imposes the stronger condition that even the *total connected interaction on a fixed set of four islands* be of a single tensor type, the construction fails that condition. Section 2 proves a corresponding obstruction for bare quartet transport and exact stars. The distinction concerns operators, independently of how a bridge is built.

![Endpoint bits, two transported sheets and four parity terminals](results/r11/cell.png)

[Vector diagram](results/r11/cell.svg). Each dot marked A, B, O or I in the wiring represents a full hexon. The two binary end variables of a link are on different hexons. The midpoint of the drawing has no physical site.

## 2. Operators and resources

### Sheet ports

Use four floating superconducting islands \(A_v,B_v,O_v,I_v\) per \(v\in\mathbb Z^2\). Each has six Majorana ends, fixed \(i\gamma_1\cdots\gamma_6=+1\), hence four states. On the two gauge islands write \(L,R\) for the two spins in the triples \((1,2,3),(4,5,6)\). The same coordinates are available on the matter islands. Write \(p_{jk}=i\gamma_j\gamma_k\) and suppress the p in tap lists. In cyclic order the first spin is \((32,13,21)\), the second \((65,46,54)\). Their parallel products are \(41,52,63\), respectively. Thus
\[
 W=\tfrac12(1+p_{41}+p_{52}+p_{63}),\qquad W^2=1
\]
is the ordinary local swap. Conjugation by W exchanges the two triples of spin axes. In particular it sends a mixed \(p_{j,3+k}\) to \(p_{k,3+j}\) for \(1\le j,k\le3\). This is an even on-island operation.

Double the original horizontal period of [D165](FLAGSHIP_PHYS3.md#2-hamiltonian). The original sites \((2i,j),(2i+1,j)\) are A and B at \(v=(i,j)\), with square steps \(x,y\). The A ports are
\[
 Q=p_{56},\quad
 P_1=(p_{15}+p_{25})/\sqrt2,\quad P_2=(-p_{16}+p_{26})/\sqrt2,\quad
 P_3=(p_{35}-p_{36})/\sqrt2,\quad P_4=(p_{45}+p_{46})/\sqrt2 .
\]
The B island has mirrored wiring, \(\widehat P_r=W P_r W,\ \widehat Q=WQW\). Use indices 0,1 for the two lists. Compared with D165 we have made a proper rotation of \(b_1,b_2\) on both sheets so the horizontal and vertical contacts have identical magnitudes. Specifically the unmirrored ordered six modes are
\[
 (b_1,b_2,b_3,b_4,c,d)=
 ((\gamma_1+\gamma_2)/\sqrt2,(-\gamma_1+\gamma_2)/\sqrt2,
   \gamma_3,\gamma_4,\gamma_5,\gamma_6).
\]
The displayed normalizations disappear from the physical list. The only ratios set between taps on one bond are signs. Untwisting B by W and undoing the mode rotation restores the straight-limit D165 axes.

### The Hamiltonian

For \(e=(v,w=v+\mu)\) use slot \(L\) for \(\mu=x\) and \(R\) for \(\mu=y\). Label the two half links \(o=(O_v,\mu),i=(I_w,\mu)\). Use Pauli letters for the corresponding slot. Put
\[
 Z_e=Z_oZ_i,\qquad T_e=X_oX_i,\qquad
 C_v=(X_L X_R)_{O_v}(X_L X_R)_{I_v}=p_{41,O_v}p_{41,I_v}.
\]
Here \(T_e\) is the midpoint generator. Let \(\Pi_{AB}\) be ordinary SU(4) permutation. The local electric generator is
\[
 \begin{split}
 S_v&=W_{A_v}W_{B_v}\Pi_{A_v B_v}
     =\tfrac14\left(1+\sum_{j<k}p_{jk,A_v}(Wp_{jk}W)_{B_v}\right),\\
 G_v&=C_v S_v .                                                     \tag{1}
 \end{split}
\]
Indeed the identity and fifteen \(p_{jk}\) are a Hermitian basis with squared Hilbert–Schmidt norm four and orthogonal cross traces. Completeness gives \(\Pi=\tfrac14(1+\sum p_{jk}\otimes p_{jk})\). Conjugate by \(1\otimes W\). This gives both forms in (1) and fixes the sign of the scalar. The native W's implement the local frame convention. A swap *inside one box alone* cannot carry a quartet to a different box. The full exchange also needs the inter-box pair parities in \(\Pi\). Equivalently (1) exchanges spins \(A_L,B_R\) and \(A_R,B_L\). No pulse or direct permutation terminal is assumed.

Set \(P^\pm_{vr}=P_{vr,0}\pm P_{vr,1}\). The directed ends use \((r,k)=(1,2)\) on x and \((3,4)\) on y. The concise form of the **sum** of contacts is
\[
 H=Jm\sum_{v,a} Q_{v,a}
   -\frac J2\sum_{e=(v,w)}
       \left(P^+_{vr}P^+_{wk}+Z_e P^-_{vr}P^-_{wk}\right)
   -J\sum_v G_v-D\sum_e T_e.                                      \tag{2}
\]
For a literal construction, if \(P_{vr,a}=\sum_h s_h p_h/\sqrt2\) and \(P_{wk,b}=\sum_l s_l p_l/\sqrt2\), for every \(a,b,h,l\) install the two contacts
\[
 -\tfrac J4 s_hs_l p_hp_l,\qquad
 -\tfrac J4(-1)^{a+b}s_hs_l\, p_hp_l Z_o Z_i.                       \tag{3}
\]
Install \(-J C_v/4\), then **one** \(-Jp_{jk,A}(Wp_{jk}W)_B p_{41,O}p_{41,I}/4\) for each \(j<k\). Each hatted tap is one end pair. Complete with the two fields and the two midpoint pairs. There is no scalar-bearing W port and no difference-current read. Each ring has an eight-Majorana product with one end pair per island. Even its local spectra and Hilbert–Schmidt norms agree across all contacts. The 47 sets of physical Majorana pairs are distinct.

| Per doubled cell | Fields | Pairs | Rings |
|---|---:|---:|---:|
| Matter | 2 | 0 | 0 |
| Two directions of (3) | 0 | 32 | 32 |
| Vertex | 0 | 1 | 15 |
| Midpoints | 0 | 2 | 0 |
| Total | 2 | 35 | 47 |

The only signed coefficients are \(+mJ,-D,\pm J/4\), at most four even counting signs. The largest ratio of magnitudes is at most 11. The islands have 12 wire segments and 24 Majorana ends per cell. In D156 the identity part of W produced a **three**-island component in addition to the four-island components. Changing coupler technology could not remove it. Here that component has support two. There is an actual physical cost for every tap in (3) and (1). The [independent reader](scripts/check_d11_cell.py) uses a Clifford quotient and Pauli multiplication to test the 84 terms and adverse variants. Individual monomials need not commute with the star. The listed sums commute exactly.

### D189. What a stricter operator test would exclude

Project to the component traceless on each island of a given four-island support by normalized partial traces. With separate matter quartets, a nonzero exact electric flip \(C_v\) on a fixed pair of gauge islands and the literal layer permutation (up to independent local unitary frames), the electric component across A versus the other three boxes has rank **15**. This follows from (1) since the other fifteen images are independent. Pairs cannot affect it. The component on a given four-island *bond* support in (3) has rank one across every cut since the h and l sums factor separately at fixed a and b. These ranks are unchanged by local bases. Thus at least fifteen simple products per such star are necessary, and a model requiring a single locally equivalent **collected** four-island tensor on every support would need a second type in this ansatz. This argument assumes direct switch-diagonal transport, exact bare swap energy, the specified two electric boxes, and no other four-site term on those supports. It does not exclude entangled encodings, auxiliary vertices or a different charge-selection mechanism. In particular it does not turn the rank-one microscopic contacts of (2) into a claim for a single collective four-box control.

**Extension to nonlinear classical encodings.** The obstruction for collected tensors survives arbitrary repacking of a classical switch array. Assume two distinct full matter quartets per vertex, separate gauge islands of dimension at most four, and a simple base graph. The only terms touching two different matter islands and a nonempty gauge support are
1. nonzero full interchange energies \(S_v\otimes E_v\) with a nonconstant gauge operator, and
2. literal transported D165 bonds, with each nonconstant switch \(Z_e\) diagonal in a product of local gauge bases.

Allow any other pairs, any gauge-only energies and arbitrary gauge support sizes. Take a nonzero component of \(E_v\) traceless on a nonempty set of gauge sites and identity on the rest. The associated connected component including both matter islands has a single-island flattening of rank 15 by (1), even if this electric component is entangled. For a nonzero traceless-support component of \(Z_e\), select the two matter sites of any one transported sheet pair. Its two matter ranks are one. On each participating gauge island the image lies in the traceless diagonal space of dimension at most three. The simple-graph and term assumptions keep other contributions out of both projections. Therefore the maximum single-island rank differs, even allowing permutation of terminals and arbitrary local basis changes. Both supports have at least three sites. This excludes one collected tensor type regardless of the number of separate classical-switch boxes. It leaves open mixing matter with the switch encoding, using a nonlocal diagonalizing basis for switches, or selecting charge without a bare exchange energy.

## 3. Exact solution including charges

Each \(G_v,T_e\) squares to one. They commute with one another because all their electric operators are X's and their matter swaps have disjoint supports. A vertex reverses \(P^-\) there and reverses \(Z_e\) on every incident edge. It preserves \(P^+\) and the field sum. A midpoint flips both halves of its own edge. This proves \([G_v,H]=[T_e,H]=0\), for arbitrary coefficients of the commuting groups in (2). No large Gauss coefficient is needed.

**Remove the redundant bits exactly.** In the computational basis, with \((-1)^a=Z_o,(-1)^b=Z_i\), change variables by
\[
       (a,b)\mapsto (z,t)=(a+b,a)\pmod2 .
\]
This is a local, invertible permutation. Different edge gates can be scheduled in bounded depth. Then \(T_e=X_t\), \(X_o=X_zX_t,\ X_i=X_z\), and \(Z_e=Z_z\). Let \(\tau_e=\pm1\) be the \(X_t\) eigenvalue and \(\eta_v=\pm1\) the \(G_v\) eigenvalue. Undo W on B in these coordinates. The usual gauge generators and the energy shifts are now
\[
 \widetilde G_v=\Pi_{AB,v}\prod_{e\ni v}X_{z,e},\qquad
 \widetilde\eta_v=\eta_v\prod_{e\ {\rm out\ of}\ v}\tau_e,\qquad
 -J\sum_v\eta_v-D\sum_e\tau_e .                                    \tag{4}
\]
There is no free midpoint multiplicity. With all signs positive the extra t bits are product \(|+\rangle\)'s. All signs, including negative charges, are kept in solving (2).

At given \(Z_e=(-1)^{z_e}\) the transport in units of J is
\[
       -\sum_{e=(v,w),a} P_{vr,a} P_{wk,a+z_e}.
\]
It is precisely two lifted D165 bonds, with the destination selected by \(z_e\). On the square base take one representative per z orbit under vertex gradients. The only stabilizer is the simultaneous interchange. Work at the representative and keep its deck eigenspace \(\prod_v\widetilde\eta_v\). Then average over distinct gradients with their charge characters. Orthogonality of different z words makes that average, normalized by the square root of the orbit size, an isometry. This resolves the physical exchange sector. Counting before averaging, the half-link action has rank \(3N-1\) on \(4N\) bits, \(N=L^2\). The extra global group element is the deck action on matter. For example a fixed representative, when summed over all \(\eta\) at fixed \(\tau\), recovers \(2^{N-1}\) copies of the full matter space. There are \(2^{N+1}\) representatives and \(2^{2N}\) midpoint choices, yielding \(2^{8N}=4^{4N}\) total states.

### Free matter for arbitrary switch curvature

Introduce six auxiliary Majoranas per lifted vertex \(i=(v,a)\) in the axis convention of §2, and impose \(D_i^{\rm loc}=i b_1 b_2 b_3 b_4 c d=1\). This is the usual common CAR enlargement for commuting even on-site algebras. Each lifted edge gives a dimer \(u_{ij}=i b_{r,i}b_{k,j}\) with disjoint endpoints in the list of bond modes. They commute among themselves and with the enlarged transport and mass. In each bond-sign block let
\[
 O_{vw}=\operatorname{diag}(u_{e,0},u_{e,1})P_{z_e}\in
 \mathcal B=(\mathbb Z_2)^2\rtimes S_2 ,
\]
where \(P_z\) permutes the two coordinates. The eight real signed permutations form the dihedral group of order eight. Write
\[
 E=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\quad
 R_x=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad
 R_y=\operatorname{diag}(1,-1),\qquad U_\mu=(R_\mu+E)/2 .
\]
With \(\chi\) the list of c,d modes, the matter Hamiltonian is \(iJ\chi^t K\chi/2\) with
\[
 K_{vv}=1_2\otimes mE,\qquad K_{vw}=O_{vw}\otimes U_\mu,\qquad
 K_{wv}=-K_{vw}^t .                                                \tag{5}
\]
For instance \(-P_{1,i}P_{2,j}=i u_{ij}c_i d_j\). On y use the normalized source and target lines \(c-d,c+d\). Each direction separately is a matching on orthogonal lines, so \(\|K\|\le 2+m\) also on open restrictions. The unrestricted matter energy is \(-JF(K)\), where \(F=\operatorname{Tr}\sqrt{-K^2}/2\). Each occupied positive skew frequency s adds \(2Js\).

In the z representative solve for sign orbits on the lift. A local \(D_i^{\rm loc}\) reverses all four incident signs and negates both matter modes. On a connected component only the product over the entire component stabilizes the signs. Reorder the second and fourth bond-mode lists to match the outgoing partners, with \(\pi_\mu\) the unsigned shifts of lifted sites. The surviving condition is
\[
 1=\prod_i D_i^{\rm loc}
   =\operatorname{sgn}(\pi_x)\operatorname{sgn}(\pi_y)
     \left(\prod_{\rm edges} u_{ij}\right)\prod_i(-ic_i d_i).          \tag{6}
\]
There are \(2^{n+1}\) sign orbits on a connected n-site lift and \(2^{n-1}\) allowed matter states per orbit. Average the surviving subspaces over the sign gauges. This is exact also at zero frequencies. If the deck permutation exchanges two sign orbits, form the indicated symmetric or antisymmetric combinations. If it fixes an orbit, restore the signs by the corresponding local sign changes and use the second-quantized signed site permutation on the three complex modes per site. It commutes with the quadratic form and the dimer state. Its possible square is a stabilizing sign gauge, trivial after (6). One may project with \((1+\prod_v\widetilde\eta_v\,{\rm deck})/2\) within each degenerate energy eigenspace. This uses only free fermions, orbit sums and a finite character test. The individual \(Z_e\) and \(u_{ij}\) are coordinates of this solution. Gauge-invariant observables include the conjugacy classes of their joint holonomies.

## 4. A quantitative price for all signed permutations

This part allows arbitrary curvature, even if the two sheets branch. Call the oriented product around a base square H, taking inverses on reversal. Define
\[
 w(H)=1-\tfrac12\operatorname{Tr} H,\qquad
 \delta=\begin{cases}41667/10^6 & m=1,\\ 7/250 & 5/8\le m\le11/8\text{ otherwise}.\end{cases}
\]
The weights are 0 for the identity, 2 for \(-1_2\), and 1 for the four reflections and two quarter turns. Let \(F_*\) be the maximum of F over **all** flat signed connections. We prove
\[
                  F(K)+\delta\sum_{\square} w(H_\square)\le F_* .    \tag{7}
\]
A nonzero sum is at least two. Indeed both the permutation sign and product of the two nonzero entries are one-dimensional characters. Their plaquette products on a torus are both positive. A single bad face would have to lie in their common kernel \(\{1_2,-1_2\}\).

### Reflecting a block rather than assuming commuting fluxes

We use the determinant comparison of [A252 §6.1](../A/FLAGSHIP_PHYS2.md#61-reflection-for-two-colour-signed-transport) and [D165 §4](FLAGSHIP_PHYS3.md#4-a-quantitative-comparison-for-arbitrary-mass-and-flux). Allow signed permutation changes of frame at every base vertex. Cut at a pair of opposite parallel seams normal to \(\mu\). On the two boundaries of the half to be replaced choose frames that make stored forward crossings \(+1_2\) at the outgoing seam and \(-1_2\) at the returning seam. The retained open half has not changed. Reflect the other half to the same coordinates, transposing reversed transports, and change its matter basis by \(R_\mu\). The identities
\[
 R_\mu E R_\mu=-E,\quad R_\mu U_\mu^t R_\mu=U_\mu,\quad
 R_\mu U_\perp R_\mu=-U_\perp
\]
give, for \(s>0\),
\[
 \det(s+K)=\det\begin{pmatrix}B&D_c\\-D_c&C^t\end{pmatrix},
 \qquad B=s+K_l,\quad C=s+K_r .
\]
The crossing matrix is positive semidefinite, with the two line projections \(U_\mu R_\mu,U_\mu^t R_\mu\) tensored with the sheet identity. For a common orthogonal basis diagonalizing \(D_c\), the determinant is
\[
 \sum_{|I|=|J|} d_I d_J
 (\det B)\det (B^{-1})_{I,J}\,(\det C)\det (C^{-1})_{I,J},
\]
by Schur complementation and Cauchy–Binet. Here \(d_I\) multiplies the indexed diagonal entries. Cauchy–Schwarz bounds the square by the product of the determinants of the two mirror doubles. Subtract the free \(\log s\) terms and integrate, using \(\int_0^\infty\log(1+a^2/s^2)ds=\pi|a|\). F is at most the mean in those doubles. This comparison requires no gap of either half.

Tile vertices in \(2\times2\) blocks and mark the one internal face of each block. Maximize \(F+4\delta\sum_{\rm marked}w\). Both seams of a cut between blocks miss the marked squares since \(4\mid L\). Their weights are copied in the mean. The two doubles of a maximizer must therefore also be maximizers. **One chosen seed block can be repeated over the entire torus.** Retain a half beginning or ending with the current repeated run and mirror it about that boundary. A run of r block columns grows to at least \(2\min(r,L/4)\). Once the columns fill the torus do the same with block rows. Left and right orientations alternate, and likewise top and bottom. Each new inter-block seam has constant crossing \(+1_2\) or \(-1_2\) along its length. Old seams inside the retained half remain so because all frame preparation is on the discarded side. A perpendicular reflection copies them unchanged. This also explains why no power-of-two side condition is needed.

Choose the same tree gauge in each reflected seed, using its original vertex labels. Across a copied seam the facing endpoints have the same label, so the central crossing signs survive. The three tree edges become identity and the fourth carries \(H\) or \(H^{-1}\). Thus **only now** the transports commute, lying in \(\langle H,-1_2\rangle\). Simultaneously diagonalize in sheet space over \(\mathbb C\). A reflection gives channels \(+1,-1\), the negative identity gives \(-1,-1\), and a quarter turn gives \(i,-i\). The central signs are ordinary boundary twists. The two last channels are conjugates and have equal trace. This step extends a binary marked-face calculation to a general noncommuting input. Merely treating every original plaquette as if its eigenvectors were shared would be invalid.

[Exact seam test](results/r11/check_d11_seams.log) · [Code](scripts/check_d11_seams.py). The test performs both cuts, compares 16 integer determinants against their doubles and repeats all 32 marked seeds of two mixed \(8\times8\) backgrounds. It checks conventions independently of the proof and below the certified sizes.

### Exact marked-square comparison

Call \(f_a\) the normalized F per base vertex of one repeated channel with internal eigenvalue \(i^a\), \(a=0,1,2\). Compare its value to \(f_0\) with the same central twists. In the flat problem the squared frequency is
\[
 \lambda_m(k)=\sin^2 k_x+\sin^2 k_y+(m+\cos k_x+\cos k_y)^2 .
                                                                    \tag{8}
\]
For the other two channels set \(B=-K^2,\ R=2+m,\ Z=1-B/R^2\), also valid for the flat channel. Then \(0\le Z\le1\). With \(c_j=\binom{2j}j/((2j-1)4^j)\) and \(k_0=48\),
\[
 p=R(1-\sum_{j=1}^{k_0}c_j Z^j),\qquad
 0\le p-\sqrt B\le R(1-\sum_{j=1}^{k_0}c_j)Z^{k_0}.
\]
Consequently a lower bound on \(f_0-f_a\) is the normalized trace difference of p, less only the flat tail. No marked gap has been assumed. Two steps in the same signed direction vanish because \(U_\mu^2=0\). B has range one in each coordinate. No trace of degree at most 48 can wind on the stated tori.

At \(m=j/8\) we sum squared norms of integer columns of \((8K)^h\) to get the normalized trace of \((64B)^h\). For clarity one can use all horizontal links trivial and a vertical edge starting at \((x,y)\) carrying \(i^{a(-1)^{y/2}}\) for even y and \(x\bmod4=1,2\), otherwise identity. This is the repeated seed with its right edge marked internally. Moving the phase by a tree gauge to the top edge gives the other calculation. Reflections through the vertex gaps and translations relate the origins up to orientation and complex conjugation. The independent version explicitly checks **every** root of each period. Neither takes a finite-volume spectrum.

| \(8m\) | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|
| \(10^6(f_0-f_1)\), lower floor | 19725 | 20470 | 20862 | 20833 | 20219 | 18782 | 16359 |
| \(10^6(f_0-f_2)\), lower floor | 49894 | 52102 | 52881 | 52262 | 50211 | 46623 | 41493 |
| \(10^6\,2(f_0-f_1)\), lower floor | 39451 | 40941 | 41724 | 41667 | 40439 | 37564 | 32719 |

[Integer columns](scripts/d11_prices.py) · [Moments and rational lower bounds](results/r11/prices.json) · [Gaussian integer reader](scripts/check_d11_prices.py) · [Output](results/r11/check_d11_prices.log). The last row takes the floor after doubling.

Interpolate each **difference** between consecutive nodes \(l,r\). A marked trace norm of an affine matrix is convex. The second derivative of \(f_0\) is at most \(1/\min(l,2-r)\) by (8), which is affine separately in each cosine. For \(m=l+t/8\), subtract \(t(1-t)/(128\min(l,2-r))\) from the chord of the certified differences. The checker tests the resulting rational quadratics including interior minima. This gives both \(f_0-f_2\ge\delta\) and \(2(f_0-f_1)\ge\delta\). The second inequality matters for a genuine quarter turn. On the repeated array the total cost is at least \(L^2\delta w(H)\), exactly enough to cover the reward on \(L^2/4\) marked internal faces. Replacing the channels by their flat comparisons gives an allowed flat signed field. This proves the bound for the marked maximum. Average the four possible block origins to obtain (7).

## 5. Projection of the flat sectors and isolation of the band

For a flat permutation field let \(p=(p_x,p_y)\) be its two binary periods. At \(p=0\) the lift is two ordinary tori. Otherwise it is the connected torus with period lattice
\[
 \Lambda_p=\{L(a,b): ap_x+bp_y=0\bmod2\}.
\]
There are four flat sign characters \(\xi\) per component. Use the momenta with \(\exp(ik\cdot t)=\xi(t)\) for every period t, including the shear \(p=(1,1)\). The symbol is
\[
  K(k)=i\sin k_x R_x+i\sin k_y R_y+(m+\cos k_x+\cos k_y)E .
\]
Equation (8) gives \(\min(m,2-m)\le\sqrt{\lambda_m}\le 2+m\).

**Uniform winding bound.** Put \(q=11/16\) or \(1/2\) at \(m=1\). Write \(\lambda=4(1+q^2+2q\cos t)\) over its allowed range. On the unit circle truncate \((1+qz)^{1/2}\) after power \(L-1\), giving \(s(z)\). The tail is at most \(q^L\) since the absolute binomial coefficients at positive orders sum to one. Both moduli are at most two. The error in using \(2|s(e^{it})|^2\) for \(\sqrt\lambda\) is at most \(8q^L\). This is a polynomial of degree at most \(L-1\) in \(\lambda\), hence of Fourier degree below L in each momentum. All component grids have the same average of this polynomial because no nonzero period has maximum norm below L. In total there are \(2L^2\) modes. Thus the unrestricted flat vacuum spread is at most \(J b_L,\ b_L=32L^2 q^L\). This includes comparison with a flat vacuum rejected by projection.

**Fermionic parity.** For each component both unsigned shift signs are positive. Each direction has an even number of equal-length cycles with common sign holonomy. Hence (6) requires even matter parity. For \(m>2\) contraction to isolated positive mass pairs gives an even vacuum. Lower m through 2. Only the trivial sign character contains \((\pi,\pi)\), since all period coordinates are even. Its one real skew pair reverses and the parity changes. The other three characters pass. A rejected flat vacuum requires an occupation costing at least \(2J\min(m,2-m)\).

**Exchange projection.** On the two ordinary tori keep the symmetric square of the three surviving physical lines, dimension six. On a connected lift the deck transformation is translation by \(L\hat\mu\) for any \(p_\mu=1\). We spell out the sign as in [A252 §6.2](../A/FLAGSHIP_PHYS2.md#62-flat-spectra-physical-parity-and-deck-action). The real signed shifts \(V_x,V_y\) commute. Lift the deck action by \(V_\mu^L\), second-quantized on the three on-site complex pairs \((b_1,b_2),(b_3,b_4),(c,d)\) with invariant empty vacuum. The extra local signs act trivially on physical states. Each site is even after projection, so permuting sites does not introduce a graded minus. For a passing character no momentum is self-inverse, since such a momentum is trivial on all even periods. On every real plane of a conjugate pair, both shifts and the deck lift are proper rotations. The dimer rotations can be contracted to the identity separately on those planes while commuting with the deck rotation, keeping singular energies one. At identity the modes of a plane are either both filled or both empty, invariant under that rotation. The matter vacuum continues to the empty positive-mass limit with no crossing. Thus every passing vacuum has deck eigenvalue positive. In particular the sheared lift also contributes three.

The count is \(6+3+3+3=15\). [Independent projection test](scripts/check_d11_sectors.py) · [Output](results/r11/check_d11_sectors.log). On the smallest \(4\times4\) square with these divisibilities it constructs signed shifts in every simultaneous conjugacy class of commuting handle pairs, checks the physical parity signs by rational Pfaffian elimination and tests the deck conditions. Before parity the counts are \(10,4,4,4\). By the *determinants* of the holonomies the surviving counts are \(9,2,2,2\), a different observable.

**Full gap.** Take the common lower reference \(-JF_*-JN-2DN\). The fifteen states just found lie within \(Jb_L\) of it. A negative vertex or midpoint sign costs at least \(\min(2J,2D)\) above it by (4),(7), even if the projection changes. A curved signed sector costs at least \(2J\delta\). In any remaining flat sector the first required occupation costs at least \(5J/4\). Thus
\[
        E_{16}-E_{15}\ \ge\ J(2\delta-b_L).
\]
The winding estimate is decreasing from \(L=52\). At unit mass \(2(41667/10^6)-10^{-9}>1/12\). At general m, \(14/250-1/2000=111/2000\). This proves the bounds in §1, including the comparison against all nonphysical unrestricted vacua as lower bounds. Exact finite-size degeneracy is not asserted.

## 6. From the band to the order

### An exact comparison and deconfinement

In (4) every positive-midpoint block is literal gauging of D165. One can decouple the other midpoint sectors along a gapped path. After decoding, replace the factor \(\prod_{\rm out}X_t\) multiplying \(\widetilde G_v\) by \((1-s)\prod_{\rm out}X_t+s\) for \(0\le s\le1\). The vertex energy is always bounded below by \(-J\) and every wrong midpoint still costs \(2D\) per edge. All positive-midpoint blocks are unchanged. Add any positive odd-permutation-face penalty in the comparison only. These commuting changes preserve the band and the bound in §5. Thus the midpoint qubits can be removed in a product state. At \(m=1\), with an adjustment of the positive charge and face penalties, this is the undressed ordinary reference of [A252 §§6–7](../A/FLAGSHIP_PHYS2.md), which also anchors [A265/A266](../A/FLAGSHIP_PHYS3.md). The entire interval of m can be so compared by (7). This needs no control of the higher-order terms of the six-ion Hamiltonian.

The electric strings \(\prod Z_e\) along a path commute with matter and midpoints and cost only the two endpoint charge energies. For magnetic defects modify links along a dual path by a fixed group element in a trivial background, with inverses according to orientation. All but the endpoints remain flat. To bound the upper cost set \(Z=1+K^2/(2+m)^2\) as in §4. On a disk free of defects the signed connection is pure gauge. The local traces of \(Z^j\) there match flat ones for \(j\le h\), with h the integer part of the smaller of the distance to a defect and L, divided by eight. Higher diagonal moments are bounded by the h-th, since \(0\le Z\le1\). In a flat field this moment is at most \((1-(5/27)^2)^h\). The square-root series thus bounds the local trace error exponentially in h. Summing over distance shells gives \(O(J)\) per endpoint plus \(O(JL^2 e^{-cL})\). There are at most two lifted components, so at most two occupations of bounded energy suffice for parity. A remaining deck sign can be matched by at most one electric charge. This proves absence of a linear energy cost in separation, even without a bare exchange flux term.

On a fixed disk, flat link differences that vanish outside are gradients on a slightly enlarged disk. Remove them with the local frame generators. Handle labels can be measured avoiding the disk, up to simultaneous conjugacy. After the exchange average, flux-preserving Majorana monomials there change bond signs at most by sign gauges. The remaining local matrix elements are Wick contractions on straightened disks. The gapped flat covariance \(K(-K^2)^{-1/2}\) has a polynomial approximation of exponentially small error in its range, so these fixed-disk expectations become insensitive to twists and to whether a far-away handle joins the two lifts. This is a disk argument at the solvable point. It supplies no general theorem for perturbations of arbitrary strength.

### Topological input and the extension

With the positive \(x,y\) convention the negative projector of \(iK(k)\) on one flat sheet has sphere map proportional to \((\sin k_x,m+\cos k_x+\cos k_y,\sin k_y)\). The positive middle-axis preimages have indices \(-1,+1,+1\). The degree is \(+1\) throughout the window. Each lift has its own parity gauging (6). The [ordinary-gauging embedding of D165](FLAGSHIP_PHYS3.md#why-these-are-two-ising-theories) uses ancillary binary links and frozen bond dimers, whose ungauged Chern number vanishes. By [Kitaev §§7–10 and Appendix C](https://arxiv.org/abs/cond-mat/0506438), the deconfined gauging of each odd band has \(1,f,\sigma\), \(f^2=1,\ f\sigma=\sigma,\ \sigma^2=1+f,\ \theta_\sigma=e^{i\pi/8}\).

We use ordinary finite permutation gauging of these layers, including sewing permutation defects by their actual covers. Here are the microscopic reasons for that input. On a simply connected patch write \(z=\partial b\), fix one root frame and sum the states \(|\partial b\rangle\prod_v\Pi_v^{b_v}|\psi\rangle\) with equal positive coefficients and unit normalization. The all-straight component recovers the state. In a twisted patch a cut literally sends the next spin index to the other sheet. Temporal frame identifications are the same undecorated permutations. The W convention and the two-bit decoding are local basis changes. There is no extra phase system at junctions. The ordinary sewing rule gives six diagonal resolutions \((a,a)_\pm\), three off-diagonal orbits and six flux resolutions with dimensions \(2d_a\) and weights \(h_a/2+1/32\) modulo \(1/2\), \(h_a=0,1/2,1/16\). The shift is the two-cycle vacuum shift for one chiral Majorana, \((c_{\rm seed}/24)(2-1/2)\). This is the usual physical identification. We do not derive a microscopic completeness theorem for transportable sectors of the infinite chiral spin algebra.

There is also a test of the possible three-cocycle ambiguity. The exact reduction above carries over [A252 §7.1](../A/FLAGSHIP_PHYS2.md#71-selecting-the-extension-on-the-lattice) and its [REF6 check](../REF6/REFEREE_A265.md) without any perturbation. In brief, copy the two dimer signs into blank link bits. Their constrained image maximizes \(i b_{vr}^t O_{vw} b_{wk}\) at two. A simultaneous real rotation by \(\pi/4\) on the layer coordinates of port and matter modes preserves that contraction and the hopping when O is conjugated by the rotation. It normalizes the eight signed permutations and exchanges the two characters given by permutation sign and sign product. For open lines one stabilizes with a bit l per vertex allowing both local parities to be equal to \(Z_l\), and records the exterior swap times the electric flips on another bit. The exterior swap is the physical swap times \(Z_l\) by fermion grading. The two bits are the characters of sign and permutation frame changes, so interchanging them with the rotation preserves the encoding. The gates are even and local, and decoding preserves locality since the total parity per site is even. This exchanges the two open character strings, including the recorded charge flips at their ends. Their closed actions differ already on the straight symmetric vacua. Thus a locality-preserving band symmetry moves the exchange boson. This additional test uses the ribbon interpretation of the charge lines.

### Exact braided data and primeness

The representative is the ordinary permutation orbifold, equivalently \(V_{4\mathbb Z}^{+}\). Two edge Majoranas combine into one complex fermion. The quarter-turn keeps charges in \(4\mathbb Z\), the reflection acts by inversion. Use the [C57 presentation](../C/FLAGSHIP_C57.md), [Galindo–Lentner–Möller §5.2](../A/refs/phys2_2411.12251.txt) and [lattice sign](../A/refs/phys2_2409.16357.txt). In the gauge of [A252 §7.2](../A/FLAGSHIP_PHYS2.md#72-complete-braided-target-and-independent-reader), for \(z=e^{2\pi i/64}\) the inversion construction uses \(\Gamma=\mathbb Z/16,\ \sigma(a,b)=z^{2ab},\ \omega(a,b,c)=(-1)^{a\lfloor(b+c)/16\rfloor},\ q(a)=z^{a^2},\ \bar\delta=0,\ \varepsilon=+1,\ \alpha=z^{-4},\ \beta=z^4\).

| Simple labels | Dimensions | Twists |
|---|---:|---|
| \(I,J,K,L\) | 1 | 1 |
| \(Y_i,\ 1\le i\le7\) | 2 | \(z^{2i^2}\) |
| \(D,E\) | \(\sqrt8\) | \(z^4,-z^4\) |
| \(P,Q\) | \(\sqrt8\) | \(z^4,-z^4\) |

Here K denotes the exchange boson in the category file. Its centralizer is \(I,J,K,L,Y_2,Y_4,Y_6,D,E\). Condensing \(1+K\) identifies \((I,K),(J,L),(Y_2,Y_6)\) and splits \(Y_4,D,E\). The first two pairs give the unit and a boson, the third gives a dimension-two object of twist \(z^8\). The \(Y_4\) resolutions are fermions. Each D resolution has dimension \(\sqrt2\) and one nontrivial stabilizing invertible by its product with its dual. That stabilizer is a fermion since the remaining boson takes D to E. The two stabilizers differ under the dual exchange of the resolutions. Duality preserves twist and stabilizer, so each D resolution is self-dual. Their product has no invertible summand and is the dimension-two object. Balancing gives trivial mutual monodromy. These two Ising subcategories are nondegenerate and exhaust dimension 16 with the same positive twists. The induced two-fermion module has zero positive-degree exchange cohomology. The two extensions differ by \(H^3(\mathbb Z_2,U(1))\). The other cocycle flips the squared twists of the K-odd objects, including P,Q but excluding D,E. K fixes D,E, L fixes P,Q, J fixes none among the four largest objects. The other choice therefore cannot move K by a braided symmetry. This agrees with the ordinary sewing and the open-line test.

The [full N/F/R file](../A/results/phys2_swap.spec.json) was checked byte-for-byte against C57. A [fresh frozen verifier run](results/r11/d11_nfr.log) returned **PROVED** on intake, pentagons and both hexagons. The [independent reader](scripts/check_d11_order.py) extracts twists by the categorical trace of self-braiding, checks balancing on all channels, \(S^2=1\), global dimension 64 and Gauss sum \(8z^8\). It tests every unit-containing subset for fusion closure, then every channel for centrality. Of eleven subcategories only ranks 1 and 15 have trivial Müger center. Hence no nontrivial modular factor is possible. [Output](results/r11/check_d11_order.log). This is **prime L1**. There is no escape from weak integrality, and consistency of a braided table alone would not identify a Hamiltonian.

## 7. D188. Static contacts, calibrations and weak links

### What the hardware must supply

The named platform is Coulomb-blockaded proximitized nanowire hexons as in [Sagi et al.](https://arxiv.org/abs/1806.03304). Fix the total parity on each island in a charge valley. A coherent electron path returning between two ends of that island, added to its reverse, gives an oriented parity \(p_{jk}\) multiplying a sine of the path phase, since the endpoint product is anti-Hermitian. Bias a path by a constant for \(+mJ Q\). For each pair of (3), the electric pair or a midpoint term, thread one source path by flux proportional to a gapped pickup coordinate on the receiving island. This gives the compass, double-flip or single-slot pair, including its sign. For a ring use flux addition from three *different* receiving islands. The two gauge pickups can each be set to have zero compressed cosine. Then one path reads exactly a product of three sine characters times the direct parity. Reverse a winding for the other sign. The alternative below uses balanced paths and ordinary pickups throughout. These mechanisms are static. There is no digital sequence or many-step virtual generation of a ring in (2).

This is a proposal using the longitudinal parity sensitivity of [Grimsmo–Smith](../NOV/refs/1809.07776.txt), [Plugge et al.](../NOV/refs/1609.01697.txt) and the local multiplet scheme of [D169](FLAGSHIP_PHYS3.md#6-d169--a-static-contact-layout-and-its-assumptions). It assumes independent, inductively shunted pickup modes, small loop self-inductance, adjustable mutual participations and offsets, screened unwanted paths and negligible poisoning. A shunt below means one *additional* Josephson junction at the indicated cosine sign and phase participation. Its phase can have its own transformer ratio. No ordinary junction is presumed to have the single-electron phase periodicity. The modes are gapped passive transducers. Only the bottom fixed-parity multiplet is counted as a site. The complete circuit with excited oscillators would violate a four-level cutoff.

**Path counts per cell.** The first entry in each [contact](results/r11/d187.json) is a direct source. All remaining entries are pickups at the indicated neighboring boxes. Taps on A and B are balanced between source and receiver roles on the 15 star products to limit the number of simultaneous probes per island. Probe counts on A,B,O,I are 11,8,3,5. A transmitter also requires its own path even if its parity has a pickup elsewhere in the list.

| Static layout | Probes | Extra junctions | Field paths | Pair paths | Ring paths | Total weak links | Certified \(J/E_b\) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [D188 compensated](results/r11/compensated.json) | 27 | 6 | 2 | 35 | 47 | **117** | \(2^{-22}\) |
| [D187 balanced](results/r11/balanced.json) | 27 | 0 | 2 | 35 | 188 | **252** | \(2^{-15}\) |

Here \(E_b\) is the common active path energy, separate from the local probe couplings. Each probe uses one parity bridge. Each source arm is counted as one coherent weak link. The count omits passive transformers, bias lines, support wiring, capacitors, grounds, filters and creation of the islands themselves. A tunable or split junction or a bridge requiring multiple junctions increases it. The calibration ratios are sufficient values, with no optimality claim. They do not count as ratios between couplings in (2).

### Simultaneous calibration in an explicit ideal probe model

The point of the following calculation is to control the compression when the probed parities **do not commute**. For each box, in units of its oscillator frequency, use
\[
 h=\sum_j(N_j+V_j),\qquad q_j=a_j+a_j^\dagger,\quad N_j=a_j^\dagger a_j,\qquad
 V_j=-\tau_j P_j\sin(u_j q_j)+\nu_j\cos(u_j q_j).
\]
Here \(P_j\) is one probe parity. Ordinary pickups have \((u,\tau,\nu)=(1,1/32,0)\). In D188 use compensated pickups on taps 21,54,41 of both O and I, with \(u=7/2,\ \tau=1/16,\ 0\le\nu\le1/12\). Use the full operator norm \(s_j=\sqrt{\tau_j^2+\nu_j^2}\) for a mode, at most \(5/48\) for a compensated probe. Thus \(\sum s_j\le\max(11/32,3(5/48)+2/32)=3/8<1/2\). The lowest quartet is separated by at least \(1-2\sum s_j\). Combine any box Pauli with reflections of precisely those oscillators on which its parity anticommutes. These operators commute with h and obey the original Pauli relations. They act irreducibly on the quartet by continuity from zero coupling. Hence its splitting is exactly zero. Identify this quartet by continuous symmetry-intertwining transport along the radial coupling path. In this frame the compressed direct parity is a multiple of itself. For any single read \(\sin(vq_j)\) the compression is \(B_j(v)P_j\), and for \(\cos(vq_j)\) it is \(A_j(v)1\), by the distinct Pauli characters. There is no assumption of simultaneous classical values.

We claim that all direct factors exceed \(49/50\), ordinary \(B_j(1)>1/80\), and compensated \(B_j(7/2)>1/320\) with simultaneously adjustable \(A_j(7/2)=0\). Here are details so the small gains and the role of the cosine offsets can be audited.

**Removing one mode at a time.** In a ground vector of energy \(\epsilon\) write \(p+c\) for the vacuum and excited parts of oscillator j alone, scaling to \(\|p\|=1\). Write \(Q'\) for this excited projection. On it use \(A=N_j+h_{\ne j}-\epsilon\). A trial product gives \(\epsilon\le E_{\ne j}+\nu e^{-u^2/2}\) with \(E_{\ne j}\) the ground energy of the other terms. Thus \(A\ge N_j-\Delta\) where \(\Delta=1/5000\) for compensated probes and zero otherwise. The excited equation is invertible and
\[
 c=-A^{-1}Q' V_jp-A^{-1}Q' V_jc,\qquad
 \langle p,(h_{\ne j}-\epsilon)p\rangle\le s_j\|c\|.
\]
Invertibility also excludes a vector with zero vacuum part. For \(t=u^2\), the squared norms of the sine and cosine columns from the vacuum are the odd and even parts of \(e^{-t}t^n/n!\), respectively. Only for this vacuum column, the disjoint even and odd levels allow the smaller prefactor \(r_j=\max(\tau_j,\nu_j)\). On the n-th level the inverse is bounded by \(1/[n(1-\Delta)]\), including when the probe parity changes the state of the other modes. This yields
\[
 \|A^{-1}Q' V_j p\|\le r_j L_j,\quad
 \|A^{-1}Q' F p\|\le L_j,\quad
 L_j^2\ \ge\ (1-\Delta)^{-2}
       \sum_{n\ge1} e^{-t}t^n/(n!\,n^2) ,
\]
where F is the corresponding bare sine or cosine and \(L_j\) can be chosen \(1/9\) at \(7/2\). For ordinary probes take \(L_j=1/\sqrt2\) for the **sine** and \(V_j\) by the odd-column norm alone. The ordinary cosine estimate is unnecessary. The [rational test](scripts/check_d11_device.py) sums the first 100 terms and bounds the remaining ratios geometrically. Consequently
\[
 \|c\|\le r_j L_j/(1-s_j/(1-\Delta))<d_j,\qquad
 d_{\rm ordinary}=1/40,\quad d_{\rm compensated}=1/96 .
\]
For a direct parity P, select an eigenvector of its dressed symmetry of eigenvalue \(+1\). The difference between its direct expectation and one is at most twice the total probability of excitation of any reflected mode, at most \(2\sum d_j^2<1/50\). For the j-th sine use the dressed \(P_j\) eigenvector. The j-th mode is never reflected by its own parity, giving
\[
 \|(P_j-1)p\|\le 2\sqrt{(1+d_j^2)\sum_{k\ne j}d_k^2}.
\]
This is below \(1/6\) for ordinary j, and \(1/12\) for compensated j since that box has at most two other compensated and two ordinary probes.

**One-mode responses.** In the numerator of the expectation of F, replacing c in the linear terms by \(-A^{-1}Q' V_jp\) and dropping the quadratic term costs at most \(e_j=2L_js_jd_j+d_j^2\). The normalization divisor is \(1+\|c\|^2\). Sine and cosine columns have opposite number parity, preserved by A. Write
\[
 B_F=\langle Q' Fp,A^{-1} Q' Fp\rangle
 \ge \frac{\|Q' Fp\|^4}{\langle Q' Fp,A Q' Fp\rangle}.
\]
For compensated probes both squared column norms after removal of the vacuum exceed \(49/100\). The number expectation for the sine is \(t(1+e^{-2t})/2\), for the cosine \(t(1-e^{-2t})/2\). Adding at most \(s_jd_j\) gives a denominator below \(25/4\). Thus \(B_F\ge(49/100)^2/(25/4)\). The cosine numerator differs from \(e^{-49/8}-2\nu B_F\) by less than \(1/2800\). Since \(1/500<e^{-49/8}<1/450\), it is positive on the face \(\nu=0\) and negative on \(\nu=1/12\) uniformly in the other shunts. Continuity and the multidimensional intermediate value theorem give simultaneous zeros within the shunt cube.

For the sine the leading numerator is \(2\tau\,\mathrm{Re}\langle Q' Fp,A^{-1}Q' FP_jp\rangle\). Replacing \(P_jp\) by p inside this inner product costs at most \(1/(9\cdot12)\) before the \(2\tau\). With \(e_j\) and normalization included this gives \(B_j(7/2)>1/320\). At an ordinary probe \(B_F\ge(3/7)^2/(4/7+s_j d_j)\) by the odd column, and the analogous substitution costs at most \(1/(2\cdot6)\). This yields \(B_j(1)>1/80\). These are single-probe characters in the **same** lowest multiplet. [Arithmetic and path checks](results/r11/check_d11_device.log).

### Contact synthesis and limits

For a ring use a direct matter parity P, a second matter pickup a and gauge pickups b,c. In the compensated layout the compression of \(P\sin(a+b+c)\) has just the \(-P\sin a\sin b\sin c\) contribution because the other three terms contain at least one zero-mean gauge cosine. Each box occurs once so the compressions factor across boxes. The magnitude available in units of \(E_b\) is at least \((49/50)/(80\cdot320^2)>2^{-22}/4\). Vary the participation of a alone from zero to its ordinary value for each receiving arm. In the balanced layout use four literal paths
\[
  -\sum_{s,t=\pm1} st\,P\sin(a+s b+t c)=4P\sin a\sin b\sin c.
\]
That identity holds before projection. The ordinary gain gives \(4(49/50)/80^3>2^{-15}/4\). Varying one participation is sufficient in this version as well. Single pickup pairs include the \(C_v\) term, whose receiving gauge pickup can be at smaller participation for this particular arm. Their available magnitude exceeds \((49/50)/320\) in either layout. A fixed phase offset suffices for the two direct fields. Thus the indicated ratios allow every coefficient of (2), including the full m and D window.

**Weakest step.** This proves the specified local compression at zero loading for independent probes. At finite path loading the full oscillator Hamiltonian may create virtual excitations and need not conserve the projected stars. No bound on permissible arm imbalance, poisoning, loading, thermal population or isolation of many simultaneous paths is claimed. Even at the exhibited compensated calibration the unit-mass lower guarantee for the projected gap is only \(E_b/(12\cdot2^{22})\). Reducing the number of boxes has not produced a seven-path realization. An important next test is the same-box response with all attached bridges at finite loading. The claim of exact Gauss conservation is for (2).

## 8. Independent checks and reproduction

Run from D. The [serial runner](scripts/d11_run.zsh) sources `../theory.env` and uses `/usr/bin/time -l` and `"$AUTOTQFT_PYTHON" -B` for each job. For a full replay use

```sh
scripts/d11_run.zsh d11_cell check_d11_cell d11_prices check_d11_prices \
  check_d11_seams check_d11_sectors check_d11_order check_d11_device d11_layout
scripts/d11_run.zsh d11_nfr
scripts/d11_run.zsh check_d11_release
```

The [lightweight replay](results/r11/replay.log) is separate from the [frozen N/F/R run](results/r11/d11_nfr.log). The latter reads the shared input directly, with a [single-thread Julia guard](scripts/d11_guard.py) based on A's foreground launcher, a 765-second inner cutoff and an aggregate memory stop. The run took about 126 seconds with [sampled peak](results/r11/verify_rss.log) under 1.17 GB. Darwin's time utility reports restricted access to `kern.clockrate` after printing timing. The runner also requires a success marker and the process's own resource record. Timings with the same basenames are in [results/r11](results/r11/release_notes.txt). No numerical spectra, fitted phase boundaries or simulations enter these tests.

The [independent operator checker](scripts/check_d11_cell.py) reads the JSON without the builder, reduces even Clifford words modulo the physical parity, forms the two crossed spin swaps and checks translated commutators and exact routing. The [sector checker](scripts/check_d11_sectors.py) reconstructs the charges, seam group and handle parity independently. The two price programs use different directions for the exceptional edge, one signed-real and one Gaussian-integer walk, and different polynomial evaluations. The [bridge reader](scripts/check_d11_release.py) reads the saved paths back into characters. Its [audit](results/r11/check_d11_release.log) also binds the [hashes](results/r11/checked.sha256), handoff and cited files.

The [Round 11 comparison](NOVELTY_PHYS.md#round-11--chiral-layer-exchange-on-majorana-islands) limits the potential novelty to the specific assembly, quantitative signed-flux comparison and ideal probe design. Direct gauging, the rank-15 order, the square chiral bands and the idea of separate link ends have explicit precedents. The principal uncertainty is the physical control cost and isolation at nonzero loading.
