# Round 9, thread A — candidate ledger

**Decision: no flagship qualifies.** Twelve candidates were drawn before exact
testing. One is known, two are corollaries/reformulations, five are false
(including one whose refutation is a literature corollary), and four remain
unresolved without meeting the promotion standard. All categories are over the complex numbers and
semisimple with finitely many simple objects. D denotes FPdim(C), E denotes
the Frobenius–Schur exponent, and G(C) is the group of invertible simples.
The statements below are proposals, not assertions of established results.
The budget and A419 are reserved and are not candidates in this ledger.

## A901 — Square-free norm rigidity

**GUESS.** If C is a pseudo-unitary fusion category, D is irrational, and
the positive integer Norm_{Q(D)/Q}(D) is square-free, then C has Fibonacci
fusion rules: rank two and X²=1+X.

**WHY IT MATTERS.** Arithmetic classification of fusion categories: this
would completely classify the nonintegral square-free-norm stratum and
make any other example a new arithmetic exception to the known zoo.

**Smallest CASE.** Fibonacci, D=(5+sqrt(5))/2, norm 5.

**Novelty: KNOWN. Validity: THEOREM; dropped before testing.** Schopieray
[ScN, Theorem 4.13] proves the stronger spherical statement: an irrational
formal codegree of square-free norm is (5±sqrt(5))/2, and the category is
Fibonacci or its non-pseudo-unitary Galois conjugate. D is a formal codegree;
pseudo-unitarity selects Fibonacci. This is an explicit theorem, not a new
conjecture or an inference from a small database. The first arXiv query and
Scholar query both found this paper. Full text was downloaded and inspected.

## A902 — Exponent detected by cyclic Morita subcategories

**GUESS.** For every integral fusion category C, E is the least common
multiple of FSexp(P), where P runs over pointed fusion subcategories with
cyclic group of simples in all fusion categories Morita equivalent to C.
The empty least common multiple is 1.

**WHY IT MATTERS.** The effective exponent problem: the law would imply
E divides D², because the order of every such cyclic subcategory divides
D and the exponent of Vec_{C_m}^omega divides m². A failure in a class
known to satisfy that numerical bound would reveal the obstruction to
detecting exponent by cyclic symmetry sectors.

**Smallest CASE.** Pointed cyclic categories with a primitive associator;
these are expected to attain the quadratic exponent scale.

**Novelty: RELATED. Validity: REFUTED.** [NS, Theorem 9.2] already gives
exactly the cyclic restriction formula in the group-theoretical range. Its
extension to all integral categories fails at a standard non-group-theoretical
Tambara–Yamagami category. No new exponent bound is established.

Take A=F_3², chi(x,y)=zeta_3^(x dot y), tau=1/3 and
C=TY(A,chi,tau). Its dimensions are nine 1's and one 3, so D=18.
The form is anisotropic: x_1²+x_2²=0 has only the zero solution over F_3.
Thus C is not group-theoretical [GNN, Theorem 4.6; JL, Theorem 1.1].

Here is a certificate over the **entire Morita class**, not just C itself.

1. Integrality is Morita invariant [ENO05, Theorem 8.35], as are dimension
   and group-theoreticity.
2. [JL, Theorem 1.1] says every integral non-group-theoretical category of
   dimension 18 is an anisotropic TY category on F_3², with either sign of tau.
3. In each such category the invertibles form the untwisted Vec_(F_3²).
   Every cyclic pointed subcategory therefore has exponent 1 or 3; some have 3.
4. [GNN, Proposition 4.1 and the twist formula following (35)] gives a center
   with dimension spectrum 1^18, 2^36, 3^18. For
   rho_b(x)=zeta_3^(x dot x+b dot x), the sums of rho_b(x)^(-1) are
   -3 zeta_3^t. Consequently the odd twists are square roots of -zeta_3^t.
   Their order counts are: 2 of order 4 and 16 of order 12. The other twists
   have counts 18 of order 1 and 36 of order 3.
5. Hence FSexp(C)=ord(T_Z(C))=12 [NS, Theorems 7.7–7.8], whereas the proposed
   least common multiple is 3.

**Exact data:** [ty_exponent_counterexample.json](results/ty_exponent_counterexample.json).
The script verifies anisotropy, all nine character refinements and Gauss sums,
the 72 twist orders, the fusion-ring identities, and dimensions. The published
classification and center formula are categorical inputs, not claims proved by
the script. In particular 12 divides 18²: this does **not** refute the separate
quadratic numerical exponent bound. It is a useful failed reduction, not a flagship.

## A903 — Definition over the twist field

**GUESS.** Every integral modular category C admits a split ribbon form
over Q(zeta_E): fusion spaces have bases with all associator, braiding,
duality, and twist coefficients in this field. Extension of scalars to C
recovers the given ribbon category.

**WHY IT MATTERS.** The arithmetic form of the zoo problem: a positive
answer gives a specified field for a search for integral modular categories;
a failure would exhibit integral modular structure invisible to the
cyclotomic field of its modular data. The relationship to ENO must be
verified, rather than presumed.

