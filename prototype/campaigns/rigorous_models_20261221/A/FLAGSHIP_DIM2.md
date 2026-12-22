# Round 9 · Local rank obstruction and a qubit model for string nets

## 1. A155–A158. Three small pair supports suffice locally

**Star theorem.** Take a sum of positive one- and two-site operators on a finite tensor product with a common zero. No geometry, translation symmetry, spectral gap or commutation assumption is required. In **one** pure zero let a site \(i\) have one-site rank three. Let three distinct sites \(j,k,l\) have one-site ranks \(d_p\le 3\) and satisfy
\[
               \operatorname{rank}\rho_{ip}\le d_p
               \quad(p=j,k,l).                                           \tag{1}
\]
Then there is a zero with a different one-site marginal. In particular the kernel cannot detect every one-site error. This rules out an exactly locally indistinguishable torus multiplet under the stated hypotheses. All other sites can have arbitrary dimensions. For four qutrits with full one-site ranks it suffices to find three pair kernels of dimension at most three at **one** center. There is no restriction on any other pair kernel.

This trades the graph-wide entropy assumption of [A147](FLAGSHIP_DIM.md#12-a147--a-sufficient-obstruction-for-termwise-qutrits) for a local rank criterion and uses individual positivity. It applies even to biased states with strictly positive conditional entropies. Its conclusion concerns distinguishability. It does not assert a product basis, an asymptotic lower bound on distinguishability independent of the state, or a no-go for larger pair ranks.

### Proof

Work on the one-site supports in the chosen vector \(\Psi\). Regard a pair support \(S_p\subset I\otimes V_p\) as the span of the columns obtained by contracting all other indices. A contraction on the center by a covector \(x\) gives a matrix \(M_p(x): S_p\to V_p\). Its entries are linear forms in three variables. A nonsingular change of basis in tensor calculations below only changes coordinates. We always construct operators on the original vector, extended off the one-site support in any way.

**Copying a local action.** Suppose three operators, each on a different leaf, have the same action on \(\Psi\). That vector is another zero. For each positive term, commute it past the operator on an untouched leaf and use that it annihilates \(\Psi\). Moreover any nonscalar such action implies distinct one-site marginals among the zeros. Otherwise polarization gives \(PAP=c_A P\) for each one-site operator and kernel projector \(P\). A nonscalar operator on a full marginal support cannot act as a scalar on \(\Psi\).

**A155.** If each of the three matrices is injective for some \(x\), take the same generic \(x\) for all three, using nonvanishing minors. Write \(\psi_a=(a\otimes1)\Psi\) for central covectors. For every \(a\), choose \(T_p(a)\) on the leaf with
\[
             T_p(a) M_p(x)= M_p(a),\qquad T_p(a)\psi_x=\psi_a .
\]
These operators act identically even on \(\psi_b\). Indeed to compare leaves \(j,k\), write \(\psi_b=T_l(b)\psi_x\) using the third leaf and commute. Thus they act identically on the original vector. Choose \(a\) independent of \(x\). The action is nonscalar already on \(\psi_x\). This argument alone works at arbitrary dimensions and any central rank greater than one.

**A156. The singular cases.** Assume a leaf \(j\) has no injective evaluation. The matrix family has neither a common kernel nor a common left null covector, by definition of the supports. Matrices all of rank at most one have a common image line or a common row line. Indeed a sum of two rank-one matrices with independent left and right factors would have rank two, and comparison against any two with a common factor fixes that factor for the rest. For a family of generic rank one with at least two columns this contradicts the support conditions and (1). Consequently the singular case has three rows, three columns and generic rank two.

For clarity, here is the small matrix-space argument. The nonzero adjugate has polynomial rank one and homogeneous quadratic entries. It factors into a column and row of linear forms. To see this, divide one nonzero column by its gcd in the polynomial ring. The other columns are rational multiples of this primitive column, hence polynomial multiples by unique factorization. Degrees are homogeneous, and a constant factor on either side would give a common kernel or cokernel. In particular there is a left null vector of linear forms spanning two or three dimensions.

* With three independent forms, change coordinates so the left null row is \(x^t\). Each column is \(A x\) for a skew matrix \(A\), by \(x^t A x=0\). They span all three skew matrices, since the columns are linearly independent as vector-valued polynomials. Thus \(S_j\) is the alternating tensor space in suitable bases.
* With two independent forms use \((x_1,x_2,0)\). The first two entries of each column are constant multiples of \((-x_2,x_1)\). Taking linear combinations of columns gives
\[
 S_j= U_j\otimes |0_j\rangle+
 \mathbb C\left(t_j\otimes|0_j\rangle+
     u_j\otimes|1_j\rangle+v_j\otimes|2_j\rangle\right),                 \tag{2}
\]
where \(U_j\) is a central plane, and \(u_j,v_j\) are independent. We can take the vacuum line normalized and use an orthonormal basis on its complement by absorbing basis changes into the three central vectors.

**A157. Eliminate the alternating case.** Write the tensor in these coordinates as \(\sum_{abc}\epsilon_{abc}|a,b\rangle w_c\) with independent \(w_c\). Contract everything in the \(w_c\)'s except leaf \(k\), producing a matrix \(W:\mathbb C^3\to V_k\) with columns the three contractions. The family has no common right kernel and spans the output support. If \(d_k=1\), (1) already fails since the center has rank three. Thus there is a \(W\) of rank at least two by the rank-one argument. The three matrices \(WA\) with \(A\) ranging over a basis of skew matrices are independent since every nonzero skew matrix has rank two. They lie in \(S_k\) in matrix notation. Hence \(d_k=3\), they span \(S_k\), and \(W\) must be invertible by the full output support. For any other contraction \(W'\), \(W^{-1}W'\) carries skew matrices into skew matrices by left multiplication. Testing the three elementary skew matrices forces all off-diagonal entries zero and equal diagonal entries. Thus every contraction is proportional to \(W\). The whole triple \(i,j,k\) factors from the rest, contradicting (1) for \(l\) since that pair rank would be \(3d_l\).

**A158. Handle (2).** Project the \(j\) index onto 1 and 2. The resulting vectors have central factors \(u_j,v_j\) multiplying the *same* nonzero exterior tensor \(w_j\). Thus \(S_k\) contains the plane \(\langle u_j,v_j\rangle\) times the entire \(k\) support of \(w_j\). By (1) that support is a line. The rest of \(S_k\) must span the other \(d_k-1\) leaf directions. In fact \(d_k=2\) is impossible since two dimensions are already taken, and at three the one remaining tensor must span both complementary directions. Hence \(k\) has form (2) with vacuum the indicated line and \(U_k=\langle u_j,v_j\rangle\). The same holds for \(l\). Repeating with each leaf shows
\[
 U_j=U_k=U_l=\langle u_p,v_p\rangle=:U
\]
for every leaf. The vacuum line in (2) is intrinsic, since projection to its quotient has only the single rank-two tensor and cannot contain a nonzero product. No two leaves can be excited at once. The component of \(\Psi\) outside \(U\) on the center is nonzero and all three leaves there are vacant. Applying a covector killing \(U\) in each presentation (2) shows that the remaining tensor on the exterior is identical up to nonzero scalars for all three arms. Each leaf can therefore lower its excited component to the vacuum with the same chosen nonzero central vector in \(U\) and the same exterior tensor. These are three nonscalar local actions with equal output. The copying argument finishes the proof. This step extends the vacancy argument in A151 to a coherent vacuum component. \(\square\)

### Checks and boundaries of the theorem

* The state \(|2,000\rangle+\sum_{p=j,k,l}(|0,1_p\rangle+|1,2_p\rangle)\), with the other leaves zero, has ranks three on all four sites and all three spokes. The spoke weights are \((3,2,2)/7\), the leaf weights \((5,1,1)/7\). The central weights are \((3,3,1)/7\). Thus both conditional entropies are positive by strict majorization. All three determinants vanish identically. Lowering the first excited letter gives \(|0,000\rangle\) by any leaf. This is the singular case that a generic-invertibility assumption would miss.
* On six sites in the equal-weight open Motzkin state, the middle pair support has dimension six, with three independent exchange or creation relations. The open chain has no nearest-neighbor branching star. [Bravyi et al.](refs/r8_1203.5801.pdf) use a qutrit and positive pair terms with boundary pinning. [Movassagh–Shor](refs/r8_1408.1657.pdf) extend the walks to \(s\) colors and dimension \(2s+1\). The standard [Fredkin spin chain](refs/r8_1605.03842.pdf) has three-site terms. These examples do not imply product structure from dimension alone. [Exact supports](results/r9_termwise.log) also test all possible stars, including non-neighbor choices, on the six-site Motzkin example.
* A153–A154 test particular clock proposals. In A150 the activated 01 component is a unitary times the input. Hopping the selector while leaving both qutrits untouched forces this component to zero on the active side, since it vanishes on the idle side. The alternative five-qutrit wall and its closed extra components are specified in [the support enumeration](scripts/r9_probe.py). Each rule lists the ordered sites and the two local words to equate, with all other indices fixed. At the middle site, exchange 1 and 2. All unobserved pair letters cost one. Even with these maximal diagonal exclusions nine unintended words survive, giving an extra zero by equal amplitudes on any surviving component for identity data transfer. This counterexample tests the proposed isolated wall at identity only.

## 2. A164. The microscopic qubit Hamiltonian

The **127-qubit** periodic cell gives the exact four-dimensional torus space of doubled Fibonacci dressed by a bounded-depth circuit and a fixed clock state. The full gap obeys the bounds of §§6 and 12,
\[
                          J/89\,962\le\Delta\le J/9\,269 .
\]
There are **1,050 distinct pairs per translate** and maximum degree **92**. Data degrees are 33, 35 and 39. This uses grouped frustration freeness. In particular a squared sum of three or more lowering operators expands into signed pair hops. Its constituent pair terms need not have a common minimum. The original A146 cell had 351 qubits, 2,705 pairs and degree 641. The lower bounds are in each model's own units of \(J\), without normalizing the largest physical bond.

For the Hamiltonian use only §§2–3 or the [flat coefficient file](results/r9_pairs.json). The [row file](results/r9_rows.json) is an alternative representation. The [independent decoder](scripts/r9_check.py) reads both, without importing the [constructor](scripts/r9_build.py).

### Sites and shifts

Use the triangular torus with unit vectors at 60 degrees and both periods at least ten. The six offsets in order are
\[
 (D_0,\ldots,D_5)=((0,1),(-1,1),(-1,0),(0,-1),(1,-1),(1,0)).
\]
At each center \(i\) use 124 private qubits, numbered 0 through 123. On each undirected nearest bond place one shared qubit. Write \(b_j\) for the bond to \(i+D_j\), \(a_j\) for the bond joining \(i+D_{j-1}\) and \(i+D_j\). These are boundary and exterior edges of the dual honeycomb, with corner \(j\) incident to \(b_{j-1},a_j,b_j\). Indices on the hexagon are cyclic. Label 0 is the unit and 1 is \(\tau\). The wire numbers in both files are \((a_0,\ldots,a_5,b_0,\ldots,b_5)\) starting at zero.

On a private qubit use \(s=|0\rangle\langle1|\), \(n=s^\dagger s\), and \(T_{xy}=s_x^\dagger s_y+s_y^\dagger s_x=(X_xX_y+Y_xY_y)/2\). For a matrix on positions, possibly with spectator coefficients, define
\[
             L(M)=\sum_{xy}s_x^\dagger M_{xy}s_y .
\]
If \(M\ge0\), this form is positive at all particle numbers by applying \(M\) to the column of annihilated vectors. Only diagonal entries are allowed to have spectator coefficients in the microscopic prescriptions.

Sum the following groups over all translates and multiply by \(J>0\) once. Write \(N=\sum n_x\), \(N_A=\sum_{x=0}^{23}n_x\) in the cell. Include
\[
                (1-N)/128+N_A(N_A-1)                                      \tag{3}
\]
in the same group as the entire local program of §3. The last summand is twice the sum of all unordered distinct density pairs among those 24. All terms conserve each \(N\).

### Six exclusions

These are the signed four-position exclusions of A141 with a changed crossing ratio. For direction \(k\) use the list \((u,p,q,v)=(3k,3k+1,3k+2,3k+3)\). The other participant uses its list for \(k+3\bmod6\). Each has prefix occupation \(m\) on indices less than its own \(v\), with classes 0 through 2 given by indices through \(u\), index \(p\), and index \(q\) respectively. Write \(m_t\) for these three counts. At number one class 3 is the remaining suffix, called holding this bond.

Take symmetric \(4\times4\) matrices \(M_t\) with common off-diagonals
\[
 M_{up}=M_{uq}=-1,\quad M_{pv}=-1/4,\quad M_{qv}=1/4
\]
and transposes, zero otherwise. Their diagonals in list order are

| \(t\) | \(u\) | \(p\) | \(q\) | \(v\) |
|---|---:|---:|---:|---:|
|0|12/13|845/476|611/196|35/234|
|1|12/13|13897/8092|10855/3332|595/3042|
|2|12/13|6617/3332|3575/1372|245/3042|
|3|1|2|2|1/4|

For each direction put the following at \(i\), with counts from \(j=i+D_k\),
\[
 L_i(M_3)+\sum_{t=0}^2 m_{j,t}\sum_{x\in(u,p,q,v)_i}
            (M_t-M_3)_{xx} n_{i,x}+2\binom{m_j}{2}.                     \tag{4}
\]
For directions 0, 1 and 2 only, also put
\[
       (1-m_i)(1-m_j)+\binom{m_i}{2}+\binom{m_j}{2}.                      \tag{5}
\]
Here \(\binom m2\) sums unordered distinct pairs of prefix occupations. The constant including (3) is \(385/128\) per translate.

## 3. One-qubit questions in the hopping graph

Put \(c_j=18+j\) for \(0\le j\le5\). Index 18 is also the exit of the last exclusion. Write \(x\) inside a scalar row for \(s_x\), and a displayed linear equation \(R=0\) for adding \(R^\dagger R\). Multiply **all** the rows and fields of this section by **8** in the energy. Real row coefficients \(w_x\) give \(\sum_x w_x^2 n_x+\sum_{x<y}w_xw_y T_{xy}\). For a one-qubit involution \(V\), define
\[
                      P_V^h=(1+h V)/2,\qquad h=\pm1.
\]
A field \((x,q,V,h)\) adds \(n_xP_V^{-h}(q)\). Use
\[
 d=(1+\sqrt5)/2,\quad t=1/\sqrt d,\quad D=1+d^2,\quad
 F=t X+t^2 Z,\qquad V_D=2(1,d)^t(1,d)/D-I .
\]
Here \(Z|0\rangle=|0\rangle\). The axis D in the files means \(V_D\).

**A159.** A connected scalar hopping matrix with nonpositive off-diagonals and any finite real diagonal cannot have a nonnegative null profile with both a nonzero input and a zero branch. At a zero position the equation forces every neighbor to vanish. Connectivity propagates the zero to the input. This rules out the unsigned version of the next three-position query in each fixed eigenvalue sector. The positive cross hop in its scalar square permits cancellation.

**A160.** A query \((x_0,x_1)=S_V(q;L;w_0,w_1)\) takes the next two unused private positions, the scalar input form \(L\), and positive weights defaulting to 1. Use
\[
          x_0/w_0+x_1/w_1=L,\quad (x_0,q,V,+1),\quad (x_1,q,V,-1).          \tag{6}
\]
Suppress \(V\) when it is \(Z\). In the number-one sector the two amplitudes at zero cost are uniquely \(w_b P_V^{(-1)^b} L\) with amplitudes substituted in \(L\). Different signs are distinguished by positive fields. The cancellation in the hopping row permits a zero branch even with nonzero input.

**A161. Four flips.** For each \(j=0,1,2,3\) start the private list at \(24+22j\). Write
\[
 a=b_5,\quad b=\begin{cases}a_0&j=0\\ b_{j-1}&j>0,\end{cases}
 \qquad c=a_{j+1},\quad z=b_{j+1},\quad x=b_j .
\]
Use the following queries in order. The capital letters on the left are new positions local to this list.
\[
\begin{array}{ll}
(A_0,A_1)=S(a;c_j),\\
(B_{00},B_{01})=S(b;A_0;1,5/4),&
(B_{10},B_{11})=S(b;A_1),\\
(C_{000},C_{001})=S(c;B_{00};5/4,5/4),&
(C_{100},C_{101})=S(c;B_{10};5/4,5/4),\\
(C_{110},C_{111})=S(c;B_{11};3/4,3/4),\\
(M_0,M_1)=S(z;4B_{01}/5+4C_{110}/3),&
(N_0,N_1)=S(z;4C_{111}/3).
\end{array}
\]
Take
\[
 L_Z=4(C_{000}-C_{101})/5-M_1-N_0,\quad
 L_X=4(C_{001}+C_{100})/5+M_0,\quad L_F=N_1 .
\]
For \(V=Z,X,F\) in that order put \((T_{V0},T_{V1})=S_V(x;L_V)\). Finish with the single row
\[
                   c_{j+1}=\sum_{V=Z,X,F}(T_{V0}-T_{V1}).                  \tag{7}
\]
Only at \(j=0\), add fields \((B_{00},x,Z,+1),(B_{01},x,Z,-1),(B_{10},x,Z,-1)\).

**A162. Digon.** For \(j=4\) start at 112, set \(x=b_4\), and use
\[
 (A_0,A_1)=S(a_5;c_4),\quad
 (B_{00},B_{01})=S(b_5;A_0),\quad (B_{10},B_{11})=S(b_5;A_1).
\]
Use the three target queries and (7) with \(L_Z=B_{00}, L_X=B_{01}+B_{10}, L_F=B_{11}\). Include fields \((A_0,b_3,Z,+1),(A_1,b_3,Z,-1)\) and the two terminal fields
\[
                         (c_5,b_4,Z,+1),\quad(c_5,b_5,V_D,+1).
\]
This ends the microscopic specification. Programmable exchange and conditional fields in a superconducting qubit array are a possible platform language. The wiring, broad set of calibrated matrix elements and small lower bound in units of the largest contact remain substantial costs. The Fibonacci axes have a structural origin. Lattice symmetry does not enforce the engineered row coefficients.

**Files.** In the flat file a term is \([\mathrm{op},x,y,k]\), with zero-based coefficient index \(k\). An array represents ascending rational powers of the positive root \(t^4+t^2-1=0\), omitting trailing zeros. N means \(n_x\) and ignores \(y=-1\). T and NN mean \(T_{xy}\) and \(n_x n_y\) locally. E0, E1 and E2 mean \(n_{i,x}n_{i+D_k,y}\) with the direction given by the suffix. NX and NZ mean \(n_x X_y,n_x Z_y\) on the specified shared wire. Include the listed constant and translate once. All scales except \(J\) are already included. The row file instead gives the matrices for (4), row lists of [position, amplitude] and fields as above, using (3)–(5) and its program scale. The decoder checks all 1,209 flat coefficients by expanding the independent forms and sews them on the minimum torus. The two-site count includes a given pair just once regardless of its Pauli components. Multiple uses of a shared edge are counted at its physical site.

## 4. Exact comparisons for the physical groups

Use units of \(J\) throughout the proof. All matrix inequalities here are on arbitrary inputs with arbitrary entangled spectators. Congruences and ranks can be reproduced with [r9_check.py](scripts/r9_check.py) and [r9_gap.py](scripts/r9_gap.py). They involve blocks of order at most 48, independent of volume.

### Program

At each gate let \(u,v\) now denote its entrance and exit, \(y\) the column of all its private intermediate positions. Write \(B_j\psi_u\) for the column recovered using (6) on successive rows with all extra tests omitted, \(U_j\psi_u\) for (7). These maps require no matrix inversions. At fixed controls for a flip the resulting reflection on the target is

| \(ab\) | rule |
|---|---|
|00|\(Z,X\) for \(c=0,1\)|
|01|\(X,-Z\) for \(z=0,1\)|
|10|\(X,-Z\) for \(c=0,1\)|
|11|\(X,-Z,-Z,F\) in binary order of \(cz\)|

For the digon it is \(Z,X,X,F\) in binary order of \((a_5,b_5)\). All are unitary even on forbidden sectors. Also
\[
 B_j^\dagger B_j=h_j I,\qquad
 h_j=73/16\ \ (j<4),\quad h_4=3 .
\]
Indeed the first four gates have one unit of squared norm at the first query and one at the target queries. Between them the weights are either \((1,5/4)\), \((5/4,1)\) or \((1,3/4,1)\), with equal sums of squares. The last gate has three unit stages.

Write \(G_j\) for the gate energy including factor 8 and the extra tests except the two terminal fields. Put \(D_0^{\rm bad}\) equal to the weight-one indicator on \((b_5,a_0,b_0)\), \(D_4^{\rm bad}=[a_5\ne b_3]\) in the digon input coordinates, and all others zero. Then
\[
 G_j\ \ge\ \frac1{32}\|y-B_j\psi_u\|^2+
 k_j\|\psi_v-U_j\psi_u\|^2+
 \tfrac12\|D_j^{\rm bad}\psi_u\|^2,
 \quad k_{0,1,2,3}=1/8,\quad k_4=1/4 .                                \tag{8}
\]
Here the left side denotes its quadratic form. A second comparison is
\[
                  \|y\|^2\le 6\|\psi_u\|^2+16 G_j .                      \tag{9}
\]
Both comparisons are finite exact certificates. To reproduce them for each of the four flip gate lists take the 16 binary settings of \((a,b,c,z)\). For the last take the eight settings of \((a_5,b_5,b_3)\). Retain the two-dimensional target. In intermediate, exit, entrance order form the sum of scalar row outer products times identity plus the indicated one-qubit failure blocks. This is \(G_j/8\). For (8) subtract the three outer-product forms on the right divided by eight. For (9) instead add \((6\Pi_u-\Pi_y)/128\). In each upper triangle proceed in order, requiring a vanishing remaining row at any zero pivot. At positive pivot \(p\) subtract the remaining row outer product divided by \(p\). Reduce modulo \(t^4+t^2-1\), bracketing the positive root between 786151377 and 786151378 in units of \(10^{-9}\) and bisecting if needed. All pivots pass. In (8) the ranks for gate 0 are 46 four times and 47 twelve times. Each of gates 1 to 3 has rank 46 throughout. Gate 4 gives ranks 26 and 28 four times each. [Exact log](results/r9_check.log). On the ideal rows, the actual extra tests vanish on the indicated successes, including the branch of squared weight 25/16.

**A163. Incorrect numbers.** Sum (9) on annihilated columns using \(L\), writing \(G=\sum_j G_j\). The entrances are distinct. Thus
\[
                         N\le 7N_A+16G.
\]
In sector \(N=m\) we have \(\sum_x s_x^\dagger G s_x=(m-1)G\) since every row factors into annihilators with coefficients on data, commutes with each \(s_x\), and lowers number by one. Apply the inequality to \(s_x\Psi\), summing first over all \(x\) and then over \(x\in A\), using positivity to enlarge the energy sum. For \(m\ge2\) this gives
\[
 m\le 7N_A+16G,\qquad (m-1)N_A\le 7N_A(N_A-1)+16(m-1)G,
 \qquad m\le49N_A(N_A-1)+128G .
\]
Thus (3) with the program costs at least \(1/128\) for any wrong number, including zero. At one particle (3) vanishes. This proves positivity of this whole group everywhere.

### Exclusion comparison

Write \(A=17/26,B=7/26,h=1/2,r=9/14\), so \(A^2+B^2=2h^2\). The four matrices of (4) are positive of rank three with null columns
\[
 (1,A,B,r),\quad (1,A,B,rh/A),\quad(1,A,B,rh/B),\quad(1,h,h,0).
\]
Outside number one, the first occupied prefix site selects a positive matrix if there is any such site. Each further site can cost at most the sum of the negative parts of the corresponding diagonal difference even on unrestricted numbers. These three losses are \(5599/13923,1273726/3076983,660077/2533986\), less than two. The last term of (4) covers them. Formula (5) is \((m_i+m_j-1)(m_i+m_j-2)/2\), positive semidefinite on all integer occupations. At correct numbers it charges exactly simultaneous holds.

For number one rotate the intermediate coordinates \((p,q)\) by
\[
 O=\tfrac1{13}\begin{pmatrix}12&-5\\5&12\end{pmatrix}
\]
if the partner holds this bond, mapping canonical to physical coordinates. It sends \((A,B)^t\) to \((h,h)^t\). All such rotations commute since their targets are disjoint and both intermediate positions agree at every hold threshold. In canonical coordinates, on each bond the **sum** of its two directed (4) terms bounds below the sum in both directions of
\[
 \tfrac19(\|\psi_p-A\psi_u\|^2+\|\psi_q-B\psi_u\|^2)
  +\tfrac1{12}[\mathrm{partner\ free}]\|\psi_v-r\psi_u\|^2 .             \tag{10}
\]
Other bonds' rotations commute with the combined operator since traversing the list changes only this threshold. Here and below “free” only refers to the specified bond.

For a finite proof let \(C_0=C_1=C_2,C_3\) be the matrices of (10) for the four partner classes. When the partner is off its list check \(M_0-C_0\) and \(\widehat O^t M_3\widehat O-C_3\), with \(\widehat O=1\oplus O\oplus1\). For both lists let
\[
 J(M)_{ab,cd}=\delta_{bd}(M_b)_{ac}+\delta_{ac}(M_a)_{bd}
\]
and \(U\) apply \(\widehat O\) on either index if the other is 3. Check \(U^t J(M) U-J(C)\). [All rational pivots](results/r9_gap.log) are nonnegative with zero residual rows at zero pivots, with 3, 3 and 15 positive pivots respectively. This handles a partner halfway through entry. In the equality profile each list has weights \((1,A,B,r)\) with the double exit removed from the product of two lists. Rotating the intermediate pair facing a holder gives \((h,h)\). Conditioning on a partner at its first or second intermediate therefore changes the moving exit ratio to \(rh/A\) or \(rh/B\) exactly. A blocker of an earlier step removes the whole list. Thus the legal canonical profile saturates the original directed terms separately.

Keep (5). In the lower operator the subspace without collisions reduces the dynamics since an edge creating a collision is absent. A collision costs at least one on the complement. This step uses the lower operator on the full number-one Hilbert space before making the restriction.

## 5. From local tests to the entire ground space

Denote the six vertex successes by \(Q_{ij}\), their product by \(Q_i\). They forbid sum one at their respective corners. In starting data coordinates let \(R_i\) be the pullback of the final equality and the two terminal successes. Equality commutes with the last move. The following relations are needed on all words,
\[
 R_i\le Q_{i5},\qquad R_i Q_i=Q_i R_i=P_i=Q_i(I+dX_i)Q_i/D ,
 \quad (X_i)_{b'b}=\prod_{j=0}^5
 [F^{1\,b_{j-1}\,a_j}_{b'_j}]_{b'_{j-1},b_j}.                           \tag{11}
\]
Here \(F^{abc}_z[e,f]\) is zero unless all four triples of the two fusion trees are allowed, is the matrix entry of \(F\) for four 1s and equals one in the remaining allowed cases. The directed loop uses the inverse recoupling in a real orthonormal convention.

On the admissible sector the four reflection tables give the associator. In particular each forced flip has amplitude +1, as does each forced unchanged entry on its allowed input. After four moves the digon has external labels \(b_3,a_5\). The two unnormalized allowed vectors at common label 0 and 1 in order \(2b_4+b_5\) are
\[
                       (1,0,0,d)^t,\quad (0,1,1,td)^t.
\]
The fifth reflection sends both to \(|0\rangle(1,d)^t\). Each satisfies the corner-5 test, which commutes with the first four moves. This gives the first relation. The recoupling and tadpole rule in §8 gives the second. An independent finite proof in [the decoder](scripts/r9_check.py) compares both orders directly with the loop contraction in (11) on all 64 exteriors and 4,096 columns. It finds 322 admissible columns and 1,836 nonzero entries. The **unguarded** test survives on 1,161 invalid columns, so equating it to the disk would fail. The script checks the square, adjoint, and all 512 shared strip contractions for neighboring loops. The \(P_i\) commute with one another and all vertex tests. Indeed only vertices touching changed edges matter and are guarded, a shared edge requires just the two-corner comparison, and any overlap of non-neighbors is purely diagonal on shared exteriors.

**Canonical coordinates.** First undo the exclusion rotations. In each separate program intermediate space rotate \(B_j\psi\) to \(\sqrt{h_j}\psi\) at one designated position. The Gram identity makes this an isometry extended to a unitary, chosen blockwise on exterior bits. This step is confined to the private intermediates and data. Undo the ordered product of endpoint unitaries leading to each main position, using its parent's product on each designated intermediate. All program positions hold every bond. Hence simultaneous nontrivial actions on collision-free words are either disjoint or share only diagonal exterior controls. The transformations extend to a bounded-depth circuit on the full tensor product by finite coloring, fixing the order off the good space and acting as identity for invalid local numbers. Each preserves the clock thresholds it uses. Denote the inverse transformation from canonical to physical by \(\mathcal U\).

**A165.** In these coordinates retain \(1/32\) of the last step as its kinetic coefficient and spend the other \(7/32\) on the terminal tests. If \(T\) is their joint failure in the starting frame, complete the square on the projected exit component,
\[
 \tfrac7{32}\|\psi_5-\psi_4\|^2+8\|T\psi_5\|^2
       \ge (32/7+1/8)^{-1}\|T\psi_4\|^2 .
\]
The equality failure already costs \(1/2\) at \(c_4\), and commutes with \(T\). Thus one can keep the smaller rate \(56/263\) on \(1-R_i\) there. By (11) this failure dominates the orthogonal sum below. Retain only
\[
 F_{i0}=1-Q_{i0}\ \text{at }c_0\ \text{with rate }1/2,\qquad
 F_{i1}=Q_i-P_i+Q_{i0}(1-Q_{i5})\ \text{at }c_4\ \text{with rate }56/263 . \tag{12}
\]
All these are commuting projections on the data. Their common zero is precisely the net vacuum. Corner 0 and corner 5 each represent a different vertex sublattice exactly once over translations. Hence all vertex constraints follow, then all guarded fluxes. This argument uses no commutativity between unguarded tests on adjacent faces.

**The remaining scalar clock tree.** An edge of ratio \(w\) and rate \(k\) has form \(k\|\psi_{\rm child}-w\psi_{\rm parent}\|^2\). Use (10) for the first six steps, followed by the five successive main edges of ratio one, rates \(1/8,1/8,1/8,1/8,1/32\). Add one leaf of ratio \(\sqrt{h_j}\) and rate \(1/32\) to \(c_j\) for \(0\le j<5\). This gives 29 canonical positions. Other orthogonal intermediate directions in (8) decouple and cost at least \(1/32\). Write \(K\) for the constrained scalar tree sum. Use the weight \(w_x\) equal to the product of ratios from the root to position \(x\), with \(w_0=1\). Its unique scalar vacuum is
\[
 |\Omega\rangle=\mathcal Z^{-1/2}
  \sum_{\eta\ \mathrm{compatible}}\Big(\prod_i w_{\eta_i}\Big)|\eta\rangle.
\]
All configurations reach the all-root configuration by retreat. Each test is accessible with all other clocks at root. The entire physical kernel is therefore
\[
             \mathcal U\left(|\Omega\rangle\otimes\mathcal G_{\rm LW}\right). \tag{13}
\]
For the reverse inclusion in this equality use the rotated equality profiles after (10), and (6)–(7) with the actual extra successes, which all hold on the net vacuum by (11). This verifies simultaneous zeros in the original groups, including the terms discarded in the comparison.

## 6. Size-independent full gap and phase

Here are details of the gap argument, including its dependence on the masses. Put \(z_x=w_x^2\), \(Z_1=\sum z_x\). Let \(t_k\) be the sum on the suffix starting with the exit of exclusion \(k\), including all its descendants. For edge \(e\) directed away from the root set \(R_e=(k_e z_{\rm child})^{-1}\), and write \(R(x,y)\) for their sum on the unique path. Define
\[
 c=\sum_x z_x R(x,0),\quad \beta=\sum_k t_k/Z_1,
 \qquad G=c/(1-\beta),\quad
 d_v=\sum_x z_x(R(x,v)+1/(k_{\rm pin}z_v)).                               \tag{14}
\]
In (14) \(v\) is the position of a tested failure at the rate given in (12).

Use amplitudes \(\psi_\eta=\Omega_\eta f_\eta\). At fixed exterior, a cell can occupy an initial part of its tree, cut at the first blocked crossing and retaining the intermediates of that crossing. Each allowed edge has conditional conductance \(k_e z_{\rm child}\) divided by the allowed mass. The mean squared difference of \(f\) from its conditional mean is bounded by that from its root value. Cauchy–Schwarz along each root path gives the conditional variance bound \(c K_i\). Removing a suffix cannot increase the path sum constant.

For the continuous-time heat bath resampling each cell at rate one, a change in one neighbor can alter a conditional distribution by at most \(t_k/Z_1\) in total variation. Indeed one law is a restriction of the other to an earlier prefix. The lost fraction is maximal for the full suffix when there is no other truncation. Multiple discrepancies can be bounded by changing the inputs one by one, since the local conditional law makes sense with any list of blockers. The maximum column sum of influences is \(\beta\) by translation. Under common update times and maximal coupling the derivative of the expected disagreement count is at most \(-(1-\beta)\) times that count. Applying this contraction to the Lipschitz seminorm of any nonconstant eigenfunction gives heat-bath gap at least \(1-\beta\). Retreat gives connectedness. The Dirichlet form is the sum of conditional variances, hence the scalar clock has inverse gap at most \(G\), also for any subset at fixed compatible exterior. These arguments work componentwise for vector-valued functions.

In the simultaneous success sector of (12) use this gap above \(\Omega\). In any other sector choose just one failed test at a center \(i\). Fix the exterior of its neighbor ring, including \(i\), for the conditional projection \(\Pi\) onto the ring vacuum. Write \(B_R\) for a bound on the ring inverse gap, \(A_i\) for the event that every neighbor is free towards \(i\), and \(H_R\) for an upper bound on its inverse conditional probability. On \(A_i\) the center has all its positions. At fixed neighbors, telescope the function from each starting position to the failure at \(v\), then to zero, using the final resistance \((k_{\rm pin}z_v)^{-1}\). Equation (14) gives \(\|A_i\psi\|^2\le d_v E_i\) where \(E_i\) charges the center kinetics and that test only. For ring kinetic energy \(E_R\), \(\|(1-\Pi)\psi\|^2\le B_R E_R\). In a fixed block of event probability \(p\), \(\Pi A_i\Pi=p\Pi\) and \(\|\Pi A_i(1-\Pi)\|=\sqrt{p(1-p)}\) on a nonempty block with scalar vacuum. Thus
\[
 \|\Pi\psi\|\le\sqrt{H_R d_v E_i}+\sqrt{(H_R-1)B_R E_R},
 \qquad
 \|\psi\|^2\le H_R(d_v+B_R)(E_i+E_R).                                    \tag{15}
\]
The second estimate uses Cauchy–Schwarz and disjoint energy terms. Selecting one failed test in a simultaneous sector avoids a factor from summing over rings.

Here are the finite ring constants for (15). Weight disagreements at \(i+D_j\) by \(m_j=(5,9,5,3,3,6)_j\). The same coupling gives
\[
 \beta_R=\max_j\frac{m_{j+1}t_{j-1}+m_{j-1}t_{j+1}}{m_j Z_1},
 \qquad B_R=c/(1-\beta_R).
\]
Order neighbors by the direction \(k=j+3\bmod6\) toward the center. Write \(p_b=Z_1-t_b\), \(p_6=Z_1\), and \(l_k\in\{0,\ldots,6\}\) for the cutoff due to fixed sites. In a two-state transfer matrix the row records whether the preceding ring site holds toward this site, the column whether this one holds toward the next. Set \(a=k+1\bmod6,b=k-1\bmod6\). For rows 0 and 1 respectively use \(q=p_{l_k}\) and \(q=p_{\min(l_k,a)}\). The row is \((\min(q,p_b),\max(0,q-p_b))\). Trace the cyclic product. Dividing this trace by the trace with every \(l_k\) replaced by \(\min(l_k,k)\) gives the inverse probability. Fixed-center restrictions are among the allowed cutoffs. Taking the maximum over all \(7^6\) words is safe even when some cannot occur.

[Exact fractions](results/r9_gap.json) and [the 117,649-word calculation](scripts/r9_gap.py) give \(\beta<0.945,\ \beta_R<0.342,\ H_R<2.810\) and
\[
 (\lceil c\rceil,\lceil G\rceil,\lceil B_R\rceil,
   \lceil d_{c_0}\rceil,\lceil d_{c_4}\rceil)=(1414,25296,2148,12063,29871).
\]
Using the unrounded rational values, \(\lceil\max(G,H_R(\max_v d_v+B_R),128,32)\rceil=89\,962\). This includes all wrong numbers and all omitted directions. A collision already costs one.

**Phase path.** Conjugate back by a bounded-depth unitary path. Interpolate linearly to the sum of the independent data Hamiltonian \(\sum_i(1-P_i)\) and the scalar tree. On the full clock space put unit penalties for a wrong local number or a position off the tree, and for each double hold. Apply tree edges inside the canonical position spaces with crossings absent when the partner holds, declaring invalid partners nonholding. Bad sectors cost at least one. The endpoints have equal kernels and gaps bounded below on the same orthogonal complement. This proves the interpolation stays gapped. Multiply every scalar ratio by \(s\in[0,1]\) and reduce it to zero. Every descendant mass divided by a path-edge child mass acquires a nonnegative power of \(s\). At each threshold the suffix starts at least as deep as all preceding positions. Thus neither \(c\) nor \(\beta\) can increase. At zero each nonroot legal position pays its incoming rate. The ancillary vacuum is a product. The data sum can be replaced by the usual vertex plus guarded flux Hamiltonian by the same common-kernel comparison. These paths allow higher locality and prove phase equivalence. They do not prove stability to every microscopic calibration error.

The positive spherical Fibonacci input has \(\tau^2=1+\tau\), and the unitary associator of (11). Its nontrivial exchange entries in channels \(1,\tau\) are \(e^{-4\pi i/5},e^{3\pi i/5}\). The squared exchanges exclude a transparent \(\tau\). The string-net identification in §8 and modular factorization ([DMNO](refs/1009.2117.pdf), (11)) give \(Z(\mathrm{Fib})\simeq\mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}\), four torus states and global dimension \(D^2=5d^2\), hence L2. The frozen autoTQFT [scalar checks](results/r9_category.log) bind this gauge and its reversed double to the exact input data. This is the exact solution of the kernel and a uniform gap bound. Only the numbers are required as extensive microscopic integrals. A complete solution of the excited spectrum in the strict R0 sense remains open. There is no perturbative order or unproved perturbative remainder.

## 7. A166–A168. A qubit construction for any fixed unitary fusion category

**Theorem.** Fix orthonormal splitting bases of a unitary fusion category with the positive spherical structure. With exact data the following is a finite prescription for all pair coefficients, allowing complex exchange amplitudes. With abstract complex data the prescription is existential. Let
\[
 e=\max(1,\lceil\log_2 |\mathrm{Irr}|\rceil),\quad
 m=\lceil\log_2\max_{a,b,c}N_{ab}^c\rceil,\quad
 H=6e+4m,\quad L=1/\lceil\sqrt{2H}\rceil,
 \quad C(s,t)=(2+2t)2^s-2 .
\]
Here \(H\) is a query depth bound. On the torus of §2 there is a grouped positive, periodic one- and two-qubit Hamiltonian in the phase of \(Z(\mathcal C)\) with cell size
\[
 \begin{split}
 n={}&29+3e+2m+6C(3e+m,0)+12C(3e+m,m)\\
     &+8C(5e+2m,e+2m)+C(4e+2m,2e+2m),\qquad
 \Delta\ \ge\ J\,\frac{k\,r^{12}L^2}{1020},\qquad
 k=\frac{L^2}{2^{2e+2m+1}(1+6H)},\quad r=9/14 .                           \tag{16}
 \end{split}
\]
No claim of a practical size uniform over categories is intended. A smaller exact inverse bound is given below. The local dimension is two at every site, even with fusion multiplicities and nontrivial pivotal signs.

### Two trees for a unitary, one for a failure

Use (4)–(5) unchanged. Keep private positions 0 through 18 and extend with ten successive endpoints \(c_j=18+j\), \(1\le j\le10\). Put
\[
       \mu(1-N)+N_A(N_A-1),\qquad \mu=1/(120H^2),\quad A=\{0,\ldots,28\}.
\]
Group this with all the following local program terms. Use **unit energy multiplier** in (6), in the scalar rows and the fields below, with common overall \(J\) as before. Do not include the special Fibonacci program.

For an endpoint \(u\) and \(s\) specified data bits, of which the last \(t\) are mutable, grow an independent query tree as follows. Each tree has fresh private qubits. Start with \(L s_u\) as the input form. Query the bits in order by (6) in the \(Z\) basis with unit output weights, continuing from **each** output with that output alone. After \(s\) levels, for **each** computational word query the mutable bits again, one after another in the \(X\) basis. Continue only from the plus child, keeping the minus child in the Hamiltonian as a terminal position. Denote the annihilator at the selected last child by \(a_{zx}\), with \(z\) the control word and \(x\) the mutable word. For \(t=0\) take the last computational child. This uses exactly \(C(s,t)\) additional spins. Breadth-first order with 0 before 1 and most significant digit first suffices to give consecutive labels from 29 onward, taking the trees in the order of the table below and the earlier endpoint first.

**A166.** The ideal intermediate column \(Y\psi_u\) determined by the query equations satisfies
\[
 \begin{split}
  Y^\dagger Y&=h(s,t)I,\qquad h(s,t)=L^2(s+2(1-2^{-t})),\\
  (Y\psi_u)_{zx}&=L2^{-t/2}|z\rangle|+\rangle^{\otimes t}
                          (\langle z,x|\otimes I)\psi_u .
 \end{split}                                                             \tag{17}
\]
In the second line only the selected children appear, and unmentioned data are spectators. Each full computational level has squared norm \(L^2\). Both children at the \(j\)-th additional level have combined squared norm \(L^2 2^{1-j}\) after summing the computational words. Thus erasing the mutable word from the physical data on these selected branches costs a known factor but leaves its amplitudes in distinct positions. There is no postselection. The unselected outcomes contribute to the gap proof.

**A167.** For a unitary \(U=\bigoplus_z U_z\) preserving the controls, make identical trees at successive endpoints \(u,v\). Add one squared scalar row for each \(z,y\),
\[
                   a^{(v)}_{zy}-\sum_x U_z[y,x]a^{(u)}_{zx}=0.              \tag{18}
\]
For a failure projector \(D=\bigoplus_z D_z\) use just one tree at its test endpoint and rows \(\sum_x D_z[y,x] a_{zx}=0\). An arbitrary complex row with coefficients \(p_x\) means \(\sum |p_x|^2 n_x\) and, once per distinct pair, \(\bar p_x p_y s_x^\dagger s_y\) plus its adjoint. Thus even a non-real associator enters only as scalar exchange coefficients. These rows have ideal squared residual \(L^2 2^{-t}\|\psi_v-U\psi_u\|^2\) or \(L^2 2^{-t}\|D\psi_u\|^2\). Each squared equation individually belongs to a positive group irrespective of how many positions its scalar row contains.

### Exact local estimate

For a query let \(e_0,e_1\) be the errors from the two correct projections of its **actual** input. Write \(s'=e_0+e_1\) and \(w_0,w_1\) for the two wrong components charged by its fields. In each correct component subtract the other output's wrong component from the corresponding projection of \(s'\). Then \(\sum_b\|e_b\|^2\le 2\|s'\|^2+3\sum_b\|w_b\|^2\). Between levels correct propagation is a contraction even when stopping on all minus children. At depth \(j\) the total squared deviation from the ideal column is at most \(3j\) times all query energy by telescoping and Cauchy–Schwarz. For depth \(h_*=s+t\) the entire deviation therefore costs at least \(1/(3h_*^2)\) per squared norm. This bound includes both trees when present.

The row operator on selected children has norm at most \(\sqrt2\) for (18) and at most one for a failure. The triangle inequality on the last-level deviation and the actual row residual bounds the ideal squared residual by \((1+6h_*)\) times the whole group. Spend half on each estimate. Thus in place of (8) keep a leaf for each tree of ratio \(\sqrt{h(s,t)}\), rate \(1/(6h_*^2)\), and the tested failure or endpoint edge with unit ratio at rate
\[
                             k(s,t)=\frac{L^2}{2^{t+1}(1+6h_*)}.           \tag{19}
\]
The unused intermediate directions have the same floor as their leaf. The comparison is simultaneous on fully arbitrary amplitudes. Conversely equality at zero of all ideal constraints and the specified ideal intermediate columns gives zero in every physical query.

For wrong numbers the attached squared masses sum to at most \(7/2\) on any one endpoint, since at most seven trees touch it and \(h(s,t)\le L^2 H\le1/2\). Applying the deviation comparison on annihilators gives \(N\le9N_A+12H^2G\) with \(G\) the program energy. The same double application as (9) yields \(N\le81N_A(N_A-1)+120H^2G\) at \(N\ge2\). This proves the wrong-number floor \(\mu\).

## 8. The category input and the 27 trees

The categorical part uses the oriented disk construction of [D18–D24 §§1–2](../D/THEOREM_COMPILER.md), with its signed output cups. The qubit realization (17)–(19) takes the full matrices directly. We specify the conventions here to cover general complex and multiplicity data.

Use \(e\) bits on each edge for the stored simple, integer 0 the unit, and \(m\) bits for one multiplicity index at each vertex. No register is needed for \(m=0\). There are three edges and two vertices per translate. Fix arrows odd to even, as counted by the corner indices. Around a face, walk counterclockwise with \(b_j\) going from corner \(j\) to \(j+1\) and \(a_j\) pointing toward the vertex. Read the dual of the stored label on even \(b_j\) and odd \(a_j\). An unrecognized binary word fails every incident vertex check. For valid labels the test at \(j\) is \(0\le\mu_j<N^{b_j}_{b_{j-1}a_j}\). Use the register order in the table, then ordinary binary order inside each. Target registers always come last. In equalities between coordinates below use the declared dual readings on **original** labels. A merged label replacing an original one is stored as a direct unsigned integer. Thus a change of label convention on the target is just a permutation of rows or columns of (18). Exterior bits are always controls.

| Operations in order | Endpoint(s) | Controls | Mutable | \((s,t)\) |
|---|---|---|---|---|
| Six vertex failures \(1-Q_j\), \(j=0,\ldots,5\) | \(c_0\) | \(b_{j-1},a_j,b_j,\mu_j\) | none | \((3e+m,0)\) |
| Six chart unitaries, \(j=0,\ldots,5\) | \(c_j,c_{j+1}\) | \(b_{j-1},a_j,b_j\) | \(\mu_j\) | \((3e+m,m)\) |
| Four recouplings, \(j=0,\ldots,3\) | \(c_{6+j},c_{7+j}\) | \(b_5,a_0\) for the first two controls at \(j=0\), otherwise \(b_5,b_{j-1}\), then \(a_{j+1},b_{j+1}\) | \(b_j,\mu_j,\mu_{j+1}\) | \((5e+2m,e+2m)\) |
| Digon failure | \(c_{10}\) | \(b_3,a_5\) | \(b_4,b_5,\mu_4,\mu_5\) | \((4e+2m,2e+2m)\) |

The chart procedure matters even for a scalar associator. Work with strict units, isometric trivalent bases \(t_{ab}^{e,i}:e\to a\otimes b\) and source-row associators
\[
 \alpha_{abc}(t_{ab}^{e,i}\otimes1)t_{ec}^{z,j}
   =\sum_{f,p,q}F^{abc}_z[(e,i,j),(f,p,q)](1\otimes t_{bc}^{f,p})t_{af}^{z,q}.
\]
Take \(\bar R_l=\sqrt{d_l}t_{l l^*}^{0,0}\), \(R_l=\lambda_l\bar R_{l^*}\), \(\lambda_l=d_l F^{l l^* l}_l[0,0]\) using the unit channels. These are the standard positive-dimension duality solutions by the snake identities. At a vertex choose as physical basis the chart of the incident face with corner 0 or 1, using normalized invariant \((t_{la}^{b,i}\otimes1)\bar R_b/\sqrt{d_b}\) on \((l,a,b^*)\). To use corner \(j\) rotate this triple left \(\lfloor j/2\rfloor\) times. One step sends input digit \(i\) to digit \(p\) with coefficient
\[
                \lambda_l F^{l a b^*}_0[(b,i,0),(l^*,p,0)] .
\]
This moves the first leg to the end by one associator and a normalized cup. Three rotations restore the initial invariant. At every even outgoing side additionally multiply ket coordinates by \(\overline{\lambda_L}\) for the stored simple \(L\). In fact the walk uses \(R_L\) in place of \(\bar R_{L^*}\) on such an output, so the normalized basis acquired the conjugate inverse of the coordinate factor. Pairing the two signed ends now straightens each internal edge by its snake, also for a self-dual label with nontrivial sign. These transformations preserve the allowed vertex subspace. Extend by identity on the forbidden part.

At each of the four recouplings use the four controls as \((a,b,c,z)\), changing \((e,i,j)\) to \((f,p,q)\) by the transpose of the displayed source-row matrix. The digit \(p\) belongs to the retired vertex and \(q\) to the running one. The admissible input and output lists have the same size by associativity. Pair up the unused **physical** binary words on the two sides in increasing order and assign amplitude one there, with no cross terms. For invalid control labels both lists are empty. This completes a unitary on the full binary tensor product.

For the digon use \((b,c,e,h)=(b_3,a_5,b_4,b_5)\). Unless the two exterior controls are valid and \(b=c^*\), use identity failure. Otherwise use failure \(I-|v\rangle\langle v|\) with
\[
 v_{e,h,i,j}=\frac{d_h}{\mathcal D}\,
       \overline{F^{h b c}_h[(e,i,j),(0,0,0)]},
 \qquad \mathcal D^2=\sum_h d_h^2,                                       \tag{20}
\]
zero on forbidden words. This completes the specification without a choice of unitary synthesis or of basis for a nullspace.

**Disk justification.** In the valid subspace, insert a weighted loop \(\mathcal D^{-2}\sum_s d_s X_s\). Before chart conjugation its matrix is given in the walking bases by summing over the shared cuts \(\gamma_j\) the product over the six corners of
\[
 \overline{F^{s b_{j-1}a_j}_{B_j}
   [(B_{j-1},\gamma_{j-1},\mu'_j),(b_j,\mu_j,\gamma_j)]},\qquad
 0\le\gamma_j<N^{B_j}_{s b_j}.
\]
Here \(B\) denotes the output boundary. This resolves every cut into orthonormal splitting maps and uses the inverse associator. Across a recoupling the two paths of the pentagon carry the insertion to the new smaller face, with the old digit contracted by \(t_i^\dagger t_{i'}=\delta_{ii'}I\). The first four changes leave a digon. A fifth conceptual recoupling on \(e\) gives a tail \(f\) and loop \(h\). Filling the disk gives \(\mathrm{Hom}(1,f)\), hence zero unless \(f=0\), by the string-net disk quotient and loop removal ([Kirillov](refs/r8_1106.6033.pdf), Theorem 3.9 and Lemma 5.3). At zero tail the unit channels have digit zero and the loop matrix is \(d_h d_H/\mathcal D^2\), since \(\sum_s d_s N_{sh}^H=d_h d_H\). Undoing the fifth move gives exactly (20). Each fixed admissible past tree allows either no zero tail or the entire dimension line, so the final projector preserves the recoupled allowed subspace.

Consequently if \(R_i\) is the pulled-back digon success and \(Q_i\) the product of the six vertex tests, \(Q_iR_i=R_iQ_i=P_i\) is the guarded disk idempotent. The \(P_i\) commute by disjoint insertions before reduction and the same pentagon on overlaps. This extends by zero on padded and invalid inputs since all changed edges have both endpoints tested, no other vertices change, and exterior labels are preserved. The terminal failure therefore dominates \(Q_i-P_i\) and the entrance failures dominate \(1-Q_i\). These are the two commuting tests to use in (15). In particular one need not implement a physical check involving multiple fusion digits at a time.

The exact zero space has form (13), with endpoint products of (18) and one leaf rotation from (17) per tree. The phase path in §6 applies word for word to these scalar trees. For padding one can pin unused levels and, if desired, swap each valid alphabet into a product auxiliary register by a local unitary and pin the original sites. The common-kernel comparison gives the ordinary net. The identification of its bulk category uses the unitary spherical string-net/Turaev–Viro theorem [Kirillov §§4–7](refs/r8_1106.6033.pdf), [Balsam Theorem 2.2](refs/r9_1012.0560.pdf) and the half-braiding description in [Kitaev–Kong §§3,5](refs/1104.5047.pdf). All claims here assume full unitary associator data with the positive spherical structure. Fusion rules or modular data alone would not determine the coefficients.

### Uniform constants

Use the first six steps of (10). The ten program edges have ratio one and rates (19). The 27 leaves have the masses and rates just described. All 56 canonical positions are retained in (14). The full suffix beginning at 18 has mass at most \((11+27/2)r^{12}\), less than \((109/4)r^{12}\) in A164. Shrinking this final suffix can only decrease each \(t_k/Z_1\). It also decreases the ring trace ratio for each fixed cutoff word. The numerator is a nonnegative polynomial in the final mass and the event in the denominator forbids holding towards the center at all six sites, so excludes the entire final suffix. Thus \(\beta<0.945,\beta_R<0.342,H_R<2.81\) are valid for the whole family.

For (16) the minimum mass is at least \(r^{12}L^2\), the total mass below three, the maximum depth 17 and every rate at least \(k\), including the pins and orthogonal directions. Thus with \(W=k r^{12}L^2\), \(c\le51/W\), \(G\le1020/W\), \(B_R\le102/W\), and \(d_v\le105/W\). Equation (15) and the wrong-number floor suffice. For a stronger bound evaluate (14) with the actual trees and take the ceiling of the maximum of \(120H^2,G,2.81(\max d_v+c/0.658)\). [Exact arithmetic](scripts/r9_general.py) uses rational constants. No spectrum is computed.

## 9. A169. Specialization to the supplied Haagerup data

Use [h3.json](../B/results/r2/h3.json) in its given order. The bit masks stand for products of \(\sqrt{13}\), \(v=1/\sqrt d\), \(\sqrt{6(1+\sqrt{13})}\), where \(d=(3+\sqrt{13})/2\). The six digits label \(1,g,g^2,\rho,g\rho,g^2\rho\). Use dimensions \((1,1,1,d,d,d)\), duals \((0,2,1,3,4,5)\) and \(e=3,m=0\) in §§7–8. Input \(F\) keys are \(abczef\). This is the real H3 presentation of [Huang–Lin](refs/r9_2007.00670.pdf), Eq. (4.2), §5.2.2, in the ordering used in [D14](../D/MODEL.md). All rotation and signed-cup factors are one. Retain the six identity chart steps for the quoted template counts.

An independent [exact input check](scripts/r9_h3.py) reduces products in \(v^4+3v^2=1\) and one quadratic extension. It reads the full supplied table and checks fusion dimensions, all 1,431 allowed entries and row orthogonality equations, 46,494 pentagon comparisons, duality, the normalized rotations, all padded complements for legal controls and all 36 digon norms and supports. The 1,296 control quadruples have 702 empty, 513 one-channel, 54 three-channel and 27 four-channel lists. See [output](results/r9_h3.log). The category identification uses the stated H3 associator, not just its ring.

The unoptimized template has **2,172,912 qubits per translate**, \(L=1/6\), gap at least **\(J/1\,160\,376\,969\)** by [the stronger formula](results/r9_general.json). Its bulk is \(Z(\mathcal H_3)\), L4, of dimension \((3+3d^2)^2\), with twelve torus states by the rank of the known center ([Mäurer–Thiel–Vercleyen §3.3](refs/r9_2601.20012.pdf)). This is a formula-level specialization. We did not materialize millions of qubits or recompute the center's full braided tables. The main value of the general theorem is its dimension and uniform gap guarantee. This H3 count is far from a small physical cell.

## 10. A170–A172. A spin-one obstruction at larger pair ranks

Here is a second answer to the termwise question. It includes the spin-one AKLT pair kernel of dimension **four**, and permits additional pair kernels of dimension up to **eight**. It uses no entropy, single-site density or gap hypothesis.

**Theorem.** Consider a fixed finite-range periodic array of spin-one sites in two dimensions. On each interacting pair suppose that the allowed space is a proper sum of the spin-0, spin-1 and spin-2 irreducible spaces, in possibly **bond-dependent spin frames**. Allow any positive term with that kernel, combine terms on a pair when needed, and ignore zero terms. One-site terms may be arbitrary positive operators. Assume that every site is incident to a specified bond excluding the spin-2 quintet. Then, if the terms have common zeros on all sufficiently large square tori, the interaction graph on the infinite periodic lift has only components with at most linear growth. On an \(L\times L\) torus, for some fixed \(c>0\), the kernel rank for large \(L\) is either one or at least \(2^{cL}\). In particular it cannot have a fixed topological torus rank greater than one, even without demanding exact local indistinguishability.

For ordinary globally \(SU(2)\)-invariant positive terms and a site-transitive Hamiltonian the covering assumption can be dropped. If one pair forbids spin two, its translates under the transitive symmetry cover all sites, assuming the symmetry preserves the spin channels. If no such pair exists, the all-aligned highest-weight product and its entire global spin multiplet are zeros. Nonzero invariant one-site terms would already contradict a common zero. The ferromagnetic alternative supplies at least \(2|V|+1\) states and opposite one-site polarizations. This alternative assumes common spin frames. Generic partly covered graphs and general qutrit constraints remain open.

### Proof and reproducible finite certificates

It suffices to retain one prohibited channel on each additional link. All the finite subgraphs used in the inconsistency tests are trees. Even if the edge frames have nonzero holonomy on the lattice, choose a spin rotation at each successive child which, together with the already chosen rotation at its parent, makes this edge standard. This is possible by simultaneous rotational invariance of each spin channel. Further local terms may be discarded when proving an intersection zero.

Let \(G_2\) contain the chosen quintet exclusions, or all such exclusions. It has degree at most two. In the two-spinor description of a spin one, a wavefunction is a homogeneous degree-two polynomial at each site. No maximal coupled spin at \(i,j\) says the polynomial vanishes when the two spinors coincide, by evaluation on all parallel coherent vectors. By homogeneity it vanishes when they are proportional and is divisible by the determinant \([ij]\). Three distinct such factors at a star exceed the available degree. This is the usual valence-bond divisibility argument. The [second checker](results/r9_cartesian.log) also verifies this star directly. Open paths on two and three sites with the adjacent quintets forbidden each have dimension four by factoring the determinants and leaving one free spinor index at each end.

**Extra interactions.** Partition each component of \(G_2\) into consecutive paths of two or three sites, dropping the closing edge of a cycle if necessary. This is possible since every integer at least two is a sum of twos and threes. Use pairs on a doubly infinite path and one initial triple when needed on a finite odd path. Call these blocks. Form the simple graph of blocks with an edge for any interaction between them, including unused edges of \(G_2\). If a central block has three distinct neighboring blocks, retain one link to each. In each neighbor keep just the contacted site and one adjacent site in its block, with their quintet prohibition. At the center keep the two- or three-site path and its internal prohibitions. These eight or nine sites need only the following rank calculation.

In Cartesian vector coordinates use the following spanning tensors of the two central possibilities, also using the first for each outer pair. The index 0 is the scalar, \(p=1,2,3\) a vector index,
\[
 \begin{array}{ll}
 A^0_{ij}=\delta_{ij}, & A^p_{ij}=\epsilon_{pij},\\
 B^0_{ijk}=\epsilon_{ijk}, &
 B^p_{ijk}=\delta_{ij}\delta_{kp}-\delta_{ik}\delta_{jp}
                               +\delta_{jk}\delta_{ip}.
 \end{array}
\]
They annihilate all adjacent symmetric traceless rows, are independent and have the required dimension. There are now \(4^4=256\) coefficient columns. For a link take rows given by contraction at the two specified physical indices with the following tensors, leaving all uncontracted physical indices free in the two incident blocks and using identity on the other two coefficient indices.

| Forbidden spin | Rows in matrix-unit notation |
|---|---|
|0|\(I\)|
|1|\(E_{ab}-E_{ba}\), \(a<b\)|
|2|\(E_{ab}+E_{ba}\), \(a<b\), and \(E_{11}-E_{33},E_{22}-E_{33}\)|

Stack the three link row sets. Every such matrix has column rank **256**. Here are two ways of reproducing this finite step.

* [Rational row reduction](scripts/r9_dimer.py) first reduces one link on the 16 coefficient columns of the incident blocks. For two pairs the remaining dimensions for forbidden spins 0,1,2 are respectively 7,1,4. On a central pair it suffices to attach all links to one site or two there and one at the other. Permuting leaves at a common site leaves 10 and 18 spin choices. On a triple, if all contacts fit into one of its adjacent pairs use the preceding test. Otherwise the attachment patterns up to reversal and permutations are \((0,0,2),(0,1,2)\) with 18 independent choices each. [All 64 tests](results/r9_dimer.log) give nullity zero.
* [Independent verification](scripts/r9_cartesian.py) uses the four entries of products of ordinary Pauli matrices on each block. The anticommutator removes the symmetric traceless part on each internal bond. Instead of the preceding rows use all entries of six times the three spin projectors, reducing modulo 101 with \(i\mapsto10\). This is a homomorphism on Gaussian integers since \(10^2=-1\pmod{101}\). The script checks full ranks on **every ordered assignment**, \(2^3 3^3=216\) for a pair and \(3^3 3^3=729\) for a triple. A nonzero determinant minor modulo 101 certifies a nonzero minor over the complex numbers. No conclusion about a vanishing minor is lifted. The [log](results/r9_cartesian.log) also checks the virtual basis sizes.

Thus an extra third neighbor is impossible even if every extra link excludes only a singlet. These are constraints on at most nine sites of a putative global state, so entanglement with the rest cannot help. The simple graph of blocks has degree at most two. Any graph ball of radius \(R\) in the original interaction graph therefore has at most \(3(2R+1)\) sites. For the infinite periodic lift it suffices that any fixed finite obstruction would embed in all sufficiently large tori. This gives the degree bound on \(G_2\) and the block conclusion there, without needing a periodic block partition.

**From growth to degeneracy.** Pick any component of the infinite graph. Its stabilizer under translations of primitive cells is a subgroup \(S\le\mathbb Z^2\) of rank at most one. Two independent stabilizing translations would give two finite paths realizing them at a site and hence quadratically many translates in a linearly growing radius. There are only finitely many component orbits, since each contains a representative meeting a fixed cell. On the finite torus each connected component is the image of one lifted component by path lifting. Two images coincide precisely when the components are related by a period translation. For each orbit the multiplicity of isomorphic translated components is \([\mathbb Z^2:S+L\mathbb Z^2]\), at least \(L\) because a cyclic subgroup modulo \(L\) has at most \(L\) elements. The common zero space factors across components. If one factor has dimension at least two all its translates do too. This proves the stated dichotomy with \(c=1\) when \(L\) counts primitive cells. \(\square\)

This proof permits bond-specific rotations in the covered case. It does not justify rotating all bonds on a frustrated cycle into a common frame. It also does not exclude a sphere with a unique zero, a low-energy band with finite-volume splittings, or models with noninvariant kernels beyond the allowed changes of frame.

## 11. A173–A176. Rank windows without spin symmetry

Use **forbidden** ranks in this section. All statements concern common zeros of positive terms. A generic result here means outside a proper algebraic subset in the coordinates of the full-rank rows specifying the forbidden equations, one list per bond type. It does not exclude a fine-tuned parent. For a fixed finite patch a trivial intersection is certified by a nonzero maximal column minor of the stacked local rows tensored with spectator identities. The minor is polynomial even if translated rows repeat. A witness therefore suffices for a generic exclusion. Positive terms can be taken as row Gram matrices. This is the geometrization argument of [Laumann et al.](refs/r8_0903.1904.pdf).

**A173.** Suppose a fixed periodic qutrit graph has a component stabilized by two independent translations and its edges of forbidden rank at least five cover every vertex. Then generic equations of the given ranks, even with translation ties, have no common zero on all sufficiently large tori. In fact specialize the first five equations on high-rank edges to the spin-two prohibition, and put a spin-zero prohibition on each other edge. Complete the row lists arbitrarily to the requested ranks. By §10 either a three-edge star of quintet exclusions occurs or the block graph has a vertex of degree at least three, since linear growth is impossible in the component in question. The contradiction uses at most nine sites, so one fixed polynomial minor works for every large torus. This conclusion is also valid with extra positive fields. A rank-four matching would require a different argument. [A174](results/r9_generic.log) tests a specific five-dimensional allowed dimer space and scalar couplings. Neither its star nor its [five-pair path](results/r9_path.log) gave a full-rank certificate modulo 101. Such a failed certificate has no implication of satisfiability over the complex numbers.

### Nearest-neighbor honeycomb

Take one qutrit on each sublattice per cell, no fields, positive terms of ranks \(r_1,r_2,r_3\ge1\) on the three matchings, and one list of rows per direction under translation. Use the three types
\[
 L_{x,y}R_{x,y},\quad L_{x,y}R_{x,y+1},\quad L_{x,y}R_{x+1,y}.
\]
The direction names can be permuted by a change of coordinates. The results are local or valid on all sufficiently large tori.

* If \(r_1+r_2+r_3\le4\), **every** such model has a product zero. For the stated translation pattern one can already seek one vector on each sublattice. Each forbidden row cuts a divisor of class \(h_L+h_R\) on \(\mathbb{CP}^2\times\mathbb{CP}^2\). Their product is nonzero through degree four since \(h_L^2h_R^2\ne0\). Thus the equations have a common zero, equivalently by the projective dimension theorem applied to the Segre embedding. Even without tied translations, assign the at most four row types to the left or right ends with at most two of them per side. In the expansion of \(\prod_{ij}(h_i+h_j)^{r_{ij}}\) this gives a surviving monomial since each color is a matching, with no negative coefficients. The nonzero class of the direct sum of line bundles forces a zero of its section. One-site indistinguishability of a kernel containing a product state forces rank one.
* If the sum is at least six, **generic** such equations have no common zero. There are only three minimal sorted triples, \((4,1,1),(3,2,1),(2,2,2)\). Here is a single exact choice for all three. Take the six integers
\[
                            345,498,244,460,249,84 .
\]
Split the list consecutively according to the triple, assigning groups in the displayed edge order. For each integer \(w\), take row \(\sum_{a,b=0}^2 [(w\mathbin{\mathrm{div}}2^{3a+b})\bmod 2]\langle a,b|\). Each group has its specified rank already modulo two. Additional rows can always be appended to extend these ranks.

On rectangles of cells with open edges the following are the exact modular dimensions. Each column contains two cells. 

| Triple | One column | Two columns | Three columns if needed |
|---|---:|---:|---:|
|4,1,1|16|0| |
|3,2,1|18|0| |
|2,2,2|31|66|0|

The [first computation](scripts/r9_hex.py) uses [binary tensor contractions](scripts/r9_ladder.py), projecting on the within-cell row kernels before adjoining cells. The [independent computation](scripts/r9_hex_check.py) starts with all \(3^4=81\) physical columns, imposes the two within-cell links and the vertical link, and contracts both horizontal links against two copies of the resulting basis. The two-column ranks are 256 of 256, 324 of 324 and 895 of 961. In the last case expand the right two columns in the 66-dimensional kernel, keep the first column free in dimension 31, and impose the left pair of columns' equations at every spectator index. [All 2,046 remaining columns are independent](results/r9_hex_check.log). Each terminal full column rank of the restricted equations means the original integer system has trivial kernel modulo two, hence an odd maximal minor. This lifts the **zero** result to complex coefficients without assuming any positive modular nullity lifts. The patch has eight or twelve sites. Every larger torus containing it has no common zero at this specialization, and the polynomial minor proves the generic claim. The same upper exclusion works in larger unit cells retaining these lower bounds by direction and with additional terms.

At sum five the sorted triples \((3,1,1),(2,2,1)\) are unresolved here. At higher sum the exceptional algebraic loci are also unresolved. For example one may deliberately choose all rows to kill a particular product word. No interpretation of a generic rank test as a no-go for a symmetry-protected exceptional set is valid.

## 12. A177. Physical upper bound for A164

In addition to the lower estimate of §6, for \(n=L_xL_y\) the eigenvalues in increasing order from index 1 satisfy
\[
       J/89\,962\le\Delta=\lambda_5\le\lambda_{4+n}\le J/9\,269 .            \tag{21}
\]
These are analytic quadratic-form bounds. No diagonalization or fit is involved.

**Data.** In the vertex-admissible sector impose all flux successes except the one at \(i\). The remaining data space has dimension five by the same one-puncture argument as [A149 §14](FLAGSHIP_DIM.md). Filling all other dual vertices leaves the net quotient on the once-punctured torus by [Kirillov](refs/r8_1106.6033.pdf), Theorem 3.9 and Lemma 5.3. In the one-vertex triangulation given by the diagonal of a rectangle both triangles see the same triple. The five allowed triples give a basis. Choose a unit vector \(\zeta_i\) in the orthogonal complement of the four torus vacua in this space. It fails only \(P_i\). The \(\zeta_i\) at different sites are mutually orthogonal by commuting projections.

**Clock.** Start with \(\mathcal U(\Omega\otimes\zeta_i)\) from (13). Multiply physical amplitudes at cell \(i\) alone by the following real function of its clock position. Write \(q=r^2=81/196,\ \alpha=35/234\), and
\[
 b_j=\begin{cases}
 (1+q[j\ge4])/(\alpha q^j)&1\le j\le6,\\
 (1+q)/(8q^6)&7\le j\le22 ,
 \end{cases}
 \qquad f_j=\frac{\sum_{l>j}b_l}{\sum_{l=1}^{22}b_l}.
\]
Use \(f_0=1\) at root, \(f_j\) at the exit of the \(j\)-th exclusion counting from one, and the entrance multiplier on its two intermediates. In flip \(g=0,1,2,3\), use the four successive multipliers after \(f_{6+4g}\) on the following four groups in order.

| Group | Positions | Squared mass relative to the entrance before rescaling |
|---|---|---:|
| 1 | Both \(A\) | 1 |
| 2 | All \(B,C,M,N\) | 41/16 |
| 3 | All target queries | 1 |
| 4 | Exit \(c_{g+1}\) | 1 |

Since \(f_{22}=0\), the entire digon starting at \(c_4\) is zero. This avoids charging its equality test on the failed flux. Each of the first three groups has the indicated **scalar** Gram matrix, by the weight calculation in §4. Let \(\Psi_i\) denote this rescaled state.

Each exclusion rotation mixes only positions with equal multipliers. At a fixed choice of exclusion positions, endpoints and private lists, the active data maps have disjoint targets and at most common exterior controls. Summing the private positions of any one of the three groups against the same unscaled group gives a scalar times identity even with these controls. Equivalently resolve the clock words after undoing the exclusion rotations into these groups, and sum the physical inner products in each group before summing over the compatible words. This reduces the data inner product to a scalar times the original one, also for profiles at distinct sites. Thus the \(\Psi_i\) are orthogonal to the ground space and each other. Root words ensure nonzero norm.

**Costs.** All groups away from the moving site \(i\) annihilate the trial. The only dependence of such a group on its neighbor's clock is diagonal, so the profile commutes through it. Before multiplication, the data tests at any other moving site pass on \(\zeta_i\), as in §5. The diagonal number and simultaneous-hold penalties remain zero everywhere. At \(i\) all additional fields on the first four gates vanish, including the first vertex test. For each of the four successive multiplier changes inside a flip, the scalar row cost is exactly eight times the difference squared times the unscaled entrance mass. This follows for \(A\) directly, for the \(B\) rows by the unit total \(A\) mass, for the target rows by the orthogonal control selection of \(L_Z,L_X,L_F\), and for the exit by unitarity. Rows internal to group 2 still vanish. This verifies the costs on the physical rows, independently of the lower comparison (8).

For each directed exclusion at \(i\) the first three components are multiplied together, the last separately. Since the original column is null, the cost on each slice is the exit mass times the squared multiplier difference times the diagonal entry at the exit. For partner class 0 this entry is \(\alpha\). At the exit the partner's intermediate pair has been rotated to equal weights. Both have identical hold statuses and data, so the mean of their entries is \((595+245)/(2\cdot3042)\le\alpha\). For a blocked crossing there is no exit. This averaging preserves the total weight of every class specified by hold thresholds. Other local rotations preserve these masses as well.

For fixed exterior statuses allow \(k\) thresholds before the first blocker, \(0\le k\le6\). Strip off the common exterior weight and put \(\delta_j=f_j-f_{j-1}\). An upper bound for the energy in units of \(J\) and the squared norm are respectively
\[
\begin{split}
 C_k &= \alpha\sum_{j=1}^k q^j\delta_j^2+[k=6]8q^6\sum_{j=7}^{22}\delta_j^2,\\
 W_k &= \tfrac32\sum_{j=0}^{\min(k,5)}q^j f_j^2+
 [k=6]q^6\sum_{g=0}^3\sum_{a=0}^3 (1,1,41/16,1)_a f_{6+4g+a}^2 .
\end{split}
\]
The blocked threshold keeps both intermediates. A neighboring clock forces positive weight on shorter prefixes. Temporarily omit the center. Fix the entire exterior except the neighbor along \(D_3\). That neighbor's first crossing is inward along \(D_0\), hence unblocked in this exterior. Its mass before that crossing is \(3/2\) and its allowed mass thereafter is at least \(3q/2\), since even a blocked second crossing has both intermediates. If the available center prefix with this neighbor free is \(k>3\), a holding neighbor reduces it to 3. The ratio of exterior weights of holding to free is at least \(q\). For \(k\le3\) the prefix is unchanged. Thus the total quotient in units of \(J\) is bounded by
\[
 \max\left(\max_{k\le3}C_k/W_k,\ \max_{k>3}(C_k+qC_3)/(W_k+qW_3)\right)<1/9269 .
\]
This uses only that a ratio of positive affine sums lies between the ratios at the two endpoints of the weight interval. [The exact calculation](scripts/r9_upper.py) checks the group masses, directed energies and [all seven fractions](results/r9_upper.json). No positive group has nonzero energy on two different trials. Thus all mixed energy entries vanish and min–max gives (21). This count need not correspond to distinct energies.

## 13. A178–A179. An extensive set of spurious zeros for termwise parents

**Theorem.** Let \(n=L_xL_y\). Suppose even one nonzero vector (13) of A164, or one nonzero vector (14) of [A144 or A146](FLAGSHIP_DIM.md), is a common zero of positive one- and two-site terms. On sufficiently large tori the number of mutually orthogonal product vectors in the kernel of those terms is at least
\[
                                104^n .                                     \tag{22}
\]
This statement concerns the same physical site partition. Arbitrary on-site isometries, in particular embedding each qubit in a qutrit, preserve the conclusion on their images. Terms may couple any two sites, need not conserve clock number, and may have off-diagonal matrix elements out of the image. The general A168 encoding forces at least \(13^n\) zeros per independent input vacuum, with no assumption on its data marginals. This strengthens [A152](FLAGSHIP_DIM.md). The clock positions used below can be chosen independently even **within** the number-one sector by omitting the vacancy.

**A178. Isolate individual positions.** For one physical clock write the given vector as
\[
               \Psi=\sum_p |1_p\rangle v_p ,
\]
where \(v_p\) is the full exterior slice and \(1_p\) has one occupied bit. The first 18 positions are \(p=3k+b\), \(0\le k<6,\ 0\le b<3\). They hold exactly the directions less than \(k\). The slice of \(v_p\) at all exterior clocks at root equals a common nonzero normalization times \(r^k w_b\chi\), with \(w=(1,A,B)\) and bare datum \(\chi\). Here \(r=4/7\) in A144 and A146, \(9/14\) in A164 and A168. Next put just the neighbor along \(D_k\) at position 18. The same slice now gives \(r^{k+6}w'_b\chi\), with \(w'=(1,h,h)\), because the neighbor holds inward. Its data operation at 18 is identity. At every position \(q\ge3k+3\) of the original clock this second slice is zero by collision. This last assertion survives all rotations, which preserve the hold thresholds.

Consequently for \(p<18\) and any other position \(q\), the vector \(v_p\) lies outside the span of \(v_q\). In a common triple the two slice rows have nonzero minor because the three ratios \(w'_b/w_b\) are distinct. For different early triples use the blocker of the earlier one, and the nonzero unblocked slice of the later one. Against any program position the early position alone survives its blocker. This reasoning works even for a program slice that vanishes identically.

Let a pair term test bits \(p,q\) of this same clock. Project all its other bits onto vacancies. The term must kill \(|10\rangle v_p+|01\rangle v_q\). Applying an exterior functional that kills \(v_q\) but preserves \(v_p\) forces the term to kill \(|10\rangle\) separately whenever \(p<18\). A third occupied position among \(0,1,2\) witnesses \(|00\rangle\). Thus the term accepts the pair restriction of a vacancy or any one of these 18 individual positions. The same conclusion for a single bit follows by resolving its other clock bits.

**Combining the choices.** Form any compatible word with each cell vacant or in one of positions \(0,\ldots,17\). A vacancy holds nothing. Tensor this word with the bare vector \(\chi\). Every term kills the result, by the preceding argument and the following remaining cases.

* For two bits of different clocks, realize the desired binary pair in the original vector. For a required 1 use its chosen position. For each required 0 occupy a different bit among the first three positions, which never hold. Put all other cells at root. This compatible word has a nonzero amplitude since both \(w,w'\) are strictly positive and no program has begun. Conditioning on the other bits fixes the tested pair by the original number-one rule. Thus its individual binary word is annihilated.
* For one clock bit and one data site, make the same choice with every other clock at root. Conditioning on all spectator clock bits leaves exactly the required bit tensored with a nonzero multiple of \(\chi\). For a term missing the clocks use the all-root slice. These statements include any additional inert spectator sites kept as part of \(\chi\).

The same proof works for all vectors in any subspace of bare data whose dressed versions the parent contains. Every combination drawn from the vacancy and positions \(0,\ldots,11\) is compatible, since it holds only directions in \(\{0,1,2\}\), disjoint from the opposite ones. This gives the independent factor 13. In the number-one sector alone the factor is 12.

**A179. Free the data.** If the single input has full rank on every one- and two-site data support, a term missing the clocks must vanish on the whole data space by the all-root slice. A mixed term kills the prescribed bit value tensored with the entire local data space by the single-site rank. Thus *any* data vector may accompany the compatible clock word. The usual Fibonacci vacuum has precisely this property on sufficiently large simple honeycomb tori, by [the bare disk argument under A145](NOVELTY_DIM.md). Briefly, for a thin tree disk the density is diagonal on actual internal channels and each allowed path receives the boundary weight \(\prod d_s/D^{b-1}\) summed over its \(b\) stubs. Summing the branch labels gives independent weights \(d_a^2/D>0\) on the internal edges. A pair touched by one guarded projector fits on such a path of at most five edges. For pairs with disjoint touching-projector sets one inserts the first set between the two observables. All remaining success projectors can then be inserted using the vacuum on the other side. The resulting vacuum projector factors the two averages by single-disk scalar compression. These are properties of the ordinary fixed point before clock dressing. There are \(3n\) shared data bits, so the product subspace has dimension \(13^n 2^{3n}\), proving (22). The same conclusion applies to the A168 binary \(\mathrm{Vec}_{\mathbb Z_2}\) example since the bare toric vacuum has maximally mixed pairs. No analogous full-rank assumption is made for padded alphabets.

One can even count some correlated choices. Also allow positions 12 through 14. These three additional choices hold direction 3, so the next cell in direction \(D_3\) must be vacant or at one of 0,1,2. This is the only added incompatibility. The number of choices on the torus is
\[
 \left(\operatorname{tr}\begin{pmatrix}13&3\\4&0\end{pmatrix}^{L_y}\right)^{L_x},
\]
where the trace is of the matrix power, distinguishing ordinary and additional positions. Multiply this count by \(8^n\) for the Fibonacci data. [The finite check](scripts/r9_prefix.py) tests all 153 early minors for each ratio, the 18 blockers, every allowed direction, small cyclic counts and the tree-disk sums in \(\mathbb Q(\sqrt5)\). [Output](results/r9_prefix.log). These bounds concern parents that retain this encoding. They do not constrain a general qutrit model with different zeros.

## 14. Verification and scope

For A164, start from [the flat pair file](results/r9_pairs.json) and the wire and coefficient convention in §§2–3. To regenerate and check all Round 9 results offline run from this directory

~~~sh
zsh scripts/r9_run.zsh
shasum -a 256 -c results/r9_baseline.sha256
~~~

The wrapper sources the private theory environment and runs its Python interpreter with bytecode disabled. All jobs run sequentially, with the two-thread environment unchanged. The replay uses the cached arXiv feeds, the original Fibonacci inputs, [the H3 file](../B/results/r2/h3.json) and the frozen checkout. To check an existing pair export without rerunning generation, pass just the names as in the next command.

~~~sh
zsh scripts/r9_run.zsh check gap upper cross category
~~~

| Claim | Implementation and output |
|---|---|
| A153–A158 | [Wall test](scripts/r9_probe.py) and [qutrit supports](scripts/r9_termwise.py) complement §1. |
| A164 | [Generation](scripts/r9_build.py) and [independent physical reader](scripts/r9_check.py) are separate. The reader decodes fields, expands the exclusions, proves the positive comparisons, tests the loop and sews the minimum torus. [Output](results/r9_check.log). |
| A165, A177 | [Rational comparison](scripts/r9_gap.py) and [upper calculation](scripts/r9_upper.py) use the physical rows. [Independent geometric enumeration](scripts/r9_cross.py) derives the weighted influences from displacements, exchanges the path and position sums, and uses six-dimensional prefix sums without transfer matrices. [It checks](results/r9_cross.log) 29,601 compatible words of 117,649, the worst ratio over all cutoffs, and all 4,096 outward cutoff patterns for the upper estimate. |
| A168–A169 | [Exact scalar predicates for Fibonacci and the reversed double](scripts/r9_category.py), [tree and gap arithmetic](scripts/r9_general.py), [H3 field identities](scripts/r9_h3.py). The proof for general categories is algebraic. The checks on named categories do not replace that proof. |
| A170–A176 | [Rational spin rows](scripts/r9_dimer.py) and [Pauli products](scripts/r9_cartesian.py). [Column restriction](scripts/r9_hex.py) and [direct four-site calculation](scripts/r9_hex_check.py) test the same honeycomb witnesses by different bases. The modular checks use full column rank only to infer inconsistency. |
| A178–A179 | [Termwise support witnesses](scripts/r9_prefix.py) for both clock ratios, with [the exact counts](results/r9_prefix.log). |
| Coverage | [Card ledger](CARDS.md), [targeted literature comparison](NOVELTY_DIM.md), [audit](scripts/r9_audit.py), [replay status](results/r9_replay.tsv) and [reference hashes](results/r9_baseline.sha256). |

Each script writes a log and a timing record under results with the same stem. The wrapper calls /usr/bin/time -l. This host denies its kern.clockrate query, so the wrapper also writes the interpreter status separately. [measure.py](scripts/measure.py) records elapsed time and Darwin peak RSS and sets a 14-minute alarm. A timer status of one with this diagnostic is allowed only after a successful interpreter exit.

The [completed replay](results/r9_full.log) ran 22 offline jobs plus the audit. Peak RSS across those jobs was 223,559,680 bytes and the longest run was below 18 seconds. The [audit](results/r9_audit.log) checks all 27 card verdicts, local document targets and the five reference files. The timing limits here describe this replay. Network searches are separate.

A164 and A168 solve the ground space at fixed coefficients, with a full gap bound and gapped path to an identified order. They use grouped positivity. The uniformity is in lattice size for a fixed input. Neither solves the entire spectrum, establishes stability at a specified hardware precision, or realizes a natural small-cell material. For the termwise problem each of §§1, 10, 11 and 13 requires its own hypotheses. None gives an unconditional qutrit exclusion. [MODEL.md](MODEL.md) discusses the remaining physical and mathematical limitations.
