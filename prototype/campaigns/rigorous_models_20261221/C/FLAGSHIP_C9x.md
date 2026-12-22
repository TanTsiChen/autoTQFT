# C98 · Cyclic gauging across a chiral dimer

**Round 9 addendum.** [Torus transport from the signed Majorana lattice](TORUS_R9.md) derives the limiting band S and T and gives an alternative conditional category argument. The original spectral solution requires one excitation per port **and per clock**. The remaining general ribbon and anomaly hypotheses are listed in the addendum.

**Spectral theorem.** On a lattice with periods $(L,L),(L,-L)$ in primitive cell coordinates, for **every integer $L\ge12$**, the first 35 eigenstates form a band of width at most $16JL4^{1-L}$. The gap from its **top** to the rest of the entire spin spectrum exceeds $J/240$. There are 24 sites per primitive cell. In particular the bound is $J/(10n_{\rm cell})$ for the stated design. No asymptotic family in the number of layers is meant. Period here counts tilted translations, the same convention used for C83. The area is $2L^2$ cells. The proof does not assert this threshold on axis-aligned primitive tori.

**Order.** Under Kitaev's sixteenfold identification and the usual ordinary permutation gauging on space-time covers, the result is the prime cyclic orbifold of three positive Ising theories, $c_-=3/2$, rank 35 and global FP dimension 576. There are 264 ordered multiplicity-two triples. Sections 7–9 supply the previously missing **complete N, F and R of C83 as well**. An [independent reader](scripts/c98_reader.py) checks every entry including the units by equality of intertwiners. The physical assignment and the algebraic verification are logically separate.

**Scope.** R0 in the invariant single-occupancy block on every connection, containing the entire spectrum strictly below $E_1+J$. L1 in the conventional Kitaev and finite-gauging framework. The high-energy multi-occupancy problem is not solved in general. The spectral result requires neither a hypothesis on those energies nor the category identification. The elimination is exact at finite couplings and uses no Schrieffer–Wolff limit. Engineered three-site interactions remain an important cost.

## 1. All microscopic terms

![Primitive cell, clock program and comparison strip](results/r7/c98.svg)

Let $J>0$. Sites A and B below denote triangles, each with three separate four-level sites. The honeycomb edges go from $A_i$ to $B_{i+d_a}$ with $d_0=0,d_1=x,d_2=y$, the last two primitive unit vectors. The two vertices in a cell share **one** cyclic frame, obtained by using the matching of color 0 to identify the sheet indices. Write $j\in\mathbb Z/3$ for sheets and $a\in\mathbb Z/3$ for corners. There are two directed intercell edges per cell. Each has a trit $g_e$ and two ports, at its left and right ends. Its shift $T_e$ advances $g_e$ by one. It transports right sheet j to left sheet $j+g_e$. Thus the four ports belonging to cell i are A1, A2 on outgoing links and B1, B2 on incoming links.

| Registers per cell | Four levels | Three levels |
|---|---:|---:|
| A and B sheet triples | 6 | 0 |
| Two intercell links | 0 | 2 |
| Four ports | 8 | 4 |
| One clock | 4 | 0 |
| Total | 18 | 6 |

The [machine table](results/r7/c98_cell.json) lists the columns, addresses, moves and control pairs. [Generator](scripts/c98_cell.py) and [independent test](results/r7/c98_local_reader.txt) use the following conventions.

**Triangle fields.** A site $v,j$ has four basis vectors $w=(w_0,w_1,w_2)\in\{\pm1\}^3$ with product $+1$. $A_{v,a,j}$ measures $w_a$. $C_{v,a,j}$ flips $w_a,w_{a+1}$ with amplitude $i w_{a+1}$. In the three-spin presentation these are the restrictions of $Z_a,X_aY_{a+1}$ with $XY=iZ$. The ordered product $C_0C_1C_2=-i$ selects chirality locally with no triangle projector.

**Occupied levels.** In a cluster with registers containing vacancies and occupied levels let $D_u$ project on level u on its own register. Write $E_{v u}$ for the matrix unit $|v\rangle\langle u|$ within a register and for $|\varnothing,v\rangle\langle u,\varnothing|$ on the source and destination registers if distinct. All other registers see identity, even on invalid words. Write $n=\sum_uD_u$. A port has occupied levels numbered 0 through 7 in groups of sizes $(3,3,2)$. Their words $q(u)$ are the three triples with one plus, then the three with one minus, in order of the exceptional position, then the all-plus and all-minus words. Let $f_j$ flip bit j of this address and let r advance the exceptional index cyclically, fixing the uniform words. Define
$$
 Z_{p,j}=\sum_u q_j(u)D_u,\qquad X_{p,j}=\sum_u E_{f_j(u),u},\qquad W_p=\sum_u E_{r(u),u}.
$$
X is an ordinary one- or two-site hopping sum. Both Z and W are additive one-site operators. At $n_p=1$ these are exactly the three logical Pauli pairs and their cyclic permutation. This alternative to the C83 majority port removes the three-site transverse flip and the separate three-site legal-word test.

**Clock.** Four four-level registers have three occupied levels apiece, consecutive groups in $t=0,\ldots,11$. Let $B_{it}=E_{t+1,t}$ cyclically. The clock step is $B_{it}M_{it}$. A transposition $S_{v,ab}$ swaps the two whole triangle sites a and b at v, with a,b now sheet indices. For port p on e write $U_p=T_e^{\epsilon_p}W_p$, with $\epsilon_A=1,\epsilon_B=-1$. Each row of the table uses a different clock register.

| Source positions | First M | Second M | Third M |
|---|---|---|---|
| 0,1,2 | $S_{A,12}$ | $S_{B,12}$ | 1 |
| 3,4,5 | $S_{A,01}$ | $S_{B,01}$ | 1 |
| 6,7,8 | $U_{A1}$ | $U_{A2}$ | 1 |
| 9,10,11 | $U_{B1}$ | $U_{B2}$ | 1 |

