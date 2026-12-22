# An Ising spin selects two chiral spin–orbital liquids

**Thread A, redirected Round 12. A237 is the main result.** In either ordered vacuum the intrinsic order is \(\mathcal I_\nu\boxtimes\mathcal I_\nu\), where \(\mathcal I_{+1}\) is chiral Ising, \(\mathcal I_{-1}\) its reverse. A unit translation exchanges the two factors. Both are present in a **single** chosen vacuum. Reversing the Ising order reverses both chiralities. On a torus a closed exchange seam reduces the low band from nine to three states per orientation. A240 changes just the displacement of a pair interaction and gives four factors with a noncommuting action of translations and rotation.

This is **R0 in the sense of Kitaev's honeycomb solution and L1 by product**. The free-fermion reduction, choice of sector, torus bounds, parity and Chern calculation below are exact. The passage from a deconfined gauged invertible band to braided anyons uses the same physical result as Kitaev 2006, §§7–10, App. C and Table 1. Section 7 explains that input and gives a local equivalence to ordinary parity gauging. A demand for a mathematical construction of the infinite-plane superselection category from the spin observable algebra would require additional work.

The number of gauge fields matters. Two independent odd parity gaugings give a particle of dimension two and rank nine. A single gauging of their total parity would have even index and be Abelian. This construction stays **inside weak integrality**. It does not supply a prime modular category beyond the sixteenfold way.

## 1. Two sites, two exchanges

At each \(r\in\mathbb Z^2\) place a spin–orbital quartet with Pauli operators on its two doublets. Write \(XI=X\otimes I\), etc. At every square center \(p\in(\frac12,\frac12)+\mathbb Z^2\) put an Ising spin \(Z_p\) (Pauli eigenvalues ±1). The cell has dimension \(4\times2\). Define the following Hermitian involutions on a quartet.
\[
 Q=-ZZ,\qquad
 P_1=XI,\quad P_2=-XZ,\quad
 P_3=(ZX-IY)/\sqrt2,\quad P_4=(ZY-IX)/\sqrt2 .
\]
With \(J>0,\ g=J/4\) the Hamiltonian is
\[
 \boxed{\quad H=-J\sum_r\big(P_{1,r}P_{2,r+a}+P_{3,r}P_{4,r+b}\big)
           +g\sum_p Z_p\sum_{r\ {\rm corner\ of}\ p}Q_r .\quad}                 \tag{1}
\]

| Card | \(a,b\) | Moving components on the plane | Low states per orientation on a large untwisted torus |
|---|---|---|---:|
| A236 | \((1,0),(0,1)\) | one | 3 |
| **A237** | \((1,1),(-1,1)\) | the two values of \(r_x+r_y\bmod2\) | **9** |
| A240 | \((2,0),(0,2)\) | the four values of \((r_x,r_y)\bmod2\) | 81 |

![A237 showing the two diagonal exchange networks and the shared Ising spokes separately](results/phys_lattice.png)

Both panels show the same grid. The diagonal bonds cross without joining the two matter graphs. At the crossing a separate center spin couples to all four corners through the terms on the right. [Vector drawing](results/phys_lattice.svg) · [Pauli coefficients](results/phys_model.json)

The first term is directional multipolar compass exchange. The second is Ising exchange of a central doublet with the quartet polarization \(Q\). At one center the four \(Q\)'s in (1) occur in a **sum of pairs**. No bare Ising–Ising interaction, plaquette penalty, projection or three-site term is used. The four directional axes are related by a physical on-site rotation (§2). All coefficients of the expanded Pauli pairs are rational multiples of J, including the \(1/2\) from two normalized diagonal axes. Section 6 gives a finite interval of \(g/J\). The shortest version with two layers uses only the diagonals of a square and its center-to-corner spokes. Thus every geometric square couples the energies of both mobile sublattices to the **same** conserved spin. A234 denotes one axial sheet with \(+JQ_r\) in place of all the center bonds. A233 removes that field.

**How strongly are the sheets linked?** A change of basis separately on each site, even allowing each quartet to be refactored into two qubits, cannot write the full Hamiltonian as a sum of Hamiltonians on independent tensor factors. To see this, extract the connected part on each pair by normalized partial trace and removal of the two one-site terms and scalar. Each nonzero pair in (1) has Schmidt rank one. In a tensor decomposition into independent systems, connected pair contributions from different systems have orthogonal traceless supports at both ends, so their Schmidt ranks would add. Each bond therefore belongs to a single system. At a corner Q anticommutes with all four \(P_j\), forcing every incident bond to the same system. The shared spin has no nontrivial factorization, and the spoke graph is connected. No quartet factor can be idle since Q and the four \(P_j\) generate \(M_4\) by §2. This concerns an on-site decomposition of (1). There *is* a decomposition conditional on the conserved Ising configuration, and the intrinsic phase in one vacuum is a product.

