import B905L

/-! Lean v4.35 port: Mathlib v4.35 finds `AddCommGroup (ZMod 2)` through the simple-nilpotent
instance, which is not reducibly the ring structure; use the ring structure throughout. -/
attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# B905L — Rounds 5 and 6 (continuation of `B905L.lean`)

This file contains every Round 5 and Round 6 declaration. It was split out of `B905L.lean`
(which now ends with the Round 4 material, exactly as before Round 5) so that the new work
lives in its own, smaller file. No statement or definition of `B905L.lean` was changed.
-/

/-! ## Round 5: discriminant-form theory over `F₂`

Part (A) of the Round 5 request, in a purely finite formulation.

* `B905.F2Quad`: quadratic functions `q : V → F₂` on a finite abelian group. Gauss sums
  (`gauss_sq`), maximal totally singular subgroups and their dichotomy (`maxSing_dichotomy`),
  the Arf invariant and the hyperbolicity criterion (`exists_lagrangian_iff_gauss_pos`),
  orthogonal sums (`gauss_osum`, `arf_osum`, `exists_lagrangian_osum_of_neg`), and the
  classification of nondegenerate forms up to isometry by size and Arf invariant
  (`isometric_iff_card_eq_and_arf_eq`).
* `B905.Disc`: the lattice bridge. For a 2-elementary even lattice `D = ℤ^d` (Gram matrix `H`,
  `A = 2H⁻¹` integral of even diagonal; `DualPair`), the discriminant form `D^*/D` is the
  quadratic function `q_A` on `F₂^d` (vanishing on its radical). Even overlattices of `D` inside
  `D^*` correspond to totally singular subgroups (`J_even`, `lamOf_totSing`, `J_lamOf`), even
  unimodular ones to Lagrangians (`evenUnimodular_of_lagrangian`, `lamOf_lagrangian`), so `D`
  has an even unimodular overlattice iff the Gauss sum of `q_A` is positive
  (`exists_evenUnimodular_iff_gauss_pos`). Two pieces with negative Gauss sum glue
  (`exists_evenUnimodular_osumPair_of_neg`). Milgram's signature formula is stated, not proved
  (`MilgramSignClaim`). -/

open Finset

namespace B905.F2Quad

open Classical

/-- The sign `(-1)^a` of a bit, as an integer. -/
def sgn (a : ZMod 2) : ℤ := if a = 0 then 1 else -1

lemma sgn_add (a b : ZMod 2) : sgn (a + b) = sgn a * sgn b := by
  fin_cases a <;> fin_cases b <;> decide

lemma sgn_mul_self (a : ZMod 2) : sgn a * sgn a = 1 := by
  fin_cases a <;> decide

lemma sgn_zero : sgn 0 = 1 := rfl

lemma sgn_one : sgn 1 = -1 := by decide

lemma zmod2_eq_zero_or_one (a : ZMod 2) : a = 0 ∨ a = 1 := by
  revert a; decide

variable {V : Type*} [AddCommGroup V]

/-- The polar form `B(x,y) = q(x+y) - q(x) - q(y)` of a function `q : V → F₂`. -/
def polar (q : V → ZMod 2) (x y : V) : ZMod 2 := q (x + y) - q x - q y

/-- `q` is a quadratic function over `F₂`: its polar form is additive in the first variable
(hence biadditive, being symmetric). -/
def IsQuad (q : V → ZMod 2) : Prop := ∀ x y z, polar q (x + y) z = polar q x z + polar q y z

/-- Nondegeneracy of the polar form. -/
def IsNondeg (q : V → ZMod 2) : Prop := ∀ x, (∀ y, polar q x y = 0) → x = 0

/-- The (normalized-free) Gauss sum `∑_x (-1)^{q(x)}`. -/
def gauss [Fintype V] (q : V → ZMod 2) : ℤ := ∑ x, sgn (q x)

/-- The orthogonal of a subgroup for the polar form. -/
def orth (q : V → ZMod 2) (hq : IsQuad q) (Λ : AddSubgroup V) : AddSubgroup V where
  carrier := {x | ∀ y ∈ Λ, polar q x y = 0}
  add_mem' := by
    intro a b ha hb y hy
    simp only [Set.mem_setOf_eq] at *
    rw [hq, ha y hy, hb y hy, add_zero]
  zero_mem' := by
    intro y _
    have h := hq 0 0 y
    simp only [add_zero] at h
    have : polar q 0 y + polar q 0 y = 0 := by
      have h2 : ∀ u : ZMod 2, u + u = 0 := by decide
      exact h2 _
    rw [← h] at this; exact this
  neg_mem' := by
    intro a ha y hy
    simp only [Set.mem_setOf_eq] at *
    have h := hq a (-a) y
    rw [add_neg_cancel] at h
    have h0 : polar q 0 y = 0 := by
      have h' := hq 0 0 y
      simp only [add_zero] at h'
      have h2 : ∀ u : ZMod 2, u = u + u → u = 0 := by decide
      exact h2 _ h'
    rw [h0, ha y hy, zero_add] at h
    exact h.symm

lemma mem_orth (q : V → ZMod 2) (hq : IsQuad q) (Λ : AddSubgroup V) (x : V) :
    x ∈ orth q hq Λ ↔ ∀ y ∈ Λ, polar q x y = 0 := Iff.rfl

/-- `Λ` is totally singular: `q` vanishes on it. -/
def TotSing (q : V → ZMod 2) (Λ : AddSubgroup V) : Prop := ∀ x ∈ Λ, q x = 0

section Basic

variable {q : V → ZMod 2}

lemma polar_comm (q : V → ZMod 2) (x y : V) : polar q x y = polar q y x := by
  unfold polar; rw [add_comm x y]; ring

lemma IsQuad.polar_add_right (hq : IsQuad q) (x y z : V) :
    polar q x (y + z) = polar q x y + polar q x z := by
  rw [polar_comm, hq, polar_comm q y, polar_comm q z]

lemma IsQuad.polar_zero_left (hq : IsQuad q) (y : V) : polar q 0 y = 0 := by
  have h' := hq 0 0 y
  simp only [add_zero] at h'
  have h2 : ∀ u : ZMod 2, u = u + u → u = 0 := by decide
  exact h2 _ h'

lemma IsQuad.map_zero (hq : IsQuad q) : q 0 = 0 := by
  have h := hq.polar_zero_left 0
  unfold polar at h
  simp only [add_zero] at h
  have h2 : ∀ u : ZMod 2, u - u - u = 0 → u = 0 := by decide
  exact h2 _ h

/-- `q(x + y) = q x + q y + B(x,y)`. -/
lemma q_add (q : V → ZMod 2) (x y : V) : q (x + y) = q x + q y + polar q x y := by
  unfold polar; ring

lemma sgn_q_add (q : V → ZMod 2) (x y : V) :
    sgn (q (x + y)) = sgn (q x) * sgn (q y) * sgn (polar q x y) := by
  rw [q_add q, sgn_add, sgn_add]

/-- Character sum over a subgroup, vanishing case: if `f` vanishes on `Λ`, then
`∑_{λ∈Λ} (-1)^{f λ} = |Λ|`. -/
lemma char_sum_of_forall [Fintype V] (Λ : AddSubgroup V) (f : V → ZMod 2)
    (h : ∀ x ∈ Λ, f x = 0) :
    ∑ x ∈ univ.filter (· ∈ Λ), sgn (f x) = ((univ.filter (· ∈ Λ)).card : ℤ) := by
  rw [Finset.card_eq_sum_ones, Nat.cast_sum]
  refine Finset.sum_congr rfl (fun x hx => ?_)
  rw [h x (mem_filter.1 hx).2]; rfl

/-- Character sum over a subgroup, nontrivial case: if `f` is additive on `Λ` and does not
vanish on `Λ`, then `∑_{λ∈Λ} (-1)^{f λ} = 0`. -/
lemma char_sum_of_exists [Fintype V] (Λ : AddSubgroup V) (f : V → ZMod 2)
    (hf : ∀ x ∈ Λ, ∀ y ∈ Λ, f (x + y) = f x + f y) (h : ∃ x ∈ Λ, f x ≠ 0) :
    ∑ x ∈ univ.filter (· ∈ Λ), sgn (f x) = 0 := by
    obtain ⟨x0, hx0, hfx0⟩ := h
    have h1 : f x0 = 1 := by
      rcases zmod2_eq_zero_or_one (f x0) with h | h
      · exact absurd h hfx0
      · exact h
    have e : ∑ x ∈ univ.filter (· ∈ Λ), sgn (f x) =
        ∑ x ∈ univ.filter (· ∈ Λ), sgn (f (x + x0)) := by
      refine Finset.sum_nbij' (fun x => x - x0) (fun x => x + x0) ?_ ?_ ?_ ?_ ?_
      · intro x hx
        simp only [mem_filter, mem_univ, true_and] at hx ⊢
        exact Λ.sub_mem hx hx0
      · intro x hx
        simp only [mem_filter, mem_univ, true_and] at hx ⊢
        exact Λ.add_mem hx hx0
      · intro x _; simp
      · intro x _; simp
      · intro x _; simp
    have e2 : ∑ x ∈ univ.filter (· ∈ Λ), sgn (f (x + x0)) =
        ∑ x ∈ univ.filter (· ∈ Λ), -sgn (f x) := by
      refine Finset.sum_congr rfl (fun x hx => ?_)
      rw [hf x (mem_filter.1 hx).2 x0 hx0, h1, sgn_add, sgn_one]; ring
    rw [Finset.sum_neg_distrib] at e2
    linarith

lemma polar_additive (hq : IsQuad q) (z : V) :
    ∀ x ∈ (⊤ : AddSubgroup V), ∀ y ∈ (⊤ : AddSubgroup V),
      polar q z (x + y) = polar q z x + polar q z y :=
  fun x _ y _ => hq.polar_add_right z x y

lemma filter_top [Fintype V] : (univ.filter (· ∈ (⊤ : AddSubgroup V))) = univ := by
  ext x; simp

/-- `∑_x (-1)^{B(z,x)} = |V|` if `z` is in the radical, `0` otherwise. -/
lemma sum_sgn_polar [Fintype V] (hq : IsQuad q) (z : V) :
    ∑ x, sgn (polar q z x) = if ∀ x, polar q z x = 0 then (Fintype.card V : ℤ) else 0 := by
  by_cases h : ∀ x, polar q z x = 0
  · rw [if_pos h]
    have := char_sum_of_forall (⊤ : AddSubgroup V) (polar q z) (fun x _ => h x)
    rw [filter_top] at this
    rw [this, Finset.card_univ]
  · rw [if_neg h]
    push_neg at h
    obtain ⟨x, hx⟩ := h
    have := char_sum_of_exists (⊤ : AddSubgroup V) (polar q z) (polar_additive hq z)
      ⟨x, AddSubgroup.mem_top x, hx⟩
    rw [filter_top] at this
    exact this

/-- The number of elements of a subgroup. -/
noncomputable def scard [Fintype V] (Λ : AddSubgroup V) : ℕ := (univ.filter (· ∈ Λ)).card

/-- The radical `V^⊥` of the polar form. -/
def rad (q : V → ZMod 2) (hq : IsQuad q) : AddSubgroup V := orth q hq ⊤

lemma mem_rad (hq : IsQuad q) (x : V) : x ∈ rad q hq ↔ ∀ y, polar q x y = 0 :=
  ⟨fun h y => h y (AddSubgroup.mem_top y), fun h y _ => h y⟩

/-- `q` vanishes on the radical of its polar form (automatic if the form is nondegenerate);
this is the "integral norms on the dual" condition for discriminant forms. -/
def IsRadSing (q : V → ZMod 2) : Prop := ∀ x, (∀ y, polar q x y = 0) → q x = 0

lemma IsNondeg.isRadSing (hq : IsQuad q) (hnd : IsNondeg q) : IsRadSing q := by
  intro x hx; rw [hnd x hx, hq.map_zero]

lemma rad_eq_bot_of_nondeg (hq : IsQuad q) (hnd : IsNondeg q) : rad q hq = ⊥ := by
  ext x; rw [mem_rad, AddSubgroup.mem_bot]
  exact ⟨hnd x, fun h y => by rw [h]; exact hq.polar_zero_left y⟩

lemma scard_bot [Fintype V] : scard (⊥ : AddSubgroup V) = 1 := by
  unfold scard
  rw [Finset.card_eq_one]
  exact ⟨0, by ext x; simp⟩

lemma sum_filter_mem_eq [Fintype V] (Λ : AddSubgroup V) (g : V → ℤ) :
    ∑ x, (if x ∈ Λ then g x else 0) = ∑ x ∈ univ.filter (· ∈ Λ), g x := by
  rw [Finset.sum_filter]

lemma sum_sgn_polar' [Fintype V] (hq : IsQuad q) (z : V) :
    ∑ x, sgn (polar q z x) = if z ∈ rad q hq then (Fintype.card V : ℤ) else 0 := by
  rw [sum_sgn_polar hq z]
  by_cases h : z ∈ rad q hq
  · rw [if_pos ((mem_rad hq z).1 h), if_pos h]
  · rw [if_neg (fun h' => h ((mem_rad hq z).2 h')), if_neg h]

