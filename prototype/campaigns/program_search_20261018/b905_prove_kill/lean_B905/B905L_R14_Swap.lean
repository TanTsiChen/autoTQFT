import B905L_R14_Product
import B905L_R10_Blocks

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 14 (part 3): two blocks with a block swap

For a lattice `Λ₁ ⊥ Λ₂` of two rank-8 blocks (`IsBlockGram8` with `t = 2`):

* `block_dichotomy`: every isometry either preserves both blocks or swaps them
  (from `isometry_permutes_blocks`).
* `rank_le_of_swap`: if some `S_g` swaps the blocks, then `r ≤ 1 + r₁`, where `r₁` is the rank of
  a *faithful* lifted action on the rank-8 lattice `Λ₁` (the action of the block-preserving
  subgroup on `Λ₁`). No type-zero hypothesis is used.
* Hence, under the single-block rank bound `E8RankBound` ("every lifted action on a rank-8 even
  unimodular lattice has `r ≤ 9`", the 2-rank of `Aut(V_{E₈}) = E₈(ℂ)`), every action with a swap
  has `r ≤ 10`, and `LHoldsOnBlocks8 2` follows from `E8RankBound` together with the
  block-preserving case (`LHoldsOnBlocks8_two_of_rankBound`).
-/

open Matrix

namespace B905.LatticeL
namespace R14

open K11 R8

/-- The isometry `S` of a two-block lattice swaps the blocks: all entries inside a block vanish. -/
def IsSwap2 (S : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ) : Prop :=
  ∀ i j : Fin (8 * 2), i.val / 8 = j.val / 8 → S i j = 0

/-- **Every isometry of a two-block lattice preserves or swaps the blocks.** -/
theorem block_dichotomy (Γ : GramData (8 * 2)) (hG : R9.IsBlockGram8 Γ.G)
    (S : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ) (hiso : Sᵀ * Γ.G * S = Γ.G) :
    R9.IsBlockGram8 S ∨ IsSwap2 S := by
  obtain ⟨σ, hσ⟩ := R10.isometry_permutes_blocks (t := 2) hG hiso
  have key : ∀ (k j : Fin (8 * 2)) (i : Fin 2), j.val / 8 = i.val → k.val / 8 ≠ (σ i).val →
      S k j = 0 := by
    intro k j i hj hk
    have h := congrFun (congrFun (hσ i) k) j
    simp only [R10.blockProj, Matrix.mul_diagonal, Matrix.diagonal_mul, hj, if_true, mul_one,
      if_neg hk, zero_mul] at h
    exact h
  have hj2 : ∀ j : Fin (8 * 2), j.val / 8 < 2 := fun j => by have := j.2; omega
  rcases Fin.exists_fin_two.mp ⟨σ 0, rfl⟩ with h0 | h0
  · have h1 : σ 1 = 1 := by
      rcases Fin.exists_fin_two.mp ⟨σ 1, rfl⟩ with h1 | h1
      · exact absurd (σ.injective (h1.trans h0.symm)) (by decide)
      · exact h1
    left
    intro k j hkj
    apply key k j ⟨j.val / 8, hj2 j⟩ rfl
    have : σ ⟨j.val / 8, hj2 j⟩ = ⟨j.val / 8, hj2 j⟩ := by
      rcases Fin.exists_fin_two.mp ⟨(⟨j.val / 8, hj2 j⟩ : Fin 2), rfl⟩ with h | h
      · rw [h, h0]
      · rw [h, h1]
    rw [this]
    exact hkj
  · have h1 : σ 1 = 0 := by
      rcases Fin.exists_fin_two.mp ⟨σ 1, rfl⟩ with h1 | h1
      · exact h1
      · exact absurd (σ.injective (h1.trans h0.symm)) (by decide)
    right
    intro k j hkj
    apply key k j ⟨j.val / 8, hj2 j⟩ rfl
    rcases Fin.exists_fin_two.mp ⟨(⟨j.val / 8, hj2 j⟩ : Fin 2), rfl⟩ with h | h
    · rw [h, h0]
      have := congrArg Fin.val h
      simp only [Fin.val_zero] at this
      simp only [Fin.val_one]
      omega
    · rw [h, h1]
      have := congrArg Fin.val h
      simp only [Fin.val_one] at this
      simp only [Fin.val_zero]
      omega

lemma blockGram8_mul {t : ℕ} {A B : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    (hA : R9.IsBlockGram8 A) (hB : R9.IsBlockGram8 B) : R9.IsBlockGram8 (A * B) := by
  intro i j hij
  simp only [Matrix.mul_apply]
  refine Finset.sum_eq_zero (fun k _ => ?_)
  by_cases hk : i.val / 8 = k.val / 8
  · rw [hB k j (by rw [← hk]; exact hij), mul_zero]
  · rw [hA i k hk, zero_mul]

lemma blockGram8_one {t : ℕ} : R9.IsBlockGram8 (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) := by
  intro i j hij
  rw [Matrix.one_apply_ne]
  intro h; exact hij (by rw [h])

lemma swap_mul_swap {A B : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ} (hA : IsSwap2 A)
    (hB : IsSwap2 B) : R9.IsBlockGram8 (A * B) := by
  intro i j hij
  simp only [Matrix.mul_apply]
  refine Finset.sum_eq_zero (fun k _ => ?_)
  by_cases hk : i.val / 8 = k.val / 8
  · rw [hA i k hk, zero_mul]
  · have hi := i.2; have hj := j.2; have hk2 := k.2
    rw [hB k j (by omega), mul_zero]

/-- The subgroup of elements preserving both blocks. -/
def presSub {r : ℕ} {G : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ} (L : LiftedAction G r) :
    Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | R9.IsBlockGram8 (L.S a)}
  zero_mem' := by
    show R9.IsBlockGram8 (L.S 0)
    rw [L.S_zero]; exact blockGram8_one
  add_mem' := by
    intro a b ha hb
    show R9.IsBlockGram8 (L.S (a + b))
    rw [L.S_add]; exact blockGram8_mul ha hb
  smul_mem' := by
    intro x a ha
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) x with rfl | rfl
    · rw [zero_smul]
      show R9.IsBlockGram8 (L.S 0)
      rw [L.S_zero]; exact blockGram8_one
    · rw [one_smul]; exact ha

