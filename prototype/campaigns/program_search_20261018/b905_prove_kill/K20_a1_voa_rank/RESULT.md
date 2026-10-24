STATUS: EXCLUDED (A: <=20, B: <=25)

**The full anomaly-free elementary-abelian ranks are exactly 20 for (A)
and 25 for all fourteen (B) classes.** The complete outer-image covers
bound arbitrary decorated lifts in the full automorphism groups.
The upper bounds are proved below; equality uses the inner lower bounds
supplied in Round 1. Ten B lower witnesses are independently reproduced
here; the remaining four lower bounds retain their supplied provenance.
Central completion is used only after checking the mixed anomaly.

Under the full-current reconstruction supplied by K14, **(A) has one VOA
isomorphism class and (B) has fourteen**. The 64 complementary presentations
for each fixed grading are isomorphic. The charge-40 classes split as
three, three, and eight over its three parent lattices. Explicit gradings
and affine current kernels are given below and in the certificates.

For (A), the full factor-permutation quotient has order **172,032**. For
the three E8-spectator classes of (B), its orders are **2,752,512,
196,608, and 43,008**. These are actual quotients, with a normalizer lifting
description; their elementary subgroup lifts and mixed anomalies have
not been classified. The rank bounds cover all such lifts without
requiring that classification. Rank 21 for A and rank 26 for every B class
are excluded; no KILL is constructed.

**(A): parent, current code, and automorphisms.**

The parent is `P=V_(D24+) tensor V_E8`, with

\[
 D_{24}^+=\{z\in\mathbb Z^{24}:\sum z_i\in2\mathbb Z\}
 \ \cup\ \left((1/2)^{24}+\{z\in\mathbb Z^{24}:\sum z_i\in2\mathbb Z\}\right).
\]

Use `H8=<ff,aa,cc,f0>=RM(1,3)` for the E8 glue over A1^8. Label its
eight coordinates by `F_2^3` and the sixteen D24 triples by `F_2^4`.
The four grading generators have D24 sign functions `x_0,x_1,x_2,x_3`
and E8 phase representatives `03,05,11,00`. A phase word `p` acts on
the E8 glue module `e` by `(-1)^(p dot e)`. This specifies the grading,
up to the Spin lift conjugacies proved in K14.

Put

\[
 \psi(e)=(\langle03,e\rangle,\langle05,e\rangle,
                \langle11,e\rangle,0),\qquad
 \mu(y)=\sum_{x\in\mathbb F_2^4}y_xx.
\]

The exact affine simple-current code, also the kernel of the simply
connected centers, is

\[
 C_A=\{(e,y):e\in H_8,\ |y|\equiv0\ (2),\ \mu(y)=\psi(e)\}.
 \tag{1}
\]

Its dimension is 15. An explicit generating recipe is eleven rows
`(0,y)` for a monomial basis of RM(2,4), and four rows
`(e,{0,psi(e)})`, for the displayed H8 generators; use the empty set when
`psi(e)=0`. Consequently

\[
 G=\operatorname{Inn}(V)=\mathrm{SL}_2(\mathbb C)^{24}/C_A,
 \qquad Z(G)=\mathbb F_2^{24}/C_A\cong2^9.
 \tag{2}
\]

The pointwise kernel on weight one is exactly this center, by K14.
Let `W=<e_0,e_1,e_2> in F_2^4`. The full outer quotient consists of

\[
 y\longmapsto Ny+t\quad(y\in\mathbb F_2^3),\qquad
 x\longmapsto Ax+d\quad(x\in\mathbb F_2^4),
\]

where `N in GL(3,2)`, `t in F_2^3`, `d in F_2^4`,
`A(W)=W`, and `A|_W=N^(-T)`. Thus

\[
 1\longrightarrow G\longrightarrow\operatorname{Aut}(V)
 \longrightarrow P_A\longrightarrow1,
 \qquad |P_A|=168\cdot8\cdot8\cdot16=172032.
 \tag{3}
\]

Here is why this is the actual quotient rather than just a candidate code
stabilizer. Projection of (1) onto its eight coordinates is H8, and its
shortening onto the sixteen coordinates is RM(2,4). Their permutation
groups are AGL(3,2) and AGL(4,2). The moment equation gives exactly the
displayed compatibility. Conversely these permutations lift to the parent
normalizer of K. The six shears below can correct the image of any chosen
complement without changing the action on weight one. The corrected
normalizer element therefore lifts to V. GAP independently checks the
order of the explicitly generated degree-24 permutation group.

More precisely, put `A=P^K`, let `Lambda` be the chosen complement in
`Rep(A)`, and set `N=N_Aut(P)(K)`. The full lifting description is

\[
 1\longrightarrow Z_0\longrightarrow\operatorname{Aut}(V)
 \longrightarrow (N/K)_\Lambda\longrightarrow1,
 \qquad Z_0\cong K^*\cong2^4.
 \tag{4}
\]

The intrinsic current reconstruction proves the forward lifting in (4);
simple-current extension uniqueness proves the converse. To lift a factor
permutation, choose a parent normalizer representative, compute its image
of Lambda, and correct it with the unique alternating shear returning that
image to Lambda. No assertion that (3) splits, or that involutive factor
permutations have commuting involutive lifts, is made. Those questions
are avoided by the bounds for arbitrary decorated lifts below.

**The six shears.** Label the sixteen triples of D24 fermions by
`x in F_2^4`. The parent grading has sign word `u dot x`, repeated three
times. For each pair `i < j`, let `g_ij` be the Clifford lift of the sign
word `delta(x)=x_i x_j`, also repeated three times. It has twelve negative
fermions and squares to one. Its overlap with every grading generator has
six or twelve negative fermions, so the lifts commute. Thus
`<K,g_ij>` is elementary of rank five on the parent.

Write `{k,l}={0,1,2,3}\{i,j}`. Its involution type function is

\[
 a(u,t)=4\rho(u g_{ij}^{t})\pmod2
       =t(1+u_k)(1+u_l).
\]

Indeed a Clifford sign word with `m` negative fermions contributes
`m/4 mod 2`; changing its central lift changes this by an even integer.
The parent grading itself has type zero, and the spectator contribution is
unchanged by `g_ij`. Expansion of the binary weight formula gives the
displayed polynomial. The script also checks it using a parity dynamic
program for both coset branches of D24+ and both central lifts.

The coefficient of `t u_k u_l` is one. A representative cocycle on these
three active coordinates is

\[
 \omega(x,y,z)=(-1)^{x_t(y_tz_t+y_kz_k+y_lz_l+y_kz_l)}.
\]

For a `u`-twisted module, its centralizer multiplier is
`c_u(a,b)=omega(u,a,b) omega(a,b,u)/omega(a,u,b)`.
The commutator of `g_ij` and `v in K` is consequently
`(-1)^(u_k v_l+u_l v_k)`. On the hyperbolic fusion labels it induces

\[
 (u,\chi)\longmapsto(u,\chi+B_{kl}u),
 \qquad B_{kl}=e_k^*e_l^*+e_l^*e_k^*.
\]

The six `B_kl` form a basis of the alternating forms on K. They therefore
act transitively on all 64 complementary Lagrangians. Simple-current
extension uniqueness promotes these identifications of supports to VOA
isomorphisms. This uses the same projective-centralizer formula as K19;
it is one VOA anomaly calculation, not a two-method KILL certificate.

For another charge-40 parent the same argument uses the difference of the
two toral norm residues. The spectator is unchanged and the D24 central
lift changes that difference by an even integer. Thus the shear calculation
is independent of the spectator glue, once an anomaly-free full-current
grading with the stated regular D24 action is given.

**Parent lattice glues.** Use discriminant labels `0,s,c,v` for each D
factor, encoded by `0,1,2,3`, with addition by XOR. In
`Q=D24 + D8 + D8`, the three canonical glues have generators

| Parent | Glue generators |
|---|---|
| D24+ + E8 + E8 | `(s,0,0), (0,s,0), (0,0,s)` |
| D24+ + D16+ | `(s,0,0), (0,v,v), (0,s,s)` |
| Coupled D24 D8 D8 | `(0,s,s), (s,s,0), (c,v,v)` |

Here the lattice is the inverse image of the indicated glue in `Q*`.
Every glue has order eight, so its determinant is `64/8^2=1`.
The quadratic form is `2q(x)=number of v labels mod 2`. Minimum coset
norms in D24 are `(0,6,6,1)` and in D8 are `(0,2,2,1)`.
Enumeration gives 30 maximal isotropic glues. Twenty do not enlarge the
D24 component. Under the three independent exchanges `s <-> c` and the
exchange of the D8 factors, these form exactly the three displayed orbits.
The reconstruction in K14 puts every allowed parent in this list.

