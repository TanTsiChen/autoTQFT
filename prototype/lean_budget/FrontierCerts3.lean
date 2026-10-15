import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 3)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(9, 38)`, `(15, 14)`, `(23, 6)`, `(24, 8)`, `(28, 9)`, `(34, 13)`, `(39, 10)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (9, 38)`: `κ = 342`,
`κ² + 4N = 117000 = 30² · 130`, Gauss primes `[5, 13]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN9K342 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -48/65, -1/2, -48/65),
    (-3/2, 48/65, -1/2, 48/65)]

/-- No even centre data exist for `(N, κ) = (9, 342)`, i.e. `(N, k) = (9, 38)`. -/
theorem isEmpty_centreDataEven_N9_K342 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 9) (hκ : R.rankOneKappa X = 342) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 9) (k := 38) (f := 30) (s := 130)
    (e := 4) .r2 [5, 13] [3] EvenCert.PairCert.certsN9K342 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (15, 14)`: `κ = 210`,
`κ² + 4N = 44160 = 8² · 690`, Gauss primes `[3, 5, 23]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN15K210 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -176/345, -1/2, -176/345),
    (-3/2, 176/345, -1/2, 176/345)]

/-- No even centre data exist for `(N, κ) = (15, 210)`, i.e. `(N, k) = (15, 14)`. -/
theorem isEmpty_centreDataEven_N15_K210 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 15) (hκ : R.rankOneKappa X = 210) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 15) (k := 14) (f := 8) (s := 690)
    (e := 7) .r2 [3, 5, 23] [] EvenCert.PairCert.certsN15K210 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (23, 6)`: `κ = 138`,
`κ² + 4N = 19136 = 8² · 299`, Gauss primes `[13, 23]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN23K138 : List EvenCert.PairCert.Q4 :=
  [(-2, -263/299, -1, -264/299),
    (-2, 263/299, -1, 264/299)]

/-- No even centre data exist for `(N, κ) = (23, 138)`, i.e. `(N, k) = (23, 6)`. -/
theorem isEmpty_centreDataEven_N23_K138 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 23) (hκ : R.rankOneKappa X = 138) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 23) (k := 6) (f := 8) (s := 299)
    (e := 6) .i [13, 23] [] EvenCert.PairCert.certsN23K138 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (24, 8)`: `κ = 192`,
`κ² + 4N = 36960 = 4² · 2310`, Gauss primes `[3, 5, 7, 11]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN24K192 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -32/77, -1/2, 32/77),
    (-3/2, -32/77, -1/2, -32/77),
    (-3/2, 32/77, -1/2, -32/77),
    (-3/2, 32/77, -1/2, 32/77)]

/-- No even centre data exist for `(N, κ) = (24, 192)`, i.e. `(N, k) = (24, 8)`. -/
theorem isEmpty_centreDataEven_N24_K192 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 24) (hκ : R.rankOneKappa X = 192) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 24) (k := 8) (f := 4) (s := 2310)
    (e := 8) .rm2 [3, 5, 7, 11] [] EvenCert.PairCert.certsN24K192 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (28, 9)`: `κ = 252`,
`κ² + 4N = 63616 = 8² · 994`, Gauss primes `[7, 71]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN28K252 : List EvenCert.PairCert.Q4 :=
  [(-2, -60/71, -1, 60/71),
    (-2, -60/71, -1, -60/71),
    (-2, 60/71, -1, -60/71),
    (-2, 60/71, -1, 60/71)]

/-- No even centre data exist for `(N, κ) = (28, 252)`, i.e. `(N, k) = (28, 9)`. -/
theorem isEmpty_centreDataEven_N28_K252 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 28) (hκ : R.rankOneKappa X = 252) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 28) (k := 9) (f := 8) (s := 994)
    (e := 9) .r2 [7, 71] [] EvenCert.PairCert.certsN28K252 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (34, 13)`: `κ = 442`,
`κ² + 4N = 195500 = 10² · 1955`, Gauss primes `[5, 17, 23]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN34K442 : List EvenCert.PairCert.Q4 :=
  [(-2, -1409/1955, -1, 1408/1955),
    (-2, -1409/1955, -1, -1408/1955),
    (-2, 1409/1955, -1, -1408/1955),
    (-2, 1409/1955, -1, 1408/1955)]

/-- No even centre data exist for `(N, κ) = (34, 442)`, i.e. `(N, k) = (34, 13)`. -/
theorem isEmpty_centreDataEven_N34_K442 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 34) (hκ : R.rankOneKappa X = 442) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 34) (k := 13) (f := 10) (s := 1955)
    (e := 3) .i [5, 17, 23] [] EvenCert.PairCert.certsN34K442 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (39, 10)`: `κ = 390`,
`κ² + 4N = 152256 = 8² · 2379`, Gauss primes `[3, 13, 61]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN39K390 : List EvenCert.PairCert.Q4 :=
  [(-1, -1441/2379, -1, -480/793),
    (-1, 1441/2379, -1, 480/793)]

/-- No even centre data exist for `(N, κ) = (39, 390)`, i.e. `(N, k) = (39, 10)`. -/
theorem isEmpty_centreDataEven_N39_K390 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 39) (hκ : R.rankOneKappa X = 390) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 39) (k := 10) (f := 8) (s := 2379)
    (e := 6) .i [3, 13, 61] [] EvenCert.PairCert.certsN39K390 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
