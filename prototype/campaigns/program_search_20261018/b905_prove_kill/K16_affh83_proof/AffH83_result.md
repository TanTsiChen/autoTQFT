# AffH83: proof by a doubly-even code of length 16

**PROVED as a paper theorem, with exact finite checks.** The argument below
proves `B905.LatticeL.R29.AffH83`, including its nonzero-restriction case.
It does not claim a completed Lean proof. The supplied Lean files are
unchanged; the root-algebra/Spin bridge still requires formalization.

This is option **(b)** of the task. It uses the explicit root algebra and
the Spin(16) centralizer established in Lemmas 1–4 of the supplied
[K15 proof](K15_NoP53_proof.md). It does not use its NoP53 conclusion, a
classification of elementary abelian subgroups, or the proposed E7 × SU(2)
heuristic. The new obstruction is an elementary theorem about binary codes.
The scripts reproduce the finite root-algebra, D8, half-spin, and toral-orbit
identities used in that bridge, and independently check the code calculations.

## 1. Statement and the key obstruction

Let $A=\mathbb F_2^8$, let $L$ be a faithful lifted action on a positive
definite, even, unimodular lattice of rank 8, and let

\[
\tau(a)=\begin{cases}0&\operatorname{TypeZero}(F,a),\\1&\text{otherwise.}\end{cases}
\]

Then there is no subspace $P\le A$ of dimension 3 such that

\[
\tau(x+p)=\tau(x)+\tau(p)\qquad(x\in A, p\in P).
\tag{1}
\]

The proof has two main steps.

1. Choose a nonzero $z\in P$ with $\tau(z)=0$. After normalizing this
   involution in the root algebra, the action gives a **doubly-even binary
   code $C\le\mathbb F_2^{16}$ of dimension 8**. The space $P$ gives a
   three-dimensional affine radical of $q_C(c)=\operatorname{wt}(c)/4\pmod2$.
2. For every such code, the full affine radical of $q_C$ has dimension at
   most 2 and $q_C$ vanishes on it.

For the previously open case alone, the second step is especially short:
an affine direction of value 1 has weight 4 or 12. Complement it to weight
4. Every codeword must have four equal coordinates on that support.
Self-duality then puts a weight-2 word in the code, contradicting double
evenness. Section 5 also proves the dimension bound, so the proof covers
the linear case without invoking NoP53.

## 2. The precise root-algebra bridge

First transport the Gram matrix to `E8Data.G` using
`R12.gramData8_equiv_E8_unimodular`. The existing
`R29.abit_trans` preserves $\tau$, so it suffices to work on this lattice.

Write $G=E8Data.G$, $C_0=\operatorname{lowerC}(G)$, and

\[
R=\{\alpha\in\mathbb Z^8:\alpha^TG\alpha=2\},\qquad
\epsilon(\alpha,\beta)=(-1)^{\alpha^TC_0\beta}.
\]

Use the 248-dimensional complex algebra

\[
\mathfrak g=(\mathbb C\otimes\mathbb Z^8)
       \oplus\bigoplus_{\alpha\in R}\mathbb C e_\alpha
\]

with brackets

