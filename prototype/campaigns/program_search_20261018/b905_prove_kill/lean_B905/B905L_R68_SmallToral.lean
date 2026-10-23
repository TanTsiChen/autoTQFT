import B905L_R62_Rigid
import B905L_R65_Lagrangian


/-!
# Round 68, front B: Statement L when the toral part is small

Notation: `|K| = 2^k` with `K = {a | S_a = 1}` (toral rank `t = k`), deficiency `δ = c/2 − k`,
`e = log₂ |S(A)|`. Statement L (`8 r ≤ 5 c`) is equivalent to `e ≤ c/8 + δ`.

* `exists_basis_plusLat`, `exists_basis_minusLat`: `ℤ`-bases of `Λ^{±S_a}` always exist
  (from `exists_fixed_basis`).
* `card_range_le_half_of_minusRigid`: in the minus-rigid case (ii), `|S(A)| ≤ 2^{c/2}` for even `c`
  (from R62 `card_range_sq_le_of_minusRigid`, without the `FixBasis` hypotheses).
* **`L_of_minusRigid_of_toral_le`**: in case (ii), `8 t ≤ c` (i.e. `t ≤ c/8`, `δ ≥ 3c/8`) ⇒ L.
* **`L_of_minusRigid_of_toral_trivial`**: in case (ii), `t = 0` (no nonzero element acts
  trivially on `Λ`) ⇒ L.
* `L_of_toral_le_of_image_le`: the general form: if `|S(A)| ≤ 2^E` and `8 t + 8 E ≤ 5 c` then L.
-/

open Matrix

namespace B905.LatticeL
namespace R68

open K11 R60 R61 R62 R65

variable {c r : ℕ}

section Bases

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

/-- `Λ^{S_a}` has a `ℤ`-basis. -/
theorem exists_basis_plusLat (a : Fin r → ZMod 2) :
    ∃ (m : ℕ), Nonempty (FixBasis L 0 (plusLat L a) m) := by
  obtain ⟨d, U, hU, hspan, hind⟩ := R8.exists_fixed_basis (L.S a)
  have hmem : ∀ y, U *ᵥ y ∈ plusLat L a := by
    intro y
    show L.S a *ᵥ (U *ᵥ y) = U *ᵥ y
    have h1 : (L.S a - 1) *ᵥ (U *ᵥ y) = 0 := by
      rw [Matrix.mulVec_mulVec, hU, Matrix.zero_mulVec]
    rw [Matrix.sub_mulVec, Matrix.one_mulVec, sub_eq_zero] at h1
    exact h1
  refine ⟨d, ⟨FixBasis.piece0 L (plusLat L a) U hmem (fun x hx => hspan x ?_) hind⟩⟩
  have hx' : L.S a *ᵥ x = x := hx
  rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx', sub_self]