Let $\pi_{v,t}$ send an original sheet to the location after the transpositions on v strictly before t, with $\pi_{v,0}=\mathrm{id}$. Write $r_{p,t}$ for the number of preceding $U_p$ and $m_{p,t}(j)=\pi_{v,t}(j-r_{p,t})$. At position t the positive-sign contact operator is
$$
 D^{\rm mat}_{it}=
 \sum_j A_{A_i,0,\pi_{A,t}(j)} A_{B_i,0,\pi_{B,t}(j)}
 +\sum_{p=va\,\text{at }i}\sum_j A_{v,a,m_{p,t}(j)}Z_{p,j}.
$$
There is no clock or vacancy test inside this definition. With $\Pi_{e,g}=|g\rangle\langle g|$ the Hamiltonian in units of J is
$$
\begin{split}
 H/J={}&-\sum_{v,a,j}C_{v,a,j}-\sum_{p,j}X_{p,j}
 -\sum_{e,g,j}\Pi_{e,g} Z_{l(e),j+g}Z_{r(e),j}
 -\sum_{i,t}D_{it}D^{\rm mat}_{it} \\
 &+\sum_i\left[2-\sum_t(B_{it}M_{it}+M_{it}^\dagger B_{it}^\dagger)\right]
 +20\sum_{h\ {\rm port\ or\ clock}}(n_h-1)^2 . \tag{1}
\end{split}
$$
Here $l(e),r(e)$ are the two ports. The first two sums use one and at most two sites. The penalty is $20(1-\sum_s n_s+2\sum_{s<s'} n_s n_{s'})$ within a cluster, with $n_s$ the occupied projector of register s. This is a pair blockade with a chemical potential. The contact and link terms use at most three sites after expanding the additive signals. Hops between clock registers are bare two-site transfers. Within a register each move has one clock site and at most two other sites.

**Physical interpretation.** The three-site terms condition a pair interaction on one occupied level or one discrete charge. For the swap, $S=1-2P_{\rm antisym}$ changes the sign of a local tunneling amplitude in the antisymmetric two-ion multiplet, a Hund-type exchange selection. For transfers, resolve the active port register and the link shift in their cyclic eigenbases. On an occupied port eigenlevel the hop has the phase of the sum of the two signed charges modulo three. On its vacancy the corresponding summand vanishes. This is a charge-dependent tunneling phase, forced by gauge transport. The diagonal contacts are occupation-selected pair energies, equivalent after expanding signs to conditional blockade energies. The phase $i$ in C fixes the Pauli orientation. All bare coefficients have integer real or imaginary parts in the column basis. Only J and the exclusion ratio need be chosen. A possible platform is superconducting multilevel circuits or ion qudits with conditional exchange. The three-site charge-selective and sign-selective gates are a real device requirement. The blockade alone does not generate them. There is no microscopic hardware synthesis or claim of a purely pairwise spin Hamiltonian.

## 2. Physical projection and the full-space penalty

Every n is conserved. In the block with all $n=1$, conjugation by a clock step carries position-t matter to position $t+1$. In fact a transposition permutes both the direct and external contacts, and a port turn advances its index, compensated at its link by the indicated shift. The two shifts on any one link commute. Pulling the fibers back by the products of earlier steps is a local, bounded-depth unitary. Matter becomes independent of t and each clock has just one seam
$$
 G_i=S_{A_i}S_{B_i}\prod_{p\ {\rm at}\ i} U_p,\qquad
 S_v=S_{v,01}S_{v,12}.
$$
The $G_i$ generate commuting order-three gauge transformations. On eigenvalue $\exp(i\phi)$ the costs in J units are $2-2\cos((2\pi h+\phi)/12)$ for $h=0,\ldots,11$. The zero selects the uniform clock with $G_i=1$. Every other cost is at least $1/81$ by $\sin x\ge 2x/\pi$ on the first quadrant.

Here is an energy comparison on **all** other tensor states. Work in a fixed occupation sector. Set $r=n_i$ at a clock and $s=n_p$ at one of its four ports. Replace all bad ports by the product of three logical $X=+1$ states, tracing out their old registers. This gives zero Z expectation and turn one. The following bounds include correlations of the unrepaired systems.

