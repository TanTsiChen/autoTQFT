import PairExclusion

/-!
# The exclusion `(N, κ) = (6, 18)` (`R(C₆,18)` and `R(Rep S₃,18)`)

Kernel-checked: an instance of the per-pair certificate theorem
`isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`). The coordinates of all twists are
given in closed form (Gauss sums, one class per prime), and the finitely many inequalities of the
certificate are checked by `decide +kernel`. No `native_decide` is used.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (6, 3)`: `κ = 18`,
`κ² + 4N = 348 = 2² · 87`, Gauss primes `[3, 29]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN6K18 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -37/58, -1/2, 56/87),
    (-3/2, -37/58, -1/2, -56/87),
    (-3/2, 37/58, -1/2, -56/87),
    (-3/2, 37/58, -1/2, 56/87)]

/-- No even centre data exist for `(N, κ) = (6, 18)`, i.e. `(N, k) = (6, 3)`. -/
theorem isEmpty_centreDataEven_N6_K18 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 6) (hκ : R.rankOneKappa X = 18) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 6) (k := 3) (f := 2) (s := 87)
    (e := 3) .i [3, 29] [] EvenCert.PairCert.certsN6K18 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
