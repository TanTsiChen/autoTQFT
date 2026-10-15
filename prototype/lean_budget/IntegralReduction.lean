import UnitMoments
import InductionCounting

/-!
# Reduction of `budget_core` to an integral programme

For even centre data `D` of a spherical rank-one extension with irrational `x = dim X`
(`κ = N k`), write `a_Z`, `b_Z` for the `K`-weight and the `X`-multiplicity of a centre simple
`Z`, `θ_Z` for its twist and `t_j` for the aggregate indicator of `K`.

* `bsq_moment`: the square masses `b_Z²` satisfy, for every `j`,
  `∑_Z b_Z² θ_Z^j = (2x - κ) ν_j(X) + k (κ - x) t_j`.
  Thus, once the indicators `ν_j(X)` and `t_j` are fixed, the twist distribution of the integer
  weights `b_Z²` is determined; conversely every integral solution has to make the right-hand side
  an integer combination of roots of unity.
* `ab_class_mass` (with `a_sq_class_mass`): for every twist value `ω`,
  `∑_{θ_Z = ω} a_Z b_Z = k ∑_{θ_Y = ω} (dim Y)²` over the simples `Y` of `Z(K)`.
* `w_class_eq`: per twist value, `∑_{θ_Z = ω} (b_Z - k a_Z/2)² = ∑_{θ_Z = ω} b_Z² -
  (k²/2) ∑_{θ_Y = ω} (dim Y)²`. So the `a`-part of the moment problem only enters through the
  integers `b_Z` and the per-twist masses of `Z(K)`.
* `two_dvd_M`: the twist modulus is even (from `ν₂(X) = ±1` and `nu_unit_X`, for `k ≥ 2`).

