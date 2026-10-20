import B905L_R34_Main

/-!
# Round 35 (part 1): the Niemeier lattice `D24⁺` and its isometries

This is the rank-24 analogue of `B905L_R32_D16.lean` (and of the monomiality part of
`B905L_R32_Reduce.lean`).

* `dBm`: an integral basis of `2·D24⁺ ⊂ ℤ^24` (columns), upper triangular, so that the lattice
  vector with coordinate vector `x` has *doubled orthonormal coordinates* `z(x) = dBm *ᵥ x`.
  Explicitly the basis of `D24⁺ ⊂ ½ℤ^24` is `2e₁, e₁+e₂, e₂+e₃, …, e₂₂+e₂₃, (½,…,½)`.
* `d24G`: its Gram matrix (`dBmᵀ dBm = 4 • d24G`), and `D24plus : GramData 24`.
* `d24_isometry_monomial`: **every integral isometry of `d24G` is a signed permutation in the
  orthonormal frame**: `dBm * S = P * dBm` with `P` a signed permutation matrix.
-/

open Matrix

namespace B905.LatticeL
namespace R35

/-- The doubled orthonormal coordinates of the basis of `D24⁺` (columns). -/
def dBm : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j =>
  if j.val = 23 then 1 else if j.val = 0 then (if i.val = 0 then 4 else 0)
  else if i.val = j.val ∨ i.val + 1 = j.val then 2 else 0

/-- **The Gram matrix of `D24⁺`** in the basis `2e₁, e₁+e₂, …, e₂₂+e₂₃, (½,…,½)`. -/
def d24G : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j =>
  if i = j then (if i.val = 0 then 4 else if i.val = 23 then 6 else 2)
  else if i.val = 23 ∨ j.val = 23 then 1
  else if i.val + j.val = 1 then 2
  else if i.val + 1 = j.val ∨ j.val + 1 = i.val then 1 else 0

theorem gram_eq : dBmᵀ * dBm = (4 : ℤ) • d24G := by decide +kernel

theorem dBm_tri : dBm.BlockTriangular id := by
  intro i j h; simp only [id] at h; unfold dBm; simp only [of_apply]
  revert i j; decide +kernel

theorem dBm_det : dBm.det = 2 ^ 24 := by
  rw [det_of_upperTriangular dBm_tri]; decide +kernel

theorem d24G_det : d24G.det = 1 := by
  have h := congrArg det gram_eq
  rw [det_mul, det_transpose, det_smul, dBm_det, Fintype.card_fin] at h
  have h2 : (4:ℤ) ^ 24 * d24G.det = 4 ^ 24 * 1 := by rw [← h]; norm_num
  exact mul_left_cancel₀ (by norm_num) h2

theorem d24G_symm : d24Gᵀ = d24G := by decide +kernel

theorem d24G_even : ∀ i, 2 ∣ d24G i i := by decide +kernel

theorem dBm_inj (x : Fin 24 → ℤ) (h : dBm *ᵥ x = 0) : x = 0 := by
  have h1 : dBm.adjugate *ᵥ (dBm *ᵥ x) = (2 ^ 24 : ℤ) • x := by
    rw [mulVec_mulVec, adjugate_mul, dBm_det, smul_mulVec, one_mulVec]
  rw [h, mulVec_zero] at h1
  funext i
  have := congrFun h1 i
  simp at this
  simpa using this

/-- Doubled coordinates turn the form into `4×` the standard dot product. -/
theorem z_dot (x y : Fin 24 → ℤ) :
    (dBm *ᵥ x) ⬝ᵥ (dBm *ᵥ y) = 4 * (x ⬝ᵥ (d24G *ᵥ y)) := by
  have : x ⬝ᵥ ((dBmᵀ * dBm) *ᵥ y) = (dBm *ᵥ x) ⬝ᵥ (dBm *ᵥ y) := by
    rw [← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose]
  rw [← this, gram_eq, smul_mulVec, dotProduct_smul, smul_eq_mul]

theorem d24G_posDef (x : Fin 24 → ℤ) (hx : x ≠ 0) : 0 < x ⬝ᵥ (d24G *ᵥ x) := by
  have h := z_dot x x
  have hne : dBm *ᵥ x ≠ 0 := fun h0 => hx (dBm_inj x h0)
  have : 0 < (dBm *ᵥ x) ⬝ᵥ (dBm *ᵥ x) := by
    have h0 : 0 ≤ (dBm *ᵥ x) ⬝ᵥ (dBm *ᵥ x) :=
      Finset.sum_nonneg (fun i _ => mul_self_nonneg _)
    rcases h0.lt_or_eq with h1 | h1
    · exact h1
    · exact absurd (dotProduct_self_eq_zero.1 h1.symm) hne
  omega

