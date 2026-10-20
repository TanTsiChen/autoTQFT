import B905L_R35_Frame24

/-!
# Round 35 (part 3): type zero on `D24⁺` through the frame

For one element `a` of a lifted action on `D24⁺` we exhibit an explicit shift vector `s = σ/4`
(`σ = sigA L a ∈ ℤ^24` in standard coordinates) and evaluate the type-zero condition with
`R33.shift_typeZero`.

* `Qm24_fixed`: on vectors fixed by the signed permutation, `Ω_a(X) = 2^r ⟨σ, X⟩`.
* `typeZero_chiV`: if `q(a) = Δ(a,a) = 0` and `a` has type zero, then `16 ∣ χ_V(a)`.
* `not_typeZero_pair`: if `z` acts trivially on `D24` and by `-1` on the glue, and `q(a) = 1`,
  then `a` and `a + z` are not both of type zero.
-/

open Matrix

namespace B905.LatticeL
namespace R35

open K11 R13 R16 R20 R21 R24 R25

variable {r : ℕ}

/-! ### Quarter values in `ℤ/2^(r+2)` -/

lemma cast_two_pow_mul_inj {m m' : ℤ} (hm : 0 ≤ m ∧ m < 4) (hm' : 0 ≤ m' ∧ m' < 4)
    (h : ((2 ^ r * m : ℤ) : ZMod (2 ^ (r + 1 + 1))) = ((2 ^ r * m' : ℤ) : ZMod (2 ^ (r + 1 + 1)))) :
    m = m' := by
  rw [← sub_eq_zero, ← Int.cast_sub, ZMod.intCast_zmod_eq_zero_iff_dvd] at h
  have e : ((2 ^ (r + 1 + 1) : ℕ) : ℤ) = 2 ^ r * 4 := by push_cast; ring
  rw [e, ← mul_sub] at h
  have h4 : (4 : ℤ) ∣ m - m' := Int.dvd_of_mul_dvd_mul_left (by positivity) h
  omega

/-- The quarter index of an element of `ℤ/2^(r+2)` (meaningful on `2^r ℤ`). -/
noncomputable def mq (z : ZMod (2 ^ (r + 1 + 1))) : ℤ :=
  open Classical in
  if z = ((2 ^ r * 0 : ℤ) : ZMod (2 ^ (r + 1 + 1))) then 0
  else if z = ((2 ^ r * 1 : ℤ) : ZMod (2 ^ (r + 1 + 1))) then 1
  else if z = ((2 ^ r * 2 : ℤ) : ZMod (2 ^ (r + 1 + 1))) then 2 else 3

lemma mq_spec {z : ZMod (2 ^ (r + 1 + 1))} {m : ℤ} (hm : 0 ≤ m ∧ m < 4)
    (hz : z = ((2 ^ r * m : ℤ) : ZMod (2 ^ (r + 1 + 1)))) : mq z = m := by
  unfold mq
  have hne : ∀ m' : ℤ, 0 ≤ m' ∧ m' < 4 → m' ≠ m →
      z ≠ ((2 ^ r * m' : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
    intro m' hm' hne h
    exact hne (cast_two_pow_mul_inj hm' hm (h.symm.trans hz))
  obtain ⟨h0, h4⟩ := hm
  interval_cases m
  · rw [if_pos hz]
  · rw [if_neg (hne 0 (by norm_num) (by norm_num)), if_pos hz]
  · rw [if_neg (hne 0 (by norm_num) (by norm_num)), if_neg (hne 1 (by norm_num) (by norm_num)),
      if_pos hz]
  · rw [if_neg (hne 0 (by norm_num) (by norm_num)), if_neg (hne 1 (by norm_num) (by norm_num)),
      if_neg (hne 2 (by norm_num) (by norm_num))]

lemma emb_one_cast : emb (r + 1) (1 : ZMod 2) = ((2 ^ r * 2 : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
  unfold emb; rw [show (1 : ZMod 2).val = 1 from rfl]; push_cast; ring

/-- If `2z = 2^(r+1) u` then `z = 2^r m` with `0 ≤ m < 4` and `m ≡ u (mod 2)`. -/
lemma quarter_of_two_mul {z : ZMod (2 ^ (r + 1 + 1))} {u : ZMod 2}
    (h : 2 * z = emb (r + 1) u) :
    z = ((2 ^ r * mq z : ℤ) : ZMod (2 ^ (r + 1 + 1))) ∧ 0 ≤ mq z ∧ mq z < 4 ∧
      mq z % 2 = (u.val : ℤ) := by
  suffices H : ∃ m : ℤ, (0 ≤ m ∧ m < 4) ∧ m % 2 = (u.val : ℤ) ∧
      z = ((2 ^ r * m : ℤ) : ZMod (2 ^ (r + 1 + 1))) by
    obtain ⟨m, hm, hmu, hz⟩ := H
    rw [mq_spec hm hz]
    exact ⟨hz, hm.1, hm.2, hmu⟩
  rcases zmod2_eq_zero_or_one u with hu | hu
  · subst hu
    rw [emb_zero] at h
    rcases two_torsion_cases' z h with h1 | h1
    · exact ⟨0, by norm_num, by decide, by rw [h1]; simp⟩
    · exact ⟨2, by norm_num, by decide, by rw [h1, emb_one_cast]⟩
  · subst hu
    have h2 : 2 * (z - ((2 ^ r * 1 : ℤ) : ZMod (2 ^ (r + 1 + 1)))) = 0 := by
      rw [mul_sub, h, emb_one_cast]; push_cast; ring
    rcases two_torsion_cases' _ h2 with h1 | h1
    · exact ⟨1, by norm_num, by decide, by rw [sub_eq_zero] at h1; exact h1⟩
    · refine ⟨3, by norm_num, by decide, ?_⟩
      rw [sub_eq_iff_eq_add, emb_one_cast] at h1
      rw [h1]; push_cast; ring

/-! ### Lattice helpers -/

lemma dcL24_gram : dcL24ᵀ * d24G = dBm := by decide +kernel

lemma dot_dcL24 (σ x : Fin 24 → ℤ) : (dcL24 *ᵥ σ) ⬝ᵥ (d24G *ᵥ x) = σ ⬝ᵥ (dBm *ᵥ x) := by
  rw [← dcL24_gram, ← mulVec_mulVec, dotProduct_mulVec σ, vecMul_transpose]

lemma dBm_dcL24 (σ : Fin 24 → ℤ) : dBm *ᵥ (dcL24 *ᵥ σ) = (4 : ℤ) • σ := by
  rw [mulVec_mulVec, dBm_mul_dcL24, smul_mulVec, one_mulVec]

lemma dBm_mod2_aux : ∀ k i : Fin 24, 2 ∣ dBm k i - (if i = 23 then 1 else 0) := by
  decide +kernel

/-- All doubled coordinates of a lattice vector have the parity of its glue coordinate. -/
lemma dBm_mod2 (x : Fin 24 → ℤ) (k : Fin 24) : 2 ∣ (dBm *ᵥ x) k - x 23 := by
  have e : (dBm *ᵥ x) k - x 23 = ∑ i, (dBm k i - (if i = 23 then 1 else 0)) * x i := by
    simp only [mulVec, dotProduct, sub_mul, Finset.sum_sub_distrib, ite_mul, one_mul, zero_mul,
      Finset.sum_ite_eq', Finset.mem_univ, if_true]
  rw [e]
  exact Finset.dvd_sum (fun i _ => Dvd.dvd.mul_right (dBm_mod2_aux k i) _)

/-- The action of a signed involution in coordinates. -/
lemma Sbm24_mulVec_apply {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    (v : Fin 24 → ℤ) (j : Fin 24) :
    (Sbm24 S *ᵥ v) j = fsign24 S (fperm24 S j) * v (fperm24 S j) := by
  simp only [mulVec, dotProduct, Sbm24_apply hS]
  rw [Finset.sum_eq_single (fperm24 S j)]
  · rw [if_pos (fperm24_invol hS hSS j).1.symm]
  · intro i _ hi
    rw [if_neg]
    · ring
    · intro h; apply hi; rw [h]; exact (fperm24_invol hS hSS i).1.symm
  · intro h; exact absurd (Finset.mem_univ _) h

lemma Sbm24_invol {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1) :
    Sbm24 S * Sbm24 S = 1 := by
  rw [← Sbm24_mul hS hS (by rw [hSS]; exact isFM24_one), hSS, Sbm24_one]

/-! ### `Ω_a` on fixed vectors -/

section Fixed

variable {L : LiftedAction d24G r}

lemma Qm24_add_fixed (a : Fin r → ZMod 2) {X Y : Fin 24 → ℤ}
    (hX : Sbm24 (L.S a) *ᵥ X = X) (hY : Sbm24 (L.S a) *ᵥ Y = Y) :
    Qm24 L a (X + Y) = Qm24 L a X + Qm24 L a Y := by
  rw [Qm24_add, bil_Bt24, hX, hY, sub_self, Int.cast_zero, emb_zero, add_zero]

lemma Qm24_smul_fixed (a : Fin r → ZMod 2) {X : Fin 24 → ℤ}
    (hX : Sbm24 (L.S a) *ᵥ X = X) (t : ℤ) :
    Qm24 L a (t • X) = (t : ZMod (2 ^ (r + 1 + 1))) * Qm24 L a X := by
  have hfix : ∀ t : ℤ, Sbm24 (L.S a) *ᵥ (t • X) = t • X := by
    intro t; rw [mulVec_smul, hX]
  induction t using Int.induction_on with
  | zero => simp [Qm24_zero_vec]
  | succ n ih =>
    rw [add_smul, one_smul, Qm24_add_fixed a (hfix n) hX, ih]; push_cast; ring
  | pred n ih =>
    have e : (-(n : ℤ) - 1) • X + X = (-(n : ℤ)) • X := by
      rw [sub_smul, one_smul, sub_add_cancel]
    have h := Qm24_add_fixed (L := L) a (hfix (-(n : ℤ) - 1)) hX
    rw [e, ih] at h
    push_cast at h ⊢
    linear_combination -h

lemma Qm24_sum_fixed (a : Fin r → ZMod 2) (s : Finset (Fin 24)) (v : Fin 24 → Fin 24 → ℤ)
    (hv : ∀ k, Sbm24 (L.S a) *ᵥ v k = v k) :
    Qm24 L a (∑ k ∈ s, v k) = ∑ k ∈ s, Qm24 L a (v k) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Qm24_zero_vec]
  | insert k s hk ih =>
    have hs : Sbm24 (L.S a) *ᵥ (∑ k ∈ s, v k) = ∑ k ∈ s, v k := by
      rw [mulVec_sum]; exact Finset.sum_congr rfl (fun k _ => hv k)
    rw [Finset.sum_insert hk, Finset.sum_insert hk, Qm24_add_fixed a (hv k) hs, ih]

end Fixed


/-! ### The shift vector and the decomposition of fixed vectors -/

section Sigma

variable (L : LiftedAction d24G r)

open Classical in
/-- Four times the shift vector, in standard coordinates. -/
noncomputable def sigA (a : Fin r → ZMod 2) (k : Fin 24) : ℤ :=
  if FixPos24 L a k then mq (oo24 L a k)
  else if fperm24 (L.S a) k ≠ k then
    (if Delta24 L a a = 0 then (if k < fperm24 (L.S a) k then 1 else fsign24 (L.S a) k) else 0)
  else 0

end Sigma

open Classical in
/-- The vectors decomposing a fixed vector: `e_k` on fixed coordinates, `e_k + S e_k` on the
first coordinate of each `2`-cycle. -/
noncomputable def bvec (S : Matrix (Fin 24) (Fin 24) ℤ) (k : Fin 24) : Fin 24 → ℤ :=
  (if k ≤ fperm24 S k then 1 else 0 : ℤ) • Pi.single k 1 +
  (if k < fperm24 S k then 1 else 0 : ℤ) • (Sbm24 S *ᵥ Pi.single k 1)

lemma fixed_coord {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    {X : Fin 24 → ℤ} (hX : Sbm24 S *ᵥ X = X) (j : Fin 24) :
    X j = fsign24 S (fperm24 S j) * X (fperm24 S j) := by
  have := congrFun hX j
  rw [Sbm24_mulVec_apply hS hSS] at this
  exact this.symm

lemma decomp24 {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    {X : Fin 24 → ℤ} (hX : Sbm24 S *ᵥ X = X) : ∑ k, X k • bvec S k = X := by
  classical
  funext j
  have hXj := fixed_coord hS hSS hX j
  have hpp := (fperm24_invol hS hSS j).1
  have e : (∑ k, X k • bvec S k) j =
      ∑ k, (if j = k then X k * (if k ≤ fperm24 S k then 1 else 0) else 0) +
      ∑ k, (if k = fperm24 S j then
        X k * ((if k < fperm24 S k then 1 else 0) * fsign24 S k) else 0) := by
    rw [← Finset.sum_add_distrib, Finset.sum_apply]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    simp only [bvec, Sbm24_single hS, Pi.smul_apply, Pi.add_apply, smul_eq_mul, Pi.single_apply]
    have hk : (j = fperm24 S k) ↔ (k = fperm24 S j) := by
      constructor
      · intro h; rw [h, (fperm24_invol hS hSS k).1]
      · intro h; rw [h, hpp]
    by_cases h1 : j = k <;> by_cases h2 : k = fperm24 S j
    · rw [if_pos h1, if_pos h2, if_pos h1, if_pos (hk.2 h2)]; ring
    · rw [if_pos h1, if_neg h2, if_pos h1, if_neg (fun h => h2 (hk.1 h))]; ring
    · rw [if_neg h1, if_pos h2, if_neg h1, if_pos (hk.2 h2)]; ring
    · rw [if_neg h1, if_neg h2, if_neg h1, if_neg (fun h => h2 (hk.1 h))]; ring
  rw [e, Finset.sum_ite_eq, Finset.sum_ite_eq', if_pos (Finset.mem_univ _),
    if_pos (Finset.mem_univ _), hpp]
  by_cases hj : j ≤ fperm24 S j
  · rw [if_pos hj, if_neg (not_lt.2 hj)]; ring
  · rw [if_neg hj, if_pos (not_le.1 hj), hXj]; ring

lemma piece_fixed {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    {X : Fin 24 → ℤ} (hX : Sbm24 S *ᵥ X = X) (k : Fin 24) :
    Sbm24 S *ᵥ (X k • bvec S k) = X k • bvec S k := by
  rw [mulVec_smul]
  by_cases h1 : fperm24 S k = k
  · have hb : bvec S k = Pi.single k 1 := by
      simp [bvec, h1]
    rw [hb, Sbm24_single hS, h1]
    rcases fsign24_cases S k with hf | hf
    · rw [hf, one_smul]
    · have hXk := fixed_coord hS hSS hX k
      rw [h1, hf] at hXk
      have : X k = 0 := by linarith
      rw [this, zero_smul, zero_smul]
  · by_cases h2 : k < fperm24 S k
    · have hb : bvec S k = Pi.single k 1 + Sbm24 S *ᵥ Pi.single k 1 := by
        simp [bvec, h2, le_of_lt h2]
      rw [hb, mulVec_add, mulVec_mulVec, Sbm24_invol hS hSS, one_mulVec, add_comm]
    · have hb : bvec S k = 0 := by
        have h3 : ¬ k ≤ fperm24 S k := fun h => h2 (lt_of_le_of_ne h (Ne.symm h1))
        simp [bvec, h2, h3]
      rw [hb, mulVec_zero]

section Fixed2

variable {L : LiftedAction d24G r}

lemma oo24_quarter (a : Fin r → ZMod 2) {k : Fin 24} (hk : FixPos24 L a k) :
    oo24 L a k = ((2 ^ r * mq (oo24 L a k) : ℤ) : ZMod (2 ^ (r + 1 + 1))) ∧
      0 ≤ mq (oo24 L a k) ∧ mq (oo24 L a k) < 4 ∧
      mq (oo24 L a k) % 2 = ((Delta24 L a a).val : ℤ) :=
  quarter_of_two_mul (oo24_two a hk.1 hk.2)

lemma sigA_pair (a : Fin r → ZMod 2) {k : Fin 24} (h1 : fperm24 (L.S a) k ≠ k)
    (h2 : k < fperm24 (L.S a) k) :
    sigA L a k + fsign24 (L.S a) k * sigA L a (fperm24 (L.S a) k) =
      if Delta24 L a a = 0 then 2 else 0 := by
  have hS := hL24 L a
  have hSS := S_invol L a
  have hpp := (fperm24_invol hS hSS k).1
  have hf := fsign24_pair hS hSS (rfl : fperm24 (L.S a) k = fperm24 (L.S a) k)
  have hnk : ¬ FixPos24 L a k := fun h => h1 h.1
  have hnp : ¬ FixPos24 L a (fperm24 (L.S a) k) := fun h => h1 (h.1.symm.trans hpp)
  have h1' : fperm24 (L.S a) (fperm24 (L.S a) k) ≠ fperm24 (L.S a) k := by rw [hpp]; exact Ne.symm h1
  have h2' : ¬ fperm24 (L.S a) k < fperm24 (L.S a) (fperm24 (L.S a) k) := by
    rw [hpp]; exact not_lt.2 (le_of_lt h2)
  unfold sigA
  rw [if_neg hnk, if_pos h1, if_neg hnp, if_pos h1', if_pos h2]
  split_ifs
  · rw [hf, fsign24_sq]; ring
  · ring

/-- **`Ω_a` on fixed vectors**: `Ω_a(X) = 2^r ⟨σ_a, X⟩` for every `X ∈ ℤ^24` fixed by `S_a`. -/
theorem Qm24_fixed (a : Fin r → ZMod 2) {X : Fin 24 → ℤ} (hX : Sbm24 (L.S a) *ᵥ X = X) :
    Qm24 L a X = ((2 ^ r * (sigA L a ⬝ᵥ X) : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
  have hS := hL24 L a
  have hSS := S_invol L a
  have hpiece : ∀ k, Qm24 L a (X k • bvec (L.S a) k) =
      ((2 ^ r * (X k * (sigA L a ⬝ᵥ bvec (L.S a) k)) : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
    intro k
    by_cases h1 : fperm24 (L.S a) k = k
    · have hb : bvec (L.S a) k = Pi.single k 1 := by simp [bvec, h1]
      rw [hb]
      rcases fsign24_cases (L.S a) k with hf | hf
      · have hk : FixPos24 L a k := ⟨h1, hf⟩
        have hd : sigA L a ⬝ᵥ Pi.single k 1 = mq (oo24 L a k) := by
          rw [dotProduct_single_one]; unfold sigA; rw [if_pos hk]
        rw [Qm24_smul_single, hd]
        conv_lhs => rw [(oo24_quarter a hk).1]
        push_cast; ring
      · have hXk := fixed_coord hS hSS hX k
        rw [h1, hf] at hXk
        have : X k = 0 := by linarith
        rw [this, zero_smul, Qm24_zero_vec]; simp
    · by_cases h2 : k < fperm24 (L.S a) k
      · have hb : bvec (L.S a) k = Pi.single k 1 + fsign24 (L.S a) k • Pi.single (fperm24 (L.S a) k) 1 := by
          simp [bvec, h2, le_of_lt h2, Sbm24_single hS]
        have hb0 : bvec (L.S a) k = Pi.single k 1 + Sbm24 (L.S a) *ᵥ Pi.single k 1 := by
          simp [bvec, h2, le_of_lt h2]
        have hbf : Sbm24 (L.S a) *ᵥ bvec (L.S a) k = bvec (L.S a) k := by
          rw [hb0, mulVec_add, mulVec_mulVec, Sbm24_invol hS hSS, one_mulVec, add_comm]
        rw [Qm24_smul_fixed a hbf, hb, pair_val24 a (Ne.symm h1) rfl]
        have hd : sigA L a ⬝ᵥ (Pi.single k 1 + fsign24 (L.S a) k • Pi.single (fperm24 (L.S a) k) 1) =
            sigA L a k + fsign24 (L.S a) k * sigA L a (fperm24 (L.S a) k) := by
          rw [dotProduct_add, dotProduct_smul, dotProduct_single_one, dotProduct_single_one,
            smul_eq_mul]
        rw [hd, sigA_pair a h1 h2]
        rcases zmod2_eq_zero_or_one (Delta24 L a a) with hq | hq
        · rw [hq, if_pos rfl, zero_add, emb_one_cast]; push_cast; ring
        · rw [hq, if_neg (by decide), show (1 : ZMod 2) + 1 = 0 from by decide, emb_zero]; simp
      · have hb : bvec (L.S a) k = 0 := by
          have h3 : ¬ k ≤ fperm24 (L.S a) k := fun h => h2 (lt_of_le_of_ne h (Ne.symm h1))
          simp [bvec, h2, h3]
        rw [hb, smul_zero, Qm24_zero_vec]; simp
  conv_lhs => rw [← decomp24 hS hSS hX]
  rw [Qm24_sum_fixed a _ _ (piece_fixed hS hSS hX)]
  conv_rhs => rw [← decomp24 hS hSS hX]
  rw [dotProduct_sum]
  simp only [hpiece, dotProduct_smul, smul_eq_mul]
  push_cast
  rw [Finset.mul_sum]

end Fixed2

/-! ### Bits and admissible shifts -/

lemma four_dvd_of_cast_eq {m m' : ℤ}
    (h : ((2 ^ r * m : ℤ) : ZMod (2 ^ (r + 1 + 1))) = ((2 ^ r * m' : ℤ) : ZMod (2 ^ (r + 1 + 1)))) :
    (4 : ℤ) ∣ m - m' := by
  rw [← sub_eq_zero, ← Int.cast_sub, ZMod.intCast_zmod_eq_zero_iff_dvd] at h
  have e : ((2 ^ (r + 1 + 1) : ℕ) : ℤ) = 2 ^ r * 4 := by push_cast; ring
  rw [e, ← mul_sub] at h
  exact Int.dvd_of_mul_dvd_mul_left (by positivity) h

lemma bitOf_emb (β : ZMod 2) : bitOf (emb r β) = (β.val : ℤ) := by
  have h := bitOf_two_pow_mul (r := r) (β.val : ℤ)
  rw [Int.cast_natCast] at h
  unfold emb; rw [h]
  rcases zmod2_eq_zero_or_one β with h' | h' <;> subst h' <;> decide

section Good

variable (L : LiftedAction d24G r)

/-- `σ/4` (standard coordinates) is an admissible shift for `a`: `2⟨s, x⟩ ≡ b_a(x) (mod 2)` on
the whole fixed lattice. -/
def Good (a : Fin r → ZMod 2) (σ : Fin 24 → ℤ) : Prop :=
  ∀ x, L.S a *ᵥ x = x → (16 : ℤ) ∣ 2 * (σ ⬝ᵥ (dBm *ᵥ x)) - 8 * bitOf (phase L a x)

end Good

section GoodLemmas

variable {L : LiftedAction d24G r}

lemma fixed_dBm (a : Fin r → ZMod 2) {x : Fin 24 → ℤ} (hx : L.S a *ᵥ x = x) :
    Sbm24 (L.S a) *ᵥ (dBm *ᵥ x) = dBm *ᵥ x := by
  rw [← dBm_mulVec_S (hL24 L a), hx]

lemma bit_fixed (a : Fin r → ZMod 2) {x : Fin 24 → ℤ} (hx : L.S a *ᵥ x = x) :
    ∃ β : ZMod 2, phase L a x = emb r β ∧ bitOf (phase L a x) = (β.val : ℤ) := by
  obtain ⟨β, hβ⟩ : ∃ β : ZMod 2, phase L a x = emb r β := phase_eq_emb_of_fixed D24plus L a x hx
  exact ⟨β, hβ, by rw [hβ, bitOf_emb]⟩

lemma bit_add (a : Fin r → ZMod 2) {x y : Fin 24 → ℤ} (hx : L.S a *ᵥ x = x)
    (hy : L.S a *ᵥ y = y) :
    (2 : ℤ) ∣ bitOf (phase L a (x + y)) - bitOf (phase L a x) - bitOf (phase L a y) := by
  obtain ⟨β, hβ, hb⟩ := bit_fixed a hx
  obtain ⟨β', hβ', hb'⟩ := bit_fixed a hy
  have h := phase_add_d24 L a x y
  rw [bilin_fixed_zero _ _ _ _ hx hy, Int.cast_zero, mul_zero, add_zero, hβ, hβ', ← emb_add] at h
  rw [h, bitOf_emb, hb, hb']
  rcases zmod2_eq_zero_or_one β with h1 | h1 <;> rcases zmod2_eq_zero_or_one β' with h2 | h2 <;>
    subst h1 <;> subst h2 <;> decide

lemma bit_double (a : Fin r → ZMod 2) {x : Fin 24 → ℤ} (hx : L.S a *ᵥ x = x) :
    bitOf (phase L a (x + x)) = 0 := by
  have h := bit_add a hx hx
  rcases bitOf_cases (phase L a (x + x)) with h1 | h1
  · exact h1
  · exfalso; rw [h1] at h; omega

/-- **The glue alternative**: a shift admissible on the `D24` part of the fixed lattice, or its
correction by a vector `δ` pairing oddly exactly with the glue, is admissible. -/
theorem good_or (a : Fin r → ZMod 2) (σ δ : Fin 24 → ℤ)
    (hσ : ∀ x, L.S a *ᵥ x = x → IsD24 x →
      (16 : ℤ) ∣ 2 * (σ ⬝ᵥ (dBm *ᵥ x)) - 8 * bitOf (phase L a x))
    (hδ : ∀ x, L.S a *ᵥ x = x →
      (16 : ℤ) ∣ 2 * (δ ⬝ᵥ (dBm *ᵥ x)) - 8 * (if IsD24 x then 0 else 1)) :
    Good L a σ ∨ Good L a (σ + δ) := by
  by_cases hex : ∃ x₀, L.S a *ᵥ x₀ = x₀ ∧ ¬ IsD24 x₀ ∧
      ¬ (16 : ℤ) ∣ 2 * (σ ⬝ᵥ (dBm *ᵥ x₀)) - 8 * bitOf (phase L a x₀)
  · right
    obtain ⟨x₀, hx₀, hg₀, hb₀⟩ := hex
    have hxx : L.S a *ᵥ (x₀ + x₀) = x₀ + x₀ := by rw [mulVec_add, hx₀]
    have hdd : IsD24 (x₀ + x₀) := by unfold IsD24; simp only [Pi.add_apply]; exact ⟨x₀ 23, by ring⟩
    have h2 := hσ _ hxx hdd
    rw [bit_double a hx₀, mulVec_add, dotProduct_add] at h2
    intro x hx
    rw [add_dotProduct]
    by_cases hxD : IsD24 x
    · have h1 := hσ x hx hxD
      have h3 := hδ x hx
      rw [if_pos hxD] at h3
      omega
    · have hy : L.S a *ᵥ (x - x₀) = x - x₀ := by rw [mulVec_sub, hx, hx₀]
      have hyD : IsD24 (x - x₀) := by
        unfold IsD24 at hxD hg₀ ⊢; simp only [Pi.sub_apply]; omega
      have h1 := hσ _ hy hyD
      have h3 := hδ x hx
      rw [if_neg hxD] at h3
      have h4 := bit_add a hx₀ hy
      rw [add_sub_cancel] at h4
      rw [mulVec_sub, dotProduct_sub] at h1
      omega
  · left
    push_neg at hex
    intro x hx
    by_cases hxD : IsD24 x
    · exact hσ x hx hxD
    · exact hex x hx hxD

lemma dcL24_fixed (a : Fin r → ZMod 2) {σ : Fin 24 → ℤ} (hσ : Sbm24 (L.S a) *ᵥ σ = σ) :
    L.S a *ᵥ (dcL24 *ᵥ σ) = dcL24 *ᵥ σ := by
  apply dBm_mulVec_inj
  rw [dBm_mulVec_S (hL24 L a), dBm_dcL24, mulVec_smul, hσ]

/-- **Type zero through an admissible shift**: `a` has type zero iff `16 ∣ 24 − tr S_a + σ·σ`. -/
theorem typeZero_iff_good (F : FixedData L) (a : Fin r → ZMod 2) {σ : Fin 24 → ℤ}
    (hσ : Sbm24 (L.S a) *ᵥ σ = σ) (hg : Good L a σ) :
    TypeZero F a ↔ (16 : ℤ) ∣ 24 - (L.S a).trace + σ ⬝ᵥ σ := by
  have hcong : ∀ x, L.S a *ᵥ x = x → (2 * 8 : ℤ) ∣
      2 * ((dcL24 *ᵥ σ) ⬝ᵥ (D24plus.G *ᵥ x)) - 8 * bitOf (phase L a x) := by
    intro x hx
    show (2 * 8 : ℤ) ∣ 2 * ((dcL24 *ᵥ σ) ⬝ᵥ (d24G *ᵥ x)) - 8 * bitOf (phase L a x)
    rw [dot_dcL24]; exact hg x hx
  have h := (R33.shift_typeZero D24plus L F a (dcL24 *ᵥ σ) 8 (by norm_num) (dcL24_fixed a hσ)
    hcong).1
  have hw : (dcL24 *ᵥ σ) ⬝ᵥ (D24plus.G *ᵥ (dcL24 *ᵥ σ)) = 4 * (σ ⬝ᵥ σ) := by
    show (dcL24 *ᵥ σ) ⬝ᵥ (d24G *ᵥ (dcL24 *ᵥ σ)) = _
    rw [dot_dcL24, dBm_dcL24, dotProduct_smul, smul_eq_mul]
  erw [h, hw]
  have hd := R33.two_d_eq L F a
  push_cast at hd ⊢
  constructor
  · rintro ⟨k, hk⟩; exact ⟨k, by linarith⟩
  · rintro ⟨k, hk⟩; exact ⟨k, by linarith⟩

/-- **The characteristic property of an admissible shift.** -/
theorem char_good (F : FixedData L) (a : Fin r → ZMod 2) {σ : Fin 24 → ℤ}
    (hσ : Sbm24 (L.S a) *ᵥ σ = σ) (hg : Good L a σ) {τ : Fin 24 → ℤ}
    (hτ : Sbm24 (L.S a) *ᵥ τ = τ) (hint : ∀ x, L.S a *ᵥ x = x → (8 : ℤ) ∣ τ ⬝ᵥ (dBm *ᵥ x)) :
    (64 : ℤ) ∣ 8 * (σ ⬝ᵥ τ) + 4 * (τ ⬝ᵥ τ) := by
  have hcong : ∀ x, L.S a *ᵥ x = x → (2 * 8 : ℤ) ∣
      2 * ((dcL24 *ᵥ σ) ⬝ᵥ (D24plus.G *ᵥ x)) - 8 * bitOf (phase L a x) := by
    intro x hx
    show (2 * 8 : ℤ) ∣ 2 * ((dcL24 *ᵥ σ) ⬝ᵥ (d24G *ᵥ x)) - 8 * bitOf (phase L a x)
    rw [dot_dcL24]; exact hg x hx
  have h := (R33.shift_typeZero D24plus L F a (dcL24 *ᵥ σ) 8 (by norm_num) (dcL24_fixed a hσ)
    hcong).2 (dcL24 *ᵥ τ) (dcL24_fixed a hτ) (by
      intro x hx
      show (8 : ℤ) ∣ (dcL24 *ᵥ τ) ⬝ᵥ (d24G *ᵥ x)
      rw [dot_dcL24]; exact hint x hx)
  have e1 : (dcL24 *ᵥ σ) ⬝ᵥ (D24plus.G *ᵥ (dcL24 *ᵥ τ)) = 4 * (σ ⬝ᵥ τ) := by
    show (dcL24 *ᵥ σ) ⬝ᵥ (d24G *ᵥ (dcL24 *ᵥ τ)) = _
    rw [dot_dcL24, dBm_dcL24, dotProduct_smul, smul_eq_mul]
  have e2 : (dcL24 *ᵥ τ) ⬝ᵥ (D24plus.G *ᵥ (dcL24 *ᵥ τ)) = 4 * (τ ⬝ᵥ τ) := by
    show (dcL24 *ᵥ τ) ⬝ᵥ (d24G *ᵥ (dcL24 *ᵥ τ)) = _
    rw [dot_dcL24, dBm_dcL24, dotProduct_smul, smul_eq_mul]
  rw [e1, e2] at h
  obtain ⟨k, hk⟩ := h
  exact ⟨k, by linarith⟩

/-- **Admissibility of `σ_a` on the `D24` part of the fixed lattice.** -/
theorem sigA_good_D24 (a : Fin r → ZMod 2) {x : Fin 24 → ℤ} (hx : L.S a *ᵥ x = x)
    (hxD : IsD24 x) :
    (16 : ℤ) ∣ 2 * (sigA L a ⬝ᵥ (dBm *ᵥ x)) - 8 * bitOf (phase L a x) := by
  have hS := hL24 L a
  have hX : Sbm24 (L.S a) *ᵥ std24 x = std24 x := by rw [← std24_S hS hxD, hx]
  have h1 := Qm24_std24 (L := L) a hxD
  have hP : Pm24 L a x = phase L a x := by
    unfold Pm24; rw [hx, CharTwo.add_self_eq_zero, emb_zero, add_zero]
  obtain ⟨β, hβ, hb⟩ := bit_fixed a hx
  rw [hP, hβ, dbl_emb, Qm24_fixed a hX] at h1
  have e : emb (r + 1) β = ((2 ^ r * (2 * (β.val : ℤ)) : ℤ) : ZMod (2 ^ (r + 1 + 1))) := by
    unfold emb; push_cast; ring
  rw [e] at h1
  have h4 := four_dvd_of_cast_eq h1
  rw [← two_std24 hxD, dotProduct_smul, smul_eq_mul, hb]
  obtain ⟨k, hk⟩ := h4
  exact ⟨k, by linarith⟩

end GoodLemmas

/-! ### The correction vector `δ` -/

open Classical in
/-- The glue correction: `4e₀` if `0` is a fixed coordinate, `2(e₀ + S e₀)` otherwise. -/
noncomputable def delA (S : Matrix (Fin 24) (Fin 24) ℤ) : Fin 24 → ℤ :=
  if fperm24 S 0 = 0 then (4 : ℤ) • Pi.single 0 1
  else (2 : ℤ) • (Pi.single 0 1 + Sbm24 S *ᵥ Pi.single 0 1)

section Delta

variable {S : Matrix (Fin 24) (Fin 24) ℤ}

lemma delA_fixed (hS : IsFM24 S) (hSS : S * S = 1) (hP : fperm24 S 0 = 0 → fsign24 S 0 = 1) :
    Sbm24 S *ᵥ delA S = delA S := by
  unfold delA
  split_ifs with h
  · rw [mulVec_smul, Sbm24_single hS, h, hP h, one_smul]
  · rw [mulVec_smul, mulVec_add, mulVec_mulVec, Sbm24_invol hS hSS, one_mulVec, add_comm]

lemma delA_dot (hS : IsFM24 S) (hSS : S * S = 1) {D : Fin 24 → ℤ} (hD : Sbm24 S *ᵥ D = D) :
    delA S ⬝ᵥ D = 4 * D 0 := by
  unfold delA
  split_ifs with h
  · rw [smul_dotProduct, single_one_dotProduct, smul_eq_mul]
  · rw [smul_dotProduct, add_dotProduct, single_one_dotProduct, Sbm24_single hS,
      smul_dotProduct, single_one_dotProduct, smul_eq_mul, smul_eq_mul]
    have h1 := fixed_coord hS hSS hD (fperm24 S 0)
    rw [(fperm24_invol hS hSS 0).1] at h1
    rw [h1, ← mul_assoc, fsign24_sq]; ring

lemma delA_self (hS : IsFM24 S) (hSS : S * S = 1) :
    delA S ⬝ᵥ delA S = if fperm24 S 0 = 0 then 16 else 8 := by
  unfold delA
  split_ifs with h
  · rw [smul_dotProduct, dotProduct_smul, single_one_dotProduct]; simp
  · rw [Sbm24_single hS]
    have hne : (0 : Fin 24) ≠ fperm24 S 0 := Ne.symm h
    simp only [smul_dotProduct, dotProduct_smul, add_dotProduct, dotProduct_add,
      single_one_dotProduct, smul_eq_mul, Pi.single_apply,
      if_neg hne, if_neg (Ne.symm hne), if_pos rfl, if_true]
    have := fsign24_sq S 0
    linear_combination 4 * this

end Delta

/-- `δ` pairs with fixed lattice vectors as `8 ∣ ·` on `D24` and `≡ 8 (mod 16)` on the glue. -/
lemma delA_glue {L : LiftedAction d24G r} (a : Fin r → ZMod 2) {x : Fin 24 → ℤ}
    (hx : L.S a *ᵥ x = x) :
    2 * (delA (L.S a) ⬝ᵥ (dBm *ᵥ x)) = 8 * (dBm *ᵥ x) 0 := by
  rw [delA_dot (hL24 L a) (S_invol L a) (fixed_dBm a hx)]; ring

lemma delA_hδ {L : LiftedAction d24G r} (a : Fin r → ZMod 2) {x : Fin 24 → ℤ}
    (hx : L.S a *ᵥ x = x) :
    (16 : ℤ) ∣ 2 * (delA (L.S a) ⬝ᵥ (dBm *ᵥ x)) - 8 * (if IsD24 x then 0 else 1) := by
  rw [delA_glue a hx]
  have h := dBm_mod2 x 0
  unfold IsD24
  split_ifs with hd <;> omega

/-- A fixed glue vector forces `0` to be a positive fixed coordinate if it is fixed. -/
lemma hP_of_glue {L : LiftedAction d24G r} (a : Fin r → ZMod 2) {x : Fin 24 → ℤ}
    (hx : L.S a *ᵥ x = x) (hg : ¬ IsD24 x) :
    fperm24 (L.S a) 0 = 0 → fsign24 (L.S a) 0 = 1 := by
  intro h0
  have h1 := fixed_coord (hL24 L a) (S_invol L a) (fixed_dBm a hx) 0
  rw [h0] at h1
  have h2 := dBm_mod2 x 0
  unfold IsD24 at hg
  rcases fsign24_cases (L.S a) 0 with hf | hf
  · exact hf
  · exfalso; rw [hf] at h1; omega

section Sigma2

variable {L : LiftedAction d24G r}

lemma sigA_fixed (a : Fin r → ZMod 2) : Sbm24 (L.S a) *ᵥ sigA L a = sigA L a := by
  have hS := hL24 L a
  have hSS := S_invol L a
  funext j
  rw [Sbm24_mulVec_apply hS hSS]
  have hpp := (fperm24_invol hS hSS j).1
  by_cases h1 : fperm24 (L.S a) j = j
  · rw [h1]
    rcases fsign24_cases (L.S a) j with hf | hf
    · rw [hf, one_mul]
    · have hn : ¬ FixPos24 L a j := fun h => by rw [h.2] at hf; norm_num at hf
      unfold sigA; rw [if_neg hn, if_neg (not_not.2 h1), mul_zero]
  · have hf := fsign24_pair hS hSS (rfl : fperm24 (L.S a) j = fperm24 (L.S a) j)
    have hnj : ¬ FixPos24 L a j := fun h => h1 h.1
    have hnp : ¬ FixPos24 L a (fperm24 (L.S a) j) := fun h => h1 (h.1.symm.trans hpp)
    have h1' : fperm24 (L.S a) (fperm24 (L.S a) j) ≠ fperm24 (L.S a) j := by
      rw [hpp]; exact Ne.symm h1
    unfold sigA
    rw [if_neg hnj, if_pos h1, if_neg hnp, if_pos h1', hpp, hf]
    rcases lt_or_gt_of_ne h1 with h4 | h4
    · have h5 : ¬ j < fperm24 (L.S a) j := not_lt.2 (le_of_lt h4)
      simp only [if_pos h4, if_neg h5]
      split_ifs <;> ring
    · have h5 : ¬ fperm24 (L.S a) j < j := not_lt.2 (le_of_lt h4)
      simp only [if_pos h4, if_neg h5]
      split_ifs
      · linear_combination fsign24_sq (L.S a) j
      · ring

lemma sigA_dot_delA (a : Fin r → ZMod 2) :
    2 * (sigA L a ⬝ᵥ delA (L.S a)) =
      if fperm24 (L.S a) 0 = 0 then 8 * sigA L a 0
      else (if Delta24 L a a = 0 then 8 else 0) := by
  have hS := hL24 L a
  unfold delA
  split_ifs with h hq hq
  · rw [dotProduct_smul, dotProduct_single_one, smul_eq_mul]; ring
  · rw [dotProduct_smul, dotProduct_add, dotProduct_single_one, Sbm24_single hS,
      dotProduct_smul, dotProduct_single_one, smul_eq_mul, smul_eq_mul]
    have h0 : (0 : Fin 24) < fperm24 (L.S a) 0 := by
      rcases Fin.pos_iff_ne_zero.2 h with h' ; exact h'
    have := sigA_pair (L := L) a h h0
    rw [if_pos hq] at this
    linear_combination 4 * this
  · rw [dotProduct_smul, dotProduct_add, dotProduct_single_one, Sbm24_single hS,
      dotProduct_smul, dotProduct_single_one, smul_eq_mul, smul_eq_mul]
    have h0 : (0 : Fin 24) < fperm24 (L.S a) 0 := Fin.pos_iff_ne_zero.2 h
    have := sigA_pair (L := L) a h h0
    rw [if_neg hq] at this
    linear_combination 4 * this

/-- `2σ·δ + δ·δ ≡ 8 q(a) (mod 16)`. -/
lemma cross_term (a : Fin r → ZMod 2)
    (hP : fperm24 (L.S a) 0 = 0 → fsign24 (L.S a) 0 = 1) :
    (16 : ℤ) ∣ 2 * (sigA L a ⬝ᵥ delA (L.S a)) + delA (L.S a) ⬝ᵥ delA (L.S a) -
      8 * ((Delta24 L a a).val : ℤ) := by
  rw [sigA_dot_delA, delA_self (hL24 L a) (S_invol L a)]
  by_cases h : fperm24 (L.S a) 0 = 0
  · rw [if_pos h, if_pos h]
    have hk : FixPos24 L a 0 := ⟨h, hP h⟩
    have hq := (oo24_quarter a hk).2.2.2
    have hs : sigA L a 0 = mq (oo24 L a 0) := by unfold sigA; rw [if_pos hk]
    rw [hs]
    omega
  · rw [if_neg h, if_neg h]
    rcases zmod2_eq_zero_or_one (Delta24 L a a) with hq | hq
    · rw [if_pos hq, hq]; decide
    · rw [if_neg (by rw [hq]; decide), hq]; decide

end Sigma2

/-! ### Type zero when `q(a) = 0` -/

section Main

variable {L : LiftedAction d24G r}

lemma dot_add_self (σ δ : Fin 24 → ℤ) :
    (σ + δ) ⬝ᵥ (σ + δ) = σ ⬝ᵥ σ + 2 * (σ ⬝ᵥ δ) + δ ⬝ᵥ δ := by
  rw [add_dotProduct, dotProduct_add, dotProduct_add, dotProduct_comm δ σ]; ring

/-- For `q(a) = 0`, type zero is `16 ∣ 24 − tr S_a + σ_a·σ_a`. -/
theorem typeZero_iff_q0 (F : FixedData L) (a : Fin r → ZMod 2) (hq : Delta24 L a a = 0) :
    TypeZero F a ↔ (16 : ℤ) ∣ 24 - (L.S a).trace + sigA L a ⬝ᵥ sigA L a := by
  by_cases hglue : ∃ x, L.S a *ᵥ x = x ∧ ¬ IsD24 x
  · obtain ⟨x₀, hx₀, hg₀⟩ := hglue
    have hP := hP_of_glue a hx₀ hg₀
    have hct := cross_term (L := L) a hP
    rw [hq, ZMod.val_zero, Nat.cast_zero, mul_zero, sub_zero] at hct
    rcases good_or a (sigA L a) (delA (L.S a)) (fun x hx hxD => sigA_good_D24 a hx hxD)
      (fun x hx => delA_hδ a hx) with hg | hg
    · exact typeZero_iff_good F a (sigA_fixed a) hg
    · rw [typeZero_iff_good F a (by rw [mulVec_add, sigA_fixed,
        delA_fixed (hL24 L a) (S_invol L a) hP]) hg, dot_add_self]
      constructor <;> intro h <;> omega
  · push_neg at hglue
    exact typeZero_iff_good F a (sigA_fixed a)
      (fun x hx => sigA_good_D24 a hx (hglue x hx))

/-- The per-coordinate count behind `24 − tr S_a + σ·σ = 48 − χ_V(a)`. -/
theorem sum_identity (a : Fin r → ZMod 2) (hq : Delta24 L a a = 0) :
    24 - (L.S a).trace + sigA L a ⬝ᵥ sigA L a = 48 - chiV24 L a := by
  have hS := hL24 L a
  rw [trace_Sbm24 hS, trace_Sbm24_eq hS]
  unfold chiV24 dotProduct
  rw [show (24 : ℤ) = ∑ _k : Fin 24, (1 : ℤ) by simp,
    show (48 : ℤ) = ∑ _k : Fin 24, (2 : ℤ) by simp,
    ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  by_cases h1 : fperm24 (L.S a) k = k
  · rcases fsign24_cases (L.S a) k with hf | hf
    · have hk : FixPos24 L a k := ⟨h1, hf⟩
      have hs : sigA L a k = mq (oo24 L a k) := by unfold sigA; rw [if_pos hk]
      obtain ⟨ho, h0, h4, hm⟩ := oo24_quarter a hk
      rw [hq, ZMod.val_zero, Nat.cast_zero] at hm
      rw [if_pos h1, if_pos hk, hf, hs]
      have hc : mq (oo24 L a k) = 0 ∨ mq (oo24 L a k) = 2 := by omega
      rcases hc with hc | hc
      · rw [hc] at ho ⊢
        have : oo24 L a k = 0 := by rw [ho]; simp
        unfold sgnZ; rw [if_pos this]; ring
      · rw [hc] at ho ⊢
        have : oo24 L a k ≠ 0 := by
          intro h
          have := cast_two_pow_mul_inj (r := r) (m := 2) (m' := 0) (by norm_num) (by norm_num)
            (by rw [← ho, h]; simp)
          norm_num at this
        unfold sgnZ; rw [if_neg this]; ring
    · have hn : ¬ FixPos24 L a k := fun h => by rw [h.2] at hf; norm_num at hf
      have hs : sigA L a k = 0 := by unfold sigA; rw [if_neg hn, if_neg (not_not.2 h1)]
      rw [if_pos h1, if_neg hn, hf, hs]; ring
  · have hn : ¬ FixPos24 L a k := fun h => h1 h.1
    have hs : sigA L a k * sigA L a k = 1 := by
      unfold sigA; rw [if_neg hn, if_pos h1, if_pos hq]
      split_ifs
      · ring
      · exact fsign24_sq _ _
    rw [if_neg h1, if_neg hn, hs]; ring

/-- **(F2)** If `q(a) = 0` and `a` has type zero, then `16 ∣ χ_V(a)`. -/
theorem typeZero_chiV (F : FixedData L) (a : Fin r → ZMod 2) (hq : Delta24 L a a = 0)
    (hT : TypeZero F a) : (16 : ℤ) ∣ chiV24 L a := by
  have h := (typeZero_iff_q0 F a hq).1 hT
  rw [sum_identity a hq] at h
  omega

/-! ### The glue-sign element `z` -/

lemma Fbit_one' {c : ℕ} (G : Matrix (Fin c) (Fin c) ℤ) (x : Fin c → ℤ) : Fbit G 1 x = 0 := by
  unfold Fbit; simp

lemma phase_add_z {z : Fin r → ZMod 2} (hz : L.S z = 1)
    (htz : L.t z = fun i => if i = 23 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0)
    (a : Fin r → ZMod 2) (x : Fin 24 → ℤ) :
    phase L (a + z) x = phase L a x +
      2 ^ r * (((L.S a *ᵥ x) 23 : ℤ) : ZMod (2 ^ (r + 1))) := by
  have hS : L.S (a + z) = L.S a := by rw [L.S_add, hz, mul_one]
  have ht : ∀ i, L.t (a + z) i = L.t a i + 2 ^ r * ((L.S a 23 i : ℤ) : ZMod (2 ^ (r + 1))) := by
    intro i
    rw [add_comm a z, L.cocycle z a i, hz, Fbit_one', htz]
    simp only [ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, if_true]
    simp
  unfold phase
  rw [hS]
  simp only [ht, add_mul, Finset.sum_add_distrib]
  simp only [mulVec, dotProduct]
  push_cast
  rw [Finset.mul_sum]
  ring_nf

lemma bit_z {z : Fin r → ZMod 2} (hz : L.S z = 1)
    (htz : L.t z = fun i => if i = 23 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0)
    (a : Fin r → ZMod 2) {x : Fin 24 → ℤ} (hx : L.S a *ᵥ x = x) :
    (2 : ℤ) ∣ bitOf (phase L (a + z) x) - bitOf (phase L a x) - x 23 := by
  obtain ⟨β, hβ, hb⟩ := bit_fixed a hx
  rw [phase_add_z hz htz a x, hx, hβ, ← emb_intCast, ← emb_add]
  simp only [bitOf_emb]
  rw [ZMod.val_add]
  have h1 := ZMod.val_intCast (n := 2) (x 23)
  have h2 : β.val < 2 := ZMod.val_lt β
  push_cast
  omega

lemma good_transfer {z : Fin r → ZMod 2} (hz : L.S z = 1)
    (htz : L.t z = fun i => if i = 23 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0)
    (a : Fin r → ZMod 2) {τ : Fin 24 → ℤ} (hg : Good L a τ) :
    Good L (a + z) (τ + delA (L.S a)) := by
  have hS : L.S (a + z) = L.S a := by rw [L.S_add, hz, mul_one]
  intro x hx
  rw [hS] at hx
  have h1 := hg x hx
  have h2 := delA_glue a hx
  have h3 := dBm_mod2 x 0
  have h4 := bit_z hz htz a hx
  rw [add_dotProduct]
  omega

lemma good_sub_two {a b : Fin r → ZMod 2} (hSb : L.S b = L.S a) {τ : Fin 24 → ℤ}
    (hg : Good L b (τ + delA (L.S a) + delA (L.S a))) : Good L b τ := by
  intro x hx
  have h1 := hg x hx
  rw [hSb] at hx
  have h2 := delA_glue a hx
  rw [add_dotProduct, add_dotProduct] at h1
  omega

/-- **(F3)** If `z` acts trivially on the lattice with phase `2^r` on the glue coordinate, and
`q(a) = 1`, then `a` and `a + z` are not both of type zero. -/
theorem not_typeZero_pair (F : FixedData L) (a : Fin r → ZMod 2) {z : Fin r → ZMod 2}
    (hz : L.S z = 1)
    (htz : L.t z = fun i => if i = 23 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0)
    (hq : Delta24 L a a = 1) : ¬ (TypeZero F a ∧ TypeZero F (a + z)) := by
  rintro ⟨hTa, hTz⟩
  have hS := hL24 L a
  have hSS := S_invol L a
  have hSz : L.S (a + z) = L.S a := by rw [L.S_add, hz, mul_one]
  have hP : fperm24 (L.S a) 0 = 0 → fsign24 (L.S a) 0 = 1 := fun h => no_neg_fixed24 a hq h
  have hct := cross_term (L := L) a hP
  rw [hq, show (1 : ZMod 2).val = 1 from rfl, Nat.cast_one] at hct
  have hσf := sigA_fixed (L := L) a
  have hδf := delA_fixed hS hSS hP
  by_cases hglue : ∃ x, L.S a *ᵥ x = x ∧ ¬ IsD24 x
  · rcases good_or a (sigA L a) (delA (L.S a)) (fun x hx hxD => sigA_good_D24 a hx hxD)
      (fun x hx => delA_hδ a hx) with hg | hg
    · have hg' := good_transfer hz htz a hg
      have h1 := (typeZero_iff_good F a hσf hg).1 hTa
      have h2 := (typeZero_iff_good F (a + z) (by rw [hSz, mulVec_add, hσf, hδf]) hg').1 hTz
      rw [hSz, dot_add_self] at h2
      omega
    · have hg' := good_transfer hz htz a hg
      have hg'' := good_sub_two hSz hg'
      have h1 := (typeZero_iff_good F a (by rw [mulVec_add, hσf, hδf]) hg).1 hTa
      have h2 := (typeZero_iff_good F (a + z) (by rw [hSz, hσf]) hg'').1 hTz
      rw [hSz] at h2
      rw [dot_add_self] at h1
      omega
  · push_neg at hglue
    have hg : Good L a (sigA L a) := fun x hx => sigA_good_D24 a hx (hglue x hx)
    have hc := char_good F a hσf hg hδf (by
      intro x hx
      rw [delA_dot hS hSS (fixed_dBm a hx)]
      have h3 := dBm_mod2 x 0
      have h4 := hglue x hx
      unfold IsD24 at h4
      omega)
    omega

end Main

end R35
end B905.LatticeL
