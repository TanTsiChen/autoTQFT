# Round 8, thread B: construction routines

**No flagship established.** Seventeen cards: **11 REFUTED, 5 KNOWN,
1 UNRESOLVED, 0 SURVIVES.** The unrestricted B816 question is unqualified.
The exact corpus contains 1,829 cyclic twisted doubles, type-III C2^3,
complete toric-code fractionalization counts for C2^n (n=1,2,3), 165 group
presentations, 1,478 electric-wall records, and 379 magnetic quotients.

The exclusion audit read all previous card statements. In particular this round
does not redraw A419, A619/A619′, the genus-ratio or amplification laws, the
Witt-core/two-layer assertions, conductor bounds, or boundary-count bounds.

Candidates were tested at the level of actual categories and specified
construction data. Ring and numerical checks are explicitly distinguished.

## Verdict ledger

| Card | Guess | First exact result | Verdict |
|---|---|---|---|
| B801 | The H3 torsor counts distinct unmarked extension outputs | C5: 5 marked cocycles, 3 automorphism orbits | REFUTED |
| B802 | A fixed power of symmetry order bounds all vacuum-gauging outputs | C_p^n: at least p^(n^3/6-5n^2/2+4n/3) distinct centers | REFUTED |
| B803 | Changing only the gauging H3 class preserves the simple-dimension spectrum | C2^3: 1^64 becomes 1^8,2^14 | REFUTED |
| B804 | Cyclic gauging H3 changes preserve the fusion group | C3: C3^2 becomes C9 | REFUTED |
| B805 | At least half the fractionalizations of a gaugeable action are unobstructed | Trivial C2^2 action on toric code: 28/64 | REFUTED |
| B806 | Every associative zesting of a braided input admits a braiding | Type-III C2^3 slant has nontrivial alternating commutator | REFUTED |
| B807 | Centering commutes with zesting, up to zesting | Centers of the type-III pair have ranks 64 and 22 | REFUTED |
| B808 | Centering removes the fiber-functor obstruction | Double semion contains an order-two semion with nontrivial associator | REFUTED |
| B809 | The center of a G-extension is a G-gauging of the neutral center | Relative-center construction | KNOWN |
| B810 | G-crossed zesting exhausts extensions with a fixed Picard homomorphism | Delaney et al., 2212.05336, Theorem 3.12 | KNOWN |
| B811 | Zesting and Galois transport connect all minimal extensions of sVec | Eight rank-3 versus eight rank-4 extensions | REFUTED |
| B812 | Every integral braided category has a minimal nondegenerate extension | Rank-5 TY example K: dimension 8, no target of dimension 32 | REFUTED |
| B813 | Finite relative stacking repairs the minimal-extension obstruction over Rep(G) | Johnson-Freyd–Ostrik–Yu, 2601.09060, Corollary 1.4 | KNOWN |
| B814 | Centering can restore unitarity lost by Galois conjugation | Yang–Lee center: global dimension differs from FPdim by -5 sqrt(5) | REFUTED |
| B815 | Once O3 vanishes, cyclic G-crossed gauging has no O4 obstruction | H4(C_n,U(1))=0 | KNOWN |
| B816 | Every integral super-modular category has exactly eight integral minimal extensions | True if any integral extension exists; known on the weakly group-theoretical class | UNRESOLVED; NOT SURVIVES |
| B817 | Pointed metric groups give a complete routine for odd-dimensional modular rank <=23 | Czenky–Gvozdjak–Plavnik, 2305.14542 | KNOWN |

For B816, no new categorical evidence beyond the published weakly
group-theoretical result has been found. The universal question has not been
qualified as a flagship, and its absolute smallest open case is not identified.

## Conventions

Work over C, with canonical pseudounitary structures for integral categories.
Integral means every simple FP dimension is an integer. Super-modular means
Müger center sVec, with transparent fermion f. A minimal extension B -> M
has FPdim(M)=2 FPdim(B) when B is super-modular. Extension equivalences
respect the specified embedding unless explicitly called unmarked.

Categorical identifications and nonexistence results from the literature are
cited inputs, distinguished from the arithmetic certificates. The 115 input
rings are N-only. No F/R structure is inferred from a ring or a spectrum.

## B801 — The H3 torsor counts unmarked outputs — REFUTED

