# A144 and A146 · Doubled Fibonacci from pair interactions on qubits

For the full periodic tensor product specified below, the zero space has dimension **four** and
\[
                    J/97\,147\ \le\ \Delta\ \le\ J/25\,325 .
\]
All 351 sites per primitive cell are spin halves. The notion is **grouped frustration freeness**. Each group is positive on the full tensor product, the groups have common zeros, and expanding them gives only single-qubit and two-qubit interactions. The individual pair terms can be signed. A uniformly gapped path identifies the phase with \(Z(\mathrm{Fib})\). No series expansion, penalty limit, or numerical spectral estimate is used. For the stronger termwise question, §15 proves a restriction on single-excitation clocks. Any termwise pair Hamiltonian containing this entire vacuum space in its ground space would have at least \(4\cdot 2^{L_xL_y}\) ground states.

The key change from [A59](FLAGSHIP_A23.md) is that hopping between two clock spins is always scalar. A qubit with two or more possible neighbors mediates a transition through a local *potential* depending additively on other spins. The inverse of that potential appears in an exact completion of squares. Conjugate choices of sign keep the norm of the additional amplitudes independent of the data. A different signed path with two intermediate spins cancels a forbidden move, even as two adjacent faces try to move simultaneously.

For **A146** use the [expanded pair file](results/r8_pairs.json), or §§1–4 with the single replacement (16) in §11. A144 uses the [block file](results/r8_cell.json) and §§1–4 unchanged. The two versions agree throughout the sector with one clock excitation per center. See the [generator](scripts/r8_build.py), [independent elimination and loop check](scripts/r8_check.py), [pair decoder](scripts/r8_pairs_check.py), [comparison](scripts/r8_gap.py) and [sharper gap certificate](scripts/r8_sharp.py) in §13. See [the literature review](NOVELTY_DIM.md) for scope and the corrected background statements. This is an existence construction. The cell and especially the density couplings are large.

## 1. Lattice and operator conventions

Use an \(L_x\times L_y\) triangular torus in a basis of unit vectors at 60 degrees, \(L_x,L_y\ge10\). Order the nearest neighbors by
\[
 D_0,\ldots,D_5=(0,1),(-1,1),(-1,0),(0,-1),(1,-1),(1,0).
\]
A shared data qubit lives on each undirected nearest bond. At center \(i\), \(b_j\) is the bond from \(i\) to \(i+D_j\), and \(a_j\) joins \(i+D_{j-1}\) to \(i+D_j\), with cyclic indices. These are boundary and exterior edges of the dual honeycomb face. The triple at corner \(j\) reads \((b_{j-1},a_j,b_j)\). Use 0 for the tensor unit, 1 for \(\tau\). Data operators \(X,Z\) are Pauli matrices in that order, \(Z|0\rangle=|0\rangle\).

There are also 348 private clock qubits at each center, numbered 0 through 347. On these write \(s_x=|0\rangle\langle1|_x\), \(n_x=s_x^\dagger s_x\),
\(T_{xy}=s_x^\dagger s_y+s_y^\dagger s_x=(X_x X_y+Y_x Y_y)/2\). A displayed one-particle matrix \(H=(H_{xy})\) on a list of positions means the operator
\[
                \mathcal L(H)=\sum_{xy}s_x^\dagger H_{xy}s_y.                 \tag{1}
\]
Only diagonal entries can involve other spins. When \(H\ge0\) on position times spectators, (1) is positive at **every** number by factoring it, or applying it to the vector \((s_x\psi)_x\). No statistics or single-particle restriction is assumed. All terms conserve each cell's number \(N_i=\sum_x n_x\).

Sum the following at every translate, omitting spectator identities. Multiply the result by \(J>0\) once. The first term is
\[
             (N_i-1)^2=1-\sum_x n_x+2\sum_{x<y}n_x n_y .                     \tag{2}
\]
The rest of the physical Hamiltonian is in §§2–4. There are no interactions in later proof steps to add to it.

## 2. Six exclusions, including the wrong-number sectors

For direction \(k=0,\ldots,5\) at \(i\) the four positions in order are
\[
               (u,a,b,v)=(3k,3k+1,3k+2,3k+3).
\]
Here \(a,b\) denote intermediate *clock* positions, distinct from the subscripted data names. The corresponding positions at \(j=i+D_k\) are those for direction \(k+3\bmod 6\). For either participant define its prefix count \(p\) as the total occupancy at indices **strictly below** its own \(v\). Split that prefix into classes 0 (through \(u\)), 1 (\(a\)), 2 (\(b\)), with respective counts \(p_0,p_1,p_2\). At number one class 3 is the suffix from \(v\) onward, called holding this bond.

Take four real symmetric matrices \(M_y\), \(y=0,1,2,3\), all with the same off-diagonal entries
\[
          M_{ua}=M_{ub}=-1,\qquad M_{av}=-1/4,\qquad M_{bv}=1/4
\]
and their transposes. Unlisted entries vanish. Their diagonals in order are

| Partner class | \(u\) | \(a\) | \(b\) | \(v\) |
|---|---:|---:|---:|---:|
| 0 | 12/13 | 208/119 | 156/49 | 35/208 |
| 1 | 12/13 | 3432/2023 | 2756/833 | 595/2704 |
| 2 | 12/13 | 1612/833 | 936/343 | 245/2704 |
| 3 | 1 | 2 | 2 | 1/4 |

For **each direction** put the following group on the moving list at \(i\), with counts from \(j\):
\[
   \mathcal L_i(M_3)+\sum_{t=0}^2 p_{j,t}
      \sum_{x\in(u,a,b,v)_i}[(M_t)_{xx}-(M_3)_{xx}] n_{i,x}
             +2\binom{p_j}{2}.                                             \tag{3}
\]
For **each undirected bond once**, i.e. directions 0,1,2 at every translate, also include
\[
         (1-p_i)(1-p_j)+\binom{p_i}{2}+\binom{p_j}{2}.                     \tag{4}
\]
Every binomial means the sum of \(n_x n_y\) over distinct unordered prefix pairs. The first product in (4) expands as \(1-p_i-p_j+p_i p_j\). These instructions include constant shifts, so the total constant in this convention is \(4J\) per cell.

Put
\[
    A=17/26,\quad B=7/26,\quad h=1/2,\quad r=4/7.
\]
The four matrices are positive of rank three with respective null columns
\[
   (1,A,B,r),\quad(1,A,B,rh/A),\quad(1,A,B,rh/B),\quad(1,h,h,0).           \tag{5}
\]
This follows by substitution and the positive principal block on \((a,b,v)\), or exact congruences in [the comparison check](results/r8_gap.log). In particular the last profile has no leakage into the forbidden destination. If the partner has \(p\ge1\), the first prefix occupation selects a positive matrix. Each further one adds a diagonal operator bounded below by minus the sum of the negative parts of that diagonal. The three absolute loss bounds are \(10167/24752,2244903/5470192,678303/2252432\), all below two. The binomial in (3) covers the loss. At \(p=0\) positivity follows directly. Formula (4) equals \((p_i+p_j-1)(p_i+p_j-2)/2\), nonnegative on integers. At correct numbers it charges exactly a simultaneous hold.

## 3. Data operations by diagonal potentials