**Platform.** In a programmable trapped-ion simulator choose four coherent internal levels of one ion for the two doublets and two levels on the center ion. A bichromatic state-dependent force mediated by a motional mode produces a product of the two addressed internal axes. Each quartet involution has two eigenvalues of each sign, so one can drive two disjoint transitions in parallel with equal strength to realize the same Pauli axis on the two pairs of levels, conjugating by local level rotations for each bond direction. Use the \(P_1,P_2\) or \(P_3,P_4\) basis pair and the ferromagnetic sign on the compass bonds. Use the \(Q,Z\) basis pair with the opposite sign and one quarter the pair strength on the spokes. Force phase and pulse area control sign and strength. This is an exchange Hamiltonian proposal with pair addressing, for example by cycling through disjoint matchings. A digital implementation has product-formula error. Simultaneous analog isolation of all these terms, heating and material realization remain outside the theorem. See [Low et al.](refs/phys_1907.08569.pdf) and [Hrmo et al.](refs/phys_2206.04104.pdf).

**Tori and gap.** Use periods \(La,Lb\), \(4\mid L,\ L\ge84\). Write \(q=|\det(a,b)|\), so there are \(qL^2\) quartets and equally many centers. A connected mobile component is an \(L\times L\) square in its own axes. For the closed seam in §8 a component can have length \(pL\) in one direction. At the displayed couplings the band of \(2\cdot3^q\) states without the seam has width bounded by
\[
 B_L=6Jq L^2 (4/5)^L < J/500 .
\]
The separation **above this whole band** is at least \(2J/25-B_L>39J/500\). The factor two is magnetic symmetry breaking. The \(3^q\) states have exponentially small finite-size splitting. These counts are not assertions about exact degeneracy of all the states at finite L. A234 has only one orientation.

## 2. Physical algebra and exact solution

Use four bond Majoranas \(b_1,\ldots,b_4\) and two matter Majoranas \(c,d\) per corner with the ordinary Clifford relations, and take
\[
 D=i b_1 b_2 b_3 b_4 c d=+1 .
\]
This leaves precisely four states. Set \(\Gamma_j=i b_j c\). The \(\Gamma_j\)'s generate the irreducible four-axis Clifford algebra with \(\prod_j\Gamma_j=Q=i c d\) on the physical subspace. In order they may be taken as \(XI,YI,ZX,ZY\). Since \(i b_j d=iQ\Gamma_j\), the four axes in (1) equal
\[
 P_j=i b_j\,v_j^t\chi,\quad \chi=(c,d)^t,\qquad
 (v_1,v_2,v_3,v_4)=(e_1,e_2,(e_1-e_2)/\sqrt2,(e_1+e_2)/\sqrt2).
\]

A quarter rotation taking \(a\to b\to-a\) cycles the ports by \(\pi=(1\,3\,2\,4)\). In the matter plane rotation by \(-\pi/4\) takes \(v_j\) to \(s_jv_{\pi(j)}\), with \(s=(1,1,-1,1)\). Rotate the **coefficient vectors** this way and send \(b_j\to s_j b_{\pi(j)}\). Both transformations have determinant one, preserve D, fix Q and send \(P_j\to P_{\pi(j)}\). This implements the rotation by a unitary on a single quartet. It explains the normalized axes without a tunable irrational ratio.

There is also a microscopic antiunitary exchanging the two orientations. Let \(t=r_x\) for A236 and A237 and \(t=\lfloor r_x/2\rfloor\) for A240. Follow complex conjugation in the displayed Pauli basis by \(ZX\) on even t corners, \(IX\) on odd t corners, and X on centers. It flips Q and every \(Z_p\), flips only \(P_1\) at even t and only \(P_2\) at odd t. The two signs on each a bond agree. This staggered antiunitary squares to one. We need no identification with atomic time reversal.

For each oriented positive bond take
\[
 u_{r,x}=i b_{1,r} b_{2,r+a},\qquad u_{r,y}=i b_{3,r} b_{4,r+b},\qquad
 m_r=(g/J)\sum_{p\ni r} Z_p .
\]
All u's commute because their Majorana pairs are disjoint. They commute with (1) in the enlarged space, while \(D_r\) reverses precisely the four incident signs and \(\chi_r\). The observable flux \(W\) is the product of four **positive-direction stored signs** around a square of the moving graph, using the same sign on either traversal. All \(Z_p\) and the gauge-invariant loops are conserved. Fix their values. With
\[
 E=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\quad S_x=X,\quad S_y=Z,\qquad
 T_\mu=(S_\mu+E)/2,\qquad T_x=v_1v_2^t,\quad T_y=v_3v_4^t ,
\]
form a real antisymmetric matrix A with \(A_{rr}=m_r E\), \(A_{r,r+\mu}=u_{r,\mu}T_\mu\) and reverse block minus transpose. In component coordinates \(x,y\) mean steps a,b. Then
\[
 H={iJ\over2}\chi^t A\chi,\qquad
 {\cal F}(m,u)=\tfrac12{\rm Tr}\sqrt{-A^2},\qquad E_{\rm vac}=-J{\cal F}.
 \tag{2}
\]
A positive singular energy \(\epsilon_j\) from each skew pair costs \(2J\epsilon_j\) to occupy. This solves every sector up to the elementary parity test in §6. The single-direction hopping alone has norm one, since the input and output lines of its rank-one T are orthogonal and tile the Majoranas into dimers. Thus \(\|A\|\le3\) at the specified point.

