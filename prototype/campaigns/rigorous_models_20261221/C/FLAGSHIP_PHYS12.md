# How much can one multiplet measure in an S₃ magnet?

**Thread C · Round 22 · C332–C353**  
[Cards](CARDS.md#round-22) · [Prior art](NOVELTY_PHYS.md#round-22--transport-by-multipolar-exchange) · [Literal cell](results/r22/cell.json) · [Independent check](results/r22/independent.txt) · [Serial replay](scripts/r22_replay.sh)

**Result.** I found sharp obstructions to small magnets for the transported ternary plaquette. No new strict-P R0 or R1 magnet or microscopic gap window emerged. The tests use the actual trit condition of [Lu, Wang and Vishwanath, (S48)](references/2608.05294.txt). They concern two ways of using a multiplet and a separate constraint from color conservation.

| Candidate | What fails | Sharp statement |
|---|---|---|
| One ion in additive compass fields, with all data free and a fixed reference level | Even a binary decision on the trit word fails at order two with a singlet and triplet. Adding a direct pair energy still fails to produce the projector | The decision needs degree **5** in physical sites. The projector needs **6**, even allowing a positive denominator. At numerator degree 5 and denominator ratio at most \(\kappa\), the optimal uniform error in the enlarged function class is \(3/(3+4\kappa)\) |
| Four spin-orbital arms around a plaquette, each exchanging with one spin one. A separate detector fixes the vertex charge | Static parity is easy. The two-visit return already distinguishes trit states. For local detectors, retuning all symmetric two-ion arm operators to reproduce the four-corner coefficient cannot repair this | The smallest maximum support for a clean charge detector here is **5**, including with a shared, interacting detector for the literal shifts. A local pair detector requires exactly **3** internal levels just for the static problem |
| SU(N) exchange with a surviving continuous trit rotation | The sum of transported checks breaks every such rotation, even allowing additional terms on up to three trits | The squared commutator bound has sharp factor **4/3** at unit Q strength. The exclusion also holds after the binary projection in §9 |

The first result is independent of smallness bounds on exchange in the occupied multiplet. The second gives an explicit splitting \(t^2/(\sqrt3 U)\) in the six-ion example and a quantitative lower bound for general local detectors. Five-site equality is a mathematical comparison outside P. These statements do not exclude general low-order phases, a rank-one trit subspace inside a different encoding, multiple resonant particles, or transport assisted by changing the detector in the same move.

## 1. Physical screen and target

Put a spin one at each vertex of a square lattice. Use even tori of side at least six. Within a square label the corners \(0,1,2,3\) counterclockwise from southwest. With \(\omega=e^{2\pi i/3}\), set
\[
 Z|j\rangle=\omega^j|j\rangle,\quad X|j\rangle=|j+1\rangle,\quad
 C|j\rangle=|-j\rangle,\quad (U_0,U_1,U_2,U_3)=(Z,X,Z^\dagger,X^\dagger).
\]
All trit arithmetic is modulo three. For binary signs \(a,b,c,d\) on bottom, left, right and top respectively the word, projector and electric change are
\[
 W=Z_0^a X_1 Z_2^{-c}X_3^{-ab},\qquad Q=(1+W+W^\dagger)/3,\qquad
 G_v=C_v\prod_{e\ni v}\mathrm{flip}_e .                                      \tag{1}
\]
The bottom and left signs fit in **one** quartet, the right sign is on another. The unused top sign is free. This is the \(a\)-th power of the word in (S48). Reversing a trit and its adjacent signs leaves Q invariant. The checks above and below a horizontal edge have commutator exponent \(abd-c\) in one orientation. At negative binary flux the exponent is primitive and \(Q_pQ_{p+\hat y}Q_p=Q_p/3\). This incompatibility and dispensing with an explicit binary flux penalty are prior art [B378](../B/FLAGSHIP_PHYS12.md), [Sajith et al. around (20)](../D/litcache/r18/saj.txt) and [NOV 58–59](../NOV/REPORT.md#58--d290-a-compensated-odd-transition-on-four-superconducting-islands). C332 rejects importing the complete B378 array as a new magnet here. A square move would have 16 external marker occupations in its support before the internal tests.

**Two physical trials screened before development.**

* For the direct measurement in §§2–3 use a trit, a quartet carrying the positive-axis signs, and a singlet plus triplet sensor per translation. One reference detuning, four sensor–trit compass bonds and two sensor–sign compass bonds. The two quadratures of a contact can carry the cosine and sine of one spin component. One can also apply an on-site transverse field. With a direct correction C349 permits a pair on each of the 15 unordered pairs of these six data sites, counted with multiplicity before translation. These are tests of the magnetic part alone. No cost-free electric term enters a positive construction. The elementary trials take a detuning, a common exchange, a drive \(t\), and at most one correction strength. The impossibility proof allows arbitrary matrices and strengths on those contacts.
* For the alternating exchange in §§4–8 use four quartet ions around the square, one trit and at most one auxiliary ion at a vertex. In the concrete spin-one charge model there are **two** instances of one staggered XY ring, **four** two-ion compass bonds (eight products), **15** charge bonds and **six** single-ion terms per translation. The magnitudes are \(U,2U,4U,t\). One can set \(t=U/4\) for a physical scale comparison. No finite-drive spectral inference will be made from this choice. The two rings use the same four ions. Neither has any external sign read. Every charge interaction is a field or a pair.

**Platform.** A candidate spin implementation uses four hyperfine levels of \(^{171}\mathrm{Yb}^+\) and three addressed levels on the spin-one sites. The singlet–triplet splitting and single-ion anisotropies are detunings. In an eigenbasis of the clock the cosine is \(1-3S_z^2/2\), the sine is \(\sqrt3 S_z/2\). In the conjugate basis they are the corresponding rotated three-level multipoles. Resolved optical forces on one doublet transition and on the other ion's dipole or quadrupole give each compass product. Equal unit-modulus transition amplitudes in the cyclic representation fix the two quadratures. The cube-root phases are fixed by \(ZX=\omega XZ\). The charge contacts use state-dependent forces in the orbital flip and C eigenbases, with ordinary longitudinal forces on the counting spin. For a square, a resonant four-spin exchange transfers the alternating pattern to its complement. Use the same process between the other pairing of doublets for the second channel. A possible implementation would use resolved four-spin sidebands with alternating raising and lowering selected by the Zeeman gradients. [Katz et al.](references/r19_2209.05691.txt) motivate the multiparticle force. [Paredes–Bloch](references/r22_0711.3796.txt) Fig. 10 and [Dai et al.](references/r22_1602.05709.txt) Fig. 1 give optical-lattice precedents for the staggered resonance. Simultaneous orbital channels, coherent phase selection and cancellation of unintended lower terms are unproved engineering assumptions. Even granting the ideal interactions, the tests below fail.

**What SU(N) supplies.** For nuclear colors of alkaline-earth-like atoms in a Mott regime, color-independent virtual hopping yields a common exchange \(J P_{ij}\), with
\(P_{ij}=\sum_{\alpha,\beta}E_{\alpha\beta}^{(i)}E_{\beta\alpha}^{(j)}\).
The relative amplitudes of matched color transfers follow from symmetry. This removes a calibration that would ordinarily be separate for resolved circuit currents or Rydberg pair channels. The exchange conserves each global color occupation. It does not choose a direction for a trit cycle. For any two sensor states the matrix element of a swap on the partner is one outer product, even after local basis changes and restriction to a triplet. A fixed orbital branch of a corner needs a rank-three unitary. One permutation on that bond fails (C333). A scalar reversal also fails, since \(X|0\rangle\) and \(X^{-1}|0\rangle\) are orthogonal (C334). This is why the main test gives the magnet access to multipolar exchange as well.

## 2. One resonant ion · C347–C351

Read the four commuting corner axes in one square in their eigenbases. Write the powers of \((Z_0,X_1,Z_2,X_3)\) as \(i,j,k,l\) respectively. The six physical inputs are
\[
 x=(i,j,k,l,(a,b),c),\qquad z=ai-ab l,\quad h=-c k,\qquad
 f(x)={\bf1}_{z+j+h=0}.                                                \tag{2}
\]
Here and below the six-site statement uses precisely this grouping. The **degree** of a table is the minimum \(r\) such that it is a sum of functions of at most \(r\) of these sites. Arbitrary functions of the two bits on one quartet cost one. Products have degree at most the sum of degrees. A table summing to zero along each single-site line is orthogonal to all degree-five tables under the counting inner product.

Assume that a single ion of dimension \(d_0\) has one empty state, and that on each input line its occupied Hamiltonian \(M(x)>0\) has entries additive in the six inputs. Its source \(v(x)\) is also additive. This includes arbitrary noncommuting fields **on the ion**, and any choice of the local multipoles diagonal on the data in the stated axes. The data need only be diagonal during this local test. At zero drive all empty words are free. On an isolated square, in the basis empty then occupied, the perturbation can be written to the needed order as
\[
 \begin{pmatrix} -t^2 b(x)&-t v(x)^\dagger\\-t v(x)&M(x)+O(t)\end{pmatrix}.
\]
An irrelevant scalar on the reference has been subtracted. Returning at another center cannot empty this ion if excitations remain at their centers. Thus the exact second-order gain in units of \(t^2\) is
\[
 g=b+v^\dagger M^{-1}v,\qquad
 D=\det M>0,\quad Dg= bD+v^\dagger\operatorname{adj}(M)v .             \tag{3}
\]
The degrees on the right are at most \(d_0-1+\deg b\) and \(d_0\). This bound also holds for a fixed accessible excitation space of dimension \(d_0-1\) with these entries. A varying allowed subspace imposed by blockade does not supply this hypothesis.

1. With one four-level ion and at most single-site shifts \(b\), even separating all good words from all bad ones by a common strict energy cut is impossible. Subtracting the cut times \(D\) gives a degree-four sign test, excluded below. At constant detuning a proposed uniform approximation of \(f\) has error at least \(1/2\).
2. Even with arbitrary **direct pair corrections** \(b\), \(d_0\le4\) gives numerator degree at most five. Exact equality to \(f\) up to scale and offset is impossible. The same conclusion holds at \(d_0=5\) with no pair correction. For a positive denominator ratio \(\kappa=\max D/\min D\) the uniform error in units of the desired good–bad difference is at least \(3/(3+4\kappa)\). If \(mI\le M(x)\) uniformly, one may use \(\kappa\le(\|M\|_{\max}/m)^{d_0-1}\).
3. The determinant also tests a leading split at order \(K=3,4\) or higher (C351). Let \(H(t,x)\) on a fixed \(d_0\)-state ion be analytic with entries additive in the input sites. Suppose a simple lowest branch is isolated at \(t=0\), with lower-order coefficients through \(K-1\) independent of \(x\) after removing any scalar additive fields. Subtract that common Taylor polynomial. The degree of every coefficient of the determinant is at most \(d_0\). The coefficient at \(K\) is exactly the branch coefficient times the positive product of the other unperturbed eigenvalue differences, by factoring the determinant. The latter product is the coefficient of the linear spectral parameter up to sign and has degree at most \(d_0-1\). A scalar pair term first added at order K thus only raises the numerator bound to \(d_0+1\). No resolvent truncation or approximation to the internal couplings is involved.

The conclusion tests a stand-alone local measurement. Sum-of-responses schemes on several ions, hopping that changes a corner basis internally, data-dependent kinetic projection and selection only on an already constrained set of words remain outside this argument.

## 3. Exact cost of the ternary decision

For \(d=4,5\) let \(e_d(\kappa)\) be the infimum of \(\|f-N/D\|_\infty\) over numerators of degree at most d and arbitrary real denominators \(1\le D\le\kappa\), \(\kappa\ge1\). Then
\[
 \boxed{\displaystyle e_4(\kappa)=\frac1{1+\kappa},\qquad
 e_5(\kappa)=\frac3{3+4\kappa}.}                                       \tag{4}
\]
In particular f has degree six and strict sign degree five. The sharpness here is for tables. It does not assert that a determinant can attain the optimizing denominator.

For the lower bounds take a signed table \(w\) orthogonal to all allowed numerators, nonnegative on the good words. Put \(A=\sum f w\), \(B=\sum(1-f)|w|\). Then
\[
 \|f-N/D\|_\infty \ge \frac{\sum D f w}{\sum D|w|}\ge\frac A{A+\kappa B}.
\]
At degree four use \(w=f(x)-f(x|_{c\mapsto-c})\). Its sums over c and each of the four trits vanish separately. Every term on four sites misses at least one of these five inputs. The positive and negative masses are each 144. Its sign on the disagreement set also excludes **any** degree-four strict separator. Equality in (4) for four uses \(D=f+\kappa(1-f)\) and \(N=\kappa/(1+\kappa)\).

For degree five define two integer trit functions \(S(0,1,2)=(0,1,-1)\) and \(B_2(0,1,2)=(2,-1,-1)\). Set
\[
 A_1=S(h) B_2(j) S(z),\qquad
 B_1=S(h) S(j) S(ai) S(-ab l),\qquad w=B_1-A_1 .
\]
Each term has zero sum on every site. For the quartet use the independent coordinates \(a,ab\). On good words \(w\ge0\). At each sign frame \(A=24,\ B=32\). One way to check the sign is to take \(h\ne0\). When \(z=0\) the product in \(B_1\) is nonnegative on the good set. When \(z\ne0\), \(j=0\) gives \(A_1=-2\) there, and the only other possibility is \(j=z\), giving \(A_1=-1\). If \(h=0\), w vanishes.

For the attaining table take \(R=\mathrm{sign}(w)\) when \(w\ne0\) and \(R=B_1/2\) otherwise. With the same D take
\[
 N=D\left(f-\frac{3R}{3+4\kappa}\right).
\]
The two coefficients of \(2(3+4\kappa)N\) are \(6f(1-R)\) and \(8f-6(1-f)R\). Both have zero six-site component. This last finite identity has a short reproducible proof. For each coefficient multiply by one of the 48 products of \(S,B_2\) on the four trits, \(a,b,ab\) on the quartet and c on the final sign, and sum over all \(3^4\cdot8=648\) inputs. Every sum is zero. These products span the tensor product of the centered single-site spaces. Equivalently apply the six commuting single-site centerings successively. [Integer centerings](scripts/r22_margin.py) and [independent product-basis test](scripts/r22_independent.py) implement both proofs. At \(\kappa=1\), the error \(3/7<1/2\) gives a strict separator with cut \(1/2\). [A second integer separator](scripts/r22_degree.py) gives the same decision directly. The earlier \(27/64\) contrast in that test is weaker than (4).

[Exact tables](results/r22/margin_cert.json) · [Counts](results/r22/margin.txt) · [Independent output](results/r22/independent.txt)


## 4. A four-arm multipolar magnet · C335–C339

![A square of spin-orbital ions and the four moments entering one charge](results/r22/geometry.svg)

For each incidence \(i=(p,v)\) of a square and one of its corners put a **single** quartet \(q_i,s_i\), each factor binary. The two spin-orbital coordinates never count as separate sites. Put \(z_i=Z_{s_i},\ x_i=X_{s_i}\). The same letter x denotes a flip eigenvalue in an electric word. Pauli operators on q carry a q subscript. Complement the physical spin at corners 1 and 3 so the two staggered states become \(0000\) and \(1111\). Write
\[
 R_p=\prod_{i\in p}|1\rangle\langle0|_{q_i}+\mathrm{h.c.},\quad
 A_p=\prod_{i\in p}x_i,\quad
 H_\square=\Delta\sum_p\left(1-\frac{R_p+R_p A_p}{2}\right).
\]
There are two ordinary alternating transfers \(\sigma^+\sigma^-\sigma^+\sigma^-+\mathrm{h.c.}\) per physical square. In the second transfer the local raising operator is \(|1,+\rangle\langle0,-|+|1,-\rangle\langle0,+|\), with the signs in the z basis. These are two choices of which two doublets exchange around the same square. Removing either channel leaves two minimizing combinations of \((R_p,A_p)\). Together they select the symmetric alternating state and \(A_p=1\) uniquely in those two labels. Every broken pattern costs \(\Delta\), regardless of the orbitals. In the staggered pair the remaining costs are \(\Delta\) for negative \(A_p\) and \(2\Delta\) for the antisymmetric state at positive \(A_p\). This is C337. A spin Hamiltonian that could realize just one flavor of the ring would already fail here.

With \(c_i=(U_i+U_i^\dagger)/2,\ s_i^{\rm tr}=(U_i-U_i^\dagger)/(2\mathrm i)\) on the incident trit, consider
\[
 F_i=X_{q_i}c_i+Y_{q_i} z_i s_i^{\rm tr},\qquad
 H=H_\square+H_{\rm ch}-t\sum_i F_i .                               \tag{5}
\]
Below use \(s_i^{\rm tr}=s(U_i)\) to avoid confusion with the orbital. Each \(F_i\) squares to one. Its \(0\to1\) amplitude is \(U_i^{z_i}\). Every term is a compass bond between the quartet and **one** trit. The desired vertex charge is \(C_v\prod_{i\ni v} x_i\). All these charges and the square reversals \(A_p\prod_{i\in p}X_{q_i}\) commute with the moves. The individual \(A_p\) need not. The intermediate state can carry negative \(A_p\) at precisely the same cost as positive \(A_p\).

**Static detector.** Use a spin one with \(M_v=1+S_v^z=0,1,2\). Let \(b=(x_1,x_2,x_3,x_4,C_v)\) now index **four different squares meeting v** and the inversion on the trit. Set \(n_r=(1-b_r)/2,\ n=\sum n_r\), and choose
\[
 H_{{\rm ch},v}=U(n-2M_v)^2
 =U\left(\sum n_r+2\sum_{r<s}n_rn_s-4\sum n_r M_v+4M_v^2\right),
 \qquad \Delta=2U .                                                \tag{6}
\]
The operators \(n_r\) are densities in fixed one-ion bases. \(M\) is a shifted longitudinal moment, so \(4UM^2\) is one specified single-ion potential with a quadratic profile. Equivalently use its three level energies \(0,4U,16U\), whose largest difference is \(16U\). The four strengths in §1 are coefficients of the displayed operators, not a bound on that bandwidth. The [literal list](results/r22/cell.json) specifies all instances. The auxiliary is unique at \(M=n/2\) for every good word \(\prod b_r=+1\). Odd n costs at least U. This familiar quadratic reduction passes the static test.

**Failure on the smallest dynamical cluster.** Start with all x positive and \(C=+1\). The even trit plane has orthonormal basis \(|0\rangle,(|1\rangle+|2\rangle)/\sqrt2\). The cosine stays at \(M=0,n=0\). The sine changes one x and C, reaching \(n=2\) with \(M\) still zero. The intermediate costs are \(2U\) and \(6U\). Only a repeat of the same arm returns at second order. The two opposite corners of each axis give, per vertex,
\[
 \frac{t^2}{U}\left[-2I+\frac23\{s(X)^2+s(Z)^2\}\right]_{C=+}
 =\frac{t^2}{U}
 \begin{pmatrix}-5/3&-\sqrt2/6\\-\sqrt2/6&-4/3\end{pmatrix}.       \tag{7}
\]
The two energies differ by \(t^2/(\sqrt3 U)\). This is already a splitting inside the intended unperturbed manifold. It is not the many-body gap.

For any good word the extra penalty in units of \(t^2/(3U)\) over the baseline \(-2t^2/U\) at v is
\(\sum_{i:x_i=C_v} s(U_i)^2\). Indeed the count changes by two exactly for the indicated arms. The all-negative x word with all C positive attains the baseline at every vertex, with two trit states per site. At \(C_v=-1\) at least one x is negative and each selected sine square equals \(3/4\). All odd trit lines are therefore lost at second order. The terms with two or four odd factors in the desired ternary word cannot act within this minimum space at fourth order. There is no third-order return. No claim is made about phases of the remaining even spins.

## 5. How small can a charge detector be? · C340–C343

Consider first a local apparatus at each v, independent of q. In each word \(b=(x_1,x_2,x_3,x_4,C_v)\) let it have a positive matrix \(H_b\) on the auxiliary, acting trivially within each C eigenspace. Its lowest eigenvalue is zero on every good word with unique vector \(g_b\), and strictly positive on every bad word. Write \(\gamma>0\) for a lower bound on all positive energies and \(\Lambda\) for a common upper bound. This allows data-dependent spectra, phases and arbitrarily noncommuting auxiliary matrices. The detector is part of the unperturbed system. It is unchanged when taking \(t\) small. Here \(k\) counts physical sites per detector term, including any auxiliary touched.

**Static thresholds.** A \(d_a\)-dimensional detector built from pairs has matrix entries of degree at most two in b. In fact only scalar parts can have degree two. A determinant of degree below five cannot vanish on the entire good half cube and be positive on the other half, since its sum against \(\prod b_j\) would vanish. Thus \(2d_a\ge5\), sharp at three by (6). If all reads are additive one-ion fields on the central spin, with no data pairs, \(d_a\ge5\). The signed five-cycle Laplacian
\(\sum_j(|j\rangle-b_j|j+1\rangle)(\langle j|-b_j\langle j+1|)\)
attains the latter dimension as a matrix pencil. Its null vector transports by each sign around the cycle and exists only at positive product. This is a dimension comparison outside the four-level limit.

**How many directions can keep the auxiliary fixed?** For a good b let \(b^i\) flip x at i and C. A direction is unchanged if the ground-state ray is the same on *every* edge \(b\leftrightarrow b^i\) in that direction. For \(2\le k\le4\) there can be at most \(k-2\) unchanged directions. Otherwise choose \(k-1\) of them in a set S. Average the detector over the group of these pair changes, keeping \(y=C\prod_{i\in S}x_i\) and the remaining signs r fixed. When \(y=\prod r\) the average has a common zero vector. At the opposite y it is at least \(\gamma I\). But every surviving term that sees y has to contain C and **all** \(k-1\) indicated signs. This uses every site and leaves a scalar coefficient independent of r. The two averages are \(B(r)\pm JI\), so their ordering cannot switch when \(\prod r\) changes. This proves the bound.

As a support statement it is sharp. Use (6) for \(k=2\). For \(k=3,4\) take \(|S|=k-2\), let \(m\) count the minus signs among the \(6-k\) remaining x's, and let a single ion \(T=0,\ldots,6-k\) minimize
\((m-T)^2+[1-y(-1)^T]/2\). The last read touches k sites. This comparison permits arbitrary k-site diagonal products. It makes no claim that such a product is a natural ring or chirality.

**Quantitative loss.** Put \(\rho_b=|g_b\rangle\langle g_b|\) and \(d_i(b)=1-\mathrm{tr}(\rho_b\rho_{b^i})\). For \(k\le4\), averaging \(H_b\) over good and bad words gives the same matrix by the missing fifth character. Thus
\[
 \gamma\le \mathbb E_{b,b'\ {\rm good}}\mathrm{tr}(H_b\rho_{b'})
 \le\Lambda(1-\mathrm{tr}\,\bar\rho^2),\qquad
 \bar\rho=\mathbb E_{b\ {\rm good}}\rho_b .
\]
The 16 good words form a four-cube under \(b\mapsto b^i\). Its unnormalized Laplacian has first positive eigenvalue two by the sign characters. Applying this inequality entrywise to \(\rho_b\), using \(\|\rho_b-\rho_{b^i}\|_2^2=2d_i(b)\) in Hilbert–Schmidt norm, gives
\[
 \sum_{\text{32 undirected edges}}d_i(b)\ge16(1-\mathrm{tr}\,\bar\rho^2).
\]
Each edge meets the \(C=+\) half once. Hence **some even word** has \(\sum_i d_i(b)\ge2\gamma/\Lambda\). Any prescribed even vertex word occurs on the torus. For example, select incident signs and compensate each minus at another vertex of the same square. The other trits can always take the required C values.

For \(k=2\) one can average just the two endpoints of an i-edge. For fixed other signs r and \(y=x_iC\) the average is \(B(r)+JyI\). At the good y this is at least \((\gamma+2Jy)I\) by the wrong-y bound. Evaluate on \(g_b\) to get \(\Lambda d_i(b)/2\ge\gamma+2Jy\). Averaging over r gives mean loss at least \(2\gamma/\Lambda\) **in every direction**.

**Literal shifts.** For a good starting word the even susceptibility is \(1/\Delta\). The odd one is
\[
 \ell_i=\langle g_b|(\Delta+H_{b^i})^{-1}|g_b\rangle,\qquad
 \frac1\Delta-\ell_i\ge
 \frac{\gamma\, d_i(b)}{\Delta(\Delta+\gamma)} .                   \tag{8}
\]
The second-order energy above the scalar return at this vertex is \(t^2\sum_i(\Delta^{-1}-\ell_i)s(U_i)^2\). In the even plane \(s(X)^2\) and \(s(Z)^2\) are \(3/4\) times rank-one projectors whose lines have squared overlap \(1/3\). For nonnegative coefficients \(A,B\) the spread of their linear combination is
\[
 \frac34\sqrt{(A-B)^2+4AB/3}\ge\frac{\sqrt3}{4}(A+B).
\]
Thus at some fixed x the order-two spread is at least
\[
 \boxed{\displaystyle \frac{\sqrt3\,t^2\gamma^2}{2\Lambda\Delta(\Delta+\gamma)}}.       \tag{9}
\]
Fixing the other trits isolates this local spread because the return is a sum of independent local operators at fixed x. The estimate is independent of volume.

## 6. Can stronger odd exchange repair it? · C344

Allow **any** two-ion arm that is off-diagonal in q, commutes with the square reversal and preserves the vertex charge. No requirement of a single Weyl matrix or of equal gains. No other weak terms or order-dependent counterterms in this test. By expanding in \(X_q,Y_q\) the operator must be
\[
 X_q E_i+Y_q O_i .
\]
Here \(E_i,O_i\) are Hermitian on the orbital and trit. \(E_i\) commutes with \(x_i,C_v\) separately and \(O_i\) anticommutes with each separately. This follows by conjugating with \(X_qx_i\) and with \(x_i C_v\). The charge detector is local as in §5. Permit it arbitrary auxiliary dimension. Keep both staggered rings strong.

A clean fourth-order realization requires the second-order compression scalar and the full four-corner interaction proportional to
\[
 \Re\mathcal W_p,\qquad
 \mathcal W_p=\prod_{i\in p}U_i^{z_i},\qquad
 \Re\mathcal W_p=(\mathcal W_p+\mathcal W_p^\dagger)/2              \tag{10}
\]
in the natural identification attaching \(g_b\) to each good label. In fact require agreement only on tests involving at least **three** distinct trits of a square. Arbitrary lower-support fourth-order terms are allowed. A toggle of a trit parity counts as a genuine trit action. For a trit staying even the test is a trace-free functional on that plane. Comparison is on the unperturbed space, before imposing any additional trit check.

**Why only the four different arms matter.** A return needs all q changes at a square to have the same parity. The only fourth-order returns touching three or four vertices of that square visit all four arms once. Any other return, including a folded product of two second-order compressions, uses at most two distinct trits. At fixed x an untouched detector acts on its zero vector. Its trit state inside the assigned C space does not affect any denominator. A neighboring plaquette has at most two of these vertices. Thus these other processes vanish under the tests. All \(4!\) orders of the four different arms have the same denominators \(\Delta,\Delta,\Delta\) in the projected matrix element. Once a detector has been touched, it will never be touched again. Project its final ground bra back through all remaining resolvents, which act on that bra with charge energy zero. This step fails for two visits, precisely the distinction needed here.

**Matching the even and odd matrix elements.** Fix an electric word with all four trits even and \(A_p=1\). The two cat components give the real combination of \(\prod_i(E_i+\mathrm i O_i)\) and \(\prod_i(E_i-\mathrm i O_i)\) with the detector overlaps on the changed legs. Use a nonzero relative coefficient \(a\) for the target after dividing out \(-24/\Delta^3\).

* With no changes, the four trace-free probes identify a simple tensor. Each trace-free even \(E_i\) is \(a_i\) times the trace-free \(c_i\), with real \(a_i\ne0\) and \(\prod a_i=a\). Using trace-free probes on three sites and the trace on the fourth fixes the missing scalar too. Thus \(E_i=a_i c_i\) on each even input block. These scalars may depend on the local orbital eigenvalue.
* Flip the pair \(i,j\), probing the other two trits by trace-free functionals. Write \(\alpha_i=\langle g_{b^i}|g_b\rangle\) at the corresponding vertex. The even-to-odd block of \(O_i\), multiplied by \(\alpha_i\), must be \(a_i r_i\) times the even-to-odd block of \(s(U_i)\) with its orbital flip. This follows again by equality of nonzero simple tensors. All six pairs give \(r_i r_j=1\). A triangle of pairs forces the common ratio to be \(+1\) or \(-1\), even for complex matrix elements. In particular zero overlap kills this attempt.
* These probes can use every even local word needed in §5. Choose the other three incidence signs at the central square to give positive product. Complete the other three vertex words with even parity. Every other square touching the patch has a free leg to repair its product. Outside C labels can be assigned afterwards. If all outside trits are also to be even, the remaining incidence graph is connected and the total sign to repair is positive, so signs on a spanning tree suffice. The first construction needs no global extension theorem.

**The conflict.** A two-visit odd return contains the *full* inverse, even after the projected amplitude has been restored. Necessarily
\[
 \frac{\ell_i}{|\alpha_i|^2}-\frac1\Delta
 \ \ge\ \frac{d_i(b)}{(1-d_i(b))(\Delta+\Lambda)} .                \tag{11}
\]
This follows by separating the ground component of weight \(1-d_i\) from the remaining spectral measure of \(H_{b^i}\). The even-block energy up to scalars is now **negative**
\[
 -t^2\sum_i a_i^2\left(\frac{\ell_i}{|\alpha_i|^2}-\frac1\Delta\right)s(U_i)^2 .
\]
All four signs agree. The same two-projector estimate excludes a scalar. If \(a_{\min}\) is the smallest absolute even factor over the finitely many local choices, convexity of \(d/(1-d)\) gives a spread at some word of at least
\[
 \boxed{\displaystyle
 \frac{\sqrt3\,t^2 a_{\min}^2\gamma}{(2\Lambda-\gamma)(\Delta+\Lambda)}}.             \tag{12}
\]
Thus compensating the ground-state overlap changes the sign of the unwanted anisotropy. The two retunings, restoring a four-arm matrix element and restoring the two-visit susceptibility, cannot coincide. This proof includes direct data pair energies in \(H_b\), on-site fields, anisotropy and arbitrary read matrices consistent with the stated block structure.


## 7. A shared charge detector · C345

One could let neighboring auxiliaries interact, or even abandon diagonalization in x and C away from the ground space. For the **literal** shifts (5) the following stronger result needs neither locality of the auxiliary states nor classical inputs in the excited sector.

Take any positive \(H_{\rm ch}\) independent of q, on all orbitals, trits and any extra ions. Assume its kernel is exactly
\[
 \bigoplus_x |x\rangle\otimes
 \left(\bigotimes_v {\cal T}_v^{\prod_{i\ni v} x_i}\right)
 \otimes |g_x\rangle ,                                               \tag{13}
\]
where \({\cal T}^{\pm}\) are the trit inversion eigenspaces and \(g_x\) is a single normalized auxiliary vector. The auxiliary may be entangled across the lattice. The detector implements charge on all signs, so (13) also applies on words temporarily violating a square product. This last property is important. At zero drive the common kernel with \(H_\square\) restricts to \(A_p=+1\) for all p with all q cats symmetric. Write \(P\) for that kernel projector.

For one move at p the restriction of \(H_0\) to the broken q pattern there is \(\Delta+H_{\rm ch}+\sum_{r\ne p}H_{\square,r}\). The two complementary patterns are orthogonal, remain separate throughout the resolvent and have the same inverse on everything else. Let
\[
 D_p=\Delta^{-1}I-\left(\Delta+H_{\rm ch}
                         +\sum_{r\ne p}H_{\square,r}\right)^{-1}\ge0
\]
on the remaining variables. Its kernel imposes charge and the other square conditions. As before only a repeated arm can return. Since \(F_i^2=1\), the second-order coefficient minus its scalar baseline \(-4N/\Delta\) for N squares is a sum of positive quadratic forms. On each input the two equal cat weights give the two actions \(c_i\pm\mathrm i z_i s(U_i)\). The cosine preserves the kernel in (13) and all other squares, so only
\[
 \sum_{i=(p,v)} P\,s(U_i)z_i D_p z_i s(U_i)\,P                        \tag{14}
\]
remains, with the q factor at p suppressed between the cats. No commutation with \(H_{\rm ch}\) on excited states has been used.

Assume this sum is scalar. Restrict first to all x positive and hence all trits even. On the even plane each \(s(U_i)\) maps a single line into the odd plane. Consequently each term in (14) factors as one of the two rank-one projectors of §5 on v times a positive operator on the remaining trits. Those two projectors and the identity are linearly independent. On each plane take a linear functional equal to one on the identity and zero on both projectors. The tensor product of the functionals kills the sum and takes the scalar to itself. The scalar must vanish. Positivity then forces each return to saturate separately on **every** allowed word.

For any such x, \(s(U_i)\) has a nonzero action on some vector in the prescribed trit plane, for either parity. Acting with the orbital flip and this sine takes the charge labels to the required ones for \(x^i\), denoting a single changed orbital. The auxiliary remains \(g_x\). Equality in (14) and (13) imply \(g_{x^i}\) is the same ray. The words x and \(x^{ij}\), for two legs of one square, are both allowed and share \(x^i\) as the intermediate word. This forces \(g_x=g_{x^{ij}}\) as rays. Pair flips within squares connect all allowed words. There is a common auxiliary ray g on them.

**The local contradiction.** At one vertex v draw four independent uniform signs, one for each incident square. Put each sign on the incidence at v and on the diagonally opposite incidence of that square. All remaining signs are positive. The four opposite trits take the corresponding C parity, the central trit takes the product of the four, and every other trit is even. Choose one fixed state for each trit parity. These words with g are in the kernel. In a second ensemble reverse only the central C value, retaining g. All those states are orthogonal to (13). Yet any four-site reduced density matrix is the same in both ensembles. A term seeing v can read at most three independent signs in addition. This remains true with the entangled auxiliary since g is common. The energies would have to agree, impossible for a positive charge detector with (13).

Thus even an arbitrary collective detector needs support at least five for a scalar return under (5). This also permits arbitrary four-site interactions when proving impossibility. [All marginal counts](results/r22/transport.txt) involve 13 varying sites. There are \(3^4=81\) distinguishing sets at five, one trit at the center plus a choice of one of three copies of each sign. A detector whose intermediate sector is deliberately degenerate, an orbital–auxiliary joint drive, or a detector acting on q is not subject to (13) and this proof.

## 8. Where the support bound is attained · C346

This paragraph is an algebraic sharpness test only. Use the forbidden **five-site** detector
\[
 H_{\rm ch}=\frac{\gamma}{2}\sum_v\left(1-C_v\prod_{i\ni v}x_i\right)
\]
with no auxiliary. It satisfies (13) and commutes with every \(F_i\). It lets us check whether the four-arm construction alone can give the desired magnetic operator. All q costs are exactly those of §4, and no charge energy is paid on a reachable path. On the unperturbed space, with the cats removed, the expansion is
\[
 \boxed{\displaystyle
 H_{\rm eff}^{[2]}=-4Nt^2 I/\Delta,\qquad
 H_{\rm eff}^{[4]}=\frac{t^4}{\Delta^3}\left[-2N I-24\sum_p\Re\mathcal W_p\right] .}     \tag{15}
\]
Orders one and three vanish. The following is the complete connected calculation. With \(V=-\sum F_i\) and \(R=H_0^+\), the fourth-order expression divided by \(t^4\) is
\(-PVRVRVRVP+\{PVR^2VP,PVRVP\}/2\) since \(PVP=0\).

* On one square all 24 different-arm paths run through three broken patterns and return to the complementary staggered pattern. The two initial orientations give the real part. Distinct trits commute within this square. Of the repeated-arm paths, 24 avoid an intermediate ground return and give the identity. The fold contributes \(+16\). This gives \(-8-24\Re\mathcal W_p\) in units of \(\Delta^{-3}\). The [second calculation](scripts/r22_independent.py) uses the actual two rings on the unbroken words and solves the eigenvector recursion in \(\mathbb Q(\omega)\). It gives \(-32\) or \(4\) on the 81 phase assignments.
* Between different squares only two repeated arms can contribute. Of six orderings, four avoid a midpoint return. Their middle denominator is \(2\Delta\). Two are nested and two cross. After the \(+2\) fold the net is \(1-\Re\omega^\nu\), where \(\nu\) is the signed commutator exponent. It vanishes off a common trit or on parallel axes. For X against Z it is \(3/2\) for either direction, independent of orbital eigenvalues and initial q orientations. There are four such pairs per trit, adding \(6N\). Disconnected corrections cancel. This proves (15).

**Which projector is this?** In the z basis the four incidence eigenvalues on p are \(\sigma_{p,v}\). Set \(Q'_p=(1+\mathcal W_p+\mathcal W_p^\dagger)/3\). The two shared trits of neighboring squares give a primitive Weyl pair exactly when
\(\sigma_{p,v}\sigma_{p,w}\sigma_{r,v}\sigma_{r,w}=-1\)
on their common side vw. In that case \(Q'_pQ'_rQ'_p=Q'_p/3\) and
\(2-Q'_p-Q'_r\ge1-1/\sqrt3\), by the norm of two projections. On all positive sides the words commute. These inequalities hold before taking the invariant sector of the binary flips, which preserve the projectors. Hence the positive part of the formal order-four Hamiltonian has gap at least \(36(1-1/\sqrt3)t^4/\Delta^3\) above its kernel. This is a coefficient-level estimate only.

On the common kernel define the binary edge sign as \(\sigma_{p,v}\sigma_{p,w}\). Either adjoining square gives the same answer. The product around every square is one. Every flat binary assignment has exactly two lifts per square, related by the simultaneous reversal \(A_p\). For example in a frame fixing corner 1 the four signs are \((a,1,c,ab)\). The ground condition \(A_p=1\) averages the lifts. The vertex charge becomes \(G_v\) in (1) and \(Q'_p\) becomes Q. This is a local change of coordinates. Compute three ratios and a reference at each square, keep one copy of each common edge by a controlled subtraction and pin the redundant copies. One can equivalently introduce all four edge outputs and use their product constraint as one of the pins. No torus period is fixed.

For completeness, the remaining identification is the [B378 spoke conversion, §6](../B/FLAGSHIP_PHYS12.md) with the [REF17 qualification](../REF17/final_message.md). Odd squares are vertices and even squares faces of a rotated lattice. Fourier transform the trits on the odd sublattice so that one set of words translates and the other measures the oriented sum. Keep the spokes on odd squares. At a rotated edge with initial and final spokes \(r,h\) and trit u replace \((u,r,h)\) by \(((ru,rh),r)\). Reversing both spokes and the trit flips only the spare bit, up to simultaneous reversals at reference corners already averaged. The group law is \((m,b)(n,c)=(m+bn,bc)\) on \(\mathbb F_3\rtimes\{\pm1\}=S_3\). Reversal at an odd square acts by local reflection and the odd translation word supplies the other gauge generator. At even squares the reflection holonomy is one and the transported sum is its translation component. This identifies the **reference kernel** with the ordinary, untwisted double under local reversible changes and product pins. The three centralizers \(S_3,C_2,C_3\) give eight simples of dimensions \(1,1,2,3,3,2,2,2\), squared sum 36. This is the integral L1 target. The conversion identifies more than the count of torus states. It gives no gapped path from a strict-P microscopic system in this round.

## 9. What if the exchange moves the colors? · C352–C353

The determinant proof assumes fixed input axes. A true permutation can leave those axes during a virtual process. There is a separate **sharp rotation bound** that does not need a single detector, diagonal fields in the read basis, or any particular order of perturbation.

For example take a \(^{173}\mathrm{Yb}\) array with three nuclear colors at each trit and a three-color ion at each square center, plus the two signs on one quartet per vertex. Four color permutations couple the center to the corners. One level shift selects its reference color, and two longitudinal compass contacts couple a central occupation to the sign quartets of (1). Color-preserving virtual tunneling in the Mott regime gives the four equal permutation amplitudes. Color-selective optical shifts supply the field and would have to supply the conditional density shifts. These are three strengths on three sites per translation, with no direct ring. Even granting additional symmetry-preserving cancellation of lower orders, the following obstruction applies. It also covers homogeneous symmetric exchange networks with further ions if the indicated rotation survives on the active trits.

**Unrestricted trits.** Suppose an exact continuous symmetry has infinitesimal generator
\(D=\sum_v D_v+D_{\rm rest}\) on the unperturbed space. Each Hermitian \(D_v\) acts on one free trit. Remove its trace. The rest acts only on the other degrees of freedom. Assume the proposed coefficient is
\[
 H_* = g\sum_p Q_p + B,\qquad
 B=\sum_\alpha B_\alpha,\quad
 |\mathrm{trit\ support}(B_\alpha)|\le3 ,
\]
with \(g\ne0\) and the signs in (1) diagonal on the rest. Use normalized Hilbert–Schmidt norms on the spaces of each operator. Then
\[
 \boxed{\displaystyle
 \|[D,H_*]\|_2^2\ \ge\ \frac{4|g|^2}{3}\sum_v\|D_v\|_2^2 .}           \tag{16}
\]
To prove this, keep only the diagonal blocks in a complete sign basis, which kills the commutators of \(D_{\rm rest}\) with \(Q_p\). Keep only full traceless support on each set of four trits. This kills every commutator with B, and different squares are orthogonal. In \([D_v,W_p]\) the changed factor \([D_v,U]\) is orthogonal to both \(U\) and \(U^\dagger\) by cyclicity. Different changed corners thus give orthogonal vectors. For the same changed corner the forward and reverse words are orthogonal at any untouched site. Each incident axis contributes \(2\|[D_v,U]\|_2^2/9\) for Q, independently of its sign. Each trit has two X and two Z occurrences. Expanding \(D_v\) in the orthonormal Weyl basis \(Z^aX^b\) gives
\[
 \|[D_v,X]\|_2^2+\|[D_v,Z]\|_2^2
 =3\sum_{a,b}([a\ne0]+[b\ne0])\,|D_{v,ab}|^2\ \ge\ 3\|D_v\|_2^2 .
\]
This proves (16). With B and \(D_{\rm rest}\) zero, diagonal traceless generators attain equality. The proof allows unrelated local trit frames. [Weyl outputs](results/r22/symmetry.txt) and [matrix-unit calculation](results/r22/independent.txt) verify the constant independently.

**Binary projection.** Now take exactly the flat, \(G_v=1\) data space of (1), prior to imposing Q. Suppose the bare infinitesimal symmetry, preserving this space, is a sum of one-trit generators and one-quartet generators on the outgoing pairs of signs. Empty product pins can be compressed first. On each orbit of flat signs, specifying the trit vector at one representative determines the invariant state. The only stabilizer of the sign configuration is simultaneous reversal at all vertices, so the trit vector obeys \(C_{\rm all}=\prod C_v=+1\).

Any part of \(D_v\) odd under C would send a state with all trits even to a state odd at that v alone. Such outputs are orthogonal across v and excluded by \(C_{\rm all}\). Sign-only actions do not change trit parity. Since arbitrary all-even trit vectors are allowed, the odd part vanishes by Hermiticity. A nonempty subset of the two outgoing signs changes at least one flux. Thus the projected quartet generators contribute only orbit scalars from their diagonals. The remaining generator on a representative is exactly \(\sum_v D_v\) on \(C_{\rm all}=+1\).

Assume the coefficient there is the restriction of \(g\sum Q_p+B\) with B of at most three-trit support per term **in this representative**, preserving \(C_{\rm all}\). The commutator before this last parity restriction has at most four-trit support per term. For \(N>8\) such an operator preserving parity cannot vanish on the entire even space unless it vanishes everywhere. Indeed fix any matrix element in a C eigenbasis and hold the r changed sites fixed. If \(r>4\) it is already zero. For the other sites choose one even and one odd vector each, including the desired diagonal entries. The matrix element as a function of the remaining binary parities has degree \(\le4-r\). Vanishing on one parity half implies that multiplying by total parity reproduces it up to sign. This moves its Fourier support to weights at least \(N-4>4-r\). It must vanish. The unrestricted calculation on that representative now rules out every nonscalar \(D_v\).

If the microscopic symmetry commutes with both \(H_0\) and the perturbation, it commutes with the spectral projector, reduced resolvent and every canonical effective coefficient. This excludes the exact target coefficient under a surviving color rotation even for several interfering exchange channels. An SU(3) **singlet encoding**, a symmetry acting jointly on the encoded matter and the signs, or a coefficient with other four-trit operators escapes the stated hypotheses. A physical phase with the same anyons need not have the exact coefficient \(H_*\).

## 10. Scope and reproduction

The single-ion result bounds the response to free data with a fixed excited space. The four-arm result bounds the energy change when the charge detector stays in its original state during a trit move. It allows the most general symmetric two-ion q flips when the charge detectors are local. For collective detectors it requires the literal unitary shifts, the q-independent kernel (13) and no compensating perturbation. The symmetry argument instead requires a surviving on-site rotation. All three exclusions concern the specified mechanism or Hamiltonian coefficient. Other SU(N) magnets, phase-equivalent effective interactions and kinetic blockades remain possible. In particular the compatible active configurations of B378 and the charged excursions of D290 do not obey these hypotheses.

The outstanding small-cell question is whether a **pair exchange that changes the charge-enforcing state at the same time** can avoid (11) while keeping all four trit matrix elements at order four or earlier. A different proposal would need to specify where the trit, orientation, and changed auxiliary fit on those two sites. The measured discrepancy is not a finite-drive many-body gap or evidence against any other mechanism.

Run `sh scripts/r22_replay.sh` from C. The serial runner sources `../theory.env` and uses its Python with `-B`. It records each child's exit status, `/usr/bin/time -l` and peak RSS through `getrusage` because Darwin denies the timer's closing clock-rate query in this sandbox. [Replay](results/r22/replay.log) · [Cell arithmetic](results/r22/spins.txt) · [Connected paths and geometry](results/r22/transport.txt) · [Degree](results/r22/degree.txt) · [Sharp error](results/r22/margin.txt) · [Independent checker](scripts/r22_independent.py). No numerical spectrum or phase diagnostic was used. Optional searches and paper retrieval are separate from the offline tests.


In the [resource audit](results/r22/audit.txt) every recorded replay job used under 72 MB and took under a second. The separate search jobs took at most 35 seconds each. The searches returned [494 distinct records](results/r22/references.txt). The independent reader reconstructs the spin-count energy from the literal contacts, checks the two rings on unbroken q words before taking the fourth-order return, and uses a product character basis and Parseval's identity to audit the six-site witnesses. The proofs of the general bounds are analytic.
