# Round 9, thread B — working research ledger

**Decision: no flagship qualifies.** Seven cards are refuted (five by known
results or their immediate consequences), two are discarded as corollaries,
and four remain unresolved. No general stoquasticity, VOA reconstruction,
or continuous-transition theorem is claimed. Earlier rounds, including the
failed higher-charge sufficiency and sixteen-copy cards, are excluded.
The distinction between a UMTC and an absolute thermal Hall response is kept:
an E8 layer changes the latter but leaves the UMTC unchanged.

## Literature checkpoint, completed before computational tests

The initial sign-problem motivation required a correction. Shackleton,
arXiv:2509.03708v2 (2026), constructs sign-free stochastic-series-expansion
models of twisted doubles that need not be stoquastic. Thus B902, B903,
and B913 concern **stoquastic realizability**, not all Monte Carlo schemes.
Their initial WHY IT MATTERS lines must be read with that correction;
nonstoquasticity alone does not establish classical simulation hardness.
Smith–Golan–Ringel's 2020 nonabelian extension of the spin criterion also
has explicit assumptions, recorded in its Sections VII–VIII.

| Card | Novelty verdict before tests | Evidence / corollary search |
|---|---|---|
| B901 | RELATED | Kapustin–Spodyneiko, arXiv:1905.06488, prove the ordinary commuting-projector thermal obstruction; Kaidi et al., arXiv:2107.13091, treat higher charges and boundaries. Seo et al., arXiv:2503.21925, concern stoquasticity, which is stronger than commuting projectors. None of these implications proves this card. |
| B902 | RELATED | Smith–Golan–Ringel, arXiv:2005.05343, give necessity and a stronger simultaneous S,T condition, not sufficiency. Seo et al. give the independent all-Gauss-sums positivity condition. Look for products that separate these tests. |
| B903 | KNOWN (false) | Smith–Golan–Ringel and Hastings, arXiv:1506.08883, already obstruct double-semion stoquasticity. Do not promote a rediscovery. |
| B904 | COROLLARY (false) | Lam–Shimakura, arXiv:1010.5303, Lemma 3.3 gives the c=8 pointed category of order 2^10 and plus quadratic form. The lattice generator bound then disproves the equality. |
| B905 | NO-PRIOR-FOUND, limited | The exact formula was not located in arXiv listing/API and OpenAlex searches. Lam–Shimakura gives the extremal seed; Betsumiya–Munemasa, arXiv:1012.4134, Remark 13 cites Ward and Liu on maximal dimensions of divisible codes. Those coding results cannot be applied to arbitrary unframed VOAs without a further theorem. |
| B906 | COROLLARY (false) | Holomorphic extension plus the unique c=8 holomorphic VOA E8 gives a finite bound on the rank of a faithful elementary abelian automorphism group. A conservative 248-dimensional faithful representation already supplies a counterexample family member. |
| B907 | COROLLARY | Huang–Kirillov–Lepowsky, arXiv:1406.3420, Theorems 3.2, 3.4–3.6: the algebra gives an extension with the same conformal vector, and its representation category is C_A^0=Vec. No central-charge optimization theorem is needed. |
| B908 | COROLLARY | The cyclic gauging sum on T^3 and the mapping-class reduction of cyclic backgrounds give the rank floor. BBCW arXiv:1410.4540, Section VIII, supplies the twisted-sector framework. The derivation is recorded below rather than asserting a novel rank theorem. |
| B909 | KNOWN (false) | Kobayashi–Barkeshli, arXiv:2501.03314, Sections III–IV: a finite-depth soft symmetry in an order-128 group double is invisible on the torus and nontrivial on genus two. This source supplies the physical circuit, not merely a categorical functor. |
| B910 | KNOWN (false) | BBCW arXiv:1410.4540, Section XI.N, explicitly obstructs a C2 anyon action in D(D10), where D10 has order 20. Product ancillas do not remove the H3 obstruction. |
| B911 | RELATED | Bischoff–Jones–Lu–Penneys, arXiv:1811.00434, Theorem C and Section 5 describe equivariant-algebra and splitting obstructions. No group-order stacking ceiling follows; a C2 electromagnetic example is a promising test. |
| B912 | RELATED | The same condensation paper gives interfaces and equivariance, not an existence theorem for Lorentz-invariant continuous transitions. arXiv:2508.08376 studies specific continuous transitions. No universal theorem located. |
| B913 | RELATED | Smith–Golan–Ringel discuss a broader nonabelian conjecture, while untwisted nonabelian doubles have stoquastic Hamiltonians. Restricting to noninteger dimensions avoids that immediate failure but is not established by their spectral test. |

Search artifacts are in `results/literature/requests.jsonl`, saved arXiv
listings, API entries, OpenAlex entries, and downloaded `.pdf` / `.full.txt`
files. The arXiv recent math.QA listing was checked. Scholar returned HTTP
429; Google supplied only a redirect page; Bing returned irrelevant results.
These are documented failures, not evidence of absence. Several overbroad
arXiv searches returned irrelevant hits; narrower title/API queries and
citation chasing supplied the primary sources. The initially guessed
arXiv:1403.6478 is an anyonic-symmetry paper, not the BBCW obstruction
source; the latter was retrieved correctly as arXiv:1410.4540.

Conventions: C is a unitary modular tensor category; Dim(C)=sum d_a^2,
D=sqrt(Dim(C)), r=number of simple objects, theta_a are the normalized
twists, and N=ord(theta). c_min(C) is the infimum of central charges of
unitary, strongly rational, CFT-type VOAs whose representation category is
braided equivalent to C, with infinity if none exists. Vec has c_min=0.
Physical realizability is existential over uniformly local, gapped bosonic
Hamiltonian families, allowing product-state ancillas. A stoquastic model
has real nonpositive off-diagonal matrix elements in an on-site product
basis. The c=0 representative is used for centers when discussing such
Hamiltonians. A root-cycle spectrum is a disjoint union, with multiplicity,
of the complete sets of mth roots of unity for positive integers m.

