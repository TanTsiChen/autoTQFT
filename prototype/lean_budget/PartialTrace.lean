import Pivotal

/-!
# Right partial traces in a pivotal category

For `f : A ⊗ Y ⟶ B ⊗ Y` the right partial trace `ptrR Y f : A ⟶ B` closes the `Y` strand on
the right with the coevaluation of `(Y, Yᘁ)` and the pivotal evaluation `Y ⊗ Yᘁ ⟶ 𝟙`.
The twist `twistMor` of `CentreLayer2.lean` is `ptrR` of the half-braiding.
-/

noncomputable section

universe v u

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The pivotal evaluation `Y ⊗ Yᘁ ⟶ 𝟙`. -/
def capR (Y : C) : Y ⊗ Yᘁ ⟶ 𝟙_ C := (piv Y).hom ▷ Yᘁ ≫ ε_ Yᘁ (Yᘁ : C)ᘁ

/-- The right partial trace over `Y`. -/
def ptrR {A B : C} (Y : C) (f : A ⊗ Y ⟶ B ⊗ Y) : A ⟶ B :=
  (ρ_ A).inv ≫ A ◁ η_ Y Yᘁ ≫ (α_ A Y Yᘁ).inv ≫ f ▷ Yᘁ ≫ (α_ B Y Yᘁ).hom ≫ B ◁ capR Y ≫
    (ρ_ B).hom

theorem trR_eq_capR {X : C} (f : X ⟶ X) : trR f = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ capR X := by
  simp [trR, capR]

/-- Moving a morphism along the traced strand. -/
theorem capR_nat {Y Y' : C} (k : Y ⟶ Y') :
    k ▷ Y'ᘁ ≫ capR Y' = Y ◁ kᘁ ≫ capR Y := by
  simp only [capR]
  rw [← comp_whiskerRight_assoc, PivotalStructure.naturality, comp_whiskerRight_assoc,
    rightAdjointMate_comp_evaluation, whisker_exchange_assoc]

theorem ptrR_comp_left {A A' B : C} (Y : C) (g : A' ⟶ A) (f : A ⊗ Y ⟶ B ⊗ Y) :
    ptrR Y (g ▷ Y ≫ f) = g ≫ ptrR Y f := by
  simp only [ptrR, comp_whiskerRight, Category.assoc]
  rw [rightUnitor_inv_naturality_assoc, ← whisker_exchange_assoc,
    associator_inv_naturality_left_assoc]

theorem ptrR_comp_right {A B B' : C} (Y : C) (f : A ⊗ Y ⟶ B ⊗ Y) (h : B ⟶ B') :
    ptrR Y (f ≫ h ▷ Y) = ptrR Y f ≫ h := by
  simp only [ptrR, comp_whiskerRight, Category.assoc]
  rw [associator_naturality_left_assoc, ← whisker_exchange_assoc, rightUnitor_naturality]

