# Round 2 B2: 21 cards on defects and boundary spectra

**One provisional survivor, C15; no certified-new flagship.** Verdicts: 14
REFUTED, 3 KNOWN, 3 TRIVIAL, 1 SURVIVES. The search for a flagship remains
unresolved. These are new draws, not claims of new mathematics. All 23 round-1
formulations were read first. None of these guesses concerns weak integrality,
Witt classes, condensation endpoints, or abelianization layer counts.

Notation: C is a UMTC, A a connected etale algebra, D=C_A the fusion category
of **all** right modules, including confined wall sectors, and C_A^0 its local
subcategory. Write A=sum a_i X_i, L(A)=sum a_i, Q(A)=sum a_i^2, and
M(C)=max N_ij^k. Boundary counts keep bulk labels fixed; they are not quotiented
by bulk autoequivalences. “Smallest case” means the smallest case drawn, not a
global minimality theorem. Filenames below are in `results/`.

Existence of the named categories/algebras uses the references. Their displayed
fusion, branching, and cyclotomic identities are replayed here. No generic
F/R, pentagon, or algebra-associativity solver was run. Canon rings are N-only.

## C01 — Bimodule-defect rank cap — REFUTED

**GUESS.** The category of A-A bimodules has at most rank(C) simples.

**Smallest CASE.** SU(2)_4, A=0+4, the D4 extension.

**Exact cheap test.** Z=|chi_0+chi_4|^2+2|chi_2|^2 has squared-entry norm
4+4=8, whereas rank(C)=5. Exact S,T commutation is checked.

**Verdict.** REFUTED: the alpha-induction sector count gives 8>5. These are
eight bimodules, four right modules, and three local modules: distinct counts.
Reference [EP]; data `su2_modular_invariants.json`.

## C02 — Annulus pairing counts changing sectors — KNOWN

**GUESS.** For gapped boundaries with full-center Lagrangian vacuum vectors
l_i,k_i, the number of simple boundary-changing sectors is sum l_i k_i.

**Smallest CASE.** Electric and magnetic boundaries of one toric code.

**Exact cheap test.** Their incidence vectors give Gram matrix [[2,1],[1,2]].
Equal boundaries have two sectors; the mixed boundary has one. For the binary
pointed fixtures every entry is the enumerated intersection size |L intersect K|.

**Verdict.** KNOWN: the annulus/full-center pairing [LWW, FRS]. Categorically
this counts Fun_F(M,N) for module categories over a common fusion input F.
It does **not** count all L-K bimodules formed inside the modular bulk.
Complete matrices through three layers: `pointed_boundaries.json`.

## C03 — Independent boundary vacuum states — REFUTED

**GUESS.** Inequivalent gapped boundaries have linearly independent vacuum vectors.

**Smallest CASE.** Two toric-code layers, q(x,z)=(-1)^(x dot z) on F_2^4.

**Exact cheap test.** The six Lagrangian incidence columns have rational rank
5. In the order {0,1,2,3}, {0,1,8,9}, {0,2,4,6}, {0,3,12,15},
{0,4,8,12}, {0,6,9,15}, their exact relation is (1,-1,-1,-1,1,1).
Integers encode the binary coordinates (x,z).

**Verdict.** REFUTED. Three layers give 30 columns of rank 15. All subspaces,
rank computations, and integer null vectors are in `pointed_boundaries.json`.

## C04 — Boundary-count rank cap — REFUTED

**GUESS.** The number of Lagrangian algebra isomorphism classes is at most
the number of bulk anyons.

**Smallest CASE.** Four toric-code layers.

**Exact cheap test.** Enumerate totally singular subspaces of F_2^8. There
are 270 maximal ones, each of size 16, against bulk rank 4^4=256. Counts for
one through four layers are 2,6,30,270, also matching product_(j=0)^(n-1)(2^j+1).

**Verdict.** REFUTED: 270>256. These are actual pointed boundary algebras
with fixed bulk labels, not just candidate matrices. All 270 subgroups are
listed in `pointed_boundaries.json`; pointed-boundary construction [LWW].