## B901 — Higher-charge obstruction to commuting projectors

**GUESS.** If C has a commuting-projector realization, then
xi_n(C)=(sum d_a^2 theta_a^n)/|sum d_a^2 theta_a^n|=1 whenever gcd(n,N)=1.

**WHY IT MATTERS.** The commuting-projector/gapped-boundary conjecture:
this would rule out thermally silent commuting-projector phases using
computable obstructions stronger than the ordinary thermal Hall response.

**Smallest CASE.** A c=0 pointed theory with a nontrivial higher central
charge; untwisted and twisted doubles are positive controls.

**Novelty. RELATED.** See the literature checkpoint and [KS, K, NSWZ]. This
is a necessary-condition proposal, not the old sufficiency card. The new
stoquastic Gauss-sum theorem [S25] cannot be applied to arbitrary commuting
projectors: twisted doubles can have zero or nonreal noncoprime Gauss sums.

**Validity. UNRESOLVED.** For every unitary center the conclusion is a
known theorem, hence all group doubles, twisted doubles, centers of
Rep(G), TY, near-groups and the three named exotic subfactors pass
analytically. This checks the conclusion on existing models, not the
unproved implication from an arbitrary commuting-projector Hamiltonian.
The exact pointed control K=[[2,1],[1,-2]] has signature zero, five anyons,
q(a)=a^2/5, tau_1=sqrt(5), tau_2=-sqrt(5). The card would rule out an
intrinsic two-dimensional commuting-projector model of that phase.
No such model or general no-go was found. E8 is not a counterexample:
it has the trivial UMTC but a nonzero absolute thermal Hall response.

**Decision.** Not promoted: its content beyond the known center theorem
is an untouched portion of the already named commuting-projector problem.
Exact data: `results/chiral_controls.json`, `cyclic_twisted_doubles.json`,
`binary_twisted_doubles.json`.

## B902 — Torus spin criterion is sufficient for a stoquastic center

**GUESS.** A unitary center C admits a stoquastic realization if its
normalized twist multiset is a root-cycle spectrum.

**WHY IT MATTERS.** Classification of intrinsically nonstoquastic phases:
this would make a known torus spectral obstruction a complete decision
criterion for stoquastic realizability. It would not decide every possible
sign-free Monte Carlo formulation [Sh].

**Smallest CASE.** Twisted doubles passing the torus criterion but not
known to be braided equivalent to untwisted doubles.

**Novelty. RELATED.** [SGR] proves a necessary spin condition and states a
stronger simultaneous S,T requirement. [S25] supplies a separate weighted
Gauss-sum obstruction. No sufficiency theorem was located.

**Validity. REFUTED using the published stoquastic obstruction [S25].**
Let I_m be the unitary Ising category with sigma twist exp(2 pi i m/16),
and put P=I_1 tensor I_3 tensor I_5 tensor I_7. The Ising Witt subgroup
is cyclic of order 16 and [I_m]=m[I_1] [DMNO, Section 6.4(3)], so P is
Witt trivial and is a unitary center. Equivalently, the free-fermion
conformal embeddings of blocks of sizes 1,3,5,7 into SO(16)_1 and then
its E8 holomorphic extension supply a Lagrangian algebra. This is a
realized category, not a formal modular datum. Consider

    C = P tensor D(C8)^5.

Its rank is 86,973,087,744 and its global dimension is 274,877,906,944.
The complete twist multiset is exactly the spectrum of a permutation with:

| Cycle length | Number of cycles |
|---|---:|
| 1 | 32,768 |
| 2 | 8,896,512 |
| 4 | 205,258,752 |
| 8 | 29,360,128 |
| 16 | 5,368,709,120 |

Nevertheless tau_8(I_m)=1+1+2(-1)=0, so tau_8(C)=0. This contradicts
the all-Gauss-sums strict positivity condition for a stoquastic realization
in [S25]. The arithmetic is unconditional; the physical no-go uses that
paper's partial-rotation/TQFT framework. No claim of an independent proof
of its microscopic assumptions is made.

**All-power kill.** For P tensor D(C8)^k the unweighted traces at
1,2,4,8,16 are 8^k, 17·16^k, 25·32^k, 64^k, 81·64^k.
Its 8-cycle coefficient is 32^k(2^k-25)/8. Thus the spin test passes
exactly for k>=5, while tau_8 remains zero at every k. The script
reconstructs every eigenvalue multiplicity from the cycle counts.
This is an explicit separation of known necessary conditions, not a
flagship theorem about Hamiltonians. `results/spin_certificates.json`.

## B903 — Conjugate pairing removes an intrinsic sign problem

**GUESS.** C tensor C^rev has a stoquastic realization for every UMTC C.

**WHY IT MATTERS.** Intrinsic nonstoquasticity versus chirality: a failure
would show that exact cancellation of thermal Hall response does not
remove the obstruction to a stoquastic Hamiltonian.

**Smallest CASE.** Semion tensor anti-semion, then doubled Fibonacci.

**Novelty. KNOWN (false). Validity. REFUTED.** Semion tensor anti-semion
is double semion. Its twists are (1,1,i,-i), which omit the -1 needed
for a complete fourth-root cycle; tau_2=0. This is the standard example
in [SGR] and the earlier Hastings result cited there. The conjugate
pairing is a valid center with an exactly solvable commuting-projector
Hamiltonian. It is also SSE sign-free by [Sh]. These facts are compatible.
`results/spin_certificates.json`.

## B904 — Lattice optimality for pointed chiral edges

**GUESS.** For a nontrivial pointed C(A,q), c_min equals the least rank
of a positive-definite even lattice with discriminant form (A,q).

