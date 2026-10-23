import B905L_R71_ZCoset


/-!
# Round 71, front B: the deficiency-two assembly with a three-dimensional odd span

R70's `L_of_defect_le_two_of_not_both_span` needs, at `δ = 2`, that the two odd classes do not
both span two dimensions. R71's explicit action `LB` (`B905L_R71_BothCounter`) shows that both
classes **can** span two dimensions in a stable Lagrangian; there the four odd characters span
only three dimensions. The count only needs this weaker property.

* `OddSpanLeThree Γ L U`: the characters of the odd simultaneous eigenvectors of `preLat U` lie in
  a space spanned by three characters `g₀, g₁, g₂` (every `a` with `gᵢ · a = 0` fixes every odd
  eigenvector).
* `card_range_le_of_oddSpan_three`: for a stable Lagrangian `U` with `OddSpanLeThree`,
  `|S(A)| ≤ 2^{c/8 + 2}` (the even pieces give `2^{c/8 − 1}` when odd vectors exist, the odd ones
  at most `2³`).
* `L_of_oddSpan_three`: hence Statement L for every deficiency `δ ≥ 2`.
* **`L_of_defect_le_two_of_span_three`**: Statement L at `δ ≤ 2`, assuming at `δ = 2` a stable
  Lagrangian (G1)+(G2) whose odd characters span at most three dimensions.
-/

open Matrix

namespace B905.LatticeL
namespace R71

open K11 R61 R63 R64 R65 R68 R70

variable {c r : ℕ}

section Assembly

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **The odd characters span at most three dimensions**: there are characters `g₀, g₁, g₂` such
that every `a` with `gᵢ · a = 0` (all `i`) fixes every odd simultaneous eigenvector of
`preLat U`. -/
def OddSpanLeThree (U : Submodule (ZMod 2) (Fin c → ZMod 2)) : Prop :=
  ∃ g : Fin 3 → Fin r → ZMod 2, ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
    (∀ h, L.S h *ᵥ x = x ∨ L.S h *ᵥ x = -x) → ∀ a, (∀ i, g i ⬝ᵥ a = 0) → L.S a *ᵥ x = x

lemma zmod2_eq_of_add_eq_zero {u v : ZMod 2} (h : u + v = 0) : u = v := by
  rcases R70.zmod2_cases u with rfl | rfl <;> rcases R70.zmod2_cases v with rfl | rfl
  · rfl
  · exact absurd h (by decide)
  · exact absurd h (by decide)
  · rfl

