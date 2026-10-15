import Mathlib.CategoryTheory.Monoidal.Center
import Mathlib.CategoryTheory.Monoidal.Rigid.Basic

/-!
# Rigidity of the Drinfeld centre

A natural, monoidal and unital family `Q ⊗ U ⟶ U ⊗ Q` in a rigid monoidal category is
automatically invertible, hence a half-braiding. This gives the half-braidings on duals,
and the centre of a rigid monoidal category is rigid, compatibly with the forgetful functor.
-/

universe v u

noncomputable section

namespace CategoryTheory

open MonoidalCategory

namespace Center

variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

section Basics

variable {X : C} (h : HalfBraiding X)

@[reassoc]
theorem HalfBraiding.naturality_inv {U V : C} (f : U ⟶ V) :
    f ▷ X ≫ (h.β V).inv = (h.β U).inv ≫ X ◁ f := by
  rw [Iso.eq_inv_comp, ← HalfBraiding.naturality_assoc, Iso.hom_inv_id, Category.comp_id]

theorem HalfBraiding.monoidal_inv (U V : C) :
    (h.β (U ⊗ V)).inv =
      (α_ _ _ _).hom ≫ U ◁ (h.β V).inv ≫ (α_ _ _ _).inv ≫ (h.β U).inv ▷ V ≫
        (α_ _ _ _).hom := by
  rw [← cancel_epi (h.β (U ⊗ V)).hom, Iso.hom_inv_id, HalfBraiding.monoidal]
  simp only [Category.assoc, Iso.inv_hom_id_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
    Iso.hom_inv_id, MonoidalCategory.whiskerLeft_id, Category.id_comp,
    ← comp_whiskerRight_assoc, id_whiskerRight, Iso.hom_inv_id_assoc]
  simp

theorem HalfBraiding.unit : (h.β (𝟙_ C)).hom = (ρ_ X).hom ≫ (λ_ X).inv := by
  set c := (h.β (𝟙_ C)).hom with hc
  set d : X ⟶ X := (ρ_ X).inv ≫ c ≫ (λ_ X).hom with hd
  have hcd : c = (ρ_ X).hom ≫ d ≫ (λ_ X).inv := by simp [hd]
  have key : d = d ≫ d := by
    calc d = ⊗𝟙.hom ≫ (X ◁ (λ_ (𝟙_ C)).hom ≫ c) ≫ ⊗𝟙.hom := by
          rw [hd]; monoidal
      _ = ⊗𝟙.hom ≫ ((h.β (𝟙_ C ⊗ 𝟙_ C)).hom ≫ (λ_ (𝟙_ C)).hom ▷ X) ≫ ⊗𝟙.hom := by
          rw [hc, HalfBraiding.naturality]
      _ = ⊗𝟙.hom ≫ (((α_ _ _ _).inv ≫ c ▷ 𝟙_ C ≫ (α_ _ _ _).hom ≫ 𝟙_ C ◁ c ≫
            (α_ _ _ _).inv) ≫ (λ_ (𝟙_ C)).hom ▷ X) ≫ ⊗𝟙.hom := by
          rw [HalfBraiding.monoidal]
      _ = d ≫ d := by
          rw [hcd]; monoidal
  have hiso : IsIso d := by rw [hd]; infer_instance
  have hd1 : d = 𝟙 X := by
    rw [← cancel_epi d, Category.comp_id]
    exact key.symm
  rw [hcd, hd1, Category.id_comp]

theorem HalfBraiding.unit_inv : (h.β (𝟙_ C)).inv = (λ_ X).hom ≫ (ρ_ X).inv := by
  rw [← cancel_epi (h.β (𝟙_ C)).hom, Iso.hom_inv_id, HalfBraiding.unit h]
  simp

end Basics

section Lax

variable [RigidCategory C] {Q : C} (b : ∀ U : C, Q ⊗ U ⟶ U ⊗ Q)

/-- The candidate inverse of a lax half-braiding, using left duals. -/
def laxInv (U : C) : U ⊗ Q ⟶ Q ⊗ U :=
  (ρ_ (U ⊗ Q)).inv ≫ (U ⊗ Q) ◁ η_ (ᘁU : C) U ⊗≫ U ◁ b (ᘁU : C) ▷ U ⊗≫
    ε_ (ᘁU : C) U ▷ (Q ⊗ U) ≫ (λ_ (Q ⊗ U)).hom

variable (nat : ∀ {U V : C} (f : U ⟶ V), Q ◁ f ≫ b V = b U ≫ f ▷ Q)
  (mon : ∀ U V : C, b (U ⊗ V) =
    (α_ _ _ _).inv ≫ b U ▷ V ≫ (α_ _ _ _).hom ≫ U ◁ b V ≫ (α_ _ _ _).inv)
  (unit : b (𝟙_ C) = (ρ_ Q).hom ≫ (λ_ Q).inv)

include nat mon unit in
theorem hom_laxInv (U : C) : b U ≫ laxInv b U = 𝟙 _ := by
  have h1 : b (U ⊗ (ᘁU : C)) ≫ ε_ (ᘁU : C) U ▷ Q = Q ◁ ε_ (ᘁU : C) U ≫ (ρ_ Q).hom ≫ (λ_ Q).inv := by
    rw [← unit, nat]
  calc b U ≫ laxInv b U
      = (ρ_ _).inv ≫ (Q ⊗ U) ◁ η_ (ᘁU : C) U ⊗≫ (b U ▷ (ᘁU : C) ⊗≫ U ◁ b (ᘁU : C)) ▷ U ⊗≫
          ε_ (ᘁU : C) U ▷ (Q ⊗ U) ⊗≫ 𝟙 _ := by
        simp only [laxInv, monoidalComp]
        rw [rightUnitor_inv_naturality_assoc, ← whisker_exchange_assoc]
        monoidal
    _ = (ρ_ _).inv ≫ (Q ⊗ U) ◁ η_ (ᘁU : C) U ⊗≫ (b (U ⊗ (ᘁU : C)) ≫ ε_ (ᘁU : C) U ▷ Q) ▷ U ⊗≫ 𝟙 _ := by
        rw [mon]
        monoidal
    _ = 𝟙 _ ⊗≫ Q ◁ (U ◁ η_ (ᘁU : C) U ⊗≫ ε_ (ᘁU : C) U ▷ U) ⊗≫ 𝟙 _ := by
        rw [h1]
        monoidal
    _ = 𝟙 _ := by
        rw [ExactPairing.coevaluation_evaluation'']
        monoidal