**WHY IT MATTERS.** VOA/CFT reconstruction and minimal edge heat transport:
this would make the optimal chiral edge of every abelian topological order
an arithmetic lattice problem, excluding an advantage from nonlattice CFTs.

**Smallest CASE.** Elementary two-group discriminant forms and orbifold VOAs.

**Novelty. COROLLARY (refutation). Validity. REFUTED.**
Lam–Shimakura [LS, Lemma 3.3] gives V_(sqrt(2) E8)^+, a unitary rational
c=8 VOA with pointed fusion group F2^10 and its plus quadratic form.
That is precisely D(C2^5). A lattice with this discriminant group has
rank at least ten: its cokernel has a presentation with rank(L)
generators. Its signature must be zero modulo eight. A positive-definite
realizing lattice therefore has rank at least sixteen, whereas c_min=8
(positive unitary c, and c=0 mod 8, give the matching VOA lower bound).
The failure is already implied by a published VOA and Smith normal form;
it is not a new construction. `results/voa_bounds.json`.

## B905 — Binary gauge orders have a five-generator edge budget

**GUESS.** For n>=1, c_min(Z(Vec_(C2^n)))=8 ceil(n/5).

**WHY IT MATTERS.** Minimal-central-charge VOA reconstruction: this would
give the exact smallest purely chiral edge for an unbounded family of
finite gauge orders, and a sharp limit on anomaly-free binary orbifolds
of holomorphic CFTs.

**Smallest CASE.** n=1,...,6; the proposed extremal seed is the c=8
orbifold VOA associated to sqrt(2) E8.

**Novelty. NO-PRIOR-FOUND, limited.** Searches include the initial B905
arXiv listing; API query `all:"vertex operator" AND all:"elementary
abelian"`; the minimal-central-charge API query; OpenAlex queries
`"minimal central charge" "elementary abelian"` and `"vertex operator"
"2-rank"`; and citation chains [LS] -> [BM] Remark 13 -> Ward/Liu ->
the explicit 5L/16 bound in [Ku, Section 13]. Scholar was blocked.
This is not a certified claim of priority.

**Validity. UNRESOLVED; proved here from cited results for 1<=n<=10.**
The seed [LS] and isotropic simple-current extensions realize n=1,...,5
at c=8. Tensoring seeds and extending a subgroup in the last block gives
the upper bound 8 ceil(n/5) for every n. This uses actual unitary VOAs.
For the lower bound at c=8, extend any proposed realization by its
electric Lagrangian. The resulting holomorphic VOA is V_E8 by [DM].
The dual simple-current action is a faithful C2^n action with trivial
orbifold anomaly, and its fixed VOA is the proposed realization.

Every nonidentity involution must be of E8 type 2B. Indeed the 2A
fixed lattice A1+E7 has double-semion discriminant form (weights 1/4,
3/4), whereas the 2B fixed lattice D8 has the toric-code form (weights
1/2,1,1). Trivial anomaly restricts trivially to each cyclic subgroup.
[GH, Proposition 3.2] gives the two adjoint traces 24 and -8. Thus

    dim (V_E8)_1^(C2^n) = (248 - 8(2^n-1))/2^n = 2^(8-n)-8 >= 0,

forcing n<=5. The exact E8 root enumeration independently gives fixed
root counts 128 and 112 and the two traces. Consequently n=6,...,10
have c_min=16. The first case left open **by this audit** is

    16 <= c_min(D(C2^11)) <= 24.

By [DM, Theorem 2] and holomorphic extension this asks whether either
V_(E8+E8) or V_(D16+) has a faithful anomaly-free C2^11 action. Checking
involution anomalies alone would be insufficient here: the full H3
class, including its type-III part, must vanish.

**Attempted counterexamples / limits.** Positive lattice realizations
cost at least 2n bosons. Totally even lattice orbifolds V_L^+ have
elementary fusion length at most c+2, so n<=c/2+1<=5c/8 for c>=8;
products retain the proposed bound. In the code-VOA construction with
C^perp triply even, n=dim(C^perp), L=2c, and the known bound
dim(C^perp)<=5L/16 gives exactly n<=5c/8. RM(1,4) attains this and has
weight enumerator 1+30 x^8+x^16. Neither this code bound nor the
classification of framed holomorphic VOAs proves the result for an
arbitrary orbifold fixed VOA. No exhaustive anomaly computation for
C2^11 actions at c=16 was completed.

**Decision.** Most promising remaining numerical card, but **not promoted**:
the general lower bound remains an unsupported extension of the code
construction, and the first potentially killing non-frame-preserving
actions have not been cleared. A counterexample could use an existing
holomorphic VOA with an unexamined action; it need not create a new
category or a new holomorphic VOA. `results/voa_bounds.json`.

## B906 — The first central-charge window always realizes a UMTC

**GUESS.** Every nontrivial UMTC C has a unitary strongly rational VOA
realization with 0<c<=8.

**WHY IT MATTERS.** The VOA reconstruction conjecture: if true, it would
solve existence with a uniform edge thermal budget; a counterexample would
force more chiral energy transport than the ordinary anomaly specifies.

**Smallest CASE.** Z(Vec_(C2^n)), and chiral semion, Ising, Fibonacci controls.

**Novelty. COROLLARY (refutation). Validity. REFUTED.** The c=8
exclusion in B905 applies already to D(C2^6), and the two-seed construction
realizes it at c=16. Hence c_min=16>8. This refutes a uniform first
window without making any conjecture about unknown exotic VOAs. The
coarser 248-dimensional faithful-representation argument recorded at the
literature checkpoint was sharpened to the exact involution argument.
`results/voa_bounds.json`.

## B907 — Holomorphic completion at the minimal edge charge

