# An exact unitary categorification of the rank-six fusion ring R′(4)

Certificate version 1 · 4 November 2026

## Certified statement

**Theorem.** The exact fusion and associator data in
[`category.spec.json.xz`](category.spec.json.xz), evaluated at
$w=\exp(\pi i/12)$, define a fusion category $\mathcal C_+$ over
$\mathbb C$. The positive forms in
[`unitary-witness.json`](unitary-witness.json) make this category unitary.
Its Grothendieck ring is $R'(4)$, its rank is six, its maximum fusion
multiplicity is four, and

$$
\operatorname{FPdim}(\mathcal C_+)=72+48\sqrt2.
$$

The complete category payload has SHA-256

```text
2abe16a8a182645005751102a91cf821dc026bb687b1f9da86bc2003edea4abc
```

This is a finite, exact existence certificate with a mathematical
reconstruction argument. Its executable verifier rechecks the witnesses;
it does not accept a recorded verdict as a proof. The mathematical
reconstruction and its relation to unitarity are explained below.

## 1. Fusion ring and underlying linear category

The ordered simple labels are

$$
I=(1,g,h,gh,X,Y).
$$

The first four form the group $C_2\times C_2$. Its action on the two
remaining labels is

$$
gX=Xg=Y,\quad gY=Yg=X,\quad
hX=Xh=X,\quad hY=Yh=Y.
$$

The other products are

$$
X^2=Y^2=g+gh+4X+4Y,\qquad
XY=YX=1+h+4X+4Y.
$$

Together with the unit these equations determine every coefficient
$N_{ab}^{c}$. The duality involution is

$$
1^*=1,\quad g^*=g,\quad h^*=h,\quad(gh)^*=gh,
\quad X^*=Y,\quad Y^*=X.
$$

The verifier compares the entire supplied tensor to these relations and
checks associativity, unit pairing and Frobenius reciprocity. There are
216 tensor positions, 48 nonzero positions and 1,296 ring-associativity
equations. The positive dimension character is

$$
d_1=d_g=d_h=d_{gh}=1,\qquad d_X=d_Y=4+3\sqrt2.
$$

All 36 equations $d_a d_b=\sum_c N_{ab}^{c}d_c$ are checked exactly.
Their positive solution gives the Frobenius--Perron dimensions, and the
sum of squares is $72+48\sqrt2$.

For reconstruction, start with the category of finite direct sums of
these six simples, with $\operatorname{Hom}(a,b)=\delta_{ab}\mathbb C$.
Set $V_{ab}^{c}=\mathbb C^{N_{ab}^{c}}$ and define the tensor product
using these multiplicity spaces. Equivalently, on tuples of vector spaces,

$$
(A\otimes B)_c=\bigoplus_{a,b\in I}A_a\otimes B_b\otimes V_{ab}^{c}.
$$

This supplies a finite semisimple linear category with a simple unit.
The remaining obligations are coherent associativity, rigidity and a
compatible positive dagger structure.

## 2. Exact coefficients and basis conventions

All supplied $F$ coordinates lie in

$$
K=\mathbb Q[w]/(w^8-w^4+1),\qquad
w=\frac{\sqrt6+\sqrt2+i(\sqrt6-\sqrt2)}4=\exp(\pi i/12).
$$

An eight-entry rational vector specifies $\sum_{j=0}^7 q_jw^j$.
Complex conjugation is $w\mapsto w^{-1}$. The verifier checks the
irreducibility of the polynomial, the exact order 24 of $w$, and the
radical identities used in the positive-form witness. No decimal
coefficient or numerical tolerance occurs in an acceptance equation.

For fixed $a,b,c,d$, define

$$
L_{abc}^{d}=\bigoplus_e V_{ab}^{e}\otimes V_{ec}^{d},\qquad
R_{abc}^{d}=\bigoplus_f V_{bc}^{f}\otimes V_{af}^{d}.
$$

Rows of the stored matrix $F_d^{abc}$ are indexed by $(e,i,j)$ in $L$;
columns by $(f,k,\ell)$ in $R$. Intermediate labels follow the order
$I$, and all multiplicity indices start at one. **The stored matrix maps
right-tree coefficient columns to left-tree coefficient columns.** Thus
the associator from the left-associated object to the right-associated
object is represented by $(F_d^{abc})^{-1}$. This direction fixes the
pentagon, snake and metric equations in this certificate.

