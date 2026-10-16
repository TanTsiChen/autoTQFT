# Thread A, round 4: 19 cards

**One provisional SURVIVES verdict, A419; no certified-new flagship.**
Novelty, exceptional-category coverage, and a smallest genuinely open
categorification case remain unresolved. No new category or rank-finiteness
theorem is claimed.

All categories are over C and unitary unless otherwise specified. Put
r(C)=#Irr(C), d_X=FPdim(X), D(C)=sum_X d_X², and M(C)=max N_XY^Z.
B(C) counts isomorphism classes of Lagrangian algebras in a modular C,
with bulk labels fixed, not modulo braided autoequivalences.
“Smallest case” means the first drawn case, not a minimality theorem.
The previous 64 cards were read and excluded.

Arithmetic is exact. Existence of the standard categorical examples is cited;
their associators are not reconstructed. The ring canon remains N-only.

## A401 — Square divisibility without braiding — REFUTED

**GUESS.** Every integral fusion category satisfies d_X² | D.
This would strengthen Frobenius/Kaplansky divisibility.

**Smallest CASE / exact test.** Rep(S3), dimensions (1,1,2):
D=6 and 4 does not divide 6.

**Verdict.** REFUTED by an ordinary group representation category.
Data: [arithmetic_cards.json](results/arithmetic_cards.json).

## A402 — Common divisor forces invertibles — TRIVIAL

**GUESS.** For an integral category with noninvertible simples, let
s=gcd{d_X:d_X>1} and g=#Inv(C). Then s divides g.

**Smallest CASE / exact test.** Rep(S3): s=g=2; Rep(A4): s=g=3.

**Verdict.** TRIVIAL at ring level. Reduce the regular-element identity
X(sum_Y d_Y Y)=d_X(sum_Y d_Y Y) modulo s for a noninvertible X.
It gives sum_(u invertible) Xu=0 modulo s. Each nonzero coefficient equals
the size of the right stabilizer of X. Thus s divides this stabilizer and g.
This does not require the Frobenius conjecture or an associator.
Data: [arithmetic_cards.json](results/arithmetic_cards.json).

## A403 — Integral largest-simple gap — TRIVIAL

**GUESS.** If d>1 is the largest simple dimension, D>=d²+d.

**Smallest CASE / exact test.** Rep(S3): 6=2²+2.
Rep(AGL(1,q)) has d=q−1, D=q(q−1), also equality for every q>2.

**Verdict.** TRIVIAL ring consequence of N_ab^c<=d_c [LPW, ENO].
If n=D−d²<d, the largest simple X is unique and self-dual. For Y≠X,
the dimension of the part of YX outside X is at most sum_(Z≠X)d_Z²=n.
Hence the nonnegative integer d_Y−N_YX^X vanishes.
So YX=d_Y X and X²=sum_(Y≠X)d_Y Y+mX, giving
n=d(d−m), a positive multiple of d: contradiction.

## A404 — Collective modular square divisibility — KNOWN

**GUESS.** For an integral modular category, lcm_X(d_X²) divides D.

**Smallest CASE / exact test.** D(S3) has spectrum 1²,2⁴,3²
(superscripts count simples), D=36, and lcm(1,4,9)=36.

**Verdict.** KNOWN. Modular formal codegrees D/d_X² are algebraic integers,
and here rational integers [EGNO]. Taking their lcm adds no new obstruction.
All D(S_n), n<=6, pass in
[symmetric_double_dimensions.json](results/symmetric_double_dimensions.json).

## A405 — Cubic modular dimension bound — REFUTED

**GUESS.** Every integral modular category satisfies D<=r³.

**Smallest CASE / exact test.** D(S7): r=170,
D=(7!)²=25,401,600 > 4,913,000=r³.
This is the first failure within the tested symmetric-group sequence.

**Verdict.** REFUTED. Exact ranks follow from
sum_n r(D(S_n))t^n=product_(j>=1)(1−t^j)^(-sigma_1(j)).
In fact no fixed polynomial r^a works: log r=O(n^(2/3)),
whereas log D=Theta(n log n). See the elementary generating-function bound
in FLAGSHIP.tex and [symmetric_families.json](results/symmetric_families.json).

## A406 — Quadratic rank cost of a center — REFUTED

**GUESS.** r(Z(F))<=r(F)² for every fusion category F.

**Smallest CASE / exact test.** F=Rep(S20):
r(F)=p(20)=627; r(Z(F))=408,201 > 393,129=627².
All n<20 pass within this sequence.

