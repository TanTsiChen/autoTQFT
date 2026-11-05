# From a unitary categorification of R′(4) to bosonic and fermionic topological theories

Certificate version 1 · 4 November 2026

## 1. Statement and scope

**Theorem.** The complete data and positive forms in the enclosed
[UFC certificate](ufc/certificate.md) define a unitary fusion category
$\mathcal C_+$ categorifying $R'(4)$. There are unitary braided categories
and specified inclusions

$$
Z(\mathcal C_+)\simeq\mathrm{Semion}\boxtimes\mathcal B,
\qquad
\mathcal F=\langle h\rangle'_{\mathcal B}\subset\mathcal B,
$$

with the following properties. A prime denotes the full subcategory whose
objects have trivial double braiding with the indicated objects.

| Category | Rank | Global dimension | Established structure |
|---|---:|---|---|
| $\mathcal C_+$ | 6 | $72+48\sqrt2$ | Unitary fusion category |
| $Z(\mathcal C_+)$ | 52 | $9792+6912\sqrt2$ | UMTC |
| $\mathcal B$ | 26 | $4896+3456\sqrt2$ | Prime UMTC, with $c_-=-1\pmod8$ |
| $\mathcal F$ | 16 | $2448+1728\sqrt2$ | Non-split unitary super-modular category |

Here $h^2=1$ and $\theta_h=-1$. The transparent subcategory of
$\mathcal F$ is exactly $\langle h\rangle\simeq\mathrm{sVec}$.
The inclusion $\mathcal F\subset\mathcal B$ is a specified minimal
modular extension, and $(\mathcal B,h)$ is a spin modular category.
The maximum fusion multiplicities of $\mathcal B$ and $\mathcal F$
are nine and eight, respectively.

This is an exact computational certificate accompanied by a mathematical
construction and explicit literature dependencies. The replay checks the
finite hypotheses and witnesses. The general categorical theorems in
Section 9 are mathematical inputs, not theorems formalized in this program.

All constructions start with the same uncompressed category payload:

```text
SHA-256: 2abe16a8a182645005751102a91cf821dc026bb687b1f9da86bc2003edea4abc
```

The centre and its subcategories exist by construction from this UFC.
Their complete $N,S,T$ tables are supplied and checked against that
construction. Complete $F,R$ tables for the derived categories have not
been exported. This distinction concerns an explicit coordinate
presentation, not the existence of the categories.

## 2. The unitary input and its four central lifts

The enclosed [parent proof](ufc/certificate.md) gives the full fusion
presentation on $1,g,h,gh,X,Y$, every admissible associator coordinate,
explicit duality maps, and compatible positive forms. Its replay checks
all 2,738,304 pentagon coordinates, twelve snake identities, all 400
associator isometries and all 48 positive vertex forms. This proof is
executed afresh by the top-level verifier. Its old receipt is not an input.

Put $w=e^{\pi i/12}$ and $K=\mathbb Q(w)$, with
$\Phi_{24}(w)=w^8-w^4+1=0$. All centre calculations use exact rational
coordinates in this field. The specified complex embedding is retained
from the parent certificate.

For an invertible object $z$, a right half-braiding consists of maps
$\gamma_z(a):a\otimes z\to z\otimes a$ coherent with tensor products.
In the retained bases the four lifts have the following scalar values:

| $z$ / $a$ | $1$ | $g$ | $h$ | $gh$ | $X$ | $Y$ |
|---|---:|---:|---:|---:|---:|---:|
| $1$ | $1$ | $1$ | $1$ | $1$ | $1$ | $1$ |
| $g$ | $1$ | $i$ | $-1$ | $-i$ | $-1$ | $-i$ |
| $h$ | $1$ | $-1$ | $-1$ | $1$ | $-i$ | $-i$ |
| $gh$ | $1$ | $-i$ | $1$ | $-i$ | $-i$ | $1$ |

The [witness file](data/central-lifts.json) records the original
coordinates and their $w\mapsto w^5$ transport; the table above is at
the final embedding. Every unit condition, all 192 half-braiding blocks
(672 coordinates), and all 96 central tensor-product identities are
checked against the actual $F$ data. The maps are unitary: their scalar
moduli are one, and the relevant invertible fusion vertices have unit
Gram forms in the parent witness.

The centre braiding is $c_{z,t}=\gamma_t(z)$. Consequently

$$
c_{g,g}=i,\qquad c_{h,h}=-1,\qquad
c_{h,g}c_{g,h}=1.
$$

