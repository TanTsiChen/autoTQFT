import RepFiber

/-!
# Fiber functors on a monoidal linear category, and their pullback

`CatFiber C` is a `ℂ`-linear strong monoidal functor `C → Vec`, given elementwise exactly as
`RepFiber G` (which is the case `C = Rep(G)`).  A fiber functor can be pulled back along a
`ℂ`-linear additive monoidal functor `F : D ⥤ C` (`CatFiber.pullback`), and a fiber functor on
`FDRep ℂ G` is a `RepFiber G` (`CatFiber.toRepFiber`).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory
open scoped TensorProduct

universe u v

/-- **A fiber functor on a monoidal `ℂ`-linear category**, given elementwise. -/
structure CatFiber (C : Type u) [Category.{v} C] [Preadditive C] [Linear ℂ C]
    [MonoidalCategory C] where
  T : C → Type
  [acg : ∀ V, AddCommGroup (T V)]
  [mod : ∀ V, Module ℂ (T V)]
  [fd : ∀ V, FiniteDimensional ℂ (T V)]
  map : ∀ {V W : C}, (V ⟶ W) → T V →ₗ[ℂ] T W
  map_id : ∀ V (a : T V), map (𝟙 V) a = a
  map_comp : ∀ {U V W : C} (f : U ⟶ V) (g : V ⟶ W) (a : T U),
    map (f ≫ g) a = map g (map f a)
  map_add : ∀ {V W : C} (f g : V ⟶ W) (a : T V), map (f + g) a = map f a + map g a
  map_smul : ∀ {V W : C} (c : ℂ) (f : V ⟶ W) (a : T V), map (c • f) a = c • map f a
  mu : ∀ V W, T V →ₗ[ℂ] T W →ₗ[ℂ] T (V ⊗ W)
  mu_natural : ∀ {V V' W W' : C} (f : V ⟶ V') (g : W ⟶ W') (a : T V) (b : T W),
    map (f ⊗ₘ g) (mu V W a b) = mu V' W' (map f a) (map g b)
  mu_assoc : ∀ (U V W : C) (a : T U) (b : T V) (c : T W),
    map (α_ U V W).hom (mu _ _ (mu U V a b) c) = mu U _ a (mu V W b c)
  e : T (𝟙_ C)
  unit_left : ∀ V (b : T V), map (λ_ V).hom (mu _ V e b) = b
  unit_right : ∀ V (a : T V), map (ρ_ V).hom (mu V _ a e) = a
  bij : ∀ V W, Function.Bijective (TensorProduct.lift (mu V W))
  finrank_unit : Module.finrank ℂ (T (𝟙_ C)) = 1

attribute [instance] CatFiber.acg CatFiber.mod CatFiber.fd

namespace CatFiber

variable {C : Type u} [Category.{v} C] [Preadditive C] [Linear ℂ C] [MonoidalCategory C]
  (Φ : CatFiber C)

theorem map_inv_hom {V W : C} (i : V ≅ W) (a : Φ.T V) : Φ.map i.inv (Φ.map i.hom a) = a := by
  rw [← map_comp, i.hom_inv_id, map_id]

theorem map_hom_inv {V W : C} (i : V ≅ W) (a : Φ.T W) : Φ.map i.hom (Φ.map i.inv a) = a := by
  rw [← map_comp, i.inv_hom_id, map_id]

theorem map_whiskerRight {V V' : C} (f : V ⟶ V') (W : C) (a : Φ.T V) (b : Φ.T W) :
    Φ.map (f ▷ W) (Φ.mu V W a b) = Φ.mu V' W (Φ.map f a) b := by
  rw [← tensorHom_id, mu_natural, map_id]

theorem map_whiskerLeft (V : C) {W W' : C} (g : W ⟶ W') (a : Φ.T V) (b : Φ.T W) :
    Φ.map (V ◁ g) (Φ.mu V W a b) = Φ.mu V W' a (Φ.map g b) := by
  rw [← id_tensorHom, mu_natural, map_id]

/-- The linear isomorphism induced by an isomorphism. -/
def mapIso {V W : C} (i : V ≅ W) : Φ.T V ≃ₗ[ℂ] Φ.T W :=
  LinearEquiv.ofLinearMap (Φ.map i.hom) (Φ.map i.inv)
    (LinearMap.ext fun a => Φ.map_hom_inv i a) (LinearMap.ext fun a => Φ.map_inv_hom i a)

theorem mapIso_apply {V W : C} (i : V ≅ W) (a : Φ.T V) : Φ.mapIso i a = Φ.map i.hom a := rfl

/-! ### Pullback along a monoidal functor -/

variable {D : Type*} [Category D] [Preadditive D] [Linear ℂ D] [MonoidalCategory D]

