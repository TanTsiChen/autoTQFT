import PairExclusion

/-!
# The exclusion `(N, κ) = (4, 16)` (`R(C₄,16)`)

Kernel-checked: an instance of the per-pair certificate theorem
`isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`). The coordinates of all twists are
given in closed form (Gauss sums, one class per prime), and the finitely many inequalities of the
certificate are checked by `decide +kernel`. No `native_decide` is used.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (4, 4)`: `κ = 16`,
`κ² + 4N = 272 = 4² · 17`, Gauss primes `[17]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN4K16 : List EvenCert.PairCert.Q4 :=
  [(-1, -1/17, 0, 16/17),
    (-2, -15/17, -1, 2/17),
    (-1, 1/17, 0, -16/17),
    (-2, 15/17, -1, -2/17)]

/-- No even centre data exist for `(N, κ) = (4, 16)`, i.e. `(N, k) = (4, 4)`. -/
theorem isEmpty_centreDataEven_N4_K16 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 16) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 4) (k := 4) (f := 4) (s := 17)
    (e := 6) .one [17] [] EvenCert.PairCert.certsN4K16 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
