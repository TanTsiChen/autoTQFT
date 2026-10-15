import Pivotal
import CentreMate
import SphericalRealization

/-!
# Coherence of the double-dual tensor comparison

For a rigid monoidal category, the comparison `μ = doubleDualTensorIso X Y :
Xᘁᘁ ⊗ Yᘁᘁ ≅ (X ⊗ Y)ᘁᘁ` is natural, associative and unital (with `doubleDualUnitIso`), and
it carries (co)evaluations to double mates of (co)evaluations. All proofs express the maps
as mates with respect to suitable exact pairings (`pmate`).
-/

noncomputable section

universe v u

namespace AutoTQFT

open CategoryTheory MonoidalCategory

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C]

/-- The double right mate. -/
abbrev dd {X Y : C} (f : X ⟶ Y) : (Xᘁ : C)ᘁ ⟶ (Yᘁ : C)ᘁ := rightAdjointMate (rightAdjointMate f)

theorem mate_eq_pmate {X Y : C} (f : X ⟶ Y) : fᘁ = pmate Xᘁ Yᘁ f := rfl

theorem rdt_hom_eq (X Y : C) :
    (rightDualTensorIso X Y).hom = pmate (Yᘁ ⊗ Xᘁ) (X ⊗ Y)ᘁ (𝟙 (X ⊗ Y)) := rfl

theorem rdt_inv_eq (X Y : C) :
    (rightDualTensorIso X Y).inv = pmate (X ⊗ Y)ᘁ (Yᘁ ⊗ Xᘁ) (𝟙 (X ⊗ Y)) := rfl

theorem rdu_hom_eq :
    (rightDualUnitIso (C := C)).hom = pmate (𝟙_ C) (𝟙_ C)ᘁ (𝟙 (𝟙_ C)) := rfl

theorem rdu_inv_eq :
    (rightDualUnitIso (C := C)).inv = pmate (𝟙_ C)ᘁ (𝟙_ C) (𝟙 (𝟙_ C)) := rfl

section PmateTensor

variable {X₁ X₁' Y₁ Y₁' X₂ X₂' Y₂ Y₂' : C} [ExactPairing X₁ X₁'] [ExactPairing Y₁ Y₁']
  [ExactPairing X₂ X₂'] [ExactPairing Y₂ Y₂']

