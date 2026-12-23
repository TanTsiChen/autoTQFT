# Referee report on C366, C367, C368 and C370

Source locations refer to [FLAGSHIP_PHYS13.md](../C/FLAGSHIP_PHYS13.md). I use dimensionless energies in units of \(J\), \(x=t/J\), and the literal two-ended kinetic tests of lines 67–72, including their action on illegal words. The expansion parameter multiplies only the weak contacts. The hop and the collision are in the unperturbed operator. I denote the dimensionless detuning by D, the collision amplitude by \(\kappa\), and the number of cells by \(N=L_xL_y\).

## §§1–2, lines 47–100 — physical graph and local coordinates

**SOUND for the specified ideal Hamiltonian.** At a legal square the three sets of slots are \(0,a,e\), \(0,c,f\), \(0,r\). A hop interchanges \(0f0\) and \(00r\) with any A spectator. Both carry the same clock power. Pulling back by the product of powers on occupied slots makes that hop and every weak contact scalar. In particular a word containing both f and r gets **two** copies of the power. On \(ac\to ef\) the remaining operator is
\[
 U_e^*U_f^* U_a U_c=Z_0^a X_1 Z_2^{-c}X_3^{-ab}.
\]
For F, \((HL)^*KN=LNHK\) on the last edge, with all flips involutive. These are operator identities before choosing an eigenbasis on the data. In the following \(W_p\) is the displayed order-three word, \(Q_p=(I+W_p+W_p^\dagger)/3\) and \(G_v=L_vN_vH_vK_v\).

To see the tensor product assertion, map legal standard words into physical words. Sort the occupied slots using the signs and apply the indicated controlled unitaries. The inverse unsorts and undresses. An occupied square excludes each vertex that can flip a read bit or act on one of its trits. A diagonal square shares only the same clock axis. Other shared sign operations either are controls or act on a different bit. Distinct F gates use commuting flips and different trits, also in C367. A change of occupancy can toggle a neighbor's gate condition only when that neighbor is empty and its gate is the identity. Thus the same change of basis works for creation and removal, with no extra action on remote data. Conditioning on vacant neighbors and completing level permutations gives local unitaries on the full space, schedulable in bounded depth. No repair required. Counting two-site contacts here presupposes the bare-blockade convention. The kinetic projectors themselves have larger support.

## §3, lines 104–173 — smallest clusters

**SOUND, including the scalar.** My [exact check](check_c.py) constructs the Cartesian words, applies each contact with every allowed spectator, and compares the resulting undirected edges to [cell.json](../C/results/r23/cell.json). I get 27 weak square edges, three hops, two conversions and the four F edges. It uses rational elimination on single centers, without any input from the authors' calculations.

Height parity removes odd orders. With \(R=H_0^{-1}\) on the excited complement and zero on P, the order-two coefficient is \(-A=-PVRVP\). In the complement resolvent the linear energy insertion is \(+E R^2\). Substituting \(-x^2 A\) thus adds \(+A\,PVR^2VP\) to the negative fourth-order return. Both factors are scalar, so this also equals the Hermitian fold. Only heights \(0,1,2,1,0\) occur in the irreducible fourth-order term. This argument is at fixed size.

* **Square, (6).** Inverting the r,f block gives \((2/3,1/3)\), and c,a,e each give \(1/2\). Hence \((\alpha,\beta)=(13/6,47/36)\). Summing single amplitudes over possible annihilations gives \((1,1/3,7/6;\ 1/3,7/6;\ 1,7/6,1/3)\) in line 123 order. Eliminate the endpoints of the first chain, retaining ef0. The two eliminated endpoints give \(85/144\), the af0–a0r block gives \(4/9\), the three isolates \(89/144\). My full positive gain is
  \[
  b^* D_2^{-1} b=\frac{119}{72}+
  \frac{4}{15-\kappa^2}\left|\frac58+\frac{\kappa w}{4}\right|^2 .
  \]
  Subtracting from \(611/216\) gives the value at \(w=1\) equal to \((6945-540\kappa-616\kappa^2)/(432(15-\kappa^2))\) and adds \(5\kappa(2-w-\bar w)/(8(15-\kappa^2))\). At unit conversion the good coefficient is \(827/864\), the directed gain \(5/112\), the extra cost **\(15/112\)**. This needs no simultaneous diagonalization of different plaquettes.
