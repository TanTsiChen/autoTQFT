import B905L_R38_Orbit

/-!
# Round 39 (part 1): the toral part of a lifted action, exactly

For a lifted action `L` on a unimodular Gram matrix `G`, the **toral elements** are the
`a` with `S a = 1`.  Their phases are `t a = 2^r τ_a` with `τ_a = toralVec L a ∈ F₂^c`
(the character `x ↦ (-1)^{τ_a · x}` of the lattice, i.e. the toral element `e^{2πi v/2}` with
`v = G⁻¹ τ_a ∈ Λ* = Λ`).

* `typeZero_toral_iff`: **exact parity condition.**  For a toral element,
  `TypeZero F a ↔ QLift (adj G) τ_a`, i.e. `vᵀ G v ≡ 0 (mod 4)` for (any) integral lift
  `v` of `G⁻¹ τ_a` — the norm of the toral vector `v ∈ Λ/2Λ` is divisible by 4.
  (One direction was the core of `toral_kernel_card_sq_le`; the converse is new.)
* `toralSub L`: the subspace `{τ_a | S a = 1}` of `F₂^c`; `card_toralSub`: it has the same size as
  the toral kernel.
* `toralSub_le_rowFix`, `toralSub_singular`: it consists of characters fixed by every `S g`, and
  (under type zero) is totally singular for `q(τ) = τᵀ G⁻¹ τ / 2 (mod 2)`.
* `two_pow_eq_toral_mul_image`: **the joint decomposition** `2^r = 2^{dim T} · |S(A)|`.
* `rank_le_singular_add_image`: hence `2^r ≤ 2^m · |S(A)|` for any `m` bounding the dimension of
  totally singular subspaces of the fixed characters `rowFix L`.
-/

open Matrix

namespace B905.LatticeL
namespace R39

open R15 R20

variable {c r : ℕ}

section Toral

variable {G : Matrix (Fin c) (Fin c) ℤ}

lemma toralVec_add (L : LiftedAction G r) (a b : Fin r → ZMod 2) (ha : L.S a = 1)
    (hb : L.S b = 1) : toralVec L (a + b) = toralVec L a + toralVec L b := by
  funext i
  have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.one_mul]
  have e2 := congrFun (L.t_add_of_toral a b hb) i
  rw [Pi.add_apply] at e2
  rw [t_eq_toral L (a + b) hab i, t_eq_toral L a ha i, t_eq_toral L b hb i, ← mul_add,
    ← Int.cast_add] at e2
  have h3 := (half_mul_intCast_eq_iff _ _).1 e2
  simp only [toralVec, Pi.add_apply]
  rw [h3, Int.cast_add]

lemma toralVec_zero (L : LiftedAction G r) : toralVec L 0 = 0 := by
  funext i
  simp [toralVec, L.t_zero]

/-- **The toral subspace** `T = {τ_a | S a = 1} ⊆ F₂^c`. -/
def toralSub (L : LiftedAction G r) : Submodule (ZMod 2) (Fin c → ZMod 2) where
  carrier := {v | ∃ a, L.S a = 1 ∧ toralVec L a = v}
  add_mem' := by
    rintro _ _ ⟨a, ha, rfl⟩ ⟨b, hb, rfl⟩
    exact ⟨a + b, by rw [L.S_add, ha, hb, Matrix.one_mul], toralVec_add L a b ha hb⟩
  zero_mem' := ⟨0, L.S_zero, toralVec_zero L⟩
  smul_mem' := by
    rintro k _ ⟨a, ha, rfl⟩
    rcases zmod2_eq_zero_or_one k with h | h
    · subst h; exact ⟨0, L.S_zero, by rw [toralVec_zero, zero_smul]⟩
    · subst h; exact ⟨a, ha, by rw [one_smul]⟩

lemma mem_toralSub (L : LiftedAction G r) (v : Fin c → ZMod 2) :
    v ∈ toralSub L ↔ ∃ a, L.S a = 1 ∧ toralVec L a = v := Iff.rfl

