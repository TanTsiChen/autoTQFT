import PivMu

/-!
# Balanced isomorphisms with the double dual

For an isomorphism `ψ : X ≅ Xᘁᘁ` in a rigid monoidal category we define the right and left
traces `trRψ`, `trLψ` (the formulas of `trR`, `trL` with `ψ` in place of a pivotal structure)
and call `ψ` *balanced* if they agree on every endomorphism. Balanced isomorphisms are closed
under tensor products (with the comparison `doubleDualTensorIso`) and under right duals.
-/

noncomputable section

universe v u

namespace AutoTQFT

open CategoryTheory MonoidalCategory

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C]

/-- Right trace with respect to a map `ψ : X ⟶ Xᘁᘁ`. -/
def trRψ {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (f : X ⟶ X) : 𝟙_ C ⟶ 𝟙_ C :=
  η_ X Xᘁ ≫ f ▷ Xᘁ ≫ ψ ▷ Xᘁ ≫ ε_ Xᘁ (Xᘁ)ᘁ

/-- Left trace with respect to a map `ψi : Xᘁᘁ ⟶ X`. -/
def trLψ {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) (f : X ⟶ X) : 𝟙_ C ⟶ 𝟙_ C :=
  η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ ψi ≫ Xᘁ ◁ f ≫ ε_ X Xᘁ

/-- An isomorphism with the double dual is balanced if its two traces agree. -/
def Balanced {X : C} (ψ : X ≅ (Xᘁ)ᘁ) : Prop := ∀ f : X ⟶ X, trRψ ψ.hom f = trLψ ψ.inv f

/-- Right partial trace over `Y` with respect to `ψ : Y ⟶ Yᘁᘁ`. -/
def ptrRψ {A B Y : C} (ψ : Y ⟶ (Yᘁ)ᘁ) (f : A ⊗ Y ⟶ B ⊗ Y) : A ⟶ B :=
  (ρ_ A).inv ≫ A ◁ η_ Y Yᘁ ≫ (α_ A Y Yᘁ).inv ≫ f ▷ Yᘁ ≫ (α_ B Y Yᘁ).hom ≫
    B ◁ (ψ ▷ Yᘁ ≫ ε_ Yᘁ (Yᘁ)ᘁ) ≫ (ρ_ B).hom

/-- Left partial trace over `Y` with respect to `ψi : Yᘁᘁ ⟶ Y`. -/
def ptrLψ {A B Y : C} (ψi : (Yᘁ)ᘁ ⟶ Y) (f : Y ⊗ A ⟶ Y ⊗ B) : A ⟶ B :=
  (λ_ A).inv ≫ (η_ Yᘁ (Yᘁ)ᘁ ≫ Yᘁ ◁ ψi) ▷ A ≫ (α_ Yᘁ Y A).hom ≫ Yᘁ ◁ f ≫
    (α_ Yᘁ Y B).inv ≫ ε_ Y Yᘁ ▷ B ≫ (λ_ B).hom

/-- The right trace of an endomorphism of a tensor product is the trace of its partial trace. -/
theorem trRψ_tensor {X Y : C} (ψX : X ⟶ (Xᘁ)ᘁ) (ψY : Y ⟶ (Yᘁ)ᘁ) (f : X ⊗ Y ⟶ X ⊗ Y) :
    trRψ ((ψX ⊗ₘ ψY) ≫ (doubleDualTensorIso X Y).hom) f = trRψ ψX (ptrRψ ψY f) := by
  have hc : η_ (X ⊗ Y) (X ⊗ Y)ᘁ ≫ (X ⊗ Y) ◁ (rightDualTensorIso X Y).hom =
      η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 ((X ⊗ Y) ⊗ (Yᘁ ⊗ Xᘁ)) :=
    coevaluation_rightDualIso HasRightDual.exact ExactPairing.tensor
  have he : (rightDualTensorIso (Yᘁ) (Xᘁ)).hom ▷ (Yᘁ ⊗ Xᘁ) ≫
      (𝟙 (((Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ) ⊗ (Yᘁ ⊗ Xᘁ)) ⊗≫
        (Xᘁ : C)ᘁ ◁ (ε_ Yᘁ (Yᘁ : C)ᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) =
      ε_ (Yᘁ ⊗ Xᘁ) ((Yᘁ ⊗ Xᘁ)ᘁ) :=
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  calc
    trRψ ((ψX ⊗ₘ ψY) ≫ (doubleDualTensorIso X Y).hom) f =
        η_ (X ⊗ Y) (X ⊗ Y)ᘁ ≫ f ▷ (X ⊗ Y)ᘁ ≫
        (ψX ⊗ₘ ψY) ▷ (X ⊗ Y)ᘁ ≫
        (rightDualTensorIso (Yᘁ) (Xᘁ)).inv ▷ (X ⊗ Y)ᘁ ≫
        ((Yᘁ ⊗ Xᘁ)ᘁ) ◁ (rightDualTensorIso X Y).hom ≫
        ε_ (Yᘁ ⊗ Xᘁ) ((Yᘁ ⊗ Xᘁ)ᘁ) := by
      simp only [trRψ, doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
        comp_whiskerRight, Category.assoc, rightAdjointMate_comp_evaluation]
    _ = (η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 ((X ⊗ Y) ⊗ (Yᘁ ⊗ Xᘁ))) ≫ f ▷ (Yᘁ ⊗ Xᘁ) ≫
        (ψX ⊗ₘ ψY) ▷ (Yᘁ ⊗ Xᘁ) ≫
        (𝟙 (((Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ) ⊗ (Yᘁ ⊗ Xᘁ)) ⊗≫
          (Xᘁ : C)ᘁ ◁ (ε_ Yᘁ (Yᘁ : C)ᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) := by
      rw [← whisker_exchange_assoc, ← whisker_exchange_assoc, ← whisker_exchange_assoc,
        ← Category.assoc, hc, he.symm]
      simp only [inv_hom_whiskerRight_assoc]
    _ = η_ X Xᘁ ⊗≫ ((X ◁ η_ Y Yᘁ ⊗≫ f ▷ Yᘁ ⊗≫ (X ◁ (ψY ▷ Yᘁ))) ▷ Xᘁ) ⊗≫
        (ψX ▷ ((Yᘁ : C)ᘁ ⊗ Yᘁ) ≫
          (Xᘁ : C)ᘁ ◁ ε_ Yᘁ (Yᘁ : C)ᘁ) ▷ Xᘁ ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [MonoidalCategory.tensorHom_def']
      monoidal
    _ = η_ X Xᘁ ⊗≫ ((X ◁ η_ Y Yᘁ ⊗≫ f ▷ Yᘁ ⊗≫ (X ◁ (ψY ▷ Yᘁ))) ▷ Xᘁ) ⊗≫
        (X ◁ ε_ Yᘁ (Yᘁ : C)ᘁ ≫ ψX ▷ (𝟙_ C)) ▷ Xᘁ ⊗≫
          ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [← whisker_exchange]
    _ = trRψ ψX (ptrRψ ψY f) := by
      simp only [trRψ, ptrRψ]
      monoidal

theorem ddt_inv_eq (X Y : C) :
    (doubleDualTensorIso X Y).inv =
      pmate ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) ((X ⊗ Y)ᘁ)ᘁ (rightDualTensorIso X Y).inv := by
  rw [← cancel_epi (doubleDualTensorIso X Y).hom, Iso.hom_inv_id, ddt_hom_eq, pmate_comp',
    Iso.inv_hom_id, pmate_id]

/-- The left trace of an endomorphism of a tensor product is the trace of its partial trace. -/
theorem trLψ_tensor {X Y : C} (ψXi : (Xᘁ)ᘁ ⟶ X) (ψYi : (Yᘁ)ᘁ ⟶ Y) (f : X ⊗ Y ⟶ X ⊗ Y) :
    trLψ ((doubleDualTensorIso X Y).inv ≫ (ψXi ⊗ₘ ψYi)) f = trLψ ψYi (ptrLψ ψXi f) := by
  have hc : η_ (X ⊗ Y)ᘁ ((X ⊗ Y)ᘁ)ᘁ ≫ (X ⊗ Y)ᘁ ◁ (doubleDualTensorIso X Y).inv =
      η_ (Yᘁ ⊗ Xᘁ) ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) ≫ (rightDualTensorIso X Y).inv ▷ ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) := by
    rw [ddt_inv_eq]; exact coev_pmate _
  have he : (rightDualTensorIso X Y).hom ▷ (X ⊗ Y) ≫ ε_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ) =
      ε_ (X ⊗ Y) (X ⊗ Y)ᘁ :=
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  calc
    trLψ ((doubleDualTensorIso X Y).inv ≫ (ψXi ⊗ₘ ψYi)) f =
        η_ (Yᘁ ⊗ Xᘁ) ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) ≫ (rightDualTensorIso X Y).inv ▷ ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) ≫
          (X ⊗ Y)ᘁ ◁ (ψXi ⊗ₘ ψYi) ≫ (X ⊗ Y)ᘁ ◁ f ≫
          (rightDualTensorIso X Y).hom ▷ (X ⊗ Y) ≫ ε_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ) := by
      rw [he, ← reassoc_of% hc]
      simp only [trLψ, MonoidalCategory.whiskerLeft_comp, Category.assoc]
    _ = η_ (Yᘁ ⊗ Xᘁ) ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) ≫ (Yᘁ ⊗ Xᘁ) ◁ (ψXi ⊗ₘ ψYi) ≫ (Yᘁ ⊗ Xᘁ) ◁ f ≫
          ε_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ) := by
      rw [whisker_exchange_assoc, whisker_exchange_assoc, inv_hom_whiskerRight_assoc]
    _ = η_ Yᘁ (Yᘁ)ᘁ ⊗≫ Yᘁ ◁ (η_ Xᘁ (Xᘁ)ᘁ ▷ (Yᘁ)ᘁ ≫ (Xᘁ ⊗ (Xᘁ)ᘁ) ◁ ψYi) ⊗≫
          Yᘁ ◁ ((Xᘁ ◁ ψXi) ▷ Y) ⊗≫ (Yᘁ ⊗ Xᘁ) ◁ f ⊗≫ Yᘁ ◁ (ε_ X Xᘁ ▷ Y) ⊗≫ ε_ Y Yᘁ := by
      rw [ExactPairing.tensor_coevaluation, ExactPairing.tensor_evaluation,
        MonoidalCategory.tensorHom_def']
      monoidal
    _ = η_ Yᘁ (Yᘁ)ᘁ ⊗≫ Yᘁ ◁ ((𝟙_ C) ◁ ψYi ≫ η_ Xᘁ (Xᘁ)ᘁ ▷ Y) ⊗≫
          Yᘁ ◁ ((Xᘁ ◁ ψXi) ▷ Y) ⊗≫ (Yᘁ ⊗ Xᘁ) ◁ f ⊗≫ Yᘁ ◁ (ε_ X Xᘁ ▷ Y) ⊗≫ ε_ Y Yᘁ := by
      rw [← whisker_exchange]
    _ = trLψ ψYi (ptrLψ ψXi f) := by
      simp only [trLψ, ptrLψ]
      monoidal

/-- Mixed partial traces commute. -/
theorem trLψ_ptrRψ {X Y : C} (ψXi : (Xᘁ)ᘁ ⟶ X) (ψY : Y ⟶ (Yᘁ)ᘁ) (f : X ⊗ Y ⟶ X ⊗ Y) :
    trLψ ψXi (ptrRψ ψY f) = trRψ ψY (ptrLψ ψXi f) := by
  have h1 : trLψ ψXi (ptrRψ ψY f) =
      𝟙 (𝟙_ C) ⊗≫ ((η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ ψXi) ⊗ₘ η_ Y Yᘁ) ⊗≫ Xᘁ ◁ f ▷ Yᘁ ⊗≫
        (ε_ X Xᘁ ⊗ₘ (ψY ▷ Yᘁ ≫ ε_ Yᘁ (Yᘁ)ᘁ)) ⊗≫ 𝟙 (𝟙_ C) := by
    rw [MonoidalCategory.tensorHom_def (η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ ψXi) (η_ Y Yᘁ),
      MonoidalCategory.tensorHom_def' (ε_ X Xᘁ) (ψY ▷ Yᘁ ≫ ε_ Yᘁ (Yᘁ)ᘁ)]
    simp only [trLψ, ptrRψ]
    monoidal
  have h2 : trRψ ψY (ptrLψ ψXi f) =
      𝟙 (𝟙_ C) ⊗≫ ((η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ ψXi) ⊗ₘ η_ Y Yᘁ) ⊗≫ Xᘁ ◁ f ▷ Yᘁ ⊗≫
        (ε_ X Xᘁ ⊗ₘ (ψY ▷ Yᘁ ≫ ε_ Yᘁ (Yᘁ)ᘁ)) ⊗≫ 𝟙 (𝟙_ C) := by
    rw [MonoidalCategory.tensorHom_def' (η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ ψXi) (η_ Y Yᘁ),
      MonoidalCategory.tensorHom_def (ε_ X Xᘁ) (ψY ▷ Yᘁ ≫ ε_ Yᘁ (Yᘁ)ᘁ)]
    simp only [trRψ, ptrLψ]
    monoidal
  rw [h1, h2]

/-- **Balanced isomorphisms are closed under tensor products.** -/
theorem balanced_tensor {X Y : C} (ψX : X ≅ (Xᘁ)ᘁ) (ψY : Y ≅ (Yᘁ)ᘁ) (hX : Balanced ψX)
    (hY : Balanced ψY) : Balanced ((ψX ⊗ᵢ ψY) ≪≫ doubleDualTensorIso X Y) := by
  intro f
  simp only [Iso.trans_hom, Iso.trans_inv, tensorIso_hom, tensorIso_inv]
  rw [trRψ_tensor, hX, trLψ_ptrRψ, hY, trLψ_tensor]

/-- The left trace is the right trace of the mates. -/
theorem trLψ_eq_trRψ_mate {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) (f : X ⟶ X) :
    trLψ ψi f = trRψ (ψiᘁ) (fᘁ) := by
  simp only [trLψ, trRψ]
  rw [← comp_whiskerRight_assoc, ← comp_rightAdjointMate, rightAdjointMate_comp_evaluation,
    MonoidalCategory.whiskerLeft_comp_assoc]

/-- The right trace is the left trace of the mates. -/
theorem trRψ_eq_trLψ_mate {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (f : X ⟶ X) :
    trRψ ψ f = trLψ (ψᘁ) (fᘁ) := by
  simp only [trLψ, trRψ]
  rw [← MonoidalCategory.whiskerLeft_comp_assoc, ← comp_rightAdjointMate,
    coevaluation_comp_rightAdjointMate_assoc, comp_whiskerRight_assoc]

/-- Every map between right duals is a mate. -/
theorem exists_rightAdjointMate {X Y : C} (g : Yᘁ ⟶ Xᘁ) : ∃ f : X ⟶ Y, fᘁ = g := by
  refine ⟨(tensorLeftHomEquiv X Y Yᘁ (𝟙_ C)
    ((tensorRightHomEquiv Yᘁ X Xᘁ (𝟙_ C)).symm (g ≫ (λ_ Xᘁ).inv))) ≫ (ρ_ Y).hom, ?_⟩
  have key : ∀ f : X ⟶ Y, (tensorRightHomEquiv Yᘁ X Xᘁ (𝟙_ C)).symm (fᘁ ≫ (λ_ Xᘁ).inv) =
      Yᘁ ◁ f ≫ ε_ Y Yᘁ := by
    intro f
    rw [Equiv.symm_apply_eq, tensorRightHomEquiv_whiskerLeft_comp_evaluation]
  obtain ⟨h, hh⟩ : ∃ h : Yᘁ ⊗ X ⟶ 𝟙_ C,
      h = (tensorRightHomEquiv Yᘁ X Xᘁ (𝟙_ C)).symm (g ≫ (λ_ Xᘁ).inv) := ⟨_, rfl⟩
  rw [← hh]
  have hg : g = (tensorRightHomEquiv Yᘁ X Xᘁ (𝟙_ C) h) ≫ (λ_ Xᘁ).hom := by
    rw [hh]; simp
  set f : X ⟶ Y := (tensorLeftHomEquiv X Y Yᘁ (𝟙_ C) h) ≫ (ρ_ Y).hom with hf
  have hfh : Yᘁ ◁ f ≫ ε_ Y Yᘁ = h := by
    have : (tensorLeftHomEquiv X Y Yᘁ (𝟙_ C)).symm (f ≫ (ρ_ Y).inv) = h := by
      rw [hf]; simp
    rw [← this]
    simp only [tensorLeftHomEquiv, Equiv.coe_fn_symm_mk]
    monoidal
  rw [hg, ← hfh, ← key, Equiv.apply_symm_apply]
  simp

/-- **Balanced isomorphisms are closed under right duals.** -/
theorem balanced_dual {X : C} (ψ : X ≅ (Xᘁ)ᘁ) (h : Balanced ψ) :
    Balanced (rightMateIso ψ.symm) := by
  intro g
  obtain ⟨f, rfl⟩ := exists_rightAdjointMate g
  simp only [rightMateIso, Iso.symm_hom, Iso.symm_inv]
  rw [← trLψ_eq_trRψ_mate, ← h f, trRψ_eq_trLψ_mate]

/-- Cyclicity of the right trace for maps compatible with the chosen isomorphisms. -/
theorem trRψ_comp {X Y : C} (ψX : X ⟶ (Xᘁ)ᘁ) (ψY : Y ⟶ (Yᘁ)ᘁ) (f : X ⟶ Y) (g : Y ⟶ X)
    (hg : g ≫ ψX = ψY ≫ dd g) : trRψ ψX (f ≫ g) = trRψ ψY (g ≫ f) := by
  calc
    trRψ ψX (f ≫ g) = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ (g ≫ ψX) ▷ Xᘁ ≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
      simp [trRψ]
    _ = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ ψY ▷ Xᘁ ≫ rightAdjointMate (gᘁ) ▷ Xᘁ ≫
        ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [hg]
      simp only [comp_whiskerRight, Category.assoc]
    _ = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ ψY ▷ Xᘁ ≫ (Yᘁ : C)ᘁ ◁ gᘁ ≫
        ε_ Yᘁ (Yᘁ : C)ᘁ := by rw [rightAdjointMate_comp_evaluation]
    _ = η_ X Xᘁ ≫ X ◁ gᘁ ≫ f ▷ Yᘁ ≫ ψY ▷ Yᘁ ≫
        ε_ Yᘁ (Yᘁ : C)ᘁ := by
      rw [← whisker_exchange_assoc, ← whisker_exchange_assoc]
    _ = trRψ ψY (g ≫ f) := by
      rw [coevaluation_comp_rightAdjointMate_assoc]
      simp [trRψ]

/-- Cyclicity of the left trace for maps compatible with the chosen isomorphisms. -/
theorem trLψ_comp {X Y : C} (ψXi : (Xᘁ)ᘁ ⟶ X) (ψYi : (Yᘁ)ᘁ ⟶ Y) (f : X ⟶ Y) (g : Y ⟶ X)
    (hg : dd g ≫ ψXi = ψYi ≫ g) : trLψ ψXi (f ≫ g) = trLψ ψYi (g ≫ f) := by
  calc
    trLψ ψXi (f ≫ g) = η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ (ψXi ≫ f) ≫ Xᘁ ◁ g ≫ ε_ X Xᘁ := by
      simp [trLψ]
    _ = η_ Xᘁ (Xᘁ)ᘁ ≫ Xᘁ ◁ (ψXi ≫ f) ≫ gᘁ ▷ Y ≫ ε_ Y Yᘁ := by
      rw [rightAdjointMate_comp_evaluation]
    _ = (η_ Xᘁ (Xᘁ)ᘁ ≫ gᘁ ▷ (Xᘁ)ᘁ) ≫ Yᘁ ◁ (ψXi ≫ f) ≫ ε_ Y Yᘁ := by
      rw [whisker_exchange_assoc, Category.assoc]
    _ = η_ Yᘁ (Yᘁ)ᘁ ≫ Yᘁ ◁ (dd g ≫ ψXi ≫ f) ≫ ε_ Y Yᘁ := by
      rw [← coevaluation_comp_rightAdjointMate]
      simp [dd]
    _ = trLψ ψYi (g ≫ f) := by
      rw [reassoc_of% hg]
      simp [trLψ]

/-- The unit comparison has right trace one on the identity. -/
theorem trRψ_ddu_id : trRψ (doubleDualUnitIso (C := C)).hom (𝟙 (𝟙_ C)) = 𝟙 (𝟙_ C) := by
  have hc : η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁ (rightDualUnitIso (C := C)).hom =
      (ρ_ (𝟙_ C)).inv :=
    coevaluation_rightDualIso HasRightDual.exact exactPairingUnit
  have he : (rightDualUnitIso (C := C)).hom ▷ (𝟙_ C) ≫ (ρ_ (𝟙_ C)).hom =
      ε_ (𝟙_ C) (𝟙_ C)ᘁ :=
    rightDualIso_evaluation HasRightDual.exact exactPairingUnit
  simp only [trRψ, id_whiskerRight, Category.id_comp,
    doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
    comp_whiskerRight, Category.assoc]
  rw [rightAdjointMate_comp_evaluation, ← whisker_exchange_assoc,
    ← Category.assoc, hc, he.symm]
  simp

/-- The unit comparison has left trace one on the identity. -/
theorem trLψ_ddu_id : trLψ (doubleDualUnitIso (C := C)).inv (𝟙 (𝟙_ C)) = 𝟙 (𝟙_ C) := by
  have hc : η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁ (rightDualUnitIso (C := C)).hom =
      (ρ_ (𝟙_ C)).inv :=
    coevaluation_rightDualIso HasRightDual.exact exactPairingUnit
  have he : (rightDualUnitIso (C := C)).hom ▷ (𝟙_ C) ≫ (ρ_ (𝟙_ C)).hom =
      ε_ (𝟙_ C) (𝟙_ C)ᘁ :=
    rightDualIso_evaluation HasRightDual.exact exactPairingUnit
  simp only [trLψ, MonoidalCategory.whiskerLeft_id,
    doubleDualUnitIso, Iso.trans_inv, Iso.symm_inv, rightMateIso,
    MonoidalCategory.whiskerLeft_comp, Category.assoc]
  rw [coevaluation_comp_rightAdjointMate_assoc, Category.id_comp, ← whisker_exchange_assoc,
    reassoc_of% hc, ← he]
  simp

section Linear

variable [Preadditive C] [MonoidalPreadditive C]

theorem trRψ_add {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (f g : X ⟶ X) :
    trRψ ψ (f + g) = trRψ ψ f + trRψ ψ g := by
  simp [trRψ, Preadditive.add_comp, Preadditive.comp_add]

theorem trLψ_add {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) (f g : X ⟶ X) :
    trLψ ψi (f + g) = trLψ ψi f + trLψ ψi g := by
  simp [trLψ, Preadditive.add_comp, Preadditive.comp_add]

theorem trRψ_zero {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) : trRψ ψ (0 : X ⟶ X) = 0 := by
  simp [trRψ]

theorem trLψ_zero {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) : trLψ ψi (0 : X ⟶ X) = 0 := by
  simp [trLψ]

theorem trRψ_sum {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) {J : Type*} (s : Finset J) (f : J → (X ⟶ X)) :
    trRψ ψ (∑ j ∈ s, f j) = ∑ j ∈ s, trRψ ψ (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [trRψ_zero]
  | insert a s ha ih => rw [Finset.sum_insert ha, trRψ_add, ih, Finset.sum_insert ha]

theorem trLψ_sum {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) {J : Type*} (s : Finset J) (f : J → (X ⟶ X)) :
    trLψ ψi (∑ j ∈ s, f j) = ∑ j ∈ s, trLψ ψi (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [trLψ_zero]
  | insert a s ha ih => rw [Finset.sum_insert ha, trLψ_add, ih, Finset.sum_insert ha]

theorem trRψ_neg {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (f : X ⟶ X) : trRψ ψ (-f) = -trRψ ψ f := by
  rw [eq_neg_iff_add_eq_zero, ← trRψ_add, neg_add_cancel, trRψ_zero]

theorem trRψ_sub {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (f g : X ⟶ X) :
    trRψ ψ (f - g) = trRψ ψ f - trRψ ψ g := by
  rw [sub_eq_add_neg, trRψ_add, trRψ_neg, ← sub_eq_add_neg]

variable [Linear ℂ C] [MonoidalLinear ℂ C]

theorem trRψ_smul {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (z : ℂ) (f : X ⟶ X) :
    trRψ ψ (z • f) = z • trRψ ψ f := by
  simp [trRψ]

theorem trLψ_smul {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) (z : ℂ) (f : X ⟶ X) :
    trLψ ψi (z • f) = z • trLψ ψi f := by
  simp [trLψ]

theorem trRψ_smul_left {X : C} (ψ : X ⟶ (Xᘁ)ᘁ) (z : ℂ) (f : X ⟶ X) :
    trRψ (z • ψ) f = z • trRψ ψ f := by
  simp [trRψ]

theorem trLψ_smul_left {X : C} (ψi : (Xᘁ)ᘁ ⟶ X) (z : ℂ) (f : X ⟶ X) :
    trLψ (z • ψi) f = z • trLψ ψi f := by
  simp [trLψ]

end Linear

end AutoTQFT
