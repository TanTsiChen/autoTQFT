import B905L_R70_Assembly
import B905L_R67_SharpCounter
import B905L_R69_T0E5


/-!
# Round 70: the triple lemma checked against R67's `L5` and R69's `LT`

R67's action `L5` of `F₂⁵` on `E₈` (`δ = 2`, `8 r = 5 c`) has, in terms of the orthogonal root
frame `r₀, …, r₇` (`frameE8`), the image generators `a = e₂` (`−1` on `r₀, r₁`), `b = e₃`
(`−1` on `r₂, r₃`) and `c = e₄` (`−1` on `r₄, …, r₇`).

* `L5_pair_same_class`: the pieces of `a` and `b` lie in **one** class (`r₀ + r₂ ∈ M`). So the
  triple lemma `triple_same_class_false` is sharp: two disjoint pieces in one class do occur at
  `δ = 2`.
* `L5_third_piece_other_class`: the roots of the third piece are in a different class from `r₀`
  (`r₀ + rᵢ ∉ M` for `i = 4, …, 7`). This is **derived** from `triple_same_class_false`
  (not by computation).
* `LT_no_class_pairs`: in R69's sharp case-(i) example `LT` (`t = 0`) the toral subspace is zero,
  so no two distinct frame roots are congruent modulo `M` (the triple hypotheses never apply).
-/

open Matrix

namespace B905.LatticeL
namespace R70

open K11 R61 R63 R64 R65 R67S

variable {c r : ℕ}