/-- The toral subspace has exactly as many elements as the toral kernel. -/
theorem card_toralSub (L : LiftedAction G r) :
    Nat.card (toralSub L) = Nat.card {a // L.S a = 1} := by
  symm
  refine Nat.card_congr (Equiv.ofBijective
    (fun a => (⟨toralVec L a.1, a.1, a.2, rfl⟩ : toralSub L)) ⟨?_, ?_⟩)
  · intro a b h
    exact Subtype.ext (toralVec_injective L a.1 b.1 a.2 b.2 (congrArg Subtype.val h))
  · rintro ⟨v, a, ha, rfl⟩
    exact ⟨⟨a, ha⟩, rfl⟩

/-- Toral vectors are fixed characters. -/
theorem toralSub_le_rowFix (L : LiftedAction G r) : toralSub L ≤ rowFix L := by
  rintro _ ⟨a, ha, rfl⟩
  exact (mem_rowFix L _).2 (fun g => toralVec_fixed L a g ha)

lemma card_submodule_zmod2 (W : Submodule (ZMod 2) (Fin c → ZMod 2)) :
    Nat.card W = 2 ^ Module.finrank (ZMod 2) W := by
  classical
  rw [Nat.card_eq_fintype_card, Module.card_eq_pow_finrank (K := ZMod 2) (V := W), ZMod.card]

/-- **The joint decomposition** `2^r = 2^{dim T} · |image of S|`. -/
theorem two_pow_eq_toral_mul_image (L : LiftedAction G r) :
    2 ^ r = 2 ^ Module.finrank (ZMod 2) (toralSub L) * Nat.card (Set.range L.S) := by
  rw [card_eq_kernel_mul_image L, ← card_toralSub, card_submodule_zmod2]

end Toral

section Exact

/-- The shift norm of a square unimodular basis is the `adj G`-norm of `U⁻ᵀ b`. -/
lemma shiftNorm_square {c : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (hdet : G.det = 1)
    (U V : Matrix (Fin c) (Fin c) ℤ) (hUV : U * V = 1) (b : Fin c → ZMod 2) :
    shiftNorm G U b = ((((Vᵀ *ᵥ fun j => ((b j).val : ℤ)) ⬝ᵥ
      (G.adjugate *ᵥ (Vᵀ *ᵥ fun j => ((b j).val : ℤ))) : ℤ)) : ℚ) := by
  have hVU : V * U = 1 := mul_eq_one_comm.1 hUV
  set N := G.adjugate with hNdef
  have hGN : G * N = 1 := by rw [hNdef, Matrix.mul_adjugate, hdet, one_smul]
  have hH : (Uᵀ * G * U) * (V * N * Vᵀ) = 1 := by
    calc (Uᵀ * G * U) * (V * N * Vᵀ) = Uᵀ * G * (U * V) * N * Vᵀ := by
          simp only [Matrix.mul_assoc]
      _ = Uᵀ * (G * N) * Vᵀ := by rw [hUV, Matrix.mul_one]; simp only [Matrix.mul_assoc]
      _ = (V * U)ᵀ := by rw [hGN, Matrix.mul_one, Matrix.transpose_mul]
      _ = 1 := by rw [hVU, Matrix.transpose_one]
  have hH' : ((Uᵀ * G * U).map (Int.cast : ℤ → ℚ)) * ((V * N * Vᵀ).map (Int.cast : ℤ → ℚ))
      = 1 := by
    have := congrArg (Int.castRingHom ℚ).mapMatrix hH
    rw [map_mul, map_one] at this
    exact this
  have hbq : (fun j => ((b j).val : ℚ)) = fun j => ((((b j).val : ℤ) : ℤ) : ℚ) := by
    funext j; simp only [Int.cast_natCast]
  rw [shiftNorm, Matrix.inv_eq_right_inv hH', hbq, ← intCast_bilin, dotProduct_conj]

/-- Rectangular-to-square bookkeeping for the toral case: if `U` is a `ℤ`-basis of `ℤ^c`,
then type zero for the bit vector `b` (with `b ≡ eᵀU`) is equivalent to `QLift (adj G) e`. -/
lemma typeZero_square_iff {c d : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (hG : Gᵀ = G)
    (hdet : G.det = 1) (U : Matrix (Fin c) (Fin d) ℤ) (hsurj : ∀ x, ∃ y, U *ᵥ y = x)
    (hinj : Function.Injective U.mulVec) (e : Fin c → ℤ) (b : Fin d → ZMod 2)
    (hb : ∀ j, ((∑ i, e i * U i j : ℤ) : ZMod 2) = b j) :
    (∃ k : ℤ, ((c : ℚ) - (d : ℚ)) + 2 * shiftNorm G U b = 8 * k) ↔
      QLift G.adjugate (fun i => (e i : ZMod 2)) := by
  have hdc : d = c := by
    have h := (LinearEquiv.ofBijective (Matrix.mulVecLin U) ⟨hinj, fun x => hsurj x⟩).finrank_eq
    rwa [Module.finrank_fin_fun, Module.finrank_fin_fun] at h
  subst hdc
  refine ⟨fun h => quad_lift_sq G hdet U hsurj e b hb h, fun h => ?_⟩
  choose y hy using fun k : Fin d => hsurj (Pi.single k 1)
  let V : Matrix (Fin d) (Fin d) ℤ := Matrix.of fun i k => y k i
  have hUV : U * V = 1 := by
    ext i k
    have h1 := congrFun (hy k) i
    simp only [Matrix.mulVec, dotProduct] at h1
    rw [Matrix.mul_apply]
    simp only [V, Matrix.of_apply]
    rw [h1, Matrix.one_apply, Pi.single_apply]
  set N := G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose G
    rw [hG] at h
    rw [hNdef]
    exact h
  set bZ : Fin d → ℤ := fun j => ((b j).val : ℤ) with hbZ
  -- `Vᵀ bZ ≡ e (mod 2)`
  have hz : ∀ j, ∃ z : ℤ, bZ j = (Uᵀ *ᵥ e) j + 2 * z := by
    intro j
    have e1 : (Uᵀ *ᵥ e) j = ∑ i, e i * U i j := by
      simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply]
      exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)
    have e2 : (((Uᵀ *ᵥ e) j : ℤ) : ZMod 2) = ((bZ j : ℤ) : ZMod 2) := by
      rw [e1, hb j]; simp only [bZ, Int.cast_natCast, ZMod.natCast_zmod_val]
    obtain ⟨z, hz⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ 2).1 e2
    exact ⟨z, by push_cast at hz; linarith⟩
  choose z hz using hz
  have hbZ' : bZ = Uᵀ *ᵥ e + (2 : ℤ) • z := by
    funext j; rw [Pi.add_apply, Pi.smul_apply, smul_eq_mul, hz j]
  have hw : Vᵀ *ᵥ bZ = e + (2 : ℤ) • (Vᵀ *ᵥ z) := by
    rw [hbZ', Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_mulVec, ← Matrix.transpose_mul,
      hUV, Matrix.transpose_one, Matrix.one_mulVec]
  obtain ⟨w, hwe, ⟨k, hk⟩⟩ := h
  have hmod := quad_mod_four N hNsymm (Vᵀ *ᵥ bZ) w (fun i => by
    rw [hw, Pi.add_apply, Pi.smul_apply, smul_eq_mul, Int.cast_add, Int.cast_mul, hwe i]
    have : ((2 : ℤ) : ZMod 2) = 0 := by decide
    rw [this, zero_mul, add_zero])
  obtain ⟨m, hm⟩ := hmod
  refine ⟨k + m, ?_⟩
  rw [shiftNorm_square G hdet U V hUV b]
  have : (Vᵀ *ᵥ bZ) ⬝ᵥ (N *ᵥ (Vᵀ *ᵥ bZ)) = 4 * (k + m) := by linarith
  rw [this]
  push_cast
  ring

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **Exact type-zero condition for toral elements.**  If `S a = 1`, then `a` is of type zero iff
its toral vector `τ_a` is singular: `vᵀ (adj G) v ≡ 0 (mod 4)` for an integral lift `v` of `τ_a`.
Equivalently, the lattice vector `G⁻¹ τ_a ∈ Λ` representing the toral element `e^{2πi G⁻¹τ_a / 2}`
has norm divisible by 4. -/
theorem typeZero_toral_iff (a : Fin r → ZMod 2) (ha : L.S a = 1) :
    TypeZero F a ↔ QLift Γ.G.adjugate (toralVec L a) := by
  have key := typeZero_square_iff Γ.G Γ.symm Γ.det_one (F.U a)
    (fun x => F.U_spans a x (by rw [ha, sub_self, Matrix.zero_mulVec])) (F.U_indep a)
    (fun i => topBit (L.t a i)) (F.b a) (fun j => ?_)
  · have e : (fun i => ((topBit (L.t a i) : ℤ) : ZMod 2)) = toralVec L a := rfl
    rw [e] at key
    exact key
  · have hs := F.b_spec a j
    rw [ha, Fbit_one, ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero] at hs
    have hsum : ∑ i, L.t a i * ((F.U a i j : ℤ) : ZMod (2 ^ (r + 1))) =
        2 ^ r * (((∑ i, topBit (L.t a i) * F.U a i j : ℤ)) : ZMod (2 ^ (r + 1))) := by
      rw [Int.cast_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      have h := t_eq_toral L a ha i
      simp only [topBit]
      generalize (((L.t a i).val / 2 ^ r : ℕ) : ℤ) = k at h ⊢
      rw [h, Int.cast_mul]
      ring
    rw [hsum] at hs
    have h3 : (2 ^ r : ZMod (2 ^ (r + 1))) * (((F.b a j).val : ℤ) : ZMod (2 ^ (r + 1))) =
        2 ^ r * ((((F.b a j).val : ℕ) : ZMod (2 ^ (r + 1)))) := by
      rw [Int.cast_natCast]
    rw [← h3] at hs
    have h4 := (half_mul_intCast_eq_iff _ _).1 hs
    rw [h4]
    simp only [Int.cast_natCast, ZMod.natCast_zmod_val]

/-- Under type zero, the toral subspace is **totally singular** for `q(τ) = τᵀ G⁻¹ τ / 2`. -/
theorem toralSub_singular (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    ∀ v ∈ toralSub L, QLift Γ.G.adjugate v := by
  rintro _ ⟨a, ha, rfl⟩
  by_cases ha0 : a = 0
  · subst ha0
    rw [toralVec_zero]
    exact ⟨0, fun i => by simp, ⟨0, by simp⟩⟩
  · exact (typeZero_toral_iff Γ L F a ha).1 (hT a ha0)

/-- **Joint bound.**  If every totally singular subspace (for `q(τ) = τᵀ G⁻¹ τ / 2`) of the fixed
characters `rowFix L` has dimension at most `m`, then `2^r ≤ 2^m · |S(A)|`, i.e.
`r ≤ m + dim(image)`. -/
theorem rank_le_singular_add_image (hT : ∀ a, a ≠ 0 → TypeZero F a) (m : ℕ)
    (hm : ∀ W : Submodule (ZMod 2) (Fin c → ZMod 2), W ≤ rowFix L →
      (∀ v ∈ W, QLift Γ.G.adjugate v) → Module.finrank (ZMod 2) W ≤ m) :
    2 ^ r ≤ 2 ^ m * Nat.card (Set.range L.S) := by
  rw [two_pow_eq_toral_mul_image L]
  refine Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by norm_num) ?_)
  exact hm _ (toralSub_le_rowFix L) (toralSub_singular Γ L F hT)

end Exact

end R39
end B905.LatticeL
