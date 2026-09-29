import MultiplicityBudget
import Pivotal

/-!
A spherical fusion realization has a complex dimension character. Unit
endomorphisms are identified with complex scalars by their unique expression
as a scalar multiple of the identity. Finite biproduct dimensions add, and
Schur's lemma recovers decomposition multiplicities from Hom dimensions.
Compatibility of the pivotal isomorphisms with evaluation also gives invariance
under right duals, hence the labelled dimension character respects ring duality.

The local right-dual instance priority agrees with `Pivotal.lean`.
-/

noncomputable section

universe w v u

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

attribute [local instance 2000] RightRigidCategory.rightDual

/-- A fusion realization equipped with a spherical pivotal structure. -/
structure SphericalRealization {ι : Type} [Fintype ι] [DecidableEq ι]
    (R : FusionRingData ι) extends FusionRealization R where
  [spherical : SphericalStructure C]

attribute [instance] SphericalRealization.spherical

/-- Existence of a spherical realization of the fusion ring. -/
def SphericalCategorifiable {ι : Type} [Fintype ι] [DecidableEq ι]
    (R : FusionRingData ι) : Prop := Nonempty (SphericalRealization R)

/-- Forgetting the spherical structure gives a fusion realization. -/
theorem SphericalCategorifiable.categorifiable {ι : Type} [Fintype ι] [DecidableEq ι]
    {R : FusionRingData ι} (h : SphericalCategorifiable R) : Categorifiable R :=
  h.elim fun E => ⟨E.toFusionRealization⟩

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : FusionRealization R)

/-- The tensor unit is simple, since it is isomorphic to the labelled unit. -/
instance simple_unit : Simple (𝟙_ E.C) := by
  obtain ⟨e⟩ := E.unit_iso
  exact Simple.of_iso e.symm

/-- The endomorphism space of the unit is one-dimensional over `ℂ`. -/
theorem finrank_end_unit : Module.finrank ℂ (𝟙_ E.C ⟶ 𝟙_ E.C) = 1 :=
  finrank_endomorphism_simple_eq_one ℂ _

/-- The unique scalar expressing a unit endomorphism as a multiple of the identity. -/
def sc (s : 𝟙_ E.C ⟶ 𝟙_ E.C) : ℂ :=
  Classical.choose (endomorphism_simple_eq_smul_id ℂ s)

/-- Reconstruct a unit endomorphism from its scalar. -/
theorem smul_sc (s : 𝟙_ E.C ⟶ 𝟙_ E.C) : E.sc s • 𝟙 (𝟙_ E.C) = s :=
  Classical.choose_spec (endomorphism_simple_eq_smul_id ℂ s)

/-- The defining scalar is unique. -/
theorem sc_eq_iff (s : 𝟙_ E.C ⟶ 𝟙_ E.C) (z : ℂ) :
    E.sc s = z ↔ s = z • 𝟙 (𝟙_ E.C) := by
  constructor
  · intro h
    rw [← E.smul_sc s, h]
  · intro h
    apply smul_left_injective ℂ (id_nonzero (𝟙_ E.C))
    exact (E.smul_sc s).trans h

/-- The identity endomorphism has scalar one. -/
@[simp] theorem sc_id : E.sc (𝟙 (𝟙_ E.C)) = 1 :=
  (E.sc_eq_iff _ _).2 (by simp)

/-- Scalar extraction is additive. -/
@[simp] theorem sc_add (s t : 𝟙_ E.C ⟶ 𝟙_ E.C) :
    E.sc (s + t) = E.sc s + E.sc t := by
  apply (E.sc_eq_iff _ _).2
  rw [add_smul, E.smul_sc, E.smul_sc]

/-- Scalar extraction is complex-linear. -/
@[simp] theorem sc_smul (z : ℂ) (s : 𝟙_ E.C ⟶ 𝟙_ E.C) :
    E.sc (z • s) = z * E.sc s := by
  apply (E.sc_eq_iff _ _).2
  rw [mul_smul, E.smul_sc]