A JSON key

```text
a|b|c|d|e|f|i|j|k|ell
```

specifies the corresponding matrix entry. Every admissible nonunit entry,
including every zero, is supplied. There are 19,257 such entries. With
the convention-fixed unit entries there are 19,744 coordinates in 400
nonempty square blocks:

| Matrix size | Number of blocks |
|---:|---:|
| 1 | 256 |
| 4 | 128 |
| 32 | 8 |
| 34 | 8 |

Unit constraints are identities. For admissible indices the entries with
an input equal to $1$ are

$$
\begin{aligned}
[F_d^{1bc}]_{(e,i,j),(f,k,\ell)}
 &=\delta_{e,b}\delta_{f,d}\delta_{j,k},\\
[F_d^{a1c}]_{(e,i,j),(f,k,\ell)}
 &=\delta_{e,a}\delta_{f,c}\delta_{j,\ell},\\
[F_d^{ab1}]_{(e,i,j),(f,k,\ell)}
 &=\delta_{e,d}\delta_{f,b}\delta_{i,\ell}.
\end{aligned}
$$

The fusion bounds force the remaining unit-adjacent indices to one.
These entries may be omitted from storage. Any explicitly supplied
redundant entry must agree with them. The verifier rejects missing
nonunit entries, out-of-range indices, duplicate keys and contradictory
unit entries. This also fixes the triangle identities.

## 3. Complete pentagon verification

For four input simples $a,b,c,d$ and total fusion outcome $e$, the two
endpoint tree bases are indexed by

$$
(f,g,m_1,m_2,m_3)\quad\text{and}\quad(l,k,n_1,r_1,r_2),
$$

corresponding respectively to $(((ab)c)d)$ and $(a(b(cd)))$.
The checked identity is

$$
\begin{aligned}
&\sum_{n_2}
[F_e^{fcd}]_{(g,m_2,m_3),(l,n_1,n_2)}
[F_e^{abl}]_{(f,m_1,n_2),(k,r_1,r_2)}\\
&=\sum_{h,s_1,s_2,t_1}
[F_g^{abc}]_{(f,m_1,m_2),(h,s_1,s_2)}
[F_e^{ahd}]_{(g,s_2,m_3),(k,t_1,r_2)}
[F_k^{bcd}]_{(h,s_1,t_1),(l,n_1,r_1)}.
\end{aligned}
$$

Every index runs over its full admissible fusion-space range. The
portable verifier composes both paths separately, row by row, using
exact sparse linear algebra. Unlisted positions of a resulting sparse
row mean exact zero, and the full endpoint basis is checked. In
particular, it explicitly evaluates pentagons containing unit inputs.

The complete domain comprises **3,168 matrix identities, 25,920
fusion-tree rows and 2,738,304 scalar coordinates**. All identities
hold in $K$. No sampled equation, approximate residual or truncated
fusion sum is used.

The original maintained Julia verifier separately checked the same
complete input and returned `PROVED`. Its earlier receipt and the
hashes of its 40 source files are included as
[`maintained-nf-receipt.json`](maintained-nf-receipt.json) and
[`maintained-verifier-sources.json`](maintained-verifier-sources.json).
The new Python replay does not import that verifier or consume its
positive verdict.

The maintained verifier was also rerun while assembling this certificate;
[`maintained-nf-fresh-replay.json`](maintained-nf-fresh-replay.json) records
the fresh `PROVED` result on the same payload. Assembly checks all source
hashes against the pinned revision.

## 4. Explicit duality maps

Let

$$
b_a=[F_a^{a,a^*,a}]_{(1,1,1),(1,1,1)},\qquad
\widetilde b_a=[(F_a^{a,a^*,a})^{-1}]_{(1,1,1),(1,1,1)}.
$$

Direct exact inversion checks

$$
\widetilde b_a=b_{a^*}\ne0\qquad(a\in I).
$$

The bubble values are

$$
b_1=b_h=1,\quad b_g=b_{gh}=-1,\quad
b_X=(3/2-\sqrt2)(1+i),\quad
b_Y=(3/2-\sqrt2)(1-i).
$$

Choose the coevaluation $1\to a\otimes a^*$ to be the unit-channel
inclusion with coefficient one. Choose the evaluation
$a^*\otimes a\to1$ to be the unit-channel projection with coefficient
$q_a=b_{a^*}^{-1}$. The two left-duality snake identities reduce to

