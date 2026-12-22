# Round 13 · Four superconducting quartets for the S₃ double

[D222 derivation](FLAGSHIP_PHYS6.md) · [Literal contact list](results/r13/cell.json) · [Independent test](results/r13/check.log) · [Prior art](NOVELTY_PHYS.md#round-13--non-pauli-superconducting-circuits)

**D222, R1 at K = 4, prime integral L1.** One cell has two transmon-like matter quartets A,B and two four-level switch circuits O,I on a square lattice. There are seven pairs and three Josephson rings per cell. Every ring uses two balanced sign reads and two transition currents. At equal x and y coupling there are three signed coefficients. The intrinsic order is the untwisted \(S_3\) quantum double, rank 8, global FP dimension 36. No L2 was established. By the Round 13 physical redirect the earlier D204 and its D208 symmetry are closed on P.

![Matter levels, sign pairs and change of lattice](results/r13/cell.png)

### Physical terms and mechanism

Write \(E_{ab}=|a\rangle\langle b|\), \(P_a=E_{aa}\), \(P_{01}=P_0+P_1\), \(L=E_{01}+E_{10}\), \(R=(-1)^n\). For \(d_x=1,d_y=e^{2\pi i/3}\), \(\eta_x=1,\eta_y=-1\), set
\[
 C_\mu=P_0-P_1+\sqrt2(d_\mu E_{20}+\bar d_\mu E_{02}),\qquad
 S_\mu=i\eta_\mu(\sqrt2 d_\mu E_{21}-E_{01})+\mathrm{h.c.}
\]
The matter axes use the oscillator's 12 and two-photon 02 matrix elements. Level 3 completes the balanced parity R. On O and I write \(n=2b_x+b_y\). A sign \(Z_\mu=(-1)^{b_\mu}\) is read by a longitudinal port, \(F_\mu\) flips that bit, and \(F=F_x F_y\). For the edge \(e:v\to w=v+\hat\mu\) put
\[
\begin{aligned}
 P_v&=P_{2,A_v}P_{2,B_v}+(P_{01,A_v}P_{01,B_v}+L_{A_v}L_{B_v})/2,\\
 G_v&=R_{A_v}R_{B_v}F_{O_v}F_{I_v},\qquad
 M_e=F_{O_v,\mu}F_{I_w,\mu},\qquad z_e=Z_{O_v,\mu} Z_{I_w,\mu},\\
 H&=U Q-\sum_e(t_\mu/2)(C_{\mu,A_v} C_{\mu,B_w}+z_e S_{\mu,A_v} S_{\mu,B_w}),\\
 Q&=\sum_v(1-P_v+1-G_v)+\sum_e(1-M_e).
\end{aligned}
\]
Use resolved density pairs and a 01 quadrature product for P, modulated level exchange for M, an even current with DC and two-photon sidebands for C, and balanced four-current mixers for G and the odd exchange. [Section 2](FLAGSHIP_PHYS6.md#2-how-to-drive-the-contacts) gives the Josephson current interpolation and [two](results/r13/gains.json) [calibrations](results/r13/balanced.json). The resonant simulator requires 50 real AC entries on 36 frequencies at leading order. This count distinguishes calibrated row strengths from raw electronics.

G and M are exact symmetries. A clock change of basis aligns three states on each dimer. The two signs on an edge determine whether the target ternary shift is inverted. Four shifts can close on a square only if \(B_p=\prod z_e=+1\). Choose signs \(g_i\) there with \(z_{ij}=g_i g_j\) and order corners from southwest counterclockwise. For ternary \(ZX=\omega XZ\) and \(Y=\omega^2 X^{-1}Z^{-1}\) set \(W_p=Z_0^{-g_0}Y_1^{g_1}Z_2^{g_2}Y_3^{-g_3}\). Define \(L_p=W_p+W_p^\dagger\) on a closing square and zero otherwise. At \(t_x=t_y=t\), the complete compression through fourth order in the electric vacuum on one open square is
\[
 -4t^2/U-2t^3/U^2+(t^4/U^3)(5/6-L_p).
\]
In the bulk the scalar per cell is \(-2t^2/U-t^3/U^2-t^4/U^3\), with the same loop coefficient. [Equations (3)–(4)](FLAGSHIP_PHYS6.md#3-the-square-calculation) include the anisotropic case. An exact microscopic version of the unoriented loop commutes with the Hamiltonian, leaving interacting sectors.

### Stability and identification

Take \(t_x=\lambda U,\ t_y=\rho t_x,\ 1/2\le\rho\le2\). For sufficiently small fixed positive λ and all sufficiently large even square tori the eight-state band has superpolynomially small width and gap greater than \(t_x^2t_y^2/U^3\). This holds with static errors of local exponential strength at most \(U\lambda^5\) after reducing the threshold. The [proof](FLAGSHIP_PHYS6.md#5-stability-on-the-full-tensor-product) uses local SW, commuting-projector stability and a separate fast-sector comparison. All guards commute, the reference has gap at least two in its units and the local-to-global disk conditions follow by a bounded-depth change of coordinates. The higher rotations only bound the remainder.

On the oriented graph of odd square centers write the medial signs as products of spokes. For a ternary edge label a and the two spoke signs r,h the new link is \((ra,rh)\in\mathbb Z_3\rtimes\mathbb Z_2\). One check acts only on a spare bit, two others become endpoint multiplication by a reflection and a rotation. The two even face tests impose group flatness. [All local actions and holonomies](results/r13/map.log) and the [frozen C225 braided data](results/r13/verify.log) pass. The identification uses an entire ground-space isometry and a gapped path. It does not rely on matching torus rank.

The open device question is simultaneous current and tone calibration at the small fourth-order scale. No moderate lower operating ratio, indefinitely driven ground state or full R0 solution is claimed. Earlier Josephson S₃ hardware, charge-conjugation gauging, the ternary compass expansion and C225 all have priority in their own scopes. [D216](FLAGSHIP_PHYS6.md#the-arithmetic-limit) records a degree corollary of [A301](../A/BARRIER.md#f-exact-charge-measurements-and-the-coefficient-field-a301-round-17) for exact selectors. The proposed general Pauli statement does not follow from stabilizer classification.

# Round 12 · Twisted band and ordinary full-spectrum solution

[Hamiltonians and proofs](FLAGSHIP_PHYS5.md) · [Orientation diagram](results/r12/radial.png) · [Prior art](NOVELTY_PHYS.md#round-12--twisting-exchange-and-reducing-contacts) · [Contact and algebra checks](results/r12/)

The **primary result D204 is partial**. It realizes A278's twisted rank-15 L1 band exactly at the Kitaev and SPT-gauging standard. The unresolved calculation concerns an extensive density of defects. The **full R0/L1 result D202** gives ordinary exchange on four hexons with 23 rings and 68 or 72 weak links. Both use the same matter magnet. For \(4\mid L,\ L\ge52,\ 5/8\le m\le11/8\), the band width in either model is at most \(32JL^2(11/16)^L\), with a gap greater than \(111J/2000\). At \(m=1\) the gap exceeds \(J/12\).

### Two sheets

Use floating nanowire islands of fixed total parity with six end modes, hence dimension four each. There are two matter hexons A,B and two gauge hexons O,I per square vertex. Put \(p_{jk}=i\gamma_j\gamma_k\). On either matter site use
\[
 Q=p_{56},\quad (P_1,P_2,P_3,P_4)=(p_{15},p_{26},(p_{35}-p_{36})/\sqrt2,(p_{45}+p_{46})/\sqrt2).
\]
On a directed x or y edge use \((r,k)=(1,2)\) or \((3,4)\). With a binary connection z the common magnet is
\[
 H_M=Jm\sum_{v,s}Q_{vs}-J\sum_{e=(v,w),s}P_{vr,s}P_{wk,s+z_e}.
\]
The sum over spin indices on an edge splits into pairs and four-box parity rings at signed strength \(J/2\). The lifted matter problem is D187's quadratic kernel after a local change of axes. The signed curvature and component parity estimates, including the deck sign, transfer unchanged. Write \(S_v=(1+\sum_{j<k}p_{jk,A_v}p_{jk,B_v})/4\) for the complete interchange. There is no virtual electric energy in either model.

### D204 · Exact twisted band

On even vertices store the faces adjoining the east edge on O and the west edge on I, on odd vertices north and south respectively. Each box stores its black incidence bit first and its white one second. This alternating ownership gives a unique owner for each side and places both reads required for a face on four boxes. The primitive cell consequently needs **eight** sites. The ordinary edges transport through their black square, \(z_e=r_{vB}+r_{wB}\). Let \(z_e^F=r_{vF}+r_{wF}\) for either adjacent face. At the owner use \(t_e=r_{oB}+r_{oW}\). Write \(a_v,b_v\) for the sums of the vertex's black and white bits respectively. With X flipping all four bits of the indicated node, take
\[
 H_{204}=H_M-4J\sum_v S_v X_v(-1)^{a_v b_v}
              -4J\sum_F X_F(-1)^{\sum_{e\subset\partial F}z_e^F t_e}.
\]
On flat incidence configurations \(r_{vF}=f_v+h_F\) locally. Triangulate each quadrilateral by the line between its two centers. The change of \(\sum_{\triangle} f_v h_B h_W\) gives exactly the two displayed phases. This is the cone for \((-1)^{abc}\). The global stabilizer sign is the self-intersection of the flat mod-two class and vanishes in the exponent. Positive deck projection gives \(6+3+3+3\) states. The twisted theory has FP dimension 64 and \(c_-=1\). On two of its four dimension-\(\sqrt8\) lines the squared spins reverse relative to D202. [Verified braided data](results/r12/d12_nfr.log) and [independent grading test](results/r12/check_d12_order.log).

Each wrong quadrilateral, \(d_e=z_e^B+z_e^W=1\), gives an anticommuting triple of electric moves at its two centers and its nonowner. A matching of the k bad edges gives an electric loss at least \(4J(2-\sqrt2)\lceil k/4\rceil\). Combined with the D187 matter bound this proves the uniform gap. There is an exact solution for every fixed excitation window and an explicit [two-defect spectrum](results/r12/check_d12_defects.log). At nonzero density the remaining sign algebra can have an extensive binary rank. An all-sector reduction is open. The flux-guarded comparison is used solely to identify the gauged order. Its guard exceeds four sites.

**D208, local symmetry.** For each defective triangle, multiply each participating flip by the open sign between the other two nodes. The [dressed flips](FLAGSHIP_PHYS5.md#d208--an-exact-local-symmetry) commute with every energy family and have the original binary commutation matrix among themselves. Every eigenspace at k defects has multiplicity divisible by \(2^{\lceil k/32\rceil}\). This nonabelian action has central commutators. Only a binary permutation acts on the sheets. D209 proves [a restriction on repairing the model](FLAGSHIP_PHYS5.md#d209--classification-with-the-same-four-box-flips). For the same masks and supports, even allowing complex unit phases, flat-commuting involutions are equivalent to ordinary flips or (3) up to individual box phases and constant signs.

The programmed Majorana signs and Walsh expansion cost **264 rings, 24 pairs, four fields and 412 weak links** per two-vertex tile. [Physical table](results/r12/d204.json). The signs use the box Clifford algebra and selected windings. There is no claim of a passive statistical sign from permuting even islands alone.

### D202–203 · Ordinary exchange at R0

Use one outgoing and one incoming half per edge, with the x,y slots on O and I. For \(o=(O_v,\mu),i=(I_w,\mu)\), put \((-1)^{z_e}=Z_o Z_i\). Then
\[
 H_{202}=H_M-2J\sum_v S_v(XX)_{O_v}(XX)_{I_v}-D\sum_e X_oX_i,\qquad J/8\le D\le J .
\]
The local rotation of axes and doubling of the electric coefficient preserve D187's full sector solution. In the midpoint coordinates \(z=o+i,t=o\) the extra electric sign is the product of the two outgoing midpoint characters at the vertex. All are included. The gap survives restoring the D187 coefficient. The ordinary prime category already has substantial precedents including A252.

The [four-site list](results/r12/d202.json) has 23 rings, 11 pairs and two fields with signed strengths \(\pm J/2,mJ,-D\). A direct parity-sensitive path gives a field with fixed bias or a pair with one pickup. On x and on the star use two compensated gauge pickups in a three-flux sine. On y the anticommuting matter pickups give a rotated sine and scalar cosine. Ordinary cosine junctions produce the pairs and a direct gauge parity reads both matter sums for each ring. A single path per ring requires accurate cancellation of the residual gauge pair across the four choices of sheet ends, giving **68 weak links**. A differential two-arm y bridge cancels within each ring at **72**. [Arm arithmetic](results/r12/check_d12_device.log). At zero loading the sufficient ratios \(J/E_b\) are \(2^{-24}\) here and \(2^{-30}\) for D204. These are device scales. Actual path loading, isolation and the accuracy of passive trims are unproved. The one-type statement concerns individual physical products and uses the user-authorized collected axes. A uniform tensor for the whole sum on each island set remains excluded.

# Round 11 · D187, exact interchange on four Majorana boxes

[Hamiltonian and all-sector proof](FLAGSHIP_PHYS4.md) · [Contact drawing](results/r11/cell.png) · [Terms](results/r11/d187.json) · [Prior art](NOVELTY_PHYS.md#round-11--chiral-layer-exchange-on-majorana-islands)

**R0/L1 at the Kitaev and ordinary permutation-gauging standard.** Group the two D165 sublattice sites into A and B at each vertex. Add outgoing and incoming hexons O and I, each carrying two half-link bits. Each of the four sites is a fixed-charge, four-state nanowire island. On the two matter boxes use D165's ports, with a proper \(45^\circ\) rotation of \(b_1,b_2\) on both and the native spin interchange W on B. Write \(P^\pm=P_A\pm P_B\) in those port frames. For \(e=(v,w)\) use the corresponding x or y slot at \(o\in O_v,\ i\in I_w\). Denote the X product of both slots of one hexon by XX. With the two internal spin triples ordered as in D168, \(XX=-i\gamma_1\gamma_4\), a single parity. Put
\[
 \begin{split}
 G_v&=(XX)_{O_v}(XX)_{I_v}\,W_{A_v}W_{B_v}\Pi_{A_v B_v},\quad T_e=X_oX_i,\\
 H&=Jm\sum_{v,a}Q_{v,a}
 -\tfrac J2\sum_e(P^+_{vr}P^+_{wk}+Z_oZ_i P^-_{vr}P^-_{wk})
 -J\sum_vG_v-D\sum_eT_e .
 \end{split}
\]
Here \((r,k)=(1,2),(3,4)\) on x,y and \(\Pi\) is the exchange of the **full** four-state boxes. An internal W alone does not exchange the sheets. The mirrored permutation is \(\tfrac14(1+\sum_{j<k} p_{jk,A}(Wp_{jk}W)_B)\) with \(p_{jk}=i\gamma_j\gamma_k\). The scalar contributes only a pair. Every non-pair contact beyond fields has one selected end pair on each of four different boxes. The entire [physical table](results/r11/check_d11_cell.log) contains two fields, 35 pairs and 47 identical-form rings at signed strengths \(mJ,-D,\pm J/4\). This counts microscopic parity contacts. D189 in §2 proves an obstruction if “one type” instead applies to the sum on each fixed island support. The star sum has single-site tensor rank 15 and transport has rank one. The obstruction extends to separate switches diagonal in local island bases.

**Mechanism and gap.** The \(G_v,T_e\) are mutually commuting exact conserved charges. Replacing each edge's two bits by their sum modulo two and the first bit gives a switch and an independently charged midpoint. For fixed switches the spin transport is D165 on the corresponding two-fold cover. The link dimer signs give signed permutation matrices in the eight-element dihedral group. Projection imposes matter parity per component and the physical simultaneous exchange. The [projection test](results/r11/check_d11_sectors.log) gives \(6+3+3+3\) passing flat lines. The [reflection proof](FLAGSHIP_PHYS4.md#4-a-quantitative-price-for-all-signed-permutations) reflects a single marked square through the entire lattice and then treats its two eigenchannels. The [exact walk comparison](results/r11/check_d11_prices.log) includes the \(i,-i\) holonomies. For \(4\mid L,\ L\ge52\) on \(L\times L\) doubled cells and \(J/8\le D\le J\), the 15-state width is at most \(32JL^2(11/16)^L\), and the gap above it exceeds \(111J/2000\) on \(5/8\le m\le11/8\). At \(m=1\) the gap exceeds \(J/12\). No Schrieffer–Wolff step is used.

The positive midpoint sector decodes locally to the ordinary permutation average of two positive index-one parity-gauged layers, with literal defect sewing. The order is prime of rank 15, FP dimension 64 and \(c_-=1\). The [frozen N/F/R verifier](results/r11/d11_nfr.log) and [independent subcategory audit](results/r11/check_d11_order.log) use the common C57/A252 file. The spectral proof does not rely on those inputs. C44, C57 and A252 supply the signed cover and its topology, and A265/A266 already reach this order perturbatively. This model uses the exact gauged reference directly after decoding. No L2 or first-realization claim follows.

**D188 and device limits.** An on-island electron path gives a static field, one inductive pickup gives a pair, and three pickup fluxes at a direct parity source supply a ring by calibrated interference. The [ideal port calculation](results/r11/check_d11_device.log) gives 117 weak links with compensated gauge pickups at \(J/E_b=2^{-22}\), or 252 with balanced paths at \(2^{-15}\). Probe modes, participation settings, offsets and path isolation are substantial overhead. The theorem is for the autonomous four-level model. Finite-loading errors and an attainable absolute circuit gap remain open.


# Round 10 · A chiral pair model and an induced toric code

**D165 and D168 reach R0/L1 by products at Kitaev's parity-gauging standard.** [Full Hamiltonians and derivation](FLAGSHIP_PHYS3.md) · [Contact diagram](results/r10/layout.png) · [Card tests](CARDS.md#round-10--one-ring-operator) · [Prior art](NOVELTY_PHYS.md#round-10--operator-types-and-charged-boxes).

Each site is a floating fixed-charge hexon, local dimension four. On the first island C use Majoranas \(b_1,b_2,b_3,b_4,c,d\), with total parity \(i b_1 b_2 b_3 b_4 c d=1\). Set \(Q=icd\), \(P_1=i b_1 c,\ P_2=i b_2 d,\ P_3=i b_3(c-d)/\sqrt2,\ P_4=i b_4(c+d)/\sqrt2\). The expanded pair terms have rational coefficients. In primitive directions e,f take
\[
 H=-J\sum_p(P_{1,p}P_{2,p+2e}+P_{3,p}P_{4,p+f})+J\sum_p m_p Q_p .
\]

* [D165](results/r10/d165.json) has \(m_p=\rho\). One island per cell, two compass pairs, one field, seven weak links. Translation interchanges the two chiral components. Each has its own parity gauge. The order is \(\mathrm{Ising}^{\boxtimes2}\), rank nine, FP dimension 16.
* [D168](results/r10/d168.json) adds one island T storing spins L,R. Set \(A_p=(X_LX_R)_p X_{L,p+e}X_{R,p+f}\), \(B_p=(Z_LZ_R)_p Z_{L,p-f}Z_{R,p-e}\) and \(m_p=\rho(1+A_p+B_p+A_{p+e})/4\). Here \(g=\rho J/4\). Three rings of **one operator type** each have four distinct islands, one pair parity on each. This uses the fixed-charge identities for XX and ZZ. There is no bare energy for the toric checks. One star affects both sheets. A gapped path gives \(\mathrm{Ising}^{\boxtimes2}\boxtimes D(\mathbb Z_2)\), rank 36, FP dimension 64. This circuit uses 24 weak links.

**Window.** For \(2L\times L\) primitive cells with \(4\mid L,\ L\ge52\), the gap above the full band exceeds \(149J/2000\) throughout \(5/8\le\rho\le11/8\), and \(99J/1000\) at \(\rho=1\). The proof solves every mass and sign configuration, compares them by reflection, then imposes both projections. A wrong T syndrome makes at least two masses nonsaturated. For homogeneous mass the marked-flux trace comparison uses integer walks at seven rational masses and a curvature bound between them. The two flat components each retain three holonomies. The physical input identifying the anyons is the deconfined parity gauging of an index-one invertible band as in Kitaev 2006. The [N/F/R checks](results/r10/d10_categories.log) prove the two component tables independently. The rank-36 result uses the product theorem. The angular dependence and interleaved-sheet method are already in [A234/A237](../A/FLAGSHIP_PHYS.md).

**Device and limitations.** D169 uses intra-island electron paths with static flux pickups. A signed sine pair of pickups supplies two characters, and a four-arm interference identity generates the sole ring product. The [literal audit](results/r10/check_d10_contacts.log) counts 3 probes and 4 direct paths for D165, 8 and 16 for D168. At the proved local calibrations \(J/E_b=1/64\) and \(1/4096\), respectively. Neither the absolute operating gap nor a finite loading tolerance for a fabricated circuit has been certified. These are products with an anyon of dimension two. No intrinsic permutation gauging or D4 under the new contact restriction is claimed.

**Ternary boxes.** [Section 7](FLAGSHIP_PHYS3.md#7-parafermion-boxes) distinguishes charged transfer from neutral exchange on the \(\nu=2/3\) trench platform. For a cyclic one-path square the first ring coefficient cannot vanish by reordering cube roots because its integer weight is 40. For the two-qutrit honeycomb, the [fourth-order expansion](results/r10/d10_para.log) and [independent 81-column test](results/r10/check_d10_para.log) give \(-t^4(\omega W+\mathrm{h.c.})/U^3\) per square. Both routes give commuting ternary plaquettes. The local arithmetic tests for Fibonacci and SU(2)₃ have additional explicit hypotheses. The interacting coupled-chain regime remains open. No L2 result.

# Round 9 · D156 with D158 static parity contacts

**Round 10 correction.** [REF5](../REF5/REFEREE_D156.md) supports the gap and category of the spin model. The two different ring tensors fail the one-operator restriction. The description below is historical.

The [complete model and proof](FLAGSHIP_PHYS2.md) and [prior-art comparison](NOVELTY_PHYS.md#round-9--static-circuits) cover the current physical target. The earlier models below remain as records of the preceding rounds.

**R0/L1 for the finite-level Hamiltonian.** On a honeycomb with two sites per primitive cell, put a floating island hosting six Majoranas at each vertex. Fixing the charge gives one four-state system, with Pauli triples \(\sigma_0,\sigma_1\) from two triples of modes. Add a four-Majorana island on each edge and one pin island per cell, all charge-fixed doublets. The six state-carrying islands are coupled by a static field, compass exchange and two patterns of four-current ring. Let \(S=(\sigma_0+\sigma_1)/2,\ D=(\sigma_0-\sigma_1)/2,\ W=(I+\sigma_0\cdot\sigma_1)/2\). Denote the pin read by \(F_i\), edge reads by \(Z_e\) and their conjugate parity by \(X_e\). For edges from \(A_i\) to B at \(i,i+x,i+y\), respectively \(z,x,y\), use \(J_z=U,\ J_x=J_y=g\) and
\[
 H={U\over2}\sum_i(1-F_i)+U\sum_u\left(1-W_u\prod_{e\ni u}X_e\right)
       -2\sum_{e=(A_i,v)_\alpha}J_\alpha
       \left(S_{A_i}^\alpha S_v^\alpha+D_{A_i}^\alpha D_v^\alpha Z_e F_i\right).
\]
The four signed strengths are \(-U/2,-U,-2U,-2g\). [Cell](results/r9/cell.json) · [D158 wiring](results/r9/bridges.json) · [Diagram](results/r9/layout.png).

On each bond \(Z_e F_i\) chooses straight or exchanged spin indices. The local spin swap and the incident edge flips generate a conserved gauge action. The remaining bond signs and exchanges form signed permutations of two sheets. In the aligned strong-bond space with positive pins and Gauss constraints the scalar per lifted dimer through order four is \(-U-g^2/(2U)-g^4/(32U^3)\). Each square adds \(-g^4/(16U^3)\) times the trace of its signed transport. [Direct histories](results/r9/check_d9_static.log) and [closed walks](results/r9/check_d9_gap.log) agree. Degenerate perturbation theory fixes this coefficient. A separate exact Majorana reduction and determinant reflection prove the gap for every background.

On tilted periods \((L,L),(L,-L)\), even \(L\ge32,\ 0<\lambda=g/U\le3/8\), the first 22 states have width at most \(4UL(2\lambda)^{2L}/(1-4\lambda^2)\) and gap to the rest at least \(g^4/(2000U^3)\). The proof adds a conserved curvature cost, takes the zero-weak-bond limit and decodes the two toric sheets in local frames. Transported binary gradients and swap labels multiply by the untwisted semidirect law \(\mathbb F_2^2\rtimes\mathbb Z_2=D_4\). This gives the **braided centre** \(Z(\mathrm{Vec}_{D_4})\). The [frozen centre verification](results/r9/centre.json) independently binds all F and R blocks of the supplied data. There is no L2 result. C04 and C44 supply direct precedents for the exact cover solution, and Sagi et al. for the box algebra.

**Hardware scope.** D158 gives one of the four terminals directly by the parity dependence of a tunnelling amplitude. It uses 23 local parity probes, 21 direct parity paths and six ordinary junctions, before bias and wiring overhead. No drive is needed. At the proved calibration \(U=2^{-20}E\) where E is the strong branch energy. D156 with only balanced cosine products uses 25 probes and 47 cosine arms and has a lower guaranteed read amplitude. [Sections 2 and 7](FLAGSHIP_PHYS2.md#2-islands-and-contacts) specify the parity bridge, the simultaneous calibration and the weak-loading assumptions. The outstanding device question is achieving independent pickups and cancellation on a common pair of Majorana ends at useful absolute energy. There is no numerical loading tolerance for a fabricated circuit.

**D157, quantitative update to D144.** For the Round 8 spin Hamiltonian on \(L\times L\) axial tori, \(3\mid L,\ L\ge96,\ 0<g/U\le10^{-100}\), [§8](FLAGSHIP_PHYS2.md#8-a-numerical-stability-certificate-for-d144) proves a gap at least \(3g^3/(2U^2)\) above the 22-state band. The cubic term is the previously derived signed flip. This R1/L1 certificate is too small to establish practical operation. The [checks](results/r9/check_d9_d144.log) also recover the 12 frequencies and 24 uses. There are 78 cosine arms, 18 static and 60 driven. With two junctions per driven arm and ten on the five split qubits the direct count is 148. The result concerns the autonomous target of the driven protocol.

# D14 · A static two-body Haagerup model

On the periodic honeycomb, for $L_x,L_y\ge 10$, one decorated primitive
cell contains **168 ququarts and one qutrit**. The ground space is an
explicit local dressing of the $\mathcal H_3$ string-net vacuum times a
known constrained clock state. It has torus dimension **12**. The
microscopic spectral gap is at least **$J/14\,497\,091$**, uniformly in
both periods. No perturbation parameter occurs. The Hamiltonian is a sum
of one- and two-site operators; frustration freeness refers to positive
groups of them. See [FLAGSHIP_D.md](FLAGSHIP_D.md) for all terms and
the full-space theorem, [the cell](results/cell.json) for their ordered
symbolic specification and [the search](NOVELTY.md) for priority limits.

This meets the exact ground-space/gap target at L4. The number and
ownership syndromes are extensive exact integrals. In their zero sector
a controlled finite-depth unitary reduces the kernel to a scalar walk and
commuting data checks (R0 for this ground-space problem). There is no
solution of the whole excited spectrum. The large decorated cell, many
addressed contacts and programmed irrational values are serious costs
under P. The proposal is for programmable qudits, not a small-cell
materials Hamiltonian. For individually minimized **real one- and
two-site projectors** use D17, [FLAGSHIP_D §8](FLAGSHIP_D.md).
That encoding trades a larger cell for just ten irrational terms,
with the same logical circuit proved here.

## 1. Oriented category and coordinates

Use digits $0,1,2,3,4,5$ for $1,g,g^2,\rho,g\rho,g^2\rho$. For a label
$a$ write $A=\lfloor a/3\rfloor$, $\bar a=a\bmod 3$, $\sigma_a=(-1)^A$.
In colour formulas only, lower-case letters denote their bars. Duality
is $(A,a)\mapsto(A,-\sigma_a a)$. In $ab\to e$ the flag $E_0$ of $e$
is $A\oplus B$ and its colour $a+\sigma_a b$, with the **additional**
possibility $A=B=E_0=1$ of arbitrary colour. All multiplicities are one.
In particular the colour is not a group grading. Put
\[
 r=\sqrt{13},\quad d=(3+r)/2,\quad v=1/\sqrt d,\quad
 w=\sqrt{6(1+r)},\quad d_a=d^A,\quad \mathcal D^2=3+3d^2.
\]
The change of intermediate label $e\to f$ is $F^{abc}_z[e,f]$, zero
unless $ab\to e, ec\to z, bc\to f, af\to z$. A permitted entry is 1
if any of $a,b,c,z$ is invertible. Otherwise it is $v^k$ when $k>0$
of $e,f$ are invertible. For all six noninvertible it is
\[
 T_{z-a+b-c,\,e+f-a-c},\qquad
 T=\begin{pmatrix}x&y_-&y_+\\y_-&y_+&u\\y_+&u&y_-\end{pmatrix},
\quad x=(2-r)/3,\quad y_\pm=(5-r\pm w)/12,\quad u=(1+r)/6 .
\]
This is the real unitary **H3** of Huang–Lin
[2007.00670](https://arxiv.org/abs/2007.00670), Eq. (4.2), Thm. 5.2
and §5.2.2, in [B's ordering](../B/results/r2/h3.json).
We use positive spherical dimensions. Trivalent bases are isometries;
bend the output with a cup divided by the square root of its dimension.
The $F^{a b c^*}_0[c,a^*]$ entries are 1: cyclic rotation carries
these normalized invariant vectors into each other without phases.
The self-dual bends have $F^{a a^* a}_a[0,0]=1/d_a$.
No braiding or full tetrahedral symmetry is assumed.

Take the face centres on the triangular lattice with primitive vectors
$e_1,e_2$ at 60 degrees. Number corners counterclockwise from the corner
shared with the two positive primitive neighbours. Physical edge arrows
point from odd to even vertices. For a face use labels $b_j$ along the
counterclockwise walk from $j$ to $j+1$ and $a_j$ on the external leg
**towards** vertex $j$. Thus $b_j$ is dual to the physical label for
even $j$ and $a_j$ for odd $j$. The rule at $j$ is
$Q_j=[b_{j-1}a_j\to b_j]$ (indices cyclic); translating to the next
incident face cyclically rotates the invariant triple. Let $Q=\prod_jQ_j$.
For exterior $a$ the $s$-string insertion is
\[
 X_s[b',b]=\prod_{j=0}^5
 F^{s\,b_{j-1}\,a_j}_{b'_j}[b'_{j-1},b_j],\qquad
 P^{\rm net}=\mathcal D^{-2}\sum_s d_s X_s .                 \tag{1}
\]
Forbidden entries vanish including for $s=0$ ($X_0=Q$). This is the
ordinary oriented Levin–Wen loop: decompose $s\otimes b_j$ into
isometries on every cut, then re-associate at each vertex. The
normalized gluing factors cancel around the closed line.

## 2. Compiling one change of tree

Use two ququarts $(c,f)$ per edge. A clean site pair has $c=0,1,2$
and $f=0,1$ (colour, flag); read $c=3$ externally as 0 and read only
$f\bmod2$ externally. These are literal tensor factors, not constrained
six-dimensional spins. The extra levels inside the clocked region have
fully specified unitary actions below. Let $K$ check cleanliness of the
six boundary pairs only. Begin by testing its twelve factors.

In the four successive moves $j=0,1,2,3$, put
\[
 a=h=b_5,\quad b=a_0\ (j=0)\ \text{or the last merged label on } b_{j-1},
 \quad c=a_{j+1},\quad z=b_{j+1},\quad e=b_j .
\]
The output $f$ replaces $e$. Use $A,B,C,Z,X$ for flags of $a,b,c,z,e$.
Colour arithmetic is modulo three. Define
\[
 E=e-a-\sigma_a b,\quad
 t=z-a-\sigma_a(b+\sigma_b c),\quad
 U=E+[A B X=1]c,\qquad V=f-b-\sigma_b c .
\]
These are relative frames. At path endpoints $i,j$ a colour may be
changed to $a+k_i-\sigma_a k_j$. Check of the four branching rules
and of the two indices of $T$ proves covariance of the associator;
there are also 115,911 exact entry checks. With $k_3=0$ choose
$k_2=-c,k_1=-b-\sigma_b c,k_0=-a+\sigma_a k_1$.
This sets the first three colours to zero and gives residuals
$(t,U,V)$ on $z,e,f$ for legal channels. In particular
$\sigma_e-\sigma_a\sigma_b=1\bmod 3$ exactly on the free triple.

Here is the reduced table. A digit pair is (flag,colour); $R_j=(1,j)$,
$G=(0,0)$, and $R_*$ denotes three channels.

| $ABCZ$ | input $\to$ output | $t$ |
|---|---|---|
|0000|$G\to G$|0|
|0011,1100|$G\to R_0$|0|
|0110,1001|$R_0\to G$|0|
|0101,1010|$R_0\to R_0$|0|
|0111|$R_0\to R_t$|any|
|1011|$R_0\to R_0$|any|
|1101|$R_t\to R_0$|any|
|1110|$R_t\to R_{-t}$|any|
|1111|$G,R_*\to G,R_*$|0|
|1111|$R_*\to R_*$|1,2|

Other sectors have no input. Thus, except for the last two rows,
flip $X$ iff $(A\ne C)\land(B\ne Z)$ and use the colour
$(-1)^{1-C}U+B t$. This also pre-translates the dense rows. On them:

* At $t=0$ apply **F4** on colours 0,1,2 and digit 3 standing for $G$.
  It is $F^{333}_3$ in the order $(3,4,5,0)$ of input labels.
* At $t=1,2$ apply **F3** on the first three digits and fix 3.
  It has entries $(u,y_-,y_+)_{(i+j)\bmod 3}$, since the two rows
  of $T$ are cyclic shifts and the pre-translation has already added $t$.

Both are real symmetric orthogonal involutions. The following rules
specify the **extension**, important for the microscopic theorem.
[build.py](scripts/build.py) fixes every order, including the direction
of all swaps; its output [cell.json](results/cell.json) is the literal
gate list. A two-digit word in an action is a transposition, spaces
separate disjoint swaps; a string of digits in a predicate is a set.

1. A ternary addition $q\leftarrow q+k$ is a free change of coordinates
   $q\mapsto-q$ followed by the three reflections $q\mapsto j-q$
   controlled by $k=j$. Each fixes the spare 3. Subtraction uses $-j$.
   A controlled sign swaps 1,2. For a dual colour conjugate an addition
   by target signs controlled on the source flag being zero. For a
   factor $\sigma_b$ conjugate by signs controlled on $B=1$.
2. On entering a move $e$ already stores $E$. For the first one simply
   dualize $b_0$ and subtract $a+\sigma_a b$. For $j>0$ update the
   past merged colour to $b'=b+\sigma_b c$, an invertible coordinate
   change independent of the loop. For $j=0$ use its two contributions
   separately, never writing to the exterior. Put $t$ in the $z$ wire
   after dualizing if necessary.
3. For an echo of $k$ with sign predicate $p$, subtract $k$, negate
   when $p$, add $k$, then negate unconditionally. This gives $q+k$
   for $p=1$, $-q$ otherwise, since $-2=1\bmod 3$. Echo $c$ on $E$
   with parity $A\oplus B\oplus X$ (three signs). On legal data even
   parity forces $E=0$, so this produces $U$. Negate if $C=0$ and echo
   $t$ controlled by $B$. When $B=0$ the valid $U$ vanishes. Consecutive
   cancelling duality signs are omitted. No invalid colour can leak to
   3 in these echoes. The shorter zero-hiding shortcut fails this test.
4. Put $(A,C)$ in the flag site of $h$ and $(Z,B)$ in that of $z$
   by xor into the high bits (low bit first). An inequality predicate
   is then membership in $\{1,2\}$. Use the first predicate to toggle
   the high bit of the intermediate flag, use the second to swap
   levels 2 and 3 there, and undo the toggle. This implements the
   scalar flag change. Pack by swapping intermediate colours 0 and 3
   for flag zero, then xoring the flag bit for colour 3. This leaves
   flag 1 for a packed $G$ or any $R$.
5. With both flag pairs still available promote intermediate flag
   $1\leftrightarrow2$ for $(A,C)=(1,1)$, then $2\leftrightarrow3$ for
   $(Z,B)=(1,1)$. Clear the high bit on the $z$ flag by xor of $B$;
   toggle it for intermediate flag 3. Swap levels 2,3 on that $z$ flag
   for $t\ne0$. Its level 3 now controls F4 and level 2 controls F3 on
   the intermediate colour. Reverse those five control operations,
   invert the pack, clear the two copied bits. In particular an
   unencodable zero flag with a nonzero colour never activates the
   mixer, since the packed flag is then 0. The four moves preserve the
   entire clean space, not just the subspace obeying the rules.
6. With $V$ now on the intermediate wire update $t\gets t-\sigma_a V$
   and then $V\gets V+b+\sigma_b c$. This leaves exactly the next
   residual $z-a-\sigma_a f$ and the actual merged label $f$.
   Thus the spectator updates are changes of coordinates on *past*
   tree edges, never on the surviving loop variable. They cancel in
   the pulled-back test even for a superposition of $h$.

**First corner.** Before the first move, after computing $E$, copy
$B$ into the high bit of the $h$ flag. Toggle the intermediate low
flag when $A\ne B$, swap levels 1,2 when $A=B=1$, then 0,3 when
$E\ne0$. Accept levels 0 and 2. Reverse the permutations and copy.
Indeed level 2 is the unrestricted triple; level 0 is the required
deterministic channel with residual zero. Its pullback restricted
to $K$ is $Q_0$. On dirty words the same physical gates and tests
apply, and the clean subspace reduces the pulled-back projector.

## 3. A digon instead of a fifth full move

Now write $b$ for the merged label on $b_3$, $c=a_5$, $x=b_4$ and
$h=b_5$. A final change of tree would read a tadpole tail 0 with
loop vector $\sum_h d_h|h\rangle/\mathcal D$. Inverting it gives
the following digon vector for $b=c^*$ (and zero success otherwise):
\[
  \chi_c=\mathcal D^{-1}
  \sum_{h,\,x\subset h c^*} \sqrt{d_h d_x/d_c}\ |x,h\rangle .
                                                               \tag{2}
\]
Indeed $d_h F^{h b c}_h[x,0]=\sqrt{d_h d_x/d_c}$ on the indicated
channels. The dimension identity normalizes it. At fixed $h$:

* For $h$ or $b$ invertible the unique $x$ has flag $A\oplus B$,
  colour $h+\sigma_h b$.
* For both noninvertible the relative amplitudes in packed order are
  $(v,v,v,1/d)$, exactly the last column of F4.

The wire $b_4$ already holds $x-h-\sigma_h b$. Copy $B$ onto the $h$
flag, flip the $x$ flag for $A\ne B$, pack as in §2, apply F4 only for
the pair $(1,1)$, unpack and uncopy. Subtract the **physical** exterior
colour at 5 from the colour of $b$ and xor its flag into that of $b$.
Test the four sites of $b_3,b_4$ in digit 0, and the two sites of
$h$ in the lines
\[
 (1,1,1,0)/\sqrt3,\qquad (1,d,0,0)/\sqrt{1+d^2}.
\]
Six separate one-site successes suffice. Inverting them on the active
sites yields just (2) and $b=c^*$. In particular the inverse sends the
whole accepting space into the clean space of those sites, even before
imposing the earlier vertex rules. The first three processed labels are
untouched by this test.

## 4. Operator identity on the full space

Write $R$ for the pullback of the product of the six final successes.
Define logical projectors on dirty registers by the decomposition into
the six clean labels plus isolated bad states. For $Q_j$ use the decoded
digits including the default exterior convention. Put $P=K P^{\rm net}$
using (1) on clean boundary registers, zero on all other boundary
sectors. Exterior spares never participate. The following are operator
equalities or projection inequalities:
\[
 [K,R]=0,\qquad KR\le Q_5,\qquad KRQ=Q R K=P .                     \tag{3}
\]
Each completed move takes the clean space onto itself, including
inadmissible words, as do the changes of coordinates. The digon
success preserves it by the inverse description. This proves the first
claim by self-adjointness. In unshifted logical coordinates all four
changes of tree leave $x,h$ fixed as controls, including on invalid
columns. Equation (2) has $x c\to h$ throughout its support. This gives
the second claim. For the third it suffices now to work on clean
admissible inputs; $K$ kills the other spare sectors.

For two consecutive vertices write $a,e,z$ for the old path and
$a',e',z'$ for the new one. The open equality
\[
 \sum_{e'} F^{s a b}_{e'}[a',e] F^{s e c}_{z'}[e',z]
              F^{a' b c}_{z'}[e',f]
 = F^{a b c}_{z}[e,f] F^{s a f}_{z'}[a',z]                       \tag{4}
\]
is the pentagon. It lets us recouple both sides of (1), replacing two
corners by one and an identity on the past tree. At the last corner the
remaining tail $f$ has insertion
\[
 \sum_s d_s F^{s h f}_{H}[H,h]=[f=0]\,d_h d_H.                 \tag{5}
\]
For $f=0$ this is the dimension relation by duality; for $f\ne0$
it vanishes by the verified contraction (including impossible triples).
Undoing only the last recoupling gives (2). For fixed exterior legs
and a fixed past tree the earlier $bc\to f$ rules do not involve
the digon loop. Thus the rank-one action at the digon remains in the
recoupled legal space or gives zero. Inverting *all* four changes
produces no invalid output. This proves (3) without sandwiching away
a possible invalid-output component. There is no claim $KR=P$.

For neighbouring faces the two-corner convention can be checked without
any appeal to commuting-projector folklore. Use a path $(x,b,y,c,z)$,
where $xb\to y,yc\to z$. Its opposite strip is
$(c,z^*,y^*,x,b^*)$. On a strip act on positions 1,3,5 (one-based),
retaining 2 and 4, with coefficient
$F^{s x b}_Y[X,y] F^{s y c}_Z[Y,z]$. Convert the opposite result back
using the inverse reversal (in particular its last digit is the dual
of the new $b$). The two compositions agree, summed over the intermediate
shared digit, for every choice of the two string types: see the exhaustive
test below. The omitted vertex factors involve none of the other loop's
changing labels; hence this is enough. Non-neighbours share at most
diagonal controls. For invalid words the insertion preserves all vertex
tests: only its own incident vertices change labels, and their new and
old triples must both pass. Boundary cleanliness is invariant, as are
exterior decoding and any vertex test away from the boundary. This
establishes $[P_i,P_j]=[P_i,Q_v]=0$ also on the full tensor product.
Projection follows from (3), including when a vacuum channel is absent.

## 5. Exact certificates

No sampling, tolerance, eigenvalue computation or many-body matrix is
used. [identity.py](scripts/identity.py) reads B's data, not the builder.
Its eight rational coordinates multiply using $r^2=13$, $v^2=(r-3)/2$,
$w^2=6(1+r)$; equality of the reduced coefficients suffices. All
radicals have positive choices.

* [Open tests](results/identity0.log): 1,431 orthogonality components,
  46,494 instances of (4), all 216 entries of (5) and 28,188 two-string
  inputs with 1,605,015 output comparisons. Other outputs are absent
  from both sparse products. The opposite strip transform is an
  involution.
* [Physical list verifier](scripts/check.py) imports no construction
  routines. It derives the mixers from the input rather than using the
  formula for $T$, decodes the literal predicates, replays every clean
  input to each move including its coordinate changes, checks the
  entire invalid complement and inverts the digon readout. [Log](results/check1.log):
  63 accepted and 153 rejected vertex triples; per move 7,776 columns,
  783 legal, all 1,431 nonzero entries. The six inverse digon supports
  have sizes 6,6,6,15,15,15. Exterior dirty decoding is checked on
  each predicate separately.
* [exterior.py](scripts/exterior.py) also contracts the two-sided version
  of (4) including unequal output tree labels, and directly compares the
  two-corner insertion with (2) for **every pair** $b,c$. Set the colour
  frame at the first external endpoint to zero, then eliminate five
  exterior colours in order. The action on boundary labels is bijective;
  use zero at the inner endpoint. This batches the 46,656 exterior
  words into 192 groups of 243, **not** a restriction to invariant
  states. In every group propagate all past-tree multiplicities through
  four merges. As a separate check, close the six original transfer
  matrices for the trace and dimension before changing trees.
  [Log](results/exterior.log): 4,626,234 admissible columns,
  2,079,080,298 within-block matrix entries **covered by factorization**,
  not separately materialized. Even rank zero occurs (12,150 words).

## 6. Round 2 · Compiler and new flagship

[THEOREM_COMPILER.md](THEOREM_COMPILER.md) proves the general
reduction for a positive unitary fusion category, including arbitrary
multiplicities, nontrivial pivotal phases, a gapped path, and an
optional termwise one-strength projector model. Its §10 gives the
bounded-overlap extension. The explicit new instance
[D28, half E6](FLAGSHIP_D2.md) has 299 sites, 1,646 pairs,
\(\Delta\ge J/30\,099\,994\) and ten torus ground states.
Its complex six-channel recoupler tests features absent in D14.
The nonintegral centre has genuine multiplicities. The input was
proved using the frozen NF verifier. The [literal Hamiltonian](results/r2/E_terms.json)
and [all-exterior test](results/r2/check_e_all.log) are independent
of the Haagerup construction.

## 7. D25 · A shorter pair Hamiltonian for the D14 order

[FLAGSHIP_D.md](FLAGSHIP_D.md) remains authoritative for D14.
Here we change its propagation and packing only. The same data,
orientation, tests and exact local identities of §§1–4 apply.
All entries in this table are for grouped two-body Hamiltonians
with the same uniformly gapped connection to \(Z(\mathcal H_3)\).
The reference row is included for comparison.

| Program | Sites | Positions | Pairs | Proven \(\Delta/J\) at least |
|---|---:|---:|---:|---:|
| [D14](FLAGSHIP_D.md) | 169 | 451 | 918 | \(1/14\,497\,091\) |
| [D25, window cap 2](results/r2/shrink2.json) | 168 | 410 | 649 | \(1/10\,955\,511\) |
| [D25, window cap 3](results/r2/shrink3.json) | 157 | 399 | 680 | \(1/10\,386\,779\) |
| [D25, window cap 6](results/r2/shrink6.json) | 150 | 392 | 774 | \(1/10\,044\,801\) |

The D25 sites are all ququarts. Use the new file's **slots**,
**separators** and **path**, with the same D14 charges, thresholds
and transfer convention. The first three separators still reserve
triangles. Follow position endpoints in the first field of each
path record, inserting transfers whenever the site changes. Use
\(r_t=1/3\) on the first four edges and 1 thereafter. An ordinary
**controlled**, **test** or **frame** record uses D14 §2, with
its time index now first. A record \([t,{\rm add},c,s,k]\)
uses all three occupied levels \(a,x,b\) of one ordinary site at
positions \(t-2,t-1,t\). Here \(s=\pm1\) is the sign of the shift
from wire \(c\) into wire \(k\). The middle level is a leaf, so
the spanning tree has parent \(t-2\) for \(t\). All other parents
are the preceding index. The leaf admits no transfer. No charge
or readout distinguishes the two descriptions except for the
explicit new positions and labels.

### A three-valued fork

Let \(\omega=\exp(2\pi i/3)\). Denote by \(P_i\) the input
control projectors for \(i=s\,{\rm digit}\bmod 3\), merging the
spare 3 with 0. Let \(T_j\) be the spectral projections of the
positive ternary shift \(S|z\rangle=|z+1\bmod3\rangle\) with
eigenvalue \(\omega^j\), including the fixed spare in \(T_0\).
Equivalently \(T_j=\tfrac13\sum_{k=0}^2\omega^{-jk}S^k\).
Conjugate both families by their respective incoming frames.
On the local occupied order \(a,x,b\) take
\[
 M=\begin{pmatrix}-1&0&1\\-\omega&1&0\\0&1&-1\end{pmatrix},
 \qquad
 N=\begin{pmatrix}1&1&\omega\\
             \omega^2&1&\omega\\1&1&\omega^2\end{pmatrix}.
\]
Replace all three controlled reflection steps **and** their
initial free negation frame by just these two positive pairs,
zero on vacancy, in units of \(J\),
\[
 4\sum_i M_i^\dagger M_i\otimes P_i,\qquad
 4\sum_j N_j^\dagger N_j\otimes T_j.                            \tag{6}
\]
Subscripts select rows. In the joint \(ij\) sector, given the
amplitude at \(a\), the unique solution is
\[
 x=X_{ij}a,\qquad b=\omega^{i^2+ij}a,\qquad
 X=\begin{pmatrix}\omega^2&1&\omega\\
             \omega&\omega&\omega\\ \omega&1&\omega^2\end{pmatrix}.
\]
Substitution uses \(1+\omega+\omega^2=0\). The two-by-two
coefficient matrix on \(x,b\) has squared determinant modulus one
and squared Frobenius norm at most four in all nine sectors.
Hence its squared minimum singular value is at least \(1/4\)
by the determinant and trace of its Gram matrix. Both arm
transports are unitary. The physical pair sum dominates the two
unit-conductance tree edges to \(x,b\) with exactly their joint
kernel, by applying this bound to the two errors. The factor
four in (6) is included in every stated gap. Pair norms are
\(8J,12J\). This is a fixed cost of the shorter walk.

The \(b\) label is precisely addition followed by a control
phase. In unfixed coordinates update only the control frame,
\(W_c\gets W_c\sum_i\omega^{i^2}P_i^{\rm logical}\).
The target frame is unchanged. A continuation therefore has
exactly the logical gate of §2, including on spare digits.
External wires occur only as controls and their frames stay
diagonal, including on the leaf. This is an adaptation of
[A73's two-row idea](../A/FLAGSHIP_A23.md) to the ternary
Fourier table. A fork constrained to \(x=A_i a\) and
\(b=C_j a+D_j x\) would have amplitude matrix of rank at
most two. The table \(\omega^{ij}\) has rank three even after
row and column rephasing. Allowing both equations to involve
the output is essential for this particular solution.

### Proof of the resource and gap claims

[shrink_h3.py](scripts/shrink_h3.py) finds the 40 disjoint
additions in the symbolic D14 file and substitutes these forks.
It packs the remaining 166 one-control gates, eight coordinate
changes and 19 tests into windows with the indicated cap on
ordinary sites. Each ordinary site carries a whole fork or
one or two simple gates, each later separator one simple gate.
For the cap-six list there are 143 clock sites, 142 transfers,
three reservations, 166 simple hops and 80 fork arms.
Clock–clock, owner, boundary and exterior pair counts are
\(400,3,323,48\). No claim of optimality is made.

[check_shrink.py](scripts/check_shrink.py) imports no builder.
It checks (6), the determinant bound, all sixteen two-digit
inputs of every substituted gate, all untouched predicates,
frames and tests against the original symbolic file, every
packing and all pair counts for the three rows in the table.
The [exact certificate](results/r2/check_shrink.log) uses
[gap_r2.py](scripts/gap_r2.py) on the tree, with the original
D14 comparison \(a_0=1,W=2\). In particular at cap six the
readouts are \(5,23,391\), with
\[
 \rho=1207/6561,\quad\beta=1991/3884,\quad
 (d_5,d_{23},d_{391})=(90094,202314,2644608).
\]
Thus \(D_0=2846922\) and the inner ceiling in A23 (9)
is \(2058476\). Wrong sectors still cost at least one by the
signed window charges. The comparison to the tree is on the
legal sector only, with no factor lost in (6). The conditional
variance and readout proof in FLAGSHIP_D §4 uses the unique
tree paths and the same stem suffixes. For the phase path first
compare to scalar tree kinetics after undoing both arm transports,
then reduce ratios on **all** tree edges. The proof of FLAGSHIP_D
§8 applies since all leaf depths exceed the reservation thresholds.

This variant improves the exact-point L4 construction without
requiring another H3 categorical check. It adds cube-root phases
and larger fixed row costs. Cell size and precise programming
remain limitations on a trapped-ion or superconducting qudit
platform. See [the round-two search](NOVELTY.md) for attribution.

## 8. Round 3 · D40 and D39, Izumi near-group centres

The [full specification and proof](FLAGSHIP_D3.md) use
four- and three-dimensional complex multiplicity spaces at
trivalent vertices.
Both models use the same static grouped frustration-free terms
(2) in that document with no perturbative limit. They have
primitive translation symmetry on the same periodic honeycomb.

| Input ring | Centre rank | Cell | Pairs | Proved bounds on \(\Delta/J\) |
|---|---:|---:|---:|---|
| [D40 · \(V_4+4\)](results/r3/V4_terms.json) | 28 | 563 ququarts and 3 qubits | 3,153 | \([1/98472251,1/24110025]\) |
| [D39 · \(\mathbb Z_3+3\)](results/r3/IX_terms.json) | 18 | 657 ququarts | 3,549 | \([1/137904641,1/28235025]\) |

Here \(G+n\) has one noninvertible object \(r\) with
\(r^2=\sum_g g+n r,\ gr=rg=r,\ n=|G|\).
For the [Klein input](results/r3/V4.json) keep a flag and a
colour at each edge, and one vertex ququart for the full
four-dimensional \(rr\to r\) channel. For [IX](results/r3/IX.json)
an edge fits in a ququart, and a vertex uses three levels of
another ququart. Test clean work and two vertices, rotate charts,
recouple four times, then project onto the inverse vacuum column
of a digon. The key reduction is a Fourier decomposition of the
\(n+n^2\) channels. At each momentum only the group state and
the constant multiplicity mode mix, by the same reflection with
entries \(\sqrt n/d,\sqrt{n/d}\). Here \(d^2=n(d+1)\).
A controlled involution costs one data hop by compiler §4.
A single-site inverse frame after an irrational operation keeps
later contacts simple. For D40 only 21 of 1,996 data matrix
occurrences lie outside \(\mathbb Q(i)\), compared with
[267 at fixed logical order](results/r3/resets_V4.log) without
the ten frame corrections.

[Theorem compiler](THEOREM_COMPILER.md) gives the exact transport
solution and full gap with the specific charges, masses, guards and
readout constants of [D3 §§2–5](FLAGSHIP_D3.md). On the entire
tensor product its kernel is a bounded-depth dressing of the
known scalar clock state times the clean input string-net ground
space. The uniformly gapped path identifies the phase with
\(Z(\mathcal C)\) for the actual verified associators. Both frozen
NF verifications returned PROVED. The separate checker verifies
the circuit from the pairs, proves all-exterior equality by open
intertwiners, and checks each trace and both orders on overlapping
open strips. A centre fusion multiplicity of two is certified
for both. D40 is L4 in the specified near-group class and excludes
products of full WZW categories. D39 has an affine realization up
to conjugation and is L3 under that distinction.

[ECONOMY.md](ECONOMY.md) bounds cells in this sequential architecture,
proves an upper bound \(J/(2L^2)\) at arbitrary positive path biases
for a nonpointed input and necessary flux distance \(L\), and
counts many microscopic levels by simultaneous punctures. It also
shows why exact cyclotomic programming fails for these local
projectors in the chosen coordinates. These statements do not
rule out smaller pair models by other mechanisms.

R0 covers the kernel and gap problem. The strong physical
criterion remains open. A programmable trapped-ion or
superconducting array would need many addresses and calibrated
matrices. For D40 the immediate problem is to protect the
reflection and matching dimension line by local physics.
See [NOVELTY.md](NOVELTY.md) for the targeted search and
attribution. The category, input gauge and clock method predate
the specific new lists.

## Round 4 · Haagerup boundaries and domain walls

[FLAGSHIP_D4.md](FLAGSHIP_D4.md) contains the full construction and
proofs. The category data come from the supplied
[H3](../B/results/r2/h3.json) and [H2](../B/results/r3/h2.json)
associators. Work on the dual of a triangular cylinder of period
at least ten, with at least two full homogeneous rows separating
modifications as in §2 there. The bulk is \(Z(\mathcal H_3)\)
or its braided equivalent \(Z(\mathcal H_2)\), hence L4.

### Two shared subgroup rows and two gapped ends, D53–54 and D61–63

On an ordinary H3 face keep D14. On an internal marked row allow
horizontal bonds of the triangulation only in
\(S=\{1,g,g^2\}\). These are the edges crossing between the two
banks in the dual net. Replace the full plaquette sum by the average
of the three subgroup shifts of all six walk colours. The two
banks share both the horizontal labels and the averaged action.
On each end keep the half face and take either \(S=\{1\}\) or
the full subgroup. The trivial associator for an outer group leg
makes the shift an exact insertion on every allowed word. Subtract
the reference colour from the others, enforce the corners on the
owned bond, and test that colour on the uniform line. This gives
the readout for the positive group in (5) of the flagship.

All physical sites have dimension at most four on a full tensor
product. Per face take the data wires, a shared reservation site
and an ordered pulse. Sum the squared vacancy and reservation
charges, the propagation forms
\(\|\psi_b-r_t V_t\psi_a\|^2\) and the single-wire readout penalties
at their clock levels, all with coefficient \(J>0\). The ratios
are \(1/3\) through step four, then one. The controlled gate is
realized by the sum of two single-wire hopping matrices in
quadrature. Consequently each expanded term uses at most two
sites. Positivity and annihilation hold for the groups. There is
no expansion in a small parameter. The additional contact matrices
have entries in \(\mathbb Q(i)\).

| Cell | Sites | Addressed pairs | Interaction data |
|---|---:|---:|---|
| Ordinary D14 | 169 | 918 | [contacts](results/contacts.json) |
| D53 interior row | 24 | 98 | [full row](results/r4/row3.json) |
| D61 inverted matching | 24 | 98 | [full row](results/r4/row3_inverse.json) |
| D54 unit bottom, top | 13, 9 | 29, 30 | [bottom](results/r4/bottom1.json), [top](results/r4/top1.json) |
| D54 subgroup bottom, top | 18, 14 | 56, 57 | [bottom](results/r4/bottom3.json), [top](results/r4/top3.json) |

At the absent bottom reservation bond use the scalar step as
specified in §5.1.
Translation along each row is exact. The gap on the entire
physical tensor product is at least \(J/14\,497\,091\) for all
allowed sizes, choices of ends and numbers of rows.

D61 inverts the group matching at the upper bank of an H3 seam.
Conjugate upper ordinary controls on the horizontal stub by the
colour swap \((1\ 2)\) and reverse the reference colour for the
two upper sides inside the row. Only four row hopping matrices
change. Denote the two walls by \(M_\epsilon\) for signs
\(\epsilon=+1,-1\). They have the same labelled transmission.
For walk exteriors \((g,1,1,g,1,1)\) their local ranks are zero
and one, respectively.

The intrinsic distinction uses the two-sided module actions.
On the three simples \(m\) where \(\rho m\) and \(m\rho\) are
both simple, \(g m g\) fixes none for D53 and all three for D61.
Balancing over the intermediate pointed category and resolving
the two orbits of H3 gives
\[
 M_\epsilon\boxtimes_{\mathcal H_3}M_\delta\simeq M_+\oplus M_-
 \quad\text{for every pair of signs}.
\]
See [§7.5](FLAGSHIP_D4.md), [action tables](results/r4/walls.json)
and the [independent orbit and disk checks](scripts/check_d4_twist.py).

### H3–H2 Morita wall and the module reduction, D55

The correct algebra for H3–H2 is \(1+g+g^2\).
The dual of \(1+\rho\) in H2 is H1. The H3–H2 interface is
invertible. For non-invertible Haagerup interfaces use D53 or D61.
[The mixed table](results/r4/link.json) is obtained by resolving
balanced tensor products over the group algebra in H3. All
diagonal entries agree with B after reversing the H2 colour.
Put the two types of row next to each other, put one of the two
mixed simples on crossing bonds and include a vertex digit for
multiplicity up to three. The full central plaquette projector
is read by rotating vertex charts, merging five times and testing
the unit tail and the dimension line.

Use the same physical Hamiltonian with the [six circuit plans](results/r4/program.json)
and the exact expansion of §5.3. Attenuate through step seven on all
faces including short rows. Padding the ordinary paths to 296,208
positions gives at most 148,125 sites and 444,332 addressed pairs
per ordinary cell with gap at least \(J/5\,193\,753\,052\,299\).
This implementation allows D53–54 in either material. For arbitrary
unitary modules or bimodules, §1 gives the reduction from complete
coherent action data by [D30](THEOREM_COMPILER.md). It assumes
bounded sizes and overlap, positive compatible traces, and a nonempty
vacuum on the chosen surface. The uniform gap then follows for
each fixed input. The explicit costs above concern the Haagerup
construction only.

### Exact solution, checks and physical limits

The vacancy and ownership differences are conserved. Wrong sectors
cost \(J\) or more. In the zero sector the controlled unitary
dressing removes the hops on the data. Root reachability and
the pulled-back failures give exactly the legal clock vacuum times
the logical vacuum and clean work before this dressing. Conditional
resampling and the resistance comparison of §6 control the gap
uniformly, including partial-height faces and dirty data. A
bounded-range gapped path removes the clock. This is R0 for the
ground spaces and gap. There is no solution of the full excited
spectrum or claimed perturbative stability radius.

Write the vacuum columns as \(B=[1+\pi_1+2\pi_2,1+\pi_1+2\sigma_1]\).
The native Morita identification exchanges \(\pi_2,\sigma_1\)
by \(P\). On cutting a shared row the remaining single holonomy
and stabilizer projection give
\(W=R R^t=\boldsymbol 1_{2\times2}\oplus 2I_4\oplus0_6\)
where the first block has all entries one. Thus the tunnelling
rank is five. With \(k\) shared rows and parity \(\epsilon\)
of material changes, the exact annulus matrix is
\[
 B^t P^\epsilon W^k B =
 2^k\begin{cases}
 \left(\begin{smallmatrix}6&2\\2&6\end{smallmatrix}\right)&\epsilon=0,\\
 \left(\begin{smallmatrix}2&6\\6&2\end{smallmatrix}\right)&\epsilon=1 .
 \end{cases}
\]
[Labelled matrices](results/r4/channels.json) follow from the
two central actions and the tube decomposition in §7. Dimensions
alone would leave the labelled transmission ambiguous.
The bulk identification uses the entire fusion-category input
and Morita equivalence. Matrix arithmetic alone is insufficient.

[Independent replay](scripts/replay_d4.zsh) covers both diagonal
inputs, 1,461,888 pentagon coordinates, 6,171,984 adjacent cuts
and 197,424 exterior cases by open tensor identities and per-word
tests. It checks the six short contact templates and the six
compact recoupling programs. The large program uses a proved QR
expansion with checked gate identities. Its fully expanded matrix
products have not been independently multiplied. The
[annular check](scripts/check_d4_annulus.py) computes 324 joint
character ranks from the two commuting pointed actions.

[ECONOMY §§6–7](ECONOMY.md) gives lower bounds on the inverse
gap in hopping units for arbitrary pair parents of the specified
clock codes. It permits even terms coupling to illegal clock states.
It does not establish a minimum cell size across different encodings.
[NOVELTY.md](NOVELTY.md) compares prior wall Hamiltonians, the
published condensation channels and exact locality reductions.
The candidate contribution is the microscopic realization with
the stated gap. Programmable trapped-ion qudits are a conceivable
platform. The strong P criterion remains open because even D53
retains D14's large bulk, many addressed bonds and unprotected
irrational coefficients. The immediate design problem for D55 is
a short coherent mixed recoupling implementation that keeps all
multiplicity phases.

## Round 5 · Exact Haagerup chains on small spins

The preferred model is [D81](FLAGSHIP_D5.md#d81). It is a periodic
two-leg ladder with **one ququart per leg**, only three distinct
pair couplings per rung, and a rung interaction that selects all
three phases. [D72](FLAGSHIP_D5.md) reduces one leg to qutrits at
the cost of two crossed bonds and a weaker sector guarantee. Both
have the same explicit Haagerup MPOs after the change of local
code. D80 is a period-three choice of exchange giving the full
spectrum of either model. See the [complete terms](results/r5/spins.json)
and [derivations and conventions](FLAGSHIP_D5.md).

### D81 Hamiltonian

For \(L\ge3\) rungs let \(f_i,q_i=0,1,2,3\), indices periodic.
The type \(t\) on a rung is 0 for \(f<2,q>0\) (R), 1 for
\(f<2,q=0\) (B), and 2 for \((2,0)\) or \(f=3,q>0\) (C).
For target \(h=0,1,2\), let the rung energy in units of \(J>0\)
be \(A_h(f,q)=3|t-h|\), with value 6 on the four remaining
pairs. Put
\[
 H_h/J=\sum_i\left(A_h(f_i,q_i)+X(f_i,f_{i+1})
              +Z(q_i,q_{i+1})+K_{i,i+1}\right),
\quad
 X=\begin{pmatrix}0&6&1&6\\6&0&1&0\\1&1&0&6\\6&0&6&0\end{pmatrix}.
\]
Here \(X\) is a table of diagonal energies, \(Z\) is zero
on equal colours, 1 for exactly one zero colour, 3 for two
different nonzero colours. On that same colour pair \(K\) is
the orthogonal projector on the span of
\((|jk\rangle-|kj\rangle)/\sqrt2\), \(1\le j<k\le3\).
The model is frustration free term by term. It requires only
level-dependent pair energies and exchange on one leg. A
programmable trapped-ion qudit ladder is a possible platform,
without a claimed engineering implementation.

| Target | Dual of the module | Ground rank | First energy | First rank |
|---|---|---:|---:|---:|
| R, regular | H3 | 6 | \(5J\) | \(6L\) |
| B, pointed | H2 | 2 | \(5J\) | \(11L\) |
| C, four objects | H1 | 4 | \(5J\) | \(5L\) |

The entire table holds on the unrestricted tensor product.
Below \(6J\) no word can have two wrong rungs, a type two steps
from the target, an unused code or a flag transition of cost 6.
With no wrong rung, a nonconstant allowed colour sequence on a
circle costs at least 6. With one, the other rungs must be
constant and each junction costs 1. Thus the only low words are
the constant target vacua and isolated neighbouring boundary
types in these vacua. The number of allowed insertions per
position is \(6,\ 4+7,\ 2+1+1+1\), respectively. The positive
exchange annihilates all these words. The orthogonal complement
stays at or above \(6J\). Illegal eigenstates at equality show the
limit of the guarantee. Reducing the nonzero colour cost from
3 to 1 at R gives a second exact gap \(2J\) and a mobile band
\(J(3-\cos p)\) with the regular Haagerup action, still below the
illegal threshold.
The [coupling inequalities](FLAGSHIP_D5.md#d81) also give an open
region within this symmetric family with the default two low
multiplets separated from all other states.

The three supports are optimal for this low spectrum in two
registers with basis words [by §6.2](FLAGSHIP_D5.md).
Already the six constant R vacua force both leg couplings.
At B the seven possible single-rung replacements of \(b_1\)
at the gap force a coupling between legs. The bound concerns the
union of translated pair supports across targets.

### From the strip to the symmetry

This is the width-one diagrammatic reduction of the
\(Z(\mathcal H_3)\) sandwich. A regular D54 symmetry rim faces
physical segments of types R, B and C. The first two are the
regular and pointed D54 ends. To obtain C, split right modules
over \(1+\rho\) on the **H2** side of the D4 link. Induction and
forgetting between B and the two outer ends, and character shifts
within R, give the 46 allowed ordered pairs of height labels.
The legal cyclic walks span a reducing sector. A nonzero exchange
there simply swaps two R colours with identical allowed neighbours.
The boundary type at each site is conserved. The junctions have
static positions, with nontrivial mixing of labels by the lines.
This derives the action from the strip without retaining or
truncating a bulk propagation clock.

Use [lines.json](results/r5/lines.json) and the explicit
[six MPOs](results/r5/mpo.json) in [§§2–4](FLAGSHIP_D5.md).
Their zero extensions commute on all spins. The tensor unit is
the walk projector \(P\), so the unital action is **emergent**.
On that sector fusion is \(Y_sY_t=\sum_a N_{st}^aY_a\).
Open fusion vertices are overlaps of two isometric decompositions.
The mixed pentagon transports them including multiplicities.
Three-line recoupling is the fixed H3 associator, and on constant
words the open endpoints retain the full module associators.
[Grossman–Snyder, Theorem 3.25](https://arxiv.org/abs/1102.2631)
then supplies exhaustiveness in the requested module sense.
This is **L4 for a 1+1D categorical symmetry**.

[§5](FLAGSHIP_D5.md) gives the partial periodic MPO intertwiners.
In the two central-to-outer maps the sequence of constant runs
rotates while the lengths stay fixed. Their first-excitation
images together exhaust the first excited space at B in D81.
The outer-to-outer map passes through the common unit channel in
the free-module bases. The uniform matrices have ranks \(2,2,4\).
Unequal ground ranks exclude a full periodic unitary equivalence.
The maps have kernels even in the symmetry sector.

### D72 and the full-spectrum choice

D72 packs all twelve heights into a qutrit and a ququart.
Two crossed diagonal tests compensate a colour cost at a
junction. [Equation (3)](FLAGSHIP_D5.md) lists all coefficients
including the required rung subtraction. The full gap is \(2J\)
for every target. Illegal states already occur at that energy.
D76, an intermediate example in (5), instead pays for a third
spin and realizes the **entire** sector as the common kernel of
pair guards. [§6.1](FLAGSHIP_D5.md) rules this out with two
ququarts in the specified word codes, even with off-diagonal
positive pair tests. This leaves D81's spectral guarantee intact.

The kernels, gaps and lines are exact without perturbation theory.
For **R0 including all energies** use D80. Keep \(K\) only on
bonds starting at \(i=0\bmod3\), leaving the diagonal costs of
every bond intact. The six-spin period of D81 then has nine
pair supports. Separator colours, flags and unordered active
pairs are conserved. Each nontrivial correction is independent
and its doubled traceless part squares to
\((1+\delta^2)I\), where \(\delta\) is the change in the energy
of the two exterior bonds under exchange. The explicit signed
sum and projectors in §1.4 include all illegal sectors. Turning
back on every exchange gives a symmetric path at fixed gap.
The full uniform-exchange spectrum remains open.

[Replay](scripts/replay_d5.zsh) binds all six inputs and runs
checks independent of the generators. [§9](FLAGSHIP_D5.md)
describes the arithmetic and the evidence. [Round-five priority
review](NOVELTY.md) identifies Jia's tensor-product ladder,
Bottini–Schäfer-Nameki's three phases and earlier Haagerup MPO
dualities. The specific small-spin construction and cost bounds
are candidates for novelty. The immediate design question is
whether the protected D81 window can be kept at D72's smaller
register size. There is no claimed full-spin unital action,
stability under arbitrary small per-site perturbations or
two-dimensional intrinsic order of these chains.

## Round 6 · D89/D93–98 and D88/D99, refinements D100–102

[FLAGSHIP_D6](FLAGSHIP_D6.md) specifies the full Hamiltonians and
proofs. The [Round 6 audit](NOVELTY.md) separates the published
category and extension results from the proposed physical realization
and defect calculation.

The principal model uses the rank-eight de-equivariantization
\(\mathcal{AH}_4\) of the \(\mathbb Z_4\times\mathbb Z_2\)
generalized Haagerup solution. Put a colour ququart and X flag qubit
on every honeycomb edge, a multiplicity qubit at each vertex, and
a scratch ququart, clock sites and one three-role owner ququart per
face. The primitive [AH cell](results/r6/AH.bulk.json) has 2,538
sites. The [D102 counter](results/r6/AH.bulk.sparse.json) reduces
its addressed pairs from 209,633 to **63,377** by retaining
occupation penalties on compatible data boxes. The other input is
\(3^{V_4}\), with [1,290 sites](results/r6/K.bulk.json) and
[15,882 pairs](results/r6/K.bulk.sparse.json) after the same
reduction from 27,374.
It has no vertex digit. These are abstract programmable-qudit models.
The cells and the nonsymmetry-protected calibrated amplitudes fail P.

For either file use
\[
 H=J\sum_i(H_{\rm charge}+H_{\rm stem}+H_{\rm anchor}
                  +\sum_{w\ {\rm window}}H_w+H_{\rm end})_i,\quad J>0 .
\]
The squares in §6 and ordered contact lists give every coefficient.
For the recommended AH build apply the two substitutions in §8,
using the [quartic table](results/r6/AHq.spec.json) and D102.
The [term iterator](scripts/d6_terms.py) gives this combination
as `terms('AHq','bulk',True)` and likewise for the crossing profiles.
A mode is selected by separate pair penalties against the data digits.
Its channel is reset, scattered by a block of the actual F, and
restored in the new basis. This realizes five recouplings of a disk.
A final product test for the vacuum tail and dimension vector gives
the exact disk projector on legal root columns. No perturbative
order, energy hierarchy, Schrieffer–Wolff remainder or thermodynamic
extrapolation occurs. Integer conservation laws isolate the admissible
clock words. Conditional on neighbours, the passing amplitudes are
unique up to their root data. Section 7 gives a finite-depth
identification of the kernel, a strictly positive size-independent
gap \(Jg\lambda^2/16\) and a gapped local path to the commuting
string-net. Here g is a fixed finite conditional bound and
\(\lambda>1/4\) is the exclusion heat-bath estimate. The proof
uses the positive spherical structures, disjoint control preimages,
diagonal exterior reads, finite-range overlap, and periods at least
ten, as verified or established in §§1–7. The exact solution is
R0 for the kernel and gap, with no full-spectrum solution.

The published Cuntz solutions are converted to splitting isometries
and strict-unit F coordinates in §1. The frozen verifier returned
PROVED for [AHq](results/r6/packageAHq.log) and
[K](results/r6/packageK4.log). D100 reduces the AH gauge to
\(\mathbb Q(\mathrm i\sqrt d)\), after two direct degree-16
attempts timed out. Unitarity, the cubic equations, the gauge
change, both sets of pentagons, all channel columns and the
tadpole are checked independently. D101 labels every twist species
using rotation moments, pointed characters and the remaining
two signs in the odd corner. See [serial replay](results/r6/audit3.log).
The string-net theorem gives the full centre category. The rank-22
AH centre is L4. The chosen GIS lift of an AH BrPic involution is a
two-body domain wall implemented by decoding the two crossing profiles
of §4. It interchanges two pairs of \(\Phi\)'s, has 18 twist species
and gives a rank-74 double upon gauging (§3). The rank-40 K centre
admits a triality cut and the known rank-48 gauging, conservatively
L3 given the conformal-inclusion connection. These counts pertain
to the specified coherent graded extensions. No physical Hamiltonian
for moving branch points, all-centre F,R tables, or result on the
other two AH involutions is asserted.

The main open physical step is to replace the large branching clocks
and their dense occupation penalties by a sparse, small primitive
cell with interaction ratios forced by a microscopic algebra.
The proof gives no useful device-scale lower bound or noise tolerance.
The interacting disk calculation falls outside the free-particle
hypothesis and does not refute closure of weak integrality under
finite-group gauging.

## Round 7 · D118 and D120–121, a shorter exact H3 disk and a limit on pulse designs

[FLAGSHIP_D7.md](FLAGSHIP_D7.md) contains the complete construction,
its off-code proof and the alternative lower bounds. [Every matrix
entry](results/r7/terms.json) is specified in the physical basis.
The two-dimensional translation cell on the dual honeycomb contains
six shared data ququarts and 114 private clock ququarts. It has 425
pair supports, maximum degree 67 and 148 distinct pair matrices.
The 1,411 nonzero pair-entry values are fixed by a common unit J
and the explicit algebraic formulas in §6. The 12-dimensional
torus kernel and full gap satisfy
\[
 \ker H=\mathcal U(|\Omega\rangle\otimes
               \operatorname{enc}\mathcal G_{\mathcal H_3}),\qquad
 J/1\,771\,516\le\Delta\le J/619\,458.
\]
The solution uses extensive conserved window charges, three
owner-free exclusion steps, D25 clock branches, and 147 binary
controlled steps. A signed residual permits hiding deterministic
zero colours during additions. Even though the intermediate
representation spills on illegal inputs, a backward calculation
from the terminal projector proves the needed vertex inequality.
A relative chemical potential and endpoint pins replace the window
cliques. This is an exact, nonperturbative grouped-frustration-free
Hamiltonian on the full product. A bounded-depth dressing and a
uniformly gapped comparison to the positive spherical H3 net
identify the full bulk category as \(Z(\mathcal H_3)\), L4.
R0 describes the ground space and gap. The excited spectrum is
unsolved. The many programmed ratios, 1/1024 number offset and
wiring would be demanding even in a programmable trapped-ion or
superconducting ququart array. Both quantitative targets are missed.

For four separately exact recouplings with read-only exterior
digits and a product digon measurement, the one-pulse lower bounds
are 12, 42 and 51 sites for Fib, H3 and AH4. Invariant product
words with independent-set exclusion and a fixed environment
during activation raise these floors to 13, 43 and 52. Coherent
scratch on the four outer labels still requires 41 for H3 under
the same extra conditions. A weaker theorem for a fused disk uses
only the support on admissible inputs. The associated inverse gap
bound counts entangling transitions along every shortest path.
See [hypotheses and proofs](FLAGSHIP_D7.md#1-architectures-and-results).
D118 itself uses shifted registers and nonunitary individual
blocks in its ternary forks. No phase-wide lower bound is known
here. The open step is a different compact disk measurement
which also avoids the explicit slow mode. [Targeted comparison](NOVELTY.md#round-7--economy-of-an-exact-exotic-disk)
covers the prior pulse, number-tuning and gate-count work.

**Smallest layout, D120.** Use [the matrices here](results/r7/v116/terms.json)
including the \(2J\) constant per cell. Six data and 110 clock
ququarts give **116** sites, 405 pairs and degree 64. There are
138 ordered pair matrices, 1,411 nonzero pair-entry values and
1,124 different signed real or imaginary parts. The gap satisfies
\(J/1\,730\,575\le\Delta\le J/609\,854\).

**Fewer coefficients, D121.** The [120-site variant](results/r7/vm/terms.json)
uses eight frame corrections, 414 pairs, maximum degree 64,
129 ordered matrices, 591 entry values and 210 signed parts.
Its gap satisfies \(J/1\,855\,208\le\Delta\le J/638\,666\).
Both packings extend the counting windows and use \(J/16\,384\)
as relative chemical potential. Both have the same exact
ground-space and phase proof. The largest combined pair has
norm \(J(13+\sqrt{137})/2\) in all three layouts. See
[§11](FLAGSHIP_D7.md#11-smaller-layout-simplified-coefficients-and-replay)
for all changes and independent checks.

D122 shows that even arbitrary clock reweightings in this family
miss the gap target if opening one test still produces a
positionwise orthogonal zero with active mass at most \(1/3\),
the same height constraints, and each changing hopping block
has norm at most \(J\). The proof gives \(J/\Delta>147\,465\)
even for the shortest of these three programs. It leaves open
other disk algorithms and graphs.

**Optional D123 counter.** In [§11, equation (17)](FLAGSHIP_D7.md#d123-trading-extra-pairs-for-a-larger-chemical-potential)
mark the centre of each consecutive three-site block of a window.
Charge marked pairs and both variable endpoints. This raises the
chemical potential to \(J/49\) with [690 pairs for D120](results/r7/m116/terms.json)
or [736 for D121](results/r7/m120/terms.json) and 140 or 131
ordered matrices respectively. Degree stays at 64. The same
ground space and gap bounds follow from a missing-site argument
within each block and 105 exact inequalities on pairs of blocks.
The many couplings and high degree still miss the physical goal.
[Serial verification](results/r7/replay3.log) includes both choices.

## Round 7 stop record, 2026-12-22 at 15:50

Work stopped at D124. The smallest completed candidate D120 used 116 ququarts, 405 pairs and maximum degree 64 for the exact ground space of \(Z(\mathcal H_3)\), with \(J/1{,}730{,}575\leq\Delta\leq J/609{,}854\). D121 reduced the number of pair matrices to 129 on 120 sites. Neither met the size or gap target. D124 gave a 43-site lower bound only for the specified read-only pulse construction with exclusions and invariance. The [archived study](FLAGSHIP_D7.md) and [last report](results/r8/prior.txt) are background. This direction is closed under the physical filter.

## Round 8 · a superconducting array for the order-eight dihedral double

D144 and D143 have an **R1, L1 result for their autonomous spin Hamiltonians** at sufficiently small fixed positive \(g/U\). The ratio does not scale with volume. The proof gives no certified moderate value. The physical counts are for retained qudits and signed exchange strengths, with passive wiring and pump costs specified separately. Under a requirement of a demonstrated order-unity numerical operating ratio or only four independent raw drive settings, the primary physical target remains unresolved. A precise all-ratio exclusion for the simpler pair array is given below. The full treatment is in [FLAGSHIP_PHYS.md](FLAGSHIP_PHYS.md).

### D144 · five doublets

On the triangular lattice with neighbour vectors \(d_j=(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)\) in order, use five doublets \(A,B,C,D,F\) per cell. A letter means its Pauli \(Z\), at \(v+d_j\) if subscripted by \(j\), otherwise at the summation site \(v\). Write \(X(P)\) for its transverse Pauli. Define
\[
 \begin{split}
 Q'_v&=(4-F-A C_3-A B F D_5-B F C_1 D_1)/2,\\
 L(R,S)&=(1+RF+SF-RS)/2,\\
 H&=\sum_v U Q'_v-g\sum_v\big[
 X(D_0)X(A_1)L(B,C)+X(C_2)X(B_3)L(A,B_4)\\
 &\hspace{47mm}+X(C_4)X(D_4)X(A_5)X(B_5)\big].
 \end{split}
\]
This uses the four signed coefficients \(-U/2,-g,-g/2,+g/2\), one field, three pair products and nine four-terminal current products. The fifth spin is pinned by the field with its full two-state space present. See [all contacts](results/r8/doublets.json) and the [circuit diagram](results/r8/doublets.png).

Use the two lowest opposite-parity levels of a split, inductively shunted superconducting circuit. A transverse flux coordinate and an even loop coordinate project to \(X,Z\) after offset adjustment. [Section 10](FLAGSHIP_PHYS.md#10-five-doublets-with-twelve-shared-drive-frequencies) gives the two-mode potential and the open conditions for nonzero matrix elements. Signed pickups in a balanced Josephson mixer give a product of two or four sines. Static settings give the longitudinal terms. Pumping all signed sums of the transverse transition frequencies supplies the transverse products. The circuit uses twelve distinct AC frequencies, with 24 uses and up to 78 passive cosine branches per cell. This is a proposed, demanding implementation. Higher modes must be well separated, drives dispersive relative to leakage and unwanted sidebands, and residual static and rotating-frame errors small on the topological gap scale. The spin proof does not establish lab-frame stability for arbitrarily long drives.

### D143 · two ququarts per triangular position

A second implementation uses two four-level biased flux circuits per position with six distinct spectra in a three-position cell. Write \(Z_{s,i}\) for the three parities of an even word on triangle \(s=0,1\) with corners \(v+d_{s+2i}\), \(i=0,1,2\), and \(\bar Z_{s,i}\) for the same edge read from the other triangle. \(T_t\) flips the two bits incident at \(v\) on each of the two triangles centred at \(v+d_{2t},v+d_{2t+1}\) containing that corner. Take
\[
 H=U\sum_e(1-Z_e\bar Z_e)/2-g\sum_{v,t}T_t M_t,
\quad M_2=1,
\]
where \(2M_t=1+Z_{0,i+1}\bar Z_{0,i+2}+Z_{1,j+1}\bar Z_{1,j+2}-Z_{0,i}Z_{1,j}\) for \((i,j)=(t,2-t)\), \(t=0,1\), with the last single-colour read at \(t=1\) changed from \(Z_{1,2}\bar Z_{1,0}\) to \(Z_{1,0}\bar Z_{1,2}\). Each of the six axes per ququart is a sum or difference of two physical transitions in the level frame in §2. There are three pair supports and five distinct four-port supports per upward triangle. A proposed passive SQUID sums six flux coordinates with parametric selection of quadratic and quartic products. Its price is 816 real frequency lines per triangle, with all required transitions resolved and higher-mode admixtures small. See [wiring](results/r8/mixer.svg), [mixer table](results/r8/mixer.json), [checker](results/r8/check_d8_triangle.log) and [§8](FLAGSHIP_PHYS.md#8-compact-circuit-on-one-upward-triangle).

### Why the sign changes the order

Matching gives three flat binary layers. D144 realizes their triangle words as \((A,AB,B)\) and \((CD,C,D)\) on the \(F=+1\) space. Each vertex owns three alternating radial mismatches. The three moves change different pairs of them, so no one-step return exists. Two steps give a scalar and the first nontrivial return takes all three moves. The signed amplitude is a product of two binary controlled signs. With locally lifted vertex bits \(s\), and \(D_v\) their full vertex flip, the projected answer through third order is
\[
 -3Ng^2/(2U) - \frac{3g^3}{2U^2}
 \sum_v D_v (-1)^{\sum_{j=0}^5 s_{v+d_j}s_{v+d_{j+1}}}.
\]
All six orders have denominators \((-2U)^2\). The [independent doublet audit](results/r8/check_d8_doublets.log) and the ququart audit check all 64 neighbouring words, using the actual contacts.

The sign is the derivative of the three-colour CCZ wavefunction. Gauging gives \(Z(\mathrm{Vec}_{\mathbb F_2^3}^{\omega})\) with \(\omega(g,h,k)=(-1)^{g_0h_1k_2}\). The last-bit subgroup algebra has pointed bimodule dual with multiplication \((a,b,c)(a',b',c')=(a+a',b+b',c+c'+ab')\) and trivial associator. Thus the braided category is \(Z(\mathrm{Vec}_{D_4})\), with 22 torus states and fourteen dimension-two species. See [Morita and holonomy checks](results/r8/check_d8_category.log) and [two frozen NF proofs](results/r8/check_d8_nf.log). The identification uses a local flat-field change of lattice and Morita equivalence. It does not infer a category from rank alone.

[Section 5](FLAGSHIP_PHYS.md#5-uniform-stability-at-small-fixed-ratio) proves a gap above the 22-state band of at least \(3g^3/(2U^2)\) on sufficiently large compatible tori with bounded aspect ratio. The proof uses local integer-spectrum Schrieffer–Wolff rotation, a finite-range commuting reference with guarded stars, local compression on contractible disks, and the Bravyi–Hastings spectral-flow estimate. Terms of lower order outside matching are bounded relative to the seam penalty. A norm estimate on the whole nonconserving remainder permits restoring it even in the presence of the fast defect dynamics. This is not an exact microscopic commuting solution.

**Alternative sharp exclusion.** With the exact D143 matching geometry, remove all ring controls and use only the three bare transverse exchanges \(g_t>0\) and matching \(U>0\). For all such fixed ratios the local algebra reduces to signed single-vertex tetrahedra, with a connected cube in the dual basis. Positivity fixes both central signs and a bounded-depth local rotation leaves three toric codes. See [D142](FLAGSHIP_PHYS.md#7-a-precise-all-ratio-exclusion-with-the-rings-removed). [D141](FLAGSHIP_PHYS.md#6-six-rings-suffice-and-five-cannot-give-this-cubic-star) separately proves six ring products necessary for the specified real cubic sign construction.

**Scope and priority.** [NOVELTY_PHYS.md](NOVELTY_PHYS.md) covers existing Josephson dihedral arrays, gauged SPT parents, superconducting processor protocols and the symmetric pair limit. The candidate contribution is the specific small-cell signed resonance. No L2 phase or claim of a working device. The next theory question is a certified moderate coupling interval. The next circuit question is tolerable imbalance and leakage at a usable gap.