* **Vertex, (7).** The two sources give \((\alpha,\beta)=(2/D,2/D^2)\). The height-two state z still costs D. Its source is \((1+G)/D\), so subtracting its return from \(4/D^3\) leaves \(2(1-G)/D^3\), or **\(1/2\)** for the wrong charge at \(D=2\).
* **Pairs and (8).** Each touched center needs two weak hits. In a mixed excursion only the two single-excitation channels propagate. For spectral costs \(s,u>0\) their two entrance and two exit orderings give \((1/s+1/u)^2/(s+u)=1/(s^2u)+1/(su^2)\). This cancels the mixed fold pointwise including all spectral weights, also on shared data by the frame argument. An excluded pair has only the fold. My WW, WG, GG contributions are \(611/108,43/18,1\) per pair. With \(2,4,2\) pairs per cell their sum plus \(827/864\) is \(20587/864\), or \(18859/864\) without GG. The second coefficient per cell is \(-19/6\). C368 changes only the single-square fourth coefficient. Direct summation of the two centered tests on \(3^4 2^3\) inputs also gives \(144,48\).

No repair to (6)–(8). These coefficients concern bare weak insertions with the specified kinetic controls and order-one propagation in the occupied block. Counting the two relay interactions as weak would require at least four distinct trit contacts, a conversion and a hop to close the four-arm word on this square. The path through \(ac0,ef0,e0r\) attains six. The fixed-size coefficients alone do not imply a volume-uniform Taylor approximation.

## §4, lines 177–213 — full Hilbert space

**SOUND, legal comparison and forbidden sectors.** In the legal coordinates replace all remaining data links by identities to define the scalar operator \(\mathcal K\). The center matrices \(S_i\) exclude the vacuum row and column, with \(-v_i\) the deleted source column on occupied rows. At height one a relay may cost one in row sum and at most three remaining drives cost \(3x\), leaving \(2/5\). At height at least two the crude bound \(4-2-4x\) suffices. For G the bound is \(2-2x\ge8/5\). Each unitary bond is bounded in the quadratic form by charging its magnitude to each endpoint. At zero drive this works on each fixed set of occupied centers, giving a uniform gap above the free data. At positive drive the legal scalar graph is connected, including f (empty C if needed, then hop). Replacing each data amplitude by its norm bounds the energy below by \(E_*\), the scalar minimum.

The two-ended rule preserves violation labels. An intercenter violation freezes both centers. A wrong orientation freezes that letter and fixes its read bit(s) against flips since all relevant F centers are blocked. Only correct branches can be created on the other atoms, including when a strong move has a frozen spectator. With one wrong excitation alone the row is at least \(2-3/5=7/5\). With at least two, at most one strong move can survive a wrong letter (a hop or conversion, depending on its position), so even \(4-1-4/5\) suffices. I find the minimum \(7/5\) on the 30 wrong words per sign choice, hence on the 240 labeled inputs. The bound pays for a whole offending center, even if part of it fluctuates.

A useful detail for line 187 is to retain **all** deleted degrees as multiplicity spaces when applying this form bound. Vacant blocked neighbors cannot create. Resolve the remaining occupations in the allowed slots conditional on the signs. After factoring out the scalar coupling, a residual arrow is a unitary or a restriction of one and has norm at most one. Further spectator tests may delete matrix elements. Taking fiber norms and allowing all scalar arrows only lowers the bound. The induced scalar form is the compression with deleted centers vacant and has minimum at least \(E_*\). Thus the forbidden lower bound is at least \(E_*+7/5>E_*+1\). The conclusion does not use a large energy penalty assigned by hand. No repair required.

