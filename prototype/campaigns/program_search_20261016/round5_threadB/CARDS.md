# Round 5, thread B: constraints imposed by physical processes

**No flagship qualifies. The search is unresolved.** Seventeen new cards:
**8 REFUTED, 5 KNOWN, 3 TRIVIAL, 1 UNRESOLVED, 0 SURVIVES.** E01 is an
unqualified arithmetic candidate, not a survivor. E17 is the most useful
positive mechanism: the full wall retains the parent's exponent. It follows
from established center theory.

All 80 supplied earlier cards and both refutations were read before drawing.
These cards concern operations and their resource costs, not reconstruction
from physical probes. E16 is the sole conditional interpretation of A419;
this thread does not test or decide A419. Reusing a standard category as a
test case does not mean reusing its earlier conjecture.

Conventions: C is a UMTC, A a connected étale algebra, a=FPdim(A),
D=C_A^0 the **local child**, and W=C_A the **full wall**. N(C)=ord(theta),
with theta_1=1; this is not the order of a framing-normalized T matrix.
FSexp(F) is the Frobenius–Schur exponent of a unitary fusion category.
“Smallest CASE” means smallest drawn, not a global minimality theorem.
Every categorical existence claim uses a named construction or theorem.
Exact arithmetic does not supply missing F/R symbols or an algebra-existence
proof. The supplied N-only rings are not categorical evidence here.

## E01 — Cubic arithmetic cost of condensation — UNRESOLVED

**GUESS.** If a is an integer, then N(C) divides a³ N(D). A sequence with
integer costs a_1,...,a_k would consequently satisfy
N(C_0) | (product a_i)³ N(C_k).

**Smallest CASE.** Toric code to Vec passes. The first sharp drawn case is
SU(2)_4 to SU(3)_1, a=2, N(C)=24, N(D)=3.

**Exact test.** All 100 D-even SU(2)_(4m) condensations, 1<=m<=100, give
N(C)=8(2m+1), N(D)=2m+1, hence equality N(C)=a³N(D). This has an all-m
proof from j(j+2)/(4(k+2)); the quadratic bound fails throughout. For every
twisted group double, the stronger quadratic divisibility follows from
the cyclic exponent formula and the subgroup/quotient classification of
étale algebras. Numerical and analytic gauntlet coverage is distinguished below.

**Verdict.** UNRESOLVED, **not SURVIVES**. No general proof or counterexample
was found. Its novelty and current relation to published exponent bounds
could not be checked against fresh literature. The Lagrangian specialization
would imply FSexp(F) | FPdim(F)³ for every unitary fusion F of integer global
dimension. This is a precise implication to an exponent-versus-dimension
problem, **not** a verified equivalence to a currently open problem. No
smallest unresolved categorical example has been established. Those gaps
prevent flagship qualification even though group doubles satisfy it.

**Evidence.** `algebraic_cards.json`, `twisted.json`, `condensations.json`;
all-k proofs in `arithmetic_proofs.txt`. References [NS], [DS], [KO].

## E02 — Quantum-dimension fields cannot grow — TRIVIAL

**GUESS.** K(W) subset K(C), where K(F)=Q(d_x : x simple in F). In particular
the degree [K(W):Q] divides [K(C):Q]; this applies to local children too.

**Smallest CASE.** The E6 condensation in SU(2)_10, a=3+sqrt(3).

**Exact test.** For local blocks {0,6}, {3,7}, {4,10}, dividing the sums of
parent dimensions by a gives (1,sqrt(2),1). The parent field is
Q(sqrt(2),sqrt(3)), degree 4, with primitive polynomial t⁴-10t²+1;
the child field is Q(sqrt(2)), degree 2.

**Verdict.** TRIVIAL from d_m=FPdim_C(U(m))/a for every wall simple m [K].
The numerator is a nonnegative integer combination of parent dimensions,
and a belongs to the same field. This controls the field of quantum
dimensions, not arbitrary gauge-dependent F/R entries or Galois orbits of
labels. Integral parents therefore have integral walls: the dimensions are
rational algebraic integers. The reverse operation of gauging need not
preserve integrality, as E08 demonstrates.

**Evidence.** `algebraic_cards.json`, E02; the proof covers every gauntlet family.

## E03 — Primitive condensations have prime-power cost — REFUTED

**GUESS.** If A has no connected étale subalgebra strictly between 1 and A,
then its integer dimension is a prime power.

