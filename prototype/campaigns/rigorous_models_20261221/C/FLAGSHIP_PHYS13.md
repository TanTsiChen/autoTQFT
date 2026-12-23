# A resonant pair collision gives the ordinary S₃ double

**Thread C · Round 23 · C354–371**  
[Card tests](CARDS.md#round-23) · [Prior art](NOVELTY_PHYS.md#round-23--fourth-order-small-cell-magnets) · [Cell](results/r23/cell.json) · [Independent derivation](scripts/r23_independent.py) · [Replay](scripts/r23_replay.sh)

**Main result, C366.** Put a trit, a sign quartet and a singlet plus triplet on each vertex of a square lattice. Put three atoms at each square center. Each of four trit exchanges can create one excitation. A pair of excitations can change both internal states together at a Förster resonance. **Only that collision retains the four trit phases on a closed path.** Both the electric and magnetic selection energies start at fourth order in the same exchange \(t\). The microscopic model uses six atoms of dimensions \(3,4,4,4,4,3\), three strengths \(2J,J,t\), addressed compass and exchange bonds, ideal level-selective blockade, and zero rings.

On even \(L_x,L_y\ge6\) tori, writing \(N=L_xL_y\) and ordering eigenvalues from 1 on the full tensor product, the following bounds hold for \(J>0\).
\[
 \boxed{\quad 0<t\le J/5,\qquad E_1=E_8,\qquad
 \frac{t^4}{160J^3}< E_9-E_8 < \frac{21t^4}{40J^3} .\quad}                 \tag{1}
\]
At \(t=J/5\) the lower bound is **\(J/100000\)**. The phase is the untwisted double \(\mathcal Z(\mathrm{Vec}_{S_3})\), **R1 at \(K=4\), integral L1**. The exact ground space in local coordinates has a common scalar factor with an interacting spectrum. The gap uses inequalities at finite exchange. No uniform small-remainder assumption is needed.

| Card | Change from C366 | Range | Lower bound on \(E_9-E_8\) |
|---|---|---|---|
| C367 | Omit vertex–vertex exclusions | \(0<t\le J/5\) | Same as (1) |
| C368 | Let the pair conversion have strength \(\kappa J\) on either graph | \(1/2\le\kappa\le1,\ 0<t\le J/5\) | \(\kappa t^4/(200J^3)\). The upper bound in (1) gains the same factor \(\kappa\) |
| C370 | Replace the two-bit selector by coherent exchange on the fourth level of the third center atom. Use detuning \(3J\) | \(0<t\le J/4\) | \(t^4/(4000J^3)\), hence \(J/1024000\) at the ceiling |

**Physical qualification.** I use the question's convention admitting ideal bare occupation blockade and addressed pair exchange, as in [B378–379](../B/FLAGSHIP_PHYS12.md) and [NOV 59](../NOV/REPORT.md#59--b372-b374-b376-and-b378379-resonant-rydberg-pairs-without-a-binary-flux-drive). A projected transition has many passive neighbors. If support two is required *after expanding blockade projectors*, neither model qualifies. All strengths count terms of the ideal spin Hamiltonian. The gap is not established for finite van der Waals tails. In fact one straightforward finite density replacement splits a trit already at second order, [C369 below](#relax). No claim of a passive SU(N) Mott magnet, an experimental implementation, an R0 spectrum or L2.

![The two strong bonds between three center atoms and the two-excitation paths which carry the four-arm phase](results/r23/collision.png)

[Vector drawing](results/r23/collision.svg). The right panel shows just the paths retained in one lower bound. The level \(f\) can also be reached by a single excitation. All 18 allowed words enter the exact response.

## 1. Sites, axes and physical interactions

Label the corners \(0,1,2,3\) counterclockwise from southwest. At a vertex \(v\), \(T_v\) is a spin one with
\[
 Z|j\rangle=\omega^j|j\rangle,\quad X|j\rangle=|j+1\bmod3\rangle,\quad
 L|j\rangle=|-j\bmod3\rangle,\qquad \omega=e^{2\pi i/3}.
\]
Store the two positive-axis edge signs on one spin–orbital quartet \(S_v\) with Pauli axes \(Z^x,Z^y,F^x,F^y\), where the \(F\)'s flip signs. At a square let the bottom, left, right and top signs be \(a=Z_0^x,\ b=Z_0^y,\ c=Z_1^y,\ d=Z_3^x\) on the S atoms, and put \(r=ab\). Use the same symbols for eigenvalues. At a vertex put
\[
 N_v=F_v^xF_v^y,\qquad H_v=F_{v-\hat x}^x,\qquad K_v=F_{v-\hat y}^y,\qquad
 G_v=L_v N_v H_v K_v .
\]
Here \(N_v\) acts on **one** atom. Write \(F_v\) without a superscript for a separate atom with levels \(0,x,y,z\), a singlet and Cartesian triplet. The labels \(x,y,z\) of this atom are internal states.

| At each square | Physical levels | Role in a trit exchange |
|---|---|---|
| A | \(0,+,-,e\) | Two orientations at 0 and the fixed axis at 1 |
| B | \(0,+,-,f\) | Two orientations at 2 and a level that exchanges with C |
| C | \(0,+,-\) | Two orientations at 3 |

Write \(E^D_{uv}=|u\rangle_D\langle v|\), \(n_D=1-E^D_{00}\). Signs in a sum run over \(+1,-1\). The one-way terms before taking the adjoint are
\[
\begin{aligned}
 Y_v={}&t\big(E^F_{x0} L_v+E^F_{y0} N_v+
                        E^F_{zx} H_v+E^F_{zy} K_v\big),\\
 Y_p={}&t\left[E^A_{e0} X_1^{-1}+
       \sum_\sigma \left(E^A_{\sigma0} Z_0^\sigma+
                    E^B_{\sigma0} Z_2^{-\sigma}+
                    E^C_{\sigma0} X_3^\sigma\right)\right]\\
      &+J\sum_\sigma E^B_{0f}E^C_{\sigma0}
       +\kappa J\sum_{\sigma,\tau}E^A_{e\sigma} E^B_{f\tau}.
\end{aligned}                                                          \tag{2}
\]
The \(X,Z\) in the second row act on trits. The last two bonds conserve the number of excited atoms. In particular a lone excitation cannot use the last bond. With \(D=2\) for C366–368 and \(\kappa=1\) unless indicated,
\[
 \boxed{\displaystyle
 \mathcal H=DJ\left(\sum_v n_F+\sum_p(n_A+n_B+n_C)\right)
   -\sum_{i=v,p}\mathcal B(Y_i+Y_i^\dagger) .}                           \tag{3}
\]

**Bare blockade \(\mathcal B\).** Use these two rules on the physical tensor product.

1. Forbid the level pairs \(A=\sigma,\ a\ne\sigma\), \(B=\sigma,\ c\ne\sigma\), \(C=\sigma,\ r\ne\sigma\). The last test reads the equal or unequal level set on the **one** quartet \(S_0\). These are the only selections within a square and its sign atoms. There is no forbidden pair between A, B and C.
2. Distinct centers at distance \(\le6/5\) cannot both be excited, in units of the vertex spacing. A center is the atom F or the group A, B, C. Apply the rule to every pair of nonzero levels on atoms in the two different centers. This excludes adjacent squares, the four incident vertices of a square, and nearest-neighbor vertices. C367 drops the last exclusion. The centers at the next distance are at \(\sqrt2\). Small offsets of norm less than \(1/20\) per atom preserve this separation. This statement concerns the between-center distances. Separate state or species control is needed within a center.

In each matrix element of (2) require the neighbors of the acting center empty. Require every bare test involving an atom changed by the move to hold at **both** ends. Use the same rule for a two-atom move in either direction, with no test at an artificial halfway step. This specifies the extension to the forbidden sectors. In particular an occupied wrong orientation cannot be corrected by a sign flip while it is present. The terms that can change the relevant sign are at excluded incident vertices. No trit superposition is a blocker. In a sector with no violations this is the ordinary kinetic projection of the listed exchanges.

**Physical count and platform.** Use a multilayer \(^{87}\mathrm{Rb}\)/\(^{133}\mathrm{Cs}\) optical tweezer simulator with resolved Rydberg or dressed levels. Detunings produce the common excitation energy \(DJ\). The \(A,B\) pair changes internal levels together at a near-degeneracy of the two pair energies. The \(B,C\) bond exchanges one excitation. Resolved dipole transitions and optical or microwave dressing select the conversion and ordinary flip-flop channels. Their strengths may differ. State-dependent level shifts and blockade realize the three occupation selections and the exclusion disk in the ideal kinetic limit. [Paris-Mandoki et al.](references/r23_1605.00259.txt), [Nipper et al.](references/r23_1203.1851.txt) and [de Léséleuc et al.](references/r23_1705.03293.txt) discuss the relevant distinctions between conversion, hopping, and tuning resonance.

On a weak bond \(E\otimes U+\mathrm{h.c.}\) couples \(E+E^\dagger\) to the Hermitian cosine of U and \(i(E-E^\dagger)\) to its sine. In the clock basis these moments are \(1-3S_z^2/2,\sqrt3 S_z/2\). The other direction is their three-level Fourier rotation. Equivalently take \(X'=X,\ Z'=\omega^2 XZ\) on every trit, both purely off diagonal, with the same Weyl relation and inversion. Each orientation then uses three equal cyclic transitions with phases fixed by the representation. Pair Raman exchange including double-flip channels is one possible realization. On F the \(zx,zy\) contacts are perpendicular spin-one axes after rephasing \(z\). The \(0x,0y\) contacts excite the two linear polarizations. Coupling to inversion \(L\) uses the exchange of levels 1,2 and the fixed level 0, equivalently a field coupled to the odd-level population. \(N,H,K\) swap pairs of levels. These are two-site multipolar compass couplings, without a free irrational ratio. [Steinert et al.](../NOV/refs/2206.12385.txt) and [Liu et al.](../B/results/phys12/2407.17554.txt) motivate ingredients. Coherent amplitude matching, simultaneous addressability, kinetic zeros and negligible unwanted resonances remain assumptions.

Per translation C366 has four detunings, four weak trit bonds (seven orientation terms), four weak vertex bonds, one conversion (four terms) and one hop (two terms). Counting one direction before the adjoint gives 17 terms, or 42 if the trit and sign matrices are also resolved. The three selector bonds are additional. Between centers there are \(2\cdot9+4\cdot3+2=32\) blocking pairs, 30 in C367. A square exchange checks 16 external marker occupations in the full disk rule. Thus there is a real control cost even though the only elementary off-diagonal interactions are pairs. The proof requires no allotted order of operations, no initialized history, and no hierarchy of gadgets.

## 2. The four-arm mechanism

Work first in the sector satisfying the blockade. At fixed signs the actual square alphabet is the Cartesian product
\[
  (0,a,e)\ \times\ (0,c,f)\ \times\ (0,r).                              \tag{4}
\]
The symbols \(a,c,r\) denote levels of **different** atoms. Sort their physical labels by controlled permutations, mapping the allowed sign to a standard slot. In the resulting graph each internal state has the same diagonal energy for every sign assignment. Attach the following unitaries to the occupied labels, with identity on empty labels,
\[
 U_a=Z_0^a,\qquad U_e=X_1^{-1},\qquad U_c=Z_2^{-c},\qquad
 U_f=U_r=X_3^{r}.
\]
Use the product \(U(w)\) over the word, even if both f and r occur. The factors commute. In the coordinates defined by sending a vector in word w to \(U(w)\) times that vector in the physical basis, the four weak trit contacts and the strong hop become scalar. Precisely the conversion \(ac\to ef\) retains
\[
 U_e^\dagger U_f^\dagger U_a U_c
  = W_p=Z_0^a X_1 Z_2^{-c}X_3^{-ab},\qquad Q_p=(1+W_p+W_p^\dagger)/3.    \tag{5}
\]
This holds at either occupation of C. The \(18\) words have 27 weak edges, three hops and two conversions, as undirected edges. There are several independent ways to create and annihilate a given pair. Only the path through **two particles** has a nontrivial action after closing. In particular the excitation on B can occupy \(f\) without A. Omitting this possibility changes even the scalar at second order.

On F use \(I,L,N_v,H_vL\) for the four internal states. The link \(y\to z\) carries \(G_v\) and every other link is scalar. This is the linear-polarization version of the electric interference in [B374](../B/FLAGSHIP_PHYS12.md#returns). Both fields here are weak. The third triplet state is reached in two steps.

The coordinate changes are local. Extend the sorting to all labels and extend the unitary controls using the identity on unused slots. Condition each change on the neighboring centers being empty and apply it trivially on the vacant word. Center occupation is unchanged. All simultaneous changes either have disjoint data actions, commute on a common sign, or use the same trit axis at diagonally touching squares. Every vertex that could change a sign read at a square is excluded when the square is occupied. Flipping the other bit of a shared quartet is harmless. This also proves that the other changes commute through any allowed transition, including creation from the empty word. The gates can be scheduled in finitely many disjoint layers. In the legal sector we now have the **entire data tensor product** times the space of independent sets of centers with the internal states (4) or the occupied triplet. The forbidden complement will be bounded separately.

This uses C346's four exponents and the actual [Lu–Wang–Vishwanath word](references/2608.05294.txt) (S48) up to a power \(a\). The sign data and intermediate energies have changed. There is no five-ion charge detector selecting a fixed ray before the arm acts. No trit or sign state is lost at order two.

## 3. Exact fourth order on the smallest clusters

Use \(x=t/J\), and divide the Hamiltonian by \(J\). In the calculation \(J,\kappa J,DJ\) are fixed. At zero drive the space P has all F, A, B, C empty. The strong terms preserve the number of excitations. A gapped complement follows by the row bounds in §4, also in the forbidden sectors. The trit and sign words in P are free.

Count square height by the number of excited atoms, and F height by \(0,1,1,2\) on \(0,x,y,z\). Strong terms preserve height and every weak term changes total height by one. Odd orders vanish. Write the weak term as \(-xV\) and let R be the reduced inverse of the dimensionless unperturbed Hamiltonian. At order two the coefficient is \(-PVRVP\). At order four use
\[
 -PVRVRVRVP+\tfrac12\{PVR^2VP,PVRVP\}.
\]
This follows by solving for the complement of the eigenvector with its P component fixed and expanding the energy dependence of the inverse. Here both folded factors are scalar. The largest height needed is two. The following results are Taylor coefficients at fixed finite size. The size-uniform bound (1) will follow by another argument.

**Square, C363.** In the one-excitation order \(r,c,f,a,e\), the positive matrix \(M\) has diagonal 2 and a single bond \(-1\) between r and f. The source is \(u=(1,1,0,1,1)^t\). Thus
\[
 v=M^{-1}u=(2/3,1/2,1/3,1/2,1/2)^t,\quad
 \alpha_W=u^t v=13/6,\quad\beta_W=v^t v=47/36 .
\]
The one-square second order is \(-\alpha_W\). For a two-excitation word sum the entries of v reachable by one weak annihilation. In the following order the resulting vector is
\[
\begin{array}{c|ccc|cc|ccc}
 &ac0&ef0&e0r&af0&a0r&ec0&0cr&0fr\\ \hline
 b&1&1/3&7/6&1/3&7/6&1&7/6&1/3 .
\end{array}
\]
At \(W_p=w\) the two-particle matrix is
\[
 D_2(w)=
 \begin{pmatrix}4&-\kappa\bar w&0\\-\kappa w&4&-1\\0&-1&4\end{pmatrix}
 \oplus\begin{pmatrix}4&-1\\-1&4\end{pmatrix}\oplus 4I_3 .
\]
Only one square is diagonalized in its trit axes in this expression. The operator on every data word follows by substituting the unitary (5). The dimensionless fourth coefficient on this cluster is
\[
\begin{aligned}
 h_{W,4}(w)&=\alpha_W\beta_W-b^tD_2(w)^{-1}b\\
 &= u_4(\kappa)+\tau(\kappa)(2-w-\bar w),\\
 u_4(\kappa)&=\frac{6945-540\kappa-616\kappa^2}{432(15-\kappa^2)},\qquad
 \tau(\kappa)=\frac{5\kappa}{8(15-\kappa^2)} .                              \tag{6}
\end{aligned}
\]
For example at \(\kappa=1\) the first block has determinant 56. The directed coefficient is \((4/3+7/6)/56=5/112\) in the gain. The two contributions come from the amplitude on \(ef0\) and the one on \(e0r\). The constant at a good word is \(827/864\). Since \(2-W-W^\dagger=3(1-Q)\), the local bad cost is \(15/112\). The fourth-order coefficient differs from the \(-2-24\operatorname{Re}W\) of [C346](FLAGSHIP_PHYS12.md#8-where-the-support-bound-is-attained--c346), which used a broken staggered pattern with cost independent of the number of changed arms. Here the physical realization of the same operator uses two different resolvents.

**Charge, C364.** Each of the two first steps costs D. Both paths from 0 to z use real unit matrix elements, up to \(G_v\) on one of them. The second-order gain, norm and fourth-order coefficient are
\[
 \alpha_G=2/D,\quad \beta_G=2/D^2,\qquad
 h_{G,4}=4/D^3-(1+G_v)^2/D^3
        =2(1-G_v)/D^3.                                                   \tag{7}
\]
At \(D=2\) this is \(1/2\) for \(G_v=-1\). This charge uses three sign **ions** and one trit. There is no microscopic four-ion drive.

**Connected returns.** Two different centers can only be hit twice each. At unblocked centers the two one-excitation matrices add on the simultaneous excitation and all the links used there are scalar in the local frame. The isolated two-center Hamiltonian is a sum of independent Hamiltonians as far as the mixed coefficient is concerned. Equivalently, for positive one-excitation costs \(s,u\) the four irreducible histories contribute
\[
 -\frac{(1/s+1/u)^2}{s+u}=-(1/s^2u+1/su^2)
\]
per unit spectral weight. The fold cancels them. At a blocked pair only the fold survives. For types \(i,j\) it is \(\alpha_i\beta_j+\alpha_j\beta_i\). Per square translation the WW, WG and GG multiplicities are \(2,4,2\), giving \(611/108,43/18,1\) **per pair**. This accounts for the extensive scalar including a common vertex or shared edge. No histories can reach three centers at fourth order.

**Full coefficient.** For C366 including both vertex and square layers the exact result through order four is
\[
 \boxed{\displaystyle
 \mathcal H_{\rm eff}^{(\le4)}
 =-\frac{19Nt^2}{6J}I+
   \frac{t^4}{J^3}\left[\frac{20587 N}{864}I
     +\frac{15}{112}\sum_p(1-Q_p)
     +\frac14\sum_v(1-G_v)\right].}                                      \tag{8}
\]
C367 replaces 20587 by 18859. For C368 shift the per-cell constant by \(u_4(\kappa)-827/864\) and replace \(15/112\) by \(3\tau(\kappa)\). The perturbation is precisely the weak part of (2). If the two exchanges in the last line of (2) were also counted as weak, a shortest path with all four ternary powers would use **six** interactions. There is a single expansion with a uniformly gapped, resonantly coupled excited block.

**Physical degree.** In one square's \((Z_0,X_1,Z_2,X_3)\) eigenbasis let the powers be \(i,j,k,l\) modulo three. Use the six physical inputs \(i,j,k,l,(a,b),c\). Let \(S=(0,1,-1)\) and \(B=(2,-1,-1)\) on a trit. On all 648 assignments the indicator \(q=[ai+j-ck-ab l=0]\) obeys
\[
 \sum q\,B(i)S(j)S(k)B(l)c=144,\qquad
 \sum q\,S(i)S(j)S(k)S(l)bc=48 .
\]
Both products are centered on each of their indicated sites. The first is a genuine five-site component and the second a six-site component. This gives the degree required by [C348](FLAGSHIP_PHYS12.md#3-exact-cost-of-the-ternary-decision) and the full projector. In the local graph the sign tests select physical channels. They are part of the kinetic rule. No claim that four insertions with a sign-independent resolvent and no such controls have manufactured six-site dependence.

[Symbolic block calculation](results/r23/collision.txt) · [Physical substitutions and Bloch recursion](results/r23/independent.txt). The second reader keeps the cyclic exponents as formal variables, reconstructs both signs of every bare transition, and retains up to two simultaneous excitations for the two-center check.

## 4. A comparison on the full tensor product

Here and below energies through §6 are in units of J. The proof adapts the [B378 comparison](../B/FLAGSHIP_PHYS12.md#gas). In C366 the occupied block itself depends on x, and the nontrivial link is **inside** it. This makes the energy of a mismatched phase fourth order.

On the allowed graph replace every remaining \(W_p,G_v\) in the hopping terms by identity. Call the scalar operator \(\mathcal K\). For a center of type \(i=W,G\), write \(S_i\) for its real occupied matrix, \(-v_i\) for the column creating an occupation from empty. For W, use (4), diagonal \(D\) times the occupation count and off-diagonal entries \(-x\) on the four drive types, \(-1\) on the hop, \(-\kappa\) on the conversion. Delete the all-empty row and column to get \(S_W\). Before deletion minus the column on the other rows gives \(v_W\). For G the occupied order is \(x,y,z\), with diagonal D and links \(xz,yz\) of weight \(-x\). The column is \(v_G=x(1,1,0)^t\). Empty energy is zero. The only other rule is exclusion of simultaneous neighboring occupations.

The occupied row sums of \(S_W,S_G\) are at least \(2/5,8/5\) for (1). For example at height one a relay hop can subtract one, and at most three other drives can still add an excitation from that word. At higher heights the costs are at least four. All row bounds can also be checked from the [literal edges](results/r23/cell.json). For nontrivial unitary links use the same lower bound on each occupied block by the triangle inequality. At \(x=0\) all empty data states are at energy zero with a uniform positive gap to occupations. For \(x>0\) the scalar negative hopping graph connects through the empty configuration, including f via r. Its lowest vector \(\phi\) is strictly positive and unique by Perron–Frobenius. Write \(E_*\) for its eigenvalue. For a vector on the physical graph, replacing each data-vector amplitude by its norm cannot increase the energy in the scalar comparison. Thus the physical energy is bounded below by \(E_*\). The common data kernel of \(Q=G=1\) saturates the bound when tensored with \(\phi\).

**Forbidden sectors.** The bare violations are unchanged by every allowed transition. If two neighboring centers are occupied, both freeze and each costs at least D. A wrong sign on an occupied level freezes at least that atom and keeps all incident vertex centers empty unless already frozen. A diagonal sign can be held fixed in testing this square, since no vertex able to change it can act. If any of its other levels can still move, use the local row sum with the full diagonal and subtract the norms of every permitted arrow. On the 240 illegal orientation inputs among \(8\cdot48\) bare words the minimum is \(7/5\). For an elementary bound, with one excitation and a wrong orientation there is no strong hop from that atom, with two or more the diagonal is at least four. Transitions involving an unfrozen level must still satisfy the incident tests, with a unique active branch. The [independent enumeration](scripts/r23_independent.py) does not put a projector onto the globally allowed space.

Delete the offending centers and their frozen vacant neighbors after paying these costs. Any residual data restrictions can be relaxed in a lower bound. The remaining legal dynamics is bounded below by the scalar operator on the induced graph, itself a compression of \(\mathcal K\) by fixing the deleted centers empty. Hence every forbidden block stays strictly above \(E_*+1\) for C366–368. This argument also proves the gap to forbidden states at zero drive.

### Scalar gap, including all occupied modes

For the proof only, diagonalize the positive occupied matrix at each center and rephase its source amplitudes to be nonnegative. A mode orthogonal to the entire source freezes if occupied. It costs at least the occupied lower bound, and deleting its neighbors gives a compression as above. The remaining graph in that basis is connected with positive ground amplitudes. At fixed x the empty-to-empty imaginary-time matrix element is the hard interval gas obtained by expanding just the sources. Each interval at center i has length \(l>0\), arbitrary allowed start time and intensity per unit start and length
\[
 k_i(l)=v_i^t e^{-lS_i}v_i.
\]
One may keep the eigenmode as an interval label. Overlap at the same or neighboring centers is forbidden. Ordered creation and destruction give the unordered integral with the ordinary factorial. No approximation to the occupied evolution is used.

Take two independent copies. Connect conflicting overlapping intervals across copies. For the covariance of diagonal observables on two cuts use half the expectation of the product of their two copy-differences. Swapping the components meeting the first cut preserves both weights and exclusions. It cancels this product unless a component reaches the other cut. For a separation T a simple path in that component has total length at least T. The factorial density of prescribed distinct intervals is at most the product of intensities, since the remaining partition integral is only restricted by their insertion. The starting copy has two choices. Successive copies are forced. The first interval has a start range of at most its length. A following interval of length u after one of length l has start range at most \(l+u\).

Tilt the path weights by \(e^{ml}\) per interval for \(m=1/40\), paying \(e^{-mT}\). Use the comparison function \(d_i(1+l)\), with \(d_W=10,d_G=9\). Put
\[
 M_j(i,m)=j!\,v_i^t(S_i-mI)^{-1-j}v_i,\qquad
 b_j(i)=\sum_{k\in N[i]}\frac{d_k}{d_i}M_j(k,m),\quad j=0,1,2,              \tag{9}
\]
where \(N[i]\) includes the center itself. Substituting the start ranges and integrating the next length gives the continuation bound \(b_1+b_2+l(b_0+b_1)\) after removing \(d_i\). Both coefficients are below \(99/100\). Here are **upper** integers in units \(10^{-5}\), rounded separately from exact rationals. The shift in the last column is \(\lambda_i=\sum_{k\in N[i]}M_0(k,0)\).

| Center | Counts W,G | \(b_0+b_1\) | \(b_1+b_2\) | \(\lambda_i\) |
|---|---|---:|---:|---:|
| W | 5,4 | 98344 | 92010 | 61232 |
| G | 4,5 | 98787 | 89937 | 56333 |

Use \(x=1/5,\kappa=1\) for the upper estimates. Every inverse here is entrywise nonnegative by expansion about its positive diagonal. Decreasing x or \(\kappa\) decreases the hopping magnitudes or sources, so the same bounds hold throughout the interval. Omitting G–G exclusions only decreases the closed-neighborhood sums. [Exact inequalities](results/r23/bounds.txt) · [Separate rational solves](results/r23/independent.txt).

The tilted path sum converges with a finite volume-dependent first factor, uniformly in the empty boundary times. Taking those times to infinity proves a decay bound proportional to \(e^{-mT}\) for the connected correlations at any fixed volume. Any real first excited vector on the connected graph divided entrywise by the strictly positive ground vector defines a diagonal observable whose autocorrelation decays exactly at the scalar gap. Thus the gap of \(\mathcal K\) is at least \(1/40\), also allowing the frozen modes. The direct occupied bound covers \(x=0\).

## 5. From local transport to a gap above eight states

### Conditional amplitudes and empty neighborhoods

Work again in the original scalar occupation basis. At fixed exterior y with \(N[i]\) empty denote the scalar amplitudes with i empty and with i in each occupied state by \(\phi_0,\Phi_i\). Componentwise,
\[
 (S_i+\lambda_i I)^{-1}v_i\ \le\ \Phi_i/\phi_0\ \le\ S_i^{-1}v_i .       \tag{10}
\]
For a proof let B be the Hamiltonian on the exterior with \(N[i]\) empty, minus \(E_*\). This is positive semidefinite by compression. The equations, understood on all such exteriors at once, are
\[
 (S_i+B)\Phi_i=v_i\phi_0,\qquad
 B\phi_0=\sum_{j\in N[i]\ {\rm available}} v_j^t\Phi_j .
\]
The sum uses the amplitudes at the same starting configuration. The Kronecker sum on the left has entrywise nonnegative inverse by integrating its nonnegative semigroup. Since \(B\phi_0\ge0\), testing with \(S_i^{-1}v_i\,\phi_0\) proves the upper bound. Applying that estimate also to each available j gives \(B\phi_0\le\lambda_i\phi_0\). Testing with the shifted inverse proves the lower bound.

For any set of centers D' to be kept empty, the upper bound gives
\[
 \Pr_{\phi^2}(D'\ {\rm empty})\ \ge\
   \prod_{i\in D'}(1+M_1(i,0))^{-1}.                                 \tag{11}
\]
Indeed at fixed other occupations the odds for i to be occupied are at most \(M_1(i,0)\), and are zero for a blocked center. Condition successively on the previously specified vacancies. This improves the union bound without assuming independence. The two closed neighborhoods of vertically adjacent squares have together eight W and six G centers. A single closed neighborhood of either type uses no more than these counts. For these events (11) gives \(p>11/20\) using the bounds \(M_1(W,0)\le5771/10^5,\ M_1(G,0)\le2125/10^5\).

### Energy in the local connection

For a normalized legal vector write its component on a full scalar configuration y as \(\phi(y)f(y)\), with f taking values in the data Hilbert space. If a hopping block from z to y is \(-h_{yz}U_{yz}\), \(h_{yz}>0\), the scalar eigenvector equation gives
\[
 \mathcal E=\langle\mathcal H/J\rangle-E_*
 =\sum_{\{y,z\}} h_{yz}\phi(y)\phi(z)
                 \|f(y)-U_{yz}f(z)\|^2 .                                \tag{12}
\]
Count each undirected link once. The reverse triangle inequality and the scalar gap imply
\(\mathcal E\ge \operatorname{Var}_{\phi^2}\|f\|/40\).

Keep links at just one center with one fixed exterior and all its neighbors vacant. Divide their weights by \(\phi_0^2 x^4\). Use (10) with the common upper shift \(5/8\). For the single occupations \(a,c,e\), r, f the lower bounds on \(\Phi_i/\phi_0\) are respectively \(x y,x z,x f_0\), with
\[
 d'=2+5/8,\qquad y=1/d',\quad z=d'/((d')^2-1),\quad f_0=1/((d')^2-1).
\]
Here y denotes a number only within the network calculation. For \(ac0,ef0,e0r\) the bounds are \(x^2(A,B,C)^t\), where
\[
 (A,B,C)^t=
 \begin{pmatrix}
 4+5/8&-\kappa&0\\-\kappa&4+5/8&-1\\0&-1&4+5/8
 \end{pmatrix}^{-1}
 (2y,f_0,y+z)^t .                                                     \tag{13}
\]
This follows by first restricting the inverse to height one, then using those positive terms in the equations on the indicated height-two chain. All additional paths contribute nonnegative weights to the shifted scalar inverse.

For a string of positive conductances put \(s(g_1,\ldots,g_n)=(\sum 1/g_i)^{-1}\). The least energy of a string with fixed endpoint vectors is s times their squared distance. This follows by completing squares or weighted Cauchy–Schwarz. Parallel paths add conductances. Retain the paths shown in the diagram, cutting the vacuum into two copies. Parallel transport on the right places \(W_p\) or its inverse on one copy of the empty vector. There is no other phase in this subgraph. The two terminal values are therefore \(f_{\rm empty}\) and \(W_p f_{\rm empty}\) up to orientation. With \(x_0=1/5\) the conductance between them after the division above is at least
\[
\begin{aligned}
 L'&=2s(y/x_0^2,yA),\\
 R'&=s(y/x_0^2,yC)+s(z/x_0^2,zC),\\
 c_W&=s(L',\kappa AB,BC,R').
\end{aligned}                                                         \tag{14}
\]
The two vacuum to single links on each side cost at least their stated weights since \(x^{-2}\ge x_0^{-2}\). For G retain the circuit \(0,x,z,y,0\) in internal level notation. The two single amplitudes are at least \(xy\) and the z amplitude at least \(2x^2y^2\), from its two sources. This gives
\[
 c_G=s(y/x_0^2,2y^3,2y^3,y/x_0^2).
\]
The result is a lower bound on the sum (12) from each such center and exterior,
\[
 \phi_0^2 x^4 c_i\,\|(1-U_i)f_{\rm empty}\|^2,\qquad
 U_W=W_p,\qquad U_G=G_v .                                            \tag{15}
\]
Different center and exterior choices use distinct edges. We have only deleted nonnegative terms. No property of the physical eigenvector at a particular empty word is presumed.

At \(\kappa=1\), (14) gives \(1005158400/95892310339>1/100\) and \(c_G=12800/234213>1/20\). For \(\kappa\ge1/2\) evaluate (13) at \(1/2\), which decreases all entries, and factor \(\kappa\) from **every** edge by lowering the other weights. Then \(c_W>\kappa/125\). Using (13) at zero in this prescription even gives \(c_W>4\kappa/625\) for \(0<\kappa\le1\). These are checked by [series reduction](results/r23/bounds.txt) and by [Kirchhoff equations](results/r23/independent.txt).

### Which data can have low energy?

On a classical binary sign word, the trit Weyl relation gives the commutator exponent of \(W_p,W_{p+\hat y}\) as \(abd-c\) modulo three, up to the overall orientation of the commutator. On a horizontal pair the contributions cancel. Diagonal neighbors have the same trit axis. Each \(G_v\) preserves \(Q_p\), conjugating W to its inverse when v is corner 1. The binary flux \(abcd\) commutes with all remaining links. These are the known conditional-commutation relations of [Lu et al.](references/2608.05294.txt) and [Sajith et al.](../D/litcache/r18/saj.txt) in the orientation used in [B372](../B/FLAGSHIP_PHYS12.md#curvature).

If a flux is negative the indicated two W's are a primitive Weyl pair. Averaging their powers gives \(Q_pQ_{p+\hat y}Q_p=Q_p/3\), so the sum of the two projections has norm at most \(1+1/\sqrt3\). Thus as an operator on that curved sector,
\[
 \sum_{j=p,p+\hat y}(1-W_j)^\dagger(1-W_j)
   =3\sum_{j=p,p+\hat y}(1-Q_j)\ \ge\ 3-\sqrt3>5/4 .                  \tag{16}
\]
The bound holds on superpositions of sign configurations in the sector.

Suppose first that \(\mathcal E\le x^4/160\). For the scalar function \(g=\|f\|\) its variance is at most \(1/2500\), and its mean is at least \(\sqrt{1-1/2500}\) since its mean square is one. For any vacancy event in (11) of probability \(p>11/20\),
\[
 \|\mathbf1_{\rm event} g\|_{L^2(\phi^2)}
 \ \ge\ \sqrt{p(1-1/2500)}-1/50> 74/100-1/50,\qquad
 \|\mathbf1_{\rm event} g\|^2>1/2 .                                 \tag{17}
\]
In a curved sector apply (15) on both squares at every exterior in their joint vacancy event. Equations (16) and (17) give \(\mathcal E>x^4(1/100)(5/4)(1/2)=x^4/160\). This rules out such a sector. In a flat sector all the \(Q_p\)'s commute with the remaining links. A single wrong Q has squared mismatch 3 and gives the same contradiction. On all \(Q_p=1\) decompose into the commuting G eigenspaces. A single negative G costs a factor 4. On the common kernel the Hamiltonian acts by \(\mathcal K\), whose excited states cost at least \(1/40\). This proves the lower bound in (1) once the dimension is counted in §7. For C368 use \(\kappa x^4/200\) as the assumed upper bound in the contradiction, or \(\kappa x^4/250\) throughout \(0<\kappa\le1\). The same variance bound suffices.

## 6. Turning off the collision

There is an upper bound of the *same powers in both couplings*. In the local frame take any normalized data ground vector \(\psi\) and apply \(Z_v+Z_v^\dagger\) at one trit. The result is nonzero because the eigenvalues of that operator are \(2,-1,-1\). It preserves all binary fluxes and G charges. It is orthogonal to the common kernel because each of the two incident squares using the X axis now has \(Q_p=0\), on every sign word. All other Q's remain one. Normalize this new vector and tensor it with \(\phi\).

Only the two conversion edges of each affected square contribute to (12) on this vector, each with squared mismatch 3. Write \(q=S_W^{-1}v_W\). By (10) the sum of the products of endpoint amplitudes over the exteriors of one such link is bounded by the product of the corresponding q's, since \(\sum\phi_0^2\le1\). All four q components used here start in degree at least two in x. Their series are nonnegative by expanding about the occupied matrix at \(x=0\). Thus \(q_j/x^2\) is bounded above at \(x=1/5,\kappa=1\). For \(ac0,ef0,acr,efr\) the respective upper integers in units \(10^{-5}\) are \(32604,26560,3579,1788\). Rayleigh's inequality on the orthogonal complement gives the exact algebraic comparison
\[
 \frac{E_9-E_8}{J}
 \le 6\kappa(q_{ac0}q_{ef0}+q_{acr}q_{efr})
 < \frac{21}{40}\kappa x^4 .                                        \tag{18}
\]
This is a single analytic test vector with a certified expectation bound. It involves no minimization over a numerical ansatz. The interval of order-one ratios in the physical card is \([1/2,1]\). The extension down to arbitrarily small conversion is a statement about the limiting mechanism.

At \(\kappa=0\) all W links disappear from the frame. The scalar graph is still connected through vacancy, the G mismatch estimate is unchanged and all simultaneous G invariants minimize. Their dimension is \(6^N+2^N\). Indeed in the projector average of all vertex flips the only products with nonzero trace are the identity and flipping every vertex, since a nonconstant pattern changes an edge sign. The respective traces are \(12^N\) and \(4^N\), the latter using \(\operatorname{tr}L=1\). Divide by \(2^N\). This gives an exact point with extensive degeneracy at the end of the linear closing law.

## 7. A gapped path to the untwisted double

Use the local identification of [D222 §4](../D/FLAGSHIP_PHYS6.md), [B378 §6](../B/FLAGSHIP_PHYS12.md#category) and the [REF17 clarification](../REF17/final_message.md) about the spare binary coordinates. Here is the construction, including the nontrivial periods.

Define the comparison operator \(\mathcal D=\sum_p(1-Q_p)+\sum_v(1-G_v)/2\) on the data alone. By (16) its gap is at least \(1-1/\sqrt3\) on each curved sector relative to zero. On the flat sector it is a sum of commuting projections. Its kernel imposes all binary fluxes positive as well as the displayed invariances.

Color plaquettes by the parity of the southwest corner. The odd centers are vertices of the rotated graph, the even centers its faces, and the original trits its edges. Fourier transform the trits on odd sites by \(X\mapsto Z,\ Z\mapsto X^{-1}\), preserving L. With all signs set positive for choosing orientations, the powers on even squares become \(+,+,-,-\) of Z. On odd squares they become \(-,+,+,-\) of X. Orient an edge out of the odd center with positive power. The even powers are then its traversal signs.

Every binary edge is on exactly one odd plaquette. At an odd center o with positive flux write the four signs between consecutive trit positions as \(\ell_{o,i}\ell_{o,i+1}\). There are two solutions related by simultaneous reversal of the four spokes. Supply one uniform ancillary bit per odd center to choose the first spoke, solve along three sides, and keep the fourth relation as a positive flux pin. This is a reversible change on disjoint blocks. The ancilla's original invariance imposes the simultaneous reversal. It does not fix a global holonomy.

At each oriented rotated edge take the initial and final spokes \(s,h\) and trit label u. Replace them by
\[
 ((su,sh),s),\qquad (m,b)(n,c)=(m+bn,bc)
       \quad\text{in }\ \mathbb F_3\rtimes\{\pm1\}=S_3 .                  \tag{19}
\]
The original \(G_v\) reverses u and both spokes at that edge **on the simultaneous-reversal invariant subspace**. If a first spoke was held as the reference, multiply the lifted action by the affected center reversals to get this representative. Thus G fixes the group element in (19) and reverses just the spare s. Its invariant state is a product pin. On these pins reversal at an odd center multiplies outgoing edges on the left by \((0,-1)\) and incoming edges on the right by its inverse. At that center the frame \((a,1,c,ab)\) agrees with the four spokes up to a common sign. The odd Q condition is invariance under the translation that shifts an outgoing trit by s and an incoming one by \(-h\), giving multiplication by \((1,+1)\) and its inverse. The common sign only changes the chosen generator to its inverse. These generate the full local group average.

At an even face the reflection component of the ordered group product is \(abcd\). A traversed edge contributes \(su\) in the forward direction or \(-hu\) in the reverse direction, transported by the previous reflection product. The two spokes at a common corner multiply to the original sign. Thus at positive flux the translation component is the even word's oriented sum times the initial frame sign, up to an overall sign. Explicitly, starting from the left odd center it is \(a\ell_{\rm start}(a u_0+u_1-cu_2-ab u_3)\). The even Q therefore imposes the remaining group flux. [All 20,736 assignments](results/r23/group.txt) and [a separate permutation calculation](results/r23/independent.txt) check both traversals. This is the ordinary left and right group action with no additional phase. The maps and pins identify the actual kernels locally, beyond a comparison of spectra or ranks.

For clarity, the interpolation from the microscopic magnet is as follows.

1. Implement the local frame as a bounded number of paths of unitary conjugations, using a Hermitian logarithm for each finite gate. This keeps the spectrum fixed. In the resulting coordinates the legal graph does not depend on the data labels.
2. Add \(J\mathcal D\) continuously. It is positive and kills the exact ground space. Keep it on while decreasing t to zero. The common data kernel is invariant under every remaining link and adjoint. On it the scalar gap applies. On its orthogonal complement in the legal graph the original energy is at least \(JE_*\) and the added penalty is at least \(J(1-1/\sqrt3)\). The forbidden complement is also invariant under the added data operator and retains the bound in §4.
3. At zero drive interpolate the excitation Hamiltonian to a sum of independent pins on empty levels. The two positive terms have the same empty kernel and a uniform gap. Keep the data penalty. Apply the coordinate changes above with the additional product pins. The converted positive reference and the group-average plus trivial-holonomy Hamiltonian with pins have identical kernels and size-independent gaps. Their convex interpolation is bounded on the common orthogonal complement by the smaller gap.

The comparison terms in this proof are absent from (3). All paths are piecewise differentiable with bounded interaction range, per-site norms and derivative norms at fixed positive starting drive. The site dimensions, ball growth and degree are uniformly bounded in the required sense on all compatible tori (quadratic ball growth). There is a uniform isolated band of constant rank. These are the local spectral-flow hypotheses of [Bachmann, Michalakis, Nachtergaele and Sims](../B/results/papers/1102.0842.txt), §§2,4–5. For the thermodynamic comparison take growing even tori centered on any fixed observation region. The uniform Lieb–Robinson estimates and the integrable rapidly decaying time filter allow truncation to a fixed ball with error tending to zero as its radius increases. At fixed radius the interactions agree with the plane once the seams are outside the ball. A periodic finite coloring can be used on a cofinal sequence of compatible periods for the gate paths. This supplies the bulk equivalence without assuming a gap along open boundaries or invoking stability at a drive larger than the generated gap.

The endpoint is [Kitaev's untwisted double](../NOV/refs/quant-ph_9707021.txt). Its commuting holonomy pairs number 18 with eight simultaneous-conjugacy orbits. The four binary period sectors give \(5,1,1,1\). The centralizers \(S_3,C_2,C_3\) give dimensions \(1,1,2,\ 3,3,\ 2,2,2\), with squared sum 36. This completes the count used in (1). A consistency check on the [ordinary graded-coordinate data](results/r14/ds3.spec.json) constructed in [C225](scripts/r14_double.py) gives [PROVED for N, F and R](results/r23/group.txt), covering 116 fusion entries, 2,623 associator entries and 101 braiding entries with the frozen Python verifier. The local equivalence establishes which category the magnet realizes.

<a id="relax"></a>
## 8. Which physical selections can be softened?

### C369. Finite density shifts give a wrong second-order term

Make the literal finite-interaction replacement in C366. Take all the bare exchange terms without kinetic tests and add a finite energy \(V>0\) on every forbidden bare pair, with zero cost on the other pairs. One can take different positive costs on different selector types, with the same cost for both wrong orientations at each type. This is a four-strength trial for a common V. With \(\kappa=1\) the unrestricted conversion has norm 2 in J units on the two-excitation sector, the unrestricted hop at most \(\sqrt2\). The free diagonal is 2 per excitation. With one excitation only the hop acts. With at least two the difference is at least \(4-2-\sqrt2>0\). The diagonal repulsions are positive. Thus the empty sector still has a uniform gap.

At second order only one excitation is present. In the \(f,r,-r\) block the inverse required is that of
\[
 \begin{pmatrix}
 2&-1&-1\\-1&2&0\\-1&0&2+V/J
 \end{pmatrix}.
\]
Its \(r,-r\) entry is \(1/(4+3V/J)\). The two trit contacts are inverse powers, and \(X^2=X^{-1}\). The other branches give scalars. Thus up to a scalar, on each trit the second-order term is
\[
 -\frac{t^2}{J}\,\frac{X+X^\dagger}{4+3V/J}.
\]
Every trit is selected into \(X=1\) with splitting \(3t^2/(4J+3V)\). The same local cross term appears if only this selector is softened. For any fixed finite V the stipulated four-trit return on free trits is preempted. This is an exclusion of the literal expansion, with no general conclusion about a finite-ratio phase or other interaction choices.

### C370. A coherent alternative to the product-bit test

Keep the disk and the A and B selections. Remove the C selector altogether. Add level h on C, take \(D=3,\kappa=1\), and replace the \(B,C\) hopping term in \(Y_p\) by
\[
 J E^B_{0f} E^C_{h0}
 +\frac J2\left[(E^C_{h+}+E^C_{h-})+
                 (E^C_{h+}-E^C_{h-})Z_0^x Z_0^y\right].                 \tag{20}
\]
Everything else, in particular **both** weak trit branches on C, is retained. The first bracketed field can come from a common Raman tone. The second is the same transition with opposite signs coupled by a longitudinal force to the equal versus unequal levels on \(S_0\). It is a two-site compass product. In a binary spin–orbital quartet the moment \(Z_0^xZ_0^y\) is diagonal with two plus and two minus eigenvalues. Both amplitudes are \(J/2\), with phase opposition on one line. This replaces one ideal control by coherent cancellation. The four coefficients are \(3J,J,J/2,t\) and all six ions still fit, now with dimensions \(3,4,4,4,4,4\). There are two bare sign selectors and 32 between-center blocking pairs. The material assumption on the resolved optical lines is the one in §1. In particular the equality of the field and the exchange in (20) is a rational calibration. The hardware tolerance of the cancellation is open.

On any sign line call the opposite level \(o=-r\). The C alphabet is \(0,r,o,h\). Equation (20) couples h to r only. Assign \(U_o=U_r^\dagger,\ U_h=U_f=U_r\) in §2. The additional weak edge to o can always be removed by this change of basis. The branch can fluctuate and never has to be discarded. Only the \(ac\to ef\) conversion retains W, now at any of four C levels. The local graph has 36 words, 54 weak edges, nine \(r\leftrightarrow h\) edges, three hops and four conversions. Thus a single disk of exclusion still yields exactly the comparison of §4.

The computation of §3 uses seven states at height one and sixteen at height two. They are given by the two Cartesian products of levels with respectively one or two nonzero letters. The matrix at each height has diagonal three times height and the three strong contacts just listed, with the conversion carrying W. The exact \(M^{-1}u\) in order \(00r,00o,00h,0c0,0f0,a00,e00\) is
\[
 (8/21,\ 1/3,\ 1/7,\ 1/3,\ 1/21,\ 1/3,\ 1/3)^t .
\]
The part of the two-particle block transmitting the phase is the chain
\(ac0,ef0,e0h,e0r\) with diagonal 6, neighboring weights 1 in magnitude and source \(2/3,1/21,1/7,5/7\). The whole quadratic form, including the other twelve words, is
\[
 b^tD_2(w)^{-1}b=\frac{14681995}{22022658}+\frac{136}{74907}(w+\bar w).
\]
Here \(\alpha_W=12/7,\ \beta_W=30/49\), and \(h_{W,4}(1)=170453/449442\). The vertex has \(\alpha_G=2/3,\beta_G=2/9\). In particular the wrong-vertex energy in (7) is \(4/27\). Counting the three excluded pair types as in (8) gives
\[
 \mathcal H_{\rm eff}^{(\le4)}
 =-\frac{50Nt^2}{21J}I
  +\frac{t^4}{J^3}\left[\frac{183372997 N}{22022658}I+
     \frac{136}{24969}\sum_p(1-Q_p)+\frac{2}{27}\sum_v(1-G_v)\right].        \tag{21}
\]

Here are details of the uniform estimates for the new graph. At \(x_0=1/4\) the occupied W and G row minima are \(1/4,5/2\). A wrong selector freezes A or B. With that atom alone the other two atoms can create at most four weak excitations in total and no strong move can use the frozen level. With at least two atoms occupied, at most the three strong bond types and five drives can act, giving \(6-3-5/4>1\). The frozen comparison therefore still suffices. For (9), in the same units of \(10^{-5}\), the triples of bounds on \(b_0+b_1,b_1+b_2,\lambda_i\) are
\((96920,46694,71825)\) for W and \((96475,46017,65066)\) for G. Hence the scalar gap is at least \(1/40\) and the shift can be set to \(3/4\). The one-center odds in (11) are at most \(4084/10^5,1449/10^5\), giving \(p>33/50\).

For the analog of (13) use the height-one shifted inverse, then feed those entries into the height-two shifted inverse. At \(a,c,e\) the first lower coefficients are \(4/15\) and at r the coefficient is \(836/2895\). In the chain order above the lower coefficients after extracting \(x^2\) are
\[
 \left(\frac{117782624}{1437960975},\
       \frac{28120192}{1437960975},\
       \frac{13413184}{479320325},\
       \frac{124287584}{1437960975}\right).
\]
In (14) retain the same end paths and use three successive products of consecutive chain coefficients in the middle. The resulting \(c_W\) is \(25271147730558976/73514971891948001095>1/3000\). The G circuit gives \(64/3405>1/60\). At assumed excess at most \(x^4/4000\), the variance is at most \(1/160^2\). The left side of (17) is greater than \(81/100-1/160\), giving squared mass greater than \(3/5\). Now \((5/4)(1/3000)(3/5)=1/4000\), yielding the stated strict gap. The path and category are unchanged. [36-word calculation](results/r23/relax.txt) · [independent elimination](results/r23/independent.txt).

### C371. Limits of this repair

Keep (20) and replace the A or B selector, or both, by finite positive energy penalties symmetric between the two wrong orientations. To keep four strengths one may take the density penalty equal to \(3J\). With signs fixed, the one-excitation form still has no mixing of opposite driven orientations. Their out-and-back gains are scalar. The full two-particle inverse now has strictly positive entries in each connected component in the original bare graph. Indeed the diagonal dominates there or one can use the positive integral of the exponential. Before the finite shifts, on height two the strong norm is at most \(2+1+1<6\), and height one is also positive. Thus the assertion holds at all finite nonnegative shifts.

For any newly accessible wrong \(\sigma\ne a\) the history through \(\sigma c0\to ef0\to e0h\to e0r\) gives a positive gain on the harmonic \(Z_0^\sigma X_1 Z_2^{-c}X_3^{-r}\). The two necessary drives can create \(\sigma c0\) in either order and the two final drives can empty \(e0r\). This is a term in the two-particle inverse at fourth order. A wrong \(\tau\ne c\) works the same way on the other arm. Each bare path weight for a given four-trit Weyl monomial has the same sign and the fold is scalar. Different squares cannot contribute a cancellation on this support. The wrong word is neither the desired word nor its adjoint, as its \(X_1\) power stays fixed. Thus the exact coefficient (21) fails. This does not exclude a phase with extra interactions.

## 9. Negative tests, novelty and checks

The [cards](CARDS.md#round-23) record the physical filter and verdict for each trial. For C356 let \(q\) denote a spin in one of C346's two alternating configurations. Use the phase \(Z_q\) of the incidence at corner 0 and couple it with common strength to \(x_0 L+x_1+x_2+x_3\), with \(x_i\) the four orbital flips at the vertex. The first product \(Z_q x_0\) is on one quartet. Every term is a pair. A phase flip at a square costs \(2\Delta\) between its two cats. At second order the squared numerator on the \(L=+1\) words \(++++\) and \(++--\) is 16 and 0 at equal charge. These assignments extend using the same two negative corner types on every square. A single C346 arm breaks the q pattern and has no mixed return with this phase. Thus delaying the charge through one shared cat excitation does not work.

The frames of §2 prove C357, C358 and C361 at any strength on an isolated square. Word-diagonal density interactions are unchanged by the frame. For C359 a direct hop between two distinct driven atoms at one excitation gives the inverse of \(\left(\begin{smallmatrix}2&-1\\-1&2\end{smallmatrix}\right)\), with cross entry \(1/3\). It reads a two-trit relative phase prematurely. In C362, absent the relay hop, choose \(U_f=U_e^\dagger U_aU_c\) instead. The conversion then has no residual action. Finally, simultaneous square processes without exclusion (C365) have a four-step loop with the commutator of the two trit shifts at a shared corner. On horizontal neighbors the individual SE and SW powers \(X_1^{-1},Z_1^{\pm1}\) give a primitive phase. This rules out removal of every such contact by independent local frames. It makes no general phase exclusion.

**Novelty.** The transported reference, the gauge conversion, the four-arm objective, an order-four double and the scalar gas method have close precedents. The proposed distinction from [B378](../B/FLAGSHIP_PHYS12.md) is a two-particle conversion with a common detuning, no intra-square exclusion of marker pairs, both weak penalties at fourth order, and matching powers in the finite-gap bounds. C370 trades the two-bit occupation test for a coherent field and one pair. See the [search and risk assessment](NOVELTY_PHYS.md#round-23--fourth-order-small-cell-magnets). The outstanding physical step is to justify the required exchange isolation and kinetic zeros, or a controlled replacement for them. The finite-shift calculation explains why simply pricing all the forbidden pairs cannot be taken as a proof.

**Replay.** From C run `sh scripts/r23_replay.sh`. It sources `../theory.env` through the job wrapper and runs the specified Python serially with bytecode disabled. The [primary calculation](scripts/r23_collision.py), [bounds](scripts/r23_bounds.py), [coherent variant](scripts/r23_relax.py), [category check](scripts/r23_group.py) and [independent reader](scripts/r23_independent.py) use symbolic or rational arithmetic only. The independent reader imports none of the model code and reads no generated data. It reconstructs physical level substitutions, uses a Bloch recursion, solves the retained networks as Kirchhoff systems and multiplies the holonomies as permutations. The [replay log](results/r23/replay.log) and [resource audit](results/r23/audit.txt) include timings and peak memory. Darwin denies the last clock-rate query in `/usr/bin/time -l`, so the wrapper records Python exit status and getrusage as well. Literature queries and small primary-text retrievals are separate from the offline replay.

<a id="selectors"></a>
## 10. Two hard orientation selections are sharp in a positive exchange family

**C372–374.** One might replace the two remaining selections in C370 by more coherent exchanges of the same kind as (20). In the following family, **two is minimal**. The lower bound holds even for arbitrary placement of the seven driven levels among three atoms. It concerns the magnetic part on an isolated square, with no condition on the implementation of G. The fourth-order upper example implements both parts in the six-site cell.

**Hypotheses.** Fix the trit and outgoing-sign representation of §1, with all eight frames \((a,c,r)\) independent before measuring Q. On a square allow three atoms of at most four levels each. Each has a reference state and at most three mutually exclusive excited levels. Fix one driven level for each of the seven powers
\[
 Z_0,\quad Z_0^{-1},\quad X_1^{-1},\quad Z_2,\quad Z_2^{-1},\quad X_3,\quad X_3^{-1}. \tag{22}
\]
One weak contact creates the corresponding level from its own reference with the displayed power, and its adjoint removes it. Use a common minus sign and positive magnitudes. For each of the three orientation pairs one can apply a **hard selector** removing exactly the wrong level at given \(a,c,r\), respectively, in all particle sectors. Otherwise both levels are present. There is no other intra-square blockade or sign-dependent removal of a driven level. Allow any extra unused levels within the budget. The available square space in each sign frame is a Cartesian product.

The strong part preserves the number of excited atoms, is independent of the trits, and has positive definite excited blocks for all signs. On any fixed frame take arbitrary finite diagonal energies and these off-diagonal terms in a common basis.

* Between occupied levels on **one** atom allow any nonpositive real matrix elements depending on the signs. Their support acts independently of the other atoms. In particular, interference between a field and a sign force can turn an edge off, as in (20).
* Add fixed nonpositive transitions on one or two atoms, including arbitrary conversions within an occupied pair and hopping from an occupied to a vacant atom. Hopping on two atoms acts unchanged when the third is occupied. Supports take the union of the two lists. No cancellation of a local edge by a spectator-dependent term is allowed.

The required return on this square is scalar through order three in trit space. At order four its only nonconstant characters are W and its inverse, with nonzero gain in every frame. A sign-dependent scalar is allowed. These hypotheses deliberately extend the choice of fields and amplitudes beyond the physical trials in order to prove the lower bound. There are no other weak terms compensating unwanted trit harmonics.

**Positive paths.** The inverse of a positive definite matrix with nonpositive off-diagonal entries is nonnegative, and is strictly positive between vertices in the same component. For example, expand \((sI-B)^{-1}\) with \(s\) at least the largest eigenvalue of the original matrix and \(B\ge0\) entrywise. The series has a positive entry whenever a path exists. A component of the one-excitation graph can contain at most one driven level. Two distinct drives give a nonconstant trit character at second order. All coefficients of the gain in the trit Weyl expansion are nonnegative, so it cannot cancel. This also forces the fold factors in §3 to be trit scalars. At fourth order the support of the nonconstant return is precisely the union of the nonconstant characters obtained on \(0,1,2,1,0\) paths with arbitrarily many strong transitions inside each excited height. The trit factors in (22) commute and have no multiplication phases within a square.

Fix the outcomes of the hard selectors, if any. A choice of signs now supplies a subset of the possible one-atom strong edges on the remaining levels. If two such subsets are comparable by inclusion, all the positive paths of the smaller set also occur for the larger. This is impossible for different frames. Indeed the desired exponents \((a,1,-c,-r)\) are distinct even modulo total reversal, as their second entry is fixed. Thus the subsets must form an **antichain** (pairwise incomparable sets). Changing positive denominators never destroys a reachable path here.

**C372, no hard selector.** Pad to three excited states per atom by isolated unused levels. The driven counts are \(3,3,1\) or \(3,2,2\) up to permutation. A driven-to-driven edge is forbidden by the one-excitation test. In the first layout only the last atom has possible varying edges, at most three. In the second each of two atoms has two drives and one spare. Its varying edges can join the spare to either drive but not both at once. There are at most four switchable edges. Even the Boolean lattice of all subsets of four elements has width six, below the eight required frames. In the actual layouts the widths are at most three and four.

**C373, one hard selector.** Fix the deleted level, so the selected sign is fixed and four different frames remain. The atom with that level has one fewer available excited state. The possible widths are
\[
\begin{array}{c|ccc}
 \text{original driven counts}&\text{delete on first}&\text{second}&\text{third}\\ \hline
 (3,3,1)&3&3&1\\
 (3,2,2)&4&3&3
\end{array}
\]
These follow by listing subsets of the spare-to-drive and spare-to-spare edges and excluding any component joining two drives. For example a spare with two drives has the three choices none, first or second. An atom with two spares and a single drive has a Boolean lattice of three edges. The table allows changes even when the corresponding sign dependence would not be possible through the actual two sites. [Enumeration](scripts/r23_selectors.py) · [component check](scripts/r23_independent.py).

Only one case reaches four. Call the atoms \(A',B',C'\) for this argument. Each has two available driven levels. \(B'\) and \(C'\) each have one spare. The product of their three-choice sets has just two maximum antichains. Either every frame attaches **both** spares, in the four combinations, or every frame attaches **one** spare, cycling through the four individual edges. A mixed family cannot have size four. A single attachment excludes both double attachments containing it, and any two distinct single attachments exclude at least three of the four doubles.

A fixed hop from a driven level to another atom's drive or spare is impossible. For a spare, choose the frame in which it is attached to a different drive. The hop would join two driven levels at height one. In the double-attachment family even hopping between the two spares has this problem. First consider either family **without** any inter-atom hop. A two-excitation return then uses two fixed atoms, each contributing one creation and one removal. To cover four trits all four of their driven levels must be used. The product of the four exponents equals the product of the four corresponding signs in (22), since exactly two powers are inverted. This product is the same for any possible choice of two atoms covering all four axes. Indeed two different choices share one atom and must exchange the remaining two labels for the opposite orientations on the same two axes. The required product \(acr\) takes both signs even after fixing any one of the three input signs. This rules out the no-hop case. [All 720 placements per fixed sign](results/r23/selectors.txt) give at most two of the four required words.

**C374, the remaining single-attachment family with a hop.** The only possible hop is between the spares on \(B',C'\). The occupancy of \(A'\) stays fixed in a two-particle excursion. When \(A'\) is absent, a full word must use all four driven levels on \(B',C'\), again fixing the product sign. We show that \(A'\) cannot participate in any full word.

Take the two-particle graph with \(A'\) occupied, retaining only the fixed transitions. Write \((i,*)\) for its driven level i together with a spare on either of the other atoms. The two choices of spare communicate by the fixed hop. In the frame attaching a particular other drive u, \((i,*)\) therefore connects to \((i,u)\). All four choices of u occur as the frame changes.

* A fixed path from \((i,*)\) to a driven pair \((j,p)\) would imply a path from \((i,u)\) to \((j,p)\). If \(i\ne j\), choose \(u=p\). If \(i=j\), choose \(u\ne p\). The resulting gain contains a nonconstant character on at most two trits. Both endpoints are accessible by two creations, so this contradicts the exact coefficient.
* A fixed path between the spare states for different \(A'\) levels would join \((i,u)\) to \((j,u)\), with the same contradiction. Paths entirely between driven pair states in the fixed graph cannot produce a nonconstant harmonic either, since it would occur in every frame.

In a given frame each isolated spare component can consequently attach to only one driven pair \((i,u)\). Reaching the spare first at height one and *then* exciting i gives the same trit factor \(U_iU_u\). It cannot supply a second character. This accounts for paths in either order. The proof closes the last case. The checker tests 1,440 forced partial harmonics, with an independent check directly in \(\mathbb F_3^4\).

C370 realizes equality. The conclusion does not extend to complex interfering paths, extra conditional exclusions of joint occupations, delocalized initial data, higher level counts, weak transitions within the occupied space, strong trit operations, or a different Hamiltonian in the same phase. B378 uses several excluded mechanisms. The sharp lower bound concerns **hard orientation selections in the stated four-contact family**. Other blockade-free magnets remain open.


[Selector support check](results/r23/selectors.txt) · [Seam and contact checks](results/r23/layout.txt). The latter builds the exclusion disks from periodic coordinates on 6 × 6, 6 × 8 and 8 × 10 tori, tests the alternative trit axes, and checks that every possible simultaneous pair of frame changes acts compatibly. These finite checks supplement the general local calculation.
