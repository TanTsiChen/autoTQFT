import MomentDuality
import GaloisExchange

/-!
# The Galois-conjugate first moment and the case `N = 1`

For even centre data, the first remaining moment is
`P₁ = ∑ w_Z θ_Z = -(k/2)(2x - κ + k)` (`first_moment`). A Galois automorphism of `ℚ(ζ)`
exchanging the two roots `x, κ - x` maps `P₁` to another moment `∑ w_Z θ_Z^u`, whose modulus is
again at most the mass `W = 2N + (N² - 1)k²/2`. Hence
`(k/2)|2(κ - x) - κ + k| ≤ W` (`conj_first_moment_bound`).

For `N = 1` (rank-two rings `X² = 1 + κX`) the mass is `W = 2` and the two bounds multiply to
`k² ≤ 4`, so `k ≤ 2` (`k_le_two_of_rankOneN_eq_one`).
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- The Galois-conjugate first-moment bound. -/
theorem conj_first_moment_bound (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ((D.k : ℝ) / 2) * ‖2 * ((R.rankOneKappa X : ℂ) - E.dimS X) - (R.rankOneKappa X : ℂ) + D.k‖ ≤
      2 * (R.rankOneN X : ℝ) + ((R.rankOneN X : ℝ) ^ 2 - 1) * (D.k : ℝ) ^ 2 / 2 := by
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let : IsCyclotomicExtension {D.M} ℚ F := D.toCentreData.cyclotomic
  let ζ : F := ⟨D.ζ, IntermediateField.mem_adjoin_simple_self ℚ D.ζ⟩
  let d : F := ⟨E.dimS X, D.mem_d⟩
  let θ : D.Z → F := fun z => ⟨D.θ z, D.mem_θ z⟩
  have hζ : IsPrimitiveRoot ζ D.M :=
    D.hζ.of_map_of_injective (f := F.subtype) Subtype.val_injective
  have hd : d ^ 2 = (R.rankOneN X : F) + (R.rankOneKappa X : F) * d := by
    apply Subtype.ext
    push_cast
    exact E.dimS_X_quadratic h
  have hirrF : d ∉ Set.range (algebraMap ℚ F) := by
    rintro ⟨q, hq⟩
    apply hirr
    exact ⟨q, congrArg (fun x : F => (x : ℂ)) hq⟩
  obtain ⟨σ, u, hσd, -, hσζ, -⟩ := exists_aut_exchange_roots_cyclotomic
    D.M ζ hζ (R.rankOneN X) (R.rankOneKappa X) d hd hirrF
  have hroot (x : F) (hx : x ^ D.M = 1) : σ x = x ^ u := by
    obtain ⟨i, _, hi⟩ := hζ.eq_pow_of_pow_eq_one hx
    rw [← hi, map_pow, hσζ, ← pow_mul, ← pow_mul, Nat.mul_comm u i]
  let S := (univ.erase D.z₁).erase D.zV
  let PF : F := ∑ z ∈ S, (D.wq z : F) * θ z
  have hcoe (z : D.Z) (m : ℕ) : (((D.wq z : F) * θ z ^ m : F) : ℂ) = D.w z * D.θ z ^ m := by
    rw [← D.coe_wq]
    push_cast
    rfl
  have hPF : PF = -((D.k : F) / 2) * (2 * d - (R.rankOneKappa X : F) + D.k) := by
    apply Subtype.ext
    have h1 : (PF : ℂ) = ∑ z ∈ S, D.w z * D.θ z ^ 1 := by
      simp only [PF, AddSubmonoidClass.coe_finsetSum]
      refine sum_congr rfl fun z _ => ?_
      rw [← hcoe z 1, pow_one]
    rw [h1, D.first_moment h hN hirr]
    push_cast
    rfl
  have hσPF : σ PF = ∑ z ∈ S, (D.wq z : F) * θ z ^ u := by
    simp only [PF, map_sum, map_mul, map_ratCast]
    refine sum_congr rfl fun z _ => ?_
    rw [hroot (θ z) (Subtype.ext (D.hθ z))]
  have hval : (∑ z ∈ S, D.w z * D.θ z ^ u) =
      -((D.k : ℂ) / 2) * (2 * ((R.rankOneKappa X : ℂ) - E.dimS X) -
        (R.rankOneKappa X : ℂ) + D.k) := by
    have h2 := congrArg (fun y : F => (y : ℂ)) (hσPF.symm.trans (congrArg σ hPF))
    simp only [AddSubmonoidClass.coe_finsetSum, hcoe] at h2
    rw [h2]
    simp only [map_mul, map_neg, map_div₀, map_sub, map_add, map_natCast, map_ofNat, hσd]
    push_cast
    rfl
  have hle := D.norm_moment_le S u
  rw [hval, D.sum_norm_w h hN hirr] at hle
  rw [norm_mul, norm_neg, norm_div, Complex.norm_natCast, Complex.norm_ofNat] at hle
  exact hle

/-- **Rank two.** For `N = 1` the even centre data force `k ≤ 2`. -/
theorem k_le_two_of_rankOneN_eq_one (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hN1 : R.rankOneN X = 1) : D.k ≤ 2 := by
  have hN : 0 < R.rankOneN X := by omega
  have h1 := D.first_moment_bound h hN hirr
  have h2 := D.conj_first_moment_bound h hN hirr
  have hκ : (R.rankOneKappa X : ℂ) = D.k := by rw [D.hk, hN1]; simp
  rw [hκ, hN1] at h1 h2
  simp only [Nat.cast_one, one_pow, sub_self, zero_mul, zero_div, add_zero, mul_one] at h1 h2
  have e1 : (2 : ℂ) * E.dimS X - D.k + D.k = 2 * E.dimS X := by ring
  have e2 : (2 : ℂ) * (D.k - E.dimS X) - D.k + D.k = 2 * (D.k - E.dimS X) := by ring
  rw [e1, norm_mul, Complex.norm_ofNat] at h1
  rw [e2, norm_mul, Complex.norm_ofNat] at h2
  have hprod : E.dimS X * ((D.k : ℂ) - E.dimS X) = -1 := by
    have hq := E.dimS_X_quadratic h
    rw [hN1, hκ] at hq
    push_cast at hq
    linear_combination -hq
  have hn : ‖E.dimS X‖ * ‖(D.k : ℂ) - E.dimS X‖ = 1 := by
    rw [← norm_mul, hprod, norm_neg, norm_one]
  by_contra hk
  push Not at hk
  have hk3 : (3 : ℝ) ≤ D.k := by exact_mod_cast hk
  have ha : 0 ≤ ‖E.dimS X‖ := norm_nonneg _
  have hb : 0 ≤ ‖(D.k : ℂ) - E.dimS X‖ := norm_nonneg _
  have h1' : (D.k : ℝ) * ‖E.dimS X‖ ≤ 2 := by nlinarith
  have h2' : (D.k : ℝ) * ‖(D.k : ℂ) - E.dimS X‖ ≤ 2 := by nlinarith
  have : (D.k : ℝ) ^ 2 ≤ 4 := by
    have := mul_le_mul h1' h2' (by positivity) (by norm_num)
    nlinarith
  nlinarith

end CentreDataEven

end AutoTQFT
