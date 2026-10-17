# Modular ρ–σ law (A619): an AI-proposed conjecture and its refutation (program search rounds 6–7, 2026-10-17)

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

**Corrected form (A619′, under decision in round 8).** |ρ(C)| ≤ 3σ(C) − 1 for non-pointed
integral modular C. The coefficient 3 is forced. For untwisted doubles of metanilpotent groups
it follows from Casolo–Dolfi's |ρ*| < 3σ*.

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

## Files

- `common.txt`: the shared round-6 brief.
- `round6_threadA/`, `round6_threadB/`, `round7_threadB/`: the card-drawing runs.
- `round7_A619_decision/`: the A619 decide run, including the explicit counterexample in `results/counterexample.json`.
- `independent_check/`: the main workflow's independent verification.
