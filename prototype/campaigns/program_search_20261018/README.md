# The five-eighths law (B905): anomaly-free symmetry rank of chiral CFTs (program search rounds 9–11, 2026-10-17)

These are inert, claim-scoped copies of the records of a two-thread search for a flagship
conjecture about TQFTs. The search ran gpt-6-astra at maximum reasoning effort through
`codex exec`, and each candidate went through a novelty check followed by a validity check.
Machine-local paths, downloaded literature, vendored toolchains and regenerable files larger
than 2 MB are omitted. Nothing here is a live owner, a test or an entry point. The law below
is **a conjecture, not a theorem**.
The current interpretation incorporates the prior-art correction in
[#430](https://github.com/TanTsiChen/autoTQFT/issues/430); original dated search records,
proofs and computational evidence remain unchanged. Correcting attribution does not
independently validate the campaign's computations or settle the universal law's novelty.

## The conjecture

For a positive, strongly rational holomorphic VOA W of central charge c, let r_p⁰(W) be the
largest n such that the elementary abelian group (Z/p)ⁿ acts faithfully on W with trivial full
H³ anomaly, so that the orbifold W^G exists and Rep(W^G) ≅ D(C_pⁿ).

**Five-eighths law (B905, round 9 thread B).**

    r_2⁰(W) ≤ 5c/8,     equivalently     c_min(D(C2ⁿ)) = 8·⌈n/5⌉,

where c_min(C) is the least central charge of a unitary rational VOA V with Rep(V) ≅ C.
Physically, a stack of n toric codes needs a purely chiral CFT of central charge at least
8⌈n/5⌉, and a chiral CFT of central charge c carries at most 5c/8 independent anomaly-free Z₂
symmetries. The scope is purely chiral rational realizations. This is not a statement about
the thermal Hall response of a toric-code bulk.

**Odd primes (round 11).** r_p⁰(W) ≤ c/2 for every odd prime p, equivalently
c_min(D(C_pⁿ)) = 8⌈n/4⌉. The prime 2 is special because of the non-lattice seed V_{√2E8}⁺.

The extremal case matches coding theory. At c = 8 the bound is attained by Lam–Shimakura's
V_{√2E8}⁺, whose fusion group is F₂¹⁰. Its code counterpart is Liu's bound for triply even
codes, dim ≤ 5L/16 with L = 2c, attained by RM(1,4). Restricted to framed VOAs, the law is
the code bound. Its content is the claim for all holomorphic VOAs.

## Validity through round 11

**Proved for 1 ≤ n ≤ 15, so for c = 8 and c = 16** (`round10_B905_decision/`).

- **c = 8.** The holomorphic extension is V_E8, so every anomaly-free involution is of E8
  type 2B. For an all-2B (Z/2)ⁿ the fixed weight-one dimension is 2^(8−n) − 8 ≥ 0, which
  forces n ≤ 5.
- **c = 16.** The holomorphic VOAs are V_{E8²} and V_{D16⁺}. An anomaly-free rank-11 subgroup
  would give a triply even sign code of length 32 and dimension 11. That contradicts Liu's
  bound and the Betsumiya–Munemasa classification. Hence c_min(D(C2¹¹)) = 24.
- **Full anomaly for (Z/2)ʳ.** It is detected by restrictions to cyclic subgroups. A 3-cocycle
  restricts to a cubic polynomial on F₂ʳ, which is determined by its values on nonzero vectors.
  The main workflow verified this independently.
- **c = 24** (`round11_B905_validity/`). Anomaly-free rank 16 is excluded for 7 Niemeier lattice
  VOAs (exact maximum 13 for A6⁴, A12², A24) and for 23 of the 46 non-lattice Schellekens VOAs.
  That round left the remaining 17 Niemeier cases unresolved; later campaign claims and
  their limits appear below. The Monster 2-rank was already known, as corrected next.
- **The Monster test.** In V♮ both Monster involution classes are anomaly-free: the twisted
  L₀-spectra are half-integral, with minima 1/2 for 2A and 1 for 2B. So **every** elementary
  abelian 2-subgroup of the Monster acts without anomaly, and the law at V♮ is equivalent to
  **m₂(M) ≤ 15**.
  - Meierfrankenfeld–Shpectorov, Lemma 6.11, construct an elementary abelian subgroup 2¹⁵,
    namely A_iA_j for two arks A_i, A_j through a singular 2⁵.
  - The range in Gorenstein–Lyons–Solomon, *CFSG* No. 3, Table 5.6.1, is historical,
    not the current state of knowledge. R. Lawther, *2F-modules, abelian sets of roots
    and 2-ranks*, Journal of Algebra **307** (2007), 614–642,
    [Theorem 2, p. 615](https://www.math.uni-bielefeld.de/~baumeist/sommerschule/Lawther2F.pdf)
    ([DOI](https://doi.org/10.1016/j.jalgebra.2006.10.012)), establishes
    **m₂(M) = 15, m₂(2.B) = 15 and m₂(B) = 14**. The following paragraph explicitly
    updates the previously undetermined GLS entries.
  - Thus the Monster value is an established consistency check, **not an open numerical
    prediction or new group-theoretic determination**. The campaign's searches missed
    this prior result. The VOA/anomaly bridge is a separate mathematical claim; the
    group-rank theorem alone does not establish the universal five-eighths law.
- **c = 32 check.** The Barnes–Wall orbifold's 2²⁷ is anomalous, which is consistent with the
  predicted bound of 20.
- **Odd primes** (`round11_B905_generality/`). r_p⁰ = 4 at c = 8 and 8 at c = 16 for every
  p ≥ 5. Combined with the p = 3 proof, c_min(D(C_pⁿ)) = 8⌈n/4⌉ for all odd p and n ≤ 12. The
  unique non-toral C₅³ in E8 has a nonzero type-III anomaly although all its cyclic restrictions
  vanish. That shows that for odd p the full H³ class must be used.

**Main-workflow independent check** (`independent_check/e8_check.py`, own code from the E8 root
system):

- inner involutions in the norm-2 and norm-4 classes fix 128 and 112 roots; their centralizers
  have dimensions 136 and 120, with adjoint traces 24 and −8 (2A and 2B);
- the all-2B fixed dimensions are 120, 56, 24, 8 and 0 for n = 1 to 5, and the formula is
  negative at n = 6;
- the E8 form is hyperbolic mod every odd p, so toral anomaly-free p-rank is 4.

The main workflow also re-derived the cyclic-detection lemma for (Z/2)ʳ.

## Novelty

The recorded searches reported **NO-PRIOR-LOCATED** for the universal law, not certified
novelty. They comprised the decide runs, the generality run and the main workflow's web
searches, with coverage limits in each report. Their missed Monster/Baby Monster prior art
is corrected here; novelty of the universal VOA statement and any distinct proof method
requires its own comparison.

- **Known pieces.**
  - Höhn's genus paper (2002) already exhibits V_{√2E8}⁺ at c = 8 to show that VOAs beat the
    lattice bound c ≥ rank(A).
  - Wang–Wang (arXiv:2004.12048) give minimal realizations for indecomposable abelian forms,
    but no formula for D(C_pⁿ).
  - The triply-even code bound is classical (Liu; Betsumiya–Munemasa).
  - The c ≤ 16 maxima are corollaries of known classifications, though their proofs here are
    new write-ups.
  - The Monster and Baby Monster 2-ranks, including the double cover 2.B, are known by
    Lawther's theorem cited above. K1/K4 and the K13 rank-14 calculation are reproductions
    of known values, not numerical novelty claims.
- **Not located in the recorded searches.** The universal bound on the rank of anomaly-free
  elementary abelian symmetry groups of holomorphic VOAs in terms of c. A search miss
  does not establish that the statement is absent from the literature.

## Significance

- **VOA and CFT reconstruction.** It would give the exact minimal chiral central charge for an
  unbounded family of modular categories, D(C_pⁿ), and a new invariant, the "anomaly-free
  p-rank", that differs from the ordinary p-rank of Aut(W): E8 has 9 against 5, and HSpin(32)
  has 17 against 10.
- **Coding theory.** It is the VOA analogue of divisible-code bounds, with the same extremal
  object, RM(1,4) and E8.
- **Finite groups.** At V♮ the proposed bound agrees with the known Monster 2-rank 15;
  this is a check against established group theory, not a new determination.
- **Physics.** It bounds the anomaly-free Z₂ⁿ symmetries usable for orbifold model building in
  chiral CFTs, including heterotic settings, and the minimal chiral realization of stacked toric
  codes.
- **Non-claims.**
  - The round-11 evidence does not prove it beyond c = 16; later scoped claims and their
    qualifications are recorded below. The universal law remains unproved.
  - It says nothing about the thermal Hall response of a toric-code bulk.
  - Novelty is not certified by a human expert.

**Unresolved at round 11:** n = 16 at c = 24 for the then-unsettled VOA cases, and n = 13
for odd p. The Monster 2-rank is not an open case. See the later campaign below for its
claimed c = 24 progress and remaining assumptions.


## Prove-or-kill campaign (`b905_prove_kill/`, gpt-6-astra and Aristotle)

The proposer of this campaign expected B905 to be false. The campaign tried hard to kill it, and
in parallel to prove what can be proved. **Outcome: NOT KILLED, not proved in general.**

- **Lean (`lean_B905/`).** Aristotle proved the whole finite core:
  - the c = 8 character count `c8_count` (a 248-dimensional representation whose nonidentity
    traces are all −8 forces |G| ≤ 32);
  - the cubic-form identity behind detecting anomalies by cyclic restrictions;
  - triply-even code bounds at length 16 (sharp, by RM(1,4)) and length 32;
  - **Liu's general bound 16·dim C ≤ 5n for triply-even codes of every length.** The proof is
    a strong induction on a `master_bound`.

  Aristotle built on Lean v4.28. A gpt-6-astra port compiles on Lean/Mathlib v4.35.0-rc3. The
  main workflow recompiled it: only `propext`, `Classical.choice` and `Quot.sound` appear, and
  all eight frozen statements are byte-identical.
- **Reproduction of the known Monster 2-rank 15**
  (`K1_c24_monster_niemeier/`, `K4_monster_rank_audit/`).
  - **Method.** Conjugate into C(2B) = 2^{1+24}.Co1, which gives rank E ≤ 1 + rank A + w(V^A)
    for the Conway image A and the totally singular fixed space in Λ/2Λ. Then exhaust all
    elementary abelian A in the Conway Sylow subgroup 2^11:Syl(M24). K1 covered 504,301
    parameters with Mathieu fusion and 2,040,404 without, using two implementations with
    `mmgroup`.
  - **Independent audit (K4).** An adversarial audit without `mmgroup` or K1's code rebuilt the
    Leech lattice from GAP's Mathieu group, recomputed the maximum 15, and gave an independent
    rank-15 lift.
  - **Prior-art interpretation.** The reported computer-assisted result agrees with
    Lawther's established theorem. It relies on the structure facts stated in the reports;
    its implementation and any distinct proof-method contribution need separate review.
  - **Consequence.** V♮ satisfies B905 **with equality**: anomaly-free rank 15 = 5·24/8.
- **c = 24: all 71 holomorphic VOAs excluded at rank 16 (K1, K5, K6, K7; independent audit K8
  PARTIALLY CONFIRMED).** No counterexample was found.
  - **Non-lattice:** all 46 Schellekens VOAs (validity round plus K6, which also closed
    Nos. 5, 16 and 25).
  - **V♮:** exactly 15 using the stated anomaly bridge and the known m₂(M) = 15;
    the campaign also reports a computational reproduction.
  - **Niemeier:** all 24 lattice types. A1^24 and D4^6 attain exactly 15. A7^2D5^2, the last
    case, is closed by transporting a hypothetical rank-16 group through a central orbifold to
    D10E7^2.
  - **If correct, B905 holds at c = 24**, and c_min(D(C2ⁿ)) = 8⌈n/5⌉ is proved for all n ≤ 20.
  - **Caveats.**
    - Completeness of the list of 71 depends on uniqueness of the V₁ = 0 holomorphic VOA, the
      FLM moonshine-uniqueness conjecture. The result is unconditional for V₁ ≠ 0 and for V♮.
    - The K5–K7 exclusions are computer-assisted agent proofs. The independent audit K8
      (`K8_c24_audit_partial/`) recomputed, with its own code, the A1^24 and D4^6 maxima (all
      7,507 and 65 component images, 166 D4 central alternatives and 15,480 A1 phase
      neighbors), Schellekens Nos. 5, 16 and 25 (new exact certificates), and the D10E7^2
      neighbor of A7^2D5^2.
    - The main workflow checked the transport lemma by hand. Orbifolding by an element z of an
      anomaly-free C2^r preserves anomaly-free rank, because the complementary Lagrangians
      L = ⟨(z,0)⟩ ⊕ Ann(z) and L′ = U ⊕ ⟨χ_z⟩ split the double.
    - K8's method-level audit later passed: the uniform central-glue method and the A7^2D5^2
      transport preserve rank and the full anomaly. The verdict is still PARTIALLY CONFIRMED,
      because K5's global D6^4 search is retained as a dependency.
    - B905 for c ≥ 32 remains open.
- **c = 32 (K9).** An anomaly-free (Z/2)^20 on the rootless Barnes–Wall VOA V_{BW32}, with all
  1,048,575 involutions checked, **attains the bound 5·32/8 = 20** with a non-product example.
  Rank 21 was not found.
- **All lattice VOAs (K10, K11, Aristotle).**
  - **Reduction.** K10 reduces B905 for every lattice VOA to one finite inequality,
    "Statement L" (`K10_lattice_reduction/COMBINATORIAL_CORE.md`): integer Gram matrix, lifted
    isometries with phases, and type-zero congruences, with conclusion 8r ≤ 5c.
  - **The D_{8m}^+ family.** Proved: r₂⁰(V_{D_{8m}⁺}) = 5m for every m.
  - **Lean.** Aristotle formalized L as `lattice_core_L` (`lean_B905/B905L.lean`). A gpt-6-astra
    port compiles on v4.35. The main workflow recompiled it: L is the only sorry, every other
    theorem uses only the standard axioms, and no statement changed. Proved:
    - the weighted Liu bound and the semispin bound;
    - the toral case 2r ≤ c;
    - L whenever |image|^8 ≤ 2^c;
    - the glue bound b ≤ c/8 + ⌊7g/4⌋;
    - L for glue index ≤ 2 and for cyclic glue;
    - L for a maximal toral kernel and for image rank ≤ c/8 + 1;
    - basis independence of the anomaly congruence;
    - an even unimodular lattice of positive rank has rank ≥ 8.
  - **K11.** L holds whenever the glue generator rank d ≤ 3, and also under integral projectors
    (8r ≤ 5c − 4δ). Unconditional descent in d fails, because equality actions (8t, 5t, 7t) keep
    d ≥ 7t.
  - **Remaining gap.** A minimal counterexample to L must have **c = 32, r ≥ 21, d ≥ 4 and no
    unimodular character summands**. K11 round 6 proved r ≤ 20 for every subgroup of the
    RM(2,5) sign group on BW32. Rounds 7–8 proved L at c = 32 for glue rank d ≤ 4: non-elementary d = 4 by a 198-case
    audit, and elementary d = 4 by 416 independently verified contradictions covering 1,074,339
    cases. Rounds 9–10 added: r ≤ 5t on every E8^t (B905 for all V_{E8^t}); exact certificates excluding
    elementary d = 5; and a relaxed count optimum of 15 + d. Rounds 11–18 excluded
    non-elementary d = 5 and added structural d = 6 lemmas (elementary: independent signs
    excluded and H_B = 0 forces b = 8; non-elementary: an alternating residual Jordan block is
    necessary), but no further glue rank closed. **Open: c = 32 with elementary d = 6–16 and
    non-elementary d = 6–31.** The case-by-case glue analysis has stalled; K12 and K13 replace it.
  - **K12 (uniform routes).** The universal frame/transport normal form fails: a swap on
    V_{BW128}^{⊗2} has a frameless orbifold orbit. Modular bound r ≤ c − 3 (sharp for one
    component); the full rational character LP is unbounded at c = 16–40, while the integer
    optimum is unresolved (in [10,13], [15,21], [20,29], [25,37]). A charge-minimal, rank-maximal
    counterexample to L must fail projected evenness of its common toral fixed lattice (otherwise
    it transports to E8^t), satisfy simultaneous anisotropy dim(W/K) ≤ 2t − ℓ, and, in the
    triply-even sign branch, have k > b. At c = 32, elementary d = 6 gives r ≤ 21. **Open: c = 32
    rank 21, non-elementary d = 6 rank 22, and d ≥ 7.** Round 4 realized and excluded the surviving
    rank-21 configuration (3,360 verified contradictions) and excluded non-elementary d = 6
    rank 22; rounds 6–12 exclude all fifteen weighted tuples (ranks 21–25) with independent finite
    checks. Open at c = 32: unweighted elementary d = 6 with nonzero fixed glue (rank 21),
    non-elementary d = 6 (rank 21) and d ≥ 7.
  - **K13 (kill search).** Best ranks all equal 5c/8: 20, 25, 30, 35 and 40 at c = 32–64, including
    an indecomposable Petersen-glue D4^10 at c = 40. All 112 unresolved c = 32 code and neighbour
    trials are excluded. P48p/q/n give at most 26/25/27. The moonshine-square swap orbifold has
    exact rank 16. A commuting orbifold can raise the rank (28 → 30), but no example exceeded
    5c/8. Round 4 excluded all 23 classes of V♮ ⊗ V_{E8^3} orbifold variants (each exact rank
    30), reproduced the known Baby Monster rank-14 bound (Lawther, Theorem 2), and showed
    canonical transported rank 1 + r − s − δ
    (gain ≤ 1) while full-group gains are unbounded (≥ c/8 − 4); no construction exceeds 5c/8.
    Rounds 5–7 close all 175 enumerated classes, each with exact rank 5c/8 and an individual
    certificate. Open: the arbitrary c = 40 BW32-neighbour bound, whose four BW40 branches have only
    conditional reverse bounds 26 (E7) and 32 (D8/D9); a D9 neighbour attains 25.
    Rounds 8–12 (D9 branch, target rank 26): all full images, all pure-sign images (kernel bound
    k ≤ 25 − b), all non-sign images of rank ≥ 19 and several subimage ranges are excluded with
    independent certificates; non-sign images of rank 7–18 remain open. D8 and E7 not started.
  - **K14 (non-lattice, c = 32–48).** No construction exceeds 5c/8. Pure affine simple-current
    extensions are lattice VOAs; all even-A inversion orbifolds obey the bound; arbitrary C4,1^8
    and C2,1^16 extensions have exact rank 30 and 25; an E8,1 spectator adds exactly 5; both
    compensated diagonal VOAs (A1,2^10 E7,1 A2,1 C^5 and the weight-ten example) have full rank
    ≤ 20 at c = 32 and ≤ 25 at c = 40. Open: other affine extensions, mixed/odd-A root systems,
    general order-three and diagonal orbifold families.
  - **Lean (Aristotle rounds 3–4, ported to v4.35).** New theorems: L under integral
    half-projectors with a toral defect; L when all bits vanish; the weighted sign-code branch;
    Chevalley–Warning anisotropy and type-zero extension at maximal rank; existence and structure
    of a minimal counterexample. Rounds 5–7 add F₂ quadratic forms (Arf invariant, maximal
    singular subspaces, Lagrangians via Gauss sums), 2-elementary discriminant/overlattice theory,
    Milgram's formula for positive-definite 2-elementary even lattices (Gauss sum positive iff
    8 | rank, via the theta functional equation), the lattice step of the projected cut, and
    `gap_bound_iff` (L at an instance is equivalent to K11's bound b ≤ c/8 + δ). Rounds 8–9 prove
    block peeling (8r ≤ 5m + 8r_U when L holds at the smaller charge), overlattice invariance, and
    the reduction `lattice_core_L_of_route_blocks`: at a minimal counterexample, L follows from
    (A) dual-toral transport across projected cuts, (B) evenness of all character projections,
    (Mod8) character ranks 0 or 4 mod 8, a rank-four block transport, and `LHoldsOnBlocks8`
    (L for block-diagonal Gram matrices with 8×8 blocks, itself open in Lean; K11's E8^t result
    is a paper/computer proof). An explicit E8 ⊥ E8 toral action shows K12's toral-image step needs
    the transport construction. Round 10 proves that isometries of 8×8 even-unimodular block Gram
    matrices permute blocks, D* = ½M, (Mod8) from evenness (B), and Statement L at c = 8 assuming
    (B) at charge 8. The remaining core is (B) itself: K12 shows a minimal counterexample must
    *fail* projected evenness, so the route closes exactly when that failure is excluded.
    Round 11 shows the type-zero quantity is automatically ≡ 0 mod 4 (one bit per element),
    proves a mod-4 van der Blij congruence, and gives a kernel-checked F₂⁵ action on E8 with
    8r = 5c and an odd projection: (B) needs strict violation or minimality, not just the
    hypotheses of L. Round 12 proves uniqueness of the even unimodular rank-8 lattice (Minkowski
    → orthogonal root frame → self-dual weight-≥4 code = extended Hamming → E8). Round 13 proves
    **Statement L at c = 8 unconditionally** (`LHoldsAt_eight`): transport along integral
    equivalences, the 240 roots, a classification of involutive isometries of E8, and a
    weight-one trace bound trc(a) ≤ −4 for every nonzero type-zero element, so
    0 ≤ 248 − 4(2^r − 1) gives r ≤ 5. The trace argument does not extend to E8^t with t ≥ 2.
    Round 14 proves L on E8^t when every block projection is anomaly-free (and for t = 2 when one
    is), additivity of the anomaly over blocks, and the swap reduction r ≤ r₁ + 1; t = 2 is
    reduced to the E8 2-rank bound r ≤ 9 plus the doubly-anomalous block-preserving case.
    Round 15 proves the E8 2-rank bound for images of size ≤ 16 (b ≤ 4) and assembles general t:
    with `E8RankBound` (open only for b ≥ 5) and the block-preserving case, L holds on E8^t for
    every t; actions moving every block satisfy r ≤ 5t outright. Round 16 makes the c = 8 trace
    exact (trc = −8 for type-zero elements, 24 otherwise) and shows `E8RankBound` ⟺ every rank-8
    image satisfies b + dim fix ≤ 9. Round 17 reduces `E8RankBound` to frame-monomial actions on
    E8 (the group fixes one of the 135 singular classes of E8/2E8, conjugated to 2e₁), i.e. to
    elementary subgroups of 2⁷:S₈. Rounds 18–19 **prove `E8RankBound`** (`R19.e8RankBound`: every
    lifted action on a rank-8 even unimodular lattice has r ≤ 9) with a kernel-checked certificate
    (3,301 nodes, sound checker); hence L on E8^t for every t reduces to the block-preserving case
    alone (`LHoldsOnBlocks8_of_blockPres`). Round 20 reduces the block-preserving case for
    E8 ⊥ E8 to excluding one E8 configuration, (r, dim radical) = (8, 3)
    (`LHoldsOnBlocks8_two_of_no_exceptional`). Round 21 reduces that configuration to `NoP53` (no
    rank-5 action on E8 with type-zero set {x₃ = x₄ = 0}; `R21.h83_of_noP53`), and Round 23 proves
    `NoP53` when the type-zero subgroup acts trivially (`R23.noP53_of_toralU`). K15 (gpt-6-astra) gives
    a paper proof of the remaining case with exact finite checks (`b905_prove_kill/K15_nop53_proof`):
    the explicit E8 root Lie algebra, dim g^A = dim g^U = 24, and a pointwise stabilizer of order 16
    in Spin(16)/⟨c⟩ that cannot hold the faithful group of order 32. Aristotle then proved `NoP53` in
    Lean by a frame-based route (Rounds 24–26), so **Statement L holds on E8 ⊥ E8**
    (`R28.LHoldsOnBlocks8_two`, verified on v4.35 with standard axioms only). Round 29 reduces the
    block-preserving case on any number of E8 blocks to one E8 statement, `AffH83` (no 3-dimensional
    affine radical of the anomaly bit at rank 8), and Round 30 proves `AffH83`: **Statement L holds on
    E8^t for every t** (`R30.LHoldsOnBlocks8_all`, verified on v4.35 with standard axioms only).
    Rounds 31–34 (Aristotle, ported and verified on v4.35 with standard axioms only) add split
    additivity, Statement L on D16⁺ (`R33.LOnD16_holds`) and a Blichfeldt root-frame classification at
    rank 16, so **Statement L holds at every c < 24** (`R34.LHoldsAt_lt_twentyfour`): a minimal lattice
    counterexample needs c ≥ 24. At c = 24, Rounds 35–36 prove L on D24⁺, E8³ and E8 ⊕ D16⁺ and reduce
    `LHoldsAt 24` to the remaining Niemeier lattices with roots and Leech; Round 38 shows frame
    representations alone cannot bound the sign kernel (verified on v4.35).
    On N(A1^24), Rounds 39–40 prove the diagonal (sign-only) case r ≤ 15 in a Lean model with the
    trio of octads attaining 15; exact searches bound the five remaining M24 types by 15 (Round 41,
    not formalized). At c = 32, three explicit lattices with roots D20 D12, D18 E7², D16 D8² carry
    anomaly-free actions with exactly r = 20 = 5c/8 (Round 42); r = 21 on them is open.
    `lattice_core_L` (general c) remains the only `sorry`. Unconditional transport to elementary glue fails. All 8,283,458 subspaces of the Barnes–Wall Q₉ image family
    were excluded.
- **Large c (K2).** Barnes–Wall has asymptotic slope 1/2. Non-product actions reach rank 18 at
  c = 32 and rank 66 at c = 128, below 5c/8. Orbifold positivity gives n ≤ c (slope 1).
- **Proof attempt (K3).** No general proof. Assuming positive non-vacuum orbifold modules gives
  n ≤ c − 3. The full real-sector bootstrap gives no finite bound at c = 24, 32 or 40, so the
  integrality of individual sectors is the unresolved obstruction.

## Other results of these rounds

- **Round 9 thread A** (structural open problems): 12 cards, no flagship. Example: SU(2)₈ has
  finite B₃ generator images but fails property F.
- **Round 9 thread B** (topological-order physics): 13 cards, with B905 the best.
- **Round 10 thread B** (envelope mining over 4,836 category presentations): 12 envelopes, no
  flagship.

## Files

- `common.txt`: the shared round-9 brief.
- `round9_threadA/`, `round9_threadB/`, `round10_envelope_mining/`: the card and mining runs.
- `round10_B905_decision/`: the decide run, with the c = 8 and c = 16 proofs and 7 Niemeier exclusions.
- `round11_B905_validity/`: the Monster 2-rank audit, 23 Schellekens exclusions and the Barnes–Wall check.
- `round11_B905_generality/`: the odd-prime law, the code analogy, the novelty audit and the significance assessment.
- `independent_check/`: the main workflow's E8 verification.
- `b905_prove_kill/`: the prove-or-kill campaign (K1–K8 reports and scripts; the Lean core in `lean_B905/`).
