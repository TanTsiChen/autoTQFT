# Thread C models

## Round 15 · C230–C243, native symmetry and a real exchange variant

[Theorems, Hamiltonians and derivations](FLAGSHIP_PHYS5.md) · [Prior work](NOVELTY.md#round-15--native-exchange-small-cells-and-the-role-of-color-symmetry) · [Independent check](results/r15/direct.txt) · [Magnetic bound](results/r15/fast.txt) · [Charge and category](results/r15/charge.txt)

**Native target.** I obtained an obstruction with explicit encoding hypotheses. A fully native realization remains open. In a square Mott array of \(^{87}\mathrm{Sr}\) nuclear fundamentals with color-independent swaps and real three-site cycles, give each cell two regular group links. They can be encoded jointly on up to six atoms. If an isolated ground band or its perturbative limit is the ordinary or twisted flat fixed point, the reduced states on any two cells are a product of maximally mixed states on the two images. Every global infinitesimal color rotation has zero variance on the band, forcing the complete cell image into the singlet sector. There are at most five singlets and at least 36 states needed. For an ordinary fluctuating gauge singlet the same exclusion holds under the three-cell support condition (3). Separate left and common right actions force at least nine color singlets even for groups with tensor-product multiplicities. The [group calculation](results/r15/native.txt) checks the three named examples. A third test bounds the distance to the proposed local marginals at fixed gap over strength. None applies automatically to delocalized encodings. The smallest escape for separate links with common-axis fields is an equal-color repulsion on pairs. Even then same-sign swap and ring perturbations leak out of the ordinary flat orbit sum by degree two. See §§1–2 for the scope.

C243 extends the fixed-point obstruction to a uniform field of arbitrary strength. Choose a highest-weight ground vector for the ordering of levels by this field. The product marginals force each cell image into a single highest-weight multiplicity space. The maximum size is 16, even allowing jointly encoded outgoing links.

**Positive result, R1 at microscopic \(K=4\), prime L1.** Use the C225 positions, levels and \(A,B\) operators below. With \({\cal X}(T)=T+T^\dagger\) the new six-site model is
\[
 H_{\rm X}=DQ-t\sum_v(A_x^\dagger A_y+{\rm h.c.})
 -t\rho\sum_v\left[{\cal X}(B_X){\cal X}(B_Y)+
 {\cal X}(A_x){\cal X}(B_Y)+{\cal X}(A_y){\cal X}(B_X)\right].
\]
At \(U=D\) the entire nonscalar microscopic fourth order in units \(D\lambda^4\rho^3\), \(\lambda=t/D\), is
\[
 M-\rho\left(3\sum_e X_e+\frac5{12}\sum_{\rm mixed}Y_m+
 \frac56\sum_v Y_{v,XY}\right).
\]
Both weak channels now operate on each weak bond. Eight orders of the face loop survive, and only complementary mixed pairs can make the transposition star at second order inside this coefficient. The strong hopping preserves the total vacancy count separately at each matched position. Treating it exactly in the fast Hamiltonian gives a two-cell inverse and bounds the number of changed cells in any premature return. This yields a common interval for this model and C225,
\[
 0<\lambda\le1/4,\quad 1/2\le U/D\le2,\quad 0<\rho\le 2^{-10^{18}}.
\]
The weak bound is only a very conservative sufficient one. For large square tori the width of the eight-state band is superpolynomially small and \(E_9-E_8>D\lambda^4\rho^5/10\). At \(U=D\) the ratio of the gap to \(D\lambda^4\rho^5\) tends to \(25/96\) for the new model and \(3/16\) for C225 as both ratios go to zero and the torus grows. §§4–6 give all scalars, the general repulsion dependence, local rotations, disk hypotheses, the matching one-charge upper bound and the gapped path to the ordinary \(D(S_3)\) model. The [braided input](results/r14/ds3.spec.json) again passes the frozen verifier.

**Physical scope.** On \(^{171}\mathrm{Yb}^+\), use the ground hyperfine singlet and triplet. Detuning, dispersive density forces, two phase quadratures on the position bonds and a single real force quadrature on all weak contacts replace Rydberg dressing at the spin-Hamiltonian level. Color resolution, simultaneously programmable forces and compensation of residual terms remain assumptions. The implementation uses several explicit anisotropies. The nearest open steps are an analog force derivation with a tolerable error budget, a substantially larger weak interval, and an encoding outside the native obstruction. There is no L2 claim.

[Cell and contact diagram](results/r15/geometry.png) · [Replay](scripts/r15_replay.sh) · [Audit](results/r15/audit.txt). The sequential replay used less than 120 MB per job and under four seconds per scientific check. The archived searches used under 26 seconds per batch. The last part of §6 treats static neighboring-cell errors at a small fixed fraction of the charge scale.

## Round 14 · C225, a static six-atom S₃ double

[Hamiltonian and gap proof](FLAGSHIP_PHYS4.md) · [Cell](results/r14/cell.svg) · [Fourth order](results/r14/words.txt) · [Independent calculation](results/r14/independent.txt) · [Braided input](results/r14/ds3.spec.json) · [Frozen result](results/r14/ds3.txt) · [Prior art](NOVELTY.md#round-14--local-s₃-and-static-exchange)

**R1 at microscopic K=4, prime integral L1.** The target reached is ordinary \(D(S_3)\) in a time-independent anisotropic exchange magnet. On a square torus put three four-level atoms on each positive link. Each has three colors and an internal vacancy. The penalty \(Q\) counts vacancies and equal nonzero color pairs within each triple. The six ground words per link are permutations \(g\) from positions to colors. Change the frame at a vertex by permuting positions on outgoing triples and relabeling colors on incoming triples. These transformations commute across vertices, give the full non-Abelian group at each vertex and preserve the microscopic Hamiltonian.

Write \(d^c=|0\rangle\langle c|\), \(A_{e i}=\sum_c d^c_{e i}\), \(B_{e i}=\sum_k d^i_{e k}\). At each vertex denote outgoing links by \(x,y\), incoming by \(X,Y\). Products below sum over the common index \(i\). Use
\[
 H=DQ-t\sum_v\left[A_x^\dagger A_y+
 \rho\big(B_X^\dagger B_Y + A_x B_Y + A_y B_X\big)+\mathrm{h.c.}\right].
\]
On Rydberg-dressed atoms the detuning and equal-color blockade give the first term. Resonant pair-state dressing supplies flip-flop and double-flip channels, respectively embedded \(XX+YY\) and \(XX-YY\). The four-level addressing, coherent bright directions and simultaneous graph are implementation assumptions. There are three strengths and six physical sites. SU(4) generator exchange is anisotropic. A common-frame SU(4)-invariant swap and ring Hamiltonian remains open.

For \(\lambda=t/D\) and \(\delta=\lambda^4\rho^3/2\), the first nonscalar effective Hamiltonian divided by \(D\delta\) is
\[
 M-\rho\left(\frac73\sum_e X_e+\frac12\sum_m Y_m\right),\qquad
 M=\sum_p(3-\#\mathrm{Fix}(\mathrm{hol}_p)).
\]
Here \(X_e\) sums transpositions on one link and \(Y_m\) sums simultaneous transpositions on both links of a mixed corner. The four-link return identifies the missing color at the missing position. The position-hop backtracks are scalar. A color-hop backtrack gives a single transposition. Repeating a mixed pair process four times gives the adjacent simultaneous action. Each partial move breaks two faces at cost four. On a flat field complementary pairs give \(-\rho^2\sum_{v,s}G_v(s)/8\) up to scalars, with \(s\) running over transpositions. The second expansion establishes a phase of the fourth-order coefficient at fixed small \(\rho\).

For sufficiently small fixed \(\rho>0\), then sufficiently small fixed \(\lambda>0\), the eight-state band on sufficiently large tori is superpolynomially narrow with \(E_9-E_8>D\lambda^4\rho^5/16\). The comparison uses the full 64-dimensional link, integer local rotations at \(Q,M\), disk consistency, relative form bounds and local spectral flow as detailed in [§5](FLAGSHIP_PHYS4.md#5-stability-on-the-full-tensor-product). It connects to Kitaev's original untwisted double. The eight labels have dimensions \(1,1,2,3,3,2,2,2\), squared total 36. The frozen verifier proved all N/F/R equations. The order and the general perturbative goal have precedents. The unresolved engineering step is implementing the selective exchanges with errors small enough at fixed ratios. There is no moderate-ratio guarantee.

The [repulsion interval](FLAGSHIP_PHYS4.md#independent-repulsion-strength) allows an independent fourth strength \(U\) for equal-color pairs, \(D/2\le U\le2D\). Only scalars and the one-link coefficient change. [C226](FLAGSHIP_PHYS4.md#1-the-chiral-test-first) explains a limitation of the encoding. Adding global SU(4) invariance to its exact local action would factor all two- and three-site terms into disconnected blocks.

The chiral target is separate. The tested two-contact links fail or three full sheets raise the triple-link count to nine. [§7](FLAGSHIP_PHYS4.md#7-separate-rank-49-verification) combines frozen checks on the C113 construction inputs with a rerun on every braided coordinate by the independent module reader. A direct frozen rank-49 JSON load exceeds the memory cap.

## Round 13 · Atomic exchange and dynamical sheet permutations

[Hamiltonian and proof](FLAGSHIP_PHYS3.md) · [Cell](results/r13/cell.svg) · [Contact file](results/r13/contacts.json) · [Independent coefficients](results/r13/independent.txt) · [Prior art](NOVELTY.md#round-13--native-exchange-as-a-local-symmetry)

**C203 and C209.** The result is **R1, K=4, prime L1 in programmed exchange**. Ordinary gauging of the interchange of two same-handed Ising layers gives rank 15, global dimension 64 and \(c_-=1\). The reference and charged-sector comparison are based on [A265](../A/FLAGSHIP_PHYS3.md). The new implementation replaces the fast face constraint by an electric interaction on two atoms. There are 38 physical pair supports per cell.

### Choice of atomic Hamiltonian

Use one \(^{87}\mathrm{Sr}\) atom with four nuclear levels per site of an eight-site square cell. Two atoms carry the matter sheets, each positive edge uses two atoms \(a,b\) for a switch with an interatomic swap, and two further atoms distinguish the two directions of virtual electric excitation. A full exchange \(P_{ab}\) is native. In the same link pair one end acts by \(P_{ab}\), the other by \(T_aP_{ab}T_a\), \(T=\operatorname{diag}(1,1,-1,-1)\). The product of the four appropriate end exchanges and the matter swap \(S_v\) is the exact commuting gauge generator \(G_v\).

Use the 48 pair rows of [§§1–2, (3)–(4)](FLAGSHIP_PHYS3.md#2-hamiltonian-and-physical-couplings). The recommended setting is
\[
 H_{209}=D H_f+t\sum_e V_e+4t\sum_v V_v+(1+\alpha)\frac{t^2}{D} W.
\]
In \(H_f\) a full swap and color densities select \(00,(01-10)/\sqrt2\) on a link. Two polarized drive atoms have a mixing \( -X^{12}\otimes X^{12}\). \(V_e\) couples the differences of the two sheet ports to distinct transition axes on the link pair. \(V_v\) couples the link color densities to one of four drive transitions. W adds the even sheet channel, rung compensation and quartet polarization through a contact with a drive atom. The [atomic list](results/r13/contacts.json) represents the baseline (4). Set every t/8 row to t/2 and every j/4 row to \((1+\alpha)j/4\), \(j=t^2/D\), leaving the D/4 and t/2 rows unchanged. This gives only three primitive exchange weights. Start with \(\alpha=0\).

These are full swaps in specified relative nuclear frames. SU(4) forces equal generator coefficients in each swap. The assignment of frames, repetitions and inter-bond ratios requires control. A four-sign average realizes a matching of two color bases, with a positive decomposition of every displayed contact. [Exact reader](results/r13/reader.txt). The direct pulse expansion uses 952 exchange applications per cell per product-formula step. This is a substantial control cost. The result concerns the time-independent sum, with no finite-period error guarantee, common-frame SU(4) solution or moderate operating ratio proved.

[C210–C211](FLAGSHIP_PHYS3.md#how-far-does-the-common-frame-obstruction-extend) explain why a direct change to bare site permutations fails for disjoint square-link registers with this product code. Some direction must have at most three sites per link. Its two commuting nonidentity endpoint permutations then coincide, leaving a separate conserved electric operator for every link in that direction under the stated two-body assumptions. Even invariant rings cannot isolate a two-plane on at most four common-frame fundamental quartets. Other encodings remain open.

### Perturbation and identification

With a drive multiplier \(\gamma\) in place of 4, \(1\le\gamma\le4\), a virtual rail excitation costs \(4D\), an individual drive excitation \(6D\). On the good doublets the quadratic coefficient in j units is
\[
 K+\alpha[W]-(4+2\gamma^2/3)L^2,\qquad
 K=\sum_{v,a} Q_{va}-\sum_{e,a}P_{r,va}P_{k,w\,a\oplus(1-Z_e)/2}.
\]
The switch Z has off-diagonal entry \((1-i)/\sqrt2\) in the displayed doublet. Its flip X is the full physical transposition there. At cubic order there is no return. The double-drive inverse has off-diagonal element \(1/(15D)\). Sixteen orders give the quartic term
\[
 -\frac{4\gamma^4}{135}\frac{t^4}{D^3}\sum_v S_vG_v
\]
on that space. The [full local formula](FLAGSHIP_PHYS3.md#3-exact-expansion-on-the-returning-clusters) includes all other fourth-degree terms. Each changes at most two switch labels. A nonempty such change produces curvature. Its initially filtered squared probe is diagonal in the switches, giving a form bound independent of the number of negative charges. A single-site swap compresses on equal vacua to the local purity \(\ge1/4\). The full-space bound, nested tests and two spectral flows in §§4–5 use that positive charge energy even in the presence of excited states outside the link doublets.

For sufficiently small fixed \(t/D>0\), sufficiently small \(|\alpha|\) independent of size and this ratio, and sufficiently large \(4\mid L\), the width is superpolynomially small and the gap exceeds \(\gamma^4 t^4/(270D^3)\). The [gain proof](FLAGSHIP_PHYS3.md#c209-a-three-strength-version-and-a-calibration-interval) uses a preliminary switch-preserving flow for the uncharged vacuum space. The identification uses the odd-index Kitaev band and ordinary finite gauging with explicit permutation sewing. The frozen [NFR verification](results/r13/nfr.txt) and [subcategory computation](results/r13/category.txt) check the established target separately. The main proof to review is the fixed-change-set estimate in §5. The practical open step is removing channel-dependent rotations or obtaining useful error margins.

### Three sheets

[C206–C208, (15)–(16)](FLAGSHIP_PHYS3.md#7-three-sheets) have a seven-atom magnet with the literal matter triangle cycle, a matter reflection and commuting left and right S3 actions on a pair per edge. A six-dimensional pin realizes the regular bimodule. The [two-contact test](results/r13/three.txt) misses a necessary standard-to-standard block for permutation transport. This is an exact nonabelian local symmetry with a scoped obstruction. The rank-49 S3 orbifold and a charge gap remain open under the physical filter.

## Round 12 · A chiral product on four-level atoms

[Complete Hamiltonians and proofs](FLAGSHIP_PHYS2.md) · [Geometry](results/r12/geometry.svg) · [Physical cards](CARDS.md#round-12--physical-clusters-and-the-diagonal-perturbation) · [Comparison with prior work](NOVELTY.md#round-12--exchange-between-small-sun-clusters)

**C190–C192 give R1, L1 as a Deligne product.** The phase is two Ising systems of equal chirality, with four dimension-one particles, four of dimension \(\sqrt2\) and one of dimension two. Its rank is nine and its squared total dimension is 16. That dimension-two particle excludes a single sixteenfold theory times a pointed factor. Both ingredients are standard sixteenfold theories. There is no indecomposable L1 or L2 result.

### Microscopic model

Place one four-level atom at each site, for example four selected nuclear states of \(^{87}\mathrm{Sr}\). The levels carry two commuting spin halves \(\mathbf s,\mathbf t\). A cell r has two inequivalent tetrahedra \(A_r,B_r\) with sites numbered 0 to 3. This uses the eight-site exception because four spins are necessary to have two SU(2) singlets in each factor, and the two honeycomb sublattices have different contacts. Both factors share each atom.

For \(\mathbf u=\mathbf s,\mathbf t\), write \(Q_u=\frac12\sum_i(\sum_a\mathbf u_{ia})^2\). In the following expression use exactly the integer masks W and R in [§7, (17)–(18)](FLAGSHIP_PHYS2.md#7-c182-and-c186-the-chiral-model), with \(d_y,d_x,d_z,d_o=0,e,f,-e\). Define
\[
 H[\mathbf u]=JQ_u+g\sum_{r,d,a,b} W^d_{ab}\,\mathbf u_{A_r,a}\cdot\mathbf u_{B_{r+d},b}
   +g\sum_{i\to k}\sum_{l,a<b} R_{l,ab}
        (\mathbf u_{ia}\times\mathbf u_{ib})\cdot\mathbf u_{kl}.
\]
The arrows join \(A_r\) to \(A_{r-f}\) and \(B_r\) to \(B_{r+f}\). The best Hamiltonian is
\[
 H_{190}=H[\mathbf s]+H[\mathbf t]+g\sum_i\mathbf s_{i0}\cdot\mathbf t_{i0}.
\]
Its symmetry includes diagonal SU(2) and interchange of the two factors. Four equal pulses of SU(4) superexchange conjugated by single-atom Pauli operations on one factor isolate exchange in the other, by (34). A difference of two partial-swap conjugations gives the scalar chirality. A selective shift of the on-site singlet implements the last term. Each integer specifies repetitions of a shared pulse. The count \(J,g,2g,3g\) assumes shared amplitudes for all operator types. Separate calibrations counted as separate families would exceed four. This is a programmable spin model with a dense set of finite-range contacts. Bare SU(4) exchange does not produce it, and there is no static Hubbard derivation or bound on control errors.

### Calculation, gap and category

Each block has a four-dimensional low space, one singlet qubit per spin factor. All interblock terms create two triplets. On a repeated contact the quadratic and cubic coefficients are \(-pv^2p/2,pv^3p/4\) in powers of \(\lambda=g/J\) with J factored out. The imaginary-axis coupling in a real Heisenberg return is \(3\det C/16\), with C the three nonuniform Hadamard rows and columns of the contact matrix. The second-order fields telescope or cancel by incidence. The only additional cubic terms are the six orderings of each triangle \((A_r,B_r,A_{r-f})\) or \((B_r,A_r,B_{r+f})\). The vertical contacts form a matching with no triangles. Contacting just site 0 gives scalar returns, whereas all four contacts would split the singlets at second order.

Through degree three the per-cell scalar in units J is \(-417\lambda^2/16-1419\lambda^3/64\). The remaining term is \(J\lambda^3(K_c^s+K_c^t)\), where the superscript indicates the singlet qubits used and
\[
 K_c=-\sum_r\left(\tfrac34Y_{A_r}Y_{B_r}+
      \tfrac9{16}X_{A_r}X_{B_{r+e}}+\tfrac9{16}Z_{A_r}Z_{B_{r+f}}\right)
     +\tfrac94\sum_{(i,j,k)}Y_iX_jZ_k .
\]
The first mixed four-qubit return includes \(-5J\lambda^4 X_{As}X_{Bs}X_{At}X_{Bt}/96\) on one cell. This tests coupling between factors at the next order. The phase mechanism uses K = 3. [Direct spin words](results/r12/triangle.txt) · [independent tensor derivation](results/r12/tensor.txt) · [on-site pulse and fourth-order loop](results/r12/orbital.txt).

On sufficiently large even tori and for sufficiently small fixed positive \(\lambda\) the rank-nine band has superpolynomially small width and a gap at least \(c g^3/J^2\), uniformly in size. The argument uses bounded local dimension and degree, integer on-block cost, analytic local rotations, the fully projected reference gap and a local form estimate. Sections 7–8 prove the flux price by reflection at cuts perpendicular to e, the matter gap and Chern number, and the loss of exactly one of four flat vacua to fermion parity **in each factor**. Section 9 charges defective backgrounds by their flux even when they have zero modes. The key step is bounding every local spin probe on an empty disk by comparison with a flat Gaussian vacuum. Section 10 verifies this bound for joint probes and §5 transports the band by spectral flow, treating the fast block excitations separately. The high power in the leakage estimate is a remainder bound, with no physical coupling generated at that order. No general commuting-projector stability theorem is applied to the chiral system.

Use [Kitaev, §§8–9](https://arxiv.org/abs/cond-mat/0506438) for each gauged band with \(|\nu|=1\) and independent parity, then take the braided product. The [complete N,F,R coordinates](results/r12/pair.json) [pass exact verification](results/r12/pair.txt). These are consistency checks of the known target. The category assignment relies on the gauged-band identification and the gapped path. [Wang](https://arxiv.org/abs/1001.0266) already uses four-spin singlets for Kitaev exchange, and [Hwang](https://arxiv.org/abs/2301.05721) and [Joy–Rosch](https://arxiv.org/abs/2403.14284) treat coupled Kitaev layers. The particular rational contacts and uniform estimates are candidates for further independent review. The most sensitive analytic step is (28) for moving fluxes. The immediate open physical question is a quantitative working interval for \(g/J\) and mask errors. The asymptotic result alone gives no comparable-strength operating point.

The [sensitivity bounds](FLAGSHIP_PHYS2.md#sensitivity-to-programming-errors) allow a common gain between one half and two on the chiralities for sufficiently small fixed \(g/J\). For independent errors in the weak vector contacts a sufficient relative tolerance scales as a small constant times \(g/J\). The proof does not quantify that constant.

### Related conclusions

* **C186–C188** use \(H[\mathbf s]\) alone on spin-half atoms. The three-state chiral phase is R1, L0. **C180–C181** need only the three antiferromagnetic strengths \(J,g,2g\) of (1)–(2) and a different last displacement. Their cubic ratio \(1:1:12\), all-sign walk estimate and local polar rotation give R1 toric-code order. [§§1–5](FLAGSHIP_PHYS2.md).
* **C183–C185** add the antiferromagnetic swap \(J\alpha(P_{ad}-1)\) across each unused C165 diagonal. For fixed \(\alpha<1\) the full gap stays \(\Theta_\alpha(J/(L^2\log L))\). At 1 two momentum lines give \(2L-1\) one-flip zero states per color, with first positive energy in this sector \(\Theta(J/L^4)\). Independent columns supply exponentially many exact vacua in L. There is no gapped liquid through this threshold. The full endpoint exponent and the phase above it are open. [§6](FLAGSHIP_PHYS2.md) · [symbolic checks](results/r12/diagonal.txt).

## Round 11 · Physical magnets with fundamental SU(N) spins

[Hamiltonians, platform and proofs](FLAGSHIP_PHYS.md) · [Independent spin checks](results/r11/c165_local.txt) · [Rational gap checks](results/r11/c165_strip.txt) · [Literature](NOVELTY.md#round-11--physical-sun-exchange-and-multipolar-magnets)

**Outcome.** No R0/R1 L1+ phase in this round. C165 has an exact interacting gapless threshold and a finite-size gap theorem. C164 and C169 exclude purely topological frustration-free ground spaces under explicit microscopic hypotheses. No new N/F/R data are asserted.

### C165–C167 · Four-site square cell

On the even square torus place one \(N=2,3,4\) level spin per site. Each square is cut along the diagonal joining its two odd-parity sites. In each triangle put the even site first, then the odd-x site, then the odd-y site. With \(C=P_{ab}P_{bc}\) use
\[
 H=J\sum_{(a,b,c)}[2-P_{ab}-P_{ac}+ig(C-C^{-1})],\qquad J>0 .
\]
The exchange strength on a square edge is \(-2J\) and the ring amplitude is \(igJ\). At \(g=1\) one term is \(2J\,U(1-P_{ab})U^\dagger\), \(U=\exp(i\pi P_{bc}/4)\). This provides a three-pulse implementation of a local evolution on a programmable exchange array, for example trapped-ion qudits. The critical interaction ratio is rational and requires calibration. Ordinary Hubbard superexchange does not supply the critical signs and magnitudes, as the [third-order check](results/r11/c165_origin.txt) illustrates. The exact spin model itself uses no perturbation theory.

For \(n=L^2\) sites and \(|g|<1\) the vacuum is the symmetric multiplet and \(\Delta\asymp J\min(1-|g|,1/n)\). In particular \(\Delta/J=12-4\sqrt{1+8g^2}\) for \(0<1-|g|\le 2^{-18}/n\). At \(|g|=1\) one copy of the \((n-1,1)\) spin multiplet joins the vacuum. Two adjacent triangles force symmetry within each position class. The first positive one-flip energy scales as \(J/n\) while the **full gap is \(\Theta(J/(n\log L))\)**. A pair of nonuniform waves can avoid collisions with a logarithmic relative-coordinate profile. The matching lower bound uses the interchange-process gap and conditional transport of one exchange difference after applying another.

For all sufficiently large even L, the critical first positive level is one \((n-2,2)\) spin multiplet. Every eigenstate of positive energy \(O(\Delta_L)\) has bounded \(r=n-\lambda_1\) in each contributing representation. In the representation by r marked positions, such a vector in a single Specht module approaches the product of the nonuniform one-flip wave. Contracting all but two positions against that wave retains at most \(2/r\) of the energy up to lower-order errors. This puts the next distinct positive level at least \(3/2-o(1)\) times the gap. [Independent algebra](results/r11/c167_reduction.txt). For fixed \(|g|>1\) a product trial state has strictly lower energy density than the polarized state. The leading critical gap coefficient and the phase beyond the instability are open. There is no all-energy solution or anyon theory assigned to this magnet.

### C164, C168 and C169 · Which local minima can coexist?

On a triangular lattice with one fundamental per cell, directional swaps and a uniform oriented complex ring, triangle frustration-freeness holds exactly when the symmetric triple is a local minimum, including ties. Two modular calculations [over 1,000,003](results/r11/order.txt) and [over 1,009](results/r11/c164_independent.txt) prove a 19-site disk obstruction for \(N\le4\). At four colors, removing one corner leaves exactly 16 states. On a closed triangular torus with isotropic exchange, exclusion of even one cyclic mixed channel at a symmetric minimum leaves just the symmetric multiplet. [Fan check](results/r11/c168_fan.txt).

On kagome the same criterion holds for the three-site-cell family with a nonzero imaginary ring term. If S is excluded, enlarge each allowed space to the alternating sector plus a nonreal mixed line. On a path of r corner-sharing triangles this space is isomorphic to \(\bigwedge^{r+1}\mathbb C^N\otimes(\mathbb C^N)^{\otimes r}\), hence impossible at \(r=N\). [Intertwiner and direct path tests](results/r11/c169_wedge.txt). Section 3 treats the distinct case of edge-sharing triangles ordered by three site classes. The polarized state in every compatible family gives a local order parameter. The hypotheses do not cover general frustrated Hamiltonians, all possible six-site cells, or real mixed-only kagome parents.

REF4's correction is marked in [C138 §3](FLAGSHIP_C13x.md#3-why-there-are-independent-interacting-faces). Each corner cost in the cross-face commutation proof is the sum over the eight selections in (4). The Hamiltonian and estimates are unchanged.

## Round 10 · C138, an equal-strength singlet magnet

[Complete specification and proof](FLAGSHIP_C13x.md) · [Spin contacts](results/r10/c138_terms.json) · [Independent spin check](results/r10/c138_read.txt) · [Independent gap check](results/r10/c138_bound_read.txt)

**Exact result.** C138 realizes **doubled Fibonacci** with four torus ground states and full spin gap \(\ge451J/10000\). This is R0 for the ground sector, gap bound and category, L2. It is an interacting model with independent finite Temperley–Lieb problems in the clean sector. The static binary flags specify bad neighborhoods. In any fixed energy window the total number of bad neighborhoods is bounded independently of volume. I have no efficient spectral solution of dense faulty sectors. The static-Majorana theorem is unaffected.

Each honeycomb edge has a qutrit and ququart at each end and a central qutrit, 15 spins per two-vertex cell. A single occupied end slot stores one of \(010,110\) or \(011,101,111\) from vertex toward center. The last bit selects the slot. The triples \(a,b,g\) and \(a',b',k\) extend to a height path \(a,b,g,h,k,b',a'\) with no consecutive zeros. The shared qutrit is 0 for \(h=0,g=k=1\), otherwise \(1+(g\ {\rm XOR}\ k)\) for \(h=1\). Either end and this qutrit suffice to reconstruct the two other central labels. With \(N_{vi}\) the squared deviation from one occupied slot, \(A_v\) the failed branching counts and \(D_e\) the failed central checks, the Hamiltonian is
\[
 H/J=3\Big(\sum_{vi}N_{vi}+\sum_v A_v+\sum_e D_e\Big)
   +\sum_{e,\ell=1,\ldots,4}B_{e,\ell}+\sum_{v,i=0,1,2}B_{v,i}.
\]
The six steps of a path carry alternating formal \(\tau\)'s on opposite sides. The B terms favor the singlet of consecutive marks along a face, using the **real** matrices of [§2](FLAGSHIP_C13x.md#2-exchange-matrices). Two same-side intervals on each edge and one at each vertex give 18 intervals per face. Each edge-end exchange acts on the two slots and center. A corner selects one occupied slot per arm, including its spectator. Invalid selected blocks have zero action. This is a sum of positive two- and three-site contacts, with no clock or perturbative hierarchy. A possible platform is a programmable ion or superconducting qudit array.

Around one hole the alternate cap overlap is \(d^{-9}X\) with \(d=\varphi,\ X^2=I+X\). The [physical contraction](results/r10/c138_hole.txt) checks all 729 spectator resolutions. Positive integer word comparisons isolate the filled-hole minimum at \(J(18-\kappa)\), where \(137879071/10^7\le\kappa\le137879091/10^7\). The exact energy at F faces is \(JF(18-\kappa)\). Missing-interval bounds exclude faults. Local rotations carry the simultaneous minima to the Levin–Wen vacuum. This identifies the full category \(Z(\mathrm{Fib})=\mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}\), with global dimension \(5d^2\) and zero chiral central charge. The [rank-four N/F/R](results/r10/c138_double.json) returned [PROVED](results/r10/c138_nfr.txt). There is no chiral Fibonacci conclusion.

**Status of P and stability.** The other face energies force each single allowed exchange up to an affine change, by [three local commutant tests](results/r10/c138_symmetry.txt). The conserved symmetry is specified in fusion coordinates. Its implementation in a native material is the smallest open physical step. The model satisfies the site and support bounds with one scale, under access to these three-spin channel projectors. [§8](FLAGSHIP_C13x.md#8-c152--stability) proves a uniform local gap after grouping in faces and checks Michalakis–Zwolak for sufficiently small general errors. Its error radius is implicit. A separate explicit box of independent strength variations by \(1/1000\) retains the exact fourfold vacuum up to a local circuit and gap \(\ge91J/10000\). No uncontrolled approximation enters the specified Hamiltonian.

**Prior art and limits.** [Round 10 screen](NOVELTY.md#round-10--solvable-mechanisms-beyond-static-majoranas) credits B58 for the nonperturbative annular strategy, B05 for Fibonacci singlets, and established golden-chain, RSOS, fusion-surface and string-net constructions. The candidate contribution is the shared-center implementation, exact gap and symmetry calculations together. [C143](CARDS.md#c143--alive--detect-the-obstruction-from-genus-growth) gives a restricted genus-count obstruction for disguise solutions. [C149–150](H5_R10.md) exclude bounded-degree scalar moment certificates for C136 even with sector dimensions, integer weights and the complete low spectrum through \(m+L/8\) supplied. H5 remains open to other methods.

## Round 9 · Chiral L2 under one spectral estimate

### C125 and C136

[FLAGSHIP_C12x.md](FLAGSHIP_C12x.md) gives the derivation and the physical conventions. Use a honeycomb with two qutrits per primitive cell, \(XZ=\omega ZX,\ \omega=e^{2\pi i/3}\). The isotropic [Eck–Fendley Eq. (29)](https://arxiv.org/abs/2408.04006) has bond terms \(-J(B+B^\dagger)\) with \(B=X\otimes X,\ Z\otimes Z,\ \omega ZX\otimes ZX\) on the three colors. Write \(h_a\) for the sum in J units incident on A site a. A candidate variant C136 is
\[
 H_{\rm cub}/J=\sum_{a\in A}\left(1+h_a^3/9\right)
               =\sum_{a\in A}\left(h_a+\frac{1+L_a+L_a^\dagger}{3}\right),
 \qquad L_a=X\otimes Z\otimes(\omega^2 ZX)^\dagger
\]
on its three B neighbors in color order. The identity is exact at bare coupling J. No Schrieffer–Wolff expansion is used. A multilevel superconducting circuit or ion array needs pair energies in selectable Weyl bases, with a further conditional three-qutrit energy for C136. Its normalized spectral moments differ from those of C125. Triangular clock interactions themselves have precedents.

The [H5 experiment](FLAGSHIP_C12x.md) joins two tori by switching \(L/2\) successive bonds across a dual path. For either magnet separately, \(K=H/J+V\) factors as \(I_9\otimes K_{\rm res}\) for any probe on one fixed disk. With \(B=\exp[-L(K_{\rm res}-\min K)]\), the open step is exponential smallness of \(|{\rm Tr} B-5|+{\rm Tr}(B-B^2)\), uniformly in all such probes of sufficiently small norm. The flagship gives all quantifiers and the equivalent rational condition P5. This would force a full-space rank-45 band of width at most \(4JC_Re^{-\eta L}/L\), gap from the top at least \(J\eta/2\), local indistinguishability and exact +1 face values. There is no implication from H5 for one magnet to H5 for the other.

**R2 proposal, L2 in the modular-liquid framework.** The three-arm exchange yields \(\omega\), forcing the nondegenerate pointed order-three factor. Genus-two dimension five for its complement implies Fibonacci even with arbitrary fixed intrinsic simple punctures. [Both](results/r9/c125_plus.txt) [braided products](results/r9/c125_minus.txt) passed the complete frozen verifier. The dimension \(3(1+\varphi^2)\) is irrational and \(c_-=2\pm14/5\bmod8\). No choice of residual chirality, stability to all extensive perturbations, or reconstruction of a modular functor from H5 alone is inferred. The seven-site Gram calculation rules out saturating isolated star bounds. Rational attained shifts for all probes and bounded-weight positive heat majorants also fail. No general obstruction to finite-size criteria is known here. The [prior-art review](NOVELTY.md) limits the proposed novelty to the refined diagnostic and the precise combination of interactions.

### C132–C135 · C98 and C113 after REF3

[TORUS_R9.md](TORUS_R9.md) derives area-subtracted band transport for the original models in [FLAGSHIP_C9x.md](FLAGSHIP_C9x.md) and [FLAGSHIP_C11x.md](FLAGSHIP_C11x.md). Both require unit occupation of ports **and clocks**. Signed empty-pair isometries, a gapped homotopy and a momentum-sum calculation give torus S and framed T directly in the thermodynamic limit. [All entries agree](results/r9/c134_torus.txt) with the earlier candidates. An independent [signed-pair check](results/r9/c134_independent.txt) tests the projective spectral ambiguity. In the usual localized ribbon, geometric transport and bulk-edge framework, a one-sheet comparison boundary fixes the anomaly, electric lifting exhausts the neutral category, and extension theory selects the earlier braided coordinates. This avoids assuming the particular Ising seed amplitudes and their topological sewing on covers. It does not prove the general physical dictionary or give an unconditional microscopic reconstruction of all puncture braids. The original spectral results and their size thresholds are unchanged.

## Round 8 · C113, a dynamical nonabelian frame on chiral Kitaev sheets

**Best model.** [FLAGSHIP_C11x.md](FLAGSHIP_C11x.md) gives the full Hamiltonian and proof. Each primitive cell has two fixed-chirality triangle ends with three four-state sheet sites each, four ports of ten small registers each, two six-label links stored in two ququarts each and nine clock ququarts. Total 35 ququarts and 24 qutrits. Consider addressable superconducting circuits or trapped-ion qudits with conditional tunneling and exchange. Three-site interactions and cell size are real implementation costs. All interactions are intra-cell or between neighbors. The model is translation invariant and exact at finite coupling.

Let $A_{v,a,j}$ measure corner a of the even sign triple at triangle v on sheet j. $C_{v,a,j}$ flips successive corners with phase $i w_{a+1}$. X flips and Z measures a port word bit. A long edge e takes the right bit j to left $g(j)$ for $g\in S_3$. $D_{it}$ and $D_{e,g}$ select clock and link levels. In J units the Hamiltonian is
$$
 -\sum C-\sum X-\sum_{e,g,j}D_{e,g}Z_{l,g(j)}Z_{r,j}
 -\sum_{it}D_{it}D^{\rm mat}_{it}
 +\sum_M(M^\dagger M+MM^\dagger-M-M^\dagger)
 +26\left[\sum_h(n_h-1)^2+\sum_{ip}(a_p-D_{i,m_p})^2\right].
$$
At the root $D^{\rm mat}$ is the sum of the three direct corner-0 products and twelve corner-to-port products. Relabel these products by the preceding moves in [the clock program](results/r8/c113_cell.json). A clock implements a three-cycle and a reflection on separate rings joined by a bridge. Each rotation changes two local charge labels on a clock hop. Each reflection of a port and link uses an intermediate stage carried by the port, with activation count $a_p$ tied to the clock at $m_p$. Thus even the reflection transfers between link registers on at most three sites. The squares expand into one- and two-body blockade terms. The literal register definitions, coefficients, exchanges and actions outside the legal sector are in §1 of the flagship.

**Solution.** No perturbative order or effective-amplitude approximation occurs. Pullback along a spanning tree of the clock leaves three free-fermion sheets over a permutation connection with the two closing hops implementing noncommuting group elements. Opposite link ends commute by left and right multiplication. Project to simultaneous conjugacy orbits of based holonomies, stabilizer orbits of binary spin cycles, and irreducible frame and clock sectors. Induction from the tuple centralizer gives multiplicities. The exact solution covers the entire matched block with one excitation per port, clock and link on every connection. A variational repair excludes all remaining sectors below $E_1+J$.

The signed transport comparison of C98 works on arbitrary signed permutations by isolating one orthogonal shift. The independent [local test](results/r8/c113_local_reader.txt) verifies the clock inequality and projection, and [spectral test](results/r8/c113_bounds.txt) the determinant bounds. On periods $(L,L),(L,-L)$ for every $L\ge12$ the first **49** states have width $\le16JL4^{1-L}$ and a **full-space gap $>J/240$** above their top. The three commuting-pair types contribute $10,27,12$ after parity and deck projection. Gauge frames fluctuate within static curvature orbits.

**Category.** With Kitaev's index-one layer input and ordinary permutation-cover sewing including junctions, the order is the prime $S_3$ orbifold of the Ising cube, L1, $c_-=3/2$, dimension 2304. An exact diagonal-boson condensation in index-three Ising times a twisted binary octahedral double supplies [all N and R](results/r8/c113_modules.json) and [all F with independent readers](FLAGSHIP_C11x.md#7-exact-n-f-and-r-files-and-checks). Inverse gauging recovers the three Ising factors. A self-dual transposition species selects the lift, and the two cyclic flux spectra select the extension. A [direct cover calculation](results/r8/c113_bantay.txt) also recovers all fusion coefficients and modular data. The [subcategory test](results/r8/c113_prime.txt) rules out a proper modular factor. Exactly 840 ordered triples attain the maximum two. R0 in the stated block and conditional R0 for the topological interpretation. The outstanding stronger step is a direct derivation of the microscopic ribbon theory, including completeness and sewing. No all-energy solution of illegal occupations, generic perturbation stability or strictly two-body realization is claimed.

**Novelty.** [Round 8 comparison](NOVELTY.md) covers every survivor. The abstract orbifold is known. The local nonabelian port and clock construction, projected physical solution and the proved gap in this combination are the narrower candidate for review. The reflection technique and scalar constants are inherited from C98.

### C124 · One open estimate for chiral L2

The secondary proposal is the known isotropic Eck–Fendley $N=3,r=1$ qutrit fusion-surface honeycomb, Eq. (29). With $XZ=\omega ZX$ use $-J$ times $X\otimes X$, $Z\otimes Z$ and $\omega ZX\otimes ZX$ on the three colors plus their adjoints. This two-qutrit cell has pair terms and a single energy scale. A qutrit circuit could select the three Weyl bases. [PERMUTATIONS.md](PERMUTATIONS.md) gives the genus-two construction, [exact string tests](results/r8/c124_local.txt), and the one open inequality H5. Two Weyl pairs factor off nine states for every fixed-disk probe. Exponentially accurate concentration of the specified ground-referenced heat trace at five with small trace of $B-B^2$ would imply exactly 45 low states, local indistinguishability and a uniform gap. In the vacuum UMTC framework the anomalous pointed factor contributes nine. The residual genus-two count $4+m^2=5$ forces $m=1$, hence Fibonacci up to reversal. The global dimension is $3(1+\varphi^2)$ and all signs give a chiral central charge modulo eight. **R2 target only** in that framework. H5 is unproved. This is a diagnostic on a known interacting Hamiltonian, with no inference from an uncontrolled wire flow or numerical data.

## Round 7 · C98, a prime chiral model with complete braided data

**The result.** [FLAGSHIP_C9x.md](FLAGSHIP_C9x.md) specifies every term, support and coefficient, with the [microscopic table](results/r7/c98_cell.json). Three cyclically gauged positive Ising sheets form one prime category, of rank 35, dimension 576 and $c_-=3/2$. The 264 ordered repeated fusion triples include $N_{VV}^V=2$ for a dimension-three electric triplet. The [braid on this multiplicity space](results/r7/c98_ribbon.txt) exchanges the two independent maps. This also closes the missing F and R of **C83**, whose original period and gap bounds were much weaker.

### Hamiltonian and mechanism

Use two fixed-chirality triangles A and B on the same frame. Each has three four-state sheet spins with sign addresses $w_0w_1w_2=1$, diagonal signals $A_a=w_a$ and one-site turns $C_a=X_aY_{a+1}$ restricted to that subspace. The ordered triangle product is $-i$. Color 0 is a direct exchange. Each other link has a trit g transporting right index j to left index $j+g$, with one port at either end. Three registers per port hold one excitation at one of eight sign triples. A bit flip is an address hop, so the transverse field needs at most two sites. Four registers for a twelve-position clock bring the primitive cell to 18 ququarts and six qutrits, down from 33 sites in C83.

In units J, reference matter at clock zero is
$$
 -\sum C_{v,a,j}-\sum X_{p,j}
 -\sum_{e,j} Z_{l(e),j+g_e}Z_{r(e),j}
 -\sum_{i,j}A_{A_i,0,j}A_{B_i,0,j}
 -\sum_{p=va,j} A_{v,a,j}Z_{p,j}.
$$
The two final sums use the position-dependent conjugations of [§1](FLAGSHIP_C9x.md) and an occupied-level projector. For each clock add $2-K-K^\dagger$, with K performing two successive sheet transpositions on each of A and B, four one-unit link and port transfers in total, and the four bare inter-register hops. Add $20(n-1)^2$ per port and clock. Equations (1)–(2) there specify the literal operator even at bad occupations. The three-site terms are occupied-level controls, exchange sensitive to the antisymmetric multiplet, and tunneling sensitive to the combined cyclic charge. Multilevel circuits or trapped ions with this conditional exchange are candidate platforms. The charge-dependent hopping and cell overhead are the main costs. A blockade by itself would not implement all terms.

### Proof and scope

This is an exact finite-coupling reduction. Undo the clock motion and resolve its cyclic seam. At any connection the bond algebra gives 14 Majorana nodes per lifted cell, one parity per connected component and an outer cyclic projection. Winding costs and a direct-bond reflection show for all integers $L\ge12$ on periods $(L,L),(L,-L)$,
$$
 E_{35}-E_1\le16JL\,4^{1-L},\qquad E_{36}-E_{35}>J/240 .
$$
The special boundary response has a nonzero directional part while transmission through the first strip vanishes quadratically at small frequency. This controls arbitrary curved backgrounds. The [independent spectral proof checks](results/r7/c98_spectral_reader.txt) use exact polynomial identities and interval positivity. A [local replacement argument](results/r7/c98_local_reader.txt) excludes any invalid occupation below $E_1+J$. The gap applies on the whole tensor product. The threshold uses the tilted translations and does not assume even L.

**R0 in the conserved one-excitation block, L1 in the usual Kitaev and permutation gauging framework.** No general exact high-energy solution in multiply occupied sectors is known. The physical inputs are Kitaev's index-one order on the seed and ordinary permutation sewing of the lifted spin contractions. Ground-state parity, holonomy counts and fixed-disk indistinguishability are microscopic checks. A verification of an abstract braided theory does not imply a cone-sector reconstruction theorem. The latter would still require a derivation of the infrared ribbon and sewing framework if one insists on a microscopic-only standard.

### Exact symbols and comparison with prior work

The [presentation](results/r7/c98_modules.json), [F field alphabet](results/r7/c98_f.json) and [F coefficients](results/r7/c98_f.u16) use an index-three Ising factor and a twisted binary tetrahedral double, followed by diagonal boson condensation. The [independent reader](results/r7/c98_reader.txt) tests 3,972 inclusions, 2,036,504 F and 4,500 R entries, including units. Undoing the electric order-three gauging yields a cyclically permuted Ising cube. Cubed spins determine the remaining junction class. The [label correspondence](results/r7/c98_to_c83.json) and §9 distinguish this argument from merely recognizing a modular matrix. Reproduce the checks with `sh scripts/r7_replay.sh`. See [Round 7 novelty review](NOVELTY.md) for the known orbifold and the narrower physical and verification claims. Priority of this precise combination remains open.

### Secondary result and conditional escape

[PERMUTATIONS.md](PERMUTATIONS.md), Round 7, proves a weak-integrality theorem with an explicit electric completeness hypothesis, including the half-integer anomaly bound. C108 uses the known interacting qutrit honeycomb at the equal couplings in (R7.2). The [exact handle algebra](results/r7/c108_handles.txt) motivates one open uniform rank-45 band estimate G45. Under the usual unpunctured modular-functor interpretation this forces an anomalous three-line theory times Fibonacci of one chirality or the other. This is a conditional R2 target. A pinned topological charge at a curvature defect requires checking the surface interpretation. No chiral L2 band estimate has been proved.

## Round 6 · A joint sign and charge projection, and a genuine cyclic Ising cover

[FLAGSHIP_C8x.md](FLAGSHIP_C8x.md) gives the two Hamiltonians, all offset tables, the gap proof, projection, category arguments, reproduction instructions and exclusions. **C84** reaches chiral order with multiplicity and complete braided coordinates checked against the proven factors. **C83** gauges the chiral sheets themselves, with exact modular data and an open problem of constructing the associators and braids. The physical solution and the remaining verification problem are distinct.

### C84 · Spin–orbital triangles on a cyclically gauged Kitaev magnet

On each honeycomb vertex use three central spins in a ququart and a qubit, a triangle of three spin–orbital ququarts and one clock excitation shared among two ququarts and a qutrit. The three arms use the C69 ports and ternary links. The two-vertex unit cell has 37 sites. Set $b=(1,1/4,1/4)$ with colors $Z,X,Y$. The following reference exchanges specify the microscopic Hamiltonian via the [eight local controls](results/r6/c8x_frames.json) of the flagship, §§1–2.
$$
 H_0=-\sum_{v,a,j}\sigma^{\alpha_a}_{v,j}Z_{ve_a,j}
 -\sum_{e,j} b_a Z_{l,j+g_e}Z_{r,j}-\sum_{ve,j}X_{ve,j}
 -\sum_{v,a}X^o_{va}Y^o_{v,a+1}\boldsymbol\tau_{va}\!\cdot\!\boldsymbol\tau_{v,a+1}
 -\sum_{e=(u,v)} Z^o_{ua}Z^o_{va}\boldsymbol\tau_{ua}\!\cdot\!\boldsymbol\tau_{va}.
$$
In each frame replace the first and fourth sums locally by their conjugates under the preceding moves, weighted by the projector onto the current occupied level. Use that sum over levels even at invalid occupation. The moves of one circulation are central cyclic permutation, port 0 and link transfer, orbital Z at 0, transfers at 1 and 2, orbital Z at 1, identity and orbital Z at 2. Add $J(2-K_v-K_v^\dagger)$ at each vertex where K advances the excitation and performs the move. Use J as overall exchange unit and add $24J$ times each port rejection and each squared deviation of clock number from one. All terms touch at most three sites. These conditional exchanges and local occupancy constraints are aimed at multilevel circuits or ion arrays. The cell size, local encoding and interaction engineering are costs.

At each allowed vertex the decoded clock winds the product of the order-three star and the order-two triangle flux. Its zero-energy sector requires both eigenvalues to equal one. Reversing the flux has a different energy cost on a charged and an uncharged vertex. Free Majoranas solve the matter Hamiltonian exactly at fixed signs and permutations. There is one common parity constraint for the three chiral flavors. A determinant reflection on a cut detects each bad face. At the isotropic point the inverse of the flat chiral symbol has Laurent support of radius one. Dropping columns near a wrong triangle costs at most 294 modes at zero face defects, which allows the clock energy to absorb the finite-torus error. No perturbative order enters.

For even $L\ge2^{23}$ with periods $(L,L),(L,-L)$ the rank-168 low band has exponentially small width and full-space gap at least $2^{-54}J$. The phase comparison separates the two projections along a gapped path. Use the C69 decoder and Kitaev's sixteenfold identification for the index-three part. The resulting intrinsic order is
$$
 SO(3)_1\boxtimes D(C_2)\boxtimes D(A_4),\qquad
 \operatorname{FPdim}=2304,\qquad c_-=3/2 .
$$
For spinor s and tetrahedral electric V, $X=sV$ has twist $e^{3\pi i/8}$ and $X^2=(1+p)(1+1'+1''+2V)$ with p the fermion. The multiplicity originates in the double. The [three certified factors and stream check](results/r6/c84_stream.txt) prove coherence in the given product gauge. [N and R](results/r6/c84_nr.json), [F alphabet](results/r6/c84_f.json) and [full F stream](results/r6/c84_f.u8.gz) use the layout specified in §8. No stand-alone package verdict on the rank-168 tree is asserted.

### C83 · Cyclically permuted chiral sheets

Replace the center by three ququarts, one per sheet in a fixed-sign triangle basis $w_0w_1w_2=1$, $w_i=\pm1$. Its three arm observables are the diagonal signs $w_a$. Replace the spin–orbital exchanges by the negative sum of on-site $X_aY_{a+1}$ restricted to this space. Set all $b_a=1$. The clock performs $(12),(01),1,U_0,U_1,1,U_2,1$ where each U turns a port and shifts its link. Use the same conjugation rule for the arms. This uses 33 sites per cell. The solution is a three-sheeted star with five-edge external paths on every ternary connection. A zero-energy Schur reduction leaves the degree-one crossing on each sheet. The uniform triangle sign is kinematic. The same tilted sizes give physical rank 35 and gap at least $2^{-172}J$.

Under the ordinary permutation-cover sewing rule for the Ising phase this is the cyclic gauging of $\mathcal I_+^{\boxtimes3}$ with dimension 576 and $c_-=3/2$. The orbit of $(1,p,p)$ occurs twice in its own square. [Exact N,S,T](results/r6/c83_modular.json) and [independent balancing and subcategory checks](results/r6/c83_independent.txt) show that no proper nontrivial modular factor exists for these data. The open step is constructing and checking complete crossed splitting bases and the resulting gauged F and R. No identification by S,T uniqueness is assumed.

**Scope for both.** R0 on every connection and energy in an invariant block, L1. Invalid clock occupations or simultaneous marks can obstruct the full-spectrum reduction. An unconditional variational estimate excludes all register failures below $E_1+2J$. The exact solution extends to the six additional frozen words per port. The [independent physical reader](results/r6/c8x_independent.txt) and [rational determinant tests](results/r6/c8x_seam.txt) check the local identities. The anyon assignments use Kitaev's physical classification, plus ordinary finite gauging for C83. A first-principles completeness theorem for localized sectors of chiral spin Hamiltonians remains a stronger task. The [literature review](NOVELTY.md) treats the permutation theory, genons, Yao–Lee mechanism, tetrahedral double and hopping principle as established. The possible novelty lies in the particular coupled spin dynamics and proof. Both phases remain weakly integral. I have no stability estimate for generic perturbations.


## Round 5 flagship · C69

[C69, cyclically gauged Kitaev sheets](FLAGSHIP_C69.md) is the multiplicity candidate. It implements the cyclic alternative in C37 with one ternary link per bond and a four-state frame shared across three arms. Each site has dimension at most four. One honeycomb cell contains 16 ququarts, eight qubits and three qutrits. A three-site conditional exchange and a three-site occupation rule would require engineered ion or circuit couplers.

At a trivalent vertex v store three spins and one frame with arm offsets $000,111,011,001$. Each end of a bond has a transverse port. On a port store the majority of three signs on one bit and the signed exception in two four-level slots shared with the empty configuration. Let P select the eight valid states. The physical port Z signals are the majority plus twice the positive mark minus twice the negative one at the selected position. Each X flips a decoded sign inside P and vanishes outside. In the notation of [§§1–2](FLAGSHIP_C69.md) the energy is
$$
 H/J=-\sum_{v,e,j}\sigma^{\alpha_e}_{v,j+s_e(c_v)}Z_{ve,j}
 -\sum_{e,j} b_e Z_{l,j+g_e}Z_{r,j}-\sum_{ve,j}X_{ve,j}
 +\sum_v(2-K_v-K_v^\dagger)+12\sum_{ve}(1-P_{ve}).
$$
The first sum is over incidences. The strengths are $1,\lambda,\lambda$ on z,x,y. The first hop of K rotates the three central spins. Each remaining hop removes one offset and turns its port while shifting the middle link. Their product gives exactly the three-sheet Gauss action on P. Each individual hop intertwines the matter Hamiltonian there. The four-state kinetic energy has charge gap $2-\sqrt3$. This is an exact change of basis with no perturbative order.

Removing a violated port in favor of an X-polarized triple saves at least J per violation after bounding all incident contacts and frame hops. On the legal block at fixed links each original honeycomb edge is a five-edge Majorana path. The parity and physical deck projection apply to arbitrary signed connections. Eliminating the four inner nodes gives a scalar determinant and a rescaled honeycomb at each frequency. A doubled-torus reflection and winding comparison give [Eq. (6)](FLAGSHIP_C69.md) on every even square torus of side $L\ge128$, $0<\lambda\le1/4$. The lowest 56 states have exponentially small width and a gap to the rest of at least $2^{-30}J\lambda^4$.

Along a gapped path, add the conserved sign and permutation curvature test, turn off the weak contacts, then remove the unused outer couplings. The aligned chain doublets decode to three Wen codes with positive frame permutations. A local change of variables gives the untwisted double of $C_2^3\rtimes C_3=C_2\times A_4$. Its dimension is 576. There are 368 ordered multiplicity-two triples, including $V\otimes V=1+1'+1''+2V$ on the electric tetrahedral factor. [Both factor proofs and all product coordinates](FLAGSHIP_C69.md#8-verification-ledger) were checked, with separate package and independent proof scopes. [The integrality theorem](PERMUTATIONS.md) explains why this stays L1.

**Rigor and limits.** The all-connection solution on P, the physical gap and the gapped path are exact. The solution extends to all 14 states with at most one mark per port. It covers the entire spectrum below $E_1+(5-2\sqrt3)J$. The additive rotation is not covariant on simultaneous marks. An all-energy R0 claim for this small-site Hamiltonian remains open. [C81–C82](FLAGSHIP_C69.md#7-c81c82-what-would-an-all-energy-solution-cost) prove that a fully covariant additive port needs a seven-level factor and achieve that bound with a solved all-energy variant outside P. A different way of distributing the controls would be needed to evade this restriction. There is no general three-sheet impossibility theorem, full $S_3$ permutation gauge implementation, chiral claim or native synthesis. [NOVELTY.md](NOVELTY.md) compares the known $D(A_4)$ gauging of Teo–Hughes–Fradkin and the four-stage motions of Ocko–Yoshida. Novelty review should focus on the combined routing, port physics and spectral proof.

The [independent face and reflection checks](results/r5/c69_seams.txt) include both vertex actions and every assignment of the eight ternary spokes. The [rank-56 modular check](results/r5/c69_modular.txt) uses only the expanded N and R to derive the twists and S, test all balancing matrices and verify the modular relations in exact arithmetic. [Machine-readable modular data](results/r5/c69_modular.json).

## Round 4 flagship · C57

[C57 · A chiral star lattice with dynamical sheet exchange](FLAGSHIP_C57.md) gauges two odd-Chern layers. Its [cell](results/r4/c57.svg) has 15 ququarts. There are six corner spin pairs on two triangles, three middle spin pairs on external bonds and six registers holding two link bits apiece. Each swap or parity acts on a pair within one ququart. All terms have support on at most three sites. Section 1 proves minimality within the stated spin-pair, independent-link layout on subdivisions of this graph. Trapped-ion qudits or superconducting circuits would have to supply the correlated three-site operations. There is no microscopic device derivation.

With the incidence and Pauli table of [§1](FLAGSHIP_C57.md#1-terms-and-geometry), use
$$
 H/J=-\sum_b D_b-\sum_{T,r} X_{T,r}
      +\sum_u(1-G_u)+3\sum_v(2-F_v-W_v).
$$
Here $D_b$ transports the two Pauli bonds according to one exchange bit. The internal bonds use X and Y, the split external bonds use Z at both ends. $G_u$ swaps a pair and flips its incident bits. $F_v$ tests exchange flux around a triangle and $W_v$ multiplies the three corner Z parities. The bare penalties enforce two closed lifts of each triangle with the same chirality. The free matter selects the large-face holonomies and orders the neighboring signs. A transverse middle spin makes room for both the transport and the Gauss term. All energies are fixed multiples of J. There is no perturbative order or scale limit.

**Proved spectrum.** Sections 2–5 give the quadratic reduction, physical parity and swap projection for arbitrary exchange connections. Two lengths of boundary walk distinguish all chirality walls across a reflection cut. The integrated determinant bound and a local winding estimate work even if the one-particle matrix of a curved cover has zero modes. For even $L\ge 2^{260}$ on the periodic square array of cells,
$$
 E_{30}-E_1\le 72J L^2(1-1/9216)^{\lfloor L/8\rfloor},\qquad
 E_{31}-E_{30}\ge 2^{-209}J.
$$
These sufficient constants are extremely conservative. Each spontaneous chirality has 15 states, exponentially indistinguishable on a fixed disk. The chirality itself is locally measurable. Sections 6 and 11 extend the proof to the known unsplit Yao–Kivelson sheet and to any fixed positive isotropic triangle strength $t\ne1/\sqrt3$ with the stated penalty. The chiral region is $t>1/\sqrt3$.

**Category and rigor.** In the usual Kitaev framework this is **R0/L1**. The selected theory is the exchange gauging of two Ising layers equivalent to the reflection orbifold of $4\mathbb Z$, or its reverse. It has rank 15, total FP dimension 64, four dimension-$\sqrt8$ objects and chiral central charge $\pm1$ modulo eight. Fusion is multiplicity free. A rotation through $\pi/4$ in an auxiliary signed gauge representation exchanges two physical electric lines. Section 7 extends this operation to open lines. Of the two crossed extensions in §8 only one admits that exchange. Section 10 derives the neutral category and action using the single-sheet result and the standard description of deconfined ribbons and their torus states. An independent derivation of this sector framework from the microscopic chiral spin algebra is open. With the single-sheet result accepted and that last bridge required, the stronger category claim is **R2/L1**. Neither the all-cover spectral theorem nor the category equation checks rely on the bridge.

| Exact test | Reproducible data |
|---|---|
| Braided coherence | [Complete N/F/R](results/r4/c57_nfr.json), [frozen verifier PROVED](results/r4/c57_verify.txt), [independent reader](scripts/c57_independent.py), [independent result](results/r4/c57_independent.txt), [second junction choice](results/r4/c57_variant.txt) |
| Opposite chirality | [Complete mirror N/F/R](results/r4/c57_mirror_nfr.json), [frozen verifier PROVED](results/r4/c57_mirror.txt) |
| Spin and gauge representation | [Cell, projection and Wilson words](results/r4/c57_local.txt), [4,096 link assignments](results/r4/c57_fibers.txt), [open charge conjugation](results/r4/c57_open.txt) |
| [Planar reconstruction](FLAGSHIP_C57.md#planar-reconstruction-without-a-torus-rank-postulate) | [Rooted disk operations and flux generator](results/r4/c57_ribbon.txt). In the localized ribbon framework the rotated single-vortex orbit generates the odd part without assuming the torus rank rule. |
| Flux and wall selection | [Formal paths](results/r4/c57_paths.txt), [seam determinants](results/r4/c57_sew.txt), [band and index](results/r4/c57_gap.txt), [integrated gain and winding](results/r4/c57_bound.txt) |
| Scope and prior work | [Group and packing checks](results/r4/c57_scope.txt), [literature ledger](results/r4/r4_lit_audit.txt), [all cards](CARDS.md) |

[Novelty comparison](NOVELTY.md) identifies Teo–Hu's coupled-wire construction of the same orbifold family, the Yao–Kivelson sheets and the earlier bilayer gauging operations of Bulmash–Barkeshli and Prem–Williamson. The narrower candidate for novelty is the finite spin Hamiltonian together with its projected all-cover solution, wall proof and junction test. Priority remains unestablished. [C65–C67](PERMUTATIONS.md) delimit the integrality theorem with a marked symmetric category of electric charges. Iterated charge-preserving layer gaugings still permit only dimensions $n$ or $n\sqrt2$. Neither L2 nor a physical three-sheet multiplicity model follows.

Reproduce the offline checks with `sh scripts/r4run.sh` from this directory. The script sources the shared environment and runs one timed job at a time. The [log of sequential runs](results/r4/replay.log) includes both full braided calls and repeated checks as the proof developed. The [memory guard](scripts/c57_julia_guard.py) restricts Julia to one thread, uses the installed checkout unchanged and records combined resident samples for the [positive](results/r4/c57_rss.log) and [negative](results/r4/c57_mirror_rss.log) chiralities. The calls took 119.15 and 111.12 seconds respectively, with a larger sampled peak of 1,214,447,616 bytes. The [audit](results/r4/r4_audit.txt) checks child completion separately because Darwin denies the final clock-rate query of the timing utility. The search scripts and caps are documented separately in NOVELTY.md.

---

## Round 3 flagship · C04

[A decorated Kitaev bilayer with dynamical sheet exchange](FLAGSHIP_C04.md) realizes the untwisted double $Z(\mathrm{Vec}_{D_4})$, with $|D_4|=8$, at **R0/L1**. A cell contains three ququarts carrying two spins each and two ququarts carrying four link bits. A transverse spin on each strong bond allows both transported exchange and the Gauss penalties to fit on three sites. This assumes engineered three-site interactions, for example on an ion or superconducting qudit array. A native implementation is open.

In units of the strong exchange, for every fixed $0<\lambda<1/2$ the band on sufficiently large even square tori has 22 states, exponentially small width and
$$
 E_{23}-E_{22}\ \ge\ \min\{\lambda^4/1600,(1-2\lambda)/2\}.
$$
This covers the entire gapped ray with equal positive weak bonds. [Flagship §§3–4 and 8](FLAGSHIP_C04.md) give the size condition and a per-defect lower bound by reflecting the free matter determinant on a twofold cover. Section 8 allows unequal positive bonds throughout $\lambda_x+\lambda_y<1$ with $\lambda^4$ replaced by $(\lambda_x\lambda_y)^2$ and $2\lambda$ by $\lambda_x+\lambda_y$. Separate constants cover both regions $|\lambda_x-\lambda_y|>1$. [The exact checks](results/r3/anisotropic.txt) include the alternate dimer endpoint. The argument allows arbitrary sheet curvature and requires no plaquette energy in the device. At $\lambda=3/8$ the [earlier estimate](COVER.md) is stronger and gives $9\sqrt5\,\lambda^4/800$ for even $L\ge64$. The original C04 calculation is retained below.

[Section 9](FLAGSHIP_C04.md) proves the converse for positive couplings. Throughout $|\lambda_x-\lambda_y|\le1\le\lambda_x+\lambda_y$, the physical spectrum is gapless even after both projections. A positive polynomial localized away from curved squares controls the winding error on every cover without an inverse matter gap. A quartet of soft modes preserves the signed deck character. For any fixed number of distinct excited levels, their cost above the true minimum is $O(J/L)$ on sufficiently large even tori. States with a nontrivial square holonomy stay separated by a positive constant at fixed couplings. [Exact tests](results/r3/gapless.txt).

The [independent reconstruction](scripts/check_c04.py) exports [all local matrices](results/r3/c04_cell.json). A uniformly gapped path and a local change of variables give the untwisted group model. [Full F and R coordinates](results/r3/d4_nfr.json) and [the frozen center verifier](results/r3/d4_verify.txt) specify the braided category. [PERMUTATIONS.md](PERMUTATIONS.md) gives higher-rank doubles with unbounded fusion multiplicity, the obstruction to their literal ququart encoding and a sharper restriction on a single gauging of sixteenfold layers. These extensions do not reach L2. See [NOVELTY.md](NOVELTY.md) for the comparison with earlier gauged bilayers and the limits of the search.

[C50–C51](PERMUTATIONS.md) characterize the abstract closure under arbitrary finite anomaly-free gauging, stacking and local modules of sixteenfold layers. A nondegenerate braided category belongs to this closure exactly when it is weakly group-theoretical and its Witt class belongs to the subgroup generated by the layers. With extraction of nondegenerate braided subcategories, the Witt condition drops out. At most two gaugings suffice at the categorical level. This statement uses Natale's theorem on the core, with no proposed microscopic implementation of arbitrary gaugings.

Run the Round 3 checks from this directory with `sh scripts/r3run.sh > results/r3/replay.log`. The [replay](results/r3/replay.log) ran 13 exact jobs and the ledger sequentially, with a largest recorded resident set of 280,592,384 bytes and a longest elapsed time of 4.09 seconds. The [ledger](results/r3/r3_ledger.txt) checks the 51-card handoff, local links, two exact matches to earlier tests and the per-job resource bounds. The timing files separate successful interpreter completion from Darwin's denied clock-rate query.

---

# C15. Mobile Fibonacci charges on a decorated honeycomb

**Round 2 result.** The fourth-order model realizes doubled Fibonacci at R1/L2 in the periodic gapped-path sense. [C18 and the full quantitative proof](GAP.md) supersede the original §5. The essential physical assumption is access to three-site fusion-channel exchange respecting the specified categorical symmetry. It fixes the ratios of matrix elements on the allowed sector. No laboratory symmetry or device realizing those exchanges is known here. [NOVELTY.md](NOVELTY.md) compares the construction with Eck–Fendley and B05. [The Haagerup investigation](HAAGERUP.md) is a separate test of the inverse condensation. C04 below is an independent R0/L1 construction with swap symmetry.

**Updated gap statement.** Write the ordered energies as $E_1\le E_2\le\ldots$ and take an L by L periodic array. For fixed $J=2/5$, $L\ge10^5$ and $0<\lambda\le10^{-73}$,

$$
 E_4-E_1\le 10^{4465}\lambda^{65} L^{-26},\qquad
 E_5-E_4\ge \tfrac14\gamma\lambda^4,\qquad
 \gamma=\frac{\sqrt5}{\varphi}\frac{421210291040857742}{382722759635785915889}.
$$

[C45 in GAP §7](GAP.md) improves the old $10^{-120}$ threshold by using strong-tree parity at fifth order. The [revised bounds](results/r3/c15_loss.txt) remain impractical because of the spectral-flow localization estimate. The band connects by a uniformly gapped path at fixed λ to a string net with bulk category $Z(\mathrm{Fib})$. The certified exponent for the bandwidth uses a 64th-degree bound on a local rotation. The only nonscalar matrix needed explicitly occurs at fourth order.

## 1. Registers, penalties and couplings

Use a periodic honeycomb with sublattices A,B, incident ports x,y,z in cyclic order on both sublattices, and one midpoint m on each edge e. The hexagon starting at A along z has edge types z,x,y,z,x,y. Large tori are understood throughout. Put **two ququarts at each original vertex and one at each midpoint**, seven four-level sites per primitive cell. The entire tensor product is physical. A candidate platform is a lattice of trapped-ion qudits with local state-dependent interactions. These are engineered four-level matrices. Their form is a charge mass, matching penalties, pair conversion and gauge-covariant hopping. Three-body support counts sites, including when a matrix acts on two levels of structure in one ququart.

Use 0 for the tensor unit, 1 for τ, d=φ=(1+√5)/2. Fusion is 0×a=a, 1×1=0+1. Use unitary real Fibonacci associators with the only nontrivial block

$$
 F^{111}_1=\begin{pmatrix}d^{-1}&d^{-1/2}\\d^{-1/2}&-d^{-1}\end{pmatrix},
 \qquad R_0^{11}=e^{-4\pi i/5},\quad R_1^{11}=e^{3\pi i/5}.
$$

The basis order is 0,1. Other allowed scalar entries are 1. These are the checked N/F/R data in results/fibonacci.spec.json with 1,tau there denoting 0,1 here. The frozen verifier proved the pentagon and both hexagons, with a separate low-memory exact replay via scripts/cards.py. The positive spherical structure has self-dual τ with Frobenius–Schur sign +1. The braiding is nondegenerate since τ has nontrivial self-monodromy.

At each original vertex store the three adjacent half-edge labels and a mobile charge t. A fifth binary index h resolves the fusion multiplicity of the four-leg disk. In an ordered basis (a,b,c,t), h belongs both to a×b and to c×t. This gives five states when t=0 and eight when t=1. Use (a,b,c)=(x,y,z) at A and (z,x,y) at B. The printed order here denotes labels on those ports. A cyclic change to (x,y,z,t) for the hopping matrices below means that h in the **storage table** counts the indicated channel in the stored order. For definiteness choose the identification with the hopping basis by **ordinal index** among the allowed h's (in increasing order at fixed physical port labels and t). This is a choice of encoding, with no extra recoupling gate.

| first site \ second | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 0 | 00000 | 01101 | 00110 | 01011 |
| 1 | 10011 | 11000 | 10111 | 11011 |
| 2 | 10101 | 11101 | 11110 | 11111 |
| 3 | unused | 01111 | unused | unused |

At a midpoint the four states are empty, 01, 10, 11. An occupied midpoint has charge s=1 and remembers the A and B half-labels, which must fuse to 1. An empty midpoint has s=0 and requires equal half-labels. Call a configuration **consistent** if every vertex is used and every edge satisfies these rules. Write Π for its diagonal projector. The sector includes arbitrary allowed charges. The zero-charge part is the usual trivalent string-net space.

Here is a three-site diagonal implementation. Use an A witness on x,y edges and a B witness on z edges. For a witness on the first stored port read the first site as (0,1,1,∗), for the second port read the second as (0,1,∗,∗). On every used codeword this gives the correct label or ∗. At t=0 it always gives the correct label. Let f(w,b) be 1 for an actual disagreement and zero for agreement or ∗. Write a,b for the actual labels at the witness and opposite vertex respectively, w for the witness readout, and i,j for the midpoint record in that order. Use dummy actual labels zero at unused vertices. Set

$$
 C_e=f(w,b)+s\big[-f(w,j)+[a\ne i]+[b\ne j]\big].
$$

Only the first term needs both endpoints, one witness site and two opposite sites. Each remaining term uses the midpoint and at most one vertex pair. The bracket convention is an indicator. Each Cₑ is nonnegative since |f(w,b)−f(w,j)|≤[b≠j]. It vanishes on consistent configurations, and in the used uncharged sector it is the exact mismatch count. This construction avoids a four-site equality test. Put n=t on used vertices, n=1 on unused ones, n=s at midpoints, N=Σn, and let U count unused vertices. The mass is the unit of energy.

A half-edge between v and m is called an incidence. On each incidence use one of two Hermitian charge operators specified in §2. P creates a normalized pair 00→11 and includes the inverse, acting as zero on 01,10. T moves a single particle 01↔10 and vanishes otherwise. These binary pairs refer to (t,s). The Hamiltonian is

$$
 H=N+U+\sum_e C_e
 -J\left(\sum_{B,x,y,z} T+\sum_{A,x} T\right)
 -\lambda\left(\sum_{A,y} T+\sum_{A,z} P\right),\qquad J=2/5.
$$

The first sum runs over all B incidences. Take λ positive and sufficiently small independently of volume. Each off-diagonal term acts on the two ququarts at v and the one at m. The local imbalance between pair sources and hops is deliberate. Discarding the weak incidences leaves disjoint five-node trees, each containing one B, its three midpoints X,Y,Z and the A attached at X. Weak incidences connect those trees as a square lattice. No auxiliary time register, large hierarchy of penalty scales or many-body plaquette term occurs in H.

![Strong tree with four hopping segments and a winding process using two pair conversions and two weak hops](results/ribbon_geometry.svg)

## 2. Local matrices and the symmetry assumption

An active edge provides its two half-labels. At an empty edge, infer the remote label c from the local one. The move keeps this inferred c and the other two ports of v fixed. On creating an active edge write its ordered pair of half-labels. On returning to empty require the new local half-label to equal c. If already active, require the input local label to agree with its record. Use zero on unused vertex states. The matrix prescription is local and Hermitian on the full tensor product. Actual mismatches need not be observed to implement it.

Here are two equivalent descriptions of the coefficients. The disk description is useful for composing operators. The index procedure in scripts/transition.py defines them without pictures.

* Regard a vertex as a four-leg normalized fusion tree (x,y,z,t) with the first pair fused to h. The midpoint is the three-leg tree (A,B,s). Pull the mobile ends to the top of the common incidence. At v pass t by positive braids **leftward** over ports z down to and including the selected port i, then cyclically rotate to (other,other,t,i). At m move s immediately after the selected side by passing over B if the selected side is A. Rotate to (selected,s,remote). All cyclic rotations use the positive pivotal convention. This places t,s together on the same side of the joined disk.
* More explicitly, on a four-tuple a,b,c,d with channel h, an adjacent exchange in positions 1,2 or 3,4 uses the relevant R in channel h. The middle exchange has matrix from h to k equal to Σᵤ F^{abc}_d[h,u] R^{bc}_u F^{acb}_d[k,u]. Odd cyclic rotations change the pair channel by F, even rotations preserve it. Forbidden indices give zero. The one-dimensional midpoint exchange is R in the channel of the remaining side. Write r for the fused pair of spectator ports in the new basis and l for the common label at the v end. The local tree is now ((r t)ₗ s)→c.
* For T preserve r and c and exchange t,s. The common label is forced for either choice. The matrix element in this frame is one. For P on input 00 require r=c. The amplitude to output 11 with intermediate l is F^{r11}_c[l,0], the vacuum column. Use the adjoint for 11→00. Undo the output basis changes. This is the normalized cup d^(-1/2) coev and its adjoint. In particular a hop is an isometry in both directions on its allowed subspace. The explicit script checks every block.

The ready-to-use three-site entries are in results/physical.json, as output and input triples followed by eight integer coefficients in the specified field basis. Multiply by −J or −λ. scripts/physical.py checks Hermiticity, every consistency flag on all transitions and 3,072 local penalty cases. The diagonal part is given in §1. The occupancy of the affected nodes changes on each off-diagonal transition. Distinct incidences have distinct occupation changes, so commuting a tail-preserving symmetry through their sum tests these terms separately.

**Why these irrational numbers can be symmetry-forced.** In the consistent sector draw the fusion graph in a thickened plane with all mobile tails on the upper side. The symmetry consists of inserting closed τ ribbons along plaquette boundaries on the **lower** side, with the usual recoupling of labels, preserving tail occupations. Also allow the corresponding noncontractible ribbons. One can extend each operator by zero off Π since Π is conserved. This gives an exact, sector-supported categorical symmetry of the tensor-product Hamiltonian. It is not an on-site representation of ordinary SU(2). Insertion from below commutes with each of the indicated upper-side moves by isotopy, or by associativity and naturality of braiding. Diagonal penalties vanish on Π and occupations are unchanged by the symmetry. The loop relation is W²=I+W on Π.

For clarity, the selection rule uses locality as well as symmetry. Fix a toggle type on a specified incidence and keep its three exterior labels fixed. The local spaces in the joined disk are the spaces of fusion of the three exterior lines to the ordered tail pair. Commuting with the lower plaquette through any two neighboring exterior legs intertwines the lower arc between them, separately for each choice of final labels. To isolate that equation take exterior matrix elements on the rest of the plaquette. There are nonzero ones for every admissible such change. In particular one can continue the two changed legs with all other unused labels τ, no exterior tails and matched midpoint copies. The adjacent vertices with a possible unit leg have their other two legs τ. Every allowed scalar Fibonacci recoupling entry is nonzero. Label conservation on the three exterior legs separates the equations. Equivalently one may specify this intertwining with back arcs directly as the local symmetry condition.

Fuse the first two exterior lines to h. If the first is τ, a lower arc can reduce it to the unit and change the second to h. This is a nonzero multiple of the projection to that h by the unit fusion rule. If already the unit, no arc is needed. Repeat on the second and third. This tests every fusion-tree component against the canonical exterior (0,0,r) for total charge r. At that exterior the vacuum→pair map has just the r=0 channel and the hopping map just r=1, each one-dimensional. Thus naturality fixes the allowed matrices up to one reduced scalar for each transition, including the relative amplitudes in the two-channel case. The chosen real strengths and phases of these reduced scalars are microscopic choices. This argument does not constrain arbitrary extra channels or force a device to respect the symmetry. It explains exactly what restriction substitutes for tuning separate irrational entries.

### Local certificate for the symmetry

Here is a matrix definition of the lower arcs independent of the upper moves. Follow the boundary between consecutive external legs of a planar tree, turning from port i to i+1 cyclically at each original vertex. At a corner let l,b be the old incoming and outgoing labels and e,f the new ones. In the basis fusing the two legs to a common spectator channel a, the arc factor is

$$
 F^{1\,l\,a}_f[e,b].
$$

Conserve a. To enter this basis on a vertex in order (x,y,z,t) with channel h, use respectively

$$
 \delta_{ha},\qquad F^{xyz}_t[h,a],\qquad
 R^{zt}_h F^{xyt}_z[h,a]
$$

for the three turns x→y, y→z and z→x. At a midpoint a is the tail s. Use identity for A→B and $R^{B s}_A$ for B→A, where A,B in this formula are the two labels. Undo the basis change on the output. Multiply factors along the path, keeping the same new label at both ends of every traversed link. A closed face uses the same rule. The braids slide an upper tail out of the corner before the lower insertion. In the dormant case the basis changes contribute one. The usual loop relation then follows directly from fusion. With tails present the same relation follows by first moving each tail out of the path, using the same basis for both insertions.

On the disk formed by a vertex and one midpoint there are three orientations of a boundary segment in this convention, one through the two spectators and two passing through the midpoint. For a forward charge toggle write X for an arbitrary matrix preserving the three exterior labels. In the fusion basis it has ten free entries across all exterior assignments. For each segment and pair of external labelings impose $L_{\mathrm{out}}X=XL_{\mathrm{in}}$, where L is the open arc above. [scripts/arcs.py](scripts/arcs.py) checks these equations against [the stored matrices](results/physical.json) in both directions. It also exhibits rank nine for the forward linear equations reduced at $p=101,\ s=27,\ z=6$ in the field coordinates of §4. This specialization respects both defining monic relations. The integral basis embeds in the complex field since s has degree four and z has degree two over the real subfield generated by s. A nonzero minor after reduction therefore gives rank at least nine in characteristic zero. The exact nonzero solution bounds rank by nine from above. The answer is one dimension for every port, including the pair converter. See [results/arcs.txt](results/arcs.txt). Only the toggle type, exterior conservation and the specified symmetry are used to fix the ratios. The test concerns the consistent sector. The extension to invalid input labels is a separate microscopic choice.

## 3. A commuting comparison Hamiltonian

The following technical step handles the full tensor product and all invalid sectors. For proof only define Dₑ=1 if e has an unused endpoint, unmatched empty labels or an incorrect occupied record, and zero otherwise. Each Dₑ and each unused-site indicator commutes with all moves. For instance writing an occupied record from an unmatched empty edge preserves the remote error. If a record disagrees locally the move is disabled there. Removing it from the other end leaves a mismatch. No move changes a different leg's label.

For a strong tree b let N_b be its particle number, T_b its sum of hops, and M_b the indicator that some Dₑ touches a vertex or midpoint in b. Write D=ΣDₑ and choose η=1/64. Use

$$
 H'_0=U+\eta D+\sum_b [(1-M_b/8)N_b-J T_b],\qquad
 H'= H'_0+\lambda V
$$

with V the negative weak sum of §1. All displayed blocks of H′₀ commute. N_b is conserved within the tree and the flags are conserved. To bound the hopping form put weights (1,2,3,2,2) on (A,X,B,Y,Z). The adjacency applied to this vector is at most twice the vector. For a hop between two occupation patterns apply weighted Cauchy–Schwarz with the ratio of the two node weights. Its block norm is at most one, so summing over possible departures gives ±T_b≤2N_b. Hence each tree block is at least 3N_b/40. All local spectra are fixed finite sets and the common kernel is exactly the consistent uncharged manifold.

We have H≥H′ and equality on Π. Indeed each Dₑ with all incident nodes unoccupied costs at least one in Cₑ, and the others can be assigned to an occupied incident node with M_b=1, at most three per occupied node. Thus ηD≤ΣCₑ+Σ M_b N_b/8. This also proves that adding back the difference cannot reduce the gap above a low band contained in Π. No large comparison penalty enters the physical couplings.

## 4. The fourth-order answer

Let Wₚ insert the unnormalized τ loop around a face on the dormant string net. Define the projector onto trivial face flux Bₚ=(I+dWₚ)/(1+d²), and the defect Fₚ=I−Bₚ on that space. The commuting-projector identities follow from fusion, spherical recoupling and the pentagon. W has eigenvalues d and −1/d. On the full space extend Fₚ by zero outside a clean collar. Require N_b=0 on all strong trees meeting the face and its immediately adjacent vertices and edges, and Dₑ=0 on all incident links needed to read the face and its external legs. The operator updates both copies of each changed label. These masks are preserved by all face insertions. Overlapping active faces obey the ordinary string-net identities on their common patch. The Fₚ therefore commute with one another and with all blocks of H′₀, since touched trees are dormant, other hopping acts outside, and consistency flags are preserved. Put F=ΣFₚ.

On the zero block of H′₀, up to scalar shifts, the effective answer is

$$
 H_{eff}^{(1,2,3)}=0,\qquad
 H_{eff}^{(4)}=-\frac{c}{d}\lambda^4\sum_p W_p
             =\gamma\lambda^4 F+\text{scalar},
 \quad c=\frac{421210291040857742}{382722759635785915889},
 \quad \gamma=\frac{\sqrt5}{d}c>0.
$$

Here and below scalar shifts may depend on size. The energy zero at every order is chosen by subtracting the vacuum scalar. The fourth-order statement includes diagonal as well as off-diagonal parts of W.

**Why smaller processes are scalars.** On consistent states with a fixed positive number n, the strong inverse is the convergent series for (n−JΣT_b)⁻¹, since 2J<1. Each occupation history has scalar denominators. The added lines run over the original fusion diagram, with normalized cups, caps or through lines. If the used graph is a forest, a regular neighborhood of each component is a disk. After all tails disappear the new ribbons give a closed diagram wholly on the upper side of each such disk. They can be evaluated in a ball disjoint from the lower fusion tree. Thus the result is scalar on every boundary channel. This remains true with repeated visits, braids and several pairs. This disk argument is also a direct consequence of the local recouplings in §2, by joining the tree disks before applying the tail maps. No string tensions survive. Contracting the strong trees gives a square lattice. Any process using fewer than four distinct weak incidences, or four that do not form a square, has forest support for large tori. Folded terms through order four have proper vacuum returns and give scalars. For a square with four distinct incidences a return on a nonempty proper subset is impossible by particle parity in each tree.

**Algebraic proof of the forest step.** Cut all unused incidences, treating their exposed legs independently. A history never changes such a leg. One can identify matching outer labels again at the end, even when the original graph connects two legs of the same cut tree. For any two consecutive external legs, use the unique path between them, oriented to make consecutive turns as in §2. A move off the path preserves every label read by the path outside its own disk. A move meeting the path obeys exactly one of the three checked arc equations there. The occupation projectors and denominators intertwine too. Thus each return word X on a tree commutes with every such open arc, blockwise from the initial exterior labeling to the new labeling.

To see that this forces a scalar, start with the first external leg and proceed in cyclic order. If that leg is τ, apply a lower arc to the next leg and select output 0 on the first. Keep **all** choices of the second output label. This map is injective on the dormant fusion space for fixed input labels. Indeed, write $d_0=1,\ d_1=d$ and use the identity

$$
 F^{1\,l\,a}_f[e,b]
 =\sqrt{\frac{d_e d_b}{d_l d_f}}\,F^{1\,e\,a}_b[l,f].
$$

All 32 entries including forbidden channels are checked in scripts/arcs.py. Along the path the square roots telescope to a positive boundary factor. With the other branches fixed, the rotated F matrices implement successive unitary changes of basis. At each step the old incoming l is exchanged for the new outgoing f at fixed e,a,b. The initial e=0 forces l=1, and the final f ranges over every allowed output. This is the full unitary sweep followed by invertible boundary rescaling. If the leg was already 0 just leave it alone. Repeat on successive legs, retaining all branches with different intermediate outputs. Their composite is still injective. It ends in copies of the all-unit tree, whose dormant space is one-dimensional. X intertwines each branch with the same scalar there, so X is that scalar on the entire initial space. Apply the argument componentwise to forests. This proof works for arbitrarily many strong detours and does not require any truncation of the resolvent.

**One winding.** The square uses two pair links and two single hops. One pair is born first, one is destroyed last, and one particle traverses each branch. The two particles are on different trees between weak events. Single-particle transport on a strong tree is a unitary identification of its position fibers. Every detour retracts by cancellation of inverse hops, so the inverse is computed exactly by a position walk, including both movers. All interleavings within the branches agree since disjoint events commute. Orient the hexagon from A with edges z,x,y,z,x,y. Starting with the first A-z source, the first particle goes from Z to A in its tree, crosses the weak A→Y, then goes Y to Z. The other starts at A, crosses A→Y and goes Y to A. They meet at the other pair link. Use the adjacency h of the tree A—X—B with B—Y and B—Z. Set

$$
 R=(2I-J(h\otimes I+I\otimes h))^{-1},\quad
 u=|Y\rangle\langle A|\otimes I,\quad v=I\otimes |Y\rangle\langle A|,
 \quad k=|Z,A\rangle .
$$

Then c=2 kᵀ R(vRu+uRv)R k. The factor two counts the reverse history. This is a rational walk resolvent of size 25. scripts/cells.py inverts it exactly. There are three negative energy denominators and four negative weak couplings. The resulting minus sign favors the vacuum. The two normalized end maps supply the factor 1/d. No choice of spectral sign or flux preference is assumed.

**Independent operator check.** scripts/transition.py evaluates all incidence isometries and contracts the two directions on a full hexagon. For incoming and outgoing edge sequences l,m and exterior legs a, the reference W has entries

$$
 \prod_i F^{1\,l_{i-1}\,a_i}_{m_i}[m_{i-1},l_i].
$$

At each vertex the script sums over its intermediate fusion channel. The possible ordered pairs (lᵢ,mᵢ) are 01,10,11. All other pairs vanish by unit fusion with τ. A transfer trace over these three values sums the squared difference from W/d over all boundary assignments. Both orientations give exactly zero in the field with s=d^(-1/2), z=exp(iπ/5), s⁴=1−s², z²=(1+s²)z−1. This checks the framing in §2 as well as the normalization. See results/transition.txt. As a second check, if every hopping strength is weak the shortest walk has length 12. The weighted count in scripts/ribbon.py is 2 binom(10,4)/2¹¹, with zero net framing exponent. It agrees with the J⁸ term in c(J), see results/cells.txt. The proposed Hamiltonian uses fixed J, not this expansion.

[scripts/plaquette.py](scripts/plaquette.py) checks Hermiticity and W²=I+W by applying loops to all 322 legal inputs across the 64 exterior assignments. It also checks that neighboring loops commute for all 1,024 choices of old and new labels on the shared edge and its four adjacent legs. The two possible update orders each sum over the intermediate shared label. All other factors in the two faces are common to the two orders. See [results/plaquette.txt](results/plaquette.txt).

### Scalar shifts and a check of the disk argument

For the convention with the full −cW/d term retained, the extensive scalar per cell through fourth order is

$$
 -r\lambda^2+\lambda^4(3rr_2-m_{same}-m_{adj}-\sum_{j=1}^4 m_{mix,j}),\qquad
 r=k^\mathsf{T}Rk=\frac{64979539}{117290174},\quad
 r_2=k^\mathsf{T}R^2k=\frac{4881852210806843}{13756984916950276}.
$$

The exact rational pairs for the m's and the resulting fourth-order coefficient in the basis (1,1/d) are in results/offset.txt. There is no odd-order return through third order, by parity on the square lattice. For the formula, let S be the positive strong inverse off the vacuum and zero on it. The irreducible fourth-order return has a minus sign. Split it in the middle as the S quadratic form of the vector obtained by acting twice with the weak terms separated by S. A repeated source gives a four-particle vector on two trees (same). Two sources meeting one tree give the sum of the vectors for the two orders on three trees (adj). A source and a hop sharing a tree give a two-particle vector in four inequivalent positions (mix). The m's are these quadratic forms. There is one adjacent source pair per cell. Two disjoint sources cancel against their folded term by additivity on disconnected clusters, or the resolvent identity (1/a+1/b)²/(a+b)=1/(a²b)+1/(ab²). The folded term for one source is rr₂ and that for an adjacent pair is 2rr₂. Other mixed words either violate tree parity or wind.

scripts/offset.py applies only the local ribbon entries on these open forests with unit exterior labels. It solves for the inverse through a polynomial identity on the successive hopping vectors. Modular row selection only proposes a minor. The annihilating identity and the inverse polynomial are checked over the integers componentwise. There is no spectral fit. scripts/cells.py separately checks r, r₂ and all four two-particle returns using position walks. As a test with genuine exchange, scripts/transition.py also creates a pair, exchanges it on a Y-shaped tree, and closes it. All sixty combinations of external labels, port orders and endpoint type give the vacuum braiding phase or its conjugate, independent of exterior labels at fixed orientation.

## 5. Stability on the full tensor product

See [GAP.md](GAP.md) for the theorem with all constants and hypotheses. The earlier existence argument remains in [the first-round text](results/r2/model_r1.txt). The new proof uses the same Hamiltonian. The dormant masks $F_p$ of §4 work in the reference model but fail to commute with particle creation. Instead impose consistency on the six perimeter and six outward edges and allow **arbitrary** occupations. Use §2's lower arcs through all twelve turns, setting the entire flux test $G_p$ to zero on guard failure. The tests are commuting projections and commute with each term of $H'$ by the verified matrix equations. This upgrades sector symmetry to a local conservation law for the comparison on the full Hilbert space.

Let $A=H'_0$, $G=\sum G_p$, and $Q$ the sum of the support checks of $A$ and the $G_p$. Their joint zero space $\Pi_0$ has exact local indistinguishability with a fixed collar by reduction to Jones–Naaijkens–Penneys–Wallick [2307.12552](https://arxiv.org/abs/2307.12552), Thm. 4.8. A local rotation using only inverses above zero of selected sums of strong blocks puts $H'$ into $K+R$ up to a scalar. Every inverse costs at most 64. At degrees 1 through 4 the calculation in §4 works with arbitrary exterior labels. Subtracting the scalar and $\gamma\lambda^4G$ leaves terms killing the local zero space of $A$. At higher degrees each retained term preserves $\Pi_0$ by flux conservation and local block diagonalization. Its scalar subtraction therefore kills a local code kernel. These bounds yield $K\ge (Q-G)/128+(3\gamma/4)\lambda^4G$ with $K\Pi_0=0$, and the remaining interaction is of order $\lambda^{65}$ in an explicitly bounded exponential norm.

At fifth order every commutator reverses parity on some strong tree and its retained part kills the corresponding local massive kernel. Thus the residual through fifth order is bounded by $10^{15}\lambda A$, and the retained degrees six through 64 cost at most $10^{128}\lambda^6 Q$. Temporarily form $K+G+sR$ to perform spectral flow at gap $1/256$. The generator commutes with $G$ so the integrated identity holds with the added $G$ subtracted on **both** sides. Filtering the derivative one source at a time gives a form bound relative to $Q$ and an operator-norm error vanishing with size. This proves the continuation and the claimed gap for $K+sR$ by min–max. The physical comparison is legitimate since every flag is conserved by the rotation and the band stays consistent. See [the loop checks](results/r2/charged_faces.txt), [original constants](results/r2/gap_constants.txt) and [updated constants](results/r3/c15_loss.txt).

## 6. Identification, limitations and prior work

The endpoint has the trivalent Fibonacci vertex constraints and the vacuum face projector of Levin–Wen 2005. [GAP §2](GAP.md) gives the disk equivalence to the square version. Decode each z pair to the 13-dimensional square site, with unused levels penalized and midpoint sites pinned. On the enlarged space extend the square-model positive checks by zero on unused inputs, with separate positive pinning checks. This gives a gapped commuting Hamiltonian. Its kernel agrees exactly with the decoded kernel of $H'_0+\gamma\lambda^4 G$ reached in the proof. The dormant extension $F$ gives the same kernel because $G$ and $F$ agree at zero energy of $H'_0$. Both positive endpoints are bounded below by their respective gaps on the common orthogonal complement, so their convex interpolation is uniformly gapped at fixed λ. The decoding uses disjoint cell unitaries.

The string-net/TV correspondence and the center theorem, e.g. Kirillov 1106.6033 §§5–7 and the references therein, give the bulk category Z(Fib). Since Fib is modular this is Fib ⊠ Fib^rev with positive dimensions 1,d,d,d² and total FP dimension (1+d²)²=(15+5√5)/2. This category-level identification uses the fixed point and the local gapped path. The ordered matrices and symmetry are checked in results/cards.txt, results/transition.txt, results/ribbon.txt, results/arcs.txt and results/cells.txt.

The closest comparison I found is Eck–Fendley 2408.04006 §§III B, VI and App. E. They already derive the anisotropic string-net mechanism, including a Fibonacci model and fourth-order processes. Their trivalent trees have fixed vertical τ legs and their x,y interactions involve seven labels. Here mobile *occupations* include the unit. The source/hop division, paired vertex registers, empty midpoint, tree resolvent, and comparison estimate are the parts to compare for possible novelty. Also relevant are Eck 2501.14722, Fendley 0804.0625, Fendley–Isakov–Troyer 1210.5527, Brell–Bartlett–Doherty 1407.4829 on perturbative PEPS parents and the blockade papers 2511.04414 and 2609.39475. The last two also motivate care with global versus restricted gaps. I read the relevant derivation of 2408.04006 and compared these constructions. I searched arXiv titles and abstracts for fusion surfaces, Fibonacci, hopping, Hamiltonian and qudit/string-net terms using scripts/search.sh and scripts/htmlsearch.py. Some additional API searches were rate limited, so the HTML index was used for targeted follow-up. This is a focused preprint search with capped results, not an exhaustive priority review.

**Assessment.** R1 for the specified mathematical Hamiltonian. The remaining physical issue is a native implementation of one symmetry-preserving joint-disk exchange on two vertex ququarts and one link ququart. The three-site rule is exact and more demanding than a permutation symmetry. The proof does not certify a useful experimental interval, a two-body implementation, chiral Fibonacci order or a Haagerup Hamiltonian meeting P. The construction is outside the weakly integral closure class because the microscopic intertwiners already carry non-group fusion symmetry.

---

# C04. Two exchange-gauged Kitaev layers with transverse spins on the strong bonds

The [Round 3 theorem](FLAGSHIP_C04.md) covers $0<\lambda<1/2$. This section retains the independent small-coupling derivation and its larger gap constant.

**Round 2 result.** R0/L1 under the allowance for natural three-site gauge interactions. For even square tori the [audited windows](COVER.md) are $L\ge32,\ 0<\lambda\le1/3$ or $L\ge64,\ 0<\lambda\le3/8$. The lowest 22 states form a band of exponentially small width with separation at least $K\lambda^4/2$, $K=9\sqrt5/400$. The phase is the untwisted quantum double of the dihedral group of order eight. The argument uses an exact free-fermion reduction in each static sector, a convergent bound over **all** sectors and a uniformly gapped local path to a finite-group double. The original short-walk proof below applies for $\lambda\le1/6$. [COVER.md](COVER.md) supplies the parity formula and the replacement estimates on the larger interval.

## Microscopic spins and gauge interactions

Use a periodic L by L array with cells i. Each has three matter ququarts Aᵢ,Tᵢ,Bᵢ, each a pair of spins labelled s=0,1. The bonds are

- Aᵢ—Tᵢ and Tᵢ—Bᵢ of type z,
- Aᵢ—Bᵢ₊ₓ of type x and Aᵢ—Bᵢ₊ᵧ of type y.

There is one gauge bit gₑ on each bond, with Pauli operators Xₑ,Zₑ and Zₑ=(-1)^gₑ. Store the Aᵢ—Tᵢ bit and the outgoing x bit together in one ququart. Store Tᵢ—Bᵢ and the incoming y bit together in another. Thus there are **five four-level sites per cell**, with no restriction on their tensor product. The bit and spin factorizations specify matrices on a physical four-level ion or circuit element. Counting individual constituent qubits instead changes the body count.

For a bond e=uv of type α, a matter Pauli σ, and Sᵤ the swap of the two spins on u, put

$$
D_e=\sum_{g,s=0,1}|g\rangle\langle g|_e\,
       \sigma^\alpha_{u,s}\sigma^\alpha_{v,s\oplus g},
\qquad
G_u=S_u\prod_{e\ni u}X_e .
$$

The Hamiltonian is

$$
 H(\lambda)=-\sum_{z}D_e-\sum_{i,s}\sigma^x_{T_i,s}
       -\lambda\sum_{x,y}D_e+\sum_u(1-G_u).
$$

A common energy scale is implicit. For a concrete point take λ=1/6. These are the usual even and odd matter bilinears with the odd bilinear minimally coupled to Zₑ, plus the local Gauss penalty. Every transport term uses two matter sites and one gauge site. Each G uses a matter site and two gauge sites, thanks to the packing. At T both single-bit flips act on separate gauge sites. No plaquette is imposed microscopically. The transverse spin provides an extra incident link at each strong bond and keeps the bond algebra free. Without it the literal packing fails (C06).

A possible platform is four-level trapped ions or superconducting qudits with engineered matter–link–matter interactions and Gauss penalties. These are ordinary local gauge transformations and parallel transport, which is the sense in which the three-site terms are natural. Native implementation with only pair couplers is **not** established. No material, noise tolerance or scale hierarchy for generating these couplers is assumed.

## Exact reduction, including the projection

The G's commute with one another and with the matter Hamiltonian Hₘ. Before adding the Gauss penalty, fix all g's. The matter graph is a two-sheeted covering graph in which an edge takes s to s⊕g. This works for arbitrary curvature. Each strong path lifts to two trimers. By local relabelling take their transport to be straight. Contracting them gives a square array with a swap connection.

The bits themselves do not commute with the full Hamiltonian in the Z basis. Resolve commuting G eigenvalues, or equivalently apply the character projectors of the vertex gauge group to the direct sum of fixed-g eigenstates. Within a gauge orbit only the constant transformations stabilize the link configuration. Thus in the all-plus sector one keeps the simultaneous sheet-swap invariant part in a representative, then averages over its orbit. Other characters add 2 per minus sign and select the corresponding stabilizer character. Projection can discard a state but cannot reduce a matter energy. This is an exact finite-group projection.

In a connected component with m lifted trimers there are 3m spins. Replace a trimer by a four-node path A—p—q—B and keep the weak edges on A,B. Its three path bonds, in order, stand for Z_A Z_T, X_T, Z_T Z_B. The resulting auxiliary graph has 4m nodes and 5m edges. Bipartition it as (A,q) and (p,B). The Pauli bonds anticommute precisely for edges sharing one auxiliary node. Represent a bond by i uₑ cₐ c_b with a in the first part, b in the second, Majoranas normalized by c²=1 and uₑ=±1. Independent cycle products specify the signs modulo node sign changes. On an even oriented cycle the ordered product is the product of u's, since the two orientation signs cancel.

Here is the representation count, to avoid counting an unphysical Majorana vacuum.

1. In the Pauli representation a scalar product of bonds must omit every X_T and include both or neither z bond at each T. At A,B it uses all three incident axes or none. Connectivity leaves exactly one independent relation, the product of all bonds other than X_T in the component, with its ordering phase. This subset has odd incidence at every auxiliary node.
2. Over the binary field the bond commutator form is incidence transpose times incidence. Its rank is 4m−2 because incidence maps onto the even vectors, whose dot-product radical is the all-ones vector. The cycle space has dimension m+1. The odd-incidence relation removes the extra central parity variable, leaving every assignment of the m+1 cycle signs. Independent central Pauli operators have all sign sectors equally often by trace orthogonality.
3. Each sector has dimension 2^(2m−1), exactly the irrep dimension for this commutator form or a fixed-parity block of 4m Majoranas. Choose parity so that the product in step 1 agrees, using the same ordering on the two sides. The bilinear representation then has precisely the spin relations. This proves equivalence sector by sector, including on a connected cover with swap fluxes.

Write M for the symmetric signed adjacency with weights 1 on the path and λ on the weak edges. A sublattice phase converts the single-particle Majorana matrix to this form, up to the conventional factor 2. Singular-value decomposition between sublattices gives unconstrained vacuum energy −Tr|M|/2. Each occupied mode costs twice a positive singular value. At λ=0 the path has minimum singular value (√5−1)/2. For the full audited interval the block inverse in [COVER.md](COVER.md) gives a lower bound $\delta=1-2\lambda$ on an occupation cost.

In a component let X,Y be the lifted x,y permutations. With path signs fixed positive, the physical parity in the paired z convention is $(-1)^m\operatorname{sgn}(X)\operatorname{sgn}(Y)\prod_i u^x_i u^y_i$. This follows by multiplying all z bonds before the x and y products. A single swapped link with all positive weak signs gives an example of a forbidden vacuum. The gap prevents parity changes and every good sector admits its vacuum for even L. The global gauge projection is an additional condition.

## The local integral of motion and fourth order

For a square with vertices i, l=i+x, k=i+x+y, j=i+y in order, take the ordered product of the four weak Pauli bonds and the three internal bonds on each of l,j joining the endpoints. If the sheet holonomy around the square is trivial, this gives Wₚ,ₛ on each lift. In a locally straight frame it is

$$
 Z_{iA}(X_{lA}X_{lT}Y_{lB}) Z_{kB}(Y_{jA}X_{jT}X_{jB}).
$$

It has positive overall sign. Define Uₚ as the sum of these two operators when the square lifts closed, and zero when the holonomy swaps sheets. This is a local controlled operator. Each G permutes the terms covariantly and every closed product is central in its matter bond algebra. Consequently the Uₚ mutually commute and commute with H. Call a base square bad if Uₚ differs from 2. In particular a branch point is bad.

Fix signs on each internal path to +1 by Majorana gauge choice. On every contracted directed link the two remaining signs and the possible sheet swap form a two-by-two signed permutation matrix Oₑ. Reversal gives its inverse. The trace of the ordered holonomy is exactly Uₚ in a sign sector. In particular Uₚ=2 implies the full signed holonomy is identity. This observation is needed for the large-loop estimate.

Write M=M₀+λV. For ω≥0 the resolvent of a single strong path restricted to its two endpoints equals

$$
 R=\begin{pmatrix}-ia&b\\ b&-ia\end{pmatrix},
\quad D=\omega^4+3\omega^2+1,\quad
 a=\omega(\omega^2+2)/D,\qquad b=1/D.
$$

Here the i in −ia is the imaginary unit. The square of its norm is (1+ω²)/D ≤ 1/(1+ω²). In all traces V is supported on endpoints. Factoring the determinant at imaginary frequency and expanding its logarithm gives

$$
 E_{vac}(\lambda)-E_{vac}(0)
 =\frac{1}{\pi}\operatorname{Re}\int_0^\infty
       \sum_{n\ge 2}\frac{\lambda^n}{n}\operatorname{Tr}[(RV)^n]\,d\omega .
$$

Indeed the integral of the log modulus of the determinant ratio is π times half the difference of the traces of absolute values, by integration of log ratios of ω²+ε². The linear term vanishes. The displayed norm bound dominates the remaining series by a constant times L²/(1+ω²). Odd walks vanish on the even torus.

For each rooted, directed closed base walk the weight is (−ia)^r b^(n−r) times the trace of its signed permutation holonomy. The number r counts sign changes between consecutive steps, cyclically, assigning + to x,y and − to their reverses. A change uses the same endpoint for entry and exit. At n=4 there are eight ways to root and direct a square and r=2. All other walks through fourth order reduce to trivial transport. Including the scalar terms, the low trimer block through order four is

$$
 2 L^2\left[-\sqrt5-\frac{7\sqrt5}{25}\lambda^2
                  +\frac{159\sqrt5}{4000}\lambda^4\right] I
        - K\lambda^4\sum_p U_p,
 \qquad K=\frac{2}{\pi}\int_0^\infty a^2 b^2 d\omega
          =\frac{9\sqrt5}{400}.
$$

The Gauss penalty adds unchanged. This is diagonal in the conserved cycle sectors, each of which contains at most one trimer vacuum per fixed link configuration. The expression applies to the branches continuing those vacua. It does not assign the unphysical vacuum to a parity-forbidden block. scripts/cover.py checks the Pauli word, exact resolvent, counts and integrals by partial fractions at ω²=−(3±√5)/2. See results/cover.txt.

## A uniform flux comparison for the original interval

This calculation and the first displayed gap bound in the next section use $0<\lambda\le1/6$. On the larger intervals use the signed excursion calculation and the last gap bound in [COVER.md](COVER.md). The endpoint and gauge decoding are the same.

Compare each sector's unrestricted vacuum with E*, the unrestricted vacuum on the untwisted cover with every sign +. It is only a comparison energy. Put d equal to the number of bad base squares. Through fourth order the excess is at least 2K λ⁴ d. An extensive estimate of the remainder alone would be insufficient for d=1.

For n<L every base walk closes in the plane. Remove immediate reversals from its word, including cyclic ones, *only when evaluating the holonomy trace*. If the remaining bounding rectangle contains no bad square the trace is 2 by lattice flatness on a disk. An empty remainder always gives 2. A fixed word with rectangle of area A has at most Ad bad translates. The largest possible trace difference is 4. For even r the only adverse terms have r divisible by four, since the reference trace 2 is maximal. Put

$$
 I_{r,t}=\pi^{-1}\int_0^\infty a^r b^t\,d\omega.
$$

For n=6,8,10 sum A over all rooted closed step words at the origin with the indicated *original* r. These are the only adverse nonzero areas.

| n | r=4 | r=8 | bound Cₙ on energy loss per d λⁿ |
|---|---:|---:|---|
| 6 | 96 | 0 | 27063√5/125000 |
| 8 | 2248 | 0 | 260323177√5/200000000 |
| 10 | 32320 | 5600 | 32289807367√5/4000000000 |

Each Cₙ is 4/n times the area sums weighted by I_{r,n−r}. The enumeration checks the total count binom(n,n/2)² before discarding terms. A step cancels exactly with its inverse, including its sheet permutation and signs. The scalar resolvent weights are never cancelled this way.

For 12 ≤ n < L use the norm on a diagonal block at one root, of dimension four (two endpoints times two sheets). Its trace difference has modulus at most 8 times [2/√(1+ω²)]ⁿ. It vanishes if no defect is in reach. For a closed length-n walk the total horizontal and vertical spans sum to at most n/2. Thus any plaquette center in its rectangle lies within Manhattan distance n/2 of the root. For each defect there are at most 2(n/2)(n/2+1) ≤ (n+1)²/2 possible roots. The integral of (1+ω²)^(-n/2) divided by π is at most binom(10,5)/(2·4⁵). Hence a bound per d λ⁴ from this range is

$$
 T(\lambda)=4\frac{13^2}{12}\,2^{12}\frac{\binom{10}{5}}{2\cdot4^5}
  \frac{\lambda^8}{1-(2\lambda)^2(14/12)} .
$$

Here ((n+3)²/(n+2))/((n+1)²/n) ≤ (n+2)/n ≤ 14/12. At λ=1/6 the sum of the three short bounds after removing λ⁴ is 1342079230807√5/186624000000000, and T is 1183/60912. Together they are less than K. All these bounds are increasing with λ. The exact comparison is asserted in scripts/cover.py.

For n ≥ L use all L² roots and the integral bound 1/2. The total absolute difference in this range is bounded by

$$
 \epsilon_L=4L(2\lambda)^L/(1-2\lambda).
$$

This is smaller than K λ⁴/4 already at L=32, λ=1/6 and remains so for greater L or smaller positive λ. Consequently

$$
 E_{vac}\ge E_*+ K\lambda^4 d-\epsilon_L,
 \qquad |E_{vac}-E_*|\le\epsilon_L\quad(d=0).
$$

This includes all possible sheet branch points and signed holonomies, even those incompatible with the physical vacuum parity. No flux theorem for an irregular cover is invoked.

## A gapped path and the exact endpoint

Use the auxiliary positive operator C=Σₚ(2−Uₚ) only in the proof. Add tC with t from 0 to 1, then keep t=1 and lower λ to 0. Since it commutes with the matter terms and Gauss operators, a bad base square costs at least 2t in addition to the above comparison. The isolated band consists of the physical no-occupation states with d=0 and every G=+1. Its width is at most 2ε_L. Its gap is at least

$$
 \min\{K\lambda^4+2t,\delta,2\}-2\epsilon_L .
$$

During the second segment use the instantaneous λ. At λ=0 the bound is read by continuity. Absence of a mode crossing keeps the vacuum eligibility fixed in every cycle sector. The direct sum of the eligible vacuum projectors at d=0 varies continuously and commutes with the gauge action. Its invariant rank is an integer continuous along the path, so the following endpoint calculation proves existence and rank for the *whole* band. No assertion that the comparison vector itself is physical enters here.

At λ=0 with C present the ground equations minimize each strong trimer, set every G=1 and impose Uₚ=2. The terms for a given trimer are minimized as a **sum**, since its internal field and bonds do not commute. One can shift this sum by 2√5 per base cell. The trimer Hamiltonians on cells commute with one another, with G and with each closed-loop sum. The shifted model has a size-independent gap also directly by these commuting blocks.

1. **Remove the gauge variables on strong trees.** Root each A—T—B at A. In every cell use the two path parities from A as new bits. Transport the two spins at each nonroot site to the root frame by a controlled swap. Replace each weak link g by g plus the two endpoint frame bits modulo 2. This reversible local map uses bounded-depth swaps and binary additions. The two nonroot gauge transformations now just flip their frame bits. Their invariant states are product |+⟩'s. The product of the three cell transformations is a root swap of the entire trimer pair times the four adjacent weak-link flips.
2. **Remove gapped trimer modes.** In a single sheet fix the end spins Z_A=Z_B=s=±1. The middle spin minimizes −2s Z_T−X_T with energy −√5. Opposite ends have minimum −1. Let the real middle-spin ground vectors satisfy |χ₋⟩=X|χ₊⟩. The two trimer ground states are |s⟩|χₛ⟩|s⟩. The end Z operators become logical Z, and either displayed trimer triple containing X_T acts as logical Y. An identical local decoding in both sheets commutes with the root swap. Thus W is the Wen plaquette Z_i Y_l Z_k Y_j transported by the flat connection.
3. **Put each sheet in a toric-code basis.** On the even sublattice take old Z,Y to new Z,X and on the odd sublattice take old Y,Z to new Z,X by one-spin Clifford rotations. Then the even lower-left faces are Z checks and the odd ones are X checks. Identical choices on both sheets introduce no swap phases. The odd face centers are vertices of a rotated lattice R, the even centers its plaquettes, and each old site is on an R edge. In a flat patch these are exactly the two toric codes. Their layer frames are still gauged.

On the torus the four flat swap orbits are indexed by the two binary holonomies. In the trivial orbit two code tori give an invariant space of dimension 4·5/2=10. For each of the three other orbits the covering torus is connected. The deck transformation is a translation preserving the two face colors since L is even. In the CSS basis the four ground states are positive equal-weight sums on flat binary connections modulo vertex flips, indexed by first cohomology. The translation is isotopic to the identity, acting trivially on those classes, and hence on these four sums. This gives 10+3·4=22. scripts/sectors.py checks the spin and incidence ranks on small covers including a branch pair, and computes the deck-invariant dimensions by binary linear algebra for L=4,6. These checks are independent of the large-L energy estimate.

### Why the untwisted double, including braiding

Here is a local equivalence on the ground space, with product ancillas allowed in the proof. It fixes the gauging choice, which counting 22 states alone would not determine.

First move the flat swap connection from the square grid to R. In each odd face add a center and four spokes. Starting with one fresh |+⟩ bit and three |0⟩ bits, use the first bit as the first spoke transport, then compute the other three by binary addition of the boundary transports in cyclic order. Flatness makes the closing triangle flat. In this new basis each boundary edge is the sum of its two spoke bits. Clear it to |0⟩ by that addition. Each boundary edge belongs to one odd face. Even plaquettes now have subdivided boundaries. This is an invertible constant-depth change on the full enlarged Hilbert space, and on flat states the new center has exactly the independent gauge average supplied by the |+⟩. Parallel transport around either type of check is unchanged on flat states.

Each midpoint of an R edge now has two spokes and a pair of matter bits. Orient the edge, use the first spoke to transport those two bits to the source frame and replace the second spoke by the sum of the two. This is the same tree operation as in step 1. The deleted midpoint gauge frame is in |+⟩. Write the retained edge variable as (n,g) with n in N=Z₂² at its source and P the coordinate swap. Then the group law is

$$
 (n,g)(n',g')=(n+P^g n',g+g').
$$

- At a center the two transported X checks generate all N shifts, acting by n↦n+h on outgoing edges and n↦n+P^g h on incoming ones.
- The residual center swap toggles adjacent g and swaps outgoing n. These are precisely the other vertex gauge operations, with the identity phases of left and right regular multiplication.
- On a face, swap flatness sets the g component of the oriented group product to zero. Both transported Z checks set its N component to zero, using the reversed-edge inverse (P^g n,g).

These equations are exactly flatness and gauge invariance of the untwisted double of N ⋊ Z₂. Conversely they solve every ground equation under the inverse circuits. The group is dihedral of order 8, generated by r=((1,0),1) and s=((0,0),1) with r of order four and srs=r⁻¹. No cocycle is inserted. After decoding, the shifted endpoint and the double with pinned ancillas are positive, uniformly gapped operators with **the same kernel**. Their convex interpolation has at least the smaller gap by the operator inequality on its orthogonal complement. The circuits have bounded range, depth and local dimension, and may themselves be interpolated by local unitaries.

Thus the category follows from Kitaev's finite-group quantum double, Ann. Phys. 303 (2003), and invariance along a gapped local path. In particular it is Rep D(D₄) ≃ Z(Vec_{D₄}), of rank 22 with eight objects of dimension 1 and fourteen of dimension 2, total FP dimension 64. The class and centralizer arithmetic is in results/sectors.txt. The group model gives the category-level identification. [Flagship §6](FLAGSHIP_C04.md) also verifies the complete coordinates in an explicit unitary gauge.

For the path criterion one can use spectral flow (Bachmann, Michalakis, Nachtergaele and Sims, CMP 309 (2012), arXiv:1102.0842). The graphs are two-dimensional of uniformly bounded geometry, with finite uniformly bounded site dimensions, finite-range uniformly bounded interactions and first derivatives on each segment, a common isolated 22-state band and a positive size-independent separation for fixed initial λ. Smoothly reparametrize at the joins. Auxiliary circuits and pinning use boundedly many extra levels per cell. The band width vanishes in the thermodynamic limit. Quasi-local transport of the phase dresses the double's ribbon operators. No separate stability theorem about an arbitrary perturbation of H is necessary for this equivalence.

## Relation to prior work, limitations and audit points

The phase and the use of permutation gauging are established. Prem–Williamson 1905.06309 App. A.1, especially (62)–(68), start with two toric codes and include a swap-flux term. Also see the bilayer code circuits of 2611.12236, and the general theory of twist liquids. Kitaev, Ann. Phys. 321 (2006) supplies the honeycomb mechanism. Line-graph fermionization is known (Chapman–Flammia 2003.05465, and the discussion in 2305.15625). Barkeshli–Jiang–Thomale–Qi 1405.1780 embed spins in a genon system. Joy–Rosch 2403.14284 study gauge dynamics in stacked spin liquids. Zhang–Batista–Halász 1910.00601 target the sixteenfold way. Brell et al. 1011.1942 and Büchler et al. 2511.04414 with Fell et al. 2609.39475 are important alternative microscopic routes to group doubles.

The candidate distinction is the combination of a transverse strong-bond spin, ququart packing, and flux selection by the matter energy on arbitrary covers. For novelty I searched the arXiv title/abstract index with the phrases in scripts/search.sh, scripts/search2.sh and scripts/search3.sh, saving each query, count and first 50 hits in results. I checked the nearest gauged-code, layered, honeycomb and blockade papers in more detail, particularly Prem–Williamson's explicit Hamiltonian. This is a targeted check, incomplete for alternate terminology, non-arXiv sources and recent work. I found no matching decorated microscopic Hamiltonian in that check. I make no priority claim.

**Rigor and limitations.** The R0 statement is about the specified gauge-coupled Hamiltonian in the gapped-phase sense. The cover and parity checks are in [COVER.md](COVER.md). [NOVELTY.md](NOVELTY.md) also compares Bulmash–Barkeshli and May-Mann–Hughes. The smallest physical extension left open is replacing the three-site interactions by native pair interactions without losing the sector structure. No stability bound for arbitrary perturbations is claimed. This swap gauging produces a weakly integral theory.

---

## Round 2 reproduction and resource notes

From the Thread C directory, replay the 22 checks and then validate [the ledger](results/r2/ledger.txt).

```sh
sh scripts/r2run.sh > results/r2/replay.log && sh scripts/r2run.sh ledger
```

The wrapper sources the supplied theory.env, invokes the specified Python with bytecode disabled and measures each sequential job with `/usr/bin/time -l`. The 14 first-round text outputs are compared byte for byte and eight additional checks run. The [recorded replay](results/r2/replay.log) peaked at 449,658,880 resident bytes per job, with a longest wall time of 19.66 seconds. The original `sh scripts/replay.sh` is retained. All input tables are local. The papers and search records are for context and need no network refresh. The checkout and Thread B were read only. All computations are exact symbolic, combinatorial or rational polynomial identities. The only energy calculations are analytic expansions and certified inverses. No spectral numerics were used.

On this machine `time -l` reports wall time but the sandbox denies its kern.clockrate query. Each Python check also records getrusage peak resident bytes. The full small replay used less than 0.5 GB per job. One earlier run of the native category verifier on the small Fib input launched a process whose reported peak was 1,523,138,560 bytes (over the decimal 1.5 GB limit). The Python parent's separately measured peak was 113,901,568 bytes. See results/fib_native.time and results/fib_native.txt. I stopped using that backend. The replay uses autoTQFT's scalar verifier on the historical fixture, independent of the native result. All associated inputs, the spec conversion in scripts/fib.py and the exact transfer tests are included. No installation of TensorCategories or Oscar was performed.
