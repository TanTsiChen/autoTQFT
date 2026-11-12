import BraidedRankOne

/-!
# A Galois bound for the exceptional twist

Only algebraic numbers and finite-order scalars are transported by Galois.
No unproved Galois transport of a category or its spherical structure is used.
-/

noncomputable section
namespace AutoTQFT
open Finset

private theorem norm_bound_of_twist_equations (N κ : ℕ) (d t : ℂ)
    (hd : d ^ 2 = N + κ * d) (ht : ‖t‖ = 1) (ht1 : t ≠ 1)
    (hb : (N : ℂ) + κ * d * t = 0 ∨
      (N : ℂ) + κ * d * t = t ^ 2 * d * d ∨
      (N : ℂ) + κ * d * t = t ^ 2 * ((κ : ℂ) - d) * d) :
    ‖(κ : ℂ) * d‖ ≤ 2 * (N : ℝ) := by
  have ht2 : ‖t ^ 2‖ = 1 := by rw [norm_pow, ht, one_pow]
  rcases hb with hb | hb | hb
  · have he : (κ : ℂ) * d * t = -(N : ℂ) := by linear_combination hb
    have hn := congrArg norm he
    rw [norm_mul, ht, mul_one, norm_neg, Complex.norm_natCast] at hn
    rw [hn]
    nlinarith [Nat.cast_nonneg (α := ℝ) N]
  · have he : (t - 1) * (d ^ 2 * t + N) = 0 := by
      linear_combination -hb - t * hd
    have he' : d ^ 2 * t = -(N : ℂ) := by
      have := (mul_eq_zero.mp he).resolve_left (sub_ne_zero.mpr ht1)
      linear_combination this
    have hn := congrArg norm he'
    rw [norm_mul, ht, mul_one, norm_neg, Complex.norm_natCast] at hn
    have hk : (κ : ℂ) * d = d ^ 2 - N := by linear_combination -hd
    calc
      ‖(κ : ℂ) * d‖ = ‖d ^ 2 - N‖ := congrArg norm hk
      _ ≤ ‖d ^ 2‖ + ‖(N : ℂ)‖ := norm_sub_le _ _
      _ = 2 * (N : ℝ) := by rw [hn, Complex.norm_natCast]; ring
  · have he : (κ : ℂ) * d * t = -(N : ℂ) * (1 + t ^ 2) := by
      linear_combination hb - t ^ 2 * hd
    have hn := congrArg norm he
    rw [norm_mul ((κ : ℂ) * d) t, ht, mul_one,
      norm_mul (-(N : ℂ)) (1 + t ^ 2), norm_neg, Complex.norm_natCast] at hn
    calc
      ‖(κ : ℂ) * d‖ = (N : ℝ) * ‖1 + t ^ 2‖ := hn
      _ ≤ (N : ℝ) * (‖(1 : ℂ)‖ + ‖t ^ 2‖) :=
        mul_le_mul_of_nonneg_left (norm_add_le _ _) (Nat.cast_nonneg N)
      _ = 2 * (N : ℝ) := by rw [norm_one, ht2]; ring

