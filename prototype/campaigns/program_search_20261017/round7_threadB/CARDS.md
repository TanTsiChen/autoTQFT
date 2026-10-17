# Round 7, thread B: 3-manifolds and mapping class groups

**Qualification decision: no flagship. Seventeen cards, all REFUTED.**
Every counterexample is a realized unitary category or untwisted finite-group
theory. The search for a flagship remains unresolved. No new conjecture,
category, or theorem is claimed. `FLAGSHIP.tex` records the failed candidates
and their qualification decision; it does not promote them to survivors.

Conventions are in `README.md`: D=sqrt(dim C), Z(S^3)=1/D,
Z(S^2 x S^1)=1, Z(T^3)=rank(C), W=D Z. In untwisted DW,
W(M)=|Hom(pi_1 M,G)|. All manifolds are connected, closed, oriented unless
specified. “Smallest case” means the first drawn case, not a minimality claim.

Previous cards were screened by their full guess formulations; A419, A619,
A13, C15, old lens-phase boundary diagnostics, and finite-torus-image
implications are excluded from this search.

For a mapping class f of a closed surface, M_f is its mapping torus. The
canonical anomaly-free double theory has Z(M_f)=Tr(rho(f)). For the torus,
A=[[a,b],[c,d]] acts on commuting holonomies by
(x,y) -> (x^a y^c, x^b y^d). The n-fold cover in the S1 direction is M_(f^n).
“Integral” means every simple FP dimension is an integer; “weakly integral”
means the global FP dimension is an integer. They are not interchangeable.

## B701 — Homology generators replace Heegaard genus — REFUTED

**GUESS.** For a rational homology sphere M, let a(M) be the minimum number
of generators of the finite abelian group H1(M;Z), with a=0 for the trivial
group. Then |W_C(M)| <= D^a(M) for every unitary modular C.

**Smallest case / equality.** D(C2) on L(2,1) has W=2=D, a=1. All abelian
DW theories obey the bound because a homomorphism out of H1 is determined by
a generator images. The known Heegaard bound is background, not this card.

**Cheap exact test.** For the Poincare sphere, a=0. Its binary icosahedral
presentation x²=y³=z⁵=xyz has 121 homomorphisms to A5. Enumerating x,y in A5
and setting z=y^(-1)x independently checks the count. Thus W=121>1;
Z=121/60. The 120 nontrivial maps are the quotient to A5 followed by an
automorphism of A5.

**Verdict.** REFUTED. Abelianization loses the nonabelian flat connections.
Evidence: `group_witnesses.json`, B701. Background: [DW, FQ].

## B702 — The absolute lens invariant forgets q — REFUTED

**GUESS.** For a fixed p>0 and gcd(p,q)=1, |Z_C(L(p,q))| is independent of q.

**Smallest case.** Untwisted DW obeys this for every finite G, since pi1 is
C_p. This is an attempted extension of that group-theoretical fact, not a
card for the known lens Gauss-sum formula.

**Cheap exact test.** In Fibonacci let phi=(1+sqrt(5))/2,
S=[[1,phi],[phi,-1]]/sqrt(phi+2), T=diag(1,exp(4 pi i/5)). Surgery chains [5]
and [3,2] have rational coefficients 5 and 5/2. Exact calculation gives
|(ST^5S)_00|²=1 and |(ST³ST²S)_00|²=0. Framing anomaly phases disappear
in these squared norms. Equivalently TV_Fib(L(5,1))=1 and
TV_Fib(L(5,2))=0.

**Verdict.** REFUTED by a realized rank-two category, or its anomaly-free
center. Evidence: `algebraic_witnesses.json`, B702. Background: [H, TV].

## B703 — All lens spaces determine torus-bundle partition functions — REFUTED

**GUESS.** Two unitary theories agreeing on every oriented lens space also
agree on every torus bundle.

**Smallest case / test.** Take untwisted G=C4 x C4 and H=Q8 x C2. Both
have order 16 and element-order histogram {1:1, 2:3, 4:12}. Consequently
their Z(L(p,q)) agree for every p,q: raw counts are 1 for odd p, 4 for
p=2 mod 4, and 16 for p=0 mod 4. However Z_G(T³)=256 and Z_H(T³)=88.
The second value is rank D(Q8) times rank D(C2), namely 22*4.

**Verdict.** REFUTED. These are equal full untwisted lens invariants, not
merely equal coprime Gauss phases. This is distinct from old boundary-existence
cards B08/B09. Evidence: `group_witnesses.json`, B703. Background: [DW].