/-- Cyclicity of the partial trace in the traced strand. -/
theorem ptrR_cyclic {A B Y Y' : C} (k : Y ⟶ Y') (F : A ⊗ Y' ⟶ B ⊗ Y) :
    ptrR Y (A ◁ k ≫ F) = ptrR Y' (F ≫ B ◁ k) := by
  simp only [ptrR]
  calc _ = (ρ_ A).inv ≫ A ◁ (η_ Y Yᘁ ≫ k ▷ Yᘁ) ≫ (α_ A Y' Yᘁ).inv ≫ F ▷ Yᘁ ≫
        (α_ B Y Yᘁ).hom ≫ B ◁ capR Y ≫ (ρ_ B).hom := by
        simp only [MonoidalCategory.whiskerLeft_comp, comp_whiskerRight, Category.assoc]
        rw [associator_inv_naturality_middle_assoc]
    _ = (ρ_ A).inv ≫ A ◁ (η_ Y' Y'ᘁ ≫ Y' ◁ kᘁ) ≫ (α_ A Y' Yᘁ).inv ≫ F ▷ Yᘁ ≫
        (α_ B Y Yᘁ).hom ≫ B ◁ capR Y ≫ (ρ_ B).hom := by
        rw [coevaluation_comp_rightAdjointMate]
    _ = (ρ_ A).inv ≫ A ◁ η_ Y' Y'ᘁ ≫ (α_ A Y' Y'ᘁ).inv ≫ F ▷ Y'ᘁ ≫
        (α_ B Y Y'ᘁ).hom ≫ B ◁ (Y ◁ kᘁ ≫ capR Y) ≫ (ρ_ B).hom := by
        simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
        rw [associator_inv_naturality_right_assoc, whisker_exchange_assoc,
          associator_naturality_right_assoc]
    _ = _ := by
        rw [← capR_nat]
        simp only [MonoidalCategory.whiskerLeft_comp, comp_whiskerRight, Category.assoc]
        rw [associator_naturality_middle_assoc]

end AutoTQFT

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The right trace of an endomorphism of `X ⊗ Y` is the trace of its partial trace over `Y`. -/
theorem trR_ptrR {X Y : C} (f : X ⊗ Y ⟶ X ⊗ Y) : trR f = trR (ptrR Y f) := by
  have hc : η_ (X ⊗ Y) (X ⊗ Y)ᘁ ≫ (X ⊗ Y) ◁ (rightDualTensorIso X Y).hom =
      η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 ((X ⊗ Y) ⊗ (Yᘁ ⊗ Xᘁ)) :=
    coevaluation_rightDualIso HasRightDual.exact ExactPairing.tensor
  have he : (rightDualTensorIso (Yᘁ) (Xᘁ)).hom ▷ (Yᘁ ⊗ Xᘁ) ≫
      (𝟙 (((Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ) ⊗ (Yᘁ ⊗ Xᘁ)) ⊗≫
        (Xᘁ : C)ᘁ ◁ (ε_ Yᘁ (Yᘁ : C)ᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) =
      ε_ (Yᘁ ⊗ Xᘁ) ((Yᘁ ⊗ Xᘁ)ᘁ) :=
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  calc
    trR f = η_ (X ⊗ Y) (X ⊗ Y)ᘁ ≫ f ▷ (X ⊗ Y)ᘁ ≫
        ((piv X).hom ⊗ₘ (piv Y).hom) ▷ (X ⊗ Y)ᘁ ≫
        (rightDualTensorIso (Yᘁ) (Xᘁ)).inv ▷ (X ⊗ Y)ᘁ ≫
        ((Yᘁ ⊗ Xᘁ)ᘁ) ◁ (rightDualTensorIso X Y).hom ≫
        ε_ (Yᘁ ⊗ Xᘁ) ((Yᘁ ⊗ Xᘁ)ᘁ) := by
      simp only [trR, PivotalStructure.tensor,
        doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
        comp_whiskerRight, Category.assoc, rightAdjointMate_comp_evaluation]
    _ = (η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 ((X ⊗ Y) ⊗ (Yᘁ ⊗ Xᘁ))) ≫ f ▷ (Yᘁ ⊗ Xᘁ) ≫
        ((piv X).hom ⊗ₘ (piv Y).hom) ▷ (Yᘁ ⊗ Xᘁ) ≫
        (𝟙 (((Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ) ⊗ (Yᘁ ⊗ Xᘁ)) ⊗≫
          (Xᘁ : C)ᘁ ◁ (ε_ Yᘁ (Yᘁ : C)ᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) := by
      rw [← whisker_exchange_assoc, ← whisker_exchange_assoc, ← whisker_exchange_assoc,
        ← Category.assoc, hc, he.symm]
      simp only [inv_hom_whiskerRight_assoc]
    _ = η_ X Xᘁ ⊗≫ ((X ◁ η_ Y Yᘁ ⊗≫ f ▷ Yᘁ ⊗≫ (X ◁ ((piv Y).hom ▷ Yᘁ))) ▷ Xᘁ) ⊗≫
        ((piv X).hom ▷ ((Yᘁ : C)ᘁ ⊗ Yᘁ) ≫
          (Xᘁ : C)ᘁ ◁ ε_ Yᘁ (Yᘁ : C)ᘁ) ▷ Xᘁ ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [tensorHom_def']
      monoidal
    _ = η_ X Xᘁ ⊗≫ ((X ◁ η_ Y Yᘁ ⊗≫ f ▷ Yᘁ ⊗≫ (X ◁ ((piv Y).hom ▷ Yᘁ))) ▷ Xᘁ) ⊗≫
        (X ◁ ε_ Yᘁ (Yᘁ : C)ᘁ ≫ (piv X).hom ▷ (𝟙_ C)) ▷ Xᘁ ⊗≫
          ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [← whisker_exchange]
    _ = trR (ptrR Y f) := by
      simp only [trR, ptrR, capR]
      monoidal

end AutoTQFT

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]
  [Preadditive C] [MonoidalPreadditive C]

theorem ptrR_add {A B : C} (Y : C) (f g : A ⊗ Y ⟶ B ⊗ Y) :
    ptrR Y (f + g) = ptrR Y f + ptrR Y g := by
  simp [ptrR]

theorem ptrR_zero {A B : C} (Y : C) : ptrR Y (0 : A ⊗ Y ⟶ B ⊗ Y) = 0 := by
  simp [ptrR]

theorem ptrR_sum {A B : C} (Y : C) {J : Type*} (s : Finset J) (f : J → (A ⊗ Y ⟶ B ⊗ Y)) :
    ptrR Y (∑ j ∈ s, f j) = ∑ j ∈ s, ptrR Y (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [ptrR_zero]
  | @insert a s ha ih => rw [Finset.sum_insert ha, ptrR_add, ih, Finset.sum_insert ha]

theorem ptrR_smul [Linear ℂ C] [MonoidalLinear ℂ C] {A B : C} (Y : C) (z : ℂ)
    (f : A ⊗ Y ⟶ B ⊗ Y) : ptrR Y (z • f) = z • ptrR Y f := by
  simp [ptrR]

end AutoTQFT

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

theorem ptrR_whiskerLeft (W : C) {A B Y : C} (F : A ⊗ Y ⟶ B ⊗ Y) :
    ptrR Y ((α_ W A Y).hom ≫ W ◁ F ≫ (α_ W B Y).inv) = W ◁ ptrR Y F := by
  simp only [ptrR]
  monoidal

omit [PivotalStructure C] in
theorem coev_tensor_eq (Y₁ Y₂ : C) :
    η_ (Y₁ ⊗ Y₂) (Y₁ ⊗ Y₂)ᘁ = (η_ Y₁ Y₁ᘁ ⊗≫ (Y₁ ◁ η_ Y₂ Y₂ᘁ) ▷ Y₁ᘁ ⊗≫
      𝟙 ((Y₁ ⊗ Y₂) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ))) ≫ (Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).inv := by
  have hc : η_ (Y₁ ⊗ Y₂) (Y₁ ⊗ Y₂)ᘁ ≫ (Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).hom =
      η_ Y₁ Y₁ᘁ ⊗≫ (Y₁ ◁ η_ Y₂ Y₂ᘁ) ▷ Y₁ᘁ ⊗≫ 𝟙 ((Y₁ ⊗ Y₂) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ)) :=
    coevaluation_rightDualIso HasRightDual.exact ExactPairing.tensor
  rw [← hc]
  simp

theorem capR_tensor_eq (Y₁ Y₂ : C) :
    capR (Y₁ ⊗ Y₂) = (Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).hom ≫
      (𝟙 ((Y₁ ⊗ Y₂) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ)) ⊗≫ Y₁ ◁ (capR Y₂ ▷ Y₁ᘁ) ⊗≫ capR Y₁) := by
  have he : (rightDualTensorIso (Y₂ᘁ) (Y₁ᘁ)).hom ▷ (Y₂ᘁ ⊗ Y₁ᘁ) ≫
      (𝟙 (((Y₁ᘁ : C)ᘁ ⊗ (Y₂ᘁ : C)ᘁ) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ)) ⊗≫
        (Y₁ᘁ : C)ᘁ ◁ (ε_ Y₂ᘁ (Y₂ᘁ : C)ᘁ ▷ Y₁ᘁ) ⊗≫ ε_ Y₁ᘁ (Y₁ᘁ : C)ᘁ) =
      ε_ (Y₂ᘁ ⊗ Y₁ᘁ) ((Y₂ᘁ ⊗ Y₁ᘁ)ᘁ) :=
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  calc
    capR (Y₁ ⊗ Y₂) = ((piv Y₁).hom ⊗ₘ (piv Y₂).hom) ▷ (Y₁ ⊗ Y₂)ᘁ ≫
        (rightDualTensorIso (Y₂ᘁ) (Y₁ᘁ)).inv ▷ (Y₁ ⊗ Y₂)ᘁ ≫
        ((Y₂ᘁ ⊗ Y₁ᘁ)ᘁ) ◁ (rightDualTensorIso Y₁ Y₂).hom ≫
        ε_ (Y₂ᘁ ⊗ Y₁ᘁ) ((Y₂ᘁ ⊗ Y₁ᘁ)ᘁ) := by
      simp only [capR, PivotalStructure.tensor,
        doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
        comp_whiskerRight, Category.assoc, rightAdjointMate_comp_evaluation]
    _ = (Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).hom ≫
        ((piv Y₁).hom ⊗ₘ (piv Y₂).hom) ▷ (Y₂ᘁ ⊗ Y₁ᘁ) ≫
        (𝟙 (((Y₁ᘁ : C)ᘁ ⊗ (Y₂ᘁ : C)ᘁ) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ)) ⊗≫
        (Y₁ᘁ : C)ᘁ ◁ (ε_ Y₂ᘁ (Y₂ᘁ : C)ᘁ ▷ Y₁ᘁ) ⊗≫ ε_ Y₁ᘁ (Y₁ᘁ : C)ᘁ) := by
      rw [← he, ← whisker_exchange_assoc, ← whisker_exchange_assoc]
      simp only [inv_hom_whiskerRight_assoc]
    _ = _ := by
      rw [tensorHom_def']
      simp only [capR]
      rw [← cancel_epi (𝟙 _)]
      simp only [Category.id_comp]
      have : (piv Y₁).hom ▷ (((Y₂ᘁ : C)ᘁ) ⊗ Y₂ᘁ) ≫ (Y₁ᘁ : C)ᘁ ◁ ε_ Y₂ᘁ (Y₂ᘁ : C)ᘁ =
          Y₁ ◁ ε_ Y₂ᘁ (Y₂ᘁ : C)ᘁ ≫ (piv Y₁).hom ▷ 𝟙_ C := (whisker_exchange _ _).symm
      calc _ = (Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).hom ⊗≫
            Y₁ ◁ ((piv Y₂).hom ▷ Y₂ᘁ) ▷ Y₁ᘁ ⊗≫
            ((piv Y₁).hom ▷ (((Y₂ᘁ : C)ᘁ) ⊗ Y₂ᘁ) ≫ (Y₁ᘁ : C)ᘁ ◁ ε_ Y₂ᘁ (Y₂ᘁ : C)ᘁ) ▷ Y₁ᘁ ⊗≫
            ε_ Y₁ᘁ (Y₁ᘁ : C)ᘁ := by monoidal
        _ = _ := by rw [this]; monoidal

/-- Partial trace over a tensor product is the iterated partial trace. -/
theorem ptrR_tensor {A B Y₁ Y₂ : C} (f : A ⊗ (Y₁ ⊗ Y₂) ⟶ B ⊗ (Y₁ ⊗ Y₂)) :
    ptrR (Y₁ ⊗ Y₂) f = ptrR Y₁ (ptrR Y₂ ((α_ A Y₁ Y₂).hom ≫ f ≫ (α_ B Y₁ Y₂).inv)) := by
  have h1 : A ◁ ((Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).inv) ≫ (α_ A (Y₁ ⊗ Y₂) _).inv ≫
      f ▷ _ ≫ (α_ B (Y₁ ⊗ Y₂) _).hom ≫ B ◁ ((Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).hom) =
      (α_ A (Y₁ ⊗ Y₂) _).inv ≫ f ▷ _ ≫ (α_ B (Y₁ ⊗ Y₂) _).hom := by
    rw [associator_inv_naturality_right_assoc, whisker_exchange_assoc,
      associator_naturality_right_assoc]
    simp
  calc
    ptrR (Y₁ ⊗ Y₂) f = (ρ_ A).inv ≫ A ◁ (η_ Y₁ Y₁ᘁ ⊗≫ (Y₁ ◁ η_ Y₂ Y₂ᘁ) ▷ Y₁ᘁ ⊗≫
        𝟙 ((Y₁ ⊗ Y₂) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ))) ≫
        (A ◁ ((Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).inv) ≫ (α_ A (Y₁ ⊗ Y₂) _).inv ≫
        f ▷ _ ≫ (α_ B (Y₁ ⊗ Y₂) _).hom ≫ B ◁ ((Y₁ ⊗ Y₂) ◁ (rightDualTensorIso Y₁ Y₂).hom)) ≫
        B ◁ (𝟙 ((Y₁ ⊗ Y₂) ⊗ (Y₂ᘁ ⊗ Y₁ᘁ)) ⊗≫ Y₁ ◁ (capR Y₂ ▷ Y₁ᘁ) ⊗≫ capR Y₁) ≫
        (ρ_ B).hom := by
      rw [ptrR, coev_tensor_eq, capR_tensor_eq]
      simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
    _ = _ := by
      rw [h1]
      simp only [ptrR]
      monoidal

end AutoTQFT
