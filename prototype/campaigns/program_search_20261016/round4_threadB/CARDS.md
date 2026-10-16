# Round 4, thread B: physical mechanisms and routines

**No flagship. Search unresolved.** Sixteen new cards: **13 REFUTED, 2 KNOWN,
1 TRIVIAL, 0 SURVIVES**. D16 gives a useful negative family: explicit boundary
cocycles can remain invisible to every holonomy-resolved surface experiment
below an arbitrarily large genus. Its novelty is not certified.

All 64 previous formulations, both group-double kills, and the budget exemplar
were read first; they are not counted again. “Smallest case” means smallest
drawn, not globally smallest. Bulk labels and background holonomies are fixed
when comparing boundaries. Let d_a denote simple dimensions, D=sum d_a^2,
S the unitary normalized modular matrix, and p_a=d_a^2/D. D(G)=Z(Vec_G).
All computations use `python` in `<local-python-env>`. No N-only ring is counted as
a realized category. No generic F/R or pentagon solver was run.

## D01 — Complete two-anyon interferometry — REFUTED

**GUESS.** All normalized monodromies M_ab=sqrt(D) S_ab/(d_a d_b), dimensions,
and spins determine the braided equivalence class of a UMTC.

**Smallest CASE.** G=C11:C5, b a b^-1=a^3, cocycles inflated from u=1,4 in
H^3(C5,U(1)): the rank-49 Mignard–Schauenburg pair [MS].

**Cheap exact test.** All **2,401 S entries and 49 twists** agree under an
explicit permutation. For B labels (k,n), set l=2k mod 5 and
n'=[(5nk+k^2-4l^2)/5]*l^-1 mod 5. Electric characters j map to 3j mod 5;
other labels stay fixed. Dimensions are 1^5,5^24,11^20, total dimension 3025.

**Verdict.** REFUTED. Categorical inequivalence uses [MS]; the S,T equality
is recomputed in exact sparse root-of-unity arithmetic. D12 rejects this
permutation with a Borromean trace. Exclusion of *all* possible permutations
uses the cited theorem, not a relabelling search here.

**Evidence.** `results/modular_tomography.json`: exact modular data plus
cited categorical inequivalence. This is a probe-completeness question,
not a repeat of the fusion-ring/gauging cards.

## D02 — Complete dimension-entropy fingerprint — REFUTED

**GUESS.** All Z_g=sum_a(D/d_a^2)^(g-1) and all Plancherel Rényi moments
sum_a p_a^alpha, alpha>0, determine a phase even allowing orientation reversal.

**Smallest CASE.** D(Dih(4)) and D(Q8), both order-eight gauge groups.

**Cheap exact test.** Both have histogram 1^8,2^14, so
Z_g=8*64^(g-1)+14*16^(g-1). Their probabilities are eight 1/64's and fourteen
1/16's. Counts of dimension-two spins (1,-1,i,-i) are (6,6,1,1) versus
(4,4,3,3), a discrepancy unchanged by reversal.

**Verdict.** REFUTED by actual doubles. These are specified dimension-based
entropy diagnostics, not all possible ground-state entanglement observables.

**Evidence / literature.** `results/measurement_entropy.json`, D02;
`results/group_corpus.json`; standard double construction [DPR, EGNO].

## D03 — Plancherel fringe orthogonality — TRIVIAL

**GUESS.** sum_b p_b M_ab conjugate(M_cb)=delta_ac/(d_a d_c).

**Smallest CASE and cheap exact test.** D(S3), including non-Abelian sectors:
the exact Gram diagonal is (1,1,1/4,1/9,1/9,1/4,1/4,1/4), off-diagonal zero.

**Verdict.** TRIVIAL. Substitution cancels d_b^2 and leaves S S*=I. This useful
fringe calibration already follows from bare unitary modular data. The proof
covers all products, fiber products, and twists without new categorical input.

**Evidence / literature.** `results/fringe_gram.json`; conventions [BSS].

## D04 — Finite perfect Ramsey charge readout — REFUTED

**GUESS.** Any two simple charges admit certain, zero-error discrimination
with no inconclusive outcome by finitely many adaptive two-path
interferometers with independent simple probes, arbitrary path phases,
and only the path readout.

**Smallest CASE.** Vacuum versus tau in Fibonacci, phi=(1+sqrt(5))/2.