## B704 — Hyperbolic homology-circle bundles are invisible — REFUTED

**GUESS.** If A in SL(2,Z) is hyperbolic and det(A-I)=+/-1, then every
integral unitary modular theory has |Z(M_A)|=1=Z(S² x S¹).

**Smallest case.** Abelian DW theories satisfy the assertion: A-I is invertible
on G², so only zero fiber holonomies contribute. Let A=[[2,1],[1,1]];
its trace is 3 and det(A-I)=-1, hence H1(M_A)=Z.

**Cheap exact test.** In Dih(10)=C5:C2, enumerate commuting x,y and t with
t(x,y)t^(-1)=A(x,y). There are 30 homomorphisms, hence Z=3, not 1.
The reflections act by -1 on C5, and A has a one-dimensional -1 eigenspace
modulo 5. As a second test, C11:C5 gives 275 homomorphisms and Z=5.

**Verdict.** REFUTED. Ordinary H1 does not see these nonabelian monodromy
sectors. Evidence: `group_witnesses.json`, B704. Background: [DW, FF].

## B705 — Fiber covers monotonically increase the partition function — REFUTED

**GUESS.** In a unitary Turaev-Viro theory,
|Z(M_(f^(mn)))| >= |Z(M_(f^n))| for positive integers m,n.

**Smallest case.** This holds for every untwisted DW theory on every closed
surface: the representation permutes flat-connection classes, and
Fix(f^n) is contained in Fix(f^(mn)). This proof includes every finite group,
direct product, and fiber product, without an order cutoff.

**Cheap exact test.** The double-semion theory Z(Vec_C2^omega), omega
nontrivial, has torus twists (1,1,i,-i). For f a Dehn twist,
Z(M_f)=2 and Z(M_(f²))=0. The latter is a connected two-fold fiber cover.

**Verdict.** REFUTED by a twisted double. Twisted DW is not an unweighted
permutation trace. Evidence: `algebraic_witnesses.json`, B705_B707. [DW, FQ].

## B706 — Cover free energy is subextensive — REFUTED

**GUESS.** For every n>=1, |Z(M_(f^n))| <= |Z(M_f)|^n.

**Smallest case.** For f=id in untwisted DW, the rank is a positive integer
and the inequality holds. This is a proposed cover law, not a fixed-genus
Verlinde ratio.

**Cheap exact test.** Let A=[[0,-1],[1,-1]], so A³=I. For G=C2, A cycles
the three nonzero vectors in F2². Thus Z(M_A)=1 and Z(M_(A³))=4>1³.
For G=C2^k, the same connected three-fold cover has values 1 and 4^k.

**Verdict.** REFUTED, with exponential amplification at fixed cover degree.
Evidence: `group_witnesses.json`, B706_B717; `products_fibers.json`. [FF].

## B707 — Primitive mapping-torus sectors have nonnegative counts — REFUTED

**GUESS.** For every weakly integral unitary center and mapping class f,

    b_n(f) = (1/n) sum_(d|n) mu(n/d) Z(M_(f^d))

is a nonnegative integer. Here mu is the arithmetic Möbius function.

**Smallest case.** For every untwisted DW theory, b_n is exactly the number
of length-n cycles in the permutation of flat-connection classes. This
all-group argument is a strong but specifically untwisted positive test.

**Cheap exact test.** Double semion and the torus Dehn twist from B705 give
b_2=(0-2)/2=-1. The first four traces are 2,0,2,4; the failure is exact and
does not arise from a nonintegral trace or numerical cancellation.

**Verdict.** REFUTED. Finite images may be monomial with nontrivial phases;
they need not be permutation representations. This is a primitive-sector
integrality/positivity claim, not the cover inequality in B705. [FQ, FF].

## B708 — The positive-dimension embedding dominates Galois conjugates — REFUTED

**GUESS.** In an integral unitary modular category, for any closed M and any
cyclotomic automorphism sigma fixing the simple dimensions and D,
|sigma(W(M))| <= |W(M)|.

**Smallest case.** Untwisted DW values are rational integers after multiplying
by D, so equality holds for every group and manifold.

**Cheap exact test.** Use G=C11:C5, with action multiplier 3 modulo 11,
and inflate a primitive H³(C5,U(1)) class. For L(5,1), the numbers of roots
g^5=1 in quotient sectors a=0,...,4 are (1,11,11,11,11). Choose the cocycle
orientation for which the phase is zeta5^(a²). Then

    W = 1 + 11 sum_(a=1)^4 zeta5^(a²) = 11 sqrt(5) - 10,
    sigma(W) = -11 sqrt(5) - 10,   sigma(zeta5)=zeta5².