**Smallest CASE.** D(A5), A=Fun(A5/D10), with D10 of order 10.

**Exact test.** Generate D10 by (01234) and (14)(23). Exhaustively enumerate
subgroups of A5: no subgroup lies strictly between D10 and A5. The cost is
[A5:D10]=6. Its coset action has rank 2, so the algebra object is 1+V_5.

**Verdict.** REFUTED. Subalgebras of this electric function algebra correspond
to equivariant quotient sets, hence to intermediate subgroups. Being an
elementary step in the algebra-inclusion sense does not mean prime-power
cost. This concerns primitive operations, not condensate multiplicities.

**Evidence.** `group_cards.json`, E03. Standard electric construction [K, EGNO].

## E04 — Jordan–Hölder length for condensation chains — REFUTED

**GUESS.** All saturated chains of connected étale subalgebras from 1 to a
fixed algebra have the same number of primitive steps and the same cost multiset.

**Smallest CASE.** The electric Lagrangian Fun(A4) in D(A4).

**Exact test.** Saturated subgroup chains A4>C3>1 and A4>V4>C2>1 have
costs (4,3) and (3,2,2). The subgroup enumeration returns four chains of
the first type and three of the second. Both total costs are 12.

**Verdict.** REFUTED. No normality is imposed on intermediate subgroups;
the group-theoretic Jordan–Hölder theorem does not apply. In A4^k, coordinate
refinement gives saturated chains of lengths 2k and 3k with total cost 12^k.
This is a new length assertion, not the previously known flattening of a
sequence into one algebra or uniqueness of anisotropic endpoints.

**Evidence.** `group_cards.json`, E04; `arithmetic_proofs.txt`, §7.

## E05 — Cost and step count bound the number of reachable phases — REFUTED

**GUESS.** There exists a finite f(k,b), independent of the source theory,
bounding the number of braided-inequivalent children reachable in at most
k condensations, each of integer dimension at most b.

**Smallest CASE.** D(C2 x C4): two cost-2 electric operations give D(C4)
and D(C2 x C2), distinguished by their fusion-group exponents 4 and 2.

**Exact test.** For G_n=product_(j=1)^n C_(2^j), reduce one cyclic factor
by an index-2 electric operation. For n=2,...,20, all n resulting double
fusion groups are distinguished by their exact 2-power torsion counts.
Thus f(1,2) cannot exist. Reducing k distinct coordinates gives at least
binomial(n,k) different children; for fixed k the count is asymptotic to n^k/k!.

**Verdict.** REFUTED. This counts actual different **local theories**, not
different boundaries or choices of multiplication with the same child.
It does not deny finiteness for a fixed source or a bound also depending on it.

**Evidence.** `algebraic_cards.json`, E05; injectivity proof in `arithmetic_proofs.txt`.

## E06 — Finite braid images descend to local modules — KNOWN

**GUESS.** If C has property F, meaning finite braid images on all its
finite-dimensional fusion spaces for every object, then C_A^0 has property F.

**Smallest CASE.** D(S3) with electric condensation to D(C3).

**Exact test.** The Hurwitz braids on the S3 flux object act as permutations
of the 216 triples. Both generators and the Yang–Baxter relation are checked
exactly; their generated permutation group has order 279,936. On abelian
C3 fluxes they reduce to ordinary permutations. This tests a named object,
not the full F/R data of the double or the module intertwiner.

**Verdict.** KNOWN structural corollary, not a new property-F conjecture.
In a unitary realization the balanced tensor powers of a **local** module
embed as braid-invariant subobjects of its underlying tensor powers.
Hom_A(A,m tensor_A ... tensor_A m) consequently embeds in
Hom_C(A,U(m) tensor ... tensor U(m)). Restricting a finite group representation
has finite image. This does not apply to arbitrary adaptive projections,
feedforward protocols, or confined wall objects without braiding.

**Evidence.** `group_cards.json`, E06; standard local-module braiding [K, EGNO].
No claim that this corollary's exact wording was found in a publication.

## E07 — Symmetry order bounds defect quantum dimensions — REFUTED

**GUESS.** A finite function f(m) bounds the dimension of every simple
defect for any anomaly-free anyon permutation of order m, independently
of the starting theory.

**Smallest CASE.** Electric–magnetic exchange in a toric code gives sqrt(2).
Three layers already violate the natural trial bound d<=m=2.

