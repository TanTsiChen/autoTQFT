import SubringRealization
import SphericalRealization

/-!
# The spherical structure of a fusion subcategory

For a spherical realization `E` of `R` and a fusion subring `P`, the full subcategory of objects
supported on `P` inherits the pivotal structure of `E` (all structure maps are computed in the
ambient category through the fully faithful inclusion), and it is spherical. This gives a
spherical realization `SubSph.subSph E P` of `R.sub`, with the same spherical dimensions
(`subSph_dimS`).
-/

noncomputable section
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

namespace SubSph

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) (P : ι → Prop) [hP : Fact (R.IsSubring P)]

instance instMon : (E.Supp P).IsMonoidal := E.suppIsMonoidal P hP.out

instance instRigid : RigidCategory (E.Supp P).FullSubcategory := E.suppRigidCategory P hP.out

variable {E P}

theorem coev_hom (X : (E.Supp P).FullSubcategory) :
    (η_ X Xᘁ).hom = η_ X.obj X.objᘁ := by
  show ((E.Supp P).ι.map (η_ X Xᘁ)) = _
  refine ((E.Supp P).ι.map_preimage _).trans ?_
  change 𝟙 _ ≫ η_ X.obj X.objᘁ ≫ 𝟙 _ = _
  simp

theorem ev_hom (X : (E.Supp P).FullSubcategory) :
    (ε_ X Xᘁ).hom = ε_ X.obj X.objᘁ := by
  show ((E.Supp P).ι.map (ε_ X Xᘁ)) = _
  refine ((E.Supp P).ι.map_preimage _).trans ?_
  change 𝟙 _ ≫ ε_ X.obj X.objᘁ ≫ 𝟙 _ = _
  simp

@[simp] theorem dual_obj (X : (E.Supp P).FullSubcategory) : (Xᘁ).obj = X.objᘁ := rfl

theorem mate_hom {X Y : (E.Supp P).FullSubcategory} (f : X ⟶ Y) :
    (fᘁ).hom = (f.hom)ᘁ := by
  unfold rightAdjointMate
  simp [coev_hom, ev_hom]

theorem coev_tensor_hom (X Y : (E.Supp P).FullSubcategory) :
    (η_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ)).hom = η_ (X.obj ⊗ Y.obj) (Y.objᘁ ⊗ X.objᘁ) := by
  have e1 : η_ (X ⊗ Y) (Yᘁ ⊗ Xᘁ) = η_ X Xᘁ ⊗≫ (X ◁ η_ Y Yᘁ) ▷ Xᘁ ⊗≫ 𝟙 _ := rfl
  have e2 : η_ (X.obj ⊗ Y.obj) (Y.objᘁ ⊗ X.objᘁ) =
      η_ X.obj X.objᘁ ⊗≫ (X.obj ◁ η_ Y.obj Y.objᘁ) ▷ X.objᘁ ⊗≫ 𝟙 _ := rfl
  rw [e1, e2]
  simp [monoidalComp, coev_hom]

theorem rdt_hom (X Y : (E.Supp P).FullSubcategory) :
    (rightDualTensorIso X Y).hom.hom = (rightDualTensorIso X.obj Y.obj).hom := by
  simp only [rightDualTensorIso, rightDualIso, rightAdjointMate]
  simp [ev_hom, coev_tensor_hom]

omit hP in
theorem inv_hom_of_hom {A B : (E.Supp P).FullSubcategory} (e : A ≅ B) (f : A.obj ≅ B.obj)
    (hf : e.hom.hom = f.hom) : e.inv.hom = f.inv := by
  have h1 : e.hom.hom ≫ e.inv.hom = 𝟙 _ := by
    rw [← ObjectProperty.FullSubcategory.comp_hom, e.hom_inv_id]; rfl
  rw [hf] at h1
  calc e.inv.hom = f.inv ≫ (f.hom ≫ e.inv.hom) := by simp
    _ = f.inv := by rw [h1]; simp

