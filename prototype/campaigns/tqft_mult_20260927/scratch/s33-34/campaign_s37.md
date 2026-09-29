## Session 37 (2026-09-29): a conditional family exclusion for near-groups

Run `tqft-mult-37-20260928-234608`, 12 of 12 slots, exit 0 (one report hit
the size guard). The brief asked for the session-33 chain as a function of
(p, k) on R(C_p, kp) for primes p <= 50 and 3 <= k <= 12, and for work on
R(C4, 12) and R(C6, 18). Every fresh verdict is UNRESOLVED until the cited
premises are checked against primary texts.

- **Norm.** Norm(D) = p^2 (p k^2 + 4). The main workflow checked this at
  (5, 3), giving 1225, and at (4, 3), giving 640.
- **Proposed theorem (odd k).** Let p be an odd prime and k odd, and let C be
  pseudo-unitary with ring R(C_p, kp). If all p invertibles lift to Z(C),
  then k = 1. The argument:
  1. A symmetric central C_p is Tannakian and descends to a simple of
     dimension d/p, which is not an algebraic integer. Otherwise C_p is
     nondegenerate and factors off.
  2. In the centralizer, the rational root moments are
     R1 = -k^2/2 - (k/2) chi(-t) sqrt(eps (pk^2+4)) and
     R2 = -k^2/2 + ((2 nu2 - k)/2) chi(-2t) sqrt(eps (pk^2+4)).
  3. Norm(D) is odd, so by the Cauchy theorem the twist exponent is odd, and
     squaring is a Galois automorphism. Hence R2 = sigma_2(R1).
  4. Comparing radical coefficients gives nu2(rho) = k. Self-duality makes
     nu2 = +-1, so k = 1.

  The main workflow checked the parity step, which is unavailable at
  k = 2. The theorem needs no braiding on C.
- **Central lifting.** A restriction/adjunction lemma removes central simples
  whose forgetful image is pointed. With the finite type and Gram
  computation, this forces central lifting for every odd prime p <= 47 and
  odd k in 3..11. That gives 65 conditional exclusions for p >= 5; the
  C3 cases were already known. No uniform lifting proof beyond the grid was
  found, and even k (65 cases for p >= 5) stays UNRESOLVED.
- **Controls.** All 30 prime controls at k = 1, 2 survive. For k = 1 the
  argument gives nu2 = +1. At k = 2 the odd-exponent step is unavailable, for
  example for R(C3, 6).
- **R(C4, 12), conditional exclusion.** Here D = 80 + 24 sqrt10 and
  Norm(D) = 640. After removing the bosonic and nondegenerate branches, the
  remaining pointed forms force moments among -8, -12, -16 and -18 times
  sqrt10. The bound |Tr_norm(sqrt10 xi)| <= 5/4 then needs at least 64 roots,
  but only 62 are available. The arithmetic was replayed independently, and
  R(C4, 4) survives the same chain.
- **R(C6, 18), pruning.** Norm(D) = 2088. The inventories are pruned
  146 -> 79 -> 55 -> 42, and the full-C6 branch is conditionally excluded
  (168 roots needed, 147 available). What remains is a central-fermion C2
  branch.

- **Premise audit (main workflow).** The four cited theorems were read in
  primary texts and state what the arguments use: Ostrik 1309.4822 Thm 2.13
  (induced unit), Ng-Schauenburg math/0601012 Thm 4.1 and Thm 5.5
  (indicators, FS exponent), Dong-Lin-Ng 1201.6644 Prop 4.7 (Galois action
  on twists; the centre has anomaly 1) and Bruillard-Ng-Rowell-Wang
  1310.7050 (Cauchy). The derivations built on them remain unrefereed.

Evidence: `method-experiments/odd-prime-galois-closure/v0001/experiments/0001`
and `method-experiments/last-slot-galois-replay/v0001/experiments/0001`.

