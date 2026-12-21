# D53–55 and D61–63 · Haagerup boundaries and walls on small spins

**Main result.** On a cylinder of arbitrary circumference \(L\ge10\)
and arbitrary sufficiently separated straight rows there is a static,
finite-range Hamiltonian on a tensor product of sites of dimensions at
most four. All its summands are one-site or two-site operators. It has
an exact ground space and a proved spectral gap on the full Hilbert
space. A single positive \(J\) sets the energy scale. There are two
implementations.

| Implementation | New microscopic unit | Full gap at least | Exact logical effect |
|---|---:|---:|---|
| D53, D54, D61, real H3 input | 24 sites per shared row repeat, 9–18 per rim repeat | \(J/14\,497\,091\) | two inequivalent gapped boundaries and two inequivalent walls with identical rank-five transmission |
| D55, either input | at most 148,125 sites per padded cell | \(J/5\,193\,753\,052\,299\) | invertible H3–H2 Morita wall, also accepts D53 and D54 |

D53 or D61 replaces a row of [D14](FLAGSHIP_D.md), whose ordinary cells have
169 sites. The new row needs 98 addressed pairs per repeat. All its
data matrices belong to \(\mathbb Q(i)\). D55 is an explicit existence
construction with an expensive general change of fusion basis.
Neither satisfies the full small-cell and protected-coupling goal P.
Here R0 means an exact solution of the ground-space problem with an
analytic lower bound on the excitation gap. The excited spectrum is
not solved. The bulk is the L4 category \(Z(\mathcal H_3)\), with
\(Z(\mathcal H_2)\) on the other side of a Morita wall.

**Why two non-invertible walls?** Inverting the group matching on
one bank changes four hopping matrices in the row and the upper
bank's stub controls. Section 7.5 proves that the two resulting
bimodules \(M_\pm\) are inequivalent. Their four ordered products
are all \(M_+\oplus M_-\). Each gives the same known bulk
transmission matrix. A single marked disk distinguishes them.

Let \(u,v\) denote respectively the unit-algebra and pointed-algebra
ends, named in the native category of the region at that end. With
\(k\) shared pointed rows **between** the ends, the ground dimensions
in order \(u,v\) are
\[
 {\cal N}_{\rm same}=2^k\begin{pmatrix}6&2\\2&6\end{pmatrix},\qquad
 {\cal N}_{\rm different}=2^k\begin{pmatrix}2&6\\6&2\end{pmatrix}.
 \tag{1}
\]
Same and different refer to the input categories at the ends. A
closed sequence on a torus has dimension 12 for \(k=0\), and
\(5\,2^k\) for \(k>0\). The labelled matrices, including all zeros,
are in [channels.json](results/r4/channels.json). Section 7 derives
them by cutting and projecting the annulus. The plain dimensions in
(1) cannot by themselves recover them.

Two points of identification matter.

