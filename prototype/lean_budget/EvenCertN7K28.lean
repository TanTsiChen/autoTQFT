import PairExclusion

/-!
# The exclusion `(N, κ) = (7, 28)` (`R(C₇,28)`)

Kernel-checked: an instance of the per-pair certificate theorem
`isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`). The coordinates of all twists are
given in closed form (Gauss sums, one class per prime), and the finitely many inequalities of the
certificate are checked by `decide +kernel`. No `native_decide` is used.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (7, 4)`: `κ = 28`,
`κ² + 4N = 812 = 2² · 203`, Gauss primes `[7, 29]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN7K28 : List EvenCert.PairCert.Q4 :=
  [(-2, -167/203, -1, -24/29),
    (-2, 167/203, -1, 24/29)]

/-- No even centre data exist for `(N, κ) = (7, 28)`, i.e. `(N, k) = (7, 4)`. -/
theorem isEmpty_centreDataEven_N7_K28 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 7) (hκ : R.rankOneKappa X = 28) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 7) (k := 4) (f := 2) (s := 203)
    (e := 2) .i [7, 29] [] EvenCert.PairCert.certsN7K28 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
