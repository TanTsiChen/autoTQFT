# C138 · A real three-site singlet magnet for doubled Fibonacci order

**Theorem.** Take a periodic oriented honeycomb, for example periods \(L_x,L_y\ge 8\). The Hamiltonian (4) below uses nine qutrits and six ququarts per primitive cell. Every term is a real orthogonal projector with coefficient \(J\) or \(3J\), \(J>0\). Its ground space has dimension four on the torus and its full tensor-product gap is at least
\[
                  \boxed{451J/10000}.
\]
A bounded-depth local unitary, allowing product auxiliaries, identifies its ground projector with the ordinary Fibonacci string-net projector. The bulk category is \(Z(\mathrm{Fib})\simeq\mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}\). Its global dimension \(5\varphi^2\) is irrational. This is a nonchiral L2 construction outside the static-Majorana hypotheses.

**Meaning of the solution.** R0 for the vacuum, gap bound and topological order. The exact reduction uses static local fault flags and commuting finite face problems with interacting Temperley–Lieb generators. It works throughout the no-fault sector and leaves only bounded fault regions in any fixed energy window above the vacuum. A finite density of faulty registers may leave large interacting regions. There is no efficient all-energy free-particle solution claimed. There is no perturbative truncation, mediator or weak coupling. The physical qualification is the ability to implement a coherent three-spin singlet selection with the symmetry in §7. This is an engineered spin Hamiltonian. I know of no material where that symmetry is native.