$$
q_a\widetilde b_a=1,\qquad q_a b_{a^*}=1.
$$

Both are checked for all six simples. Taking the left-duality maps of
$a^*$ also supplies the right-duality maps of $a$, since the duality
involution squares to the identity. Direct sums then supply duals for
all objects. These algebraic duality maps need not be a chosen standard
unitary solution of the conjugate equations; their role here is to
establish rigidity before equipping the category with its positive
dagger structure.

The receipt records all exact evaluation coefficients. As a separate
consistency check, the paired dimensions $(b_ab_{a^*})^{-1}$ equal the
squares of the positive dimensions in Section 1. The paired-dimension
interpretation follows the convention of Fuchs--Grøsfjeld,
Eq. (3.25), cited below; the snake verification itself is explicit.

## 5. A positive metric making every associator unitary

Use the following real algebraic numbers:

$$
\begin{aligned}
A&=\frac9{17}+\frac{63}{136}\sqrt2+\frac3{17}\sqrt3
     +\frac{21}{136}\sqrt6,\\
P&=4+3\sqrt2,\\
Q&=1408+\frac{8960}{9}\sqrt2+\frac{4480}{9}\sqrt3+352\sqrt6,\\
R&=\frac{27}{40}-\frac9{20}\sqrt2+\frac9{40}\sqrt3
     -\frac{27}{160}\sqrt6.
\end{aligned}
$$

Let $t$ be the positive real fourth root of $A$, and put

$$
\alpha=t,\qquad \beta=\frac RP t,\qquad
\gamma=\frac Pt,\qquad \delta=\frac Qt.
$$

All four numbers are strictly positive. On each of the forty
one-dimensional fusion spaces choose Gram matrix $1$. The remaining
eight spaces have

$$
\begin{aligned}
G_{XX}^{X}=G_{XY}^{Y}=G_{YX}^{Y}=G_{YY}^{X}
 &=\operatorname{diag}(\alpha,\alpha,\beta,\beta),\\
G_{XX}^{Y}=G_{XY}^{X}=G_{YX}^{X}=G_{YY}^{Y}
 &=\operatorname{diag}(\gamma,\gamma,\delta,\delta).
\end{aligned}
$$

The verifier binds this compact formula to every explicit entry of
[`unitary-witness.json`](unitary-witness.json). It proves positivity
using rational upper and lower bounds on $\sqrt2,\sqrt3,\sqrt6$ whose
squared endpoints are checked exactly. These enclosures are an exact
positivity proof, not floating-point estimates.

The induced tree metrics are

$$
H_L=\bigoplus_e G_{ab}^{e}\otimes G_{ec}^{d},\qquad
H_R=\bigoplus_f G_{bc}^{f}\otimes G_{af}^{d}.
$$

For every associator block the checked equation is

$$
(F_d^{abc})^\dagger H_L F_d^{abc}=H_R.
$$

The replay checks all **400 blocks and 19,744 entries**, including the
unit blocks, in $K[t]/(t^4-A)$. It retains the four coefficients of
$1,t,t^2,t^3$ and requires each residual coefficient to vanish. The
check is valid upon evaluation at the specified positive root even
without asserting that $t^4-A$ is irreducible over $K$.

Because $H_L,H_R$ are positive definite and the blocks are square,
every $F$ is invertible. An explicit orthonormal presentation is given by

$$
U_d^{abc}=H_L^{1/2}F_d^{abc}H_R^{-1/2},\qquad U^\dagger U=I.
$$

The square roots here are the positive diagonal square roots. They
come from one choice of basis on each binary fusion space, rather than
independent changes on unrelated triple spaces. Thus the transformed
associators remain coherent.

Equip the underlying multiplicity spaces with these positive forms,
and the finite direct sums and tensor products with their induced
Hilbert structures. Morphisms carry the Hilbert adjoint. Tensoring
morphisms respects this adjoint, and all unit and associativity
constraints are unitary. Together with Sections 1--4 this constructs
a rigid finite semisimple $C^*$-tensor category with simple unit:
a **unitary fusion category**. This is also the criterion stated in
Galindo, Remark 2.2(2).

## 6. Relation to the original nonunitary construction

The original rank-six parent is retained in
[`original-parent.json.xz`](original-parent.json.xz).
[`provenance.json`](provenance.json) specifies its source archive,
record name, Git commit and hashes. Assembly checked the extracted
record against that pinned source archive.