These are the identities used by the exploratory integral search `scripts/integral_program.py`
(see `BUDGET_STATUS.md`, round "exact integral programme").
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- **The square-mass moments.** For every `j`,
`∑_Z b_Z² θ_Z^j = (2x - κ) ν_j(X) + k (κ - x) t_j`, with `x = dim X`. -/
theorem bsq_moment (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (j : ℕ) :
    ∑ z, D.b z ^ 2 * D.θ z ^ j =
      (2 * E.dimS X - (R.rankOneKappa X : ℂ)) * D.ν j X +
        (D.k : ℂ) * ((R.rankOneKappa X : ℂ) - E.dimS X) * D.t j := by
  set x := E.dimS X with hxdef
  have hx0 : x ≠ 0 := by
    intro h0
    apply hirr
    exact ⟨0, by rw [map_zero, h0]⟩
  have hq : x ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * x := E.dimS_X_quadratic h
  have hkap : (R.rankOneKappa X : ℂ) = (R.rankOneN X : ℂ) * D.k := by
    rw [D.hk]; push_cast; ring
  have hns := D.ns j X
  rw [E.dimS_sq_sum_rankOne h] at hns
  have hns' : ((R.rankOneN X : ℂ) + x ^ 2) * D.ν j X =
      (∑ z, D.a z * D.b z * D.θ z ^ j) + x * ∑ z, D.b z ^ 2 * D.θ z ^ j := by
    rw [hns, mul_sum, ← sum_add_distrib]
    refine sum_congr rfl fun z _ => ?_
    rw [D.dim_eq_a_add_b h z]
    simp only [b]
    ring
  rw [(D.a_moments h hN hirr j).2] at hns'
  apply mul_left_cancel₀ hx0
  linear_combination (-1 : ℂ) * hns' + (-D.ν j X + D.k * D.t j) * hq - D.t j * hkap

/-- **Per-twist `a b`-masses.** For every `M`-th root of unity `ω`,
`∑_{θ_Z = ω} a_Z b_Z = k ∑_{θ_Y = ω} (dim Y)²`. -/
theorem ab_class_mass (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {ω : ℂ} (hω : ω ^ D.M = 1) :
    ∑ z ∈ univ.filter (fun z => D.θ z = ω), D.a z * D.b z =
      (D.k : ℂ) * ∑ y ∈ univ.filter (fun y => D.θK y = ω), (D.dimK y : ℂ) ^ 2 := by
  have hM : (D.M : ℂ) ≠ 0 := by exact_mod_cast NeZero.ne D.M
  apply mul_left_cancel₀ hM
  rw [← fourier_class_sum univ (fun z => D.a z * D.b z) D.θ (NeZero.ne D.M) D.hθ hω]
  rw [mul_left_comm, ← fourier_class_sum univ (fun y => (D.dimK y : ℂ) ^ 2) D.θK
    (NeZero.ne D.M) D.hθK hω, mul_sum]
  refine sum_congr rfl fun m _ => ?_
  rw [(D.a_moments h hN hirr m).2]
  have := D.hK m
  rw [show (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν m c) = D.t m from rfl] at this
  have hkap : (R.rankOneKappa X : ℂ) = (R.rankOneN X : ℂ) * D.k := by
    rw [D.hk]; push_cast; ring
  rw [hkap, ← this]
  ring

/-- **Per-twist completed squares.** For every `M`-th root of unity `ω`,
`∑_{θ_Z = ω} (b_Z - k a_Z / 2)² = ∑_{θ_Z = ω} b_Z² - (k² / 2) ∑_{θ_Y = ω} (dim Y)²`. -/
theorem w_class_eq (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {ω : ℂ} (hω : ω ^ D.M = 1) :
    ∑ z ∈ univ.filter (fun z => D.θ z = ω), D.w z =
      ∑ z ∈ univ.filter (fun z => D.θ z = ω), D.b z ^ 2 -
        (D.k : ℂ) ^ 2 / 2 * ∑ y ∈ univ.filter (fun y => D.θK y = ω), (D.dimK y : ℂ) ^ 2 := by
  have hexp : ∀ z, D.w z = D.b z ^ 2 - (D.k : ℂ) * (D.a z * D.b z) +
      (D.k : ℂ) ^ 2 / 4 * D.a z ^ 2 := by
    intro z; simp only [w]; ring
  simp only [hexp, sum_add_distrib, sum_sub_distrib, ← mul_sum]
  rw [D.ab_class_mass h hN hirr hω, D.a_sq_class_mass h hN hirr hω]
  ring

/-- **The twist modulus is even.** If `M` were odd, `σ_2 : ξ ↦ ξ²` would be an automorphism of
the cyclotomic field, and `nu_unit_X` would give `ν₂(X) ∈ {0, k}`, contradicting `ν₂(X) = ±1`
for `k ≥ 2`. -/
theorem two_dvd_M (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hk : 2 ≤ D.k) : 2 ∣ D.M := by
  by_contra hndvd
  have hcop : Nat.Coprime 2 D.M := (Nat.Prime.coprime_iff_not_dvd Nat.prime_two).mpr hndvd
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let : IsCyclotomicExtension {D.M} ℚ F := D.toCentreData.cyclotomic
  obtain ⟨σ, hσ⟩ := exists_aut_pow_of_coprime (F := F) D.M hcop
  obtain ⟨hfix, hswap⟩ := D.nu_unit_X h hN hirr hcop σ hσ
  have hν2 := D.ν2_selfdual X h.self_dual
  have hk' : (D.k : ℂ) ≠ 1 ∧ (D.k : ℂ) ≠ -1 := by
    constructor
    · intro h1
      have : (D.k : ℕ) = 1 := by exact_mod_cast h1
      omega
    · intro h1
      have h2 : ((D.k : ℕ) : ℝ) = -1 := by exact_mod_cast congrArg Complex.re h1
      have : (0 : ℝ) ≤ (D.k : ℝ) := Nat.cast_nonneg _
      linarith
  rcases D.aut_dF h σ with hd | hd
  · rw [hfix hd] at hν2
    rcases hν2 with h1 | h1 <;> norm_num at h1
  · rw [hswap hd] at hν2
    rcases hν2 with h1 | h1
    · exact hk'.1 h1
    · exact hk'.2 h1

end CentreDataEven

end AutoTQFT
