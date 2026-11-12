import BraidedCentre
import TraceDecomp

/-!
# Monodromy characters on the original braided category

These identities use the actual braiding and its embedding into the centre.
They do not assume nondegeneracy, unitarity, or near-integral classification.
-/

noncomputable section
set_option backward.defeqAttrib.useBackward true
set_option backward.isDefEq.respectTransparency false
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

namespace SphericalRealization
variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R)

/-- Monodromy traces respect isomorphism in their second argument. -/
theorem om_iso_right (Z : Center E.C) (hZ : Simple Z)
    {W W' : Center E.C} (e : W ≅ W') : E.om Z W = E.om Z W' := by
  apply E.smul_id_inj Z hZ
  rw [← E.ptrR_mono_eq Z W hZ, ← E.ptrR_mono_eq Z W' hZ]
  have hn := congrArg Center.Hom.f (mono_nat_right Z e.hom)
  simp only [Center.comp_f, Center.whiskerLeft_f, mono_f] at hn
  have hi : e.hom.f ≫ e.inv.f = 𝟙 _ := by
    rw [← Center.comp_f, e.hom_inv_id, Center.id_f]
  have hi' : e.inv.f ≫ e.hom.f = 𝟙 _ := by
    rw [← Center.comp_f, e.inv_hom_id, Center.id_f]
  calc
    ptrR W.1 (monoF Z W) =
        ptrR W.1 (Z.1 ◁ e.hom.f ≫ monoF Z W' ≫ Z.1 ◁ e.inv.f) := by
      rw [← Category.assoc, hn, Category.assoc,
        ← MonoidalCategory.whiskerLeft_comp, hi]
      simp
    _ = ptrR W'.1 (monoF Z W' ≫ Z.1 ◁ e.inv.f ≫ Z.1 ◁ e.hom.f) := by
      rw [ptrR_cyclic]
      simp only [Category.assoc]
    _ = ptrR W'.1 (monoF Z W') := by
      rw [← MonoidalCategory.whiskerLeft_comp, hi']
      simp

variable [BraidedCategory E.C]

/-- The monodromy trace of a braided object decomposes using the original
category's chosen simple summands. No completeness of these lifts in the
entire Drinfeld centre is asserted or needed. -/
theorem om_braided_sum (Z : Center E.C) (hZ : Simple Z) (V : E.C) :
    E.om Z (Center.ofBraidedObj V) =
      ∑ p : Σ i, Fin (E.dM V i), E.om Z (Center.ofBraidedObj (E.S p.1)) := by
  classical
  let T := Center.ofBraided E.C
  have key : ptrR V (monoF Z (T.obj V)) =
      ∑ p : Σ i, Fin (E.dM V i),
        ptrR (E.S p.1) (monoF Z (T.obj (E.S p.1))) := by
    have hd : monoF Z (T.obj V) =
        ∑ p : Σ i, Fin (E.dM V i),
          (monoF Z (T.obj V) ≫ Z.1 ◁ E.dP V p) ≫ Z.1 ◁ E.dI V p := by
      calc
        monoF Z (T.obj V) = monoF Z (T.obj V) ≫ Z.1 ◁ 𝟙 V := by
          rw [MonoidalCategory.whiskerLeft_id Z.1 V]
          exact (Category.comp_id (monoF Z (T.obj V))).symm
        _ = _ := by
          rw [← E.sum_dP_dI V, whiskerLeft_sum, Preadditive.comp_sum]
          simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
    rw [hd, ptrR_sum]
    apply Finset.sum_congr rfl
    intro p _
    rw [← ptrR_cyclic, ← Category.assoc]
    have hn := congrArg Center.Hom.f (mono_nat_right Z (T.map (E.dI V p)))
    change Z.1 ◁ E.dI V p ≫ monoF Z (T.obj V) =
      monoF Z (T.obj (E.S p.1)) ≫ Z.1 ◁ E.dI V p at hn
    rw [hn, Category.assoc, ← MonoidalCategory.whiskerLeft_comp, E.dI_dP V p]
    rw [MonoidalCategory.whiskerLeft_id Z.1 (E.S p.1)]
    exact congrArg (ptrR (E.S p.1))
      (Category.comp_id (monoF Z (T.obj (E.S p.1))))
  apply E.smul_id_inj Z hZ
  rw [← E.ptrR_mono_eq Z _ hZ]
  change ptrR V (monoF Z (T.obj V)) = _
  rw [key]
  calc
    _ = ∑ p : Σ i, Fin (E.dM V i),
        E.om Z (T.obj (E.S p.1)) • 𝟙 Z.1 :=
      Finset.sum_congr rfl fun p _ => E.ptrR_mono_eq Z (T.obj (E.S p.1)) hZ
    _ = _ := Finset.sum_smul.symm

/-- Restricting a central monodromy row along the actual braided embedding
is multiplicative for the original fusion coefficients. -/
theorem om_braided_mul (Z : Center E.C) (hZ : Simple Z) (i j : ι) :
    E.om Z (Center.ofBraidedObj (E.S i)) * E.om Z (Center.ofBraidedObj (E.S j)) =
      ∑ l, (R.N i j l : ℂ) * E.om Z (Center.ofBraidedObj (E.S l)) := by
  classical
  let T := Center.ofBraided E.C
  have hm (l : ι) : E.dM (E.S i ⊗ E.S j) l = R.N i j l := by
    rw [E.mult i j l]
    exact (E.multiplicity_eq_finrank _ _ (E.dIso _) l).symm
  calc
    _ = E.om Z (T.obj (E.S i) ⊗ T.obj (E.S j)) :=
      (E.om_tensor Z _ _ hZ).symm
    _ = E.om Z (T.obj (E.S i ⊗ E.S j)) :=
      E.om_iso_right Z hZ (Functor.Monoidal.μIso T _ _)
    _ = ∑ p : Σ l, Fin (E.dM (E.S i ⊗ E.S j) l),
        E.om Z (Center.ofBraidedObj (E.S p.1)) := E.om_braided_sum Z hZ _
    _ = _ := by
      rw [Fintype.sum_sigma]
      apply Finset.sum_congr rfl
      intro l _
      change (∑ _ : Fin (E.dM (E.S i ⊗ E.S j) l),
        E.om Z (Center.ofBraidedObj (E.S l))) = _
      rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, hm]

