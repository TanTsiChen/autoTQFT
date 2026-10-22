import B905L_R64_Ell3


/-!
# Round 64 (part 4): deficiency one is excluded — `L_of_defectOne`

Assembly of the R63 §3 plan (steps 3 and 5):

* the action `ρ(b)` of `S_b` on `F₂^c` (coordinates `G x mod 2`) fixes `T = τ(K)` pointwise and
  preserves `T^⊥` and the quadratic form `q` (`rho_*` lemmas); on `X = T^⊥/T` (hyperbolic, by
  `hyperbolic_F2`) it fixes the nonsingular class `u₃` and either fixes or swaps `u₁, u₂`;
* if some `ρ(b)` swaps `u₁, u₂`, every half-projection class lies in `ℓ₃ = {0, u₃}` (by the
  cocycle law); otherwise the classes add (`h_{a+b} = h_a + h_b`), the elements with all classes in
  a line `ℓᵢ` form three subgroups covering the group, and the covering lemma leaves: one line
  contains everything (`L_of_defectOne_line`), or the singular line `ℓ₁` works on a subgroup of
  index 2 (`L_of_defectOne_singular_line_sub`);
* **`L_of_defectOne`**: every type-zero action with `|K|² · 4 = 2^c` (`2t + 2 = c`) has
  `8 r ≤ 5 c`; with K11's maximal case this gives `L_of_defect_le_one` (`2t + 2 ≥ c`);
* **`rigid_counterexample_defectTwo`**, **`rigid_gap_minimal_after_defectOne`**: a minus-rigid
  counterexample now has deficiency at least two, so the smallest remaining rigid gap is
  `(c, e, μ, t) = (24, 6, 6, 10)`.
-/

open Matrix

namespace B905.LatticeL
namespace R64

open K11 R63

variable {c r : ℕ}

