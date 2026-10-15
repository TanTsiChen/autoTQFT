import CentreRigid
import SphericalRealization

/-!
# The pivotal structure lifts to the Drinfeld centre

For a central object `(X, β)` of a pivotal rigid category, the pivotal isomorphism
`piv X : X ≅ Xᘁᘁ` commutes with the half-braidings of `X` and of its double right dual
(computed with `Center.rightDualObj`). Consequently the right partial trace of the
half-braiding (the twist) is an endomorphism in the centre.
-/

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure Center

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C]

omit [RigidCategory C] in
/-- Morphisms into the right partner of an exact pairing are detected by evaluation. -/
theorem eval_cancel {A Y Y' : C} [ExactPairing Y Y'] {g₁ g₂ : A ⟶ Y'}
    (h : g₁ ▷ Y ≫ ε_ Y Y' = g₂ ▷ Y ≫ ε_ Y Y') : g₁ = g₂ := by
  have key : ∀ g : A ⟶ Y', (tensorRightHomEquiv A Y Y' (𝟙_ C)).symm (g ≫ (λ_ Y').inv) =
      g ▷ Y ≫ ε_ Y Y' := by
    intro g
    simp only [tensorRightHomEquiv, Equiv.coe_fn_symm_mk]
    monoidal
  have := (tensorRightHomEquiv A Y Y' (𝟙_ C)).symm.injective (a₁ := g₁ ≫ (λ_ Y').inv)
    (a₂ := g₂ ≫ (λ_ Y').inv) (by rw [key, key, h])
  exact (cancel_mono _).1 this

variable {X : C} (h : HalfBraiding X)

/-- The half-braiding at a right dual is determined by the half-braiding. -/
theorem halfBraiding_rightDual_eval (V : C) :
    (h.β Vᘁ).inv ▷ V ≫ (α_ X Vᘁ V).hom ≫ X ◁ ε_ V Vᘁ =
      (α_ Vᘁ X V).hom ≫ Vᘁ ◁ (h.β V).hom ≫ (α_ Vᘁ V X).inv ≫ ε_ V Vᘁ ▷ X ≫
        (λ_ X).hom ≫ (ρ_ X).inv := by
  have hn := h.naturality (ε_ V Vᘁ)
  rw [HalfBraiding.unit, HalfBraiding.monoidal] at hn
  rw [← cancel_epi ((h.β Vᘁ).hom ▷ V), ← comp_whiskerRight_assoc, Iso.hom_inv_id,
    id_whiskerRight, Category.id_comp]
  have key : (h.β Vᘁ).hom ▷ V ≫ (α_ _ _ _).hom ≫ Vᘁ ◁ (h.β V).hom ≫ (α_ _ _ _).inv ≫
      ε_ V Vᘁ ▷ X = (α_ _ _ _).hom ≫ X ◁ ε_ V Vᘁ ≫ (ρ_ X).hom ≫ (λ_ X).inv := by
    rw [← cancel_epi (α_ _ _ _).inv]
    simpa using hn.symm
  slice_rhs 1 5 => rw [key]
  simp

/-- **Key identity**: the half-braiding of the right dual at `Vᘁ` is the conjugated right mate
of the half-braiding at `V`. -/
theorem rdBraid_rightDual (V : C) :
    rdBraid h (Vᘁ) = (rightDualTensorIso V X).inv ≫ (h.β V).homᘁ ≫
      (rightDualTensorIso X V).hom := by
  have R1 : (α_ Vᘁ X V).hom ≫ Vᘁ ◁ (h.β V).hom ≫ (α_ Vᘁ V X).inv ≫ ε_ V Vᘁ ▷ X ≫
      (λ_ X).hom = (h.β Vᘁ).inv ▷ V ≫ (α_ X Vᘁ V).hom ≫ X ◁ ε_ V Vᘁ ≫ (ρ_ X).hom := by
    have e := congrArg (· ≫ (ρ_ X).hom) (halfBraiding_rightDual_eval h V)
    simp only [Category.assoc, Iso.inv_hom_id, Category.comp_id] at e
    exact e.symm
  have F1 : ∀ A B : C, (rightDualTensorIso A B).hom ▷ (A ⊗ B) ≫ ε_ (A ⊗ B) (Bᘁ ⊗ Aᘁ) =
      ε_ (A ⊗ B) (A ⊗ B)ᘁ := fun A B =>
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  have F2 : ∀ A B : C, (rightDualTensorIso A B).inv ▷ (A ⊗ B) ≫ ε_ (A ⊗ B) (A ⊗ B)ᘁ =
      ε_ (A ⊗ B) (Bᘁ ⊗ Aᘁ) := fun A B => by
    rw [← F1, ← comp_whiskerRight_assoc, Iso.inv_hom_id, id_whiskerRight, Category.id_comp]
  apply eval_cancel (Y := X ⊗ V)
  have hR : ((rightDualTensorIso V X).inv ≫ (h.β V).homᘁ ≫ (rightDualTensorIso X V).hom) ▷
      (X ⊗ V) ≫ ε_ (X ⊗ V) (Vᘁ ⊗ Xᘁ) =
      (Xᘁ ⊗ Vᘁ) ◁ (h.β V).hom ≫ ε_ (V ⊗ X) (Xᘁ ⊗ Vᘁ) := by
    rw [comp_whiskerRight, comp_whiskerRight, Category.assoc, Category.assoc, F1,
      rightAdjointMate_comp_evaluation, ← whisker_exchange_assoc, F2]
  rw [hR, ExactPairing.tensor_evaluation, ExactPairing.tensor_evaluation, rdBraid_eq]
  let Bk : (Xᘁ : C) ⊗ ((Vᘁ : C) ⊗ X) ⟶ 𝟙_ C ⊗ (Vᘁ : C) :=
    (Xᘁ : C) ◁ (h.β Vᘁ).inv ⊗≫ ε_ X (Xᘁ : C) ▷ (Vᘁ : C)
  calc _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ (Vᘁ : C)) ◁ η_ X (Xᘁ : C) ▷ (X ⊗ V) ⊗≫
          (Bk ▷ ((Xᘁ : C) ⊗ X) ≫ (𝟙_ C ⊗ (Vᘁ : C)) ◁ ε_ X (Xᘁ : C)) ▷ V ⊗≫ ε_ V (Vᘁ : C) := by
        simp only [Bk]; monoidal
    _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ (Vᘁ : C)) ◁ η_ X (Xᘁ : C) ▷ (X ⊗ V) ⊗≫
          (((Xᘁ : C) ⊗ ((Vᘁ : C) ⊗ X)) ◁ ε_ X (Xᘁ : C) ≫ Bk ▷ 𝟙_ C) ▷ V ⊗≫
            ε_ V (Vᘁ : C) := by
        rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ (Vᘁ : C)) ◁ (η_ X (Xᘁ : C) ▷ X ⊗≫ X ◁ ε_ X (Xᘁ : C)) ▷ V ⊗≫
          Bk ▷ V ⊗≫ ε_ V (Vᘁ : C) := by
        monoidal
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β Vᘁ).inv ▷ V ⊗≫
          (ε_ X (Xᘁ : C) ▷ ((Vᘁ : C) ⊗ V) ≫ 𝟙_ C ◁ ε_ V (Vᘁ : C)) ⊗≫ 𝟙 (𝟙_ C) := by
        rw [ExactPairing.evaluation_coevaluation'']; simp only [Bk]; monoidal
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β Vᘁ).inv ▷ V ⊗≫
          (((Xᘁ : C) ⊗ X) ◁ ε_ V (Vᘁ : C) ≫ ε_ X (Xᘁ : C) ▷ 𝟙_ C) ⊗≫ 𝟙 (𝟙_ C) := by
        rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ ((h.β Vᘁ).inv ▷ V ≫ (α_ X (Vᘁ : C) V).hom ≫ X ◁ ε_ V (Vᘁ : C) ≫
          (ρ_ X).hom) ⊗≫ ε_ X (Xᘁ : C) := by monoidal
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ ((α_ (Vᘁ : C) X V).hom ≫ (Vᘁ : C) ◁ (h.β V).hom ≫
          (α_ (Vᘁ : C) V X).inv ≫ ε_ V (Vᘁ : C) ▷ X ≫ (λ_ X).hom) ⊗≫ ε_ X (Xᘁ : C) := by
        rw [R1]
    _ = _ := by monoidal