The new data satisfy

$$
N_+=N,\qquad F_+=\sigma_5(F),\qquad \sigma_5(w)=w^5.
$$

The replay checks this relation on every one of the 19,257 supplied
$F$ coordinates. It also recomputes the original paired dimensions
and their sum $72-48\sqrt2$. Thus the construction is a Galois change
of the complex category. It must not be described as a basis change
that makes the original nonunitarizable category unitary.

The certificate for $\mathcal C_+$ stands on its directly rechecked
pentagons and positive forms. It does not infer unitarity merely from
Galois conjugation or from equality of categorical and FP dimensions.

The rank-twelve extension is not an input to the certified theorem.
Its unitarity is not established by this certificate.

## 7. Replay and integrity

The folder is portable. From a Python 3.12 environment, install the
pinned arithmetic dependency and run:

```sh
python -m pip install -r requirements.txt
python verify.py --negative-controls --output replay.json
```

The replay needs no network access after dependency installation, no
Julia installation, no project database and no temporary research
directory. It resolves inputs relative to its own file, so it may be
called from any working directory. `replay.json` is a newly computed
receipt. The verifier checks file hashes and then recomputes the
mathematical conditions; hashes alone are not mathematical evidence.

The eight adverse controls reject a missing admissible $F$ entry, a
corrupted $F$ entry through pentagon and metric checks separately, an
incorrect identity metric, a negative Gram coefficient, a missing
Gram block, a contradictory strict-unit entry, and an altered fusion
tensor. All checks use explicit exceptions, so Python's `-O` option
does not disable acceptance conditions.

The independent Python implementation and the maintained Julia
implementation share the FLINT arithmetic backend. They use different
equation traversal and arithmetic representations, but are not
independent arithmetic libraries. This is an exact computational
certificate accompanied by a reconstruction proof, not a Lean proof
or an external mathematical review.

## 8. Literature dependencies and novelty scope

| Source | Precise use and checked hypotheses |
|---|---|
| [Galindo, *On braided and ribbon unitary fusion categories*, arXiv:1209.2022v3, Remark 2.2(2)](https://arxiv.org/html/1209.2022v3) | A fusion category whose $F$ matrices are unitary in compatible bases is unitary. Sections 1--4 establish a fusion category; Section 5 supplies those bases. The direct reconstruction above also explains the dagger structure. |
| [Fuchs--Grøsfjeld, *Tetrahedral symmetry of 6j-symbols in fusion categories*, arXiv:2106.16186v1, Section 3.2 and Eq. (3.25)](https://arxiv.org/pdf/2106.16186v1) | Interpretation of the vacuum-channel bubbles and paired dimensions. The direction of $F$ is declared in Section 2, and both snake identities are independently evaluated. No pivotal structure is assumed for the paired-dimension calculation. |
| [Etingof--Nikshych--Ostrik, *On fusion categories*, arXiv:math/0203060v11, Section 8.4](https://arxiv.org/pdf/math/0203060v11) | Unitarity implies pseudo-unitarity, explaining why the original global-dimension mismatch obstructs unitarizability. This obstruction is contextual; the positive theorem for $\mathcal C_+$ uses its explicit metric. |
| [Meng--Yu, *Classification of some $\mathbb Z/2\mathbb Z\times\mathbb Z/2\mathbb Z$-quadratic fusion categories of rank 6*, arXiv:2608.06064v1, Theorem 1.1, Section 4 and the paragraph before Conjecture 5.9](https://arxiv.org/html/2608.06064v1) | Identifies $R'(4)$ and explicitly leaves its categorifiability unresolved. The fusion presentation in Section 1 is the non-self-dual $R'(4)$ case. Their constructed $R'(2)$ is a different ring. This is prior-art context, not an input to the coherence proof. |

The scientific existence claim is that **$R'(4)$ admits a unitary
categorification**. The accompanying literature assessment supports
describing this construction as new to our knowledge. Priority is an
open-world literature judgment, not a theorem proved by the finite
verifier. This certificate does not classify all categorifications of
the ring, prove uniqueness, or establish a new Morita class.

Once this theorem holds, the standard unitary Drinfeld-centre
construction supplies a UMTC. The additional rank-52 centre and
rank-26/rank-16 sector calculations have separate certificates. Their
full $F,R$ presentations and their separate novelty questions are not
part of the present unitary-fusion-category theorem.
