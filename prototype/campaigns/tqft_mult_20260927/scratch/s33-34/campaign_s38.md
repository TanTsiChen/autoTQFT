## Session 38 (2026-09-29): the near-group chain against real centres

Run `tqft-mult-38-20260929-003814`, 12 of 12 slots, exit 0. The brief asked
the session to test every intermediate claim of the session-33/35/37 chain
against the Drinfeld centres of near-group categories that exist, and to
write a referee-grade proof.

- **Validation.** No mismatch was found in the correctly scoped chain.

  | Category, data | Claims checked | Result |
  |---|---|---|
  | C3+3, both orientations | inventory, all three lifts, twists, Galois vacuum; R1 = R2 = (-1 +- sqrt(-7))/2; nu2 = 1 | match |
  | C5+5, C3^2 datum | same checks; (R1, R2) = (-2, -2); nu2 = 1 | match |
  | C5+5, both C9 data | same checks; (R1, R2) = (1, 1); nu2 = 1 | match |
  | C3+6, both orientations | WZW / local-module reconstruction; (R1, R2) = (-2 +- 4i, -2); nu2 = 1 | match; the odd-exponent step does not apply |

  For C3+3 and C5+5 the session regenerated Izumi's Cuntz data and computed
  every endpoint rotation spectrum. The exact eigenspace dimensions matched
  the reconstructed twist tables. At k = 1 the value nu2(rho) = 1 = k is what
  Theorem 4.4's elimination predicts.
- **Qualifications.**
  - Asserting nu2 = k without the odd-exponent hypothesis is false. For
    C3+6, nu2 = 1 while k = 2, because its twist exponent is 12.
  - For R(C5, 15), the inventory 5[1] + 5[1+3d] + 10[2+3d] is only the
    mixed part. The argument forces 100[d] as well.
  - The lifting lemma proves injectivity, not surjectivity. Full lifting for
    R(C5, 15) is proved separately.
  - Signed Galois symmetry of the normalized S-matrix is an extra standard
    dependency of the inventory chain. Theorem 4.4 does not use it.
- **Referee-grade proof.** A 25 KB self-contained proof proposal is in
  `method-experiments/referee-chain-report/v0002/experiments/0001`. It covers
  R(C5, 15) and the odd-prime, odd-k generalization under the lifting
  hypothesis, with explicit modular-data formulas and exact computations.
- **Gaps.** The full off-diagonal binding of S to the Cuntz data was not
  completed. Yu's identification of the centre and the Evans-Gannon formula
  locators were not retrieved independently.