The squared-modulus difference is 440 sqrt(5)>0. D=55 and all simple
dimensions are integers, so they are fixed by sigma. All cocycle phases
are unitary; this does not rely on a nonunitary Galois category.
Explicitly, on representatives 0,...,4 use
omega(a,b,c)=zeta5^(a floor((b+c)/5)). The script checks all 625 cocycle
equations and the lens evaluation product, whose exponents are (0,1,4,4,1).

**Verdict.** REFUTED by an integral twisted double. This is not the old
regular-indicator-integrality card. Evidence: `algebraic_witnesses.json`, B708.
Background: [DW, FQ, H].

## B709 — A nonzero Seifert invariant has the sphere floor — REFUTED

**GUESS.** For a weakly integral unitary fusion category F and a closed
Seifert manifold M, either TV_F(M)=0 or

    |TV_F(M)| >= TV_F(S³) = 1/FPdim(F).

**Smallest case / equality.** In every untwisted DW theory, a nonzero raw
hom-count is an integer at least one; the sphere attains the floor. This
includes all finite groups and every untwisted subgroup/quotient laboratory.

**Cheap exact test.** Take F=SU(2)_2 (an Ising fusion category), FPdim(F)=4.
Already RP³ gives TV=(2-sqrt(2))/4<1/4. A stronger Seifert test uses
surgery on the four-component star with central framing 0 and
three leaf framings 8,6,6. This is a Seifert rational homology sphere,
|H1(M)|=132. With Ising twists (1,exp(3 pi i/8),-1), the star formula gives,
up to an irrelevant anomaly phase,

    RT_F(M) = (1-exp(pi i/4))²/2,
    TV_F(M) = |RT_F(M)|² = (3-2 sqrt(2))/2,
    0 < (3-2 sqrt(2))/2 < 1/4.

The direct 3x3 matrix evaluation independently agrees with the simplified
expression. The TV value is the small positive root of 4x²-12x+1.
For k independent copies, W=(6-4 sqrt(2))^k tends to zero, whereas the
putative normalized floor is 1.

There is also a **fixed-theory** obstruction. For a star with central framing
0, one leaf 8, and r-1 leaves 6, the same exact matrix formula gives
TV=(2-sqrt(2))^(r-1)/4>0. This tends to zero as r grows, while the category
stays SU(2)_2. These are Seifert rational homology spheres with
|H1|=2(4r-1)6^(r-2), r>=2; for r>=3 their base orbifolds are hyperbolic.
Thus no positive category-dependent floor exists even on this prime Seifert
family. The calculation is a routine consequence of the surgery formula,
not a proposed new theorem or a statement about fixed Heegaard genus.

**Verdict.** REFUTED by an established weakly integral category. The center
has global dimension 16 and D=4; it is not an integral category. Evidence:
`algebraic_witnesses.json`, B709. Background: [H, TV].

## B710 — The higher-genus kernel is homological congruence — REFUTED

**GUESS.** Let N be the order of the twists of a weakly integral UMTC.
For every g, the projective representation rho_g factors through the action
on H1(Sigma_g;Z/N), hence through Sp(2g,Z/N).

**Smallest case.** Abelian untwisted DW does factor through homology. The
known genus-one congruence theorem is background; this card extends its
homological interpretation to higher genus.

**Cheap exact test.** In D(S3), N=6. A separating genus-two Dehn twist is
in the integral Torelli group. On flat tuples (a,b,c,d), [a,b][c,d]=1,
it conjugates a,b by [a,b], leaving c,d unchanged. There are 486 flat tuples,
116 simultaneous-conjugacy orbits, and the resulting permutation has 89
fixed points and nine 3-cycles. Its mapping torus therefore has Z=89,
while Z(Sigma_2 x S¹)=116. Direct counting also gives 534=6*89 mapping-torus
homomorphisms.

**Verdict.** REFUTED. The action is not scalar and thus not in the projective
kernel. Evidence: `mapping_class.json`, B710, including an explicit tuple.
Background: [FF].

## B711 — A prime modular category has irreducible genus-two action — REFUTED

**GUESS.** If a unitary modular category has no nontrivial Deligne tensor
factorization, its unpunctured genus-two representation is irreducible.