/-- **The image bound from a three-dimensional odd span.** -/
theorem card_range_le_of_oddSpan_three (h8 : 8 ∣ c)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (hsp : OddSpanLeThree Γ L U) :
    Nat.card (Set.range L.S) ≤ 2 ^ (c / 8 + 2) := by
  classical
  obtain ⟨g, hg⟩ := hsp
  have hUk : 2 * Module.finrank (ZMod 2) U = c := by
    have := finrank_add_finrank_orth Γ U
    rw [hUorth] at this
    omega
  have hN2 : ∀ v ∈ preLat Γ U, ∀ w ∈ preLat Γ U, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) :=
    fun v hv w hw => two_dvd_of_mem Γ U hUorth v w hv hw
  have hidx : Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) ^ 2 = 2 ^ c := by
    rw [card_quot_preLat, ← pow_mul]; congr 1; omega
  have hproj : ∀ a, ∀ v ∈ preLat Γ U, ∃ w ∈ preLat Γ U, v + L.S a *ᵥ v = (2 : ℤ) • w := by
    intro a v hv
    obtain ⟨p, hp, he⟩ := hstab a v hv
    exact ⟨p, hp, he⟩
  obtain ⟨E, O, -, hdet, hE8, hO8, hOx⟩ := halfProj_odd_decomp Γ L.S L.isometry L.S_zero
    L.S_add h8 (preLat Γ U) hN2 hidx hproj
  let fE : (Fin r → ZMod 2) → (E → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hfE : Nat.card (Set.range fE) ≤ 2 ^ E.card := by
    have := Nat.card_le_card_of_injective (fun x : Set.range fE => x.1) Subtype.val_injective
    rwa [Nat.card_eq_fintype_card (α := E → ZMod 2), Fintype.card_fun, ZMod.card,
      Fintype.card_coe] at this
  let fG : (Fin r → ZMod 2) → (Fin 3 → ZMod 2) := fun a i => g i ⬝ᵥ a
  have hfG : Nat.card (Set.range fG) ≤ 2 ^ 3 := by
    have := Nat.card_le_card_of_injective (fun x : Set.range fG => x.1) Subtype.val_injective
    rwa [Nat.card_eq_fintype_card (α := Fin 3 → ZMod 2), Fintype.card_fun, ZMod.card,
      Fintype.card_fin] at this
  by_cases hO : O.Nonempty
  · have hEc : E.card + 1 ≤ c / 8 := by have := hO8 hO; omega
    have hdetO : ∀ a b, fG a = fG b → ∀ l ∈ O, l ⬝ᵥ a = l ⬝ᵥ b := by
      intro a b hab l hl
      obtain ⟨x, hxN, hxS, hx4⟩ := hOx l hl
      have heig : ∀ h, L.S h *ᵥ x = x ∨ L.S h *ᵥ x = -x := by
        intro h
        rw [hxS h, charSign]
        split_ifs
        · left; rw [one_smul]
        · right; rw [neg_one_smul]
      have hab' : ∀ i, g i ⬝ᵥ (a + b) = 0 := by
        intro i
        have := congrFun hab i
        simp only [fG] at this
        rw [dotProduct_add, this]
        rcases R70.zmod2_cases (g i ⬝ᵥ b) with h | h <;> rw [h] <;> decide
      have hfix := hg x hxN hx4 heig (a + b) hab'
      have hl0 : l ⬝ᵥ (a + b) = 0 := by
        by_contra hne
        rw [hxS, charSign, if_neg hne, neg_one_smul] at hfix
        apply ne_zero_of_odd Γ hx4
        exact eq_zero_of_eq_neg hfix.symm
      rw [dotProduct_add] at hl0
      exact zmod2_eq_of_add_eq_zero hl0
    have hcount := card_range_le_mul L.S fE fG (fun a b h1 h2 => hdet a b
      (fun l hl => congrFun h1 ⟨l, hl⟩) (hdetO a b h2))
    calc Nat.card (Set.range L.S) ≤ Nat.card (Set.range fE) * Nat.card (Set.range fG) := hcount
      _ ≤ 2 ^ E.card * 2 ^ 3 := Nat.mul_le_mul hfE hfG
      _ = 2 ^ (E.card + 3) := by rw [pow_add]
      _ ≤ 2 ^ (c / 8 + 2) := Nat.pow_le_pow_right (by norm_num) (by omega)
  · rw [Finset.not_nonempty_iff_eq_empty] at hO
    have hcount := card_range_le_mul L.S fE (fun _ => ()) (fun a b h1 _ => hdet a b
      (fun l hl => congrFun h1 ⟨l, hl⟩)
      (fun l hl => by rw [hO] at hl; exact absurd hl (Finset.notMem_empty _)))
    have hU1 : Nat.card (Set.range (fun _ : Fin r → ZMod 2 => ())) ≤ 1 := by
      have := Nat.card_le_card_of_injective (fun x : Set.range (fun _ : Fin r → ZMod 2 => ()) =>
        x.1) Subtype.val_injective
      rwa [Nat.card_unique (α := Unit)] at this
    have hEc : E.card ≤ c / 8 := by omega
    calc Nat.card (Set.range L.S)
        ≤ Nat.card (Set.range fE) * Nat.card (Set.range (fun _ : Fin r → ZMod 2 => ())) := hcount
      _ ≤ 2 ^ E.card * 1 := Nat.mul_le_mul hfE hU1
      _ ≤ 2 ^ (c / 8 + 2) := by
        rw [mul_one]; exact Nat.pow_le_pow_right (by norm_num) (by omega)

/-- **Statement L for `δ ≥ 2` from a three-dimensional odd span.** -/
theorem L_of_oddSpan_three (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : 2 ≤ c / 2 - k)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (hsp : OddSpanLeThree Γ L U) : 8 * r ≤ 5 * c := by
  have h8 := eight_dvd_rank_of_even_unimodular Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one
  exact L_of_image_le_deficiency h8 Γ L F hT hk
    (card_range_le_of_oddSpan_three Γ L h8 U hUorth hstab hsp) (by omega)

/-- **Statement L at deficiency `≤ 2`, given (G1)+(G2) and a three-dimensional odd span.**
Every type-zero action with `δ = c/2 − k ≤ 2` satisfies `8 r ≤ 5 c`, provided that, when `δ = 2`,
there is a stable Lagrangian `U` (`U^⊥ = U`, `preLat U` half-projector stable) whose odd
characters span at most three dimensions. Unlike R70's `L_of_defect_le_two_of_not_both_span`, this
hypothesis holds in R71's example `LB`, where both odd classes span two dimensions. -/
theorem L_of_defect_le_two_of_span_three (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c / 2 - k ≤ 2)
    (hG : c / 2 - k = 2 → ∃ U : Submodule (ZMod 2) (Fin c → ZMod 2),
      (bform Γ).orthogonal U = U ∧
      (∀ a, ∀ v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) ∧
      OddSpanLeThree Γ L U) :
    8 * r ≤ 5 * c := by
  have h8 := eight_dvd_rank_of_even_unimodular Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have hkc : k * 2 ≤ c := (Nat.pow_le_pow_iff_right (by norm_num)).1 hK
  by_cases h2 : c / 2 - k = 2
  · obtain ⟨U, hUorth, hstab, hsp⟩ := hG h2
    exact L_of_oddSpan_three Γ L F hT hk (by omega) U hUorth hstab hsp
  · refine R64.L_of_defect_le_one Γ L F hT ?_
    rw [hk, ← pow_mul, show (4 : ℕ) = 2 ^ 2 by norm_num, ← pow_add]
    exact Nat.pow_le_pow_right (by norm_num) (by obtain ⟨m, rfl⟩ := h8; omega)

end Assembly

end R71
end B905.LatticeL
