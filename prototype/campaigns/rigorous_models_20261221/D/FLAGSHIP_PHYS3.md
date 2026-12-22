# One or two Majorana islands per cell

## 1. What survives the physical filter

D165 uses one hexon and just two directed compass bonds and a field. D168 couples a second hexon through **one** ring operator, a product of four individual two-Majorana parities on distinct boxes. An entire toric code on the second array acquires its excitation energies from the vacuum energy of the first. There is no bare stabilizer penalty. It is important that a flipped stabilizer changes a mass on a chiral sheet. In particular one family of flips changes **both** sheets.

| Model | Hexons | Pair contacts | Four-box contacts | Field | Static weak links in D169 | Order in the indicated orientation |
|---|---:|---:|---:|---:|---:|---|
| [D165](results/r10/d165.json) | 1 | 2 | 0 | 1 | 3 probes + 4 paths | Ising ⊠ Ising |
| [D168](results/r10/d168.json) | 2 | 2 | 3 | 1 | 8 probes + 16 paths | Ising ⊠ Ising ⊠ toric code |

The two directed pairs expand to five parity monomials. The three D168 rings all have positive coefficient and the same terminal operators up to relabelling Majorana ends. Each is one monomial. D156/D158 used a difference-current product and a traceful swap with three edge flips. They **fail** this one-operator test as also observed by [REF5](../REF5/REFEREE_D156.md). Nothing here restores their dihedral order under that restriction.

**Theorem for the autonomous finite-level models.** Let \(J>0\), use a \(2L\times L\) rectangular torus of primitive cells, \(4\mid L\). Put \(r=9\) for D165 and \(r=36\) for D168. With \(\rho\) as in (1)–(2), the following bounds hold on the full physical space, including all flux sectors. Eigenvalues count multiplicity starting at one.

| Interval | Sizes | \((E_r-E_1)/J\) less than | \((E_{r+1}-E_r)/J\) greater than |
|---|---|---|---|
| \(5/8\le\rho\le11/8\) | \(L\ge52\) | \(32L^2(11/16)^L< 1/2000\) | \(149/2000\) |
| \(\rho=1\) | \(L\ge52\) | \(32L^2(1/2)^L< 10^{-9}\) | \(99/1000\) |

The proof uses an exact Majorana solution on two connected components and a polynomial inequality with rational coefficients. The polynomial degree is unrelated to perturbation order. The result is **R0/L1 by a product**, with the identification of the chiral anyons at the usual Kitaev parity-gauging standard. A particle of dimension two excludes a single sixteenfold theory times pointed factors. There is no irreducible non-Abelian gauge group or L2 claim. The microscopic hardware projection has separate assumptions in §6.