The checked products make the invertible lifts a Klein four-group.
Thus $g$ generates a nondegenerate semion subcategory, and $h$ is a
fermion centralizing it. These are explicit central objects, not
inferences from a proposed $S$ matrix.

These lifts exhaust the central invertibles. Any invertible central
object forgets to one of the four invertibles of $\mathcal C_+$.
Two lifts of the same such object differ by nonzero scalars $\lambda_a$
satisfying $\lambda_a\lambda_b=\lambda_c$ whenever $N_{ab}^c>0$.
The $X^2$ terms $X,Y,g,gh$ force
$\lambda_X=\lambda_Y=\lambda_g=\lambda_{gh}=1$, and the $XY$ term
$h$ forces $\lambda_h=1$. Hence each lift is unique.

There is also a useful distinction between the input and its centre:
$\mathcal C_+$ itself admits no braiding. A braiding would induce the
unique central lift of $g$, and hence a semion subcategory of
$\mathcal C_+$. The nondegenerate-subcategory decomposition theorem
would give a rank-three fusion subcategory. Exhaustive closure of the
six-object fusion ring instead gives ranks $1,2,2,2,4,6$.

## 3. Why the centre is a UMTC, and what is computed

Use the unitary Drinfeld centre, which is braided equivalent to the
ordinary algebraic centre. It has a positive spherical structure and
is nondegenerate, hence is a UMTC. Equivalence is the relevant statement:
an arbitrary presentation of an algebraic half-braiding need not itself
be unitary. The four chosen lifts above are unitary directly.

The centre construction supplies coherent associators and braiding as
categorical operations. The subsequent calculation identifies its
simple objects and topological data. It does not try to establish
existence merely by solving modular relations.

The tube algebra has basis

$$
t(i,j;a,q,\mu,\nu)\in\operatorname{Hom}(a\otimes i,j\otimes a),
\quad
1\leq\mu\leq N_{ai}^q,\quad1\leq\nu\leq N_{ja}^q.
$$

There are 432 basis elements. Their multiplication is derived by
composing annuli and resolving the intermediate fusion channels. To
specify the implemented convention, write

$$
y=t(j,k;b,p,\rho,\sigma),\qquad
x=t(i,j;a,q,\mu,\nu).
$$

The coefficient of $t(i,k;c,d,u,v)$ in $yx$ is

$$
\sum_{\lambda,\beta,\delta}
\overline F_d^{bai}[(c,\lambda,u),(q,\mu,\beta)]
F_d^{bja}[(p,\rho,\delta),(q,\nu,\beta)]
\overline F_d^{kba}[(p,\sigma,\delta),(c,\lambda,v)].
$$

Here $\overline F[L,R]=(F^{-1})[R,L]$ denotes inverse associator
coordinates, not complex conjugation. All index ranges are their full
fusion multiplicities. A product with unmatched boundary labels is
zero. The replay reconstructs and checks all 400 matrix inverses.
The formula is implemented in `Tube.multiply` in [centre.py](centre.py).
Associativity follows from the verified pentagons and the tube
construction; no sampled associativity test is used as a proof.

Commutation with the six boundary idempotents restricts a central
element to the 168 diagonal tubes $i=j$. Commutation with every tube
then gives a $19,744\times168$ matrix $A$. The supplied matrix $K_0$
has 52 columns and an identity submatrix on its declared free rows.
The replay rebuilds all commutators and verifies

$$
AK_0=0
$$

in all 1,026,688 coordinates. Separately, a specified $116\times116$
minor has full rank modulo 1009 at $w=648$. The replay checks that this
is a root of $\Phi_{24}$, that every specialized denominator is
invertible, and that the minor has rank 116. Thus
$\operatorname{rank}_K A=116$ and $\dim_K Z(\mathrm{Tube})=52$.
Semisimplicity and the tube/Drinfeld-centre correspondence identify
this dimension with the number of simple objects of $Z(\mathcal C_+)$.

The commutator matrix is streamed. The replay does not require the
original Julia environment, a saved multiplication table, or a
previous positive rank verdict.

## 4. All simple objects, twists and restrictions

The [splitting witness](data/splitting.json.xz) specifies the eigenvectors
and eigenvalues of multiplication by a separating central element.
Its coefficients in the certified kernel basis are
$37j+19j^2\pmod{101}-50$ for $j=1,\ldots,52$.

