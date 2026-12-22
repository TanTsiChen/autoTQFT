# C57 · A chiral star lattice with dynamical sheet exchange

**Result.** Fifteen ququarts per honeycomb cell, one energy scale and at most three sites per term. There is an exact solution on every connection. On sufficiently large even square tori the low band has **two chiralities with 15 physical states each**, exponentially small width and a size-independent gap. Chirality is spontaneous and measurable locally. The topological rank per chirality is 15. Both sheets have Majorana index of magnitude one and the same sign.

The model replaces the C44 turn by a triangle as in Yao–Kivelson. Splitting the links between triangles makes room for the swap stars. A product of two triangular fluxes aligns the layers without choosing the chirality of the pair. The main spectral issue is the cost of a wall between triangles. Two boundary Green function entries detect that wall. A determinant inequality in three directions handles simultaneous walls, sign flux and exchange flux.

In the Kitaev sixteenfold description with ordinary finite gauging the positive theory is the exchange gauging of two identical Ising theories equivalent to the reflection orbifold of the lattice $4\mathbb Z$. Its full [braided data](results/r4/c57_nfr.json) pass the [package verifier](results/r4/c57_verify.txt). The other theory has [conjugate data](results/r4/c57_mirror_nfr.json) with a [separate proof](results/r4/c57_mirror.txt). Sections 7–9 separate microscopic results, topological input and exact category calculation. [Section 10](#10-c62--a-shorter-set-of-physical-inputs-for-8) derives the choice of gauging using the ordinary ribbon and torus description of a phase and the single-sheet result. The spectral theorem uses no assumption about the anyons.

## 1. Terms and geometry

Take $i\in(\mathbb Z/L)^2$, $d_0=0,d_1=(1,0),d_2=(0,1)$. Replace each honeycomb vertex $v=A_i,B_i$ by corners $v_j$, $j\in\mathbb Z/3$. Write $A_{i,j}$ for corner j of $A_i$. Between $A_{i,j}$ and $B_{i+d_j,j}$ put one middle site $T_{i,j}$. Each corner and each T is a four-level site with Pauli matrices $X_{u,r},Y_{u,r},Z_{u,r}$ for its two internal spins $r=0,1$. Let $S_u$ exchange them. Use $XY=iZ$.

At each corner use a second ququart $P_{v,j}$. Slot 0 holds the outgoing internal bit and slot 1 the adjacent external half-link bit. Write $x_b,z_b$ for link Pauli matrices and $g_b=0,1$ for the label with $z_b=(-1)^{g_b}$. Six corners, three T's and six P's form a cell. The full tensor product is physical.

![One cell with its paired link registers, and the two paths used in the reflection bound](results/r4/c57.svg)

| Edge b from u to w | Pauli at u | Pauli at w | Storage |
|---|---|---|---|
| $v_j\to v_{j+1}$ | X | Y | $P_{v,j},0$ |
| $A_{i,j}\to T_{i,j}$ | Z | Z | $P_{A_i,j},1$ |
| $T_{i,j}\to B_{i+d_j,j}$ | Z | Z | $P_{B_{i+d_j},j},1$ |

For the axes $a,a'$ in the table set
$$
 D_b=\sum_{r,g=0,1}\frac{1+(-1)^g z_b}{2}\,
       \sigma^a_{u,r}\sigma^{a'}_{w,r\oplus g},
 \qquad G_u=S_u\prod_{b\ni u}x_b ,
$$
$$
 F_v=\prod_{j=0}^2 z_{v_j\to v_{j+1}},\qquad
 W_v=\prod_{j=0}^2 Z_{v_j,0}Z_{v_j,1}.
$$
In units $J>0$, with $U=6$ or any fixed $U>4$, the entire Hamiltonian is
$$
 \boxed{H/J=-\sum_b D_b-\sum_{i,j,r} X_{T_{i,j},r}
       +\sum_{u\text{ corner or T}}(1-G_u)
       +\frac{U}{2}\sum_{v\text{ triangle}}(2-F_v-W_v).} \tag{1}
$$
Here F penalizes exchange flux on a small triangle. W couples the layer chiralities. There is **no bare energy on the large face** or between different triangle signs. W is a product of three on-site parities, six Pauli matrices if the internal qubits were counted separately. A corner star acts on the corner and $P_{v,j},P_{v,j-1}$, a T star on T and its endpoint P's. Each D acts on the two indicated matter sites and one link site. This proposal for four-level ions or superconducting circuits assumes three-site parity checks, conditional exchange and a correlated swap and flip. A native device derivation remains open.

**Why fifteen in this layout.** Keep one spin pair per vertex, one independent exchange bit on every edge, dedicated bit registers holding at most two bits and the indicated individual stars. Allow arbitrary subdivisions of the star lattice, with a spin pair at each subdivision. Each of the six trivalent corners per cell needs a pair of incident bits in one register to fit its star. Two different corners cannot use the same pair, since that would require parallel edges. The paired bits are disjoint because each bit is stored once. With k subdivisions per cell there are $9+k$ bits, so $9+k\ge12$ by counting on a large torus. Hence $k\ge3$, with at least nine matter sites and six bit sites per cell. The displayed arrangement attains this count. The argument is restricted to the literal bit and spin layout and places no lower bound on other encodings of the phase.

Frame exchange at u flips all incident bits. This proves commutation of G with the transports and summed field. All G commute. F is invariant. W anticommutes at both endpoints of each internal lifted term and commutes at the one endpoint of each external term. Thus $F,W,G$ are commuting conserved involutions. At straight internal links define $w_{v,r}=\prod_j Z_{v_j,r}$. Then $W_v=w_{v,0}w_{v,1}$. This description as two separately conserved triangle signs needs $F_v=1$. At $F_v=-1$ there is one length-six lift, with W still conserved.

An antiunitary acts by spin time reversal on corners, complex conjugation with X on each middle spin and complex conjugation on links. It preserves (1) and reverses the w's. A local gauge-invariant observable measuring chirality is half the sum of the two transported w's on $F_v=1$, set to zero otherwise.

## 2. Exact spectrum on arbitrary covers

At fixed bits lift each bond to the selected spin halves. Orient the internal triangle bonds cyclically. Represent the successive external generators $Z_A Z_T,X_T,Z_T Z_B$ by edges of the auxiliary path
$$
 A_j\longrightarrow p\longrightarrow q\longrightarrow B_j .
$$
Both middle nodes follow the frame at T. On each lifted directed edge $l\to r$ put $i u_{lr} c_l c_r$, with $u_{lr}=\pm1$ and $c_l^2=1$. Write K for the real skew matrix with forward entries u, so $M=iK$ is Hermitian of norm at most 3. With $H_{\rm mat}=-i\sum_{l\to r}u_{lr} c_l c_r$ the unrestricted ground energy and occupation costs are
$$
 E=-\tfrac12\operatorname{Tr}|M|,\qquad 2\lambda\quad (\lambda>0\text{ an eigenvalue of }M).
$$
Pair zero Majoranas into zero modes.

A component of m cells counted with sheet multiplicity has $9m$ spins, $12m$ Majoranas and $15m$ bonds including fields. Generators anticommute precisely for edges meeting once. Over $\mathbb F_2$ the commutator matrix is the incidence Gram matrix of rank $12m-2$ since the even subspace has a one-dimensional radical. A scalar Pauli product omits every transverse field, takes both or neither external halves at T, and all or none at a corner. Connectivity leaves only the relation taking all nonfield bonds. It has odd incidence at every node. Thus the $3m+1$ independent cycles stay independent on spins. Include phases making cycle products Hermitian and match the same ordered products on Majoranas. All characters occur by Pauli trace orthogonality. Node sign changes are exactly the edge redundancy. Each character space has dimension $2^{6m-1}$, the irreducible dimension and exactly one parity sector. Path products generate all even bilinears. This works also on odd internal exchange holonomies.

In order $01,12,20$ an internal closed triple yields $-i w=-i\prod u$. More generally W is computed by multiplying all six internal generators in any fixed order and dividing by their Pauli scalar relative to W. For parity, multiply **all external halves only** on the component. On spins this gives the product of all corner Z's, fixed by the internal cycles. On Majoranas it gives the product of all outer path signs times
$$
 \mathcal P=\prod_{e\text{ lifted}}(ic_{A_e}c_{p_e})(ic_{q_e}c_{B_e}).
$$
Use the actual lifted endpoints. This fixes the required parity. In this ordering the sign of the Pfaffian of nonsingular K selects the unrestricted vacuum parity, since the positive paired reference has parity $+1$. Each occupation toggles it. Use the same Clifford constraint with zero modes.

At fixed $G_u=\eta_u$ take one representative of each bit orbit. The stabilizer consists exactly of the two constant frame choices by connectivity of the base. Retain the eigenvalue $\prod_u\eta_u$ of the physical global swap, pairing permuted cycle characters first. Extend by the character average over local frame choices and add 2 per negative $\eta$ plus the F,W penalties. Equivalently apply the product of $(1+\eta_uG_u)/2$ on the spin and link space. Bond irreducibility gives an intertwiner up to phase, so this prescription works on excited eigenspaces. Gauge-orbit sums of cycle projectors, including the stabilizer orbit, commute with the model. Individual bare link labels need not commute with H.

For clarity, there is an exact way to implement this last selection without a phase choice for a fermionic lift of the global swap. Put K into oriented real two-by-two blocks with nonnegative strengths, including paired zero modes, and form the commuting $B_j=i\gamma_{2j-1}\gamma_{2j}$ in that eigenbasis. Express each $B_j$ in original bilinears. Within the specified cycle character replace $i c_v c_w$ by $i^{1-d}(\prod_e u_e)\prod_e D_e^{\rm lift}$ along any ordered length-d path between them. Here $u_e$ changes sign on reversal and $D_e^{\rm lift}$ is the individual spin generator or transverse field, with unit coefficient. The identity follows by canceling repeated Majoranas. Multiply the cycle projector by the products of $(1\pm B_j)/2$ and sum over occupations at a given energy and over the orbit of the character. Call the resulting spin projector Q. With $S=\prod_u S_u$ the exact multiplicity after the star selection is
$$
 \tfrac12\left(\operatorname{Tr}Q+\left(\prod_u\eta_u\right)\operatorname{Tr}(S Q)\right).
$$
For each Pauli product these traces factor into on-site traces, using $\operatorname{tr}(S_u(A\otimes B))=\operatorname{tr}(AB)$. This potentially long formula makes the physical projection unambiguous on every cover, even for zero-mode multiplets. The band count below avoids this expansion.

An independent [one-cell calculation](scripts/c57_fibers.py) enumerates all $2^{12}$ assignments to the links, including nonclosing lifts. The Pauli rank is $30-c$ and there are $6+c$ independent cycles for c connected components. Among the 16 exchange orbits it computes $\operatorname{Tr}(S\Pi_\omega)$ with $\Pi_\omega$ the cycle projector, before resolving occupations. The [2,176 characters](results/r4/c57_fibers.txt) give 2,040 zeroes, 16 copies of 32 and 120 copies of 64. This checks the trace prescription at the level of the whole character space. It uses only binary incidence, Pauli multiplication and a character sum.

### Repair estimate

At a triangle with $F_v=-1$ change the matching on one internal edge to close both lifted triangles. Set its two signs to achieve equal w's. With $F_v=1,W_v=-1$ change signs alone. On a common set of Majoranas the cost in unrestricted ground energy is bounded by four, the sum of the norms of at most two old and two new unit bilinears, even when components reconnect. The old penalty is at least U. Hence any such triangle costs at least $U-4$ per repair above the minimum of repaired unrestricted problems. Dropping the old parity and swap projections only lowers the energy.

Straighten repaired triangles using local frames and node signs. Every internal edge at v now has forward block $\chi_v I$ with $\chi_v=\pm1$, the common w. External transports $O_e$ are arbitrary signed permutation matrices of size two. Place them on the last path bonds, with identity on the first two. The target conditions are
$$
 \chi_v=\chi_w\ \text{across every external edge},\qquad
 B_f=\left(\prod_{v\in\partial f}\chi_v\right)
             \overrightarrow{\prod_{e\in\partial f}}O_e=I \tag{2}
$$
on every original honeycomb hexagon f, using transpose on reversal. The sign prefactor matters in the presence of walls. Count violated faces by b and disagreeing neighbors by $m_j$ on edges of direction j. Write $d=b+\sum m_j$. At $d=0$ each component is a flat signed torus with one chirality common to the whole base.

## 3. Flat bands and the index

Use x,y for Bloch phases, $D=\operatorname{diag}(1,x,y)$ and
$$
 C=\begin{pmatrix}0&1&-1\\-1&0&1\\1&-1&0\end{pmatrix}.
$$
Vary the internal coefficient t from 0 to the physical value 1 for this calculation. On the positive uniform plane, in order A,p,q,B,
$$
 K=\begin{pmatrix} tC&I&0&0\\-I&0&I&0\\0&-I&0&D\\0&0&-D^*&tC\end{pmatrix}.
$$
Reversal replaces t by $-t$. Eliminating p,q of determinant 1 at zero energy gives
$$
 K_6=\begin{pmatrix}t C&D\\-D^*&t C\end{pmatrix},\qquad
 \det K=(1-3t^2)^2+t^2(1-t^2)(6-2\Re(x+y+x/y)). \tag{3}
$$
Schur elimination is a smooth invertible triangular congruence homotopic through congruences to identity. It preserves the Chern class after discarding the constant block. At $t=1$, $|\det K_6|=4$ and the sum of squared singular values is 18. The largest five have product at most $(18/5)^{5/2}<28$. The inverse norm is less than 7. Both triangular factors have norm at most 2, giving $\|K^{-1}\|<28$. Thus $|M|\ge1/32$ on every flat twist by simultaneous diagonalization of the commuting signed translations.

There is only one crossing at positive t, $t=1/\sqrt3$, $x=y=1$. The kernel has dimension two. Let a have columns $(1,-1,0)/\sqrt2,(1,1,-2)/\sqrt6$. Compress the derivatives of $iK_6$ in $\arg x,\arg y,t$ to the frame given by stacking a above $-Ca/\sqrt3$ and dividing by $\sqrt2$. Their columns of Pauli coefficients are
$$
 (1/6,0,\sqrt3/6),\quad(-1/3,0,0),\quad(0,-\sqrt3,0).
$$
The determinant is $1/6$. The crossing has unit charge by the degree on a small surrounding sphere. All other bands extend over the ball. At zero t the paths are independent dimers after elimination, with trivial bundle. Thus $|\nu|=1$. With $c_1=(2\pi i)^{-1}\int\operatorname{tr}P\,dP\wedge dP$ for the positive projector of $iK$ this crossing gives $+1$. We label orientations by the sign giving positive Ising twist $e^{\pi i/8}$ and its reverse. [Symbolic check](results/r4/c57_gap.txt).


## 4. Reflection with a cost for flux and walls

For $w>0$ set $Z=\det(wI-K)>0$. For equal sizes,
$$
 E(X)-E(Y)=-\pi^{-1}\int_0^\infty \log(Z_X/Z_Y)\,dw .
$$
This follows by pairing opposite eigenvalues and integrating the scalar log ratio. We first compare repaired unrestricted energies. No lower bound on a curved one-particle spectrum is used.

### Geometry and Schur identity

For direction 0 use auxiliary periods $(N,N),(N,-N)$ with $N\ge16$. A strip consists of A triangles at $i_1+i_2=n$, B triangles at $n+1$, their direction 1 and 2 paths and the half-path stubs in direction 0. Cut the middle $p\to q$ links in direction 0 at diagonals $c,c+N$. By a gauge choice arrange identity transports across both seams and along the direction 0 paths. The reflection $(i_1,i_2)\mapsto(c-i_2,c-i_1)$ fixes each boundary cell pointwise modulo these periods, interchanges A and B, interchanges 1 and 2 and reverses the paths. Thus copying the signs $\chi$ unchanged gives the negative skew matrix on the reflected half in identified coordinates. External blocks reverse by transpose and can be moved along a path by frame changes. The same geometry works in directions 1 and 2 after cyclic relabeling and reanchoring B cells at the chosen intracell edge.

Write $Z_i$ and $R_i$ for the open determinants and the compressions of $(wI-K_i)^{-1}$ to both boundaries. In corresponding orders put $S=\operatorname{diag}(I,-I)$ for the opposite cut orientations and $X=R_1^t,Y=S R_2 S$. Schur complementation gives $Z=Z_1 Z_2\det(I+X^tY)$. Doubling each half separately by reflection and inserting **one whole minus seam** realizes $Z_{11}=Z_1^2\det(I+X^tX)$ and the corresponding expression for Y. A uniform seam minus is an allowed sign choice and cancels on every seam face. All such faces become good, all cut edges have matched signs and interior counts duplicate. In particular, in the mean of the doubles the counts b and $m_0$ lose precisely their cut contributions while $m_1+m_2$ is preserved.

The orthonormal frames $\begin{pmatrix} I\\ X\end{pmatrix}(I+X^t X)^{-1/2}$ and their Y counterparts have squared overlap determinant $Z^2/(Z_{11}Z_{22})$. Projection of the second frame onto the complement of the first has matrix
$$
 T=(I+XX^t)^{-1/2}(Y-X)(I+Y^tY)^{-1/2}.
$$
Using $\det(I-T^tT)$ for that ratio, $\log(1-a)\le-a$ and $\|R_i\|\le1/w$ gives
$$
 \tfrac12\log(Z_{11}Z_{22})-\log Z
 \ \ge\ \frac{\|Y-X\|_F^2}{2(1+w^{-2})^2}. \tag{4}
$$
This argument includes both seams. Using a reflection on a square torus without checking its second seam would be unsafe.

### A local witness for every cut defect

In one diagonal compression compare the two halves after reflection, so the transpose of one resolvent accounts for its reversed skew sign. S has no effect on this block. The $w^{-n-1}$ coefficient is the sum of directed length-n walks weighted by products of K entries in the common orientation. Number successive cut cells along $(1,-1)$ and read from the p boundary. For offsets 1 and 2 the shortest walks use respectively 2 and 4 external paths in the alternating directions $1,-2,1,-2$. The shortest paths are unique. Projection to the base requires at least r forward 1 and r backward 2 steps for offset r. Subject to this minimum they must alternate by bipartiteness. Each change of port takes one triangle edge. The two stubs add two steps. A different nonbacktracking base route needs at least two more external links. Immediate reversals or a return into a stub cannot add just one step. There is no winding ambiguity at the sizes used here.

Write $a,b',c',d',e'$ for the five consecutive triangle signs along the second walk. The leading matrix of each walk is a signed permutation. The first correction is that matrix times the indicated scalar.

| Offset | Shortest length | Ratio of next coefficient to leading |
|---|---:|---|
| 1 at first pair | 11 | $a+b'+c'$ |
| 1 at second pair | 11 | $c'+d'+e'$ |
| 2 | 19 | $a+b'-c'+d'+e'$ |

Indeed one can only replace one triangle edge by the other two. For a cyclic step the ratio is $(-\chi)^2/\chi=\chi$. The middle triangle in the longer walk is traversed in reverse order, changing that sign. The [independent formal walk count](scripts/c57_paths.py) keeps separate sign variables on every link and triangle. It also checks the unsplit case below. For the opposite seam one may reverse the coordinate and use the same table after identifying orientations.

A mismatch of first-neighbor leading matrices is precisely $B_f\ne I$, by closing the two paths and using the six triangle factors. If a cut edge has a sign wall, consider the three rows centered there. Even when all leading matrices match, adding the first two ratios and subtracting the third gives $3c'$, so some next coefficient differs. A chosen matrix entry therefore has a first discrepancy of magnitude at least one at order $n\le20$. The earlier entries agree. For $w\ge 2^{36}$ the subsequent error relative to $w^{-n-1}$ is bounded by $2\cdot3^{21}/(w-3)<1/2$. This uses only $\|K_i\|\le3$. A nearest block can be used by one face and either endpoint wall, a second-neighbor block by one wall. Counting just one orientation and allowing three uses per block, (4) has the lower bound
$$
 u(w)(b_{\rm cut}+m_{0,\rm cut}),\qquad
 u(w)=\frac{\mathbf1_{w\ge 2^{36}}}{96 w^{42}} .
$$
In particular $\pi^{-1}\int u(w)\,dw>2^{-1530}$ by integrating only up to $2^{37}$. This short argument suffices for a uniform separation. Below we use a stronger bound, still far from a practical estimate.

### Integrated gain using both orientations

Use only $w\ge3$, set $x=3/w$ and take the entry $f(x)=[w(Y-X)]_{ab}$ of a witness. The transposed entry equals $f(-x)$ by skew symmetry. Its indicated Taylor coefficient has $|[x^n]f|\ge3^{-n}$ for some $0\le n\le20$. Expand $f=\sum_j a_j U_j$ in Chebyshev polynomials of the second kind, orthonormal for $d\rho=(2/\pi)\sqrt{1-x^2}\,dx$ on $[-1,1]$. Then
$$
 |a_j|\le2r^j,\qquad r=5/12 .
$$
Indeed for an eigenvalue $i v$ of either open skew matrix divided by 3, set $s=i v/(1+\sqrt{1+v^2})$. Then $|s|\le\sqrt2-1<r$ and
$$
 (1-i v x)^{-1}=(1+s^2)\sum_{j\ge0}s^j U_j(x).
$$
Use $|1+s^2|\le1$ and spectral calculus before compressing. Termwise Taylor extraction near zero is justified by the generating function or uniform convergence on a small complex disk.

Let $b_{jn}=|[x^n]U_j|=2^n\binom{(j+n)/2}{n}$ for $j\ge n$ of the right parity and zero otherwise. Take $j_0=85$ or 86 of that parity and $v_0=r^2(j_0+n+2)/(j_0-n+2)$. The ratio of successive same-parity bounds decreases to $r^2$. The [21 rational comparisons](scripts/c57_bound.py) give
$$
 \sum_{j>84}2r^j b_{jn}\le\frac{2r^{j_0} b_{j_0 n}}{1-v_0}<\frac{1}{2\cdot3^n},\qquad
 \int |f|^2d\rho\ \ge\ \frac{1}{4\cdot9^n\sum_{j=0}^{84} b_{jn}^2}.
$$
The second inequality is Cauchy–Schwarz and orthogonality. In (4) the prefactor is at least $1/4$. Count the pair of opposite entries at most three times. With $|dw|/w^2=|dx|/3$ and $\int_{-1}^1|f|^2dx\ge(\pi/2)\int|f|^2d\rho$, the mean **energy** gain per cut defect is at least
$$
 \gamma=\min_{0\le n\le20}\frac{1}{72\cdot4\cdot9^n\sum_{j=0}^{84} b_{jn}^2}>2^{-206}.
$$
This uses the integral over all frequencies in the energy identity, dropping only nonnegative contributions. The witnesses may depend on the connection. [Exact constants](results/r4/c57_bound.txt).

### Three directions without an incompatible torus assumption

Put $P=-E$, $\mu=2^{-208}$. On the finite direction-j auxiliary torus maximize
$$
 P+\mu d+\mu(b+m_j)
$$
over all repaired signed transports and triangle signs. An offending face or direction-j wall can be placed on a seam. The mean gain in P is at least $\gamma$ per cut offense, while the two penalties in this maximization lose only $2\mu$ per offense. The other two wall counts can exchange but their sum is unchanged in the mean. A maximizer therefore has $b=m_j=0$. In particular
$$
 P(X)+\mu d(X)+\mu(b(X)+m_j(X))\ \le\ \max_Y[P(Y)+\mu d(Y)]. \tag{5}
$$
The right side is on that same finite torus.

For any periodic plane configuration use bars to denote densities per base cell, with $\bar P$ computed by the trace per cell of $|M|/2$ on the infinite periodic system. Let $S_*$ be the supremum of $\bar P+\mu\bar d$ over **all** periodic configurations. Every periodic X descends to arbitrarily large direction-j tori by choosing common multiples. Conversely every finite maximizer extends periodically. The error in replacing P per cell by its infinite repetition tends uniformly to zero. For any fixed polynomial in M the traces per cell agree as soon as the periods forbid winding at its degree. Approximate the continuous absolute value uniformly on $[-3,3]$, with just 24 nodes per base cell. Thus (5) implies
$$
 \bar P(X)+\mu\bar d(X)+\mu(\bar b(X)+\bar m_j(X))\le S_*
$$
**for each j**. A sequence tending to the supremum must have $\bar d\to0$. At fixed walk radius almost every disk in this sequence has no wall and no bad face. There one can straighten the connection and the signs are constant. The two signs have equal local traces of even powers by conjugating $-K$ by a sign alternating along the external paths and constant on each triangle. Polynomial approximation now gives $\bar P\to P_0$, the uniform plane value. Consequently
$$
                 \bar P(X)\le P_0-\mu\bar d(X). \tag{6}
$$
The direction bonus in (5) is important. Forcing just one direction of walls to vanish at one maximizing torus would leave the other two directions uncontrolled.


## 5. Finite size, parity and the physical band

Use the actual $L\times L$ base, $V=L^2$ and $R=\lfloor L/8\rfloor$. Write $A=I-M^2/9$ and $q=1-1/9216$. On any cover $0\le A\le I$ and on a good uniform plane $A\le q I$. In the trace formula for $P=\operatorname{Tr}|M|/2$ the nonscalar terms are $-\sum_{n\ge1}c_n\operatorname{Tr}A^n$, with
$$
 c_n=\frac3{4n}\binom{2n-2}{n-1}4^{1-n}\le\frac3{4n^{3/2}},
 \quad \sum c_n=3/2,\quad \sum_{n>R}c_n\le\frac3{2\sqrt R}.
$$
This is the binomial expansion, with the central binomial bound by induction. Through R the finite trace equals the trace of its plane repetition times V by walk locality. For an upper bound on finite P drop the negative finite tail. The repeated tail is bounded using $\operatorname{Tr}A^R$ with trace over one period.

At a cell x choose the largest $h_x\le R$ for which the box of radius $2h_x+2$ in maximum norm has no defect anchor, or zero if none. Anchor each face at the lower-left cell of its contracted square after contracting direction 0, each wall at the A cell. For positive $h_x$ all walks contributing to the diagonal of $A^{h_x}$ see uniform chirality and trivial transport around every enclosed face. Its diagonal is bounded by $q^{h_x}$, also true for zero depth.

Use the **cumulative** count $N_h=\#\{x:h_x\le h\}$ for $h<R$. Each such cell lies within $2h+4$ of a defect copy. The box count on the quotient gives $N_h\le(4h+9)^2 d\le100(h+1)^2d$. Since $A^R\le A^{h_x}$, telescope $q^{h_x}=q^R+(1-q)\sum_{h=h_x}^{R-1}q^h$ before summing over cells. Thus
$$
 \operatorname{Tr} A^R
 \le 24 V q^R+24(1-q)\sum_{h=0}^{R-1}N_h q^h
 \le 24 V q^R+2400d\,\frac{1+q}{(1-q)^2}
 \le 24 V q^R+2^{39}d .
$$
This is a local use of the flat gap. A curved cover may have zero modes.

The preceding direct tail argument gives an error at most $3\operatorname{Tr}A^R/(2\sqrt R)$. A local polynomial improves it to $6\operatorname{Tr} A^R/R$ as follows. In the tail $n>R$, keep the common factor $A^R$. On an eigenvalue $x=\cos\theta$ of $M/3$ expand the remaining $(1-x^2)^k$ with $k=n-R$ into cosines. Its complex Fourier coefficients at $2j$, $-k\le j\le k$, are $(-1)^j4^{-k}\binom{2k}{k+j}$. Retain only $|j|\le R$, giving a polynomial of degree at most $2R$ in x. The discarded absolute weight is at most $\min(1,k/(2R^2))$ by the centered binomial variance $k/2$. Thus the error before multiplying back by $A^R$ is at most
$$
 \sum_{R<n\le R^2}\frac{3}{8R^2\sqrt n}+\sum_{n>R^2} c_n\le\frac{3}{R}.
$$
The resulting polynomial has degree at most $4R<L$, so its finite and periodically repeated traces agree exactly. Both errors are bounded by the same positive trace, which also agrees. This gives the factor six above without a gap assumption on the curved matrix.

Combining with (6) for $R\ge4$ gives
$$
 E(X)\ge -VP_0+\left(\mu-\frac{6\cdot2^{39}}{R}\right)d-36V q^R . \tag{7}
$$
For a flat uniform configuration $|E+VP_0|\le36Vq^R$ in both directions by the same common polynomial and flat spectral bound. For instance take even L satisfying
$$
 \frac{6\cdot2^{39}}{R}\le 2^{-212},\qquad
 36V q^R\le2^{-212}.
$$
One deliberately loose sufficient size is $L\ge 2^{260}$. Use $q^{9216}<1/2$ and $R\ge1000\cdot9216$, then double L by dyadic intervals, allowing a factor four in V within each interval. [Arithmetic and polynomial checks](results/r4/c57_bound.txt). For comparison the [short high-frequency and direct tail estimates](results/r4/c57_gap.txt) alone give a sufficient $2^{3400}$ with $\mu=2^{-1532}$. Neither is an estimate of the necessary laboratory size.

### Projection at zero defects

Fix a connected flat component, with one or two sheets over the base. Its Z product is $+1$ because its triangle count is even. At $t=0$ the ground parity on each ordered four-node path is the product of its two outer signs by the Pfaffian. Multiplying cancels precisely the path sign factor in the required parity. This works in any frame and does not assume an arbitrary product of outer signs to be positive.

In a given binary cycle character there is a unique unrestricted vacuum at $t=0$. It passes projection by the path comparison. The four flat sign choices of each connected covering torus are exactly its binary holonomies. The only crossing as t increases is (3) at the constant mode, which occurs only for trivial holonomy. It is a single self-conjugate pair and changes Pfaffian sign once. The other three characters admit their vacua. An occupation on any flat uniform component at $t=1$ costs at least $1/16$.

For a connected double cover the physical deck transformation is a translation. Each flat sign class is fixed since translations act trivially on cohomology. To compute its scalar on the three continuing vacua, go to $t=0$ on those characters alone. On each outer pair the Z's agree, with value $s_e$ on that lifted edge. The middle spin is in the unique positive ground vector of $-2s_e Z-X$. Products of the three incident $s_e$ equal $\chi$ at each triangle. Take the deck-invariant reference with all $s_e=\chi$. Project onto any cycle character having the chosen triangle signs. This projection is nonzero. Modulo internal triangles the cycle group maps isomorphically to the cycle space of the contracted honeycomb, by contracting each triangle and suppressing the middle path nodes. A nonempty external cycle flips the corresponding $s_e$ by X or Y at its corners, giving an orthogonal basis configuration. Thus only the triangle subgroup contributes to the reference expectation of the projector, and all its terms agree. The projected reference is deck even and is the desired path vacuum. Its discrete deck eigenvalue persists on each noncrossing continuation. There is no claim that t is a gapped physical path through the crossing. On disconnected components the swap is the ordinary permutation of spin factors with no fermionic sign.

There are four flat exchange bundles. The trivial one gives the symmetric square of three colors, dimension six. The three nontrivial bundles each give three colors. Thus the band has $6+3\cdot3=15$ states at fixed chirality. The two signs have identical spectra by the antiunitary. Excited Gauss characters cost at least two, repairs at least $U-4$ relative to the repaired comparison, and failed flat parities force at least one occupation. At $U=6$ the preceding bounds give
$$
 \boxed{E_{30}-E_1\le72L^2 q^{\lfloor L/8\rfloor},\qquad
           E_{31}-E_{30}\ge 2^{-209}}
 \tag{8}
$$
in units of J at the stated sizes. The coefficient of d in (7) is positive even after allowing the flat bandwidth. For fixed $U>4$ also require the bandwidth below $(U-4)/2$ and take the minimum with that quantity for the gap.

### Local indistinguishability within each sign

Let $\Pi_\chi$ project onto the 15 states of one sign. For any fixed disk D there is a constant $C_D$ such that for all sufficiently large L and operators O supported in D,
$$
 \big\|\Pi_\chi O\Pi_\chi-\omega_\chi(O)\Pi_\chi\big\|
 \le C_D\|O\|q^{\lfloor L/8\rfloor}.
$$
Here $\omega_\chi$ is the plane expectation defined by the same local flat frame average and the two identical free vacua. This statement about fixed disks follows from the microscopic solution.

First take a matrix unit on link bits times a spin Pauli word. The exchange holonomies can be measured outside D. In the same exchange orbit, two flat assignments agreeing outside D differ by a frame change localized in a slightly enlarged disk. Indeed the difference is exact and its potential is constant on the connected exterior. Each such change can be removed inside matrix elements by the $G_u=1$ condition, leaving a local spin word and diagonal link controls. The remaining frame weights are uniform, since the local frames have the uniform distribution modulo their one constant redundancy. This procedure can be done on a fixed enlarged disk, checking flatness and finding the supported potential there.

Fix the resulting representative. The two sign holonomies per connected covering torus can be measured by cycle products outside the lifted disks, since deleting disks leaves both homology generators available. Thus this local spin word has zero matrix element between distinct cycle characters of flat vacua. In particular there is no cross term between different characters in a deck-symmetrized state. The remaining diagonal element vanishes if the word anticommutes with any cycle. This commutation condition can be checked locally by extending the disk slightly and using the cycle generators there together with noncontractible cycles in the exterior.

Otherwise the word, up to a known Pauli phase, is a product of bond generators. Indeed the symplectic orthogonal of the cycle subgroup has binary dimension $18m-(3m+1)=15m-1$ on a component, exactly the dimension of the generator span from §2. It has a **local** expression. At an exterior corner the three incident inclusion bits must agree, while at an exterior T the field bit must vanish and the two outer bits must agree. The exterior of the lifted disks is connected on each component. Subtract the one all-nonfield relation there if needed. The resulting expression has bounded support and can be found using only the local Pauli matrices.

Finally straighten the transport on this disk. Evaluate the resulting Majorana word by Wick's identity in the admitted vacuum. The pair correlations use the flattened matrix $\operatorname{sgn}(M)$, whose expansion
$$
 \operatorname{sgn}(M)=\frac M3\sum_{n\ge0}4^{-n}\binom{2n}{n}A^n
$$
has norm tail at most $q^{R+1}/(1-q)$ after degree $2R+1$ in M. Its retained entries between fixed local sites agree exactly with the two plane sheets, since no winding is possible and transports can be straightened on the whole walk neighborhood. The Pfaffian for a word of fixed length has a bound of the asserted form. This also applies to the deck average and hence to an arbitrary operator by finite-dimensional expansion on D. Across the **two** signs, the triangle observable of §1 already distinguishes the vacua. The fixed-disk estimate supplies no assumption about a complete set of excited ribbons.

## 6. A single-layer corollary

C58 removes all swap variables, the second sheet and the transverse middle sites, keeping unit triangle bonds and direct external Z bonds. This is the isotropic star model up to on-site Pauli choices. Use consistent right-handed triads or track the bond signs when changing axes. Equations (2)–(7) apply with scalar transport and $K_6$ directly. The cuts go through the direction-0 bonds. The two lengths become 5 and 9 and the first corrections are unchanged. In the Schur formula the minus seam is itself a bond-sign choice. The estimates are only strengthened. There are $6m$ spins, $6m$ Majoranas and $9m$ generators with one scalar relation and $3m+1$ cycles, giving one parity of dimension $2^{3m-1}$. Use the product of external dimers to impose parity. At $t=0$ each positive dimer is ferromagnetic and the product comparison is unchanged. Equation (3) leaves three flat colors per sign. This yields a rigorous uniform-flux selection and gap estimate for this orientation of the known single-layer model. The proof concerns the matter energy and physical projection on tori. It does not assign a nonzero gap to every one-particle matrix.


## 7. Which exchange gauging? A microscopic symmetry test

The main ambiguity in using C44 was the extension at defect junctions. The following argument fixes that ambiguity within the finite-gauging description. It does not infer braiding from the torus rank.

### Work in one broken-symmetry vacuum

Choose the positive sign, reversing orientation if necessary. One can separate this vacuum by adding a **proof-only** local projector cost for each triangle outside the chosen central holonomy, and for a nonidentity large-face holonomy in the chosen background. These terms are gauge-orbit sums of the local cycle tests. More explicitly, straight internal triangles need exchange product $+1$ and both transported w's equal to the chosen sign. On each large face with those adjacent tests passed measure (2) by the two closed lift cycles, counting a nonclosing permutation as failure. On a failed adjacent test one may set the large-face cost to zero. These commuting positive additions annihilate exactly the desired low states within the old low band. The two uniform signs are different thermodynamic vacua even before adding these terms. This selection is not a gapped interpolation preserving a 30-dimensional cluster down to rank 15.

At fixed choice, the sign constraints may replace the original F,W costs after increasing the new costs to dominate them term by term. Full exchange flatness and the Gauss projectors can be added or increased freely. This leaves the same low eigenvectors with the same gap bound above the selected band once the sign cost is fixed large enough. In particular it gives precisely the flat-sector ground states of the standard lattice gauging of two independent selected sheets. The only gauge matter action is the actual permutation. On any contractible region with a flat exchange connection, parallel transport removes all bits there. The Gauss average sums local frame choices with equal weight. Cutting open along an exchange string gives the two ordinary sheets with their names exchanged across the cut. Closing a time step with the Gauss projector sums exactly the temporal frame changes. For a fixed flat space-time bit assignment every local matrix element therefore contracts as a single-sheet spin network on the double cover, including the time identifications. No sign from exchanging fermion Fock spaces should be inserted in this spin identity.

A bare observation that some local Gauss maps are permutations would not exclude a hidden symmetry-protected layer in their ground state. The next check is stronger.

### A local representation of the entire signed gauge change

Introduce auxiliary fermions only for the proof. At each corner and in each sheet use four Majoranas $b_X,b_Y,b_Z,c$ with constraint $D=b_X b_Y b_Z c=+1$ and $\sigma^\alpha=i b_\alpha c$. At T use $b_L,b_R,p,q$ with $D=b_L b_R p q=+1$. There $Z=i b_Lp=i b_Rq$ and $X=ipq$. These give the Pauli algebra in the indicated sector. At each site choose the complex structure so that D is even fermion parity. For example, in the listed Majorana order use pairs $(1,2),(3,-4)$, where the minus negates the fourth generator. Act on the two species of complex fermions by the same real orthogonal matrix in the layer index and second-quantize with invariant vacuum. The two individual sign changes are precisely the D's. The permutation is the physical swap on the even-even space since the graded swap sign is then one. The construction applies equally at T.

Use two auxiliary sign bits $s_{b,r}=\pm1$ per link in addition to its actual bit g. The link label is
$$
 O=\operatorname{diag}(s_0,s_1)P_g,\qquad
 (P_g)_{r,t}=[t=r\oplus g].
$$
These matrices form $B_2=D_4$ of order eight. Let
$$
 B_{b,r}=-i b_{u,r} b_{w,r\oplus g}
$$
with the port Majoranas from the bond under consideration. At fixed bits they are disjoint pairs. The operators are diagonal in g and commute on the whole space. An external T uses the p or q matter Majorana according to which end it presents. The product of the two spin Paulis on an edge is $B_{b,r}\,i c_{u,r}c_{w,r\oplus g}$ with this convention.

Start all s at $+1$ and, on each edge, flip its sign bit r conditioned on $B_{b,r}=-1$. These are local even unitaries of bounded depth, commuting even when they share a vertex. The image satisfies $s_{b,r} B_{b,r}=1$. Conjugating a D now flips all the incident signs at that port's layer, including the incoming row determined by g. The swap gauge change becomes permutation on the fermions with row permutation on outgoing links and column permutation on incoming links. To see this last statement on the input with blank bits, the outgoing row swap may be extended to the blank s registers since it fixes their initial state. The conditional flips are then covariant. Thus on the Gauss-invariant subspace we have exactly
$$
 O_{uw}\longmapsto h_u O_{uw} h_w^t,\qquad
 c_u\longmapsto h_u c_u,\qquad b_u\longmapsto h_u b_u
$$
in passive coordinates, for all signed permutations $h_u$. Reversing the copying unitary proves surjectivity on this subspace. The constraints are hard identities in this auxiliary description. There are no free sign registers in (1). The matter Hamiltonian uses $i c_u^t O c_w$ and the T fields. The port constraints are equivalently the **maximal eigenspace** of $-i b_u^t O b_w$ on each edge, eigenvalue two. They describe ancillary gapped dimer bands in the same representation. The central transform $-I$ acts by total fermion parity. No projective choice of the gauge generators has been made.

Put
$$
 R_*=\frac{1}{\sqrt2}\begin{pmatrix}1&-1\\1&1\end{pmatrix}.
$$
It normalizes the eight signed permutations. Rotate the layer index everywhere by $R_*$ and relabel each O by $R_* O R_*^t$. This maps the full invariant subspace to itself, preserves the maximal-eigenvalue constraints just described, the matter hopping and transverse fields, and all tests of central holonomy. In particular it preserves the selected chiral ground states. The individual F,W penalties on **rejected** sectors need not be invariant. For an exact symmetry on the invariant space choose the comparison with only the central tests, omitting separate exchange-only costs. The inverse is equally local. The group automorphism itself has a close predecessor in the nonchiral double, Li–Song [2602.10110](https://arxiv.org/abs/2602.10110), Eq. (18).

### Extending the symmetry to open lines

The two linear characters
$$
 h(O)=\det P_g,\qquad l(O)=s_0s_1
$$
are interchanged by $R_*$. Their product is the determinant. Both are trivial on $-I$. There is a subtlety in applying the preceding construction to an open h ribbon. Its endpoints violate the swap constraint, and a rotated endpoint would violate the previously hard D constraints. We can extend the transformation to a locality-preserving unitary on the **whole spin space** with a product-state qubit attached to each matter site. These spectator qubits occur only in the proof. They start and finish in their trivial product state on the low band.

1. Call this spectator $l_u$ and use an additional temporary blank qubit $a_u$. Encode the two spin factors at u into the two local Fock spaces with $D_{u,0}=D_{u,1}=Z_{l_u}$. Use identical bases on the two copies of each parity, choosing the even basis as above. Total on-site fermion parity is always even. On the odd-odd space the exterior swap has a minus sign. Consequently the exterior swap times incident bit flips is $\widetilde G_u=Z_{l_u}G_u$ in the spin coordinates.
2. Coherently copy $\widetilde G_u$ into $Z_{a_u}$ for all u, by applying $X_{a_u}$ on the negative eigenspace. Then copy the port signs into the link blanks as above. All operations have bounded depth by bounded incidence. In these coordinates the image consists exactly of the port constraints and the **invariant** subspace for the full signed gauge action, now with an extra local factor for a transformation t,
$$
       Z_{a_u}^{(1-h(t))/2}\; Z_{l_u}^{(1-l(t))/2}.
$$
Indeed the two individual sign changes give the D constraints with $Z_l$ and the exchange gives the swap constraint with $Z_a$. Inverting the two copying steps first restores every link blank, then restores every a blank, and leaves precisely the chosen local Fock spaces. This proves surjectivity for arbitrary physical star eigenvalues.
3. Rotate the fermions and the O labels as above and **swap the a and l qubits**. This intertwines the new gauge action, preserves the port constraints and hence maps the entire image of the isometry E onto itself. Decode. The result $U_*=E^\dagger(\mathrm{rotation\ and\ swap})E$ is a unitary on the enlarged spin space. In particular it preserves the physical low band tensored with the blank spectators, since there both stored charges are positive and the central holonomies and matter spectrum are preserved.

The unitary and its inverse enlarge support by only a bounded distance. To conjugate any local spin operator, represent it on the even total-parity spaces at its sites, perform the local fermionic gates and compress the blanks and local encodings. Every local input operator has an even extension. An even word with odd parity at some site has zero compression there. All surviving words are even at each site and therefore local spin operators, with no fermionic string. Compression is multiplicative for the induced conjugation since the whole encoded space is preserved. This gives a locality-preserving map of all ribbon processes, including their endpoint disks. Adding a pinned product qubit has no effect on those processes modulo local endpoint changes.

For a path from u to v the encoded h line is $\prod h(O_b)X_{a_u}X_{a_v}$. The endpoint flips undo the change in stored star eigenvalues on decoding, so it is exactly the physical $\prod z_b$. Its image is $\prod l(O_b)X_{l_u}X_{l_v}$. The end factors cancel on joining and are absent on closed loops. Both lines square to the identity and the l line inherits bosonic exchange from h. A further check is $U_*^2=\prod_u G_u$. In fact $R_*^2$ is a gauge transformation with $h=l=-1$, so its global action on the encoded matter and links equals the product of $Z_aZ_l$, which decodes to this expression. The [one-link test](scripts/c57_open.py) constructs E on all 128 columns of two matter sites with spectators and one link, with the ordinary fermionic ordering signs. It checks unitarity, the square, both endpoint constraints and the actual open Wilson conjugation by [integer matrix identities](results/r4/c57_open.txt).

In particular the exchange charge h must move to **a different boson**. The distinction is detectable on the physical ground band. On a straight exchange bundle h has trivial closed Wilson loop. The l loop is the product of the two binary signs along that cycle. Among the three admitted sign choices on each disconnected sheet one can choose identical or different values along that cycle, producing both signs after symmetrizing. Thus l is neither trivial nor h. On a nontrivial exchange bundle h itself can be negative. This rules out screening the two characters to the same line. It is the extra microscopic datum used below.

## 8. The exact category test

**Topological inputs.** Use Kitaev's identification of a gapped index-one Majorana band with dynamical parity gauged and no other order as the Ising theory $\mathcal I_+$ with $\theta_\sigma=e^{\pi i/8}$, or its reverse. Use the ordinary finite-gauging correspondence for a decoupled bilayer with on-site exchange, flat link projection and Gauss average, including the flux sectors and equivariantization. These are the physical inputs of the category conclusion. The signed description in §7 makes the matter representation, dimer ancillas and parity projection explicit. Ungauging exchange leaves two independent layers. Dropping the other sheet in the same description gives a parity gauge theory of the single-particle band of §3 plus local dimer bands of zero index. The choices of central signs are fixed background signs. The discrete action on the neutral product exchanges the two copies. The following is an exact deduction from those inputs. It resolves the junction **choice** even if one does not postulate the VOA identification for microscopic spin edges.

For the exchange of $\mathcal I_+\boxtimes\mathcal I_+$ the invertibles form the induced exchange module $\mathbb F_2^2$. Its positive-degree group cohomology vanishes by Shapiro's lemma, in particular the fractionalization choice $H^2$ is trivial. The categorical exchange lift exists. The remaining choices of faithful crossed extension for this lift form an $H^3(C_2,U(1))=C_2$ torsor, by [ENO as formulated in 1510.03475](https://arxiv.org/abs/1510.03475) §3.4. Existence follows also from the model category constructed here. Multiplying the associator of three odd objects by $-1$ and multiplying an odd-odd braiding by i realizes the other choice. This is the graded product with the two-object semion data, with the auxiliary grading action trivial. Equivariantization keeps the same fusion ring, the neutral braiding and the electric charge. With positive dimensions the squared twists of odd objects acquire a minus sign. This follows also from balancing in the unit channel for the self-dual objects used below.

### A representative and its de-equivariantization

Use Galindo–Lentner–Möller [2411.12251](https://arxiv.org/abs/2411.12251), Theorem 5.12 and Propositions 5.14–5.16. Take $\Gamma=\mathbb Z/16$, $z=e^{2\pi i/64}$, representatives 0 through 15, and
$$
 \sigma(a,b)=z^{2ab},\quad \omega(a,b,c)=(-1)^{a\lfloor(b+c)/16\rfloor},
 \quad q(a)=z^{a^2},\quad \bar\delta=0,\quad
 \varepsilon=1,\quad \alpha=z^{-4},\quad\beta=z^4 .
$$
These are the rank-one $4\mathbb Z$ reflection data, including the sign of [2409.16357](https://arxiv.org/abs/2409.16357) Theorem 8.1. Equivariantize by inversion. Names and twists in the file are as follows.

| Objects | Origin and equivariance | Dimension | Twist |
|---|---|---:|---|
| I,J | line 0 with signs $+,-$ | 1 | 1 |
| K,L | line 8 with signs $+,-$ | 1 | 1 |
| $Y_a$, $1\le a\le7$ | lines $a,16-a$ exchanged | 2 | $z^{2a^2}$ |
| D,E | reflection label 0 with $+,-$ | $\sqrt8$ | $z^4,-z^4$ |
| P,Q | reflection label 1 with $+,-$ | $\sqrt8$ | $z^4,-z^4$ |

Total FP dimension is 64. **Exchange charge is K in this description**, with L an equivalent possible naming. J is the charge of inversion of the pointed theory. Here is a categorical verification of the exchange interpretation.

Condense $I+K$. By balancing the centralizer of K is I,J,K,L, $Y_2,Y_4,Y_6$, D,E. The pairs $(I,K),(J,L),(Y_2,Y_6)$ descend to the unit, a boson b and an object t of dimension two with twist $e^{\pi i/4}$. Each fixed point $Y_4,D,E$ splits into two, exchanged by the recovered symmetry, since the cyclic stabilizer has no projective obstruction. The pieces of $Y_4$ are two fermions $f_1,f_2$. Those of D and E have dimension $\sqrt2$ and twists $+e^{\pi i/8}$ and $-e^{\pi i/8}$ respectively. This local category is modular of dimension 16.

For clarity, the following argument fixes its tensor factors. The boson b takes the two D pieces to the E pieces by $J D=E$. For a D piece s the product $ss^*$ has dimension two, contains the unit once and hence has one more invertible summand stabilizing s. It cannot be b. The two D pieces are interchanged along with the two fermions, so have different stabilizers. Duality preserves the stabilizer subgroup in a braided category, so each is self-dual. Their stabilizing fermions each have order two. Label them so $s_i^2=1+f_i$. The subcategory generated by $s_i$ is a nondegenerate Ising category, since the fermion has monodromy $-1$ with $s_i$. Products $s_1s_2$ cannot contain invertibles as those preserve the stabilizer. Thus $s_1s_2=t$ and balancing gives trivial monodromy. The factors centralize and their dimensions exhaust 16. By the classification of braided Ising categories with positive dimensions the twists give precisely two $\mathcal I_+$ factors. The recovered symmetry swaps them. This identifies the neutral category and action, beyond matching a list of spins. In particular the recovered action on the factors is conjugate to exchange since a braided Ising factor has trivial braided autoequivalence group up to isomorphism.

### Excluding the other junction choice

K fixes D,E and exchanges P,Q. L fixes P,Q and exchanges D,E. J fixes none of these four objects. Exactly D,E among them centralize K. In the other $H^3$ choice the squared twists of D,E stay $z^8$, while those of P,Q become $-z^8$. Any unitary braided symmetry moving K to a different boson would have to take its two fixed dimension-$\sqrt8$ objects to the corresponding fixed objects of L or J. J has none, and for L their squared twists disagree. This is impossible. The symmetry of §7 therefore forces the **displayed** representative. This step uses a permutation of physical electric lines and explains why rank 15 alone is insufficient.


## 9. What was verified and what remains physical input

[Construction](scripts/c57_symbols.py) uses the two fixed reflection labels and the sixteen cyclic labels before equivariantization. In each three-leg inclusion pick the lexicographically first allowed underlying triple $(a,b,t)$. Its simultaneous inverse has relative sign equal to the product of the three equivariance signs times the tensorator (12) of [GLM](https://arxiv.org/abs/2411.12251). Discard a fixed triple with negative sign. Give a pair of distinct triples landing on the same underlying output the common normalization $1/\sqrt2$. If the outputs differ each has coefficient of modulus one. These inclusions are isometric and exhaust the invariant lines. There is at most one surviving orbit per channel. With the nontrivial underlying associator and crossed braiding from GLM §5.2, take the right splitting adjoint times the associator times the left splitting. For R use the target splitting adjoint, the equivariance of the crossed right leg and the crossed braiding on the source splitting. The two output components of each orbit object give identical scalars, checked during construction. Arithmetic is in $\mathbb Q[z]/(z^{32}+1)$ with the positive-angle primitive root of largest real part, index 32 in real-imaginary lexicographic order.

* [C57 complete spec](results/r4/c57_nfr.json) contains 400 positive N entries, 17,276 nonunit F entries, including 408 zeroes, and 371 nonunit R entries. Strict units are implicit. Replace z by its inverse for the reverse theory. Complex conjugation preserves all equations.
* [The frozen package](scripts/c57_verify.py) ran its original full NFR call with braided verification, [PROVED for all three stages](results/r4/c57_verify.txt). Its [progress log](results/r4/c57_progress.log) reports 9,915,312 scalar pentagon rows and 347,160 hexagon predicates, including forced-zero cases. There was no fusion parent or supplied verdict. [Resource log](results/r4/c57_rss.log).
* [Mirror calculation](scripts/c57_mirror.py) sends each $z^k$ with $0<k<32$ to $-z^{32-k}$ in every F and R entry, keeping the same embedding. This also conjugates the twists, with $c_-=-1\bmod 8$. The [full mirror spec](results/r4/c57_mirror_nfr.json) independently returned [NFR PROVED](results/r4/c57_mirror.txt). The [offline audit](scripts/r4_audit.py) compares the two files coefficient by coefficient and binds both proof records to the bytes checked.
* [Independent arithmetic](scripts/c57_independent.py) reads those same bytes, imports no constructor and computes in the signed cyclic group ring. It compares all 1,079,296 admissible pairs of extreme pentagon paths, both hexagons on 18,432 entries including units, unitarity, the quantum-trace twists, balancing, Verlinde, nondegeneracy and the centralizer and fixed-point tests. [Output](results/r4/c57_independent.txt). The normalized Gauss sum is $e^{2\pi i/8}$, giving $c_-=1\bmod 8$.
* [Independent spin check](scripts/c57_local.py) builds the incidences from the cell, checks the endpoint matrices, odd and even triangle parity words, local Majoranas, the exterior action of the signed group, all 512 transformed links and the 15 projected signed-holonomy orbits. [Output](results/r4/c57_local.txt). The [formal cut test](results/r4/c57_paths.txt) enumerates the paths and all 512 middle-wall sign pairs. Even both adjacent ratios together miss 32 cases. The longer ratio cures all of them.
* [Two-seam check](scripts/c57_sew.py) assembles the two open skew matrices, the original torus and both reflected tori with a seam sign. [Rational determinant comparisons](results/r4/c57_sew.txt) at $w=3/2,7$ check the Schur and overlap identities including the strict inequality on a curved example. The universal estimate is proved in §4.
* [Second junction choice](scripts/c57_variant.py) applies the graded associator and braiding change to the same data in memory. The [independent replay](results/r4/c57_variant.txt) passes the full path identities also in this case and records twist-square exponents 8 and 40 for the two sets of fixed objects. The package submissions concern the two chiralities of the physically selected extension only.

**Rigor ledger.** Equations (1)–(8), the physical band, the local change of variables and the F/R verification are separate exact results. With Kitaev's parity-gauging identification and the standard physical rule for finite on-site gauging, this gives an R0/L1 model in the sense of a Kitaev solution. There is no residual selection of an unknown defect cocycle within that rule. For a stronger requirement of a direct mathematical theorem about microscopic sectors, the missing bridge is to prove that the full deconfined sector category of this local Gauss model is the ordinary finite gauging of the index-one sheets. The abstract ENO theorem assumes a crossed category. It does not supply that lattice-to-category theorem. In that stricter reading, taking the single-sheet Kitaev result as in the question, the category claim is **R2/L1**. The exact spectral comparison needs neither identification. If even the Kitaev input is withheld, the two physical inputs in §8 should both be kept explicit.

The [reconstruction in §10](#10-c62--a-shorter-set-of-physical-inputs-for-8) replaces the finite-gauging premise by explicit ribbon and torus axioms. The [planar version](#planar-reconstruction-without-a-torus-rank-postulate) uses only ribbon operations and a localization premise and constructs a flux generator. These arguments still entail a physical assumption about the microscopic realization of topological sectors.

**Limits.** No stability interval under generic nonintegrable perturbations, no uniform one-particle gap on curved covers, no estimate of the observable gap on small devices, no interaction synthesis in a specific material and no claim of L2. Each phase is chiral, with a spontaneously selected orientation. The exchange gauging is multiplicity free. Neither the orbifold category nor the idea of its physical realization is new. [Novelty comparison](NOVELTY.md) includes a coupled-wire realization covering the same orbifold, exact bilayers and the flux literature.


## 10. C62 · A shorter set of physical inputs for §8

One can dispense with an independent assumption of **completeness of the exchange flux list**. Here is a reconstruction in the usual ribbon description of a gapped phase. State the precise framework first.

1. In each pure chirality use the standard Kitaev topological-sector framework. There is a unitary modular category of deconfined ribbons. Localized creation, transport and splitting processes modulo local changes at endpoint disks compute its morphisms. Its torus representation has one state per simple. A closed bosonic Wilson line acts by fusion along one cycle and by monodromy in the transverse basis. Locality-preserving isomorphisms of the ribbon processes preserving the vacuum give braided equivalences. These are topological field theory inputs. Neither a spectral gap alone nor verifier success establishes this framework.
2. Use the parity-gauged index-one sheet result of Kitaev, including the Ising ribbon processes on disks. No permutation defect data, flux rank, choice of gauging or microscopic edge VOA is specified.

Let $\mathcal B$ be the unknown category. The exact electric line $h=\prod_{\rm path} z_b$ costs only the two endpoint stars on an open path. Two copies cancel, transport is by commuting link matrices, and the endpoints have bosonic exchange. It can be moved across a flat face. Its closed noncontractible action is nontrivial. Its transverse eigenvalue counts are **9 positive, 6 negative**. For fixed holonomy along the first cycle the trivial pair contributes six and the other three pairs contribute three each. Hence the centralizer of h has rank 9. The trace is 3 and in the fusion basis counts exactly three h-fixed simples. They all centralize h by balancing. For the commutative algebra $A=1+h$ the local module category
$$
 \mathcal N=\mathcal B_A^0
$$
therefore has rank $(9-3)/2+2\cdot3=9$. In fact free induction identifies a length-two orbit and splits each fixed point by its two linearizations. This uses only the cyclic stabilizer and the electric line algebra. The crossed de-equivariantization is faithful by modularity of $\mathcal B$.

**Why one can lift all neutral sheet operations.** In a simply connected patch with no exchange flux, including at the neutral punctures, choose a reference frame at a root o. Every edge assignment is $g_{uv}=f_u+f_v$ with $f_o=0$. The spin relabeling $U_f=\prod S_u^{f_u}$ gives the exact map on operations
$$
 O\ \longmapsto\ \sum_{g\text{ flat}} |g\rangle\langle g|\otimes U_f O U_f^\dagger .
$$
It preserves products, adjoints and identities on this subspace. It intertwines the transported spin evolution there, with the positive selected-sign comparison of §7 chosen to be the sum of the two independent sign costs on flat patches. The old W cost can be dropped after those costs dominate it. Link operators h commute with this lift. In particular every such particle has trivial h monodromy. At fixed root, averaging all other frame choices is an isometry after division by the square root of their number, since the bit patterns are orthogonal. Fixing a root is essential. Averaging the last swap on a single non-invariant operator would erase its odd part.

An operation even under the simultaneous layer exchange commutes also with the root gauge change. An odd operation carries exactly one electric endpoint there. On changing the root from o to p its lift gets multiplied by $\prod_{op}z_b$ along the joining path, independent of path on the patch. Thus an odd operation can be placed on its own support with that endpoint, and two such changes compose according to $h^2=1$. This gives the free-module morphism rule explicitly,
$$
 \operatorname{Hom}_{A}(X A,Y A)
 =\operatorname{Hom}_{\mathcal B}(X,Y)
 \oplus\operatorname{Hom}_{\mathcal B}(X,Yh)
$$
for h-local X,Y. The multiplication is joining or erasing the electric segments. Endpoint disks may absorb these segments in the module description. It gives a local construction, since each elementary disk can choose its own root and only connecting electric segments change on overlaps.

More explicitly, for a non-invariant label first carry the direct sum of a label and its exchange, with a two-valued frame at its endpoint. The two projectors onto a definite sheet naming are half the sum and difference of the identity and the diagonal $(1,-1)$ operator on this direct sum. The latter is odd and so is available as the second component above. These are genuine idempotents after allowing A ends, exchanged by the character acting by minus on h. One can use the same induced pair for an invariant label. Insert these projectors on the lifted strands. All planar compositions and exchanges then reduce to the original ones by the displayed flat-patch identity. Changing a local gauge or displacing a joining h line does not affect them. No additional ribbon tension occurs along the strip since conjugation by $U_f$ gives the original lifted bond evolution and the electric line is tensionless. The construction also applies to limits of disk-supported ribbon operations in the stated framework since each lift is isometric. It gives a braided tensor functor
$$
 \mathcal I_+\boxtimes\mathcal I_+\longrightarrow\mathcal N .
$$
In particular it is not necessary to posit that the gauged ground state contains **only** the sectors constructed by lifting. A braided tensor functor out of a nondegenerate fusion category is fully faithful. For a quick proof, the unit in the target can occur in the image of a simple only if that simple is transparent. Indeed naturality of monodromy with a map from the unit, or the central algebra of the right adjoint applied to the unit, puts that algebra in the Müger center of the source. For the latter argument take the dominant functor to the fusion image. The two projection formulas identify its adjoint algebra's half-braiding with both the positive and the negative source braiding because the functor is braided. Thus the connected algebra is the unit, and adjunction gives full faithfulness. Rank nine now proves equivalence. Changing the root naming is the recovered exchange, as seen from the two idempotents.

It follows by the mathematical de-equivariantization theorem that $\mathcal B$ must be one of exactly the two possibilities tested in §8. The normalizer selects one. For a cross-check the two-cycle traces of characters $1,h,l,hl$ in the physical band are
$$
 \begin{pmatrix}15&3&3&7\\3&3&-1&-1\\3&-1&3&-1\\7&-1&-1&7\end{pmatrix}
$$
from [the signed pairs](results/r4/c57_local.txt). They distinguish the two moving charges from the determinant line. This derivation reduces the physical premise to the ordinary Kitaev sector and torus dictionary and its single-sheet result. Proving that dictionary from the quasilocal spin algebra, including existence and completeness of cone-localized sectors for a chiral band, would be a stronger statement. It is not proved here.

### Planar reconstruction without a torus rank postulate

There is a second route. It constructs a generating exchange defect using the open-line symmetry of §7. It does not require beforehand that the torus counts all simple sectors, that there are finitely many of them or that their braiding is nondegenerate. I give its physical hypothesis explicitly, because a conclusion about *every* ribbon requires a criterion for which excitations count.

Work with the standard planar description by transportable, localized ribbons in a pure vacuum. Assume their disk processes compose as a unitary braided tensor category with a simple vacuum, finite direct sums and splitting of projections. Finite endpoint degrees of freedom are local. Conjugations preserving the vacuum with bounded support growth in both directions act on the processes. Use the complete single-sheet Ising ribbon description with parity Wilson loop detecting a vortex. For localization require that protected disk processes can be represented between states obeying the exact vacuum exchange-flux and Gauss projectors outside their endpoint disks. One can also allow vanishing norm error under the *joint* projection when disks and separations increase. Local maps between such states are compared after restriction to those subspaces and resolution of the finite endpoint variables. This is the operational input here. A bound on each individual projector error without control of their sum would be insufficient.

There is a useful microscopic estimate for this premise. Let $N_G$ count failed stars, $N_F$ count **all** nonclosing exchange faces, small and large, and $N_{\rm rep}$ count repaired triangles. In any block $N_F\le b+2N_{\rm rep}$. A changed matching can affect one small and one large face, and every bad large exchange face remaining after repair is counted by b. From (7) and the repair bound, in operator order at $U=6$,
$$
 H/J+VP_0+36Vq^R\ \ge\ 2^{-209}(N_G+N_F).
$$
In particular a local limit of states of uniformly bounded energy above the band has finite sum of the expectations of all these defect projectors. For a fixed such limit the squared norm lost on imposing all tests outside increasing disks tends to zero, by the union bound for the commuting tests and summability. This is useful for isolated endpoints. It alone does not give a uniform localization statement for a whole family of moving and separating multiplets or the abstract ribbon calculus.

**An odd generator.** Lift the orbit of $(\sigma,1)$ and $(1,\sigma)$ on a flat patch. Retaining both sheet names and summing the transported maps gives a physical object D without choosing a global sheet. In this patch a loop of l is the product of the two binary parity Wilson loops. Indeed the copied port signs telescope into the two cycle characters, and the common background contributes its square. With one vortex inside it has value $-1$ on both components of D. The symmetry $U_*$ sends l to h, so
$$
                         T=U_*(D)
$$
is a deconfined h-odd ribbon. This construction needs no vortex transport law across an exchange cut as input. Support and vacuum behavior away from the ends follow by conjugation. It also proves nontriviality of h on the plane. The identity $h^2=1$ and naturality of double braiding give a binary grading by h monodromy, with projections onto its two signs. For h itself the commutation and exchange relations give $\operatorname{Rep}(C_2)$.

**Descent of every even ribbon.** Write $\mathcal C$ for the h-even part. With electric ends allowed it is the two-sheet theory. Here are the inverse maps for that assertion.

* An even endpoint has trivial product of the exchange bits around its boundary because that product is the h loop. Resolve the binary flux tests inside its disk. In each component, join the even number of failed faces in pairs by dual paths inside the disk and flip the crossed bits. This makes the connection flat. The original pattern can be retained in a local register, so no information about fusion outside the disk is lost. Resolution of the star characters at an endpoint and multiplication by h strings move them to a single root once electric ends are allowed. These operations have bounded support for fixed disks and introduce no energy along a joining electric string. Internal scalar modes at the disks are local in the specified description.
* On a connected, simply connected graph of n vertices with one root, the isometry
$$
 V_o|\xi\rangle=2^{-(n-1)/2}\sum_{f_o=0}|\partial f\rangle U_f|\xi\rangle,\qquad
             (\partial f)_{uv}=f_u+f_v\pmod 2
$$
is onto the subspace with flat bits and all nonroot stars positive. Gauge transformations away from the root act freely and transitively on the assignments, determining the amplitudes from the zero assignment. The last star acts as the simultaneous layer swap. On an embedded disk use a buffer and fix a frame on its exterior. The statement about interior changes is independent of that frame up to the simultaneous swap.
* In particular every restricted local map descends. For a matrix unit from g to $g'$ times a spin operator O its rooted matrix element is $2^{1-n}U_{f'}^\dagger O U_f$. When the unit is only on an interior subdisk sum over the common exterior. Since g and $g'$ agree there, $f'-f$ is constant on the connected exterior. With an exterior root it is zero there. Thus only supported frame changes and conjugations on the original support remain. For an odd endpoint move the root to that endpoint as above. Conversely the diagonal lift followed by compression gives O exactly. This checks both directions on a generating set, including nondiagonal link maps. For products of disk moves the intermediate subspaces are the rooted subspaces, so the maps preserve composition, adjoint and exchange. Only the electric segments joining roots change on overlaps. A process that moves a pair of odd defects *inside* an even disk can be treated as a single matrix element between its initial and final even states. It need not be projected to flat bits during that move.

Consequently after allowing h ends and splitting the two sheet projectors, every even process is a two-sheet process and conversely. Returning the last star at each endpoint amounts to choosing a compatible exchange action there. Indeed its square is one, its action on the product is the literal simultaneous swap and intertwiners must commute with it. Equivalently the free-module rule above followed by recovery of equivariance gives
$$
 \mathcal C\simeq(\mathcal I_+\boxtimes\mathcal I_+)^{C_2}.
$$
This is the equivariantization of the **neutral** theory alone. It has three invariant pairs with two linearizations each and three ordinary length-two orbits, hence nine simples and dimension 32. Its transparent subcategory is exactly $1,h$. To see this, forget equivariance and test monodromy against the induced pair of every object. Transparency upstairs would imply transparency with every object downstairs, where the center is trivial. Only the two linearizations of the vacuum remain. In particular D is simple and rigid, hence so is T by the local isomorphism.

**Exhaustion of the odd part.** For every odd object Y the product $T^*Y$ is even. Coevaluation and its adjoint make Y a summand of $T(T^*Y)$ since $d_T>0$. Thus every odd simple occurs in one of the nine objects $TX$ for X even simple. Their morphisms are finite-dimensional, since
$$
      \operatorname{Hom}(TX,TX')=\operatorname{Hom}(X,T^*TX')
$$
by rigidity of T and the right side is even. Splitting the finite-dimensional endomorphism algebras now gives finiteness and rigidity for the full category. A transparent object must be even, and of the two candidates there h has monodromy $-1$ with T. Thus the category is modular. De-equivariantizing by h gives exactly the faithful extension in §8. The same normalizer selects the stated associative and braided data.

In the verified coordinates one can name T as P, with $T^2=I+L+Y_2+Y_4+Y_6$. Fusing with the nine even objects supplies P, Q and $Y_1,Y_3,Y_5,Y_7$. The [disk and fusion test](scripts/c57_ribbon.py) checks all rooted columns, changes of frames and link matrix units on two joined faces, the complete grading and both sets of 81 adjunction counts for P and Q. [Output](results/r4/c57_ribbon.txt). These tests verify the finite identities. The planar proof isolates the remaining stronger question as validity of the localized ribbon description itself for the chiral microscopic phase.


## 11. C63 · The two isotropic couplings of the star lattice

The method gives more than a single soluble point. Give internal bonds strength $t>0$ and keep all other hopping and field strengths one. For C57 use $U>4t$. For C58 remove all swap and middle sites as in §6. The following result concerns fixed couplings, with no perturbation expansion.

For every $t\ne1/\sqrt3$ there is a positive uniform separation on sufficiently large even tori. In the unsplit single sheet this covers the two positive isotropic Yao–Kivelson regions. To make the conventional same-axis model explicit, at corner j send $(X,Y,Z)$ to $(\sigma_{j+2},\sigma_{j+1},-\sigma_j)$ where $(\sigma_0,\sigma_1,\sigma_2)=(X,Y,Z)$. This is a proper axis rotation. Both ends of an internal edge use the missing axis and the two external signs cancel on each direct bond.

Here are the modified estimates. Write $D_*=\max(2,2t+1)$ for the split lattice because the middle degree is two, and $D_*=2t+1$ for the unsplit lattice. Set $a_*=\min(1,t^6)$ and
$$
 W_* = 2D_*+8D_*^{21}/a_*+2,\qquad
 \gamma_*=\frac{a_*^2 W_*}{96\pi(2W_*)^{42}} .
$$
The path coefficients at offsets one and two acquire factors $t^3,t^5$, and each ratio acquires an additional t. Thus a first discrepancy is at least $a_*$. The remaining terms at $w\ge W_*$ are bounded relative to the first differing inverse power by $2D_*^{21}/(w-D_*)<a_*/2$. The Schur inequality gives at least $\gamma_*$ per seam defect after integration. Repeat (5)–(7) with $\mu_*=\gamma_*/4$. The projection and cyclic reflection calculations are unchanged.

For $0<t<1$ the determinant in (3) is at least $(1-3t^2)^2$. For $t\ge1$ it is at least $1+3t^2$ since $|1+x+y|^2\ge0$. Denote the appropriate lower bound by b. A common one-particle lower bound for the two systems is $\delta=b/D_*^{11}$, by the product of singular values. For the unsplit system the exponent 5 suffices. Use $q_*=1-(\delta/D_*)^2$. In §5 replace 3 in the trace coefficients by $D_*$. The cumulative count now gives $C_*=2400(1+q_*)/(1-q_*)^2$. For $R\ge4$ the per-defect tail correction is bounded by $2D_*C_*/R$ and the volume error by $12D_*V q_*^R$. Both tend to zero. For example require the former below $\mu_*/4$ and the latter below one eighth of $\min(\mu_*,2,2\delta,U-4t)$, omitting inapplicable penalties for C58. Half of this minimum is then a gap bound.

Below the crossing there are four admitted colors and hence 22 states per sign for C57 and four for C58. Above it there are 15 and three respectively. Only the upper region carries the chiral conclusion of §8. The bulk determinant vanishes at the transition. The thermodynamic comparison (6) even there does not by itself give a projected finite-size critical spectrum. No critical or generic anisotropic gap assertion is needed.