/-- **`D24⁺`** as a `GramData 24`. -/
def D24plus : GramData 24 where
  G := d24G
  symm := d24G_symm
  posDef := d24G_posDef
  evenDiag := d24G_even
  det_one := d24G_det

/-! ### Preimages of frame vectors -/

/-- Half differences used to invert `dBm`. -/
def preW (v : Fin 24 → ℤ) (k : Fin 24) : ℤ := (v k - v 23) / 2

/-- Alternating tail sums used to invert `dBm`. -/
def preY1 (v : Fin 24 → ℤ) (i : Fin 24) : ℤ :=
  ∑ k : Fin 24, if i.val ≤ k.val ∧ k.val ≤ 22 then (-1) ^ (k.val - i.val) * preW v k else 0

/-- A preimage under `dBm` (correct on the lattice `2·D24⁺`). -/
def dPre (v : Fin 24 → ℤ) : Fin 24 → ℤ := fun i =>
  if i.val = 23 then v 23 else if i.val = 0 then (preW v 0 - preY1 v 1) / 2 else preY1 v i

/-- The standard basis vector `e_i` of `ℤ^24`. -/
def dE (i : Fin 24) : Fin 24 → ℤ := fun k => if k = i then 1 else 0

theorem pre_p : ∀ i : Fin 24, dBm *ᵥ dPre (4 • dE i) = 4 • dE i := by decide +kernel

theorem pre_u_0 : ∀ j : Fin 24, (0 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 0 + 2 • dE j) = 2 • dE 0 + 2 • dE j := by decide +kernel

theorem pre_u_1 : ∀ j : Fin 24, (1 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 1 + 2 • dE j) = 2 • dE 1 + 2 • dE j := by decide +kernel

theorem pre_u_2 : ∀ j : Fin 24, (2 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 2 + 2 • dE j) = 2 • dE 2 + 2 • dE j := by decide +kernel

theorem pre_u_3 : ∀ j : Fin 24, (3 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 3 + 2 • dE j) = 2 • dE 3 + 2 • dE j := by decide +kernel

theorem pre_u_4 : ∀ j : Fin 24, (4 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 4 + 2 • dE j) = 2 • dE 4 + 2 • dE j := by decide +kernel

theorem pre_u_5 : ∀ j : Fin 24, (5 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 5 + 2 • dE j) = 2 • dE 5 + 2 • dE j := by decide +kernel

theorem pre_u_6 : ∀ j : Fin 24, (6 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 6 + 2 • dE j) = 2 • dE 6 + 2 • dE j := by decide +kernel

theorem pre_u_7 : ∀ j : Fin 24, (7 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 7 + 2 • dE j) = 2 • dE 7 + 2 • dE j := by decide +kernel

theorem pre_u_8 : ∀ j : Fin 24, (8 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 8 + 2 • dE j) = 2 • dE 8 + 2 • dE j := by decide +kernel

theorem pre_u_9 : ∀ j : Fin 24, (9 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 9 + 2 • dE j) = 2 • dE 9 + 2 • dE j := by decide +kernel

theorem pre_u_10 : ∀ j : Fin 24, (10 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 10 + 2 • dE j) = 2 • dE 10 + 2 • dE j := by decide +kernel

theorem pre_u_11 : ∀ j : Fin 24, (11 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 11 + 2 • dE j) = 2 • dE 11 + 2 • dE j := by decide +kernel

theorem pre_u_12 : ∀ j : Fin 24, (12 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 12 + 2 • dE j) = 2 • dE 12 + 2 • dE j := by decide +kernel

theorem pre_u_13 : ∀ j : Fin 24, (13 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 13 + 2 • dE j) = 2 • dE 13 + 2 • dE j := by decide +kernel

theorem pre_u_14 : ∀ j : Fin 24, (14 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 14 + 2 • dE j) = 2 • dE 14 + 2 • dE j := by decide +kernel

theorem pre_u_15 : ∀ j : Fin 24, (15 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 15 + 2 • dE j) = 2 • dE 15 + 2 • dE j := by decide +kernel

theorem pre_u_16 : ∀ j : Fin 24, (16 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 16 + 2 • dE j) = 2 • dE 16 + 2 • dE j := by decide +kernel

theorem pre_u_17 : ∀ j : Fin 24, (17 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 17 + 2 • dE j) = 2 • dE 17 + 2 • dE j := by decide +kernel