All coordinates are pairs $a+bv$, with $a,b\in K$ and $v^2=\Delta$.
The exact $\Delta$ is stored in the witness. The replay checks the
action from tube multiplication, every eigen-equation, nonzero columns,
distinct eigenvalues and that the columns sum to the identity. To
certify distinctness for either choice of complex square root, it
checks that the norm of every eigenvalue difference is nonzero.
These conditions produce 52 orthogonal primitive central idempotents.
No assertion about irreducibility of the quadratic extension is needed
for this replay or for the count of complex simple objects.

For each primitive idempotent $e_x$, regular-representation traces in
the six boundary sectors recover the integer multiplicities
$n_{x,a}$ in its restriction to $\mathcal C_+$. If the corresponding
simple tube module has degree $m_x$, the trace in boundary sector $a$
is $m_xn_{x,a}$. The total trace is $m_x^2$. Exact integer square roots
and divisibility determine $m_x$ and all six multiplicities, giving

$$
d_x=\sum_a n_{x,a}d_a.
$$

Annular rotation and loops labelled by the verified lifts $g,h$ are
rebuilt from tube multiplication. Their action on every primitive
idempotent supplies $\theta_x^{-1}$ and the two monodromy signs.
The inverse-twist orientation is fixed against all four central lifts.
All 52 twists are 24th roots of unity. Full per-object data are in
[spectrum.json](data/spectrum.json), and every restriction, dimension,
twist and monodromy in that file is rechecked.

Writing $d=4+3\sqrt2$, the dimensions are distributed as follows:

| Simple dimension | $Z(\mathcal C_+)$ | $\mathcal B$ | $\mathcal F$ |
|---|---:|---:|---:|
| $1$ | 4 | 2 | 2 |
| $d$ | 12 | 6 | 4 |
| $2d$ | 16 | 8 | 4 |
| $3d$ | 4 | 2 | 0 |
| $1+2d$ | 8 | 4 | 4 |
| $1+4d$ | 4 | 2 | 2 |
| $2+4d$ | 4 | 2 | 0 |

The sectors with $g$ monodromy $+1$ have rank 26. Within them, those
with $h$ monodromy $+1$ have rank 16. The sums of squared dimensions
give exactly the global dimensions in Section 1.

## 5. Modular data and fusion, derived from the UFC

The strand-bending operator is reconstructed as a contraction of
$F,F^{-1},F$ with the evaluation coefficient fixed by the vacuum
snake identity. The circular-strand dimension factor is $d_i/d_a$
on a diagonal tube $t(i,i;a,q,\mu,\nu)$. This is the matrix-unit
translation of the tube rotation in Müger's construction, cited in
Section 9. The implementation and all index ranges are in `Tube.modular`.

Let $Q$ be this operator, $U$ the matrix of primitive idempotents in
kernel coordinates, and $A_Q$ its induced action. The replay checks
all 28,224 coordinates of $Q$, $Q^4=1$, preservation of the centre, and

$$
A_Q U=U D^{-1}\overline S D,\qquad D=\operatorname{diag}(d_x).
$$

The complex conjugate appears because the stored modular convention
uses the inverse geometric quarter-turn with $T_{xx}=\theta_x$.
This convention is fixed explicitly; twists are not adjusted to fit
modular relations. Both coefficients of the splitting extension are
checked. All final $S$ entries lie in $K$.

The full $52\times52$ matrix is then checked for symmetry, unitarity,
the vacuum dimension row, charge conjugation $S^2=C$, and
$(ST)^3=C$. For each of the 52 fusion matrices, exact diagonalization

$$
N_aS=S\operatorname{diag}(S_{ax}/S_{1x})
$$

checks all 140,608 supplied coefficients. They are nonnegative
integers and satisfy the vacuum and duality conditions. Since $S$
is invertible and the product coefficients express pointwise products
of its characters, this also gives associativity of the fusion ring.
All 16,224 coordinates of the forgetful fusion-ring identity are checked
against the original six-object ring. This identity is a consistency
check on the computed restrictions; the forgetful tensor functor itself
is supplied by the centre construction.

For the rank-26 factor, the normalized matrix is
$S_{\mathcal B}=\sqrt2 S|_{\mathcal B\times\mathcal B}$.
The replay checks its unitarity and

$$
(S_{\mathcal B}T_{\mathcal B})^3
=w^{-3}S_{\mathcal B}^2.
$$

The computed Gauss sums are
$\tau^+(Z(\mathcal C_+))=72+48\sqrt2$ and
$\tau^+(\mathcal B)=(72+48\sqrt2)/(1+i)$.
Thus $\xi(Z(\mathcal C_+))=1$ and
$\xi(\mathcal B)=e^{-\pi i/4}$, giving $c_-(\mathcal B)=-1\pmod8$.

