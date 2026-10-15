import RepFiberSymm
import GaloisBlocks

/-!
# Galois characters for groups whose subgroups of order four are cyclic

`RepFiber.exists_galChar_of_cyclic4` : if `|G| ∈ {8, 12}` and every subgroup of order four of `G` is
cyclic (e.g. `Q₈`, `Dic₃`), the Galois algebra of every fiber functor on `Rep(G)` has a character.

Proof: by Wedderburn `B ≅ ∏ M_{dᵢ}(ℂ)` with `∑ dᵢ² = |G|`.  If no `dᵢ = 1`, then all `dᵢ = 2`, and the
`G`-action on `B` (by algebra automorphisms, with scalar invariants) contradicts
`M2Blocks.false_of_M2_blocks`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory RegAlg

namespace RepFiber

variable {G : Type} [Group G] [Fintype G] [DecidableEq G] (Φ : RepFiber G)

/-- The action of `h` as a linear automorphism of `B`. -/
def actEquiv (h : G) : Φ.B ≃ₗ[ℂ] Φ.B :=
  LinearEquiv.ofLinearMap (Φ.act h) (Φ.act h⁻¹)
    (LinearMap.ext fun a => by
      change Φ.act h (Φ.act h⁻¹ a) = a
      rw [act_act, mul_inv_cancel, act_one'])
    (LinearMap.ext fun a => by
      change Φ.act h⁻¹ (Φ.act h a) = a
      rw [act_act, inv_mul_cancel, act_one'])

/-- The action of `h` as an algebra automorphism of `Bsub`. -/
def actAlg (h : G) : Φ.Bsub ≃ₐ[ℂ] Φ.Bsub :=
  AlgEquiv.ofLinearEquiv ((Φ.Bequiv.symm.trans (Φ.actEquiv h)).trans Φ.Bequiv)
    (by
      change Φ.Bequiv (Φ.act h (Φ.Bequiv.symm 1)) = 1
      rw [← Bequiv_one, LinearEquiv.symm_apply_apply, act_one])
    (fun x y => by
      change Φ.Bequiv (Φ.act h (Φ.Bequiv.symm (x * y))) =
        Φ.Bequiv (Φ.act h (Φ.Bequiv.symm x)) * Φ.Bequiv (Φ.act h (Φ.Bequiv.symm y))
      rw [Bequiv_symm_mul, act_mul, Bequiv_mul])

theorem actAlg_apply (h : G) (x : Φ.Bsub) :
    Φ.actAlg h x = Φ.Bequiv (Φ.act h (Φ.Bequiv.symm x)) := rfl

/-- The action as a group homomorphism. -/
def actHom : G →* (Φ.Bsub ≃ₐ[ℂ] Φ.Bsub) where
  toFun := Φ.actAlg
  map_one' := by
    ext x
    rw [actAlg_apply, act_one', LinearEquiv.apply_symm_apply]
    rfl
  map_mul' g h := by
    ext x
    rw [AlgEquiv.mul_apply, actAlg_apply, actAlg_apply, actAlg_apply,
      LinearEquiv.symm_apply_apply, act_act]

theorem actHom_fix (x : Φ.Bsub) (hx : ∀ g, Φ.actHom g x = x) :
    ∃ s : ℂ, x = algebraMap ℂ Φ.Bsub s := by
  obtain ⟨z, hz⟩ := Φ.inv_mem_span_one (Φ.Bequiv.symm x) (fun h => by
    apply Φ.Bequiv.injective
    rw [LinearEquiv.apply_symm_apply]
    exact hx h)
  refine ⟨z, ?_⟩
  rw [← Φ.Bequiv.apply_symm_apply x, hz, _root_.map_smul, Bequiv_one, Algebra.algebraMap_eq_smul_one]

/-- **Galois characters exist when the order-four subgroups are cyclic** (`|G| ∈ {8, 12}`). -/
theorem exists_galChar_of_cyclic4 (hG : Fintype.card G = 8 ∨ Fintype.card G = 12)
    (hcyc : ∀ H : Subgroup G, Nat.card H = 4 → IsCyclic H) : Nonempty Φ.GalChar := by
  have := Φ.isSemisimpleRing_Bsub
  obtain ⟨n, d, hd, ⟨φ⟩⟩ := IsSemisimpleRing.exists_algEquiv_pi_matrix_of_isAlgClosed ℂ Φ.Bsub
  have hsum : ∑ i, d i ^ 2 = Fintype.card G := by
    rw [← finrank_B, Φ.Bequiv.finrank_eq, φ.toLinearEquiv.finrank_eq, Module.finrank_pi_fintype]
    simp [Module.finrank_matrix, sq]
  by_cases h1 : ∃ i, d i = 1
  · obtain ⟨i, hi⟩ := h1
    have e : Matrix (Fin (d i)) (Fin (d i)) ℂ ≃ₐ[ℂ] Matrix (Fin 1) (Fin 1) ℂ :=
      AlgEquiv.mapMatrix (AlgEquiv.refl) |>.trans (Matrix.reindexAlgEquiv ℂ ℂ (finCongr hi))
    exact ⟨GalChar.ofAlgHom Φ
      (matOneChar.comp (e.toAlgHom.comp ((Pi.evalAlgHom ℂ _ i).comp φ.toAlgHom)))⟩
  · exfalso
    push Not at h1
    have h2 : ∀ i, 2 ≤ d i := fun i => by
      have := (hd i).out; have := h1 i; omega
    have hle : ∀ i, d i ^ 2 ≤ Fintype.card G := fun i => by
      rw [← hsum]
      exact Finset.single_le_sum (f := fun i => d i ^ 2) (fun _ _ => Nat.zero_le _)
        (Finset.mem_univ i)
    have hd2 : ∀ i, d i = 2 := by
      intro i
      by_contra hne
      have h3 : 3 ≤ d i := by have := h2 i; omega
      have h9 : 9 ≤ d i ^ 2 := by nlinarith
      have hG12 : Fintype.card G = 12 := by
        rcases hG with h | h
        · have := hle i; omega
        · exact h
      have hsplit := Finset.add_sum_erase Finset.univ (fun i => d i ^ 2) (Finset.mem_univ i)
      rw [hsum, hG12] at hsplit
      by_cases hn : ∃ j, j ≠ i
      · obtain ⟨j, hj⟩ := hn
        have : 4 ≤ ∑ x ∈ Finset.univ.erase i, d x ^ 2 := by
          have := Finset.single_le_sum (f := fun i => d i ^ 2) (fun _ _ => Nat.zero_le _)
            (Finset.mem_erase.2 ⟨hj, Finset.mem_univ j⟩)
          have := h2 j
          nlinarith
        omega
      · push Not at hn
        have : Finset.univ.erase i = ∅ := by
          ext j; simp [hn j]
        rw [this, Finset.sum_empty, add_zero] at hsplit
        have h4 : d i ≤ 3 := by nlinarith
        have : d i = 3 := by omega
        rw [this] at hsplit
        norm_num at hsplit
    have hcard : Fintype.card G = 4 * n := by
      rw [← hsum]
      simp [hd2]
      ring
    let e : (∀ i, Matrix (Fin (d i)) (Fin (d i)) ℂ) ≃ₐ[ℂ] M2Blocks.PM n :=
      AlgEquiv.piCongrRight (fun i => Matrix.reindexAlgEquiv ℂ ℂ (finCongr (hd2 i)))
    let ψ : Φ.Bsub ≃ₐ[ℂ] M2Blocks.PM n := φ.trans e
    let σ : G →* (M2Blocks.PM n ≃ₐ[ℂ] M2Blocks.PM n) :=
      (AlgEquiv.autCongr ψ).toMonoidHom.comp Φ.actHom
    refine M2Blocks.false_of_M2_blocks σ ?_ hcard hcyc
    intro x hx
    obtain ⟨s, hs⟩ := Φ.actHom_fix (ψ.symm x) (fun g => by
      have := hx g
      apply ψ.injective
      rw [AlgEquiv.apply_symm_apply]
      conv_rhs => rw [← this]
      rfl)
    refine ⟨s, ?_⟩
    rw [← ψ.apply_symm_apply x, hs, AlgEquiv.commutes, Algebra.algebraMap_eq_smul_one]

end RepFiber

end AutoTQFT
