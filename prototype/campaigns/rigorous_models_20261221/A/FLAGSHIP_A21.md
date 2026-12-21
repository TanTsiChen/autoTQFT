# A21. A tetrahedral double, with a 17-site rational version

**Recommended version.** [A66 in §6](#6-round-4-the-17-site-double-and-a-paired-star-bound) uses 17 sites, Gaussian-rational entries, two-body interactions with grouped positivity and full gap at least \(J/1\,119\,353\). The earlier specification below provides its common data program.

The gauge action at a neighboring vertex can detect the rotational part of a flux even though the readout tests only one binary component. This removes an entire loop from A21. The shorter walk A53 has 18 sites per square and every microscopic coefficient can be chosen in \(\mathbb Q(i)\). The complex phases then require only rational coefficients of the two Hermitian transition quadratures.

**Result.** For either walk below the full tensor-product Hamiltonian is a sum of one- and two-body couplings with a positive grouped decomposition. It has an exact zero space of torus rank 14, the phase \(\operatorname{Rep}D(A_4)\), and a uniform gap. Using the stated bounds, the 20-site A21 has gap at least \(J/4\,704\,524\), the 18-site A53 at least \(J/4\,904\,028\). These are conservative lower bounds. There is no large-coupling limit and no solution of the general interacting clock spectrum.

## 1. Data and static interactions

Use periodic squares, both periods at least 10. Orient edges east and north. A site of dimension four and a separate site of dimension three on each edge record a word \(X\in V=\mathbb F_2^2\) and \(r\in\mathbb Z_3\). Write \(0,1,2,3\) for the words, with addition by bitwise xor. Let \(R\) act by \(1\to2\to3\to1\), fixing zero. A right coordinate pair \((X,r)\) represents the permutation \(z\mapsto R^r(z+X)\). Hence
\[
 (X,r)(Y,s)=(R^{-s}X+Y,r+s),\qquad (X,r)^{-1}=(R^r X,-r).
\]
These twelve even permutations constitute \(A_4\). For base vertex \(i\), denote the outgoing east and north edges by \(h,n\), incoming west and south by \(w,d\), and the opposite vertical and horizontal edges by \(u,v\), respectively. The northeast plaquette has flux \(huv^{-1}n^{-1}\). Denote a star action by \(G_i(g)\), left multiplication by \(g\) on outgoing and right multiplication by \(g^{-1}\) on incoming edges.

**Clock and charging.** Use a four-level reservation site per ordered triangle \((i,i+e_x,i+e_x+e_y)\), free or owned by one member. The triples of centers using a horizontal edge and a vertical edge are translates of \((0,e_x,-e_y)\) and \((0,e_y,-e_x)\). Their pair differences lie in \(\{\pm e_x,\pm e_y,\pm(e_x+e_y)\}\). Every conflicting pair shares a reservation. Use a clock of \(q=15\) four-level sites for A21, \(q=13\) for A53. Site \(j=0,\ldots,q-1\) has vacancy \(\emptyset\) and labels \(3j,3j+1,3j+2\). The physical Hamiltonian is \(J>0\) times the sum over all cells of the following terms. For the three roles let \(o_\ell\) be the corresponding ownership indicators, \(l_\ell=1,2,4\), and \(d_{\ell j}\) the occupied-level projector on site \(j\) with label at least \(l_\ell\). Let \(n_j\) project onto any occupied state of \(j\). Add
\[
 1-\sum_j n_j+2\sum_{j<k}n_j n_k+
 \sum_\ell\Big(o_\ell+\sum_j d_{\ell j}-2\sum_j o_\ell d_{\ell j}
       +2\sum_{j<k}d_{\ell j}d_{\ell k}\Big).
\]
These are the square of the excess number over one and the three squared ownership differences. The four-pair replacement A47 of [the Fibonacci write-up §7](FLAGSHIP_A23.md) also works on the tree with both returns discarded for the mismatch estimate.

**Bonds.** On every step \(a\to b\) put
\[
 r^2|a\rangle\langle a|+|b\rangle\langle b|
 -r(|b\rangle\langle a|\otimes V+\mathrm{h.c.}).
\]
Here \(r\) is a ratio, unrelated to the edge trits. On the stem \(0\to1\to2\to3\to4\) take \(r=1/3,V=1\). For the three steps ending at \(l_\ell\) the labels mean joint states (source, free) and (destination, owner \(\ell\)). For \(2\to3\), all other intersite transfers and returns, they mean (source, vacant) and (vacant, destination) on those sites. No term acts on other joint states of those pairs. After the stem use ratio one, and \(V=1\) for intersite transfers and returns.

* From the anchor at 4 take \(4\to5\), then transfers \(3j-1\to 3j\) and both same-site steps \(3j\to3j+1\to3j+2\) for \(2\le j\le9\). This is the open branch with 17 data steps ending at 29.
* Another branch departs by \(4\to30\), follows consecutive labels to 38 and returns \(38\to4\). Its six same-site steps have literal single-site permutations on the listed data wires, in order \(r_h\gets r_h+1,\ r_n\gets r_n+1,\ r_w\gets r_w-1,\ X_w\gets RX_w,\ r_d\gets r_d-1,\ X_d\gets RX_d\). There is no frame update on this loop. Its holonomy is \(U_i=G_i(R)\).
* **A21 only.** Take \(4\to39\), consecutive labels to 44, then \(44\to4\). Use literal diagonal data matrices \(\omega^{r_h},\omega^{r_u},\omega^{-r_n},\omega^{-r_v}\) on its four same-site steps, \(\omega=\exp(2\pi i/3)\). Its holonomy \(C_i\) measures the trit sum. **A53 deletes this branch**, with no replacement.

**Open data steps.** Every entry denotes a control projector \(P\) on one wire and an involution \(B\) on a second. Initially all wire frames \(W=1\). For each such same-site clock step with control \(c\), target \(k\), use
\[
 V=\alpha\big(W_c(1-2P)W_c^\dagger+iW_k B W_k^\dagger\big),\quad
 W_c\gets W_c(1-P+iP),\quad W_k\gets W_k(1+iB)/\sqrt2 .
\]
Take \(\alpha=1/\sqrt2\) for the original convention or \((1+i)/2\) for the rational one. These choices differ by on-site clock phases accumulated along the open branch. Do not rephase a closed return independently of its path. Each off-diagonal summand touches the clock site and **one** data site. The scalar diagonals occur just once. The label is unitary and in the updated frames implements the desired controlled \(B\), up to the scalar phase, by setting \(P=0,1\).

1. Rotate \(X_h\) by \(R^{r_h}\), then \(X_n\) by \(R^{r_n}\). Each rotation takes three steps. On nonzero vector levels indexed as \(1+j,\ j\in\mathbb Z_3\), let \(s_a:j\mapsto a-j\), fixing the zero vector. Apply \(s_0\) if the controlling trit is nonzero, \(s_1\) if it equals one, \(s_2\) if it equals two. Write \(H,N\) for the rotated \(X_h,X_n\).
2. Xor the low bit of \(H\) into the low bit of \(X_w,X_d,N\), in that order. These are three controlled flips of levels \(0\leftrightarrow1,2\leftrightarrow3\).
3. Xor \(X_v\) into \(X_u\) by low, then high, bit controls. The high flip exchanges \(0\leftrightarrow2,1\leftrightarrow3\). Rotate the result by \(R^{r_u}\) as above. These are five steps.
4. For \(j=1,2\), controlled by \(r_h=j\), swap \(2\leftrightarrow R^{-j}2\) on \(X_u\). Then xor its low bit into that of \(N\). These are the last three steps.
5. At label 29 add the two terms \(|29\rangle\langle29|\otimes W_k(1-Q_k)W_k^\dagger\), once with \(Q_h=(1+\mathrm{flip}_{\rm low})/2\) on \(X_h\) and once with \(Q_n\) projecting onto levels \(0,2\) of \(X_n\).

No further bonds or tests are used. With the rational phase convention all conjugations cancel square-root normalizations in pairs. Thus A53 is exactly Gaussian rational. In A21 the primitive character is fixed up to inversion by taking a faithful one-dimensional character of \(C_3\). The gauge representation, group average and this interpretation are design assumptions. The A53 result needs no primitive cubic phase.

## 2. The data conditions and the missing trit test

Let \(T_i=G_i(z\mapsto z+1)\), and let \(\ell\) be the low bit. In the left chart \(H,N\) the translation flips both low bits, and it flips them on the two incoming right words. The three xor steps reduce this to the single flip on \(H\). The final swap rules recover precisely the low bit of another \(R^{r_h}\) on the workspace, since 2 is the unique nonzero element in \(\ker\ell\). The two pulled failures are \((1-T_i)/2\) and the diagonal indicator \(D_i\) of the nonzero bit
\[
 \ell(Y),\qquad
 Y=R^{r_h}X_h+R^{r_n}X_n+R^{r_h+r_u}(X_u+X_v).
\]
Write \(A_i=|G|^{-1}\sum_g G_i(g)\) and \(B_i=[hu=nv]\), with \(G=A_4\). These commute on the entire unconstrained data space, including across cells, by the commuting left and right actions and covariance of flatness. Let \(P_i=A_i B_i\), \(E=\sum_i(1-P_i)\).

With \(\partial=r_h+r_u-r_n-r_v\), if \(\partial=0\) then \(Y=(hu)(0)+(nv)(0)\). The two maps have the same linear part, so \(Y=0\) is precisely flatness on that sector. At the base, rotation sends \(Y\) to \(RY\), and translation leaves \(Y\) invariant. The three low-bit tests of a nonzero \(Y\) fail twice. The two star generators generate all of \(A_4\).

For A21 put
\[
 S_i=(1-T_i)/2+D_i+(1-U_i)^\dagger(1-U_i)+(1-C_i)^\dagger(1-C_i).
\]
The preceding argument gives \(\ker S_i=\operatorname{ran}P_i\). For a vector write \(u=\|(1-U_i)\psi\|,\ t=\|(1-T_i)\psi\|\). The three rotations and nine \(U_i^j T_i U_i^k\), with exponents \(0,\pm1\), exhaust the group. Average squared displacements and divide by two to obtain
\[
 \langle1-A_i\rangle\le(9t^2+24tu+22u^2)/24
 \le t^2+2u^2 .
\]
The last bound uses \(24tu\le12t^2+12u^2\). Also \(\langle1-B_i\rangle\le\|(1-C_i)\psi\|^2/3+5\langle D_i\rangle+4u^2\), by the three rotated tests, using the triangle inequality for the two nontrivial rotations. Consequently \(1-P_i\le16 S_i\), and \(S_i\le10(1-P_i)\) by the common kernel and norms.

**A53.** Now remove the last summand from \(S_i\). A translation by \(p\in V\) at the northwest vertex \(j=i+e_y\) changes \(n\mapsto n p^{-1}\) and \(v\mapsto p v\), writing \(p\) also for its translation. Thus
\[
 Y\longmapsto Y+(R^{r_n}+R^{r_h+r_u-r_v})p.
\]
If \(\partial\ne0\) the coefficient of \(p\) is invertible, since a nontrivial rotation fixes no nonzero word. Exactly two of the four translations then fail the bit check. This also holds after any northwest rotation, which preserves \(\partial\). If \(\partial=0\) but flux is nontrivial, averaging the base rotation fails with probability \(2/3\) even after the northwest gauge action. Flat words always pass. Averaging the diagonal test over independent uniform base and northwest actions \(G_i(g)G_j(k)=Z\) therefore gives \(1-B_i\le 2\,\mathbb E Z^\dagger D_i Z\). This is an operator inequality on the full data space, since these are permutations and diagonal tests.

For general vectors, \(\|D_i Z\psi\|^2\le2\|D_i\psi\|^2+2\|(Z-1)\psi\|^2\), and the last squared displacement averages to \(2\langle1-A_i A_j\rangle\). Hence
\[
 1-B_i\le4D_i+8(1-A_i+1-A_j),\quad
 E\le 4\sum_i D_i+17\sum_i (1-A_i)\le68\sum_i S_i .
\]
Here \(1-A_i\le4(S_i-D_i)\) by the generator estimate. The common kernel thus survives the deletion. A single-cell trit inference without neighboring checks would be false. In particular the argument does not allow the same deletion next to arbitrary missing checks without treating a collar.

## 3. Exact ground space and two gap bounds

Set \(M=45\) for A21, 39 for A53. In the sector of correct numbers and differences use the root paths omitting just the return edges. At each legal position assignment \(\eta\), apply the product \(\mathcal U\) of physical tree transports. Simultaneously active cells have disjoint data, so this is a finite-depth position-controlled unitary, extended by the identity per bad cell. Conjugation reduces the tree to scalar edges, the path tips to the two indicated tests and the return edges to the loop differences. All loop positions and their anchor have equal weights. Define
\[
 \Omega_\eta=Z^{-1/2}\prod_i w_{\eta_i},\qquad
 w_s=3^{-\min(s,4)} ,
\]
with owners fixed uniquely and \(Z\) normalizing over allowed positions. Only the root-to-anchor prefix has nonunit ratios. Then the exact ground space is
\[
 \mathcal U\left(|\Omega\rangle\otimes\operatorname{ran}\prod_i P_i\right).
\]
A data basis for that space is the normalized uniform sums over gauge orbits of flat assignments. Gauge fixing a spanning tree on the torus leaves commuting pairs modulo simultaneous conjugacy. The class centralizers \(A_4,V,C_3,C_3\) have \(4,4,3,3\) conjugacy classes respectively, giving 14 orbits.

For completeness the constants of [the two independent proofs in §4](FLAGSHIP_A23.md) apply with the following substitutions. Both use the complete number and difference sectors, all other positive terms counted once, six conflicting neighbors, and the \(E\) above. Wrong sectors cost at least \(J\) with the original squares. With A47 use \(J/M^2\) for ownership errors at number one. Each loop is closed by one return between equally weighted positions available simultaneously when all neighbors are at root. Its projected energy on the block vacuum is the endpoint probability times the squared holonomy difference. The route argument uses the two paths from any block configuration, each of length at most \(8M\), and the return edge. At most four traversals per charged edge suffice. \(L\) counts two tests and four per loop. Thus with
\[
 \rho=1/9+1/81+1/729+(M-4)/6561,\quad p=1/(6561(1+\rho)^7),
 \quad C=4L(18M+1)/p
\]
the direct-jump lower bound is \(\min((1-\delta)/(2M^2),1/(14aC))\). The heat-bath lower bound is \(\min(\gamma/2,p\gamma/(42La))\), \(\gamma=(1-6\rho)/M^2\). Both positivity conditions hold.

| Walk | \(a,L\) | \(\rho,\delta\) | Direct-jump gap divided by \(J\), rounded down |
|---|---|---|---|
| A21 | \(16,10\) | \(860/6561,2924/6561\) | \(1/112913445125\) |
| A53 | \(68,6\) | \(854/6561,2882/6561\) | \(1/248176911815\) |

The independent heat-bath bound for A21 gives \(1/990245773958\). See [arithmetic](results/r3_bound.json) and [A53](results/r3_a21.log). As in §5 of the Fibonacci specification the auxiliary Hamiltonian consists of the scalar tree alone with number and incidence squares, plus \(E\) unconditionally. Omitting scalar returns in this comparison leaves the very same ground state. The common-kernel interpolation is uniformly gapped, then all scalar ratios can be decreased to zero. This proves the phase path, with no trit constraints postulated on the microscopic states.

An analytical upper bound for either walk is \(6J/6561\). In the conjugated frame multiply a flat, invariant datum by the electric character \(\omega^r\) on a single oriented edge and use the same scalar clock vacuum. It is orthogonal to the invariant subspace because of its nontrivial rotation character at each end. Both bit tests and any trit test still pass. The only costs are the two rotation returns, each with squared character displacement three and endpoint weight at most \(1/6561\). This bounds a Rayleigh quotient exactly. It does not prove this state is an eigenvector.

## 4. Category evidence and stability

This is the untwisted Kitaev model [quant-ph/9707021](https://arxiv.org/abs/quant-ph/9707021) at the end of the path. The combined commuting projector \(A_i B_i\) can be split into the two separate constraints by a gapped convex interpolation. The group multiplication is literal permutation composition without any cocycle phase. The charges are equivariant graded vector spaces, with the usual associator and exchange \(v_g\otimes w\mapsto g w\otimes v_g\), i.e. \(Z(\mathrm{Vec}_{A_4})=\operatorname{Rep}D(A_4)\). A simple is a conjugacy class and a centralizer irrep. Dimensions are \(1^3,3^5,4^6\), where exponents count objects, giving global dimension 144. The electric three-dimensional \(T\) has character \((3,-1,0,0)\) on classes of sizes \(1,3,4,4\), so
\[
 \dim\operatorname{Hom}(T,T\otimes T)=(27-3)/12=2,\qquad
 T^2=1+q+q^2+2T .
\]
Here \(q\) is the electric cubic character. The multiplicity is a fusion-space dimension, independent of the gauge degeneracy of a local charge. This is L1.

[Full data](results/D_A4.spec.json) and [basis](results/D_A4.basis.json) use a generally nonorthonormal homogeneous intertwiner basis. The earlier [construction](scripts/double.py) builds every equivariant splitting by stabilizer orbits and checks spanning and orthogonality. It reconstructs both trees and the graded exchange on every basis vector using the Gram norms. [Results](results/double.log) include 497 nonzero ordered coefficients, 23 equal to two, 62,317 associator and 539 braid entries. The independent [coherence replay](results/r3_pentagon.log) checked 824,233 pentagon rows and 20,113 rows per hexagon over \(\mathbb Q(e^{i\pi/3})\), with strict units. The frozen package validated the complete spec structurally. No native matrix-verifier verdict is claimed. The vector construction and the independent matrix checks are the evidence for the tables. The group and phase argument identifies the category independently.

For [perturbation stability](WALK_STABILITY.md) the needed disk property follows directly. Choose concentric buffered squares smaller than the injectivity radius. All internal faces of the larger disk are flat and all internal stars invariant. Expand an observable on the inner square in edge matrix units \(|x\rangle\langle y|\), taking identities on any extra inner edges. In a flat disk, labels have the form \(g_s^{-1}g_t\) on a directed edge \(s\to t\), unique up to common left multiplication. Two supported fillings with the same outside must agree on transports between boundary vertices through the unchanged connected collar. If a matrix unit cannot admit such a pair its compression vanishes. Otherwise their potentials can be made identical on boundary vertices by the common left choice. They differ by a fixed product of gauge actions at strictly interior vertices, which changes no outside edge. Compression of the unit therefore reduces to the diagonal indicator of \(y\). Averaging that indicator over all stars touching the inner edges, including its boundary vertices within the collar, gives a constant on flat words. Indeed independent uniform right multiplications of the potentials make all their inner values independent uniform, whatever the original assignment. This proves scalar compression for all inner operators, including on superpositions of boundary data. Thus the stability proof applies with rank 14.

## 5. Cost, checks and limits

| Walk | Data | Reservation | Clock | Total | Ordered data steps | Maximum dimension |
|---|---:|---:|---:|---:|---:|---:|
| A21 | 4 | 1 | 15 | 20 | 27 | 4 |
| A53 | 4 | 1 | 13 | 18 | 23 | 4 |

The number clique alone uses 105 or 78 clock pairs. [The A53 file with A44 and A47](results/r3_tetra18.json) has 112 distinct pairs overall, with the signed forward matrices included directly. A programmable superconducting qudit lattice with density interactions and level-selective quadratures is a possible target. No native implementation is demonstrated. Positive group strengths can be varied within fixed positive bounds and the exact kernel stays unchanged. Microscopic translations and number conservation alone do not force the gauge-invariant tests. The general clock spectrum, a full R0 reduction, practical fabrication and optimality of the cell remain open.

The independent [checker](scripts/r3_a21.py) reconstructs the physical terms using [exact matrix and support routines](scripts/r3_terms.py), with no old gate export as input. It recovers all 17 permutations from the framed contacts, checks the translated chart on generators, tests the two flux mechanisms on every plaquette assignment and verifies the neighboring gauge response for all four translations. See [the log](results/r3_a21.log), [A21 coefficients](results/r3_a21_terms.json) and [A53 coefficients](results/r3_a53_terms.json). The coefficient format is given in [A23 §8](FLAGSHIP_A23.md). The extra single-wire rows are permutations listed by image or characters listed by exponents modulo three. The loop return uses the two listed joint states. Run `zsh scripts/r3_run.zsh r3_a21 r2_category pentagon` from here.

For context, Brell–Flammia–Bartlett–Doherty [1011.1942](https://arxiv.org/abs/1011.1942) use perturbative two-body doubles. Ocko–Yoshida [1107.2697](https://arxiv.org/abs/1107.2697), Appendices C–D, already give nonperturbative clock constructions with large triangle sites. Büchler et al. [2511.04414](https://arxiv.org/abs/2511.04414) and Fell et al. [2609.39475](https://arxiv.org/abs/2609.39475) use a different blockade and weak-field mechanism. Here the specific resource gain comes from right coordinates and using a neighboring gauge projection in place of the trit loop. Compared with B05, C15 and Eck–Fendley these walks have larger cells and a different, integral target, with two-body terms and no anisotropic limit. The title search for A4 was mostly off topic. The comparison is targeted to the cited full texts and the earlier survey in [MODEL.md](MODEL.md), with no priority claim.


## 6. Round 4. The 17-site double and a paired-star bound

**A65.** There is a short alternative to the large extensive constants in §2 when bounding the full gap. All the data failures there preserve every flatness indicator \(B_k\). On the three-dimensional irreducible representation of the tetrahedral rotations, use the three nontrivial Fourier characters of the normal Klein group as axes. The rotation cycles these axes and the translation has signs \((+,-,-)\) after ordering. The three distinct weights and their transitive orbit show irreducibility. Together with the three one-dimensional characters these exhaust the irreducibles by the sum of squared dimensions. On the three-dimensional summand the star contribution is
\[
\frac{1-T_i}{2}+(1-U_i)^\dagger(1-U_i)=
\operatorname{diag}(0,1,1)+3I-\mathbf 1\mathbf 1^t .
\]
After subtracting \(I/2\) the leading principal minors are \(3/2,11/4,7/8\). The nontrivial one-dimensional characters cost three. Thus the star contribution dominates \((1-A_i)/2\).

On the sector of all plaquettes flat, the sum of star terms costs at least \(1/2\) off the vacuum, by commutativity of the averages. Otherwise pick **one** nonflat plaquette \(i\) and its northwest neighbor \(j\). With \(P=A_i A_j\) the uniform average in §2 shows that \(PD_iP\ge pP\), with \(p=1/2\) for A53. For A21, wrong trit flux already costs three, so one may use \(p=2/3\) on the remaining nonflat sector. For \(0<c<1/2\) write \(a=1/2-c\). Then
\[
 D_i+\tfrac12(1-P)\ge c I
 \quad\text{if}\quad (1-p)/a+p/(a+1)\le 2.
\]
Indeed the scalar bound implies \(P(a+D_i)^{-1}P\le2P\), equivalent by congruence to \(a+D_i\ge P/2\). The two stars supply at least \((1-P)/2\). The choices \(c=3/16,1/4\) give the left sides \(208/105,28/15\) respectively. This proves \(1-P_{\rm data}\le a_0\sum_i S_i\) with \(a_0=16/3\) for A53 and 4 for A21. This argument compares the first excitation only. The previous extensive inequalities still serve local stability.

**A66.** Take A53 in the Gaussian-rational convention, omit all triangle sites and incidence terms, and use [A59, equation (10)](FLAGSHIP_A23.md) on the original ordered square triangles \((0,e_x,e_x+e_y)\). Retain the number square. Use stem ratios \((1/3,1/3,1/2,1)\), replacing the ratio of the ordinary transfer as well. This gives four data sites and thirteen clock sites. [The complete 17-site file](results/r4_tetra17_fast.json) uses the R0, R1, R2 relative site notation of A59. There are 113 distinct pairs. The Gaussian-rational arithmetic is unchanged. The zero space is the same transported flat-orbit space of §3, omitting the redundant owner kets and using weights \(1,1/3,1/9,1/18\) with \(1/18\) continuing to both tips. The collision proof of A59 holds verbatim. As before, a closed return is **not** included in the tree.

Use [equation (9)](FLAGSHIP_A23.md) with \(W=6\) for A53 or 10 for A21. For A66, \(\beta=151/200,\ D_0=10948+10948+12212=34108\). The conditional variance proof applies along the ratio path since all normalized tails decrease. The older direct-jump criterion is unnecessary. The ground space, torus rank and identification with the untwisted double follow by the same local phase path. The additional fast A21 row below keeps its triangle and both loops with only the stem changed.

| Cell | Sites | Stem | Uniform lower bound divided by \(J\) |
|---|---:|---|---:|
| A21 | 20 | original | 1/4704524 |
| A21 | 20 | as in A66 | 1/1426186 |
| A53 | 18 | original | 1/4904028 |
| [A53 without triangles](results/r4_tetra17.json) | 17 | original | 1/4904028 |
| **A66** | **17** | as above | **1/1119353** |

**Independent coefficient check.** [r4_affine.py](scripts/r4_affine.py) imports no earlier circuit or algebra routines. It starts from five emitted coefficient files. Gaussian-rational matrix arithmetic separates the Hermitian and skew-Hermitian quadratures, inverts the accumulated one-site frames and infers control signs and target permutations from the entries. The recovered maps and failures agree in all five files. Generating the group as even permutations, it checks all 20,736 stars, both edge orientations of the rotation and all 144 paired gauge images on each of 20,736 plaquette words. The numbers of failing images are 0 on 1,728 words, 72 on 13,824 and 96 on 5,184. It also counts 14 simultaneous conjugation orbits. [Log](results/r4_affine.log), [gap arithmetic](results/r4_tetra_gap.json), [reservation check](results/r4_lock.log). The checker is independent for the data maps and averages, and does not recompute the full category tables.

**Novelty.** [The literature comparison](NOVELTY_A23.md) includes the prior exact and perturbative doubles. The finite group, its multiplicity, and the idea of double Hamiltonians from hopping particles all have prior art. In this family the specific contributions are the small-digit data implementation, replacing a trit flux loop by a paired gauge test, and the fixed-coupling gap proof. A title search on A4 had limited coverage. There is no minimality or priority claim.

The [offline audit](scripts/r4_audit.py) separately removes the signed A44 factor from the 34 emitted hopping matrices and checks them against the A53 numerators. It also checks the two readouts, rotations, return, number penalties and all prefixes of the three reservation crossings. Run the saved-file checks from this directory with `zsh scripts/r4_run.zsh r4_affine r4_audit`. See [the audit output](results/r4_audit.log).

**Stability.** [WALK_STABILITY.md §4](WALK_STABILITY.md) proves the same band and perturbation result for A66 by treating collisions directly. This uses the disk argument of §4 here.

**Changelog, 2026-12-21.** The round-three estimates \(J/112913445125\) for A21 and \(J/248176911815\) for A53 are retained in §3. A65 gives the stronger estimates in the first and third rows at unchanged couplings. A66 changes the stem and the reservation implementation.
