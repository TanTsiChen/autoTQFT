# NoP53: a lattice root-algebra and Clifford-matrix proof

**Result: PROVED, as a mathematical proof with exact finite checks.** This is not a
claim that the new lemmas below have already been checked by Lean. The supplied
Lean files are unchanged. In particular, the root-algebra and Clifford-matrix
bridge developed here is new formalization work; it is not part of R23's API.

All uses of an auxiliary Lie algebra below refer to the explicitly defined
248-dimensional algebra constructed from `E8Data.G`. No identification with a
VOA automorphism group, no classification of elementary abelian subgroups of an
exceptional group, and no connected-centralizer theorem are assumed. The only
exceptional Weyl-group classification used is the supplied
`R13.classify_invol`. The remaining group calculations are calculations with
16-dimensional real orthogonal matrices and their Clifford lifts.

## 1. Statement and case split

Put $A=\mathbb F_2^5$, and $U=\{a:a_3=a_4=0\}$. We prove

\[
\forall L:\operatorname{LiftedAction}(E8Data.G,5),\quad
\forall F:\operatorname{FixedData}(L),\quad
\bigl(\forall a,\ \operatorname{TypeZero}(F,a)\iff a\in U\bigr)
\Longrightarrow\bot.
\]

The case split requested in the question is as follows.

* If $S_u=1$ for every $u\in U$, apply
  `R23.noP53_of_toralU`.
* Otherwise choose $u_1\in U$ with $S_{u_1}\ne1$, and complete it to a
  basis $u_1,u_2,u_3$ of $U$. Lemmas 1–7 below give a contradiction.

The second argument in fact works with **any** basis of $U$; it does not need
the extra condition $S_{u_1}\ne1$.

Here is the numerical obstruction that the lemmas establish. The full action
and its restriction to $U$ both have fixed-space dimension 24. Consequently

\[
\mathfrak g^A=\mathfrak g^U.
\tag{1}
\]

After an explicitly justified change of coordinates, $\mathfrak g^U$ is

\[
\mathfrak{so}(4)\oplus\mathfrak{so}(4)\oplus
\mathfrak{so}(4)\oplus\mathfrak{so}(4).
\tag{2}
\]

Inside the centralizer of $u_1$, its pointwise stabilizer has order **16**.
Equation (1) would embed the group $A$, of order **32**, into that group.

## 2. The explicit finite root algebra

Use the integral basis of `E8Data.G`, write $G=E8Data.G$, and put

\[
C=\operatorname{lowerC}(G),\qquad
\epsilon(x,y)=(-1)^{x^TCy},\qquad
R=\{\alpha\in\mathbb Z^8:\alpha^TG\alpha=2\}.
\]

Thus $C+C^T=G$. The supplied `rootE8` is $R$.

On the complex vector space

\[
\mathfrak g=(\mathbb C\otimes\mathbb Z^8)
       \oplus\bigoplus_{\alpha\in R}\mathbb C e_\alpha
\]

define a complex bilinear bracket by

