import BraidedTwistBound

noncomputable section
set_option backward.defeqAttrib.useBackward true
set_option backward.isDefEq.respectTransparency false
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory Finset
namespace SphericalRealization
variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) [BraidedCategory E.C] (F : FPDim R) {X : ι}

include F in
/-- The violating range forces every twist of the actual braided lifts to be
the identity, in either spherical embedding. -/
theorem braided_rankOne_twists_trivial (h : R.IsRankOneExtension X)
    (hirr : Irrational (F.d X)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hk3 : 3 ≤ k) :
    ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = 𝟙 (E.S i) := by
  classical
  have hN := h.one_le_rankOneN
  have hκ : 0 < R.rankOneKappa X := by rw [hk]; positivity
  have hlarge : 4 * R.rankOneN X < R.rankOneKappa X ^ 2 := by
    have hh : 3 * R.rankOneN X ≤ R.rankOneKappa X := by rw [hk]; nlinarith
    nlinarith
  obtain ⟨θ, m, hm, hθ, hroot⟩ := E.braided_twist_roots
  have hK (c : ι) (hc : c ≠ X) : θ c = 1 :=
    E.braided_integral_twist_one F h hκ θ hm hθ hroot c hc
  have he : (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * θ c * E.dimS c) =
      (R.rankOneN X : ℂ) := by
    simp only [FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
    apply Finset.sum_congr rfl
    intro c hc
    rw [hK c (ne_of_mem_erase hc), E.dimS_eq_coeff h c (ne_of_mem_erase hc)]
    ring
  have hb := E.braided_balancing θ hθ X X
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ X), he] at hb
  have hbal : (R.rankOneN X : ℂ) + R.rankOneKappa X * E.dimS X * θ X =
      (θ X) ^ 2 * E.om (Center.ofBraidedObj (E.S X))
        (Center.ofBraidedObj (E.S X)) * E.dimS X := by
    change (R.rankOneKappa X : ℂ) * θ X * E.dimS X + R.rankOneN X = _ at hb
    linear_combination hb
  have hX : θ X = 1 := by
    apply quadratic_twist_one (R.rankOneN X) (R.rankOneKappa X) (E.dimS X) (θ X)
      (E.dimS_X_quadratic h) (E.dimS_not_rational F h hirr) hm (hroot X) hlarge
    rcases E.braided_monodromy_rankOne X X h with hz | hz | hz
    · left
      simpa only [hz, mul_zero, zero_mul] using hbal
    · exact Or.inr (Or.inl (by simpa only [hz] using hbal))
    · exact Or.inr (Or.inr (by simpa only [hz] using hbal))
  intro i
  rw [hθ]
  have hi : θ i = 1 := by
    by_cases hi : i = X
    · simpa [hi] using hX
    · exact hK i hi
  rw [hi, one_smul]

/-- Naturality and semisimplicity extend a twist identity on simples to all
objects; no central-simple completeness assumption is made. -/
theorem braided_twist_trivial_on_objects
    (hs : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = 𝟙 (E.S i)) (V : E.C) :
    twistMor (Center.ofBraidedObj V) = 𝟙 V := by
  classical
  have hn (p : Σ i, Fin (E.dM V i)) :
      E.dI V p ≫ twistMor (Center.ofBraidedObj V) = E.dI V p := by
    have hh := twistMor_natural ((Center.ofBraided E.C).map (E.dI V p))
    change E.dI V p ≫ twistMor (Center.ofBraidedObj V) =
      twistMor (Center.ofBraidedObj (E.S p.1)) ≫ E.dI V p at hh
    rw [hs p.1] at hh
    exact hh.trans (Category.id_comp (E.dI V p))
  calc
    twistMor (Center.ofBraidedObj V) =
        (∑ p, E.dP V p ≫ E.dI V p) ≫ twistMor (Center.ofBraidedObj V) := by
      rw [E.sum_dP_dI, Category.id_comp]
    _ = ∑ p, E.dP V p ≫ E.dI V p := by
      rw [Preadditive.sum_comp]
      apply Finset.sum_congr rfl
      intro p _
      rw [Category.assoc, hn]
    _ = 𝟙 V := E.sum_dP_dI V

/-- The self-braiding is an actual involution once all twists are trivial. -/
theorem braided_self_involution
    (hs : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = 𝟙 (E.S i)) (i : ι) :
    (β_ (E.S i) (E.S i)).hom ≫ (β_ (E.S i) (E.S i)).hom = 𝟙 _ := by
  let T := Center.ofBraided E.C
  let A := T.obj (E.S i)
  have hn := twistMor_natural (Functor.Monoidal.μIso T (E.S i) (E.S i)).hom
  change 𝟙 _ ≫ twistMor (T.obj (E.S i ⊗ E.S i)) =
    twistMor (A ⊗ A) ≫ 𝟙 _ at hn
  simp only [Category.id_comp, Category.comp_id] at hn
  have hA : twistMor A = (1 : ℂ) • 𝟙 A.1 := by
    change twistMor (Center.ofBraidedObj (E.S i)) = (1 : ℂ) • 𝟙 (E.S i)
    simpa only [one_smul] using hs i
  have ht := congrArg Center.Hom.f (E.twistCentre_tensor_scalar A A 1 1 hA hA)
  rw [twistCentre_f, centre_smul_f, mono_f] at ht
  change twistMor (A ⊗ A) = ((1 : ℂ) * 1) • monoF A A at ht
  simp only [one_mul, one_smul] at ht
  have hall := E.braided_twist_trivial_on_objects hs (E.S i ⊗ E.S i)
  change twistMor (T.obj (E.S i ⊗ E.S i)) = 𝟙 _ at hall
  rw [hn, ht] at hall
  exact hall

end SphericalRealization
end AutoTQFT
