import CentreDataExists
import OstrikAlgebra

/-!
# Characters of the centre: dimensions, the unit and the induced unit

For a complete irredundant list `Zs` of simple objects of the centre of a spherical fusion
realization:

* `finrank_S_additive`: forgetful multiplicities are additive over decompositions;
* `dZ_additive`, `dZ_tensor`: the dimension is an additive, multiplicative function;
* `sE_unit_left`: `s(𝟙, W) = dim W`;
* `sE_ind_unit`: `s(Z, I 𝟙) = dim C · [F Z : 𝟙]`;
* `dZ_ind_unit`: `dim I 𝟙 = dim C`;
* `sMat_mul_sMat'`, `sMat'_mul_sMat`: `S S' = S' S = (dim C)² · 1` with `S'_{km} = s(Z_k, ᘁZ_m)`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module LinDecomp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- A decomposition of an object of the centre into the list, as orthogonal decomposition
data, with the count of each simple. -/
theorem exists_dec_orth (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    ∃ (N : ℕ) (κ : Fin N → Fin n) (p : ∀ a, T ⟶ Zs (κ a)) (q : ∀ a, Zs (κ a) ⟶ T),
      (∀ a, q a ≫ p a = 𝟙 _) ∧ (∀ a b, a ≠ b → q b ≫ p a = 0) ∧ (∑ a, p a ≫ q a = 𝟙 T) ∧
      ∀ k, finrank ℂ (T ⟶ Zs k) = ∑ a, if κ a = k then 1 else 0 := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  obtain ⟨N, f, hf, ⟨e⟩⟩ := E.centre_semisimple T
  choose κ hκ using fun a => hcomplete (f a) (hf a)
  let u : ∀ a, f a ≅ Zs (κ a) := fun a => (hκ a).some
  refine ⟨N, κ, fun a => e.hom ≫ biproduct.π f a ≫ (u a).hom,
    fun a => (u a).inv ≫ biproduct.ι f a ≫ e.inv, fun a => by simp, ?_, ?_, ?_⟩
  · intro a b hab
    simp [biproduct.ι_π_ne_assoc _ (Ne.symm hab)]
  · simp only [Category.assoc, Iso.hom_inv_id_assoc]
    simp only [← Category.assoc, ← Preadditive.sum_comp]
    simp only [Category.assoc, ← Preadditive.comp_sum]
    rw [biproduct.total, Category.id_comp, Iso.hom_inv_id]
  · intro k
    rw [(Linear.homCongr ℂ e (Iso.refl (Zs k))).finrank_eq,
      (biproductHomLinearEquiv f (Zs k)).finrank_eq, Module.finrank_pi_fintype]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [(Linear.homCongr ℂ (u a) (Iso.refl (Zs k))).finrank_eq]
    have := hsimple (κ a)
    have := hsimple k
    rw [finrank_hom_simple_simple ℂ (Zs (κ a)) (Zs k)]
    by_cases h : κ a = k
    · subst h
      simp
    · have : ¬ Nonempty (Zs (κ a) ≅ Zs k) := fun h' => h (hirr _ _ h')
      simp [h, this]

/-- **Additivity of the forgetful multiplicities.** -/
theorem finrank_S_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C)
    (i : ι) : finrank ℂ (E.S i ⟶ T.1) =
      ∑ m, finrank ℂ (T ⟶ Zs m) * finrank ℂ (E.S i ⟶ (Zs m).1) := by
  obtain ⟨N, κ, p, q, hqp, hqp0, htot, hfr⟩ := E.exists_dec_orth hsimple hirr hcomplete T
  let d : Dec T.1 :=
    { J := Fin N
      obj := fun a => (Zs (κ a)).1
      p := fun a => (p a).f
      q := fun a => (q a).f
      qp := fun a => by rw [← Center.comp_f, hqp]; rfl
      qp0 := fun a b h => by rw [← Center.comp_f, hqp0 a b h]; rfl
      tot := by
        have := congrArg Center.Hom.f htot
        rw [centre_sum_f] at this
        exact this }
  rw [finrank_dec d (E.S i)]
  simp only [hfr, Finset.sum_mul, ite_mul, one_mul, zero_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.sum_ite_eq]
  simp [d]

