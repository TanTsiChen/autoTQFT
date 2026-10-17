# Round 6, thread B: generalized symmetry in 1+1 dimensions

**No flagship qualifies. Search unresolved.** Seventeen distinct cards:
**17 REFUTED, 0 KNOWN, 0 TRIVIAL, 0 SURVIVES.** F09 was the strongest spectral
candidate: it passes the circle and an infinite WZW family, but an existing
holomorphic orbifold construction defeats it. No new conjecture or category
is claimed. `FLAGSHIP.tex` records the qualification decision and the strongest
exclusions, rather than presenting a false survivor.

The 116 card formulations present in the six supplied ledgers, both later
refutations, A419's decision record, and the budget exemplar were inspected.
The old probe, entropy, process-cost, and rank–dimension statements are not
redrawn. The named anomaly/LSM and charged-operator results in the brief are
background. A failed guess does not make its counterexample new.

## Conventions and evidence grades

C is a unitary fusion category. A phase is an indecomposable finite semisimple
C-module category M, with v(M)=rank(M) thermodynamic vacua; v_min(C)=min_M v(M).
Finite-chain exponentially split levels are not the definition. Anomaly means
absence of a fiber functor. Phases have fixed symmetry labels and are counted
up to C-module equivalence, not bulk or symmetry autoequivalence.

CFTs are bosonic, unitary, compact, with a unique vacuum and c_L=c_R=c; c is
**not** their sum. Defect types realize the stated symmetry faithfully.
c_min(C) is the infimum over such realizations. Delta=h+hbar. Delta_ch is the
lightest charged local Virasoro primary under the stated invertible subgroup;
Delta_g is the bottom of the spatially g-twisted Hilbert space, without an
invariant-state projection. Scalar gaps additionally require h=hbar. Cardy
counts preserve the specified full rational chiral algebra.

`results/cards.json` binds each verdict to exact data and construction inputs.
Arithmetic does not construct general F symbols, VOAs, or thermodynamic limits.
ADE realizability, the Potts first-order solution, and holomorphic orbifold
existence are cited inputs. The 115 supplied N-only rings are not categorical
evidence. “Smallest case” means smallest drawn, not globally minimal.

## F01 — Anomaly order is a vacuum ceiling — REFUTED

**GUESS.** v_min(Vec_G^omega)<=ord([omega]).

**Smallest case / equality.** For C_n with cocycle parameter t,
v_min=n/gcd(n,t)=ord(t). All such parameters are checked through n=60.

**Cheap exact test.** On G=C2^4, use
omega(a,b,c)=(-1)^(a_x1 b_y1 c_y1+a_x2 b_y2 c_y2), of order two.
Its restriction to H is trivial exactly when q|H=0, where
q=x_1 y_1+x_2 y_2. Enumerating all 67 subspaces gives largest admissible
|H|=4, hence v_min=16/4=4>2.

**Verdict.** REFUTED by a realized category. On C2^(2m), the same hyperbolic
form has maximum totally singular dimension m, so v_min=2^m, attained by
x=0. No finite ceiling depending only on anomaly order exists. This positive
formula follows from standard module classification and Witt index; it is not
a new flagship.

Evidence: `pointed_phases.json`, `cyclic_anomalies.json`; [O, EGNO, TW].

## F02 — The SymTFT alone fixes minimum vacuum degeneracy — REFUTED

**GUESS.** Braided-equivalent centers imply equal v_min.

**Smallest case.** Dualize Vec_C4 at H=C2. Its dual is
Vec_(C2^2)^omega with omega(a,b,c)=(-1)^(a_x b_y c_y).

**Cheap exact test.** The extension multiplication
(y,h)(z,k)=(y+z,h+k+yz) identifies with C4 addition by y+2h.
Fourier duality on H gives the displayed associator. Phase rank lists are
(1,2,4) and (2,2,4): the centers agree, but minima are 1 and 2.

**Verdict.** REFUTED. At arbitrary m, Vec_(C4^m) and hyperbolically twisted
Vec_(C2^(2m)) have minima 1 and 2^m. Independent enumeration at m=1,2,3
gives equal **total** phase counts 3,22,486 on both sides. Morita equivalence
transports module categories without preserving their linear-category ranks.
A chosen symmetry boundary must accompany the bulk.

Evidence: `pointed_phases.json`, `morita_phase_counts.json`; [N, O, EGNO].