/-- In the large-κ range, the balancing equations and finite order force
the exceptional twist to be one. Both quadratic embeddings are checked. -/
theorem quadratic_twist_one (N κ : ℕ) (d t : ℂ)
    (hd : d ^ 2 = N + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    {m : ℕ} (hm : m ≠ 0) (ht : t ^ m = 1)
    (hlarge : 4 * N < κ ^ 2)
    (hb : (N : ℂ) + κ * d * t = 0 ∨
      (N : ℂ) + κ * d * t = t ^ 2 * d * d ∨
      (N : ℂ) + κ * d * t = t ^ 2 * ((κ : ℂ) - d) * d) : t = 1 := by
  by_contra ht1
  have hnorm := norm_eq_one_of_finite_order hm ht
  have hbound := norm_bound_of_twist_equations N κ d t hd hnorm ht1 hb
  obtain ⟨hmem, τ, hτ⟩ := exists_galois_swap d N κ hd hirr
  have htmem : t ∈ QBar := by
    apply mem_QBar_of_isIntegral
    refine ⟨Polynomial.X ^ m - Polynomial.C (1 : ℤ),
      Polynomial.monic_X_pow_sub_C 1 hm, ?_⟩
    simp [Polynomial.eval₂_sub, Polynomial.eval₂_pow, ht]
  let da : QBar := ⟨d, hmem⟩
  let ta : QBar := ⟨t, htmem⟩
  let d' : ℂ := (τ da : QBar)
  let t' : ℂ := (τ ta : QBar)
  have hda : da ^ 2 = (N : QBar) + κ * da := Subtype.ext (by simpa [da] using hd)
  have hta : ta ^ m = 1 := Subtype.ext (by simpa [ta] using ht)
  have hba : (N : QBar) + κ * da * ta = 0 ∨
      (N : QBar) + κ * da * ta = ta ^ 2 * da * da ∨
      (N : QBar) + κ * da * ta = ta ^ 2 * ((κ : QBar) - da) * da := by
    rcases hb with hb | hb | hb
    · exact Or.inl (Subtype.ext (by simpa [da, ta] using hb))
    · exact Or.inr (Or.inl (Subtype.ext (by simpa [da, ta] using hb)))
    · exact Or.inr (Or.inr (Subtype.ext (by simpa [da, ta] using hb)))
  have hd' : d' ^ 2 = (N : ℂ) + κ * d' := by
    have hh := congrArg (fun x : QBar => (τ x : ℂ)) hda
    simpa [d'] using hh
  have ht' : t' ^ m = 1 := by
    have hh := congrArg (fun x : QBar => (τ x : ℂ)) hta
    simpa [t'] using hh
  have ht1' : t' ≠ 1 := by
    intro he
    have heA : τ ta = 1 := Subtype.ext he
    have heB : ta = 1 := τ.injective (by simpa using heA)
    exact ht1 (congrArg Subtype.val heB)
  have hb' : (N : ℂ) + κ * d' * t' = 0 ∨
      (N : ℂ) + κ * d' * t' = t' ^ 2 * d' * d' ∨
      (N : ℂ) + κ * d' * t' = t' ^ 2 * ((κ : ℂ) - d') * d' := by
    rcases hba with hh | hh | hh
    · exact Or.inl (by simpa [d', t'] using congrArg (fun x : QBar => (τ x : ℂ)) hh)
    · exact Or.inr (Or.inl (by
        simpa [d', t'] using congrArg (fun x : QBar => (τ x : ℂ)) hh))
    · exact Or.inr (Or.inr (by
        simpa [d', t'] using congrArg (fun x : QBar => (τ x : ℂ)) hh))
  have hbound' := norm_bound_of_twist_equations N κ d' t' hd'
    (norm_eq_one_of_finite_order hm ht') ht1' hb'
  have hdsum : d + d' = (κ : ℂ) := by
    have hh := congrArg Subtype.val hτ
    change d' = (κ : ℂ) - d at hh
    rw [hh]
    ring
  have hsum : (κ : ℂ) * d + κ * d' = (κ : ℂ) ^ 2 := by
    rw [← mul_add, hdsum, sq]
  have hboundall : (κ : ℝ) ^ 2 ≤ 4 * (N : ℝ) := by
    calc
      (κ : ℝ) ^ 2 = ‖(κ : ℂ) ^ 2‖ := by rw [norm_pow, Complex.norm_natCast]
      _ = ‖(κ : ℂ) * d + κ * d'‖ := congrArg norm hsum.symm
      _ ≤ ‖(κ : ℂ) * d‖ + ‖(κ : ℂ) * d'‖ := norm_add_le _ _
      _ ≤ 4 * (N : ℝ) := by linarith
  have hl : (4 : ℝ) * N < (κ : ℝ) ^ 2 := by exact_mod_cast hlarge
  linarith

end AutoTQFT