## C05 — Physical partition matrices are positive — REFUTED

**GUESS.** Every physical modular invariant Z is positive semidefinite.

**Smallest CASE.** SU(2)_6, the D5 automorphism invariant.

**Exact cheap test.** Z fixes even j and sends odd j to 6-j. For v=e_1-e_5,
v^t Z v=-2. Nonnegative integral entries, Z_00=1, and S,T commutation all hold.

**Verdict.** REFUTED. Positive Hilbert-space multiplicities do not imply a
positive operator on the label vector space. Physical realizability uses the
ADE module-category classification [O]. Data: `su2_modular_invariants.json`.

## C06 — Trace and norm count sectors — KNOWN

**GUESS.** For a physical invariant of an indecomposable module category,
rank(C_A)=tr Z and rank(_A C_A)=sum Z_ij^2. The first count remains meaningful
for noncommutative A, when right modules are only a module category.

**Smallest CASE.** SU(2)_4 D4.

**Exact cheap test.** The two counts are 4 and 8; the independent TY(C3)
right-module ring has rank 4. E6 and E8 graphs independently give ranks 6 and
8, agreeing with their traces. Both counts are saved for 44 SU(2) invariants.

**Verdict.** KNOWN: alpha-induction/full-center sector counts [EP, FRS, O].
Computing the norm does not independently construct every bimodule fusion
ring. Data: `su2_modular_invariants.json`, `ade_boundaries.json`.

## C07 — Physical invariants equal etale algebras — REFUTED

**GUESS.** Physical modular invariants are in bijection with connected etale
algebras in C, with Z=b b^t for local branching b.

**Smallest CASE.** SU(2)_6.

**Exact cheap test.** A7 and D5 give two physical matrices, while the etale
ADE classification permits only the unit at this level. C05's negative
quadratic form also precludes D5=b b^t.

**Verdict.** REFUTED [KO, O, EP]. Extension algebras miss automorphism/type-II
invariants. No claim is made that all nonnegative integral matrices commuting
with S,T are physical; no generic classification of such matrices was run.

## C08 — Finite torus image forces finite braids — REFUTED

**GUESS.** A finite projective genus-one image implies finite projective braid
images on every anyon fusion space.

**Smallest CASE.** Fibonacci, rank 2.

**Exact cheap test.** With phi=(1+sqrt(5))/2, use
F=[[phi^-1,phi^-1/2],[phi^-1/2,-phi^-1]] and
R=diag(exp(-4 pi i/5),exp(3 pi i/5)). The braid commutator has determinant 1
and trace 2-phi=(3-sqrt(5))/2. Its Galois-conjugate trace
(3+sqrt(5))/2>2 excludes root-of-unity eigenvalues and hence finite projective order.

**Verdict.** REFUTED. The torus image is finite by [NS]; infinite Fibonacci
braid images also follow from [FLW]. Exact trace: `small_exact_cards.json`.
No higher-genus finite-image conjecture is tested here.

## C09 — Condensation preserves the torus kernel — REFUTED

**GUESS.** Parent and local child have the same projective torus kernel.

**Smallest CASE.** SU(2)_4 -> SU(3)_1 via A=0+4.

**Exact cheap test.** Parent normalized twist order is 24; the child's twists
are (1,exp(2 pi i/3),exp(2 pi i/3)). T^3 is identity in the child and not
scalar in the parent. A scalar framing choice cannot change this distinction.

**Verdict.** REFUTED. Data: `small_exact_cards.json`, `wzw.json`. This does
not refute the existence of intertwining maps.

## C10 — An invariant object gives a symmetric boundary — REFUTED

**GUESS.** A symmetry-invariant condensate object always admits an equivariant
algebra structure.

**Smallest CASE.** A=1+e in the toric code. Let C2 act by the identity braided
functor, with coherence eta_(g,g) the monoidal character eta(e)=-1, eta(m)=1.

