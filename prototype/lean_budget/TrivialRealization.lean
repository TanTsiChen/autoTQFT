import MultiplicityBudget

/-!
The rank-one fusion ring is realized by finite-dimensional complex vector spaces.
Its unique simple object is the scalar field. The decomposition of an object uses
an equivalence with a finite coordinate space, then the product and biproduct
comparison isomorphisms for the fully faithful forgetful functor to `ModuleCat`.
Relabelling a fusion ring and its realization along a finite-type equivalence
also preserves categorifiability.
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

/-- The fusion ring with one basis element and structure constant one. -/
def trivialRing : FusionRingData Unit where
  N _ _ _ := 1
  unit := ()
  dual := id
  unit_left := by intros; simp
  unit_right := by intros; simp
  dual_unit := rfl
  dual_dual := by intros; rfl
  pairing := by intros; simp
  assoc := by intros; rfl
  frob_left := by intros; rfl
  frob_right := by intros; rfl

noncomputable section

local instance : HasFiniteBiproducts (FGModuleCat.{0} ℂ) :=
  Abelian.hasFiniteBiproducts

local instance : RigidCategory (FGModuleCat.{0} ℂ) :=
  BraidedCategory.rigidCategoryOfRightRigidCategory

local instance : Simple (FGModuleCat.of ℂ ℂ) := by
  let F := forget₂ (FGModuleCat ℂ) (ModuleCat ℂ)
  have : Simple (F.obj (FGModuleCat.of ℂ ℂ)) :=
    simple_of_finrank_eq_one (k := ℂ) (by exact Module.finrank_self ℂ)
  exact F.simple_of_simple_obj _

/-- Coordinate spaces give the required decomposition, including the zero object. -/
private theorem trivial_decomp (X : FGModuleCat.{0} ℂ) :
    ∃ m : Unit → ℕ,
      Nonempty (X ≅ ⨁ fun _p : (Σ i, Fin (m i)) => FGModuleCat.of ℂ ℂ) := by
  let n := Module.finrank ℂ X
  let J := Σ _ : Unit, Fin n
  let F := forget₂ (FGModuleCat ℂ) (ModuleCat ℂ)
  let s : J → FGModuleCat ℂ := fun _ => FGModuleCat.of ℂ ℂ
  let e : X ≃ₗ[ℂ] (J → ℂ) := LinearEquiv.ofFinrankEq _ _ (by
    simp [J, n])
  refine ⟨fun _ => n, ⟨?_⟩⟩
  exact F.preimageIso (e.toModuleIso ≪≫
    (ModuleCat.piIsoPi (F.obj ∘ s)).symm ≪≫
    (biproduct.isoProduct (F.obj ∘ s)).symm ≪≫
    (F.mapBiproduct s).symm)

/-- Finite-dimensional complex vector spaces realize the rank-one fusion ring. -/
def trivialRealization : FusionRealization trivialRing where
  C := FGModuleCat.{0} ℂ
  cat := inferInstance
  abelian := inferInstance
  biproducts := inferInstance
  linear := inferInstance
  monoidal := inferInstance
  monoidalPreadditive := inferInstance
  monoidalLinear := inferInstance
  rigid := inferInstance
  finiteDimensional := fun _ _ => inferInstance
  S _ := FGModuleCat.of ℂ ℂ
  simple _ := inferInstance
  separates _ _ _ := Subsingleton.elim _ _
  decomp := trivial_decomp
  unit_iso := ⟨Iso.refl _⟩
  dual_iso _ := ⟨(LinearMap.ringLmapEquivSelf ℂ ℂ ℂ).symm.toFGModuleCatIso⟩
  mult _ _ _ := by
    have : Simple (FGModuleCat.of ℂ ℂ ⊗ FGModuleCat.of ℂ ℂ) :=
      Simple.of_iso (λ_ (FGModuleCat.of ℂ ℂ))
    exact ((finrank_hom_simple_simple_eq_one_iff ℂ _ _).2
      ⟨(λ_ (FGModuleCat.of ℂ ℂ)).symm⟩).symm

