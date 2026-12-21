# Referee report on D14 and D17

References D, M and A below denote [FLAGSHIP_D](../D/FLAGSHIP_D.md), [MODEL](../D/MODEL.md) and [FLAGSHIP_A23](../A/FLAGSHIP_A23.md). Line numbers refer to the 641-line D and 324-line M reviewed here. Energies in the comparisons are in units of \(J>0\). I take the [supplied checks](../tools/CHECKS.md) as inputs. For exactness I rely on the operator argument and algebraic certificates in M §§4–5, the first-corner projection and the contact rules in D §2. Numerical residuals alone would not prove exact identities. I do not repeat the listed computations.

## 1. Full-space sectors and body count — SOUND

**D §§1–3, lines 36–115 and 141–172, (6)–(7).** Write \(g_{lr}\) for the unsquared window expression and \(N\) for the number of occupied clock sites of one face. An exact check on the endpoints is
\[
 \sum_{(l,r)} g_{lr}=N-1+R_0 .
\]
Each physical separator contributes \(L+R=1-n\) to the subtractions except for the missing \(R_0\), and the fictitious end subtracts one. Thus the zero conditions imply \(N=1\). Without the left penalty the all-\(R\), empty word with no claims would pass. More locally the internal occupancy of a zero window is \(L_l+R_r-1\). If the left separator is not \(L\), the right must be \(R\) and the interval empty. If the right is not \(R\), the left must be \(L\) and the interval empty. A particle inside an interval requires \(L,R\) on its ends. This also handles consecutive separators, an occupied separator, and the last incomplete group. There is exactly one vacancy pattern per position. On those words \(D_\ell=[t\ge 2\ell+1]\). The three incidences per triangle force free for zero claimants, the indicated role for one, and exclude more.

The *unsquared* charges are conserved on arbitrary words. For ordinary-to-ordinary transfers the internal count is unchanged. Leaving a separator for an ordinary site increments \(L_l\) and the intervening count together, and entering one decrements \(R_r\) and that count together. Between successive separators \(\Delta L_l=1,\ \Delta R_r=-1\). The outside windows see neither change. No move uses \(R_0\). At the first three sites, arrival exchanges \(R\) for the lower occupied level and departure the upper level for \(L\), preserving \(D_\ell\). Only the reservation changes it, in step with the matching role projector. The other two role indicators stay zero on both endpoints. Reverse hops undo these changes. All tests and diagonal terms commute with these charges. This argument imposes no hypothesis on spectator occupations. The commuting diagonal charges have integer eigenvalues. Off their joint zero space at least one positive unit penalty remains, and all other **groups** are positive. Hence every wrong sector costs at least \(J\), including a sector with wrong \(N\) and no separately added number penalty.

For (6), absorb the fictitious constant first. The square of a linear combination of one-site projectors has only scalar, one-site and pair terms. \(D_\ell\) itself is one projector on one separator, since its summands are disjoint. Transfers use a matrix unit on two adjacent clock sites, and reservations one on a single clock site and one triangle. Both have identity data label. In particular a blocked reservation has neither the outgoing matrix element nor its source diagonal. For a controlled step \(u,v\) are on just one site. Writing the two framed involutions as \(A,B\), one has \(V=q(A+iB)\) with \([A,B]=0\), so \(V^\dagger V=I\). Expansion of \(\|\psi_v-r V\psi_u\|^2\) gives the two one-site diagonals once and the two separate clock–data contacts and their adjoints. There is no three-site interaction. Positivity attaches to the sum, with no termwise pair frustration-freeness conclusion.

The literal pattern has 34 separators, 127 full ordinary sites and a shortened last ordinary site. It gives \(68+381+2=451\) positions. Adding six data sites and one triangle gives 168 ququarts and one qutrit. The clock pairs number \(2+31\binom62+\binom52=477\), including the transfers. With three ownership pairs and the listed 370 boundary and 68 exterior contacts counted by distinct pair this is 918. Translation repeats one choice of arrows, corners and role assignments. No coloring is used in the microscopic couplings.

## 2. Transport and shared frames — SOUND

