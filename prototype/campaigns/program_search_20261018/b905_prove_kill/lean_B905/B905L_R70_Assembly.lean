import B905L_R70_Triple


/-!
# Round 70, front A: the deficiency-two assembly with the corrected class hypothesis

R69 observed that `ClassSpanLeOne` cannot hold for *every* class (R67's `L4`/`L5` have a class
spanning two dimensions); what R68's `L_of_defect_le_two_of_span` needs is that **at least one**
of the two odd classes spans at most one dimension.

* `ClassVec Γ L U y x`: `x` is an odd simultaneous eigenvector of `S(A)` in `preLat U`, in the
  class of `y` modulo `M`.
* `ClassSpansTwo Γ L U y`: the class of `y` contains two odd eigenvectors with distinct nonzero
  characters (the class **spans two dimensions**).
* `classSpanLeOne_iff_not_spansTwo`: `ClassSpanLeOne Γ L U y ↔ ¬ ClassSpansTwo Γ L U y`.
* **`L_of_defect_le_two_of_not_both_span`**: Statement L (`8 r ≤ 5 c`) for every type-zero action
  of deficiency `δ = c/2 − k ≤ 2`, given at `δ = 2` a stable Lagrangian `U` ((G1)+(G2)) whose odd
  vectors fall into two classes **that do not both span two dimensions**.
-/

open Matrix

namespace B905.LatticeL
namespace R70

open K11 R61 R63 R64 R65 R68

variable {c r : ℕ}

section Assembly

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- `x` is an odd simultaneous eigenvector of `S(A)` in `preLat U`, in the class of `yi`. -/
def ClassVec (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (yi x : Fin c → ℤ) : Prop :=
  redHom Γ x ∈ U ∧ ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) ∧
    (∀ g, L.S g *ᵥ x = x ∨ L.S g *ᵥ x = -x) ∧ redHom Γ (x + yi) ∈ R39.toralSub L