include nat mon unit in
theorem laxInv_hom (U : C) : laxInv b U ≫ b U = 𝟙 _ := by
  have h1 : Q ◁ η_ (ᘁU : C) U ≫ b ((ᘁU : C) ⊗ U) = (ρ_ Q).hom ≫ (λ_ Q).inv ≫ η_ (ᘁU : C) U ▷ Q := by
    rw [nat, unit, Category.assoc]
  calc laxInv b U ≫ b U
      = 𝟙 _ ⊗≫ U ◁ (Q ◁ η_ (ᘁU : C) U ⊗≫ (b (ᘁU : C) ▷ U ⊗≫ (ᘁU : C) ◁ b U)) ⊗≫
          ε_ (ᘁU : C) U ▷ (U ⊗ Q) ⊗≫ 𝟙 _ := by
        simp only [laxInv, monoidalComp, Category.assoc]
        rw [← leftUnitor_naturality, ← whisker_exchange_assoc]
        monoidal
    _ = 𝟙 _ ⊗≫ U ◁ (Q ◁ η_ (ᘁU : C) U ≫ b ((ᘁU : C) ⊗ U)) ⊗≫
          ε_ (ᘁU : C) U ▷ (U ⊗ Q) ⊗≫ 𝟙 _ := by
        rw [mon]
        monoidal
    _ = 𝟙 _ ⊗≫ (U ◁ η_ (ᘁU : C) U ⊗≫ ε_ (ᘁU : C) U ▷ U) ▷ Q ⊗≫ 𝟙 _ := by
        rw [h1]
        monoidal
    _ = 𝟙 _ := by
        rw [ExactPairing.coevaluation_evaluation'']
        monoidal

/-- A lax half-braiding in a rigid category is a half-braiding. -/
@[simps]
def HalfBraiding.ofLax : HalfBraiding Q where
  β U :=
    { hom := b U
      inv := laxInv b U
      hom_inv_id := hom_laxInv b nat mon unit U
      inv_hom_id := laxInv_hom b nat mon unit U }
  monoidal := mon
  naturality := nat

end Lax

section RightDual

variable [RigidCategory C] {X : C} (h : HalfBraiding X)

/-- The half-braiding of the right dual (before inversion). -/
def rdBraid (U : C) : (Xᘁ : C) ⊗ U ⟶ U ⊗ (Xᘁ : C) :=
  (ρ_ _).inv ≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ⊗≫ (Xᘁ : C) ◁ (h.β U).inv ▷ (Xᘁ : C) ⊗≫
    ε_ X (Xᘁ : C) ▷ (U ⊗ (Xᘁ : C)) ≫ (λ_ _).hom

theorem rdBraid_eq (U : C) : rdBraid h U =
    𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ⊗≫ ((Xᘁ : C) ◁ (h.β U).inv ⊗≫ ε_ X (Xᘁ : C) ▷ U) ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by
  simp only [rdBraid]; monoidal