In a flat sector the signs reduce to two boundary twists. For uniform m,
\[
 A(k)=i\sin k_x X+i\sin k_y Z+(m+\cos k_x+\cos k_y)E,\qquad
 \lambda_m=\epsilon^2=\sin^2 k_x+\sin^2 k_y+(m+\cos k_x+\cos k_y)^2 .       \tag{3}
\]
In particular \(\lambda_1=1+2(1+\cos k_x)(1+\cos k_y)\in[1,9]\). A shift by \((\pi,\pi)\) gives the same energies for \(-1\). At \(m=0\) there are nodes at \((0,\pi),(\pi,0)\). It remains to show that (3) with the saturated mass actually governs the ground band.

## 3. Reflection for a chiral hopping matrix

Here and in §§4–5 work on a single \(L_x\times L_y\) component of \(N=L_xL_y\) sites. Both lengths are multiples of four. Temporarily allow *independent* site masses in \(\{0,\pm1/2,\pm1\}\). The reflected configurations need not come from center spins. A bound for this enlarged optimization applies to every physical configuration. Denote by \({\cal F}_*\) the largest flat uniform \(m=1\) value over the four twists.

Cut across the x bonds along two opposite lines halfway between sites. The same argument works in y. By gauge transformations on the right boundary sites set the links from left to right at the forward seam to positive stored sign, and the backward seam to negative stored sign. No site belongs to both seams. Mirror the right half into the left half and apply \(S_\mu\) there in matter space. The identities are
\[
 S_\mu E S_\mu=-E,\quad S_\mu T_\mu^t S_\mu=T_\mu,\quad
 S_\mu T_{\perp} S_\mu=-T_{\perp},\quad
 T_\mu S_\mu,\ T_\mu^t S_\mu\succeq0.
\]
The two positive matrices are complementary line projections. In the resulting coordinates
\[
 sI+A=\begin{pmatrix} B&K\\-K&C^t\end{pmatrix},
 \qquad B=sI+A_L,\quad C=sI+A_R,\quad K\succeq0,\quad s>0.
\]
Here \(A_R\) uses the reflected masses and reflected stored signs with the usual left-half conventions. The transpose in the lower block is crucial. Diagonalize only the real symmetric K by the same orthogonal basis change in both halves. Write \(k_I=\prod_{i\in I}K_{ii}\) in that basis. By the Schur determinant formula and Cauchy–Binet the full determinant is
\[
 \sum_{|I|=|J|} k_I k_J
 \left[\det B\,\det(B^{-1})_{I,J}\right]
 \left[\det C\,\det(C^{-1})_{I,J}\right],                         \tag{4}
\]
where the minor notation means the determinant of the indicated submatrix. In particular the two squared norms in Cauchy–Schwarz give the determinants of the configurations obtained by copying either half into the other by reflection. Undoing the basis changes, these copies have mirrored stored signs and positive plaquette products on both seams. All other W's are copied from the retained side. The signs on the two seams can implement a twist, so **never fix a preferred Wilson sector in this comparison**.

For any real skew matrix with \(2N\) rows,
\[
 {\cal F}={1\over\pi}\int_0^\infty
   \log\!\left({\det(sI+A)\over s^{2N}}\right)\,ds .
\]
Indeed each pair contributes \(\int_0^\infty\log(1+\epsilon^2/s^2)\,ds=\pi\epsilon\), including zero by continuity. Taking logs in (4) and integrating gives
\[
 {\cal F}(L,R)\le\tfrac12\big({\cal F}(L,L)+{\cal F}(R,R)\big).       \tag{5}
\]
The same inequality holds after adding any reward whose value is the mean of the two reflected rewards. It compares the unprojected vacuum energies. The physical parity constraint will only raise an energy or leave it unchanged. The estimate is a version of the [flux reflection and chessboard method](NOVELTY_PHYS.md) with internal reflections for the two different pairing axes.

## 4. A simultaneous bound on mass disorder and fluxes

Call a vertex mixed if \(|m_r|<1\), and write M for their number. Call a negative square clean if all four of its masses are +1 or all four are −1. Write G for the number of clean negative squares. The principal inequality is
\[
 \boxed{\quad {\cal F}(m,u)+ M/16+G/25\ \le\ {\cal F}_* .\quad}       \tag{6}
\]
Thus positive flux cost does not rely on comparing just two translation-invariant ansätze.

**First remove the G term.** Maximize \({\cal F}+M/16\). Among maximizers minimize the sum of the number of negative squares and the number of neighboring sites with different masses. Either reflected copy of a maximizer is a maximizer by (5). The mean of the secondary count loses exactly the seam defects, since reflected masses agree across the seams and the seam plaquettes have positive product. A cut through a defect contradicts minimality. Thus a constant mass and a flat field suffice.

