import DimNeZero
import FusionSubring

/-!
Support of objects in a fusion realization is detected by vanishing Hom spaces
from excluded labelled simples. It is equivalent to vanishing multiplicities
in any simple decomposition, and also to Hom vanishing in the opposite direction.

The supported full subcategory is abelian, has finite biproducts, and inherits
the ambient complex-linear structure. A fusion subring makes it monoidal and
closed under both duals; exact pairings lift through the fully faithful inclusion.
Reindexing simple decompositions constructs `FusionRealization.sub`, and hence
`Categorifiable.sub`. No braiding or pivotal structure is needed.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory ZeroObject

attribute [local instance 2000] RightRigidCategory.rightDual
attribute [local instance 2000] LeftRigidCategory.leftDual

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : FusionRealization R) (P : ι → Prop)

/-- An object is supported on `P` if no excluded labelled simple maps into it. -/
def Supp : ObjectProperty E.C :=
  fun X => ∀ k, ¬ P k → Module.finrank ℂ (E.S k ⟶ X) = 0

/-- In any decomposition, support is exactly vanishing of excluded multiplicities. -/
theorem supp_iff_decomp (X : E.C) (m : ι → ℕ)
    (e : X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) :
    E.Supp P X ↔ ∀ k, ¬ P k → m k = 0 := by
  simp only [Supp, E.multiplicity_eq_finrank X m e]

/-- Equivalently, one decomposition has all its multiplicities supported on `P`. -/
theorem supp_iff_exists_decomp (X : E.C) :
    E.Supp P X ↔ ∃ m : ι → ℕ,
      Nonempty (X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) ∧
      ∀ k, ¬ P k → m k = 0 := by
  constructor
  · intro hX
    obtain ⟨m, ⟨e⟩⟩ := E.decomp X
    exact ⟨m, ⟨e⟩, (E.supp_iff_decomp P X m e).1 hX⟩
  · rintro ⟨m, ⟨e⟩, hm⟩
    exact (E.supp_iff_decomp P X m e).2 hm

/-- Support can equally be detected by maps to excluded labelled simples. -/
theorem supp_iff_hom_out (X : E.C) :
    E.Supp P X ↔ ∀ k, ¬ P k → Module.finrank ℂ (X ⟶ E.S k) = 0 := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  simp only [E.supp_iff_decomp P X m e, E.finrank_hom_eq_multiplicity X m e]

/-- Every labelled simple with index in `P` is supported. -/
theorem supp_S {i : ι} (hi : P i) : E.Supp P (E.S i) := by
  intro k hk
  simp [E.finrank_hom, show k ≠ i from fun h => hk (h ▸ hi)]

/-- The zero object is supported on any predicate. -/
theorem supp_zero : E.Supp P 0 := by
  intro k _
  exact Module.finrank_zero_of_subsingleton

/-- Support is invariant under isomorphisms. -/
theorem supp_of_iso {X Y : E.C} (e : X ≅ Y) (hX : E.Supp P X) : E.Supp P Y := by
  intro k hk
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S k)) e).finrank_eq]
  exact hX k hk

instance suppContainsZero : (E.Supp P).ContainsZero where
  exists_zero := ⟨0, isZero_zero E.C, E.supp_zero P⟩

instance suppClosedUnderIsomorphisms : (E.Supp P).IsClosedUnderIsomorphisms where
  of_iso e := E.supp_of_iso P e

/-- A subobject cannot acquire an excluded simple summand. -/
theorem supp_of_mono {X Y : E.C} (f : X ⟶ Y) [Mono f]
    (hY : E.Supp P Y) : E.Supp P X := by
  intro k hk
  apply Nat.eq_zero_of_le_zero
  calc
    Module.finrank ℂ (E.S k ⟶ X) ≤ Module.finrank ℂ (E.S k ⟶ Y) :=
      LinearMap.finrank_le_finrank_of_injective
        (f := Linear.rightComp ℂ (E.S k) f) (fun _ _ h => (cancel_mono f).1 h)
    _ = 0 := hY k hk

/-- A quotient cannot acquire an excluded simple summand. -/
theorem supp_of_epi {X Y : E.C} (f : X ⟶ Y) [Epi f]
    (hX : E.Supp P X) : E.Supp P Y := by
  apply (E.supp_iff_hom_out P Y).2
  intro k hk
  apply Nat.eq_zero_of_le_zero
  calc
    Module.finrank ℂ (Y ⟶ E.S k) ≤ Module.finrank ℂ (X ⟶ E.S k) :=
      LinearMap.finrank_le_finrank_of_injective
        (f := Linear.leftComp ℂ (E.S k) f) (fun _ _ h => (cancel_epi f).1 h)
    _ = 0 := (E.supp_iff_hom_out P X).1 hX k hk

