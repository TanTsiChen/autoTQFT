# Multiplicity amplification cap: an AI-proposed conjecture and its AI-found counterexample (2026-10-16)

These are inert, claim-scoped copies of the records of a search for a flagship conjecture
about TQFTs. The search ran gpt-6-astra at maximum reasoning effort through `codex exec`,
and the Aristotle automated prover (Harmonic) produced Lean proofs. Machine-local paths,
host settings and account identifiers are replaced by placeholders. Nothing here is a
live owner, a test or an entry point.

In short: an AI proposed a cap on how much fusion multiplicity an anyon condensation can
create. Aristotle showed in Lean that the fusion-ring identities alone do not imply it.
A second AI run then found a realized counterexample in D(S6), which the main workflow
checked independently by a different method. A corrected bound, using restricted-module
lengths instead of the length of the algebra, is proved in Lean.

## The conjecture (card C15, round 2)

Let C be a unitary modular category, A a connected étale algebra, and C_A the fusion
category of right A-modules (all wall sectors). The conjecture states

    M(C_A) ≤ L(A) · M(C),

where M is the largest fusion multiplicity and L(A) = Σ_k [A : X_k] is the length of A,
counted with multiplicity. It held on 15 exact boundary rings: E6, E8, G2_3, G2_4, SU(3)_5
and D-series cases, with equality for E6 and nine D-series cases.

## Verdict: REFUTED by a realized condensation (round 3)

Take C = D(S6) = Z(Vec_{S6}) and A = Fun(S6/S5). This is the permutation representation on
six points, 1 ⊕ V_std, so L(A) = 2. It is a connected étale algebra in Rep(S6) ⊂ Z(Vec_{S6})
with trivial twists. Its module category is the category of S5-equivariant objects of
Vec_{S6} under conjugation:

    C_A ≃ (Vec_{S6})^{S5}.

Take the wall simples

- X: the free S5-orbit of all 120 six-cycles;
- Y: the free S5-orbit of all 120 five-cycles through the fixed point.

Both carry the trivial stabilizer representation. Then

    [X ⊗ X : Y] = 40  >  26 = L(A) · M(D(S6)),   since M(D(S6)) = 13.

Because both orbits are free, the coefficient 40 is the number of ways to write a fixed
5-cycle through the fixed point as a product of two 6-cycles.

**Independent check:** `round3_C15_kill/independent_check/` contains the main workflow's
check, which shares no code with the proposer's:

- `s6_count.py` counts the factorizations by brute force over S6, giving 40, and confirms
  that S5 acts freely on both orbits.
- `dg_maxmult.py` computes M(D(S_n)) from the trace formula for Drinfeld-double fusion
  coefficients. It builds the centralizer character tables with Burnside's class-matrix
  eigenvector method, not the proposer's Murnaghan–Nakayama route. It gives
  D(S3) = 1, D(S4) = 2, D(S5) = 5 and **D(S6) = 13** (`s6_max.txt`).
- `verify_witness.py` checks Aristotle's ring-level witness (below).

Proposer records: `round3_C15_kill/C15_PROOF_OR_KILL.tex`, the standalone integer
verifier `scripts/s6_integer_kill.py`, and `results/S6_independent_certificate.json`. The
earlier searches (untwisted Fun(G/H) in D(S3), D(A4), D(S4), D(A5), D(SL(2,3)), and
doubly transitive actions) are in `results/`. Result files over 500 KB stay
machine-local. The first proposer run ended on an upstream rate limit, and `prompt2.txt`
is its continuation.

## What is proved in Lean (`lean_C15/C15.lean`)

The file uses Lean 4 with Mathlib v4.35.0-rc3. Aristotle wrote the proofs against
statements written by the main workflow, and the main workflow rechecked them locally.
Every result uses only `propext`, `Classical.choice` and `Quot.sound`; finite checks use
`decide +kernel`.

C15 is formalized on finite fusion data: based rings for C and C_A, the multiplicity
vector of A, and the free-module matrix F. The data satisfy the identities of every
actual condensation: F is a ring map, Hom(Fx, Fy) = Hom(x, y ⊗ A), the module identity
U(F(x) ⊗_A m) = x ⊗ U(m), and dominance. Proved:

- `CondData.unit_column`, `CondData.lifted_hom_bound` and `c15_trivial`.
- **`not_c15_ring_level`:** these identities do not imply C15. The witness is a rank-6
  multiplicity-free ring with A = 1 + X, whose module ring is ρ² = 1 + 3ρ. That ring has
  no categorification (Ostrik's rank-2 classification), so this witness alone does not
  refute C15. The D(S6) example does.
- **The corrected bound `CondData.maxMult_le_module_length`:**

      M(C_A) ≤ M(C) · max_ν len U(m_ν).

  It is stated on data that every actual condensation supplies, so it holds for all
  condensations. The flaw in C15 is the use of the length of A in place of the lengths
  of the restricted modules.

`c15_ring_level` stays as `sorry`; it is false. The D(S6) refutation itself is not
formalized. The count of 40 is a finite permutation count that the kernel could check.
M(D(S6)) = 13 and the identification C_A ≃ (Vec_{S6})^{S5} would be larger projects.

## Rounds and files

- `common.txt`: the shared brief.
- `round2_threadB2/`: 21 cards, including C15. `FLAGSHIP.tex` gives its original evidence.
- `round3_C15_kill/`: the counterexample, its proof, scripts and certificates, and
  `independent_check/`.
- `round3_C15_proof_attempt/`: a parallel proof attempt, stopped once the counterexample
  was confirmed.
  - It found a restricted result (M(C_A) ≤ M(C) when the wall has rank two).
  - It found that α^± take values in A-bimodules, so that route needs correction.
  - Its Lean drafts (`C15Finite.lean`, `C15_Extended.lean`) were not reviewed or
    adopted.
- `lean_C15/`: the Lean file, the Aristotle prompt, its summary and status, and the
  lakefile.
