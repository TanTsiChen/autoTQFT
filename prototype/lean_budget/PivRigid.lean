import PivCat

/-!
# The pivotalization is a spherical rigid monoidal linear category
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : FusionRealization R}

namespace PivCat

instance : MonoidalPreadditive E.PivCat where
  whiskerLeft_zero := by intros; ext; simp
  zero_whiskerRight := by intros; ext; simp
  whiskerLeft_add := by intros; ext; simp
  add_whiskerRight := by intros; ext; simp

instance : MonoidalLinear ℂ E.PivCat where
  whiskerLeft_smul := by intros; ext; simp
  smul_whiskerRight := by intros; ext; simp

/-! ### Duals -/

/-- The dual object: the right dual with the mate of the inverse balanced isomorphism. -/
abbrev dual (X : E.PivCat) : E.PivCat :=
  mkObjψ (X.Vᘁ) (rightMateIso (ψ X).symm) (balanced_dual _ (ψ_balanced X))

theorem ψ_dual (X : E.PivCat) : (ψ (dual X)).hom = (ψ X).invᘁ := ψ_mkObjψ _ _ _

theorem ψ_dual_inv (X : E.PivCat) : (ψ (dual X)).inv = (ψ X).homᘁ := by
  rw [← cancel_epi (ψ (dual X)).hom, Iso.hom_inv_id, ψ_dual, ← comp_rightAdjointMate,
    Iso.hom_inv_id, rightAdjointMate_id]

theorem coevR_comm (X : E.PivCat) :
    η_ X.V X.Vᘁ ≫ (ψ (X ⊗ dual X)).hom = (ψ (𝟙_ E.PivCat)).hom ≫ dd (η_ X.V X.Vᘁ) := by
  rw [ψ_tensor, ψ_dual, ψ_unit, ← ddt_coevaluation, MonoidalCategory.tensorHom_def]
  calc η_ X.V X.Vᘁ ≫ ((ψ X).hom ▷ X.Vᘁ ≫ (X.Vᘁ)ᘁ ◁ (ψ X).invᘁ) ≫
        (doubleDualTensorIso X.V X.Vᘁ).hom =
      (η_ X.V X.Vᘁ ≫ X.V ◁ (ψ X).invᘁ) ≫ (ψ X).hom ▷ ((X.Vᘁ)ᘁ)ᘁ ≫
        (doubleDualTensorIso X.V X.Vᘁ).hom := by
        rw [← whisker_exchange]; simp
    _ = _ := by
        rw [coevaluation_comp_rightAdjointMate]
        simp

theorem evR_comm (X : E.PivCat) :
    ε_ X.V X.Vᘁ ≫ (ψ (𝟙_ E.PivCat)).hom = (ψ (dual X ⊗ X)).hom ≫ dd (ε_ X.V X.Vᘁ) := by
  rw [ψ_tensor, ψ_dual, ψ_unit, Category.assoc, doubleDual_evaluation,
    MonoidalCategory.tensorHom_def', Category.assoc, rightAdjointMate_comp_evaluation_assoc,
    ← MonoidalCategory.whiskerLeft_comp_assoc, Iso.hom_inv_id,
    MonoidalCategory.whiskerLeft_id, Category.id_comp]

/-- The right exact pairing. -/
@[instance_reducible]
def exactR (X : E.PivCat) : ExactPairing X (dual X) where
  coevaluation' := mkHom (η_ X.V X.Vᘁ) (coevR_comm X)
  evaluation' := mkHom (ε_ X.V X.Vᘁ) (evR_comm X)
  coevaluation_evaluation' := by ext; simp
  evaluation_coevaluation' := by ext; simp