**Verdict.** REFUTED, using Z(Rep(G)) equivalent to D(G) and the same
integer rank recurrence as A405. This is a center/Morita-size question,
not a condensation-rank redraw.
Data: [symmetric_families.json](results/symmetric_families.json).

## A407 — A multiplicity-free category has a multiplicity-free center — REFUTED

**GUESS.** M(F)=1 implies M(Z(F))=1.

**Smallest CASE / exact test.** Rep(S4) has M=1, checked from its complete
integer character table. In D(S4), X=(3-cycle class, trivial character)
satisfies N_XX^X=2.

**Verdict.** REFUTED. Factorizations of a fixed 3-cycle into two 3-cycles
form two centralizer orbits, of sizes 3 and 1. Their invariant vectors give
the coefficient 2, without numerical character diagonalization.
Data: [s4_center_multiplicity.json](results/s4_center_multiplicity.json).

## A408 — Near-group quotient divides group order — REFUTED

**GUESS.** In an irrational near-group category G+m with m=k|G|,
k divides |G|.

**Smallest CASE / exact test.** The realized C3+6 category has
k=2, |G|=3, d=3+2sqrt(3), D=24+12sqrt(3); 2 does not divide 3.

**Verdict.** REFUTED by the known unitary category [EG, Izumi; supplied
exemplar]. This is an arithmetic level guess, not the old multiplicity budget.
Data: [small_categories.json](results/small_categories.json).

## A409 — Negative conjugate of a quadratic dimension — REFUTED

**GUESS.** If d is quadratic irrational and d² is irrational, its other
conjugate is at least −1.

**Smallest CASE / exact test.** SU(2)_8, label 4:
d=1+sqrt(5), d²=6+2sqrt(5), conjugate 1−sqrt(5)<−1.

**Verdict.** REFUTED by a realized quantum-group category.
The d² condition excludes the easier square-root examples but does not
save this arithmetic obstruction.
Data: [small_categories.json](results/small_categories.json).

## A410 — Twice-dimension conductor cap — REFUTED

**GUESS.** For weakly integral modular C, the normalized twist order E
satisfies E<=2D.

**Smallest CASE / exact test.** Ising has twists
(1,−1,exp(pi i/8)), so E=16>8=2D.

**Verdict.** REFUTED. This is an absolute conductor/dimension bound, not
the previously drawn conductor divisibility under condensation.
Data: [small_categories.json](results/small_categories.json).

## A411 — Minimal-extension rank rigidity — REFUTED

**GUESS.** A slightly degenerate category determines the rank of all its
minimal modular extensions.

**Smallest CASE / exact test.** The same sVec has an Ising extension of
rank 3 and a toric-code extension of rank 4, both of dimension 4.

**Verdict.** REFUTED. The fermion centralizer is sVec in both examples.
Extension dimension is fixed; extension rank is not.

## A412 — Rank ceiling for an existing minimal extension — KNOWN

**GUESS.** If M minimally extends B, then r(M)<=2r(B).

**Smallest CASE / exact test.** sVec inside toric code: 4=2·2.

**Verdict.** KNOWN/direct modular linear algebra [16W].
Let r(B)=2n and f0 count odd simples fixed by tensoring with the fermion.
Verlinde diagonalizes its permutation matrix, giving
f0=r(B)−r(M outside B), hence r(M)=4n−f0<=4n.
This assumes existence of M.
Data: [minimal_extension_ranks.json](results/minimal_extension_ranks.json).

## A413 — Ising switch gives a 7/4 ceiling — KNOWN

**GUESS.** If B has any minimal modular extension, it has one of rank
at most 7r(B)/4.

**Smallest CASE / exact test.** The even part of SU(2)_6 has rank 4.
Its standard extension has one odd free pair and one odd fixed simple;
it and its Ising switch have rank 7.

**Verdict.** KNOWN as an elementary corollary of the standard Ising
stack-and-condense construction [16W], not claimed as a printed inequality.
If the odd sector has p free fermion pairs and f0 fixed simples, p+f0=n.
The two ranks are 3n+p and 3n+f0, whose minimum is <=7n/2.
This does not prove extension existence. Integer checks cover n=1,...,30.

## A414 — Boundary count is submultiplicative — REFUTED

**GUESS.** B(C tensor D)<=B(C)B(D).

**Smallest CASE / exact test.** B(TC)=2 but B(TC²)=6>4.

**Verdict.** REFUTED by mixed-factor Lagrangian subgroups.
This bounds a product operation, not the old boundary/rank ratio.
Data: [pointed_boundaries.json](results/pointed_boundaries.json).

## A415 — Subgroups alone bound group-double boundaries — REFUTED