**Smallest CASE.** Pointed modular categories and untwisted finite-group
doubles; cocycle and representation splitting fields are the first stress test.

**Novelty: RELATED. Validity: UNRESOLVED; not promoted.** The exact conductor
field claim was not located, but this is not a novelty certificate. [MS,
Theorems 1.1–1.2] treats split cyclotomic forms and proves the Haagerup center
is defined over Q(zeta_39). [Gal, Proposition 2.5 and Theorem 3.7] gives descent
obstructions and forms for quantum-group fusion categories, with explicit
warnings about the additional ribbon structure. The newer [GSY, Theorem 7.2]
reports a **noncyclotomic modular category**, the center of the C5 HI category;
its dimension is nonintegral, so it does not refute this card. It does refute
the older unrestricted modular cyclotomicity conjecture cited there as
Davidovich–Hagge–Wang Conjecture 4.5.

**Proved construction cases.** A pointed modular category has an abelian
cocycle representative with coefficients in the roots generated by its quadratic
form q; these lie in Q(zeta_E). For untwisted D(G), E=exp(G), and this field
splits the representations of every centralizer. The double Hopf algebra, its
R-matrix and its ribbon element are defined over the same field; choosing
intertwiners by linear algebra gives a split ribbon form. This covers all finite
groups, not just a character-table sample. The explicit construction in
[GNN, Sections 4.1–4.3] also supplies the dimension-324 center of the A902 TY
example over Q(zeta_12): chi, tau, rho, epsilon and Delta all lie there.
The scalar inventory is exact; no full new F-symbol table was computed.

**Gap that prevents promotion.** General twisted doubles at their *minimal*
exponent field, and general integral condensation/Morita outputs, were not
cleared. A need for a larger cyclotomic field would refute this exact-field
guess without necessarily producing a new exotic category or contradicting
ENO. No theorem making this exact-field property a necessary consequence of
weak group-theoreticity was found. Thus the original WHY IT MATTERS promise
does not reach the requested named-open-problem consequence. The likely kill
route is a split-descent/Brauer obstruction in a twisted group construction.

## A904 — Three strands detect all braid infinitude

**GUESS.** If a unitary braided fusion category has a self-dual simple
tensor generator X and the B_3 image on every Hom(Y,X^tensor3) is finite,
then it has property F: all braid images on all tensor powers of all objects
are finite.

**WHY IT MATTERS.** Property F: this would reduce a universal braid-image
problem to finitely many explicit three-strand matrix groups for a generator.

**Smallest CASE.** The fundamental generator of SU(2)_k.

**Novelty: COROLLARY (known refutation). Validity: REFUTED.** Take SU(2)_8
and its self-dual fundamental generator X. The two nonzero three-strand
channels have dimensions 2 and 1. On the two-dimensional channel the ratio
of the two braid eigenvalues is a primitive fifth root; its projective order
is 5. The representation is irreducible, and [RT, Theorem 2.1(b)] makes its
image finite. The one-dimensional channel also has finite image. But the
type-A braid-image classification recalled in [NR, introduction] says
C(sl_2,q,ell) has property F only for ell in {2,3,4,6}; here ell=10.
Thus longer tensor powers do have infinite braid image. D=30+10sqrt(5).
This is a short deduction from known results, dropped at Stage 2 rather than
advertised as a newly discovered counterexample. Exact parameter data are in
[braid_counterexamples.json](results/braid_counterexamples.json).

## A905 — A nonintegral braid trace witnesses non-weak-integrality

**GUESS.** In every unitary braided fusion category that is not weakly
integral, there are simple X,Y and b in B_3 for which the ordinary matrix
trace of b on Hom(Y,X^tensor3) is not an algebraic integer.

**WHY IT MATTERS.** Property F: a finite-order matrix has algebraic-integer
trace, so this certificate would prove the difficult implication from finite
braid images to weak integrality, with a three-strand witness.

**Smallest CASE.** Fibonacci's two-dimensional B_3 representation.

**Novelty: RELATED. Validity: REFUTED.** Use the standard Fibonacci data
[Nayak, Section IV.B]. Put a=(sqrt(5)-1)/2 and b=sqrt(a). The only nontrivial
associator is F=[[a,b],[b,-a]], with F²=I, and
R=diag(exp(-4pi i/5),exp(3pi i/5)). Both a and b are algebraic integers:
a²+a-1=0 and b⁴+b²-1=0. Therefore F, F^(-1), R and R^(-1) have
algebraic-integer entries. So do **every word** in the two B_3 generators
R and FRF and their inverses, and all their ordinary traces.
The other channel is scalar with a root-of-unity eigenvalue; X=1 is trivial.
This exhausts the simple X,Y choices. Yet D=(5+sqrt(5))/2 is not an integer.

