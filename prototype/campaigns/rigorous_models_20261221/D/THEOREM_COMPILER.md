# D18–D24 · A local compiler for exact ground spaces and uniform gaps

**Theorem.** Fix a finite unitary fusion category with its positive spherical
structure and exact associator data. On periodic honeycombs with both
primitive periods at least ten there is a static translation-invariant
finite-range Hamiltonian of one-site and two-site terms, all sites of
dimension at most four, with
\[
 \ker H=\mathcal U\bigl(|\Omega\rangle\otimes
       {\rm enc}\,\mathcal G_{\rm LW}(\mathcal C)\otimes|0_{\rm work}\rangle\bigr).
 \tag{1}
\]
Here \(\mathcal U\) has bounded depth and range, and the clock state
\(\Omega\) is explicit and independent of the logical state. Equation (12)
below is a positive gap bound in units of the single energy \(J>0\),
uniform in both periods on the **full tensor product**. One implementation
is frustration-free in positive groups. A second has **every individual
term an orthogonal projector times \(J\)**. Both are joined by uniformly
gapped local paths to the net with product auxiliaries. The bulk category
is \(Z(\mathcal C)\).

The size and depth constants depend on the input. Neither the gap nor the
cell size is asserted uniform over categories. The clock state need not
be a product or exactly preparable from a product in finite depth. We
solve the ground space and prove a gap, with no claim to solve the
entire spectrum. The required local gates are mathematical specifications
in the exact entries and their conjugates. To execute the algorithm one
needs a presentation with effective arithmetic, equality tests and
positive square roots, for example exact algebraic numbers. For abstract
complex entries the statement is existential with those operations
understood. A fusion ring or modular data alone do not specify this input.

The proof separates the disk calculation, synthesis and energy comparison.
It uses A's [quadrature, exclusion walk and Eq. (9)](../A/FLAGSHIP_A23.md)
and [pair fork and wall](../A/FLAGSHIP_A23.md), §§13,15. The special
Haagerup simplifications of [D14](FLAGSHIP_D.md) are unnecessary. The
main latitude is that safe tests of **admissibility before recoupling**
allow arbitrary completions of a unitary between two different channel
lists. The construction also yields a reduction for general local
frustration-free projector systems in §10.

## 1. The multiplicity-free disk, including orientations

Take strict units in the skeletal data (choose unit morphisms by the
unitors), unit label \(0\), orthonormal splitting isometries
\(t_{ab}^{e}:e\longrightarrow a\otimes b\). Use source rows
\[
 \alpha_{abc}(t_{ab}^e\otimes1)t_{ec}^z
   =\sum_f F^{abc}_z[e,f](1\otimes t_{bc}^f)t_{af}^z.                 \tag{2}
\]
Thus the matrix **acting on ket columns** to turn a left tree into
a right tree in coordinates is \(F^T\). Inserting a line on the left
of a path starts in the right tree and uses \(\overline F\) in components.
One may reverse all complex conventions consistently.

If an exact presentation of the unitary category comes in a
nonorthonormal gauge, first choose strict-unit bases and change to
orthonormal splitting bases. For clarity, with algebraic data and
only the promise of unitarizability, introduce unknown invertible
complex matrices on all trivalent spaces and variables for their
inverses. The induced tree changes are direct sums over intermediate
labels of tensor products of the two vertex changes. Require each
transformed associator to satisfy \(U^\dagger U=I\). Fix the two
unit legs by the unitors, or impose normalized strict-unit blocks
as additional equations. These are finite real polynomial equations
after separating real and imaginary parts. They have a solution
by the unitary hypothesis, hence an algebraic sample by real closed
field elimination. This is an existence and exact-arithmetic
prescription, with no efficiency assertion. The labelled net uses
the resulting Hilbert-space metric. Positive dimensions are the
Perron dimensions, also determined by the fusion data.

Label the faces by the triangular lattice with \(e_1,e_2\) at 60 degrees.
Corner 0 faces the triangle \((0,e_1,e_2)\) relative to its centre.
Number corners counterclockwise. Physical arrows point from odd to even
vertices. At corner \(j\), the sides entering and leaving in the walk
are \(b_{j-1},b_j\), and \(a_j\) is the leg pointing into the vertex.
Read the dual of the stored label on even \(b_j\) and odd \(a_j\).
Put the positive object \(L\) of a stored edge at its even end
and its formal dual \(L^\vee\) at its odd end. Upon forgetting
the formal sign these have simple names \(L,L^*\).
Each rule is \(Q_j=[b_{j-1}a_j\to b_j]\). Its invariant tensor has
cyclic order \((b_{j-1},a_j,b_j^*)\). Across the entering side the
corner number increases by two modulo six and this triple rotates
one place left. This follows by taking the old exterior as the new
entering edge and reversing the old outgoing side into the new exterior.

Even multiplicity-free data may require **phases** at these changes
of chart. There are two operations, a cyclic rotation and conversion
of the outgoing cup to the walk orientation. Fix one physical basis
at each vertex using the skeletal invariant below for the incident
face with corner 0 or 1. Apply \(\lfloor j/2\rfloor\) left rotations
to reach the current skeletal invariant. Here is a prescription also
fixing the later matrix case. Choose
\(\bar R_l=\sqrt{d_l}t^0_{l,l^*}\) and the conjugate standard cup
\(R_l=\lambda_l\bar R_{l^*}\), with
\(\lambda_l=d_l F^{l\,l^*\,l}_l[0,0]\). These are standard solutions
since the first snake gives \(d_l\bar\lambda_l F[0,0]=1\), and
rigidity and the positive standard solution give the same second
snake. More explicitly a standard pair exists in a unitary category,
the first cup can be put in the chosen phase by multiplying both
cups by the same phase, and their norms are \(\sqrt{d_l}\). This
determines the other cup by the first snake. Do not identify the two
cups for a self-dual simple by fiat.

