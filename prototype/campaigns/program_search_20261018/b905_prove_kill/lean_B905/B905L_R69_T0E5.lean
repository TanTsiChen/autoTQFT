import B905L_R69_T0E5Data


/-!
# Round 69, front B: a case (i) action with trivial toral kernel attaining Statement L

`LT` (`B905L_R69_T0E5Data`) is a lifted action of `F₂⁵` on `E₈` (`c = 8`) such that

* every nonzero element has type zero, for every choice of fixed-lattice data (`LT_typeZero`);
* no nonzero element acts trivially on `Λ` (`LT_toral_trivial`): the toral rank is `t = 0`, so
  `|K| = 2⁰` (`LT_kernel_card`) and `|S(A)| = 2⁵` (`LT_card_range`);
* it is **not** minus-rigid (`LT_not_minusRigid`): it lies in case (i) of R61 `minus_dichotomy`;
* `8 r = 5 c` (`r = 5`, `c = 8`).

So in case (i) with `t = 0` the image rank `e = 5c/8` is attained at `c = 8`. Consequently any
bound for case (i) at `t = 0` must allow `e = 5c/8`, and Statement L at `t = 0` in case (i) is
sharp (`case_i_toral_trivial_sharp`). The example answers the question left open in R68 §B2
(whether `E₈` carries a type-zero action with `t = 0` and `e = 5`): it does.
-/

open Matrix

namespace B905.LatticeL
namespace R69

open K11 R13 R33 R58 R60 R61

lemma ST_sub_one_mulVec (a : Fin 5 → ZMod 2) (x : Fin 8 → ℤ) (hx : (ST a - 1) *ᵥ x = 0) :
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

/-- **Fixed-lattice data** for `LT`. -/
def FT : FixedData LT where
  d := dT
  U := UU
  U_fixed := UU_fixed
  U_spans := fun a x hx => ⟨LLm a *ᵥ x, ST_sub_one_mulVec a x hx⟩
  U_indep := fun a y z h => by
    have h' := congrArg (fun v => LLm a *ᵥ v) h
    simp only [Matrix.mulVec_mulVec, LLm_UU, Matrix.one_mulVec] at h'
    exact h'
  b := bb
  b_spec := bb_spec

lemma sum_cols (a : Fin 5 → ZMod 2) (y : Fin (dT a) → ℤ) :
    UU a *ᵥ y = ∑ j, y j • (fun i => UU a i j) := by
  funext i
  simp [Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]

/-- **Every nonzero element of `LT` has type zero** (for any fixed-lattice data). -/
theorem LT_typeZero (F : FixedData LT) (a : Fin 5 → ZMod 2) (ha : a ≠ 0) : TypeZero F a := by
  refine typeZero_of_spanning_shift E8Data LT F a (wT a) (NT a) (NT_ne a) (wT_fixed a)
    (fun j i => UU a i j) (fun j => ⟨?_, wT_cong a j⟩) ?_ ?_
  · have h := congrArg (fun M => M *ᵥ (Pi.single j 1 : Fin (dT a) → ℤ)) (UU_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    have e : UU a *ᵥ (Pi.single j 1 : Fin (dT a) → ℤ) = fun i => UU a i j := by
      funext i; simp [Matrix.mulVec, dotProduct, Pi.single_apply]
    rw [← Matrix.mulVec_mulVec, e] at h
    exact sub_eq_zero.1 h
  · intro x hx
    refine ⟨LLm a *ᵥ x, ?_⟩
    rw [← sum_cols]
    refine (ST_sub_one_mulVec a x ?_).symm
    rw [Matrix.sub_mulVec, Matrix.one_mulVec]
    exact sub_eq_zero.2 hx
  · intro e he
    have htr := ST_trace a
    have hS : (LT.S a).trace = (ST a).trace := rfl
    rw [hS, htr] at he
    have he' : e = (dT a : ℤ) := by push_cast at he; omega
    rw [he']
    exact wT_div a ha

/-- **Trivial toral kernel**: `S(a) = 1` only for `a = 0` (toral rank `t = 0`). -/
theorem LT_toral_trivial : ∀ a, LT.S a = 1 → a = 0 := by
  intro a ha
  exact ST_injective a 0 (ha.trans LT.S_zero.symm)

theorem LT_kernel_card : Nat.card {a // LT.S a = 1} = 2 ^ 0 := by
  rw [pow_zero, Nat.card_eq_one_iff_unique]
  exact ⟨⟨fun x y => Subtype.ext ((LT_toral_trivial x.1 x.2).trans
    (LT_toral_trivial y.1 y.2).symm)⟩, ⟨⟨0, LT.S_zero⟩⟩⟩

/-- `|S(A)| = 2⁵`, i.e. `e = 5`. -/
theorem LT_card_range : Nat.card (Set.range LT.S) = 2 ^ 5 := by
  have hinj : Function.Injective LT.S := fun a b h => ST_injective a b h
  rw [Nat.card_range_of_injective hinj]
  simp

/-- **`LT` is not minus-rigid**: `S(1,1,0,0,0) ≠ 1` is trivial on the moved lattice
`Λ^{−S(0,1,0,0,1)}` (case (i) of R61 `minus_dichotomy`). -/
theorem LT_not_minusRigid : ¬ MinusRigid LT := by
  intro h
  refine h ![0, 1, 0, 0, 1] ![1, 1, 0, 0, 0] ST_pair_ne_one.1 ST_pair_ne_one.2 ?_
  intro x hx
  have hx' : ST ![0, 1, 0, 0, 1] *ᵥ x = -x := hx
  show ST ![1, 1, 0, 0, 0] *ᵥ x = x
  have h1 : (1 - ST ![0, 1, 0, 0, 1]) *ᵥ x = (2 : ℤ) • x := by
    rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx', sub_neg_eq_add, two_smul]
  have h2 := congrArg (fun M => M *ᵥ x) ST_triv_pair
  simp only [← Matrix.mulVec_mulVec, h1, Matrix.mulVec_smul] at h2
  funext i
  have := congrFun h2 i
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

/-- **Case (i) with trivial toral kernel attains Statement L.** There is a type-zero lifted
action of `F₂⁵` on the rank-8 even unimodular lattice `E₈` which is not minus-rigid, has
`|K| = 2⁰` and `|S(A)| = 2⁵`, and satisfies `8 r = 5 c`. In particular no bound of the form
`e ≤ E(c)` valid in case (i) at `t = 0` can have `E(8) < 5`. -/
theorem case_i_toral_trivial_sharp :
    ∃ (Γ : GramData 8) (L : LiftedAction Γ.G 5) (F : FixedData L),
      (∀ a, a ≠ 0 → TypeZero F a) ∧ ¬ MinusRigid L ∧
      Nat.card {a // L.S a = 1} = 2 ^ 0 ∧ Nat.card (Set.range L.S) = 2 ^ 5 ∧ 8 * 5 = 5 * 8 :=
  ⟨E8Data, LT, FT, LT_typeZero FT, LT_not_minusRigid, LT_kernel_card, LT_card_range, rfl⟩

end R69
end B905.LatticeL
