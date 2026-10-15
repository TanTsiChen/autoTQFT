import Mathlib

/-!
# Square roots of integers in cyclotomic fields

For a primitive `M`-th root of unity `ζ` and `s ∣ M`, the field `ℚ(ζ)` contains a square root
of `χ₄(s) · s` (quadratic Gauss sums). Consequently a squarefree `s` has a square root in
`ℚ(ζ)` when `s ≡ 1 (mod 4)` or `4 s ∣ M`.
-/

namespace SqrtCyc

open Finset

/-- The quadratic Gauss sum of an odd prime `q` lies in any field containing a primitive
`q`-th root of unity and squares to `χ₄(q) q`. -/
theorem exists_sqrt_prime (q : ℕ) [hq : Fact q.Prime] (hq2 : q ≠ 2) {η : ℂ}
    (hη : IsPrimitiveRoot η q) (K : IntermediateField ℚ ℂ) (hηK : η ∈ K) :
    ∃ r ∈ K, r ^ 2 = (ZMod.χ₄ q : ℂ) * q := by
  classical
  let : AddCommGroup (ZMod q) := (ZMod.commRing q).toRing.toAddCommGroup
  have hpchar : ringChar (ZMod q) ≠ 2 := by
    simpa only [ZMod.ringChar_zmod_n] using hq2
  let χ : MulChar (ZMod q) ℂ := (quadraticChar (ZMod q)).ringHomComp (Int.castRingHom ℂ)
  have : NeZero q := ⟨hq.out.ne_zero⟩
  let ψ : AddChar (ZMod q) ℂ := AddChar.zmodChar q hη.pow_eq_one
  have hχ : χ ≠ 1 :=
    (MulChar.ringHomComp_ne_one_iff Int.cast_injective).2 (quadraticChar_ne_one hpchar)
  have hχquad : χ.IsQuadratic := (quadraticChar_isQuadratic (ZMod q)).comp _
  have hψ : ψ.IsPrimitive := AddChar.zmodChar_primitive_of_primitive_root q hη
  have hχneg : χ (-1) = (ZMod.χ₄ q : ℂ) := by
    change ((quadraticChar (ZMod q) (-1) : ℤ) : ℂ) = _
    rw [quadraticChar_neg_one hpchar, ZMod.card]
  refine ⟨gaussSum χ ψ, ?_, ?_⟩
  · rw [gaussSum]
    refine K.sum_mem fun a _ => K.mul_mem ?_ ?_
    · change ((quadraticChar (ZMod q) a : ℤ) : ℂ) ∈ K
      exact intCast_mem K _
    · simp only [ψ, AddChar.zmodChar_apply]
      exact pow_mem hηK _
  · rw [gaussSum_sq hχ hχquad hψ, hχneg, ZMod.card]

/-- For `s ∣ M`, `ℚ(ζ_M)` contains a square root of `χ₄(s) s`. -/
theorem exists_sqrt_chi4 {M : ℕ} (hM : M ≠ 0) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ M)
    (s : ℕ) (hsM : s ∣ M) :
    ∃ r ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ), r ^ 2 = (ZMod.χ₄ s : ℂ) * s := by
  set K := IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  have hζK : ζ ∈ K := IntermediateField.mem_adjoin_simple_self ℚ ζ
  induction s using Nat.recOnMul with
  | zero => exact ⟨0, K.zero_mem, by simp⟩
  | one => exact ⟨1, K.one_mem, by simp⟩
  | prime q hq =>
    by_cases hq2 : q = 2
    · subst hq2
      refine ⟨0, K.zero_mem, ?_⟩
      have : ZMod.χ₄ (2 : ℕ) = 0 := by rw [ZMod.χ₄_nat_eq_if_mod_four]; rfl
      rw [this]; simp
    · have : Fact q.Prime := ⟨hq⟩
      have hd : M / q ≠ 0 := by
        intro h0
        rcases Nat.div_eq_zero_iff.mp h0 with h | h
        · exact hq.ne_zero h
        · exact absurd (Nat.le_of_dvd (Nat.pos_of_ne_zero hM) hsM) (not_le.mpr h)
      have hη := hζ.pow_of_dvd hd (Nat.div_dvd_of_dvd hsM)
      rw [Nat.div_div_self hsM hM] at hη
      exact exists_sqrt_prime q hq2 hη K (pow_mem hζK _)
  | mul a b iha ihb =>
    obtain ⟨ra, hra, hra2⟩ := iha (dvd_trans (dvd_mul_right a b) hsM)
    obtain ⟨rb, hrb, hrb2⟩ := ihb (dvd_trans (dvd_mul_left b a) hsM)
    refine ⟨ra * rb, K.mul_mem hra hrb, ?_⟩
    rw [mul_pow, hra2, hrb2]
    push_cast
    rw [map_mul]
    push_cast
    ring

