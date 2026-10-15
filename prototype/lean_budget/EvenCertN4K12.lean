import PairExclusion

/-!
# The exclusion `(N, κ) = (4, 12)` (`R(C₄,12)` and `R(C₂×C₂,12)`)

Kernel-checked: an instance of the per-pair certificate theorem
`isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`). The coordinates of all twists are
given in closed form (Gauss sums, one class per prime), and the finitely many inequalities of the
certificate are checked by `decide +kernel`. No `native_decide` is used.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (4, 3)`: `κ = 12`,
`κ² + 4N = 160 = 4² · 10`, Gauss primes `[5]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN4K12 : List EvenCert.PairCert.Q4 :=
  [(-2, -4/5, -1, 4/5),
    (-2, -4/5, -1, -4/5),
    (-2, 4/5, -1, -4/5),
    (-2, 4/5, -1, 4/5)]

/-- No even centre data exist for `(N, κ) = (4, 12)`, i.e. `(N, k) = (4, 3)`. -/
theorem isEmpty_centreDataEven_N4_K12 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 12) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 4) (k := 3) (f := 4) (s := 10)
    (e := 7) .r2 [5] [] EvenCert.PairCert.certsN4K12 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