**Smallest case.** A rank-three pointed category is prime, since its
underlying group C3 has no proper nontrivial subgroup.

**Cheap exact test.** Use q(a)=exp(2 pi i a²/3). The genus-two space is
C[C3²], of dimension 9. In its Weil representation, parity P|x>=|-x>
commutes with Fourier transforms, quadratic phases, and linear changes of
coordinates. P has one fixed basis vector, so its + and - eigenspaces have
dimensions (9+1)/2=5 and (9-1)/2=4. Both are invariant.

**Verdict.** REFUTED by a prime pointed category. This is the standard Weil
parity obstruction, not a new irreducibility theorem. Evidence:
`physical_witnesses.json`, B711. Background: [Weil].

## B712 — Prime-power dimension forces solvable mapping-class images — REFUTED

**GUESS.** A unitary modular category of prime-power global dimension has
solvable finite projective mapping-class images.

**Smallest case.** D(C2) has global dimension 4. At genus one its image
SL(2,2)=S3 is solvable, so this first case passes.

**Cheap exact test.** At genus two it acts faithfully on the flat-connection
basis F2^4 by Sp(4,2). Exact closure of the 15 symplectic transvections has
720 elements. The induced action on the six odd quadratic forms also has
720 elements, identifying the image with S6. Its derived subgroup A6 is
nonabelian simple, so the image is not solvable. The fixed zero vector
ensures projectivization does not change the image.

**Verdict.** REFUTED within abelian DW. Property F does not imply solvability.
Evidence: `mapping_class.json`, B712. Background: [FF]; the S6 identification
is also verified by the six-form permutation action.

## B713 — Saturating the Heegaard bound is topologically rigid — REFUTED

**GUESS.** For a nontrivial unitary modular category, D>1, equality
|Z(M)|=D^(g(M)-1), where g(M) is the minimal Heegaard genus, implies
M is the connected sum of g(M) copies of S² x S¹.

**Smallest case / equality.** The proposed equality family does attain the
known bound by the TQFT gluing rule. The bound itself is not a card.

**Cheap exact test.** In D(C2), L(2,1)=RP³ has g=1 and Z=2/2=1=D^0.
Its fundamental group C2 is not free, so it is not S² x S¹.

**Verdict.** REFUTED. Saturation says the two handlebody vectors are parallel
in this particular theory; it does not identify the manifold. Evidence:
`group_witnesses.json`, B713. Background: [DW, H].

## B714 — Empty bulk geometry spans the ground-state Hilbert space — REFUTED

**GUESS.** For a fixed closed surface Sigma, vectors prepared by connected
oriented 3-manifolds N with parametrized boundary Sigma and no embedded
labelled ribbon graphs linearly span V_C(Sigma).

**Smallest case.** For a sphere the one-dimensional state space is spanned
by the ball. At a torus, the distinction between uncolored geometry and
states with Wilson-line insertions matters.

**Cheap exact test.** For D(C3), V(T²)=C[C3²] has dimension 9. Every uncolored
DW path integral is invariant under Aut(C3), because postcomposition by a
group automorphism bijects all bulk flat connections with their boundary
values. Inversion has five orbits on C3², so all these vectors lie in a
subspace of dimension at most 5<9, even after allowing every boundary
parametrization and linear combination.

**Verdict.** REFUTED. This does not contradict universal constructions that
allow colored ribbon graphs. Evidence: `physical_witnesses.json`, B714. [DW, FQ].

## B715 — Finite-gauge geometry produces flat entanglement spectra — REFUTED

**GUESS.** Every normalized pure state prepared by an uncolored connected
3-manifold in an untwisted finite-group theory has a flat nonzero Schmidt
spectrum across a bipartition of its boundary components.

**Smallest case.** Abelian theories on pair-of-pants x S¹ have a flat
spectrum, since all simple dimensions are one.

**Cheap exact test.** For any modular category, pair-of-pants x S¹ becomes,
after local S transforms, a GHZ tensor with coefficients 1/S_0i. This follows
from the Verlinde formula. In D(S3), the dimensions are
(1,1,2,2,2,2,3,3), D=6. Across one torus versus two, the squared Schmidt
weights before normalization are (36,36,9,9,9,9,4,4), summing to 116.
The probabilities are 9/29 twice, 9/116 four times, and 1/29 twice.
Their purity is 737/3364, different from the flat value 1/8.

