# Thread B, round 10 — envelope ledger

Completed continuation audit: no candidate is qualified. The reserved FPdim–rank
envelope, multiplicity budget, and B905 are excluded. Previous cards were
screened before drawing. Exact corpus exploration precedes conjecture
selection; candidate-specific validity tests follow the novelty audit.

Throughout, Δ = FPdim(C) = D², r = |Irr(C)|, g = |Inv(C)|,
b = max FPdim(X), and N = FSexp(C). For modular categories N is the
order of the unit-normalized twists. Conductor conventions are recorded in
README.txt. Unknown data are not treated as zero or inferred from rings.

The first proposals below were frozen before candidate-specific tests. The
training block is the low-level WZW and elementary pointed corpus. Formulas
are conjectural; an attractive empirical extremum is not evidence of novelty.
The significance gate may reject a proposal even if it passes the numbers.

## B1001 — Rank at bounded largest simple dimension

**GUESS.** Every nonpointed unitary modular category satisfies
`r <= (3-sqrt(5))*g*b^2`. Pointed factors preserve the ratio; Fibonacci is
the proposed equality factor. This is not an FPdim–rank envelope.

**WHY IT MATTERS.** Rank-finiteness: this would give effective finiteness of
unitary modular categories with bounded b and g, by the established modular
rank-finiteness theorem. Whether this is a sufficiently significant *open*
finiteness problem, rather than a new parameterization, is part of the audit.

**Smallest CASE / extremal family.** Fibonacci times a pointed modular category.

## B1002 — Invertible composition length costs Galois orbits

**GUESS.** `o(C) >= 1+Omega(g)`, where o counts orbits of the canonical
Galois permutation of simple labels and Omega counts prime factors with
multiplicity. Scope: unitary modular categories.

**WHY IT MATTERS.** Classification by few Galois orbits: this would bound the
composition length of invertible symmetry at fixed orbit count. The audit
must check whether the proposed classification input is already a theorem.

**Smallest CASE / extremal family.** Pointed cyclic prime-power categories.

## B1003 — Fusion-subcategory envelope at fixed orbit count

**GUESS.** An integral modular category has `s(C) <= 2^(o(C)-1)`, where s
counts all fusion subcategories, including Vec and C.

**WHY IT MATTERS.** The modular-category zoo: this would make the number of
possible fusion-subcategory choices effective in classification at fixed
Galois complexity. A mere union-of-orbits argument will disqualify it.

**Smallest CASE / extremal family.** A pointed modular category of prime order.

## B1004 — Binary envelope for gapped-boundary counts

**GUESS.** If a unitary modular category has global dimension `Delta=4^n`,
then its number B of isomorphism classes of Lagrangian algebras obeys
`B <= product_{j=0}^{n-1}(1+2^j)` (n>=1). Bulk labels are fixed.

**WHY IT MATTERS.** Quantitative classification of Morita partners in the
fusion-category zoo: this would identify the largest possible boundary
count at every binary dimension. This is a quasipolynomial envelope, not
the earlier disproved polynomial boundary budget; a connection to a
recognized open problem beyond counting remains to be demonstrated.

**Smallest CASE / extremal family.** `Z(Vec_(C2^n))`.

## B1005 — Least boundary dimension versus bulk dimension

**GUESS.** For a unitary modular category C with a Lagrangian algebra, put
`mu(C)=min_A max_{m simple in C_A} FPdim(m)`. Then `mu(C)^2 <= b(C)`.

**WHY IT MATTERS.** Reconstruction of the exotic zoo from its centers: this
would guarantee a Morita representative with bounded simple dimensions.
It does not by itself solve rank-finiteness for fusion categories; that
missing implication is a significance risk, not an asserted consequence.

**Smallest CASE / extremal family.** The center of Fibonacci, with its
diagonal boundary. Pointed Morita representatives make group doubles easy.

## B1006 — Exponent from local dimensions and invertible exponent

**GUESS.** For weakly integral unitary modular C,
`N <= 4*e(Inv(C))*b^2`, where e is the exponent of the finite abelian
group of invertibles (e=1 for the trivial group).

