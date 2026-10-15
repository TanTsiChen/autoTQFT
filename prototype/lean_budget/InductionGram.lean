import CentreDataEvenShare

/-!
# The induction Gram matrix (route eq. (1), categorical part)

For a complete irredundant list `Zs` of simple objects of the Drinfeld centre of a spherical
fusion realization, write `u_{Z,c} = [F Z : S_c] = dim Hom(S_c, F Z)`. Then

  `∑_Z u_{Z,c} u_{Z,e} = [F I(S_c) : S_e] = ∑_i ∑_m N_{c i}^m N_{i* m}^e`.

* `finrank_S_tensor`: `[A ⊗ B : l] = ∑_{i,j} [A : i] [B : j] N_{ij}^l`.
* `finrank_S_forget_ind`: `[F I(V) : e] = ∑_i [(S_i)ᘁ ⊗ V ⊗ S_i : e]` and, for `V = S_c`,
  `[F I(S_c) : e] = ∑_i ∑_m N_{c i}^m N_{i* m}^e` (uses `forget_induction_obj`).
* `finrank_induction_hom`: `dim Hom(I V, Z) = dim Hom(V, F Z)` (the adjunction `I ⊣ F`).
* `gram_list`: the Gram identity.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module LinDecomp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- `[A ⊗ B : S_l] = ∑_{i,j} [A : S_i] [B : S_j] N_{ij}^l`. -/
theorem finrank_S_tensor (A B : E.C) (l : ι) :
    finrank ℂ (E.S l ⟶ A ⊗ B) =
      ∑ i, ∑ j, finrank ℂ (E.S i ⟶ A) * finrank ℂ (E.S j ⟶ B) * R.N i j l := by
  rw [finrank_dec (E.decTensor A B) (E.S l)]
  change ∑ pq : (Σ i, Fin (E.famM A i)) × (Σ i, Fin (E.famM B i)),
      finrank ℂ (E.S l ⟶ E.S pq.1.1 ⊗ E.S pq.2.1) = _
  simp only [← E.mult, Fintype.sum_prod_type, Fintype.sum_sigma, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, smul_eq_mul, E.finrank_S_fam]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  ring

/-- `[S_i : S_j] = δ_{ij}`, in the form used below. -/
theorem finrank_S_S (i j : ι) : finrank ℂ (E.S i ⟶ E.S j) = if i = j then 1 else 0 :=
  E.toFusionRealization.finrank_hom i j

/-- `[(S_i)ᘁ : S_a] = δ_{a, i*}`. -/
theorem finrank_S_rightDual (a i : ι) :
    finrank ℂ (E.S a ⟶ (E.S i)ᘁ) = if a = R.dual i then 1 else 0 := by
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S a)) (E.dual_iso i).some).finrank_eq, E.finrank_S_S]

/-- `[(S_i)ᘁ ⊗ S_c ⊗ S_i : S_e] = ∑_m N_{c i}^m N_{i* m}^e`. -/
theorem finrank_S_conj (i c e : ι) :
    finrank ℂ (E.S e ⟶ (E.S i)ᘁ ⊗ E.S c ⊗ E.S i) =
      ∑ m, R.N c i m * R.N (R.dual i) m e := by
  rw [E.finrank_S_tensor]
  simp only [E.finrank_S_rightDual, ← E.mult, ite_mul, one_mul, zero_mul]
  rw [Finset.sum_comm]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]

/-- `[F I(V) : S_e] = ∑_i [(S_i)ᘁ ⊗ V ⊗ S_i : S_e]` (from `forget_induction_obj`). -/
theorem finrank_S_forget_ind (V : E.C) (e : ι) :
    finrank ℂ (E.S e ⟶ (Center.forget E.C).obj (E.induction.obj V)) =
      ∑ i, finrank ℂ (E.S e ⟶ (E.S i)ᘁ ⊗ V ⊗ E.S i) := by
  rw [(Linear.homCongr ℂ (Iso.refl (E.S e)) (E.forget_induction_obj V).some).finrank_eq,
    (homBiproductLinearEquiv (E.S e) (fun i : ι => (E.S i)ᘁ ⊗ V ⊗ E.S i)).finrank_eq,
    Module.finrank_pi_fintype]

/-- **`[F I(S_c) : S_e] = ∑_i ∑_m N_{c i}^m N_{i* m}^e`.** -/
theorem finrank_S_forget_ind_S (c e : ι) :
    finrank ℂ (E.S e ⟶ (Center.forget E.C).obj (E.induction.obj (E.S c))) =
      ∑ i, ∑ m, R.N c i m * R.N (R.dual i) m e := by
  rw [E.finrank_S_forget_ind]
  exact Finset.sum_congr rfl fun i _ => E.finrank_S_conj i c e

/-- The adjunction `I ⊣ F` as a linear equivalence `Hom(I V, Z) ≃ Hom(V, F Z)`. -/
def indHomLinearEquiv (V : E.C) (Z : Center E.C) : (E.ind.obj V ⟶ Z) ≃ₗ[ℂ] (V ⟶ Z.1) :=
  LinearEquiv.ofBijective (E.PhiL V Z) ⟨E.PhiL_injective V Z, E.PhiL_surjective V Z⟩

/-- `dim Hom(I V, Z) = dim Hom(V, F Z)`. -/
theorem finrank_induction_hom (V : E.C) (Z : Center E.C) :
    finrank ℂ (E.induction.obj V ⟶ Z) = finrank ℂ (V ⟶ Z.1) :=
  (E.indHomLinearEquiv V Z).finrank_eq

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- **The induction Gram identity.** For a complete irredundant list of simples of the centre,
`∑_Z [F Z : c] [F Z : e] = [F I(S_c) : S_e] = ∑_i ∑_m N_{c i}^m N_{i* m}^e`. -/
theorem gram_list (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (c e : ι) :
    ∑ z, finrank ℂ (E.S c ⟶ (Zs z).1) * finrank ℂ (E.S e ⟶ (Zs z).1) =
      ∑ i, ∑ m, R.N c i m * R.N (R.dual i) m e := by
  rw [← E.finrank_S_forget_ind_S c e]
  change _ = finrank ℂ (E.S e ⟶ (E.induction.obj (E.S c)).1)
  rw [E.finrank_S_additive hsimple hirr hcomplete (E.induction.obj (E.S c)) e]
  refine Finset.sum_congr rfl fun z _ => ?_
  rw [E.finrank_induction_hom]

end SphericalRealization

end AutoTQFT