## 6. Bosonic factor, fermionic sector and non-splitness

The semion subcategory generated by $g$ is nondegenerate. The
centralizer decomposition theorem therefore gives
$Z(\mathcal C_+)\simeq\mathrm{Semion}\boxtimes\mathcal B$, with
$\mathcal B=\langle g\rangle'$ nondegenerate. Unitarity and the
positive ribbon structure are inherited. Hence $\mathcal B$ is a UMTC.

The checked fermion $h$ lies in $\mathcal B$. Set
$\mathcal F=\langle h\rangle'_{\mathcal B}$. The double-centralizer
and dimension formulas give

$$
\mathcal F'_{\mathcal B}=\langle h\rangle,
\qquad
Z_2(\mathcal F)=\langle h\rangle\simeq\mathrm{sVec},
\qquad
\operatorname{FPdim}(\mathcal B)=2\operatorname{FPdim}(\mathcal F).
$$

Thus $\mathcal F$ is unitary super-modular and the specified
$\mathcal B$ is a minimal modular extension. This is an actual
extension obtained inside an existing UMTC, so no general conjecture
about the existence of minimal modular extensions is being assumed.

The finite fusion table supports a stronger structural conclusion.
Starting with the unit, the verifier repeatedly adjoins each missing
simple object and closes under duals and fusion. Every fusion subcategory
is generated by a subset, so this procedure is exhaustive and has no
search cutoff. Exactly four subcategories occur:

$$
\mathrm{Vec}\subset\mathrm{sVec}\subset\mathcal F\subset\mathcal B,
\qquad\text{ranks }1,2,16,26.
$$

Their centralizers in $\mathcal B$ have ranks $26,16,2,1$,
respectively, independently checked from the computed $S$ data.
The proper nontrivial subcategories are both degenerate, so
$\mathcal B$ has no nontrivial modular factor: it is prime.
If $\mathcal F\simeq\mathcal D\boxtimes\mathrm{sVec}$, it would
contain a rank-eight fusion subcategory. The exhaustive list excludes
this possibility, proving that $\mathcal F$ is non-split.

Tensoring by $h$ pairs all 16 local-sector objects without fixed points.
The eight pairs have equal dimensions and opposite twists; their labels
are supplied in [fusion.json.xz](data/fusion.json.xz) and recomputed.
The fermion is transparent in $\mathcal F$ but not in $\mathcal B$.
Accordingly the restricted 16-object $S$ matrix is degenerate and is
not treated as modular data of a UMTC.

## 7. Meaning for $(2+1)$-dimensional topological order

The two UMTCs provide bosonic anyon theories. For the full centre, the
standard state-sum construction from the UFC gives a nonchiral theory.
The rank-26 factor has nontrivial chiral central charge modulo eight.
Their categorical ranks give the respective torus-state-space dimensions
52 and 26 in the corresponding bosonic TQFTs.

For the fermionic theory the retained object is the **spin modular pair
$(\mathcal B,h)$**, including the actual embedding
$\mathcal F\subset\mathcal B$. Its local sector is the non-split
super-modular category $\mathcal F$; the other ten objects of
$\mathcal B$ are nonlocal with respect to $h$ and supply the defect
sector of this specified cover. In the standard fermion-parity gauging
description this specifies a fermionic topological theory, rather than
only proposing a super-modular fusion ring.

More concretely, the checked subgroup $H=\{1,h\}$ has trivial mutual
monodromy and nontrivial twist character. It meets the $H$-spin hypotheses
of Beliakova–Blanchet–Contreras, Theorem 1. Their construction therefore
supplies invariants $\tau_{\mathcal B}(M,\sigma)$ for closed oriented
three-manifolds with ordinary spin structure $\sigma$, whose sum over
spin structures is the unrefined invariant. The cover is not merely a
numerical signature of a possible fermionic theory. The theorem is used
at its stated scope; these invariants and a full spin-cobordism functor
are not explicitly evaluated or implemented in this package.

The certificate does not replace this structure by eight ordinary anyon
labels or claim an eight-object UMTC. Identifying $x$ with $h\otimes x$
requires a fermionic construction; the opposite twists do not descend
to an ordinary twist on such pairs. Nor does rank 16 by itself give
a torus degeneracy for each spin structure. Explicit state spaces for
individual spin surfaces and their mapping-class-group maps have not
been calculated here.