\[
[h,h']=0,\quad [h,e_\alpha]=(h,\alpha)e_\alpha,\quad
[e_\alpha,e_{-\alpha}]=-\alpha,\quad
[e_\alpha,e_\beta]=\epsilon(\alpha,\beta)e_{\alpha+\beta}
\]

in the root-sum case, and zero in the other root-root cases. Its compact
conjugation is $\sigma(h)=-\bar h, \sigma(e_\alpha)=e_{-\alpha}$.
Let $K$ be the group of complex linear Lie automorphisms commuting with
$\sigma$. These are concrete finite-dimensional matrix automorphisms.

Here are the exact facts from K15 that are needed, stated for arbitrary rank.

**Bridge lemma.**

* Every `LiftedAction E8Data.G r` gives a faithful homomorphism
  $\rho:\mathbb F_2^r\longrightarrow K$. Its trace is `trc L rootE8`.
* Every nonidentity type-zero element of this action is conjugate in $K$
  to the element $z_0$ which fixes the Cartan and the 112 D8 roots and
  negates the 128 half-integer roots.
* There is a surjection
  \[
  \theta:\operatorname{Spin}(16)\longrightarrow C_K(z_0),\qquad
  \ker\theta=\{1,c\},\quad\theta(-1)=z_0,
  \tag{2}
  \]
  where $c=\gamma_1\cdots\gamma_{16}$, $\gamma_i^2=-1$.
  The vector representation
  \[
  p:\operatorname{Spin}(16)\longrightarrow SO(16)
  \]
  has kernel $\{1,-1\}$ and $p(c)=-I$.
  On $\mathfrak g=\mathfrak d\oplus\mathfrak s$, the two summands are
  $\mathfrak d\cong\mathfrak{so}(16,\mathbb C)\cong\Lambda^2\mathbb C^{16}$
  and the even half-spin module of dimension 128. The involution $z_0$
  has signs $+1,-1$ on these summands.

For clarity, these facts concern **all** of the centralizer, not only
monomial elements. They are mathematical lemmas proved in the supplied
K15 text, not declarations already present in the supplied Lean API.
Their proofs have the following concrete content.

For the first fact put $m=2^{r+1}$, $\zeta=e^{2\pi i/m}$, and

\[
\rho(a)h=S_a h,\qquad
\rho(a)e_\alpha=\zeta^{\phi_a(\alpha)}e_{S_a\alpha},\qquad
\phi_a(x)=t_a\cdot x+2^rF_{S_a}(x)\pmod m.
\tag{3}
\]

`K11.phase_add` proves bracket preservation and `K11.phase_cocycle`
proves the group law. The simple roots and the Cartan prove faithfulness.
On a fixed root the phase is 0 or $m/2$, so its contribution is exactly
`sgnZ`; this proves the trace identity. These calculations do not depend
on the rank being 5 in the original K15 exposition; here $m=512$.

For normalization, K15 Lemma 2 uses `R13.classify_invol` to put the lattice
involution into a product of orthogonal root reflections. The root SU(2)
matrices turn the lifted element into a toral involution. Its trace is
−8, so its dual bit vector is among the 135 nonzero singular vectors.
The simple-reflection orbit of the phase vector $e_0$ consists of all
135. The certificate here supplies and verifies that orbit tree and all
256 toral traces. Thus it is conjugate to $z_0$. This conjugation can
move the original Cartan; no assertion that it is an `IntEquiv` is used.

For (2), K15 Lemmas 3–4 identify the integer-root algebra with D8 and
the half-root module with $\Lambda^{\mathrm{even}}\mathbb C^8$, with
explicit signs. On this module $c$ acts as $+I$, while the scalar
−1 acts as $−I$. Plane rotations and their Clifford lifts act by
exponentials of derivations, hence preserve the entire root bracket.
The kernel of their action is precisely $\{1,c\}$.

To see that the whole centralizer is covered, restrict an automorphism
to the compact D8 algebra. Simultaneous diagonalization of commuting
real skew matrices moves its Cartan back to the standard one. An
orthogonal automorphism of the D8 root lattice is a signed permutation
of its coordinates: the shortest nonzero vectors in its dual lattice
are exactly $\{\pm f_i\}$. Preservation of the even half-spin weights
forces an even number of sign changes. A matrix in $SO(16)$, followed
by a torus element, therefore implements the restriction to D8.
After removing a Clifford lift, the residual automorphism fixes D8
pointwise. The half-spin weights are distinct and their root-action
graph is connected; thus this residual map is scalar on the half-spin
module. Its nonzero bracket into D8 makes that scalar $\pm1$.
Both possibilities already occur, as $1,z_0=\theta(-1)$.
This proves surjectivity, including possible disconnected components.

The scripts check the bracket signs for all D8 root pairs, all D8/half-spin
pairs, and the connected graph with 128 vertices and 3,584 directed edges.
They also check Jacobi and compact conjugation in the full root algebra.
The universal phase, normalization, and centralizer arguments remain
proofs, rather than finite enumeration of arbitrary complex matrices.

Finally, `R16.trc_eq_E8` gives

\[
T(a):=\operatorname{tr}_{\mathfrak g}\rho(a)=
\begin{cases}
248&a=0,\\
-8&a\ne0, \tau(a)=0,\\
24&\tau(a)=1.
\end{cases}
\tag{4}
\]

## 3. A type-zero period forces a diagonal code

Suppose (1) holds. It makes $\tau|_P$ linear. Its kernel has dimension
at least 2, so choose $0\ne z\in P$ with $\tau(z)=0$. In particular

\[
\tau(a+z)=\tau(a)\quad\hbox{for every }a\in A.
\tag{5}
\]

Conjugate the action so that $\rho(z)=z_0$, and identify $A$ with its
faithful image. Define its full inverse image

\[
\widetilde A=\theta^{-1}(A)\le\operatorname{Spin}(16).
\]

It has order $2\cdot256=512$, and contains $1,-1,c,-c$.

Take $g\in\widetilde A$, put $a=\theta(g)$ and $Q=p(g)$. Because
$a^2=1$,

\[
g^2\in\{1,c\},\qquad Q^2\in\{I,-I\}.
\tag{6}
\]

If $a\notin\{1,z_0\}$, both $a$ and $az_0$ are nonidentity, and
(4)–(5) give equal traces. Since $z_0$ has signs $+1,-1$,

\[
\operatorname{tr}_{\mathfrak d}(a)
=\frac{T(a)+T(az_0)}2\in\{-8,24\}.
\tag{7}
\]

For any $16\times16$ matrix,

\[
\operatorname{tr}(\Lambda^2Q)
=\frac{(\operatorname{tr}Q)^2-\operatorname{tr}(Q^2)}2.
\tag{8}
\]

This identity follows by summing the diagonal two-by-two minors. If
$Q^2=-I$, orthogonality gives $Q^T=-Q$, so its trace is zero and the
right side of (8) is 8, contradicting (7). Therefore $Q^2=I$. If $a\in\{1,z_0\}$,
its four possible lifts are $\pm1,\pm c$, and again $Q^2=I$.

Thus **every** element of $p(\widetilde A)$ is an orthogonal involution.
This is a subgroup, so it is abelian: for any two elements, the fact that
each of $Q,R,QR$ squares to $I$ implies $QR=RQ$.
All are symmetric, and a common orthonormal basis diagonalizes them.
Choose that basis oriented; changing the sign of one basis vector if
necessary preserves all diagonal matrices. It is therefore a valid
$SO(16)$ change of coordinates with a Clifford lift.

In this basis identify $p(\widetilde A)$ with the binary linear code

\[
C=\{d\in\mathbb F_2^{16}:\operatorname{diag}((-1)^{d_i})
                         \in p(\widetilde A)\}.
\]

Its order and dimension are

\[
|C|=\frac{|\widetilde A|}{|\ker p|}=\frac{512}{2}=256,\qquad
\dim C=8.
\tag{9}
\]

The kernel is exactly $\{1,-1\}$, both in $\widetilde A$. Also
$\mathbf1\in C$, since $c\in\widetilde A$ maps to $-I$.

For $d\in C$, put $D=\operatorname{supp}(d)$, $w=|D|$. Since the
matrix has determinant 1, $w$ is even. Its Clifford preimages are
$\pm\gamma_D$, and

\[
(\pm\gamma_D)^2=(-1)^{w(w+1)/2}=(-1)^{w/2}.
\tag{10}
\]

But the square also lies in $\{1,c\}$. The scalar −1 is neither 1
nor $c$, so (10) must be $+1$. Hence $4\mid w$ for every codeword.
The code is doubly even. In particular it is self-orthogonal, since

\[
\operatorname{wt}(u+v)=\operatorname{wt}(u)+\operatorname{wt}(v)
                      -2|\operatorname{supp}(u)\cap\operatorname{supp}(v)|.
\tag{11}
\]

Dimension 8 in length 16 now implies $C=C^\perp$.
Notice that the projective sign ambiguity has been retained throughout:
we diagonalized the full image $p(\widetilde A)$, not a purported
linear representation of $A/\langle z\rangle$.

## 4. The anomaly and its radical pass to the code

Let $\pi:\widetilde A\twoheadrightarrow C$ record the negative diagonal
coordinates, and put $q_C(d)=\operatorname{wt}(d)/4\pmod2$. We claim

\[
q_C(\pi(g))=\tau(\theta(g))\qquad(g\in\widetilde A).
\tag{12}
\]

For $\theta(g)\notin\{1,z_0\}$, the weight is 4, 8, or 12; weights
0 and 16 would make $g\in\{\pm1,\pm c\}$. Equations (7)–(8) give

| $w$ | $\operatorname{tr}Q=16-2w$ | $\operatorname{tr}_{\mathfrak d}\theta(g)$ | $w/4\pmod2$ |
|---:|---:|---:|---:|
| 4 | 8 | 24 | 1 |
| 8 | 0 | −8 | 0 |
| 12 | −8 | 24 | 1 |

Here the D8 trace equals the full trace by (5) and (7). This proves
(12) for these elements. For $\theta(g)\in\{1,z_0\}$, the weight is
0 or 16, and both sides of (12) are zero.

In fact (10) shows that every element of $\widetilde A$ has square 1;
it too is elementary abelian. The maps $\theta$ and $\pi$ may thus
be regarded as linear maps over $\mathbb F_2$.

Let $\widetilde P=\theta^{-1}(P)$. Its order is 16. Since $z\in P$,
$\ker\pi=\{1,-1\}\subset\widetilde P$. Consequently

\[
D:=\pi(\widetilde P)\le C,\qquad |D|=16/2=8,\qquad\dim D=3.
\tag{13}
\]

Using (1) and (12), and the surjectivity of $\pi$, gives

\[
q_C(x+d)=q_C(x)+q_C(d)\qquad(x\in C, d\in D).
\tag{14}
\]

This produces the forbidden code configuration. It also preserves any
nonzero value of $\tau|_P$: a lift of such an element has image $d\in D$
with $q_C(d)=1$.

## 5. The universal binary-code lemma

**Code lemma.** If $C\le\mathbb F_2^{16}$ is doubly even and
$\dim C=8$, define

\[
R_C=\{d\in C:\forall x\in C, q_C(x+d)=q_C(x)+q_C(d)\}.
\]

Then $q_C|_{R_C}=0$, and $\dim R_C\le2$.

**Proof.** The affine radical of any function vanishing at zero is a
subspace: compose two constant translation derivatives to get the
derivative in their sum. The function restricts linearly to that subspace.

By (11), double evenness makes every intersection size even, and

\[
d\in R_C\quad\Longleftrightarrow\quad
4\mid|\operatorname{supp}(x)\cap\operatorname{supp}(d)|
\quad\hbox{for every }x\in C.
\tag{15}
\]

We have $C=C^\perp$. Its all-one word belongs to $C$, since every
codeword has even weight; it also belongs to $R_C$ by (15).

There is no weight-4 word $d\in R_C$. Indeed let $I=\operatorname{supp}(d)$.
Equation (15) says $x|_I$ has weight 0 or 4 for every $x\in C$.
Thus its four coordinates are all equal. For distinct $i,j\in I$,
$e_i+e_j$ is orthogonal to every codeword. Self-duality puts this
weight-2 vector in $C$, a contradiction. There is no weight-12 word
in $R_C$ either: adding $\mathbf1\in R_C$ would give weight 4.
The remaining weights are 0, 8, 16, so $q_C|_{R_C}=0$.

If $R_C=\langle\mathbf1\rangle$, its dimension is 1. Otherwise choose
$d\in R_C\setminus\{0,\mathbf1\}$, necessarily of weight 8. Partition
the coordinates as $I=\operatorname{supp}(d)$ and $J=I^c$.
Let $C_I,C_J$ be the two projection codes. By (15), $C_I$ is doubly
even. The difference of the total weight and the weight on $I$ proves
that $C_J$ is doubly even too. Each is therefore self-orthogonal in
length 8, of dimension at most 4. But

\[
8=\dim C\le\dim C_I+\dim C_J\le4+4=8.
\]

Both dimensions are 4, both codes are self-dual, and the inclusion
$C\hookrightarrow C_I\oplus C_J$ is an equality. On this product,

\[
q_C(x_I,x_J)=q_{C_I}(x_I)+q_{C_J}(x_J),\qquad
R_C=R_{C_I}\oplus R_{C_J}.
\tag{16}
\]

For a doubly-even self-dual code of length 8, the same weight-4 argument
excludes every radical word except weight 0 or 8. Both zero and the
all-one word are in its radical, so that radical has dimension 1.
Equation (16) gives $\dim R_C=2$. This proves the lemma. ∎

Equations (13)–(14) put a three-dimensional subspace in $R_C$, which is
impossible. This completes the proof of **AffH83**.

This code lemma is universal. Its proof does not assume that the two
length-16 examples in the certificate exhaust equivalence classes. The
enumeration of length-8 codes is also a cross-check, not a substitute
for its dimension and weight arguments.

## 6. Exact checks, search spaces, and certificate

Run from this folder:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/affh83_checks.py
python scripts/check_affh83_certificate.py
```

Do not run with `python -O`: both scripts deliberately refuse it. The
first script uses NumPy on bounded small integers and SymPy for exact
matrix inverses. The second uses only the Python standard library,
imports no generator code, and recomputes its checks from the certificate.
There is no floating-point or random decision.

The following are the actual finite domains; there is no claimed count
of frame-monomial rank-8 actions or phase assignments. Pair counts give
the sizes of quantified domains; conjunctions may stop at a rejecting
witness, and the RREF enumeration prunes impossible rows.

| Check | Exact domain/size | Result |
|---|---:|---|
| E8 roots | 112 integer roots and 128 half-roots | 240 distinct norm-2 vectors |
| Bracket antisymmetry | $248^2=61,504$ ordered pairs | pass |
| Jacobi | $\binom{248}{3}=2,511,496$ distinct unordered triples | pass |
| Invariant form | 16,932 possible-support triples, with cyclic coverage | pass |
| Compact conjugation | $248^2=61,504$ ordered pairs | pass |
| D8 bracket signs | $112^2=12,544$ pairs | pass in both programs |
| Half-spin signs | $112\cdot128=14,336$ pairs | pass in both programs |
| Half-spin graph | 128 vertices, 3,584 nonzero directed edges | connected |
| Toral traces | All 256 dual bit vectors | $248^1,(-8)^{135},24^{120}$ |
| Singular orbit | 135 vertices, 8 simple reflections | one orbit; 1,080 generator edges checked |
| Clifford squares | All $2^{16}=65,536$ support masks | equation (10) |
| Weight-4 support | All $2^4=16$ patterns | only 0000 and 1111 have weight divisible by 4 |
| Length-8 doubly-even extensions containing $\mathbf1$ | dimensions 1,2,3,4: 1,35,105,30 spaces | exhaustive |
| Independent length-8 enumeration | All 200,787 RREF descriptions of 4-spaces in $\mathbb F_2^8$, pruned by necessary row conditions | exactly the same 30 codes |
| Length-8 radical tests | $30\cdot16^2=7,680$ pairs | radical $\{0,\mathbf1\}$ in every code |
| Two length-16 examples | $2\cdot256^2=131,072$ pairs | radicals of dimensions 2 and 1 |

For Jacobi, antisymmetry makes the Jacobi expression alternating, so
triples with repeated entries vanish and the listed triples suffice.
For the invariant form use $B(h,h')=(h,h')$ and
$B(e_\alpha,e_\beta)=-[\beta=-\alpha]$. The script constructs every
potentially nonzero $B([i,j],k)$ and verifies cyclic equality; this
covers zero/nonzero mismatches as well.

The two example codes are $H_8\oplus H_8$, where
$H_8=\langle255,15,51,85\rangle$ in bit-mask notation, and the code
generated by the seven pair differences
$(3\ll2j)\mathbin{\mathrm{xor}}3, 1\le j\le7$, together with 0x5555.
Their radical masks are respectively
$\{0,255,65280,65535\}$ and $\{0,65535\}$. These examples check
sharpness of the code bound; no lattice-action construction is claimed
for these examples by the scripts.

Artifacts:

* `scripts/affh83_checks.py`: generator and exact root/code checks.
* `scripts/check_affh83_certificate.py`: independent certificate verifier.
* `scripts/affh83_certificate.json`: approximately 44 KB of finite data.
* `scripts/affh83_check_output.json` and
  `scripts/affh83_independent_output.json`: recorded successful counts.

Peak resident memory was **89,161,728 bytes** for the generator and
**16,384,000 bytes** for the independent verifier, each below 4 GB.
The independent verifier recomputes the D8, half-spin, orbit, and code
identities; the exhaustive Jacobi check is performed by the generator.

### Certificate format and a sound Lean checker

The JSON format tag is `AffH83-paper-support-v1`. Its fields are:

* `gram`, `basis_twice`, `roots`: integer matrices and 240 integral root
  coordinate rows. Roots are ordered by their doubled Euclidean coordinates.
* `d8_root_signs`, `half_spin_signs`: pairs `[root_index, sign]`, with zero-based
  root indices and signs $\pm1$.
* `toral_traces`: trace at each dual mask 0 through 255, bit $i$ giving
  the character value on the $i$-th simple root.
* `singular_orbit_tree`: triples `[vertex, parent, reflection]`; the first
  is `[1,1,-1]`, and each later parent has appeared already.
* `weight_rows`: `[weight, exterior_square_trace, clifford_square, quarter_bit]`
  for every weight from 0 through 16. `quarter_bit` is used only at weights
  divisible by 4.
* `four_coordinate_patterns`, `length8_code_bases`, `length16_examples`:
  bit-mask data for the indicated code checks.

A small Lean checker can reconstruct the root bracket and matrix/exterior
operators from these definitions, then check all the stated finite domains.
Use `rootE8` for canonical indexing, or verify equality with the supplied
root list before transferring the certificates. The orbit checker only
needs an inductive invariant: every listed vertex belongs to the orbit of
1. Coverage is a test over 256 vertices. The word checker expands generator
spans by xor and evaluates the affine derivative of `weight / 4`.

The root-pair and Jacobi checks can be split into chunks for
`decide +kernel`, with a theorem combining the chunks. The output-count
files are reports, not trusted premises. Soundness must connect the
Boolean equalities to the corresponding bilinear maps and code predicates.
For the main code lemma, the universal proof of Section 5 is shorter
than an exhaustive enumeration of length-16 codes.

No finite table here is offered as a certificate for the universal
Spin-centralizer reduction by itself. That reduction is the paper proof
in Sections 2–4. In particular, `decide +kernel` can certify its finite
structure constants and orbit data; it cannot replace the proof about
arbitrary compact centralizer matrices and their Clifford lifts.

## 7. Proposed Lean statements and dependency order

The following are proposed declarations, not installed axioms or already
compiled source. Work in a new namespace, for example
`B905.LatticeL.R30`. The new elementary definitions can be:

```lean
abbrev Bin (n : ℕ) := Fin n → ZMod 2

def wt {n : ℕ} (x : Bin n) : ℕ :=
  (Finset.univ.filter fun i => x i = 1).card

def quarterBit {n : ℕ} (x : Bin n) : ZMod 2 := (wt x / 4 : ℕ)

def DoublyEven {n : ℕ} (C : Submodule (ZMod 2) (Bin n)) : Prop :=
  ∀ x ∈ C, 4 ∣ wt x

theorem code16_affRad_zero
    (C D : Submodule (ZMod 2) (Bin 16))
    (hC : DoublyEven C) (hdim : Module.finrank (ZMod 2) C = 8)
    (hD : R29.IsAffRad quarterBit C D) :
    ∀ d ∈ D, quarterBit d = 0

theorem code16_affRad_dim_le_two
    (C D : Submodule (ZMod 2) (Bin 16))
    (hC : DoublyEven C) (hdim : Module.finrank (ZMod 2) C = 8)
    (hD : R29.IsAffRad quarterBit C D) :
    Module.finrank (ZMod 2) D ≤ 2
```

Prove these from the weight/intersection identity, nondegeneracy of the
binary dot product, and the projection argument in Section 5. They need
no Lie theory and no classification of codes.

Next generalize the K15 proposed `liftAut`, `liftAut_injective`,
`liftAut_trace`, and `typeZero_conj_z` declarations from rank 5 to arbitrary
rank. Formalize (2) for the explicit root algebra, including its action
on the D8 summand. The principal new bridge statement can then hide the
intermediate Clifford definitions from subsequent lattice arguments:

```lean
theorem exists_code16_of_typeZero_period
    (L : LiftedAction E8Data.G 8) (F : FixedData L)
    (P : Submodule (ZMod 2) (Bin 8))
    (hP : R29.IsAffRad (R29.abit F) ⊤ P)
    (z : Bin 8) (hz : z ∈ P) (hne : z ≠ 0)
    (hz0 : R29.abit F z = 0) :
    ∃ C D : Submodule (ZMod 2) (Bin 16),
      DoublyEven C ∧ Module.finrank (ZMod 2) C = 8 ∧
      R29.IsAffRad quarterBit C D ∧
      Module.finrank (ZMod 2) D = Module.finrank (ZMod 2) P

theorem affH83_proof : R29.AffH83
```

The bridge theorem is exactly Sections 3–4; it is not assumed. Its most
useful intermediate assertions are: all vector lifts square to $I$,
their image has cardinality 256, all diagonal support sizes are divisible
by 4, and equation (12). The condition `z ∈ P` is essential for equality
of the two radical dimensions: it puts `-1` in the inverse image of $P$.

For `affH83_proof`, transport to E8, use `R29.kerSub` and
`R29.finrank_kerSub` (or its elementary rank-nullity proof) to choose
the nonzero $z$, apply the bridge, and contradict the code dimension
bound. When `abit` vanishes on $P$, use `kerSub_eq_of_all`; otherwise
the kernel has dimension 2. No use of `NoP53` or `E8RankBound` is needed
inside this proof of AffH83.

The already supplied theorem then gives, with its existing rank-bound
hypothesis:

```lean
theorem blockPresL_all (hE8 : R14.E8RankBound) (f : ℕ) :
    R15.BlockPresL f :=
  R29.blockPresL_all_of_affH83 hE8 affH83_proof f
```

The reference directory has no Lake project and lacks imported modules
such as `B905L_R13_E8L`, `B905L_R25_Vrep`, and `B905L_R26_Comb`.
Accordingly no end-to-end Lean compilation or kernel certification is
reported. All new mathematical steps, including the group-lift dimension
counts, are proved above; their Lean implementation is outstanding.

## 8. Consequence for the proposed kill

There is no rank-8 lifted E8 action of the required affine-radical shape.
Thus the proposed four-block rank-21 construction cannot obtain its
building block from such an action. No counterexample matrices or phases
exist for this target, so the conditional $2^{21}-1$ involution tests
are not reached. This proves AffH83 and supplies the missing input to
the stated block-preserving reduction; it is not a claim that every
remaining component of the overall B905 programme is formalized.
