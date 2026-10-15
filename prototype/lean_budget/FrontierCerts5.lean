import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 5)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(39, 58)`, `(42, 3)`, `(49, 10)`, `(52, 3)`, `(56, 7)`, `(59, 12)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (39, 58)`: `κ = 2262`,
`κ² + 4N = 5116800 = 40² · 3198`, Gauss primes `[3, 13, 41]`, other Cauchy primes `[5]`. -/
def EvenCert.PairCert.certsN39K2262 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -320/533, -1/2, -320/533),
    (-3/2, 320/533, -1/2, 320/533)]

/-- No even centre data exist for `(N, κ) = (39, 2262)`, i.e. `(N, k) = (39, 58)`. -/
theorem isEmpty_centreDataEven_N39_K2262 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 39) (hκ : R.rankOneKappa X = 2262) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 39) (k := 58) (f := 40) (s := 3198)
    (e := 7) .rm2 [3, 13, 41] [5] EvenCert.PairCert.certsN39K2262 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (42, 3)`: `κ = 126`,
`κ² + 4N = 16044 = 2² · 4011`, Gauss primes `[3, 7, 191]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN42K126 : List EvenCert.PairCert.Q4 :=
  [(-1, -2281/4011, -1, 760/1337),
    (-1, -2281/4011, -1, -760/1337),
    (-1, 2281/4011, -1, -760/1337),
    (-1, 2281/4011, -1, 760/1337)]

/-- No even centre data exist for `(N, κ) = (42, 126)`, i.e. `(N, k) = (42, 3)`. -/
theorem isEmpty_centreDataEven_N42_K126 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 42) (hκ : R.rankOneKappa X = 126) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 42) (k := 3) (f := 2) (s := 4011)
    (e := 3) .i [3, 7, 191] [] EvenCert.PairCert.certsN42K126 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (49, 10)`: `κ = 490`,
`κ² + 4N = 240296 = 14² · 1226`, Gauss primes `[613]`, other Cauchy primes `[7]`. -/
def EvenCert.PairCert.certsN49K490 : List EvenCert.PairCert.Q4 :=
  [(-2, -612/613, -1, -612/613),
    (-2, 612/613, -1, 612/613)]

/-- No even centre data exist for `(N, κ) = (49, 490)`, i.e. `(N, k) = (49, 10)`. -/
theorem isEmpty_centreDataEven_N49_K490 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 49) (hκ : R.rankOneKappa X = 490) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 49) (k := 10) (f := 14) (s := 1226)
    (e := 4) .r2 [613] [7] EvenCert.PairCert.certsN49K490 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (52, 3)`: `κ = 156`,
`κ² + 4N = 24544 = 4² · 1534`, Gauss primes `[13, 59]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN52K156 : List EvenCert.PairCert.Q4 :=
  [(-2, -696/767, -1, 696/767),
    (-2, -696/767, -1, -696/767),
    (-2, 696/767, -1, -696/767),
    (-2, 696/767, -1, 696/767)]

/-- No even centre data exist for `(N, κ) = (52, 156)`, i.e. `(N, k) = (52, 3)`. -/
theorem isEmpty_centreDataEven_N52_K156 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 52) (hκ : R.rankOneKappa X = 156) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 52) (k := 3) (f := 4) (s := 1534)
    (e := 7) .rm2 [13, 59] [] EvenCert.PairCert.certsN52K156 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (56, 7)`: `κ = 392`,
`κ² + 4N = 153888 = 4² · 9618`, Gauss primes `[3, 7, 229]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN56K392 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -912/1603, -1/2, 912/1603),
    (-3/2, -912/1603, -1/2, -912/1603),
    (-3/2, 912/1603, -1/2, -912/1603),
    (-3/2, 912/1603, -1/2, 912/1603)]

/-- No even centre data exist for `(N, κ) = (56, 392)`, i.e. `(N, k) = (56, 7)`. -/
theorem isEmpty_centreDataEven_N56_K392 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 56) (hκ : R.rankOneKappa X = 392) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 56) (k := 7) (f := 4) (s := 9618)
    (e := 8) .r2 [3, 7, 229] [] EvenCert.PairCert.certsN56K392 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (59, 12)`: `κ = 708`,
`κ² + 4N = 501500 = 10² · 5015`, Gauss primes `[5, 17, 59]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN59K708 : List EvenCert.PairCert.Q4 :=
  [(-2, -3713/5015, -1, -3712/5015),
    (-2, 3713/5015, -1, 3712/5015)]

/-- No even centre data exist for `(N, κ) = (59, 708)`, i.e. `(N, k) = (59, 12)`. -/
theorem isEmpty_centreDataEven_N59_K708 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 59) (hκ : R.rankOneKappa X = 708) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 59) (k := 12) (f := 10) (s := 5015)
    (e := 3) .i [5, 17, 59] [] EvenCert.PairCert.certsN59K708 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
