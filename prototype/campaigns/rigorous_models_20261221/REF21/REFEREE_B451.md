# Referee report on B451, B449, B450 and B452

**Overall verdict — SOUND for the spectral theorem and gapped-path phase, with one local ERROR and one FIXABLE GAP in the exposition.** Correct the triplet pivot in §4 and supply the periodic-limit argument in §6 when claiming infinite-volume spectral flow. Neither affects the finite-volume result. The repairs are given below.

**Exact surviving statement.** On square tori of even periods \(L_x,L_y\ge6\), for \(J>0\) and \(0<t\le J/5\), under the specified ideal kinetic zeros, all four models have \(E_1=\cdots=E_{22}=JE_*\) on the full tensor product, with \(\Delta=E_{23}-E_{22}\). With \(\delta=6-2\sqrt5\),

| Variant | Strict interval for \(\Delta J/t^2\) | Exact \(\Delta_{\rm eff}^{[2]} J/t^2\) |
|---|---|---|
| B450, B451, B452 at fixed \(V\ge0\) in B452 | \((1/200,1/22)\) | \(\delta/91\) |
| B449 | \((1/360,1/38)\) | \(49\delta/7344\) |

The endpoint intervals for \(\Delta/J\) are \((1/5000,1/550)\) and \((1/9000,1/950)\). The proof also works with the vertex–vertex veto omitted. The phase in the local gapped-path sense is ordinary \(\mathcal Z(\mathrm{Vec}_{D_4})\), \(D_4\) of order eight, rank 22 and global dimension 64. I accept R1 at \(K=2\) in the source amplitude, with the spectral-flow detail below, and integral L1. No conclusion follows about generic hardware errors, replacement of the remaining vetoes by finite shifts, or an exactly solved excitation spectrum.

Locations refer to `../B/FLAGSHIP_PHYS16.md`. I use the Hamiltonian (3)–(4), including its endpoint vetoes on the whole tensor product. I write \(x=t/J\), \(v_0=V/J\) and measure energies in \(J\) unless restored explicitly.

## §1. Bare algebra and domain

**SOUND — clock, lines 46–56.** The second flip contributes the same \(i^w\) for X and the complementary exponent for Z, giving \(X^2=(-1)^w\), \(Z^2=(-1)^u\). On a bare ket the ratio of ZX to XZ is \(i^{2w-1}(-1)^{w+1}=i\). Conjugation by L multiplies the X and Z amplitudes by \((-1)^w\) and \((-1)^u\), respectively, hence takes both to their inverses. The proposed seed has Z eigenvalue one and is fixed by L. Its X translates have four distinct Z eigenvalues, and inversion has no residual phase even at 2. The ordered second doublet for Z really has upper-right entry +1 and lower-left entry −1.

**SOUND — geometry and selectors, lines 58–86, 90–118.** The two distinct nonzero included distances are \(1/\sqrt2,1\), and \(1+1/10<6/5<\sqrt2-1/10\). Taking both endpoints of a move is essential. A simultaneous pair source tests the initial and final occupations only. All sign tests use a single sign atom apiece, including the equal/unequal test for \(r\). A sign changed at a vertex lies on an incident edge, hence every selector it can change belongs to an excluded square. A change of the unused bit of a sign quartet need not be vetoed. Each hopping rule has the identical reverse test. An existing violation cannot be repaired by such a hop. A spectator violation need not veto the hop either. The global sandwich by the legal projector would define a different operator on illegal configurations.

There are 6 oriented vertex lines, and \(1+4+2+4+2=13\) mixed or \(1+4+3+2+4=14\) pair lines. Resolving their data entries gives \(24+17+8+4+8=61\) or \(24+17+12+6=59\). The full disk counts \(18+12+2=32\) inter-center marker pairs per cell and checks at most \(12+4=16\) external markers per move. These are counts under ideal kinetic blockade. They do not establish a strictly two-body Hamiltonian after expanding the vetoes or a finite-penalty implementation. No algebraic repair needed.

## §2. Second-order return

**SOUND — electric term, lines 143–148.** On the simultaneous eigenlines the characteristic determinant of \(M+z\) is \((3+z)((3+z)^2-4)\). At zero the endpoint submatrix of the adjugate is
\[
 \begin{pmatrix}7&f^2\\\bar f^2&7\end{pmatrix},\qquad f^2=-2iHK.
\]
Contracting with \((L,iN)\) gives \(14+4LNHK\), over 15. In physical coordinates take the frames on \(+,m,-\) to be \(L,\bar f L/\sqrt2,iHKL\), where \(\bar f=H+iK\) is understood as an operator. They are unitary. The two successive hopping factors become \(\sqrt2\) and the two source factors become \(1,G_v\). For the all-positive sources the antisymmetric mode is dark. The normalized symmetric endpoint state couples to the middle with magnitude 2, so \(u_G\) has squared weights \(1,1\) at \(1,5\), giving \(6/5,26/25\) for the first two inverse moments and \(c_G(0)=2/15\). No repair.

