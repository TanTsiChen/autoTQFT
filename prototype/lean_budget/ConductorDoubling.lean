import UnitIndicatorGalois

/-!
# The second moment doubles the conductor (`second_moment_conductor_doubling`)

Let `D : CentreDataEven E X` be centre data of a spherical rank-one extension with irrational
`d = dim X`, `κ = N k`, and let `M` be its twist modulus (every centre twist is an `M`-th root of
unity, `ζ` a primitive `M`-th root). Put `δ = 2d - κ` (so `δ² = Δ = κ² + 4N`).

**Theorem** (`CentreDataEven.second_moment_conductor_doubling`). If `k ≥ 3` then
1. `M` is even (if `M` were odd, `σ₂ : ζ ↦ ζ²` would give `ν₂(X) ∈ {0, k}`, while `ν₂(X) = ±1`);
2. `δ ∈ ℚ(ζ²) = ℚ(ζ_{M/2})`: the moment identity at `j = 2`,
   `∑_Z w_Z θ_Z² = δ (ν₂(X) - k t₂/2) - k²/2`, can be solved for `δ` because
   `ν₂(X) - k t₂/2 ≠ 0` (`ν₂(X) = ±1`, `t₂ ∈ ℤ`, `k ≥ 3`).

Hence `ℚ(√Δ) ⊆ ℚ(ζ_{M/2})`; by the conductor–discriminant theorem (not formalized here) this is
`f ∣ M/2`, i.e. `2f ∣ M`, with `f` the conductor of `ℚ(√Δ)`.

Calibration: for `Z/3 + 6` (`k = 2`, `t₂ = 1`, `ν₂ = 1`) the coefficient `ν₂ - k t₂/2` vanishes,
so the hypothesis `k ≥ 3` is necessary for this argument.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

/-- `t₂ = ∑_{c ≠ X} N_{XX}^c ν₂(c)` is an integer. -/
theorem t_two_int : ∃ n : ℤ, D.t 2 = n := by
  have hc : ∀ c : ι, ∃ n : ℤ, (R.N X X c : ℂ) * D.ν 2 c = n := by
    intro c
    by_cases hd : R.dual c = c
    · rcases D.ν2_selfdual c hd with h1 | h1
      · exact ⟨R.N X X c, by rw [h1]; push_cast; ring⟩
      · exact ⟨-(R.N X X c : ℤ), by rw [h1]; push_cast; ring⟩
    · exact ⟨0, by rw [D.ν2_not_selfdual c hd]; simp⟩
  choose f hf using hc
  refine ⟨∑ c ∈ univ.erase X, f c, ?_⟩
  simp only [t, Int.cast_sum, hf]

