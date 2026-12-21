# D14 · A static two-body Haagerup model

On the periodic honeycomb, for $L_x,L_y\ge 10$, one decorated primitive
cell contains **168 ququarts and one qutrit**. The ground space is an
explicit local dressing of the $\mathcal H_3$ string-net vacuum times a
known constrained clock state. It has torus dimension **12**. The
microscopic spectral gap is at least **$J/14\,497\,091$**, uniformly in
both periods. No perturbation parameter occurs. The Hamiltonian is a sum
of one- and two-site operators; frustration freeness refers to positive
groups of them. See [FLAGSHIP_D.md](FLAGSHIP_D.md) for all terms and
the full-space theorem, [the cell](results/cell.json) for their ordered
symbolic specification and [the search](NOVELTY.md) for priority limits.

This meets the exact ground-space/gap target at L4. The number and
ownership syndromes are extensive exact integrals. In their zero sector
a controlled finite-depth unitary reduces the kernel to a scalar walk and
commuting data checks (R0 for this ground-space problem). There is no
solution of the whole excited spectrum. The large decorated cell, many
addressed contacts and programmed irrational values are serious costs
under P. The proposal is for programmable qudits, not a small-cell
materials Hamiltonian. For individually minimized **real one- and
two-site projectors** use D17, [FLAGSHIP_D §8](FLAGSHIP_D.md).
That encoding trades a larger cell for just ten irrational terms,
with the same logical circuit proved here.

## 1. Oriented category and coordinates

