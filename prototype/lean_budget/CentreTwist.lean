import TwistPow

/-!
# The twist of the centre: naturality, unit, balancing
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- Naturality of the twist with respect to morphisms of the centre. -/
theorem twistMor_natural {Z Z' : Center C} (g : Z ⟶ Z') :
    g.f ≫ twistMor Z' = twistMor Z ≫ g.f := by
  rw [twistMor_eq_ptrR, twistMor_eq_ptrR, ← ptrR_comp_left, ← ptrR_comp_right, g.comm,
    ← HalfBraiding.naturality, ptrR_cyclic]

/-- The twist of the unit is the identity. -/
theorem ptrR_id (A Y : C) : ptrR Y (𝟙 (A ⊗ Y)) = (ρ_ A).inv ≫ A ◁ dimR Y ≫ (ρ_ A).hom := by
  simp only [ptrR, dimR, trR_eq_capR, id_whiskerRight, Category.id_comp]
  monoidal

theorem twistMor_unit : twistMor (𝟙_ (Center C)) = 𝟙 _ := by
  rw [twistMor_eq_ptrR]
  have h : ((𝟙_ (Center C)).2.β (𝟙_ (Center C)).1).hom = 𝟙 _ := by
    rw [Center.tensorUnit_β]
    change (λ_ (𝟙_ C)).hom ≫ (ρ_ (𝟙_ C)).inv = 𝟙 _
    simp [unitors_equal]
  rw [h, ptrR_id]
  change (ρ_ (𝟙_ C)).inv ≫ 𝟙_ C ◁ dimR (𝟙_ C) ≫ (ρ_ (𝟙_ C)).hom = 𝟙 (𝟙_ C)
  rw [dimR_unit]
  simp

/-- The twist is a morphism of the centre: it commutes with the half-braidings. -/
@[reassoc]
theorem twistMor_comm (Z : Center C) (U : C) :
    twistMor Z ▷ U ≫ (Z.2.β U).hom = (Z.2.β U).hom ≫ U ◁ twistMor Z := by
  have := (twistCentre Z).comm U
  rwa [twistCentre_f, ← twistMor] at this

