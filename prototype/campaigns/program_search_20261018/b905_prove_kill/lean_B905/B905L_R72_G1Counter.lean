import B905L_R72_G1Data
import B905L_R71_Assembly


/-!
# Round 72, target 2: (G1) fails at deficiency two

R65–R71 reduce Statement L at `δ = 2` to the existence of a **half-projector-stable Lagrangian**
`U` (`U^⊥ = U` and `π_a(preLat U) ⊆ preLat U` for every `a`), i.e. (G1)+(G2), plus a bound on
the odd characters (`R71.OddSpanLeThree`). This file shows that such a `U` need not exist.

`LG` (`B905L_R72_G1Data`) is an explicit type-zero lifted action of `F₂⁴` on `E₈` with
`|K| = 4`, i.e. `c = 8`, `k = 2`, `δ = 2`, `r = 4`. Its two non-toral generators are the sign
changes of the standard coordinates `{x₀, x₁}` and `{x₁, x₂}`. The glue of `E₈` over the sum of the
simultaneous eigen-sublattices has exponent `4`: for `λ = (1/2, …, 1/2)`,
`(1 + S_b)(1 + S_a) λ ∉ 2E₈`. Consequently:

* `LG_no_halfProj_stable`: **no** subspace `U ⊆ F₂⁸` at all has a half-projector-stable
  pre-lattice (apply stability to `2λ` for `a`, then for `b`);
* `LG_no_covering`: **no** isotropic `U` (`U ⊆ U^⊥`) contains the half-projections
  `π_a(M)`, `π_b(M)` of the toral lattice `M` (the classes `(1 + S_a)λ`, `(1 + S_b)μ` pair oddly). So
  already the covering half (G1) fails, before stability (G2) is asked for;
* `stableLagrangianAtTwo_false`, `coveringAtTwo_false`: hence (G1)+(G2), and (G1) alone, are false
  as general statements at `δ = 2`;
* `LG_spanThree_hyp_false`: the hypothesis of `R71.L_of_defect_le_two_of_span_three` at `δ = 2`
  cannot be met for `LG`, so that theorem cannot be made unconditional through (G1).
  Statement L itself holds for `LG` (`8 · 4 ≤ 5 · 8`; `LG_L_holds`).
-/

open Matrix

namespace B905.LatticeL
namespace R72G

open K11 R13 R33 R39 R58 R63 R64

/-! ### Fixed-lattice data and type zero -/

lemma SG_sub_one_mulVec (a : Fin 4 → ZMod 2) (x : Fin 8 → ℤ) (hx : (SG a - 1) *ᵥ x = 0) :
    UU a *ᵥ (LLm a *ᵥ x) = x := by
  have h := congrArg (fun M => M *ᵥ x) (K_ident a)
  simp only [Matrix.smul_mulVec, ← Matrix.mulVec_mulVec, hx, Matrix.mulVec_zero] at h
  rw [Matrix.sub_mulVec, Matrix.one_mulVec] at h
  have h2 : x - (UU a * LLm a) *ᵥ x = 0 := by
    funext i
    have := congrFun h i
    simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at this ⊢
    omega
  rw [← Matrix.mulVec_mulVec] at h2
  exact (sub_eq_zero.1 h2).symm

/-- **Fixed-lattice data** for `LG`. -/
def FG : FixedData LG where
  d := dd
  U := UU
  U_fixed := UU_fixed
  U_spans := fun a x hx => ⟨LLm a *ᵥ x, SG_sub_one_mulVec a x hx⟩
  U_indep := fun a y z h => by
    have h' := congrArg (fun v => LLm a *ᵥ v) h
    simp only [Matrix.mulVec_mulVec, LLm_UU, Matrix.one_mulVec] at h'
    exact h'
  b := bb
  b_spec := bb_spec

lemma sum_cols (a : Fin 4 → ZMod 2) (y : Fin (dd a) → ℤ) :
    UU a *ᵥ y = ∑ j, y j • (fun i => UU a i j) := by
  funext i
  simp [Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]

