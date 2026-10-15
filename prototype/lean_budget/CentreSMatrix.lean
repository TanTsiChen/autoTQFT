import CentreVafa2
import CentreRetract

/-!
# The S-matrix of the centre: monodromy scalars

For objects `Z, W` of the centre, the right partial trace over `W` of the monodromy
`β_{W,Z} ∘ β_{Z,W}` is a morphism of the centre. For a simple `Z` it is a scalar `om Z W`,
multiplicative and additive in `W`, and the S-matrix entry is `om Z W · dim Z`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module LinDecomp
open Center (rightDualObj)

section General

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The right partial trace over an object of the centre, built from morphisms of the
centre. -/
def ptrC {A B : Center C} (W : Center C) (f : A ⊗ W ⟶ B ⊗ W) : A ⟶ B :=
  (ρ_ A).inv ≫ A ◁ coevCentre W ≫ (α_ A W (rightDualObj W.2)).inv ≫
    f ▷ rightDualObj W.2 ≫ (α_ B W (rightDualObj W.2)).hom ≫
    B ◁ (pivCentre' W ▷ rightDualObj W.2 ≫ evCentre W) ≫ (ρ_ B).hom

theorem ptrC_f {A B : Center C} (W : Center C) (f : A ⊗ W ⟶ B ⊗ W) :
    (ptrC W f).f = ptrR W.1 f.f := by
  have h1 : (coevCentre W).f = η_ W.1 W.1ᘁ := rfl
  have h2 : (evCentre W).f = ε_ W.1ᘁ (W.1ᘁ : C)ᘁ := rfl
  have h3 : (pivCentre' W).f = (piv W.1).hom := rfl
  simp only [ptrC, Center.comp_f, Center.whiskerLeft_f, Center.whiskerRight_f,
    Center.associator_hom_f, Center.associator_inv_f, Center.rightUnitor_hom_f,
    Center.rightUnitor_inv_f, h1, h2, h3, ptrR, capR]
  rfl

/-- The underlying morphism of the monodromy. -/
def monoF (Z W : Center C) : Z.1 ⊗ W.1 ⟶ Z.1 ⊗ W.1 := (Z.2.β W.1).hom ≫ (W.2.β Z.1).hom

omit [RigidCategory C] [PivotalStructure C] in
theorem mono_f (Z W : Center C) : (mono Z W).f = monoF Z W := rfl

omit [RigidCategory C] [PivotalStructure C] in
/-- The monodromy is natural in the second variable. -/
theorem mono_nat_right (Z : Center C) {W W' : Center C} (g : W ⟶ W') :
    Z ◁ g ≫ mono Z W' = mono Z W ≫ Z ◁ g := by
  simp only [mono, Category.assoc]
  rw [BraidedCategory.braiding_naturality_right_assoc, BraidedCategory.braiding_naturality_left]

omit [RigidCategory C] [PivotalStructure C] in
/-- The monodromy is natural in the first variable. -/
theorem mono_nat_left {Z Z' : Center C} (g : Z ⟶ Z') (W : Center C) :
    g ▷ W ≫ mono Z' W = mono Z W ≫ g ▷ W := by
  simp only [mono, Category.assoc]
  rw [BraidedCategory.braiding_naturality_left_assoc, BraidedCategory.braiding_naturality_right]

omit [RigidCategory C] [PivotalStructure C] in
/-- Hexagon form of the monodromy with a tensor product in the second variable. -/
theorem mono_tensor_right (Z W W' : Center C) :
    mono Z (W ⊗ W') = (α_ Z W W').inv ≫ (β_ Z W).hom ▷ W' ≫ (α_ W Z W').hom ≫
      W ◁ mono Z W' ≫ (α_ W Z W').inv ≫ (β_ W Z).hom ▷ W' ≫ (α_ Z W W').hom := by
  simp only [mono, BraidedCategory.braiding_tensor_left_hom,
    BraidedCategory.braiding_tensor_right_hom, MonoidalCategory.whiskerLeft_comp,
    Category.assoc, Iso.inv_hom_id_assoc]

end General

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

open Classical in
/-- The monodromy scalar of a simple object `Z` with `W`. -/
def om (Z W : Center E.C) : ℂ :=
  if h : Simple Z then
    haveI := h
    haveI := E.centre_hom_finiteDimensional Z Z
    (endomorphism_simple_eq_smul_id ℂ (ptrC W (mono Z W))).choose
  else 0

theorem ptrC_mono_eq (Z W : Center E.C) (hZ : Simple Z) :
    ptrC W (mono Z W) = E.om Z W • 𝟙 Z := by
  have := E.centre_hom_finiteDimensional Z Z
  simp only [om, dite_eq_left hZ]
  exact (endomorphism_simple_eq_smul_id ℂ (ptrC W (mono Z W))).choose_spec.symm