theorem pre_u_18 : ∀ j : Fin 24, (18 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 18 + 2 • dE j) = 2 • dE 18 + 2 • dE j := by decide +kernel

theorem pre_u_19 : ∀ j : Fin 24, (19 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 19 + 2 • dE j) = 2 • dE 19 + 2 • dE j := by decide +kernel

theorem pre_u_20 : ∀ j : Fin 24, (20 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 20 + 2 • dE j) = 2 • dE 20 + 2 • dE j := by decide +kernel

theorem pre_u_21 : ∀ j : Fin 24, (21 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 21 + 2 • dE j) = 2 • dE 21 + 2 • dE j := by decide +kernel

theorem pre_u_22 : ∀ j : Fin 24, (22 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 22 + 2 • dE j) = 2 • dE 22 + 2 • dE j := by decide +kernel

theorem pre_u_23 : ∀ j : Fin 24, (23 : Fin 24) ≠ j →
    dBm *ᵥ dPre (2 • dE 23 + 2 • dE j) = 2 • dE 23 + 2 • dE j := by decide +kernel

theorem pre_u : ∀ i j : Fin 24, i ≠ j →
    dBm *ᵥ dPre (2 • dE i + 2 • dE j) = 2 • dE i + 2 • dE j := by
  intro i
  fin_cases i
  · exact pre_u_0
  · exact pre_u_1
  · exact pre_u_2
  · exact pre_u_3
  · exact pre_u_4
  · exact pre_u_5
  · exact pre_u_6
  · exact pre_u_7
  · exact pre_u_8
  · exact pre_u_9
  · exact pre_u_10
  · exact pre_u_11
  · exact pre_u_12
  · exact pre_u_13
  · exact pre_u_14
  · exact pre_u_15
  · exact pre_u_16
  · exact pre_u_17
  · exact pre_u_18
  · exact pre_u_19
  · exact pre_u_20
  · exact pre_u_21
  · exact pre_u_22
  · exact pre_u_23

/-- The half basis, `dBm = 2 dBh + (column 23 of ones)`. -/
def dBh : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j =>
  if j.val = 23 then 0 else if j.val = 0 then (if i.val = 0 then 2 else 0)
  else if i.val = j.val ∨ i.val + 1 = j.val then 1 else 0

theorem dBm_split :
    dBm = 2 • dBh + Matrix.of (fun _ j => if j.val = 23 then (1 : ℤ) else 0) := by
  decide +kernel

/-- All doubled coordinates of a lattice vector have the parity of `x 23`. -/
theorem z_parity (x : Fin 24 → ℤ) (a : Fin 24) : (dBm *ᵥ x) a = 2 * (dBh *ᵥ x) a + x 23 := by
  rw [dBm_split, add_mulVec, smul_mulVec]
  simp only [Pi.add_apply, Pi.smul_apply, mulVec, dotProduct, of_apply]
  congr 1
  rw [Finset.sum_eq_single (23 : Fin 24)]
  · simp
  · intro b _ hb
    have : b.val ≠ 23 := fun h => hb (Fin.ext h)
    simp [this]
  · simp

lemma dE_dot (i j : Fin 24) : dE i ⬝ᵥ dE j = if i = j then 1 else 0 := by
  unfold dE dotProduct
  by_cases h : i = j
  · subst h; simp
  · rw [if_neg h]
    apply Finset.sum_eq_zero
    intro k _
    by_cases hk : k = i
    · subst hk; simp [h]
    · simp [hk]

/-! ### Pure lemmas on integer vectors -/

section Pure
variable {n : Type*} [Fintype n] [DecidableEq n]

omit [DecidableEq n] in
lemma sum_sq_ge_of_odd (r : n → ℤ) (h : ∀ a, ¬ 2 ∣ r a) :
    (Fintype.card n : ℤ) ≤ r ⬝ᵥ r := by
  have : ∀ a, (1 : ℤ) ≤ r a * r a := by
    intro a
    have h1 : r a ≠ 0 := fun h0 => h a (h0 ▸ dvd_zero 2)
    nlinarith [mul_self_pos.2 h1]
  calc (Fintype.card n : ℤ) = ∑ _a : n, (1 : ℤ) := by simp
    _ ≤ ∑ a, r a * r a := Finset.sum_le_sum (fun a _ => this a)

