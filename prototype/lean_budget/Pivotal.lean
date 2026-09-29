import Mathlib

/-!
Pivotal and spherical structures with respect to the right duals chosen by a rigid
category. The local instance priority below makes this one family authoritative,
including at the tensor unit and tensor products.

Mathlib's `ExactPairing X Y` has a cup `𝟙_ C ⟶ X ⊗ Y` and a cap
`Y ⊗ X ⟶ 𝟙_ C`. The right trace uses the cup for `X` and the cap for
`Xᘁ`; the left trace uses the other cup and cap, with the inverse pivotal map.

For a pivotal structure, tensor dimension is expressed by `dimR_tensor_nested`.
For a spherical structure, `dim_tensor` proves multiplicativity by switching
the nested right trace to a left trace before extracting the inner scalar.
-/

noncomputable section

universe v u

namespace AutoTQFT

open CategoryTheory MonoidalCategory

/- The rigid structure's chosen right dual is used for every object, including the unit and
tensor products, so that all statements below refer to one dual family. The priority is raised
globally (not `local`) so that files importing this one elaborate `Xᘁ` the same way; Mathlib's
default instances would otherwise make `(𝟙_ C)ᘁ` the unit itself and mismatch `piv`. -/
attribute [instance 2000] RightRigidCategory.rightDual

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C]

/-- The contravariant right mate of an isomorphism. -/
def rightMateIso {X Y : C} (e : X ≅ Y) : Yᘁ ≅ Xᘁ where
  hom := e.homᘁ
  inv := e.invᘁ
  hom_inv_id := by rw [← comp_rightAdjointMate, e.inv_hom_id, rightAdjointMate_id]
  inv_hom_id := by rw [← comp_rightAdjointMate, e.hom_inv_id, rightAdjointMate_id]

omit [RigidCategory C] in
/-- The canonical right-dual comparison intertwines coevaluations. -/
theorem coevaluation_rightDualIso {X A B : C} (p : ExactPairing X A)
    (q : ExactPairing X B) :
    @ExactPairing.coevaluation C _ _ X A p ≫ X ◁ (rightDualIso p q).hom =
      @ExactPairing.coevaluation C _ _ X B q := by
  simpa only [rightDualIso, id_whiskerRight, Category.comp_id] using
    (@coevaluation_comp_rightAdjointMate C _ _ X X
      { rightDual := B, exact := q } { rightDual := A, exact := p } (𝟙 X))

omit [RigidCategory C] in
/-- The canonical right-dual comparison intertwines evaluations. -/
theorem rightDualIso_evaluation {X A B : C} (p : ExactPairing X A)
    (q : ExactPairing X B) :
    (rightDualIso p q).hom ▷ X ≫ @ExactPairing.evaluation C _ _ X B q =
      @ExactPairing.evaluation C _ _ X A p := by
  simpa only [rightDualIso, whiskerLeft_id, Category.id_comp] using
    (@rightAdjointMate_comp_evaluation C _ _ X X
      { rightDual := B, exact := q } { rightDual := A, exact := p } (𝟙 X))

/-- The comparison from the chosen right dual of the unit to its standard self-dual. -/
def rightDualUnitIso : (𝟙_ C)ᘁ ≅ 𝟙_ C :=
  rightDualIso HasRightDual.exact exactPairingUnit

/-- The unit comparison for the double right dual. -/
def doubleDualUnitIso : 𝟙_ C ≅ ((𝟙_ C)ᘁ : C)ᘁ :=
  (rightDualUnitIso (C := C)).symm ≪≫ rightMateIso (rightDualUnitIso (C := C))