/-- The action of `S_b` on `F₂^c` in the coordinates `u = G x mod 2`: `u ↦ S_bᵀ u`. -/
noncomputable def rho {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (b : Fin r → ZMod 2)
    (u : Fin c → ZMod 2) : Fin c → ZMod 2 :=
  u ᵥ* R15.redZ2 (L.S b)

section Rho

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

lemma redHom_S (b : Fin r → ZMod 2) (x : Fin c → ℤ) :
    redHom Γ (L.S b *ᵥ x) = rho L b (redHom Γ x) := by
  funext i
  rw [redHom_apply, Matrix.mulVec_mulVec, ← R58.S_transpose_G Γ L b, ← Matrix.mulVec_mulVec]
  simp only [rho, vecMul, dotProduct, R15.redZ2, Matrix.map_apply, redHom_apply, Matrix.mulVec,
    Matrix.transpose_apply, Int.cast_sum, Int.cast_mul]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  rw [mul_comm]

lemma rho_add (b : Fin r → ZMod 2) (u v : Fin c → ZMod 2) :
    rho L b (u + v) = rho L b u + rho L b v := by
  unfold rho; rw [add_vecMul]

lemma rho_toral (b : Fin r → ZMod 2) (u : Fin c → ZMod 2) (hu : u ∈ R39.toralSub L) :
    rho L b u = u := by
  obtain ⟨k, hk, rfl⟩ := (R39.mem_toralSub L _).1 hu
  exact R15.toralVec_fixed L k b hk

lemma rho_mul (a b : Fin r → ZMod 2) (u : Fin c → ZMod 2) :
    rho L (a + b) u = rho L a (rho L b u) := by
  obtain ⟨x, rfl⟩ := redHom_surjective Γ u
  rw [← redHom_S, ← redHom_S, ← redHom_S, L.S_add, Matrix.mulVec_mulVec]

lemma rho_invol (b : Fin r → ZMod 2) (u : Fin c → ZMod 2) : rho L b (rho L b u) = u := by
  rw [← rho_mul Γ L, R29.vadd_self_zero' b]
  unfold rho
  rw [L.S_zero]
  simp [R15.redZ2]

lemma rho_orth (b : Fin r → ZMod 2) (u : Fin c → ZMod 2)
    (hu : u ∈ (bform Γ).orthogonal (R39.toralSub L)) :
    rho L b u ∈ (bform Γ).orthogonal (R39.toralSub L) := by
  rw [LinearMap.BilinForm.mem_orthogonal_iff] at hu ⊢
  intro t ht
  obtain ⟨m, rfl⟩ := redHom_surjective Γ t
  obtain ⟨x, rfl⟩ := redHom_surjective Γ u
  have h := hu _ ht
  show bform Γ (redHom Γ m) (rho L b (redHom Γ x)) = 0
  change bform Γ (redHom Γ m) (redHom Γ x) = 0 at h
  rw [← redHom_S, ← cast_dot_eq_bform, ← R58.inner_S_swap Γ L b m x, cast_dot_eq_bform,
    redHom_S, rho_toral Γ L b _ ht]
  exact h

lemma rho_qF (b : Fin r → ZMod 2) (u : Fin c → ZMod 2) : qF Γ (rho L b u) = qF Γ u := by
  obtain ⟨x, rfl⟩ := redHom_surjective Γ u
  obtain ⟨n, hn⟩ := R58.two_dvd_norm Γ x
  have hn' : (L.S b *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ x)) = 2 * n := by
    rw [R57.inner_S_S Γ L b x x, hn]
  rw [← redHom_S, qF_redHom Γ _ n hn', qF_redHom Γ _ n hn]

end Rho

/-! ### Half-projections of `M` -/

section HalfProj

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

lemma halfProj_exists (a : Fin r → ZMod 2) (v : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L) :
    ∃ p, v + L.S a *ᵥ v = (2 : ℤ) • p := by
  apply eq_two_smul_of_redHom_zero Γ
  rw [map_add, redHom_S_toral Γ L a v hv]
  exact R62.vec2_add_self _

lemma halfProj_orth (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) (v p : Fin c → ℤ)
    (hv : redHom Γ v ∈ R39.toralSub L) (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) :
    redHom Γ p ∈ (bform Γ).orthogonal (R39.toralSub L) := by
  rw [LinearMap.BilinForm.mem_orthogonal_iff]
  intro t ht
  obtain ⟨m, rfl⟩ := redHom_surjective Γ t
  show bform Γ (redHom Γ m) (redHom Γ p) = 0
  rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd, dot_G_comm]
  exact R58.halfProj_toral_mem_dual Γ L F hT a v m p hv ht hp

lemma halfProj_rho_fixed (a : Fin r → ZMod 2) (v p : Fin c → ℤ)
    (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) : rho L a (redHom Γ p) = redHom Γ p := by
  rw [← redHom_S, R58.half_fixed Γ L a v p hp]

end HalfProj

/-! ### `F₂` bookkeeping -/

lemma z2_swap (u : Fin c → ZMod 2) (w x : Fin c → ZMod 2) (h : w + x = u + x) : w = u :=
  add_right_cancel h

/-- `x ∈ T ∪ (u + T)`. -/
def InCoset (T : Submodule (ZMod 2) (Fin c → ZMod 2)) (u x : Fin c → ZMod 2) : Prop :=
  x ∈ T ∨ x + u ∈ T

lemma InCoset.add {T : Submodule (ZMod 2) (Fin c → ZMod 2)} {u x y : Fin c → ZMod 2}
    (hx : InCoset T u x) (hy : InCoset T u y) : InCoset T u (x + y) := by
  have id1 : x + y + u = x + (y + u) := by abel
  have id2 : x + y + u = (x + u) + y := by abel
  have id3 : x + y = (x + u) + (y + u) := by
    rw [show (x + u) + (y + u) = x + y + (u + u) by abel, R62.vec2_add_self, add_zero]
  rcases hx with hx | hx <;> rcases hy with hy | hy
  · exact Or.inl (T.add_mem hx hy)
  · exact Or.inr (by rw [id1]; exact T.add_mem hx hy)
  · exact Or.inr (by rw [id2]; exact T.add_mem hx hy)
  · exact Or.inl (by rw [id3]; exact T.add_mem hx hy)

lemma InCoset.of_mem {T : Submodule (ZMod 2) (Fin c → ZMod 2)} {u x : Fin c → ZMod 2}
    (hx : x ∈ T) : InCoset T u x := Or.inl hx

/-! ### Subgroups of index two -/

/-- Every subgroup of `F₂^r` is the image of some `F₂^{r'}` under an additive map. -/
lemma exists_param (A₁ : AddSubgroup (Fin r → ZMod 2)) :
    ∃ (r' : ℕ) (φ : (Fin r' → ZMod 2) →+ (Fin r → ZMod 2)), (∀ b, φ b ∈ A₁) ∧
      ∀ a ∈ A₁, ∃ b, φ b = a := by
  set V := AddSubgroup.toZModSubmodule 2 A₁ with hV
  have hmem : ∀ x, x ∈ V ↔ x ∈ A₁ := by
    intro x
    rw [← SetLike.mem_coe, hV, AddSubgroup.coe_toZModSubmodule, SetLike.mem_coe]
  let bV := Module.finBasis (ZMod 2) V
  refine ⟨Module.finrank (ZMod 2) V,
    (V.subtype.comp bV.equivFun.symm.toLinearMap).toAddMonoidHom, fun b => ?_, fun a ha => ?_⟩
  · exact (hmem _).1 (bV.equivFun.symm b).2
  · refine ⟨bV.equivFun ⟨a, (hmem a).2 ha⟩, ?_⟩
    simp

/-- If `A₁` has index 2 and `φ` maps onto `A₁`, then `|S(A)| ≤ 2 |S(A₁)|`. -/
lemma card_range_le_two_mul {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (A₁ : AddSubgroup (Fin r → ZMod 2)) (hA₁ : A₁.index = 2) {r' : ℕ}
    (φ : (Fin r' → ZMod 2) →+ (Fin r → ZMod 2)) (hφ : ∀ a ∈ A₁, ∃ b, φ b = a) :
    Nat.card (Set.range L.S) ≤ 2 * Nat.card (Set.range (fun b => L.S (φ b))) := by
  classical
  obtain ⟨a₀, ha₀⟩ := AddSubgroup.index_eq_two_iff.1 hA₁
  have hout : ∀ a, a ∉ A₁ → a + a₀ ∈ A₁ := by
    intro a ha
    rcases ha₀ a with h | h
    · exact h.1
    · exact absurd h.1 ha
  let f : (Fin r → ZMod 2) → Bool := fun a => decide (a ∈ A₁)
  let g : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ :=
    fun a => L.S (if a ∈ A₁ then a else a + a₀)
  have hS : ∀ a, L.S a = L.S (a + a₀) * L.S a₀ := by
    intro a
    rw [← L.S_add, add_assoc, R29.vadd_self_zero', add_zero]
  have key := card_range_le_mul L.S f g (fun a b hf hg => by
    simp only [f, decide_eq_decide] at hf
    simp only [g] at hg
    by_cases ha : a ∈ A₁
    · have hb : b ∈ A₁ := hf.1 ha
      rw [if_pos ha, if_pos hb] at hg
      exact hg
    · have hb : b ∉ A₁ := fun hb => ha (hf.2 hb)
      rw [if_neg ha, if_neg hb] at hg
      rw [hS a, hS b, hg])
  have hf : Nat.card (Set.range f) ≤ 2 := by
    have := Nat.card_le_card_of_injective (fun x : Set.range f => x.1) Subtype.val_injective
    rwa [Nat.card_eq_fintype_card (α := Bool), Fintype.card_bool] at this
  have hg : Nat.card (Set.range g) ≤ Nat.card (Set.range (fun b => L.S (φ b))) := by
    apply Nat.card_mono (Set.finite_range _)
    rintro _ ⟨a, rfl⟩
    simp only [g]
    split_ifs with ha
    · obtain ⟨b, hb⟩ := hφ a ha
      exact ⟨b, by simp only [hb]⟩
    · obtain ⟨b, hb⟩ := hφ _ (hout a ha)
      exact ⟨b, by simp only [hb]⟩
  calc Nat.card (Set.range L.S) ≤ Nat.card (Set.range f) * Nat.card (Set.range g) := key
    _ ≤ 2 * Nat.card (Set.range (fun b => L.S (φ b))) := Nat.mul_le_mul hf hg

/-! ### Deficiency one -/

lemma z2_four (A B C D : ZMod 2) (h : A + C = B + D) : A + B = C + D := by
  revert A B C D; decide

lemma z2_three (A B C : ZMod 2) : B = A + (A + B) ∧ A + C = (A + B) + (B + C) := by
  revert A B C; decide

/-- **L in deficiency one.** Every type-zero lifted action with `|K| = 2^k` and `c = 2k + 2`
(i.e. `|K|² · 4 = 2^c`, `2t + 2 = c`) satisfies `8 r ≤ 5 c`. -/
theorem L_of_defectOne (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (hc : c = 2 * k + 2) : 8 * r ≤ 5 * c := by
  classical
  have h8 := eight_dvd_rank_of_even_unimodular Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one
  set T := R39.toralSub L with hTdef
  set O := (bform Γ).orthogonal T with hOdef
  obtain ⟨u₁, u₂, hu₁O, hu₂O, hq₁, hq₂, hb₁₂, hdec⟩ := hyperbolic_F2 Γ L F h8 hT hk hc
  have hB := bform_symm Γ
  have memO : ∀ w, w ∈ O ↔ ∀ t ∈ T, bform Γ t w = 0 := fun w => by
    rw [hOdef, LinearMap.BilinForm.mem_orthogonal_iff] <;> try exact Iff.rfl
  have hTs := toral_singular Γ L F hT
  have hTq : ∀ t ∈ T, qF Γ t = 0 := totSing_toral Γ L F hT
  have qT : ∀ w ∈ O, ∀ t ∈ T, qF Γ (w + t) = qF Γ w := by
    intro w hw t ht
    rw [B905.F2Quad.q_add (qF Γ) w t, hTq t ht, polar_qF, hB, (memO w).1 hw t ht]; ring
  have qclass : ∀ w ∈ O, ∀ u, w + u ∈ T → qF Γ w = qF Γ u := by
    intro w hw u h
    have e : u = w + (w + u) := by rw [← add_assoc, R62.vec2_add_self, zero_add]
    rw [e, qT w hw _ h]
  set u₃ := u₁ + u₂ with hu₃
  have hq₃ : qF Γ u₃ = 1 := by
    rw [hu₃, B905.F2Quad.q_add (qF Γ) u₁ u₂, hq₁, hq₂, polar_qF, hb₁₂]; decide
  have hu₃O : u₃ ∈ O := O.add_mem hu₁O hu₂O
  have hu₁T : u₁ ∉ T := fun h => by
    have := (memO u₂).1 hu₂O u₁ h; rw [hb₁₂] at this; exact one_ne_zero this
  have hu₂T : u₂ ∉ T := fun h => by
    have := (memO u₁).1 hu₁O u₂ h; rw [hB, hb₁₂] at this; exact one_ne_zero this
  have hu₃T : u₃ ∉ T := fun h => by rw [hTq u₃ h] at hq₃; exact zero_ne_one hq₃
  have hdec' : ∀ w ∈ O, w ∈ T ∨ w + u₁ ∈ T ∨ w + u₂ ∈ T ∨ w + u₃ ∈ T := by
    intro w hw
    rcases hdec w hw with h | h | h | h
    · exact Or.inl h
    · exact Or.inr (Or.inl h)
    · exact Or.inr (Or.inr (Or.inl h))
    · exact Or.inr (Or.inr (Or.inr (by rw [hu₃, ← add_assoc]; exact h)))
  -- the action on `X = T^⊥/T`
  have R1 : ∀ b, rho L b u₃ + u₃ ∈ T := by
    intro b
    have hzO := rho_orth Γ L b u₃ hu₃O
    have hqz : qF Γ (rho L b u₃) = 1 := by rw [rho_qF, hq₃]
    rcases hdec' _ hzO with h | h | h | h
    · rw [hTq _ h] at hqz; exact absurd hqz zero_ne_one
    · rw [qclass _ hzO u₁ h, hq₁] at hqz; exact absurd hqz zero_ne_one
    · rw [qclass _ hzO u₂ h, hq₂] at hqz; exact absurd hqz zero_ne_one
    · exact h
  have R2 : ∀ b, rho L b u₁ + u₁ ∈ T ∨ rho L b u₁ + u₂ ∈ T := by
    intro b
    have hzO := rho_orth Γ L b u₁ hu₁O
    have hqz : qF Γ (rho L b u₁) = 0 := by rw [rho_qF, hq₁]
    rcases hdec' _ hzO with h | h | h | h
    · exfalso; apply hu₁T
      rw [← rho_invol Γ L b u₁, rho_toral Γ L b _ h]; exact h
    · exact Or.inl h
    · exact Or.inr h
    · rw [qclass _ hzO u₃ h, hq₃] at hqz; exact absurd hqz one_ne_zero
  have shiftT : ∀ b w u, w + u ∈ T → rho L b u + u ∈ T → rho L b w + w ∈ T := by
    intro b w u hwu hu
    have h1 : rho L b w + rho L b u = w + u := by rw [← rho_add]; exact rho_toral Γ L b _ hwu
    have h2 : rho L b w + w = rho L b u + u := by
      funext i
      have := congrFun h1 i
      simp only [Pi.add_apply] at this ⊢
      exact z2_four _ _ _ _ this
    rw [h2]; exact hu
  have R3 : ∀ b, rho L b u₁ + u₁ ∈ T → ∀ w ∈ O, rho L b w + w ∈ T := by
    intro b h1 w hw
    have h2 : rho L b u₂ + u₂ ∈ T := by
      have e : rho L b u₂ + u₂ = (rho L b u₃ + u₃) + (rho L b u₁ + u₁) := by
        rw [hu₃, rho_add]
        funext i
        simp only [Pi.add_apply]
        generalize rho L b u₁ i = A
        generalize rho L b u₂ i = B
        generalize u₁ i = C
        generalize u₂ i = D
        rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) A with rfl | rfl <;> rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) B with rfl | rfl <;>
          rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) C with rfl | rfl <;> rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) D with rfl | rfl <;> rfl
      rw [e]; exact T.add_mem (R1 b) h1
    rcases hdec' w hw with h | h | h | h
    · rw [rho_toral Γ L b w h, R62.vec2_add_self]; exact T.zero_mem
    · exact shiftT b w u₁ h h1
    · exact shiftT b w u₂ h h2
    · exact shiftT b w u₃ h (R1 b)
  have R4 : ∀ b, rho L b u₁ + u₂ ∈ T → ∀ w ∈ O, rho L b w = w → InCoset T u₃ w := by
    intro b h12 w hw hfix
    have fixOf : ∀ u, w + u ∈ T → rho L b u = u := by
      intro u h
      have := rho_toral Γ L b _ h
      rw [rho_add, hfix] at this
      exact add_left_cancel this
    rcases hdec' w hw with h | h | h | h
    · exact Or.inl h
    · exfalso; apply hu₃T; rw [hu₃, ← fixOf u₁ h]; exact h12
    · exfalso; apply hu₃T
      have h21 : rho L b u₂ + u₁ ∈ T := by
        have := rho_toral Γ L b _ h12
        rw [rho_add, rho_invol] at this
        rw [add_comm, this]; exact h12
      rw [hu₃, add_comm, ← fixOf u₂ h]; exact h21
    · exact Or.inr h
  have inU₃_rho : ∀ b x, InCoset T u₃ x → InCoset T u₃ (rho L b x) := by
    intro b x hx
    rcases hx with hx | hx
    · exact Or.inl (by rw [rho_toral Γ L b x hx]; exact hx)
    · right
      have e : rho L b x + u₃ = rho L b (x + u₃) + (rho L b u₃ + u₃) := by
        rw [rho_add]
        funext i
        simp only [Pi.add_apply]
        generalize rho L b x i = A
        generalize rho L b u₃ i = B
        generalize u₃ i = C
        rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) A with rfl | rfl <;> rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) B with rfl | rfl <;>
          rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) C with rfl | rfl <;> rfl
      rw [e, rho_toral Γ L b _ hx]
      exact T.add_mem hx (R1 b)
  -- half-projections and lines
  let InLine : (Fin r → ZMod 2) → (Fin c → ZMod 2) → Prop := fun a u =>
    ∀ v p, redHom Γ v ∈ T → v + L.S a *ᵥ v = (2 : ℤ) • p → InCoset T u (redHom Γ p)
  have toLine : ∀ (y : Fin c → ℤ) a, InLine a (redHom Γ y) → ∀ v, redHom Γ v ∈ T →
      ∃ w : Fin c → ℤ, ∃ n : ℤ, redHom Γ w ∈ T ∧ v + L.S a *ᵥ v = (2 : ℤ) • (w + n • y) := by
    intro y a h v hv
    obtain ⟨p, hp⟩ := halfProj_exists Γ L a v hv
    rcases h v p hv hp with h1 | h1
    · exact ⟨p, 0, h1, by rw [zero_smul, add_zero]; exact hp⟩
    · refine ⟨p + y, -1, by rw [map_add]; exact h1, ?_⟩
      rw [hp, neg_one_smul, add_neg_cancel_right]
  have hydO : ∀ y : Fin c → ℤ, redHom Γ y ∈ O →
      ∀ m, redHom Γ m ∈ T → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m) := by
    intro y hy m hm
    have := (memO _).1 hy _ hm
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd, dot_G_comm] at this
    exact this
  have lineL : ∀ y : Fin c → ℤ, redHom Γ y ∈ O → redHom Γ y ∉ T →
      (∀ a, InLine a (redHom Γ y)) → 8 * r ≤ 5 * c := fun y hyO hyT h =>
    L_of_defectOne_line Γ L F h8 hT hk hc y (hydO y hyO) hyT (fun a => toLine y a (h a))
  have lineEx : ∀ a, InLine a u₁ ∨ InLine a u₂ ∨ InLine a u₃ := by
    intro a
    by_cases hall : ∀ v p, redHom Γ v ∈ T → v + L.S a *ᵥ v = (2 : ℤ) • p → redHom Γ p ∈ T
    · exact Or.inl (fun v p hv hp => Or.inl (hall v p hv hp))
    push_neg at hall
    obtain ⟨v₀, p₀, hv₀, hp₀, hp₀T⟩ := hall
    have hp₀O := halfProj_orth Γ L F hT a v₀ p₀ hv₀ hp₀
    have key : ∀ u, redHom Γ p₀ + u ∈ T → InLine a u := by
      intro u hu v p hv hp
      rcases halfProj_image_line Γ L F hT hk hc a v₀ v p₀ p hv₀ hv hp₀ hp with h | h | h
      · exact absurd h hp₀T
      · exact Or.inl h
      · right
        have e : redHom Γ p + u = redHom Γ (p₀ + p) + (redHom Γ p₀ + u) := by
          rw [map_add]
          funext i
          simp only [Pi.add_apply]
          generalize redHom Γ p i = A
          generalize redHom Γ p₀ i = B
          generalize u i = C
          revert A B C; decide
        rw [e]; exact T.add_mem h hu
    rcases hdec' _ hp₀O with h | h | h | h
    · exact absurd h hp₀T
    · exact Or.inl (key u₁ h)
    · exact Or.inr (Or.inl (key u₂ h))
    · exact Or.inr (Or.inr (key u₃ h))
  obtain ⟨y₁, rfl⟩ := redHom_surjective Γ u₁
  obtain ⟨y₂, rfl⟩ := redHom_surjective Γ u₂
  have hy₃ : redHom Γ (y₁ + y₂) = u₃ := by rw [map_add]
  by_cases hA : ∃ b, rho L b (redHom Γ y₁) + redHom Γ y₁ ∉ T
  · -- some `ρ(b)` swaps the singular lines: everything lies in `ℓ₃`
    obtain ⟨b, hb⟩ := hA
    have hb₂ := (R2 b).resolve_left hb
    apply lineL (y₁ + y₂) (by rw [hy₃]; exact hu₃O) (by rw [hy₃]; exact hu₃T)
    intro a v p hv hp
    rw [hy₃]
    have hpO := halfProj_orth Γ L F hT a v p hv hp
    rcases R2 a with ha | ha
    · have hab : rho L (a + b) (redHom Γ y₁) + redHom Γ y₂ ∈ T := by
        rw [rho_mul Γ L]
        have h1 := R3 a ha _ (rho_orth Γ L b _ hu₁O)
        have e : rho L a (rho L b (redHom Γ y₁)) + redHom Γ y₂ =
            (rho L a (rho L b (redHom Γ y₁)) + rho L b (redHom Γ y₁)) +
              (rho L b (redHom Γ y₁) + redHom Γ y₂) := by
          funext i
          simp only [Pi.add_apply]
          exact (z2_three _ _ _).2
        rw [e]; exact T.add_mem h1 hb₂
      obtain ⟨pb, hpb⟩ := halfProj_exists Γ L b v hv
      have hpab := halfProj_cocycle L a b v p pb hp hpb
      have h1 := R4 (a + b) hab _ (halfProj_orth Γ L F hT _ v _ hv hpab)
        (halfProj_rho_fixed Γ L _ v _ hpab)
      have h2 := R4 b hb₂ _ (halfProj_orth Γ L F hT _ v _ hv hpb)
        (halfProj_rho_fixed Γ L _ v _ hpb)
      have hrho : rho L b (redHom Γ p) =
          redHom Γ (pb + L.S b *ᵥ p - L.S b *ᵥ v) + redHom Γ pb + redHom Γ v := by
        rw [map_sub, map_add, redHom_S Γ L b p, redHom_S_toral Γ L b v hv]
        funext i
        simp only [Pi.add_apply, Pi.sub_apply]
        generalize rho L b (redHom Γ p) i = A
        generalize redHom Γ pb i = B
        generalize redHom Γ v i = C
        rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) A with rfl | rfl <;> rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) B with rfl | rfl <;>
          rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) C with rfl | rfl <;> rfl
      have h3 : InCoset T u₃ (rho L b (redHom Γ p)) := by
        rw [hrho]; exact (h1.add h2).add (InCoset.of_mem hv)
      have := inU₃_rho b _ h3
      rwa [rho_invol] at this
    · exact R4 a ha _ hpO (halfProj_rho_fixed Γ L a v p hp)
  · -- every `ρ(b)` acts trivially on `X`: the classes are additive
    push_neg at hA
    have hfixX : ∀ b, ∀ w ∈ O, rho L b w + w ∈ T := fun b => R3 b (hA b)
    have hadd : ∀ a b v pa pb pab, redHom Γ v ∈ T → v + L.S a *ᵥ v = (2 : ℤ) • pa →
        v + L.S b *ᵥ v = (2 : ℤ) • pb → v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab →
        redHom Γ pab + (redHom Γ pa + redHom Γ pb) ∈ T := by
      intro a b v pa pb pab hv ha hb hab
      have h1 := halfProj_class_cocycle Γ L a b v pa pb pab hv ha hb hab
      have h2 := hfixX b _ (halfProj_orth Γ L F hT a v pa hv ha)
      have e : redHom Γ pab + (redHom Γ pa + redHom Γ pb) =
          redHom Γ (pab - pb - L.S b *ᵥ pa) + (rho L b (redHom Γ pa) + redHom Γ pa) := by
        rw [map_sub, map_sub, redHom_S Γ L b pa]
        funext i
        simp only [Pi.add_apply, Pi.sub_apply]
        generalize redHom Γ pab i = A
        generalize redHom Γ pa i = B
        generalize redHom Γ pb i = C
        generalize rho L b (redHom Γ pa) i = D
        rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) A with rfl | rfl <;> rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) B with rfl | rfl <;>
          rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) C with rfl | rfl <;> rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) D with rfl | rfl <;> rfl
      rw [e]; exact T.add_mem h1 h2
    have closed : ∀ u a b, InLine a u → InLine b u → InLine (a + b) u := by
      intro u a b ha hb v p hv hp
      obtain ⟨pa, hpa⟩ := halfProj_exists Γ L a v hv
      obtain ⟨pb, hpb⟩ := halfProj_exists Γ L b v hv
      have h := hadd a b v pa pb p hv hpa hpb hp
      have e : redHom Γ p = (redHom Γ p + (redHom Γ pa + redHom Γ pb)) +
          (redHom Γ pa + redHom Γ pb) := by
        rw [add_assoc, R62.vec2_add_self, add_zero]
      rw [e]
      exact (InCoset.of_mem h).add ((ha v pa hv hpa).add (hb v pb hv hpb))
    let Asub : (Fin c → ZMod 2) → AddSubgroup (Fin r → ZMod 2) := fun u =>
      { carrier := {a | InLine a u}
        add_mem' := fun {a b} ha hb => closed u a b ha hb
        zero_mem' := by
          intro v p hv hp
          rw [L.S_zero, Matrix.one_mulVec, ← two_smul ℤ v] at hp
          rw [← R58.vec_cancel_two hp]; exact Or.inl hv
        neg_mem' := by
          intro a ha
          have : -a = a := by funext i; exact ZMod.neg_eq_self_mod_two (a i)
          show InLine (-a) u
          rw [this]; exact ha }
    have hmemA : ∀ u a, a ∈ Asub u ↔ InLine a u := fun u a => Iff.rfl
    rcases addSubgroup_union_three (Asub (redHom Γ y₁)) (Asub (redHom Γ y₂)) (Asub u₃)
        lineEx with h | h | h | ⟨h1, -, -⟩
    · exact lineL y₁ hu₁O hu₁T (fun a => (hmemA _ a).1 (h ▸ AddSubgroup.mem_top a))
    · exact lineL y₂ hu₂O hu₂T (fun a => (hmemA _ a).1 (h ▸ AddSubgroup.mem_top a))
    · exact lineL (y₁ + y₂) (by rw [hy₃]; exact hu₃O) (by rw [hy₃]; exact hu₃T)
        (fun a => by rw [hy₃]; exact (hmemA _ a).1 (h ▸ AddSubgroup.mem_top a))
    · -- the singular line `ℓ₁` on a subgroup of index 2
      obtain ⟨r', φ, hφA, hφsurj⟩ := exists_param (Asub (redHom Γ y₁))
      exact L_of_defectOne_singular_line_sub Γ L F hT hk hc y₁ (hydO y₁ hu₁O)
        ((qF_redHom_eq_zero_iff Γ y₁).1 hq₁) hu₁T φ
        (card_range_le_two_mul L _ h1 φ hφsurj)
        (fun b => toLine y₁ (φ b) ((hmemA _ _).1 (hφA b)))

