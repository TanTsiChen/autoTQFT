import Mathlib

/-!
# Mates with respect to arbitrary exact pairings

For exact pairings `(X, X')` and `(Y, Y')` and `f : X ⟶ Y`, the mate `pmate f : Y' ⟶ X'` is
Mathlib's right adjoint mate computed with these pairings.
-/

universe v u

noncomputable section

namespace CategoryTheory

open MonoidalCategory

variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

/-- The mate of `f : X ⟶ Y` with respect to exact pairings `(X, X')` and `(Y, Y')`. -/
def pmate {X Y : C} (X' Y' : C) [ExactPairing X X'] [ExactPairing Y Y'] (f : X ⟶ Y) : Y' ⟶ X' :=
  (ρ_ _).inv ≫ Y' ◁ η_ X X' ≫ Y' ◁ f ▷ X' ≫ (α_ _ _ _).inv ≫ ε_ Y Y' ▷ X' ≫ (λ_ _).hom

section

variable {X X' Y Y' Z Z' : C} [ExactPairing X X'] [ExactPairing Y Y'] [ExactPairing Z Z']

theorem pmate_eq_rightAdjointMate (f : X ⟶ Y) :
    pmate X' Y' f = @rightAdjointMate C _ _ X Y ⟨X'⟩ ⟨Y'⟩ f := rfl

@[reassoc]
theorem coev_pmate (f : X ⟶ Y) : η_ Y Y' ≫ Y ◁ pmate X' Y' f = η_ X X' ≫ f ▷ X' :=
  @coevaluation_comp_rightAdjointMate C _ _ X Y ⟨X'⟩ ⟨Y'⟩ f

@[reassoc]
theorem pmate_ev (f : X ⟶ Y) : pmate X' Y' f ▷ X ≫ ε_ X X' = Y' ◁ f ≫ ε_ Y Y' :=
  @rightAdjointMate_comp_evaluation C _ _ X Y ⟨X'⟩ ⟨Y'⟩ f

@[simp]
theorem pmate_id : pmate X' X' (𝟙 X : X ⟶ X) = 𝟙 X' :=
  @rightAdjointMate_id C _ _ X ⟨X'⟩

theorem pmate_comp (f : X ⟶ Y) (g : Y ⟶ Z) : pmate X' Z' (f ≫ g) = pmate Y' Z' g ≫ pmate X' Y' f :=
  @comp_rightAdjointMate C _ _ X Y Z ⟨X'⟩ ⟨Y'⟩ ⟨Z'⟩ f g