Use the invariant \((t_{la}^{r}\otimes1)\bar R_r/\sqrt{d_r}\).
In the right tree its coefficients are \(F^{l a r^*}_0[r,l^*]\).
Moving \(l\) to the back replaces the normalized \(\bar R_l\) by
\(R_l\) with the other vertex map left in place. The chart entry is
therefore \(\lambda_l F^{l a r^*}_0[r,l^*]\). This is the standard
pivotal rotation on \({\rm Hom}(1,l a r^*)\), unitary by (2) and
the cup norms. Three rotations give the identity by the pivotal
snake identities (moving all three legs is the natural double-dual
identification of a morphism out of the tensor unit).

**Signed output cup.** Keep both signs as formal copies with morphisms
and associators pulled back along the forgetful map on names.
Use \((\bar R_L,R_L)\) for the positive copy and
\((R_L,\bar R_L)\) for the negative copy. This pairs the two
ends of each physical edge by the same standard duality in either
direction. Indeed, exchanging a standard solution gives a solution
for the dual, and rephasing the two cups equally does not change
the snakes. In particular \(\lambda_{L^*}=\overline{\lambda_L}\)
by normalizing the first exchanged cup. The rotation map on a
fixed tensor is unchanged by such joint rephasing since it uses
one cap and one cup.

For an outgoing \(b_j\) in the walk the normalized path isometry
must use the **signed** output cup. On odd \(j\) this is already
\(\bar R_L\). On even \(j\) it is \(R_L=\lambda_L\bar R_{L^*}\).
Thus multiply the rotated **ket coordinates** by
\(\overline{\lambda_L}\) on every even outgoing side with stored
label \(L\), including corner 0. The inverse phase is necessary
because the basis tensor acquired \(\lambda_L\). It is a diagonal
boundary operation. Equivalently, in the chosen physical orientation
the evaluation on \(L^*\otimes L\) is \(R_L^\dagger\), while the
reversed order uses \(\bar R_L^\dagger\). With the signed cup at the
previous vertex these evaluations straighten by the snake identity.
Forgetting the signed copies in the straightened fusion path now
uses just (2). Identifying formal duals with their simple names
without this scalar can violate adjacent-face commutation, see §9.
For D14 and D28 all \(\lambda_L=1\).

The exterior registers serve only as controls. Boundary dualizations may be built
into the channel lists or implemented as separate permutations. No
tetrahedral symmetry or choice of a trivial Frobenius–Schur sign is used.

In these coordinates put \(Q=\prod_j Q_j\), \(\mathcal D^2=\sum_s d_s^2\).
On the legal subspace insert a loop by
\[
 (X_s)_{B,b}=\prod_j\overline{F^{s\, b_{j-1}\, a_j}_{B_j}
                                  [B_{j-1},b_j]},\qquad
 P=\mathcal D^{-2}\sum_s d_s X_s.                                \tag{3}
\]
Zero forbidden entries, extend by zero off \(Q\), and conjugate back
by the chart maps. This formula follows by resolving each
\(s\otimes b_j\) cut into isometries and using the inverse of (2).
With the signed invariant tensors the factor \(1/\sqrt{d_{b_j}}\)
on the vertex output cancels the edge factor \(\sqrt{d_{b_j}}\)
of the spine map (Kirillov (5.1)). The resulting open vertices
are exactly the splitting isometries by the preceding snake.
Equivalently
cut the annulus at one side and compose isometries along the fusion
path, then identify the two cut indices. For fixed incoming and
outgoing labels these paths are orthonormal by \(t^\dagger t=1\).
The loop acts on no exterior label.

**Compute the readout.** First test the six \(Q_j\)'s reversibly.
For \(j=0,1,2,3\), let \(h=b_5,\ b=a_0\) on the first step and
otherwise the merged label on \(b_{j-1}\), \(c=a_{j+1},z=b_{j+1}\).
Replace \(e=b_j\) by the right channel \(f\) of \(F^{hbc}_z\).
The recorded \(bc\to f\) branch belongs to the past fusion tree.
After these four unitary changes the active digon has
\[
 b=b_3,\quad c=a_5,\quad e=b_4,\quad h=b_5 .
\]
One last recoupling \(F^{hbc}_h\) on \(e\) leaves the tail \(f\)
and a tadpole loop \(h\). Test \(f=0\) and project \(h\) onto
\(\xi=\sum_h d_h|h\rangle/\mathcal D\). In a binary register the
line test is a state rotation taking \(\xi\) to the all-zero word,
followed by single-digit tests. One can instead test the digon directly
with \(b=c^*\) and vector
\[
 \mathcal D^{-1}\sum_{h,e}d_h\,
       \overline{F^{h b c}_h[e,0]}\ |e,h\rangle .                 \tag{4}
\]
This formula retains complex phases. The unweighted column at fixed
\(h\) has norm one. There is no success on a mismatched pair in this
direct version.

**Why this works.** Inserting (3) before a change of tree or afterwards
gives the same map between legal path spaces, with identity on the
discarded branch. At two successive vertices, compare the two maps
out of the tensor product of the line \(s\) and the three local legs
\(h,b,c\). Their changes of brackets are exactly the paths of length
three and two around the pentagon. Projecting to the two cut
isometries and the final tree gives the equality componentwise.
All other cuts are identities. In particular no \(F\)-matrix on the
past branch is being dropped.