**Cheap exact test.** M_(tau,tau)=-phi^-2. The zero-phase outcome certain for
vacuum occurs for tau with probability (sqrt(5)-1)/4>0. More generally the
tau path pointer is full rank. Every outcome possible for vacuum remains
possible for tau, along any finite adaptive branch. The unit probe adds no
information.

**Verdict.** REFUTED. Ideal total-charge projection, fusion measurements,
collective non-Abelian probes, and arbitrarily accurate asymptotic readout
are outside this claim.

**Evidence / literature.** `results/measurement_entropy.json`, D04; [BSS, H].

## D05 — Logarithmic-shot readout with a faithful probe — REFUTED

**GUESS.** When a simple probe has distinct monodromies with all r charges,
ceil(log2 r) independent pointer states suffice to distinguish every
equal-prior pair with error <=1/4, even allowing collective pointer readout.

**Smallest CASE.** U(1)_12: C12 with q(a)=exp(pi*i*a^2/12). Probe 1 is
faithful, M_(a,1)=exp(2*pi*i*a/12).

**Cheap exact test.** Adjacent charges have pointer overlap cos(pi/12).
For four shots its squared power is (97+56sqrt(3))/256>3/4; the comparison
reduces to 56^2*3>95^2. Helstrom error (1-sqrt(1-overlap^2))/2 is >1/4.

**Verdict.** REFUTED. In even-rank U(1)_n the required count is
ceil(log(3/4)/log(cos(pi/n)^2)), asymptotic to log(4/3)*n^2/pi^2.
Neighboring fluxes of D(C_n) with a fundamental electric probe give the same
pointer obstruction. This does not bound coherent multi-pass protocols.

**Evidence / literature.** `results/measurement_entropy.json`, D05; [BSS, H].

## D06 — Plancherel Rényi-2 cooling under condensation — REFUTED

**GUESS.** H2(C_A^0)<=H2(C), with H2=-log(sum p_a^2), the entropy of this
specified superselection distribution, not topological entropy log(sqrt(D)).

**Smallest CASE and cheap exact test.** D(S3), A=Fun(S3/C3), child D(C3).
Collision probabilities are (2+4*16+2*81)/36^2=19/108 and 1/9. H2 increases
from log(108/19) to log(9). The excess under k products is k*log(19/12).

**Verdict.** REFUTED. Filtering changes the ensemble; these two label sets
are not related by an assumed unital channel. This positive dimension moment
is distinct from the previous genus-growth-ratio law.

**Evidence / literature.** `results/measurement_entropy.json`, D06; [K, EGNO].

## D07 — Uniform gauge noise leaves only classical memory — REFUTED

**GUESS.** On the flux register C[G], uniform conjugation noise
T(rho)=|G|^-1 sum_h U_h rho U_h*, U_h|g>=|hgh^-1>, has a commutative fixed algebra.

**Smallest CASE with nontrivial action and cheap exact test.** S3: the fixed
algebra dimension is (6^2+3*2^2+2*3^2)/6=11, and the three invariant class
sums support M3(C). The full algebra is M3(C) direct-sum C direct-sum C.

**Verdict.** REFUTED. Every nontrivial G retains M_(k(G)), k(G)>=2. The corpus
computes |G|^-1 sum_h |C_G(h)|^2 for 298 presentations. This is a specified
extended flux-register channel, not an intrinsic UMTC density-matrix
invariant or a claim about a thermal memory lifetime.

**Evidence.** `results/group_corpus.json`; finite-group commutant theory.

## D08 — Finite coherent action gives finitely many conditional states — REFUTED

**GUESS.** A finite gauge-unitary group supplemented with postselected tests
of subgroup invariance has a finite conditional pure-state orbit.

**Smallest CASE.** S3 acting by permutations on C^3, s=(12), t=(23),
P=(I+s)/2, Q=(I+t)/2, K=PQP.

**Cheap exact test.** Eigenvalues of K are 1,1/4,0. For v=(1,1,0),
K^n v=(2/3)(1,1,1)+(4^-n/3)(1,1,-2), infinitely many distinct rays.
Success probabilities are 2/3+16^-n/3, always positive.

**Verdict.** REFUTED by rational matrices. This finite-gauge routine proves
neither universal computation nor a dense gate group nor realization by
braids alone. It is different from the old torus-image/braid-image card.

**Evidence.** `results/measurement_entropy.json`, D08. No novelty claim.

## D09 — Restriction-trivial cocycles allow magnetic quotienting — REFUTED

**GUESS.** For N normal in G, [omega|N]=0 suffices for a dimension-|N|
magnetic algebra, supported once on each N-flux and allowing electric
dressing, that implements a quotient gauge theory.