theorem ptrR_mono_eq (Z W : Center E.C) (hZ : Simple Z) :
    ptrR W.1 (monoF Z W) = E.om Z W • 𝟙 Z.1 := by
  rw [← mono_f, ← ptrC_f, E.ptrC_mono_eq Z W hZ, centre_smul_f]
  rfl

/-- The dimension of the underlying object. -/
def dZ (Z : Center E.C) : ℂ := E.sc (dimR Z.1)

/-- The S-matrix entry: the trace of the monodromy. -/
def sE (Z W : Center E.C) : ℂ := E.sc (trR (monoF Z W))

theorem smul_id_inj (Z : Center E.C) (hZ : Simple Z) {a b : ℂ}
    (h : a • 𝟙 Z.1 = b • 𝟙 Z.1) : a = b := by
  have h2 : (a - b) • 𝟙 Z.1 = 0 := by rw [sub_smul, h, sub_self]
  rcases smul_eq_zero.mp h2 with h3 | h3
  · exact sub_eq_zero.mp h3
  · exact absurd h3 (E.centre_id_f_ne_zero Z hZ)

/-- The S-matrix entry is the monodromy scalar times the dimension. -/
theorem sE_eq_om (Z W : Center E.C) (hZ : Simple Z) : E.sE Z W = E.om Z W * E.dZ Z := by
  rw [sE, trR_ptrR, E.ptrR_mono_eq Z W hZ, trR_smul, E.sc_smul]
  rfl

/-- Symmetry of the S-matrix. -/
theorem sE_symm (Z W : Center E.C) : E.sE Z W = E.sE W Z := by
  simp only [sE, monoF]
  rw [trR_comp]