**GUESS.** Vacuum G-gauging has exactly |H³(G,U(1))| unmarked braided outputs.
**Smallest CASE.** C2 and C3 pass; the first odd-prime cyclic collapse is C5.
**Cheap exact test.** Aut(C5) acts on u in H³=C5 by u -> r²u. Its orbits
are {0}, {1,4}, {2,3}. Exact double twist histograms distinguish these three
orbits, so there are **3 outputs, not 5**. Nonzero u gives fusion group C25;
zero gives C5². All odd primes have three such orbits.
**Verdict.** REFUTED: the cohomological torsor retains markings that the
output count forgets. This is distinct from forgetting the cocycle altogether.
**Evidence / source.** `cyclic_doubles.json`; ENO Theorem 1.3 and the
classification of pointed categories and cyclic quadratic forms.

## B802 — Polynomial budget for vacuum-gauging outputs — REFUTED

**GUESS.** There is an absolute c with N(G)<=|G|^c, where N counts
braided-inequivalent Z(Vec_G^omega).
**Smallest CASE.** N(Cp)=3 for odd primes passes small polynomial guesses.
**Cheap exact test / all-n proof.** For A=(Cp)^n, p odd,
|H³(A,U(1))|=p^(n+binom(n,2)+binom(n,3)). A single center accounts for at
most p^(2n²+binom(n,2)) labeled cohomology classes. Indeed there are at most
p^(n²) subgroups, at most p^binom(n,2) admissible cochain classes per subgroup,
and at most p^(n²) identifications of a pointed Morita partner's group with A.
Module categories classify Morita partners, and equivalent centers imply
Morita equivalence. Hence

    N((Cp)^n) >= p^(n³/6 - 5n²/2 + 4n/3).

At n=17: **p^833 cocycles / p^714 per center >= p^119 > |G|^4=p^68**.
For arbitrary c, log N/log |G| >= n²/6-5n/2+4/3 -> infinity.
**Verdict.** REFUTED even after automorphism and Morita identifications.
This is a standard-cohomology counting consequence, not a claimed new theorem.
Mixed cocycles on direct powers, not only independent stacking, cause the growth.
**Evidence / source.** `output_count_bounds.json`; Ostrik §2; ENO Theorem
1.1; elementary-abelian group cohomology. Small-n negative lower exponents
are vacuous bounds. This counts bulk outputs, not the previously drawn boundaries.

## B803 — H3 twisting preserves gauged dimension spectra — REFUTED

**GUESS.** Fix the neutral category and fractionalization; changing H³
preserves the dimension multiset after equivariantization.
**Smallest CASE.** Both vacuum C2 gaugings are pointed.
**Cheap exact test.** For C2³ and omega(a,b,c)=(-1)^(a1 b2 c3), the slant
alpha_g(x,y)=omega(g,x,y)omega(x,y,g)/omega(x,g,y) has alternating radical
of size 8 at g=0, and 2 at all seven nonzero g. The twisted double has
**1^8,2^14**, rank 22, dimension 64; the untwisted one has **1^64**.
**Verdict.** REFUTED. H³ does not change dimensions before gauging but can
change the projective centralizer representations used after gauging.
On k powers the rank ratio is (22/64)^k -> 0.
**Evidence / source.** `type_iii.json`: 4,096 pentagons, 4,096 slant cocycle
checks, all radicals; standard twisted-double simple-object classification.

## B804 — Cyclic H3 twisting preserves the fusion group — REFUTED

**GUESS.** Vacuum gauging by C_n always has the same fusion group for every
H³ choice, even if spins change.
**Smallest CASE.** C2 passes: both outputs have group C2².
**Cheap exact test.** The cyclic twisted double has presentation
K=[[0,n],[n,-2u]], with Smith factors gcd(n,2u), n²/gcd(n,2u).
At n=3, u=0 gives **C3²**, u=1 gives **C9**. All 1,829 pairs
2<=n<=60, 0<=u<n were reduced exactly.
**Verdict.** REFUTED, although these output dimension spectra are identical.
This differs from B803's loss of pointedness.
**Evidence / source.** `cyclic_doubles.json`; cyclic DW/abelian Chern–Simons
presentation. Smith reduction is not a general modular-data classification.

## B805 — A one-half floor for unobstructed fractionalizations — REFUTED

