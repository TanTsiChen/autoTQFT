import Gaps
import SphericalOfRankOne
import RankTwoExclusion
import NTwoExclusion
import NThreeUniform
import ThirdRotationAllBranch

/-!
# The multiplicity budget theorem

Targets, from the strongest down:

* `budget_theorem` — the multiplicity budget conjecture `Conjecture` itself: every fusion
  ring categorifiable over `ℂ` satisfies `M² + M ≤ FPdim - rank + 2`.
* `budget_spherical` — the same for spherical fusion categories.
* `budget_spherical_odd` — for spherical fusion categories whose rank-one maximizers have odd
  `N` and odd `κ` (already a consequence of `budget_of_centreData_odd` and
  `centreData_exists`).

What is known (all proved in this project): a violator has a distinguished rank-one maximizer
`X` with `κ = N k`, `k ≥ 3`, irrational `d_X` (`violation_isRankOneExtension`,
`ds_lemma_4_3`); `Conjecture ↔ κ ≤ 2N` for every categorifiable rank-one extension with
irrational `d_X` (`conjecture_iff_sharp'`); every spherical realization carries `CentreData`
and `CentreDataEven` (`centreData_exists`, `centreDataEven_exists`); odd `N`, `κ` gives
`κ = N` (`CentreData.kappa_eq_N`); the square-moment problem (`moments_at`, `mass`,
`weak_duality`, `exists_branch`, `exists_t_two`) excludes the five listed `(N, κ)`; every
fusion realization has a spherical realization of a ring on `ι × Bool` over `R`
(`FusionRealization.nonempty_pivData`).

**Status.** `budget_spherical_odd` is proved. `budget_theorem` is proved from `budget_spherical`
via `FusionRealization.sphericalCategorifiable_of_rankOne` (every categorification of a rank-one
violator is spherically realizable on the same ring). `budget_spherical` is proved from
`budget_core` (the cases `N = 1` and odd `N`, `k` are excluded). `budget_core` is proved for
`N ≤ 4`; the remaining case `N ≥ 5` (`budget_core_N_ge_five`) is the only `sorry`; see
`BUDGET_STATUS.md`.
-/

namespace AutoTQFT

/-- The budget for spherical fusion categories with odd parameters at every rank-one
maximizer. -/
theorem budget_spherical_odd {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R) (F : FPDim R)
    (hodd : ∀ X, R.IsRankOneExtension X → R.N X X X = R.maxMult →
      Odd (R.rankOneN X) ∧ Odd (R.rankOneKappa X)) :
    MultiplicityBudget R F :=
  E.budget_of_centreData_odd F (fun X h _ => centreData_exists E X h) hodd

/-- **The open core, `N ≥ 5`.** No spherical realization of a rank-one extension with irrational
`d_X` has even centre data with `κ = N k`, `k ≥ 3`, `N ≥ 5` and `N`, `k` not both odd.
This is the only `sorry` in the project; `N = 2, 3, 4` are proved (`budget_core`). -/
theorem budget_core_N_ge_five {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R) (F : FPDim R) (X : ι) (h : R.IsRankOneExtension X)
    (hirr : Irrational (F.d X)) (D : CentreDataEven E X) (hk : 3 ≤ D.k)
    (hN : 5 ≤ R.rankOneN X) (hpar : ¬ (Odd (R.rankOneN X) ∧ Odd D.k)) : False := by
  have hirr' := E.dimS_not_rational F h hirr
  by_cases hpt : ∀ c, c ≠ X → R.N X X c = 1
  · -- pointed `K`
    by_cases h23 : R.rankOneN X % 3 = 2 ∧ 3 ∣ D.k
    · -- proved subcase: the all-branch third-rotation exclusion
      exact E.no_pointed_of_two h hpt hirr' D.k (by omega) D.hk h23.1 h23.2
    · -- open: pointed `K` with `N ≢ 2 (mod 3)` or `3 ∤ k`. The `p`-th rotation analogues of
      -- the third-rotation argument give no further exclusion for primes `p ≥ 5`: their trace
      -- constraint is always satisfied (`SphericalRealization.fsInd_traceFormP`).
      sorry
  · -- open: non-pointed `K`
    sorry