theorem coevL_comm (X : E.PivCat) :
    (η_ X.Vᘁ (X.Vᘁ)ᘁ ≫ X.Vᘁ ◁ (ψ X).inv) ≫ (ψ (dual X ⊗ X)).hom =
      (ψ (𝟙_ E.PivCat)).hom ≫ dd (η_ X.Vᘁ (X.Vᘁ)ᘁ ≫ X.Vᘁ ◁ (ψ X).inv) := by
  rw [ψ_tensor, ψ_dual, ψ_unit, E.dd_comp]
  show (η_ X.Vᘁ (X.Vᘁ)ᘁ ≫ X.Vᘁ ◁ (ψ X).inv) ≫ ((ψ X).invᘁ ⊗ₘ (ψ X).hom) ≫
      (doubleDualTensorIso X.Vᘁ X.V).hom = _
  calc (η_ X.Vᘁ (X.Vᘁ)ᘁ ≫ X.Vᘁ ◁ (ψ X).inv) ≫ ((ψ X).invᘁ ⊗ₘ (ψ X).hom) ≫
        (doubleDualTensorIso X.Vᘁ X.V).hom =
      (η_ X.Vᘁ (X.Vᘁ)ᘁ ≫ (ψ X).invᘁ ▷ (X.Vᘁ)ᘁ) ≫ (doubleDualTensorIso X.Vᘁ X.V).hom := by
        rw [MonoidalCategory.tensorHom_def']
        simp only [Category.assoc]
        rw [← MonoidalCategory.whiskerLeft_comp_assoc, Iso.inv_hom_id,
          MonoidalCategory.whiskerLeft_id, Category.id_comp]
    _ = (η_ ((X.Vᘁ)ᘁ)ᘁ (((X.Vᘁ)ᘁ)ᘁ)ᘁ ≫ ((X.Vᘁ)ᘁ)ᘁ ◁ dd (ψ X).inv) ≫
        (doubleDualTensorIso X.Vᘁ X.V).hom := by
        rw [← coevaluation_comp_rightAdjointMate]
    _ = η_ ((X.Vᘁ)ᘁ)ᘁ (((X.Vᘁ)ᘁ)ᘁ)ᘁ ≫ (doubleDualTensorIso X.Vᘁ (X.Vᘁ)ᘁ).hom ≫
        dd (X.Vᘁ ◁ (ψ X).inv) := by
        rw [Category.assoc, ddt_natural_right]
    _ = _ := by
        rw [← Category.assoc, ddt_coevaluation, Category.assoc]

theorem evL_comm (X : E.PivCat) :
    ((ψ X).hom ▷ X.Vᘁ ≫ ε_ X.Vᘁ (X.Vᘁ)ᘁ) ≫ (ψ (𝟙_ E.PivCat)).hom =
      (ψ (X ⊗ dual X)).hom ≫ dd ((ψ X).hom ▷ X.Vᘁ ≫ ε_ X.Vᘁ (X.Vᘁ)ᘁ) := by
  rw [ψ_tensor, ψ_dual, ψ_unit, E.dd_comp]
  show _ = (((ψ X).hom ⊗ₘ (ψ X).invᘁ) ≫ (doubleDualTensorIso X.V X.Vᘁ).hom) ≫
      dd ((ψ X).hom ▷ X.Vᘁ) ≫ dd (ε_ X.Vᘁ (X.Vᘁ)ᘁ)
  calc ((ψ X).hom ▷ X.Vᘁ ≫ ε_ X.Vᘁ (X.Vᘁ)ᘁ) ≫ (doubleDualUnitIso (C := E.C)).hom =
      ((ψ X).hom ⊗ₘ (ψ X).invᘁ) ≫ dd (ψ X).hom ▷ ((X.Vᘁ)ᘁ)ᘁ ≫
        ε_ ((X.Vᘁ)ᘁ)ᘁ (((X.Vᘁ)ᘁ)ᘁ)ᘁ ≫ (doubleDualUnitIso (C := E.C)).hom := by
        rw [MonoidalCategory.tensorHom_def]
        simp only [Category.assoc]
        rw [rightAdjointMate_comp_evaluation_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
          ← comp_rightAdjointMate, Iso.hom_inv_id, rightAdjointMate_id,
          MonoidalCategory.whiskerLeft_id, Category.id_comp]
    _ = ((ψ X).hom ⊗ₘ (ψ X).invᘁ) ≫ dd (ψ X).hom ▷ ((X.Vᘁ)ᘁ)ᘁ ≫
        (doubleDualTensorIso (X.Vᘁ)ᘁ X.Vᘁ).hom ≫ dd (ε_ X.Vᘁ (X.Vᘁ)ᘁ) := by
        rw [doubleDual_evaluation]
    _ = _ := by
        rw [reassoc_of% (ddt_natural_left (ψ X).hom X.Vᘁ)]
        simp only [Category.assoc]

/-- The left exact pairing. -/
@[instance_reducible]
def exactL (X : E.PivCat) : ExactPairing (dual X) X where
  coevaluation' := mkHom (η_ X.Vᘁ (X.Vᘁ)ᘁ ≫ X.Vᘁ ◁ (ψ X).inv) (coevL_comm X)
  evaluation' := mkHom ((ψ X).hom ▷ X.Vᘁ ≫ ε_ X.Vᘁ (X.Vᘁ)ᘁ) (evL_comm X)
  coevaluation_evaluation' := by
    ext
    simp only [comp_hom, whiskerLeft_hom, whiskerRight_hom, associator_inv_hom,
      rightUnitor_hom_hom, leftUnitor_inv_hom, mkHom_hom]
    exact @ExactPairing.coevaluation_evaluation E.C _ _ X.Vᘁ X.V
      (exactPairingCongrRight (ψ X))
  evaluation_coevaluation' := by ext; simp

instance : RigidCategory E.PivCat where
  rightDual X := { rightDual := dual X, exact := exactR X }
  leftDual X := { leftDual := dual X, exact := exactL X }

/-! ### Pivotal and spherical structure -/

@[simp] theorem coev_hm (X : E.PivCat) : hm (η_ X Xᘁ) = η_ X.V X.Vᘁ := rfl

@[simp] theorem ev_hm (X : E.PivCat) : hm (ε_ X Xᘁ) = ε_ X.V X.Vᘁ := rfl

theorem mate_hm {X Y : E.PivCat} (f : X ⟶ Y) : hm (fᘁ) = (hm f)ᘁ := by
  simp only [rightAdjointMate, comp_hom, whiskerLeft_hom, whiskerRight_hom,
    rightUnitor_inv_hom, associator_inv_hom, leftUnitor_hom_hom, coev_hm, ev_hm]
  rfl

theorem coev_tensor_hm (X Y : E.PivCat) :
    hm (η_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ)) = η_ (X.V ⊗ Y.V) (Y.Vᘁ ⊗ X.Vᘁ) := by
  have e1 : η_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ) = η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 _ := rfl
  have e2 : η_ (X.V ⊗ Y.V) (Y.Vᘁ ⊗ X.Vᘁ) =
      η_ X.V X.Vᘁ ⊗≫ (X.V ◁ η_ Y.V Y.Vᘁ) ▷ X.Vᘁ ⊗≫ 𝟙 _ := rfl
  rw [e1, e2]
  simp [monoidalComp]
  rfl