**Exact test.** Exchange e_i and m_i simultaneously on k toric-code layers.
The permutation still has order 2, while |im(1-sigma)|=2^k. Its crossed
sector has 2^k species, each of squared dimension 2^k. The sector dimension
is 4^k, checked for k=1,...,16 and derived for all k from the product defect
theory restricted to the diagonal C2.

**Verdict.** REFUTED: d=2^(k/2) is unbounded at fixed symmetry order. The
defect extensions are actual anomaly-free constructions, not permutations
assumed gaugeable merely because they preserve spins. This is a size law,
not a claim about symmetric boundaries.

**Evidence.** `algebraic_cards.json`, E07; standard twist-defect construction [BBCW].

## E08 — Gauging preserves integral quantum dimensions — REFUTED

**GUESS.** Gauging an anomaly-free finite symmetry of an integral UMTC
always produces an integral UMTC.

**Smallest CASE.** Gauge electric–magnetic C2 in the toric code.

**Exact test.** One gauging is Ising tensor reverse Ising. Its simple
dimension histogram is 1^4, sqrt(2)^4, 2^1; the squared sum is 16, compared
with parent dimension 4 and gauging group order 2.

**Verdict.** REFUTED by the standard gauging [BBCW]. Weak integrality is
preserved here; integrality of individual dimensions is not. E02 does not
apply in this direction. The fusion group or action alone is not claimed to
specify a unique gauging; one existing choice suffices for the counterexample.

**Evidence.** `algebraic_cards.json`, E08. The gauging identification is a
categorical input; the histogram is an exact check, not a new G-crossed solver.

## E09 — Transverse complete dephasings erase a logical register — TRIVIAL

**GUESS.** On a finite Heisenberg logical register, composing uniform
dephasing in two transverse maximal commuting Pauli subgroups gives the
completely depolarizing channel.

**Smallest CASE.** One toric-code logical qubit: Z dephasing followed by X
dephasing maps every density matrix to I/2.

**Exact test.** On a p-dimensional Weyl register, the two twirls multiply
X^a Z^b by p^-2 sum_j zeta_p^(bj) sum_l zeta_p^(al). Exact reduction modulo
Phi_p erases all p²-1 nonidentity operators for p=2,3,5,7.

**Verdict.** TRIVIAL by character orthogonality. The result tensorizes to
all independent registers. These are specified nonselective logical
channels, not equality with coherent condensation or a classification of
mixed-state topological order. Nontransverse subgroups need not erase the
entire register.

**Evidence.** `measurements.json`, E09.

## E10 — Pauli measurement and Clifford feedforward cannot supply magic — KNOWN

**GUESS.** Starting from stabilizer states and stabilizer ancillas, any
adaptive Pauli-measurement/Clifford-feedforward protocol has stabilizer
pure states in each nonzero branch and stabilizer mixtures when records are
discarded. It cannot deterministically prepare a pure T magic state.

**Smallest CASE.** A toric-code logical qubit initialized in |+>, with the
specified logical operations; the target has Bloch vector (1,1,0)/sqrt(2).

**Exact test.** Enumerate all 60 pure two-qubit stabilizer density matrices.
All 180 tested H_1, S_1, CNOT images and all 1,620 nonzero Pauli-measurement
branches remain in the set. The T-state density contains sqrt(2)(1-i)/4,
outside the rational Gaussian density entries produced by these operations.

**Verdict.** KNOWN stabilizer closure [G]. This constrains a specified
physical gate set; it is not inferred from anyon's integral dimensions or
finite braid image, and it does not exclude more general charge measurements.

**Evidence.** `measurements.json`, E10. No claim of new topological universality obstruction.

## E11 — Condensation stays inside finite-group gauge theories — KNOWN

**GUESS.** Every local child of a twisted finite-group double is itself a
twisted double Z(Vec_(H/F)^eta), for some H<=G and F normal in H. Its
condensation cost is [G:H]|F|.

**Smallest CASE.** D(S3) with electric H=C3 followed by a magnetic quotient
of H; the endpoints are D(C3) and Vec.

**Exact test.** The corpus checks all 6,394 electric H and 3,188 normal
magnetic N in 289 presentations. Twisted cyclic tests include 3,013
inflated-quotient choices. For n=mq, quotient cocycle v inflates to
u=m²v mod n, and the script verifies N(n,u) | m N(q,v).