**WHY IT MATTERS.** The Frobenius–Schur exponent-bound problem: this would
replace global dimension by local dimension and invertible torsion in an
effective spin-order bound. It would not prove Property F; the audit must
establish significance beyond known exponent bounds and group theory.

**Smallest CASE / extremal family.** Ising and odd metaplectic categories
with maximal twist order; these give the coefficient 4.

## B1007 — Dimension-spectrum length bounds Galois complexity

**GUESS.** For an integral unitary modular category, `o <= t+g-1`, where
t is the number of distinct simple dimensions.

**WHY IT MATTERS.** Arithmetic classification of the modular zoo: together
with `r<=phi(N)*o`, it would bound the rank at fixed N, t, and g. This is
a precise finiteness consequence, whose importance still needs assessment.

**Smallest CASE.** Pointed cyclic categories of prime order; the seed does
not establish a nonpointed equality family.

## B1008 — Cost of the smallest existing Tannakian subcategory

**GUESS.** If a nonpointed integral unitary modular C contains a nontrivial
Tannakian subcategory, the least such dimension is at most `b^2`.

**WHY IT MATTERS.** The ENO weak-group-theoreticity program uses Tannakian
reduction; this would bound the cost of an available reduction. It does
not assert existence and therefore does not imply ENO. This distinction
also keeps it separate from the previously drawn endpoint-existence cards.

**Smallest CASE.** `D(S3)`, with its dimension-two electric subcategory.

## B1009 — Boundary count versus fusion-subcategory count

**GUESS.** For a unitary modular category, `B(C) <= s(C)`.

**WHY IT MATTERS.** The exotic-category zoo and quantum-subgroup
classification: this would bound boundary choices by the computable fusion
lattice, despite multiple algebra structures on the same object. A failure
in an established exotic would expose that proposed reduction's limitation.

**Smallest CASE.** Toric code; extended Haagerup is the intended stress case.

## B1010 — Largest dimension contracts on a condensation wall

**GUESS.** For connected etale A in a unitary braided category C,
`b(C_A) <= b(C)`; this also bounds the local child.

**WHY IT MATTERS.** Classification under condensation: a uniform bound on
local sector dimensions would persist throughout the search for children.
The likely dominant-functor corollary must be attacked before testing.

**Smallest CASE / extremal family.** Pointed condensations, b=1.

## B1011 — Odd prime-power exponent versus dimension norm

**GUESS.** If the twist order of a unitary modular category is an odd
prime power, `N <= Norm_{Q(Delta)/Q}(Delta)`.

**WHY IT MATTERS.** The Frobenius–Schur exponent-bound problem and
classification at small dimension norm: this is an optimal candidate with
a nonintegral equality case. Literature can settle novelty outright.

**Smallest CASE / extremal family.** Fibonacci (N=norm(Delta)=5), and cyclic
pointed prime-power categories.

## B1012 — Central-charge order versus dimension-field degree

**GUESS.** For a unitary modular category, `ord(xi_1) <= 16*f`, where
`f=[Q(d_i : i simple):Q]` and `xi_1=exp(2*pi*i*c/8)`.

**WHY IT MATTERS.** Arithmetic constraints on the modular-category zoo:
this would restrict the thermal anomaly using only the quantum-dimension
field. No implication to VOA existence or Property F is assumed.

**Smallest CASE.** Ising and Fibonacci. The constant is a seed fit, without
a certified sharp equality family; failure of that gate will disqualify it.

All twelve have individual Scholar/arXiv queries saved in
`results/literature/card_queries.json`; completed responses, failures, hashes,
and retrieval times are appended to `results/literature/search_log.jsonl`.
The original novelty gate is `results/pretest_audit.json` (2026-10-17
08:03:34 UTC). Its tests were saved but this ledger was not updated before
the interruption. The continuation refreshed network searches and source
listings in `results/continuation_novelty_gate.json` before new exact tests.
The original frozen guesses above are retained, including the failed ones.

## Gate decisions and evidence