**Exact cheap test.** An algebra automorphism has e -> s e, s=+1 or -1,
since e*e=1. Equivariance requires s^2=-1, but both choices square to +1.
Equivalently, the associated C4 -> C2 extension does not split.

**Verdict.** REFUTED: an explicit coherence obstruction [BJLP]. The full
categorical action is specified, not just a permutation. Exact candidates:
`small_exact_cards.json`.

## C11 — Every anyon symmetry fixes a boundary — REFUTED

**GUESS.** If a bulk has gapped boundaries, every braided anyon permutation
preserves at least one of them.

**Smallest CASE.** Electric-magnetic exchange in the toric code.

**Exact cheap test.** The exhaustive Lagrangian list is {1,e}, {1,m}; swapping
binary coordinates exchanges them and leaves no fixed boundary.

**Verdict.** REFUTED. This is a symmetry-action question, distinct from the
round-1 question about successively condensing incompatible algebras.
Data: `pointed_boundaries.json`.

## C12 — All self-dual defects are real — REFUTED

**GUESS.** Every self-dual simple in a unitary defect fusion category has
second FS indicator +1.

**Smallest CASE.** TY(C2,chi,tau=-1/sqrt(2)).

**Exact cheap test.** For its noninvertible m, nu_2(m)=sqrt(|G|) tau=-1.
The Fourier associator block is unitary because its exact character inner
products are |G| delta_(x,y). Both signs are checked for C2 through C8.

**Verdict.** REFUTED: quaternionic unitary defects exist [TY, Sh].
`tambara_yamagami.json` verifies the Fourier block, not every pentagon.

## C13 — Multiplicity requires fixed-point splitting — REFUTED

**GUESS.** If condensation from a multiplicity-free parent creates a local
fusion coefficient above one, a participating orbit has nontrivial stabilizer.

**Smallest CASE.** SU(2)_12, A=0+12, free local orbit [4]={4,8}.

**Exact cheap test.** N_[4],[4]^[4]=N_44^4+N_44^8=1+1=2. All three stabilizers
have order 1; the fixed label 6 is not a participating object.

**Verdict.** REFUTED: channel merging suffices. Every free-local-output triple
is checked at levels 4,8,...,80 in `simple_current_channels.json`; the full
level-12 boundary ring is in `d_even_boundaries.json`.

## C14 — Simple-current amplification cap — KNOWN

**GUESS.** For an isotropic group H of invertibles and its regular algebra,
M(C_A)<=|H| M(C), including confined sectors and fixed points.

**Smallest CASE.** SU(2)_8, A=0+8.

**Exact cheap test.** N_[2],[3]^[3]=2, while M(C)=1 and |H|=2. All ten
resolved D-even boundary rings at levels 4 through 40 satisfy the cap.

**Verdict.** KNOWN as an elementary consequence of standard induction [K].
Choose parent simple lifts i,j,k of any three boundary simples. Their fusion
coefficient is bounded by dim Hom_A(Fi tensor_A Fj,Fk), which is
sum_(h in H) N_ij^(k h)<=|H|M(C). This proof covers splitting. No prior
verbatim statement of this corollary is asserted. Data: `d_even_boundaries.json`.

## C15 — Algebra-length amplification cap — SURVIVES

**GUESS.** Every connected etale algebra in a UMTC satisfies

    M(C_A) <= L(A) M(C),       L(A)=sum_i [A:X_i].

All wall simples are included. L counts summands with multiplicity; it is
neither quantum dimension nor the number of distinct supported labels.

**Smallest CASE.** A=1 is tautological. SU(2)_4 is the first nontrivial drawn
family member; SU(2)_8 is sharp. The smallest drawn noninvertible exception
is G2_3 (rank 6), A=(0,0)+(1,1).

**Exact cheap test.** G2_3 has M=2 and its NG(C3,3) boundary has M=3, so 3<=4.
Exact Weyl/Verlinde arithmetic derives the parent ring; the full boundary
ring and induction homomorphism are checked. The elementary lifted-Hom
upper bound is 11, so it does not establish the proposed bound 4.