/-- A vector of norm `4`: either `±2 e_a`, or entries in `{-1,0,1}` with a zero entry (when the
dimension is `> 4`). -/
lemma norm4_cases (v : n → ℤ) (hv : v ⬝ᵥ v = 4) (hcard : 4 < Fintype.card n) :
    (∃ a, (v a = 2 ∨ v a = -2) ∧ ∀ b, b ≠ a → v b = 0) ∨
      ((∀ b, -1 ≤ v b ∧ v b ≤ 1) ∧ ∃ a, v a = 0) := by
  have hsum : ∑ b, v b * v b = 4 := hv
  have hnn : ∀ b, 0 ≤ v b * v b := fun b => mul_self_nonneg _
  by_cases h : ∃ a, 2 ≤ v a ∨ v a ≤ -2
  · obtain ⟨a, ha⟩ := h
    left
    have hsplit := Finset.add_sum_erase Finset.univ (fun b => v b * v b) (Finset.mem_univ a)
    have hrest : 0 ≤ ∑ b ∈ Finset.univ.erase a, v b * v b := Finset.sum_nonneg (fun b _ => hnn b)
    have hsq : 4 ≤ v a * v a := by rcases ha with h | h <;> nlinarith
    have hrest0 : ∑ b ∈ Finset.univ.erase a, v b * v b = 0 := by linarith
    have hva : v a * v a = 4 := by linarith
    refine ⟨a, ?_, ?_⟩
    · have : (v a - 2) * (v a + 2) = 0 := by ring_nf; linarith
      rcases mul_eq_zero.1 this with h | h
      · left; linarith
      · right; linarith
    · intro b hb
      have := (Finset.sum_eq_zero_iff_of_nonneg (fun b _ => hnn b)).1 hrest0 b
        (Finset.mem_erase.2 ⟨hb, Finset.mem_univ b⟩)
      exact mul_self_eq_zero.1 this
  · right
    push_neg at h
    refine ⟨fun b => ⟨by linarith [(h b).2], by linarith [(h b).1]⟩, ?_⟩
    by_contra h0
    push_neg at h0
    have : (Fintype.card n : ℤ) ≤ v ⬝ᵥ v := by
      have : ∀ a, (1 : ℤ) ≤ v a * v a := fun a => by
        have := h0 a
        nlinarith [mul_self_pos.2 this]
      calc (Fintype.card n : ℤ) = ∑ _a : n, (1 : ℤ) := by simp
        _ ≤ ∑ a, v a * v a := Finset.sum_le_sum (fun a _ => this a)
    have : (4 : ℤ) < Fintype.card n := by exact_mod_cast hcard
    linarith

omit [DecidableEq n] in
/-- If `|v_b| ≤ 1` for all `b`, `w·w = 2` and `w·v = 2`, then `w` vanishes where `v` does. -/
lemma support_of_dot (v w : n → ℤ) (hv : ∀ b, -1 ≤ v b ∧ v b ≤ 1) (hw : w ⬝ᵥ w = 2)
    (hwv : w ⬝ᵥ v = 2) (a : n) (ha : v a = 0) : w a = 0 := by
  have hterm : ∀ b, 0 ≤ w b * w b - w b * v b := by
    intro b
    obtain ⟨h1, h2⟩ := hv b
    rcases le_or_gt 0 (w b) with hw0 | hw0
    · nlinarith
    · nlinarith
  have hsum : ∑ b, (w b * w b - w b * v b) = 0 := by
    rw [Finset.sum_sub_distrib]
    have e1 : ∑ b, w b * w b = 2 := hw
    have e2 : ∑ b, w b * v b = 2 := hwv
    rw [e1, e2]; ring
  have := (Finset.sum_eq_zero_iff_of_nonneg (fun b _ => hterm b)).1 hsum a (Finset.mem_univ a)
  rw [ha, mul_zero, sub_zero] at this
  exact mul_self_eq_zero.1 this

end Pure

/-! ### Isometries of `D24⁺` are monomial in the orthonormal frame -/

section Monomial

variable (S : Matrix (Fin 24) (Fin 24) ℤ)

/-- The lattice vector `2 e_i` (doubled coordinates `4 e_i`). -/
def pv (i : Fin 24) : Fin 24 → ℤ := dPre (4 • dE i)

/-- The root `e_i + e_j` (doubled coordinates `2 e_i + 2 e_j`). -/
def uv (i j : Fin 24) : Fin 24 → ℤ := dPre (2 • dE i + 2 • dE j)

lemma z_pv (i : Fin 24) : dBm *ᵥ pv i = 4 • dE i := pre_p i

lemma z_uv {i j : Fin 24} (h : i ≠ j) : dBm *ᵥ uv i j = 2 • dE i + 2 • dE j := pre_u i j h