| Card | Novelty | Significance gate | Validity / decision |
|---|---|---|---|
| B1001 | RELATED | Effective bounded-(b,g) finiteness, but no unresolved named problem reduced | Survives completed tests; unqualified |
| B1002 | KNOWN | Classification consequence already in the source theorem | Drop |
| B1003 | COROLLARY | The proposed classification input is already available | Drop |
| B1004 | RELATED | No strong implication beyond the boundary-counting problem itself | Drop before candidate-specific testing |
| B1005 | RELATED | Morita reconstruction implication provisional | Refuted: 9 > 3 |
| B1006 | RELATED | New local bound would be useful; no reduction of Kashina, ENO or Property F established | Survives completed tests; unqualified |
| B1007 | RELATED | Provisional arithmetic classification consequence | Refuted: 8 > 4 |
| B1008 | RELATED | Assumed Tannakian existence loses the proposed ENO implication | Drop before candidate-specific testing |
| B1009 | RELATED | Provisional reduction of boundary classification to a fusion lattice | Refuted: 4 > 2 |
| B1010 | COROLLARY | Condensation monotonicity already follows from the tensor functor | Drop |
| B1011 | KNOWN | Sharp exponent theorem already proved | Drop |
| B1012 | RELATED | No sharp equality family or strong open-problem consequence | Refuted: 40 > 32 |

“Survives completed tests” is a finite/specified-family evidence grade, not a
general validity claim. No card receives NO-PRIOR-FOUND. Negative search results
do not establish novelty. The final numerical coverage is recorded in
`results/coverage_manifest.json`, `results/envelope_tests.json`,
`results/product_gauntlet.json`, and `results/condensation_gauntlet.json`.

### B1001 audit

**Novelty: RELATED.** [BNRW] proves modular rank-finiteness, not the proposed
sharp local-dimension inequality. The original individual Scholar/arXiv searches,
the `B1001_fulltext` and `bmax_*` searches, and the continuation searches for
`"modular categories" "rank" "maximal dimension"` found related classification
work but no source establishing this exact coefficient. This is a limited search.

**Corollary attack.** The tautology `Delta <= r*b^2` gives the wrong direction
for a rank upper bound. Rank-finiteness alone supplies no bound in terms of b
and g. The pointed tensor factor must be retained: arbitrary pointed categories
have b=1 and unbounded rank. No general corollary was established.

**Validity.** Exact tests use `a=3*g*b^2-r`: the claim is equivalent to
`a>0` and `a^2-5*g^2*b^4>=0`. Cyclotomic identities and certified real intervals
handle WZW and exotic-center records. Fibonacci has b=(1+sqrt(5))/2 and r=2,
so equality is exact; the existing G2_1, F4_1, A1_3 and A2_2 records also attain
the same normalized ratio. Full tests and witnesses are in `envelope_tests.json`.
The group, condensation and fiber coverage below supplies further tests.

**Significance decision.** If true, r is effectively bounded at fixed b,g,
and [BNRW] then gives finiteness up to equivalence. This is a concrete consequence,
but modular rank-finiteness is already a theorem. No reduction of the outstanding
fusion rank-finiteness problem, ENO, or another named open problem was established.
A counterexample has not been shown to require an exotic category. Retain as an
unqualified numerical lead, not a flagship. The open scope is general non-group
modular categories; no smallest unclassified rank is certified.

### B1002 audit

**Novelty: KNOWN.** [PSYZ, Theorem 4.1.9] states exactly
`o(C) >= 1+sum_p v_p(dim(C_pt))` whenever `dim(C_pt)=rank(C_pt)`. Unitarity
satisfies that hypothesis. Cyclic prime-power pointed equality cases are already
covered. The network search led to the full text, whose theorem was inspected.
Drop before validity testing; a known theorem is not a new survivor.

### B1003 audit

**Novelty: COROLLARY.** By [PSYZ, Theorem 4.1.6], a fusion subcategory D of a
modular category is stable under its canonical Galois action exactly when its
centralizer is integral. In an integral category every such centralizer is integral.
The unit label is fixed because its Verlinde eigencharacter is the integer-valued
dimension character. Thus every fusion subcategory is a union of Galois orbits
containing the singleton unit orbit. There are at most `2^(o-1)` such subsets;
some need not be fusion closed. This proves the card. Drop before testing.