[Prior art](NOVELTY_PHYS.md#round-10--operator-types-and-charged-boxes) was checked first. In particular [A234/A237](../A/FLAGSHIP_PHYS.md) supply the chiral quartet, choice of two components, parity argument and reflection method. D165 is an implementation of that idea. The changes worth testing are the way a complete toric-code sector is selected in D168, the wider uniform interval, and the literal parity paths. The last section treats the separate parafermion question.

## 2. Hamiltonian

Let \(e=(1,0), f=(0,1)\) in primitive coordinates. Each physical island is a floating superconducting hexon of three topological wire segments with six Majorana ends. Write \(i\gamma_1\cdots\gamma_6=+1\) in its charge valley. The even operators restricted to that sector act on precisely four states. Operators on distinct islands commute. On the first island C use \((b_1,b_2,b_3,b_4,c,d)\) in that order, and set
\[
 Q=i c d,\quad P_1=i b_1 c,\quad P_2=i b_2 d,\quad
 P_3=i b_3(c-d)/\sqrt2,\quad P_4=i b_4(c+d)/\sqrt2 .
\]
The last two are unit Majorana axes. In the physical parity basis the pair coefficients have only the rational factors \(-1,-1/2,+1/2\). Equal weights within the second pair give the displayed normalization. An internal matter rotation by \(-\pi/4\) together with the signed permutation of the b axes, \(1\mapsto3,2\mapsto4,3\mapsto-2,4\mapsto1\), interchanges the bond axes on each component. No physical irrational amplitude has to be set.

Use
\[
 H_{165}=-J\sum_p(P_{1,p}P_{2,p+2e}+P_{3,p}P_{4,p+f})
               +\rho J\sum_p Q_p .                                      \tag{1}
\]
The displacement by two is essential. With unit steps in both directions this would have one Ising factor. Here even and odd first coordinates give independent square graphs and translation by e interchanges them. This record counts a physical primitive cell, not an entire orbit of the sheet permutation.

For D168 use one additional hexon T at every p. Number its Majoranas \((a_x,a_y,a_z,h_x,h_y,h_z)\). The two spins L and R have axes \(-ia_\beta a_\gamma,-ih_\beta h_\gamma\) for cyclic \((\alpha,\beta,\gamma)\). Their same-axis product is \(-ia_\alpha h_\alpha\) in the fixed parity sector. Thus even a simultaneous XX or ZZ on this box uses **one** Majorana bilinear. Put
\[
 A_p=(X_LX_R)_p X_{L,p+e} X_{R,p+f},\qquad
 B_p=(Z_LZ_R)_p Z_{L,p-f} Z_{R,p-e}.
\]
Spin L at p lives on the edge from \(p-e\) to p and R on the edge from \(p-f\) to p. The operators are the star at p and the boundary of the square with upper-right corner p. This also realizes the staggered horizontal packing of a checkerboard of X and Z plaquettes. In particular, the two contacts on T at a common endpoint are one four-level site. Now take \(g=\rho J/4\) and
\[
 H_{168}=-J\sum_p(P_{1,p}P_{2,p+2e}+P_{3,p}P_{4,p+f})
       +g\sum_p Q_p(1+A_p+B_p+A_{p+e}).                                 \tag{2}
\]
The normalized pair, onsite field and ring use two strengths. The expanded signed coefficients are \(-J,-J/2,+J/2,+g\). A shared star occurs with two **different** C terminals. The largest displacement on the list is two cells along e, with a possible additional transverse offset on the third ring. There is no pump. One can omit T altogether to get (1) with the same positive-sector mass.

All T checks commute by their overlaps of zero or two spin edges and are integrals of (2). On N cells the only relations are \(\prod A=\prod B=1\), by connectivity of the graph and dual graph. The X and Z row ranks are each \(N-1\). Every allowed sign assignment has four states by Pauli trace. At given signs the coefficient of \(JQ_p\) is
\[
 m_p=\rho(1+A_p+B_p+A_{p+e})/4\in\{\rho,\rho/2,0,-\rho/2\}.
\]
A reversed check forces \(|m_p|\le\rho/2\) at its own p even when the other checks are reversed. There are at least two such p in any nonempty syndrome since violations in each family have even parity. The one-site field in (2) removes the competing uniformly negative saturated mass.

The [independent contact test](scripts/check_d10_contacts.py) reconstructs the Clifford words, counts the ranks on 32 cells, and checks the signs, the two components and their global parities directly from the physical files. [Output](results/r10/check_d10_contacts.log).

### Is the coupling just a change of on-site basis?

![Two components and the twelve terminals of the three D168 rings](results/r10/layout.png)

The [vector drawing](results/r10/layout.svg) shows incidence. A crossing without a dot has no contact. Each row at right is one simultaneous interaction.

Equation (1) is a product Hamiltonian on two sublattices. Equation (2) does not split into independent systems by refactoring each site separately. To see this, take normalized partial traces to extract the component traceless on each site of a given support and identity elsewhere. Each nonzero connected pair or ring component has tensor rank one. The three triples of T sites at fixed C are distinct. In a decomposition into independent systems, traceless contributions from different systems have orthogonal local operator spaces at every participant. Two such contributions on one support would have rank at least two after flattening at one site. Hence each support belongs to a single system.

At C each \(P_j\) anticommutes with Q. At T the two-spin X factor anticommutes with both single Z factors and vice versa with X and Z interchanged. The individual X and Z on each spin also anticommute. Thus all incidences at either site have to belong together. The star at p joins C at p and \(p-e\) through identical T factors. With the vertical exchange this connects the two sheets and the entire graph. The T factors generate both Pauli algebras. At C, multiplying a P by Q rotates its matter line to the perpendicular, so one obtains all \(i b_j c\) and hence the full four-state algebra. No spectator is left. This proves a statement about the **microscopic contacts**. The phase nevertheless splits along a gapped path.

## 3. Complete sector reduction

The following argument gives the details of the [A234 reduction](../A/FLAGSHIP_PHYS.md#2-physical-algebra-and-exact-solution) needed here. Work in units of J. At fixed T signs take one of the two \(L\times L\) components with \(n=L^2\) C sites. Use a local frame with directions \(x=2e,y=f\). In the enlarged six-Majorana algebra put
\[
 u_{p,x}=i b_{1,p} b_{2,p+x},\qquad u_{p,y}=i b_{3,p} b_{4,p+y}.
\]
These disjoint dimers give commuting signs. They commute with the enlarged Hamiltonian. The on-site parity \(D_p=i b_{1,p} b_{2,p} b_{3,p} b_{4,p} c_p d_p\) reverses the four incident signs and both matter operators. Only orbit data such as square products and Wilson loops are physical. Define
\[
 E=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\quad S_x=\begin{pmatrix}0&1\\1&0\end{pmatrix},
 \quad S_y=\operatorname{diag}(1,-1),\quad T_j=(S_j+E)/2 .
\]
With \(\chi_p=(c_p,d_p)^t\), the antisymmetric matrix K giving \(H/J=(i/2)\chi^t K\chi\) has blocks
\[
 K_{pp}=m_pE,\qquad K_{p,p+j}=u_{p,j} T_j,\qquad K_{p+j,p}=-u_{p,j}T_j^t.     \tag{3}
\]
Indeed \(-P_{1,p}P_{2,p+x}=i u_{p,x}c_pd_{p+x}\) and the y block is the outer product of the two rotated lines. Each direction on its own matches orthogonal matter lines into dimers, so \(\|K\|\le 2+\rho\). The unrestricted energy is \(-F(K)=-\tfrac12\operatorname{Tr}\sqrt{-K^2}\). Each skew pair of frequency \(s\) costs \(2s\) to occupy.

A sign configuration fixes one bond Fock state. On a connected graph just the global product of the D's stabilizes those signs. Reordering the second and fourth bond slots to their partners gives
\[
 \prod_p D_p=\operatorname{sgn}(U_x)\operatorname{sgn}(U_y)
        \Big(\prod_{p,j}u_{p,j}\Big)\prod_p(-ic_p d_p),                      \tag{4}
\]
where \(U_x,U_y\) are unsigned shifts. Keep the +1 subspace of (4), then average over the orbit. Distinct orbit sign words are orthogonal, so this averaging loses no other states. There are \(2^{n+1}\) orbits with \(2^{n-1}\) allowed matter states each, giving \(4^n\) as required. The two components have **separate** conditions (4). The T register supplies its own fourfold multiplicity for each allowed sign assignment, already counted in §2. This prescription also solves nonflat sectors, including zero frequencies, by a parity restriction on the free Fock space.

For flat u and constant mass m the four sign orbits are the two choices of periodicity in each direction. The symbol and its squared frequency are
\[
 K(k)=i\sin k_x S_x+i\sin k_y S_y+(m+\cos k_x+\cos k_y)E,
\quad \lambda_m=\sin^2 k_x+\sin^2 k_y+(m+\cos k_x+\cos k_y)^2.         \tag{5}
\]
The latter is affine separately in each cosine. At \(m=\rho\) it lies in \([(5/8)^2,(27/8)^2]\) throughout the interval. The flat sign product and the two permutation signs in (4) are positive by even L. At \(m>2\) the matter vacuum is even by contraction to isolated positive mass dimers. Lowering m to \(\rho\) crosses just \((\pi,\pi)\) at 2 on the doubly periodic grid. The real two-mode block there changes sign once. Thus the vacuum on that grid requires an occupation after projection. The other **three** vacua pass. This parity calculation alone would not select flat u.

## 4. A quantitative comparison for arbitrary mass and flux

Call a square negative if the product of its four stored forward u signs is negative. Let M count sites of \(|m|\le\rho/2\), and G count negative squares with all four masses \(+\rho\). Let \(F_*\) be the largest unrestricted F over flat twists at \(+\rho\). For masses from §2 we prove
\[
 F(K)+\delta(M+G)\le F_*,\qquad
 \delta=3/80\quad\text{or}\quad 1/20\text{ at }\rho=1.              \tag{6}
\]
First allow masses independently in the given finite set. This enlargement avoids any reflection assumption about the physical T lattice.

### Reflection and local prices

For \(s>0\), cut between two columns and on the opposite seam, or analogously between rows. Gauge the forward signs on the seams to + on the left-to-right cut and − on the returning cut, using distinct boundary sites. Reflect the second half, conjugating its matter planes by \(S_\mu\) normal to the cut. The identities
\[
 S_\mu E S_\mu=-E,\quad S_\mu T_\mu^t S_\mu=T_\mu,\quad
 S_\mu T_\perp S_\mu=-T_\perp
\]
make the diagonal blocks of \(sI+K\) equal to \(B=sI+K_l\) and \(C^t=(sI+K_r)^t\) with reflected data in the same left coordinates. The off-diagonal blocks are \(D,-D\), with D positive semidefinite since its nonzero blocks are the projections \(T_\mu S_\mu,T_\mu^t S_\mu\). In a common orthogonal diagonal frame for D, Schur and Cauchy–Binet give
\[
 \det(sI+K)=\sum_{|I|=|J|} d_I d_J
 [\det B\det (B^{-1})_{I,J}][\det C\det (C^{-1})_{I,J}],
\]
where \(d_I\) is the product of the corresponding entries of D. Cauchy–Schwarz bounds this by the geometric mean of the determinants for the two reflected doubles. Seam plaquettes in the doubles are positive and masses on opposite sides match. Allow the resulting Wilson twists. Integrating the log after subtracting \(2n\log s\) gives \(\pi F\), by integrating \(\log(1+a^2/s^2)\) for each skew pair. Thus F is at most the arithmetic mean of the two doubled values.

The [independent seam test](scripts/check_d10_seams.py) constructs the reflected tori in the original coordinates and uses exact integer determinants at two frequencies on an eight-by-eight component. It tests flat twists, the marked pattern, mixed masses and curved signs at both reflection axes. All [64 comparisons](results/r10/check_d10_seams.log) obey the inequality, 48 strictly. This checks the seam conventions outside the claimed size range.

First maximize \(F+\delta M\). Among maximizers minimize the total number of negative squares plus unequal mass neighbors. A cut through any defect removes it in the mean while copying the site reward exactly. Both doubles would maximize and one would have a smaller secondary count. It remains to treat flat uniform masses. At each fixed twist let \(h(m)\) be the grid mean of \(\sqrt{\lambda_m}\), an even function by a half-period shift. For \(S=\sin^2 k_x+\sin^2 k_y\), the grid averages satisfy \(\overline S=1,\ \overline{S\lambda_m}=2+m^2\) by the low Fourier harmonics. Jensen with weights S gives
\[
 h''(m)\ge\overline{S\lambda_m^{-3/2}}\ge (2+m^2)^{-3/2}.
\]
At \(S=0\) use the convex absolute value, including any upward cusp. Integrating twice from evenness gives
\(h(\rho)-h(m)\ge 3\rho^2/[8(2+\rho^2)^{3/2}]\)
for \(|m|\le\rho/2\). This lower bound increases up to \(\rho=2\). It exceeds \(3/80\) already at \(5/8\), and \(1/20\) at 1. With zero reward the proof gives \(F\le F_*\) also for any prescribed masses in \([-\rho,\rho]\) by enlarging to their finite set and the two endpoints.

Now mark the internal square of every disjoint two-by-two block of sites. Maximize \(F+\delta M+4\delta G_{\rm marked}\) using only cuts between blocks. Use block labels consisting of the four masses and internal square sign, reversing the local x and y coordinates in alternating block columns and rows respectively. Since \(4\mid L\), reflection preserves this convention. Minimize the number of unmarked negative squares plus unequal neighboring labels among maximizers. The same mean argument eliminates both kinds of defects since every unmarked square crosses an available cut. Thus either no marked reward remains or the field is precisely uniform \(+\rho\) with one negative square per block. In that case the following bound costs at least \(n\delta\). Averaging over the four translations of the tiling proves (6). This follows the [A237 chessboard argument](../A/FLAGSHIP_PHYS.md#4-a-simultaneous-bound-on-mass-disorder-and-fluxes), with different interpolation and tail estimates.

### Integer walks and interpolation between seven rational masses

Use horizontal signs + and vertical signs − just for even y with x mod four equal to 1 or 2. This gives the specified marked pattern. All other representatives differ by gauge and twists. Set \(B=-K^2\) and use normalized trace \(\langle\cdot\rangle=\operatorname{Tr}(\cdot)/(2n)\). At \(m=j/8,\ 5\le j\le11\), put \(R=2+m,\ Z=I-B/R^2\). For \(k=48\), \(w_i=\binom{2i}{i}/((2i-1)4^i)\), use
\[
 p=R(1-\sum_{i=1}^k w_i Z^i),\qquad
 0\le p-\sqrt B\le R(1-\sum_{i=1}^k w_i)Z^k .
\]
This uses \(0\le Z\le I\) and the positive weights in the square-root expansion. The **flat** normalized trace of the last power gives the only tail to subtract from \(\langle p\rangle_{\rm flat}-\langle p\rangle_{\rm marked}\). No estimate of a marked spectral gap is needed.

All moments of \(64B\) through degree 48 are twist-independent already at \(L>48\). Indeed \(T_j^2=(T_j^t)^2=0\) on both axes. Two steps in the same signed direction vanish for every background, so B has range one in each coordinate. A product of 48 such blocks cannot wind at the sizes in §1. The check also bounds the support of every propagated column by this rule. The [builder](scripts/d10_window.py) takes a flat Laurent constant term and sums squared integer amplitudes of \((8K)^i\) at the origin in a horizontal gauge. The sum over both root components is invariant under reflection about the middle of marked columns and rows and translations by two, which relate all roots locally. The [independent test](scripts/check_d10_window.py) uses a vertical gauge, **all eight** roots of its magnetic cell, flat walks, and successive moment differences in place of the binomial transform. [Fractions](results/r10/moments.json) · [Audit](results/r10/check_d10_window.log).

| j | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lower bound on \(10^6(F_{\rm flat}-F_{\rm marked})/n\), rounded down | 49894 | 52102 | 52881 | 52262 | 50211 | 46623 | 41493 |

For successive nodes the marked normalized trace norm is convex in m. On each fixed flat grid \(h''\le 1/\sqrt{\min\lambda_m}\le8/5\) since \(S\le\lambda_m\). Thus the advantage is bounded below by the chord of the two lower bounds minus \((8/5)(1/8)^2/8=1/320\). This exceeds \(3/80\) everywhere. The argument is uniform over distinct twists for the two traces. In particular the range-one property of B makes the unit-mass entry valid at L=52.

## 5. Band gap and order

### Bounding the winding contribution

On the full mass interval write \(q=11/16\), or \(q=1/2\) specifically at unit mass. Equation (5) places \(\sqrt{\lambda_\rho}\) between \(2(1-q)\) and \(2(1+q)\). For any such squared energy set
\[
 \lambda=4(1+q^2+2q\cos t),\qquad
 S_{L-1}(z)=\sum_{j=0}^{L-1}{1/2\choose j}(qz)^j .
\]
On \(|z|=1\) the tail from \((1+qz)^{1/2}\) is at most \(q^L\), because the absolute coefficients at positive orders sum to one. Both the sum and truncation have modulus at most two. Thus
\[
 \left|\sqrt\lambda-2 |S_{L-1}(e^{it})|^2\right|\le 8q^L.
\]
The approximation is a polynomial of degree at most \(L-1\) in \(\cos t\), hence in \(\lambda\). By (5) it has Fourier degree less than L separately in each momentum. The four twist grids give the very same sum for this polynomial. The unrestricted energy spread on two components combined is therefore at most \(J b_L,\ b_L=32L^2 q^L\). The inequalities in §1 follow at L=52 by rational arithmetic, then by the decreasing size ratio. This estimate also bounds the distance to the best unrestricted flat vacuum even if the latter fails the parity test.

### Projection and comparison path

Use minus the sum of the two \(F_*\)'s as reference. At all positive checks and flat signs just \(3^2\) of the flat matter vacua pass (4). Each of these is a single state on C at fixed holonomies, tensored in D168 with a four-dimensional toric vacuum. All lie within \(b_L\) of the reference. Other occupations in a flat saturated background cost at least \(2(5/8)\). A nonempty T syndrome has at least two mixed sites. With no mixed sites a nonempty C flux set has at least two negative squares on one component, by the product relation. Apply (6) to both components **before** projecting. Every competing energy is at least \(2\delta\) above reference, so the separation from the band top is at least \(J(2\delta-b_L)\). This proves both assertions in §1.

In D168, first turn on \(J\sum_p[(1-A_p)+(1-B_p)]/2\) as a comparison term. It is a sum of commuting costs that vanishes identically in the band. Then replace each A and B in the mass by its convex interpolation to 1, keeping the comparison term fixed. The vacuum sees no change. A different syndrome costs at least 2 in these units, and the zero-reward version of the comparison still applies to its masses. The endpoint is (1) and an ordinary square toric code. The small spectral width does not close the gap on either segment. This local uniformly gapped path proves the product identification and rules out assigning extra intrinsic anyons to the conditional masses.

### Why these are two Ising theories

For a fixed sheet this is parity gauging of a class-D invertible band. For explicit bookkeeping, as in [A237 §7](../A/FLAGSHIP_PHYS.md#reduction-to-ordinary-gauging), add link qubits only in a comparison. Use ordinary gauge constraints \(D_p\prod_{l\ni p}\ell_l^x=1\), hopping with \(\ell_l^z\), and gauged bond dimers \(-2J C_l\), \(C_l=u_l\ell_l^z\). The commuting even gates \(\exp[(\pi/4)C_l\ell_l^x]\) preserve Gauss, send \(\ell^x_l\) to \(C_l\), and leave matter bilinears unchanged. In the inverse frame \(\ell^z_l\) becomes \(u_l\ell_l^x\). Freezing \(C_l=1\) thus gives precisely our spin Hamiltonian and product link ancillas. A wrong dimer can be repaired by \(\ell_l^x\) at a hopping cost at most \(2J\) and dimer gain \(4J\). Repairing all of them excludes other low sectors. Ungauged bond dimers have zero Chern number.

For completeness, the static fluxes are deconfined. For a configuration with a fixed number d of negative squares in the saturated background, consider \(Z=I+K^2/(2+\rho)^2\) on one component. It lies between 0 and I, and in the flat case has norm at most \(1-(5/27)^2<1\). At a root a distance r from any defect, the diagonal moments through \(h=\lfloor\min(r,L)/8\rfloor\) agree with a flat background by gauge fixing on a disk. All later diagonal moments are bounded by the hth by positivity. In the square-root series of §4 the tail at this root is consequently exponentially small in h even in the defective field. Summing over shells bounds the change of energy by \(O(Jd)+O(JL^2 e^{-cL})\) with a positive constant c. Restoring parity costs at most one occupation per component. The cut joining two sign defects can be moved by gauge transformations, and an even \(i b_j c\) on an endpoint changes its incident bond sign and supplies a matter Majorana. A T string likewise affects only its endpoint checks and the bounded set of fields they touch. Flat holonomies are locally indistinguishable in the limit. Expand a fixed disk operator in even Majorana monomials. Terms changing flux are killed by the vacuum compression. Flux-preserving changes within a disk are local gauge changes. The remaining Gaussian covariance uses \(K(-K^2)^{-1/2}\), exponentially approximable by local polynomials in a flat gapped background, so winding dependence of its Wick products vanishes exponentially. The toric factor has the usual exact disk property.

Orient by \((x,y)\) and take the negative-band projector of \(iK\). Its sphere map is the normalization of
\((\sin k_x,\rho+\cos k_x+\cos k_y,\sin k_y)\).
At the positive second-axis pole the preimages with positive mass have local degrees \(-1,+1,+1\), since the sign is \(-\cos k_x\cos k_y\). Thus \(\nu=+1\) throughout. By [Kitaev 2006](https://arxiv.org/abs/cond-mat/0506438), §§7–10, Table 1 and Appendix C, deconfined parity gauging gives one Ising theory with fermion f and \(\sigma^2=1+f,\ f\sigma=\sigma,\ \theta_\sigma=e^{i\pi/8}\). The two independent parity constraints give the Deligne square. Spatial reflection conjugates the answer. Translation by e exchanges the two Ising factors. It does not gauge their exchange. This uses the physical gauged-band correspondence at Kitaev's level, with no independent operator-algebra construction of all infinite-plane sectors.

The toric factor has simple labels \((a,b)\in\mathbb F_2^2\), trivial associator and braiding \((-1)^{bc}\) with \((c,d)\). D165 has rank 9 and global FP dimension 16. D168 has rank 36 and global FP dimension 64. Both have \(c_-=1\bmod8\). In both, \((\sigma,\sigma)\) times the spectator vacuum has dimension two. Its square splits into four invertibles. [The verifier driver](scripts/d10_categories.py) checks every coordinate of [A's positive Ising square](results/r10/ising2.spec.json) against the single-factor gauge, generates [the toric table](results/r10/toric.spec.json), and runs the frozen braided verifier on both. Both are [PROVED](results/r10/d10_categories.log) with trivial transparent subcategories. The rank-36 answer follows by the tensor-product theorem, with no rank-36 backend run. The consistency tests and the physical identification play different roles.

## 6. D169 · A static contact layout and its assumptions

Use charge-fixed proximitized nanowire islands as in [Sagi et al.](https://arxiv.org/abs/1806.03304). The ingredients are a single-electron parity bridge between two ends on **one** island, local gapped pickup oscillators, mutual inductive flux addition and static offsets. A coherent path and its reverse give a term proportional to \(i\gamma_j\gamma_k\) times a sine of the path phase, since the endpoint product is anti-Hermitian and no charge is left on another island. A fixed bias gives a field. A flux from another box gives a compass pair. A balanced sum with three other fluxes gives the ring. The parity-sensitive amplitudes and longitudinal readout have precedents in [Plugge et al.](https://arxiv.org/abs/1609.01697) and [Grimsmo–Smith](https://arxiv.org/abs/1809.07776). This is an ideal circuit proposal. In particular it assumes coherent parallel paths on the same two ends, screening of unwanted paths, gapped independent local modes, controlled mutual inductances and negligible stray splittings or poisoning.

Here are the actual taps. On C abbreviate \(i b_j c,i b_j d\) by \(jc,jd\). In an arm a “source” means a direct parity multiplying a sine of the pickup phases. Use a common active arm magnitude \(E_b\). Static winding signs include the sign of the source. [D165](results/r10/d165.json) and [D168](results/r10/d168.json) list every sine and the target operator table.

| Use | Source | Pickups on other boxes | Paths |
|---|---|---|---:|
| x | \(-1c\), meaning minus the parity \(i b_1 c\) | \(2d\) at \(p+2e\) | 1 |
| y | \(-3c,+3d\) | two fluxes added within each sine, \(4c,4d\) at \(p+f\) | 2 |
| Field | Q | static phase | 1 |
| One ring | XX or ZZ at the central T | Q and the two outer T single-spin parities of the same axis | 4 |

In the last row use precisely the same identity for each of the three rings, with its own indicated taps,
\[
 -\sum_{s,t=\pm1} st\,P\sin(u+s v+t w)
             =4P\sin u\sin v\sin w.
\]
It holds before projection and removes the lower products. On C the three probes for \(2d,4c,4d\) are joined by a Q probe only for D168. On T the four probes are \(X_L,X_R,Z_L,Z_R\). The products XX and ZZ are read directly. Hence **seven** weak links in D165 and **24** in D168 including one bridge per probe. There are respectively three or six topological wire segments and six or twelve ends. The four-path allocation counts four actual tunnelling paths per ring. It does not count passive transformers, offsets, capacitors, ground connections, filtering, or the means of creating the islands as weak links. If one path needs several junctions the device count rises accordingly.

### Simultaneous port calibration

This calculation sharpens the conservative calibration of [D156 §2](FLAGSHIP_PHYS2.md#explicit-simultaneous-read-amplitudes) for at most four probes. It concerns compression to the isolated **local** multiplet. For \(m\le4\) pickups with parities \(P_j\), use units of their common oscillator frequency and
\[
 h=N-\tau A,\quad N=\sum a_j^\dagger a_j,\quad A=\sum P_j\sin q_j,\quad
 q_j=a_j+a_j^\dagger,\qquad \tau=1/16 .
\]
The bottom multiplet is separated by at least \(1-2m\tau\). Combine any box Pauli with reflections of exactly those modes whose parity anticommutes with it. These symmetries preserve h and realize the Pauli algebra irreducibly on the four lowest states by continuity from zero. Thus those states stay exactly degenerate. In the intertwining frame a compressed parity is a scalar times itself. An oscillator function with a specified reflection character compresses to the unique matching Pauli times a real coefficient when Hermitian. For a sine of a sum of two pickups, only the two individual odd characters occur. The decomposition into sine times cosine and cosine times sine excludes a mixed character even when the two parities anticommute.

For the gain bound take an unnormalized low vector with unit vacuum component p, odd part o and excited even part a in total oscillator parity. Its energy \(\epsilon\le0\). The vacuum projection is invertible by the excited-block lower bound. From \(\|Ap\|^2\le m/2\), and number inverses bounded by 1 on odd and 1/2 on excited even, one gets
\[
 \|o\|\le {\tau\sqrt2\over1-(4\tau)^2/2}<3/32,\quad
 \|a\|\le 2\tau\|o\|<3/256,\quad
 |\epsilon|\le\tau\sqrt2\|o\|<9/1000 .
\]
Thus excited weight is below \(1/100\) and any direct parity has compression factor \(m_P>49/50\). For norm-one total-odd reads the deviation from the two leading vacuum cross terms is bounded by
\[
 2\tau(3|\epsilon|/2+4\|a\|)+2\|o\|\|a\|+3\tau/100<3/250 .
\]
The first term bounds twice the error in \(o\simeq\tau N^+Ap\) by the resolvent identity, the last accounts for normalization. Testing all p also bounds each Pauli coefficient.

For a sine with participation vector u the leading coefficient of pickup j is
\[
 2\tau e^{-(1+|u|^2)/2}\sum_{k>0,\ k\text{ odd}} u_j^k/(k\,k!).
\]
This follows from the oscillator exponential matrix element from the vacuum to k and the reduced number inverse. A single pickup varied to 1 reaches more than \(1/22-3/250>1/32\) by \(e<11/4\). On the square of two participations between 0 and 1/2, the j coefficient vanishes on its zero face and exceeds \(1/44-3/250\) on its far face. With the source attenuation this still exceeds \(1/128\). By the two-dimensional intermediate value theorem (Poincaré–Miranda) both target coefficients can be set simultaneously. No symmetry assumption on the relative distortion by the x pickup is needed.

Set \(J/E_b=1/64\) for D165, \(1/4096\) for D168. The x target is \(J/E_b\), the two y targets per source are each \(J/(2E_b)\) after direct attenuation. The field is a single offset sine. The ring has available coefficient up to at least \(4(49/50)(1/32)^3 E_b>(11/32)J\) for D168, by continuity of the three independent gains. Common gains suffice by interchanging X and Z on T. The [checker](results/r10/check_d10_contacts.log) verifies the rational inequalities and the complete symbolic cancellation of unwanted arms. The probes have a separate bridge strength \(\tau\) times their frequency. Impedances, participation ratios, branch offsets and the charge gaps are extra device parameters. The four-coupling count refers to the autonomous box Hamiltonian.

**Weakest step.** These bounds are for the ideal arm compression. Finite loading excites the pickup modes. No quantitative allowable loading, relative arm error or operating temperature is derived here. The explicit window is in the couplings of (1) and (2). At the two calibrations even its uniform lower bounds translate only to \(149 E_b/(2000\cdot64)\) and \(149 E_b/(2000\cdot4096)\) before loading. A simultaneous low-noise realization of the pickups remains the device question. No high-order gadget, external clock or uncontrolled term occurs in the stated finite-level Hamiltonian.

## 7. Parafermion boxes

### Physical input and the charge selection rule

The intended ternary platform is the \(\nu=2/3\) trench with alternating pairing and backscattering in [Mong et al.](https://arxiv.org/abs/1307.4403). Use four \(\mathbb Z_3\) ends per floating box, fixed total fractional charge modulo a Cooper pair, one qutrit per box. Assume a well-separated ternary sector, no extra parity doublet, and a fixed background topological sector. The external Hall fluid is a physical premise of the device. Counting its own anyons as order created by the contacts would be incorrect. In [Snizhko–Egger–Gefen](https://arxiv.org/abs/1704.03241) the literal Laughlin two-domain example at \(\nu=1/3\) instead gives six states per charge, so cannot simply be substituted.

Take \(\omega=e^{2\pi i/3}\), \(\alpha_i^3=1,\ \alpha_i\alpha_j=\omega\alpha_j\alpha_i\) for \(i<j\). For ordered exponents v and w the commutation exponent is \(\sum_{i<j}(v_iw_j-v_jw_i)\). Neutral words have zero total exponent. Their radical is spanned by \((1,-1,1,-1)\), the fixed total charge. The quotient is a two-dimensional symplectic space over \(\mathbb F_3\). This gives the qutrit Weyl algebra. Choose phases so that the bilinears with vectors \(e_2-e_1,e_3-e_2,e_1-e_3\) act as
\[
 Z|j\rangle=\omega^j|j\rangle,\qquad X|j\rangle=|j+1\rangle,
 \qquad Y=X^{-1}Z^{-1}.
\]
This is an on-box assertion. A charged end operator by itself has no matrix element within a single charge valley. A transfer between two islands changes both charges. Thus its first-order projection vanishes. A backtrack at the same ends is scalar. Two different routes can already produce \(\alpha_i^\dagger\alpha_j\) at one end and the complementary neutral bilinear at the other. In a two-path contact, the two time orders of that transfer and the return give the sum of inverse virtual charge costs, weighted by the complex product of the path amplitudes and their ordering phases, with the overall negative resolvent sign. Gates set the tunnelling magnitudes and fluxes set the phases. These are the natural neutral compass axes tested below. Achieving a chosen orientation assumes independent choice of ports and conjugate paths. An array with uncontrolled edge strings need not have these pair operators.

### D172. One path per charged bond

Here is a device-level obstruction **before** assuming a neutral exchange. Take a square array of charge-fixed qutrits with one port per compass direction in cyclic E,N,W,S order, one path per edge of magnitude t, no intervening spectator Wilson operators, and scalar virtual charging cost \(U_c\sum n_p^2\) for deviations in integer units of the transferred fractional charge. Take opposite transfers to be adjoints. Assume path words reorder up to static cube-root phases, and that a closed circuit reduces up to such a phase to its neutral endpoint bilinears. The integer n's refer to virtual charges, not additional retained states. A rotor array with its whole charge ladder as local states would itself fail P.

For a return the integer current is divergence free. On a simple square lattice without short winding, every word through length four either reduces to backtracks or circulates once around a square. Repeated bonds and fourth-order folds are scalar, since returning on the same path in either direction gives the identity up to reordering. If \(C_1,\ldots,C_4\) are the oriented transfer operators ordered around a square, fix one reference product and let \(\omega^{b(\pi)}\) be the scalar for reordering the time word to it. The coefficient of that product is
\[
 -{t^4 e^{i\Phi}\over 16U_c^3}
 \left(2\sum_{\pi\ {\rm adjacent}}\omega^{b(\pi)}
       +\sum_{\pi\ {\rm opposite}}\omega^{b(\pi)}\right),                   \tag{7}
\]
with reverse circulation its adjoint. Here \(\Phi\) includes the Peierls phase. Costs after steps one and three are \(2U_c\), and after two steps are \(2U_c\) for adjacent and \(4U_c\) for opposite edges. There are 16 and 8 orders. The bracket cannot vanish. A positive combination of cube roots is zero only with equal counts, and the total weight is 40. With trivial ordering phases this gives \(-5t^4 e^{i\Phi}/(2U_c^3)\). The [enumeration](results/r10/d10_para.log) includes all \(3^6\) assignments of pairwise scalar reorderings, a superset of the physical choices.

The four corner vectors in cyclic order are \(e_2-e_1,e_3-e_2,e_4-e_3,e_1-e_4\). Modulo the radical they are \(u,v,-u,-v\) with pairing one. Thus the projected word is a phase times
\(U_0 V_1 U_2^\dagger V_3^\dagger\), \(UV=\omega VU\). All translates commute. Diagonally shared factors are collinear and the two symplectic pairings on a side cancel. This is the ternary Wen operator. With a compatible uniquely preferred eigenphase it is the ternary toric code as described below. At a tie or incompatible twist the check energies alone need not define a unique gapped topological vacuum sector. They still do not give the claimed Fibonacci resonance. The argument allows arbitrary common flux in (7). Multiple routes on one bond, inequivalent paths through other degrees of freedom, non-scalar denominators and noncentral string algebra are outside it. Compare the related \(\mathbb Z_{2m}\) tile derivation in [Burrello–van Heck–Cobanera](https://arxiv.org/abs/1302.4560), §IV A, (44)–(49).

### D173. Two neutral qutrits per cell

For an autonomous neutral pair candidate take a honeycomb array with strong z dimers \((A_i,B_i)\), weak bonds \((A_i,B_{i+x})\) and \((A_i,B_{i+y})\), respectively x and y. One exchange on each geometric bond uses the corresponding bilinear at each of its two boxes. The two strengths are \(U/3,t\). The model tests these exchanges as the physical couplings, with no additional claim of order four in the charged tunnelling that could engineer them. Write
\[
 H_0={U\over3}\sum_i(2-Z_{A_i}Z_{B_i}-Z_{A_i}^\dagger Z_{B_i}^\dagger),\quad
 V=-t\sum_i(X_{A_i}X_{B_{i+x}}+Y_{A_i}Y_{B_{i+y}}+\mathrm{h.c.}).
\]
The aligned basis is \(|a,-a\rangle\), with one violated dimer costing U. Use logical X and Z in the label a and write \(D=X^{-1}Z^{-1}\). For successive vertices \(0=i,1=i+x,2=i+x+y,3=i+y\) put
\[
 W_i=Z_0^{-1}D_1 Z_2 D_3^\dagger .
\]
On the aligned manifold of n dimers the complete expansion through order four, dropping no scalars, is
\[
 \boxed{H_{\rm eff}^{[4]}=-n\left({2t^2\over U}+{t^3\over U^2}+{t^4\over U^3}\right)I
        -{t^4\over U^3}\sum_i(\omega W_i+\omega^{-1}W_i^\dagger).}       \tag{8}
\]
This fixes phases and normalization for a particular convention of the [known anisotropic limit](https://arxiv.org/abs/1405.1780). The central phase in (8) matters when specifying the preferred eigenvalue.

Here are details of the cluster calculation. Each hop changes the sum on the two dimers by +1 on x or −1 on y, with signs reversed for its adjoint. At a leaf the total must be zero modulo three. Thus through length four a return is a repeated-edge process or a closing square. A repeated triple along one edge is allowed for a qutrit. Both orientations give scalars since the hopping words cube to I. For each edge the second and third coefficients are \(-1,-1/2\) in powers of t and U. At fourth order the projected second-order return is scalar, and the positive folded contribution is \(1/2\) per ordered edge pair including equality. Indeed the positive inverse-squared return gives \(2/2^2\), the other factor has magnitude \(2/2\). Unfolded paths omit earlier returns. The following local numbers include folds.

| Fourth-order word | Coefficient | Bulk count per dimer |
|---|---:|---:|
| One edge repeated | \(1/4\) | 2 |
| Two edges meeting at the same physical end | \(7/12\) | 2 |
| Two edges touching opposite ends of one dimer | \(-2/3\) | 4 |
| Two disjoint edges | 0 | disconnected |

In particular the opposite-end count includes both straight-through continuations. On one open square the scalar is \(5/6\), whereas its bulk density is \(-1\). For a circulation with four forward hops the two possible orders at 0 give a factor differing by \(\omega^{-1}\), and similarly at 2. One direct way to verify the coefficient is to start at \((a,b,c,d)\). The final labels are \((a,b-1,c,d+1)\). The phase relative to the positive W matrix element is \(\omega^{j}\) with
\[
 j=-1-[X\text{ at 0 precedes }Y]-[X\text{ at 2 precedes }Y]
 \pmod 3 ,
\]
since Y acts on label l with phase \(\omega^{-l}\), and W acts with phase \(\omega^{1-a-b+c+d}\). The 24 phases sum to \(6\omega\). The eight orders with opposite edges first sum to \(4(1+\omega^{-1})=-4\omega\). Thus the weighted amplitude is \(-10\omega/8+4\omega/16=-\omega\). Reverse hopping gives the adjoint. These counts use ordinary tensor-product qutrits throughout.

The code in (7) and (8) is particularly transparent on even square tori. Take \(U=Z^{-1},V=D\) for the two corner axes in (8), temporarily using U as an operator. On even vertices send these Weyl generators to \((Z,X)\) and on odd vertices to \((X^{-1},Z)\). These automorphisms preserve the commutator and are implemented by on-site basis changes. Even squares now have four Z powers with signs \(+,+,-,-\) in corner order and odd squares have four X powers with signs \(-,+,+,-\). They are oriented plaquette and star checks on the rotated square lattice with spins on its edges. One relation per color leaves two logical qutrits on a torus. For (8) take both periods divisible by six, so the preferred \(W_i=\omega^{-1}\) obeys both relations and can be shifted to 1 by a Pauli word. Violations cost \(3t^4/U^3\) per wrong check at this order. Crossing electric and magnetic strings gives the Weyl phase, the untwisted \(D(\mathbb Z_3)\) fixed point with nine Abelian sectors.

[The first calculation](scripts/d10_para.py) keeps the full Weyl label and coefficients in \(\mathbb Q[\omega]\) for each ordered word. [Its output](results/r10/d10_para.log) records the returns. [The independent calculation](scripts/check_d10_para.py) propagates all 81 aligned columns through the actual eight qutrit labels, checks the two straight cases separately, counts neutral port characters and finds rank 34 on 36 sites. [Output](results/r10/check_d10_para.log). These are finite-order identities. No R1 stability claim about the whole qutrit phase diagram follows. In particular the gapless-chain starting point of the coupled-wire proposal has no isolated tensor-product cluster band with a size-independent denominator to which this expansion could be applied.

### D174–175. Scope beyond the two geometries

There is an additional arithmetic obstruction when the couplings after removing an overall scale are rational or cyclotomic, or more generally lie in a finite number field on which complex conjugation commutes with every embedding. It applies to both explicit clock choices above at commensurate strengths. Roots of unity alone do not supply the required **unitary** fusion probabilities. This is an application of the earlier [B85 theorem](../B/FLAGSHIP_SYMMETRIC.md#finite-cluster-obstruction).

Every embedding keeps a Hermitian matrix Hermitian. Adjoining eigenvalues therefore only adjoins totally real elements, and a spectral projector is obtained by polynomial interpolation over the distinct eigenvalues. Reduced inverses, orthogonal projections, and finite-order Hermitian Schrieffer–Wolff recursions preserve this property. Nonzero singular values and positive normalization roots used to choose orthonormal frames have real conjugates by positivity of every conjugated Gram matrix. For two orthogonal tests P and R obtained this way, every conjugate of every eigenvalue of PRP must lie in \([0,1]\). Extend the embedding to the entry and eigenvalue fields and apply it to the characteristic equation. This is invariant under a simultaneous basis change. A Fibonacci or SU(2)₃ test on three dimension-\(\varphi\) particles projecting on alternate vacuum pairs would have eigenvalue \(\varphi^{-2}\) by the normalized cup overlap \(1/d\). Its other conjugate is \(\varphi^2>1\).

A separate two-region check uses only a state. In the standard unitary vacuum with duplicated edge labels on the theta graph, the two vertices have common triple \((a,b,c)\) and squared Schmidt weights
\[
 p_{abc}=N_{ab}^c\, d_a d_b d_c/(\sum_i d_i^2)^2 .
\]
Indeed the normalized trivalent theta evaluation has modulus \(\sqrt{d_a d_b d_c}\) on an admissible triple, and summing over c with the dimension equation normalizes the weights. This specifies the cut and its tensor convention. For SU(2)₃ take labels \(0,1,2,3\) with dimensions \(1,\varphi,\varphi,1\), and for Fibonacci restrict to \(0,2\). The triple 222 occurs once. Its weights are \(\varphi/20\) and \(\varphi/5\) respectively, with a negative conjugate. A conjugated rank-one spectral projector remains positive, as does its partial trace, contradicting either weight. This excludes exact preparation as that spectral line even up to arbitrary independent unitaries on the two sides and pure product ancillas. The [test](results/r10/check_d10_para.log) evaluates the restricted and unrestricted fusion sums exactly.

This last argument assumes the indicated cut. A unitary crossing it could change the Schmidt spectrum. [B63–65](../B/FLAGSHIP_NATIVE.md#a-test-using-just-the-ground-space) give a stronger annulus argument for doubled Fibonacci fixed points. None of these tests forbids a phase related by a quasi-local gapped continuation, an interacting critical-wire limit, or a different solvable model lacking those exact finite-cluster selectors. Physical tunnelling with noncyclotomic ratios or extra dynamical edges also needs a separate analysis. The smallest unresolved L2 step for the trench proposal is to supply a controlled gapped parent or a uniform neutral gap and topological identification for the coupled interacting chains. I have no L2 or R2 claim for that regime.

## 8. Reproduction

Run from D. The wrapper sources the private environment, invokes the configured interpreter with bytecode disabled and uses one foreground job at a time.

~~~sh
zsh scripts/d10_run.zsh d10_sites check_d10_contacts d10_window check_d10_window check_d10_seams
zsh scripts/d10_run.zsh d10_categories d10_para check_d10_para
zsh scripts/d10_run.zsh d10_layout check_d10_release
~~~

Each script writes its measurements to the matching file in [results/r10](results/r10/). Darwin's time utility reports a denied kern.clockrate query after execution. The wrapper checks the actual interpreter success marker, and [budget.py](scripts/budget.py) records peak self RSS and elapsed time. No numerical diagonalization or sampling is used.

The [serial replay](results/r10/replay.log) covers both models, the diagram and the independent tests. The [release check](results/r10/check_d10_release.log) counted 17 cards. The longest proof job took under seven seconds in this replay and the largest reported Python peak was under 120 MB. The [digest file](results/r10/checked.sha256) covers 22 inputs, scripts and generated data files. The literature logs include failed requests as noted in [the comparison](NOVELTY_PHYS.md#round-10--operator-types-and-charged-boxes).