**Verdict.** KNOWN from the classification of étale algebras in
group-theoretical centers [DS]. The subgroup/cochain compatibility is
essential: arbitrary pairs (H,F) in arbitrary twists are not declared
admissible. The computation tests constructed families, not every cochain
of every algebra. This is a closure theorem for all condensations, stronger
in scope than the earlier normal electric-ungauging formula, and already
part of existing mathematics.

**Evidence.** `condensations.json`, `twisted.json`; `arithmetic_proofs.txt`, §4.

## E12 — Abelian condensation depth equals gauge-group derived length — REFUTED

**GUESS.** The minimum number of condensations by regular algebras of
bosonic invertible subgroups needed to take D(G) to Vec equals the derived
length of a solvable G.

**Smallest CASE.** The order-8 dihedral group D8.

**Exact test.** Z(D8)=[D8,D8]=C2. All eight invertibles of D(D8), indexed by
Z(D8) x characters(D8/[D8,D8]), have twist 1 and pairwise monodromy 1.
Their regular algebra has dimension 8, so it is Lagrangian in dimension 64.
All 8 spins and 64 monodromies are checked. The group has derived length 2.

**Verdict.** REFUTED: one abelian condensation suffices, and zero cannot
remove the nontrivial category. Simultaneous electric and magnetic bosons
can outperform the electric derived-series routine. This is a quantitative
depth assertion, not the earlier universal invertible-only abelianization
claim (which failed for perfect groups).

**Evidence.** `group_cards.json`, E12; pointed Tannakian regular-algebra construction [EGNO].

## E13 — Morita gauging conserves the exponent — KNOWN

**GUESS.** For an indecomposable semisimple F-module category M, gauging
in the Morita sense F -> Fun_F(M,M) preserves FSexp.

**Smallest CASE.** Vec_(S3) dualized using its rank-one module Vec gives
Rep(S3), whose simple dimensions are (1,1,2).

**Exact test.** Compute nu_n(V)=|S3|^-1 sum_g chi_V(g^n) for all three
irreducible characters and 1<=n<=12. The first n for which all indicators
equal the corresponding dimensions is 6, equal to exp(S3)=FSexp(Vec_(S3)).

**Verdict.** KNOWN: Morita equivalent fusion categories have equivalent
Drinfeld centers, and FSexp(F)=ord(theta_Z(F)) [NS, EGNO]. This operation is
specified by a module category; it is not the same operation as gauging
a 2+1-dimensional anyon-permutation symmetry, which can change N as in E01.

**Evidence.** `group_cards.json`, E13. Changes in rank or simple dimensions
do not contradict the conserved exponent.

## E14 — Gauge-group size bounds vacuum postselection overhead — REFUTED

**GUESS.** In the standard one-round C2 lattice-gauging protocol, projecting
all plaquette checks to vacuum has success probability at least 1/|C2|,
independently of lattice size.

**Smallest CASE.** The 2 by 2 periodic square toric-code lattice, eight
edges in |+> and four measured Z plaquettes.

**Exact test.** The plaquette incidence matrix has rank 3 over F2.
All eight allowed syndromes occur equally often among the 256 edge bit
configurations, so vacuum success is 1/8. All syndrome corrections are
explicitly checked. For L=2,...,8 the rank is L²-1, giving
p_vac=2^-(L²-1); the all-L relation follows from the cellulation.

**Verdict.** REFUTED. The all-vacuum branch cost is extensive even for this
fixed symmetry. Global classical feedforward and Pauli-string corrections
make this particular preparation deterministic; no constant communication
time or spatially local feedforward is asserted. This is a concrete gauging
protocol, not a lower bound over every possible implementation.

**Evidence.** `measurements.json`, E14; stabilizer construction [Ki, G].

## E15 — A decoherence gap forces finite-time classicalization — REFUTED

**GUESS.** A dephasing Lindblad semigroup with spectral gap 1 and commutative
fixed algebra becomes entanglement-breaking after some finite time.

**Smallest CASE.** One toric-code logical qubit dephased in its Z basis,
with off-diagonal multiplier lambda=exp(-t).

**Exact test.** The normalized Choi state's partial transpose has eigenvalues
(1/2,1/2,lambda/2,-lambda/2). It remains entangled for every finite t.
At t=j log 2, the negative eigenvalue is exactly -2^-(j+1), checked for
j=1,...,100. The symbolic calculation proves the all-time statement.