### B1004 audit

**Novelty: RELATED; significance rejected.** Searches for Lagrangian algebra
counts and boundary bounds reached the module-category/Lagrangian-algebra
correspondence [DMNO] and finite-group boundary descriptions. For the proposed
equality family, module categories over Vec_(F2^n) are indexed by subspaces H
and classes in H^2(H,U(1)); ambient conjugation is trivial. Hence
`B=sum_k [n choose k]_2*2^(k*(k-1)/2)=product_j(1+2^j)` by the q-binomial
identity. This explains the seed family, not a universal extremum. It differs
from the already refuted polynomial boundary budget A417, but a new counting
function alone does not establish a consequence for a recognized open problem.
No candidate-specific validity gauntlet was run after this gate failed.

### B1005 audit

**Novelty: RELATED; validity REFUTED by a classification consequence.** The
earlier JSON called this COROLLARY; that label was incorrect for a false proposal.
The counterexample is `Z(TY(F3^2,chi,tau=1/3))`, with
`chi(x,y)=exp(2*pi*i*(x.y)/3)`. The form x1^2+x2^2 is anisotropic over F3;
[GNN, Theorem 4.6] therefore makes this TY category non-group-theoretical.
Its dimensions are `1^9,3`, and [GNN, Section 4] gives center dimensions
`1^18,2^36,3^18`: rank 72, Delta 324, bulk b=3.

Every Lagrangian boundary is a Morita partner of this integral dimension-18
category. Integrality is Morita invariant [ENO, Theorem 8.35], as is being
group-theoretical. [JL, Theorem 1.1], with p=2,q=3, forces every such non-group-
theoretical integral partner to be an anisotropic TY category. Each has largest
dimension 3. Thus mu=3 and `mu^2=9>3=b(C)`. The finite anisotropy and dimension
identities are checked by `verify_saved.py`; existence and the exhaustion of
Morita partners are cited theorems, not inferred from spectra alone.

### B1006 audit

**Novelty: RELATED.** [NS] gives general and group-theoretical exponent bounds
using global dimension; [CPS] gives sharp prime-power bounds using its norm.
[GS] controls number fields and central charges. None of the inspected results
supplies the proposed `4*e*b^2` bound. Searches include the twelve-card query
file, `B1006_local`, `B1006_divisibility`, `B1006_conjecture`, broader arXiv
exponent searches, and the continuation query
`"Frobenius-Schur exponent" "invertible" bound`. The search result
arXiv:2608.14972 is withdrawn and is **not used as mathematical evidence**.

**Corollary attack.** Neither `N <= Delta^k` nor a norm bound implies the card:
there is no justified replacement of Delta by e*b^2. Pointed categories have
N dividing 2e, so their specialization is routine. For doubles the statement
becomes `exp(G) <= 4*exp(Z(G) x G_ab)*b(D(G))^2`; no proof for all G was found.
It is not Kashina's divisibility conjecture, and it does not imply Property F.

**Validity.** Ising has N=16,e=2,b^2=2 and attains equality. The tested odd
metaplectic equality cases also attain coefficient 4. The exact weak-integral
tests use the gap `4*e*b^2-N`, not a floating comparison. All-product tests
use lcm for N and e; multiplying the constants would be invalid. See the
all-product certificate and the independent fiber-family derivations below.

**Significance decision.** A local spin-order bound is a useful constraint,
but no concrete reduction of a named unresolved conjecture, and no guarantee
that a counterexample would be an exotic, was established. This remains an
unqualified lead. The most plausible further attack is a nonabelian twisted
double or a shared-quotient construction that increases twist order without
enough growth in b or e. Untested arbitrary cocycles and condensation algebras
prevent a universal validity claim.

### B1007 audit

**Novelty: RELATED.** [PSYZ] studies Galois orbits and subcategories; [NNW]
classifies group-double fusion subcategories. No theorem giving this particular
dimension-spectrum inequality was identified in the saved searches.