**SOUND, scalar gap including dark modes.** An orthogonal change within each occupied space preserves the exclusion rule. In each eigenvalue space align a basis vector with the source, if present. A zero-source mode can neither change mode nor disappear. Its sector costs at least \(2/5\) above the full scalar minimum by deletion and compression. All remaining configurations communicate with the vacuum. For \(x>0\) the real connected ground vector is strictly positive there.

In a finite time slab with vacuum ends the Duhamel expansion in just creation and annihilation puts weight \(|v_{i\alpha}|^2 e^{-s_{i\alpha}l}\,dt\,dl\) on a mode interval, with positive cost \(s_{i\alpha}\). The factorial is precisely for unordered intervals. A cut observable may depend on the labels. For two independent copies form the graph of overlapping, incompatible intervals. All edges join opposite copies. Swapping the colors of every component touching cut 1 is a weight-preserving involution and exchanges the full configurations there. It preserves cut 2 unless a component spans the cuts. The covariance is half the mean product of the two copy-differences, so only spanning events need bounding.

A spanning simple path has \(\sum l\ge T\). For each copy its factorial density for specified distinct intervals is bounded by the product intensity, since remaining admissible configurations are a subset of the original ones. Allow two first colors, then forced alternation. The first start interval has measure at most \(l\), the next at most \(l+u\). Dropping further constraints and tilting costs \(e^{-mT}\). Against \(d_k(1+u)\) the integral at the next center is
\[
 d_k\{l[M_0(k,m)+M_1(k,m)]+M_1(k,m)+M_2(k,m)\}.
\]
This proves the claimed two-coefficient test, including the same-center term. The initial integral with the extra factor \(l\) is finite. The geometric sum needs a contraction strictly below **one**.

I solved \((S-m)a=v,\ (S-m)b=a\) with \(m=1/40\), using \(M_0=v^ta,\ M_1=a^ta,\ M_2=2a^tb\). The continuation uses \((d_W,d_G)=(10,9)\) with neighbor multiplicities \((5,4)\) at W and \((4,5)\) at G including self. For \(\lambda_i=\sum_{k\in N[i]} M_0(k,0)\) and the odds I set \(m=0\). Here are upward integer roundings in units of \(10^{-5}\), applied after each full rational expression.

| case | center | \(b_0+b_1\) | \(b_1+b_2\) | \(\lambda_i\) | \(M_1(i,0)\) |
|---|---|---:|---:|---:|---:|
| \(D=2,\ x=1/5\) | W | 98344 | 92010 | 61232 | 5771 |
| | G | 98787 | 89937 | 56333 | 2125 |
| \(D=3,\ x=1/4\), C370 | W | 96920 | 46694 | 71825 | 4084 |
| | G | 96475 | 46017 | 65066 | 1449 |

The nonnegative Neumann expansion converges by row dominance even after subtracting \(m\). Sources and occupied hopping magnitudes are monotone, so the endpoint bounds are uniform. Dropping GG reduces sums at G and leaves W unchanged. The finite-volume prefactor may grow with volume. Sending the vacuum ends to infinity first at fixed volume produces the ground-state covariance since the vacuum overlap is positive. For a real normalized excited vector \(\xi\) in the connected block, the diagonal observable \(\xi/\phi_{\rm connected}\) has zero mean and autocorrelation exactly \(e^{-(E_\xi-E_*)T}\). Thus every connected excitation costs at least \(1/40\). This tests modes a local observable might miss. No limit exchange or uniform lower bound on the vacuum overlap is needed.

## §5, lines 217–281 — conditioned amplitudes and the connection