/-- Composition of unit endomorphisms corresponds to scalar multiplication. -/
@[simp] theorem sc_comp (s t : 𝟙_ E.C ⟶ 𝟙_ E.C) :
    E.sc (s ≫ t) = E.sc s * E.sc t := by
  apply (E.sc_eq_iff _ _).2
  calc
    s ≫ t = (E.sc s • 𝟙 (𝟙_ E.C)) ≫ (E.sc t • 𝟙 (𝟙_ E.C)) := by
      rw [E.smul_sc, E.smul_sc]
    _ = (E.sc s * E.sc t) • 𝟙 (𝟙_ E.C) := by simp [← mul_smul, mul_comm]

/-- Scalar extraction sends zero to zero. -/
@[simp] theorem sc_zero : E.sc (0 : 𝟙_ E.C ⟶ 𝟙_ E.C) = 0 :=
  (E.sc_eq_iff _ _).2 (by simp)

/-- Scalar extraction loses no information. -/
theorem sc_injective : Function.Injective E.sc := by
  intro s t h
  rw [← E.smul_sc s, ← E.smul_sc t, h]

/-- The normalized linear equivalence between unit endomorphisms and scalars. -/
def scalarLinearEquiv : (𝟙_ E.C ⟶ 𝟙_ E.C) ≃ₗ[ℂ] ℂ where
  toFun := E.sc
  invFun z := z • 𝟙 (𝟙_ E.C)
  left_inv := E.smul_sc
  right_inv _z := (E.sc_eq_iff _ _).2 rfl
  map_add' := E.sc_add
  map_smul' := E.sc_smul

/-- Scalar extraction commutes with finite sums. -/
theorem sc_sum {J : Type*} (s : Finset J) (f : J → (𝟙_ E.C ⟶ 𝟙_ E.C)) :
    E.sc (∑ j ∈ s, f j) = ∑ j ∈ s, E.sc (f j) :=
  map_sum E.scalarLinearEquiv f s

end FusionRealization

section Biproducts

variable {C : Type u} [Category.{v} C] [Preadditive C]
    [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]
    [MonoidalPreadditive C]

/-- The right pivotal trace of zero is zero. -/
@[simp] theorem trR_zero (X : C) : trR (0 : X ⟶ X) = 0 := by
  simp [trR]