**Validity: REFUTED.** The standard D(S3) S-matrix is rational, so every
canonical Verlinde eigencharacter is Galois fixed: o=8. Its dimensions are
`1,1,2,3,3,2,2,2`, giving t=3,g=2 and `8>3+2-1=4`.
`small_counterexamples.json` stores `6*S`; `verify_saved.py` checks symmetry,
`(6*S)^2=36*I`, and the dimension count exactly. This is a genuine group double,
not a proposed modular datum.

### B1008 audit

**Novelty: RELATED; significance rejected.** [ENO-WGT] explains the role of
Tannakian reduction in weak group-theoreticity. The card assumes a nontrivial
Tannakian subcategory already exists, and only bounds the least available
dimension. It neither proves existence nor closes the ENO induction. The
saved searches did not establish the asserted bound as known, but neither
did they establish a strong open-problem implication. This is distinct from
the earlier endpoint-existence proposals, yet insufficiently significant.
No candidate-specific tests were run after the gate failed.

### B1009 audit

**Novelty: RELATED; validity REFUTED.** [EH, Theorem 1.1] classifies four
extended-Haagerup Morita partners with a unique Morita equivalence between
each ordered pair. The module-category/Lagrangian-algebra correspondence
[DMNO] gives four Lagrangian algebras in the fixed center. The center dimension
spectrum is the published [GM, equation (9)] spectrum, not a hypothetical ring.

Its 22 simples have seven distinct dimensions, with multiplicities
`1,1,1,7,4,4,4`, all in Q(zeta_13). Every fusion subcategory contains the
unit, and its dimension divides the global dimension as an algebraic integer
[ENO, Proposition 8.15]. Enumerating the `2*2*8*5*5*5=4000` possible dimension
multisets leaves only the unit and the full spectrum. This integrality test
is exact because Z[zeta_13] is the full ring of integers. It is a necessary
condition, so excluding every proper spectrum proves s=2 without assuming
fusion closure of any surviving candidate. Therefore `B=4>s=2`.
`exotic_center.json` stores the certificate; the continuation independently
rechecked every candidate in `verify_saved.py`.

### B1010 audit

**Novelty: COROLLARY.** [DMNO, Sections 3.3–3.4] constructs the dominant tensor
functor `F:C -> C_A`, `X |-> X tensor A`. Tensor functors preserve the positive
dimension character [ENO, Lemma 8.3 and Theorem 8.6]. Every simple module m
is a summand of F(X) for some simple X. Hence
`FPdim_CA(m) <= FPdim_CA(F(X)) = FPdim_C(X) <= b(C)`.
The local modules form a fusion subcategory, so their maximum also obeys
the bound. This applies to the wall category, including the C15 setting.
No multiplicity bound follows from it. Drop as a corollary before testing;
later wall checks verify corpus consistency, not novelty of this theorem.

### B1011 audit

**Novelty: KNOWN.** This is exactly the odd-prime case of the main theorem
of [CPS], *On Frobenius–Schur exponent bounds*, arXiv:2404.06643. That theorem
also proves the factor-four bound for p=2 and discusses optimality and equality.
The full text and refreshed arXiv listing were retrieved. Drop before testing.

### B1012 audit

**Novelty: RELATED.** [GS, Corollary 2.2] bounds central-charge order using the
exponent of the dimension-field Galois group, through a specific arithmetic
function. It does not imply this linear bound in the field degree.

**Validity: REFUTED.** The original certificate uses SU(2)_11:
`c=33/13`, `ord(xi)=104`, and `Q(d_i)=Q(2*cos(pi/13))` has degree 6, giving
`104>96`. The continuation identifies the smaller SU(2)_3 example already
in the saved corpus: `c=9/5`, `ord(xi)=40`, and field Q(sqrt(5)) has degree
2, giving `40>32`. All dimensions are Chebyshev polynomials in the fundamental
dimension, which itself occurs, so these are the actual field degrees.
Equivalently, Fibonacci times a suitable semion has central-charge order
`lcm(20,8)=40` while the dimension field stays Q(sqrt(5)). Product behavior
already invalidates the proposed envelope. The script checks both WZW cases.

