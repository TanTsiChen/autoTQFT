## Session 33 (2026-09-28): proof attempt on the near-group core of MB

Run `tqft-mult-33-20260928-224717`, 12 of 16 slots, exit 0. The brief asked for
an exclusion of any single near-group ring R(G, kn) with k >= 3, starting with
R(Z4, 12) and R(Z5, 15). No category was constructed and no target was
decided at the owner boundary.

- **Proposed exclusion of R(C5, 15), pseudo-unitary case.** Here
  d = (15 + 7 sqrt5)/2, D = 10 + 15 d and Norm(D) = 1225 = 5^2 7^2. The
  proposed argument:
  1. Induction to the centre, quadratic Galois symmetry and integrality force
     the central dimension inventory 5[1] + 5[1+3d] + 10[2+3d], so all five
     invertibles lift centrally.
  2. A symmetric central C5 would de-equivariantize to a simple of dimension
     d/5, whose norm -1/5 is not an integer.
  3. Otherwise, after factoring off the nondegenerate pointed C5, 20 twists
     remain. The first two Frobenius-Schur indicator identities force
     (R1, R2) to be one of (-15, 13), (-15, -1), (6, -22), (6, -8).
  4. By the Cauchy theorem, twist orders involve only the primes 5 and 7. For
     such orders the normalized trace mu(e)/phi(e) is at least -1/4, so each
     rational moment of 20 roots is at least -5. That contradicts every pair.

  Two separately written exact implementations replayed the arithmetic, and
  the main workflow re-checked the norms and the -1/4 bound. The categorical
  steps (the central inventory, the "Galois vacuum", the descent) have not
  been reviewed. The session called this a proposal, not a theorem. It was
  sent to the audit in session 35.
- **Other targets.**
  - R(C4, 12) reduces conditionally to two rank-four based rings with
    h^2 = 1 and hX = Xh = Y, where X^2 = 1 + 3X + 3Y or h + 3X + 3Y.
  - For R(C6, 18), 146 central dimension inventories survive.
  - For R(C7, 42), R(C7, 70) and R(C3 x C3, 27), only the necessary
    dimension types were generated. For R(C7, 42) an integral two-moment
    relaxation also has a witness.

  All of these are UNRESOLVED.
- **General lemma.** A rational sum of r roots of unity whose orders have
  prime support in P is at least r min(0, min over S of (-1)^|S| / prod over
  p in S of (p - 1)), where S ranges over subsets of P.

Evidence: `method-experiments/obstruction-adversarial-replay/v0001/experiments/0003`.

## Session 34 (2026-09-28): proof attempt on the braided dimension gap

Run `tqft-mult-34-20260928-224720`, 12 of 12 slots, exit 0 (one
implementation failure, repaired and rerun). BG remains open. No
counterexample was found.

- **Braid-trace bound.** Suppose a ribbon fusion category has categorical
  dimensions equal to its FP dimensions, for example the canonical ribbon
  structure of a pseudo-unitary braided category. Let X != 1 be self-dual
  with m = N_XX^X >= 2, and let s = m_+ - m_- be the signature of c_{X,X} on
  Hom(X, X (x) X). Then d_X >= m + ||s| - 1|.
  - Proof: take the trace of c_{X,X} channel by channel,
    theta_X d_X = s rho d_X + E with rho^2 = theta_X^{-1}. Every other channel
    eigenvalue has modulus 1, so |E| <= d_X (d_X - m).
  - The main workflow checked the proof.
  - Corollaries:
    - BG holds whenever m is even.
    - A scalar self-channel braid gives d_X >= 2m - 1.
    - |s| >= 3 gives d_X >= m + 2.
    - A pseudo-unitary counterexample needs odd m >= 3 and |s| = 1.
  - Rep(A4) attains the bound (m = 2, s = 0, d = 3).
  - A Fibonacci/Galois control shows that the positivity hypothesis cannot
    be dropped by relabelling dimensions.
- **Small-rank census.** For generated rank <= 6 and m = 2..5, two
  independently organized exact enumerations agree on 78 necessary
  generator graphs. They give 27 marked commutative based-ring cases with
  h + R_X < m + 1. All 27 are excluded as braided, but the exclusions rest on
  cited theorems:
  - 16 near-groups, by Thornton;
  - seven with a non-abelian FP splitting field;
  - four by a central C2 quotient to a forbidden near-group.

  These are proposer-level calculations, not owner-certified proofs.
- **Side question.** Whether d_X >= m + 2 for non-integral d_X remains
  unresolved. It holds when |s| >= 3.

Evidence: `method-experiments/braided-gap-final-proof-audit/v0001/experiments/0001`.

