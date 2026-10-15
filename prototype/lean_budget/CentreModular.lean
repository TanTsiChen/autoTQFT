import CentreProj

/-!
# The centre is modular

For a complete irredundant list `Zs` of simple objects of the centre, the S-matrix
`s_{kl} = s(Z_k, Z_l)` satisfies `S · S' = (dim C)² · 1`, where `S'_{km} = s(Z_k, Z_mᘁ)`.
Hence `det S ≠ 0`.

The proof: `s(Z_l, Z_k) s(Z_k, Z_mᘁ) = d_k ∑_p N_p s(Z_p, Z_k)` with `N_p` the multiplicity of
`Z_p` in `Z_l ⊗ Z_mᘁ` (multiplicativity and additivity of the monodromy scalars and symmetry of
`s`), and `∑_k d_k s(Z_p, Z_k) = ∑_i dᵢ s(Z_p, I Sᵢ) = (dim C)² dim Hom(Z_p, 𝟙)` by the
projection formula.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module LinDecomp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- The weighted row sums of the S-matrix. -/
theorem sum_dZ_sE (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (p : Fin n) :
    ∑ k, E.dZ (Zs k) * E.sE (Zs p) (Zs k) =
      (∑ i, E.dimS i ^ 2) ^ 2 * (finrank ℂ (Zs p ⟶ 𝟙_ (Center E.C)) : ℂ) := by
  rw [← E.sum_sE_ind (Zs p)]
  have h1 : ∀ i, E.dimS i * E.sE (Zs p) (E.ind.obj (E.S i)) =
      ∑ k, E.dimS i * ((finrank ℂ (E.S i ⟶ (Zs k).1) : ℂ) * E.sE (Zs p) (Zs k)) := by
    intro i
    rw [E.sE_additive hsimple hirr hcomplete (Zs p) _ (hsimple p), Finset.mul_sum]
    simp only [finrank_ind_hom]
  rw [Finset.sum_congr rfl fun i _ => h1 i, Finset.sum_comm]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [dZ, sc_dimR_eq_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  ring

/-- `Hom(X ⊗ ᘁY, Z) ≅ Hom(X, Z ⊗ Y)` as vector spaces. -/
def tensorRightHomLinearEquiv (X Y Z : Center E.C) :
    (X ⊗ (ᘁY) ⟶ Z) ≃ₗ[ℂ] (X ⟶ Z ⊗ Y) where
  toFun := tensorRightHomEquiv X (ᘁY) Y Z
  invFun := (tensorRightHomEquiv X (ᘁY) Y Z).symm
  left_inv := (tensorRightHomEquiv X (ᘁY) Y Z).left_inv
  right_inv := (tensorRightHomEquiv X (ᘁY) Y Z).right_inv
  map_add' f g := by
    simp [tensorRightHomEquiv, MonoidalPreadditive.add_whiskerRight]
  map_smul' c f := by
    simp [tensorRightHomEquiv]

theorem finrank_hom_simple_list (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l) (l m : Fin n) :
    finrank ℂ (Zs l ⟶ Zs m) = if l = m then 1 else 0 := by
  have := E.centre_hom_finiteDimensional
  have := hsimple l
  have := hsimple m
  rw [finrank_hom_simple_simple ℂ (Zs l) (Zs m)]
  by_cases h : l = m
  · subst h; simp
  · have : ¬ Nonempty (Zs l ≅ Zs m) := fun h' => h (hirr _ _ h')
    simp [h, this]

/-- **Müger's theorem** for the centre of a spherical fusion realization. -/
theorem centre_modular' (n : ℕ) (Zs : Fin n → Center E.C)
    (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    (Matrix.of fun k l => E.sE (Zs k) (Zs l)).det ≠ 0 := by
  have hfd := E.centre_hom_finiteDimensional
  set D := ∑ i, E.dimS i ^ 2 with hD
  obtain ⟨p0, ⟨u⟩⟩ := hcomplete _ E.centre_unit_simple
  have hunit : ∀ p, (finrank ℂ (Zs p ⟶ 𝟙_ (Center E.C)) : ℂ) = if p = p0 then 1 else 0 := by
    intro p
    rw [(Linear.homCongr ℂ (Iso.refl (Zs p)) u).finrank_eq,
      E.finrank_hom_simple_list hsimple hirr]
    split_ifs <;> simp
  have hSig : ∀ p, ∑ k, E.dZ (Zs k) * E.sE (Zs p) (Zs k) = if p = p0 then D ^ 2 else 0 := by
    intro p
    rw [E.sum_dZ_sE hsimple hirr hcomplete, hunit, hD]
    split_ifs <;> simp
  let S' : Matrix (Fin n) (Fin n) ℂ := Matrix.of fun k m => E.sE (Zs k) (ᘁ(Zs m))
  have hmul : (Matrix.of fun k l => E.sE (Zs k) (Zs l)) * S' = (D ^ 2) • (1 : Matrix _ _ ℂ) := by
    ext l m
    simp only [Matrix.mul_apply, Matrix.of_apply, S', Matrix.smul_apply, Matrix.one_apply,
      smul_eq_mul]
    have hterm : ∀ k, E.sE (Zs l) (Zs k) * E.sE (Zs k) (ᘁ(Zs m)) =
        ∑ p, (finrank ℂ (Zs l ⊗ (ᘁ(Zs m)) ⟶ Zs p) : ℂ) * (E.dZ (Zs k) * E.sE (Zs p) (Zs k)) := by
      intro k
      rw [E.sE_symm (Zs l), E.sE_eq_om _ _ (hsimple k), E.sE_eq_om _ _ (hsimple k)]
      have h1 : E.om (Zs k) (Zs l) * E.dZ (Zs k) * (E.om (Zs k) (ᘁ(Zs m)) * E.dZ (Zs k)) =
          E.dZ (Zs k) * (E.om (Zs k) (Zs l ⊗ (ᘁ(Zs m))) * E.dZ (Zs k)) := by
        rw [E.om_tensor _ _ _ (hsimple k)]; ring
      rw [h1, E.om_additive hsimple hirr hcomplete _ _ (hsimple k), Finset.sum_mul,
        Finset.mul_sum]
      refine Finset.sum_congr rfl fun p _ => ?_
      rw [← E.sE_symm (Zs k) (Zs p), E.sE_eq_om _ _ (hsimple k)]
      ring
    simp only [hterm]
    rw [Finset.sum_comm]
    simp only [← Finset.mul_sum, hSig, mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
      ite_true]
    have hN : finrank ℂ (Zs l ⊗ (ᘁ(Zs m)) ⟶ Zs p0) = if l = m then 1 else 0 := by
      rw [(Linear.homCongr ℂ (Iso.refl _) u.symm).finrank_eq,
        (E.tensorRightHomLinearEquiv (Zs l) (Zs m) (𝟙_ (Center E.C))).finrank_eq,
        (Linear.homCongr ℂ (Iso.refl _) (λ_ (Zs m))).finrank_eq,
        E.finrank_hom_simple_list hsimple hirr]
    rw [hN]
    split_ifs <;> simp
  intro h0
  have := congrArg Matrix.det hmul
  rw [Matrix.det_mul, h0, zero_mul, Matrix.det_smul, Matrix.det_one, mul_one] at this
  exact pow_ne_zero _ (pow_ne_zero 2 E.globalDim_ne_zero') this.symm

end SphericalRealization

end AutoTQFT