The argument rules out the proposed certificate for every braid word, not
merely every word below a searched length. It does not assert finite image.
Exact polynomial and matrix checks are in
[braid_counterexamples.json](results/braid_counterexamples.json). The standard
matrices and Property F context are prior work; the negative test is not a new
positive law.

## A906 — Finite monomial braid models

**GUESS.** For every weakly integral unitary braided fusion category,
each braid representation on Hom(Y,X^tensor n), X and Y simple, is
conjugate to a group of monomial matrices whose nonzero entries are roots
of unity in one finite cyclotomic field for that representation.

**WHY IT MATTERS.** Property F: such a finite monomial model would prove
the weak-integrality-to-finite-image implication constructively.

**Smallest CASE.** Ising on three sigma strands, compared with finite-group
doubles, where monomiality is a natural construction.

**Novelty: RELATED. Validity: REFUTED.** The Ising representation on
Hom(sigma,sigma³) has projective generators diag(1,i) and
H diag(1,i) H, H=2^(-1/2)[[1,1],[1,-1]]. Their adjoint actions on the Pauli
coordinates are quarter-turns about the z and x axes. Exact closure yields
24 matrices, with element-order counts 1:1, 2:9, 3:8, 4:6 (the rotational
cube group S4). A finite projective monomial group in dimension two has a
cyclic subgroup of index at most two. A group of order 24 whose maximum
element order is 4 has no such subgroup. Thus this finite Ising image cannot
be conjugated into monomial matrices. D=4, so the hypothesis holds.

See [braid_counterexamples.json](results/braid_counterexamples.json).
This kills a stronger model of Property F, not Property F itself. The relevant
finite-image and primitive/imprimitive distinction is already in [RT, NR].

## A907 — No stretched odd Haagerup–Izumi category

**GUESS.** For an odd finite abelian group G with |G|>1, a unitary fusion
category with simples {g,g rho:g in G}, rho*=rho, rho g=g^{-1}rho, and
rho²=1+s sum_{g in G} g rho, s a positive integer, must have s=1.

**WHY IT MATTERS.** Existence of generalized Haagerup categories: this
would exclude the entire stretched family, including s=2, which the
budget's upper threshold does not exclude.

**Smallest CASE.** G=C3, s=2. The ordinary Haagerup category has s=1.

**Novelty: RELATED. Validity: UNRESOLVED; not promoted.** [GSY, Remark 6.4]
explicitly discusses exactly these stretched fusion rules. Its relative-center
construction sends an existing stretch-s HI category to a near-group category
with group E_Omega of order |G|² and multiplicity s|G|². It cautions that the
converse needs additional central algebra and splitting data. [Izumi,
Theorem 12.9] is the predecessor cited there. The assertion s=1 was not located
as a theorem; no originality claim is made for restating this existing family
as a nonexistence question.

**Exact test.** The twelve rings for G=C3,C5,C7,C9 and s=1,2,3 satisfy the
unit, duality, Frobenius reciprocity and associativity identities. At G=C3,s=2,
d=3+sqrt(10), D=60+18sqrt(10), rank=6. This is a **bare fusion ring**,
not a category, and so is neither a counterexample nor positive categorical
evidence. Known unitary HI examples at s=1 pass; [GSY, Theorem A(1)] provides
uniform spherical/pseudo-unitary existence at s=1, while its Remark 3.8 leaves
uniform unitarity open. We do not upgrade pseudo-unitarity to unitarity.

**First unresolved target here:** C3,s=2, already with trivial pointed
associator. No cubic pentagon or recoupling obstruction was found. This card
offers no new invariant or reduction beyond the literature's stretch/near-group
relation, so it does not qualify as a flagship. Data:
[stretched_rings.json](results/stretched_rings.json).

## A908 — Equal quadratic units force a free orbit

**GUESS.** If all noninvertible simples of a nonpointed fusion category have the
same quadratic irrational algebraic-unit FP dimension d, then G(C) acts
freely and transitively on those simples by left tensor product.

**WHY IT MATTERS.** Generalized Haagerup classification: this would reduce
the classification with a uniform quadratic-unit spectrum to the single
free-orbit setting before solving associativity equations.

**Smallest CASE.** Fibonacci and the Haagerup even part with six simples.

**Novelty: COROLLARY. Validity: PROVED AT RING LEVEL; dropped.** [ScNG,
Lemma 2.6] already proves transitivity for every irrational two-dimension
fusion ring. Here is the entire extra argument for freeness. Write
d²=a+bd by decomposing XX*, where a is the number of invertible summands
and b is the total multiplicity of noninvertibles. Frobenius reciprocity gives
a=|Stab_G(X)|>=1. Irrationality makes x²-bx-a the minimal polynomial of d.
Since d is an algebraic unit, its norm -a is ±1; thus a=1. Alternatively,
for any two noninvertibles X,Y, comparison of the 1,d coefficients in XY*
gives exactly one invertible summand, proving freeness and transitivity at
once. No associator, braiding or categorification is used. This is not a
genuinely categorical obstruction.