## Specialization audit

Rep(G) with its symmetric braiding is outside every modular card except for
the trivial group. Ordinary TY categories are likewise not automatically
modular; their genuine centers are the appropriate modular test objects.
Their ordinary-character Galois action is never substituted for a modular
canonical action. These scope restrictions are part of the audit.

| Card | Rep(G) | D(G) | Pointed modular | TY / TY centers |
|---|---|---|---|---|
| B1001 | Outside scope | Exact class/centralizer-degree inequality; no all-group theorem identified | Excluded, but pointed factors preserve ratio | Centers tested; ordinary TY outside scope |
| B1002 | Outside scope | Already [PSYZ] | Cyclic prime powers attain known theorem | Centers covered by known theorem |
| B1003 | Outside scope | Already the Galois-union corollary | Subgroups are Galois-stable unions | Integral centers covered by corollary |
| B1004 | Outside scope | Elementary binary equality is the q-binomial identity | Metric isotropic-subgroup count | Only centers of the specified binary dimension would enter; not asserted |
| B1005 | Outside scope | mu=1 from Vec_G, so automatic | A Lagrangian boundary is pointed | Anisotropic F3^2 center refutes |
| B1006 | Outside scope | exp(G), e=exp(Z(G) x G_ab); finite exact tests | N divides 2e, known | Cyclic and anisotropic centers tested |
| B1007 | Outside scope | D(S3) refutes | o<=g is automatic | Integral centers eligible; not needed after refutation |
| B1008 | Outside scope | Electric Rep(G) provides existence, but does not itself prove the cost bound | Excluded | Integral TY centers contain electric Rep(C2), cost 2 |
| B1009 | Outside scope | Boundary/module classifications and [NNW] are related, not a counting proof | Isotropic subgroups inject into all subgroups | No general count inferred from dimensions |
| B1010 | Restriction to H proves the analogous bound | Free module/wall functor proves it | Equality b=1 | Applies when the input is braided and A is connected etale |
| B1011 | Outside scope | exp(G)<=|G|, while norm(Delta)=|G|^2 | Odd cyclic prime powers give equality | Standard TY-center exponents are even; odd-power hypothesis fails |
| B1012 | Outside scope | xi=1 is automatic | xi has order dividing 8, f=1 | Centers have xi=1; no new restriction |

## Mining, amplification and coverage

The continuation uses the original 89 WZW records, 2,584 additional family
records and the extended-Haagerup center. It repairs the previously failed
GAP build without rebuilding these files. The corpus is a collection of
realized presentations, not a count of inequivalent categories. Unknown
invariants remain unknown.

| Completed evidence | Exact coverage / outcome |
|---|---|
| Category presentations | 4,836; all dimension identities and recorded twist orders checked |
| SmallGroups | All 1,048 through order 100; 312 through order 60; independent per-order count vector agrees |
| Additional groups | S5–S8, A5–A8, eight PSL(2,q), eight AGL(1,q), six extraspecial groups, M11, M22, explicit A13 fiber at m=2 |
| B1001 | 1,055 nonpointed modular records; all pass |
| B1006 | 3,488 weakly integral modular records; all pass; no missing applicable N or e |
| Pair frontiers | 6,760, all certified against exact source values |
| Product tests | 395 signatures, 78,210 unordered pairs with repetition; all pass; all mixed products certified |
| Fiber families | 723 exact rows, powers through 1,000; symbolic proofs for all powers in the three stated families |
| Condensations | 6,358 electric walls and 4,783 magnetic local children; 313 distinct local children |
| Input integrity | All 32 read-only input hashes unchanged |

Selected exact gauntlet records (b denotes the largest dimension, not b^2):

| Category | r | g | b | N | e |
|---|---:|---:|---:|---:|---:|
| Fibonacci = G2_1 | 2 | 1 | (1+sqrt(5))/2 | 5 | 1 |
| Ising = SU(2)_2 | 3 | 2 | sqrt(2) | 16 | 2 |
| D(S3) | 8 | 2 | 3 | 6 | 2 |
| D(S6) | 92 | 2 | 144 | 60 | 2 |
| D(M11) | 84 | 1 | 1,584 | 1,320 | 1 |
| D(M22) | 132 | 1 | 88,704 | 9,240 | 1 |
| D(A13 fiber, m=2) | 11,512 | 32 | 100 | 20 | 2 |

