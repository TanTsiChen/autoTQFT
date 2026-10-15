# Genus growth-ratio law: an AI-proposed conjecture (program search, 2026-10-15/16)

These are inert, claim-scoped copies of the records of a two-thread search for
a new flagship conjecture about TQFTs. The search ran gpt-6-astra at maximum
reasoning effort through `codex exec`. Machine-local paths and host settings
are replaced by placeholders. Nothing here is a live owner, a test or an entry
point, and the conjecture below is **not a theorem**.

## The conjecture (card A13)

Let C be a unitary modular category, A a connected étale algebra in C, and
D = C_A^0 its category of local modules (the condensed phase). Write
Z_g(X) = Σ_x (dim X / d_x²)^{g−1} for the Verlinde ground-state degeneracy on a
closed genus-g surface. Then, for every g ≥ 1,

    Z_{g+1}(C) · Z_g(D)  ≥  Z_g(C) · Z_{g+1}(D).

In words: under condensation, the degeneracy grows with genus no faster in the
child than in the parent. The comparison is between the two theories at the
same genus.

Why the statement is not empty:

- **Fixed-genus monotonicity is false.** The torus degeneracy (the rank) can
  increase under condensation, for example D(S3) → D(Z3) (8 → 9) and SO(N)_2
  with the vector boson condensed. Genus two also fails: SO(17)_2 gives
  280 → 289 (round-1 card A12).
- **The g = 0 analogue fails.** At g = 0 the ratio Z_1/Z_0 is the rank, so the
  rank examples above violate it.
- **The large-g limit is trivial.** As g → ∞ the law follows from the drop of
  the global dimension by (dim A)².
- **The law is not a consequence of the dimension identities alone.** A
  realized fusion-level analogue violates it, with cross-product −24,300
  (round 2).

## Evidence and status

- **Exact checks:** exact certificates for all genera on 145 unitary
  condensation records in round 1 and 122 in round 2. Round 2 covered
  exceptional conformal-embedding algebras, subquotients of Drinfeld centres and
  diagonal algebras of products.
- **Proved:** a moment reformulation, sufficient cases, eventual positivity and
  Galois invariance (`round2_A13_decision/A13_DECISION.tex`).
- **Open:** the general case. The most likely way to kill it is a condensation
  that is not a simple current, with a nonpointed child and many small split
  objects.

## Novelty check (2026-10-16; targeted, not exhaustive)

Six web searches found no statement of a growth-ratio comparison between the
parent and child theories. Covered:

- the Verlinde formula and its decompositions;
- ground-state degeneracy on open surfaces and the defect Verlinde formula
  (arXiv:1408.0014, arXiv:1901.08285, arXiv:2311.00746);
- condensation surveys (arXiv:1307.8244, arXiv:1706.04940, arXiv:2312.16317);
- the rank-increase examples (arXiv:1805.00032, arXiv:2101.02218,
  arXiv:2209.11119);
- modulated lattice models where the degeneracy can increase (arXiv:2310.09490).
  These are a different setting and do not bear on A13.

The usual folklore says "condensation reduces the degeneracy", and that is
false at fixed genus. The statement looks new. Two risks remain: an elementary
proof, for example via a majorization of quantum dimensions under the
free-module functor, and a missed prior statement. No known open problem is
known to reduce to it.

## Contents

- `common.txt`: the shared brief.
- `round1_threadA/` (laws and no-go statements for physical constructions) and
  `round1_threadB/` (physics of operations): prompt, `CARDS.md` (20 and 23
  cards with exact test data), `FLAGSHIP.tex`, the final message, scripts, and
  results (files over 2 MB stay machine-local).
- `round2_A13_decision/`: the decision run on A13, with prompt,
  `A13_DECISION.tex`, scripts and results.

Round 1 also produced survivors that reduce to the known
Etingof–Nikshych–Ostrik question of whether weakly integral categories are
weakly group-theoretical (via Natale's theorem): A19, A20, B14 and B23. They
are recorded there and are not claimed as new.