theorem recover_of_coev (h : Y' ⟶ X') : h =
    (ρ_ _).inv ≫ Y' ◁ (η_ Y Y' ≫ Y ◁ h) ≫ (α_ _ _ _).inv ≫ ε_ Y Y' ▷ X' ≫ (λ_ _).hom := by
  calc h = 𝟙 _ ⊗≫ (Y' ◁ η_ Y Y' ⊗≫ ε_ Y Y' ▷ Y') ⊗≫ h := by
          rw [ExactPairing.coevaluation_evaluation'']; monoidal
    _ = 𝟙 _ ⊗≫ Y' ◁ η_ Y Y' ⊗≫ (ε_ Y Y' ▷ Y' ≫ 𝟙_ C ◁ h) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ Y' ◁ η_ Y Y' ⊗≫ ((Y' ⊗ Y) ◁ h ≫ ε_ Y Y' ▷ X') ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = _ := by monoidal

/-- Mates are characterised by their compatibility with the coevaluations. -/
theorem eq_pmate_of_coev (f : X ⟶ Y) (h : Y' ⟶ X')
    (w : η_ Y Y' ≫ Y ◁ h = η_ X X' ≫ f ▷ X') : h = pmate X' Y' f := by
  rw [recover_of_coev (Y := Y) h, recover_of_coev (Y := Y) (pmate X' Y' f), w, coev_pmate]

theorem recover_of_ev (h : Y' ⟶ X') : h =
    (ρ_ _).inv ≫ Y' ◁ η_ X X' ≫ (α_ _ _ _).inv ≫ (h ▷ X ≫ ε_ X X') ▷ X' ≫ (λ_ _).hom := by
  calc h = h ≫ 𝟙 _ ⊗≫ (X' ◁ η_ X X' ⊗≫ ε_ X X' ▷ X') ⊗≫ 𝟙 _ := by
          rw [ExactPairing.coevaluation_evaluation'']; monoidal
    _ = 𝟙 _ ⊗≫ (h ▷ 𝟙_ C ≫ X' ◁ η_ X X') ⊗≫ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (Y' ◁ η_ X X' ≫ h ▷ (X ⊗ X')) ⊗≫ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = _ := by monoidal

/-- Mates are characterised by their compatibility with the evaluations. -/
theorem eq_pmate_of_ev (f : X ⟶ Y) (h : Y' ⟶ X')
    (w : h ▷ X ≫ ε_ X X' = Y' ◁ f ≫ ε_ Y Y') : h = pmate X' Y' f := by
  rw [recover_of_ev (X := X) h, recover_of_ev (X := X) (pmate X' Y' f), w, pmate_ev]

end

section Tensor

variable {U U' X X' Y Y' Z Z' : C} [ExactPairing U U'] [ExactPairing X X'] [ExactPairing Y Y']
  [ExactPairing Z Z']

theorem pmate_whiskerLeft (f : X ⟶ Y) :
    pmate (X' ⊗ U') (Y' ⊗ U') (U ◁ f) = pmate X' Y' f ▷ U' := by
  symm
  apply eq_pmate_of_ev
  rw [ExactPairing.tensor_evaluation, ExactPairing.tensor_evaluation]
  calc _ = 𝟙 _ ⊗≫ (pmate X' Y' f ▷ (U' ⊗ U) ≫ X' ◁ ε_ U U') ▷ X ⊗≫ ε_ X X' := by monoidal
    _ = 𝟙 _ ⊗≫ (Y' ◁ ε_ U U' ▷ X) ⊗≫ (pmate X' Y' f ▷ X ≫ ε_ X X') := by
          rw [← whisker_exchange]; monoidal
    _ = 𝟙 _ ⊗≫ (Y' ◁ (ε_ U U' ▷ X ≫ 𝟙_ C ◁ f)) ⊗≫ ε_ Y Y' := by
          rw [pmate_ev]; monoidal
    _ = 𝟙 _ ⊗≫ (Y' ◁ ((U' ⊗ U) ◁ f ≫ ε_ U U' ▷ Y)) ⊗≫ ε_ Y Y' := by
          rw [whisker_exchange]
    _ = _ := by monoidal

theorem pmate_whiskerRight (f : X ⟶ Y) :
    pmate (U' ⊗ X') (U' ⊗ Y') (f ▷ U) = U' ◁ pmate X' Y' f := by
  symm
  apply eq_pmate_of_ev
  rw [ExactPairing.tensor_evaluation, ExactPairing.tensor_evaluation]
  calc _ = 𝟙 _ ⊗≫ U' ◁ (pmate X' Y' f ▷ X ≫ ε_ X X') ▷ U ⊗≫ ε_ U U' := by monoidal
    _ = 𝟙 _ ⊗≫ U' ◁ (Y' ◁ f ≫ ε_ Y Y') ▷ U ⊗≫ ε_ U U' := by rw [pmate_ev]
    _ = _ := by monoidal

theorem pmate_associator :
    pmate (X := (X ⊗ Y) ⊗ Z) (Y := X ⊗ (Y ⊗ Z)) (Z' ⊗ (Y' ⊗ X')) ((Z' ⊗ Y') ⊗ X')
      (α_ X Y Z).hom = (α_ Z' Y' X').hom := by
  symm
  apply eq_pmate_of_ev
  simp only [ExactPairing.tensor_evaluation]
  monoidal

theorem pmate_leftUnitor :
    pmate (X := 𝟙_ C ⊗ X) (Y := X) (X' ⊗ 𝟙_ C) X' (λ_ X).hom = (ρ_ X').inv := by
  symm
  apply eq_pmate_of_ev
  simp only [ExactPairing.tensor_evaluation]
  rw [show ε_ (𝟙_ C) (𝟙_ C) = (ρ_ (𝟙_ C)).hom from rfl]
  monoidal

theorem pmate_rightUnitor :
    pmate (X := X ⊗ 𝟙_ C) (Y := X) (𝟙_ C ⊗ X') X' (ρ_ X).hom = (λ_ X').inv := by
  symm
  apply eq_pmate_of_ev
  simp only [ExactPairing.tensor_evaluation]
  rw [show ε_ (𝟙_ C) (𝟙_ C) = (ρ_ (𝟙_ C)).hom from rfl]
  monoidal

end Tensor

section Linear

variable [Preadditive C] [MonoidalPreadditive C]
variable {X X' Y Y' : C} [ExactPairing X X'] [ExactPairing Y Y']

@[simp]
theorem pmate_zero : pmate X' Y' (0 : X ⟶ Y) = 0 := by
  simp [pmate]

theorem pmate_add (f g : X ⟶ Y) : pmate X' Y' (f + g) = pmate X' Y' f + pmate X' Y' g := by
  simp [pmate]

theorem pmate_sum {J : Type*} (s : Finset J) (f : J → (X ⟶ Y)) :
    pmate X' Y' (∑ j ∈ s, f j) = ∑ j ∈ s, pmate X' Y' (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih => rw [Finset.sum_insert ha, Finset.sum_insert ha, pmate_add, ih]

theorem pmate_smul {R : Type*} [Semiring R] [Linear R C] [MonoidalLinear R C] (r : R)
    (f : X ⟶ Y) : pmate X' Y' (r • f) = r • pmate X' Y' f := by
  simp [pmate]

end Linear

end CategoryTheory