**(A): the fifteen central neighbors, now explicit.**

There are precisely two neighbor lattice classes. Seven have roots
`A3^8 D4^2`, and eight have roots `A3^8 A1^8`. Their central labels are,
respectively, the nonzero vectors of W and the vectors outside W. This
follows either from the outer action above or from restriction of the
grading to `H_v=ker(v)` in K. The H_v-fixed roots already have rank 32;
nontrivial parent twisted sectors start at weight at least 3/2, so they
add no roots in any H_v-orbifold complement.

Here are concrete glues in
`A_(A3^8 A1^8)=(Z/4)^8 + F_2^8`, with

\[
 q(a,e)=\frac38\sum a_i^2+\frac14|e|\pmod1.
\]

Use `v=1` for the first class and `v=8` for the second. Bases of H_v are
`(8,4,2)` and `(4,2,1)`, respectively, in integer binary notation. Label
the eight A3 factors by the H_v characters; their representatives among
the old sixteen triples are `(0,8,4,12,2,10,6,14)` and
`(0,4,2,6,1,5,3,7)`. For an E8 glue word e let `m_v(e)` be its three
phase pairings with this H_v basis. Write `p(0)=0` and
`p(m)=1_{0}+1_m` for nonzero m.

First generate an order-512 isotropic group M by

\[
 (\mathbf1,0),\quad (2h,0)\ (h\text{ in the H8 basis}),\quad
 (2p(m_v(e)),e)\ (e\text{ in the H8 basis}).
\]

Adjoin the following three rows. Digits before the bar are modulo four;
digits after it are binary, in increasing coordinate order.

```
v=1                         v=8
21102110 | 10001000          10101010 | 10001000
21211010 | 10100000          11001100 | 10100000
32101010 | 00000000          11110000 | 11000000
```

Each resulting glue has order 4096, is isotropic, and gives determinant
`2^24/4096^2=1`. The root counts are 144 and 112, respectively. The script
enumerates all eight transverse complements in each `M*/M`, verifies all
sixteen glues, and records every generating row in
`neighbor_a_certificate.json`. Restriction of the six shears to H_v
identifies the eight complements for each v.

**(B): all compatible gradings and their isomorphism classes.**

The D24 grading always has the regular sixteen-triple action. The following
classification concerns its spectator and its central lift decorations.
An isomorphism of the resulting VOAs preserves the intrinsic full-current
reconstruction, hence gives a conjugacy of parent gradings. Conversely
conjugate gradings and the shear calculation give isomorphic VOAs. Thus
the grading classes counted here are VOA classes, conditional only on
the exhaustive reconstruction imported from K14.

For `D24+ E8^2`, write the E8 phase space in the basis
`epsilon=(03,05,11,01)`. Its even subspace is the span of the first three
basis vectors. The three representatives, with columns indexed by the
four K generators, are

| Class | First E8 map | Second E8 map | Nonzero K values of `4 rho` |
|---|---|---|---|
| Equal kernels | `(1,2,4,0)` | `(1,2,4,0)` | `6` once, `10` fourteen times |
| Distinct kernels | `(1,2,4,0)` | `(1,2,0,4)` | `8` twice, `10` thirteen times |
| Full phase spaces | `(1,2,4,8)` | `(1,2,4,8)` | `8` eight times, `10` seven times |

The integers in the map columns are binary combinations of epsilon.
Exact A1^8 fixed roots force each E8 image to be either the full even
phase space or the whole phase space: its annihilator in H8 cannot contain
a weight-four word. Type zero requires the two parity characters to
agree. In the even case the two one-dimensional kernels are equal or
distinct. In the full case the maps are isomorphisms with a common parity
functional. The phase normalizer is the stabilizer of parity in GL(4,2),
of order 1344, so these are exactly three conjugacy classes.

For these classes the full factor-permutation quotient orders are, in the
same order, `2,752,512`, `196,608`, and `43,008`. Explicitly, if the maps
are `phi_j`, the quotient is the set of D24 affine permutations and E8
coordinate permutations satisfying

\[
 M_j\phi_j=\phi_{\pi(j)}\sigma,
 \qquad \pi\in S_2,
\]

where sigma is the induced automorphism of K and each M_j preserves
phase parity. There are eight M_j extensions of any permitted map on the
even phase subspace and one for a permitted map on the full phase space.
There are independently sixteen D24 translations. Counting these gives
the displayed orders. The shear correction proves surjectivity to these
quotients just as in (A); extension orders are not inferred from them.

For `D24+ D16+`, arrange the 32 spectator fermions in eight four-blocks,
each giving a pair of level-one A1 factors. Let `S` be the eight distinct
K characters of these blocks, considered up to affine transformations.
Their XOR must vanish, exactly the type-zero condition. There are 870
such subsets of F_2^4: thirty affine hyperplanes and 840 nonaffine sets.
They form two affine orbits. Representatives are

```
S_affine    = {0,1,2,3,4,5,6,7}
S_nonaffine = {0,1,2,7,8,9,10,15}.
```

There is also a central character multiplying the lift by `-1 in Spin(32)`.
Conjugation by orientation changes in an even number of four-blocks
changes this character by the affine direction span of S. Thus the affine
configuration has two classes, represented by central characters `0` and
`8`; the nonaffine configuration has one. These are exactly three
gradings. Block permutations and those orientation changes exhaust the
normalizer: the vector representation detects the eight irreducible
four-dimensional blocks, and the D16 diagram involution does not preserve
the chosen D16+ glue. Products of four-block volume elements commute and
square to one, so no extra affine shift of these central characters is
hidden in a choice of lifts.

For the coupled parent, use four four-blocks in each D8 factor. Their
character sets are `S1,S2`, each of size four. Their XORs must agree; denote
the common value by t. Normalize each set by translation. If `t=0`, the
sets are affine planes with direction spaces U1,U2 of dimension two. If
`t!=0`, they are affine tetrahedra with direction spaces of dimension
three containing t. A tetrahedron in such a space with prescribed XOR t
is unique up to translation.

There is one remaining central character `tau`, taken modulo `U1+U2`.
The complete representatives in the certificate are

| ID | S1 | S2 | tau | t | Inner rank at least 25 established |
|---|---|---|---:|---:|---|
| 0 | `0,1,2,3` | `0,1,2,3` | 0 | 0 | yes |
| 1 | `0,1,2,3` | `0,1,2,3` | 4 | 0 | yes |
| 2 | `0,1,2,3` | `0,1,4,5` | 0 | 0 | yes |
| 3 | `0,1,2,3` | `0,1,4,5` | 8 | 0 | yes |
| 4 | `0,1,2,3` | `0,4,8,12` | 0 | 0 | yes |
| 5 | `0,2,4,7` | `0,2,4,7` | 0 | 1 | not established here |
| 6 | `0,2,4,7` | `0,2,4,7` | 8 | 1 | not established here |
| 7 | `0,2,4,7` | `0,2,8,11` | 0 | 1 | not established here |

The residual character means multiplication by `(-1)_first_D8^(u dot tau)`.
For completeness the central quotient explains why only this one remains.
Write a_i for the exponent of `-1` and b_i for the exponent of volume in
the three Spin factors. The kernel of their action on the coupled lattice
VOA is

\[
 a_0=a_1=a_2=a,\qquad b_0+b_1+b_2=a.
 \tag{5}
\]

The spectator center has dimension three; the two D24 centers occupy two
of these dimensions. D24 orientation changes remove arbitrary characters
in its `-1` direction, and translations of its sixteen triples remove
arbitrary characters in its volume direction. Modulo these directions,
the two spectator `-1` elements agree. Even orientation changes in either
set of four-blocks change the remaining tau by U1 or U2. The discriminant
glue has no nontrivial root-diagram stabilizer; only exchange of the two
D8 factors survives. Thus all conjugacies are the GL(4,2) action and
exchange of the two sets, with the stated central-character quotient.

There are 1,575 such normal forms. Their eight orbit sizes are
`35,105,315,315,280,105,105,315`, matching the table. In the plane case
`dim(U1 intersection U2)` is 2, 1, or 0, with respectively two, two, or
one central-character orbit. For tetrahedra the two direction spaces are
equal or distinct, giving two or one orbit. The script checks the Spin
center kernel, the diagram stabilizer, and all these finite orbits.