lemma z_inj {x y : Fin 24 → ℤ} (h : dBm *ᵥ x = dBm *ᵥ y) : x = y := by
  have := dBm_inj (x - y) (by rw [mulVec_sub, h, sub_self])
  exact sub_eq_zero.1 this

/-- Every lattice vector is determined by its doubled coordinates:
`4 x = ∑_k z(x)_k · (2 e_k)`. -/
lemma four_smul_eq (x : Fin 24 → ℤ) : (4 : ℤ) • x = ∑ k, (dBm *ᵥ x) k • pv k := by
  apply z_inj
  rw [mulVec_smul, mulVec_sum]
  simp only [mulVec_smul, z_pv]
  funext a
  simp only [Pi.smul_apply, Finset.sum_apply, smul_eq_mul, dE]
  rw [Finset.sum_eq_single a]
  · simp; ring
  · intro b _ hb; simp [Ne.symm hb]
  · simp

variable {S}

lemma iso_dot (hS : Sᵀ * d24G * S = d24G) (x y : Fin 24 → ℤ) :
    (S *ᵥ x) ⬝ᵥ (d24G *ᵥ (S *ᵥ y)) = x ⬝ᵥ (d24G *ᵥ y) := by
  calc (S *ᵥ x) ⬝ᵥ (d24G *ᵥ (S *ᵥ y)) = x ⬝ᵥ (Sᵀ *ᵥ (d24G *ᵥ (S *ᵥ y))) := by
        rw [dotProduct_comm, dotProduct_mulVec, ← mulVec_transpose, dotProduct_comm]
    _ = x ⬝ᵥ ((Sᵀ * d24G * S) *ᵥ y) := by rw [mulVec_mulVec, mulVec_mulVec]
    _ = x ⬝ᵥ (d24G *ᵥ y) := by rw [hS]

/-- Doubled coordinates of the image of `2 e_i`. -/
def Qv (S : Matrix (Fin 24) (Fin 24) ℤ) (i : Fin 24) : Fin 24 → ℤ := dBm *ᵥ (S *ᵥ pv i)

lemma zz_iso (hS : Sᵀ * d24G * S = d24G) (x y : Fin 24 → ℤ) :
    (dBm *ᵥ (S *ᵥ x)) ⬝ᵥ (dBm *ᵥ (S *ᵥ y)) = (dBm *ᵥ x) ⬝ᵥ (dBm *ᵥ y) := by
  rw [z_dot, z_dot, iso_dot hS]

omit S in
lemma even_of_norm8 (x : Fin 24 → ℤ) (h : (dBm *ᵥ x) ⬝ᵥ (dBm *ᵥ x) = 8) :
    ∀ a, 2 ∣ (dBm *ᵥ x) a := by
  by_contra hc
  push_neg at hc
  obtain ⟨a, ha⟩ := hc
  have hodd : ∀ b, ¬ 2 ∣ (dBm *ᵥ x) b := by
    intro b hb
    apply ha
    rw [z_parity] at hb ⊢
    omega
  have := sum_sq_ge_of_odd _ hodd
  simp only [Fintype.card_fin] at this
  omega

omit S in
lemma norm_u {i j : Fin 24} (h : i ≠ j) :
    (2 • dE i + 2 • dE j) ⬝ᵥ (2 • dE i + 2 • dE j) = 8 := by
  simp only [dotProduct_add, add_dotProduct, smul_dotProduct, dotProduct_smul, dE_dot,
    if_neg h, if_neg (Ne.symm h), if_pos rfl, smul_eq_mul]
  norm_num

omit S in
lemma norm_u' {i j : Fin 24} (h : i ≠ j) :
    (4 • dE i - (2 • dE i + 2 • dE j)) ⬝ᵥ (4 • dE i - (2 • dE i + 2 • dE j)) = 8 := by
  simp only [dotProduct_sub, sub_dotProduct, dotProduct_add, add_dotProduct, smul_dotProduct,
    dotProduct_smul, dE_dot, if_neg h, if_neg (Ne.symm h), if_pos rfl, smul_eq_mul]
  norm_num

omit S in
lemma dot_up {i j : Fin 24} (h : i ≠ j) : (2 • dE i + 2 • dE j) ⬝ᵥ (4 • dE i) = 8 := by
  simp only [add_dotProduct, smul_dotProduct, dotProduct_smul, dE_dot,
    if_neg (Ne.symm h), if_pos rfl, smul_eq_mul]
  norm_num

omit S in
lemma dot_pp (i j : Fin 24) : (4 • dE i) ⬝ᵥ (4 • dE j) = if i = j then 16 else 0 := by
  simp only [smul_dotProduct, dotProduct_smul, dE_dot, smul_eq_mul]
  split_ifs <;> norm_num