\[
\begin{aligned}
[h,h']&=0,\\
[h,e_\alpha]&=(h,\alpha)e_\alpha,\\
[e_\alpha,e_{-\alpha}]&=-\alpha,\\
[e_\alpha,e_\beta]&=\epsilon(\alpha,\beta)e_{\alpha+\beta}
                  &&\text{if }(\alpha,\beta)=-1,\\
[e_\alpha,e_\beta]&=0
                  &&\text{in the other cases.}
\end{aligned}
\tag{3}
\]

The minus sign in the opposite-root bracket is intentional. It agrees with

\[
\epsilon(\alpha,-\alpha)=(-1)^{-\alpha^TC\alpha}=-1.
\]

Define an antilinear map and a symmetric complex bilinear form by

\[
\sigma(h)=-\bar h,\qquad \sigma(e_\alpha)=e_{-\alpha},
\tag{4}
\]

\[
B(h,h')=(h,h'),\quad B(h,e_\alpha)=0,\quad
B(e_\alpha,e_\beta)=-[\beta=-\alpha].
\tag{5}
\]

### Lemma 1. The root model and the lifted representation

Equations (3) define a Lie algebra. The map $\sigma$ is an antilinear Lie
involution, $B$ is invariant, and $B$ is negative definite on the real
space $\mathfrak k=\mathfrak g^\sigma$.

For a lifted action $L$ of rank 5, let $\zeta=e^{2\pi i/64}$ and set

\[
\begin{aligned}
\rho(a)h&=S_a h,\\
\rho(a)e_\alpha&=\zeta^{\phi_a(\alpha)}e_{S_a\alpha},\\
\phi_a(x)&=t_a\cdot x+32F_{S_a}(x)\quad\text{in }\mathbb Z/64.
\end{aligned}
\tag{6}
\]

Then $\rho$ is a faithful representation of $A$ by complex Lie
automorphisms commuting with $\sigma$, and

\[
\operatorname{tr}\rho(a)=\operatorname{trc}(L,\operatorname{rootE8},a).
\tag{7}
\]

**Proof.** Antisymmetry follows from $C+C^T=G$: for roots of inner product
$-1$, $\epsilon(\beta,\alpha)=-\epsilon(\alpha,\beta)$. The opposite-root
case is explicit. Jacobi and invariance of (5) can either be proved by the
bicharacter identities for $\epsilon$, or by the finite checks specified in
Section 8. The latter checks are used here as a finite verification of these
two assertions: they evaluate (3) on **every** unordered triple of distinct
basis vectors, and check the invariant-form identities. Antisymmetry and
trilinearity handle the remaining triples. This is an integer calculation,
with no numerical tolerance or random sampling.

Equation (4) respects each of the cases in (3), since
$\epsilon(-\alpha,-\beta)=\epsilon(\alpha,\beta)$. A real basis of
$\mathfrak k$ consists of the imaginary Cartan vectors and, for one root from
each pair,

\[
e_\alpha+e_{-\alpha},\qquad i(e_\alpha-e_{-\alpha}).
\]

Their $B$-norms are $-2,-2$, their cross-pairings vanish, and on the
imaginary Cartan the matrix is $-G$. This proves negative definiteness.

For the representation, put $D_S=C-S^TCS$. The already proved
`K11.phase_add` says

\[
\phi_a(x+y)-\phi_a(x)-\phi_a(y)=32x^TD_{S_a}y.
\tag{8}
\]

The exponential of the right side is exactly
$\epsilon(S_ax,S_ay)/\epsilon(x,y)$. Thus (8) proves bracket preservation
when the sum is a root; the Cartan and opposite-root cases follow directly.
Also $\phi_a(-x)=-\phi_a(x)$ in $\mathbb Z/64$, so (6) commutes with
$\sigma$. The group law is exactly `K11.phase_cocycle`, together with
`L.S_add`. Hence all $\rho(a)$ are involutions.

If $\rho(a)=1$, its Cartan action gives $S_a=1$. The eight simple-root
vectors then give $\zeta^{t_a(i)}=1$, hence $t_a(i)=0$ for each $i$.
Now `L.faithful` gives $a=0$.

Finally a root line contributes to the trace only when $S_a\alpha=\alpha$.
In that case involutivity gives $\phi_a(\alpha)\in\{0,32\}$, and its
eigenvalue is exactly `sgnZ (phase L a α)`. This proves (7). ∎

Let $K$ denote the group of complex Lie automorphisms of this explicit
algebra that commute with $\sigma$. We use $K$ only as a matrix group; we
do not assume an identification of $K$ with an exceptional algebraic group.

## 3. Normalizing one type-zero element

Use orthonormal Euclidean coordinates $f_1,\ldots,f_8$ for the lattice.
The simple roots in the integral basis under discussion are

\[
\begin{aligned}
\alpha_0&=(f_1-f_2-f_3-f_4-f_5-f_6-f_7+f_8)/2,\\
\alpha_1&=f_1+f_2,\qquad \alpha_2=-f_1+f_2,\\
\alpha_3&=-f_2+f_3,\quad \alpha_4=-f_3+f_4,\quad
\alpha_5=-f_4+f_5,\quad \alpha_6=-f_5+f_6,\quad
\alpha_7=-f_6+f_7.
\end{aligned}
\tag{9}
\]

Their Gram matrix is exactly $G$. Their lattice is

\[
D_8\ \cup\ \bigl((1/2,\ldots,1/2)+D_8\bigr),\qquad
D_8=\{x\in\mathbb Z^8:\textstyle\sum_i x_i\text{ even}\}.
\tag{10}
\]

For completeness, inclusion of the basis lattice in (10) follows from (9).
The lattice in (10) has covolume 1, as does the basis lattice because
$\det G=1$; inclusion therefore is equality. Its roots are precisely

\[
\{\pm f_i\pm f_j:i<j\}\quad(112\text{ roots}),
\qquad
\{(\pm f_1\pm\cdots\pm f_8)/2:\text{an even number of minus signs}\}
\quad(128\text{ roots}).
\tag{11}
\]

Let $z\in K$ fix the Cartan and the 112 integer roots and negate the 128
half-integer roots. In simple-root coordinates it is the toral character
$x\mapsto(-1)^{x_0}$.

### Lemma 2. Single-element normalization

If $a\ne0$ and `TypeZero F a`, there is $b\in K$ with

\[
b\rho(a)b^{-1}=z.
\tag{12}
\]

**Proof.** We give the needed change of coordinates explicitly enough to
avoid using conjugacy of involutions in an exceptional Lie group.

First every integral lattice isometry $P$ has a lift to $K$: on Cartan use
$P$, and on a root vector use

\[
e_\alpha\longmapsto(-1)^{F_P(\alpha)}e_{P\alpha}.
\tag{13}
\]

The same polarization argument as (8) proves this assertion. A homomorphic
choice of these lifts as $P$ varies is neither claimed nor needed.

By `R13.classify_invol`, after conjugating by such a lift, $S_a$ is a
product of reflections in pairwise orthogonal roots. Here is why the minus
sign in the twelve models causes no omission. Each of the two lists `C4a`
and `C4b` extends to an eight-root orthogonal frame, listed in the saved
output. `C0`, `C1`, `C2`, `C3` are prefixes of `C4a`. The product of the eight
frame reflections is $-I$, so minus a product is the product in its
complementary frame roots. Each asserted frame has Gram matrix $2I_8$,
an immediate integral check. Thus write $S_a=s_{\gamma_1}\cdots
s_{\gamma_m}$ with the $\gamma_j$ orthogonal.

For a root $\gamma$, put $E=e_\gamma$, $F=-e_{-\gamma}$, $H=\gamma$.
They satisfy

\[
[H,E]=2E,\quad [H,F]=-2F,\quad [E,F]=H.
\]

Their compact $SU(2)$ matrices act on $\mathfrak g$ without any integration
theorem: the root strings give the standard two-dimensional modules, the
three-dimensional adjoint module on $E,H,F$, and trivial modules. On these
modules use the ordinary $SU(2)$ matrices. Equivalently these are products
of exponentials of the displayed derivations; such exponentials preserve
the bracket by the derivation identity. The compact generators commute
with $\sigma$. The root-string lengths, which are 1, 2, or 3, show directly
that these matrices give the indicated $SU(2)$ representation.

In this $SU(2)$, the matrix

\[
n_\gamma=\begin{pmatrix}0&1\\-1&0\end{pmatrix}
\]

acts on the Cartan by $s_\gamma$ and permutes root lines accordingly.
The groups for orthogonal $\gamma_j$ commute, since all their Lie brackets
vanish. Thus $n=\prod_j n_{\gamma_j}$ has the same Cartan action as
$\rho(a)$.

An automorphism fixing the Cartan pointwise scales each root line. Bracket
preservation shows that those scalars form a character of the root lattice:
choose their values on the simple roots, and use successive simple-root
brackets for every positive root, then opposite-root brackets. Commutation
with $\sigma$ makes the values unitary. Consequently

\[
\rho(a)=Tn,\qquad T=\exp(i\operatorname{ad}h),\quad h\in\mathbb R^8.
\]

Decompose $h$ orthogonally into its components along the $\gamma_j$ and
a component perpendicular to all of them. The perpendicular torus factor
commutes with all these $SU(2)$'s. Each of the other factors gives, inside
one $SU(2)$,

\[
M_\theta=
\begin{pmatrix}e^{i\theta}&0\\0&e^{-i\theta}\end{pmatrix}
\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
\]

The matrix

\[
C_\theta=\frac1{\sqrt2}
\begin{pmatrix}
e^{i\theta/2}&i e^{i\theta/2}\\
i e^{-i\theta/2}&e^{-i\theta/2}
\end{pmatrix}\in SU(2)
\]

satisfies $C_\theta^{-1}M_\theta C_\theta=\operatorname{diag}(i,-i)$.
Conjugating by their commuting product therefore makes $\rho(a)$ toral.

Because it is an involution, the resulting toral character has the form
$(-1)^{v\cdot x}$, $v\in\mathbb F_2^8$. Its trace is $-8$, by (7) and
`R16.trc_eq_E8`, so $v\ne0$. The 256-vector trace check, or
`R23.nf_formula`, gives

\[
q(v)=\tfrac12\widetilde v^{,T}G^{-1}\widetilde v\pmod2=0.
\]

There are 135 such nonzero vectors, and they form one orbit of the eight
simple reflections acting on dual bits by $v\mapsto s_i^Tv$. This last
claim is the saved 135-vertex spanning-tree certificate: its initial vertex
is $v=(1,0,\ldots,0)$, all 135 nonzero singular vertices occur, and every
edge is one specified simple reflection. Lifting the corresponding Weyl
word by (13) takes the toral element to $z$. This proves (12). ∎

This lemma concerns conjugation in the explicitly constructed matrix group
$K$, not just integral change of the original lattice basis. After the
conjugation, the other elements need not remain monomial on the original
root basis. The subsequent lemmas apply to arbitrary elements of $K$, so
this does not introduce an assumption about their form.

## 4. The centralizer of the standard involution, proved from matrices

By (11), the $+1$ and $-1$ eigenspaces of $z$ are

\[
\mathfrak g=\mathfrak d\oplus\mathfrak s,
\quad \dim\mathfrak d=120,\quad\dim\mathfrak s=128.
\tag{14}
\]

The Cartan and integer roots form $\mathfrak d$. We now specify the two
classical matrix models needed for (14).

Take a complex 16-space with isotropic basis $p_i,q_i$, $1\le i\le8$,
and symmetric form $(p_i,q_j)=\delta_{ij}$. Write
$H_i=E_{p_i,p_i}-E_{q_i,q_i}$. Standard root matrices for its orthogonal
algebra are

\[
\begin{aligned}
X_{f_i-f_j}&=E_{p_i,p_j}-E_{q_j,q_i} &&(i\ne j),\\
X_{f_i+f_j}&=E_{p_i,q_j}-E_{p_j,q_i} &&(i<j),\\
X_{-f_i-f_j}&=E_{q_j,p_i}-E_{q_i,p_j} &&(i<j).
\end{aligned}
\tag{15}
\]

For the spin space use $S^+=\Lambda^{\mathrm{even}}\mathbb C^8$. If
$c_i$ is exterior multiplication and $a_i$ contraction, let

\[
H_i=N_i-\tfrac12,\quad
X_{f_i-f_j}=c_i a_j,\quad
X_{f_i+f_j}=c_i c_j,\quad
X_{-f_i-f_j}=a_j a_i,
\tag{16}
\]

where $N_i=c_i a_i$. A wedge indexed by $I$ has weight

\[
\beta_I=\sum_i([i\in I]-\tfrac12)f_i.
\]

These are exactly the 128 half-integer roots in (11).

### Lemma 3. The $D_8$ and half-spin identifications

There are signs $k_\alpha,l_\beta\in\{1,-1\}$ such that

\[
h\longmapsto\sum_i h_iH_i,\quad e_\alpha\longmapsto k_\alpha X_\alpha
\quad(\alpha\text{ an integer root})
\tag{17}
\]

identifies $\mathfrak d$ with $\mathfrak{so}(16,\mathbb C)$, and
$e_\beta\mapsto l_\beta w_I$ identifies its module $\mathfrak s$ with
(16). Its compact real subalgebra is the usual $\mathfrak{so}(16,\mathbb R)$.
The module $\mathfrak s$ is irreducible, and
$[\mathfrak s,\mathfrak s]=\mathfrak d$.

**Proof.** Here all sign choices are provided by a small finite certificate,
not by an appeal to representation classification. For the $D_8$ simple
roots $f_1-f_2,\ldots,f_7-f_8,f_7+f_8$, set $k=1$. Extend along simple-root
addition using

\[
k_{\alpha+\delta}
=k_\alpha k_\delta N_{\alpha,\delta}/\epsilon(\alpha,\delta),
\quad [X_\alpha,X_\delta]=N_{\alpha,\delta}X_{\alpha+\delta},
\]

and put $k_{-\alpha}=-k_\alpha$. The file
`scripts/nop53_certificates.json` records the resulting 112 signs. Checking
all $112^2=12544$ pairs in (15) proves (17). The Cartan brackets follow
immediately from weights. The sign relation on opposite roots shows that
(4) corresponds to the compact conjugation
$H_i\mapsto-H_i, X_\alpha\mapsto-X_{-\alpha}$; this is compact
$\mathfrak{so}(16)$ in an isotropic complex basis.

Start with $l=1$ at the lexicographically first half-root. Extend along
nonzero operators in (16), imposing

\[
k_\alpha l_\beta X_\alpha w_{I(\beta)}
=\epsilon(\alpha,\beta)l_{\alpha+\beta}w_{I(\alpha+\beta)}.
\tag{18}
\]

The same certificate records all 128 signs, and verifies (18), including
zero actions, for all $112\cdot128=14336$ pairs. There are 3584 directed
nonzero edges. This proves the module identification.

All its Cartan weights are distinct and the weight graph is connected.
Indeed one can remove or add any pair of occupied or unoccupied indices;
in particular every even subset is connected to the empty subset. A
submodule is a sum of weight spaces: the products of $N_i$ and $1-N_i$
are polynomial projections onto the individual wedge lines. Closure
under the edges forces a nonzero submodule to contain them all. This
proves irreducibility.

For each integer root $\alpha=\pm f_i\pm f_j$, choose two half-roots
$\beta,\gamma$ that agree in coordinates $i,j$, have the prescribed
signs there, and are opposite in the other six coordinates. Their signs
can be chosen with even parity, and $\beta+\gamma=\alpha$. Thus
$[e_\beta,e_\gamma]=\pm e_\alpha\ne0$. Opposite half-roots also bracket to
their Cartan vectors, which span the Cartan. To check the spanning claim,
compare the all-plus half-root with those obtained by changing any two
signs: their differences are the vectors $f_i+f_j$, and those span
$\mathbb R^8$ since $2f_i=(f_i+f_j)+(f_i+f_k)-(f_j+f_k)$ for distinct
$i,j,k$. Therefore
$[\mathfrak s,\mathfrak s]=\mathfrak d$. ∎

We spell out the covering group used next. Let $\gamma_1,\ldots,\gamma_{16}$
be orthonormal generators of the real Clifford algebra, with

\[
\gamma_i^2=-1,\qquad \gamma_i\gamma_j=-\gamma_j\gamma_i\quad(i\ne j).
\]

Let $\operatorname{Spin}(16)$ be the products of an even number of unit
real vectors in that algebra, and put
$c=\gamma_1\cdots\gamma_{16}$. Conjugation on the real vector space gives

\[
p:\operatorname{Spin}(16)\longrightarrow SO(16),
\qquad \ker p=\{1,-1\},\quad p(c)=-I.
\tag{19}
\]

These covering facts have elementary proofs here. A unit vector implements
the negative of its hyperplane reflection; an even product implements the
corresponding product of reflections. Eliminate the columns of an
orthogonal matrix successively by reflections to obtain surjectivity onto
$SO(16)$. An element in the kernel commutes with all sixteen Clifford
generators. Expanding in the monomials $\gamma_J$ shows that it is a scalar:
each nonempty monomial anticommutes with at least one generator. Its unit
norm then makes the scalar (1) or $-1$. The formula for $p(c)$ follows
by anticommuting each generator past the other fifteen.

On the full exterior space $\Lambda^*\mathbb C^8$ the formulas

\[
\gamma_{2i-1}=i(c_i+a_i),\qquad \gamma_{2i}=a_i-c_i
\tag{20}
\]

give these Clifford relations. Even products preserve $S^+$. On that
space $-1$ acts by $-I$ and $c$ by $+I$, since

\[
\gamma_{2i-1}\gamma_{2i}=i(2N_i-1),\qquad
c\,w_I=(-1)^{|I|}w_I.
\tag{21}
\]

The Clifford monomials used here are linearly independent: on the full
exterior space every nonidentity monomial has trace zero by conjugation
with an anticommuting generator, and the products of distinct monomials
are again nonidentity monomials up to sign. Their trace pairings therefore
prove independence. Thus the expansions used to prove (19) are legitimate
in this concrete model as well.

### Lemma 4. The entire centralizer of $z$

The action on $\mathfrak d\oplus\mathfrak s$ given by

\[
g\longmapsto(\operatorname{Ad}p(g),\ g|_{S^+})
\tag{22}
\]

identifies

\[
C_K(z)=\operatorname{Spin}(16)/\langle c\rangle,
\tag{23}
\]

and $z$ is the image of the scalar $-1$.

**Proof.** First (22) acts by automorphisms of the entire root algebra,
not just of the two separate vector spaces. Plane rotations have lifts
$\cos(\theta/2)+\sin(\theta/2)\gamma_i\gamma_j$. In (22) these are
exponentials of the derivation associated to the corresponding element
of the compact algebra $\mathfrak d$, by (15)–(20). Hence they preserve
the whole bracket. Plane rotations generate $SO(16)$ by elementary
orthogonal elimination; their lifts generate $\operatorname{Spin}(16)$,
since their products also include $-1$, the lift of a $2\pi$ rotation.
They commute with $z$ and the compact conjugation. This proves that
(22) maps into $C_K(z)$.

We next prove surjectivity without assuming a connected-centralizer
result. Let $f\in C_K(z)$. It preserves $\mathfrak d$ and $\mathfrak s$,
and restricts to an automorphism of compact $\mathfrak{so}(16)$.

Every maximal commuting space of real skew matrices is conjugate to the
eight standard two-plane rotations. To see this directly, simultaneously
diagonalize the commuting normal matrices over $\mathbb C$, using
induction on common eigenspaces. Pair complex-conjugate eigenlines to
obtain real orthogonal two-planes; common zero spaces can also be paired.
Thus such a commuting space is contained in a standard eight-dimensional
one, and maximality gives equality. In particular the image of the
standard Cartan under $f$ can be moved back by an orthogonal matrix. The
matrix can be chosen of determinant $+1$, by composing, if necessary,
with a reflection preserving the standard Cartan as a set.

After this adjustment, the restriction of $f$ to the Cartan permutes the
$D_8$ roots. It is orthogonal: automorphisms preserve the Killing form,
whose restriction to this Cartan is a nonzero scalar multiple of the
Euclidean form. Explicitly, the root list gives
$\sum_{\alpha\in D_8\text{ roots}}\alpha\alpha^T=28I_8$, so the
Killing form on the compact Cartan is $-28$ times that form.
Every orthogonal permutation of the $D_8$ root set is a signed permutation
of $f_1,\ldots,f_8$. Here is an elementary argument that excludes any
unstated diagram classification: the roots generate $D_8$; the nonzero
vectors of least norm in its dual lattice are exactly
$\{\pm f_1,\ldots,\pm f_8\}$, of norm 1. Indeed
$D_8^*=\mathbb Z^8\cup(\mathbb Z+1/2)^8$, and vectors in the second
coset have norm at least 2. An isometry of $D_8$ must preserve these
least-norm dual vectors.

A signed permutation with an odd number of sign changes interchanges
the two parities of half-integer weights. It cannot occur here: $f$
also acts on $\mathfrak s$, whose weights are exactly the **even** parity
half-roots. Thus the number of sign changes is even. The signed
permutation is then implemented by an element of $SO(16)$: permute the
eight two-planes and reflect an even number of them.

Remove that action. The residual automorphism fixes the Cartan pointwise,
and scales its root lines by unit scalars. As in Lemma 2, the brackets make
these scalars a character of the $D_8$ lattice. Choose real arguments on
the eight simple roots and solve the eight independent linear equations
for plane-rotation angles. The resulting torus element of $SO(16)$
implements exactly these scalars. We have proved that
$f|_{\mathfrak d}=\operatorname{Ad}Q$ for some $Q\in SO(16)$.

Choose a Clifford lift of $Q$, and remove its action (22) from $f$.
The result is identity on $\mathfrak d$ and commutes with its action on
$\mathfrak s$. Distinct Cartan weights force it to be diagonal on the
128 weight lines; the connected graph in Lemma 3 forces all the diagonal
entries to be the same scalar $\lambda$. Bracket preservation and
$[\mathfrak s,\mathfrak s]\ne0$ give $\lambda^2=1$. The two possibilities
are identity and $z$, and $z$ is itself the image of the scalar $-1$
by (21). Surjectivity follows.

Finally if (22) is identity, $Q=p(g)$ commutes with every real skew
matrix, so $Q=\pm I$. One can prove this last assertion just by commuting
with the elementary matrices $E_{ij}-E_{ji}$: off-diagonal entries vanish
and all diagonal entries agree. By (19) the four possibilities for $g$
are $1,-1,c,-c$. Equation (21) leaves precisely $1,c$ in the kernel.
This proves (23). ∎

The representation on the real 16-space in this lemma is **projective**
for $C_K(z)$: replacing a Clifford representative by $c$ times that
representative changes its orthogonal matrix by $-I$. We retain this
sign ambiguity in the next proof. Ignoring it would give an invalid
simultaneous-diagonalization argument.

## 5. A pure type-zero three-space gives four blocks of dimension four

### Lemma 5. Four orthogonal blocks

Let $V\le K$ be an elementary abelian group of order 8 containing $z$,
and suppose every nonidentity element of $V$ has trace $-8$ on
$\mathfrak g$. Then there is an orthogonal decomposition

\[
\mathbb R^{16}=W_{++}\perp W_{+-}\perp W_{-+}\perp W_{--},
\qquad \dim W_{\varepsilon\eta}=4,
\tag{24}
\]

such that

\[
\mathfrak g^V=\bigoplus_{\varepsilon,\eta}
                   \mathfrak{so}(W_{\varepsilon\eta})\otimes\mathbb C.
\tag{25}
\]

**Proof.** All of $V$ lies in (23). If $x\in V\setminus\{1,z\}$, choose
a Clifford representative $\widetilde x$ and put $Q_x=p(\widetilde x)$.
Since $x^2=1$, we have

\[
\widetilde x^2\in\{1,c\},\qquad Q_x^2\in\{I,-I\}.
\tag{26}
\]

Both $x$ and $zx$ are nonidentity, and $z$ acts as $+1$ on
$\mathfrak d$ and $-1$ on $\mathfrak s$. Thus

\[
\operatorname{tr}_{\mathfrak d}(x)
=\tfrac12(\operatorname{tr}_{\mathfrak g}(x)+
          \operatorname{tr}_{\mathfrak g}(zx))=-8.
\tag{27}
\]

The adjoint action of $Q$ on $\mathfrak{so}(16)$ is its action on
$\Lambda^2\mathbb R^{16}$. For any matrix $Q$,

\[
\operatorname{tr}(\Lambda^2Q)
=\frac{(\operatorname{tr}Q)^2-\operatorname{tr}(Q^2)}2.
\tag{28}
\]

This follows by summing the diagonal two-by-two minors, so needs no
eigenvalue assumption. If $Q_x^2=-I$, orthogonality gives
$Q_x^T=-Q_x$, hence $\operatorname{tr}Q_x=0$; (28) would give $+8$,
contradicting (27). Therefore

\[
Q_x^2=I,\qquad \operatorname{tr}Q_x=0.
\tag{29}
\]

Choose $x,y$ whose images form a basis of $V/\langle z\rangle$.
Their Clifford commutator belongs to $\{1,c\}$, so their orthogonal
matrices either commute or anticommute. Anticommutation, together with
(29), would give $(Q_xQ_y)^2=-I$. But $\widetilde x\widetilde y$ is a
representative of $xy\notin\{1,z\}$, so (29) also applies to $Q_xQ_y$.
Thus $Q_x,Q_y$ commute.

They are symmetric orthogonal involutions. Their four orthogonal joint
projections are

\[
P_{\varepsilon\eta}
=\tfrac14(I+\varepsilon Q_x)(I+\eta Q_y).
\]

Using (29) for $x,y,xy$ gives

\[
\dim W_{\varepsilon\eta}
=\operatorname{tr}P_{\varepsilon\eta}
=\tfrac14(16+0+0+0)=4.
\]

The fixed part of the orthogonal algebra is exactly the block-diagonal
algebra in (25). The element $z\in V$ already eliminates every vector
of $\mathfrak s$ from $\mathfrak g^V$. This proves (25). ∎

### Lemma 6. The relevant pointwise stabilizer has order 16

For $V$ as in Lemma 5,

\[
\left|\{g\in C_K(z):g|_{\mathfrak g^V}=1\}\right|=16.
\tag{30}
\]

**Proof.** If $g$ fixes (25) pointwise, an orthogonal representative $Q$
commutes with each of the four block algebras $\mathfrak{so}(W_j)$.
It must preserve each block separately, not merely permute the blocks:
if $J_{ab}=E_{ab}-E_{ba}$ within a block, then

\[
\sum_{a<b}J_{ab}^2=-3P_j,
\]

where $P_j$ is its orthogonal projection. Commutation with all $J_{ab}$
therefore implies commutation with $P_j$. Inside a block of dimension 4,
commutation with all $J_{ab}$ forces a matrix to be scalar. For example,
commuting with $J_{ab}^2=-P_a-P_b$, and taking differences and sums for
three distinct indices, forces preservation of every coordinate line;
then commuting with $J_{ab}$ equates all diagonal entries. Orthogonality
makes the scalar $+1$ or $-1$. Thus

\[
Q=\operatorname{diag}(\delta_1 I_4,\delta_2 I_4,
                     \delta_3 I_4,\delta_4 I_4).
\tag{31}
\]

Here is the count including the covering-group signs. Choose oriented
orthonormal bases of the four blocks, together forming an oriented basis
of $\mathbb R^{16}$. Let $b_j$ be the product of its four Clifford
generators in block $j$. Then

\[
b_j^2=1,\quad b_i b_j=b_j b_i,\quad
b_1b_2b_3b_4=c.
\]

The $2\cdot2^4=32$ distinct elements
$\pm\prod_{j\in J}b_j$ are exactly the Clifford preimages of (31).
Their distinctness follows either from (19) or from independence of
Clifford monomials. Quotienting by $\{1,c\}$ leaves 16 elements. Conversely
all of these elements fix the four block algebras pointwise. This proves
(30). ∎

This also proves, without using a classification, that a pure trace-$-8$
three-space is toral in the auxiliary group: pair coordinates inside its
four even-dimensional joint blocks. That observation is not needed for
the order-16 contradiction.

## 6. Completing NoP53

### Lemma 7. Equality of the two fixed spaces

Under the NoP53 hypothesis,

\[
\dim\mathfrak g^A=\dim\mathfrak g^U=24,
\qquad \mathfrak g^A=\mathfrak g^U.
\tag{32}
\]

**Proof.** For any finite linear action over characteristic zero, the
averaging operator $P_H=|H|^{-1}\sum_{h\in H}\rho(h)$ is idempotent with
image the fixed space. An idempotent has trace its rank, so
$\dim\mathfrak g^H=|H|^{-1}\sum_h\operatorname{tr}\rho(h)$. This is the
same elementary projector argument used in R20/R23.

The exact trace theorem R16 and (7) give trace 248 at zero, trace $-8$
on the seven nonzero elements of $U$, and trace (24) on the other 24
elements. Hence

\[
\dim\mathfrak g^U=\frac{248-7\cdot8}{8}=24,
\qquad
\dim\mathfrak g^A=\frac{248-7\cdot8+24\cdot24}{32}=24.
\]

Since $\mathfrak g^A\subseteq\mathfrak g^U$, equality of finite dimensions
gives (32). Equivalently, the three nontrivial characters of $A/U$ have
zero multiplicity; this agrees with the R23 equality case. ∎

**Proof of NoP53.** Use the case split in Section 1. In the remaining case,
Lemma 2 permits simultaneous conjugation of the faithful action so that
$\rho(u_1)=z$. Trace, commutation, faithfulness, and equality (32) are
preserved by this change of coordinates. The subgroup $\rho(U)$ satisfies
Lemma 5. Every $\rho(a)$ commutes with $z$, because $A$ is abelian, and
fixes $\mathfrak g^{\rho(U)}$ pointwise, by (32). Lemma 6 therefore puts
the faithful image of $A$ in a group of order 16. But $|A|=32$, a
contradiction. ∎

Observe that this proof uses the full root-plus-Cartan action when passing
to (32). The equality `Fix(A) = Fix(U)` on the original eight-dimensional
Cartan space alone would not justify Lemma 6.

## 7. Exact proposed Lean-facing statements

The economical formalization is to add a finite root-algebra interface,
then prove one centralizer bound. There is no need to formalize a VOA or
the assertion `Aut(V_E8) = E8(C)`.

The following definitions specify the proposed interface. `rootBracket`
is the bilinear extension of (3), `compactConj` is (4), and `E8Aut` is the
group of invertible complex linear maps preserving both. These are new
definitions, not names claimed to exist in the supplied API.

```lean
namespace B905.LatticeL.R24
open Matrix K11 R13 R16 R20 R21 R23

abbrev E8Root := {x : Fin 8 → ℤ // x ∈ rootE8}
abbrev E8Index := Sum (Fin 8) E8Root
abbrev E8Space := E8Index → ℂ

-- rootBracket : E8Space → E8Space → E8Space, by equation (3).
-- compactConj : E8Space → E8Space, by equation (4).
structure E8Aut where
  toLinearEquiv : E8Space ≃ₗ[ℂ] E8Space
  map_bracket : ∀ x y,
    toLinearEquiv (rootBracket x y) =
      rootBracket (toLinearEquiv x) (toLinearEquiv y)
  map_compact : ∀ x,
    toLinearEquiv (compactConj x) = compactConj (toLinearEquiv x)

-- Group law: composition; identity and inverse from toLinearEquiv.
-- Use the corresponding CoeFun instance below.
noncomputable def autTrace (g : E8Aut) : ℂ :=
  LinearMap.trace ℂ E8Space g.toLinearEquiv.toLinearMap

def fixedSpace {r : ℕ} (ρ : (Fin r → ZMod 2) → E8Aut) :
    Submodule ℂ E8Space where
  carrier := {v | ∀ a, ρ a v = v}
  zero_mem' := by intro a; exact (ρ a).toLinearEquiv.map_zero
  add_mem' := by
    intro v w hv hw a
    rw [(ρ a).toLinearEquiv.map_add, hv a, hw a]
  smul_mem' := by
    intro t v hv a
    rw [(ρ a).toLinearEquiv.map_smul, hv a]

-- I.e. centralize the subgroup, and fix its fixed space pointwise.
def pureCentralizer (ρ : (Fin 3 → ZMod 2) → E8Aut) : Subgroup E8Aut :=
  (Subgroup.centralizer (Set.range ρ)) ⊓
    pointwiseFixer (fixedSpace ρ)
```

Here `pointwiseFixer W` is defined directly as the subgroup with carrier
$\{g:\texttt{E8Aut}\mid\forall v\in W,\ g(v)=v\}$. Its closure proofs
use only composition and inversion. This is not the setwise stabilizer.

The first group of proposed lemmas concerns the finite root algebra:

```lean
theorem rootBracket_lie :
    (∀ x, rootBracket x x = 0) ∧
    (∀ x y z, rootBracket x (rootBracket y z) +
      rootBracket y (rootBracket z x) +
      rootBracket z (rootBracket x y) = 0)

noncomputable def liftAut (L : LiftedAction E8Data.G 5)
    (a : Fin 5 → ZMod 2) : E8Aut

theorem liftAut_zero (L : LiftedAction E8Data.G 5) : liftAut L 0 = 1

theorem liftAut_add (L : LiftedAction E8Data.G 5)
    (a b : Fin 5 → ZMod 2) :
    liftAut L (a + b) = liftAut L a * liftAut L b

theorem liftAut_injective (L : LiftedAction E8Data.G 5) :
    Function.Injective (liftAut L)

theorem liftAut_trace (L : LiftedAction E8Data.G 5)
    (a : Fin 5 → ZMod 2) :
    autTrace (liftAut L a) = (trc L rootE8 a : ℂ)

-- zAut is the +1/-1 operator of equation (14).
theorem typeZero_conj_z (L : LiftedAction E8Data.G 5)
    (F : FixedData L) (a : Fin 5 → ZMod 2)
    (ha : a ≠ 0) (ht : TypeZero F a) :
    ∃ b : E8Aut, b * liftAut L a * b⁻¹ = zAut
```

`typeZero_conj_z` is exactly Lemma 2; its proof uses
`classify_invol`, the two orthogonal frames, elementary root-$SU(2)$
matrices, and the singular-bit spanning tree. In particular, it should not
be replaced by an unproved assertion that an arbitrary change of Cartan
is an `IntEquiv`.

The central finite-dimensional assertion to formalize from Lemmas 3–6 is
the following. Giving an injective encoding into `Fin 16` avoids the
misleading convention `Nat.card X = 0` for an infinite type.

```lean
theorem pure3_pointwise_centralizer_bound
    (ρ : (Fin 3 → ZMod 2) → E8Aut)
    (h0 : ρ 0 = 1)
    (hadd : ∀ a b, ρ (a + b) = ρ a * ρ b)
    (htr : ∀ a, a ≠ 0 → autTrace (ρ a) = (-8 : ℂ))
    (u : Fin 3 → ZMod 2) (hu : u ≠ 0)
    (hz : ρ u = zAut) :
    ∃ enc : pureCentralizer ρ → Fin 16, Function.Injective enc
```

For its proof choose a basis of the three-space starting with $u$.
There is no missing faithfulness hypothesis: $htr$ already implies that
no nonzero vector maps to identity, since identity has trace 248. The
encoding is the 16 Clifford block classes in Lemma 6, after choosing
orthonormal bases of the four joint eigenspaces. Formalizing the proof
does require the Clifford model and the elementary centralizer argument
of Lemma 4; the bound is not asserted as a finite `decide` over arbitrary
complex matrices.

Useful exact intermediate matrix statements are:

```lean
theorem trace_wedge_two (n : ℕ) (Q : Matrix (Fin n) (Fin n) ℝ) :
    2 * (wedgeTwo Q).trace = Q.trace ^ 2 - (Q * Q).trace

theorem orthogonal_pair_blocks
    (Q R : Matrix (Fin 16) (Fin 16) ℝ)
    (hQt : Qᵀ * Q = 1) (hRt : Rᵀ * R = 1)
    (hQ2 : Q * Q = 1) (hR2 : R * R = 1)
    (hcomm : Q * R = R * Q)
    (hQtr : Q.trace = 0) (hRtr : R.trace = 0)
    (hQRtr : (Q * R).trace = 0)
    (ε η : ℝ) (hε : ε = 1 ∨ ε = -1) (hη : η = 1 ∨ η = -1) :
    (((1 / 4 : ℝ) • ((1 + ε • Q) * (1 + η • R))).rank) = 4
```

In the first statement `wedgeTwo Q` means the matrix on the basis indexed
by pairs $i<j$, with entries $Q_{ik}Q_{jl}-Q_{il}Q_{jk}$. This definition
can avoid any exterior-algebra library dependency. The second statement
is the rank-equals-trace argument for its displayed idempotent.

The final Lean-facing statements use only the old types and this new
root-algebra interface:

```lean
theorem fixedSpace_eq_of_p53
    (L : LiftedAction E8Data.G 5) (F : FixedData L)
    (hT : ∀ a, TypeZero F a ↔ (a 3 = 0 ∧ a 4 = 0)) :
    fixedSpace (liftAut L) =
      fixedSpace (fun c : Fin 3 → ZMod 2 => liftAut L (iota3 c))

theorem noP53_of_nontoralU
    (L : LiftedAction E8Data.G 5) (F : FixedData L)
    (hT : ∀ a, TypeZero F a ↔ (a 3 = 0 ∧ a 4 = 0))
    (hU : ∃ u : Fin 5 → ZMod 2,
      u 3 = 0 ∧ u 4 = 0 ∧ L.S u ≠ 1) : False

theorem noP53 : R21.NoP53
```

The proof of the penultimate statement is explicit: choose $u=iota3(c)$
from `hU`, normalize it using `typeZero_conj_z`, conjugate all `liftAut`
matrices by the same `b`, and apply
`pure3_pointwise_centralizer_bound` to their restriction to `iota3`.
`fixedSpace_eq_of_p53` places every full-group element in
`pureCentralizer`. Combining the resulting encoding with
`liftAut_injective` gives an injection

```lean
(Fin 5 → ZMod 2) → Fin 16
```

which contradicts `Fintype.card_le_of_injective` because the two cardinalities
are 32 and 16. The last statement then uses `by_cases` on the toral-$U$
condition and `R23.noP53_of_toralU` in that branch.

All statements in this section are proposed declarations, not unchecked
axioms to add to the proof programme. Their mathematical proofs are the
preceding lemmas. The supplied reference directory lacks some of its
imported modules and a Lake project, so no end-to-end Lean compilation is
claimed for these declarations.

## 8. Reproducible finite checks and exact search spaces

Run, from this directory:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/check_nop53.py
```

Files:

* `scripts/check_nop53.py`: deterministic integer verification.
* `scripts/check_nop53_output.json`: exact resulting counts and both frames.
* `scripts/nop53_certificates.json`: 112 $D_8$ signs, 128 spin-basis signs,
  and a spanning tree on the 135 nonzero singular dual vectors.

The script uses `numpy.int64` only on explicitly small integers, and SymPy
for exact inversion of the fixed 8-by-8 matrices. No floating-point
decision, random test, external data, or network operation occurs. All
integer entries in the enumerations are far below overflow. NumPy
conversions of the exact inverses are checked by integral multiplication
against the identity.

The exhaustive checks and their domains are precisely:

| Check | Domain and size | Result |
|---|---:|---:|
| Root list | 112 integer roots + 128 even-parity half-roots | 240 distinct norm-2 vectors |
| Antisymmetry | All ordered pairs of 248 basis vectors: 61,504 | pass |
| Jacobi | All unordered distinct triples: $\binom{248}{3}=2,511,496$ | pass |
| Invariant form | 16,932 triples with potentially nonzero left pairing, with cyclic coverage | pass |
| $D_8$ bracket identification | All $112^2=12,544$ root pairs | pass |
| Half-spin identification | All $112\cdot128=14,336$ root/weight pairs | pass |
| Half-spin weight graph | 128 vertices, 3,584 directed nonzero edges | connected |
| Toral traces | All $2^8=256$ dual bit vectors | 248 once, $-8$ 135 times, 24 120 times |
| Singular-vector orbit | 135 vertices, eight generators; 1,080 edges checked | one orbit |
| Orthogonal frames | Two explicit 8-by-8 frames | Gram $2I$, product of reflections $-I$ |
| P53 character transform | 32 elements times 32 characters | multiplicities $24^1,8^{28},0^3$ |
| Clifford block group | All $32^2=1,024$ products of the 32 signed block monomials | commuting involutions, closed |
| Final block classes | Quotient those 32 elements by the full volume | 16 classes |
| Block-group traces | All 16 quotient classes | 248 once, $-8$ seven times, 24 eight times |

Antisymmetry makes the Jacobi expression alternating, so triples with
repeated arguments give zero and the displayed unordered triples cover
every remaining case. For the invariant-form check, put
$A=B([i,j],k)$, $D=B([j,k],i)$, $E=B([k,i],j)$. The checker tests
$A=D$ whenever $A$ has nonempty potential support, and likewise under
cyclic permutation. If one side alone were nonzero, these cyclic tests
would detect it. Thus the reduced check covers all triples. A Lean port
may instead run the unoptimized $248^3=15,252,992$ tests, or prove
invariance directly from (3).

The finite checks are small local certificates, **not** an enumeration of
rank-5 lifted actions. No claim is made to have searched their full space.
The arguments concerning arbitrary phases, arbitrary Clifford elements,
and arbitrary centralizer matrices are the general proofs in Lemmas 2 and
4–6; they are not inferred from these tables.

The successful run in `instrMCPdev` reported peak resident memory
**92,717,056 bytes**, below the 4 GB limit. The saved outputs were produced
only after all assertions passed.

For Lean certification, use the existing `rootE8` enumeration as the
canonical root list. Identify (11) with that list by checking its 240
entries and using the existing norm-2 completeness theorem. The signs
in the JSON certificate are indexed by lexicographically ordered doubled
Euclidean roots, as recorded in the file. Check the sign identities as
Boolean equalities over the indicated finite domains, then transfer them
to bilinear maps by basis extensionality. For the orbit certificate, a
short inductive checker reads each parent edge and proves membership in
the generated orbit; enumeration of all 256 bit vectors establishes
coverage. None of this requires trusting a search heuristic or the
Python interpreter in the eventual Lean proof.

## 9. The proposed heuristic

The blanket claim that every non-toral rank-5 elementary abelian subgroup
of $E_8(\mathbb C)$ is 2B-pure is **false**. For example, the construction
denoted $F_{2,0}$ in Jun Yu, *Elementary abelian 2-subgroups of compact
Lie groups*, Sections 8.1 and 8.3, has involution-type description
$A^2\times B_3$: it has three type-2B and twenty-eight type-2A nonidentity
elements. Here $B_3$ is a rank-3 2A-pure subgroup. Such a three-space
cannot be toral: a quadratic form over $\mathbb F_2$ cannot take value 1
at all seven nonzero vectors of a three-space (sum its values over the
three-space). Thus this rank-5 example is non-toral. Reference:
[arXiv:1108.2398](https://arxiv.org/abs/1108.2398),
[Section 8](https://arxiv.org/html/1108.2398#S8).

This literature lookup is used only to assess the heuristic, not as a
premise of the proof above. Also, $S_u\ne1$ only says that the given
lattice Cartan is moved; it does not imply that the subgroup is non-toral
after conjugation in the auxiliary matrix group.

Finally, fixed ranks $d\in\{0,2,4,6,8\}$ do not cover all involutions of
$W(E_8)$: a root reflection has fixed rank 7. Lemma 2 uses the actual
twelve signed models supplied by R13, including the odd fixed ranks,
and makes no even-rank restriction.
