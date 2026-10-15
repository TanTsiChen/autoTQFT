import CentreVafa
import FPDimExists

/-!
# Vafa's theorem for the centre

Nonvanishing of the twist scalars, positive multiplicative weights (Frobenius–Perron
dimensions of the underlying objects) and the lantern relations feed the arithmetic
`VafaAbstract.vafa_abstract`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module LinDecomp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

theorem centre_id_f_ne_zero (Z : Center E.C) (hZ : Simple Z) : 𝟙 Z.1 ≠ 0 := by
  intro h
  apply id_nonzero Z
  ext
  rw [Center.id_f, h]
  rfl

/-- The twist scalar of a simple object of the centre is nonzero. -/
theorem twist_scalar_ne_zero (Z : Center E.C) (hZ : Simple Z) (c : ℂ)
    (hc : twistMor Z = c • 𝟙 Z.1) : c ≠ 0 := by
  intro h0
  have h1 := twistCentre_natural E (coevCentre Z)
  have hu : twistCentre (𝟙_ (Center E.C)) = 𝟙 _ := by
    ext
    rw [twistCentre_f', twistMor_unit]
    rfl
  have ht : twistCentre (Z ⊗ Center.rightDualObj Z.2) = 0 := by
    rw [twistCentre_tensor, E.twistCentre_scalar _ _ hc, h0, zero_smul,
      MonoidalCategory.tensorHom_def, MonoidalPreadditive.zero_whiskerRight, zero_comp,
      zero_comp]
  rw [ht, comp_zero, hu, Category.id_comp] at h1
  have hη : η_ Z.1 Z.1ᘁ = 0 := by
    have := congrArg Center.Hom.f h1
    exact this.symm
  have hz := ExactPairing.evaluation_coevaluation Z.1 Z.1ᘁ
  rw [hη, MonoidalPreadditive.zero_whiskerRight, zero_comp] at hz
  apply E.centre_id_f_ne_zero Z hZ
  have := congrArg (fun k => (λ_ Z.1).inv ≫ k ≫ (ρ_ Z.1).hom) hz
  simpa using this.symm

/-- Frobenius–Perron weight of an object: `∑ₗ FPdim(Sₗ) · [X : Sₗ]`. -/
def fpw (X : E.C) : ℝ := ∑ l, R.fpDim.d l * (finrank ℂ (E.S l ⟶ X) : ℝ)

theorem fι_fp (X : E.C) (p : Σ i, Fin (E.famM X i)) : E.fι X p ≫ E.fp X p = 𝟙 _ := by
  simp [fι, fp]

theorem fι_fp_ne (X : E.C) {p p' : Σ i, Fin (E.famM X i)} (h : p ≠ p') :
    E.fι X p' ≫ E.fp X p = 0 := by
  simp [fι, fp, biproduct.ι_π_ne _ (Ne.symm h)]

/-- The chosen decomposition of an object into labelled simples. -/
def decC (X : E.C) : Dec X where
  J := Σ i, Fin (E.famM X i)
  obj p := E.S p.1
  p := E.fp X
  q := E.fι X
  qp := E.fι_fp X
  qp0 _ _ h := E.fι_fp_ne X h
  tot := E.f_total X

/-- The product decomposition of a tensor product. -/
def decTensor (X Y : E.C) : Dec (X ⊗ Y) where
  J := (Σ i, Fin (E.famM X i)) × (Σ i, Fin (E.famM Y i))
  obj pq := E.S pq.1.1 ⊗ E.S pq.2.1
  p pq := E.fp X pq.1 ⊗ₘ E.fp Y pq.2
  q pq := E.fι X pq.1 ⊗ₘ E.fι Y pq.2
  qp pq := by
    rw [tensorHom_comp_tensorHom, fι_fp, fι_fp, id_tensorHom_id]
  qp0 x y h := by
    rw [tensorHom_comp_tensorHom]
    by_cases h1 : x.1 = y.1
    · have h2 : x.2 ≠ y.2 := fun h2 => h (Prod.ext h1 h2)
      rw [E.fι_fp_ne Y h2, MonoidalPreadditive.tensor_zero]
    · rw [E.fι_fp_ne X h1, MonoidalPreadditive.zero_tensor]
  tot := by
    rw [Fintype.sum_prod_type]
    simp only [tensorHom_comp_tensorHom]
    simp only [← tensor_sum, ← sum_tensor, f_total, id_tensorHom_id]

theorem finrank_S_fam (X : E.C) (l : ι) : finrank ℂ (E.S l ⟶ X) = E.famM X l :=
  E.toFusionRealization.multiplicity_eq_finrank X (E.famM X) (E.famE X) l

theorem fpw_eq_sum (X : E.C) : E.fpw X = ∑ p : Σ i, Fin (E.famM X i), R.fpDim.d p.1 := by
  rw [fpw, Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun l _ => ?_
  rw [finrank_S_fam]
  simp [mul_comm]

theorem fpw_pos (X : E.C) (hX : 𝟙 X ≠ 0) : 0 < E.fpw X := by
  rw [fpw_eq_sum]
  have hne : Nonempty (Σ i, Fin (E.famM X i)) := by
    by_contra h
    rw [not_nonempty_iff] at h
    apply hX
    rw [← E.f_total X]
    simp
  exact Finset.sum_pos (fun p _ => R.fpDim.pos p.1) Finset.univ_nonempty

theorem fpw_tensor (X Y : E.C) : E.fpw (X ⊗ Y) = E.fpw X * E.fpw Y := by
  have hfr : ∀ l, finrank ℂ (E.S l ⟶ X ⊗ Y) =
      ∑ pq : (Σ i, Fin (E.famM X i)) × (Σ i, Fin (E.famM Y i)), R.N pq.1.1 pq.2.1 l := by
    intro l
    rw [finrank_dec (E.decTensor X Y) (E.S l)]
    refine Finset.sum_congr rfl fun pq _ => ?_
    exact (E.mult _ _ _).symm
  rw [E.fpw_eq_sum X, E.fpw_eq_sum Y, Finset.sum_mul_sum, ← Finset.sum_product', fpw]
  simp only [hfr, Nat.cast_sum, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun pq _ => ?_
  rw [R.fpDim.mul]
  refine Finset.sum_congr rfl fun l _ => ?_
  ring

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- The underlying decomposition in `C` of a decomposition in the centre. -/
def ZDec.forgetDec {T : Center E.C} (d : ZDec E Zs T) : Dec T.1 where
  J := Fin d.N
  obj a := (Zs (d.κ a)).1
  p a := (d.p a).f
  q a := (d.q a).f
  qp a := by rw [← Center.comp_f, d.qp, Center.id_f]
  qp0 a b h := by rw [← Center.comp_f, d.qp0 a b h]; exact (Center.forget E.C).map_zero _ _
  tot := by
    simp only [← Center.comp_f]
    rw [← centre_sum_f, d.tot, Center.id_f]

theorem sum_regroup {N : ℕ} (κ : Fin N → Fin n) (g : Fin n → ℝ) :
    ∑ a, g (κ a) = ∑ m, ((∑ a, if κ a = m then 1 else 0 : ℕ) : ℝ) * g m := by
  simp only [Nat.cast_sum, Nat.cast_ite, Nat.cast_one, Nat.cast_zero, Finset.sum_mul, ite_mul,
    one_mul, zero_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.sum_ite_eq]
  simp

theorem fpw_zdec (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    {T : Center E.C} (d : ZDec E Zs T) :
    E.fpw T.1 = ∑ m, (finrank ℂ (Zs m ⟶ T) : ℝ) * E.fpw (Zs m).1 := by
  have h1 : E.fpw T.1 = ∑ a, E.fpw (Zs (d.κ a)).1 := by
    simp only [fpw]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [finrank_dec d.forgetDec (E.S l), Nat.cast_sum, Finset.mul_sum]
    rfl
  rw [h1, sum_regroup d.κ (fun m => E.fpw (Zs m).1)]
  refine Finset.sum_congr rfl fun m _ => ?_
  rw [zdec_count E hsimple hirr d]

/-- The lantern relation in the form used by the arithmetic argument. -/
theorem lantern (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (hθ0 : ∀ k, θ k ≠ 0) (i s W : Fin n) :
    (∏ m, θ m ^ (2 * (finrank ℂ (Zs m ⟶ Zs i ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs m ⊗ Zs s)) +
        finrank ℂ (Zs m ⟶ Zs s ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs i ⊗ Zs m))) =
      (θ W * θ i * θ s ^ 2) ^ (∑ m, finrank ℂ (Zs m ⟶ Zs i ⊗ Zs s) *
        finrank ℂ (Zs W ⟶ Zs m ⊗ Zs s)) := by
  have hL := E.lantern_general hsimple hirr hcomplete hθ (Zs i) (Zs s) (Zs s) (Zs W)
    (θ i) (θ s) (θ s) (θ W) (hθ i) (hθ s) (hθ s) (hθ W)
  obtain ⟨d1⟩ := E.exists_zdec hcomplete (Zs i ⊗ Zs s)
  rw [E.finrank_whiskerRight hsimple hirr d1] at hL
  set D := ∑ m, finrank ℂ (Zs m ⟶ Zs i ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs m ⊗ Zs s)
  have e : (∏ m, θ m ^ (2 * (finrank ℂ (Zs m ⟶ Zs i ⊗ Zs s) *
      finrank ℂ (Zs W ⟶ Zs m ⊗ Zs s)) +
        finrank ℂ (Zs m ⟶ Zs s ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs i ⊗ Zs m))) =
      (∏ m, θ m ^ (finrank ℂ (Zs m ⟶ Zs i ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs m ⊗ Zs s))) *
      ((∏ m, θ m ^ (finrank ℂ (Zs m ⟶ Zs i ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs m ⊗ Zs s))) *
      (∏ m, θ m ^ (finrank ℂ (Zs m ⟶ Zs s ⊗ Zs s) * finrank ℂ (Zs W ⟶ Zs i ⊗ Zs m)))) := by
    rw [← Finset.prod_mul_distrib, ← Finset.prod_mul_distrib]
    refine Finset.prod_congr rfl fun m _ => ?_
    rw [← pow_add, ← pow_add]
    congr 1
    ring
  rw [e]
  apply mul_left_cancel₀ (pow_ne_zero D (hθ0 s))
  rw [← hL]
  ring

/-- **Vafa's theorem** for the centre. -/
theorem twist_root_of_unity' (Z : Center E.C) (hZ : Simple Z) (c : ℂ)
    (hc : twistMor Z = c • 𝟙 Z.1) : ∃ M : ℕ, M ≠ 0 ∧ c ^ M = 1 := by
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  choose θ hθ using fun k => E.twistMor_scalar (Zs k) (hsimple k)
  have hθ0 : ∀ a, θ a ≠ 0 := fun a => E.twist_scalar_ne_zero _ (hsimple a) _ (hθ a)
  let N : Fin n → Fin n → Fin n → ℕ := fun a b c => finrank ℂ (Zs c ⟶ Zs a ⊗ Zs b)
  let w : Fin n → ℝ := fun a => E.fpw (Zs a).1
  have hw : ∀ a, 0 < w a := fun a => E.fpw_pos _ (E.centre_id_f_ne_zero _ (hsimple a))
  have hmul : ∀ a b, w a * w b = ∑ c, (N a b c : ℝ) * w c := by
    intro a b
    obtain ⟨d⟩ := E.exists_zdec hcomplete (Zs a ⊗ Zs b)
    have h := E.fpw_zdec hsimple hirr d
    change E.fpw ((Zs a).1 ⊗ (Zs b).1) = _ at h
    rw [fpw_tensor] at h
    exact h
  obtain ⟨k, ⟨u⟩⟩ := hcomplete Z hZ
  have hck : c = θ k := by
    have h1 := twistMor_natural u.hom
    rw [hθ k, hc, Linear.comp_smul, Category.comp_id, Linear.smul_comp, Category.id_comp]
      at h1
    have hne : u.hom.f ≠ 0 := by
      intro h0
      apply E.centre_id_f_ne_zero Z hZ
      rw [← Center.id_f, ← u.hom_inv_id, Center.comp_f, h0, zero_comp]
    have h2 : (θ k - c) • u.hom.f = 0 := by rw [sub_smul, h1, sub_self]
    rcases smul_eq_zero.mp h2 with h3 | h3
    · exact (sub_eq_zero.mp h3).symm
    · exact absurd h3 hne
  obtain ⟨M, hM, h⟩ := _root_.vafa_abstract N w hw hmul θ hθ0
    (fun i s W => E.lantern hsimple hirr hcomplete hθ hθ0 i s W) k
  exact ⟨M, hM, hck ▸ h⟩

end SphericalRealization

end AutoTQFT
