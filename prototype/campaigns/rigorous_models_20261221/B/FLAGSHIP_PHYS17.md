# Why a finite positive sign interaction removes the second-order window

Thread B · Round 27 · [B453–467](CARDS.md#round-27) · [prior work](NOVELTY.md#round-27) · [independent checker](scripts/p27_independent.py) · [exact data](results/phys17/direct.json)

**B465.** Consider the six-atom magnets [B378](FLAGSHIP_PHYS12.md) and [B449, B451](FLAGSHIP_PHYS16.md). Remove **every** kinetic projection. Replace the forbidden populations by finite pair energies. Keep the full spatial tail of each density channel. In the class specified in §1, for **every fixed** \(0<V/J<\infty\), a locally indistinguishable ground band of fixed rank cannot have a gap bounded below by \(c\,t^2/J\) with \(c>0\) down to zero drive. This includes ranks 8 and 22. The statement concerns eigenvalues of the microscopic Hamiltonian, with the thermodynamic limit taken first.

The C atom already exchanges with a clock at strength J when the weak lasers are off. Its fluctuating excited population sees the product \(q=s_xs_y\) of two outgoing signs. Reading more than one copy of q favors alignment. The intended star reverses the products of two neighboring atoms, so it leaves the zero-drive ground space. There is a potential escape. The vertex can enter one polarization and leave the opposite one by reversing the **same** edge twice. This flips two outgoing signs together and preserves q. The amplitude between C configurations need not vanish. Its part that would change the signs is imaginary and antisymmetric in the C amplitudes. A local estimate for the interacting C ground state suppresses it even in the finite-drive problem.

![How different incoming flips and a repeated flip affect the signs](results/phys17/signs.svg)

Write \(x=t/J\). On even square tori of both periods at least six let \(P_r\) project onto the lowest r levels counting multiplicities. If \(E_{r+1}=E_r\) there is no gap above that band. Otherwise assume local indistinguishability, i.e. each fixed-support observable of norm at most one compresses within \(o_L(1)\) of a scalar times \(P_r\), at each fixed x. Then
\[
 \boxed{\quad
 \lim_{x\downarrow0}\ \limsup_{\min(L_x,L_y)\to\infty}
          \frac{E_{r+1}-E_1}{Jx^2}=0 .
 \quad}                                                               \tag{1}
\]
Use (1) on sizes and drives with the hypothesized isolated band. Equivalently the bound holds on any sequence of such drives tending to zero, with local indistinguishability in the inner limit. In fact only a single sign observable is needed. Equation (23) gives a finite-volume inequality with its error retained. No scalar spectral gap, expansion of an extensive band, or topological stability theorem is assumed. For a vertex with two separately resolved transitions, [B466](#ladder) gives a cubic upper bound by a shorter argument.

This settles the **obstruction alternative** for the specified positive-tail class. There is no positive R1 double here. The ideal reference phases are integral L1, \(\mathcal Z(\mathrm{Vec}_{S_3})\) and \(\mathcal Z(\mathrm{Vec}_{D_4})\), with \(D_4\) of order eight. A smaller gap, order inside a symmetry-broken phase, a finite interval away from zero, or a joint change of interaction and drive is outside (1).

<a id="atoms"></a>

## 1. Six atoms and finite interactions

Use one translation of the square lattice. The vertex holds T, S, F and the northeast square holds A, B, C. All terms below act on at most two atoms before any change of coordinates. There is no condition on an allowed move. Use \(E^R_{ij}=|i\rangle\langle j|_R\) and \(n_R=1-E^R_{00}\) for markers \(R=A,B,C,F\).

| Atom | Levels | Coupling |
|---|---|---|
| T | \(j\in\mathbb Z_n\), \(n=3,4\) | \(X|j\rangle=|j+1\rangle,\ Z|j\rangle=e^{2\pi i j/n}|j\rangle,\ L|j\rangle=|-j\rangle\) |
| S | \((s_x,s_y)\in\{\pm1\}^2\) | diagonal signs, \(F^x,F^y\) flip one sign each |
| F | \(0,+,m,-\) | reference and a spin-one triplet |
| A, B | \(0,+,-,e\) | orientations and an excitation e that can transfer |
| C | \(0,+,-\) in mixed, also f in paired | oriented excitation, optional extra level |

The clock convention for \(n=4\) is the proof basis of [B451 §1](FLAGSHIP_PHYS16.md#axes). On the bare quartet both X and Z can be made doublet flips. The reflection acts on a single atom. The product \(q_i=s_x(i)s_y(i)\) selects two levels of **one** S atom. Write
\[
 N_i=F^x_iF^y_i,\qquad H_i=F^x_{i-\hat x},\qquad K_i=F^y_{i-\hat y}.
\]
Use \(0,1,2,3\) counterclockwise from the southwest corner. In J units use one-way lines, adding their adjoints once in the Hamiltonian,
\[
\begin{aligned}
 Y_i={}&(E^F_{+m}+E^F_{m-})(H_i-iK_i)
                 +x(E^F_{+0}L_i+i E^F_{-0} N_i),\\
 Y^0_p={}&E^B_{e0}E^A_{0e}
    +\sum_{\sigma=\pm1}(E^A_{e\sigma}Z_0^\sigma+E^B_{\sigma e}Z_2^{-\sigma}),\\
 Y^{\rm mixed}_p={}&Y^0_p+\sum_\tau E^C_{0\tau}X_3^{-\tau}
  +x\left(\sum_{\sigma,\tau}E^A_{\sigma0}E^C_{\tau0}
             +\sum_\sigma E^B_{\sigma0}X_1^{-1}\right),\\
 Y^{\rm paired}_p={}&Y^0_p+E^C_{0f}X_1+\sum_\tau E^C_{\tau0}X_3^{-\tau}
  +x\left(\sum_\sigma E^A_{\sigma0}E^C_{f0}
             +\sum_{\sigma,\tau}E^B_{\sigma0}E^C_{\tau0}\right).
\end{aligned}                                                         \tag{2}
\]
Here \(\sigma,\tau=\pm1\). Take mixed for B451, paired for B378 and B449. Define the dimensionless Hamiltonian
\[
 {\cal H}=3\sum_i(n_F+n_A+n_B)_i+\sum_p n_{C_p}
             +{\cal U}-\sum_{i,p\ {\rm per\ cell}}(Y_i+Y_p+\mathrm{h.c.})
          ={\cal H}_0+x{\cal H}_1 .                                    \tag{3}
\]
The last sum pairs each vertex with its northeast square exactly once. Physical energies in (1) are those of \(J{\cal H}\).

### A complete density law

Let \(v=V/J\). A concrete choice uses the inverse sixth power of the actual three-dimensional separation in lattice units with shortest periodic images. Each marker pair has a positive coefficient \(u_{ij}=v\,c_{ij}/r_{ij}^6\), with species ratios in [§7](#numbers), or \(c_{ij}=1\) in a common-strength comparison. Use **all** distances. For sign selection include
\[
 \sum_{\substack{R=A,B,C\\i,j,\sigma}}
 w^R_{ij} E^{R_i}_{\sigma\sigma}\frac{1-\sigma z^R_j}{2},
 \qquad (z^A,z^B,z^C)=(s_x,s_y,q),\qquad
 w^R_{ij}=v\,c_{R_iS_j}/r_{R_iS_j}^6 .                                \tag{4}
\]
There is no selector on the e or f level. For each unordered marker pair include \(u_{ij}n_i n_j\) except as follows. On an R,C pair with \(R=A,B\) define the affected set
\[
\begin{array}{c|cc}
 & I_A & I_B\\\hline
 {\rm mixed}&\{+,-\}&\varnothing\\
 {\rm paired}&\{f\}&\{+,-\}
\end{array}
\]
For \(C_j\) in \(I_R\) replace the contribution by
\[
                  u_{ij}\left[(1-n_{R_i})+\lambda_{ij} n_{R_i}\right]
                                    E^{C_j}_{I_R},                     \tag{5}
\]
where \(E_I\) is the sum of population projectors in I. For C outside the set keep the ordinary pair cost. The reference level now has its finite blockade energy, including when other atoms are excited. A concrete test uses \(\lambda_{ij}=1/2\) at all separations, so promoting R halves the affected price. Taking 1 gives the union of pairs as in [B431](FLAGSHIP_PHYS15.md#finite). Both continue the external repulsion inside the cell. The proof also covers reducing the price to zero on the intended same-cell occupied pair, leaving all translated penalties in place. The last choice needs spatial selectivity. Include A–B at all distances, or omit the intra-square entry of mixed as in B451. The proof permits any nonnegative A–B shift. There are no other diagonal terms besides (3)–(5) and the ordinary marker pairs. In particular the data alone have no imposed magnetic energy.

**Physical screen.** The intended platform is a multilayer array of \(^{87}\mathrm{Rb}\) and \(^{133}\mathrm{Cs}\) optical tweezers. Light shifts supply J and \(3J\). Resolved dipole exchange transfers e. Raman sidebands supply bond-dependent exchange on the T and S transitions, with the two spin-one quadratures separated by a quarter cycle. Pair excitation supplies the weak A,C source and the paired B,C source. Mixed uses a weak B,T exchange instead. State-dependent dressing supplies the diagonal populations including a selectively interacting reference. At \(V=2J,\ t=J/5\) there are four strengths \(J,3J,V,t\), with \(V/2=J\). Fixed radial coefficients are properties of the species, and the analysis also tests arbitrary fixed shifts. The equality of addressed matrix elements, contrasts of the internal levels, isolation of exchange lines and cancellation or absence of direct data fields are model assumptions. Actual dispersion measurements do not establish that selectivity. No deliberate three-atom turn, circuit, or extra register is used.

### Exact hypotheses for the obstruction

* Translation-invariant pair tables have bounded incident sums, uniformly on the tori at fixed v. Nonnegative branch-independent C–C repulsion and nonnegative, sign-independent diagonal costs for an excited F are allowed. The latter are absent on its reference. Take them independent of F polarization in (3). All other marker repulsions depend only on occupation except (5), with \(\lambda_{ij}\ge0\). In (5) all reference entries of a given R are the same for all letters in \(I_R\). Decreasing those entries when R is excited is allowed. The two sets partition the nonzero C letters.
* In (4) the weights are nonnegative with equivalent opposite orientations. For C require a common \(w>0\) on two translates differing by \(\hat x\), and similarly by \(\hat y\), meaning a lower bound on each weight, with offsets fixed as the size grows. These can be far out in the tail. No such lower bound is needed on A or B. A common, sign-blind price on C alone does not satisfy this contrast hypothesis.
* Strong and weak lines are (2), with the separate variant in §6. The theorem allows the stated density tails without truncation. Unlisted resonant transfers between different cells, a sign-dependent direct S–S interaction, and attractive or sign-changing contrast kernels are outside these hypotheses.

For example in **B459** take S at height zero and C above the square center at height \(1/2\). Try a dipolar selector \(v(1-3\cos^2\theta)/r^3\) on C with normal polarization. Its four nearest weights vanish. At \(r^2=11/4\) there are eight weights with angular factor \(8/11\), including both required pairs. All farther weights are positive, with finite incident sum. The obstruction applies even to this attempt to suppress the closest contacts.

<a id="trials"></a>

### Smallest repairs

**B453–456.** The mixed C drive sends a vacant C to two orthogonal levels with squared norm 2. No diagonal penalty removes that column. If its amplitude is reduced to x, the A,C pair, B single and C-only entrances have different parities of \((n_A+n_B,n_C)\) conserved by the remaining strong lines. None of their separate two-visit returns involves all four clocks. If the strong drive is instead \(E^C_{+-}X_3+\mathrm{h.c.}\), it preserves C occupation and the first two entrances still cannot meet. Finally, couple the two excited C letters with opposite amplitudes multiplying \(X_3-X_3^\dagger\) from the reference. The common dark space on a quartet has \(X_3^2=1\), of rank two. Its projector annihilates the adjacent Z under compression since \(X^2 Z=-Z X^2\). These are tests of the original return, not exclusions of all models with these changes.

**B457–458.** A phase on each arm of a star with two upper C states is removable. On one such probe with four equal-weight signs, let the two costs be \(u+kw',u+(4-k)w'\), where k counts negative signs, \(u\ge1,w'>0\). Write its ground energy as \(-y_k\). Setting \(U=u+2w'\) and \(z=(2-k)^2(w')^2\), elimination gives
\[
 y=\frac1{U+y-\sqrt z}+\frac1{U+y+\sqrt z},
 \qquad z=(U+y)^2-2-2U/y .                                             \tag{6}
\]
Here \(0<y\le1\) by comparison with two costs equal to one. The last function is increasing with second derivative \(2-4U/y^3<0\). Thus y is strictly convex in z and \(y_0-4y_1+3y_2>0\). The product-of-four-signs Fourier coefficient of the energy is \(-(y_0-4y_1+3y_2)/8\). Every one- and two-site diagonal table gives zero, even on restricting each sign atom to one representative of each q. This excludes exact pairwise compensation of **that isolated probe**. It makes no assertion that compensation must be exact for a phase at a fixed drive.

**B462.** Changing \(i E^F_{-0}N\) to \(E^F_{-0}N\) makes the source cross term proportional to \(\operatorname{Re}(H-iK)^2=0\) in the ideal triplet. The response is \(14/15\) on every input. [Algebra checks](scripts/p27_cards.py) · [results](results/phys17/cards.log).

<a id="start"></a>

## 2. B463. The true zero-drive ground space

Let \(M=\sum_i(n_A+n_B+n_F)_i\), and let \(N_s=L_xL_y\). Both the carrier count \(n_A+n_B\) per cell and each \(n_F\) commute with \({\cal H}_0\). A C excitation has **zero** weight in M. Change frame by multiplying the ket on each C letter c by the following clock operator,
\[
 U_p(0)=1,\quad U_p(\tau)=
 \begin{cases} X_3^\tau&{\rm mixed},\\ X_3^{-\tau}&{\rm paired},\end{cases}
 \qquad U_p(f)=X_1^{-1}\quad{\rm paired}.
\]
All factors commute. Work with \(U^\dagger{\cal H}U\) throughout the proof. The C transitions are now scalar. An L source on site i carries the real symmetric permutation \(X_i^{-\ell}L_i X_i^\ell\) where \(\ell\) is the sum of the incident C exponents. The Z contacts on adjacent squares also transform. We never drop their C dependence in the full Hamiltonian.

At \(M=0\) the transformed operator is a scalar C Hamiltonian \(D(q)\) at each fixed product word. With \(u_{p,c}\) denoting 1 plus the total reference cost on letter c, put
\[
\begin{aligned}
 W_p&=\tfrac12\sum_j w^C_{pj},\qquad h_p=\tfrac12\sum_j w^C_{pj}q_j,\\
 d_{p,\pm}&=u_{p,\pm}+W_p\mp h_p,\qquad d_{p,f}=u_{p,f},\\
 D(q)&=\sum_{p,c\ne0}\left(d_{p,c}E^p_{cc}-E^p_{c0}-E^p_{0c}\right)
                         +\sum_{p<r}U^{CC}_{pr} n_{C_p}n_{C_r}.
\end{aligned}                                                         \tag{7}
\]
Here \(u_{p,+}=u_{p,-}\), and f terms are omitted for mixed. Choose a constant \(d\ge1\) bounding the maximum local cost \(d_{p,c}+\sum_r U^{CC}_{pr}\), including all \(|h_p|\le W_p\), and the reference sum released by any one occupied carrier. Translation invariance makes each relevant row sum equal to the column sum for that pair of species. Write \(e(q)\) and \(\phi_q>0\) for the lowest energy and normalized positive vector of (7). Simplicity at finite volume follows from real nonpositive hopping and connectivity through the vacancy. Define \(e_*=\min_q e(q)\), and use D for the operator diagonal in q with blocks (7) extended over the other sites.

### The sign energy in an interacting environment

Holding everything else fixed, exchange the two C leaves at p to replace \(h_p\) by its absolute value. Let \(D_e\) be the exterior with this C vacant, and \(W\) the repulsion from the exterior when this C is occupied. Let \(v_0,v_c\) be the slices of the normalized scalar ground vector. With \(B=D_e-e(q)+W\ge0\) by the variational principle,
\[
 v_c=(B+d_{p,c})^{-1}v_0,\quad
 (D_e-e(q))v_0=\sum_{c\ne0}v_c,\quad
 \|v_0\|^2\ge1/4 .                                                     \tag{8}
\]
These equations also hold along the independent field interpolations. In the normalized \(v_0\) state the expectation of \(B+d_{p,+}+h_p\) is at most \(d+3\). At \(h=h_p\ge0\), put \(z=B+u_{p,+}+W_p\). The difference \((z-h)^{-2}-(z+h)^{-2}\) is at least \(4h/z^3\) by scalar functional calculus. Differentiating the simple eigenvalue and applying scalar Jensen to its spectral measure gives
\(-\partial_h e=\|v_+\|^2-\|v_-\|^2\ge h/(d+3)^3\).
Increasing every absolute field to \(W_p\) makes the minimum simultaneously attainable by a constant q. In particular
\[
 e(q)-e_*\ \ge\
 \sum_p \frac{W_p^2-h_p^2}{2(d+3)^3}
 \ \ge\ b\sum_i \eta_i,\qquad
 \eta_i=[q_i\ne q_{i+\hat x}],\qquad b=\frac{w^2}{2(d+3)^3}>0 .         \tag{9}
\]
Indeed \(W_p^2-h_p^2\) is the product of the sums of positive- and negative-sign weights. Use one fixed translated pair per p. The vertical inequality separately holds with the same b. Thus the minimizing words have constant q. This extends the field estimate in [B431 §2](FLAGSHIP_PHYS15.md#finite). It requires no assumption about a uniform excitation gap of (7).

### Why releasing a reference price cannot win

An occupied F costs at least one. On a single occupied A or B the off-diagonal operator norms are bounded by the scalar six-state tree with two leaves at each e and an e-to-e bond. The vector with components \(1,1,2,1,1,2\) has adjacency eigenvalue 2. Taking norms of the data amplitudes gives a lower bound \(3-2=1\), regardless of the transported clock phases. With both occupied there is no transfer and each costs at least \(3-\sqrt2\). Thus the detunings and all the non-C strong lines together dominate M. It matters here that a carrier can **lower** the C costs in (5).

Fix a pattern of carrier occupations, their locations and the signs after taking the preceding form bound. Consider a C site p and a group \(I_R\). By dropping the positive occupied part of (5), we lose at most a fraction \(\theta_{pR}\) of its reference field. This fraction is the weighted fraction of occupied R sites in its row, zero when the denominator vanishes. Thus \(\sum_p\theta_{pR}\le\sum_i n_{R_i}\). Represent the remaining diagonal field as the mean of fields with whole reference groups deleted independently with probabilities \(\theta_{pR}\). The lowest energy is concave in the matrix, so it suffices to bound the gain per complete deletion.

For a deleted group separate out the affected leaves with their creation and removal and their costs **including** the sign read but excluding C–C repulsion. A singleton f costs at least 1. The two oriented leaves cost at least 1 each and one at least \(1+w\), since at least one positive read mismatches one of them. The extracted star is bounded below by \(-(1-\gamma)I\) where
\[
 \gamma=\frac{w}{8(1+w)},\qquad
 1-\gamma>\frac{1}{2-\gamma}+\frac{1}{2+w-\gamma}.
\]
This is a Schur complement with a vacancy and two leaves. The [positive numerator](results/phys17/bounds.log) proves it for every \(w>0\). Apply the form bounds separately even if two stars share a vacancy. The remaining operator has decoupled, frozen deleted letters with nonnegative exterior repulsions. Replacing any frozen letter by a fixed vacancy gives a variational state of the original D with no larger expectation. All omitted off-diagonal terms have zero expectation in this embedding, which also works when no frozen letter is present and just the retained letters span the subspace. The remainder therefore costs at least \(e(q)\). Averaging proves a loss of at most \(1-\gamma\) per occupied carrier. This comparison is diagonal in occupations after bounding the carrier exchange. It does not assume that the two carrier locations separately commute with the exchange.

We have proved \({\cal H}_0\ge e_*+\gamma M\). Also \({\cal H}_0\ge D-dM\) by charging the entire lost price. Interpolating gives
\[
 {\cal H}_0-e_*\ge \lambda(D-e_*)+\tfrac{\gamma}{2}M,\qquad
 \lambda=\frac{\gamma}{2(d+\gamma)} .                                 \tag{10}
\]
The letter \(\lambda\) here is unrelated to the occupied fractions \(\lambda_{ij}\). The exact ground space in this frame has A, B and F vacant, either uniform q, one free sign on every S, all clocks free, and \(\phi_q\) on the C atoms. Its dimension is \(2(2n)^{N_s}\). The price of any nonconstant q at \(M=0\) is at least b. The proof makes no comparison of b with the first excited level of a uniform C gas.

<a id="return"></a>

## 3. B464. What actually returns at second order

Let P be the ground projector just found. A weak line changes M by one, so \(P{\cal H}_1P=0\). The occupied location in M is conserved by \({\cal H}_0\), counting the A,B pair as one location. For center j let \(B_j\) be the raising part of \(-{\cal H}_1\) at that center, and \(D_j\) the block of \({\cal H}_0-e_*\) with just that center carrying one unit of M. With the frame above, the **exact** second-order operator is
\[
       -Jx^2\sum_j P B_j^\dagger D_j^{-1} B_j P .                      \tag{11}
\]
Here \(D_j\ge\gamma\) and all C atoms remain in these blocks. This is ordinary finite-volume second-order perturbation theory. No volume-independent claim follows from (11) alone. The clock action need not be the isolated-square function below because neighboring C atoms can dress Z.

A square return is diagonal in **all** S letters. For an F return record parities of the incoming horizontal and vertical flips. A path between the two endpoint polarizations, or back to the same one, uses an even total number of steps through m. Either both parities are odd or both are even. Odd–odd toggles q at two distinct incoming sites, which is incompatible with P. Equal polarizations with even–even leave the signs unchanged. Opposite polarizations with even–even can still flip the central pair by N.

Here is the cancellation of the last case. For any real polynomial in the occupied matrix, expand paths with arbitrary intervening diagonal and scalar C operators. Even vertical parity gives a real factor from the internal phases. Opposite endpoints contribute a single \(i\) or \(-i\) from the weak drives. In this block the central sign operation N commutes with q. There is exactly **one** conditional clock reflection, a real symmetric permutation on the data for each C letter assignment. No other clock operation occurs in the scalar frame. The real coefficients from the C evolution can depend on q and the intermediate parities, but are blind to the free sign within each q. Between the same real C vector, the resulting term is \(i\) times a real symmetric matrix on the data. Its Hermitian part vanishes. The adjoint is present. At finite volume the inverse is exactly a real polynomial on the finite positive spectrum. In particular the argument needs neither equal intermediate energies nor a reflection symmetry of the array.

Thus (11) commutes with every \(s_x(i)\) and \(s_y(i)\). In the canonical clock basis define
\[
 \Theta=\left(\prod_i s_y(i) N_i\right)
          \left(\prod_p \Pi^A_{+-}\Pi^B_{+-}\right)\,{\cal K},           \tag{12}
\]
where \({\cal K}\) is ordinary complex conjugation and \(\Pi\) exchanges the indicated levels. Complex conjugation fixes X,L and reverses Z. The sign operation reverses both diagonal signs, preserves q, and negates N and K while fixing H. These operations compensate the conjugated phases of (2), and preserve (4)–(5). They also commute with the real C frame in the sense of conjugating it to itself. Hence \(\Theta\) is an antiunitary symmetry of the entire Hamiltonian. It preserves P and pairs **opposite** sign blocks of (11). Every complete bottom eigenspace of (11) contains vectors distinguished perfectly by a single sign. This already excludes either pure double from the exact second coefficient. The next sections remove the possible nonuniformity of this argument in volume.

### Explicit one-C calculations

The following are algebra tests with rational local costs. They are not a replacement of the infinite tail by one atom in the theorem. Include both signs of uniform q. On the vertex cluster one C sees the two incoming products with weights 1 and 2. Take its common zero-F costs \(3-y\) plus mismatches on the oriented leaves, with \(y=1/2\) mixed and \(5/6\) paired. The f leaf when present costs \(3-y\). The unnormalized C vector is \(1,1/3,1/6\) in order vacancy, matching, opposite, and \(1/3\) on f. Substitution gives energy \(-y\). Add one to any C excitation with F occupied. Let the C orientation shift the vertex clock, and take the f clock on the \(X=1\) line. For F, add 3 to the diagonal and retain all internal transitions and any intermediate mismatch. In this example the mixed \(n=4,q=+\) gain on the clock is
\[
 \frac{40823877}{50142590} I+\frac{9300786}{175499065} X^2 .
\]
The factor of i multiplying the sign flip has **32 nonzero matrix entries** in its real coefficient before the C projection and zero afterward.

For the square test use the same C ground vector and costs with no incoming toggles. Take \(a=s_x(0)=c=s_y(1)=+1\) and either q. Charge 3 extra on a wrong A or B orientation, and release \(1/2\) on the affected C group when its matching carrier site is occupied. Use carrier rows \(A_+,A_-,A_e,B_+,B_-,B_e\) tensored with each C letter. Add \(3+y\) to the C matrix, the wrong-orientation costs and the stated release. Put \(-1\) on all carrier-tree and C links. In the joint character basis of \(Z_0,X_1,Z_2,X_3\), the C frame and an additional \(Z_0^{-\sigma}\) on \(A_\sigma\), \(Z_2^{-\sigma}\) on \(B_\sigma\) give exactly this real matrix T. The source columns in that frame, before dividing by the C vector norm, are

| Model | A rows | B rows |
|---|---|---|
| mixed | \(A_\sigma,\tau\) with \(Z_0^\sigma X_3^{-\tau}\) | \(B_\sigma,j\) with \(\phi_j Z_2^\sigma X_1^{-1}\) for every C letter j |
| paired | \(A_\sigma,f\) with \(Z_0^\sigma X_1\) | \(B_\sigma,\tau\) with \(Z_2^\sigma X_3^\tau\) |

Here \(\phi_0=1\). Contract with \(T^{-1}\) on both sides of the two-source form. [Every Fourier coefficient](results/phys17/cluster.json) is stored as a rational in the order of the four clock powers above. For example at \(n=4\), mixed and positive q, the coefficient of the desired \(Z_0 X_1 Z_2^{-1} X_3^{-1}\) in the **gain** is \(122051347758112/16631081832229295\), while \(Z_0^2\) already has \(4298953905582848/282728391147898015\). There are 21 nonzero terms including the constant. The proof of (1) does not compare their magnitudes.

[First calculation](scripts/p27_electric.py) · [independent bare shifts and quadratic-field solves](scripts/p27_independent.py) · [agreement](results/phys17/independent.log). The latter retains both parity components of F. It evaluates \(2(3^4+4^4+4^4)=1186\) square inputs by rationalizing the root-of-unity field and inverts the finite Fourier transform. These are linear solves, with no diagonalization or fitted eigenvalues.

<a id="local"></a>

## 4. How to use the C cancellation at nonzero drive

Use a normalized exact ground state \(\psi\) which is a translation eigenvector. This exists even at a degeneracy. Denote its dimensionless energy by E. The undriven trial gives \(E\le e_*\). The raising sources at a cell land either on an occupied F or on an occupied A,B pair of sites (at least one occupied). There are at most eight one-way sources of unit norm. By Cauchy–Schwarz,
\[
 \lambda\langle D-e_*\rangle+\tfrac{\gamma}{2}\langle M\rangle
 \ \le\ 16x\sqrt{N_s\langle M\rangle},\quad
 \frac{\langle M\rangle}{N_s}\le(32x/\gamma)^2,\qquad
 \frac{\langle D-e_*\rangle}{N_s}\le\frac{128 x^2}{\gamma\lambda}.       \tag{13}
\]
The last estimate maximizes the right hand side minus the quadratic cost in \(\sqrt{\langle M\rangle}\). Define
\[
 K_*=\frac{32}{\gamma}+\frac{16(1+b^{-1/2})}{\sqrt{\gamma\lambda}} .
\]
At each cell the probability of a carrier or occupied F and the probability of the horizontal wall \(\eta_i=1\) are separately bounded by \(K_*^2x^2\). The same local scale bounds a loss of coherence on C, as follows.

At fixed q write the state as a vector \(\psi_q(c)\) of all other degrees of freedom at C configuration c, including the free sign bits within q. The eigenvector equation of (7) gives
\[
 \langle D-e(q)\rangle
 =\sum_{q}\sum_{c\leftrightarrow c'} \phi_q(c)\phi_q(c')
   \left\|\frac{\psi_q(c)}{\phi_q(c)}-\frac{\psi_q(c')}{\phi_q(c')}\right\|^2 .
                                                                         \tag{14}
\]
On the left \(e(q)\) denotes the diagonal operator. Each undirected creation edge occurs once. Expansion of the squares proves the identity. Let \(D_p^{\rm edge}\) be the contribution for changes on p. Its mean, here its value at every p, is at most \(K_*^2 x^2\) by (13) and translation symmetry.

For each fixed exterior C configuration, adding a leaf **reduces** the positive amplitude. In (8) the matrix \(B+d_{p,c}\) has nonpositive off-diagonal entries and is strictly positive as a quadratic form. Its inverse is entrywise nonnegative by the semigroup integral. The second equation of (8) gives \((B+d_{p,c})v_0\ge v_0\) entrywise, hence \(v_c\le v_0\). This uses only positivity and the unit lower bound on the cost.

For any set R of s C sites, hold the exterior and q fixed and project the state on R onto the single direction proportional to the corresponding slice of \(\phi_q\), acting identically on all other labels. Call the direct sum of these projections \(P_R^C\). Then
\[
            \|(1-P_R^C)\psi\|\le 2^s s K_* x .                          \tag{15}
\]
Indeed start with the vector at the all-vacant interior and multiply by the successive exact amplitude ratios along a fixed order of additions. For an edge with ratio \(a\le1\), the error \(\|\psi(c')-a\psi(c)\|^2\) is a times its summand in (14). Later additions do not amplify the error. Each path has length at most s, there are at most \(4^s\) targets, and the sum of relevant edge losses is at most \(s K_*^2 x^2\). The orthogonal projection is at least as good as this particular approximation. No bound on the diameter of R or on ratios of probabilities at remote points is needed.

Consequently a Hermitian operator O supported on those C sites and any data, diagonal in q and leaving the exterior C configuration fixed, with \(P_R^C O P_R^C=0\), has expectation of modulus at most \(2\|O\|2^s s K_* x\). In particular this applies to the Hermitian part of \(i\) times a real C matrix tensored with a real symmetric data matrix at each q. One can sum such tensors. The other spins can be entangled with C. The estimate only needs a **conditional** real amplitude on the C sites that actually occur in the operator.

<a id="gap"></a>

## 5. B465. An upper bound for the microscopic gap

### Release two vertex polarizations in the variational state

Set \(S=s_x(0)\) as a diagonal involution. It can change only at F atoms \(0,\hat x\). Let P in this section require just those two F atoms vacant and let \(Q=1-P\). Set
\[
 B=-Q{\cal H}_1P,\qquad R=Q({\cal H}-E)Q\big|_Q,\qquad
 \|B\|\le2,\qquad R\ge1-4x\ge\tfrac12 \quad(0<x\le1/8).                 \tag{16}
\]
To see the last inequality, remove the terms incident on the two F atoms. The remainder is the Hamiltonian compressed to their vacancy, extended by identity, hence at least E. The additional density terms are nonnegative. The strong F blocks cost at least one per occupied F. The weak terms on the two sites have total norm at most \(4x\). All other weak drives remain on. This argument also shows why a negative density shift involving an occupied F would require a separate estimate.

The compression \(P{\cal H}P\) commutes with S. The ground equation gives \(Q\psi=xR^{-1}B\psi\). Use the vector
\[
 \xi=SP\psi+xR^{-1}BS\psi,\qquad \|\xi-S\psi\|\le8x .
\]
For the two choices of P component, minimize the quadratic form of \({\cal H}-E\) over the Q component by completing the square. Subtraction gives exactly
\[
 \langle\xi,({\cal H}-E)\xi\rangle
   =x^2\left(\langle B\psi,R^{-1}B\psi\rangle
                  -\langle BS\psi,R^{-1}BS\psi\rangle\right).           \tag{17}
\]
The naive trial \(S\psi\) would also pay for changing the already populated F states. Equation (17) removes that cost.

### Bounds on all fixed moments

After the C frame group the Hamiltonian into translates of terms \(h_a^{(0)}\) and \(x h_a^{(1)}\), separating the lines and their adjoints if desired. Each strong term conserves \(n_F\) per center and \(n_A+n_B\) per square. Mark the cells of every site it uses. Each term has at most eight marked cells. A changed clock acquires at most two C controls. A changed C uses at most two clocks and those X factors commute with the other frames. A pair energy needs only its two cells. Let
\[
 h_*=1+\sup_{L,i}\sum_{a\ni i,\,j=0,1}\|h_a^{(j)}\|,\qquad j_*=16h_* .
\]
The incidence is finite because each line has finitely many translates incident on i and the pair rows are summable. Any upper bounds may be used. For \(Y=B,BS\) start with the two F sites marked along with the supports of Y. This takes at most eight cells. Use the linear map
\[
       {\cal L}(Y)=Q[{\cal H},Y],\qquad
       {\cal L}^k(Y)\psi=R^k Y\psi .                                    \tag{18}
\]
The second identity holds because Y maps into Q, and \({\cal H}\psi=E\psi\). Q only marks the two initial cells at every step. Expansion of the commutator is over terms touching the previous set, including both F sites. With \(s_k=8(k+1)\) every k-step term has at most \(s_k\) marked cells and the sum of its norm bounds, over the list for one Y, is at most \(2j_*^k k!\). Indeed the next multiplier is at most \(2s_k h_*\). The initial two sources at the two sites can be grouped as a single B of norm at most 2, since the four outgoing F levels are orthogonal. Thus
\[
 0\le\langle Y\psi,R^kY\psi\rangle\le4 j_*^k k!,\qquad
 |\langle B\psi,R^kB\psi\rangle-\langle BS\psi,R^kBS\psi\rangle|
       \le x A^{k+1}j_*^k k!,\quad A=2^{20}(1+K_*).                     \tag{19}
\]

Here are details of the second inequality. They avoid applying nonlocal ground-state perturbation theory to (7).

1. In \(Y^\dagger{\cal L}^k(Y)\) retain the Hermitian part. Terms containing at least one explicit weak commutator have an extra factor at most x in the norm bound. For the remaining terms work at zero drive **in the commutators only**. Since \([{\cal H}_0,Q]=0\) even termwise, the map there is the usual commutator on maps into Q.
2. On each individual marked set replace all carrier occupations and all F atoms except the two distinguished ones by their vacuum blocks and extend by identity on the replaced variables. For a term of norm bound C this costs at most \(4C\sqrt{s_k}K_*x\) in expectation. The probability of an exception is at most \(s_k K_*^2 x^2\) by (13). The norm of the difference is at most \(2C\) and its compression to the clean subspace vanishes. The identities follow term by term because a strong term preserves each of those occupation sectors. This restriction makes the carrier exchange vanish. All scalar factors depend on q and C, and the only spin changes left inside the commutators are the two F triplets. No assumption is made about vacant markers outside the marked set.
3. At zero drive each Y has P on its right. Thus each nested product entering the return starts and ends with the two distinguished F sites empty, with one fixed F occupied between sources. Terms multiplying Y on the right act on F vacancy. Since S commutes with the strong vacuum compression, the two moment expressions in this restriction differ precisely by conjugating the return with S. Compress on both sides to \(\eta_{i-\hat x}=0\) for \(i=0,\hat x\). The cost per term is at most \(4\sqrt2 C K_*x\), by the two wall probabilities. The odd–odd incoming flips at i would reverse \(q_{i-\hat x}\) and leave \(q_i\) unchanged. These paths vanish in the compression.
4. In the remaining paths both parities are even. Terms preserving all signs cancel between the tests. Only the central N at \(i=0\) can now change S. It carries one reflected clock and the source phase \(\pm i\). All intervening coefficients are real, since every vertical step contributes a factor \(\pm i\) and there are an even number of them. At fixed q the C matrix elements multiply real symmetric data operators \(N X_i^{-\ell} L_i X_i^\ell\). In particular any dependence on intermediate q values is independent of the free sign. After taking the Hermitian part the compression in (15) vanishes. The cost is at most \(2 C\,2^{s_k}s_k K_*x\) per term. This is the finite-drive use of the cancellation in §3.

In this count C denotes the original product-of-norms bound including the factor two at each commutator. Expanding the products, or keeping them grouped and taking the Hermitian part, gives the same estimate. In step 4 apply (15) **once to the grouped sign-changing part** after the wall compression. This part is obtained by subtracting conjugation by S and dividing by two. No count of matrix elements is involved. For the two lists combined the multiplier on \(x j_*^k k!\) is bounded by
\[
 8\left[1+\left(4\sqrt{s_k}+4\sqrt2+2s_k2^{s_k}\right)K_*\right]
 \le A^{k+1}.
\]
The estimates are uniform over the separations inside a marked set. This is why the full tail can be retained. A [two-C test](scripts/p27_moments.py) keeps the right-hand vacuum terms of the commutator as well as the occupied left-hand terms. With unequal reads and a C–C repulsion of 7 the two gas matrices do not commute. The odd part is already nonzero at moment four in all three geometries and has zero compression on any real conditional C vector [through moment ten](results/phys17/moments.log).

### From moments to an inverse on the ground state

For an integer \(m\ge1\) put \(a=1/2,\ B_m=16j_*m\), and use the Chebyshev polynomial \(T_m\) of the first kind. Define
\[
 r_m(z)=\frac{T_m((B_m+a-2z)/(B_m-a))}
                  {T_m((B_m+a)/(B_m-a))},\qquad
 p_{m-1}(z)=\frac{1-r_m(z)}{z}=\sum_{k<m}p_k z^k .                     \tag{20}
\]
The numerator vanishes at zero in the last quotient. On \([a,B_m]\), \(|r_m(z)|\le2e^{-2m\sqrt{a/B_m}}\), since \(\operatorname{arcosh}((1+u)/(1-u))=2\operatorname{artanh}\sqrt u\). Above \(B_m\), \(|r_m(z)|\le(8z/B_m)^m\). Use the spectral measure on \(Y\psi\), its mass at most 4 and its m-th moment in (19). The result for each Y is
\[
 \left|\langle Y\psi,(R^{-1}-p_{m-1}(R))Y\psi\rangle\right|
 \le 16 e^{-\sqrt{m/(8j_*)}}+8\,2^{-m}.                                \tag{21}
\]
This is an approximation in two matrix elements. The far end of the many-body spectrum can be extensive.

The sum of absolute coefficients of the linear argument in \(r_m(B_m z)\) is at most 6. The recursion \(T_{\ell+1}=2zT_\ell-T_{\ell-1}\) therefore gives \(\sum_{k<m}|p_k| B_m^{k+1}\le15^m\), using the nonconstant coefficients alone and the denominator at least one. Since \(j_*^k k!\le B_m^{k+1}\) for \(k<m\), (19) bounds the difference of the polynomial expectations by \(x(15A)^m\). Consequently
\[
 0\le \langle\xi,({\cal H}-E)\xi\rangle\le
 x^2\left[32 e^{-\sqrt{m/(8j_*)}}+16\,2^{-m}+x(15A)^m\right].            \tag{22}
\]
The degree m is an accuracy parameter for an inequality on a fixed Hamiltonian. No new physical processes or tunable couplings are introduced.

### The gap above a putative topological band

By (12) the trace of S in any isolated bottom band vanishes. Indeed its trace is real and conjugation sends it to its negative. Hence \(\epsilon_L=\|P_r S P_r\|\to0\) by local indistinguishability. The norm of the part of \(\xi\) outside that band is at least \(1-\epsilon_L-8x\) by the triangle inequality. With \([a]_+=\max(a,0)\), the spectral theorem and (22) give
\[
 \boxed{\displaystyle
 \frac{E_{r+1}-E_1}{Jx^2}\,[1-\epsilon_L-8x]_+^2
 \ \le\ 32 e^{-\sqrt{m/(8j_*)}}+16\,2^{-m}+x(15A)^m .}                  \tag{23}
\]
The sign test is the same bare one in the physical frame. For any fixed m take the thermodynamic limsup and then \(x\downarrow0\), and finally increase m. This proves (1). Alternatively take \(m=\lfloor\log(1/x)/(2\log(15A))\rfloor\) once positive. This gives a bound of order \(Jx^2\exp[-c(v)\sqrt{\log(1/x)}]\) at fixed v, with a positive constant depending on the tables. The proof gives no useful exclusion at \(x=1/5\). It would be incorrect to replace this estimate by a power \(x^{2+\epsilon}\) on the strength of (23).

**Quantitative converse.** Suppose instead that the gap above an isolated band is at least \(Jx^2/512\), the smaller of the original two advertised lower scales. Equation (23) forces \(\|P_rSP_r\|\) to approach one as x decreases, uniformly in size. In fact take \(m=\lceil4608j_*\rceil\) and \(0<x\le 2^{-19}(15A)^{-m}\). Each term on the right is at most \(2^{-19}\), so \(\epsilon_L\ge1-8x-\sqrt3/32>15/16\). The opposite eigenvalue of the compressed S is present by (12). Thus two normalized vectors in the band have opposite sign expectations of magnitude above \(15/16\). This very conservative cutoff is for a necessary condition, with no claim of experimental relevance.

<a id="ladder"></a>

## 6. B466. Resolving the two spin-one branches

One might try to eliminate the repeated-edge return physically. Choose a spin-one multiplet with its two neighboring transitions addressed separately, coupling one to each incoming sign direction, and choose real linear source polarizations. In (2) replace the vertex alone by
\[
        Y'_i= E^F_{+m} H_i+E^F_{m-}K_i
                        +x(E^F_{+0}L_i+ E^F_{-0}N_i).                 \tag{24}
\]
These are two-atom compass contacts of the same strengths. Selectivity requires resolved lines in the rotating frame. The two incident doublet flips can use two different carrier frequencies. The clean triplet resolvent on simultaneous eigenlines of the four involutions has endpoint diagonal \(8/21\) and endpoint transmission \(HK/21\), so its gain is \((16+2LNHK)/21\). The occupied cost is at least \(3-\sqrt2\), and (7)–(15) still hold. In (12) drop the factor \(\prod_i s_y(i)\).

After establishing (13), conjugate the signs by identity, H, HK on the occupied F levels \(+,m,-\) respectively, and identity on the reference. All these controlled permutations commute. This change of basis removes the incoming flips from the strong bonds and sends the last source to \(E^F_{-0} A_i\), where \(A_i=N_iH_iK_i\). The remaining density tables are still diagonal in signs. All other transitions commute with diagonal sign tests. The antiunitary just specified commutes with this change. A sign test in this basis is a physical observable on a fixed enlarged patch.

Use the following correction, adapting the pattern test of [C388](../C/FLAGSHIP_PHYS14.md). Write \(\eta\) now for the horizontal equalities in the new coordinates. A flip \(A_i\) toggles q on \(T_i=\{i-\hat x,i-\hat y\}\), so the set of horizontal walls it toggles is \(P_i=T_i\mathbin{\triangle}(T_i-\hat x)\). Each \(P_i\) has four elements and distinct translates are different on the stated tori. For instance it has one row of two adjacent points and a second offset row of two, so neither coordinate admits a nontrivial period. Define
\[
 \Omega=P_0\cup P_{\hat x},\qquad
 O=s_x(0)(-1)^{[\{j\in\Omega:\eta_j=1\}\in\{P_0,P_{\hat x}\}]} .
\]
From a configuration clean on \(\Omega\), the correction changes sign exactly for the stars at \(0,\hat x\). Indeed containing either four-point set requires equality. These two stars are precisely those changing \(s_x(0)\). Thus any transition on which O changes has a defect on **both** ends in \(\Omega\).

There are at most eight wall tests, involving at most sixteen sign sites. Their transformed values coincide with the old values unless at least one of at most 32 incident F atoms is excited. Hence the probability of any failed test is at most \(40 K_*^2x^2\). At most \(2+4|\Omega|\le34\) weak arms can affect O. Each undirected arm has norm at most x, and \(O{\cal H}O-{\cal H}\) on that arm has norm at most \(2x\) and is supported between failed-test projectors. Since O is odd under the new antiunitary and \(O^2=1\),
\[
 \frac{E_{r+1}-E_1}{J}\left(1-\|P_r O P_r\|^2\right)
       \le 2720 K_*^2 x^3 .                                           \tag{25}
\]
This cubic bound uses the distinct polarizations of (24). The change of coordinates would leave a nontrivial strong sign flip on the original quadrature model. [Exact masks](results/phys17/bounds.log).

<a id="numbers"></a>

## 7. B467. A length and frequency scale for the obstruction

In ordinary frequency units use the quoted \(C_6/(2\pi)\) entries of [Farouk et al., Fig. 1(c) and §II](results/phys15/2605.03579.txt), for \(^{87}\mathrm{Rb}\) and \(^{133}\mathrm{Cs}\) in \(81S_{1/2},m_j=1/2\). They are dispersion calculations. In Rb, Cs order the table in \({\rm GHz}\,\mu{\rm m}^6\) and its ratios are
\[
 \begin{pmatrix}2550&3700\\3700&2350\end{pmatrix},
 \qquad c=\begin{pmatrix}51/74&1\\1&47/74\end{pmatrix}.
\]
The same mixed pair has the quoted short-distance \(C_3/(2\pi)=54\ {\rm GHz}\,\mu{\rm m}^3\). Its dispersion-to-dipole coefficient ratio is \(1850/27\ \mu{\rm m}^3\). At the shortest mixed distance below, the ratio of the two asymptotes is \(37\sqrt2/270<1/5\). We use only the dispersive law as a spin-model input. Adding both asymptotes at every separation would double count the interaction. For comparison [Anand et al., Fig. 2](../C/references/r24_2401.10325.txt) measure \(662(21)\ {\rm GHz}\,\mu{\rm m}^6\) and \(16.4(3)\ {\rm GHz}\,\mu{\rm m}^3\) on **different** Rb–Cs choices, \(67S,67S\) and \(68S,67S\), respectively.

Take spacing \(a=10\,\mu{\rm m}\). At each vertex put S (Cs), T (Rb), F (Rb) at heights \(0,a,-a\). Above the square center put C (Rb), A (Cs), B (Cs) at heights \(0,-a,a\). The shortest trap distance is \(a/\sqrt2\). For the illustrative Hamiltonian let the selected populations in (4)–(5) have these radial envelopes, and choose \(\lambda_{ij}=1/2\). The A–B resonant line and clock contacts are addressed separately. The frequency example is
\[
 V/h=3.70\ {\rm MHz},\quad J/h=1.85\ {\rm MHz},\quad V/J=2,\quad
 t/h=0.37\ {\rm MHz},\quad t/J=1/5 ,
\]
where h in these conversions denotes Planck's constant. The nearest C–S mismatch costs \(8V/h=29.60\) MHz, and the unit-spacing Rb–Rb and Cs–Cs shifts are 2.55 and 2.35 MHz. These are realistic pair and spacing scales for testing the obstruction. The two independent orientations and their matching zero costs have **not** been measured for this table. The example is conditional on the addressed channels. In particular, a single bare \(81S\) level cannot by itself supply all four roles of a quartet.

Here the C–C lattice sum off the origin is below \(4+4/8+8(2^{-5}+2^{-4}/4)<5\). The height-one reference sum is below \(1+4/8+4/27+8(2^{-5}+2^{-4}/4)<3\). For C–S the sum is below \(32+8[(2/3)^5+(2/3)^4/4]<34\). These follow by counting square shells in the maximum norm, bounding the summand by the inverse sixth power of that radius and using the integral test after the first omitted shell. They bound shortest-image tori as well. In (7) each branch has just one reference species. Hence \(d=1+42v,\ w=8v\) suffice, for every fixed \(v>0\). At the displayed point \(d=85\), and (9) charges each horizontal wall at least \(J/5324\), or \(37/106480\) MHz in frequency units at **zero** drive. This bound on a sign energy leaves the finite-drive excitation gap undetermined.

For inserting this geometry into (23), one can take \(h_*=1024(1+v)\) as an upper estimate. Group each diagonal atom pair into one term. The four marker rows against the four marker species and the three selector rows counted from both ends contribute at most \((16+6)34v\) per cell. The incidence of the at most twenty one-way terms plus their adjoints after the frame costs at most \(40\cdot8\), and the on-site costs contribute 10. All these bounds include the same-cell pairs.

**Two calibration failures.** B460 tests a single separable amplitude \(c_{ab}=g_a g_b\). Its determinant would vanish, whereas the published unnormalized determinant is \(-7697500\). B461 tests putting \(s_x\) directly in Rb ground versus Rb \(81S\) population. The mixed difference \(E_{11}-E_{10}-E_{01}+E_{00}\) of the two-site density term at a is \(h\) times 2.55 MHz, unchanged by any detunings. This choice would introduce a direct data interaction outside the clean table. [Exact units](results/phys17/bounds.log).

## 8. Scope, priority and checks

The theorem uses the response to a positive **translated contrast** in C, a nonzero C column at zero drive, empty gapped carrier and F sectors with the indicated exchange, and the sign-reversing symmetry. Weak virtual leakage of size \(t^2/V\) does not bound the zero-drive energy in (9). Replacing an infinite shift by a large fixed one therefore fails in a way that comparing two second-order coefficients would miss. The limit \(V=0\), a purely local q read, a tail canceled in the **contrast** only, and a hierarchy \(v(x)\) are not decided by this proof. The first open physical test is a chirality-free, two-site implementation of a sign read with no translated contrast, or a strong carrier system with an exactly dark C reference and both entrance paths still present. An intermediate-drive liquid for (3) remains unresolved.

[Round 27 literature](NOVELTY.md#round-27) records priority for classical selection, false degeneracy from truncation, the energetic test by an odd local observable, the scalar C comparison of B431, and the sign correction of thread C. The narrow result proposed for independent scrutiny is (1), (19) and (23) for the original quadratic mechanisms with a nonempty, interacting zero-drive C gas. Neither a new category nor the first general obstruction from finite shifts is claimed. [REF21](../REF21/REFEREE_B451.md) reports a harmless shifted-pivot correction and a periodic-limit argument for the **ideal** construction. The calculation here does not use its gap estimate or phase path.

Replay from B with **sh scripts/p27.sh**. It sources the supplied theory environment, runs the checks serially with the designated Python and bytecode disabled, and records interpreter status and resource measurements. The numerical values in the manuscript are unit conversions or rational inequalities. There is no numerical spectral evidence. The exact finite checks cover the cluster algebra, Fourier tables, closure of endpoint parities, deletion inequalities, polynomial bounds and sign patterns. The estimates on arbitrary lattices are mathematical arguments. The scripts do not mechanically verify the infinite-volume proof.