/-- **Gauss sum squared.** If `q` vanishes on the radical, `gauss q ^ 2 = |V| · |rad|`. -/
theorem gauss_sq_gen [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q) :
    gauss q ^ 2 = Fintype.card V * scard (rad q hq) := by
  unfold gauss
  rw [sq, Finset.sum_mul_sum]
  have e : ∀ x, ∑ y, sgn (q x) * sgn (q y) = ∑ z, sgn (q z) * sgn (polar q z x) := by
    intro x
    refine Fintype.sum_equiv (Equiv.addLeft (-x)) _ _ (fun y => ?_)
    simp only [Equiv.coe_addLeft]
    have := sgn_q_add q (-x + y) x
    have e3 : -x + y + x = y := by abel
    rw [e3] at this
    rw [this]
    have h2 := sgn_mul_self (q x)
    calc sgn (q x) * (sgn (q (-x + y)) * sgn (q x) * sgn (polar q (-x + y) x))
        = (sgn (q x) * sgn (q x)) * sgn (q (-x + y)) * sgn (polar q (-x + y) x) := by ring
      _ = _ := by rw [h2, one_mul]
  rw [Finset.sum_congr rfl (fun x _ => e x), Finset.sum_comm]
  have e2 : ∀ z, ∑ x, sgn (q z) * sgn (polar q z x) =
      if z ∈ rad q hq then (Fintype.card V : ℤ) else 0 := by
    intro z
    rw [← Finset.mul_sum, sum_sgn_polar' hq z]
    by_cases hz : z ∈ rad q hq
    · rw [if_pos hz, hrs z ((mem_rad hq z).1 hz), sgn_zero, one_mul]
    · rw [if_neg hz, mul_zero]
  rw [Finset.sum_congr rfl (fun z _ => e2 z), sum_filter_mem_eq, Finset.sum_const,
    nsmul_eq_mul, mul_comm]
  rfl

/-- **Gauss sum squared**, nondegenerate case: `gauss q ^ 2 = |V|`. -/
theorem gauss_sq [Fintype V] (hq : IsQuad q) (hnd : IsNondeg q) :
    gauss q ^ 2 = Fintype.card V := by
  rw [gauss_sq_gen hq (hnd.isRadSing hq), rad_eq_bot_of_nondeg hq hnd, scard_bot]; simp

lemma char_sum_polar [Fintype V] (hq : IsQuad q) (Λ : AddSubgroup V) (x : V) :
    ∑ l ∈ univ.filter (· ∈ Λ), sgn (polar q x l) =
      if x ∈ orth q hq Λ then (scard Λ : ℤ) else 0 := by
  by_cases h : x ∈ orth q hq Λ
  · rw [if_pos h]
    exact char_sum_of_forall Λ (polar q x) h
  · rw [if_neg h]
    apply char_sum_of_exists Λ (polar q x) (fun y _ z _ => hq.polar_add_right x y z)
    by_contra h'
    push_neg at h'
    exact h h'

/-- **Dimension formula** (as cardinalities): for a subgroup `Λ` containing the radical,
`|Λ| · |Λ^⊥| = |V| · |rad|`. -/
theorem scard_mul_scard_orth_gen [Fintype V] (hq : IsQuad q) (Λ : AddSubgroup V)
    (hΛ : rad q hq ≤ Λ) :
    (scard Λ : ℤ) * scard (orth q hq Λ) = Fintype.card V * scard (rad q hq) := by
  have h1 : ∑ x, ∑ l ∈ univ.filter (· ∈ Λ), sgn (polar q x l) =
      (scard Λ : ℤ) * scard (orth q hq Λ) := by
    rw [Finset.sum_congr rfl (fun x _ => char_sum_polar hq Λ x), sum_filter_mem_eq,
      Finset.sum_const, nsmul_eq_mul, mul_comm]
    rfl
  have h2 : ∑ x, ∑ l ∈ univ.filter (· ∈ Λ), sgn (polar q x l) =
      Fintype.card V * scard (rad q hq) := by
    rw [Finset.sum_comm]
    have e : ∀ l ∈ univ.filter (· ∈ Λ), ∑ x, sgn (polar q x l) =
        if l ∈ rad q hq then (Fintype.card V : ℤ) else 0 := by
      intro l _
      have : ∑ x, sgn (polar q x l) = ∑ x, sgn (polar q l x) :=
        Finset.sum_congr rfl (fun x _ => by rw [polar_comm])
      rw [this, sum_sgn_polar' hq l]
    rw [Finset.sum_congr rfl e, ← Finset.sum_filter, Finset.filter_filter, Finset.sum_const,
      nsmul_eq_mul, mul_comm]
    have hf : (univ.filter (fun x => x ∈ Λ ∧ x ∈ rad q hq)) = univ.filter (· ∈ rad q hq) := by
      ext x; simp only [mem_filter, mem_univ, true_and]
      exact ⟨fun h => h.2, fun h' => ⟨hΛ h', h'⟩⟩
    rw [hf]; rfl
  rw [← h1, h2]

/-- A totally singular subgroup lies in its orthogonal. -/
lemma le_orth_of_totSing (hq : IsQuad q) {Λ : AddSubgroup V} (h : TotSing q Λ) :
    Λ ≤ orth q hq Λ := by
  intro x hx y hy
  unfold polar
  rw [h _ (Λ.add_mem hx hy), h x hx, h y hy]; simp

/-- **Reduction of the Gauss sum to `Λ^⊥`** for a totally singular `Λ`. -/
theorem gauss_eq_sum_orth [Fintype V] (hq : IsQuad q) {Λ : AddSubgroup V} (h : TotSing q Λ) :
    gauss q = ∑ x ∈ univ.filter (· ∈ orth q hq Λ), sgn (q x) := by
  have hpos : (0 : ℤ) < scard Λ := by
    have : 0 ∈ univ.filter (· ∈ Λ) := by simp [Λ.zero_mem]
    exact_mod_cast Finset.card_pos.2 ⟨0, this⟩
  have key : ∑ l ∈ univ.filter (· ∈ Λ), ∑ x, sgn (q (x + l)) =
      (scard Λ : ℤ) * gauss q := by
    have e : ∀ l, ∑ x, sgn (q (x + l)) = gauss q := fun l =>
      Fintype.sum_equiv (Equiv.addRight l) _ _ (fun x => rfl)
    rw [Finset.sum_congr rfl (fun l _ => e l), Finset.sum_const, nsmul_eq_mul]; rfl
  have key2 : ∑ l ∈ univ.filter (· ∈ Λ), ∑ x, sgn (q (x + l)) =
      (scard Λ : ℤ) * ∑ x ∈ univ.filter (· ∈ orth q hq Λ), sgn (q x) := by
    rw [Finset.sum_comm]
    have e : ∀ x, ∑ l ∈ univ.filter (· ∈ Λ), sgn (q (x + l)) =
        sgn (q x) * (if x ∈ orth q hq Λ then (scard Λ : ℤ) else 0) := by
      intro x
      have e1 : ∑ l ∈ univ.filter (· ∈ Λ), sgn (q (x + l)) =
          ∑ l ∈ univ.filter (· ∈ Λ), sgn (q x) * sgn (polar q x l) := by
        refine Finset.sum_congr rfl (fun l hl => ?_)
        rw [sgn_q_add, h l (mem_filter.1 hl).2, sgn_zero, mul_one]
      rw [e1, ← Finset.mul_sum, char_sum_polar hq Λ x]
    rw [Finset.sum_congr rfl (fun x _ => e x), Finset.mul_sum, ← sum_filter_mem_eq]
    refine Finset.sum_congr rfl (fun x _ => ?_)
    split_ifs <;> ring
  have := key.symm.trans key2
  exact mul_left_cancel₀ hpos.ne' this

/-- `Λ` is a maximal totally singular subgroup: totally singular, and every singular vector of
`Λ^⊥` lies in `Λ`. -/
def IsMaxSing (q : V → ZMod 2) (hq : IsQuad q) (Λ : AddSubgroup V) : Prop :=
  TotSing q Λ ∧ ∀ x ∈ orth q hq Λ, q x = 0 → x ∈ Λ

/-- For a maximal totally singular `Λ`: `gauss q = 2|Λ| - |Λ^⊥|`. -/
theorem gauss_of_maxSing [Fintype V] (hq : IsQuad q) {Λ : AddSubgroup V}
    (h : IsMaxSing q hq Λ) :
    gauss q = 2 * (scard Λ : ℤ) - scard (orth q hq Λ) := by
  rw [gauss_eq_sum_orth hq h.1]
  have hle := le_orth_of_totSing hq h.1
  have e : ∀ x ∈ univ.filter (· ∈ orth q hq Λ), sgn (q x) =
      2 * (if x ∈ Λ then 1 else 0) - 1 := by
    intro x hx
    have hxo := (mem_filter.1 hx).2
    by_cases hxL : x ∈ Λ
    · rw [if_pos hxL, h.1 x hxL]; rfl
    · rw [if_neg hxL]
      have : q x = 1 := by
        rcases zmod2_eq_zero_or_one (q x) with h0 | h1
        · exact absurd (h.2 x hxo h0) hxL
        · exact h1
      rw [this]; rfl
  rw [Finset.sum_congr rfl e, Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_const,
    ← Finset.sum_filter, Finset.filter_filter]
  have hf : (univ.filter (fun x => x ∈ orth q hq Λ ∧ x ∈ Λ)) = univ.filter (· ∈ Λ) := by
    ext x; simp only [mem_filter, mem_univ, true_and]
    exact ⟨fun h => h.2, fun h' => ⟨hle h', h'⟩⟩
  rw [hf, Finset.sum_const]
  simp only [nsmul_eq_mul, mul_one]
  rfl

/-- A maximal totally singular subgroup contains the radical (when `q` vanishes there). -/
lemma rad_le_of_maxSing (hq : IsQuad q) (hrs : IsRadSing q) {Λ : AddSubgroup V}
    (h : IsMaxSing q hq Λ) : rad q hq ≤ Λ := by
  intro x hx
  exact h.2 x (fun y _ => (mem_rad hq x).1 hx y) (hrs x ((mem_rad hq x).1 hx))

lemma eq_of_le_of_scard_eq [Fintype V] {Λ Λ' : AddSubgroup V} (hle : Λ ≤ Λ')
    (h : scard Λ' = scard Λ) : Λ = Λ' := by
  have hsub : univ.filter (· ∈ Λ) ⊆ univ.filter (· ∈ Λ') := by
    intro x hx; simp only [mem_filter, mem_univ, true_and] at hx ⊢; exact hle hx
  have heq := Finset.eq_of_subset_of_card_le hsub (le_of_eq h)
  ext x
  constructor
  · intro hx; exact hle hx
  · intro hx
    have : x ∈ univ.filter (· ∈ Λ') := by simp [hx]
    rw [← heq] at this
    simpa using this

/-- **Dichotomy for a maximal totally singular subgroup** of a quadratic space whose form
vanishes on the radical: either `Λ^⊥ = Λ` (a Lagrangian) and `gauss q = |Λ|`, or
`|Λ^⊥| = 4|Λ|` and `gauss q = -2|Λ|`. -/
theorem maxSing_dichotomy [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q) {Λ : AddSubgroup V}
    (h : IsMaxSing q hq Λ) :
    (orth q hq Λ = Λ ∧ gauss q = (scard Λ : ℤ)) ∨
      (scard (orth q hq Λ) = 4 * scard Λ ∧ gauss q = -2 * (scard Λ : ℤ)) := by
  have hg := gauss_of_maxSing hq h
  have hsq := gauss_sq_gen hq hrs
  have hcard := scard_mul_scard_orth_gen hq Λ (rad_le_of_maxSing hq hrs h)
  set a : ℤ := (scard Λ : ℤ) with ha
  set p : ℤ := (scard (orth q hq Λ) : ℤ) with hp
  have key : (p - a) * (p - 4 * a) = 0 := by
    rw [hg] at hsq; nlinarith
  rcases mul_eq_zero.1 key with h1 | h1
  · left
    have hpa : scard (orth q hq Λ) = scard Λ := by omega
    refine ⟨(eq_of_le_of_scard_eq (le_orth_of_totSing hq h.1) hpa).symm, ?_⟩
    rw [hg]; omega
  · right
    refine ⟨by omega, ?_⟩
    rw [hg]; omega

/-- Extension of a subgroup `Λ` by a vector `x` with `x + x ∈ Λ`: `Λ ∪ (x + Λ)`. -/
def extSub (Λ : AddSubgroup V) (x : V) (hx2 : x + x ∈ Λ) : AddSubgroup V where
  carrier := {y | y ∈ Λ ∨ y - x ∈ Λ}
  add_mem' := by
    intro a b ha hb
    simp only [Set.mem_setOf_eq] at *
    rcases ha with ha | ha <;> rcases hb with hb | hb
    · exact Or.inl (Λ.add_mem ha hb)
    · right; have := Λ.add_mem ha hb
      have e : a + (b - x) = a + b - x := by abel
      rwa [e] at this
    · right; have := Λ.add_mem ha hb
      have e : a - x + b = a + b - x := by abel
      rwa [e] at this
    · left
      have := Λ.add_mem (Λ.add_mem ha hb) hx2
      have e : a - x + (b - x) + (x + x) = a + b := by abel
      rwa [e] at this
  zero_mem' := Or.inl Λ.zero_mem
  neg_mem' := by
    intro a ha
    simp only [Set.mem_setOf_eq] at *
    rcases ha with ha | ha
    · exact Or.inl (Λ.neg_mem ha)
    · right
      have := Λ.sub_mem (Λ.neg_mem ha) hx2
      have e : -(a - x) - (x + x) = -a - x := by abel
      rwa [e] at this

/-- **Existence of a maximal totally singular subgroup** containing the radical (when `q`
vanishes on the radical). -/
theorem exists_maxSing [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q) :
    ∃ Λ : AddSubgroup V, IsMaxSing q hq Λ := by
  suffices H : ∀ n, ∀ Λ : AddSubgroup V, TotSing q Λ → rad q hq ≤ Λ →
      Fintype.card V - scard Λ = n → ∃ Λ' : AddSubgroup V, IsMaxSing q hq Λ' by
    refine H _ (rad q hq) ?_ le_rfl rfl
    intro x hx; exact hrs x ((mem_rad hq x).1 hx)
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro Λ hΛ hrad hn
    by_cases hmax : ∀ x ∈ orth q hq Λ, q x = 0 → x ∈ Λ
    · exact ⟨Λ, hΛ, hmax⟩
    · push_neg at hmax
      obtain ⟨x, hxo, hqx, hxL⟩ := hmax
      have hx2 : x + x ∈ Λ := by
        apply hrad
        rw [mem_rad]
        intro y
        rw [hq]
        have h2 : ∀ u : ZMod 2, u + u = 0 := by decide
        exact h2 _
      let Λ' := extSub Λ x hx2
      have hsing : TotSing q Λ' := by
        intro y hy
        rcases hy with hy | hy
        · exact hΛ y hy
        · have e : y = (y - x) + x := by abel
          rw [e, q_add q, hΛ _ hy, hqx, polar_comm, hxo _ hy]; simp
      have hle : Λ ≤ Λ' := fun y hy => Or.inl hy
      have hlt : scard Λ < scard Λ' := by
        apply Finset.card_lt_card
        refine ⟨?_, ?_⟩
        · intro y hy; simp only [mem_filter, mem_univ, true_and] at hy ⊢; exact hle hy
        · intro hsub
          have : x ∈ univ.filter (· ∈ Λ') := by
            simp only [mem_filter, mem_univ, true_and]
            right; rw [sub_self]; exact Λ.zero_mem
          have := hsub this
          simp only [mem_filter, mem_univ, true_and] at this
          exact hxL this
      have hleV : scard Λ' ≤ Fintype.card V := Finset.card_le_univ _
      exact ih _ (by omega) Λ' hsing (hrad.trans hle) rfl

/-- A **Lagrangian**: a totally singular subgroup equal to its orthogonal. -/
def IsLagrangian (q : V → ZMod 2) (hq : IsQuad q) (Λ : AddSubgroup V) : Prop :=
  TotSing q Λ ∧ orth q hq Λ = Λ

/-- If `Λ` is a Lagrangian, the Gauss sum equals `|Λ| > 0`. -/
theorem gauss_of_lagrangian [Fintype V] (hq : IsQuad q) {Λ : AddSubgroup V}
    (h : IsLagrangian q hq Λ) : gauss q = (scard Λ : ℤ) := by
  have hm : IsMaxSing q hq Λ := ⟨h.1, fun x hx _ => by rw [h.2] at hx; exact hx⟩
  rw [gauss_of_maxSing hq hm, h.2]; ring

lemma scard_pos [Fintype V] (Λ : AddSubgroup V) : 0 < scard Λ :=
  Finset.card_pos.2 ⟨0, by simp [Λ.zero_mem]⟩

/-- **Arf-invariant characterization of hyperbolicity.** A quadratic space over `F₂` whose form
vanishes on the radical (e.g. a nondegenerate one) has a Lagrangian iff its Gauss sum is
positive. -/
theorem exists_lagrangian_iff_gauss_pos [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q) :
    (∃ Λ, IsLagrangian q hq Λ) ↔ 0 < gauss q := by
  constructor
  · rintro ⟨Λ, hΛ⟩
    rw [gauss_of_lagrangian hq hΛ]; exact_mod_cast scard_pos Λ
  · intro hg
    obtain ⟨Λ, hΛ⟩ := exists_maxSing hq hrs
    rcases maxSing_dichotomy hq hrs hΛ with h | h
    · exact ⟨Λ, hΛ.1, h.1⟩
    · have := scard_pos Λ
      rw [h.2] at hg; omega

/-- The Gauss sum of a quadratic space whose form vanishes on the radical is never zero. -/
theorem gauss_ne_zero [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q) : gauss q ≠ 0 := by
  intro h
  have := gauss_sq_gen hq hrs
  rw [h] at this
  have h1 : 0 < Fintype.card V := Fintype.card_pos_iff.2 ⟨0⟩
  have h2 := scard_pos (rad q hq)
  have : (0 : ℤ) < Fintype.card V * scard (rad q hq) := by positivity
  omega

/-- The **Arf invariant**: `0` if the Gauss sum is positive (hyperbolic case), `1` otherwise. -/
noncomputable def arf [Fintype V] (q : V → ZMod 2) : ZMod 2 := if 0 < gauss q then 0 else 1

theorem arf_eq_zero_iff [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q) :
    arf q = 0 ↔ ∃ Λ, IsLagrangian q hq Λ := by
  rw [exists_lagrangian_iff_gauss_pos hq hrs]
  unfold arf; split_ifs with h <;> simp [h]

end Basic

section OrthSum

variable {V W : Type*} [AddCommGroup V] [AddCommGroup W]

/-- The orthogonal sum `q₁ ⊥ q₂` on `V × W`. -/
def osum (q₁ : V → ZMod 2) (q₂ : W → ZMod 2) : V × W → ZMod 2 := fun p => q₁ p.1 + q₂ p.2

lemma polar_osum (q₁ : V → ZMod 2) (q₂ : W → ZMod 2) (p p' : V × W) :
    polar (osum q₁ q₂) p p' = polar q₁ p.1 p'.1 + polar q₂ p.2 p'.2 := by
  unfold polar osum; simp only [Prod.fst_add, Prod.snd_add]; ring

lemma IsQuad.osum {q₁ : V → ZMod 2} {q₂ : W → ZMod 2} (h₁ : IsQuad q₁) (h₂ : IsQuad q₂) :
    IsQuad (osum q₁ q₂) := by
  intro x y z
  rw [polar_osum, polar_osum, polar_osum, Prod.fst_add, Prod.snd_add, h₁, h₂]; ring

lemma isRadSing_osum {q₁ : V → ZMod 2} {q₂ : W → ZMod 2} (hq₁ : IsQuad q₁) (hq₂ : IsQuad q₂)
    (h₁ : IsRadSing q₁)
    (h₂ : IsRadSing q₂) : IsRadSing (osum q₁ q₂) := by
  intro p hp
  have e1 : ∀ y, polar q₁ p.1 y = 0 := by
    intro y; have := hp (y, 0); rw [polar_osum] at this
    have h0 : polar q₂ p.2 0 = 0 := by rw [polar_comm]; exact hq₂.polar_zero_left _
    simpa [h0] using this
  have e2 : ∀ y, polar q₂ p.2 y = 0 := by
    intro y; have := hp (0, y); rw [polar_osum] at this
    have h0 : polar q₁ p.1 0 = 0 := by rw [polar_comm]; exact hq₁.polar_zero_left _
    simpa [h0] using this
  unfold osum; rw [h₁ _ e1, h₂ _ e2, add_zero]

lemma isNondeg_osum {q₁ : V → ZMod 2} {q₂ : W → ZMod 2} (hq₁ : IsQuad q₁) (hq₂ : IsQuad q₂)
    (h₁ : IsNondeg q₁)
    (h₂ : IsNondeg q₂) : IsNondeg (osum q₁ q₂) := by
  intro p hp
  have e1 : ∀ y, polar q₁ p.1 y = 0 := by
    intro y; have := hp (y, 0); rw [polar_osum] at this
    have h0 : polar q₂ p.2 0 = 0 := by rw [polar_comm]; exact hq₂.polar_zero_left _
    simpa [h0] using this
  have e2 : ∀ y, polar q₂ p.2 y = 0 := by
    intro y; have := hp (0, y); rw [polar_osum] at this
    have h0 : polar q₁ p.1 0 = 0 := by rw [polar_comm]; exact hq₁.polar_zero_left _
    simpa [h0] using this
  exact Prod.ext (h₁ _ e1) (h₂ _ e2)

omit [AddCommGroup V] [AddCommGroup W] in
/-- The Gauss sum is multiplicative under orthogonal sums. -/
theorem gauss_osum [Fintype V] [Fintype W] (q₁ : V → ZMod 2) (q₂ : W → ZMod 2) :
    gauss (osum q₁ q₂) = gauss q₁ * gauss q₂ := by
  unfold gauss osum
  rw [Fintype.sum_prod_type, Finset.sum_mul_sum]
  refine Finset.sum_congr rfl (fun x _ => Finset.sum_congr rfl (fun y _ => ?_))
  rw [sgn_add]

/-- **Pairing two Arf-one spaces.** If two quadratic spaces (with forms vanishing on their
radicals) both have negative Gauss sum, their orthogonal sum has a Lagrangian. This is the
finite statement behind "two rank-`4 mod 8` discriminant forms glue to an even unimodular
lattice". -/
theorem exists_lagrangian_osum_of_neg [Fintype V] [Fintype W] {q₁ : V → ZMod 2}
    {q₂ : W → ZMod 2} (h₁ : IsQuad q₁) (h₂ : IsQuad q₂) (r₁ : IsRadSing q₁)
    (r₂ : IsRadSing q₂) (g₁ : gauss q₁ < 0) (g₂ : gauss q₂ < 0) :
    ∃ Λ, IsLagrangian (osum q₁ q₂) (h₁.osum h₂) Λ := by
  rw [exists_lagrangian_iff_gauss_pos (h₁.osum h₂) (isRadSing_osum h₁ h₂ r₁ r₂), gauss_osum]
  exact mul_pos_of_neg_of_neg g₁ g₂

/-- The Arf invariant is additive under orthogonal sums. -/
theorem arf_osum [Fintype V] [Fintype W] {q₁ : V → ZMod 2} {q₂ : W → ZMod 2}
    (h₁ : IsQuad q₁) (h₂ : IsQuad q₂) (r₁ : IsRadSing q₁) (r₂ : IsRadSing q₂) :
    arf (osum q₁ q₂) = arf q₁ + arf q₂ := by
  have n₁ := gauss_ne_zero h₁ r₁
  have n₂ := gauss_ne_zero h₂ r₂
  unfold arf
  rw [gauss_osum]
  rcases lt_or_gt_of_ne n₁ with a | a <;> rcases lt_or_gt_of_ne n₂ with b | b
  · rw [if_pos (mul_pos_of_neg_of_neg a b), if_neg (by omega), if_neg (by omega)]; decide
  · rw [if_neg (by nlinarith), if_neg (by omega), if_pos b]; decide
  · rw [if_neg (by nlinarith), if_pos a, if_neg (by omega)]; decide
  · rw [if_pos (mul_pos a b), if_pos a, if_pos b]; decide

end OrthSum

end B905.F2Quad


open Finset

namespace B905.F2Quad

open Classical

universe u

section Classification

variable {V : Type*} [AddCommGroup V] {q : V → ZMod 2}

/-- Scalar multiplication by a bit. -/
def bmul (a : ZMod 2) (x : V) : V := a.val • x

lemma bmul_zero (x : V) : bmul 0 x = 0 := by simp [bmul]

lemma bmul_one (x : V) : bmul 1 x = x := by simp [bmul, ZMod.val_one]

lemma bmul_cases (a : ZMod 2) (x : V) : (a = 0 ∧ bmul a x = 0) ∨ (a = 1 ∧ bmul a x = x) := by
  rcases zmod2_eq_zero_or_one a with h | h
  · left; exact ⟨h, by rw [h, bmul_zero]⟩
  · right; exact ⟨h, by rw [h, bmul_one]⟩

lemma bmul_add {x : V} (hx : x + x = 0) (a b : ZMod 2) : bmul (a + b) x = bmul a x + bmul b x := by
  rcases zmod2_eq_zero_or_one a with ha | ha <;> rcases zmod2_eq_zero_or_one b with hb | hb <;>
    subst ha <;> subst hb
  · simp [bmul_zero]
  · simp [bmul_zero]
  · simp [bmul_zero]
  · rw [show (1 : ZMod 2) + 1 = 0 from rfl, bmul_zero, bmul_one, hx]

lemma q_bmul (hq : IsQuad q) (a : ZMod 2) (x : V) : q (bmul a x) = a * q x := by
  rcases bmul_cases a x with ⟨h, h'⟩ | ⟨h, h'⟩ <;> rw [h', h]
  · rw [hq.map_zero, zero_mul]
  · rw [one_mul]

lemma polar_bmul_left (hq : IsQuad q) (a : ZMod 2) (x y : V) :
    polar q (bmul a x) y = a * polar q x y := by
  rcases bmul_cases a x with ⟨h, h'⟩ | ⟨h, h'⟩ <;> rw [h', h]
  · rw [hq.polar_zero_left, zero_mul]
  · rw [one_mul]

lemma polar_bmul_right (hq : IsQuad q) (a : ZMod 2) (x y : V) :
    polar q y (bmul a x) = a * polar q y x := by
  rw [polar_comm, polar_bmul_left hq, polar_comm]

lemma polar_sub_left (hq : IsQuad q) (u w z : V) :
    polar q (u - w) z = polar q u z - polar q w z := by
  have := hq (u - w) w z
  rw [sub_add_cancel] at this
  rw [this]; ring

/-- A nondegenerate quadratic function forces `x + x = 0`. -/
lemma two_torsion (hq : IsQuad q) (hnd : IsNondeg q) (x : V) : x + x = 0 := by
  apply hnd
  intro y
  rw [hq]
  have h2 : ∀ u : ZMod 2, u + u = 0 := by decide
  exact h2 _

lemma polar_self (hq : IsQuad q) (hnd : IsNondeg q) (x : V) : polar q x x = 0 := by
  unfold polar
  rw [two_torsion hq hnd x, hq.map_zero]
  have h2 : ∀ u : ZMod 2, 0 - u - u = 0 := by decide
  exact h2 _

/-- The orthogonal complement of the pair `{x, y}`. -/
def compl2 (hq : IsQuad q) (x y : V) : AddSubgroup V where
  carrier := {w | polar q w x = 0 ∧ polar q w y = 0}
  add_mem' := by
    rintro a b ⟨ha1, ha2⟩ ⟨hb1, hb2⟩
    exact ⟨by rw [hq, ha1, hb1, add_zero], by rw [hq, ha2, hb2, add_zero]⟩
  zero_mem' := ⟨hq.polar_zero_left x, hq.polar_zero_left y⟩
  neg_mem' := by
    rintro a ⟨ha1, ha2⟩
    refine ⟨?_, ?_⟩
    · have := polar_sub_left hq 0 a x
      rw [zero_sub, hq.polar_zero_left, ha1, sub_zero] at this; exact this
    · have := polar_sub_left hq 0 a y
      rw [zero_sub, hq.polar_zero_left, ha2, sub_zero] at this; exact this

/-- The plane model `q(a, b) = a α + b β + a b` on `F₂²`. -/
def qPl (α β : ZMod 2) : ZMod 2 × ZMod 2 → ZMod 2 := fun p => p.1 * α + p.2 * β + p.1 * p.2

/-- **Splitting off a nondegenerate plane.** If `B(x, y) = 1`, then
`v ↦ ((B(v,y), B(v,x)), v - B(v,y) x - B(v,x) y)` is an additive isomorphism
`V ≃ F₂² × {x, y}^⊥`. -/
def splitEquiv (hq : IsQuad q) (hnd : IsNondeg q) (x y : V) (hxy : polar q x y = 1) :
    V ≃+ (ZMod 2 × ZMod 2) × compl2 hq x y where
  toFun v := ((polar q v y, polar q v x),
    ⟨v - bmul (polar q v y) x - bmul (polar q v x) y, by
      have hyx : polar q y x = 1 := by rw [polar_comm]; exact hxy
      refine ⟨?_, ?_⟩
      · rw [polar_sub_left hq, polar_sub_left hq, polar_bmul_left hq, polar_bmul_left hq,
          polar_self hq hnd, hyx]; ring
      · rw [polar_sub_left hq, polar_sub_left hq, polar_bmul_left hq, polar_bmul_left hq,
          polar_self hq hnd, hxy]; ring⟩)
  invFun p := bmul p.1.1 x + bmul p.1.2 y + (p.2 : V)
  left_inv v := by simp only; abel
  right_inv p := by
    obtain ⟨⟨a, b⟩, w, hw1, hw2⟩ := p
    have hyx : polar q y x = 1 := by rw [polar_comm]; exact hxy
    have e1 : polar q (bmul a x + bmul b y + w) y = a := by
      rw [hq, hq, polar_bmul_left hq, polar_bmul_left hq, hxy, polar_self hq hnd, hw2]; ring
    have e2 : polar q (bmul a x + bmul b y + w) x = b := by
      rw [hq, hq, polar_bmul_left hq, polar_bmul_left hq, hyx, polar_self hq hnd, hw1]; ring
    simp only [e1, e2]
    congr 1
    apply Subtype.ext
    simp only
    abel
  map_add' u v := by
    have hx2 := two_torsion hq hnd x
    have hy2 := two_torsion hq hnd y
    refine Prod.ext (Prod.ext (hq u v y) (hq u v x)) (Subtype.ext ?_)
    show u + v - bmul (polar q (u + v) y) x - bmul (polar q (u + v) x) y =
      (u - bmul (polar q u y) x - bmul (polar q u x) y) +
        (v - bmul (polar q v y) x - bmul (polar q v x) y)
    rw [hq u v y, hq u v x, bmul_add hx2, bmul_add hy2]
    abel

lemma q_splitEquiv_symm (hq : IsQuad q) (hnd : IsNondeg q) (x y : V)
    (hxy : polar q x y = 1) (v : V) :
    q v = qPl (q x) (q y) (splitEquiv hq hnd x y hxy v).1 +
      q ((splitEquiv hq hnd x y hxy v).2 : V) := by
  set p := splitEquiv hq hnd x y hxy v with hp
  have hv : v = bmul p.1.1 x + bmul p.1.2 y + (p.2 : V) := by
    rw [hp]; exact ((splitEquiv hq hnd x y hxy).symm_apply_apply v).symm
  obtain ⟨⟨a, b⟩, w, hw1, hw2⟩ := p
  simp only at hv ⊢
  have h3 : polar q x w = 0 := by rw [polar_comm]; exact hw1
  have h4 : polar q y w = 0 := by rw [polar_comm]; exact hw2
  rw [hv, q_add q, q_add q, q_bmul hq, q_bmul hq, hq]
  simp only [polar_bmul_left hq, polar_bmul_right hq, hxy, h3, h4]
  unfold qPl; ring

/-- The restriction of `q` to the complement of a nondegenerate plane is nondegenerate. -/
lemma isNondeg_compl2 (hq : IsQuad q) (hnd : IsNondeg q) (x y : V) (hxy : polar q x y = 1) :
    IsNondeg (fun w : compl2 hq x y => q (w : V)) := by
  intro w hw
  apply Subtype.ext
  apply hnd
  intro v
  have hv : v = bmul (splitEquiv hq hnd x y hxy v).1.1 x +
      bmul (splitEquiv hq hnd x y hxy v).1.2 y + ((splitEquiv hq hnd x y hxy v).2 : V) :=
    ((splitEquiv hq hnd x y hxy).symm_apply_apply v).symm
  have h1 := hw (splitEquiv hq hnd x y hxy v).2
  unfold polar at h1
  simp only [AddSubgroup.coe_add] at h1
  rw [hv, IsQuad.polar_add_right hq, IsQuad.polar_add_right hq, polar_bmul_right hq,
    polar_bmul_right hq, w.2.1, w.2.2]
  unfold polar; rw [h1]; ring

lemma isQuad_restrict (hq : IsQuad q) (K : AddSubgroup V) :
    IsQuad (fun w : K => q (w : V)) := by
  intro a b c
  have := hq a b c
  unfold polar at this ⊢
  simpa using this

omit [AddCommGroup V] in
/-- Gauss sums are invariant under isometries. -/
lemma gauss_congr {W : Type*} [Fintype V] [Fintype W] (q' : W → ZMod 2)
    (e : V ≃ W) (he : ∀ v, q' (e v) = q v) : gauss q = gauss q' := by
  unfold gauss
  exact Fintype.sum_equiv e _ _ (fun v => by rw [he])

lemma gauss_qPl (α β : ZMod 2) : gauss (qPl α β) = if α * β = 1 then -2 else 2 := by
  unfold gauss qPl
  rcases zmod2_eq_zero_or_one α with h | h <;> rcases zmod2_eq_zero_or_one β with h' | h' <;>
    subst h <;> subst h' <;> decide

omit [AddCommGroup V] in
/-- Number of zeros: `2 · #{q = 0} = |V| + gauss q`. -/
lemma two_mul_card_zeros [Fintype V] (q : V → ZMod 2) :
    2 * ((univ.filter (fun x => q x = 0)).card : ℤ) = Fintype.card V + gauss q := by
  unfold gauss
  have : ∀ x, sgn (q x) = 2 * (if q x = 0 then 1 else 0) - 1 := by
    intro x; rcases zmod2_eq_zero_or_one (q x) with h | h <;> rw [h] <;> decide
  rw [Finset.sum_congr rfl (fun x _ => this x), Finset.sum_sub_distrib, ← Finset.mul_sum,
    Finset.sum_boole, Finset.sum_const, Finset.card_univ]
  simp

lemma gauss_split [Fintype V] (hq : IsQuad q) (hnd : IsNondeg q) (x y : V)
    (hxy : polar q x y = 1) :
    gauss q = gauss (qPl (q x) (q y)) * gauss (fun w : compl2 hq x y => q (w : V)) := by
  rw [← gauss_osum]
  exact gauss_congr _ (splitEquiv hq hnd x y hxy).toEquiv
    (fun v => (q_splitEquiv_symm hq hnd x y hxy v).symm)

lemma card_split [Fintype V] (hq : IsQuad q) (hnd : IsNondeg q) (x y : V)
    (hxy : polar q x y = 1) : Fintype.card V = 4 * Fintype.card (compl2 hq x y) := by
  rw [Fintype.card_congr (splitEquiv hq hnd x y hxy).toEquiv, Fintype.card_prod,
    Fintype.card_prod, ZMod.card]

lemma exists_polar_eq_one (hnd : IsNondeg q) {x : V} (hx : x ≠ 0) : ∃ y, polar q x y = 1 := by
  by_contra h
  push_neg at h
  apply hx
  apply hnd
  intro y
  rcases zmod2_eq_zero_or_one (polar q x y) with h' | h'
  · exact h'
  · exact absurd h' (h y)

/-- **Choice of a plane.** A nondegenerate space with more than one element contains `x, y`
with `B(x, y) = 1` that are either both singular (when `|V| + gauss q > 2`, i.e. there is a
nonzero singular vector) or both nonsingular (otherwise). -/
lemma exists_plane [Fintype V] (hq : IsQuad q) (hnd : IsNondeg q) (h1 : 1 < Fintype.card V) :
    ∃ x y, polar q x y = 1 ∧ ((q x = 0 ∧ q y = 0 ∧ 2 < (Fintype.card V : ℤ) + gauss q) ∨
      (q x = 1 ∧ q y = 1 ∧ (Fintype.card V : ℤ) + gauss q ≤ 2)) := by
  have hz := two_mul_card_zeros q
  by_cases h : 2 < (Fintype.card V : ℤ) + gauss q
  · have hc : 1 < (univ.filter (fun x => q x = 0)).card := by
      have : (2 : ℤ) < 2 * ((univ.filter (fun x => q x = 0)).card : ℤ) := by rw [hz]; exact h
      omega
    obtain ⟨x, hx, hx0⟩ := Finset.exists_mem_ne hc 0
    have hqx : q x = 0 := (mem_filter.1 hx).2
    obtain ⟨y0, hy0⟩ := exists_polar_eq_one hnd hx0
    refine ⟨x, y0 + bmul (q y0) x, ?_, Or.inl ⟨hqx, ?_, h⟩⟩
    · rw [IsQuad.polar_add_right hq, polar_bmul_right hq, polar_self hq hnd, hy0]; ring
    · rw [q_add q, q_bmul hq, polar_bmul_right hq, polar_comm, hy0, hqx]
      have h2 : ∀ u : ZMod 2, u + u * 0 + u * 1 = 0 := by decide
      exact h2 _
  · push_neg at h
    have hall : ∀ x, x ≠ 0 → q x = 1 := by
      intro x hx0
      by_contra hne
      have hqx : q x = 0 := by
        rcases zmod2_eq_zero_or_one (q x) with h' | h'
        · exact h'
        · exact absurd h' hne
      have hc : 1 < (univ.filter (fun x => q x = 0)).card := by
        rw [Finset.one_lt_card]
        exact ⟨x, by simp [hqx], 0, by simp [hq.map_zero], hx0⟩
      have : (2 : ℤ) < 2 * ((univ.filter (fun x => q x = 0)).card : ℤ) := by
        have : (2 : ℤ) ≤ ((univ.filter (fun x => q x = 0)).card : ℤ) := by exact_mod_cast hc
        linarith
      rw [hz] at this
      linarith
    obtain ⟨x, hx0⟩ := Fintype.exists_ne_of_one_lt_card h1 0
    obtain ⟨y, hy⟩ := exists_polar_eq_one hnd hx0
    have hy0 : y ≠ 0 := by
      rintro rfl
      rw [polar_comm, hq.polar_zero_left] at hy
      exact absurd hy (by decide)
    exact ⟨x, y, hy, Or.inr ⟨hall x hx0, hall y hy0, h⟩⟩

/-- **Classification of nondegenerate quadratic forms over `F₂`.** Two nondegenerate quadratic
spaces with the same number of elements and the same Gauss sum (equivalently, the same Arf
invariant) are isometric. -/
theorem isometric_of_card_eq_of_gauss_eq {V W : Type u} [AddCommGroup V] [Fintype V]
    [AddCommGroup W] [Fintype W] {q : V → ZMod 2} {q' : W → ZMod 2} (hq : IsQuad q)
    (hq' : IsQuad q') (hnd : IsNondeg q) (hnd' : IsNondeg q')
    (hc : Fintype.card V = Fintype.card W) (hg : gauss q = gauss q') :
    ∃ e : V ≃+ W, ∀ v, q' (e v) = q v := by
  suffices H : ∀ n, ∀ (V W : Type u) [AddCommGroup V] [Fintype V] [AddCommGroup W] [Fintype W]
      (q : V → ZMod 2) (q' : W → ZMod 2) (hq : IsQuad q) (hq' : IsQuad q') (hnd : IsNondeg q)
      (hnd' : IsNondeg q'), Fintype.card V = n → Fintype.card W = n → gauss q = gauss q' →
      ∃ e : V ≃+ W, ∀ v, q' (e v) = q v from H _ V W q q' hq hq' hnd hnd' rfl hc.symm hg
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro V W _ _ _ _ q q' hq hq' hnd hnd' hV hW hg
  by_cases hn : n ≤ 1
  · have sV : Subsingleton V := Fintype.card_le_one_iff_subsingleton.1 (by omega)
    have sW : Subsingleton W := Fintype.card_le_one_iff_subsingleton.1 (by omega)
    let e : V ≃+ W :=
      { toFun := fun _ => 0
        invFun := fun _ => 0
        left_inv := fun v => Subsingleton.elim _ _
        right_inv := fun w => Subsingleton.elim _ _
        map_add' := fun _ _ => by simp }
    refine ⟨e, fun v => ?_⟩
    show q' 0 = q v
    rw [Subsingleton.elim v 0, hq.map_zero, hq'.map_zero]
  push_neg at hn
  obtain ⟨x, y, hxy, hV'⟩ := exists_plane hq hnd (by omega)
  obtain ⟨x', y', hxy', hW'⟩ := exists_plane hq' hnd' (by omega)
  -- the two planes have the same type
  have htype : q x = q' x' ∧ q y = q' y' := by
    rcases hV' with ⟨a1, a2, a3⟩ | ⟨a1, a2, a3⟩ <;> rcases hW' with ⟨b1, b2, b3⟩ | ⟨b1, b2, b3⟩
    · exact ⟨a1.trans b1.symm, a2.trans b2.symm⟩
    · rw [hV, ← hg] at *; rw [hW] at b3; omega
    · rw [hV, ← hg] at *; rw [hW] at b3; omega
    · exact ⟨a1.trans b1.symm, a2.trans b2.symm⟩
  set K := compl2 hq x y
  set K' := compl2 hq' x' y'
  have hcK := card_split hq hnd x y hxy
  have hcK' := card_split hq' hnd' x' y' hxy'
  have hgK := gauss_split hq hnd x y hxy
  have hgK' := gauss_split hq' hnd' x' y' hxy'
  rw [htype.1, htype.2] at hgK
  have hne : gauss (qPl (q' x') (q' y')) ≠ 0 := by
    rw [gauss_qPl]; split_ifs <;> norm_num
  have hgKK : gauss (fun w : K => q (w : V)) = gauss (fun w : K' => q' (w : W)) := by
    rw [hg, hgK'] at hgK
    exact (mul_left_cancel₀ hne hgK).symm
  have hKn : Fintype.card K < n := by
    have h4 : 4 * Fintype.card K = n := by rw [← hcK, hV]
    omega
  have hKK : Fintype.card K' = Fintype.card K := by
    have h4 : 4 * Fintype.card K = n := by rw [← hcK, hV]
    have h4' : 4 * Fintype.card K' = n := by rw [← hcK', hW]
    omega
  obtain ⟨e0, he0⟩ := ih (Fintype.card K) hKn K K' (fun w => q (w : V))
    (fun w => q' (w : W)) (isQuad_restrict hq K) (isQuad_restrict hq' K')
    (isNondeg_compl2 hq hnd x y hxy) (isNondeg_compl2 hq' hnd' x' y' hxy') rfl hKK hgKK
  let e : V ≃+ W := ((splitEquiv hq hnd x y hxy).trans
    (AddEquiv.prodCongr (AddEquiv.refl _) e0)).trans (splitEquiv hq' hnd' x' y' hxy').symm
  refine ⟨e, fun v => ?_⟩
  rw [q_splitEquiv_symm hq' hnd' x' y' hxy' (e v), q_splitEquiv_symm hq hnd x y hxy v]
  have he : splitEquiv hq' hnd' x' y' hxy' (e v) =
      ((splitEquiv hq hnd x y hxy v).1, e0 (splitEquiv hq hnd x y hxy v).2) := by
    show splitEquiv hq' hnd' x' y' hxy' ((splitEquiv hq' hnd' x' y' hxy').symm
      (AddEquiv.prodCongr (AddEquiv.refl _) e0 (splitEquiv hq hnd x y hxy v))) = _
    rw [AddEquiv.apply_symm_apply]
    rfl
  rw [he, htype.1, htype.2]
  simp only
  rw [he0]

/-- **Classification by the Arf invariant.** Nondegenerate quadratic spaces over `F₂` are
classified up to isometry by their size and Arf invariant. -/
theorem isometric_iff_card_eq_and_arf_eq {V W : Type u} [AddCommGroup V] [Fintype V]
    [AddCommGroup W] [Fintype W] {q : V → ZMod 2} {q' : W → ZMod 2} (hq : IsQuad q)
    (hq' : IsQuad q') (hnd : IsNondeg q) (hnd' : IsNondeg q') :
    (∃ e : V ≃+ W, ∀ v, q' (e v) = q v) ↔
      Fintype.card V = Fintype.card W ∧ arf q = arf q' := by
  constructor
  · rintro ⟨e, he⟩
    refine ⟨Fintype.card_congr e.toEquiv, ?_⟩
    unfold arf; rw [gauss_congr q' e.toEquiv he]
  · rintro ⟨hc, ha⟩
    refine isometric_of_card_eq_of_gauss_eq hq hq' hnd hnd' hc ?_
    have h1 := gauss_sq hq hnd
    have h2 := gauss_sq hq' hnd'
    have n1 := gauss_ne_zero hq (hnd.isRadSing hq)
    rw [hc, ← h2] at h1
    rcases sq_eq_sq_iff_eq_or_eq_neg.1 h1 with h | h
    · exact h
    · exfalso
      unfold arf at ha
      rw [h] at ha
      rcases lt_or_gt_of_ne n1 with a | a
      · rw [h] at a
        rw [if_neg (by omega), if_pos (by omega)] at ha; exact absurd ha (by decide)
      · rw [h] at a
        rw [if_pos (by omega), if_neg (by omega)] at ha; exact absurd ha (by decide)

end Classification

end B905.F2Quad


open Finset Matrix

namespace B905.Disc

open B905.F2Quad

variable {d : ℕ}

/-- Splitting a double sum over `Fin d × Fin d` into the strict upper triangle, the strict
lower triangle (transposed) and the diagonal. -/
lemma sum_split_triangle {R : Type*} [AddCommMonoid R] (f : Fin d → Fin d → R) :
    ∑ i, ∑ j, f i j = ∑ i, ∑ j, (if i < j then f i j else 0) +
      ∑ i, ∑ j, (if i < j then f j i else 0) + ∑ i, f i i := by
  have h1 : ∀ i j, f i j = (if i < j then f i j else 0) + (if j < i then f i j else 0) +
      (if i = j then f i j else 0) := by
    intro i j
    rcases lt_trichotomy i j with h | h | h
    · rw [if_pos h, if_neg (lt_asymm h), if_neg (ne_of_lt h)]; simp
    · subst h; simp
    · rw [if_neg (lt_asymm h), if_pos h, if_neg (ne_of_gt h)]; simp
  have h2 : ∑ i, ∑ j, (if j < i then f i j else 0) = ∑ i, ∑ j, (if i < j then f j i else 0) :=
    Finset.sum_comm
  have h3 : ∑ i, ∑ j, (if i = j then f i j else 0) = ∑ i, f i i := by
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Finset.sum_ite_eq]; simp
  calc ∑ i, ∑ j, f i j
      = ∑ i, ∑ j, ((if i < j then f i j else 0) + (if j < i then f i j else 0) +
          (if i = j then f i j else 0)) :=
        Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => h1 i j))
    _ = _ := by
        simp only [Finset.sum_add_distrib]
        rw [h2, h3]

/-- Reduction modulo 2 of an integer vector. -/
def red (x : Fin d → ℤ) : Fin d → ZMod 2 := fun i => (x i : ZMod 2)

lemma red_add (x y : Fin d → ℤ) : red (x + y) = red x + red y := by
  funext i; simp [red]

lemma red_neg (x : Fin d → ℤ) : red (-x) = -red x := by
  funext i; simp [red]

lemma red_zero : red (0 : Fin d → ℤ) = 0 := by
  funext i; simp [red]

/-- The **discriminant quadratic function over `F₂`** attached to an integral symmetric matrix
`A` with even diagonal (`A = 2H⁻¹` for a 2-elementary even lattice with Gram matrix `H`):
`q_A(u) = ∑_{i<j} A_{ij} u_i u_j + ∑_i (A_{ii}/2) u_i`. For an integer vector `x` it is the
norm `(A x / 2)ᵀ H (A x / 2) = xᵀ A x / 2` modulo 2. -/
def qA (A : Matrix (Fin d) (Fin d) ℤ) (u : Fin d → ZMod 2) : ZMod 2 :=
  ∑ i, ∑ j, (if i < j then (A i j : ZMod 2) * u i * u j else 0) +
    ∑ i, ((A i i / 2 : ℤ) : ZMod 2) * u i

lemma polar_qA (A : Matrix (Fin d) (Fin d) ℤ) (u v : Fin d → ZMod 2) :
    polar (qA A) u v =
      ∑ i, ∑ j, (if i < j then (A i j : ZMod 2) * (u i * v j + u j * v i) else 0) := by
  unfold polar qA
  have e : ∀ i j, (if i < j then (A i j : ZMod 2) * (u + v) i * (u + v) j else 0) -
      (if i < j then (A i j : ZMod 2) * u i * u j else 0) -
      (if i < j then (A i j : ZMod 2) * v i * v j else 0) =
      (if i < j then (A i j : ZMod 2) * (u i * v j + u j * v i) else 0) := by
    intro i j; split_ifs <;> (try simp only [Pi.add_apply]) <;> ring
  have e2 : ∀ i, ((A i i / 2 : ℤ) : ZMod 2) * (u + v) i - ((A i i / 2 : ℤ) : ZMod 2) * u i -
      ((A i i / 2 : ℤ) : ZMod 2) * v i = 0 := by
    intro i; simp only [Pi.add_apply]; ring
  rw [← Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => e i j))]
  simp only [Finset.sum_sub_distrib]
  have h0 : ∑ i, ((A i i / 2 : ℤ) : ZMod 2) * (u + v) i =
      ∑ i, ((A i i / 2 : ℤ) : ZMod 2) * u i + ∑ i, ((A i i / 2 : ℤ) : ZMod 2) * v i := by
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    have := e2 i
    linear_combination this
  rw [h0]; ring

lemma isQuad_qA (A : Matrix (Fin d) (Fin d) ℤ) : IsQuad (qA A) := by
  intro x y z
  rw [polar_qA, polar_qA, polar_qA, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  split_ifs <;> (try simp only [Pi.add_apply]) <;> ring

/-- The polar form of `q_A` is the reduction of `A`: `B(u, v) = uᵀ Ā v`. -/
lemma polar_qA_eq (A : Matrix (Fin d) (Fin d) ℤ) (hA : Aᵀ = A) (hAd : ∀ i, 2 ∣ A i i)
    (u v : Fin d → ZMod 2) :
    polar (qA A) u v = ∑ i, ∑ j, (A i j : ZMod 2) * u i * v j := by
  rw [polar_qA, sum_split_triangle (fun i j => (A i j : ZMod 2) * u i * v j)]
  have hdiag : ∑ i, (A i i : ZMod 2) * u i * v i = 0 := by
    refine Finset.sum_eq_zero (fun i _ => ?_)
    obtain ⟨k, hk⟩ := hAd i
    rw [hk]; push_cast
    rw [show (2 : ZMod 2) = 0 from rfl]; ring
  rw [hdiag, add_zero, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  have hji : A j i = A i j := by
    have := congrFun (congrFun hA i) j
    rw [Matrix.transpose_apply] at this; exact this
  split_ifs
  · rw [hji]; ring
  · simp

/-- `xᵀ A x / 2` as an integer. -/
def halfNorm (A : Matrix (Fin d) (Fin d) ℤ) (x : Fin d → ℤ) : ℤ :=
  ∑ i, ∑ j, (if i < j then A i j * x i * x j else 0) + ∑ i, (A i i / 2) * (x i * x i)

lemma two_mul_halfNorm (A : Matrix (Fin d) (Fin d) ℤ) (hA : Aᵀ = A) (hAd : ∀ i, 2 ∣ A i i)
    (x : Fin d → ℤ) : 2 * halfNorm A x = x ⬝ᵥ (A *ᵥ x) := by
  have e : x ⬝ᵥ (A *ᵥ x) = ∑ i, ∑ j, A i j * x i * x j := by
    simp only [dotProduct, mulVec, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_)); ring
  rw [e, sum_split_triangle (fun i j => A i j * x i * x j)]
  unfold halfNorm
  have h2 : ∑ i, ∑ j, (if i < j then A j i * x j * x i else 0) =
      ∑ i, ∑ j, (if i < j then A i j * x i * x j else 0) := by
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
    have hji : A j i = A i j := by
      have := congrFun (congrFun hA i) j
      rw [Matrix.transpose_apply] at this; exact this
    rw [hji]; split_ifs <;> ring
  have h3 : ∑ i, A i i * x i * x i = 2 * ∑ i, (A i i / 2) * (x i * x i) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    obtain ⟨k, hk⟩ := hAd i
    rw [hk, Int.mul_ediv_cancel_left _ (by norm_num : (2 : ℤ) ≠ 0)]; ring
  rw [h2, h3]; ring

lemma cast_halfNorm (A : Matrix (Fin d) (Fin d) ℤ) (x : Fin d → ℤ) :
    ((halfNorm A x : ℤ) : ZMod 2) = qA A (red x) := by
  unfold halfNorm qA red
  have hsq : ∀ i, ((x i : ZMod 2)) * (x i : ZMod 2) = (x i : ZMod 2) := by
    intro i
    rcases zmod2_eq_zero_or_one (x i : ZMod 2) with h | h <;> rw [h] <;> decide
  rw [Int.cast_add, Int.cast_sum, Int.cast_sum]
  congr 1
  · refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Int.cast_sum]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    split_ifs <;> push_cast <;> ring
  · refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Int.cast_mul, Int.cast_mul, hsq]

/-- A **2-elementary even dual pair**: an even symmetric integral Gram matrix `H` (the lattice
`D = ℤ^d`) and an integral matrix `A` with `H A = 2 I` (so `D^* = H⁻¹ℤ^d = (A/2)ℤ^d` and
`2 D^* ⊆ D`) whose diagonal is even (all vectors of `D^*` have integral norm). -/
structure DualPair (d : ℕ) where
  H : Matrix (Fin d) (Fin d) ℤ
  A : Matrix (Fin d) (Fin d) ℤ
  H_symm : Hᵀ = H
  H_even : ∀ i, 2 ∣ H i i
  HA : H * A = (2 : ℤ) • (1 : Matrix (Fin d) (Fin d) ℤ)
  A_even : ∀ i, 2 ∣ A i i

namespace DualPair

variable (P : DualPair d)

/-- Rational version of an integer matrix. -/
abbrev mq (M : Matrix (Fin d) (Fin d) ℤ) : Matrix (Fin d) (Fin d) ℚ := M.map (Int.cast : ℤ → ℚ)

/-- Rational version of an integer vector. -/
abbrev vq (x : Fin d → ℤ) : Fin d → ℚ := fun i => (x i : ℚ)

/-- The rational bilinear form `(v, w) = vᵀ H w`. -/
def bil (v w : Fin d → ℚ) : ℚ := v ⬝ᵥ (mq P.H *ᵥ w)

lemma mq_mul (M N : Matrix (Fin d) (Fin d) ℤ) : mq (M * N) = mq M * mq N := by
  ext i j; simp [Matrix.mul_apply, Matrix.map_apply]

lemma vq_mulVec (M : Matrix (Fin d) (Fin d) ℤ) (x : Fin d → ℤ) :
    vq (M *ᵥ x) = mq M *ᵥ vq x := by
  funext i; simp [vq, Matrix.mulVec, dotProduct]

lemma vq_dot (x y : Fin d → ℤ) : ((x ⬝ᵥ y : ℤ) : ℚ) = vq x ⬝ᵥ vq y := by
  simp [dotProduct]

lemma vq_add (x y : Fin d → ℤ) : vq (x + y) = vq x + vq y := by funext i; simp [vq]

lemma vq_neg (x : Fin d → ℤ) : vq (-x) = -vq x := by funext i; simp [vq]

lemma vq_zero : vq (0 : Fin d → ℤ) = 0 := by funext i; simp [vq]

lemma vq_smul (k : ℤ) (x : Fin d → ℤ) : vq (k • x) = (k : ℚ) • vq x := by funext i; simp [vq]

lemma HAq : mq P.H * mq P.A = (2 : ℚ) • (1 : Matrix (Fin d) (Fin d) ℚ) := by
  rw [← mq_mul, P.HA]
  ext i j
  simp only [mq, Matrix.map_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
  split_ifs <;> simp

lemma AHq : mq P.A * mq P.H = (2 : ℚ) • (1 : Matrix (Fin d) (Fin d) ℚ) := by
  have h : mq P.H * ((1 / 2 : ℚ) • mq P.A) = 1 := by
    rw [Matrix.mul_smul, HAq, smul_smul]; norm_num
  have h2 := mul_eq_one_comm.1 h
  rw [Matrix.smul_mul] at h2
  calc mq P.A * mq P.H = (2 : ℚ) • ((1 / 2 : ℚ) • (mq P.A * mq P.H)) := by
        rw [smul_smul]; norm_num
    _ = _ := by rw [h2]

lemma Hq_symm : (mq P.H)ᵀ = mq P.H := by
  rw [← Matrix.transpose_map, P.H_symm]

lemma Aq_symm : (mq P.A)ᵀ = mq P.A := by
  have e1 : (mq P.A)ᵀ * mq P.H = (2 : ℚ) • 1 := by
    rw [← Hq_symm P, ← Matrix.transpose_mul, HAq, Matrix.transpose_smul, Matrix.transpose_one]
  calc (mq P.A)ᵀ = (1 / 2 : ℚ) • ((mq P.A)ᵀ * (mq P.H * mq P.A)) := by
        rw [HAq, Matrix.mul_smul, Matrix.mul_one, smul_smul]; norm_num
    _ = (1 / 2 : ℚ) • ((mq P.A)ᵀ * mq P.H * mq P.A) := by rw [Matrix.mul_assoc]
    _ = mq P.A := by rw [e1, Matrix.smul_mul, Matrix.one_mul, smul_smul]; norm_num

lemma A_symm : P.Aᵀ = P.A := by
  ext i j
  have := congrFun (congrFun (Aq_symm P) i) j
  simp only [Matrix.transpose_apply, Matrix.map_apply] at this
  rw [Matrix.transpose_apply]; exact_mod_cast this

lemma bil_symm (v w : Fin d → ℚ) : P.bil v w = P.bil w v := by
  unfold bil
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, Hq_symm, dotProduct_comm]

lemma bil_add_left (u v w : Fin d → ℚ) : P.bil (u + v) w = P.bil u w + P.bil v w := by
  unfold bil; rw [add_dotProduct]

lemma bil_add_right (u v w : Fin d → ℚ) : P.bil u (v + w) = P.bil u v + P.bil u w := by
  unfold bil; rw [Matrix.mulVec_add, dotProduct_add]

lemma bil_smul_left (c : ℚ) (v w : Fin d → ℚ) : P.bil (c • v) w = c * P.bil v w := by
  unfold bil; rw [smul_dotProduct, smul_eq_mul]

lemma bil_smul_right (c : ℚ) (v w : Fin d → ℚ) : P.bil v (c • w) = c * P.bil v w := by
  unfold bil; rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]

/-- The key pairing identity `(A a, H b) = 2 (a, b)`. -/
lemma pair_A (a b : Fin d → ℚ) : P.bil (mq P.A *ᵥ a) b = 2 * (a ⬝ᵥ b) := by
  unfold bil
  rw [← Matrix.vecMul_transpose, Aq_symm, ← Matrix.dotProduct_mulVec, Matrix.mulVec_mulVec,
    AHq, Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul]

lemma bil_int (x y : Fin d → ℤ) : P.bil (vq x) (vq y) = ((x ⬝ᵥ (P.H *ᵥ y) : ℤ) : ℚ) := by
  unfold bil; rw [vq_dot, vq_mulVec]

/-- Integer vectors have even norm. -/
lemma bil_int_even (z : Fin d → ℤ) : ∃ m : ℤ, P.bil (vq z) (vq z) = 2 * m := by
  refine ⟨halfNorm P.H z, ?_⟩
  rw [bil_int, ← two_mul_halfNorm P.H P.H_symm P.H_even z]; push_cast; ring

/-- The overlattice `J_Λ = {A x / 2 + z : x mod 2 ∈ Λ, z ∈ ℤ^d}` of `D = ℤ^d` inside `D^*`
attached to a subgroup `Λ ≤ F₂^d`. -/
def J (Λ : AddSubgroup (Fin d → ZMod 2)) : AddSubgroup (Fin d → ℚ) where
  carrier := {v | ∃ x z : Fin d → ℤ, red x ∈ Λ ∧ v = (1 / 2 : ℚ) • (mq P.A *ᵥ vq x) + vq z}
  add_mem' := by
    rintro v w ⟨x, z, hx, rfl⟩ ⟨x', z', hx', rfl⟩
    refine ⟨x + x', z + z', by rw [red_add]; exact Λ.add_mem hx hx', ?_⟩
    rw [vq_add, vq_add, Matrix.mulVec_add, smul_add]; abel
  zero_mem' := ⟨0, 0, by rw [red_zero]; exact Λ.zero_mem, by
    rw [vq_zero, Matrix.mulVec_zero, smul_zero, zero_add]⟩
  neg_mem' := by
    rintro v ⟨x, z, hx, rfl⟩
    refine ⟨-x, -z, by rw [red_neg]; exact Λ.neg_mem hx, ?_⟩
    rw [vq_neg, vq_neg, Matrix.mulVec_neg, smul_neg, neg_add]

lemma int_mem_J (Λ : AddSubgroup (Fin d → ZMod 2)) (z : Fin d → ℤ) : vq z ∈ P.J Λ :=
  ⟨0, z, by rw [red_zero]; exact Λ.zero_mem, by
    rw [vq_zero, Matrix.mulVec_zero, smul_zero, zero_add]⟩

/-- Norm of a vector of `J_Λ`: `(A x/2 + z)² = xᵀAx/2 + 2 xᵀz + zᵀHz`. -/
lemma norm_J (x z : Fin d → ℤ) :
    P.bil ((1 / 2 : ℚ) • (mq P.A *ᵥ vq x) + vq z) ((1 / 2 : ℚ) • (mq P.A *ᵥ vq x) + vq z) =
      (halfNorm P.A x : ℚ) + 2 * ((x ⬝ᵥ z : ℤ) : ℚ) + P.bil (vq z) (vq z) := by
  rw [bil_add_left, bil_add_right, bil_add_right, bil_smul_left, bil_smul_left,
    bil_smul_right, bil_smul_right, pair_A, pair_A, P.bil_symm (vq z), pair_A]
  have h1 : vq x ⬝ᵥ (mq P.A *ᵥ vq x) = 2 * (halfNorm P.A x : ℚ) := by
    rw [← vq_mulVec, ← vq_dot, ← two_mul_halfNorm P.A (A_symm P) P.A_even x]; push_cast; ring
  rw [h1, ← vq_dot]; ring

/-- **Totally singular subspaces give even overlattices.** -/
theorem J_even (Λ : AddSubgroup (Fin d → ZMod 2)) (hΛ : TotSing (qA P.A) Λ) :
    ∀ v ∈ P.J Λ, ∃ m : ℤ, P.bil v v = 2 * m := by
  rintro v ⟨x, z, hx, rfl⟩
  rw [norm_J]
  have h0 := hΛ _ hx
  rw [← cast_halfNorm] at h0
  obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 h0
  obtain ⟨m, hm⟩ := P.bil_int_even z
  refine ⟨k + (x ⬝ᵥ z) + m, ?_⟩
  rw [hm, hk]; push_cast; ring

/-- Polarization: an even subgroup is integral. -/
lemma integral_of_even (Jg : AddSubgroup (Fin d → ℚ))
    (hev : ∀ v ∈ Jg, ∃ m : ℤ, P.bil v v = 2 * m) :
    ∀ v ∈ Jg, ∀ w ∈ Jg, ∃ m : ℤ, P.bil v w = m := by
  intro v hv w hw
  obtain ⟨a, ha⟩ := hev (v + w) (Jg.add_mem hv hw)
  obtain ⟨b, hb⟩ := hev v hv
  obtain ⟨c, hc⟩ := hev w hw
  refine ⟨a - b - c, ?_⟩
  rw [bil_add_left, bil_add_right, bil_add_right, P.bil_symm w v] at ha
  push_cast; linarith

/-- Every rational vector pairing integrally with `ℤ^d` lies in `D^* = (A/2)ℤ^d`. -/
lemma dual_int (v : Fin d → ℚ) (hv : ∀ z : Fin d → ℤ, ∃ m : ℤ, P.bil v (vq z) = m) :
    ∃ y : Fin d → ℤ, v = (1 / 2 : ℚ) • (mq P.A *ᵥ vq y) := by
  have hc : ∀ i, ∃ m : ℤ, (mq P.H *ᵥ v) i = m := by
    intro i
    obtain ⟨m, hm⟩ := hv (Pi.single i 1)
    refine ⟨m, ?_⟩
    rw [← hm, bil_symm]
    unfold bil
    simp [vq, dotProduct, Pi.single_apply]
  choose y hy using hc
  refine ⟨y, ?_⟩
  have e : vq y = mq P.H *ᵥ v := by funext i; rw [hy i]
  rw [e, Matrix.mulVec_mulVec, AHq, Matrix.smul_mulVec, Matrix.one_mulVec, smul_smul]
  norm_num

/-- **Self-duality from coisotropy.** If `Λ^⊥ ≤ Λ` for the polar form of `q_A`, every rational
vector pairing integrally with `J_Λ` lies in `J_Λ`. -/
theorem J_dual_le (Λ : AddSubgroup (Fin d → ZMod 2))
    (hΛ : orth (qA P.A) (isQuad_qA P.A) Λ ≤ Λ) (v : Fin d → ℚ)
    (hv : ∀ w ∈ P.J Λ, ∃ m : ℤ, P.bil v w = m) : v ∈ P.J Λ := by
  obtain ⟨y, rfl⟩ := P.dual_int v (fun z => hv _ (P.int_mem_J Λ z))
  refine ⟨y, 0, hΛ ?_, by rw [vq_zero, add_zero]⟩
  intro u hu
  -- lift `u` to an integer vector
  obtain ⟨x, rfl⟩ : ∃ x : Fin d → ℤ, red x = u :=
    ⟨fun i => ((u i).val : ℤ), by funext i; simp [red]⟩
  obtain ⟨m, hm⟩ := hv ((1 / 2 : ℚ) • (mq P.A *ᵥ vq x) + vq 0)
    ⟨x, 0, hu, rfl⟩
  rw [vq_zero, add_zero, bil_smul_left, bil_smul_right, pair_A] at hm
  -- `yᵀ A x = 2 m`
  have h2 : ((y ⬝ᵥ (P.A *ᵥ x) : ℤ) : ℚ) = 2 * m := by
    rw [vq_dot, vq_mulVec]; linarith
  have h3 : y ⬝ᵥ (P.A *ᵥ x) = 2 * m := by exact_mod_cast h2
  rw [polar_qA_eq P.A (A_symm P) P.A_even]
  have h4 : ((y ⬝ᵥ (P.A *ᵥ x) : ℤ) : ZMod 2) = 0 := by
    rw [h3]; push_cast; rw [show (2 : ZMod 2) = 0 from rfl, zero_mul]
  rw [← h4]
  simp only [dotProduct, mulVec, red, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
  ring

/-- An **even unimodular overlattice** of `D = ℤ^d`: a subgroup of `ℚ^d` containing `ℤ^d`,
even, integral, and containing every rational vector that pairs integrally with it
(`J^* ⊆ J`; with integrality, `J^* = J`). -/
def IsEvenUnimodularOver (Jg : AddSubgroup (Fin d → ℚ)) : Prop :=
  (∀ z : Fin d → ℤ, vq z ∈ Jg) ∧ (∀ v ∈ Jg, ∃ m : ℤ, P.bil v v = 2 * m) ∧
    (∀ v ∈ Jg, ∀ w ∈ Jg, ∃ m : ℤ, P.bil v w = m) ∧
    (∀ v : Fin d → ℚ, (∀ w ∈ Jg, ∃ m : ℤ, P.bil v w = m) → v ∈ Jg)

/-- **Lagrangians give even unimodular overlattices.** -/
theorem evenUnimodular_of_lagrangian (Λ : AddSubgroup (Fin d → ZMod 2))
    (hΛ : IsLagrangian (qA P.A) (isQuad_qA P.A) Λ) : P.IsEvenUnimodularOver (P.J Λ) :=
  ⟨P.int_mem_J Λ, P.J_even Λ hΛ.1, P.integral_of_even _ (P.J_even Λ hΛ.1),
    fun v hv => P.J_dual_le Λ (le_of_eq hΛ.2) v hv⟩

/-- The discriminant form of a 2-elementary even dual pair vanishes on its radical (vectors of
`D^*` that are orthogonal mod 2 to all of `D^*` lie in `D`, where the norm is even). -/
theorem isRadSing_qA : IsRadSing (qA P.A) := by
  intro u hu
  obtain ⟨x, rfl⟩ : ∃ x : Fin d → ℤ, red x = u :=
    ⟨fun i => ((u i).val : ℤ), by funext i; simp [red]⟩
  -- `A x ≡ 0 mod 2`
  have hAx : ∀ j, (2 : ℤ) ∣ (P.A *ᵥ x) j := by
    intro j
    have := hu (Pi.single j 1)
    rw [polar_qA_eq P.A (A_symm P) P.A_even] at this
    have e : ∑ i, ∑ k, ((P.A i k : ℤ) : ZMod 2) * red x i * (Pi.single j (1 : ZMod 2) : Fin d → ZMod 2) k =
        (((P.A *ᵥ x) j : ℤ) : ZMod 2) := by
      have hAs := A_symm P
      simp only [Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq',
        Finset.mem_univ, if_true, mulVec, dotProduct, red, Int.cast_sum, Int.cast_mul]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      have : P.A j i = P.A i j := by
        have := congrFun (congrFun hAs i) j; rw [Matrix.transpose_apply] at this; exact this
      rw [this]; try ring
    rw [e] at this
    exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 this
  choose w hw using hAx
  have hAxw : P.A *ᵥ x = (2 : ℤ) • w := by funext j; rw [hw j]; simp
  -- `x = H w`
  have hxw : x = P.H *ᵥ w := by
    have : P.H *ᵥ (P.A *ᵥ x) = (2 : ℤ) • x := by
      rw [Matrix.mulVec_mulVec, P.HA, Matrix.smul_mulVec, Matrix.one_mulVec]
    rw [hAxw, Matrix.mulVec_smul] at this
    funext i
    have := congrFun this i
    simp only [Pi.smul_apply, smul_eq_mul] at this
    linarith
  -- `halfNorm A x = x ⬝ w = wᵀ H w`, which is even
  have h2 : 2 * halfNorm P.A x = 2 * (w ⬝ᵥ (P.H *ᵥ w)) := by
    rw [two_mul_halfNorm P.A (A_symm P) P.A_even, hAxw, dotProduct_smul, smul_eq_mul, hxw,
      dotProduct_comm]
  have h3 : halfNorm P.A x = w ⬝ᵥ (P.H *ᵥ w) := by linarith
  rw [← cast_halfNorm, h3, ← two_mul_halfNorm P.H P.H_symm P.H_even w]
  push_cast; rw [show (2 : ZMod 2) = 0 from rfl, zero_mul]

/-- **Positive Gauss sum gives an even unimodular overlattice.** If the Gauss sum of the
discriminant form of a 2-elementary even dual pair is positive (Arf invariant `0`), then
`D = ℤ^d` has an even unimodular overlattice inside `D^*`. -/
theorem exists_evenUnimodular_of_gauss_pos (hg : 0 < gauss (qA P.A)) :
    ∃ Jg : AddSubgroup (Fin d → ℚ), P.IsEvenUnimodularOver Jg := by
  obtain ⟨Λ, hΛ⟩ := (exists_lagrangian_iff_gauss_pos (isQuad_qA P.A) P.isRadSing_qA).2 hg
  exact ⟨P.J Λ, P.evenUnimodular_of_lagrangian Λ hΛ⟩

/-- The subgroup of `F₂^d` attached to an overlattice `J` of `D = ℤ^d` inside `D^*`:
the reductions of those `x` with `A x / 2 ∈ J`. -/
def lamOf (Jg : AddSubgroup (Fin d → ℚ)) : AddSubgroup (Fin d → ZMod 2) where
  carrier := {u | ∃ x : Fin d → ℤ, red x = u ∧ (1 / 2 : ℚ) • (mq P.A *ᵥ vq x) ∈ Jg}
  add_mem' := by
    rintro u u' ⟨x, rfl, hx⟩ ⟨x', rfl, hx'⟩
    refine ⟨x + x', red_add x x', ?_⟩
    rw [vq_add, Matrix.mulVec_add, smul_add]; exact Jg.add_mem hx hx'
  zero_mem' := ⟨0, red_zero, by rw [vq_zero, Matrix.mulVec_zero, smul_zero]; exact Jg.zero_mem⟩
  neg_mem' := by
    rintro u ⟨x, rfl, hx⟩
    refine ⟨-x, red_neg x, ?_⟩
    rw [vq_neg, Matrix.mulVec_neg, smul_neg]; exact Jg.neg_mem hx

lemma exists_lift (u : Fin d → ZMod 2) : ∃ x : Fin d → ℤ, red x = u :=
  ⟨fun i => ((u i).val : ℤ), by funext i; simp [red]⟩

/-- **Even overlattices give totally singular subgroups.** -/
theorem lamOf_totSing (Jg : AddSubgroup (Fin d → ℚ))
    (hev : ∀ v ∈ Jg, ∃ m : ℤ, P.bil v v = 2 * m) : TotSing (qA P.A) (P.lamOf Jg) := by
  rintro u ⟨x, rfl, hx⟩
  obtain ⟨m, hm⟩ := hev _ hx
  have h := P.norm_J x 0
  have hb0 : P.bil (vq 0) (vq 0) = 0 := by
    unfold bil; rw [vq_zero, Matrix.mulVec_zero, dotProduct_zero]
  rw [hb0, add_zero, dotProduct_zero, Int.cast_zero, mul_zero, add_zero, vq_zero, add_zero,
    hm] at h
  have h2 : halfNorm P.A x = 2 * m := by exact_mod_cast h.symm
  rw [← cast_halfNorm, h2]; push_cast; rw [show (2 : ZMod 2) = 0 from rfl, zero_mul]

/-- An integer vector with zero reduction is twice an integer vector. -/
lemma eq_two_smul_of_red_eq_zero (x : Fin d → ℤ) (h : red x = 0) :
    ∃ y : Fin d → ℤ, x = (2 : ℤ) • y := by
  have : ∀ i, (2 : ℤ) ∣ x i := fun i =>
    (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 (congrFun h i)
  choose y hy using this
  exact ⟨y, by funext i; rw [hy i]; simp⟩

/-- **Every overlattice of `D` inside `D^*` is of the form `J_Λ`.** If `ℤ^d ⊆ J` and every
vector of `J` pairs integrally with `ℤ^d`, then `J = J_{Λ(J)}`. Together with
`lamOf_totSing` and `J_even`, even overlattices of `D` inside `D^*` correspond to totally
singular subgroups of the discriminant form. -/
theorem J_lamOf (Jg : AddSubgroup (Fin d → ℚ)) (hZ : ∀ z : Fin d → ℤ, vq z ∈ Jg)
    (hD : ∀ v ∈ Jg, ∀ z : Fin d → ℤ, ∃ m : ℤ, P.bil v (vq z) = m) :
    P.J (P.lamOf Jg) = Jg := by
  ext v
  constructor
  · rintro ⟨x, z, ⟨x', hx'red, hx'⟩, rfl⟩
    obtain ⟨y, hy⟩ := eq_two_smul_of_red_eq_zero (x - x') (by
      rw [show x - x' = x + -x' by abel, red_add, red_neg, hx'red]; abel)
    have e : (1 / 2 : ℚ) • (mq P.A *ᵥ vq x) =
        (1 / 2 : ℚ) • (mq P.A *ᵥ vq x') + vq (P.A *ᵥ y) := by
      have hx : x = x' + (2 : ℤ) • y := by rw [← hy]; abel
      rw [hx, vq_add, vq_smul, Matrix.mulVec_add, Matrix.mulVec_smul, smul_add, smul_smul,
        vq_mulVec]
      norm_num
    rw [e]
    exact Jg.add_mem (Jg.add_mem hx' (hZ _)) (hZ z)
  · intro hv
    obtain ⟨y, rfl⟩ := P.dual_int v (hD v hv)
    exact ⟨y, 0, ⟨y, rfl, hv⟩, by rw [vq_zero, add_zero]⟩

/-- **Even unimodular overlattices correspond to Lagrangians.** If `J` is an even unimodular
overlattice of `D` contained in `D^*` (automatic for an integral overlattice), then `Λ(J)` is a
Lagrangian of the discriminant form. -/
theorem lamOf_lagrangian (Jg : AddSubgroup (Fin d → ℚ)) (hJ : P.IsEvenUnimodularOver Jg) :
    IsLagrangian (qA P.A) (isQuad_qA P.A) (P.lamOf Jg) := by
  obtain ⟨hZ, hev, hint, hdual⟩ := hJ
  have hts := P.lamOf_totSing Jg hev
  refine ⟨hts, le_antisymm ?_ (le_orth_of_totSing _ hts)⟩
  intro u hu
  obtain ⟨y, rfl⟩ := exists_lift u
  refine ⟨y, rfl, hdual _ ?_⟩
  intro w hw
  have hD : ∀ v ∈ Jg, ∀ z : Fin d → ℤ, ∃ m : ℤ, P.bil v (vq z) = m :=
    fun v hv z => hint v hv _ (hZ z)
  rw [← P.J_lamOf Jg hZ hD] at hw
  obtain ⟨x, z, hx, rfl⟩ := hw
  have h1 := hu _ hx
  rw [polar_qA_eq P.A (A_symm P) P.A_even] at h1
  -- `(A y / 2, A x / 2 + z) = yᵀ A x / 2 + yᵀ z`
  have e1 : P.bil ((1 / 2 : ℚ) • (mq P.A *ᵥ vq y)) ((1 / 2 : ℚ) • (mq P.A *ᵥ vq x) + vq z) =
      (1 / 2 : ℚ) * ((y ⬝ᵥ (P.A *ᵥ x) : ℤ) : ℚ) + ((y ⬝ᵥ z : ℤ) : ℚ) := by
    rw [bil_add_right, bil_smul_left, bil_smul_left, bil_smul_right, pair_A, pair_A,
      vq_dot, vq_dot, vq_mulVec]
    ring
  have h2 : ((y ⬝ᵥ (P.A *ᵥ x) : ℤ) : ZMod 2) = 0 := by
    rw [← h1]
    simp only [dotProduct, mulVec, red, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
    ring
  obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 h2
  refine ⟨k + y ⬝ᵥ z, ?_⟩
  rw [e1, hk]; push_cast; ring

/-- **Hyperbolicity criterion for 2-elementary even lattices.** `D = ℤ^d` (Gram matrix `H`,
`A = 2H⁻¹` integral with even diagonal) has an even unimodular overlattice iff the Gauss sum
of its discriminant form is positive (Arf invariant `0`). -/
theorem exists_evenUnimodular_iff_gauss_pos :
    (∃ Jg : AddSubgroup (Fin d → ℚ), P.IsEvenUnimodularOver Jg) ↔ 0 < gauss (qA P.A) := by
  constructor
  · rintro ⟨Jg, hJ⟩
    exact (exists_lagrangian_iff_gauss_pos (isQuad_qA P.A) P.isRadSing_qA).1
      ⟨_, P.lamOf_lagrangian Jg hJ⟩
  · exact P.exists_evenUnimodular_of_gauss_pos

/-- **Milgram's signature formula, sign part, for 2-elementary even positive definite lattices
(stated, not proved).** For a positive definite `H`, the normalized Gauss sum of `D^*/D` is
`exp(2πi d/8)`; since the discriminant values lie in `½ℤ/ℤ`, this says `4 ∣ d` and the Gauss sum
of `q_A` is positive iff `8 ∣ d`. Its proof needs theta series (or the 2-adic Jordan
decomposition) and is not formalized. -/
def MilgramSignClaim : Prop :=
  (∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x)) → 4 ∣ d ∧ (0 < gauss (qA P.A) ↔ 8 ∣ d)

/-- Under the Milgram sign claim, a positive definite 2-elementary even lattice of rank
divisible by `8` has an even unimodular overlattice. -/
theorem exists_evenUnimodular_of_milgram (hM : P.MilgramSignClaim)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x)) (h8 : 8 ∣ d) :
    ∃ Jg : AddSubgroup (Fin d → ℚ), P.IsEvenUnimodularOver Jg :=
  P.exists_evenUnimodular_of_gauss_pos (((hM hpos).2).2 h8)

end DualPair

end B905.Disc


open Finset Matrix

namespace B905.Disc

open B905.F2Quad

namespace DualPair

variable {d₁ d₂ : ℕ}

/-- Block-diagonal sum of two integer matrices, indexed by `Fin (d₁ + d₂)`. -/
def bsum (M₁ : Matrix (Fin d₁) (Fin d₁) ℤ) (M₂ : Matrix (Fin d₂) (Fin d₂) ℤ) :
    Matrix (Fin (d₁ + d₂)) (Fin (d₁ + d₂)) ℤ :=
  Matrix.reindex finSumFinEquiv finSumFinEquiv (Matrix.fromBlocks M₁ 0 0 M₂)

lemma bsum_apply (M₁ : Matrix (Fin d₁) (Fin d₁) ℤ) (M₂ : Matrix (Fin d₂) (Fin d₂) ℤ)
    (i j : Fin d₁ ⊕ Fin d₂) :
    bsum M₁ M₂ (finSumFinEquiv i) (finSumFinEquiv j) = Matrix.fromBlocks M₁ 0 0 M₂ i j := by
  simp [bsum]

lemma bsum_transpose (M₁ : Matrix (Fin d₁) (Fin d₁) ℤ) (M₂ : Matrix (Fin d₂) (Fin d₂) ℤ) :
    (bsum M₁ M₂)ᵀ = bsum M₁ᵀ M₂ᵀ := by
  unfold bsum
  rw [Matrix.transpose_reindex, Matrix.fromBlocks_transpose]
  simp

lemma bsum_mul (M₁ N₁ : Matrix (Fin d₁) (Fin d₁) ℤ) (M₂ N₂ : Matrix (Fin d₂) (Fin d₂) ℤ) :
    bsum M₁ M₂ * bsum N₁ N₂ = bsum (M₁ * N₁) (M₂ * N₂) := by
  unfold bsum
  rw [← Matrix.reindexLinearEquiv_apply ℤ ℤ, ← Matrix.reindexLinearEquiv_apply ℤ ℤ,
    Matrix.reindexLinearEquiv_mul, Matrix.reindexLinearEquiv_apply, Matrix.fromBlocks_multiply]
  simp

lemma bsum_smul_one (k : ℤ) :
    bsum ((k : ℤ) • (1 : Matrix (Fin d₁) (Fin d₁) ℤ)) (k • (1 : Matrix (Fin d₂) (Fin d₂) ℤ)) =
      k • (1 : Matrix (Fin (d₁ + d₂)) (Fin (d₁ + d₂)) ℤ) := by
  have e : Matrix.fromBlocks (k • (1 : Matrix (Fin d₁) (Fin d₁) ℤ)) 0 0
      (k • (1 : Matrix (Fin d₂) (Fin d₂) ℤ)) =
      k • Matrix.fromBlocks (1 : Matrix (Fin d₁) (Fin d₁) ℤ) 0 0 1 := by
    rw [Matrix.fromBlocks_smul, smul_zero, smul_zero]
  unfold bsum
  rw [e, Matrix.fromBlocks_one, Matrix.reindex_apply]
  change k • (1 : Matrix (Fin d₁ ⊕ Fin d₂) (Fin d₁ ⊕ Fin d₂) ℤ).submatrix
    finSumFinEquiv.symm finSumFinEquiv.symm = _
  rw [Matrix.submatrix_one_equiv]

lemma bsum_diag (M₁ : Matrix (Fin d₁) (Fin d₁) ℤ) (M₂ : Matrix (Fin d₂) (Fin d₂) ℤ)
    (h₁ : ∀ i, 2 ∣ M₁ i i) (h₂ : ∀ i, 2 ∣ M₂ i i) (i : Fin (d₁ + d₂)) :
    2 ∣ bsum M₁ M₂ i i := by
  obtain ⟨k, rfl⟩ := finSumFinEquiv.surjective i
  rw [bsum_apply]
  rcases k with k | k
  · simpa using h₁ k
  · simpa using h₂ k

/-- The orthogonal sum of two 2-elementary even dual pairs. -/
def osumPair (P₁ : DualPair d₁) (P₂ : DualPair d₂) : DualPair (d₁ + d₂) where
  H := bsum P₁.H P₂.H
  A := bsum P₁.A P₂.A
  H_symm := by rw [bsum_transpose, P₁.H_symm, P₂.H_symm]
  H_even := bsum_diag _ _ P₁.H_even P₂.H_even
  HA := by rw [bsum_mul, P₁.HA, P₂.HA, bsum_smul_one]
  A_even := bsum_diag _ _ P₁.A_even P₂.A_even

/-- Splitting a vector on `Fin (d₁ + d₂)` into its two blocks. -/
def splitV {R : Type*} (x : Fin (d₁ + d₂) → R) : (Fin d₁ → R) × (Fin d₂ → R) :=
  (fun i => x (finSumFinEquiv (Sum.inl i)), fun i => x (finSumFinEquiv (Sum.inr i)))

lemma quad_bsum (M₁ : Matrix (Fin d₁) (Fin d₁) ℤ) (M₂ : Matrix (Fin d₂) (Fin d₂) ℤ)
    (x : Fin (d₁ + d₂) → ℤ) :
    x ⬝ᵥ (bsum M₁ M₂ *ᵥ x) =
      (splitV x).1 ⬝ᵥ (M₁ *ᵥ (splitV x).1) + (splitV x).2 ⬝ᵥ (M₂ *ᵥ (splitV x).2) := by
  simp only [dotProduct, mulVec]
  rw [← finSumFinEquiv.sum_comp, Fintype.sum_sum_type]
  congr 1
  · refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [← finSumFinEquiv.sum_comp, Fintype.sum_sum_type]
    simp only [bsum_apply, Matrix.fromBlocks_apply₁₁, Matrix.fromBlocks_apply₁₂,
      Matrix.zero_apply, zero_mul, Finset.sum_const_zero, add_zero]
    rfl
  · refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [← finSumFinEquiv.sum_comp, Fintype.sum_sum_type]
    simp only [bsum_apply, Matrix.fromBlocks_apply₂₁, Matrix.fromBlocks_apply₂₂,
      Matrix.zero_apply, zero_mul, Finset.sum_const_zero, zero_add]
    rfl

/-- The discriminant form of an orthogonal sum is the orthogonal sum of the discriminant
forms. -/
lemma qA_osumPair (P₁ : DualPair d₁) (P₂ : DualPair d₂) (u : Fin (d₁ + d₂) → ZMod 2) :
    qA (osumPair P₁ P₂).A u = osum (qA P₁.A) (qA P₂.A) (splitV u) := by
  obtain ⟨x, rfl⟩ := exists_lift u
  have hA := A_symm (osumPair P₁ P₂)
  have h := two_mul_halfNorm _ hA (osumPair P₁ P₂).A_even x
  have h1 := two_mul_halfNorm _ (A_symm P₁) P₁.A_even (splitV x).1
  have h2 := two_mul_halfNorm _ (A_symm P₂) P₂.A_even (splitV x).2
  have hq := quad_bsum P₁.A P₂.A x
  have e : halfNorm (osumPair P₁ P₂).A x = halfNorm P₁.A (splitV x).1 +
      halfNorm P₂.A (splitV x).2 := by
    have : (osumPair P₁ P₂).A = bsum P₁.A P₂.A := rfl
    rw [this]
    rw [this] at h
    linarith
  rw [← cast_halfNorm, e]
  unfold osum
  rw [Int.cast_add, cast_halfNorm, cast_halfNorm]
  rfl

/-- The equivalence `F₂^(d₁+d₂) ≃ F₂^d₁ × F₂^d₂`. -/
def splitEquivV : (Fin (d₁ + d₂) → ZMod 2) ≃ (Fin d₁ → ZMod 2) × (Fin d₂ → ZMod 2) where
  toFun := splitV
  invFun p := fun i => Sum.elim p.1 p.2 (finSumFinEquiv.symm i)
  left_inv x := by
    funext i
    obtain ⟨k, rfl⟩ := finSumFinEquiv.surjective i
    rcases k with k | k <;> simp [splitV]
  right_inv p := by
    obtain ⟨p1, p2⟩ := p
    simp [splitV]

lemma gauss_osumPair (P₁ : DualPair d₁) (P₂ : DualPair d₂) :
    gauss (qA (osumPair P₁ P₂).A) = gauss (qA P₁.A) * gauss (qA P₂.A) := by
  rw [← gauss_osum]
  exact gauss_congr _ splitEquivV (fun u => (qA_osumPair P₁ P₂ u).symm)

/-- **Gluing two Arf-one pieces.** If two 2-elementary even lattices both have discriminant
forms with negative Gauss sum (e.g. both of rank `4 mod 8`, under Milgram's formula), their
orthogonal sum has an even unimodular overlattice. -/
theorem exists_evenUnimodular_osumPair_of_neg (P₁ : DualPair d₁) (P₂ : DualPair d₂)
    (g₁ : gauss (qA P₁.A) < 0) (g₂ : gauss (qA P₂.A) < 0) :
    ∃ Jg : AddSubgroup (Fin (d₁ + d₂) → ℚ), (osumPair P₁ P₂).IsEvenUnimodularOver Jg := by
  apply exists_evenUnimodular_of_gauss_pos
  rw [gauss_osumPair]
  exact mul_pos_of_neg_of_neg g₁ g₂

end DualPair

end B905.Disc

/-! ## Round 5 (continued): the gap bound `b ≤ c/8 + δ` and the final reduction

With `|K| = 2^k`, `|B| = 2^b`, `δ = c/2 − k`, K11's missing bound `b ≤ c/8 + δ` is
*equivalent* to Statement L at the same instance (because `r = k + b` and `k ≤ c/2`). So the
"gap" is not a weaker intermediate statement: it is Statement L itself, restricted to the case
(non-integral half-projectors) left open by `lattice_core_L_of_halfProj`. -/

open Finset Matrix

namespace B905.LatticeL

open K11

variable {c r : ℕ}

/-- **K11's gap bound is equivalent to Statement L** at every instance: with `|K| = 2^k`,
`|B| = 2^b`, one has `b ≤ c/8 + (c/2 − k)` iff `8 r ≤ 5 c`. -/
theorem gap_bound_iff (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k b : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hb : Nat.card (Set.range L.S) = 2 ^ b) :
    b ≤ c / 8 + (c / 2 - k) ↔ 8 * r ≤ 5 * c := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have h2k := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 hK
  have hr := card_eq_kernel_mul_image L
  rw [hk, hb, ← pow_add] at hr
  have hrkb : r = k + b := Nat.pow_right_injective (le_refl 2) hr
  omega

/-- **Statement L from K11's gap bound at minimal counterexamples.** If at every
charge-minimal, rank-maximal counterexample the bound `b ≤ c/8 + δ` holds, then Statement L
holds for every `c`. (At such a counterexample the half-projectors are automatically
non-integral, by `minimal_counterexample_structure`, so this is exactly the case K11 left
open.) -/
theorem LHoldsAt_of_gap_bound
    (hgap : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ k b : ℕ,
        Nat.card {a // L.S a = 1} = 2 ^ k → Nat.card (Set.range L.S) = 2 ^ b →
        b ≤ c / 8 + (c / 2 - k))
    (c : ℕ) : LHoldsAt c := by
  refine LHoldsAt_of_no_minimal_counterexample (fun c r Γ L F hm => ?_) c
  have hg := hgap c r Γ L F hm
  obtain ⟨⟨hc, h8, hr, hT, hv⟩, -, -⟩ := hm
  obtain ⟨k, -, hk⟩ := exists_card_toral_eq_two_pow L
  obtain ⟨b, hb⟩ : ∃ b, Nat.card (Set.range L.S) = 2 ^ b := by
    have hr' := card_eq_kernel_mul_image L
    rw [hk] at hr'
    have hdvd : Nat.card (Set.range L.S) ∣ 2 ^ r := ⟨2 ^ k, by rw [hr']; ring⟩
    obtain ⟨b, -, hb⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 hdvd
    exact ⟨b, hb⟩
  have := (gap_bound_iff h8 Γ L F hT hk hb).1 (hg k b hk hb)
  omega

/-- `lattice_core_L` follows from `LHoldsAt` for all `c` (the two formulations agree). -/
theorem lattice_core_L_of_LHoldsAt (h : ∀ c, LHoldsAt c) (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c)
    (hr : r ≤ 2 * c) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : 8 * r ≤ 5 * c :=
  h c r hc h8 hr Γ L F hT

end B905.LatticeL

/-! ## Round 6: `Λ^⊥/Λ` inherits hyperbolicity; quadratic functions are degree-2 polynomials;
the Chevalley–Warning anisotropy bound in coordinate-free form with descent to `W/K`

* `F2Quad.orth_orth` (`Λ^⊥⊥ = Λ + rad`), `F2Quad.isRadSing_restrict_orth`,
  `F2Quad.gauss_restrict_orth` and `F2Quad.exists_lagrangian_restrict_orth_iff`: for a totally
  singular `Λ`, the form on `Λ^⊥` (i.e. on `Λ^⊥/Λ`, quotient-free) vanishes on its radical, has
  the same Gauss sum, and is hyperbolic iff the whole space is. This is the step "the
  discriminant `I^⊥/I` of `J` is again hyperbolic" of K12's projected-cut lemma.
* `F2Quad.IsQuad.isQuadFn`, `F2Quad.IsQuad.isAffFn`: the abstract (polar-form) quadratic
  functions of Round 5 are polynomial functions of degree `≤ 2` (`≤ 1` if additive), linking
  Round 5 to Round 4's `chevalley_warning_anisotropy`.
* `F2Quad.quad_anisotropy_bound`, `F2Quad.quad_anisotropy_bound_finrank`,
  `F2Quad.quad_anisotropy_bound_quotient`: K12's Proposition "maxquad" (`dim(W/K) ≤ 2t - ℓ`)
  for abstract quadratic functions on a finite-dimensional `F₂`-space, including the descent of
  functions vanishing on `K ⊆ rad` to `W/K`. -/

namespace B905.F2Quad

open Classical

section Reduction

variable {V : Type*} [AddCommGroup V] {q : V → ZMod 2}

lemma orth_antitone (hq : IsQuad q) {Λ Λ' : AddSubgroup V} (h : Λ ≤ Λ') :
    orth q hq Λ' ≤ orth q hq Λ := fun _ hx y hy => hx y (h hy)

lemma rad_le_orth (hq : IsQuad q) (Λ : AddSubgroup V) : rad q hq ≤ orth q hq Λ := by
  intro x hx y _
  exact (mem_rad hq x).1 hx y

/-- Adding the radical does not change the orthogonal. -/
lemma orth_sup_rad (hq : IsQuad q) (Λ : AddSubgroup V) :
    orth q hq (Λ ⊔ rad q hq) = orth q hq Λ := by
  refine le_antisymm (orth_antitone hq le_sup_left) ?_
  intro x hx y hy
  obtain ⟨a, ha, r, hr, rfl⟩ := AddSubgroup.mem_sup.1 hy
  rw [hq.polar_add_right, hx a ha, polar_comm, (mem_rad hq r).1 hr x, add_zero]

/-- Double orthogonal: `Λ^⊥⊥ = Λ + rad`. -/
theorem orth_orth [Fintype V] (hq : IsQuad q) (Λ : AddSubgroup V) :
    orth q hq (orth q hq Λ) = Λ ⊔ rad q hq := by
  symm
  refine eq_of_le_of_scard_eq ?_ ?_
  · refine sup_le ?_ (rad_le_orth hq _)
    intro x hx y hy
    rw [polar_comm]; exact hy x hx
  · have h1 := scard_mul_scard_orth_gen hq (Λ ⊔ rad q hq) le_sup_right
    have h2 := scard_mul_scard_orth_gen hq (orth q hq Λ) (rad_le_orth hq Λ)
    rw [orth_sup_rad] at h1
    have hpos : (0 : ℤ) < scard (orth q hq Λ) := by exact_mod_cast scard_pos _
    have : (scard (orth q hq (orth q hq Λ)) : ℤ) = scard (Λ ⊔ rad q hq) := by
      have h3 : (scard (orth q hq Λ) : ℤ) * scard (orth q hq (orth q hq Λ)) =
          scard (orth q hq Λ) * scard (Λ ⊔ rad q hq) := by
        rw [h2, ← h1, mul_comm]
      exact mul_left_cancel₀ hpos.ne' h3
    exact_mod_cast this

/-- The restriction of `q` to `Λ^⊥` for a totally singular `Λ` still vanishes on its radical
(the radical of the restriction is `Λ + rad`). This is the quotient-free form of
"`Λ^⊥/Λ` is again a quadratic space". -/
theorem isRadSing_restrict_orth [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q)
    {Λ : AddSubgroup V} (h : TotSing q Λ) :
    IsRadSing (fun w : orth q hq Λ => q (w : V)) := by
  intro x hx
  have hmem : (x : V) ∈ orth q hq (orth q hq Λ) := by
    intro y hy
    have := hx ⟨y, hy⟩
    simpa [polar] using this
  rw [orth_orth] at hmem
  obtain ⟨a, ha, r, hr, hx'⟩ := AddSubgroup.mem_sup.1 hmem
  show q (x : V) = 0
  rw [← hx', q_add q, h a ha, hrs r ((mem_rad hq r).1 hr), polar_comm, (mem_rad hq r).1 hr a]
  simp

/-- The Gauss sum of `q` restricted to `Λ^⊥` equals that of `q`, for `Λ` totally singular.
Equivalently (normalizing), `Λ^⊥/Λ` has the same Arf invariant as the whole space. -/
theorem gauss_restrict_orth [Fintype V] (hq : IsQuad q) {Λ : AddSubgroup V} (h : TotSing q Λ) :
    gauss (fun w : orth q hq Λ => q (w : V)) = gauss q := by
  rw [gauss_eq_sum_orth hq h, gauss]
  exact (Finset.sum_subtype _ (fun x => by simp) (fun x => sgn (q x))).symm

/-- **K12, "the discriminant of `J = P ⊥ P'` is again hyperbolic".** If `q` vanishes on its
radical and `Λ` is totally singular, then `q` has a Lagrangian iff its restriction to `Λ^⊥`
(i.e. the form on `Λ^⊥/Λ`) has one. -/
theorem exists_lagrangian_restrict_orth_iff [Fintype V] (hq : IsQuad q) (hrs : IsRadSing q)
    {Λ : AddSubgroup V} (h : TotSing q Λ) :
    (∃ M, IsLagrangian (fun w : orth q hq Λ => q (w : V)) (isQuad_restrict hq _) M) ↔
      ∃ M, IsLagrangian q hq M := by
  rw [exists_lagrangian_iff_gauss_pos _ (isRadSing_restrict_orth hq hrs h),
    exists_lagrangian_iff_gauss_pos hq hrs, gauss_restrict_orth hq h]

end Reduction

end B905.F2Quad

namespace B905.F2Quad

section ChevalleyWarning

/-- `q (c • v) = c * q v` for a quadratic function over `F₂`. -/
lemma IsQuad.map_smul {V : Type*} [AddCommGroup V] [Module (ZMod 2) V] {q : V → ZMod 2}
    (hq : IsQuad q) (c : ZMod 2) (v : V) : q (c • v) = c * q v := by
  rcases zmod2_eq_zero_or_one c with rfl | rfl
  · simp [hq.map_zero]
  · simp

lemma IsQuad.polar_smul_smul {V : Type*} [AddCommGroup V] [Module (ZMod 2) V] {q : V → ZMod 2}
    (hq : IsQuad q) (c d : ZMod 2) (u w : V) :
    polar q (c • u) (d • w) = c * d * polar q u w := by
  rcases zmod2_eq_zero_or_one c with rfl | rfl <;>
  rcases zmod2_eq_zero_or_one d with rfl | rfl
  · simp [hq.polar_zero_left]
  · simp [hq.polar_zero_left]
  · simp only [zero_smul, one_smul, mul_zero, zero_mul]
    rw [polar_comm]; exact hq.polar_zero_left u
  · simp

lemma IsQuad.polar_sum_left {V : Type*} [AddCommGroup V] {q : V → ZMod 2} (hq : IsQuad q)
    {κ : Type*} (s : Finset κ) (y : κ → V) (w : V) :
    polar q (∑ j ∈ s, y j) w = ∑ j ∈ s, polar q (y j) w := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [hq.polar_zero_left]
  | insert k s hk ih => rw [Finset.sum_insert hk, Finset.sum_insert hk, hq, ih]

/-- Expansion of a quadratic function over `F₂` along a finite sum. -/
lemma IsQuad.map_sum_smul {V : Type*} [AddCommGroup V] [Module (ZMod 2) V] {q : V → ZMod 2}
    (hq : IsQuad q) {κ : Type*} [LinearOrder κ] (s : Finset κ) (a : κ → ZMod 2) (v : κ → V) :
    q (∑ i ∈ s, a i • v i) = ∑ i ∈ s, a i * q (v i) +
      ∑ i ∈ s, ∑ j ∈ s.filter (· < i), a i * a j * polar q (v i) (v j) := by
  induction s using Finset.induction_on_max with
  | empty => simp [hq.map_zero]
  | insert k s hlt ih =>
    have hk : k ∉ s := fun h => lt_irrefl _ (hlt k h)
    have hfk : (insert k s).filter (· < k) = s := by
      ext j; simp only [Finset.mem_filter, Finset.mem_insert]
      constructor
      · rintro ⟨rfl | h, h'⟩
        · exact absurd h' (lt_irrefl _)
        · exact h
      · intro h; exact ⟨Or.inr h, hlt j h⟩
    have hfi : ∀ i ∈ s, (insert k s).filter (· < i) = s.filter (· < i) := by
      intro i hi
      ext j; simp only [Finset.mem_filter, Finset.mem_insert]
      constructor
      · rintro ⟨rfl | h, h'⟩
        · exact absurd (lt_trans h' (hlt i hi)) (lt_irrefl _)
        · exact ⟨h, h'⟩
      · rintro ⟨h, h'⟩; exact ⟨Or.inr h, h'⟩
    rw [Finset.sum_insert hk, add_comm (a k • v k), q_add q, ih, hq.map_smul,
      hq.polar_sum_left, Finset.sum_insert hk, Finset.sum_insert hk, hfk]
    have hrest : ∑ i ∈ s, ∑ j ∈ (insert k s).filter (· < i), a i * a j * polar q (v i) (v j) =
        ∑ i ∈ s, ∑ j ∈ s.filter (· < i), a i * a j * polar q (v i) (v j) :=
      Finset.sum_congr rfl (fun i hi => by rw [hfi i hi])
    rw [hrest]
    have : ∑ j ∈ s, polar q (a j • v j) (a k • v k) = ∑ j ∈ s, a k * a j * polar q (v k) (v j) := by
      refine Finset.sum_congr rfl (fun j _ => ?_)
      rw [hq.polar_smul_smul, polar_comm]; ring
    rw [this]; ring

lemma vec_eq_sum_smul_single {N : ℕ} (x : Fin N → ZMod 2) :
    x = ∑ i, x i • (Pi.single i 1 : Fin N → ZMod 2) := by
  ext k
  simp [Finset.sum_apply, Pi.single_apply]

/-- Every quadratic function over `F₂` (in the polar-form sense `IsQuad`) on `F₂^N` is a
polynomial function of degree at most two (`IsQuadFn` of Round 4). -/
theorem IsQuad.isQuadFn {N : ℕ} {q : (Fin N → ZMod 2) → ZMod 2} (hq : IsQuad q) :
    B905.LatticeL.IsQuadFn q := by
  refine ⟨fun i j => if j < i then polar q (Pi.single i 1) (Pi.single j 1) else 0,
    fun i => q (Pi.single i 1), 0, fun x => ?_⟩
  conv_lhs => rw [vec_eq_sum_smul_single x, hq.map_sum_smul]
  simp only [add_zero]
  rw [add_comm]
  congr 1
  · refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Finset.sum_filter]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    split_ifs <;> ring
  · exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)

/-- An additive function on `F₂^N` (zero polar form) is affine (`IsAffFn` of Round 4). -/
theorem IsQuad.isAffFn {N : ℕ} {q : (Fin N → ZMod 2) → ZMod 2} (hq : IsQuad q)
    (hlin : ∀ x y, polar q x y = 0) : B905.LatticeL.IsAffFn q := by
  refine ⟨fun i => q (Pi.single i 1), 0, fun x => ?_⟩
  conv_lhs => rw [vec_eq_sum_smul_single x, hq.map_sum_smul]
  simp [hlin, mul_comm]

/-- **K12, Proposition "maxquad" (finite part).** Let `q_1, …, q_t` be quadratic functions on
`F₂^N` whose only common zero is `0`, and let `ℓ` of them be additive (zero polar form).
Then `N + ℓ ≤ 2t`, i.e. `N ≤ 2t - ℓ`. Applied to a basis of the span of the descended functions
`f̄_σ` on `W/K` (with `ℓ` linear basis elements), this is K12's bound `dim(W/K) ≤ 2t - ℓ`. -/
theorem quad_anisotropy_bound {N : ℕ} {ι : Type*} [Fintype ι]
    (q : ι → (Fin N → ZMod 2) → ZMod 2) (hq : ∀ i, IsQuad (q i))
    (h0 : ∀ x : Fin N → ZMod 2, (∀ i, q i x = 0) ↔ x = 0) :
    N + (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)).card ≤
      2 * Fintype.card ι := by
  classical
  set e := Fintype.equivFin ι
  set Lin := (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)).map e.toEmbedding
  have h := B905.LatticeL.chevalley_warning_anisotropy (fun j => q (e.symm j)) Lin
    (fun j => (hq _).isQuadFn)
    (fun j hj => by
      obtain ⟨i, hi, rfl⟩ := Finset.mem_map.1 hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hi
      simp only [Equiv.toEmbedding_apply, Equiv.symm_apply_apply]
      exact (hq i).isAffFn hi)
    (fun x => by
      rw [← h0 x]
      exact ⟨fun h i => by simpa using h (e i), fun h j => h _⟩)
  have hcard : Lin.card = (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)).card :=
    Finset.card_map _
  have hle : (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)).card ≤
      Fintype.card ι := Finset.card_filter_le _ _
  omega

open Classical in
/-- Coordinate-free form: on a finite-dimensional `F₂`-vector space `W`, quadratic functions
with `0` as their only common zero, `ℓ` of them additive, satisfy `dim W + ℓ ≤ 2t`. -/
theorem quad_anisotropy_bound_finrank {W : Type*} [AddCommGroup W] [Module (ZMod 2) W]
    [FiniteDimensional (ZMod 2) W] {ι : Type*} [Fintype ι]
    (q : ι → W → ZMod 2) (hq : ∀ i, IsQuad (q i))
    (h0 : ∀ x : W, (∀ i, q i x = 0) ↔ x = 0) :
    Module.finrank (ZMod 2) W + (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)).card ≤
      2 * Fintype.card ι := by
  classical
  set n := Module.finrank (ZMod 2) W
  let e : W ≃ₗ[ZMod 2] (Fin n → ZMod 2) := (Module.finBasis (ZMod 2) W).equivFun
  let q' : ι → (Fin n → ZMod 2) → ZMod 2 := fun i y => q i (e.symm y)
  have hpol : ∀ i y z, polar (q' i) y z = polar (q i) (e.symm y) (e.symm z) := by
    intro i y z; simp [q', polar, map_add]
  have hq' : ∀ i, IsQuad (q' i) := by
    intro i y z w; rw [hpol, hpol, hpol, map_add]; exact hq i _ _ _
  have h0' : ∀ y, (∀ i, q' i y = 0) ↔ y = 0 := by
    intro y; rw [h0 (e.symm y)]; simp
  have h := quad_anisotropy_bound q' hq' h0'
  have hfilt : (Finset.univ.filter (fun i => ∀ x y, polar (q' i) x y = 0)) =
      (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)) := by
    ext i
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, hpol]
    constructor
    · intro hi x y; simpa using hi (e x) (e y)
    · intro hi x y; exact hi _ _
  rw [hfilt] at h
  exact h

end ChevalleyWarning

end B905.F2Quad

namespace B905.F2Quad

open Classical

section Descent

variable {W : Type*} [AddCommGroup W] [Module (ZMod 2) W]

lemma q_add_of_mem {q : W → ZMod 2} {K : Submodule (ZMod 2) W}
    (hK0 : ∀ k ∈ K, q k = 0) (hKp : ∀ k ∈ K, ∀ w, polar q w k = 0) (w k : W) (hk : k ∈ K) :
    q (w + k) = q w := by
  rw [q_add q, hK0 k hk, hKp k hk w]; simp

lemma q_eq_of_sub_mem {q : W → ZMod 2} {K : Submodule (ZMod 2) W}
    (hK0 : ∀ k ∈ K, q k = 0) (hKp : ∀ k ∈ K, ∀ w, polar q w k = 0) {w w' : W}
    (h : w' - w ∈ K) : q w' = q w := by
  have := q_add_of_mem hK0 hKp w (w' - w) h
  rwa [add_sub_cancel] at this

/-- The function induced on `W ⧸ K` by a quadratic function vanishing on `K` with `K` in the
radical of its polar form. -/
noncomputable def descend (q : W → ZMod 2) (K : Submodule (ZMod 2) W) : W ⧸ K → ZMod 2 :=
  fun x => q (Quotient.out x)

lemma descend_mk {q : W → ZMod 2} {K : Submodule (ZMod 2) W}
    (hK0 : ∀ k ∈ K, q k = 0) (hKp : ∀ k ∈ K, ∀ w, polar q w k = 0) (w : W) :
    descend q K (Submodule.Quotient.mk w) = q w := by
  unfold descend
  apply q_eq_of_sub_mem hK0 hKp
  have : Submodule.Quotient.mk (Quotient.out (Submodule.Quotient.mk w : W ⧸ K)) =
      (Submodule.Quotient.mk w : W ⧸ K) := Quotient.out_eq _
  exact (Submodule.Quotient.eq K).1 this

lemma polar_descend_mk {q : W → ZMod 2} {K : Submodule (ZMod 2) W}
    (hK0 : ∀ k ∈ K, q k = 0) (hKp : ∀ k ∈ K, ∀ w, polar q w k = 0) (a b : W) :
    polar (descend q K) (Submodule.Quotient.mk a) (Submodule.Quotient.mk b) = polar q a b := by
  unfold polar
  rw [← Submodule.Quotient.mk_add, descend_mk hK0 hKp, descend_mk hK0 hKp, descend_mk hK0 hKp]

lemma isQuad_descend {q : W → ZMod 2} (hq : IsQuad q) {K : Submodule (ZMod 2) W}
    (hK0 : ∀ k ∈ K, q k = 0) (hKp : ∀ k ∈ K, ∀ w, polar q w k = 0) :
    IsQuad (descend q K) := by
  intro x y z
  induction x using Submodule.Quotient.induction_on with | _ a => ?_
  induction y using Submodule.Quotient.induction_on with | _ b => ?_
  induction z using Submodule.Quotient.induction_on with | _ c => ?_
  rw [← Submodule.Quotient.mk_add, polar_descend_mk hK0 hKp, polar_descend_mk hK0 hKp,
    polar_descend_mk hK0 hKp]
  exact hq a b c

/-- **K12, Proposition "maxquad", with the descent to `W/K`.** Let `q_1, …, q_t` be quadratic
functions on a finite-dimensional `F₂`-space `W`, all vanishing on a subspace `K` which lies in
the radical of every polar form, and whose common zero set is exactly `K`. If `ℓ` of them are
additive, then `dim W - dim K + ℓ ≤ 2t`, i.e. `dim(W/K) ≤ 2t - ℓ`. -/
theorem quad_anisotropy_bound_quotient [FiniteDimensional (ZMod 2) W] {ι : Type*} [Fintype ι]
    (q : ι → W → ZMod 2) (hq : ∀ i, IsQuad (q i)) (K : Submodule (ZMod 2) W)
    (hK0 : ∀ i, ∀ k ∈ K, q i k = 0) (hKp : ∀ i, ∀ k ∈ K, ∀ w, polar (q i) w k = 0)
    (hzero : ∀ w, (∀ i, q i w = 0) ↔ w ∈ K) :
    Module.finrank (ZMod 2) W - Module.finrank (ZMod 2) K +
        (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)).card ≤
      2 * Fintype.card ι := by
  have h := quad_anisotropy_bound_finrank (fun i => descend (q i) K)
    (fun i => isQuad_descend (hq i) (hK0 i) (hKp i)) (by
      intro x
      induction x using Submodule.Quotient.induction_on with | _ w => ?_
      simp only [descend_mk (hK0 _) (hKp _)]
      rw [hzero w, Submodule.Quotient.mk_eq_zero])
  have hdim := Submodule.finrank_quotient_add_finrank K
  have hfilt : (Finset.univ.filter (fun i => ∀ x y, polar (descend (q i) K) x y = 0)) =
      (Finset.univ.filter (fun i => ∀ x y, polar (q i) x y = 0)) := by
    ext i
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · intro hi a b
      rw [← polar_descend_mk (hK0 i) (hKp i)]; exact hi _ _
    · intro hi x y
      induction x using Submodule.Quotient.induction_on with | _ a => ?_
      induction y using Submodule.Quotient.induction_on with | _ b => ?_
      rw [polar_descend_mk (hK0 i) (hKp i)]; exact hi a b
  rw [hfilt] at h
  omega

end Descent

end B905.F2Quad
