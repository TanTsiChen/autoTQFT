import SphericalRealization
import DimNeZero
import LinDecomp

/-!
# The fusion ring of a labelled fusion category

`FusionCatData κ` is a fusion category over `ℂ` (with the same structure as in
`FusionRealization`) together with a labelling `S : κ → C` of its simple objects, a unit label
and a duality on labels, such that every object is isomorphic to its double dual. The Hom
dimensions `N a b c = dim Hom(S c, S a ⊗ S b)` then satisfy all axioms of `FusionRingData`
(`FusionCatData.ring`), and the data is a `FusionRealization` of this ring.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory LinDecomp

/-- A fusion category with labelled simple objects, unit label and dual labels. -/
structure FusionCatData (κ : Type) [Fintype κ] [DecidableEq κ] where
  C : Type 1
  [cat : Category.{0} C]
  [abelian : Abelian C]
  [biproducts : HasFiniteBiproducts C]
  [linear : Linear ℂ C]
  [monoidal : MonoidalCategory C]
  [monoidalPreadditive : MonoidalPreadditive C]
  [monoidalLinear : MonoidalLinear ℂ C]
  [rigid : RigidCategory C]
  [finiteDimensional : ∀ X Y : C, FiniteDimensional ℂ (X ⟶ Y)]
  S : κ → C
  simple : ∀ i, Simple (S i)
  separates : ∀ i j, Nonempty (S i ≅ S j) → i = j
  decomp : ∀ X : C, ∃ m : κ → ℕ, Nonempty (X ≅ ⨁ fun p : (Σ i, Fin (m i)) => S p.1)
  u : κ
  unit_iso : Nonempty (S u ≅ 𝟙_ C)
  d : κ → κ
  dual_iso : ∀ i, Nonempty (S (d i) ≅ (S i)ᘁ)
  dd_iso : ∀ X : C, Nonempty (X ≅ (Xᘁ)ᘁ)

namespace FusionCatData

attribute [instance] cat abelian biproducts linear monoidal monoidalPreadditive monoidalLinear
  rigid finiteDimensional simple

variable {κ : Type} [Fintype κ] [DecidableEq κ] (F : FusionCatData κ)

/-- The structure constants. -/
def N (a b c : κ) : ℕ := Module.finrank ℂ (F.S c ⟶ F.S a ⊗ F.S b)

theorem finrank_hom_S (i j : κ) :
    Module.finrank ℂ (F.S i ⟶ F.S j) = if i = j then 1 else 0 := by
  rw [finrank_hom_simple_simple ℂ (F.S i) (F.S j)]
  by_cases h : i = j
  · subst h; simp
  · have : ¬ Nonempty (F.S i ≅ F.S j) := fun ⟨e⟩ => h (F.separates i j ⟨e⟩)
    simp [h, this]

theorem finrank_to_biproduct (m : κ → ℕ) (k : κ) :
    Module.finrank ℂ (F.S k ⟶ ⨁ fun p : (Σ i, Fin (m i)) => F.S p.1) = m k := by
  rw [(homBiproductLinearEquiv (F.S k) _).finrank_eq, Module.finrank_pi_fintype]
  simp only [F.finrank_hom_S]
  rw [Fintype.sum_sigma]
  calc
    _ = ∑ i, if k = i then m i else 0 := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases h : k = i <;> simp [h]
    _ = m k := by simp

theorem finrank_from_biproduct (m : κ → ℕ) (k : κ) :
    Module.finrank ℂ ((⨁ fun p : (Σ i, Fin (m i)) => F.S p.1) ⟶ F.S k) = m k := by
  rw [(biproductHomLinearEquiv _ (F.S k)).finrank_eq, Module.finrank_pi_fintype]
  simp only [F.finrank_hom_S]
  rw [Fintype.sum_sigma]
  calc
    _ = ∑ i, if i = k then m i else 0 := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases h : i = k <;> simp [h]
    _ = m k := by simp

/-- Hom dimensions into and out of an object agree. -/
theorem finrank_hom_symm (X : F.C) (k : κ) :
    Module.finrank ℂ (X ⟶ F.S k) = Module.finrank ℂ (F.S k ⟶ X) := by
  obtain ⟨m, ⟨e⟩⟩ := F.decomp X
  rw [(Linear.homCongr ℂ e (Iso.refl (F.S k))).finrank_eq, F.finrank_from_biproduct,
    (Linear.homCongr ℂ (Iso.refl (F.S k)) e).finrank_eq, F.finrank_to_biproduct]