**GUESS.** If c_min(C) is attained and C has a Lagrangian algebra A,
a realizing VOA at that same charge embeds in a holomorphic VOA whose
extension object is A.

**WHY IT MATTERS.** Holomorphic extension and VOA reconstruction: this
would let the search for optimal edges of centers reduce to holomorphic
VOAs without increasing the thermal budget.

**Smallest CASE.** The electric Lagrangian in D(C2).

**Novelty. COROLLARY. Validity. PROVED from [HKL].** Transport A through
Rep(V)=C. A is connected, commutative, separable and has trivial twist.
The extension theorem gives a VOA W containing V with the same conformal
vector. Its modules are the local A-modules, so Rep(W)=C_A^0=Vec.
Therefore W is holomorphic and c(W)=c(V). This proves the card without
any new central-charge argument. The statement does not assert that an
arbitrary UMTC has a VOA, that c_min is attained without a realization,
or that a formal modular-invariant vector determines an algebra.

## B908 — Cyclic boson rank floor for LSM-compatible spin liquids

**GUESS.** If C contains an isotropic cyclic group of invertible anyons
of order m, then r(C)>=m^2; equality forces C to be a twisted cyclic
double Z(Vec_Cm^omega).

**WHY IT MATTERS.** LSM/SET minimal topological order: whenever anomaly
matching supplies such a background-anyon subgroup, this would bound
torus ground-state degeneracy, beyond the standard total-dimension bound.

**Smallest CASE.** m=4; prime m has a simple grading-and-orbit argument.

**Novelty. COROLLARY. Validity. Standard gauging derivation below.**
De-equivariantize Rep(Cm) to a faithful Cm-crossed extension of a UMTC B.
The gauged rank is the finite-gauge average on T^3,

    r(C) = (1/m) sum_(a,b,c in Cm) Z_B(T^3;a,b,c).

An orientation-preserving integral change of the three cycles takes a
cyclic background to (0,0,d), with d=gcd(a,b,c,m). With no spatial
defects, the summand is the trace of d on the torus anyon basis, hence
the number f(d)>=1 of fixed simple labels. Categorical symmetry maps
the vacuum to itself. No H3(Cm,U(1)) phase occurs on such a background:
the classifying map factors through one circle. Thus

    r(C)=(1/m) sum_(d|m) J_3(m/d) f(d) >= m^2,

where J_3(t)=t^3 product_(p|t)(1-p^-3), and f(m)=r(B).
Equality forces r(B)=1 because every summand is at least one and the
zero-background summand occurs. The crossed category is then Vec_Cm^omega,
and its gauging is Z(Vec_Cm^omega). This is the usual gauging path integral
and cyclic-background reduction, not a new LSM theorem. [BBCW, Section
VIII] describes the twisted-sector/mapping-class framework; [DW] gives
the finite-gauge averaging normalization. The torus symmetry action here
is the categorical action, not a freely chosen logical Wilson operator.

The hypothesis is explicit: no claim is made that every microscopic
projective representation automatically supplies an isotropic background
subgroup. Rep(Cm) itself has rank m, and shows why modularity is necessary.
All 166 group records satisfy the floor for their maximal cyclic electric
subgroup; all 78 cyclic twisted doubles attain equality. This corroborates
the corollary and is not a proof of the general gauging formalism.

## B909 — Anyon permutations detect every protected gate

**GUESS.** In a finite-gauge commuting-projector phase, a locality-preserving
logical gate that fixes every anyon type is, up to a phase and operators
trivial on the code, a product of invertible-anyon Wilson loops.

**WHY IT MATTERS.** Protected logical gate classification beyond stabilizer
codes: a failure supplies gates invisible to anyon-label permutations and
shows that modular data cannot classify the protected gate set.

**Smallest CASE.** Doubles of groups with nontrivial soft braided
autoequivalences (Bogomolov-multiplier candidates).

**Novelty. KNOWN (false). Validity. REFUTED in [KB, Sections III–IV].**
The source explicitly constructs a finite-depth circuit, so the categorical
versus physical-gate distinction is resolved in this example. Its group
G_sf has order 128, generators p,q,r1,r2,x,y1,y2 of order two, central
x,y1,y2, commutators [p,q]=[r1,r2]=x, [p,r1]=y1, [p,r2]=y2, and all
remaining listed commutators trivial. The gauged SPT cocycle
(-1)^(n_p cup n_q) is trivial on all commuting-pair tori but gives -1 on
the genus-two flat connection (p,q;r1,r2). The resulting circuit fixes
anyon labels and is trivial on the torus yet nontrivial on genus two;
it acts on junction data rather than as an invertible-anyon Wilson loop.
In the flat-connection basis it is diagonal and is trivial when only one
of the four holonomies is nontrivial. Electric Wilson-loop products are
linear characters of those individual holonomies and thus cannot give
its -1 value on (p,q;r1,r2); central magnetic loops instead shift holonomies.
This is a published circuit construction, not an independently simulated
128-element code. No new protected-gate theorem is claimed.

## B910 — Every finite anyon action has an on-site lift

**GUESS.** Every homomorphism G->Aut_br(C), for finite G and a unitary
center C, is induced by a strictly on-site G symmetry of some
commuting-projector realization after product-state stabilization.

**WHY IT MATTERS.** SET anomaly matching and realizability: this would
eliminate hidden obstructions between anyon symmetry data and a physical
symmetric lattice phase.

**Smallest CASE.** Actions on finite-group doubles with nonzero categorical
symmetry obstruction, as distinct from a freely chosen H3 SPT layer.

