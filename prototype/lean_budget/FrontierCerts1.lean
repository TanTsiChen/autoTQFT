import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 1)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(8, 3)`, `(14, 10)`, `(18, 5)`, `(24, 6)`, `(27, 8)`, `(31, 6)`, `(36, 12)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (8, 3)`: `κ = 24`,
`κ² + 4N = 608 = 4² · 38`, Gauss primes `[19]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN8K24 : List EvenCert.PairCert.Q4 :=
  [(-2, -18/19, -1, 18/19),
    (-2, -18/19, -1, -18/19),
    (-2, 18/19, -1, -18/19),
    (-2, 18/19, -1, 18/19)]

/-- No even centre data exist for `(N, κ) = (8, 24)`, i.e. `(N, k) = (8, 3)`. -/
theorem isEmpty_centreDataEven_N8_K24 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 8) (hκ : R.rankOneKappa X = 24) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 8) (k := 3) (f := 4) (s := 38)
    (e := 8) .rm2 [19] [] EvenCert.PairCert.certsN8K24 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (14, 10)`: `κ = 140`,
`κ² + 4N = 19656 = 6² · 546`, Gauss primes `[3, 7, 13]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN14K140 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -48/91, -1/2, 48/91),
    (-3/2, -48/91, -1/2, -48/91),
    (-3/2, 48/91, -1/2, -48/91),
    (-3/2, 48/91, -1/2, 48/91)]

/-- No even centre data exist for `(N, κ) = (14, 140)`, i.e. `(N, k) = (14, 10)`. -/
theorem isEmpty_centreDataEven_N14_K140 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 14) (hκ : R.rankOneKappa X = 140) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 14) (k := 10) (f := 6) (s := 546)
    (e := 4) .r2 [3, 7, 13] [] EvenCert.PairCert.certsN14K140 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (18, 5)`: `κ = 90`,
`κ² + 4N = 8172 = 6² · 227`, Gauss primes `[227]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN18K90 : List EvenCert.PairCert.Q4 :=
  [(-1, -1, -1, 226/227),
    (-1, -1, -1, -226/227),
    (-1, 1, -1, -226/227),
    (-1, 1, -1, 226/227)]

/-- No even centre data exist for `(N, κ) = (18, 90)`, i.e. `(N, k) = (18, 5)`. -/
theorem isEmpty_centreDataEven_N18_K90 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 18) (hκ : R.rankOneKappa X = 90) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 18) (k := 5) (f := 6) (s := 227)
    (e := 4) .i [227] [3] EvenCert.PairCert.certsN18K90 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (24, 6)`: `κ = 144`,
`κ² + 4N = 20832 = 4² · 1302`, Gauss primes `[3, 7, 31]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN24K144 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -120/217, -1/2, 120/217),
    (-3/2, -120/217, -1/2, -120/217),
    (-3/2, 120/217, -1/2, -120/217),
    (-3/2, 120/217, -1/2, 120/217)]

/-- No even centre data exist for `(N, κ) = (24, 144)`, i.e. `(N, k) = (24, 6)`. -/
theorem isEmpty_centreDataEven_N24_K144 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 24) (hκ : R.rankOneKappa X = 144) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 24) (k := 6) (f := 4) (s := 1302)
    (e := 8) .rm2 [3, 7, 31] [] EvenCert.PairCert.certsN24K144 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (27, 8)`: `κ = 216`,
`κ² + 4N = 46764 = 6² · 1299`, Gauss primes `[3, 433]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN27K216 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -1727/2598, -1/2, -288/433),
    (-3/2, 1727/2598, -1/2, 288/433)]

/-- No even centre data exist for `(N, κ) = (27, 216)`, i.e. `(N, k) = (27, 8)`. -/
theorem isEmpty_centreDataEven_N27_K216 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 27) (hκ : R.rankOneKappa X = 216) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 27) (k := 8) (f := 6) (s := 1299)
    (e := 6) .i [3, 433] [] EvenCert.PairCert.certsN27K216 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (31, 6)`: `κ = 186`,
`κ² + 4N = 34720 = 4² · 2170`, Gauss primes `[5, 7, 31]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN31K186 : List EvenCert.PairCert.Q4 :=
  [(-2, -144/217, -1, -144/217),
    (-2, 144/217, -1, 144/217)]

/-- No even centre data exist for `(N, κ) = (31, 186)`, i.e. `(N, k) = (31, 6)`. -/
theorem isEmpty_centreDataEven_N31_K186 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 31) (hκ : R.rankOneKappa X = 186) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 31) (k := 6) (f := 4) (s := 2170)
    (e := 5) .r2 [5, 7, 31] [] EvenCert.PairCert.certsN31K186 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (36, 12)`: `κ = 432`,
`κ² + 4N = 186768 = 12² · 1297`, Gauss primes `[1297]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN36K432 : List EvenCert.PairCert.Q4 :=
  [(-1, -1/1297, 0, 1296/1297),
    (-3/2, -2591/2594, -1/2, 3/2594),
    (-1, 1/1297, 0, -1296/1297),
    (-3/2, 2591/2594, -1/2, -3/2594)]

/-- No even centre data exist for `(N, κ) = (36, 432)`, i.e. `(N, k) = (36, 12)`. -/
theorem isEmpty_centreDataEven_N36_K432 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 36) (hκ : R.rankOneKappa X = 432) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 36) (k := 12) (f := 12) (s := 1297)
    (e := 6) .one [1297] [3] EvenCert.PairCert.certsN36K432 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