**GUESS.** A gaugeable anyon action has at least half its H² choices
unobstructed in H⁴.
**Smallest CASE.** The trivial C2 action on the toric code has four choices,
all unobstructed.
**Cheap exact test.** For G=C2², H*(G,F2)=F2[a,b]. A fractionalization is
a pair (e,m) of degree-two polynomials, giving 8²=64 choices. The toric-code
obstruction is (-1)^(e cup m). Its vanishing is equivalent to Sq¹(em)=0,
because the integral positive-degree cohomology has exponent two and reduction
of the integral Bockstein is Sq¹. The two equations are

    e20*m11+e11*m20 = e11*m02+e02*m11 = 0 (mod 2).

Exactly **28/64** pass; for C2³ the count is **274/4096**. Independently,
e=a²,m=ab evaluates to -1 on the integral bar cycle [a|a|a] x [b], whose
boundary is checked to be zero. Thus this obstruction is not a coboundary.
**Verdict.** REFUTED. The allowed set is not necessarily a subgroup: the
e-only and m-only witnesses pass, their sum fails. Independently specified
k-block choices have allowed fraction (7/16)^k -> 0. This is not a count
of the entire H² of a larger product symmetry.
**Evidence / source.** `fractionalization_obstructions.json`; ENO and BBCW.
Toric-code F=1, R((e,m),(e',m'))=(-1)^(e m') yields the obstruction formula.

## B806 — Associative zesting always lifts to braiding — REFUTED

**GUESS.** Every associative zesting of a braided input admits a braiding
extending the neutral braiding.
**Smallest CASE.** Nontrivial scalar C2 zesting admits a semion braiding.
**Cheap exact test.** Zest symmetric Vec_(C2³) by B803's cocycle. For
g=(1,0,0), x=(0,1,0), y=(0,0,1), alpha_g(x,y)=-1 but alpha_g(y,x)=1.
A half-braiding on the invertible g would require a one-dimensional
alpha_g-projective representation, impossible for this commutator.
**Verdict.** REFUTED by an existing unitary fusion category with no braiding.
This is a hexagon obstruction, not an uncategorified fusion ring.
**Evidence / source.** `type_iii.json`; twisted centers; Delaney et al.
2005.05544 distinguish associative and braided zesting obstructions.

## B807 — Centering commutes with zesting — REFUTED

**GUESS.** If F' is an associative zesting of F, then Z(F') is obtainable
by braided zesting of Z(F), possibly followed by Galois transport.
**Smallest CASE.** The C2 pair has matching rank-four centers.
**Cheap exact test.** The type-III pair has eight simples before centering,
but its centers have ranks **64 and 22**. Both proposed output routines
preserve the underlying number of simples.
**Verdict.** REFUTED. On all independent powers the rank ratio is
(11/32)^k -> 0. This is a commutation-of-routines claim, not a center rank bound.
**Evidence / source.** `type_iii.json`, `arbitrary_power_checks.json`;
definition of zesting. The relative-center gauging theorem B809 still holds.

## B808 — Centering removes the fiber-functor obstruction — REFUTED

**GUESS.** Every unitary center Z(F) has a fiber functor to Vec, hence an
ordinary semisimple Hopf model as a tensor category.
**Smallest CASE.** Untwisted D(G) does.
**Cheap exact test.** Double semion Z(Vec_C2^omega) contains an order-two
semion s with associator omega(s,s,s)=-1. Every normalized 2-cochain j on
C2 obeys (delta j)(s,s,s)=1. A fiber functor restricted to this subcategory
would require delta j=omega, a contradiction.
**Verdict.** REFUTED at dimension 4. A quasi-Hopf model is available; the
guess required an ordinary Hopf model. It is an obstruction to the center
routine repairing a fusion category, not a fusion-ring classification claim.
**Evidence / source.** `category_checks.json`; pointed fiber-functor
criterion and the standard semion associator.

## B809 — A graded center is a gauging of the neutral center — KNOWN