On any fixed flat momentum grid let \(f(m)=N^{-1}\sum_k\sqrt{\lambda_m(k)}\). This function is even by the shift by \((\pi,\pi)\). With \(S=\sin^2 k_x+\sin^2 k_y\), denote uniform grid averages by bars. Then \(\overline S=1\) and \(\overline{S\lambda_m}=2+m^2\), by the first three Fourier harmonics. Jensen's inequality with weights \(S/N\) gives
\[
 f''(m)=\overline{S\lambda_m^{-3/2}}\ \ge\ (2+m^2)^{-3/2}>1/6
 \qquad (|m|\le1).
\]
Terms with \(S=0\) give absolute values and can add upward cusps. The curvature lower bound holds distributionally. Consequently \(f(1)-f(m)\ge(1-m^2)/12\ge1/16\) for \(|m|\le1/2\). This proves the reduced bound. The proof with zero reward also gives \({\cal F}\le{\cal F}_*\) for any finite set of masses in \([-1,1]\).

**Now include G.** Tile the vertices by disjoint \(2\times2\) blocks. Call the square internal to each block marked. One of four translates marks each square. For this fixed tiling maximize
\[
 {\cal F}+M/16+(4/25)\,G_{\rm marked}.
\]
Only reflect at block boundaries. Both seams are block boundaries since the lengths are divisible by four. All rewards copy exactly in the mean. A block label records its four masses and its internal W, reading the block with x reversed on odd block columns and y reversed on odd block rows. In this alternating convention a copied label is unchanged under either reflection. Among maximizers minimize

* the number of negative unmarked squares, plus
* the number of neighboring blocks with different labels.

The mean of this secondary count again loses the seam defects. Every unmarked square crosses at least one possible seam, and every pair of adjacent blocks can be separated by one. Hence all unmarked squares are positive and the labels are identical. If the marked reward vanishes, the reduced bound applies. Otherwise **all** marks are clean negative squares, the mass is constant and saturated, and there are \(N/4\) marks. Section 5 proves that this periodic field has \({\cal F}\le{\cal F}_*-N/25\) for every twist. This bounds the maximum by \({\cal F}_*\). Averaging the four inequalities gives (6).

For physical masses any two saturated corners joined by a compass edge in A237 share a center. More generally, if no corner is mixed in **any** component, overlapping neighborhoods on the original square lattice force every center spin to have the same sign. For a nonconstant center configuration, draw the edges of the original square grid that separate different center spins. They form a nonempty even graph whose incident vertices are mixed. Its shortest possible cycle has four vertices. Hence the total M is at least four. Without center defects, negative fluxes are all clean and occur in even number on each component since every u occurs twice. Equation (6) thus charges at least \(J/4\) in the first case and \(2J/25\) for nonzero flux in the second, measured from the sum of the best flat unprojected energies.

## 5. The exact periodic comparison

A convenient periodic representative has horizontal signs +1. For vertical bonds put
\[
 u_y(x,y)=
 \begin{cases}
 -1& y\ {\rm even},\quad x\bmod4\in\{1,2\},\\
 +1&\text{otherwise}.
 \end{cases}
\]
This gives \(W=-1\) exactly at squares with both lower-left coordinates even. All representatives of these plaquette signs differ by gauge and boundary twists. Changing the uniform mass sign leaves the singular energies unchanged, since conjugation by the bipartite site sign followed by \(A\mapsto-A\) implements it.

Put \(B=-A^2\), \(\langle h\rangle=(2N)^{-1}{\rm Tr}\,h(B)\), and
\[
 p_K(z)=3\left[1-\sum_{j=1}^K w_j(1-z/9)^j\right],\quad
 w_j={\binom{2j}{j}\over (2j-1)4^j}.
\]
Since \(0\le B\le9\), \(p_K\) is an upper bound on \(\sqrt z\). In the flat field \(B\ge1\), so the overestimate is at most
\[
 t_K=3(1-\sum_{j=1}^K w_j)(8/9)^{K+1}.
\]
Closed paths up to length \(2K<\min(L_x,L_y)\) cannot wind. Thus all polynomial traces are independent of the twists. The following integers determine them. They are moments of \(4B\), averaged over both components per vertex.
\[
 h^{\rm flat}_j=\sum_{k=0}^j {j\choose k}{2k\choose k}^2\,2^{2j-k},
 \qquad
 h^{\rm mark}_j={1\over16}
 \sum_{x=0}^3\sum_{y=0}^1\sum_{\alpha=1}^2
       \|(2A)^j e_{x,y,\alpha}\|^2.                              \tag{7}
\]
The first equality uses the constant term of \((1+\cos x)^k\). In the second, propagate integer amplitudes on the infinite lattice from the sixteen possible roots. Equivalently one can close walks in the algebra of Laurent-polynomial matrices of a magnetic cell. The first three flat moments are \(1,12,224\), the marked ones \(1,12,232\). The flux-sensitive four-step turn has \({\rm tr}(T_xT_y T_x^t T_y^t)=-1/4\).

