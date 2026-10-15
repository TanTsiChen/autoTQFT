import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 7)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(45, 6)`, `(50, 13)`, `(54, 10)`, `(57, 30)`, `(60, 31)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (45, 6)`: `κ = 270`,
`κ² + 4N = 73080 = 6² · 2030`, Gauss primes `[5, 7, 29]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN45K270 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -96/145, -1/2, -96/145),
    (-3/2, 96/145, -1/2, 96/145)]

/-- No even centre data exist for `(N, κ) = (45, 270)`, i.e. `(N, k) = (45, 6)`. -/
theorem isEmpty_centreDataEven_N45_K270 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 45) (hκ : R.rankOneKappa X = 270) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 45) (k := 6) (f := 6) (s := 2030)
    (e := 4) .rm2 [5, 7, 29] [3] EvenCert.PairCert.certsN45K270 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (50, 13)`: `κ = 650`,
`κ² + 4N = 422700 = 10² · 4227`, Gauss primes `[3, 1409]`, other Cauchy primes `[5]`. -/
def EvenCert.PairCert.certsN50K650 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -1877/2818, -1/2, 2816/4227),
    (-3/2, -1877/2818, -1/2, -2816/4227),
    (-3/2, 1877/2818, -1/2, -2816/4227),
    (-3/2, 1877/2818, -1/2, 2816/4227)]

/-- No even centre data exist for `(N, κ) = (50, 650)`, i.e. `(N, k) = (50, 13)`. -/
theorem isEmpty_centreDataEven_N50_K650 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 50) (hκ : R.rankOneKappa X = 650) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 50) (k := 13) (f := 10) (s := 4227)
    (e := 4) .i [3, 1409] [5] EvenCert.PairCert.certsN50K650 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (54, 10)`: `κ = 540`,
`κ² + 4N = 291816 = 6² · 8106`, Gauss primes `[3, 7, 193]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN54K540 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -768/1351, -1/2, 768/1351),
    (-3/2, -768/1351, -1/2, -768/1351),
    (-3/2, 768/1351, -1/2, -768/1351),
    (-3/2, 768/1351, -1/2, 768/1351)]

/-- No even centre data exist for `(N, κ) = (54, 540)`, i.e. `(N, k) = (54, 10)`. -/
theorem isEmpty_centreDataEven_N54_K540 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 54) (hκ : R.rankOneKappa X = 540) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 54) (k := 10) (f := 6) (s := 8106)
    (e := 6) .r2 [3, 7, 193] [] EvenCert.PairCert.certsN54K540 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (57, 30)`: `κ = 1710`,
`κ² + 4N = 2924328 = 22² · 6042`, Gauss primes `[3, 19, 53]`, other Cauchy primes `[11]`. -/
def EvenCert.PairCert.certsN57K1710 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -624/1007, -1/2, -624/1007),
    (-3/2, 624/1007, -1/2, 624/1007)]

/-- No even centre data exist for `(N, κ) = (57, 1710)`, i.e. `(N, k) = (57, 30)`. -/
theorem isEmpty_centreDataEven_N57_K1710 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 57) (hκ : R.rankOneKappa X = 1710) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 57) (k := 30) (f := 22) (s := 6042)
    (e := 3) .r2 [3, 19, 53] [11] EvenCert.PairCert.certsN57K1710 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (60, 31)`: `κ = 1860`,
`κ² + 4N = 3459840 = 16² · 13515`, Gauss primes `[3, 5, 17, 53]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN60K1860 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -261/530, -1/2, 6656/13515),
    (-3/2, -261/530, -1/2, -6656/13515),
    (-3/2, 261/530, -1/2, -6656/13515),
    (-3/2, 261/530, -1/2, 6656/13515)]

/-- No even centre data exist for `(N, κ) = (60, 1860)`, i.e. `(N, k) = (60, 31)`. -/
theorem isEmpty_centreDataEven_N60_K1860 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 60) (hκ : R.rankOneKappa X = 1860) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 60) (k := 31) (f := 16) (s := 13515)
    (e := 10) .i [3, 5, 17, 53] [] EvenCert.PairCert.certsN60K1860 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