/-- The decomposition data of a biproduct of labelled simples. -/
def decB (m : κ → ℕ) : Dec (⨁ fun p : (Σ i, Fin (m i)) => F.S p.1) where
  J := Σ i, Fin (m i)
  obj p := F.S p.1
  p p := biproduct.π (fun p : (Σ i, Fin (m i)) => F.S p.1) p
  q p := biproduct.ι (fun p : (Σ i, Fin (m i)) => F.S p.1) p
  qp p := biproduct.ι_π_self _ p
  qp0 _ _ h := biproduct.ι_π_ne _ (Ne.symm h)
  tot := biproduct.total

theorem finrank_tensor_right (X : F.C) (c e' : κ) :
    Module.finrank ℂ (F.S e' ⟶ X ⊗ F.S c) =
      ∑ e, Module.finrank ℂ (F.S e ⟶ X) * F.N e c e' := by
  obtain ⟨m, ⟨iso⟩⟩ := F.decomp X
  rw [(Linear.homCongr ℂ (Iso.refl (F.S e')) (iso ⊗ᵢ Iso.refl (F.S c))).finrank_eq,
    finrank_dec ((F.decB m).whiskerRight (F.S c)) (F.S e')]
  simp_rw [(Linear.homCongr ℂ (Iso.refl _) iso).finrank_eq, F.finrank_to_biproduct]
  show ∑ p : (Σ i, Fin (m i)), Module.finrank ℂ (F.S e' ⟶ F.S p.1 ⊗ F.S c) = _
  rw [Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun e _ => ?_
  calc _ = ∑ _y : Fin (m e), F.N e c e' := rfl
    _ = _ := by simp

theorem finrank_tensor_left (X : F.C) (a e' : κ) :
    Module.finrank ℂ (F.S e' ⟶ F.S a ⊗ X) =
      ∑ e, Module.finrank ℂ (F.S e ⟶ X) * F.N a e e' := by
  obtain ⟨m, ⟨iso⟩⟩ := F.decomp X
  rw [(Linear.homCongr ℂ (Iso.refl (F.S e')) (Iso.refl (F.S a) ⊗ᵢ iso)).finrank_eq,
    finrank_dec ((F.decB m).whiskerLeft (F.S a)) (F.S e')]
  simp_rw [(Linear.homCongr ℂ (Iso.refl _) iso).finrank_eq, F.finrank_to_biproduct]
  show ∑ p : (Σ i, Fin (m i)), Module.finrank ℂ (F.S e' ⟶ F.S a ⊗ F.S p.1) = _
  rw [Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun e _ => ?_
  calc _ = ∑ _y : Fin (m e), F.N a e e' := rfl
    _ = _ := by simp

/-- The adjunction isomorphism for left duals, as a linear equivalence. -/
def tensorLeftHomLEquiv (X Y Y' Z : F.C) [ExactPairing Y Y'] :
    (Y' ⊗ X ⟶ Z) ≃ₗ[ℂ] (X ⟶ Y ⊗ Z) where
  toFun := tensorLeftHomEquiv X Y Y' Z
  invFun := (tensorLeftHomEquiv X Y Y' Z).symm
  left_inv := (tensorLeftHomEquiv X Y Y' Z).left_inv
  right_inv := (tensorLeftHomEquiv X Y Y' Z).right_inv
  map_add' f g := by simp [tensorLeftHomEquiv]
  map_smul' c f := by simp [tensorLeftHomEquiv]

/-- The adjunction isomorphism for right duals, as a linear equivalence. -/
def tensorRightHomLEquiv (X Y Y' Z : F.C) [ExactPairing Y Y'] :
    (X ⊗ Y ⟶ Z) ≃ₗ[ℂ] (X ⟶ Z ⊗ Y') where
  toFun := tensorRightHomEquiv X Y Y' Z
  invFun := (tensorRightHomEquiv X Y Y' Z).symm
  left_inv := (tensorRightHomEquiv X Y Y' Z).left_inv
  right_inv := (tensorRightHomEquiv X Y Y' Z).right_inv
  map_add' f g := by simp [tensorRightHomEquiv]
  map_smul' c f := by simp [tensorRightHomEquiv]

theorem d_d (i : κ) : F.d (F.d i) = i := by
  obtain ⟨e1⟩ := F.dual_iso (F.d i)
  obtain ⟨e2⟩ := F.dual_iso i
  obtain ⟨e3⟩ := F.dd_iso (F.S i)
  exact F.separates _ _ ⟨e1 ≪≫ rightMateIso e2.symm ≪≫ e3.symm⟩

theorem d_u : F.d F.u = F.u := by
  obtain ⟨e1⟩ := F.dual_iso F.u
  obtain ⟨e2⟩ := F.unit_iso
  exact F.separates _ _ ⟨e1 ≪≫ rightMateIso e2.symm ≪≫ rightDualUnitIso ≪≫ e2.symm⟩

/-- **The fusion ring of the category.** -/
def ring : FusionRingData κ where
  N := F.N
  unit := F.u
  dual := F.d
  unit_left a b := by
    obtain ⟨e⟩ := F.unit_iso
    rw [N, (Linear.homCongr ℂ (Iso.refl (F.S b)) ((e ⊗ᵢ Iso.refl (F.S a)) ≪≫ λ_ _)).finrank_eq,
      F.finrank_hom_S]
    by_cases h : a = b <;> simp [h, eq_comm]
  unit_right a b := by
    obtain ⟨e⟩ := F.unit_iso
    rw [N, (Linear.homCongr ℂ (Iso.refl (F.S b)) ((Iso.refl (F.S a) ⊗ᵢ e) ≪≫ ρ_ _)).finrank_eq,
      F.finrank_hom_S]
    by_cases h : a = b <;> simp [h, eq_comm]
  dual_unit := F.d_u
  dual_dual := F.d_d
  pairing a b := by
    obtain ⟨e⟩ := F.unit_iso
    obtain ⟨da⟩ := F.dual_iso a
    rw [N, (Linear.homCongr ℂ e (Iso.refl _)).finrank_eq,
      ← (F.tensorLeftHomLEquiv (𝟙_ F.C) (F.S a) (F.S a)ᘁ (F.S b)).finrank_eq,
      (Linear.homCongr ℂ (ρ_ _ ≪≫ da.symm) (Iso.refl _)).finrank_eq, F.finrank_hom_S]
    by_cases h : b = F.d a <;> simp [h, eq_comm]
  assoc a b c e' := by
    have h1 := F.finrank_tensor_right (F.S a ⊗ F.S b) c e'
    have h2 := F.finrank_tensor_left (F.S b ⊗ F.S c) a e'
    rw [(Linear.homCongr ℂ (Iso.refl _) (α_ _ _ _)).finrank_eq, h2] at h1
    exact h1.symm
  frob_left a b c := by
    obtain ⟨da⟩ := F.dual_iso a
    rw [N, N, ← (F.tensorLeftHomLEquiv (F.S c) (F.S a) (F.S a)ᘁ (F.S b)).finrank_eq,
      (Linear.homCongr ℂ (da.symm ⊗ᵢ Iso.refl _) (Iso.refl _)).finrank_eq,
      F.finrank_hom_symm]
  frob_right a b c := by
    obtain ⟨db⟩ := F.dual_iso (F.d b)
    have db' : F.S b ≅ (F.S (F.d b))ᘁ := eqToIso (by rw [F.d_d]) ≪≫ db
    rw [N, N, (Linear.homCongr ℂ (Iso.refl _) (Iso.refl _ ⊗ᵢ db')).finrank_eq,
      ← (F.tensorRightHomLEquiv (F.S c) (F.S (F.d b)) (F.S (F.d b))ᘁ (F.S a)).finrank_eq,
      F.finrank_hom_symm]

/-- **The category realizes its fusion ring.** -/
def realization : FusionRealization F.ring where
  C := F.C
  S := F.S
  simple := F.simple
  separates := F.separates
  decomp := F.decomp
  unit_iso := F.unit_iso
  dual_iso := F.dual_iso
  mult _ _ _ := rfl

@[simp] theorem realization_S : F.realization.S = F.S := rfl

@[simp] theorem ring_N : F.ring.N = F.N := rfl

@[simp] theorem ring_dual : F.ring.dual = F.d := rfl

@[simp] theorem ring_unit : F.ring.unit = F.u := rfl

end FusionCatData

end AutoTQFT