**D lines 36–43, 123–147, 168–197.** Let \(T_i(t)=V_{i,t}\cdots V_{i,1}\). For each \(i,t\) let \(B_{it}\) test the whole local word at \(t\) and the three equalities \(o_\ell=D_\ell\) for that face. Then
\[
 \widehat U_i=I+\sum_t B_{it}\otimes(T_i(t)-I)
\]
is unitary by orthogonality of the clock blocks, including on arbitrary wrong words. The controls are unchanged by the unitaries. Multiplication in any fixed bounded coloring order of the support graph gives the required extension. The degree and diameter of each support are bounded independently of the torus. The extension needs no claims about transport along illegal hops.

The four users of an edge are the two ends of a dual bond and the two third vertices of the incident dual triangles. Five of the six pairs are nearest neighbors. A boundary user therefore excludes **every** other user while acting. Each such neighboring pair has a unique common reservation triangle. All data operations and tests occur at or after the third claim. The only potentially simultaneous overlapping users are the two opposite exterior users. In the gate list exterior digits are controls only, with no frame permutations, target updates or tests on them. Their frames start at \(I\) and accumulate diagonal factors \(I-P+iP\) only. All prefixes preserve this block structure, also on spare digits. Thus all overlap in a simultaneous product is diagonal in the same physical basis. No frame of one face is an input to the compiler of another.

**Wording at D lines 182–184.** Read “all their controls” as controls on the shared wires. The unrestricted reading is false. For example, in [cell.json](../D/results/cell.json) the target swap \((02)(13)\) on the flag of \(b_5\) at \(t=21\) precedes its use as control with predicate \(\{1,2\}\) at \(t=22\). In the \(0,2\) block the new frame is \(q(I+iX)\) up to prior diagonal phases, and it conjugates the sign \(Z\) to Pauli \(Y\) up to those phases. Even a permutation target suffices. The dense F3 and F4 target frames likewise occur only on boundary wires. Inserting “on these shared exterior wires” removes the ambiguity without changing any step.