All eight gradings exist: use the products of the four-block Clifford
volume elements and the indicated central character. They commute and
square to one. The two D8 type contributions are `u dot t` and cancel.
Every nonidentity K element has D24 twisted norm contribution at least
3/2 in all four D24 discriminant cosets, so no twisted sector adds weight
one. The same argument proves exactness for the three D16 gradings.
This gives **3+3+8=14** charge-40 VOA classes.

**Affine current kernels for all fourteen charge-40 classes.**

These also specify the connected group in every case:

\[
 \operatorname{Inn}(V)=\mathrm{SL}_2(\mathbb C)^{32}/C,
 \qquad \dim C=19,\quad Z(\operatorname{Inn}(V))\cong2^{13}.
\]

The pointwise kernel is this center, using K14. Formula (4) gives the full
normalizer description for every class. The explicit finite quotient
orders for the eleven non-E8 classes are now computed below. Their
lifting extensions remain to be determined.

Here is one uniform recipe for C. Let e be a binary word on the sixteen
level-one factors and y a binary word on the sixteen level-two factors.
Specify a spectator code B with a linear vector-coset parity lambda, and
let `p_i` be the four spectator phase words of the grading. Then

\[
 C=\{(e,y):e\in B,\ |y|=\lambda(e)\pmod2,
     \ \mu(y)=(p_i\cdot e)_{i=0}^3\}.
 \tag{6}
\]

For the split E8 cases take `B=H8+H8`, lambda=0, and the displayed phase
maps. For D16+, pair the level-one coordinates as `(2b,2b+1)`. The code B
is generated by `03 xor (03 << 2b)`, `b=1,...,7`, and `aaaa`; lambda=0.
The phase word p_i has bit `2b` when the ith bit of the bth character of
S is one; add `03` if the ith bit of the central character is one.

For the coupled parent, let

\[
 d_8=\langle\mathtt{03}\mathbin{\mathrm{xor}}(\mathtt{03}\ll2b):b=1,2,3\rangle.
\]

In each eight-coordinate D8 block, discriminant representatives are
`s=aa`, `v=03`, and `c=a9`. The code B is generated by `d8` in each
block and the two rows `aaaa`, `03a9`. Set lambda=1 on `03a9` and zero
on the other seven generators. These are exactly the spectator glues
paired with D24 root or vector classes. Construct p_i from the eight
characters in `S1,S2` as for D16, and add `03` according to tau.

The scripts give hexadecimal generators of all fifteen current kernels
(one at charge 32 and fourteen at charge 40), and their orthogonal
character codes, in `current_code_certificate.json`. They verify their
dimensions, integrality, and the absence of extra weight-one currents.

**Round 2: the eleven remaining B permutation quotients.**

The exact orders are as follows. Class names and coupled IDs use the
representatives above; generators are in `outer_b_certificate.json`.

| Spectator / grading | Factor-permutation quotient order |
|---|---:|
| D16 affine, central character 0 | 2,752,512 |
| D16 affine, central character 8 | 2,752,512 |
| D16 nonaffine | 49,152 |
| Coupled 0 | 294,912 |
| Coupled 1 | 98,304 |
| Coupled 2 | 8,192 |
| Coupled 3 | 8,192 |
| Coupled 4 | 4,608 |
| Coupled 5 | 3,072 |
| Coupled 6 | 3,072 |
| Coupled 7 | 256 |

Here is an exhaustive counting and lifting description. The weight-four
words of the spectator code recover its eight coordinate pairs, and in
the coupled case its two sets of four pairs. Consequently every spectator
permutation is a block permutation followed by pair flips. In D16 the
number of flips is even. In the coupled case each set of four has even
flip parity; the two sets may be exchanged. These statements also follow
by checking the spin and vector glue generators in (6).

Write the eight character points as `S_b`, and let `u_b` be the flip of
the destination pair. For a D24 affine permutation `x -> A x + d`, the
complete code-preservation equations are

\[
 \lambda(pe)=\lambda(e),\qquad
 \psi(pe)=A\psi(e)+d\lambda(e)\quad(e\in B).
\]

On the root-code rows, these say that `A` takes each character set to
the destination set up to translation. The spin row `aaaa` says

\[
                 \sum_b u_b S_b=(A+1)\tau.
\]

In D16, `d` is free, contributing a factor 16. In the coupled case the
vector-parity-one row `03a9` determines `d` uniquely. The script enumerates
all 20,160 matrices in GL(4,2), all allowed set translations and exchanges,
and solves the flip equation exactly. It then generates each group from
generators of this base action and its flip kernel.

Every counted block permutation and even orientation change is realized
in the appropriate parent Spin group and preserves its glue. The displayed
phase equation is precisely compatibility with the grading; the D24
central lift character can be corrected by its orientation changes.
The six alternating shears then return the extension complement to itself,
as in (3)--(4). Thus these are the actual factor-permutation quotients.
This does not assert elementary or commuting lifts for their subgroups.

`scripts/outer_b.py` verifies every generator on the exact current code.
The independent GAP computation `scripts/outer_b.g` verifies all eleven
orders. It passed in instrMCPdev with peak RSS 77,234,176 bytes. The GAP
installation was used read-only.

**What has and has not been proved about the ranks.**

**Round-2 full exclusion for A.** Every elementary outer image obeys the
full bound 20. The original GAP enumeration gives respectively
1, 21, 411, and 3,679 conjugacy classes in ranks 0, 1, 2, and 3. The
rank-three bound histogram is `12:328, 13:126, 14:1004, 15:248, 16:1361,
17:464, 18:97, 19:40, 20:11`. The closure enumeration below completes
the larger ranks. The following arguments justify the bounds
in `scripts/outer_a_bounds.py`, rather than assuming split permutation lifts.

Let `F=E intersect Z(G)`, and let `X` be the image of `E intersect G` in
`SO(3)^24`. Each local projection is a binary subspace of a Klein four
group. In coordinates `(a_i,b_i)`, its quaternion-square bit and polar
commutator are

\[
 q_i=a_i+b_i+a_i b_i,\qquad
 b_i(x,y)=a_i(x)b_i(y)+b_i(x)a_i(y).
\]

The vector `q(x)` belongs to the exact kernel `C_A`. Outer commutation
identifies local projections along every factor orbit by linear
isometries, including arbitrary inner decorations. Thus `X` embeds in
one quaternion plane per orbit and its square vectors lie in the
orbit-constant part of `C_A`.

There is a further useful compression: if two columns of an allowed
square-support code agree, their local projections have the same kernel,
since the elliptic local norm vanishes only at zero. Those projections
are related by an isometry and can be represented by a single plane.
For a support code `T` on `m` resulting coordinates, the script uses

\[
 \dim X\le\min\{2\dim T,
  \min_{d\in T^\perp}(2m-|d|-(|d|\bmod2))\}.
\]

The first bound uses an information set of `T`; the second is the Witt
index of the sum of `|d|` elliptic planes, including its radical. If the
compressed support has at most eight coordinates and is doubly even,
extend it to the unique Type-II length-eight code H8. The preimage of `X`
in `SU(2)^8/H8` is elementary and includes its rank-four center. Its
embedding in E8 and the ordinary E8 rank nine give the additional bound
`dim X <= 5`.

The center and this square image must be bounded together. Set
`D=C_A^perp`, `L_Q=sum_(p in Q)(p-1)D`, and let `R` be the span of the
eight level-one square coordinates of `X`. Spectral flow by a central
word `w` gives

\[
 a(z_w)=|w_{(1)}|\pmod2,\qquad
 a(xz_w)+a(x)+a(z_w)=w_{(1)}\cdot q_{(1)}(x).
\]

Consequently

\[
 \dim F\le9-\dim\bigl(L_Q+\langle\mathbf1_{(1)}\rangle+R\bigr).
\]

The script enumerates every possible `R` in the level-one projection
of the orbit-constant current code, imposes it on the full square code,
and discards choices whose resulting projection does not span `R`.
It adds the center bound, the projective bound, and `rank Q`, and also
uses the established inner-loss bound `16+dim Z0^Q+rank Q`.

Here is a stronger bound for the kernel `Y` on the level-one projective
factors. Its level-two square words are in RM(2,4). On the 48 fermion
coordinates its sign code `P` has even parity in every three-block.
An arbitrary level-one central section contributes a linear character
`chi` on `P`; anomaly freeness says `wt(v)/4=chi(v) mod 2`.
Append four coordinates equal to `chi(v)`, and adjoin the repeated
RM(1,4) spin code, of dimension five. Their sum is direct and triply even,
of length 52. Liu's finite length-56 theorem and its full-support equality
case bound its dimension by 15, so `dim Y <= 10`. Shortening to the fixed
three-blocks and the same quadratic bounds give the additional kernel
estimates used in the script.