**Verdict.** REFUTED. The asymptotic fixed algebra really is commutative;
the failure concerns the time required to reach an entanglement-breaking
channel. Under k independent copies, Choi negativity is
((1+lambda)^k-1)/2. This does not identify a finite-temperature or mixed-state
topological phase transition; the logical channel is explicitly specified.

**Evidence.** `measurements.json`, E15; elementary Choi/PPT test [HSR].

## E16 — A419 as an anyon-counting constraint — TRIVIAL, CONDITIONAL

**GUESS.** Conditional on A419, a UMTC with total quantum dimension
sqrt(FPdim(C)), topological entanglement constant gamma=log sqrt(FPdim(C)),
and torus degeneracy r satisfies

    r >= 1 + 2 gamma / log((5+sqrt(5))/2).

**Smallest CASE.** Fibonacci: r=2 and FPdim(C)=(5+sqrt(5))/2, so equality holds.

**Exact test.** Substitute phi=(1+sqrt(5))/2 into FPdim(C)=1+phi². The
polynomial identity gives the proposed constant exactly. No search over
categories or test of A419 is performed.

**Verdict.** TRIVIAL conditional logarithmic restatement. If the “anyon-counting
entropy” means H_count=log r, the same statement is
gamma <= (exp(H_count)-1) log((5+sqrt(5))/2)/2; it is not a linear inequality
between these two entropies. For a fusion input F of a Turaev–Viro theory,
the bulk is Z(F), with gamma=log FPdim(F); its torus degeneracy is
rank Z(F), not rank F. This distinction prevents a false physical reading.

**Evidence.** `algebraic_cards.json`, E16. A419 remains exclusively thread A's task.

## E17 — Confined wall sectors retain the parent exponent — KNOWN

**GUESS.** Every condensation has FSexp(C_A)=N(C), independently of A.

**Smallest CASE.** SU(2)_4 with A=0+4: parent N=24, local child N=3,
and wall a TY(C3) fusion category.

**Exact test.** For both bicharacters and both signs of tau, compute the
TY(C3) indicators by exact finite quadratic sums. Odd indicators of the
noninvertible m vanish. The first n with nu_n(m)=sqrt(3) and all invertible
indicators equal to 1 is n=24. For one choice,
nu_6(m)=-i sqrt(3), nu_12(m)=-sqrt(3), nu_24(m)=sqrt(3).

**Verdict.** KNOWN consequence of Z(C_A) equivalent to C tensor (C_A^0)^rev
and FSexp(W)=ord(theta_Z(W)) [DMNO, NS]. The child twists are inherited,
so lcm(N(C),N(D))=N(C). The wall has no presumed braiding: its invariant is
an indicator period, not a wall T matrix. Thus arithmetic lost by the
deconfined bulk remains in the complete excitation category of the wall.

**Evidence.** `algebraic_cards.json`, E17; all-group wall records in `walls.json`;
`arithmetic_proofs.txt`, §5. This is a positive mechanism, not a new flagship.

## Group-double gauntlet and high-power checks

No card is awarded SURVIVES. In particular, an unperformed SmallGroups
enumeration is not replaced by a count of presentations. For E01 the
group-double part has an **analytic all-group proof**, using standard
classification/exponent theorems, in addition to the finite checks.

| Required family / operation | Exact computational coverage | Analytic scope and limitation |
|---|---|---|
| D(G), all orders <=60 | 289 presentations; **not every nonabelian isomorphism type** | E01's stronger quadratic law proved for all groups via subgroup/cochain classification; no claim of exhaustive modular-data calculation |
| Abelian groups <=60 | All 102 types | Complete prime-power partition enumeration |
| Other small groups | 28 dihedral, 14 dicyclic, 134 split metacyclic, S3,S4,A4,A5,SL(2,3), six affine presentations | Duplicates retained; all table associativity triples checked |
| Fun(G/H) | 6,394 subgroup records | Untwisted N(G) divides [G:H] N(H), proved for arbitrary G |
| C[N] | 3,188 normal-subgroup records | Untwisted N(G) divides |N| N(G/N), proved for arbitrary G |
| Cyclic twists | All 1,829 (n,u), 2<=n<=60; full twist evaluation for 209 with n<=20 | Formula N=n²/gcd(n,u); 8,899 electric and 3,013 inflated magnetic tests |
| Nonabelian twisted doubles | C11:C5 with all five inflated C5 classes; 70 subgroup tests | Explicit cocycles and exponent products; not all H³ of all nonabelian groups |
| Type-III twists | C2³ and C3³; 44 subgroup tests | All 4,096 / 531,441 cocycle quadruples; projective radical dimensions checked |
| (Vec_G)^H walls | 221 records, including 70 rank-two coset actions | Orbit/stabilizer ranks; center-based exponent formula; **not** wall fusion tensors |
| Doubly transitive controls | Affine natural actions, A5/D10, S_n/S_(n-1) through n=6 | L(A)=2 can have unbounded dimension and conductor loss; no C15-type bound inferred |
| Independent products | Arbitrary k | Conductor is lcm; chain gaps k; defect dimensions 2^(k/2); Choi negativity formula |
| Shared-parity fiber products | Dih(20) base of the A13 lesson, all k | Parent N=20, child N=10, cost 2 for all k, by inclusion and projection |
| Twisted fiber products | Pullbacks of product cocycles, arbitrary k | Conductor divides the factor lcm; arbitrary fiber cocycles instead covered by the general subgroup proof |
| Small-cost reachability | G_n through n=20, plus all-n proof | At least binomial(n,k) inequivalent children after k cost-two steps |

