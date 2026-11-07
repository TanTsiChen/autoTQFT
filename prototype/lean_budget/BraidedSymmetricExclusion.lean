import BraidedTwistTrivial

/-!
# The symmetric-projector obstruction

For irrational rank-one dimension, the projector `(id + c_XX)/2` has trace
`(d²+d)/2`. Its actual Hom-space ranks force `N` even and `κ` odd, incompatible
with `N ∣ κ`. This uses neither Deligne classification nor de-equivariantization.
-/

noncomputable section
set_option backward.defeqAttrib.useBackward true
set_option backward.isDefEq.respectTransparency false
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory Finset Module
namespace SphericalRealization
variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) [BraidedCategory E.C] {X : ι}

omit [BraidedCategory E.C] in
/-- An actual idempotent endomorphism has a dimension-weighted trace with
natural coefficients: the ranks of its images on the simple Hom spaces. -/
theorem idempotent_trace_multiplicities {V : E.C} (p : V ⟶ V)
    (hp : p ≫ p = p) :
    ∃ n : ι → ℕ, E.sc (trR p) = ∑ i, E.dimS i * n i := by
  let q (i : ι) := Linear.rightComp ℂ (E.S i) p
  have hq (i : ι) : IsIdempotentElem (q i) := by
    ext f
    change (f ≫ p) ≫ p = f ≫ p
    rw [Category.assoc, hp]
  refine ⟨fun i => finrank ℂ (LinearMap.range (q i)), ?_⟩
  rw [E.sc_trR_eq_sum]
  apply Finset.sum_congr rfl
  intro i _
  change E.dimS i * LinearMap.trace ℂ _ (q i) = _
  rw [(LinearMap.IsIdempotentElem.isProj_range (q i) (hq i)).trace]

/-- The trace of one self-crossing is the trace of its partial trace, the twist. -/
theorem braided_self_trace (i : ι)
    (hi : twistMor (Center.ofBraidedObj (E.S i)) = 𝟙 (E.S i)) :
    E.sc (trR (β_ (E.S i) (E.S i)).hom) = E.dimS i := by
  have ht := hi
  rw [twistMor_eq_ptrR] at ht
  change ptrR (E.S i) (β_ (E.S i) (E.S i)).hom = 𝟙 (E.S i) at ht
  rw [trR_ptrR, ht]
  rfl

/-- Trivial twists in an irrational rank-one extension contradict divisibility.
The parity obstruction is extracted from an actual categorical projector. -/
theorem no_rankOne_trivial_twist (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k)
    (hs : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = 𝟙 (E.S i)) : False := by
  classical
  let V := E.S X ⊗ E.S X
  let b : V ⟶ V := (β_ (E.S X) (E.S X)).hom
  let p : V ⟶ V := (1 / 2 : ℂ) • (𝟙 V + b)
  have hb : b ≫ b = 𝟙 V := E.braided_self_involution hs X
  have hp : p ≫ p = p := by
    dsimp only [p]
    rw [Linear.smul_comp, Linear.comp_smul, Preadditive.add_comp,
      Preadditive.comp_add, Preadditive.comp_add]
    simp only [Category.id_comp, Category.comp_id, hb]
    module
  obtain ⟨n, hn⟩ := E.idempotent_trace_multiplicities p hp
  have ht : E.sc (trR p) = (1 / 2 : ℂ) * (E.dimS X ^ 2 + E.dimS X) := by
    dsimp only [p]
    rw [trR_smul, E.sc_smul, trR_add, E.sc_add]
    have hd : E.sc (trR (𝟙 V)) = E.dimS X ^ 2 := by
      change E.sc (dim (E.S X ⊗ E.S X)) = _
      rw [dim_tensor, E.sc_comp]
      change E.dimS X * E.dimS X = E.dimS X ^ 2
      ring
    have ht' : E.sc (trR b) = E.dimS X := E.braided_self_trace X (hs X)
    rw [hd, ht']
  rw [ht, E.dimS_mult_sum_rankOne h n] at hn
  let a : ℕ := ∑ c : {c : ι // c ≠ X}, R.N X X c.1 * n c.1
  have ha : (∑ c : {c : ι // c ≠ X}, (R.N X X c.1 : ℂ) * n c.1) = (a : ℂ) := by
    simp only [a, Nat.cast_sum, Nat.cast_mul]
  rw [ha, E.dimS_X_quadratic h] at hn
  have hlin : (((R.rankOneN X : ℤ) - 2 * a : ℤ) : ℂ) +
      (((R.rankOneKappa X : ℤ) + 1 - 2 * n X : ℤ) : ℂ) * E.dimS X = 0 := by
    push_cast
    linear_combination 2 * hn
  obtain ⟨h0, h1⟩ := int_coeffs_eq_zero hirr hlin
  have hN : R.rankOneN X = 2 * a := by omega
  have hκ : R.rankOneKappa X + 1 = 2 * n X := by omega
  rw [hk, hN] at hκ
  rw [Nat.mul_assoc] at hκ
  omega

end SphericalRealization
end AutoTQFT