**Verdict.** SURVIVES provisionally on 15 distinct complete boundary tests:
ten theorem-covered D-even cases and five exceptional cases E6, E8, G2_3,
G2_4, SU(3)_5. E6 and nine D-even cases saturate. Only the five exceptional
cases go beyond C14's mechanism. The general proof is absent. Targeted
searches found no matching statement in inspected material, but novelty is
unestablished. See `FLAGSHIP.tex`, `flagship_evidence.json`, `literature.json`.

## C16 — Right-module boundary rank cap — REFUTED

**GUESS.** A gapped boundary has at most as many simple excitations as the bulk.

**Smallest CASE drawn.** The electric boundary of D(A5).

**Exact cheap test.** Enumerating A5 as permutations gives five conjugacy
classes with centralizer class counts 5,4,3,5,5, hence bulk rank 22. The
canonical electric boundary is Vec_(A5), with rank |A5|=60.

**Verdict.** REFUTED: 60>22. This is a count of right modules, whereas C01
counts all bimodules. Six small-double rank calculations are in `groups.json`;
the electric boundary is the standard quantum-double construction [K].

## C17 — Vacuum norm budget — TRIVIAL

**GUESS.** Q(A)=dim End_C(A)=sum a_i^2 <= FPdim(A).

**Smallest CASE.** The electric regular algebra in D(S3), multiplicities
(1,1,2) on its electric representations.

**Exact cheap test.** Q=1+1+4=6=dim A. SU(3)_5's conformal algebra instead
has Q=2<4+2sqrt(2)=dim A.

**Verdict.** TRIVIAL. Tensor induction F:C->C_A satisfies
[F(A):1]=dim End_C(A)=Q by adjunction and preserves FP dimensions.
Its Q copies of the unit already have dimension Q [K, EGNO].
Data: `double_S3.json`, `algebra_dimensions.json`.

## C18 — Strict vacuum-deficit gap — TRIVIAL

**GUESS.** Delta(A)=dim A-Q(A) is zero or at least one.

**Smallest CASE.** The diagonal algebra in Ising x Ising^rev.

**Exact cheap test.** Its support dimensions 1,1,2 and three multiplicities
equal to one give dim A=4, Q=3, Delta=1.

**Verdict.** TRIVIAL, not a second flagship. Write F(A)=1^Q direct-sum Y.
Then Delta=FPdim(Y); a nonzero object has dimension at least one. The
noncommutative control End(tau)=1+tau in Fibonacci has deficit phi-1 in
(0,1), where this tensor-induction argument is unavailable. Data:
`ising.json`, `small_exact_cards.json`.

## C19 — Child conductor divides parent — TRIVIAL

**GUESS.** ord(T_(C_A^0)) divides ord(T_C), for twists normalized by theta_1=1.

**Smallest CASE.** SU(2)_10 E6 -> Spin(5)_1.

**Exact cheap test.** Blocks {0,6}, {3,7}, {4,10} have exponents 0,5/16,1/2.
The child order is 16 and the parent order 48. Each block has a single twist.

**Verdict.** TRIVIAL: every underlying constituent of a local simple has its
twist. Hence the child's twist spectrum is a subset of the parent's. This
does not assert equality of kernels. Data: `wzw.json`, `su2_modular_invariants.json`.

## C20 — Induction preserves FS indicators — REFUTED

**GUESS.** Unitary induction preserves nu_2 for every object, allowing reducible images.

**Smallest CASE.** SU(2)_4 label 2 under A=0+4.

**Exact cheap test.** The self-dual even parent label has nu_2=1. Its local
induction is a+a^2 in the pointed C3 category; both summands are non-self-dual,
so nu_2(a+a^2)=0.

**Verdict.** REFUTED. Induction adds morphisms on which the indicator rotation
can act differently; this does not contradict preservation of canonical
pivotal structures. Data: `small_exact_cards.json`.

## C21 — Square-root amplification cap — REFUTED

**GUESS.** M(C_A)<=sqrt(dim A) M(C) universally.

