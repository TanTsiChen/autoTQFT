import OstrikSummand
import CentreVafa2
import CentreAdjoint

/-!
# Formal codegrees of a spherical realization

For a spherical realization `E` of a fusion ring `R` and a ring character `ψ` of `R` with
nonzero formal codegree `f_ψ = ∑ ψ(i) ψ(i*)`, there is a simple object `Z` of the centre with
`[F Z : 𝟙] = 1` whose dimension satisfies `dim Z · f_ψ = dim C` (Ostrik, *On formal codegrees
of fusion categories*). We record the consequence that `dim C / f_ψ` is a nonnegative integer
combination of the dimensions of the labelled simples (`exists_codegree`).

The proof follows `exists_conj_summand`: `ψ` extends to an additive multiplicative function on
the centre (`psiV`), hence is a row of the invertible matrix of monodromy scalars. The extra
input is the identity `∑_Z ψ(F ᘁZ) ψ(F Z) = f_ψ²` over the simples of the centre, which follows
from the adjunction `I ⊣ F` and `F I V ≅ ⊕ S_iᘁ ⊗ V ⊗ S_i`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset LinDecomp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace FusionRingData

/-- The duality involution as a permutation of the labels. -/
def dualPerm (R : FusionRingData ι) : ι ≃ ι where
  toFun := R.dual
  invFun := R.dual
  left_inv := R.dual_dual
  right_inv := R.dual_dual

@[simp] theorem dualPerm_apply (R : FusionRingData ι) (i : ι) : R.dualPerm i = R.dual i := rfl

/-- A character composed with the duality is a character. -/
theorem char_comp_dual (R : FusionRingData ι) (ψ : ι → ℂ)
    (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k) (i j : ι) :
    ψ (R.dual i) * ψ (R.dual j) = ∑ k, (R.N i j k : ℂ) * ψ (R.dual k) := by
  rw [mul_comm, hψ]
  rw [← Equiv.sum_comp R.dualPerm]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp only [dualPerm_apply]
  rw [← R.dual_anti_mult i j k]

theorem codeg_comp_dual (R : FusionRingData ι) (ψ : ι → ℂ) :
    ∑ i, ψ (R.dual i) * ψ (R.dual (R.dual i)) = ∑ i, ψ i * ψ (R.dual i) := by
  simp only [R.dual_dual]
  exact Finset.sum_congr rfl fun i _ => mul_comm _ _

end FusionRingData

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The additive extension of a function on labels to objects. -/
def psiV (ψ : ι → ℂ) (A : E.C) : ℂ := ∑ i, (finrank ℂ (E.S i ⟶ A) : ℂ) * ψ i

theorem psiV_iso (ψ : ι → ℂ) {A B : E.C} (e : A ≅ B) : E.psiV ψ A = E.psiV ψ B := by
  simp only [psiV]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [(Linear.homCongr ℂ (Iso.refl (E.S i)) e).finrank_eq]

theorem psiV_S (ψ : ι → ℂ) (j : ι) : E.psiV ψ (E.S j) = ψ j := by
  simp only [psiV, E.toFusionRealization.finrank_hom]
  simp

