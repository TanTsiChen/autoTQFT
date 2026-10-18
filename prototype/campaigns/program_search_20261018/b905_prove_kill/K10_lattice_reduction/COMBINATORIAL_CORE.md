# K10: exact finite statements for formalization

**Status.** Statement L below is OPEN. Its reduction from the lattice-VOA question is proved in `K10_REPORT.tex`; its inequality is not proved. Statements W and S are proved there from the supplied Lean core. No counterexample to L is claimed. The sign-code replacement without lift data is false, even for an anomaly-free cyclic action on $V_{E_8}$.

## L. The lattice matrix-and-phase inequality (the actual remaining problem)

All vectors are columns. Let $c>0$ be divisible by 8 and let $G$ be a symmetric positive-definite integral $c\times c$ matrix with even diagonal and determinant 1. Let $A=\mathbb F_2^r$, with $0\le r\le 2c$, and put $m=2^{r+1}$. Positivity means positive definiteness over the rationals/reals, not entrywise positivity.

Define the integral matrix $C$ by

\[
C_{ij}=G_{ij}\ (i>j),\qquad C_{ii}=G_{ii}/2,\qquad C_{ij}=0\ (i<j).
\]

Thus $C+C^t=G$. For an integral isometry $S$ of $G$, define a function on integer columns, depending only on their residues modulo 2,

\[
F_S(x)=\sum_{i<j}(C-S^tCS)_{ij}x_ix_j\pmod2.
\]

Data and hypotheses:

1. For every $a\in A$, give an integral $c\times c$ matrix $S_a$ and $t_a\in(\mathbb Z/m)^c$, with
   \[
   S_0=I,\quad t_0=0,\quad S_a^tGS_a=G,\quad S_{a+b}=S_aS_b.
   \]
2. For every $a,b\in A$ and coordinate $i$, require the following equality in $\mathbb Z/m$:
   \[
   t_{a+b,i}=t_{b,i}+\sum_j t_{a,j}(S_b)_{ji}
                   +(m/2)F_{S_a}(S_b e_i).
   \]
   In the last term, embed the bit $F$ as 0 or 1. These equations retain **all squares and commutators**; they are not an assumption that the ambient normalizer extension splits.
3. Faithfulness: if $S_a=I$ and $t_a=0$, then $a=0$. The map $a\mapsto S_a$ itself need not be injective.
4. For each $a$, choose an integral matrix $U_a$ whose columns are a **basis of the full saturated integer kernel**
   \[
   \{x\in\mathbb Z^c:(S_a-I)x=0\}.
   \]
   Write $d_a=\operatorname{rank}U_a$, $H_a=U_a^t G U_a$, and let $u_j$ denote column $j$ of $U_a$. Define $b_a\in\{0,1\}^{d_a}$ by
   \[
   \langle t_a,u_j\rangle+(m/2)F_{S_a}(u_j)
       \equiv(m/2)b_{a,j}\pmod m.
   \]
   The existence and uniqueness of these bits follow from hypothesis 2 with $b=a$; they can instead be included explicitly in a Lean structure.
5. For every $a\ne0$, impose the exact rational congruence
   \[
   \boxed{\quad c-d_a+2b_a^tH_a^{-1}b_a\in8\mathbb Z.\quad}
   \]
   When $d_a=0$, use the empty matrix and take the quadratic term to be zero. Do not round rational entries, and do not substitute the unshifted oscillator condition $8\mid(c-d_a)$.

**Conclusion to prove (or refute):**

\[
\boxed{8r\le5c.}
\]

The basis condition in item 4 is essential. A finite certificate for it is: $(S_a-I)U_a=0$, full rational kernel rank, and gcd of maximal minors of $U_a$ equal to 1. The rank-zero case uses gcd 1 for the unique empty minor. Thus no quantification over infinitely many lattice vectors is needed to verify an instance. For fixed $G,c,r$, $O(G)$ and all phase choices are finite. This is an integer-matrix finite-data problem, not yet a binary-code-only reformulation; no bound on all Gram-matrix entries is asserted here.

### Why this is the correct core

The lattice cocycle is $\epsilon(x,y)=(-1)^{x^tCy}$. The lifted action is

\[
g_a(e^x)=\exp\left(\frac{2\pi i}{m}
 [t_a\cdot x+(m/2)F_{S_a}(x)]\right)e^{S_ax},
\]