## A909 — Multiplicity-free integrality forces weak group-theoreticity

**GUESS.** An integral fusion category whose fusion coefficients all
belong to {0,1} is weakly group-theoretical.

**WHY IT MATTERS.** ENO's question: this would settle the entire
multiplicity-free integral stratum, while a counterexample would be a
counterexample to ENO in that especially searchable stratum.

**Smallest CASE.** Integral Tambara–Yamagami categories, including those
that are not group-theoretical; group-theoretical and weakly
group-theoretical must not be conflated.

**Novelty: RELATED. Validity: UNRESOLVED; not promoted.** [ENO, Question 2]
asks the unrestricted weakly integral question. [Vercleyen] discusses the
low-rank multiplicity-free census and carefully distinguishes completeness
and correctness assumptions. Neither source establishes the present all-rank
restriction, and the search did not establish that this exact restriction is new.

**Exact screen.** All 115 supplied based rings were independently checked
for unit, duality, reciprocity and associativity. Positive Perron eigenvectors
were detected exactly using integer roots of the characteristic polynomial of
the strictly positive sum of fusion matrices. There are **28 integral rings**,
distributed by rank 1 through 7 as (1,1,2,3,6,6,9), with maximum D=42.
Their possible global dimensions are
{1,2,3,4,5,6,7,8,10,12,14,15,16,18,22,24,42}.
Any categorification is already weakly group-theoretical by [ENO,
Theorems 1.6 and 9.2]: all dimensions but 42 have at most two prime factors,
and 42 is a product of three distinct primes. This does not assert that all
28 rings are categorifiable.

**Beyond group-theoretical categories.** The anisotropic TY category in A902
is integral and multiplicity-free, but not group-theoretical. It is a Z2
extension of Vec_(F_3²), hence nilpotent and weakly group-theoretical. Thus
it passes the actual claim, and refutes the tempting replacement of “weakly
group-theoretical” by “group-theoretical.” All TY categories are known WGT.
Nikshych's non-group-theoretical examples [Nik] are also WGT and are not
counterexamples merely by being non-group-theoretical.

**Promotion gap.** No smallest open categorical case or additional structural
reduction was identified. On every actual example the conclusion was known
without the multiplicity hypothesis. This is a restriction of ENO, with no
new evidence outside its known range. Data:
[ring_screen.json](results/ring_screen.json).

## A910 — The second near-group level is unique

**GUESS.** A unitary near-group category G+m with irrational noninvertible
dimension and m=2|G| has G isomorphic to C3.

**WHY IT MATTERS.** Near-group existence and classification: this would
classify the upper known level, excluding all other groups at that level.
It does not assert the budget or exclude levels at least three.

**Smallest CASE.** The known C3+6 category; the next group orders must be
checked against the published near-group exclusions before naming an open case.

**Novelty: RELATED. Validity: UNRESOLVED; not promoted.** [Izumi, Section 10]
studies exactly m=2|G| and Theorem 10.19 gives the two complex-conjugate
unitary C3+6 categories. It does not classify that level for all G. [ScNG,
Theorem 1.1] excludes the second level for all elementary abelian 2-groups;
the rank-two and rank-three results cited there exclude G=1,C2. These
published exclusions and the known C3 case are not new evidence.

For C3+6, d=3+2sqrt(3), D=24+12sqrt(3), rank=4. The first further cyclic
target left unresolved by the sources actually checked here is C4+8:
d=4+2sqrt(5), D=40+16sqrt(5), rank=5. We do **not** certify this as the
smallest open case in the entire current literature. A targeted Scholar search
found papers about C4+4 and C8+8, which are level one and do not settle C4+8.
The 2026 triangular-prism construction [HLPR] also concerns level one.

No new obstruction to level two was found. This remains a direct fragment
of the pre-existing near-group classification problem, not a new flagship law.
Exact dimension data: [near_group_dimensions.json](results/near_group_dimensions.json).

## A911 — Central algebra certificates for Frobenius divisibility

**GUESS.** For every integral fusion category C and every simple X,
Z(C) contains a connected etale algebra of FP dimension FPdim(X).

**WHY IT MATTERS.** Categorical Kaplansky/Frobenius: the local-module
dimension D²/FPdim(X)² would be an integer, forcing FPdim(X) to divide D.
This is a proposed structural certificate for the divisibility, stronger
than the divisibility itself.

**Smallest CASE.** Rep(S3), then perfect groups with few subgroup indices.

**Novelty: RELATED. Validity: REFUTED.** Take C=Rep(A5), with character
degrees 1,3,3,4,5. In Z(C)≃Z(Vec_(A5)), [Dav, Theorem 3.5.1] classifies
connected etale algebras by H<=A5, F normal in H, and compatible cocycle
data. Their dimension must be [A5:H]|F|. Exact subgroup closure gives all
59 subgroups; enumerating every normal pair gives the necessary dimension set
{1,5,6,10,12,15,20,30,60}. Neither 3 nor 4 occurs. One degree-three simple
therefore disproves the guess. No choice of cocycle can repair the missing
dimension. Cocycle compatibility need not be tested to establish this absence.

