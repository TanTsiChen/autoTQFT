import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 4)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(14, 3)`, `(17, 22)`, `(24, 5)`, `(26, 4)`, `(30, 3)`, `(35, 4)`, `(40, 5)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (14, 3)`: `κ = 42`,
`κ² + 4N = 1820 = 2² · 455`, Gauss primes `[5, 7, 13]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN14K42 : List EvenCert.PairCert.Q4 :=
  [(-2, -289/455, -1, 288/455),
    (-2, -289/455, -1, -288/455),
    (-2, 289/455, -1, -288/455),
    (-2, 289/455, -1, 288/455)]

/-- No even centre data exist for `(N, κ) = (14, 42)`, i.e. `(N, k) = (14, 3)`. -/
theorem isEmpty_centreDataEven_N14_K42 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 14) (hκ : R.rankOneKappa X = 42) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 14) (k := 3) (f := 2) (s := 455)
    (e := 3) .i [5, 7, 13] [] EvenCert.PairCert.certsN14K42 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (17, 22)`: `κ = 374`,
`κ² + 4N = 139944 = 14² · 714`, Gauss primes `[3, 7, 17]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN17K374 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -64/119, -1/2, -64/119),
    (-3/2, 64/119, -1/2, 64/119)]

/-- No even centre data exist for `(N, κ) = (17, 374)`, i.e. `(N, k) = (17, 22)`. -/
theorem isEmpty_centreDataEven_N17_K374 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 17) (hκ : R.rankOneKappa X = 374) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 17) (k := 22) (f := 14) (s := 714)
    (e := 3) .r2 [3, 7, 17] [] EvenCert.PairCert.certsN17K374 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (24, 5)`: `κ = 120`,
`κ² + 4N = 14496 = 4² · 906`, Gauss primes `[3, 151]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN24K120 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -100/151, -1/2, 100/151),
    (-3/2, -100/151, -1/2, -100/151),
    (-3/2, 100/151, -1/2, -100/151),
    (-3/2, 100/151, -1/2, 100/151)]

/-- No even centre data exist for `(N, κ) = (24, 120)`, i.e. `(N, k) = (24, 5)`. -/
theorem isEmpty_centreDataEven_N24_K120 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 24) (hκ : R.rankOneKappa X = 120) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 24) (k := 5) (f := 4) (s := 906)
    (e := 8) .r2 [3, 151] [] EvenCert.PairCert.certsN24K120 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (26, 4)`: `κ = 104`,
`κ² + 4N = 10920 = 2² · 2730`, Gauss primes `[3, 5, 7, 13]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN26K104 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -192/455, -1/2, 192/455),
    (-3/2, -192/455, -1/2, -192/455),
    (-3/2, 192/455, -1/2, -192/455),
    (-3/2, 192/455, -1/2, 192/455)]

/-- No even centre data exist for `(N, κ) = (26, 104)`, i.e. `(N, k) = (26, 4)`. -/
theorem isEmpty_centreDataEven_N26_K104 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 26) (hκ : R.rankOneKappa X = 104) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 26) (k := 4) (f := 2) (s := 2730)
    (e := 4) .r2 [3, 5, 7, 13] [] EvenCert.PairCert.certsN26K104 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (30, 3)`: `κ = 90`,
`κ² + 4N = 8220 = 2² · 2055`, Gauss primes `[3, 5, 137]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN30K90 : List EvenCert.PairCert.Q4 :=
  [(-1, -363/685, -1, 1088/2055),
    (-1, -363/685, -1, -1088/2055),
    (-1, 363/685, -1, -1088/2055),
    (-1, 363/685, -1, 1088/2055)]

/-- No even centre data exist for `(N, κ) = (30, 90)`, i.e. `(N, k) = (30, 3)`. -/
theorem isEmpty_centreDataEven_N30_K90 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 30) (hκ : R.rankOneKappa X = 90) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 30) (k := 3) (f := 2) (s := 2055)
    (e := 3) .i [3, 5, 137] [] EvenCert.PairCert.certsN30K90 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (35, 4)`: `κ = 140`,
`κ² + 4N = 19740 = 2² · 4935`, Gauss primes `[3, 5, 7, 47]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN35K140 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -883/1974, -1/2, -736/1645),
    (-3/2, 883/1974, -1/2, 736/1645)]

/-- No even centre data exist for `(N, κ) = (35, 140)`, i.e. `(N, k) = (35, 4)`. -/
theorem isEmpty_centreDataEven_N35_K140 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 35) (hκ : R.rankOneKappa X = 140) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 35) (k := 4) (f := 2) (s := 4935)
    (e := 2) .i [3, 5, 7, 47] [] EvenCert.PairCert.certsN35K140 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (40, 5)`: `κ = 200`,
`κ² + 4N = 40160 = 4² · 2510`, Gauss primes `[5, 251]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN40K200 : List EvenCert.PairCert.Q4 :=
  [(-2, -200/251, -1, 200/251),
    (-2, -200/251, -1, -200/251),
    (-2, 200/251, -1, -200/251),
    (-2, 200/251, -1, 200/251)]

/-- No even centre data exist for `(N, κ) = (40, 200)`, i.e. `(N, k) = (40, 5)`. -/
theorem isEmpty_centreDataEven_N40_K200 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 40) (hκ : R.rankOneKappa X = 200) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 40) (k := 5) (f := 4) (s := 2510)
    (e := 8) .rm2 [5, 251] [] EvenCert.PairCert.certsN40K200 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
