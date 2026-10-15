import FirstMomentExclusion

/-!
# Instances of the parametric first-moment exclusion

Evaluation helpers for `EvenCert.sqrtCost` (`sqrtCost_prime`, `sqrtCost_mul`) and two instances:

* `(N, κ) = (2, 6)` (the ring of a near-group `ℤ/2 + 6`, `k = 3`): `κ² + 4N = 2² · 11`,
  `H(11) = 10`, and `4·8 + 3·36 = 140 < 10·6·2·2 = 240`;
* `(N, κ) = (3, 12)` (the ring of a near-group `ℤ/3 + 12`, `k = 4`, the multiplicity a
  stretched Haagerup–Izumi category with `r = 4` would produce): `κ² + 4N = 2² · 39`,
  `H(39) = 2 · 12 = 24`, and `4·27 + 8·144 = 1260 < 24·12·2·3 = 1728`.
-/

namespace AutoTQFT

namespace EvenCert

theorem sqrtCost_prime {p : ℕ} (hp : p.Prime) : sqrtCost p = if p = 2 then 2 else p - 1 := by
  rw [sqrtCost, hp.primeFactors, Finset.prod_singleton]

theorem sqrtCost_mul {a b : ℕ} (ha : a ≠ 0) (hb : b ≠ 0) (hab : Nat.Coprime a b) :
    sqrtCost (a * b) = sqrtCost a * sqrtCost b := by
  rw [sqrtCost, Nat.primeFactors_mul ha hb, Finset.prod_union hab.disjoint_primeFactors]
  rfl

end EvenCert

open EvenCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- No spherical realization with irrational `d_X` has `(N, κ) = (2, 6)`. -/
theorem no_sphericalRealization_N2_K6 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 2) (hκ : R.rankOneKappa X = 6) : False := by
  have h11 : Nat.Prime 11 := by norm_num
  have hcost : sqrtCost 11 = 10 := by rw [sqrtCost_prime h11]; norm_num
  refine no_sphericalRealization_of_firstMoment E F X h hirr 11 2 h11.prime.squarefree
    (by norm_num) (by rw [hN, hκ]; norm_num) ?_
  rw [hN, hκ, hcost]
  norm_num

/-- No spherical realization with irrational `d_X` has `(N, κ) = (3, 12)`. -/
theorem no_sphericalRealization_N3_K12 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 3) (hκ : R.rankOneKappa X = 12) : False := by
  have h3 : Nat.Prime 3 := by norm_num
  have h13 : Nat.Prime 13 := by norm_num
  have hcop : Nat.Coprime 3 13 := by norm_num
  have hsq : Squarefree (3 * 13) :=
    (Nat.squarefree_mul hcop).mpr ⟨h3.prime.squarefree, h13.prime.squarefree⟩
  have hcost : sqrtCost (3 * 13) = 24 := by
    rw [sqrtCost_mul (by norm_num) (by norm_num) hcop, sqrtCost_prime h3, sqrtCost_prime h13]
    norm_num
  refine no_sphericalRealization_of_firstMoment E F X h hirr (3 * 13) 2 hsq
    (by norm_num) (by rw [hN, hκ]; norm_num) ?_
  rw [hN, hκ, hcost]
  norm_num

end AutoTQFT