Fibonacci is outside the weak-integral scope of B1006. The S6/S5 wall has
rank 74, global dimension 86,400 and b=120<=144; its local child is D(S5).

`frontiers.csv` mines eleven allowed pairs, separately for Rep, modular,
double, WZW, pointed and twisted-elementary scopes. No FPdim/rank pair is
mined. `triple_frontiers.json` groups by family, g and **exact integer** b^2
before maximizing rank. `frontier_certificates.json` checks the displayed
pair-frontier winners against source fields; display decimals are not used
as equality certificates. Maximum-at-fixed-x over a finite sample is not
a universal extremum. The Fibonacci and Ising fits are the two useful
surviving seed envelopes; the other proposed consequences fail a gate.

**Products.** For B1001 the ratio q=r/(g*b^2) multiplies; pointed q=1 and
passing nonpointed q<=3-sqrt(5)<1. This certifies all products of passing
factors. For B1006 the test uses `N(product)=lcm(N_i)`, `e(product)=lcm(e_i)`
and `b^2(product)=product(b_i^2)`. The saved all-product certificate checks
the sufficient conditions `e_i | N_i`, `N_i/e_i<=4*b_i^2` and
`oddpart(N_i/e_i)<=b_i^2`. Choose j with maximal 2-adic valuation of N_j.
Prime by prime,
`lcm(N_i)/lcm(e_i) <= (N_j/e_j)*product_(i!=j) oddpart(N_i/e_i)`.
Thus the conditions imply B1006 for every finite mixed product of those
factors, including arbitrary high powers. The machine result states whether
every corpus signature satisfies the conditions; it is not a theorem for
untested categories. Exact pair checks are also saved.

**Fiber products.** The inherited `fiber_gauntlet.json` has three explicit
families, not merely independent stacks. For the exact A13 common-rotation-
parity family, `r=(64^m+7*52^m)/2`, `g=2^(2m+1)`, `b=10^m`, `N=20`, e=2.
Thus `r/(g*b^2)=((4/25)^m+7*(13/100)^m)/4`, decreasing from 107/400,
and `N/(4*e*b^2)=5/(2*100^m)`. These prove both envelopes for every m>=1,
including m=25 and m=1000. The two other families are generalized dihedral
common-complement groups `C_n^m : C2` and scalar Frobenius groups
`F_q^m : C_p`. Exact derivations and their limits are in
`results/fiber_derivations.txt`. The old A13 rank formula is inherited from
the supplied hom-count certificate. The continuation reruns the independent
40-element hom-count, recovering sector counts 1,280 once and 1,040 seven
times, which prove the rank formula for every m. GAP independently constructs
the order-800 m=2 fiber and recovers r=11,512,g=32,b=100,N=20. High powers
are not independently enumerated as gigantic groups.

**Condensations.** The group corpus includes Fun(G/H) full walls
`(Vec_G)^H`, local children D(H), magnetic C[N] local children D(G/N),
and the named S6/S5 C15 wall. Cards B1001 and B1006 are tested on the local
modular children. Full walls receive dimension and largest-dimension checks;
they are not silently treated as modular. The A13 child is a product of
D(Dih(20)), so its local-envelope tests follow from the verified product law.

**Limits.** Nonabelian twisted doubles are not exhausted, arbitrary non-group
condensable algebras are not classified, and most nonabelian Galois-orbit,
boundary, fusion-lattice and multiplicity invariants remain unknown. The
coverage manifest lists them. Supplied bare rings stay outside category counts;
no ring-only separation for either surviving envelope has been certified.
F/R-symbols are not reconstructed. These gaps are not reported as passes.

## Sources and network audit