end AutoTQFT

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure Center

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C]
variable {X : C} (h : HalfBraiding X)

theorem rightDualObj_β_hom (W : C) : ((rightDualObj h).2.β W).hom = rdBraid h W := rfl

/-- The double-dual half-braiding at a double dual is the conjugated double mate. Stated for
any half-braiding `h₁` on `Xᘁ` whose components are `rdBraid h`. -/
theorem rdBraid_doubleDual (h₁ : HalfBraiding (Xᘁ : C)) (hh : ∀ W, (h₁.β W).hom = rdBraid h W)
    (U : C) :
    rdBraid h₁ ((Uᘁ : C)ᘁ : C) =
      (doubleDualTensorIso X U).hom ≫ rightAdjointMate (rightAdjointMate (h.β U).hom) ≫
        (doubleDualTensorIso U X).inv := by
  rw [rdBraid_rightDual, hh, rdBraid_rightDual, comp_rightAdjointMate, comp_rightAdjointMate]
  simp only [doubleDualTensorIso, Iso.trans_hom, Iso.trans_inv, Iso.symm_hom, Iso.symm_inv,
    rightMateIso, Category.assoc]

variable [PivotalStructure C]

/-- **The pivotal structure lifts to the centre**: `piv X` intertwines the half-braiding of
`X` with the half-braiding of the double right dual. -/
theorem piv_comm_rdBraid (h₁ : HalfBraiding (Xᘁ : C)) (hh : ∀ W, (h₁.β W).hom = rdBraid h W)
    (U : C) :
    (piv X).hom ▷ U ≫ rdBraid h₁ U = (h.β U).hom ≫ U ◁ (piv X).hom := by
  have nat := PivotalStructure.naturality (h.β U).hom
  rw [PivotalStructure.tensor, PivotalStructure.tensor] at nat
  have K' : ((piv X).hom ⊗ₘ (piv U).hom) ≫ rdBraid h₁ ((Uᘁ : C)ᘁ : C) =
      (h.β U).hom ≫ ((piv U).hom ⊗ₘ (piv X).hom) := by
    rw [rdBraid_doubleDual h h₁ hh]
    simp only [← Category.assoc]
    rw [← nat]
    simp
  rw [← cancel_mono ((piv U).hom ▷ _), Category.assoc, ← rdBraid_nat,
    ← Category.assoc, ← MonoidalCategory.tensorHom_def, K', Category.assoc,
    MonoidalCategory.tensorHom_def']

/-- The pivotal isomorphism as a morphism of the centre, into the double right dual. -/
noncomputable def pivCentre (Z : Center C) :
    Center.obj Z.2 ⟶ rightDualObj (rightDualObj Z.2).2 where
  f := (piv Z.1).hom
  comm U := piv_comm_rdBraid Z.2 (show HalfBraiding (Z.1ᘁ : C) from (rightDualObj Z.2).2)
    (fun _ => rfl) U

/-- The coevaluation of the right dual, as a morphism of the centre out of the unit. -/
noncomputable def coevCentre (Z : Center C) : 𝟙_ (Center C) ⟶ Z ⊗ rightDualObj Z.2 :=
  (rightDualPairing Z.2).coevaluation'

/-- The evaluation for the double right dual, as a morphism of the centre. -/
noncomputable def evCentre (Z : Center C) :
    rightDualObj (rightDualObj Z.2).2 ⊗ rightDualObj Z.2 ⟶ 𝟙_ (Center C) :=
  (rightDualPairing (rightDualObj Z.2).2).evaluation'

/-- The pivotal morphism with source `Z`. -/
noncomputable def pivCentre' (Z : Center C) : Z ⟶ rightDualObj (rightDualObj Z.2).2 :=
  pivCentre Z

/-- The twist, built from morphisms of the centre. -/
noncomputable def twistCentre (Z : Center C) : Z ⟶ Z :=
  (ρ_ Z).inv ≫ Z ◁ coevCentre Z ≫
    (α_ Z Z (rightDualObj Z.2)).inv ≫ (β_ Z Z).hom ▷ rightDualObj Z.2 ≫
    (α_ Z Z (rightDualObj Z.2)).hom ≫
    Z ◁ (pivCentre' Z ▷ rightDualObj Z.2 ≫ evCentre Z) ≫ (ρ_ Z).hom

theorem twistCentre_f (Z : Center C) :
    (twistCentre Z).f =
      (ρ_ Z.1).inv ≫ Z.1 ◁ η_ Z.1 Z.1ᘁ ≫ (α_ Z.1 Z.1 Z.1ᘁ).inv ≫ (Z.2.β Z.1).hom ▷ Z.1ᘁ ≫
        (α_ Z.1 Z.1 Z.1ᘁ).hom ≫ Z.1 ◁ ((piv Z.1).hom ▷ Z.1ᘁ ≫ ε_ Z.1ᘁ (Z.1ᘁ : C)ᘁ) ≫
        (ρ_ Z.1).hom := by
  have h1 : (coevCentre Z).f = η_ Z.1 Z.1ᘁ := rfl
  have h2 : (evCentre Z).f = ε_ Z.1ᘁ (Z.1ᘁ : C)ᘁ := rfl
  have h3 : (pivCentre' Z).f = (piv Z.1).hom := rfl
  simp only [twistCentre, Center.comp_f, Center.whiskerLeft_f, Center.whiskerRight_f,
    Center.associator_hom_f, Center.associator_inv_f, Center.rightUnitor_hom_f,
    Center.rightUnitor_inv_f, h1, h2, h3]
  rfl

end AutoTQFT