**GUESS.** For a faithful G-extension F of D, the relative center Z_D(F)
is braided G-crossed with neutral part Z(D), and Z(F)=Z_D(F)^G.
**Smallest CASE.** D=Vec gives all twisted doubles.
**Cheap exact test.** Vec_S3 is a C2-extension of Vec_C3. The neutral
center has rank 9 and dimension 9; the relative center has nine invertibles
and one dimension-three simple, dimension 18; equivariantization gives
D(S3), rank 8, dimension 36. Exact conjugacy calculations verify the ranks.
**Verdict.** KNOWN: Gelaki–Naidu–Nikshych, Theorem 3.5. This complete
routine applies to all finite groups and pullback gradings, not only our corpus.
**Evidence.** `group_corpus.json`; retrieved primary text 0905.3117.

## B810 — Zesting exhausts a fixed Picard extension problem — KNOWN

**GUESS.** Two existing braided G-crossed extensions of B are related by
G-crossed braided zesting iff their homomorphisms G -> Pic(B) agree.
**Smallest CASE.** For B=Vec this is scalar H³ twisting of Vec_G.
**Cheap exact test.** The zero and type-III C2³ cocycles both satisfy all
4,096 pentagons, with their ratio exactly the scalar zesting cochain.
**Verdict.** KNOWN: Delaney et al., 2212.05336, Theorem 3.12, also
2410.09025, Theorem 4.1. **Existing** does not mean every H² choice clears
O4, nor that the action on labels specifies the extension problem.
**Evidence.** `type_iii.json`; both primary texts retrieved and read.

## B811 — Zesting and Galois connect the sixteen extensions — REFUTED

**GUESS.** Starting from any minimal extension of a super-modular B,
braided zesting and Galois conjugation reach all its minimal extensions.
**Smallest CASE / cheap exact test.** B=sVec: eight Ising extensions have
rank 3 and eight pointed ones have rank 4. Both permitted routines preserve
rank, so either starting type misses the other eight.
**Verdict.** REFUTED. The actual sixteen-fold routine includes stacking
and diagonal-boson condensation. This is a completeness claim for a
restricted generator set, not the old rank-rigidity claim.
**Evidence / source.** `category_checks.json`; Bruillard et al., Proposition
3.11; Lan–Kong–Wen; Johnson-Freyd–Reutter.

## B812 — Integral braided inputs always have minimal extensions — REFUTED

**GUESS.** Every integral braided B embeds in a modular category of
dimension FPdim(B) FPdim(Z2(B)).
**Smallest CASE.** Symmetric Rep(G) passes via D(G).
**Cheap exact test.** Schopieray's K is TY(C2²,chi,1/2) with
chi(a,b)=(-1)^(a1 b2+a2 b1), q(0)=1, q(a)=-1 for a!=0, alpha=i.
The exact parameter check gives alpha²=(1/2) sum q=-1. Its rank is 5,
spectrum 1^4,2, dimension 8, and Müger center dimension 4. Proposition
3.1.2 proves **no extension of dimension 32 exists**.
**Verdict.** REFUTED by a realized category. Nonexistence is a cited theorem,
not claimed proved by our parameter check. Its fusion ring is Rep(D8),
connecting to Bruillard–Ortiz's rank-five classification, whose conclusion
is up to Grothendieck equivalence, not unique braided realization.
**Evidence / source.** `category_checks.json`; 2109.04011 Figure 4 and
Proposition 3.1.2; 1612.08769 Theorem 1.1.

## B813 — Relative stacking repairs the extension obstruction — KNOWN

**GUESS.** If Z2(C)=E=Rep(G), the least positive k such that
C^(boxtimes_E k) admits a minimal extension is ord(o(C)), where o(C)
is its H⁴(G,C*) extension-obstruction component; in particular k divides |G|.
**Smallest CASE / equality.** Unobstructed inputs have k=1. B805's order-two
obstruction has least k=2. It is realized by equivariantizing the toric code
with that categorical action, although the G-crossed completion fails at k=1.
**Cheap exact test.** The bar-cycle pairing is (-1)^k and the obstruction
adds k times in F2, proving the all-k order-two statement.
**Verdict.** KNOWN: Johnson-Freyd–Ostrik–Yu (2026), Theorem 1.1 and
Corollary 1.4, W(Rep(G))=W direct-sum H⁴(G,C*). This is relative stacking
and extension existence, not the earlier sixteen-copy Witt-triviality card.
**Evidence.** `fractionalization_obstructions.json`; 2601.09060.

## B814 — Centering repairs nonunitary Galois outputs — REFUTED