theorem rdt_hm (X Y : E.PivCat) :
    hm (rightDualTensorIso X Y).hom = (rightDualTensorIso X.V Y.V).hom := by
  simp only [rightDualTensorIso, rightDualIso, rightAdjointMate]
  simp [coev_tensor_hm]
  rfl

theorem inv_hm_of_hm {A B : E.PivCat} (e : A ≅ B) (f : A.V ≅ B.V) (hf : hm e.hom = f.hom) :
    hm e.inv = f.inv := by
  have h1 : hm e.hom ≫ hm e.inv = 𝟙 _ := by rw [← comp_hom, e.hom_inv_id]; rfl
  rw [hf] at h1
  calc hm e.inv = f.inv ≫ (f.hom ≫ hm e.inv) := by simp
    _ = f.inv := by rw [h1]; simp

theorem rdu_hm :
    hm (rightDualUnitIso (C := E.PivCat)).hom = (rightDualUnitIso (C := E.C)).hom := by
  simp only [rightDualUnitIso, rightDualIso, rightAdjointMate]
  have e1 : η_ (𝟙_ E.PivCat) (𝟙_ E.PivCat) = (ρ_ _).inv := rfl
  have e2 : η_ (𝟙_ E.C) (𝟙_ E.C) = (ρ_ _).inv := rfl
  simp [e1, e2]
  rfl

theorem ddt_hm (X Y : E.PivCat) :
    hm (doubleDualTensorIso X Y).hom = (doubleDualTensorIso X.V Y.V).hom := by
  simp only [doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso, comp_hom, mate_hm,
    rdt_hm]
  rw [inv_hm_of_hm _ _ (rdt_hm _ _)]
  rfl

theorem ddu_hm :
    hm (doubleDualUnitIso (C := E.PivCat)).hom = (doubleDualUnitIso (C := E.C)).hom := by
  simp only [doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom, rightMateIso, comp_hom, mate_hm,
    rdu_hm]
  rw [inv_hm_of_hm _ _ rdu_hm]

theorem piv_comm (X : E.PivCat) :
    (ψ X).hom ≫ (ψ (dual (dual X))).hom = (ψ X).hom ≫ dd (ψ X).hom := by
  rw [ψ_dual, ψ_dual_inv]

instance : PivotalStructure E.PivCat where
  piv X := mkIso (ψ X) (piv_comm X)
  naturality {X Y} f := by
    ext
    simp only [comp_hom, mkIso_hom_hom, mate_hm]
    exact hom_comm f
  tensor X Y := by
    ext
    simp only [comp_hom, mkIso_hom_hom, tensorHom_hom, ddt_hm]
    exact ψ_tensor X Y
  unit := by
    ext
    simp only [mkIso_hom_hom, ddu_hm]
    exact ψ_unit

theorem trR_hm {X : E.PivCat} (f : X ⟶ X) : hm (trR f) = trRψ (ψ X).hom (hm f) := by
  simp only [trR, trRψ, comp_hom, whiskerRight_hom, coev_hm]
  rfl

theorem trL_hm {X : E.PivCat} (f : X ⟶ X) : hm (trL f) = trLψ (ψ X).inv (hm f) := by
  simp only [trL, trLψ, comp_hom, whiskerLeft_hom, ev_hm]
  rfl

instance : SphericalStructure E.PivCat where
  trace_eq X f := by
    ext
    rw [trR_hm, trL_hm]
    exact ψ_balanced X (hm f)

end PivCat

end FusionRealization

end AutoTQFT
