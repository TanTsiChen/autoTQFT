# Referee report on D187 and D189

I use the line numbers of `../D/FLAGSHIP_PHYS4.md`, with the fixed island parity and port conventions of `../D/results/r11/d187.json`. I take the star expansion and commutators in `../tools/CHECKS.md` as inputs. The device model D188 is outside this audit.

The finite-size claims below use \(N=L^2,\ 4\mid L,\ L\ge52,\ J>0,\ J/8\le D\le J,\ 5/8\le m\le11/8\). I denote the unrestricted vacuum energy of the quadratic part by \(-JF\) and the maximum of \(F\) on flat signed fields by \(F_*\).

## 1. Exact reduction and completeness — SOUND

**§3, lines 107–123, (4).** In the new edge coordinates the two half flips add \((1,1)\) and \((1,0)\). Their product flips only \(t\). Thus the only midpoint factor in the vertex action is the product of *outgoing* \(\tau\)'s. Fixing each \(X_t\) leaves a line. Conjugation on B makes the matter permutation ordinary. In a \(z\) word the coefficient for the sheet pair \(a,b\) in units of \(-J\) is
\[
 (1+(-1)^{a+b+z_e})/2.
\]
This gives exactly one destination per source. It uses no flatness.

The vertex action on words has kernel the constant bit. For a charge character \(\widetilde\eta\), average over a transversal of the gradients with coefficient \(2^{-(N-1)/2}\) times the character and with the corresponding site permutations. Changing the transversal has no effect precisely on the matter eigenspace of global exchange with sign \(\prod_v\widetilde\eta_v\). Restriction to the representative inverts this isometry after rescaling. The two deck eigenspaces need not have the same dimension. Summing over vertex characters weights each with multiplicity \(2^{N-1}\). Thus
\[
 2^{2N}\,2^{2N-(N-1)}\,2^{N-1}\,4^{2N}=2^{8N}.
\]
Omitting the deck test or imposing an extra global neutrality condition would spoil this argument.

**Lines 125–151, (5)–(6).** Each unsigned lifted shift is a bijection even around a branched face. The incoming and outgoing ports exhaust the four \(b\)'s once each. Reordering the two even port bilinears gives \(+i u_{ij}\) times the ordered product of the two matter lines in \(-P_{r,i}P_{k,j}\). The two outer products are \(e_c e_d^t\) and \((1,-1)^t(1,1)/2\). In either direction the incoming and outgoing lines at a site are orthogonal. Hence each direction has norm at most one, giving \(2+m\) by addition. A skew pair of size \(s\) gives energies \(\pm Js\).

For an \(n\)-site connected component there are \(2n\) dimer bits, a rank \(n-1\) vertex sign action and one stabilizer. In multiplying the local parities, moving \(c,d\) pairs out gives no sign. Transposing the array of four bond modes and then interleaving the two partner lists gives \(6\binom n2+2\binom n2\) inversions before the two shift permutations. The scalar is \(i^{2n}(-i)^n=i^n\). This yields (6) including both permutation signs. Each fixed dimer configuration gives a single bond line. The stabilizer selects half the \(2^n\) matter states, also when there are zero modes. Averaging over local sign gauges therefore gives \(2^{n+1}2^{n-1}=4^n\) states, multiplicatively over components.

On deck-fixed sign orbits one must use the action on the **dimer line as well as the matter Fock space**. Second quantization on all three complex pairs has the ordinary permutation action on the local even subspaces. Different restorations of a representative differ by a product of component stabilizers. This proves the involution and resolves degeneracies by characters, including when it interchanges two orbits. The prescription as written suffices. No repair required.

## 2. Quantitative comparison — SOUND

### Reflection and the marked maximum (§4, lines 153–189)

The two seams are essential. With coordinates going from the retained half into the other half the two crossing blocks before the internal rotation are \(U_\mu,U_\mu^t\), since the returning stored link is negative. The two sets of boundary vertices in the discarded half are disjoint, so arbitrary initial signed permutations permit this preparation. Multiplication on the right by \(R_\mu\) gives complementary line projections at the two boundaries. Under geometric reflection the normal transport is transposed on reversal. Conjugating by \(R_\mu\) then negates the reflected skew matrix, including the mass and tangential hopping. This gives the claimed \(C^t\).

