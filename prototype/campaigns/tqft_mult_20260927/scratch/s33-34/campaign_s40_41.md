## Session 40 (2026-09-29): an inventory-free obstruction for even parity

Run `tqft-mult-40-20260929-012906`, 12 of 12 slots (nine reports and three
corrected implementation failures), exit 0. The brief targeted the case left
open by Corollary 4.5: rank-one extensions R(K, kappa) with FPdim K = N even
or kappa even. The verdict is UNRESOLVED; the deductions are proof
proposals.

- **Identities.** Let C be spherical with ring R(K, kappa) and
  Delta = kappa^2 + 4N not a square. Write x = dim rho, x' = kappa - x and
  t_j = sum_c d_c nu_j(c). Then:
  - A_j = 2N t_j and B_j = kappa t_j for every j, and k = kappa/N is an
    integer.
  - The first two follow by applying to the aggregate equation at index j a
    Galois automorphism sigma_u that exchanges x and x', and subtracting
    the equation at index uj. This uses sigma_u(t_j) = t_{uj}, from the
    integral subcategory's own Galois symmetry.
  - The induced unit contains V with F(V) = 1 + k rho.
- **Square moments.** Put w_Z = (b_Z - k a_Z / 2)^2 >= 0 and remove the two
  twist-one summands 1 and V of I(1). Then
  P_j = sum_Z w_Z theta_Z^j = (x - x')(nu_j(rho) - k t_j / 2) - k^2/2,
  with total mass W = 2N + (N^2 - 1) k^2 / 2.
- **Main-workflow check.** The main workflow re-derived both identities and
  the value of W.
- **Obstruction.** Dual certificates, exact trace bounds over roots of unity
  of every conductor, show that no admissible configuration of twists
  realizes the forced moments within mass W. The certificates were replayed
  with a separate Gauss-polynomial and Ramanujan-sum implementation.
  | Ring | Lower bound vs mass W |
  |---|---|
  | R(C5, 20) | 203 > 202 |
  | R(C7, 28) | 680 > 398 |
  | R(C4, 12) | 251/2 > 151/2 |
  | R(C4, 16) | 192 > 128 |
  | R(C6, 18) | 345/2 > 339/2 |
  | R(Rep S3, 18) | 345/2 > 339/2 |
  | R(C2 x C2, 12) | 443/2 > 151/2 |

  | Control | Result |
  |---|---|
  | R(C3, 6) | survives (16 <= 22) |
  | R(C2, 2) | survives |
  | Fibonacci | survives |
  | R(C_n, n), n <= 7 | survive |
  | R(C3, 12) | contradiction recovered (Larson) |
  | R(C1, 2), R(C1, 4) | contradiction recovered (Ostrik) |
  | R(C2, 4) | proposed contradiction (20 > 10) |

  The certificates are not refereed, and some margins are one unit.

Evidence: `method-experiments/square-moment-independent-audit/v0002/experiments/0002`.

## Session 41 (2026-09-29): the braided gap at m = 3

Run `tqft-mult-41-20260929-012907`, 10 of 12 slots, exit 0. The session
applied the aggregate indicator method to BG. It found proposer-level
arguments, not checked in-house, for a braided pseudo-unitary (FP-positive
ribbon) category with a self-dual X, m = 3.

- **When d_X >= 4 holds.** Any one of the following suffices:
  - [Q(d_X) : Q] <= 2;
  - generated rank <= 6;
  - theta_X^3 = 1.
- **Local shape.** The residual constituents are reduced to
  X^2 = 1 + 3X + Y, with Y self-dual and phi <= d_Y < 3.
- **Rank <= 6 census.** Two enumerations agree on seven necessary matrices,
  and all seven are excluded.
- **Identity audit.** Raw twists need the denominator theta_{sigma-hat(0)}
  in the Galois action; SU(3)_4 rejects the formula without it. For a
  degenerate category, Z(C) cannot be replaced by C x C^rev.
- **Controls.** Rep(A4), the SU(3)_k adjoints, the affine groups q <= 11
  and the Haagerup centre all pass.
- **Remaining.** For m = 3, a violation needs dimension-field degree >= 3,
  generated rank >= 7 and theta_X^3 != 1. Odd m >= 5 with |s| = 1 remains
  open.

Evidence: `method-experiments/aggregate-gap-final-ledger/v0001/experiments/0001`.

