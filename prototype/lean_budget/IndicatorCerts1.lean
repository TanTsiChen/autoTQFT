import PairExclusionM

/-!
# Frontier pairs closed by higher-indicator certificates (part 1)

Instances of `no_sphericalRealization_of_pairCertM` (`PairExclusionM.lean`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Certificate for `(N, k) = (8, 4)` with the extra moment `J = 12`: `κ = 32`,
`κ² + 4N = 1056 = 4² · 66`, Gauss primes `[3, 11]`. -/
def EvenCert.PairCert.certsMN8K32 : List EvenCert.PairCert.QM :=
  [((-3, -2/3, -1, 20/33), [-1]),
    ((-3, -2/3, -1, -20/33), [-1]),
    ((-3, 2/3, -1, -20/33), [-1]),
    ((-3, 2/3, -1, 20/33), [-1])]

/-- No spherical realization with `(N, κ) = (8, 32)`, i.e. `(N, k) = (8, 4)`. -/
theorem no_sphericalRealization_N8_K32 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 8) (hκ : R.rankOneKappa X = 32) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 8) (k := 4) (f := 4) (s := 66)
    (e := 8) (E₀ := 4) .r2 [3, 11] [] [12] EvenCert.PairCert.certsMN8K32 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

end AutoTQFT