The search requests and responses are retained in `results/literature/`:
`card_queries.json`, `explore_queries.json`, `explore2_queries.json`,
`paper_queries.json`, `continuation_queries.json`, and `search_log.jsonl`.
Each retrieval records URL, query, UTC time, HTTP outcome and content hash.
The original heuristic labels some empty arXiv API feeds BLOCKED_OR_STUB;
a successful empty feed is an empty result, not evidence of censorship or
an exhaustive novelty search. Scholar snippets are leads, not theorem proofs.
The following downloaded full texts supply the mathematical evidence.

- **[BNRW]** Bruillard–Ng–Rowell–Wang, *Rank-finiteness for modular categories*,
  [arXiv:1310.7050](https://arxiv.org/abs/1310.7050), `rank_finiteness.pdf/.txt`.
- **[PSYZ]** Plavnik–Schopieray–Yu–Zhang, *Modular tensor categories,
  subcategories, and Galois orbits*, [arXiv:2111.05228](https://arxiv.org/abs/2111.05228),
  Theorems 4.1.6, 4.1.9; `galois_orbits.pdf/.txt`.
- **[ENO]** Etingof–Nikshych–Ostrik, *On fusion categories*,
  [math/0203060](https://arxiv.org/abs/math/0203060), Section 8;
  `fusion_categories.pdf/.txt`.
- **[ENO-WGT]** Etingof–Nikshych–Ostrik, *Weakly group-theoretical and solvable
  fusion categories*, [arXiv:0809.3031](https://arxiv.org/abs/0809.3031),
  `ENO_wgt.pdf/.txt`.
- **[GNN]** Gelaki–Naidu–Nikshych, *Centers of graded fusion categories*,
  [arXiv:0905.3117](https://arxiv.org/abs/0905.3117), Section 4 and Theorem 4.6;
  `ty_center.pdf/.txt`.
- **[JL]** Jordan–Larson, *On the classification of certain fusion categories*,
  [arXiv:0812.1603](https://arxiv.org/abs/0812.1603), Theorem 1.1;
  `jordan_larson.pdf/.txt`.
- **[DMNO]** Davydov–Mueger–Nikshych–Ostrik, *The Witt group of non-degenerate
  braided fusion categories*, [arXiv:1009.2117](https://arxiv.org/abs/1009.2117),
  Sections 3–4; `witt_etale.pdf/.txt`.
- **[NNW]** Naidu–Nikshych–Witherspoon, *Fusion subcategories of representation
  categories of twisted quantum doubles of finite groups*,
  [arXiv:0810.0032](https://arxiv.org/abs/0810.0032), `nnw.pdf/.txt`.
- **[NS]** Ng–Schauenburg, *Frobenius–Schur indicators and exponents of spherical
  categories*, [math/0601012](https://arxiv.org/abs/math/0601012), Theorems 9.1–9.2;
  `ng_schauenburg.pdf/.txt`.
- **[CPS]** Czenky–Plavnik–Schopieray, *On Frobenius–Schur exponent bounds*,
  [arXiv:2404.06643](https://arxiv.org/abs/2404.06643), main theorem;
  `exponent_paper.pdf/.txt`.
- **[GS]** Gannon–Schopieray, *Algebraic number fields generated by Frobenius–Perron
  dimensions in fusion rings*, [arXiv:1912.12260](https://arxiv.org/abs/1912.12260),
  Corollary 2.2; `dimension_fields.pdf/.txt`.
- **[EH]** Grossman–Morrison–Penneys–Peters–Snyder, *The Extended Haagerup fusion
  categories*, [arXiv:1810.06076](https://arxiv.org/abs/1810.06076), Theorem 1.1;
  `extended_haagerup.pdf/.txt`.
- **[GM]** Gannon–Morrison, *Modular data for the extended Haagerup subfactor*,
  [arXiv:1606.07165](https://arxiv.org/abs/1606.07165), equation (9);
  `eh_center.pdf/.txt`.

## Qualification decision

B1001 and B1006 are the only unresolved numerical leads. Neither meets the
required significance and novelty standard, even if every completed test
passes. There is no qualified flagship and no FLAGSHIP.tex is warranted.
This is a failed flagship search with reusable exact evidence, not a proof
that the two surviving envelopes are false or that no better law exists.