/-- A square root of a squarefree `s` in `ℚ(ζ_M)`, when `s ∣ M` and either `s ≡ 1 (mod 4)` or
`4 s ∣ M`. -/
theorem exists_sqrt {M : ℕ} (hM : M ≠ 0) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ M)
    (s : ℕ) (hs : Squarefree s) (hsM : s ∣ M) (h4 : s % 4 = 1 ∨ 4 * s ∣ M) :
    ∃ r ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ), r ^ 2 = s := by
  set K := IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  have hζK : ζ ∈ K := IntermediateField.mem_adjoin_simple_self ℚ ζ
  rcases h4 with h1 | h4
  · obtain ⟨r, hr, hr2⟩ := exists_sqrt_chi4 hM hζ s hsM
    rw [ZMod.χ₄_nat_one_mod_four h1] at hr2
    exact ⟨r, hr, by simpa using hr2⟩
  · -- a primitive fourth root of unity
    have h4M : 4 ∣ M := dvd_trans (dvd_mul_right 4 s) h4
    have hd4 : M / 4 ≠ 0 := by
      intro h0
      rcases Nat.div_eq_zero_iff.mp h0 with h | h
      · norm_num at h
      · exact absurd (Nat.le_of_dvd (Nat.pos_of_ne_zero hM) h4M) (not_le.mpr h)
    have hi := hζ.pow_of_dvd hd4 (Nat.div_dvd_of_dvd h4M)
    rw [Nat.div_div_self h4M hM] at hi
    set i := ζ ^ (M / 4)
    have hiK : i ∈ K := pow_mem hζK _
    have hi2 : i ^ 2 = -1 := by
      have h1 : (i ^ 2) ^ 2 = 1 := by rw [← pow_mul]; exact hi.pow_eq_one
      have h2 : i ^ 2 ≠ 1 := hi.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num)
      have h3 : (i ^ 2 - 1) * (i ^ 2 + 1) = 0 := by linear_combination h1
      rcases mul_eq_zero.mp h3 with h | h
      · exact absurd (sub_eq_zero.mp h) h2
      · exact eq_neg_of_add_eq_zero_left h
    -- square roots of odd divisors
    have hodd : ∀ t : ℕ, t ∣ M → t % 2 = 1 → ∃ r ∈ K, r ^ 2 = t := by
      intro t htM ht
      obtain ⟨r, hr, hr2⟩ := exists_sqrt_chi4 hM hζ t htM
      rw [ZMod.χ₄_nat_eq_if_mod_four] at hr2
      simp only [ht, one_ne_zero, ite_false] at hr2
      split_ifs at hr2 with h
      · exact ⟨r, hr, by simpa using hr2⟩
      · refine ⟨r * i, K.mul_mem hr hiK, ?_⟩
        rw [mul_pow, hr2, hi2]
        push_cast; ring
    rcases Nat.even_or_odd s with ⟨t, ht⟩ | hso
    · -- `s = 2 t` with `t` odd and `8 ∣ M`
      have hs2 : s = 2 * t := by omega
      have ht2 : t % 2 = 1 := by
        rcases Nat.even_or_odd t with ⟨u, hu⟩ | hu
        · exfalso
          have : (2 * 2) ∣ s := ⟨u, by omega⟩
          have h22 := hs 2 (by simpa using this)
          norm_num at h22
        · exact Nat.odd_iff.mp hu
      have h8M : 8 ∣ M := dvd_trans ⟨t, by omega⟩ h4
      have hd8 : M / 8 ≠ 0 := by
        intro h0
        rcases Nat.div_eq_zero_iff.mp h0 with h | h
        · norm_num at h
        · exact absurd (Nat.le_of_dvd (Nat.pos_of_ne_zero hM) h8M) (not_le.mpr h)
      have he := hζ.pow_of_dvd hd8 (Nat.div_dvd_of_dvd h8M)
      rw [Nat.div_div_self h8M hM] at he
      set e := ζ ^ (M / 8)
      have heK : e ∈ K := pow_mem hζK _
      have he4 : e ^ 4 = -1 := by
        have h1 : (e ^ 4) ^ 2 = 1 := by rw [← pow_mul]; exact he.pow_eq_one
        have h2 : e ^ 4 ≠ 1 := he.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num)
        have h3 : (e ^ 4 - 1) * (e ^ 4 + 1) = 0 := by linear_combination h1
        rcases mul_eq_zero.mp h3 with h | h
        · exact absurd (sub_eq_zero.mp h) h2
        · exact eq_neg_of_add_eq_zero_left h
      have hsq2 : (e + e ^ 7) ^ 2 = 2 := by
        have h8 : e ^ 8 = 1 := he.pow_eq_one
        have h14 : e ^ 14 = - e ^ 2 := by
          calc e ^ 14 = e ^ 8 * e ^ 4 * e ^ 2 := by ring
            _ = _ := by rw [h8, he4]; ring
        calc (e + e ^ 7) ^ 2 = e ^ 2 + 2 * e ^ 8 + e ^ 14 := by ring
          _ = 2 := by rw [h8, h14]; ring
      have htM : t ∣ M := dvd_trans ⟨2, by omega⟩ hsM
      obtain ⟨r, hr, hr2⟩ := hodd t htM ht2
      refine ⟨(e + e ^ 7) * r, K.mul_mem (K.add_mem heK (pow_mem heK _)) hr, ?_⟩
      rw [mul_pow, hsq2, hr2, hs2]
      push_cast; ring
    · exact hodd s hsM (Nat.odd_iff.mp hso)

end SqrtCyc