If `dim Y=10`, in fact `chi=0`. Otherwise `ker chi` plus the spin code
is a triply even length-48 code `S` of dimension 14 containing the all-one
word. The classification of Betsumiya--Munemasa puts `S` either in the
unique maximal dimension-14 code `RM(1,4)+D(D16+)`, or as a hyperplane
of `RM(1,4)^3`. There are five hyperplane types containing the all-one
word: on each RM component a functional is zero, a nonzero direction
functional, or an evaluation; the number of evaluation components is
even. `kernel_strictness_certificate.json` checks all five and the maximal
dimension-14 code. In every case, every vector satisfying

\[
 v\perp\langle S*S\rangle,\qquad |v\cap s|=0\pmod4\quad(s\in S)
\]

has weight zero modulo eight. A word with `chi=1` would have weight four
modulo eight and satisfy those conditions, a contradiction. Checking the
second condition on a basis is sufficient because the first condition
makes it additive modulo four. This finite radical computation uses the
stated classification theorem as an explicit input.

Now `P+delta_3 RM(1,4)` has dimension 15, so Liu's equality case makes it
`RM(1,4)^3`. The label map from each sixteen-coordinate component to the
sixteen three-block labels is affine. Since every label occurs exactly
three times, either all three maps are bijective, or one is bijective
and the other two map two-to-one onto complementary affine hyperplanes.
In the first case all coordinate characters on `P` are distinct. In the
second case the 32 characters on the two proper components are distinct
from each other and from the characters on the bijective component.
They cover all sixteen block labels. Any coordinate permutation fixing
`P` pointwise therefore fixes all block labels in either case. Simultaneous
diagonalization of the elementary block stabilizers makes this argument
apply to arbitrary decorated outer lifts. Thus

\[
 Q\text{ moves a level-two factor}\quad\Longrightarrow\quad\dim Y\le9.
\]

One equality refinement couples `Y` back to `R`. For eight fixed blocks,
the maximal dimension-five kernel with squares in H8 is, up to local
isometries, `(a_x,b_x)=(f(x),b)`, with `f` affine on `F_2^3` and `b`
constant. Its Clifford centralizer modulo H8 is itself: the equations
are `a in H8`, `b in H8`, and `b*x_j in H8`, forcing `b` constant.
The certificate verifies this centralizer directly. Uniqueness follows
by adjoining the all-one length-24 word and using the equality code
`RM(1,4)+<1_8>`: each three-block contains one coordinate of the repetition
component and a pair of RM coordinates with a common nonzero difference.
For four fixed blocks the analogous maximal kernel is the diagonal
quaternion plane and is also its own Clifford centralizer. If all moving
orbits have size at least four, saturation of these fixed and moving
bounds forces every full square word to have D24 moment zero. Therefore
`R` must lie in `ker psi=<ff>`; any other `R` loses one kernel dimension.

Finally, if `Q` fixes every level-two factor, `Z0` is an anomaly radical
for the entire group, even when level-one factors are permuted. On each
fixed level-two factor the involution twist is trivial or an inner
half-root rotation. Spectral flow by its center changes the conformal
weight by a half-integer in either case; this holds for every affine
module occurring in the full twisted module. Hence `E Z0` is anomaly-free.
Orbifolding its contained `Z0` and applying the D24+ E8 parent bound
gives rank at most 20. No such completion is used for permutations of
the level-two factors.

The parent bound itself has a direct proof in the supplied K1 dependency.
`Aut(V_D24+)=HSpin(48)`. Subgroups containing its central involution
correspond to triply even length-48 sign codes and have rank at most 15.
For a subgroup omitting that center, write `rank b=2s` for its orthogonal
projective commutator form and distinguish whether its square form is
zero on the radical. The sign-multiplicity code lengths are `48/2^s`
and `48/2^(s+1)`, respectively, with divisor `8/gcd(8,d)`. The resulting
upper rows are `(14,13,14,11,10)` and `(12,13,10,9)`, all below 15.
K14's proved E8 absorption theorem adds five even when the two projected
anomalies cancel. This proves the needed full parent bound 20 without
assuming a general Statement L at central charge 32.
For the charge-40 E8 parent, its two-factor version adds ten, including
the spectator swap. A swapping elementary image is conjugate into the
diagonal E8 times the swap, of ordinary elementary rank at most 9+1;
its projection kernel on D24+ is anomaly-free. The precise imported
product theorem and proof are archived in `inputs/K14_E8_absorption.tex`.

The original GAP search extends each elementary representative using the
involution classes of its centralizer and fuses by explicit conjugation
orbits on the 2,591 involutions of `P_A`. Every elementary overgroup is
covered by this induction. The quotient on the sixteen level-two factors
lies in AGL(4,2), of elementary rank six, with kernel of rank three;
thus `rank Q <= 9`. A frontier group of rank `q` and upper bound `b`
can safely prune all overgroups when `b+9-q <= 20`. The running search
uses this condition and keeps bounded conjugate caches below the memory
limit. This slower rank-four search has been stopped: its incomplete
frontier is not needed by the completed closure proof. No bound greater
than 20 is treated as an existence certificate.

**Complete outer-image coverage for A by closure.** The normal subgroup
`N=2^9` consists of independent translations on the three eight-coordinate
blocks: the E8 block and the two D24 halves. In the original generator
list it is generated by indices `1,2,3,4,5,6,8,9,10`. GAP verifies that
it is elementary and normal, that `|P_A/N|=336`, and that this quotient
has elementary rank three. Filtering the complete rank-zero through
rank-three subgroup lists for trivial intersection with N gives
**1, 10, 66, and 36** complement classes, respectively.

Every elementary `Q` splits as `S times K`, where `K=Q intersect N` and
`S intersect N=1`. Conjugate S to one of those 113 representatives.
Then `K <= N_S=C_N(S)`. For `H=S K`, retain its factor-orbit partition
and `L_H=sum_(h in H)(h-1)D`. Define

\[
 K^*=\{n\in N_S: n\text{ preserves every }H\text{-orbit},\quad
                         (n-1)D\subseteq L_H\}.
\]

These two conditions are subgroup conditions; the second is trivial
action on `D/L_H` and implies preservation of `L_H`. Thus K* is a binary
subspace containing K. The group `H*=S K*` has exactly the same orbits
and coinvariant space as H. All the inner bounds above depend only on
these invariants. In particular the fixed rank of Z0 is determined by
`L_H`, since fixed centers are its annihilator. Replacing H by H* can
only increase the outer rank in the corresponding envelope. This is a
bound on the original group's inner part; it does **not** assert that
H* has elementary VOA lifts.

Closure is extensive, monotone, and idempotent. For each S the search
starts at `closure(0)` and, for each unpruned closed K, closes every
one-vector extension, taking one representative per coset of K in N_S.
This reaches every closed subspace unless a certified ancestor prunes it.
An elementary overgroup in this fixed-complement search has rank at most
`qmax=min(9,rank S+dim N_S)`. If a closure has rank q and bound b, every
overgroup satisfies the inherited bound `b+qmax-q`. Branches with that
quantity at most 20 may be discarded. The special parent bound 20 can
cause such a cut only at the rank cap; its orbit condition is unchanged
by closure. The other cuts are bounds on the inner kernel itself.

The completed search checks **14,371 closed subspaces** over all 113
complements and safely prunes 1,671 of them with all their overgroups.
Every envelope is at most 20; none is unresolved. The script asserts
orbit and coinvariant preservation at every new closure. An independent
GAP audit constructs **all 14,371 concrete groups** and checks their
orders, elementary property, membership in P_A, and factor orbits.
See `outer_a_closure_certificate.json`, `outer_a_closure_audit.jsonl`, and
`outer_a_closure_gap_certificate.json`. Together with the supplied inner
rank-20 witness this proves **full rank(A)=20**.

The exact inner rank 20 for (A) is imported from K14. For the first two
E8-spectator classes of (B), the exact inner rank is 25: both gradings lie
in the product of K14's rank-15 D24+ witness and two rank-five E8 witnesses.
The supplied inner upper bound applies to all three E8-spectator classes.
For the full-phase class, the inner rank-25 lower bound is supplied by the
user but its witness is not independently reproduced here.

For each of the three D16-spectator gradings, there is an inner rank-25
lower bound. Partition its eight character points into two affine planes;
this is possible for both displayed configurations. On each group of
sixteen spectator fermions use RM(1,4). Their direct sum is a triply even
dimension-ten code containing the grading signs. Its Clifford preimage,
modulo the D16+ volume, has rank ten. Central decorations are included.
Together with the D24+ witness it gives rank 25. The local signs on each
four-block have even weight, so the transported action has no factor
permutations and is inner by the pointwise-kernel theorem.

