# The dihedral double from one pair source and one exchange

Thread B · Round 26 · [B438–452](CARDS.md#round-26) · [prior art](NOVELTY.md#round-26) · [independent return](scripts/p26_independent.py) · [group map](scripts/p26_lattice.py)

**B451.** A four-level atom admits two different flips, each on two doublets. On one doublet reversing a flip changes its sign, on the other it leaves the flip alone. This makes a four-state clock out of ordinary level transitions. At a square one laser channel excites a pair of atoms. A second channel excites a single atom while changing a clock. Resonant exchange connects the two configurations. The square reads only three of its four binary links. A negative flux across the missing link makes two adjacent measurements anticommute. This is how the model suppresses binary flux without an independent magnetic drive.

**Theorem 1.** On a square torus with both primitive periods even and at least six, take \(J>0\), \(0<t\le J/5\). Index the eigenvalues of the full tensor-product Hamiltonian (4) in increasing order with multiplicities. Then
\[
 \boxed{\quad E_1=E_2=\cdots=E_{22},\qquad
     \frac{t^2}{200J}< E_{23}-E_{22}<\frac{t^2}{22J}.
     \quad}                                                       \tag{1}
\]
At \(t=J/5\) this puts the gap strictly between **\(J/5000\)** and **\(J/550\)**. It holds with no A–B exclusion, with any fixed repulsive A–B density shift (B452, e.g. \(2J\)), and with ideal A–B exclusion (B450). The starting vacuum has free clock and binary data. The exact second-order Hamiltonian has gap \((6-2\sqrt5)t^2/(91J)\). The six-atom model has three strengths in B451 and four with the optional shift. There is one three-level atom and five quartets.

**B449.** A direct alternative uses two pair sources as in [B378](FLAGSHIP_PHYS12.md), with six quartets. The same 22 energies coincide and
\[
 \frac{t^2}{360J}<E_{23}-E_{22}<\frac{t^2}{38J},
 \qquad \Delta_{\rm eff}^{[2]}=\frac{49(6-2\sqrt5)t^2}{7344J}.       \tag{2}
\]
The lower bound at the ceiling is \(J/9000\).

Both are **R1, \(K=2\)** in the tunable source amplitude. A local gapped path identifies the bulk as the **ordinary** \(\mathcal Z(\mathrm{Vec}_{D_4})\), with \(D_4\) the square group of order eight. Its rank is 22 and global Frobenius–Perron dimension is 64. The target line of the brief calls this L3. The program definition requires L2 for L3, so I record **integral L1, rank 22**. There is no integrality escape here.

**Physical scope.** The theorem assumes the ideal kinetic blockade of B378, specified on bare level pairs, with simultaneous addressed exchanges. All active lines before blockade are fields or two-atom couplings. No gauge or flux constraint is imposed on the microscopic data. Allowing finite \(V\) in B452 removes just one optional exclusion. In particular the last restriction involving a reference level is still exact. The proof gives neither a general finite-blockade tolerance nor an exact solution of the excited many-body spectrum.

![Exchange paths at a square and the defect that sets the second-order gap](results/phys16/exchange.svg)

<a id="atoms"></a>

## 1. Physical Hamiltonians

Use a square lattice with one set of atoms \(T_v,S_v,F_v\) at each vertex and \(A_p,B_p,C_p\) at the center of its northeast square. The Hamiltonian has the two unit translations of this lattice. The later color convention is a change of coordinates in the proof. It does not double the physical cell.

| Atom | Bare states | Role |
|---|---|---|
| \(T\) | \((u,w)\) with \(u,w=0,1\) | Clock as two binary labels on one atom |
| \(S\) | \((s_x,s_y)\) with \(s_x,s_y=\pm1\) | Signs on the two outgoing edges |
| \(F\) | \(0,+,m,-\) | Vacuum and Zeeman triplet |
| \(A,B\) | each \(0,+,-,e\) | Two alternative locations of a resonant excitation |
| \(C\) | \(0,+,-\), also \(f\) in B449 | Third atom of the square |

<a id="axes"></a>

### A clock with no diagonal clock bond

On the physical quartet take
\[
 X|u,w\rangle=i^w|1-u,w\rangle,\quad
 Z|u,w\rangle=(-1)^{u(w+1)}|u,1-w\rangle,\quad
 L|u,w\rangle=(-1)^{uw}|u,w\rangle .
\]
Here \(X^2=(-1)^w,\ Z^2=(-1)^u,\ ZX=iXZ\), and \(L\) conjugates both flips to their adjoints. On the ordered doublets \(X\) is \(\sigma_x,i\sigma_x\) and \(Z\) is \(\sigma_x,i\sigma_y\). All individual transition magnitudes are one, with fourth-root phases. Set
\[
 |j\rangle_{\rm clk}=X^j(|0,0\rangle+|0,1\rangle)/\sqrt2,\qquad 0\le j<4 .
\]
These four vectors are orthonormal, \(X\) shifts \(j\), \(Z\) gives \(i^j\), and \(L\) sends \(j\) to \(-j\). This fixes the phase of the inversion, including its two fixed states. The normalization occurs only in the proof. [Explicit matrices](results/phys16/cell.log).

On \(S\), write \(F^x,F^y\) for flips of the respective signs. The symbols \(F^x,F^y\) act on S, while \(F\) with a site subscript denotes the separate Zeeman atom. At \(v\) define
\[
 N=F^x_vF^y_v,\qquad H=F^x_{v-\hat x},\qquad K=F^y_{v-\hat y}.
\]
Each is a permutation on one quartet. Number the corners of a square \(0,1,2,3\) counterclockwise from southwest. Write
\[
 a=s_x(0),\quad b=s_y(0),\quad c=s_y(1),\quad d=s_x(3),\quad r=ab .
\]
The \(r=+1\) test is membership in the two equal-label levels of **one** \(S_0\).

### Kinetic zeros

Let \(n=1-|0\rangle\langle0|\) on any marker, i.e. \(F,A,B,C\). A square center is occupied if any of \(A,B,C\) is excited. A vertex center is occupied if F is excited. Forbid two occupied centers at distance at most \(6/5\) in units of a translation. This is a list of pairs of nonzero occupations across the centers. It excludes side neighbors and the four incident vertices of a square, as well as nearest vertex pairs. The next distance is \(\sqrt2\). Offsets of norm below \(1/20\) preserve the separation between the two sets of distances. The rule is between **distinct** centers. One may also omit vertex–vertex exclusions in every result below.

Within a square and its sign atoms take the following additional forbidden pairs. In the table an implication forbids the first level with the complement of the required set on the other atom.

| Applies to | If | Require |
|---|---|---|
| All | \(A=\sigma\) | \(a=\sigma\) |
| All | \(B=\sigma\) | \(c=\sigma\) |
| All | \(C=\sigma\) | \(r=\sigma\) |
| B450–452 | \(C=\sigma\) | \(A\ne0\) |
| B449 only | \(C=f\) | \(A\ne0\) |
| B449 only | \(C=\sigma\) | \(B\ne0\) |
| B449 and B450 | \(A\ne0\) | \(B=0\) |

Use both \(\sigma=\pm1\). In **B451–452** a nonempty B is fully compatible with A and C. There are just the three sign selectors and one condition on the internal occupations. In particular \(A=0\) must be selectively blockading for the C transitions.

For a transition at one center, \(\mathcal B\) requires the other centers in its exclusion neighborhood vacant. At both ends require that no forbidden pair touches a marker being changed. Require the same for a changed sign whenever its selector is affected, which is automatic by the inter-center rule. Apply a simultaneous pair move in one step. This prescription includes the illegal sectors of the tensor product, and gives a Hermitian operation with the same rule for the adjoint. Only bare occupations are used in this operation. The four-level clock is never measured by a blocker.

### Active interactions

Use \([i:j]_R=|i\rangle\langle j|_R\), with \(\sigma,\tau=\pm1\) summed where indicated. Write the one-way terms. The common part and the two alternative endings are
\[
\begin{aligned}
 Y_v={}&J\big([+:m]_{F_v}+[m:-]_{F_v}\big)(H-iK)
          +t\big([+:0]_{F_v} L_v+i[-:0]_{F_v}N\big),\\
 Y_p^0={}&J\left([e:0]_B[0:e]_A+
       \sum_\sigma\big([e:\sigma]_A Z_0^\sigma+
                        [\sigma:e]_B Z_2^{-\sigma}\big)\right),\\
 Y_p^{\rm mix}={}&Y_p^0+J\sum_\tau[0:\tau]_C X_3^{-\tau}
       +t\left(\sum_{\sigma,\tau}[\sigma:0]_A[\tau:0]_C+
                \sum_\sigma[\sigma:0]_B X_1^{-1}\right),\\
 Y_p^{\rm pair}={}&Y_p^0+J\left([0:f]_C X_1+
                 \sum_\tau[\tau:0]_C X_3^{-\tau}\right)
       +t\left(\sum_\sigma[\sigma:0]_A[f:0]_C+
                \sum_{\sigma,\tau}[\sigma:0]_B[\tau:0]_C\right).
\end{aligned}                                                       \tag{3}
\]
Use \(Y_p^{\rm mix}\) for B450–452 and \(Y_p^{\rm pair}\) for B449. The Hamiltonian is
\[
\boxed{\begin{aligned}
 {\cal H}={}&3J\sum_v n_{F_v}
       +\sum_p\left(3J(n_A+n_B)+J n_C+V n_A n_B\right)\\
       &-\sum_v\mathcal B(Y_v+Y_v^\dagger)
        -\sum_p\mathcal B(Y_p+Y_p^\dagger).
\end{aligned}}                                                       \tag{4}
\]
Take \(V=0\) except in B452. No further term is needed. There are six oriented vertex terms and thirteen square terms in the mixed array, fourteen in the pair array, before resolving quartet entries. Resolving each permutation or signed diagonal into four lines gives 61 one-way entries per mixed cell and 59 per pair cell. In the full disk there are \(2\cdot9+4\cdot3+2=32\) inter-center marker pairs per translation. A move can check 16 external marker occupations plus the indicated internal conditions. This would fail literal support two if all passive blockade factors were expanded and counted as active spins.

**Platform.** In a layered \(^{87}\mathrm{Rb}/{}^{133}\mathrm{Cs}\) tweezer array, take resolved hyperfine and Rydberg-dressed levels. Differential light shifts give \(J,3J\) and an optional repulsive van der Waals shift gives \(V\). Tune the two \(e\) levels for resonant dipole transfer. Pair-state optical dressing supplies the A,C double excitation at \(t\), and also the B,C one in B449. The mixed B source is an exchange with the fixed doublet flip on corner 1. Resolve the two doublets of each clock bond and use Raman-assisted flip-flops and double-flip sidebands of equal magnitude, with the phases in (3). For \(E\otimes U+\mathrm{h.c.}\) the two quadratures of the transition E couple to the cosine and sine of U. On the stated doublets only one quadrature is present per doublet. The two triplet bonds are perpendicular spin-one axes coupled to sign flips. The weak \(L\) contact is a transverse field of opposite sign on one bare level of T, and \(N\) exchanges two pairs within one S atom. State-dependent pair shifts are assumed to give the specified ideal kinetic zeros. [Steinert et al.](../NOV/refs/2206.12385.txt), [de Léséleuc et al.](../C/references/r23_1705.03293.txt), [Paris-Mandoki et al.](../C/references/r23_1605.00259.txt) and [Liu et al.](results/phys12/2407.17554.txt) support individual ingredients. Simultaneous resonances, branch matching, suppressed unwanted bonds and the selector table are substantial engineering assumptions. The strength count is for the static spin Hamiltonian. It does not count optical frequencies, phases, species control or addressing as separate exchange magnitudes.

<a id="trials"></a>

### Small failures that fix the choice of lines

B438–440 fail the physical count in the [card list](CARDS.md#round-26). On the four-level trial, rephasing the reflection as \(\eta L\) leaves its square scalar, whereas a quaternion lift requires the nonscalar \(X^2\) (B441). With only squared axes the sign choices disappear. All \(W_p^2\) then commute, independent of the signs. For instance, use a common \(X^2=Z^2=1\) state at each site, put a single negative sign in a positive sea and average the electric changes. The resulting nonzero state has two wrong fluxes at no cost (B442). The state is just the bare \(|0,0\rangle\), also fixed by L.

A direct use of \(Y=XZ\) with the original inversion gives \(Y^4=-1,\ LYL=-iY^\dagger\). At corner zero, after the sign flips, \(L Y^{-a} L=i^a Y^a\), which changes the word (B443). B444 fails because \(U^{-1}=U U^2\) and \(U^2\) has both signs for either axis. The quartet in B445 deals with both problems.

At \(t=0\), dropping the C reference condition in B451 immediately creates a C excitation with a unitary clock factor and norm \(J\) from any empty fixed-sign input (B446). Driving A alone instead of A and C jointly in B450 removes \(X_3^{-r}\) from the loop since every C excursion returns at the same A end (B447). A factor \(i\) on the A,C source instead selects \(iW_p=1\) at maximum response. The electric change at corner 1 takes that space to \(W_p=+i\) (B448). This only rules out a simultaneous minimum for those lines.

<a id="return"></a>

## 2. The smallest return

Write \(x=t/J,\ v_0=V/J\) and divide all energies by J until stated otherwise. Let \(P\) be the empty-marker subspace. It contains **all** data states, with dimension \(16^n\), \(n=L_xL_y\). Define
\[
 G_v=L_vNHK,\qquad W_p=Z_0^a X_1 Z_2^{-c}X_3^{-r},\qquad
 B_p=abcd,\qquad C_p^{\rm re}=(W_p+W_p^\dagger)/2 .
\]
Here \(B_p\) denotes binary flux, distinct from marker B. These data operators occur in the calculation. They are absent as microscopic checks.

### Electric response

On any joint eigenline of \(L,N,H,K\), in order \(+,m,-\), the occupied matrix and the dimensionless source are
\[
 M=\begin{pmatrix}3&-f&0\\-\bar f&3&-f\\0&-\bar f&3\end{pmatrix},
 \quad f=H-iK,\qquad b_G=(L,0,iN)^t .
\]
Then \(|f|^2=2,\ (\bar f)^2=2iHK\). The costs are \(1,3,5\), and \(b_G^\dagger M^{-1}b_G=(14+4G_v)/15\). Starting at the + source, removal of the two internal phases gives the triplet with \(f=\sqrt2\), denoted \(S_G\). The other source acquires \(G_v\). In the positive comparison use \(u_G=(1,0,1)^t\). Its squared weights at 1 and 5 are one each.

### Exchange response

At fixed signs put the A-side words in order
\[
  (a,0,0),\ (e,0,0),\ (a,0,h),\ (e,0,h),
\]
where \(h=r\) in the mixed array and \(h=f\) in B449. The B-side words start with \((0,c,0),(0,e,0)\). Only B449 adds \((0,c,r),(0,e,r)\) to that side. Use one-based row numbers and define
\[
 T=\begin{pmatrix}
 3&-1&-1&0\\-1&3&0&-1\\-1&0&4&-1\\0&-1&-1&4
 \end{pmatrix},\qquad D=\begin{pmatrix}3&-1\\-1&3\end{pmatrix},
 \qquad
 S_0=\begin{pmatrix}T&-|2\rangle_A\langle2|_B\\
                -|2\rangle_B\langle2|_A&D_B\end{pmatrix}.           \tag{5}
\]
Here \(D_B=D\) for mixed and \(T\) for pair. The two source rows are \(\ell=3\) on A and \(j=1\) on mixed B or 3 on pair B. Write \(u_W=|\ell\rangle_A+|j\rangle_B\). The symmetric matrix (5) is the comparison with unit transport on its one transfer bond.

For the mixed case put \(U=Z_0^a,\ R=X_3^{-r},\ M'=Z_2^c,\ F'=X_1^{-1}\). A simple change of local frame maps the data vector on each word to the following multiple of it in the physical basis,
\[
 \begin{array}{c|c|c}
 & A\text{ side in the above order}& B\text{ side}\\\hline
 {\rm mixed}&R,\ UR,\ 1,\ U&F',\ M'F'\\
 {\rm pair}&X_1,\ UX_1,\ 1,\ U& X_3^r,\ M'X_3^r,\ 1,\ M'
 \end{array}
\]
Both possible orders of exchanging on the two excited atoms give the same product. The weak sources and all the internal bonds become scalar except the transfer from A row 2 to B row 2, which carries precisely \(W_p\). The Hamiltonian matrix element on it is \(-W_p\). In particular the square has a genuine two-spin excitation with two independent exchanges, and no prescribed time register.

**Simultaneous occupation.** In B451–452 there are also eight words \((i,k)\) with A-side label \(1\le i\le4\) and B-side label \(1\le k\le2\), taking A,C from the first and B from the second. Their frames multiply the two entries in the mixed row. A transfer requires a vacant destination and cannot connect these words. A transfer leaving C occupied and A empty is blocked. Every weak edge into the eight words is now scalar. The full positive comparison on the fourteen occupied words is
\[
 S_W(x,v_0)=
 \begin{pmatrix}
 S_0&-x M_1^t\\
 -x M_1&T\otimes I_2+I_4\otimes D+v_0 I_8
 \end{pmatrix},
 \qquad M_1(\alpha,\beta)=\alpha\otimes |1\rangle+|3\rangle\otimes\beta . \tag{6}
\]
Extend \(u_W\) by zeros here. In B449–450 \(S_W=S_0\). This gives respectively 11, 8 and 26 allowed undirected edges per square including the vacuum, for B449, B450 and B451–452. The same eight extra words that change the interacting gas at finite x cannot enter the two-insertion return.

At \(x=0\) the occupied costs are \(>1/2\) by the pivots in §4. The forbidden sectors have the separate estimate below. Thus \({\cal H}_0\) has kernel exactly P. There is no first order. To go out and back with two sources the same center is necessary. On a square, cut the transfer bond and rotate all B-side vectors by the same \(W_p\) to put the transport on the right source. This is for the **core** (5) only. For \(i=G,W\) write
\[
 r_i=u_i^t S_i(0)^{-1}u_i,\qquad c_i(z)=
 \langle\mathrm{left}|(S_i(0)+zI)^{-1}|\mathrm{right}\rangle .
\]
The two rows for G are the triplet endpoints. Direct elimination gives
\[
\begin{array}{c|ccc}
 i&r_i&u_i^t S_i(0)^{-2}u_i&c_i(0)\\\hline
 G&6/5&26/25&2/15\\
 W\ {\rm mixed}&454/637&142700/405769&1/91\\
 W\ {\rm pair}&17/27&73/243&49/7344
\end{array}
\]
For instance on mixed W, \(\det(S_0+zI)=z^6+20z^5+160z^4+652z^3+1416z^2+1535z+637\), and the cross cofactor is \(2z+7\). The W response on an eigenline of phase \(\lambda\) is \(r_W-c_W(0)|1-\lambda|^2\). The losses are **0, \(2c_W(0)\), \(4c_W(0)\)** for \(1,\pm i,-1\), respectively. A single wrong-projector coefficient, as in the trit case, would give an incorrect spectrum.

With energy units restored, the exact Schur term \(-P{\cal V}{\cal H}_0^{-1}{\cal V}P\) with reduced inverse and source perturbation \({\cal V}\) is
\[
 \boxed{\displaystyle
 {\cal H}^{[2]}_{\rm eff}=\frac{t^2}{J}\left[
     -n(6/5+r_W)I+\frac4{15}\sum_v(1-G_v)
     +c_W(0)\sum_p(2-W_p-W_p^\dagger)\right].}                     \tag{7}
\]
The two insertions count \(t\) only. Making the resonant exchanges weak as well would instead count six elementary moves on a shortest mixed loop and seven on a pair loop. All J lines stay in the starting Hamiltonian.

[Literal graph generation](scripts/p26_cell.py) · [independent group-algebra inverse](results/phys16/independent.log). The independent calculation uses four formal clock exponents modulo four. It verifies the occupied inverse times its source by multiplication and then contracts with the bare source. It covers the \(8\cdot4^4=2048\) joint clock and sign inputs per geometry and the sixteen electric inputs without any fitted coefficients.

<a id="curvature"></a>

## 3. A pair of flux defects sets the exact coefficient gap

Conjugation by \(G_v\) sends \(W_p\) to \(W_p^\dagger\) at corner 1, and to \(W_p\) at the other three corners. It preserves every \(B_p\). At fixed signs only consecutive squares in a column can have a nontrivial commutator. With q above p the exponent in \(W_p W_q=i^\nu W_q W_p\) is
\[
 \nu=abd-c\bmod 4,\qquad i^\nu=B_p .                                \tag{8}
\]
For example \(X_3^{-ab}\) crosses \(Z_3^d\) and \(Z_2^{-c}\) crosses \(X_2\). Across a vertical side the two phases cancel, and diagonally touching squares use the same axis. The binary flux is therefore a **central commutator**. This is special to the order-four clock.

Set \(A_p=C_p^{\rm re}\) just in this paragraph. We have
\[
 A_p^2=(1+W_p^2)/2,\qquad
 (1-W_p)^\dagger(1-W_p)=2(1-A_p).
\]
All \(W_p^2\) commute with the words and electric changes. Each \(A_p\) is a contraction, vanishing on the minus square sector and an involution on the plus sector. A wrong flux gives \(\{A_p,A_q\}=0\). Since \((A_p+A_q)^2\le2I\), two such checks lose at least \(4-2\sqrt2\) in the sum of squared differences. With two consecutive wrong fluxes, write \(A,B,C\) for the three real parts in order. The middle anticommutes with both ends, so
\[
 (A+B+C)^2=(A+C)^2+B^2\le5I,\qquad
 \sum_{j=1}^3(1-W_j)^\dagger(1-W_j)\ge \delta I,
 \quad \delta=6-2\sqrt5 .                                          \tag{9}
\]
Every nonflat sign word has at least two wrong fluxes since their product is 1. Either take two disjoint pairs, with \(2(4-2\sqrt2)>\delta\), or a triple. Additional failed checks are nonnegative. The operator estimates hold on the entire fixed-flux sector by summing over sign words. In a flat sector the real parts and the \(G_v\)'s commute, with a cost at least \(2c_W(0)\) for a wrong clock and \(8/15\) for a wrong electric charge in units of (7). This proves a lower bound \(\delta c_W(0)\) above the joint kernel.

**Saturation.** Use the canonical clock basis of §1 and Fourier rotate odd sites by \(X\mapsto Z,\ Z\mapsto X^{-1}\), preserving L. Odd and even refer to coordinate sum, and a square takes the parity of its southwest site. Odd squares now translate clock labels and even ones are diagonal. Put a single negative sign on the common horizontal edge of an even and the next odd square above it. Denote this odd square by m. The incompatible pairs share m. Starting with all clocks zero, average the translations of all odd squares except m, and average \(W_m^2\) as well. The resulting normalized vector \(v\) exists because these are permutations and every term has positive weight. It passes all even checks by (8). The vector \(w=W_m v\) is orthogonal to v, has eigenvalue \(-1\) on the two adjacent even checks, and passes all other checks away from m. On \((v,w)\) the endpoints are both \(\sigma_z\), and the middle real part is \(\sigma_x\). Thus
\[
 (2+\sqrt5)v+w
\]
attains (9). Project onto all electric invariants. This preserves the energy and fluxes, and cannot annihilate the vector since every \(G_v\) permutes basis words in these coordinates. This proves the exact coefficient gap asserted in (1)–(2) once the kernel is identified. It also gives a physical trial vector in §5. [Seams and two-dimensional identities](results/phys16/lattice.log). The shared-defect test was motivated by [A428](../A/FLAGSHIP_PHYS13.md#exact-gap-of-the-fourth-order-hamiltonian), where the ternary loss involves different projections.

<a id="scalar"></a>

## 4. Comparison on the whole Hilbert space

Use energies in units J. The following gives the needed version of the [B378 interval and amplitude argument](FLAGSHIP_PHYS12.md#gas). Two changes matter. The occupied matrix (6) itself depends on x, and a sharp vacancy estimate is needed for **three** overlapping neighborhoods.

### Local frame and illegal words

On the subspace satisfying the rules, sort each \(\pm\) pair of marker levels by its bare sign so the allowed label occupies a standard slot. Use the frame of §2 on the sorted words and the analogous triplet frame. In a simultaneous configuration, nonexcluded operations use commuting data algebras. At two diagonally touching squares the common clock has the same axis. A vertex outside a square cannot flip a sign used there, although it may flip the other bit of the same quartet. Different vertex operations commute. All other potential conflicts are excluded.

These are local unitary coordinate changes. Extend the sort to the other labels by a permutation, extend the data controls by identity on unused slots, and use the identity if a neighboring center is occupied. Each gate is the identity on the vacant local word and preserves center occupation. On an allowed move the gates of neighbors act trivially at both ends, and the other gates commute through the move. A bounded coloring of the finite supports implements the frame with bounded depth. This explains why a local calculation of transport suffices even when many excitations are present.

The legal space in these coordinates is all data times independent sets of occupied centers, each carrying the corresponding internal basis. Hopping matrix elements are negative magnitudes times unitaries, with \(W_p\) on the single transfer of each square and \(G_v\) on one source at a vertex. Replace these unitaries by the identity to define the scalar Hamiltonian \(\mathcal K\). Its occupied matrices are \(S_i\) of §2 at the actual x, its vacuum couplings are \(-x u_i\), and the empty diagonal is zero. It has a unique positive normalized ground vector \(\phi\) for \(x>0\) by connectivity through the empty configuration. Write its ground energy \(E_*\). Taking the norm of the data amplitude at each configuration gives a lower bound \(E_*\) on the legal operator, by Cauchy–Schwarz. Equality holds on \(\phi\) times the common data invariant space.

The illegal sectors require a separate check. Violating inter-center pairs freeze both centers. Any local violation also persists, since moves touching its endpoints are excluded, including electric moves that could repair the sign. Such a center stays occupied. Its external neighbors cannot start a new excitation. With fixed read signs the lower bound at an internally illegal square is the minimum, over illegal words \(w\), of
\[
 3(n_A+n_B)+n_C-\#\{\text{strong moves from }w\}
             -\tfrac15\#\{\text{weak moves from }w\}.
\]
The block row inequality uses only norm one for the clock factors. A nonnegative density shift can be discarded here. For the eight sign triples, [direct](results/phys16/cell.log) and [independent](results/phys16/independent.log) enumeration gives

| Array | Tested words | Minimum |
|---|---:|---:|
| B449 | \(8(64-9)=440\) | 1 |
| B450 | \(8(48-7)=328\) | \(4/5\) |
| B451–452 | \(8(48-15)=264\) | \(4/5\) |

For example the last case with \(A=0\) and C occupied can still have a B source. Counting the C cost alone would overstate the lower bound. Charge the indicated cost, remove the violated centers and any neighbors held empty, and relax any remaining restrictions on the data. The scalar comparison on the remaining graph is a compression of \(\mathcal K\) with the removed centers vacant. Inter-center conflicts already cost at least 1 per frozen center. Hence the whole forbidden complement is at least \(E_*+4/5\).

### Uniform scalar gap

For both square blocks and the triplet, \(S_i>I/2\). For (6) check \(x=1/5,\ v_0=0\). The smallest elimination pivot after subtracting \(I/2\) is \(9689/6490\) for the indicated row order. The six- and eight-row matrices give the same minimum, and the triplet gives \(17/10\). In the nonpositive off-diagonal basis replacing a vector by its absolute values only decreases the form. Reducing x and increasing \(v_0\) therefore preserve the bound. For shifts \(z\ge-1/10\) the resolvents \((S_i+zI)^{-1}\) are entrywise nonnegative by integration of the positive semigroup. Reducing x or increasing \(v_0\) reduces their entries by the resolvent identity. This also bounds entrywise products of resolvents and their positive integer powers. The estimates for the smaller B450 matrix follow directly or by compression to its six rows. [Rational bounds](results/phys16/bounds.log).

For completeness, diagonalize just the scalar occupied blocks in the proof, rephase source overlaps to be positive, and first keep modes with nonzero overlap. A dark mode would freeze its center, delete its neighbors and cost at least \(1/2\) by compression as above. In the active space the vacuum-to-vacuum imaginary-time expansion gives nonoverlapping intervals of occupation at equal or adjacent centers. An interval starting at s of length \(l>0\) has weight \(k_i(l)\,ds\,dl\), where
\[
 k_i(l)=x^2 u_i^t e^{-l S_i} u_i .
\]
This follows by expanding the source terms alone. One may keep the occupied eigenmode as a label. The unordered integral has the usual factorial from forgetting the interval order.

Take two independent copies of this measure. Join distinct intervals that overlap in time and conflict at their centers. All edges are between copies. Exchanging copies on any component preserves the weight. In a covariance of diagonal observables at two cuts, write the covariance as half the product expectation of copy differences. Exchanging all components meeting the first cut cancels the contribution unless some component touches both cuts. A connection across time \(T_0\) contains a simple path of distinct intervals whose total length is at least \(T_0\). The factorial density of a prescribed list is bounded by the product of its weights, since inserting the list only restricts the remaining measure. The initial copy has two choices, then copies alternate. The initial start has range at most \(l\), and a following interval of length y has start range at most \(l+y\).

Let \(m=1/10\), denote the closed neighborhood by \({\cal N}[i]\), and put
\[
 b_j(i)= x^2\sum_{k\in{\cal N}[i]}j!\,u_k^t(S_k-mI)^{-1-j}u_k
 \quad(j=0,1,2).
\]
Tilt the weights by \(e^{ml}\) and extract \(e^{-mT_0}\). Integrating one continuation against \(1+y\) gives \(b_1+b_2+l(b_0+b_1)\). At \(x=1/5\) and zero shift V, the following are strict upper bounds in millionths. Counts give the numbers of W and G centers in the closed neighborhood.

| Case | Counts | \(b_1+b_2\) | \(b_0+b_1\) |
|---|---|---:|---:|
| B451 | 5,4 | 857870 | 648940 |
| B451 | 4,5 | 976938 | 705734 |
| B449 | 5,4 | 838791 | 617626 |
| B449 | 4,5 | 961675 | 680683 |

The \(4,1\) variant is smaller. Thus the continuation contracts against \(1+l\) by at most \(49/50\), and the sum of paths is finite with a prefactor depending on volume but uniform in the end caps. Send the caps to infinity at fixed volume. In the rephased active basis the ground amplitudes are strictly positive. Divide a real first excited vector entrywise by those amplitudes. The resulting diagonal observable has connected autocorrelation with exponent exactly the first excitation energy difference. The path bound proves a **scalar gap at least \(1/10\)**. Dark modes cost more. At \(x=0\) use the occupied-block bound directly.

### Vacancy estimates at fixed exterior

Return to the nonpositive hopping basis. Write \(v_i=xu_i\) and
\[
 \lambda_i=\sum_{j\in{\cal N}[i]}v_j^t S_j^{-1}v_j,\qquad
 \rho_i=v_i^t S_i^{-2}v_i .
\]
With all neighbors of i vacant, let \(\phi_0\) be the amplitude with i empty, and \(\Phi\) the column of its occupied amplitudes for the **same** exterior. Pointwise,
\[
  (S_i+\lambda_i I)^{-1}v_i\,\phi_0
       \ \le\ \Phi\ \le\ S_i^{-1}v_i\,\phi_0 .                       \tag{10}
\]
Indeed, write B for the scalar problem outside the closed neighborhood, minus \(E_*\). It is positive semidefinite by compression. With tensor identities implicit the equations are
\[
 (S_i+B)\Phi=v_i\phi_0,\qquad
 B\phi_0=v_i^t\Phi+\text{allowed neighboring source gains}.
\]
The latter side is nonnegative. The first inverse preserves positivity. Acting with the first operator on \(S_i^{-1}v_i\phi_0\) proves the upper bound. Use it also for each allowed neighbor to give \(B\phi_0\le\lambda_i\phi_0\), which proves the lower bound by the same comparison.

For a set D of centers, sum the upper estimate in squares one occupied site at a time, holding all exterior labels fixed. With probability measured by \(\phi^2\),
\[
 {\mathbb P}(D\text{ empty})\ \ge\
 \left(\sum_{I\subset D\,\text{independent}}\prod_{j\in I}\rho_j\right)^{-1}.
                                                                    \tag{11}
\]
This argument compares every occupied choice to the **same** vacant D exterior. There is no assumption of independent probabilities.

At the drive ceiling one has \(\rho_G\le26/625,\ \rho_W<3/200\) for mixed and \(<1/80\) for pair. Take the union of closed neighborhoods of one, two or three consecutive squares in a column. With k squares it contains \(3k+2\) W positions and \(2k+2\) G positions. Drop any G–G exclusions. For each independent W subset I sum \(\rho_W^{|I|}(1+\rho_G)^{g(I)}\), where \(g(I)\) counts unblocked G positions. There are at most \(2^{11}\) masks. For three squares (11) is bounded below by
\[
 \frac{48828125000000000000000000000}{78250842143329295699869244427}
       >\frac{31}{50}\quad\text{(mixed)},\qquad
 \frac{6250000000000000000000000000000}{9780382299666583060929631989781}
       >\frac{127}{200}\quad\text{(pair)}.                           \tag{12}
\]
The smaller sets give at least these bounds. A vertex neighborhood has the same lower estimates already from \((1+\rho_W)^{-4}(1+\rho_G)^{-5}\). [Counting W first](results/phys16/vacancy.log) · [counting G first](results/phys16/independent.log).

<a id="gap"></a>

## 5. Microscopic gap at finite drive

On the legal space write a normalized state as \(\phi(y) f(y)\) with vector-valued f and configuration y. With \(-h_{yz}U_{yz}\) the hopping block, \(h_{yz}>0\), the scalar ground equation gives
\[
 {\cal E}=\langle{\cal H}/J\rangle-E_*=
 \sum_{\{y,z\}}h_{yz}\phi(y)\phi(z)
           \|f(y)-U_{yz}f(z)\|^2
 \ \ge\ \tfrac1{10}\operatorname{Var}_{\phi^2}\|f\|.                  \tag{13}
\]
Count each edge just once. The last inequality applies the reverse triangle inequality and the scalar gap.

### A local inequality valid with double occupation

Choose i and fix y with \({\cal N}[i]\) vacant. Keep just the local links in (5) and the two sources at that exterior, or the triplet links and its two sources. In particular **drop the links to and within the eight extra rows** of (6) in the nonnegative sum (13). Retain their effects in the bounds on \(\phi\). The occupied-to-empty amplitude ratios on the retained words are bounded below by
\[
 q=(S_{\rm core}+\lambda_i I)^{-1}x u_{\rm core},
 \qquad S_{\rm core}=S_0\ \text{or}\ S_G .
\]
This follows from (10) since the off-block entries of (6) are nonpositive. Moving them to the right side of the core equations adds nonnegative entries. Splitting the empty endpoint in two, rotate the B side of the retained graph so that the endpoint values are \(f(y)\) and \(U_i f(y)\), \(U_i=W_p^{\pm1}\) or \(G_v\). All internal rotations are now removed. This reduction would need more care if there were an alternative route through the discarded words with a competing sign. The one-link frame of §2 ensures they are scalar on the invariant space.

Replace every ratio by its lower bound q. The internal weights after dividing by \(\phi(y)^2\) are \(-S_{jk}q_j q_k\) and the source weights are \(xq_\ell,xq_j\) at their respective ports. The internal Dirichlet matrix is
\(\operatorname{diag}(q)(S_{\rm core}+\lambda_i I)\operatorname{diag}(q)\) by the q equation. Minimizing over the internal vectors is a Schur complement. The two-terminal matrix has zero row sums and off-diagonal entry \(-x^2 c_i(\lambda_i)\). The retained energy therefore bounds from below
\[
 \phi(y)^2 x^2 c_i(\lambda_i)\,\|(1-U_i)f(y)\|^2 .                 \tag{14}
\]
Different centers and different fixed exteriors use disjoint links. The proof uses no uniform probability of a particular configuration.

In the mixed case \(c_W(z)\) is the ratio in §2. For the other two responses one finds
\[
 c_G(z)=\frac{2}{(z+1)(z+3)(z+5)},\qquad
 c_W^{\rm pair}(z)=
 \frac{(2z+7)^2}{(z+3)(z+4)(z^3+10z^2+28z+18)(z^3+11z^2+36z+34)} .
\]
Use the maximal shifts from (10), with the actual fourteen-row matrix when present. The formulas give
\[
\begin{array}{c|cc|c}
 &\lambda_W\ \text{at most}&\lambda_G\ \text{at most}&
    \min_i c_i(\lambda_i)\ \text{strictly above}\\\hline
 {\rm mixed}&72603229199650681/216409315866614875&9/25&1/175\\
 {\rm pair}&1073/3375&9/25&1/320
\end{array}                                                       \tag{15}
\]
The long fraction is \(x^2(5u_W^t S_W^{-1}u_W+4\cdot6/5)\) at \(x=1/5,v_0=0\) in (6). [Nine independent network eliminations](results/phys16/independent.log) include both extremal shifts.

### From a local loss to a spectral gap

Let \(\epsilon=1/200\) for mixed and \(1/360\) for pair. Suppose \({\cal E}\le \epsilon x^2\). Then \(g(y)=\|f(y)\|\) has variance \(s^2\le 10\epsilon x^2\le1/500\). For each vacancy event D above with probability p,
\[
 \|\mathbf1_D g\|_2\ge\frac{\mathbb E[\mathbf1_D g]}{\sqrt p}
 \ge\sqrt{p(1-s^2)}-\sqrt{(1-p)s^2}.
\]
The second step is Cauchy–Schwarz on the centered indicator. With (12) this yields squared mass \(>574/1000\) for mixed and \(>589/1000\) for pair. For example the two terms in the mixed estimate are \(>786/1000\) and \(<28/1000\).

Work in fixed binary flux, which all the transformed links preserve. With two consecutive defects apply (14) at all three centers for the **same** jointly vacant exteriors. Equation (9) then bounds the total squared difference at each y. With disjoint pairs apply the two-square estimate at their separate vacancy events. Even overlapping neighborhoods share no counted links if the selected centers are distinct. In either case
\[
 {\cal E} > x^2
 \begin{cases}
 (574/1000)(1527/1000)/175 & \text{mixed},\\
 (589/1000)(1527/1000)/320 & \text{pair},
 \end{cases}
 \quad > \epsilon x^2                                             \tag{16}
\]
since \(\delta>1527/1000\). This contradicts the hypothesis.

At flat flux decompose by the real parts of the words, which commute with all remaining links there. One wrong value gives a squared mismatch of at least 2, stronger than (9). On their common good subspace decompose by \(G_v\). One wrong charge costs a squared mismatch of 4. Thus only the data kernel can have energy so low. On it the transformed operator is exactly the scalar gas times the identity, with a unique scalar ground vector and gap at least \(1/10\). Together with the forbidden-sector estimate this proves the lower bound and exact ground degeneracy, using the data kernel counted in §6. In particular \(E_1=J E_*\) exactly, where \(E_*\) is given by the scalar comparison with (5) or (6). One also has
\[
  -n x^2\big(6/5+u_W^t S_W^{-1}u_W\big)\ \le E_*
 \ \le -\frac{n}{2}\frac{(6/5)x^2}{1+(26/25)x^2}.
\]
The lower enclosure completes a square for each center at fixed exterior. The upper uses independent even vertices with vacuum amplitude one and occupied amplitudes \(x S_G^{-1}u_G\) before normalization.

### Upper bound

Use as constant f the normalized electric-invariant vector attaining (9). Its flux sectors are orthogonal to the ground space. Only the transfer links of (13) contribute. Each such link joins A row 2 and B row 2 at the same exterior, with weight one before the two scalar amplitudes. By (10) each product is at most \(x^2\phi_0^2\) times the corresponding product of entries of \(S_W^{-1}u_W\). For each center the exterior sum of \(\phi_0^2\) is at most one. Thus
\[
 \frac{\Delta}{J}\le x^2\delta\, (S_W^{-1}u_W)_{A2}(S_W^{-1}u_W)_{B2}.
\]
The product is \(49/2916\) for B449 and \(11252/405769\) for B450. For B451–452 it is at most \(343018896589681726623911578125/11989245950427209903652503442244\) by the same monotonicity. Using \(\delta<153/100\) gives the upper halves of (1)–(2). In particular both bounds are quadratic uniformly in volume. The exact coefficient gap in §3 is also the limit of \(\Delta J/t^2\) at each fixed compatible volume by finite-dimensional perturbation theory.

<a id="category"></a>

## 6. Why the untwisted dihedral double occurs

Define a positive data Hamiltonian
\[
 {\cal D}=\sum_p(2-W_p-W_p^\dagger)+\sum_v 2(1-G_v).
\]
Its gap above the simultaneous kernel is \(\delta\) by §3. There is no explicit \(1-B_p\) term. First impose flat binary flux, forced by (8). The following local conversion carries all noncontractible sectors. It adapts [D222](../D/FLAGSHIP_PHYS6.md) and [B378](FLAGSHIP_PHYS12.md#category), keeping the [reference-spoke correction](../REF17/final_message.md).

1. **Rotated graph.** Use the clock basis and odd-site Fourier transform from §3. The odd squares become vertices, even squares faces, and each T site an edge. Ignoring signs, odd squares have X powers \((-,+,+,-)\), even squares have Z powers \((+,+,-,-)\). Orient each edge outward at the odd square with a positive X power. Each edge has exactly one such endpoint. On an even face the first two edges are traversed forward and the last two backward, starting at the odd square to its left. The actual powers have extra factors \((a,1,c,ab)\).

2. **Resolve signs locally.** Every old binary edge belongs to one odd square. At each odd square o introduce an ancilla bit in \(|+\rangle\) and turn the four perimeter signs plus that bit into four spokes \(\ell_j\) and the pinned product \(abcd\). For reference spoke \(\ell_0=\eta\) supplied by the ancilla, put
   \[
      (\ell_0,\ell_1,\ell_2,\ell_3)=\eta(1,a,ac,acd).
   \]
   The map is reversible on all words. With positive product, consecutive spoke products give the original signs and the frame tuple is \(\ell_1(\ell_0,\ell_1,\ell_2,\ell_3)\). The added uniform bit means invariance under simultaneous reversal of all four spokes at o.

3. **Regular edge and spare sign.** For clock label u and initial and terminal spokes \(l,h\), make the permutation
   \[
       (u,l,h)\longmapsto (g=(lu,lh),\,l),\qquad
       (j,s)(k,b)=(j+sk,sb),\quad j,k\in\mathbb Z/4,\ s,b=\pm1.      \tag{17}
   \]
   A change \(G_v\) negates u and the two spokes at this T site. If the site is a reference corner, its literal lift also reverses all spokes at that odd square. Multiply by the already imposed simultaneous reversal there to obtain the stated representative. This leaves g invariant and flips just the spare sign. Its invariant condition pins the spare to \(|+\rangle\).

4. **Vertex invariants.** On these pins a simultaneous spoke reversal at o acts on outgoing regular letters by left multiplication with \(s=(0,-1)\), on incoming ones by right multiplication with \(s^{-1}\). It may flip outgoing spare signs, which are invariant. The odd word shifts outgoing u by l and incoming u by \(-h\), up to a common reversal of the generator. Indeed its four powers are the incidence signs times the four spokes times \(\ell_1\). In (17) this is the vertex action of \(r_0=(1,+1)\) or its inverse. The condition \(W_o=1\) is invariance under this cyclic generator for every choice of the spokes. Together the two vertex invariances give the ordinary group average. The relations are \(r_0^4=s^2=1,\ sr_0s=r_0^{-1}\).

5. **Face law.** The sign of the oriented product is \(abcd\). A forward letter contributes its initial spoke times u, a backward letter minus its terminal spoke times u, each multiplied by the preceding sign product. The turning factors are \(a,c,d,b\). For initial spoke \(l_0\) the translation is
   \[
      l_0(u_0+a u_1-ac u_2-acd u_3)
       =l_0 a(a u_0+u_1-c u_2-ab u_3)
         \quad\text{when }abcd=1 .
   \]
   The even word's unit eigenspace imposes precisely zero translation. Both steps reverse, so every ordinary flat gauge-invariant state with the pins gives a data ground state.

The transformation uses a bounded number of layers. It includes no extension phase, gauge-fixing path or division by two in \(\mathbb Z/4\). It identifies the **whole padded kernel** with that of [Kitaev's ordinary quantum double](../NOV/refs/quant-ph_9707021.txt). The eight-state edge here is only a regrouping for the proof. [Exact checks](results/phys16/lattice.log) include 32 binary spoke words, 16 edge coordinates and all \(2^8\,4^4=65536\) oriented face assignments, giving 8192 per holonomy.

### Torus count and braided data

The rotated lattice remains a cellulation of a torus, with the inherited periodic identifications. The 40 ordered commuting pairs give 22 orbits under simultaneous conjugation. By the two binary periods the counts are \(10,4,4,4\). Thus the data kernel is nonempty with the claimed dimension. A simple object has a class and a centralizer irrep. Its dimension is class size times irrep dimension.

| Representative | Class size | Centralizer | Dimensions in the sector |
|---|---:|---|---|
| 1 | 1 | \(D_4\) | 1,1,1,1,2 |
| \(r_0^2\) | 1 | \(D_4\) | 1,1,1,1,2 |
| \(r_0\) | 2 | \(C_4\) | 2,2,2,2 |
| s | 2 | \(C_2\times C_2\) | 2,2,2,2 |
| \(r_0s\) | 2 | \(C_2\times C_2\) | 2,2,2,2 |

The count alone would leave the quaternion double possible. [The frozen-centre check](scripts/p26_centre.py) reconstructs the affine permutations (17), matches all products and the trivial associator in the [pointed parent](../C/results/r3/d4_parent.json), and uses the existing [induction](../C/results/r3/d4_induction.json) and [coordinate](../C/results/r3/d4_nfr.json) files. The [receipt](results/phys16/centre_receipt.json) binds 21,400 F and 736 R blocks, with 22 simple objects of squared dimensions summing to the full 64. Positive twists reconstructed from self-braiding have multiplicities \((14,1,6,1)\) for \(1,i,-1,-i\), with balancing checked for all channels. For \(Q_8\) all three noncentral centralizers would be cyclic of order four, contributing three \(+i\) spins. This is a consistency check of the supplied category data. The microscopic identification rests on the local map and phase path.

### Gapped path from the physical ground band

At fixed \(x>0\), conjugate (4) to the sorted, transported frame using a bounded-depth interpolation by local Hermitian logarithms. Add \(J{\cal D}\) from zero to full strength there. It is positive and annihilates the exact ground subspace, so the gap cannot shrink. Next decrease x to zero with this penalty present. On the legal space the common data kernel is invariant under each link and the gas there has gap at least \(1/10\). Its orthogonal complement costs at least \(\delta\) above \(E_*\) by the penalty and scalar lower bound. The legal space is a product with unrestricted data, so the penalty preserves its complement as well. Forbidden sectors retain the earlier \(4/5\) bound above \(E_*\).

At zero source the transformed starting Hamiltonian without the penalty and ordinary marker pins have the same entire empty kernel, and both are uniformly gapped. Interpolate by a convex combination with the data penalty kept. Add product ancillas, implement (17) and the preceding local changes, and interpolate the transformed positive data terms and pins to the ordinary double projectors plus the final pins. Each positive endpoint has the identical kernel and bounds the complementary projection below by its gap. The convex combination has at least the lesser gap.

This is an explicit path in the local gapped phase sense. For the spectral-flow formulation of [Bachmann, Michalakis, Nachtergaele and Sims](results/papers/1102.0842.txt) the lattices have bounded local dimension, bounded degree and polynomial volume growth, the interactions and their piecewise derivatives have uniform finite range and bounded local norms at fixed couplings, and the separated band has fixed rank and zero width on all compatible tori. One may use a cofinal sequence compatible with a fixed finite coloring. Product-state padding changes no bulk sector. The added checks are used only for phase equivalence. No stability radius for arbitrary hardware errors is inferred.

<a id="scope"></a>

## 7. Scope, comparators and reproduction

The [Round 26 screen](NOVELTY.md#round-26) began with Brennen–Aguado–Cirac, non-Abelian Rydberg simulations, Iqbal et al., Lo et al., Bulmash–Barkeshli and Lu–Wang–Vishwanath. The dihedral double, the gauging idea, noncommutation up to flux, the bare existence of blockade doubles and the use of auxiliary hopping all have prior art. B449 is a direct even-clock modification of B378. The more interesting candidate is **B451**, where the fixed clock exchange moves onto a source. This frees one level of C and dispenses with two marker-pair restrictions of B449. The fourteen-word comparison proves an interval with no A–B exclusion at all. The [finite example](results/phys16/probe.log) also checks the resolvent order at \(V=2J\). With all the ideal selectors retained the model is an equilibrium proposal on six physical sites.

The weakest step toward a device is the simultaneous selection of dressed pairs and coherent branch phases. A specific next question is how to make just the strong C transition vanish in the empty A sector without disabling it on the A,C pair. B446 excludes the direct deletion with the intended vacuum. It leaves alternative encodings open. The proof says nothing about a bare van der Waals realization with all tails, a tolerable density of blockade errors, odd periods or a nonintegral phase.

From the B workspace run `sh scripts/p26.sh`. This is serial and offline. It reads the frozen package through `../theory.env` and uses its Python with bytecode disabled. The [independent checker](scripts/p26_independent.py) imports no model script. Its letter substitutions, formal operator inverse, occupation inequalities, electrical network minimization and vacancy counts are separate from [the direct calculation](scripts/p26_cell.py) and [symbolic bounds](scripts/p26_bounds.py). [The lattice test](scripts/p26_lattice.py) and [the centre verifier](scripts/p26_centre.py) check the two distinct parts of the category identification. The replay also rebuilds the [vector diagram](results/phys16/exchange.svg) and checks the links and earlier hashes. Each child runs under `/usr/bin/time -l`. The sandbox denies its final clock-rate query, so the wrapper also records the interpreter's own status and peak RSS using `getrusage`. No numerical diagonalization is used.