/-! ### Corollaries: deficiency at most one, and the remaining rigid gap -/

/-- **L for toral deficiency at most one.** If `2^c ≤ 4 |K|²` (i.e. `2t + 2 ≥ c`), then
`8 r ≤ 5 c` (K11's maximal case `2t = c` together with `L_of_defectOne`). -/
theorem L_of_defect_le_one (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hK : 2 ^ c ≤ Nat.card {a // L.S a = 1} ^ 2 * 4) :
    8 * r ≤ 5 * c := by
  have h8 := eight_dvd_rank_of_even_unimodular Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one
  have horb := card_eq_kernel_mul_image L
  obtain ⟨k, -, hk⟩ := (Nat.dvd_prime_pow Nat.prime_two).1 (Dvd.intro _ horb.symm)
  have hle := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hle hK
  have h1 : k * 2 ≤ c := (Nat.pow_le_pow_iff_right (by norm_num)).1 hle
  have h2 : c ≤ k * 2 + 2 := by
    have : 2 ^ c ≤ 2 ^ (k * 2 + 2) := by rw [pow_add]; exact hK
    exact (Nat.pow_le_pow_iff_right (by norm_num)).1 this
  obtain ⟨m, hm⟩ := h8
  rcases (show c = 2 * k ∨ c = 2 * k + 2 by omega) with hc | hc
  · exact lattice_core_L_of_maximal_toral Γ L F hT (by rw [hk, ← pow_mul, hc, mul_comm])
  · exact L_of_defectOne Γ L F hT hk hc

/-- **A minus-rigid counterexample has deficiency at least two.** Under the hypotheses of R62's
`rigid_counterexample_constraints` (in particular `5c < 8r`), besides `RigidConstraints` the
toral rank `t = r − e` satisfies `2t + 4 ≤ c`. -/
theorem rigid_counterexample_defectTwo (hE8 : R14.E8RankBound) (hc : 0 < c) (h8 : 8 ∣ c)
    (hr : r ≤ 2 * c) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hR : R61.MinusRigid L) {e : ℕ}
    (he : Nat.card (Set.range L.S) = 2 ^ e) (a : Fin r → ZMod 2) (ha : L.S a ≠ 1)
    {cp μ : ℕ} (Vp : R62.FixBasis L 0 (R60.plusLat L a) cp)
    (Vm : R62.FixBasis L 0 (R60.minusLat L a) μ) (hbad : 5 * c < 8 * r) :
    R62.RigidConstraints c e μ (r - e) ∧ 2 * (r - e) + 4 ≤ c := by
  have hRC := R62.rigid_counterexample_constraints hE8 hc h8 hr Γ L F hT hR he a ha Vp Vm hbad
  refine ⟨hRC, ?_⟩
  have horb := card_eq_kernel_mul_image L
  rw [he] at horb
  have hre : e ≤ r := by
    by_contra h
    push_neg at h
    haveI : Nonempty {a // L.S a = 1} := ⟨⟨0, L.S_zero⟩⟩
    have hpos : 0 < Nat.card {a // L.S a = 1} := Nat.card_pos
    have : 2 ^ r < 2 ^ e := Nat.pow_lt_pow_right (by norm_num) h
    have : 2 ^ e ≤ Nat.card {a // L.S a = 1} * 2 ^ e := Nat.le_mul_of_pos_left _ hpos
    omega
  have hKc : Nat.card {a // L.S a = 1} = 2 ^ (r - e) := by
    have h2 : 2 ^ r = 2 ^ (r - e) * 2 ^ e := by rw [← pow_add]; congr 1; omega
    rw [h2] at horb
    exact (Nat.eq_of_mul_eq_mul_right (by positivity) horb).symm
  obtain ⟨-, -, ht, -⟩ := hRC
  by_contra hlt
  obtain ⟨m, hm⟩ := h8
  rcases (show c = 2 * (r - e) ∨ c = 2 * (r - e) + 2 by omega) with hc' | hc'
  · have := lattice_core_L_of_maximal_toral Γ L F hT (by rw [hKc, ← pow_mul, hc', mul_comm])
    omega
  · have := L_of_defectOne Γ L F hT hKc hc'
    omega

/-- **The smallest remaining rigid gap is `(24, 6, 6, 10)`.** For a minus-rigid type-zero
counterexample to L (given `E8RankBound`), with image rank `e`, moved rank `μ` and toral rank
`t = r − e`: `c ≥ 24`, and if `c = 24` then `e ≥ 6`, and if moreover `e = 6` then `μ ≥ 6` and
`t ≥ 10`. The tuple `(24, 6, 6, 10)` itself satisfies all proved constraints
(`R63.rigid_gap_witness_defectTwo`), so this bound is the best the present constraints give. -/
theorem rigid_gap_minimal_after_defectOne (hE8 : R14.E8RankBound) (hc : 0 < c) (h8 : 8 ∣ c)
    (hr : r ≤ 2 * c) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hR : R61.MinusRigid L) {e : ℕ}
    (he : Nat.card (Set.range L.S) = 2 ^ e) (a : Fin r → ZMod 2) (ha : L.S a ≠ 1)
    {cp μ : ℕ} (Vp : R62.FixBasis L 0 (R60.plusLat L a) cp)
    (Vm : R62.FixBasis L 0 (R60.minusLat L a) μ) (hbad : 5 * c < 8 * r) :
    24 ≤ c ∧ (c = 24 → 6 ≤ e ∧ (e = 6 → 6 ≤ μ ∧ 10 ≤ r - e)) := by
  obtain ⟨h1, h2⟩ := rigid_counterexample_defectTwo hE8 hc h8 hr Γ L F hT hR he a ha Vp Vm hbad
  exact R63.rigid_gap_minimal_defectTwo c e μ (r - e) h1 h2

end R64
end B905.LatticeL
