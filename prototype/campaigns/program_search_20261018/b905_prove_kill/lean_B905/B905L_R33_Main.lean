import B905L_R33_TypeZero
import B905L_R33_Code


/-!
# Round 33 (part 5): Statement L on `D16⁺`

For a type-zero lifted action `L` on `D16⁺` we apply the abstract code bound `code_bound` to the
32-dimensional projective vector representation `rhoV16 L`:

* traces: `trace_rhoV16` and `typeZero_chiV` give `16 ∣ tr ρ(a)` for `a ≠ 0` with `q(a) = 0`;
* scalars: `scalar_struct` shows that a nonzero element acting by a scalar is the glue-sign
  element (`S = 1`, `t = 2^r e₁₅`), hence unique, and `not_typeZero_pair` then forces `q ≡ 0`.

Main results: `LOnD16_holds : R32.LOnD16` and `LHoldsAt_sixteen_of_rootSublattice`.
-/

open Matrix

namespace B905.LatticeL
namespace R33

open K11 R13 R16 R20 R21 R24 R25 R32

variable {r : ℕ} {L : LiftedAction d16G r}

/-! ### Scalar elements of the vector representation -/

lemma psi_ne_zero' (x : ZMod (2 ^ (r + 1 + 1))) : psi r x ≠ 0 := by
  intro h
  have := AddChar.map_add_eq_mul (psi r) x (-x)
  rw [add_neg_cancel, AddChar.map_zero_eq_one, h, zero_mul] at this
  exact one_ne_zero this

lemma psi_inj' {x y : ZMod (2 ^ (r + 1 + 1))} (h : psi r x = psi r y) : x = y :=
  ZMod.injective_stdAddChar h

lemma scalar_sig (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) (p : Fin 16 × Bool) :
    sig16 (L.S a) p = p := by
  by_contra hne
  have := congrFun (congrFun h (sig16 (L.S a) p)) p
  unfold rhoV16 at this
  rw [if_pos rfl, Matrix.smul_apply, Matrix.one_apply, if_neg hne, smul_zero] at this
  exact psi_ne_zero' _ this

lemma scalar_S (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) : L.S a = 1 := by
  have hS := hL16 L a
  have hSb : Sbm16 (L.S a) = 1 := by
    ext i j
    rw [Sbm16_apply hS, Matrix.one_apply]
    obtain ⟨h1, h2⟩ := (sig16_fixed_iff _ j false).1 (scalar_sig a c h (j, false))
    rw [h1, h2]
  have hx : ∀ x, L.S a *ᵥ x = x := fun x =>
    dBm_mulVec_inj (by rw [dBm_mulVec_S hS, hSb, one_mulVec])
  ext i j
  have := congrFun (hx (Pi.single j 1)) i
  simpa [Matrix.one_apply, Pi.single_apply] using this

lemma scalar_diag (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) (p : Fin 16 × Bool) :
    psi r (Qm16 L a (fvec16 p)) = c := by
  have := congrFun (congrFun h p) p
  unfold rhoV16 at this
  rw [if_pos (scalar_sig a c h p).symm, Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul,
    mul_one] at this
  exact this

lemma scalar_oo (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) :
    (∀ k, oo16 L a k = oo16 L a 0) ∧ 2 * oo16 L a 0 = 0 ∧ psi r (oo16 L a 0) = c := by
  have hf : ∀ k, fvec16 (k, false) = Pi.single k 1 := fun k => by simp [fvec16, bsgn]
  have ht : ∀ k, fvec16 (k, true) = -Pi.single k 1 := fun k => by simp [fvec16, bsgn]
  have hpos : ∀ k, psi r (oo16 L a k) = c := fun k => by
    rw [← Qm16_single, ← hf]; exact scalar_diag a c h _
  have hneg : ∀ k, psi r (-oo16 L a k) = c := fun k => by
    rw [← Qm16_single, ← Qm16_neg, ← ht]; exact scalar_diag a c h _
  refine ⟨fun k => psi_inj' ((hpos k).trans (hpos 0).symm), ?_, hpos 0⟩
  have e : psi r (2 * oo16 L a 0) = psi r 0 := by
    rw [two_mul, AddChar.map_add_eq_mul, AddChar.map_zero_eq_one]
    calc psi r (oo16 L a 0) * psi r (oo16 L a 0) = psi r (oo16 L a 0) * psi r (-oo16 L a 0) := by
          rw [hpos 0, hneg 0]
      _ = 1 := by rw [← AddChar.map_add_eq_mul, add_neg_cancel, AddChar.map_zero_eq_one]
  exact psi_inj' e

