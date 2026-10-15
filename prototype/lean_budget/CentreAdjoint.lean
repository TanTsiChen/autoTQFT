import CentreLeftAdj

/-!
# The induction functor is left adjoint to the forgetful functor
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

attribute [local instance] Center.abelian Center.linear

theorem unitF_split (Z : Center E.C) : E.unitF Z ≫ E.cV Z.1 = 𝟙 Z.1 := E.unitF_cV Z

/-- A map into `ind (F Z)` equalising the two canonical maps factors through the unit. -/
theorem factor_unitZ {Y Z : Center E.C} (g : Y ⟶ E.ind.obj Z.1)
    (hg : g ≫ E.unitZ (E.ind.obj Z.1) = g ≫ E.ind.map (E.unitZ Z).f) :
    ∃ h : Y ⟶ Z, h ≫ E.unitZ Z = g := by
  have e1 : E.Rbmap (E.unitF Z) ≫ E.cV (E.Rb Z.1) = E.cV Z.1 ≫ E.unitF Z := E.cV_nat _
  have e2 : g.f ≫ E.Rbmap (E.unitF Z) = g.f ≫ E.unitF (E.ind.obj Z.1) :=
    congrArg Center.Hom.f hg.symm
  have e3 : E.unitF (E.ind.obj Z.1) ≫ E.cV (E.Rb Z.1) = 𝟙 _ := E.unitF_cV _
  have key : (g.f ≫ E.cV Z.1) ≫ E.unitF Z = g.f :=
    (Category.assoc _ _ _).trans <| (congrArg (g.f ≫ ·) e1.symm).trans <|
      (Category.assoc _ _ _).symm.trans <| (congrArg (· ≫ E.cV (E.Rb Z.1)) e2).trans <|
      (Category.assoc _ _ _).trans <| (congrArg (g.f ≫ ·) e3).trans (Category.comp_id _)
  refine ⟨⟨g.f ≫ E.cV Z.1, fun U => ?_⟩, Center.Hom.ext key⟩
  have hm : ∀ {A : E.C} (a b : A ⟶ U ⊗ Z.1), a ≫ U ◁ E.unitF Z = b ≫ U ◁ E.unitF Z → a = b := by
    intro A a b hab
    have := congrArg (· ≫ U ◁ E.cV Z.1) hab
    simpa [← MonoidalCategory.whiskerLeft_comp, unitF_cV] using this
  apply hm
  rw [Category.assoc, ← E.unitF_comm Z U, ← Category.assoc, ← comp_whiskerRight, key,
    Category.assoc, ← MonoidalCategory.whiskerLeft_comp, key]
  exact g.comm U

theorem PhiL_surjective (V : E.C) (Z : Center E.C) : Function.Surjective (E.PhiL V Z) := by
  intro f
  obtain ⟨g, hg⟩ := E.PhiL_surjective_ind V Z.1 (f ≫ E.unitF Z)
  have h' : E.uV V ≫ g.f = f ≫ E.unitF Z := hg
  have hn : E.unitF Z ≫ E.unitF (E.ind.obj Z.1) = E.unitF Z ≫ E.Rbmap (E.unitF Z) :=
    E.unitF_nat (E.unitZ Z)
  have hk : E.uV V ≫ g.f ≫ E.unitF (E.ind.obj Z.1) = E.uV V ≫ g.f ≫ E.Rbmap (E.unitF Z) :=
    (Category.assoc _ _ _).symm.trans <|
      (congrArg (· ≫ E.unitF (E.ind.obj Z.1)) h').trans <| (Category.assoc _ _ _).trans <|
      (congrArg (f ≫ ·) hn).trans <| (Category.assoc _ _ _).symm.trans <|
      (congrArg (· ≫ E.Rbmap (E.unitF Z)) h'.symm).trans (Category.assoc _ _ _)
  have heq : g ≫ E.unitZ (E.ind.obj Z.1) = g ≫ E.ind.map (E.unitZ Z).f := by
    exact E.PhiL_injective V _ hk
  obtain ⟨h, hh⟩ := E.factor_unitZ g heq
  refine ⟨h, ?_⟩
  have hgf : g.f = h.f ≫ E.unitF Z := congrArg Center.Hom.f hh.symm
  have h3 : (E.uV V ≫ h.f) ≫ E.unitF Z = f ≫ E.unitF Z :=
    ((Category.assoc _ _ _).trans (congrArg (E.uV V ≫ ·) hgf.symm)).trans h'
  have h4 := congrArg (· ≫ E.cV Z.1) h3
  change E.uV V ≫ h.f = f
  exact (Category.comp_id _).symm.trans <|
    (congrArg ((E.uV V ≫ h.f) ≫ ·) (E.unitF_cV Z).symm).trans <|
    (Category.assoc _ _ _).symm.trans <| h4.trans <| (Category.assoc _ _ _).trans <|
    (congrArg (f ≫ ·) (E.unitF_cV Z)).trans (Category.comp_id _)

/-- The bijection `Hom(I V, Z) ≃ Hom(V, F Z)`. -/
def homEquivL (V : E.C) (Z : Center E.C) : (E.ind.obj V ⟶ Z) ≃ (V ⟶ Z.1) :=
  Equiv.ofBijective (E.PhiL V Z) ⟨E.PhiL_injective V Z, E.PhiL_surjective V Z⟩

/-- **`I ⊣ F`**. -/
def adjIF : E.ind ⊣ Center.forget E.C :=
  Adjunction.mkOfHomEquiv
    { homEquiv := E.homEquivL
      homEquiv_naturality_left_symm := by
        intro V' V Z f g
        apply (E.homEquivL V' Z).injective
        refine ((E.homEquivL V' Z).apply_symm_apply _).trans ?_
        change f ≫ g = E.uV V' ≫ (E.Rbmap f ≫ ((E.homEquivL V Z).symm g).f)
        have hs : E.uV V ≫ ((E.homEquivL V Z).symm g).f = g :=
          (E.homEquivL V Z).apply_symm_apply g
        exact (congrArg (f ≫ ·) hs.symm).trans <| (Category.assoc _ _ _).symm.trans <|
          (congrArg (· ≫ ((E.homEquivL V Z).symm g).f) (E.uV_nat f).symm).trans
            (Category.assoc _ _ _)
      homEquiv_naturality_right := by
        intro V Z Z' f g
        change E.uV V ≫ (f ≫ g).f = (E.uV V ≫ f.f) ≫ g.f
        exact (Category.assoc _ _ _).symm }

end SphericalRealization

end AutoTQFT