/-- A matrix criterion for `TrivOnMinus`: `S_b (1 − S_a) = 1 − S_a`. -/
lemma trivOnMinus_of_matrix {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (a b : Fin r → ZMod 2) (h : L.S b * (1 - L.S a) = 1 - L.S a) : TrivOnMinus L a b := by
  intro x hx
  have hx' : L.S a *ᵥ x = -x := hx
  have h1 : (1 - L.S a) *ᵥ x = (2 : ℤ) • x := by
    rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx', sub_neg_eq_add, two_smul]
  have h2 := congrArg (fun M => M *ᵥ x) h
  simp only [← Matrix.mulVec_mulVec, h1, Matrix.mulVec_smul] at h2
  exact R58.vec_cancel_two h2

/-! ### `L5` -/

lemma L5_triv_ab : S5 ![0, 0, 0, 1, 0] * (1 - S5 ![0, 0, 1, 0, 0]) = 1 - S5 ![0, 0, 1, 0, 0] := by
  decide +kernel

lemma L5_triv_ac : S5 ![0, 0, 0, 0, 1] * (1 - S5 ![0, 0, 1, 0, 0]) = 1 - S5 ![0, 0, 1, 0, 0] := by
  decide +kernel

lemma L5_triv_bc : S5 ![0, 0, 0, 0, 1] * (1 - S5 ![0, 0, 0, 1, 0]) = 1 - S5 ![0, 0, 0, 1, 0] := by
  decide +kernel

lemma L5_neg_r0 : S5 ![0, 0, 1, 0, 0] *ᵥ frameE8 0 = -frameE8 0 := by decide +kernel

lemma L5_neg_r2 : S5 ![0, 0, 0, 1, 0] *ᵥ frameE8 2 = -frameE8 2 := by decide +kernel

lemma L5_neg_r4 : S5 ![0, 0, 0, 0, 1] *ᵥ frameE8 4 = -frameE8 4 := by decide +kernel

lemma L5_neg_r5 : S5 ![0, 0, 0, 0, 1] *ᵥ frameE8 5 = -frameE8 5 := by decide +kernel

lemma L5_neg_r6 : S5 ![0, 0, 0, 0, 1] *ᵥ frameE8 6 = -frameE8 6 := by decide +kernel

lemma L5_neg_r7 : S5 ![0, 0, 0, 0, 1] *ᵥ frameE8 7 = -frameE8 7 := by decide +kernel

lemma L5_r0_norm : frameE8 0 ⬝ᵥ (E8Data.G *ᵥ frameE8 0) = 2 := by decide +kernel

lemma L5_toral_k : S5 ![0, 1, 0, 0, 0] = 1 := by decide +kernel

lemma L5_toralVec_k :
    R15.toralVec L5 ![0, 1, 0, 0, 0] = redHom E8Data (frameE8 0 + frameE8 2) := by
  decide +kernel

/-- **Two pieces in one class occur.** In `L5`, `a = e₂` and `b = e₃` have disjoint moved pieces,
`S_a r₀ = −r₀`, `S_b r₂ = −r₂`, `r₀` is odd and `r₀ + r₂ ∈ M`. -/
theorem L5_pair_same_class :
    TrivOnMinus L5 ![0, 0, 1, 0, 0] ![0, 0, 0, 1, 0] ∧
      L5.S ![0, 0, 1, 0, 0] *ᵥ frameE8 0 = -frameE8 0 ∧
      L5.S ![0, 0, 0, 1, 0] *ᵥ frameE8 2 = -frameE8 2 ∧
      ¬ (4 : ℤ) ∣ frameE8 0 ⬝ᵥ (E8Data.G *ᵥ frameE8 0) ∧
      redHom E8Data (frameE8 0 + frameE8 2) ∈ R39.toralSub L5 :=
  ⟨trivOnMinus_of_matrix L5 _ _ L5_triv_ab, L5_neg_r0, L5_neg_r2,
    by rw [L5_r0_norm]; norm_num, ⟨![0, 1, 0, 0, 0], L5_toral_k, L5_toralVec_k⟩⟩

/-- **The third piece is in the other class** (derived from the triple lemma): in `L5`,
`r₀ + rᵢ ∉ M` for every root `rᵢ` negated by `c = e₄`. -/
theorem L5_third_piece_other_class (nc : Fin 8 → ℤ)
    (hnc : L5.S ![0, 0, 0, 0, 1] *ᵥ nc = -nc) :
    redHom E8Data (frameE8 0 + nc) ∉ R39.toralSub L5 := by
  intro hm
  exact triple_same_class_false E8Data L5 F5 (L5_typeZero F5) ![0, 0, 1, 0, 0] ![0, 0, 0, 1, 0]
    ![0, 0, 0, 0, 1] (trivOnMinus_of_matrix L5 _ _ L5_triv_ab)
    (trivOnMinus_of_matrix L5 _ _ L5_triv_ac) (trivOnMinus_of_matrix L5 _ _ L5_triv_bc)
    (frameE8 0) (frameE8 2) nc L5_neg_r0 L5_neg_r2 hnc (by rw [L5_r0_norm]; norm_num)
    L5_pair_same_class.2.2.2.2 hm

/-- The four roots `r₄, …, r₇` of the third piece of `L5` are not in the class of `r₀`. -/
theorem L5_third_piece_roots :
    ∀ i ∈ ({4, 5, 6, 7} : Finset (Fin 8)),
      redHom E8Data (frameE8 0 + frameE8 i) ∉ R39.toralSub L5 := by
  intro i hi
  simp only [Finset.mem_insert, Finset.mem_singleton] at hi
  rcases hi with rfl | rfl | rfl | rfl
  · exact L5_third_piece_other_class _ L5_neg_r4
  · exact L5_third_piece_other_class _ L5_neg_r5
  · exact L5_third_piece_other_class _ L5_neg_r6
  · exact L5_third_piece_other_class _ L5_neg_r7

/-! ### `LT` (R69, `t = 0`) -/

/-- In R69's `LT` (`t = 0`) the toral subspace is zero: two vectors are congruent modulo `M`
only if they are congruent modulo `2Λ`. -/
theorem LT_toralSub_eq_bot : R39.toralSub R69.LT = ⊥ := by
  rw [eq_bot_iff]
  rintro v ⟨k, hk, rfl⟩
  have hk0 : k = 0 := R69.ST_injective k 0 (hk.trans R69.LT.S_zero.symm)
  subst hk0
  rw [Submodule.mem_bot, R39.toralVec_zero]

end R70
end B905.LatticeL