**Novelty. KNOWN (false). Validity. REFUTED by [BBCW, XI.N].**
Let K=<r,s | r^10=s^2=1, srs=r^-1> (order 20), and define
rho(r)=r^7, rho(s)=r^5 s. Then rho^2=Ad_s, so it gives an order-two
outer action and a braided anyon action on D(K). Its coherence
obstruction is rho(s)s^-1=r^5, the nontrivial central involution.
Replacing s by the other implementer r^5 s does not change it, since
rho fixes r^5. This is the nonzero H3 obstruction to a categorical
C2 symmetry, so an on-site lift cannot exist. The double is in the
small-group corpus (rank 64). An anomalous fractionalization choice
for an otherwise liftable action would not by itself have refuted this
existential card; the source instead supplies an obstructed action.

## B911 — Symmetric-boundary obstruction has a group-order ceiling

**GUESS.** For any anomaly-free bosonic G-SET whose underlying UMTC is
a center and whose absolute c is zero, |G| identical layers with the
diagonal G action admit a symmetry-preserving gapped boundary.

**WHY IT MATTERS.** Symmetry-enforced gapless edges: this would bound the
stacking cost of removing an edge obstruction even when anyon permutation
and fractionalization are present, beyond ordinary group-cohomology SPTs.

**Smallest CASE.** Electric-magnetic C2 symmetry of the toric code; then
nonabelian doubles with a boundary-permuting action.

**Novelty. RELATED. Validity. REFUTED at |G|=2.** Take C=D(C3) with
the electric–magnetic C2 action rho(e,m)=(m,e). It is anomaly-free:
the center of a unitary TY(C3,chi,tau) realizes its C2 gauging. The
two stacked layers have metric group F3^4 and

    q(e1,m1,e2,m2)=e1 m1+e2 m2,
    rho(e1,m1,e2,m2)=(m1,e1,m2,e2).

Every elementary symmetry-preserving gapped boundary would give an
invariant Lagrangian subgroup. Since 2 is invertible in F3, an invariant
subspace splits into the +/- eigenspaces of rho. The restricted quadratic
forms there are x1^2+x2^2 and its negative. Both are anisotropic over F3,
so no nonzero invariant totally isotropic subspace exists. In particular
there is no invariant Lagrangian plane. Enumeration independently finds
130 planes, 8 Lagrangian planes, and **zero invariant** Lagrangian planes.
This refutes the ceiling for both choices of the underlying C2 SPT layer.

The same argument works for every prime p=3 mod 4 with D(Cp). At four
copies, an invariant isotropic subgroup exists: in each +/- eigenspace
use u=(1,1,1,0), v=(1,-1,0,1) over F3. The script verifies the resulting
four-dimensional Lagrangian subgroup. It does **not** claim a full
four-copy SET boundary without checking equivariant multiplication and
residual SPT data. A layer-permuting symmetry was never substituted for
the diagonal symmetry. Disconnected boundary vacua permuted by G would
amount to symmetry breaking, not an elementary symmetric boundary.
`results/symmetric_boundary.json`.

## B912 — Every condensable algebra has a direct continuous transition

**GUESS.** For every connected etale algebra A in a UMTC C, there exists
a uniformly local 2+1-dimensional bosonic Hamiltonian path from C to C_A^0
with one direct continuous transition, a unitary Lorentz-invariant critical
limit, and no intervening phase.

**WHY IT MATTERS.** Anyon condensation and deconfined criticality: this
would make categorical condensability sufficient for continuous phase
adjacency, rather than only for a gapped interface.

**Smallest CASE.** Electric condensation in D(Cq), including large q,
and non-simple-current condensates in quantum-group categories.

**Novelty. RELATED. Validity. UNRESOLVED; not a tested universal law.**
Known condensation constructions supply a gapped wall and often a path
with a first-order transition. They do not prove existence of the
specified continuous critical point. Conversely, a first-order Potts
transition in one Hamiltonian does not refute this existential statement.
No finite-group, VOA or modular-data computation in this audit determines
the required thermodynamic critical limit. The toric-code electric
transition is a conventional positive control, not a general argument.
No ad hoc simulation is presented as proof. Dropped from promotion for
lack of a sharper categorical prediction with an exact validity test.

## B913 — Nonintegral dimensions force an intrinsic sign problem

**GUESS.** A bosonic topological order with any noninteger simple quantum
dimension has no stoquastic realization.

**WHY IT MATTERS.** Intrinsic nonstoquasticity classification: this would
exclude stoquastic Hamiltonians for every genuinely nonintegral anyon
theory, including nonchiral string-net phases. It would not exclude
all sign-free simulation methods [Sh].

**Smallest CASE.** Doubled Fibonacci, doubled Ising, and exotic centers.

**Novelty. RELATED. Validity. UNRESOLVED.** All twisted finite-group
doubles have integer dimensions |[g]| dim(pi), so they are outside the
noninteger hypothesis; they are not affirmative tests of this implication.
The nonabelian conjecture discussed in [SGR] is broader and fails for
untwisted nonabelian doubles, which have known stoquastic models.

