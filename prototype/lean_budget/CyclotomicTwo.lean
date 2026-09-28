import Mathlib

namespace AutoTQFT

open scoped BigOperators

/-- An odd prime Gauss sum, together with its square and the action of doubling roots. -/
lemma prime_gauss_sum_two {E : Type*} [Field E] [Algebra ℚ E]
    {p : ℕ} [Fact p.Prime] (hp₂ : p ≠ 2)
    {η : E} (hη : IsPrimitiveRoot η p)
    {σ : E ≃ₐ[ℚ] E} (hσ : σ η = η ^ 2) :
    ∃ g : E, g ^ 2 = (ZMod.χ₄ p : E) * (p : E) ∧
      σ g = (ZMod.χ₈ p : E) * g := by
  classical
  have : CharZero E := algebraRat.charZero E
  -- Use the additive group underlying the ring when elaborating negative elements.
  let : AddCommGroup (ZMod p) := (ZMod.commRing p).toRing.toAddCommGroup
  have hpchar : ringChar (ZMod p) ≠ 2 := by
    simpa only [ZMod.ringChar_zmod_n] using hp₂
  let χ : MulChar (ZMod p) E :=
    (quadraticChar (ZMod p)).ringHomComp (Int.castRingHom E)
  let ψ : AddChar (ZMod p) E := AddChar.zmodChar p hη.pow_eq_one
  have hχ : χ ≠ 1 :=
    (MulChar.ringHomComp_ne_one_iff Int.cast_injective).2 (quadraticChar_ne_one hpchar)
  have hχquad : χ.IsQuadratic := (quadraticChar_isQuadratic (ZMod p)).comp _
  have hψ : ψ.IsPrimitive := AddChar.zmodChar_primitive_of_primitive_root p hη
  have hχneg : χ (-1) = (ZMod.χ₄ p : E) := by
    change ((quadraticChar (ZMod p) (-1) : ℤ) : E) = _
    rw [quadraticChar_neg_one hpchar, ZMod.card]
  have hχtwo : χ 2 = (ZMod.χ₈ p : E) := by
    simp only [χ, MulChar.ringHomComp_apply, Int.coe_castRingHom,
      quadraticChar_two hpchar, ZMod.card]
  have hmapψ (a : ZMod p) : σ (ψ a) = (ψ.mulShift 2) a := by
    calc
      σ (ψ a) = (ψ a) ^ 2 := by
        simp only [ψ, AddChar.zmodChar_apply, map_pow, hσ, ← pow_mul]
        rw [Nat.mul_comm]
      _ = ψ (2 * a) := by rw [two_mul, AddChar.map_add_eq_mul, pow_two]
      _ = (ψ.mulShift 2) a := rfl
  have hmapg : σ (gaussSum χ ψ) = gaussSum χ (ψ.mulShift 2) := by
    simp only [gaussSum, map_sum, map_mul, χ, MulChar.ringHomComp_apply,
      Int.coe_castRingHom, map_intCast, hmapψ]
  refine ⟨gaussSum χ ψ, ?_, ?_⟩
  · rw [gaussSum_sq hχ hχquad hψ, hχneg, ZMod.card]
  · let u : (ZMod p)ˣ := Units.mk0 2 (Ring.two_ne_zero hpchar)
    have hshift := gaussSum_mulShift_eq χ ψ u
    rw [hχquad.inv] at hshift
    change gaussSum χ (ψ.mulShift 2) = χ 2 * gaussSum χ ψ at hshift
    rw [hmapg, hshift, hχtwo]