lemma scalar_Qm (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) (X : Fin 16 → ℤ) :
    Qm16 L a X = ((∑ i, X i : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo16 L a 0 := by
  have hq : quadUp (0 : Matrix (Fin 16) (Fin 16) ℤ) X = 0 := by simp [quadUp]
  unfold Qm16
  rw [scalar_S a c h, Bt16_one, hq, emb_zero, add_zero]
  simp_rw [(scalar_oo a c h).1]
  push_cast
  rw [Finset.sum_mul]

lemma dbl_zero' : K11.dbl r 0 = 0 := by
  have := K11.dbl_intCast (r := r) 0
  simpa using this

lemma scalar_Pm (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) {x : Fin 16 → ℤ}
    (hx : IsD16 x) : Pm16 L a x = 0 := by
  apply K11.dbl_injective
  rw [← Qm16_std16 a hx, dbl_zero', scalar_Qm a c h]
  have h4 := z_sum x
  have h2 := two_std16 hx
  have hs : ∑ i, (dBm *ᵥ x) i = 2 * ∑ i, std16 x i := by
    rw [← h2, Finset.mul_sum]; rfl
  rw [hs] at h4
  obtain ⟨m, hm⟩ : (2 : ℤ) ∣ ∑ i, std16 x i := by omega
  rw [hm]
  push_cast
  rw [mul_comm (2 : ZMod (2 ^ (r + 1 + 1))) _, mul_assoc, (scalar_oo a c h).2.1, mul_zero]

lemma scalar_phase (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) {x : Fin 16 → ℤ}
    (hx : IsD16 x) : ∑ i, L.t a i * ((x i : ℤ) : ZMod (2 ^ (r + 1))) = 0 := by
  have := scalar_Pm a c h hx
  unfold Pm16 phase at this
  rw [scalar_S a c h, one_mulVec, CharTwo.add_self_eq_zero, emb_zero, add_zero, Fbit_one',
    emb_zero, add_zero] at this
  exact this

lemma two_pow_of_two_mul {y : ZMod (2 ^ (r + 1))} (h : 2 * y = 0) (hy : y ≠ 0) :
    y = 2 ^ r := by
  have hv := ZMod.val_lt y
  have h1 : ((2 * y.val : ℕ) : ZMod (2 ^ (r + 1))) = 0 := by
    push_cast; rw [ZMod.natCast_zmod_val]; exact h
  rw [ZMod.natCast_eq_zero_iff] at h1
  have e : 2 ^ (r + 1) = 2 * 2 ^ r := pow_succ' 2 r
  have h1' : 2 * 2 ^ r ∣ 2 * y.val := e ▸ h1
  have h2 : 2 ^ r ∣ y.val := Nat.dvd_of_mul_dvd_mul_left (by norm_num) h1'
  obtain ⟨k, hk⟩ := h2
  have hp : 0 < 2 ^ r := by positivity
  have hk2 : k < 2 := by
    by_contra hc
    push_neg at hc
    have : 2 ^ r * 2 ≤ 2 ^ r * k := Nat.mul_le_mul_left _ hc
    omega
  interval_cases k
  · exact absurd (ZMod.val_eq_zero y |>.1 (by rw [hk, mul_zero])) hy
  · rw [← ZMod.natCast_zmod_val y, hk, mul_one]; push_cast; rfl

/-- **Scalar elements.** A nonzero element acting on `ℂ^32` by a scalar is the glue-sign element:
it fixes `D16⁺` pointwise and its translation part is `2^r e₁₅`. -/
theorem scalar_struct (a : Fin r → ZMod 2) (ha : a ≠ 0) (c : ℂ) (h : rhoV16 L a = c • 1) :
    L.S a = 1 ∧ L.t a = fun i => if i = 15 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0 := by
  have hS := scalar_S a c h
  have hoff : ∀ i, i ≠ 15 → L.t a i = 0 := by
    intro i hi
    have := scalar_phase a c h (x := Pi.single i 1) (by simp [IsD16, hi.symm])
    simpa [Pi.single_apply] using this
  have h15 : 2 * L.t a 15 = 0 := by
    have := scalar_phase a c h (x := Pi.single 15 2) (by simp [IsD16])
    simp only [Pi.single_apply] at this
    simpa [mul_comm] using this
  refine ⟨hS, ?_⟩
  have hne : L.t a 15 ≠ 0 := by
    intro h0
    apply ha
    apply L.faithful a hS
    funext i
    by_cases hi : i = 15
    · rw [hi, h0]; rfl
    · exact hoff i hi
  funext i
  by_cases hi : i = 15
  · rw [if_pos hi, hi]; exact two_pow_of_two_mul h15 hne
  · rw [if_neg hi]; exact hoff i hi

lemma scalar_q (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV16 L a = c • 1) : Delta16 L a a = 0 := by
  obtain ⟨-, h2, hc⟩ := scalar_oo a c h
  have hcc : c * c = 1 := by
    rw [← hc, ← AddChar.map_add_eq_mul, ← two_mul, h2, AddChar.map_zero_eq_one]
  have hsq := (rhoV16_projRep (L := L)).sq a
  rw [h, smul_mul_smul_comm, Matrix.one_mul, hcc, one_smul] at hsq
  apply smul_one_inj (n := Fin 16 × Bool)
  rw [← hsq, sgnC_zero, one_smul]

/-! ### Statement L on `D16⁺` -/

/-- **Statement L on `D16⁺`**: every type-zero lifted action on `D16⁺` has `r ≤ 10`. -/
theorem rank_le_ten_D16 (L : LiftedAction d16G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : r ≤ 10 := by
  have hρ := rhoV16_projRep (L := L)
  refine code_bound hρ card_idx32 G32 G32_sq (rhoV16_iso (L := L)) ?_ ?_ ?_
  · intro a ha hq
    refine ⟨chiV16 L a, trace_rhoV16 a hq, typeZero_chiV F a hq (hT a ha)⟩
  · intro a b c c' ha hb hac hbc
    obtain ⟨hSa, hta⟩ := scalar_struct a ha c hac
    obtain ⟨hSb, htb⟩ := scalar_struct b hb c' hbc
    have hab : a + b = 0 := by
      apply L.faithful
      · rw [L.S_add, hSa, hSb, Matrix.one_mul]
      · funext i
        rw [L.cocycle a b i, hSb, hSa, Fbit_one', hta, htb]
        simp only [Matrix.one_apply, Int.cast_ite, Int.cast_one, Int.cast_zero, mul_ite,
          mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
        simp only [ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero, Pi.zero_apply]
        split_ifs
        · rw [← two_mul, ← pow_succ']; exact_mod_cast ZMod.natCast_self (2 ^ (r + 1))
        · simp
    calc a = a + (b + b) := by rw [vadd_self_zero, add_zero]
      _ = (a + b) + b := by rw [add_assoc]
      _ = b := by rw [hab, zero_add]
  · intro z c hz0 hzc a
    obtain ⟨hSz, htz⟩ := scalar_struct z hz0 c hzc
    have hqz := scalar_q z c hzc
    by_contra hq
    have hq1 : Delta16 L a a = 1 := by
      rcases zmod2_eq_zero_or_one (Delta16 L a a) with h | h
      · exact absurd h hq
      · exact h
    have ha : a ≠ 0 := by
      intro h0; rw [h0, q_zero hρ] at hq1; exact zero_ne_one hq1
    have haz : a + z ≠ 0 := by
      intro h0
      have : a = z := by
        calc a = a + (z + z) := by rw [vadd_self_zero, add_zero]
          _ = (a + z) + z := by rw [add_assoc]
          _ = z := by rw [h0, zero_add]
      rw [this, hqz] at hq1; exact zero_ne_one hq1
    exact not_typeZero_pair F a hSz htz hq1 ⟨hT a ha, hT (a + z) haz⟩

/-- **`LOnD16` holds**: Statement L on `D16⁺` (`8 r ≤ 80` for every type-zero lifted action). -/
theorem LOnD16_holds : R32.LOnD16 := by
  intro r _ L F hT
  have := rank_le_ten_D16 L F hT
  omega

/-- `LHoldsAt 16` now follows from `E8RankBound` and the root sublattice statement alone. -/
theorem LHoldsAt_sixteen_of_rootSublattice (hE8 : R14.E8RankBound)
    (hR : R32.RootSublattice16) : LHoldsAt 16 :=
  R32.LHoldsAt_sixteen_of_root hE8 hR LOnD16_holds

end R33
end B905.LatticeL