## F03 — Independent stacking multiplies minimum vacuum counts — REFUTED

**GUESS.** v_min(C tensor D)=v_min(C)v_min(D).

**Smallest case / exact test.** Two anomalous C2 factors each have minimum
two. Their full product symmetry has restriction function q(a,b)=a+b.
The diagonal subgroup is anomaly-free, giving two vacua, while the nonzero
total class excludes one. Thus 2<4.

**Verdict.** REFUTED. For k independent copies the parity kernel gives
v_min=2, versus the guessed 2^k. In the different group obtained by the
diagonal fiber product, pullback gives k omega, with minima 2 for odd k and
1 for even k. General background bounds are only max(v_min(C),v_min(D))
<=v_min(C tensor D)<=v_min(C)v_min(D). F01's hyperbolic products attain the
upper bound, so this failure does not replace multiplication by a universal max.

Evidence: `products_fibers.json`; all-k proofs in `FLAGSHIP.tex`; [O, EGNO].

## F04 — A defect dimension is a lower bound on vacua — REFUTED

**GUESS.** An anomalous C has v_min(C)>=max_X FPdim(X).

**Smallest test.** Fib passes with v_min=2>phi. The first drawn failure is
Fib tensor Rep(S3).

**Cheap exact test.** Use the regular Fib module and the forgetful functor
of Rep(S3). The action of tau tensor the standard representation on two
vacua is [[0,2],[2,2]], with Perron eigenvalue 2phi=1+sqrt(5)>2.
Restriction to Fib excludes a one-vacuum module, so the minimum is exactly two.

**Verdict.** REFUTED. Matrix size does not bound its Perron eigenvalue.
Hook-formula character degrees of S_n are checked through n=20. Extraspecial
groups of order p^(2m+1) have degree p^m, giving the same two-vacuum construction
with largest dimension p^m phi, unbounded in m. This is a classical spectator
obstruction, not a new character-theory result.

Evidence: `cards.json`, `group_extremes.json`; [EGNO].

## F05 — Dimension-field degree is the exact vacuum floor — REFUTED

**GUESS.** v_min(C)=[Q(FPdim X : X simple):Q] for anomalous C.

**Smallest case / equality.** Fib has degree two and minimum two.

**Cheap exact test.** Ising has degree two. A module has a permutation P for
psi and a symmetric nonnegative integer S for sigma, with P^2=I, PS=S,
S^2=I+P. For ranks one and two, entries of S are 0 or 1 because its operator
norm is sqrt(2). Exhaustive enumeration finds no solution. The regular A3
module exists, giving v_min=3.

**Verdict.** REFUTED. For prime TY(C_p), a stronger background calculation
gives v_min=p+1 despite field degree two: two orbit sizes s,t and integer
edge multiplicity b satisfy p=b^2 st, forcing {s,t}={1,p}; the regular
module attains the bound. This standard nimrep consequence is not a separate card.

Evidence: `ade_ty.json`, including 18 primes p<=61; [TY, TW, EGNO].

## F06 — Vacuum cost forces logarithmic central charge — REFUTED

**GUESS.** c >= (1/2) log_2(v_min(C)) for a faithful anomalous symmetry.

**Smallest equality.** A c=1 circle with primitive anomalous C4 has v_min=4.

**Cheap exact test.** Set Delta_(m,w)=(m^2/R^2+w^2 R^2)/2 and let
g V_(m,w)=exp(2 pi i(m+w)/N)V_(m,w). The action is faithful. Its twisted
spins lie in 1/N^2+(1/N)Z, identifying the primitive cyclic anomaly.
Pointed-module classification gives v_min=N. At N=5, 2^(2c)=4<5.

**Verdict.** REFUTED. At fixed c=1, v_min is unbounded. No lower bound on c
diverging with v_min alone can hold here. This does not redraw the known
anomalous-cyclic central-charge bounds.

Evidence: `cft.json`, `cyclic_anomalies.json`; [DMS, LS, TW].

## F07 — An anomalous twisted ground state has a central-charge ceiling — REFUTED

**GUESS.** Delta_g<=c/4 for the generator of anomalous C2.

**Smallest equality.** F06's N=2 circle at R=1: c=1, Delta_g=1/4.

**Cheap exact test.** Twisted m,w lie in Z+1/2, so
Delta_g=(R^2+R^(-2))/8. At R=2, Delta_g=17/32>1/4; the charged gap is 1/8.

