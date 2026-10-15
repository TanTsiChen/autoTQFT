import CentreEnd
import CentreRigid

/-!
# The induction functor

The object `Rb V = ⨁ᵢ Sᵢ ⊗ V ⊗ Sᵢᘁ` carries a half-braiding, defined through the end
factorisation of `CentreEnd`.
-/

noncomputable section

namespace CategoryTheory

open MonoidalCategory

section Bend

variable {C : Type*} [Category C] [MonoidalCategory C]

/-- Bending the last tensor factor with an evaluation. -/
def bend {A P V Y U' : C} (U : C) [ExactPairing U U'] (g : A ⟶ P ⊗ V ⊗ Y ⊗ U') :
    A ⊗ U ⟶ P ⊗ V ⊗ Y :=
  g ▷ U ⊗≫ (P ⊗ V ⊗ Y) ◁ ε_ U U' ⊗≫ 𝟙 _

theorem bend_whisker {A A' P V Y U' : C} (U : C) [ExactPairing U U'] (k : A' ⟶ A)
    (g : A ⟶ P ⊗ V ⊗ Y ⊗ U') : k ▷ U ≫ bend U g = bend U (k ≫ g) := by
  simp [bend, monoidalComp]

theorem bend_tensor {A P P' V V' Y Y'' U' : C} (U : C) [ExactPairing U U']
    (g : A ⟶ P ⊗ V ⊗ Y ⊗ U') (p : P ⟶ P') (h : V ⟶ V') (b : Y ⟶ Y'') :
    bend U (g ≫ (p ⊗ₘ (h ⊗ₘ (b ▷ U')))) = bend U g ≫ (p ⊗ₘ (h ⊗ₘ b)) := by
  calc _ = g ▷ U ⊗≫ ((p ⊗ₘ (h ⊗ₘ b)) ▷ (U' ⊗ U) ≫ (P' ⊗ V' ⊗ Y'') ◁ ε_ U U') ⊗≫ 𝟙 _ := by
          simp only [bend]; monoidal
    _ = g ▷ U ⊗≫ ((P ⊗ V ⊗ Y) ◁ ε_ U U' ≫ (p ⊗ₘ (h ⊗ₘ b)) ▷ 𝟙_ C) ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = _ := by simp only [bend]; monoidal

theorem bend_pmate {A P V Y U W U' W' : C} [ExactPairing U U'] [ExactPairing W W'] (f : U ⟶ W)
    (g : A ⟶ P ⊗ V ⊗ Y ⊗ W') :
    A ◁ f ≫ bend W g = bend U (g ≫ P ◁ V ◁ Y ◁ pmate U' W' f) := by
  calc _ = g ▷ U ⊗≫ ((P ⊗ V ⊗ Y ⊗ W') ◁ f ⊗≫ (P ⊗ V ⊗ Y) ◁ ε_ W W') ⊗≫ 𝟙 _ := by
          simp only [bend, monoidalComp]
          rw [whisker_exchange_assoc]
          monoidal
    _ = g ▷ U ⊗≫ (P ⊗ V ⊗ Y) ◁ (W' ◁ f ≫ ε_ W W') ⊗≫ 𝟙 _ := by monoidal
    _ = g ▷ U ⊗≫ (P ⊗ V ⊗ Y) ◁ (pmate U' W' f ▷ U ≫ ε_ U U') ⊗≫ 𝟙 _ := by rw [pmate_ev]
    _ = _ := by simp only [bend]; monoidal

end Bend

end CategoryTheory

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The components of the half-braiding of `Rb V` with `U`. -/
def ψ (U U' : E.C) [ExactPairing U U'] (V X X' : E.C) [ExactPairing X X'] :
    E.Rb V ⊗ U ⟶ U ⊗ (X ⊗ (V ⊗ X')) :=
  bend U (E.endπ (U ⊗ X) (X' ⊗ U') V) ≫ (α_ U X (V ⊗ X')).hom

theorem tri_assoc (U : E.C) {A A' B B' : E.C} (a : A ⟶ A') (V : E.C) (b : B ⟶ B') :
    tri (U ◁ a) V b ≫ (α_ U A' (V ⊗ B')).hom = (α_ U A (V ⊗ B)).hom ≫ U ◁ tri a V b := by
  simp only [tri_eq]; monoidal

theorem tri_assoc' {U W : E.C} (f : U ⟶ W) (X V X' : E.C) :
    tri (f ▷ X) V (𝟙 X') ≫ (α_ W X (V ⊗ X')).hom = (α_ U X (V ⊗ X')).hom ≫ f ▷ (X ⊗ V ⊗ X') := by
  simp only [tri_eq]; monoidal

theorem bend_tri {A P P' V Y Y'' U' : E.C} (U : E.C) [ExactPairing U U']
    (g : A ⟶ P ⊗ V ⊗ Y ⊗ U') (p : P ⟶ P') (b : Y ⟶ Y'') :
    bend U (g ≫ tri p V (b ▷ U')) = bend U g ≫ tri p V b := by
  have := bend_tensor U g p (𝟙 V) b
  simpa only [tri, id_tensorHom] using this

theorem ψ_dinat (U U' : E.C) [ExactPairing U U'] (V : E.C) :
    E.Dinat (tensorLeft U) (E.Rb V ⊗ U) V (fun X X' _ => E.ψ U U' V X X') := by
  intro X X' Y Y' _ _ f
  show _ ≫ U ◁ _ = _ ≫ U ◁ _
  simp only [ψ, Category.assoc]
  rw [← tri_assoc, ← tri_assoc, ← Category.assoc, ← Category.assoc]
  congr 1
  have h1 := E.endπ_dinat (U ⊗ X) (X' ⊗ U') (U ⊗ Y) (Y' ⊗ U') (U ◁ f) V
  rw [pmate_whiskerLeft] at h1
  rw [MonoidalCategory.whiskerLeft_id, ← id_whiskerRight, ← bend_tri, ← bend_tri,
    id_whiskerRight, h1, id_whiskerRight]

theorem ψ_indep (U U₁ U₂ : E.C) [ExactPairing U U₁] [ExactPairing U U₂] (V X X' : E.C)
    [ExactPairing X X'] : E.ψ U U₁ V X X' = E.ψ U U₂ V X X' := by
  simp only [ψ]
  congr 1
  have h1 := bend_pmate (A := E.Rb V) (P := U ⊗ X) (V := V) (Y := X') (U' := U₁) (W' := U₂)
    (𝟙 U) (E.endπ (U ⊗ X) (X' ⊗ U₂) V)
  rw [MonoidalCategory.whiskerLeft_id, Category.id_comp] at h1
  rw [h1]
  have h2 := E.endπ_dinat (U ⊗ X) (X' ⊗ U₁) (U ⊗ X) (X' ⊗ U₂) (𝟙 _) V
  rw [← id_whiskerRight, pmate_whiskerRight, id_whiskerRight, tri_id, Category.comp_id] at h2
  rw [h2]
  simp only [tri, id_tensorHom]

/-- The half-braiding of `Rb V` (before inversion). -/
def bV (V U : E.C) : E.Rb V ⊗ U ⟶ U ⊗ E.Rb V :=
  E.lift (tensorLeft U) (E.Rb V ⊗ U) V (fun X X' _ => E.ψ U (Uᘁ : E.C) V X X')

theorem bV_endπ (V U U' : E.C) [ExactPairing U U'] (X X' : E.C) [ExactPairing X X'] :
    E.bV V U ≫ U ◁ E.endπ X X' V = E.ψ U U' V X X' := by
  have := E.lift_endπ (tensorLeft U) (E.Rb V ⊗ U) V _ (E.ψ_dinat U (Uᘁ : E.C) V) X X'
  exact this.trans (E.ψ_indep _ _ _ _ _ _)

theorem bV_nat (V : E.C) {U W : E.C} (f : U ⟶ W) :
    E.Rb V ◁ f ≫ E.bV V W = E.bV V U ≫ f ▷ E.Rb V := by
  apply E.hom_ext_endπ (tensorLeft W) _ V
  intro X X' _
  show _ ≫ W ◁ _ = _ ≫ W ◁ _
  rw [Category.assoc, Category.assoc, E.bV_endπ V W (Wᘁ : E.C), ← whisker_exchange,
    ← Category.assoc, E.bV_endπ V U (Uᘁ : E.C)]
  simp only [ψ]
  rw [← Category.assoc, bend_pmate (U' := (Uᘁ : E.C)) (W' := (Wᘁ : E.C))]
  have h1 := E.endπ_dinat (U ⊗ X) (X' ⊗ (Uᘁ : E.C)) (W ⊗ X) (X' ⊗ (Wᘁ : E.C)) (f ▷ X) V
  rw [pmate_whiskerRight] at h1
  have h2 : (W ⊗ X) ◁ V ◁ X' ◁ pmate (Uᘁ : E.C) (Wᘁ : E.C) f =
      tri (𝟙 (W ⊗ X)) V (X' ◁ pmate (Uᘁ : E.C) (Wᘁ : E.C) f) := by
    simp only [tri, id_tensorHom]
  rw [h2, ← h1, ← id_whiskerRight, bend_tri, Category.assoc, tri_assoc',
    Category.assoc]

theorem bV_mon (V U W : E.C) : E.bV V (U ⊗ W) =
    (α_ _ _ _).inv ≫ E.bV V U ▷ W ≫ (α_ _ _ _).hom ≫ U ◁ E.bV V W ≫ (α_ _ _ _).inv := by
  apply E.hom_ext_endπ (tensorLeft (U ⊗ W)) _ V
  intro X X' _
  show _ ≫ (U ⊗ W) ◁ _ = _ ≫ (U ⊗ W) ◁ _
  rw [E.bV_endπ V (U ⊗ W) ((Wᘁ : E.C) ⊗ (Uᘁ : E.C))]
  have h := E.endπ_dinat ((U ⊗ W) ⊗ X) (X' ⊗ ((Wᘁ : E.C) ⊗ (Uᘁ : E.C)))
    (U ⊗ (W ⊗ X)) ((X' ⊗ (Wᘁ : E.C)) ⊗ (Uᘁ : E.C)) (α_ U W X).hom V
  rw [pmate_associator] at h
  have hE : E.endπ ((U ⊗ W) ⊗ X) (X' ⊗ ((Wᘁ : E.C) ⊗ (Uᘁ : E.C))) V =
      E.endπ (U ⊗ (W ⊗ X)) ((X' ⊗ (Wᘁ : E.C)) ⊗ (Uᘁ : E.C)) V ≫
        tri (α_ U W X).inv V (α_ X' (Wᘁ : E.C) (Uᘁ : E.C)).hom := by
    rw [← Category.comp_id (E.endπ ((U ⊗ W) ⊗ X) _ V), ← tri_id, ← Iso.hom_inv_id (α_ U W X),
      ← Category.comp_id (𝟙 (X' ⊗ ((Wᘁ : E.C) ⊗ (Uᘁ : E.C)))), ← tri_comp, reassoc_of% h,
      tri_comp]
    simp
  symm
  calc _ = (α_ (E.Rb V) U W).inv ≫ E.bV V U ▷ W ⊗≫ U ◁ (E.bV V W ≫ W ◁ E.endπ X X' V) ⊗≫ 𝟙 _ := by
        monoidal
    _ = (α_ (E.Rb V) U W).inv ≫ E.bV V U ▷ W ⊗≫ U ◁ (E.endπ (W ⊗ X) (X' ⊗ (Wᘁ : E.C)) V ▷ W ⊗≫
          (W ⊗ X ⊗ V ⊗ X') ◁ ε_ W (Wᘁ : E.C) ⊗≫ 𝟙 (W ⊗ X ⊗ V ⊗ X')) ⊗≫ 𝟙 _ := by
        rw [E.bV_endπ V W (Wᘁ : E.C) X X']; simp only [ψ, bend]; monoidal
    _ = (α_ (E.Rb V) U W).inv ≫ (E.bV V U ≫ U ◁ E.endπ (W ⊗ X) (X' ⊗ (Wᘁ : E.C)) V) ▷ W ⊗≫
          U ◁ ((W ⊗ X ⊗ V ⊗ X') ◁ ε_ W (Wᘁ : E.C)) ⊗≫ 𝟙 _ := by monoidal
    _ = (α_ (E.Rb V) U W).inv ≫ (E.endπ (U ⊗ (W ⊗ X)) ((X' ⊗ (Wᘁ : E.C)) ⊗ (Uᘁ : E.C)) V ▷ U ⊗≫
          (U ⊗ (W ⊗ X) ⊗ V ⊗ (X' ⊗ (Wᘁ : E.C))) ◁ ε_ U (Uᘁ : E.C) ⊗≫
          𝟙 (U ⊗ (W ⊗ X) ⊗ V ⊗ (X' ⊗ (Wᘁ : E.C)))) ▷ W ⊗≫
          U ◁ ((W ⊗ X ⊗ V ⊗ X') ◁ ε_ W (Wᘁ : E.C)) ⊗≫ 𝟙 _ := by
        rw [E.bV_endπ V U (Uᘁ : E.C) (W ⊗ X) (X' ⊗ (Wᘁ : E.C))]; simp only [ψ, bend]; monoidal
    _ = _ := by
        rw [ψ, hE]
        simp only [bend, tri_eq, ExactPairing.tensor_evaluation]
        monoidal

theorem bV_unit (V : E.C) : E.bV V (𝟙_ E.C) = (ρ_ _).hom ≫ (λ_ _).inv := by
  apply E.hom_ext_endπ (tensorLeft (𝟙_ E.C)) _ V
  intro X X' _
  show _ ≫ 𝟙_ E.C ◁ _ = _ ≫ 𝟙_ E.C ◁ _
  rw [E.bV_endπ V (𝟙_ E.C) (𝟙_ E.C)]
  have h := E.endπ_dinat (𝟙_ E.C ⊗ X) (X' ⊗ 𝟙_ E.C) X X' (λ_ X).hom V
  rw [pmate_leftUnitor] at h
  have hE : E.endπ (𝟙_ E.C ⊗ X) (X' ⊗ 𝟙_ E.C) V =
      E.endπ X X' V ≫ tri (λ_ X).inv V (ρ_ X').inv := by
    rw [← Category.comp_id (E.endπ (𝟙_ E.C ⊗ X) _ V), ← tri_id, ← Iso.hom_inv_id (λ_ X),
      ← Category.comp_id (𝟙 (X' ⊗ 𝟙_ E.C)), ← tri_comp, reassoc_of% h, tri_comp]
    simp
  rw [ψ, hE]
  simp only [bend, tri_eq]
  rw [show ε_ (𝟙_ E.C) (𝟙_ E.C) = (ρ_ (𝟙_ E.C)).hom from rfl]
  monoidal

/-- The half-braiding of `Rb V`. -/
def halfBraiding (V : E.C) : HalfBraiding (E.Rb V) :=
  Center.HalfBraiding.ofLax (E.bV V) (E.bV_nat V) (E.bV_mon V) (E.bV_unit V)

@[simp]
theorem halfBraiding_hom (V U : E.C) : ((E.halfBraiding V).β U).hom = E.bV V U := rfl

theorem tri_mid {A A' B B' V V' : E.C} (a : A ⟶ A') (h : V ⟶ V') (b : B ⟶ B') :
    A ◁ h ▷ B ≫ tri a V' b = tri a V b ≫ A' ◁ h ▷ B' := by
  simp only [tri, ← id_tensorHom, ← tensorHom_id, tensorHom_comp_tensorHom, Category.id_comp,
    Category.comp_id]

theorem bend_mid {A P V V' Y U' : E.C} (U : E.C) [ExactPairing U U']
    (g : A ⟶ P ⊗ V ⊗ Y ⊗ U') (h : V ⟶ V') :
    bend U (g ≫ P ◁ h ▷ (Y ⊗ U')) = bend U g ≫ P ◁ h ▷ Y := by
  have := bend_tensor U g (𝟙 P) h (𝟙 Y)
  simpa only [id_tensorHom, tensorHom_id, id_whiskerRight] using this

/-- The underlying map of the induction functor. -/
def Rbmap {V V' : E.C} (h : V ⟶ V') : E.Rb V ⟶ E.Rb V' :=
  biproduct.map (fun i => E.S i ◁ h ▷ (E.S i)ᘁ)

theorem Rbmap_pr {V V' : E.C} (h : V ⟶ V') (i : ι) :
    E.Rbmap h ≫ E.pr V' i = E.pr V i ≫ E.S i ◁ h ▷ (E.S i)ᘁ := by
  simp [Rbmap]

theorem Rbmap_endπ {V V' : E.C} (h : V ⟶ V') (X X' : E.C) [ExactPairing X X'] :
    E.Rbmap h ≫ E.endπ X X' V' = E.endπ X X' V ≫ X ◁ h ▷ X' := by
  simp only [endπ, Preadditive.comp_sum, Preadditive.sum_comp, ← Category.assoc, Rbmap_pr]
  simp only [Category.assoc, tri_mid]

@[simp]
theorem Rbmap_id (V : E.C) : E.Rbmap (𝟙 V) = 𝟙 _ := by
  apply biproduct.hom_ext; intro i; simp [Rbmap]

theorem Rbmap_comp {V V' V'' : E.C} (h : V ⟶ V') (h' : V' ⟶ V'') :
    E.Rbmap (h ≫ h') = E.Rbmap h ≫ E.Rbmap h' := by
  apply biproduct.hom_ext; intro i; simp [Rbmap]

theorem Rbmap_comm {V V' : E.C} (h : V ⟶ V') (U : E.C) :
    E.Rbmap h ▷ U ≫ E.bV V' U = E.bV V U ≫ U ◁ E.Rbmap h := by
  apply E.hom_ext_endπ (tensorLeft U) _ V'
  intro X X' _
  show _ ≫ U ◁ _ = _ ≫ U ◁ _
  rw [Category.assoc, Category.assoc, E.bV_endπ V' U (Uᘁ : E.C), ← whiskerLeft_comp,
    Rbmap_endπ, whiskerLeft_comp, ← Category.assoc (E.bV V U), E.bV_endπ V U (Uᘁ : E.C)]
  simp only [ψ]
  rw [← Category.assoc, bend_whisker, Rbmap_endπ, bend_mid, Category.assoc, Category.assoc]
  congr 1
  monoidal

/-- The induction functor. -/
@[simps]
def ind : E.C ⥤ Center E.C where
  obj V := ⟨E.Rb V, E.halfBraiding V⟩
  map h := ⟨E.Rbmap h, fun U => E.Rbmap_comm h U⟩
  map_id V := Center.Hom.ext (E.Rbmap_id V)
  map_comp h h' := Center.Hom.ext (E.Rbmap_comp h h')

@[simp]
theorem ind_beta (V U : E.C) : ((E.ind.obj V).2.β U).hom = E.bV V U := rfl

/-! ### The adjunction `F ⊣ I` -/

/-- The counit `F (I V) ⟶ V`. -/
def cV (V : E.C) : E.Rb V ⟶ V :=
  E.endπ (𝟙_ E.C) (𝟙_ E.C) V ≫ (λ_ (V ⊗ 𝟙_ E.C)).hom ≫ (ρ_ V).hom

theorem cV_nat {V V' : E.C} (h : V ⟶ V') : E.Rbmap h ≫ E.cV V' = E.cV V ≫ h := by
  simp only [cV]
  rw [← Category.assoc, Rbmap_endπ, Category.assoc, Category.assoc]
  congr 1
  monoidal

/-- The components of the unit `Z ⟶ I (F Z)`. -/
def φu (Z : Center E.C) (X X' : E.C) [ExactPairing X X'] : Z.1 ⟶ X ⊗ Z.1 ⊗ X' :=
  (ρ_ Z.1).inv ≫ Z.1 ◁ η_ X X' ≫ (α_ _ _ _).inv ≫ (Z.2.β X).hom ▷ X' ≫ (α_ _ _ _).hom

theorem φu_dinat (Z : Center E.C) :
    E.Dinat (𝟭 E.C) Z.1 Z.1 (fun X X' _ => E.φu Z X X') := by
  intro X X' Y Y' _ _ f
  show E.φu Z X X' ≫ tri f Z.1 (𝟙 X') = E.φu Z Y Y' ≫ tri (𝟙 Y) Z.1 (pmate X' Y' f)
  simp only [φu, tri_eq]
  calc _ = (ρ_ Z.1).inv ≫ Z.1 ◁ η_ X X' ⊗≫ ((Z.2.β X).hom ≫ f ▷ Z.1) ▷ X' ⊗≫ 𝟙 _ := by
        monoidal
    _ = (ρ_ Z.1).inv ≫ Z.1 ◁ (η_ X X' ≫ f ▷ X') ⊗≫ (Z.2.β Y).hom ▷ X' ⊗≫ 𝟙 _ := by
        rw [← HalfBraiding.naturality]; monoidal
    _ = (ρ_ Z.1).inv ≫ Z.1 ◁ η_ Y Y' ⊗≫ ((Z.2.β Y).hom ▷ Y' ≫ (Y ⊗ Z.1) ◁ pmate X' Y' f) ⊗≫
          𝟙 _ := by
        rw [← coev_pmate (Y' := Y')]
        calc _ = (ρ_ Z.1).inv ≫ Z.1 ◁ η_ Y Y' ⊗≫
              ((Z.1 ⊗ Y) ◁ pmate X' Y' f ≫ (Z.2.β Y).hom ▷ X') ⊗≫ 𝟙 _ := by monoidal
          _ = _ := by rw [whisker_exchange]
    _ = _ := by monoidal

/-- The unit `Z ⟶ I (F Z)` (underlying map). -/
def unitF (Z : Center E.C) : Z.1 ⟶ E.Rb Z.1 :=
  E.lift (𝟭 E.C) Z.1 Z.1 (fun X X' _ => E.φu Z X X')

theorem unitF_endπ (Z : Center E.C) (X X' : E.C) [ExactPairing X X'] :
    E.unitF Z ≫ E.endπ X X' Z.1 = E.φu Z X X' :=
  E.lift_endπ (𝟭 E.C) Z.1 Z.1 _ (E.φu_dinat Z) X X'

theorem unitF_comm (Z : Center E.C) (U : E.C) :
    E.unitF Z ▷ U ≫ E.bV Z.1 U = (Z.2.β U).hom ≫ U ◁ E.unitF Z := by
  apply E.hom_ext_endπ (tensorLeft U) _ Z.1
  intro X X' _
  show _ ≫ U ◁ _ = _ ≫ U ◁ _
  rw [Category.assoc, Category.assoc, E.bV_endπ Z.1 U (Uᘁ : E.C), ← whiskerLeft_comp,
    unitF_endπ]
  simp only [ψ]
  rw [← Category.assoc, bend_whisker, unitF_endπ]
  simp only [φu, bend, HalfBraiding.monoidal, ExactPairing.tensor_coevaluation]
  calc _ = 𝟙 _ ⊗≫ Z.1 ◁ η_ U (Uᘁ : E.C) ▷ U ⊗≫
        ((𝟙 (Z.1 ⊗ U) ⊗≫ (Z.1 ⊗ U) ◁ η_ X X' ⊗≫ (Z.2.β U).hom ▷ (X ⊗ X') ⊗≫
            U ◁ (Z.2.β X).hom ▷ X' ⊗≫ 𝟙 (U ⊗ X ⊗ Z.1 ⊗ X')) ▷ ((Uᘁ : E.C) ⊗ U) ≫ (U ⊗ X ⊗ Z.1 ⊗ X') ◁ ε_ U (Uᘁ : E.C)) ⊗≫ 𝟙 _ := by
          monoidal
    _ = 𝟙 _ ⊗≫ Z.1 ◁ η_ U (Uᘁ : E.C) ▷ U ⊗≫
        ((Z.1 ⊗ U) ◁ ε_ U (Uᘁ : E.C) ≫ (𝟙 (Z.1 ⊗ U) ⊗≫ (Z.1 ⊗ U) ◁ η_ X X' ⊗≫ (Z.2.β U).hom ▷ (X ⊗ X') ⊗≫
            U ◁ (Z.2.β X).hom ▷ X' ⊗≫ 𝟙 (U ⊗ X ⊗ Z.1 ⊗ X')) ▷ 𝟙_ E.C) ⊗≫ 𝟙 _ := by
          rw [← whisker_exchange]
    _ = 𝟙 _ ⊗≫ Z.1 ◁ (η_ U (Uᘁ : E.C) ▷ U ⊗≫ U ◁ ε_ U (Uᘁ : E.C)) ⊗≫ (𝟙 (Z.1 ⊗ U) ⊗≫ (Z.1 ⊗ U) ◁ η_ X X' ⊗≫ (Z.2.β U).hom ▷ (X ⊗ X') ⊗≫
            U ◁ (Z.2.β X).hom ▷ X' ⊗≫ 𝟙 (U ⊗ X ⊗ Z.1 ⊗ X')) ⊗≫ 𝟙 _ := by
          monoidal
    _ = 𝟙 _ ⊗≫ ((Z.1 ⊗ U) ◁ η_ X X' ≫ (Z.2.β U).hom ▷ (X ⊗ X')) ⊗≫
          U ◁ (Z.2.β X).hom ▷ X' ⊗≫ 𝟙 _ := by
          rw [ExactPairing.evaluation_coevaluation'']; monoidal
    _ = 𝟙 _ ⊗≫ ((Z.2.β U).hom ▷ 𝟙_ E.C ≫ (U ⊗ Z.1) ◁ η_ X X') ⊗≫
          U ◁ (Z.2.β X).hom ▷ X' ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = _ := by monoidal

theorem unitF_nat {Z Z' : Center E.C} (g : Z ⟶ Z') :
    g.f ≫ E.unitF Z' = E.unitF Z ≫ E.Rbmap g.f := by
  apply E.hom_ext_endπ (𝟭 E.C) _ Z'.1
  intro X X' _
  show (g.f ≫ E.unitF Z') ≫ E.endπ X X' Z'.1 = (E.unitF Z ≫ E.Rbmap g.f) ≫ E.endπ X X' Z'.1
  rw [Category.assoc, Category.assoc, unitF_endπ, Rbmap_endπ, ← Category.assoc, unitF_endπ]
  simp only [φu]
  calc _ = (ρ_ Z.1).inv ≫ Z.1 ◁ η_ X X' ⊗≫ (g.f ▷ X ≫ (Z'.2.β X).hom) ▷ X' ⊗≫ 𝟙 _ := by
        rw [rightUnitor_inv_naturality_assoc, ← whisker_exchange_assoc]; monoidal
    _ = _ := by rw [g.comm]; monoidal

/-- The unit of `F ⊣ I`. -/
def unitZ (Z : Center E.C) : Z ⟶ E.ind.obj ((Center.forget E.C).obj Z) :=
  ⟨E.unitF Z, fun U => E.unitF_comm Z U⟩

theorem unitF_cV (Z : Center E.C) : E.unitF Z ≫ E.cV Z.1 = 𝟙 Z.1 := by
  rw [cV, ← Category.assoc, unitF_endπ, φu, Center.HalfBraiding.unit]
  rw [show η_ (𝟙_ E.C) (𝟙_ E.C) = (ρ_ (𝟙_ E.C)).inv from rfl]
  monoidal

theorem unitF_Rbmap_cV (V : E.C) :
    E.unitF (E.ind.obj V) ≫ E.Rbmap (E.cV V) = 𝟙 (E.Rb V) := by
  apply E.hom_ext_endπ (𝟭 E.C) _ V
  intro X X' _
  show (E.unitF (E.ind.obj V) ≫ E.Rbmap (E.cV V)) ≫ E.endπ X X' V = 𝟙 _ ≫ E.endπ X X' V
  erw [Category.assoc, E.Rbmap_endπ (E.cV V) X X', ← Category.assoc, E.unitF_endπ (E.ind.obj V),
    Category.id_comp]
  have h := E.endπ_dinat (X ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ X') X X' (ρ_ X).hom V
  rw [pmate_rightUnitor] at h
  have hE : E.endπ (X ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ X') V =
      E.endπ X X' V ≫ tri (ρ_ X).inv V (λ_ X').inv := by
    rw [← Category.comp_id (E.endπ (X ⊗ 𝟙_ E.C) _ V), ← tri_id, ← Iso.hom_inv_id (ρ_ X),
      ← Category.comp_id (𝟙 (𝟙_ E.C ⊗ X')), ← tri_comp, reassoc_of% h, tri_comp]
    simp
  have hb : E.bV V X ≫ X ◁ E.endπ (𝟙_ E.C) (𝟙_ E.C) V = E.ψ X X' V (𝟙_ E.C) (𝟙_ E.C) :=
    E.bV_endπ V X X' _ _
  calc _ = (ρ_ (E.Rb V)).inv ≫ E.Rb V ◁ η_ X X' ⊗≫
        (E.bV V X ≫ X ◁ E.endπ (𝟙_ E.C) (𝟙_ E.C) V) ▷ X' ⊗≫
        X ◁ ((λ_ (V ⊗ 𝟙_ E.C)).hom ≫ (ρ_ V).hom) ▷ X' := by
          simp only [φu, cV, ind_beta]; monoidal
    _ = 𝟙 _ ⊗≫ (E.Rb V ◁ η_ X X' ≫ E.endπ X X' V ▷ (X ⊗ X')) ⊗≫
          (X ⊗ V) ◁ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          rw [hb, ψ, hE]; simp only [bend, tri_eq]; monoidal
    _ = 𝟙 _ ⊗≫ (E.endπ X X' V ▷ 𝟙_ E.C ≫ (X ⊗ V ⊗ X') ◁ η_ X X') ⊗≫
          (X ⊗ V) ◁ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = E.endπ X X' V ≫ (𝟙 _ ⊗≫ (X ⊗ V) ◁ (X' ◁ η_ X X' ⊗≫ ε_ X X' ▷ X') ⊗≫ 𝟙 _) := by
          monoidal
    _ = _ := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

/-- **`F ⊣ I`**: the induction functor is right adjoint to the forgetful functor. -/
def adjFI : Center.forget E.C ⊣ E.ind where
  unit :=
    { app := fun Z => E.unitZ Z
      naturality := fun _ _ g => Center.Hom.ext (E.unitF_nat g) }
  counit :=
    { app := fun V => E.cV V
      naturality := fun _ _ h => E.cV_nat h }
  left_triangle_components Z := E.unitF_cV Z
  right_triangle_components V := Center.Hom.ext (E.unitF_Rbmap_cV V)

/-- The summands of `Rb V` reindexed along duality. -/
theorem Rb_iso (V : E.C) : Nonempty (E.Rb V ≅ ⨁ fun i : ι => (E.S i)ᘁ ⊗ V ⊗ E.S i) := by
  classical
  let e : ι ≃ ι := Function.Involutive.toPerm R.dual R.dual_dual
  have w : ∀ j, (fun i : ι => (E.S i)ᘁ ⊗ V ⊗ E.S i) (e j) ≅
      (fun i : ι => E.S i ⊗ V ⊗ (E.S i)ᘁ) j := fun j =>
    tensorIso ((E.dual_iso (R.dual j)).some.symm ≪≫ eqToIso (by rw [R.dual_dual]))
      (tensorIso (Iso.refl V) (E.dual_iso j).some)
  exact ⟨biproduct.whiskerEquiv e w⟩

end SphericalRealization

end AutoTQFT