**SOUND, (10)–(11).** Use the normalized positive scalar ground vector \(\phi\). For closed neighborhood \(N[i]\) vacant, write \(\phi_0\) for the empty-center amplitude and \(\Phi_i\) for the vector with just i reoccupied at the same exterior. On exteriors of \(N[i]\), \(B\) is a compression minus the scalar bottom, hence positive semidefinite with nonpositive off-diagonal entries. For the vector of occupied amplitudes the only coupling out of \(i\) is the source, and all its neighbors are forced empty. Thus
\[
 (S_i\otimes I+I\otimes B)\Phi_i=v_i\otimes\phi_0 .
\]
The inverse is entrywise nonnegative by the integral of the product semigroup. The empty equation gives \(B\phi_0\ge0\). Applying the Kronecker sum to \(S_i^{-1}v_i\otimes\phi_0\) now gives a supersolution. For every available \(j\in N[i]\) the *same empty configuration* is eligible for that upper bound at j. Summing \(v_j^tS_j^{-1}v_j\) gives \(B\phi_0\le\lambda_i\phi_0\), so \((S_i+\lambda_i)^{-1}v_i\otimes\phi_0\) is a subsolution. This order argument needs the original occupation basis.

At fixed other occupations the occupied/vacant odds are at most \(\|S_i^{-1}v_i\|^2\), even if the true odds vanish. Averaging conditional probabilities successively proves the product bound without independence. For vertical neighbors the two closed neighborhoods intersect in two W and two G centers, leaving \(8,6\) in the union. This also bounds a single G neighborhood. Even with the rounded odds,
\[
 (1+5771/10^5)^{-8}(1+2125/10^5)^{-6}
 >56269712/10^8>11/20.
\]
No repair required.

**SOUND, (12)–(15).** For a unit vector write the component at configuration y as \(\phi_y f(y)\), with data-valued f. The scalar equation at y reads \((H_{yy}-E_*)\phi_y=\sum_z h_{yz}\phi_z\). Inserting it into the quadratic form gives one squared difference per undirected edge, with coefficient \(h_{yz}\phi_y\phi_z\). In particular there is no factor of two in \(\mathcal E=\sum_{\{y,z\}}h_{yz}\phi_y\phi_z\|f(y)-U_{yz}f(z)\|^2\), the excess above \(E_*\) when the hopping block is \(-h_{yz}U_{yz}\). The scalar gap applied to \(\phi\|f\|\), after the reverse triangle inequality, gives the variance bound. The norm is essential here since the phase transport acts on vectors.

Both shifts are below \(5/8\) for \(D=2\). Restricting the positive shifted inverse first to height one yields the lower coefficients \(8/21,168/377,64/377\) at a (also c,e), r and f after removing x. Feeding these sources into the height-two chain gives, at \(\kappa=1\),
\[
 (A,B,C)=(342400/1790763,\ 13824/112931,\ 74590336/363524889).
\]
Only positive contributions were dropped. After division by \(\phi_0^2x^4\), a vacuum leg to a single of coefficient u has weight at least \(u/x_0^2\), a weak single-to-double leg at least the product of the two coefficients, a strong double-to-double leg at least their product times its coupling. In particular the middle conversion retains \(\kappa\), with no extra x.

For each fixed exterior split the vacuum between the two left arms a,c and the two right arms e,r. The chain ac0–ef0–e0r is the only bridge between the sides. Transport every value on one side by the same unitary to remove the conversion phase. The terminal difference is \((1-W^{\pm1})f_{\rm empty}\). Each side's two length-two paths are parallel, and both resulting conductances are in series with the bridge edges. For G the level z is reached from two sources, so its coefficient is at least \(2(8/21)^2\). Splitting the vacuum in the four-edge circuit gives exactly the claimed series bound. This uses no distinction between scalar and vector Dirichlet minimization after the transport. Each edge of the full configuration graph belongs to just one center and exterior.

I checked the reduced conductances by solving the node equations with terminal voltages 0 and 1. For the **retained graph with the lowered weights** my answers are
\[
 c_W=\frac{1005158400}{95892310339}>\frac1{100},
 \qquad c_G=\frac{12800}{234213}>\frac1{20}.
\]
These equalities describe the comparison network. The physical energy in (15) is bounded below. For C368 first evaluate the amplitudes at the lower endpoint, then reduce *all other* edge weights by the factor \(\kappa\). Homogeneity gives
\[
 c_W/\kappa\ \ge\
 \begin{cases}
 81314634137600/9900110405468241>1/125,&\kappa\ge1/2,\\
 3685580800/573683103693>4/625,&\kappa>0
 \end{cases}
\]
for \(\kappa\le1\). The second line uses the zero-conversion amplitudes while retaining the explicit conversion factor. No repair required.

