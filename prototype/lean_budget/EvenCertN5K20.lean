import PairExclusion

/-!
# The exclusion `(N, κ) = (5, 20)` (`R(C₅,20)`)

Kernel-checked: an instance of the per-pair certificate theorem
`isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`). The coordinates of all twists are
given in closed form (Gauss sums, one class per prime), and the finitely many inequalities of the
certificate are checked by `decide +kernel`. No `native_decide` is used.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (5, 4)`: `κ = 20`,
`κ² + 4N = 420 = 2² · 105`, Gauss primes `[3, 5, 7]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN5K20 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -19/42, -1/2, 1/70),
    (-3/2, 1/70, -1/2, -19/42),
    (-3/2, 19/42, -1/2, -1/70),
    (-3/2, -1/70, -1/2, 19/42)]

/-- No even centre data exist for `(N, κ) = (5, 20)`, i.e. `(N, k) = (5, 4)`. -/
theorem isEmpty_centreDataEven_N5_K20 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 5) (hκ : R.rankOneKappa X = 20) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 5) (k := 4) (f := 2) (s := 105)
    (e := 2) .one [3, 5, 7] [] EvenCert.PairCert.certsN5K20 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