For the five coupled plane classes, use three RM(1,4) layers on D24 and
one RM(1,4) on each D8 spectator. The Spin preimages have ranks 16,6,6;
their complete central kernel is the rank-three group (5), giving rank
25. All negative sign weights are divisible by eight, so every involution
has type zero. These groups contain the prescribed grading, including its
central decorations, and transport to inner groups on the orbifolds.
The three coupled tetrahedron classes have no rank-25 witness established
here. Thus **ten of the fourteen charge-40 classes have locally reproduced
inner rank-25 lower witnesses**. The remaining four lower bounds are
supplied by the user; the full upper bounds are proved separately below.

There is a useful full-group exclusion short of the requested result.
For (A), every anomaly-free elementary group whose outer image has rank
at most one has total rank at most 20. Indeed if rank 21 were possible,
its inner intersection would have rank 20. K14's inner-loss inequality

\[
 \dim E_0\le16+\dim(E_0\cap Z_0)
\]

would force `Z0 subset E`. Orbifolding this contained subgroup preserves
the full rank and gives a rank-21 action on the actual full-current parent
`D24+ E8`, contradicting the parent bound already used by K14. More
generally every E containing Z0 has rank at most 20. This argument never
adjoins a central involution with unchecked mixed anomaly.

Before the closure argument, the remaining charge-32 candidates had
outer rank at least two and inner rank at most 19. They are now all
excluded. No full rank theorem for the two alternative lattice neighbors
is needed by this proof.

For the three E8-spectator charge-40 classes the same argument, using
`dim E0 <=21+dim(E0 intersection Z0)` and K14's parent bound 25, excludes
rank 26 with outer rank at most one. Any remaining rank-26 candidate has
outer rank at least two; with zero central intersection it has outer rank
at least five. The new proof below supplies the same parent bound for
the D16-spectator parent, followed by a proof for the coupled parent.

**Round 2: a direct bound for the D24+ + D16+ parent.** Its full
automorphism group is `HSpin(48) x HSpin(32)`: the two root factors cannot
be exchanged, and their diagram involutions do not preserve the chosen
half-spin extensions. Its anomaly-free elementary rank is at most 25.
The product sign-code witnesses attain 25. This proof allows cancellation
of anomalies between the two factors.

Write `Z=<z1,z2>` for its center, and `d=dim(E intersect Z)`. On its
projective orthogonal image use quadratic square forms `mu_i`, with
polar rank `2s_i`, and let `epsilon_i` record whether `mu_i` is nonzero
on its polar radical. The common sign subgroup has codimension at most
the sum of `2s_i+epsilon_i`. Its real character-space multiplicities are
divisible by `d_i=2^(s_i+epsilon_i)`. These are the standard real
projective-representation divisibilities also used in the D24 proof.
Adjoin whichever of `z1,z2` are missing on this sign subgroup. This is
legitimate: `a(g z_i)+a(g)=mu_i(g)=0` there. Its full orthogonal sign
preimage is a triply even length-80 code `C`, and its dimension is the
sign-subgroup rank plus `2-d`.

For a center-free `E` this gives

\[
 \dim E\le\dim C-2+2s_1+\epsilon_1+2s_2+\epsilon_2.
\]

If `E intersect Z` is one coordinate center, its corresponding `mu_i`
vanishes on all of `E`, and only the other codimension is needed, with
`-1` replacing `-2`. For the diagonal center, `mu_1=mu_2`, so the common
codimension is just `2s+epsilon`. If both centers belong to `E`, both
forms vanish and the length-80 bound gives 25 directly.

The necessary weighted-code bounds are elementary. A multiplicity-two
block prevents equality in the length-80 bound 25, whose unique equality
code is `RM(1,4)^5` and has distinct coordinate characters; hence it
gives at most 24. With one uncompressed factor of length `n` and one
multiplicity-four factor with `b` blocks, the first projection has a
linear weight residue modulo eight. Appending four copies of that
character makes it triply even of length `n+4`. The kernel is an even
code on `b` coordinates, giving `dim C <= d8(n+4)+b-1`. For multiplicity
at least eight the second part has no anomaly, giving `d8(n)+b`.
When both multiplicities are at least two, the coefficient-two
projection is self-orthogonal, the coefficient-four kernel is even,
and coefficient-eight-or-higher coordinates are unrestricted. These
give all remaining rows.

`parent_product_bound_certificate.json` checks all 129 allowed
multiplicity/codimension cases, including the radical-complex-structure
cases. The maximum bounds for center intersection zero, a coordinate
line, the diagonal line, and the whole center are respectively
25, 25, 24, and 25. The only coding inputs are Liu's verified finite-length
bounds and equality cases at lengths at most 80. No lattice Statement L
in charge 40 is assumed. In particular all three D16-spectator B classes
now also have the inner-loss inequality `dim E0 <=21+dim(E0 intersect Z0)`;
groups containing `Z0`, and groups with outer image rank at most one,
obey the full bound 25. This does not yet cover arbitrary outer images.

The older coupled-parent file, `coupled_parent_envelope.json`, is exploratory:
1,276 necessary representation/code rows leave 202 unresolved, with a
largest envelope of 31. These values are upper estimates, not constructed
groups. The spectator-swap component is not included in that table.
Here the center is generated by the three Spin minus-one elements; all
three volume elements represent their product. If the quadratic square
forms span a space of dimension `l`, the central annihilator can be
adjoined, and a common sign subgroup can then be bounded using the
weighted triply-even code. The coefficient-one projection is doubly even
and triorthogonal, so its divided weight is quadratic. Liu's equality
code is its own product-orthogonal, which controls quadratic absorption
and the possible linear defect from coefficient-four positions. The
remaining overestimates lose information about compatible Clifford
commutators in the three factors. The following proof supplies that
compatibility. The exploratory table is superseded by
`coupled_parent_bound_certificate.json`.

**The coupled parent has full anomaly-free rank at most 25.** Write
`z_i=-1` in its three Spin factors. Equation (5) says that all three
volume elements equal `z_0 z_1 z_2`. For an elementary group in the
connected component let `mu_i` be the quadratic square forms of its
three projective orthogonal representations, and put
`nu=mu_0+mu_1+mu_2`. The square of a Spin lift has exponents `(a_i,b_i)`
with `b_i=mu_i`; membership in (5) forces **every `a_i=nu`**.

First suppose `mu_i=mu_j` for some pair. Spectral flow gives
`a(g z_i z_j)+a(g)=mu_i(g)+mu_j(g)=0`, so this type-zero central pair
is an anomaly radical and may be adjoined. Its lattice shift has vector
label v in these two factors and norm two. Its orbifold neighbor has
glue `ker(z_i z_j|glue)+<v_i+v_j>`. The three explicit glues are checked
in the certificate: the spectator pair gives `D24+ + D16+`, while either
pair involving D24 gives `D32+ + E8`. The former bound is proved above.
For D32+, the same semispin proof as for D24+ uses the length-64 bound
20; every center-omitting representation row is at most 20 as well.
E8 absorption gives the latter parent's bound 25. Orbifold transport of
the completed elementary group therefore bounds the original group by 25.

Now assume the three square forms are pairwise distinct. If
`mu_i(x)=0` and x is outside its polar radical, some orthogonal lift
anticommutes with the lift of x. Its trace is zero, so its negative
eigenspace has dimension `N_i/2`, with `N_i=48,16,16`. Its Spin square
is `(-1)^(N_i/4)=1`. Consequently

\[
 \nu(x)=0\quad\text{whenever }\mu_i(x)=0
              \text{ and }x\notin\operatorname{rad}(b_i).
\]

For a plus form of polar rank at least four, a minus form of polar rank
at least six, or a defective form of polar rank at least four, the only
quadratic polynomials satisfying this condition are 0 and mu_i. The
certificate computes the annihilator of these evaluation vectors in
every needed rank. Two extra radical coordinates suffice for arbitrary
radical dimension: each degree-two coefficient contains at most two
such coordinates, and restricting all others to zero detects it. Both
alternatives, `nu=0` and `nu=mu_i`, are retained by the finite envelope.

A real representation with plus square form of polar rank 2s requires
multiplicities divisible by `2^s`; minus and defective forms require
`2^(s+1)`. The common sign subgroup has codimension at most the sum of
`2s+epsilon` over an independent set of square forms. First adjoin their
central annihilator. If their span has dimension l, the full orthogonal
sign code C on that subgroup satisfies
`rank E <= dim C-l+codimension`. Each physical factor of C has weights
divisible by four, from `a_i=nu=0`; the total code is triply even.