**Verdict.** REFUTED. R->infinity makes Delta_g unbounded with **both C and c
fixed**. The charged gap tends to zero. Fractional-spin selection rules
therefore do not supply this upper bound, but a coupled charged/twisted
constraint is not excluded by this example alone.

Evidence: `cft.json`, 105 rational-radius/cyclic records; [DMS, LS].

## F08 — Anomaly forces a relevant charged scalar — REFUTED

**GUESS.** Every faithful anomalous finite symmetry has a charged scalar
primary with Delta<2.

**Smallest drawn failure.** The diagonal E8_1 CFT at c=8, with the order-two
root shift g=exp(2 pi i p_L dot alpha/2), acting on the left only.

**Cheap exact test.** Generate the 240 E8 roots in doubled integer coordinates:
112 have p dot alpha odd. Charged currents have weights (1,0); multiplying
by a right current produces a charged scalar at Delta=2. All left/right
weights are nonnegative integers, excluding any nontrivial scalar below two.
The twist spin is (alpha/2)^2/2=1/4, the nonzero C2 anomaly.

**Verdict.** REFUTED, with the first charged scalar exactly marginal. Charged
operator bounds do not automatically produce relevant scalar perturbations.
This left-only action is internal and unitary, not spatial or antiunitary.

Evidence: `cft.json`, E8; [DMS, LS].

## F09 — A linear order/disorder spectral budget — REFUTED

**GUESS.** For faithful C_N with primitive anomaly,
Delta_ch Delta_g <= c/(2N^2).

**Smallest equality / initial tests.** On F06's circles the product is
(1+min(R^4,R^(-4)))/(4N^2), equal to the proposed bound at R=1.
For the anomalous center of SU(2)_k, k odd,
Delta_ch=3/[2(k+2)], Delta_g=(k^2+4k+1)/[8(k+2)], c=3k/(k+2).
The comparison reduces to k^2>=1, with equality at k=1. Levels 1–101 are checked.

**Killing test.** Let V be a holomorphic c=32 VOA with V_1=0, from the standard
minus-one orbifold of a rootless even unimodular rank-32 lattice such as BW32.
In the full CFT V^3 tensor conjugate(V^3), cyclically permute the three left
factors only. Then

    c=96, N=3, Delta_ch=2, Delta_g=32/9,
    N^2 Delta_g=32=2 mod 3,
    Delta_ch Delta_g=64/9 > 16/3=c/(2N^2).

Stress-tensor differences are charged weight-two Virasoro primaries; there
are no weight-one states. The permutation vacuum formula
h_g=(c_seed/24)(N-1/N) gives the twisted ground with right vacuum. The anomaly
is primitive, not an anomaly-free permutation example.

**Verdict.** REFUTED using existing construction theorems. The script verifies
weights and arithmetic, **not** BW32, the orbifold VOA, or twisted intertwining
operators. `FLAGSHIP.tex` details these dependencies. Fresh full texts were
inaccessible, so references are theorem/construction inputs rather than a
novelty certificate. No sharp replacement coefficient is proposed.

Evidence: `cft.json`, `cards.json`; [CS, FLM, EMS, BDM].

## F10 — Anomalous self-duality forces a continuous transition — REFUTED

**GUESS.** Exact anomalous Kramers–Wannier self-duality cannot occur at gapped
first-order coexistence.

**Smallest drawn failure.** The self-dual ferromagnetic five-state Potts
chain. The exact q>4 Potts solution is first order [Baxter].

**Cheap exact test.** Five ordered vacua and one disordered vacuum carry the
regular TY(C5) action. C5 permutes the former and fixes the latter. The duality
matrix joins the disordered vacuum to each ordered one; its square equals
the sum of the five group permutations. Its dimension sqrt(5) forbids a fiber
functor. Six vacua attain the prime-TY minimum p+1.

**Verdict.** REFUTED. The matrix verifies the vacuum action; the exact
thermodynamic solution and lattice defects are cited inputs, not inferred
from finite-size numerics. Translation can accompany lattice duality fusion;
the stated TY action is on thermodynamic vacua.

Evidence: `ade_ty.json`, p=5; [Baxter, AFM, TY].

## F11 — Gaugeability automatically gives internal self-duality — REFUTED

**GUESS.** A gaugeable finite G makes a CFT equivalent to its G-orbifold.

**Smallest equality.** A circle shift C_N sends R to R/N; equivalence up to
T-duality occurs at R^2=N.

