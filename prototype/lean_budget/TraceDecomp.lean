import InductionGram

/-!
# The trace of an endomorphism through Hom-spaces from the simples

For an endomorphism `f : A ⟶ A` in a spherical fusion realization,

  `tr(f) = ∑_i dim(S_i) · Tr(g ↦ g ≫ f on Hom(S_i, A))`   (`sc_trR_eq_sum`).

Also `scS`: the scalar of an endomorphism of a labelled simple, as a linear functional.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

theorem id_S_ne_zero (i : ι) : 𝟙 (E.S i) ≠ 0 := id_nonzero (E.S i)

/-- The scalar of an endomorphism of a labelled simple. -/
def scS (i : ι) : (E.S i ⟶ E.S i) →ₗ[ℂ] ℂ where
  toFun g := (endomorphism_simple_eq_smul_id ℂ g).choose
  map_add' g g' := by
    have h1 := (endomorphism_simple_eq_smul_id ℂ g).choose_spec
    have h2 := (endomorphism_simple_eq_smul_id ℂ g').choose_spec
    have h3 := (endomorphism_simple_eq_smul_id ℂ (g + g')).choose_spec
    have : ((endomorphism_simple_eq_smul_id ℂ (g + g')).choose -
        ((endomorphism_simple_eq_smul_id ℂ g).choose +
          (endomorphism_simple_eq_smul_id ℂ g').choose)) • 𝟙 (E.S i) = 0 := by
      rw [sub_smul, add_smul, h1, h2, h3, sub_self]
    exact sub_eq_zero.mp ((smul_eq_zero.mp this).resolve_right (E.id_S_ne_zero i))
  map_smul' z g := by
    have h1 := (endomorphism_simple_eq_smul_id ℂ g).choose_spec
    have h3 := (endomorphism_simple_eq_smul_id ℂ (z • g)).choose_spec
    have : ((endomorphism_simple_eq_smul_id ℂ (z • g)).choose -
        z * (endomorphism_simple_eq_smul_id ℂ g).choose) • 𝟙 (E.S i) = 0 := by
      rw [sub_smul, mul_smul, h1, h3, sub_self]
    exact sub_eq_zero.mp ((smul_eq_zero.mp this).resolve_right (E.id_S_ne_zero i))

theorem scS_smul_id (i : ι) (g : E.S i ⟶ E.S i) : E.scS i g • 𝟙 (E.S i) = g :=
  (endomorphism_simple_eq_smul_id ℂ g).choose_spec

theorem scS_eq_iff (i : ι) (g : E.S i ⟶ E.S i) (z : ℂ) : E.scS i g = z ↔ g = z • 𝟙 _ := by
  constructor
  · rintro rfl; exact (E.scS_smul_id i g).symm
  · intro h
    have : (E.scS i g - z) • 𝟙 (E.S i) = 0 := by rw [sub_smul, E.scS_smul_id, h, sub_self]
    exact sub_eq_zero.mp ((smul_eq_zero.mp this).resolve_right (E.id_S_ne_zero i))

/-- `tr(g) = scS(g) · dim S_i` for an endomorphism of a labelled simple. -/
theorem sc_trR_S (i : ι) (g : E.S i ⟶ E.S i) :
    E.toFusionRealization.sc (trR g) = E.scS i g * E.dimS i := by
  conv_lhs => rw [← E.scS_smul_id i g]
  rw [trR_smul, FusionRealization.sc_smul]
  rfl

theorem trR_sum {A : E.C} {J : Type*} (s : Finset J) (f : J → (A ⟶ A)) :
    trR (∑ j ∈ s, f j) = ∑ j ∈ s, trR (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [trR]
  | @insert a s ha ih => rw [Finset.sum_insert ha, trR_add, ih, Finset.sum_insert ha]

/-- **The trace through the Hom-spaces from the simples.** -/
theorem sc_trR_eq_sum (A : E.C) (f : A ⟶ A) :
    E.toFusionRealization.sc (trR f) =
      ∑ i, E.dimS i * LinearMap.trace ℂ (E.S i ⟶ A) (Linear.rightComp ℂ (E.S i) f) := by
  -- the trace as a sum over the summands of the chosen decomposition
  have h1 : trR f = ∑ p, trR (E.fι A p ≫ f ≫ E.fp A p) := by
    have : f = ∑ p, f ≫ E.fp A p ≫ E.fι A p := by
      rw [← Preadditive.comp_sum, E.f_total, Category.comp_id]
    conv_lhs => rw [this]
    rw [trR_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [← Category.assoc, trR_comp]
  rw [h1, FusionRealization.sc_sum, Fintype.sum_sigma]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp only [E.sc_trR_S]
  rw [← Finset.sum_mul, mul_comm]
  congr 1
  -- the trace of postcomposition through the frame `fι A ⟨i, j⟩`
  have hframe : ∀ g : E.S i ⟶ A, ∑ j : Fin (E.famM A i),
      E.scS i (g ≫ E.fp A ⟨i, j⟩) • E.fι A ⟨i, j⟩ = g := by
    intro g
    have hg : g = ∑ p, (g ≫ E.fp A p) ≫ E.fι A p := by
      simp only [Category.assoc]
      rw [← Preadditive.comp_sum, E.f_total, Category.comp_id]
    conv_rhs => rw [hg]
    rw [Fintype.sum_sigma, Finset.sum_eq_single i]
    · refine Finset.sum_congr rfl fun j _ => ?_
      rw [← E.scS_smul_id i (g ≫ E.fp A ⟨i, j⟩), Linear.smul_comp, Category.id_comp,
        E.scS_smul_id]
    · intro i' _ hi'
      refine Finset.sum_eq_zero fun j _ => ?_
      rw [E.hom_S_eq_zero (Ne.symm hi') (g ≫ E.fp A ⟨i', j⟩), zero_comp]
    · simp
  rw [trace_eq_sum_frame (fun j : Fin (E.famM A i) => E.fι A ⟨i, j⟩)
    (fun j => E.scS i ∘ₗ Linear.rightComp ℂ (E.S i) (E.fp A ⟨i, j⟩)) hframe]
  refine Finset.sum_congr rfl fun j _ => ?_
  simp [Category.assoc]

end SphericalRealization

end AutoTQFT
