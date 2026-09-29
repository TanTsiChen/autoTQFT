## Session 35 (2026-09-28): adversarial audit of the proposed C5 exclusion

Run `tqft-mult-35-20260928-231334`, 12 of 12 slots, exit 0. The brief asked
the session to refute session 33's pseudo-unitary exclusion of R(C5, 15),
first by running the same chain on near-group rings known to be
categorified. The verdict is "repaired conditional outline". The exclusion
stays UNRESOLVED; it is neither confirmed nor refuted.

- **Controls.** The chain, written as a function of (G, m), excludes no known
  category. The table below lists each ring with the chain's output.

  | Ring | Known status | Chain output |
  |---|---|---|
  | R(C3, 6) | exists, unitary (Izumi Thm 10.19) | not excluded; 14 inventories |
  | R(C5, 5) | exists (m = n family) | not excluded; a moment witness |
  | R(C4, 4) | exists (m = n family) | degenerate branches remain |
  | R(C3, 3) | exists (m = n family) | not excluded; a moment witness |
  | R(C2, 2) | exists (unitary half-E6) | a fermionic branch remains |
  | Tambara-Yamagami | exists (m = 0) | argument does not apply |
  | R(C3, 9), R(C3, 12) | excluded by Larson | not excluded; the chain is weaker |

  One tempting generalization is wrong. Replacing "symmetric" by "Tannakian"
  for every group would falsely exclude the unitary R(C2, 2). For C5 there is
  no such problem, because a symmetric pointed category of odd order is
  Tannakian.
- **Steps.**
  1. The argument forces the mixed part of the central inventory. The pure
     part is one of 100[d], 51[d] + [7d] or 2[d] + 2[7d]. The session
     recomputed the induction as F(I(rho)) = 15 sum_g g + 235 rho.
  2. The symmetric branch survives for C5.
  3. The twist of the neutral A-object needs the Galois-vacuum and anisotropy
     argument; neutrality alone does not fix it. Freeness of the pointed
     factor selects 100[d]. All four metrics and both indicator signs
     reproduce the four (R1, R2) pairs.
  4. The trace bound was checked independently. The possible normalized
     traces are 1, -1/4, -1/6, 1/24 and 0. Since Norm(D^2) = 5^4 7^4, the
     prime 2 cannot enter.
- **What is missing.** The primary-text theorem locators and hypotheses were
  not verified. These are the induced unit and formal codegrees, the Galois
  action on T, the indicator formulas, descent, the spherical Cauchy
  theorem, and the scope of Schopieray's results.
- **Other targets.**
  - R(C4, 12) keeps degenerate and super pointed branches. A bosonic C2
    descent has a simple of dimension e = d/2 = 3 + sqrt10 with
    e^2 = 1 + 6e. That is only the minimal polynomial of a dimension, not a
    rank-two fusion rule, so Ostrik's rank-2 theorem does not apply.
  - R(C6, 18) allows 2 or 6 central invertibles.

Evidence: `method-experiments/c5-adversarial-audit/v0001/experiments/0001`
and `method-experiments/near-group-chain-controls`.