/-- **Additivity of the dimension.** -/
theorem dZ_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    E.dZ T = ∑ m, (finrank ℂ (T ⟶ Zs m) : ℂ) * E.dZ (Zs m) := by
  simp only [dZ, sc_dimR_eq_sum, E.finrank_S_additive hsimple hirr hcomplete T, Nat.cast_sum,
    Nat.cast_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun l _ => ?_
  ring

/-- **Multiplicativity of the dimension.** -/
theorem dZ_tensor (T T' : Center E.C) : E.dZ (T ⊗ T') = E.dZ T * E.dZ T' := by
  change E.sc (dimR (T.1 ⊗ T'.1)) = E.sc (dimR T.1) * E.sc (dimR T'.1)
  have := dim_tensor T.1 T'.1
  change dimR (T.1 ⊗ T'.1) = dimR T.1 ≫ dimR T'.1 at this
  rw [this, E.sc_comp]

/-- `s(𝟙, W) = dim W`. -/
theorem sE_unit_left (W : Center E.C) : E.sE (𝟙_ (Center E.C)) W = E.dZ W := by
  have h1 : monoF (𝟙_ (Center E.C)) W = 𝟙 _ := by
    simp only [monoF, Center.tensorUnit_β, Iso.trans_hom, Iso.symm_hom]
    change ((λ_ W.1).hom ≫ (ρ_ W.1).inv) ≫ (W.2.β (𝟙_ E.C)).hom = 𝟙 (𝟙_ E.C ⊗ W.1)
    rw [Center.HalfBraiding.unit]
    simp
  rw [sE, h1]
  change E.sc (dimR (𝟙_ E.C ⊗ W.1)) = E.sc (dimR W.1)
  rw [dimR_congr (λ_ W.1)]

/-- The right trace of a unit endomorphism is itself. -/
theorem sc_trR_unit (s : 𝟙_ E.C ⟶ 𝟙_ E.C) : E.sc (trR s) = E.sc s := by
  conv_lhs => rw [← E.smul_sc s]
  rw [trR_smul, E.sc_smul]
  change E.sc s * E.sc (dimR (𝟙_ E.C)) = E.sc s
  rw [dimR_unit, E.sc_id, mul_one]

theorem fV_unit (X : E.C) (h : HalfBraiding X) :
    E.fV X h (𝟙_ E.C) = ∑ m, E.fa X m ≫ E.fb X m := by
  simp only [fV]
  refine Finset.sum_congr rfl fun m _ => ?_
  rw [Center.HalfBraiding.unit]
  simp [unitors_inv_equal]

theorem sc_fa_fb (X : E.C) (m : Fin (E.famM X R.unit)) : E.sc (E.fa X m ≫ E.fb X m) = 1 := by
  have : E.fa X m ≫ E.fb X m = 𝟙 _ := by
    simp only [fa, fb, Category.assoc]
    rw [← Category.assoc (E.fι X _), E.fι_fp]
    simp
  rw [this, E.sc_id]

/-- **`s(Z, I 𝟙) = dim C · [F Z : 𝟙]`.** -/
theorem sE_ind_unit (Z : Center E.C) :
    E.sE Z (E.ind.obj (𝟙_ E.C)) = (∑ i, E.dimS i ^ 2) * finrank ℂ (E.S R.unit ⟶ Z.1) := by
  rw [sE_ind, sc_trR_unit, fV_unit, E.sc_sum]
  simp only [sc_fa_fb, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
    mul_one]
  rw [finrank_S_fam]

/-- **`dim I 𝟙 = dim C`.** -/
theorem dZ_ind_unit : E.dZ (E.ind.obj (𝟙_ E.C)) = ∑ i, E.dimS i ^ 2 := by
  have h := E.trace_ind_endo (𝟙_ E.C) (𝟙 _)
  have h2 : E.uV (𝟙_ E.C) ≫ Center.Hom.f (𝟙 (E.ind.obj (𝟙_ E.C))) ≫ E.cV (𝟙_ E.C) = 𝟙 _ := by
    rw [Center.id_f]
    erw [Category.id_comp]
    exact E.uV_cV _
  rw [h2, sc_trR_unit, E.sc_id, mul_one] at h
  exact h

/-- **`S · S' = (dim C)² · 1`**, with `S'_{km} = s(Z_k, ᘁZ_m)`. -/
theorem sMat_mul_sMat' (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    (Matrix.of fun k l => E.sE (Zs k) (Zs l)) * (Matrix.of fun k m => E.sE (Zs k) (ᘁ(Zs m))) =
      ((∑ i, E.dimS i ^ 2) ^ 2) • (1 : Matrix (Fin n) (Fin n) ℂ) := by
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
  ext l m
  simp only [Matrix.mul_apply, Matrix.of_apply, Matrix.smul_apply, Matrix.one_apply,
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

/-- **`S' · S = (dim C)² · 1`**: the diagonal entries. -/
theorem sum_sE_dual_sE (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (k : Fin n) :
    ∑ l, E.sE (Zs k) (ᘁ(Zs l)) * E.sE (Zs l) (Zs k) = (∑ i, E.dimS i ^ 2) ^ 2 := by
  set D := ∑ i, E.dimS i ^ 2 with hD
  have hD2 : D ^ 2 ≠ 0 := pow_ne_zero 2 E.globalDim_ne_zero'
  set S : Matrix (Fin n) (Fin n) ℂ := Matrix.of fun k l => E.sE (Zs k) (Zs l)
  set S' : Matrix (Fin n) (Fin n) ℂ := Matrix.of fun k m => E.sE (Zs k) (ᘁ(Zs m))
  have h1 : S * ((D ^ 2)⁻¹ • S') = 1 := by
    rw [Matrix.mul_smul, E.sMat_mul_sMat' hsimple hirr hcomplete, smul_smul,
      inv_mul_cancel₀ hD2, one_smul]
  have h2 : ((D ^ 2)⁻¹ • S') * S = 1 := mul_eq_one_comm.mp h1
  have h3 : S' * S = (D ^ 2) • (1 : Matrix (Fin n) (Fin n) ℂ) := by
    rw [Matrix.smul_mul] at h2
    calc S' * S = (D ^ 2) • ((D ^ 2)⁻¹ • (S' * S)) := by
          rw [smul_smul, mul_inv_cancel₀ hD2, one_smul]
      _ = _ := by rw [h2]
  have := congrFun (congrFun h3 k) k
  simpa [Matrix.mul_apply, S, S', Matrix.one_apply] using this

/-- The matrix of monodromy scalars of the list is invertible, and the dimensions of the
list are nonzero. -/
theorem om_det_ne_zero (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    (Matrix.of fun k l => E.om (Zs k) (Zs l)).det ≠ 0 := by
  have hS := E.centre_modular' n Zs hsimple hirr hcomplete
  have hfac : (Matrix.of fun k l => E.sE (Zs k) (Zs l)) =
      Matrix.diagonal (fun k => E.dZ (Zs k)) * Matrix.of fun k l => E.om (Zs k) (Zs l) := by
    ext k l
    simp [Matrix.diagonal_mul, E.sE_eq_om _ _ (hsimple k), mul_comm]
  rw [hfac, Matrix.det_mul] at hS
  exact right_ne_zero_of_mul hS

end SphericalRealization

end AutoTQFT