## §§5–6, lines 283–314 — sectors, strictness and exact degeneracy

**SOUND, (16)–(17).** On sign eigenwords, the symplectic pairing of vertical neighbors has the two contributions \(abd,-c\), since the shared trits have the X,Z and Z,X orders. For a right neighbor with bottom sign \(a'\) it is \(-a'+ca'c=0\). The diagonal overlaps commute. A star flips zero or two edges of a square. At corners \(0,1,2,3\) conjugation sends W respectively to \(W,W^{-1},W,W\). Thus binary fluxes reduce the full legal Hamiltonian. Only after restricting to flat fluxes may all Q values be used to reduce it further. Only on the all-good Q subspace is the separate G decomposition needed.

If a chosen flux is negative the vertical pair has primitive commutator on every sign word there. The other W and its inverse take the first W's unit eigenspace to orthogonal eigenspaces, so \(QQ'Q=Q/3\). The row operator \((u,v)\mapsto Qu+Q'v\) from the direct sum has norm squared at most \(1+\|QQ'\|=1+1/\sqrt3\) by its Gram matrix. Consequently the sum of the two squared mismatches is at least \(3-\sqrt3>5/4\). This is an operator bound even for sign superpositions. Using a commuting-projector penalty for a single W in this sector would be unjustified.

Test a unit vector in one reducing sector at excess \(\mathcal E\le x^4/160\). Then \(g=\|f\|\) has second moment 1 and variance at most \(40/(160\cdot5^4)=1/2500\). For the required vacancy event A,
\[
 \|\mathbf1_Ag\|_2\ge\sqrt{\Pr(A)}\,\mathbb E g-\sqrt{\operatorname{Var}g}
 >\sqrt{(11/20)(2499/2500)}-1/50>18/25.
\]
The radicand is \(27489/50000>(74/100)^2\). The squared mass exceeds \(324/625>1/2\). On the joint vacancy the two local bounds use the **same** \(f(y)\) at each configuration and disjoint links. The resulting excess is strictly greater than \(x^4(1/100)(5/4)(1/2)=x^4/160\). A wrong flat Q gives 3 in place of \(5/4\), a negative G gives 4 and uses \(c_G\). Localizing to a sector is legitimate for spectral minima. One need not claim that every low-expectation superposition has zero bad component. The same proof with the factored conductance gives the strict C368 constants \(1/200\) and \(1/250\) times \(\kappa\).

**SOUND, exact equality in (1).** Write \(\mathscr C=\bigcap_p\operatorname{ran}Q_p\cap\bigcap_v\ker(1-G_v)\). On this subspace every remaining link and its adjoint acts as the identity. In the legal coordinates the whole restriction is exactly \(I_{\mathscr C}\otimes\mathcal K\). Therefore the eight data states counted below have identical energy \(J E_*\) including every virtual winding process. Perron uniqueness, the scalar gap, the sector bounds and the forbidden comparison exclude all other ground states. Equivalently, at zero excess (12) enforces parallel transport on every edge and the individual vacuum loops enforce every W and G at the global vacuum. Connectivity then determines the rest. There is no appeal to a vanishing finite-size splitting.

