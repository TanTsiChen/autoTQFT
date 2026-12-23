# A six-atom Rydberg array for the \(S_3\) quantum double

Thread B · Round 22 · [B367–382](CARDS.md#round-22) · [prior art](NOVELTY.md#round-22) · [independent exact test](scripts/p22_independent.py)

**B372, B374, B376, B378–379.** A pair of optically excited atoms can explore two resonant configurations on a square. The dipoles at either end exchange with two different trits, in either order. A binary level at a corner chooses the orientation of an exchange. A separate spin-one triplet senses the binary electric charge through two perpendicular fields. There is **no driven magnetic term for the binary field**. Its curvature makes two neighboring trit measurements incompatible. This gives a route to a non-nilpotent gauge group using only fields, pair exchanges and blockade.

For the ideal time-independent spin Hamiltonian below, on square tori of **even** primitive periods \(L_x,L_y\ge6\), let \(E_i\) be ascending energies of the full tensor product, counting from 1. For \(J>0,\ 0<t\le J/5\),
\[
 \boxed{\quad E_1=E_8,\qquad E_9-E_8>\frac{t^2}{512J}.
 \qquad t=J/5\ \Longrightarrow\ \Delta>J/12800.\quad}                 \tag{1}
\]
The largest individual detuning is \(3J\). The phase is **R1, \(K=2\), L1**, the ordinary untwisted \(\mathcal Z(\mathrm{Vec}_{S_3})\). The ground space is exact at finite drive. We bound the gap including the scalar gas of mobile excitations. We have no closed formula for its whole spectrum. The [separate bare-level result](#satellites) implements the two diagonal B363 drives and bounds the gap with all extra levels present.

The physical qualification matters. We use ideal **kinetic blockade on specified pairs of bare levels** and simultaneous addressed dipolar compass bonds. Every unprojected transition acts on at most two atoms. Every kinetic zero comes from a single list of forbidden pairs. All the sign controls are diagonal occupations of physical levels. Generating the whole list from one radial interaction, or retaining (1) at finite leakage out of blockade, remains open. Only the sources of strength \(t\) are weak. Exchange in the already excited multiplets is part of the unperturbed system.

![Transport on a square, the allowed virtual configurations and the curvature test](results/phys12/array.svg)

<a id="array"></a>

## 1. Physical screen and Hamiltonian

Use the square lattice of trit sites, sometimes called the medial lattice. There are three atoms at a vertex and three at the center of its northeast square. Translations by one step are exact. Vertex and square centers refer to small clusters in separate tweezer planes. Heights and offsets need only implement the interaction graph described here.

| Atom | Levels | Use |
|---|---|---|
| \(T_v\) | \(0,1,2\) | One ternary spin |
| \(S_v\) | \((s_x,s_y)\in\{1,-1\}^2\) | Signs of the two positive coordinate edges |
| \(F_v\) | \(0,+,m,-\) | A singlet and the three Zeeman levels of an excited spin one |
| \(A_p,B_p\) | each \(0,e,+,-\) | Two possible locations of an excitation |
| \(C_p\) | \(0,f,+,-\) | An atom that can be excited together with either location |

Here and below \(A,B,C\) without a subscript in a local word denote these three physical sites. The label 0 on a marker means its reference level. Write \(n=1-|0\rangle\langle0|\) there. Let \(X|j\rangle=|j+1\rangle,\ Z|j\rangle=\omega^j|j\rangle,\ \omega=e^{2\pi i/3}\), and \(D|j\rangle=|-j\rangle\) on a trit. \(Z X=\omega X Z\). \(F^x,F^y\) with superscripts will mean the two sign flips **on \(S\)**. The same notation without a superscript, \(F_v\), denotes the separate Zeeman atom. Sign subscripts \(+,-\) on atoms have numerical values \(1,-1\).

Label the corners \(0,1,2,3\) counterclockwise from southwest. The signs of the bottom, left, right and top edges are
\[
 a=s_x(0),\qquad b=s_y(0),\qquad c=s_y(1),\qquad d=s_x(3).
\]
A sign reads a level set on one atom. In particular \(ab=+1\) is the two-element **equal-label** set on \(S_0\).

### One blockade rule

At a square the following pairs are forbidden. An implication in the table means to block the specified first level with the **complement** of the indicated levels on the second atom.

| First occupation | Second atom rule |
|---|---|
| \(n_A=1\) | \(B=0\) |
| \(C=f\) | \(n_A=1\) |
| \(C=\sigma\) | \(n_B=1\) |
| \(A=\sigma\) | \(a=\sigma\) |
| \(B=\sigma\) | \(c=\sigma\) |
| \(C=\sigma\) | \(ab=\sigma\) |

Use both signs in every relevant row. For example the second row is a blockade of \((C=f,A=0)\). It requires the ability to dress a reference level selectively. There is no implicit test on two trits.

Call a vertex center occupied if \(F\ne0\) and a square center occupied if any of its three markers is nonzero. Block simultaneous occupations of side-sharing squares and of every square with its four vertices. This just uses all pairs of nonzero marker occupations across the indicated centers. B379 also blocks nearest vertex pairs. Thus B379 uses the same cutoff \(6/5\) on **distinct centers** in units of a primitive translation. Allowed center distances start at \(\sqrt2\). Intra-cluster rules are separate. For example offsets less than \(1/20\) per marker keep the two distances separated. B378 can omit vertex–vertex blocking.

For a local move use its ordinary matrix element if no forbidden pair involving a moved marker is present at either end. Require also all neighboring centers of its marker center empty. Denote this kinetic projection by \({\cal B}\). Equivalently expand in level transitions, multiply by the bare blocking projectors and include the adjoint with the same real rule. A move flipping a sign bit checks any changed sign constraints. The inter-center exclusions already guarantee these for vertex moves. For a pair creation, check the **two ends of the pair move**, with no intermediate single flip. This defines a finite Hamiltonian even on words violating constraints. There is no deletion of Hilbert space. The extra empty-neighbor condition specifies the extension on frozen clusters. It only involves diagonal blockades.

The distinction between active atoms and blockade projectors is significant. A square sees \(4\cdot3+4=16\) other marker occupations. A vertex sees 12 in B378 and 16 in B379. The same-center bare tests in the table are additional. Thus (3) is a blockade Hamiltonian with pair exchange, and would fail a requirement of support two **after** expanding all kinetic projectors.

### Exchange and detuning

Use \([i:j]_R=|i\rangle\langle j|\) on atom \(R\). Define four commuting involutions at \(v\),
\[
 L=D_v,\qquad N=F^x_vF^y_v,\qquad H=F^x_{v-x},\qquad K=F^y_{v-y}.
\]
In this local notation \(H\) denotes the horizontal incoming flip. Use \(\mathscr H\) for the full Hamiltonian. Write the following **one-way** terms before adding their adjoints,
\[
\begin{split}
 Y_v &=
 J([+:m]_{F_v}+[m:-]_{F_v})(H-iK)
   +t\big([+:0]_{F_v} L+i[-:0]_{F_v}N\big),\\
 Y_p &=J\left\{ [e:0]_B[0:e]_A+[0:f]_C X_1
    +\sum_{\sigma=\pm1}\left(
       [e:\sigma]_A Z_0^\sigma+
       [\sigma:e]_B Z_2^{-\sigma}+
       [\sigma:0]_C X_3^{-\sigma}\right)\right\}\\
 &\hspace{6mm}+t\left\{\sum_\sigma[\sigma:0]_A[f:0]_C+
               \sum_{\sigma,\tau}[\sigma:0]_B[\tau:0]_C\right\}.
\end{split}                                                        \tag{2}
\]
Here the subscripts of \(X,Z\) label trit corners. The Hamiltonian is
\[
\boxed{\displaystyle
 \mathscr H=3J\sum_v n_{F_v}
       +J\sum_p(3n_A+3n_B+n_C)
       -\sum_v{\cal B}(Y_v+Y_v^\dagger)
       -\sum_p{\cal B}(Y_p+Y_p^\dagger) .}                           \tag{3}
\]
The energy coefficients of elementary lines are \(J,3J,t\). The signs and the quarter-cycle phase indicate exchange axes. The relative matrix elements on the two triplet transitions are those of spin one. There are six one-way terms at a vertex after distributing \(H-iK\), eight strong and six weak ones on a square, before resolving the three trit or several sign transitions in a single operator. No direction-dependent magnitude is required.

**Platform and coupling origin.** An example target is a multilayer Rb/Cs optical tweezer array with resolved hyperfine or Rydberg-dressed levels. Differential light shifts give \(J,3J\) on excited multiplets. Use resonant dipole flip-flops for exchange of \(e\) between A and B, and pair-state Raman dressing for the double excitations at \(t\). On a trit bond each monomial shift is the sum of three resolved transitions of equal magnitude. One can take both axes off diagonal on the actual trit by replacing \(X,Z\) by \(X,\omega^2 XZ\). They obey the same Weyl relation, have cube one and are both inverted by \(D\). The sign of the branch reverses the resonant shifts. This is a bond-dependent XY exchange including double-flip sidebands. A term \(E\otimes U+\mathrm{h.c.}\) uses the two Hermitian quadratures of \(E\) coupled to the cosine and sine parts of \(U\). The vertex bonds are transverse exchanges on the indicated sign doublets with perpendicular axes on the spin one. \(N\) swaps two pairs within one quartet. \(D\) swaps trit levels 1,2 and fixes level 0, supplied by a transverse exchange and a level-dependent field, or equivalently a compass coupling to the involution \(1-2|1-2\rangle_{\rm norm}\langle1-2|_{\rm norm}\) with the antisymmetric trit vector. No transition reads a superposition as a **blocker**. Resonant level pairs and optical phases must be selected coherently. The two trit axes' cube-root phases are fixed by the representation.

Level-dependent van der Waals shifts suppress the forbidden pair occupations. The ideal kinetic limit requires the stated simultaneous pair selection, including opposite branches and the restrictions involving the reference level. This is demanding even for two species. [Steinert et al.](../NOV/refs/2206.12385.txt) demonstrate tunable flip-flop and double-flip interactions, [Liu et al.](results/phys12/2407.17554.txt) discuss spin-one exchange, and [White et al.](results/phys12/2601.16257.txt) implement dual-species blockade updates. These motivate ingredients. They do not establish (3) in an unmodified device. The count is of strengths in a static spin Hamiltonian. Frequencies, addressing, polarization and geometric selectivity cost additional control. A strict requirement of a single isotropic Rydberg potential would remain unmet.

<a id="returns"></a>

## 2. What one pair excitation measures

Let \(P_0\) impose empty markers, with **every** trit and sign word allowed. Put
\[
 G_v= L N H K,\quad
 W_p= Z_0^{a} X_1 Z_2^{-c} X_3^{-ab},\quad
 Q_p=\frac{1+W_p+W_p^\dagger}{3},\quad B^{\rm mag}_p=abcd .
\]
None of these checks is inserted into (3). In particular \(d\) is absent from \(W_p\). The positive projector \(Q_p\) selects trit exponent zero. A gauge change at a corner reverses all incident signs and its trit. It sends \(W_p\) to itself except at corner 1, where it sends it to its adjoint. Thus \(G_v\) commutes with every \(Q_p\).

From now through §6 use \(J=1\), \(x_t=t/J\). At \(x_t=0\) the occupied local excitation matrices below are bounded below by \(1/2\). Frozen violations cost at least 1, as shown in §3. Thus the empty space is the exact unperturbed vacuum. A source has zero compression and can return in two insertions only at the same center.

### A charge from circular polarization

On a joint \(L,N,H,K\) eigenline, in triplet order \(+,m,-\), the occupied matrix and the dimensionless source vector are
\[
 M_G=\begin{pmatrix}3&-f&0\\-\bar f&3&-f\\0&-\bar f&3\end{pmatrix},
 \quad f=H-iK,\qquad v=(L,0,iN)^t .
\]
The two perpendicular fields give \(|f|^2=2,\ f^2=-2iHK\). The squared source norm is 2. Its moments against \(3I-M_G\) and the square of this operator are 0 and \(4+4G_v\). The possible costs are 1,3,5. On \(G=+1\) there is one unit of squared weight at each of 1,5. On \(G=-1\) both units are at 3. Thus \(v^\dagger M_G^{-1}v=6/5\) or \(2/3\). This is energy selection by the orientation of a field of constant length. With a collinear \(H+K\) in place of \(f\) the whole splitting vanishes at \(H=-K\) irrespective of \(LN\).

### Two resonant dipoles

At fixed signs the only legal occupied words \((A,B,C)\) at one square are
\[
 (a\text{ or }e,\,0,\,0\text{ or }f),\qquad
 (0,\,c\text{ or }e,\,0\text{ or }ab).
\]
The first pair source excites \((a,0,f)\). The other excites \((0,c,ab)\). The two internal exchanges on either pair of atoms can run in **either order** and commute. Exchange of the excitation between A and B occurs at \((e,0,0)\leftrightarrow(0,e,0)\). The product of trit operators between source locations is \(W_p\) in one direction and its adjoint in the other. Every internal closed walk has unit action. The eight states are two sets of simultaneous physical spin occupations, with two independent transverse bonds per pair. There is no time register, prescribed gate sequence or initialized history state.

Strip the phases by parallel transport inside this graph from the first endpoint. In each half order the levels by outer, inner at \(C=0\), then outer, inner at \(C\ne0\). The positive scalar comparison uses
\[
 T=\begin{pmatrix}
 3&-1&-1&0\\-1&3&0&-1\\-1&0&4&-1\\0&-1&-1&4
 \end{pmatrix},\quad P_2=|2\rangle\langle2|,\quad
 S_W=\begin{pmatrix}T&-P_2\\-P_2&T\end{pmatrix},                   \tag{4}
\]
with **one-based** indices within the four rows. The sources are at row 3 of each half. The real positive comparison for \(S_G\) uses \(M_G\) with \(f=\sqrt2\). The physical triplet has the same magnitudes and a total loop factor \(G_v\), since the two factors of \(f/\sqrt2\) multiply the source quadrature \(i\). In either graph write \(u=e_l+e_r\) for the two endpoint unit vectors summed. In the transported basis the only nonidentity link can be assigned to the right source. Reversing that link's convention takes an adjoint throughout.

Here are exact response coefficients. Define \(r_i=u^t S_i^{-1}u\) and \(c_i(z)=[(S_i+z)^{-1}]_{lr}\).
\[
\begin{array}{c|c|c|c}
 i&r_i&u^t S_i^{-2}u&c_i(0)\\\hline
 W&17/27&73/243&49/7344\\
 G&6/5&26/25&2/15
\end{array}
\]
Indeed \(W\)'s symmetric and antisymmetric matrices are \(T-P_2,T+P_2\). The diagonal inverse entries at row 3 are \(17/54,41/136\). Their half difference is the off-diagonal response. In general,
\[
\begin{split}
 c_W(z)&=\frac{(2z+7)^2}
 {(z+3)(z+4)(z^3+10z^2+28z+18)(z^3+11z^2+36z+34)},\\
 c_G(z)&=\frac{2}{(z+1)(z+3)(z+5)} .
\end{split}                                                       \tag{5}
\]
The leading pivots for \(T\mp P_2-I/2\) are positive by direct elimination, and \(S_G\ge1\). See [exact bounds](results/phys12/bounds.log).

### Exact coefficient and order convention

Restoring energy units, the coefficient including its two drives is
\[
\boxed{\displaystyle
 H_{\rm eff}^{[2]}=\frac{t^2}{J}
 \left[-L_x L_y\left(\frac65+\frac{17}{27}\right)I
 +\frac4{15}\sum_v(1-G_v)
 +\frac{49}{2448}\sum_p(1-Q_p)\right].}                            \tag{6}
\]
The Schur complement here is \(-P_0 V\mathscr H_0^{-1} V P_0\) on the occupied complement, with \(V\) the entire source perturbation. A wrong \(W\) loses \(3c_W(0)\), a wrong \(G\) loses \(4c_G(0)\). [Bare-word calculation](scripts/p22_cell.py) · [direct complex responses](results/phys12/independent.log). The second calculation eliminates the positive occupied blocks with the original phases on the bonds in \(\mathbb Q(\omega)\) and \(\mathbb Q(i)\), covering \(8\cdot81\) trit lines and all sixteen charge lines.

The order is two in the independently tunable **excitation amplitude**. The denominators of (6) are those of resonant spin multiplets. Expanding around isolated levels with *all* exchanges weak would require five internal interactions in addition to the two sources for the shortest \(W\) interference. That is a different expansion and would miss this regime. The proof of (1) does not estimate a seventh-order term, assume a second small ratio, or throw away higher powers of \(t\).


<a id="curvature"></a>

## 3. Missing edge, local frames and frozen sectors

### Why a scalar sign is insufficient

Write \(S_3=\langle r,s\mid r^3=s^2=1,\ srs=r^{-1}\rangle\). The commutator subgroup is \(\langle r\rangle\) and \([S_3,\langle r\rangle]=\langle r\rangle\), so the lower central series never reaches 1. A binary-dependent scalar multiplying the **same** trit shift cannot represent this action. For instance the two possible images of \(|0\rangle\) under \(X\) and \(X^{-1}\) are orthogonal. In a diagonal basis it requires interchanging the \(\omega,\bar\omega\) eigenspaces, fixing the trivial one. A choice of direction can equivalently be made by making the even part of a clock independent of the bit and reversing the odd part. A single scalar cost exchange of two fixed identical shift operators cannot do that. This restriction concerns that implementation. The abstract group can be represented in several other ways.

The actual transported local frames are \((a,1,c,ab)\), from corner 1 along the tree omitting the top edge. This is why exactly three bare level tests suffice. At fixed binary signs, \(W_p W_q=\omega^\nu W_q W_p\) with the exponent from \(ZX=\omega XZ\). For \(q\) immediately right the two common corners give zero in total. For \(q\) immediately above,
\[
 \nu=abd-c \pmod 3 .
\]
Opposite directions follow by translation, and diagonal contacts use the same trit axis twice. Thus on a flat binary configuration all the \(W\)'s commute. If \(B^{\rm mag}_p=-1\), the two unitaries form a Weyl pair with primitive factor. The sign of \(\nu\) can vary over that flux sector. The estimate below is uniform on every binary word.

For this pair \(Q_pQ_qQ_p=Q_p/3\) by averaging powers. This implies \(\|Q_p+Q_q\|\le1+1/\sqrt3\), by the norm of the two-projection row operator on their ranges. Since \((1-W)^\dagger(1-W)=3(1-Q)\),
\[
 \|(1-W_p)f\|^2+\|(1-W_q)f\|^2
 \ \ge\ (3-\sqrt3)\|f\|^2>\tfrac54\|f\|^2\quad(f\ne0).                \tag{7}
\]
This is the source of the magnetic penalty. The operator
\[
 {\cal D}=\sum_p(1-Q_p)+\sum_v(1-G_v)/2
\]
has gap at least \(1-1/\sqrt3\) once its kernel is nonempty. Binary flux is conserved by all the displayed checks. In a flat sector they are commuting projectors in the penalty form, and a curved sector pays (7) divided by three. The exact kernel is identified in §6.

### From the physical graph to a positive comparison

The subspace with no forbidden pair is invariant. On it, sort the labels \(\pm\) on each of \(A,B,C\) by the three physical signs, placing the allowed branch first. This is a controlled permutation of levels. At a square, the internal exchanges give a connection with unit product on both four-edge dipole squares. Assign each occupied word the product of the bond operators along any internal route from the left source. Conjugating by the resulting controlled unitaries strips all the internal phases. At a vertex strip the factors \(f/\sqrt2\) and \(L\) in the same way. The only remaining data links are the right-hand sources, carrying \(W_p^{\pm1}\) or \(G_v\).

Here is the locality justification. Opposite square corners see the same axis. Sign reads commute, and all vertex operations commute across vertices. A vertex off a given square cannot flip any of its three edge signs. Even on an atom storing two signs, a flip of the unused one commutes with the whole required selection. Centers with any other possible conflict exclude each other. Controls preserve center occupations and act identically on a vacant center. Extend the gates by the identity when any neighboring center is occupied and extend the local sort and transport arbitrarily on unused internal labels, using only the same data algebra. For example first sort by the bare bits, then use identity on words outside the eight canonical ones. In a legal transition the neighboring gates are identities at both ends. All simultaneously active gates elsewhere commute through the transition. A finite coloring gives bounded depth, including on tori with nontrivial periods.

The legal subspace in this frame is a tensor product of **all data** with the space of independent sets of the center graph, each occupied site carrying the internal states of \(S_i\). Put the identity on the remaining data links to get the scalar Hamiltonian \(\mathcal K\). Its diagonal blocks are sums of occupied matrices \(S_i\), its creation and destruction vectors are \(-x_t u_i\) at available sites, and the empty energy is zero. Its negative off-diagonal graph is connected through the empty word for \(t>0\). Write \(\phi>0\) for the normalized ground vector and \(E_*\) for its energy. On the kernel of \({\cal D}\) this comparison is exact. On the whole legal space the physical energy is bounded below by \(E_*\). Taking the norm of the data amplitude at every configuration can only lower the scalar kinetic energy by Cauchy–Schwarz.

For explicit spectral enclosures let \(n=L_xL_y\). In physical units,
\[
 -nJx_t^2\left(\frac65+\frac{17}{27}\right)
 \ \le E_1=JE_*\le
 -\frac{nJ}{2}\,\frac{(6/5)x_t^2}{1+(26/25)x_t^2},
 \qquad E_{\max}\le n(34J+16t).
\]
Complete the occupied square at each scalar center with \(x_t S_i^{-1}u_i\) times its empty amplitude to get the first inequality. For the second, occupy only the even vertex sublattice in the scalar comparison, independently superposing the empty level with amplitude one and the triplet vector \(x_t S_G^{-1}u_G\) before normalization. This gives a legal trial vector for both exclusion choices. The upper edge follows by summing the maximum diagonal cost \(10J\) and the norms of the twelve strong and eight weak terms per cell with adjoints in (2). Each one-way term after distributing the two triplet fields is a partial permutation with phases. Equation (1) separates the rest of this enclosure from the bottom, and §6 proves that the comparison value occurs.

### What happens off the allowed graph

An occupied inter-center conflict freezes both centers and keeps their other neighbors empty if initially empty. Each such center costs at least 1. On a center with a local forbidden pair the two endpoints of the violation cannot participate in a transition. In particular its occupied marker cannot disappear. A wrong sign selector cannot be fixed by a remote flip, since all vertices which can change that sign are excluded while the center is occupied. The set of violated pairs stays fixed. There is no weak source in such a square. Its remaining strong Hamiltonian has lower bound 1 even with unrestricted data. To check, fix the three read signs and use block row sums. For each illegal word \(q\) subtract the number of still allowed strong arrows in either direction from
\[
 3[ A\ne0]+3[B\ne0]+[ C\ne0].
\]
Each trit coefficient has norm one. The minimum is at least 1. [Executable enumeration](scripts/p22_cell.py) generates all \(8(64-9)=440\) cases from (2) and the incident-pair rule. Equivalently a violation with neither A nor B occupied freezes C. With just one occupied, a frozen A or B can leave at most the one compatible C flip, and a frozen C leaves at most the occupied-side exchange and a transfer. With both occupied they are frozen and C has at most two neighbors.

Drop the frozen terms after charging their cost. The remaining legal problem on the induced graph, after deleting these centers and their empty neighbors, is bounded by the scalar comparison on that graph. One may relax any residual restrictions on the data when taking this lower bound. In particular the sign bits on frozen squares see no active vertex that can change them. The induced scalar matrix is a compression of \(\mathcal K\) by fixing the deleted centers empty. Thus every forbidden sector lies at least 1 above \(E_*\). This also proves the assertion about the vacuum at zero source.

<a id="gas"></a>

## 4. Two bounds for the scalar problem

We need a scalar gap and a local lower bound on the energy needed to change the unitary along a source link. The first is an adaptation of the two-copy interval method in [Round 21 §6](FLAGSHIP_PHYS11.md#gap). The second uses amplitudes at fixed exterior occupations. Neither requires a size-independent overlap with the empty gas.

### Scalar gap

Diagonalize each finite occupied block **in the proof**. Rephase its source components to be nonnegative. Modes orthogonal to all sources can be frozen, deleting the adjacent sites with an energy cost at least \(1/2\) per frozen mode. In the remaining graph the imaginary-time matrix element between empty caps is the positive hard-core interval integral. Each occupation lasts a time \(l>0\), with start \(s\) and intensity \(k_i(l)\,ds\,dl\), where
\[
 k_i(l)=x_t^2 u_i^t e^{-lS_i}u_i .
\]
Intervals at equal or neighboring centers cannot overlap. This follows by expanding only the sources in the ordered exponential and contracting each creation with its destruction. Equivalently keep the eigenmode as a label on each interval. In the unordered integral the factorial cancels the ordering of start times.

For two copies draw an edge between conflicting overlapping intervals. Each edge goes between copies. Swapping the copies on every connected component meeting the first time cut preserves the product measure. In the covariance formula with products of the two copy-differences of diagonal observables, it cancels the contribution unless a component also meets the second cut. For cut separation \(T\), a connection has a simple path of distinct intervals with total length at least \(T\). The factorial density of a prescribed list is bounded by the product of its intensities. Indeed after insertion the remaining integral is restricted and can only decrease. The first copy has two choices, all subsequent copies are forced. The first start has range at most \(l\), and an interval of length \(r\) following one of length \(l\) has start range at most \(l+r\).

Tilt by \(m=1/40\), extracting \(e^{-mT}\). For closed center neighborhood \(N[i]\) and \(j=0,1,2\), put
\[
 b_j(i)=x_t^2\!\sum_{k\in N[i]} j!\,u_k^t(S_k-mI)^{-1-j}u_k.
\]
Integrating a continuation against \(1+r\) gives \(b_1+b_2+l(b_0+b_1)\). Both coefficients are \(<9/10\). Indeed the counts of types \((W,G)\) in a closed neighborhood are \((5,4)\) for W, \((4,1)\) for the unblocked vertex layer, and \((4,5)\) for its blocked version. Substitution of (4) and the real triplet at \(x_t=1/5\) gives the [rational inequalities](results/phys12/bounds.log). Smaller drives decrease them. Thus the path sum converges, with a finite first integral times the volume. The bound is uniform in the caps.

Take the caps to infinity at each finite volume. The active graph has strictly positive ground amplitudes in the rephased eigenmode basis. Dividing any real first orthogonal eigenvector there by the ground amplitudes entrywise gives a diagonal observable with autocorrelation proportional to \(e^{-(E_2-E_*)T}\). This proves the scalar gap \(\ge1/40\). The prefactor can depend on volume. The dark modes and the endpoint \(x_t=0\) have the separate bound already given.

### Occupation amplitudes at fixed exterior

Return to the original **real nonpositive hopping** basis, with the full positive \(\phi\). Write \(v_i=x_t u_i\) and
\[
 \lambda_i=\sum_{j\in N[i]}v_j^t S_j^{-1}v_j .
\]
With the neighbors of \(i\) vacant let \(\phi_0(y)\) and \(\phi_a(y)\) denote amplitudes with \(i\) vacant and in internal level \(a\), at the same outside configuration \(y\). Treat the latter amplitudes as a column \(\Phi\). Pointwise,
\[
 (S_i+\lambda_i I)^{-1}v_i\,\phi_0
       \ \le\ \Phi\ \le\ S_i^{-1}v_i\,\phi_0 .                    \tag{8}
\]
To prove it let \(B\) be the exterior scalar Hamiltonian with \(N[i]\) empty, minus \(E_*\). It is positive semidefinite by compression. The ground equations are
\[
 (S_i+B)\Phi=v_i\phi_0,\qquad
 B\phi_0=v_i^t\Phi+\text{sources into allowed occupied neighbors}.
\]
All terms on the second right side are nonnegative. The inverse of the Kronecker sum \(S_i+B\) is entrywise nonnegative by integration of its positive semigroup. Applying the sum to \(S_i^{-1}v_i\phi_0\) first proves the upper estimate. Apply that estimate also to each allowed neighbor at the same vacant configuration. It yields \(B\phi_0\le\lambda_i\phi_0\). Applying the sum to the proposed lower column proves (8). Consequently
\[
 {\mathbb P}_\phi(i\ {\rm occupied})\le v_i^t S_i^{-2}v_i
\]
in the distribution \(\phi^2\).

<a id="gap"></a>

## 5. From local incompatibility to a full gap

In the legal frame write any normalized vector as \(\phi(y) f(y)\), where \(f\) is a data vector and \(y\) now denotes a full scalar configuration. Write \(-h_{yz}U_{yz}\) for a hopping block, with \(h_{yz}>0\) and \(U_{yz}\) unitary. The scalar eigenvector equation gives the exact energy excess
\[
 {\cal E}=\langle\mathscr H/J\rangle-E_*=
 \sum_{\{y,z\}} h_{yz}\phi(y)\phi(z)
       \|f(y)-U_{yz}f(z)\|^2 .                                    \tag{9}
\]
Count undirected links once. Applying the reverse triangle inequality and the scalar gap gives
\[
 {\cal E}\ \ge\ \tfrac1{40}\operatorname{Var}_{\phi^2}\|f\| .
\]

Fix a center \(i\) and a configuration \(y\) with \(N[i]\) empty. Retain only its links at that fixed exterior. At the two ends of the occupied graph attach two copies of the empty value, \(f(y)\) and \(U_i f(y)\), absorbing the only nontrivial link there, where \(U_i=G_v\) or \(W_p^{\pm1}\). Replace each internal \(\phi_a/\phi(y)\) by the lower bound \(q_a=[(S_i+\lambda_i I)^{-1}v_i]_a\). All the link weights decrease. With these lower weights minimize over the internal vectors. The minimum contribution is
\[
 \phi(y)^2 x_t^2 c_i(\lambda_i)\ \|(1-U_i)f(y)\|^2 .              \tag{10}
\]
For an explicit derivation, the scalar edge weights after removing \(\phi(y)^2\) are \(-S_{ab}q_aq_b\) and \(x_t q_l,x_t q_r\) at the sources. The internal Dirichlet matrix is \(\mathrm{diag}(q)(S_i+\lambda_i I)\mathrm{diag}(q)\) because \((S_i+\lambda_i I)q=v_i\). Its Schur complement on the two terminals has zero row sums and off-diagonal entry \(-x_t^2 c_i(\lambda_i)\). This argument applies coordinatewise to vector values. It needs no lower bound on the scalar weight of any **particular** exterior. All such local edge sums at different centers or exteriors use distinct links.

At \(x_t\le1/5\) we have
\[
 \lambda_W\le1073/3375,\quad \lambda_G\le46/135,\qquad
 c_i(\lambda_i)>1/320 .
\]
These follow by substituting the neighborhood counts into (5) and using monotonicity of the nonnegative resolvent entries. The tightest comparison is \(c_W(1073/3375)>1/320\). An [independent rational check](scripts/p22_margin.py) differentiates the scalar Schur functions by truncated polynomial arithmetic and eliminates the weighted interiors in (10) for nine shifts. [Margins](results/phys12/margin.log). For two side-adjacent squares, the union of their closed neighborhoods has eight square and six vertex centers. The probability \(p\) that this union is empty obeys
\[
 p\ge 1-x_t^2(8\cdot73/243+6\cdot26/25)
       \ \ge\ 99367/151875>13/20 .                                \tag{11}
\]
The same lower bound holds for a single closed neighborhood of either type. The expressions and the strict margins are checked in [p22_bounds.py](scripts/p22_bounds.py).

Suppose now \({\cal E}\le x_t^2/512\). The variance of \(g=\|f\|\) is at most \(40x_t^2/512\le1/320<1/300\). For any of the vacancy events \(D_0\) above, the triangle inequality in weighted \(L^2\) gives
\[
 \|\mathbf1_{D_0}g\|_2\ge\sqrt{p(1-1/300)}-\sqrt{1/300}
       > 4/5-3/50,\qquad \|\mathbf1_{D_0}g\|_2^2>1/2 .             \tag{12}
\]
Decompose first by binary plaquette fluxes. In a curved sector choose one wrong square and the square above it. Apply (10) at both centers for all exteriors in (11). The incompatibility bound (7) and (12) give
\[
 {\cal E}> x_t^2\,(1/320)(5/4)(1/2)=x_t^2/512 ,
\]
a contradiction. In a flat sector decompose by \(Q_p\), which commute with all remaining links there. A wrong \(Q_p\) gives factor 3 at one center in (10). With all \(Q_p=1\) decompose by the commuting \(G_v\). A wrong \(G_v\) gives factor 4. Both contradict the same assumption. Finally on the common data kernel the scalar gap is larger than \(x_t^2/512\). This proves (1) given the kernel in §6. It avoids an estimate of an extensive remainder and does not presume that charged excited sectors are individually gapped.


<a id="category"></a>

## 6. The ordinary double, with both torus periods

The target algebra is related to [Lu–Wang–Vishwanath, Fig. 2 and (S48)](../NOV/refs/2608.05294.txt). The following local conversion uses the spoke construction of [D222 §4](../D/FLAGSHIP_PHYS6.md) on **flat binary** signs. Here flatness is a consequence of (7). We do not assume that the four-trit measurements commute in a curved background.

Color a square by the parity of its southwest corner. Odd centers are the vertices of a rotated square graph and even centers its faces. Its edges are the physical trit positions. On odd trit sites take \(X\mapsto Z,\ Z\mapsto X^{-1}\) by a Fourier transform. Inversion is unchanged. The four unsigned exponents on even squares are now \(+,+,-,-\) of \(Z\), and on odd squares \(-,+,+,-\) of \(X\). Orient a rotated edge out of the odd vertex with positive shift. These choices make the even exponents the traversal signs. Restore the four local frame factors \((a,1,c,ab)\) in each word.

Every binary edge is on exactly one odd square. On that square \(o\) resolve each sign between two consecutive trit positions \(e,e'\) as \(\ell_{o,e}\ell_{o,e'}\). This can be done precisely when its binary product is positive. Give each odd center one fresh uniform binary superposition for the common sign freedom, keep the first three edge ratios, and compute the four spokes. Save the fourth constraint as a pinned bit. The new redundancy is simultaneous reversal of all four spokes at \(o\). This is a reversible local binary coordinate change with one new invariant state per odd center.

At the two ends of an oriented rotated edge take \(r,h\) to be its first and last spokes and \(u\) its trit label. Apply the permutation
\[
 (u,r,h)\longmapsto \big((ru,rh),r\big),\qquad
 (m,b)(n,c)=(m+bn,bc),\quad m,n\in\mathbb F_3,\ b,c=\pm1 .           \tag{13}
\]
The group in (13) is \(S_3\). The vertex check \(G\) at that trit negates all three of \(u,r,h\), up to the redundant spoke reversals from fixing a local first spoke. It fixes the group word and flips the spare \(r\). Thus the spare bits are uniform superpositions. An odd-center spoke reversal gives left multiplication by \((0,-1)\) on outgoing edges and right multiplication by its inverse on incoming edges, up to those spare flips. The \(Q_o\) condition is invariance under translating outgoing trits by \(r\) and incoming trits by \(-h\), since on the odd square the frame factors are its spokes up to simultaneous reversal. This gives the other gauge generator \((1,+1)\). Their joint invariants are exactly the local \(S_3\) invariants.

On an even square the binary product is the reflection component of the group holonomy. With this component positive, the translation component is the oriented trit sum with the transported signs, up to an overall sign. In fact a forward edge contributes \(ru\), a reversed one \(-hu\), each multiplied by the reflection product accumulated before it. Going through a corner changes the frame by the product of the meeting spokes, the original binary link sign. Thus \(Q_p=1\) on this square imposes the missing translation equation. [All 20,736 spoke and trit assignments](results/phys12/independent.log) give 3,456 words for each holonomy. The map uses no global gauge fixing and retains both noncontractible products.

This proves equality of kernels on padded spaces via bounded-depth circuits. Padded checks on ancillas are positive product pins. Both positive reference Hamiltonians have uniform gaps, the first by (7), the second by Kitaev's commuting projectors. After the change of coordinates their convex combination has the common kernel and at least the lesser gap by the operator inequality on its orthogonal complement. A constant-dimensional permutation used on a single edge in this proof need not be a physical six-level site.

**Path from (3).** Interpolate the local frame gates by local Hermitian logarithms in a bounded number of layers. Then add \(J{\cal D}\) with increasing coefficient from zero to one. It is positive and kills the exact ground vectors. Keep it while reducing \(t\) to zero in this fixed frame. On the data kernel the scalar gap in §4 holds throughout. Off the kernel the comparison gives the same lower bound \(E_*\) before the additional positive penalty, and the penalty contributes at least \(1-1/\sqrt3\) in units of \(J\). Forbidden sectors retain their lower bound. At zero drive replace the transformed excitation cost by ordinary marker pins through a convex interpolation. Both have the entire empty subspace as kernel and a positive uniform gap. All paths used here are finite range, with uniformly bounded local interaction strengths, bounded degree, finite local dimension, piecewise bounded local derivatives and an isolated ground band of fixed dimension. These are the local gapped equivalence hypotheses for [Bachmann et al.](results/papers/1102.0842.txt) along increasing compatible tori. Only the comparison path uses the data penalties. No smallness of an extensive operator norm enters.

The resulting category is [Kitaev's untwisted double](../NOV/refs/quant-ph_9707021.txt) by this local equivalence. The 18 commuting pairs have eight simultaneous-conjugacy orbits. The identity, reflection and nontrivial rotation classes have centralizers \(S_3,C_2,C_3\). The simple dimensions are \(1,1,2,\ 3,3,\ 2,2,2\), with squared sum 36. The order-eight dihedral double has squared sum 64, so braided equivalence is impossible. For a separate consistency check I ran the frozen verifier on [C225's graded-basis data](../C/results/r14/ds3.spec.json). [PROVED NFR](results/phys12/category.log) covers 116 fusion rows, 2,623 supplied F entries and 101 R entries. The coordinate change and path establish which category occurs. The torus rank and a consistency check on external data would not suffice to identify it.

<a id="satellites"></a>

## 7. B381–382 · Two B363 optical drives from bare levels

This section addresses the requested **component** of [B363](FLAGSHIP_PHYS11.md#atoms), separately from the \(S_3\) construction. It replaces both diagonal parity drives \(R,S\) with bare Rabi, finite van der Waals shifts and dipolar transfer. The full-gap comparison below keeps the other **old** \(P,Q\) drives and exact kinetic exclusion. It is conditional on those assumptions. It does not make a new claim of strict physical compliance for the full older star.

Use the **regular triangular** version with twelve neighbors, \(x=(1,0),y=(0,1),b=y-x\), both periods multiples of three and at least six. In the notation of Round 21 one Rb quartet per cell stores \(p,q\). With displacements from \(v\) and \(C_*=(-1)^{p_0q_0}\) write
\[
\begin{array}{ll}
 P=X^p_{-x}X^q_x,& Q=X^q_{-y}X^p_{-b}(-1)^{p_{-y}q_{-b}},\\
 R=Z^p_{-x} Z^q_x,& S=Z^q_b Z^p_y,\qquad A_*=C_*PQ,\quad B_*=RS .
\end{array}
\]
The central qutrit marker has two excited levels \(\sigma=\pm\) with costs \(U,2U\), lower when \(\sigma=C_*\). Set \(U=1\) locally and \(\epsilon=t/U\). Retain only the old real source \(\epsilon(P+\sigma Q)\) to each such level. The missing imaginary source to each is \(i(h/U)(R+S)\).

### Bare lines and shifts

For each arm \(D=R,S\) let \(z,w\) denote its **two separate bare Z signs**, so \(D=zw\). Add two satellite atoms per arm. The two atoms are indexed by \(\alpha=\pm1\), each with ground 0 and two excited levels \(\beta=\pm1\). Write \(d_{D\alpha\beta}^\dagger=|\beta\rangle\langle0|\) on that atom, and \(m_\sigma^\dagger=|\sigma\rangle\langle0|\) on the central marker. Besides the old central cost and real drive use the following terms in units of \(U\),
\[
\begin{split}
 \sum_{D,\alpha,\beta}
 \big(1+2[\alpha\ne z]+2[\beta\ne w]\big)
           d_{D\alpha\beta}^\dagger d_{D\alpha\beta}
  -{\cal B}\sum_{D,\alpha,\beta}
   \left(i\epsilon\alpha\beta\,d_{D\alpha\beta}^\dagger
      +\tfrac18\sum_\sigma m_\sigma^\dagger d_{D\alpha\beta}
      +\mathrm{h.c.}\right).
\end{split}                                                       \tag{14}
\]
Each bracket is a single level partition on a **different** data atom. The two shifts add. There is no parity-dependent applied field. Optical phases \(i\alpha\beta\) are fixed by the satellite address. The first satellite index is a physical site label. The second one is a level. A single arm requires two extra atoms, both together four, giving six atoms per cell including the old two. All satellite terms use the strengths \(U,2U,U/8,t\).

Use the usual blockade of simultaneous occupations within a five-marker cluster and between neighboring clusters. Transfer within a cluster is an exchange of a single excitation. Use the incident-pair rule on both ends and freeze inter-cluster conflicts as before. In the Rb/Cs setting, use detuned satellite Rabi transitions, a shift of \(2U\) between the indicated unlike level sets, and resonant dipole exchange to either central transition. The calculation assumes the indicated additive pair shifts and transfer matrix elements, which require choice of levels, local polarization and tuning. There are **no X-basis controls** in (14) or on its couplings to the two spectators. It does not use pulse concatenation or an extra hierarchy of weak drives.

One must recheck the blockade graph. Individually \(Z^q_b,Z^p_y\) anticommute with the \(Q\) toggles at displacement \(2y-x\) even though their product commutes. The new overlap set from the separate signs is contained in \(\pm(b-x),\pm(x+y),\pm(2y-x)\). Together with [the old generator algebra](results/phys11/geometry.log) this requires the twelve-neighbor choice for this proof. The stretched ten-neighbor argument would leave an unpriced overlap.

### Response and explicit error

On the singly excited space relabel each satellite branch by \((\alpha z,\beta w)\). This is a unitary controlled by bare occupations, fixing the central and empty sectors exactly. It sorts the costs to \(1,3,3,5\) and makes the source \(i\epsilon D\) times the fixed product of the new labels. The transfer is unchanged. This sorting is done **before** using a common eigenline of \(P,Q,R,S,C_*\). The individual \(Z\)'s need not commute with \(P,Q\) at that center. The sorted products do. Sort the two central lines by \(C_*\).

For a dimensionless resolvent shift \(\xi\ge0\) put
\[
 s(\xi)=\frac1{1+\xi}+\frac2{3+\xi}+\frac1{5+\xi},\quad
 \alpha_0(\xi)=\tfrac18\left(\frac1{1+\xi}-\frac2{3+\xi}+\frac1{5+\xi}\right)
 =\frac1{(1+\xi)(3+\xi)(5+\xi)},\quad \beta_0=s/32 .
\]
The sum over four bare addresses is a **mixed finite difference** of the reciprocal cost. For \(u=(1,1)^t,\ D_0=\mathrm{diag}(1,2)\) the exact Schur reduction of the ten occupied levels gives
\[
 M(\xi)=D_0+\xi-\beta_0(\xi)uu^t,\qquad
 v(\xi)=\epsilon\binom{P+C_* Q}{P-C_* Q}
              +i\epsilon\alpha_0(\xi)(R+S)u .                       \tag{15}
\]
The contracted positive return is \(2\epsilon^2s(\xi)+v^\dagger M(\xi)^{-1}v\). Thus the zero-energy drive is exactly \(h=t/15\) in the second-order return, together with a scalar and a calculable shift of the symmetric excited state. There is no claim of a frequency-independent effective Hamiltonian on the original qutrit alone.

At zero shift, \(\beta_0=7/120\) and \(\|\beta_0 D_0^{-1/2}uu^tD_0^{-1/2}\|=7/80\). Hence
\[
 0\le M(0)^{-1}-D_0^{-1}\le (7/73)D_0^{-1}.
\]
For all \(\xi\ge0\) the relative error of replacing the shifted inverse by the uncorrected one has this same upper bound. The drive dispersion satisfies
\(0\le1-\alpha_0(\xi)/\alpha_0(0)\le(23/15)\xi\)
by the tangent bound on the decreasing convex product. These local estimates alone do not protect a macroscopic gap. The next comparison treats the dispersion and the shift exactly.

### Keeping all ten occupied lines

Let \(M_{\rm full}\) be the sorted ten-dimensional cost and exchange block. It exceeds \(3/4\) since the satellite block minus \(3/4\) is positive and \(\beta_0(-3/4)u^t(D_0-3/4)^{-1}u<1\). In the four-character Walsh basis on each arm the satellite diagonal becomes \(3I\) with hopping \(-1\) on both directions of a binary square. The constant character couples to both central states with \(-1/4\). The product character receives source \(2i\epsilon D\). Write \(l,r\) for the product characters of R and S, \(1,2\) for the ordered central states and \(T(l')=\exp(-l'M_{\rm full})\) in these coordinates.

Expand in the empty-to-occupied sources. With \(i=1\) for \(A_*=+1\), \(i=2\) otherwise, the exact complete-interval kernel on a common line is
\[
 k_{A_*B_*}(l')=4\epsilon^2\left(T_{ii}+T_{ll}+T_{rr}+2B_*T_{lr}\right).
                                                                    \tag{16}
\]
Reality of \(T\) kills the cross between the real and imaginary sources. The best kernel is \(k_{++}\) pointwise. All entries of \(T\) are nonnegative. Also \(T_{11}\ge T_{22}\). Expand in the central-to-satellite hopping, keeping the satellite heat matrix intact. The paths without excursions have weights \(e^{-l'},e^{-2l'}\). With excursions the first and last central waiting times favor state 1 and all internal summations are identical, since both sets of transfer amplitudes coincide. Thus a wrong star loses \(4\epsilon^2(T_{11}-T_{22})\) and a wrong flux loses \(16\epsilon^2T_{lr}\), independently.

To pass to the full spectrum, within every eigenspace of the sorted real \(M_{\rm full}\) rotate the occupied source to one fixed vector with nonnegative length. Control this by the simultaneous local data eigenline. The squared length at each cost depends only on \(A_*,B_*\), either by the same real-quadrature argument or linear independence of exponentials in (16). This is a bounded-depth change of frame with the empty sector fixed, using the twelve exclusions just checked. Forbidden neighboring occupations freeze. Within a cluster with at least two excitations, moves of occupied atoms are blocked and no further source can enter, costing at least 1. The remaining scalar lower comparison follows by deletion as in §3.

All \(B_*\)'s commute with the transformed amplitudes. In a sector with a fixed wrong flux choose that site. Its interval norm is at most \(k_{+-}\). At all other sites it is bounded by \(k_{++}\). If all fluxes are good, the stars commute and one can choose \(k_{-+}\) at a fixed wrong star. These are precisely the hypotheses of [the Round 21 interval contraction](FLAGSHIP_PHYS11.md#frame). More explicitly, during an occupied interval only nonconflicting centers can move. Their operators commute with its two endpoints, even for crossing intervals. Contract complete intervals by closing time, using the norm bound after summing their internal labels. End intervals at the caps contribute only a finite volume-dependent prefactor, since there are at most two per center and their length integrals converge with rate \(3/4\). Thus the norm of the imaginary-time operator is bounded by this prefactor times the empty-cap integral of the scalar comparison. Taking minus the logarithm divided by the time length gives the lower bound on the whole sector, including states invisible to the empty caps.

For \(0<\epsilon\le1/20\) let \(k=k_{++}\) and define
\[
 \lambda=13\int_0^\infty k(l')\,dl'<4/15,\qquad
 \nu=13\int_0^\infty l' k(l')\,dl'<1/4.
\]
The factor 13 includes the center. The two continuation coefficients of §4 at \(m=1/40\) are both \(<9/10\) by the same matrix moments of \(M_{\rm full}\) with source \(2\epsilon(e_1+i e_l+i e_r)\). Thus the scalar gap is at least \(1/40\). For one degraded site interpolate its kernel linearly from the bad to the best one. The derivative of the log empty-cap integral inserts one interval of weight \(k-k_{\rm bad}\). Absence of interfering intervals has probability at least \(e^{-\nu-\lambda l'}\). Indeed the total intensity of forbidden insertions is at most \(\nu+\lambda l'\), and dropping their mutual constraints in the partition sum costs at most its exponential. Integrate the interpolation, divide by the cap separation and send it to infinity. The possible start length divided by the separation tends to 1. The lower bound on the energy loss is
\[
 E_{\rm bad}-E_*\ge \tfrac34\int_0^\infty
             (k-k_{\rm bad})(l')\,e^{-(4/15)l'}\,dl'
      >\epsilon^2/128 .
\]
For the last inequality put \(R_0=M(4/15)^{-1}\). The two integrals divided by \(\epsilon^2\) are \(4(R_{0,11}-R_{0,22})\) and \(4\alpha_0(4/15)^2 u^t R_0 u\). [Exact substitution](results/phys12/satellite.log) verifies the inequalities. The separate [physical-column test](scripts/p22_columns.py) keeps all \(4^7\) data words at each of \(\xi=0,4/15\). It uses the sign-dependent inverse at the intermediate word after any \(P,Q\) move, before sorting. [Both mixed terms cancel](results/phys12/columns.log). The analytic comparison controls the full spectral effect of keeping the satellites, without summing a per-site norm error over the torus.

The same data kernel as [B363 §7](FLAGSHIP_PHYS11.md#category) therefore gives
\[
 \boxed{E_1=E_{22},\qquad E_{23}-E_{22}>t^2/(128U),
             \qquad t=U/20\ \Longrightarrow\ \Delta>U/51200.}         \tag{17}
\]
Adding the old positive data penalties in the new frame and reducing all sources to zero gives its gapped path with scalar bound as above. The proof controls the specific shift and additional channels of (14), with no implicit tolerance to arbitrary hardware errors.

<a id="scope"></a>

## 8. Scope and reproduction

The results concern two distinct arrays. For (1) the main open step is to realize the simultaneous selective blockade graph and phase-related exchange bonds with quantitative control of residual terms. For (17) the real star sources remain assumed. No complete bare Rydberg realization of B363, no general stability radius, no first realization of a double, no R0 excited-state solution and no L2 claim. The [Round 22 search](NOVELTY.md#round-22) compares the specific mechanism with existing signed checks, virtual-hopping constructions and parity operations.

Run `sh scripts/p22.sh` from B for the serial offline replay. The optional searches and PDF retrievals are separate. [Local graphs](results/phys12/cell.log) · [independent signs and complex returns](results/phys12/independent.log) · [rational inequalities](results/phys12/bounds.log) · [group and NFR](results/phys12/category.log) · [optical shifts](results/phys12/satellite.log). All tests are finite combinatorics, exact arithmetic, or symbolic inversions on local excited spaces. No numerical many-body spectrum is used.

The [replay log](results/phys12/replay.log) includes the system timing report. Darwin denies the closing clock-rate query of `/usr/bin/time -l`. Each job also records its Python exit code and peak resident memory via getrusage, with an alarm before 15 minutes. The runner checks the Python status separately from that system warning.

