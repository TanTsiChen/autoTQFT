import B905L_R33_Main

/-!
# Round 36 (part 2): the type-zero quantity modulo 4 on `D16⁺`

`R11.typeZero_quantity_mod_four` says the type-zero quantity always lies in `4ℤ`.  Here this is
transported through the shift-vector description of Round 33:

* `shift_mod4`: with an admissible shift `w / N`, `4 N² ∣ N² (c − d_a) + 8 ⟨w, w⟩`.
* `eight_dvd_good`: on `D16⁺`, `8 ∣ 16 − tr S_a + σ·σ` for every admissible `σ`.
* `eight_dvd_chiV`: if `q(a) = 0` then `8 ∣ χ_V(a)` (the type-zero condition is `16 ∣ χ_V(a)`).
* `typeZero_iff_not_z`: if `z` is the glue-sign element and `q(a) = 1`, exactly one of `a`,
  `a + z` has type zero.
-/

open Matrix

namespace B905.LatticeL
namespace R36

open K11 R13 R16 R20 R21 R32 R33

variable {c r : ℕ}

/-- **The type-zero quantity mod 4, through a shift vector.** -/
theorem shift_mod4 (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L) (h4 : 4 ∣ c)
    (a : Fin r → ZMod 2) (w : Fin c → ℤ) (N : ℤ)
    (hfix : L.S a *ᵥ w = w)
    (hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x)) :
    (4 * N ^ 2) ∣ N ^ 2 * ((c : ℤ) - F.d a) + 8 * (w ⬝ᵥ (Γ.G *ᵥ w)) := by
  obtain ⟨A, hHA, hAH, hAt, hpos, hch⟩ := R11.exists_twoInv Γ L F a
  have hHA0 := hHA
  replace hHA : (F.U a)ᵀ * Γ.G * F.U a * A = (2 : ℤ) • 1 := hHA
  replace hAH : A * ((F.U a)ᵀ * Γ.G * F.U a) = (2 : ℤ) • 1 := hAH
  set U := F.U a with hU
  set H : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ := Uᵀ * Γ.G * U with hH
  set β := R11.bZ F a with hβ
  have hfixx : ∀ x, L.S a *ᵥ x = x → (L.S a - 1) *ᵥ x = 0 := by
    intro x hx; rw [sub_mulVec, one_mulVec, hx, sub_self]
  have hUfix : ∀ y, L.S a *ᵥ (U *ᵥ y) = U *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [mulVec_mulVec]
    exact sub_eq_zero.1 h
  have hHAv : ∀ z, H *ᵥ (A *ᵥ z) = (2 : ℤ) • z := by
    intro z; rw [mulVec_mulVec, hHA, smul_mulVec, one_mulVec]
  have hAHv : ∀ z, A *ᵥ (H *ᵥ z) = (2 : ℤ) • z := by
    intro z; rw [mulVec_mulVec, hAH, smul_mulVec, one_mulVec]
  have hAsym : ∀ u v, u ⬝ᵥ (A *ᵥ v) = v ⬝ᵥ (A *ᵥ u) := by
    intro u v; rw [dotProduct_mulVec, ← mulVec_transpose, hAt, dotProduct_comm]
  have hHt : Hᵀ = H := R11.Hfix_symm Γ F a
  have hHsym : ∀ u v, u ⬝ᵥ (H *ᵥ v) = v ⬝ᵥ (H *ᵥ u) := by
    intro u v; rw [dotProduct_mulVec, ← mulVec_transpose, hHt, dotProduct_comm]
  -- pairing of `U y` with a vector `w'`
  have hpairU : ∀ (w' : Fin c → ℤ) (j : Fin (F.d a)),
      (Uᵀ *ᵥ (Γ.G *ᵥ w')) j = w' ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1)) := by
    intro w' j
    rw [mulVec_single_one_eq, R33.dot_G_comm]
    simp [mulVec, dotProduct, transpose_apply]
  -- Step 1: `y = 4w − N U A β` is fixed, hence `= U t`
  set y : Fin c → ℤ := (4 : ℤ) • w - N • (U *ᵥ (A *ᵥ β)) with hy
  have hyfix : L.S a *ᵥ y = y := by
    rw [hy, mulVec_sub, mulVec_smul, mulVec_smul, hfix, hUfix]
  obtain ⟨t, ht⟩ := F.U_spans a y (hfixx y hyfix)
  try rw [← hU] at ht
  -- Step 2: `H t = 4N z'`
  have hHt : ∀ j, (4 * N) ∣ (H *ᵥ t) j := by
    intro j
    have e1 : (H *ᵥ t) j = (Uᵀ *ᵥ (Γ.G *ᵥ y)) j := by
      rw [← ht, hH, ← mulVec_mulVec, ← mulVec_mulVec]
    rw [e1, hpairU]
    have hc := hcong _ (hUfix (Pi.single j 1))
    rw [R33.bitOf_phase_U Γ L F a j] at hc
    have e2 : y ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1)) =
        4 * (w ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1))) - 2 * N * β j := by
      have e3 : (U *ᵥ (A *ᵥ β)) ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1)) = 2 * β j := by
        rw [R33.U_dot Γ U, ← hH, hHsym, hHAv]; simp [dotProduct, Pi.single_apply]
      rw [hy, sub_dotProduct, smul_dotProduct, smul_dotProduct, smul_eq_mul, smul_eq_mul, e3]
      ring
    rw [e2]
    obtain ⟨k, hk⟩ := hc
    exact ⟨k, by rw [← hβ] at hk; linear_combination 2 * hk⟩
  choose z' hz' using hHt
  -- Step 3: `t = 2N A z'`
  have htz : t = (2 * N) • (A *ᵥ z') := by
    have h1 : A *ᵥ (H *ᵥ t) = (2 : ℤ) • t := hAHv t
    have h2 : H *ᵥ t = (4 * N) • z' := by
      funext j; rw [hz' j]; simp
    rw [h2, mulVec_smul] at h1
    funext j
    have := congrFun h1 j
    simp only [Pi.smul_apply, smul_eq_mul] at this ⊢
    linarith
  -- Step 4: `4 w = N U A (β + 2z')`
  have h4w : (4 : ℤ) • w = N • (U *ᵥ (A *ᵥ (β + (2 : ℤ) • z'))) := by
    have e : (4 : ℤ) • w = y + N • (U *ᵥ (A *ᵥ β)) := by rw [hy]; abel
    rw [e, ← ht, htz]
    simp only [mulVec_add, mulVec_smul]
    funext i
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    ring
  -- pairing of two vectors of the form `U A u`
  have hUA : ∀ u u' : Fin (F.d a) → ℤ,
      (U *ᵥ (A *ᵥ u)) ⬝ᵥ (Γ.G *ᵥ (U *ᵥ (A *ᵥ u'))) = 2 * (u ⬝ᵥ (A *ᵥ u')) := by
    intro u u'
    rw [R33.U_dot Γ U, ← hH, hHAv, dotProduct_smul, smul_eq_mul, dotProduct_comm (A *ᵥ u) u',
      hAsym u' u]
  have hww : 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) =
      2 * N ^ 2 * ((β + (2 : ℤ) • z') ⬝ᵥ (A *ᵥ (β + (2 : ℤ) • z'))) := by
    have : ((4 : ℤ) • w) ⬝ᵥ (Γ.G *ᵥ ((4 : ℤ) • w)) = 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) := by
      rw [mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]; ring
    rw [← this, h4w, mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul,
      hUA]
    ring
  have hexp : (β + (2 : ℤ) • z') ⬝ᵥ (A *ᵥ (β + (2 : ℤ) • z')) =
      β ⬝ᵥ (A *ᵥ β) + 4 * (z' ⬝ᵥ (A *ᵥ z') + β ⬝ᵥ (A *ᵥ z')) := by
    simp only [mulVec_add, mulVec_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
      dotProduct_smul, smul_eq_mul]
    rw [hAsym z' β]
    ring
  obtain ⟨m, hm⟩ := hch z'
  have hkey : 8 * (w ⬝ᵥ (Γ.G *ᵥ w)) = N ^ 2 * (β ⬝ᵥ (A *ᵥ β)) + 8 * N ^ 2 * m := by
    have h := hww
    rw [hexp, hm] at h
    linarith
  have hvdb := R11.charNorm_mod_four A (R11.Hfix F a) hAt hpos (R11.Hfix_symm Γ F a)
    (R11.Hfix_even Γ F a) hAH (R11.bZ F a) hch
  obtain ⟨k, hk⟩ := hvdb
  obtain ⟨c', hc'⟩ := h4
  refine ⟨c' + k + 2 * m, ?_⟩
  rw [hkey]
  have hc'' : (c : ℤ) = 4 * c' := by exact_mod_cast hc'
  rw [hc'']
  rw [← hβ] at hk
  linear_combination N ^ 2 * hk

/-! ### Consequences on `D16⁺` -/

section D16

variable {L : LiftedAction d16G r}

/-- **`8 ∣ 16 − tr S_a + σ·σ`** for every admissible shift `σ` (any `a`). -/
theorem eight_dvd_good (F : FixedData L) (a : Fin r → ZMod 2) {σ : Fin 16 → ℤ}
    (hσ : Sbm16 (L.S a) *ᵥ σ = σ) (hg : Good L a σ) :
    (8 : ℤ) ∣ 16 - (L.S a).trace + σ ⬝ᵥ σ := by
  have hcong : ∀ x, L.S a *ᵥ x = x → (2 * 8 : ℤ) ∣
      2 * ((dcL16 *ᵥ σ) ⬝ᵥ (D16plus.G *ᵥ x)) - 8 * bitOf (phase L a x) := by
    intro x hx
    show (2 * 8 : ℤ) ∣ 2 * ((dcL16 *ᵥ σ) ⬝ᵥ (d16G *ᵥ x)) - 8 * bitOf (phase L a x)
    rw [dot_dcL16]; exact hg x hx
  have h := shift_mod4 D16plus L F (by norm_num) a (dcL16 *ᵥ σ) 8 (dcL16_fixed a hσ) hcong
  have hw : (dcL16 *ᵥ σ) ⬝ᵥ (D16plus.G *ᵥ (dcL16 *ᵥ σ)) = 4 * (σ ⬝ᵥ σ) := by
    show (dcL16 *ᵥ σ) ⬝ᵥ (d16G *ᵥ (dcL16 *ᵥ σ)) = _
    rw [dot_dcL16, dBm_dcL16, dotProduct_smul, smul_eq_mul]
  rw [hw] at h
  have hd := two_d_eq L F a
  push_cast at hd h
  omega

/-- **`8 ∣ χ_V(a)` whenever `q(a) = 0`.** -/
theorem eight_dvd_chiV (F : FixedData L) (a : Fin r → ZMod 2) (hq : Delta16 L a a = 0) :
    (8 : ℤ) ∣ chiV16 L a := by
  have hsum := sum_identity a hq
  by_cases hglue : ∃ x, L.S a *ᵥ x = x ∧ ¬ IsD16 x
  · obtain ⟨x₀, hx₀, hg₀⟩ := hglue
    have hP := hP_of_glue a hx₀ hg₀
    have hct := cross_term (L := L) a hP
    rw [hq, ZMod.val_zero, Nat.cast_zero, mul_zero, sub_zero] at hct
    rcases good_or a (sigA L a) (delA (L.S a)) (fun x hx hxD => sigA_good_D16 a hx hxD)
      (fun x hx => delA_hδ a hx) with hg | hg
    · have h := eight_dvd_good F a (sigA_fixed a) hg
      omega
    · have h := eight_dvd_good F a (by rw [mulVec_add, sigA_fixed,
        delA_fixed (hL16 L a) (S_invol L a) hP]) hg
      rw [dot_add_self] at h
      omega
  · push_neg at hglue
    have h := eight_dvd_good F a (sigA_fixed a) (fun x hx => sigA_good_D16 a hx (hglue x hx))
    omega

/-- For `q(a) = 0`: `a` has type zero iff `16 ∣ χ_V(a)`. -/
theorem typeZero_iff_chiV (F : FixedData L) (a : Fin r → ZMod 2) (hq : Delta16 L a a = 0) :
    TypeZero F a ↔ (16 : ℤ) ∣ chiV16 L a := by
  rw [typeZero_iff_q0 F a hq, sum_identity a hq]
  constructor <;> intro h <;> omega

/-- **The glue-sign element flips the anomaly bit exactly when `q(a) = 1`.** -/
theorem typeZero_iff_not_z (F : FixedData L) (a : Fin r → ZMod 2) {z : Fin r → ZMod 2}
    (hz : L.S z = 1)
    (htz : L.t z = fun i => if i = 15 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0)
    (hq : Delta16 L a a = 1) : TypeZero F a ↔ ¬ TypeZero F (a + z) := by
  have hS := hL16 L a
  have hSS := S_invol L a
  have hSz : L.S (a + z) = L.S a := by rw [L.S_add, hz, mul_one]
  have hP : fperm16 (L.S a) 0 = 0 → fsign16 (L.S a) 0 = 1 := fun h => no_neg_fixed16 a hq h
  have hct := cross_term (L := L) a hP
  rw [hq, show (1 : ZMod 2).val = 1 from rfl, Nat.cast_one] at hct
  have hσf := sigA_fixed (L := L) a
  have hδf := delA_fixed hS hSS hP
  by_cases hglue : ∃ x, L.S a *ᵥ x = x ∧ ¬ IsD16 x
  · rcases good_or a (sigA L a) (delA (L.S a)) (fun x hx hxD => sigA_good_D16 a hx hxD)
      (fun x hx => delA_hδ a hx) with hg | hg
    · have hg' := good_transfer hz htz a hg
      have e8 := eight_dvd_good F a hσf hg
      rw [typeZero_iff_good F a hσf hg,
        typeZero_iff_good F (a + z) (by rw [hSz, mulVec_add, hσf, hδf]) hg', hSz, dot_add_self]
      constructor <;> intro h <;> omega
    · have hg' := good_transfer hz htz a hg
      have hg'' := good_sub_two hSz hg'
      have hσδ : Sbm16 (L.S a) *ᵥ (sigA L a + delA (L.S a)) = sigA L a + delA (L.S a) := by
        rw [mulVec_add, hσf, hδf]
      have e8 := eight_dvd_good F a hσδ hg
      rw [typeZero_iff_good F a hσδ hg, typeZero_iff_good F (a + z) (by rw [hSz, hσf]) hg'',
        hSz]
      rw [dot_add_self] at e8 ⊢
      constructor <;> intro h <;> omega
  · push_neg at hglue
    have hg : Good L a (sigA L a) := fun x hx => sigA_good_D16 a hx (hglue x hx)
    have hc := char_good F a hσf hg hδf (by
      intro x hx
      rw [delA_dot hS hSS (fixed_dBm a hx)]
      have h3 := dBm_mod2 x 0
      have h4 := hglue x hx
      unfold IsD16 at h4
      omega)
    exfalso
    omega

end D16

end R36
end B905.LatticeL