**SOUND, (18).** \(Z_v+Z_v^\dagger\) is invertible and inversion-even. It preserves G and the signs. On either summand of the transformed data vector the two incident X checks change eigenvalue by a nontrivial cube root, separately for every sign assignment, so both Q's vanish. Only the two conversion links at each of these two centers contribute against the common scalar vector, each with squared mismatch 3. The amplitude comparison gives the sum of endpoint products at most \(q_i q_j\) since the exterior sum of squared empty amplitudes is at most one. The positive inverse expansion around \(x=0\) starts in degree at least the height, so dividing by \(x^2\) preserves endpoint monotonicity for the four entries. My ceilings for \(10^5 q/x^2\) are \(32604,26560,3579,1788\). Even rounding **before** multiplication gives
\[
 \frac{6(32604\cdot26560+3579\cdot1788)}{10^{10}}
 =\frac{654271119}{1250000000}
 =\frac{21}{40}-\frac{1978881}{1250000000}.
\]
Thus the strict upper bound follows by the variational principle, including the explicit factor \(\kappa\). At zero conversion and positive drive the only loop constraints are the stars. For their average the only nonzero traces come from the two constant vertex patterns, with values \(12^N,4^N\). The dimension \((12^N+4^N)/2^N=6^N+2^N\) is exact. No repair required.

### Which inequality is weakest?

**SOUND, with a distinction between the window and the quoted prefactors.** For the lower gap the least local penalty used is the curved **pair** multiplied by the W conductance and joint empty mass. In the retained W network at unit conversion the two middle links alone account for a fraction \(c_W((AB)^{-1}+(BC)^{-1})\) strictly between \(86/100\) and \(87/100\) of the total resistance. The scalar gap bound \(1/40\) is much larger than the final gap. The sensitive step in certifying the **drive window** is the tilted continuation at G, specifically the coefficient of length in (9). At \(1/5\) it lies between \(98786733/10^8\) and \(98786734/10^8\). The printed \(99/100\) is an optional majorant. The mathematical threshold is 1. As an exact stress test at \(x=503/2500\) with the same \(m,d_W,d_G\), I get
\[
 b_0(G)+b_1(G)>100042434/10^8,\qquad b_0(W)+b_1(W)<99596305/10^8 .
\]
Both constant terms are below \(94/100\), the larger shift below \(62/100\), the vacancy bound above \(55/100\), and the unrounded upper coefficient below \(52411525/10^8\). The network bounds would lose at most a factor \((500/503)^2\) on changing the ceiling, and the standard deviation bound would still be below \(21/1000\). Thus the stated continuation test fails very near the ceiling even with rounding relaxed. This is a limit of this certificate, with no implication of gap closure there. At the actual ceiling the **upper** coefficient is itself quite close to its target (unrounded \(<52340237/10^8\)). The strict final lower inequality uses slack before multiplication. Its rounded factors multiply to equality by design.

## §7, lines 318–343 — identification and path

**SOUND, including both binary periods.** The data penalty \(\mathcal D=\sum_p(1-Q_p)+\tfrac12\sum_v(1-G_v)\) has gap at least \(1-1/\sqrt3\), using (16) divided by three on curvature and commuting projectors elsewhere. Even periods make the rotated checkerboard well-defined and connected. After the odd-site Fourier transform the odd star exponents are \((-a,1,c,-ab)\) on X and the even face exponents \((a,1,-c,-ab)\) on Z. Each edge has opposite reference powers at its two odd ends.

1. Each old binary edge occurs at one odd square. Its four signs become four spokes and a flux bit after adding one uniform bit. Given spoke 0, solve around three edges and store the product around all four as the fifth bit, so the change works even off the positive-flux subspace. On positive flux, \((\ell_0,\ell_1,\ell_2,\ell_3)=\ell_1(a,1,c,ab)\). The uniform bit imposes reversal of all four spokes at that center. This operation solves only a local equation.
2. The map \((u,s,h)\mapsto((su,sh),s)\) is bijective on 12 states. On reversal-invariants the old star at this edge can be represented by \((u,s,h)\mapsto(-u,-s,-h)\), using the reference-center reversals when needed. In the new coordinates this flips only the spare bit, hence pins it to the uniform vector. One cannot identify that flip on the unrestricted lifted space. Conversely imposing all reversals and those spare pins imposes the original stars.
3. Center reversal now multiplies group variables on the left at outgoing and on the right at incoming edges by the reflection, with any extra spare flips acting trivially. The odd Q average is the translation subgroup average. A shift by s changes \(su\) by \(+1\), and a shift by \(-h\) changes \(su\) by \(-sh\), precisely right multiplication by the inverse translation. For each spoke word the common \(\ell_1\) interchanges the two nonidentity translations at most. The *average* is independent of that choice. These actions give the ordinary \(S_3\) gauge invariants.
4. From the left odd center the four face traversals have directions \(+,+,-,-\). Adjacent spokes at each junction multiply to the intervening sign. I get reflection \(abcd\) and translation
   \[
   \ell_{\rm start}(u_0+a u_1-ac u_2-acd u_3).
   \]
   At positive flux this is \(a\ell_{\rm start}(a u_0+u_1-cu_2-ab u_3)\). This proves equivalence in both directions with trivial face product after imposing the pins. There are no cocycle phases.

