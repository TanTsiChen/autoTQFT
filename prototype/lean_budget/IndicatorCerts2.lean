import PairExclusionM

/-!
# Frontier pairs closed by higher-indicator certificates (part 2)

Pairs: (4, 18), (8, 16), (10, 15), (12, 7), (12, 9), (12, 11). Each exclusion is an instance of `no_sphericalRealization_of_pairCertM`
(`PairExclusionM.lean`); the certificates were found with `scripts/indicator_certs.py` and all
finite checks are run by the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Higher-indicator certificate for `(N, k) = (4, 18)`: `κ = 72`,
`κ² + 4N = 5200 = 20² · 13`, Gauss primes `[13]`, other Cauchy primes `[5]`,
extra moments `J ∈ [4]`. -/
def EvenCert.PairCert.certsMN4K72 : List EvenCert.PairCert.QM :=
  [((0, 0, 0, 1), [1]),
    ((-5/2, -21/26, -1/2, -5/26), [-1]),
    ((0, 0, 0, -1), [1]),
    ((-5/2, 21/26, -1/2, 5/26), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (4, 72)`, i.e. `(N, k) = (4, 18)`. -/
theorem no_sphericalRealization_N4_K72 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 72) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 4) (k := 18) (f := 20) (s := 13)
    (e := 6) (E₀ := 4) .one [13] [5] [4] EvenCert.PairCert.certsMN4K72 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (8, 16)`: `κ = 128`,
`κ² + 4N = 16416 = 12² · 114`, Gauss primes `[3, 19]`, other Cauchy primes `[]`,
extra moments `J ∈ [3]`. -/
def EvenCert.PairCert.certsMN8K128 : List EvenCert.PairCert.QM :=
  [((-1, -12/19, -1, 12/19), [-1]),
    ((-1, -12/19, -1, -12/19), [-1]),
    ((-1, 12/19, -1, -12/19), [-1]),
    ((-1, 12/19, -1, 12/19), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (8, 128)`, i.e. `(N, k) = (8, 16)`. -/
theorem no_sphericalRealization_N8_K128 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 8) (hκ : R.rankOneKappa X = 128) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 8) (k := 16) (f := 12) (s := 114)
    (e := 8) (E₀ := 4) .r2 [3, 19] [] [3] EvenCert.PairCert.certsMN8K128 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (10, 15)`: `κ = 150`,
`κ² + 4N = 22540 = 14² · 115`, Gauss primes `[5, 23]`, other Cauchy primes `[7]`,
extra moments `J ∈ [10]`. -/
def EvenCert.PairCert.certsMN10K150 : List EvenCert.PairCert.QM :=
  [((-2, -4/5, 0, 88/115), [-1]),
    ((-2, -4/5, 0, -88/115), [-1]),
    ((-2, 4/5, 0, -88/115), [-1]),
    ((-2, 4/5, 0, 88/115), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (10, 150)`, i.e. `(N, k) = (10, 15)`. -/
theorem no_sphericalRealization_N10_K150 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 10) (hκ : R.rankOneKappa X = 150) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 10) (k := 15) (f := 14) (s := 115)
    (e := 3) (E₀ := 4) .i [5, 23] [7] [10] EvenCert.PairCert.certsMN10K150 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (12, 7)`: `κ = 84`,
`κ² + 4N = 7104 = 8² · 111`, Gauss primes `[3, 37]`, other Cauchy primes `[]`,
extra moments `J ∈ [74]`. -/
def EvenCert.PairCert.certsMN12K84 : List EvenCert.PairCert.QM :=
  [((-1, -36/37, 0, 24/37), [-1]),
    ((-1, -36/37, 0, -24/37), [-1]),
    ((-1, 36/37, 0, -24/37), [-1]),
    ((-1, 36/37, 0, 24/37), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (12, 84)`, i.e. `(N, k) = (12, 7)`. -/
theorem no_sphericalRealization_N12_K84 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 12) (hκ : R.rankOneKappa X = 84) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 12) (k := 7) (f := 8) (s := 111)
    (e := 8) (E₀ := 4) .i [3, 37] [] [74] EvenCert.PairCert.certsMN12K84 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (12, 9)`: `κ = 108`,
`κ² + 4N = 11712 = 8² · 183`, Gauss primes `[3, 61]`, other Cauchy primes `[]`,
extra moments `J ∈ [122]`. -/
def EvenCert.PairCert.certsMN12K108 : List EvenCert.PairCert.QM :=
  [((-1, -60/61, 0, 40/61), [-1]),
    ((-1, -60/61, 0, -40/61), [-1]),
    ((-1, 60/61, 0, -40/61), [-1]),
    ((-1, 60/61, 0, 40/61), [-1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (12, 108)`, i.e. `(N, k) = (12, 9)`. -/
theorem no_sphericalRealization_N12_K108 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 12) (hκ : R.rankOneKappa X = 108) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 12) (k := 9) (f := 8) (s := 183)
    (e := 8) (E₀ := 4) .i [3, 61] [] [122] EvenCert.PairCert.certsMN12K108 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/-- Higher-indicator certificate for `(N, k) = (12, 11)`: `κ = 132`,
`κ² + 4N = 17472 = 8² · 273`, Gauss primes `[3, 7, 13]`, other Cauchy primes `[]`,
extra moments `J ∈ [182]`. -/
def EvenCert.PairCert.certsMN12K132 : List EvenCert.PairCert.QM :=
  [((-3/2, -1/182, -36/71, 48/91), [1/142]),
    ((0, -72/91, 0, 0), [1]),
    ((-3/2, 1/182, -36/71, -48/91), [1/142]),
    ((0, 72/91, 0, 0), [1])]

set_option maxHeartbeats 4000000 in
/-- No spherical realization with `(N, κ) = (12, 132)`, i.e. `(N, k) = (12, 11)`. -/
theorem no_sphericalRealization_N12_K132 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 12) (hκ : R.rankOneKappa X = 132) : False :=
  no_sphericalRealization_of_pairCertM E F X h hirr (N := 12) (k := 11) (f := 8) (s := 273)
    (e := 8) (E₀ := 4) .one [3, 7, 13] [] [182] EvenCert.PairCert.certsMN12K132 hN (by rw [hκ])
    (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

end AutoTQFT