omit [RigidCategory C] in
theorem pmate_tensorHom (f : X₁ ⟶ Y₁) (g : X₂ ⟶ Y₂) :
    pmate (X₂' ⊗ X₁') (Y₂' ⊗ Y₁') (f ⊗ₘ g) = pmate X₂' Y₂' g ⊗ₘ pmate X₁' Y₁' f := by
  rw [MonoidalCategory.tensorHom_def, pmate_comp (Y' := X₂' ⊗ Y₁'), pmate_whiskerLeft,
    pmate_whiskerRight, MonoidalCategory.tensorHom_def]

end PmateTensor

omit [RigidCategory C] in
/-- Composition of mates, with the pairings found by unification. -/
theorem pmate_comp' {X Y Z X' Y' Z' : C} {_ : ExactPairing X X'} {_ : ExactPairing Y Y'}
    {_ : ExactPairing Z Z'} (f : X ⟶ Y) (g : Y ⟶ Z) :
    pmate Y' Z' g ≫ pmate X' Y' f = pmate X' Z' (f ≫ g) := (pmate_comp f g).symm

omit [RigidCategory C] in
theorem pmate_comp'_assoc {X Y Z X' Y' Z' W : C} {_ : ExactPairing X X'}
    {_ : ExactPairing Y Y'} {_ : ExactPairing Z Z'} (f : X ⟶ Y) (g : Y ⟶ Z) (h : X' ⟶ W) :
    pmate Y' Z' g ≫ pmate X' Y' f ≫ h = pmate X' Z' (f ≫ g) ≫ h := by
  rw [← Category.assoc, pmate_comp']

omit [RigidCategory C] in
theorem pmate_congr {X Y X' Y' : C} {_ : ExactPairing X X'} {_ : ExactPairing Y Y'}
    {f g : X ⟶ Y} (h : f = g) : pmate X' Y' f = pmate X' Y' g := by rw [h]

/-- `μ` is the mate of the dual tensor comparison. -/
theorem ddt_hom_eq (X Y : C) :
    (doubleDualTensorIso X Y).hom =
      pmate ((X ⊗ Y)ᘁ)ᘁ ((Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) (rightDualTensorIso X Y).hom := by
  simp only [doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso]
  rw [rdt_inv_eq, mate_eq_pmate (rightDualTensorIso X Y).hom, pmate_comp', Category.comp_id]

theorem ddu_hom_eq :
    (doubleDualUnitIso (C := C)).hom =
      pmate ((𝟙_ C)ᘁ)ᘁ (𝟙_ C) (rightDualUnitIso (C := C)).hom := by
  simp only [doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom, rightMateIso]
  rw [rdu_inv_eq, mate_eq_pmate (rightDualUnitIso (C := C)).hom, pmate_comp', Category.comp_id]

/-- Naturality of the dual tensor comparison. -/
theorem rdt_natural {X X' Y Y' : C} (f : X ⟶ X') (g : Y ⟶ Y') :
    (f ⊗ₘ g)ᘁ ≫ (rightDualTensorIso X Y).hom =
      (rightDualTensorIso X' Y').hom ≫ (gᘁ ⊗ₘ fᘁ) := by
  rw [rdt_hom_eq, rdt_hom_eq, mate_eq_pmate (f ⊗ₘ g), mate_eq_pmate f, mate_eq_pmate g,
    pmate_comp', ← pmate_tensorHom, pmate_comp']
  simp

/-- **Naturality of `μ`.** -/
theorem ddt_natural {X X' Y Y' : C} (f : X ⟶ X') (g : Y ⟶ Y') :
    (dd f ⊗ₘ dd g) ≫ (doubleDualTensorIso X' Y').hom =
      (doubleDualTensorIso X Y).hom ≫ dd (f ⊗ₘ g) := by
  simp only [dd]
  rw [ddt_hom_eq, ddt_hom_eq, mate_eq_pmate (fᘁ), mate_eq_pmate (gᘁ),
    ← pmate_tensorHom, pmate_comp', mate_eq_pmate ((f ⊗ₘ g)ᘁ), pmate_comp', ← rdt_natural]

theorem ddt_natural_left {X X' : C} (f : X ⟶ X') (Y : C) :
    dd f ▷ (Yᘁ)ᘁ ≫ (doubleDualTensorIso X' Y).hom =
      (doubleDualTensorIso X Y).hom ≫ dd (f ▷ Y) := by
  have := ddt_natural f (𝟙 Y)
  simp only [dd, rightAdjointMate_id, tensorHom_id] at this
  exact this

theorem ddt_natural_right (X : C) {Y Y' : C} (g : Y ⟶ Y') :
    (Xᘁ)ᘁ ◁ dd g ≫ (doubleDualTensorIso X Y').hom =
      (doubleDualTensorIso X Y).hom ≫ dd (X ◁ g) := by
  have := ddt_natural (𝟙 X) g
  simp only [dd, rightAdjointMate_id, id_tensorHom] at this
  exact this

/-- Associativity of the dual tensor comparison. -/
theorem rdt_assoc (X Y Z : C) :
    (rightDualTensorIso X (Y ⊗ Z)).hom ≫ (rightDualTensorIso Y Z).hom ▷ Xᘁ ≫
      (α_ Zᘁ Yᘁ Xᘁ).hom =
    (α_ X Y Z).homᘁ ≫ (rightDualTensorIso (X ⊗ Y) Z).hom ≫
      Zᘁ ◁ (rightDualTensorIso X Y).hom := by
  have e1 := pmate_whiskerLeft (U := X) (U' := Xᘁ) (X' := Zᘁ ⊗ Yᘁ) (Y' := (Y ⊗ Z)ᘁ)
    (𝟙 (Y ⊗ Z))
  have e2 := pmate_whiskerRight (U := Z) (U' := Zᘁ) (X' := Yᘁ ⊗ Xᘁ) (Y' := (X ⊗ Y)ᘁ)
    (𝟙 (X ⊗ Y))
  have e3 := pmate_associator (X := X) (Y := Y) (Z := Z) (X' := Xᘁ) (Y' := Yᘁ) (Z' := Zᘁ)
  rw [← rdt_hom_eq] at e1 e2
  rw [← e1, ← e2, ← e3, rdt_hom_eq X (Y ⊗ Z), rdt_hom_eq (X ⊗ Y) Z,
    mate_eq_pmate (α_ X Y Z).hom, pmate_comp', pmate_comp', pmate_comp', pmate_comp']
  simp

/-- **Associativity of `μ`.** -/
theorem ddt_assoc (X Y Z : C) :
    (α_ (Xᘁ)ᘁ (Yᘁ)ᘁ (Zᘁ)ᘁ).hom ≫ (Xᘁ)ᘁ ◁ (doubleDualTensorIso Y Z).hom ≫
      (doubleDualTensorIso X (Y ⊗ Z)).hom =
    (doubleDualTensorIso X Y).hom ▷ (Zᘁ)ᘁ ≫ (doubleDualTensorIso (X ⊗ Y) Z).hom ≫
      dd (α_ X Y Z).hom := by
  have e1 := pmate_whiskerRight (U := Xᘁ) (U' := (Xᘁ)ᘁ) (X' := ((Y ⊗ Z)ᘁ)ᘁ)
    (Y' := (Yᘁ)ᘁ ⊗ (Zᘁ)ᘁ) (rightDualTensorIso Y Z).hom
  have e2 := pmate_whiskerLeft (U := Zᘁ) (U' := (Zᘁ)ᘁ) (X' := ((X ⊗ Y)ᘁ)ᘁ)
    (Y' := (Xᘁ)ᘁ ⊗ (Yᘁ)ᘁ) (rightDualTensorIso X Y).hom
  have e3 := pmate_associator (X := Zᘁ) (Y := Yᘁ) (Z := Xᘁ) (X' := (Zᘁ)ᘁ) (Y' := (Yᘁ)ᘁ)
    (Z' := (Xᘁ)ᘁ)
  rw [ddt_hom_eq, ddt_hom_eq, ddt_hom_eq, ddt_hom_eq, dd,
    mate_eq_pmate ((α_ X Y Z).homᘁ), ← e1, ← e2, ← e3, pmate_comp', pmate_comp',
    pmate_comp', pmate_comp']
  simp only [Category.assoc]
  rw [rdt_assoc]

/-- Left unitality of the dual comparisons. -/
theorem rdt_leftUnitor (X : C) :
    (λ_ X).homᘁ ≫ (rightDualTensorIso (𝟙_ C) X).hom ≫ Xᘁ ◁ (rightDualUnitIso (C := C)).hom =
      (ρ_ Xᘁ).inv := by
  have e1 := pmate_whiskerRight (U := X) (U' := Xᘁ) (X' := 𝟙_ C) (Y' := (𝟙_ C)ᘁ) (𝟙 (𝟙_ C))
  rw [← rdu_hom_eq] at e1
  rw [← e1, rdt_hom_eq, mate_eq_pmate (λ_ X).hom, pmate_comp', pmate_comp',
    ← pmate_leftUnitor (X := X) (X' := Xᘁ)]
  simp

theorem rdt_rightUnitor (X : C) :
    (ρ_ X).homᘁ ≫ (rightDualTensorIso X (𝟙_ C)).hom ≫ (rightDualUnitIso (C := C)).hom ▷ Xᘁ =
      (λ_ Xᘁ).inv := by
  have e1 := pmate_whiskerLeft (U := X) (U' := Xᘁ) (X' := 𝟙_ C) (Y' := (𝟙_ C)ᘁ) (𝟙 (𝟙_ C))
  rw [← rdu_hom_eq] at e1
  rw [← e1, rdt_hom_eq, mate_eq_pmate (ρ_ X).hom, pmate_comp', pmate_comp',
    ← pmate_rightUnitor (X := X) (X' := Xᘁ)]
  simp

omit [RigidCategory C] in
theorem pmate_rightUnitor_inv {X X' : C} [ExactPairing X X'] :
    pmate (X := X) (Y := X ⊗ 𝟙_ C) X' (𝟙_ C ⊗ X') (ρ_ X).inv = (λ_ X').hom := by
  rw [← cancel_mono (λ_ X').inv, Iso.hom_inv_id, ← pmate_rightUnitor (X := X) (X' := X'),
    pmate_comp',
    Iso.hom_inv_id, pmate_id]

omit [RigidCategory C] in
theorem pmate_leftUnitor_inv {X X' : C} [ExactPairing X X'] :
    pmate (X := X) (Y := 𝟙_ C ⊗ X) X' (X' ⊗ 𝟙_ C) (λ_ X).inv = (ρ_ X').hom := by
  rw [← cancel_mono (ρ_ X').inv, Iso.hom_inv_id, ← pmate_leftUnitor (X := X) (X' := X'),
    pmate_comp',
    Iso.hom_inv_id, pmate_id]

/-- **Left unitality of `μ`.** -/
theorem ddt_leftUnitor (X : C) :
    (doubleDualUnitIso (C := C)).hom ▷ (Xᘁ)ᘁ ≫ (doubleDualTensorIso (𝟙_ C) X).hom ≫
      dd (λ_ X).hom = (λ_ (Xᘁ)ᘁ).hom := by
  have e1 := pmate_whiskerLeft (U := Xᘁ) (U' := (Xᘁ)ᘁ) (X' := ((𝟙_ C)ᘁ)ᘁ) (Y' := 𝟙_ C)
    (rightDualUnitIso (C := C)).hom
  rw [ddu_hom_eq, ddt_hom_eq, dd, mate_eq_pmate ((λ_ X).homᘁ), ← e1, pmate_comp', pmate_comp']
  simp only [Category.assoc]
  rw [rdt_leftUnitor, pmate_rightUnitor_inv (X := Xᘁ) (X' := (Xᘁ)ᘁ)]

/-- **Right unitality of `μ`.** -/
theorem ddt_rightUnitor (X : C) :
    (Xᘁ)ᘁ ◁ (doubleDualUnitIso (C := C)).hom ≫ (doubleDualTensorIso X (𝟙_ C)).hom ≫
      dd (ρ_ X).hom = (ρ_ (Xᘁ)ᘁ).hom := by
  have e1 := pmate_whiskerRight (U := Xᘁ) (U' := (Xᘁ)ᘁ) (X' := ((𝟙_ C)ᘁ)ᘁ) (Y' := 𝟙_ C)
    (rightDualUnitIso (C := C)).hom
  rw [ddu_hom_eq, ddt_hom_eq, dd, mate_eq_pmate ((ρ_ X).homᘁ), ← e1, pmate_comp', pmate_comp']
  simp only [Category.assoc]
  rw [rdt_rightUnitor, pmate_leftUnitor_inv (X := Xᘁ) (X' := (Xᘁ)ᘁ)]

/-- `μ` carries the coevaluation of `(Xᘁᘁ, Xᘁᘁᘁ)` to the double mate of the coevaluation. -/
theorem ddt_coevaluation (X : C) :
    η_ (Xᘁ)ᘁ ((Xᘁ)ᘁ)ᘁ ≫ (doubleDualTensorIso X Xᘁ).hom =
      (doubleDualUnitIso (C := C)).hom ≫ dd (η_ X Xᘁ) := by
  have h1 := rightMate_coevaluation X
  have h2 := rightMate_evaluation (Xᘁ)
  have h1' : (η_ X Xᘁ)ᘁ ≫ (rightDualUnitIso (C := C)).hom =
      (rightDualTensorIso X Xᘁ).hom ≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
    rw [← h1]; simp
  have h2' : (ε_ Xᘁ (Xᘁ : C)ᘁ)ᘁ = (rightDualUnitIso (C := C)).hom ≫ η_ (Xᘁ)ᘁ ((Xᘁ)ᘁ)ᘁ ≫
      (rightDualTensorIso (Xᘁ)ᘁ Xᘁ).inv := by
    rw [← reassoc_of% h2]; simp
  simp only [doubleDualTensorIso, doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
    Category.assoc, dd]
  rw [← comp_rightAdjointMate, h1', comp_rightAdjointMate, h2']
  simp

end AutoTQFT
