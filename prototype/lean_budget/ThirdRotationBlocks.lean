import ThirdRotationGeneral

/-!
# Canonical blocks of the third-rotation data and the `N ≡ 1 (mod 3)` constraints

For `D : ThirdRot.GenData W G` the defects `A(g) = v₂(g) v₁(g) v₀(g)` commute pairwise
(`A_comm`) and are semisimple, so `W` is the internal direct sum of the **joint eigenspaces**
`blk χ = {x | A(g) x = χ(g) x for all g}` (`blk_isInternal`, `A_apply_of_mem_blk`); only finitely
many are non-zero (`blk_finite`). Each block is invariant under `v₀`, `v₁`, `w`
(`mapsTo_blk_v0`, `mapsTo_blk_v1`, `mapsTo_blk_w`); on it every `A(g)` is the scalar `χ(g)`, i.e. the
block is a *character branch* (Izumi's `A(g) = a(g) χ_r(g)`), and the all-branch trace theorem
applies blockwise (`trace_form_blk`).

**`N ≡ 1 (mod 3)` constraints.**
* `blocks_of_one_full`: if `|G| · tr w = dim W` then **every block** has `|G| · tr(w|blk) = dim blk`
  (all its phase multiplicity sits at the phase `1`: "every block trace is `1`").
* `blocks_of_one_zero`: if `tr w = 0` then the phase multiplicities `p_χ(j)` of the blocks
  (uniquely determined by `tr(w|blk χ) = ∑_j p_χ(j) ω^j`, `|G| ∑_j p_χ(j) = dim blk χ`) have
  equal totals over the three phases.
-/

universe u v

namespace AutoTQFT

namespace ThirdRot

open Module Finset

namespace GenData

variable {W : Type u} [AddCommGroup W] [Module ℂ W] {G : Type v} [AddCommGroup G]
  (D : GenData W G)

/-- The joint (generalized) eigenspace of the defects `A(g)` with eigenvalues `χ(g)`. -/
def blk (χ : G → ℂ) : Submodule ℂ W := ⨅ g, (D.A g).maxGenEigenspace (χ g)

theorem A_comm [Nontrivial W] (g h : G) : Commute (D.A g) (D.A h) := by
  show D.A g * D.A h = D.A h * D.A g
  rw [D.A_mul, D.A_mul, D.β_symm, add_comm]

/-- `A(g)` commutes with `A(h)`, `v₀(h)`, `v₁(h)` and `w` (trivially so if `W = 0`). -/
theorem A_comm' (g h : G) : Commute (D.A g) (D.A h) := by
  rcases subsingleton_or_nontrivial W with _ | _
  · exact Subsingleton.elim _ _
  · exact D.A_comm g h

theorem A_v0' (g h : G) : Commute (D.A g) (D.v0 h) := by
  rcases subsingleton_or_nontrivial W with _ | _
  · exact Subsingleton.elim _ _
  · exact D.A_v0 g h

theorem A_v1' (g h : G) : Commute (D.A g) (D.v1 h) := by
  rcases subsingleton_or_nontrivial W with _ | _
  · exact Subsingleton.elim _ _
  · exact D.A_v1 g h

theorem A_w' (g : G) : Commute (D.A g) D.w := by
  rcases subsingleton_or_nontrivial W with _ | _
  · exact Subsingleton.elim _ _
  · exact D.A_w g

theorem mapsTo_blk (T : Module.End ℂ W) (hT : ∀ g, Commute (D.A g) T) (χ : G → ℂ) :
    Set.MapsTo T (D.blk χ) (D.blk χ) := by
  intro x hx
  simp only [SetLike.mem_coe, blk, Submodule.mem_iInf] at hx ⊢
  exact fun g => Module.End.mapsTo_maxGenEigenspace_of_comm (hT g) (χ g) (hx g)

theorem mapsTo_blk_v0 (h : G) (χ : G → ℂ) : Set.MapsTo (D.v0 h) (D.blk χ) (D.blk χ) :=
  D.mapsTo_blk _ (fun g => D.A_v0' g h) χ

theorem mapsTo_blk_v1 (h : G) (χ : G → ℂ) : Set.MapsTo (D.v1 h) (D.blk χ) (D.blk χ) :=
  D.mapsTo_blk _ (fun g => D.A_v1' g h) χ

theorem mapsTo_blk_w (χ : G → ℂ) : Set.MapsTo D.w (D.blk χ) (D.blk χ) :=
  D.mapsTo_blk _ (fun g => D.A_w' g) χ

theorem blk_iSupIndep : iSupIndep D.blk :=
  Module.End.independent_iInf_maxGenEigenspace_of_forall_mapsTo D.A
    (fun i j φ => Module.End.mapsTo_maxGenEigenspace_of_comm (D.A_comm' j i) φ)

/-- Only finitely many blocks are non-zero. -/
theorem blk_finite [FiniteDimensional ℂ W] : {χ | D.blk χ ≠ ⊥}.Finite :=
  WellFoundedGT.finite_ne_bot_of_iSupIndep D.blk_iSupIndep

/-- **`W` is the internal direct sum of the blocks.** -/
theorem blk_isInternal [FiniteDimensional ℂ W] [DecidableEq (G → ℂ)] :
    DirectSum.IsInternal D.blk :=
  DirectSum.isInternal_submodule_of_iSupIndep_of_iSup_eq_top D.blk_iSupIndep
    (Module.End.iSup_iInf_maxGenEigenspace_eq_top_of_iSup_maxGenEigenspace_eq_top_of_commute
      D.A (fun i j _ => D.A_comm' i j) (fun _ => Module.End.iSup_maxGenEigenspace_eq_top _))

/-- **On the block `χ` every defect `A(g)` is the scalar `χ(g)`.** -/
theorem A_apply_of_mem_blk [Nontrivial W] [Fintype G] {χ : G → ℂ} (g : G) {x : W}
    (hx : x ∈ D.blk χ) :
    D.A g x = χ g • x := by
  have hx' : x ∈ (D.A g).maxGenEigenspace (χ g) := (Submodule.mem_iInf _).mp hx g
  rw [(D.A_isSemisimple g).isFinitelySemisimple.maxGenEigenspace_eq_eigenspace] at hx'
  exact Module.End.mem_eigenspace_iff.mp hx'

/-- The restricted data on a block. -/
noncomputable def blkData (χ : G → ℂ) : GenData (D.blk χ) G :=
  D.restrict (D.blk χ) (fun h => D.mapsTo_blk_v0 h χ) (fun h => D.mapsTo_blk_v1 h χ)
    (D.mapsTo_blk_w χ)

variable [FiniteDimensional ℂ W] [Fintype G] [DecidableEq G]

/-- The all-branch trace theorem on each block. -/
theorem trace_form_blk (h3 : ¬ 3 ∣ Fintype.card G) {ω : ℂ} (hω : IsPrimitiveRoot ω 3)
    (χ : G → ℂ) :
    TraceForm (Fintype.card G) ω (finrank ℂ (D.blk χ))
      (LinearMap.trace ℂ (D.blk χ) (D.w.restrict (D.mapsTo_blk_w χ))) :=
  (D.blkData χ).trace_form h3 hω

omit [DecidableEq G] in
/-- The trace of `w` is the sum of its block traces. -/
theorem trace_w_eq_sum_blk :
    LinearMap.trace ℂ W D.w = ∑ χ ∈ D.blk_finite.toFinset,
      LinearMap.trace ℂ (D.blk χ) (D.w.restrict (D.mapsTo_blk_w χ)) :=
  LinearMap.trace_eq_sum_trace_restrict' D.blk_isInternal D.blk_finite D.mapsTo_blk_w

omit [DecidableEq G] in
/-- The dimension of `W` is the sum of the block dimensions. -/
theorem finrank_eq_sum_blk :
    finrank ℂ W = ∑ χ ∈ D.blk_finite.toFinset, finrank ℂ (D.blk χ) := by
  have hid : ∀ χ, Set.MapsTo (LinearMap.id : Module.End ℂ W) (D.blk χ) (D.blk χ) :=
    fun χ x hx => hx
  have := LinearMap.trace_eq_sum_trace_restrict' D.blk_isInternal D.blk_finite
    (f := LinearMap.id) hid
  have hr : ∀ χ, (LinearMap.id : Module.End ℂ W).restrict (hid χ) = LinearMap.id := by
    intro χ; ext x; rfl
  simp only [hr, LinearMap.trace_id] at this
  exact_mod_cast this

omit [Fintype G] [DecidableEq G] in
theorem blk_eq_bot_of_not_mem {χ : G → ℂ} (hχ : χ ∉ D.blk_finite.toFinset) : D.blk χ = ⊥ := by
  simpa using hχ

/-- **`|G| ≡ 1 (mod 3)` and `|G| · tr w = dim W`: every block trace is `1`.** On each block
`|G| · tr(w|blk) = dim blk`, i.e. the whole phase multiplicity of every block sits at `ω⁰`. -/
theorem blocks_of_one_full (h1 : Fintype.card G % 3 = 1)
    (htr : (Fintype.card G : ℂ) * LinearMap.trace ℂ W D.w = (finrank ℂ W : ℂ)) (χ : G → ℂ) :
    (Fintype.card G : ℂ) * LinearMap.trace ℂ (D.blk χ) (D.w.restrict (D.mapsTo_blk_w χ)) =
      (finrank ℂ (D.blk χ) : ℂ) := by
  obtain ⟨ω, hω⟩ : ∃ ω : ℂ, IsPrimitiveRoot ω 3 :=
    ⟨_, Complex.isPrimitiveRoot_exp 3 (by norm_num)⟩
  have h3 : ¬ 3 ∣ Fintype.card G := by omega
  have hsg : sgn3 (Fintype.card G) = 1 := by simp [sgn3, h1]
  have hcard : (Fintype.card G : ℂ) ≠ 0 := by
    have : Nonempty G := ⟨0⟩
    exact_mod_cast Fintype.card_ne_zero
  choose p hp ht using D.trace_form_blk h3 hω
  set S := D.blk_finite.toFinset
  -- total trace = total multiplicity
  have hsum : ∑ ψ ∈ S, LinearMap.trace ℂ (D.blk ψ) (D.w.restrict (D.mapsTo_blk_w ψ)) =
      ∑ ψ ∈ S, ((∑ j, p ψ j : ℕ) : ℂ) := by
    rw [← D.trace_w_eq_sum_blk]
    apply mul_left_cancel₀ hcard
    rw [htr, D.finrank_eq_sum_blk, Finset.mul_sum]
    push_cast
    refine Finset.sum_congr rfl fun ψ _ => ?_
    rw [← hp ψ]; push_cast; ring
  simp only [ht, hsg, one_mul, eis_coords hω] at hsum
  have hz := int_lin_indep hω
    (x := ∑ ψ ∈ S, (((p ψ 0 : ℤ) - p ψ 2) - (p ψ 0 + p ψ 1 + p ψ 2)))
    (y := ∑ ψ ∈ S, ((p ψ 1 : ℤ) - p ψ 2)) (by
      simp only [Fin.sum_univ_three] at hsum
      push_cast at hsum ⊢
      simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.sum_mul] at hsum ⊢
      linear_combination hsum)
  have hpos : ∑ ψ ∈ S, ((p ψ 1 : ℤ) + 2 * p ψ 2) = 0 := by
    have e1 := hz.1
    have e2 := hz.2
    simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum] at e1 e2 ⊢
    linarith
  have hzero : ∀ ψ ∈ S, p ψ 1 = 0 ∧ p ψ 2 = 0 := by
    intro ψ hψ
    have := (Finset.sum_eq_zero_iff_of_nonneg (fun ψ _ => by positivity)).mp hpos ψ hψ
    omega
  by_cases hχ : χ ∈ S
  · obtain ⟨e1, e2⟩ := hzero χ hχ
    rw [ht χ, hsg, one_mul, ← hp χ]
    simp only [Fin.sum_univ_three, e1, e2, Fin.val_zero, pow_zero]
    push_cast
    ring
  · have hb := D.blk_eq_bot_of_not_mem hχ
    have : Subsingleton (D.blk χ) := by rw [hb]; infer_instance
    have h0 : D.w.restrict (D.mapsTo_blk_w χ) = 0 := Subsingleton.elim _ _
    rw [h0, map_zero, finrank_zero_of_subsingleton]
    simp

/-- **`|G| ≡ 1 (mod 3)` and `tr w = 0`: equal phase totals.** The phase multiplicities
`p_χ(j)` of the blocks (`tr(w|blk χ) = ∑_j p_χ(j) ω^j`, `|G| ∑_j p_χ(j) = dim blk χ`) have equal
totals `∑_χ p_χ(0) = ∑_χ p_χ(1) = ∑_χ p_χ(2)`. -/
theorem blocks_of_one_zero (h1 : Fintype.card G % 3 = 1) {ω : ℂ} (hω : IsPrimitiveRoot ω 3)
    (htr : LinearMap.trace ℂ W D.w = 0) :
    ∃ p : (G → ℂ) → Fin 3 → ℕ,
      (∀ χ, Fintype.card G * ∑ j, p χ j = finrank ℂ (D.blk χ) ∧
        LinearMap.trace ℂ (D.blk χ) (D.w.restrict (D.mapsTo_blk_w χ)) =
          ∑ j : Fin 3, (p χ j : ℂ) * ω ^ (j : ℕ)) ∧
      ∑ χ ∈ D.blk_finite.toFinset, p χ 0 = ∑ χ ∈ D.blk_finite.toFinset, p χ 2 ∧
      ∑ χ ∈ D.blk_finite.toFinset, p χ 1 = ∑ χ ∈ D.blk_finite.toFinset, p χ 2 := by
  have h3 : ¬ 3 ∣ Fintype.card G := by omega
  have hsg : sgn3 (Fintype.card G) = 1 := by simp [sgn3, h1]
  choose p hp ht using D.trace_form_blk h3 hω
  refine ⟨p, fun χ => ⟨hp χ, by rw [ht χ, hsg, one_mul]⟩, ?_⟩
  have hsum := D.trace_w_eq_sum_blk
  rw [htr] at hsum
  simp only [ht, hsg, one_mul, eis_coords hω] at hsum
  have hz := int_lin_indep hω (x := ∑ χ ∈ D.blk_finite.toFinset, ((p χ 0 : ℤ) - p χ 2))
    (y := ∑ χ ∈ D.blk_finite.toFinset, ((p χ 1 : ℤ) - p χ 2)) (by
      push_cast
      rw [Finset.sum_mul, ← Finset.sum_add_distrib]
      push_cast at hsum
      exact hsum.symm)
  simp only [Finset.sum_sub_distrib] at hz
  constructor
  · have := hz.1; zify; linarith
  · have := hz.2; zify; linarith

end GenData

end ThirdRot

end AutoTQFT
