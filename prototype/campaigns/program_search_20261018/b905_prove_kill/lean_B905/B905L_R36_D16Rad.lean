import B905L_R36_Mod4
import B905L_R36_RadCode
import B905L_R36_Split

/-!
# Round 36 (part 4): the radical bound on `D16⁺`, and Statement L on `E8 ⊕ D16⁺`

* `radBoundD16_holds : RadBoundD16`: for every lifted action on `D16⁺` (no type-zero hypothesis)
  and every anomaly radical `P` of the anomaly bit, `r + dim P ≤ 21`.  This applies
  `rad_code_bound` to the vector representation `rhoV16 L`:
  - traces: for `q(a) = 0`, `tr ρ(a) = χ_V(a)`, `8 ∣ χ_V(a)` (`eight_dvd_chiV`), and `a` has type
    zero iff `16 ∣ χ_V(a)` (`typeZero_iff_chiV`);
  - scalars: a nonzero scalar element is the glue-sign element `z`; it flips the anomaly bit
    exactly when `q(a) = 1` (`typeZero_iff_not_z`), and preserves it when `q(a) = 0` (traces);
  - `dim P ≤ 10`: `P` consists of type-zero elements, so `R33.rank_le_ten_D16` applies to the
    restricted action.
* `LOnE8D16_holds`: **Statement L on `E8 ⊕ D16⁺`** (every type-zero lifted action has `r ≤ 15`),
  from `E8RankBound` only.
-/

open Matrix

namespace B905.LatticeL
namespace R36

open K11 R13 R16 R20 R21 R24 R25 R29 R32 R33 Module E8D16Split

variable {r : ℕ} {L : LiftedAction d16G r}

lemma abit_eq_zero_iff' (F : FixedData L) (a : Fin r → ZMod 2) : abit F a = 0 ↔ TypeZero F a := by
  unfold abit
  by_cases h : TypeZero F a
  · simp [h]
  · simp only [h, if_false, iff_false]; decide