open Functor.LaxMonoidal in
/-- **Pullback of a fiber functor** along a `ℂ`-linear additive monoidal functor. -/
def pullback (F : D ⥤ C) [F.Monoidal] [F.Additive] [F.Linear ℂ] : CatFiber D where
  T V := Φ.T (F.obj V)
  map f := Φ.map (F.map f)
  map_id V a := by rw [F.map_id, Φ.map_id]
  map_comp f g a := by rw [F.map_comp, Φ.map_comp]
  map_add f g a := by rw [F.map_add, Φ.map_add]
  map_smul c f a := by rw [Functor.Linear.map_smul, Φ.map_smul]
  mu V W := (Φ.mu (F.obj V) (F.obj W)).compr₂ (Φ.map (μ F V W))
  mu_natural f g a b := by
    simp only [LinearMap.compr₂_apply]
    rw [← Φ.mu_natural, ← Φ.map_comp, ← Φ.map_comp, μ_natural]
  mu_assoc U V W a b c := by
    simp only [LinearMap.compr₂_apply]
    rw [← Φ.map_whiskerRight, ← Φ.map_whiskerLeft, ← Φ.mu_assoc]
    simp only [← Φ.map_comp, Category.assoc]
    rw [associativity]
  e := Φ.map (ε F) Φ.e
  unit_left V b := by
    simp only [LinearMap.compr₂_apply]
    rw [← Φ.map_whiskerRight, ← Φ.map_comp, ← Φ.map_comp, ← left_unitality,
      Φ.unit_left]
  unit_right V a := by
    simp only [LinearMap.compr₂_apply]
    rw [← Φ.map_whiskerLeft, ← Φ.map_comp, ← Φ.map_comp, ← right_unitality,
      Φ.unit_right]
  bij V W := by
    have : TensorProduct.lift ((Φ.mu (F.obj V) (F.obj W)).compr₂ (Φ.map (μ F V W))) =
        (Φ.mapIso (Functor.Monoidal.μIso F V W)).toLinearMap ∘ₗ
          TensorProduct.lift (Φ.mu (F.obj V) (F.obj W)) := by
      apply TensorProduct.ext'
      intro a b
      rfl
    rw [this, LinearMap.coe_comp]
    exact (Φ.mapIso _).bijective.comp (Φ.bij _ _)
  finrank_unit := by
    rw [← (Φ.mapIso (Functor.Monoidal.εIso F)).finrank_eq]
    exact Φ.finrank_unit

theorem pullback_T (F : D ⥤ C) [F.Monoidal] [F.Additive] [F.Linear ℂ] (V : D) :
    (Φ.pullback F).T V = Φ.T (F.obj V) := rfl

theorem pullback_map (F : D ⥤ C) [F.Monoidal] [F.Additive] [F.Linear ℂ] {V W : D} (f : V ⟶ W)
    (a : Φ.T (F.obj V)) : (Φ.pullback F).map f a = Φ.map (F.map f) a := rfl

theorem pullback_mu (F : D ⥤ C) [F.Monoidal] [F.Additive] [F.Linear ℂ] (V W : D)
    (a : Φ.T (F.obj V)) (b : Φ.T (F.obj W)) :
    (Φ.pullback F).mu V W a b = Φ.map (Functor.LaxMonoidal.μ F V W) (Φ.mu _ _ a b) := rfl

/-! ### Transporting a symmetry along an equivalence -/

section Transport

variable [BraidedCategory D] (e : C ≌ D) [e.functor.Monoidal]

open Functor.LaxMonoidal Functor.Monoidal

attribute [local instance] Equivalence.inverseMonoidal

/-- The braiding of `D`, transported to `C` along the equivalence `e`. -/
def transBraid (A B : C) : A ⊗ B ⟶ B ⊗ A :=
  (e.unitIso.hom.app A ⊗ₘ e.unitIso.hom.app B) ≫
    μ e.inverse (e.functor.obj A) (e.functor.obj B) ≫
      e.inverse.map (β_ (e.functor.obj A) (e.functor.obj B)).hom ≫
        (μIso e.inverse (e.functor.obj B) (e.functor.obj A)).inv ≫
          (e.unitIso.inv.app B ⊗ₘ e.unitIso.inv.app A)

/-- **Symmetry transport**: if the pullback of `Φ` along `e⁻¹` is symmetric for the braiding of
`D`, then `Φ` is symmetric for the transported braiding. -/
theorem symm_transport [e.inverse.Additive] [e.inverse.Linear ℂ]
    (hsymm : ∀ (V W : D) (a : (Φ.pullback e.inverse).T V) (b : (Φ.pullback e.inverse).T W),
      (Φ.pullback e.inverse).map (β_ V W).hom ((Φ.pullback e.inverse).mu V W a b) =
        (Φ.pullback e.inverse).mu W V b a)
    (A B : C) (a : Φ.T A) (b : Φ.T B) :
    Φ.map (transBraid e A B) (Φ.mu A B a b) = Φ.mu B A b a := by
  have h := hsymm (e.functor.obj A) (e.functor.obj B) (Φ.map (e.unitIso.hom.app A) a)
    (Φ.map (e.unitIso.hom.app B) b)
  rw [pullback_mu, pullback_mu, pullback_map, ← Φ.map_comp] at h
  simp only [transBraid, Φ.map_comp, Φ.mu_natural]
  rw [← Φ.map_comp _ (e.inverse.map _)]
  erw [h]
  erw [Φ.map_inv_hom (μIso e.inverse (e.functor.obj B) (e.functor.obj A))]
  rw [Φ.mu_natural]
  rw [← Φ.map_comp, ← Φ.map_comp, ← NatTrans.comp_app, ← NatTrans.comp_app, Iso.hom_inv_id,
    NatTrans.id_app, NatTrans.id_app, Φ.map_id, Φ.map_id]

end Transport

end CatFiber

/-- A fiber functor on `FDRep ℂ G` is a `RepFiber G`. -/
def CatFiber.toRepFiber {G : Type} [Group G] (Φ : CatFiber (FDRep ℂ G)) : RepFiber G where
  T := Φ.T
  map := Φ.map
  map_id := Φ.map_id
  map_comp := Φ.map_comp
  map_add := Φ.map_add
  map_smul := Φ.map_smul
  mu := Φ.mu
  mu_natural := Φ.mu_natural
  mu_assoc := Φ.mu_assoc
  e := Φ.e
  unit_left := Φ.unit_left
  unit_right := Φ.unit_right
  bij := Φ.bij
  finrank_unit := Φ.finrank_unit

end AutoTQFT
