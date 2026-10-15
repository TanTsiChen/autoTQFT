import PairExclusionM

/-!
# Frontier pairs closed by higher-indicator certificates (part 3)

Pairs: (18, 4), (19, 38), (20, 3), (20, 13), (20, 14). Each exclusion is an instance of `no_sphericalRealization_of_pairCertM`
(`PairExclusionM.lean`); the certificates were found with `scripts/indicator_certs.py` and all
finite checks are run by the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Higher-indicator certificate for `(N, k) = (18, 4)`: `κ = 72`,
`κ² + 4N = 5256 = 6² · 146`, Gauss primes `[73]`, other Cauchy primes `[3]`,
extra moments `J ∈ [4]`. -/
def EvenCert.PairCert.certsMN18K72 : List EvenCert.PairCert.QM :=
  [((0, -1, -1, 72/73), [-1]),
    ((0, -1, -1, -72/73), [-1]),
    ((0, 1, -1, -72/73), [-1]),
    ((0, 1, -1, 72/73), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (18, 72)`, i.e. `(N, k) = (18, 4)`. -/
theorem no_sphericalRealization_N18_K72 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 18) (hκ : R.rankOneKappa X = 72) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 18) (k := 4) (f := 6) (s := 146)
    (e := 4) (E₀ := 4) .r2 [73] [3] [4] EvenCert.PairCert.certsMN18K72 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (19, 38)`: `κ = 722`,
`κ² + 4N = 521360 = 28² · 665`, Gauss primes `[5, 7, 19]`, other Cauchy primes `[]`,
extra moments `J ∈ [95]`. -/
def EvenCert.PairCert.certsMN19K722 : List EvenCert.PairCert.QM :=
  [((-1, -433/665, 1, -71/665), [1]),
    ((-1, 433/665, 1, 71/665), [1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (19, 722)`, i.e. `(N, k) = (19, 38)`. -/
theorem no_sphericalRealization_N19_K722 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 19) (hκ : R.rankOneKappa X = 722) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 19) (k := 38) (f := 28) (s := 665)
    (e := 4) (E₀ := 4) .one [5, 7, 19] [] [95] EvenCert.PairCert.certsMN19K722 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (20, 3)`: `κ = 60`,
`κ² + 4N = 3680 = 4² · 230`, Gauss primes `[5, 23]`, other Cauchy primes `[]`,
extra moments `J ∈ [20]`. -/
def EvenCert.PairCert.certsMN20K60 : List EvenCert.PairCert.QM :=
  [((-4, -4/5, -2, 88/115), [-1]),
    ((-4, -4/5, -2, -88/115), [-1]),
    ((-4, 4/5, -2, -88/115), [-1]),
    ((-4, 4/5, -2, 88/115), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (20, 60)`, i.e. `(N, k) = (20, 3)`. -/
theorem no_sphericalRealization_N20_K60 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 20) (hκ : R.rankOneKappa X = 60) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 20) (k := 3) (f := 4) (s := 230)
    (e := 7) (E₀ := 4) .rm2 [5, 23] [] [20] EvenCert.PairCert.certsMN20K60 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (20, 13)`: `κ = 260`,
`κ² + 4N = 67680 = 12² · 470`, Gauss primes `[5, 47]`, other Cauchy primes `[3]`,
extra moments `J ∈ [20]`. -/
def EvenCert.PairCert.certsMN20K260 : List EvenCert.PairCert.QM :=
  [((0, -4/5, -1, 184/235), [-1]),
    ((0, -4/5, -1, -184/235), [-1]),
    ((0, 4/5, -1, -184/235), [-1]),
    ((0, 4/5, -1, 184/235), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (20, 260)`, i.e. `(N, k) = (20, 13)`. -/
theorem no_sphericalRealization_N20_K260 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 20) (hκ : R.rankOneKappa X = 260) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 20) (k := 13) (f := 12) (s := 470)
    (e := 7) (E₀ := 4) .rm2 [5, 47] [3] [20] EvenCert.PairCert.certsMN20K260 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (20, 14)`: `κ = 280`,
`κ² + 4N = 78480 = 12² · 545`, Gauss primes `[5, 109]`, other Cauchy primes `[3]`,
extra moments `J ∈ [218]`. -/
def EvenCert.PairCert.certsMN20K280 : List EvenCert.PairCert.QM :=
  [((-1, 1/545, -108/109, 432/545), [-1/109]),
    ((-1, -539/545, -215/109, -1/545), [106/109]),
    ((-1, -1/545, -108/109, -432/545), [-1/109]),
    ((-1, 539/545, -215/109, 1/545), [106/109])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (20, 280)`, i.e. `(N, k) = (20, 14)`. -/
theorem no_sphericalRealization_N20_K280 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 20) (hκ : R.rankOneKappa X = 280) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 20) (k := 14) (f := 12) (s := 545)
    (e := 6) (E₀ := 4) .one [5, 109] [3] [218] EvenCert.PairCert.certsMN20K280 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

end AutoTQFT
