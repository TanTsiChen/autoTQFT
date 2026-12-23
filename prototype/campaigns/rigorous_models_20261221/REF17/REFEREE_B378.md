# Referee report on B378/B379 and B381/B382

Locations refer to [FLAGSHIP_PHYS12.md](../B/FLAGSHIP_PHYS12.md). Equations (1) and (17) concern **different Hamiltonians**. The square array in §§1–6 uses trits and a binary connection to realize the double of \(S_3\). The triangular array in §7 replaces two arms in [B363](../B/FLAGSHIP_PHYS11.md), which realizes the double of the order-eight dihedral group. The B382 gap must be read with that distinction.

## B378/B379 · local graph and return

**SOUND** · §§1–2, lines 40–90 and 98–167. For fixed signs exactly one of A and B is active in a legal occupied square. If A is active it is \(a,e\) with \(C=0,f\). If B is active it is \(c,e\) with \(C=0,ab\). The two sources reach \((a,0,f)\) and \((0,c,ab)\). From the first, the moves on A and C supply \(Z_0^a,X_1\) in either order. The \(e\)-transfer requires C empty. The second half supplies \(Z_2^{-c},X_3^{-ab}\) in either order. The two four-step loops are identities and the bridge has unit coefficient in the hopping adjacency. Thus the path product is \(W\), with its adjoint for the reverse. The three-level transfer at a vertex has \(f=H-iK,\ f^\dagger f=2,\ f^2=-2iHK\). Transporting between the two sources gives \(L(f/\sqrt2)^2 iN=G\). The quarter phase is essential.

The triplet adjacency \(3I-M_G\) has eigenvalues \(0,\pm2\). The source vector has squared norm 2, first moment 0 and second moment \(4+4G\). At positive G its weights are 1 at each of costs 1 and 5. At negative G the full weight is at 3. Thus the gains are \(6/5,2/3\). For a square the two half-blocks are \(T-P_2,T+P_2\), with **row 2** for the bridge and **row 3** for the source. At \(z=0\) their row-3 inverse entries are \(17/54,41/136\). Half their difference is \(49/7344\). The empty-sector gain on a square is \(17/27-c_W(0)(2-W-W^\dagger)\). Since \(2-W-W^\dagger=3(1-Q)\), the cost is \(49/2448\) for a wrong Q. The vertex cost is \(4(2/15)=8/15\) for a wrong G, or \((4/15)(1-G)\). No distinct center can empty the source. This recovers every term of (6), including its constant. The expansion counts the two t insertions with all internal J exchanges already in the inverse. No repair needed.

## Magnetic selection

