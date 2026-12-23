# Chiral magnets with moving fluxes and an obstruction from one vacuum

**Thread A · Round 24 · A392–397.** I get the obstruction alternative. I found no strict-P model with a proved chiral order outside products of the sixteenfold way. There is a fairly sharp distinction between losing the microscopic flux integrals and changing the intrinsic order.

* **A393.** Two interleaved spin–orbital quartets per stated cell. Four compass bonds, two fields, four copies of one oriented three-spin exchange. A turn changes flux on **both** sheets. For every nonzero turn strength there is no nonscalar conserved operator of bounded support. Nevertheless the entire flux-free sector stays free. At \(0<|g|/J\le1/40\), the gap above the nine-state band exceeds \(0.0015J\), improving to \(0.018J\) through \(1/48\).
* **A396.** Five quartets, two turns, \(0<|g|/J\le1/9\) and gap above \(0.0097J\). This concentrates the interaction on disjoint squares. The flux of each such square remains conserved.
* **Inverse theorem (§5).** For the square parents below, leaving just **one** passing flat Gaussian vacuum an exact eigenvector forces a bounded-range spin generator, even an inhomogeneous sum, to preserve the **whole** flat block. On it only scalar and quadratic terms survive, separate on each sheet. At body order two all actual intersheet couplings vanish. At body order three the only connected intersheet terms are sums of complementary pairs on a square times a common one-site axis on the other sheet. The physical turns attain this minimum. This is an eigenvector statement independent of stability or the sign of a coupling.
* **Chiral honeycomb (§5.5–5.6).** For Kitaev's spin-half bond and three-spin path model the same eigenvector test forbids **every** coupling between layers through three-site support. Even in a single sheet, the only operator built from one- and two-site terms passing the test is a scalar. I give the full three-site classification and the implication for cubic elimination of onsite product ancillas using pair interactions.
* **Stability (§6).** Without any exact-vacuum or flux requirement, arbitrary sufficiently weak local spin perturbations of these gapped parents preserve the product phase. This includes every polynomial through order three in the stated norm ball. A proof and an explicit, very conservative radius are given. It uses the free reference only on clean patches. The order of perturbation alone cannot give such a theorem.
* **A397 (§7).** Six quartets with pair exchanges and fields generate the turns at order three. The full cubic Hamiltonian has a controlled window through \(t/D=1/10\). The microscopic bound is much smaller.

For the direct models use square tori with \(4\mid L,\ L\ge300\), taking L on the coarser array when there are two spacings. All gaps are above the **top** of the band in the full physical tensor product. The entire band width is \(<J/20000\) and exponentially small. A392 is a one-quartet, pair-only counterpart with three low states and the A393 bounds. These direct results are **R1 with an exact block at K=1**, using the standard Kitaev identification of the parity-gauged phase. A392 gives \(\mathcal I_1\). A393 and A396 give \(\mathcal I_1\boxtimes\mathcal I_1\), L1 by product, \(c_-=1\) in our orientation. I do not solve the full excited spectrum. In particular this is no claim of an interacting R0 solution.