instance suppClosedUnderSubobjects : (E.Supp P).IsClosedUnderSubobjects where
  prop_of_mono f _ hY := E.supp_of_mono P f hY

instance suppClosedUnderQuotients : (E.Supp P).IsClosedUnderQuotients where
  prop_of_epi f _ hX := E.supp_of_epi P f hX

instance suppClosedUnderKernels : (E.Supp P).IsClosedUnderKernels := inferInstance

instance suppClosedUnderCokernels : (E.Supp P).IsClosedUnderCokernels := inferInstance

/-- Support is preserved by any limit that exists in the ambient category. -/
theorem supp_of_isLimit {J : Type*} [Category* J] {F : J ⥤ E.C}
    {c : Cone F} (hc : IsLimit c) (hF : ∀ j, E.Supp P (F.obj j)) : E.Supp P c.pt := by
  intro k hk
  let : ∀ j, Subsingleton (E.S k ⟶ F.obj j) := fun j =>
    (Module.finrank_eq_zero_iff_of_free ℂ _).1 (hF j k hk)
  let : Subsingleton (E.S k ⟶ c.pt) := ⟨fun f g =>
    hc.hom_ext (fun j => Subsingleton.elim _ _)⟩
  exact Module.finrank_zero_of_subsingleton

instance suppClosedUnderFiniteProducts : (E.Supp P).IsClosedUnderFiniteProducts where
  isClosedUnderLimitsOfShape _ _ := ⟨by
    rintro X ⟨p⟩
    exact E.supp_of_isLimit P p.isLimit p.prop_diag_obj⟩

/-- The full subcategory on supported objects is abelian. -/
instance suppAbelian : Abelian (E.Supp P).FullSubcategory := inferInstance

instance suppFiniteBiproducts : HasFiniteBiproducts (E.Supp P).FullSubcategory :=
  Abelian.hasFiniteBiproducts

/-- A finite biproduct of supported objects is supported. -/
theorem supp_biproduct {J : Type} [Fintype J] (f : J → E.C)
    (hf : ∀ j, E.Supp P (f j)) : E.Supp P (⨁ f) := by
  intro k hk
  rw [(homBiproductLinearEquiv (E.S k) f).finrank_eq, Module.finrank_pi_fintype]
  exact Finset.sum_eq_zero (fun j _ => hf j k hk)

/-- Every actually occurring summand of a supported object has its label in `P`. -/
theorem supp_label_of_decomp {X : E.C} (hX : E.Supp P X) (m : ι → ℕ)
    (e : X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) (p : Σ i, Fin (m i)) : P p.1 := by
  by_contra hp
  have hm := (E.supp_iff_decomp P X m e).1 hX p.1 hp
  exact Nat.not_lt_zero p.2.val (hm ▸ p.2.isLt)

/-- The tensor unit belongs to the support of a fusion subring. -/
theorem supp_unit (h : R.IsSubring P) : E.Supp P (𝟙_ E.C) := by
  obtain ⟨u⟩ := E.unit_iso
  exact E.supp_of_iso P u (E.supp_S P h.unit_mem)

/-- Fusion closure excludes every forbidden simple from a tensor of allowed simples. -/
theorem supp_tensor_simple (h : R.IsSubring P) {i j : ι} (hi : P i) (hj : P j) :
    E.Supp P (E.S i ⊗ E.S j) := by
  intro k hk
  rw [← E.mult]
  exact h.N_eq_zero_of_not_mem hi hj hk

/-- Support on a fusion subring is closed under tensor products. -/
theorem supp_tensor (h : R.IsSubring P) {X Y : E.C}
    (hX : E.Supp P X) (hY : E.Supp P Y) : E.Supp P (X ⊗ Y) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  obtain ⟨n, ⟨f⟩⟩ := E.decomp Y
  apply E.supp_of_iso P ((e ⊗ᵢ f) ≪≫ rightDistributor _ _).symm
  apply E.supp_biproduct P
  intro p
  apply E.supp_of_iso P (leftDistributor _ _).symm
  apply E.supp_biproduct P
  intro q
  exact E.supp_tensor_simple P h
    (E.supp_label_of_decomp P hX m e p) (E.supp_label_of_decomp P hY n f q)

/-- The support property defines a full monoidal subcategory. -/
theorem suppIsMonoidal (h : R.IsSubring P) : (E.Supp P).IsMonoidal where
  prop_unit := E.supp_unit P h
  prop_tensor _ _ hX hY := E.supp_tensor P h hX hY