**Verdict.** REFUTED. Finite gauge theory and finite images do not flatten
these geometric state spectra. The standard tensor formula is background;
only its proposed flat-spectrum consequence was the card. Evidence:
`physical_witnesses.json`, B715. Background: [Ent].

## B716 — Condensate dimension bounds manifold-amplitude amplification — REFUTED

**GUESS.** For a connected étale algebra A in C, a=dim(A), and local child
E=C_A^0, every closed connected M satisfies |W_E(M)| <= a |W_C(M)|.

**Smallest case / equality.** Electric condensation D(G)->D(H) satisfies the
stronger W_child<=W_parent by inclusion of homomorphism sets. For magnetic
Q8->Q8/Z(Q8)=C2² on RP³, W changes from 2 to 4, attaining the proposed
factor a=2.

**Cheap exact test.** Take G=Q8 x Q8 and N the diagonal central C2.
The algebra C[N] has dimension 2 and local child D(G/N). There are four
elements x²=1 in G and twenty in G/N. On the same prime manifold RP³,
W_child=20>2*4=8. Both quotient multiplication and root counts are constructed
explicitly in the script.

**All-k obstruction.** For G=Q8^k and the diagonal central C2, elements
whose square lies in N have either all coordinates squaring to 1 or all
squaring to -1. Hence

    W_parent(RP³)=2^k,
    W_child(RP³)=(2^k+6^k)/2,
    W_child/W_parent=(1+3^k)/2 -> infinity,   a=2 fixed.

Thus **no finite function of a alone** can bound amplification, even on this
fixed prime manifold. Separately, at fixed G=Q8 the connected sum of m copies
of RP³ gives ratio 2^m, already violating the card at m=2.

**Verdict.** REFUTED by magnetic condensation, with symbolic high-power
amplification. No phase cancellation is needed. This is a manifold-amplitude
law, not the old genus-ratio or wall-multiplicity law. Evidence:
`group_witnesses.json`, B716; `products_fibers.json`. Background: [DW, Cond].

## B717 — Twist order bounds every mapping-class element order — REFUTED

**GUESS.** If N is the twist order of an integral UMTC, then every element
in every projective mapping-class image has order dividing N.

**Smallest case.** A Dehn twist itself obeys the asserted divisibility.

**Cheap exact test.** In D(C2), N=2. On the four torus flat connections,
A=[[0,-1],[1,-1]] has one fixed point and one 3-cycle, so rho(A) has
projective order 3, not a divisor of 2. Its third power gives the trace
jump 1 to 4 in B706. In particular even a cover degree coprime to N can
change the invariant.

**Verdict.** REFUTED at genus one. A congruence quotient is not a group of
exponent N. This is not the previously refuted finite-torus-image-to-braids
implication. Evidence: `group_witnesses.json`, B706_B717. Background: [FF].

## Gauntlet: exact scope and explicit omissions

There is **no SURVIVES verdict**, so no claim of full gauntlet clearance.
The following is the actual refutation corpus. Presentations can duplicate
isomorphism types; “167” does not mean 167 distinct groups.

| Family / operation | Completed exact or analytic work | Limitation |
|---|---|---|
| Groups of order <=60 | 159 named records, including all abelian types; element orders, lens hom-counts p=1..60, double ranks | Not all nonabelian groups of these orders; no SmallGroups exhaustion |
| Required named groups | S_n through n=6, A4,A5, SL(2,3), PSL(2,7), dihedral orders 6..60, dicyclic orders 8..60 | Selected mapping tori, not every presentation for every group |
| Affine and extraspecial | AGL(1,q), q=2,3,4,5,7,8,9,11,13; Heisenberg/extraspecial orders 8,27,32,125,243 | No unbounded enumerative claim |
| Larger/extreme groups | S6 (order 720), PSL(2,7), selected affine/extraspecial groups | No sporadic or full Lie-type table audit; all cards already fail |
| Rep(G) | TV_Rep(G)=TV_Vec_G by Morita invariance | Rep(G) is not assigned an RT theory as though modular |
| Twisted doubles | Double semion and inflated primitive C5 cocycle on C11:C5 | No arbitrary-cocycle exhaustive computation |
| Electric condensation | All-G proof: Hom(pi1 M,H) injects into Hom(pi1 M,G) | Does not extend the inequality to magnetic quotients |
| Magnetic / sequential condensation | Explicit Q8 and Q8² quotients; diagonal central quotient at every k; electric then magnetic reduces to subgroup then quotient where defined | General sequential processes not cleared for a survivor |
| Walls (Vec_G)^H | Inner-action crossed product G semidirect H is G x H; TV wall is DW(G x H), hence Z_G Z_H; applies also to doubly transitive H | Structural center formula, not reconstructed wall fusion coefficients |
| Direct products | W and Z multiply; B706 failure 4^k; B709 normalized failure (6-4sqrt(2))^k | Exact formulas for all k, not extrapolation |
| Fiber products | G_k=S3 x_C2 ... x_C2 S3, exact parity-sector counts for three torus bundles; all-k formulas below | One explicit family, not all fiber products |
| Quantum groups and exotics | Exact Fibonacci and SU(2)_2 witnesses | Haagerup, extended Haagerup, Asaeda-Haagerup and other near-groups not tested; no surviving card needs their clearance |