Use \(K=32\) purely as a polynomial degree in an **exact inequality**, with no expansion of the physical exchange. With \(c_j(h)=\sum_{k=0}^j(-1)^k{j\choose k}h_k/36^k\), the [integer certificate](results/phys_moments.json) gives
\[
 { {\cal F}_{\rm flat}-{\cal F}_{\rm mark}\over N}
 \ \ge\ 3\sum_{j=1}^{32} w_j\big[c_j(h^{\rm mark})-c_j(h^{\rm flat})\big]-t_{32}
 \ >\ {40399\over10^6}>{1\over25}.                              \tag{8}
\]
All comparisons are rational. The [builder](scripts/phys_moments.py) records the full integers and the [log](results/phys_moments.log) includes the exact tail and the partial difference. No estimate of a thermodynamic energy by diagonalizing a cluster enters this argument.

## 6. Projection, torus count and scales

In the enlarged representation there is exactly one bond Fock vector for each assignment of u's. The remaining Fock space has one complex fermion per vertex. The only nontrivial product of D's that fixes a link representative on a connected component is the product over the entire component. Let \(P_f=\prod_r(-i c_r d_r)\) be the matter parity. If \(U_x,U_y\) denote the two permutations of sites by one step, reordering the bond Majoranas gives
\[
 \prod_r D_r=\operatorname{sgn}(U_x)\operatorname{sgn}(U_y)
                \left(\prod_{r,\mu}u_{r,\mu}\right)P_f .                \tag{9}
\]
Indeed reordering the 2 and 4 slots gives these two permutation signs. The \(i^{2N}\) from the links cancels the \((-1)^N\) from \(\prod_r Q_r\) relative to \(P_f\). Orbit averaging is injective on the subspace satisfying (9) with value +1 and zero on the other parity. There are \(2^{N+1}\) orbits with \(2^{N-1}\) allowed matter states each, accounting for all \(4^N\) states of a component at fixed centers. No additional identification relates the two components of A237.

On an even-by-even rectangular torus the two permutation signs are positive. Both flat Wilson signs also contribute positive total product because each seam is even. Thus **even** matter parity is required in each flat component. At \(m>2\) the vacuum is even by continuation to the empty atomic limit (\(Q=2n-1\)). Decreasing m to 1, the only zero of (3) occurs at \(m=2,\ k=(\pi,\pi)\), a single complex mode in the periodic-periodic sector. Continuing to \(-1\) also crosses \((0,\pi),(\pi,0)\) at zero, both periodic-periodic. Each self-inverse momentum crossing reverses the parity. The three twisted sectors survive for either mass sign. Periodic-periodic needs at least one occupation of cost \(2J\). Neutral excitations preserving an allowed vacuum parity cost at least \(4J\).

For a component of size \(N\) the total spread of all four flat vacuum energies at fixed sign is at most \(2JN\sqrt5(4/5)^L\). Expand \(\sqrt{\lambda}\) about 5 in powers of \(1-\lambda/5\). In (3) at unit mass the nth power has Fourier support of degree at most n **in each coordinate**. All twists agree on the terms of degrees below L. The sum of the absolute binomial weights for positive degrees is one and \(|1-\lambda/5|\le4/5\). This proves the bound, also when one period is a multiple of L. Adding over components gives \(B_L\) in §1. The common reference energy \(-J\sum{\cal F}_*\) need not itself pass projection for this argument. Every surviving vacuum lies within \(B_L\) of it, while every other physical state costs at least \(2J/25\) above it by (6) and (9). In fact antiperiodic-antiperiodic maximizes the flat sum. On each line of fixed transverse momentum the energy has the form \(\sqrt{a+b\cos k}\) with \(a>|b|\). All nonzero even Fourier harmonics are negative for \(b\ne0\), by the signs of the even binomial terms. For even length, antiperiodicity flips exactly the odd multiples of the length among the surviving harmonics. Some lines have \(b\ne0\). Apply this in both directions. There is one such lowest vacuum per orientation on the finite untwisted torus.

**An interval in the two physical couplings.** Set \(\rho=4g/J\). For \(|\rho-1|\le 1/100\), the saturation mass is \(\rho\). In the mass proof the curvature stays above \(1/6\) since \((2+(101/100)^2)^3<36\). One can use a reward \(3/50\) per mixed vertex since \(\rho^2/16>3/50\). Changing the saturated mass shifts \({\cal F}/N\) for *every* fixed link field by at most \(|\rho-1|\) by the trace norm triangle inequality. Hence the periodic advantage is still greater than \(1/50\), and the same proof gives the clean-flux reward \(1/50\). The flat energies are in \([99/100,301/100]\), so \(5/6\) replaces \(4/5\) in the width bound. For \(L\ge120\) divisible by four the width is below \(J/500\) and the band gap exceeds \(19J/500\). This is an interval within the exactly soluble family. There is no appeal to a frustration-free stability theorem for this chiral Hamiltonian.

## 7. What identifies the anyons