omit S in
lemma pv_rel {i k : Fin 24} (h : i ≠ k) : pv k = 2 • uv i k - pv i := by
  apply z_inj
  rw [mulVec_sub, mulVec_smul, z_uv h, z_pv, z_pv]
  funext a
  simp only [Pi.sub_apply, Pi.smul_apply, Pi.add_apply, smul_eq_mul]
  ring

/-- `S` is invertible over `ℤ`. -/
lemma exists_right_inv (hS : Sᵀ * d24G * S = d24G) : ∃ T, S * T = 1 := by
  have h := congrArg det hS
  rw [det_mul, det_mul, det_transpose, d24G_det] at h
  refine ⟨S.det • S.adjugate, ?_⟩
  rw [Matrix.mul_smul, mul_adjugate, smul_smul]
  have : S.det * S.det = 1 := by linarith
  rw [this, one_smul]

lemma four_Qv_sum (x : Fin 24 → ℤ) :
    (4 : ℤ) • (dBm *ᵥ (S *ᵥ x)) = ∑ k, (dBm *ᵥ x) k • Qv S k := by
  rw [← mulVec_smul, ← mulVec_smul, four_smul_eq x, mulVec_sum, mulVec_sum]
  simp only [mulVec_smul, Qv]

/-- **Key step**: the image of `2 e_i` is `±2 e_a`. -/
lemma Qv_frame (hS : Sᵀ * d24G * S = d24G) (i : Fin 24) :
    ∃ a : Fin 24, ∃ s : ℤ, (s = 1 ∨ s = -1) ∧ Qv S i = (4 * s) • dE a := by
  -- evenness and the half vector
  have hQnorm : Qv S i ⬝ᵥ Qv S i = 16 := by
    unfold Qv; rw [zz_iso hS, z_pv, dot_pp, if_pos rfl]
  have hsplit : ∀ j, i ≠ j → Qv S i =
      dBm *ᵥ (S *ᵥ uv i j) + dBm *ᵥ (S *ᵥ (pv i - uv i j)) := by
    intro j _
    unfold Qv
    rw [← mulVec_add, ← mulVec_add, add_sub_cancel]
  have hReven : ∀ j, i ≠ j → ∀ a, 2 ∣ (dBm *ᵥ (S *ᵥ uv i j)) a := by
    intro j hj
    apply even_of_norm8
    rw [zz_iso hS, z_uv hj, norm_u hj]
  have hR'even : ∀ j, i ≠ j → ∀ a, 2 ∣ (dBm *ᵥ (S *ᵥ (pv i - uv i j))) a := by
    intro j hj
    apply even_of_norm8
    rw [zz_iso hS, mulVec_sub, z_uv hj, z_pv, norm_u' hj]
  set j0 : Fin 24 := if i = 0 then 1 else 0 with hj0
  have hij0 : i ≠ j0 := by
    rw [hj0]; split_ifs with h
    · rw [h]; decide
    · exact h
  have hQeven : ∀ a, 2 ∣ Qv S i a := by
    intro a
    rw [hsplit j0 hij0, Pi.add_apply]
    exact dvd_add (hReven j0 hij0 a) (hR'even j0 hij0 a)
  set n : Fin 24 → ℤ := fun a => Qv S i a / 2 with hn
  have hQn : Qv S i = 2 • n := by
    funext a
    simp only [Pi.smul_apply, smul_eq_mul, hn]
    exact (Int.mul_ediv_cancel' (hQeven a)).symm
  have hnorm : n ⬝ᵥ n = 4 := by
    rw [hQn] at hQnorm
    simp only [smul_dotProduct, dotProduct_smul] at hQnorm
    simp only [smul_eq_mul, nsmul_eq_mul] at hQnorm
    push_cast at hQnorm
    linarith
  rcases norm4_cases n hnorm (by simp) with ⟨a, ha, hb⟩ | ⟨hv, a, ha⟩
  · refine ⟨a, n a / 2, ?_, ?_⟩
    · rcases ha with h | h <;> rw [h] <;> norm_num
    · rw [hQn]
      funext b
      simp only [Pi.smul_apply, smul_eq_mul, dE]
      by_cases hba : b = a
      · subst hba
        rw [if_pos rfl]
        rcases ha with h | h <;> rw [h] <;> norm_num
      · rw [hb b hba, if_neg hba]; ring
  · exfalso
    -- every image vanishes at coordinate `a`
    have hcol : ∀ k, Qv S k a = 0 := by
      intro k
      by_cases hk : k = i
      · subst hk; rw [hQn]; simp [ha]
      · have hik : i ≠ k := Ne.symm hk
        set R := dBm *ᵥ (S *ᵥ uv i k) with hR
        set w : Fin 24 → ℤ := fun b => R b / 2 with hw
        have hRw : R = 2 • w := by
          funext b
          simp only [Pi.smul_apply, smul_eq_mul, hw]
          exact (Int.mul_ediv_cancel' (hReven k hik b)).symm
        have hww : w ⬝ᵥ w = 2 := by
          have h8 : R ⬝ᵥ R = 8 := by rw [hR, zz_iso hS, z_uv hik, norm_u hik]
          rw [hRw] at h8
          simp only [smul_dotProduct, dotProduct_smul] at h8
          simp only [smul_eq_mul, nsmul_eq_mul] at h8
          push_cast at h8
          linarith
        have hwn : w ⬝ᵥ n = 2 := by
          have h8 : R ⬝ᵥ Qv S i = 8 := by
            rw [hR, Qv, zz_iso hS, z_uv hik, z_pv, dot_up hik]
          rw [hRw, hQn] at h8
          simp only [smul_dotProduct, dotProduct_smul] at h8
          simp only [smul_eq_mul, nsmul_eq_mul] at h8
          push_cast at h8
          linarith
        have hwa := support_of_dot n w hv hww hwn a ha
        have hQk : Qv S k = 2 • R - Qv S i := by
          rw [Qv, pv_rel hik, mulVec_sub, mulVec_smul, mulVec_sub, mulVec_smul, hR, Qv]
        rw [hQk, hRw, hQn]
        simp [hwa, ha]
    obtain ⟨T, hT⟩ := exists_right_inv hS
    have h4 := congrFun (four_Qv_sum (S := S) (T *ᵥ pv a)) a
    have hST : S *ᵥ (T *ᵥ pv a) = pv a := by rw [mulVec_mulVec, hT, one_mulVec]
    rw [hST, z_pv] at h4
    simp only [Pi.smul_apply, smul_eq_mul, Finset.sum_apply, hcol, mul_zero,
      Finset.sum_const_zero, dE, if_pos rfl] at h4
    norm_num at h4

/-- **Isometries of `D24⁺` are signed permutations.** For every integral isometry `S` of the
Gram matrix of `D24⁺` there are a permutation `π` of the 24 orthonormal coordinates and signs
`s` with `dBm * S = P * dBm`, `P` the signed permutation matrix `P (π b) b = s b`. -/
theorem d24_isometry_monomial (hS : Sᵀ * d24G * S = d24G) :
    ∃ (π : Equiv.Perm (Fin 24)) (s : Fin 24 → ℤ), (∀ b, s b = 1 ∨ s b = -1) ∧
      dBm * S = (Matrix.of fun x b => if x = π b then s b else 0) * dBm := by
  choose a s hs hQ using Qv_frame hS
  have hinj : Function.Injective a := by
    intro i j hij
    by_contra hne
    have h1 : Qv S i ⬝ᵥ Qv S j = 0 := by
      unfold Qv; rw [zz_iso hS, z_pv, z_pv, dot_pp, if_neg hne]
    rw [hQ i, hQ j, hij, smul_dotProduct, dotProduct_smul, dE_dot, if_pos rfl,
      smul_eq_mul, smul_eq_mul] at h1
    rcases hs i with h | h <;> rcases hs j with h' | h' <;> rw [h, h'] at h1 <;> norm_num at h1
  have hbij : Function.Bijective a := (Finite.injective_iff_bijective).1 hinj
  refine ⟨Equiv.ofBijective a hbij, s, hs, ?_⟩
  rw [ext_iff_mulVec]
  intro x
  have key : (4 : ℤ) • ((dBm * S) *ᵥ x) =
      (4 : ℤ) • ((Matrix.of fun x b => if x = a b then s b else 0) * dBm) *ᵥ x := by
    rw [← mulVec_mulVec, four_Qv_sum, ← mulVec_mulVec]
    funext c
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, hQ, dE, mulVec, dotProduct,
      of_apply, Equiv.ofBijective_apply]
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro k _
    by_cases hck : c = a k <;> simp [hck] <;> ring
  funext c
  have := congrFun key c
  simp only [Pi.smul_apply, smul_eq_mul] at this
  simpa using mul_left_cancel₀ (by norm_num : (4 : ℤ) ≠ 0) this

end Monomial

/-! ### Even signed permutations -/

/-- **Statement L on `D24⁺`**: every type-zero lifted action on `d24G` has `8 r ≤ 120`. -/
def LOnD24 : Prop := ∀ r : ℕ, r ≤ 48 → R13.LHoldsFor d24G r

/-! ### Lifted actions on `D24⁺` are frame-monomial -/

/-- Column sums of `dBm` are divisible by `4`. -/
theorem dBm_colsum : ∀ j : Fin 24, 4 ∣ ∑ i, dBm i j := by decide +kernel

/-- The doubled coordinates of every lattice vector sum to a multiple of `4`. -/
theorem z_sum (x : Fin 24 → ℤ) : 4 ∣ ∑ i, (dBm *ᵥ x) i := by
  simp only [mulVec, dotProduct]
  rw [Finset.sum_comm]
  exact Finset.dvd_sum (fun j _ => by
    rw [← Finset.sum_mul]; exact Dvd.dvd.mul_right (dBm_colsum j) _)

/-- **Every integral isometry of `D24⁺` is an even signed permutation**: a permutation `π` of
the orthonormal frame and signs `s` with `∏ s = 1`, such that `dBm * S = P * dBm`. -/
theorem d24_isometry_even_monomial {S : Matrix (Fin 24) (Fin 24) ℤ}
    (hS : Sᵀ * d24G * S = d24G) :
    ∃ (π : Equiv.Perm (Fin 24)) (s : Fin 24 → ℤ), (∀ b, s b = 1 ∨ s b = -1) ∧
      ∏ b, s b = 1 ∧
      dBm * S = (Matrix.of fun x b => if x = π b then s b else 0) * dBm := by
  obtain ⟨π, s, hs, hP⟩ := d24_isometry_monomial hS
  refine ⟨π, s, hs, ?_, hP⟩
  -- apply both sides to the glue vector `e₂₃` (doubled coordinates `(1,…,1)`)
  have h15 : dBm *ᵥ (S *ᵥ Pi.single 23 1) =
      (Matrix.of fun x b => if x = π b then s b else 0) *ᵥ (dBm *ᵥ Pi.single 23 1) := by
    rw [mulVec_mulVec, hP, ← mulVec_mulVec]
  have hcol : dBm *ᵥ Pi.single (23 : Fin 24) 1 = fun _ => 1 := by decide +kernel
  rw [hcol] at h15
  have hsum := z_sum (S *ᵥ Pi.single 23 1)
  rw [h15] at hsum
  have hval : ∑ i, ((Matrix.of fun x b => if x = π b then s b else 0) *ᵥ
      (fun _ : Fin 24 => (1 : ℤ))) i = ∑ b, s b := by
    simp only [mulVec, dotProduct, of_apply, mul_one]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro b _
    rw [Finset.sum_ite_eq']
    simp
  rw [hval] at hsum
  -- `∑ s ≡ 0 (mod 4)` with `s b = ±1` forces an even number of `-1`s
  set m := (Finset.univ.filter (fun b => s b = -1)).card with hm
  have hsum' : ∑ b, s b = 24 - 2 * (m : ℤ) := by
    have : ∀ b, s b = 1 - 2 * (if s b = -1 then 1 else 0) := by
      intro b; rcases hs b with h | h <;> simp [h]
    rw [Finset.sum_congr rfl (fun b _ => this b), Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_boole]
    simp [hm]
  have hprod : ∏ b, s b = (-1) ^ m := by
    have : ∀ b, s b = if s b = -1 then -1 else 1 := by
      intro b; rcases hs b with h | h <;> simp [h]
    rw [Finset.prod_congr rfl (fun b _ => this b), Finset.prod_ite, Finset.prod_const_one,
      mul_one, Finset.prod_const]
  rw [hprod]
  rw [hsum'] at hsum
  have : Even m := by
    obtain ⟨k, hk⟩ := hsum
    exact ⟨(6 - k).toNat, by omega⟩
  exact this.neg_one_pow

/-- **Every lifted action on `D24⁺` is frame-monomial**: each `S a` is an even signed
permutation of the orthonormal frame. -/
theorem liftedAction_monomial {r : ℕ} (L : LiftedAction d24G r) (a : Fin r → ZMod 2) :
    ∃ (π : Equiv.Perm (Fin 24)) (s : Fin 24 → ℤ), (∀ b, s b = 1 ∨ s b = -1) ∧
      ∏ b, s b = 1 ∧
      dBm * L.S a = (Matrix.of fun x b => if x = π b then s b else 0) * dBm :=
  d24_isometry_even_monomial (L.isometry a)

end R35
end B905.LatticeL