theorem ptrR_hexagon_calc {X Y Y' : E.C} (bXY : X ⊗ Y ⟶ Y ⊗ X) (bYX : Y ⊗ X ⟶ X ⊗ Y)
    (m : X ⊗ Y' ⟶ X ⊗ Y') (c : ℂ) (hm : ptrR Y' m = c • 𝟙 X) :
    ptrR (Y ⊗ Y') ((α_ X Y Y').inv ≫ bXY ▷ Y' ≫ (α_ Y X Y').hom ≫ Y ◁ m ≫
      (α_ Y X Y').inv ≫ bYX ▷ Y' ≫ (α_ X Y Y').hom) = c • ptrR Y (bXY ≫ bYX) := by
  rw [ptrR_tensor]
  simp only [Category.assoc, Iso.hom_inv_id_assoc, Iso.hom_inv_id, Category.comp_id]
  rw [ptrR_comp_left, show (α_ Y X Y').hom ≫ Y ◁ m ≫ (α_ Y X Y').inv ≫ bYX ▷ Y' =
      ((α_ Y X Y').hom ≫ Y ◁ m ≫ (α_ Y X Y').inv) ≫ bYX ▷ Y' by simp only [Category.assoc],
    ptrR_comp_right, ptrR_whiskerLeft, hm, ← ptrR_smul]
  simp only [MonoidalLinear.whiskerLeft_smul, MonoidalCategory.whiskerLeft_id,
    Linear.smul_comp, Linear.comp_smul, Category.id_comp]

/-- Multiplicativity of the monodromy scalar. -/
theorem om_tensor (Z W W' : Center E.C) (hZ : Simple Z) :
    E.om Z (W ⊗ W') = E.om Z W * E.om Z W' := by
  apply E.smul_id_inj Z hZ
  rw [← E.ptrR_mono_eq Z _ hZ, mul_comm, ← smul_smul, ← E.ptrR_mono_eq Z W hZ]
  have h1 : monoF Z (W ⊗ W') = (α_ Z.1 W.1 W'.1).inv ≫ (Z.2.β W.1).hom ▷ W'.1 ≫
      (α_ W.1 Z.1 W'.1).hom ≫ W.1 ◁ monoF Z W' ≫ (α_ W.1 Z.1 W'.1).inv ≫
      (W.2.β Z.1).hom ▷ W'.1 ≫ (α_ Z.1 W.1 W'.1).hom := by
    rw [← mono_f, mono_tensor_right]
    simp only [Center.comp_f, Center.whiskerRight_f, Center.whiskerLeft_f,
      Center.associator_hom_f, Center.associator_inv_f, mono_f]
    rfl
  refine (congrArg (ptrR (W.1 ⊗ W'.1)) h1).trans ?_
  exact E.ptrR_hexagon_calc _ _ _ _ (E.ptrR_mono_eq Z W' hZ)

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- A decomposition of an object of the centre into the list, with multiplicities. -/
theorem exists_dec_count (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    ∃ (N : ℕ) (κ : Fin N → Fin n) (p : ∀ a, T ⟶ Zs (κ a)) (q : ∀ a, Zs (κ a) ⟶ T),
      (∀ a, q a ≫ p a = 𝟙 _) ∧ (∑ a, p a ≫ q a = 𝟙 T) ∧
      ∀ k, finrank ℂ (T ⟶ Zs k) = ∑ a, if κ a = k then 1 else 0 := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  obtain ⟨N, f, hf, ⟨e⟩⟩ := E.centre_semisimple T
  choose κ hκ using fun a => hcomplete (f a) (hf a)
  let u : ∀ a, f a ≅ Zs (κ a) := fun a => (hκ a).some
  refine ⟨N, κ, fun a => e.hom ≫ biproduct.π f a ≫ (u a).hom,
    fun a => (u a).inv ≫ biproduct.ι f a ≫ e.inv, fun a => by simp, ?_, ?_⟩
  · simp only [Category.assoc, Iso.hom_inv_id_assoc]
    simp only [← Category.assoc, ← Preadditive.sum_comp]
    simp only [Category.assoc, ← Preadditive.comp_sum]
    rw [biproduct.total, Category.id_comp, Iso.hom_inv_id]
  · intro k
    rw [(Linear.homCongr ℂ e (Iso.refl (Zs k))).finrank_eq,
      (biproductHomLinearEquiv f (Zs k)).finrank_eq, Module.finrank_pi_fintype]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [(Linear.homCongr ℂ (u a) (Iso.refl (Zs k))).finrank_eq]
    have := hsimple (κ a)
    have := hsimple k
    rw [finrank_hom_simple_simple ℂ (Zs (κ a)) (Zs k)]
    by_cases h : κ a = k
    · subst h
      simp
    · have : ¬ Nonempty (Zs (κ a) ≅ Zs k) := fun h' => h (hirr _ _ h')
      simp [h, this]

/-- Additivity of the monodromy scalar. -/
theorem om_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    (Z T : Center E.C) (hZ : Simple Z) :
    E.om Z T = ∑ k, (finrank ℂ (T ⟶ Zs k) : ℂ) * E.om Z (Zs k) := by
  obtain ⟨N, κ, p, q, hqp, htot, hfr⟩ := E.exists_dec_count hsimple hirr hcomplete T
  have key : ptrR T.1 (monoF Z T) = ∑ a, ptrR (Zs (κ a)).1 (monoF Z (Zs (κ a))) := by
    have h1 : monoF Z T = ∑ a, (monoF Z T ≫ Z.1 ◁ (p a).f) ≫ Z.1 ◁ (q a).f := by
      have hh := congrArg Center.Hom.f htot
      rw [centre_sum_f, Center.id_f] at hh
      calc monoF Z T = monoF Z T ≫ Z.1 ◁ 𝟙 T.1 := by simp
        _ = _ := by
          rw [← hh, whiskerLeft_sum, Preadditive.comp_sum]
          simp only [Center.comp_f, MonoidalCategory.whiskerLeft_comp, Category.assoc]
    rw [h1, ptrR_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [← ptrR_cyclic, ← Category.assoc]
    have h2 : Z.1 ◁ (q a).f ≫ monoF Z T = monoF Z (Zs (κ a)) ≫ Z.1 ◁ (q a).f := by
      have := congrArg Center.Hom.f (mono_nat_right Z (q a))
      simp only [Center.comp_f, Center.whiskerLeft_f, mono_f] at this
      exact this
    rw [h2, Category.assoc, ← MonoidalCategory.whiskerLeft_comp, ← Center.comp_f, hqp,
      Center.id_f, MonoidalCategory.whiskerLeft_id, Category.comp_id]
  apply E.smul_id_inj Z hZ
  rw [← E.ptrR_mono_eq Z T hZ, key]
  simp only [fun a => E.ptrR_mono_eq Z (Zs (κ a)) hZ, ← Finset.sum_smul]
  congr 1
  simp only [hfr, Nat.cast_sum, Nat.cast_ite, Nat.cast_one, Nat.cast_zero, Finset.sum_mul,
    ite_mul, one_mul, zero_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.sum_ite_eq]
  simp

/-- Additivity of the S-matrix entries in the second variable. -/
theorem sE_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    (Z T : Center E.C) (hZ : Simple Z) :
    E.sE Z T = ∑ k, (finrank ℂ (T ⟶ Zs k) : ℂ) * E.sE Z (Zs k) := by
  rw [E.sE_eq_om Z T hZ, E.om_additive hsimple hirr hcomplete Z T hZ, Finset.sum_mul]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [E.sE_eq_om Z _ hZ, mul_assoc]

end SphericalRealization

end AutoTQFT
