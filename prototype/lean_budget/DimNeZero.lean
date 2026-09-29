import SphericalRealization

/-!
Nonvanishing of spherical dimensions of labelled simple objects.

The unit occurs exactly once in `S i ⊗ (S i)ᘁ`. Both Hom spaces between
this tensor product and the unit are therefore one-dimensional. Inclusion
and projection of that summand give a nonzero composition, so every pair
of nonzero maps in these Hom spaces has nonzero composition. The triangle
identities show that the cup and the pivotal cap are such a pair.

The right-dual instance priority agrees with `Pivotal.lean`.
-/

noncomputable section

universe w v u

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

attribute [local instance 2000] RightRigidCategory.rightDual

/-- The cup of an exact pairing is nonzero when its first object is nonzero. -/
theorem coevaluation_ne_zero_of_id_ne_zero {C : Type u} [Category.{v} C]
    [MonoidalCategory C] [Preadditive C] [MonoidalPreadditive C]
    (X Y : C) [ExactPairing X Y] (hX : 𝟙 X ≠ 0) : η_ X Y ≠ 0 := by
  intro h
  have hz := ExactPairing.evaluation_coevaluation X Y
  have hid := congrArg (fun f => (λ_ X).inv ≫ f ≫ (ρ_ X).hom) hz
  apply hX
  simpa [h] using hid.symm

/-- The cap of an exact pairing is nonzero when its first object is nonzero. -/
theorem evaluation_ne_zero_of_id_ne_zero {C : Type u} [Category.{v} C]
    [MonoidalCategory C] [Preadditive C] [MonoidalPreadditive C]
    (X Y : C) [ExactPairing X Y] (hX : 𝟙 X ≠ 0) : ε_ X Y ≠ 0 := by
  intro h
  have hz := ExactPairing.evaluation_coevaluation X Y
  have hid := congrArg (fun f => (λ_ X).inv ≫ f ≫ (ρ_ X).hom) hz
  apply hX
  simpa [h] using hid.symm

/-- A morphism out of a biproduct is the family of its inclusion components. -/
def biproductHomLinearEquiv {C : Type u} [Category.{v} C] [Preadditive C]
    [Linear ℂ C] {J : Type w} (f : J → C) (X : C) [HasBiproduct f] :
    (⨁ f ⟶ X) ≃ₗ[ℂ] (∀ j, f j ⟶ X) where
  toFun g j := biproduct.ι f j ≫ g
  invFun g := biproduct.desc g
  left_inv g := by
    apply biproduct.hom_ext'
    intro j
    simp
  right_inv g := by
    funext j
    simp
  map_add' g h := by
    funext j
    simp [Preadditive.comp_add]
  map_smul' z g := by
    funext j
    simp

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : FusionRealization R)

/-- Maps from a sum of labelled simples to `S k` count the copies of `S k`. -/
theorem finrank_biproduct_hom (m : ι → ℕ) (k : ι) :
    Module.finrank ℂ (⨁ (fun p : (Σ i, Fin (m i)) => E.S p.1) ⟶ E.S k) = m k := by
  rw [(biproductHomLinearEquiv _ (E.S k)).finrank_eq, Module.finrank_pi_fintype]
  simp only [E.finrank_hom]
  rw [Fintype.sum_sigma]
  calc
    _ = ∑ i, if i = k then m i else 0 := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases h : i = k <;> simp [h]
    _ = m k := by simp

/-- Either direction of Hom with a labelled simple recovers its multiplicity. -/
theorem finrank_hom_eq_multiplicity (X : E.C) (m : ι → ℕ)
    (e : X ≅ ⨁ fun p : (Σ i, Fin (m i)) => E.S p.1) (k : ι) :
    Module.finrank ℂ (X ⟶ E.S k) = m k := by
  rw [(Linear.homCongr ℂ e (Iso.refl (E.S k))).finrank_eq]
  exact E.finrank_biproduct_hom m k

