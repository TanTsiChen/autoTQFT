# Modular ρ–σ law (A619): an AI-proposed conjecture, its refutation and correction (program search rounds 6–8, 2026-10-17)

These are inert, claim-scoped copies of the records of a two-thread search for a flagship conjecture
about TQFTs. The search ran gpt-6-astra at maximum reasoning effort through `codex exec`.
Machine-local paths are removed, and copies of literature texts stay machine-local. Nothing
here is a live owner, a test or an entry point.

## A619: the modular two-prime budget (round 6, thread A): **REFUTED**

For an integral fusion category C:

- ρ(C) is the set of primes dividing FPdim(X) for some simple object X;
- σ(C) = max_X |π(FPdim X)|, the largest number of distinct primes dividing a single simple dimension.

**Conjecture A619.** Every integral modular category satisfies |ρ(C)| ≤ 2σ(C). Equality
holds for D(S3), D(C_q ⋊ C_p) and SU(3)_3.

This is a categorical form of Huppert's ρ–σ conjecture.

- **Character degrees:** Huppert conjectured |ρ(G)| ≤ 2σ(G) for solvable groups. That case is
  open, and the best bound is 3σ.
- **Conjugacy class sizes:** the 2σ* version is false. Casolo–Dolfi built supersoluble
  metabelian groups with ratio tending to 3.

For an untwisted Drinfeld double, ρ(D(G)) = π(G/Z(G)) = ρ*(G), the class-size primes. The
dimensions are |cl(g)|·χ(1) with χ ∈ Irr(C_G(g)), so mixing class sizes with centralizer
character degrees could in principle raise σ above σ*. The decide round (`round7_A619_decision/`)
shows that it does not, for diagonal coprime semidirect products.

**Lemma.** For G = B ⋊ H with B a product of prime fields, H abelian of coprime order and acting
diagonally, the set of D(G) simple dimensions equals the set of conjugacy-class sizes.

**Counterexample.** G = (R × N) ⋊ (A × C), which is supersoluble and metabelian with Z(G) = 1:

- A = (Z/8)²;
- R is three blocks of five odd primes, 3 to 53, each block inverted through A/M for a
  maximal subgroup M;
- N_k = F_q for the twelve primitive covectors of A, where
  q = 48·∏q_k + 1 = 3779970376675449509041873 and the q_k are the primes 59 to 107;
- C = ∏ C_{q_k};
- |G| is a 339-digit number.

Its double D(G) has **|ρ| = 29 and σ = 13, and 29 > 26**. The literal Casolo–Dolfi family gives
ratios tending to 3, so no coefficient below 3 works for integral modular categories.

**Main-workflow independent check** (`independent_check/`, own code):

- `check_a619.py`:
  - checks that q and the q_k are prime;
  - enumerates all 64 elements of A together with every C-pattern on the fixed coordinates;
  - recomputes the maximum prime support of the class sizes: 13;
  - recomputes |ρ| = 29.
- `lemma_bruteforce.py` checks the mixing lemma by brute force. It builds D(G) dimensions from
  centralizer character tables, computed by Burnside's method, for three diagonal groups of
  orders 546, 3822 and 200. In every case the D(G) dimension set equals the class-size set.

## A619′: the corrected law (round 8 decision, `round8_A619P_decision/`): **PROVED-IN-CASES, open in general**

**Conjecture A619′.** Every NON-POINTED integral modular category satisfies |ρ(C)| ≤ 3σ(C) − 1.
Pointed categories must be excluded: for D(C2), |ρ| = σ = 0. The coefficient 3 is forced by the
Casolo–Dolfi doubles. Equality holds for D(S3).

- **Doubles.** Valid class-size bounds |ρ*| ≤ 3σ* − 1 carry over to twisted doubles and to
  centres of group-theoretical categories.
  - The metanilpotent case is unconditional, from Casolo–Dolfi.
  - The all-group case relies on Bettio's class-size theorem (J. Algebra), which has a 2026
    corrigendum. Its corrected scope could not be retrieved, so the general double case is
    stated as conditional.
- **Passes:**
  - standard integral Tambara–Yamagami examples;
  - Nikshych's 4p² Hopf-algebra centres;
  - SU(3)_3, which a cyclotomic-norm argument shows is the only non-pointed integral SU(N)_k,
    together with its Galois conjugates;
  - every non-pointed integral modular category of global dimension below 900.
- **Main-workflow check** (`independent_check/a619p_small.py`, own Burnside character tables).
  The bound holds for the doubles of S3, D8, A4, S4, D10, F20, A5 and F21. Equality holds for
  D(S3), D(A4), D(D10), D(F20) and D(F21).
- **Assessment.** This is a sharp and plausible law, but a modest one: for doubles it largely
  follows from group theory. It is not of flagship calibre. No novelty claim is made.

## Other results of these rounds

- **Round 6 thread A** (categorified finite group theory): 19 cards, 16 refuted, two
  corollaries, and A619. The best proved corollary: rank/FPdim ≤ 11/32 for non-pointed
  integral modular categories, with equality exactly when FPdim(C_ad) = 8 and all
  non-invertible simples have dimension 2.
- **Round 6 thread B** (1+1D generalized symmetry and the SymTFT): all 17 cards refuted.
- **Round 7 thread B** (3-manifold invariants and mapping class groups): all 17 cards refuted,
  for example:
  - lens spaces do not determine T³ partition functions (C4² against Q8 × C2);
  - D(C2) has genus-two mapping-class image Sp(4,2) ≅ S6.

- **Round 8 thread B** (routines: zesting, gauging, extensions, centres): 17 cards, 11 refuted,
  5 known, 1 unresolved.
  - The unresolved card is B816: every integral super-modular category has exactly eight
    integral minimal modular extensions. It reduces to the existence of one integral extension.
    Ostrik–Yu settle the weakly group-theoretical range. Its novelty is unestablished.
  - The large regenerable result `cyclic_doubles.json` (15 MB) is omitted from the branch.

**Outcome of rounds 6–8.** No new flagship of the budget's or A419's calibre. The concrete
products are:

- the A619 refutation, with an explicit verified counterexample and the sharp coefficient 3;
- the corrected law A619′, proved in cases;
- the unresolved question B816.

## Files

- `common.txt`: the shared round-6 brief.
- `round6_threadA/`, `round6_threadB/`, `round7_threadB/`: the card-drawing runs.
- `round7_A619_decision/`: the A619 decide run, including the explicit counterexample in `results/counterexample.json`.
- `round8_A619P_decision/`, `round8_threadB/`: the round-8 runs.
- `independent_check/`: the main workflow's independent verification.