theorem rdu_hom :
    (rightDualUnitIso (C := (E.Supp P).FullSubcategory)).hom.hom =
      (rightDualUnitIso (C := E.C)).hom := by
  simp only [rightDualUnitIso, rightDualIso, rightAdjointMate]
  have e1 : η_ (𝟙_ (E.Supp P).FullSubcategory) (𝟙_ (E.Supp P).FullSubcategory) =
    (ρ_ _).inv := rfl
  have e2 : η_ (𝟙_ E.C) (𝟙_ E.C) = (ρ_ _).inv := rfl
  simp [ev_hom, e1, e2]

theorem ddt_hom (X Y : (E.Supp P).FullSubcategory) :
    (doubleDualTensorIso X Y).hom.hom = (doubleDualTensorIso X.obj Y.obj).hom := by
  simp only [doubleDualTensorIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
    ObjectProperty.FullSubcategory.comp_hom, mate_hom, rdt_hom]
  rw [inv_hom_of_hom _ _ (rdt_hom _ _)]
  rfl

theorem ddu_hom :
    (doubleDualUnitIso (C := (E.Supp P).FullSubcategory)).hom.hom =
      (doubleDualUnitIso (C := E.C)).hom := by
  simp only [doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom, rightMateIso,
    ObjectProperty.FullSubcategory.comp_hom, mate_hom, rdu_hom]
  rw [inv_hom_of_hom _ _ rdu_hom]

variable (E P) in
/-- The pivotal structure of the supported subcategory, lifted from the ambient one. -/
instance instPiv : PivotalStructure (E.Supp P).FullSubcategory where
  piv X := (E.Supp P).isoMk (PivotalStructure.piv X.obj)
  naturality {X Y} f := by
    apply ObjectProperty.hom_ext
    simp only [ObjectProperty.FullSubcategory.comp_hom, ObjectProperty.isoMk_hom,
      ObjectProperty.homMk_hom, mate_hom]
    exact PivotalStructure.naturality f.hom
  tensor X Y := by
    apply ObjectProperty.hom_ext
    simp only [ObjectProperty.FullSubcategory.comp_hom, ObjectProperty.isoMk_hom,
      ObjectProperty.homMk_hom, ddt_hom]
    exact PivotalStructure.tensor X.obj Y.obj
  unit := by
    apply ObjectProperty.hom_ext
    simp only [ObjectProperty.isoMk_hom, ObjectProperty.homMk_hom, ddu_hom]
    exact PivotalStructure.unit

theorem trR_hom {X : (E.Supp P).FullSubcategory} (f : X ⟶ X) : (trR f).hom = trR f.hom := by
  simp [trR, coev_hom, ev_hom]
  rfl

theorem trL_hom {X : (E.Supp P).FullSubcategory} (f : X ⟶ X) : (trL f).hom = trL f.hom := by
  simp [trL, coev_hom, ev_hom]
  rfl

variable (E P) in
instance instSph : SphericalStructure (E.Supp P).FullSubcategory where
  trace_eq X f := by
    apply ObjectProperty.hom_ext
    rw [trR_hom, trL_hom]
    exact SphericalStructure.trace_eq X.obj f.hom

variable (E P) in
/-- The spherical realization of the fusion subring on the supported subcategory. -/
def subSph [DecidablePred P] : SphericalRealization (R.sub hP.out) where
  toFusionRealization := E.toFusionRealization.sub hP.out
  spherical := instSph E P

theorem subSph_dimS [DecidablePred P] (i : {i // P i}) :
    (subSph E P).dimS i = E.dimS i.1 := by
  change (subSph E P).toFusionRealization.sc (dimR (E.toFusionRealization.subSimple P i)) = _
  rw [FusionRealization.sc_eq_iff]
  apply ObjectProperty.hom_ext
  change (dimR (E.toFusionRealization.subSimple P i)).hom = _
  rw [dimR, trR_hom]
  change dimR (E.S i.1) = _
  rw [← E.toFusionRealization.smul_sc (dimR (E.S i.1))]
  rfl

end SubSph
end AutoTQFT
