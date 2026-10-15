# Multiplicity amplification cap: an AI-proposed conjecture (program search round 2, 2026-10-16)

These are inert, claim-scoped copies of the records of thread B2, from round 2
of a two-thread search for a new flagship conjecture about TQFTs. The search
ran gpt-6-astra at maximum reasoning effort through `codex exec`, and this
thread was told to avoid the weakly-integral and Witt-class territory that
round 1 had already explored. Machine-local paths and host settings are
replaced by placeholders. Nothing here is a live owner, a test or an entry
point, and the conjecture below is **not a theorem**.

## The conjecture (card C15)

Let C be a modular category and A a connected étale algebra in C. Write
M(·) for the maximum fusion multiplicity, including all wall (non-local)
sectors of the condensed category C_A, and L(A) = Σ_i [A : X_i] for the length
of A. Then

    M(C_A) ≤ L(A) · M(C).

The linear scaling in L(A) is sharp on the tested cases.

## Evidence and status

- **Weak evidence.** Ten tested cases follow from the simple-current argument;
  five exceptional boundary rings give independent exact tests.
- **Most likely kill:** a length-two condensate that is not a simple current,
  in a multiplicity-free bulk, producing a boundary coefficient of 3.
- **Novelty:** the literature check was targeted, not exhaustive, so novelty
  is not established. An existing theorem about tensor functors could already
  imply it.
- **Neighbouring cards:** C14 (the simple-current amplification cap) is KNOWN
  (induction bound), and C21 (a square-root cap) is REFUTED (2 > √2).

## Contents

- `common.txt`: the shared brief.
- `round2_threadB2/`: prompt, `CARDS.md` (21 cards, each with exact test data
  and a verdict), `FLAGSHIP.tex`, the final message, a reproduction README,
  scripts and results.