/-- **Faithfulness on the first block.** If `g` swaps the blocks and `a` preserves them, acting
trivially (isometry and phases) on the first block, then `a = 0`. -/
lemma trivial_of_swap {r : ℕ} (Γ : GramData (8 * 2)) (L : LiftedAction Γ.G r)
    (g a : Fin r → ZMod 2) (hg : IsSwap2 (L.S g)) (ha : R9.IsBlockGram8 (L.S a))
    (hU : ∀ i j : Fin (8 * 2), i.val < 8 → j.val < 8 → L.S a i j = (1 : Matrix _ _ ℤ) i j)
    (ht : ∀ i : Fin (8 * 2), i.val < 8 → L.t a i = 0) : a = 0 := by
  have hcomm : L.S g * L.S a = L.S a * L.S g := by rw [← L.S_add, ← L.S_add, add_comm]
  have hgg : L.S g * L.S g = 1 := by rw [← L.S_add, add_self_fun, L.S_zero]
  -- `S_a` fixes the first block columnwise
  have hcolU : ∀ k m : Fin (8 * 2), m.val < 8 → L.S a k m = (1 : Matrix _ _ ℤ) k m := by
    intro k m hm
    by_cases hk : k.val < 8
    · exact hU k m hk hm
    · rw [ha k m (by omega), Matrix.one_apply_ne]
      intro h; rw [h] at hk; exact hk hm
  -- `S_a S_g = S_g` on the columns of the second block
  have hAG : ∀ l j : Fin (8 * 2), 8 ≤ j.val → (L.S a * L.S g) l j = L.S g l j := by
    intro l j hj
    have e : ∀ m, L.S a l m * L.S g m j = (1 : Matrix _ _ ℤ) l m * L.S g m j := by
      intro m
      by_cases hm : m.val < 8
      · rw [hcolU l m hm]
      · rw [hg m j (by have := m.2; have := j.2; omega), mul_zero, mul_zero]
    rw [Matrix.mul_apply, Finset.sum_congr rfl (fun m _ => e m), ← Matrix.mul_apply,
      Matrix.one_mul]
  have hS1 : L.S a = 1 := by
    ext k j
    by_cases hj : j.val < 8
    · exact hcolU k j hj
    · have e1 : L.S a = L.S g * (L.S a * L.S g) := by
        rw [← hcomm, ← Matrix.mul_assoc, hgg, Matrix.one_mul]
      rw [e1, Matrix.mul_apply]
      have e2 : ∀ l, L.S g k l * (L.S a * L.S g) l j = L.S g k l * L.S g l j := by
        intro l; rw [hAG l j (by omega)]
      rw [Finset.sum_congr rfl (fun l _ => e2 l), ← Matrix.mul_apply, hgg]
  -- the phases vanish
  have ht0 : L.t a = 0 := by
    funext j
    by_cases hj : j.val < 8
    · exact ht j hj
    · have c1 := L.cocycle a g j
      have c2 := L.cocycle g a j
      rw [add_comm g a] at c2
      rw [hS1, Fbit_one] at c1
      rw [hS1, Fbit_basis] at c2
      have hsum : ∑ k, L.t a k * ((L.S g k j : ℤ) : ZMod (2 ^ (r + 1))) = 0 := by
        refine Finset.sum_eq_zero (fun k _ => ?_)
        by_cases hk : k.val < 8
        · rw [ht k hk, zero_mul]
        · rw [hg k j (by have := k.2; have := j.2; omega), Int.cast_zero, mul_zero]
      have hsum2 : ∑ k, L.t g k * (((1 : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ) k j : ℤ) :
          ZMod (2 ^ (r + 1))) = L.t g j := by
        rw [Finset.sum_eq_single j]
        · rw [Matrix.one_apply_eq, Int.cast_one, mul_one]
        · intro k _ hk; rw [Matrix.one_apply_ne hk, Int.cast_zero, mul_zero]
        · intro h; exact absurd (Finset.mem_univ j) h
      rw [hsum] at c1
      rw [hsum2] at c2
      simp only [ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero] at c1 c2
      rw [Pi.zero_apply]
      have := c1.symm.trans c2
      calc L.t a j = L.t a j + L.t g j - L.t g j := by ring
        _ = 0 := by rw [← this]; ring
  exact L.faithful a hS1 ht0

