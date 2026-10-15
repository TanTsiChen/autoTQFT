import FSRotation

/-!
# The Ng–Schauenburg rotation has finite order

For a pivotal category, the rotation `nsRot A T : Hom(𝟙, A ⊗ T) → Hom(𝟙, T ⊗ A)` is
compatible with tensor products: rotating by `A` and then by `B` is rotating by `A ⊗ B`
(`nsRot_tensor`). Together with `nsRot_unit_vec` this gives `(E_V^{(n)})^n = id`
(Ng–Schauenburg, *Higher Frobenius–Schur indicators for pivotal categories*, Thm 5.1).
-/

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The left cup `𝟙 ⟶ Aᘁ ⊗ A`, built from the coevaluation of `Aᘁ` and the pivotal structure. -/
def cupL (A : C) : 𝟙_ C ⟶ Aᘁ ⊗ A := η_ Aᘁ (Aᘁ : C)ᘁ ≫ Aᘁ ◁ (piv A).inv

/-- The rotation with the pivotal isomorphism moved into the cup. -/
theorem nsRot_eq_cupL (A T : C) (f : 𝟙_ C ⟶ A ⊗ T) :
    nsRot A T f = cupL A ⊗≫ Aᘁ ◁ f ▷ A ⊗≫ ε_ A Aᘁ ▷ (T ⊗ A) ⊗≫ 𝟙 (T ⊗ A) := by
  set h : (Aᘁ : C) ⟶ T := (ρ_ (Aᘁ : C)).inv ≫ (Aᘁ : C) ◁ f ≫ (α_ _ _ _).inv ≫ ε_ A Aᘁ ▷ T ≫
    (λ_ T).hom with hh
  calc nsRot A T f = η_ Aᘁ (Aᘁ : C)ᘁ ≫ h ▷ (Aᘁ : C)ᘁ ≫ T ◁ (piv A).inv := by
        simp only [nsRot, hh]; monoidal
    _ = η_ Aᘁ (Aᘁ : C)ᘁ ≫ (Aᘁ : C) ◁ (piv A).inv ≫ h ▷ A := by
        rw [whisker_exchange]
    _ = _ := by simp only [cupL, hh]; monoidal

omit [PivotalStructure C] in
/-- The evaluation of a tensor product through the comparison of duals. -/
theorem eval_tensor (A B : C) :
    (rightDualTensorIso A B).inv ▷ (A ⊗ B) ≫ ε_ (A ⊗ B) (A ⊗ B)ᘁ =
      𝟙 _ ⊗≫ (Bᘁ : C) ◁ (ε_ A (Aᘁ : C) ▷ B) ⊗≫ ε_ B (Bᘁ : C) := by
  have he : (rightDualTensorIso A B).hom ▷ (A ⊗ B) ≫ ε_ (A ⊗ B) ((Bᘁ : C) ⊗ (Aᘁ : C)) =
      ε_ (A ⊗ B) (A ⊗ B)ᘁ := rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  rw [← he, ← comp_whiskerRight_assoc, Iso.inv_hom_id, id_whiskerRight, Category.id_comp]
  rfl