/-- The glue-sign element preserves type zero when `q(a) = 0`. -/
lemma typeZero_iff_z_of_q0 (F : FixedData L) (a : Fin r → ZMod 2) {z : Fin r → ZMod 2} {c : ℂ}
    (hzc : rhoV16 L z = c • 1) (hq : Delta16 L a a = 0) :
    TypeZero F (a + z) ↔ TypeZero F a := by
  have hρ := rhoV16_projRep (L := L)
  have hqz := scalar_q z c hzc
  -- `c = ± 1`
  have hcc : c * c = 1 := by
    have h := hρ.sq z
    rw [hzc, hqz, sgnC_zero, one_smul, smul_mul_smul_comm, Matrix.one_mul] at h
    have := congrFun (congrFun h (0, false)) (0, false)
    simpa using this
  -- `z` is central
  have heps : epsD (Delta16 L) a z = 0 := by
    have h := hρ.mul_comm' a z
    rw [hzc, Matrix.mul_smul, Matrix.mul_one, Matrix.smul_mul, Matrix.one_mul] at h
    have hM : c • rhoV16 L a ≠ 0 := by
      intro h0
      have := congrArg (fun M => c • M) h0
      simp only [smul_smul, hcc, one_smul, smul_zero] at this
      exact hρ.ne_zero a this
    apply hρ.smul_cancel hM
    rw [sgnC_zero, one_smul]; exact h.symm
  have hqaz : Delta16 L (a + z) (a + z) = 0 := by
    rw [hρ.q_add, hq, hqz, heps]; rfl
  rw [typeZero_iff_chiV F _ hqaz, typeZero_iff_chiV F a hq]
  have htr : (chiV16 L (a + z) : ℂ) = sgnC (Delta16 L a z) * c * (chiV16 L a : ℂ) := by
    rw [← trace_rhoV16 _ hqaz, ← trace_rhoV16 _ hq]
    have h := hρ.mul a z
    rw [hzc, Matrix.mul_smul, Matrix.mul_one] at h
    have h' : rhoV16 L (a + z) = (sgnC (Delta16 L a z) * c) • rhoV16 L a := by
      have := congrArg (fun M => sgnC (Delta16 L a z) • M) h
      simp only [smul_smul, sgnC_mul_self, one_smul] at this
      rw [← this]
    rw [h', Matrix.trace_smul, smul_eq_mul]
  have hs : sgnC (Delta16 L a z) * c = 1 ∨ sgnC (Delta16 L a z) * c = -1 := by
    apply mul_self_eq_one_iff.1
    have := sgnC_mul_self (Delta16 L a z)
    calc sgnC (Delta16 L a z) * c * (sgnC (Delta16 L a z) * c) =
        (sgnC (Delta16 L a z) * sgnC (Delta16 L a z)) * (c * c) := by ring
      _ = 1 := by rw [this, hcc, one_mul]
  rcases hs with hs | hs
  · rw [hs, one_mul] at htr
    have : chiV16 L (a + z) = chiV16 L a := by exact_mod_cast htr
    rw [this]
  · rw [hs, neg_one_mul] at htr
    have : chiV16 L (a + z) = - chiV16 L a := by exact_mod_cast htr
    rw [this, Int.dvd_neg]

/-- **The radical bound on `D16⁺`**: `r + dim P ≤ 21` for every lifted action and every anomaly
radical `P` of its anomaly bit. -/
theorem radBoundD16_holds : RadBoundD16 := by
  intro r L F P hP
  have hτ0 : abit F 0 = 0 := abit_zero D16plus L F
  have hτP : ∀ p ∈ P, abit F p = 0 := fun p hp => by
    have := hP 0 p hp; rwa [zero_add, hτ0] at this
  -- `dim P ≤ 10`
  have hP10 : finrank (ZMod 2) P ≤ 10 := by
    obtain ⟨ι, hι, hrange⟩ := R20.exists_basis_map P
    have hιP : ∀ y, ι y ∈ P := fun y => by
      have := LinearMap.mem_range_self ι y
      rwa [hrange] at this
    have hT : ∀ a, a ≠ 0 → TypeZero (R8.restrictSubFixed ι F hι) a := fun a _ =>
      (abit_eq_zero_iff' F (ι a)).1 (hτP _ (hιP a))
    exact rank_le_ten_D16 (R8.restrictSub ι L hι) (R8.restrictSubFixed ι F hι) hT
  have hρ := rhoV16_projRep (L := L)
  refine rad_code_bound hρ card_idx32 G32 G32_sq (rhoV16_iso (L := L)) (abit F) ?_ ?_ ?_ P hP hP10
  · intro a hq
    refine ⟨chiV16 L a, trace_rhoV16 a hq, eight_dvd_chiV F a hq, ?_⟩
    rw [abit_eq_zero_iff', typeZero_iff_chiV F a hq]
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
    rcases zmod2_eq_zero_or_one (Delta16 L a a) with hq | hq
    · rw [hq, add_zero]
      have h := typeZero_iff_z_of_q0 F a hzc hq
      unfold abit
      by_cases h1 : TypeZero F a
      · rw [if_pos h1, if_pos (h.2 h1)]
      · rw [if_neg h1, if_neg (fun h2 => h1 (h.1 h2))]
    · rw [hq]
      have h := typeZero_iff_not_z F a hSz htz hq
      unfold abit
      by_cases h1 : TypeZero F a
      · rw [if_pos h1, if_neg (h.1 h1)]; rfl
      · rw [if_neg h1, if_pos (not_not.1 (fun h2 => h1 (h.2 h2)))]; rfl

/-- **Statement L on `E8 ⊕ D16⁺`**: every type-zero lifted action on `e8d16G` has `r ≤ 15`
(given `E8RankBound`, which is proved in the full project). -/
theorem rank_le_fifteen_E8D16' (hE8 : R14.E8RankBound) {r : ℕ}
    (L : LiftedAction e8d16G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) : r ≤ 15 :=
  rank_le_fifteen_E8D16 hE8 radBoundD16_holds L F hT

/-- **Statement L on `E8 ⊕ D16⁺`** (`LHoldsFor` form). -/
theorem LOnE8D16_holds (hE8 : R14.E8RankBound) (r : ℕ) : R13.LHoldsFor e8d16G r :=
  LOnE8D16 hE8 radBoundD16_holds r

end R36
end B905.LatticeL