**Smallest CASE.** SU(2)_8, A=0+8, counting all wall sectors.

**Exact cheap test.** N_[2],[3]^[3]=2, dim A=2, M(C)=1; squaring gives 4>2.

**Verdict.** REFUTED. Products of t copies give M(parent)=1,
L(A)=dim A=2^t, M(boundary)=2^t. Thus C15's linear scale cannot be replaced
by a universal sublinear function. This is a sharpness proof, not additional
independent data. See `d_even_boundaries.json`, `flagship_evidence.json`.

## Coverage and references

Replay covers 44 SU(2) invariants, SU(3) full fusion at levels 1–9, four SU(3)
conformal branchings (3,5,9,21), 15 boundary fusion tests, six finite-group
double ranks (only S3 has full double fusion), 14 TY sign fixtures, pointed
binary theories through four layers, and 115 canon rings. SU(3)_21 has no
full fusion tensor. The SU(3) conformal fixtures check dimensions and T
branching exactly; S intertwining was not recomputed. These grades differ.

- [KO] Kirillov–Ostrik, *On a q-analogue of the McKay correspondence and the ADE
  classification of sl2 conformal field theories*, Adv. Math. 171 (2002),
  [math/0101219](https://arxiv.org/abs/math/0101219).
- [O] Ostrik, *Module categories, weak Hopf algebras and modular invariants*,
  Transform. Groups 8 (2003), [math/0111139](https://arxiv.org/abs/math/0111139).
- [EP] Evans–Pinto, *Subfactor realisation of modular invariants*, Commun. Math.
  Phys. 237 (2003), [math/0309174](https://arxiv.org/abs/math/0309174).
- [FRS] Fuchs–Runkel–Schweigert, *TFT construction of RCFT correlators I:
  Partition functions*, Nucl. Phys. B 646 (2002),
  [hep-th/0204148](https://arxiv.org/abs/hep-th/0204148).
- [LWW] Lan–Wang–Wen, *Gapped Domain Walls, Gapped Boundaries, and Topological
  Degeneracy*, PRL 114, 076402 (2015), [1408.6514](https://arxiv.org/abs/1408.6514).
- [K] Kong, *Anyon condensation and tensor categories*, Nucl. Phys. B 886
  (2014), [1307.8244](https://arxiv.org/abs/1307.8244).
- [EGNO] Etingof–Gelaki–Nikshych–Ostrik, *Tensor Categories*, AMS (2015).
- [NS] Ng–Schauenburg, *Congruence subgroups and generalized Frobenius-Schur
  indicators*, CMP 300 (2010), [0806.2493](https://arxiv.org/abs/0806.2493).
- [FLW] Freedman–Larsen–Wang, *The two-eigenvalue problem and density of Jones
  representation of braid groups*, CMP 228 (2002).
- [BJLP] Bischoff–Jones–Lu–Penneys, *Spontaneous symmetry breaking from anyon
  condensation*, JHEP 02 (2019) 062, [1811.00434](https://arxiv.org/abs/1811.00434).
- [TY] Tambara–Yamagami, *Tensor categories with fusion rules of self-duality
  for finite abelian groups*, J. Algebra 209 (1998), 692–707.
- [Sh] Shimizu, *Frobenius-Schur indicators in Tambara-Yamagami categories*,
  J. Algebra 332 (2011), 543–564.
- [CRT] Coquereaux–Rais–Tahri, *Exceptional quantum subgroups for the rank two
  Lie algebras B2 and G2*, J. Math. Phys. 51 (2010).
- [Hill] C. Kennedy Hill, *Type G2 Quantum Subgroups from Graph Planar Algebra
  Embeddings*, [2601.05381](https://arxiv.org/abs/2601.05381), §§1,2.1,5.
- [Gannon] Gannon, *The classification of affine SU(3) modular invariant
  partition functions*, CMP 161 (1994), 233–263.

`results/literature.json` distinguishes inspected text, search metadata, and
standard references not re-read. Citing a source does not mean its complete
text was checked for novelty.