* On occupancy $s=0,1,2,3$ the absolute signal sum is at most $a_s=0,3,4,5$ respectively. An intercell term with any bad end has magnitude bounded by $b_s+b_{s'}$ with $b=(0,0,4,6)$. These statements follow by adding the occupied sign words, or by the 48-word and pair tests in the local reader. The loss of the cell contact is at most $r a_s$ per bad port.
* The original X sum has norm at most $3s$ by hop degrees. A repaired port gains 3. Its one link-turn term changes by at most $s+1$ since $\|W\|\le s$ and the hop and adjoint occupy opposite off-diagonal blocks within one register.
* Then dephase each bad clock in its word basis, keeping just one occupied position or inserting zero when empty. The change costs at most $15|r-1|$ in contacts. The clock hopping lost is at most $2r$ by block row and column sums since the ports have been repaired. Its new expectation is zero.

Thus the net lowering per cell is at least
$$
 \sum_{p:s\ne1}\!\left[20(s-1)^2-r a_s-b_s-(s+1)-3(s-1)\right]
 +[r\ne1]\left[20(r-1)^2-15|r-1|-2r\right].                 \tag{2}
$$
Over the four port counts, excluding a fully legal cell, the minima for $r=0,\ldots,4$ are $5,6,1,36,103$. Hence even one violation costs at least J above the minimum. This comparison is variational and uses the entire tensor Hilbert space. For phase comparisons one can increase the conserved penalties, project terms on the incident good clusters and extend logical unitaries on their orthogonal complements as in [C83 §3](FLAGSHIP_C8x.md). All changes have bounded support, and an increased penalty larger than twice the incident norm sum plus one keeps invalid excitations separated throughout.


## 3. Free solution including the two projections

After undoing the clock, freeze the ternary connection. Each color-0 bond is direct, with generator $A_{A,0,j}A_{B,0,j}$. Each of colors 1 and 2 has the five successive generators
$$
 A_{A,a,j+g}Z_{l,j+g},\quad X_{l,j+g},\quad Z_{l,j+g}Z_{r,j},
 \quad X_{r,j},\quad Z_{r,j}A_{B,a,j}.
$$
They form paths with four interior Majorana nodes. The three $C_a$ at each triangle are the internal edges with cyclic orientation. Orient paths from A to B and map each generator to $i u_{hl} c_h c_l$, with $u_{hl}=\pm1$, $c_h^2=1$. Edges anticommute precisely for one common node. The $-i$ triangle product permits making all internal signs positive. Path signs can be placed on any one edge. Put K equal to the real skew matrix of the signed forward weights and $M=iK$. With the chosen normalization an unrestricted vacuum and positive single-particle costs have energies
$$
 E/J=-P,\qquad P=\tfrac12\operatorname{Tr}|M|,\qquad 2\lambda J\quad(\lambda>0\text{ in }M). \tag{3}
$$

Here is the sector count, including curvature. In a connected component containing m A triangles and m B triangles there are $14m$ nodes and $17m$ generators. Before restricting the triangle words use three spins per triangle. An identity word up to phase must omit every X field, use both or neither contact at every port and at a triangle corner use all three incident bonds or none. Connectivity leaves only the relation taking the internal edges and all nonfield contacts. Its incidence is all ones. The incidence image over $\mathbb F_2$ is the even space with radical the all-ones line. The commutation form has rank $14m-2$. The $3m+1$ cycles are independent as Pauli products, with every character realized at equal dimension by trace orthogonality. Matching cycle phases with the Clifford products fixes signs up to node flips. Fixing $2m$ triangular cycles leaves $m+1$ independent binary cycles acting on $8m$ spins. Each character has dimension $2^{7m-1}$, one irreducible even-Clifford representation. Multiply positions 1,3,5 on the long paths and the direct edges. On spins the result is one by the triangle constraints. On Majoranas it is the product of these signs times the parity in this disjoint pair order. Keep that parity, including when zero modes must be paired. The [one-cell Pauli checks](results/r7/c98_local_reader.txt) cover all nine ternary connections.

For the outer projection, the constant $C_3$ is the stabilizer of every link assignment by connectivity. Choose one representative in each ternary orbit, sum the spin blocks over simultaneous rotations of the binary characters and retain the eigenspace of the global spin permutation with eigenvalue $\prod_i\rho_i$ for chosen gauge characters $\rho_i$. Extend by averaging with the local characters and add the clock costs. This solves degeneracies too. To compute a character trace on a matter eigenspace, take its quadratic occupation projectors, express bilinears as products along paths, insert its binary cycle projector and sum over the permuted blocks. With this projector Q and global permutation S the dimension is $\sum_{a=0}^2(\prod_i\rho_i)^{-a}\operatorname{Tr}(S^a Q)/3$. Each Pauli-word trace factors on the cycles of S. This uses the physical spin action, avoiding a sign choice for a lift to fermions. Extensive gauge-orbit sums of cycle projectors and the clock integrals commute with H.

For spectral comparison alone one may allow all signed cyclic transports $O_e$ on **every** link, including color 0. This does not enlarge the available quadratic energies. Use independent sheet relabelings of A and B to straighten the matching by a local permutation, then put the arbitrary remaining signs in the paths. The signs are free for unrestricted vacua. Call a face bad if the ordered product of the six transports, transposing on reversal, differs from identity. Let b count these original honeycomb faces. At $b=0$ one can straighten locally and decompose the commuting holonomies into flat Bloch twists.

## 4. Flat index, gap and finite-volume estimate

Let $C_{01}=C_{12}=C_{20}=1$ in a three by three skew matrix, $D_k=\operatorname{diag}(1,x,y)$ now with x,y unit Bloch phases. At triangle weight t the zero-frequency endpoint matrix is
$$
 K_6(t)=\begin{pmatrix}tC&D_k\\-D_k^*&tC\end{pmatrix},\qquad
 \det K_6(t)=(1-3t^2)^2+t^2(1-t^2)(6-2\Re(x+y+x/y)).
$$
Indeed the four-node interiors E of the long paths have determinant one, inverse norm at most two and attachment $B_0$ with $\|B_0 E^{-1}\|^2\le2$. Their zero-energy skew Schur complement restores positive direct couplings. The eliminating congruence deforms to identity through invertible congruences and the eliminated blocks are constant after the Bloch phases are assigned at one end. Thus the index is unchanged. At $t=1$ cofactor expansion bounds the absolute row and column sums of $K_6^{-1}$ by $11/2$ uniformly. The full block inverse has norm at most $2+3(11/2)<19$. This holds for every flat twist. The only closing on $0\le t\le1$ is at $x=y=1,t=1/\sqrt3$. In the kernel $(v,-Cv/\sqrt3)$, $v\perp (1,1,1)$, orthonormal compression of the three derivatives of $iK_6$ in $(\arg x,\arg y,t)$ has Pauli coefficient determinant $1/6$ by [C83's exact crossing check](results/r6/c8x_gap.txt). This unit crossing from the dimer reference gives index +1 per sheet with the positive-projector convention of [C57 §3](FLAGSHIP_C57.md).

At positive frequency w eliminate the same interiors from $wI-K$. Write
$$
 d=1+3w^2+w^4,\quad a=w+w(2+w^2)/d,\quad q=1/d,\quad e=a^2+q^2-1=w^2(w^2+1)(w^2+3)/d .
$$
Each long link contributes determinant d, replaces w on both its ends by a, and has effective hopping q. Use
$$
 U=(a^2+q^2)^2+2a^2+1,\qquad A(s)=s^2 U+4sa(a^2+q^2+1)+4a^2+2q^2 .
$$
After removing $d^2$ the determinant per twisted momentum is exactly
$$
 P_0-Q,\quad P_0=A(w)+U,\qquad
 Q=q e(x+x^{-1}+y+y^{-1})+q^2w^2(x/y+y/x).                 \tag{4}
$$
Capital P without subscript denotes (3). The sum N of the Laurent coefficients of Q is $4qe+2q^2 w^2$. Both $d^4(P_0-4N)$ and $d^4(P_0-(1+w^2)N)$ have nonnegative coefficients. Thus $N/P_0\le\min(1/4,1/(1+w^2))$.

The log determinant comparison integrates with $dw/\pi$ to the difference in P, by pairing opposite eigenvalues. Average $\log(1-Q/P_0)$ on a flat twist grid and compare to its plane average. All powers below L agree, since every nonzero period has at least one coordinate of magnitude $\ge L$ and each step changes coordinates by at most one. The tail difference is at most $2(N/P_0)^L/[L(1-1/4)]$ per momentum. Use the second bound once under the integral. For $V=2L^2$ and three twists, with $\bar P$ the flat plane value per cell,
$$
 |P-V\bar P|\le \epsilon_L=8L4^{1-L}\le 3/131072\quad(L\ge12). \tag{5}
$$
The plane value is defined by averaging (3), so frequency-independent normalization terms cancel. This estimate uses the special flat determinant. It does not approximate absolute value near a possible zero of a curved spectrum.

## 5. Curvature cost from one boundary strip

The direct bond permits a reflection through a seam **without any stubs**. The important cancellation below occurs across the strip at small w. Resolving the shortest large-w path alone loses this information.

### Reflection comparison

Cut color 0 at $i_1+i_2=c,c+L$. A strip consists of A triangles on diagonal n, B triangles on diagonal $n+1$ and their two long paths per A. Reflection $(i_1,i_2)\mapsto(c-i_2,c-i_1)$ fixes both cuts pointwise modulo the periods, exchanges A with B and colors 1 with 2. It negates the skew matrix in reflected orders, with mirrored transports. The statement holds also for odd L. Make the cut bonds identity in local signed frames. With $Z_i=\det(wI-K_i)$ for the open halves and $R_i$ their inverse compressions to both boundaries, set $X=R_1^t$, $Y=S R_2 S$, where $S=+1,-1$ on the two seams for the opposite crossing orientations. Schur complementation gives
$$
 Z=Z_1Z_2\det(I+X^tY),\qquad
 Z_{11}=Z_1^2\det(I+X^tX),\quad Z_{22}=Z_2^2\det(I+Y^tY).
$$
The doubles use a whole minus sign on one seam. It cancels twice on every seam face. All copied seam faces are good and the other faces simply duplicate, so the mean bad count is $b-b_{\rm cut}$. These are allowed transports by §3.

X and Y are accretive. For $\mathcal Q(X)=2(I+X)^{-1}-I$,
$$
 \tfrac12\log Z_{11}+\tfrac12\log Z_{22}-\log Z
 \ \ge\ \tfrac12\|(I+XX^t)^{-1/2}(Y-X)(I+Y^tY)^{-1/2}\|_F^2
 \ \ge\ \tfrac18\|\mathcal Q(X)-\mathcal Q(Y)\|_F^2 .          \tag{6}
$$
For the first step, the squared normalized determinant is $\det(I-T^tT)$ with T the matrix in the middle norm, by orthogonal projection of graph frames. Use $-\log(1-u)\ge u$. For the second step use $(I+X)(I+X)^t\ge I+XX^t$ and the transposed inequality for Y in the inverse-difference formula. In actual boundary coordinates $\mathcal Q(R)=I-2[(wI-K_{\rm half}+\Pi_{\partial})^{-1}]_{\partial}$ by the matrix inversion lemma. The unit load $\Pi_\partial$ is on both exposed boundaries. This is a resolvent identity, with no added Hamiltonian term.

### Load the far end of the first strip

On each seam treat the two adjoining halves in common reflected coordinates. Use transpose when required in (6), so their boundary comparison has the **same** orientation. Keep the first strip, disconnect it from the rest and add the same unit load to its inner color-0 end. Denote the new inverse by G. Call the near and far ports A and B in this computation. In one strip the two long-link matchings can be written as $z,I$ by relabeling the far vertices and their signed frames. Here z is a signed cyclic block shift to the next seam cell, with arbitrary holonomy after L steps. This reduction uses no flatness. The mismatch of the two z blocks from one seam cell to the next is precisely a bad face, since closing the two paths uses the two straightened cut edges. The same description holds with reversed shift on the other seam.

Set $s=1+w$, $A=A(s)$ and $B=q^2(s^2-1)$. On the six endpoints, the inverse to compute uses diagonal blocks $\operatorname{diag}(s,a,a)-C$ and off-diagonals $-\operatorname{diag}(0,qz,q)$ and its negative adjoint. The determinant is $A-B(z+z^{-1})$. The two opposite off-diagonal cofactors for the color-0 compressions and the skew part of the near response are
$$
 G_{AB}=\frac{-qe(1+z)}{A-B(z+z^{-1})},\qquad
 G_{BA}=\frac{qe(1+z^{-1})}{A-B(z+z^{-1})},\qquad
 \operatorname{skew}(I-2G_{AA})=\frac{2q^2(z-z^{-1})}{A-B(z+z^{-1})}.             \tag{7}
$$
Here $\operatorname{skew}M=(M-M^t)/2$. Swapping the boundary convention changes the last overall sign on both sides. In particular both through norms are bounded by $c_w=2qe/(A-2B)=O(w^2)$.

The error for the near response from the actual bulk is at most $2c_w^2(1+2/w)$ in operator norm. To see this, let $D_0$ be the disconnected loaded matrix with the rest left unchanged, and $D=D_0+V'$ the actual loaded matrix. The perturbation removes the inner load and joins that end to the next strip. Thus its BB block is $-I$ and the norm of either B row or B column as a block operator is at most $\sqrt2$. The original inverse has norm at most $1/w$ by accretivity. In
$$
 D^{-1}=D_0^{-1}-D_0^{-1}V'D_0^{-1}+D_0^{-1}V'D^{-1}V'D_0^{-1}
$$
the near-to-near correction therefore passes through *both* small blocks of (7). Multiply by two for the response. This reasoning allows arbitrary disorder and low modes behind the first strip.

### A fixed cost for every bad seam face

Write $\rho=2B/A\le1/4$ and $4q^2/A\le1$, again by coefficients after multiplication by $d^4$. In the unrestricted Laurent expansion of the last expression in (7) the coefficient of z is at least $2q^2/A$. At even power $2h$ of $z+z^{-1}$ the extra coefficient is proportional to $\binom{2h}{h}-\binom{2h}{h+1}\ge0$. Aliases at the same cell displacement on a finite ring require at least $L-2$ powers. The absolute error per side is at most $\rho^{L-2}/(1-\rho)$ since the shifts are orthogonal. At $L\ge12$ both alias errors together are below $1/1000$.

Consequently on an entry of a mismatched forward block with difference of magnitude $d_0\ge1$, the skew response difference has magnitude at least $d_0\,h(w)$ whenever the following is positive,
$$
 h(w)=\frac{2q^2}{A}-4c_w^2(1+2/w)-1/1000.                   \tag{8}
$$
A different signed cyclic permutation has squared Frobenius distance at least four, by a sign flip or by moving all three columns. Forward blocks for distinct cut faces and their reversed blocks are disjoint. Taking skew parts is a Frobenius contraction. Thus (6) gains **at least $h(w)^2$ per bad cut face**. For $j=0,\ldots,11$ and $j/40<w\le(j+1)/40$ lower bounds on $1000h(w)$ are

| j | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bound | 418 | 350 | 292 | 242 | 200 | 165 | 136 | 111 | 91 | 74 | 61 | 50 |

For each integer bound u, clear the positive denominators of $2q^2/A-4c_w^2(1+2/w)-(u+1)/1000$, substitute $w=(j+(j+1)t)/(40(1+t))$ and clear the power of $1+t$. All coefficients are positive. The [integer certificate](scripts/c98_certificate.py) and a [separate Bernstein and determinant check](results/r7/c98_spectral_reader.txt) establish the inequalities over whole intervals. With $\pi<22/7$ the gain in P is greater than $122297/27500000>1/230$ per such face.

Maximize $P+b/230$ over the **finite system**. A bad face can always be put on one of these cuts. The mean of the two doubles would strictly increase the objective. Therefore a maximizer is flat and every configuration satisfies
$$
                    P\le V\bar P+\epsilon_L-b/230.             \tag{9}
$$
There is no assumption of a one-particle gap on nonflat covers.


## 6. Physical band, locality and identification inputs

Every component of a flat ternary cover is a torus with four sign twists. At $t=0$ the required parity agrees with the unrestricted vacuum on every component. In the paired order the direct Pfaffian is its sign, and a long path has just the odd edges as a perfect matching. These signs cancel those in §3. To check deck action, start with all triangle words positive and each long path's unique positive lowest spin vector for $-Z_l-X_l-Z_l Z_r-X_r-Z_r$. Its energy is below $-3$ by irreducibility. Opposite endpoint signs give at least $-3$ by the diagonal minimum and two field norms. Equal negative ends are equivalent by a flip. The reference reaches the minimum. Projecting to any cycle character gives a nonzero component. Every nontrivial cycle modulo triangles flips at least one pair of external corner signs, so only identity contributes in the projector expectation. The reference is deck invariant. On a connected flat cover deck translations act trivially on homology and preserve the projected reference.

The only parity crossing from §4 is a single pair at the trivial twist on a component, precisely when there is a constant signed section. The physical vacuum survives at the other three twists and keeps its discrete deck eigenvalue. This continuation computes parity and quantum numbers only. It crosses a critical point in the rejected sector. For the disconnected cover the constant permutation acts on three physical copies with no exchange sign. The trivial pair of ternary holonomies contributes $(3^3+2\cdot3)/3=11$ invariant vectors. Each of the eight nonzero pairs contributes three. An independent simultaneous-conjugacy count gives the same 35.

All admitted vacuum energies obey (5). Every other state pays at least one of the costs in (2), (9), the positive flat occupation cost $2/19$ or the clock cost $1/81$, in J units before comparison of vacuum energies. This includes parity-rejected twists and all electric characters. Therefore
$$
 (E_{35}-E_1)/J\le 2\epsilon_L,\qquad
 (E_{36}-E_{35})/J\ge 1/230-2\epsilon_L>1/240 .             \tag{10}
$$

**Fixed disks.** The band is locally indistinguishable up to exponentially small error on every fixed disk. Undo the clock circuit and compress the uniform clocks. In a matrix unit on links times a Pauli word, different ternary holonomies are distinguished by loops in the exterior. Flat assignments agreeing outside differ by a frame change whose potential vanishes outside an enlarged disk, since the exterior is connected. Remove it by $G=1$ and use the uniform gauge average inside. Binary holonomies can also be measured outside the lifted disks. On the diagonal, a word anticommuting with a binary cycle has zero expectation. The remaining Pauli span is the bond span by dimension $16m-(m+1)=15m-1=17m-2m-1$. Localize any representing bond word. At exterior triangles zero flip requires all internal inclusions equal, and zero Z then requires all contacts equal. At exterior ports the field bit vanishes and the contacts agree. Subtract the all-contact relation and triangular relations as needed on each connected exterior. Wick's rule now uses only fixed local entries of $\operatorname{sgn}(M)$. The binomial expansion in $1-M^2/9$ has norm tail bounded by $q_*^{R+1}/(1-q_*)$ after degree $2R+1$ in M, $q_*=1-1/(9\cdot19^2)$. Take $R=\lfloor L/8\rfloor$ for sufficiently large L. All retained walks straighten locally. The compression is the plane value times identity plus $O_D(q_*^R)$ by finite Pfaffians and the finite operator basis, as in [C57 §6](FLAGSHIP_C57.md).

**Physical input.** Replace the decoded clock by two rejecting projectors for nonuniform clock and nontrivial $G_i$. They have the same joint kernel and commute with matter. Convex interpolation retains (10). Positive face penalties can be added without moving the band. This is ordinary finite gauging of three actual spin copies. Grouping an intracell pair uses a tree with one edge. In a description with a trit there, a B frame change controlled by that trit straightens the connection, and endpoint averaging makes this redundant trit uniform. The common average and transport between cells remain.

Use Kitaev's result for a gapped class-D index-one layer with just parity gauged, including its topological amplitudes with $c_-=1/2$. The character and parity tests, Schur elimination and band crossing establish the one-layer content. For ordinary finite gauging use the modular-functor rule of summing seed amplitudes on permutation covers. On a prescribed flat discrete space-time background every spatial link identification routes the actual spin indices to the designated sheet and every time-slice gauge average uses the literal permutation with equal positive coefficients. Cutting and rejoining those indices gives the seed contraction on the cover, including on cut boundaries. The extra registers are local product states after decoding. This fixes the cover choice with no independent cyclic topological weight. The passage to the seed's infrared amplitudes on these covers is the physical topological input, as in [C83 §7](FLAGSHIP_C8x.md). An axiomatic derivation of all cone sectors from the spin Hamiltonian alone remains open. The exact category check below is independent of this input.


## 7. C101 · A full braided presentation for C98 and C83

Start with an **index-three Ising** category $\mathcal I_3$ and a **twisted binary tetrahedral double**, and take local modules for a diagonal boson. Equality to the required cyclic gauging is proved in §9.

Use $\zeta=\exp(2\pi i/144)$. The factor $\mathcal I_3$ has labels $I,p,s$ numbered $0,1,2$ with $s^2=I+p$, $ps=s$, $p^2=I$, and twists $\zeta^{0,72,27}$. Use the [frozen braided proof](results/r6/so3_verify.txt) on [its exact input](results/r6/so3_nfr.json). Its only nontrivial scalar F signs are $F^{psp}_s=F^{sps}_p=-1$, the $sss$ block is the negative normalized Hadamard in order $I,p$, and the R scalars on $pp,ps,sp,ss\to I,ss\to p$ are $\zeta^{72,36,36,45,9}$.

**Cocycle.** Encode $Q_8\rtimes C_3$ as $a=12x+4r+i$, $x=0,1$, $r=0,1,2$, $i=0,\ldots,3$. This means $(-1)^x q_i T^r$ with $q=(1,\mathbf i,\mathbf j,\mathbf k)$ and conjugation by T cycling the three imaginary units via R. Write $z=12$ for the central sign. Modulo the sign the group is $A_4$. Write $n(a,b)$ for the sign bit in the product of the two canonical positive lifts of their images. Define $\nu(i,j,k)$ modulo four to vanish when any entry is zero. Rotate all three arguments simultaneously to put the first equal to 1. Its remaining table in order 1,2,3 is
$$
 \begin{pmatrix}1&0&1\\0&3&1\\3&3&0\end{pmatrix}.
$$
For $a=(x,r,i), b=(y,t,j), c=(u,v,k)$ the exponent is
$$
 w(a,b,c)=36\nu(i,R^r j,R^{r+t} k)+72x\, n(b,c)+96r\lfloor(t+v)/3\rfloor\pmod {144}.       \tag{11}
$$
The [small cochain search](results/r7/c98_cocycle.txt) solves $\delta\nu=2 n\smile n$ on the four-group for the quaternion section. It found no invariant normalized sign-only solution and 32 fourth-root choices. Direct checking of (11) on all $24^4$ tuples proves the normalized cocycle equation. The general central-extension cancellation is a Gu–Wen shadow construction, see [Bhardwaj–Gaiotto–Kapustin](https://arxiv.org/abs/1605.01640) §2. The particular class matters.

**Double conventions.** Take the center of graded spaces with associator $\zeta^{-w(g,h,k)}$ from left to right. Use half braidings with the graded space on the left. A module has grades g and maps $L_a$ taking g to $a\cdot g=aga^{-1}$. Exponents below are modulo 144.
$$
\begin{split}
 L_aL_b|_g &=\zeta^{w(a,b,g)-w(a,b\cdot g,b)+w((ab)\cdot g,a,b)}L_{ab}|_g,\\
 L_a|_{g\otimes h}&=\zeta^{w(a,g,h)-w(a\cdot g,a,h)+w(a\cdot g,a\cdot h,a)}
                   (L_a|_g\otimes L_a|_h).
\end{split}
$$
These identities follow by moving the test line across a pair of grades in the two orders. The braid on the double sends $u_g\otimes v\mapsto L_g v\otimes u_g$, with twist $L_g$ on grade g. In the product include the Ising coefficients.

At grade z, $L_a=(-1)^x$ has precisely the required projective multiplier, and f so defined has square one and twist $-1$. The diagonal $b_0=p\boxtimes f$ has trivial self braid and trivial triple associator. Use the regular two-term algebra $\mathcal A=1\oplus b_0$ with $b_0^2=1$. The result is
$$
 \mathcal B=\left(\mathcal I_3\boxtimes Z(\mathrm{Vec}_{2T}^{\zeta^{-w}})\right)_{\mathcal A}^{0},
 \qquad \operatorname{FPdim}\mathcal B=4\cdot24^2/2^2=576.                    \tag{12}
$$
Here $2T$ is the binary tetrahedral group. This is a unitary modular category by the connected étale local-module theorem, e.g. [DMNO](https://arxiv.org/abs/1009.2117) §3. The nontrivial multiplier lets the central flux be fermionic in a group with no ordinary sign character on z.

**Module coordinates.** The basis file gives each simple as a direct sum of pairs $(g,X)$, X an Ising simple, with possible repetitions. Successive even and odd columns are paired by the right action m of $b_0$, sending $(g,X)$ to $(gz,Xp)$ by toggling the low bit of the index. The right action is associative since $w(g,z,z)=0$ and $F^{Xpp}=1$. Locality requires $L_z|_{g,X}=(-1)^{\lfloor g/12\rfloor+[X=s]}$.

[The construction](scripts/c98_tetra.py) induces from stabilizers of $(g\bmod z,X)$ with X flipped by p when conjugation crosses the section. For identity flux use the $A_4$ lines and triplet at $I,p$, and the defining quaternion doublet times the three cyclic characters at s. For the order-two and order-three quotient fluxes solve the scalar projective relations on the stabilizer of the pair. Extend using coset representatives and m. In particular there are four dimension-$3\sqrt2$ modules above the half-turn class.

| Quotient flux | Simple dimensions with repetitions |
|---|---|
| 1 | six 1, two 3, three $2\sqrt2$ |
| half-turn | two 6, four $3\sqrt2$ |
| each of two third-turn classes | six 4, three $4\sqrt2$ |

The independent reader checks the grading, all twisted actions, unitarity on generators, right-linearity, locality and twists. On maps preserving both grades, the group acts by honest conjugation of the two projective actions. Conjugating by the right shifts is a commuting involution because the projective phases on corresponding source and target grades agree. The average over these 48 operations has trace $\delta_{ab}$ on each pair of modules. Thus all are simple and distinct. Dividing the underlying dimensions by two and summing squares gives 576, proving exhaustion, including the resolved fixed points.


## 8. Coordinates and an independent exact verification

Use the following files as a single presentation. All indices, including fusion multiplicities, start at zero.

* [c98_modules.json](results/r7/c98_modules.json) includes (11) as `W`, all grades and action matrices, squared dimensions and twist exponents. `actions[a][h][j]` is a sparse column with **row** keys. The object indices are 0 through 34, unit 0. `N` contains $[a,b,d,N_{ab}^d]$ for positive multiplicities. `splittings` rows are $[a,b,d,i,\mathrm{entries}]$ for the inclusion $J^{ab}_{d,i}$. Each entry $[u,v,k,c]$ sends column k of d to the pair $(u,v)$ with coefficient number c. The Ising vertex is determined by the three grades. `R` rows are $[a,b,d,i,j,c]$ with $c_{a,b}J^{ab}_{d,i}=\sum_j R_{ij} J^{ba}_{d,j}$. All such coordinates including zeros are stored.
* `field` assigns each coefficient number a sparse list $[h,n,d]$ of terms $(n/d)\zeta^h$, reduced modulo $\Phi_{144}=X^{48}-X^{24}+1$. The empty list means zero. The [F alphabet](results/r7/c98_f.json) has its **own** such list of 2,048 coefficients and a SHA-256 binding the [F stream](results/r7/c98_f.u16). Read one unsigned little-endian 16-bit alphabet index per entry.
* Iterate $(a,b,c,d)$ in increasing lexicographic order. Within a block the outer loop uses $(e,i,j)$ in lexicographic order over $J^{ab}_{e,i},J^{ec}_{d,j}$ and the inner loop uses $(f,k,l)$ over $J^{bc}_{f,k},J^{af}_{d,l}$. The value is the coefficient of that right tree in the left tree after applying the ambient associator. Empty blocks consume nothing. Units are included. The old notation is supplied by [c98_to_c83.json](results/r7/c98_to_c83.json).

**Why these are coherent coordinates.** Work with the balanced subspace of the ordinary tensor product. Right multiplication by $b_0$ is on the last leg via the associator. The left action on the second module is $m\circ c_{b_0,-}$. Equate the two ways of acting in the middle, using the ambient associator. Explicitly, write $i'$ for the paired basis index. On a terminal column of Ising type Z, a coefficient at $(i,j)$ of types $X,Y$ forces the coefficient at $(i',j')$ to be that value times
$$
 F^{Xp,p,Y}_{Z}[X,Yp]\ R^{pY}_{Yp}\ L_z(j).
$$
Here $Xp$ denotes a single fused label. The right-action shift to the paired terminal column and $(i,j')$ has factor $F^{X,Y,p}_{Zp}[Z,Yp]$. The relevant middle and final z cocycles vanish. These shifts are unitary. Consequently imposing balance on coefficients selects the orthogonal representative of the relative tensor product. On three legs both parenthesizations realize the common balanced subspace after the ambient associator. This follows also by imposing the two commuting separability idempotents on adjacent legs. Locality makes the ambient braiding descend. The module pentagon and hexagons now follow from those of the ambient category. No claim of a new rank-35 package run is involved.

The producer projects elementary graded maps onto balance, right-linearity and the group average, then orthogonalizes. The inclusion norms need not be one. Unit inclusions use half the adjoint of the unit action. [Recoupling](scripts/c98_recouple.py) uses inner products of tree columns divided by squared right norms. The [independent exact reader](scripts/c98_reader.py) imports no producer and reads the old certified Ising file directly. It checks both shift equations, grading and group equivariance on generators $\mathbf i,T$, orthogonality, the unital normalization and saturation of every FP dimension. A nonzero vector in the terminal simple is a sufficient test for equivariant right-linear maps out of it. More explicitly, a nonzero difference map between these unitary objects has adjoint times itself equal to a **positive scalar** identity by simplicity and cannot kill even one column. This proves the single-column test for complete F maps, including maps out of a resolved fixed point. The code explicitly checks R on every vector. For F it multiplies every supplied coefficient into its right tree, adds and compares with the independently reassociated left tree including $\zeta^{-w}$, asserting equality on each component and every cancellation.

[Verification record](results/r7/c98_reader.txt) · 3,708 positive fusion triples, 3,972 binary inclusions, 4,500 R entries and 2,036,504 F entries in 198,019 blocks. Excluding unit arguments gives 4,431 and 2,023,108 entries respectively. Exact arithmetic includes the repeated channels and 370,080 zero F entries. This is a check by faithful realization, with no large four-input pentagon expansion. A [second reader](scripts/c98_ribbon.py) derives all twists by tracing the self-braids, checks every balancing matrix and matches all 1,225 normalized S entries after dualizing the first index. The [trace output](results/r7/c98_ribbon.txt) includes the exact exchange matrix on the two copies of V and the Gauss sum.

## 9. C103 · Why this is the ordinary cyclic Ising cube

The [based-ring transport](results/r7/c98_identify.txt) preserves N, twists and dimensions of the [C83 cover data](results/r6/c83_modular.json). The [older independent character and closure check](results/r6/c83_independent.txt) then supplies normalized S by balancing and proves primeness. There are eleven fusion subcategories, with rank and center rank
$$
 (1,1),(2,2),(3,3),(4,4),(6,6),(8,8),(10,6),(11,4),(17,3),(22,2),(35,1).
$$
Every nontrivial proper subcategory is degenerate, ruling out a proper modular Deligne factor. With $V=OIpp$ the dimension-three object has $V^2=1+\chi+\chi^2+2V$, $\chi=D0I1$. More generally 264 ordered triples have multiplicity two. The following extra argument is needed because modular data alone need not determine the category.

1. The cyclic electric characters $1,\chi,\chi^2$ above identity flux have trivial associator and braid from the ordinary quotient representations, so form $\operatorname{Rep}(C_3)$. Condense their regular algebra. The neutral modular category has dimension $576/9=64$. Its preimage centralizing the charges consists of the 17 objects of triality zero. Under the free module functor an object fixed by all characters splits in three equal-dimension summands permuted transitively by the dual action. Indeed its endomorphism algebra is a twisted group algebra of the stabilizer, with trivial multiplier class on a cyclic group. Different character orbits have disjoint supports by free-forgetful adjunction.
2. Let $Y=OIIs$. The checked rule is $Y^2=1+\chi+\chi^2+OIIp+2OIss$. Each of $Y,OIIp,OIss$ is fixed and descends respectively to three simples $\sigma_i,\psi_i,D_i$ of dimensions $\sqrt2,1,2$ and twists $\zeta^9,-1,\zeta^{18}$. Duality commutes with cyclic rotation and is an involution on the three $\sigma_i$ since Y is self-dual. It therefore fixes each one. Each $\sigma_i^2$ contains the unit once and has exactly one remaining unit of dimension, which must be a $\psi_i$. The three remaining lines are distinct by transitivity. Rigidity gives $\psi_i\sigma_i=\sigma_i$, $\psi_i^2=1$. This is a nondegenerate Ising subcategory with the positive index-one twist.
3. For $i\ne j$, every $\sigma_i\sigma_j$ must be one $D_k$ by the remaining summands of the same rule. Its twist is $\theta_{\sigma_i}\theta_{\sigma_j}$, so the three Ising subcategories centralize one another. Their dimensions multiply to 64. Müger decomposition gives their entire product. The cyclic action permutes these factors. Choosing the second and third identifications by transporting the first gives the ordinary permutation, with its third power coherently trivial. Equivalently the group of invertible labels is the induced module $\mathbb F_2^3$, with all positive cyclic cohomology zero.
4. By the crossed-extension classification ([Gannon–Jones](https://arxiv.org/abs/1804.08343) §1 and [Barkeshli et al.](https://arxiv.org/abs/1410.4540)), the only remaining choice is the $H^3(C_3,U(1))$ torsor. A class shift k changes cubed twists of nonzero fluxes by $\zeta^{48k}$ up to the common sign convention, since the two flux squares agree modulo three. This can be seen by stacking the cyclic Dijkgraaf–Witten weight before gauging. The dimension-four fluxes have cubed spins $\{\zeta^{24},\zeta^{96}\}$ in (12). For ordinary three-cycle cover sewing the seed primary of weight h has flux weight $h/3+(1/2)(3-1/3)/24$ modulo $1/3$ by [Bantay](https://arxiv.org/abs/hep-th/9910079). Taking $h=0,1/2$ gives exactly that pair. Its three translates are distinct. The classification therefore selects the ordinary cover category, including its associators and braids.

The chiral central charge is $3/2\bmod8$ by (12) and the Gauss sum. The specified microscopic sign has the three positive class-D indices. C83 has the same single-layer index and the same spin permutation sewing, so its missing categorical coordinates are supplied here. This does not transfer the improved spectral constants to its longer third link.

## 10. Reproduction, limitations and literature

Run `sh scripts/r7_replay.sh` from this directory. The jobs source the prescribed environment, use the frozen Python in bytecode-disabled mode and run sequentially under `/usr/bin/time -l`. The sandbox denies Darwin's final clock-rate query, so the logs include the process status and direct peak RSS as well. [Independent local checks](scripts/c98_local_reader.py), [strip proof checker](scripts/c98_spectral_reader.py), [category reader](scripts/c98_reader.py) and [identification check](scripts/c98_identify.py) can run against the saved data without constructing any F table. The [literature record](NOVELTY.md) under Round 7 distinguishes existing ingredients and the implementation submitted for audit.

The strongest remaining physical issue is native correlated tunneling on these registers. The theorem gives a certified spectral gap, with no estimate for stability against arbitrary uncontrolled interactions. The cell is smaller than C83 but still contains 24 individually addressed sites. No high-energy all-sector free solution or new non-weakly-integral phase follows from (1).