**GUESS.** Centering always restores unitarizability lost by Galois conjugation.
**Smallest CASE.** Fibonacci's other conjugate is Yang–Lee Y.
**Cheap exact test.** Z(Y)=Y boxtimes Y^rev has spherical dimension
(15-5 sqrt(5))/2 and FPdim (15+5 sqrt(5))/2, difference **-5 sqrt(5)**.
Its universal grading is trivial, so an alternate pivotal structure cannot
repair this. Unitarity would imply pseudounitarity. On k powers the ratio
is ((3-sqrt(5))/2)^(2k) -> 0.
**Verdict.** REFUTED: doubling cancels chirality but not this obstruction.
**Evidence / source.** `category_checks.json`, `arbitrary_power_checks.json`;
standard Fibonacci/Yang–Lee and center decomposition. No general claim about
unitarizability of pseudounitary categories is made.

## B815 — Cyclic actions have no remaining O4 obstruction — KNOWN

**GUESS.** After O3 vanishes for C_n -> Pic(B), every valid H² choice
has O4=0 and has n marked associator choices with preceding data fixed.
**Smallest CASE / equality.** The trivial C2 toric-code action has four
H² choices, all unobstructed, and two H³ choices each: eight marked choices.
**Cheap exact test.** `fractionalization_obstructions.json`, n=1, checks
all four polynomial obstructions.
**Verdict.** KNOWN from the periodic cyclic resolution:
H^(2j)(C_n,U(1))=0 for j>0; H^(2j+1)=C_n, and ENO Theorem 1.3.
It does not assert O3 automatically vanishes or count unmarked outputs.

## B816 — Eight integral minimal extensions — UNRESOLVED; NOT SURVIVES

**GUESS.** Every integral super-modular B has exactly eight integral
minimal modular extensions, up to equivalence over B. Use canonical
pseudounitary structures; unitarizability is not an extra assertion.
**Smallest CASE / equality.** sVec has eight pointed and eight Ising
extensions; the same 8/8 split holds for sVec boxtimes C with C integral modular.

**Reduction.** The sixteen-fold theorem makes this equivalent to existence
of **one integral extension**. From an integral M, the eight pointed moves
preserve integrality. The eight Ising moves give odd-sector dimensions
d sqrt(2) on free fermion orbits or d/sqrt(2) at fixed points. Hence they
are nonintegral. In any extension of integral B the dimension grading has
at most two square classes, 1 and a common square-free n for the odd sector.
The question is equivalently **n in {1,2}**. If n is outside {1,2}, all
sixteen extensions are nonintegral. See `FLAGSHIP.tex` for the argument.

**Cheap exact test / fusion-level separation.** The rank-seven input canon,
zero-based entry 35, contains TY(C6), with odd dimension sqrt(6) and total
dimension 12=2*6. Its neutral ring supports B=sVec boxtimes C(C3,q).
The neutral radical is exactly {0,3}, with 3 a fermion. Thus a real unitary
**fusion** extension permits square class 6. But braided TY categories
require an elementary abelian 2-group, so it has **no braiding** and is
not a counterexample. All 115 supplied rings were checked arithmetically;
none was promoted to a modular category.

**Known range / verdict.** Ostrik–Yu Theorem 3.5 and **Remark 3.6** already
give an integral extension for every integral slightly degenerate weakly
group-theoretical category. Therefore the eight-count is a short consequence
there. Every categorical example in this audit is in that range or outside
the integrality hypothesis. No source located settles the unrestricted
case, but novelty is not certified. A smallest genuinely open category or
sharp numerical case was not identified. **UNRESOLVED, not a flagship.**
A counterexample would be an integral super-modular category outside the
weakly group-theoretical class. No converse reduction to ENO is asserted.
**Evidence.** `ring_audit.json`, `category_checks.json`, `group_corpus.json`;
2105.01814; 2105.15167; 1602.05936; 1603.09294; 2109.04011 §2.5.

## B817 — Complete pointed routine in odd rank <=23 — KNOWN