/-- The left cup of a tensor product through the comparison of duals. -/
theorem cupL_tensor (A B : C) :
    cupL (A ⊗ B) ≫ (rightDualTensorIso A B).hom ▷ (A ⊗ B) =
      cupL B ⊗≫ (Bᘁ : C) ◁ cupL A ▷ B ⊗≫ 𝟙 _ := by
  have hc : η_ ((Bᘁ : C) ⊗ (Aᘁ : C)) ((Bᘁ : C) ⊗ (Aᘁ : C))ᘁ ≫
      ((Bᘁ : C) ⊗ (Aᘁ : C)) ◁ (rightDualTensorIso (Bᘁ : C) (Aᘁ : C)).hom =
      η_ (Bᘁ : C) (Bᘁ : C)ᘁ ⊗≫ ((Bᘁ : C) ◁ η_ (Aᘁ : C) (Aᘁ : C)ᘁ) ▷ (Bᘁ : C)ᘁ ⊗≫ 𝟙 _ :=
    coevaluation_rightDualIso HasRightDual.exact ExactPairing.tensor
  have hpinv : (piv (A ⊗ B)).inv = (rightDualTensorIso A B).invᘁ ≫
      (rightDualTensorIso (Bᘁ : C) (Aᘁ : C)).hom ≫ ((piv A).inv ⊗ₘ (piv B).inv) := by
    rw [← cancel_epi (piv (A ⊗ B)).hom, Iso.hom_inv_id, PivotalStructure.tensor]
    simp only [doubleDualTensorIso, rightMateIso, Iso.trans_hom, Iso.symm_hom, Category.assoc]
    rw [← comp_rightAdjointMate_assoc, Iso.inv_hom_id, rightAdjointMate_id, Category.id_comp,
      Iso.inv_hom_id_assoc, tensorHom_comp_tensorHom, Iso.hom_inv_id, Iso.hom_inv_id]
    simp
  have hco : η_ ((A ⊗ B)ᘁ : C) ((A ⊗ B)ᘁ : C)ᘁ ≫
      ((A ⊗ B)ᘁ : C) ◁ rightAdjointMate (rightDualTensorIso A B).inv =
      η_ ((Bᘁ : C) ⊗ (Aᘁ : C)) ((Bᘁ : C) ⊗ (Aᘁ : C))ᘁ ≫
        (rightDualTensorIso A B).inv ▷ ((Bᘁ : C) ⊗ (Aᘁ : C))ᘁ :=
    coevaluation_comp_rightAdjointMate (rightDualTensorIso A B).inv
  calc cupL (A ⊗ B) ≫ (rightDualTensorIso A B).hom ▷ (A ⊗ B)
      = (η_ ((A ⊗ B)ᘁ : C) ((A ⊗ B)ᘁ : C)ᘁ ≫
          ((A ⊗ B)ᘁ : C) ◁ rightAdjointMate (rightDualTensorIso A B).inv) ≫
          ((A ⊗ B)ᘁ : C) ◁ ((rightDualTensorIso (Bᘁ : C) (Aᘁ : C)).hom ≫
            ((piv A).inv ⊗ₘ (piv B).inv)) ≫ (rightDualTensorIso A B).hom ▷ (A ⊗ B) := by
        rw [cupL, hpinv]; simp only [whiskerLeft_comp, Category.assoc]
    _ = η_ ((Bᘁ : C) ⊗ (Aᘁ : C)) ((Bᘁ : C) ⊗ (Aᘁ : C))ᘁ ≫
          ((Bᘁ : C) ⊗ (Aᘁ : C)) ◁ ((rightDualTensorIso (Bᘁ : C) (Aᘁ : C)).hom ≫
            ((piv A).inv ⊗ₘ (piv B).inv)) ≫
          (rightDualTensorIso A B).inv ▷ (A ⊗ B) ≫ (rightDualTensorIso A B).hom ▷ (A ⊗ B) := by
        rw [hco, Category.assoc, whisker_exchange_assoc]
    _ = (η_ ((Bᘁ : C) ⊗ (Aᘁ : C)) ((Bᘁ : C) ⊗ (Aᘁ : C))ᘁ ≫
          ((Bᘁ : C) ⊗ (Aᘁ : C)) ◁ (rightDualTensorIso (Bᘁ : C) (Aᘁ : C)).hom) ≫
          ((Bᘁ : C) ⊗ (Aᘁ : C)) ◁ ((piv A).inv ⊗ₘ (piv B).inv) := by
        rw [← comp_whiskerRight, Iso.inv_hom_id, id_whiskerRight, Category.comp_id,
          whiskerLeft_comp, Category.assoc]
    _ = _ := by
        rw [hc]
        set g : (Bᘁ : C) ⟶ (Bᘁ : C) ⊗ ((Aᘁ : C) ⊗ (Aᘁ : C)ᘁ) :=
          (ρ_ (Bᘁ : C)).inv ≫ (Bᘁ : C) ◁ η_ (Aᘁ : C) (Aᘁ : C)ᘁ with hg
        calc _ = η_ (Bᘁ : C) (Bᘁ : C)ᘁ ≫ g ▷ (Bᘁ : C)ᘁ ≫
              ((Bᘁ : C) ⊗ ((Aᘁ : C) ⊗ (Aᘁ : C)ᘁ)) ◁ (piv B).inv ≫
              ((Bᘁ : C) ◁ ((Aᘁ : C) ◁ (piv A).inv)) ▷ B ⊗≫ 𝟙 (((Bᘁ : C) ⊗ (Aᘁ : C)) ⊗ (A ⊗ B)) := by
              rw [tensorHom_def']; simp only [hg]; monoidal
          _ = η_ (Bᘁ : C) (Bᘁ : C)ᘁ ≫ (Bᘁ : C) ◁ (piv B).inv ≫ g ▷ B ≫
              ((Bᘁ : C) ◁ ((Aᘁ : C) ◁ (piv A).inv)) ▷ B ⊗≫ 𝟙 (((Bᘁ : C) ⊗ (Aᘁ : C)) ⊗ (A ⊗ B)) := by
              rw [whisker_exchange_assoc]
          _ = _ := by simp only [hg, cupL]; monoidal

/-- **Rotation is monoidal**: rotating by `A` and then by `B` is rotating by `A ⊗ B`. -/
theorem nsRot_tensor (A B T : C) (f : 𝟙_ C ⟶ A ⊗ (B ⊗ T)) :
    nsRot B (T ⊗ A) (nsRot A (B ⊗ T) f ≫ (α_ B T A).hom) =
      nsRot (A ⊗ B) T (f ≫ (α_ A B T).inv) ≫ (α_ T A B).inv := by
  set e := rightDualTensorIso A B with he
  set F : 𝟙_ C ⊗ (A ⊗ B) ⟶ (A ⊗ B) ⊗ (T ⊗ (A ⊗ B)) :=
    (f ≫ (α_ A B T).inv) ▷ (A ⊗ B) ≫ (α_ (A ⊗ B) T (A ⊗ B)).hom with hF
  have hR : nsRot (A ⊗ B) T (f ≫ (α_ A B T).inv) ≫ (α_ T A B).inv =
      cupL (A ⊗ B) ≫ ((A ⊗ B)ᘁ : C) ◁ ((λ_ (A ⊗ B)).inv ≫ F) ≫ (α_ _ _ _).inv ≫
        ε_ (A ⊗ B) (A ⊗ B)ᘁ ▷ (T ⊗ (A ⊗ B)) ≫ (λ_ _).hom ≫ (α_ T A B).inv := by
    rw [nsRot_eq_cupL, hF]; monoidal
  have hR2 : cupL (A ⊗ B) ≫ ((A ⊗ B)ᘁ : C) ◁ ((λ_ (A ⊗ B)).inv ≫ F) ≫ (α_ _ _ _).inv ≫
        ε_ (A ⊗ B) (A ⊗ B)ᘁ ▷ (T ⊗ (A ⊗ B)) =
      (cupL (A ⊗ B) ≫ e.hom ▷ (A ⊗ B)) ≫ ((Bᘁ : C) ⊗ (Aᘁ : C)) ◁ ((λ_ (A ⊗ B)).inv ≫ F) ≫
        (α_ _ _ _).inv ≫ (e.inv ▷ (A ⊗ B) ≫ ε_ (A ⊗ B) (A ⊗ B)ᘁ) ▷ (T ⊗ (A ⊗ B)) := by
    simp only [Category.assoc, comp_whiskerRight]
    rw [← associator_inv_naturality_left_assoc, whisker_exchange_assoc,
      ← comp_whiskerRight_assoc, Iso.hom_inv_id, id_whiskerRight, Category.id_comp]
  have hA : cupL (A ⊗ B) ≫ ((A ⊗ B)ᘁ : C) ◁ ((λ_ (A ⊗ B)).inv ≫ F) ≫ (α_ _ _ _).inv ≫
        ε_ (A ⊗ B) (A ⊗ B)ᘁ ▷ (T ⊗ (A ⊗ B)) ≫ (λ_ _).hom ≫ (α_ T A B).inv =
      (cupL (A ⊗ B) ≫ ((A ⊗ B)ᘁ : C) ◁ ((λ_ (A ⊗ B)).inv ≫ F) ≫ (α_ _ _ _).inv ≫
        ε_ (A ⊗ B) (A ⊗ B)ᘁ ▷ (T ⊗ (A ⊗ B))) ≫ (λ_ _).hom ≫ (α_ T A B).inv := by
    simp only [Category.assoc]
  rw [hR, hA, hR2, cupL_tensor, eval_tensor, nsRot_eq_cupL, nsRot_eq_cupL, hF]
  monoidal

/-- Dinaturality of the left cup. -/
theorem cupL_dinat {A A' : C} (φ : A ⟶ A') :
    cupL A' ≫ φᘁ ▷ A' = cupL A ≫ (Aᘁ : C) ◁ φ := by
  have hn : φᘁᘁ ≫ (piv A').inv = (piv A).inv ≫ φ := by
    rw [Iso.comp_inv_eq, Category.assoc, PivotalStructure.naturality, Iso.inv_hom_id_assoc]
  calc cupL A' ≫ φᘁ ▷ A' = (η_ (A'ᘁ : C) (A'ᘁ : C)ᘁ ≫ φᘁ ▷ (A'ᘁ : C)ᘁ) ≫
        (Aᘁ : C) ◁ (piv A').inv := by
        rw [cupL, Category.assoc, whisker_exchange, Category.assoc]
    _ = cupL A ≫ (Aᘁ : C) ◁ φ := by
        rw [← coevaluation_comp_rightAdjointMate, Category.assoc, ← whiskerLeft_comp, hn,
          whiskerLeft_comp, cupL, Category.assoc]

/-- Dinaturality of the rotation in its first argument. -/
theorem nsRot_dinat {A A' T : C} (φ : A ⟶ A') (f : 𝟙_ C ⟶ A ⊗ T) :
    nsRot A' T (f ≫ φ ▷ T) = nsRot A T f ≫ T ◁ φ := by
  set G : (Aᘁ : C) ⊗ (A ⊗ T) ⟶ T := (α_ _ _ _).inv ≫ ε_ A (Aᘁ : C) ▷ T ≫ (λ_ T).hom with hG
  calc nsRot A' T (f ≫ φ ▷ T)
      = cupL A' ≫ (ρ_ (A'ᘁ : C)).inv ▷ A' ≫ ((A'ᘁ : C) ◁ f ≫ φᘁ ▷ (A ⊗ T)) ▷ A' ≫
          G ▷ A' := by
        have key : (A'ᘁ : C) ◁ (φ ▷ T) ≫ (α_ _ _ _).inv ≫ ε_ A' (A'ᘁ : C) ▷ T =
            φᘁ ▷ (A ⊗ T) ≫ (α_ _ _ _).inv ≫ ε_ A (Aᘁ : C) ▷ T := by
          rw [associator_inv_naturality_middle_assoc, ← comp_whiskerRight,
            ← rightAdjointMate_comp_evaluation, comp_whiskerRight,
            associator_inv_naturality_left_assoc]
        calc nsRot A' T (f ≫ φ ▷ T) = cupL A' ≫ (ρ_ (A'ᘁ : C)).inv ▷ A' ≫
              ((A'ᘁ : C) ◁ f ≫ ((A'ᘁ : C) ◁ (φ ▷ T) ≫ (α_ _ _ _).inv ≫ ε_ A' (A'ᘁ : C) ▷ T) ≫
                (λ_ T).hom) ▷ A' := by
              rw [nsRot_eq_cupL]; monoidal
          _ = _ := by rw [key, hG]; simp only [comp_whiskerRight, Category.assoc]
    _ = cupL A' ≫ (ρ_ (A'ᘁ : C)).inv ▷ A' ≫ (φᘁ ▷ 𝟙_ C ≫ (Aᘁ : C) ◁ f) ▷ A' ≫ G ▷ A' := by
        rw [whisker_exchange]
    _ = (cupL A' ≫ φᘁ ▷ A') ≫ (ρ_ (Aᘁ : C)).inv ▷ A' ≫ ((Aᘁ : C) ◁ f) ▷ A' ≫ G ▷ A' := by
        simp only [comp_whiskerRight, Category.assoc]
        rw [← comp_whiskerRight_assoc, ← rightUnitor_inv_naturality, comp_whiskerRight_assoc]
    _ = cupL A ≫ (Aᘁ : C) ◁ φ ≫ (ρ_ (Aᘁ : C)).inv ▷ A' ≫ ((Aᘁ : C) ◁ f) ▷ A' ≫ G ▷ A' := by
        rw [cupL_dinat, Category.assoc]
    _ = cupL A ≫ (ρ_ (Aᘁ : C)).inv ▷ A ≫ ((Aᘁ : C) ◁ f) ▷ A ≫ G ▷ A ≫ T ◁ φ := by
        rw [whisker_exchange_assoc, whisker_exchange_assoc, whisker_exchange]
    _ = nsRot A T f ≫ T ◁ φ := by
        rw [nsRot_eq_cupL, hG]; monoidal

/-- Rotation by the unit object is trivial. -/
theorem nsRot_unit_left (T : C) (f : 𝟙_ C ⟶ T) :
    nsRot (𝟙_ C) T (f ≫ (λ_ T).inv) = f ≫ (ρ_ T).inv := by
  set u := rightDualUnitIso (C := C) with hu
  have hcup : cupL (𝟙_ C) = (λ_ (𝟙_ C)).inv ≫ u.inv ▷ 𝟙_ C := by
    rw [← cancel_mono (u.hom ▷ 𝟙_ C), Category.assoc, ← comp_whiskerRight, Iso.inv_hom_id,
      id_whiskerRight, Category.comp_id, cupL, Category.assoc, whisker_exchange]
    simpa only [Category.assoc] using coev_rightDualUnit_piv_unit (C := C)
  have hev : ε_ (𝟙_ C) (𝟙_ C)ᘁ = u.hom ▷ 𝟙_ C ≫ (ρ_ (𝟙_ C)).hom :=
    (rightDualIso_evaluation HasRightDual.exact exactPairingUnit).symm
  set F := f ≫ (λ_ T).inv with hF
  calc nsRot (𝟙_ C) T F
      = (λ_ (𝟙_ C)).inv ≫ ((ρ_ (𝟙_ C)).inv ≫ (u.inv ▷ 𝟙_ C ≫ ((𝟙_ C)ᘁ : C) ◁ F) ≫
          u.hom ▷ (𝟙_ C ⊗ T) ≫ (α_ _ _ _).inv ≫ (ρ_ (𝟙_ C)).hom ▷ T ≫ (λ_ T).hom) ▷ 𝟙_ C := by
        rw [nsRot_eq_cupL, hcup, hev]; monoidal
    _ = (λ_ (𝟙_ C)).inv ≫ ((ρ_ (𝟙_ C)).inv ≫ 𝟙_ C ◁ F ≫ (α_ _ _ _).inv ≫
          (ρ_ (𝟙_ C)).hom ▷ T ≫ (λ_ T).hom) ▷ 𝟙_ C := by
        rw [← whisker_exchange, Category.assoc, ← comp_whiskerRight_assoc, Iso.inv_hom_id,
          id_whiskerRight, Category.id_comp]
    _ = f ≫ (ρ_ T).inv := by rw [hF]; monoidal

end AutoTQFT