/-- Hom spaces to and from a labelled simple have the same dimension. -/
theorem finrank_hom_out_eq_in (X : E.C) (k : ι) :
    Module.finrank ℂ (X ⟶ E.S k) = Module.finrank ℂ (E.S k ⟶ X) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  rw [E.finrank_hom_eq_multiplicity X m e, E.multiplicity_eq_finrank X m e]

/-- The pairing coefficient also counts maps from a tensor of simples to the unit. -/
theorem finrank_tensor_hom_unit (i j : ι) :
    Module.finrank ℂ (E.S i ⊗ E.S j ⟶ 𝟙_ E.C) = R.N i j R.unit := by
  obtain ⟨u⟩ := E.unit_iso
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S i ⊗ E.S j)) u).finrank_eq,
    E.finrank_hom_out_eq_in, ← E.mult]

/-- An excluded simple tensored on the left of a supported object has no unit summand. -/
theorem finrank_simple_tensor_hom_unit_eq_zero (h : R.IsSubring P)
    {X : E.C} (hX : E.Supp P X) {k : ι} (hk : ¬ P k) :
    Module.finrank ℂ (E.S k ⊗ X ⟶ 𝟙_ E.C) = 0 := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  rw [(Linear.homCongr ℂ ((Iso.refl (E.S k) ⊗ᵢ e) ≪≫ leftDistributor _ _)
      (Iso.refl (𝟙_ E.C))).finrank_eq,
    (biproductHomLinearEquiv _ (𝟙_ E.C)).finrank_eq, Module.finrank_pi_fintype]
  apply Finset.sum_eq_zero
  intro p _
  rw [E.finrank_tensor_hom_unit, R.pairing]
  have hp : p.1 ≠ R.dual k := by
    intro heq
    have hp := h.dual_mem p.1 (E.supp_label_of_decomp P hX m e p)
    exact hk (by simpa only [heq, R.dual_dual] using hp)
  simp [hp]

/-- An excluded simple tensored on the right of a supported object has no unit summand. -/
theorem finrank_tensor_simple_hom_unit_eq_zero (h : R.IsSubring P)
    {X : E.C} (hX : E.Supp P X) {k : ι} (hk : ¬ P k) :
    Module.finrank ℂ (X ⊗ E.S k ⟶ 𝟙_ E.C) = 0 := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  rw [(Linear.homCongr ℂ ((e ⊗ᵢ Iso.refl (E.S k)) ≪≫ rightDistributor _ _)
      (Iso.refl (𝟙_ E.C))).finrank_eq,
    (biproductHomLinearEquiv _ (𝟙_ E.C)).finrank_eq, Module.finrank_pi_fintype]
  apply Finset.sum_eq_zero
  intro p _
  rw [E.finrank_tensor_hom_unit, R.pairing]
  have hp : k ≠ R.dual p.1 := by
    intro heq
    exact hk (heq ▸ h.dual_mem p.1 (E.supp_label_of_decomp P hX m e p))
  simp [hp]

/-- Right duals of supported objects are supported. -/
theorem supp_rightDual (h : R.IsSubring P) {X : E.C} (hX : E.Supp P X) :
    E.Supp P Xᘁ := by
  intro k hk
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S k)) (λ_ Xᘁ)).finrank_eq]
  let : Subsingleton (E.S k ⊗ X ⟶ 𝟙_ E.C) :=
    (Module.finrank_eq_zero_iff_of_free ℂ _).1
      (E.finrank_simple_tensor_hom_unit_eq_zero P h hX hk)
  let : Subsingleton (E.S k ⟶ 𝟙_ E.C ⊗ Xᘁ) :=
    (tensorRightHomEquiv (E.S k) X Xᘁ (𝟙_ E.C)).symm.subsingleton
  exact Module.finrank_zero_of_subsingleton

/-- Left duals of supported objects are supported, without a braiding or pivotal structure. -/
theorem supp_leftDual (h : R.IsSubring P) {X : E.C} (hX : E.Supp P X) :
    E.Supp P (ᘁX) := by
  intro k hk
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S k)) (ρ_ (ᘁX))).finrank_eq]
  let : Subsingleton (X ⊗ E.S k ⟶ 𝟙_ E.C) :=
    (Module.finrank_eq_zero_iff_of_free ℂ _).1
      (E.finrank_tensor_simple_hom_unit_eq_zero P h hX hk)
  let : Subsingleton (E.S k ⟶ (ᘁX) ⊗ 𝟙_ E.C) :=
    (tensorLeftHomEquiv (E.S k) (ᘁX) X (𝟙_ E.C)).symm.subsingleton
  exact Module.finrank_zero_of_subsingleton