For the tadpole the disk-filling projector is zero if \(f\ne0\).
One precise way to see this is to use the spherical string-net
quotient of [Kirillov, 1106.6033](https://arxiv.org/abs/1106.6033),
Thm. 3.9 and the local relations in §3. The punctured disk with
one external simple \(f\) has a spine with basis
\(\bigoplus_h {\rm Hom}(h,h\otimes f)\). Cut it radially, resolve
the one cut object into simples, and collapse all disk trees into
their morphisms. The inverse glues the cut with the same simple
index. Independence of the decomposition follows from resolution
of the identity, or Lemma 5.3 with fixed boundary. The small weighted
loop kills the kernel of filling and induces the identity after
filling by the sliding relation of Thm. 3.9, whose proof is local
inside the disk. The filled space is \({\rm Hom}(1,f)\) up to
orientation. For \(f=0\), strict units also give the matrix directly,
\(\mathcal D^{-2}\sum_s d_s N_{sh}^H=d_h d_H/\mathcal D^2\),
by Frobenius reciprocity. This proves the asserted orthogonal
projection without assuming real \(F\). On a fixed legal past
tree either the tail zero is absent, or **all** \(h\) occur at
tail zero. Projection therefore stays inside the recoupled legal
space. This last fact controls the output outside that space as well.

## 2. Multiplicities

Put \(N=\max N_{ab}^c\). Store one additional register at each vertex,
with digits \(0,\ldots,N-1\) in the reference chart. Now \(Q_v\)
checks valid labels and \(0\le\mu<N_{la}^r\). In (2) the row is
\((e,u,v)\) for \(ab\to e, ec\to z\), the column \((f,p,q)\)
for \(bc\to f,af\to z\). Replace every summation over a resolution
of the identity by \(\sum_{e,u}t^e_{ab,u}t^{e\dagger}_{ab,u}\).
One skeletal rotation takes input \(i\) to output \(j\) with
coefficient
\[
 \lambda_l F^{l a r^*}_0[(r,i,0),(l^*,j,0)].
\]
All units and cup slots have the unique digit 0. The previous
cup proof works with the free indices intact. In particular this
matrix can mix distinct basis vectors of a **single** legal triple.
Follow the rotations by the same signed output-cup factor as in §1.

At corner \(j\) replace the factor of (3) by
\[
 \overline{F^{s\,b_{j-1}\,a_j}_{B_j}
   [(B_{j-1},\gamma_{j-1},\mu'_j),(b_j,\mu_j,\gamma_j)]},
 \qquad 0\le\gamma_j<N_{s b_j}^{B_j}.                           \tag{5}
\]
Sum the product over the six shared cut indices, using each once.
The old and new vertex digits are in the current face chart. The
first four moves overwrite the two digits at \(j,j+1\) with the
past branch digit \(p\) and the running digit \(q\), respectively.
The fifth overwrites digits 4,5. At the end require \(f=0\),
both digits zero, and the dimension line on \(h\). Equivalently
(4) has \(e,u,v\) in place of \(e\), and right channel \((0,0,0)\).
This is generally an entangled multiplicity vector.

In the pentagon comparison every internal edge now includes its
full matrix index. After the merge the past maps on the two sides
contract to \(t^\dagger_i t_{i'}=\delta_{ii'}1\). The tadpole
argument uses only the dimension of the filled space and the
unique unit channels. In particular for old and new tadpole
digits \(\mu,\nu\) it says
\[
 \sum_{s,\gamma}d_s\overline{F^{s h f}_H
    [(H,\gamma,\nu),(h,\mu,\gamma)]}
 = [f=0]d_h d_H
\]
on admissible endpoint digits. This proves (5) and the terminal
readout in every channel, with no multiplicity-free step remaining.

The chart-corrected \(P_i\)'s are commuting orthogonal projections.
On admissible data this follows from the same local disk argument
and disjoint small loops before reduction, Thm. 3.9 above. Every
move and its inverse there act between complete legal fusion bases.
To extend by zero, decompose by the vertex tests. A face changes
only its six boundary edges and six digits. Each changed edge has
both endpoints among those vertices. Thus \(P_i\) preserves every
vertex sector and vanishes on a violation at its own vertices.
In the sector where both faces are valid the same argument applies
on their union with open fixed exterior legs. This proves commutation
on arbitrary padded data. Invalid exterior labels are simply forbidden
by their incident vertex tests.

## 3. Exact synthesis with explicit size

Let \(n\) be the rank. Define
\[
 r=\max(1,\lceil\log_2 n\rceil),\quad m=\lceil\log_2 N\rceil,\quad
 k=r+2m,\quad q=5r+2m,\quad L=nN^2,\quad C=4(q-1)+1 .
\]
Encode each bit in the low half of a ququart. Use \(3r+2m\)
shared sites per primitive cell and **\(q\) private work ququarts**
per face, one for a success bit and \(q-1\) reusable for conjunctions.
Registers with zero bits are absent. Test the low halves of all
\(12r+6m\) incident digits and zero of the \(q\) work sites at the
anchor. Low binary words exceeding the alphabet fail the vertex
guard. Test each corner by toggling the private success bit on
every admitted word in succession, testing 1, then undoing the
computation. Those predicates are disjoint. Use the oriented
labels in the predicates. The bit is always reset by uncomputation
in the circuit. The Hamiltonian tests do not perform a collapse.

Here are elementary synthesis rules. They specify finite lists
even with scalar non-real entries or different left and right labels.

* A conjunction of \(d\le q\) predicates controlling an involution
  costs at most \(C\) single-control involutions. For two controls
  start a fresh ququart at 0, swap 0 and 1 on the first, then 1 and 2
  on the second. Its digit 2 detects their conjunction. Accumulate
  the next predicate into another fresh site in the same way. Act
  once, then reverse all \(2(d-1)\) swaps. For \(d=0\) use a bare
  involution. The full gates are unitary on every spare state.
* A prescribed \(U(2)\) on one low bit takes two involutions
  with the same control. In low/high block order take
  \[
       \begin{pmatrix}0&I\\I&0\end{pmatrix},\qquad
       \begin{pmatrix}0&U\\U^\dagger&0\end{pmatrix}.
  \]
  Their product in time order acts as \(U\) on the low half.
  This avoids a determinant restriction even for arbitrary phases.
* To act on two specified \(k\)-bit words at distance \(d\), walk
  along a shortest Gray path. Swap consecutive words up to the
  penultimate word, use the preceding two involutions on the last
  pair, undo the swaps. Condition each one-bit action on all the
  other digits and the outside context. At most \(2kC\) gates
  suffice. A phase on one word uses a diagonal \(U(2)\) with
  companion phase one. If a chart has no multiplicity site, use
  a boundary bit of that triple as the target for this phase.
  Never target any exterior bit, even as workspace.
* For one \(\ell\)-dimensional block, order the input and output
  words separately. In the input list implement the matrix sending
  the ordered left column amplitudes to the ordered right ones.
  Left-eliminate under the diagonal using at most \(\ell(\ell-1)/2\)
  rotations. For entries \(x,y\) the left multiplier is
  \[
    (|x|^2+|y|^2)^{-1/2}
        \begin{pmatrix}\bar x&\bar y\\-y&x\end{pmatrix}
  \]
  when \(y\ne0\). It is unitary and clears \(y\). The triangular
  unitary left over is diagonal by successive column orthogonality.
  Implement its phases then the adjoints of the eliminations in
  reverse. Finally exchange current and desired words one output
  at a time, updating the other images after each transposition.
  Distinct outputs ensure earlier fixed images stay fixed. This
  extends the list bijection in at most \(\ell\) swaps. Unit
  blocks with displaced labels still require the permutation.

Write \(B(l)=l(l-1)/2+2l\). Take \(p=5\) recouplings including
the final digon-to-tadpole change. At most six individual cyclic
rotations are needed in total. A loose explicit bound on the
number \(g\) of primitive gates is
\[
 g\le 1+12 n^3 N C
        +6 n (2r C)B(n)
        +6n^3(2k C)B(N)
        +p n^4(2k C)B(L)
        +(2r C)B(n).                                             \tag{6}
\]
The second term counts six guards with their inverses. The third
allows three register dualizations and three signed output-cup
phases. Either can be folded into the channel lists. After the
guards rotate vertices, apply cup phases and express the boundary
in walk coordinates. The next two terms bound chart rotations and
basis changes, conditional on at most three and four fixed labels.
The final term rotates the dimension line by the same column
elimination, extended on the \(n\) legal labels. Include a last
bare \({\rm diag}(1,1,1,-1)\) on the private success site, which
is identity on the low bits, so every intermediate test has a
following gate. This accounts for the initial 1 in (6). No gate compilation
on an unspecified padded channel is required beyond these full
unitaries. There are \(A=12r+6m+q\) anchor tests, six guard tests
and \(T=2r+2m\) terminal tests. A direct digon or optimized alphabet
may replace these counts as in [D28](FLAGSHIP_D2.md).

## 4. A static pair Hamiltonian

For the simple path use \(S=3+g\) clock sites with alphabet
\(L,R,u,v\) and one owner ququart per translate of
\((0,e_1,e_2)\), with free and three role states. A face belongs
to exactly one triangle of each role. Its thresholds are \(1,3,5\).
Only the three incident triangles are used in its group. Write
\(o_\ell\) for the indicator of ownership by this face in role
\(\ell\), \(D_\ell=[L]_\ell+[v]_\ell\). The diagonal groups are
\[
 [R]_0+[L]_{S-1}
 +\sum_{j=0}^{S-2}(1-[L]_j-[R]_{j+1})^2
 +\sum_{\ell=0}^2(o_\ell-D_\ell)^2.                               \tag{7}
\]
They are single-site or pair projectors. At zero of the first
three types there is exactly one active site \(u\) or \(v\),
with \(L\)'s before and \(R\)'s after. This follows directly
from the forced complementarity of successive vacancy indicators
and the endpoint penalties. The positions in order are \(u,v\)
of successive sites, \(0\le t<M=2S\). Ownership forces a unique
owner or free site for each triangle and forbids simultaneous
claims.

For a step \(t-1\to t\) write the local endpoint words as \(a,b\).
Use the positive group
\[
 h_t=r_t^2[a]+[b]-r_t(|b\rangle\langle a|\otimes V_t+
                                |a\rangle\langle b|\otimes V_t^\dagger).
                                                                    \tag{8}
\]
It is the square of the residual \(\psi_b-r_t V_t\psi_a\).
Put \(k_0=\lceil\log_9(16M)\rceil,\ r_t=1/3\) through \(k_0\),
then 1. At a threshold take the pair \(u,{\rm free}\to v,\ell\).
Transfers are \(vR\to Lu\). These two kinds use identity labels
and zero outside the specified pair endpoints, including at a
blocked reservation. Remaining steps are \(u\to v\) with data
labels. Multiply the sum of (7), (8) and the following readout
penalties over all faces by \(J\).

A bare one-site gate is already a valid label. For a control
projection \(P_c\) and an involution \(B_x=B_x^\dagger\) on a
distinct target take \(V_t\) to be a **sum of two one-site
operators**. With local frames \(W\) initially identity and
\(\eta=(1-i)/2\), take
\[
 V_t=\eta W_c(1-2P_c)W_c^\dagger+
             i\eta W_x B_x W_x^\dagger .
\]
Update \(W_c\gets W_c(1-P_c+iP_c)\),
\(W_x\gets W_x\eta(1+iB_x)\). In the old coordinates,
\(\eta(1-2P_c+iB_x)=(1-P_c+iP_c)\eta(1+iB_x)(1-P_c+P_c B_x)\)
by the two control values. The label is unitary, and its
off-diagonal in (8) expands into two clock–data pairs. A bare
gate uses its current frame conjugate and no update. For success
\(Q_x\) use \([t]\otimes W_x(1-Q_x)W_x^\dagger\), where \([t]\)
means just the occupied level. Each intermediate guard is tested
on the final compute hop, before its uncomputation. Multiple
same-location tests commute. These rules specify every coefficient,
including the diagonal in (8) counted once per hop.

All signed vacancy and ownership differences and endpoint indicators
are conserved. For a transfer a left completion and a right waiting
indicator change oppositely, and an active arrival is before its
claim while departure retains the claim. At a reservation both
sides of the ownership equality change together, leaving every
other role indicator unchanged. This argument is on arbitrary
words. Every wrong sector costs at least \(J\) by (7) and positivity.

Per cell, the exact sites and an upper count of distinct pairs are
\[
 3r+2m+q+1+S,\qquad
 (S-1)+3+2g+A+6+T .                                             \tag{9}
\]
For the exact pair count subtract the number of bare gates and
the number of repeated clock–wire pairs in the data and test list
(each occurrence beyond the first). Equivalently replace the last
four terms \(2g+A+6+T\) by \(\sum_j|\bigcup\{\text{wires of gates
and tests at clock site }j\}|\). This counts addressed supports,
without cancelling coefficients. One can pack steps more tightly
with [D16 windows](FLAGSHIP_D.md), replacing the first summand
of the pair formula by the sum of binomial pair counts of the
windows, as in D28.

## 5. Exact pullback and the data inequality

In the correct sector let \(\sigma_i\) be each face's position.
The legal configurations are precisely those in which no two
participants claim the same triangle. Each nonroot can retreat,
so they form a connected graph. Put
\[
 w_t=\prod_{j=1}^t r_j,\quad z_t=w_t^2,\qquad
 |\Omega\rangle=Z^{-1/2}\sum_{\sigma\ {\rm legal}}
        \Big(\prod_i w_{\sigma_i}\Big)|\sigma,{\rm owners}(\sigma)\rangle ,
 \quad Z=\sum_{\sigma\ {\rm legal}}\prod_i z_{\sigma_i}.
\]
Use the ordered product of the physical labels from root through
the local position on each face. Simultaneous data operations
commute. Indeed two centres sharing a vertex are nearest neighbours
and share a triangle. The four centres using an edge form a rhombus,
and the only non-neighbour pair uses it as exterior at both faces.
All exterior frames, predicates and readouts are diagonal in its
physical basis. A moving face acts only after acquiring all claims,
and releases only with identity-labelled hops. Thus the product
\(\mathcal U\) conjugates the legal Hamiltonian in units of \(J\)
to \(\mathscr K+\sum_iY_i\), the scalar kinetics plus location
projectors times pulled-back failures. To define a unitary on the
whole lattice, condition the local product on a valid local word
and matching incidences, using identity otherwise. Schedule the
bounded-overlap supports by finitely many colours. This works
even on tori without a periodic three-colouring. The Hamiltonian
itself has primitive translation symmetry.

Let \(K_i\) project onto the anchor conditions. Enumerate the tested
corners in their readout order. For this face form data projections
\[
  L_a=1-K_i,\quad
  L_j=K_i\Big(\prod_{\text{earlier }v}Q_v\Big)(1-Q_j),\qquad
  L_f=K_i(Q-P_i).                                                \tag{10}
\]
The product in the middle multiplies a **single** \(1-Q_j\)
after the earlier successes. All these projections are mutually
orthogonal within a face. Each is bounded by the sum of actual
pulled-back failures at its displayed test. For the anchor use
\(1-\prod A_j\le\sum(1-A_j)\) for commuting single-site successes.
For the reversible guards the success projection restricted to
\(K_i\) is exactly the diagonal predicate. For the end, let
\(D_i\) be the program unitary and \(S_i\) the product of the
terminal successes. Sections 1–2 prove the **one-sided** identity
\[
 S_iD_i K_i Q = D_i K_i P_i .
\]
Indeed for each fixed exterior and past tree, the terminal test
annihilates the inadmissible tail alternative or acts on the
complete \(h\)-space of a valid vacuum tail. The dimension-line
rotation is inverted before identifying the diagram. All clean
work is restored on these columns. Therefore the full pulled-back
failure is the identity on \({\rm im}\,L_f\). This argument needs
no assertion that a generic gate preserves low bits on an illegal
input, or that a terminal test alone enforces every guard. Each
actual failure separately annihilates the desired common code.

With all six guards the sum of (10) is \(1-K_iP_i\). All \(K_i\)
commute with every \(P_j,Q_v\) because any changed bit is supported
on low input and output digits, and all other shared bits are
controls. Thus for the product \(P_{\rm data}\) of the \(K_iP_i\)
\[
 1-P_{\rm data}\le\sum_{i,\alpha}L_{i\alpha}^\dagger L_{i\alpha},
 \qquad \Big\|\sum_\alpha L_{i\alpha}^\dagger L_{i\alpha}\Big\|\le1. \tag{11}
\]
If only a subset of corners is guarded but the translated subsets
cover every vertex, the sum at a face is
\(1-K_i\prod_{\rm tested} Q_v + K_i(Q-P_i)\).
The summands commute globally, and zeros force every anchor,
every vertex and then every flux. Their sum has integer spectrum,
so (11) still holds. This is the two-corner version used by D28.

The scalar kinetics has exactly the single clock zero vector above
by the edge equations and connectedness. For zero total energy
every test is reached with all other faces at root, with positive
mass. Equation (11) and the converse annihilation prove (1) with
no additional sector or work degeneracy.

## 6. Gap with no volume factor

Here is [A23 Eq. (9)](../A/FLAGSHIP_A23.md) specialized to the
orthogonal readouts in (10), including its derivation to make the
hypotheses explicit. The same proof works with a rooted tree in
place of the path when reservations truncate only a stem. Use
\(R(x,y)=\sum_{e\in[x,y]}1/z_{\rm child(e)}\) on the unique path.
Write \(T_\ell\) for the total mass at and beyond threshold
\(2\ell+1,\ \ell=0,1,2\). Set
\[
\begin{split}
 \rho&=\sum_{x\ne0}z_x,\quad
 \beta=2\sum_\ell T_\ell/(1+\rho),\quad
 h=\prod_\ell(1+\sum_{j\ne\ell}T_j),\\
 c&=\sum_x z_xR(x,0),\qquad
 G=c/(1-\beta),\qquad B=c/(1-2\rho/(1+\rho)),\\
 d_v&=\sum_x z_x(R(x,v)+1/z_v),\quad D_0=\max_{v\ {\rm tested}}d_v,\qquad
 X=hD_0,\quad Y=6(h-1)B,\\
 \Lambda&=G+X+Y+2\lceil\sqrt{XY}\rceil,\qquad
 \boxed{\displaystyle \Delta\ \ge\ J/\lceil\max(1,\Lambda)\rceil .}
                                                                    \tag{12}
\end{split}
\]
Every quantity is a finite formula in the program. Even without
test positions one may maximize over all positions. With §4's
ratios \(k_0<M\) and \(\rho\le1/8+M9^{-k_0}\le3/16\);
\(\beta\le6\rho/(1+\rho)<1\). For example \(c\le M^2\) by
monotonicity of masses, \(1/\min z_t<144M\) and
\(d_v\le(1+\rho)144 M^2\). Thus this conservative bound loses
at most a constant times \(M^2\) in inverse gap.

**Scalar gap.** Write a vector as \(\psi_\sigma=\Omega_\sigma f_\sigma\).
At fixed other clocks the allowed positions form a prefix, with
conditional masses proportional to \(z_x\) and kinetic conductance
\(z_{\rm child}\) divided by that same normalization. The conditional
variance is at most the mean squared distance from the root value.
Telescope on the path to root and use weighted Cauchy–Schwarz
to bound this by \(c\) times the conditional kinetic energy.
Truncation only reduces the required \(c\).

For rate-one single-clock heat baths, couple the conditional draws
maximally. A changed neighbour can truncate an allowed prefix at its
shared threshold. If that changes the distribution, all earlier
positions were present. The lost fraction is bounded by
\(T_\ell/(1+\rho)\) since the largest possible remaining suffix
maximizes this fraction. Multiple changes cost at most the sum
by the earliest differing obstruction. Each changed clock affects
each other role twice over its three triangles. Hence the expected
Hamming distance has derivative at most \(-(1-\beta)\) times
itself. Applied to the difference in expectations of a nonconstant
eigenfunction at two initial configurations and taking large time,
this gives resampling gap \(\ge1-\beta\). The heat-bath form is
the sum of conditional variances, proving inverse gap at most \(G\)
for \(\mathscr K\). Conditioning instead on a centre and everything
outside its six neighbours leaves at most a six-cycle of interactions.
Every column sum there is at most \(2\rho/(1+\rho)\), proving
inverse gap at most \(B\) for just the six moving groups. Fixed
outside constraints can only truncate the available prefixes.

**Reaching the tests.** Write \(A_i\) for the event that no neighbour
holds any triangle needed by the centre. With centre and outside
fixed, this has conditional probability at least \(1/h\). Send
each blocking neighbour to root. Each of three disjoint pairs
has at most one blocker. Its weighted preimages relative to a
cleared word contribute at most \(1+\sum_{j\ne\ell}T_j\).
On \(A_i\) the centre can visit all positions. Project \(f_x\)
by \(L_{i\alpha}\), telescope to the corresponding \(v\), and
include the value at \(v\) as the last term. Weighted Cauchy–Schwarz
uses inverse edge conductances and final inverse mass \(1/z_v\).
Summing over starts gives the constant \(d_v\) on the projected
kinetic and test energies. Orthogonality within the face splits
the kinetic energy and tests at a common position, so the maximum
suffices. In expectation notation,
\[
 \sum_\alpha\|A_i L_{i\alpha}\psi\|^2
       \le D_0\langle\mathscr K_i+Y_i\rangle .
\]

**Combining the estimates.** Let \(\Pi_i\) be the conditional vacuum
projection for the six neighbours. In each block,
\(\Pi_i A_i\Pi_i=p\Pi_i\) and
\(\|\Pi_i A_i(1-\Pi_i)\|\le\sqrt{p(1-p)}\) with \(p\ge1/h\).
Split \(\Pi_i A_i b\) at \(\Pi_i\), divide by \(p\) and take
block norms. This yields
\[
 \|\Pi_i b\|\le\sqrt h\|A_i b\|+
                         \sqrt{h-1}\|(1-\Pi_i)b\|.
\]
The global clock vacuum belongs to each such range. Apply this
to \(b=L_{i\alpha}\psi\), sum in the direct-sum norm, and use
the conditional gap on the second term. Data projections commute
with the scalar forms, their local sum is bounded by one, and a
kinetic group appears in just six neighbour sets. Thus with
\(u=\langle\Omega|\psi\rangle\) and \(H'=\mathscr K+\sum_iY_i\),
\[
 \big(\sum_{i,\alpha}\|L_{i\alpha}u\|^2\big)^{1/2}
            \le(\sqrt X+\sqrt Y)\langle H'\rangle^{1/2}.
\]
For a vector orthogonal to (1) in the transported frame,
\(P_{\rm data}u=0\). Apply (11) for \(\|u\|^2\) and the scalar
gap for \(\|\psi\|^2-\|u\|^2\). This proves (12) with A23's
\(a_0=W=1\) and the stated comparison to all wrong sectors.

## 7. Termwise frustration-free version

For clarity this is a **second compilation**, using the exact local
wall rules in [D17 §8](FLAGSHIP_D.md) (A64/A70). Retain all data,
work and triangles. Take \(g\ge2\) primitive gates including the
sentinel. Use three stem sites, \(g-1\) triples and one last site,
hence \(3g+1\) clock sites, \(3r+2m+q+3g+2\) total sites and
\(M=8g+1\) legal positions. Use the following rules, with no
moving frames. All rules mean unit projectors on forbidden
letters or pairs. All scalar hops are (8) divided by \(1+r_t^2\).
Use ratio \(1/b\) for the five stem edges with the least integer
\(b\ge3\) satisfying \(b^{10}\ge16M\), and 1 elsewhere. This
gives \(\rho\le3/16\) as before. For a fixed category these are
fixed coefficients and every projector has strength \(J\).

* Stem sites have \(L,R,u,v\), forbid \(R\) on the first and
  allow \(LL,Lu,Lv,uR,vR,RR\) on successors. Use the same
  owner equalities, reservation hops and transfers as in §4.
* A triple has \(p,q'\) with \(L,R,U,F\), and \(s\) with \(0,a,x,b'\).
  From last stem to first \(p\) allow \(LL,LU,LF,uR,vR,RR\)
  and hop \(vR\to LU\). On \(p,q'\) allow
  \(RR,UR,LR,FF,LU,LL\) and hop \(LR\to FF\).
  For occupied \(s\) require \(p\in\{L,F\},q'\in\{R,F\}\).
  For vacant \(s\) forbid \(F\) on either. These are two pair
  restrictions. Hop \(U0\to La\) on \(p,s\) and \(Rb'\to U0\)
  on \(q',s\).
* Between triples allow \(RR,FR,UR,LU,LL,LF\) on \(q',p_{\rm next}\)
  and hop \(UR\to LU\). Require the final \(q'=L\) exactly when
  the standalone last \(s_g\) is occupied, and hop \(U0\to La\)
  across that last pair.
* For each gate including the last, set \(A_c=1-2P_c\),
  \(C_x=(1+U_x)/2,\ D_x=(1-U_x)/2\), with \(U_x\) the target
  unitary. A bare gate uses \(A_c=-1\) without a control.
  On the occupied levels of \(s\) use two separate residuals
  \[
     \tfrac12\|x-A_ca\|^2,\qquad
     \tfrac12\|b'-C_x a-D_x x\|^2 .
  \]
  Here letters inside norms are data amplitudes. Each unscaled
  row times its adjoint is \(2I\), hence each term is a projector.
  No real gauge is needed. Read the anchor at the third stem
  \(v\), intermediate tests after gate \(j<g\) at its \(q'=U\),
  and terminal at \(s_g=b'\). Each such readout is a pair
  projector. This fork also permits controlled arbitrary one-site
  unitaries.

For a proof, temporarily drop projector normalizations, costing
at most a factor two. The local triple rules permit \(RR0,LL0\),
the eight active words
\[
 UR0,\ LRa,\ LRx,\ LRb',\ FFa,\ FFx,\ FFb',\ LU0
\]
and the spurious \(LR0\). Its flag hop connects to penalized
\(FF0\). On this block the diagonal penalties plus hop dominate
\(\left(\begin{smallmatrix}1&-1\\-1&2\end{smallmatrix}\right)\ge I/3\).
All other invalid triple words already pay one. The flag edge
is positive on the other blocks. Successive pair rules force
one active site or triple, passed units before and waiting units
after. In fact only a passed unit can precede an active one, and
a passed unit cannot be followed by a waiting one. The endpoints
exclude an all-passed or all-waiting word. Thus the sum dominates
one third the complement of all intended words with matched owners.
The legal span is invariant by direct inspection of the listed
hops, including the flag copies which cannot enter or exit the
triple until unflagged.

On it keep the tree edges \(a\to x\) with \(A_c\), \(a\to b'\)
with \(C_x+D_xA_c\). The latter is the desired controlled gate.
For their errors \(r,s'\) the two unnormalized equations give
\(\|r\|^2+\|s'-D_x r\|^2\ge(\|r\|^2+\|s'\|^2)/3\)
by \(\|D_x\|\le1\). Use only the flag edge at \(a\) to join
the two copies. Both omitted edges annihilate the tree solution
because the copies have identical transport. Thus the physical
Hamiltonian dominates the comparison by \(1/6\) and every
individual term annihilates its kernel. The exterior-only
condition holds also on the auxiliary arm \(A_c\).

For (12) enumerate the six stem positions then the eight words
per triple in displayed order with parent offsets
\((-1,0,1,1,1,4,4,3)\) relative to its first index, then \(a,x,b'\)
with offsets \((-1,0,0)\). The intermediate readout after \(j\)
is at \(8j+5\). Use the tree metric and divide the gap bound by
**six**. The addressing count is \(4g+2\) distinct clock and
owner pairs (two stem links, three owners, one entry, three per
triple, \(g-2\) joins and a final exit), plus the union of data
supports per clock site as in (9), at most \(2g+A+6+T\) more.

## 8. Gapped local equivalence

Join \(\mathcal U\) to identity gate by gate in bounded-depth
layers. After undoing it, compare to scalar kinetics with the
same charges and unconditional commuting energy
\[
 E=\sum_i(1-K_i)+\sum_v(1-Q_v)+\sum_i(Q_i-P_i)
\]
where \(Q_i\) denotes the six-corner product. In the tree version
use exact diagonal penalties for invalid local word lists and
restricted tree edges on the local clock and relevant owner.
These are bounded-support auxiliary interactions. Both endpoints
have the same kernel and a uniform gap, so the segment does too
by domination of the common orthogonal complement. No global
sector projection is a term.

Multiply all scalar edge ratios by \(\tau\) from 1 to 0. At
positive \(\tau\) masses gain \(\tau^{2\,{\rm depth}}\), normalized
threshold tail probabilities can only decrease, and so can every
descendant-to-ancestor mass ratio in \(c\). The scalar gap estimate
remains uniform. At zero, every nonroot legal position pays its
incoming diagonal and invalid configurations remain penalized.
The clock kernel is the root product with free owners. Replace
the scalar Hamiltonian by product pinning via the same segment
argument. The data constraints have precisely the embedded net
kernel. Blocking a register, or adjoining a product label system
and swapping out the valid words by a unitary extended on the
complement, gives the ordinary vertex and plaquette model with
pinned auxiliaries, again with a common-kernel comparison.
Comparison paths need not be two-body.

The spherical string-net/Turaev–Viro identification and the
category on a circle give the centre by [Kirillov](https://arxiv.org/abs/1106.6033),
Thms. 5.1, 6.4 and 7.3. In physical terms, an excitation transported
past arbitrary net labels carries a half-braiding compatible with
fusion. The path identifies the bulk order at the exact point.
This does not by itself establish stability for a specified ball
of programming errors.

## 9. Reproducibility and scope

[compiler.py](scripts/compiler.py) implements the general block
algorithm and counts for exact symbolic examples. The separate
[check_compiler.py](scripts/check_compiler.py) imports no generator.
It proves the quadrature identity on all four eigenvalue branches,
checks the symbolic Givens identity, replays the emitted ququart
gates on displaced lists and complex blocks through size six,
checks all cyclic carry-cocycle pentagons and chart cycles for
orders \(2,3,4,5,7\), and checks both word automata for \(g=2,\ldots,7\).
See [constructor log](results/r2/compiler.log),
[examples](results/r2/compiler.json), [check log](results/r2/check_compiler.log).
The arbitrary-rank and arbitrary-length conclusions are the proofs
above. This is a theorem with executable primitives and a full
specialized instance, not a universal parser for categories.

**Adverse orientation test (D32).** [check_orientation.py](scripts/check_orientation.py)
uses exact exponents modulo five for the carry cocycle
\(F(a,b,c)=\omega^{a\lfloor(b+c)/5\rfloor}\) on \(\mathbb Z_5\)
and for its vertex rephasing by \(\omega^{g(a,b)}\) with
\(g=[(a,b)=(1,4)]\). Here \(\omega=e^{2\pi i/5}\).
It checks each pentagon, then compares the two orders on the
overlapping strip of vertices \((x,b,x+b,c,x+b+c)\) and its
opposite \((c,-x-b-c,-x-b,x,-b)\) for all six orientations and
all string types. It also derives the gauge change independently
from the reference vertex and edge evaluations. For reference
triple \((l,a,r^*)\) this is \(g(l,a)+g(r,r^*)\) from the
isometry and cup, minus \(g(L,L^*)\) for the stored edge along
the walk. The line decomposition contributes two additional cut
phases of opposite sign that telescope around the face.
[Results](results/r2/orientation.log) give zero mismatches in
18,750 comparisons per gauge and all 750 gauge-law checks.
Omitting the output factor gives **9,600** order disagreements
in the rephased gauge and **210** gauge-law failures. Testing only
the original gauge would have missed this defect.

From D run each job separately, substituting its filename below.

~~~sh
. ../theory.env && /usr/bin/time -l "$AUTOTQFT_PYTHON" -B scripts/check_compiler.py
~~~

The host denies the time utility's final clockrate sysctl.
[budget.py](scripts/budget.py) records script time and Darwin RSS
independently. [FLAGSHIP_D2](FLAGSHIP_D2.md) supplies the instance,
term list and separate verification including every exterior.
[NOVELTY](NOVELTY.md) describes the search and attribution.

## 10. More general reduction and its limits

A useful strengthening clarifies what the walk proves. Suppose
\(H_0=\sum_i B_i\) consists of bounded-support local **failure
projectors** with a common kernel and known gap \(\delta>0\)
on a lattice of bounded local dimension. Assume the graph joining
overlapping supports has maximum degree \(d\) independent of
volume. No commutation of the \(B_i\) is necessary. Then a local
one- and two-site, grouped frustration-free compiler gives (1)
for its kernel with an explicit uniform gap. For a periodic fixed
list it can be taken translation invariant.

Encode local alphabets in bits and use one private test bit per
term. On valid data implement
\((1-B_i)\otimes I+B_i\otimes X\) with bit initialized to zero,
testing zero at the end. Extend the predicate to the invalid low
words by declaring them failures. This is a finite unitary
compiled by §3 with sufficient private conjunction work. Anchor
the work and low halves of the support. Pin any unused physical
registers' extra levels separately. The anchor failure and
clean-supported test failure are orthogonal. Their sum over
cells reduces each site's valid/invalid decomposition by the
chosen extension. An invalid sector pays at least one, and the
valid sector has gap \(\delta\). Thus use \(a_0=1/\min(1,\delta)\)
in (11) and multiply \(X+Y+2\lceil\sqrt{XY}\rceil\) by \(a_0\)
in (12), with \(W=1\).

For each conflict edge use one three-state owner, free or one
of its endpoints. Replace the three stem sites by \(d\) (use
one dummy for degree zero), one threshold per incidence in a
fixed local order, padding unused thresholds by scalar hops.
Use (7) with these incidences and equalize all path lengths by
idle steps. Only disjoint supports can be active. Take
\(D=\max(1,d)\), ratio \(1/(2D+2)\) through the least number
of steps with \((2D+2)^{2k}\ge 4DM\), and one thereafter.
Then \(\rho\le1/((2D+2)^2-1)+1/(4D)<1/D\).
For either global or conditional resampling use column sum
\(d\rho/(1+\rho)<1\). Both inverse gaps can use
\(G=B=c/(1-d\rho/(1+\rho))\). Clearing all neighbours to root
gives \(h=(1+\rho)^d\), and each kinetic group is counted at
most \(d\) times, so take \(Y=d(h-1)B\). The same path and
comparison proof applies unchanged with these replacements.
Finite periodic supports give a periodic order of incidences,
and each site uses only a bounded neighbourhood. This corollary
preserves the exact **kernel** with a fixed clock factor and
a lower gap bound. It does not preserve eigenvalues above the
ground space, compress unbounded degree, or prove a gap for a
source with unknown gap.
