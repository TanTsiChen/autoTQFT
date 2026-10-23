import B905L_R71_Assembly
import B905L_R13_E8L



/-!
# Round 72, target 1 (partial): the odd span is at most three when the image is small

`R71.OddSpanLeThree Γ L U` asks for three characters `g₀, g₁, g₂` such that every `a` with
`gᵢ · a = 0` fixes every odd simultaneous eigenvector of `preLat U`. The general statement at
`δ = 2` is open (see `B905L_R72_REPORT.md`). Here:

* `exists_three_dot`: a subspace `W ⊆ F₂^r` of codimension `≤ 3` is cut out by three dot products;
* `oddSpanLeThree_of_card_range_le`: if `|S(A)| ≤ 8` then `OddSpanLeThree Γ L U` holds for **every**
  `U` (take the three dot products cutting out the kernel `{a | S_a = 1}`);
* `oddSpanLeThree_of_c8`: at `c = 8` and `δ = 2`, `OddSpanLeThree` holds for every `U`. This
  formalises R71's paper remark that the exceptional configuration (four independent odd characters)
  cannot occur on `E₈`; it uses `R13.rank_le_five_of_gramData8` (`r ≤ 5`, so `e = r − 2 ≤ 3`).
-/

open Matrix

namespace B905.LatticeL
namespace R72

variable {c r : ℕ}

/-- The kernel `{a | S_a = 1}` of the isometry representation, as a subspace of `F₂^r`. -/
def kerSub {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | L.S a = 1}
  add_mem' := by
    intro a b ha hb
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    rw [L.S_add, ha, hb, Matrix.mul_one]
  zero_mem' := L.S_zero
  smul_mem' := by
    intro k a ha
    rcases R70.zmod2_cases k with rfl | rfl
    · simp only [zero_smul, Set.mem_setOf_eq]; exact L.S_zero
    · simpa using ha

/-- A linear functional on `F₂^r` is a dot product. -/
lemma dual_eq_dot (φ : Module.Dual (ZMod 2) (Fin r → ZMod 2)) (a : Fin r → ZMod 2) :
    φ a = (fun j => φ (Pi.single j 1)) ⬝ᵥ a := by
  conv_lhs => rw [show a = ∑ j, a j • (Pi.single j 1 : Fin r → ZMod 2) by
    funext i; simp [Finset.sum_apply, Pi.single_apply]]
  simp only [map_sum, map_smul, smul_eq_mul, dotProduct]
  exact Finset.sum_congr rfl (fun j _ => mul_comm _ _)

/-- **A subspace of codimension `≤ 3` is cut out by three dot products.** -/
lemma exists_three_dot (W : Submodule (ZMod 2) (Fin r → ZMod 2))
    (hW : r ≤ Module.finrank (ZMod 2) W + 3) :
    ∃ g : Fin 3 → Fin r → ZMod 2, ∀ a, (∀ i, g i ⬝ᵥ a = 0) → a ∈ W := by
  classical
  letI : Module (ZMod 2) ↥W.dualAnnihilator := Submodule.module _
  haveI : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
  haveI : Module.Free (ZMod 2) ↥W.dualAnnihilator :=
    @Module.Free.of_divisionRing (ZMod 2) (↥W.dualAnnihilator) _ (Submodule.addCommGroup _) (Submodule.module _)
  haveI : Module.Finite (ZMod 2) ↥W.dualAnnihilator := FiniteDimensional.finiteDimensional_submodule _
  have hD : Module.finrank (ZMod 2) W.dualAnnihilator ≤ 3 := by
    have := Subspace.finrank_add_finrank_dualAnnihilator_eq W
    rw [Module.finrank_fin_fun] at this
    omega
  set m := Module.finrank (ZMod 2) W.dualAnnihilator with hm
  let b := Module.finBasis (ZMod 2) W.dualAnnihilator
  let φ : Fin 3 → Module.Dual (ZMod 2) (Fin r → ZMod 2) := fun i =>
    if h : i.val < m then (b ⟨i.val, h⟩ : Module.Dual (ZMod 2) (Fin r → ZMod 2)) else 0
  refine ⟨fun i j => φ i (Pi.single j 1), ?_⟩
  intro a ha
  have hb : ∀ k : Fin m, (b k : Module.Dual (ZMod 2) (Fin r → ZMod 2)) a = 0 := by
    intro k
    have h1 := ha ⟨k.val, by omega⟩
    rw [← dual_eq_dot] at h1
    simpa [φ, k.isLt] using h1
  rw [← Subspace.dualAnnihilator_dualCoannihilator_eq (W := W), Submodule.mem_dualCoannihilator]
  intro ψ hψ
  have hrep := b.sum_repr ⟨ψ, hψ⟩
  have hψe : ψ = ∑ k, b.repr ⟨ψ, hψ⟩ k • (b k : Module.Dual (ZMod 2) (Fin r → ZMod 2)) := by
    have := congrArg Subtype.val hrep
    rw [Submodule.coe_sum] at this
    simpa using this.symm
  rw [hψe, LinearMap.coe_sum, Finset.sum_apply]
  refine Finset.sum_eq_zero (fun k _ => ?_)
  rw [LinearMap.smul_apply, hb k, smul_zero]