### Deconfinement and locality

The lower bound in (6) does not by itself establish deconfinement. For a fixed uniform sign, put \(C=I+A^2/9\), so \(0\le C\le I\) even with arbitrary flux. On a basis vector rooted at a site far from negative plaquettes, diagonal moments of C through order h agree with the flat ones if the radius-\(2h\) patch is contractible and contains no negative plaquette. Gauge the patch flat to see this. For larger orders, each diagonal moment is at most the hth moment, which is at most \((8/9)^h\) by the flat gap. The binomial series of §5 therefore bounds the **local** difference of the diagonal entries of \(\sqrt{-A^2}\) from flat by \(3(8/9)^h\). Take h to be the floor of one eighth of the smaller of L and the distance to the nearest corner of a negative plaquette, with h zero allowed. Summing the exponential tails over the lattice costs at most a constant times the number of negative plaquettes plus \(O(N(8/9)^{L/8})\). Enforcing (9) costs at most one extra occupation per component, bounded by \(6J\). Thus a separated pair has a bounded energy cost independent of the length of its connecting cut. Branch cuts can be moved by local gauge changes. A physical \(i b_j c\) changes the sign of one bond and supplies a matter Majorana at its endpoint. Products realize the usual open cuts.

Within one orientation, local observations in the flat vacuum cannot distinguish the three surviving Wilson sectors in the large-size limit. Expand on a fixed disk in even Clifford monomials. A change of u's that preserves all fluxes and is supported in the disk is a gauge change there, after enlarging the disk by a collar. Terms leaving different plaquette signs have zero vacuum matrix elements. A different flat holonomy cannot be reached this way. After the local gauge change, the remaining expectations are finite Wick polynomials of entries of the flat covariance and the local link signs. One can put the Wilson seams outside the disk. The covariance uses \(A(-A^2)^{-1/2}\) up to the convention for the sign. The binomial series around 5 converges exponentially on \([1,9]\), and terms of range less than the distance to the seam coincide. This proves exponential local indistinguishability at fixed support. The opposite center orientation is locally distinguishable.

There is also a thermodynamic local gap statement at \(g=J/4\). Take a sequence of exact lowest antiperiodic-antiperiodic vacua with fixed center sign. For any fixed local observable O the other flat sectors have vanishing matrix elements to it once the torus is large enough. Changing the entire center orientation is also impossible on that support. Thus applying O and removing its expectation leaves a vector orthogonal to the whole low band. Its excitation energy is at least \(2J/25\) times its norm squared, since the reference energy itself passes projection. For any limiting state \(\omega\),
\[
 \omega(O^\dagger[H,O])\ \ge\ {2J\over25}
   \left(\omega(O^\dagger O)-|\omega(O)|^2\right).
\]
Only finitely many bonds enter the commutator. This local inequality concerns a fixed magnetic vacuum and does not use a system-size estimate of a bulk energy density.

### Reduction to ordinary gauging

There are two points to check before invoking the free-fermion anyon result.

1. **Remove the center spins in a selected vacuum.** Select orientation \(s=\pm1\) by a longitudinal term \(-h s\sum_p Z_p\), for instance \(h=J\). This does not change any state inside the selected low band. Replace each \(Z_p\) in the exchange continuously by \((1-t)Z_p+ts\) for \(0\le t\le1\). Aligned centers give exactly the same Hamiltonian throughout. Every other center sector pays at least \(2h\) while its matter energy is bounded below by the flat reference by the zero-reward version of §4. This path has a uniform band gap. At the endpoint the centers are pinned product spins and the sheets are independent even as Hamiltonians. Equivalently one can work directly in the aligned sector. This argument avoids treating the symmetry-breaking degeneracy as an extra topological particle.

2. **Check the gauging, including the auxiliary bond modes.** Introduce a gauge Pauli \(\ell_e\) for this proof only. Start with the six Majoranas per corner and conventional Gauss law \(D_i\prod_{e\ni i}\ell^x_e=+1\), since D is total on-site fermion parity. Put \(\ell^z\) in place of u in (2) and add decoupled gauged dimer terms \(-\Lambda C_e\) with \(C_e=u_e\ell_e^z\) and \(\Lambda=2J\). They all commute with Gauss and the gauged hopping. The commuting even rotations
\[
 V=\prod_e\exp[(\pi/4)C_e\ell_e^x]
\]
preserve Gauss, send \(\ell^x_e\) to \(C_e\) by conjugation, and commute with matter bilinears. In the inverse transform \(\ell^z_e\) becomes \(u_e\ell_e^x\). Thus the \(C_e=+1\) sector is locally unitarily equivalent to the original spin model with product \(\ell^x=+1\) and the constraint \(D_i=1\). The rotations can be scheduled in a bounded number of disjoint matchings. In the original gauged coordinates a wrong dimer can be flipped by \(\ell^x_e\), preserving Gauss, at a hopping cost at most \(2J\) while gaining \(2\Lambda\). Applying that operation on all wrong dimers bounds the energy above the correct vacuum by at least \(2(\Lambda-J)\) per defect. These local heavy excitations add no low band or extra gauge field. The ungauged b dimers have zero Chern number, being a product of isolated bond modes. Their weak lattice invariants need not be discarded when studying crystalline defects. No dimer penalty or extra gauge spin occurs in (1).