Use the six main positions \(c_j=18+j\), \(0\le j\le5\). Position \(c_0\) is the final exit in §2. Private intermediate positions of all groups below are disjoint. The formula
\[
       m_z=\sum_{\ell=1}^k [q_\ell\ne z_\ell]
\]
is an ordinary sum of one-qubit projectors in the computational basis on the listed controls \(q_1,\ldots,q_k\). A projector for mismatch with 0 is \(|1\rangle\langle1|\), and with 1 is \(|0\rangle\langle0|\). The bit word \(z\) is a Hamiltonian index, with its first bit most significant. Each occurrence of \(n_l m_z\) means the sum of those pairs.

### Scalar checks

For \(j=0,\ldots,5\) put a check at \(c_0\) with controls \((a_j,b_{j-1},b_j)\) and intermediate indices \(24+8j+\mathrm{int}(z)\). Also put one check at \(c_5\) on \((a_5,b_3)\) with indices \(344+\mathrm{int}(z)\). For a check at \(u\), with intermediate \(l=l(z)\), add
\[
    e_k n_u+\sum_{z\in\{0,1\}^k} w_{k,|z|}\big[(1+2m_z)n_l-T_{ul}\big].     \tag{6}
\]
Here \(|z|\) is Hamming weight,
\[
 e_3=288/35,\quad (w_{3,0},\ldots,w_{3,3})=(26093,11393,23993,20213)/6656,
\quad e_2=28/5,\quad(w_{2,0},w_{2,1},w_{2,2})=(411,201,411)/112.
\]
The recovered failures at the main positions are the indicator of weight one in each case. Thus they enforce the six vertex rules and the final equality.

### Five reflection transfers

The following table gives \(u=c_j,v=c_{j+1}\), ordered controls, target qubit and first intermediate \(l_0\). All controls are read in the original computational basis, at the current step of the circuit.

| \(j\) | Controls | Target | \(l_0\) |
|---:|---|---|---:|
|0|\(b_5,a_0,a_1,b_1\)|\(b_0\)|72|
|1|\(b_5,b_0,a_2,b_2\)|\(b_1\)|136|
|2|\(b_5,b_1,a_3,b_3\)|\(b_2\)|200|
|3|\(b_5,b_2,a_4,b_4\)|\(b_3\)|264|
|4|\(a_5,b_5\)|\(b_4\)|328|

Set \(d=(1+\sqrt5)/2,\ t=1/\sqrt d,\ D=1+d^2\). To give the coefficients define a list \(V_s=x_s X+z_s Z\) on the target for each binary control word \(s\). Put \(F=tX+t^2 Z\).

* On four controls \((a,b,c,z)\), take \(F\) on 1111, \(Z\) on 0000, \(X\) if \(a\ne c\) and \(b\ne z\), and \(-Z\) everywhere else.
* On two controls in binary order use \(Z,X,X,F\).

These are only definitions of numbers. For \(k=4,2\) define the fixed rational matrix
\[
    K_{sz}=\big[(3/2+2\,\mathrm{dist}(s,z))^2-1\big]^{-1},\qquad
    M(z)=\sum_s (K^{-1})_{zs} V_s = x(z)X+z'(z)Z .
\]
This reuses the letter \(M\) with a word argument only here. \(K\) is invertible, for example \(1/(a^2-1)=\int_0^1 u^{a-2}(1-u^2)\,du/2\) gives strictly positive Walsh eigenvalues as products of \(1\pm u^2\) inside the integral. Let
\[
      g_z=x(z)^2+z'(z)^2,\quad R_z=M(z)/\sqrt{g_z},\quad
      w_{z\theta\sigma}=(4+\theta\sigma\sqrt{g_z})/4 .
\]
Use positive roots. All \(0<g_z<9\), checked with rational enclosures below. Use \((\theta,\sigma)\) in order \((+,+),(+,-),(-,+),(-,-)\) with zero-based index \(j'\), and put \(l=l_0+4\,\mathrm{int}(z)+j'\). Add the group
\[
 e'_k(n_u+n_v)+\sum_{z,\theta,\sigma} w_{z\theta\sigma}
 \left[n_l\big(3/2+2m_z-\theta R_z\big)-T_{ul}-\sigma T_{vl}\right],
 \qquad e'_4=249059/13923,\quad e'_2=1763/195 .                           \tag{7}
\]
In particular the field \(n_l R_z\) uses just the target and one intermediate. There is no control-dependent transfer bond.

## 4. Last two physical pairs and file convention

Finally add
\[
             n_{c_5}\otimes |1\rangle\langle1|_{b_4}
      +n_{c_5}\otimes\left(I-\frac{(1,d)^t(1,d)}{D}\right)_{b_5}.          \tag{8}
\]
These complete the list. A superconducting spin array with programmable exchange, longitudinal fields, density interactions and conditional transverse fields is a possible language for it. Implementing the many links or achieving the exact coefficients on such hardware is open.