* In B's conventions \(1+\rho\) in H2 gives **H1**. The H2–H3 wall
  comes from \(1+g+g^2\). See [B's category identification](../B/FLAGSHIP_H3.md)
  and [Grossman–Snyder](https://arxiv.org/abs/1102.2631), Lemmas
  3.13, 3.14, 3.18 and Definition 3.19. A Morita equivalence is
  invertible. D53 and D61 implement genuinely non-invertible
  interfaces, even with identical H3 bulks.
* “Smooth” and “rough” will mean \(u,v\) only as a mnemonic for two
  distinct condensates. There is no intrinsic electric/magnetic
  naming of this kind for the Haagerup double. These are two of its
  boundaries. For doubled Fibonacci the two familiar algebra
  presentations are Morita equivalent
  ([Hu et al.](https://arxiv.org/abs/1706.03329), Fibonacci example).
  H3 provides an actual distinction.

## 1. General reduction with modules

Here is the scope of the compiler for an arbitrary input. Supply finite
unitary fusion categories with standard dualities, finite semisimple
unitary left modules at boundaries and unitary bimodules at walls.
Supply the actions **including** orthonormal multiplicity bases,
unitors, module associators and the middle interchange, with all
triangle, pentagon and adjoint identities. Use their compatible
positive pivotal/module traces, or supply the unitary pivotal Morita
contexts for the folded boundaries. Take indecomposable boundary or
wall conditions for elementary defects. Work with bounded-valence
trivalent spines, bounded plaquette size, no intersecting defects,
and bounded overlap of the resulting local supports. Use a periodic
list along each homogeneous region. Input with exact effective
arithmetic gives an effective prescription.

The source is the [Kitaev–Kong](https://arxiv.org/abs/1104.5047)
model, §§3–5, (13), (15)–(16), (31). In one orientation a module
corner has basis \({\rm Hom}(n,a\triangleright m)\). An opposite
leg uses the adjoint or the dual chart. Along a wall use left and
right attachments in alternating order, inserting unit legs as
needed. Equivalently fold to a module over
\(C\boxtimes D^{\rm rev}\) with action
\((a,b)m=a\triangleright m\triangleleft b\), where rev reverses tensor
order. A local pair of sheets in a collar suffices for this
description. Store simple labels on edges and a bounded vertex
index, with a local admissibility check \(Q_v\) at each vertex.

For clarity one algorithm for the plaquette matrix in fixed
orthonormal path bases is to insert a line \(s\) along the inside
perimeter. At each cut insert the full splitting of \(s\) acting on
that cut object into simples. Change the two adjoining brackets by
the inverse associator, retaining both multiplicity indices. On a
module segment use the corresponding action associator. When passing
an attachment on the other side use the middle interchange. Take
the product and sum shared cut indices. For a folded product of
plaquettes the sum over \(s=(a,b)\) factorizes into the two commuting
sums. For a single \(C\) plaquette use
\[
       P_p=\frac{1}{D_C}\sum_{s\in C}d_s X_s,\qquad
       D_C=\sum_{s\in C}d_s^2 .
 \tag{2}
\]
Extend by zero outside \(Q_p=\prod_{v\in p} Q_v\), including padded
labels. These instructions also specify a finite local matrix
algorithm when a more efficient gate decomposition is unavailable.

Two successive lines resolve into their simple channels with
multiplicities. Moving that resolution around the path uses the
module and mixed pentagons, giving \(X_sX_t=\sum N_{st}^a X_a\).
Reflection with the trace gives \(X_s^\dagger=X_{s^*}\). Thus (2)
is an orthogonal projection by rigidity. Disjoint small insertions
at two faces give the same answer in either order by the same
coherence on the common strip. This includes the opposite actions
in the folded description. Each changed edge has all its checked
endpoints in the patch. Admissibility is preserved there and a
violation there kills the operator. Hence the commuting proof
extends to all vertex sectors. These are the ordinary module-net
identities. For general bimodules the two original bulks need not
be corners of one Morita equivalence.

Use the failure projectors \(1-Q_v,Q_p-P_p\) and alphabet checks.
On any allowed surface with a nonempty vacuum space the source gap
is at least one, by simultaneous diagonalization. Apply
[D30, §10](THEOREM_COMPILER.md) to these **overlapping** tests.
In particular a failure \(B\) is read into a clean bit by
\((1-B)\otimes 1+B\otimes X\), with reversible guards for invalid
alphabets. The controls, conjunction work, quadrature hops, owners
and ratios of that theorem specify static contacts. Use one owner
per support conflict, and \(d\) the maximum conflict degree. With
\(D'=\max(1,d)\), path length \(M\) and ratio \(1/(2D'+2)\) for
the initial \(k\) steps until \((2D'+2)^{2k}\ge4D'M\), the
nonroot mass is at most \(1/((2D'+2)^2-1)+1/(4D')\).
This gives contraction on the whole graph and all conditional
subgraphs. Clearing neighbours costs at most
\((1+\rho_{\rm clock})^d\). The comparison in §6 below or D30 gives
a uniform full gap. Degree, synthesis size and gap constants depend
on the input and fixed geometry. This reduction also handles other
explicit commuting projector boundary presentations. A fusion graph
alone does not define the input.

## 2. The cylinder and the shared subgroup

Use the triangular lattice of face centres with positive primitive
vectors \(e_1,e_2\) at 60 degrees. Make the first coordinate periodic.
Use complete rows \(0,\ldots,H\) and all elementary triangles in
that strip. The spin graph prior to decoration is the trivalent dual.
A horizontal edge on an outer row has one triangle. Its dual is a
stub ending on the actual boundary. There is no unpaired vertex
spin at the free end. The construction also works with periodic
second coordinate and without outer rows. Take periods at least ten.
Use ordinary rows between defects, with at least two full homogeneous
rows in each region between special rows or material changes. This
sufficient spacing avoids extra local patterns. It can be fixed
independently of size.

A region has type \(0=\mathcal H_3\) or \(1=\mathcal H_2\). A change
of type between two adjacent rows implements the Morita wall.
Edge labels between faces of types \(i,j\) are the simples of the
\(ij\) corner of §3, dualized in the reverse orientation. A special
row has the same type on its two sides. The two end rows are special.
On each special row choose \(S=1\) or \(G=\langle g\rangle=\mathbb Z_3\)
at a rim. On internal special rows use \(S=G\), in H3 for D53.
Restrict **only the edges joining two centres along that row** to
\(g^h,\ h\in S\). This is enforced energetically. At each such centre
replace (2) by the average over \(S\). In particular the seam is
one shared row of dynamical degrees of freedom. Independent averages
on two separate edges of a cut would give a different model.

Use [D14](FLAGSHIP_D.md) arrows, odd vertex to even, corner 0 at
\((p,p+e_1,p+e_2)\), then counterclockwise. For corner \(j\)
write \(b_{j-1},a_j,b_j\) for entering side, incoming exterior and
outgoing side in the walk. Read the dual of the stored simple on
even \(b_j\) and odd \(a_j\). Check
\(b_{j-1}a_j\to b_j\). Here \(b_5\) points towards the neighbour
at \(p+e_1\) on the dual triangulation, \(b_2\) towards \(p-e_1\).
A bottom half face keeps \(b_5,b_0,b_1,b_2\) and corners 0,1,2.
A top half keeps \(b_2,b_3,b_4,b_5\) and corners 3,4,5.

In either homogeneous input write a label as \((x,f)=g^x\rho^f\),
\(x\bmod3,\ f=0,1\). Invertible multiplication on the left adds
to \(x\), on the right adds with sign \((-1)^f\). For two
noninvertibles the output list is \(g^{x-y}\) and all three
noninvertibles. Duality negates \(x\) only at \(f=0\). Every allowed
associator with an invertible outer leg is 1 in these transparent
gauges. Consequently insertion of \(g^r\) at a special face **adds
\(r\) to every walk colour**, keeping all flags fixed. The rule
includes both stubs of a half face. At a common stub the two
additions have opposite signs in stored coordinates. These are
commuting group actions, preserving every branching predicate.
A neighbouring ordinary plaquette uses a restricted horizontal
edge only as an exterior control. Commutation follows either by
moving the invertible line past the ordinary one or from the open
strip test below. Thus the special-row averages, the full-face
projectors and the vertex and alphabet checks give a commuting
logical model. In defining a failure off the legal patch one can
always use \(Q_p-P_p\).

## 3. A complete two-colour input

Here are constructive details so the category identification does
not rest on agreement of two fusion rings. Write
\(d=(3+\sqrt{13})/2,\ D=3+3d^2\). The two diagonal categories have
this same global dimension. Use the real H3 input in
[B's table](../B/results/r2/h3.json). In it take the two algebras
\(A_0=1,\ A_1=\bigoplus_{r\in G}g^r\) with multiplication one
on group channels. In the strict group subsector the multiplication
has isometric unit, satisfies associativity and dagger Frobenius,
and \(m m^\dagger=3\,1\) for \(A_1\). Indeed on a fixed output
there are three pairs with that sum. Both Frobenius composites
have a single matching term for each equal-sum input/output pair.
The algebras are connected. Use the corners
\({}_{A_i}\mathcal H_3{}_{A_j}\) with relative tensor product, its
isometric balanced inclusion, and both sides of a wall retained.

The off-diagonal categories have two simples, of dimensions
\(\sqrt3,\sqrt3 d\). Each of their underlying objects is one free
orbit of three colours of fixed flag. In the 11 corner each orbit
has a stabilizer \(G\), giving three choices of character per flag.
One way to see completeness is to decompose any bimodule by its
underlying H3 simple. The two group actions identify multiplicity
spaces along each orbit. Their consistency is ordinary group
composition since any associator with such an outer group leg is
trivial. A representation of the stabilizer determines exactly the
remaining data. At mixed triangles the largest vertex multiplicity
is **three**. For instance \(\rho\) acts on either two-object wall
basis by \(\left(\begin{smallmatrix}0&1\\1&3\end{smallmatrix}\right)\).
The internal end of the smaller simple is \(1+g+g^2\). Both diagonal
actions are Morita dual by the connected algebra construction.
The following computation identifies the dual with the actual H2
gauge of B.

The file [link.json](results/r4/link.json) uses IDs 0–5 in 00,
6–7 in 01, 8–9 in 10 and 10–15 in 11. In each diagonal corner
enumerate flags then colours. In 11 the **native B colour is the
negative** of the local colour. For mixed IDs the flag runs from
0 to 1. Use \(s_x=(-1)^{f_x}\) and \(q_x=s_x x_{\rm colour}\)
in 11, zero elsewhere. In the following formula
\(\omega=(-1+i\sqrt3)/2\).

For a splitting \(z\to x y\) in corners \(ik,ij,jk\), take all
underlying legal H3 triples \((a,b,c)\) of the three supports.
Use singleton supports in 00 and orbit supports elsewhere. For
\(l,m,n\) in the groups of \(i,j,k\), respectively (trivial for
0), the action on the three colours is
\[
 (a+l-s_a m,\ b+m-s_b n,\ c+l-s_c n).
\]
Keep the flags. From the lexicographically first triple of each
orbit, assign the coefficients
\[
 \omega^{q_x m+(q_y-q_z)n}/\sqrt{h},\qquad
 h=|\text{orbit}|/|\operatorname{supp} z|.
 \tag{3}
\]
Discard an orbit if two ways of arriving give different phases.
Order surviving orbits by first triple. Equation (3) expresses
intertwining of the outer actions and balancing at the middle,
using the character on the right inverse action. Disjoint orbits
are orthogonal and the \(h\) summands over each fixed output
give an isometry. The balanced projector averages the common
middle group action, so the surviving orbit isometries are complete.

Use source rows \(F^{xyz}_h[(e,i,j),(f,p,q)]\), with left path
\(xy\to e,ez\to h\) and right path \(yz\to f,xf\to h\).
Expand the left path by (3), apply the old H3 associator, and
contract the two conjugate right splittings at the first underlying
output simple of \(h\). This computes the scalar overlap since
\({\rm End}(h)=\mathbb C\). Rows and columns in the JSON are
ordered by the displayed triples lexicographically. Nonzero
fusion multiplicities are in N. Values are sparse rational
coordinates on mask monomials in the five listed radicals in
least-significant-bit order. Root choices are positive real,
with \(i\sqrt3\) in the upper half plane.

[Construction](scripts/d4_make.py) and [log](results/r4/make.log).
The 11 array agrees in all 1,431 entries with
[B's H2](../B/results/r3/h2.json) after the sign choice. Keeping
the naïve colours gives 162 disagreements. The 00 array agrees
with H3. These are the unitary orbits of
[Huang–Lin](https://arxiv.org/abs/2007.00670), §5.2. This also
exhibits the reverse group-algebra Morita construction starting
from H3.

**Independent certificate.** [check_d4.py](scripts/check_d4.py)
uses a different base ring with \(v=1/\sqrt d,\ v^4+3v^2=1\).
It works over that polynomial quotient, adjoining \(w,u,t\) with
squares \(24+12v^2,-3,3\). The H2 radical is \(wu/3\).
All tests are polynomial identities valid at the indicated roots.
It reconstructs both input corners and checks dimensions, duality,
strict units, 2,508 unitary blocks with 20,880 entries, the 16
standard cup coefficients \(1/d_x\), and 1,461,888 pentagon
coordinates across **all** colour choices. Thus one can use the
file itself independently of the choice of orbit representatives.
No verification of a new bulk centre by guessing its modular data
is involved.

## 4. Which local operator is compiled

For ordinary faces use (2) in the appropriate diagonal category.
The standard cups and signs have been checked in §3. To use a
physical digit in the chart of corner \(j\), perform
\(\lfloor j/2\rfloor\) cyclic left rotations from the incident
corner 0 or 1 chart. A single rotation of the invariant
\((x,y,z)\) has entry
\[
 F^{xyz}_{1_i}[(z^*,\mu,0),(x^*,\nu,0)],\qquad i=\mathrm{start}(x).
\]
This is the standard normalized splitting with the output line bent
by its cup, as in [compiler §§1–2](THEOREM_COMPILER.md). All signed
cup factors are one here. Of 252 rotation columns, 28 are
nonidentity. Three rotations are the identity. Even a phase cannot
in general be dropped.

In these coordinates a loop \(s\) changes the sides \(b\) to \(B\).
At corner \(j\) multiply by
\[
 \overline{F^{s\,b_{j-1}\,a_j}_{B_j}
 [(B_{j-1},\gamma_{j-1},\mu'_j),(b_j,\mu_j,\gamma_j)]}
 \tag{4}
\]
and sum the cut digits \(\gamma\). Resolve each cut of
\(s b_j\) once, so all multiplicities occur. Only the centre is
fixed when assigning the object types of a walk. For instance a
walk side can be mixed even when the inserted line is diagonal.

For a straight wall choose the horizontal side \(b_5=h\) in walk
order. If the two unlike neighbours are below, rotate the geometric
indices by 3 first, keeping the actual geometric indices for charts
and arrows. Now the ordered types of \(b_5,b_0,\ldots,b_5\) are
\(C,D',D',C,C,C,C\) on the far ends, with near end \(C\) throughout.
Use \(D'=C\) away from a change. Recouple the two consecutive
vertices at \(j,j+1\) for \(j=0,\ldots,4\). The outside labels
are \(h\), the running exterior (initially \(a_0\), then on
\(b_{j-1}\)), \(a_{j+1}\), and \(b_{j+1}\) (at the last step
this equals \(h\)). Apply the source-row matrix on ket
coordinates by its transpose. Overwrite \(b_j\) and the two
vertex digits by the right channel and its two digits. The
first digit of the pair goes to the past tree. At the end test
the tail \(b_4=1_C\), both remaining digits zero, and \(h\) on
the dimension line \(\sum_{x\in C}d_x|x\rangle/\sqrt D\).

**Proof of the full local identity.** With both end cuts, including
their multiplicity indices, still open, insert (4) at two adjoining
vertices and then merge. The other route first merges then inserts
at the remaining vertex, carrying the past digit unchanged. These
are the two sides of the pentagon with one change of basis inverted
by unitarity. [The checker](results/r4/check.log) contracts **both
routes**, allowing even arbitrary composable colours of the inserted
line. It compares 345,744 input and cut choices, including their
zero output components. Repeat this identity five times. At the
last vertex it checks all 204 allowed contractions
\[
 \sum_{s,\gamma} d_s
 \overline{F^{s h f}_{H}[(H,\gamma,\nu),(h,\mu,\gamma)]}
       = [f=1_{\mathrm{end}(h)}]\,d_h d_H.
\]
When the tail is the unit, all \(h\) of the indicated corner are
present for each allowed past tree. Hence projection onto the
dimension line stays in that recoupled legal space. If \(U\)
is the computation, \(S_f\) its final success, the result is
\(S_f U Q_p=U P_p\) on clean work, including the output off the
legal subspace. No choice of completion on illegal columns enters.
This proves equality of every matrix element for every exterior.

[Adjacent strips](results/r4/strip2.log) additionally test two
insertions in both orders with all external cut data open. To reverse
a strip \(x,b,y,c,z\) use \(c,z^*,y^*,x,b^*\), rotating the second
vertex once and the first twice. All 6,171,984 choices agree,
with 16,929,918 nonzero output comparisons. The file gives a failed
input if rotations are suppressed. This check includes homogeneous
H2 with complex entries. The last two statements are stronger
checks than commutation of just the two vacuum averages.

[check_d4_words.py](scripts/check_d4_words.py) separately fixes
every exterior. It contracts traces of (4) on the **original**
ring with cut states \((b,\gamma)\) where \(s b\to b\), compares
to the independent multiplicity of the unit in the fused external
word, and counts legal dimensions by a second recursion. Reflections
or cyclic permutations of the arguments only reindex the complete
word lists. For a pointed half face it enumerates the two internal
edges and both group stubs, fixing the first stub as orbit
representative. For a full row it joins two such arms with the
same horizontal labels. It verifies the corner translation against
\(F\) and the normalized representatives for every arm, hence the
whole operator as well as the rank, using §5. These checks use
an open tensor proof and per-word contractions, without enumerating
billions of dense matrix entries.

| Type, before changing the cyclic start | Exterior words | Zero ranks | Sum of ranks |
|---|---:|---:|---:|
| H3 facing H2 | 5,184 | 486 | 43,173 |
| H2 facing H3 | 5,184 | 486 | 43,173 |
| H3 or H2 homogeneous, each | 46,656 | 12,150 | 129,519 |
| shared \(G\) row | 46,656 | 36,207 | 11,907 |
| inverted \(G\) matching, H3 | 46,656 | 36,207 | 11,907 |
| \(G\) rim | 216 | 81 | 189 |
| unit rim | 216 | 153 | 63 |

[Word counts and legal dimensions](results/r4/words.json) cover
150,768 cases before inversion. The [extra row](results/r4/twist_words.json)
brings the total to 197,424.
The homogeneous lists cover all restrictions of external horizontal
legs to either subgroup. The pointed proof is identical in both
colours since it uses only group shifts and branching. The two rim
orientations have separate physical circuit checks.

## 5. Microscopic realization

### 5.1. The static contacts

Each edge carries two ququarts, colour then flag. Labels use levels
\(0,1,2\) and \(0,1\), respectively. D55 stores mixed labels with
colour 0 and the indicated flag, and one ququart per triangle for
the vertex digit (only 0 allowed on a multiplicity-free triple).
D53–54 need no vertex register. There are no constraints imposed
by hand on the physical tensor product.

For every centre \(p\) use a reservation site for the translate of
\((0,e_1,e_2)\) based at \(p\), with states free or a participating
role. On the top row there are only two roles and a free state.
At a bottom face role 2 is missing. Drop its ownership square and
use the same scalar single-site clock transition there without an
owner. This specifies the one boundary modification to the
three-role templates. Every nearest neighbour pair still shares
a reservation. The site allocation charges an edge to the left
end of a horizontal bond or the lower end of a sloping bond.
The top row has just the horizontal allocation.

Use the pulse coordinates of [D14 §§1–2](FLAGSHIP_D.md). A clock site
has the indicated occupied levels, plus one vacancy for an ordinary
site, two \(L,R\) for a separator. Number occupied levels consecutively
from 0. Start with three separators of two occupied levels each. Write
\(n_j\) for occupied, \(L_j,R_j\) for the two vacancy projectors and
\([t]\) for an occupied level. At a fictitious right separator one
past the clock take \(R=1\). For consecutive separators \((l,r)\)
include that last window. Set
\[
 C_p=R_0+\sum_{l,r}\left(1+\sum_{l<j<r} n_j-L_l-R_r\right)^2+
 \sum_{\ell\ {\rm present}}(o_\ell-L_\ell-[2\ell+1])^2 .
\]
Here \(o_\ell\) is the role projection at the corresponding shared
owner. Squaring sums of one-site densities gives only constants,
one-site and pair terms. For every consecutive position step
\(t-1\to t\) with local endpoint words \(a,b\), put
\[
 H=J\sum_p\left(C_p+\sum_t
  \big[r_t^2 |a\rangle\langle a|+|b\rangle\langle b|
       -r_t(|b\rangle\langle a|\otimes V_t+{\rm h.c.})\big]
       +\sum_{(t,M_x)}[t]\otimes M_x\right).
 \tag{5}
\]
Every step vanishes off its two endpoint words. At \(t=1,3,5\)
use the joint free-to-role owner change with the occupied level
change. A transfer between sites vacates the old site (to \(L\)
if a separator) and fills the next from vacancy (\(R\) if a
separator). These transitions and idle steps have \(V_t=1\).
All other data steps are between occupied levels of a single site.

Here are the coefficient rules for both constructions. A controlled
involution with control predicate \(P_c\) and target \(B_x=B_x^\dagger\)
on different wires uses \(\eta=(1-i)/2\) and frames initially \(W=I\).
Take
\[
 V_t=\eta W_c(1-2P_c)W_c^\dagger+i\eta W_xB_xW_x^\dagger,\qquad
 W_c\gets W_c(1-P_c+iP_c),\quad W_x\gets W_x\eta(1+iB_x).
\]
The two terms act on **separate** wires. The hop therefore expands
as two physical pairs and its diagonals occur once. Checking the two
values of the predicate gives the indicated logical controlled gate
in the new frames. A frame relabelling \(R\) uses \(W\gets W R^\dagger\)
at no cost. An ordinary single-wire label uses \(W_x V W_x^\dagger\)
without a frame change. A test of success \(Q_x\) uses
\(M_x=W_x(1-Q_x)W_x^\dagger\) at that position. Thus all hopping
groups are squared residuals \(\|\psi_b-r_tV_t\psi_a\|^2\) with unitary
\(V_t\). Individual pair summands can be indefinite. No pulses
are applied in time.

### 5.2. Short circuits for the non-invertible row and the two ends

Use [D14's cell](results/cell.json) and [contact matrices](results/contacts.json)
verbatim on ordinary H3 faces. At special faces use the following files.
Each coefficient entry is a rational pair \([a,b]\) for \(a+ib\).
At each data step sum the first and second pieces of \(V_t\).
Use the penalty rows directly as \(M_x\). There is one common scale
and \(r_t=1/3\) through step 4, then 1. The files give the ordered
path, all occupied levels, windows and the full three-role template.

| File | Gates | Clock sites | Positions | Sites charged | Actual pairs |
|---|---:|---:|---:|---:|---:|
| [shared row](results/r4/row3.json) | 26 | 17 | 46 | 24 | 98 |
| [inverted matching, §7.5](results/r4/row3_inverse.json) | 26 | 17 | 46 | 24 | 98 |
| [bottom G](results/r4/bottom3.json) | 15 | 11 | 29 | 18 | 56 |
| [top G](results/r4/top3.json) | 15 | 11 | 29 | 14 | 57 |
| [bottom unit](results/r4/bottom1.json) | 6 | 6 | 15 | 13 | 29 |
| [top unit](results/r4/top1.json) | 6 | 6 | 15 | 9 | 30 |

At the bottom remove the role-2 bond as in §5.1. Counts are
addressed supports, before any cancellations. An ordinary cell uses
918. In particular the shared row is cheaper than the bulk it replaces.

At position 5 anchor every present side on its clean alphabet and
require \(b_5,b_2\) to lie in \(S\), including flag zero. Convert even
sides to walk order by swapping colours 1 and 2 for flag zero.
For \(G\) subtract the colour \(h\) of \(b_5\) from each of the
other sides. A subtraction \(x\mapsto x-y\) is a frame reflection
\(x\mapsto-x\) followed by the appropriate one of three controlled
reflections of the colour alphabet, fixing level 3. Treat colour 3
as 0 on dirty controls. For a unit rim \(h=0\) already.

At corner 0, \(b_0=h a_0\). At corner 5, \(b_4=h a_5^*\). Hence
in stored exterior coordinates subtract the stored colour of \(a_0\)
from the decoded \(b_0\) and XOR its flag. Do the same with \(a_5\)
on \(b_4\). Omit a missing corner. Test all those differences zero.
For \(S=G\) test the remaining \(h\) on the uniform line
\((1,1,1,0)/\sqrt3\). These are simultaneous tip tests. The first
ones enforce just the existing corners among 0,5. Jointly they
check both endpoints of the horizontal bond owned by the centre,
or its single endpoint at a rim.

In the decoded basis the group acts on \(h\) alone by translation.
The differences are constant on every group orbit. Conjugating the
tip back therefore gives the product of the checked corner predicates
and \(|S|^{-1}\sum_{r\in S}X_{g^r}\) on valid inputs. In particular
the result acts as the intended projector on **all** legal columns,
with no leakage. With only a subset of guards there can be acceptance
on words violating some other corner. Section 6 deals with this on
the entire lattice.

[Generator](scripts/d4_row.py), [independent contact decoder](scripts/check_d4_row.py)
and [results](results/r4/rowcheck.log). The decoder reads both matrices
of each physical hop, reconstructs the false branch as the target
frame, checks the true branch and all penalties, solves the vacancy
constraints, and checks the full truth table on each target and its
controls. Each target pair of wires depends only on itself, \(h\),
and at most one stored exterior. This is a product verification
conditional on shared \(h\), including superpositions of \(h\).
There is no gate on an exterior target.

### 5.3. Two-colour compiler, with a finite contact prescription

[program.json](results/r4/program.json) and [link.json](results/r4/link.json)
are a compressed specification of the second model. The following
rules define the entries of every interaction by radicals, also for
blocks with different input and output words. We give explicit counts
to make clear the expense of this general-purpose implementation.

Use a ququart for each vertex digit as well as the edge wires in
§5.1. At every ordinary face use twelve clean private ququarts and
anchor them at 0 at position 5. One is the guard and phase target.
The others hold reversible conjunctions. Use a path entirely of
separators with two occupied levels per site. There are \(g_{\max}=148101\)
data slots (within-site transitions) after the stem. Fill unused
slots with identity labels before the terminal tests. Thus
\(M=2(3+g_{\max})=296208\) positions. In this implementation use
\(r_t=1/3\) through step 7, then 1 on **every** face. At a special
row retain §5.2's short path and replace just those ratios.
Multiplicity-free special corners have no digit operation. The
required digit zero is also checked by an incident ordinary face.
An ordinary face charges at most six edge sites, two triangle
sites, one owner, twelve work and \(3+g_{\max}\) clock sites.

A plan is selected by centre \(0,1\) and offset 0 for homogeneous,
6 for unlike neighbours above or 3 for unlike neighbours below.
In corner \(j\) of the plan the geometric corner is \(j+\mathrm{offset}\)
modulo 6. Digits in a label word are colour followed by flag.
For H2 use the **local** 11 order, before the sign translation
to B. Use walk exterior words in predicates by pulling them back
to the stored levels. No exterior edge is rewritten.

1. Convert all six sides to walk order with one controlled reflection
   per even geometric side of diagonal type. Mixed duals keep their
   digits. For \(j=0,\ldots,5\) toggle the guard bit on every listed
   seven-digit guard word (entering, exterior, leaving, digit), test
   1 after the last toggle and undo those toggles in reverse. The
   words are disjoint, so this tests all six \(Q_v\)'s including
   invalid labels and padding. The digit range is chart invariant.
2. In corner order perform the listed rotations, then the five merges
   in §4. A record is the outside word, list of input words, list of
   output words and matrix of indices into the link values. A rotation
   uses the same three label controls and acts on the digit. A merge
   uses controls in the order \(h,b,c,z\) of §4, omitting the repeated
   \(z=h\) on the last step. Its word consists of two label digits
   then the two vertex digits. Absent records mean identity on the
   relevant columns. Iteration within a list is in file order.
3. At the tip require tail colour and flag zero, both final vertex
   digits zero, the \(h\) colour on the uniform line, and flag on
   \((1,d,0,0)/\sqrt{1+d^2}\). Thus all six tests are single-wire
   projectors. The guard bit stays clean on all admitted columns.

**Expansion of a record.** A conjunction of \(a\) predicates is built
with \(a-1\) clean levels on separate scratch sites. On the first
predicate swap 0,1 of the first scratch, on the second swap 1,2.
Use level 2 of the result as the first predicate of the next such
pair. Undo in reverse after use. This costs \(4(a-1)\) single-control
involutions plus the selected action. Cache the conjunction of all
\(a=6\) or 8 outside digits throughout the record. Interior controls
then include this single match. Scratch for at most four further
predicates suffices, hence \(7+4+1=12\) private sites. For a guard
toggle the cost is \(4(7-1)+1=25\).

Let the operated word have \(b\) digits. For a monomial matrix phase
each source word by its nonzero coefficient if different from 1,
then permute to the listed outputs selected by its row. Otherwise
take the transpose as the ket matrix \(U\) in ordered lists.
For successive columns \(i\), clear entry \(j>i\) in increasing
order by the determinant-one left multiplier on rows \(i,j\)
\[
 (|x|^2+|y|^2)^{-1/2}
 \begin{pmatrix}\bar x&\bar y\\-y&x\end{pmatrix}
\]
for the current pair \(x,y\) and \(y\ne0\), using identity when
\(y=0\). The upper triangular unitary left at the end is diagonal.
Implement its phases on the input words, then adjoints of the
rotations in reverse elimination order, then the input-to-output
list permutation. In this dense case count every phase and every
rotation, padding trivial operations. To realize a list permutation
take each current image to its required word by a transposition,
updating any displaced image. Already fixed targets stay fixed.

For a transposition between words, change differing digits in order,
swap along this path and reverse all but the final swap. Condition
each single-digit swap on the other digits of that step and the
cached match. For a rotation, replace the last swap by the indicated
two-level rotation in the ordered end pair. Its matrix on those
levels has form \(U=\left(\begin{smallmatrix}a&b'\\-\bar b'&\bar a\end{smallmatrix}\right)\).
Set \(z=b'/|b'|\) or 1 at zero, and
\(B=\left(\begin{smallmatrix}0&z\\\bar z&0\end{smallmatrix}\right)\).
Use \(BU\) then \(B\), two Hermitian involutions extended by identity.
A word phase \(z\) uses the scratch target with \(X\) then \(B\)
on 0,1 giving \({\rm diag}(z,\bar z)\). It costs \(4b+2\) hops.
An individual swap costs \(4(b-1)+1\), a rotation at the last
pair one more. Each is expanded by (5). The procedure uses no
runtime branching on quantum data. The finite gate lists depend
only on the input tables.

| H3 or H2 centre | Homogeneous | Other type below | Other type above |
|---|---:|---:|---:|
| H3 | 148,101 | 125,557 | 125,367 |
| H2 | 148,101 | 127,914 | 127,811 |

[Plan builder](scripts/d4_plan.py) and [independent decoder](scripts/check_d4_plan.py).
The [decoder output](results/r4/plancheck2.log) checks all six
plans against the independently read tensors, including missing
identity records, chart phases, guards, Gray permutations, algebra
of the two-reflection and quadrature steps and counts. The QR
factorization follows by the displayed elimination proof. There is
no claim of independent multiplication of hundreds of thousands
of expanded radical matrices. The upper pair count is
\((g_{\max}+2)+3+2g_{\max}+12+6+6=444332\) per ordinary cell.

## 6. Kernel and gap on the physical tensor product

Here are the specific hypotheses and bounds in the reduction. They
also explain why fast clocks at a boundary do not introduce a slow
edge mode. Use units \(J=1\) temporarily.

**Wrong sectors.** All signed differences in \(C_p\) are conserved.
On a transfer, loss or gain of an occupied level is matched by a
vacancy change at a separator or the opposite change within a window.
At a reservation both ownership and its indicator change together.
An absent role has no associated equality. The argument holds
on arbitrary words. Any nonzero charge costs at least one by integrality
and positivity. Zero charges imply exactly one ordered pulse per
face, with the other separators completed on its left and waiting on
its right, and unique consistent owners. Removing missing incidences
does not change these conclusions. An unused owner role is removed
from the alphabet.

**Transport.** Let \(\sigma_p\) be a local position, \(w_t=\prod_{j=1}^t r_j\),
\(z_t=w_t^2\). A legal configuration \(\sigma\) has no conflicting
claims. In the legal sector the kernel is exactly
\[
 {\cal U}\left(
  {1\over\sqrt{\cal Z}}\sum_\sigma \prod_p w_{\sigma_p}
                 |\sigma,\mathrm{owners}\rangle
   \ \otimes\ {\rm enc}\,{\cal G}\ \otimes |0_{\rm work}\rangle
            \right),                                             \tag{6}
\]
where \({\cal G}\) is the logical vacuum of §§2–4. The conditional
unitary \({\cal U}\) is the product of the ordered physical \(V\)'s
through each local position. Once a face acts it has every claim.
Non-neighbours can share only exterior controls, which stay diagonal
even in the physical frames. Cutting off a row removes incidences
without adding common targets. Thus simultaneous operations commute.
As in [compiler §5](THEOREM_COMPILER.md) the controlled product
extends to the full space by checking local words and incidences
and ordering finitely many colours of the bounded overlap graph.
It has bounded depth and range for a fixed implementation.

After conjugating, the kinetic form \(\mathscr K\) is scalar on data.
Every configuration can retreat to root. The unique clock zero is
the normalized sum in (6) and each test can be reached when neighbours
are at root. Let \(Y_p\) be all failures at that face pulled back
and weighted by their tested positions. The following comparison
projections \(L_{p\alpha}\) are dominated by the corresponding
pulled-back tests on data. They obey
\[
  1-P_{\rm data}\le\sum_{p,\alpha} L_{p\alpha},\qquad
  \sum_\alpha L_{p\alpha}\le W\,1 .
 \tag{7}
\]
Here \(P_{\rm data}\) includes the specified work and clean embedding.

* On ordinary D55 faces use \(1-K_p\) for dirty work, then the first
  failing \(Q_v\) with \(K_p\) and preceding successes, then
  \(K_p(Q_p-P_p)\). They are orthogonal and the last domination
  follows from the one-sided identity in §4. Invalid edge words
  fail some guard. Every vertex including on a rim has an incident
  ordinary face. Thus all digit tests are covered. The operators
  used in the **sum** are commuting alphabet, vertex and guarded
  plaquette checks. Here \(W=1\).
* On a special face use \(1-K_p\) for the side anchor and
  \(K_p(1-R_p)\) for the terminal failure. On the clean subspace
  \(R_p\) is the checked-corner projection times the orbit average
  of §5.2. It enforces those corners and agrees with \(P_p\) on
  \(Q_p\). On D55 the special guard checks labels only, with the
  zero digit enforced by the ordinary face. Each restricted edge
  constraint commutes with all other flux operations, which only
  control that edge or preserve its subgroup. The two failures
  are orthogonal. For dirty exterior words the circuit still
  preserves clean sides by the control extensions.
* For ordinary D14 use [D14 §3](FLAGSHIP_D.md), namely \(1-K_p\)
  at 5, \(K_p(1-Q_{p0})\) at 25 and \(K_p(1-R_p)\) at 450.
  On globally clean data \(R_p\le Q_{p5}\) and
  \(R_p Q_p=Q_p R_p=P_p\). Thus the final failure dominates
  \(1-Q_{p5}+Q_p-P_p\). The special tip likewise dominates its
  checked-corner failure plus \(Q_p-P_p\). Every triangle has
  exactly one horizontal edge, covered by its left centre's
  corners 0 or 5, even next to a rim. All dirty sectors pay an
  anchor and reduce this comparison by cleanliness of each side
  and exterior diagonality. Summing dominates commuting checks
  with integer spectrum and the desired zeros. Use \(W=2\).

For special faces in D55 equivalently split the lower comparison
at the tip into the checked label failure and the full legal flux
failure. On words violating untested labels or digits the second
summand is zero. This avoids any extension of a legal tensor to an
invalid multiplicity. All true readouts kill the proposed vacuum.
This proves (7) and (6) without restricting the initial Hilbert space.

**Uniform estimate.** Use a dominating path of \(M\) positions. All
shorter paths are prefixes with the same masses. Put
\[
\begin{split}
 s&=\sum_t z_t,\quad T_\ell=\sum_{t\ge2\ell+1}z_t,\quad
 R(x,y)=\sum_{\min(x,y)<j\le\max(x,y)}z_j^{-1},\\
 c&=\sum_x z_xR(x,0),\quad
 G_0=cs/(s-2\sum_\ell T_\ell),\quad B_0=cs/(2-s),\\
 h&=\prod_{\ell=0}^2(1+\sum_{i\ne\ell}T_i),\qquad
 d_v=\sum_x z_x(R(x,v)+1/z_v).
\end{split}
\]
At fixed other clocks a legal slice is a prefix. Conditional
variance relative to root is bounded by \(c\) times conditional
energy by telescoping with conductances \(z_j\). The variation of
one resampling law from truncation at role \(\ell\) is at most
\(T_\ell/s\), since extending the untruncated suffix only increases
its relative mass. A changed clock affects each other role at most
twice. Thus common rate-one resampling with maximal coupling contracts
Hamming distance at rate at least \(1-2\sum T_\ell/s>0\). Applying
this to the oscillation of an eigenfunction bounds the inverse scalar
gap by \(G_0\). On the neighbours of a fixed face with everything
else fixed there is at most a six-cycle, giving inverse gap \(B_0\)
by the same argument. Missing roles and shorter paths decrease the
column bounds. Resetting blockers to root costs a mass ratio at
most \(h\) because each incident triangle has at most one blocker.

For the event \(A_p\) of no blockers, telescope a projected vector
from any position to its readout \(v\) and include the last test.
Weighted Cauchy–Schwarz costs \(d_v\) on projected kinetic and test
energies. Orthogonal comparisons use the largest cost. Only D14's
extra corner test requires adding a second cost. With \(D_0\)
chosen below this gives
\(\sum_\alpha\|A_p L_{p\alpha}\psi\|^2\le D_0\langle\mathscr K_p+Y_p\rangle\).
For the conditional neighbour vacuum \(\Pi_p\) one has
\(\Pi_p A_p\Pi_p=q\Pi_p\) in each outside block with \(q\ge1/h\).
The cross block has norm at most \(\sqrt{q(1-q)}\), so
\(\|\Pi_p b\|\le\sqrt h\|A_p b\|+\sqrt{h-1}\|(1-\Pi_p)b\|\).
Apply this to each \(L_{p\alpha}\psi\) and sum in direct-sum norm.
Using (7), the conditional gap and at most six counts of any kinetic
group gives cost \((\sqrt X+\sqrt Y)^2\) for the component in the
global clock vacuum orthogonal to the data code, with
\(X=hD_0,\ Y=6W(h-1)B_0\). The other component costs \(G_0\).
Consequently a valid inverse gap in units of \(J\) is
\[
 \left\lceil\max\{1,G_0+X+Y+2\lceil\sqrt{XY}\rceil\}\right\rceil .
 \tag{8}
\]

* For the short family use \(M=451\), \(s=1+422/2187\).
  The maximum over **all** \(v\) is \(d_{450}=3407286\), and
  \(d_{25}=261861\). Taking \(D_0=3669147\) gives 14,497,091.
  [Independent rational check](results/r4/rowcheck.log).
* For the two-colour family use \(M=296208\), \(s-1\le 1/8+1/16\).
  Both contraction denominators are positive. Use
  \(D_0=sM/z_{M-1}\) since every inverse conductance is at most
  \(1/z_{M-1}\). Equation (8) gives at most 5,193,753,052,299.
  [Check](results/r4/plancheck2.log). For this padded code
  [D59](ECONOMY.md) also bounds the gap above by
  \(J/8\,230\,062\,572\). Neither estimate uses perturbation theory.

**Local equivalence.** Undo \({\cal U}\) in bounded-depth layers,
then interpolate to scalar kinetic groups with charges plus the
unconditional commuting logical failures and pins. The endpoints
have identical kernel and a uniform gap, so their convex combination
dominates the common complement uniformly. Reduce all scalar ratios
by a common factor from 1 to 0. Suffix probabilities and
descendant-to-ancestor mass ratios decrease, so the scalar comparison
is uniform. At zero every nonroot has its incoming diagonal. Replace
that clock Hamiltonian by product pins using the common-kernel bound.
Block the edge words and separate any padding by a local unitary.
This is the gapped-path argument of [compiler §8](THEOREM_COMPILER.md)
with the boundaries and interface present throughout. The comparison
path may use larger bounded supports. No stability radius for
programming errors is assumed or established.

## 7. Annular solution and labelled channels

All dimensions below are exact dimensions of (6). The data used
to name the central simples are the known centre restriction and
twist table of [Gannon–Schopieray–Yadav](https://arxiv.org/abs/2609.25185)
§5.1 and Theorem 5.1, also [Ritz-Zwilling et al.](https://arxiv.org/abs/2309.00343)
(43) for H3. The wall equivalence uses the **actual** bimodule in
§3. A permutation inferred solely from \(S,T\) would not establish
a braided equivalence.

### 7.1. Cutting without a wall-counting ansatz

Split the horizontal group edges on each special row into matched
stubs, one pointing into each adjacent strip, retaining one common
label. This is a basis identification before imposing the row
averages. Orient the two circles of an annulus in the same coordinate
direction, using duals when bringing a leg to the opposite bank.
At fixed boundary words the ordinary plaquettes give the following
annulus space. Let \(i,j\) be the colours at the two banks and let
\(A,B\) be the respective products of the boundary labels. Then
\[
 {\mathcal T}_{ij}(A,B)=
 \bigoplus_{X\ {\rm simple\ in}\ ij}
             {\rm Hom}(A X,X B).                               \tag{9}
\]
All products here are in the linking category. Multiple internal
changes of colour leave only the end colours in (9).

For detail, use the spherical diagram quotient with regions of
type 0 or 1 and lines labelled by a compatible corner. At first
mark every ordinary face centre by a puncture of its specified
colour. Resolving labels on the dual triangulation cuts and
collapsing each triangle tree gives exactly the legal edge and
vertex basis, with boundary stubs fixed. This is the spine argument
of [Kirillov](https://arxiv.org/abs/1106.6033), Lemma 5.3.
Here its inverse at a cut resolves the ordered tensor product of
crossing objects by \(\sum_{X,\mu}t_{X,\mu}t_{X,\mu}^\dagger=1\)
in the corner determined by the two ends of the cut. Moving a
vertex across that cut is naturality of this resolution, and
inserting or cancelling a bend uses the standard cups. Thus
colouring the punctures imposes just the indicated corner
restrictions. The normalized vertex cup cancels the square-root
edge weight on straightening, giving (4).

For filling a puncture of colour \(i\), the inverse to erasure
on the image is insertion into a region of colour \(j\) of a
small circle with inside \(i\), outside \(j\), weighted by
\(\sum_{s\in ij}d_s\,s/D\). This is the coloured version of
Kirillov's Corollary 3.5 and Theorem 3.9. To check well-definedness,
move the puncture through one line \(a:j\to k\). Resolve \(s a\)
into \(t\in ik\) on the near side of the bend. Bending the
isometries \(t\to s a\) gives maps \(t a^*\to s\), with squared
coisometry factor \(d_t/d_s\) by the spherical partial trace.
The weight \(d_s\) becomes \(d_t\). The normalized bent maps
resolve the identity on \(t a^*\) after summing \(s\) and the
multiplicity. This is precisely the small-circle prescription
on the other side. Crossings of vertices reduce to single lines
by moving the path slightly. After erasure the little contractible
circle gives \(\sum_{s\in ij}d_s^2/D=1\) in **every** corner.
Conversely erasure and reinsertion at an original puncture gives
(2). This proves the filling identification, including changes
of input type inside the strip.

Finally collapse each circle's ordered marks to one, cut radially,
and resolve the cut product by a simple \(X\). What remains is a disk
map \(A X\to X B\). In the inverse construction glue the two \(X\)
legs. Independence of cut resolution follows by the same completeness
identity, or by taking the trace in each multiplicity space on the
cut. For a semisimple category the relations moving endomorphisms
around that trace leave precisely one copy per simple. This proves
(9), including when the radial cut is a bimodule cut. On the closed
torus with no special rows, the filling argument allows all punctures
to be reintroduced in colour 0. This gives the usual rank 12.

### 7.2. Native labels and the Morita permutation

Write \(R_\rho=\rho+g\rho+g^2\rho\) as a formal sum. In **each**
native diagonal category the forgetful matrix \(U\) has rows
\[
\begin{array}{c|c|c}
 z&U(z)&\theta_z\\ \hline
 1&1&1\\
 \pi_1&1+R_\rho&1\\
 \pi_2&2\cdot1+R_\rho&1\\
 \sigma_1,\sigma_2,\sigma_3&g+g^2+R_\rho&1,\omega,\omega^2\\
 \mu_1,\ldots,\mu_6&R_\rho&\text{six distinct primitive 13th roots}.
\end{array}
\]
Use the same twist order for the \(\mu\)'s across the two tables.
Reversing the convention for a positive twist conjugates all spins.
Columns in \(U\) are \(1,g,g^2,\rho,g\rho,g^2\rho\).
The six distinct spins also follow from the nondegenerate quadratic
form on the cyclic group of order 13 modulo sign.

On a pure bank the idempotent-completed tube category is the centre,
and a tail \(A\) represents the adjoint induction \(I_i(A)\)
(Kirillov Theorems 6.4 and 8.2). Write
\(V_z(A)={\rm Hom}(U_i z,A)\).
The mixed cylindrical tubes realize
\[
 {\cal T}_{ij}(A,B)\simeq
  \bigoplus_z {\rm Hom}_{\mathbb C}(V_z(A),V_{T_{ij}z}(B)),
 \tag{10}
\]
where \(T_{ii}=1\) and \(T_{ij}\) for \(i\ne j\) is the equivalence
induced by the bimodule. Here is a direct proof in this example.

The equivalence gives coherent isomorphisms
\(c_X:X U_j(T_{ij}z)\to U_i(z)X\) on the bimodule. This is
the equality of the two central actions in
[Kitaev–Kong, §5](https://arxiv.org/abs/1104.5047) (31)–(32),
or [ENO](https://arxiv.org/abs/0909.3140), Theorem 1.1.
For a tube \(f:A X\to X B\), insert the \(X^* X\) cup to the
left of \(U_j(T_{ij}z)\), use \(c_X\), apply \(v\otimes1_X\)
for \(v\in V_z(A)\), then \(f\), then the cap. This is its map on
the indicated spaces. Stacking is composition because the two
successive cups/caps resolve on the tensor product and \(c\) is
coherent. Taking \(A=U_i z,B=U_j T_{ij}z,v=1,f=c_X^{-1}\)
gives \(d_X\,1\), nonzero. On the pure banks semisimplicity supplies
all matrix units on each simple summand of an induced tail, and
the projections to those summands. Pre- and post-composing the
nonzero map by pure tubes therefore gives every matrix unit in
(10) separately, including for simple summands of \(A,B\).
This proves surjectivity first.

The equivalence preserves dimension, unit and positive ribbon
twist. In the displayed order its only ambiguity is \(\pi_2\)
versus \(\sigma_1\). At \(A=B=1\) the mixed (9) has dimension
two by the number of mixed simples. An identity permutation in
(10) would already require \(1+1+4=6\). Therefore
\[
 T_{01}=T_{10}=P=(\pi_2\ \sigma_1)
 \tag{11}
\]
in these native labels. For all 36 pairs of simple tails on
each of the four colour pairs the dimensions agree exactly,
\[
 \sum_{X\in ij,Y}N_{A X}^Y N_{X B}^Y
   =\big[U^t T_{ij} U\big]_{AB}.
\]
This small integer identity is also checked directly from link N.
It proves injectivity in (10), and additivity finishes the general
case. In (11) the two sides use their **own** forgetful functors.
Labelling H2 through this equivalence instead would give the
identity matrix. No nontrivial braided autoequivalence of H3
is inferred.

### 7.3. Pointed holonomy, boundary branching and the shared row

For an oriented horizontal row write the stub colours as
\(h_1,\ldots,h_L\in S\). Site transformations \(r_j\) act by
\(h_j\mapsto h_j+r_j-r_{j+1}\) up to a simultaneous orientation
convention. They act transitively at fixed \(a=\sum h_j\).
Fix all but one stub to zero. The stabilizer is the constant
\(r\in S\). Taking invariants over this orbit is exactly taking
stabilizer invariants on its representative fibre. Evaluation at
the representative is the isomorphism, with inverse transport
around the orbit. In particular there is no factor growing with
circumference.

On a cut arm the local action is an open \(g^r\) line between
consecutive stubs, by (4) with an invertible line. For constant
\(r\) the endpoints join, giving the pointed tube acting on tail
\(g^a\). The group algebra has trivial associator and unit
structure maps. Thus the residual action is the ordinary
centralizer character on \(V_z(g^a)\). On the opposite bank it
is dual, as is also seen from pre- versus post-composition in
(10). For the full group write \(R_{z;(a,p)}\) for the multiplicity
of character \(g\mapsto\omega^p\) in this tail. This gives an
intermediate pointed theory \(Z({\rm Vec}_{\mathbb Z_3})\) with
nine labels. The row does not require a macroscopic strip of that
theory.

At \(a=0\), the endomorphism algebra of the unit tail is the
complex fusion algebra, by (9) and stacking. The one-dimensional
representations have \(g=1\), since \(g\rho=\rho g^{-1}\)
and the \(\rho\) eigenvalue cannot vanish there by the quadratic
fusion rule. More explicitly \(g\ne1\) on a one-dimensional
representation would force \(\rho=0\) and then \(0=1\).
There is also one two-dimensional simple block by \(U\). Left
multiplication by \(g\) on the six basis simples has two regular
orbits. Removing the two trivial one-dimensional characters
leaves each nontrivial character twice in the regular algebra,
hence once in the two-dimensional simple. For \(a=\pm1\), only
the three \(\sigma\)'s occur, once each. The tube of the tail
object itself implements a full turn by bending the central
crossing with the unit-dimension cup and cap. Thus
\(\omega^{ap}=\theta_z\), fixing the character. Choose the turn
as the positive spin. Equivalently the nonzero entries of \(R\)
are all 1 at the following positions.

| Row | Columns \((a,p)\) |
|---|---|
| \(1,\pi_1\) | \((0,0)\) each |
| \(\pi_2\) | \((0,1),(0,2)\) |
| \(\sigma_1\) | \((1,0),(2,0)\) |
| \(\sigma_2\) | \((1,1),(2,2)\) |
| \(\sigma_3\) | \((1,2),(2,1)\) |
| each \(\mu\) | none |

Folding with the same chirality on both factors reverses one
spin convention, as in [Bottini–Schäfer-Nameki](https://arxiv.org/abs/2410.19040)
(S56). That work already gives this condensation content.

At \(u\) the only holonomy is 0 and there is no character condition.
At \(v\) sum over all holonomies and retain character 0. Thus
the **vacuum** end vectors are
\[
 b_u=1+\pi_1+2\pi_2,\qquad b_v=1+\pi_1+2\sigma_1 .
 \tag{12}
\]
As full bulk-to-boundary multiplicity matrices the two answers are
\(U,\,P U\). Indeed a rim with freely multiplying subgroup stubs
is the algebra \(A_S=\bigoplus_{s\in S}s\) boundary. To see this
locally, fuse adjacent stubs by the unique label product. Averaging
insertion on the arm identifies \((xg^r,y)\) with
\((x,g^r y)\), exactly the balancing projector for relative tensor
product over \(A_S\). Unit stubs insert freely. The arm endpoints
provide the two module actions. Their compatibility is group
composition with trivial pointed associator. Thus excitations on
this rim carry \(A_S\)-bimodules, with fusion by that balancing
projector, equivalently the module-endofunctor description of
Kitaev–Kong. For \(S=1\) one forgets the central structure in the
same corner. For \(G\), the central action on the module is the
other central action by (11), followed by forgetting there.
We use the bimodule tensor convention for boundary order.
Reversing the rim dualizes the columns. The vacuum columns
reproduce the independent invariant calculation (12).

At an internal shared row there is **one** holonomy and **one**
gauge transformation acting on both banks. Constant transformations
retain equal characters in the two dual spaces. The exact
tunnelling matrix from H3 to H3 is therefore
\[
 W=R R^t=
 \begin{pmatrix}1&1\\1&1\end{pmatrix}
       \ \oplus\ 2 I_4\ \oplus\ 0_6 .
 \tag{13}
\]
In particular \(W_{11}=1\), this wall has rank five, \(\pi_2\)
can tunnel in two channels, and no \(\mu\) tunnels. There is no
inverse on the bulk sectors. A pair of isolated caps would give
an outer product of rank one. The matrix obeys \(W^2=2W\). This
is a statement about **tunnelling multiplicities**. No equivalence
of two wall categories is deduced solely from that equation.

For compact notation write \(B=[b_u,b_v]\). Independent annular
strips decompose by (10). Each shared gauge projection identifies
the two holonomies and projects the representation indices as
above. Consequently gluing is ordinary multiplication of the
resolved multiplicity matrices. Closing the sequence is the trace.
Since \(P^2=1\), \(WP=PW\), \(WB=2B\) and \(PB\) swaps the columns
of \(B\), contraction \(B^t P^\epsilon W^k B\) proves (1). Here
\(\epsilon\) is the parity of changes of material. On a closed
sequence this parity is even. Directly \({\rm tr}(W^k)=5\,2^k\)
for \(k>0\). Every allowed finite size has nonempty vacuum,
as used in §6. Multiplicities associated with several parallel
walls need not be protected against arbitrary local perturbations
if the walls are kept close together.

### 7.4. Independent cylinder calculation

[check_d4_annulus.py](scripts/check_d4_annulus.py) computes (9) with
both holonomies \(A,B\) pointed, using **only the tensor data** to
evaluate the two commuting actions, then compares their joint
character ranks to the predictions. On a basis \(X\) with
\(A X=X B\), precomposition by \(g\) changes \(X\) to \(g X\)
and postcomposition by \(h\) changes \(X\) to \(X h\). Writing
\(F(x,y,z)\) for the unique compatible scalar on these pointed
trees, the respective factors are
\[
 \overline{F(A,g,X)} F(g,A,X)\overline{F(g,X,B)},\qquad
 \overline{F(A,X,h)} F(X,B,h)\overline{F(X,h,B)} .
\]
These follow by reassociating to the incoming tube, applying the
next map and reassociating back. The script verifies both group
laws and commutation. It takes the trace of each character
projector by fixed basis elements with these phases, dividing by
nine. The resulting \(9\times9\) matrices on all four colour pairs
equal \(R^t T_{ij} R\). It also checks the 144 arbitrary-tail
dimensions, both cap choices at each end, 0 through 5 internal
rows and \(S,T\) intertwining of \(R\) in exact arithmetic.
[Results](results/r4/annuluscheck.log). This check resolves the
pointed channels even on the mixed cylinder, independently of
the proposed factorization.

### 7.5. Two inequivalent non-invertible walls with the same transmission

There is a second physical choice for the H3 row. Denote D53 by
\(M_+\) and use the [D61 template](results/r4/row3_inverse.json)
for \(M_-\). Here signs refer to **gluing**, with the materials
and the group generator fixed. Both rows use 24 sites and 98 pairs.
The following gives an observable distinction at the level of an
open patch and a fusion rule at the level of bimodule categories.
Neither follows from the matrix \(W\).

**Physical change.** Write \(\epsilon=\pm1\). Take the two walk
stub colours \(h=b_5,k=b_2\) in the coordinates of the lower bank.
The upper arm, with corners \(0,1,2\), reads
\(\epsilon h,\epsilon k\). In particular the upper ordinary faces
that control a horizontal stub read the stored colour through
\(x\mapsto\epsilon x\bmod3\), fixing the unused level. For the
negative sign conjugate **each such upper ordinary face term**
on that exterior colour by the swap \((1\ 2)\). The lower bank
reads the original wire. This prescription affects only one side
of the seam. It is not a change of basis applied to both banks.

A row insertion by \(g^r\) increments \(h,k,b_3,b_4\) by \(r\)
and \(b_0,b_1\) by \(\epsilon r\) in walk colours. The signs
agree at the two ends of every arm. The action preserves all
branchings and neighbouring ordinary projectors commute by the
same open strip identity, with the line on the upper bank
reindexed by \(r\mapsto\epsilon r\). Adjacent row actions remain
opposite translations on their common scalar stub. In §5.2
subtract \(\epsilon h\) on \(b_0,b_1\) and \(h\) on the other
three targets. The anchor and final tests are unchanged. Inside
the row the only changes are four diagonal control matrices at
steps **10, 11, 14, 16**. Each three-reflection subtraction still
advances its control frame by the same scalar \(i\). Upper exterior
controls stay diagonal. All comparisons in §6 apply with the same
constants. Either sign can occur on any separated H3 seam.

**A one-face measurement.** Put the walk exteriors in the order
\((g^a,1,1,g^b,1,1)\). The top and bottom branches imply respectively
\(\epsilon k=\epsilon h+a\) and \(h=k+b\). The local flux
projector on legal branches has rank
\[
                   [\,b+\epsilon a=0\bmod3\,].                 \tag{14}
\]
Indeed a consistent word has one free orbit in \(h\). With \(a=b=1\)
the ranks are zero for D53 and one for D61. This is a marked
disk experiment with fixed exterior legs. There is no claim that
a ground state of a closed system allows arbitrary exterior pinning.
[All word checks](results/r4/twist_words.json) give identical
*totals* for the two signs. For each sign there are 35,721 legal
columns and 107,163 nonzero matrix elements. Each nonzero equals
\(1/3\). The decoded success identifies exactly the three translates
of each column. This checks the whole kernel on the row including
all zero-rank exterior words.

**Transmission.** With \(\epsilon=-1\) the matching of the two
pointed tubes involves \(J_-(a,p)=(-a,-p)\), since the holonomy and
the generator of the stabilizer are both inverted. Write \(J_+=I\).
Every row of \(R\) is invariant under \(J_-\). Thus
\(R J_\epsilon R^t=W\) for both signs. All annulus and torus counts
in (1) and §7.3 are unchanged for mixed stacks of these walls.
The matrix itself is already the modular invariant in
[Evans–Gannon (2.4)](https://arxiv.org/abs/1006.1326).

**Which wall categories?** Put \(C=\mathcal H_3\),
\(D_g={\rm Vec}_{\mathbb Z_3}\subset C\). Let \(D_\epsilon\)
be the regular \(D_g\)-bimodule with right action twisted by the
automorphism \(r\mapsto\epsilon r\). With subscripts indicating
the two actions, the walls are
\[
 M_\epsilon={}_C C_{D_g}\boxtimes_{D_g}D_\epsilon
                   \boxtimes_{D_g}{}_{D_g}C_C .                  \tag{15}
\]
To see the identification from the microscopic gluing, fold the
two arms with the second bank reversed. Each paired stub is then
a summand of
\[
 A_\epsilon=\bigoplus_{r\in G}g^r\boxtimes g^{-\epsilon r}
                         \quad\text{in } C\boxtimes C^{\rm rev}.
\]
The minus sign dualizes the upper leg at the fold. Fusing stubs
adds their indices. A triangle move on an arm involves an outer
pointed leg, so its coefficient is one. Sliding the join across a
stub implements the simultaneous shift by \(r,\epsilon r\).
Averaging this action is exactly the separability projection
from the group multiplication, with factor \(1/3\). Thus on an
open interval the wall identifies the two representatives
\((xg^r,y)\) and \((x,g^{\epsilon r}y)\) with their ordinary
multiplication maps. More explicitly the free right module on
\((x,y)\) has summands
\((xg^r,g^{-\epsilon r}y)\). Between two such generators the
space of maps is
\[
 \bigoplus_r{\rm Hom}_C(x,x'g^r)\otimes
             {\rm Hom}_C(y,g^{-\epsilon r}y').
\]
This follows either by free-module adjunction or by fixing all
interior stubs to zero on an interval, retaining just the total
index \(r\) between the two marked ends. Concatenation adds
indices, with outer actions by reassociation in \(C\). This is
also the balanced product in (15) by the ladder description of
[Barter–Bridgeman–Jones, Propositions 10–11](https://arxiv.org/abs/1806.01279).
The algebra is separable, so every module is a summand of a free
one. No unidentified vertex action remains in this argument.

The action of \(G\) on either colour orbit is free. Each free
generator is simple and there are twelve orbits, represented by
\((g^i\rho^f,\rho^k)\), \(i\in G,\ f,k\in\{0,1\}\). The two
outside actions generate every orbit from \((1,1)\), proving
indecomposability. To test equivalence, select intrinsically the
simples \(m\) for which **both** \(\rho m\) and \(m\rho\) are
simple. These are precisely the three representatives with
\(f=k=0\), since multiplying two noninvertibles gives four summands.
On those three, \(g m g\) shifts \(i\) by \(1+\epsilon\).
It fixes zero simples for \(M_+\) and all three for \(M_-\).
This proves inequivalence as bimodules with the given actions.
In particular the distinction in (14) survives forgetting the
choice of representative of the marked generator.

**Composition.** Cancellation of the two inner regular \(C\)
factors of (15) by relative tensor product gives \({}_{D_g} C_{D_g}\)
in the middle. It is \(D_+\oplus D_-\) as a bimodule, by the two
orbits of \(g^i\) and \(g^i\rho\). Right multiplication shifts the
two orbits with opposite signs. The needed associators with two
group factors are all one, proving this decomposition with its
coherence maps. Also \(D_\epsilon\boxtimes_{D_g}D_\delta\simeq
D_{\epsilon\delta}\) by \((i,j)\mapsto i+\epsilon j\).
Associativity and distributivity give the stronger statement
\[
 \boxed{M_\epsilon\boxtimes_C M_\delta\simeq
            M_{\epsilon\delta}\oplus M_{-\epsilon\delta}
            \simeq M_+\oplus M_-.}                              \tag{16}
\]
The two summands are inequivalent even for the square of a single
wall. This is composition in the defect category. No finite-depth
operation fusing physical rows in place is assumed.

One sees the splitting already on the cut cylinder between two
seams. For pointed holonomies \(a,b\) in (9), keep a separate flag
\(t\) on the radial simple \(X=g^i\rho^t\). The condition is
\(a=(-1)^t b\). When allowed, the two tube actions translate
\(i\) by \(r\) and \((-1)^t s\), respectively, with no phases.
Character projection gives \(p=(-1)^t q\), once for each such
pair. Thus the two resolved \(9\times9\) ranks are \(I,J_-\)
and sum to \(R^t R\). Multiplying by the gluing signs at the
two external seams gives exactly the two summands of (16) in the
annular calculation. The cut flag commutes with both group actions
on this reduced strip. Its use does not assume a locally conserved
single-edge flag in a bulk plaquette.

[Constructor](scripts/d4_twist.py), [wall actions](results/r4/walls.json),
[independent checker](scripts/check_d4_twist.py) and
[contact decoder](scripts/check_d4_row.py). The checker also resolves
all \(6^3\) triples of a pair of walls by the two free balances,
finding 24 classes for each ordered choice of signs. It verifies
all 7,776 outside actions per sign pair against the two predicted
tables. The coherence argument above supplies the categorical
step beyond these integer checks.

## 8. Scope, files and replay

The Hamiltonians have exact signed vacancy and reservation integrals.
They use no expansion in \(J\). The bulk follows from the ordinary
string-net/centre identification and the path in §6. Equations
(9)–(13) give the channel counts at the exact point.
[Full centre data](https://arxiv.org/abs/2601.20012) are available
in another gauge. This work neither recomputes braided centre
symbols nor infers a new category from integer matrices. The
[priority review](NOVELTY.md) is targeted. In particular ordinary
boundary and wall nets, the condensates and the categorical
equivalence all predate this construction.

A programmable qudit array such as trapped-ion ququarts is the
intended level of description. No pulse-level platform implementation
is supplied. Translation by one cell along a wall is exact. In the
transverse direction the homogeneous rules resume after each
specified inhomogeneity. A periodic stack may be repeated. The
irrational ordinary-face entries, many programmed bonds, small gap
certificates and in particular the large Morita compiler are major
physical liabilities. The next concrete task would be a short
mixed-basis circuit replacing the padded enumeration while retaining
the checked phases and multiplicities. Even the short family still
needs a mechanism protecting D14's bulk coefficients for the strong P
criterion. No full-spectrum solution or claim to have met all three
program bars is made.

Run from D with the two B files in place. The [replay driver](scripts/replay_d4.zsh)
sources the prescribed environment and runs one job at a time with
the prescribed interpreter, bytecode disabled and Darwin time.
The independent tests do not import a construction module.

~~~sh
zsh scripts/replay_d4.zsh
zsh scripts/replay_d4.zsh rebuild
~~~

The first checks the saved tensors and contact programs. The second
also regenerates the two-colour associators and plans, six short
templates, the wall actions and the channel file. Both regenerate the exterior and
economy certificates, verify hashes before and after, and replay
the original D14 contact, disk-circuit and clock checks. See
[digests](results/r4/published.sha256) and [job logs](results/r4/replay/).
Darwin time reports a blocked final clockrate query on this host.
Each Python job also prints its own elapsed seconds and peak RSS,
and the shell verifies independent successful process exit. Two
earlier optional strip attempts hit a self-imposed 90,000-element
interning limit. Releasing temporary field tables between complete
input columns and bounding the pool resolved this without dropping
any cases.