This gives a local map of the Hilbert space and the cuts to parity gauging of an invertible Gaussian state, with independent Gauss laws on distinct sheets. The charge and flux sectors are the usual ones. Static u's in the enlarged formalism do not remove the physical operators that create or transport them.

### Index and braided data

Orient the sheet by \((a,b)\) and use \((2\pi i)^{-1}\int{\rm tr}\,P\,dP\wedge dP\) for the projector onto negative energies of \(iA(k)\). Then
\[
 P=\tfrac12(1+\widehat v\cdot\boldsymbol\sigma),\qquad
 v=(\sin k_x,m+\cos k_x+\cos k_y,\sin k_y).
\]
At the positive y pole in the target sphere the preimages are those of the four sine zeros for which the middle component is positive. Each counted zero contributes \(-\cos k_x\cos k_y\). At \(m=1\) the contributions are \(-1,+1,+1\), and at \(m=-1\) there is only \(-1\). Hence \(\nu=s\). Reversing orientation conjugates all the data.

**Physical classification input.** Use [Kitaev, Ann. Phys. 321 (2006)](refs/r2_kitaev.pdf), especially (54), §§7–10, Table 1 and App. C. For deconfined parity gauging of a two-dimensional gapped invertible class-D band, an odd index gives an unpaired Majorana at a parity flux, \(\sigma^2=1+f\), and \(\theta_\sigma=\exp(i\pi\nu/8)\). The gauge charge f is a fermion and has monodromy −1 with the flux. Equivalently the parity-gauged invertible theory is a minimal modular extension of the fermion sector with dimension four, with chiral central charge \(\nu/2\) modulo eight. The flux spin then also follows from Gauss–Milgram. This is where the established parity-gauging and bulk–edge correspondence enter. The derivation above checks the microscopic input including the full parity projection and bounded vortex separation cost. We do not infer an associator from a torus dimension, or turn a category consistency check into a proof of emergence.

For \(\nu=\pm1\) the Frobenius–Schur indicator is +1 and the unitary gauge of Table 1 is particularly simple. Use \(1,f,\sigma\), \(f^2=1,\ f\sigma=\sigma\), with all objects self-dual. The nontrivial associators are
\[
 F^{\sigma\sigma\sigma}_\sigma=2^{-1/2}
 \begin{pmatrix}1&1\\1&-1\end{pmatrix},\qquad
 F^{f\sigma f}_\sigma=F^{\sigma f\sigma}_f=-1
\]
in channel order \(1,f\). All other admissible scalar entries are one. For \(z=e^{i\pi/8}\),
\[
 R^{ff}_1=-1,\quad R^{f\sigma}_\sigma=R^{\sigma f}_\sigma=z^{-4\nu},
 \qquad R^{\sigma\sigma}_1=z^{-\nu},\qquad R^{\sigma\sigma}_f=z^{3\nu}.
\]
Braids with the unit are trivial. Independent sheets have componentwise fusion and multiply these coefficients. In A237 the particle \((\sigma,\sigma)\) squares to \(11+1f+f1+ff\). There are four invertibles, four particles of dimension \(\sqrt2\), and one of dimension two. Global FP dimension is **16**, rank **9**, \(c_-=\nu\) modulo eight. This is chiral Ising times **the same** chiral Ising, distinct from the nonchiral Ising double. The product contains no fusion multiplicities. Its two independent noninvertible generators already exclude a single sixteenfold theory times pointed data, whose simple dimensions can only be one or \(\sqrt2\).

The full [positive](results/phys_plus.spec.json) and [negative](results/phys_minus.spec.json) braided tables have 100 positive fusion entries, 1,296 F entries and 100 R entries each. The [frozen verifier](results/phys_category.log) proves both pentagons and hexagons in the sense of a complete N/F/R test, including duality and invertibility. A240 uses the Deligne square of the corresponding rank-nine table by the exact product decomposition. Its FP dimension is 256, rank 81 and \(c_-=2\nu\) modulo eight. This is still L1. No independent rank-81 verifier run is claimed.

## 8. Translation, a closed twist and four components

A237 has two cosets of the moving lattice. Their Wilson operators are physical loops with disjoint corner supports. A primitive translation sends the first set of operators to the second. It therefore permutes the two Ising factors. A center flip changes the masses at four corners by \(\pm1/2\) in J units and never changes the endpoints of a hopping. Even a domain wall does not implement a permutation gauge field (A238).