**GUESS.** Every odd-dimensional modular category of rank at most 23 is
C(A,q) for a finite abelian group and nondegenerate quadratic form.
**Smallest CASE / endpoint.** C3 with q(a)=exp(2 pi i a²/3); similarly
C23 gives rank 23 and pairing exp(2 pi i*2ab/23).
**Cheap exact test.** The abelian corpus gives r(D(C_n))=n². The first
familiar nonpointed odd control is D(C7:C3): order 21, five group classes,
**rank 25**, dimension 441, computed directly.
**Verdict.** KNOWN: Czenky–Gvozdjak–Plavnik, 2305.14542. At rank 25 their
alternatives include **perfect** categories as well as pointed and C7:C3
twisted doubles. That exception is not silently removed to claim completeness.
**Evidence.** `group_corpus.json`; 2305.14542 and the earlier 2007.01477.

## Gauntlet scope for B816 (unqualified)

There is no SURVIVES verdict. Modular D(G) itself is not super-modular:
tests use sVec boxtimes D(G), or a fermion centralizer in an integral
modular category when such a fermion exists. Rep(G) enters through its
center. These cases **already have** an integral extension and therefore
do not test the unknown existence step. `FLAGSHIP.tex` has the full table.

| Requirement | Actual evidence and limitation |
|---|---|
| All groups <=60 | All 102 abelian types plus named nonabelian families; **not** all SmallGroups types. The known split/embedding argument applies to every finite group analytically. |
| S_n<=6, A5, SL(2,3), PSL(2,7) | Double ranks 8,21,39,92 for S3..S6; 22,42,32 for the other three. Exact multiplication and all associativity triples. |
| Dihedral, dicyclic, affine, extraspecial | 28 dihedral and 14 dicyclic presentations; AGL(1,q), q=3,4,5,7,8,9,11,13; Heisenberg (p,n)=(2,1),(2,2),(3,1),(5,1). Isomorphic presentations retained. |
| Extreme, sporadic, Lie type | No sporadic table computed. All double dimensions [G:C_G(g)] dim(pi) are integers, so the known B816 argument covers every group, independently of character-degree extremes. |
| Twisted doubles | 1,829 cyclic pairs and C2³ type III computed; all finite twisted doubles are integral. No exhaustive nonabelian H³ claim. |
| Electric/magnetic and chains | 1,478 wall records, 379 normal quotients. Arbitrary finite subquotients covered analytically. Arbitrary twisted magnetic pairs are **not** assumed admissible. |
| Walls/doubly transitive actions | S_n/S_(n-1) through n=6 and affine point stabilizers. S6/S5 wall rank 74, dimension 86,400. Wall degrees [H:C_H(g)]dim(pi) integral; centers give known test inputs. |
| Products and fiber products | All-k formulas in `arbitrary_power_checks.json`; shared-parity G_k has order 2*20^k, parent rank (64^k+7*52^k)/2, child rank 64^k, ratio ->1/2. The integer-extension argument is unaffected for every k. |
| Quantum groups/ADE | Structural pointed/Ising moves and integral WGT controls; no new WZW F/R corpus. |
| Haagerup, extended/Asaeda–Haagerup, irrational near-groups | Standard nonintegral categories/centers fail B816's hypothesis: **not applicable**, not passing tests. Integral TY lies in the known range; TY(C6) tests the missing braiding only. |

## Literature and novelty limits

Relevant primary PDFs were retrieved and read: ENO 0909.3140; Gelaki–Naidu–
Nikshych 0905.3117; Ostrik math/0202130; Delaney et al. 2005.05544,
2212.05336, 2410.09025; Bruillard et al. 1603.09294; Lan–Kong–Wen
1602.05936; Johnson-Freyd–Reutter 2105.15167; Ostrik–Yu 2105.01814;
Schopieray 2109.04011; Johnson-Freyd–Ostrik–Yu 2601.09060;
Johnson-Freyd 2601.23192; Bruillard–Ortiz 1612.08769;
Czenky–Plavnik 2007.01477; Czenky–Gvozdjak–Plavnik 2305.14542;
BBCW 1410.4540. Titles and clickable bibliography are in `FLAGSHIP.tex`.

This was a targeted search, not systematic citation-network coverage. arXiv
HTML searches and primary-text reference chasing worked. Google returned a
redirect/JavaScript page, DuckDuckGo timed out, the export.arxiv API was rate
limited, and Bing results were mostly irrelevant. HTTP 200 is not treated as
successful novelty evidence. Captures, PDFs, extracted text and access records
are in `results/literature/`. B816's unrestricted novelty and smallest open
case remain unestablished. No new theorem or category is claimed.
