import SphericalRealization

/-!
# The Ng–Schauenburg rotation: basic identities

`nsRot` is literally the body of `fsRot` from `CentreLayer2.lean` (that file imports this one,
so the definition is repeated here and identified with `fsRot` by `rfl`).
-/

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- Same body as `fsRot`. -/
def nsRot (V T : C) (f : 𝟙_ C ⟶ V ⊗ T) : 𝟙_ C ⟶ T ⊗ V :=
  η_ Vᘁ (Vᘁ : C)ᘁ ≫
    Vᘁ ◁ ((λ_ ((Vᘁ : C)ᘁ)).inv ≫ f ▷ (Vᘁ : C)ᘁ ≫ (α_ V T ((Vᘁ : C)ᘁ)).hom) ≫
    (α_ Vᘁ V (T ⊗ (Vᘁ : C)ᘁ)).inv ≫ ε_ V Vᘁ ▷ (T ⊗ (Vᘁ : C)ᘁ) ≫
    (λ_ (T ⊗ (Vᘁ : C)ᘁ)).hom ≫ T ◁ (piv V).inv

/-- Naturality of the rotation in the second tensor factor. -/
theorem nsRot_whiskerLeft {V T T' : C} (f : 𝟙_ C ⟶ V ⊗ T) (g : T ⟶ T') :
    nsRot V T' (f ≫ V ◁ g) = nsRot V T f ≫ g ▷ V := by
  calc nsRot V T' (f ≫ V ◁ g)
      = η_ Vᘁ (Vᘁ : C)ᘁ ≫
        Vᘁ ◁ ((λ_ ((Vᘁ : C)ᘁ)).inv ≫ f ▷ (Vᘁ : C)ᘁ ≫ (α_ V T ((Vᘁ : C)ᘁ)).hom) ≫
        (α_ Vᘁ V (T ⊗ (Vᘁ : C)ᘁ)).inv ≫ (Vᘁ ⊗ V) ◁ (g ▷ (Vᘁ : C)ᘁ) ≫
        ε_ V Vᘁ ▷ (T' ⊗ (Vᘁ : C)ᘁ) ≫
        (λ_ (T' ⊗ (Vᘁ : C)ᘁ)).hom ≫ T' ◁ (piv V).inv := by
        simp only [nsRot]
        monoidal
    _ = η_ Vᘁ (Vᘁ : C)ᘁ ≫
        Vᘁ ◁ ((λ_ ((Vᘁ : C)ᘁ)).inv ≫ f ▷ (Vᘁ : C)ᘁ ≫ (α_ V T ((Vᘁ : C)ᘁ)).hom) ≫
        (α_ Vᘁ V (T ⊗ (Vᘁ : C)ᘁ)).inv ≫ ε_ V Vᘁ ▷ (T ⊗ (Vᘁ : C)ᘁ) ≫
        (λ_ (T ⊗ (Vᘁ : C)ᘁ)).hom ≫ g ▷ (Vᘁ : C)ᘁ ≫ T' ◁ (piv V).inv := by
        rw [whisker_exchange_assoc, leftUnitor_naturality_assoc]
    _ = nsRot V T f ≫ g ▷ V := by
        simp only [nsRot, Category.assoc, whisker_exchange]

/-- Rotation of the coevaluation. -/
theorem nsRot_coevaluation (V : C) :
    nsRot V Vᘁ (η_ V Vᘁ) = η_ Vᘁ (Vᘁ : C)ᘁ ≫ Vᘁ ◁ (piv V).inv := by
  calc nsRot V Vᘁ (η_ V Vᘁ)
      = η_ Vᘁ (Vᘁ : C)ᘁ ⊗≫ (Vᘁ ◁ η_ V Vᘁ ⊗≫ ε_ V Vᘁ ▷ Vᘁ) ▷ (Vᘁ : C)ᘁ ⊗≫
          Vᘁ ◁ (piv V).inv := by
        simp only [nsRot]
        monoidal
    _ = _ := by
        rw [ExactPairing.coevaluation_evaluation'']
        monoidal

omit [PivotalStructure C] in
/-- `g ↦ η_V ≫ V ◁ g` has an explicit left inverse. -/
theorem coev_whisker_recover {V T : C} (g : Vᘁ ⟶ T) :
    (ρ_ Vᘁ).inv ≫ Vᘁ ◁ (η_ V Vᘁ ≫ V ◁ g) ≫ (α_ Vᘁ V T).inv ≫ ε_ V Vᘁ ▷ T ≫ (λ_ T).hom = g := by
  calc _ = (ρ_ Vᘁ).inv ≫ Vᘁ ◁ η_ V Vᘁ ≫ (α_ Vᘁ V Vᘁ).inv ≫ (Vᘁ ⊗ V) ◁ g ≫ ε_ V Vᘁ ▷ T ≫
          (λ_ T).hom := by monoidal
    _ = (ρ_ Vᘁ).inv ≫ Vᘁ ◁ η_ V Vᘁ ≫ (α_ Vᘁ V Vᘁ).inv ≫ ε_ V Vᘁ ▷ Vᘁ ≫ 𝟙_ C ◁ g ≫
          (λ_ T).hom := by rw [whisker_exchange_assoc]
    _ = 𝟙 (Vᘁ : C) ⊗≫ ((Vᘁ : C) ◁ η_ V Vᘁ ⊗≫ ε_ V Vᘁ ▷ (Vᘁ : C)) ⊗≫ g := by monoidal
    _ = g := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

/-- Rotation of `η_V ≫ V ◁ ψ` for `ψ : Vᘁ ⟶ V`, in terms of the right mate of `ψ`. -/
theorem nsRot_coev_whisker (V : C) (ψ : Vᘁ ⟶ V) :
    nsRot V V (η_ V Vᘁ ≫ V ◁ ψ) = η_ V Vᘁ ≫ V ◁ (ψᘁ ≫ (piv V).inv) := by
  rw [nsRot_whiskerLeft, nsRot_coevaluation, Category.assoc, whisker_exchange,
    ← Category.assoc, ← coevaluation_comp_rightAdjointMate, Category.assoc,
    ← whiskerLeft_comp]

/-- The rotation `E^{(2)}` on `Hom(𝟙, V ⊗ (V ⊗ 𝟙))` (the body of `fsEnd V 1`) on the element
`η_V ≫ V ◁ (ψ ≫ ρ⁻¹)`. -/
theorem nsEnd_two_coev (V : C) (ψ : Vᘁ ⟶ V) :
    nsRot V (V ⊗ 𝟙_ C) (η_ V Vᘁ ≫ V ◁ (ψ ≫ (ρ_ V).inv)) ≫
        (α_ V (𝟙_ C) V).hom ≫ V ◁ ((λ_ V).hom ≫ (ρ_ V).inv) =
      η_ V Vᘁ ≫ V ◁ ((ψᘁ ≫ (piv V).inv) ≫ (ρ_ V).inv) := by
  rw [whiskerLeft_comp, ← Category.assoc (η_ V Vᘁ), nsRot_whiskerLeft, nsRot_coev_whisker]
  simp only [Category.assoc, whiskerLeft_comp]
  congr 2
  monoidal

/-- `E^{(2)}` squares to the identity on the mates: `(ψᘁ ≫ j⁻¹)ᘁ ≫ j⁻¹ = ψ`. -/
theorem rightMate_piv_twice (V : C) (ψ : Vᘁ ⟶ V) :
    (ψᘁ ≫ (piv V).inv)ᘁ ≫ (piv V).inv = ψ := by
  rw [comp_rightAdjointMate, ← pivotal_rightDual, Category.assoc, ← Category.assoc _ (ψᘁᘁ),
    ← PivotalStructure.naturality]
  simp

omit [PivotalStructure C] in
/-- The unit comparison `𝟙ᘁ ≅ 𝟙` intertwines the unit coevaluation. -/
theorem coev_unit_rightDualUnitIso :
    η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁ (rightDualUnitIso (C := C)).hom = (ρ_ (𝟙_ C)).inv :=
  coevaluation_rightDualIso HasRightDual.exact exactPairingUnit

/-- The pivotal structure at the unit, in coevaluation form. -/
theorem coev_rightDualUnit_piv_unit :
    η_ (𝟙_ C)ᘁ ((𝟙_ C)ᘁ : C)ᘁ ≫ (rightDualUnitIso (C := C)).hom ▷ ((𝟙_ C)ᘁ : C)ᘁ ≫
      (𝟙_ C) ◁ (piv (𝟙_ C)).inv = (λ_ (𝟙_ C)).inv := by
  have hinv : (piv (𝟙_ C)).inv = (rightDualUnitIso (C := C)).invᘁ ≫
      (rightDualUnitIso (C := C)).hom := by
    rw [← cancel_epi (piv (𝟙_ C)).hom, Iso.hom_inv_id, PivotalStructure.unit]
    simp [doubleDualUnitIso, rightMateIso, ← comp_rightAdjointMate_assoc]
  rw [hinv, whiskerLeft_comp, ← whisker_exchange_assoc, ← Category.assoc (η_ _ _),
    coevaluation_comp_rightAdjointMate]
  simp only [Category.assoc, ← comp_whiskerRight_assoc, Iso.inv_hom_id, id_whiskerRight,
    Category.id_comp]
  rw [coev_unit_rightDualUnitIso, unitors_inv_equal]

/-- A vector `a : 𝟙 ⟶ V` is fixed by the rotation: `E(a ⊗ 1) = 1 ⊗ a`. This uses the unit
axiom of the pivotal structure. -/
theorem nsRot_unit_vec {V : C} (a : 𝟙_ C ⟶ V) :
    nsRot V (𝟙_ C) (a ≫ (ρ_ V).inv) = a ≫ (λ_ V).inv := by
  have ha : a ≫ (ρ_ V).inv = η_ V Vᘁ ≫ V ◁ (aᘁ ≫ (rightDualUnitIso (C := C)).hom) := by
    rw [whiskerLeft_comp, ← Category.assoc, coevaluation_comp_rightAdjointMate, Category.assoc,
      ← whisker_exchange, ← Category.assoc, coev_unit_rightDualUnitIso]
    simp
  rw [ha, nsRot_whiskerLeft, nsRot_coevaluation, Category.assoc, whisker_exchange,
    comp_whiskerRight]
  simp only [Category.assoc]
  have hn : aᘁᘁ ≫ (piv V).inv = (piv (𝟙_ C)).inv ≫ a := by
    rw [Iso.comp_inv_eq, Category.assoc, PivotalStructure.naturality, Iso.inv_hom_id_assoc]
  rw [← coevaluation_comp_rightAdjointMate_assoc, whisker_exchange_assoc, ← whiskerLeft_comp,
    hn, whiskerLeft_comp]
  slice_lhs 1 3 => rw [coev_rightDualUnit_piv_unit]
  simp

end AutoTQFT