**SOUND — square transport, lines 152–186.** At fixed \(a,b,c\), write \(U=Z_0^a,\ D'=Z_2^c,\ R=X_3^{-ab},\ F'=X_1^{-1}\). I removed the A-to-B transfer and propagated the vacuum frame along every remaining bare transition. From A3 to A1 deexciting C gives \(Q=R\) (mixed) or \(Q=X_1\) (pair). Changing A to e gives \(U\), in either order. Thus the A frames are \((Q,UQ,1,U)\). From B1 to B2 the inverse of the displayed B decay gives \(D'\), hence the B frames are \((F',D'F')\) or \((R^{-1},D'R^{-1},1,D')\). Each plaquette of internal paths closes because the factors act on distinct clocks. On the directed hop A2 to B2 the remaining transport is
\[
 (D'F')^\dagger UR=(D'R^{-1})^\dagger UX_1=Z_0^aX_1Z_2^{-c}X_3^{-ab}.
\]
The Hamiltonian includes its minus sign. Reversing this direction gives the adjoint.

The mixed simultaneous words in B451–452 have both A and B occupied, so cannot transfer. Their frames are products of the corresponding A and B frames. A new B from an A word always enters at B1, a new A,C from a B word at A3. Their six links to the core are scalar, even the two into the same word \((3,1)\). The eight-word block has the Cartesian product of the two internal graphs plus \(v_0 I\) on the diagonal. The transfer out of A4 is illegal because it would strand C, and the same test excludes transfer with C present in B449. This recovers (5)–(6) with 11, 8 and 26 links including the vacuum in B449, B450 and B451–452. No simultaneous word has a source directly from vacuum or a strong link to a sourced word. It drops out at order two but must be included in the finite-\(x\) scalar problem. No repair.

**SOUND — response and (7), lines 188–211.** The kernel claim for the unperturbed operator uses the positive costs below. A strong move cannot start or empty a legal center. A return in two weak insertions therefore uses one center, and the first order vanishes. For \(S_0+zI\), let \(d\) denote its determinant and \(h\) the numerator of its inverse entry between source rows. My exact elimination gave
\[
\begin{array}{c|l|l}
 &d&h\\\hline
 {\rm mixed}&z^6+20z^5+160z^4+652z^3+1416z^2+1535z+637&2z+7\\
 {\rm pair}&(z+3)(z+4)(z^3+10z^2+28z+18)(z^3+11z^2+36z+34)&(2z+7)^2 .
\end{array}
\]
For example, the cross numerator factors into the minors taking each source to row 2 on its own side. A T side gives \(2z+7\), a two-row side gives 1. At zero, direct multiplication verifies
\[
 S_0^{-1}u_W=
 \begin{cases}
 (100,97,203,75,251,116)^t/637 &{\rm mixed},\\
 (8,7,17,6,8,7,17,6)^t/54 &{\rm pair}.
 \end{cases}
\]
Summing the two ports, taking the squared norm, and forming \(h(0)/d(0)\) gives \((454/637,142700/405769,1/91)\) and \((17/27,73/243,49/7344)\). Rotating the B side of the core moves the phase onto a single port. The two diagonal terms stay fixed and the cross term changes by \(c_W(0)(W+W^\dagger-2)\). This gives losses \(0,2c_W,4c_W\), with the minus sign of the reduced resolvent producing exactly (7). This is order \(K=2\) in the tunable sources. A shortest mixed cycle around the transfer uses \(1+2+1+1+1=6\) elementary moves and the pair cycle uses 7. No extrapolation of the second-order coefficient to an exact finite-drive gap is justified.


In particular, writing \(n=L_xL_y\), my return including the constant is
\[
 \frac{J}{t^2}H_{\rm eff}^{[2]}=-n(6/5+r_W)I
 +\frac4{15}\sum_v(1-G_v)+c_W(0)\sum_p(2-W_p-W_p^\dagger).
\]

## §3. Flux and the exact coefficient gap

**SOUND — (8), lines 219–230.** At corners \(0,1,2,3\) the flipped signs are respectively \((a,b),(a,c),(c,d),(b,d)\), accompanied by inversion at that corner. Precisely at 1 all four word exponents reverse. Each flux is unchanged. For the square above, the two crossings give \(ab\,d-c\). This is zero mod 4 when \(abd=c\), and 2 otherwise. For the right neighbor with primed labels, the exponent is \(-a'+c\,a'b'=0\) since \(b'=c\). Diagonal contacts have identical axes. Thus \(B_p\) is central in the word and electric algebra. Squaring removes all signs in the exponents mod 4 and gives a central involution. In particular \(A=\operatorname{Re}W\) has \(A^2=(1+W^2)/2\) and two incompatible real parts anticommute, including on their zero eigenspaces.

**SOUND — (9), lines 230–236.** Two incompatible checks have real-part sum at most \(\sqrt2\) by squaring. A chain of two incompatibilities has sum at most \(\sqrt5\), since \(\|A+C\|\le2\) and the middle anticommutes with both. For a torus every edge sign occurs twice in \(\prod_p B_p\). Any nonflat sector therefore contains two distinct bad bonds in the vertical chains. They share a check or give disjoint pairs. The stated periods prevent degeneracies of these chains. The squared losses are at least \(6-2\sqrt5=\delta\) or \(8-4\sqrt2>\delta\), respectively. Additional terms cannot subtract. In flat sectors simultaneous real-part and electric labels suffice. Their least possible individual nonzero penalties in (7) are \(2c_W(0)\) and \(8/15\), both above \(\delta c_W(0)\).

**SOUND — equality, lines 238–242.** Fourier transformation on odd sites leaves inversion a permutation. Place the single negative horizontal sign as specified, so the two bad commutators both involve the odd middle square \(m\). The odd translations commute and are permutations. On the zero-clock ket the even checks are +1. Averaging the other odd translations and \(W_m^2\) preserves those eigenvalues and gives a nonzero nonnegative vector \(v\). Then \(w=W_m v\) reverses just the two neighboring even eigenvalues, is orthogonal to \(v\) and is sent back by \(W_m\). All other checks pass. The three real parts sum to
\(\left(\begin{smallmatrix}2&1\\1&-2\end{smallmatrix}\right)\)
with eigenvalue \(\sqrt5\) on \((2+\sqrt5,1)^t\). The commuting electric averages preserve the loss and flux, and cannot annihilate this nonnegative state (the identity occurs with positive weight). This verifies saturation, including the electric term. No repair in §3. Subject to the kernel identification below, the gap of (7) is exactly \(\delta c_W(0)t^2/J\), also the leading coefficient times \(t^2/J\) at each fixed compatible volume.


## §4. All tensor-product sectors

**SOUND — sorting, lines 250–256.** Conditional permutations sort the unique allowed signs into standard slots, preserving nonzero occupations. On allowed slots the frames above act unitarily. Even the linear combinations in the electric frames involve only signs on incident edges. Two simultaneously occupied squares either miss one another or meet along identical clock axes at a diagonal contact. An allowed vertex outside a square changes no sign read there and has no clock action there. All vertex frames commute with one another. Controls on neighboring occupancies are unchanged by the frame gates. During a legal move all its excluded neighbors are vacant, so their own gates are identity at both ends. This proves the claimed local conjugation for arbitrary allowed backgrounds. The extensions on unused slots and a bounded coloring suffice for a finite-depth unitary. Dropping vertex–vertex exclusions creates no extra algebraic conflict.

In this frame the legal Hilbert space is an independent-set space with internal labels tensored with unrestricted data. Replacing the link unitaries by identity bounds the energy below by the scalar minimum \(E_*\), by applying Cauchy–Schwarz on each edge to the norms of its two data vectors. Connectivity through vacuum at \(x>0\) makes the normalized scalar ground vector \(\phi\) strictly positive and unique. Each link acts as identity on common data invariants. This gives equality already, with exclusion of any further ground vectors proved below.

**SOUND — illegal complement, lines 258–271.** A conflicting pair of centers cannot move at either center. Any other internal violation persists because no move can touch a violated endpoint, and no neighboring vertex can change the read signs of an occupied square. In each such sector the offending centers remain occupied, with neighbors vacant or themselves frozen in an inter-center conflict. The internal terms of a violated center can still act on spectators. I used the following local row bound with \(v_0\) discarded. For each sign triple and occupation word, mark *all* marker endpoints of currently failed tests. For each forward and reverse line match its input and reject if the changed markers intersect the marked set at either end. Charge 5 per allowed strong move, 1 per allowed weak move against \(5[3(n_A+n_B)+n_C]\). This follows from \(2|\langle u,Uv\rangle|\le\|u\|^2+\|v\|^2\) on each undirected edge. I get

| Model | Illegal words over all sign triples | Minimum in units \(J/5\) | Number attaining it at \(V=0\) |
|---|---:|---:|---:|
| B449 | 440 | 5 | 24 |
| B450 | 328 | 4 | 16 |
| B451–452 | 264 | 4 | 16 |

For instance \(A=B=0,C=\pm\) in a mixed block can gain a B excitation despite the C violation. The result \(1-x\) explains the worst row. Frozen conflicts cost at least 1 per center. After charging the violated centers, the residual graph with these and their unavailable neighbors removed has scalar Hamiltonian equal to a compression with these positions empty. Shared data do not permit an energy rebate, since the row inequality is an operator bound and the remaining legal comparison allows all data. This proves the full illegal bound \(E_*+4/5\).

**ERROR — one pivot, line 275.** In the displayed triplet order, after subtracting \(I/2\), the consecutive pivots are
\[
 d_1=5/2,\quad d_2=5/2-2/d_1=17/10,\quad
 d_3=5/2-2/d_2=45/34 .
\]
The minimum is **\(45/34\)**. Replace the claimed minimum \(17/10\) by \(45/34\) or cite the spectrum \(1,3,5\). The error is immaterial to \(S_G>I/2\). The minimum \(9689/6490\) is correct for each of the 6, 8 and 14 row square tests at \(x=1/5,v_0=0\).

**SOUND — positivity and order, lines 188 and 275.** Each scalar occupied block has nonpositive off-diagonals. Taking absolute values in a quadratic form allows comparison with the maximal mixing and minimal repulsion, so positivity after the half shift persists. For \(z\ge-1/10\) the semigroup integral gives entrywise nonnegative inverses. If \(A\le B\) entrywise, \(A^{-1}-B^{-1}=A^{-1}(B-A)B^{-1}\) is entrywise nonnegative here, and products respect this order. The mixed six-row case also follows by setting mixing to zero. At \(x=0\) the marker vacuum is annihilated and any nonempty legal configuration costs at least \(1/2\) by scalar comparison. Together with the illegal estimate this proves precisely the \(16^n\)-dimensional starting kernel.

**SOUND — scalar gap, lines 277–299.** Diagonalizing each occupied block produces a vacuum coupled to the active eigenmodes with weights \(x|\langle s,u_i\rangle|\). A dark mode is conserved, costs \(>1/2\), and removes its neighbors by compression. Active configurations communicate via vacuum. In a vacuum-to-vacuum imaginary-time expansion a mode of cost \(s\) lasting \(l\) contributes \(x^2|\langle s,u_i\rangle|^2e^{-ls}\,dl\,d(\mathrm{start})\). Summation gives the asserted kernel \(k_i\). The two-copy swap is measure preserving because each edge in the interval conflict graph connects opposite copies, all weights factor and the component coloring can be reversed. Swapping every component intersecting the first cut reverses the first difference and keeps the second fixed unless one component spans both. Ordered factorial moments for prescribed distinct intervals are bounded by products of the free weights by deleting the intervals. There is a factor two for the initial color only. The initial interval has start range \(l\), and a continuation of length \(y\) has range \(l+y\), giving after tilting the integral of \((l+y)(1+y)\).

Explicitly the three moments for a center, before multiplying by \(x^2\), are \(u^t R u,\|Ru\|^2,2(Ru)^t R^2u\), \(R=(S-I/10)^{-1}\). For G they are \(j![(10/9)^{j+1}+(10/49)^{j+1}]\) for \(j=0,1,2\). My ceilings for \((b_1+b_2,b_0+b_1)\), in millionths, are

| Block | \(5W+4G\) | \(4W+5G\) |
|---|---|---|
| B451 | 857870, 648940 | 976938, 705734 |
| B450 | 850525, 645903 | 971062, 703304 |
| B449 | 838791, 617626 | 961675, 680683 |

The \(4W+G\) case decreases both. The continuation is bounded by \((49/50)(1+l)\). The initial tilted moment is finite, and a spanning path has total length at least the cut separation. This gives decay at rate at least \(1/10\) with a volume-dependent prefactor uniform in the outer time intervals. In fixed volume send those intervals to infinity. The diagonal observable with entries \(\psi_1/\phi_{\rm active}\), using a real unit first active excited state, has mean zero and correlation exactly \(e^{-(E_1^{\rm active}-E_*)T}\) with \(E_1^{\rm active}\) here the excited energy. Its norm need not be volume uniform. This proves a volume-uniform scalar gap of at least \(1/10\). No infinite-volume mixing assumption is needed.

**SOUND — (10)–(12), lines 301–335.** With the closed neighborhood empty, \(B\) is a compression of \(\mathcal K-E_*\), and \(S_i+B\) is a positive definite sum on separate tensor factors with nonpositive off-diagonals. Its inverse preserves the positive cone. In the empty equation \(B\phi_0\ge0\) from all the possible local source gains. Applying \(S_i+B\) to \(S_i^{-1}v_i\phi_0\) gives a supersolution. Using this bound for every allowed gain at the same exterior gives \(B\phi_0\le\lambda_i\phi_0\). Applying \(S_i+B\) to \((S_i+\lambda_i)^{-1}v_i\phi_0\) now gives a subsolution. This proves (10) componentwise. Clearing independent occupied sites one at a time and summing their squared internal amplitudes costs at most \(\rho_i\) per site. Every comparison ends on the very same vacant exterior, giving (11).

At the ceiling \(\rho_G=26/625\). I obtain \(\rho_W=73/6075,5708/405769,\)
\(86090920311858805816085037047/5994622975213604951826251721122\) for B449, B450, B451 respectively. These obey \(1/80,3/200,3/200\) as strict upper bounds. For \(k\) selected squares at \((0,j)\), \(0\le j<k\), the W set is three columns of height \(k\) with the two caps \((0,-1),(0,k)\). The vertices are \(\{0,1\}\times\{0,\ldots,k\}\). No wrap can enlarge the required count. Dropping G–G exclusions, I summed the subsets of vertices first and removed their incident squares. On the remainder \(S\), the W polynomial obeys
\(Z(S)=Z(S-\{p\})+\rho_W Z(S-\mathcal N[p])\), \(Z(\varnothing)=1\).
With the rounded upper activities above, the reciprocal sums for \(k=3\) are
\[
 \frac{48828125000000000000000000000}{78250842143329295699869244427}>\frac{31}{50},\qquad
 \frac{6250000000000000000000000000000}{9780382299666583060929631989781}>\frac{127}{200}
\]
in mixed and pair order. The sets nest for \(k=1,2,3\). The vertex bound \((1+\rho_W)^{-4}(1+26/625)^{-5}\) exceeds the corresponding thresholds as well. These are lower bounds on vacancy, with no independence assumption on \(\phi^2\). No repair to the comparison or vacancy argument.


## §5. Finite-drive proof

**SOUND — (13)–(14), lines 341–364.** Expanding the squared differences gives each hopping term once with its adjoint. The diagonal coefficient at \(y\) is \(\phi(y)\sum_z h_{yz}\phi(z)=(K_{yy}-E_*)\phi(y)^2\). The reverse triangle inequality then gives the scalar Dirichlet form of \(g=\|f\|\), hence the stated variance bound. At fixed vacant closed neighborhood, (10) on the actual block gives the core lower vector \(q\) because the extra eight rows enter the core equations on the right with a positive sign. Deleting links only after forming (13) preserves the lower bound. It would not be justified to omit those rows from the calculation of \(\phi\).

The core can be cut at the vacuum into two ports carrying \(f(y),U_i f(y)\), after rotating across the unique transfer (or using the already rotated triplet). Put \(Q=\operatorname{diag} q\). The core weighted degree at row \(j\) is \(q_j(xu_j-\sum_{k\ne j}S_{jk}q_k)=(S_{jj}+\lambda_i)q_j^2\). Thus the internal Laplacian block is \(Q(S+\lambda_i)Q\). The two port couplings are \(-xq_j\) at their respective rows. Eliminating the block cancels both \(q\)'s in the cross term and gives \(-x^2 c_i(\lambda_i)\). Constants have zero loss, fixing the diagonal and the factor in (14). Each retained edge identifies its center and exterior uniquely, even for overlapping vacancy events.

**SOUND — (15), lines 366–381.** Write \(R_W=u_W^t S_W^{-1}u_W\) at the ceiling without repulsion. For 14 rows I get
\[
 R_W=\frac{1242105622130425}{1731274526932919},\quad
 \lambda_W^{\max}=\frac{5R_W+24/5}{25}
 =\frac{72603229199650681}{216409315866614875},\quad
 \lambda_G^{\max}=\frac{4R_W+6}{25}
 =\frac{15356069650119214}{43281863173322975}.
\]
For B450 the corresponding shifts are \(26638/79625,5638/15925\), for B449 \(1073/3375,46/135\). In particular all electric shifts are below \(9/25\) and
\(c_G(z)=2/[(z+1)(z+3)(z+5)]\) there exceeds \(1/175\) for \(0\le z\le9/25\). The square entries decrease with \(z\) and are \(h/d\) from §2. Exact cross multiplication gives
\[
\begin{array}{c|c}
 &\text{strict bounds at maximal shift}\\\hline
 B451 &3239<10^6(175c_W-1)<3240\\
 B450 &4932<10^6(175c_W-1)<4933\\
 B449 &311<10^6(320c_W-1)<312 .
\end{array}
\]
For B452 the B451 lower estimate suffices. Keeping the exact shift is important, particularly for B449.

**SOUND — lower gap and (16), lines 385–403.** Work in a reducing sector, with energy excess at most \(\epsilon x^2\). Then \(s^2=\operatorname{Var}g\le10\epsilon x^2\le1/500\) (even \(1/900\) for B449), and \(\mathbb Eg=\sqrt{1-s^2}\). Cauchy–Schwarz bounds the negative covariance of the indicator with \(g\) by \(\sqrt{p(1-p)s^2}\). Dividing by \(\sqrt p\) gives the claimed lower norm. The first roots exceed \(786/1000,796/1000\) respectively by squaring against \((31/50)(499/500),(127/200)(499/500)\), while the subtracted root is below \(28/1000\). Thus the masses exceed \(758^2/10^6>574/1000\) and \(768^2/10^6>589/1000\).

A nonflat sector uses the *same* vacant configuration for all centers of a triple. For two disjoint pairs, sum two separate estimates, each with its own mass bound and disjoint edges. Since \((6-1527/1000)^2>20>(6-153/100)^2\), the two strict margins in (16), per \(x^2\), are
\[
 \frac{574\cdot1527}{10^6\cdot175}-\frac1{200}
   =\frac{107}{12500000},\qquad
 \frac{589\cdot1527}{10^6\cdot320}-\frac1{360}
   =\frac{94627}{2880000000}.
\]
In flat flux the real parts commute with every link. A wrong real-part label costs squared loss at least 2. When all have value 1, the words themselves are identity, so the commuting electric decomposition is legitimate and a wrong charge gives 4. Either contradicts the same small-energy hypothesis. This argument applies in each reducing sector or to the spectral subspace. A small expectation in an arbitrary superposition would not force exact membership in the kernel.

**SOUND — exact equality and energy enclosure, lines 403–408.** Let \(\mathscr I\) denote the simultaneous data kernel. The transformed legal restriction on the entire factor with data in \(\mathscr I\) is literally \(\mathcal K\otimes I_{\mathscr I}\) for every allowed \(x\). The ground space in these coordinates is exactly \(\phi\otimes\mathscr I\), since the scalar gap is at least \(1/10\), all other legal sectors were excluded above and every illegal state costs at least \(4/5\) more. Consequently the 22 equal eigenvalues are **exactly \(JE_*\)**. No order-by-order cancellation or thermodynamic limit enters this equality. Completing the occupied quadratic form leaves \(-x^2 u_i^t S_i^{-1}u_i\) times each eligible empty amplitude squared, of total weight at most 1 per center. Conversely, on \(n/2\) independent even vertices the trial vector \((1,x S_G^{-1}u_G)\) has Rayleigh quotient \(-x^2(6/5)/(1+x^2\,26/25)\) per selected vertex. This verifies both sides of the enclosure.

**SOUND — upper gap, lines 412–416.** Use a constant \(f\) in (13) equal to the normalized §3 electric average. It is orthogonal by flux. Only the transfers have nonzero loss. The upper side of (10) bounds each transfer weight by \(x^2\phi_0^2\) times the product of the two transfer-row entries. With \(\sum_{\rm exterior}\phi_0^2\le1\) at each center and total loss \(\delta\), the respective products for B449, B450, and the worst B451–452 are
\[
 \frac{49}{2916},\qquad \frac{11252}{405769},\qquad
 \frac{343018896589681726623911578125}{11989245950427209903652503442244}.
\]
Multiplication by \(153/100\) puts these strictly below \(1/38,1/22,1/22\). Standard finite-dimensional degenerate perturbation theory gives the fixed-volume limit for \(\Delta J/t^2\) because the starting kernel is isolated and (7) already separates its lowest 22 levels. This limit need not be uniform to obtain the finite-drive theorem.

**Weakest inequality.** For the principal B451 lower bound the tight final comparison is the joint three-square loss in (16), with relative excess \(107/62500\) over the target. The worst scalar continuation is below \(976938/10^6\) against \(49/50\), and the mixed conductance has relative excess above \(3239/10^6\). For B449 the final relative excess is larger, \(94627/8000000\), but the intermediate choice \(c_W(1073/3375)>1/320\) has only \(311\) to \(312\) parts per million of relative room. This is the more delicate conductance cutoff across the variants. Even rounding its argument up to \(8/25\) would lose this cutoff. These comparisons concern the proof constants. The extremal coefficient loss (9) is actually saturated. Neither the roundings nor the \(J/5\) ceiling locate a phase transition. No repair to §5.


**Checking the bottleneck without discretionary rounding.** At \(x=1/5\) take the unrounded \(\rho\)'s and the same G–G relaxation in the three-square polynomial. Call the resulting lower probability \(p_*\), and set \(h=10\epsilon/25\). Define \(P_{\rm tr}\) as the transfer product above, \(U=1/22\) or \(1/38\) the upper target and \(b\) the maximum continuation ratio. For each estimate the sufficient condition is a ratio above 1. I used
\[
 R_{\rm loss}=\frac{\delta c_W(\lambda_W^{\max})}{\epsilon}
 \left(\sqrt{p_*(1-h)}-\sqrt{(1-p_*)h}\right)^2,\qquad
 R_{\rm paths}=1/b,\qquad R_{\rm trial}=U/(\delta P_{\rm tr}).
\]
Here are the integer floors of \(10^4 R\), certified by rational squaring in the check script.

| Case | Loss | Paths | Trial |
|---|---:|---:|---:|
| B451, worst repulsion \(V=0\) | 10231 | 10236 | 10398 |
| B450 | 10280 | 10298 | 10728 |
| B449 | 10483 | 10398 | 10249 |

Thus even before discretionary rounding, for B451 the three-square lower bound is slightly closer to failure than convergence of the interval paths. For B449 the tightest of the three aggregate tests is the upper trial bound. The very small B449 margin in (15) reflects a choice of intermediate cutoff. These ratios compare the estimates actually used, with the contraction tested against 1, which suffices for summability. They do not measure slack in the unknown exact microscopic spectrum.

## §6. Group, kernel and phase

**SOUND — local change of variables, lines 422–451.** The data penalty \(\mathcal D\) has gap exactly \(\delta\), using the same saturation and flat-sector bounds 2 and 4. Its kernel has all binary fluxes +1 by (8). Binary flatness is a derived condition. It does not select a pair of trivial periods.

* Fourier rotation sends the odd squares to translations with signed exponents \((-a,1,c,-ab)\) and the even ones to diagonal powers \((a,1,-c,-ab)\). At each clock exactly one incident odd square has positive **incidence** sign. Around an even face the successive adjacent odd squares run left, bottom, right, top, left, so edges 0,1 are followed forward and 2,3 backward. The steps \((1,1),(1,-1)\) generate the same-parity sublattice. The even torus periods belong to it, giving one connected rotated torus with \(n/2,n,n/2\) vertices, edges, faces.
* On an odd square invert the five-bit map by \(\eta=\ell_0,\ a=\ell_0\ell_1,\ c=\ell_1\ell_2,\ d=\ell_2\ell_3,\ b=(abcd)\ell_3\ell_0\). Flatness pins just the saved product. The added uniform bit imposes simultaneous spoke reversal. For a nonreference corner the two incident sign flips change its spoke alone. At corner 0 they change **the other three**. Composing there with the imposed reversal gives the desired one-spoke flip. The invariant conditions agree on the pinned space. The bare operators can differ away from it.
* Now \(g=(lu,lh)\) with spare \(l\) is reversible by \(u=lj,\ h=ls\) for \(g=(j,s)\). Inversion of \(u\) accompanied by both endpoint spoke flips fixes \(g\) and toggles the spare. Thus \(G_v\) pins exactly the spare to \(|+\rangle\). The odd-square reversal acts by reflection on the left at tails and by its inverse on the right at heads, up to flips of already uniform spares. The odd translation has frame tuple \(\ell_1(\ell_0,\ell_1,\ell_2,\ell_3)\). For the common choice \(\epsilon=\ell_1\) it adds \(\epsilon\) to \(j\) on outgoing edges and \(-lh\epsilon\) on incoming edges. This is left \(r_0^\epsilon\) and right \(r_0^{-\epsilon}\). It does not alter any spoke, so on each control sector its fixed space equals that of the forward generator. Together the two generators impose the ordinary \(D_4\) vertex invariance. The law is \((j,s)(k,b)=(j+sk,sb)\) mod 4 with a reflection of square one and no extra phase.
* The inverse of \(g\) is \((-hu,lh)\). Along the four turns the spoke products are \(h_0l_1=a,\ h_1h_2=c,\ l_2h_3=d,\ l_3l_0=b\). Multiplication gives sign \(abcd\) and translation \(l_0(u_0+a u_1-ac u_2-acd u_3)\). When the sign is +1 this is \(l_0a(a u_0+u_1-c u_2-ab u_3)\). The prefactor is a unit even over \(\mathbb Z/4\). Thus the even constraint plus binary flatness and the identity face holonomy are equivalent. For arbitrary four edge letters, three are free at a fixed holonomy and the four spares are free, giving \(8^3 2^4=8192\) preimages. The same turn cancellation along a cycle identifies the binary periods.

These reversible bounded-range operations give the entire pinned kernel in both directions, with no division by 2 or global gauge fixing. No repair.

**SOUND — torus count and category, lines 453–467.** Gauge fixing a spanning tree for counting leaves two commuting holonomies modulo conjugation. The condition on \((j,s),(k,b)\) is \((1-b)j=(1-s)k\bmod4\). With both signs positive all 16 pairs are allowed, and simultaneous negation fixes four, giving 10 orbits. With exactly one negative sign the rotation must have exponent 0 or 2 and the reflection exponent has two parity classes. With two negatives the exponents have the same parity, their difference is 0 or 2 and simultaneous shifts by 2 identify the two representatives of each choice of parity and difference. Thus \(16+8+8+8=40\) pairs give \(10+4+4+4=22\) orbits.

The central classes each have irreducible degrees \(1,1,1,1,2\). The noncentral rotation class has centralizer \(C_4\), the two reflection classes have \(C_2^2\). Their sizes are 2, giving in total eight dimension-one and fourteen dimension-two simples, squared sum 64. The central twist counts are nine \(+1\), one \(-1\), the rotation class gives the four fourth roots, the reflection classes together four \(+1\), four \(-1\). This gives \((14,1,6,1)\). I also checked the supplied parent products and trivial associator, the fusion and block indexing (21,400 F, 736 R), and self-braiding trace and balancing against the archived coordinates. The category identification follows from the ordinary double endpoint, independently of any coordinate certificate. Equality of torus counts alone could not identify the braiding.

**SOUND — uniformly gapped local path, lines 469–473.** A bounded number of gate layers with local Hermitian logarithms gives an isospectral start. Adding \(J\mathcal D\) in the sorted frame preserves the exact ground vectors and can only raise the complementary Rayleigh quotients. During the source ramp to zero, the legal data complement costs at least \(J\delta\) above \(JE_*(x)\) by positivity and scalar comparison. The legal invariant factor has scalar gap at least \(J/10\) and the forbidden complement still costs \(4J/5\) because \(\mathcal D\) acts only on the free data factor and preserves legality. At \(x=0\) the transformed starting operator dominates \(J/2\) times the projection away from the empty-marker space. Interpolation to \(J\)-strength marker pins preserves that bound with the data penalty kept. Pad by product pins, perform the above circuit, then interpolate to the usual double plus remaining pins. Positive endpoints with common kernel \(P_0\) and gaps \(g_i\) dominate \(g_i(1-P_0)\), so commutation between the endpoints is unnecessary. The ordinary commuting projectors have gap at least one in unit coefficients. Local strengths and ranges remain bounded at fixed \(V\) and positive initial \(x\). This proves gapped-path equivalence to the untwisted double.

**FIXABLE GAP — citation for the infinite-volume formulation, line 475.** The stated finite-torus path suffices for the gapped-path claim. For a literal invocation of Bachmann–Michalakis–Nachtergaele–Sims (arXiv:1102.0842, §§4–5, especially (5.4) and Theorems 5.2, 5.5), compatible colored tori by themselves are not an increasing exhaustion by restrictions of one interaction. Periodic seams move with the volume and have long range in the fixed plane metric. No gap for open restrictions was proved or is needed. The smallest repair is to state the periodic-limit argument explicitly.

Take centered square tori growing through multiples of the coloring period, smooth the joins by reparametrization and take a common positive filter gap below the path minimum. The isolated eigenvalue can be tracked smoothly in each volume, and scalar energy shifts drop out of the flow on observables. Use the finite-volume spectral flow and its locality estimates in the **torus** metric. Uniform range, bounded strength and derivative, bounded coordination and quadratic ball growth give common Lieb–Robinson constants. For a fixed local observable and bounded ordinary evolution times, cutting the interaction outside a large ball changes its dynamics by an exponentially small tail by Duhamel and this bound. Thus local dynamics agree in the large-torus limit. For the filtered generator term from each local derivative, first truncate the time integral, using the integrable filter tail, then use that local convergence. More explicitly, localize each filtered term by differences of conditional expectations onto successive balls. The shell norms decay faster than any power uniformly by splitting time at a small multiple of the radius, applying the exponential bound inside and filter decay outside. The polynomial count of centers and sites preserves summability. Consequently spectral flow on a fixed observable is uniformly approximated by flow for terms inside a fixed large ball, by the spectral-flow Lieb–Robinson bound. Those finitely many localized terms converge uniformly along the path. The same applies to the inverse flow. The two limits are inverse quasi-local automorphisms transporting the weak limits of the periodic ground states. This supplies the missing passage without asserting an open-boundary gap or stability under arbitrary perturbations.


## Reproduction of the independent checks

Run these separately inside REF21. The first reconstructs the marked transitions including illegal inputs. The second solves only local rational systems, with polynomial equality checked at degree plus one distinct points. The third checks the independent-set sums, strict margins, orbit count and the archived block counts and twists. It does not rerun a general pentagon verifier.

```sh
. ../theory.env && "$AUTOTQFT_PYTHON" -B check_words.py
. ../theory.env && "$AUTOTQFT_PYTHON" -B check_returns.py
. ../theory.env && "$AUTOTQFT_PYTHON" -B check_bounds.py
```