Doubled Fibonacci has unweighted trace (3-sqrt(5))/2, and doubled Ising
has trace(T^2)=5+2sqrt(2), so they fail the spin-permutation test.
Haagerup's trace is (5-sqrt(13))/2 and Asaeda–Haagerup contains only
eight of the sixteen primitive 17th roots, so these centers fail that
test too (with [SGR]'s nonabelian qualifications).

**Important surviving control: extended Haagerup.** Its rank-22 twist
spectrum is exactly four 1-cycles, one 5-cycle and one 13-cycle. Moreover,
all its higher Gauss sums are strictly positive. Both facts are checked
from [GM, Equations (9),(13)] in `results/exotic_controls.json`. To prove
positivity exactly, set g_n=sum S_0a^2 theta_a^n. For gcd(n,65)=1 the
center theorem gives g_n>0. For 5|n but 13 not|n, g_n=g_j+1/5 for a
coprime j=n mod 13. At nonzero multiples of 13, g_n=4/5, and g_65=1.
Thus the two tests used here **cannot settle extended Haagerup**.
Passing these tests does not construct a stoquastic Hamiltonian.

No novel classification or universal nonintegrality obstruction follows.
The precise stoquastic status of the extended Haagerup center is not
settled by this audit. No claim is made that it is a newly identified
open problem. It prevents promoting this card on the basis of the two
tested criteria and easy chiral and small-rank failures alone.

## Specialization audit

Rep(G) with its symmetric braiding and a generic TY fusion category are
not UMTCs. The physical cards do not assign them an RT central charge or
a bulk Hamiltonian directly. Where useful, the table explicitly centers
them: Z(Rep(G))=Z(Vec_G), while Z(TY) is a different bulk construction.
This distinction also applies to the supplied bare fusion rings.

| Card | Rep(G) / centered Rep(G) | D(G), including extreme G | Pointed UMTCs | TY / Z(TY) |
|---|---|---|---|---|
| B901 | Only centered input is in scope; known center theorem | Conclusion known for every G and every twist | c=0 rank-five C5 control remains unresolved for arbitrary CP models | Every unitary TY center passes by the same known theorem |
| B902 | Centered input has a stoquastic model | Untwisted doubles satisfy both premise and conclusion for all G; twisting requires a separate audit | All 66 nontrivial cyclic twists in the tested window fail the premise; this is not a sufficiency proof | Doubled Ising fails premise; products of unitary Ising centers/Witt-trivial Ising factors produce the kill |
| B903 | Z(Rep(G)) tensor its reverse has an untwisted product-gauge model | All untwisted doubles pass | Semion gives the published double-semion counterexample | TY centers cannot be assumed stoquastic from their string-net construction |
| B904 | No direct assertion on a symmetric category | The binary abelian double D(C2^5) already kills the formula | Entire stated scope; lattice c is not always minimal VOA c | Nonpointed centers are outside scope |
| B905 | No direct assertion | Only the untwisted G=C2^n subfamily is in scope; no prediction for sporadic/nonabelian G | Exact binary hyperbolic forms only; all pointed categories are not being conflated | Outside scope except a center braided equivalent to the specified binary double |
| B906 | Extension methods do not give a uniform c bound | D(C2^6) is a categorical counterexample; other group reconstructions need not minimize c | Already refuted inside the pointed class | No general minimal c for TY centers is asserted |
| B907 | Center has a canonical Lagrangian; the VOA antecedent is still necessary | Extension is standard when a realizing VOA is supplied | A Lagrangian subgroup supplies the familiar lattice/simple-current case | Applies conditionally to any realizing VOA of the center |
| B908 | Rep(Cm) has rank m, so dropping modularity is false | Known gauging argument applies; electric cyclic subgroups checked numerically | The order of A is at least m^2: the ordinary isotropic-group bound | Applies to isotropic cyclic subgroups of Z(TY), not to a generic TY fusion ring |
| B909 | Soft symmetry is a property of the center and lattice code | Published order-128 double is the counterexample | Ordinary Abelian protected-gate results do not establish this nonabelian claim | No extension from Pauli gates to all TY centers is claimed |
| B910 | Rep(D10) carries the obstruction that persists in its double | Published order-20 gauge group kills the on-site-lift claim | Some actions lift, but this does not address arbitrary centers | The TY gauging provides a positive electric-magnetic control, not universality |
| B911 | A representation category is not itself the SET bulk | D(C3) with a unitary C2 duality is the exact kill | Failure is already a finite quadratic-space calculation | TY(C3) proves the duality action used in the kill is anomaly-free |
| B912 | Symmetric-category algebras do not specify 2+1D critical dynamics | A subgroup/quotient wall does not determine transition order | A K-matrix and isotropic subgroup do not prove a continuous critical point | TY defect data do not establish a universal Lorentz-invariant transition |
| B913 | All centered representation categories have integral simple dimensions | All twisted double dimensions are integral, so the hypothesis is empty | Hypothesis is empty | Nonsquare TY inputs give important nonintegral center controls, but no universal no-go follows |

For B905 the group specialization is **not** a known finite-group theorem:
it is a constraint on anomaly-free actions on holomorphic VOAs. Conversely,
B908 is dropped precisely because standard gauging identities explain it.

## Exact gauntlet and its limits

All scripts were run with `python` in conda environment `instrMCPdev`.
The arithmetic tests are exact; trigonometric WZW expressions are recorded
symbolically and are not passed off as numerical proof of a new no-go.

| Requested family / operation | Completed work | Limit on the conclusion |
|---|---|---|
| Groups through order about 60 | All 102 abelian isomorphism types of order <=60; selected dihedral, dicyclic, symmetric, alternating, affine, SL(2,3); 153 records in this range | Nonabelian SmallGroups exhaustion was not performed; presentations can duplicate groups |
| Larger groups and extreme behavior | 166 records total, including S5, S6, SL(2,5), PSL(2,7), AGL(1,p) through p=31, Heisenberg orders 125 and 243 | No sporadic character-table computation. The untwisted positivity/permutation argument covers all finite groups, including sporadic and Lie-type groups, but provides no new evidence for a beyond-group implication |
| Rep(G) | Exact conjugacy-class counts for all 166 records; center interpreted correctly | No nonmodular RT central charge was assigned |
| Twisted cyclic doubles | All 78 (n,k) with 1<=n<=12 and 0<=k<n; cocycle equations checked; coprime Gauss sums exactly n; exactly 12 root-cycle spectra, all k=0 | Does not enumerate arbitrary finite-group cocycles |
| Nonabelian twisted doubles | All 128 standard H3(C2^3,U(1)) representatives, all cocycle equations, slant radicals, projective dimensions, twists and Gauss sums | Standard DW/projective-character formulas are cited inputs, not reconstructed quasi-Hopf associators |
| Twisted binary outcomes | 64 pointed rank-64 and 64 nonpointed rank-22 records; 22 pointed and 42 nonpointed records pass the spin test | Passing a necessary condition is never counted as a stoquastic construction |
| Fun(G/H) | 1,851 selected electric-wall records with exact child ranks; all-H structural conclusion gives D(H) | Not a claim that every subgroup of every nonabelian group was enumerated |
| C[N] | Explicit Q8/Z(Q8), Q8^2/diagonal-C2 multiplication tables and child ranks; all-k diagonal quotient root-count formula | No arbitrary cocycle is silently assumed to descend to a quotient |
| (Vec_G)^H walls | Morita center is D(G semidirect H); for conjugation it is D(G) tensor D(H) | The nonmodular wall itself is not assigned a chiral edge charge, and its full fusion coefficients were not reconstructed |
| Products | Complete Ising/double spin convolution; root-cycle failure repaired for every k>=5 while tau8 stays zero | A test of known obstruction criteria, not a full physical Hamiltonian search |
| Fiber products | F_k=C3^k semidirect C2 for k=1..4 computed directly; all-k rank (9^k+7)/2 and order 2·3^k; evaluations through k=100 | Formula-based high powers are distinguished from explicit group tables |
| Haagerup | Published order-39 twists; exact irrational trace with polynomial t^2-5t+3 | No VOA or F-symbol reconstruction |
| Extended Haagerup | All 65 weighted Gauss sums checked through exact polynomial identities; twist cycle decomposition 1^4,5,13 | Passing both tests leaves the stoquastic question unresolved here |
| Asaeda–Haagerup | Published primitive-17 spectrum has eight roots and omits eight, excluding a root-cycle spectrum | Only the needed twist sector was transcribed; no full modular matrix reconstruction |
| Near-groups | All existing unitary centers are covered by the center theorem for B901; TY(C3) explicitly used for B911 | No general new stoquastic, VOA-minimality, or transition conclusion; no nonexistent near-group categorification assumed |
| Quantum groups / chiral controls | SU(2)_k, k=1..16 exact dimension/twist expressions; semion, Ising, Fibonacci and E8 distinction | Their known chiral obstructions are background, not cards |
| Bare rings / bare modular data | The supplied rank<=7 ring canon was inspected for scope and deliberately not used to invent twists, VOAs, or Hamiltonians | All two new refutations use realized categories, so no ring-only or spurious-modular-data countermodel is claimed |

For every untwisted finite group, including groups too large to enumerate,

    tau_n(D(G))=|G|·#{g in G:g^n=1}>0.

The torus action permutes simultaneous-conjugacy classes of commuting
pairs. Thus its twists have a root-cycle spectrum, and Kitaev's gauge
Hamiltonian supplies a stoquastic realization. The scripts independently
reconstruct these permutations; representative ranks are

| G | Group order | rank Rep(G) | rank D(G) |
|---|---:|---:|---:|
| S3 | 6 | 3 | 8 |
| A4 | 12 | 4 | 14 |
| S4 | 24 | 5 | 21 |
| SL(2,3) | 24 | 7 | 42 |
| A5 | 60 | 5 | 22 |
| S5 | 120 | 7 | 39 |
| PSL(2,7) | 168 | 6 | 32 |
| S6 | 720 | 11 | 92 |
| AGL(1,31) | 930 | 31 | 932 |

These group identities do not turn the four unresolved cards into
validated universal physical laws.

## Stage 4: significance and qualification

1. **B905** is the best remaining candidate: an exact minimal-charge law,
   an all-n construction, exact minima through n=10, and a concrete
   c=16 orbifold question at n=11. Its untested non-code realizations
   prevent promotion. Most likely killing route: find an anomaly-free
   C2^11 action on V_(D16+) or V_(E8+E8) without an invariant frame that
   reduces the question to the known triply-even code bound.
2. **B901** would matter greatly, but its existing-model evidence is
   entirely explained by the known center theorem. There is no new
   bridge from commuting projectors to the higher charges.
3. **B913** would matter for stoquastic classification, but even the
   extended Haagerup control is not settled by the tested criteria.
   No new structural mechanism was found.
4. **B912** is significant but too existential for the exact-data
   gauntlet to adjudicate; no sound counterexample or proof was found.

**No `FLAGSHIP.tex` is written.** The new exact counterexamples B902 and
B911 are retained as failed-card results. Their corrections are not
promoted as fresh flagships: B902 separates already published obstructions,
and B911's quadratic-space mechanism is standard Witt theory.

The word "new" here refers to certificates constructed in this search.
Neither counterexample is asserted to have publication priority. This
audit supplies no theorem solving the full commuting-projector/boundary
conjecture, no universal VOA reconstruction theorem, no general simulation
hardness theorem, and no exhaustive search over all unitary categories.

## Literature references and inspected scope

- **[SGR]** A. Smith, O. Golan, Z. Ringel, *Intrinsic sign problems in
  topological quantum field theories*, [arXiv:2005.05343](https://arxiv.org/abs/2005.05343),
  especially Sections VII–VIII and Appendix A. Full text saved.
- **[Sh]** L. Shackleton, *Twisted quantum doubles are sign problem-free*,
  [arXiv:2509.03708v2](https://arxiv.org/abs/2509.03708), revised March 2026.
  Abstract, Sections II–IV and discussion inspected; full text saved.
- **[S25]** D. Seo, M. You, H.-C. Kim, G. Y. Cho, *Most two-dimensional
  bosonic topological orders forbid sign-problem-free quantum Monte Carlo:
  Nonpositive Gauss sum as an indicator*, [arXiv:2503.21925](https://arxiv.org/abs/2503.21925).
  Equations (2)–(6), supplementary Sections V–VI inspected. Its hypotheses
  concern stoquasticity despite the broad terminology in its title.
- **[KS]** A. Kapustin, L. Spodyneiko, *Thermal Hall conductance and a
  relative topological invariant of gapped two-dimensional systems*,
  [arXiv:1905.06488](https://arxiv.org/abs/1905.06488). Abstract and no-go
  scope inspected; PDF saved.
- **[K]** J. Kaidi, Z. Komargodski, K. Ohmori, S. Seifnashri, S.-H. Shao,
  *Higher central charges and topological boundaries in 2+1-dimensional
  TQFTs*, [arXiv:2107.13091](https://arxiv.org/abs/2107.13091). Abstract,
  theorem scope, and citation chain from [S25]; PDF saved.
- **[NSWZ]** S.-H. Ng, E. Rowell, Y. Wang, Q. Zhang, *Higher central charges
  and Witt groups*, [arXiv:2002.03570](https://arxiv.org/abs/2002.03570).
  Used with the earlier Ng–Schopieray–Wang higher-Gauss-sum center theorem.
  This is background, not a new result of this search.
- **[DMNO]** A. Davydov, M. Müger, D. Nikshych, V. Ostrik, *The Witt group
  of non-degenerate braided fusion categories*, [arXiv:1009.2117](https://arxiv.org/abs/1009.2117),
  Section 6.4(3), Ising classes of order sixteen. Full text inspected.
- **[LS]** C.-H. Lam, H. Shimakura, *Quadratic spaces and holomorphic framed
  vertex operator algebras of central charge 24*, [arXiv:1010.5303](https://arxiv.org/abs/1010.5303),
  Proposition 3.1, Lemma 3.3 and the simple-current extensions in Section 4.
- **[DM]** C. Dong, G. Mason, *Holomorphic Vertex Operator Algebras of Small
  Central Charges*, [arXiv:math/0203005](https://arxiv.org/abs/math/0203005),
  Theorems 1–2. These classify holomorphic c=8 and c=16 VOAs.
- **[GH]** R. Griess, G. Höhn, *Virasoro frames and their stabilizers for the
  E8 lattice type vertex operator algebra*, [arXiv:math/0101054](https://arxiv.org/abs/math/0101054),
  Propositions 3.2 and 3.5. The involution characters, not an assumed
  framing of an arbitrary VOA, are used in the c=8 exclusion.
- **[BM]** K. Betsumiya, A. Munemasa, *On triply even binary codes*,
  [arXiv:1012.4134](https://arxiv.org/abs/1012.4134), Remark 13 and Examples
  11–12. **[Ku]** S. Kurz, *Divisible Codes*, [arXiv:2112.11763](https://arxiv.org/abs/2112.11763),
  Section 13 states dim<=5L/16 and cites X. Liu, *Binary Divisible Codes
  of Maximum Dimension* (2010). Ward/Liu originals were citation-chased,
  not downloaded or independently reproved.
- **[HKL]** Y.-Z. Huang, A. Kirillov Jr., J. Lepowsky, *Braided tensor
  categories and extensions of vertex operator algebras*,
  [arXiv:1406.3420](https://arxiv.org/abs/1406.3420), Theorems 3.2–3.6.
- **[EG]** D. Evans, T. Gannon, *Reconstruction and Local Extensions for
  Twisted Group Doubles, and Permutation Orbifolds*,
  [arXiv:1804.11145](https://arxiv.org/abs/1804.11145), Theorems 3–4.
  Arbitrary-group conformal-net reconstruction and solvable-group VOA
  reconstruction are distinguished; no universal optimal c follows.
- **[AG]** Liang Wang, Zhenghan Wang, *In and around Abelian anyon models*,
  [arXiv:2004.12048](https://arxiv.org/abs/2004.12048), Sections 5–6,
  minimal genus and nonlattice realizations.
- **[KB]** R. Kobayashi, M. Barkeshli, *Soft symmetries of topological orders*,
  [arXiv:2501.03314v4](https://arxiv.org/abs/2501.03314), Sections III–IV,
  equations (32)–(36) and the genus-two circuit evaluation.
- **[BBCW]** M. Barkeshli, P. Bonderson, M. Cheng, Z. Wang, *Symmetry,
  Defects, and Gauging of Topological Phases*,
  [arXiv:1410.4540](https://arxiv.org/abs/1410.4540), Sections VIII and XI.N.
- **[BJLP]** M. Bischoff, C. Jones, Y.-M. Lu, D. Penneys, *Spontaneous symmetry
  breaking from anyon condensation*, [arXiv:1811.00434](https://arxiv.org/abs/1811.00434),
  Theorem C, Sections 3 and 5. It does not assert continuous criticality.
- **[GM]** T. Gannon, S. Morrison, *Modular data for the extended Haagerup
  subfactor*, [arXiv:1606.07165](https://arxiv.org/abs/1606.07165), Equations
  (9),(13) and Section 10's discussion of character candidates. A character
  candidate is not a VOA realization.
- **[HG]** D. Evans, T. Gannon, *The exoticness and realisability of twisted
  Haagerup-Izumi modular data*, [arXiv:1006.1326](https://arxiv.org/abs/1006.1326),
  Equation (2.5a). **[AH]** P. Grossman, M. Izumi, *Drinfeld centers of fusion
  categories arising from generalized Haagerup subfactors*,
  [arXiv:1501.07679](https://arxiv.org/abs/1501.07679), Example 5.5 / Figure 5.
- **[DW]** R. Dijkgraaf, E. Witten, *Topological gauge theories and group
  cohomology*, CMP 129 (1990), 393–429, DOI 10.1007/BF02096988.
  Standard background formula, not a newly downloaded primary source.

Saved extra sources include arXiv:2508.08376 on specific continuous
transitions and arXiv:2606.20472. The latter discusses mixed-state chirality
and commuting-projector examples with gapped boundaries; it is not taken
as a counterexample to the intrinsic two-dimensional CP/boundary conjecture.