/-- Right pivotal trace commutes with finite sums. -/
theorem trR_sum {X : C} {J : Type*} (s : Finset J) (f : J → (X ⟶ X)) :
    trR (∑ j ∈ s, f j) = ∑ j ∈ s, trR (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih => rw [Finset.sum_insert ha, trR_add, ih, Finset.sum_insert ha]

/-- Right pivotal dimension is additive over finite biproducts. -/
theorem dimR_biproduct {J : Type w} [Fintype J] (f : J → C) [HasBiproduct f] :
    dimR (⨁ f) = ∑ j, dimR (f j) := by
  unfold dimR
  have htotal : ∑ j, biproduct.π f j ≫ biproduct.ι f j = 𝟙 (⨁ f) :=
    IsBilimit.total (biproduct.isBilimit f)
  rw [← htotal, trR_sum]
  apply Finset.sum_congr rfl
  intro j _
  rw [trR_comp, biproduct.ι_π_self]

end Biproducts

/-- Spherical dimension is additive over finite biproducts. -/
theorem dim_biproduct {C : Type u} [Category.{v} C] [Preadditive C]
    [MonoidalCategory C] [RigidCategory C] [SphericalStructure C]
    [MonoidalPreadditive C] {J : Type w} [Fintype J] (f : J → C) [HasBiproduct f] :
    dim (⨁ f) = ∑ j, dim (f j) :=
  dimR_biproduct f

section RightDualDimension

variable {C : Type u} [Category.{v} C] [MonoidalCategory C] [RigidCategory C]

/-- The right mate of coevaluation becomes evaluation under the canonical dual comparisons. -/
theorem rightMate_coevaluation (X : C) :
    (rightDualTensorIso X Xᘁ).inv ≫ (η_ X Xᘁ)ᘁ ≫ (rightDualUnitIso (C := C)).hom =
      ε_ Xᘁ (Xᘁ : C)ᘁ := by
  have hu : (rightDualUnitIso (C := C)).hom ▷ (𝟙_ C) ≫ (ρ_ (𝟙_ C)).hom =
      ε_ (𝟙_ C) (𝟙_ C)ᘁ :=
    rightDualIso_evaluation HasRightDual.exact exactPairingUnit
  have ht : (rightDualTensorIso X Xᘁ).hom ▷ (X ⊗ Xᘁ) ≫
      (𝟙 _ ⊗≫ (Xᘁ : C)ᘁ ◁ (ε_ X Xᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ) =
      ε_ (X ⊗ Xᘁ) (X ⊗ Xᘁ)ᘁ :=
    rightDualIso_evaluation HasRightDual.exact ExactPairing.tensor
  calc
    _ = (ρ_ ((Xᘁ : C)ᘁ ⊗ Xᘁ)).inv ≫
        ((rightDualTensorIso X Xᘁ).inv ≫ (η_ X Xᘁ)ᘁ) ▷ (𝟙_ C) ≫
        ε_ (𝟙_ C) (𝟙_ C)ᘁ := by
      rw [← hu]
      monoidal
    _ = (ρ_ ((Xᘁ : C)ᘁ ⊗ Xᘁ)).inv ≫ (rightDualTensorIso X Xᘁ).inv ▷ (𝟙_ C) ≫
        (X ⊗ Xᘁ)ᘁ ◁ η_ X Xᘁ ≫ ε_ (X ⊗ Xᘁ) (X ⊗ Xᘁ)ᘁ := by
      rw [comp_whiskerRight, Category.assoc, rightAdjointMate_comp_evaluation]
    _ = 𝟙 ((Xᘁ : C)ᘁ ⊗ Xᘁ) ⊗≫ (((Xᘁ : C)ᘁ : C) ⊗ Xᘁ) ◁ η_ X Xᘁ ⊗≫
        (Xᘁ : C)ᘁ ◁ (ε_ X Xᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
      rw [← whisker_exchange_assoc, ← ht]
      simp only [inv_hom_whiskerRight_assoc]
      monoidal
    _ = 𝟙 ((Xᘁ : C)ᘁ ⊗ Xᘁ) ⊗≫ (Xᘁ : C)ᘁ ◁
        (Xᘁ ◁ η_ X Xᘁ ⊗≫ ε_ X Xᘁ ▷ Xᘁ) ⊗≫ ε_ Xᘁ (Xᘁ : C)ᘁ := by
      monoidal
    _ = _ := by
      rw [ExactPairing.coevaluation_evaluation'']
      monoidal

/-- The right mate of evaluation becomes coevaluation under the canonical dual comparisons. -/
theorem rightMate_evaluation (X : C) :
    (ε_ X Xᘁ)ᘁ ≫ (rightDualTensorIso Xᘁ X).hom =
      (rightDualUnitIso (C := C)).hom ≫ η_ Xᘁ (Xᘁ : C)ᘁ := by
  have hu : η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁ (rightDualUnitIso (C := C)).hom =
      (ρ_ (𝟙_ C)).inv :=
    coevaluation_rightDualIso HasRightDual.exact exactPairingUnit
  have ht : η_ (Xᘁ ⊗ X) (Xᘁ ⊗ X)ᘁ ≫ (Xᘁ ⊗ X) ◁
      (rightDualTensorIso Xᘁ X).hom =
      η_ Xᘁ (Xᘁ : C)ᘁ ⊗≫ (Xᘁ ◁ η_ X Xᘁ) ▷ (Xᘁ : C)ᘁ ⊗≫ 𝟙 _ :=
    coevaluation_rightDualIso HasRightDual.exact ExactPairing.tensor
  have h : η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁
      ((ε_ X Xᘁ)ᘁ ≫ (rightDualTensorIso Xᘁ X).hom) =
      η_ (𝟙_ C) (𝟙_ C)ᘁ ≫ (𝟙_ C) ◁
        ((rightDualUnitIso (C := C)).hom ≫ η_ Xᘁ (Xᘁ : C)ᘁ) := by
    calc
      _ = η_ (Xᘁ ⊗ X) (Xᘁ ⊗ X)ᘁ ≫ ε_ X Xᘁ ▷ (Xᘁ ⊗ X)ᘁ ≫
          (𝟙_ C) ◁ (rightDualTensorIso Xᘁ X).hom := by
        rw [whiskerLeft_comp, coevaluation_comp_rightAdjointMate_assoc]
      _ = (η_ (Xᘁ ⊗ X) (Xᘁ ⊗ X)ᘁ ≫
          (Xᘁ ⊗ X) ◁ (rightDualTensorIso Xᘁ X).hom) ≫
          ε_ X Xᘁ ▷ (Xᘁ ⊗ (Xᘁ : C)ᘁ) := by
        rw [← whisker_exchange, Category.assoc]
      _ = (η_ Xᘁ (Xᘁ : C)ᘁ ⊗≫ (Xᘁ ◁ η_ X Xᘁ) ▷ (Xᘁ : C)ᘁ ⊗≫ 𝟙 _) ≫
          ε_ X Xᘁ ▷ (Xᘁ ⊗ (Xᘁ : C)ᘁ) := by rw [ht]
      _ = η_ Xᘁ (Xᘁ : C)ᘁ ⊗≫
          (Xᘁ ◁ η_ X Xᘁ ⊗≫ ε_ X Xᘁ ▷ Xᘁ) ▷ (Xᘁ : C)ᘁ ⊗≫
          𝟙 ((𝟙_ C) ⊗ (Xᘁ ⊗ (Xᘁ : C)ᘁ)) := by monoidal
      _ = (ρ_ (𝟙_ C)).inv ≫ (𝟙_ C) ◁ η_ Xᘁ (Xᘁ : C)ᘁ := by
        rw [ExactPairing.coevaluation_evaluation'']
        monoidal
      _ = _ := by rw [whiskerLeft_comp, ← Category.assoc, hu]
  apply (cancel_epi (ρ_ (𝟙_ C)ᘁ).hom).1
  simpa only [tensorLeftHomEquiv_symm_coevaluation_comp_whiskerLeft] using
    congrArg (tensorLeftHomEquiv (𝟙_ C) (𝟙_ C) (𝟙_ C)ᘁ
      (Xᘁ ⊗ (Xᘁ : C)ᘁ)).symm h

/-- The double-dual tensor and unit comparisons intertwine evaluation. -/
theorem doubleDual_evaluation (X : C) :
    (doubleDualTensorIso Xᘁ X).hom ≫ rightAdjointMate ((ε_ X Xᘁ)ᘁ) =
      ε_ (Xᘁ : C)ᘁ ((Xᘁ : C)ᘁ : C)ᘁ ≫ (doubleDualUnitIso (C := C)).hom := by
  have he := congrArg (fun f => rightAdjointMate f) (rightMate_evaluation X)
  simp only [comp_rightAdjointMate] at he
  have hc : (rightDualTensorIso Xᘁ (Xᘁ : C)ᘁ).inv ≫ (η_ Xᘁ (Xᘁ : C)ᘁ)ᘁ =
      ε_ (Xᘁ : C)ᘁ ((Xᘁ : C)ᘁ : C)ᘁ ≫ (rightDualUnitIso (C := C)).inv := by
    apply (cancel_mono (rightDualUnitIso (C := C)).hom).1
    simpa only [Category.assoc, Iso.inv_hom_id, Category.comp_id] using
      rightMate_coevaluation (Xᘁ)
  simp only [doubleDualTensorIso, doubleDualUnitIso, Iso.trans_hom, Iso.symm_hom,
    rightMateIso, Category.assoc]
  rw [he, ← Category.assoc, hc, Category.assoc]

open PivotalStructure

/-- The pivotal isomorphisms preserve evaluation. -/
theorem pivotal_evaluation [PivotalStructure C] (X : C) :
    ((piv Xᘁ).hom ⊗ₘ (piv X).hom) ≫ ε_ (Xᘁ : C)ᘁ ((Xᘁ : C)ᘁ : C)ᘁ =
      ε_ X Xᘁ := by
  apply (cancel_mono (doubleDualUnitIso (C := C)).hom).1
  have h := PivotalStructure.naturality (ε_ X Xᘁ)
  rw [PivotalStructure.tensor, PivotalStructure.unit, Category.assoc,
    doubleDual_evaluation] at h
  simpa only [Category.assoc] using h.symm

/-- The pivotal isomorphism on a right dual is the mate of the inverse pivotal isomorphism. -/
theorem pivotal_rightDual [PivotalStructure C] (X : C) :
    (piv Xᘁ).hom = ((piv X).inv)ᘁ := by
  apply (cancel_mono (λ_ (((Xᘁ : C)ᘁ : C)ᘁ)).inv).1
  have h : (piv Xᘁ).hom ▷ (Xᘁ : C)ᘁ ≫ ε_ (Xᘁ : C)ᘁ ((Xᘁ : C)ᘁ : C)ᘁ =
      ((piv X).inv)ᘁ ▷ (Xᘁ : C)ᘁ ≫ ε_ (Xᘁ : C)ᘁ ((Xᘁ : C)ᘁ : C)ᘁ := by
    rw [rightAdjointMate_comp_evaluation]
    calc
      _ = Xᘁ ◁ (piv X).inv ≫
          (((piv Xᘁ).hom ⊗ₘ (piv X).hom) ≫
            ε_ (Xᘁ : C)ᘁ ((Xᘁ : C)ᘁ : C)ᘁ) := by
        simp [tensorHom_def', ← whiskerLeft_comp_assoc]
      _ = _ := by rw [pivotal_evaluation]
  simpa only [tensorRightHomEquiv_whiskerRight_comp_evaluation] using
    congrArg (tensorRightHomEquiv Xᘁ (Xᘁ : C)ᘁ (((Xᘁ : C)ᘁ : C)ᘁ) (𝟙_ C)) h

/-- The right pivotal dimension of a right dual is the original left pivotal dimension. -/
theorem dimR_rightDual [PivotalStructure C] (X : C) : dimR Xᘁ = dimL X := by
  simp only [dimR, trR, dimL, trL, id_whiskerRight, Category.id_comp,
    whiskerLeft_id, pivotal_rightDual,
    rightAdjointMate_comp_evaluation]

/-- Spherical dimension is invariant under the chosen right dual. -/
theorem dim_rightDual [SphericalStructure C] (X : C) : dim Xᘁ = dim X := by
  exact (dimR_rightDual X).trans (dimR_eq_dimL X).symm

end RightDualDimension

/-- A morphism into a biproduct is the family of its projection components. -/
def homBiproductLinearEquiv {C : Type u} [Category.{v} C] [Preadditive C]
    [Linear ℂ C] {J : Type w} (X : C) (f : J → C) [HasBiproduct f] :
    (X ⟶ ⨁ f) ≃ₗ[ℂ] (∀ j, X ⟶ f j) where
  toFun g j := g ≫ biproduct.π f j
  invFun g := biproduct.lift g
  left_inv g := by
    apply biproduct.hom_ext
    intro j
    simp
  right_inv g := by
    funext j
    simp
  map_add' g h := by
    funext j
    simp [Preadditive.add_comp]
  map_smul' z g := by
    funext j
    simp

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : FusionRealization R)

/-- Hom dimensions recover the multiplicity of every labelled simple in a biproduct. -/
theorem finrank_hom_biproduct (m : ι → ℕ) (k : ι) :
    Module.finrank ℂ (E.S k ⟶ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) = m k := by
  rw [(homBiproductLinearEquiv (E.S k) _).finrank_eq, Module.finrank_pi_fintype]
  simp only [E.finrank_hom]
  rw [Fintype.sum_sigma]
  calc
    _ = ∑ i, if k = i then m i else 0 := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases h : k = i <;> simp [h]
    _ = m k := by simp

/-- Any decomposition of an object has multiplicities given by its Hom dimensions. -/
theorem multiplicity_eq_finrank (X : E.C) (m : ι → ℕ)
    (e : X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) (k : ι) :
    Module.finrank ℂ (E.S k ⟶ X) = m k := by
  rw [(Linear.homCongr ℂ (Iso.refl (E.S k)) e).finrank_eq]
  exact E.finrank_hom_biproduct m k

end FusionRealization

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R)

/-- The complex spherical dimension of a labelled simple object. -/
def dimS (i : ι) : ℂ := E.toFusionRealization.sc (dim (E.S i))

/-- The dimension character takes the unit to one. -/
@[simp] theorem dimS_unit : E.dimS R.unit = 1 := by
  obtain ⟨e⟩ := E.unit_iso
  unfold dimS
  change E.toFusionRealization.sc (dimR (E.S R.unit)) = 1
  rw [dimR_congr e, dimR_unit, E.toFusionRealization.sc_id]

/-- A decomposition computes an object's scalar dimension by its multiplicities. -/
theorem scalar_dim_eq_sum (X : E.C) (m : ι → ℕ)
    (e : X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) :
    E.toFusionRealization.sc (dim X) = ∑ k, (m k : ℂ) * E.dimS k := by
  change E.toFusionRealization.sc (dimR X) = _
  rw [dimR_congr e, dimR_biproduct, E.toFusionRealization.sc_sum]
  simp [Fintype.sum_sigma, dimS]

/-- The spherical dimensions form a character of the fusion ring on its basis. -/
theorem dimS_mul (i j : ι) :
    E.dimS i * E.dimS j = ∑ k, (R.N i j k : ℂ) * E.dimS k := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp (E.S i ⊗ E.S j)
  have hm (k : ι) : R.N i j k = m k :=
    (E.mult i j k).trans (E.toFusionRealization.multiplicity_eq_finrank _ m e k)
  calc
    E.dimS i * E.dimS j = E.toFusionRealization.sc (dim (E.S i ⊗ E.S j)) := by
      rw [dim_tensor, E.toFusionRealization.sc_comp]
      rfl
    _ = ∑ k, (m k : ℂ) * E.dimS k := E.scalar_dim_eq_sum _ m e
    _ = ∑ k, (R.N i j k : ℂ) * E.dimS k := by simp only [hm]

/-- The dimension character is invariant under the duality of the fusion-ring basis. -/
@[simp] theorem dimS_dual (i : ι) : E.dimS (R.dual i) = E.dimS i := by
  obtain ⟨e⟩ := E.dual_iso i
  exact congrArg E.toFusionRealization.sc
    ((dimR_congr e).trans (dim_rightDual (E.S i)))

end SphericalRealization

end AutoTQFT

#print axioms AutoTQFT.SphericalRealization
#print axioms AutoTQFT.SphericalCategorifiable
#print axioms AutoTQFT.SphericalCategorifiable.categorifiable
#print axioms AutoTQFT.FusionRealization.simple_unit
#print axioms AutoTQFT.FusionRealization.finrank_end_unit
#print axioms AutoTQFT.FusionRealization.sc
#print axioms AutoTQFT.FusionRealization.smul_sc
#print axioms AutoTQFT.FusionRealization.sc_eq_iff
#print axioms AutoTQFT.FusionRealization.sc_id
#print axioms AutoTQFT.FusionRealization.sc_add
#print axioms AutoTQFT.FusionRealization.sc_smul
#print axioms AutoTQFT.FusionRealization.sc_comp
#print axioms AutoTQFT.FusionRealization.sc_zero
#print axioms AutoTQFT.FusionRealization.sc_injective
#print axioms AutoTQFT.FusionRealization.scalarLinearEquiv
#print axioms AutoTQFT.FusionRealization.sc_sum
#print axioms AutoTQFT.trR_zero
#print axioms AutoTQFT.trR_sum
#print axioms AutoTQFT.dimR_biproduct
#print axioms AutoTQFT.dim_biproduct
#print axioms AutoTQFT.rightMate_coevaluation
#print axioms AutoTQFT.rightMate_evaluation
#print axioms AutoTQFT.doubleDual_evaluation
#print axioms AutoTQFT.pivotal_evaluation
#print axioms AutoTQFT.pivotal_rightDual
#print axioms AutoTQFT.dimR_rightDual
#print axioms AutoTQFT.dim_rightDual
#print axioms AutoTQFT.homBiproductLinearEquiv
#print axioms AutoTQFT.FusionRealization.finrank_hom_biproduct
#print axioms AutoTQFT.FusionRealization.multiplicity_eq_finrank
#print axioms AutoTQFT.SphericalRealization.dimS
#print axioms AutoTQFT.SphericalRealization.dimS_unit
#print axioms AutoTQFT.SphericalRealization.scalar_dim_eq_sum
#print axioms AutoTQFT.SphericalRealization.dimS_mul
#print axioms AutoTQFT.SphericalRealization.dimS_dual