In [r8_cell.json](results/r8_cell.json), D is the ordered displacement table, lock gives the four diagonal lists, common off-diagonals and binomial and collision coefficients. Each block is [type, main index, ordered wires, half-open intermediate interval]. An edge eX,Y_U,V is the unordered pair of its indicated endpoints relative to the center. Move blocks put the target last. Scalar templates give (6) directly. Move templates list \((z,x(z),z'(z),g_z)\) and the three signs \((\theta,\sigma,\theta\sigma)\) in (7). A four-entry scalar array is in increasing powers of \(t\) with \(t^4+t^2-1=0\). Checks give (8) in row-major order. This is a block representation, with repeats and translations defined here. All supports can be read off without calling a solver.

## 5. Exact elimination, including norms

Work in units of \(J\). For the one-particle matrices in (6) and (7), fix the control word \(s\). Write \(\psi_u,\psi_v\) for arbitrary endpoint vectors and \(y_l\) for the intermediate vectors, with entangled spectators permitted. In (6) define \(L_l=1+2\,\mathrm{dist}(s,z)\) and \(Y_l=L_l^{-1}\psi_u\). The quadratic form is exactly
\[
         [|s|=1]\|\psi_u\|^2+\sum_l w_l\|L_l^{1/2}(y_l-Y_l)\|^2 .          \tag{9}
\]
Indeed \(e_k-\sum_l w_l/L_l=[|s|=1]\), by the four or three possible integer weights. The choice follows by inverting \(1/(1+2\,\mathrm{dist})\) on the failure vector and subtracting that answer from 3. This kernel has strictly positive Walsh eigenvalues by integration of \(u^{2\,\mathrm{dist}}\) from 0 to 1.

In (7) let \(p_z=3/2+2\,\mathrm{dist}(s,z)\), \(L_l=p_z I-\theta R_z\) and \(Y_l=L_l^{-1}(\psi_u+\sigma\psi_v)\). The corresponding identity is
\[
         \|\psi_v-V_s\psi_u\|^2+\sum_l w_l\|L_l^{1/2}(y_l-Y_l)\|^2 .         \tag{10}
\]
To see this use \(R_z^2=1\), so \(L_l^{-1}=K_{sz}(p_z I+\theta R_z)\). Summing \(w_l L_l^{-1}\) gives \(4\sum_z p_z K_{sz}=e'_k-1\) times identity. Summing \(\sigma w_l L_l^{-1}\) gives \(\sum_z K_{sz}M(z)=V_s\). This derives the full indicated endpoint form, using \(V_s^2=1\). In particular this elimination is at energy zero. Equations (9)–(10) are identities of forms, not a claim that the finite-energy spectrum is the spectrum of a Schur complement. Positivity on unrestricted occupations follows from (1). The actual residual metric \(w_l L_l\) dominates 1 in (9) and \(1/8\) in (10).

For both identities one needs the **unweighted** Gram matrix of the map \(Y\). In (9) it is \(\mu I\), and in (10) it is \(\mu I\) on the direct sum of the two endpoint data spaces. In the latter sum the two hopping signs cancel the off-diagonal terms, then the two field signs cancel the Pauli parts. The values are
\[
 \mu_{\rm check}(k)=\sum_{j=0}^k\binom kj(1+2j)^{-2},\qquad
 \mu_{\rm move}(k)=4\sum_{j=0}^k\binom kj\frac{(3/2+2j)^2+1}{((3/2+2j)^2-1)^2}.
\]
The scalar value is independent of \(s\), including on rejected words. Hence a unitary acting *only within the intermediate subspace and its data* sends the map \(Y\) to \(\sqrt\mu\) times one distinguished position per endpoint, carrying the input unchanged. Extend orthonormal columns in each control block, acting as identity on other positions. This choice preserves exterior bits. In the comparison form the distinguished positions become leaves with ratios \(\sqrt\mu\) attached to their own endpoints, at the above rates. All other orthogonal directions cost at least \(1/8\). This reduction needs neither a state-dependent change of measure nor trajectories acting on unreserved data.

## 6. What the five endpoint steps measure

Let \(Q_i\) be the product of the six diagonal vertex successes in (6) and \(R_i\) the product of the three final successes in (6),(8) pulled back along the five ideal controlled reflections of (10). These \(R_i\) denote endpoint tests, distinct from the Pauli directions \(R_z\) indexed by words. With \(a\) fixed let the loop insertion \(X_i\) have entries
\[
     (X_i)_{b'b}=\prod_{j=0}^5
          [F^{1\, b_{j-1}\,a_j}_{b'_j}]_{b'_{j-1}, b_j}.                   \tag{11}
\]
An entry \(F^{abc}_z[e,f]\) requires each of \((a,b,e),(e,c,z),(b,c,f),(a,f,z)\) to have sum different from one. Use zero otherwise, the indicated entry of \(F\) on four 1s and one on every other allowed entry. This is the self-dual unitary Fibonacci convention.

The disk identity is
\[
            R_iQ_i=Q_iR_i=P_i=Q_i(I+dX_i)Q_i/D .                           \tag{12}
\]
In the first four steps the old internal label \(y\) satisfies the two rules on \((a,b,y),(y,c,z)\), and the new one the rules on \((b,c,y'),(a,y',z)\). Four ones give the two-channel \(F\). Zero ones force \(0\to0\). With two ones and \(a\ne c,b\ne z\) the label changes, and all other possible scalar cases on nonzero controls fix bit 1. Thus the traceless extensions in §3 have the correct **positive** scalar entries. After four moves the digon has exterior labels \(b_3,a_5\). For their common value 0 or 1 the unnormalized loop vectors in order \(2b_4+b_5\) are
\[
                        (1,0,0,d)^t,\qquad(0,1,1,td)^t .
\]
The last reflection sends either to \(b_4=0\) times the vector \((1,d)^t\) on \(b_5\). In particular \(F(1,td)^t=(d,0)^t\). These are the usual recoupling and loop removal basis changes on the admissible sector, cf. [König–Reichardt–Vidal](https://arxiv.org/abs/0806.4583), Lemmas 1–2. The ideal controlled reflections act on up to five data qubits. Only the microscopic terms implementing (10) are required to have support on at most two qubits. Formula (12) also follows directly by multiplying the matrices below.

[The independent check](scripts/r8_check.py) does not call the generator or import earlier circuit routines. It forms the Schur and Gram sums in (9)–(10) from the signs and weights in the file. For each \(z\) it calculates in \(\mathbb Q[t]/(t^4+t^2-1)\) with a formal square root of \(g_z\), verifying that every radical coefficient cancels. The increasing polynomial isolates the positive root between \(786151377/10^9\) and \(786151378/10^9\). Rational intervals verify \(0<g_z<9\) and thus the residual lower bound. The checker reverses the *decoded* operations, including the actual final tests, and compares \(DR_iQ_i\) and \(DQ_iR_i\) against (11). [All 64 exteriors and 4,096 columns pass](results/r8_check.log). Of the 3,774 invalid columns 1,221 would survive without the guards. There are 322 admissible columns and 1,836 nonzero guarded entries. The ranks \(0,1,2,3,5\) occur \(6,36,15,6,1\) times. The checker also verifies self-adjointness, the full square, and 512 two-corner interchange tensors, including both orders on the shared edge.

The \(P_i\) are commuting projectors. Loop insertion preserves all vertex projections because every changed vertex is included in its guards. On two adjacent faces only the shared edge needs an intermediate sum, with the other two incident edges of each face fixed at their respective inputs and outputs. The strip comparison just cited gives equality of those contractions. All other factors of (11) are common. Nonadjacent overlaps use only diagonal exterior controls. This is also the standard Levin–Wen commuting-projector argument. Write \(E=\sum_i(1-P_i)\) and \(P_*=\prod_iP_i\), so \(E\ge1-P_*\). Use two orthogonal failures per cell,
\[
                    F_{i0}=1-Q_i,\qquad F_{i1}=Q_i(1-R_i).
\]
Their sum is \(1-P_i\). The actual sums of failures dominate them respectively at \(c_0,c_5\) and vanish on \(P_i\). This makes the constants of [A23 §10](FLAGSHIP_A23.md) equal to \(a_0=W=1\).

## 7. Joint comparison for the six exclusion steps

It remains to justify that the single-face manipulations apply throughout the tensor product. Incorrect numbers already cost at least one by (1)–(4), (9)–(10). In the number-one sector use the position basis. Put
\[
           O=\frac1{13}\begin{pmatrix}12&-5\\5&12\end{pmatrix}.
\]
It sends \((A,B)^t\) to \((h,h)^t\). Let \(U_{\rm ex}\) apply \(O\) on the two intermediate positions of a direction if its partner is holding that bond. It fixes the other positions. These controls commute with all the rotations since the two intermediate positions have identical status at every threshold. Extend by identity on any pair of cells with incorrect numbers. The product is a bounded-depth unitary by scheduling the six directions on the bounded-degree lattice. It maps canonical to physical coordinates.

The following comparison is on arbitrary amplitudes, also on words with collisions. In canonical coordinates, i.e. after conjugating by \(U_{\rm ex}^\dagger\) on the left and \(U_{\rm ex}\) on the right, the **sum of the two directed terms (3) on each bond** dominates the sum in the two directions of
\[
 \tfrac12\big(\|\psi_a-A\psi_u\|^2+\|\psi_b-B\psi_u\|^2\big)
        +\tfrac1{16}[\,\text{partner not holding}\,]\,\|\psi_v-r\psi_u\|^2. \tag{13}
\]
The holding indicator in the last term multiplies the form for fixed partner position. The rotations on other bonds commute with this bond's combined operator. Indeed changing between its four positions crosses only its own threshold. Other intermediate pairs are disjoint from the moving list, and are read at identical prefix class on both positions.

Here are explicit finite inequalities proving (13). Let \(B_3\) be the matrix of the first term and \(B_0=B_1=B_2\) that of both terms. If the other cell lies outside its list, check \(M_0-B_0\ge0\) or \(\widetilde O^t M_3\widetilde O-B_3\ge0\), with \(\widetilde O=1\oplus O\oplus1\). If both are in their lists, form
\[
       J(M)_{ab,cd}=\delta_{bd}(M_b)_{ac}+\delta_{ac}(M_a)_{bd}
\]
using indices 0 through 3. Let \(U\) apply \(\widetilde O\) to the first index at second index 3 and vice versa. Check \(U^tJ(M)U-J(B)\ge0\). There are no further cases. [Exact elimination](scripts/r8_gap.py) in lexicographic order tests each pivot, requiring a zero row at every zero pivot. [The rational pivots](results/r8_gap.log) have respectively 3, 3 and 15 positive entries, the others zero. This includes the mixed cases where the other clock is halfway into the same bond. Testing just the two outside cases would be inadequate.

The canonical profile with ratios \(A,B,r\) saturates the physical terms at zero on compatible words. In a joint list its amplitudes are products of \((1,A,B,r)\) with the double exit omitted, relative to the two entrances. After rotation, the intermediate pair facing a holding partner is \(h,h\) in place of \(A,B\). Conditional on partner intermediate \(a\) or \(b\), the moving exit thus has relative value \(rh/A\) or \(rh/B\). With partner holding it has value zero. These are exactly (5), also when a partner lies outside its list. In applying this argument only legal external statuses are retained. If another bond blocks the entrance, the whole list is absent, and if the partner already holds this bond only the exit is absent. No data operation occurs between any positions in the list.

Keep (4). The lower Hamiltonian comprised of (13), (4) and the unchanged data groups reduces the collision-free subspace. Each step toward a collision has been deleted and the intermediate pairs do not change status. All data positions have passed all six thresholds. On the complement (4) costs at least one. **No invariance of collision-free words under the original hopping is needed.** This is an operator comparison before restricting the space.

## 8. Transport and the entire kernel

On the collision-free sector first apply the intermediate-space changes of coordinates in §5. Their support is confined to the stated intermediate sets. They commute with (13) and do not alter any status. Next use a unitary controlled by position to undo the ordered product of endpoint reflections up to that position, with a distinguished leaf using its parent's product. On the other orthogonal positions any choice works, for example identity. The unitary is trivial through \(c_0\). All nontrivial data actions are confined to fully holding cells. Nearest neighbors cannot both act. Any other simultaneous overlap uses only diagonal exterior bits, even in a partial transport. Thus other actions cancel from every local comparison on this sector. Both changes extend to bounded-depth circuits by coloring the cell overlap graph and taking identity at incorrect local numbers. Outside the compatible words the order may be fixed arbitrarily. Denote the total unitary **from canonical to physical** by \(\mathcal U\), i.e. forward endpoint transport, then inverse leaf decoding, then \(U_{\rm ex}\).

Unused orthogonal intermediate positions pay at least \(1/8\) and decouple in the lower bound. The remaining scalar tree at each center is as follows. The edge form is \(\kappa\|\psi_{\rm child}-w\psi_{\rm parent}\|^2\).

* Start at 0. At each of six successive steps add two leaves with ratios \(A,B\), rates \(1/2\), and the next point of the spine with ratio \(r\), rate \(1/16\). Only the last of the three edges crosses a threshold. A holder at the opposite end cuts off this edge and all positions beyond.
* From \(c_0\) take five more spine edges with ratio and rate one. At each of the six vertex checks and one equality check attach one leaf to its tested node with ratio \(\sqrt{\mu_{\rm check}}\) and rate 1. At the two ends of every transfer attach one leaf apiece with ratio \(\sqrt{\mu_{\rm move}}\) and rate \(1/8\).
* This gives 41 positions. All final-stage leaves are fully holding. Tests at \(c_0,c_5\) are now pulled back to the starting coordinates.

Let \(w_x\) be the product of ratios from root to \(x\). Write \(K\) for the constrained scalar tree sum and
\[
 |\Omega\rangle=\frac{1}{\sqrt{\mathcal Z}}\sum_{\eta\ {\rm compatible}}
                 \prod_i w_{\eta_i}\,|\eta\rangle,\qquad
 \mathcal Z=\sum_{\eta\ {\rm compatible}}\prod_i w_{\eta_i}^2 .
\]
All allowed words connect to the all-root word by retreat. Hence this is the unique scalar vacuum. With all other cells at root both tests of any one cell are accessible. By (12) the only remaining data are in \(\mathrm{ran}(P_*)\). Conversely the transported vacuum zeros the dropped energies too, by (5), (9), (10) and the individual successes on \(P_i\). Therefore the full ground space, including its ancillary amplitudes, is
\[
                \boxed{\mathcal U\big(|\Omega\rangle\otimes
                            \mathcal G_{\rm LW}(\mathrm{Fib})\big).}          \tag{14}
\]
The unused directions have zero amplitude. There is no postselection on a physical input sector.

## 9. Uniform full gap by the general comparison

This is [§10, A56–A57](FLAGSHIP_A23.md) with one exclusion per neighbor, and with the different edge rates as in A75. Here is the full argument since some leaf ratios exceed one and the six thresholds differ. Use the 41 positions, put \(z_x=w_x^2,\ Z_1=\sum z_x\) and let \(t_k\) sum \(z\) over the suffix starting at \(3k+3\), including all its descendant leaves. Define
\[
 \mathfrak r(x,y)=\sum_{e\in[x,y]}(\kappa_e z_{\rm child})^{-1},\qquad
 c=\sum_x z_x\mathfrak r(x,0),\quad
 \beta=\sum_{k=0}^5 t_k/Z_1,\quad
 G=c/(1-\beta),\quad H_f=\prod_{k=0}^5(1+t_k).
\]
Here \([x,y]\) means the unique tree path. The [rational values](results/r8_gap.json) give
\(\beta=263951358493470144816/318678828065893031411<1\).

In amplitudes \(\psi_\eta=\Omega_\eta f_\eta\) the conditional tree energy at a site has conductances \(\kappa_e z_{\rm child}\) divided by the allowed mass. Allowed positions form the tree up to a possible deleted suffix, with the two intermediate leaves of the blocking step retained. Conditional variance is at most the mean squared difference from the value at root. Weighted Cauchy–Schwarz along the paths bounds this by \(c\) times the conditional energy. Missing terms can only reduce that coefficient. The same argument holds with vector data.

For the unit-rate single-cell heat bath, changing one neighbor can remove at most a fraction \(t_k/Z_1\) of the conditional probability at the receiving site. If the truncation matters, all earlier positions remain and including further allowed suffix positions only increases that fraction. The column sum over receivers is at most \(\beta\) since every site appears in each relative direction once. Under simultaneous updates with maximal coupling, the expected Hamming distance contracts at rate at least \(1-\beta\). For multiple disagreements, compare each pair of conditional distributions through their differing neighbor inputs one by one. The root is always allowed. Equivalently one can pass through the common configuration with both lists of disputed coordinates cleared. Applying the contraction to a nonconstant eigenfunction's Lipschitz seminorm gives gap at least \(1-\beta\). The chain is connected by retreat. Consequently \(K\) has inverse gap at most \(G\), also for any subset of moving clocks at fixed legal exterior. In particular use \(B_{\rm ring}=G\) for the six neighbors of one center.

Let \(A_i\) be the event that no neighbor holds the bond toward \(i\). With the center and everything outside its ring fixed, this has probability at least \(1/H_f\). Clear each blocker to root. At a given image, possible preimages have weight ratio sum at most \(\prod(1+t_k)\), since the opposite directions permute the six thresholds. On this event all center positions are available. Put
\[
 d_v=\sum_x z_x\big(\mathfrak r(x,v)+1/z_v\big),\qquad
 d_*=\max(d_{c_0},d_{c_5}).
\]
Telescope \(F_{i\alpha}f_x\) to its test at \(v\) and then to zero. Cauchy–Schwarz with the edge conductances and final weight \(z_v\) charges the projected local kinetic energy and test by \(d_v\) after summing the starts. The two orthogonal components split the kinetic charge, so
\[
              \sum_\alpha\|A_i F_{i\alpha}\psi\|^2
                     \le d_* \langle K_i+Y_i\rangle .
\]
Here \(Y_i\) denotes the two sets of endpoint failures in the transported comparison.

Let \(\Pi_i\) project onto the conditional scalar vacuum in the ring, leaving the fixed registers and data unrestricted. In a conditional block of probability \(p\) for \(A_i\), \(\Pi_i A_i\Pi_i=p\Pi_i\), \(\|\Pi_i A_i(1-\Pi_i)\|=\sqrt{p(1-p)}\). Thus
\[
       \|\Pi_i b\|\le\sqrt{H_f}\|A_i b\|+\sqrt{H_f-1}\|(1-\Pi_i)b\|.
\]
Sum in direct-sum norm on \(b=F_{i\alpha}\psi\). The scalar vacuum lies in each \(\Pi_i\) range. The ring inverse gap bound, orthogonality of failures at the same site and six occurrences of each kinetic group give, for \(\xi=\langle\Omega|\psi\rangle\),
\[
 \left(\sum_{i,\alpha}\|F_{i\alpha}\xi\|^2\right)^{1/2}
 \le (\sqrt X+\sqrt Y)\sqrt{\langle K+\sum_iY_i\rangle},
 \quad X=H_f d_*,\quad Y=6(H_f-1)G.
\]
On the complement of (14) in these coordinates \(P_*\xi=0\). The left side therefore dominates \(\|\xi\|\), and \(\|\psi\|^2-\|\xi\|^2\le G\langle K\rangle\). Combining these inequalities gives the first inverse gap bound, improved in §13, using
\[
 \left\lceil G+X+Y+2\left\lceil\sqrt{XY}\right\rceil\right\rceil=1\,511\,320. \tag{15}
\]
For checking the scale, the individual ceilings of \(G,H_f,d_{c_0},d_{c_5},X,Y\) are \(20437,5,45744,54973,273454,487328\). The calculation uses exact fractions before rounding. Compare against one for wrong numbers and collisions and \(1/8\) for unused directions. This proves a bound on the full gap. It does not predict the lightest excitation.

## 10. Phase, degeneracy and status

Conjugate back to (14)'s canonical coordinates by a bounded-depth unitary path. Compare by straight interpolation to a sum of the independent data term \(E\) and the scalar clock Hamiltonian. On the full clock tensor product use unit penalties for a wrong local number or unused position and a unit penalty per collision. Apply the tree terms on number-one position spaces, with a crossing edge enabled only for a nonholding partner. Use holding indicators equal to zero off the 41 positions. Each permitted word has exactly the scalar dynamics above. The good space reduces these terms, all bad sectors cost at least one, and this auxiliary model has exactly the same kernel as the conjugated Hamiltonian. The common-kernel interpolation is bounded below on its complement by the smaller endpoint gap.

Scale all tree ratios simultaneously by \(\lambda\) down to zero, keeping rates fixed. For \(\lambda>0\), \(c\) cannot increase because each ratio of a descendant mass to a path-edge child mass only acquires nonnegative powers of \(\lambda\). Every suffix begins at depth \(k+1\) and all preceding positions have depth at most \(k+1\). Thus each normalized suffix mass cannot increase either. The clock bound is uniform. At zero every nonroot legal position pays its incoming edge rate and the clocks have a unique product vacuum. The data Hamiltonian has the usual Levin–Wen kernel and can be joined to the vertex plus guarded flux presentation by the same common-kernel argument. All steps have bounded support and strength independent of periods. The phase path can include many-body terms. This argument does not invoke stability of the unperturbed gap under arbitrary perturbations.

The self-dual positive spherical fusion input has \(\tau^2=1+\tau\), \(F\) as above, and a nondegenerate braiding
\[
       R^{\tau\tau}_{1}=e^{-4\pi i/5},\qquad R^{\tau\tau}_\tau=e^{3\pi i/5}.
\]
The squared exchanges exclude a transparent \(\tau\). The string-net and center identifications use [Kitaev–Kong](https://arxiv.org/abs/1104.5047) §§3,5, [Kirillov](https://arxiv.org/abs/1106.6033) Theorems 5.1,6.4 and [Balsam](https://arxiv.org/abs/1012.0560) Theorem 2.2. By modular factorization, e.g. [DMNO](https://arxiv.org/abs/1009.2117) (11),
\[
 Z(\mathrm{Fib})\simeq\mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev},
 \qquad \mathrm{FPdim}=D^2=5d^2\notin\mathbb Z .
\]
Cutting the torus supplies one endomorphism line per simple, hence dimension **four**. This is a category-level L2 identification via the gapped path. [Round 8 scalar verification](results/r8_category.log) checks the actual unitary gauge for [Fib](results/Fib.json) and [its reversed double](results/ZFib.json) with the frozen autoTQFT scalar predicates. Both sets pass pentagons, invertibility, duality bubbles and both hexagons. The script checks the componentwise data and inverse exchanges, with 25 fusion entries, 161 F entries and 18 R entries for the double. It uses the Python scalar interface for these presentations, without the native Julia pipeline.

**Scope.** Exact kernel, explicit full gap and phase path at a fixed finite coupling. There is no unproved perturbative step or perturbation order. This exceeds the requested control on the ground phase. An exact solution of all excited sectors by extensive conserved quantities in the strongest R0 sense remains open. No R1 expansion or claim of microscopic robustness to arbitrary calibration errors is needed for the result. Translation invariance, body order, site dimension and one overall energy scale hold. The diagrammatic \(F\) has a structural origin, but the detailed signed quadratures are engineered. Ordinary lattice symmetry does not enforce them. In particular the requested small, natural material cell is not achieved. The dimension minimum in this construction is for **grouped** positivity. It does not resolve termwise qutrits.

## 11. A146 · reducing the number of distinct pairs from 62,807 to 2,705

Use this version to reduce wiring. Change **only (2)**. Let \(N_A=\sum_{x=0}^{23}n_x\) in the cell, including the entire stem and all six main nodes. Use
\[
       \mu_0(1-N)+3N_A(N_A-1),\qquad \mu_0=1/1024.                        \tag{16}
\]
Thus each pair among those 24 spins has coefficient 6 from this term. Include (16) **in the same positive group as all of (6) and (7) at this cell**. It need not be positive separately. A144 retains the unit number square throughout. Both have the same Hamiltonian on the entire correct-number sector. Either gives the same gap guarantee.

Here is a proof on all the other sectors. Write \(G_i\) for the sum of (6) and (7) alone, with scalar checks at entry and terminal included. Let \(s_A,s_L\) denote vectors of annihilators on the first 24 spins and remaining 324 respectively. By (9)–(10), \(\langle G_i\rangle\ge\|s_L\psi-Ys_A\psi\|^2/8\), where \(Y\) concatenates the linear maps from §5. Each block contributes its Gram matrix on its endpoints only. In the combined \(Y^\dagger Y\) the largest diagonal is \(2\mu_{\rm move}(4)<23\), including comparison against the two end nodes. Hence
\[
                N\le47N_A+16 G_i
\]
as a form, by the squared triangle inequality. In number sector \(m\), \(\sum_x s_x^\dagger G_i s_x=(m-1)G_i\). To verify this use a factorization into squares of annihilator rows with data coefficients. The rows commute with all \(s_x\), and their range has \(m-1\) particles. Apply the preceding form to \(s_x\psi\) and sum first over all \(x\), then separately over \(A\), bounding the latter sum of the positive energy terms by the former. This gives
\[
 \begin{split}
 m(m-1)&\le47(m-1)N_A+16(m-1)G_i,\\
 (m-1)N_A&\le47N_A(N_A-1)+16(m-1)G_i.
 \end{split}
\]
For \(m\ge2\) this implies \(m\le2209N_A(N_A-1)+768G_i\). Since \(2209\mu_0\le3,\ 768\mu_0\le1\), the combined group costs at least \(\mu_0\). At zero particles the same floor holds trivially. This is still above (15). All these inequalities allow entanglement with all other cells. The small chemical coefficient and high degree remain costs, even though the cross-cell density interactions need only short prefixes.

[Expanded file](results/r8_pairs.json), [export](scripts/r8_pairs.py), [independent decoder](scripts/r8_pairs_check.py), [output](results/r8_pairs_check.log). The A146 constant is \(3073J/1024\) per cell. A row [type, x, y, c] gives one Hermitian operator with coefficient number c, zero-based. The corresponding array [a,b,g] means \(a+b\sqrt g\) with quartics encoded by coefficient lists starting at degree zero and trailing zeros omitted. The empty list is zero. Use the positive root. Types N, NN, T give \(n_x,n_xn_y,T_{xy}\) within the cell. E0,E1,E2 give \(n_{i,x}n_{i+D_k,y}\) in direction k. NX,NZ give \(n_x X_y,n_x Z_y\) on the named shared data edge. All rows are translated, once each, with common multiplier \(J\). In particular T already includes both directions. The file has 3,350 nonconstant operator coefficients on 348 clock sites and 2,705 distinct pairs per translate. The largest degree is 641 on a shared data site. A144 adds 60,102 further distinct pairs. The checker reconstructs the diagonal functions from the actual number and Pauli coefficients, tests the off-diagonal signs, recovers every directed displacement contribution, and verifies the norm estimate.

## 12. A147 · a sufficient obstruction for termwise qutrits

Here is a separate restriction useful for drawing further cards. It does not assume a clock. Take any two-body Hamiltonian including possible fields and a density matrix \(\rho\) with support equal to its entire ground space. On a connected spanning graph with at least one vertex of degree at least three suppose
\[
                    S(ij)\le\min\{S(i),S(j)\}                               \tag{17}
\]
on every graph edge, with von Neumann entropies in \(\rho\). The graph need not contain every physical interaction. Then the ground space is spanned by **mutually locally orthogonal product words**. At distinct words, the local vectors are orthogonal at every site. In particular any rank greater than one is distinguishable at a single site.

**Proof.** At the branching site \(i\) choose three distinct neighbors \(j,k,l\). Purify \(\rho\) and let \(T\) include everything except \(i,j,k\), including \(l\) and the purifier. Strong subadditivity and purity give
\[
           0\le I(i:T\mid j)= S(i\mid j)+S(i\mid k)\le0 .
\]
Thus \(i,T\) have a separable marginal by [Hayden–Jozsa–Petz–Winter](https://arxiv.org/abs/quant-ph/0304007), Corollary 7, hence the \(il\) marginal is separable. This four-vertex star is the smallest test.

On any such separable edge \(AB\), both conditional entropies vanish by concavity and (17). Take a decomposition into pure product states \(|a_x b_x\rangle\) of positive weights, recording its label in \(X\). Then \(I(A:X\mid B)=S(A\mid B)-S(A\mid BX)=0\). The equality recovery map from \(B\) to \(AB\) in the same reference, (11), must take every \(b_x\) projector to the corresponding product projector. Fidelity monotonicity forces \(a_x,a_y\) to be equal as rays whenever \(b_x,b_y\) overlap. Interchanging the systems gives the converse. After merging duplicates the pairs are orthogonal on both sites.

Tracing out \(B\) now leaves \(A\) classical in this basis jointly with every remaining site. Indeed positivity forces the original state into the span of the matched pairs tensored with the other sites, and all cross-label terms vanish upon tracing \(B\). Every further edge from \(A\) is therefore separable, as are those from \(B\). Reapply the same proof. The bases agree on shared supports even in degenerate eigenspaces, since conditioning on the new partner produces pure projectors diagonal in the inherited basis. Propagation along a spanning tree leaves the support inside the span of product words indexed by one common label.

Dephasing this last label leaves **all** one-site and pair marginals unchanged, because at least one unobserved site is orthogonal between words. It therefore preserves the mean ground energy even with signed interactions. Each product word of positive weight is itself a ground state, and the support hypothesis finishes the proof.

**Qutrit corollary.** In a termwise positive qutrit parent, suppose the normalized ground projector has all one-site marginals \(I_3/3\) and on such a spanning graph the allowed pair subspaces have dimension at most three. The pair entropies are at most \(\log 3\), hence (17) holds. The ground space consists of exactly three product lines and their span. In particular even an \(SU(2)\)-invariant spin-one system with these small allowed subspaces cannot have a locally indistinguishable torus multiplet. The spin-one single-site hypothesis follows by Schur's lemma for the invariant mixed ground projector. A uniform bound on the *rank of the forbidden term* by three would be a different assumption. Without (17) there is no general qutrit conclusion here. The proof also explains the branching hypothesis. A cycle of maximally entangled bonds with two local factors per site has equal one-site and adjacent pair entropies for equal factor dimensions and a unique entangled pair-parent ground state.

## 13. A148 · stronger gap on the same Hamiltonians

Three refinements of §9 give the headline result. All changes are in the comparison proof. [The exact calculation](scripts/r8_sharp.py) first checks (15), then uses the same three matrix inequalities of §7 with \(1/9\) on both intermediate leaves and \(21/200\) on the crossing in (13). [Rational pivots](results/r8_sharp.log) again certify positivity. Other rates and all masses are unchanged. In this section use \(c,G,d_v\) at these revised rates.

**One failed test suffices.** Replace the endpoint penalties by the lower penalties \(F_{i0}=1-Q_i,\ F_{i1}=Q_i-P_i\) at their respective positions. All these data projections commute by §6. This *lower* operator decomposes into simultaneous failure sectors. In the all-success sector use the scalar gap \(1/G\) on the orthogonal complement of the vacuum. In any other sector select just one failed test at \(i\) with position \(v\). Write \(E_i\) for the expectation of \(K_i\) plus the position penalty there, and \(E_R\) for the kinetic energy of the six neighbors. Use \(B_R\) for a uniform ring inverse gap and \(H_R\) for an upper bound on the conditional reciprocal probability of \(A_i\), now keeping all ring interactions. The pinning and conditional projection inequalities of §9 give
\[
 \|\Pi_i\psi\|\le \sqrt{H_R d_v E_i}+\sqrt{(H_R-1)B_R E_R},
 \qquad \|(1-\Pi_i)\psi\|^2\le B_R E_R.
\]
The terms in \(E_i\) and \(E_R\) are disjoint. Cauchy–Schwarz on the two square roots, followed by adding the orthogonal component, gives
\[
                 \|\psi\|^2\le H_R(d_v+B_R)(E_i+E_R).                     \tag{18}
\]
In particular there is no multiplicity cost for summing over the centers.

**Ring mixing.** Use Hamming distance weighted by \(m_j=(5,9,5,3,3,6)_j\) on neighbors \(i+D_j\) in §1 order. A change at \(j\) can affect only \(j+1\) and \(j-1\) among the moving cells. Those cells see the changed neighbor in directions \(j-1\) and \(j+1\), respectively. Thus the largest weighted column sum is
\[
  \max_j\frac{m_{j+1}t_{j-1}+m_{j-1}t_{j+1}}{m_j Z_1}
    =\frac{98509130254693943808}{318678828065893031411}<31/100 .
\]
As in §9 this gives \(B_R=c/(1-31/100)\) for any compatible fixed exterior, including a fixed center.

**Availability on the ring.** Order its sites by the direction \(k=j+3\bmod 6\) from the site back to the center. Outside the ring each fixed holder imposes an upper cutoff. Write \(i_k\in\{0,\ldots,6\}\) for the earliest such cutoff, 6 if none, and \(p_b=Z_1-t_b\) for \(b<6,\ p_6=Z_1\). Thus \(p_b\) is the available mass before holding bond \(b\). In the transfer matrix for site \(k\), rows are the incoming bit indicating a hold by the previous site toward this one. Columns are this site's hold toward the next. For rows 0 and 1 respectively set
\[
 q=p_{i_k}\quad\text{or}\quad q=p_{\min(i_k,\, (k+1)\bmod6)}.
\]
The row is \((\min(q,p_b),\max(0,q-p_b))\) with \(b=(k-1)\bmod6\). This follows by splitting the allowed prefix before and after the outgoing threshold. Trace the cyclic product for the partition sum. Imposing \(A_i\) replaces \(i_k\) by \(\min(i_k,k)\) everywhere. The ratio of the first trace to the second bounds the needed inverse probability, with equality for realized cutoffs. Both traces are positive by the all-root word. The script uses a common integer scale, checks **all \(7^6=117\,649\)** cutoff tuples and takes the largest ratio for \(H_R\). It is below \(2377/1000\).

The ceilings of \(c,G,B_R,d_{c_0},d_{c_5}\) are \(2334,13586,3382,28266,37496\). With [the unrounded fractions](results/r8_sharp.json),
\[
        \left\lceil\max\{G,H_R(d_*+B_R)\}\right\rceil=97\,147 .
\]
The other inverse floors are at most \(1024\) for incorrect numbers, \(1\) for collisions and \(8\) for unused directions. This proves \(\Delta\ge J/97\,147\) on the periodic tensor product for both A144 and A146.

## 14. A149 · upper bound in the physical Hamiltonian

For \(n=L_xL_y\), eigenvalues counted with multiplicity from 1 obey
\[
 \boxed{\quad J/97\,147\le\Delta=\lambda_5(H)
                 \le\lambda_{4+n}(H)\le J/25\,325 .\quad}                    \tag{19}
\]
This locates an extensive number of low levels. It does not identify an eigenbasis.

Use the one-puncture calculation [A69](FLAGSHIP_A23.md), with the same honeycomb normalization as (11). In vertex-admissible data impose all flux checks except the one at \(i\). The image is the string-net space with one unfilled puncture by [Kirillov](https://arxiv.org/abs/1106.6033), Theorem 3.9 and Lemma 5.3, applied by filling all the other vertices of the dual triangulation. Retriangulate as a rectangle with opposite sides identified and a diagonal. Both triangles see the same triple of self-dual labels, allowing \(000,011,101,110,111\). Thus the image has dimension five. Its line perpendicular to the torus vacuum has a unit vector \(\zeta_i\) failing only \(P_i\), since the projections commute. In particular \(Q_i\zeta_i=\zeta_i\).

On the eleven spine edges in their natural order choose
\[
 \alpha=35/208,\qquad
 R_k=\begin{cases}1/(\alpha r^{2k})&1\le k\le6,\\
                   1/r^{12}&7\le k\le11,\end{cases}\qquad
 f_j=\frac{\sum_{k>j}R_k}{\sum_{k=1}^{11}R_k},\quad 0\le j\le11 .
\]
All leaves inherit the parent's value. Use
\(\Psi_i=\mathcal U(f(\eta_i)\Omega\otimes\zeta_i)\).
This vector is nonzero at root and orthogonal to (14). The endpoint tests annihilate it because \(f_{11}=0\) and all other required tests pass. The intermediate equations \(y_l=Y_l\) remain exact, since the two decoded leaves of each transfer carry their respective endpoint multiples and \(Y\) is linear on their direct sum. Thus each transfer costs exactly its endpoint difference squared times the corresponding mass by (10). All moving groups away from \(i\) still vanish. A change of the profile at \(i\) is constant on each pair mixed by \(U_{\rm ex}\), and the data operations at \(i\) have identical holding status. Consequently the equations at a moving neighbor still hold with its fixed partner. Simultaneous data operations at greater separation commute as in §8.

Here is the extra check needed for the *physical* exclusion energy. For the step \(k\) at \(i\) the unscaled state obeys the kernel equation (5) for every fixed partner position. Multiplying its first three components by \(f_{k-1}\) and its last by \(f_k\) therefore costs only
\[
      (f_k-f_{k-1})^2\,(M_y)_{vv}\ \|\psi_v\|^2
\]
in that slice, with \(\psi_v\) the unscaled physical exit amplitude. There is no exit for class 3. Class 0 has coefficient \(\alpha\). Classes 1 and 2 at this exit occur together, since the two intermediate positions have the same statuses, with identical data. Their canonical amplitudes \(A,B\) have been rotated to \(h,h\) by the hold at \(v\). Hence their total mass is unchanged and their averaged coefficient is
\((595+245)/(2\cdot2704)\le\alpha\). This averaging may be done **before** partitioning by the available center prefix, since that prefix agrees for the two partners. The argument includes the shared endpoint \(c_0\), where no endpoint transport has yet occurred. It uses the physical quadratic forms, without reversing a lower comparison.

For a fixed allowed environment with \(k\) enabled thresholds before the first cutoff, strip off its common product weight. Write \(M_j'\) for one plus the sum of the leaf masses relative to \(c_j\), using §5. With \(\delta_j=f_j-f_{j-1}\), the cost divided by \(J\) and the squared norm on this slice, grouping the equal-status intermediate pairs as above, are bounded and given respectively by
\[
 \begin{split}
 C_k&=\sum_{j=1}^{k}\delta_j^2/R_j+
              [k=6]r^{12}\sum_{j=7}^{11}\delta_j^2,\\
 W_k&=\frac32\sum_{j=0}^{\min(k,5)}r^{2j}f_j^2+
              [k=6]r^{12}\sum_{j=0}^{5}M'_j f_{6+j}^2 .
 \end{split}
\]
The factor \(3/2\) includes both intermediate leaves even at a blocked threshold. The [direct calculation](scripts/r8_upper.py) checks the four kernel slices, joint costs and [seven exact quotients](results/r8_upper.json). The largest \(C_k/W_k\) occurs at \(k=6\), with reciprocal greater than 25,325. This proves the gap upper bound. For different centers the trials are orthogonal by the distinct failed data tests. The mixed energy entries vanish too, since each positive group can have a nonzero expectation on at most the trial centered on its moving site. Min–max on their span with (14) proves (19).

## 15. What termwise qutrits can and cannot do here

### A150. A local controlled sign with two active qutrits

Take qubits \(S,C,T\) and qutrits \(A,B\) with basis \(0,1,2\). The following local calculation tests the possibility of an entangling step. All constraints are termwise positive pairs. For a row equation add \(J\) times the squared norm of its residual. On \(S=0\) forbid nonzero \(A\) or \(B\) by separate pair projectors. On \(S=1\) equate components 0 and 1 of \(A\) by a pair row. Add equations \(A_2=Z_C A_1,\ B_2=Z_T B_1\), where subscripts denote components of the wave function with the other registers free. Finally on \(AB\) add
\[
                2\psi_{10}-\psi_{11}-\psi_{12}-\psi_{21}+\psi_{22}=0 .
\]
In a sector \(Z_C=u,\ Z_T=v\), \(u,v=\pm1\), the activated kernel is a line with array
\[
           (1,1,u)^t(1,g,gv),\qquad g=(1+u+v-uv)/2 .
\]
Indeed after imposing the single-index equations the \(AB\) row says \(1=g\psi_{01}\) for unit input at 00, and \(g^2=1\). Thus 01 carries a controlled sign, and the array has squared norm nine. In the idle sector only 00 survives. If desired add the \(S=1\) pair check \(B_0=B_1\), which rejects precisely the activated \((-1,-1)\) sector. [The rational rank check](scripts/r8_termwise.py) verifies every sector. This uses simultaneous occupancy of both qutrits, outside the two-level ratio test A135.

The selector is conserved, so an unconstrained idle sector remains. A direct hop on just \(S\) and a separate clock would compare identical \(AB\) configurations across its two settings. In particular the activated 01 amplitude would have to vanish because the idle one vanishes. This fails for every nonzero input. The result is a local identity only. A compatible clock that enters and leaves this space while enforcing all positive pair constraints is open.

### A151. A single excitation forces local distinguishability

**Theorem.** Suppose a pure ground vector of a termwise frustration-free pair Hamiltonian has exactly one occupied site among a set \(C\) of sites. Each of these sites has a fixed one-dimensional vacancy and an arbitrary orthogonal occupied space. At least three different positions occur with nonzero probability. There is no assumption on the data outside \(C\), on the dimension of the occupied spaces or on conservation of the occupation by any term. Then some single-site occupation has different expectations on two ground vectors. More precisely, if \(m\) positions occur, the difference can be taken at least \(1/m\).

**Proof.** Subtract the minimum of each term, so every term annihilates the vector. Write
\[
  \Psi=\sum_{p\in C}\Psi_p,\qquad
  \Psi_p=\sum_\alpha |p,\alpha\rangle\,v_{p\alpha},\qquad
  V_p=\operatorname{span}\{v_{p\alpha}\}.
\]
Here \(|p,\alpha\rangle\) has level \(\alpha\) at \(p\) and vacancies elsewhere in \(C\). The \(v_{p\alpha}\) live on the entire exterior. Any term on two sites of \(C\) annihilates their double vacancy by conditioning on a third occupied position. Any term missing \(C\) annihilates each \(V_p\). A term meeting \(C\) only at \(p\) annihilates the vacancy at \(p\) tensored with \(\sum_{q\ne p}V_q\), by resolving the occupied spectator \(q\). It also kills \(\Psi_p\) separately by projecting all other sites of \(C\) to vacancy.

Consequently every exterior vector in
\[
                       \bigcap_{p\in C}\ \sum_{q\ne p} V_q                  \tag{20}
\]
lifts with **all** sites of \(C\) empty to a common zero. If (20) is nonzero, compare a normalized such vector with \(\Psi/\|\Psi\|\) at a most probable position. Otherwise \(V_p\cap V_q=0\) for any two distinct positions, since each such intersection is contained in (20). A term supported on \(p,q\) annihilates \(\Psi_p+\Psi_q\) after conditioning the other positions to be empty. Its two outputs belong to the pair space tensored with \(V_p\) and \(V_q\), respectively. These spaces have zero intersection, so both outputs vanish. All terms now annihilate every branch \(\Psi_p\) separately. Two different nonzero branches give occupation difference one. This completes the proof. The reasoning still allows terms with arbitrary exterior support if they meet at most one site of \(C\), as long as terms meeting two of its sites have no other support.

This includes qutrits with two occupied levels. In particular it excludes any exact code detecting all single-site errors with this property in even one of its vectors. [Small tests](results/r8_termwise.log) check all pair supports in a three-qutrit clock with one exterior qutrit, both with partial exterior overlap and with distinct nonorthogonal exterior lines. Two positions would be insufficient for the theorem, as a single pair projector can select their coherent one-particle line. Multiple empty levels, for example distinct waiting and passed letters, are outside the hypothesis.

### A152. An exponential penalty for retaining this encoding

For the exact qubit vacuum (14), take \(C\) to be the 348 clock spins in any cell. Resolve its first three physical positions 0,1,2. In terms of the two exterior parts of the root slice according as the first neighbor does or does not hold, ordered **free then holding**, the rows are
\[
                      (1,1),\quad (A,h),\quad (B,h).
\]
All three positions are nonholding with identity data transport. Only the first intermediate rotation depends on the neighbor. Every two rows span the root row, as checked in [the calculation](scripts/r8_termwise.py). Thus the root slice belongs to (20). One can replace the entire clock by vacancies after conditioning it to root. The same relations on all other cells survive each such contraction, since it acts only on their exteriors. All-root amplitude is nonzero on every nonzero input datum.

It follows that **any** termwise frustration-free one- and two-site parent whose ground space contains (14) has dimension at least \(4\cdot 2^{L_x L_y}\). Each subset of deleted clocks gives four independent vectors by projecting all remaining ones to root, and different subsets have orthogonal number patterns. This strengthens the earlier [A58](FLAGSHIP_A23.md) deletion argument for the present encoding. A Hamiltonian with different ground vectors, such as a qutrit history outside the single-excitation hypothesis, remains possible.

## 16. Reproducing the checks

From this thread directory run `zsh scripts/r8_run.zsh`. It sources `../theory.env` and runs the frozen Python interpreter with bytecode disabled. The offline sequence uses one job at a time. Every job runs under `/usr/bin/time -l`. In this sandbox Darwin can print elapsed time and then deny access to `kern.clockrate`. The wrapper stores the Python exit status separately from that timer status. [Resource recording](scripts/measure.py) also uses the kernel's peak RSS counter and a wall alarm at 840 seconds. See [per-job statuses](results/r8_replay.tsv) and [the audit](results/r8_audit.log).

* [Build](scripts/r8_build.py) the block parameters and [expand](scripts/r8_pairs.py) the sparse choice. [Decode each pair coefficient](scripts/r8_pairs_check.py) against its physical block and [eliminate those blocks independently](scripts/r8_check.py) against (11). The decoder checks the printed gate extensions on all control words, including forbidden sectors. The first development pass caught a wrong generator normalization of the final digon. The corrected denominator is \(D=1+d^2\) in (8), also tested explicitly by the decoder.
* [Base gap](scripts/r8_gap.py), [improved gap](scripts/r8_sharp.py), [upper bound](scripts/r8_upper.py). A [separate calculation](scripts/r8_cross.py) derives the distances by exchanging the edge and position sums. For an independent test of the ring geometry it takes all \(7^6\) tuples of hold counts and uses the actual lattice displacements to reject collisions. Exactly 29,601 tuples survive. It then forms all six-dimensional prefix sums and obtains the same worst ratio as §13, attained at six unconstrained cutoffs. It also translates the fully expanded Hamiltonian onto a \(10\times10\) torus. [This gives](results/r8_cross.log) 35,100 sites, 270,500 distinct pairs and maximum degree 641.
* [Termwise examples](scripts/r8_termwise.py), [braided data](scripts/r8_category.py), [cached search screen](scripts/r8_screen.py). The latter uses saved responses with no network traffic. [The audit script](scripts/r8_audit.py) checks the replay against [seven recorded files](results/r8_data.sha256), the resource records, links and card list. It checks the presence and consistency of the proof outputs. The analytic implications are given in the preceding sections.