**What changes from earlier proposals.** [B58](../B/FLAGSHIP_H3.md) supplied the two-sided idea, commuting faces and a positive-word comparison on a Haagerup wall, with four-site terms. [B05](../B/MODEL.md) has perturbative one-sided Fibonacci singlets. C138 inserts an extra mark on **each** side of a shared edge and uses a parity readout in its center. That small change lets either end read the far label and update its own two slots on three spins. The adjacent holes still have separate interaction algebras. The [literature review](NOVELTY.md#round-10--solvable-mechanisms-beyond-static-majoranas) predates the detailed calculation. Priority for the specific implementation and bounds awaits independent review.

## 1. Spin registers

Use the honeycomb with edges \(A_iB_{i+d}\), \(d=0,\hat x,\hat y\), and a fixed counterclockwise order of the three arms at each vertex. All indices of arms below are cyclic. Draw an edge horizontally from A to B by a rotation. Attach six **formal** marks to it in order. Marks 1,3,5 are above, 2,4,6 below. The nearest mark at either vertex points into the counterclockwise wedge from the outward arm. No particles or non-tensor Hilbert spaces are supplied.

![Edge, marks and slots](results/r10/c138_edge.png)

A legal path along this edge is
\[
 (x_0,\ldots,x_6)=(a,b,g,h,k,b',a'),\qquad
 x_i\in\{0,1\},\qquad x_ix_{i+1}\ne 00
 \tag{1}
\]
where the last condition forbids consecutive zeros. Write \(V(i,j,k)=[i+j+k\ne 1]\). The three short labels \(a\) at each vertex must obey V. There are 34 edge paths. The full physical edge space has dimension \(3\cdot4\cdot3\cdot3\cdot4=432\), with no prior restriction.

Each end has a slot 0 (qutrit) and slot 1 (ququart). Level zero of each is blank. Exactly one occupied slot encodes a path from that vertex, with entries ordered from the vertex toward the middle.

| slot | level 1 | level 2 | level 3 |
|---|---|---|---|
| 0 | 010 | 110 | absent |
| 1 | 011 | 101 | 111 |

The left triple is \(a,b,g\), the right \(a',b',k\). The central qutrit stores
\[
 s=0\quad(h=0,\ g=k=1),\qquad
 s=1+(g\mathbin{\rm XOR} k)\quad(h=1).
 \tag{2}
\]
Thus either end with the center determines the two unknown heights, \(h,k\) or \(h,g\). Reading \(s=0\) with own slot 0 is invalid. In particular there is no need for a four-spin simultaneous switch between two duplicated heights. Neither a second codeword nor a dynamical clock is used for any legal path.

### Penalties on the entire space

Let \(n_{vi}\) be the number of nonblank slots of arm i at v. Use \(N_{vi}=(n_{vi}-1)^2\). A **selection** chooses one physical slot on each arm in question. Its term vanishes if any selected slot is blank and is identity on the omitted sites. This rule applies even with two occupied slots.

* \(A_v\) sums over all eight vertex selections the indicator \(1-V(a_0,a_1,a_2)\) on the three selected shorts.
* \(D_e\) sums over all four endpoint selections the indicator that the two slot indices and s violate (2). Each summand reads the selected slots and the center.

Thus each summand is on two or three physical spins. In particular the words "one occupied" do not hide larger conditional controls.

## 2. Exchange matrices

The following formulas and [the sparse templates](results/r10/c138_terms.json) specify all entries. Use \(d=\varphi=(1+\sqrt5)/2,\ t=d^{-1/2},\ d_i=d^i\) for a bit i. Our labels 0 and 1 mean the unit and \(\tau\). Set \(F(i,j,k;l;a,b)=0\) unless
\(V(i,j,a)V(a,k,l)V(j,k,b)V(i,b,l)=1\).
On allowed entries it is 1 except for
\[
 F(1,1,1;1)=
 \begin{pmatrix}t^2&t\\t&-t^2\end{pmatrix}.
\]
This is a prescription for numbers in a spin Hamiltonian. The fusion interpretation and the qualification on their physical origin are below.

A path with two selected marks and one intervening opposite mark has heights \(x=(m,a,b,n)\). A path through a corner has \(x=(m,a,l,b,n)\) and a fixed spectator c. The latter visits the legs \(1,c,1,1\) in that order, with the first and last marks facing the same wedge. For fixed endpoints \(m,n\) and fixed c when present put
\[
 \begin{split}
 f_z(x)&=t^{\,1+n-b} F(1,m,z;b;a,n)\,W_z(x),\\
 W_z(x)&=\begin{cases}
 [z=1] &\text{one opposite mark},\\
 F(a,c,1;b;l,z)&\text{corner},
 \end{cases}\\
 P_{yx}&=\sum_{z=0,1} f_z(y)f_z(x),\qquad
     B_{yx}=\delta_{yx}-P_{yx}.
 \end{split} \tag{3}
\]
The identity here is only on that specified allowed block. Outside the blocks the cost B is zero. No sum is taken over different endpoints, fixed legs or spectator data.

**On an edge.** At A use the slot pair there and the center. Require that pair to have exactly one occupied site and the local decoding of (2) to succeed. Use (3) on each of
\[
 (a,b,g,h),\qquad (b,g,h,k)
\]
separately, keeping the other entries of the decoded five-label word fixed. Re-encode each output into those three spins. At B do precisely the same in reversed order, with \((a',b',k,h,g)\). These are the four costs \(B_{e,\ell}\), in order from left to right for pairs \((1,3),(2,4),(3,5),(4,6)\). At B the inner template therefore acts on \((4,6)\). The opposite slots are never tested by these matrices. In particular a legal word remains legal on the actual far side. The far inferred height does not change.

**At a vertex.** For each counterclockwise wedge \((i,j=i+1)\) take selections of its three arms in order \(i,j,k=i+2\). Denote the selected tuples by
\((a,m,g),(l,b,n),(c,r,s')\).
Use just the states with \(V(a,l,c)=1\). Keep \(g,m,n\) and the whole spectator tuple fixed, and use (3) on \(x=(m,a,l,b,n)\). Write \(B_{v,i}\) for the sum over the eight selections, with the same nonblank rule as for \(A_v\). This operation connects the first mark of i to the second mark of j. The first mark of j lies on the opposite side.

**Hamiltonian.** With the above zero extensions the answer is
\[
 \boxed{\frac{H}{J}=3\Big(\sum_{vi}N_{vi}+\sum_v A_v+\sum_e D_e\Big)
      +\sum_e\sum_{\ell=1}^4 B_{e,\ell}+\sum_v\sum_{i=0}^2 B_{v,i}.}
 \tag{4}
\]
There are 23 distinct stored matrix templates including orientations related by relabeling. Each selected matrix is a projector. A sum over selections need not be a projector on bad occupations. In the file, triples of the form [output, input, coefficients] use zero-based spin levels. Coefficients are integers in order \(1,t,t^2,t^3\), \(t^4=1-t^2,\ t>0\). The templates 'equal' penalize *violations* of (2). The complete interactions are the indicated copies, with no omitted diagonal subtractions.

A trapped-ion qudit array or programmable superconducting circuit is a possible setting. The terms are occupancy checks, fusion-rule blockades and projections against the vacuum channel of two adjacent marks. They use simultaneous three-site control. Arbitrary pair exchange and onsite fields alone have not been shown sufficient.

## 3. Why there are independent interacting faces

### Static checks

All occupation counts commute with H. Within each count sector call a vertex usable if all three counts there are one and its branching holds. Call an edge usable if both end counts are one and (2) holds. These further indicators also commute with every contact. Indeed vertex exchanges preserve each selected slot and, at a single-occupancy vertex, preserve the branch test. Edge exchanges preserve the short label, even at just one active end. At a pair of singly occupied ends an edge exchange preserves agreement with the far inferred height, and by Hermiticity preserves the orthogonal complement. This proves the assertions without requiring the sum of all penalties to be central in an overoccupied sector.

Count one fault for each wrong arm count, each failed vertex **with correct counts**, and each failed edge **with correct counts**. In such a block the guard energy is at least \(3J f\) for f counted faults, since all other summands are positive. A clean face has its six vertices and six edges usable. For a partial face retain one corner interval for each usable vertex and two edge intervals per usable boundary edge. Dropping the other costs gives a lower bound. Each counted arm fault can remove the three intervals at its vertex and the four on its edge. This rule does not delete any additional edge at the vertex.

### Disk calculus and its checks

On a usable patch the ordinary path labels give the orthonormal resolution of a planar Fibonacci tree with the indicated fixed external \(\tau\)'s. Use the positive spherical normalization, with \(\mathrm{ev}\,\mathrm{coev}=d\) for \(\tau\), positive bend and Frobenius–Schur sign \(+1\). For a local verification, fuse the intervening spectator legs \(c,1\) first. Recoupling the successive channels \(a,l,b\) gives precisely \(W_z\). Rotate the incoming pair to put the first \(\tau\) beside m. In a trivalent unit-output vertex the cyclic change has coefficient one in this gauge. Change the order of fusion \((1m)z\to 1(mz)\) at total b. For the two outside marks to cap to the unit, the \(mz\) channel must be n. The remaining cap coefficient is
\[
 F(1,1,n;n;0,b)=\sqrt{d_b/(d d_n)}.
\]
This proves (3) by inserting the normalized cup and its adjoint. Orthogonality of F makes the nonzero columns \(f_z\) orthonormal. The two descriptions also give an unambiguous linear-algebra construction of all these disks without a braiding convention.

Use the thickening of the honeycomb graph, with one circular boundary per face. Each boundary has 18 ordered marks. Gluing along a simple cut uses the orthonormal fusion basis, equivalently the factor \(\sqrt{d_x}\) on gluing two normalized invariant vertices across x. Completeness on the cut and the pentagon make the result independent of the gluing tree. An interval on a boundary acts by its cup-cap in a collar. Endpoints on separate faces lie on disjoint intervals even when path labels overlap. Fusing both pairs first proves commutation. On successive intervals straightening gives
\[
 P_i^2=P_i=P_i^\dagger,\quad P_i P_{i\pm1}P_i=d^{-2}P_i,\quad
 [P_i,P_j]=0\quad(j\ne i,i\pm1).
 \tag{5}
\]
Thus \(e_i=dP_i\) obey the Temperley–Lieb relations at \(2\cos(\pi/5)\). The three-term compression factor differs from both zero and one. The elementary contacts are not a commuting-projector Hamiltonian.

The [second spin reader](scripts/c138_read.py) works in \(u=\sqrt d,\ u^4=1+u^2\). It tests all 917 columns of the 23 stored matrices, 1,728 vertex words, 432 edge words, commutation at the 89 legal stars and on 34 legal edge paths, and both orders of (5) or the commutator for four intervals at each of three 610-column mixed patches. [Results](results/r10/c138_read.txt). This includes the distinction between same-face neighbors and different-face overlaps. The legal reduction is essential. We impose no irrational TL identity on the full tensor product of independent spins.

**REF4 repair (2026-12-22).** In a fixed flag block every clean face algebra commutes with the other faces' interval costs in (4), taking each corner \(B_{v,i}\) as the sum of all eight selections. An individual selection can detect a spectator slot change and fail to commute even on legal paths, as in the [REF4 example](../REF4/REFEREE_C138.md#L15). The only extra overlap to check is an outward edge that may be bad. Its own-end operations preserve the short label read at the clean corner, whose summed action is identity on the rest of that spectator. The usable vertex has single occupation on that arm. Other-vertex operations are disjoint. The same observations justify working on good disks between failed intervals, with external cuts free or restricted. In particular no excitation energy of an arbitrary repaired configuration is assumed.

## 4. Exact one-hole solution at equal strength

On a clean face put \(K=\sum_{i=1}^{18}P_i\). Its cost is \(18-K\). We prove the universal upper eigenvalue \(\kappa\) is attained precisely with the multiplicity of a filled hole after removing adjacent reference cups. The [integer certificate](results/r10/c138_gap.json) gives
\[
 \frac{137879071}{10^7}\le\kappa\le\frac{137879091}{10^7},\qquad
 \lambda_{\rm other}\le\kappa-\frac{451}{10000}.
 \tag{6}
\]
These are rational inequalities. An exact definition of the energy is \(E_0=JF(18-\kappa)\) for F faces, with \(\kappa\) the Perron root of the disk word action below. No eigenvalues are estimated by sampling.

### Cap spaces

Choose a reference pairing of consecutive marks, and let \(P\) be the product of its nine commuting projections. Let \(P'\) use the other alternating pairing. Removing the nine normalized cups identifies \({\rm ran}\,P\) with an unmarked boundary space V, retaining all exterior data. Inserting them is the isometry \(I_0\). On V an essential \(\tau\) circle acts by \(X=X^\dagger,\ X^2=1+X\), by the Fibonacci resolution of two parallel lines. These rules apply to an unfilled hole. They give the two possible characters \(d,-1/d\). The filled-hole idempotent is
\[
 B=(1+dX)/(1+d^2),\qquad S_0=I_0 B I_0^\dagger .
\]
The reference pairing may include corners. Each elementary adjacent cup deletion is a disk isometry: fuse the two marks first, keep their unit channel, and straighten the remaining tree. Equivalently the sum over the intermediate tree labels is a resolution of identity. A collar with half-edges at its exterior is enough for these facts. Restricting exterior data just restricts multiplicities.

More generally let \(\alpha\) be a noncrossing pairing with one complementary region marked for the hole. Removing innermost short cups successively defines \(I_\alpha:V\to\mathcal H\). A radial cut in the marked region makes this an ordinary nested pairing. Moving that cut without crossing a strand leaves the diagram unchanged. There is no shaded or chiral line on the empty boundary. Gluing gives \(I_\alpha^\dagger I_\beta=d^{-9}d^l X^e\) with l contractible and e essential circles. In particular
\[
               PP'P=d^{-18} I_0 X^2 I_0^\dagger .                 \tag{7}
\]
Consequently \(S_0\) itself belongs to the algebra of the face, as the spectral projection at \(d^{-16}\). This will allow independent local rotations. The invariant span of the images \(I_\alpha V\) splits orthogonally according to the two X characters by the same Gram formula.

Apply \(P_i\) to an inserted pairing. An existing short cup stays fixed with coefficient 1. Otherwise the two old partners rejoin and a short cup appears, with coefficient \(q=1/d\). When the two points were paired the long way around the hole this closes an essential circle and the coefficient is instead \(q X\). This is just the normalized cap and cup rule. On the d character the result forgets the marked region: the Gram norm of the difference of two pictures with the same ordinary pairing is zero. There are 4,862 ordinary disk pairings. On the other character a nonnegative majorant for all absolute coefficients uses \(1,q,q^2\) for the three cases. It acts on 48,620 marked pictures. These lists span, and are not assumed to be independent at a root of unity.

### Direct spin check of the essential circle

There is a separate tensor calculation behind (7). Orient a walk through successive wedges from i to \(i+1\). Fuse the spectator legs between each pair of selected marks to \(z_i\). Twelve of the eighteen gaps have one opposite mark, so \(z_i=1\). Each of the other six has the vertex spectator and one opposite mark. Their basis change is the second line of (3). For unmarked height paths x and y define
\[
 G_i=F(1,x_i,z_i;y_{i+1};y_i,x_{i+1}) .
\]
In the overlap of opposite alternating cups the intermediate marked heights are fixed. At even gaps the amplitude is \(t^{1+x_{i+1}-y_{i+1}}G_i\) and at odd ones it is \(t^{1+y_i-x_i}G_i\). The latter is the reversed cup written with the *same* F orientation. Both identities follow by checking the ten nonzero tiles. The exponents telescope to 18, giving \(d^{-9}\prod_iG_i\). This identifies the single essential strand, including its normalization, with the unmarked \(\tau\)-loop X. Reversing the path gives a real symmetric matrix by the same cancellation.

[The hole check](scripts/c138_hole.py) connects those contractions to the independently read contact matrices. For \(j\le4\), it computes \({\rm tr}\,X^j\) by a cyclic height-column transfer of size at most 16, using the product of j G entries around each column. This gives \({\rm tr}(X^2-X-I)^2=0\) and integer filled-hole ranks for every resolution. There are 64 exterior label strings, 729 choices after spectator fusion, and seven distinct counts of nonunit \(z_i\)'s. A unit spectator gives identity on the vertically allowed columns. The [exact output](results/r10/c138_hole.txt) includes the largest exposed dimension 5,778 with filled rank 1,597. This tests the local one-hole statement. The circuit in §6 handles simultaneous filling.

### Bounding all other representations

Write M for the **column** action of the sum of the 18 rules on the disk and A for the marked majorant. In the nonvacuum cap span the pairing map is a surjective intertwiner from a formal signed action, so all absolute eigenvalues there are at most the spectral radius of A. In particular quotienting at a root of unity cannot introduce a larger eigenvalue.

There can also be a reducing complement to *all* cap spaces. In an expansion of \(K^j\) every word with no through strand vanishes there since its output lies in a cap image. For a word of j normalized projections with a through strand, let l be the number of internal circles. None can be essential. Its norm is at most \(d^{9+l-j}\): remove at most nine boundary-parallel cups at the top and nine caps below, each of unnormalized norm \(\sqrt d\). The remaining through diagram, even if twisted, has norm one by gluing its reflected inverse. These norm statements use the unitary disk gluing above, including for intermediate numbers of marks. In the positive marked action with circle weight q, insert any one fixed pairing below this same word. The coefficient is at least \(d^{l-j-9}\). Indeed the input and output have the same cup normalization and at most nine further closed components can be made from the nine input arcs, each worth at least q. Positivity and the triangle inequality bound the norm of the complementary power by \(d^{18}\) times a column sum of \(A^j\). Taking j-th roots therefore bounds this whole complement by the same spectral radius. This step avoids a completeness assumption on zero-through pictures.

### The disk eigenvalue and its multiplicity

With \(D=10^7\), put \(a=137879071/D,\ b=137879091/D,\ c=137398970/D\). Positive integer lists h and H in the certificate obey
\[
           a h\le M^T h\le b h,\qquad A^T H\le c H .             \tag{8}
\]
M is irreducible. From any pairing a product of the short tests of the alternating pattern reaches that pattern. To reach any nested pattern prescribe an adjacent cup of the target and recurse on the remaining disk. To implement a test across a removed cup, apply the two tests connecting the outer neighbors to the respective cup ends, followed by the test on the original cup. This gives the required new outer connection whatever the former partners were. All coefficients are positive. Equivalently a rectangular diagram with the prescribed top pairing and a fixed bottom pairing is a TL word up to a nonzero scalar. The positive Perron vector survives in the physical quotient on each nonzero vacuum copy since all its Gram entries against the reference cup are positive. The Gram is scalar on each copy, so there is precisely one such top vector per dimension of \(BV\), of nonzero reference overlap. In its absence the bounds above still apply.

For the second disk value use a finite column comparison. Set \(r=160\). The certificate supplies \(w\ge0\) such that
\[
      (M/b)^r\ \ge\ w h^T\quad\text{entrywise},\qquad
      h^T w=\frac{81600971472926280}{200000000000000000}=\mu .
 \tag{9}
\]
For a real nonleading eigenvalue occurring in the physical quotient there is a real eigenvector x of the formal M with both signs by Perron–Frobenius. Choose its sign so \(h^T x\ge0\). Writing \(T=(M/b)^r-wh^T\ge0\), its negative part obeys
\((\lambda/b)^r x_-\le T x_-\).
Multiplying by \(h^T\) and using (8) gives \((\lambda/b)^r\le1-\mu\). Physical K is Hermitian, so nonreal formal eigenvalues need no bound here. With \(\delta=451/10000\), direct integer comparison gives \(b^r(1-\mu)\le(a-\delta)^r\) and \(c\le a-\delta\). This proves (6).

**How to check the numbers.** A marked pairing is a balanced cyclic string of nine opening signs and nine closing signs, starting each arc at its opening and following the positive cyclic direction to its matched closing. A radial cut gives an ordinary balanced parentheses word. All \(\binom{18}{9}\) strings arise, while forgetting the region gives the ninth Catalan number. (8) uses just 2,704 rotation classes for H. Throughout one may replace q below and above by \(6180339/D\) and \(6180340/D\), and \(q^2\) by \(1-q\). For each of 80 target disk orbits start with \(z=2\cdot10^{10}\) times one target coordinate vector and iterate \(z\leftarrow\lfloor M_{\rm low}^T z/b\rfloor\) exactly 160 times. If \(Dz\ge k h\), assign the target and its dihedral images weight \(k/(2\cdot10^{10}D)\) each in w. All 2,880 targets are distinct and h is invariant. The [writer](scripts/c138_gap.py) and [independent reader](scripts/c138_bound_read.py) use different matching constructions and reconnections. The latter lifts arc displacements to the integers and checks every inequality, orbit and integer power comparison. [Output](results/r10/c138_bound_read.txt). The sparse integer sums count formal words. Even the largest fixed-width accumulator is bounded in advance by \(2\cdot18\cdot D\cdot2\cdot10^{10}<2^{63}\). Final powers use arbitrary size integers.

## 5. Paying for faults in the physical space

Write \(e_*=18-\kappa\). For an open run of \(r=0,\ldots,17\) retained consecutive intervals let \(z_r\) bound the norm of the sum of its singlet projections. Use \(r+1\) marked legs on a disk, adding one inert leg if needed to make the number even. For \(r=0\) put \(z_0=0\). The [open tables](results/r10/c138_open.json) give an integer upper numerator \(D z_r\) and a positive integer supersolution for each r. On each disk pairing i the inequality is
\[
             \sum_{j=1}^r c_{ij} h_{\pi_j(i)}\le z_r h_i ,
\]
where a present pair gives \(c_{ij}=1\), any reconnection gives \(6180340/D\), and \(\pi_j\) puts a short cup at j. These 13,834 inequalities imply
\[
  (r+1)(18-a)/18-(r-z_r)
       \ \le\ \begin{cases}1/4&r=0,\\1/2&r>0.\end{cases}       \tag{10}
\]
[Producer](scripts/c138_open.py), [reader](scripts/c138_bound_read.py).

Why is the disk bound valid with arbitrary exterior labels? Each open run has a cut and the disk calculus applies, even if the two ends are constrained. Cut a failed vertex on its short labels or a failed edge between the two end tuples. The neighboring retained operators preserve those cut labels. If an entire edge is present, its two endpoint triples and center already resolve a valid tree. A usable vertex by itself needs only the three legal tuples and V. Thus the surviving interval has the claimed disk action, possibly in a restricted exterior sector. Alternatively expand powers in cup words. Each word with l internal loops has norm at most \(d^{l-j+n/2}\) for j tests on n even legs by the same cap removal as in §4. Closing with a fixed disk pairing from below gives a word coefficient at least \(d^{l-j}\). This comparison and j-th roots bound the norm in any such representation by the disk supremum. Different runs need not minimize simultaneously.

In a spoiled circle with m removed intervals there are m (possibly empty) runs between removals. Sum (10) using \(\sum(r+1)=18\). Relative to \(e_*\) the possible gain is at most \((m+s)/4\) where s counts nonempty runs. A fully deleted circle satisfies the same inequality. The number s is at most the number of contiguous deletion blocks contributed before taking unions. Across the lattice:

| fault | maximum removed intervals | maximum contributed blocks | gain in J units |
|---|---:|---:|---:|
| one wrong arm count | 7 | 3 | \(5/2\) |
| failed vertex on single occupations | 3 | 3 | \(3/2\) |
| failed edge on single occupations | 4 | 2 | \(3/2\) |

The first line uses that the corner and both intervals on its incident edge form one contiguous block on each of two faces. On the third face only a corner is lost. Unions only improve these bounds. Restoring the guard energy yields
\[
                 H/J\ \ge\ F e_*+f/2                             \tag{11}
\]
in every fault block. No metastability or low-density assumption enters this estimate.

## 6. Vacuum and bulk category

Let \(P_*\) project onto the \(\kappa\) eigenspace of K, using zero if that space is absent. From the cap Gram formula and the disk Perron vector,
\[
  S_0P_*S_0=\omega S_0,\quad \omega>0,\qquad
  {\rm rank}\,P_*={\rm rank}\,S_0.
\]
The overlap is a fixed number for the disk action, independent of the exterior. Thus \(\|S_0-P_*\|<1\) and the unitary part of \(P_*S_0+(1-P_*)(1-S_0)\) maps \(S_0\) to \(P_*\). Both projections lie in the face algebra by (6)–(7). These rotations commute on the legal space, extend to genuine finite-support spin unitaries by the incident checks and identity on their complement, and can be scheduled by a finite coloring. In particular they are defined without conditioning on every check in the sample. The simultaneous range of the \(P_*\)'s is the image of the simultaneous range of the \(S_0\)'s.

Here is the reduction of that last range in detail.

1. Impose all reference pairings P. They use every mark once. Remove the paired cups in a disk at each interval. A corner pair can be removed just like an edge pair: first recouple the intervening spectator legs as in (3), fuse the marked pair to the unit and erase the resulting trivial edge. One may take the first pair on each face to be any specified consecutive pair. There is no requirement of an even number of marks per edge side. The other arms, including marks of other faces, keep their cyclic order.
2. Erasing those local unit channels leaves the original trivalent spine with an unmarked hole per face. More explicitly, cut the regular neighborhood along the stubs leaving a disk. Before a cap deletion, a basis is a trivalent resolution of the external labels and marks. The resolution with the adjacent pair fused to 0 in the range of the cap is in isometric bijection with a resolution omitting those two marks. Restore the bare trivalent spine inside the disk by F moves. For the subdivided link one can keep the old nodes as bivalent identities, replacing a deleted mark by the unit and identifying equal heights. This permits the next deletion on the same bounded patch. After the last deletion every link carries a single free label with equal copies, and the old vertex has exactly the Fibonacci branching rule. Uncompute redundant copies and ancillas locally. In particular this is a local isometry of **orthonormal** spaces, with no factors depending on the length of a closed string.
3. To realize these basis changes on tensor products, decode (1)–(2) on each disjoint edge into height bits and fixed unused levels, with product padding if needed. The maps on each disk with fixed external labels are square unitaries after adding unused levels and completing orthonormal bases. A cap restricted to its range can likewise be sent to a fixed bit and the smaller disk basis. The changes have bounded support, and there are a bounded number at each edge or corner. Apply a finite coloring of disks for each stage, retaining unit placeholders as just described. This gives a bounded-depth circuit with product auxiliaries. It is unnecessary to implement those changes as terms in (4).
4. An essential circle on a given hole is transported unchanged through these local resolutions. Indeed it can be drawn closer to the hole than the caps, and the orthonormal resolutions composing with their inverses cancel by the pentagon. Hence the other part B of \(S_0\) is exactly the Levin–Wen vacuum projector \((1+dX_p)/(1+d^2)\) on each unmarked face p. Its common range is nonempty. There is no additional projection onto a global charge or a choice of a reference state.

The string-net theorem for a unitary spherical fusion category applies to this trivalent spine dual to a cellulation. Here the tensor unit is simple, there are two self-dual labels, all trivalent spaces are zero or one dimensional, F is orthogonal, and the unit, pentagon and positive loop evaluations are as above. See [Kirillov, Thm. 5.1 and Lemmas 5.3–5.4](https://arxiv.org/abs/1106.6033) for filling, Thms. 6.3–6.4 and 7.3 for the cylinder category and extended string-net spaces. In particular the bulk is the Drinfeld center, not merely a rank inferred from a torus. The local circuit transports annular observables and puncture operations with only a bounded enlargement. Equivalently conjugate the gapped fixed-point parent with pinned product ancillas by that circuit. After shifting (4) by \(JF e_*\) the two positive operators have the same kernel. Their convex interpolation has gap bounded below by the smaller endpoint gap, by the orthogonal-complement quadratic form. This is a gapped-path argument within the class of finite-range spin Hamiltonians. The comparison path need not stay three-body. No perturbative stability radius is used.

In the no-fault block simultaneous minimization is now proved, and commuting face energies plus (6) give a gap at least \(451J/10000\). Equation (11) covers all other blocks. More explicitly in a fixed energy window \(E_0+CJ\), at most \(2C\) counted faults and at most \(C/\delta\) excited clean faces are allowed by the same estimates. The terms outside the clean face algebras and constant checks have support in the union of a bounded number of spoiled neighborhoods. On such a flag block they commute with the clean face algebras, as in §3. Thus only bounded problems remain for fixed C, apart from joint multiplicity constraints. These can, for example, be read by tracing products of their spectral projections and the flag projectors. This exact prescription makes no complexity claim for contracting those traces. In particular no unproved many-body phase input analogous to H5 occurs.

**Braided identification.** On the input one may choose the nondegenerate braiding \(R^{11}_0=e^{-4\pi i/5}, R^{11}_1=e^{3\pi i/5}\) with unit entries elsewhere. The two nontrivial squared exchange phases differ from one, so the only transparent simple is the unit. The nondegenerate center factorization theorem of Müger identifies the answer as the product with reverse braiding. Explicitly the labels are pairs, fusion and F are componentwise products, and R is the first phase times the complex conjugate of the second. Positive dimensions are \(1,d,d,d^2\). The twist of \(\tau\) in this convention is \(e^{4\pi i/5}\), so the four twists are \(1,e^{\pm4\pi i/5},1\). The torus rank is four, the genus-two count 25 and the chiral central charge zero modulo eight. The global dimension \((1+d^2)^2=5d^2\) precludes every output of the earlier weak-integrality closure theorem. This is an escape via interacting fusion paths on a constrained subspace. It does not contradict that theorem.

The [full four-label input](results/r10/c138_double.json) has 25 N, 161 F and 18 R records in the strict-unit convention. The frozen exact verifier returned [NFR PROVED](results/r10/c138_nfr.txt), including all pentagons and both hexagons. Its positive real choices are those of (3), with signs encoded by exact real-root indices. This verification and the physical derivation are separate.

## 7. C151 · Which symmetry fixes the irrational numbers?

There is a strict local answer for the chosen model. The other clean face energies generate continuous commuting symmetries on the legal space, with a local extension by zero for a failed patch. Consider a replacement for **one** contact on its face. Require that it preserve the prior static labels and commute on the legal space with the *unchanged energies of the other faces*. Do not prescribe a rank, transpose symmetry, sign convention, or ratios for the replacement.

* At a vertex allow any endomorphism of all three legal tuples preserving their three outer heights. The eight height blocks have 89 states in total. Even with arbitrary control by the spectator tuple and motion of all three short labels the complex linear space has dimension 1,165 before commutation. For one chosen wedge, commute with the two other face energies meeting this vertex.
* At one end allow every matrix on \((a,b,g,h,k)\) preserving the short a and far k. This is the full legal end-and-center operator class with those cuts, including arbitrary controls. It has dimension \(2^2+3^2+3^2+5^2=47\). For either interval at this end commute with the energy on the opposite side of the edge.

The kernels have dimension **two in each case**. To reproduce the test, fix the wedge from arm 0 to 1. Write \(C_i\) for a corner projection and \(L_j\) for the four projections on an edge starting from this vertex, numbered 0 to 3. The part of an adjacent face sum at wedge \(i=1,2\) which need not already commute is
\[
 C_i+(L_0+L_2)_{i}+(L_1+L_3)_{i+1}.
\]
For a vertex unknown take matrix elements with \(k,b',a'=1,1,1\) on both incident edges. Use \(h=1\) on both, and also the transitions \(0\to1,1\to0\) on each separately, with zero rows for unavailable words. These are necessary linear equations since the unknown preserves g on every leg. All the local states extend, for example with the other outer stubs continued by ones. For an end unknown of type \(j=0,1\) put the arm at position \(1-j\) in wedge 0. The full opposite overlap is \(C_0+L_{1-j}+L_{3-j}\) on the compatible mixed patch. At the other vertex the corner preserves k and acts independently of the near data. A spectator overlap reads only a.

The [exact elimination](scripts/c138_symmetry.py) expands \([Y,S]_{ab}=0\) on matrix units for the unknown Y and each of those known overlap sums S. At \(u=\sqrt d\to15\bmod101\), \(u^4-u^2-1=0\). The ranks found on the sums are respectively [1,163, 45 and 45](results/r10/c138_symmetry.txt). A nonzero minor there is nonzero in characteristic zero since the coefficients are integral polynomials in u. Identity and the desired contact already commute by §3, and are linearly independent. This proves the exact claims including for complex unknowns. The Hermitian solutions are real affine rescalings of the indicated projection. The sign favoring a singlet and the common scale remain microscopic choices.

This test fixes the local ratios **for a given representation of the symmetry**. Its generators themselves use fusion data. It is stronger than translations, time reversal, ordinary charge conservation or a blockade. It gives no uniqueness under simultaneous changes of all the symmetries, or of the action on forbidden levels. It does not turn an arbitrary qudit array into an implementation with symmetry-protected calibration. Under a physical bar requiring a known native origin for this symmetry, P is still open. The smallest engineering step is to realize the selected three-site projections with this action, or to obtain a quantitative tolerance estimate for breaking it.

## 8. C152 · Stability

Here is an extra consequence beyond the global fault estimate. It uses the whole-face grouping of [B58](../B/FLAGSHIP_H3.md#external-stability-theorem). For each p put
\[
 T_p=\sum_{\text{18 intervals on }p} B_i
   +\sum_{v\in\partial p}(A_v+\sum_{i=0}^2 N_{vi})
   +\tfrac32\sum_{e\in\partial p}D_e-e_*I.
\]
In this formula each corner includes all eight physical selections. Each vertex and each count appears three times and each edge twice, hence \(\sum_p T_p=H/J-F e_*I\). These are proof groups, with the microscopic supports still those of (4).

**Subset gap.** The same [open certificates](results/r10/c138_open.json) improve the right hand sides of (10) to \(47/200\) and \(47/100\). Each contiguous deletion of length b charges at most \(47(b+1)/200\) by the run count. On a **single** face a wrong arm removes either one corner, or that corner and the two adjacent edge intervals. Its assigned share is one, leaving at least \(3/50\). A failed vertex on correct counts has share one against one lost corner. A failed edge has share \(3/2\) against two lost intervals. No additional constraint is charged twice. See [all masks and constants](results/r10/c152_stability.txt). On clean flags the gap is (6). Let \(Q_p\) be the \(\kappa\) projector on a clean patch and zero on failed patch flags. We have proved
\[
                 T_p\ge\delta(1-Q_p),\qquad T_p Q_p=0 .
\]
All \(Q_p\)'s commute on the full tensor product. Resolve the static indicators of §3. Either one vanishes or both are on clean patches with commuting disk actions. Thus the shifted model is frustration free in these groups and **every subset** of them has the common kernel of its \(1-Q_p\)'s and gap at least \(\delta\) whenever a complement exists. Individual singlet costs are frustrated.

**Explicit strength window.** Independently multiply each of the 18 positive exchange costs per face by any number in \([999/1000,1001/1000]\), using a common multiplier for the eight selections of one corner. Keep the guard coefficients. In a clean patch the operator changes by norm at most \(18/1000\). The simple disk minimum shifts by at most this amount. Its multiplicity across exterior copies is preserved by the scalar cap Gram formula, since every letter still intertwines the disk action. Positivity of the weights preserves the reference overlap by the same irreducibility argument. All other eigenvalues stay at least \(\delta-36/1000=91/10000\) above the new disk minimum by the min-max principle. On a failed patch drop the same positive costs and charge at most \(18/1000\) for the retained ones and \(18/1000\) for the new shift. The prior \(3/50\) margin suffices. The rotations thus give the same rank-four ground space up to a bounded-depth circuit and a gap of at least \(91J/10000\) throughout this box. This calculation does not cover independent changes of entries *within* one projector.

**General local errors.** At the central point take growing square tori in primitive coordinates and a fixed bound on perturbation range. The stability result used is [Michalakis–Zwolak 1109.1588](https://arxiv.org/abs/1109.1588), §§II–IV, Definitions 1, 4 and 5, Proposition 2, Theorem 1 and §VII. Here are the assumptions for this application.

* Group a fixed number of primitive cells into each square block if needed. The dimension per block, interaction range, overlap, and norm of the one positive face group per primitive cell are uniformly bounded. Norm rescaling is harmless. The lattice is periodic with quadratic growth. The paragraph after condition 4 in §II allows positive frustration-free terms and fixed range. Initial sizes can be taken large enough to embed every patch.
* The common kernel is nonempty by §6. The global gap and Definition 5 local gap follow from the subset inequality above, using half its constant for a closed low-energy cutoff. Local sums include all groups strictly inside the region with a fixed collar.
* For Definition 4 take balls in the square maximum metric, with inner radius up to \(L^*=L/10\) and any sufficiently large fixed collar. On the larger local kernel, all checks and \(Q_p\)'s of a slightly smaller interior hold. Apply the inverse face rotations and the disk decoding of §6 only there. A constant further collar accommodates their finite light cones, so a still smaller rectangle has the ordinary legal unmarked net and all its vacuum loops. On each cut keep a free half-label. In more detail, contract one fixed direction of honeycomb edges to get square vertices. A pair of normalized trivalent vertices with common channel x and outer labels a,b,c,e becomes the vector
\[
      (d_a d_b d_c d_e)^{1/4}\,v_{ce,x}v_{ab,x}^\dagger/\sqrt{d_x}
       \ \in\ {\rm Hom}(a\otimes b,c\otimes e)
\]
for isometric splittings v. Its categorical norm squared before the prefactor is \(d_x\), and the skein metric divides the trace by \(\sqrt{d_a d_b d_c d_e}\). This is an isometry to the square convention, with matched neighboring half-labels (copy an edge into its two ends with a product ancilla). Reassociation transports the loop through the contraction. [Jones–Naaijkens–Penneys–Wallick 2307.12552](https://arxiv.org/abs/2307.12552), Definitions 2.10, 4.3 and Theorem 4.8, give LTO1 with one square collar. Thus an inner observable, compressed through the local isometries and extended on unused levels, is scalar on this whole rectangular kernel, including all free boundary labels. Auxiliary interior levels are pinned and exterior factors untouched. Restricting to a smaller subspace or adding more collar does not change this scalar. This also handles a larger collar which wraps the torus. Take the decay bound 2 below a fixed sufficient collar and zero thereafter.
* A finite-range perturbation with small uniform sum of norms per center is of Definition 1 with a fixed finite-support decay function. Locality and summability in Proposition 2 follow from bounded overlap, the constant gap cutoff and finite collar. The usual Lieb–Robinson estimate holds with volume-independent constants.

Consequently for sufficiently small local strength the isolated four-state band has vanishing width as the size grows and remains separated by at least half the chosen uniform gap on sufficiently large tori. This gives an open phase even for symmetry-breaking calibration errors and in particular permits sufficiently accurate **rational** replacements of all real entries. There is no explicit general error radius here. The exact eigenprojector and the independent-strength interval above refer to the specified fusion matrices.

## 9. Reproduction

From C run `sh scripts/r10_replay.sh`. It uses the frozen interpreter, disabled bytecode, the existing single-thread Julia guard for verification, and serial measured jobs. See [the audit](results/r10/r10_audit.txt). [The contact writer](scripts/c138_terms.py) and [the spin reader](scripts/c138_read.py) are independent of the gap programs. [The figure](results/r10/c138_edge.svg) shows the two edge-side intervals per face. The separate [C136 certificate question](H5_R10.md) does not enter any part of the C138 proof.