**SOUND** · §§2–3, lines 100–106, 174–193. On a horizontal shared side the two exponents in commuting the left word past the right one are \(-a'\) and \(ca'b'=a'\), since \(b'=c\). Above a square the shared sites give \(abd\) and \(-c\). A diagonal intersection has one common axis. Thus a negative \(abcd\) gives \(-2c\ne0\bmod3\) for the **upper** neighbor pair. Under a vertex flip at corner 1 all four factors invert, and at the other corners incident signs compensate the trit inversion. Every Q commutes with G. The flux signs are conserved by these data links.

On each curved binary word the upper W translates the eigenspaces of the lower W cyclically. Averaging its three powers gives \(Q_p Q_q Q_p=Q_p/3\). The row operator from the two ranges has squared norm at most \(1+\|Q_p Q_q\|=1+1/\sqrt3\). Consequently
\[
 3(2-Q_p-Q_q)\ge(3-\sqrt3)I>(5/4)I.
\]
The last inequality follows from \(3<49/16\). This holds blockwise for either commutator sign, hence for coherent superpositions of those binary words. On the flat sector the Q's commute and so do the G's. This gives the asserted gap \(1-1/\sqrt3\) of the data penalty and rules out a curved kernel without postulating any microscopic magnetic plaquette. No repair needed.

## Exact finite-drive ground vectors and the full tensor product

**SOUND** · §3, lines 195–210. Sort the allowed signs by permutations controlled on \(a,c,ab\). For each occupied square label j let \(D_j\) be the internal transport from the first source, independent of route by the two flat loops. The new coordinates use \(D_j^\dagger\), so \(D_k^\dagger U_{kj}D_j=1\) on an internal hop. At a vertex begin with L and use \(f/\sqrt2\) or its adjoint on the two internal bonds. Both are unitaries on data. These operations preserve center occupancy and fix empty centers. Diagonally touching squares use the same trit axis at the intersection. An off-square vertex cannot flip a read bit, even when it flips the other bit on a shared sign atom. All vertex generators across centers commute. The remaining conflicting centers are excluded at both ends of a legal move. Thus these controlled gates can be extended off the legal space, guarded by vacant neighbors and scheduled by bounded coloring. No global choice of data eigenbasis is involved.

In this frame the legal space is all data tensored with the internal independent-set configurations. Every hopping block is a negative scalar times a unitary. Only the right sources carry nonidentity links \(U_i=W^{\pm1},G\). Define \(\mathcal C=\ker{\cal D}\). On \(\mathcal C\), \(Q=1\) implies \(W=1\) itself and \(G=1\). All these links therefore act identically on every vector of \(\mathcal C\). The restriction of (3) divided by J is exactly \(I_{\mathcal C}\otimes\mathcal K\) at **any** drive. The scalar graph is connected through the empty configuration for \(t>0\), so its normalized ground vector \(\phi\) is unique and strictly positive. Taking norms of data amplitudes bounds the energy on the whole legal space from below by \(E_*\). The gap argument below excludes all other sectors. With V the unitary taking physical states into this frame, the exact ground space is
\[
 V^\dagger\bigl(\mathcal C\otimes{\rm span}\{\phi\}\bigr).
\]
One can characterize equality directly in (9). Because \(\phi>0\), zero excess requires every link difference to vanish. Even after deleting all right-source links the graph stays connected. At fixed other occupations one can always move an occupied label to the left endpoint internally and then empty that center. All these links carry the identity. Hence f is a single constant vector, and the right links, already at the empty exterior, force \(U_i f=f\) for every i. Conversely this suffices. This proves exactness independently of the quantitative small-drive estimate. The perturbative coefficient alone would not establish the equality. No repair needed.

The enclosures at lines 203–210 also hold. Completing the occupied square of the quadratic form at fixed exterior loses at most \(x^2 r_i\) times the corresponding empty weight, where \(x=t/J\). A product trial vector on the \(n/2\) even vertices gives per such site \(-x^2(6/5)/(1+x^2\,26/25)\). Even periods make these sites mutually allowed in both graphs. The other sources have zero expectation. The upper edge costs at most \(10J+2(12J+8t)\) per cell, counting both directions of the projected partial permutations.

**SOUND** · §1 lines 40–59 and §3 lines 212–220. The incident-pair test at **both** ends preserves every forbidden pair. A sign read in an occupied square cannot be changed by a vertex because each end of the read link is excluded. Occupied inter-center conflicts freeze, at diagonal cost at least 1 per center. For local violations I generated all arrows of (2) and their reverses, checking only forbidden pairs incident on changed markers. For each illegal word with all external neighbors vacant I subtracted the allowed strong degree from \(3n_A+3n_B+n_C\). The distribution over the eight sign triples was

| Residual cost | 1 | 2 | 3 | 4 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| Number of words |24|16|80|104|144|72|

No weak arrow survived on any of these 440 words. A block row bound is valid even on entangled data by the unit trit norms. Charge each frozen center once, drop its terms, and relax any remaining constraints on data. The surviving scalar problem embeds by setting deleted centers and forced empty neighbors to vacuum. Its minimum is consequently at least \(E_*\). Illegal sectors are at least \(J\) above \(JE_*\). This also justifies using the empty space for the zero-source inverse. No repair needed.

## Scalar gas and conductance

**SOUND** · §§2, 4, lines 128–153 and 228–244. For clarity put \(r=z+3,\ d=z+4\) here only. The determinant of \(T+zI+\delta P_2\), \(\delta=\pm1\), and the row-3 cofactor are
\[
 D_\delta=((r-1)(d-1)-1)((r+1)(d+1)-1)+\delta[r(d^2-1)-d],
 \qquad N_\delta=r(r+\delta)d-r-d.
\]
Thus \(c_W=\tfrac12(N_-/D_- - N_+/D_+)=(r+d)^2/(D_-D_+)\), with \(D_-=(z+3)(z^3+10z^2+28z+18)\) and \(D_+=(z+4)(z^3+11z^2+36z+34)\). For G the cofactor is 2 and determinant \((z+1)(z+3)(z+5)\). At \(z=-1/2\) the two lists of W pivots are \((5/2,11/10,65/22,51/26)\) and \((5/2,31/10,189/62,149/54)\). This proves (5) and the occupied bounds. The first three untilted moments \(j!\,u^t S^{-1-j}u\), \(j=0,1,2\), are
\[
 W:\ (17/27,73/243,982/2187),\qquad G:\ (6/5,26/25,252/125).
\]

In the scalar problem diagonalize occupied blocks and rephase active modes. A dark mode freezes its site and deletes neighbors, so compression costs at least \(1/2\) above the scalar bottom. In the active space the empty-cap expansion pairs creation with the next destruction on the same site and retains the mode between them. Its intensity summed over modes is \(x^2u^t e^{-lS}u\,ds\,dl\). Sorting starts cancels the unordered factorial. Equal-site and neighboring overlaps are precisely the exclusions.

In two independent copies, every overlapping conflict is between copies. With mode labels carried along, switching copies on all components touching the first cut is an involution preserving the product weight. If no such component reaches the second cut, one copy-difference changes sign and the other is fixed. Half the expectation of their product is the covariance. Thus only configurations containing a connecting path matter, including a single spanning interval. For a prescribed list of distinct intervals the factorial density is bounded by the product of intensities, since the ratio of the residual restricted partition integral to the full one is at most one. The starting copy has two choices and further copies alternate. The first start range is bounded by l, and a continuation of length r has range \(l+r\).

The path lengths sum to at least the separation T. Extract \(e^{-T/40}\) by tilting every intensity by \(e^{l/40}\). Against the weight \(1+r\) a continuation gives
\((b_1+b_2)+l(b_0+b_1)\) with the factorials in line 240. The following are my exact-arithmetic upward roundings at \(x=1/5\), in thousandths. The last column is the untilted shift in (8).

| Closed neighborhood (W,G) | \(10^3(b_1+b_2)\) ceiling | \(10^3(b_0+b_1)\) ceiling | \(\lambda_i\) |
|---|---:|---:|---:|
| W (5,4) |682|561|1073/3375|
| G in B378 (4,1) |258|245|502/3375|
| G in B379 (4,5) |781|616|46/135|

Both coefficients are below \(9/10\). The first integral of \(l(1+l)\) against the tilted intensity is finite. Summing the geometric bound yields a finite constant times volume times \(e^{-T/40}\), uniformly in the outer caps. At each fixed volume take both caps to infinity. A real first excited vector divided pointwise by the positive active ground vector defines a diagonal observable with zero mean. Its normalized autocorrelation is exactly \(e^{-(E_2-E_*)T}\). Taking T large at that volume proves gap at least \(1/40\). Only the exponent must be uniform. The zero-drive cost bound supplies the endpoint. No repair needed.

**SOUND** · §4 lines 246–266 and §5 lines 272–287. Return to the original scalar hopping basis. Fix vacant neighbors and denote the outside compression, shifted by \(E_*\), by B. Its spectrum is nonnegative and its off-diagonals nonpositive. For the occupied vector \(\Phi\) and empty amplitude \(\phi_0\),
\((S_i+B)\Phi=v_i\phi_0\), with \(v_i=xu_i\). The empty equation has \(B\phi_0\ge0\) entrywise. The inverse of the Kronecker sum is the integral of \(e^{-lS_i}\otimes e^{-lB}\), which has nonnegative entries. Applying the sum to \(S_i^{-1}v_i\phi_0\) gives an upper solution. Applying this estimate to each allowed occupied neighbor at that same empty configuration gives \(B\phi_0\le\lambda_i\phi_0\). Then \((S_i+\lambda_i I)^{-1}v_i\phi_0\) is a lower solution. Summing squared upper bounds gives the occupancy bound \(x^2u_i^t S_i^{-2}u_i\). The compression's positivity alone would be inadequate for the entrywise step. The hopping signs supply it.

For a vector \(\phi f\), substituting the scalar ground equation in the diagonal term leaves exactly the squared differences in (9), one per **undirected** link. The reverse triangle inequality yields \({\cal E}\ge{\rm Var}_{\phi^2}\|f\|/40\). For fixed exterior, split the empty node into two terminals with values \(f(y)\) and \(U_i f(y)\). Lower all occupied amplitude ratios to \(q=(S_i+\lambda_i I)^{-1}v_i\). Every edge term is nonnegative. The internal Laplacian has off-diagonals \(q_a S_{ab}q_b\) and diagonals \(q_a^2(S_{aa}+\lambda_i)\) by the equation for q. Its two terminal couplings are \(-x q_l,-x q_r\). Schur elimination cancels the q factors, leaving off-diagonal \(-x^2 c_i(\lambda_i)\) and zero row sums. This proves (10) including its factor \(\phi(y)^2\). Each retained edge changes one center at a unique exterior, so there is no duplicate charge. No repair needed.

## Full gap and weakest comparison

**SOUND** · §5, lines 289–310. The nonnegative resolvent is decreasing entrywise by its derivative \(-(S+z)^{-2}\). The narrowest scalar inequality is
\[
 c_W(1073/3375)-1/320
 =\frac{6115040234951441492185866659}{6279858716881935875636563022669120}
 >\frac{973}{10^9}.
\]
For the two G neighborhoods the respective conductances at maximal drive are \(76886718750/715947674383\) and \(4920750/58855951\). A pair of side neighbors has \(5+5-2=8\) square and \(4+4-2=6\) vertex centers in the union. The occupancy union bound gives
\(p\ge1-(8\cdot73/243+6\cdot26/25)/25=99367/151875>13/20\).
Single neighborhoods satisfy the same estimate by their counts.

Suppose a normalized vector in a competing sector has \({\cal E}\le x^2/512\). For \(g=\|f\|\), \(\mathbb E g^2=1\) and \({\rm Var}(g)\le40/(25\cdot512)=1/320<1/300\). On any indicated vacancy event the norm of g is at least
\[
 \sqrt{(13/20)(299/300)}-\sqrt{1/300}>4/5-3/50=37/50,
 \qquad (37/50)^2=1369/2500>1/2 .
\]
It is crucial to bound this **state-weighted** vacancy, since the scalar probability alone would not control the vector in question.

* In a fixed curved flux sector restrict both upper-pair contributions to the common vacancy event. The link norms are the same for W and its adjoint. Equations (7), (10) and (12) give more than \(x^2(1/320)(5/4)(1/2)=x^2/512\).
* At positive flux everywhere all Q's reduce every link. A violated Q gives factor 3 at a single center. On the all-Q kernel the remaining G's can be diagonalized and a negative G gives factor 4. Both bounds are strictly stronger.
* On the common kernel the orthogonal scalar excitations cost at least \(1/40>x^2/512\). The illegal sectors were separated independently.

The sector decompositions here are in the transported frame. In particular one need not diagonalize individual W's together with all G's in curved sectors. The smallest final product used is the curved-pair bound. The small conductance slack does not describe the entire gap margin, since the vacancy and incompatibility estimates were also rounded down. Multiplying back by J gives (1), including \(J/12800\) at \(t=J/5\). No repair needed.

## Which double and which eight states

**SOUND** · §6, lines 315–336. Fourier on odd trits gives odd X exponents \(-,+,+,-\) and even Z exponents \(+,+,-,-\), each multiplied by the four frames. The rotated odd graph is connected because \((1,1),(1,-1)\) generate the same-parity sublattice and both periods preserve parity. The odd outgoing edges are at corners 1 and 2. Walking around an even face through corners \(0,1,2,3\) follows the first two and reverses the last two. This orientation matters for the nonabelian product.

Odd perimeters partition binary links. Three ratios and a spare uniform sign give the four spokes, and the last ratio is recorded by the pinned flux. Modulo the corresponding simultaneous spoke reversals, G sends \((u,r,h)\) to \((-u,-r,-h)\). It fixes the group word \((ru,rh)\), projecting the leftover r to a uniform bit. An odd spoke reversal acts by reflection on the left at outgoing edges and on the right at incoming ones, up to these spare flips. Odd invariance under trit shifts \(r,-h\) gives translation increments \(1,-rh\) on the group word, precisely left translation and inverse right translation. Together the generators give all of \(S_3=\mathbb F_3\rtimes C_2\). On the face, \((ru,rh)^{-1}=(-hu,rh)\). Multiplying in traversal order reproduces the frame signs by the accumulated binary products. Positive binary flux and zero trit exponent impose exactly trivial group holonomy. For the local count one may fix the four initial spokes and three binary components, determine the fourth component, and choose three free trits. The remaining trit is forced. This gives \(2^7 3^3=3456\) assignments per holonomy. No cocycle phases occur.

This conversion is local across seams. On an arbitrary closed rotated walk, successive meeting spokes reconstruct the old binary link signs along the corresponding old path, using flatness on each odd square. Neither period is set to one. Tree gauge fixing leaves commuting pairs \((a,e),(b,f)\) with \((1-f)a=(1-e)b\) modulo common conjugation. At \(e=f=1\) there are nine solutions modulo overall negation, giving five orbits. In each of the three other binary sectors the three solutions are one translation orbit. Thus 18 pairs yield eight ground vectors. The identity, reflection and rotation centralizers are \(S_3,C_2,C_3\), producing dimensions \(1,1,2,3,3,2,2,2\) and squared sum 36. The local kernel equivalence fixes the untwisted category beyond this count.

The phase path is valid. Interpolate the bounded-depth frame gates by layers, add \(J{\cal D}\) in the frame and decrease t with this penalty fixed. In the legal space the kernel block retains its scalar gap. Its orthogonal data complement already has the comparison lower bound and gains at least \(J(1-1/\sqrt3)\). The sorted legal subspace is a product with all data, so a data-only penalty preserves it and its orthogonal complement. At zero t the excitation Hamiltonian and ordinary marker pins share the empty kernel and positive uniform gaps. Finally the padded data parent and the commuting double parent after the circuit have a common kernel. Each convex interpolation has at least the smaller complement bound. The local gates, penalties and finite-range interpolations require no open-boundary gap. No repair needed.

## B381 · what the bare arms implement

**SOUND** · §7, lines 340–397, (14)–(15). This part uses the triangular B363 array, with \(\epsilon=t/U\). There are two central and eight satellite states at single occupation. For each arm sort \((\alpha,\beta)\) by \((\alpha z,\beta w)\). The costs become \(1,3,3,5\) and the four optical signs become \(D(1,-1,-1,1)\). This is a permutation conditional on individual bare bits that leaves the empty and central levels alone. In particular a central \(P,Q\) move sees no residual permutation. Transfer to each central line is a constant row, invariant under that sorting. The central cost sort by \(C_*\) commutes with the local arms. It is legitimate **after sorting** to use joint eigenlines of \(P,Q,R,S,C_*\). In particular P reverses both factors of R. Treating the individual Z factors as conserved during a P move would be incorrect.

For the two-arm satellite diagonal shifted by \(\xi\), let \(s=(1+\xi)^{-1}+2(3+\xi)^{-1}+(5+\xi)^{-1}\). Each transfer matrix element is \(-1/8\). Thus the central self-energy subtracted is \((2s/64)uu^t\), \(u=(1,1)^t\). Contracting one transfer with the signed source gives
\[
 \alpha_0=\tfrac18\left((1+\xi)^{-1}-2(3+\xi)^{-1}+(5+\xi)^{-1}\right)
 =\frac1{(1+\xi)(3+\xi)(5+\xi)} .
\]
The direct satellite contraction is \(2\epsilon^2s\). The remaining contraction is exactly \(v^\dagger M^{-1}v\) of (15), with real components \(\epsilon(P\pm C_* Q)\) and imaginary vector \(i\epsilon\alpha_0(R+S)u\). In a common line the inverse is real symmetric, so the mixed terms cancel. At zero shift \(s=28/15,\ \beta_0=s/32=7/120\), and \(h=t/15\) is the induced source in **this zero-energy Schur expression**. It does not describe an isolated qutrit drive at arbitrary energy.

The normalized positive rank-one subtraction has eigenvalue
\(\beta_0(\xi)((1+\xi)^{-1}+(2+\xi)^{-1})\le7/80\).
Inverting gives relative excess at most \((7/80)/(1-7/80)=7/73\) against the bare shifted inverse in quadratic form order. The decreasing product \(\alpha_0(\xi)/\alpha_0(0)\) is convex with derivative at zero \(-1-1/3-1/5=-23/15\). This verifies the dispersion bound. No repair needed.

## B382 · all extra levels and the triangular gap

**SOUND** · §7, lines 369–375, 399–412. With \(b=y-x\), test the individual reads at center 0 against toggles at center w. Apart from the same center, R's two factors meet Q at \(b-x,x+y\). S's two factors meet P at the same two displacements, and both meet Q at \(b+y=2y-x\). Include the negatives for reversed order. In particular the last two anticommutations cancel only for the **product** S. The selector and the sign in Q add first-shell conflicts at \(\pm x,\pm y,\pm b\). All are covered by the twelve neighbors of the regular version. Ten would leave a genuine gap in this argument. Guarding the sorting and source rotations by vacancies now gives a bounded-depth legal frame. A cluster with multiple marker occupations has no allowed annihilation, transfer or additional creation. Neighbor conflicts also freeze. The bare costs are at least one per frozen occupied marker. Dropping those terms after charging this bound and embedding the remaining scalar graph with deleted sites empty treats the rest of the full tensor product.

At \(\xi=-3/4\) the satellite diagonal is positive and
\[
 \beta_0(-3/4)\big(4+4/5\big)=(49/306)(24/5)=196/255<1.
\]
Hence \(M_{\rm full}>3I/4\). In a normalized Walsh basis the diagonal \(3-\alpha'-\beta'\) becomes 3 with two unit negative hoppings. The constant mode couples to each central line by \(-2/8=-1/4\), and the product mode gets \(2i\epsilon D\). Since \(P\pm C_*Q=P(1\pm A_*)\), just one central source has amplitude \(2\epsilon P\). For \(T(l)=\exp(-l M_{\rm full})\) the real/imaginary cross cancels and the interval weight is exactly
\[
 4\epsilon^2(T_{ii}+T_{ll}+T_{rr}+2B_*T_{lr})
\]
where the subscripts \(l,r\) label the two product modes. Matrix entries in this basis are nonnegative. Expand only in central-to-satellite transfers. With no transfer the two central diagonal weights are \(e^{-l},e^{-2l}\). With excursions all intermediate indices and weights can be paired, while the initial and final central waits favor state 1. Thus \(T_{11}\ge T_{22}\) for every length. The deficits are \(4\epsilon^2(T_{11}-T_{22})\) for a wrong star and \(16\epsilon^2 T_{lr}\) for a wrong flux. They add when both are wrong. No repair needed.

**SOUND** · §7, lines 410–425, comparison of sectors. For every distinct eigenvalue of \(M_{\rm full}\) rotate the projected source to one fixed direction in its eigenspace with nonnegative magnitude. The coefficient of that exponential in the interval kernel is its squared norm, a function of \(A_*,B_*\) only. The local controls used to implement the rotation commute at simultaneously allowed centers by the overlap check. On the common data kernel this is the scalar comparison exactly, including dark modes. All \(B_*\)'s commute with all these links. In a sector with wrong flux, fix one such site and take the pointwise bound \(k_{+-}\) there. On the positive-flux subspace all stars commute, and at a wrong star use \(k_{-+}\). Use \(k_{++}\) elsewhere. This is domination of **complete intervals**. Pointwise domination of the weight of each eigenmode separately would be a stronger, unjustified step.

For an interval, the two endpoints commute with every other site's endpoints between them, by occupancy exclusion. Consequently one can bring the opening coefficient to the closing one, sum over that label, then take a norm. This applies also to crossing intervals. Disjoint intervals need not commute. For arbitrary initial and final marker labels there are at most two boundary pieces per site. A one-ended piece has one source of norm at most \(\sqrt{12}\epsilon<1\) and a length integral at most \(4/3\). A spanning piece has propagator norm at most one. After discarding boundary restrictions a prefactor \([11(1+(4/3)^2)]^n\) suffices for n centers. There are at most \(11^n\) block labels, and for fixed labels one sums at worst the spanning possibility and two separate ends per site. The remaining integral is the scalar empty-cap partition integral. Hence the limit of minus log norm per time bounds even states orthogonal to the empty caps. Frozen modes cost at least \(3/4\) by compression. This proves the required lower comparison without any volume-uniform empty overlap. No repair needed.

**SOUND** · §7, lines 414–431, numerical constants checked as rationals. I used the original sorted ten-level matrix with diagonal \((1,2,1,3,3,5,1,3,3,5)\) and all central-to-satellite entries \(-1/8\). In units of \(\epsilon\), take the real vector \(2e_i\) and the imaginary vector with satellite blocks \((1,-1,-1,1)\) and \(B_*(1,-1,-1,1)\). Summing their separate inverse moments at the largest drive gives
\[
 \lambda=5707/21900<4/15,\qquad \nu=95654/399675<1/4.
\]
The tilted continuation coefficients, computed with the factor 13 and \(m=1/40\), are at most \(811/1000,520/1000\) in the order used above. All scale as \(\epsilon^2\). Hence the scalar ground state is simple with gap at least \(1/40\), including the dark sectors.

Interpolating the kernel at one site is legitimate since a convex mixture can be implemented by two sets of scalar modes with the corresponding squared weights. Differentiation of the log partition integral inserts the kernel difference times a vacancy probability. The total intensity conflicting with an inserted interval of length l is at most \(13\int (l+r) k_{++}(r)\,dr=\lambda l+\nu\). Dropping all restrictions on conflicting intervals bounds the partition ratio by \(\exp(\lambda l+\nu)\), giving vacancy at least \(\exp(-\lambda l-\nu)\). The start measure per unit time is \((1-l/T)_+\) and the kernels have integrable exponential tails. Integrating the interpolation and taking the limit gives the factor \(3/4\) from \(e^{-\nu}\ge1-\nu\), and the shift \(4/15\).

For \(R_0=M(\xi)^{-1}\) the two shifted deficits divided by \(\epsilon^2\) are \(4(R_{0,11}-R_{0,22})\) and \(4\alpha_0^2 u^tR_0 u\). Each product-mode to central contraction is \(\alpha_0 u/2\), accounting for the factor 4 in the flux expression. My direct ten-level values agree with those reduced forms.

| Shift | Star | Flux |
|---|---:|---:|
| 0 |160/73|32/1095|
| 4/15 |529552800/356835557|289777500000/26244898381793|

The weaker comparison is the flux loss. After the vacancy factor the strict slack is
\[
 \frac34\frac{289777500000}{26244898381793}-\frac1{128}
 =\frac{1573741618207}{3359346992869504}>0.
\]
This includes the full dispersion and the extra levels. Using only the static replacement \(h=t/15\) would give no such control. No repair needed.

## B382 · global constraints and category

**SOUND** · §7 lines 427–432, using [B363 §§3, 7](../B/FLAGSHIP_PHYS11.md#category). I checked the inherited kernel since its rank and phase do not follow from the ten-level resolvent.

* Color v by \(i-j\bmod3\). The p edge at v joins \(v+x,v+b\), the q edge joins \(v-x,v+y\). Within each color \(b-x,x+y\) span the index-three sublattice, so each graph is a connected square torus for the stated periods. \(B_v\) is its square boundary and the toggles in \(A_v\) are its vertex star. Even incidence gives \([A_v,B_w]=0\). Taking Boolean differences of the sign \(p_vq_v+p_{v-y}q_{v-b}\) under the neighboring stars gives the commutator exponent \(q_v+p_{v-y}+p_{v+x}+q_{v+x-b}\) for displacement x, exactly the exponent of \(B_{v-b}\). At y and b the two derivatives coincide, equal to \(p_v\) and \(q_v\) respectively. The reversed cases are translates. Thus on positive flux all stars commute.
* Integrate flat bits locally to potentials \(s_j\) at the six neighbors in order \(x,y,b,-x,-y,-b\). The sign exponent is \((s_0+s_2)(s_1+s_3)+(s_3+s_5)(s_4+s_0)=\sum_j s_js_{j+1}\) modulo two. This is exactly the change of the fine triangle product phase under toggling the center. For \(G=\mathbb F_2^3\) with \(\omega(g,h,k)=(-1)^{g_1 h_2 k_3}\), the cone exponent on a color-ordered triangle is \(g_{i,1}(g_{i,2}+g_{j,2})(g_{j,3}+g_{k,3})\). In the vertex variation terms on a single edge cancel in pairs, leaving the product of the three own-color potentials. The other two toggles per fine vertex are bare. The passage to color graphs keeps sums along two-step edges and one difference to a nearby retained vertex for each omitted component. These reconstruct each fine edge by a bounded path between the two retained anchors plus the endpoint differences. The paths close locally on the cover, so this reversible flat-space map preserves periods. The extra toggle variables are uniform product bits. Computing both maps into ancillas and erasing the inputs implements the local equivalence.
* Each color has one face and one star relation. The three colors leave two periods \(g,h\in G\). A constant transformation k has sign \((-1)^{\det(g,h,k)}\), since the six orderings of the three periods in a triangulated closed time cylinder give the six monomials of the determinant over \(\mathbb F_2\). The sign is trivial for all k exactly for dependent \(g,h\). There are \(8+7\cdot2=22\) such orbits, each with one invariant line.
* For the first-coordinate subgroup algebra, right shifts on the two graded fibers are regular and left shifts add a character a. Writing \(x,y\in\mathbb F_2^2\), the balanced identification takes \(e_i^{a,x}\otimes e_j^{b,y}\) to \((-1)^{bi}e_{i+j}^{a+b+x_1y_2,x+y}\). The left action picks up \(x_1y_2\) from the associator. For a third character c and coordinate z the two associator exponents are \(bi+c(i+j)\) and \(i y_1z_2+cj+(b+c+y_1z_2)i\), equal modulo two. This gives an ordinary pointed dual. The two coordinate lifts are involutions with product of order four, giving the order-eight dihedral group. Morita invariance of the center identifies its untwisted double. Its squared dimension is 64.

The old positive penalties \(\sum_v[(1-A_v)/2+(1-B_v)/2]\) have gap at least one by the flux decomposition. Add them in the fixed sorted frame, reduce the sources and then interpolate the gapped excitation cost to product pins. The uniform scalar and complement estimates above give the path in exactly the required sectors. No repair needed.

## Overall verdict and surviving statements

**SOUND** for both ideal models as separately stated in the manuscript.

* **B378/B379.** For \(J>0,\ 0<t\le J/5\), on even square-lattice tori \(L_x,L_y\ge6\), the full spectrum of (3) obeys \(E_1=E_8=JE_*\) and \(E_9-E_8>t^2/(512J)\), hence \(>J/12800\) at the ceiling. The phase is the ordinary untwisted \(D(S_3)\).
* **B381/B382.** B381 gives the exact zero-shift arm coefficient and the stated inverse correction. For the separate twelve-neighbor triangular B363 insertion with \(U>0\), periods divisible by three and at least six, \(0<t\le U/20\), all extra levels retained, \(E_1=E_{22}\) and \(E_{23}-E_{22}>t^2/(128U)\), hence \(>U/51200\) at the ceiling. This is the double of the order-eight dihedral group. Attributing (17) to the square \(S_3\) model would be an **ERROR**. The minimal correction to such an attribution is to specify B363, the triangular periods, the old real star drives and the rank 22.

These statements assume the specified ideal kinetic rules, including on forbidden words. B382 retains the old mixed-basis \(P,Q\) drives. Neither result supplies a bound for finite blockade leakage, unwanted level shifts, or a realization from one isotropic interaction. The claimed physical scope is conditional.

The independent checks of transitions, inverse moments and margins run from REF17 with `. ../theory.env && "$AUTOTQFT_PYTHON" -B check_b378.py`.
