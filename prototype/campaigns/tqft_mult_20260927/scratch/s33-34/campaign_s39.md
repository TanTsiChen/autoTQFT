## Session 39 (2026-09-29): odd-order near-groups with odd k

Run `tqft-mult-39-20260929-003815`, 12 of 12 slots, exit 0. The brief asked
for a uniform proof of central lifting and an attack on even k. The session
found a stronger route that needs no lifting at all.

- **Theorem (report Theorem 4.4).** For a group G of odd order n and odd
  k >= 3, no pseudo-unitary fusion category has the near-group ring
  R(G, kn). The main workflow checked the proof line by line. It has not
  been refereed. The proof:
  1. Sum the Ng-Schauenburg indicator formula over the central simples Z,
     with F(Z) = sum_g u g + b rho and a = sum_g u. This gives
     A_j + d B_j = D sum_g nu_j(g) and B_j + d C_j = D nu_j(rho), where
     (A_j, B_j, C_j) are the theta^j-weighted sums of (a^2, ab, b^2).
  2. Since n is odd, sum_g nu_j(g) = 1 for j = 1, 2.
  3. D D' = n^2 (n k^2 + 4) is odd, so by the Cauchy theorem the twist
     exponent is odd. Also n(n k^2 + 4) = 5 mod 8, so the Galois
     automorphism sigma_2 squares every twist and sends d to d'.
  4. Eliminating gives B_2 = B_1 = nk, C_1 = k d' and C_2 = k d, hence
     nu_2(rho) = k. Self-duality forces nu_2 = +-1, so k = 1.

  The main workflow added two observations. The argument extends to any
  spherical structure, because odd-order invertibles have dimension 1 and
  the proof is symmetric in d and d'. It also needs no Dong-Lin-Ng
  rationality: work in Q(zeta_M) with M = lcm(N, |s|) odd.

  The theorem agrees with every known case:
  - k = 1 gives nu_2 = 1;
  - n = 1 recovers Ostrik's rank-2 theorem;
  - it agrees with Larson for C3 and with Schopieray for C7 at odd k;
  - it leaves Z3+6 (k = 2) untouched.

  New cases include C5 at every odd k and C3 x C3 at k = 3. For odd k it
  supersedes the inventory arguments of sessions 33, 35 and 37.
- **Even k and even |G| (proposer-level, not checked in-house).** A coupled
  quadratic-trace bound over all conductors gives proposed contradictions in
  every retained branch for these rings:
  - R(C3, 12), which Larson already excludes, as a consistency check;
  - R(C5, 20), where the weighted root mass needed is 203 against 202
    available;
  - R(C7, 28);
  - R(C4, 16);
  - R(C6, 18), in both the full-C6 branch and the 42 fermionic inventories.

  R(C3, 6) survives, as it must, and R(C5, 10) is unresolved.
- **Successor ideas.** Classify even-k inventories uniformly without
  assuming lifting. The virtual object 2 rho - k sum_g g cancels every mixed
  type with 2b = ka.

Evidence: `method-experiments/independent-moment-proof-audit/v0001/experiments/0003`.

