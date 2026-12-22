# A Josephson ring model for the dihedral double

## 1. Result and scope

The main result is an R1 model with a **third-order non-Abelian resonance**. There are two physical layouts. The [five-doublet circuit](#10-five-doublets-with-twelve-shared-drive-frequencies) is the better choice for frequency control. The [ququart circuit](#8-compact-circuit-on-one-upward-triangle) has the simpler contact geometry. Both use the same four signed spin coefficients \(-U/2,-g,-g/2,+g/2\).

| Model | Retained circuits per repeating cell | Drive requirement | Principal cost |
|---|---|---|---|
| D144, Eq. (15) | Five doublets, including the parity pin | 12 distinct AC lines | 78 passive cosine branches in the direct balanced design |
| D143, Eq. (13) with the §8 substitution | Two ququarts per fine position, six per carrier pattern | 816 real lines per mixer | Frequency resolution and calibration |

Sections 2–5 derive the common mechanism starting with D137, a symmetric version using magnitudes \(U/2,g/2\). A seam is a shared edge of two triangles. The penalty \(U\) suppresses unmatched edge parities. A matching-preserving resonance first appears at **order three**. It flips a vertex with the sign of a gauged three-colour CCZ state. In units with \(\hbar=1\), the coefficient of the signed flip is
\[
                 -h=-\frac{3g^3}{2U^2}.
\]
The phase is \(Z(\mathrm{Vec}_{D_4})\) with \(D_4\) the order-eight symmetry group of a square. It has 22 sectors, including fourteen of dimension two. This is L1 and nonchiral.

The R1 statement below concerns the autonomous finite-level Hamiltonian. It holds for all sufficiently small **fixed** \(0<g/U<\lambda_0\), independent of system size. The proof gives no useful numerical lower bound on \(\lambda_0\). The distinction matters for P. There is one low-order perturbative ratio and no size-dependent coupling. If “O(1) ratios” requires a certified moderate numerical operating point, **that part of P remains open**. The implementation also requires selective multitone pumps. Counting their independent raw calibrations as distinct couplings would exceed four. The exact Hamiltonian counts the signed strengths of physical exchange products, with no hidden Hamiltonian penalty or digital gate sequence.

The closest parents and Josephson precedents are in [NOVELTY_PHYS.md](NOVELTY_PHYS.md). The category and the gauged SPT are known. The question here is how to get the sign from a small circuit.

## 2. Contact list and cell

Use the triangular lattice in axial coordinates. Put
\[
 d_0=(1,0),\ d_1=(0,1),\ d_2=(-1,1),\quad d_{j+3}=-d_j,
 \qquad c(x,y)=x-y\bmod 3 .
\]
Use bounded-aspect tori with periods divisible by three. At each \(v\) put two ququarts \(q(v,s)\), \(s=0,1\). Label its four levels by the coordinates of an even binary word
\[
 (r_0,r_1,r_2)=(a,b,a+b),\quad a,b\in\mathbb F_2 .
\]
There are **four** words, including 000. The triangle of this circuit has corners \(v+d_{s+2i}\), \(i=0,1,2\), all the same colour. The bit \(r_i\) lives opposite corner \(i\). Define \(Z_i=(-1)^{r_i}\) and \(X_i\) to toggle the two other bits. Subscripts on bits are cyclic mod three. There are no unphysical states. These are three commuting translations and three commuting parity observables within one ququart.

Write \(Z_{v,s,i}\) for the read on this triangle and \(\bar Z_{v,s,i}\) for the read across that edge, namely \(Z_{v-d_{s+2i},1-s,i+1+s}\). Every edge of every single-colour triangular lattice now occurs twice. Count it once, using the \(s=0\) representative, and set
\[
 Q_e=(1-Z_e\bar Z_e)/2,\quad Q=\sum_e Q_e .
\]
Let \(L_{v,j}\) be \(X\) at corner \(v\) of the triangle centred at \(v+d_j\) containing \(v\). Its orientation is \((j+3)\bmod 2\) and its corner index is \(\lfloor ((j+3)\bmod 6)/2\rfloor\). Group the corners into adjacent pairs
\[
 T_{v,t}=L_{v,2t}L_{v,2t+1},\qquad t=0,1,2.
\]
Suppress \(v\) in the next display. All factors in each summand act on different ququarts.
\[
 \begin{split}
 M_t&=\tfrac12\left(-1+\sum_{i=0}^2 Z_{t,i+1}\bar Z_{t,i+2}\right),\qquad t=0,1,\\
 M_2&=\tfrac12\left(-1+\sum_{i=0}^2 Z_{0,i} Z_{1,i+1}\right),\\
 \boxed{H&=UQ-g\sum_{v,t} T_{v,t}M_{v,t},\qquad U,g>0.}
 \end{split}                                                    \tag{1}
\]
Thus per fine translation there are three \(-U ZZ/2\) links, three \(+g XX/2\) links and nine \(-g XXZZ/2\) rings, plus \(3U/2\) times the identity. The bars in the first line matter even though they can be dropped in the matched sector. They let each ring couple exactly four distinct modes. A ring uses an exchange pair and either the two circuits at the centre or one central circuit and one adjacent circuit. Its support has graph diameter at most two in fine-site units. All terms are in [terms.json](results/r8/terms.json). There are six two-site and eighteen ring **incidences** per ququart. Several products share the same set of ports. The parallel wiring burden is real.

### Circuit and four-level restriction

A candidate hardware layout uses fluxonium-like artificial atoms at generic biased flux, with \(4E_C n^2+E_L(\phi-\phi_{\rm ext})^2/2-E_J\cos\phi\). Take four isolated eigenlevels and choose an inductive or capacitive port with nonzero matrix elements on the six unordered pairs. Parity sweet spots with a forbidden transition do not implement this choice. Use six spectra labelled by \((c(v),s)\). Translations \((1,1),(-1,2)\) give the three-position frequency cell. The Hamiltonian itself uses no colour-dependent coefficient.

All six local axes in (1) can be driven as ordinary transverse transitions. Use the level frame \(B=(H_2\otimes H_2)\operatorname{diag}(1,1,1,-1)\) where \(H_2\) is the normalized Hadamard matrix and the label order is \(00,01,10,11\). This just specifies matrices in the energy basis. With \(S_{ab}=|a\rangle\langle b|+|b\rangle\langle a|\), the operators \(B Z_i B^\dagger,B X_i B^\dagger\) are respectively the sum and the difference of the following two transitions.

| \(i\) | first | second |
|---|---|---|
| 0 | \(S_{20}\) | \(S_{31}\) |
| 1 | \(S_{10}\) | \(S_{32}\) |
| 2 | \(S_{21}\) | \(S_{30}\) |

A modulated mutual inductance or transverse Josephson link resonant at sums and differences of the selected transitions gives the two quadratures of pair exchange and pair creation. Adding them with equal spin strength gives the product of transverse axes. The pump phases implement the signs in the table and the two link signs. A four-port flux-driven SQUID gives the quartic term proportional to \(f(t)\phi_1\phi_2\phi_3\phi_4\) in its Josephson expansion. Use the same transition choices and all signed frequency sums, taking conjugate tones together, as in the four-body scheme of [Sameti et al.](https://arxiv.org/abs/1608.04565). This is a four-wave ring in the circuit sense. Excitation number in the rotating frame is not imposed. If only number-conserving cyclic exchange is available, this implementation does not apply. Coupler plasma modes are eliminated and carry no logical state.

For a port matrix element \(m_{ab}\) the resonant product coefficient is the corresponding Fourier coefficient times the product of the port matrix elements, including the fixed mixer prefactor. Divide by that product to calibrate the tone. No irrational ratio of spin couplings is required. There can be \(2^4\,2^3=128\) positive-frequency components for one full ring template, before reuse or cancellation. The signs and amplitudes in (1) are the effective couplings. The frequency plan separates all four participants in every ring, as checked from the contact file. Distinct carrier labels alone do not guarantee spectral resolution. Require the finitely many unintended signed sums, lower-order terms of the mixer, leakage lines and unwanted transitions to be off resonance or nulled. Independent anharmonic spectra at generic bias avoid accidental coincidences. At quartic order a line using all four distinct spectra cannot be matched by a product missing one of them when these differences are generic. Static shifts and unwanted static couplings must be compensated.

More precisely require the largest relevant drive matrix element and the **sum** of off-resonant weights incident on a site to be small compared with the corresponding leakage and sideband detunings. Coupler excitations must be dispersive, phase excursions small enough to suppress higher powers, and the residual local interaction after eliminating fast modes, including second-order shifts of order amplitude squared over detuning, small compared with the stability radius at the chosen \(g/U\). The benchmark energy for this last test is \(g^3/U^2\), well below \(U\). Decreasing the overall target bandwidth at fixed ratio helps separate it from the atomic spectrum. Driving, dephasing and heating must allow times long compared with \(1/h\). There is no proof of these engineering inequalities for a fabricated device or of an equilibrium ground state of an indefinitely driven circuit. The truncation is conditional, as in a rotating-frame simulator.

## 3. The cubic resonance

The matching space \(P=\ker Q\) has an elementary description. On each colour choose binary vertex values \(s_u\). In a disk a matched edge has bit \(s_u+s_w\), since the three bits of every triangle sum to zero. On a torus also allow two binary periods per colour. A full vertex flip \(D_v=\prod_t T_{v,t}\) adds one at \(v\).

For a fixed \(v\), the radial edges at \(v\) are in directions \(d_j+d_{j+1}\). A pair toggles both copies on the shared radial edge and one copy on each boundary edge. The two boundary edges have odd \(j\). Reversing an edge adds three to \(j\), so the other end never changes its mismatch. The three owned edges therefore have mismatch changes \(110,011,101\), up to permutation. Other vertices have disjoint changes. Diagonal reads leave these changes untouched, even across colours. It follows that there is no first-order return, a second-order return must repeat one pair, and a three-step return must use all three pairs at one vertex. No proper intermediate return occurs in the latter path. This argument is local and works with arbitrary matched exterior data.

On matching let \(y_i=r_i(v,0)\), \(z_i=r_{i+1}(v,1)\) and write
\[
 F(y)=\tfrac12\left(-1+\sum_i(-1)^{y_i}\right).
\]
The two complementary reads multiply to the third on any even word. The three amplitudes at \(v\) are therefore \(F(y),F(z),F(y+z)\). They act on the two **other** colours, unchanged throughout this vertex history. On even words \(F(0)=1\) and \(F(y)=-1\) otherwise. The quadratic polarization is
\[
 F(y)F(z)F(y+z)=(-1)^{y\cdot z}
             =(-1)^{\sum_{i=0}^5 s_{v+d_i}s_{v+d_{i+1}}}.            \tag{2}
\]
For the last equality write \(b_i=s_{v+d_{2i}}\), \(c_i=s_{v+d_{2i+1}}\). Then \(y_i=b_i+\sum b_j\), \(z_i=c_{i+1}+\sum c_j\). Their product sum is \(\sum_i b_i(c_{i-1}+c_i)\). In particular (2) is independent of the choice of potential on a disk. Define \(A_v=D_v(-1)^{y\cdot z}\) using central reads even outside \(P\).

With \(N\) fine vertices the complete compression through order three is
\[
 H_{\rm eff}^{[3]}=-\frac{3Ng^2}{2U}P
                -\frac{6g^3}{(2U)^2}\sum_v P A_v P .                 \tag{3}
\]
Each intermediate denominator is \(-2U\). The repeated move squares to one **on the incoming matched data**. All folded terms there contain \(PVP=0\), with \(V=-\sum TM\). Thus the first nonscalar coefficient has no ambiguity from a change of basis in the degenerate space. Equation (3) is a local expansion. A volume-independent estimate on a low eigenvalue does not follow just by suppressing a formal fourth-order remainder.

The [checker](scripts/check_d8_cluster.py) reconstructs edge incidences from the contact list, groups the individual ring and pair contributions by their physical changes, and contracts the signed characters over all paths of lengths one through three. It checks against the six-neighbour formula directly. On all-zero data two neighbouring pair sums taken in opposite orders have amplitudes \(-2,0\) in units of \(g^2\). Disjoint mismatch supports do not make the microscopic problem a sum of independent clusters.

## 4. Commuting reference, disks and anyons

All \(D_v\) commute with every \(Q_e\). In a flat disk, (2) is the discrete derivative at \(v\) of the exponent \(\Phi(s)=\sum_\triangle s_i s_j s_k\) on the **fine** triangular lattice. Thus neighbouring signed flips commute by equality of mixed derivatives. They square to the identity. Define
\[
 G_v=\prod_{e\text{ in the radius-10 neighbourhood of }v}(1-Q_e),
 \quad K_v=G_v(1-A_v)/2,\quad K=\sum_v K_v,\quad C=Q+K .           \tag{4}
\]
Take edges meeting the fine graph ball. The collar easily contains the two overlapping stars and enough same-colour triangles to lift them to potentials. The guards commute with every flip. Where both guards equal one the mixed derivative argument applies. Else at least one guarded projector vanishes. Hence \(C\) consists of commuting finite-range projectors on the **full** tensor product. The large guards are proof devices only. None appears in (1). On \(P\), (3) equals \(2hK\) up to a scalar.

### Local ground spaces

In the trivial holonomy sector the equal-weight sum over gradients with signs \((-1)^\Phi\) is a nonvanishing ground state with zero energy. A constant flip of a colour does not alter \(\Phi\) on the closed lattice since every opposite edge occurs twice. Local gaps of the projector sums are at least one (or there is no positive eigenvalue).

For a disk operator \(O\), take a larger simply connected disk \(B\) with a collar and let \(P_B\) impose all tests contained in it. One may use concentric lattice boxes of a fixed multiple of the diameter plus a constant, up to a fixed fraction of the shorter torus period. Then
\[
 P_B O P_B=c_O P_B,\qquad
 \|O P_B\|=\|O\Pi\|,                                             \tag{5}
\]
where \(\Pi\) is the global ground projector. To see this, expand in translations of the even words times diagonal functions. A shift changing any seam is killed. Otherwise its binary edge changes are closed on each colour and vanish off the disk. Integrate them from the exterior, fixing the potential to zero outside. This writes the shift as a product of interior \(D_v\)'s. Replacing those by \(A_v\)'s leaves a diagonal function on a slightly larger disk, including signs from the intermediate translations. The active guards are one. Between local ground states the signed flips drop out. Conjugating the diagonal function by the interior \(A_v\)'s simply translates its arguments. Averaging over all vertex bits on a neighbourhood of its support therefore gives a constant, since every flat pattern there has a potential. This proves the first assertion, including equality with global compression by restricting to \(\Pi\). Apply the same argument to \(O^\dagger O\) to obtain the norm identity. This gives local indistinguishability and the local-to-global kernel condition needed below, with a uniform enlargement of boxes. It uses the finite translation range, simple connectivity and a nonempty collar, never a periodic identification inside the disk.

### Braided identification

Let \(G=\mathbb F_2^3\), and use the associator
\[
 \omega(g,h,k)=(-1)^{g_0 h_1 k_2}.
\]
Here is a direct match to a fixed point of the gauged group-cohomology construction. At each fine vertex first allow a full triple of spin bits. Order each triangle by colours 0,1,2. The homogeneous amplitude based at the identity with vertex values \(u,v,w\) has exponent
\(u_0(u_1+v_1)(v_2+w_2)\). All terms except \(u_0v_1w_2\) are edge terms cancelling between incident faces of a closed triangulation. Orientation reversal does not affect a sign. Thus the extra two bits per vertex are paramagnets before gauging and the active part is precisely \(\Phi\). On a disk the cancelled edge terms on the boundary have zero derivative at interior vertices. Gauging the three independent global shifts gives the finite-group Dijkgraaf–Witten commuting theory with category \(Z(\mathrm{Vec}_G^\omega)\), in the conventions of [Hu, Wan and Wu](https://arxiv.org/abs/1211.3695) and [Yoshida, Eqs. (17)–(19)](https://arxiv.org/abs/1508.03468). The gauge transformation on a flat star is the ratio of the two local amplitudes, obtained equivalently by filling the star with the tetrahedra of one time step. Equation (2) is that ratio. This disk argument also works in nontrivial holonomy sectors.

For clarity about the change of lattice, in each component take each inactive fine vertex to a nearest active one by a fixed translation rule. Retain its potential difference from that parent as a spare bit. Along any fine edge its gradient is the sum of the two endpoint spare bits (zero at active vertices) and the coarse gradient between their parents, computed on a bounded coarse path. Conversely each coarse edge is a two-step fine path and each spare is a fine edge. The two affine-linear maps are inverse on flat fields, preserve the periods and are local. They can be implemented by computing the outputs into clean registers and uncomputing the inputs with the inverse on that subspace, using bounded-depth CNOT layers of bounded valence. Inactive flips translate just their spare and have trivial sign, fixing it to \(|+\rangle\). Active flips can multiply these spare translations away. Finally copy each edge to its two incident triangles and use the even-parity identity to discard one dependent bit per triangle. This is another local isometry with a clean ancilla extension. Thus the full ground spaces, including all allowed holonomies, agree up to local circuits and product ancillas. Positive gapped parents with the same kernel have a uniformly gapped convex interpolation by their common projector bound. This justifies using the **braided category** of the gauged theory, independently of the choice of guard away from flatness.

An explicit Morita calculation distinguishes the dihedral and quaternion cases. In \(\mathrm{Vec}_G^\omega\) take the ordinary algebra of the last-bit subgroup. Its simple bimodules have labels \(x=(a,b,\chi)\) and basis \(e_i^x\) of degree \((a,b,i)\). Left translation shifts \(i\) and right translation by \(t\) adds the sign \((-1)^{\chi t}\). Indeed the two actions preserve a single coset in a simple, and after trivializing the free left action the residual right action is a character. For \(y=(a',b',\chi')\) the balanced multiplication map
\[
 e_i^x\otimes e_j^y\longmapsto (-1)^{\chi j} e_{i+j}^{xy},\qquad
 xy=(a+a',b+b',\chi+\chi'+ab')
\]
intertwines the right action because the associator supplies \((-1)^{ab't}\). The two composites on triples agree after the same associator, leaving trivial associator on the dual. The first two unit vectors are involutions whose product has order four and they generate all eight elements. This is \(D_4\). Morita invariance of Drinfeld centres gives the claimed braided equivalence. In slant-product language the alternating form at \(g\) is \((-1)^{\det(g,h,k)}\), with radical all eight elements for zero and just \(\{0,g\}\) otherwise. Hence eight one-dimensional charges and two dimension-two species for each other flux, total squared dimension 64. On a torus precisely the pairs of dependent periods survive the global shifts, \(8+7\cdot2=22\), with one signed orbit each. The [exact check](scripts/check_d8_category.py) checks the cocycle, bimodule associativity, radicals and the actual action on all period representatives on a \(6\times6\) fine torus. It does not use a modular-data coincidence or claim a new N/F/R database verification.

## 5. Uniform stability at small fixed ratio

**Claim.** For some \(\lambda_0>0\), fixed \(0<\lambda=g/U<\lambda_0\), and all sufficiently large compatible tori, (1) has a 22-state low band of width vanishing faster than any inverse power of the period at fixed ratio, separated by at least \(3U\lambda^3/2\) from the rest. There is a uniformly gapped quasi-local path to (4), allowing positive rescaling and scalar shifts. The statement is about a band, with no claim of exact degeneracy at nonzero \(\lambda\).

Here are details of the scale separation needed to use the commuting-projector stability argument. The ingredients are the local Schrieffer–Wolff method of [Bravyi, DiVincenzo and Loss](https://arxiv.org/abs/1105.0675), the spectral-flow and local-block estimates of [Bravyi and Hastings](https://arxiv.org/abs/1001.4363) (short proof of the [BHM theorem](https://arxiv.org/abs/1001.0344)), and ordinary Lieb–Robinson bounds. The latter stability theorem for a bounded-strength commuting reference does **not** on its own justify dividing the microscopic perturbation by the cubic gap. We give the needed extension here. All small-norm estimates below refer to local interaction norms, except for explicitly stated finite-volume tails.

### 5.1 Local rotation at the seam scale

Work in units \(U=1\). For a local term \(Y\) use
\[
 Y_m=\int_0^{2\pi} e^{-im\theta} e^{i\theta Q}Y e^{-i\theta Q}\frac{d\theta}{2\pi},
 \qquad {\cal D}Y=Y_0,\qquad {\cal I}Y=\sum_{m\ne0}Y_m/m .
\]
These operations enlarge the support by one seam collar since the \(Q_e\) commute. The second map is bounded uniformly in support size by the integral formula with the bounded sawtooth Fourier kernel. For Hermitian \(Y\), \({\cal I}Y\) is anti-Hermitian and \([{\cal I}Y,Q]={\cal D}Y-Y\). Rotate by the exponential of this generator on the nonconserving coefficients successively at powers one, two and three, including the respective powers of \(\lambda\). At any fixed order commutators have connected union, bounded range and bounded multiplicity per site. After subtracting the scalar in (3) and the shift taking \(-hA_v\) to \(2h K_v\), the exact conjugate has the form
\[
 Q+\delta K+W+R,\qquad \delta=3\lambda^3,\quad
       \|W\|_{\rm loc}=O(\lambda),\quad \|R\|_{\rm loc}=O(\lambda^4).
                                                               \tag{6}
\]
The local terms of \(W\) commute with \(Q\), have bounded range and kill a local seam vacuum on both sides. In particular
\[
                 -b\lambda Q\ \le W\le\ b\lambda Q               \tag{7}
\]
as forms, for a fixed constant \(b\).

To verify the local assertion, group coefficients by monomial in the pair sums with independent formal parameters for each \((v,t)\). Each commutator term is supported on those contacts and a fixed collar of seams. Inside a larger local seam vacuum the intermediate changes and energies in §3 are exact, regardless of exterior labels. The usual projected second and third formulas follow by inserting the reduced inverse \(Q^+\) between moves (two minus signs at order three), since there is no first-order compression. A near-identity rotation within the vacuum can only commute with the lower scalar coefficients. Equivalently apply the finite-block calculation with just the specified moves in a patch containing all touched seams. Thus the vacuum compression of each grouped difference after scalar and guarded-star subtraction vanishes. Each difference commutes with the sum of the seams in the patch, since all other seams commute termwise with it. Zero compression is then annihilation. Charge its norm to the sum of seam defects in that patch and use bounded overlap to get (7).

For the remainder bound one can enclose connected supports in connected site sets \(S\) and use \(\sup_x\sum_{S\ni x}\|Y_S\| e^{\kappa |S|}\) with some \(\kappa>0\). A collar multiplies \(|S|\) by a fixed constant, allowing a fixed reduction in \(\kappa\). A commutator costs at most \(4/(\kappa-\kappa')\) times the product of the two norms at \(\kappa\) when evaluated at \(\kappa'<\kappa\). Sum over the intersection site, using \(|S|e^{-(\kappa-\kappa')|S|}\le 1/(\kappa-\kappa')\). Dividing the loss evenly over a nested commutator of depth \(n\) gives \(n^n\) times a constant to power \(n\), absorbed by the Lie-series factorial for small generator. Taylor subtraction on a uniform small complex circle proves the stated bound. This also ensures exponential decay in diameter.

### 5.2 Separating a possibly fast high-energy sector

We use the following norm estimate for the **error** in (6). For any fixed \(p>4\) a further quasi-local change of basis gives
\[
                 Q+\delta K+W+T+E,\qquad
 [Q,T]=0,\quad \|T\|_{\rm loc}=O(\lambda^4),\quad
 \|E\|_{\rm loc}=O(\lambda^p) .                                  \tag{8}
\]
There are no additional processes used to produce \(K\). This is a stability estimate valid for an arbitrary remainder of the indicated size. To see it, write \(Q+D+B\) with \(D\) conserved of strength \(O(\lambda)\) and error of strength \(\eta\le O(\lambda^4)\). Conjugate by \(\exp({\cal I}B)\). Add \({\cal D}B\) to \(D\). The new error has strength at most \(c\eta(\lambda+\eta)\) by the preceding commutator bound, using \([{\cal I}B,Q]={\cal D}B-B\) in all multiple commutators. A fixed number of contractions gives (8), with a strictly positive final exponential rate that may depend on \(p\). We take \(p=200\) simply to dominate the polynomial losses in a slow spectral filter below. No coefficient of degree above three has to be evaluated, designed or cancelled, and there is no perturbative gadget at any of those degrees.

For completeness the next two steps spell out why the constants for an ordinary weak perturbation can be used in the presence of (7). Set \(Y=T/\delta\), of exponentially local strength \(O(\lambda)\). First consider
\[
                         C+sY,\qquad 0\le s\le1 .
\]
Here \(C\) has finite-dimensional sites, bounded coordination and range, commuting positive projectors, unit local gap, and (5) on all small disks. Both \(C\) and \(Y\) commute with \(Q\). The commuting-projector stability argument in §5.3 gives a spectral flow \(U_1\) commuting with \(Q\) and
\[
 U_1^\dagger(C+Y)U_1=C+cI+B_1+E_1,\qquad
        \pm B_1\le O(\lambda) C,\qquad \|E_1\|=O(\lambda L^{-20}).   \tag{9}
\]
Here \(L\) is the shorter period. A fixed rescaling of boxes or grouping of neighbouring sites has no effect on the argument. Before adding \(E\), divide (8) by \(\delta\). Compared with \(C+Y\) this adds
\[
             (\delta^{-1}-1)Q+W/\delta
             \ \ge\ \big((1-b\lambda)/\delta-1\big)Q\ \ge\ 0.      \tag{10}
\]
The extra piece annihilates the entire \(Q=0\) sector, also after conjugation by \(U_1\). Hence one may turn it on linearly. In the transported frame the low band is still \(\Pi\) because the spectral flow has put the exact band of \(C+Y\) there. The complement has a lower bound \(1-O(\lambda)-O(\lambda L^{-20})\) above \(c\). This is why the large coefficient in (10) does not require a size-dependent smallness condition.

### 5.3 Spectral-flow estimate and restoration of the error

We give the estimates for (9) and the last path, to make the dependence on \(\delta\) explicit. For \(H_s=H_*+sV\) in normalized units assume temporarily a gap at least \(1/2\) above the designated band. Take a real even smooth filter \(f\), one near zero and zero outside \((-1/2,1/2)\). On energy differences use \(\mathcal F_s=f({\rm ad}_{H_s})\) and \(\mathcal K_s=(1-f({\rm ad}_{H_s}))/(i\,{\rm ad}_{H_s})\) with zero value at zero. Their time kernels have all absolute moments finite (for the second use the time antiderivative of the delta minus the first kernel). Then
\[
 U'_s=-i\mathcal K_s(V)U_s,\quad U_0=1,\quad
 (U_s^\dagger H_sU_s)'=U_s^\dagger\mathcal F_s(V) U_s.            \tag{11}
\]
This follows entrywise. The flow transports the band, and each filtered Hermitian local source separately has no matrix element between band and complement. For (9) the generator commutes with \(Q\).

Here are sufficient quantitative locality bounds. Group the exponentially localized source into one sum per centre of strength \(J\), with exponential tails in radius. If the exponential interaction strength of \(H_s\) is \(M\ge1\), Lieb–Robinson propagation gives velocity at most \(cM\) at a fixed smaller exponent. Either filter on a source has approximants in radius \(r\) with error at most
\[
              C_{48}J(1+M)^{48}(1+r)^{-48}.                       \tag{12}
\]
Truncate the source at \(r/4\), use the exponential commutator estimate and conditional expectation onto the ball for times \(|t|\le r/(c'M)\) with \(c'\) large, and the kernel moment afterwards. Site-count polynomials at short times are absorbed by the exponential. Constants depend on the fixed locality exponents. Write \(\epsilon=C'J(1+M)^{48}\). If \(\epsilon\le1\), shells of the generator have a two-site interaction bound \(C\epsilon(1+d)^{-44}\), by counting \(O((1+r)^2)\) centres per radius and summing \(r\ge d/2\). This power is summable and convolution stable in two dimensions, by splitting at \(d/2\). The power-law Lieb–Robinson estimate for unit flow time then costs a bounded constant. Explicitly the sum of the kernel outside a radius \(r/2\) is \(O((1+r)^{-42})\) per input site. Truncating a source at \(r/2\) costs at most two additional powers for the support. Even after the extra conjugation by \(U_1\) on the second path, tails \(O(\epsilon(1+r)^{-30})\) suffice. The same estimates apply to arbitrary higher powers at fixed \(\lambda\), with constants allowed to depend on it.

In the initial frame of \(C\), each transported term \(X\) in (11) commutes with \(\Pi\). Up to a scalar its compression to \(\Pi\) is \(O(\epsilon L^{-30})\), by truncation at a fixed small fraction of \(L\) and (5). Subtract that scalar. For radius-\(r\) truncations \(X_r\), (5) gives \(\|X_r P_{B(r)}\|=\|X_r\Pi\|\le O(\epsilon(1+r)^{-30})\). Replace \(X_r\) by \((1-P_{B(r)})X_r(1-P_{B(r)})\). The replacement still approximates \(X\) to this accuracy. Telescope consecutive replacements on nested boxes. Each increment kills the larger box vacuum and has norm \(O(\epsilon(1+r)^{-30})\). Bound its absolute quadratic form by that norm times the sum of projectors of \(C\) in the larger box. The overlap cost per projector is \(O((1+r)^2)\). Summing and integrating (11) gives a form bound \(\pm B\le C'\epsilon C\) and an ordinary norm tail \(O(\epsilon L^{-20})\) including all centres. For the first path \(M=O(1)\), \(J=O(\lambda)\), proving (9).

For the second path \(H_*\) is (8) without \(E\), divided by \(\delta\), and \(V=E/\delta\). Use (11) in the physical basis and conjugate its output by \(U_1\) so that the initial projector is again \(\Pi\). Now \(M=O(\lambda^{-3})\), \(J=O(\lambda^{197})\), whence \(\epsilon=O(\lambda^{53})\). The new form error can be absorbed on top of (9)–(10), with a tail vanishing in volume. On each path the variational principle on \(\Pi\) and its orthogonal complement improves the assumed \(1/2\) gap strictly for small fixed \(\lambda\) and large \(L\). Continuity closes the bootstrap. Taking arbitrary tail powers at fixed ratio proves the width assertion. Undoing the local rotations gives gapped unitary paths and restoring units gives the claimed lower bound. This proof uses exact identities through third order and bounds on the whole error. It makes no prediction for \(g\) comparable to \(U\).

## 6. Six rings suffice and five cannot give this cubic star

**D140 is the six-ring construction. D143 in §8 puts it on a single triangle.** Keep all the definitions of §2 except replace its three \(M\)'s by
\[
 \begin{split}
 M_t'&=\tfrac12\big(1+Z_{0,i+1}\bar Z_{0,i+2}
                      +Z_{1,j+1}\bar Z_{1,j+2}-Z_{0,i}Z_{1,j}\big),
       \qquad (i,j)=(t,2-t),\quad t=0,1,\\
 M_2'&=1 .
 \end{split}                                                     \tag{13}
\]
The [six-ring file](results/r8/six.json) specifies every contact. It uses exactly the signed spin coefficients \(-U/2,-g,-g/2,+g/2\), with positive \(U,g\). Each \(M_t'\) on matched data is the sign \((-1)^{r_i(v,0) r_j(v,1)}\). Their product has exponent \(y_0 z_1+y_1 z_0=y\cdot z\), since both words are even. All transfer and locality arguments in §§3–5 are unchanged. The sign on the third bare pair follows directly from \(H=UQ-g\sum T M'\). There are now twelve ring incidences per ququart. The [second contact audit](results/r8/check_d8_six.log) recovers (3), including the same scalar. Its two-step counterexample has amplitudes 0 and 1.

**D141, sharp restricted bound.** Fix the seam geometry and the same three pair translations. Permit arbitrary real coefficients on the bare pairs and on a single type of ring, consisting of one such pair times two single parity reads of the other colours, independent of the intermediate flips of this star. Require the cubic matrix element, in the stated edge basis, to equal a nonzero constant times (2) on every matched disk. This includes arbitrary real signed read strengths and copies, without the second-order scalar requirement. On fixing all further exterior potentials to zero and one neighbour of each colour to zero, the remaining four bits still parametrize all \((y,z)\). Every ring contributes a single Walsh character, as does a bare pair. Let \(n_t\) count the Fourier support of each real amplitude. With at most five rings, \(\sum n_t\le 8\). The required product has all sixteen Fourier coefficients of equal nonzero magnitude, by summation over one of the two independent binary pairs in the alternating pairing. Thus \(\prod n_t\ge16\). The only sorted possibilities are \((2,2,4)\) and \((2,3,3)\).

* At \(2,2,4\), all products must be distinct. Fixing the other two factors forces the two Fourier coefficients in a two-point support to have identical absolute values. A real two-character sum of that kind has a zero.
* At \(2,3,3\), translate each support to contain zero. Each triple spans a binary plane. If disjoint except for zero, their sum is a Cartesian product of two three-subsets of four. It intersects its translate by the remaining two-point difference in at least four points, so the union has at most 14. If the planes coincide, the union has size at most eight. If they meet in a line, each triple has one full and one singleton coset of that line. The sum has at most \(2+2+2+1=7\) points, doubled to at most 14.

This proves minimality in this class. The [support checker](results/r8/check_d8_limits.log) also exhausts all 165,375 normalized choices for the second case. The bound concerns an exact cubic amplitude. It does not exclude a different representative of the phase, a different encoding or other forms of exchange.

### Pump factorization for D140

The high line count of §2 need not mean individually fitting every four-mode matrix entry. In the weak-port model let \(m^p_{ab}\) be the calibrated matrix element for the physical port on species \(p\), in a fixed phase convention. For a chosen row and sign of the transition table use the real waveform
\[
 f_{p,A}(t)=\sum_{a>b\text{ in }A}
 \left[\frac{A_{ab}}{m^p_{ab}}e^{-i(E^p_a-E^p_b)t}
       +\text{complex conjugate}\right].
\]
Multiply the two or four associated waveforms and scale by the required coefficient divided by the link or mixer prefactor. In first-order resonant averaging every species occurs exactly once, so the surviving tensor is the product of the desired axes. A common support can add the two relevant pump products. This gives six two-line waveform templates per spectrum, each specified by single-port calibration, when ports of a given species are proportional. The bandwidth and intermodulation problem remains. The [formal frequency audit](results/r8/check_d8_tones.log) groups translations and finds three distinct two-port supports (each with 16 real lines) and six four-port supports (128 lines each) per fine position for D140. It treats energy differences symbolically, and assumes the generic detunings stipulated in §2. The terminal count is important for evaluating whether a proposed coupler is physically credible.

## 7. A precise all-ratio exclusion with the rings removed

**D142.** Consider exactly the two-ququart matching array above with
\[
               H_{\rm pair}= U Q-\sum_{v,t}g_t T_{v,t},
               \qquad U,g_0,g_1,g_2>0 .                            \tag{14}
\]
These four couplings may be comparable or unequal. No high or low ratio is required. The hypotheses are the three specified bare exchange directions, the matching interaction, translation invariance, the four-level truncation and compatible closed periods. The conclusion is that **throughout the positive orthant** the ground phase is three Abelian toric codes. In particular no perturbative order in these four couplings can give a non-Abelian phase. The restriction concerns precisely the exchange algebra of (14).

Assign each seam to its unique changing endpoint as in §3. Let \(S_i=1-2Q_{e_i}\) for the three owned seams, indexing the seam unaltered by \(T_i\) with \(i\). The \(S\)'s commute, as do all \(T\)'s. The two triples at distinct vertices commute in every pairing. Within one vertex \(S_i T_j=(-1)^{[i\ne j]}T_j S_i\). The central signs are \(B_v=S_0 S_1 S_2\) and \(D_v=T_0 T_1 T_2\). For fixed signs \(b,d\), a representation is the parity-\(b\) space of three binary spins with \(S_i=Z_i\) and \(T_i=X_{i+1}X_{i+2}\) except for a factor \(d\) on \(T_0\). This is the only irreducible block, since the two independent translations connect all four diagonal words and phases can be fixed by translating a chosen word. Equivalently the two noncentral pairs generate \(M_4\). Multiplicities and global sign relations are allowed. The full Hamiltonian is a sum of commuting vertex problems in these algebras.

For fixed \(b\) the \(d=+1\) block has negative hopping on all edges of a tetrahedron, hence a unique strictly positive ground vector. Taking absolute values gives a lower bound on the \(d=-1\) energy by that ground energy. Equality would require consistent relative phases on all edges of the positive vector, impossible because a triangle using the three different translations has negative product of hopping signs relative to \(d=+1\). To compare \(b\)'s at \(d=+1\), take both parities together and Fourier transform the three auxiliary spins. The hopping part becomes diagonal. The seam term now has negative single-bit hops \(-U/2\) on a connected cube. Its unique positive ground vector is invariant under global bit reversal, which represents \(B_v\). Thus \(b=d=+1\) strictly wins for every positive choice. There is a positive volume-independent gap given by the least separation to any competing local eigenvalue, for fixed parameters. The [exact algebra audit](scripts/check_d8_limits.py) checks both graphs and the sign obstruction without diagonalization.

To see attainability and the phase, start in the space with no mismatches and \(D_v=+1\) everywhere. The evenly weighted flat orbits give \(4^3\) states. Inside each winning local matrix algebra a unitary takes its all-positive-\(S\) word to the local ground line, extended by the identity in the other central sectors. These bounded-support unitaries commute between vertices and can be scheduled in bounded depth. Their product maps that entire reference space onto the ground space of (14), with inverse obtained by undoing the local rotations. Matching and duplication as in §4 without the sign give the three toric codes. This argument fixes every local block and does not presume independent global sign choices. At any fixed positive couplings the rotated Hamiltonian has the same ground kernel as the unsigned commuting code and a positive gap, giving the convex gapped interpolation. D142 isolates the effect of allowing even one additional **type** of native interaction.

## 8. Compact circuit on one upward triangle

**D143** changes just one product in D140. In \(M'_1\) replace \(Z_{1,2}\bar Z_{1,0}\) by \(Z_{1,0}\bar Z_{1,2}\). They agree on any matched patch. This small change puts **all** pair and ring contacts inside upward elementary triangles. There are no connections through the interior of downward triangles. Use \(UQ-g\sum_{v,t}T_{v,t}M_{v,t}'\) with this replacement, or just repeat the following table on \(A=v,B=v+d_0,C=v+d_1\) with additive constant \(3U/2\) per triangle.

![The six ports and every driven product of D143](results/r8/mixer.png)

The numeral after a vertex is \(s\), and the subscript on a matrix is the opposite corner in its own ququart. The table is generated from [mixer.json](results/r8/mixer.json). [triangle.json](results/r8/triangle.json) groups the very same terms around the vertex whose potential changes, useful for perturbation theory. Each ququart participates in three upward triangles. The three pair supports and five four-port supports per triangle accommodate all twelve products. The two different rings on the shared four-port support use different transition lines. The [independent contact audit](results/r8/check_d8_triangle.log) translates each row into the unique upward triangle that contains it and verifies (3) again. The noncommuting two-step example now has amplitudes 2 and 1. The only change in the stability proof is a bounded-range replacement of the terms annihilating the local seam vacuum.

Among the 2,304 choices of the two decorated moves, ordered pair of independent coordinate reads, two complementary orientations per single read, and central–central versus remote–remote joint reads in each move, 192 have five translated four-port supports, the rest six. See [enumeration](scripts/check_d8_ports.py) and [counts](results/r8/check_d8_ports.log). This enumeration is narrower than the six-product lower bound and does not optimize over all circuit layouts.

### One possible passive mixer model

The coupling element can be a flux-modulated symmetric SQUID with a small loop inductance, biased at the zero of its signed Josephson energy. In a lumped-element idealization let the phase at this element be the linear combination \(\eta\sum_{p=1}^6 \xi_p\phi_p\) of the six mode quadratures. Coupling inductors or mutual flux taps set the participation coefficients \(\xi_p\). The proposal requires weak participation \(\eta\), no appreciable independent low-frequency coupler mode, and control of the static linear circuit after loading. A flux modulation sets
\[
 H_{\rm mix}(t)=-E(t)\cos\left(\eta\sum_p \xi_p\phi_p\right),
\]
where the constant part of the cosine is immaterial. The distinct-port quadratic and quartic coefficients are \(+E(t)\eta^2\xi_p\xi_q\) and \(-E(t)\eta^4\xi_p\xi_q\xi_r\xi_s\). The factorials cancel in both. This is one Josephson potential. The six ports need not imply any six-body term in the retained spin Hamiltonian. This is a proposed extension of the four-port SQUID principle to a passive summing network. The flux-participation assumption is an engineering requirement, without a claim that a six-port coupler has already achieved it.

For each row of the table with support \(I\) and signed energy \(J_I\), add to \(E(t)\) the product of §6's \(f_{p,A_p}\) for \(p\in I\) times
\[
             \frac{(-1)^{1+|I|/2}J_I}
                  {\eta^{|I|}\prod_{p\in I}\xi_p}.
\]
Here the row specifies the axes as well as \(I\). The pump may be synthesized as a sum of products and the SQUID response linearized or predistorted within its range. A sign change is a pump phase. The six distinct spectra ensure that, at the minimal degree, any resonant monomial uses one factor for every selected port and the specified transition on each. [Formal Bohr differences](scripts/check_d8_triangle.py) give \(6\cdot8+6\cdot128=816\) different real lines for the combined waveform, with no coincident formal signatures. There are three translated frequency assignments in the six-ququart supercell. Higher-degree terms on the same ports and elastic spectators can be exactly resonant. They are **not** removed by frequency selection. At first order in the pump they are suppressed by two further powers of \(\eta\) relative to each selected row for fixed mode matrix elements with bounded moments, as follows also by Taylor expansion of the cosine between low eigenstates.

For an experimental test let \(d_{\rm off}\) bound from below the unwanted nonzero detunings from the chosen lines, including leakage out of the four-state manifolds. Let \(A_{\rm pump}\) bound the incident absolute Fourier weight of \(E(t)\) in energy units. Require this weight within the coupler's range, \(A_{\rm pump}/d_{\rm off}\ll1\), and local static errors, resonant corrections of scale \(O(\eta^2(U+g))\), and off-resonant shifts of scale \(O(A_{\rm pump}^2/d_{\rm off})\) all below the stability tolerance for fixed \(\lambda\). Additional beat resonances, low parasitic modes or poor matrix elements can invalidate this estimate. At the level of the finite resonant approximation one can first reduce \(\eta\) and then take the overall energy \(U\) small at fixed \(g/U\), since \(A_{\rm pump}\) is linear in \(U\) for fixed participation. This trade increases the required coherence time. Only the four-level Hamiltonian has the theorem. Neither a circuit with unspecified fabrication errors nor the lab-frame time evolution is covered by that proof.

## 9. Reproduction and evidence for both layouts

Run in this directory. The wrapper sources the supplied environment, uses its Python with bytecode disabled and times jobs serially.

~~~sh
zsh scripts/d8_run.zsh d8_terms d8_doublets check_d8_doublets check_d8_cluster check_d8_six check_d8_triangle \
  check_d8_tones check_d8_ports check_d8_limits check_d8_category check_d8_nf d8_figure
~~~

* [Generator](scripts/d8_terms.py) writes the three lists. The [independent cluster code](scripts/check_d8_cluster.py) reads the lists, with [D140](scripts/check_d8_six.py) and [D143](scripts/check_d8_triangle.py) entry points. It uses vertex incidences and direct character multiplication. It never imports the constructor.
* [Category code](scripts/check_d8_category.py) checks the associator argument and holonomy representatives. The frozen unmodified [verification call](scripts/check_d8_nf.py) gives [NF PROVED twice](results/r8/check_d8_nf.log) on the [twisted binary](results/r8/binary_type_iii.spec.json) and [untwisted dihedral](results/r8/dihedral_eight.spec.json) fusion inputs. Each has 64 positive fusion entries and 512 associator entries. This verifies the two rank-eight inputs. The centre equivalence is proved in §4. No full rank-22 braided table was submitted.
* [Frequency check](scripts/check_d8_tones.py), [layout search](scripts/check_d8_ports.py), [restricted bounds](scripts/check_d8_limits.py) and [diagram code](scripts/d8_figure.py) have matching logs under [results/r8](results/r8). Rendering uses rsvg-convert. Where the sandbox blocks the final clock-rate sysctl of /usr/bin/time -l, the Python process also reports elapsed time and Darwin peak RSS through resource.getrusage. The tests are exact, with no spectral fitting or numerical many-body calculation.
* The open hardware step is to find a resolved pump spectrum with leakage, heating and parasitic terms below the gap scale at an experimentally credible bandwidth. On the theory side a concrete moderate ratio with a uniform gap would remove the remaining scale ambiguity. The algebraic no-go in §7 applies to the ring-free model without either small-ratio qualification.

## 10. Five doublets with twelve shared drive frequencies

**D144.** This version uses only physical spin-\(1/2\) axes. It trades frequency crowding for more passive junctions. The cell is five two-level circuits \(A,B,C,D,F\) at each fine site, with one four-terminal interaction type, transverse and longitudinal links and a field. Here the letters refer to species at a single site and are independent of the location labels in the §8 figure. The [literal list](results/r8/doublets.json) gives all thirteen products shown below.

![D144 doublet positions and Pauli products](results/r8/doublets.png)

### Hamiltonian and reduction

In the following table a letter stands for its Pauli \(Z\), and \(P_j\) means species \(P\) at \(v+d_j\). A letter without subscript is at \(v\). Write \(X(P_j)\) for the transverse operator. Define
\[
\begin{split}
 Q'_v={}&(1-F)/2+(1-A C_3)/2+(1-A B F D_5)/2+(1-B F C_1 D_1)/2,\\
 L(R,S)={}&(1+R F+S F-R S)/2,\\
 T_0={}&X(D_0)X(A_1),\quad T_1=X(C_2)X(B_3),\\
 T_2={}&X(C_4)X(D_4)X(A_5)X(B_5),\\
 H_{144}={}&\sum_v\left[UQ'_v-g\{T_0 L(B,C)+T_1 L(A,B_4)+T_2\}\right].
\end{split}                                                       \tag{15}
\]
This gives one longitudinal field, three two-spin products and nine four-spin products with signed strengths \(-U/2,-g,-g/2,+g/2\). The four-spin terms are the same physical product of four loop currents, with longitudinal or transverse taps. Two are all longitudinal, six have two taps of each kind and one is all transverse. The constant is \(2U\) per cell. Each product acts on distinct qubits. The fifth spin \(F\) supplies a common sign so that every product has arity one, two or four. It is a real energetic degree of freedom in the tensor product. It is conserved in (15) and costs \(U\) in its pinning field alone if reversed.

To derive (15), set the three central \(Z\)'s of orientation zero equal to \((A,AB,B)\), and those of orientation one equal to \((CD,C,D)\). These are even words with no redundancy on the four data spins. The three \(X\)'s are correspondingly \((X(B),X(A)X(B),X(A))\) and \((X(C)X(D),X(D),X(C))\). In the common vacuum of \(Q'_v\), all \(F=1\), and the remaining three checks at \(v\) are exactly the matching equations. The pin is also included in every local vacuum used for (5)–(7). The mismatch action of all three moves is identical to §3. \(B,C\) read \((-1)^{y_2},(-1)^{z_0}\). The other two controls \(A,B_4\) read \((-1)^{y_0},(-1)^{z_2}\) since the last one is an opposite copy of orientation one's bit zero. Their combined phase is \((-1)^{y_2z_0+y_0z_2}=(-1)^{y\cdot z}\). The two signs use other colours only. Every \(L\) is even an involution off the vacuum, by treating \(RF,SF\) as two commuting signs. The three translations are still dependent only in **syndrome**, with the nontrivial full flip on return.

The proof of (3) applies without changes to its constants. Equations (4)–(12) apply with \(Q=\sum_v Q'_v\), including all the pins, and with the same signed full star on the data. Thus this is the same R1/L1 statement on the entire five-spin tensor product. In particular the fifth spin has not been projected away as an infinite-energy assumption. The [independent doublet checker](scripts/check_d8_doublets.py) uses the physical Pauli list, reconstructs the dual edges, checks the eight data flips, and sums the exact signed paths on all 64 backgrounds. It also checks the balance formula and frequency count below. See its [output](results/r8/check_d8_doublets.log).

### Device mechanism

A useful idealized doublet is an inductively shunted symmetric split junction with two normal coordinates \(\phi,\chi\), a fast \(\chi\) mode and external bias \(\theta\):
\[
 h_p=4E_\phi n_\phi^2+4E_\chi n_\chi^2+
       (L_\phi\phi^2+L_\chi\chi^2)/2-2E_J\cos\phi\cos(\chi+\theta).
\]
Here \(L_\phi,L_\chi\) denote inductive **energies**. The two branch phases are \(\phi\pm(\chi+\theta)\). Choose the lowest two states of opposite \(\phi\) parity with a gap to all other modes, nonzero anharmonicity and \(\sin\theta\cos\theta\ne0\). The two modes form one retained doublet. The fast oscillator is never used to carry a spin.

Inductive pickup of \(\phi\) supplies the transverse port and pickup of \(\chi\) supplies the longitudinal one. In the real parity basis the projection of \(\sin(\eta\phi)\) is exactly proportional to \(X\), and that of \(\sin(\eta\chi-c)\) is diagonal. Choose \(c\) to cancel the latter's trace, using the argument of the two-state trace of \(e^{i\eta\chi}\) for small participation \(\eta\). Its projection is proportional to \(Z\). The required nonzero matrix elements occur on an open set. For example start with the separated oscillators and a faster \(\chi\). The lowest \(\phi\) transition has nonzero position element. Force balance gives
\[
 L_\chi\langle\chi\rangle_n=-2E_J\langle\cos\phi\sin(\chi+\theta)\rangle_n.
\]
The two expectations on the right differ at zeroth order in \(E_J\), since for \(\phi\)-vacuum variance \(w>0\), \(\langle\cos\phi\rangle_{0,1}=e^{-w/2}(1,1-w)\). Thus for small nonzero \(E_J\) their longitudinal difference is nonzero. The same oscillator formula at level two has polynomial \(1-2w+w^2/2\), giving a nonzero first-order anharmonicity at the stated bias. These checks establish port availability in the ideal element, without fixing a precision sweet spot.

For a four-terminal product, send one such coordinate \(u_j=\eta_j\phi_j\) or \(\eta_j\chi_j-c_j\) per terminal into a balanced set of signed flux loops. In the small-self-inductance, dispersive coupler approximation take their energies proportional to \(\cos(\sum_j s_j u_j)\). Flip winding directions for \(s_j=-1\), and offset the bias by a half-flux quantum for a negative coefficient. The exact identity, for \(n=2,4\), is
\[
 \sum_{s_1=1,\ s_2,\ldots,s_n=\pm1}\Big(\prod_j s_j\Big)
                 \cos\Big(\sum_j s_j u_j\Big)
       =2^{n-1}(-1)^{n/2}\prod_j\sin u_j.                          \tag{16}
\]
All terminal operators commute because they belong to distinct qubits. The identity follows by expanding each cosine into its two exponentials. It removes the lower-arity terms already in the ideal Josephson potential, without a high-order virtual process. Truncating the product then factorizes across terminals. One can equalize the projected strengths by calibrating participation or the common branch energy. The assumed balanced branches and the cancellation of static inductive loading are hardware conditions. The phase offsets and matrix elements are local port calibrations. The spin couplings in (15) are rational multiples of the two specified scales.

The longitudinal terms are static. Set the pin splitting by a field or detuning. In the rotating frame of the four data species multiply the projected coefficient for a product with transverse set \(S\) by
\[
                        \prod_{p\in S}2\cos(\omega_p t).
\]
The time average of each addressed \(\sigma^+ e^{i\omega_p t}+\sigma^- e^{-i\omega_p t}\) with its factor is \(X\). Every transverse set in (15) has different species, so generic frequencies select the product. Longitudinal spectators of a repeated species have no transverse line in the projected operator. The two sets \(\{D,A\},\{C,B\}\) each take two real frequencies, reused on four products each. The set \(\{A,B,C,D\}\) needs eight, giving **twelve distinct frequencies and 24 uses** per cell. No pulse sequence implements the signed star. It comes from the third-order virtual resonance of (15).

The price in the direct realization of (16) is eight balanced cosine branches per four-port contact and two per two-port contact, hence 78 passive branches per cell before any sharing, with a separate pin field. There are five retained qubits. The passive network is a serious limitation to judging the proposal by the qubit count alone. The arm signs and the product frequencies are tied by (16) and the rotating-frame construction. No fabricated balanced six- or four-port network is assumed to have met the required tolerances.

Require weak loading, separation from all omitted oscillator and coupler modes, and drive strengths small compared with unwanted sideband and leakage detunings. In particular require the **branch** energies times their relevant matrix elements to be dispersive before relying on the reduced spin strength. As in §8, static offsets, branch imbalance, Stark corrections and off-resonant scattering must leave local errors smaller than the stability tolerance at the chosen \(g/U\). For a finite set of initial low levels and pump frequencies, nonzero detunings can be required at generic separated anharmonic spectra, with no claim about all high-order multiphoton resonances. The result concerns the ideal autonomous spin Hamiltonian during the validity of the truncation. For (15) reproduce the contacts and check with

~~~sh
zsh scripts/d8_run.zsh d8_doublets check_d8_doublets
~~~


### Verification record

The [serial run](results/r8/replay.log) includes the three ququart files, the five-doublet file, the two fusion inputs and both figures. [check_d8_release.py](scripts/check_d8_release.py) checks the handoff, local references, input tables, process timing records and [digests](results/r8/checked.sha256). Run the §9 command followed by `zsh scripts/d8_run.zsh check_d8_release` to regenerate these checks. The two-scale argument in §5 adapts the spectral-flow method used in the [program's earlier perturbative analysis](../B/FLAGSHIP_NATIVE.md).