**Smallest CASE.** G=C4, cocycle k=2, N=C2.

**Cheap exact test.** D^k(C_n) labels (a,b) have twist exponent
k*a^2/n^2+a*b/n. Fusion adds b with carry 2k*floor((a+a')/n).
Although k mod 2=0, flux a=2 has only order-two fermionic lifts (b even)
or bosonic lifts squaring to (0,2) (b odd). No required algebra 1+x exists.
Quotient inflation sends j to 4j mod 4 and cannot supply k=2.

**Verdict.** REFUTED: subgroup restriction misses a mixed obstruction.
For all 209 cyclic twists with 2<=n<=20, 576 subgroup tests check that a
bosonic order-m lift exists exactly when k is in {m^2*j mod n}, the quotient
inflation image. Thirty tests have trivial restriction but no such lift.
This is a cyclic calculation, not an all-group theorem.

**Evidence / literature.** `results/twisted_cyclic.json`; [DPR, EGNO].

## D10 — Adaptive electric–magnetic square — KNOWN

**GUESS.** In untwisted D(G), for H<=G and N normal in G, electric H followed
by magnetic H intersect N, and magnetic N followed by electric HN/N, both
give D(H/(H intersect N)). Both costs are [G:H]*|H intersect N|=|N|*[G:HN].

**Smallest CASE and cheap exact test.** S3, H=C2, N=C3 gives cost 3 and child
D(C2). All 1,247 H,N pairs from exhaustive subgroup lists of 12 specified
presentations pass the identity and the parent/child dimension relation.

**Verdict.** KNOWN from standard double condensations [K, EGNO] and the
second isomorphism theorem. The second operation is *adapted*, using an
intersection or an image; this is not order independence of incompatible
original algebras. No arbitrary-omega claim is made. The proof covers all
finite groups, independent products, and fiber products.

**Evidence.** `results/sequential_condensations.json`, with explicit H,N lists.

## D11 — Pairwise annuli determine simultaneous absorption — REFUTED

**GUESS.** Three pairwise annulus counts determine the number of bulk simple
charges absorbable at all three boundaries.

**Smallest CASE.** Three toric-code layers, q(x,z)=(-1)^(x.z) on F2^6:
A=<e1,e2,e3>, B=<e1,f2,f3>, C=<e1,e2+f3,e3+f2>, D=<f1,e2,f3>.

**Cheap exact test.** All four are totally singular subspaces of size 8.
Triples (A,B,C) and (A,B,D) both have pairwise intersections (2,2,2), but
triple intersections 2 and 1. Under k products their pairwise counts still
match while the triple counts are 2^k and 1.

**Verdict.** REFUTED by actual pointed Lagrangian algebras. The observable
is the common absorbable-charge set, **not** a claimed general junction
Hilbert-space dimension. This is distinct from the earlier annulus formula
and linear-independence cards.

**Evidence / literature.** `results/boundary_intersections.json`; [LWW, EGNO].

## D12 — Borromean repair in the pq family — KNOWN

**GUESS.** For inflated-cocycle centers of C_q:C_p, odd primes p|q-1,
the colored Borromean tensor together with T distinguishes braided classes.

**Smallest collision CASE.** p=5,q=11,u=1,4, as in D01.

**Cheap exact test.** The trace of (sigma1 sigma2^-1)^3 on
(A_(1,0),B_(2,0),I_1) is 55*s, s=zeta11+zeta11^3+zeta11^4+zeta11^5+zeta11^9.
After D01's permutation B_(2,0) becomes B_(4,2), giving 55*(-1-s).
The cyclotomic remainders differ. One B strand makes the inflated associator
phases trivial in this specific trace; no such simplification is assumed
for arbitrary three-B traces.

**Verdict.** KNOWN: [KMS] proves the restricted pq-family theorem. Our trace
rejects the displayed permutation; exclusion of every permutation relies
on that theorem. A universal S,T,B-completeness claim is not promoted.

**Evidence.** `results/modular_tomography.json`; no fresh full-text access.

## D13 — Link entropies determine orientation — REFUTED

**GUESS.** All reduced-density-matrix spectra of all normalized oriented
link-complement states, across all multipartite cuts, distinguish a UMTC
from an inequivalent reverse category.

**Smallest CASE drawn and cheap exact test.** D^1(C3), D^2(C3) have three
twists 1 and two of each exp(2*pi*i*j/9), with j in {1,4,7} versus {2,5,8}.
They are distinct and reverse. All corresponding link states are complex
conjugated, preserving every reduced-density-matrix spectrum.

**Verdict.** REFUTED by the all-link conjugation argument with an exact
twisted-double witness. This concerns orientation of braiding, not nonzero
thermal central charge (both doubles have multiplicative charge 1).
Coherent phase measurements are not entropy data; only nonzero states are normalized.

**Evidence / literature.** `results/twisted_cyclic.json`; [DPR, EGNO] and
unitary RT conjugation.

## D14 — Absolute thermal Hall response from anyons — REFUTED

**GUESS.** A UMTC including twists fixes the absolute coefficient
kappa_xy/T=(pi^2*k_B^2/(3h))*c_minus.

**Smallest CASE and cheap exact test.** Vacuum versus bosonic E8. The E8
Cartan K matrix has determinant 1 and positive leading principal minors
(2,3,4,5,6,7,8,1), hence signature 8. Both phases have a trivial anyon group;
c_minus differs by 8.

**Verdict.** REFUTED as a physical reconstruction claim [LV]. A UMTC fixes
the lift modulo 8. E8 stacking preserves the anyon category of every group
double but changes the response. This does not refute categorical
Gauss–Milgram or the canonical DW framing/response choice when specified.

**Evidence.** `results/measurement_entropy.json`, D14; exact integer minors.

## D15 — Indecomposable walls fuse indecomposably — REFUTED

**GUESS.** Composing indecomposable module-category walls preserves
indecomposability over the exterior phases.

**Smallest CASE and cheap exact test.** Two rank-one Vec_C2-modules Vec:
Vec tensor_(Vec_C2) Vec is Rep(C2) as a semisimple Vec–Vec bimodule category,
so it has two simple summands. For general G the analogous rank is k(G),
checked from exact character degrees across the group corpus.

**Verdict.** REFUTED by relative tensor-product/Mackey theory [O, EGNO].
This is a connectedness prediction, not a boundary-rank bound. The displayed
equivalence is used as a linear bimodule-category statement; no general
tensor structure on an arbitrary wall-composition category is presumed.

**Evidence.** `results/measurement_entropy.json`, D15; `results/group_corpus.json`.

## D16 — Uniform finite-genus boundary tomography — REFUTED

**GUESS.** Some absolute g0 distinguishes every inequivalent fixed-bulk
boundary (G,psi) of untwisted doubles by its background-holonomy-resolved
closed-surface responses at genera <=g0.

**Smallest family CASE.** For odd p and m>=2, let V=F_p^(2m),
Omega=sum e_(2i-1) wedge e_(2i), W=Lambda^2(V)/<Omega>, and
G_(p,m)=V x W with (v,z)(w,y)=(v+w,z+y+2^-1*pi(v wedge w)).
The order is p^(2m^2+m-1). The p boundary cocycles are
psi_t((v,z),(w,y))=zeta_p^[t*2^-1*(v_1*w_2-v_2*w_1)], t in F_p;
2^-1 is the field inverse. Bilinearity verifies the cocycle identity.

**Cheap exact test.** A genus-g flat connection has R=sum_i v_i wedge w_i
in <Omega>, say c*Omega, and response zeta_p^(t*c). But rank(R)<=2g and
rank(c*Omega)=2m when c!=0. All responses equal 1 for g<m; at g=m the
standard m hyperbolic pairs give c=1 and distinguish every t.
For (p,m)=(3,2), order 19683, all 6561 V-vector pairs were checked, including
321 commuting pairs. For (3,3), order 3486784401, every genus-one AND
genus-two response agrees by the rank proof.

**Verdict.** REFUTED for any proposed g0 by m=g0+1. When m>=2, commuting
elements have v wedge w=0. Thus the commuting-pair cocycle phases are
trivial, and the full-center Lagrangian algebras have the same underlying
object sum_([g]) ([g],trivial) but different multiplication. Genus-m responses
prove distinct cohomology classes. These use established constructions
[O, D]; neither the family nor its proof is certified new.

**High powers.** On G_(p,m)^k there are p^k selected classes, first detected
at genus m. On the k-fold fiber product over the shared abelianization V,
their pullbacks depend only on sum t_i: p classes and label kernel p^(k-1).
These are identities for all k, not numerical extrapolations.

**Evidence / non-claims.** `results/boundary_genus.json`; proof in `FLAGSHIP.tex`.
The count is a specified subfamily, not the full Bogomolov multiplier or all
boundaries. This is boundary background-response tomography, not closed
bulk RT partition-function completeness. No new category or verified new
open-problem reduction follows.

## Group-double gauntlet: actual coverage

There are **no SURVIVES cards**, hence no candidate earns a gauntlet pass.
KNOWN/TRIVIAL statements are not promoted on the strength of finite tests.

| Family / operation | Exact coverage | What was checked |
|---|---:|---|
| Abelian groups, order <=60 | 102 isomorphism types | Exhaustive abelian enumeration, double spectra, gauge-noise fixed algebra |
| Dihedral / dicyclic | 28 / 14 | Dih(m), 3<=m<=30; Dic(m), 2<=m<=15 |
| Split metacyclic | 134 presentations | Nontrivial cyclic actions in the stated window; duplicates retained |
| Symmetric / alternating | S2–S6; A4,A5 | Exact centralizer degrees and double spectra |
| Matrix groups | SL(2,3), PSL(2,7) | Exact centralizer degrees and double spectra |
| AGL(1,q) | q=2,3,4,5,7,8,9,11,13,16,17 | Prime and extension fields |
| ALL groups of order <=60 | **NOT exhausted** | No GAP/SmallGroups available; 298 presentations are not 298 distinct groups |
| Twisted cyclic doubles | 209 choices, n<=20 | Twists, magnetic lifts, quotient inflation |
| Twisted nonabelian doubles | C11:C5, u=1,4 | S,T equality and selected Borromean traces |
| Electric/magnetic sequences | 1,247 H,N pairs | All H and normal N in 12 specified groups; adapted routines |
| (Vec_G)^H walls | 269 records | Orbit/stabilizer ranks and dimensions, including S_n/S_(n-1), n<=6 |
| S6 adversarial control | 40 factorizations | Free stabilizers checked; bulk M=13 cited, not recomputed |
| Products to arbitrary k | Symbolic | D05,D06,D11,D16 |
| Shared-parity dihedral fibers | Exact all-k formula | Replay of old A13, first failure k=25; normalized limit -7 |
| Shared-V boundary fibers | Exact all-k formula | p^k formal labels collapse to p, kernel p^(k-1) |

Character degrees use rational central-algebra CRT idempotents, not floating
eigenvalues. All table associativity triples were checked for constructed
groups of order <=60; larger groups use standard group constructors.
Wall ranks/dimensions are not full wall fusion tensors or F-symbol data.

## Literature / novelty limits

External retrieval failed: both arXiv hosts failed DNS, and the browser was
unavailable under current authentication. Supplied records and their references
were inspected. The following are citations, **not freshly read full texts**;
`results/literature.json` records access and claim scope. No claim of newness
or current universal S,T,B completeness status is made.

- [MS] Mignard–Schauenburg, *Modular categories are not determined by their modular data*, [1708.02796](https://arxiv.org/abs/1708.02796).
- [KMS] Kulkarni–Mignard–Schauenburg, *A Topological Invariant for Modular Fusion Categories*, [1806.03158](https://arxiv.org/abs/1806.03158).
- [BSS] Bonderson–Shtengel–Slingerland, *Interferometry of non-Abelian anyons*, [0707.4206](https://arxiv.org/abs/0707.4206).
- [DPR] Dijkgraaf–Pasquier–Roche, *Quasi Hopf algebras, group cohomology and orbifold models* (1990).
- [O] Ostrik, *Module categories, weak Hopf algebras and modular invariants*, [math/0111139](https://arxiv.org/abs/math/0111139).
- [D] Davydov, *Bogomolov multiplier, double class-preserving automorphisms, and modular invariants for orbifolds*, [1312.7466](https://arxiv.org/abs/1312.7466).
- [LWW] Lan–Wang–Wen, *Gapped Domain Walls, Gapped Boundaries, and Topological Degeneracy*, [1408.6514](https://arxiv.org/abs/1408.6514).
- [K] Kong, *Anyon condensation and tensor categories*, [1307.8244](https://arxiv.org/abs/1307.8244).
- [EGNO] Etingof–Gelaki–Nikshych–Ostrik, *Tensor Categories* (2015).
- [LV] Lu–Vishwanath, *Theory and classification of interacting integer topological phases in two dimensions: A Chern-Simons approach*, [1205.3156](https://arxiv.org/abs/1205.3156).
- [H] Helstrom, *Quantum Detection and Estimation Theory* (1976).