All 22 input files remain unchanged. The supplied floating-eigenvector
character routine was inspected but not used as an exact certificate.
No numeric eigenvalue rounding, generic F/R solve, or promotion of an
uncategorified ring occurs in the new evidence.

## Literature and qualification limits

The requested novelty check was attempted. arXiv reference retrieval and a
targeted exponent-bound search failed DNS; the browser failed under its
authentication method. The supplied reference lists and theorem statements
were inspected. These are **bibliographic anchors and standard theorem
inputs, not freshly read full texts**. Access records are in
`results/literature_access.json`; claim scopes are in `results/literature.json`.
E01 cannot be certified new, and its proposed open-problem connection is
not advertised as a verified reduction. The known laws are retained to
describe what operations do force, rather than relabelled as conjectures.

- [DMNO] Davydov, Müger, Nikshych, Ostrik, *The Witt group of non-degenerate braided fusion categories*, [1009.2117](https://arxiv.org/abs/1009.2117). Center decomposition and étale algebras.
- [DS] Davydov, Simmons, *On Lagrangian algebras in group-theoretical braided fusion categories*, [1603.04650](https://arxiv.org/abs/1603.04650). Étale algebra classification and local modules; reference metadata not freshly verified.
- [NS] Ng, Schauenburg, *Frobenius–Schur indicators and exponents of spherical categories*, Adv. Math. 211 (2007), 34–71. Center-twist characterization and finite-group exponent formula. No claim about the sharp current general dimension bound.
- [K] Kong, *Anyon condensation and tensor categories*, [1307.8244](https://arxiv.org/abs/1307.8244). Modules, normalization and local-module braiding.
- [EGNO] Etingof, Gelaki, Nikshych, Ostrik, *Tensor Categories*, AMS (2015). Dimensions, Morita equivalence and group-theoretical constructions.
- [KO] Kirillov, Ostrik, *On a q-analogue of the McKay correspondence and the ADE classification of sl2 conformal field theories*, [math/0101219](https://arxiv.org/abs/math/0101219). The realized SU(2) condensations.
- [BBCW] Barkeshli, Bonderson, Cheng, Wang, *Symmetry fractionalization, defects, and gauging of topological phases*, [1410.4540](https://arxiv.org/abs/1410.4540). Crossed defect theory and electric–magnetic gauging.
- [Sh] Shimizu, *Frobenius–Schur indicators in Tambara–Yamagami categories*, J. Algebra 332 (2011), 543–564. Quadratic-sum indicator formula used in E17.
- [G] Gottesman, *The Heisenberg representation of quantum computers*, [quant-ph/9807006](https://arxiv.org/abs/quant-ph/9807006). Stabilizer closure and feedforward.
- [Ki] Kitaev, *Fault-tolerant quantum computation by anyons*, [quant-ph/9707021](https://arxiv.org/abs/quant-ph/9707021). Toric-code stabilizers and finite-group doubles.
- [HSR] Horodecki, Shor, Ruskai, *Entanglement Breaking Channels*, [quant-ph/0302031](https://arxiv.org/abs/quant-ph/0302031). Channel interpretation of separable Choi states.

No `FLAGSHIP.tex` is issued. E01 lacks a novelty certificate, a verified
pre-existing open-problem reduction, and a smallest open case. The completed
card search therefore remains an unresolved search for a flagship.