[Card tests](CARDS.md#round-24--what-survives-when-fluxes-move) · [Prior art](NOVELTY_PHYS.md#round-24--gauging-versus-constraints-on-majorana-flavors) · [Physical rows](results/phys13_cell.json) · [Independent check](scripts/phys13_check.py)

## 1. Physical magnets

![Compass squares, the pair of turns and changed fluxes](results/phys13_figure.png)

Each site is one trapped ion with four levels, denoted by two Pauli letters. The axes and the free magnet are the half-mass version of [A234](FLAGSHIP_PHYS.md). In units of \(J>0\) set
\[
 \Gamma=(XI,YI,ZX,ZY),\qquad Q=\Gamma_1\Gamma_2\Gamma_3\Gamma_4=-ZZ,
 \qquad (P_1,P_2,P_3,P_4)=
 (XI,-XZ,(ZX-IY)/\sqrt2,(ZY-IX)/\sqrt2).
\]
Here I denotes the two-dimensional identity. For each square sheet use its own positive steps \(e_x,e_y\). Write
\[
 K_m=\sum_v m Q_v-\sum_v(P_{1,v}P_{2,v+e_x}+P_{3,v}P_{4,v+e_y}),
 \qquad K=\sum_{\rm sheets} K_{1/2}.                                    \tag{1}
\]
Number the corners \(0,1,2,3\) from southwest counterclockwise. A square p has axes
\[
 C_j(p)=i\Gamma_\alpha\Gamma_\beta\big|_{p_j},\quad
 (\alpha,\beta)=(1,3),(2,3),(2,4),(1,4)
\]
respectively, that is \(YX,-XX,-XY,YY\). Put \(A_p=C_0 C_1,\ B_p=C_2 C_3\). Let \(T_p=\Gamma_2=YI\) on the ion at the center of p, or the scalar 1 in A392 only. The whole direct Hamiltonian is
\[
 \boxed{H=JK+g\sum_{p\ {\rm active}} (C_0 T_p C_1+C_2 T_p C_3).}          \tag{2}
\]
No additional sign, face energy or physical projection occurs in (2).

| Card | Lattice and active squares | Sites | Compass pairs | Fields | Triads | Expanded pair products |
|---|---|---:|---:|---:|---:|---:|
| A392 | One square sheet. Every square. Include the two added horizontal exchanges in the pair count | 1 | 4 | 1 | 0 | 7 |
| A393 | A at \(\mathbb Z^2\), B at \((1/2,1/2)+\mathbb Z^2\). Every square on **each** sheet uses its center on the other | 2 | 4 | 2 | 4 | 10 |
| A396 | A at \(\mathbb Z^2\), B at \((1/2,1/2)+2\mathbb Z^2\). Only A squares with southwest corner even in both coordinates | 5 | 10 | 5 | 2 | 25 |
| A397 | A393 with one quartet mediating each triangle, §7 | 6 | 20 | 10 | 0 | 26 |

Counts are per stated translation cell, with distinct exchanges on a repeated pair counted separately. A392 has two geometric pairs, A393 four, A396 ten, A397 sixteen. In A393 one may further halve the cell using the half-diagonal translation. A396 has \(2L\) fine sites along a period and L coarse ones. The full local dimension is four even on the mediators. Expanded pair counts resolve the two y axes into four Pauli products. The direct magnitudes are \(J,J/2,|g|\), including that expansion. For A397 they are \(D,t,t/2\). The ratio in the **strongest direct** example is nine. The sufficient A397 microscopic ratio is not an experimental operating point.

**Why one chirality type.** On a central quartet put \(R_0=R_2=XI,\ R_1=R_3=-ZI\). In order around p consider the four radial compass axes \(U_j=C_j R_j\). The two horizontal turns are precisely \(-iU_jU_{j+1}\) at \(j=0,2\), or their commutators divided by \(2i\). The two central axes anticommute and \(-iR_0R_1=YI\). Both paths have the same circulation and the same coefficient. These are Kitaev-type oriented exchanges on actual right angles of the centered square. The middle site belongs to a second moving magnet. There are no auxiliary sign reads or spectator-conditioned drives in this term. The two radial exchanges define the chirality and need not also appear as static bonds.

**Platform.** In an addressed trapped \(^{40}\mathrm{Ca}^+\) array a trace-zero involution on four levels is a Pauli axis on two doublets in a suitable basis. Differential shifts give Q and the mediator fields. A closed bichromatic force on an addressed pair supplies the compass product, with the relative phase fixing the sign. The normalized diagonal axes of (1) come from a quarter-turn of the isolated sheet, cycling ports \(1,3,2,4\) and rotating the real matter plane by \(-\pi/4\) with compensating signs of the four bond modes [A234 §2](FLAGSHIP_PHYS.md). Even direct Pauli expansion uses only rational magnitudes. The additional interactions break that spatial symmetry, so the prescription uses the specified compass axes or their equal-weight expansion. There is no fitted irrational coupling. For a turn, conjugating \(U_{j+1}\) by \(e^{-i\pi U_j/4}\) gives exactly \(-iU_jU_{j+1}\). This gives a pair-pulse realization of each *three*-ion exponential. It is counted at its full support. A397 instead uses an XY transition inside one quartet coupled to a single central axis. All constituent forces can be addressed as products of involutions. See [Low et al.](refs/phys_1907.08569.txt), [Hrmo et al.](refs/phys_2206.04104.txt) and [Andrade et al.](refs/phys3_2108.01022.txt). This is a simulator Hamiltonian. Simultaneous isolation of noncommuting interactions, pulse-period errors and heating are not certified.

## 2. The two paths and the exact effective block

For calculations only, at each vertex use Majoranas \(b_1,\ldots,b_4,c,d\) and impose \(D_v=i b_1b_2b_3b_4 c d=1\). Then \(\Gamma_j=i b_jc,\ Q=icd\). On each positive edge \(e=(v,r;w,s)\) with \((r,s)=(1,2),(3,4)\) put \(u_e=i b_{v,r}b_{w,s}\). These are commuting dimers for (1). Each \(D_v\) flips its four incident signs and the two moving components. One local projection leaves four states. The product of the four **stored** signs at p is a physical operator \(W_p\). Reordering the eight bond Majoranas gives
\[
 W_p=-C_0 C_1 C_2 C_3=-A_p B_p,\qquad
 n_p=(1-W_p)/2,\qquad
 V_p=A_pT_p+B_pT_p=2n_p A_p T_p=2A_p T_p n_p.                       \tag{3}
\]
In particular \(V_p^2=4n_p\). The minus sign follows by ordering dimers bottom, right, top, left and reordering their slots to \(1,7,2,3,6,4,5,8\). This is a local **algebraic identity**, with no projector term required of the hardware.

The bottom product reverses both vertical sides of p, with its bottom sign reversed twice. It changes the two squares directly left and right of p. The top product has the same changes. The extra \(T_p\) reverses the west bond of the center, changing the two squares adjacent to that bond on the other sheet. Thus A393 changes four fluxes at once and a defect at p enables the move. The different anchors have different sets of changed faces. The two outputs therefore interfere at just the intended anchor. In the absence of the other layer the same-syndrome assertion for the two paths holds with just the two horizontal neighbors. An isolated path has unit leakage from a flat input. Opposite coefficients double it. Coefficients g and \(2g\) leave magnitude \(|g|\). These are A389–391.

Let F project onto simultaneous \(W_p=+1\) everywhere, including inactive faces. On F the two paths cancel before *any* matter state or parity is specified. On the smallest square and its center the return and exit are both zero by (3). Even overlapping terms kill F one by one. In particular
\[
 H_{\rm eff}|_F=J K|_F,\qquad (1-F)HF=0 .
\]
The same statements hold for the passing vacuum band of K. The first-order compression of the perturbation is zero and all higher Schrieffer–Wolff corrections vanish with the identity rotation. There is no assumed spectral isolation of the whole excited flat sector. The gap estimate below isolates the low band of interest. Equation (3) is also the full nonzero K=1 operator on defect inputs. [Independent Clifford calculation](results/phys13_check.log).

## 3. No conserved operator of bounded support

**Proposition.** In A392 and A393, at any nonzero g and nonzero mass and hopping, every operator of finite support on the plane commuting with H is scalar. On tori the same holds for support in a contractible box with room for the exterior stencil. This excludes strictly local dressed flux integrals even if nonlinear, and finite-depth conjugacy to a Hamiltonian with such integrals.

Suppose O has rightmost occupied column x and let v be any support site there. In A393 physical columns are a half-spacing apart. Write \(e=v+e_x\) on its own sheet. Take Pauli coefficients of \([H,O]\) outside the closed left half-plane. At e alone the \(XZ\) coefficient isolates \(XI\) at v. For A392 the \(XX\) and \(XY\) coefficients isolate \(YX,YY\) at v. For A393 take the same two coefficients at e **together with** \(YI\) on the respective center at \(v+(1/2,\pm1/2)\). They again isolate \(YX,YY\). Terms wholly exterior commute. No other crossing term has the indicated exterior component. This also follows by enumerating the [actual supports](scripts/phys13_check.py) for both possible outer sheets.

The commutant of these three axes at v is exactly \({\rm span}(II,XZ)\), hence \(O=I_v O_0+(XZ)_v O_1\) with arbitrary operators elsewhere. Now average the commutator over the exterior and take its \(YI\) coefficient at v. A term centered at v in A393 has an exterior end and drops out. None of the compass legs or corner axes, multiplied on either side by \(I\) or \(XZ\), can contribute to this coefficient. The mass alone does so, by \([Q,XZ]=-2iYI\). Hence \(O_1=0\). This removes every site of the outer column and proves the claim by induction.

This argument does not rule out extended sums of local densities, operators wrapping a torus, quasilocal charges with tails or a nonlocal change of variables. The projection F itself is global. In A396 the marked fluxes commute with H, since no other active face is a horizontal nearest neighbor and no coarse square generates turns.

**The two sheets cannot be separated by onsite changes of coordinates.** This holds for A393 and A396 even if a quartet may be split between additive factors after the change. Extract each connected two-site coefficient by normalized partial traces, removing the scalar and one-site pieces. No turn contributes because all three legs are traceless. Each hopping has Schmidt rank one, so in a sum of decoupled factors it belongs to one factor. Indeed ranks add for distinct factors with mutually orthogonal traceless leg spaces on both sites. At a vertex the four hopping legs belong to the same factor because their noncommutation graph is connected. They generate the full quartet algebra. Conjugating the y legs by \(XI\) separates \(IX,IY\) from \(ZY,ZX\), recovering \(ZI\) as well. Connectivity now puts a whole sheet in one factor, and one nonzero connected turn joins both sheets. This statement concerns the full microscopic spin Hamiltonian. Its restriction to F is still additive.

## 4. Uniform spectral bound and category

### 4.1 The free comparison

On a fixed sign representative write \(K_m=(i/2)\chi^t A\chi\) with \(\chi_v=(c_v,d_v)\), \(A_{vv}=mE\),
\[
 E=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\qquad
 A_{v,v+e_\mu}=u_{v,\mu}T_\mu,\quad
 T_x=(X+E)/2,\quad T_y=(Z+E)/2
\]
and negative transposes backwards. X and Z here are the two real Pauli matrices. Each directional hopping alone pairs orthogonal lines at each site, so \(\|iA\|\le 2+|m|\) for arbitrary signs. The unrestricted vacuum energy in J units is \(-\mathcal F=-{\rm Tr}|iA|/2\), with an excitation cost \(2\epsilon\) per positive mode of energy \(\epsilon\). In a flat frame
\[
 X_m(k)=iA(k)=-\sin k_x X-(m+\cos k_x+\cos k_y)Y-\sin k_y Z,\quad
 X_{1/2}(k)^2=\lambda(k) I,
\]
\[
 \lambda=9/4+\cos k_x+\cos k_y+2\cos k_x\cos k_y\in[1/4,25/4].         \tag{4}
\]
Let \(\mathcal F_*\) maximize the flat value over twists on a sheet. The needed one-sheet bounds, for any of the four translates of disjoint \(2\times2\) blocks, are
\[
 \mathcal F_*-\mathcal F\ \ge\ 0.2032\,b_{\rm marked},\qquad
 \mathcal F_*-\mathcal F\ \ge\ 0.0508\,b .                         \tag{5}
\]
Here a marked face lies inside a block, b counts all negative faces and \(b_{\rm marked}\) those on marks. The bounds are **alternatives**. The second follows by averaging the first. For any chosen translate we may retain the maximum. This distinction matters for A396.

Here is a derivation and new arithmetic replay of the [A343 comparison](WINDOW_PHYS9.md#2-a343--a-stronger-neutral-gap). Across two opposite half-torus seams, normalize the normal edges in the forward and backward directions to stored signs \(+1,-1\) by sign changes on the far side. Reverse the far half and multiply the matter planes there by \(R=X\) for an x cut or Z for y. Then \(RER=-E,\ R T_\parallel^t R=T_\parallel,\ R T_\perp R=-T_\perp\), where parallel denotes the normal hopping. The two seam blocks use \(T_\parallel R,T_\parallel^t R\), both orthogonal projections. Thus \(s+A\), \(s>0\), has diagonal blocks \(C,D^t\) for the two open halves and off-diagonal blocks \(P,-P\) with P a projection. The Schur formula leaves \(\det(I+V^t U)\) on its range with \(U=P C^{-1}P,\ V=P D^{-1}P\). Its modulus is at most the geometric mean of the corresponding two self determinants by the Gram inequality on columns of \(\binom I U,\binom I V\). The two copies are reflections with positive seam plaquettes. Integrate the log determinant relative to \(s^{2N}\) against \(ds/\pi\), using \(\int_0^\infty\log(1+\epsilon^2/s^2)ds=\pi|\epsilon|\). This gives \(\mathcal F\) no larger than the mean for the two copies. Neither a fixed Wilson handle nor a curved matter gap enters.

With no reward, among maximizers minimize b. A cut through a bad face removes seam defects in the mean, forcing flatness. Next maximize \(\mathcal F+0.2032 b_{\rm marked}\) cutting only between blocks. Both copies of a maximizer maximize. Minimize secondarily the number of unmarked defects plus adjacent disagreements of marked signs. Both costs can only decrease in the mean, strictly on a seam through such a defect or disagreement. The period assumption places both seams between blocks. Hence either all faces are good, or precisely all marks are negative. This last periodic background must lose at least \(0.0508\) per vertex.

For the latter test use a \(2\times4\) magnetic cell, vertical signs positive, horizontal negative at even x and \(y=1,2\bmod4\). Use \(B=-A^2\). The polynomial
\[
 p(z)=\frac52\left(1-\sum_{j=1}^{140}
        \frac{\binom{2j}j}{(2j-1)4^j}(1-4z/25)^j\right)
\]
majorizes \(\sqrt z\) on \([0,25/4]\). On the flat interval the excess is bounded by \(p(0)(24/25)^{141}\). The normalized trace difference of p between flat and marked, less this tail, exceeds \(50872/10^6\). [Independent calculation](scripts/phys13_spectrum.py) uses the Laurent characteristic polynomial of \(2A\), Newton recurrence and Horner evaluation, with no finite-size diagonalization. The [282 exact moments](results/phys13_moments.json) also agree with the earlier vertical-sign walk calculation after constant-term extraction. No path of length at most 280 winds. This proves (5) for every twist.

### 4.2 Projection and allocation of the gap

In the fixed signs there is one bond dimer eigenvector per edge. Projecting \(D_v=+1\) averages over gauge changes. On a connected sheet the only residual test is
\[
 \prod_v D_v=\operatorname{sgn}(\tau_x)\operatorname{sgn}(\tau_y)
         \prod_e u_e\,\prod_v(-ic_v d_v)
\]
by reordering the second and fourth bond modes according to the two step permutations \(\tau_\mu\). Both permutation signs and the flat product of edge signs are positive at these periods. This requires even matter parity per sheet. Orbit averaging is injective at the passing parity. The \(2^{N+1}\) sign orbits and \(2^{N-1}\) matter states per orbit give exactly \(4^N\). Each flat vacuum is even in the atomic limit \(m>2\). Decreasing m to \(1/2\) crosses one complex zero at \((\pi,\pi)\) in the all-periodic sector only, reversing its parity. All three other twists pass. These are independent tests, with no interchange constraint.

The spread of the **unprojected** flat vacua is at most
\[
 w_L=5 L^2(12/13)^L
\]
per sheet, including the sheet of length \(2L\) by monotonicity. Expand \(\sqrt\lambda\) about \(13/4\) with \(|1-4\lambda/13|\le12/13\). All terms below degree L have the same trace on the shifted grids by (4) and the absolute binomial weights of positive orders sum to one. Thus the three or nine passing states are within \(2w_L<1/20000\) of the common lower reference \(E_*=-\sum\mathcal F_*\) in J units. Any additional flat occupation costs at least 1.

In the direct models, \(-2n_p\le V_p\le2n_p\). This bound holds as a form on **all** states even though neighboring fluxes need not be conserved. Thus for A392 and A393 every nonflat vector pays at least \(2(0.0508-2|g|/J)\) above \(E_*\) on the orthogonal complement of F, since fluxes have even parity on each torus. At \(1/40\) this is \(0.0016\), and at \(1/48\) it exceeds \(0.01826\). Subtract \(2w_L\). This proves the claimed gaps.

For A396 let \(h=b_{\rm marked},\,b\) count the fine sheet only. Its lower cost is
\[
 \max(0.2032 h,0.0508 b)-2|g| h/J .                              \tag{6}
\]

One cannot add the marked and unmarked rewards or assume h is even. Instead use the coarse layer as well. Each marked \(n_p\) commutes with H. In a sector with \(h\ge1\) assign to each enabled p the coarse plaquette q immediately southwest of its center. These q's are distinct. By (5) the coarse sheet pays \(c=0.0508\) times the sum of these \(n'_q\). If \(h=1\) it pays \(c=0.1016\) for the single test, by even total coarse flux. The involution \(A_pT_p\) exchanges \(n'_q=0,1\). The two-by-two lower bound on \(c n'_q+2(g/J) A_pT_p\) therefore yields
\[
 (H/J-E_*)|_h\ \ge\
 h\left[0.2032+c/2-\sqrt{(c/2)^2+4(g/J)^2}\right].                \tag{7}
\]
Here we used the first reward for the fine layer. No commutation between different two-by-two comparisons is necessary. It suffices to test \(h=1,2\). At \(h=0\) any curvature costs at least \(0.1016\) by the second reward. Subtracting \(2w_L\), (7) gives gaps **above \(0.0475J\) through \(1/10\)** and **above \(0.0097J\) through \(1/9\)**. The [rational checks](results/phys13_spectrum.log) square only positive thresholds.

### 4.3 Phase

With \((2\pi i)^{-1}\int{\rm tr}\,P\,dP\wedge dP\) on the negative eigenspace of (4), orient both sheets by their positive steps. The projector is \((1+\widehat v\cdot\sigma)/2\) with \(v=(\sin k_x,m+\cos k_x+\cos k_y,\sin k_y)\). The preimages of the positive second pole have local degrees \(-1,+1,+1\). This gives index +1. The sign constraint implements independent gauge projections on the two sheets. The rotation identifying a gauged fermion parity with the bond dimers is unchanged from [A234 §7](FLAGSHIP_PHYS.md). In brief, add a link spin with Gauss generator \(D_v\prod_{e\ni v}\ell^x_e\), replace u in the moving hopping by \(\ell^z\) and pin \(u_e\ell^z_e=1\) with strength \(2J\). A wrong dimer can be flipped by \(\ell^x_e\), gaining \(4J\) at hopping cost at most \(2J\). The commuting quarter rotations between \(\ell^x_e\) and \(u_e\ell^z_e\) preserve Gauss, exchange the pins and map the hopping sign to u times the pinned bit. They restore \(D_v=1\) after removing the product bits. The added dimer band has Chern number zero.

An isolated pair of parity fluxes has a bounded separation cost. For instance expand \(\sqrt{-A^2}\) about \(25/4\). Outside a distance \(8j\) from a flux, through degree j below the winding scale, the diagonal moments of \(I+4A^2/25\) agree with a flat patch and the jth moment is at most \((24/25)^j\). Higher diagonal moments are smaller by positivity and contraction. The resulting exponential tails sum to a constant per defect and an exponentially small winding correction. The residual parity costs at most one occupation per sheet. The same patch comparison gives local indistinguishability of flat vacua via Wick contractions. Cuts are ordinary parity cuts.

I use [Kitaev, §§7–10, (56)–(58) and Table 1](refs/r2_kitaev.txt) for deconfined parity gauging, including the bulk–edge identification. The fermion has twist −1 and the vortex twist is \(e^{i\pi/8}\), with \(\sigma^2=1+\psi\). Each unprojected chiral real edge has \(c_-=1/2\). Finite parity projection leaves its even stress tensor and its central term unchanged. The absolute charges stated above use this input as well as the gapped deformation to (1). Purely categorical data would only fix the charge modulo eight. The complete [single](results/phys13_single.spec.json) and [product](results/phys13_pair.spec.json) N/F/R data have [PROVED frozen receipts](results/phys13_category.log). This checks coordinates, independently of physical emergence. Along the linear path turning off g the band remains separated by the same estimates. Local spectral flow [Bachmann–Michalakis–Nachtergaele–Sims, §§2,4](refs/r3_1102.0842.txt) applies by finite site dimension, bounded finite-range smooth interactions and a size-independent gap. Equivalently here even the ground projectors are unchanged. This identifies the phase to the usual Kitaev standard. The proof does not reconstruct a braided category from the infinite-plane spin net.

## 5. An exact obstruction from one vacuum

This result is about the *operator*, beyond retaining a particular ground state. No gap hypothesis enters it. It distinguishes a true interacting effective Hamiltonian in the clean block from interactions which require local curvature. It will not apply to an arbitrary quasi-local change of the vacuum.

**Theorem 1.** Take q independent copies of (1) at \(m=1/2\), with equal periods L and primitive square steps, using the same cell indices for displaced layers. Use any one passing product vacuum with specified Wilson signs. Let Y be any Hermitian sum of operators inside translates of a square of max radius r in these coordinates. Coefficients may be site dependent and may depend on L. Take \(s=4r+8\) and, for definiteness, \(L>8(2s+2)+2\), with \(4\mid L\). If this one vacuum is an eigenvector of Y, then

1. Y has no matrix elements from the whole all-flat space F to its orthogonal complement, including from excited matter states.
2. On every flat handle assignment, after gauge fixing with the appropriate twisted boundary conditions, Y is a scalar plus a translation-invariant **quadratic** Majorana Hamiltonian on each layer separately. The local coefficients are common to all handle assignments. Its one-body symbol commutes with \(X_{1/2}(k)\). No irreducible quartic or higher term remains there.
3. At spin support at most two, Y contains no connected interlayer term. At support at most three, the entire interlayer part is a sum of
\[
       L_b\left(U_{ij}-U_{ij}W_p\right)                           \tag{8}
\]
where \(L_b\) is a traceless one-site Pauli on a different sheet and \(U_{ij}\) is the product of the corner axes on two distinct corners of p. The second summand is just the complementary pair with its physical sign. There are three partitions per square. Conversely these differences all annihilate F. Statement 3 is an algebraic span. Only allowed physical forms in it are proposed as contacts.

An isolated band equal to the passing product vacua consequently has the product order. Also, if the quadratic dispersion stays in its initial sign sectors and curvature remains separated along a finite path, there is no room on that path for intrinsic permutation fluxes. Theorem 1 by itself allows level crossings with other sectors, including a new ground state if the old vacuum is merely an eigenvector. It does not infer a gap from the covariance kernel.

### 5.1 A local test, including flux-changing sums

Expand into physical Pauli monomials, using the even Majorana algebra modulo the local D's. Each monomial has a definite set \(\Delta\) of changed elementary fluxes. For any **nonempty** \(\Delta\), all contributions to \(Y_\Delta\) lie in one box of radius at most \(2r+2\) about a changed face. The outputs on the specified vacuum have mutually orthogonal flux assignments. Thus \(Y_\Delta\) kills that vacuum. The positive operator \(Y_\Delta^\dagger Y_\Delta\) has zero syndrome.

For any zero-syndrome monomial in a contractible box the sign changes are a gradient. Indeed integrate the changes on the box and its collar, choosing potential zero on the connected exterior. Multiply by the corresponding D's. Then every bond dimer occurs on both ends or neither. Replacing these pairs by their fixed signs leaves an even polynomial per sheet in the two real matter components, within radius s. In straight local frames it is independent of the exterior signs. The operation on this algebra respects adjoints and products, as one also sees by taking the fixed-sign matrix element on the physical gauge orbit. Only the global parity restriction remains. Near a seam it is equivalent to working on the lifted box with signed-periodic matter.

The reduced density matrix of the chosen free matter vacuum is **faithful** on every such local matter box. For a pure Gaussian state the restricted covariance gives a product of two-level density matrices in its real normal planes. A zero eigenvalue requires a pure mode, equivalently a nonzero vector supported in the box in the positive or negative spectral space of X. The latter equivalence follows by equality in the compression bound of an orthogonal projector. The vector would have a two-component Laurent-polynomial Fourier transform f of radius at most s after removing a phase. On the momentum grid this gives, componentwise,
\[
             ((X f)_i)^2=\lambda f_i^2.
\]
After clearing negative powers, the degree in each variable is at most \(4s+2<L\), so the identity holds as Laurent polynomials by grid interpolation. But \(\lambda\) is nonsquare in \(\mathbb C(x,y)\), as proved below. Thus \(f=0\). This argument is for the full local CAR algebra in a passing Gaussian vector. The residual global parity does not restrict the local density matrix further. Different layers give a product of faithful local densities.

Apply faithfulness to the positive square in the preceding paragraph. For clarity, even if one works only on the global parity subspace, a local even positive element there is positive on the whole local algebra since either parity can be supplied outside the box. Its zero expectation makes it identically zero there. Straightening the same box in any other flat vacuum or excited matter state gives the same result. Hence \(Y_\Delta F=0\) for all nonempty syndromes. This proves part 1. It also handles cancellations between different summands of Y, with no termwise eigenstate assumption.

### 5.2 Algebra of the square dispersion

Write \(x=e^{ik_x},y=e^{ik_y}, c(x)=(x+x^{-1})/2\). Equation (4) reads
\[
 \lambda=9/4+c(x)+c(y)+2c(x)c(y).
\]
The quadratic \(y\lambda\) in y is primitive over \(\mathbb C[x^{\pm1}]\) and its discriminant is
\[
 (5/4-c(x))(13/4+3c(x))
 =-\frac{(x-2)(2x-1)(2x+3)(3x+2)}{16x^2}.                         \tag{9}
\]
It has four simple zeros. Hence \(\lambda\) is irreducible in the Laurent ring, in particular nonsquare in the fraction field. For any nonzero complex a,b, the pullback \(\lambda(a/x,b/y)\) is irreducible too. Association requires the same monomial shift by equality of the two supports. The constant coefficient fixes the scalar and the coefficients of \(x^{-1},y^{-1}\) force \(a=b=1\). Except in that case the two square roots admit **independent** sign changes over the rational function field, by odd valuation at each prime. [Exact identities](results/phys13_rigidity.log).

### 5.3 Why all many-particle vertices vanish

Restrict the zero-syndrome sum to flat frames. Collect its real-space coefficients in the ordinary antisymmetrized Clifford basis, eliminating repeated coordinates first. No translation symmetry is required. Let d be its largest remaining degree, even separately on each sheet. The same finite-range polynomial can be used on the whole matter Fock space before restricting global parity. At fixed d its pure d-creation amplitude on the free vacuum receives nothing from lower ranks or contractions. It must vanish. All excitations in that amplitude satisfy the physical parity tests.

In detail, label the d slots by layers and momenta \(k_j\) on their respective twisted grids. Write \(k_d=Q_{\rm tot}-\sum_{j<d}k_j\). The total is on the **ordinary** reciprocal grid by evenness per layer. At fixed total the Fourier tensor \(T\) before band projection is Laurent in each of the first \(d-1\) momenta, with coordinate exponents bounded in magnitude by \(2s\). Anchor the local coefficient at its last slot and Fourier transform its location at \(Q_{\rm tot}\). Only relative displacements occur in the other variables. Lifting each small cluster before transforming incorporates the fixed seam signs. This works even for a single impurity. Antisymmetrize also when the layer labels coincide.

For each slot the creation component of a real field is a rank-one spectral projection in that momentum, up to the choice of row versus column conventions. Thus the tensor after applying those projections is zero on the product grid. This statement includes coincident labels by antisymmetry. One can use \(P_-(k)=(I-X(k)/\sqrt\lambda)/2\) on the field columns and hence its transpose on coefficient slots. Multiplying through by the square roots gives factors of the form \(\sqrt\lambda I\pm X\) or their transposes. Reversing a square-root sign interchanges the complementary projections up to nonzero scalar.

For \(d\ge4\) freeze all the independent slots except slot 1. The momentum pair \(1,d\) has fixed sum \(p=Q_{\rm tot}-\sum_{2\le j<d}k_j\). First take \(p\ne0\) modulo the full reciprocal period. The two varying radicals are those of (9) with \(a=e^{ip_x}, b=e^{ip_y}\). For each tensor entry of the cleared expression take the product over the four sign choices. It is Laurent of radius at most \(4(2s+2)\) in each variable of \(k_1\). Indeed each of the two matrices or radicals costs at most one unit of radius per occurrence after reducing even powers by \(\lambda\). One factor vanishes on the grid, so the product is identically zero by the length bound. As a field norm this forces the original expression to vanish identically. Independent sign changes and summing complementary projections now **remove both projections** from slots 1 and d.

For slot 2, with all other independent slots held fixed, at most one grid point was excluded by \(p=0\). Only its own radical remains variable. The two-sign norm has radius at most \(2(2s+1)\), and the grid with one point omitted still interpolates it, even discarding a whole row. Strip that projection as well. Continue one slot at a time with no exclusion. This proves \(T=0\) everywhere, for each total and layer assignment. Fourier inversion removes the real-space top degree. Iterate down to two. The interpolation bound is independent of d.

At \(d=2\) the two slots must be on the same sheet. For every nonzero total the first two-radical argument already finishes the proof. At zero total only the ordinary quadratic condition remains. No pair creation and Hermiticity imply no pair annihilation. Equivalently the one-body matrix preserves the positive and negative spaces, by \(X(-k)^t=-X(k)\). Hence it commutes with X. The commutator is Laurent and interpolation again makes the identity exact. This proves part 2, including translation invariance. In particular a position-dependent quadratic coefficient surviving at nonzero total has been excluded, even if it was arranged to act only on excited states. Fourier inversion determines actual local displacements uniquely at this period. Thus the same local identities hold after changing the handles. The principal limitation is strict finite range. A spectral projector with infinite tails can itself select a sign of the square root.

### 5.4 Physical weight and perturbative order

A product of W's is supported on the vertices of the corresponding even subgraph of bond edges. Two incident edges give a nontrivial bond bilinear and four give Q. No such vertex disappears in the local quotient. The smallest nonidentity support is four vertices, necessarily one elementary square on a sufficiently large torus.

The kernel for operators killing **all** flat states is particularly simple. Expand F in its abelian Pauli stabilizer group with one redundant full-sheet product omitted per sheet. Products of a Pauli with F belonging to different stabilizer cosets are Hilbert–Schmidt orthogonal, by the trace. Within a coset they agree up to the known phase. Thus cancellation is possible only within a coset.

At weight at most three any connected intersheet Pauli has at most two nontrivial entries per sheet. If it preserves all faces, it cannot act as a scalar on a touched sheet. Indeed any zero-syndrome monomial reducing to a scalar on a sheet would be a closed edge word after the D correction, hence a product of faces for this contractible support. Its weight is too small. Equivalently, in fixed flat coordinates it is a genuine mixed even-matter tensor if it preserves all signs up to gradients. Part 2 excludes any net mixed tensor. Such terms cannot cancel against single-sheet terms, by the separate Clifford factors or by the trace on each parity space. The nonzero syndromes already vanish by part 1. Therefore the whole intersheet part kills F.

For a cancellation between two such physical Paulis, their product has to be a face stabilizer on at least one layer. Each must then have two entries on that layer on disjoint complementary pairs of corners. The remaining single-site entry must be identical on the other layer. This proves (8) and sharpness at body order three. The [smallest square check](results/phys13_check.log) independently groups all \(15(4\cdot15+6\cdot15^2)=21150\) mixed Pauli columns on four corners and one center by their face cosets. There are 21105 classes, giving the \(3\cdot15=45\) differences. In (2) the central ion is itself dynamic.

For a spin-polynomial perturbation or a finite-order local Schrieffer–Wolff reduction write \(Y(\eta)=\sum_{j=0}^3\eta^jY_j\). If the same passing vacuum is an eigenvector through order three, each coefficient meets Theorem 1 separately. A bounded-range change of frame through that order is allowed before applying the test. It includes finite nested commutators on the returning clusters. Only the **body** corollary requires weight three. Three pair interactions can generate a higher-weight operator. Energy-dependent nonlocal resolvents and a general quasi-local spectral flow need not meet the finite-range hypothesis. For A394 a polarization pair already has a four-creation tensor. The squared wedge of the two opposite-momentum spinors at \((\pi/2,0)\) is \(4/13\), yielding \(16/169\) for two layers before Fourier normalization. This is a symbol witness, with nonzero amplitude on nearby passing grids as well.


### 5.5 Chiral honeycomb and unequal dispersions

**Corollary 1a.** Take q sheets of Kitaev's honeycomb with positive \(J_x,J_y,J_z\) satisfying strict triangle inequalities, and nonzero three-spin coefficient \(\kappa\) of either sign. The parameters may differ by sheet. Use the three oriented length-two paths per sublattice, with the usual opposite circulations. This is the soluble Hamiltonian of [Kitaev (48)–(49)](refs/r2_kitaev.txt), with anisotropic nearest neighbors. There are two spin halves, three bonds and six turns in a cell per sheet. No applied Zeeman field is included. Choose any flat Gaussian vacuum with at least one antiperiodic direction per sheet. Use the common periods, finite range, size bound and one-eigenvector hypothesis of Theorem 1, now on the two-site Bravais cells. Parts 1 and 2 still hold, with each layer's own symbol. Moreover, among Hermitian sums of Pauli words of weight at most three, the **entire** real space passing this test consists of

* one overall scalar,
* per sheet, a multiple of its original Hamiltonian and three uniform sums of oriented length-two paths. In flat coordinates the three extra sums give the identity matrix times \(\sin k_x,\sin k_y,\sin(k_y-k_x)\), respectively, with the same sign on both sublattices for a fixed directed displacement,
* per hexagon, the ten differences \(U-UW_p\), where U takes any three of the six outward Pauli axes of \(W_p\), choosing each unordered partition once.

For radius \(r\ge1\) this space has dimension \(1+q(4+10L^2)\). Its mixed part is zero. Its subspace of operators of weight at most two is just the scalars. This describes possible linear combinations in the full operator algebra. An arbitrary outward triple is not proposed as a natural chirality contact. No global comparison with curved honeycomb backgrounds is needed for this inverse statement.

**Two sign choices in more general bands.** The proof in §§5.1–5.3 only needs a traceless two-mode symbol X per layer with \(X^2=\lambda I\), real Majorana symmetry, a gap at zero in the chosen grids and the same local dimer reduction with separate parities. For these length-two paths X has Laurent radius one in cell coordinates, and \(\lambda\) has radius at most two. It suffices that each \(\lambda\) be a nonunit, squarefree Laurent polynomial, even under simultaneous inversion, with nonzero constant coefficient and no nontrivial multiplicative period. For a pair of such sheets the two polynomials
\[
        \lambda_i(x,y),\qquad \lambda_j(a/x,b/y)
\]
can have equal square class only if associated. Indeed a prime in just one has odd valuation in their ratio. Both supports are centered at the origin, so association requires proportionality. The constant terms fix the factor. Two distinct pairs \((a,b)\) giving proportionality would give a nontrivial period. Thus the two radicals are independent with at most **one** exceptional pair sum, possibly different from zero for different layers. Omit this point in the slot-2 interpolation of §5.3. For degree two both slots are on the same sheet and the exception is precisely zero. A radical costs one unit of radius per occurrence after taking the norm, since its square costs at most two. The size estimate in Theorem 1 still works. On a honeycomb, a local monomial has its gradient correction on the same cells and a bounded collar, leaving an even number of matter modes per sheet. This gives the same faithful-box argument with the two real components now at different sublattice sites.

This argument also extends the square inverse result to unequal real \(m\ne0,\pm2\), with the same caveat about passing vacua. In fact
\[
 \lambda_m=m^2+2+2m(c(x)+c(y))+2c(x)c(y).
\]
The discriminant of \(y\lambda_m\) as a quadratic in y has constant term \(m^4+4\) as a polynomial in \(c(x)\). It is thus nonzero as a rational function. Reversing x and y rules out repeated factors depending on x alone. The two first harmonics exclude nontrivial periods. This includes the reducible case \(m^2=2\). Only the half-mass square is used for the numerical constants of the gap proof.

For the honeycomb divide the symbol of (49) by two. Put
\[
 f=J_z+J_x x+J_y y,\quad f^\vee=f(1/x,1/y),\quad
 d=2\kappa(\sin k_x-\sin k_y+\sin(k_y-k_x)),\qquad
 X=\begin{pmatrix}d&if\\-if^\vee&-d\end{pmatrix},\quad
 \lambda=ff^\vee+d^2 .
\]
On the real torus the three sine factors in the product formula for d vanish only on \(x=1,\ y=1\) or \(x=y\). None admits \(f=0\) by strict triangles.

For the physical projection order each cell by A then B, each site by \(b_x,b_y,b_z,c\), and set \(D=b_x b_y b_z c\). Orient dimers from A to B, with the z dimer within the cell. Reordering to three bond dimers and \((-ic_A c_B)\) takes six swaps within the cell, plus the two step permutations of B labels over all cells. Each permutation has sign \((-1)^{L(L-1)}=1\), and the per-cell phase \(i^3(-i)=-1\) cancels over the even number of cells. Thus \(\prod D=(\prod u)\prod(-ic_Ac_B)\) and the flat sign product is positive. The physical parity is even. Start at positive z dimers, turn on the other couplings at \(J_z>J_x+J_y\), then decrease \(J_z\) into the strict triangle region with \(\kappa\ne0\). The only zero on the way occurs at \(x=y=-1\) on the all-periodic grid, with one complex mode reversing parity. Precisely three flat vacua per layer pass. This argument is within the flat sector.

To prove squarefreeness over \(\mathbb C\), homogenize \(y^2\lambda\) to degree four in \(y=u/v\). At \(x=1\) the resulting binary form is
\[
 uv\big((J_z+J_x)v+J_yu\big)\big((J_z+J_x)u+J_yv\big).
\]
Its four roots are distinct, including infinity. The generic discriminant in y is therefore nonzero. Interchange x and y for pure x factors. The support includes \(2e_x,2e_y,2e_x-e_y,2e_y-e_x\), with coefficients \(-\kappa^2,-\kappa^2,2\kappa^2,2\kappa^2\). These exponents generate the whole lattice, excluding any period. This proves parts 1 and 2.

**Complete physical kernel.** A Pauli at a site flips the bond of that color in the dimer frame. If the flux syndrome vanishes, the odd edges form an even graph on the triangular dual. Through three chosen sites that graph is empty or one triangle. In the empty case the only nonscalar word is the two ends of one bond in its color. A triangle is a star about a honeycomb site. Either one of the three flips is at the center and two on the outer vertices, or all three are on the outer vertices. Correct the sign changes by the center Gauss operator. The first case leaves a quadratic between the two outer sites. The second leaves the center and its three neighbors as a genuine quartic. These are the two arrangements of [Kitaev (47)](refs/r2_kitaev.txt). Distinct stars have distinct four-mode supports. A second-neighbor pair has a unique common center since there is no four-cycle. Thus all the quartic coefficients vanish by part 2, and the coefficients of the surviving quadratic words must be translation invariant.

The remaining symbol has off-diagonal entry \(iF\) with support in \(\{1,x,y\}\), and each diagonal is a linear combination of the three sines above. Commutation with X implies \(F f^\vee=F^\vee f\). The linear Laurent polynomial f is irreducible and coprime to its reciprocal since the triangles of exponents cannot be translated into one another. Hence \(f\mid F\), and the allowed support forces \(F=\rho f\) for a real constant \(\rho\), including zero. Subtract \(\rho X\). The remaining diagonals must agree, giving precisely the three additional sums. Each is realized by ordinary length-two path words with the indicated sign convention in the flat gauge. These sums have no pair creation, so the converse holds. Without three-site terms the nonzero d forces \(\rho=0\) as well.

For all other cancellations apply the face-coset argument of §5.4. A nonempty even bond subgraph of a honeycomb has at least six vertices. Equality requires a single hexagon. At each used vertex its two incident edges give the nontrivial outward Pauli. Consequently any two distinct words of weight at most three agreeing on F up to phase must partition a hexagon into complementary outward triples on **one** sheet. There are \(\binom63/2=10\) differences, all with nonempty syndrome, since three outward bonds do not form a star. Their columns on the spin space are disjoint across partitions and across faces. A mixed term of this weight cannot occur in any such pair. A mixed term with zero syndrome would require at least one bond on each of two sheets, exceeding weight three. This proves the classification and independence, including all inhomogeneous sums.

The [exact check](scripts/phys13_honey.py) gives a rank-five commutation constraint on the nine quadratic coefficients, with minor \(-J_x^4 J_z/8\). It compares the outward-spin syndromes of 23,463 words on a patch of nine cells with the corrected matter supports. On two hexagons the 6,570 nonidentity columns give 6,550 classes and zero mixed differences. These [finite checks](results/phys13_honey.log) supplement the all-period proof.

### 5.6 When perturbative order bounds spin support

**Corollary 1b.** Suppose the fast Hamiltonian is a sum of independent onsite pin energies with unique local minima, leaving the original spins free. Expand through cubic order in one- and two-site perturbations of positive orders. Use the normalized Hermitian effective operator on the original spins, with no further change of coordinates on them. At degree two its terms touch at most two original spins and at degree three at most three. Consequently, if the truncation preserves one specified passing honeycomb product vacuum as an eigenvector, **no interlayer coupling survives through the cubic truncation**. If this is imposed coefficient by coefficient, both lower orders are scalar. For the square parent the first possible interlayer terms are precisely in the span (8) at cubic order. At a single parameter value the conclusion concerns the summed operator only.

To see the support bound, shift the fast ground energy to zero, call the ground projector P, and take S the reduced positive inverse on its complement. For a linear perturbation V the second and third coefficients are
\[
 -PVSVP,\qquad PVSVSVP-\tfrac12\{PVS^2VP,PVP\}.
\]
Each virtual path excites at least one pin and returns. At degree two both operations share a pin. At degree three a disconnected component acting only once must preserve the pin vacuum on that component. It can appear only in the middle of the first cubic term. There the two denominators are equal since the energies are onsite and additive. The folded anticommutator cancels it exactly. The remaining connected graph has at most four sites including at least one pin. Terms of higher bare order only reduce the number of contacts available. This argument also covers a pair acting on two pins. The [three-mediator calculation](results/phys13_virtual.log) gives an instance of the cancellation.

The same support argument need not apply to a three-site microscopic perturbation, entangled fast ground space, energy-dependent slow resolvent or identification that spreads a site. In A397 the cubic matched turns attain the square cancellation, but the accompanying hopping renormalization changes the Gaussian vacuum. The whole polynomial there has a flat vacuum at its **shifted** mass. The eigenvector condition in Corollary 1b cannot be silently applied to the original half-mass vacuum in that example.

## 6. Arbitrary weak spin perturbations

**Theorem 2 (A395).** Use (1) with up to six independent sheets at \(m=1/2\), or one of the three direct magnets in its stated interval. Work in J units. Write an additional Hermitian perturbation as \(\sum_x Y_x\), one sum per *cell* x, with each \(Y_x\) supported in max radius 10 and \(\sup_x\|Y_x\|\le\epsilon=10^{-180}\). A bound on the sum of the norms at each anchor suffices. Neither flux conservation nor translation invariance nor a fixed eigenvector is required. For all sufficiently large allowed tori the product band has width \(O(L^{-\infty})\) and gap \(>3\cdot10^{-4}\) along the entire straight path. Here \(O(L^{-\infty})\) bounds every inverse power with its own constant. Thus any \(Y_x=\eta Y_{1x}+\eta^2Y_{2x}+\eta^3Y_{3x}\) with \(\sum_{k=1}^3|\eta|^k\sup_x\|Y_{kx}\|\le\epsilon\) stays in the product phase. A bounded remainder is allowed within the same budget. The tiny tolerance is for arbitrary errors. It is separate from the much larger direct windows in §4.

For §7 we also allow onsite product pins with arbitrarily large positive cost, and terms preserving their vacuum and number, subject to the following two checks. After the pure onsite pin Hamiltonian is removed the interaction has radius at most 10 with sum of norms at most 100 per anchor along the path. At the initial point the same band tensored with the pin vacuum satisfies (10) below. Onsite interaction pictures preserve support and norms. This optional extension needs no uniform upper bound on the pin energy for the estimates. Fix all physical ratios when asserting equivalence of phases.

The method generalizes the coordinate test of [A344 §4](WINDOW_PHYS9.md#4-a-local-form-estimate-without-a-localized-band-basis). I give details because stability of a matter Hamiltonian at fixed flat signs would not prove this result. In particular the Hamiltonian to be perturbed may already have the flux-changing terms (3).

### 6.1 Counting violations and comparing local columns

In each free representative put \(X=iA,\ J_c=1_{[1/4,\infty)}(X)\). Let n count occupied modes in this space, summed over the sheets. These are reference operators, covariant under sign changes. Let b now count all negative plaquettes on all sheets and f count excited pin spins. Define \(C=b+n+f\), with \(\Pi=1_{C=0}\). As forms at the initial point,
\[
     H_{\rm in}-E_*\ \ge\ C/2000,\qquad
     0\le (H_{\rm in}-E_*)\Pi\le6 w_L\Pi .                         \tag{10}
\]
For (1) this uses (5) and at least \(1/2\) per counted occupation. The same inequality follows from (3) for the dense interactions, leaving \(0.0008\) per defect even at the endpoint. In A396 reserve 1 percent of each flux bound in the form \(0.000508 b\), then use (7) with the two costs 0.2032 and c both multiplied by 0.99. Its bracket is positive even at \(1/9\), since \((0.99)^2(0.2032)(0.2032+0.0508)>4/81\). This retains the matter occupation cost. Form inequalities add without simultaneous diagonalization. The energy may have additional constants from pin vacua. The kernel of C is precisely the passing band because in flat backgrounds every positive mode is counted.

For the proof only, dilate the physical space isometrically by adding an empty auxiliary complex fermion per real matter coordinate. At fixed signs exchange each \(w^\dagger\chi/\sqrt2\), w in an orthonormal basis of \(J_c\), with the auxiliary annihilator \(a(w)\) by a quarter rotation. The sum of the skew exchange generators is basis independent. This isometry V intertwines the gauge changes by empty-vacuum second quantization of their real sign action on the auxiliaries. Restrict to the enlarged invariant subspace. There is no need to localize a basis of a Chern band.

Test in the box of integer radius \(128\le R\le L/4\) at x that all internal fluxes are positive, all pins are good and all auxiliary coordinates there are empty. Denote its projection by \(P_{xR}\). These projections are nested for fixed x and pass on \(V\Pi\). With \(1_D\) the coordinate indicator of a box, the auxiliary occupation pulls back to the second quantization on the counted modes of \(J_c1_D J_c\). Summing the indicators therefore gives
\[
      \sum_x V^\dagger(1-P_{xR})V\le9R^2 C.                         \tag{11}
\]
Whole cells include every fine site in a coarse cell. For plaquettes one may test all whose anchor lies in the box. This changes no area factor.

Write \(\Omega\) for one fixed passing vacuum. For an arbitrary physical O supported within radius \(R/2\),
\[
 \begin{split}
 \|O V^\dagger P_{xR}\|&\le\|O\Omega\|+e_R\|O\|,\\
 \|\Pi(O-\langle O\rangle_\Omega)\Pi\|&\le2 e_R\|O\|
                          \quad(O=O^\dagger),\\
 e_R&=\min(2,10^8R^2 e^{-R/7000})\le10^{40}R^{-4}.
 \end{split}                                                       \tag{12}
\]
The exponential version will be used at the system scale. Here are the estimates.

* On a clean patch straighten all signs. Set \(n_0=\lfloor R/8\rfloor\) and let \(P_*\) be the flat positive spectral projection with the reference twists placed outside. For an interior coordinate i through radius \(R/2+10\), polynomial columns through degree \(2n_0\) agree with flat ones. The spectral weight of the interval \(|s|<3/8\) for \(X\) on that coordinate is at most \((384/391)^{n_0}\). Indeed compare the \(n_0\)th moment of \(1-4X^2/25\) with its flat bound \((24/25)^{n_0}\). On the remaining spectrum approximate the step at \(1/4\) by the binomial probability of strictly more than \(11n_0/20\) successes at probability \((s+5/2)/5\). The distance in probability is at least \(1/40\), so the Hoeffding error is at most \(e^{-n_0/800}\). This polynomial is bounded by one. Thus \(\|(J_c-P_*)e_i\|\le3e^{-n_0/800}\), and the flat column outside the tested box has norm at most \(e^{-n_0/800}\). No curved-field matter gap is assumed.
* To estimate the first norm in (12), compress \(O^\dagger O\) on passing inputs. At fixed exterior labels, two interior labels connected by the probe with both patches flat differ by a gauge gradient supported inside the probe box plus a collar. Fix one representative and average the interior changes on it with normalization \(1/\sqrt{|G_{\rm int}|}\). This is an isometry since the group with fixed exterior acts freely. In the compression a monomial must restore the dimer signs after one of these changes. Contracting the dimers and the pinned product states leaves an even local matter operator B, \(0\le B\le\|O\|^2\). This norm follows by compressing the **whole** positive operator with the isometry, with exterior parity relaxed. An unchanged exterior and a filled rectangular collar suffice to fix gradients, as in §5.1. All coordinates used are within \(R/2+10\). The same operator in straight frames has expectation \(\|O\Omega\|^2\) on the flat reference. Distinct exterior orbits give orthogonal blocks. The enlarged average includes the corresponding auxiliary sign changes, which preserve emptiness. Thus the inputs in these representatives have the form \(V_u^\dagger\xi_u\) with tested local auxiliaries empty, and \(\sum_u\|\xi_u\|^2\le1\).
* The norm of \(B^{1/2} V_u^\dagger\xi_u\) is at most the norm obtained by extending the square root by the exchange unitary on matter and auxiliaries and dropping the final empty-space projection. In that frame the counted part of \(\chi_i\) is \(\sqrt2(a(J_c e_i)+a^\dagger(J_c e_i))\) up to choice of rotation orientation, and the unexchanged part has norm \(\|(1-J_c-\overline J_c)e_i\|\). Compare with \(P_* e_i\) on the empty interior and a fresh empty copy outside. These latter fields form an orthonormal real Clifford frame since \(P_*+\overline P_*=1\). Their correlations are precisely the reference vacuum's. The column bounds above cost less than \(40e^{-R/7000}\) per field. There are at most \(108R^2\) columns. For real orthonormal frames U and W the polar factor of \(WU^t+(1-WW^t)(1-UU^t)\) takes U to W. Its distance from identity in trace norm is at most six times the column error sum, by subtracting identity before taking the polar factor and bounding singular-value deviations. When the error sum is below \(1/16\), the skew logarithm costs at most twice this bound. Lifting the resulting plane rotations to Fock space and conjugating a bounded operator costs at most 24 times the column sum times its norm. Otherwise the trivial estimate applies with the displayed envelope. This comparison avoids an exponential cost in the number of sites.
* For the scalar comparison on exact band states the exchange is isometric on its image and the expectation estimate applies directly. Alternatively the different handles do not mix under a local probe and the same column comparison applies separately to all of them. This proves (12). The polynomial envelope uses \(e^u\ge u^6/6!\).

### 6.2 Local spectral flow with an explicit smallness test

For completeness the following deliberately coarse estimates use ordinary spin propagation. They allow perturbations changing **any** signs. The [integer and rational bounds](scripts/phys13_bounds.py) give a reproducible choice of constants.

On an initial path segment with gap at least \(2\cdot10^{-4}\) above the band, let \(w=10^{-4}\). Use an even smooth autocorrelation h in frequency supported in \([-w,w]\), normalized by \(h(0)=1\). Start with the indicator of \([-w/8,w/8]\), convolve with sixteen probability boxes of half-width \(w/64\) and a smooth even probability bump of radius \(w/16\), and autocorrelate the resulting function f. Its time density p is nonnegative and normalized, proportional to \(|\widehat f|^2\). Plancherel and the bounds \(\|f\|_2\ge\sqrt w/4\), \(\|f^{(j)}\|_2\le(\sqrt w/2)(64/w)^j\) through 16 give absolute moments \(t_k\le4\cdot10^{6k}\) through 32, by interpolation. The derivative estimate differentiates a different box each time. Moments of all higher orders are finite.

Use \(F_H=h({\rm ad}_H)\), \(Q_H=(1-h({\rm ad}_H))/(i\,{\rm ad}_H)\) with zero quotient at zero. The latter time kernel has kth absolute moment at most \(t_{k+1}/(k+1)\) by taking the primitive of delta minus p. For \(H(u)=H_{\rm in}+uY\) solve \(U'=-iQ_{H(u)}(Y)U\) from the identity. Then
\[
       (U^\dagger H U)'=\sum_x U^\dagger F_{H(u)}(Y_x)U .           \tag{13}
\]
Every summand commutes with the **initial** band projector. Indeed h vanishes between the two spectral sets and the off-block matrix elements of the generator transport the spectral projection, including at internal degeneracies.

Here are details of the localization cost. For time evolution by H, a radius-10 probe A has conditional-expectation error at radius r bounded by
\[
 \|A\|\min(2,1000\exp[10^9|t|-(r-10)/20]).
\]
Use the usual iterated-commutator Lieb–Robinson bound, summing paths with kernel \(M_{ij}=\sum_{Z\ni i,j}\|\Phi_Z\|\) and exponential weight \(e^{d(i,j)/20}\) in max distance on cells. The weighted row sum times two is at most \(2\cdot100\cdot441^2 e<10^9\), since each term has at most 441 cells, diameter 20 and at most 441 possible centers meeting i. The source has at most 441 cells. Starting with the overlap indicator, the iterated bound sums \((2|t|)^k M^k/k!\) over source and target sites. Taking a supremum over all exterior unitaries gives the conditional-expectation bound by twirling. The same bound holds with a time-dependent onsite interaction picture, bounding each remaining interaction uniformly.

Localize at radius \(r_t=\lceil300+2\cdot10^{10}|t|\rceil\) and then telescope increments of 20. The first norm costs one in units of \(\|A\|\), the jth increment at most \(e^{-j}\). Integrating these positive majorants against either kernel gives a common measure on radii R, with kth moment in \(1+R\) at most
\[
                M_k\epsilon,\qquad M_k=10^{12+19k}\quad(0\le k\le8).
\]
Indeed expand \((302+20j+2\cdot10^{10}|t|)^k\) using \(e^{-1}<3/8\) and \(\sum j^\ell(3/8)^j\le\ell!(8/5)^{\ell+1}\) with \(0^0=1\). A common majorant matters when different anchors have different probes.

For the u evolution pulling back a filtered probe, the generator row sum with weight \((1+d)^4\) is at most \(9^2\,16 M_8\epsilon<1/10\). Count both the possible centers and the size of each ball by \(9(1+R)^2\). For a filtered source first discard radii \(R>r/2\) at twice the tail cost. On the rest the same commutator series for the pullback costs \(2e^{1/5}9(1+R)^2\,16/(1+r)^4\) per norm. Thus each term of (13) has norm at most \(\epsilon\) and localization error
\[
                      T(r)\le10^{95}\epsilon(1+r)^{-4}.              \tag{14}
\]
It also has \(T(r)=O(\epsilon(1+r)^{-\infty})\) uniformly, by using higher moments and finite higher weighted row sums. Those row sums may be large but the path time is at most one.

### 6.3 Closing the gap estimate

Subtract from each pulled source its expectation in \(\Omega\), calling the centered result \(Z_x\). By (12), (14) and commutation with \(\Pi\), \(\|Z_x\Pi\|\le B_L=O(\epsilon L^{-\infty})\) by truncating at radius \(\lfloor L/16\rfloor\) in a box of radius \(\lfloor L/4\rfloor\). For \(128\le R\le L/4\) a second truncation at \(\lfloor R/2\rfloor\) gives
\[
 \|V Z_x V^\dagger P_{xR}\|
   \le B_L+2T(\lfloor R/2\rfloor)+2\epsilon e_R
   \le B_L+10^{97}\epsilon R^{-4}.                                \tag{15}
\]
Start with the sandwich of \(V Z_x V^\dagger\) by \(1-P_{x,128}\). Increase the radius by factors two up to a last value in \((L/8,L/4]\). A difference of successive sandwiches is supported on the larger failure subspace by nesting, with norm at most twice (15) at the previous radius. The initial sandwich costs \(2\epsilon\). Sum the decaying part in relative form using (11) and \(\sum_{j\ge0}4^{-j}=4/3\). Charge the \(B_L\) part in operator norm at **every** scale, and the final unsandwiched residual by twice the original superpolynomial column estimate at the last radius. This costs \(O(L^2\log L)O(\epsilon L^{-\infty})\). Consequently the integrated change apart from a scalar is bounded above and below by
\[
        \pm\left(10^{102}\epsilon C+O(\epsilon L^{-\infty})I\right). \tag{16}
\]
Equation (10) and the min–max principle give width at most \(6w_L+O(\epsilon L^{-\infty})\) and gap at least \(1/2000-10^{102}\epsilon-6w_L-O(\epsilon L^{-\infty})\), which exceeds \(3\cdot10^{-4}\) at sufficiently large L. This improves the bootstrap and proves the full-path claim by continuity. The estimate is on the unrestricted spin space. No stability theorem for a frustration-free reference or a gap in every curved sign assignment was used.

**Scope beyond this square lattice.** The same qualitative argument works with a fixed number of real modes per cell, independent local parity gauge fields with ordinary dimer reduction on disks, finite propagation of the reference one-body matrix, a uniform flat matter gap, superpolynomially narrow passing flat band and a uniform lower form \(a(b+n+f)\) above the reference, \(a>0\). Count modes above a fixed cutoff strictly inside the flat gap, and require that zero count and zero failures give exactly that band. In (12) use the actual norm and gap to choose the binomial threshold, strip width and collar. The same proof gives exponential column accuracy and finite constants in (16) at any fixed finite range. The product conclusion requires the independent deconfined parity identification at the start. Neither general finite non-Abelian connections nor extra free spins with size-extensive zero energy satisfy these hypotheses automatically.

## 7. A397 · The cubic return using pairs only

Use the two equal-density sheets of A393. For each of the four translated triangles per cell add one quartet m with two internal Pauli labels u,v. Write \(A=C_j,\ B=C_{j+1},\ T=T_p\) for its three matter axes with \(j=0,2\). The letters A and B in this section denote individual endpoint axes. Set
\[
 \begin{split}
 H_f&=\sum_m(2-Z_{u_m}-Z_{v_m}),\\
 V&=\sum_m(X_{u_m} A+X_{v_m} B),\qquad
 R=\sum_m(X_{u_m}X_{v_m}+Y_{u_m}Y_{v_m})T,\\
 H_{\rm ph}&=D H_f+t(K+V+R),\qquad \eta=t/D>0.                    \tag{17}
 \end{split}
\]
The two Pauli letters on a mediator in R are **one physical quartet axis** for each summand. There is no product with a second matter axis on that bond. Physically the sum gives an equal-phase transition between \(|01\rangle\) and \(|10\rangle\) with the same strength t per axis as V. It vanishes on \(|00\rangle,|11\rangle\). Use the same addressed forces as in §1. Counting each force, (17) has 4 original compass products, 8 flip contacts and 8 transfer contacts on 16 geometric pairs, plus 8 pin fields and two mass fields. The [literal list](results/phys13_virtual.json) resolves the two diagonal compass terms further. Only the magnitudes \(D,t,t/2\) enter, apart from an energy offset.

### 7.1 Exact return on a triangle

Project onto the tensor product of \(|00\rangle\) at the mediators. In D units the intermediate one-flip energy is 2. The first return is \(\eta K\), and a second-order return is \(-(A^2+B^2)/2=-1\) per mediator, in units \(\eta^2\). Both orders of the transfer have coefficient \(2/(2\cdot2)=1/2\), giving \(A T B\). R has no vacuum matrix element. For a general direct matter word W the cubic insertion with external flip axis C contributes
\[
               \tfrac14 C W C-\tfrac18\{C^2,W\}
                       =-\tfrac18[C,[C,W]].                        \tag{18}
\]
The two halves of the subtraction are essential. They follow by normalizing the graph of the low space, whose first-order complement column is minus the inverse excited energy times the flip. Disjoint insertions cancel. Two different mediators cannot both return using just three operations, since each touched pin requires two vacuum transitions. [The symbolic calculation](scripts/phys13_virtual.py) also enumerates every ordered word on one, two and three mediators with an extra noncommuting W.

Every mass commutes with the four C's. For a directional hopping there are exactly two anticommuting corner axes on either endpoint. This remains true on both terms of a rotated axis. Thus (18) sums to \(-2 K_{\rm hop}\) for \(K_{\rm hop}=K-\sum Q/2\). The full polynomial through cubic order is
\[
 \boxed{\quad H_{\rm eff}^{[3]}/t=-4N\eta+
       \tfrac12\sum Q+(1-2\eta^2)K_{\rm hop}+
            \eta^2 \sum_p V_p,\qquad N=L^2 .\quad}                 \tag{19}
\]
This is a local effective expansion on returning clusters. It does not assume a volume-independent isolation of the entire spin manifold at \(t=0\).

For (19) alone let \(e=1-2\eta^2,\ m=1/(2e)\). Through \(\eta=1/10\) one has \(e\ge49/50,\ 0\le m-1/2\le1/98\). The same reflection gives a periodic comparison, losing at most \(2|m-1/2|\) per vertex by the trace norm triangle inequality on the two configurations. Consequently each flux costs at least
\[
             e(0.050872-2|m-1/2|)-2\eta^2>0.0098
\]
in t units. The mass change leaves the parity count unchanged. The flat squared dispersion stays in \([1/4,7]\) by evaluating the four corners. Expanding about \(29/8\) gives the two-sheet spread at most \(12 L^2(27/29)^L\). At \(L\ge 400\), \(4\mid L\), the gap of the **truncation** exceeds \(0.019t\). This proves a window for the interacting polynomial, without inferring a physical remainder at that ratio.

### 7.2 An actual microscopic interval

Here is a separate, deliberately small interval for (17), independent of treating the truncation as exact. A single local rotation suffices because the leading K is already gapped. In t units use
\[
        H_{\rm in}=\eta^{-1}H_f+K+R .
\]
R preserves the number of excited spins at each pin and costs at most 2 per such excitation. It vanishes on the pin vacuum. The relative inequality (10) holds by \(2/\eta-2\ge1\) in the interval below. Turning R off preserves the bound and band. Its noncommutativity with the spin fluxes at failed pins is allowed.

Use four successive layers of rotations \(e^{-i\eta Y_{u_m} A/2}\), \(e^{-i\eta Y_{v_m} B/2}\), sorted by the four geometrical corner labels. Within a layer the contacts are disjoint because each vertex occurs once in that corner role. Denote their product by U. The derivative of \(U H_f U^\dagger\) at zero is \(-V\). Therefore
\[
       U (H_{\rm ph}/t) U^\dagger=H_{\rm in}+\sum_x E_x,\qquad
       {\rm rad}(E_x)\le10,\qquad \|E_x\|\le10^{10}\eta .
\]
To see the constants, each contact has cell diameter at most two, and a full cone of a radius-one term after four layers lies in radius nine. Each derivative of a conjugation costs one norm per half-angle generator. There is at most one contact per cell per sheet per corner label. Thus a derivative costs at most \(M=8\cdot441\) using four layers and both sheets within radius ten. An original anchor has eight unit pin fields after dropping constants, and at most 40 units of other interactions. Taylor's bound after cancellation gives \( (8M^2+40M)\eta<10^{10}\eta\), using unitary norm preservation throughout. First-order terms from the pin derivative may be assigned to the same anchors as V, or canceled after summing the finite-range expansions. The remaining reference interaction away from the pure onsite Hamiltonian costs less than 40 at any anchor.

At each fixed \(0<\eta\le10^{-190}\) and all sufficiently large allowed L, Theorem 2 applies to this last remainder. The microscopic gap above nine states exceeds \(0.0003t\) with superpolynomially small width in t units. This is R1 for the product phase. The pair mechanism produces its particular flux-changing interaction at K=3. The leading order of the phase itself is one. The condition \(10^{-190}\) is an extremely wasteful proof threshold. It is not a moderate O(1) ratio, and I **do not count A397 as a new strict-P success at its certified microscopic point**. The spin Hamiltonian can be drawn and tested at \(1/10\). The remaining step there is a uniform band estimate including the discarded interactions.

## 8. Limits and replay

**Why the proposed escapes do not follow.** In \(\mathcal I_3\boxtimes\mathcal I_{\pm1}\) the two pairs of dimension-\(\sqrt2\) simples have twist exponents \(\{3,11\}\) and \(\{1,9\}\) or \(\{15,7\}\) modulo 16. A braided unitary interchange is impossible even with the partner fermion attached. In Yao–Lee a three-cycle rotates three real modes of a **single** local parity gauge. There are no three independent copies to permute. For three actual identical parity-projected Ising layers, a faithful anomaly-free ordinary \(\mathbb Z_3\) gauging would instead have dimension \(4^3 3^2=576\). In general all defect components have equal global dimension and equivariantization multiplies once more by the group order [proof](BARRIER.md). Permutation gauging of these inputs may escape products but cannot yield L2. There is no new gauging in (2).

A statement for **all** orders \(\le3\) from **all** degenerate or gapless parents would have no such justification. For example, a tensor factor with zero unperturbed energy can carry an arbitrary first-order Hamiltonian. Even within this program [A266](FLAGSHIP_PHYS3.md#8-a266--second-order-for-a-fixed-drive-fraction) has a macroscopically degenerate starting block and selection of an exchange gauge field. Theorems 1 and 2 address different hypotheses. The first is finite-range algebra at arbitrary strength and does not guarantee that an eigenstate stays lowest. The second permits a changed vacuum and changing all the signs, with a smallness condition and no unresolved extensive fast degeneracy. Neither follows merely from rational input numbers or weak integrality. The next genuine escape must evade these hypotheses, for example by selecting additional degrees of freedom from a degenerate manifold or by passing through a gap closing. A positive result would need its own phase proof.

**Checks.** Run from A with the environment set by the runner. The default replay is offline. It uses the frozen verifier and never modifies the checkout.

~~~sh
/bin/zsh scripts/phys13_run.zsh
/bin/zsh scripts/phys13_run.zsh audit
shasum -a 256 -c results/phys13_replay.sha256
~~~

| Check | Output |
|---|---|
| Physical presentation, signs and support counts | [Local](results/phys13_local.log) · [ion rows](results/phys13_cell.json) |
| Clifford reader, translated commutants, face relations and both lattice parity signs | [Independent](results/phys13_check.log) |
| Magnetic Laurent recursion, finite-size and marked costs | [Spectrum](results/phys13_spectrum.log) |
| Dispersion primes, norm elimination, polarization pair and loops | [Rigidity](results/phys13_rigidity.log) |
| Chiral honeycomb symbols, physical spin syndromes and two-face cancellations | [Honeycomb](results/phys13_honey.log) |
| Filter, localization and finite-depth count | [Bounds](results/phys13_bounds.log) |
| Normalized cubic graph expansion including disconnected tests | [Virtual](results/phys13_virtual.log) |
| Complete braided coherence and twist traces | [Category](results/phys13_category.log) |
| Saved mathematical outputs, job status, resource caps, literature counts and ledger | [Audit](results/phys13_audit.log) · [16 hashes](results/phys13_replay.sha256) |

The runner measures one job at a time with the interpreter in the supplied environment and \(\texttt{/usr/bin/time -l}\). The Darwin sandbox denies the clock-rate query after child execution. The individual exit files and [in-process resource records](scripts/measure.py) preserve status, elapsed time and peak RSS independently. The checks are exact symbolic or rational calculations. The geometric, infinite-size and category-emergence arguments remain analytic. No numerical spectrum or simulation enters the result.