/-- The central lift of a labelled simple gives a unital fusion-ring character. -/
theorem braided_monodromy_character (i : ι) :
    (∀ j k, E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S j)) *
      E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S k)) =
        ∑ l, (R.N j k l : ℂ) *
          E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S l))) ∧
    E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S R.unit)) = 1 := by
  let Z := Center.ofBraidedObj (E.S i)
  have hZ : Simple Z := E.centre_simple_of_underlying_simple Z (E.simple i)
  refine ⟨E.om_braided_mul Z hZ, ?_⟩
  obtain ⟨e⟩ := E.unit_iso
  let T := Center.ofBraided E.C
  have he : T.obj (E.S R.unit) ≅ 𝟙_ (Center E.C) :=
    (T.mapIso e).trans (Functor.Monoidal.εIso T).symm
  change E.om Z (T.obj (E.S R.unit)) = 1
  rw [E.om_iso_right Z hZ he]
  exact E.om_unit_right Z hZ (E.dimS_ne_zero i)

/-- A monodromy row on a rank-one extension takes the distinguished object
to zero or to one of the two dimension roots. This constrains the actual
braiding; it does not yet exclude either categorical branch. -/
theorem braided_monodromy_rankOne (X i : ι) (h : R.IsRankOneExtension X) :
    let z := E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S X))
    z = 0 ∨ z = E.dimS X ∨ z = (R.rankOneKappa X : ℂ) - E.dimS X := by
  classical
  let φ : ι → ℂ := fun j =>
    E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S j))
  have hmul (j l : ι) : φ j * φ l = ∑ c, (R.N j l c : ℂ) * φ c :=
    (E.braided_monodromy_character i).1 j l
  change φ X = 0 ∨ φ X = E.dimS X ∨ φ X = (R.rankOneKappa X : ℂ) - E.dimS X
  by_cases hz : φ X = 0
  · exact Or.inl hz
  right
  have hK (c : ι) (hc : c ≠ X) : φ c = (R.N X X c : ℂ) := by
    apply mul_right_cancel₀ hz
    rw [hmul]
    simp only [h.absorb_left c hc, Nat.cast_ite, Nat.cast_zero, ite_mul, zero_mul]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
  have hsq : φ X ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * φ X := by
    have he : ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * φ c = (R.rankOneN X : ℂ) := by
      simp only [FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
      apply Finset.sum_congr rfl
      intro c hc
      rw [hK c (Finset.ne_of_mem_erase hc), sq]
    rw [sq, hmul, ← Finset.add_sum_erase _ _ (Finset.mem_univ X), he]
    exact add_comm _ _
  have hd := E.dimS_X_quadratic h
  have hp : (φ X - E.dimS X) * (φ X - ((R.rankOneKappa X : ℂ) - E.dimS X)) = 0 := by
    linear_combination hsq - hd
  rcases mul_eq_zero.mp hp with h0 | h0
  · exact Or.inl (sub_eq_zero.mp h0)
  · exact Or.inr (sub_eq_zero.mp h0)

/-- The twists of the actual braided lifts have a common finite order,
derived from the already-proved centre Vafa theorem. -/
theorem braided_twist_roots :
    ∃ (θ : ι → ℂ) (m : ℕ), m ≠ 0 ∧
      (∀ i, twistMor (Center.ofBraidedObj (E.S i)) = θ i • 𝟙 (E.S i)) ∧
      ∀ i, θ i ^ m = 1 := by
  classical
  have hs (i : ι) : Simple (Center.ofBraidedObj (E.S i)) :=
    E.centre_simple_of_underlying_simple _ (E.simple i)
  choose θ hθ using fun i => E.twistMor_scalar _ (hs i)
  choose m hm0 hm using fun i => E.twist_root_of_unity' _ (hs i) (θ i) (hθ i)
  refine ⟨θ, ∏ i, m i, Finset.prod_ne_zero_iff.mpr (fun i _ => hm0 i), hθ, fun i => ?_⟩
  obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem m (Finset.mem_univ i)
  rw [ht, pow_mul, hm i, one_pow]

/-- Trace the actual twist using Hom spaces in the original category. -/
theorem braided_twist_trace (θ : ι → ℂ)
    (hθ : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = θ i • 𝟙 (E.S i))
    (V : E.C) :
    E.sc (trR (twistMor (Center.ofBraidedObj V))) =
      ∑ i, (Module.finrank ℂ (E.S i ⟶ V) : ℂ) * θ i * E.dimS i := by
  rw [E.sc_trR_eq_sum]
  apply Finset.sum_congr rfl
  intro i _
  have he : Linear.rightComp ℂ (E.S i) (twistMor (Center.ofBraidedObj V)) =
      θ i • LinearMap.id := by
    ext f
    change f ≫ twistMor (Center.ofBraidedObj V) = θ i • f
    have hn := twistMor_natural ((Center.ofBraided E.C).map f)
    change f ≫ twistMor (Center.ofBraidedObj V) =
      twistMor (Center.ofBraidedObj (E.S i)) ≫ f at hn
    rw [hθ i, Linear.smul_comp, Category.id_comp f] at hn
    exact hn
  rw [he, map_smul, LinearMap.trace_id]
  change E.dimS i * (θ i • (Module.finrank ℂ (E.S i ⟶ V) : ℂ)) = _
  simp only [smul_eq_mul]
  ring

/-- Balancing for the original simple objects, with no modularity or
positivity assumption. Both sides are derived from categorical morphisms. -/
theorem braided_balancing (θ : ι → ℂ)
    (hθ : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = θ i • 𝟙 (E.S i))
    (i j : ι) :
    (∑ l, (R.N i j l : ℂ) * θ l * E.dimS l) =
      (θ i * θ j) *
        E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S j)) *
          E.dimS i := by
  let T := Center.ofBraided E.C
  let A := T.obj (E.S i)
  let B := T.obj (E.S j)
  have hA : Simple A := E.centre_simple_of_underlying_simple A (E.simple i)
  have hn := twistMor_natural (Functor.Monoidal.μIso T (E.S i) (E.S j)).hom
  change 𝟙 _ ≫ twistMor (T.obj (E.S i ⊗ E.S j)) = twistMor (A ⊗ B) ≫ 𝟙 _ at hn
  simp only [Category.id_comp, Category.comp_id] at hn
  have ht := congrArg Center.Hom.f (E.twistCentre_tensor_scalar A B (θ i) (θ j) (hθ i) (hθ j))
  rw [twistCentre_f, centre_smul_f, mono_f] at ht
  change twistMor (A ⊗ B) = (θ i * θ j) • monoF A B at ht
  have htrace := E.braided_twist_trace θ hθ (E.S i ⊗ E.S j)
  simp only [← E.mult i j] at htrace
  rw [← htrace]
  change E.sc (trR (twistMor (T.obj (E.S i ⊗ E.S j)))) = _
  rw [hn, ht, trR_smul, E.sc_smul]
  change (θ i * θ j) * E.sE A B = _
  rw [E.sE_eq_om A B hA]
  change (θ i * θ j) * (E.om A B * E.dimS i) =
    (θ i * θ j) * E.om A B * E.dimS i
  ring

end SphericalRealization
end AutoTQFT

#print axioms AutoTQFT.SphericalRealization.braided_monodromy_character
#print axioms AutoTQFT.SphericalRealization.braided_monodromy_rankOne
#print axioms AutoTQFT.SphericalRealization.braided_twist_roots
#print axioms AutoTQFT.SphericalRealization.braided_balancing
