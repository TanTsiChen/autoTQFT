import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 8)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(5, 46)`, `(48, 10)`, `(50, 16)`, `(55, 10)`, `(59, 8)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (5, 46)`: `κ = 230`,
`κ² + 4N = 52920 = 42² · 30`, Gauss primes `[3, 5]`, other Cauchy primes `[7]`. -/
def EvenCert.PairCert.certsN5K230 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -8/15, -1/2, -8/15),
    (-3/2, 8/15, -1/2, 8/15)]

/-- No even centre data exist for `(N, κ) = (5, 230)`, i.e. `(N, k) = (5, 46)`. -/
theorem isEmpty_centreDataEven_N5_K230 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 5) (hκ : R.rankOneKappa X = 230) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 5) (k := 46) (f := 42) (s := 30)
    (e := 3) .rm2 [3, 5] [7] EvenCert.PairCert.certsN5K230 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (48, 10)`: `κ = 480`,
`κ² + 4N = 230592 = 8² · 3603`, Gauss primes `[3, 1201]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN48K480 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -4799/7206, -1/2, 800/1201),
    (-3/2, -4799/7206, -1/2, -800/1201),
    (-3/2, 4799/7206, -1/2, -800/1201),
    (-3/2, 4799/7206, -1/2, 800/1201)]

/-- No even centre data exist for `(N, κ) = (48, 480)`, i.e. `(N, k) = (48, 10)`. -/
theorem isEmpty_centreDataEven_N48_K480 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 48) (hκ : R.rankOneKappa X = 480) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 48) (k := 10) (f := 8) (s := 3603)
    (e := 10) .i [3, 1201] [] EvenCert.PairCert.certsN48K480 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (50, 16)`: `κ = 800`,
`κ² + 4N = 640200 = 10² · 6402`, Gauss primes `[3, 11, 97]`, other Cauchy primes `[5]`. -/
def EvenCert.PairCert.certsN50K800 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -640/1067, -1/2, 640/1067),
    (-3/2, -640/1067, -1/2, -640/1067),
    (-3/2, 640/1067, -1/2, -640/1067),
    (-3/2, 640/1067, -1/2, 640/1067)]

/-- No even centre data exist for `(N, κ) = (50, 800)`, i.e. `(N, k) = (50, 16)`. -/
theorem isEmpty_centreDataEven_N50_K800 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 50) (hκ : R.rankOneKappa X = 800) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 50) (k := 16) (f := 10) (s := 6402)
    (e := 4) .r2 [3, 11, 97] [5] EvenCert.PairCert.certsN50K800 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (55, 10)`: `κ = 550`,
`κ² + 4N = 302720 = 8² · 4730`, Gauss primes `[5, 11, 43]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN55K550 : List EvenCert.PairCert.Q4 :=
  [(-2, -336/473, -1, -336/473),
    (-2, 336/473, -1, 336/473)]

/-- No even centre data exist for `(N, κ) = (55, 550)`, i.e. `(N, k) = (55, 10)`. -/
theorem isEmpty_centreDataEven_N55_K550 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 55) (hκ : R.rankOneKappa X = 550) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 55) (k := 10) (f := 8) (s := 4730)
    (e := 7) .r2 [5, 11, 43] [] EvenCert.PairCert.certsN55K550 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (59, 8)`: `κ = 472`,
`κ² + 4N = 223020 = 6² · 6195`, Gauss primes `[3, 5, 7, 59]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN59K472 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -5567/12390, -1/2, -928/2065),
    (-3/2, 5567/12390, -1/2, 928/2065)]

/-- No even centre data exist for `(N, κ) = (59, 472)`, i.e. `(N, k) = (59, 8)`. -/
theorem isEmpty_centreDataEven_N59_K472 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 59) (hκ : R.rankOneKappa X = 472) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 59) (k := 8) (f := 6) (s := 6195)
    (e := 3) .i [3, 5, 7, 59] [] EvenCert.PairCert.certsN59K472 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
