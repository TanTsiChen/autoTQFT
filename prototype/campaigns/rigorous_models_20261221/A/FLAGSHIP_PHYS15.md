# Signed trit transport from pair exchange in a six-ion magnet

Thread A · Round 28 · [A457–472](CARDS.md#a457) · [Literature](NOVELTY_PHYS.md#round-28--native-transport-in-a-quartet) · [Independent calculation](scripts/phys17_independent.py)

**A470.** Couple each transition of an excited triplet to two neighbors. A two-level sign on one neighbor drives the real quadrature. An orbital reflection on the other drives the imaginary quadrature. Both transitions have fixed modulus. Their product is a three-state clock, inverted if the sign reverses. The sign never disables a level. Three such triplets and one electric triplet suffice. Within a square all occupations are allowed, even three simultaneous excitations.

**Theorem.** On a square torus of even periods \(L_x,L_y\ge6\), with \(J>0,\ 0<t\le J/4\), the full tensor-product Hamiltonian (6) obeys
\[
 \boxed{ E_1=E_2=\cdots=E_8,\qquad
 \frac{t^2}{1000J}<\Delta=E_9-E_8<\frac{t^2}{140J}. }                    \tag{1}
\]
At \(t=J/4\) this gives **\(J/16000<\Delta<J/2240\)**. The exact gap of the second-order Hamiltonian is
\[
 \Delta^{[2]}=\frac{7592881178}{2164702243937}\,
                     \frac{9-\sqrt{33}}{2}\ \frac{t^2}{J}.                 \tag{2}
\]
The phase is the ordinary untwisted \(\mathcal Z(\mathrm{Vec}_{S_3})\), rank 8, integral **L1**, **R1** at \(K=2\). The same bounds hold on A469, which additionally blocks A against B. The lower bound on the microscopic gap uses the full finite-source dynamics. The second-order number alone would give no uniform volume control.

**Physical scope.** This passes P under the program's convention allowing ideal kinetic blockade of specified occupation pairs and addressed static spin couplings. A470 keeps just one programmed inter-center graph. There is no sign blockade, reference-level blockade, exclusion within a square, or driven three-spin exchange. The signed transitions themselves have literal support two even in the illegal sectors. A change of excitation number still has passive neighbors. A device realizing all those zeros and the simultaneous bonds is an assumption. Expanding the blockade factors into active many-ion drives would violate P. Equation (1) does not address leakage. Section 8 gives a separate weak-drive result with no blockade or with a finite spin-independent repulsion.

![Two separate forces on each transition, and the 56 ways to interleave the two precessions](results/phys17_paths.png)

<a id="contact"></a>

## 1. A signed contact and its dimension limit

Write \(X|k\rangle=|k+1\rangle,\ Z|k\rangle=\omega^k|k\rangle\) on a trit, \(\omega=e^{2\pi i/3}\), \(ZX=\omega XZ\). Let \(U\) be either axis or its adjoint and label its eigenvalues by \(k=0,1,-1\). A separate ion carries \(s=\pm1\), a Hermitian involution with both eigenspaces present. All the expressions below act coherently on the entire sign space. Let \(P_+=(1+s)/2\), and \(P_k(U)\) be the orbital spectral projections. Put
\[
 R=1-2P_{-1}(U),\qquad R'=1-2P_1(U),\qquad
 \begin{aligned}
 f(U,s)&=2(P_++\omega^R)=s+i\sqrt3 R,\\
 g(U,s)&=2(P_++\omega^{-R'})=s-i\sqrt3 R'.
 \end{aligned}                                                            \tag{3}
\]
For a marker ion with singlet 0 and triplet \(1,2,3\), write \(E_{ij}=|i\rangle\langle j|\). Drive \(E_{21}f+E_{32}g\) and its adjoint. Each line is the sum of a marker–sign bond and a marker–trit bond. The sign may be a parity of two binary labels on **one** quartet.

**A465.** In the \(k\) basis \(R'-R=k\bmod 3\). The two half-amplitudes are \(-s\omega^{-sR}\) and \(-s\omega^{sR'}\). Thus
\[
 f^\dagger f=g^\dagger g=4I,\qquad gf=4U^s,\qquad
 U^s=P_+ U+(1-P_+)U^\dagger.
\]
For the triplet block with diagonal \(zI\) and forward entries \(-Jf,-Jg\), eliminating level 2 gives the exact endpoint Schur matrix and the through entry of the full inverse,
\[
 zI-\frac{4J^2}{z}
   \begin{pmatrix}1&U^{-s}\\ U^s&1\end{pmatrix},\qquad
 (M^{-1})_{31}=\frac{4J^2 U^s}{z(z^2-8J^2)} .                             \tag{4}
\]
Here \(z\) can contain a spectral shift. These formulas apply at nonsingular arguments. The return on each end is scalar at **every** such shift. The two-step amplitude is used inside a resonant block, with no second small parameter.

**Why the angle is fixed.** The bare form on the left of (3) has equal moduli and a cyclic representation with phases \(1,\omega,\bar\omega\). The right form displays the corresponding compass components. One can impose a threefold orbital symmetry on the contact directly. Shift \(k\) to \(k+1\) at fixed s, while multiplying triplet states \(1,2,3\) by
\[
 1,\qquad \omega^{-s[R(k+1)-R(k)]},\qquad \omega^s ,
\]
respectively. This unitary cubes to one. Each forward entry intertwines the phase at its initial level with the one at its final level. In the real family \(A s+iB R\), the first line at \(s=+1\), \(k=1\to-1\), requires \(A-iB=\omega^2(A+iB)\), hence \(B=\sqrt3 A\). The second line has the conjugate constraint with \(R'\). The same ratio follows from a conserved threefold operation of the array in §4. This is an engineered orbital symmetry. Crystal symmetry in a specific compound is not assumed. [All six inputs](results/phys17_contact.json) and [physical-basis matrices](scripts/phys17_contacts.py).

### A462 and A471. Where a second orbital is necessary

Here is a converse for this contact geometry. Take a regular \(q\)-clock U with \(q\ge3\), a separate sign ion with any multiplicities, and a marker with a decoupled vacuum and three available levels. Allow any Hermitian sum of one- and two-site terms on these sites preserving the occupied subspace. Suppose the endpoint diagonal entries of its occupied resolvent are scalar on the data and the through entry is a **nonzero scalar function times \(U^s\)** on an open spectral interval. Then \(q=3\). In particular a regular order-four Weyl transition cannot be substituted in this geometry. It suffices for the proof to have the first two nonconstant moments specified below.

Every off-diagonal marker entry has the form \(A\otimes I+I\otimes B\) on trit and sign, allowing sign mixing. An additive term has zero mixed difference between two sign and two orbital eigenvalues. The desired difference for \(k=1,0\) is \(2i\sin(2\pi/q)\ne0\) (A459). Expand the rational resolvent at infinity. The first moment forces the direct entry to vanish and the endpoint diagonal blocks to be scalar. Call the two consecutive entries F and H. The second diagonal moments force \(F^\dagger F\) and \(HH^\dagger\) to be scalar. Neither can vanish since there is transmission. The second through moment now gives \(HF\) proportional to \(U^s\).

Normalize the entries and absorb a phase so \(HF=U^s\) with both factors unitary. In a basis diagonalizing s, every off-diagonal sign entry of both F and H is scalar on the clock. But \(H=U^s F^\dagger\) makes such an entry proportional to a nonscalar \(U^{\pm1}\). Thus all vanish, including entries between different copies of the same sign. Restrict to one state of each sign. Write \(F_s=A+s\alpha I,\ H_s=B+s\beta I\). Neither coefficient can vanish. With only one sign-sensitive line the difference of the products would be zero or invertible, whereas \(U-U^\dagger\) is singular and nonzero (A461).

Unitarity at both signs implies that \(A/\alpha,B/\beta\) are skew-Hermitian with scalar squared norms. The even part
\[
                 (U+U^\dagger)/2=BA+\alpha\beta I
\]
has spectrum on a circle, possibly a point. Its real eigenvalues therefore take at most two values. The regular clock has \(1+\lfloor q/2\rfloor\). For the trit write \(A/\alpha=i aR_1,\ B/\beta=i bR_2\) with \(a,b\ge0\) and Hermitian involutions. The nonzero odd part implies \(\alpha\beta\) real. The even part then implies commuting reflections when \(ab\ne0\). The odd part's kernel requires \(a=b\ne0\), and on that kernel the reflections are opposite. The other cosine gives \((1-a^2)/(1+a^2)=-1/2\). This forces \(a^2=3\). The proof also works for a prescribed two-step product of scaled unitaries without mentioning a resolvent.

**Limits and smaller trials.** One fixed-energy cancellation without uniform moments, different encodings, or two intermediate levels are outside the obstruction. In A463 allow the reference state to be an endpoint. Use two intermediate modes at energy D and couple the first end to them by \(tU,tU^\dagger\), the second by \(JP_+,J(1-P_+)\). Their second-order operator is
\[
 -D^{-1}\begin{pmatrix}2t^2I&tJ U^{-s}\\ tJ U^s&J^2 I\end{pmatrix}
\]
for either clock. A457 with an additional distinct vacuum needs five levels. In A460 two real collinear unit arms give squared lengths 4 and 0 on \(R=1\). In A466 taking \(R'=R\) makes \(gf=4I\). [Checks](results/phys17_check_contact.log).


<a id="model"></a>

## 2. Physical sites and interactions

Let \(N=L_x L_y\). A primitive translation of the square array contains three ions at a vertex and three near the center of its northeast square. The ions form a two-dimensional array with individually programmed bonds, which may cross. The odd/even coloring used later does not enlarge this cell.

| Ion | Bare levels | Purpose |
|---|---|---|
| \(T_v\) | \(0,1,-1\) | Trit with \(X,Z\) and \(L|k\rangle=|-k\rangle\) |
| \(S_v\) | \((s_x,s_y)\in\{\pm1\}^2\) | Signs on the two positive edges |
| \(F_v\) | \(0,1,2,3\) | Electric response of a singlet and an excited triplet |
| \(A_p,B_p,C_p\) | \(0,1,2,3\) each | Three ions with the same level scheme as F |

Number the corners of p counterclockwise from southwest as \(0,1,2,3\). Write \(a=s_x(0), b=s_y(0), c=s_y(1), d=s_x(3)\) for its bottom, left, right and top signs. The operator \(ab\) is \(+1\) on two of the four levels of \(S_0\) and \(-1\) on the other two. Let \(F^x,F^y\) flip the respective signs on one S ion. At a vertex v use the commuting involutions
\[
 L=L_v,\qquad N_v=F^x_vF^y_v,\qquad H=F^x_{v-\hat x},\qquad K=F^y_{v-\hat y}.
\]
The subscript on \(N_v\) distinguishes the flip from the volume N. Write \(n=1-E_{00}\) on each marker \(F,A,B,C\).

### Kinetic rule

There are two kinds of centers, a vertex F and a square ABC. Let \(m_v=n_F,\ m_p=n_A+n_B+n_C\). A center is occupied when \(m_i>0\). Give each square four side-neighbor squares and its four corner vertices as neighbors. There are no vertex–vertex pairs. Write \(D_i\) for the product of vacancy projectors of the neighbors of i. This is just a list of **30 marker pairs per translation**, 18 between squares and 12 between a square and its vertices. The weak sources and the strong C excitation in (5) carry \(D_i\). All changes within a triplet and the A–B exchange are unprojected. This specifies the model on the entire tensor product.

The physical idealization is the kinetic rule associated with a common repulsion on the graph \(\sum_{i\sim j}m_i m_j\), with each edge counted once. All moves changing \(m_i\) do so by a nonzero integer and are resonant with respect to that repulsion exactly when \(D_i=1\). The other moves conserve each \(m_i\). In the ideal model one keeps this resonant part and drops the penalty. In particular illegal sectors are still present. No finite size of the repulsion is inferred to suffice for (1).

Assigning a common strength to selected bonds is an addressing assumption. A single isotropic blockade radius **cannot** give A470 in a translated array. For any two different markers in the same square let \(d\) be their displacement and \(e\) the translation to the next square. Both cross bonds \(e+d,e-d\) have to be blocked. Their mean squared length is \(|e|^2+|d|^2\), so the same radius would also block the required internal separation \(|d|\). The same argument works with a fixed vertical offset between species.

### Bare Hamiltonian

Use
\[
 {\cal T}_M(U,s)=E_{21}^M f(U,s)+E_{32}^M g(U,s).
\]
In the following formulas each \(Y\) lists one direction. Energies are in physical units.
\[
\begin{aligned}
 Y_v={}&J(E_{21}^F+E_{32}^F)(H+iK)
       +tD_v(E^F_{10} L+i E^F_{30} N_v),\\
 Y_p={}&J\big[{\cal T}_A(Z_0,a)+{\cal T}_B(Z_2^{-1},c)
                        +{\cal T}_C(X_3^{-1},ab)+ E_{03}^A E_{10}^B\big]\\
       &+JD_p(n_A+n_B)E^C_{10}
         +tD_p\big(E_{10}^A X_1+E_{30}^B E_{30}^C\big).
                                                                            \tag{5}
\end{aligned}
\]
\[
 \boxed{\displaystyle
 {\cal H}=4J\!\sum_i m_i-\sum_i(Y_i+Y_i^\dagger).}                         \tag{6}
\]
Here and below \(i\) runs over the two kinds of centers. In **A469 only**, multiply the weak A source by \(1-n_B\) and the BC pair source by \(1-n_A\), including their adjoints. This adds one occupation exclusion. **A470**, the lead model, uses (5) as printed.

The C excitation is a sum of two real compass products \(n_A(E_{10}^C+E_{01}^C)\) and \(n_B(E_{10}^C+E_{01}^C)\) before external blockade. If both ions are excited the amplitude doubles. No equality of two signs or coincidence of two occupations is required for that bond. At a square there are 12 oriented terms from (3), one transfer, two real C forces and two sources. The vertex has four internal forces and two sources. This makes **23 oriented terms**, before resolving a single-ion operator into its matrix entries, plus four level shifts. A square can see 16 passive marker occupations, a vertex 12. Across the three sign contacts there are **zero** passive occupations.

**Platform and strength accounting.** Use addressed multilevel trapped ions, for example a \(^{40}\mathrm{Ca}^+\) spin simulator with programmable spin-dependent forces. A singlet and triplet here denote a reference level and three addressed excited levels in a rotating frame. Differential light shifts give \(4J\). Red- and blue-sideband Mølmer–Sørensen forces couple a selected marker transition quadrature to an orbital or sign axis. A diagonal projector gives a state-dependent force, with its scalar piece supplied by a carrier field. For a force on \(A\pm B\) the cross term of the induced square is \(\pm2AB\). Equal contributions with opposite detunings and one reversed drive cancel the two local squares and add the cross terms. This uses simultaneous two-spin couplings in the Hamiltonian description. No identity for a sequence of gates is used to supply a missing third operator.

* Put \(\sigma_{ij}(\theta)=e^{i\theta}E_{ij}+e^{-i\theta}E_{ji}\). For either line take \((ij,D)=(21,R)\) or \((32,-R')\). With the overall minus sign of (6) suppressed its **bare Hermitian interaction** is
  \[
   2J\,\sigma_{ij}(0)\otimes P_+
       +2J\sum_{\tau=\pm1}\sigma_{ij}(2\pi\tau/3)\otimes
             \frac{1+\tau D}{2}.
  \]
  The first bond ends on S. Both terms in the sum end on T. Identity factors on the other ion are implicit. In particular the axis for \(ab\) is a single diagonal force on S. The X contact uses the Fourier-related orbital basis. Collecting these bare terms gives \(J\) on the sign axis and \(\sqrt3 J\) on the reflection axis, with the threefold symmetry above. No additional amplitude adjustment depends on the cell or on which sign is present. The [physical-basis test](results/phys17_check_contact.log) builds the Hermitian operator on all \(4\cdot4\cdot3=48\) states for each contact, including the marker vacuum and both multiplicities of each sign.
* Resolved flip-flop exchange of magnitude J moves \(A_3\) to \(B_1\). A force on the excited subspace of A or B gives the C transition at J. Orthogonal triplet quadratures at J give the two incoming sign exchanges. The weak double excitation is the double-flip part of transverse exchange. The other weak terms are a cyclic trit flip, a trit reversal and a doublet exchange on S coupled to a reference transition, each at t. For \(EU+\mathrm{h.c.}\) these are products of the two Hermitian quadratures on each ion. Relative phases specify the compass directions. See [Monroe et al., (20)–(24) and (37)–(38)](refs/phys17_1912.07845v2.txt) for dispersive coupling, graph control and spin-one exchange. The extra spin–phonon and diagonal terms there would need separate control.
* Independent optical dressing or programmed diagonal spin forces supply the ideal occupation graph. The latter can be specified using products of excited-level densities. Rydberg blockade of trapped ions is an ingredient precedent. Keeping those shifts common on a whole triplet, canceling unwanted bonds and suppressing detuning errors together with all of (5) are substantive open engineering requirements.

Thus the strengths are \(J,2J,4J,t\) in the bare line convention, or \(J,\sqrt3 J,4J,t\) in the collected compass convention. These are two representations of the same forces. At the upper endpoint the largest ratio is 16. Optical frequencies and addressing are control resources. The ideal kinetic projection is counted as blockade as in the brief. This is a proposed time-independent spin Hamiltonian in the rotating frame, without a proof about residual phonons, micromotion or decay. [Platform references](NOVELTY_PHYS.md#round-28--native-transport-in-a-quartet).

<a id="cluster"></a>

## 3. Exact return at one vertex and one square

Put \(x=t/J\) and use units of J. The starting manifold has every marker empty and unrestricted \(12^N\) data states. Positivity off it is established in §5. One source has zero compression. At zero drive the occupied/vacant status of every center is conserved, so the two insertions in a return must be at the same center.

### Electric term

Put \(G_v=L N_v H K\). On a joint eigenline let \(h=H+iK\). Then \(|h|^2=2,\ h^2=2iHK\). In order \(1,2,3\) the occupied matrix has diagonal 4 and forward entries \(-h,-h\). The source vector is \((L,0,iN_v)^t\). Rotate the triplet using the frames \(L,hL/\sqrt2,iHKL\). The internal entries become \(-\sqrt2\), the source entries \(1,G_v\). Denote this real matrix by \(S_G\) and the positive source by \(u_G=(1,0,1)^t\). The costs are \(2,4,6\) and \(u_G\) has squared weights \(1,0,1\). The response is \(2/3-(1-G_v)/12\). This is [B378's triplet](../B/FLAGSHIP_PHYS12.md#returns) at the common anisotropy of (6).

### Square term

Let \(f_M,g_M\) denote the three assignments in (5). Give the three occupied states of each ion the following data frames, and give its empty state the identity. The frame maps a new vector to the physical vector.
\[
\begin{array}{c|ccc}
    &1&2&3\\ \hline
 A&X_1&(f_A/2)X_1&Z_0^aX_1\\
 B&Z_2^c X_3^{ab}&(f_B/2)Z_2^c X_3^{ab}&X_3^{ab}\\
 C&I& f_C/2& X_3^{-ab}
\end{array}                                                               \tag{7}
\]
Take their product for a simultaneous occupation. All factors commute within one square. In the new frame both sources are scalar, including when other ions are excited. The C activation is unchanged. Each triplet line now has forward magnitude 2. Only \(A_3\to B_1\) carries a data matrix, for all four C occupations. Its entry is \(-W_p\), where
\[
 W_p=Z_0^a X_1 Z_2^{-c}X_3^{-ab},\qquad
 Q_p=(1+W_p+W_p^\dagger)/3,\qquad B_p=abcd.                               \tag{8}
\]
The data signs never served as permission to occupy a level.

At \(x=0\) the strong component reached by the two sources has \(n_A+n_B=1\). Order its first coordinate by \(A_1,A_2,A_3,B_1,B_2,B_3\) and its second by \(C_0,C_1,C_2,C_3\). A further common rotation of the B side by W removes the transfer matrix in this component. Write \(\mathrm{tri}(d;b)\) for a real symmetric tridiagonal matrix of diagonal d and successive off-diagonal entries \(-b_j\). The positive comparison on this component is
\[
 \begin{split}
 K_0={}&\mathrm{tri}((4,4,4,4,4,4);(2,2,1,2,2))\otimes I_4\\
       &+ I_6\otimes \mathrm{tri}((0,4,4,4);(1,2,2)).
 \end{split}                                                              \tag{9}
\]
The ends \(\ell=(A_1,C_0)\), \(r=(B_3,C_3)\) are opposite corners. There are \(\binom83=56\) shortest orders of the five and three steps. The electric and magnetic degrees of freedom are actual levels and occupations. There is no register ordering the precessions. The two parts of (9) act simultaneously, and all backtracking paths enter the inverse.

A467 would replace the density force by a field. The empty word would then have nonzero matrix element \(-J\) to C alone at \(t=0\). A468 would excite B alone at the second source. In that case both ends have C empty. Every path on C has trivial total transport and contributes no power of \(X_3\).

For \(u=e_\ell+e_r\), define \(r_W=u^t K_0^{-1}u,\ c(z)=[(K_0+zI)^{-1}]_{\ell r}\). Direct elimination gives
\[
 \begin{aligned}
 \det K_0&=1134927410069241856,\\
 [\mathrm{adj}\ K_0]_{\ell,r\ \mathrm{block}}
  &=\begin{pmatrix}
    514481177451823104 & 3980856487051264\\
    3980856487051264 & 170534443552866304
   \end{pmatrix},\\
 r_W&=\frac{2643498741069}{4329404487874},\qquad
 c(0)=\frac{7592881178}{2164702243937}.
 \end{aligned}                                                             \tag{10}
\]
The source after rotating the B side is \(e_\ell+e_r W^\dagger\) in operator notation. Thus the response loses \(c(0)(2-W-W^\dagger)\) relative to \(r_W\). Restoring units, the complete second coefficient including the scalar is
\[
 \boxed{\displaystyle
 {\cal H}_{\rm eff}^{[2]}=\frac{t^2}{J}
 \left[-N(2/3+r_W)I+\frac1{12}\sum_v(1-G_v)
                          +3c(0)\sum_p(1-Q_p)\right].}                    \tag{11}
\]
This is the exact reduced-inverse expression \(-P{\cal V}({\cal H}_0|_{P^\perp})^{-1}{\cal V}P\) with the inverse extended by zero. \(K=2\) counts the common source strength t only. The shortest magnetic return uses ten moves if the resonant exchanges are also counted. The latter are order J in the microscopic parent. No nested perturbative limit implements (4) or (9).

[Independent calculation](results/phys17_independent.log). Starting from bare amplitudes in \(\mathbb Z[\omega]\), a graph traversal checks the phases of all 135 edges including sources. Multiplying the physical inverse column by the original occupied matrix clears its determinant on every one of \(8\cdot3^4=648\) inputs. The three phases occur 216 times each. The 16 electric responses agree as well.


<a id="data"></a>

## 4. The curvature test, its minimum and the exact symmetry

An electric change fixes each \(B_p\). At corner 1 it sends \(W_p\) to \(W_p^\dagger\), and at the other corners it preserves \(W_p\). Hence all \(G_v\) commute with each Q. Fix the signs. Diagonal neighbors touch on identical axes. Horizontal neighbors have two opposite crossing exponents. For q immediately above p,
\[
 W_pW_q=\omega^{abd-c}W_q W_p.
\]
Thus exactly the negative \(B_p\) produce incompatible pairs. In particular the magnetic checks need no separate energy for binary curvature. This algebra and the following cost are inherited from the trit Wen construction and its [earlier three-square calculation](FLAGSHIP_PHYS13.md#exact-gap-of-the-fourth-order-hamiltonian).

Write
\[
 d(W)=2-W-W^\dagger=3(1-Q),\qquad
 \delta=(9-\sqrt{33})/2,\qquad 13/8<\delta<163/100 .
\]
A primitive pair has \(Q_p Q_q Q_p=Q_p/3\) and the reverse relation by the Weyl law. The norm of the sum is \(1+1/\sqrt3\) by the two-projection decomposition. Its discrepancy sum is therefore at least \(3-\sqrt3\). Since \(\prod_p B_p=1\), curved configurations contain two such pairs. Two disjoint pairs cost at least \(2(3-\sqrt3)>\delta\). If they meet, the two outer words of the triple commute. A middle-word orbit of a joint eigenvector has three orthogonal states. Both outer eigenvalues advance by primitive roots. The outer Q's each pin one basis state and the middle Q projects onto the uniform vector. Distinct pins give summed norm at most two. Coincident pins give
\[
 2|0\rangle\langle0|+|+\rangle\langle+|,\qquad
 |+\rangle=(1,1,1)^t/\sqrt3 .
\]
The nonzero eigenvalues sum to three and multiply to \(4/3\). Thus the three discrepancies sum to at least \(\delta\). Taking complete orthonormal bases for the orbits proves the bound in arbitrary multiplicity, also after superposing signs with fixed curvatures. In flat sectors one wrong Q already costs 3 in these units.

For equality put just one negative horizontal edge between an even square and the odd square above it, with parity taken at the southwest corner. On trit sites of odd parity Fourier transform \(X\mapsto Z,\ Z\mapsto X^{-1}\). Even words are diagonal and odd words are translations. From the all-zero trits apply every odd Q except the middle one. The result is nonzero and nonnegative. All applied shifts commute with every even word. This state and its first two translates by the middle word give the coincident pins above. Take amplitudes proportional to \((7-\delta,1,1)\) in that order. Project with all \((1+G_v)/2\). They preserve the Q's and curvature, and permute basis states before averaging, so the vector survives. Denote its normalized version by \(\psi\). Every Q outside the triple passes. We have
\[
 \sum_p\|(1-W_p)\psi\|^2=\delta,\qquad G_v\psi=\psi .
\]
The zero-curvature common kernel is determined in §7. One wrong charge costs \(1/6\) in (11), greater than \(\delta c(0)\). This proves (2). At any fixed compatible volume (2) gives the leading coefficient of the actual gap as \(t\to0\).

### The same threefold constraint in the many-body system

For an occupied center use (7) or the electric frame. Extend each controlled unitary to act as identity on a vacant center and if any neighboring center is occupied. A bounded coloring implements their product \(\mathcal U\) in finite depth. On a legal configuration the occupation controls of every active neighbor are unambiguous. Different allowed square frames commute because shared trits see the same axis. Vertex frames commute with one another. A nonincident vertex flips none of a square's read signs or trits. During a legal change at one center all its neighbors are vacant, so their frame gates are identities on both ends. Thus \(\mathcal U^\dagger{\cal H}\mathcal U\) really has only the W transfers and the G source links left on the legal subspace, including during simultaneous occupation elsewhere.

There is a useful check that the ratio in (3) has symmetry content beyond an isolated transition. In this frame let
\[
  P_p^*=\frac{1+B_{p-\hat y}}2\,\frac{1+B_p}2\,Q_p .
\]
It commutes with every remaining link on the legal subspace by the curvature calculation. Conjugating \(1+(\omega-1)P_p^*\) back by \(\mathcal U\) gives a bounded-support order-three symmetry there. To extend it through illegal configurations one may restrict its action to the absence of violated edges in a fixed neighborhood of its support. Those edge violations are invariant as shown below. Take the neighborhood large enough to include every term meeting the support, its occupation controls and their incident edges. Locally the same commutator then vanishes, independent of violations farther away. Use the identity elsewhere.

Hold this symmetry fixed and vary the two real quadrature amplitudes on a Zeeman line. In the fixed frame the changed line now contains the ratio of its new amplitude to the old one, times the old scalar. Take positive signs and the adjacent square whose word shifts the corresponding orbital eigenvalue k by a primitive step. Commutation with its \(P^*\) requires that ratio to be independent of k. Indeed the two directions of the shift have disjoint entries, and the disputed marker transition is isolated by its two level labels. Both reflection eigenvalues occur. This forces the original relative quadrature strength. In this argument one may use just one occupied center with empty exterior. A marker is never required to see two other ions in a single force.

[Overlap, rank and orbit tests](results/phys17_tori.log) include both seams on \(6\times6,8\times6,8\times10\). They count translation and diagonal constraint ranks separately.

<a id="scalar"></a>

## 5. Scalar comparison on the full set of occupations

In the legal frame each center can be empty or occupied, with adjacent occupations excluded. Replace all data links by identity to get a scalar Hamiltonian \(\mathcal K\). Write \(E_*\) for its dimensionless ground energy. The empty-to-occupied edges are \(-x u_G\) or \(-x u\), extending u by zeros. On a square the real occupied matrix \(S_W(x)\) has **all 63 nonzero words** \((a_0,b_0,c_0)\in\{0,1,2,3\}^3\setminus\{000\}\). These lower-case subscripts denote levels for this paragraph. Its diagonal is 4 times the number of nonzero letters. The off-diagonal entries are the negatives of the following weights, counting each edge once.

| Change with other labels fixed | Weight | Number in A470 |
|---|---:|---:|
| Any \(1\leftrightarrow2\) or \(2\leftrightarrow3\) | 2 | 96 |
| \(30c_0\leftrightarrow01c_0\) | 1 | 4 |
| \(a_0 b_0 0\leftrightarrow a_0 b_0 1\) | \([a_0\ne0]+[b_0\ne0]\) | 15 |
| \(0 b_0 c_0\leftrightarrow1 b_0 c_0\) | x | 15 |
| \(a_0 00\leftrightarrow a_0 33\) | x | 3 |

The last two rows exclude the two edges from vacuum in this table. The 133 occupied edges include 18 weak edges. A469 takes the principal restriction excluding \(a_0 b_0\ne0\), leaving 27 words and 43 edges. In either version \(S_W(0)\) contains (9) as a direct summand.

**Positive cost.** Put \(x_0=1/4,\ m=1/40\). At \(x_0\) the vector \((S_W-mI)^{-1}{\bf1}\) is strictly positive. Scaling the off-diagonal-nonpositive matrix by that diagonal vector on both sides gives positive row sums, proving positive definiteness. A separate [exact elimination](results/phys17_independent.log) verifies every pivot. This also works for any \(0\le x\le x_0\) by the same positive test vector. The inverses, and their positive powers at tilt up to m, are entrywise nonnegative and increasing with x by the inverse identity. \(S_G\) has minimum 2. At \(x=0\) every nonempty center therefore has cost at least m, also for data-valued edges by taking norms componentwise. The zero-energy space is exactly the claimed empty space.

**Illegal sectors.** A violated inter-center edge has both endpoints occupied. Neither can change its occupation number, and their other neighbors must stay vacant unless they too belong to a violation. Conversely an allowed move cannot create a violation. The transfer preserves the center total. In A469 it also preserves \(n_A n_B\), whose violation freezes both A and B against weak moves. The C force may still act there if the neighboring centers are empty. Each center incident on any violation remains occupied. Its local block bounds \(mI\) below, in the sense \(H_i\ge mI\) in units of J. Indeed one can use the **unrestricted** 63-word comparison at \(x_0\) on component norms, with missing edges only increasing the lower estimate. This is valid even if the data at two frozen centers fail to commute. The vertex comparison uses the same electric change of basis at that vertex alone. Remove these centers and their vacant neighbors. The remaining scalar problem is a compression of \(\mathcal K\) fixing removed centers empty. Equivalently bound each remaining hopping by its matrix norm on data and the removed space. Thus illegal sectors cost at least \(E_*+m\). No unphysical negative sector has been discarded.

**Legal sectors.** The positive graph connects through the empty configuration at \(x>0\). In particular C alone connects by the A source, and when A and B are both present A can always be moved to 1 and removed. Let \(\phi>0\) be the normalized scalar ground vector. Replacing each data amplitude by its norm lowers or preserves the energy, so the full energy is at least \(E_*\). On the common data kernel the positive scalar comparison is attained exactly.

### 5.1 A uniform scalar gap

Here is the occupation-interval argument used in [B378](../B/FLAGSHIP_PHYS12.md#gap), with the actual internal weak edges retained. Put \(S_i=S_W(x)\) or \(S_G\), and \(u_i=u\) or \(u_G\). For \(j=0,1,2\) define
\[
 b_j(i)= j!\ u_i^t(S_i-m I)^{-1-j}u_i,\qquad
 r_i(x)=u_i^t S_i^{-1}u_i,\qquad h_i(x)=u_i^t S_i^{-2}u_i .
\]
The following are rational upper bounds in **millionths** at \(x_0\). Equations (10) and (11) use the zero-source value \(r_W(0)\).

| Center | \(10^6 r_i\) | \(10^6 h_i\) | \(10^6 b_0\) | \(10^6 b_1\) | \(10^6 b_2\) |
|---|---:|---:|---:|---:|---:|
| W, A470 | 616387 | 509643 | 629618 | 549731 | 1714789 |
| W, A469 | 610993 | 492854 | 623773 | 530358 | 1600640 |
| G | 666667 | 277778 | 673694 | 284380 | 268991 |

For G the exact untilted numbers are \(2/3,5/18\). The bounds follow by repeated rational solves in the table of words. [Certificate](scripts/phys17_uniform.py) · [values](results/phys17_uniform.log).

Expand the scalar empty-to-empty imaginary-time amplitude on a finite interval in the sources entering or leaving each center. A maximal occupied interval of length l has integrated internal weight \(x^2 u_i^t e^{-lS_i}u_i\) per unit start and length. Its internal path in the real basis is a positive mark, by the nonpositive off-diagonal entries. This also gives the distribution at a cut inside the interval. Intervals on equal or neighboring centers cannot overlap. These are all constraints between intervals. Sorting the starts gives the usual ordered integral, or use a factorial for unordered intervals. The normalized factorial density of any specified distinct intervals is bounded by the product of their free weights, since inserting them can only restrict the remaining integral.

Take two independent copies. Connect overlapping incompatible intervals of different copies. The two colors may be swapped on each connected component, preserving weight. For the covariance of two diagonal observables at cuts T apart use half the expectation of the product of the copy differences. Swap the components meeting the first cut. The covariance therefore requires a component joining both cuts. On a simple path joining the cuts the sum of interval lengths is at least T. Pay \(e^{-mT}\) by tilting each free weight by \(e^{ml}\). There are two first colors, then every color is forced. The first start has range at most its length. The next start after a length l has range \(l+r\) for length r. The continuation integral on \(1+r\) is bounded by
\[
 x^2\sum_{j\in N[i]}\{ b_1(j)+b_2(j)+l[b_0(j)+b_1(j)]\},
\]
where \(N[i]\) is the closed neighborhood of the current center. Counts of W and G are \((5,4)\) at W and \((4,1)\) at G. Both coefficients are below \(17/20\), using the table. Thus the path sum is bounded by a finite volume-dependent constant times \(e^{-mT}\), uniformly in the length of the end caps.

Send the caps to infinity at fixed volume. The empty vector overlaps the positive ground state. For any real first excited vector divide its components by \(\phi\) to get a bounded diagonal observable in this finite volume. Its ground autocorrelation gives exactly the first excitation exponent. Hence the scalar gap is at least \(m\). This argument does not require a size-independent bound on the observable. At \(x=0\) use the separate occupation cost.


### 5.2 Amplitudes at fixed exterior

For a center i and an exterior y with its neighbors empty let \(\phi_0(y)\) denote the amplitude when i is also empty and \(\Phi(y)\) its column when occupied. Put \(v_i=xu_i,\ \lambda_i=x^2\sum_{j\in N[i]} r_j(x)\). Entrywise,
\[
 (S_i+\lambda_i I)^{-1}v_i\,\phi_0(y)
 \ \le\ \Phi(y)\ \le\ S_i^{-1}v_i\,\phi_0(y),\qquad
                \lambda_i<9/25 .                                          \tag{12}
\]
In particular \(S_W\) here includes the last two rows of the occupied table. To prove (12) compress the exterior to \(N[i]\) vacant and subtract \(E_*\), obtaining \(B\ge0\) with nonpositive off-diagonal entries. On internal and exterior tensor factors the equations read
\[
 (S_i+B)\Phi=v_i\phi_0,\qquad
 B\phi_0=v_i^t\Phi+\text{sources into vacant neighbors able to be excited}.
\]
The last right side is entrywise nonnegative. The inverse of \(S_i+B\) is entrywise nonnegative by the semigroup integral. Apply the sum to \(S_i^{-1}v_i\phi_0\) to obtain the upper estimate. At the same empty configuration use the upper estimate for each available neighbor. This gives \(B\phi_0\le\lambda_i\phi_0\), proving the lower estimate by the same comparison. The bound on \(\lambda_i\) uses \(r_W(x)<617/1000\) and \(r_G=2/3\).

For the probability law \(\pi=\phi^2\), summing the upper estimate gives \(\Pr(i\ {\rm occupied})\le x^2 h_i\). More precisely at every fixed exterior the conditional occupied to empty odds are at most \(x^2 h_i\), also if i is blocked. The same holds after fixing only some other centers vacant. The union of closed neighborhoods of three successive vertical squares has eleven square and eight vertex centers. For the event D that they are vacant,
\[
 \pi(D)\ \ge\ (1+51/1600)^{-11}(1+5/288)^{-8} > 616/1000 .               \tag{13}
\]
The bound uses the chain rule and \(h_W<51/100\). It also holds for a vertical pair or a single neighborhood of either type.

<a id="gap"></a>

## 6. The microscopic gap

Write any normalized legal vector as \(\phi(y)F(y)\), where y now specifies the entire marker configuration and F takes values in the data space. For an edge \(y\to z\) with negative Hamiltonian block \(-h_{zy}U_{zy}\), \(h_{zy}>0\), count the edge just once. The scalar eigenvector equation gives
\[
 {\cal E}=\langle {\cal H}/J\rangle-E_*=
  \sum_{\{y,z\}}h_{zy}\phi(z)\phi(y)
                   \|F(z)-U_{zy}F(y)\|^2
     \ \ge\ m\,\mathrm{Var}_{\pi}\|F\| .                                  \tag{14}
\]
For the inequality apply the reverse triangle inequality and the scalar gap.

### Lower bound

At center i and fixed exterior with \(N[i]\) vacant in y, retain just the edges joining the two sources through the 24 states of (9), or the three electric states. Ignore all edges to other occupied states. Rotate the B side of the retained graph by W, so the four transfers become ordinary scalar edges. Equivalently the two terminal values are \(F(y)\) and \(W^\dagger F(y)\). For an electric center use \(F(y)\) and \(G F(y)\). Write \(K_i=K_0\) or \(S_G\) for the retained real matrix. Lower each occupied amplitude divided by \(\phi(y)\) to the corresponding entry of
\[
 q=x(K_i+\lambda_i I)^{-1}(e_\ell+e_r).
\]
This follows from (12) since deleting the extra states and their negative edges can only reduce the positive inverse on this component. For example the omitted amplitudes move to the right side of the restricted equations with positive signs. Both ends are retained.

The resulting internal conductances divided by \(\phi(y)^2\) are \(-K_{ij}q_i q_j\) in local row notation, and the two terminal conductances are \(xq_\ell,xq_r\). The internal Dirichlet matrix is \(\mathrm{diag}(q)(K_i+\lambda_i I)\mathrm{diag}(q)\). Eliminating the internal vectors gives a two-terminal matrix with zero row sums and off-diagonal \(-x^2[(K_i+\lambda_i I)^{-1}]_{\ell r}\). Thus the retained part of (14) is at least
\[
 \pi(y)x^2 c_i(\lambda_i)\|(1-U_i)F(y)\|^2,\qquad
 \begin{cases}
 U_i=W_p,\quad c_i(z)=c(z),\\
 U_i=G_v,\quad c_i(z)=2/[(4+z)((4+z)^2-4)] .
 \end{cases}                                                              \tag{15}
\]
Distinct center and exterior choices use disjoint sets of edges. Both coefficients exceed \(11/10000\), by monotonicity and evaluation at \(9/25\). For the closer W test the value there is
\[
 \frac{1097612905160301097746009281890819549560546875}
      {990383680914965156539620603521155804401865270502}.
\]

Suppose \({\cal E}\le x^2/1000\). The nonnegative function \(g=\|F\|\) has second moment one and variance \(\nu\le1/400\). With \(p=\pi(D)\) in (13), centering the indicator and using Cauchy–Schwarz gives
\[
 \|\mathbf1_D g\|_{L^2(\pi)}
 \ \ge\ p^{-1/2}{\mathbb E}_\pi[\mathbf1_D g]
 \ \ge\ \sqrt{p(1-\nu)}-\sqrt{(1-p)\nu}
 \ >\ 783/1000-32/1000>3/4 .
\]
The bound applies separately at each required event.

First decompose by binary curvatures, which commute with all frame links. For two overlapping incompatible pairs retain the three squares in (15) when their common vacancy event holds. The discrepancy is at least \(\delta\) times \(\|F(y)\|^2\) pointwise. For two disjoint pairs use the individual pair events, with two costs \(3-\sqrt3\). These may refer to different exteriors without reusing any edge. In a flat sector all Q's commute with the links, and a failed Q gives discrepancy 3. With all Q's satisfied the W links are identity, so one can decompose by G and a failed charge gives 4. Each case contradicts the hypothesis since
\[
              \frac{11}{10000}\ \frac{13}{8}\ (3/4)^2>\frac1{1000}.
\]
On the common kernel the gas gap is at least \(m>x^2/1000\), and the illegal sectors were already separated. This proves the strict lower bound and equality of the lowest energies given the kernel in §7.

### Upper bound with a local relaxation of the trial state

Use the normalized curved vector \(\psi\) of §4. Its three special squares are the only ones on which a W can change it. A constant F would pay for an abrupt jump at the A–B transfer. We can lower this cost by spreading the change over the two precessions.

Let \(D=K_0^{-1}\) just in this paragraph. For an occupied word i of (9), put
\[
 h_i'=\begin{cases}
 D_{ir}/(D_{i\ell}+D_{ir})&\text{on A},\\
 D_{i\ell}/(D_{i\ell}+D_{ir})&\text{on B}.
 \end{cases}
\]
Put \(h_i'=0\) on every other word, including vacuum. For a square p with word i define the contraction
\[
 V_{p,i}=1-h_i'+h_i' W_p^{\epsilon_i},
 \qquad \epsilon_i=-1\ \text{on A},\quad +1\ \text{on B}.
\]
Outside (9) use identity. Take \(F(y)=\prod_p V_{p,i(y)}\psi\) before normalization. All nonidentity factors for a given configuration commute, including their adjoints, because side neighbors exclude one another. It remains in the same curved sector. Since \(1-V^\dagger V=h_i'(1-h_i')d(W_p)\) and the occupation probability is at most \(51/1600\), the squared norm is at least
\[
        1-\frac{51}{1600}\frac{\delta}{4}.
\]
Indeed sum the single-factor losses using commuting positive contractions. Electric edges cost zero since an enabled vertex has all incident squares empty and \(G_v\psi=\psi\).

On any hopping edge of a square the other factors are the same on both ends, commute with W when needed and can be dropped for an upper bound. For \(i\leftrightarrow j\) the norm discrepancy is at most \(|b_{ij}|\|(1-W_p)\psi\|\), with
\[
 b_{ij}=\begin{cases}
     1-h_i'-h_j'&\text{on a transfer from A to B},\\
     h_i'-h_j'&\text{on every other edge}.
 \end{cases}
\]
For a transfer subtract \(W_p V_{p,i}\) from \(V_{p,j}\). Otherwise the two nonidentity factors use the same exponent, or at least one is identity. This includes the extra weak edges in A470.

Let \(a=S_W(x_0)^{-1}u\) and let \(w_{ij}\) be the scalar occupied hopping magnitude at \(x_0\). Bound all scalar amplitudes at fixed exterior by (12) and sum the empty exterior weights, which total at most one for each center. The two source edges give the first two terms in
\[
 {\cal P}=a_\ell(h_\ell')^2+a_r(h_r')^2+
                \sum_{\{i,j\}\ {\rm occupied}} w_{ij}a_i a_j b_{ij}^2
           <4261/10^6.                                                     \tag{16}
\]
This is a finite rational sum over the table in §5, with 133 terms after the sources in A470 and 43 in A469. [Direct sum](scripts/phys17_uniform.py) · [independent Laurent polynomial subtraction](scripts/phys17_independent.py). Replacing \(x_0\) by zero gives exactly \(c(0)\). Thus the difference-form numerator above \(E_*\) for this trial vector is at most \(x^2\delta{\cal P}\). It is orthogonal to the entire ground space by curvature. Since \(\delta<163/100\),
\[
 \Delta/J\ \le\ x^2\frac{\delta{\cal P}}{1-(51/1600)\delta/4}
              <x^2/140 .
\]
This proves (1) with no expansion in the number of simultaneously active centers. The [independent calculation](results/phys17_independent.log) also carries the unrounded rational responses through both comparisons. For A470 the assumption \({\cal E}\le 1000x^2/10^6\) would force a defect cost above \(1016x^2/10^6\). This is the contradiction margin at the assumed threshold. The normalized trial costs less than \(7036x^2/10^6\).


<a id="category"></a>

## 7. Which double occurs

### A change of local coordinates on the data kernel

Use the Fourier transform from §4. Odd squares are vertices of a rotated graph and even squares are its faces. Each original trit site is a rotated edge. On the two colors, suppressing sign factors, the four powers in the odd X word are \((-,+,+,-)\) and those of the even Z word are \((+,+,-,-)\). Orient every edge out of the odd square at which the shift is positive. Then the even-face walk traverses the first two edges forward and the last two backward. Both words have the four additional factors \((a,1,c,ab)\). Inversion is unchanged by the Fourier transform.

The common kernel forces every \(B_p=1\) by §4. On each odd square introduce a uniform ancilla \(\eta=\pm1\), and change the four perimeter signs and the ancilla to the pinned product \(abcd\) and four spokes
\[
  (\ell_0,\ell_1,\ell_2,\ell_3)=\eta(1,a,ac,acd).
\]
Every original edge sign belongs to precisely one odd square. This is reversible even before pinning. With positive product, consecutive spoke products give the perimeter signs, and \(\ell_1\ell_j\) gives the four word factors. The ancilla condition is invariance under reversal of the four spokes together.

For each directed rotated edge with trit u and initial and final spokes \(l,h\), permute the 12 basis vectors according to
\[
 (u,l,h)\longmapsto ((lu,lh),l),\qquad
 (j,s)(k,b)=(j+sk,sb),\quad j,k\in\mathbb F_3.                         \tag{17}
\]
The six affine permutations of the trit are \(S_3\). The last l in (17) is spare.

* The electric change at the edge negates u and both incident spokes. At a reference corner the literal lift also reverses **all four** spokes at that odd square because the input \(\eta\) is held fixed. Multiplying by the imposed simultaneous reversal removes this extra operation. The resulting change fixes the group label and flips the spare. The spares are therefore uniform.
* Reversing all spokes of one odd square acts by the reflection \((0,-1)\) on the left for outgoing edges and its inverse on the right for incoming ones, up to spare flips. The odd shift adds l to outgoing trits and \(-h\) to incoming ones up to a common generator inversion. Its invariant space is exactly the one for translation \((1,1)\) at that vertex. Together these generate the ordinary vertex invariance.
* The binary face product is the sign of the group holonomy. Traverse an even face beginning with initial spoke \(l_0\). The translation is
  \[
       l_0(u_0+a u_1-ac u_2-acd u_3)
       =l_0a(a u_0+u_1-c u_2-ab u_3)
       \quad (abcd=1).
  \]
  Thus the even Q condition gives exactly the remaining flatness equation.

The steps reverse and introduce no phase on the group multiplications or on gauge transformations. They work with nontrivial periods. The [face and orbit check](results/phys17_category.log) tests 20,736 assignments, 3,456 for each holonomy. The torus ground states are simultaneous conjugacy orbits of commuting pairs. There are 18 pairs and 8 orbits, split \(5,1,1,1\) by the two sign periods. The reference-spoke change is checked on [128 cases](results/phys17_tori.log). The group edge is a grouping of basis indices in a proof. It requires no physical ion with six levels.

### A uniform path, including the periodic limit

Use the positive operator
\[
 {\cal D}=\sum_p d(W_p)+2\sum_v(1-G_v).
\]
It has gap \(\delta\) by §4. Interpolate the controlled frame gates by local logarithms in a bounded coloring. In that frame add \(J{\cal D}\) continuously from zero. It annihilates the exact ground space and cannot decrease the gap. Keep this term and reduce x to zero. At each x the legal data kernel is invariant under all links. Its gas gap is at least \(mJ\). On the orthogonal legal complement use the scalar lower bound plus \(J\delta\). The illegal complement stays above \(J(E_*+m)\) by positivity of the added term and §5. Legal status only depends on marker occupations. At zero source the rotated excitation Hamiltonian and simple marker pins are both positive with the entire empty space as kernel and uniform gaps. Interpolate them convexly, retaining the data penalty.

Pad by product states and apply the local permutations, Fourier transforms and reference correction above. The resulting positive data checks with pins and the group double projectors with the final pins have identical kernels. A convex interpolation is bounded below on their common orthogonal complement by the lesser endpoint gap. The group end has gap at least one in projector units by the commuting projections of [Kitaev](../NOV/refs/quant-ph_9707021.txt). All these additional checks occur solely on the equivalence path.

For each fixed \(x>0\) the path has bounded local dimension and coordination, uniform finite range, bounded local interactions and piecewise bounded local derivatives. Smooth the joins. The ground band has constant rank eight, zero width and a uniform gap by the explicit estimates. These are sufficient for finite-volume local spectral flow [Bachmann, Michalakis, Nachtergaele and Sims, §§2–5](refs/r3_1102.0842.txt). For clarity the passage to infinite volume uses the following periodic version of their locality argument, incorporating [REF21's observation on moving seams](../REF21/REFEREE_B451.md).

Take centered tori along multiples of a fixed coloring period. Use a common filter gap below the path minimum and the native torus distance. Uniform quadratic ball growth and the finite interaction bounds give common Lieb–Robinson bounds. Ordinary evolution of a fixed observable over a bounded time interval converges uniformly along the path, by Duhamel comparison with the interactions in a large ball and the exponential off-cone bound. Each filtered local derivative then converges by first truncating the time integral and using the integrable filter tail. Localize these filtered terms by differences of conditional expectations on successive balls. Splitting the time integral at a small constant times the radius bounds the shell norms by a uniform faster-than-power tail, using the exponential estimate inside that time and the filter decay outside it. Polynomial volume factors preserve summability. The spectral-flow Lieb–Robinson estimate now allows the flow of a fixed observable to be approximated uniformly by terms inside a large fixed ball. Those local terms converge. Running the same construction backward gives mutually inverse quasi-local automorphisms carrying the weak limits of the periodic ground states. This reasoning needs no open-boundary gap and treats seams in the graph on which the dynamics actually run.

Consequently the model has the phase of the ordinary double in the local gapped-path sense. The category follows from (17), the path and the untwisted double ribbon construction. The three classes have centralizers \(S_3,C_2,C_3\), giving dimensions \(1,1,2;\ 3,3;\ 2,2,2\) and global dimension 36. Separately the frozen verifier reports **PROVED NFR** for [C225's braided data](../C/results/r14/ds3.spec.json), 116 fusion entries, 2,623 F entries and 101 R entries. [Receipt](results/phys17_category.log). This consistency test alone would not identify the microscopic category. No new order or escape from integrality is claimed.


<a id="release"></a>

## 8. Removing every blockade at sufficiently small drive

**Additional result for the same bonds (A472).** A470 has a special advantage at zero drive. The C force annihilates the empty square even if every kinetic projector is replaced by identity. This permits a microscopic weak-drive theorem for the **literal one- and two-ion Hamiltonian**. Its sufficient interval is extremely small. The physical interval in (1) still requires ideal blockade.

In A470 replace every \(D_i\) in (5) by
\[
                D_i(\rho)=(1-\rho)D_i+\rho I,\qquad 0\le\rho\le1.
\]
Only the comparison path uses intermediate values. At \(\rho=1\) there are no occupation tests at all on the transitions beyond the displayed ordinary two-ion forces, and no extra interaction. Keep the same four strengths. Write L for the side length of even square tori in this section. For all sufficiently small fixed \(x=t/J>0\) and all sufficiently large L at that x, **uniformly along this path**,
\[
 \boxed{\quad E_8-E_1=O_x(J L^{-\infty}),\qquad
               E_9-E_8>t^2/(250J).\quad}                                \tag{18}
\]
Here \(L^{-\infty}\) means faster than any inverse power with a constant for each power. The second-order operator is exactly (11) throughout. The gapped path therefore gives the same ordinary double. We prove existence of a weak-drive phase with no kinetic constraints. The conservative sufficient radius below gives **no evidence of an order-one operating point** for this endpoint. We do not infer exact eightfold equality at nonzero x there. No radial density tail is included.

The proof has three parts. First separate marker creation from the energy acting entirely on the data. Next use spectral flow on the data alone, where the propagation speed after rescaling is bounded. Finally handle the remaining creation terms at the higher propagation speed of the full system. Keeping enough Taylor coefficients for this last **error estimate** costs no additional physical interactions, orders of selection or scales. The topological energy still appears at order two.

### 8.1 Common fast gap and a local change of basis

Work in units of J. Let \(q_i=\mathbf1_{m_i>0},\ {\cal N}=\sum_i q_i\), and P project onto all \(q_i=0\). Write the Hamiltonian as \(H_f+xV\). At any \(\rho\), \(H_f=\sum_i h_i^0\) conserves **each** \(q_i\), and \(h_i^0\) kills \(q_i=0\). As forms,
\[
                         h_i^0\ge m q_i,\qquad m=1/40 .
\]
For a square condition on the neighboring occupation flags. The C excitation magnitude is at most its value in the 63-state comparison. Take norms on local words, using (3) and (7) or just the norms of the two lines. This proves the inequality by §5 without simultaneous diagonalization of neighboring operators. At a vertex use the triplet bound. Vacuum-to-single-center matrix elements and the entire one-center restriction of \(H_f\) are unchanged. In particular \(-PV H_f^{-1}VP\) with the reduced inverse gives (11) divided by \(Jx^2\), even at \(\rho=1\). This differs from softening a sign selector on a field that acts on the vacuum.

Let D denote the **positive data part** of (11) divided by \(Jx^2\) after scalar subtraction. A finite-depth change of basis, scalar subtraction and division by \(x^2\) give the exact form
\[
 H_{\rm n}=x^{-2}(H_f+T)+D+Y+R_{\rm rem},\qquad
 H_f+T\ge (m/2){\cal N},\qquad TP=PT=0.                                 \tag{19}
\]
Y acts on data alone. All terms have bounded range independent of x, L and \(\rho\). Per cell the norm sums of \(T,Y,R_{\rm rem}\) are respectively \(O(x),O(x),O(x^{17})\). Only the first two vacuum coefficients need evaluation.

Here is the construction and a deliberately loose choice of constants. Use max distance on primitive cells and group terms by anchor, initially one vertex and its northeast square. At step j take the Hermitian Taylor coefficient \(A_{j,a}\) of degree j at anchor a of the current Hamiltonian **before** division by \(x^2\). Let p pin all markers in its support ball to vacuum. Sum the original \(h_i^0\) with centers in that ball to form \(H_a^0\). It commutes with every flag, vanishes on p and is at least \(m(1-p)\). Its reduced inverse is local on the ball enlarged by two cells. Set
\[
 B_{j,a}=(H_a^0|_{1-p})^{-1}(1-p) A_{j,a}p,\qquad
 K_{j,a}= B_{j,a}^\dagger-B_{j,a}.
\]
Use the product of \(e^{x^j K_{j,a}}\) in disjoint color layers for the conjugation \(H\mapsto U^\dagger H U\). At degree j the correction is \(\sum_a[H_f,K_{j,a}]\), with all lower orders unchanged. Regroup each commutator at a. In the global vacuum column contributions from \(h_i^0\) outside the ball vanish, since \(K_{j,a}\) preserves those vacant flags. Inside, the commutator subtracts precisely the off-vacuum part of \(A_{j,a}P\). This uses an inverse on a bounded region, even for noncommuting fast terms.

Thus each corrected coefficient has only a data operator in its vacuum column. Extend that operator by identity on markers and subtract it. The residue annihilates the local marker vacuum on its enlarged support on both sides, since the global vacuum has unrestricted data. At degree one the data term vanishes. At degree two it is the usual reduced-inverse answer. Indeed the first generator satisfies \(K_1 P=-H_f^{-1}VP,\ PK_1P=0\), where \(K_1=\sum_a K_{1,a}\). Compressing \([V,K_1]+\tfrac12[[H_f,K_1],K_1]\) gives \(-PVH_f^{-1}VP\). Any extra degree-two commutator with \(H_f\) from ordering the layers compresses to zero. Repeat the **estimate** to degree 18. Collect the local residues in T, the data coefficients of degrees 3 to 18 after division in Y and the exact Taylor tail in \(R_{\rm rem}\). This is a finite analysis of one Hamiltonian. No high-order term in Y is required to open the gap.

For explicit norm bounds take
\[
 R_0=3,\quad \sigma_0=1,\qquad
 R_j=10^4(R_{j-1}+3)^3,\qquad
 \sigma_j=\frac{\sigma_{j-1}}{10^{18}(R_j+1)^4},\qquad
 M=10^{60}(R_{18}+1)^{10}\sigma_{18}^{-20}.
\]
One sufficient interval for (18) is **\(0<x\le M^{-1000}\)**. This conservative bound is independent of system size. It is too small for an experimental operating point.

* The initial analytic norm on the unit disk is at most \(10^3\) per anchor, using the two directions of (5). Keep each original anchor term under conjugation for Taylor estimates. On \(|x|\le\sigma_j\) its norm is at most \(10^3 2^j\). Indeed for old radius r one needs at most \(25(r+3)^2\) colors for the new generators of radius \(r+2\). The total radius is at most \(R_j\). By Cauchy's bound each \(K_{j,a}\) has norm at most \(80\cdot10^9\sigma_{j-1}^{-j}\). At most \(9(R_j+1)^2\) gates affect one conjugated term. Extending inverse conjugation analytically, the total exponent bounding the norm growth is at most \(2\cdot9(R_j+1)^2\cdot80\cdot10^9(\sigma_j/\sigma_{j-1})^j<1/100\). This closes the induction. Only sums of Taylor coefficients are regrouped, so the analytic estimates can always use the original conjugated anchors.
* At degree j a regrouped coefficient has norm at most \(10^{18}(R_j+1)^2\sigma_{j-1}^{-j}\) by summing the intersecting commutators. Its data part has no larger norm, its residue at most twice that. The analytic tail per anchor before division is at most \(2\cdot10^9\sigma_{18}^{-19} x^{19}\) for \(x\le\sigma_{18}/2\). Consequently \(Mx,Mx,Mx^{17}\) suffice in (19). The range bound \(R_{18}\) also covers the regrouped terms. Sandwiching a residue by failure of its local marker pins costs in form at most its norm times the sum of those failed pins. Hence \(\pm T\le9(R_{18}+1)^2 Mx\,{\cal N}\), proving (19). All estimates are uniform in \(\rho\).
* No large circuit is built in the simulator or in the checker. The [integer exponent test](results/phys17_release.log) bounds the growth of the displayed constants and checks the vacuum-column identities on two noncommuting centers. The all-orders estimates follow from the induction.

### 8.2 Local tests for the reference D

Use \(C=D+{\cal N}\) and \(\Pi=\mathbf1_{C=0}\), with the same argument for D alone when markers are omitted. The reference gap exceeds \(1/180\) by (2). Local sums of any subset of its positive checks have gap at least \(1/250\) above their kernels. To see this, split by binary curvatures. If an incompatible W pair is included, its sum costs at least \((3-\sqrt3)c(0)>1/250\). Otherwise the included Q's commute in that sector, the charge projectors commute with all of them and their positive prices exceed this bound. Pins add independent integers. A globally passing vector satisfies every local term.

At a cell a let \(P_{a,r}\) project onto passing all reference terms anchored at distance at most r. These projections are nested at fixed a. The local gap gives
\[
 \sum_a(1-P_{a,r})\le 250\cdot9(1+r)^2 C.                                 \tag{20}
\]
For \(256\le r\le L/16\), \(O\) supported at radius \(\lfloor r/16\rfloor\), and any normalized \(\Omega\in\Pi\), one has
\[
 \|O P_{a,r}\|=\|O\Omega\|,\qquad
                  \Pi O\Pi=\langle\Omega,O\Omega\rangle\Pi.               \tag{21}
\]
Indeed, both W checks needed for each interior binary flux are present. Adjoin product ancillas. The change (17) then gives all double checks and product pins in the interior, also on vectors entangled with the exterior. Each spoke uses one old square and each permutation just its two incident spokes. The reference adjustment uses the same two stars. A collar of eight cells covers these gates and the needed neighboring checks. A rectangle along the rotated axes containing the transformed support with a further layer of vertices fits in that interior. For example take rotated half-width \(\lceil r/8\rceil\) in steps \((1,1),(1,-1)\), adding two layers for the outer rectangle. The double has identical reduced states on such nested rectangles by [Cui et al., Thm 3.1](../C/references/r18_1908.02829.txt). Ancillary pins factor out. Applying this first to \(O^\dagger O\), then by polarization, proves (21). This argument supplies the local input even though D need not be commuting away from flat flux.


### 8.3 Two spectral flows with different velocities

We give the estimates since applying a stability theorem to (11) alone would leave the full-system question unanswered. The local column method follows [A395 §6](FLAGSHIP_PHYS11.md#6-arbitrary-weak-spin-perturbations). All gaps in this subsection are in rescaled units.

First consider \(D+sY\) on data alone. After that path is controlled, take \(x^{-2}(H_f+T)+D+Y+sR_{\rm rem}\) on the full system. Both parameters run from zero to one. For either path work initially on a segment with gap at least \(1/300\) above the eight lowest states. For the first path let \(v=1,\epsilon=Mx\), for the second \(v=x^{-2},\epsilon=Mx^{17}\). The Hamiltonian per anchor has norm at most \(M^2v\), its derivative per anchor at most \(\epsilon\), both of radius at most \(R_{18}\). Scalars in the Hamiltonian are immaterial.

Use an even smooth frequency filter h with \(h(0)=1\) supported in \([-10^{-3},10^{-3}]\) and nonnegative time density. Define
\[
 {\cal F}_H=h({\rm ad}_H),\qquad
 {\cal Q}_H=\frac{1-h({\rm ad}_H)}{i\,{\rm ad}_H}
\]
with quotient zero at zero. If \(U'=-i{\cal Q}_H(H')U\), \(U(0)=I\), then
\[
                 (U^\dagger H U)'=\sum_a U^\dagger{\cal F}_H(H'_a)U.      \tag{22}
\]
The off-band entries of the generator give parallel transport of the spectral projector since h vanishes at all separating frequencies. Hence each summand commutes with the initial band projector. Equivalently this follows by differentiating the finite-dimensional spectral projection on a contour enclosing the band. During the second flow pull these summands further back by the first flow on data, ending at the same reference \(\Pi\). Below we justify that the band at the start of the second path is exactly the transported first one tensored with empty markers.

The pulled terms \(O_a\) satisfy the uniform locality estimates
\[
 \|O_a\|\le\epsilon,\qquad
 \|O_a-\mathbb E_{a,r}O_a\|\le M^{60}x(1+r)^{-4},\qquad
 \|O_a-\mathbb E_{a,r}O_a\|=O_x((1+r)^{-\infty}).                          \tag{23}
\]
The map \(\mathbb E_{a,r}\) is partial trace outside the radius-r ball with normalized identity reinserted.

1. Put \(w=10^{-3}\). Convolve the indicator of \([-w/8,w/8]\) with sixteen probability boxes of half-width \(w/64\) and a smooth even probability bump of radius \(w/16\). Autocorrelate that function and normalize at zero. The time density is proportional to the squared Fourier modulus. Its kth absolute moment is at most \(4(64/w)^k\) up to order 32 by differentiating distinct boxes, using the initial norm \(\sqrt{w}/2\), the final lower norm \(\sqrt{w}/4\) by the integral and support, Plancherel and interpolation. The time kernel for \({\cal Q}\) is a primitive of the difference of a point mass and this density up to sign. Its kth absolute moment is bounded by the next moment divided by \(k+1\). Both have all higher absolute moments finite.
2. For ordinary propagation of a probe of radius \(R_{18}\) the conditional expectation error divided by its norm is at most
   \[
       \min\big(2,\ 2M^3\exp[M^7 v |t|-(r-R_{18})/(2R_{18})]\big).
   \]
   Indeed iterate the commutator bound with matrix \(K_{ij}=\sum_{Z\ni i,j}\|\Phi_Z\|\) for the interactions. Its weighted row sum times two with weight \(e^{d/(2R_{18})}\) is bounded by \(2e\cdot9^2(R_{18}+1)^4 M^2v<M^7v\). The two area factors count centers meeting a cell and cells in a term. Sum paths from the probe to the exterior and twirl exterior unitaries. The source size is at most \(M^3\).
3. Localize first at radius \(\lceil M^{10}(1+v|t|)\rceil\), then telescope at increments \(2R_{18}\). Subsequent norms cost at most \(e^{-j}\) at increment j, in probe units. Integrating this common majorant against either kernel gives a sum of ball terms with kth moment in \(1+\mathrm{radius}\) at most
   \[
                    M^{5+10k}\epsilon v^k,\qquad 0\le k\le8 .
   \]
   The estimate follows by expanding the radius bound, using \(\sum_{j\ge0} j^k e^{-j}\le 2^{k+1}k!\) and the filter moments. For each fixed x all higher moments are finite too.
4. For the parameter flow use the same commutator series with weight \((1+d)^4\). The row sum is at most \(9^2\,16 M^{85}\epsilon v^8\) by the eighth moment. In both applications this is bounded by \(M^{87}x\). In the second the factor is \(x^{17}x^{-16}=x\), which explains the Taylor cutoff. The integrated row sum including both pulls is below \(1/10\). For a filtered derivative, discard radii above \(r/2\) at twice the tail cost using its fourth moment. On the other radii b the pullback error per norm is at most \(2e^{1/5}9(1+b)^2\,16/(1+r)^4\) by the weighted path sum. The second and fourth moments give (23), since \(\epsilon v^4\le Mx\) in both cases. Repeating with arbitrarily high weights gives the final estimate at each fixed x. All bounds hold for time-dependent generators using the common majorants.

For completeness, translate (23) into an energy estimate. Center every pulled term by subtracting its expectation in \(\Omega\), and denote the result by \(Z_a\). At scale proportional to L use (21), the superpolynomial tail and \([Z_a,\Pi]=0\) to obtain \(\|Z_a\Pi\|\le e_L=O_x(L^{-\infty})\). At smaller r truncate to radius \(\lfloor r/16\rfloor\) and use the first part of (21) to get
\[
                    \|Z_aP_{a,r}\|\le e_L+2\cdot16^4 M^{60}x r^{-4}.
\]
Start with \((1-P_{a,256})Z_a(1-P_{a,256})\), then double the radius up to a last radius in \((L/32,L/16]\). Each successive difference is supported on the larger failure subspace and costs at most twice the preceding column bound by nesting. The initial sandwich has norm at most \(2\epsilon\). Sum in form using (20) and the convergent dyadic sum of \(r^{-2}\). The parts proportional to \(e_L\) cost at most \(O(L^2\log L)e_L\) in norm, and the unsandwiched residual at the largest scale uses the original faster-than-power tail. Integrating (22) therefore costs apart from a scalar at most
\[
                \pm\left(M^{70}x C+ O_x(L^{-\infty})I\right)              \tag{24}
\]
as two form inequalities, with \(C=D\) for the first path. All constants in the volume tails are uniform along the gapped path segments and over \(\rho\).

### 8.4 Closing both gaps

The reference data gap exceeds \(1/180\). For the first path (24) gives band width \(O_x(L^{-\infty})\) and gap at least \((1-M^{70}x)/180-O_x(L^{-\infty})\) by min–max. This improves the bootstrap gap and proves the bound on the whole segment by continuity. Let \(U_1\) be the endpoint data transport.

At the start of the second path, the marker vacuum is exactly reducing. On its complement the positive fast term in (19) contributes at least \(m/(2x^2)\) per occupied center and \(D+Y\) is bounded below by its own ground energy. This proves the asserted band identification. Under \(U_1\) the fast lower bound is unchanged since \({\cal N}\) is a marker operator. Thus the full starting form pulled to the reference, apart from a scalar, is bounded below by
\[
       \frac{m}{2x^2}{\cal N}+(1-M^{70}x)D-O_x(L^{-\infty})I
\]
and the band on \(\Pi\) has norm \(O_x(L^{-\infty})\) after the same subtraction. Apply (24) for the second flow. We retain at least \(9/10\) of C up to a scalar and a superpolynomial norm error, with superpolynomial band width. For sufficiently large L this gives gap \(>1/250\), improving the bootstrap again. Restoring \(Jx^2\) proves (18). In particular L tends to infinity at fixed x. No uniform interchange of these limits has been used.

The actual path \(\rho\mapsto{\cal H}(\rho)\) has fixed finite range, bounded derivative, uniform gap at each fixed x and bounded local dimension. Apply §7's periodic spectral-flow argument directly to this path. All large-radius rotations above are proof devices only. The endpoint with \(\rho=1\) uses the original pair couplings with **no blockade**. Neither the small sufficient radius nor the finite-source comparison of §6 decides whether this endpoint stays in the phase at \(t=J/4\).


### 8.5 Optional finite repulsion

One can also add \(+\rho J\sum_{i\sim j}m_i m_j\) on the same path. At \(\rho=1\) this is a finite spin-independent density interaction of strength J on each of the 30 inter-center marker pairs. Assign half of every edge to each endpoint in \(h_i^0\). It is nonnegative, preserves every flag, vanishes when the given endpoint is vacant and vanishes identically in every one-center block. It fits the same radius and initial norm bound. Thus (11), (18) and the proof carry over, including the explicit weak-drive radius. [Occupation checks](results/phys17_release.log) cover 4,096 square–square inputs and 256 square–vertex inputs. The argument does not cover uncontrolled long-range forces or densities that couple to levels of S. The translated **sign** contrast and mobile C at zero source in [B465](../B/FLAGSHIP_PHYS17.md) are both absent.

## 9. Scope and reproducibility

[Round 28 literature review](NOVELTY_PHYS.md#round-28--native-transport-in-a-quartet). Lu, Wang and Vishwanath already give the signed data energy up to inversion, and the electric triplet and mixed sources have close internal precedents in B378 and B451. The proposed distinction is the realization of **all three** orientations by coherent pair contacts, together with a C excitation that stays dark in the empty parent, and the two different quantitative conclusions. At \(x=1/4\) the exact degeneracy and gap use the ideal occupation rule. With only pair forces, (18) is a small-x result with an eight-state band. Neither proves an R0 spectrum, instrument-level precision or a gap at a laboratory drive in the fully unblocked model. The principal unresolved question is the size of the interval at zero blockade. No new mathematical category is proposed.

From A, run `zsh scripts/phys17_run.zsh audit` for the offline replay. The wrapper sources `../theory.env` and invokes `"$AUTOTQFT_PYTHON" -B` one job at a time. [Deterministic files](results/phys17_outputs.sha256) include the [vector figure](results/phys17_paths.svg), [contact check](results/phys17_check_contact.log), [window bounds](results/phys17_uniform.log), [independent checker](results/phys17_independent.log), [lattice](results/phys17_tori.log), [category](results/phys17_category.log) and [release estimates](results/phys17_release.log). The checker works by finite tensor identities, exact rational elimination, counting and finite-field ranks. It does not certify the analytic spectral-flow proof by computer. The separate `phys17_gas.py` and `phys17_window.py` retain exploratory unequal-detuning checks. Equations (1)–(19) use the **uniform** detuning, implemented in `phys17_equal.py` and `phys17_uniform.py`. Resource times include the Python process record because Darwin's `time -l` can fail to read the host clock rate after the child exits.