theorem rdBraid_nat {U V : C} (f : U ⟶ V) : (Xᘁ : C) ◁ f ≫ rdBraid h V = rdBraid h U ≫ f ▷ (Xᘁ : C) := by
  calc (Xᘁ : C) ◁ f ≫ rdBraid h V
      = 𝟙 _ ⊗≫ (((Xᘁ : C) ◁ f) ▷ 𝟙_ C ≫ ((Xᘁ : C) ⊗ V) ◁ η_ X (Xᘁ : C)) ⊗≫ (Xᘁ : C) ◁ (h.β V).inv ▷ (Xᘁ : C) ⊗≫
          ε_ X (Xᘁ : C) ▷ (V ⊗ (Xᘁ : C)) ⊗≫ 𝟙 _ := by simp only [rdBraid]; monoidal
    _ = 𝟙 _ ⊗≫ (((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ≫ ((Xᘁ : C) ◁ f) ▷ (X ⊗ (Xᘁ : C))) ⊗≫ (Xᘁ : C) ◁ (h.β V).inv ▷ (Xᘁ : C) ⊗≫
          ε_ X (Xᘁ : C) ▷ (V ⊗ (Xᘁ : C)) ⊗≫ 𝟙 _ := by rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ⊗≫ (Xᘁ : C) ◁ (f ▷ X ≫ (h.β V).inv) ▷ (Xᘁ : C) ⊗≫
          ε_ X (Xᘁ : C) ▷ (V ⊗ (Xᘁ : C)) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ⊗≫ (Xᘁ : C) ◁ ((h.β U).inv ≫ X ◁ f) ▷ (Xᘁ : C) ⊗≫
          ε_ X (Xᘁ : C) ▷ (V ⊗ (Xᘁ : C)) ⊗≫ 𝟙 _ := by rw [HalfBraiding.naturality_inv]
    _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ⊗≫ (Xᘁ : C) ◁ (h.β U).inv ▷ (Xᘁ : C) ⊗≫
          (((Xᘁ : C) ⊗ X) ◁ (f ▷ (Xᘁ : C)) ≫ ε_ X (Xᘁ : C) ▷ (V ⊗ (Xᘁ : C))) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ⊗≫ (Xᘁ : C) ◁ (h.β U).inv ▷ (Xᘁ : C) ⊗≫
          (ε_ X (Xᘁ : C) ▷ (U ⊗ (Xᘁ : C)) ≫ 𝟙_ C ◁ (f ▷ (Xᘁ : C))) ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = rdBraid h U ≫ f ▷ (Xᘁ : C) := by simp only [rdBraid]; monoidal

theorem rdBraid_unit : rdBraid h (𝟙_ C) = (ρ_ _).hom ≫ (λ_ _).inv := by
  rw [rdBraid_eq, HalfBraiding.unit_inv]
  calc _ = 𝟙 _ ⊗≫ ((Xᘁ : C) ◁ η_ X (Xᘁ : C) ⊗≫ ε_ X (Xᘁ : C) ▷ (Xᘁ : C)) ⊗≫ 𝟙 _ := by monoidal
    _ = _ := by rw [ExactPairing.coevaluation_evaluation'']; try monoidal

theorem rdBraid_mon (U V : C) : rdBraid h (U ⊗ V) =
    (α_ _ _ _).inv ≫ rdBraid h U ▷ V ≫ (α_ _ _ _).hom ≫ U ◁ rdBraid h V ≫ (α_ _ _ _).inv := by
  symm
  calc (α_ _ _ _).inv ≫ rdBraid h U ▷ V ≫ (α_ _ _ _).hom ≫ U ◁ rdBraid h V ≫ (α_ _ _ _).inv
      = 𝟙 _ ⊗≫ ((rdBraid h U ▷ V) ▷ 𝟙_ C ≫ ((U ⊗ (Xᘁ : C)) ⊗ V) ◁ η_ X (Xᘁ : C)) ⊗≫
          U ◁ ((Xᘁ : C) ◁ (h.β V).inv ⊗≫ ε_ X (Xᘁ : C) ▷ V) ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by
        rw [rdBraid_eq h V]; monoidal
    _ = 𝟙 _ ⊗≫ ((((Xᘁ : C) ⊗ U) ⊗ V) ◁ η_ X (Xᘁ : C) ≫ (rdBraid h U ▷ V) ▷ (X ⊗ (Xᘁ : C))) ⊗≫
          U ◁ ((Xᘁ : C) ◁ (h.β V).inv ⊗≫ ε_ X (Xᘁ : C) ▷ V) ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by
        rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ (((Xᘁ : C) ⊗ U) ⊗ V) ◁ η_ X (Xᘁ : C) ⊗≫
          (rdBraid h U ▷ (V ⊗ X) ≫ (U ⊗ (Xᘁ : C)) ◁ (h.β V).inv) ▷ (Xᘁ : C) ⊗≫
          U ◁ ε_ X (Xᘁ : C) ▷ V ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (((Xᘁ : C) ⊗ U) ⊗ V) ◁ η_ X (Xᘁ : C) ⊗≫
          (((Xᘁ : C) ⊗ U) ◁ (h.β V).inv ≫ rdBraid h U ▷ (X ⊗ V)) ▷ (Xᘁ : C) ⊗≫
          U ◁ ε_ X (Xᘁ : C) ▷ V ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ (((Xᘁ : C) ⊗ U) ⊗ V) ◁ η_ X (Xᘁ : C) ⊗≫ ((Xᘁ : C) ⊗ U) ◁ (h.β V).inv ▷ (Xᘁ : C) ⊗≫
          ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ▷ (X ⊗ V ⊗ (Xᘁ : C)) ⊗≫
          (((Xᘁ : C) ◁ (h.β U).inv ⊗≫ ε_ X (Xᘁ : C) ▷ U) ▷ ((Xᘁ : C) ⊗ X) ≫ (𝟙_ C ⊗ U) ◁ ε_ X (Xᘁ : C)) ▷ (V ⊗ (Xᘁ : C))
          ⊗≫ 𝟙 _ := by
        rw [rdBraid_eq h U]; monoidal
    _ = 𝟙 _ ⊗≫ (((Xᘁ : C) ⊗ U) ⊗ V) ◁ η_ X (Xᘁ : C) ⊗≫ ((Xᘁ : C) ⊗ U) ◁ (h.β V).inv ▷ (Xᘁ : C) ⊗≫
          ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ▷ (X ⊗ V ⊗ (Xᘁ : C)) ⊗≫
          (((Xᘁ : C) ⊗ U ⊗ X) ◁ ε_ X (Xᘁ : C) ≫ ((Xᘁ : C) ◁ (h.β U).inv ⊗≫ ε_ X (Xᘁ : C) ▷ U) ▷ 𝟙_ C) ▷ (V ⊗ (Xᘁ : C))
          ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ (((Xᘁ : C) ⊗ U) ⊗ V) ◁ η_ X (Xᘁ : C) ⊗≫ ((Xᘁ : C) ⊗ U) ◁ (h.β V).inv ▷ (Xᘁ : C) ⊗≫
          ((Xᘁ : C) ⊗ U) ◁ (η_ X (Xᘁ : C) ▷ X ⊗≫ X ◁ ε_ X (Xᘁ : C)) ▷ (V ⊗ (Xᘁ : C)) ⊗≫
          ((Xᘁ : C) ◁ (h.β U).inv ⊗≫ ε_ X (Xᘁ : C) ▷ U) ▷ (V ⊗ (Xᘁ : C)) ⊗≫ 𝟙 _ := by monoidal
    _ = rdBraid h (U ⊗ V) := by
        rw [ExactPairing.evaluation_coevaluation'', rdBraid_eq h (U ⊗ V),
          HalfBraiding.monoidal_inv]
        monoidal

/-- The central object with underlying object `X` and half-braiding `h`. -/
abbrev obj : Center C := ⟨X, h⟩

/-- The right dual of a central object. -/
def rightDualObj : Center C :=
  ⟨(Xᘁ : C), HalfBraiding.ofLax (rdBraid h) (rdBraid_nat h) (rdBraid_mon h) (rdBraid_unit h)⟩

theorem rd_coev_comm (U : C) :
    η_ X (Xᘁ : C) ▷ U ≫ (α_ _ _ _).hom ≫ X ◁ rdBraid h U ≫ (α_ _ _ _).inv ≫
      (h.β U).hom ▷ (Xᘁ : C) ≫ (α_ _ _ _).hom =
    ((λ_ U).hom ≫ (ρ_ U).inv) ≫ U ◁ η_ X (Xᘁ : C) := by
  calc _ = 𝟙 _ ⊗≫ ((η_ X (Xᘁ : C) ▷ U) ▷ 𝟙_ C ≫ ((X ⊗ (Xᘁ : C)) ⊗ U) ◁ η_ X (Xᘁ : C)) ⊗≫
        X ◁ (Xᘁ : C) ◁ (h.β U).inv ▷ (Xᘁ : C) ⊗≫ X ◁ ε_ X (Xᘁ : C) ▷ U ▷ (Xᘁ : C) ⊗≫
        (h.β U).hom ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by
          rw [rdBraid_eq]; monoidal
    _ = 𝟙 _ ⊗≫ ((𝟙_ C ⊗ U) ◁ η_ X (Xᘁ : C) ≫ (η_ X (Xᘁ : C) ▷ U) ▷ (X ⊗ (Xᘁ : C))) ⊗≫
        X ◁ (Xᘁ : C) ◁ (h.β U).inv ▷ (Xᘁ : C) ⊗≫ X ◁ ε_ X (Xᘁ : C) ▷ U ▷ (Xᘁ : C) ⊗≫
        (h.β U).hom ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ U ◁ η_ X (Xᘁ : C) ⊗≫
        (η_ X (Xᘁ : C) ▷ (U ⊗ X) ≫ (X ⊗ (Xᘁ : C)) ◁ (h.β U).inv) ▷ (Xᘁ : C) ⊗≫
        X ◁ ε_ X (Xᘁ : C) ▷ U ▷ (Xᘁ : C) ⊗≫ (h.β U).hom ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ U ◁ η_ X (Xᘁ : C) ⊗≫
        (𝟙_ C ◁ (h.β U).inv ≫ η_ X (Xᘁ : C) ▷ (X ⊗ U)) ▷ (Xᘁ : C) ⊗≫
        X ◁ ε_ X (Xᘁ : C) ▷ U ▷ (Xᘁ : C) ⊗≫ (h.β U).hom ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by
          rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ U ◁ η_ X (Xᘁ : C) ⊗≫ (h.β U).inv ▷ (Xᘁ : C) ⊗≫
        (η_ X (Xᘁ : C) ▷ X ⊗≫ X ◁ ε_ X (Xᘁ : C)) ▷ U ▷ (Xᘁ : C) ⊗≫
        (h.β U).hom ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ U ◁ η_ X (Xᘁ : C) ⊗≫ ((h.β U).inv ≫ (h.β U).hom) ▷ (Xᘁ : C) ⊗≫ 𝟙 _ := by
          rw [ExactPairing.evaluation_coevaluation'']; monoidal
    _ = _ := by rw [Iso.inv_hom_id]; monoidal

theorem rd_ev_comm (U : C) :
    ε_ X (Xᘁ : C) ▷ U ≫ ((λ_ U).hom ≫ (ρ_ U).inv) =
    ((α_ _ _ _).hom ≫ (Xᘁ : C) ◁ (h.β U).hom ≫ (α_ _ _ _).inv ≫ rdBraid h U ▷ X ≫
      (α_ _ _ _).hom) ≫ U ◁ ε_ X (Xᘁ : C) := by
  symm
  calc _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β U).hom ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ▷ X ⊗≫
        ((Xᘁ : C) ◁ (h.β U).inv) ▷ ((Xᘁ : C) ⊗ X) ⊗≫
        (ε_ X (Xᘁ : C) ▷ (U ⊗ ((Xᘁ : C) ⊗ X)) ≫ 𝟙_ C ◁ (U ◁ ε_ X (Xᘁ : C))) ⊗≫ 𝟙 _ := by
          rw [rdBraid_eq]; monoidal
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β U).hom ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ▷ X ⊗≫
        ((Xᘁ : C) ◁ (h.β U).inv) ▷ ((Xᘁ : C) ⊗ X) ⊗≫
        (((Xᘁ : C) ⊗ X) ◁ (U ◁ ε_ X (Xᘁ : C)) ≫ ε_ X (Xᘁ : C) ▷ (U ⊗ 𝟙_ C)) ⊗≫ 𝟙 _ := by
          rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β U).hom ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ▷ X ⊗≫
        (((Xᘁ : C) ◁ (h.β U).inv) ▷ ((Xᘁ : C) ⊗ X) ≫ ((Xᘁ : C) ⊗ (X ⊗ U)) ◁ ε_ X (Xᘁ : C)) ⊗≫
        ε_ X (Xᘁ : C) ▷ U ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β U).hom ⊗≫ ((Xᘁ : C) ⊗ U) ◁ η_ X (Xᘁ : C) ▷ X ⊗≫
        (((Xᘁ : C) ⊗ (U ⊗ X)) ◁ ε_ X (Xᘁ : C) ≫ ((Xᘁ : C) ◁ (h.β U).inv) ▷ 𝟙_ C) ⊗≫
        ε_ X (Xᘁ : C) ▷ U ⊗≫ 𝟙 _ := by rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ (h.β U).hom ⊗≫
        ((Xᘁ : C) ⊗ U) ◁ (η_ X (Xᘁ : C) ▷ X ⊗≫ X ◁ ε_ X (Xᘁ : C)) ⊗≫
        (Xᘁ : C) ◁ (h.β U).inv ⊗≫ ε_ X (Xᘁ : C) ▷ U ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (Xᘁ : C) ◁ ((h.β U).hom ≫ (h.β U).inv) ⊗≫ ε_ X (Xᘁ : C) ▷ U ⊗≫ 𝟙 _ := by
          rw [ExactPairing.evaluation_coevaluation'']; monoidal
    _ = _ := by rw [Iso.hom_inv_id]; monoidal