/-- `Λ^{−S_a}` has a `ℤ`-basis. -/
theorem exists_basis_minusLat (a : Fin r → ZMod 2) :
    ∃ (m : ℕ), Nonempty (FixBasis L 0 (minusLat L a) m) := by
  obtain ⟨d, U, hU, hspan, hind⟩ := R8.exists_fixed_basis (-L.S a)
  have hmem : ∀ y, U *ᵥ y ∈ minusLat L a := by
    intro y
    show L.S a *ᵥ (U *ᵥ y) = -(U *ᵥ y)
    have h1 : (-L.S a - 1) *ᵥ (U *ᵥ y) = 0 := by
      rw [Matrix.mulVec_mulVec, hU, Matrix.zero_mulVec]
    rw [Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.neg_mulVec, sub_eq_zero] at h1
    rw [← neg_neg (L.S a *ᵥ (U *ᵥ y)), h1]
  refine ⟨d, ⟨FixBasis.piece0 L (minusLat L a) U hmem (fun x hx => hspan x ?_) hind⟩⟩
  have hx' : L.S a *ᵥ x = -x := hx
  rw [Matrix.sub_mulVec, Matrix.one_mulVec, Matrix.neg_mulVec, hx', neg_neg, sub_self]

end Bases

/-- The image of `S` has order a power of two. -/
theorem card_range_eq_two_pow {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    ∃ e, Nat.card (Set.range L.S) = 2 ^ e := by
  have hr' := card_eq_kernel_mul_image L
  have hdvd : Nat.card (Set.range L.S) ∣ 2 ^ r :=
    ⟨Nat.card {a // L.S a = 1}, by rw [hr']; ring⟩
  obtain ⟨b, -, hb⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 hdvd
  exact ⟨b, hb⟩

/-- **Case (ii) image bound.** If the action is minus-rigid and `c` is even, then
`|S(A)| ≤ 2^{c/2}`, i.e. `e ≤ c/2`. -/
theorem card_range_le_half_of_minusRigid {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (hc2 : 2 ∣ c) (hR : MinusRigid L) :
    Nat.card (Set.range L.S) ≤ 2 ^ (c / 2) := by
  obtain ⟨e, he⟩ := card_range_eq_two_pow L
  by_cases hall : ∀ a, L.S a = 1
  · have h1 : Nat.card (Set.range L.S) ≤ 1 := by
      have hsub : Set.range L.S ⊆ {1} := by
        rintro _ ⟨a, rfl⟩
        exact hall a
      have := Nat.card_mono (Set.finite_singleton _) hsub
      simpa using this
    exact h1.trans (Nat.one_le_two_pow)
  push_neg at hall
  obtain ⟨a, ha⟩ := hall
  obtain ⟨cp, ⟨Vp⟩⟩ := exists_basis_plusLat L a
  obtain ⟨cm, ⟨Vm⟩⟩ := exists_basis_minusLat L a
  have hsq := card_range_sq_le_of_minusRigid L hR ha Vp Vm
  rw [he, ← pow_mul] at hsq
  have h2 : e * 2 ≤ c + 1 := (Nat.pow_le_pow_iff_right (by norm_num)).1 hsq
  rw [he]
  exact Nat.pow_le_pow_right (by norm_num) (by omega)

/-- **General small-toral criterion.** If `|K| = 2^k`, `|S(A)| ≤ 2^E` and `8k + 8E ≤ 5c`, then
`8 r ≤ 5 c`. -/
theorem L_of_toral_le_of_image_le (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k E : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hE : Nat.card (Set.range L.S) ≤ 2 ^ E)
    (hkE : 8 * k + 8 * E ≤ 5 * c) : 8 * r ≤ 5 * c := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have hkc : k * 2 ≤ c := (Nat.pow_le_pow_iff_right (by norm_num)).1 hK
  exact L_of_image_le_deficiency h8 Γ L F hT hk hE (by omega)

/-- **Front B, case (ii).** A minus-rigid type-zero action whose toral rank `t` satisfies
`8 t ≤ c` (i.e. `t ≤ c/8`, equivalently `δ ≥ 3c/8`) satisfies Statement L. -/
theorem L_of_minusRigid_of_toral_le (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) (hR : MinusRigid L) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hkc : 8 * k ≤ c) : 8 * r ≤ 5 * c := by
  have hc2 : 2 ∣ c := (show (2 : ℕ) ∣ 8 by norm_num).trans h8
  refine L_of_toral_le_of_image_le h8 Γ L F hT hk
    (card_range_le_half_of_minusRigid L hc2 hR) ?_
  obtain ⟨m, rfl⟩ := h8
  omega

/-- **Front B, `t = 0` in case (ii).** If no nonzero element acts trivially on `Λ` and the
action is minus-rigid, then Statement L holds. -/
theorem L_of_minusRigid_of_toral_trivial (h8 : 8 ∣ c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hR : MinusRigid L) (hK : ∀ a, L.S a = 1 → a = 0) : 8 * r ≤ 5 * c := by
  have hk : Nat.card {a // L.S a = 1} = 2 ^ 0 := by
    rw [pow_zero, Nat.card_eq_one_iff_unique]
    refine ⟨⟨fun x y => Subtype.ext ((hK x.1 x.2).trans (hK y.1 y.2).symm)⟩,
      ⟨⟨0, L.S_zero⟩⟩⟩
  exact L_of_minusRigid_of_toral_le h8 Γ L F hT hR hk (by omega)

end R68
end B905.LatticeL