/-- **Small image ⇒ odd span at most three.** If `|S(A)| ≤ 8`, then `OddSpanLeThree Γ L U` holds
for every subspace `U`. -/
theorem oddSpanLeThree_of_card_range_le (Γ : GramData c) (L : LiftedAction Γ.G r)
    (h8 : Nat.card (Set.range L.S) ≤ 8) (U : Submodule (ZMod 2) (Fin c → ZMod 2)) :
    R71.OddSpanLeThree Γ L U := by
  classical
  have hcard := card_eq_kernel_mul_image L
  have hK : Nat.card {a // L.S a = 1} = 2 ^ Module.finrank (ZMod 2) (kerSub L) := by
    have e : Nat.card {a // L.S a = 1} = Nat.card (kerSub L) := rfl
    rw [e, Nat.card_eq_fintype_card, Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]
  rw [hK] at hcard
  have hle : 2 ^ r ≤ 2 ^ (Module.finrank (ZMod 2) (kerSub L) + 3) := by
    rw [hcard, pow_add]
    exact Nat.mul_le_mul_left _ (by simpa using h8)
  have hr := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hle
  obtain ⟨g, hg⟩ := exists_three_dot (kerSub L) hr
  refine ⟨g, fun x _ _ _ a ha => ?_⟩
  have h1 : L.S a = 1 := hg a ha
  rw [h1, Matrix.one_mulVec]

/-- **At `c = 8` and `δ = 2` the odd span is at most three**, for every `U` (no stability needed):
`r ≤ 5` on `E₈` (`R13.rank_le_five_of_gramData8`) and `k = 2` give `|S(A)| = 2^{r−2} ≤ 8`. -/
theorem oddSpanLeThree_of_c8 (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (hδ : 8 / 2 - k = 2) (U : Submodule (ZMod 2) (Fin 8 → ZMod 2)) :
    R71.OddSpanLeThree Γ L U := by
  apply oddSpanLeThree_of_card_range_le Γ L _ U
  have hr := R13.rank_le_five_of_gramData8 Γ L F hT
  have hcard := card_eq_kernel_mul_image L
  rw [hk] at hcard
  have hk2 : k = 2 := by omega
  subst hk2
  have h32 : 4 * Nat.card (Set.range L.S) ≤ 4 * 8 := by
    rw [← show (2 : ℕ) ^ 2 = 4 by norm_num, ← hcard]
    calc 2 ^ r ≤ 2 ^ 5 := Nat.pow_le_pow_right (by norm_num) hr
      _ = 4 * 8 := by norm_num
  omega

end R72
end B905.LatticeL