In the diagonal crossing basis use the Schur determinant
\[
 \det B\,\det C\,\det(1+C^{-t}D_c B^{-1}D_c).
\]
Expansion pairs the same \(I,J\) minors of the inverses with weights \(d_I d_J\ge0\). Their two squared norms, including the determinant factors, are the two doubled determinants. For \(s>0\) all three determinants are positive. The integral of the log after subtracting the matrix size times \(\log s\) is \(\pi F\), including zero pairs. This gives the mean inequality for \(F\), with no assumption on commutation of uncut transports.

The marked reward has **exact** mean equality since internal faces never straddle these cuts and \(w(H^{-1})=w(H)\). Thus either double of a maximizer can be selected. In block units put \(M=L/2\). Start the retained \(M/2\) columns at one end of a run with \(r\) copies. The run and its mirror contain at least \(2\min(r,M/2)\) copies. The far seam also joins equal reflected labels. Once full, the alternating sequence closes because \(M\) is even. Row duplication preserves the column seams since frame changes only prepare the discarded side. Old constant central signs remain central even on reversal. In reflected seed coordinates the same tree gauge in every copy acts identically at both ends of each seam. This proves reduction to \(\langle H,-1_2\rangle\) for the selected maximizer. A simultaneous diagonalization on the original array would have no justification.

### Walk certificate and interpolation (lines 191–215)

In a channel let \(\langle\,\cdot\,\rangle=\operatorname{Tr}/(2L^2)\), using the Hermitian norm also for complex channels. \(F\) adds as \(L^2\sum_a f_a\). The matrix \(B=-K^2\) has coordinate range one since equal directed double hops vanish. Central seam signs are flat twists and do not enter any of the first 48 moments. With \(R=2+m,\ Z=1-B/R^2\), define
\[
 A=R(1-\textstyle\sum_{j=1}^{48}c_j\langle Z^j\rangle),\quad
 e=R(1-\textstyle\sum_{j=1}^{48}c_j)\langle Z^{48}\rangle .
\]
The positive tail coefficients sum to the displayed remainder, and \(Z^j\le Z^{48}\) for \(j>48\). Thus \(A_0-e_0-A_a\) is a lower bound. Subtracting an error for a gapped marked channel is unnecessary.

I recomputed these bounds with `check_prices.py`, using only integer coefficients on the \(4\times4\) period with formal displacements. In the vertical gauge of line 205 the two gap reflections \(x\mapsto-1-x,\ y\mapsto-1-y\) preserve the links with reversal understood. The internal \(R\) conjugations cancel in even powers. Translation by two in \(y\) conjugates the phases. Translation by two in \(x\) conjugates them times a row-dependent vertical phase removable on the plane. Thus the spin trace at one origin suffices. For \(n=8m,\ r=n+16,\ T=r^2+(8K)^2\), take columns \(v=T^h e\) for both root spins. The two consecutive unnormalized moments are \(\|v\|^2\) and \(r^2\|v\|^2-\|8Kv\|^2\), with the appropriate powers of \(r^2\) removed at the end. This computes the constant terms directly, without spectral sampling or use of the supplied moments.

| \(n\) | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lower floor in millionths for \(2(f_0-f_1)\) | 39451 | 40941 | 41724 | 41667 | 40439 | 37564 | 32719 |
| For \(f_0-f_2\) | 49894 | 52102 | 52881 | 52262 | 50211 | 46623 | 41493 |
| Minimum lower floor for the doubled difference on the interval starting here | 33924 | 36117 | 37231 | 36568 | 33694 | 28657 | — |
| For the single difference on that interval | 47775 | 49873 | 50329 | 48887 | 45504 | 40406 | — |