**Cheap exact test.** Gauge the anomaly-free half-period shift at R=1.
The original lowest nonidentity dimension is 1/2; its R=1/2 orbifold has 1/8.
Their spectra are inequivalent.

**Verdict.** REFUTED. A gauging interface to another theory is not automatically
an internal duality. Group and anomaly data do not fix the required moduli.

Evidence: `cft.json`, shift_orbifold; [DMS, BT, AFM].

## F12 — Large duality dimension forces exponentially light order fields — REFUTED

**GUESS.** TY(A) symmetry forces Delta_ch<=1/(2|A|), with charge under A.

**Smallest equality / failure.** Two Ising factors attain 1/8; three fail.

**Cheap exact test.** In Ising^k, A=C2^k is generated by psi_i and
X=sigma_1 tensor ... tensor sigma_k obeys X^2=sum_a a and aX=X. These objects
form an actual TY subcategory. A spin field in one factor gives the minimum
charged dimension 1/8. At k=3, |A|=8 and 1/8>1/16.

**Verdict.** REFUTED. The violation factor is 2^(k-2) for every k. Odd k are
anomalous because d_X=2^(k/2) is irrational. This is a categorical all-k tensor
construction, not an extrapolation of small spectra.

Evidence: `cft.json`, Ising_tensor_powers, k<=30; [DMS, TY, AFM].

## F13 — Fixed symmetry and c bound invariant Cardy states — REFUTED

**GUESS.** A finite f(C,c) uniformly bounds elementary C-invariant Cardy boundaries.

**Smallest growing family / exact test.** In Ising tensor U(1)_(2N), c=3/2,
let C=Vec_C2 act by Ising spin flip and trivially on the circle. The free
Ising Cardy label sigma is fixed. Each circle label a gives an invariant
elementary boundary (sigma,a): exactly 2N of the 6N product Cardy boundaries.
The trial ceiling rank Z(Vec_C2)=4 is equality at N=2, and fails with six at N=3.

**Verdict.** REFUTED for every finite f(C,3/2), by arbitrary N. This is a CFT
boundary count, not Lagrangian algebras of a fixed bulk. The symmetry is
anomaly-free; no anomalous elementary symmetric boundary is asserted.
Equivariant structure choices are not counted separately.

Evidence: `cft.json`, invariant_Cardy_boundaries; [Cardy, DMS].

## F14 — A primitive anomaly picks a unique least-broken phase — REFUTED

**GUESS.** An anomaly of maximal possible cohomological order has exactly
one phase attaining v_min.

**Smallest equality.** Primitive Vec_Cp admits only H=1, hence a unique phase.

**Cheap exact test.** The hyperbolic C2^2 anomaly has order two, the maximum
in its H^3. Its two isotropic axes give distinct rank-two modules, and H=1
gives rank four. Thus two phases attain the minimum.

**Verdict.** REFUTED. In 2m coordinates the number of minimizers is
2^[m(m-1)/2] * 2 * product_(i=1)^(m-1)(2^i+1), giving 2,12,240.
Normalizer action on cochains is accounted for: its slant cocycle equals
delta(i^(sum g_x a_y)), so it acts trivially on H^2. Counting symmetry labels
up to automorphisms would be a different question.

Evidence: `pointed_phases.json`; proof in `FLAGSHIP.tex`; [O, EGNO].

## F15 — Integral symmetry imposes vacuum divisibility — REFUTED

**GUESS.** Every phase of integral C satisfies v(M)|FPdim(C).

**Smallest equality.** The regular Vec_G phase has |G| vacua and dimension |G|.

**Cheap exact test.** Rep(D8) has five conjugacy classes, so its regular
module has five vacua, whereas FPdim=8. For an anomalous witness, tensor with
anomalous Vec_C2: the indecomposable product phase has ten vacua in dimension 16.

**Verdict.** REFUTED by group-theoretical categories. At arbitrary k, 10^k
still does not divide 16^k. Pointed phase ranks are subgroup indices;
representation-category phase ranks are not.

Evidence: `group_corpus.json`, `cards.json`; [O, EGNO].

## F16 — Minimal c guarantees symmetry-protected stability — REFUTED

**GUESS.** A CFT attaining c_min(C) for anomalous C has no relevant invariant scalar.