Use digits $0,1,2,3,4,5$ for $1,g,g^2,\rho,g\rho,g^2\rho$. For a label
$a$ write $A=\lfloor a/3\rfloor$, $\bar a=a\bmod 3$, $\sigma_a=(-1)^A$.
In colour formulas only, lower-case letters denote their bars. Duality
is $(A,a)\mapsto(A,-\sigma_a a)$. In $ab\to e$ the flag $E_0$ of $e$
is $A\oplus B$ and its colour $a+\sigma_a b$, with the **additional**
possibility $A=B=E_0=1$ of arbitrary colour. All multiplicities are one.
In particular the colour is not a group grading. Put
\[
 r=\sqrt{13},\quad d=(3+r)/2,\quad v=1/\sqrt d,\quad
 w=\sqrt{6(1+r)},\quad d_a=d^A,\quad \mathcal D^2=3+3d^2.
\]
The change of intermediate label $e\to f$ is $F^{abc}_z[e,f]$, zero
unless $ab\to e, ec\to z, bc\to f, af\to z$. A permitted entry is 1
if any of $a,b,c,z$ is invertible. Otherwise it is $v^k$ when $k>0$
of $e,f$ are invertible. For all six noninvertible it is
\[
 T_{z-a+b-c,\,e+f-a-c},\qquad
 T=\begin{pmatrix}x&y_-&y_+\\y_-&y_+&u\\y_+&u&y_-\end{pmatrix},
\quad x=(2-r)/3,\quad y_\pm=(5-r\pm w)/12,\quad u=(1+r)/6 .
\]
This is the real unitary **H3** of Huang–Lin
[2007.00670](https://arxiv.org/abs/2007.00670), Eq. (4.2), Thm. 5.2
and §5.2.2, in [B's ordering](../B/results/r2/h3.json).
We use positive spherical dimensions. Trivalent bases are isometries;
bend the output with a cup divided by the square root of its dimension.
The $F^{a b c^*}_0[c,a^*]$ entries are 1: cyclic rotation carries
these normalized invariant vectors into each other without phases.
The self-dual bends have $F^{a a^* a}_a[0,0]=1/d_a$.
No braiding or full tetrahedral symmetry is assumed.

Take the face centres on the triangular lattice with primitive vectors
$e_1,e_2$ at 60 degrees. Number corners counterclockwise from the corner
shared with the two positive primitive neighbours. Physical edge arrows
point from odd to even vertices. For a face use labels $b_j$ along the
counterclockwise walk from $j$ to $j+1$ and $a_j$ on the external leg
**towards** vertex $j$. Thus $b_j$ is dual to the physical label for
even $j$ and $a_j$ for odd $j$. The rule at $j$ is
$Q_j=[b_{j-1}a_j\to b_j]$ (indices cyclic); translating to the next
incident face cyclically rotates the invariant triple. Let $Q=\prod_jQ_j$.
For exterior $a$ the $s$-string insertion is
\[
 X_s[b',b]=\prod_{j=0}^5
 F^{s\,b_{j-1}\,a_j}_{b'_j}[b'_{j-1},b_j],\qquad
 P^{\rm net}=\mathcal D^{-2}\sum_s d_s X_s .                 \tag{1}
\]
Forbidden entries vanish including for $s=0$ ($X_0=Q$). This is the
ordinary oriented Levin–Wen loop: decompose $s\otimes b_j$ into
isometries on every cut, then re-associate at each vertex. The
normalized gluing factors cancel around the closed line.

## 2. Compiling one change of tree

Use two ququarts $(c,f)$ per edge. A clean site pair has $c=0,1,2$
and $f=0,1$ (colour, flag); read $c=3$ externally as 0 and read only
$f\bmod2$ externally. These are literal tensor factors, not constrained
six-dimensional spins. The extra levels inside the clocked region have
fully specified unitary actions below. Let $K$ check cleanliness of the
six boundary pairs only. Begin by testing its twelve factors.

In the four successive moves $j=0,1,2,3$, put
\[
 a=h=b_5,\quad b=a_0\ (j=0)\ \text{or the last merged label on } b_{j-1},
 \quad c=a_{j+1},\quad z=b_{j+1},\quad e=b_j .
\]
The output $f$ replaces $e$. Use $A,B,C,Z,X$ for flags of $a,b,c,z,e$.
Colour arithmetic is modulo three. Define
\[
 E=e-a-\sigma_a b,\quad
 t=z-a-\sigma_a(b+\sigma_b c),\quad
 U=E+[A B X=1]c,\qquad V=f-b-\sigma_b c .
\]
These are relative frames. At path endpoints $i,j$ a colour may be
changed to $a+k_i-\sigma_a k_j$. Check of the four branching rules
and of the two indices of $T$ proves covariance of the associator;
there are also 115,911 exact entry checks. With $k_3=0$ choose
$k_2=-c,k_1=-b-\sigma_b c,k_0=-a+\sigma_a k_1$.
This sets the first three colours to zero and gives residuals
$(t,U,V)$ on $z,e,f$ for legal channels. In particular
$\sigma_e-\sigma_a\sigma_b=1\bmod 3$ exactly on the free triple.

Here is the reduced table. A digit pair is (flag,colour); $R_j=(1,j)$,
$G=(0,0)$, and $R_*$ denotes three channels.

| $ABCZ$ | input $\to$ output | $t$ |
|---|---|---|
|0000|$G\to G$|0|
|0011,1100|$G\to R_0$|0|
|0110,1001|$R_0\to G$|0|
|0101,1010|$R_0\to R_0$|0|
|0111|$R_0\to R_t$|any|
|1011|$R_0\to R_0$|any|
|1101|$R_t\to R_0$|any|
|1110|$R_t\to R_{-t}$|any|
|1111|$G,R_*\to G,R_*$|0|
|1111|$R_*\to R_*$|1,2|

Other sectors have no input. Thus, except for the last two rows,
flip $X$ iff $(A\ne C)\land(B\ne Z)$ and use the colour
$(-1)^{1-C}U+B t$. This also pre-translates the dense rows. On them:

* At $t=0$ apply **F4** on colours 0,1,2 and digit 3 standing for $G$.
  It is $F^{333}_3$ in the order $(3,4,5,0)$ of input labels.
* At $t=1,2$ apply **F3** on the first three digits and fix 3.
  It has entries $(u,y_-,y_+)_{(i+j)\bmod 3}$, since the two rows
  of $T$ are cyclic shifts and the pre-translation has already added $t$.

Both are real symmetric orthogonal involutions. The following rules
specify the **extension**, important for the microscopic theorem.
[build.py](scripts/build.py) fixes every order, including the direction
of all swaps; its output [cell.json](results/cell.json) is the literal
gate list. A two-digit word in an action is a transposition, spaces
separate disjoint swaps; a string of digits in a predicate is a set.

1. A ternary addition $q\leftarrow q+k$ is a free change of coordinates
   $q\mapsto-q$ followed by the three reflections $q\mapsto j-q$
   controlled by $k=j$. Each fixes the spare 3. Subtraction uses $-j$.
   A controlled sign swaps 1,2. For a dual colour conjugate an addition
   by target signs controlled on the source flag being zero. For a
   factor $\sigma_b$ conjugate by signs controlled on $B=1$.
2. On entering a move $e$ already stores $E$. For the first one simply
   dualize $b_0$ and subtract $a+\sigma_a b$. For $j>0$ update the
   past merged colour to $b'=b+\sigma_b c$, an invertible coordinate
   change independent of the loop. For $j=0$ use its two contributions
   separately, never writing to the exterior. Put $t$ in the $z$ wire
   after dualizing if necessary.
3. For an echo of $k$ with sign predicate $p$, subtract $k$, negate
   when $p$, add $k$, then negate unconditionally. This gives $q+k$
   for $p=1$, $-q$ otherwise, since $-2=1\bmod 3$. Echo $c$ on $E$
   with parity $A\oplus B\oplus X$ (three signs). On legal data even
   parity forces $E=0$, so this produces $U$. Negate if $C=0$ and echo
   $t$ controlled by $B$. When $B=0$ the valid $U$ vanishes. Consecutive
   cancelling duality signs are omitted. No invalid colour can leak to
   3 in these echoes. The shorter zero-hiding shortcut fails this test.
4. Put $(A,C)$ in the flag site of $h$ and $(Z,B)$ in that of $z$
   by xor into the high bits (low bit first). An inequality predicate
   is then membership in $\{1,2\}$. Use the first predicate to toggle
   the high bit of the intermediate flag, use the second to swap
   levels 2 and 3 there, and undo the toggle. This implements the
   scalar flag change. Pack by swapping intermediate colours 0 and 3
   for flag zero, then xoring the flag bit for colour 3. This leaves
   flag 1 for a packed $G$ or any $R$.
5. With both flag pairs still available promote intermediate flag
   $1\leftrightarrow2$ for $(A,C)=(1,1)$, then $2\leftrightarrow3$ for
   $(Z,B)=(1,1)$. Clear the high bit on the $z$ flag by xor of $B$;
   toggle it for intermediate flag 3. Swap levels 2,3 on that $z$ flag
   for $t\ne0$. Its level 3 now controls F4 and level 2 controls F3 on
   the intermediate colour. Reverse those five control operations,
   invert the pack, clear the two copied bits. In particular an
   unencodable zero flag with a nonzero colour never activates the
   mixer, since the packed flag is then 0. The four moves preserve the
   entire clean space, not just the subspace obeying the rules.
6. With $V$ now on the intermediate wire update $t\gets t-\sigma_a V$
   and then $V\gets V+b+\sigma_b c$. This leaves exactly the next
   residual $z-a-\sigma_a f$ and the actual merged label $f$.
   Thus the spectator updates are changes of coordinates on *past*
   tree edges, never on the surviving loop variable. They cancel in
   the pulled-back test even for a superposition of $h$.

**First corner.** Before the first move, after computing $E$, copy
$B$ into the high bit of the $h$ flag. Toggle the intermediate low
flag when $A\ne B$, swap levels 1,2 when $A=B=1$, then 0,3 when
$E\ne0$. Accept levels 0 and 2. Reverse the permutations and copy.
Indeed level 2 is the unrestricted triple; level 0 is the required
deterministic channel with residual zero. Its pullback restricted
to $K$ is $Q_0$. On dirty words the same physical gates and tests
apply, and the clean subspace reduces the pulled-back projector.

## 3. A digon instead of a fifth full move

Now write $b$ for the merged label on $b_3$, $c=a_5$, $x=b_4$ and
$h=b_5$. A final change of tree would read a tadpole tail 0 with
loop vector $\sum_h d_h|h\rangle/\mathcal D$. Inverting it gives
the following digon vector for $b=c^*$ (and zero success otherwise):
\[
  \chi_c=\mathcal D^{-1}
  \sum_{h,\,x\subset h c^*} \sqrt{d_h d_x/d_c}\ |x,h\rangle .
                                                               \tag{2}
\]
Indeed $d_h F^{h b c}_h[x,0]=\sqrt{d_h d_x/d_c}$ on the indicated
channels. The dimension identity normalizes it. At fixed $h$:

* For $h$ or $b$ invertible the unique $x$ has flag $A\oplus B$,
  colour $h+\sigma_h b$.
* For both noninvertible the relative amplitudes in packed order are
  $(v,v,v,1/d)$, exactly the last column of F4.

The wire $b_4$ already holds $x-h-\sigma_h b$. Copy $B$ onto the $h$
flag, flip the $x$ flag for $A\ne B$, pack as in §2, apply F4 only for
the pair $(1,1)$, unpack and uncopy. Subtract the **physical** exterior
colour at 5 from the colour of $b$ and xor its flag into that of $b$.
Test the four sites of $b_3,b_4$ in digit 0, and the two sites of
$h$ in the lines
\[
 (1,1,1,0)/\sqrt3,\qquad (1,d,0,0)/\sqrt{1+d^2}.
\]
Six separate one-site successes suffice. Inverting them on the active
sites yields just (2) and $b=c^*$. In particular the inverse sends the
whole accepting space into the clean space of those sites, even before
imposing the earlier vertex rules. The first three processed labels are
untouched by this test.

## 4. Operator identity on the full space

Write $R$ for the pullback of the product of the six final successes.
Define logical projectors on dirty registers by the decomposition into
the six clean labels plus isolated bad states. For $Q_j$ use the decoded
digits including the default exterior convention. Put $P=K P^{\rm net}$
using (1) on clean boundary registers, zero on all other boundary
sectors. Exterior spares never participate. The following are operator
equalities or projection inequalities:
\[
 [K,R]=0,\qquad KR\le Q_5,\qquad KRQ=Q R K=P .                     \tag{3}
\]
Each completed move takes the clean space onto itself, including
inadmissible words, as do the changes of coordinates. The digon
success preserves it by the inverse description. This proves the first
claim by self-adjointness. In unshifted logical coordinates all four
changes of tree leave $x,h$ fixed as controls, including on invalid
columns. Equation (2) has $x c\to h$ throughout its support. This gives
the second claim. For the third it suffices now to work on clean
admissible inputs; $K$ kills the other spare sectors.

For two consecutive vertices write $a,e,z$ for the old path and
$a',e',z'$ for the new one. The open equality
\[
 \sum_{e'} F^{s a b}_{e'}[a',e] F^{s e c}_{z'}[e',z]
              F^{a' b c}_{z'}[e',f]
 = F^{a b c}_{z}[e,f] F^{s a f}_{z'}[a',z]                       \tag{4}
\]
is the pentagon. It lets us recouple both sides of (1), replacing two
corners by one and an identity on the past tree. At the last corner the
remaining tail $f$ has insertion
\[
 \sum_s d_s F^{s h f}_{H}[H,h]=[f=0]\,d_h d_H.                 \tag{5}
\]
For $f=0$ this is the dimension relation by duality; for $f\ne0$
it vanishes by the verified contraction (including impossible triples).
Undoing only the last recoupling gives (2). For fixed exterior legs
and a fixed past tree the earlier $bc\to f$ rules do not involve
the digon loop. Thus the rank-one action at the digon remains in the
recoupled legal space or gives zero. Inverting *all* four changes
produces no invalid output. This proves (3) without sandwiching away
a possible invalid-output component. There is no claim $KR=P$.

For neighbouring faces the two-corner convention can be checked without
any appeal to commuting-projector folklore. Use a path $(x,b,y,c,z)$,
where $xb\to y,yc\to z$. Its opposite strip is
$(c,z^*,y^*,x,b^*)$. On a strip act on positions 1,3,5 (one-based),
retaining 2 and 4, with coefficient
$F^{s x b}_Y[X,y] F^{s y c}_Z[Y,z]$. Convert the opposite result back
using the inverse reversal (in particular its last digit is the dual
of the new $b$). The two compositions agree, summed over the intermediate
shared digit, for every choice of the two string types: see the exhaustive
test below. The omitted vertex factors involve none of the other loop's
changing labels; hence this is enough. Non-neighbours share at most
diagonal controls. For invalid words the insertion preserves all vertex
tests: only its own incident vertices change labels, and their new and
old triples must both pass. Boundary cleanliness is invariant, as are
exterior decoding and any vertex test away from the boundary. This
establishes $[P_i,P_j]=[P_i,Q_v]=0$ also on the full tensor product.
Projection follows from (3), including when a vacuum channel is absent.

## 5. Exact certificates

No sampling, tolerance, eigenvalue computation or many-body matrix is
used. [identity.py](scripts/identity.py) reads B's data, not the builder.
Its eight rational coordinates multiply using $r^2=13$, $v^2=(r-3)/2$,
$w^2=6(1+r)$; equality of the reduced coefficients suffices. All
radicals have positive choices.

* [Open tests](results/identity0.log): 1,431 orthogonality components,
  46,494 instances of (4), all 216 entries of (5) and 28,188 two-string
  inputs with 1,605,015 output comparisons. Other outputs are absent
  from both sparse products. The opposite strip transform is an
  involution.
* [Physical list verifier](scripts/check.py) imports no construction
  routines. It derives the mixers from the input rather than using the
  formula for $T$, decodes the literal predicates, replays every clean
  input to each move including its coordinate changes, checks the
  entire invalid complement and inverts the digon readout. [Log](results/check1.log):
  63 accepted and 153 rejected vertex triples; per move 7,776 columns,
  783 legal, all 1,431 nonzero entries. The six inverse digon supports
  have sizes 6,6,6,15,15,15. Exterior dirty decoding is checked on
  each predicate separately.
* [exterior.py](scripts/exterior.py) also contracts the two-sided version
  of (4) including unequal output tree labels, and directly compares the
  two-corner insertion with (2) for **every pair** $b,c$. Set the colour
  frame at the first external endpoint to zero, then eliminate five
  exterior colours in order. The action on boundary labels is bijective;
  use zero at the inner endpoint. This batches the 46,656 exterior
  words into 192 groups of 243, **not** a restriction to invariant
  states. In every group propagate all past-tree multiplicities through
  four merges. As a separate check, close the six original transfer
  matrices for the trace and dimension before changing trees.
  [Log](results/exterior.log): 4,626,234 admissible columns,
  2,079,080,298 within-block matrix entries **covered by factorization**,
  not separately materialized. Even rank zero occurs (12,150 words).

## 6. Round 2 · Compiler and new flagship

[THEOREM_COMPILER.md](THEOREM_COMPILER.md) proves the general
reduction for a positive unitary fusion category, including arbitrary
multiplicities, nontrivial pivotal phases, a gapped path, and an
optional termwise one-strength projector model. Its §10 gives the
bounded-overlap extension. The explicit new instance
[D28, half E6](FLAGSHIP_D2.md) has 299 sites, 1,646 pairs,
\(\Delta\ge J/30\,099\,994\) and ten torus ground states.
Its complex six-channel recoupler tests features absent in D14.
The nonintegral centre has genuine multiplicities. The input was
proved using the frozen NF verifier. The [literal Hamiltonian](results/r2/E_terms.json)
and [all-exterior test](results/r2/check_e_all.log) are independent
of the Haagerup construction.

## 7. D25 · A shorter pair Hamiltonian for the D14 order

[FLAGSHIP_D.md](FLAGSHIP_D.md) remains authoritative for D14.
Here we change its propagation and packing only. The same data,
orientation, tests and exact local identities of §§1–4 apply.
All entries in this table are for grouped two-body Hamiltonians
with the same uniformly gapped connection to \(Z(\mathcal H_3)\).
The reference row is included for comparison.

| Program | Sites | Positions | Pairs | Proven \(\Delta/J\) at least |
|---|---:|---:|---:|---:|
| [D14](FLAGSHIP_D.md) | 169 | 451 | 918 | \(1/14\,497\,091\) |
| [D25, window cap 2](results/r2/shrink2.json) | 168 | 410 | 649 | \(1/10\,955\,511\) |
| [D25, window cap 3](results/r2/shrink3.json) | 157 | 399 | 680 | \(1/10\,386\,779\) |
| [D25, window cap 6](results/r2/shrink6.json) | 150 | 392 | 774 | \(1/10\,044\,801\) |

The D25 sites are all ququarts. Use the new file's **slots**,
**separators** and **path**, with the same D14 charges, thresholds
and transfer convention. The first three separators still reserve
triangles. Follow position endpoints in the first field of each
path record, inserting transfers whenever the site changes. Use
\(r_t=1/3\) on the first four edges and 1 thereafter. An ordinary
**controlled**, **test** or **frame** record uses D14 §2, with
its time index now first. A record \([t,{\rm add},c,s,k]\)
uses all three occupied levels \(a,x,b\) of one ordinary site at
positions \(t-2,t-1,t\). Here \(s=\pm1\) is the sign of the shift
from wire \(c\) into wire \(k\). The middle level is a leaf, so
the spanning tree has parent \(t-2\) for \(t\). All other parents
are the preceding index. The leaf admits no transfer. No charge
or readout distinguishes the two descriptions except for the
explicit new positions and labels.

### A three-valued fork

Let \(\omega=\exp(2\pi i/3)\). Denote by \(P_i\) the input
control projectors for \(i=s\,{\rm digit}\bmod 3\), merging the
spare 3 with 0. Let \(T_j\) be the spectral projections of the
positive ternary shift \(S|z\rangle=|z+1\bmod3\rangle\) with
eigenvalue \(\omega^j\), including the fixed spare in \(T_0\).
Equivalently \(T_j=\tfrac13\sum_{k=0}^2\omega^{-jk}S^k\).
Conjugate both families by their respective incoming frames.
On the local occupied order \(a,x,b\) take
\[
 M=\begin{pmatrix}-1&0&1\\-\omega&1&0\\0&1&-1\end{pmatrix},
 \qquad
 N=\begin{pmatrix}1&1&\omega\\
             \omega^2&1&\omega\\1&1&\omega^2\end{pmatrix}.
\]
Replace all three controlled reflection steps **and** their
initial free negation frame by just these two positive pairs,
zero on vacancy, in units of \(J\),
\[
 4\sum_i M_i^\dagger M_i\otimes P_i,\qquad
 4\sum_j N_j^\dagger N_j\otimes T_j.                            \tag{6}
\]
Subscripts select rows. In the joint \(ij\) sector, given the
amplitude at \(a\), the unique solution is
\[
 x=X_{ij}a,\qquad b=\omega^{i^2+ij}a,\qquad
 X=\begin{pmatrix}\omega^2&1&\omega\\
             \omega&\omega&\omega\\ \omega&1&\omega^2\end{pmatrix}.
\]
Substitution uses \(1+\omega+\omega^2=0\). The two-by-two
coefficient matrix on \(x,b\) has squared determinant modulus one
and squared Frobenius norm at most four in all nine sectors.
Hence its squared minimum singular value is at least \(1/4\)
by the determinant and trace of its Gram matrix. Both arm
transports are unitary. The physical pair sum dominates the two
unit-conductance tree edges to \(x,b\) with exactly their joint
kernel, by applying this bound to the two errors. The factor
four in (6) is included in every stated gap. Pair norms are
\(8J,12J\). This is a fixed cost of the shorter walk.

The \(b\) label is precisely addition followed by a control
phase. In unfixed coordinates update only the control frame,
\(W_c\gets W_c\sum_i\omega^{i^2}P_i^{\rm logical}\).
The target frame is unchanged. A continuation therefore has
exactly the logical gate of §2, including on spare digits.
External wires occur only as controls and their frames stay
diagonal, including on the leaf. This is an adaptation of
[A73's two-row idea](../A/FLAGSHIP_A23.md) to the ternary
Fourier table. A fork constrained to \(x=A_i a\) and
\(b=C_j a+D_j x\) would have amplitude matrix of rank at
most two. The table \(\omega^{ij}\) has rank three even after
row and column rephasing. Allowing both equations to involve
the output is essential for this particular solution.

### Proof of the resource and gap claims

[shrink_h3.py](scripts/shrink_h3.py) finds the 40 disjoint
additions in the symbolic D14 file and substitutes these forks.
It packs the remaining 166 one-control gates, eight coordinate
changes and 19 tests into windows with the indicated cap on
ordinary sites. Each ordinary site carries a whole fork or
one or two simple gates, each later separator one simple gate.
For the cap-six list there are 143 clock sites, 142 transfers,
three reservations, 166 simple hops and 80 fork arms.
Clock–clock, owner, boundary and exterior pair counts are
\(400,3,323,48\). No claim of optimality is made.

[check_shrink.py](scripts/check_shrink.py) imports no builder.
It checks (6), the determinant bound, all sixteen two-digit
inputs of every substituted gate, all untouched predicates,
frames and tests against the original symbolic file, every
packing and all pair counts for the three rows in the table.
The [exact certificate](results/r2/check_shrink.log) uses
[gap_r2.py](scripts/gap_r2.py) on the tree, with the original
D14 comparison \(a_0=1,W=2\). In particular at cap six the
readouts are \(5,23,391\), with
\[
 \rho=1207/6561,\quad\beta=1991/3884,\quad
 (d_5,d_{23},d_{391})=(90094,202314,2644608).
\]
Thus \(D_0=2846922\) and the inner ceiling in A23 (9)
is \(2058476\). Wrong sectors still cost at least one by the
signed window charges. The comparison to the tree is on the
legal sector only, with no factor lost in (6). The conditional
variance and readout proof in FLAGSHIP_D §4 uses the unique
tree paths and the same stem suffixes. For the phase path first
compare to scalar tree kinetics after undoing both arm transports,
then reduce ratios on **all** tree edges. The proof of FLAGSHIP_D
§8 applies since all leaf depths exceed the reservation thresholds.

This variant improves the exact-point L4 construction without
requiring another H3 categorical check. It adds cube-root phases
and larger fixed row costs. Cell size and precise programming
remain limitations on a trapped-ion or superconducting qudit
platform. See [the round-two search](NOVELTY.md) for attribution.

## 8. Round 3 · D40 and D39, Izumi near-group centres

The [full specification and proof](FLAGSHIP_D3.md) use
four- and three-dimensional complex multiplicity spaces at
trivalent vertices.
Both models use the same static grouped frustration-free terms
(2) in that document with no perturbative limit. They have
primitive translation symmetry on the same periodic honeycomb.

| Input ring | Centre rank | Cell | Pairs | Proved bounds on \(\Delta/J\) |
|---|---:|---:|---:|---|
| [D40 · \(V_4+4\)](results/r3/V4_terms.json) | 28 | 563 ququarts and 3 qubits | 3,153 | \([1/98472251,1/24110025]\) |
| [D39 · \(\mathbb Z_3+3\)](results/r3/IX_terms.json) | 18 | 657 ququarts | 3,549 | \([1/137904641,1/28235025]\) |

Here \(G+n\) has one noninvertible object \(r\) with
\(r^2=\sum_g g+n r,\ gr=rg=r,\ n=|G|\).
For the [Klein input](results/r3/V4.json) keep a flag and a
colour at each edge, and one vertex ququart for the full
four-dimensional \(rr\to r\) channel. For [IX](results/r3/IX.json)
an edge fits in a ququart, and a vertex uses three levels of
another ququart. Test clean work and two vertices, rotate charts,
recouple four times, then project onto the inverse vacuum column
of a digon. The key reduction is a Fourier decomposition of the
\(n+n^2\) channels. At each momentum only the group state and
the constant multiplicity mode mix, by the same reflection with
entries \(\sqrt n/d,\sqrt{n/d}\). Here \(d^2=n(d+1)\).
A controlled involution costs one data hop by compiler §4.
A single-site inverse frame after an irrational operation keeps
later contacts simple. For D40 only 21 of 1,996 data matrix
occurrences lie outside \(\mathbb Q(i)\), compared with
[267 at fixed logical order](results/r3/resets_V4.log) without
the ten frame corrections.

[Theorem compiler](THEOREM_COMPILER.md) gives the exact transport
solution and full gap with the specific charges, masses, guards and
readout constants of [D3 §§2–5](FLAGSHIP_D3.md). On the entire
tensor product its kernel is a bounded-depth dressing of the
known scalar clock state times the clean input string-net ground
space. The uniformly gapped path identifies the phase with
\(Z(\mathcal C)\) for the actual verified associators. Both frozen
NF verifications returned PROVED. The separate checker verifies
the circuit from the pairs, proves all-exterior equality by open
intertwiners, and checks each trace and both orders on overlapping
open strips. A centre fusion multiplicity of two is certified
for both. D40 is L4 in the specified near-group class and excludes
products of full WZW categories. D39 has an affine realization up
to conjugation and is L3 under that distinction.

[ECONOMY.md](ECONOMY.md) bounds cells in this sequential architecture,
proves an upper bound \(J/(2L^2)\) at arbitrary positive path biases
for a nonpointed input and necessary flux distance \(L\), and
counts many microscopic levels by simultaneous punctures. It also
shows why exact cyclotomic programming fails for these local
projectors in the chosen coordinates. These statements do not
rule out smaller pair models by other mechanisms.

R0 covers the kernel and gap problem. The strong physical
criterion remains open. A programmable trapped-ion or
superconducting array would need many addresses and calibrated
matrices. For D40 the immediate problem is to protect the
reflection and matching dimension line by local physics.
See [NOVELTY.md](NOVELTY.md) for the targeted search and
attribution. The category, input gauge and clock method predate
the specific new lists.

## Round 4 · Haagerup boundaries and domain walls

[FLAGSHIP_D4.md](FLAGSHIP_D4.md) contains the full construction and
proofs. The category data come from the supplied
[H3](../B/results/r2/h3.json) and [H2](../B/results/r3/h2.json)
associators. Work on the dual of a triangular cylinder of period
at least ten, with at least two full homogeneous rows separating
modifications as in §2 there. The bulk is \(Z(\mathcal H_3)\)
or its braided equivalent \(Z(\mathcal H_2)\), hence L4.

### Two shared subgroup rows and two gapped ends, D53–54 and D61–63

On an ordinary H3 face keep D14. On an internal marked row allow
horizontal bonds of the triangulation only in
\(S=\{1,g,g^2\}\). These are the edges crossing between the two
banks in the dual net. Replace the full plaquette sum by the average
of the three subgroup shifts of all six walk colours. The two
banks share both the horizontal labels and the averaged action.
On each end keep the half face and take either \(S=\{1\}\) or
the full subgroup. The trivial associator for an outer group leg
makes the shift an exact insertion on every allowed word. Subtract
the reference colour from the others, enforce the corners on the
owned bond, and test that colour on the uniform line. This gives
the readout for the positive group in (5) of the flagship.

All physical sites have dimension at most four on a full tensor
product. Per face take the data wires, a shared reservation site
and an ordered pulse. Sum the squared vacancy and reservation
charges, the propagation forms
\(\|\psi_b-r_t V_t\psi_a\|^2\) and the single-wire readout penalties
at their clock levels, all with coefficient \(J>0\). The ratios
are \(1/3\) through step four, then one. The controlled gate is
realized by the sum of two single-wire hopping matrices in
quadrature. Consequently each expanded term uses at most two
sites. Positivity and annihilation hold for the groups. There is
no expansion in a small parameter. The additional contact matrices
have entries in \(\mathbb Q(i)\).

| Cell | Sites | Addressed pairs | Interaction data |
|---|---:|---:|---|
| Ordinary D14 | 169 | 918 | [contacts](results/contacts.json) |
| D53 interior row | 24 | 98 | [full row](results/r4/row3.json) |
| D61 inverted matching | 24 | 98 | [full row](results/r4/row3_inverse.json) |
| D54 unit bottom, top | 13, 9 | 29, 30 | [bottom](results/r4/bottom1.json), [top](results/r4/top1.json) |
| D54 subgroup bottom, top | 18, 14 | 56, 57 | [bottom](results/r4/bottom3.json), [top](results/r4/top3.json) |

At the absent bottom reservation bond use the scalar step as
specified in §5.1.
Translation along each row is exact. The gap on the entire
physical tensor product is at least \(J/14\,497\,091\) for all
allowed sizes, choices of ends and numbers of rows.

D61 inverts the group matching at the upper bank of an H3 seam.
Conjugate upper ordinary controls on the horizontal stub by the
colour swap \((1\ 2)\) and reverse the reference colour for the
two upper sides inside the row. Only four row hopping matrices
change. Denote the two walls by \(M_\epsilon\) for signs
\(\epsilon=+1,-1\). They have the same labelled transmission.
For walk exteriors \((g,1,1,g,1,1)\) their local ranks are zero
and one, respectively.

The intrinsic distinction uses the two-sided module actions.
On the three simples \(m\) where \(\rho m\) and \(m\rho\) are
both simple, \(g m g\) fixes none for D53 and all three for D61.
Balancing over the intermediate pointed category and resolving
the two orbits of H3 gives
\[
 M_\epsilon\boxtimes_{\mathcal H_3}M_\delta\simeq M_+\oplus M_-
 \quad\text{for every pair of signs}.
\]
See [§7.5](FLAGSHIP_D4.md), [action tables](results/r4/walls.json)
and the [independent orbit and disk checks](scripts/check_d4_twist.py).

### H3–H2 Morita wall and the module reduction, D55

The correct algebra for H3–H2 is \(1+g+g^2\).
The dual of \(1+\rho\) in H2 is H1. The H3–H2 interface is
invertible. For non-invertible Haagerup interfaces use D53 or D61.
[The mixed table](results/r4/link.json) is obtained by resolving
balanced tensor products over the group algebra in H3. All
diagonal entries agree with B after reversing the H2 colour.
Put the two types of row next to each other, put one of the two
mixed simples on crossing bonds and include a vertex digit for
multiplicity up to three. The full central plaquette projector
is read by rotating vertex charts, merging five times and testing
the unit tail and the dimension line.

Use the same physical Hamiltonian with the [six circuit plans](results/r4/program.json)
and the exact expansion of §5.3. Attenuate through step seven on all
faces including short rows. Padding the ordinary paths to 296,208
positions gives at most 148,125 sites and 444,332 addressed pairs
per ordinary cell with gap at least \(J/5\,193\,753\,052\,299\).
This implementation allows D53–54 in either material. For arbitrary
unitary modules or bimodules, §1 gives the reduction from complete
coherent action data by [D30](THEOREM_COMPILER.md). It assumes
bounded sizes and overlap, positive compatible traces, and a nonempty
vacuum on the chosen surface. The uniform gap then follows for
each fixed input. The explicit costs above concern the Haagerup
construction only.

### Exact solution, checks and physical limits

The vacancy and ownership differences are conserved. Wrong sectors
cost \(J\) or more. In the zero sector the controlled unitary
dressing removes the hops on the data. Root reachability and
the pulled-back failures give exactly the legal clock vacuum times
the logical vacuum and clean work before this dressing. Conditional
resampling and the resistance comparison of §6 control the gap
uniformly, including partial-height faces and dirty data. A
bounded-range gapped path removes the clock. This is R0 for the
ground spaces and gap. There is no solution of the full excited
spectrum or claimed perturbative stability radius.

Write the vacuum columns as \(B=[1+\pi_1+2\pi_2,1+\pi_1+2\sigma_1]\).
The native Morita identification exchanges \(\pi_2,\sigma_1\)
by \(P\). On cutting a shared row the remaining single holonomy
and stabilizer projection give
\(W=R R^t=\boldsymbol 1_{2\times2}\oplus 2I_4\oplus0_6\)
where the first block has all entries one. Thus the tunnelling
rank is five. With \(k\) shared rows and parity \(\epsilon\)
of material changes, the exact annulus matrix is
\[
 B^t P^\epsilon W^k B =
 2^k\begin{cases}
 \left(\begin{smallmatrix}6&2\\2&6\end{smallmatrix}\right)&\epsilon=0,\\
 \left(\begin{smallmatrix}2&6\\6&2\end{smallmatrix}\right)&\epsilon=1 .
 \end{cases}
\]
[Labelled matrices](results/r4/channels.json) follow from the
two central actions and the tube decomposition in §7. Dimensions
alone would leave the labelled transmission ambiguous.
The bulk identification uses the entire fusion-category input
and Morita equivalence. Matrix arithmetic alone is insufficient.

[Independent replay](scripts/replay_d4.zsh) covers both diagonal
inputs, 1,461,888 pentagon coordinates, 6,171,984 adjacent cuts
and 197,424 exterior cases by open tensor identities and per-word
tests. It checks the six short contact templates and the six
compact recoupling programs. The large program uses a proved QR
expansion with checked gate identities. Its fully expanded matrix
products have not been independently multiplied. The
[annular check](scripts/check_d4_annulus.py) computes 324 joint
character ranks from the two commuting pointed actions.

[ECONOMY §§6–7](ECONOMY.md) gives lower bounds on the inverse
gap in hopping units for arbitrary pair parents of the specified
clock codes. It permits even terms coupling to illegal clock states.
It does not establish a minimum cell size across different encodings.
[NOVELTY.md](NOVELTY.md) compares prior wall Hamiltonians, the
published condensation channels and exact locality reductions.
The candidate contribution is the microscopic realization with
the stated gap. Programmable trapped-ion qudits are a conceivable
platform. The strong P criterion remains open because even D53
retains D14's large bulk, many addressed bonds and unprotected
irrational coefficients. The immediate design problem for D55 is
a short coherent mixed recoupling implementation that keeps all
multiplicity phases.