Let n be the number of multiplicity-one coordinates, m the number of
compressed multiplicity-two coordinates, k the multiplicity-four count,
and f the number of remaining coordinates. The finite rows use

\[
                    \dim C\le5n/16+m/2+\max(0,k-1)+f.
\]

The coefficient-one projection A is doubly even and triorthogonal, so
`wt/4` is quadratic. Its singular rank is at most `5n/16`. At equality
its singular code is `RM(1,4)^(n/16)` by Liu; its product-orthogonal is
itself, forcing A to equal that singular code. The coefficient-two part
has even weight and length m divisible by eight. Its `wt/2` form embeds
in the hyperbolic space of dimension m. The coefficient-four part is
one linear defect and a radical of dimension k-1. A defect can increase
singular rank by at most one; if A attains its maximum, A is totally
singular and the defect gives no increase. Otherwise that increase is
absorbed by the strict loss in A. This proves the estimate, also for k=0.

One final small compatibility check is needed. When `mu_0=0`, two
distinct rank-two defective spectator forms cannot satisfy both trace
conditions. Their combined essential space has dimension at most six.
Fix one as `a*b+t`. The certificate enumerates all 64 quadratic
polynomials satisfying its trace condition and finds no distinct
defective rank-two form satisfying the reciprocal condition. The
neighbor cases and compatibility cuts leave **1,530 representation
rows**, all bounded by 25 (441 neighbor cases, 1,494 rigidity cuts,
and one incompatible defective-pair case).

For a spectator-swapping element, commutation identifies the two
spectator square forms on the connected elementary kernel. Thus
`z_1 z_2` is an anomaly radical there. Every swapping element g is also
conjugate to `g z_1 z_2` by z_1, proving the same anomaly equality on
the other coset. Adjoin this central pair and orbifold to the full
`D24+ + D16+` parent. This covers the disconnected component as well.

**B fixed-center checks.** All fourteen classes now have the inner-loss
bound `dim E0 <=21+dim(E0 intersect Z0)`, using their proved full parent
bounds. The A quaternion and fixed-block lemmas apply to their sixteen
level-two factors. On the sixteen level-one factors a recursive
projection/shortening inequality improves the bounds: for a support
code C and coordinate subset I,
`f(C)<=f(proj_I C)+f(shorten_I C)`. The recursion uses the earlier
quaternion bounds at each projection and strictly shortens the kernel.
Split E8 blocks give projective bound at most 5+5. For D16 the bound is
at most 9: its elementary preimage includes the rank-eight center inside
HSpin(32), of ordinary rank 17. The coupled spectator code has recursive
bound 10, with sharper bounds after orbit restriction.

The square-span search may saturate R by its intersection with
`L_Q+<1_level1>` without increasing the center penalty. It enumerates
subspaces of the resulting quotient. Where the fixed-block equality
refinement depends on the actual R, it instead enumerates actual square
spans. No equality conclusion is drawn from an artificially saturated R.

Complete GAP covers and these bounds exclude every elementary outer
image for **B_E8_full_phases** (5,938 Sylow conjugacy classes),
**B_coupled_4** (1,850 Sylow classes), **B_coupled_6** (752 Sylow classes),
and **B_coupled_7** (933 conjugacy classes). Their maximum bounds are 25.
The full-phase cover finished before the multi-class GAP job was stopped;
the later unfinished class is not counted. The supplied inner-rank premise
makes all four full ranks exactly 25; the explicit lower witness for
coupled class 4 is given above, while the other three lower witnesses
are not independently reproduced here. The larger B covers are treated below.

Two further refinements are used in these B checks. Let Q_D be the image
on the sixteen level-two factors. The preimage in E of `ker(Q->Q_D)`
fixes all those factors, so Z0 is an anomaly radical for that whole
subgroup, including spectator permutations. Completing it and using the
parent bound gives

\[
 \dim E\le21+\dim(E\cap Z_0)+\dim Q_D
           \le21+\dim Z_0^Q+\dim Q_D.
\]

For the level-two kernel, the self-centralizing equality test also
recognizes compressed even codes on an even number of quaternion planes.
Their total norm is hyperbolic. A maximal totally singular subspace is
Lagrangian and projects onto every local plane: otherwise its orthogonal
would contain an anisotropic vector supported on that one plane. Thus
its full Clifford centralizer has the same allowed norm code. Direct
sums with the certified H8 equality model and unrestricted planes retain
this property. Equal columns can be restored because all the equality
projections are onto. At saturation this again forces the full square
span R into the zero-moment spectator subcode. The code splits actual
R into zero-moment and nonzero-moment cases before enlarging its support.

The completed 9,565-class cover for **B_coupled_5** also now gives full
upper bound 25. The last three rank-two outer cases fixed all sixteen
level-one factors and had eight fixed level-two factors and two
four-element level-two orbits. The following finite lemma removes their
former upper envelopes of 26. These five complete covers have full-rank
upper bounds 25.

`h8_rank4_centralizer_certificate.json` exhausts rank-four quaternion
spaces whose square code lies in H8. On a four-dimensional domain each
local norm is zero, a nonzero linear form, or an anisotropic rank-two
quadratic form: 1+15+35=51 functions. The H8 condition makes their eight
coordinate values an affine map from F2^3 into this function space.
Enumerating all affine flats of dimensions at most three gives 51,
1,275, 350, and 45 flats, with 415 faithful models after imposing that
the local maps span the domain dual. Parameterizations of a flat differ
by an H8 coordinate automorphism; local maps with the same norm differ
by a local isometry. Hence this is exhaustive.

Their full Clifford centralizers have (rank, moment-span rank) equal to
(4,0), (5,0), (6,1), or (9,4), with respectively 280, 105, 15, and 15
models. In the last case every local map has rank one. Choose axes so
the kernel has transverse coordinate zero; the centralizer has a common
transverse bit b and arbitrary longitudinal coordinates a. Modulo H8 its
norm is `(1+b)*a`. Every resulting moment quadratic is therefore zero,
linear, or hyperbolic of polar rank two.

The strengthened finite check tests every moment functional on every
centralizer, including the fifteen rank-six cases. Those cases also have
hyperbolic rank-two moment forms: each nonzero functional has polar rank
two and weight 16 on its 64-element centralizer. Thus the small-form
conclusion holds for **all 415 models**, without a condition on moment
span. The independent rank-five enumeration has 187 local norm functions,
affine-flat counts `187,17391,5580,1550`, and 465 faithful models. Every
one has centralizer rank five and moment span zero, verifying the maximal
H8 assertion directly (`h8_rank5_centralizer_certificate.json`).

If there are eight fixed D blocks and two four-element moving orbits
of moment zero, a rank-eight level-two kernel has a fixed-block kernel
of rank at least four. Rank five forces moment zero by the earlier
equality lemma. At rank four every moment functional has the just-described
small form. On m compressed spectator planes, a moment
mask of weight w then bounds their image dimension by
`2m-w+1-(w mod 2)`: remove a hyperbolic plane from the sum of w elliptic
planes and bound the remaining singular radical. The linear and zero
restrictions obey the same upper estimate. The implementation separates
the rank-at-most-seven kernel case. This strengthened conclusion is
unconditional on the actual moment span, so enlarging its support remains
safe. Exact
enumeration of the remaining square spans now gives bound 25 in all
five formerly unresolved class-5 rows, including the three harder cases.

The same reasoning works with any number of moving orbits of size at
least four and moment zero: a kernel of rank `4+2*moving_orbits` forces
a rank-four fixed kernel. Four fixed blocks have repetition square code;
a rank-one fixed kernel has a common local axis, and its centralizer
again has norm `(1+b)*a` modulo repetition. Its corresponding threshold
is `1+2*moving_orbits`.

Small moment forms survive restriction to any shortened subspace. The
new recursive bound therefore uses ordinary quaternion bounds on a
coordinate projection and the small-moment bound on its shortened kernel.
For example, two free quaternion planes beside an even-code component
cannot achieve their full rank four if their summed norm is a moment
functional: that norm has polar rank four. The projection/shortening
inequality detects this loss even when the unsplit bound does not.

One further equality argument handles a direct sum of recognized
self-centralizing components. At maximal dimension the image is the
product of its maximal component images, and every local projection is
onto its quaternion plane. If all moment polars on one component vanish,
its commutator words lie in the zero-moment subcode K. An information set
of K supplies `dim K` local alternating forms, each of rank two; their
common radical is zero by local surjectivity. Hence that component has
dimension at most `2 dim K`. If two components exceed this estimate at
equality, each has a nonzero moment-polar map. The union of the two proper
kernels cannot cover the moment-functional space, so one functional has
polar rank at least four on their product. This contradicts the small
moment lemma and forces a dimension loss.