**Smallest drawn case.** Fib in tricritical Ising M(4,5), with c_min=7/10.
Unitary c<1 classification and the complete Ising defect category exclude
smaller c: the only positive possibility below 7/10 is Ising, with no Fib line.

**Cheap exact test.** tau=(1,3) has tau^2=1+tau and d_tau=phi. The scalar
sigma-prime=(2,1) has h=hbar=7/16, Delta=7/8<2. Its defect eigenvalue
S_(tau,sigma-prime)/S_(1,sigma-prime)=phi, so it is Fib-invariant.
The fusion and radical identity are checked exactly.

**Verdict.** REFUTED at an attained minimum. Translation or other microscopic
constraints can exclude perturbations allowed by the category; those are extra
inputs. No new c-minimum theorem or RG endpoint is claimed.

Evidence: `cft.json`; [FQS, DMS, CLSSWY].

## F17 — Coprime vacuum counts diagnose anomaly freedom — REFUTED

**GUESS.** Two phases with relatively prime vacuum counts imply a fiber functor.

**Smallest failure / exact test.** SU(2)_4 has dimensions
(1,sqrt(3),2,sqrt(3),1), excluding a fiber functor. The realized A5 and D4
modules have ranks five and four. Their adjacency matrices generate
nonnegative integral nimreps by N_(j+1)=A N_j-N_(j-1), with N_5=0; every
fusion product is checked. Yet gcd(5,4)=1.

**Verdict.** REFUTED. No integer greater than one divides every phase rank
of this anomalous category. Two existing phases do not determine the transition
in a chosen Hamiltonian.

Evidence: `ade_ty.json`; [KO, O, TW].

## Group-double gauntlet and coverage

**No card earns a gauntlet pass: there are no survivors.** Untwisted Rep(G),
D(G), and (Vec_G)^H have rank-one modules from Hopf forgetful functors for
every finite G and conjugation subgroup H. This addresses vacuum assertions,
not c_min or gaps of an unspecified CFT. Arbitrary twisted nonabelian inputs
do not inherit this certificate.

| Family / operation | Exact coverage | Analytic scope / limitation |
|---|---|---|
| Abelian, order <=60 | All 102 types | Exact group tables and centralizer counts |
| Dihedral / dicyclic | 28 / 14 | Dih(n), 3<=n<=30; Dic(n), 2<=n<=15 |
| Split metacyclic | 134 presentations | Duplicates retained |
| S_n, A5, matrix groups | S2–S6; A4,A5; SL(2,3), PSL(2,7) | Rep/double ranks; S_n degrees via hooks through n=20 |
| AGL(1,q) | q=2,3,4,5,7,8,9,11,13,16,17 | Prime and extension fields, natural point stabilizers |
| Extraspecial | Seven presentations, orders 8,27,32,125,243 | All-p,m degrees give F04's unbounded obstruction |
| ALL groups of order <=60 | **Not exhausted** | No GAP/SmallGroups; 305 presentations are not a census |
| Sporadic / Lie extremes | M11 degree squared sum 7920; PSL(2,7) constructed | All-group Hopf witnesses cover untwisted minima; no complete character-table reconstruction |
| Twisted cyclic | All 1,829 (n,t), 2<=n<=60 | Every subgroup restriction condition; not full double F/R data |
| Noncyclic twists | C2^(2m), m=1,2,3 | All subspaces, cocycles, normalizer slants; arbitrary nonabelian H^3 **not enumerated** |
| Fun(G/H) | 144 subgroup records in nine groups | Child D(H), cost [G:H], Hopf rank-one modules |
| C[N] | 36 normal subgroups | Child D(G/N), cost |N| |
| Sequential electric/magnetic | 393 admissible H,N pairs | N normal in H; child D(H/N), cost [G:H]|N| |
| (Vec_G)^H | 160 wall records | H-conjugacy orbit and stabilizer class counts; not full wall fusion |
| Doubly transitive walls | S_n/S_(n-1) through n=6 and all 11 affine actions | Coset-action rank two; no C15-style multiplicity inference |
| Products to arbitrary k | F01,F03,F04,F12,F15 | Symbolic formulas, not finite-prefix extrapolation |
| Shared-coordinate fibers | Pullback of k hyperbolic anomalies | Independent minimum 2^k becomes 2; ratio 2^(1-k)->0 |
| Diagonal C2 fibers | Pullback of k type-I anomalies | Minimum alternates 2,1 with parity |
| Untwisted group fiber products | All finite-group fiber products | Hopf witnesses persist at every power |
| Conformal / ADE corpus | 47 ADE modules, 18 prime TY actions, 10 minimal models, 51 odd WZW spectra | Exact actions/weights; categorical existence cited |
| Orbifolds / chains | Circle shifts, c=32 seed plus 3-cycle twist, Potts and Ising TY | VOA existence and Potts thermodynamic solution are cited inputs |
| Haagerup, extended Haagerup, Asaeda–Haagerup, general near-groups | **Not tested for module minima or CFT spectra** | Dimension-only fixtures would not test these cards |
| Rank-1–7 N-only rings | Not promoted to physical evidence | No nimrep categorification or F-symbol solver |