**A239.** To test the exchange, choose coset representatives \(t_0=0,t_1=(1,0)\) and coordinates \(t_j+xa+yb\), \(0\le x,y<L\). At the seam only, redirect the a bond from \((j,L-1,y)\) to \((1-j,0,y)\). Keep the same pair axes, strengths, b bonds and physical center spins. This is a boundary modification by a bounded displacement. It implements a closed sheet-exchange twist of the mobile sector. It is not necessary to assume a symmetry of an arbitrary center-spin background. The change of variables \(X=x+jL\) gives exactly one \(2L\times L\) component. Reflection applies for independent masses on this rectangle. The mixed-vertex count still uses the unchanged physical center lattice. Equation (9) now supplies **one** parity projection. Thus there are three low states per orientation, with the same band bound. The two spectra at opposite uniform signs are related by the bipartite mass reversal and the same parity test. This proves a closed twist response. Neither isolated defect-core energies nor endpoint braiding are being inferred.

**A240.** With step two in both directions the four sheets are labelled by the two coordinate parities. A lattice translation flips its own bit and the quarter-turn of §2 swaps the bits. The group on sheets is
\[
  (\mathbb Z_2\times\mathbb Z_2)\rtimes\mathbb Z_2
        \cong D_8
\]
of order eight, since the swap conjugates one flip into the other. For example, it permutes the four distinct elementary \(\sigma\) fluxes within the same chiral state. This is a non-Abelian **space-symmetry action** on an L1 liquid, with an Abelian static sign gauge. It does not give the double of the dihedral group.

A useful stronger boundary test works for both geometries. A seam with any fixed permutation \(\pi\) of the coset labels, using representatives in \(\{0,1\}^2\), gives one \(pL\times L\) rectangle per length-p cycle, with universal reward and parity bounds. The low count per orientation is \(3^{\#\mathrm{cycles}(\pi)}\). This is an explicit rewiring, even for permutations outside the spatial symmetry group. For the 24 possible A240 seams, six give 3 states, eleven give 9, six give 27, and one gives 81. The [geometry test](results/phys_geometry.log) constructs the graphs independently in physical square coordinates.

## 9. Verification and limits

Run **/bin/zsh scripts/phys_run.zsh** from this directory. It sources the supplied environment, invokes its Python with bytecode generation off, and measures jobs individually. Network access is unnecessary for the proof replay. The main workflow can check the [unit cell](results/phys_model.json) without using the walk builder.

| Test | What is checked |
|---|---|
| [Physical operators](scripts/phys_local.py) · [output](results/phys_local.log) | Reads the pair file. Starts again from six Jordan–Wigner matrices and solves for a quartet intertwiner. Checks both moving bond signs in the full two-site Clifford algebra, the dimer rotation, symmetries, gap identity and Chern degrees. Checks (4) on two heterogeneous cylinders as polynomial identities and (9) by slot reordering and rational Pfaffian signs at both masses on \(4\times4,8\times4\). |
| [Tiling and twists](scripts/phys_geometry.py) · [output](results/phys_geometry.log) | Tests the reflected labels and rewards as multisets of formal local functions for four shapes and all four offsets, including both seams. Enumerates the \(2^{16}\) small classical spin patterns for the minimum mixed count. Constructs the physical quotient graphs and rewires the boundary. |
| [Independent Laurent calculation](scripts/phys_laurent.py) · [output](results/phys_laurent.log) | Uses **horizontal** signs and a \(2\times4\) magnetic cell. Computes the Laurent determinant by Newton identities through degree 16, then higher traces by the characteristic recurrence. The constant terms reproduce all 66 integer moments from (7). Checks (8), both finite-size thresholds and the interval margins using rationals. |
| [Complete category verification](scripts/phys_category.py) · [output](results/phys_category.log) | Generates and verifies both complete rank-nine inputs with the frozen autoTQFT Python backend. |
| [Independent data reader](scripts/phys_data.py) · [output](results/phys_data.log) | Reconstructs the printed formulas in \(\mathbb Q[z]/(z^8+1)\) and tests all 1,089 associator blocks per sign for unitarity, balancing and twists, \(S^2=I\), dimensions and Gauss phases. |

The small instances check algebraic steps in the all-size proof. We use no energy diagonalization, empirical band integration or numerical phase search. A second measured run [reproduced all twelve files](results/phys_reproduced.log) against the [first-run digests](results/phys_reproduce.sha256). Resource measurements and the literature search scope are in the [audit](NOVELTY_PHYS.md).

**Scope of the contribution.** The candidate contribution is a two-site physical cell with a shared mass selected by the exchange itself, a proof controlling arbitrary static backgrounds, and a closed permutation response. The square Γ representation, ordinary chiral parity gauging, products, flux reflection and permutation twists have substantial precedents. A237 is reducible in a fixed ordered vacuum. There is no interacting escape from weak integrality, intrinsic permutation gauging, general classification of all small-cell Majorana magnets, or L2 result. No stability theorem against arbitrary perturbations is used or asserted. The nearest open microscopic question is whether a transverse field on the central spins leaves a uniform gap in a nonzero field interval. It destroys the conserved-spin comparison. For a stronger foundational standard than the one requested, the separate open step here is a stand-alone operator-algebraic proof of the gauged odd-band category without taking the Kitaev correspondence as input.