The script also verifies the complete A5 character table and fusion coefficient
integrality (maximum multiplicity 2). See
[a5_algebra_counterexample.json](results/a5_algebra_counterexample.json).

**Symbolic high-power test.** The same failure occurs in Rep(A5^k) for every
k>=1: a degree-three simple is pulled back from one factor. A dimension-three
algebra would require either an index-three subgroup or a normal subgroup of
order three. A5^k is perfect and centerless; it has neither. In particular the
failure does not disappear under tensor powers. It does not refute Frobenius
divisibility—3 and 4 both divide 60—only the proposed central-algebra certificate.

## A912 — Descent by a finite simple grading

**GUESS.** Every nontrivial integral fusion category is Morita equivalent
to a fusion category faithfully graded by a nontrivial finite simple group.

**WHY IT MATTERS.** ENO's question: induction on dimension of the neutral
component would prove weak group-theoreticity for all integral categories;
the canonical dimension grading would then extend this to weakly integral
categories.

**Smallest CASE.** Rep(G), using its pointed Morita partner and a simple
quotient of G.

**Novelty: COROLLARY/REFORMULATION. Validity: EQUIVALENT TO AN EXISTING
OPEN CONJECTURE; dropped, not called a theorem.** This follows directly from
[ENO, Definition 1.1 and Question 2] as a reformulation of ENO's question.
If every integral category is WGT, take a nilpotent Morita partner. Its last
nontrivial extension is faithfully graded by a finite group G; quotient G by
a maximal proper normal subgroup to obtain a nontrivial simple grading.
Conversely, the proposed descent has an integral neutral component of strictly
smaller dimension: integrality of the Morita partner follows from [ENO05,
Theorem 8.35]. Induction on D, closure of WGT under extensions, and Morita
invariance prove all integral categories WGT. The standard elementary-abelian
2-group dimension grading then reduces any weakly integral category to its
integral neutral part, proving the full ENO statement. Thus this is a restated
open conjecture, not a newly justified algorithm or a new numerical law.

## Specialization audit

“Outside” means the hypothesis fails, not that a category supplied a positive
test. “Known” identifies the group-theoretic content which cannot by itself
justify significance. Rep(G) has its usual symmetric braiding when needed;
it is not silently treated as modular.

| Card | Rep(G) | D^omega(G) | Pointed categories | Tambara–Yamagami |
|---|---|---|---|---|
| A901 | D integer: outside | D integer: outside | D integer: outside | D=2|A| integer: outside |
| A902 | Known via pointed Morita partner | Known group-theoretical case [NS] | Known cyclic-restriction formula | **False** for the integral anisotropic dimension-18 example |
| A903 | Usually outside modular scope | Untwisted proved by splitting fields; exact-field twisted case not settled | Proven by abelian-cocycle construction when modular | Usually not modular; the integral dimension-324 center has the explicit Q(zeta_12) construction |
| A904 | Symmetric braid images factor through symmetric groups | Property F already known; the three-strand hypothesis adds no new group result | Finite images; generator hypothesis may fail | Braided TY is a known finite-image range; arbitrary TY has no given braiding |
| A905 | Weakly integral: outside | Weakly integral: outside | Weakly integral: outside | Weakly integral: outside |
| A906 | Finiteness is known; monomiality of every fusion channel does not follow | Finiteness is known; no claim that every channel is monomial | Simple-object channels are one-dimensional | **False** already for the braided Ising TY category |
| A907 | Integral dimensions: outside | Integral dimensions: outside | No rho: outside | Its m=0 rule is outside the stated stretched HI family |
| A908 | Integral dimensions: outside | Integral dimensions: outside | Nonpointed hypothesis fails | sqrt(|A|) is not an irrational algebraic unit |
| A909 | Group-theoretical, whether MF or not | Group-theoretical, whether MF or not | Group-theoretical | All TY are WGT; integral anisotropic TY shows why “weakly” is essential |
| A910 | The irrational second level cannot be a representation category | Integral dimensions: outside | No noninvertible simple: outside | m=0 is not level two |
| A911 | **False** for A5 | Also false for D(A5), by the product-group argument below | Unit algebra handles d=1 | General central algebra construction was not established; unnecessary after the A5 kill |
| A912 | Known via Vec_G and a simple quotient of G | Known WGT range | Faithful grading composed with a simple quotient | Its canonical Z2 grading supplies descent |

For the D(A5) entry of A911, Z(D(A5)) is braided equivalent to
D(A5) boxtimes D(A5)^rev, hence to D(A5×A5). The electric degree-three
simple and the same necessary algebra-dimension obstruction give the failure.
This is an analytic deduction from the all-product argument, not a second
enumeration of the 3,600-element group.

## Gauntlet: exact coverage and limits

