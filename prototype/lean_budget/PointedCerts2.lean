import PointedCerts

/-!
# Further pairs with `N = 4`

For `N = 4` and `3 ≤ k ≤ 120`, the plain two-moment certificates (`PairExclusion.lean`) fail
exactly for `k ∈ {7, 18, 38, 41, 117}` (exploratory scan, `scripts/pair_certificate.py`). In each
case the failing branches have `t₂ ≤ 0`, which is impossible because the integral part is pointed
(`t_two_pos_of_pointed`). `k = 7` is `PointedCerts.lean`; the other four are below. (`k = 18` was
already excluded by the indicator certificates of `IndicatorCerts2.lean`; the pointed version is
an independent check.) All finite
checks are run by the kernel.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (4, 18)` on the branches `t₂ ≥ 1`. -/
def EvenCert.PairCert.certsPosN4K72 : List EvenCert.PairCert.Q4 :=
  [(-2, -2/13, -1, -11/13), (-2, 2/13, -1, 11/13)]

/-- **No spherical realization with `(N, κ) = (4, 72)`**, i.e. `(N, k) = (4, 18)`, and
irrational `d_X`. -/
theorem no_sphericalRealization_N4_K72_pointed (E : SphericalRealization R) (F : FPDim R)
    (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 72) : False :=
  no_sphericalRealization_of_pairCertPointed E F X h hirr (N := 4) (k := 18) (f := 20) (s := 13)
    (e := 6) .one [13] [5] EvenCert.PairCert.certsPosN4K72 hN (by rw [hκ]) (by norm_num)
    (by norm_num : Nat.Prime 13).prime.squarefree (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel) (h.pointed_of_rankOneN_le_four (by rw [hN])) (by decide +kernel)
    (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (4, 38)` on the branches `t₂ ≥ 1`. -/
def EvenCert.PairCert.certsPosN4K152 : List EvenCert.PairCert.Q4 :=
  [(-2, -2/5, -1, -3/5), (-2, 2/5, -1, 3/5)]

/-- **No spherical realization with `(N, κ) = (4, 152)`**, i.e. `(N, k) = (4, 38)`, and
irrational `d_X`. -/
theorem no_sphericalRealization_N4_K152 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 152) : False :=
  no_sphericalRealization_of_pairCertPointed E F X h hirr (N := 4) (k := 38) (f := 68) (s := 5)
    (e := 6) .one [5] [17] EvenCert.PairCert.certsPosN4K152 hN (by rw [hκ]) (by norm_num)
    (by norm_num : Nat.Prime 5).prime.squarefree (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel) (h.pointed_of_rankOneN_le_four (by rw [hN])) (by decide +kernel)
    (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (4, 41)` on the branches `t₂ ≥ 1`. -/
def EvenCert.PairCert.certsPosN4K164 : List EvenCert.PairCert.Q4 :=
  [(-2, -1, -1, -1), (-2, 1, -1, 1)]

/-- **No spherical realization with `(N, κ) = (4, 164)`**, i.e. `(N, k) = (4, 41)`, and
irrational `d_X`. -/
theorem no_sphericalRealization_N4_K164 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 164) : False :=
  no_sphericalRealization_of_pairCertPointed E F X h hirr (N := 4) (k := 41) (f := 116) (s := 2)
    (e := 7) .r2 [] [29] EvenCert.PairCert.certsPosN4K164 hN (by rw [hκ]) (by norm_num)
    Nat.prime_two.prime.squarefree (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel) (h.pointed_of_rankOneN_le_four (by rw [hN])) (by decide +kernel)
    (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (4, 117)` on the branches `t₂ ≥ 1`. -/
def EvenCert.PairCert.certsPosN4K468 : List EvenCert.PairCert.Q4 :=
  [(-2, -4/5, -1, -4/5), (-2, 4/5, -1, 4/5)]

/-- **No spherical realization with `(N, κ) = (4, 468)`**, i.e. `(N, k) = (4, 117)`, and
irrational `d_X`. -/
theorem no_sphericalRealization_N4_K468 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 468) : False :=
  no_sphericalRealization_of_pairCertPointed E F X h hirr (N := 4) (k := 117) (f := 148) (s := 10)
    (e := 7) .r2 [5] [37] EvenCert.PairCert.certsPosN4K468 hN (by rw [hκ]) (by norm_num)
    (by rw [show (10:ℕ) = 2 * 5 by rfl, Nat.squarefree_mul_iff]
        exact ⟨by norm_num, Nat.prime_two.prime.squarefree,
          (by norm_num : Nat.Prime 5).prime.squarefree⟩)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel) (h.pointed_of_rankOneN_le_four (by rw [hN])) (by decide +kernel)
    (by decide +kernel)

end AutoTQFT