/-- **The class of `yi` spans two dimensions**: it contains odd eigenvectors `x, x'` with
distinct nonzero characters (some `a` fixes `x` and negates `x'`; some `a'` negates `x`). -/
def ClassSpansTwo (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (yi : Fin c → ℤ) : Prop :=
  ∃ x x' : Fin c → ℤ, ∃ a a' : Fin r → ZMod 2, ClassVec Γ L U yi x ∧ ClassVec Γ L U yi x' ∧
    L.S a *ᵥ x = x ∧ L.S a *ᵥ x' = -x' ∧ L.S a' *ᵥ x = -x

lemma zmod2_cases (w : ZMod 2) : w = 0 ∨ w = 1 := by
  rcases (show ∀ w : ZMod 2, w = 0 ∨ w = 1 by decide) w with h | h
  · exact Or.inl h
  · exact Or.inr h

lemma ne_zero_of_odd {x : Fin c → ℤ} (hx : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) : x ≠ 0 := by
  rintro rfl
  apply hx
  rw [mulVec_zero, dotProduct_zero]
  exact dvd_zero _

lemma eq_zero_of_eq_neg {x : Fin c → ℤ} (h : x = -x) : x = 0 := by
  funext i
  have := congrFun h i
  simp only [Pi.neg_apply] at this
  simp only [Pi.zero_apply]
  omega

open Classical in
/-- The character of an eigenvector `x₀ ≠ 0`: `a ↦ 0` if `S_a x₀ = x₀`, `1` otherwise. -/
noncomputable def charOf (x0 : Fin c → ℤ) (a : Fin r → ZMod 2) : ZMod 2 :=
  if L.S a *ᵥ x0 = x0 then 0 else 1

lemma charOf_eq_zero_iff (x0 : Fin c → ℤ) (a : Fin r → ZMod 2) :
    charOf Γ L x0 a = 0 ↔ L.S a *ᵥ x0 = x0 := by
  unfold charOf
  split_ifs with h
  · exact ⟨fun _ => h, fun _ => rfl⟩
  · exact ⟨fun h1 => absurd h1 (by decide), fun h1 => absurd h1 h⟩

lemma charOf_add {x0 : Fin c → ℤ} (h0 : x0 ≠ 0) (heig : ∀ g, L.S g *ᵥ x0 = x0 ∨ L.S g *ᵥ x0 = -x0)
    (a b : Fin r → ZMod 2) : charOf Γ L x0 (a + b) = charOf Γ L x0 a + charOf Γ L x0 b := by
  have hne : x0 ≠ -x0 := fun h => h0 (eq_zero_of_eq_neg h)
  have hne' : -x0 ≠ x0 := fun h => hne h.symm
  unfold charOf
  rw [S_add_apply]
  rcases heig a with ha | ha <;> rcases heig b with hb | hb
  · simp [ha, hb]
  · rw [hb, mulVec_neg, ha]; simp only [if_neg hne']; decide
  · rw [hb, ha]; simp only [if_neg hne']; decide
  · rw [hb, mulVec_neg, ha, neg_neg]; simp only [if_neg hne']; decide

/-- The character of an eigenvector is a dot-product character `a ↦ f ⬝ᵥ a`. -/
lemma exists_dot_char {x0 : Fin c → ℤ} (h0 : x0 ≠ 0)
    (heig : ∀ g, L.S g *ᵥ x0 = x0 ∨ L.S g *ᵥ x0 = -x0) :
    ∃ f : Fin r → ZMod 2, ∀ a, f ⬝ᵥ a = charOf Γ L x0 a := by
  let g : (Fin r → ZMod 2) →+ ZMod 2 :=
    { toFun := charOf Γ L x0
      map_zero' := (charOf_eq_zero_iff Γ L x0 0).2 (by rw [L.S_zero, one_mulVec])
      map_add' := charOf_add Γ L h0 heig }
  let f : Fin r → ZMod 2 := fun i => g (Pi.single i 1)
  have hsingle : ∀ (i : Fin r) (u : ZMod 2), g (Pi.single i u) = u * f i := by
    intro i u
    rcases zmod2_cases u with rfl | rfl
    · simp
    · simp [f]
  refine ⟨f, fun a => ?_⟩
  show f ⬝ᵥ a = g a
  conv_rhs => rw [← Finset.univ_sum_single a]
  rw [map_sum]
  simp only [dotProduct, hsingle]
  exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)

/-- A class that does not span two dimensions spans at most one. -/
theorem classSpanLeOne_of_not_spansTwo (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (yi : Fin c → ℤ) (h : ¬ ClassSpansTwo Γ L U yi) : ClassSpanLeOne Γ L U yi := by
  by_cases hex : ∃ x0 : Fin c → ℤ, ∃ a0 : Fin r → ZMod 2,
      ClassVec Γ L U yi x0 ∧ L.S a0 *ᵥ x0 = -x0
  · obtain ⟨x0, a0, hx0, ha0⟩ := hex
    obtain ⟨f, hf⟩ := exists_dot_char Γ L (ne_zero_of_odd Γ hx0.2.1) hx0.2.2.1
    refine ⟨f, fun x hxU hx4 hpm hxM a ha => ?_⟩
    have hax0 : L.S a *ᵥ x0 = x0 := (charOf_eq_zero_iff Γ L x0 a).1 (by rw [← hf]; exact ha)
    rcases hpm a with h1 | h1
    · exact h1
    · exact (h ⟨x0, x, a, a0, hx0, ⟨hxU, hx4, hpm, hxM⟩, hax0, h1, ha0⟩).elim
  · refine ⟨0, fun x hxU hx4 hpm hxM a _ => ?_⟩
    rcases hpm a with h1 | h1
    · exact h1
    · exact (hex ⟨x, a, ⟨hxU, hx4, hpm, hxM⟩, h1⟩).elim

/-- A class spanning at most one dimension does not span two. -/
theorem not_spansTwo_of_classSpanLeOne (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (yi : Fin c → ℤ) (h : ClassSpanLeOne Γ L U yi) : ¬ ClassSpansTwo Γ L U yi := by
  obtain ⟨f, hf⟩ := h
  rintro ⟨x, x', a, a', hx, hx', hax, hax', ha'x⟩
  have fx := hf x hx.1 hx.2.1 hx.2.2.1 hx.2.2.2
  have fx' := hf x' hx'.1 hx'.2.1 hx'.2.2.1 hx'.2.2.2
  have h0x := ne_zero_of_odd Γ hx.2.1
  have h0x' := ne_zero_of_odd Γ hx'.2.1
  have hfa : f ⬝ᵥ a = 1 := by
    rcases zmod2_cases (f ⬝ᵥ a) with h1 | h1
    · have := fx' a h1
      rw [hax'] at this
      exact (h0x' (eq_zero_of_eq_neg this.symm)).elim
    · exact h1
  have hfa' : f ⬝ᵥ a' = 1 := by
    rcases zmod2_cases (f ⬝ᵥ a') with h1 | h1
    · have := fx a' h1
      rw [ha'x] at this
      exact (h0x (eq_zero_of_eq_neg this.symm)).elim
    · exact h1
  have hsum : f ⬝ᵥ (a + a') = 0 := by
    rw [dotProduct_add, hfa, hfa']; decide
  have h1 := fx (a + a') hsum
  rw [S_add_apply, ha'x, mulVec_neg, hax] at h1
  exact h0x (eq_zero_of_eq_neg h1.symm)

/-- **`ClassSpanLeOne` is exactly "does not span two dimensions".** -/
theorem classSpanLeOne_iff_not_spansTwo (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (yi : Fin c → ℤ) : ClassSpanLeOne Γ L U yi ↔ ¬ ClassSpansTwo Γ L U yi :=
  ⟨not_spansTwo_of_classSpanLeOne Γ L U yi, classSpanLeOne_of_not_spansTwo Γ L U yi⟩

/-- **Statement L at deficiency `≤ 2` with the corrected class hypothesis.** Every type-zero
action with `δ = c/2 − k ≤ 2` satisfies `8 r ≤ 5 c`, provided that, when `δ = 2`, there is a stable
Lagrangian `U` ((G1)+(G2): `U^⊥ = U`, `preLat U` half-projector stable) whose odd vectors fall into
two classes `y 0`, `y 1` modulo `M` that **do not both span two dimensions**. -/
theorem L_of_defect_le_two_of_not_both_span (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hδ : c / 2 - k ≤ 2)
    (hG : c / 2 - k = 2 → ∃ (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (y : Fin 2 → Fin c → ℤ),
      (bform Γ).orthogonal U = U ∧
      (∀ a, ∀ v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) ∧
      (∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
        ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L) ∧
      ¬ (ClassSpansTwo Γ L U (y 0) ∧ ClassSpansTwo Γ L U (y 1))) :
    8 * r ≤ 5 * c := by
  refine L_of_defect_le_two_of_span Γ L F hT hk hδ (fun h2 => ?_)
  obtain ⟨U, y, h1, h2', h3, h4⟩ := hG h2
  refine ⟨U, y, h1, h2', h3, ?_⟩
  by_cases h0 : ClassSpansTwo Γ L U (y 0)
  · exact Or.inr (classSpanLeOne_of_not_spansTwo Γ L U (y 1) (fun h1' => h4 ⟨h0, h1'⟩))
  · exact Or.inl (classSpanLeOne_of_not_spansTwo Γ L U (y 0) h0)

end Assembly

end R70
end B905.LatticeL