There is also a direct anomaly bound when no D factor is fixed. If an
orbit has size w, a nonzero local quaternion coordinate flips `2w`
fermions. Thus its contribution to `wt/4 mod 2` is its elliptic local
norm when w=2, and zero when w is a multiple of four. An arbitrary
level-one central section contributes only a linear character. The
polar of the sum of the norms on the two-element orbits must therefore
vanish on the level-two kernel. With m D orbits, a of size two, this
alternating form has rank 2a and gives `dim Y<=2m-a`. The certificate
checks the fermion sign formula and its polar on all ten even partitions
of sixteen. In particular, six two-orbits and one four-orbit give the
stronger bound eight.

If the zero-moment D square code compresses to unrestricted planes,
its near-maximal kernel is a hyperplane in their direct product. Either
every local projection is onto, so the full centralizer retains the
same norm code, or one local projection has dimension one and every
other is onto. In the latter component, restoring repeated coordinates
gives the common transverse bit b and moment forms `(1+b)*a` again.
The small-moment bound consequently applies without fixed-factor
assumptions in this case. `even_orbit_kernel_certificate.json` checks
all 3, 15, 63, and 255 hyperplanes on one through four compressed planes
with doubled coordinates, in addition to the general algebraic argument.

The current B search uses involution bitsets. For elementary H inside a
Sylow group P, let C be the set of involutions commuting with H, including
identity. Adjoin every element of C commuting with all of C, preserving
each H-orbit and acting trivially on `D/L_H`. These elements form an
elementary subgroup containing H; both invariants and C are unchanged.
The closure is monotone: for H<=J the set C(J) is contained in C(H), so
an added element still commutes with all of C(J), and the invariant
conditions weaken. Extension by one commuting involution followed by
closure therefore covers every elementary group. Conjugation by P fuses
duplicates. A commuting-involution set of size M gives the safe rank cap
`floor(log2(M))`; an ancestor of rank q and bound b prunes its overgroups
only when `b+floor(log2(M))-q<=25`.

The auxiliary parent estimate `21+dim Z0^Q+rank Q_D` is also safe under
closure: the fixed-center dimension is unchanged and the D-factor image
rank can only increase. Under an elementary extension, that image rank
increases by at most the added outer rank, so the same overgroup pruning
inequality applies. The restricted D12-pair cut requires preservation of
the eight spectator pairs and both D halves, together with a half-image
rank at most one. These properties descend from a closure to the original
group, and equality of their factor orbits retains the required pair
orientation reversal and the available orbit centers. A standalone bound
25 causes an overgroup cut only at the certified rank cap; no preservation
of these extra restrictions by arbitrary larger groups is assumed.

On coupled class 7 the bitset search checks 311 closed classes in ranks
zero through six. A separate direct calculation agrees with its
vectorized closure on every node, and GAP independently checks every
group rank, orbit partition, and exact commuting-involution count.
Coupled class 3 has a completed 13,607-node cover. Rechecking every group,
closure, involution count, and new bound leaves zero unresolved nodes;
the maximum bound is 25. Its last case has two even four-plane spectator components; each
has maximal dimension four and a one-dimensional zero-moment code, so
the preceding equality argument supplies the missing loss. The earlier
large unclosed frontiers and GAP closure
searches have been stopped and are explicitly incomplete.

The **B_coupled_1** bitset cover finishes with 20,080 nodes. Its 158
initial upper envelopes of 26 all reduce to 25 using the strengthened
small-moment, component-equality, and even-orbit bounds. The full earlier
node audit plus this exact residual refinement prove its full upper
bound 25. The refreshed whole-cover audit has passed, as has an independent
GAP audit of every group and commuting-involution count. **B_coupled_2**
also has a complete 31,164-node cover, and the refreshed audit resolves
all 88 initial envelopes of 26. Its maximum bound is 25. The completed covers and all
residual refinements are saved separately from unfinished searches.

The completed covers for **B_D16_nonaffine_central_0**,
**B_E8_distinct_kernels**, and **B_coupled_0** have respectively 70,213,
36,879, and 44,536 nodes. Their full refreshed audits have zero unresolved
bounds. The 23,434-node **B_D16_affine_central_8** cover initially leaves
22 cases after the earlier refinements; the following argument bounds
all of them by 25.

**Central completion on even factor orbits.** Let O be an even orbit
of an elementary outer image on level-one factors. The center word z_O
supported on O is fixed by E and has type zero. If g acts nontrivially
on O, its permutation is a disjoint union of transpositions, and
`z_O=u+g(u)` for a center word selecting one factor per transposition.
Thus g and g z_O are conjugate by z_u. If g fixes O pointwise, commutation
with the transitive E action identifies all its local SO(3) involutions.
Their quaternion-square bits agree, so the level-one spectral-flow
mixed term is `|O| q=0`. Hence z_O is an anomaly radical for the **whole**
E, including its outer elements. All such orbit centers may be adjoined
together: their supports are disjoint and the central type and mixed
term are additive. This does not assume a split lifting extension.

For the 22 D16 cases the level-one orbits are the eight coordinate pairs,
or seven of them with one pair fixed individually. Their orbit centers,
modulo the exact current code, contain the intrinsic three-dimensional
subgroup `A=<Z0(e0),Z0(e1),Z0(e2)>`. The finite bound checks this containment
explicitly. Complete these centers and orbifold by A. The dual residual
parent grading is generated by u=8. It flips 24 D24 fermions and acts
on D16 by its Spin minus-one center when tau=8 (trivially when tau=0).
The resulting lattice has roots `D12 D12 D16`, with no additional roots:
the nontrivial sector starts at weight at least 3/2. Its fixed roots
already have rank 40, so the holomorphic VOA is a lattice VOA.

Using `0,s,c,v` discriminant labels as before, the two explicit glues are

| Original central character | Glue generators in D12 + D12 + D16 |
|---|---|
| 0 | `(s,s,0), (c,v,0), (0,0,s)` |
| 8 | `(s,s,0), (v,v,s), (s,0,v)` |

The script checks isotropy, order eight, their Spin center kernels, and
their diagram stabilizers. No individual root-diagram involution preserves
either glue; only exchange of the two D12 components survives. The
transported actions considered here preserve the D12 halves, so they
are in the connected group.

Write mu_i for the orthogonal projective square forms and a_i for the
Spin minus-one square exponents. The glue equations give

```
tau=0: a0=a1=mu0+mu1, a2=0;
tau=8: a0=a1=mu2,     a2=mu0+mu1.
```

There are two additional restrictions coming from the recorded factor
action. First, the D16 action preserves each four-dimensional block and
some element reverses one block's orientation. This forces **mu2=0**.
Indeed an orthogonal representative with square -I on that block is a
complex structure on R4. An element commuting or anticommuting with it
is complex linear or antilinear; both have positive real determinant
in complex dimension two. This contradicts the orientation-reversing
element, since lifts of the elementary projective action commute up to
global sign.

Second, on at least one D12 half the permutation image on its eight
three-dimensional blocks has rank at most one. On the kernel of that
image an orthogonal square -I is impossible: its restriction to an odd
three-dimensional block would have determinant -1, while a square has
determinant +1. Thus that D12 square form vanishes on a hyperplane. It is
zero, linear, or a hyperbolic polar-rank-two form. The bound cache includes
both half-image ranks; they are not inferred from orbit sizes alone.

If mu0=mu1, the central pair z0 z1 is an anomaly radical, and its lattice
neighbor is D24+ + D16+. This neighbor glue is checked directly and its
rank-25 bound is already proved. Otherwise apply the same real projective
representation and quadratic rigidity reductions as for the coupled
parent, with vector dimensions (24,24,32), the displayed Spin equations,
mu2=0, and the small first D12 form. The common sign code has rank bound
`dim C-l+codimension`, where l is the span rank of the square forms.

The weighted-code estimate remains
`dim C<=floor(5n/16)+m/2+max(0,k-1)+f`. Here n is 32, 56, or 80 because
mu2=0. For precision, the coefficient-one projection has quadratic
`wt/4` and singular-rank bounds 10, 16, and 25 respectively. At equality
for n=32 or 80, the RM(1,4) equality code is its own product-orthogonal,
so this projection is totally singular. The coefficient-two projection
lies in the even code of length m, with m divisible by four; its quadratic
form `wt/2` has a one-dimensional singular radical. A direct Witt-index
calculation, including either Arf sign and the possible coefficient-four
linear defect, permits at most one extra dimension beyond the singular
rank plus `m/2+max(0,k-1)+f`. At equality of the coefficient-one projection
that extra dimension disappears. For n=56 the strict inequality
`16<floor(5*56/16)=17` absorbs it. Thus this use of the estimate does not
require m to be divisible by eight.