theorem psiV_eq_sigma (ψ : ι → ℂ) (A : E.C) :
    E.psiV ψ A = ∑ p : Σ i, Fin (E.famM A i), ψ p.1 := by
  rw [psiV, Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun l _ => ?_
  rw [finrank_S_fam]
  simp

theorem psiV_tensor (ψ : ι → ℂ) (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k)
    (A B : E.C) : E.psiV ψ (A ⊗ B) = E.psiV ψ A * E.psiV ψ B := by
  have hfr : ∀ l, finrank ℂ (E.S l ⟶ A ⊗ B) =
      ∑ pq : (Σ i, Fin (E.famM A i)) × (Σ i, Fin (E.famM B i)), R.N pq.1.1 pq.2.1 l := by
    intro l
    rw [finrank_dec (E.decTensor A B) (E.S l)]
    refine Finset.sum_congr rfl fun pq _ => ?_
    exact (E.mult _ _ _).symm
  rw [E.psiV_eq_sigma ψ A, E.psiV_eq_sigma ψ B, Finset.sum_mul_sum, ← Finset.sum_product',
    psiV]
  simp only [hfr, Nat.cast_sum, Finset.sum_mul]
  rw [Finset.sum_comm, Finset.univ_product_univ]
  refine Finset.sum_congr rfl fun pq _ => ?_
  rw [hψ]

theorem psiV_biproduct (ψ : ι → ℂ) {J : Type} [Fintype J] (f : J → E.C) :
    E.psiV ψ (⨁ f) = ∑ j, E.psiV ψ (f j) := by
  simp only [psiV]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [(homBiproductLinearEquiv (E.S i) f).finrank_eq, Module.finrank_pi_fintype]
  push_cast
  rw [Finset.sum_mul]

theorem psiV_rightDual (ψ : ι → ℂ) (k : ι) : E.psiV ψ (E.S k)ᘁ = ψ (R.dual k) :=
  (E.psiV_iso ψ (E.dual_iso k).some.symm).trans (E.psiV_S ψ _)

/-- `Hom(X, ᘁA) ≅ Hom(A ⊗ X, 𝟙)`. -/
def homLeftDualEquiv (A X : E.C) : (A ⊗ X ⟶ 𝟙_ E.C) ≃ₗ[ℂ] (X ⟶ ᘁA) :=
  { (tensorLeftHomEquiv X (ᘁA) A (𝟙_ E.C)).trans ((Iso.refl X).homCongr (ρ_ (ᘁA))) with
    map_add' := fun f g => by
      simp [tensorLeftHomEquiv, Iso.homCongr]
    map_smul' := fun c f => by
      simp [tensorLeftHomEquiv, Iso.homCongr] }

/-- `Hom(A ⊗ X, 𝟙) ≅ Hom(A, Xᘁ)`. -/
def homRightDualEquiv (A X : E.C) : (A ⊗ X ⟶ 𝟙_ E.C) ≃ₗ[ℂ] (A ⟶ Xᘁ) :=
  { (tensorRightHomEquiv A X Xᘁ (𝟙_ E.C)).trans ((Iso.refl A).homCongr (λ_ Xᘁ)) with
    map_add' := fun f g => by
      simp [tensorRightHomEquiv, Iso.homCongr]
    map_smul' := fun c f => by
      simp [tensorRightHomEquiv, Iso.homCongr] }

theorem finrank_hom_S_symm (A : E.C) (k : ι) :
    finrank ℂ (A ⟶ E.S k) = finrank ℂ (E.S k ⟶ A) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp A
  rw [E.toFusionRealization.finrank_hom_eq_multiplicity A m e k,
    E.toFusionRealization.multiplicity_eq_finrank A m e k]

theorem finrank_S_leftDual (A : E.C) (j : ι) :
    finrank ℂ (E.S j ⟶ ᘁA) = finrank ℂ (E.S (R.dual j) ⟶ A) := by
  rw [← (E.homLeftDualEquiv A (E.S j)).finrank_eq, (E.homRightDualEquiv A (E.S j)).finrank_eq,
    ← (Linear.homCongr ℂ (Iso.refl A) (E.dual_iso j).some).finrank_eq, E.finrank_hom_S_symm]

theorem psiV_leftDual (ψ : ι → ℂ) (A : E.C) :
    E.psiV ψ (ᘁA) = E.psiV (fun i => ψ (R.dual i)) A := by
  simp only [psiV, E.finrank_S_leftDual]
  exact Fintype.sum_equiv R.dualPerm _ _ (fun i => by
    rw [FusionRingData.dualPerm_apply, R.dual_dual])

theorem unit_char_eq_one (ψ : ι → ℂ) (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k)
    (hf : ∑ i, ψ i * ψ (R.dual i) ≠ 0) : ψ R.unit = 1 := by
  have h1 : ∀ j, (ψ R.unit - 1) * ψ j = 0 := by
    intro j
    have := hψ R.unit j
    simp only [R.unit_left] at this
    rw [sub_mul, this]
    simp
  by_contra hne
  apply hf
  refine Finset.sum_eq_zero fun i _ => ?_
  have := (mul_eq_zero.mp (h1 i)).resolve_left (sub_ne_zero.mpr hne)
  rw [this, zero_mul]

theorem psiV_unit (ψ : ι → ℂ) (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k)
    (hf : ∑ i, ψ i * ψ (R.dual i) ≠ 0) : E.psiV ψ (𝟙_ E.C) = 1 := by
  rw [← E.psiV_iso ψ E.unit_iso.some, E.psiV_S, unit_char_eq_one ψ hψ hf]

/-- `ψ(F I V) = f_ψ ψ(V)`. -/
theorem psiV_ind (ψ : ι → ℂ) (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k) (V : E.C) :
    E.psiV ψ (E.ind.obj V).1 = (∑ i, ψ i * ψ (R.dual i)) * E.psiV ψ V := by
  change E.psiV ψ (E.Rb V) = _
  rw [E.psiV_iso ψ (E.Rb_iso V).some, psiV_biproduct, Finset.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [E.psiV_tensor ψ hψ, E.psiV_tensor ψ hψ, psiV_rightDual, psiV_S]
  ring

variable {n : ℕ} {Zs : Fin n → Center E.C}

theorem psiV_additive (ψ : ι → ℂ) (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    E.psiV ψ T.1 = ∑ m, (finrank ℂ (T ⟶ Zs m) : ℂ) * E.psiV ψ (Zs m).1 := by
  simp only [psiV, E.finrank_S_additive hsimple hirr hcomplete T, Nat.cast_sum, Nat.cast_mul,
    Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun m _ => Finset.sum_congr rfl fun i _ => ?_
  ring

/-- **The codegree identity** `∑_Z ψ(F ᘁZ) ψ(F Z) = f_ψ²`. -/
theorem sum_psiV_dual (ψ : ι → ℂ) (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k)
    (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    ∑ l, E.psiV ψ (ᘁ(Zs l)).1 * E.psiV ψ (Zs l).1 = (∑ i, ψ i * ψ (R.dual i)) ^ 2 := by
  set ψ' : ι → ℂ := fun i => ψ (R.dual i) with hψ'
  have hψ'c : ∀ i j, ψ' i * ψ' j = ∑ k, (R.N i j k : ℂ) * ψ' k := R.char_comp_dual ψ hψ
  have hf' : ∑ i, ψ' i * ψ' (R.dual i) = ∑ i, ψ i * ψ (R.dual i) := R.codeg_comp_dual ψ
  have h1 : ∀ l, E.psiV ψ (ᘁ(Zs l)).1 = E.psiV ψ' (Zs l).1 := fun l => E.psiV_leftDual ψ _
  simp only [h1]
  calc ∑ l, E.psiV ψ' (Zs l).1 * E.psiV ψ (Zs l).1
      = ∑ i, ψ i * ∑ l, (finrank ℂ (E.ind.obj (E.S i) ⟶ Zs l) : ℂ) * E.psiV ψ' (Zs l).1 := by
        simp only [psiV, finrank_ind_hom, Finset.mul_sum, Finset.sum_mul]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun l _ => Finset.sum_congr rfl fun i _ => ?_
        exact Finset.sum_congr rfl fun _ _ => by ring
    _ = ∑ i, ψ i * E.psiV ψ' (E.ind.obj (E.S i)).1 := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [E.psiV_additive ψ' hsimple hirr hcomplete (E.ind.obj (E.S i))]
    _ = ∑ i, ψ i * ((∑ i, ψ i * ψ (R.dual i)) * ψ (R.dual i)) := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [E.psiV_ind ψ' hψ'c, hf', psiV_S]
    _ = _ := by
        rw [sq, Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        ring

theorem dZ_eq_psiV (T : Center E.C) : E.dZ T = E.psiV E.dimS T.1 := by
  rw [dZ, sc_dimR_eq_sum, psiV]
  exact Finset.sum_congr rfl fun i _ => mul_comm _ _

/-- **Ostrik's summand of a character**: a simple object of the centre with unit multiplicity
one, whose monodromy scalars are `ψ ∘ F`, and with `dim Z · f_ψ = dim C`. -/
theorem exists_char_summand (ψ : ι → ℂ) (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k)
    (hf : ∑ i, ψ i * ψ (R.dual i) ≠ 0) (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    ∃ k : Fin n, finrank ℂ (E.S R.unit ⟶ (Zs k).1) = 1 ∧
      E.dZ (Zs k) * (∑ i, ψ i * ψ (R.dual i)) = ∑ i, E.dimS i ^ 2 := by
  have hfd := E.centre_hom_finiteDimensional
  set f := ∑ i, ψ i * ψ (R.dual i) with hfdef
  set D := ∑ i, E.dimS i ^ 2 with hDdef
  have hD0 : D ≠ 0 := E.globalDim_ne_zero'
  have hψI : E.psiV ψ (E.ind.obj (𝟙_ E.C)).1 = f := by
    rw [E.psiV_ind ψ hψ, E.psiV_unit ψ hψ hf, mul_one]
  have hψadd := E.psiV_additive ψ hsimple hirr hcomplete
  obtain ⟨k, hk⟩ := CharRow.exists_row (Matrix.of fun k l => E.om (Zs k) (Zs l))
    (E.om_det_ne_zero hsimple hirr hcomplete)
    (fun a b m => (finrank ℂ (Zs a ⊗ Zs b ⟶ Zs m) : ℂ))
    (fun k a b => by
      simp only [Matrix.of_apply]
      rw [← E.om_tensor _ _ _ (hsimple k), E.om_additive hsimple hirr hcomplete _ _ (hsimple k)])
    (fun a => E.psiV ψ (Zs a).1)
    (fun a b => by
      rw [← hψadd (Zs a ⊗ Zs b)]
      exact (E.psiV_tensor ψ hψ (Zs a).1 (Zs b).1).symm)
    (by
      by_contra hall
      push Not at hall
      apply hf
      rw [← hψI, hψadd]
      simp [hall])
  simp only [Matrix.of_apply] at hk
  have hkT : ∀ T, E.om (Zs k) T = E.psiV ψ T.1 := by
    intro T
    rw [E.om_additive hsimple hirr hcomplete _ _ (hsimple k), hψadd T]
    simp only [hk]
  set dk := E.dZ (Zs k) with hdk
  have hsk : ∀ T, E.sE (Zs k) T = E.psiV ψ T.1 * dk := by
    intro T
    rw [E.sE_eq_om _ _ (hsimple k), hkT]
  have hSk := E.sum_sE_dual_sE hsimple hirr hcomplete k
  have hSk' : dk ^ 2 * ∑ l, E.psiV ψ (ᘁ(Zs l)).1 * E.psiV ψ (Zs l).1 = D ^ 2 := by
    rw [← hSk, Finset.mul_sum]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [hsk, E.sE_symm (Zs l), hsk]
    ring
  rw [E.sum_psiV_dual ψ hψ hsimple hirr hcomplete] at hSk'
  have hI := E.sE_ind_unit (Zs k)
  rw [hsk, hψI, ← hDdef] at hI
  set m := finrank ℂ (E.S R.unit ⟶ (Zs k).1) with hm
  have hm2 : (m : ℂ) ^ 2 = 1 := by
    have : D ^ 2 * (m : ℂ) ^ 2 = D ^ 2 := by
      linear_combination (-(f * dk + D * (m : ℂ))) * hI + hSk'
    exact (mul_eq_left₀ (pow_ne_zero 2 hD0)).mp this
  have hm1 : m = 1 := by
    have : (m : ℂ) = 1 := by
      have h3 : ((m : ℂ) - 1) * ((m : ℂ) + 1) = 0 := by linear_combination hm2
      rcases mul_eq_zero.mp h3 with h4 | h4
      · linear_combination h4
      · exfalso
        have : (m : ℂ) + 1 ≠ 0 := by exact_mod_cast Nat.succ_ne_zero m
        exact this h4
    exact_mod_cast this
  refine ⟨k, hm1, ?_⟩
  rw [hm1, Nat.cast_one, mul_one] at hI
  rw [← hI]; ring

/-- **Ostrik**: `dim C / f_ψ` is a nonnegative integer combination of the simple dimensions. -/
theorem exists_codegree (ψ : ι → ℂ)
    (hψ : ∀ i j, ψ i * ψ j = ∑ k, (R.N i j k : ℂ) * ψ k)
    (hf : ∑ i, ψ i * ψ (R.dual i) ≠ 0) :
    ∃ m : ι → ℕ, (∑ i, (m i : ℂ) * E.dimS i) * (∑ i, ψ i * ψ (R.dual i)) =
      ∑ i, E.dimS i ^ 2 := by
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  obtain ⟨k, -, hk⟩ := E.exists_char_summand ψ hψ hf hsimple hirr hcomplete
  refine ⟨fun i => finrank ℂ (E.S i ⟶ (Zs k).1), ?_⟩
  rw [← hk, E.dZ_eq_psiV, psiV]

end SphericalRealization

end AutoTQFT
