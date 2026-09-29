## Session 42 (2026-09-29): referee of the square-moment obstruction

Run `tqft-mult-42-20260929-052234`, 10 of 12 slots, exit 0. The brief asked
for an adversarial referee of session 40's obstruction, using a fresh
implementation.

- **Steps 1-4 confirmed.**
  1. The induced unit has two distinct multiplicity-one summands, 1 and V,
     with F(V) = 1 + k rho, and k is an integer.
  2. The spherical dimensions inherited on K are d_c. The integral
     subcategory's centre makes t_j Galois-equivariant. Conjugation by a
     quadratic automorphism extends to a common cyclotomic field, so the
     argument does not need sigma_2.
  3. Both removed summands have twist 1. The remaining weights are
     nonnegative rational squares, even without pseudo-unitarity.
  4. The session obtained (A_0, B_0, C_0) = (2N^2, N kappa, 2N + kappa^2)
     independently, which gives the stated W.
- **A flaw found and repaired.** The certificate over Q(sqrt10) used for
  R(C4, 12) and R(C2 x C2, 12) is not bounded by 1 on every root of unity: it
  takes the value 3/2 at a primitive cube root. The main workflow confirmed
  this value by hand. A repaired functional still excludes both rings.
- **Other certificates confirmed** for every conductor: R(C5, 20) at
  203 > 202, where the other indicator branch needs 295, and R(C7, 28),
  R(C4, 16), R(C6, 18), R(Rep S3, 18), R(C3, 12), R(C1, 2), R(C1, 4) and
  R(C2, 4).
- **Controls survive:** both Izumi R(C3, 6) solutions, Fibonacci and
  Yang-Lee, R(C2, 2), R(C_n, n) for n = 3..7, R(C2 x C2, 4), and
  Tambara-Yamagami for C2, C3, C5.

Evidence: `method-experiments/referee-final-audit/v0001/experiments/0001`.