/-- Lift both ambient duals and their exact pairings through the fully faithful inclusion. -/
@[instance_reducible]
def suppRigidCategory (h : R.IsSubring P) [(E.Supp P).IsMonoidal] :
    RigidCategory (E.Supp P).FullSubcategory where
  rightDual X := by
    let Y : (E.Supp P).FullSubcategory := ⟨X.objᘁ, E.supp_rightDual P h X.property⟩
    letI : ExactPairing ((E.Supp P).ι.obj X) ((E.Supp P).ι.obj Y) := by
      change ExactPairing X.obj X.objᘁ
      infer_instance
    exact { rightDual := Y, exact := ExactPairing.ofFullyFaithful (E.Supp P).ι X Y }
  leftDual X := by
    let Y : (E.Supp P).FullSubcategory := ⟨ᘁX.obj, E.supp_leftDual P h X.property⟩
    letI : ExactPairing ((E.Supp P).ι.obj Y) ((E.Supp P).ι.obj X) := by
      change ExactPairing (ᘁX.obj) X.obj
      infer_instance
    exact { leftDual := Y, exact := ExactPairing.ofFullyFaithful (E.Supp P).ι Y X }

/-- The inclusion identifies supported Hom spaces linearly with their ambient Hom spaces. -/
def suppHomLinearEquiv (X Y : (E.Supp P).FullSubcategory) :
    (X ⟶ Y) ≃ₗ[ℂ] (X.obj ⟶ Y.obj) :=
  InducedCategory.homLinearEquiv

instance suppFiniteDimensional (X Y : (E.Supp P).FullSubcategory) :
    FiniteDimensional ℂ (X ⟶ Y) :=
  FiniteDimensional.of_injective (E.suppHomLinearEquiv P X Y).toLinearMap
    (E.suppHomLinearEquiv P X Y).injective