The commuting rotation pairs give 9 ordered pairs modulo simultaneous inversion, hence 5 orbits. With at least one reflection, the other element is the identity or the same reflection. Each of the three remaining parity patterns gives three pairs and one orbit. Total \(18\) pairs, **8** orbits. This directly counts the torus kernel. I also checked the edge actions, all 20,736 choices of eight spokes and four trits on a face, and the orbit counts using permutations of three points in my script. The conjugacy classes of sizes \(1,3,2\) and their centralizers give simple dimensions \(1,1,2;\ 3,3;\ 2,2,2\) of squared sum 36.

**SOUND, gapped path and R1 in the periodic bulk sense.** After the frame unitary the legal projector is independent of the data, so the added data penalty preserves both blocks. Adding a positive term killing all exact minimizers keeps the initial gap. With this penalty at full strength, decreasing x to zero costs at least \(\min(1/40,1-1/\sqrt3,1)\) above the ground energy on the three types of complement. Invariance of the common kernel suffices even when links fail to commute. At zero drive, the excitation Hamiltonian and the independent vacuum pins are positive with the same kernel (all data, all markers empty). Convex interpolation preserves the smaller gap, with the data penalty retained. After adjoining product pins and conjugating, the two final positive Hamiltonians have exactly the same kernel by the local calculation above. Their convex combination has the corresponding form lower bound on its orthogonal complement.

All the finite gates admit bounded local logarithms. The path has bounded range, bounded interaction and derivative per site, and a volume-independent gap at fixed initial \(x>0\). The periodic-limit qualification in line 341 matters. The nested-volume formulation in [BMNS §5](../B/results/papers/1102.0842.txt) uses restrictions of a single interaction, so torus seams require the local-limit argument in C366. For clarity, truncate the spectral-flow action on a fixed observable to a ball by the flow Lieb–Robinson estimate. The generator tail is uniformly summable against quadratic growth. For the finitely many local terms first cut off the time filter, then use the microscopic Lieb–Robinson bound to compare their finite-time evolutions on larger balls, away from seams. Let both cutoffs grow. The inverse flow obeys the same estimates. Extensive bottom-energy shifts do not enter the generator commutators. This supplies a bulk quasi-local equivalence along compatible periods. No assumption on open edges is needed. The known untwisted double at this endpoint identifies the phase. I do not use the separate abstract F/R consistency test to infer the microscopic phase.

## Variants and scope

**C367 and C368, lines 15–21, 155–166, 211, 281, 300–314 — SOUND.** Omitting GG releases precisely the GG mixed returns. It reduces the closed G neighborhood from \((4,5)\) to \((4,1)\) in W,G order. The frame, vacancy majorants, energy networks and category still work. For positive conversion the formulas and the extension to small \(\kappa\) were checked above. No bound uniform as \(\kappa\downarrow0\) is implied.

