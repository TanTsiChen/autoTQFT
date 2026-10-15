import PointedExclusion

/-!
# The pair `(N, k) = (4, 7)` is excluded

For `N = 4` the integral part of a rank-one extension is pointed
(`pointed_of_rankOneN_le_four`), so `t₂ ≥ 1` (`t_two_pos_of_pointed`, from `ν₂(c) = 1` for the
self-dual invertible objects, `InvertibleIndicator.lean`). The only branches of the two-moment
problem for `(4, 7)` that the earlier certificates could not close have `t₂ = 0`; the remaining
branches are closed by the two functionals below (found with
`scripts/pointed_certificate.py`; all finite checks are run by the kernel).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Two-moment certificate for `(N, k) = (4, 7)` on the branches `t₂ ≥ 1`: `κ = 28`,
`κ² + 4N = 800 = 20² · 2`, no Gauss primes, other Cauchy primes `[5]`. -/
def EvenCert.PairCert.certsPosN4K28 : List EvenCert.PairCert.Q4 :=
  [(-2, -1, -1, -1), (-2, 1, -1, 1)]

/-- **No spherical realization with `(N, κ) = (4, 28)`**, i.e. `(N, k) = (4, 7)`, and
irrational `d_X`. -/
theorem no_sphericalRealization_N4_K28 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 28) : False :=
  no_sphericalRealization_of_pairCertPointed E F X h hirr (N := 4) (k := 7) (f := 20) (s := 2)
    (e := 7) .r2 [] [5] EvenCert.PairCert.certsPosN4K28 hN (by rw [hκ]) (by norm_num)
    Nat.prime_two.prime.squarefree (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
    (by decide +kernel) (h.pointed_of_rankOneN_le_four (by rw [hN])) (by decide +kernel)
    (by decide +kernel)

end AutoTQFT