/-- The right dual of a central object. -/
instance rightDualPairing : ExactPairing (obj h) (rightDualObj h) where
  coevaluation' := ⟨η_ X (Xᘁ : C), fun U => rd_coev_comm h U⟩
  evaluation' := ⟨ε_ X (Xᘁ : C), fun U => rd_ev_comm h U⟩
  coevaluation_evaluation' := by
    ext
    simp only [comp_f, whiskerLeft_f, whiskerRight_f, associator_inv_f, rightUnitor_hom_f,
      leftUnitor_inv_f]
    exact ExactPairing.coevaluation_evaluation X (Xᘁ : C)
  evaluation_coevaluation' := by
    ext
    simp only [comp_f, whiskerLeft_f, whiskerRight_f, associator_hom_f, rightUnitor_inv_f,
      leftUnitor_hom_f]
    exact ExactPairing.evaluation_coevaluation X (Xᘁ : C)

end RightDual

end Center

end CategoryTheory

namespace CategoryTheory

open MonoidalCategory

namespace Center

variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

section Lax'

variable [RigidCategory C] {Q : C} (c : ∀ U : C, U ⊗ Q ⟶ Q ⊗ U)

/-- The candidate inverse of a lax inverse half-braiding, using right duals. -/
def laxInv' (U : C) : Q ⊗ U ⟶ U ⊗ Q :=
  (λ_ (Q ⊗ U)).inv ≫ η_ U (Uᘁ : C) ▷ (Q ⊗ U) ⊗≫ U ◁ c (Uᘁ : C) ▷ U ⊗≫
    (U ⊗ Q) ◁ ε_ U (Uᘁ : C) ≫ (ρ_ (U ⊗ Q)).hom