/-- The simple object labelled by an element of the subring. -/
def subSimple (i : {i // P i}) : (E.Supp P).FullSubcategory :=
  ⟨E.S i.1, E.supp_S P i.2⟩

instance subSimple_simple (i : {i // P i}) : Simple (E.subSimple P i) := by
  let : (E.Supp P).ι.PreservesMonomorphisms :=
    (E.Supp P).preservesMonomorphisms_ι_of_isNormalEpiCategory
  have : Simple ((E.Supp P).ι.obj (E.subSimple P i)) := E.simple i.1
  exact (E.Supp P).ι.simple_of_simple_obj (E.subSimple P i)

/-- Distinct subring labels still give nonisomorphic simple objects. -/
theorem subSimple_separates (i j : {i // P i})
    (hij : Nonempty (E.subSimple P i ≅ E.subSimple P j)) : i = j := by
  obtain ⟨e⟩ := hij
  exact Subtype.ext (E.separates i.1 j.1 ⟨(E.Supp P).ι.mapIso e⟩)

/-- Delete the empty excluded fibers and lift the ambient decomposition into the subcategory. -/
theorem sub_decomp [DecidablePred P] (X : (E.Supp P).FullSubcategory) :
    ∃ m : {i // P i} → ℕ,
      Nonempty (X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.subSimple P p.1) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X.obj
  let q : (Σ i, Fin (m i)) ≃ (Σ i : {i // P i}, Fin (m i.1)) :=
    { toFun p := ⟨⟨p.1, E.supp_label_of_decomp P X.property m e p⟩, p.2⟩
      invFun p := ⟨p.1.1, p.2⟩
      left_inv _ := rfl
      right_inv _ := rfl }
  let s : (Σ i : {i // P i}, Fin (m i.1)) → (E.Supp P).FullSubcategory :=
    fun p => E.subSimple P p.1
  refine ⟨fun i => m i.1, ⟨(E.Supp P).ι.preimageIso ?_⟩⟩
  exact e ≪≫ biproduct.whiskerEquiv
    (f := fun p : (Σ i, Fin (m i)) => E.S p.1)
    (g := (E.Supp P).ι.obj ∘ s) q (fun _ => Iso.refl _) ≪≫
    ((E.Supp P).ι.mapBiproduct s).symm

variable {P}

/-- Restrict a fusion realization to the full subcategory supported on a fusion subring. -/
def sub [DecidablePred P] (h : R.IsSubring P) : FusionRealization (R.sub h) := by
  letI := E.suppIsMonoidal P h
  letI := E.suppRigidCategory P h
  exact
    { C := (E.Supp P).FullSubcategory
      cat := inferInstance
      abelian := inferInstance
      biproducts := inferInstance
      linear := inferInstance
      monoidal := inferInstance
      monoidalPreadditive := inferInstance
      monoidalLinear := inferInstance
      rigid := inferInstance
      finiteDimensional := fun _ _ => inferInstance
      S := E.subSimple P
      simple := fun _ => inferInstance
      separates := E.subSimple_separates P
      decomp := E.sub_decomp P
      unit_iso := by
        obtain ⟨u⟩ := E.unit_iso
        exact ⟨(E.Supp P).isoMk u⟩
      dual_iso i := by
        obtain ⟨d⟩ := E.dual_iso i.1
        exact ⟨(E.Supp P).isoMk d⟩
      mult i j k := by
        rw [(E.suppHomLinearEquiv P (E.subSimple P k)
          (E.subSimple P i ⊗ E.subSimple P j)).finrank_eq]
        exact E.mult i.1 j.1 k.1 }

end FusionRealization

/-- Categorifiability is closed under fusion subrings. -/
theorem Categorifiable.sub {ι : Type} [Fintype ι] [DecidableEq ι]
    {R : FusionRingData ι} {P : ι → Prop} [DecidablePred P] (h : R.IsSubring P) :
    Categorifiable R → Categorifiable (R.sub h) := by
  rintro ⟨E⟩
  exact ⟨E.sub h⟩

end AutoTQFT

#print axioms AutoTQFT.FusionRealization.Supp
#print axioms AutoTQFT.FusionRealization.supp_iff_decomp
#print axioms AutoTQFT.FusionRealization.supp_iff_exists_decomp
#print axioms AutoTQFT.FusionRealization.supp_iff_hom_out
#print axioms AutoTQFT.FusionRealization.supp_S
#print axioms AutoTQFT.FusionRealization.supp_zero
#print axioms AutoTQFT.FusionRealization.supp_of_iso
#print axioms AutoTQFT.FusionRealization.suppContainsZero
#print axioms AutoTQFT.FusionRealization.suppClosedUnderIsomorphisms
#print axioms AutoTQFT.FusionRealization.supp_of_mono
#print axioms AutoTQFT.FusionRealization.supp_of_epi
#print axioms AutoTQFT.FusionRealization.suppClosedUnderSubobjects
#print axioms AutoTQFT.FusionRealization.suppClosedUnderQuotients
#print axioms AutoTQFT.FusionRealization.suppClosedUnderKernels
#print axioms AutoTQFT.FusionRealization.suppClosedUnderCokernels
#print axioms AutoTQFT.FusionRealization.supp_of_isLimit
#print axioms AutoTQFT.FusionRealization.suppClosedUnderFiniteProducts
#print axioms AutoTQFT.FusionRealization.suppAbelian
#print axioms AutoTQFT.FusionRealization.suppFiniteBiproducts
#print axioms AutoTQFT.FusionRealization.supp_biproduct
#print axioms AutoTQFT.FusionRealization.supp_label_of_decomp
#print axioms AutoTQFT.FusionRealization.supp_unit
#print axioms AutoTQFT.FusionRealization.supp_tensor_simple
#print axioms AutoTQFT.FusionRealization.supp_tensor
#print axioms AutoTQFT.FusionRealization.suppIsMonoidal
#print axioms AutoTQFT.FusionRealization.finrank_hom_out_eq_in
#print axioms AutoTQFT.FusionRealization.finrank_tensor_hom_unit
#print axioms AutoTQFT.FusionRealization.finrank_simple_tensor_hom_unit_eq_zero
#print axioms AutoTQFT.FusionRealization.finrank_tensor_simple_hom_unit_eq_zero
#print axioms AutoTQFT.FusionRealization.supp_rightDual
#print axioms AutoTQFT.FusionRealization.supp_leftDual
#print axioms AutoTQFT.FusionRealization.suppRigidCategory
#print axioms AutoTQFT.FusionRealization.suppHomLinearEquiv
#print axioms AutoTQFT.FusionRealization.suppFiniteDimensional
#print axioms AutoTQFT.FusionRealization.subSimple
#print axioms AutoTQFT.FusionRealization.subSimple_simple
#print axioms AutoTQFT.FusionRealization.subSimple_separates
#print axioms AutoTQFT.FusionRealization.sub_decomp
#print axioms AutoTQFT.FusionRealization.sub
#print axioms AutoTQFT.Categorifiable.sub
