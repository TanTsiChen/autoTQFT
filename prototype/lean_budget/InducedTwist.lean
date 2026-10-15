import InducedTrace

/-!
# The twist on induced objects and the Frobenius–Schur indicators

`Tr_C(uV ≫ θ^{n+1}_{I V} ≫ cV) = Tr(E_V^{(n+1)})`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

section General

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The mate of a covector `g : W ⟶ 𝟙`, closed with the pivotal cap, is `g` itself. -/
theorem capR_pmate {W : C} (g : W ⟶ 𝟙_ C) :
    W ◁ pmate Wᘁ (𝟙_ C) g ≫ capR W = (ρ_ W).hom ≫ g := by
  have hc := coev_pmate (X := W) (X' := Wᘁ) (Y := 𝟙_ C) (Y' := 𝟙_ C) g
  rw [show η_ (𝟙_ C) (𝟙_ C) = (ρ_ (𝟙_ C)).inv from rfl] at hc
  have hp : pmate Wᘁ (𝟙_ C) g = η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁ gᘁ ≫ (λ_ Wᘁ).hom := by
    rw [← Category.assoc, coevaluation_comp_rightAdjointMate, ← hc]
    simp [unitors_equal]
  have hd : η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ capR (𝟙_ C) = 𝟙 _ := by
    rw [← dimR_unit (C := C), dimR, trR_eq_capR]
    simp
  rw [hp]
  calc _ = W ◁ η_ (𝟙_ C) (𝟙_ C)ᘁ ⊗≫ (W ◁ gᘁ ≫ capR W) := by monoidal
    _ = W ◁ η_ (𝟙_ C) (𝟙_ C)ᘁ ⊗≫ (g ▷ (𝟙_ C)ᘁ ≫ capR (𝟙_ C)) := by rw [capR_nat]
    _ = 𝟙 _ ⊗≫ (W ◁ η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ g ▷ (𝟙_ C ⊗ (𝟙_ C)ᘁ)) ⊗≫ capR (𝟙_ C) := by monoidal
    _ = 𝟙 _ ⊗≫ (g ▷ 𝟙_ C ≫ 𝟙_ C ◁ η_ (𝟙_ C) (𝟙_ C)ᘁ) ⊗≫ capR (𝟙_ C) := by
        rw [whisker_exchange]
    _ = (ρ_ W).hom ≫ g ≫ (η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ capR (𝟙_ C)) := by monoidal
    _ = _ := by rw [hd, Category.comp_id]

end General

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The twist of an induced object, with its underlying type. -/
def twI (V : E.C) : E.Rb V ⟶ E.Rb V := twistMor (E.ind.obj V)

theorem twI_eq (V : E.C) : E.twI V = ptrR (E.Rb V) (E.bV V (E.Rb V)) :=
  twistMor_eq_ptrR (E.ind.obj V)

/-- **The twist followed by the counit.** -/
theorem twI_cV (V : E.C) :
    E.twI V ≫ E.cV V = E.endπ V Vᘁ V ≫ V ◁ capR V ≫ (ρ_ V).hom := by
  have h1 : E.twI V ≫ E.cV V = ptrR V (E.bV V V ≫ V ◁ E.cV V) := by
    rw [twI_eq, ← ptrR_comp_right, ← E.bV_nat, ptrR_cyclic]
  have hd := E.endπ_dinat (V ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ Vᘁ) V Vᘁ (ρ_ V).hom V
  rw [pmate_rightUnitor] at hd
  have he : E.endπ (V ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ Vᘁ) V =
      E.endπ V Vᘁ V ≫ tri (ρ_ V).inv V (λ_ Vᘁ).inv := by
    calc _ = (E.endπ (V ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ Vᘁ) V ≫ tri (ρ_ V).hom V (𝟙 _)) ≫
          tri (ρ_ V).inv V (𝟙 _) := by
          rw [Category.assoc, tri_comp, Iso.hom_inv_id, Category.comp_id, tri_id,
            Category.comp_id]
      _ = _ := by rw [hd, Category.assoc, tri_comp]; simp
  have h2 : E.bV V V ≫ V ◁ E.cV V =
      E.endπ V Vᘁ V ▷ V ⊗≫ (V ⊗ V) ◁ ε_ V Vᘁ ⊗≫ 𝟙 _ := by
    have hb := E.bV_endπ V V Vᘁ (𝟙_ E.C) (𝟙_ E.C)
    simp only [cV, MonoidalCategory.whiskerLeft_comp]
    rw [reassoc_of% hb, ψ, he]
    simp only [bend, tri_eq]
    monoidal
  rw [h1, h2]
  simp only [ptrR]
  calc _ = 𝟙 _ ⊗≫ (E.Rb V ◁ η_ V Vᘁ ≫ E.endπ V Vᘁ V ▷ (V ⊗ Vᘁ)) ⊗≫
        (V ⊗ V) ◁ ε_ V Vᘁ ▷ Vᘁ ⊗≫ V ◁ capR V ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (E.endπ V Vᘁ V ▷ 𝟙_ E.C ≫ (V ⊗ V ⊗ Vᘁ) ◁ η_ V Vᘁ) ⊗≫
        (V ⊗ V) ◁ ε_ V Vᘁ ▷ Vᘁ ⊗≫ V ◁ capR V ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = E.endπ V Vᘁ V ≫ (𝟙 _ ⊗≫ (V ⊗ V) ◁ (Vᘁ ◁ η_ V Vᘁ ⊗≫ ε_ V Vᘁ ▷ Vᘁ) ⊗≫
        V ◁ capR V ⊗≫ 𝟙 _) := by monoidal
    _ = _ := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