/-- Reverse tensor order twice, using Mathlib's comparisons for the chosen duals. -/
def doubleDualTensorIso (X Y : C) : (Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ ≅ ((X ⊗ Y)ᘁ : C)ᘁ :=
  (rightDualTensorIso (Yᘁ) (Xᘁ)).symm ≪≫ rightMateIso (rightDualTensorIso X Y)

/-- A natural pivotal isomorphism with the displayed unit and tensor comparisons.
The tensor constraint is specified directly; no bundled monoidal double-dual
functor or equivalence with another formulation is asserted here. -/
class PivotalStructure (C : Type u) [Category.{v} C] [MonoidalCategory C]
    [RigidCategory C] where
  piv (X : C) : X ≅ (Xᘁ : C)ᘁ
  naturality {X Y : C} (f : X ⟶ Y) :
    f ≫ (piv Y).hom = (piv X).hom ≫ rightAdjointMate (fᘁ)
  tensor (X Y : C) :
    (piv (X ⊗ Y)).hom =
      ((piv X).hom ⊗ₘ (piv Y).hom) ≫ (doubleDualTensorIso X Y).hom
  unit : (piv (𝟙_ C)).hom = (doubleDualUnitIso (C := C)).hom

open PivotalStructure

/-- Right trace: the cup for `(X, Xᘁ)` and cap for `(Xᘁ, (Xᘁ : C)ᘁ)`.
Right whiskering is tensoring a morphism with the identity. -/
def trR [PivotalStructure C] {X : C} (f : X ⟶ X) : 𝟙_ C ⟶ 𝟙_ C :=
  η_ X Xᘁ ≫ f ▷ Xᘁ ≫ (piv X).hom ▷ Xᘁ ≫ ε_ Xᘁ (Xᘁ : C)ᘁ

/-- Left trace: the cup for `(Xᘁ, (Xᘁ : C)ᘁ)` and cap for `(X, Xᘁ)`. -/
def trL [PivotalStructure C] {X : C} (f : X ⟶ X) : 𝟙_ C ⟶ 𝟙_ C :=
  η_ Xᘁ (Xᘁ : C)ᘁ ≫ Xᘁ ◁ (piv X).inv ≫ Xᘁ ◁ f ≫ ε_ X Xᘁ

/-- Right pivotal dimension. -/
def dimR [PivotalStructure C] (X : C) : 𝟙_ C ⟶ 𝟙_ C := trR (𝟙 X)

/-- Left pivotal dimension. -/
def dimL [PivotalStructure C] (X : C) : 𝟙_ C ⟶ 𝟙_ C := trL (𝟙 X)

/-- A pivotal structure whose right and left traces agree on every endomorphism. -/
class SphericalStructure (C : Type u) [Category.{v} C] [MonoidalCategory C]
    [RigidCategory C] extends PivotalStructure C where
  trace_eq : ∀ (X : C) (f : X ⟶ X), trR f = trL f

/-- Dimension with respect to a spherical structure. -/
abbrev dim [SphericalStructure C] (X : C) : 𝟙_ C ⟶ 𝟙_ C := dimR X

section Pivotal

variable [PivotalStructure C]

/-- Cyclicity of the right trace, allowing two different objects. -/
theorem trR_comp {X Y : C} (f : X ⟶ Y) (g : Y ⟶ X) :
    trR (f ≫ g) = trR (g ≫ f) := by
  calc
    trR (f ≫ g) = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ (g ≫ (piv X).hom) ▷ Xᘁ ≫
        ε_ Xᘁ (Xᘁ : C)ᘁ := by simp [trR]
    _ = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ (piv Y).hom ▷ Xᘁ ≫ rightAdjointMate (gᘁ) ▷ Xᘁ ≫
        ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [naturality]
      simp only [comp_whiskerRight, Category.assoc]
    _ = η_ X Xᘁ ≫ f ▷ Xᘁ ≫ (piv Y).hom ▷ Xᘁ ≫ (Yᘁ : C)ᘁ ◁ gᘁ ≫
        ε_ Yᘁ (Yᘁ : C)ᘁ := by rw [rightAdjointMate_comp_evaluation]
    _ = η_ X Xᘁ ≫ X ◁ gᘁ ≫ f ▷ Yᘁ ≫ (piv Y).hom ▷ Yᘁ ≫
        ε_ Yᘁ (Yᘁ : C)ᘁ := by
      rw [← whisker_exchange_assoc, ← whisker_exchange_assoc]
    _ = trR (g ≫ f) := by
      rw [coevaluation_comp_rightAdjointMate_assoc]
      simp [trR]

/-- Right trace is invariant under conjugation by an isomorphism. -/
theorem trR_conj {X Y : C} (e : X ≅ Y) (f : X ⟶ X) :
    trR (e.inv ≫ f ≫ e.hom) = trR f := by
  rw [trR_comp]
  simp

/-- Isomorphic objects have the same right pivotal dimension. -/
theorem dimR_congr {X Y : C} (e : X ≅ Y) : dimR X = dimR Y := by
  simpa [dimR] using (trR_conj e (𝟙 X)).symm

/-- The tensor unit has right pivotal dimension equal to the identity scalar. -/
theorem dimR_unit : dimR (𝟙_ C) = 𝟙 (𝟙_ C) := by
  have hc : η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁ (rightDualUnitIso (C := C)).hom =
      (ρ_ (𝟙_ C)).inv :=
    coevaluation_rightDualIso HasRightDual.exact exactPairingUnit
  have he : (rightDualUnitIso (C := C)).hom ▷ (𝟙_ C) ≫ (ρ_ (𝟙_ C)).hom =
      ε_ (𝟙_ C) (𝟙_ C)ᘁ :=
    rightDualIso_evaluation HasRightDual.exact exactPairingUnit
  simp only [dimR, trR, id_whiskerRight, Category.id_comp, PivotalStructure.unit,
    doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
    comp_whiskerRight, Category.assoc]
  rw [rightAdjointMate_comp_evaluation, ← whisker_exchange_assoc,
    ← Category.assoc, hc, he.symm]
  simp

/-- Right trace is additive when tensoring is additive. -/
theorem trR_add [Preadditive C] [MonoidalPreadditive C] {X : C} (f g : X ⟶ X) :
    trR (f + g) = trR f + trR g := by
  simp [trR, Preadditive.add_comp, Preadditive.comp_add]

/-- Right trace is complex-linear when tensoring is complex-linear. -/
theorem trR_smul [Preadditive C] [Linear ℂ C] [MonoidalPreadditive C]
    [MonoidalLinear ℂ C] {X : C} (z : ℂ) (f : X ⟶ X) :
    trR (z • f) = z • trR f := by
  simp [trR]

/-- Tensor dimension is the trace of the right scalar action of the second dimension. -/
theorem dimR_tensor_nested (X Y : C) :
    dimR (X ⊗ Y) =
      trR ((ρ_ X).inv ≫ X ◁ dimR Y ≫ (ρ_ X).hom) := by
  have hc : η_ (X ⊗ Y) (X ⊗ Y)ᘁ ≫ (X ⊗ Y) ◁ (rightDualTensorIso X Y).hom =
      η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 ((X ⊗ Y) ⊗ (Yᘁ ⊗ Xᘁ)) :=
    coevaluation_rightDualIso HasRightDual.exact ExactPairing.tensor
  have he : (rightDualTensorIso (Yᘁ) (Xᘁ)).hom ▷ (Yᘁ ⊗ Xᘁ) ≫
      (𝟙 (((Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ) ⊗ (Yᘁ ⊗ Xᘁ)) ⊗≫
        (Xᘁ : C)ᘁ ◁ (ε_ Yᘁ (Yᘁ : C)ᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) =
      ε_ (Yᘁ ⊗ Xᘁ) ((Yᘁ ⊗ Xᘁ)ᘁ) :=
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  calc
    dimR (X ⊗ Y) = η_ (X ⊗ Y) (X ⊗ Y)ᘁ ≫
        ((piv X).hom ⊗ₘ (piv Y).hom) ▷ (X ⊗ Y)ᘁ ≫
        (rightDualTensorIso (Yᘁ) (Xᘁ)).inv ▷ (X ⊗ Y)ᘁ ≫
        ((Yᘁ ⊗ Xᘁ)ᘁ) ◁ (rightDualTensorIso X Y).hom ≫
        ε_ (Yᘁ ⊗ Xᘁ) ((Yᘁ ⊗ Xᘁ)ᘁ) := by
      simp only [dimR, trR, id_whiskerRight, Category.id_comp, PivotalStructure.tensor,
        doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
        comp_whiskerRight, Category.assoc, rightAdjointMate_comp_evaluation]
    _ = (η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 ((X ⊗ Y) ⊗ (Yᘁ ⊗ Xᘁ))) ≫
        ((piv X).hom ⊗ₘ (piv Y).hom) ▷ (Yᘁ ⊗ Xᘁ) ≫
        (𝟙 (((Xᘁ : C)ᘁ ⊗ (Yᘁ : C)ᘁ) ⊗ (Yᘁ ⊗ Xᘁ)) ⊗≫
          (Xᘁ : C)ᘁ ◁ (ε_ Yᘁ (Yᘁ : C)ᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) := by
      rw [← whisker_exchange_assoc, ← whisker_exchange_assoc, ← Category.assoc, hc,
        he.symm]
      simp only [inv_hom_whiskerRight_assoc]
    _ = η_ X Xᘁ ⊗≫ (X ◁ (η_ Y Yᘁ ≫ (piv Y).hom ▷ Yᘁ)) ▷ Xᘁ ⊗≫
        ((piv X).hom ▷ ((Yᘁ : C)ᘁ ⊗ Yᘁ) ≫
          (Xᘁ : C)ᘁ ◁ ε_ Yᘁ (Yᘁ : C)ᘁ) ▷ Xᘁ ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [tensorHom_def']
      monoidal
    _ = η_ X Xᘁ ⊗≫ (X ◁ (η_ Y Yᘁ ≫ (piv Y).hom ▷ Yᘁ)) ▷ Xᘁ ⊗≫
        (X ◁ ε_ Yᘁ (Yᘁ : C)ᘁ ≫ (piv X).hom ▷ (𝟙_ C)) ▷ Xᘁ ⊗≫
          ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [← whisker_exchange]
    _ = trR ((ρ_ X).inv ≫ X ◁ dimR Y ≫ (ρ_ X).hom) := by
      dsimp only [dimR, trR]
      monoidal

/-- A right scalar action is outside the left trace and can be composed afterwards. -/
theorem trL_right_scalar (X : C) (s : 𝟙_ C ⟶ 𝟙_ C) :
    trL ((ρ_ X).inv ≫ X ◁ s ≫ (ρ_ X).hom) = dimL X ≫ s := by
  calc
    trL ((ρ_ X).inv ≫ X ◁ s ≫ (ρ_ X).hom) =
        (η_ Xᘁ (Xᘁ : C)ᘁ ≫ Xᘁ ◁ (piv X).inv) ⊗≫
          ((Xᘁ ⊗ X) ◁ s ≫ ε_ X Xᘁ ▷ (𝟙_ C)) ⊗≫ 𝟙 (𝟙_ C) := by
      dsimp only [trL]
      monoidal
    _ = (η_ Xᘁ (Xᘁ : C)ᘁ ≫ Xᘁ ◁ (piv X).inv) ⊗≫
          (ε_ X Xᘁ ▷ (𝟙_ C) ≫ (𝟙_ C) ◁ s) ⊗≫ 𝟙 (𝟙_ C) := by
      rw [whisker_exchange]
    _ = dimL X ≫ s := by
      dsimp only [dimL, trL]
      monoidal

end Pivotal

section Spherical

variable [SphericalStructure C]

/-- Spherical structures have equal right and left dimensions. -/
theorem dimR_eq_dimL (X : C) : dimR X = dimL X :=
  SphericalStructure.trace_eq X (𝟙 X)

/-- Spherical dimension is multiplicative. Sphericality is used to move the
inner scalar in `dimR_tensor_nested` outside a left trace. -/
theorem dim_tensor (X Y : C) : dim (X ⊗ Y) = dim X ≫ dim Y := by
  change dimR (X ⊗ Y) = dimR X ≫ dimR Y
  rw [dimR_tensor_nested, SphericalStructure.trace_eq, trL_right_scalar,
    ← dimR_eq_dimL]

end Spherical

end AutoTQFT

#print axioms AutoTQFT.rightMateIso
#print axioms AutoTQFT.coevaluation_rightDualIso
#print axioms AutoTQFT.rightDualIso_evaluation
#print axioms AutoTQFT.rightDualUnitIso
#print axioms AutoTQFT.doubleDualUnitIso
#print axioms AutoTQFT.doubleDualTensorIso
#print axioms AutoTQFT.trR_comp
#print axioms AutoTQFT.trR_conj
#print axioms AutoTQFT.dimR_congr
#print axioms AutoTQFT.dimR_unit
#print axioms AutoTQFT.trR_add
#print axioms AutoTQFT.trR_smul
#print axioms AutoTQFT.dimR_tensor_nested
#print axioms AutoTQFT.trL_right_scalar
#print axioms AutoTQFT.dimR_eq_dimL
#print axioms AutoTQFT.dim_tensor