For the common-parity fiber product, |G_k|=2*3^k. If n_s is the number of
homomorphisms into S3 with parity pattern s on the three generators, then

    Z_(G_k)(M) = sum_s n_s^k / (2*3^k).

For A of order three, the two nonzero sectors are 9 and 3; for A³=I the
sectors are 27 once and 3 seven times; for a Dehn twist they are 9 once
and 3 three times. Thus respectively

    Z(M_A)=(3^k+1)/2,
    Z(T³)=(9^k+7)/2,
    Z(M_T)=(3^k+3)/2.

The trace ratio Z(T³)/Z(M_A) grows like 3^k. This family is **not** claimed
to refute B706 for every k: its ratio to Z(M_A)^3 tends to 0, and it passes
that cubic inequality for k>=2 (equality at k=1). C2^k supplies B706's
actual all-k counterexamples. This distinction is why sector sums were kept
outside the kth power. The magnetic diagonal-quotient family is a separate
construction and gives the fixed-cost obstruction in B716.

## Literature and novelty limits

The check is targeted and not exhaustive. `results/literature/checks.json`
records bibliographic searches and retrieved source abstracts. Source formulas
are standard; all candidate statements have exact counterexamples, so there
is no positive novelty claim. Failed/irrelevant retrievals, including an
arXiv API rate limit, a Google redirect-only page, a DuckDuckGo challenge, and
an initially mistyped unrelated arXiv identifier, are not counted as searches
of paper content. Five primary PDFs were retrieved: Hansen, Fjelstad–Fuchs,
Turaev–Virelizier, Funar, and Salton–Swingle–Walter. Inspected passages include
Hansen's surgery formula, Fjelstad–Fuchs Theorem 3.8 and Appendix A.4.1 (already
giving the dimension 116), Funar Theorem 1.1, the TV/center theorem, and the
pants tensor. Eight batched Crossref queries returned HTTP 429, and the DW
DOI page was a client challenge. Precise bibliographic entries and retrieval scope are in
`FLAGSHIP.tex` and the literature data.

- [DW] Dijkgraaf–Witten, *Topological gauge theories and group cohomology*,
  Commun. Math. Phys. 129 (1990), 393–429, DOI 10.1007/BF02096988.
- [FQ] Freed–Quinn, *Chern–Simons theory with finite gauge group* (1993).
- [H] Hansen, *Reshetikhin–Turaev invariants of Seifert 3-manifolds and a
  rational surgery formula*, AGT 1 (2001), 627–686, DOI 10.2140/agt.2001.1.627.
- [TV] Turaev–Virelizier, *On two approaches to 3-dimensional TQFTs*,
  arXiv:1006.3501; Balsam, *Turaev–Viro invariants as an extended TQFT II*,
  arXiv:1010.1222. Used for the center/TV identification.
- [FF] Fjelstad–Fuchs, *Mapping class group representations from Drinfeld
  doubles of finite groups*, arXiv:1506.03263.
- [Weil] The finite Weil representation's central parity decomposition;
  the displayed generator calculation is the elementary obstruction used here.
- [Ent] Salton–Swingle–Walter, *Entanglement from topology in Chern–Simons
  theory*, arXiv:1611.01516; the specific pants tensor is derived above.
- [Cond] The untwisted normal-subgroup condensation D(G)->D(G/N), and
  electric D(G)->D(H), as in the supplied round-4 B ledger's D10 background.
  The new guesses here concern amplitudes, not these known constructions.

These failures settle none of property F, rank-finiteness, the quantum-volume
conjectures, or universal manifold distinguishability. Bare fusion rings are
not a source of manifold invariants. No admissible modular-data countermodel
is needed or claimed, because all cards already fail at category level.
