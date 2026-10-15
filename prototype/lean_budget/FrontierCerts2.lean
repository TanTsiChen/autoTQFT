import PairExclusion

/-!
# Frontier pairs closed by two-moment certificates (part 2)

Pairs `(N, k)` of `budget_core` (`κ = N k`) that survive the first-moment and two-moment
criteria but whose first two moments are infeasible: `(8, 5)`, `(15, 6)`, `(20, 7)`, `(24, 7)`, `(28, 4)`, `(32, 13)`, `(38, 5)`.

Each exclusion is an instance of `isEmpty_centreDataEven_of_pairCert` (`PairExclusion.lean`);
the certificates were found with `scripts/pair_certificate.py` and all finite checks are run by
the kernel (`decide +kernel`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (8, 5)`: `κ = 40`,
`κ² + 4N = 1632 = 4² · 102`, Gauss primes `[3, 17]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN8K40 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -32/51, -1/2, 32/51),
    (-3/2, -32/51, -1/2, -32/51),
    (-3/2, 32/51, -1/2, -32/51),
    (-3/2, 32/51, -1/2, 32/51)]

/-- No even centre data exist for `(N, κ) = (8, 40)`, i.e. `(N, k) = (8, 5)`. -/
theorem isEmpty_centreDataEven_N8_K40 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 8) (hκ : R.rankOneKappa X = 40) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 8) (k := 5) (f := 4) (s := 102)
    (e := 8) .rm2 [3, 17] [] EvenCert.PairCert.certsN8K40 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (15, 6)`: `κ = 90`,
`κ² + 4N = 8160 = 4² · 510`, Gauss primes `[3, 5, 17]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN15K90 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -128/255, -1/2, -128/255),
    (-3/2, 128/255, -1/2, 128/255)]

/-- No even centre data exist for `(N, κ) = (15, 90)`, i.e. `(N, k) = (15, 6)`. -/
theorem isEmpty_centreDataEven_N15_K90 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 15) (hκ : R.rankOneKappa X = 90) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 15) (k := 6) (f := 4) (s := 510)
    (e := 5) .rm2 [3, 5, 17] [] EvenCert.PairCert.certsN15K90 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (20, 7)`: `κ = 140`,
`κ² + 4N = 19680 = 4² · 1230`, Gauss primes `[3, 5, 41]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN20K140 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -64/123, -1/2, 64/123),
    (-3/2, -64/123, -1/2, -64/123),
    (-3/2, 64/123, -1/2, -64/123),
    (-3/2, 64/123, -1/2, 64/123)]

/-- No even centre data exist for `(N, κ) = (20, 140)`, i.e. `(N, k) = (20, 7)`. -/
theorem isEmpty_centreDataEven_N20_K140 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 20) (hκ : R.rankOneKappa X = 140) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 20) (k := 7) (f := 4) (s := 1230)
    (e := 7) .rm2 [3, 5, 41] [] EvenCert.PairCert.certsN20K140 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (24, 7)`: `κ = 168`,
`κ² + 4N = 28320 = 4² · 1770`, Gauss primes `[3, 5, 59]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN24K168 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -464/885, -1/2, 464/885),
    (-3/2, -464/885, -1/2, -464/885),
    (-3/2, 464/885, -1/2, -464/885),
    (-3/2, 464/885, -1/2, 464/885)]

/-- No even centre data exist for `(N, κ) = (24, 168)`, i.e. `(N, k) = (24, 7)`. -/
theorem isEmpty_centreDataEven_N24_K168 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 24) (hκ : R.rankOneKappa X = 168) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 24) (k := 7) (f := 4) (s := 1770)
    (e := 8) .r2 [3, 5, 59] [] EvenCert.PairCert.certsN24K168 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (28, 4)`: `κ = 112`,
`κ² + 4N = 12656 = 4² · 791`, Gauss primes `[7, 113]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN28K112 : List EvenCert.PairCert.Q4 :=
  [(-2, -671/791, -1, 96/113),
    (-2, -671/791, -1, -96/113),
    (-2, 671/791, -1, -96/113),
    (-2, 671/791, -1, 96/113)]

/-- No even centre data exist for `(N, κ) = (28, 112)`, i.e. `(N, k) = (28, 4)`. -/
theorem isEmpty_centreDataEven_N28_K112 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 28) (hκ : R.rankOneKappa X = 112) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 28) (k := 4) (f := 4) (s := 791)
    (e := 6) .i [7, 113] [] EvenCert.PairCert.certsN28K112 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (32, 13)`: `κ = 416`,
`κ² + 4N = 173184 = 8² · 2706`, Gauss primes `[3, 11, 41]`, other Cauchy primes `[]`. -/
def EvenCert.PairCert.certsN32K416 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -800/1353, -1/2, 800/1353),
    (-3/2, -800/1353, -1/2, -800/1353),
    (-3/2, 800/1353, -1/2, -800/1353),
    (-3/2, 800/1353, -1/2, 800/1353)]

/-- No even centre data exist for `(N, κ) = (32, 416)`, i.e. `(N, k) = (32, 13)`. -/
theorem isEmpty_centreDataEven_N32_K416 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 32) (hκ : R.rankOneKappa X = 416) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 32) (k := 13) (f := 8) (s := 2706)
    (e := 12) .r2 [3, 11, 41] [] EvenCert.PairCert.certsN32K416 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

/-- Two-moment certificate for `(N, k) = (38, 5)`: `κ = 190`,
`κ² + 4N = 36252 = 6² · 1007`, Gauss primes `[19, 53]`, other Cauchy primes `[3]`. -/
def EvenCert.PairCert.certsN38K190 : List EvenCert.PairCert.Q4 :=
  [(-3/2, -1871/2014, -1/2, 936/1007),
    (-3/2, -1871/2014, -1/2, -936/1007),
    (-3/2, 1871/2014, -1/2, -936/1007),
    (-3/2, 1871/2014, -1/2, 936/1007)]

/-- No even centre data exist for `(N, κ) = (38, 190)`, i.e. `(N, k) = (38, 5)`. -/
theorem isEmpty_centreDataEven_N38_K190 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 38) (hκ : R.rankOneKappa X = 190) :
    IsEmpty (CentreDataEven E X) :=
  isEmpty_centreDataEven_of_pairCert E F X h hirr (N := 38) (k := 5) (f := 6) (s := 1007)
    (e := 3) .i [19, 53] [3] EvenCert.PairCert.certsN38K190 hN (by rw [hκ])
    (by norm_num) (by norm_num) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)

end AutoTQFT