/-- **The swap case reduces to one block.** If some element swaps the two blocks, then
`r ≤ 1 + r₁` where `r₁` is the rank of a lifted action on the first block (a rank-8
`GramData`). -/
theorem rank_le_of_swap (Γ : GramData (8 * 2)) (hG : R9.IsBlockGram8 Γ.G) {r : ℕ}
    (L : LiftedAction Γ.G r) (hswap : ∃ g, ¬ R9.IsBlockGram8 (L.S g)) :
    ∃ (r₁ : ℕ) (Γ₁ : GramData 8), Nonempty (LiftedAction Γ₁.G r₁) ∧ r ≤ r₁ + 1 := by
  classical
  obtain ⟨g, hg0⟩ := hswap
  have hg : IsSwap2 (L.S g) := (block_dichotomy Γ hG (L.S g) (L.isometry g)).resolve_left hg0
  have hG' : IsBlockDiag (8 * 1) 8 (8 * 1) 8 Γ.G := isBlockDiag_of_blockGram8 (t := 1) Γ.G hG
  set P := presSub L with hP
  -- `P ⊔ span{g} = ⊤`
  have htop : P ⊔ Submodule.span (ZMod 2) {g} = ⊤ := by
    rw [eq_top_iff]
    intro a _
    by_cases ha : a ∈ P
    · exact Submodule.mem_sup_left ha
    · have hsa : IsSwap2 (L.S a) :=
        (block_dichotomy Γ hG (L.S a) (L.isometry a)).resolve_left ha
      have hag : a + g ∈ P := by
        show R9.IsBlockGram8 (L.S (a + g))
        rw [L.S_add]; exact swap_mul_swap hsa hg
      have : a = (a + g) + g := by rw [add_assoc, add_self_fun, add_zero]
      rw [this]
      exact Submodule.add_mem_sup hag (Submodule.mem_span_singleton_self g)
  have hdim : r ≤ Module.finrank (ZMod 2) P + 1 := by
    have h1 := Submodule.finrank_add_le_finrank_add_finrank P (Submodule.span (ZMod 2) {g})
    rw [htop, finrank_top, Module.finrank_fin_fun] at h1
    have hgne : g ≠ 0 := by
      rintro rfl
      exact hg0 (by rw [L.S_zero]; exact blockGram8_one)
    have h2 := finrank_span_singleton (K := ZMod 2) hgne
    omega
  -- restrict to `P` and project to the first block
  set r0 := Module.finrank (ZMod 2) P
  let bP : Module.Basis (Fin r0) (ZMod 2) P := Module.finBasisOfFinrankEq (ZMod 2) P rfl
  let ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    P.subtype ∘ₗ bP.equivFun.symm.toLinearMap
  have hι : Function.Injective ι := by
    intro x y hxy
    exact bP.equivFun.symm.injective (Subtype.ext hxy)
  have hιP : ∀ a, ι a ∈ P := fun a => (bP.equivFun.symm a).2
  let L0 := restrictSub ι L hι
  have hSb : ∀ a, IsBlockDiag (8 * 1) 8 (8 * 1) 8 (L0.S a) :=
    fun a => isBlockDiag_of_blockGram8 (t := 1) (L.S (ι a)) (hιP a)
  have hfaith : ∀ a, subU (8 * 1) 8 (8 * 1) 8 (L0.S a) = 1 →
      (∀ i, L0.t a (Fin.castAdd 8 i) = 0) → a = 0 := by
    intro a hS1 ht
    apply hι
    rw [map_zero]
    apply trivial_of_swap Γ L g (ι a) hg (hιP a)
    · intro i j hi hj
      have := congrFun (congrFun hS1 ⟨i.val, hi⟩) ⟨j.val, hj⟩
      simp only [subU, Matrix.of_apply] at this
      have ei : (Fin.castAdd 8 (⟨i.val, hi⟩ : Fin (8 * 1)) : Fin (8 * 1 + 8)) = i := Fin.ext rfl
      have ej : (Fin.castAdd 8 (⟨j.val, hj⟩ : Fin (8 * 1)) : Fin (8 * 1 + 8)) = j := Fin.ext rfl
      rw [ei, ej] at this
      refine this.trans ?_
      by_cases hij : i = j
      · subst hij; simp
      · rw [Matrix.one_apply_ne hij, Matrix.one_apply_ne]
        intro h; exact hij (Fin.ext (by simpa using congrArg Fin.val h))
    · intro i hi
      have hti := ht ⟨i.val, hi⟩
      change ((nZ ι L a (Fin.castAdd 8 ⟨i.val, hi⟩) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 at hti
      have ei : (Fin.castAdd 8 (⟨i.val, hi⟩ : Fin (8 * 1)) : Fin (8 * 1 + 8)) = i := Fin.ext rfl
      rw [ei] at hti
      have hn := two_pow_mul_nZ ι L a i
      have hnum : numZ ι L a i = 2 ^ r0 * tZ L (ι a) i := by
        have := numZ_castAdd (n := 8 * 1) (m := 8) ι L a (hSb a) hS1 ⟨i.val, hi⟩
        rwa [ei] at this
      rw [hnum] at hn
      obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).1 hti
      rw [← cast_tZ]
      apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).2
      refine ⟨k, ?_⟩
      have hpos : (2 ^ r0 : ℤ) ≠ 0 := by positivity
      apply mul_left_cancel₀ hpos
      rw [← hn, hk]
      push_cast
      ring
  exact ⟨r0, gramU Γ hG', ⟨projU Γ hG' L0 hSb hfaith⟩, hdim⟩