with $S_a$ acting on Heisenberg oscillators. Item 2 is precisely the group law, checked on a lattice basis because the ratio of two lifts of the same isometry is a character. The fixed momentum shift is

\[
s_a=\tfrac12U_aH_a^{-1}b_a,
\qquad
\rho(g_a)\equiv\frac{c-d_a}{16}
                 +\frac{b_a^tH_a^{-1}b_a}{8}\pmod{\tfrac12\mathbb Z}.
\]

Thus item 5 is exactly type zero for each involution. All cyclic restrictions detect the anomaly for $A$, so the constructed action is anomaly-free. Conversely every elementary lattice-VOA action can be conjugated into a torus normalizer. A further torus conjugation makes all lift phases $m$-th roots of unity: square the lift phases to obtain a character-valued 1-cocycle, sum it over $A$, and use divisibility of the torus to kill its $2|A|$-th powers. Both arguments are proved in the report.

The restriction $r\le2c$ loses nothing: the toral kernel has rank at most $c$, and the faithful real sign representation of its elementary lattice image gives image rank at most $c$. The case $c=0$ is trivial separately.

**Suggested formalization order:** cocycle/lift equations; primitive fixed lattices and projection; the rational congruence; then the inequality. Do not treat the final inequality as an axiom and report B905 proved. No VOA definition is needed to state L.

## W. Weighted Liu master bound (proved, immediate formalization target)

Let $J$ be a finite set, with strictly positive integer weights $w_j$. Let $P,I\le\mathbb F_2^J$, $I\le P$, and let

\[
\operatorname{wt}_w(x)=\sum_{j:x_j=1}w_j.
\]

Assume $4\mid\operatorname{wt}_w(p)$ for every $p\in P$, and $4\mid\operatorname{wt}_w(ip)$ for every $i\in I,p\in P$, where multiplication is coordinatewise. Then

\[
\boxed{8(\dim P+\dim I)\le5\sum_jw_j.}
\]

Proof: replace coordinate $j$ by $w_j$ identical copies. The replication map is injective and linear, preserves products, and takes weighted weight to Hamming weight. Apply `B905.Codes.master_bound` with support word 1. For a weighted triply-even code $D$, take $P=I=D$; polarization gives the intersection hypothesis. Hence $16\dim D\le5\sum_jw_j$.

Zero weights require puncturing them and assuming the puncturing is injective on $P$; omitting that condition makes the statement false.

**Unproved bridge:** the actual eigenspace/toral/lift data in L have not been converted into such $P,I$ of total weight $c$ with $r\le\dim P+\dim I$. The example in `results/lattice_checks.json` shows that merely taking the isometry sign code does not supply the hypotheses.

## S. Semispin numerical bound (proved; useful separate target)

Let $N\ge32$ be divisible by 16. Let $s\ge0$, $\varepsilon\in\{0,1\}$, $d=2^{s+\varepsilon}\mid N$. Let $D\le\mathbb F_2^{N/d}$ be a code all of whose weights are divisible by $8/\gcd(8,d)$. Then

\[
2s+\varepsilon+\dim D-1\le5N/16.
\]

For $d=1$, use Liu. For $d=2$, use the doubly-even self-orthogonal bound. For $d=4$, use the even-code bound $\dim D\le N/4-1$. For $d\ge8$, use $\dim D\le N/d$. Writing $t=s+\varepsilon$, the resulting upper bounds are

| $t$ | Upper bound |
|---|---|
| 0 | $5N/16-1$ |
| 1 | $N/4+1$ |
| 2 | $N/4+2$ |
| 3 | $N/8+5$ |
| $\ge4$ | $N/2^t+2t-1$ |

For $t=4,5$, check $N=32$ and use the positive slope of $5N/16-N/2^t$. For $t\ge6$, use $N\ge2^t$ and $2t\le5\cdot2^{t-4}$, proved by induction from $t=6$. The report proves that arbitrary center-omitting anomaly-free elementary subgroups of $\operatorname{HSpin}(N)$ produce exactly such data. Center-containing subgroups give triply-even codes of length $N$ and dimension equal to the group rank.

Consequently $r_2^0(V_{D_{8m}^{+}})=5m$ for all $m\ge1$, using the separate standard $E_8$ involution argument at $m=1$. This does not settle L for general lattices.