/-- Doubling an odd-order primitive root negates any square root of a squarefree
natural number congruent to `5` modulo `8` that divides the root's order. -/
theorem cyclotomic_two_neg {E : Type*} [Field E] [Algebra ℚ E] {M : ℕ}
    (hM : Odd M) {ζ : E} (hζ : IsPrimitiveRoot ζ M)
    {σ : E ≃ₐ[ℚ] E} (hσ : σ ζ = ζ ^ 2)
    {s : ℕ} (hs : Squarefree s) (h8 : s % 8 = 5) (hdiv : s ∣ M)
    {r : E} (hr : r ^ 2 = (s : E)) :
    σ r = -r := by
  classical
  have hprime : ∀ p ∈ s.primeFactors, ∃ g : E,
      g ^ 2 = (ZMod.χ₄ p : E) * (p : E) ∧ σ g = (ZMod.χ₈ p : E) * g := by
    intro p hp
    have : Fact p.Prime := ⟨Nat.prime_of_mem_primeFactors hp⟩
    have hpM : p ∣ M := (Nat.dvd_of_mem_primeFactors hp).trans hdiv
    have hη : IsPrimitiveRoot (ζ ^ (M / p)) p :=
      hζ.pow hM.pos (Nat.div_mul_cancel hpM).symm
    apply prime_gauss_sum_two (hM.ne_two_of_dvd_nat hpM) hη
    rw [map_pow, hσ, ← pow_mul, ← pow_mul, Nat.mul_comm 2]
  choose! g hgsq hgσ using hprime
  have hprod : ∏ p ∈ s.primeFactors, p = s := Nat.prod_primeFactors_of_squarefree hs
  have hχ₄ : ZMod.χ₄ s = 1 := ZMod.χ₄_nat_one_mod_four (by omega)
  have hχ₈ : ZMod.χ₈ s = -1 := by
    rw [ZMod.χ₈_nat_eq_if_mod_eight]
    have hodd : s % 2 = 1 := by omega
    simp only [hodd, h8]
    norm_num
  have hgsquare : (∏ p ∈ s.primeFactors, g p) ^ 2 = (s : E) := by
    calc
      (∏ p ∈ s.primeFactors, g p) ^ 2 = ∏ p ∈ s.primeFactors, (g p) ^ 2 :=
        (Finset.prod_pow _ _ _).symm
      _ = ∏ p ∈ s.primeFactors, ((ZMod.χ₄ p : E) * (p : E)) :=
        Finset.prod_congr rfl hgsq
      _ = (∏ p ∈ s.primeFactors, (ZMod.χ₄ p : E)) *
          (∏ p ∈ s.primeFactors, (p : E)) := Finset.prod_mul_distrib
      _ = (ZMod.χ₄ s : E) * (s : E) := by
        rw [← Int.cast_prod, ← map_prod, ← Nat.cast_prod, hprod,
          ← Nat.cast_prod, hprod]
      _ = (s : E) := by rw [hχ₄, Int.cast_one, one_mul]
  have hgmap : σ (∏ p ∈ s.primeFactors, g p) = -(∏ p ∈ s.primeFactors, g p) := by
    calc
      σ (∏ p ∈ s.primeFactors, g p) = ∏ p ∈ s.primeFactors, σ (g p) := map_prod _ _ _
      _ = ∏ p ∈ s.primeFactors, ((ZMod.χ₈ p : E) * g p) :=
        Finset.prod_congr rfl hgσ
      _ = (∏ p ∈ s.primeFactors, (ZMod.χ₈ p : E)) *
          (∏ p ∈ s.primeFactors, g p) := Finset.prod_mul_distrib
      _ = (ZMod.χ₈ s : E) * (∏ p ∈ s.primeFactors, g p) := by
        rw [← Int.cast_prod, ← map_prod, ← Nat.cast_prod, hprod]
      _ = -(∏ p ∈ s.primeFactors, g p) := by
        rw [hχ₈, Int.cast_neg, Int.cast_one, neg_one_mul]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp (hr.trans hgsquare.symm) with h | h
  · rw [h, hgmap]
  · rw [h, map_neg, hgmap]

end AutoTQFT

#print axioms AutoTQFT.cyclotomic_two_neg
