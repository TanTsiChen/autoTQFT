# A quadrupolar spin magnet with one blockade radius selects the S₃ double

**Thread A · Round 26 · A425–429 · R1 at order four · Integral L1**

Two spin-one moments can exchange their excited polarizations. Each moment acquires a phase from another spin as it leaves its zero level. A single occupied moment always gives its phase back. When both are occupied, they can exchange polarizations and return by the opposite transitions. **This measures four different spin axes.** One such pair measures a transported ternary plaquette. A second pair measures the charge that reverses its local ternary frame.

The sign of transport comes from a Kitaev three-spin turn. Its middle spin never determines which levels are allowed. The only kinetic exclusion is a disk around an occupied spin one. The two partners are *farther apart* than this radius. Close to either partner, some other pairs can still have one active spin. Those partial occupations matter both in perturbation theory and in the proof of a gap.

[Screen and cards](CARDS.md#round-26--selection-from-an-extensive-degeneracy) · [Prior art](NOVELTY_PHYS.md#round-26--selection-in-a-spinorbital-magnet) · [Contact table](results/phys15_cell.json) · [Independent calculation](scripts/phys15_independent.py) · [Replay](scripts/phys15_run.zsh)

## 1. Result and physical screen

Use even rectangular tori of primitive periods \(L_x,L_y\ge6\) and \(N=L_xL_y\). Energies are in ascending order with multiplicity on the **full tensor product**. For \(J>0,\ x=t/J\) the ground multiplicity is exactly eight throughout each indicated window. The following are bounds for the actual microscopic gap \(\Delta=E_9-E_8\).

| Model | Window | Strict bounds on \(\Delta/J\) | Guaranteed at the upper endpoint |
|---|---|---|---|
| A428, (3) | \(0<x\le 1/5\) | \(x^4/70 < \Delta/J < 19x^4/100\) | \(>1/43750\) |
| A429, (3) with (4) | \(0<x\le 1/5\) | \(x^4/250 < \Delta/J < 19x^4/100\) | \(>1/156250\) |

The [exact fourth-order gap](#exact-gap-of-the-fourth-order-hamiltonian) in A428 is \((9-\sqrt{33})\,t^4/(30J^3)\). The square root comes from two incompatible pairs of ternary measurements sharing a square in a flux excitation. The quantum dimensions remain integral.

At zero drive the isolated parent manifold has dimension \(12^N\). At fixed positive drive the ground space in local coordinates is the **untwisted** double code times one common gapped spin state. The order is \(\mathcal Z(\mathrm{Vec}_{S_3})\). The mechanism of selection needs neither a pre-existing non-Abelian connection nor a microscopic Gauss constraint. The [static junction bound](FLAGSHIP_PHYS12.md) does not apply to this construction.

**Physical scope.** One rectangular translation has one three-level spin, one spin–orbital quartet and four spin ones. There are four one-ion anisotropies, two doublet exchanges, eight weak compass contacts and three instances of one oriented Kitaev turn. The four coefficient values in the transition convention below are \(2J,-J,-t,-t/2\), counting a phase or a reversed axis inside its prescribed polarization. A single disk is applied to the four spin-one sublattices. A429 sets the repulsion at the cutoff to J. There are no hard tests of a data level, opposite polarization, reference level or pair orientation. No clock or pulse order implements the four-corner product. Both orders of creating the two excitations and both orders of their removal participate.

The physical assumption is the ideal blockade interaction admitted in the question, as for [B378](../B/FLAGSHIP_PHYS12.md) and [C366](../C/FLAGSHIP_PHYS13.md). A literal expansion of a blocked turn includes nine passive occupations in addition to its three active sites. A requirement to count each of those as an active spin would exclude this model. The turns are multipolar compass turns of synthetic spins. No claim of native isotropic scalar chirality in a crystal is needed. A429 retains the same kinetic zeros. Replacing them by finite density costs alone gives extra terms already at fourth order (§8).

![One disk on the translated spin array, and the two-excitation exchange](results/phys15_figure.png)

[Vector drawing](results/phys15_figure.svg). The disk is in physical coordinates. The data square below uses lattice indices, so its graphical aspect ratio has no effect on the trit word.

### Operators

Write \(v=(i,j)\), with unit index steps \(\hat x,\hat y\). Each \(T_v\) carries \(q\in\mathbb F_3\), with
\[
 Z|q\rangle=\omega^q|q\rangle,\quad X|q\rangle=|q+1\rangle,\quad
 L|q\rangle=|-q\rangle,\qquad \omega=e^{2\pi i/3}.
\]
On the quartet \(S_v\), \(s^x,s^y\) are two commuting Pauli Z's and \(F^x,F^y\) the corresponding X's. A power \(U^s\) means \(U\) or \(U^\dagger\) in the two eigenspaces of s. Label the corners \(0,1,2,3\) of square \(p\) by \(v,v+\hat x,v+\hat x+\hat y,v+\hat y\) in that order. Put
\[
 a=s_0^x,\quad b=s_0^y,\quad c=s_1^y,\quad d=s_3^x,\quad r=ab .
\]
The product r is one balanced polarization on \(S_0\). For vertex v write
\[
 N_v=F_v^xF_v^y,\qquad H_v=F_{v-\hat x}^x,\qquad K_v=F_{v-\hat y}^y .
\]
Each of \(A_v,B_v,C_v,D_v\) is a spin one with levels \(0,+,-\), matrix units \(E_{ij}\) and occupation \(n=1-E_{00}\). A and B form the pair for p. C and D form the pair for v. Use the following table of weak exchanges. The two columns multiply \(E_{+0}\) and \(E_{-0}\) respectively.

| Spin \(i\) | \(U_{i+}\) | \(U_{i-}\) |
|---|---|---|
| A | \(Z_0^a\) | \(X_3^r\) |
| B | \(X_1^{-1}\) | \(Z_2^{-c}\) |
| C | \(L_v\) | \(N_v\) |
| D | \(K_v\) | \(H_v\) |

An entry containing a sign abbreviates precisely one pair and one turn, never a multi-input switch. For \(Y_m=i(E_{m0}-E_{0m}),\ P_m=E_{m0}+E_{0m}\), write
\[
 E_{m0}U^s+\mathrm{h.c.}=
 \tfrac12 P_m(U+U^\dagger)+\tfrac12 Y_m\,s\, (U-U^\dagger)/i .
 \tag{1}
\]
Use \(U=Z,X,Z^\dagger\) for the three signed entries. The B positive entry is an ordinary two-spin compass exchange with both quadratures on that bond. The four electric contacts use one \(P_m\) each. Equivalently the eight exchange bonds carry nine Cartesian products before resolving local transitions. No controlled gate is counted as a pair.

### Geometry and Hamiltonian

Choose position units so that translations are \((32,0),(0,18)\). In each cell put
\[
 A=(5,9),\qquad B=(27,9),\qquad C=(10,0),\qquad D=(-11,0).
 \tag{2}
\]
The v indices in the table do not change when D is drawn one cell to the left. Use shortest periodic distance. Two distinct spin ones are neighbors for blockade if their distance is at most 20. Only the occupation of the excited doublet enters. Write \(\Pi_i=\prod_{j\sim i}(1-n_j)\) and \(M_{ij}=E^i_{-+}E^j_{+-}\). Use
\[
 \boxed{\displaystyle
 H=2J\sum_i n_i-J\sum_{ij=AB,CD}(M_{ij}+M_{ij}^\dagger)
 -t\sum_i\Pi_i\sum_{m=\pm}\left(E^i_{m0}U_{im}+\mathrm{h.c.}\right).}
 \tag{3}
\]
The pair sum includes exactly two terms per cell. The exchange of excited polarizations preserves occupations and needs no projection. All sums over i in (3) refer to A–D. Thus (3) also specifies the dynamics of configurations violating blockade. A429 adds
\[
 J\sum_{\{i,j\}:\ d_{ij}>20}\nu_{ij}\, n_i n_j,\qquad
 \nu_{ij}=\eta (20/d_{ij})^6,\quad 0\le\eta\le1 .
 \tag{4}
\]
The proposed setting is \(\eta=1\). The interpolation parameter is for the proof. One may include the positive costs inside the disk as well since they act only in the excluded sectors. Set all \(\nu=0\) for A428. There is no tail on the data spins in this version.

**Named platform.** One proposal is a multilayer \(^{87}\mathrm{Rb}/{}^{133}\mathrm{Cs}\) tweezer magnet. Put the ternary and quartet data in separate planes near the cell origins, for example at heights 5 and 9 above them, and the four active spins in the plane (2). A common detuning or easy-plane \(2J(S^z)^2\) isolates the active doublet from \(0\). Both excited levels are blockading, with the same radius. Their symmetric density shift supplies (4). A resonantly selected flip-flop of the two excited sublevels on equal pairs gives \(M+\mathrm{h.c.}\), equivalently \(((S_i^-)^2(S_j^+)^2+\mathrm{h.c.})/4\) in a Zeeman frame. Addressable level shifts, exchange of opposite-parity Rydberg levels or a near-resonant pair transfer with dressing are physical routes. Exchange amplitudes need equalization at separations 21 and 22, and suppression on other bonds. The weak forces couple a resolved \(0\leftrightarrow m\) transition to a spin dipole, quadrupole or quartet moment. A fixed L is the difference of even and odd inversion projectors. It can be implemented by a field with opposite signs on the two level sets. N is just a permutation exchanging the two pairs of opposite labels in one quartet.

**Why the three triples are one type.** All are the traceless tensor \(Y_m\otimes s\otimes (U-U^\dagger)/i\). The outer spectra are \(0,\pm1\) and \(0,\pm\sqrt3\). The middle spectrum is \(+,+,-,-\). The two \(Y_m\)'s are spin-one components in a Cartesian triplet basis. The trit sine is a spin-one dipole in its own bond basis. Conjugate axes related by the trit Fourier transform use SU(3) control, beyond a single rigid SU(2) rotation of a crystal field. A change of the two quartet labels takes \(ab\) to one Z axis. Even the **collected** connected tensor on every active triple agrees up to local frames. An equivalent implementation of the Weyl pair takes \(X'=X,\ Z'=\omega^2 XZ\). Both are off-diagonal three-cycles, \(Z'X'=\omega X'Z'\) and \(LU'L=U'^\dagger\). The cosine and sine are their two unit-amplitude transition quadratures. The \(\sqrt3\) is fixed by the cyclic representation. No adjustable irrational exchange ratio occurs.

For a Kitaev turn, choose two anticommuting quartet axes u and w with \(uw=is\). For \(s=Z_x Z_y\) use \(u=X_x,\ w=Y_x Z_y\) in Pauli notation. If \(R=(U-U^\dagger)/i\), the turn is \([Y_m u,w R]/(2i)\). Conjugating the second bond by \(\exp(\mp i\pi Y_m u/4)\) and taking half the difference gives the same term, also on the zero eigenvalue of \(Y_m\). This gives a control mechanism using phase-sensitive state-dependent exchanges. Related ingredients are [Lienhard et al.](../B/results/phys3/2001.10357.txt), [Steinert et al.](../NOV/refs/2206.12385.txt), [Emperauger et al.](../C/references/r23_2503.15034.txt) and [Liu et al.](../B/results/phys12/2407.17554.txt). The proof starts with the static interactions (3). The conjugation is an individual contact identity. It provides no estimate on simultaneous analog isolation, a finite pulse cycle, finite blockade errors, differential tails or coherence time. These are substantial implementation assumptions.


## 2. Why partial occupations are safe

A nonzero occupied spin will mean an internal label \(+\) or \(-\). Call a configuration legal when no two neighbors are occupied. Each \(n_i n_j\) on a blocked pair is conserved. A single excitation costs \(2J\) at \(t=0\). Two on the same pair cost at least \(3J\), since the exchange there has norm J. This proves the parent multiplicity and gap on the whole space.

The creation operators \(U_{im}\) act on the data. The compatibility test on two different spins i,j is
\[
        d_{ij}>20\quad\Longrightarrow\quad
        [U_{im},U_{jn}]=0\quad\text{for every }m,n .
 \tag{5}
\]
Here are all potentially incompatible spin pairs, with the left site based at v. An index on the right is a displacement. Count each unordered pair once.

| Left | Right |
|---|---|
| A | \(A_{\hat y}, B_{-\hat x}, C_0,C_{\hat y}, D_{\hat x},D_{\hat y}\) |
| B | \(B_{\hat y}, C_{\hat x},C_{\hat x+\hat y},D_{\hat x+\hat y}\) |

Indeed, different magnetic arms on a shared trit conflict only for X versus Z. A reversal conflicts with both powers on its trit. A flip of the controlling quartet conflicts precisely for an odd intersection with the sign it reads. Two charge arms commute. This proves the list independently of the metric. Substitution of (2) gives squared distances at most 370 for the 18 blocked pairs and at least 424 for the rest. The conversion distances squared are 484 and 441. Thus even a common radius in \([\sqrt{370},\sqrt{424})\) works. All blocked pairs are between cells separated by at most one index step in each direction. Further translates satisfy the bound by coordinate separation. Each spin has nine blockers. For example A and its vertical A neighbor cannot both be occupied, but B and that neighbor can. [Full list](results/phys15_layout.log) · [Direct test on three tori](results/phys15_independent.log).

Apply a change of basis \(\Theta\) from new to original coordinates. On the label word y apply to the data the product
\[
                  \Theta_y=\prod_{i:\,y_i\ne0} U_{i,y_i}.
\]
These factors commute for a legal word by (5). Use a fixed local gate ordering on all other words. The unitary preserves every occupation and can be scheduled in bounded depth by coloring its bounded supports. In legal coordinates the weak exchanges are scalar hops \(-t\). For a conversion \((+,-)\to(-,+)\) at a pair ij the only factor left is \(U_{i-}^\dagger U_{j+}^\dagger U_{i+}U_{j-}\). External occupied spins are compatible with **both** partners through that transition. Thus its value is independent of their labels. The two pair types give
\[
 \begin{split}
 W_p&=Z_0^a X_1 Z_2^{-c}X_3^{-ab},\qquad Q_p=(1+W_p+W_p^\dagger)/3,\\
 G_v&=L_vN_vH_vK_v,\qquad P_v=(1+G_v)/2 .
 \end{split}\tag{6}
\]
The operator \(W_p\) is the a-th power of [Lu–Wang–Vishwanath (S48)](refs/2608.05294.txt). This comparison holds even on curved binary words. There is no microscopic \(W,G\) or binary plaquette energy in (3).

A pair consists of two **independent** spin-one level systems. In particular both orders to fill it, both orders to drain it, and both same-polarization states are present. Its graph on nine words has twelve single-spin edges and one exchange. It is not an ordered history of some prescribed sequence of spin operations. The only edge carrying the remaining data action lies between doubly occupied states.

## 3. Complete fourth order

Divide by J throughout §§3–6. Suppress the empty spin labels in the parent space. Write \(H/J=H_0-xV\), with \(P\) the full empty projector and \(R\) the reduced inverse of \(H_0\). For (4) keep the repulsions fixed. Every weak term changes total occupation by one, so all odd returns vanish. Eliminating the complement of P gives
\[
 H_2=-PVRVP,\qquad
 H_4=-PVRVRVRVP+\tfrac12\{PVR^2VP,PVRVP\}.
 \tag{7}
\]
For instance expanding the complementary resolvent at the second-order energy supplies the second term of \(H_4\). Both factors of this fold are scalar here. The frame in §2 is identity on P. The following equalities are finite-volume Taylor coefficients. Section 4 onwards handles the full Hamiltonian without assuming a small extensive remainder.

**Single pair.** Let \(U=W_p\) or \(G_v\), and \(D=4+\nu_{ij}\) on its two sites. The four sources to single occupation have coefficient 1 and energy 2. Hence the gains in \(PVRVP,PVR^2VP\) are 2 and 1 per pair. The four double occupations all receive amplitude \(1/2+1/2=1\). The two equal-polarization states have inverse \(1/D\). The remaining two in order \(+-, -+\) have inverse
\[
 \frac1{D^2-1}
 \begin{pmatrix} D&U^\dagger\\ U&D\end{pmatrix}.
\]
Thus the single-pair coefficient is
\[
 h_4(U,D)=2-\frac2D-\frac2{D-1}+\frac{2-U-U^\dagger}{D^2-1}.
 \tag{8}
\]
In particular \(h_4(U,4)=5/6+(2-U-U^\dagger)/15\). Two doublet levels exchanging in the occupied space are essential. Dropping their coupling gives \(2-4/D\), independent of U. This is fourth order in t about a fixed excited multiplet with order-J splitting. If all exchanges including the doublet flip-flop were weak, the first path with one conversion would take **five** interactions.

**Distinct pairs.** Two different pairs must each be visited twice. Pick one physical spin on each. The cross fold is \(2(2/2)(2/4)=1\). At simultaneous occupation there is no conversion. For an unblocked pair the four color choices and the two orders at each end give the irreducible gain \(16/[2(4+\nu_{ij})2]\), using (5). A blocked pair has only the fold. Thus add
\[
 b_{ij}=\begin{cases}
 1 & i\sim j,\\
 \nu_{ij}/(4+\nu_{ij})& i\not\sim j .
 \end{cases}
\]
Only the selected two *spins* matter. For example two vertically adjacent magnetic pairs have two exclusions, even though either of their two other joint occupations is allowed. There is no four-step term involving three different pairs.

**Full result.** The general fourth coefficient is the sum of (8) over all centers and \(b_{ij}\) over all unordered spins in different centers. It includes every distance in (4). For A428 the 18 cross folds and two copies of \(5/6\) per cell give
\[
 \boxed{\displaystyle
 H_{\mathrm{eff}}^{[\le4]}=
 -4N\frac{t^2}{J}I+\frac{t^4}{J^3}
 \left[\frac{59N}{3}I+\frac15\sum_p(1-Q_p)+\frac4{15}\sum_v(1-P_v)\right].}
 \tag{9}
\]
These are local check prices. Curved sectors need a separate gap argument since adjacent Q's there need not commute. [Symbolic histories](results/phys15_local.log) and [independent Bloch recursion](results/phys15_independent.log) agree. The latter works in the group algebra of the four commuting corner axes and substitutes all \(3^4\cdot8\) trit and sign inputs, also at the full tail point. The next nonzero term need not equal its value on an isolated square.

## 4. Scalar problem with partial exclusion

Let \(\mathcal K\) be the legal Hamiltonian after §2 with **all** the conversion links replaced by their scalar values \(-1\). Its off-diagonal entries are nonpositive. The graph is connected for \(x>0\) by draining to the empty configuration. Let \(E_*\) and \(\phi>0\) be its least energy and normalized ground vector. In any legal state, taking the norm of the data vector on each configuration gives a scalar state with no larger energy, by unitarity of the links. Hence \(E_*\) is a lower bound. It is attained on \(\phi\) times the common kernel of \(1-Q,1-P_v\), shown to have dimension eight in §7.

**Illegal blocks.** Fix a nonempty set of violated edges. Their endpoints are occupied and cannot change occupation. Remove every AB or CD pair containing such an endpoint. Per removed pair the diagonal is at least two. Its internal exchange has norm one and only the partner could still have a weak drive, of norm at most \(2x\). Drop repulsions involving these sites. The resulting lower cost is at least \(1-2x\ge3/5\) per removed pair. Conditional on the occupations held there, the rest has only additional exclusions. Its graph is a compression with some sites fixed vacant, or has some negative hopping magnitudes deleted. Passing to component norms and using the remaining scalar graph gives a lower bound \(E_*\), by embedding with all removed pairs vacant. This argument does not require \(\Theta\) to simplify illegal transitions. At \(x=0\) the direct parent bound suffices.

### 4.1. Uniform excitation cost in the scalar problem

Here a *center* is one AB or CD pair. A closed neighborhood of a center contains that center and all others with a blocked spin pair across them. There are nine centers in it. This is an upper bound for the number of choices for a conflicting interval. **It is not a rule excluding all joint occupations of these centers.**

Use the two-copy interval comparison of [B358, B366](../B/FLAGSHIP_PHYS11.md) and [C366](../C/FLAGSHIP_PHYS13.md) with a mark recording the entire internal path during a nonempty interval. This is necessary because neighboring intervals may overlap for only part of their duration without conflicting. An empty-to-empty imaginary-time matrix element of \(\mathcal K\) on a finite time interval has the following positive expansion.

* Split each center's path into maximal intervals of nonzero total occupation. An interval of length \(l\) has a start time and an internal history of the pair. This history includes every polarization exchange and every singleton–double move up to its last exit. At the same center two intervals cannot overlap.
* Let S be the scalar matrix on the eight nonempty words of the isolated center, with \(2\) on singles, \(4+\nu_{ij}\) on doubles, \(-x\) on each permitted single-step edge and \(-1\) between the two opposite doubles. The source v is x on the four singles and zero on doubles. Summing a mark with no exterior interactions gives intensity \(k(l)=v^t e^{-lS}v\) per unit start and length. This follows by the ordered expansion of the exponential in internal transitions. Ordering distinct intervals gives the usual unordered factorial. A diagonal observable at a time cut can be evaluated on the actual mark, even if the cut intersects several neighboring centers.
* Two marks have pair weight \(b\in[0,1]\), zero for an actual exclusion conflict, otherwise the exponential of minus the integrated mutual repulsion. This uses that (4) is diagonal and independent of the data. Insertion of any list of specified distinct marked intervals into the normalized measure costs at most the product of their unconstrained intensities in the factorial density. The remaining integral is bounded by the unrestricted partition integral because every additional factor is at most one.

S has row sums at least \(2-2x\). For an upper bound on the intensities or any of their positive moments, set \(\nu=0\) and x equal to \(x_0=1/5\), by positivity of the expansion. With \(m=1/100\) define
\[
 R(z)=\frac{4x_0^2}{2-z-2x_0^2[(4-z)^{-1}+(3-z)^{-1}]},\qquad
 M_j=R^{(j)}(m),\quad \alpha=R(0),\quad\beta=R'(0).
 \tag{10}
\]
For this upper matrix \(R(z)=v^t(S-zI)^{-1}v\). Indeed every single is adjacent to one equal double and one opposite double. For a uniform single amplitude q the two double amplitudes are \(2x_0 q/(4-z)\) and \(2x_0 q/(3-z)\). In particular \(M_j\) bounds the integral of \(l^j e^{ml}k(l)\).

Take two independent copies. In their union, for each pair of intervals expand its color-dependent weight as \(b+(1-b)\mathbf1_{\rm different\ copies}\). Draw a bond on taking the second term. Given the two configurations these bonds occur independently with probability \(1-b\) for different copies, zero otherwise. Given the marked union and the bonds, every proper two-coloring has equal weight. This statement includes the interval factorials, equivalently obtained by assigning colors to a single unordered union. Swapping the colors on all components meeting a first cut interchanges its two configurations. It leaves a second cut a time T away unchanged unless a component joins the cuts. Thus the covariance of bounded diagonal observables, written as half the mean product of two copy differences, is bounded by a constant times the connection probability.

A joining component contains a simple path of alternating copies of total length at least T. The first interval has two possible copies and start range at most its length. Each next copy is forced. Use the factorial bound above. Distinguish two classes of marks. Class 0 stays on one single word throughout. Class 1 has at least one internal transition. Define the bounding transforms and their tilted moments by
\[
 R_0(z)=4x_0^2/(2-z),\quad R_1(z)=R(z)-R_0(z),\qquad
 M_{bj}=R_b^{(j)}(m).
\]
The subtraction removes exactly the four constant paths at the **same** upper parameters. Each remaining path still has positive weight.

For consecutive classes a,b of lengths \(l,u\), sum the bond probability over possible next centers and integrate over the next start, averaging the next mark at its given length. The bound is
\[
 d_{ab}(l+u)+\xi_{ab}lu,\qquad
 (d_{00},\xi_{00})=(11/2,2),\qquad
 (d_{ab},\xi_{ab})=(9,8)\ \text{otherwise}.
 \tag{11}
\]
More precisely the integrated next intensity is bounded by (11) times the corresponding upper intensity for class b. One can first majorize each next mark by its weight at \(\nu=0,x=x_0\), the same on every center. For hard conflicts use the nine possible centers and overlap. For a soft pair use \(1-e^{-s}\le s\) and integrate overlap over relative starts, giving \(lu\). The total exterior coupling from the two sites is below eight (§4.2). The estimate holds for every preceding mark. When both marks are constant, the first mark occupies only one site. The same center contributes one hard conflict. Each of nine blocked sites elsewhere accounts for just two of the four equally weighted next words. The repulsions from the one occupied site likewise count with weight \(1/2\) and sum to less than two. This distinction is what permits the full tail at \(J/5\).

Pay \(e^{-mT}\) by tilting every intensity by \(e^{ml}\). Test the continuation integral on \(f_a(l)=w_a(\rho+l)\) with \(w_0=1,\ w_1=2,\ \rho=3/4\). Relative to the constant and linear coefficients of \(f_a\), the bounds are
\[
 B_{a0}=\sum_b\frac{w_b}{w_a}d_{ab}(M_{b1}+M_{b2}/\rho),\qquad
 B_{a1}=\sum_b\frac{w_b}{w_a}
 [d_{ab}(\rho M_{b0}+M_{b1})+\xi_{ab}(\rho M_{b1}+M_{b2})].
\]
The [four rational upper bounds](results/phys15_marks.log) in millionths are \((676346,872186)\) and \((503626,825051)\). Thus continuation contracts by at most \(9/10\). A terminal constant is bounded by \(f_a/\rho\). The first interval contributes a finite volume-dependent prefactor uniform in the time caps. The geometric series therefore bounds the connected correlation by a constant times \(e^{-mT}\) even as the caps go to infinity. At each finite volume divide any real first excited vector entrywise by \(\phi\). The resulting diagonal observable has zero ground mean and an autocorrelation with exactly the first excitation exponent. Consequently the **scalar gap is at least \(1/100\)**. At zero drive use the parent bound. No uniform bound on that observable's norm as volume increases is needed.

### 4.2. Exterior sums

For a site, summing \((400/d^2)^3\) over sites beyond radius 20 gives less than 4. Use one minimizing image per other site, bounded by the plane sum. For shells \(n=\max(|i|,|j|)>8\), (2) gives distance at least \(16n\). The tail bound for four sublattices is \(32(20/16)^6/(4\cdot8^4)\). Adding the rational sum on \([-8,8]^2\), the upper bounds in thousandths for A through D are \((3950,3990,3946,3984)\). At \(\eta=1\) both internal repulsions are between \(1/2\) and \(3/4\). Thus summing from both sites of any center to all **other** centers outside the exclusion distance gives less than \(2(4-1/2)=7\) at full repulsion and only decreases at smaller \(\eta\). [Shells](results/phys15_shells.log) · [Different cutoff and inverse powers](results/phys15_independent.log).


## 5. A comparison that allows one neighbor to stay active

For any center and any fixed legal exterior y let \(\phi_0(y)\) be its amplitude with that center empty and \(\Phi_l(y)\) its amplitude in nonempty word l, set to zero if incompatible. Put \(q=S^{-1}v\). A crucial upper estimate is
\[
                       \Phi_l(y)\le q_l\,\phi_0(y) .
 \tag{12}
\]
In this geometry the exterior Hamiltonian can change on occupying one spin, and change *again* on occupying the second. A common exterior matrix on every word would give an incorrect equation.

For each l maximize the ratio over y separately, obtaining \(r_l\). At a maximizing y subtract \(r_l\) times the equation for the empty word from the equation for l. Exterior edges from the occupied word form a subset of those from the empty word, with identical hopping magnitudes. For each retained edge to \(y'\) the difference \(\Phi_l(y')-r_l\phi_0(y')\) is nonpositive. Omitted edges also contribute with that sign on the gain side. The exterior repulsions from l are nonnegative. Drop the subtracted empty-word gains from internal creation. The remaining bound is
\[
 S_{ll}r_l\le v_l+\sum_{k\ne l}(-S_{lk})r_k .
\]
The inverse is nonnegative by diagonal dominance, giving (12). This proof also handles histories where a remote neighbor has become blocked before the second spin fills. In particular
\[
 \Pr_{\phi^2}(\mathcal D\ \mathrm{empty})\ge (1+\beta)^{-|\mathcal D|}
 \tag{13}
\]
for any set of centers \(\mathcal D\). Condition one vacancy at a time. At fixed exterior the occupied-to-empty odds are at most \(\|q\|^2\le\beta\).

### Conditional lower bounds with repulsion

Use the same nine-center neighborhood \(\mathcal D_i\) in both models. For two vertically adjacent W centers its union has size 14. Set
\[
 \alpha=24/293,\qquad\beta=3650/85849
\]
from (10), and use the following upper parameters.
 
| Model | \(\lambda\) | Internal shift \(\sigma\) | Exterior sum \(s_*\) |
|---|---|---|---|
| A428 | \(3/4\) | 0 | 0 |
| A429 | \(9/8\) | \(3/4\) | 7 |

Consider exterior words y with \(\mathcal D_i\) empty. For \(j\notin\mathcal D_i\) let \(\gamma_{ij}\) sum the four repulsions between the sites in i and j, so \(\sum_j\gamma_{ij}\le s_*\). Define
\[
 z_i(y)=\sum_{j\notin\mathcal D_i}\gamma_{ij}\mathbf1_{\{j\ {\rm nonempty}\}} .
\]
It bounds the extra cost of **any** occupied word of i. It changes only at an exterior center's first creation or final removal.

Let B be the compression of \(\mathcal K-E_*\) fixing \(\mathcal D_i\) empty. It is positive semidefinite with nonpositive off-diagonal entries. The empty equation and (12) give \(0\le B\phi_0\le9\alpha\phi_0\) entrywise. Each center j allowed to leave the compression contributes at most \(\alpha\phi_0\) even if only some spins can move, since \(v^t S^{-1}v\le\alpha\). On all eight occupied words of i with the same exterior,
\[
       (S\otimes I+I\otimes B+V_{\rm out})\Phi\ \ge\ v\otimes\phi_0 .
\]
External hops inside the compression are the same on every word. The omitted gains are nonnegative. The matrix on the left has a nonnegative inverse by positivity and the signs of its off-diagonals.

Write \(A=2+\lambda,\ D=3+\sigma+\lambda\), and \(y_1(z)=1/(A+z),\ y_2(z)=2/[(A+z)(D+z)]\). For \(k=y_1\) or \(y_2\), multiplication of \(\phi_0\) by \(k(z_i)\) changes its B estimate to
\[
       B(k\phi_0)\le\alpha[9+s_*(1/A+1/D)]k\phi_0\le\lambda k\phi_0.
\]
Indeed the extra term at y is a sum of positive hop magnitudes times \([k(z_i(y))-k(z_i(y'))]\phi_0(y')\). Only first creations at exterior centers j can contribute positively. The relative decrease at such a hop is at most \((1/A+1/D)\gamma_{ij}\), by the logarithmic derivative. The sum of its outgoing gains at j is at most \(\alpha\phi_0(y)\), again by (12). The last inequality is rational, with the tail expression \(98872/95225<9/8\).

Test the eight-word matrix with components \(x y_1(z_i)\phi_0\) on singles, \(x^2 y_2(z_i)\phi_0\) on the two opposite doubles, zero on equal doubles. Its image is at most the source. A single costs at most \(A+z_i\) in the comparison, dropping its double gains. An opposite double costs at most \(D+z_i\) after the unit exchange and has two gains from singles. An equal double has nonpositive image. Applying the nonnegative inverse gives
\[
 \frac{\Phi_{\rm single}}{\phi_0}\ge x y_1(z_i),\qquad
 \frac{\Phi_{+-}}{\phi_0},\,\frac{\Phi_{-+}}{\phi_0}\ge x^2 y_2(z_i).
 \tag{14}
\]
The two pairs of zero-argument values are \((4/11,32/165)\) and \((8/25,128/975)\). Both components retain at least the fraction
\[
                 h(z_i)=\frac{AD}{(A+z_i)(D+z_i)}
\]
of these values. This allows the repulsive exterior to remain occupied.

### Local penalty on the data

For a normalized legal state in the new coordinates write the vector at y as \(\phi(y) f(y)\). The ground equation of \(\mathcal K\) gives exactly
\[
 \mathcal E=\langle H/J\rangle-E_*=
 \sum_{\{y,z\}} w_{yz}\phi(y)\phi(z)
          \|f(y)-U_{yz}f(z)\|^2.
 \tag{15}
\]
Here the matrix on each edge from z to y is \(-w_{yz}U_{yz}\), with \(w=x\) or 1. The possible unitaries are identity, W, G and their adjoints. Put \(g=\|f\|\) pointwise. The reverse triangle inequality and the scalar gap imply
\[
     \mathbb E_{\phi^2}g^2=1,\qquad \operatorname{Var}_{\phi^2}g\le100\mathcal E .
 \tag{16}
\]

Use only the edges of a single center with the exterior fixed as for (14). Divide weights in (15) by \(x^4\phi_0^2 h(z_i)^2\), and abbreviate \(y_j=y_j(0)\). From the vacuum to each opposite double there are two disjoint paths with lower weights \(y_1/x_0^2\) and \(y_1 y_2\) on their successive edges. The exchange between doubles has weight at least \(y_2^2\). Cut the loop at the vacuum, carrying the unitary on the exchange to one of the two vacuum copies. By weighted Cauchy–Schwarz the cost on a path is at least the endpoint squared difference divided by the sum of reciprocal weights. The two branches on each side act in parallel. Restoring units, the lower bound contributed is
\[
 x^4\phi_0^2\, h(z_i)^2 c_*\|(1-U_i)f_0\|^2,\qquad
 c_*=\left(\frac{x_0^2}{y_1}+\frac1{y_1y_2}+\frac1{y_2^2}\right)^{-1}.
 \tag{17}
\]
Use \(U_i=W_p,G_v\) respectively. Different center and exterior choices charge disjoint edges of (15). The constants are \(25600/1046441\) and \(16384/1342673\). [Clean comparison](results/phys15_bounds.log) · [Tail comparison](results/phys15_marks.log) · [Independent network solve](results/phys15_independent.log).

## 6. Gap including curvature and an upper bound

The binary curvature \(\mathfrak b_p=abcd\) is conserved in (15). At a fixed sign word the Weyl commutator exponent of \(W_p\) with the square immediately above is \(abd-c\) modulo three. The two contributions for a horizontal neighbor cancel, and diagonally touching squares use the same axis. Conjugation by \(G_v\) preserves every Q. It inverts W at corner 1 and fixes W at the other three corners. The \(G_v\) commute with each other.

If \(\mathfrak b_p=-1\), W and its upper neighbor \(W'\) form a primitive Weyl pair. Averaging powers gives \(Q Q' Q=Q/3\). The two-projector bound \(\|Q+Q'\|\le1+\|QQ'\|\) follows, for instance, by taking the norm of the map from their two ranges that adds the vectors. Consequently, on this curvature sector,
\[
       |1-W|^2+|1-W'|^2=3(2-Q-Q')\ge3-\sqrt3>5/4 ,
 \tag{18}
\]
where \(|A|^2=A^\dagger A\). The inequality applies also to superpositions of sign words. In positive curvature the Q's commute, and each is conserved by the whole operator in the local frame. A failed Q has squared mismatch 3. On all \(Q=1\), the remaining links are G's or identities. One negative G has squared mismatch 4.

Suppose a sector has \(\mathcal E\le x^4/C_*\) with \(C_*=70\) or 250. Let \(\Omega\) be the vacancy event needed in (17), or the joint vacancy for both terms of (18). Its probability p under \(\phi^2\) is at least \((1+\beta)^{-14}>279/500\). Let \(z\) be the sum of the \(z_i\) for the one or two tested centers. We may use \(h(z)\) for all terms in (17) on this event. By (12) the conditional probability that a particular exterior center is occupied, given \(\Omega\), is at most \(\beta\). Indeed (12) holds for every further conditioning on the other centers. Hence \(\mathbb E[z\mid\Omega]\le 2s_*\beta\), zero in the clean case and less than \(3/5\) for A429. The function \(h^2\) is decreasing and convex, as is seen by differentiating its two positive inverse-square factors. Jensen's inequality gives
\[
  \mathbb E[\mathbf1_\Omega h(z)^2]\ \ge\ p h(2s_*\beta)^2.
\]
Let \(\epsilon\) bound the standard deviation in (16). Subtract the mean of g, use \(0<h\le 1\) and restore the mean using \(\mathbb E g^2=1\). Then
\[
 \|\mathbf1_\Omega h(z)g\|_{L^2(\phi^2)}
 \ \ge\ h(2s_*\beta)\sqrt{p(1-\epsilon^2)}-\epsilon .
\]

| Model | \(C_*\) | Lower \(h(2s_*\beta)\) | Upper \(\epsilon\) | Strict lower \(b_*\) on the squared norm |
|---|---|---|---|---|
| A428 | 70 | 1 | \(1/20\) | \(12/25\) |
| A429 | 250 | \(37/50\) | \(3/100\) | \(27/100\) |

Here \(h(3/5)=8125/10877\) for A429. The square root exceeds \(149/200\) in both rows, and \((5/4)c_* b_*>1/C_*\). Sum (17) over the indicated vacant exteriors. For negative curvature use both squares on the joint event, with the **same** f at each vacuum configuration. This contradicts the energy assumption by (18). In the flat subspace decompose first by the Q's, then on their joint good space by the G's. The same argument with mismatch 3 or 4 excludes any failed check. On the common good space the operator is exactly \(\mathcal K\) tensored with the identity, so orthogonal scalar excitations cost at least \(1/100\). The illegal lower bound is larger still.

### Exact gap of the fourth-order Hamiltonian

There is a cheaper excitation than failing a flat Q. **Two adjacent binary flux defects can share one ternary check.** Let
\[
 \delta_3=\frac{3-\sqrt{11/3}}2,\qquad
 D_W=4+\eta(20/22)^6,\qquad D_G=4+\eta(20/21)^6
\]
with \(\eta=0\) for A428. The exact gap of the truncated Hamiltonian in units \(t^4/J^3\) is
\[
 \boxed{\displaystyle
  \frac{3\delta_3}{D_W^2-1}\ ,\qquad
  \text{in particular }\ \frac{9-\sqrt{33}}{30}\ \text{ for A428}.}
\]
This also gives the weak-drive limit of \(\Delta J^3/t^4\) at each fixed size by finite-dimensional degenerate perturbation theory. The proof below needs no volume-uniform interchange of limits.

First consider \(\sum(1-Q)\) at fixed signs. The product of all binary curvatures is 1, so a nonflat word has at least two incompatible vertical pairs. If they are disjoint, (18) gives loss at least \(2(1-1/\sqrt3)>\delta_3\). Otherwise take three consecutive squares with that common middle square. The endpoint words commute. Diagonalize them simultaneously and let the middle word cycle their eigenvalues. Both eigenvalues advance by primitive cube roots. Starting from an orthonormal basis of one joint eigenspace per orbit and translating it gives orthogonal triples, since the middle word cubes to identity. On each such triple the endpoint Q's each select exactly one coordinate, and the middle Q selects the uniform vector. If the coordinates differ, the summed Q has norm at most two. If they coincide, it has the form
\[
 2|0\rangle\langle0|+|+\rangle\langle+|,\qquad
 |+\rangle=(1,1,1)^t/\sqrt3 .
\]
The two nonzero eigenvalues sum to 3 and multiply to \(4/3\). The largest is \(3-\delta_3\). This proves the lower bound on the loss also in sectors superposing sign words with the same curvatures. In flat sectors the checks commute. One wrong Q costs \(3/(D_W^2-1)\) and one wrong P costs \(4/(D_G^2-1)>1/6\), both larger than the displayed gap.

For equality, set just one horizontal edge negative, between an **even** square and the odd one above it. Only the two indicated curvatures are negative. Fourier rotate the trits on odd sites as in §7. Every even word is diagonal, every odd word a translation. From all trits zero, apply all odd Q's except the middle one. The result is nonzero and nonnegative since it includes the identity translation. It passes all even Q's because each used translation commutes with them. Normalize and translate twice successively by the omitted word. On the resulting three vectors the endpoint Q's coincide on the first coordinate, and all other checks outside the triple remain satisfied. Take the positive maximizing combination, with coefficients proportional to \((3(3-\delta_3)-2,1,1)\). Finally apply all \(P_v\). They commute with the Q's and preserve curvature. Since L is still a permutation in these coordinates, the average has nonnegative terms including the original vector and cannot vanish. This realizes the claimed loss with **all electric charges satisfied**. [Orbit algebra](results/phys15_local.log) · [Independent verification on three tori including the seams](results/phys15_independent.log).

**Microscopic upper bound.** Use the normalized data state just constructed as constant f in (15). Its curvature makes it orthogonal to the ground space. Only magnetic conversions contribute, with total squared mismatch \(3\delta_3\). Bound each endpoint amplitude by (12), with the opposite-double component of q at most \(x^2\) times the bracket below. The corresponding exterior sum of \(\phi_0^2\) is at most one for each center. Thus
\[
 \Delta/J\ \le\ 3\delta_3 x^4
 \left[\frac{2}{3\{2-2x_0^2(1/4+1/3)\}}\right]^2 < 19x^4/100 .
 \tag{19}
\]
The last step uses \(\delta_3<543/1000\) and the bracket \(100/293\).


## 7. Why the category is the ordinary quantum double

The following coordinate change is the one behind [D222](../D/FLAGSHIP_PHYS6.md), [B378](../B/FLAGSHIP_PHYS12.md) and [C366](../C/FLAGSHIP_PHYS13.md), with the [reference-spoke qualification of REF17](../REF17/final_message.md). The construction identifies a ground-space projector by local operations, stronger than counting sectors.

The positive data Hamiltonian
\[
             \mathcal D=\sum_p(1-Q_p)+\sum_v(1-P_v)
\]
has gap exactly \(\delta_3\) above its common kernel by the same three-square argument with unit weights. In a flat sector its projections commute. Impose all binary fluxes positive in describing its kernel.

1. Take odd squares (parity of the southwest index) as vertices of a rotated lattice and even squares as faces. Each old trit becomes a rotated edge. Fourier rotate the trits on odd sites by \(X\mapsto Z,\ Z\mapsto X^{-1}\). This preserves L. At all signs positive the odd squares have X powers \((-,+,+,-)\), the even squares Z powers \((+,+,-,-)\). Orient each edge outward at the odd vertex with a positive power.
2. Every old binary edge belongs to just one odd square. At such a square write its four perimeter signs as consecutive products \(\ell_j\ell_{j+1}\) of four spoke signs. With positive binary flux there are two solutions. Add one product-state bit in \(|+\rangle\) per odd square to choose the first spoke. Solve successively along three sides, retaining the flux as a separate pin. This change is reversible on all local words. In the invariant space the extra bit requires simultaneous reversal of the four spokes. It imposes no noncontractible holonomy condition.
3. On a rotated edge with outgoing and incoming spokes s and h and trit u, change variables to one group element and a spare sign,
   \[
     (s,h,u)\mapsto((su,sh),s),\qquad
     (k,b)(l,c)=(k+bl,bc)\quad\text{in }\mathbb F_3\rtimes\{\pm1\}.
     \tag{20}
   \]
   The group is \(S_3\) acting on three letters by \(j\mapsto k+bj\). On the simultaneous-reversal invariant space \(G_v\) reverses u and the two spokes. If the flipped corner was the reference, the literal lift differs by the simultaneous reversal at that center. Multiply by this already imposed symmetry to obtain the representative used here. In (20) it flips only the spare. Its invariant condition is a product pin on that sign.
4. On these pins, the simultaneous reversal at an odd vertex is left multiplication by the reflection \((0,-1)\) on outgoing edges and right multiplication by its inverse on incoming edges. On that square the spoke tuple is \(\pm(a,1,c,ab)\). The odd Q imposes invariance under shifts by s on outgoing and \(-h\) on incoming trits, up to a common reversal of the generator. These are the vertex action of \((1,+1)\) and its inverse. The two generators give the full group average.
5. At an even face traverse from the left neighboring odd vertex through the bottom, right and top neighbors. The last two edges are traversed in reverse. The product has sign \(abcd\). Each forward trit contributes its starting spoke times u, each reverse trit minus its starting spoke times u, transported by all earlier signs. At positive flux the translation is the initial spoke times
   \[
                         a(a u_0+u_1-c u_2-ab u_3).
   \]
   Its vanishing is exactly the even Q test. Thus the face law is identity holonomy. The group actions have no extra phases.

This gives [Kitaev's ordinary double](../NOV/refs/quant-ph_9707021.txt) with product pins. The graph is a torus for the indicated periods, including the inherited skew identifications of the rotated lattice. The 18 commuting pairs of permutations give eight simultaneous conjugacy orbits, of multiplicities \(5,1,1,1\) in the binary periods. The centralizers \(S_3,C_2,C_3\) of the three flux types give particle dimensions \((1,1,2),(3,3),(2,2,2)\). Their squared sum is 36. This is non-Abelian integral L1, with no proposed escape from weak integrality.

[Exact permutations](results/phys15_category.log) test all 12 local edge states and all \(2^8\,3^4=20736\) oriented face assignments, including curvature. As a consistency check I ran the frozen braided verifier on the previously constructed [C225 input](../C/scripts/r14_double.py), preserved [byte for byte here](results/phys15_c225.spec.json). The result was **PROVED** for N/F/R with 116, 2623 and 101 entries respectively. That test alone would certify only the supplied category data.

### Gapped path and hypotheses

* Implement \(\Theta\) by a finite number of layers of local unitary conjugations using a Hermitian logarithm for each gate. This is a proof path with no change of eigenvalues. Add \(J\mathcal D\) continuously in those coordinates. It is positive and kills the exact ground space. Decrease t to zero while retaining that penalty. In the legal sector the common data kernel and its orthogonal complement reduce every remaining link. On the kernel use the scalar gap. On the complement use the lower bound \(E_*\) and the positive gap of \(\mathcal D\). The illegal sector still satisfies the deletion bound. At zero drive the spin Hamiltonian is positive with unique empty ground state and a uniform gap. Interpolate to independent pins there.
* Add the product bits and implement the local changes in steps 1–3. The converted reference with pins and the group-average plus identity-holonomy model with pins have identical kernels. Both positive operators have uniform gaps, so their convex interpolation has a gap at least the smaller of the two. None of these comparison terms is a primitive interaction in (3).
* For A428 this gives a piecewise smooth finite-range path on bounded-degree two-dimensional lattices, fixed local dimensions, bounded interactions and derivatives per site, and a uniformly separated eight-dimensional ground band at each fixed starting \(x>0\). The gap through the path is bounded below by the minimum of the stated bounds at its stages. In particular t goes to zero **only after** adding the data penalty. These are the isolated-band and locality conditions for quasi-adiabatic continuation, [Bachmann, Michalakis, Nachtergaele and Sims, 1102.0842](../B/results/papers/1102.0842.txt), §§2,4–5. For the bulk use a cofinal sequence of even tori compatible with a periodic gate coloring. Local balls agree with the plane once the seams are distant. Uniform finite-range Lieb–Robinson bounds and the integrable spectral-flow filter give the local infinite-volume limit by first truncating the time integral and then the spatial neighborhood. No gap on an open edge is assumed.
* A429 also has exact local factorization into this same data code and its own single gapped scalar state. One can turn \(\eta\) down to zero first with the uniform bounds proved here. Every finite-range truncation has the same estimate, since all upper tail bounds only decrease. For the genuinely untruncated interaction this is an explicit uniformly summable gapped path, with unchanged exact data factor. The finite-range spectral-flow assertion above is for A428 and fixed truncations. I do not infer exponential locality for a power-law tail. No tolerance for arbitrary hardware errors is inferred from the clean spectral gap.

## 8. Small failures and the physical boundary

These are tests of the specified routes. Each of A419–424 and A430 uses the same data and spin species as (3) or a subset of them. Its changed interactions are indicated below. The interaction counts and one-radius restriction in §1 apply before any reduction.

* **A415–418.** A regular six-state ion fails P. On two spin halves per honeycomb cell the established dimer calculation gives the binary toric code at order four, with coefficient \(-J_x^2J_y^2/(16J_z^3)\) in Pauli units. For two spin–orbital quartets with \(J_a\tau_i^a\tau_j^a\,\boldsymbol\sigma_i\cdot\boldsymbol\sigma_j\), the three matter hoppings share the same \(i d_i^a d_j^a\). Independent permutations of that triplet cannot be deduced from resolving three bonds. For the ice trial the six vectors \((p_y\pm p_z)/\sqrt2\) and cycles on an orbital triplet have frame operator \(2I_3\), hence Gram rank three. This only tests using them as six orthogonal local permutation labels. The [Chern–Wu](refs/phys15_1104.1614.txt) lattice is background. The test can already be made on one three-level ion of a planar directional projector magnet. For the honeycomb comparisons take \(J_z=J,J_x=J_y=J/4\), and for directional projectors a common J. Addressed forces in each pair of multipole eigenbases give the comparison couplings.
* **A419 and A423.** Test just one \(0\to+\) moment coupled to a trit and to a quartet by separate compass bonds. The corresponding coefficient of any sum of two-site terms is \(M_T\otimes I+I\otimes M_S\). Taking the difference on the two sign levels gives a scalar on T, whereas \(Z-Z^\dagger\) has three distinct eigenvalues. Keeping only the cosine on the A positive arm has squared return amplitudes \(1,1/4,1/4\), a splitting \(3t^2/(8J)\) before the desired signal. Even granting an overall sign-dependent phase on a full Z arm cannot give the inverse, since the eigenvalue at zero would fix this phase to one and the next would require \(\omega=\omega^{-1}\). These tests motivate precisely the sine channel in (1).
* **A420 and A421.** On uncoupled partners (8) becomes scalar, including the fold. With the cutoff increased to 22 both pairs lie inside the disk and neither desired double state can be reached.
* **A424.** Try to forbid *every* simultaneous occupation of two neighboring copies of a pair by one disk, while allowing partners within each pair to meet. For a pair with separation vector s longer than the radius and nonzero lattice translation e, the mean of the two crossed squared distances is \((\lVert s+e\rVert^2+\lVert s-e\rVert^2)/2=\lVert s\rVert^2+\lVert e\rVert^2\). At least one crossed distance exceeds the radius. This obstruction already holds in the plane regardless of offsets. The one-disk design must allow partial occupation of neighboring copies. Equation (5) needs only the exclusions between incompatible arms.
* **A422.** Replace \(P_{+} L_v\) on C by a transverse \(P_+\) field of the same strength. The electric return omits \(L_v\). At corner zero it reverses the exponent of \(Z_0\) alone. In the trit-axis basis at all signs positive, \((1,-1,0,0)\) passes and its updated exponent sum is \(-2\). Thus the charge would not preserve Q. Reversing only the magnetic \(X_3\) power instead also fails, since two vertical words have a primitive commutator at all signs positive.
* **A430, releasing the kinetic zeros.** Keep the same compass axes, but replace the disk projectors by finite positive pair costs, for instance \(J n_i n_j\) inside the old disk. Consider A at v and D at \(v+\hat x\), with the A positive arm and the D negative arm. The latter flips a. Let \(U=Z_0^a\) and F be this flip. Then \(FUF=U^\dagger\). In the four double-visit paths two are nested and scalar. The two crossings give \(U^2,U^{-2}\) instead of 1,1. With a dimensionless pair shift V the excess over the commuting answer is
  \[
             \frac{2-U^2-U^{-2}}{4(4+V)}
             =\frac{3(1-\mathbf1_{Z_0=1})}{4(4+V)} .
  \]
  For \(V=0\) the nonzero cost is \(3/16\). In fact one can give the entire correction. Use a common \(VJ\) on the 18 old exclusions per cell, no other repulsion and unrestricted drives. A magnetic arm touching L or an odd number of flipped controls contributes the displayed expression on its own axis. Counting by arm \(A+,A-,B+,B-\) gives \(3,3,1,3\) such crossings respectively. Magnetic–magnetic arms have four incompatible pairs per cell, one each across the vertical A and B bonds and two across \(A B_{-\hat x}\). Their conjugate Weyl phases sum to \(-1\) for either choice of signs. The [independent test](results/phys15_independent.log) multiplies all nested and crossed words on their physical columns. In (9) keep the two isolated pair terms, including their scalar \(5N/3\), and replace the cross scalar \(18N\) by
  \[
    \frac{18NV+3N}{4+V}\,I
     +\frac{1}{4(4+V)}
       \sum_v\big[6(2-Z_v-Z_v^\dagger)+4(2-X_v-X_v^\dagger)\big].
    \tag{21}
  \]
  This changes every original ground vector. Indeed the centered Z term at v fails precisely the two Q's at \(v-\hat x,v-\hat y\), and the centered X term fails those at \(v,v-\hat x-\hat y\). All these unordered pairs are distinct for the stated periods. On a normalized good vector each centered term without its coefficient has norm squared two, by \(U^3=1\) and \(\langle U\rangle=0\). Thus the image outside the old kernel has squared norm \(104N/[4(4+V)]^2\) in fourth-order units. No lower-order field occurs. This calculation excludes an unchanged projector at finite V. The phase of the perturbed effective model remains open. [C375–390](../C/FLAGSHIP_PHYS14.md) treats a different Hamiltonian with sign-level exclusions.

### Novelty and reproduction

The [Round 26 comparison](NOVELTY_PHYS.md#round-26--selection-in-a-spinorbital-magnet) distinguishes the established Wen check, collision, interval argument and group conversion from the specific polarization contacts and partial exclusion proved here. I regard A425–429 as **one candidate contribution**. A428 is the principal finite-range magnet. Its most consequential experimental question is whether the same two excited levels can realize both the uniform kinetic zeros and the selective, coherent exchange while the three turn tensors are present.

Run from A with `/bin/zsh scripts/phys15_run.zsh` and then `/bin/zsh scripts/phys15_run.zsh audit`. [Independent checker](scripts/phys15_independent.py) · [record](results/phys15_independent.log) · [resource and ledger audit](results/phys15_audit.log). The second calculation reads the physical contact table. It uses transition matrices, formal Bloch recursion, 2,656 affine columns across both periodic seams, 64 lifted corner actions, a separate realization of the three-square excitation, a larger shell cutoff, inverse powers on the eight nonempty words and a cut-network linear solve. It checks the exterior comparison by clearing denominators and testing coefficient signs. The auxiliary tail test at \(J/6\) in the [clean calculation](scripts/phys15_bounds.py) uses a larger empty region. The [two-class test](scripts/phys15_marks.py) gives the stated \(J/5\) result. No many-body diagonalization is involved.

Darwin `time -l` here prints the elapsed times and then reports a denied `kern.clockrate` read. The wrapper records the child status separately and [measure.py](scripts/measure.py) records the peak resident sizes and elapsed time.

