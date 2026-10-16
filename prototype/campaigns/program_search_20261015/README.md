# Genus growth-ratio law: an AI-proposed conjecture and its AI-found counterexample (2026-10-15/16)

These are inert, claim-scoped copies of the records of a search for a flagship conjecture
about TQFTs. The search ran gpt-6-astra at maximum reasoning effort through `codex exec`,
and the Aristotle automated prover (Harmonic) produced Lean proofs. Machine-local paths,
host settings and account identifiers are replaced by placeholders. Nothing here is a
live owner, a test or an entry point.

In short: an AI proposed a new-looking law for ground-state degeneracies under anyon
condensation. It survived 267 exact tests and a decision round, and most of its theory
was formalized in Lean. A second AI run then found an explicit, realized counterexample,
which the main workflow checked independently. A weaker form, the eventual law, is
proved.

## The conjecture (card A13, round 1)

Let C be a unitary modular category, A a connected étale algebra, and D = C_A^0 the
condensed phase. Write Z_g(X) = Σ_x (dim X / d_x²)^{g−1} for the Verlinde ground-state
degeneracy on a closed genus-g surface. The conjecture says that for every g ≥ 1,

    Z_{g+1}(C) · Z_g(D)  ≥  Z_g(C) · Z_{g+1}(D).

In words: the degeneracy grows with genus no faster in the condensed phase than in the
parent. Several neighbouring statements are known to fail:

- Fixed-genus monotonicity under condensation is false: the rank goes 8 → 9 for
  D(S3) → D(Z3), and genus two goes 280 → 289 for SO(17)_2.
- The g = 0 analogue (the rank) is false for the same reason.
- Dimension bookkeeping alone does not imply it (round 2).

## Verdict: REFUTED by a realized condensation (round 3)

Let L = ⟨r, s | r²⁰ = s² = 1, srs = r⁻¹⟩ be the dihedral group of order 40. Let
π : L → C₂ send r ↦ 1 and s ↦ 0, and let H = ker π, the dihedral group of order 20.
Define

    G = { (g_1, …, g_25) ∈ L²⁵ : π(g_1) = … = π(g_25) },   |G| = 2 · 20²⁵.

H²⁵ is normal in G with index 2. Condensing A = Fun(G/H²⁵), a connected étale algebra of
dimension 2 in Z(Vec_G), gives the local category Z(Vec_{H²⁵}) (Gelaki–Naidu–Nikshych).
At genus one,

    Δ_0 = Z_2(C) Z_1(D) − Z_1(C) Z_2(D)
        = 2¹⁹⁹ (15 · 1600²⁵ + 16 · 1252²⁵ − 7 · 1651²⁵)  <  0     (≈ −10¹³⁹).

**The counterexample is concrete:** an explicit finite group, an explicit algebra and
exact integers. It is also very large: rank D(G) = (64²⁵ + 7 · 52²⁵)/2 ≈ 7.4 × 10⁴⁴, and
the child has larger rank, 64²⁵ ≈ 1.4 × 10⁴⁵. No S-matrix is written down. All quantities
follow from Z_g(D(K)) = |Hom(π₁(Σ_g) × ℤ, K)| / |K|. Hom-counts into G factor through
the 32 (genus 2) or 8 (genus 1) parity patterns, so only counts in the 40-element group L
are needed.

**Independent check:** `round3_A13_kill/independent_check/verify_kill.py` counts
homomorphisms into L by brute force. It reproduces the closed form exactly, gives
rank D(H) = 64 (the known formula), and shows that A13 holds for 1 and 2 coordinates and
first fails at 25.

**Mechanism:** an independent Deligne product preserves A13, but the coordinates here
share one parity. This fiber product puts a sum over parity patterns outside the 25th
power, and a small adverse sector weight compounds. Replacing 20 by 2n gives an infinite
family. Its smallest failure is the one above (n = 10, k = 25); the next are
(n, k) = (12, 27) and (8, 28). See `round3_A13_kill/A13_PROOF_OR_KILL.tex`.

## What survives: the eventual law, and the Lean formalization

`lean_A13/A13.lean` is Lean 4 with Mathlib v4.35.0-rc3. Aristotle wrote the proofs
against statements by the main workflow. Three proofs were adapted by the main workflow
from Aristotle's Lean v4.28 build to this toolchain; the statements are unchanged. Every
result below uses only `propext`, `Classical.choice` and `Quot.sound`:

- the moment identity Δ_t = Σ_{i,α} (x_i − y_α)(x_i y_α)^t, log-convexity of each
  spectrum, and the ratio form;
- A13 for separated spectra and for a pointed child (genus one suffices);
- closure under Deligne products and composition of condensations;
- the odd-metaplectic family SO(N)_2 → Vec_{Z_N} at every genus;
- the bookkeeping counterexample (Δ_0 = −7056);
- for unitary modular branching data (S_C b = b S_D, b_{0α} = δ_{0α}, matched twists):
  - the vacuum row and the support inequality b_{iα} ≠ 0 ⇒ y_α ≤ x_i;
  - the case dim C = dim D;
  - A13 when every d_i ≤ dim A;
  - **the eventual law: Δ_t ≥ 0 for all sufficiently large t** (`a13_modular_branching_eventually`).

Two statements remain `sorry`: the universal law `a13_modular_branching` and its negation
`not_a13_modular_branching`. The negation is true: the realized counterexample above
gives modular branching data violating the law. It is not formalized, because that
datum has rank about 10⁴⁵. A Lean certificate would instead check the finite hom-counts
in L, with the Dijkgraaf–Witten hom-count formula as a cited input; that has not been
done.

## Rounds and files

- `common.txt`: the shared brief.
- `round1_threadA/`, `round1_threadB/`: 43 cards with exact data, including the A13
  proposal and survivors of the weakly integral (Etingof–Nikshych–Ostrik) type, which
  are not claimed as new.
- `round2_A13_decision/`: kill attempts over 122 records. Dimension bookkeeping and a
  realized fusion-level analogue are shown insufficient.
- `round3_A13_kill/`: the counterexample, its proof, scripts and exact certificates,
  plus the main workflow's independent check.
- `lean_A13/`: the Lean file, the Aristotle prompt, its summary and status, and the
  lakefile.

## Novelty check (2026-10-16; targeted, not exhaustive)

Web searches found no prior statement of the growth-ratio comparison between the parent
and child theories. Searched: the Verlinde formula; ground-state degeneracy with
boundaries and defects (arXiv:1408.0014, arXiv:1901.08285, arXiv:2311.00746);
condensation surveys (arXiv:1307.8244, arXiv:1706.04940, arXiv:2312.16317); and
rank-increase examples (arXiv:1805.00032, arXiv:2101.02218, arXiv:2209.11119). The
folklore "condensation reduces the degeneracy" was already false at fixed genus, and
the counterexample shows that the growth-rate version also fails at a fixed genus,
holding only eventually.