/-- **The single-block rank bound**: every lifted action (no type-zero hypothesis) on an even
unimodular positive definite lattice of rank 8 has rank `≤ 9`. This is the 2-rank of
`Aut(V_{E₈}) = E₈(ℂ)`; it is *not* proved in this project and is used only as a hypothesis. -/
def E8RankBound : Prop := ∀ (r : ℕ) (Γ : GramData 8), Nonempty (LiftedAction Γ.G r) → r ≤ 9

/-- **Swap case of `t = 2`, assuming `E8RankBound`**: `r ≤ 10`. -/
theorem rank_le_ten_of_swap (hB : E8RankBound) (Γ : GramData (8 * 2))
    (hG : R9.IsBlockGram8 Γ.G) {r : ℕ} (L : LiftedAction Γ.G r)
    (hswap : ∃ g, ¬ R9.IsBlockGram8 (L.S g)) : r ≤ 10 := by
  obtain ⟨r₁, Γ₁, hL₁, hr⟩ := rank_le_of_swap Γ hG L hswap
  have := hB r₁ Γ₁ hL₁
  omega

/-- **`LHoldsOnBlocks8 2` from the single-block rank bound and the block-preserving case.** -/
theorem LHoldsOnBlocks8_two_of_rankBound (hB : E8RankBound)
    (hBP : ∀ (r : ℕ) (Γ : GramData (8 * 2)), R9.IsBlockGram8 Γ.G →
      ∀ (L : LiftedAction Γ.G r) (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) →
      (∀ a, R9.IsBlockGram8 (L.S a)) → 8 * r ≤ 5 * (8 * 2)) :
    R9.LHoldsOnBlocks8 2 := by
  intro r _ _ Γ hG L F hT
  by_cases hpres : ∀ a, R9.IsBlockGram8 (L.S a)
  · exact hBP r Γ hG L F hT hpres
  · push_neg at hpres
    have := rank_le_ten_of_swap hB Γ hG L hpres
    omega

end R14
end B905.LatticeL