**C370, §8 lines 364–403 — SOUND.** In a fixed sign fiber the coherent amplitude to h is \((1+\sigma ab)/2\) from C level \(\sigma\), with the overall J understood. Both weak arms remain. Dressing o by \(X_3^{-r}\), and h and f by \(X_3^r\), makes both occupied hoppings scalar and leaves the same W on conversion. I find \(36\) words with \(54,9,3,4\) edges of weak, r–h, f–h and conversion type respectively. At height one my solution in the stated order is \((8,7,3,7,1,7,7)/21\). At height two the phase is on just one edge of the chain in line 381. With 6 on the diagonal its determinant is \(1189\) by the continuant recursion. Its first inverse row at unit phase is \((204,35,6,1)/1189\), so the directed gain from the sources is
\[
 (2/3)(35/21+6/7+5/7)/1189=136/74907 .
\]
Solving on all 16 height-two words gives constant gain \(14681995/22022658\) before the two directed terms. The rational script uses the two values \(w=\pm1\) to extract this affine dependence on \(w+\bar w\), an algebraic evaluation on a tree. With \((\alpha,\beta)=(12/7,30/49)\) the good coefficient is \(170453/449442\). Mixed folds are \(720/343,116/147,8/27\). Thus (21) has scalar coefficients \(-50/21,183372997/22022658\) and extra costs \(136/24969,4/27\), as stated.

The occupied minima are \(1/4,5/2\), and my illegal word minimum is 2. Even the coarse estimate \(6-3-5/4=7/4\) suffices at higher occupation. The preceding table gives the contraction and \(\lambda<3/4\), with the rounded vacancy product \(>66594994/10^8>33/50\). Feeding the shifted height-one solve into height two gives \(y=4/15,\ z=836/2895\) and chain coefficients
\[
 (117782624,28120192,40239552,124287584)/1437960975.
\]
The voltage calculation with all three middle links gives \(25271147730558976/73514971891948001095>1/3000\) and the G circuit gives \(64/3405>1/60\). At excess \(x^4/4000\) the variance is at most \(40/(4000\cdot4^4)=1/160^2\). Since \((33/50)(1-1/160^2)>(81/100)^2\) and \((81/100-1/160)^2>3/5\), the curved-sector contradiction is strict. No repair required.

**Physical qualification, lines 21, 67–78, 348–362 — SOUND as a limitation.** The fragile physical assumption is exact channel selection and exclusion. A square reads \(4\cdot3+4=16\) external occupations. For a literal finite penalty the determinant of the \(f,r,-r\) block is \(4+3V/J\) and the cross cofactor is 1. The induced second-order term per trit is \(-t^2(X+X^\dagger)/(4J+3V)\), with splitting \(3t^2/(4J+3V)\). This spoils the free-trit expansion at fixed finite V. It does not decide the phase at an arbitrary finite ratio. C370 still requires two ideal selections, the disk and exact cancellation.

## Overall verdict and surviving statement

**SOUND.** For the physical tensor product with precisely the stipulated ideal rules, on even \(L_x,L_y\ge6\), \(J>0\), all the following positive-drive cases have \(E_1=\cdots=E_8=JE_*\) exactly and untwisted \(\mathcal Z(\mathrm{Vec}_{S_3})\) order, integral L1, R1 at weak order four. Here \(E_*\) is the dimensionless scalar bottom for that case. With \(g=(E_9-E_8)J^3/t^4\) my surviving bounds are

| case | drive | strict bounds |
|---|---|---|
| C366, C367 | \(0<t\le J/5\) | \(1/160<g<21/40\) |
| C368 on either graph, \(1/2\le\kappa\le1\) | same | \(\kappa/200<g<21\kappa/40\) |
| same proof, \(0<\kappa\le1\) | same | \(\kappa/250<g<21\kappa/40\) |
| C370 with (20) | \(0<t\le J/4\) | \(g>1/4000\) |

The endpoint lower bounds for C366 and C370 are strictly exceeded, respectively \(J/100000\) and \(J/1024000\). The proof establishes a uniform gapped path at each fixed positive choice of couplings. It supplies neither a generic perturbation radius nor a finite-tail implementation. No change to the mathematical claims under review is required.

To reproduce my exact checks from REF19 run

```sh
. ../theory.env && "$AUTOTQFT_PYTHON" -B check_c.py
```