/-- **Rotation lemma** (uses sphericality). -/
theorem trR_rotate {V T : E.C} (f : 𝟙_ E.C ⟶ V ⊗ T) (G : T ⊗ V ⟶ 𝟙_ E.C) :
    trR ((λ_ V).inv ≫ f ▷ V ≫ (α_ V T V).hom ≫ V ◁ G ≫ (ρ_ V).hom) = nsRot V T f ≫ G := by
  rw [SphericalStructure.trace_eq]
  simp only [trL, nsRot]
  have hp : (piv V).inv ≫ (λ_ V).inv ≫ f ▷ V =
      (λ_ (Vᘁ : E.C)ᘁ).inv ≫ f ▷ (Vᘁ : E.C)ᘁ ≫ (V ⊗ T) ◁ (piv V).inv := by
    rw [← Category.assoc, leftUnitor_inv_naturality, Category.assoc, whisker_exchange]
  calc _ = η_ Vᘁ (Vᘁ : E.C)ᘁ ⊗≫ Vᘁ ◁ ((piv V).inv ≫ (λ_ V).inv ≫ f ▷ V) ⊗≫
        (Vᘁ ⊗ V) ◁ G ⊗≫ ε_ V Vᘁ ▷ 𝟙_ E.C ⊗≫ 𝟙 _ := by monoidal
    _ = η_ Vᘁ (Vᘁ : E.C)ᘁ ⊗≫ Vᘁ ◁ ((λ_ (Vᘁ : E.C)ᘁ).inv ≫ f ▷ (Vᘁ : E.C)ᘁ) ⊗≫
        ((Vᘁ ⊗ V) ◁ (T ◁ (piv V).inv ≫ G) ≫ ε_ V Vᘁ ▷ 𝟙_ E.C) ⊗≫ 𝟙 _ := by
        rw [hp]; monoidal
    _ = η_ Vᘁ (Vᘁ : E.C)ᘁ ⊗≫ Vᘁ ◁ ((λ_ (Vᘁ : E.C)ᘁ).inv ≫ f ▷ (Vᘁ : E.C)ᘁ) ⊗≫
        (ε_ V Vᘁ ▷ (T ⊗ (Vᘁ : E.C)ᘁ) ≫ 𝟙_ E.C ◁ (T ◁ (piv V).inv ≫ G)) ⊗≫ 𝟙 _ := by
        rw [whisker_exchange]
    _ = _ := by monoidal

/-- **The closed diagram**: closing the twisted end projection against a vector `f` and a
covector `g` gives `g ∘ E(f)`. -/
theorem core_rot {V T : E.C} (σ : T ⊗ V ⟶ V ⊗ T) (f : 𝟙_ E.C ⟶ V ⊗ T)
    (g : V ⊗ T ⟶ 𝟙_ E.C) :
    trR (E.ι₀ V ≫ tri f V (pmate (V ⊗ T)ᘁ (𝟙_ E.C) g) ⊗≫
      V ◁ (σ ▷ (V ⊗ T)ᘁ ≫ capR (V ⊗ T)) ⊗≫ 𝟙 V) = nsRot V T f ≫ σ ≫ g := by
  set p := pmate (V ⊗ T)ᘁ (𝟙_ E.C) g
  have hx : E.ι₀ V ≫ tri f V p ⊗≫ V ◁ (σ ▷ (V ⊗ T)ᘁ ≫ capR (V ⊗ T)) ⊗≫ 𝟙 V =
      (λ_ V).inv ≫ f ▷ V ≫ (α_ V T V).hom ≫ V ◁ (σ ≫ g) ≫ (ρ_ V).hom := by
    calc _ = (λ_ V).inv ≫ f ▷ V ⊗≫ V ◁ ((T ⊗ V) ◁ p ≫ σ ▷ (V ⊗ T)ᘁ) ⊗≫
          V ◁ capR (V ⊗ T) ⊗≫ 𝟙 V := by
          simp only [ι₀, tri_eq]; monoidal
      _ = (λ_ V).inv ≫ f ▷ V ⊗≫ V ◁ (σ ▷ 𝟙_ E.C ≫ (V ⊗ T) ◁ p) ⊗≫
          V ◁ capR (V ⊗ T) ⊗≫ 𝟙 V := by rw [whisker_exchange]
      _ = (λ_ V).inv ≫ f ▷ V ⊗≫ V ◁ (σ ▷ 𝟙_ E.C) ⊗≫
          V ◁ ((V ⊗ T) ◁ p ≫ capR (V ⊗ T)) ⊗≫ 𝟙 V := by monoidal
      _ = _ := by rw [capR_pmate]; monoidal
  rw [hx, trR_rotate]

end SphericalRealization

end AutoTQFT