The framing response is reported modulo the information carried by
the categorical data. No absolute thermal Hall coefficient, chosen
invertible gravitational layer, microscopic Hamiltonian, or numerical
realization is asserted by this certificate. Those are separate physical
questions. The existence of the categorical theories is already
established by the construction above.

## 8. Relation to the earlier candidate and novelty

After all NF-derived checks have passed, the verifier reads the frozen
external candidate and tests the supplied bijection. It compares all
676 entries of $S_{\mathcal B}$, all 26 twists and all 17,576 fusion
coefficients. These agree exactly with the previously conditional datum
in the [pinned external atlas](https://github.com/sebastienpalcoux/grothendieck-ring-classification/blob/d3fd129542428bd174d39f02b4b0862b396851ff/supplements/rank6/research/frontier/new_research/r155_models/MODULAR_IDENTIFICATION_STATUS.md).
That source explicitly leaves categorical realization unresolved.

The external tables are comparison inputs only. Our existence proof
uses the explicit UFC and its centre. The contribution certified here
is a unitary categorification and a categorical realization of those
candidate invariants, not the first discovery of that $S,T$ table.
Equality of modular data does not prove braided equivalence to an
arbitrary other category. A new UFC need not define a new Morita class.
Priority, uniqueness and equivalence to all previously known categories
are not finite claims certified by this program.

## 9. Mathematical dependencies and their checked hypotheses

| Dependency | Use in this certificate | Hypotheses supplied here |
|---|---|---|
| [Galindo, arXiv:1209.2022v3, Remark 2.2(2), Remark 3.1 and Remark 3.6](https://arxiv.org/html/1209.2022v3) | Unitary associator criterion; equivalence of unitary and algebraic centres; positive modular structure | Complete NF, rigidity and positive compatible forms in the parent proof |
| [Drinfeld–Gelaki–Nikshych–Ostrik, arXiv:0906.0620, Corollary 3.9, Theorems 3.10 and 3.13](https://arxiv.org/html/0906.0620) | Centre nondegeneracy, double centralizers and dimensions, splitting off a nondegenerate subcategory | UFC, checked semion and fermion lifts, specified inclusions |
| [Müger, *From subfactors to categories and topology II*, arXiv:math/0111205, Section 5, especially Lemmas 5.8–5.9 and 5.17 and Eqs. (5.2), (5.5), (5.6)](https://arxiv.org/pdf/math/0111205) | Tube representations identify centre simples; strand bending computes S; annular rotation gives inverse twists | Positive spherical fusion category, explicit annular multiplication and inverse associators |
| [Bruillard et al., arXiv:1603.09294, Definition 2.1, Definition 3.1, Theorem 3.1 and Definition 3.3](https://arxiv.org/html/1603.09294) | Spin modular pair, super-modular local sector, splitness and minimal extension | Actual UMTC B, h squared equal to the unit with twist -1, computed centralizers and dimensions |
| [Beliakova–Blanchet–Contreras, *Spin modular categories*, arXiv:1411.4232, Theorem 1](https://arxiv.org/pdf/1411.4232) | Spin refinement of closed three-manifold invariants; not invoked as a theorem constructing a full spin TQFT functor | The checked subgroup H={1,h} has trivial mutual monodromy and nontrivial twist character |

The dependencies are invoked as established mathematics, with the concrete
hypotheses checked here. The independent implementations share the FLINT
arithmetic backend. This package is not a Lean formalization or an external
specialist review. The explicit formulas above make the convention-dependent
translation from categorical constructions to code available for review.

## 10. Reproduction and integrity

With Python 3.12 or later:

```sh
python -m pip install -r requirements.txt
python verify.py --negative-controls --output replay.json
```

The only nonstandard dependency is `python-flint==0.9.0`. After installation,
the replay needs no network, Julia, repository checkout or temporary research
files. All inputs are resolved relative to the verifier. `replay.json` is
freshly computed, not trusted as an input. The verifier works under `python -O`.

The top-level [manifest](manifest.json) binds the parent proof, exact witnesses,
proof text, provenance and verification code. Hashes provide integrity;
acceptance also requires the full arithmetic replay. Deliberately damaged
inputs exercise rejection of parent NF/metric data, a central half-braiding,
the centre kernel and rank minor, a splitting eigenvalue, a twist, an S
coordinate, a fusion coefficient, and a wrong fermionic sector.

The original UFC-only certificate is preserved in `ufc/`. The top-level
proof expands its scope through the centre and centralizers. Historical
limitations in that nested certificate describe its original scope and do
not remove the additional results proved by this package.