/-- If the unit occurs once in `X`, any two nonzero maps to and from it compose
nontrivially. Semisimplicity supplies a unit-summand inclusion and projection. -/
theorem comp_ne_zero_of_unit_finrank_eq_one (X : E.C)
    (hX : Module.finrank ℂ (𝟙_ E.C ⟶ X) = 1)
    (f : 𝟙_ E.C ⟶ X) (g : X ⟶ 𝟙_ E.C) (hf : f ≠ 0) (hg : g ≠ 0) :
    f ≫ g ≠ 0 := by
  obtain ⟨u⟩ := E.unit_iso
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  have hm : m R.unit = 1 := by
    rw [← E.multiplicity_eq_finrank X m e R.unit,
      (Linear.homCongr ℂ u (Iso.refl X)).finrank_eq]
    exact hX
  have hback : Module.finrank ℂ (X ⟶ 𝟙_ E.C) = 1 := by
    rw [← (Linear.homCongr ℂ (Iso.refl X) u).finrank_eq,
      E.finrank_hom_eq_multiplicity X m e R.unit, hm]
  let p : Σ i, Fin (m i) := ⟨R.unit, ⟨0, by rw [hm]; decide⟩⟩
  let f₀ : 𝟙_ E.C ⟶ X :=
    u.inv ≫ biproduct.ι (fun q : (Σ i, Fin (m i)) => E.S q.1) p ≫ e.inv
  let g₀ : X ⟶ 𝟙_ E.C :=
    e.hom ≫ biproduct.π (fun q : (Σ i, Fin (m i)) => E.S q.1) p ≫ u.hom
  have hsplit : f₀ ≫ g₀ = 𝟙 (𝟙_ E.C) := by
    simp [f₀, g₀, Category.assoc]
  obtain ⟨a, ha⟩ := exists_smul_eq_of_finrank_eq_one hX hf f₀
  obtain ⟨b, hb⟩ := exists_smul_eq_of_finrank_eq_one hback hg g₀
  intro h
  apply id_nonzero (𝟙_ E.C)
  calc
    𝟙 (𝟙_ E.C) = f₀ ≫ g₀ := hsplit.symm
    _ = (a • f) ≫ (b • g) := by rw [ha, hb]
    _ = 0 := by simp [h]

/-- The pairing axiom makes the unit multiplicity in `S i ⊗ (S i)ᘁ` equal to one. -/
theorem finrank_unit_hom_tensor_rightDual (i : ι) :
    Module.finrank ℂ (𝟙_ E.C ⟶ E.S i ⊗ (E.S i)ᘁ) = 1 := by
  obtain ⟨u⟩ := E.unit_iso
  obtain ⟨d⟩ := E.dual_iso i
  calc
    Module.finrank ℂ (𝟙_ E.C ⟶ E.S i ⊗ (E.S i)ᘁ) =
        Module.finrank ℂ (E.S R.unit ⟶ E.S i ⊗ E.S (R.dual i)) :=
      (Linear.homCongr ℂ u (Iso.refl (E.S i) ⊗ᵢ d)).finrank_eq.symm
    _ = R.N i (R.dual i) R.unit := (E.mult i (R.dual i) R.unit).symm
    _ = 1 := by simp [R.pairing]

end FusionRealization

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R)

/-- The spherical dimension of a labelled simple is nonzero as a unit endomorphism. -/
theorem dim_S_ne_zero (i : ι) : dim (E.S i) ≠ 0 := by
  obtain ⟨d⟩ := E.dual_iso i
  let : Simple (E.S i)ᘁ := Simple.of_iso d.symm
  have hcup : η_ (E.S i) (E.S i)ᘁ ≠ 0 :=
    coevaluation_ne_zero_of_id_ne_zero _ _ (id_nonzero (E.S i))
  have hcap : (PivotalStructure.piv (E.S i)).hom ▷ (E.S i)ᘁ ≫
      ε_ (E.S i)ᘁ ((E.S i)ᘁ : E.C)ᘁ ≠ 0 := by
    intro h
    apply evaluation_ne_zero_of_id_ne_zero (E.S i)ᘁ ((E.S i)ᘁ : E.C)ᘁ
      (id_nonzero (E.S i)ᘁ)
    have hz := congrArg
      (fun f => (PivotalStructure.piv (E.S i)).inv ▷ (E.S i)ᘁ ≫ f) h
    simpa using hz
  have hcomp := E.toFusionRealization.comp_ne_zero_of_unit_finrank_eq_one
    (E.S i ⊗ (E.S i)ᘁ) (E.toFusionRealization.finrank_unit_hom_tensor_rightDual i)
    _ _ hcup hcap
  simpa only [dim, dimR, trR, id_whiskerRight, Category.id_comp] using hcomp

/-- The complex spherical dimension of every labelled simple object is nonzero. -/
theorem dimS_ne_zero (i : ι) : E.dimS i ≠ 0 := by
  intro h
  apply E.dim_S_ne_zero i
  apply E.toFusionRealization.sc_injective
  simpa only [dimS, E.toFusionRealization.sc_zero] using h

end SphericalRealization

end AutoTQFT

#print axioms AutoTQFT.coevaluation_ne_zero_of_id_ne_zero
#print axioms AutoTQFT.evaluation_ne_zero_of_id_ne_zero
#print axioms AutoTQFT.biproductHomLinearEquiv
#print axioms AutoTQFT.FusionRealization.finrank_biproduct_hom
#print axioms AutoTQFT.FusionRealization.finrank_hom_eq_multiplicity
#print axioms AutoTQFT.FusionRealization.comp_ne_zero_of_unit_finrank_eq_one
#print axioms AutoTQFT.FusionRealization.finrank_unit_hom_tensor_rightDual
#print axioms AutoTQFT.SphericalRealization.dim_S_ne_zero
#print axioms AutoTQFT.SphericalRealization.dimS_ne_zero