/-- In particular, the categorical witness structure has a concrete inhabitant. -/
theorem trivialRing_categorifiable : Categorifiable trivialRing :=
  ⟨trivialRealization⟩

end

/-- Relabel the basis of a fusion ring along an equivalence. -/
def FusionRingData.reindex {ι ι' : Type*} [Fintype ι] [DecidableEq ι]
    [Fintype ι'] [DecidableEq ι'] (e : ι ≃ ι') (R : FusionRingData ι) :
    FusionRingData ι' where
  N a b c := R.N (e.symm a) (e.symm b) (e.symm c)
  unit := e R.unit
  dual a := e (R.dual (e.symm a))
  unit_left a b := by simpa using R.unit_left (e.symm a) (e.symm b)
  unit_right a b := by simpa using R.unit_right (e.symm a) (e.symm b)
  dual_unit := by simp [R.dual_unit]
  dual_dual a := by simp [R.dual_dual]
  pairing a b := by
    simpa only [Equiv.symm_apply_apply, Equiv.symm_apply_eq] using
      R.pairing (e.symm a) (e.symm b)
  assoc a b c d := by
    calc
      _ = ∑ t, R.N (e.symm a) (e.symm b) t * R.N t (e.symm c) (e.symm d) :=
        e.symm.sum_comp _
      _ = ∑ t, R.N (e.symm b) (e.symm c) t * R.N (e.symm a) t (e.symm d) :=
        R.assoc _ _ _ _
      _ = _ := (e.symm.sum_comp _).symm
  frob_left a b c := by simpa using R.frob_left (e.symm a) (e.symm b) (e.symm c)
  frob_right a b c := by simpa using R.frob_right (e.symm a) (e.symm b) (e.symm c)

/-- Relabel the simple objects while keeping the underlying category. -/
noncomputable def FusionRealization.reindex {ι ι' : Type} [Fintype ι] [DecidableEq ι]
    [Fintype ι'] [DecidableEq ι'] {R : FusionRingData ι}
    (e : ι ≃ ι') (E : FusionRealization R) : FusionRealization (R.reindex e) where
  C := E.C
  cat := E.cat
  abelian := E.abelian
  biproducts := E.biproducts
  linear := E.linear
  monoidal := E.monoidal
  monoidalPreadditive := E.monoidalPreadditive
  monoidalLinear := E.monoidalLinear
  rigid := E.rigid
  finiteDimensional := E.finiteDimensional
  S i := E.S (e.symm i)
  simple i := E.simple (e.symm i)
  separates i j h := e.symm.injective (E.separates (e.symm i) (e.symm j) h)
  decomp X := by
    obtain ⟨m, ⟨h⟩⟩ := E.decomp X
    refine ⟨fun i => m (e.symm i), ⟨h ≪≫ ?_⟩⟩
    exact (biproduct.whiskerEquiv
      (Equiv.sigmaCongrLeft (β := fun i => Fin (m i)) e.symm)
      (fun _ => Iso.refl _)).symm
  unit_iso := by
    simpa only [FusionRingData.reindex, Equiv.symm_apply_apply] using E.unit_iso
  dual_iso i := by
    simpa only [FusionRingData.reindex, Equiv.symm_apply_apply] using E.dual_iso (e.symm i)
  mult i j k := E.mult (e.symm i) (e.symm j) (e.symm k)

/-- Categorifiability is invariant under a relabelling of the fusion-ring basis. -/
theorem Categorifiable.reindex {ι ι' : Type} [Fintype ι] [DecidableEq ι]
    [Fintype ι'] [DecidableEq ι'] {R : FusionRingData ι} (e : ι ≃ ι') :
    Categorifiable R → Categorifiable (R.reindex e) := by
  rintro ⟨E⟩
  exact ⟨E.reindex e⟩

end AutoTQFT

#print axioms AutoTQFT.Categorifiable.reindex
#print axioms AutoTQFT.trivialRing_categorifiable
