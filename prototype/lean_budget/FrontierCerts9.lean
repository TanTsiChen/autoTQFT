import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 9)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(29, 54)`, `(48, 11)`, `(51, 4)`, `(56, 3)`, `(59, 10)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (29, 54)`: `κ = 1566`,
`κ² + 4N = 2452472 = 62² · 638`, Gauss primes `[11, 29]`, other Cauchy primes `[31]`. -/
def EvenCert.PairCert.certsN29K1566 : List EvenCert.PairCert.Q4 :=
  [(-2, -280/319, -1, -280/319),
    (-2, 280/319, -1, 280/319)]

/-- No even centre data exist for `(N, κ) = (29, 1566)`, i.e. `(N, k) = (29, 54)`. -/
theorem isEmpty_centreDataEven_N29_K1566 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 29) (hκ : R.rankOneKappa X = 1566) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 29) (k := 54) (f := 62) (s := 638)
    (e := 3) .rm2 [11, 29] [31] EvenCert.PairCert.certsN29K1566 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (48, 11)`: `κ = 528`,
`κ² + 4N = 278976 = 8² · 4359`, Gauss primes `[3, 1453]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN48K528 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -5807/8718, -1/2, 968/1453),
    (-3/2, -5807/8718, -1/2, -968/1453),
    (-3/2, 5807/8718, -1/2, -968/1453),
    (-3/2, 5807/8718, -1/2, 968/1453)]

/-- No even centre data exist for `(N, κ) = (48, 528)`, i.e. `(N, k) = (48, 11)`. -/
theorem isEmpty_centreDataEven_N48_K528 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 48) (hκ : R.rankOneKappa X = 528) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 48) (k := 11) (f := 8) (s := 4359)
    (e := 10) .i [3, 1453] [] EvenCert.PairCert.certsN48K528 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (51, 4)`: `κ = 204`,
`κ² + 4N = 41820 = 2² · 10455`, Gauss primes `[3, 5, 17, 41]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN51K204 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -3413/6970, -1/2, -1024/2091),
    (-3/2, 3413/6970, -1/2, 1024/2091)]

/-- No even centre data exist for `(N, κ) = (51, 204)`, i.e. `(N, k) = (51, 4)`. -/
theorem isEmpty_centreDataEven_N51_K204 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 51) (hκ : R.rankOneKappa X = 204) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 51) (k := 4) (f := 2) (s := 10455)
    (e := 2) .i [3, 5, 17, 41] [] EvenCert.PairCert.certsN51K204 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (56, 3)`: `κ = 168`,
`κ² + 4N = 28448 = 4² · 1778`, Gauss primes `[7, 127]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN56K168 : List EvenCert.PairCert.Q4 :=
  [(-2, -108/127, -1, 108/127),
    (-2, -108/127, -1, -108/127),
    (-2, 108/127, -1, -108/127),
    (-2, 108/127, -1, 108/127)]

/-- No even centre data exist for `(N, κ) = (56, 168)`, i.e. `(N, k) = (56, 3)`. -/
theorem isEmpty_centreDataEven_N56_K168 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 56) (hκ : R.rankOneKappa X = 168) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 56) (k := 3) (f := 4) (s := 1778)
    (e := 8) .r2 [7, 127] [] EvenCert.PairCert.certsN56K168 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (59, 10)`: `κ = 590`,
`κ² + 4N = 348336 = 12² · 2419`, Gauss primes `[41, 59]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN59K590 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -4639/4838, -1/2, -2320/2419),
    (-3/2, 4639/4838, -1/2, 2320/2419)]

/-- No even centre data exist for `(N, κ) = (59, 590)`, i.e. `(N, k) = (59, 10)`. -/
theorem isEmpty_centreDataEven_N59_K590 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 59) (hκ : R.rankOneKappa X = 590) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 59) (k := 10) (f := 12) (s := 2419)
    (e := 4) .i [41, 59] [3] EvenCert.PairCert.certsN59K590 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