No survivor is labeled “passed the full gauntlet.” For universal claims already
refuted, further testing cannot restore validity. For structural assertions that
are theorems throughout an entire family, the table records that proof rather
than inventing a finite enumeration. See the machine-readable
[gauntlet_scope.json](results/gauntlet_scope.json).

| Required family | Work actually completed | What it does not establish |
|---|---|---|
| Rep(G), D(G), all groups of order <=60 | All-group proofs for A902's group-theoretical specialization, A903's untwisted-double construction, and A909's implication. Exact A5 character table and all 59 subgroups for A911. | No claim to have computed character/fusion tables for every small group; GAP was unavailable. |
| Sporadic, Lie-type, few-class and large-degree groups | The same proofs apply to **every** finite G, hence to these extreme groups as well. | No new significance from the group-theoretical range; no enumeration of sporadic tables. |
| Twisted doubles | All-group A902 and A909 proofs include arbitrary cocycles. For cyclic groups of orders 1–60, 1,830 cocycle classes have exact exponent checks against every cyclic restriction. 60,710 cocycle equations were checked for the generator class at n<=12; linearity in the class parameter covers every class at these orders. | A903's exact split field is not proved for arbitrary twisted doubles. Exponent data alone are not F-symbol descent data. |
| Fun(G/H) | Untwisted local output D(H); arbitrary subgroup H is covered by the same group proofs. Compatible twisted restrictions likewise stay group-theoretical. | No assertion that an arbitrary cocycle supports every chosen condensation. |
| C[N], N normal | Untwisted local output D(G/N), again covered for every quotient. | General twisted magnetic condensation needs its own compatibility data. |
| Walls (Vec_G)^H | Morita equivalent to the pointed crossed product Vec_(G semidirect H), hence group-theoretical. Includes conjugation actions and the S6/S5 type of wall. | Most walls are not modular; A903 applies only where modular or to their centers. No old wall multiplicity bound is reused. |
| Products to arbitrary power | FSexp is an lcm, M multiplies, WGT is closed under products. A911 fails in Rep(A5^k) for every k>=1, by a symbolic subgroup argument. | No unproved closure assertion for A903's exact field. Producting a candidate outside A907/A910's one-orbit hypothesis is not a test of those cards. |
| Fiber products to arbitrary power | Every common-quotient fiber product is a finite group, so the all-group statements apply at every power. | No interchange of sums with powers and no extrapolation from a few small powers; non-group categorical fiber constructions were not cleared. |
| Haagerup and larger HI examples | Known unitary s=1 examples satisfy A907; all two-dimension quadratic-unit examples obey A908's ring proof. Twelve stretched rings were checked exactly. | s>=2 records are bare rings. The uniform s=1 construction in [GSY] is spherical/pseudo-unitary; uniform unitarity is not assumed. |
| Extended Haagerup, Asaeda–Haagerup | Their nonintegral global dimensions exclude the integral-scope cards; their fusion rules are not the free odd-group HI rule of A907 or the near-group rule of A910. A908 is already a ring theorem wherever applicable. | No new F-symbol, indicator or center computation for these categories. Exclusion by hypotheses is a weakness of this candidate set, not positive support. |
| Near-groups | Known C3+6 at the second level; published elementary-2-group exclusions. Exact displayed dimensions for C4+8 are only a proposed ring case. | No new pentagon obstruction or classification of level two. |
| Low-level quantum groups | SU(2)_8 gives A904's literature refutation; exact Fibonacci and Ising certificates refute A905 and A906. Integral metaplectics are already WGT whenever A909's MF hypothesis holds. | No exhaustive quantum-group split-field computation for A903. |
| Integral non-group-theoretical examples | The dimension-18 anisotropic TY category kills A902 across its whole Morita class, while satisfying A909. Nikshych's dimension-4p² construction is known WGT. | “Not group-theoretical” must not be reported as “not weakly group-theoretical.” |
| Supplied rings | All 115 replayed; 28 integral, all D<=42 and hence in the known WGT dimension range if categorifiable. | A based ring is not a category; no associator solutions are certified by this test. |

The twisted-cyclic exponent formula checked is
E(Vec_(C_n)^omega_a)=n²/gcd(n,a), including a=0. Equality E=n² occurs for a
coprime to n. The double has the same E and dimension n². These are familiar
extremal cases from [NS], not newly discovered equality cases for a flagship.
Full records: [twisted_cyclic.json](results/twisted_cyclic.json).

## Stage 4: significance ranking of the unresolved cards

| Priority | Card | Named-problem consequence | Why it is not promoted |
|---|---|---|---|
| 1 | A907 | Exclude stretched HI categories, including the level missed by the budget's upper threshold | The family and reduction to near-groups are already explicit. No new law or obstruction was found; C3 stretch two remains untouched. |
| 2 | A909 | Settle ENO in the integral multiplicity-free stratum | No first open categorical case or reduction beyond the existing conjecture; all finite evidence is covered by known classification. |
| 3 | A903 | Make an exact-field search for integral modular structures possible | Exact-field novelty and full gauntlet are unestablished; a counterexample need not be a new exotic or an ENO counterexample. |
| 4 | A910 | Classify the second irrational near-group level | A direct existing existence problem, with no new invariant and no new exclusion. |