variable (nat : ∀ {U V : C} (f : U ⟶ V), f ▷ Q ≫ c V = c U ≫ Q ◁ f)
  (mon : ∀ U V : C, c (U ⊗ V) =
    (α_ _ _ _).hom ≫ U ◁ c V ≫ (α_ _ _ _).inv ≫ c U ▷ V ≫ (α_ _ _ _).hom)
  (unit : c (𝟙_ C) = (λ_ Q).hom ≫ (ρ_ Q).inv)

include nat mon unit in
theorem c_laxInv' (U : C) : c U ≫ laxInv' c U = 𝟙 _ := by
  have h1 : c ((Uᘁ : C) ⊗ U) ≫ Q ◁ ε_ U (Uᘁ : C) =
      ε_ U (Uᘁ : C) ▷ Q ≫ (λ_ Q).hom ≫ (ρ_ Q).inv := by
    rw [← unit, nat]
  calc c U ≫ laxInv' c U
      = (λ_ _).inv ≫ η_ U (Uᘁ : C) ▷ (U ⊗ Q) ⊗≫
          U ◁ ((Uᘁ : C) ◁ c U ⊗≫ c (Uᘁ : C) ▷ U) ⊗≫ (U ⊗ Q) ◁ ε_ U (Uᘁ : C) ⊗≫ 𝟙 _ := by
        simp only [laxInv', monoidalComp]
        rw [leftUnitor_inv_naturality_assoc, whisker_exchange_assoc]
        monoidal
    _ = (λ_ _).inv ≫ η_ U (Uᘁ : C) ▷ (U ⊗ Q) ⊗≫
          U ◁ (c ((Uᘁ : C) ⊗ U) ≫ Q ◁ ε_ U (Uᘁ : C)) ⊗≫ 𝟙 _ := by
        rw [mon]
        monoidal
    _ = 𝟙 _ ⊗≫ (η_ U (Uᘁ : C) ▷ U ⊗≫ U ◁ ε_ U (Uᘁ : C)) ▷ Q ⊗≫ 𝟙 _ := by
        rw [h1]
        monoidal
    _ = 𝟙 _ := by
        rw [ExactPairing.evaluation_coevaluation'']
        monoidal

include nat mon unit in
theorem laxInv'_c (U : C) : laxInv' c U ≫ c U = 𝟙 _ := by
  have h1 : η_ U (Uᘁ : C) ▷ Q ≫ c (U ⊗ (Uᘁ : C)) =
      (λ_ Q).hom ≫ (ρ_ Q).inv ≫ Q ◁ η_ U (Uᘁ : C) := by
    rw [nat, unit, Category.assoc]
  calc laxInv' c U ≫ c U
      = 𝟙 _ ⊗≫ (η_ U (Uᘁ : C) ▷ Q ⊗≫ (U ◁ c (Uᘁ : C) ⊗≫ c U ▷ (Uᘁ : C))) ▷ U ⊗≫
          (Q ⊗ U) ◁ ε_ U (Uᘁ : C) ⊗≫ 𝟙 _ := by
        simp only [laxInv', monoidalComp, Category.assoc]
        rw [← rightUnitor_naturality, whisker_exchange_assoc]
        monoidal
    _ = 𝟙 _ ⊗≫ (η_ U (Uᘁ : C) ▷ Q ≫ c (U ⊗ (Uᘁ : C))) ▷ U ⊗≫
          (Q ⊗ U) ◁ ε_ U (Uᘁ : C) ⊗≫ 𝟙 _ := by
        rw [mon]
        monoidal
    _ = 𝟙 _ ⊗≫ Q ◁ (η_ U (Uᘁ : C) ▷ U ⊗≫ U ◁ ε_ U (Uᘁ : C)) ⊗≫ 𝟙 _ := by
        rw [h1]
        monoidal
    _ = 𝟙 _ := by
        rw [ExactPairing.evaluation_coevaluation'']
        monoidal

include nat mon unit in
theorem isIso_lax (U : C) : IsIso (c U) :=
  ⟨⟨laxInv' c U, c_laxInv' c nat mon unit U, laxInv'_c c nat mon unit U⟩⟩

/-- A lax inverse half-braiding in a rigid category gives a half-braiding. -/
@[simps]
def HalfBraiding.ofLax' : HalfBraiding Q where
  β U :=
    { hom := laxInv' c U
      inv := c U
      hom_inv_id := laxInv'_c c nat mon unit U
      inv_hom_id := c_laxInv' c nat mon unit U }
  monoidal U V := by
    have := isIso_lax c nat mon unit (U ⊗ V)
    dsimp only
    rw [← cancel_mono (c (U ⊗ V)), laxInv'_c c nat mon unit, mon]
    simp only [Category.assoc, Iso.inv_hom_id_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
      laxInv'_c c nat mon unit, MonoidalCategory.whiskerLeft_id, Category.id_comp]
    rw [Iso.hom_inv_id_assoc, ← comp_whiskerRight_assoc, laxInv'_c c nat mon unit]
    simp
  naturality {U V} f := by
    have := isIso_lax c nat mon unit V
    have := isIso_lax c nat mon unit U
    dsimp only
    rw [← cancel_mono (c V), Category.assoc, laxInv'_c c nat mon unit, Category.comp_id,
      Category.assoc, nat, ← Category.assoc, laxInv'_c c nat mon unit, Category.id_comp]

end Lax'

end Center

end CategoryTheory

namespace CategoryTheory

open MonoidalCategory

namespace Center

variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

theorem comm_of_inv {A B : Center C} (f : A.1 ⟶ B.1) (U : C)
    (w : (A.2.β U).inv ≫ f ▷ U = U ◁ f ≫ (B.2.β U).inv) :
    f ▷ U ≫ (B.2.β U).hom = (A.2.β U).hom ≫ U ◁ f := by
  rw [← cancel_epi (A.2.β U).inv, Iso.inv_hom_id_assoc, ← Category.assoc, w, Category.assoc,
    Iso.inv_hom_id, Category.comp_id]

section LeftDual

variable [RigidCategory C] {X : C} (h : HalfBraiding X)

/-- The inverse half-braiding of the left dual. -/
def ldBraid (U : C) : U ⊗ (ᘁX : C) ⟶ (ᘁX : C) ⊗ U :=
  (λ_ _).inv ≫ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫ (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ⊗≫
    ((ᘁX : C) ⊗ U) ◁ ε_ (ᘁX : C) X ≫ (ρ_ _).hom

theorem ldBraid_eq (U : C) : ldBraid h U =
    𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫
      (ᘁX : C) ◁ ((h.β U).hom ▷ (ᘁX : C) ⊗≫ U ◁ ε_ (ᘁX : C) X) ⊗≫ 𝟙 _ := by
  simp only [ldBraid]; monoidal

theorem ldBraid_nat {U V : C} (f : U ⟶ V) :
    f ▷ (ᘁX : C) ≫ ldBraid h V = ldBraid h U ≫ (ᘁX : C) ◁ f := by
  calc f ▷ (ᘁX : C) ≫ ldBraid h V
      = 𝟙 _ ⊗≫ (𝟙_ C ◁ (f ▷ (ᘁX : C)) ≫ η_ (ᘁX : C) X ▷ (V ⊗ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ (h.β V).hom ▷ (ᘁX : C) ⊗≫ ((ᘁX : C) ⊗ V) ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by
        simp only [ldBraid]; monoidal
    _ = 𝟙 _ ⊗≫ (η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ≫ ((ᘁX : C) ⊗ X) ◁ (f ▷ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ (h.β V).hom ▷ (ᘁX : C) ⊗≫ ((ᘁX : C) ⊗ V) ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by
        rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫ (ᘁX : C) ◁ (X ◁ f ≫ (h.β V).hom) ▷ (ᘁX : C) ⊗≫
          ((ᘁX : C) ⊗ V) ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫ (ᘁX : C) ◁ ((h.β U).hom ≫ f ▷ X) ▷ (ᘁX : C) ⊗≫
          ((ᘁX : C) ⊗ V) ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by rw [HalfBraiding.naturality]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫ (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ⊗≫
          (((ᘁX : C) ◁ f) ▷ (X ⊗ (ᘁX : C)) ≫ ((ᘁX : C) ⊗ V) ◁ ε_ (ᘁX : C) X) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫ (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ⊗≫
          (((ᘁX : C) ⊗ U) ◁ ε_ (ᘁX : C) X ≫ ((ᘁX : C) ◁ f) ▷ 𝟙_ C) ⊗≫ 𝟙 _ := by
        rw [← whisker_exchange]
    _ = ldBraid h U ≫ (ᘁX : C) ◁ f := by simp only [ldBraid]; monoidal

theorem ldBraid_unit : ldBraid h (𝟙_ C) = (λ_ _).hom ≫ (ρ_ _).inv := by
  rw [ldBraid_eq, HalfBraiding.unit]
  calc _ = 𝟙 _ ⊗≫ (η_ (ᘁX : C) X ▷ (ᘁX : C) ⊗≫ (ᘁX : C) ◁ ε_ (ᘁX : C) X) ⊗≫ 𝟙 _ := by monoidal
    _ = _ := by rw [ExactPairing.evaluation_coevaluation'']; try monoidal

theorem ldBraid_mon (U V : C) : ldBraid h (U ⊗ V) =
    (α_ _ _ _).hom ≫ U ◁ ldBraid h V ≫ (α_ _ _ _).inv ≫ ldBraid h U ▷ V ≫ (α_ _ _ _).hom := by
  symm
  calc (α_ _ _ _).hom ≫ U ◁ ldBraid h V ≫ (α_ _ _ _).inv ≫ ldBraid h U ▷ V ≫ (α_ _ _ _).hom
      = 𝟙 _ ⊗≫ (𝟙_ C ◁ (U ◁ ldBraid h V) ≫ η_ (ᘁX : C) X ▷ (U ⊗ ((ᘁX : C) ⊗ V))) ⊗≫
          (ᘁX : C) ◁ ((h.β U).hom ▷ (ᘁX : C) ⊗≫ U ◁ ε_ (ᘁX : C) X) ▷ V ⊗≫ 𝟙 _ := by
        rw [ldBraid_eq h U]; monoidal
    _ = 𝟙 _ ⊗≫ (η_ (ᘁX : C) X ▷ (U ⊗ (V ⊗ (ᘁX : C))) ≫ ((ᘁX : C) ⊗ X) ◁ (U ◁ ldBraid h V)) ⊗≫
          (ᘁX : C) ◁ ((h.β U).hom ▷ (ᘁX : C) ⊗≫ U ◁ ε_ (ᘁX : C) X) ▷ V ⊗≫ 𝟙 _ := by
        rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (V ⊗ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ ((X ⊗ U) ◁ ldBraid h V ≫ (h.β U).hom ▷ ((ᘁX : C) ⊗ V)) ⊗≫
          (ᘁX : C) ◁ U ◁ ε_ (ᘁX : C) X ▷ V ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (V ⊗ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ ((h.β U).hom ▷ (V ⊗ (ᘁX : C)) ≫ (U ⊗ X) ◁ ldBraid h V) ⊗≫
          (ᘁX : C) ◁ U ◁ ε_ (ᘁX : C) X ▷ V ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (V ⊗ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ (h.β U).hom ▷ (V ⊗ (ᘁX : C)) ⊗≫
          (ᘁX : C) ◁ U ◁ X ◁ η_ (ᘁX : C) X ▷ (V ⊗ (ᘁX : C)) ⊗≫
          (ᘁX : C) ◁ U ◁ ((X ⊗ (ᘁX : C)) ◁ ((h.β V).hom ▷ (ᘁX : C) ⊗≫ V ◁ ε_ (ᘁX : C) X) ≫
            ε_ (ᘁX : C) X ▷ (V ⊗ 𝟙_ C)) ⊗≫ 𝟙 _ := by
        rw [ldBraid_eq h V]; monoidal
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (V ⊗ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ (h.β U).hom ▷ (V ⊗ (ᘁX : C)) ⊗≫
          (ᘁX : C) ◁ U ◁ X ◁ η_ (ᘁX : C) X ▷ (V ⊗ (ᘁX : C)) ⊗≫
          (ᘁX : C) ◁ U ◁ (ε_ (ᘁX : C) X ▷ ((X ⊗ V) ⊗ (ᘁX : C)) ≫
            𝟙_ C ◁ ((h.β V).hom ▷ (ᘁX : C) ⊗≫ V ◁ ε_ (ᘁX : C) X)) ⊗≫ 𝟙 _ := by
        rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ (U ⊗ (V ⊗ (ᘁX : C))) ⊗≫
          (ᘁX : C) ◁ (h.β U).hom ▷ (V ⊗ (ᘁX : C)) ⊗≫
          (ᘁX : C) ◁ U ◁ (X ◁ η_ (ᘁX : C) X ⊗≫ ε_ (ᘁX : C) X ▷ X) ▷ (V ⊗ (ᘁX : C)) ⊗≫
          (ᘁX : C) ◁ U ◁ (h.β V).hom ▷ (ᘁX : C) ⊗≫ (ᘁX : C) ◁ U ◁ V ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by
        monoidal
    _ = ldBraid h (U ⊗ V) := by
        rw [ExactPairing.coevaluation_evaluation'', ldBraid_eq h (U ⊗ V), HalfBraiding.monoidal]
        monoidal

/-- The left dual of a central object. -/
def leftDualObj : Center C :=
  ⟨(ᘁX : C), HalfBraiding.ofLax' (ldBraid h) (ldBraid_nat h) (ldBraid_mon h) (ldBraid_unit h)⟩

theorem ld_coev (U : C) :
    ((ρ_ U).hom ≫ (λ_ U).inv) ≫ η_ (ᘁX : C) X ▷ U =
    U ◁ η_ (ᘁX : C) X ≫ ((α_ _ _ _).inv ≫ ldBraid h U ▷ X ≫ (α_ _ _ _).hom ≫
      (ᘁX : C) ◁ (h.β U).inv ≫ (α_ _ _ _).inv) := by
  symm
  calc _ = 𝟙 _ ⊗≫ (𝟙_ C ◁ (U ◁ η_ (ᘁX : C) X) ≫ η_ (ᘁX : C) X ▷ (U ⊗ ((ᘁX : C) ⊗ X))) ⊗≫
        (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ▷ X ⊗≫ (ᘁX : C) ◁ U ◁ ε_ (ᘁX : C) X ▷ X ⊗≫
        (ᘁX : C) ◁ (h.β U).inv ⊗≫ 𝟙 _ := by
          rw [ldBraid_eq]; monoidal
    _ = 𝟙 _ ⊗≫ (η_ (ᘁX : C) X ▷ (U ⊗ 𝟙_ C) ≫ ((ᘁX : C) ⊗ X) ◁ (U ◁ η_ (ᘁX : C) X)) ⊗≫
        (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ▷ X ⊗≫ (ᘁX : C) ◁ U ◁ ε_ (ᘁX : C) X ▷ X ⊗≫
        (ᘁX : C) ◁ (h.β U).inv ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ U ⊗≫
        (ᘁX : C) ◁ ((X ⊗ U) ◁ η_ (ᘁX : C) X ≫ (h.β U).hom ▷ ((ᘁX : C) ⊗ X)) ⊗≫
        (ᘁX : C) ◁ U ◁ ε_ (ᘁX : C) X ▷ X ⊗≫ (ᘁX : C) ◁ (h.β U).inv ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ U ⊗≫
        (ᘁX : C) ◁ ((h.β U).hom ▷ 𝟙_ C ≫ (U ⊗ X) ◁ η_ (ᘁX : C) X) ⊗≫
        (ᘁX : C) ◁ U ◁ ε_ (ᘁX : C) X ▷ X ⊗≫ (ᘁX : C) ◁ (h.β U).inv ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ U ⊗≫ (ᘁX : C) ◁ (h.β U).hom ⊗≫
        (ᘁX : C) ◁ U ◁ (X ◁ η_ (ᘁX : C) X ⊗≫ ε_ (ᘁX : C) X ▷ X) ⊗≫
        (ᘁX : C) ◁ (h.β U).inv ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ η_ (ᘁX : C) X ▷ U ⊗≫ (ᘁX : C) ◁ ((h.β U).hom ≫ (h.β U).inv) ⊗≫ 𝟙 _ := by
          rw [ExactPairing.coevaluation_evaluation'']; monoidal
    _ = _ := by rw [Iso.hom_inv_id]; monoidal

theorem ld_ev (U : C) :
    ((α_ _ _ _).inv ≫ (h.β U).inv ▷ (ᘁX : C) ≫ (α_ _ _ _).hom ≫ X ◁ ldBraid h U ≫
      (α_ _ _ _).inv) ≫ ε_ (ᘁX : C) X ▷ U =
    U ◁ ε_ (ᘁX : C) X ≫ ((ρ_ U).hom ≫ (λ_ U).inv) := by
  calc _ = 𝟙 _ ⊗≫ (h.β U).inv ▷ (ᘁX : C) ⊗≫ X ◁ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫
        X ◁ (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ⊗≫
        ((X ⊗ (ᘁX : C)) ◁ (U ◁ ε_ (ᘁX : C) X) ≫ ε_ (ᘁX : C) X ▷ (U ⊗ 𝟙_ C)) ⊗≫ 𝟙 _ := by
          rw [ldBraid_eq]; monoidal
    _ = 𝟙 _ ⊗≫ (h.β U).inv ▷ (ᘁX : C) ⊗≫ X ◁ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫
        X ◁ (ᘁX : C) ◁ (h.β U).hom ▷ (ᘁX : C) ⊗≫
        (ε_ (ᘁX : C) X ▷ (U ⊗ (X ⊗ (ᘁX : C))) ≫ 𝟙_ C ◁ (U ◁ ε_ (ᘁX : C) X)) ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ (h.β U).inv ▷ (ᘁX : C) ⊗≫ X ◁ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫
        ((X ⊗ (ᘁX : C)) ◁ ((h.β U).hom ▷ (ᘁX : C)) ≫ ε_ (ᘁX : C) X ▷ ((U ⊗ X) ⊗ (ᘁX : C))) ⊗≫
        U ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (h.β U).inv ▷ (ᘁX : C) ⊗≫ X ◁ η_ (ᘁX : C) X ▷ (U ⊗ (ᘁX : C)) ⊗≫
        (ε_ (ᘁX : C) X ▷ ((X ⊗ U) ⊗ (ᘁX : C)) ≫ 𝟙_ C ◁ ((h.β U).hom ▷ (ᘁX : C))) ⊗≫
        U ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ (h.β U).inv ▷ (ᘁX : C) ⊗≫
        (X ◁ η_ (ᘁX : C) X ⊗≫ ε_ (ᘁX : C) X ▷ X) ▷ U ▷ (ᘁX : C) ⊗≫
        (h.β U).hom ▷ (ᘁX : C) ⊗≫ U ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ ((h.β U).inv ≫ (h.β U).hom) ▷ (ᘁX : C) ⊗≫ U ◁ ε_ (ᘁX : C) X ⊗≫ 𝟙 _ := by
          rw [ExactPairing.coevaluation_evaluation'']; monoidal
    _ = _ := by rw [Iso.inv_hom_id]; monoidal

theorem leftDual_tensor_inv (U : C) : ((leftDualObj h ⊗ obj h).2.β U).inv =
    (α_ _ _ _).inv ≫ ldBraid h U ▷ X ≫ (α_ _ _ _).hom ≫
      (ᘁX : C) ◁ (h.β U).inv ≫ (α_ _ _ _).inv := by
  refine Eq.trans (b := ((((α_ _ _ _).inv ≫ ldBraid h U ▷ X) ≫ (α_ _ _ _).hom) ≫
    (ᘁX : C) ◁ (h.β U).inv) ≫ (α_ _ _ _).inv) rfl ?_
  simp only [Category.assoc]

theorem tensor_leftDual_inv (U : C) : ((obj h ⊗ leftDualObj h).2.β U).inv =
    (α_ _ _ _).inv ≫ (h.β U).inv ▷ (ᘁX : C) ≫ (α_ _ _ _).hom ≫ X ◁ ldBraid h U ≫
      (α_ _ _ _).inv := by
  refine Eq.trans (b := ((((α_ _ _ _).inv ≫ (h.β U).inv ▷ (ᘁX : C)) ≫ (α_ _ _ _).hom) ≫
    X ◁ ldBraid h U) ≫ (α_ _ _ _).inv) rfl ?_
  simp only [Category.assoc]

/-- The left dual pairing of a central object. -/
instance leftDualPairing : ExactPairing (leftDualObj h) (obj h) where
  coevaluation' := ⟨η_ (ᘁX : C) X, fun U =>
    comm_of_inv (A := 𝟙_ (Center C)) (B := leftDualObj h ⊗ obj h) _ U (by rw [leftDual_tensor_inv]; exact ld_coev h U)⟩
  evaluation' := ⟨ε_ (ᘁX : C) X, fun U =>
    comm_of_inv (A := obj h ⊗ leftDualObj h) (B := 𝟙_ (Center C)) _ U (by rw [tensor_leftDual_inv]; exact ld_ev h U)⟩
  coevaluation_evaluation' := by
    ext
    simp only [comp_f, whiskerLeft_f, whiskerRight_f, associator_inv_f, rightUnitor_hom_f,
      leftUnitor_inv_f]
    exact ExactPairing.coevaluation_evaluation (ᘁX : C) X
  evaluation_coevaluation' := by
    ext
    simp only [comp_f, whiskerLeft_f, whiskerRight_f, associator_hom_f, rightUnitor_inv_f,
      leftUnitor_hom_f]
    exact ExactPairing.evaluation_coevaluation (ᘁX : C) X

end LeftDual

end Center

end CategoryTheory

namespace CategoryTheory

namespace Center

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C]

/-- The rigid structure on the Drinfeld centre of a rigid monoidal category. -/
@[instance_reducible]
def rigid : RigidCategory (Center C) where
  rightDual Z := @HasRightDual.mk _ _ _ Z (rightDualObj Z.2) (rightDualPairing Z.2)
  leftDual Z := @HasLeftDual.mk _ _ _ Z (leftDualObj Z.2) (leftDualPairing Z.2)

end Center

end CategoryTheory