All constructed group tables of order <=60 receive exhaustive associativity
checks. Larger tables use standard constructors. `morita_phase_counts.json`
separately includes C4^3. The group rows do not certify any universal CFT bound.

## Literature and novelty limits

Fresh anomaly/vacuum and charged/twisted-gap searches, and retrieval of the
holomorphic-orbifold source, were attempted. arXiv, its API, and Google failed
DNS. The in-app browser is unavailable; Chrome's connector rejected the
authentication method. Native Chrome opened a tab, but concurrent-user
interruptions prevented the searches; no search results were read. Supplied
records/reference lists were inspected. These citations are standard theorem
inputs, **not freshly read full texts**. Novelty and current open-problem status
are not certified. See `results/literature_access.json`.

- [O] Ostrik, *Module categories, weak Hopf algebras and modular invariants*, [math/0111139](https://arxiv.org/abs/math/0111139).
- [EGNO] Etingof–Gelaki–Nikshych–Ostrik, *Tensor Categories* (2015).
- [N] Naidu, *Categorical Morita equivalence for group-theoretical categories*, Communications in Algebra 35 (2007).
- [TW] Thorngren–Wang, *Fusion category symmetry I: Anomaly in-flow and gapped phases*, [1912.02817](https://arxiv.org/abs/1912.02817). Background only.
- [TY] Tambara–Yamagami, *Tensor categories with fusion rules of self-duality for finite abelian groups*, J. Algebra 209 (1998).
- [KO] Kirillov–Ostrik, *On a q-analogue of the McKay correspondence and the ADE classification of sl2 conformal field theories*, [math/0101219](https://arxiv.org/abs/math/0101219).
- [DMS] Di Francesco–Mathieu–Senechal, *Conformal Field Theory* (1997).
- [FQS] Friedan–Qiu–Shenker, *Conformal invariance, unitarity, and critical exponents in two dimensions*, PRL 52 (1984), 1575.
- [CLSSWY] Chang–Lin–Shao–Wang–Yin, *Topological Defect Lines and Renormalization Group Flows in Two Dimensions*, [1802.04445](https://arxiv.org/abs/1802.04445). Background only.
- [LS] Lin–Shao, *Anomalies and Bounds on Charged Operators*, [1904.04833](https://arxiv.org/abs/1904.04833). Background, not a redrawn bound.
- [BT] Bhardwaj–Tachikawa, *On finite symmetries and their gauging in two dimensions*, [1704.02330](https://arxiv.org/abs/1704.02330).
- [AFM] Aasen–Fendley–Mong, *Topological Defects on the Lattice: Dualities and Degeneracies*, Phys. Rev. B 104 (2021), 064414.
- [Baxter] Baxter, *Exactly Solved Models in Statistical Mechanics* (1982).
- [Cardy] Cardy, *Boundary Conditions, Fusion Rules and the Verlinde Formula*, Nucl. Phys. B 324 (1989), 581–596.
- [CS] Conway–Sloane, *Sphere Packings, Lattices and Groups*, Barnes–Wall construction.
- [FLM] Frenkel–Lepowsky–Meurman, *Vertex Operator Algebras and the Monster* (1988), lattice orbifolds.
- [EMS] van Ekeren–Möller–Scheithauer, *Construction and classification of holomorphic vertex operator algebras*, [1507.08142](https://arxiv.org/abs/1507.08142), cyclic orbifold construction.
- [BDM] Barron–Dong–Mason, *Twisted sectors for tensor product vertex operator algebras associated to permutation groups*, Commun. Math. Phys. 227 (2002), 349–384.

No open problem is settled or reduced by a survivor in this round. F09 uses
an existing CFT construction, not a new category. A flagship remains to be found.
