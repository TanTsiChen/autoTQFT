import Mathlib.CategoryTheory.Monoidal.Center

/-!
# The relative centre `Z_K(C)`: monoidal structure

First layer of item 1 of the relative-centre programme (`BUDGET_STATUS.md`).

For a monoidal category `C` and a property `P` of objects (for a rank-one extension, "`U` lies
in the fusion subcategory `K`"), a *relative half-braiding* on `X : C` is a family of
isomorphisms `X ⊗ U ≅ U ⊗ X` for the objects `U` with `P U`, natural in `U` and compatible with
tensor products of such objects. The *relative centre* `RelCentre P` has as objects pairs
`(X, β)`. It is the relative centre `Z_K(C)` of `C` regarded as a `K`-bimodule category,
equivalently the centralizer of `K` in `Z(C)` after de-equivariantization.

This file constructs (following Mathlib's `CategoryTheory.Center`, with every quantifier over
`U` restricted to `P U`):

* the monoidal category structure on `RelCentre P`;
* the monoidal forgetful functor `RelCentre.forget P : RelCentre P ⥤ C`;
* the monoidal restriction functor `RelCentre.ofCenter P : Center C ⥤ RelCentre P`,
  which forgets the half-braiding with the objects outside `P`;
* for `P = ⊤` nothing is lost: `RelCentre.toCenter` turns a relative half-braiding over all
  objects back into a half-braiding.

Not done here: the abelian, rigid, semisimple and spherical structure, finiteness, and the
identification of the simples of `Z_K(C)` with `Z(K) ⊔ M` (the hypotheses `QuadExt.Shape`
of `RelativeCentreArith.lean`).
-/

set_option backward.isDefEq.respectTransparency false
set_option backward.isDefEq.respectTransparency.types false
set_option backward.defeqAttrib.useBackward true

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory

universe v u

variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

/-- A half-braiding of `X` with the objects satisfying `P`. -/
structure RelHalfBraiding (P : C → Prop) (X : C) where
  /-- The isomorphisms `X ⊗ U ≅ U ⊗ X` for `P U`. -/
  β : ∀ U, P U → (X ⊗ U ≅ U ⊗ X)
  /-- Compatibility with tensor products of objects in `P`. -/
  monoidal : ∀ (U U' : C) (hU : P U) (hU' : P U') (h : P (U ⊗ U')),
    (β (U ⊗ U') h).hom =
      (α_ _ _ _).inv ≫ ((β U hU).hom ▷ U') ≫ (α_ _ _ _).hom ≫ (U ◁ (β U' hU').hom) ≫
        (α_ _ _ _).inv
  /-- Naturality in the objects of `P`. -/
  naturality : ∀ {U U' : C} (hU : P U) (hU' : P U') (f : U ⟶ U'),
    (X ◁ f) ≫ (β U' hU').hom = (β U hU).hom ≫ (f ▷ X)

attribute [reassoc] RelHalfBraiding.naturality

variable (P : C → Prop)

/-- The relative centre: objects of `C` with a half-braiding relative to `P`. -/
def RelCentre := Σ X : C, RelHalfBraiding P X

namespace RelCentre

variable {P}

/-- A morphism of the relative centre. -/
@[ext]
structure Hom (X Y : RelCentre P) where
  /-- The underlying morphism. -/
  f : X.1 ⟶ Y.1
  comm : ∀ U (hU : P U), (f ▷ U) ≫ (Y.2.β U hU).hom = (X.2.β U hU).hom ≫ (U ◁ f)

attribute [reassoc (attr := simp)] Hom.comm

instance : Quiver (RelCentre P) where
  Hom := Hom

@[ext]
theorem ext {X Y : RelCentre P} (f g : X ⟶ Y) (w : f.f = g.f) : f = g := by
  cases f; cases g; congr

instance : Category (RelCentre P) where
  id X := { f := 𝟙 X.1, comm := fun U _ => by simp }
  comp f g := { f := f.f ≫ g.f, comm := fun U hU => (by
    rw [comp_whiskerRight, Category.assoc, Hom.comm, Hom.comm_assoc,
      MonoidalCategory.whiskerLeft_comp]) }

@[simp]
theorem id_f (X : RelCentre P) : Hom.f (𝟙 X) = 𝟙 X.1 := rfl

@[simp]
theorem comp_f {X Y Z : RelCentre P} (f : X ⟶ Y) (g : Y ⟶ Z) : (f ≫ g).f = f.f ≫ g.f := rfl

/-- An isomorphism of the relative centre from one whose underlying morphism is invertible. -/
@[simps]
def isoMk {X Y : RelCentre P} (f : X ⟶ Y) [IsIso f.f] : X ≅ Y where
  hom := f
  inv := ⟨inv f.f, fun U hU => by
    simp [← cancel_epi (f.f ▷ U), ← comp_whiskerRight_assoc,
      ← MonoidalCategory.whiskerLeft_comp]⟩

instance isIso_of_f_isIso {X Y : RelCentre P} (f : X ⟶ Y) [IsIso f.f] : IsIso f := by
  change IsIso (isoMk f).hom
  infer_instance

/-- The tensor product of two objects of the relative centre. -/
@[simps]
def tensorObj (X Y : RelCentre P) : RelCentre P :=
  ⟨X.1 ⊗ Y.1,
    { β := fun U hU =>
        α_ _ _ _ ≪≫
          (whiskerLeftIso X.1 (Y.2.β U hU)) ≪≫ (α_ _ _ _).symm ≪≫
            (whiskerRightIso (X.2.β U hU) Y.1) ≪≫ α_ _ _ _
      monoidal := fun U U' hU hU' h => by
        simp only [Iso.trans_hom, whiskerLeftIso_hom, Iso.symm_hom, whiskerRightIso_hom,
          X.2.monoidal U U' hU hU' h, Y.2.monoidal U U' hU hU' h]
        calc
          _ = 𝟙 _ ⊗≫
            X.1 ◁ (Y.2.β U hU).hom ▷ U' ⊗≫
              (_ ◁ (Y.2.β U' hU').hom ≫
                (X.2.β U hU).hom ▷ _) ⊗≫
                  U ◁ (X.2.β U' hU').hom ▷ Y.1 ⊗≫ 𝟙 _ := by monoidal
          _ = _ := by rw [whisker_exchange]; monoidal
      naturality := fun {U U'} hU hU' f => by
        simp only [Iso.trans_hom, whiskerLeftIso_hom, Iso.symm_hom, whiskerRightIso_hom]
        calc
          _ = 𝟙 _ ⊗≫
            (X.1 ◁ (Y.1 ◁ f ≫ (Y.2.β U' hU').hom)) ⊗≫
              (X.2.β U' hU').hom ▷ Y.1 ⊗≫ 𝟙 _ := by monoidal
          _ = 𝟙 _ ⊗≫
            X.1 ◁ (Y.2.β U hU).hom ⊗≫
              (X.1 ◁ f ≫ (X.2.β U' hU').hom) ▷ Y.1 ⊗≫ 𝟙 _ := by
            rw [Y.2.naturality hU hU']; monoidal
          _ = _ := by rw [X.2.naturality hU hU']; monoidal }⟩

@[reassoc]
theorem whiskerLeft_comm (X : RelCentre P) {Y₁ Y₂ : RelCentre P} (f : Y₁ ⟶ Y₂) (U : C)
    (hU : P U) :
    (X.1 ◁ f.f) ▷ U ≫ ((tensorObj X Y₂).2.β U hU).hom =
      ((tensorObj X Y₁).2.β U hU).hom ≫ U ◁ X.1 ◁ f.f := by
  dsimp only [tensorObj_fst, tensorObj_snd_β, Iso.trans_hom, whiskerLeftIso_hom,
    Iso.symm_hom, whiskerRightIso_hom]
  calc
    _ = 𝟙 _ ⊗≫
      X.fst ◁ (f.f ▷ U ≫ (Y₂.snd.β U hU).hom) ⊗≫
        (X.snd.β U hU).hom ▷ Y₂.fst ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫
      X.fst ◁ (Y₁.snd.β U hU).hom ⊗≫
        ((X.fst ⊗ U) ◁ f.f ≫ (X.snd.β U hU).hom ▷ Y₂.fst) ⊗≫ 𝟙 _ := by
      rw [f.comm]; monoidal
    _ = _ := by rw [whisker_exchange]; monoidal

/-- Left whiskering in the relative centre. -/
def whiskerLeft (X : RelCentre P) {Y₁ Y₂ : RelCentre P} (f : Y₁ ⟶ Y₂) :
    tensorObj X Y₁ ⟶ tensorObj X Y₂ where
  f := X.1 ◁ f.f
  comm U hU := whiskerLeft_comm X f U hU

@[reassoc]
theorem whiskerRight_comm {X₁ X₂ : RelCentre P} (f : X₁ ⟶ X₂) (Y : RelCentre P) (U : C)
    (hU : P U) :
    f.f ▷ Y.1 ▷ U ≫ ((tensorObj X₂ Y).2.β U hU).hom =
      ((tensorObj X₁ Y).2.β U hU).hom ≫ U ◁ f.f ▷ Y.1 := by
  dsimp only [tensorObj_fst, tensorObj_snd_β, Iso.trans_hom, whiskerLeftIso_hom,
    Iso.symm_hom, whiskerRightIso_hom]
  calc
    _ = 𝟙 _ ⊗≫
      (f.f ▷ (Y.fst ⊗ U) ≫ X₂.fst ◁ (Y.snd.β U hU).hom) ⊗≫
        (X₂.snd.β U hU).hom ▷ Y.fst ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫
      X₁.fst ◁ (Y.snd.β U hU).hom ⊗≫
        (f.f ▷ U ≫ (X₂.snd.β U hU).hom) ▷ Y.fst ⊗≫ 𝟙 _ := by
      rw [← whisker_exchange]; monoidal
    _ = _ := by rw [f.comm]; monoidal

/-- Right whiskering in the relative centre. -/
def whiskerRight {X₁ X₂ : RelCentre P} (f : X₁ ⟶ X₂) (Y : RelCentre P) :
    tensorObj X₁ Y ⟶ tensorObj X₂ Y where
  f := f.f ▷ Y.1
  comm U hU := whiskerRight_comm f Y U hU

/-- The tensor product of morphisms. -/
@[simps]
def tensorHom {X₁ Y₁ X₂ Y₂ : RelCentre P} (f : X₁ ⟶ Y₁) (g : X₂ ⟶ Y₂) :
    tensorObj X₁ X₂ ⟶ tensorObj Y₁ Y₂ where
  f := f.f ⊗ₘ g.f
  comm U hU := by
    rw [tensorHom_def, comp_whiskerRight_assoc, whiskerLeft_comm, whiskerRight_comm_assoc,
      MonoidalCategory.whiskerLeft_comp]

/-- The unit object. -/
@[simps]
def tensorUnit : RelCentre P :=
  ⟨𝟙_ C, { β := fun U _ => λ_ U ≪≫ (ρ_ U).symm
           monoidal := fun U U' _ _ _ => by simp
           naturality := fun _ _ f => by simp }⟩

/-- The associator. -/
def associator (X Y Z : RelCentre P) :
    tensorObj (tensorObj X Y) Z ≅ tensorObj X (tensorObj Y Z) :=
  isoMk ⟨(α_ X.1 Y.1 Z.1).hom, fun U hU => by simp⟩

/-- The left unitor. -/
def leftUnitor (X : RelCentre P) : tensorObj tensorUnit X ≅ X :=
  isoMk ⟨(λ_ X.1).hom, fun U hU => by simp⟩

/-- The right unitor. -/
def rightUnitor (X : RelCentre P) : tensorObj X tensorUnit ≅ X :=
  isoMk ⟨(ρ_ X.1).hom, fun U hU => by simp⟩

section

attribute [local simp] associator_naturality leftUnitor_naturality rightUnitor_naturality pentagon

attribute [local simp] RelCentre.associator RelCentre.leftUnitor RelCentre.rightUnitor

attribute [local simp] RelCentre.whiskerLeft RelCentre.whiskerRight RelCentre.tensorHom

instance : MonoidalCategory (RelCentre P) where
  tensorObj X Y := tensorObj X Y
  tensorHom f g := tensorHom f g
  tensorHom_def := by intros; ext; simp [tensorHom_def]
  whiskerLeft X _ _ f := whiskerLeft X f
  whiskerRight f Y := whiskerRight f Y
  tensorUnit := tensorUnit
  associator := associator
  leftUnitor := leftUnitor
  rightUnitor := rightUnitor

end

@[simp]
theorem tensor_fst (X Y : RelCentre P) : (X ⊗ Y).1 = X.1 ⊗ Y.1 := rfl

@[simp]
theorem tensor_f {X₁ Y₁ X₂ Y₂ : RelCentre P} (f : X₁ ⟶ Y₁) (g : X₂ ⟶ Y₂) :
    (f ⊗ₘ g).f = f.f ⊗ₘ g.f := rfl

@[simp]
theorem whiskerLeft_f (X : RelCentre P) {Y₁ Y₂ : RelCentre P} (f : Y₁ ⟶ Y₂) :
    (X ◁ f).f = X.1 ◁ f.f := rfl

@[simp]
theorem whiskerRight_f {X₁ X₂ : RelCentre P} (f : X₁ ⟶ X₂) (Y : RelCentre P) :
    (f ▷ Y).f = f.f ▷ Y.1 := rfl

@[simp]
theorem tensor_β (X Y : RelCentre P) (U : C) (hU : P U) :
    (X ⊗ Y).2.β U hU =
      α_ _ _ _ ≪≫
        (whiskerLeftIso X.1 (Y.2.β U hU)) ≪≫ (α_ _ _ _).symm ≪≫
          (whiskerRightIso (X.2.β U hU) Y.1) ≪≫ α_ _ _ _ := rfl

@[simp]
theorem tensorUnit_β (U : C) (hU : P U) :
    (𝟙_ (RelCentre P)).2.β U hU = λ_ U ≪≫ (ρ_ U).symm := rfl

@[simp]
theorem associator_hom_f (X Y Z : RelCentre P) :
    Hom.f (α_ X Y Z).hom = (α_ X.1 Y.1 Z.1).hom := rfl

@[simp]
theorem leftUnitor_hom_f (X : RelCentre P) : Hom.f (λ_ X).hom = (λ_ X.1).hom := rfl

@[simp]
theorem rightUnitor_hom_f (X : RelCentre P) : Hom.f (ρ_ X).hom = (ρ_ X.1).hom := rfl

variable (P)

/-- The forgetful functor `Z_K(C) ⥤ C`. -/
@[simps]
def forget : RelCentre P ⥤ C where
  obj X := X.1
  map f := f.f

instance : (forget P).Monoidal :=
  Functor.CoreMonoidal.toMonoidal
    { εIso := Iso.refl _
      μIso := fun _ _ ↦ Iso.refl _ }

instance : (forget P).Faithful where
  map_injective {_ _} f g h := ext f g h

instance : (forget P).ReflectsIsomorphisms where
  reflects f i := by dsimp at i; change IsIso (isoMk f).hom; infer_instance

/-- The restriction functor `Z(C) ⥤ Z_K(C)`: keep only the half-braiding with `P`. -/
@[simps]
def ofCenter : Center C ⥤ RelCentre P where
  obj X := ⟨X.1, { β := fun U _ => X.2.β U
                   monoidal := fun U U' _ _ _ => X.2.monoidal U U'
                   naturality := fun _ _ f => X.2.naturality f }⟩
  map f := ⟨f.f, fun U _ => f.comm U⟩

instance : (ofCenter P).Monoidal :=
  Functor.CoreMonoidal.toMonoidal
    { εIso := isoMk ⟨𝟙 _, fun U _ => by simp⟩
      μIso := fun X Y ↦ isoMk ⟨𝟙 _, fun U _ => by simp⟩ }

/-- The restriction functor lies over `C`. -/
theorem ofCenter_comp_forget : ofCenter P ⋙ forget P = Center.forget C := rfl

/-- For `P = ⊤` a relative half-braiding is an ordinary half-braiding. -/
@[simps]
def toCenter : RelCentre (fun _ : C => True) ⥤ Center C where
  obj X := ⟨X.1, { β := fun U => X.2.β U trivial
                   monoidal := fun U U' => X.2.monoidal U U' trivial trivial trivial
                   naturality := fun f => X.2.naturality trivial trivial f }⟩
  map f := ⟨f.f, fun U => f.comm U trivial⟩

/-- `toCenter` inverts restriction to `P = ⊤`, on objects. -/
theorem toCenter_ofCenter_obj (X : Center C) :
    (toCenter.obj ((ofCenter fun _ : C => True).obj X)).1 = X.1 := rfl

end RelCentre

end AutoTQFT

end
