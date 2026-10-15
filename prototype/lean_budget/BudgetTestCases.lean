import Gaps
import EvenCertN16K128
import VRowIntegrality

/-!
# The two test cases of `budget_core`

* `(N, k) = (16, 8)` (`κ = 128`, `s = 257`): **excluded**.
  `no_sphericalRealization_N16_K128`: no spherical realization of a rank-one extension with
  irrational `d_X`, `N = 16` and `κ = 128` exists. The first-moment bound is an equality
  for this pair (the needed mass `(c k / 2) · φ(257) = 8192` equals `W`), which forces every
  unit of square mass onto twists of order `257`; the second moment then breaks the tie.
  The proof in `EvenCertN16K128.lean` is a kernel-checked symbolic argument (no
  `native_decide`).
* `(N, k) = (361, 4)` (`κ = 1444`, `s = 5`): **not excluded**. Here we record the strongest
  consequence of Verlinde integrality of the `V`-row (`vRow_norm_dvd`) for simples of
  `K`-weight one: `vRow_test_361_4`, `b_Z ∈ {0, 2, 4}`. An aggregate configuration that
  survives all constraints we could evaluate is described in `BUDGET_STATUS.md`.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Test case `(16, 8)` is excluded**: no spherical realization of a rank-one extension with
irrational `d_X` has `N = 16` and `κ = 128`. -/
theorem no_sphericalRealization_N16_K128 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 16) (hκ : R.rankOneKappa X = 128) : False :=
  (isEmpty_centreDataEven_N16_K128 E F X h hirr hN hκ).false
    (centreDataEven_exists E F X h hirr).some

/-- **Test case `(361, 4)`, `V`-row integrality**: every simple object of the centre with
`K`-weight `a_Z = 1` has `b_Z ∈ {0, 2, 4}`. -/
theorem vRow_test_361_4 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 361) (hκ : R.rankOneKappa X = 1444)
    (Z : CategoryTheory.Center E.C) (hZ : CategoryTheory.Simple Z) (ha : E.aZ X Z = 1) :
    E.bZ X Z = 0 ∨ E.bZ X Z = 2 ∨ E.bZ X Z = 4 := by
  have hx := E.dimS_not_rational F h hirr
  have hk : R.rankOneKappa X = R.rankOneN X * 4 := by rw [hN, hκ]
  have hle := E.bZ_le_k_mul_aZ h hx 4 hk Z hZ (by omega)
  have hdvd := E.vRow_norm_dvd h hx 4 hk Z hZ
  rw [ha, hN] at hdvd
  rw [ha] at hle
  generalize E.bZ X Z = b at hle hdvd ⊢
  interval_cases b <;> simp_all

end AutoTQFT