**GUESS.** B(D(G)) is at most the number of conjugacy classes of subgroups.

**Smallest CASE / exact test.** C2² has five subgroups but six boundaries.
Its full subgroup contributes two H²(C2²,U(1)) classes; proper subgroups
contribute four more.

**Verdict.** REFUTED. Multiplication/cohomology choices matter even for
abelian groups. Data: [pointed_boundaries.json](results/pointed_boundaries.json).

## A416 — Twisting cannot increase boundary count — KNOWN

**GUESS.** B(D^omega(G))<=B(D(G)).

**Smallest CASE / exact test.** C2: toric code has two boundaries; its
nontrivial twist, double semion, has one.

**Verdict.** KNOWN/direct consequence of the module-category classification
[Ostrik]. For each H, allowed multiplication cochains form either an empty
set or an H²(H,U(1))-torsor. The normalizer acts affinely, with the same
linear part as in the untwisted case. Each affine fixed set is empty or
a translate of the linear fixed set, so Burnside's lemma bounds its orbit
count by the untwisted count. Counting admissible subgroups alone would
miss this normalizer issue.

## A417 — A universal polynomial boundary budget — REFUTED

**GUESS.** There exists a constant a such that B(C)<=D(C)^a universally.

**Smallest CASE / exact test.** For a=2, nine toric-code layers give
B=326,409,519,150 > 68,719,476,736=D².

**Verdict.** REFUTED for every fixed a by the exact family
D(TC^n)=4^n and B(TC^n)=product_(j=0)^(n−1)(1+2^j).
Thus log_2 B=n(n−1)/2+O(1), but log_2 D^a=2an.
The quadratic witness is illustrative; the all-a refutation is the
symbolic asymptotic. This strengthens the old linear failure to a
no-polynomial effective-counting obstruction.

## A418 — Frobenius and Schur tests force an exponential budget — REFUTED

**GUESS.** A commutative integral fusion ring of Frobenius type, with
integer formal codegrees dividing D and nonnegative Schur sums
sum_X chi1(X)chi2(X)chi3(X)/d_X, satisfies D<=c^(r−1),
where c=(5+sqrt(5))/2.

**Smallest CASE / exact test.** The rank-7 ring in [LPW]'s nonsimple table
has dimensions (1,3,3,6,7,8,84), D=7224, but
c^6=1125+500sqrt(5)<2244. It is K=Rep(PSL(2,7)) plus X, with
YX=d_Y X and X²=sum_(Y in K)d_Y Y+82X.

**Verdict.** REFUTED at ring level. Independently reconstructed:
associativity, dimension equations, all 343 Schur triples, formal codegrees
(7224,172,8,3,4,7,7), and integral quotients D/d_X, D/f_chi.
This is NOT a categorical counterexample to A419. Current categorifiability
was not settled by the local literature check.
Data: [schur_frobenius_ring.json](results/schur_frobenius_ring.json).

## A419 — Fibonacci exponential rank–dimension bound — SURVIVES

**GUESS.** Every unitary fusion category satisfies

    FPdim(C) <= ((5+sqrt(5))/2)^(rank(C)−1).

**Smallest CASE / exact test.** Rank 1 is equality. Fibonacci is equality
at rank 2 and forces this base in a bound c^(r−1). The realized C3+6
category gives the close rank-4 test
24+12sqrt(3) < 25+10sqrt(5).

**Verdict.** SURVIVES the stated gauntlet, provisionally. No matching
formula was found in six locally inspected primary sources, but this is
not an adequate certification of novelty in the rank-finiteness literature.
No qualified new flagship is claimed.

**Categorical distinction.** The rank-2 ring X²=1+2X has
D=4+2sqrt(2)>c and is not categorifiable. A418 is an integral
Frobenius/Schur-positive ring counterexample. Neither is category evidence.

**Consequence.** The bound makes dimensions and fusion coefficients
effective at fixed rank. Finitely many tensors, followed by Ocneanu rigidity,
would give rank finiteness for unitary fusion categories. It strengthens
the known modular finiteness result and gives finite near-group level bounds.

**Smallest open case.** Not isolated. Rank 4 is the first rank not
discharged here using the rank-2/3 classifications; no particular rank-4
ring is certified open. For C6+k·6 the first numerical violation is k=8,
but its current categorifiability is not certified here. The exemplar's
smallest unresolved (6,4) does not violate this bound.

**Likely kill.** A low-rank exceptional Morita partner or a large-level
near-group realization; a finite group with unusually few conjugacy classes
could kill the Rep(G) specialization. The exceptional zoo was not exhausted.