/-- **The open core.** No spherical realization of a rank-one extension with irrational `d_X`
has even centre data with `κ = N k`, `k ≥ 3`, `N ≥ 2` and `N`, `k` not both odd.
(`k ≥ 3` is the violator range; `N = 1` is excluded by `k_le_two_of_rankOneN_eq_one`; odd `N`
with odd `k` by `CentreData.kappa_eq_N`.) The cases `N = 2` (`no_sphericalRealization_N_two`),
`N = 3` (`no_sphericalRealization_N3`) and `N = 4` (`no_sphericalRealization_N4`) are proved for
every `k ≥ 3`; `N ≥ 5` is the open statement `budget_core_N_ge_five`. -/
theorem budget_core {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R) (F : FPDim R) (X : ι) (h : R.IsRankOneExtension X)
    (hirr : Irrational (F.d X)) (D : CentreDataEven E X) (hk : 3 ≤ D.k)
    (hN : 2 ≤ R.rankOneN X) (hpar : ¬ (Odd (R.rankOneN X) ∧ Odd D.k)) : False := by
  have hκ := D.hk
  rcases (by omega : R.rankOneN X = 2 ∨ R.rankOneN X = 3 ∨ R.rankOneN X = 4 ∨
      5 ≤ R.rankOneN X) with h2 | h3 | h4 | h5
  · exact no_sphericalRealization_N_two E F X h hirr h2 D hk
  · exact no_sphericalRealization_N3 E F X h hirr h3 (by rw [hκ, h3]) hk
  · exact no_sphericalRealization_N4 E F X h hirr h4 (by rw [hκ, h4]) hk
  · exact budget_core_N_ge_five E F X h hirr D hk h5 hpar

/-- The budget for spherical fusion categories. -/
theorem budget_spherical : ConjectureFor fun _ _ _ R => SphericalCategorifiable R := by
  rintro ι _ _ R ⟨E⟩ F
  by_contra hviol
  obtain ⟨X, h, -, hle, hirr⟩ := F.violation_isRankOneExtension hviol
  obtain ⟨D⟩ := centreDataEven_exists E F X h hirr
  have hirr' := E.dimS_not_rational F h hirr
  have hN1 : 1 ≤ R.rankOneN X := h.one_le_rankOneN
  have hkk := D.hk
  have hk3 : 3 ≤ D.k := by
    by_contra hk
    push Not at hk
    interval_cases hk' : D.k <;> rw [hkk] at hle <;> nlinarith
  rcases Nat.lt_or_ge (R.rankOneN X) 2 with hN | hN
  · have := D.k_le_two_of_rankOneN_eq_one h hirr' (by omega)
    omega
  by_cases hpar : Odd (R.rankOneN X) ∧ Odd D.k
  · have hκodd : Odd (R.rankOneKappa X) := by rw [hkk]; exact hpar.1.mul hpar.2
    have := D.toCentreData.kappa_eq_N h hpar.1 hκodd
    rw [hkk] at this
    have : R.rankOneN X * D.k = R.rankOneN X * 1 := by omega
    have := Nat.eq_of_mul_eq_mul_left (by omega) this
    omega
  · exact budget_core E F X h hirr D hk3 hN hpar

/-- **The multiplicity budget theorem.** -/
theorem budget_theorem : Conjecture := by
  rintro ι _ _ R ⟨E⟩ F
  by_contra hviol
  obtain ⟨X, h, -, hle, hirr⟩ := F.violation_isRankOneExtension hviol
  exact hviol (budget_spherical ι R
    (E.sphericalCategorifiable_of_rankOne F h hirr (by omega)) F)

end AutoTQFT