`d12_pair_transport_certificate.json` checks all remaining representation
rows: **20 for tau=0 and 26 for tau=8**, each bounded by 25. This is a
bound for the stated transported actions, not an assertion of a general
lattice rank theorem for every D12^2 D16 action. The explicit half-image,
pair-preservation, and center-containment tests hold in all 22 remaining
tau=8 cases. They therefore prove its full upper bound 25.

The **B_D16_affine_central_0** cover subsequently finishes with 69,691
nodes. Rechecking its 292 initial residual envelopes with the strengthened
bounds, including the tau=0 pair-center transport where applicable, leaves
none above 25. This proves the thirteenth B upper bound. Its refreshed
whole-cover Python audit passes all 69,691 nodes with zero unresolved
bounds and peak RSS 324,091,904 bytes. The independent GAP audit also
passes all 69,691 groups and exact involution counts, with peak RSS
102,023,168 bytes.

The equal-kernel E8 cover uses the normal subgroup `N=2^12` of independent
translations on its four eight-coordinate blocks. GAP checks normality;
the full quotient has order 672 and the Sylow quotient has order 32.
Every elementary Q splits as `S times (Q intersect N)`. The pruned
complement cover has 1, 75, 883, 1,521, and 29 representatives in ranks
zero through four. A complement is omitted beyond a cut only when its
commuting-involution rank cap and full bound exclude every overgroup.

For each S, close subspaces of `C_N(S)` while retaining the factor orbits
and the center coinvariants. To fuse these closed spaces, enumerate the
672 normal-quotient representatives p and solve
`(1+s)n=(p*s*p^-1)*s^-1` in N for every generator s of S. Every accepted
correction n p is explicitly checked to centralize S. Its linear action
therefore provides valid fusion, including the full stabilizer of each
translation subspace when extending it. Binary basis reductions in this
fusion were compared with direct elimination on 13,000 matrices. The
2,508 nontrivial-complement intervals finish with 99,957 closed nodes,
all bounded by 25. The purely translational interval finishes with
**10,957** closed nodes, also with maximum bound 25 and zero unresolved.
The combined cover has **110,914 nodes over all 2,509 complements**.

The Python audits independently reconstruct every group, its normal
closure, orbits, center coinvariants, and pruning bound. They also match
every complement's recorded node count. GAP independently checks all
110,914 group ranks, orbits, and normal rank caps, as well as all 2,509
complements and the ambient normal subgroup. The head GAP audit passes
with peak RSS 84,590,592 bytes. The saved head and tail intervals have
disjoint complement sets whose union is the entire complement cover.

`B_E8_equal_kernels_normal_verified.json` combines those intervals;
`full_rank_certificate.json` assembles A and all fourteen B classes.
It reports `full_rank_proved: true`, no unresolved B classes, and no
pending GAP audits. The completed B covers are:

| B class | Cover nodes | Full rank upper bound |
|---|---:|---:|
| E8 equal kernels | 110,914 | 25 |
| E8 distinct kernels | 36,879 | 25 |
| E8 full phases | 5,938 | 25 |
| D16 affine, central 0 | 69,691 | 25 |
| D16 affine, central 8 | 23,434 | 25 |
| D16 nonaffine | 70,213 | 25 |
| Coupled 0 | 44,536 | 25 |
| Coupled 1 | 20,080 | 25 |
| Coupled 2 | 31,164 | 25 |
| Coupled 3 | 13,607 | 25 |
| Coupled 4 | 1,850 | 25 |
| Coupled 5 | 9,565 | 25 |
| Coupled 6 | 752 | 25 |
| Coupled 7 | 311 | 25 |

These are complete coverage counts. Closure covers may contain redundant
representatives; they are not asserted to list conjugacy classes without
repetition. Coupled 7 also has the separate 933-class GAP cover described
above. Every actual elementary outer image is covered or excluded by a
certified ancestor bound. All lifting decorations are allowed in the
necessary inner bounds. Therefore **A has full rank 20 and every B class
has full rank 25**, using the supplied inner lower bounds.

**Reproduction and dependencies.**

```
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
export PYTHONDONTWRITEBYTECODE=1
python scripts/verify_outer_b_normal.py B_E8_equal_kernels_normal_linear_0_1 --output-tag _head
python scripts/verify_outer_b_normal.py B_E8_equal_kernels_normal_linear_1_27 B_E8_equal_kernels_normal_linear_27_2509 --output-tag _tail
python scripts/run_gap.py scripts/B_E8_equal_kernels_head_normal_gap_audit.g
python scripts/run_gap.py scripts/B_E8_equal_kernels_tail_normal_gap_audit.g
python scripts/run_checks.py --complete
```

The runner executes the certificates sequentially, measures each process's
peak RSS, and uses `../K1/gap` read-only with a two-GiB workspace cap.
It resolves GMP from the existing instrMCPdev SymEngine library directory;
no GAP installation or environment is modified. Python workers cap their
data segment at three GiB. `check_results.json` records the checks and
hashes of the supplied inputs and scripts. **All 33 completed routine
checks passed** in instrMCPdev. The largest worker peak RSS was
**478,822,400 bytes**, below the four-GB per-process limit.
The 33-check manifest includes the A closure search and its independent
GAP audit, both H8 centralizer certificates, the even-orbit lemma,
all completed small and large B bitset covers, the parent and pair-center
lattice bounds, and strict full-certificate assembly. The two E8 normal
interval audits and their independent GAP checks are additionally recorded
in their named certificates and logs. The final consolidated run used
`--incremental --complete`, reusing passed workers only when their local
source dependencies were unchanged; the commands above rerun the checks.
Other independent B GAP audits can be rerun through `scripts/run_gap.py`
on their corresponding `scripts/B_*_bitset_gap_audit.g` files (and
`scripts/outer_b_bitset_audit_small.g` for coupled 7). Their completion
logs are sealed in the full certificate. Superseded, stopped frontiers
remain explicitly incomplete and are not used to infer completion.

The VOA dependencies are K14's exhaustive current reconstruction,
intrinsic Z0, pointwise-kernel theorem, and inner bounds; the standard
orbifold fusion-space and simple-current extension uniqueness statements;
and the projective-centralizer cocycle formula used explicitly by K19.
The finite coding inputs are Liu, *On Divisible Codes over Finite Fields*,
Theorems 4.8 and 4.10, pp. 60--61
(https://thesis.caltech.edu/2055/01/thesis.pdf), and Betsumiya--Munemasa,
*On triply even binary codes*, Theorem 29 and Table 2
(https://arxiv.org/abs/1012.4134). Their primary-source text is archived in
`inputs/liu_thesis.txt` and `inputs/betsumiya_munemasa_triply_even.txt`.
In particular Theorem 4.10 explicitly includes length 56, with bound 16
and a full-support equality code; padding a length-52 code therefore gives
the strict bound 15 used above. Liu's all-length Conjecture 4.7 is not used.
The lattice twisted-momentum and orbifold references are Bakalov--Kac,
*Twisted modules over lattice vertex algebras*, Section 4
(https://arxiv.org/abs/math/0402315), and van Ekeren--Möller--Scheithauer,
*Construction and classification of holomorphic vertex operator algebras*
(https://arxiv.org/abs/1507.08142), as cited in the supplied report.
The finite scripts verify the stated algebraic certificates, not these
general VOA theorems. No two-independent-method KILL check is claimed.

`scripts/rank_certificate.py --complete` is the final assembly gate. It
checks the saved input hashes, matches the independent A audit count,
requires all fourteen B covers, checks the current bound-source hashes
on the B bitset and normal audits, and requires the independent GAP completion
markers for every large cover. Incomplete frontiers and pending audit
logs cannot produce a completed full-rank certificate.

After the provider interruption, `scripts/verify_resume.py` checked all
109 recorded script hashes, all 16 supplied-input hashes, and all 88
transitive certificate dependency links. All matched. It reused the 33
passed routine checks and the completed independent GAP audits, then
freshly executed the strict assembly gate. The full certificate was
reproduced byte-for-byte, with no unresolved classes or pending audits.
The resume check and its measured memory usage are recorded in
`resume_verification_certificate.json`; both fresh processes remained
below three GiB. It is reproducible without repeating the completed
searches:

```
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
PYTHONDONTWRITEBYTECODE=1 python scripts/verify_resume.py
```