### A419 evidence and mandatory gauntlet

| Family / operation | Evidence or all-parameter argument | Outcome |
| --- | --- | --- |
| Every group order 1–60 | Exact class-equation bound for 261 order/divisor pairs; no SmallGroups enumeration claimed | PASS |
| Explicit groups | 128 presentations, including isomorphic duplicates; full multiplication and associativity checks | PASS |
| D(S_n), n<=6 | Ranks 1,4,8,21,39,92; exact centralizer degree spectra | PASS |
| A5, SL(2,3), PSL(2,7) doubles | Ranks 22,42,32; dimensions 3600,576,28224 | PASS |
| Dihedral / dicyclic | Through order 60 explicitly; closed formulas and induction for all parameters | PASS |
| AGL(1,q) | q=3,4,5,7,8,11,13 explicit; all prime powers via r(D)=q(q−1)+2 | PASS |
| Twisted doubles | All omega through order 60 via lower bounds; 210 cyclic twists; explicit type-III C2³, rank 22, spectrum 1⁸,2¹⁴ | PASS |
| Electric Fun(G/H) walls | 1,481 explicit; all orders<=60; S_n/S_(n−1) and AGL point stabilizers parametrically | PASS |
| Magnetic C[N] walls | 455 explicit normals; all untwisted orders<=60 by certificate | PASS |
| Sequential electric/magnetic | Four named nonabelian chains and one compatible twisted chain | PASS |
| Prior S6/S5 kill | Wall r=74, D=86400; multiplicity 40 independently replayed | PASS |
| Products, all powers | D multiplies, r multiplies; r+s−2<=rs−1 | PASS |
| Fiber products, all powers | Five quotient families (orders 2,3,6); exact sector polynomials plus finite-prefix/tail proof | PASS |
| Prior A13 fiber family | Old genus inequality fails again at k=25; new bound passes for all k | PASS |
| Quantum supplement | All SU(2)_k via rational bounds; TY and known near-group family arguments | PASS |
| Ring controls | 115 input rings pass; two added rings fail | RING ONLY |
| Arbitrary twisted magnetic algebras | Only compatible cocycle descent and the stated twisted chain tested | NO GENERAL CLAIM |
| Exceptional Morita zoo / novelty | Not exhausted | OPEN |

See [coverage.json](results/coverage.json) and [FLAGSHIP.tex](FLAGSHIP.tex)
for exact coverage, proofs, evidence grades and qualification limits.

## References and novelty limits

- **[LPW]** Liu–Palcoux–Wu, *Fusion Bialgebras and Fourier Analysis:
  Analytic Obstructions to Unitary Categorification*, Adv. Math. 390 (2021),
  [1910.12059](https://arxiv.org/abs/1910.12059). Local primary TeX inspected:
  coefficient bounds, classification discussion, dimension-7224 table.
- **[ENO]** Etingof–Nikshych–Ostrik, *On a necessary condition for unitary
  categorification of fusion rings*, [2102.13239](https://arxiv.org/abs/2102.13239).
  Local primary TeX inspected, including positivity and Isaacs/Frobenius
  properties. It records the extended-Haagerup Isaacs counterexample.
- **[EG]** Evans–Gannon, *Near-group fusion categories and their doubles*,
  [1208.1500](https://arxiv.org/abs/1208.1500); **[Izumi]**
  [1512.04288](https://arxiv.org/abs/1512.04288). Local searches and relevant passages.
- Grossman–Izumi, [1906.07397](https://arxiv.org/abs/1906.07397);
  Gannon–Schopieray–Yadav, [2609.25185](https://arxiv.org/abs/2609.25185).
  Local source searches, not a full audit of every realization.
- **[EGNO]** *Tensor Categories*, AMS. Standard results cited; not reread.
- **[Ostrik]** *Module categories, weak Hopf algebras and modular invariants*,
  [math/0111139](https://arxiv.org/abs/math/0111139); *Fusion categories of rank 2*;
  *Pivotal fusion categories of rank 3*. Standard results cited, not retrieved.
- **[16W]** Bruillard et al., *Fermionic modular categories and the 16-fold way*,
  [1606.09270](https://arxiv.org/abs/1606.09270). Construction cited, rank proof
  supplied here; original text not retrieved.
- Bruillard–Ng–Rowell–Wang, *Rank-finiteness for modular categories*,
  [1310.7050](https://arxiv.org/abs/1310.7050). Context citation, not a proof of A419.

External retrieval failed through DNS and browser authentication. Local
sources, hashes, search terms and limits are recorded in
[literature.json](results/literature.json). Originality is unestablished.
