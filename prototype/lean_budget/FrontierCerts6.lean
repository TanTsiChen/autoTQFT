import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 6)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(40, 54)`, `(44, 8)`, `(50, 9)`, `(54, 9)`, `(56, 13)`, `(60, 6)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (40, 54)`: `κ = 2160`,
`κ² + 4N = 4665760 = 44² · 2410`, Gauss primes `[5, 241]`, other Cauchy primes `[11]`. -/
def EvenCert.PairCert.certsN40K2160 : List EvenCert.PairCert.Q4 :=
  [(-2, -192/241, -1, 192/241),
    (-2, -192/241, -1, -192/241),
    (-2, 192/241, -1, -192/241),
    (-2, 192/241, -1, 192/241)]

/-- No even centre data exist for `(N, κ) = (40, 2160)`, i.e. `(N, k) = (40, 54)`. -/
theorem isEmpty_centreDataEven_N40_K2160 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 40) (hκ : R.rankOneKappa X = 2160) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 40) (k := 54) (f := 44) (s := 2410)
    (e := 8) .r2 [5, 241] [11] EvenCert.PairCert.certsN40K2160 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (44, 8)`: `κ = 352`,
`κ² + 4N = 124080 = 4² · 7755`, Gauss primes `[3, 5, 11, 47]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN44K352 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -223/470, -1/2, 736/1551),
    (-3/2, -223/470, -1/2, -736/1551),
    (-3/2, 223/470, -1/2, -736/1551),
    (-3/2, 223/470, -1/2, 736/1551)]

/-- No even centre data exist for `(N, κ) = (44, 352)`, i.e. `(N, k) = (44, 8)`. -/
theorem isEmpty_centreDataEven_N44_K352 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 44) (hκ : R.rankOneKappa X = 352) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 44) (k := 8) (f := 4) (s := 7755)
    (e := 6) .i [3, 5, 11, 47] [] EvenCert.PairCert.certsN44K352 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (50, 9)`: `κ = 450`,
`κ² + 4N = 202700 = 10² · 2027`, Gauss primes `[2027]`, other Cauchy primes `[5]`. -/
def EvenCert.PairCert.certsN50K450 : List EvenCert.PairCert.Q4 :=
  [(-2, -1, -1, 2026/2027),
    (-2, -1, -1, -2026/2027),
    (-2, 1, -1, -2026/2027),
    (-2, 1, -1, 2026/2027)]

/-- No even centre data exist for `(N, κ) = (50, 450)`, i.e. `(N, k) = (50, 9)`. -/
theorem isEmpty_centreDataEven_N50_K450 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 50) (hκ : R.rankOneKappa X = 450) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 50) (k := 9) (f := 10) (s := 2027)
    (e := 4) .i [2027] [5] EvenCert.PairCert.certsN50K450 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (54, 9)`: `κ = 486`,
`κ² + 4N = 236412 = 6² · 6567`, Gauss primes `[3, 11, 199]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN54K486 : List EvenCert.PairCert.Q4 :=
  [(-1, -3961/6567, -1, 120/199),
    (-1, -3961/6567, -1, -120/199),
    (-1, 3961/6567, -1, -120/199),
    (-1, 3961/6567, -1, 120/199)]

/-- No even centre data exist for `(N, κ) = (54, 486)`, i.e. `(N, k) = (54, 9)`. -/
theorem isEmpty_centreDataEven_N54_K486 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 54) (hκ : R.rankOneKappa X = 486) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 54) (k := 9) (f := 6) (s := 6567)
    (e := 6) .i [3, 11, 199] [] EvenCert.PairCert.certsN54K486 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (56, 13)`: `κ = 728`,
`κ² + 4N = 530208 = 12² · 3682`, Gauss primes `[7, 263]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN56K728 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -1572/1841, -1/2, 1572/1841),
    (-3/2, -1572/1841, -1/2, -1572/1841),
    (-3/2, 1572/1841, -1/2, -1572/1841),
    (-3/2, 1572/1841, -1/2, 1572/1841)]

/-- No even centre data exist for `(N, κ) = (56, 728)`, i.e. `(N, k) = (56, 13)`. -/
theorem isEmpty_centreDataEven_N56_K728 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 56) (hκ : R.rankOneKappa X = 728) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 56) (k := 13) (f := 12) (s := 3682)
    (e := 8) .r2 [7, 263] [3] EvenCert.PairCert.certsN56K728 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (60, 6)`: `κ = 360`,
`κ² + 4N = 129840 = 4² · 8115`, Gauss primes `[3, 5, 541]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN60K360 : List EvenCert.PairCert.Q4 :=
  [(-1, -4321/8115, -1, 288/541),
    (-1, -4321/8115, -1, -288/541),
    (-1, 4321/8115, -1, -288/541),
    (-1, 4321/8115, -1, 288/541)]

/-- No even centre data exist for `(N, κ) = (60, 360)`, i.e. `(N, k) = (60, 6)`. -/
theorem isEmpty_centreDataEven_N60_K360 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 60) (hκ : R.rankOneKappa X = 360) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 60) (k := 6) (f := 4) (s := 8115)
    (e := 6) .i [3, 5, 541] [] EvenCert.PairCert.certsN60K360 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
