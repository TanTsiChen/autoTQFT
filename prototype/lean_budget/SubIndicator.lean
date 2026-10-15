import NSCor82

/-!
# Indicators of a fusion subcategory

The Frobenius–Schur indicators of a labelled simple of a fusion subring, computed in the
spherical realization `SubSph.subSph E P` of the supported full subcategory, agree with the
indicators computed in the ambient realization `E` (`subSph_fsInd`): the inclusion is a strict
monoidal fully faithful functor preserving the chosen duals and the pivotal structure.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

namespace SubSph

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {P : ι → Prop} [hP : Fact (R.IsSubring P)]

/-- Tensor powers in the subcategory lie over tensor powers in the ambient category. -/
def tpowIso (V : (E.Supp P).FullSubcategory) : ∀ n, (tpow V n).obj ≅ tpow V.obj n
  | 0 => Iso.refl _
  | n + 1 => whiskerLeftIso V.obj (tpowIso V n)

theorem piv_inv_hom (V : (E.Supp P).FullSubcategory) :
    (piv V).inv.hom = (piv V.obj).inv := rfl

theorem fsRot_hom (V T : (E.Supp P).FullSubcategory) (f : 𝟙_ _ ⟶ V ⊗ T) :
    (fsRot V T f).hom = fsRot V.obj T.obj f.hom := by
  simp [fsRot, coev_hom, ev_hom, piv_inv_hom]

theorem tpowSuccIso_hom (V : (E.Supp P).FullSubcategory) (n : ℕ) :
    (tpowSuccIso V n).hom.hom ≫ V.obj ◁ (tpowIso V n).hom =
      (tpowIso V n).hom ▷ V.obj ≫ (tpowSuccIso V.obj n).hom := by
  induction n with
  | zero =>
    change ((λ_ V.obj).hom ≫ (ρ_ V.obj).inv) ≫ V.obj ◁ 𝟙 _ =
      𝟙 _ ▷ V.obj ≫ ((λ_ V.obj).hom ≫ (ρ_ V.obj).inv)
    simp
  | succ n ih =>
    change ((α_ V.obj (tpow V n).obj V.obj).hom ≫ V.obj ◁ (tpowSuccIso V n).hom.hom) ≫
        V.obj ◁ V.obj ◁ (tpowIso V n).hom =
      (V.obj ◁ (tpowIso V n).hom) ▷ V.obj ≫
        ((α_ V.obj (tpow V.obj n) V.obj).hom ≫ V.obj ◁ (tpowSuccIso V.obj n).hom)
    rw [Category.assoc, ← MonoidalCategory.whiskerLeft_comp, ih,
      MonoidalCategory.whiskerLeft_comp, ← Category.assoc, ← associator_naturality_middle,
      Category.assoc]

theorem fsEnd_hom (V : (E.Supp P).FullSubcategory) (n : ℕ) (f : 𝟙_ _ ⟶ tpow V (n + 1)) :
    (fsEnd V n f).hom ≫ (tpowIso V (n + 1)).hom =
      fsEnd V.obj n (f.hom ≫ (tpowIso V (n + 1)).hom) := by
  have e1 : (fsEnd V n f).hom = fsRot V.obj (tpow V n).obj f.hom ≫ (tpowSuccIso V n).hom.hom :=
    congrArg (· ≫ (tpowSuccIso V n).hom.hom) (fsRot_hom V (tpow V n) f)
  have e2 : (tpowIso V (n + 1)).hom = V.obj ◁ (tpowIso V n).hom := rfl
  rw [e1, e2]
  erw [Category.assoc, tpowSuccIso_hom]
  have := nsRot_whiskerLeft (V := V.obj) f.hom (tpowIso V n).hom
  change fsRot _ _ _ = fsRot _ _ _ ≫ _ at this
  refine (Category.assoc _ _ _).symm.trans ?_
  exact (congrArg (· ≫ (tpowSuccIso V.obj n).hom) this).symm

omit [Fintype ι] [DecidableEq ι] in
theorem trace_eq_of_intertwine {M N : Type*} [AddCommGroup M] [Module ℂ M] [AddCommGroup N]
    [Module ℂ N] (A : Module.End ℂ M) (B : Module.End ℂ N) (e : M ≃ₗ[ℂ] N)
    (h : ∀ x, e (A x) = B (e x)) : LinearMap.trace ℂ M A = LinearMap.trace ℂ N B := by
  have : e.conj A = B := by
    apply LinearMap.ext
    intro y
    obtain ⟨x, rfl⟩ := e.surjective y
    rw [LinearEquiv.conj_apply_apply, LinearEquiv.symm_apply_apply, h]
  rw [← this, LinearMap.trace_conj']

variable (E P) in
/-- **Indicators of a fusion subcategory** agree with the ambient indicators. -/
theorem subSph_fsInd [DecidablePred P] (j : ℕ) (i : {i // P i}) :
    (subSph E P).fsInd j i = E.fsInd j i.1 := by
  cases j with
  | zero => exact subSph_dimS i
  | succ j =>
    set V : (E.Supp P).FullSubcategory := E.toFusionRealization.subSimple P i
    let Φ : (𝟙_ (E.Supp P).FullSubcategory ⟶ tpow V (j + 1)) ≃ₗ[ℂ]
        (𝟙_ E.C ⟶ tpow (E.S i.1) (j + 1)) :=
      (E.toFusionRealization.suppHomLinearEquiv P _ _).trans
        (Linear.homCongr ℂ (Iso.refl (𝟙_ E.C)) (tpowIso V (j + 1)))
    have hΦ : ∀ f, Φ f = f.hom ≫ (tpowIso V (j + 1)).hom := fun f =>
      (congrArg (· ≫ (tpowIso V (j + 1)).hom) (Category.id_comp f.hom) : _)
    change LinearMap.trace ℂ _ ((subSph E P).fsEndLinear ((subSph E P).S i) j) =
      LinearMap.trace ℂ _ (E.fsEndLinear (E.S i.1) j)
    have hmain : ∀ f : 𝟙_ (E.Supp P).FullSubcategory ⟶ tpow V (j + 1),
        Φ (fsEnd V j f) = fsEnd (E.S i.1) j (Φ f) := by
      intro f
      rw [hΦ, hΦ, fsEnd_hom]
      rfl
    exact trace_eq_of_intertwine _ _ Φ hmain

end SubSph

end AutoTQFT