theorem twistMor_tensor_inner (Z Z' : Center C) :
    ptrR Z'.1 ((α_ (Z.1 ⊗ Z'.1) Z.1 Z'.1).hom ≫ ((Z ⊗ Z').2.β (Z.1 ⊗ Z'.1)).hom ≫
      (α_ (Z.1 ⊗ Z'.1) Z.1 Z'.1).inv) =
    (α_ Z.1 Z'.1 Z.1).hom ≫ Z.1 ◁ (Z'.2.β Z.1).hom ≫ (α_ Z.1 Z.1 Z'.1).inv ≫
      (Z.1 ⊗ Z.1) ◁ twistMor Z' ≫ (α_ Z.1 Z.1 Z'.1).hom ≫ (Z.2.β (Z.1 ⊗ Z'.1)).hom := by
  have hdec : (α_ (Z.1 ⊗ Z'.1) Z.1 Z'.1).hom ≫ ((Z ⊗ Z').2.β (Z.1 ⊗ Z'.1)).hom ≫
      (α_ (Z.1 ⊗ Z'.1) Z.1 Z'.1).inv =
      ((α_ Z.1 Z'.1 Z.1).hom ≫ Z.1 ◁ (Z'.2.β Z.1).hom ≫ (α_ Z.1 Z.1 Z'.1).inv) ▷ Z'.1 ≫
      ((α_ (Z.1 ⊗ Z.1) Z'.1 Z'.1).hom ≫ (Z.1 ⊗ Z.1) ◁ (Z'.2.β Z'.1).hom ≫
        (α_ (Z.1 ⊗ Z.1) Z'.1 Z'.1).inv) ≫
      ((α_ Z.1 Z.1 Z'.1).hom ≫ (Z.2.β (Z.1 ⊗ Z'.1)).hom) ▷ Z'.1 := by
    rw [Center.tensor_β]
    simp only [Iso.trans_hom, whiskerLeftIso_hom, whiskerRightIso_hom, Iso.symm_hom]
    rw [Z'.2.monoidal Z.1 Z'.1]
    monoidal
  rw [hdec, ptrR_comp_left, ptrR_comp_right, ptrR_whiskerLeft, ← twistMor_eq_ptrR]
  simp only [Category.assoc]

theorem twistMor_tensor_outer (Z Z' : Center C) :
    ptrR Z.1 ((α_ Z.1 Z'.1 Z.1).hom ≫ Z.1 ◁ (Z'.2.β Z.1).hom ≫ (α_ Z.1 Z.1 Z'.1).inv ≫
      (Z.1 ⊗ Z.1) ◁ twistMor Z' ≫ (α_ Z.1 Z.1 Z'.1).hom ≫ (Z.2.β (Z.1 ⊗ Z'.1)).hom) =
    (Z.2.β Z'.1).hom ≫ Z'.1 ◁ twistMor Z ≫ (Z'.2.β Z.1).hom ≫ Z.1 ◁ twistMor Z' := by
  have h1 : (α_ Z.1 Z.1 Z'.1).inv ≫ (Z.1 ⊗ Z.1) ◁ twistMor Z' ≫ (α_ Z.1 Z.1 Z'.1).hom =
      Z.1 ◁ (Z.1 ◁ twistMor Z') := by simp
  have h2 : (α_ Z.1 Z'.1 Z.1).hom ≫ Z.1 ◁ (Z'.2.β Z.1).hom ≫ (α_ Z.1 Z.1 Z'.1).inv ≫
      (Z.1 ⊗ Z.1) ◁ twistMor Z' ≫ (α_ Z.1 Z.1 Z'.1).hom ≫ (Z.2.β (Z.1 ⊗ Z'.1)).hom =
      ((Z.2.β Z'.1).hom ▷ Z.1 ≫ ((α_ Z'.1 Z.1 Z.1).hom ≫ Z'.1 ◁ (Z.2.β Z.1).hom ≫
        (α_ Z'.1 Z.1 Z.1).inv)) ≫ ((Z'.2.β Z.1).hom ≫ Z.1 ◁ twistMor Z') ▷ Z.1 := by
    rw [reassoc_of% h1, HalfBraiding.naturality, HalfBraiding.naturality_assoc,
      Z.2.monoidal Z'.1 Z.1]
    simp only [comp_whiskerRight, Category.assoc, Iso.hom_inv_id_assoc]
  rw [h2, ptrR_comp_right, ptrR_comp_left, ptrR_whiskerLeft, ← twistMor_eq_ptrR]
  simp only [Category.assoc]

/-- **Balancing**: `θ_{Z ⊗ Z'} = c_{Z',Z} ∘ c_{Z,Z'} ∘ (θ_Z ⊗ θ_{Z'})`. -/
theorem twistMor_tensor (Z Z' : Center C) :
    twistMor (Z ⊗ Z') = (twistMor Z ⊗ₘ twistMor Z') ≫ (β_ Z Z').hom.f ≫ (β_ Z' Z).hom.f := by
  rw [twistMor_eq_ptrR]
  refine (ptrR_tensor (A := Z.1 ⊗ Z'.1) (B := Z.1 ⊗ Z'.1) (Y₁ := Z.1) (Y₂ := Z'.1)
    ((Z ⊗ Z').2.β (Z.1 ⊗ Z'.1)).hom).trans ((congrArg (ptrR Z.1)
    (twistMor_tensor_inner Z Z')).trans ((twistMor_tensor_outer Z Z').trans ?_))
  change _ = (twistMor Z ⊗ₘ twistMor Z') ≫ (Z.2.β Z'.1).hom ≫ (Z'.2.β Z.1).hom
  rw [tensorHom_def', Category.assoc]
  conv_rhs => rw [twistMor_comm_assoc, HalfBraiding.naturality_assoc, ← whisker_exchange_assoc,
    twistMor_comm]

end AutoTQFT