/-- **Every nonzero element of `LG` has type zero**, for every choice of fixed-lattice data. -/
theorem LG_typeZero (F : FixedData LG) (a : Fin 4 → ZMod 2) (ha : a ≠ 0) : TypeZero F a := by
  refine typeZero_of_spanning_shift E8Data LG F a (wTab a) (NTab a) (NTab_ne a) (wTab_fixed a)
    (fun j i => UU a i j) (fun j => ⟨?_, wTab_cong a j⟩) ?_ ?_
  · have h := congrArg (fun M => M *ᵥ (Pi.single j 1 : Fin (dd a) → ℤ)) (UU_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    have e : UU a *ᵥ (Pi.single j 1 : Fin (dd a) → ℤ) = fun i => UU a i j := by
      funext i; simp [Matrix.mulVec, dotProduct, Pi.single_apply]
    rw [← Matrix.mulVec_mulVec, e] at h
    exact sub_eq_zero.1 h
  · intro x hx
    refine ⟨LLm a *ᵥ x, ?_⟩
    rw [← sum_cols]
    refine (SG_sub_one_mulVec a x ?_).symm
    rw [Matrix.sub_mulVec, Matrix.one_mulVec]
    exact sub_eq_zero.2 hx
  · intro e he
    have htr := SG_trace a
    have hS : (LG.S a).trace = (SG a).trace := rfl
    rw [hS, htr] at he
    have he' : e = (dd a : ℤ) := by push_cast at he; omega
    rw [he']
    exact wTab_div a ha

/-- The toral kernel has `4 = 2²` elements (`k = 2`, so `δ = c/2 − k = 2`). -/
theorem LG_kernel_card : Nat.card {a // LG.S a = 1} = 2 ^ 2 := by
  change Nat.card {a // SG a = 1} = 2 ^ 2
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype, SG_kernel_card]
  norm_num

/-! ### No half-projector-stable pre-lattice -/

/-- The half-projection of `2λ` is `(1 + S_a) λ`. -/
lemma half_of_two_smul (a : Fin 4 → ZMod 2) (x p : Fin 8 → ℤ)
    (h : (2 : ℤ) • x + LG.S a *ᵥ ((2 : ℤ) • x) = (2 : ℤ) • p) :
    p = (1 + SG a) *ᵥ x := by
  have e : (2 : ℤ) • ((1 + SG a) *ᵥ x) = (2 : ℤ) • p := by
    rw [← h, Matrix.add_mulVec, Matrix.one_mulVec, Matrix.mulVec_smul, smul_add]
    rfl
  exact (smul_right_injective (Fin 8 → ℤ) (by norm_num : (2 : ℤ) ≠ 0) e).symm

/-- **No subspace `U` has a half-projector-stable pre-lattice.** Stability for `a` applied to
`2λ ∈ preLat U` forces `(1 + S_a)λ ∈ preLat U`; stability for `b` then forces
`(1 + S_b)(1 + S_a)λ ∈ 2ℤ⁸`, which is false (`glue_odd`). -/
theorem LG_no_halfProj_stable (U : Submodule (ZMod 2) (Fin 8 → ZMod 2)) :
    ¬ (∀ a v, redHom E8Data v ∈ U → ∃ p, redHom E8Data p ∈ U ∧ v + LG.S a *ᵥ v = (2 : ℤ) • p) := by
  intro h
  obtain ⟨p, hp, hpe⟩ := h ![0, 0, 1, 0] ((2 : ℤ) • lamG)
    (by rw [redHom_two_smul]; exact U.zero_mem)
  have hp' := half_of_two_smul _ _ _ hpe
  obtain ⟨q, -, hqe⟩ := h ![0, 0, 0, 1] p hp
  apply glue_odd
  have e : (1 + SG ![0, 0, 0, 1]) *ᵥ ((1 + SG ![0, 0, 1, 0]) *ᵥ lamG) = (2 : ℤ) • q := by
    rw [← hp', Matrix.add_mulVec, Matrix.one_mulVec]
    exact hqe
  rw [e]
  exact ⟨q 1, by simp⟩

/-- **No isotropic subspace contains the half-projections of `M`** (the covering half (G1)).
The classes of `(1 + S_a)λ` and `(1 + S_b)μ` would both lie in `U`, but they pair oddly
(`glue_pair_odd`). Only `2λ, 2μ ∈ 2E₈ ⊆ M` are used. -/
theorem LG_no_covering (U : Submodule (ZMod 2) (Fin 8 → ZMod 2))
    (hU : U ≤ (bform E8Data).orthogonal U) :
    ¬ (∀ a v, redHom E8Data v ∈ R39.toralSub LG →
      ∃ p, redHom E8Data p ∈ U ∧ v + LG.S a *ᵥ v = (2 : ℤ) • p) := by
  intro h
  have hz : ∀ x : Fin 8 → ℤ, redHom E8Data ((2 : ℤ) • x) ∈ R39.toralSub LG := by
    intro x; rw [redHom_two_smul]; exact (R39.toralSub LG).zero_mem
  obtain ⟨p, hp, hpe⟩ := h ![0, 0, 1, 0] ((2 : ℤ) • lamG) (hz _)
  obtain ⟨q, hq, hqe⟩ := h ![0, 0, 0, 1] ((2 : ℤ) • muG) (hz _)
  have hp' := half_of_two_smul _ _ _ hpe
  have hq' := half_of_two_smul _ _ _ hqe
  have horth := hU hq
  rw [LinearMap.BilinForm.mem_orthogonal_iff] at horth
  have h0 : bform E8Data (redHom E8Data p) (redHom E8Data q) = 0 := horth _ hp
  rw [← cast_dot_eq_bform] at h0
  apply glue_pair_odd
  rw [← hp', ← hq']
  exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 h0

/-! ### The general statements are false -/

/-- **(G1)+(G2) at deficiency two, as a general statement**: every type-zero action with
`δ = c/2 − k = 2` has a Lagrangian `U` (`U^⊥ = U`) whose pre-lattice is stable under all
half-projectors. -/
def StableLagrangianAtTwo : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    (∀ a, a ≠ 0 → TypeZero F a) → ∀ k : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k →
    c / 2 - k = 2 →
    ∃ U : Submodule (ZMod 2) (Fin c → ZMod 2), (bform Γ).orthogonal U = U ∧
      ∀ a v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p

/-- **(G1) alone at deficiency two, as a general statement** (weakened: `U` only isotropic,
neither `ρ`-stability nor `T ⊆ U` is required): there is an isotropic `U` containing every
half-projection `(v + S_a v)/2` of the toral lattice `M`. -/
def CoveringAtTwo : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    (∀ a, a ≠ 0 → TypeZero F a) → ∀ k : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k →
    c / 2 - k = 2 →
    ∃ U : Submodule (ZMod 2) (Fin c → ZMod 2), U ≤ (bform Γ).orthogonal U ∧
      ∀ a v, redHom Γ v ∈ R39.toralSub L →
        ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p

/-- **(G1)+(G2) is false at deficiency two** (witness `LG`). -/
theorem stableLagrangianAtTwo_false : ¬ StableLagrangianAtTwo := by
  intro h
  obtain ⟨U, -, hst⟩ := h 8 4 E8Data LG FG (LG_typeZero FG) 2 LG_kernel_card rfl
  exact LG_no_halfProj_stable U hst

/-- **(G1) is false at deficiency two** (witness `LG`). -/
theorem coveringAtTwo_false : ¬ CoveringAtTwo := by
  intro h
  obtain ⟨U, hU, hcov⟩ := h 8 4 E8Data LG FG (LG_typeZero FG) 2 LG_kernel_card rfl
  exact LG_no_covering U hU hcov

/-- **The δ = 2 hypothesis of `R71.L_of_defect_le_two_of_span_three` fails for `LG`.** -/
theorem LG_spanThree_hyp_false :
    ¬ ∃ U : Submodule (ZMod 2) (Fin 8 → ZMod 2), (bform E8Data).orthogonal U = U ∧
      (∀ a, ∀ v, redHom E8Data v ∈ U → ∃ p, redHom E8Data p ∈ U ∧ v + LG.S a *ᵥ v = (2 : ℤ) • p) ∧
      R71.OddSpanLeThree E8Data LG U := by
  rintro ⟨U, -, hst, -⟩
  exact LG_no_halfProj_stable U hst

/-- Statement L holds for `LG` (`r = 4`, `c = 8`), also via the general `E₈` bound. -/
theorem LG_L_holds : 8 * 4 ≤ 5 * 8 ∧ 4 ≤ 5 :=
  ⟨by norm_num, R13.rank_le_five_of_gramData8 E8Data LG FG (LG_typeZero FG)⟩

/-- **Summary of the (G1) counterexample.** `LG` is a type-zero action on `E₈` with `δ = 2`
(`|K| = 4`); no subspace has a half-projector-stable pre-lattice, no isotropic subspace contains the
half-projections of `M`, and Statement L holds for it. -/
theorem g1_counterexample :
    (∀ F : FixedData LG, ∀ a, a ≠ 0 → TypeZero F a) ∧
    Nat.card {a // LG.S a = 1} = 2 ^ 2 ∧
    (∀ U : Submodule (ZMod 2) (Fin 8 → ZMod 2),
      ¬ ∀ a v, redHom E8Data v ∈ U → ∃ p, redHom E8Data p ∈ U ∧ v + LG.S a *ᵥ v = (2 : ℤ) • p) ∧
    (∀ U : Submodule (ZMod 2) (Fin 8 → ZMod 2), U ≤ (bform E8Data).orthogonal U →
      ¬ ∀ a v, redHom E8Data v ∈ R39.toralSub LG →
        ∃ p, redHom E8Data p ∈ U ∧ v + LG.S a *ᵥ v = (2 : ℤ) • p) ∧
    8 * 4 ≤ 5 * 8 :=
  ⟨LG_typeZero, LG_kernel_card, LG_no_halfProj_stable, LG_no_covering, by norm_num⟩

end R72G
end B905.LatticeL