**No FLAGSHIP.tex was generated.** The strongest completed result of this run
is the *negative* A902 Morita-class certificate. It is assembled from existing
classification and center theory; it is not proposed as a new theorem of the
field. The most direct next falsification targets would be a twisted-double
split-field obstruction for A903, or a genuine C3 stretch-two construction
for A907. The latter would be a new exotic; a based-ring solution alone is
insufficient.

## Literature audit and source log

The audit used the current math.QA arXiv listing, one arXiv API query and one
Google Scholar query for **each of the twelve cards**, primary PDF downloads,
full-text searches, and follow-up citation chasing. Search statements were
saved before running `exact_checks.py`. Bibliographic hits are not counted as
reading a proof. Targeted results and limits, rather than a claim of exhaustive
novelty, are recorded above.

| Card | Initial Scholar query | Primary full-text target |
|---|---|---|
| A901 | `"fusion categories" "square-free norm"` | [ScN], Theorem 4.13 |
| A902 | `fusion category exponent cyclic subcategories Morita` | [NS], Theorem 9.2; citation chase to [JL] and [GNN] |
| A903 | `"integral" "modular categories" "cyclotomic" field definition` | [MS], [Gal], [GSY] Section 7 |
| A904 | `"Rowell" "Tuba" "finite" "B_3"` | [RT], Theorem 2.1; [NR] type-A finite-image range |
| A905 | `"Fibonacci" "braid" "algebraic integers"` | [NR]; then [Nayak] Section IV.B |
| A906 | `"Ising" "monomial" "braid"` | [RT] primitive/imprimitive distinction; [Nayak] Ising matrices |
| A907 | `"Haagerup" "stretched"` | [GSY], Remark 6.4 and [Izumi] |
| A908 | `"fusion categories" "same" "dimension" "generalized near-group"` | [ScNG], Lemma 2.6 |
| A909 | `"multiplicity-free" "integral" "weakly group"` | [ENO], [Vercleyen], [Nik] |
| A910 | `"near-group" "2n" "conjecture"` | [Izumi] Section 10; [ScNG]; later [HLPR] |
| A911 | `"etale" "algebra" "Frobenius" "fusion"` | [Dav], Theorem 3.5.1 |
| A912 | `"fusion categories" "Morita" "simple group" "weakly"` | [ENO], Definition 1.1 and Question 2 |

The exact arXiv query strings, URLs, retrieval times, response hashes, extracted
result blocks, and follow-up queries are preserved in
[stage2_search_log.json](results/literature/stage2_search_log.json),
[followup_search_log.json](results/literature/followup_search_log.json),
[structural_followup_log.json](results/literature/structural_followup_log.json),
[citation_chase_log.json](results/literature/citation_chase_log.json), and
[final_novelty_followup_log.json](results/literature/final_novelty_followup_log.json).
The saved [full-text hit index](results/literature/fulltext_search_hits.json)
includes file names, regex queries and numbered excerpts.

**Retrieval limitations/corrections.** The first arXiv HTML query timed out;
the listing and later API queries succeeded. The Google web probe returned
a redirect shell, while Scholar returned actual result blocks (some queries
were poorly targeted and produced irrelevant hits). A Semantic Scholar probe
returned HTTP 429. An incorrectly guessed arXiv identifier, 1311.5452, is an
unrelated polymer paper and was excluded; the correct Fibonacci review is
0707.1889. The withdrawn 2608.14972 exponent preprint was not used.
These failures and exclusions are retained in
[excluded_retrievals.json](results/literature/excluded_retrievals.json).
No card receives an unqualified claim of being new.

### References actually used

All listed PDFs and their text extracts are in `results/literature/`.

