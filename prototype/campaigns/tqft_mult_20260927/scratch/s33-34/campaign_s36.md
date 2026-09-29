## Session 36 (2026-09-29): the braided gap for odd m

Run `tqft-mult-36-20260928-234607`, 10 of 12 slots, exit 0. The brief
targeted the sector that session 34 left open for pseudo-unitary categories
(odd m, |s| = 1), then non-pseudo-unitary and non-pivotal categories. BG
remains UNRESOLVED.

- **m = 3 with trivial twist.** In a ribbon fusion category whose categorical
  dimensions are its FP dimensions, a self-dual X with m = 3 and
  theta_X = 1 has d_X >= 4. This is a proposer-level argument that the main
  workflow did not re-derive:
  - 3 < d < 4 forces s = 1 and a residual trace of zero.
  - Then h >= 3 makes <X> symmetric, and h = 2 contradicts the central C2
    descent.
  - Finally h = 1 needs two residual simples of dimension sqrt2. That
    forces d^4 - 6d^3 + 7d^2 + 6d - 7 = 0, whose Galois group D4 is not
    abelian, contradicting cyclotomicity.
- **Galois extension of the braid-trace bound.** Apply a field automorphism
  sigma to the trace identity. Conjugated dimensions are characters of the
  fusion ring, so |sigma(q_Z)| <= d_Z, and conjugated twists are still roots
  of unity. Hence
  d_X (d_X - m) >= |sigma(q_X)| |sigma(theta_X) - s sigma(rho)|.
  If some conjugate of the categorical dimension q_X of X has modulus d_X,
  the parity bound follows. Only X needs this; the whole category need not
  be pseudo-unitary. The main workflow checked this argument. A universal
  shortcut through a positive Galois conjugate fails: Fibonacci x Yang-Lee
  has no pseudo-unitary Galois conjugate, though it is not a BG
  counterexample.
- **Controls.**
  - Rep(A4) and the SU(3)_3 adjoint attain equality (m = 2, s = 0).
  - The SU(3)_4 and SU(3)_5 adjoints are strict.
  - Rep(F_q x| F_q^*) has m = q - 2, d = q - 1 and s = 1 for odd q, so the
    remaining sector (odd m, |s| = 1) contains categories with equality.
  - The Haagerup centre object x6 has m = 1 and is outside the hypothesis.

  These controls also showed that the suggested tighter bound
  |E| <= R + h - |A| fails on Rep(A4); the correct form is |E| <= R + |A|.
- **Remaining.** Other twists at m = 3, odd m >= 5, and non-pseudo-unitary or
  non-pivotal categories in general.

Evidence: `method-experiments/braided-gap-odd-final-ledger/v0001/experiments/0001`.