/-- **`second_moment_conductor_doubling`.** For `k ≥ 3`: the twist modulus `M` is even and
`δ = 2 dim X - κ` lies in `ℚ(ζ²) = ℚ(ζ_{M/2})`. -/
theorem second_moment_conductor_doubling (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hk : 3 ≤ D.k) :
    2 ∣ D.M ∧
      2 * E.dimS X - (R.rankOneKappa X : ℂ) ∈ IntermediateField.adjoin ℚ ({D.ζ ^ 2} : Set ℂ) := by
  classical
  have hν2 : D.ν 2 X = 1 ∨ D.ν 2 X = -1 := D.ν2_selfdual X h.self_dual
  constructor
  · -- `M` is even
    by_contra hodd
    have hcop : Nat.Coprime 2 D.M := (Nat.Prime.coprime_iff_not_dvd Nat.prime_two).mpr hodd
    have : IsCyclotomicExtension {D.M} ℚ (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) :=
      D.toCentreData.cyclotomic
    obtain ⟨σ, hσ⟩ := exists_aut_pow_of_coprime
      (F := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) D.M hcop
    have hu := D.nu_unit_X h hN hirr hcop σ hσ
    have hk' : (D.k : ℂ) ≠ 1 ∧ (D.k : ℂ) ≠ -1 := by
      constructor
      · intro h1; have : (D.k : ℝ) = 1 := by exact_mod_cast h1
        have : D.k = 1 := by exact_mod_cast this
        omega
      · intro h1
        have h2 : ((D.k : ℤ) : ℂ) = ((-1 : ℤ) : ℂ) := by push_cast; exact h1
        have : (D.k : ℤ) = -1 := Int.cast_injective h2
        omega
    rcases D.aut_dF h σ with hfix | hex
    · have h0 := hu.1 hfix
      rcases hν2 with h1 | h1 <;> rw [h1] at h0 <;> norm_num at h0
    · have h0 := hu.2 hex
      rcases hν2 with h1 | h1 <;> rw [h1] at h0
      · exact hk'.1 h0.symm
      · exact hk'.2 h0.symm
  · -- `δ ∈ ℚ(ζ²)`
    set L := IntermediateField.adjoin ℚ ({D.ζ ^ 2} : Set ℂ)
    have hz2 : D.ζ ^ 2 ∈ L := IntermediateField.mem_adjoin_simple_self ℚ _
    have hrat : ∀ q : ℚ, (q : ℂ) ∈ L := fun q => by simp
    have hθ2 : ∀ z, D.θ z ^ 2 ∈ L := by
      intro z
      obtain ⟨a, -, ha⟩ := D.hζ.eq_pow_of_pow_eq_one (D.hθ z)
      rw [← ha, ← pow_mul, mul_comm, pow_mul]
      exact pow_mem hz2 a
    have hS : (∑ z ∈ (Finset.univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ 2) ∈ L := by
      refine sum_mem fun z _ => mul_mem ?_ (hθ2 z)
      rw [← D.coe_wq]; exact hrat _
    have hm := D.moments_at h hN hirr 2
    obtain ⟨n, hn⟩ := D.t_two_int
    set c : ℂ := D.ν 2 X - (D.k : ℂ) * D.t 2 / 2 with hc
    have hcrat : ∃ q : ℚ, c = q := by
      rcases hν2 with h1 | h1
      · exact ⟨1 - D.k * n / 2, by rw [hc, h1, hn]; push_cast; ring⟩
      · exact ⟨-1 - D.k * n / 2, by rw [hc, h1, hn]; push_cast; ring⟩
    have hc0 : c ≠ 0 := by
      intro h0
      have h2 : (2 : ℂ) * D.ν 2 X = (D.k : ℂ) * n := by
        rw [← hn]; linear_combination 2 * h0
      rcases hν2 with h1 | h1 <;> rw [h1] at h2
      · have : ((2 : ℤ) : ℂ) = ((D.k * n : ℤ) : ℂ) := by push_cast; linear_combination h2
        have h3 : (2 : ℤ) = D.k * n := Int.cast_injective this
        rcases lt_trichotomy n 0 with hn0 | hn0 | hn0
        · nlinarith
        · subst hn0; omega
        · nlinarith
      · have : ((-2 : ℤ) : ℂ) = ((D.k * n : ℤ) : ℂ) := by push_cast; linear_combination h2
        have h3 : (-2 : ℤ) = D.k * n := Int.cast_injective this
        rcases lt_trichotomy n 0 with hn0 | hn0 | hn0
        · nlinarith
        · subst hn0; omega
        · nlinarith
    have hδ : 2 * E.dimS X - (R.rankOneKappa X : ℂ) =
        ((∑ z ∈ (Finset.univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ 2) +
          (D.k : ℂ) ^ 2 / 2) / c := by
      rw [eq_div_iff hc0, hm]; ring
    rw [hδ]
    obtain ⟨q, hq⟩ := hcrat
    refine div_mem (add_mem hS ?_) (by rw [hq]; exact hrat q)
    have : (D.k : ℂ) ^ 2 / 2 = ((D.k ^ 2 / 2 : ℚ) : ℂ) := by push_cast; ring
    rw [this]; exact hrat _

end CentreDataEven

end AutoTQFT