Indeed (8) is separately affine in the cosines, with the minimum fixed by the corners. At fixed momentum,
\[
 \partial_m^2\sqrt{\lambda}=(\sin^2 k_x+\sin^2 k_y)/\lambda^{3/2}
 \le 1/\min(l,2-r')
\]
on \([l,r']=[n/8,(n+1)/8]\). Convexity of the marked trace norm gives the other chord inequality. For multiplicity \(d=2,1\) and exact lower endpoint prices \(x,y\) already multiplied by \(d\), the quadratic is \(x+(y-x-a)t+a t^2\), \(a=d/[16\min(n,15-n)]\). Its minimum is at \((x+a-y)/(2a)\) clipped to \([0,1]\). The factor two in the interpolation error for the quarter turn matters. A uniform worst-case chord loss on the last interval alone would not certify the claim.

A reflection costs one negative channel, \(-1_2\) costs two, and a quarter turn costs both conjugates. The prices therefore pay \(L^2\delta w\), exactly \(4\delta\) per marked weight. Replacing the seed by identity keeps admissible central twists. Averaging the four marked bounds gives (7). The products over faces of the permutation sign and entry-product characters are each \(+1\). The only single nonidentity face compatible with both is \(-1_2\), of weight two. This yields at least \(2J\delta\) for any curvature, without requiring the product of based nonabelian face holonomies to be identity. No repair required.

## 3. Flat projection and band isolation — SOUND

**§5, lines 219–235.** Flat signed fields at fixed flat permutation are ordinary flat signs on each component, modulo sign gradients and deck. The fundamental group of the connected lift is the displayed index-two sublattice, even when both handles exchange sheets. A sign character on it need not descend from the base. The direction cycles have length \(L\) or \(2L\) and there are \(L\) or \(2L\) of them. They all carry the same directional holonomy per component. Both shift signs and the product of all dimer signs in (6) are therefore \(+1\).

The positive atomic mass vacuum is even. In continuing from \(m>2\) down to the given window, a zero requires both sines zero and mass cancelling the two cosines. The only crossing is at \(m=2,\ k=(\pi,\pi)\), one real skew pair, and only for the trivial character. This excludes that vacuum. For any of the other characters a self-inverse momentum would give a character trivial on the even period lattice, a contradiction. Thus in real coordinates the signed shifts split into simultaneous rotation planes.

The deck lift \(V_\mu^L\) on a switched handle fixes the dimer background, with square possibly a component gauge. It can be second-quantized with no phase on the empty vacuum. In each dimer plane deform the shift to identity within \(SO(2)\), commuting with the fixed deck and preserving unit singular values. At identity the two occupations agree and the eigenvalue is \(+1\) even when full, by the rotation determinant. The unique matter vacuum continues from the empty state in that character. These deformations test the sign before gauge averaging. On averaging the extra local gauges disappear, and the graded permutation reduces to spin permutation. All three parity-allowed characters pass the positive deck test on each connected cover.

At zero switch periods there are initially ten unordered pairs of four characters. Three characters on each sheet survive parity, with ordinary symmetric square dimension six. At nonzero periods each of the four characters is deck-stable before the parity test. This gives \(6+3\cdot3=15\). As a cross-check, for the disconnected case the determinant bits sum the two character bits, giving \(3,1,1,1\). In a connected sector the switched determinant is \(-\xi(2L\hat\mu)\). The doubled vector is nonzero modulo \(2\Lambda_p\). A commuting unswitched handle is scalar, and two switched ones agree up to sign. Hence twice the determinant bits vanish and once they equal \(p\), giving \(9,2,2,2\) overall.

**Lines 229 and 237–241.** The interval for \(\sqrt\lambda\) is contained in \([2(1-q),2(1+q)]\). Truncating the binomial square root on the circle costs at most \(q^L\), since the positive-order absolute coefficients sum to one. Both moduli are at most two, giving \(8q^L\) for twice the modulus squared. Real coefficients make this last polynomial in \(\cos t\) of degree \(<L\), hence of Fourier degree \(<L\) in each component of \(k\). The grid average sees only translations in the period lattice. Only zero can contribute, including on the shear. There are two errors for a comparison and \(2L^2\) modes in all, so \(b_L=32L^2q^L\). The exact tests at 52 and \(q(53/52)^2<1\) give the two strict width bounds.

Use the unrestricted flat optimum, even if projected away, in \(E_*=-JF_*-JN-2DN\). The fifteen states are in \([E_*,E_*+Jb_L]\). Any wrong charge costs at least \(J/4\) above \(E_*\), any curvature \(2J\delta\), and any required nonvacuum occupation in the remaining flat problem at least \(2J\min(m,2-m)\ge5J/4\). These are alternatives, so there is only **one** width subtraction. In particular
\[
 (E_{16}-E_{15})/J\ge 2\delta-b_L
 >2(7/250)-1/2000=111/2000.
\]
At \(m=1\) the corresponding lower comparison is \(83334/10^6-10^{-9}>1/12\). The statements concern an isolated band with multiplicities, with no assertion that its energies coincide. No repair required.

## 4. Band, braided order and primeness — SOUND at the stated physical standard

### Gapped comparison and deconfinement — SOUND

**§6, lines 247–251.** In fixed midpoint and decoded charge coordinates the interpolated vertex coefficient lies in \([-1,1]\). Thus no vertex can gain against the common reference. A wrong midpoint still costs at least \(2D\). At all positive midpoints the interpolation is constant. The positive odd-face penalty vanishes on the band. One may move \(m\) to one by the preceding uniform bound. In the units of A252 (7),(10), \(J=2j_0\), and the undressed electric coefficient can be decreased to \(\kappa j_0\) at fixed \(m=1\), keeping a charge separation \(2\kappa j_0-J b_L>0\) on the common large sizes. The displayed lower bound of §5 need only persist through the midpoint and positive penalty steps. There is no need to transfer a perturbative error estimate back to D187.

An electric string flips the two end charges. For branch endpoints a single group element and its inverses on the crossed links suffice in the trivial background. In units of the square-root series the flat contraction factor is bounded by \(\rho=1-(5/27)^2\) since the ratio of lower to upper frequency is at least \(5/27\). A root at distance \(r\) sees identical moments through \(h=\lfloor\min(r,L)/8\rfloor\), allowing a fixed collar at the endpoints. Each subsequent diagonal moment is bounded by \(\rho^h\) even without a curved gap. The tail difference per root is bounded by a constant times \(J\rho^h\). The sum of \((r+1)\rho^{\lfloor r/8\rfloor}\) converges. The capped part costs \(O(JL^2\rho^{\lfloor L/8\rfloor})\). At most two occupations, each at most \(2J(2+m)\), and one charge suffice after projection. This proves the stated bounded separation cost. Flat local comparisons also work on a fixed disk. One can choose the exchange and sign potentials zero on the connected exterior of the relevant component, restoring a common frame. The remaining Wick contractions involve the gapped flat covariance with exponentially accurate finite-range approximants. This argument supports the stated local conclusion, without a generic perturbation theorem.

### Physical identification — SOUND at the stated standard

**Lines 255–259.** In the orientation of the paper \(iK=-\mathbf d\cdot\boldsymbol\sigma\) with the displayed \(\mathbf d\). The three positive-middle-pole Jacobian signs are \(-\operatorname{sgn}(\cos k_x\cos k_y)=-,+,+\). I get \(+1\) in the paper's convention. The D165 link extension freezes \(u_e\ell_e^z\) by a dimer energy with repair gain \(4J\) against at most \(2J\) in hopping. Its ungauged dimers carry zero Chern number. The even site constraints independently gauge parity on the two straight sheets. I accept the specified Kitaev input for each Ising factor and the finite permutation-gauging correspondence with defect sewing. The flat patch sum uses ordinary swaps, positive weights and an actual sheet change across a cut. The local W and midpoint maps supply no junction phases. These facts carry more information than torus rank.

For the additional extension test, the real layer rotation normalizes the signed matrices, exchanges the two reflections represented by a sign change and an unsigned interchange up to central signs, and exchanges their two characters. It preserves the maximal dimer contraction and the hopping. A fermionic interchange of equal local parity spaces contributes \((-1)^{p^2}=Z_l\). Thus the recorded exterior interchange, including electric flips, imposes the permutation character while the equal local parities impose the sign-product character. Interchanging the record bits accompanies the rotation. Undoing the copy returns blank bits precisely on the dimer-constrained image. Total site parity is even on decoding, so the bounded-range fermion operations give a locality-preserving spin operation. On a straight bundle the product of the two sign holonomies can be negative while the switch character is positive. The closed actions differ and the endpoint records also map the open lines. Interpreting these as ribbons moves the exchange boson. This checks the choice under the stated physical inputs. A proof of completeness of infinite-volume transportable sectors is outside those inputs and is explicitly disclaimed.

### Exact data and primeness — SOUND

**Lines 263–274.** The two-cycle shift is \((1/2)(2-1/2)/24=1/32\). The three defect doublets have weights \(1/32,9/32,1/16\) modulo \(1/2\) and dimensions \(2,2,\sqrt8\). With the diagonal resolutions and unequal pairs this gives \(4+7+4=15\) simples and \(4+28+32=64\) for the sum of squared dimensions.

I compared the A252 and C57 files byte for byte and matched SHA-256 `4283216ec29dd280b4898b1b7ce5f30204381cc6f26b6f150de1e75e3e0e6026` to `../D/results/r11/d11_nfr.log`. I rely on the supplied pentagon and hexagon certificate for coherence. I separately checked the positive fusion dimensions, all ribbon traces \(\sum_c d_cR^{aa}_c/d_a\), all channel monodromies and the Gauss sum in \(\mathbb Q[z]/(z^{32}+1)\) with `check_ribbons.py`. The twists are exactly those in the table, and \(8z^8/8=e^{2\pi i/8}\) gives \(c_-=1\bmod 8\). The physical representative 1 follows from the two positive layers.

The \(K\)-odd objects are \(Y_1,Y_3,Y_5,Y_7,P,Q\). In the centralizer the three identified pairs and three split fixed points give local dimension \(64/4=16\). The two \(Y_4\) pieces are fermions. A \(D\) piece \(s\) has \(ss^*\) of dimension two with one copy of the unit. Its other invertible cannot be the image of \(J\) since \(JD=E\). The dual group exchanges both \(D\) pieces and both fermions, hence the two stabilizers differ. Each \(s\) is self-dual by twist and stabilizer, and the product of the two pieces must be the dimension-two object from \(Y_2,Y_6\). Its twist \(z^8=(z^4)^2\) gives trivial mutual monodromy. The two generated Ising factors are nondegenerate since their stabilizing fermions have monodromy \(-1\) with their generators. They exhaust 16. The exchange module of invertibles is induced, leaving the two \(H^3\) choices. Flipping the odd squared twists distinguishes the pair \(P,Q\) fixed by \(L\) from \(D,E\) fixed by \(K\). The boson \(J\) fixes none of these four. This prevents moving \(K\) in the other extension.

Finally I generated fusion closures by adjoining one simple at a time from the unit. All simples are self-dual. Centrality requires identity monodromy on **every** output. The proper nontrivial closures have the following centers.

| Rank | Count | Simple labels in the center |
|---|---:|---|
| 2 | 3 | The entire pair in each case |
| 4 | 1 | \(I,J,K,L\) |
| 5 | 1 | \(I,J,K,L,Y_4\) |
| 7 | 1 | \(I,J,K,L\) |
| 9 | 2 | \(I,K\) or \(I,L\) |
| 11 | 1 | \(I,J\) |

Only the unit and full closures have trivial center. This proves primeness. No repair required.

## 5. D189 — SOUND within the hypotheses

**§2, lines 93–101.** Project onto exact support by using traceless projections there and normalized partial traces elsewhere. In the electric component the traceless quartet basis pairs with fifteen independent rotated partners tensored with the same nonzero gauge component. Flattening on A has rank 15. Each simple product contributes at most one, even after projection. Fifteen is sharp for the stated product electric flip. On a given bond support the sheet choices are fixed by the two matter islands and the port sums factor. That connected tensor has rank one on every cut. Pair terms cannot change either projection.

For the extension, any nonconstant electric operator has a nonempty exact gauge support with nonzero coefficient. Its matter flattening still has rank 15 even for an entangled coefficient. On a nonconstant transported switch support the matter ranks are one, and every gauge flattening lies in a traceless diagonal space of dimension at most \(4-1=3\). Simplicity of the graph and the exclusion of further mixed terms prevent contamination on the selected supports. The maximum single-site rank is invariant even under terminal permutations. Thus a single locally equivalent collected tensor cannot do both jobs. The argument presupposes at least one genuinely switched bond and a nonzero electric component on the support used, as here. It gives no general lower bound of 47 contacts and does not exclude other charge mechanisms. No repair required.

The two local checks run from REF7 with `. ../theory.env && "$AUTOTQFT_PYTHON" -B check_prices.py` and the same invocation for `check_ribbons.py`. Both use exact arithmetic.

## Overall verdict — SOUND

The finite-volume spectrum claim survives without a topological postulate. The prime ordinary exchange gauging survives at the explicitly stated Kitaev and finite-gauging standard. D189 is an obstruction for the specified operator classes.