For a legal forward edge \(\eta\to\eta'\) at face \(i\), write \(T(\eta)\) for the product of the face transports at \(\eta\). The unchanged active faces commute with the moving data operation. A move changing a reservation is scalar and both adjacent local transports there are identity. Hence \(T(\eta')=V_{i,t}T(\eta)\), so \(T(\eta')^\dagger V_{i,t}T(\eta)=I\). The reverse edge follows by adjunction. Unchanged active faces also cancel out of each readout. In the zero-charge sector this gives exactly
\[
 \mathcal U^\dagger H\mathcal U/J=H'=\mathscr K+\sum_i Y_i ,
\]
with the actual one-face failures conjugated at their own positions.

## 3. Data comparisons and exact kernel — SOUND

**D lines 199–249, (8), M lines 186–193 and (3), A §§3–4 and §10 A55–A57.** Suppress \(i\) temporarily. Let \(F_t\) be the sum of actual failures pulled back at position \(t\), with \(S=\sum_tF_t\). The comparison projections are
\[
 L_5=1-K,\qquad L_{25}=K(1-Q_0),\qquad L_{450}=K(1-R).
\]
At 5 and 450 the sums \(F_t\) dominate \(1-K\) and \(1-R\), respectively, by the commuting tests at each single position. Since \([K,R]=0\), \(1-R\ge K(1-R)\). For the single projector \(F_{25}\), the compression \(K F_{25}K=K(1-Q_0)\) is itself a projection. Consequently
\[
 K F_{25}(1-K)F_{25} K=K F_{25} K-(K F_{25} K)^2=0 .
\]
This proves reduction and the required domination, which compression alone for a general positive operator would not imply. Thus each \(F_t\ge L_t^\dagger L_t=L_t\). The anchor and tip projections are orthogonal. Adding the corner gives \(\sum_t L_t\le2I\).

Decompose by the cleanliness of **each edge**. A clean-supported failure vanishes on a dirty boundary and maps into the all-clean boundary space. Exterior digits are diagonal controls. Hence the \(L_t\) reduce this decomposition, regardless of how individual unguarded tests act on dirty states. In any dirty block a boundary anchor pays one and \(P_{\rm data}=0\). On globally clean data \(RQ=QR=P\) and \(R\le Q_5\). The two projections \(Q-P\) and \(1-Q_5\) lie in \(\ker R\) and are orthogonal since \(Q\le Q_5\). Summing with the corner gives
\[
 \sum_{i,t} L_{i,t}\ \ge\ \sum_i(Q_i-P_i)+\sum_v(1-Q_v)
 \ \ge\ 1-P_{\rm data}
 \qquad\text{on clean data}.
\]
Indeed corners 0 and 5 translate once over the two different vertex sublattices. The intermediate sum consists of commuting projections with common zero space \(\operatorname{ran} P_{\rm data}\). This proves (8) with \(a_0=1\) on the full data space. No commutation of different unguarded readouts was used.

For the extensive version use one physical decoding for \(Q_v\) including exterior defaults and the indicated duals. By M (3), \(K_iR_i\) and \(Q_i\) commute and multiply to \(P_i\). Thus
\[
 1-P_i\le 1-K_iR_i+\sum_{v\in i}(1-Q_v).
\]
Here \(1-Q_{i5}\le 1-K_iR_i=L_{i,5}+L_{i,450}\le S_i\), and \(1-Q_{i0}\le L_{i,5}+L_{i,25}\le S_i\). Each vertex belongs to three faces, giving
\[
 E=\sum_i(1-P_i)\le(1+3+3)\sum_i S_i=7\sum_i S_i.
\]
Conversely \(P_i\) passes the anchor, the corner and the joint tip success, hence every actual failure annihilates \(P_i\). Summing 19 projections gives \(S_i\le19(1-P_i)\) and \(\|Y_i\|\le19\). The commuting \(1-P_i\) give integer spectrum for \(E\). This supplies A §4's reference gap and extensive hypotheses with \(a=7,L=19\). The sharper A §10 comparison uses the pointwise readout domination and \(a_0=1,W=2\). Its constant is independent of the extensive factor 7.

The position graph is connected by retreat. Scalar zero energy means \(\psi_\eta/\Omega_\eta\) is a single data vector. Every readout has positive support with all other clocks at root, so (8) forces this vector into the common guarded space. The converse follows from the individual annihilations. Every edge is a boundary somewhere and the guards impose the vertex and vacuum-loop conditions. Thus the entire physical kernel is \(\mathcal U(|\Omega\rangle\otimes\operatorname{enc}\mathcal G_{\rm LW})\). No clock or dirty-state multiplicity survives.

## 4. The full uniform gap — SOUND

**D §4, lines 253–301, A §4 and §10 A56.** The coarser \(6\rho<1\) test fails and is unnecessary. The relevant coordinates after eliminating owners are face positions. In a conditional block one fixes the *positions* outside the moving set. Only their claims are fixed. In particular a triangle shared with a fixed cell that does not claim it may change as its moving participants hop. This is the correct reading of “freezing owners” on D lines 300–301. Freezing the physical labels of all triangles touching fixed cells could forbid retreats and would not give the claimed form.

With other positions fixed the allowable center positions are \(0,\ldots,m\) for \(m=0,2,4\) or \(450\). The earliest occupied threshold cuts the path just before itself. For \(Z_m=\sum_{x\le m} z_x\) and \(\psi=\Omega f\), the conditional energy is
\[
 {\cal E}_m(f)=Z_m^{-1}\sum_{t=1}^m z_t\|f_t-f_{t-1}\|^2 .
\]
Indeed \(\Omega_t=r_t\Omega_{t-1}\) in that fiber, and no blocked source diagonal remains. The first four ratios are \(1/3\), including the two transfers, and the third reservation at 5 has ratio one. Bounding the variance by the error from \(f_0\), then using Cauchy–Schwarz on the path to 0, gives
\[
 \operatorname{Var}_m f\le
 \left(\sum_{x\le m}z_x R(x,0)\right){\cal E}_m(f)\le c\,{\cal E}_m(f).
\]
The common normalization cancels. This holds componentwise for data vectors and for every conditional block used below.

For two contexts giving distinct prefixes, the shorter ends at \(l-1\), \(l=2\ell+1\). A neighbor claiming that triangle in just one context is a disagreement. The conditional variation distance for longer endpoint \(m\) is
\[
 1-Z_{l-1}/Z_m\le 1-Z_{l-1}/Z_{450}=T_\ell/(1+\rho).
\]
This directly handles several changed neighbors even if intermediate contexts would be illegal. To bound a **column** of influences put \(r_0'=0,r_1'=e_1,r_2'=e_2\). A changed cell in role \(k\) can affect the respondent in role \(\ell\ne k\) at \(r'_\ell-r'_k\). The six ordered differences are the six distinct nearest displacements, each respondent role occurring twice. Periods at least ten suffice to keep the neighborhood and its adjacencies intact. The column bound is \(2\sum_\ell T_\ell/(1+\rho)=\beta<1\).

At a common rate-one update the old mismatch at that cell is removed and the conditional variation distance is the new expected mismatch under maximal coupling. Hence the expected Hamming distance contracts at rate \(1-\beta\). For any nonconstant eigenfunction of the reversible heat bath with decay rate \(\gamma\), take a pair where it differs. The difference after time \(s\) is the original difference times \(e^{-\gamma s}\), bounded by its oscillation times the contracting expected distance. Thus \(\gamma\ge 1-\beta\). Conditional resampling has Dirichlet form the sum of conditional variances. This yields \(G=c/(1-\beta)\) as inverse gap bound. With just the six neighbors moving, their induced graph is a hexagon, so at most two respondents per column each cost \(\rho/(1+\rho)\). The analogous bound is \(B=c/(1-2\rho/(1+\rho))\). Each such fiber is connected by retreat to the six roots.

**D lines 303–328, A §10 A56–A57.** Let \(A_i\) denote the event that no neighbor holds any of the center's three triangles. At fixed center and exterior, map each ring configuration to one with all blockers at root, leaving other positions unchanged. This only removes claims. For each of the three disjoint pairs sharing a triangle with the center, a preimage either changes nothing or restores one of its two members to a claiming position. Relative to the cleared mass this costs at most \(1+\sum_{k\ne\ell}T_k\) summed over choices, since \(z_0=1\). Constraints between pairs can only remove possibilities. Thus \(p=\Pr(A_i\mid\text{center, exterior})\ge 1/h_*\) with \(h_*=\prod_\ell(1+\sum_{k\ne\ell}T_k)\), without any independence assumption.

Now fix all positions except the center. The same event \(A_i\) depends only on the neighbors, so when it holds the whole path is available. For \(L=L_{i,v}\) telescope \(Lf_x\) from \(Lf_v\). Weighted Cauchy–Schwarz gives
\[
 \|Lf_x\|^2\le (R(x,v)+1/z_v)
 \left(z_v\|Lf_v\|^2+\sum_{\min(x,v)<t\le\max(x,v)} z_t\|L(f_t-f_{t-1})\|^2\right),
\]
where the sum uses the larger endpoint of each traversed edge. Extend to all edges and average with \(z_x/Z_{450}\). This gives \(d_v=\sum_x z_x(R(x,v)+1/z_v)\) multiplying the projected energy and readout, with no additional partition factor. The two orthogonal projections at 5 and 450 split each squared edge norm, and their readouts occupy different positions. Their maximum cost suffices. The corner at 25 can use that energy again. Therefore \(D_0=\max(d_5,d_{450})+d_{25}\) is valid.

**D lines 330–362, A §10 A57 (9).** In a ring block let \(\Pi\) project onto the conditional six-clock vacuum times all data. With \(A=A_i\), \(\Pi A\Pi=p\Pi\) gives \(\|\Pi A\|=\sqrt p\) and \(\|\Pi A(1-\Pi)\|=\sqrt{p(1-p)}\). In \(p\Pi b=\Pi A b-\Pi A(1-\Pi)b\) use \(A^2=A\) in the first term. Division by \(p\) gives the coefficients \(p^{-1/2},\sqrt{p^{-1}-1}\). Blockwise triangle inequality then gives the two stated uniform coefficients. With \(b=L_{i,v}\psi\), the crucial global estimate is
\[
 \sum_{i,v}\|(1-\Pi_i)L_{i,v}\psi\|^2
 \le B\sum_{i,v}\sum_{j\sim i}
 \langle\psi,L_{i,v}^\dagger L_{i,v}\mathscr K_j\psi\rangle
 \le 6WB\langle\mathscr K\rangle .
\]
Only data–scalar commutation is needed. A kinetic group is in six rings. The projection onto the global clock vacuum is below each \(\Pi_i\), so the direct-sum norm bounds the failures on \(u=\langle\Omega|\psi\rangle\) by \((\sqrt{h_*D_0}+\sqrt{6(h_*-1)WB})\sqrt{\langle H'\rangle}\). For \(\psi\) orthogonal to the kernel, \(P_{\rm data}u=0\). Apply (8) to \(u\) and the scalar gap to \(\|\psi\|^2-\|u\|^2\). This recovers A (9), including the cross term, with no factor of the volume. Using the supplied exact arithmetic and the higher cost outside this sector proves **\(\Delta\ge J/14\,497\,091\)** for the entire Hamiltonian.

## 5. Gapped path, identification and torus rank — SOUND

**D §5, lines 366–399.** Undoing the transport by boundedly many layers of bounded-support unitaries preserves the spectrum and enlarges the range by a constant. One can even choose the same Hermitian logarithm for each translate of a conditional gate, zero on identity blocks. Its exterior action remains block diagonal, and nontrivial adjacent gates have disjoint clock conditions. Thus there is no need for a system-size-dependent generator.

The full-space scalar endpoint keeps (6), uses scalar (7) and adds unconditional \(E\). The same charge argument applies. In the good sector its clock and data terms act on separate factors. Its gap is at least \(\min(1,1/G)\) and its kernel equals the **undressed** kernel. If \(A,B\) have that same kernel projection \(P_*\) and lower gaps \(a,b\), then
\[
 (1-s)A+sB\ \ge\ ((1-s)a+sb)(1-P_*).
\]
This comparison never inserts \(P_*\) into the interactions. Equality of the two Hamiltonians on wrong sectors is unnecessary.

Scaling every scalar \(r_t\) by \(0<\lambda\le1\) changes the masses to \(\lambda^{2t} z_t\). Lowering \(\lambda\) decreases each normalized threshold tail, by comparison of any later weight to any earlier one. Each term in \(c\) acquires \(\lambda^{2(x-t)}\) for \(t\le x\). Thus the upper bound on the inverse scalar gap does not grow. At \(\lambda=0\) every nonroot in the good sector pays its incoming diagonal, including the owner endpoint of a reservation. All other sectors retain the charge cost. The product root and free triangles can now be pinned by the common-kernel argument.

Edge pinning, vertex failures and \(Q_i-P_i\) are commuting projections with the same data kernel as \(E\), giving the next segment. There is no exact tensor factor of dimension six in dimension 16. The first description in D lines 391–394 is a subspace with penalized complement. For a literal net use the explicit stabilization already in lines 394–397. Add a pinned six-level site per edge and extend \(|\operatorname{enc}a\rangle|0\rangle\mapsto|\mathrm{fixed}\rangle|a\rangle\) to a unitary on each disjoint edge block. After this conjugation interpolate to the ordinary net and product pins. All steps have bounded range, bounded local strength and uniform gap. The phase equivalence allows product ancillas and higher-body terms along the path.

**D lines 401–416, M §1.** The input identification uses the real unitary solution with positive spherical dimensions, including the all-noninvertible \(T\) table, of [Huang–Lin](https://arxiv.org/abs/2007.00670), (4.2), Thm. 5.2 and §5.2.2. The two choices interchanging \(y_-\) and \(y_+\) are related by the group automorphism. The ring by itself would be insufficient. The oriented invariant triple is \((b_{j-1},a_j,b_j^*)\) up to cyclic rotation. The stated unit-output and bend conventions ensure consistency between adjacent views.

To make the fixed-point identification explicit, use the triangulation dual to the honeycomb. Each allowed triple supplies a one-dimensional invariant space. [Kirillov](https://arxiv.org/abs/1106.6033), (5.1)–(5.2) and Lemma 5.3, identifies the resulting admissible basis with the punctured string-net space. In the face calculation, each normalized bent vertex contributes \(1/\sqrt{d_{b_j}}\), canceled by the edge factor \(\sqrt{d_{b_j}}\) in (5.1). Resolving \(s\otimes b_j\) by isometries on each cut gives the overlap of the two bases of \(s,b_{j-1},a_j\) with output \(b'_j\) and channels \(b'_{j-1},b_j\). This is the real \(F\) entry in M (1). Hence the weighted loop is precisely the filling projector of Kirillov Thm. 3.9 and Lemma 5.4. Thm. 5.1 gives the closed surface space. Thms. 6.4 and 7.3 identify the circle labels and extended spaces. The half-braiding description in [Kitaev–Kong](https://arxiv.org/abs/1104.5047), §§3,5, identifies the braided bulk category.

Equivalently [Balsam](https://arxiv.org/abs/1012.0560), Thms. 2.2 and 3.1, gives the Turaev–Viro to Reshetikhin–Turaev identification with input center. Cutting the torus and gluing sums \(\dim\operatorname{Hom}_{Z(\mathcal H_3)}(1,c\otimes c^*)=1\) over central simples \(c\). [Mäurer–Thiel–Vercleyen](https://arxiv.org/abs/2601.20012), §§3.1–3.3, give a \(12\times12\times12\) fusion table and twelve simple labels. The torus rank is therefore **12**. The category identification follows from the specific input and gapped equivalence to its fixed point. It requires neither computing the center anew nor labeling every microscopic excited eigenstate by an anyon.

## 6. D17 real, individually minimized projectors — SOUND

**D §8, lines 497–559.** The ternary replacement works even at source digit 3 because the original zero predicate is \(\{0,3\}\). Its reflection cancels the initial negation, and on source 1 or 2 the remaining reflection gives the corresponding translation. Target digit 3 is fixed throughout. This explains the 40 substitutions and why only permutation frames remain. The tests occur after 0, 11 and 246 gates. For a displayed scalar hop, division by \(1+r^2\) makes the rank-one clock block a projector. On \(a,x,b\) the two rows are \((-A,I,0)\) and \((-C,-D,I)\), acting respectively with just the control and just the target site. For each row \(T\), \(TT^\dagger=2I\), since \(A\) is orthogonal and \(CC^\dagger+DD^\dagger=I\) for any orthogonal \(U\). Thus \(T^\dagger T/2\) is a real pair projector. The three-cycle need not be an involution. Only the nine mixer target projectors and the dimension-line test need irrational entries. The uniform-line projector is rational.

The count is \(3+3(245)+1+7=746\) ququarts. There are six stem and reservation pairs including the first interface, \(4(245)\) triple and following interface pairs, and \(2(246)\) gate pairs. Only 18 of the 19 tests add pairs, since the last gate already uses \(s_n\) and the color of \(b_3\). This gives 1,496.

**D lines 561–585.** Undo the normalizations to get \(\widetilde H\le 2H/J\). The three pair conditions inside one triple give \(RR0,UR0,LR0,LU0,LL0\) when empty and \(LR,FF\) with any of \(a,x,b\) otherwise. The unwanted \(LR0\) has zero diagonal rule cost, but couples by the flag hop to \(FF0\), which violates the empty rules. On that pair the local sum dominates
\[
 \begin{pmatrix}1&-1\\-1&2\end{pmatrix}\ge I/3
\]
since after subtraction the diagonal is positive and the determinant is \(1/9\). Other forbidden words pay at least one and the occupied flag blocks are positive. This is a local operator lower bound against the diagonal complement of the ten intended words. Summing it and the remaining diagonal rules bounds the entire invalid subspace below by \(1/3\) before normalization.

For the reduction argument a triple has \(q=L\) only in \(LL0\), and \(p=R\) only in \(RR0\). A left triple with \(q\ne L\) forces a waiting successor, while \(q=L\) excludes a waiting successor. The initial stem and the final equivalence with \(s_n\ne0\) force exactly one active position, possibly in the stem or on the last site. On this list the entry and exit pairs only connect \(UR0\leftrightarrow LRa\) and \(LRb\leftrightarrow LU0\). The inter-triple move connects \(LU0,RR0\) to \(LL0,UR0\), with the corresponding stem and tip moves at the ends. The flag hop exchanges the two copies at fixed nonempty letter. Fork terms change only the nonempty letter, and reservation moves change exactly their own claim and owner. Thus no local off-diagonal block takes the legal subspace outside itself. Hermiticity gives reduction, essential to using the invalid-space lower bound.

**D lines 587–641.** For \(r=x-Aa\), \(s'=b-(C+DA)a\) one has \(\|s'\|^2\le 2\|s'-Dr\|^2+2\|r\|^2\) since \(\|D\|\le1\). This proves the factor \(1/3\). The ideal edges carry \(A\) and \(C+DA=I-P+PU\), both unitary. Retain the identity link at \(a\) between the two copies. The omitted \(x,b\) links vanish on the tree kernel because the copies have identical gates and weights. The two fork errors then also vanish, so both inclusions of kernels hold. Together with normalization this gives the factor \(1/6\) on the legal space. Each original positive projector individually annihilates the common zero space.

There are \(6+8(245)+3=1969\) tree positions. The first five edges have ratio \(1/3\). All branching occurs beyond the last claim. The three thresholds are unchanged, and the three readout predicates select precisely positions \(5,6+8(10)+7=93,1968\). The legal-fiber and overlap proofs above therefore apply to the comparison tree, with \(R\) summed along its unique paths. The same readouts give \(a_0=1,W=2\).

I checked the D17 constants independently by summing over edge cuts with exact fractions. In units of the tip mass, write \(Z=68393\) for the total mass, \(S_e\) for the descendant mass across edge \(e\), and \(m_e\) for its child weight. Then
\[
 c=\sum_e S_e/m_e,\qquad
 d_v=c+Z/m_v+\sum_{e\in[0,v]}(Z-2S_e)/m_e
\]
where \(m_v\) is the mass at \(v\). The five stem descendant masses are \(9344,2783,2054,1973,1964\). The eight distances from the preceding exit are \(1,2,3,3,3,4,4,4\). Hence the nonstem contribution to \(c\) is \(32\binom{245}{2}+24(245)+3(980)+5=965305\). With \(m\) later positions after a triple, its four through edges have descendant counts \(m+8,m+7,m+2,m+1\). The final two edges to \(b\) have counts 3 and 1. These yield \(c=6347890991/6561\), \(d_v=(1108425,3948801,66342683)\), \(D_0=70291484\) and \(\lceil\sqrt{XY}\rceil=29723587\). Including the factor of six gives **\(\Delta\ge J/1\,056\,190\,866\)**. The invalid-space bound \(J/6\) is higher.

For the phase comparison the diagonal penalty must include \(LR0\) in the forbidden complement, as D's “intended local lists” specify. Using the original diagonal rules alone after removing the flag mechanism would miss it. Restricting the auxiliary tree hops to the indicated endpoint words is local. Upon scaling all ratios, each mass acquires \(\lambda^{2\,\mathrm{depth}(x)}\) since the number of factors equals the tree depth. All positions beyond each threshold are deeper than every competing earlier position. The suffix and ancestor comparisons and the incoming penalties at zero therefore work exactly as needed.

## Overall verdict — SOUND

**Yes.** For both periods at least ten, D14 establishes an exact static translation-invariant two-body Hamiltonian on the full stated tensor product, with exactly the dressed twelve-dimensional string-net vacuum, a uniform lower gap bound \(J/14\,497\,091\), and a uniformly gapped local path to the \(Z(\mathcal H_3)\) fixed point with product ancillas. The qualifications about shared controls, conditional owners and the six-level embedding above are clarifications. I find no missing spectral or phase argument. D14 is frustration-free in positive groups. D17 separately establishes the stronger termwise real-projector statement at its larger cell size and smaller certified gap. Neither result solves the excited spectrum or proves perturbative stability.
