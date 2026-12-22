# Chiral Ising sectors from exchange between four-site singlet clusters

**Thread C, Round 12.** [Section 10](#10-c189c192-two-coupled-spins-in-one-four-level-atom) gives the main model. Each site is one atom with four internal states. Two tetrahedra per cell supply four singlet qubits. An on-site exchange of strength g couples the two spin factors. Its position within a tetrahedron matters. All interspecies returns through cubic order are scalar, while a fourth-order process acts on **all four qubits**. At sufficiently small fixed \(g/J\) the resulting magnet has the order of **two same-handed Ising theories**, with nine low states. This is **R1, L1 as a Deligne product**. Each factor is a known sixteenfold theory. The result gives neither an indecomposable L1 example nor L2.

| Variant | Physical sites per cell | Leading orbital model | Conclusion |
|---|---|---|---|
| C180–C181, §§1–5 | Eight spin halves | Three positive exchange strengths give a highly anisotropic honeycomb at degree three | R1 toric code |
| C183–C185, §6 | Four fundamental SU(N) spins | C165 with one additional diagonal exchange, no expansion | Gapless through the polarization threshold |
| C182 and C186–C188, §§7–9 | Eight spin halves | A second exchange pattern plus one scalar chirality gives a massive honeycomb at degree three | R1 chiral Ising for C186 |
| C189–C192, §10 | Eight four-level atoms | Two coupled factors, with the same four amplitudes \(J,g,2g,3g\) | R1 chiral Ising \(\boxtimes\) Ising |

The two main steps are selecting flux by an energy inequality before imposing physical parity, and controlling errors that can change that flux. The **uniform** estimates are proofs in this text. The linked exact calculations test the finite identities. The physical proposal uses programmable exchange with one strong-to-weak ratio. No moderate-ratio operating window or static Hubbard realization is established.

[Cards](CARDS.md) · [Prior art](NOVELTY.md#round-12--exchange-between-small-sun-clusters) · [Exact checks](#11-checks-and-scope)

![C190 contacts, tetrahedral block and first mixed loop](results/r12/geometry.png)

The first panel shows all four pair contacts leaving A and the two triangles sharing its y link. Signs next to nodes indicate cell shifts relative to r. Crossing lines without a node do not interact. The last panel shows the support of a perturbative word, with each vertical edge acting on a single atom. [Vector drawing](results/r12/geometry.svg).

## 1. Physical system and result

Take even L, with cells \(r\in(\mathbb Z/L)^2\), unit steps \(e,f\). Put tetrahedra \(A_r,B_r\) in each cell. A tetrahedron means four spin halves, numbered 0 through 3, with all six antiferromagnetic bonds. For example place A at integer points and B at \(r-(e+f)/2\). From \(A_r\) the four neighbours are \(B_{r+d}\) with
\[
 (d_y,d_x,d_z,d_o)=(0,e,f,e+f).
\]
The translation cell has eight two-state sites. This uses the eight-site exception for a specific reason. Four is the minimal number of fundamental SU(2) spins carrying two singlets. The two inequivalent blocks are the bipartition of the honeycomb obtained by omitting one square direction. The physical incidence tables below distinguish A from B. There are no auxiliary spins.

Write \(\mathbf T_i=\sum_a\mathbf s_{ia}\), with \(\mathbf s=\boldsymbol\sigma/2\). Up to a constant use
\[
 H=JQ+gV,\quad Q=\tfrac12\sum_i\mathbf T_i^2,\qquad
 V=\sum_{r,d,a,b} W^d_{ab}\,\mathbf s_{A_r,a}\cdot\mathbf s_{B_{r+d},b},
 \qquad J,g>0.                                                   \tag{1}
\]
Here and below write the bond name in place of d. The rows always belong to A.
\[
 W^z=\begin{pmatrix}0&1&0&0\\1&0&0&0\\1&1&0&0\\2&2&2&2\end{pmatrix},
\quad W^x=\begin{pmatrix}0&0&0&1\\1&1&0&1\\0&1&0&1\\1&0&0&1\end{pmatrix},
\quad W^y=\begin{pmatrix}0&0&1&2\\0&2&1&0\\2&0&1&0\\2&2&1&2\end{pmatrix},
\quad W^o=\begin{pmatrix}0&1&1&1\\0&0&0&0\\1&0&0&0\\1&0&0&0\end{pmatrix}.
                                                               \tag{2}
\]
Thus 12 strong and 31 weak pairs per cell, only \(J,g,2g\). There is no microscopic chirality term, field, spin anisotropy or order-dependent intrablock adjustment. With \(P_{ab}=2\mathbf s_a\cdot\mathbf s_b+1/2\), (1) is also an SU(2) permutation magnet.

**Platform.** Use one fermionic ytterbium atom, for example the two nuclear states of \(^{171}\mathrm{Yb}\), per optical tweezer. Spin-independent virtual hopping between two singly occupied wells gives antiferromagnetic \(4|t|^2/U\) exchange. Equal pulses within each block supply J. The mask (2) uses one or two copies of the same weak exchange pulse on selected neighbours. Routing isolated pairs and alternating disjoint matchings is a digital option. The factor two does not require a precision irrational hopping ratio. [Gorshkov et al.](https://arxiv.org/abs/0905.2610) give the nuclear-spin setting. This is a model for programmable pair exchange. A static single-band lattice producing exactly this mask has not been derived. Charge corrections, routing and product-formula errors are outside the autonomous spin theorem. The connectivity and precision are real costs.

**Theorem C180.** Let \(\lambda=g/J\). For sufficiently small fixed positive \(\lambda\), independent of L, on all sufficiently large even tori, the four lowest states of (1) have width smaller than every inverse power of L at fixed ratio. The separation from the fifth is bounded below by \(cJ\lambda^3\), with c independent of size and ratio. There is a gapped quasi-local path, allowing local changes of basis and pinned degrees of freedom, to the \(\mathbb Z_2\) toric code. Sections 3–5 give the proof. The rigor level is R1 for this spin Hamiltonian. A moderate operating ratio is **not certified**. There is just the single strong-coupling parameter authorized for this round. If P requires a proved numerical working point with comparable strengths, that stronger physical claim remains open.

## 2. From exchange to three axes

### Which clusters can carry a qubit?

For fundamentals the SU(N) singlets are indexed by rectangular Young diagrams of height N. For N spins the alternating tensor occurs once. Thus neither an SU(3) triangle nor an SU(4) tetrahedron has a doublet of singlets. On three sites the eigenvalues of the sum of swaps in the symmetric, mixed and alternating modules are \(3,0,-3\). At N at least three the mixed multiplicity is excited for positive equal bonds. A uniform real ring can shift the mixed pair, but it also leaves its color representation. The first repeated fundamental SU(3) singlet occurs at six spins with multiplicity five. The corresponding SU(4) count at eight is fourteen. These statements do not cover arbitrary mixtures with conjugate representations.

For SU(2), one block in (1) has two singlets, three spin-one copies at cost J and one spin two at cost \(3J\). Write p for the singlet projection and define
\[
 T_a=pP_{0a}p,\quad a=1,2,3,\qquad
 Z=T_1,\quad X=(T_2-T_3)/\sqrt3,\quad Y=-iZX.
\]
Here the unbold T are **logical pair swaps**. They sum to zero and \(T_2,T_3=(-Z\pm\sqrt3 X)/2\). This follows by coupling 01 and 23 into matching singlets or triplets and then total spin zero. The real orthogonal basis in [the checker](scripts/c180_words.py) has squared norms 12 and 4. The normalized logical matrices are ordinary Pauli matrices. These square roots come from spin recoupling.

### Second and third order on a pair

Use J as the energy unit. Let P now denote the product of the block singlet projections, \(R=(1-P)Q^{-1}(1-P)\) with the reduced inverse understood. Each local spin is a vector, so \(PVP=0\). A weak edge out of P creates two triplets. The first two possible coefficients are
\[
 -PVRVP,\qquad PVRVRVP .                                       \tag{3}
\]
A cluster touched once kills a projected word. At order two only a repeated edge survives. At three, a triangle of different edges would also be possible, but the square array is bipartite. For a repeated edge the intermediate costs next to the ket and bra are both 2. Thus an isolated interblock interaction v contributes \(-pv^2p/2,pv^3p/4\), using p on both blocks. This argument includes intermediate spin-two channels correctly because the last bra projects the penultimate state onto two triplets. Section 5 controls the remainder.

### C178. A determinant for chirality

Use the real Hadamard matrix
\[
 H_4=\begin{pmatrix}1&1&1&1\\1&1&-1&-1\\1&-1&1&-1\\1&-1&-1&1\end{pmatrix},
\quad \mathbf D_a=\tfrac12\sum_i (H_4)_{ai}\mathbf s_i,\quad B=H_4 W H_4^t/4.
\]
Indices \(0,1,2,3\) add by bitwise xor. Then \(v=\sum B_{ad}\mathbf D_a\cdot\mathbf D'_d\), where primes refer to the other block. Put \(C=B_{1:3,1:3}\) using inclusive indices. The uniform row and column enter the middle of a cubic word even though \(\mathbf D_0p=0\).

The Klein four group of double transpositions acts trivially on the two singlets. It gives the four different characters on the rows of \(H_4\). The product of the row labels in each surviving moment must therefore be trivial. By rotation invariance,
\[
 pD_a^iD_c^jp=\tfrac13\delta_{ij}\delta_{ac}(1+T_a),\qquad a,c\ne0 ,
\]
since \(\mathbf D_a p=(\mathbf s_0+\mathbf s_a)p\). For the cubic moment write
\[
 F_{abc}=p\sum_{ijk}\epsilon_{ijk} D_a^iD_b^jD_c^k p.
\]
The unsummed tensor equals \(\epsilon_{ijk}F_{abc}/6\). Besides zero end indices giving zero, only the following cases occur
\[
 F_{a0a}=i(1+T_a),\qquad
 F_{abc}=i(1/2-T_b)+s\,\tfrac{\sqrt3}{2}\epsilon_{abc}Y
 \quad (a,b,c\text{ all different and nonzero}).                  \tag{4}
\]
The overall sign s depends on handedness and cancels between equally labelled blocks. To see (4), use
\([D_a^i,D_b^j]=i\epsilon_{ijk}D_{a\oplus b}^k/2\).
Interchanging consecutive labels and adding F gives \(i(1+T)\) for the untouched end. The displayed particular solution leaves only a fully alternating tensor. Antisymmetrization on the three rows is a sum of the four minors of the three normalized nonuniform rows. Each has modulus \(1/2\), with signs compensating the alternating sign of the omitted physical site on singlets. The scalar chirality of three different sites has modulus \(\sqrt3/4\) there by the commutator of two swaps. Equivalently use (4) directly on the two valence bonds. This derivation only uses single-block algebra.

Consequently the full second-order answer and a short contraction for the third are
\[
 h_2=-\tfrac16\sum_{ad} C_{ad}^2(1+T_a)\otimes(1+T_d),\qquad
 h_3=\tfrac1{24}\sum_{a,c,d,f=1}^3
 C_{ad}B_{a\oplus c,d\oplus f} C_{cf}
 F_{a,a\oplus c,c}\otimes F_{d,d\oplus f,f}.                      \tag{5}
\]
In particular
\[
                   [Y\otimes Y]h_3=\tfrac{3}{16}\det C .            \tag{6}
\]
The factor is \((3/4)6/24\). The two epsilon tensors give the determinant. One-Y terms cancel under reversal. Thus real exchange can supply an imaginary Pauli at **both** ends at once, despite its absence from second order. With only one contact, C has rank one. A nonzero determinant alone does not remove the unwanted planar terms.

### C180. Exact cancellation

Each table entry lists the full coefficient at the indicated power, suppressing identities on both sides. A single Z is on A. The left two columns are from (5). The [second calculation](results/r12/words.txt) uses \(4\mathbf s_i\cdot\mathbf s_j=2P_{ij}-1\) directly on eight-site bit strings. It also checks the two triplet energies on the image of every input.

| Bond | \(h_2\) | \(h_3\) |
|---|---|---|
| z | \(-1/4+Z/8\) | \(-3/16+Z/16+ZZ/16\) |
| x | \(-1/4+Z/8\) | \(-1/8+Z/16-XX/16\) |
| y | \(-3/2\) | \(-3/2-3YY/4\) |
| o | \(-11/32-Z/4\) | \(-19/128-Z/8\) |

This gives per cell the scalar \(-75J\lambda^2/32-251J\lambda^3/128\), and on the full lattice
\[
 H_{\mathrm{eff}}-\mathrm{scalar}
  =\frac{J\lambda^3}{16}\sum_r
   \big[ Z_{A_r} Z_{B_{r+f}}-X_{A_r} X_{B_{r+e}}-12Y_{A_r}Y_{B_r}\big]
    +O_{\rm loc}(J\lambda^4).                                    \tag{7}
\]
The cancellation uses exactly one incidence of each kind per A. There is no order-two exchange interaction left on any individual link. It is essential to include the o direction. Omitting it leaves an order-two polarizing field. Relative errors in generic weak links can enter already at second order. A sufficient asymptotic calibration scale in such directions is small compared with \(\lambda\) in relative units, with additional constants from stability. SU(2) does not enforce the contact mask.

## 3. A uniform bound in the effective magnet

Write the nonscalar part of (7) as \(J\delta K\) with \(\delta=3\lambda^3/4\). Rotate logical axes to make the strong bond the new z. A π rotation about it on both sites of every other f row flips just the f coefficient. This is periodic for even L. Thus K has the conventional minus signs with strengths \((t,t,1)\), \(t=1/12\). In the next two sections x, y and z are these **new** axes, on e, f and 0. No further physical scale or perturbation is introduced. The following convergent estimate concerns the exact operator K.

Use the [Kitaev representation](https://arxiv.org/abs/cond-mat/0506438) with \(\sigma^a=i b^a c\), \(b^x b^y b^z c=1\). The three A-to-B link signs \(u_{ij}=i b_i^a b_j^a\) incident to an A site commute with each other and the matter bilinears. A gauge transformation flips signs at the corresponding vertex. Fix the z links positive. In a sign sector the Hamiltonian is \(i c_A^t M c_B\) with
\[
 M=I+t(U+V),\qquad U,V\text{ signed shifts along }e,f .
\]
The unrestricted vacuum energy is \(E(u)=-\operatorname{Tr}|M|\). Singular values are at least \(1-2t\). Each occupied mode costs at least \(2(1-2t)\). We will implement the vacuum comparison **before** imposing physical parity and check the projection separately.

Let \(w_p\) be the product of signs around a contracted square, d the number of minus squares and \(E_*\) the all-positive vacuum energy. For \(0<t\le1/12\) the following estimates hold
\[
 E(u)\ge E_*+\tfrac{t^4}{16}d-\epsilon_L,\qquad
 |E(u)-E_*|\le\epsilon_L\quad(d=0),\qquad
 \epsilon_L=\frac{2L^2(2t)^L}{1-2t}.                             \tag{8}
\]

**Proof.** Set \(A=\left(\begin{smallmatrix}0&M\\M^t&0\end{smallmatrix}\right)=A_0+tB\) and \(R=(i\omega-A_0)^{-1}\). The latter has diagonal \(-i\omega/(1+\omega^2)\) and off-diagonal \(-1/(1+\omega^2)\) within each strong pair. Use
\[
 E(u)-E(0\text{ hopping})=
 \frac1\pi\int_0^\infty\operatorname{Re}\sum_{n\ge1}
             \frac{t^n}{n}\operatorname{Tr}(RB)^n\,d\omega .
\]
Indeed the determinant ratio is the product of \((\omega^2+s^2)/(\omega^2+1)\) over singular values s. The integrated log for one s divided by π is \(s-1\). The minus sign of the vacuum cancels the minus in the log series. Odd n vanish by even-torus bipartiteness after contraction. For \(n\ge2\) use \(\|RB\|\le2/\sqrt{1+\omega^2}\). This proves convergence and bounds the difference of the two tails starting at L by \(\epsilon_L\).

Each rooted closed square-lattice word of length \(n<L\) has a unique sequence of dimer endpoints. Each change between a positive and negative step gives a diagonal resolvent factor. Other steps give off-diagonal factors. With m cyclic sign changes the absolute integral is
\[
 I(n,m)=\pi^{-1}\int_0^\infty \omega^m(1+\omega^2)^{-n}d\omega,
 \qquad 2\le m\le n,\quad m\text{ even}.
\]
At fourth degree only the eight rooted square traversals per face depend on curvature. They have \(m=2\), sign minus, \(I(4,2)=1/32\), so the term is \(-t^4\sum_p w_p/16\). This costs \(t^4/8\) per defect.

At even \(n\ge6\), \(I(n,m)\le I(n,2)\le I(6,2)=7/512<1/64\). For the first inequality invert the integration variable, pairing m with \(2n-2-m\), and use log convexity between the endpoints 2 and \(2n-4\). For each shape the sign is the curvature product over the odd-winding faces. The bounding rectangle contains at most \(n^2/16\) faces since its width plus height is at most \(n/2\). Summing over translations gives at most \(d n^2/16\) roots where the sign differs. The number of closed step sequences at a fixed root is \(\binom{n}{n/2}^2\le4^n/n\), by the two diagonal coordinates and the central binomial bound \(\binom{2k}{k}^2\le16^k/(3k+1)\) (induction). Hence the total adverse short-loop tail is at most
\[
 \frac{d}{512}\frac{(4t)^6}{1-(4t)^2}\le d\,t^4/16 .
\]
All the short words agree on flat signs including different holonomies. This proves (8). The small coefficient is a limitation for experimental use. The loop expansion sums the **entire** matter energy at the fixed ratio, so the small flux cost scales as \(J\lambda^3\), not as any higher power of the intercluster ratio.

## 4. Parity and the reference code

We need a bound by a **sum of local defects** in a quasi-local basis. A lower bound just on the fifth eigenvalue would not suffice for §5.

Use the real polar factor \(O=M(M^tM)^{-1/2}\). Rotate the A Majoranas so that the matrix becomes \(|M|\). This can be done continuously from zero hopping at fixed signs. In an arbitrary gauge let D be the diagonal matrix of strong signs. Use \(M=D+t(U+V)\), rotate by \(O D^t\) so the new matrix is \(D|M|\). The rotation starts at identity, hence preserves fermion parity. It is implemented on physical spins by a uniformly quasi-local unitary \(\mathcal U\). Here is a locality check. Along the path,
\[
 \|M^t M-I\|\le 4t+4t^2\le13/36.
\]
The same bound holds for absolute path coefficients in row and column sum. Expand the inverse square root in powers of this difference. Paths in order n have length at most \(2n+O(1)\), with geometric majorant even after one derivative (use the endpoint bound and differentiate individual factors). Multiplication by the transpose gives the skew generator of the orthogonal path. Its quadratic lift, with the usual factor \(1/4\) for the sum over ordered Majorana pairs, is a sum of two-end Majorana terms carrying signed paths. Each is gauge invariant, acts with norm at most one before its coefficient, and restricts to a spin operator on the path. Interior signs cancel in the gauge transformation, including at repeated vertices. Counting possible starting points within the path length of a site costs only a quadratic factor. This proves exponential locality for the generator on the full spin space without a nonlocal gauge choice.

In the rotated frame use dimer occupations \(n_r=(1-\sigma^z_{A_r}\sigma^z_{B_r})/2\). In a fixed gauge they count the fermions made from \(D_{rr}c_{A_r}\) and \(c_{B_r}\). Real symmetric \(|M|\) gives a number-conserving hopping with one-particle matrix \(2|M|\), so its lower bound above the sign vacuum is \(2(1-2t)\sum n_r\). The plaquette spin operator \(W_p\) is the product of the six bond Paulis around the hexagon taken cyclically. The six factors \(-i\) and three reversed links give precisely \(w_p\). Let
\[
 C_0=\sum_r n_r+\sum_p(1-W_p)/2,\qquad a=t^4/16 .
\]
These projectors commute. By (8), on the physical spin space,
\[
 \mathcal U^\dagger K\mathcal U-E_*\ \ge\ a C_0-\epsilon_L .
                                                                    \tag{9}
\]
The kernel of \(C_0\) is invariant and the norm of the shifted operator there is at most \(\epsilon_L\).

To see its dimension **in spins**, first pin every dimer parallel. On a square with corners \(r,r+e,r+e+f,r+f\), the plaquette restricts to logical \(Z,Y,Z,Y\) on the pairs in that order. For example, the hexagon visits \(A_r,B_{r+e},A_{r+e},B_{r+e+f},A_{r+f},B_{r+f}\). The x and y factors on a parallel pair multiply to its logical Y with the sign fixed by the cyclic word. A checkerboard change of Pauli frames gives all X on even faces and all Z on odd faces. Regard even-face centres as vertices, odd-face centres as faces and the old sites as edges of the rotated square lattice. These are exactly the star and plaquette checks of the toric code. The connected primal and dual graphs give one relation per check type and two logical qubits. In particular the physical band has rank four. No assumption that a chosen unprojected fermion vacuum is physical has entered the count.

For later use the code has the following disk property. An operator A supported on a disk of radius \(r<L/c_0\) compresses to a scalar on the ground projection \(\Pi\). Moreover \(\|A\Pi\|=\|A P_B\|\), with \(P_B\) imposing all checks on a sufficiently enlarged disk B of radius \(O(r+1)\). Pin the dimers there and compress \(A^\dagger A\) on the pinned space. Each Pauli term either violates an enclosed check or consists of cycles in primal and dual disks. Those cycles fill by checks in B and act identically there and on the torus vacuum. The same proof works after adding product-state pins. This verifies the local indistinguishability and local consistency needed below. Off the pinned subspace the plaquette operator need not be the bare logical stabilizer. After a local dimer decoder one can interpolate both positive sums of checks on their common kernel complement, since they have the same kernel and gap at least one.

The straight interpolation from the left of (9) to \(C_0\) preserves the four-state band and a gap bounded away from zero. The quasi-local rotation and the decoder finish the identification of K. In particular the braided order is \(Z(\mathrm{Vec}_{\mathbb Z_2})\) with the untwisted associator. The two elementary open strings have bosonic endpoints and anticommute at a single transverse crossing. Their product is a fermion. This uses the toric-code Hamiltonian equivalence, stronger than a fusion-ring or modular-data match.

## 5. Why the cubic phase survives the microscopic errors

Here are details of the stability argument. Use the local expansion of [Bravyi–DiVincenzo–Loss, §4](https://arxiv.org/abs/1105.0675), the local block estimates of [Bravyi–Hastings](https://arxiv.org/abs/1001.4363) and [quasi-adiabatic spectral flow](https://arxiv.org/abs/1102.0842). The separation of fast and slow errors follows [Thread D, §5](../D/FLAGSHIP_PHYS.md#5-uniform-stability-at-small-fixed-ratio). Two changes here are the exponentially narrow reference band and a noncommuting reference with the form bound (9). I give the estimates because the usual bounded-strength commuting-projector theorem alone would not apply to (1) after dividing by its small gap.

### Local rotations and extension of K

Work in units J. Supports are measured on the block array, of bounded degree with balls of volume \(O((1+r)^2)\). All on-block spaces have dimension 16. A convenient norm for interactions is
\[
 \|A\|_\kappa=\sup_i\sum_{S\ni i}e^{\kappa|S|}\|A_S\|
\]
using connected sets S, enlarged to connected sets if necessary. With integer on-site Q define \(A_m\) by Fourier decomposition under \(e^{i\theta Q}\), \(\mathcal D A=A_0\), \(\mathcal I A=\sum_{m\ne0}A_m/m\). They preserve support and are bounded by universal constants by the average and the bounded sawtooth integral respectively. For Hermitian A, \(\mathcal I A\) is anti-Hermitian and \([\mathcal I A,Q]=\mathcal DA-A\). Conjugate by its exponential for the coefficient to be cleared at each of the first three powers of \(\lambda\), including that power. The connected commutator bound at \(\kappa'<\kappa\) is at most \(4\|A\|_\kappa\|B\|_\kappa/(\kappa-\kappa')\), by summing over intersections. Sharing the loss equally along n commutators costs \(n^n\) times a constant to the n, absorbed by the factorial for small generators. This proves uniform analytic bounds and an \(O(\lambda^4)\) Taylor remainder at fixed smaller exponent.

Use an on-block isometry identifying the block with a qubit and an eight-state factor, with singlets corresponding to its designated state 0. This factorization exists since \(16=2\cdot8\). Only the **ground projection** is required to factor, since the spin-one multiplicity has odd dimension. Let \(N_b=\sum_i(1-p_i)\). Extend each term of K with the two endpoint singlet guards, obtaining \(K_g\), which commutes with Q. Compared with the unguarded qubit operator \(K\otimes I\), the difference in either direction as a form is at most \((1+2t)N_b\). Indeed a term has norm its bond strength and the two guards are on the eight-state factors. With the scalar shifts in §2 removed, the conjugate is
\[
 Q+\delta K_g+W+R_4,\qquad [Q,W]=0,\quad
       \pm W\le b\lambda Q,\qquad \|R_4\|_{\kappa'}=O(\lambda^4).       \tag{10}
\]
To verify the bound on W, collect each connected coefficient by its word in the weak edges. On that finite set the singlet compression through degree three is (3). For example the wave operator normalized with P component identity starts with \(-RVP\) and then \(RVRVP\). Orthogonal normalization changes the effective block by a similarity starting at degree two, immaterial here because the first-order block is zero. The Fourier rotations have zero first-order generator inside P. Subtract the compressed local terms with guards. Single-site fields may equally be lifted with just their own guard, so they cancel by incidence. Scalars can be lifted as identities. Each difference commutes with Q on its support, and zero compression therefore means it kills the local vacuum on both sides. Bound it by its norm times the sum of local bad-block projections. Bounded overlap and \(N_b\le Q\) give (10).

For a rigorous estimate on **any** remainder of this size separate
\[
 Q+\delta K_g+W+T+E,\qquad [Q,T]=0,\quad
 \|T\|_{\rm loc}=O(\lambda^4),\quad \|E\|_{\rm loc}=O(\lambda^{200}) .   \tag{11}
\]
Here the norm still has a fixed positive exponent. In fact for \(Q+D+B\) with \([D,Q]=0\), strengths \(O(\lambda),\eta\) for D,B, conjugate by \(\exp(\mathcal I B)\). Include \(\mathcal D B\) in D. The remaining norm is at most \(C\eta(\lambda+\eta)\), by the commutator estimate with the first commutator against Q evaluated exactly. Divide a fixed exponent loss among finitely many such estimates starting with \(\eta=O(\lambda^4)\). This proves (11). The large exponent only bounds the leakage in a slow spectral filter. No higher-order amplitude has to be selected, calculated or adjusted. The effective Hamiltonian is entirely determined at K = 3.

### Two gap comparisons

Normalize by \(\delta\). First consider
\[
 H_s^I=K_g+4Q+sT/\delta,\qquad 0\le s\le1 .
\]
At zero the extension has form bound (9) after the qubit rotation with \(C=C_0+N_b\) replacing \(C_0\), since \(Q\ge N_b\), the rotation commutes with \(N_b\), and \(4-(1+2t)>a\). Its designated band is the rotated code with all pins good. It has width at most \(2\epsilon_L\), sits in \(Q=0\) and is invariant. This Hamiltonian has bounded exponential strength uniform in \(\lambda\). The flow along I commutes with Q and changes the rotated comparison, up to scalar, by at most
\[
           \pm B_1\le O(\lambda) C,\qquad
           \|D_1\|=O(\lambda L^{-20})                            \tag{12}
\]
for a form term and a global norm tail, respectively. The filter proof follows just below. Thus at the end the exact rank-four band still lies entirely in \(Q=0\). Now add linearly
\[
            (\delta^{-1}-4)Q+W/\delta
      \ \ge\ [(1-b\lambda)/\delta-4]Q\ge0 .
\]
This piece kills that band identically. No fast dynamics enters the estimate (12). Finally use path II adding \(s E/\delta\) to this last Hamiltonian. In the initial comparison frame its extra form error and norm tail are at most \(O(\lambda^{53})C\) and \(O(\lambda^{53}L^{-20})\). In particular no extensive error was compared in ordinary norm to \(J\delta\).

### Spectral filter details

For either linear path with velocity V suppose the separation above the band is at least \(a/2\). Use a smooth real even filter h equal to one near zero and supported in \((-a/2,a/2)\). Let
\[
 \mathcal F_s=h(\mathrm{ad}_{H_s}),\quad
 \mathcal K_s=\frac{1-h(\mathrm{ad}_{H_s})}{i\,\mathrm{ad}_{H_s}},
 \quad U_s'=-i\mathcal K_s(V)U_s .
\]
Set the quotient to zero at zero. Both time kernels have all absolute moments finite, using the antiderivative of the delta minus the first kernel for the second. Entrywise in energy,
\((U_s^\dagger H_s U_s)'=U_s^\dagger\mathcal F_s(V)U_s\).
The flow transports the spectral band and the filtered terms individually have zero off-block entries even if the band is split. Decompose V into exponentially localized sources of strength j per centre. With exponential interaction strength \(M\ge1\) for \(H_s\), each filtered source admits radius-r approximants with error
\[
                 C_a j (1+M)^{48}(1+r)^{-48}.
\]
Truncate the source at radius \(r/4\). For times below \(r/(cM)\) apply the exponential Lieb–Robinson estimate and the conditional expectation onto the ball, with c large. Polynomial volume factors are absorbed by that exponential. For later times use the kernel moment. The constants depend on the fixed t and the locality rate.

Put \(\eta'=C_a'j(1+M)^{48}\). If \(\eta'\le1\), telescope the generator in shells. The two-point interaction sum is bounded by \(C\eta'(1+d)^{-44}\) at distance d, since shells must have radius at least \(d/2\) and there are \(O((1+r)^2)\) centres per radius. This weight is summable and convolution bounded by a constant times itself (split at half distance). The Lieb–Robinson series for unit flow time preserves that two-point power with bounded coefficient. Summing outside a ball costs two powers and truncating the input costs at most another two in support size. Thus conjugating the filtered sources by their flow, the earlier flow in path II and the exponentially local polar rotation still gives tails \(O(\eta'(1+r)^{-30})\). On I, \(j=O(\lambda), M=O(1)\). On II, \(j=O(\lambda^{197}), M=O(\lambda^{-3})\). This gives the two stated small parameters.

In the original code frame each resulting Hermitian source X commutes with \(\Pi=\ker C\), here denoting the projection. Its action on that space is scalar to \(O(\eta'L^{-30})\), by the disk property at a fixed small fraction of L. Subtract this scalar. For a truncation \(X_r\), §4 then gives
\[
 \|X_r P_B\|=\|X_r\Pi\|\le C'\eta'(1+r)^{-30}
\]
up to that fraction of L. Replace the truncation by \((1-P_B)X_r(1-P_B)\) and telescope nested radii. The increments kill the larger disk vacuum and retain the same norm decay. Bound each form by its norm times the sum of checks in the enlarged disk. A check belongs to \(O((1+r)^2)\) such disks at that radius. Sum and integrate to obtain the form terms in (12) and on II. The final global tail costs at most \(O(L^2)\) centres. For fixed ratio the same argument can take arbitrary larger powers with ratio-dependent constants.

The variational principle on \(\Pi\) and its complement improves the assumed separation to greater than \(a/2\) for small fixed \(\lambda\) and large L, since \(\epsilon_L\) is exponentially small. Continuity closes both gap arguments. Thus one may use \(c=3a/8\) in §1. All paths preserve the bulk interpretation on growing tori. At fixed ratio there are uniformly bounded local dimensions, polynomial volume growth, quasi-local interactions with all polynomial moments, piecewise smooth parameter dependence and an isolated band of fixed rank. The filters have summable tails on embedded disks and generate quasi-local automorphisms. Undoing the changes of basis follows continuous unitary paths. Together with §4 this transports the toric-code order. This proves an R1 statement about the phase, without requiring exact flux conservation in (1).


## 6. C183–C185. An antiferromagnetic diagonal at the C165 threshold

The answer for this perturbation is **no gapped liquid in the entire interval up to and including its first instability**. At the endpoint there are exact zero modes along two lines, an exponentially large family of distinguishable ground states in L, and a quartic finite-size scale in the one-flip sector.

Take the [four-site cell, site classes and orientations of C165](FLAGSHIP_PHYS.md#1-c165--two-interactions), \(N=2,3,4\). On each square a and d are its even-parity A sites, b has odd x and even y (class X), and c even x and odd y (class Y). Use
\[
 h_i=2-P_{ib}-P_{ic}+i(P_{ib}P_{bc}-P_{bc}P_{ib}),\quad
 H_\alpha=J\sum_{\square}[h_a+h_d-\alpha(1-P_{ad})] .            \tag{13}
\]
We perturb the positive handedness. Complex conjugation treats the other. The extra bond runs across the **unused** diagonal. Positive α gives antiferromagnetic exchange, including the simple strength \(\alpha=1\) equal to the ring magnitude. This is still a four-site cell with at most four colors and only three physical strengths. In an SU(N) alkaline-earth exchange array the new pair is an ordinary positive superexchange. The old ferromagnetic legs and staggered imaginary ring require the signed exchange simulation of C165. Concretely a positive-area partial swap also realizes its inverse modulo a phase by periodicity. Sandwiching a pair evolution between inverse partial swaps on bc gives \(h_i\) by (2) of Round 11. This specifies a digital simulator, with the usual splitting error between overlapping terms. The signed critical strengths are not derived from a static repulsive Hubbard model.

### Positive interval and sharp threshold

Write \(D=1-P_{ad}\), \(U=(1+iP_{bc})/\sqrt2\). On a square,
\[
 B=h_a+h_d-D
  = U(3-2P_{ab}-2P_{db}+P_{ad})U^\dagger,\qquad B^2=6B.       \tag{14}
\]
For example expand the middle square in the group algebra of three letters. It has zero constant-channel eigenvalue, 6 on the alternating representation and rank one with trace 6 in the standard module. Hence \(0\le D\le h_a+h_d\). For \(0\le\alpha<1\) we have
\[
              (1-\alpha)H_0\le H_\alpha\le H_0.
\]
Here \(H_0\) means C165 at the chiral threshold, **not** C165 with its ring turned off. Negative α gives \(H_0\le H_\alpha\le(1+|\alpha|)H_0\). By the [Round 11 theorem](FLAGSHIP_PHYS.md#5-c167--the-logarithmic-gap), for every fixed \(\alpha<1\) the full ground representation is one symmetric and one \((L^2-1,1)\) multiplet. The gap remains \(\Theta_\alpha(J/(L^2\log L))\). The first positive one-flip scale remains \(\Theta_\alpha(J/L^2)\). These are comparisons in the complete Hilbert space and in an invariant sector, respectively.

### Lines of zero energy at α = 1

Let \(k=(1-i)/2\). A single flip of one specified second color has square cost
\[
                     2|v_b-i v_c-k(v_a+v_d)|^2.                  \tag{15}
\]
Use amplitudes \((A,D',X,Y)\) at even-even, odd-odd, odd-even, even-odd, with the plane wave evaluated at the actual site coordinate. Put \(p,q\in (2\pi/L)\mathbb Z\pmod\pi\), \(c_p=\cos p, s_p=i\sin p\), and likewise for q. The four equations for the squares adjoining an even-even site have rows
\[
 (-k,-k e^{i(up+vq)}, e^{iup},-i e^{ivq}),\qquad u,v=\pm1.
\]
Taking averages against \(1,u,v,uv\) turns them into
\[
 \begin{pmatrix}
 -k&-k c_pc_q& c_p&-i c_q\\
 0&-k s_pc_q&s_p&0\\
 0&-k c_ps_q&0&-i s_q\\
 0&-k s_ps_q&0&0
 \end{pmatrix}.                                                 \tag{16}
\]
The energy matrix is eight times the Gram matrix of (16) in units J. Away from the coordinate axes there is no kernel. On either open axis there are two zero directions per momentum. At the origin there are three. Thus the exact nullity per flipped color is
\(4(L/2-1)+3=2L-1\).

The first strictly positive energy in **this sector** is \(\Theta(J/L^4)\). Off the axes, back-substitution from the last row bounds the inverse norm by \(C/|s_p s_q|\). For the upper bound use \((c_pc_q,1,kc_q,ikc_p)\) at \(p=q=2\pi/L\). Only the last row survives. On an open axis the two nonzero rows admit a right inverse of norm at most \(C/|s|\) using the A column and the X or Y column belonging to the nonzero momentum. The origin has a constant positive singular value. The one-flip subspace reduces the full Hamiltonian, so this proves gaplessness. It gives an **upper bound** on the full first positive energy. No matching many-particle lower bound is implied.

### Independent physical states and instability

On a single vertical column put amplitude 1 on each A and \(ik\) on Y for an even column, or 1 on A and k on X for an odd column. Set it to zero elsewhere. This gives one zero wave by (15). Choose any independent set of columns on the periodic cycle, choose one of \(N-1\) flipped colors per chosen column and tensor the normalized column waves with polarized sites elsewhere. No square meets two chosen columns. Conditional on the exterior, the local spin vector is either polarized or one of the wave fragments in (15), hence is killed by (14). Different choices are orthogonal by column color counts. This gives at least
\[
 \operatorname{Tr}\begin{pmatrix}1&N-1\\1&0\end{pmatrix}^L
 =\left(\frac{1+\sqrt{4N-3}}2\right)^L+
   \left(\frac{1-\sqrt{4N-3}}2\right)^L
\]
exact states. In particular all polarized products remain. The count is a lower bound, not a completeness theorem. For a fixed finite torus a specified column excitation is visible by an on-site color projector with probability of order \(1/L\). The polarized products themselves are distinguishable at order one.

Every column wave has positive D cost in the sum. For \(\alpha>1\) its energy becomes negative. Even the energy **density** is below the polarized one for fixed \(\alpha>1\). Superpose the disjoint even-column amplitudes with equal weights, then take the product of normalized local vectors \(|1\rangle+\varepsilon v_j|2\rangle\). In the energy per square the quadratic coefficient is \(1-\alpha\), since only one A endpoint has weight one. The remaining terms are uniformly \(O_\alpha(\varepsilon^4)\) by local color conservation. This exact inequality locates the boundary. The phase after loss of polarization is unresolved.

[Independent group-algebra and Laurent-polynomial checks](scripts/c184_diagonal.py) · [integer position-space ranks](results/r12/diagonal.txt). Neither SU(N) level one nor a non-Abelian phase is inferred from the handedness of the terms.

## 7. C182 and C186. The chiral model

This section constructs the **non-Abelian Ising phase** used in §10. It has one species of Majorana, hence L0. The sign of the chirality can be reversed. There is no extra group gauging or claim of nonintegral total category dimension.

### Microscopic couplings

Use the two four-spin singlet blocks of §1, the same definition of Q and the same exchange convention. Change the displacements and matrices to
\[
 (d_y,d_x,d_z,d_o)=(0,e,f,-e),
\]
\[
 W^z=\begin{pmatrix}0&3&0&0\\3&0&3&3\\0&3&3&3\\0&3&3&3\end{pmatrix},
\quad W^x=\begin{pmatrix}0&3&0&1\\3&0&0&1\\1&1&1&2\\3&3&0&1\end{pmatrix},
\]
\[
 W^y=\begin{pmatrix}1&1&1&1\\2&2&0&0\\2&0&2&0\\2&0&0&2\end{pmatrix},
\quad W^o=\begin{pmatrix}0&0&0&0\\0&0&0&0\\3&0&0&0\\3&0&0&0\end{pmatrix}.      \tag{17}
\]
C182 uses just these pair terms. For C186 also put arrows
\[
 A_r\longrightarrow A_{r-f},\qquad B_r\longrightarrow B_{r+f}.
\]
On an arrow \(i\to k\) take
\[
 D_{ik}=\sum_{l=0}^3\sum_{a<b} R_{l,ab}
       (\mathbf s_{ia}\times\mathbf s_{ib})\cdot\mathbf s_{kl},
\quad
 R=\begin{pmatrix}
 3&0&0&0&0&0\\
 -2&-2&-2&-1&-1&0\\
 -3&0&0&0&0&0\\
 -3&0&0&0&0&0
 \end{pmatrix}_{01,02,03,12,13,23}.
\]
The subscript is the column order. With V from (17) the whole Hamiltonian is
\[
                 H_{186}=JQ+g\big(V+\sum_{i\to k}D_{ik}\big).      \tag{18}
\]
Every entry of R specifies the same scalar chirality, with a negative entry implemented by reversing the order of a and b. There are eight such triples per arrow. The two terms in a path that are ordinary exchanges and the term that is chiral each touch **two** blocks. No microscopic term acts on three blocks.

**Counting and platform.** The magnitudes in the spin-dot and scalar-triple-product convention are precisely \(J,g,2g,3g\). In particular the weak integers specify one shared amplitude mask, with no independent ratio for the chiral term. As in §1 use programmable spin-half ytterbium exchange. If \(P=P_{ab}\), the difference between the two conjugations of \(\mathbf s_a\cdot\mathbf s_l\) by \(\exp(\pm i\pi P/4)\) is \(i[P,\mathbf s_a\cdot\mathbf s_l]\), twice a scalar chirality up to ordering. Splitting one exchange pulse between the two frames with opposite sign implements the same coefficient to first order in the time step. Repeating the identical pulse once, twice or three times supplies **both** weak masks. Inverse pulses use swap periodicity. This is a digital source for the ideal local interactions of (18). It entails accurate control of relative strengths across different operators. If the pair and triple amplitudes had to be calibrated as *independent* families, the count would exceed four. No static weak-tunnelling Hubbard expansion at these ratios, hardware error bound or infinite-time Floquet result is assumed. All terms are finite range. The o links reach one more neighbouring column to prevent a second triangle on an arrow. The exception to six spins has exactly the singlet and translation rationale of §1.

### Symbolic result on the two and three blocks

Apply (5) with (17). In the following table juxtaposition across sites means a tensor product. For the o row, as for x, the single Z in the second column is on A.

| Bond | \(h_2\) | \(h_3\) |
|---|---|---|
| z | \(-27/8\) | \(-45/8-9(Z_A+Z_B+ZZ)/16\) |
| x | \(-9/4+9Z_A/8\) | \(-99/32+45Z_A/32+9Z_B/16-9XX/16\) |
| y | \(-3/2\) | \(-3/2-3YY/4\) |
| o | \(-9/8-9Z_A/8\) | \(-27/32-27Z_A/32\) |
| arrow | \(-75/32+3(Z_i-Z_k)/4\) | 0 |

The arrow creates two triplets by vector selection. On one arrow the cubic is odd under complex conjugation but even under swapping 2 and 3 in each block separately. The latter two swaps act as Z's, so the compressed Hermitian operator is diagonal and must vanish. The second-order difference telescopes on each arrow cycle. One way to find R is to fix the completely antisymmetric part of the three-spin return on i, then cancel the second-order tensor and leave only a difference of endpoint fields. The unused gradients in an antisymmetric \(4\times4\) array change the second-order return without changing the alternating three-site moment.

A third-order word can now also be a triangle. No three arrows make one for large L. Two arrows and a pair cannot close, and the only two displacements in (17) differing by f are 0 and f. The triangles in the order source, middle, target are
\[
 (A_r,B_r,A_{r-f}),\qquad (B_r,A_r,B_{r+f}).                     \tag{19}
\]
For clarity put \(G_{uv}=p\,\mathbf s_u\cdot\mathbf s_v\,p\), which is \(3/4\) for equal sites and \(-1/4+T_{u\oplus v}/2\) otherwise. Set
\[
 L_{ab,u}=\tfrac12 p\sum_d\{(\mathbf s_a\times\mathbf s_b)^d,s_u^d\}p.
\]
It is zero for a repeated label and the ordinary projected scalar chirality for three different labels. Write \(M_{uv}\) for the y bond from source to middle and \(N_{wt}\) for the z bond from target to middle (transpose both matrices for a B source). The six orderings together give
\[
 h_{ijk}=\frac16\sum_{ab,l,u,v,w,t} R_{l,ab}M_{uv}N_{wt}\,
                       L_{ab,u}\otimes G_{vt}\otimes G_{lw}
              =\frac94 Y_i X_j Z_k .                             \tag{20}
\]
Here \(a<b\). Each end of a word fixes denominator 2. The three rank-two spin tensors contribute \(3/3^3\) on closing the three vector indices, and reversal symmetrizes the source tensor. Thus the prefactor is \(6/(4\cdot9)\). In particular there is no extra on-site Y or two-site term in (20). [Direct permutation check](scripts/c186_words.py) · [both full compressed matrices](results/r12/triangle.txt).

In units \(J\lambda^3\), dropping the scalar energy per cell
\(-J(207\lambda^2/16+177\lambda^3/16)\), the answer through order three for C186 is
\[
 \boxed{K_c=-\sum_r\big[aY_{A_r}Y_{B_r}+bX_{A_r}X_{B_{r+e}}
                                  +bZ_{A_r}Z_{B_{r+f}}\big]
                  +m\sum_{(i,j,k)\text{ in }(19)}Y_iX_jZ_k},
\quad (a,b,m)=(3/4,9/16,9/4).                                    \tag{21}
\]
For C182 delete m and replace the order-two scalar by \(-33/4\) in units \(J\lambda^2\). The order-three coefficients are exact. Terms of order four and higher need not commute with fluxes.

### The matter bands

Return to the logical axes of §2. On a y then z path, \(Y_iX_jZ_k=-i(Y_iY_j)(Z_jZ_k)\). The shared spin contributes \(YZ=iX\). In the four-Majorana representation the two links are traversed oppositely relative to their A-to-B orientations. Thus the path gives \(-i u_yu_z c_i c_k\). All link signs commute. Set the y signs positive and write U,V for signed forward e,f shifts, acting on column vectors by evaluation at the next site times its sign. With \(H=(i/2)c^t D c\) the real skew matrix is
\[
 D=\begin{pmatrix}
 m(V-V^t)&aI+bU+bV\\
 -aI-bU^t-bV^t&-m(V-V^t)
 \end{pmatrix}.                                                  \tag{22}
\]
This is one Majorana per logical site with the usual single parity gauge. In flat signs the Bloch vector of \(iD\), in momentum order \((p,q)\), is
\[
 \mathbf d=(-b(\sin p+\sin q),-a-b(\cos p+\cos q),-2m\sin q).
\]
There are two simple zeros for C182 at \(p=-q,\ \cos q=-2/3\) in the flat infinite lattice. No statement about survival of those nodes in the full C182 magnet follows. For (21), \(|\mathbf d|\ge 1/8\). If \(|\sin q|\ge1/32\) use the mass. Otherwise \(e^{iq}\) is within \(1/16\) of a sign and the weaker triangle inequality \(\big||a\pm b|-b\big|\ge3/8\) suffices. The two zeros have opposite masses and opposite transverse orientations. The north pole has one preimage, with Jacobian \(b^2\sin(p-q)\ne0\) for the first two components. Therefore the occupied band has \(|\nu|=1\). Complex conjugating the spin model reverses its chirality.

## 8. C187. Flux selection with a mass in one direction

Here the coefficient of the chiral term need not be small. The key simplification is its direction. A cut **between columns** crosses only the ordinary x bonds. A wrong square sign can be read directly from the first off-diagonal entry in a boundary resolvent expansion. The comparison uses the reflected determinant method of [C04, §§3 and 8](FLAGSHIP_C04.md) with real skew matrices and an enlarged set of column orientations.

### A positive price per wrong square

On the even square torus write \(P_n\) for the signed f shift in column n and \(Q_n\) for the diagonal signs on links from \(A_n\) to \(B_{n+1}\). In this section only, allow in the AB block of each column either \(aI+bP_n\) or \(aI+bP_n^t\), keeping the two skew diagonal blocks fixed. The physical choice is the first throughout. Count a defect at each mismatch of the signed shifts
\[
                    P_n,\qquad Q_n P_{n+1} Q_n^t .
\]
That is one defect per differing forward entry. In the physical model it is the ordinary hexagon sign after contracting the y dimers. Let d be the total. Uniformly \(\|D\|\le a+2b+2m<7\).

For \(w>0\) put \(Z=\det(wI-D)>0\). The unrestricted vacuum energy \(E=-\tfrac12\operatorname{Tr}|iD|\) satisfies
\[
 E(D)-E(D')=-\pi^{-1}\int_0^\infty\log[Z(D)/Z(D')]\,dw .        \tag{23}
\]
Each skew eigenvalue pair gives the scalar integral in §3. Cut two opposite e seams and order the sites on the second half by the matching across the cuts. Include the signs of the cut entries, including their direction, by a diagonal sign change on these boundary coordinates. Let \(R_j\) be the two-boundary compression of \((wI-D_j)^{-1}\) for each open half in these coordinates, and \(Z_j=\det(wI-D_j)\). By a Schur complement
\[
 Z=Z_1 Z_2\det(1+b^2 R_1R_2).
\]
With \(X=bR_1^t,\ Y=bR_2\) the two doubled-half determinants are \(Z_{11}=Z_1^2\det(1+X^t X)\) and similarly \(Z_{22}=Z_2^2\det(1+Y^tY)\). In forming a double reflect the columns, exchange A with B and negate the skew matrix. This transposes the internal AB block, restores the indicated opposite diagonal masses, and keeps the forward e links of the allowed form. Use positive matching entries in the ordered cut coordinates. In the natural orientation this may require a minus on a whole seam, which is allowed. Boundary changes of coordinates cancel on returning to the original sites. In particular the f signs agree across each new seam up to a common column gauge, and
\[
                         d_{11}+d_{22}=2(d-d_{\rm cut}).
\]
Equivalently one may gauge both original seam sign arrays to the identity first by flipping both spins in each affected dimer. Take \(L\ge 6\) so the seams have disjoint endpoint columns.

Normalize the graph columns \(\binom I X\) and \(\binom I Y\) by their Gram matrices. The squared determinant of their overlap is \(Z^2/(Z_{11}Z_{22})\). The overlap with the orthogonal complement is \((1+XX^t)^{-1/2}(Y-X)(1+Y^tY)^{-1/2}\). Thus
\[
 \tfrac12\log(Z_{11}Z_{22})-\log Z\ \ge\
       \frac{\|Y-X\|_F^2}{2(1+b^2/w^2)^2}.                      \tag{24}
\]
Indeed \(\log(1-x)\le-x\) and \(\|R_j\|\le1/w\). At \(128\le w\le256\), each mismatched forward entry of the two corresponding diagonal boundary blocks differs at order \(w^{-2}\) by \(2bm/w^2\) in absolute value. The transpose flips the sign on one side, compensating the opposite A and B masses. The sum of the two errors is bounded by \(2b\cdot49/[w^2(w-7)]<bm/w^2\). Distinct mismatches read distinct matrix entries. Consequently (24) is at least \(2\eta(w)d_{\rm cut}\) where
\[
 \eta(w)=\frac{b^2m^2\,\mathbf1_{[128,256]}(w)}
                 {4(w^2+b^2)^2}.
\]
Maximize \(\log Z+\eta(w)d\) over the enlarged finite set. Choose a maximizer with the fewest defects. If any remain, cut through one. By (24) the average of the doubled scores is at least the maximum, so both maximize, and one has fewer defects. This contradiction works also where \(\eta=0\). Therefore
\[
                 \log Z(D)\le\max_{F\ {\rm flat}}\log Z(F)-\eta(w)d . \tag{25}
\]

### Comparison of flat determinants at all frequencies

In a flat background gauge all columns to the same f shift with its possible antiperiodic twist and e links to identity except for a uniform seam sign. At fixed f momentum q the AB matrix is a cyclic bidiagonal matrix with diagonal entries \(a+b e^{\pm iq}\) and shift magnitude b. Its diagonal entries have equal modulus. Independent phases on the A and B sites turn it into a constant-coefficient matrix with some e twist, possibly dependent on q. These phases leave the diagonal mass unchanged. Thus the log determinant is the sum over q and shifted e momenta p of
\[
 \log\big[w^2+4m^2\sin^2 q+|a+b e^{iq}+b e^{ip}|^2\big].
\]
For the analytic continuation use the product of the two opposite exponential polynomials in place of the squared modulus. After subtracting \(\log(1+w^2)\) this function is analytic in a **fixed** complex strip in both variables, with modulus \(\le C/(1+w^2)\) there. The positive real lower bound follows from §7, then take the strip sufficiently narrow by uniform continuity of the trigonometric polynomial. For large w expand the subtracted log. Fourier coefficients decay exponentially in both directions. First average over p, whose twist can depend on q, and only then over q. Each average differs from its integral by \(O(e^{-cL}/(1+w^2))\). This is uniform even if the maximizing strips in (25) change with w. With the physical all-positive unrestricted energy \(E_*\), (23)–(25) imply
\[
 E(u)\ge E_*+\mu d-O(L^2e^{-cL}),\quad
 \mu=\pi^{-1}\int\eta(w)\,dw>0 ,                                \tag{26}
\]
with exponentially small absolute difference for flat signs. This comparison needs neither a small-mass approximation nor an assumption about the favored flux.

### Spin projection and order of the effective model

For a connected honeycomb there are four flat holonomies. Only one total matter parity is allowed in each gauge orbit. Indeed the product of all site gauge constraints fixes that parity times the product of link signs up to a fixed ordering sign. Every other nonidentity vertex transformation changes some link. Averaging over the orbit therefore retains precisely the allowed parity, with norm independent of the matter vector in that parity. No residual matter degeneracy is introduced.

At zero weak hopping and zero mass the aligned dimers with all positive flux give four states as in §4, one per holonomy since each has at most one unrestricted vacuum. Turn on the mass at zero b, then increase b from zero to \(9/16\) at fixed a and m. This is a **parity calculation**, not a gapped interpolation. In flat signs an eigenvalue can vanish only at \(q=0,\pi\), then \(p=0,\pi\), and the sole crossing is at \((\pi,\pi),2b=a\). On even tori only the doubly periodic sector has this pair. There the real two-Majorana coupling passes linearly through zero and flips the vacuum parity once. Hence exactly three flat vacua survive. A rejected parity costs at least \(2/8\) above its unrestricted vacuum, and a curved sector pays (26) regardless of its parity. This proves an exponentially narrow rank-three band with a uniform gap for the fully projected K of (21).

### Connecting the one-direction mass to Kitaev's chiral Hamiltonian

One can also connect (21) to the usual chiral representative with a positive penalty on fluxes. The penalty is only used on a comparison path. First increase the coefficient of d from zero to a sufficiently large constant A. This cannot spoil the above separation. Keep b fixed and deform a to b, then deform \(m\sin q\) in the flat symbol to
\[
              m'[\sin q-\sin p+\sin(p-q)],\qquad m'>0 ,
\]
by linear interpolation. Use the ordinary two-link sign path for each new next-neighbour hopping, equivalently the corresponding three-Pauli product. This is the chiral mass of [Kitaev, §6.3](https://arxiv.org/abs/cond-mat/0506438) up to convention. The possible off-diagonal zeros satisfy \(p=-q,\ \cos q=-a/(2b)\). At those zeros the bracket is \(2(1-\cos q)\sin q\), with the same nonzero sign as \(\sin q\). Thus the flat gap has a strictly positive minimum along the compact path and the parities stay fixed.

Here is why a **fixed** A suffices in every sector even though a defective sector may have zero modes. Choose a smooth real majorant \(F(x)\ge |x|\) on the uniform spectral interval, equal to \(|x|\) outside the flat gap, rounding the cusp only strictly inside the gap. For instance convolve the absolute value with a smooth even probability density of sufficiently small support. Then \(-\operatorname{Tr} F(iD)/2\) is a lower bound on the unrestricted vacuum energy, with equality on flat signs. Expand F in Chebyshev polynomials after rescaling to the interval. Coefficients decay faster than every inverse power by integration by parts. The diagonal of each degree-n term, before multiplication by its coefficient, is bounded by one and agrees exactly with the flat value where a disk of radius \(O(n+1)\) has no defects and embeds. Indeed all transport there is pure gauge. For \(n<cL\) at most \(C(n+1)^2 d\) sites fail the disk comparison. Higher degrees together cost \(O(L^{-\infty})\) in the trace. Summing gives the flat energy minus at most \(C' d+O(L^{-\infty})\), uniformly along the path. Take \(A>C'+1\). The argument also compares all flat holonomies. The endpoint penalty vanishes in the flat spaces and is scalar at fixed vortex positions. It leaves the eigenvectors and the vortex transport data of the solvable representative intact. No assumption about flux selection in the unpenalized isotropic model is needed.

The category input here is [Kitaev, Annals 321 (2006), §§7–9 and Appendix C](https://arxiv.org/abs/cond-mat/0506438), the single gauged Majorana band with odd index of modulus one. The one local sign constraint, gap to flux, spin parity count and band index are checked above. With a choice of handedness the particles are \(1,\psi,\sigma\), \(\psi^2=1,\ \psi\sigma=\sigma,\ \sigma^2=1+\psi\), and twists \(1,-1,e^{\pm i\pi/8}\) with conjugate signs for opposite orientations. The category is the corresponding **Ising** braided theory with squared total dimension four. This invokes the physical gauged-band classification at Kitaev's level of rigor. The three-state torus count alone cannot determine braiding. A construction of all superselection sectors from infinite spin algebras is outside this argument.

## 9. C188. Stability with mobile flux errors

**Claim.** At sufficiently small fixed \(g/J>0\) and on sufficiently large even tori, (18) has a rank-three band of width \(O_{g/J}(J L^{-\infty})\), separated from the rest by at least \(c g^3/J^2\) for a positive constant c. There is a uniformly gapped quasi-local path to (21) with pinned extra levels. Here \(L^{-\infty}\) means faster than each inverse power. This gives R1 at **L0**, subject to the same hardware and fixed-ratio qualifications as in §§1 and 7.

This section supplies a local estimate for the chiral reference. The commuting-projector hypothesis of Bravyi–Hastings–Michalakis is absent. Stability of a free fermion at **fixed signs** also cannot simply be applied to spin perturbations that change the signs. The argument below uses positive-energy modes well away from zero **even in the defective backgrounds**, and compares a disk with no defects to a flat Gaussian vacuum. The auxiliary fermions in the comparison occur only in a norm inequality.

### 9.1 A comparison operator

In each sign representative u of (22), let \(N_>(u)\) count occupied positive-energy modes of \(iD(u)\) with eigenvalue at least \(1/16\). A mode of eigenvalue s costs \(2s\). The definition is basis independent within degeneracies, is covariant under site sign changes, and descends to the parity-restricted direct sum. Use
\[
           C_c=d+N_>+N_b,
\]
on the qubit times extra-level factorization of §5, with d now the operator counting wrong fluxes. Its kernel projection \(\Pi\) has rank three, and it is at least one off that kernel. No locality of the sharp spectral cutoff is assumed. Since (26) holds before the parity restriction, with \(a_c=\min(\mu,1/8)\),
\[
        K_{c,g}+20Q-E_*\ge a_c C_c-O(L^2e^{-c'L}).                 \tag{27}
\]
The subscript g here denotes singlet guards. Each unguarded term differs from its guarded lift by at most its norm times the sum of bad-block pins on its support, and the sum of incident norms is at most \(a+2b+3m<20-1\). Pinning the extra levels leaves exactly the band of §8.

We prove the following replacement for the disk step in §5. If \(X_x\) is a Hermitian source centred at x with norm \(O(\varepsilon)\), radius-r truncation error \(O(\varepsilon(1+r)^{-30})\) and \([X_x,\Pi]=0\), then after scalar subtraction
\[
 \sum_x X_x=B+E',\qquad \pm B\le C\varepsilon C_c,\qquad
                    \|E'\|\le C\varepsilon L^{-20}.              \tag{28}
\]
Constants are independent of volume. The same statement with arbitrarily rapid tails holds if the source bounds hold at all powers. The proof does not postulate localized orthonormal Wannier functions for a chiral band.

### 9.2 Nested tests for a locally empty disk

Use a real smooth function h which vanishes for \(s\le1/16\) and is one for \(s\ge1/8\), of Gevrey order two on \([-7,7]\). For instance normalize the integral of a rescaled bump \(\exp[-1/(v(1-v))]\) on \((0,1)\). Put \(G_u=h(iD(u))\). Then \(0\le G_u\le1\), its range lies in the counted space and in flat signs it equals the positive spectral projection. Uniformly in u,
\[
 |(G_u)_{ij}|\le C e^{-c\sqrt{\operatorname{dist}(i,j)}}.        \tag{29}
\]
If two backgrounds agree in a ball of radius R about j the two columns differ in norm by \(Ce^{-c\sqrt R}\). Indeed the bump has derivatives bounded by \(C^{n+1}(n!)^2\), by a Cauchy circle of radius a small multiple of distance to its endpoint and the exponential smallness there. Composing with \(7\cos\theta\) retains this bound by analyticity of cosine. Integrate the Fourier coefficients by parts n times with n of order the square root of the frequency. The resulting Chebyshev approximation of degree l has uniform error \(Ce^{-c\sqrt l}\). Each power propagates by at most a constant times its degree in the finite-range matrix (22). This proves both assertions, including when a curved sector has exact zero modes.

For each centre x and sign configuration construct nested one-particle subspaces \(S_{x,r}\) for dyadic \(r=1,2,4,\ldots\) up to \(L/c_1\), with \(c_1\) a large absolute constant. Start with zero, then enlarge the previous subspace with projection P by the **left** singular subspace at singular values at least \(r^{-100}\) of
\[
                   (1-P)G_u I_{B(x,2r)} .
\]
Here \(I_B\) inserts the coordinate space of B. Use whole singular subspaces at the cutoff. All these tests are gauge covariant. If \(P_{x,r}^{(1)}\) projects onto the new space, then
\[
 \|(1-P_{x,r}^{(1)})G_u I_{B(x,2r)}\|\le r^{-100},\qquad
 \sum_x P_{x,r}^{(1)}\le C(1+r)^2\,\mathbf1_{[1/16,\infty)}(iD(u)).   \tag{30}
\]
For the second bound any unit vector in the new space can be written as \(G_u v\) with v supported on the ball of radius \(2r\) and norm bounded by \(\exp(C\log^2(2+r))\). At the new step a unit vector in the added subspace is \((1-P)G_u v_0\) with \(\|v_0\|\le r^{100}\). Represent the old part and the subtracted projection by the previous bound. The recursion is at most \((1+2r^{100})(1+\text{previous bound})\), giving the stated growth over dyadic scales. Thus outside radius \(4r\) each component of any such unit vector is bounded by \(C e^{-c'\sqrt{\operatorname{dist}(x,j)}}\), by (29). For a test vector restrict it first to the high subspace. Its projection norm is bounded by its norm on the \(4r\) ball plus convolution of its absolute entries with that summable tail. Squaring and summing in x gives (30). This use of a growing radius avoids an ill-conditioned inverse on a whole disk.

Define the many-body projection \(P_{x,r}\) by requiring flat signs and good block pins on the ball of radius \(10r\) and no occupation of \(S_{x,r}\). Take disks large enough to include all enclosed plaquettes, or fixed enlarged square boxes in the cell coordinates. The tests are nested, \(P_{x,2r}\le P_{x,r}\), although the mode tests need not have finite support. In the sign direct sum the empty-mode condition is an even projection. Every failed mode test costs at least one in its own number operator. Second quantization of (30) on the positive-mode space, and bounded overlap for the other tests, give
\[
                      \sum_x(1-P_{x,r})\le C(1+r)^2 C_c.          \tag{31}
\]
For clarity, on nonzero-energy modes the number operator of a one-particle projector is the sum of the corresponding \(a^\dagger a\)'s. Positive operator inequalities are preserved by that map, by diagonalizing the positive difference. Zero modes do not occur in any of the tests.

### 9.3 Vacuum estimates for arbitrary spin probes

For a spin operator A of norm one in a ball of radius \(r/2\), on the range of \(P_{x,r}\) we need an expectation estimate **uniform in A**, with no factor exponential in the ball area. Fix one of the three reference vacua \(\Omega\). We will show
\[
 \|P_{x,r}(A-\langle A\rangle_\Omega)P_{x,r}\|
                 \le C r^{-90}.                                  \tag{32}
\]
One can increase 90 by increasing 100 in the construction. Here are details of the spin and fermion steps.

* Pin the extra levels on the support and average the remaining operator over conjugation by the plaquette signs it can affect. This is contractive and leaves its compression unchanged because those signs are fixed. A Pauli word surviving this average flips a set of links with even boundary on each dual face test, that is, product of its sign changes around every hexagon is positive. Its support misses representatives of the two torus cycles. Hence the changes are a vertex gauge transformation, chosen trivial outside a slightly larger disk (integrate the signs from the connected exterior). Multiply by the corresponding site constraints to undo the changes. The word now fixes every link and is an even matter word with sign coefficients in the enlarged disk. One can also see evenness because the original word and all constraints have even total Majorana degree and the link operators use pairs. Thus there are no matrix elements between different gauge orbits. For any flat patch gauge the disk signs positive. The resulting even CAR operator is the **same** in every such sector, on a ball of radius at most r. Its norm is at most one. Indeed the gauge-orbit isometry identifies the spin restriction with its restriction to the prescribed matter parity. An even operator on a proper disk with exterior modes available has its full norm already on either global parity, by padding the exterior with the needed parity. The argument uses linearity for the identification, contractivity for the norm. It never sums the norms of exponentially many Pauli coefficients.
* In that gauge let \(P_0\) be the positive one-particle projection of the chosen flat representative, with any required twist placed outside the disk. With Majoranas normalized by \(\{c_i,c_j\}=2\delta_{ij}\), write \(a(v)=v^\dagger c/\sqrt2\) for a positive-mode annihilator. For any state vector \(\psi\) in the test space in this sector and \(j\in B(x,2r)\),
\[
             \|a(P_0 e_j)\psi\|\le C(r^{-100}+e^{-c\sqrt r})\|\psi\|.
\]
Indeed \(G_u e_j\) agrees to this accuracy with \(P_0e_j\) by (29), and the component in \(S_{x,r}\) annihilates the state. This estimate only uses a vector bound on the linear Majorana operator, also valid on differences of vectors from different spectral spaces.
* To pass from single annihilators to the whole disk algebra, adjoin a second set of anticommuting Majoranas \(d_j\) in the flat vacuum. Write \(B=B(x,2r)\) and \(R=P_0 I_B I_B^*P_0+\overline{P_0} I_B I_B^*\overline{P_0}\). This real symmetric contraction commutes with the flat complex structure since \(\overline{P_0}=1-P_0\). The skew generator \(G=\tfrac12 c^t R d\) is a sum over j in B of
\[
    a_c(P_0 e_j)^\dagger a_d(P_0 e_j)-
    a_d(P_0 e_j)^\dagger a_c(P_0 e_j).
\]
Consequently \(\|G(\psi\otimes\Omega)\|\le Cr^2(r^{-100}+e^{-c\sqrt r})\) for normalized vectors, and the same bound times \(\pi/2\) controls their displacement under \(\exp(\pi G/2)\). The orthogonal rotation mixes the copies with cosine and sine of \(\pi R/2\). On each coordinate inside radius r, \(\|(1-R)e_j\|\le Ce^{-c\sqrt r}\) by (29). Thus up to an overall sign the rotation exchanges each inner Majorana with its partner to that accuracy.
* The exchange estimate extends in **operator norm** to the inner unit ball of the CAR algebra. The two orthonormal frames of \(O(r^2)\) vectors are within \(O(r e^{-c\sqrt r})\) in matrix norm. Complete that partial frame identification by a near-identity orthogonal map on their joint span. Explicitly for frame matrices U,V take the polar factor of \(VU^t+(1-VV^t)(1-UU^t)\). It maps U to V, is identity off the joint span, and differs from identity by at most a constant times the frame error for large r. Its skew log has trace norm bounded by rank times that error. The quadratic Majorana lift therefore changes every norm-one operator by at most \(O(r^3 e^{-c\sqrt r})\). Small r only changes constants. A global minus is irrelevant on the even algebra. Comparing the two copies now proves (32), by applying the expectation estimate to Hermitian parts. The auxiliary state is an unrestricted flat matter vacuum. No physical parity projection is needed on this comparison copy.

### 9.4 Closing the gap estimate

For a local operator of radius at most a fixed small fraction of L, the three flat-vacuum expectations agree to \(O(L^{-M})\) for every fixed M by the same exchange proof with radius proportional to L. For this comparison the input is an exact vacuum in its own sector, so one only has the stretched-exponential column error. Off-diagonal entries vanish by exterior cycles. Hence each centred source, after subtracting its reference expectation, obeys \(\|X_x\Pi\|=O(\varepsilon L^{-30})\) by its commutation with the band. For its truncation to radius \(r/2\), called A, apply (32) to \(A^\dagger A\) divided by its norm. Its flat expectation is \(O(\varepsilon^2 r^{-60})\). Thus
\[
                  \|X_xP_{x,r}\|\le C\varepsilon r^{-30}.
\]
This is why even a source that **changes** fluxes is allowed. Only its local norm square had to be compared inside the flat test. Telescope \((1-P_{x,r})X_x(1-P_{x,r})\) at successive dyadic radii. Each increment kills the new test space by nesting, with norm \(O(\varepsilon r^{-30})\). The first term has the corresponding constant bound. Use (31) for each scale, and the approximation at the final scale for the global norm tail. This proves (28).

Apply §5 with \(\delta=\lambda^3\), (27) instead of (9), \(20Q\) instead of \(4Q\), and (28) instead of the disk step. The paths I and II have the same locality parameters. The filtered terms pulled back to the initial frame commute individually with \(\Pi\). The added fast part is positive for small ratio and annihilates the whole \(Q=0\) sector. The form errors are absorbed by (27), with coefficient at least \(a_c/2\) remaining for small fixed ratio and large tori, taking a strict margin in the bootstrap. At fixed ratio take higher filter moments and higher singular cutoff powers for the superpolynomial width. This proves the claim with, for example, \(c=a_c/3\). All rotations and paths here are estimates on the spin models or their changes of basis. There is no extra low-energy mediator.

The most delicate inference is (28). It is a separate argument, not a quotation of a chiral stability theorem. In particular a vortex may have a zero mode, and the proof charges its sector through d. The independent checks below verify finite identities. They do not independently prove a uniform analytic bound.

## 10. C189–C192. Two coupled spins in one four-level atom

### Hamiltonian and physical count

Use the positions of (17) and **one four-state atom at each site**. The four levels carry the commuting spin-half algebras
\[
 \mathbf s=\tfrac12\boldsymbol\sigma\otimes1,\qquad
 \mathbf t=\tfrac12 1\otimes\boldsymbol\sigma .
\]
There is one action of physical SU(2) generated by \(\mathbf s+\mathbf t\), in the singlet plus triplet representation. Equivalently these are two synthetic spins on a spin–orbital site. Define \(H_{186}[\mathbf s]\) by (17)–(18), including the strong term, and identically for t. Put
\[
 \boxed{\displaystyle
 H_{190}=H_{186}[\mathbf s]+H_{186}[\mathbf t]+
       g\sum_{i=A_r,B_r}\mathbf s_{i0}\cdot\mathbf t_{i0}.}       \tag{33}
\]
The last sum includes both blocks for each r. The internal label 0 is the first row or column of (17). It is contacted on only **one of the four atoms of each tetrahedron**. The global exchange \(s\leftrightarrow t\) is a symmetry and is not gauged. Independent spin rotations of the two factors cease to be symmetries at nonzero g. The last operator fails to commute with the individual strong tetrahedral Casimirs. There is no direct-sum choice of which layer is occupied.

On a pair of atoms the interaction is the same Heisenberg sum \(\mathbf s_u\cdot\mathbf s_v+\mathbf t_u\cdot\mathbf t_v\) on every selected pair. On a triple take the sum of the two identically oriented scalar chiralities, the single antisymmetric tensor generated by commutators of those pair exchanges. Both operators are symmetric under exchange of the factors. There are **12 strong pairs, 33 weak pairs, 16 oriented triples and two on-site terms** per cell. These are counts of atomic supports. All nonzero magnitudes are \(J,g,2g,3g\), with the same shared-mask convention as (18). The on-site coefficient is g. The eight-site reason is concrete. At one atom per site the two singlet multiplicities use the very same four sites of each block. Four is the minimum for each spin-half factor to have two singlets. Two inequivalent blocks supply the A and B sublattices with different incident masks. There are no additional sites for either species. The weak pattern has high connectivity despite its short range.

**Platform and calibration.** Choose four ground-state nuclear levels of one \(^{87}\mathrm{Sr}\) per tweezer. Label them \(00,01,10,11\). Selective Raman rotations and four-state interferometry are described in [2501.01731](https://arxiv.org/abs/2501.01731). The exchange of two singly occupied wells with state-independent tunnelling has the form \(2|t_{\rm hop}|^2 P^{(4)}/U\) up to a scalar, where \(P^{(4)}=P_s P_t\) exchanges the entire atom's state. One can select a factor exactly for an isolated ideal pair. Conjugate on the t factor of the first site by each of \(1,X,Y,Z\) and use equal quarter pulses. Then
\[
 \frac14\sum_{\tau=1,X,Y,Z}\tau_{t,u}P^{(4)}_{uv}\tau_{t,u}^\dagger
       =\tfrac12 P_{s,uv}
       =\mathbf s_u\cdot\mathbf s_v+\tfrac14 .                  \tag{34}
\]
The four operators commute because the t parts are linear combinations of \(1,XX,YY,ZZ\). Interchange s and t for the other exchange. This supplies J on the strong bonds and one to three repeats of the weak pulse on the other pairs. The two-frame construction of §7 applied to both factors with the same pulse gives the single triple type. The on-site term is \(1/4-|\mathrm{singlet}\rangle\langle\mathrm{singlet}|\) for the antisymmetric combination of \(01,10\). A local two-level rotation and a level shift implement it with the weak pulse area. These are control operations on four levels, with no extra persistent states. The model has diagonal **SU(2)** symmetry. A bare SU(4) swap alone would give a different coupling. All estimates concern (33), assuming the programmed amplitudes and isolation of the four levels. Leakage, addressing and finite time-step errors need separate bounds. Independent strength families for each operator would exceed four, and no material is asserted to impose their equality. The contact itself can be varied by a bounded factor without spoiling the lower-order cancellations.

### C189 and C190. Why the on-site pattern matters

Regard the strong blocks as vertices \((i,s),(i,t)\) for the expansion. Each has the spectrum of §2. Their tensor product on four atoms has a four-dimensional singlet vacuum and gap J. The factor graph has the horizontal edges of §7, including the arrows, in each copy, and a vertical matching (the on-site contacts). The projections used in §2 are on **one factor** apiece.

The tempting uniform version with the contact on all four atoms has matrix \(W=I_4\) between these vertices. In (5) this gives \(C=I_3\) and
\[
 h_2^{\rm uniform}=-\tfrac12-\tfrac14(X_s X_t+Z_s Z_t).
\]
Thus it already splits the two singlet qubits per block at degree two. This kills the proposed independent Ising mechanism for C189.

For (33), a vertical contact \(v=\mathbf s_{i0}\cdot\mathbf t_{i0}\) satisfies \(v^2=3/16-v/2\) and \(pvp=0\) on the two singlet spaces. The returns are \(-3/32,-3/128\) respectively in degrees two and three. No triangle contains a vertical edge. It would need two vertical edges sharing a vertex or a horizontal edge that changes species. All other mixed words of at most three terms have a singly touched block. In particular no two-species projector or parity identification is generated. This yields the **full** compression through degree three,
\[
 H_{\rm eff}/J=-L^2(417\lambda^2/16+1419\lambda^3/64)\,1
    +\lambda^3\big(K_c^{s}+K_c^{t}\big)+O_{\rm loc}(\lambda^4),     \tag{35}
\]
where (21) acts on two different sets of orbital qubits. The notation for the local remainder has the meaning in (10), after separating the terms killing the entire strong vacuum. Thus K = 3 and the two copies have the **same handedness**. 

### C191. A nonzero interaction of the two factors

It is useful to verify that the first correction can couple the two topological systems even inside the singlet sector. Here we compute **one coefficient** at degree four. No coefficient at this order is needed to realize (35).

Use the normalized Hermitian effective Hamiltonian with no first-order change of basis within P. For \(PVP=0\) the fourth coefficient in the usual symmetric normalization is
\[
 -PVRVRVRVP+\tfrac12\{PVR^2VP,PVRVP\}.
\]
For instance expand the resolvent on the complement through two insertions. Its first energy derivative gives the norm correction \(PVR^2VP\), split equally between the two sides by orthogonal normalization. Any additional rotation starting at degree two inside P leaves this coefficient unchanged because the **global** degree-two block is scalar. In the following word V includes the vertical edges, R is the reduced inverse in (3).

Take \(i=A_r,j=B_r\). Consider the two y links and the two vertical contacts at i and j. The coefficient of \(X_{is}X_{js}X_{it}X_{jt}\) can only come from this rectangle. Four nontrivial factors need two touches each, exhausting the eight endpoints. A degree-two multigraph on these vertices is either this cycle or two doubled edges. On this set, each separate doubled edge has scalar return, and the anticommutator is also scalar. No arrows connect this A and B. Every cycle ordering has costs 2 on the first and last cuts. The middle cost is 2 in 16 orderings with adjacent first edges and 4 in the eight opposite-edge orderings. For an adjacent pair the vertex already completed must be a singlet since neither later operator touches it. The rule follows from the vector selection at the other vertices.

Put \(M=\sum_{uv}W^y_{uv}G_{0u}\otimes G_{0v}\), with G from §7. At each vertex either ordering projects to the same \(\delta_{\alpha\beta}G_{0u}/3\). The cycle closes one vector index, giving \(3/3^4\). The irreducible return, in units \(J\lambda^4\), is consequently
\[
 -\frac1{27}\left(\frac{16}{8}+\frac{8}{16}\right)M_s\otimes M_t
       =-\frac5{54}M_s\otimes M_t,\qquad
 [XX]M=\frac34,\qquad [XXXX]h_4=-\frac5{96}.                      \tag{36}
\]
The last two rows of \(W^y\) give \(3(2+2)/16\) in the XX channel. The [independent calculation](scripts/c190_orbital.py) applies all 24 words, meeting across the middle cut on the sixteen spin factors of **eight atoms**, and compares all 256 compressed entries to (36). A nonzero coefficient in this specified frame is a microscopic mixing test. It does not establish an inseparable category.

### C192. Stability and braided order

**Theorem.** For sufficiently small positive fixed \(\lambda\), uniformly on all sufficiently large even tori, (33) has a rank-nine band of width \(O_\lambda(J L^{-\infty})\). The gap above it is at least \(a_c g^3/(3J^2)\), with \(a_c\) from (27). Its phase is that of the product of the two effective spin models (21). The statement allows product-state pins and quasi-local changes of basis.

**Proof.** At the reference point the physical parity test in §8 applies independently in each factor. The unrestricted sign choices, the two parity restrictions and the two energies are separate. Hence \(\Pi=\Pi_s\otimes\Pi_t\) has rank nine. Add (27) twice using \(C_{\rm pair}=C_c^s+C_c^t\), and the error doubles. The guard estimate uses \(20Q\) for the sum of the two fast operators. All degree bounds remain finite. The strong rotations of §5 use the commuting integer costs of all factor blocks. Vertices from different factors can occupy the same atom, which changes the volume constants by at most a fixed factor. A vertical edge has range zero at the scale of the four-atom cluster. This proves the assumptions for (10)–(11).

A general perturbed source can entangle the factors. To justify (28) for it, take \(P_{x,r}^s\otimes P_{x,r}^t\) as the nested tests. The complement is bounded by the sum of the two complements, giving (31) with \(C_{\rm pair}\). For (32) first average over plaquettes of **each** factor. In both sign systems the surviving changes on a disk are gauge transformations with trivial exterior. The lifted operator is even separately in the two matter algebras. Independent exterior modes realize each required parity, so its norm on the full tensor product of the two disk algebras is at most its initial norm. This also works for sums of entangled operators. Place both flat reference copies in their vacua. Use the two exchange rotations of §9.3, one per factor. Their generators are even and commute. The bound on each generator applied to the input vector still holds with the other factor as a spectator of arbitrary dimension, since \(a^\dagger a\) has the same bound on the selected subspace after tensoring with identity. The total displacement is bounded by the sum of the two errors. The inner frame correction uses two orthogonal direct summands and at most twice the rank. Swapping both factors compares an arbitrary joint probe to the product vacuum with the same power of r. No expansion into a growing sum of product norms is required. Off-diagonal vacuum entries vanish on local probes by the two sets of exterior cycles.

This proves (32) and then (28) for the product in the presence of arbitrary local spin errors of the specified strength. Apply the two paths of §5 as in §9.4. The form estimates improve the assumed separation \(a_c/2\) strictly, so continuity keeps the band isolated for the entire path. With that gap established, use higher filter moments at fixed ratio. Local indistinguishability bounds the nonscalar part of the compressed velocity to arbitrary inverse powers of L. This width refinement does not require absorbing a fresh form bound for every power. Finally the guarded reference with \(20Q\) and the unguarded reference with \(20N_b\) have the same band and the same lower bound on its complement. Linear interpolation removes the guards and pins the unused levels. This completes the path and the gap proof.

**What category is identified?** Apply the gauged-band result of §8 in each independent factor, then use the tensor product of the two spin systems. Localized strings from different factors commute. Fusion spaces, associators and braidings are tensor products. The gapped path transports the product order, without requiring separate exactly conserved fluxes in (33). Thus the braided answer, up to simultaneous reversal of handedness, is
\[
       \mathcal I_{+}\boxtimes\mathcal I_{+},\qquad
       \theta_{\sigma}=e^{i\pi/8}\ \text{in }\mathcal I_{+}.
\]
There are four invertibles, four objects of dimension \(\sqrt2\) and one of dimension two. The last squares to the sum of all four invertibles. For instance \((\sigma,1)\) and \((1,\sigma)\) have trivial mutual monodromy and multiply to \((\sigma,\sigma)\). The total squared dimension is \(4+8+4=16\), the rank is nine, and the two chiral central charges add to \(\pm1\bmod 8\). A single sixteenfold theory times pointed data has no dimension-two simple. The separate gauge projections matter. A single shared projection on two Majorana species would give different order.

This is **R1, L1 by the non-Abelian weak-integrality definition**. The construction is reducible as a topological phase. It uses only known sixteenfold ingredients and illustrates the need to allow multiple independent parity gauges in formulating the integrality hypothesis. It supplies no evidence against weak integrality, no fusion multiplicity and no L2. The category step takes Kitaev's single-band identification as input. A direct [complete product table](results/r12/pair.json) and [verifier result](results/r12/pair.txt) check all pentagons and both hexagons with 100 fusion entries, 1,022 F entries and 83 R entries in a normalized unit gauge. These checks establish consistency of the coordinates. They do not infer the emergent theory from a finite spectrum.

### Sensitivity to programming errors

The shared weak amplitudes in (33) specify a particular four-strength model. The following two bounds distinguish common gain errors from errors in the relative entries of a mask. They describe perturbations of that model, without postulating additional controls.

* A common multiplicative gain \(\gamma\in[1/2,2]\) on **all** the scalar chiralities multiplies the telescoping field by \(\gamma^2\) and the mass by \(\gamma\). The self-return still vanishes. The estimates can be made uniform on this interval. For \(|\sin q|\ge1/16\) use \(2(m/2)/16=9/64>1/8\). Otherwise \(e^{iq}\) is within \(1/8\) of a sign, which suffices for the off-diagonal bound. Now \(\|D\|<11\). In (24) use \([256,512]\), where \(2\cdot11^2/(256-11)<9/8\le\gamma m\). Use the minimum mass in the resulting price. The incident strength \(a+2b+6m<19\) leaves the same guard margin. Use \([-11,11]\) for the filter approximation. The parity crossings and Chern numbers are unchanged. Similarly, a bounded change in the relative strength of the entire one-site matching affects only scalars through degree three. The four-strength point needs no fine adjustment of either common gain for the phase.
* For general bounded-range errors a sufficient **asymptotic** local-norm tolerance is \(\xi J\lambda^3\), with \(\xi\) a sufficiently small positive constant. If each error still couples two factor blocks by a vector on each, its singlet compression vanishes. In that case \(\xi J\lambda^2\) suffices, of relative order \(\xi\lambda\) on the weak contacts. To see this, include the errors at the corresponding degrees in §5 with bounded coefficients. A degree-two error with zero compression contributes only to the fast W at that degree. At degree three the additional compressed term has local strength at most \(C\xi\) in units of \(J\lambda^3\) by the connected commutator bound. Lift it with guards and include it in the velocity on I. The velocity bound becomes \(O(\lambda+\xi)\), still small enough for (28), and the leakage estimate on II is unchanged. This proves existence of a tolerance with the stated scaling. It gives no experimentally useful value of \(\xi\).

## 11. Checks and scope

Run `sh scripts/r12_replay.sh` from the C directory. It sources the prescribed environment via [the timed wrapper](scripts/r12_run.sh), runs one job at a time and leaves the text, timing and verifier files in [results/r12](results/r12). The checked-in [schematic](results/r12/geometry.svg) uses rsvg-convert for the PNG. Darwin can deny the clock-rate query at the end of /usr/bin/time -l. The wrapper also collects getrusage and requires a successful checker marker in that case.

| Independent calculation | Exact data |
|---|---|
| [Rectangle counts, trimer representation and spin components](scripts/c170_clusters.py) | [C170–C175](results/r12/clusters.txt) |
| [Eight-spin basis and pair returns](scripts/c180_words.py) | [C180](results/r12/words.txt) |
| [Contractible walks through length ten and pinned spin plaquette](scripts/c181_walks.py) | [C181](results/r12/walks.txt) |
| [Four-letter group algebra, Laurent symbol and Gaussian-integer ranks](scripts/c184_diagonal.py) | [C183–C185](results/r12/diagonal.txt) |
| [Integer words on eight and twelve spin halves](scripts/c186_words.py) | [C182, C186](results/r12/triangle.txt) |
| [Independent four-spin isometry and invariant-tensor contractions, reading (2), (17) and R from this file](scripts/r12_tensor.py) | [C178, C180, C186](results/r12/tensor.txt) |
| [Reordered vertex constraints, Pfaffians, reflected determinants, Bloch and CAR algebra](scripts/c187_flux.py) | [C187–C188](results/r12/flux.txt) |
| [Atomic pulse identities, single and uniform contacts and all four-edge words](scripts/c190_orbital.py) | [C189–C191](results/r12/orbital.txt) |
| [Known braided coordinates via frozen autoTQFT](scripts/r12_nfr.py) | [toric](results/r12/toric.txt) · [Ising](results/r12/ising.txt) · [same-handed product](results/r12/pair.txt) |
| [Resource, agreement and coverage checks](scripts/r12_audit.py) | [audit](results/r12/audit.txt) |

The reflection test uses three nonuniform \(6\times6\) arrays at \(w=1,128,256\), and separately all four flat twists. All comparisons use integers, rationals or symbolic identities. The signs, local constants and finite examples do not establish the thermodynamic claims by extrapolation. Sections 3–5 and 8–10 give the uniform estimates. The other Round 12 search and contact-design files are exploratory records, including earlier parameterizations. They are not required for the replay or used as exhaustive exclusions.

**Limits.** The most sensitive mathematical estimate is the comparison of arbitrary flux-changing spin errors in (28), including probes that correlate the two Ising factors. The experimental uncertainty is the single strong-to-weak ratio and the precision of the patterned contacts. No lower bound on the useful upper endpoint of the weak-coupling interval has been made quantitative. All three phase conclusions use a ratio fixed independently of system size. A practical device with comparable couplings remains an open goal. For the separate four-site magnet the endpoint one-flip scale bounds the full gap only from above.