- **[ScN]** A. Schopieray, *Norm, trace, and formal codegrees of fusion categories*,
  [arXiv:2005.13760](https://arxiv.org/abs/2005.13760), Theorem 4.13.
- **[NS]** S.-H. Ng and P. Schauenburg, *Frobenius–Schur Indicators and Exponents
  of Spherical Categories*, [arXiv:math/0601012](https://arxiv.org/abs/math/0601012),
  Theorems 7.7, 9.2 and Corollary 7.8.
- **[CPS]** A. Czenky, J. Plavnik and A. Schopieray, *On Frobenius–Schur exponent
  bounds*, [arXiv:2404.06643](https://arxiv.org/abs/2404.06643). Prime-power
  hypotheses are essential; no unrestricted result was inferred from its bounds.
- **[ENO05]** P. Etingof, D. Nikshych and V. Ostrik, *On fusion categories*,
  [arXiv:math/0203060](https://arxiv.org/abs/math/0203060), Theorems 8.33–8.35.
- **[ENO]** The same authors, *Weakly group-theoretical and solvable fusion
  categories*, [arXiv:0809.3031](https://arxiv.org/abs/0809.3031), Definitions
  1.1–1.2, Theorems 1.5–1.6 and 9.2, Section 11 Questions 1–2.
- **[JL]** D. Jordan and E. Larson, *On the classification of certain fusion
  categories*, [arXiv:0812.1603](https://arxiv.org/abs/0812.1603), Theorem 1.1.
- **[GNN]** S. Gelaki, D. Naidu and D. Nikshych, *Centers of graded fusion
  categories*, [arXiv:0905.3117](https://arxiv.org/abs/0905.3117), Sections 4.1–4.3
  and Theorem 4.6.
- **[MS]** S. Morrison and N. Snyder, *Non-cyclotomic fusion categories*,
  [arXiv:1002.0168](https://arxiv.org/abs/1002.0168), Theorems 1.1–1.2.
- **[Gal]** C. Galindo, *On Split Forms of Fusion Categories*,
  [arXiv:2608.23743](https://arxiv.org/abs/2608.23743), Proposition 2.5,
  Theorem 3.7 and its ribbon-structure qualifications (2026 preprint).
- **[RT]** E. Rowell and I. Tuba, *Finite linear quotients of B3 of low dimension*,
  [arXiv:0806.0168](https://arxiv.org/abs/0806.0168), Theorem 2.1.
- **[NR]** D. Naidu and E. Rowell, *A finiteness property for braided fusion
  categories*, [arXiv:0903.4157](https://arxiv.org/abs/0903.4157), introduction,
  Conjecture 2.3, Proposition 2.6 and Section 5.
- **[Nayak]** C. Nayak, S. H. Simon, A. Stern, M. Freedman and S. Das Sarma,
  *Non-Abelian Anyons and Topological Quantum Computation*,
  [arXiv:0707.1889](https://arxiv.org/abs/0707.1889), especially Section IV.B.
- **[EG]** D. Evans and T. Gannon, *Near-group fusion categories and their
  doubles*, [arXiv:1208.1500](https://arxiv.org/abs/1208.1500).
- **[Izumi]** M. Izumi, *A Cuntz algebra approach to the classification of
  near-group categories*, [arXiv:1512.04288](https://arxiv.org/abs/1512.04288),
  Section 10, Theorem 10.19 and the cited relative-center construction.
- **[ScNG]** A. Schopieray, *Categorification of integral group rings extended
  by one dimension*, [arXiv:2208.07319](https://arxiv.org/abs/2208.07319),
  Theorem 1.1 and Lemma 2.6.
- **[GSY]** T. Gannon, A. Schopieray and H. Yadav, *On Haagerup–Izumi fusion
  categories*, [arXiv:2609.25185](https://arxiv.org/abs/2609.25185), Theorem A,
  Remark 3.8, Remark 6.4 and Theorem 7.2 (2026 preprint).
- **[HLPR]** H. He, Z. Liu, F. Lu, S. Palcoux and Y. Ren, *Triangular prism
  equations for near-group categories: algebraic solutions and a unitary
  conjecture*, [arXiv:2610.11652](https://arxiv.org/abs/2610.11652). Its
  construction is at level one, not the second level in A910.
- **[Vercleyen]** G. Vercleyen, *Tables of practical invariants for distinguishing
  multiplicity-free fusion categories up to rank 7*,
  [arXiv:2507.00652](https://arxiv.org/abs/2507.00652), Section 3 caveats.
- **[Nik]** D. Nikshych, *Non group-theoretical semisimple Hopf algebras from
  group actions on fusion categories*,
  [arXiv:0712.0585](https://arxiv.org/abs/0712.0585).
- **[Dav]** A. Davydov, *Modular invariants for group-theoretical modular data. I*,
  [arXiv:0908.1044](https://arxiv.org/abs/0908.1044), Theorem 3.5.1.
- **[LiR]** E. Li and Y. Ruan, *Generalized property F for weakly
  group-theoretical modular fusion categories*,
  [arXiv:2610.05177](https://arxiv.org/abs/2610.05177), introduction and
  Theorem 5.2. Retrieved as current related work; no claim here depends on
  upgrading it to a result for every weakly integral category.

## Reproduction and non-claims

Run the commands in [README.txt](README.txt) in `instrMCPdev`. Exact checks use
Python integers, rational polynomial reduction, SymPy algebraic expressions,
and integer fusion tensors; they do not use floating-point tolerances.
[verification.json](results/verification.json) records the interpreter and
input integrity. All 30 supplied input files remain unchanged.

No new categorification, modular extension, F-symbol solution, Property F
theorem, Frobenius theorem, rank-finiteness theorem, or new exotic category is
claimed. No numerical solver failure is used as a nonexistence proof. No bare
ring or modular-data solution is promoted to a category. No unresolved card
is called a survivor of the full gauntlet, and no formal proof assistant was run.
