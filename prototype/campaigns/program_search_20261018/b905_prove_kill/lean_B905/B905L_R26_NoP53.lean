import B905L_R25_Vrep
import B905L_R26_Comb

/-!
# Round 26 (part 2): proof of `NoP53`

Let `L` be a lifted action of rank `5` on `E8` whose type-zero elements are exactly
`U = {x | x 3 = x 4 = 0}`.  After conjugation (`exists_frame_conj`) all `S_a` are
frame-monomial, so the root trace splits as `trc = τ + σ` (`so(16)` part plus half-spin part).

* **Case 1**: the frame involution `z` (toral, phase vector `e₀`) is `ρ(a₀)` for some `a₀`.
  Then `trc(a + a₀) = τ(a) − σ(a)`, which forces `σ = 0` away from `0, a₀`; the square classes
  vanish there and the traces on `V = ℂ^16` are `0` on `U` and `±8` off `U`.  `code1_proj`
  gives a contradiction.
* **Case 2**: otherwise `z` can be adjoined (`K11.extAction`), giving a rank-6 lifted action whose
  traces at `(a, 1)` are `τ(a) − σ(a) ∈ {−8, 24}`.  Together with the `so(16)` trace formula this
  determines `σ` from the square class `q(a) = Δ(a,a)`; positivity of the twisted averages on
  the `so(16)` and half-spin parts then feeds `comb2`, which produces either the quaternion
  configuration (`quat_obstruction`) or a `code1` configuration (`code1_proj`).
-/

open Matrix

namespace B905.LatticeL
namespace R26

open K11 R13 R16 R17 R20 R21 R24 R25

/-! ### Frame conjugation keeping the conjugating equivalence -/

theorem exists_frame_conj {r : ℕ} (L : LiftedAction E8Data.G r) :
    ∃ E : IntEquiv E8Data.G E8Data.G, ∀ a, IsFrameMonomial ((transAction E L).S a) := by
  obtain ⟨v, hv0, hq, hfix⟩ := exists_fixed_sing L
  obtain ⟨n, hn⟩ := exists_bitsV v
  have hw : ∀ g ∈ rt n, g ⬝ᵥ (E8 *ᵥ g) = 2 := rt_norm n
  have hcls : red (wordM (rt n) *ᵥ v0) = v := by
    rw [← applyW_eq, rt_class n (by rw [hn]; exact hv0) (by rw [hn]; exact hq), hn]
  refine ⟨wordEquiv (rt n) hw, fun a => ?_⟩
  apply isFrameMonomial_of_fix
  · exact (transAction (wordEquiv (rt n) hw) L).isometry a
  · change red ((wordInv (rt n) * L.S a * wordM (rt n)) *ᵥ v0) = red v0
    rw [← mulVec_mulVec, ← mulVec_mulVec, red_mulVec, red_mulVec, hcls, hfix a, ← hcls,
      ← red_mulVec, mulVec_mulVec, wordInv_mul (rt n) hw, one_mulVec]

/-! ### Twisted traces -/

/-- The phase vector of the frame involution. -/
def tau0 : Fin 8 → ZMod 2 := Pi.single 0 1

section Twist
variable {r : ℕ}

lemma trc_twist {r' : ℕ} (L : LiftedAction E8Data.G r) (L' : LiftedAction E8Data.G r')
    (a : Fin r → ZMod 2) (a' : Fin r' → ZMod 2) (hS : L'.S a' = L.S a)
    (hph : ∀ x, L.S a *ᵥ x = x →
      sgnZ (phase L' a' x) = sgnZ (phase L a x) * (if IsD8 x then 1 else -1)) :
    trc L' rootE8 a' = tauD L a - sigH L a := by
  unfold trc tauD sigH
  rw [hS, ← Finset.sum_filter_add_sum_filter_not rootE8 IsD8]
  have h1 : ∀ x ∈ rootE8.filter IsD8, (if L.S a *ᵥ x = x then sgnZ (phase L' a' x) else 0) =
      (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0) := by
    intro x hx
    have hD : IsD8 x := (Finset.mem_filter.1 hx).2
    split_ifs with h
    · rw [hph x h, if_pos hD, mul_one]
    · rfl
  have h2 : ∀ x ∈ rootE8.filter (fun x => ¬ IsD8 x),
      (if L.S a *ᵥ x = x then sgnZ (phase L' a' x) else 0) =
      -(if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0) := by
    intro x hx
    have hD : ¬ IsD8 x := (Finset.mem_filter.1 hx).2
    split_ifs with h
    · rw [hph x h, if_neg hD, mul_neg_one]
    · simp
  rw [Finset.sum_congr rfl h1, Finset.sum_congr rfl h2, Finset.sum_neg_distrib]
  ring

lemma two_mul_emb (u : ZMod 2) : 2 * emb r u = 0 := by
  rw [two_mul]; exact emb_self_add u

lemma sgnZ_twist (z : ZMod (2 ^ (r + 1 + 1))) (hz : 2 * z = 0) (m : ℤ) :
    sgnZ (z + emb (r + 1) ((m : ℤ) : ZMod 2)) = sgnZ z * (if (2 : ℤ) ∣ m then 1 else -1) := by
  rw [sgnZ_add' hz (two_mul_emb _), sgnZ_emb]
  congr 1
  by_cases h : (2 : ℤ) ∣ m
  · rw [if_pos h, if_pos ((ZMod.intCast_zmod_eq_zero_iff_dvd m 2).2 (by exact_mod_cast h))]
  · rw [if_neg h, if_neg (fun h' => h (by exact_mod_cast (ZMod.intCast_zmod_eq_zero_iff_dvd m 2).1 h'))]

lemma sum_tau0 (x : Fin 8 → ℤ) (s : ℕ) :
    ∑ i, emb s (tau0 i) * ((x i : ℤ) : ZMod (2 ^ (s + 1))) = emb s ((x 0 : ℤ) : ZMod 2) := by
  simp only [emb_mul_intCast, emb_sum]
  congr 1
  rw [Finset.sum_eq_single (0 : Fin 8)]
  · simp [tau0]
  · intro b _ hb; simp [tau0, Pi.single_apply, hb]
  · simp

end Twist

/-! ### Case 1: the frame involution lies in the action -/

section Case1
variable {r : ℕ}

lemma phase_frame_toral (L : LiftedAction E8Data.G (r + 1)) (a0 : Fin (r + 1) → ZMod 2)
    (h1 : L.S a0 = 1) (h2 : L.t a0 = fun i => emb (r + 1) (tau0 i)) (x : Fin 8 → ℤ) :
    phase L a0 x = emb (r + 1) ((x 0 : ℤ) : ZMod 2) := by
  unfold phase
  rw [h1, h2, Fbit_one, emb_zero, add_zero]
  exact sum_tau0 x (r + 1)

lemma trc_case1 (L : LiftedAction E8Data.G (r + 1)) (a0 : Fin (r + 1) → ZMod 2)
    (h1 : L.S a0 = 1) (h2 : L.t a0 = fun i => emb (r + 1) (tau0 i)) (a : Fin (r + 1) → ZMod 2) :
    trc L rootE8 (a + a0) = tauD L a - sigH L a := by
  apply trc_twist L L a (a + a0)
  · rw [L.S_add, h1, Matrix.mul_one]
  · intro x hx
    rw [phase_cocycle E8Data L a a0 x, h1, one_mulVec, phase_frame_toral L a0 h1 h2,
      add_comm (emb _ _), sgnZ_twist _ (phase_fixed_two E8Data L a x hx)]
    rfl

end Case1

/-! ### Case 2: adjoining the frame involution -/

section Case2
variable {r : ℕ} (L : LiftedAction E8Data.G r)

lemma hinv_tau0 (hL : ∀ a, IsFrameMonomial (L.S a)) :
    ∀ a i, ∑ j, tau0 j * ((L.S a j i : ℤ) : ZMod 2) = tau0 i := by
  intro a i
  rw [Finset.sum_eq_single (0 : Fin 8) (fun b _ hb => by simp [tau0, Pi.single_apply, hb])
    (by simp)]
  simp only [tau0, Pi.single_eq_same, one_mul]
  have hcol : ∀ k, (L.S a *ᵥ Pi.single k 1) 0 = L.S a 0 k := by
    intro k; simp [mulVec, dotProduct, Pi.single_apply]
  by_cases hi : i = 0
  · subst hi
    rw [Pi.single_eq_same]
    by_contra hne
    have hev : (2 : ℤ) ∣ L.S a 0 0 := by
      rcases R26.zmod2_cases' ((L.S a 0 0 : ℤ) : ZMod 2) with h | h
      · exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 h
      · exact absurd h hne
    have hall : ∀ x : Fin 8 → ℤ, IsD8 (L.S a *ᵥ x) := by
      intro x
      have hx : x = (x 0) • Pi.single 0 1 + (x - (x 0) • Pi.single 0 1) := by abel
      have hD : IsD8 (x - (x 0) • Pi.single 0 1) := by
        unfold IsD8; simp
      rw [hx, mulVec_add]
      apply isD8_add
      · unfold IsD8
        rw [mulVec_smul, Pi.smul_apply, hcol, smul_eq_mul]
        exact Dvd.dvd.mul_left hev _
      · exact isD8_S (hL a) hD
    have := hall (L.S a *ᵥ Pi.single 0 1)
    rw [mulVec_mulVec, S_invol, one_mulVec] at this
    unfold IsD8 at this
    simp at this
  · rw [Pi.single_eq_of_ne hi]
    have hD : IsD8 (Pi.single i 1 : Fin 8 → ℤ) := by
      unfold IsD8; simp [Pi.single_apply, Ne.symm hi]
    have := isD8_S (hL a) hD
    unfold IsD8 at this
    rw [hcol] at this
    exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 this

lemma trc_case2 (hL : ∀ a, IsFrameMonomial (L.S a))
    (hnot : ∀ a, L.S a = 1 → L.t a ≠ fun i => emb r (tau0 i)) (a : Fin r → ZMod 2) :
    trc (extAction L tau0 (hinv_tau0 L hL) hnot) rootE8 (Fin.snoc a 1) =
      tauD L a - sigH L a := by
  apply trc_twist L _ a (Fin.snoc a 1)
  · show L.S (Fin.init (Fin.snoc a 1 : Fin (r + 1) → ZMod 2)) = L.S a
    rw [Fin.init_snoc]
  · intro x hx
    have hph : phase (extAction L tau0 (hinv_tau0 L hL) hnot) (Fin.snoc a 1) x =
        K11.dbl r (phase L a x) + emb (r + 1) ((x 0 : ℤ) : ZMod 2) := by
      unfold phase
      show ∑ i, (K11.dbl r (L.t (Fin.init (Fin.snoc a 1 : Fin (r + 1) → ZMod 2)) i) +
          emb (r + 1) ((Fin.snoc a 1 : Fin (r + 1) → ZMod 2) (Fin.last r) * tau0 i)) *
          ((x i : ℤ) : ZMod (2 ^ (r + 1 + 1))) +
        emb (r + 1) (Fbit E8Data.G (L.S (Fin.init (Fin.snoc a 1 : Fin (r + 1) → ZMod 2))) x) = _
      rw [Fin.init_snoc, Fin.snoc_last, map_add, map_sum, dbl_emb]
      simp only [one_mul, add_mul, Finset.sum_add_distrib, K11.dbl_mul_intCast]
      rw [sum_tau0 x (r + 1)]
      abel
    rw [hph, sgnZ_twist _ (by rw [two_mul, ← map_add, ← two_mul, phase_fixed_two E8Data L a x hx, map_zero]), sgnZ_dbl]
    rfl

end Case2

/-! ### Local analysis of one element -/

lemma no_sq32 (χ : ℤ) : χ ^ 2 ≠ 32 := by
  intro h
  have h1 : χ ≤ 5 := by nlinarith
  have h2 : -5 ≤ χ := by nlinarith
  interval_cases χ <;> norm_num at h

lemma loc_off {τ σ χ : ℤ} {q : ZMod 2} (h0 : q = 0 → 2 * τ = χ ^ 2 - 16) (h1 : q = 1 → τ = 8)
    (hp : τ + σ = 24) (hm : τ - σ = -8 ∨ τ - σ = 24) :
    (q = 0 ∧ σ = 0 ∧ χ ^ 2 = 64) ∨ (q = 1 ∧ σ = 16) := by
  rcases zmod2_cases' q with hq | hq
  · left
    have := h0 hq
    rcases hm with hm | hm
    · exfalso; exact no_sq32 χ (by linarith)
    · exact ⟨hq, by linarith, by linarith⟩
  · right; have := h1 hq; exact ⟨hq, by linarith⟩

lemma loc_on {τ σ χ : ℤ} {q : ZMod 2} (h0 : q = 0 → 2 * τ = χ ^ 2 - 16) (h1 : q = 1 → τ = 8)
    (hp : τ + σ = -8) (hm : τ - σ = -8 ∨ τ - σ = 24) :
    (q = 0 ∧ σ = 0 ∧ χ = 0) ∨ (q = 1 ∧ σ = -16) := by
  rcases zmod2_cases' q with hq | hq
  · left
    have := h0 hq
    rcases hm with hm | hm
    · have hc : χ ^ 2 = 0 := by linarith
      exact ⟨hq, by linarith, pow_eq_zero_iff (n := 2) (by norm_num) |>.1 hc⟩
    · exfalso; exact no_sq32 χ (by linarith)
  · right; have := h1 hq; exact ⟨hq, by linarith⟩

/-! ### The pattern of traces -/

/-- The root traces of a `NoP53` configuration. -/
def Tpat (a : V5) : ℤ := if a = 0 then 248 else if a 3 = 0 ∧ a 4 = 0 then -8 else 24

lemma sum_Tpat3 : ∑ a : V5, chi l3v a * Tpat a = 0 := by decide +kernel
lemma sum_Tpat4 : ∑ a : V5, chi l4v a * Tpat a = 0 := by decide +kernel
lemma sum_Tpat34 : ∑ a : V5, chi l34v a * Tpat a = 0 := by decide +kernel

lemma card_nonD8 : (rootE8.filter (fun x => ¬ IsD8 x)).card = 128 := by decide +kernel

lemma sigH_zero {r : ℕ} (L : LiftedAction E8Data.G r) : sigH L 0 = 128 := by
  unfold sigH
  have : ∀ x ∈ rootE8.filter (fun x => ¬ IsD8 x),
      (if L.S 0 *ᵥ x = x then sgnZ (phase L 0 x) else 0) = 1 := by
    intro x _
    rw [L.S_zero, one_mulVec, if_pos rfl, phase_zero_elem]
    simp [sgnZ]
  rw [Finset.sum_congr rfl this, Finset.sum_const, card_nonD8]
  rfl

lemma sum_chi_sigH_nonneg {r : ℕ} (L : LiftedAction E8Data.G r) (l : Fin r → ZMod 2) :
    0 ≤ ∑ a, chi l a * sigH L a := by
  have e : ∑ a, chi l a * sigH L a = ∑ x ∈ rootE8.filter (fun x => ¬ IsD8 x), stabSum L l x := by
    unfold sigH stabSum
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun x _ => Finset.sum_congr rfl (fun a _ => ?_))
    split_ifs <;> simp
  rw [e]
  exact Finset.sum_nonneg (fun x _ => stabSum_nonneg E8Data L l x)

lemma sum_chi_tauD_nonneg {r : ℕ} (L : LiftedAction E8Data.G r) (l : Fin r → ZMod 2) :
    0 ≤ ∑ a, chi l a * tauD L a :=
  sum_chi_trc_nonneg E8Data L (rootE8.filter IsD8) l

/-! ### Linear combinations -/

lemma lc_single {s r : ℕ} (h : Fin s → Fin r → ZMod 2) (i : Fin s) : lc h (Pi.single i 1) = h i := by
  unfold lc
  rw [Finset.sum_eq_single i]
  · simp
  · intro b _ hb; simp [hb]
  · simp

lemma lc_add {s r : ℕ} (h : Fin s → Fin r → ZMod 2) (x y : Fin s → ZMod 2) :
    lc h (x + y) = lc h x + lc h y := by
  unfold lc; simp [add_smul, Finset.sum_add_distrib]

lemma lc_zero {s r : ℕ} (h : Fin s → Fin r → ZMod 2) : lc h 0 = 0 := by
  unfold lc; simp

section Rep
variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

lemma eps_of_q (hρ : IsProjRep ρ Δ) (a b : Fin r → ZMod 2) (ha : Δ a a = 0) (hb : Δ b b = 0)
    (hab : Δ (a + b) (a + b) = 0) : epsD Δ a b = 0 := by
  have := hρ.q_add a b
  rw [ha, hb, hab] at this
  simpa using this.symm

lemma delta_zero (hρ : IsProjRep ρ Δ) : Δ 0 0 = 0 := by
  have h := hρ.sq 0
  rw [hρ.zero, Matrix.one_mul] at h
  exact smul_one_inj (by rw [← h, sgnC_zero, one_smul])

end Rep

lemma G16_transpose : (G16 : Matrix (Fin 8 × Bool) (Fin 8 × Bool) ℂ)ᵀ = G16 := by
  ext p p'
  simp only [transpose_apply, G16]
  have : p' = negI p ↔ p = negI p' :=
    ⟨fun h => by rw [h, negI_negI], fun h => by rw [h, negI_negI]⟩
  by_cases h : p = negI p'
  · rw [if_pos (this.2 h), if_pos h]
  · rw [if_neg (fun h' => h (this.1 h')), if_neg h]

lemma G16_mul_self : (G16 : Matrix (Fin 8 × Bool) (Fin 8 × Bool) ℂ) * G16 = 1 := by
  ext p p'
  rw [Matrix.mul_apply, Finset.sum_eq_single (negI p)]
  · simp only [G16, negI_negI, if_true, one_mul, Matrix.one_apply]
    by_cases h : p = p'
    · subst h; simp
    · rw [if_neg (fun h' => h (by rw [← negI_negI p, h', negI_negI])), if_neg h]
  · intro b _ hb
    simp only [G16]
    rw [if_neg (fun h => hb (by rw [h, negI_negI])), zero_mul]
  · simp

/-! ### The two obstructions applied to the vector representation -/

section Final
variable (L : LiftedAction E8Data.G 5) (hL : ∀ a, IsFrameMonomial (L.S a))
include hL

theorem code1_final (h : Fin 4 → V5) (hq : ∀ x, Delta L (lc h x) (lc h x) = 0)
    (hχ0 : ∀ x, x ≠ 0 → x 2 = 0 → x 3 = 0 → chiV L (lc h x) = 0)
    (hχ8 : ∀ x, ¬ (x 2 = 0 ∧ x 3 = 0) → chiV L (lc h x) ^ 2 = 64) : False := by
  have hρ := rhoV_projRep hL
  have hq' : ∀ i, Delta L (h i) (h i) = 0 := fun i => by rw [← lc_single h i]; exact hq _
  refine code1_proj (n := Fin 8 × Bool) (by simp) hρ h (fun i j => ?_) hq'
    (fun x => chiV L (lc h x)) (fun x => trace_rhoV hL _ (hq x)) hχ0 (fun x hx => ?_)
  · apply eps_of_q hρ _ _ (hq' i) (hq' j)
    rw [← lc_single h i, ← lc_single h j, ← lc_add]; exact hq _
  · have h64 := hχ8 x hx
    have : (chiV L (lc h x) - 8) * (chiV L (lc h x) + 8) = 0 := by nlinarith
    rcases mul_eq_zero.1 this with h1 | h1
    · left; linarith
    · right; linarith

/-- The basis of `U`. -/
def hU3 : Fin 3 → V5 := ![Pi.single 0 1, Pi.single 1 1, Pi.single 2 1]

omit hL in
lemma hU3_spec : ∀ x : Fin 3 → ZMod 2,
    (x 0 • hU3 0 + x 1 • hU3 1 + x 2 • hU3 2) 3 = 0 ∧
    (x 0 • hU3 0 + x 1 • hU3 1 + x 2 • hU3 2) 4 = 0 ∧
    (x 0 • hU3 0 + x 1 • hU3 1 + x 2 • hU3 2 = 0 → x = 0) := by
  decide

theorem quat_final (hqU : ∀ u : V5, u 3 = 0 → u 4 = 0 → Delta L u u = 0)
    (hχU : ∀ u : V5, u 3 = 0 → u 4 = 0 → u ≠ 0 → chiV L u = 0)
    (hj : Delta L (Pi.single 3 1) (Pi.single 3 1) = 1)
    (hk : Delta L (Pi.single 4 1) (Pi.single 4 1) = 1)
    (hjk : epsD (Delta L) (Pi.single 3 1) (Pi.single 4 1) = 1)
    (hjU : ∀ u : V5, u 3 = 0 → u 4 = 0 → epsD (Delta L) (Pi.single 3 1) u = 0)
    (hkU : ∀ u : V5, u 3 = 0 → u 4 = 0 → epsD (Delta L) (Pi.single 4 1) u = 0) : False := by
  have hρ := rhoV_projRep hL
  have hin : ∀ x, (lc hU3 x) 3 = 0 ∧ (lc hU3 x) 4 = 0 := fun x => by
    rw [lc_three]; exact ⟨(hU3_spec x).1, (hU3_spec x).2.1⟩
  have hnz : ∀ x, lc hU3 x = 0 → x = 0 := fun x => by rw [lc_three]; exact (hU3_spec x).2.2
  have hq3 : ∀ i, Delta L (hU3 i) (hU3 i) = 0 := fun i => by
    rw [← lc_single hU3 i]; exact hqU _ (hin _).1 (hin _).2
  refine quat_obstruction (n := Fin 8 × Bool) (by simp) hρ G16 G16_transpose G16_mul_self
    (rhoV_iso hL) hU3 (fun i i' => ?_) hq3 (fun x hx => ?_) _ _ hj hk hjk (fun i => ?_)
    (fun i => ?_)
  · apply eps_of_q hρ _ _ (hq3 i) (hq3 i')
    rw [← lc_single hU3 i, ← lc_single hU3 i', ← lc_add]; exact hqU _ (hin _).1 (hin _).2
  · rw [trace_rhoV hL _ (hqU _ (hin x).1 (hin x).2),
      hχU _ (hin x).1 (hin x).2 (fun h0 => hx (hnz x h0))]
    simp
  · rw [← lc_single hU3 i]; exact hjU _ (hin _).1 (hin _).2
  · rw [← lc_single hU3 i]; exact hkU _ (hin _).1 (hin _).2

end Final

/-! ### Assembly -/

theorem main_frame (L : LiftedAction E8Data.G 5) (F : FixedData L)
    (hL : ∀ a, IsFrameMonomial (L.S a)) (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) :
    False := by
  classical
  have hρ := rhoV_projRep hL
  have hD0 : Delta L 0 0 = 0 := delta_zero hρ
  -- the traces
  have htrc : ∀ a, trc L rootE8 a = Tpat a := by
    intro a
    by_cases ha : a = 0
    · subst ha
      rw [trc_zero, rootE8_card]
      simp [Tpat]
    · have h := trc_eq_E8 L F a ha
      unfold Tpat
      rw [if_neg ha]
      split_ifs with hU
      · exact h.1 ((hT a).2 hU)
      · exact h.2 (fun h' => hU ((hT a).1 h'))
  have hpat : ∀ a, tauD L a + sigH L a = Tpat a := fun a => by rw [← trc_split, htrc]
  have hτ0 : ∀ a, Delta L a a = 0 → 2 * tauD L a = chiV L a ^ 2 - 16 :=
    fun a hq => tau_formula_q0 hL a hq
  have hτ1 : ∀ a, Delta L a a = 1 → tauD L a = 8 := fun a hq => tau_formula_q1 hL a hq
  by_cases hc : ∃ a0, L.S a0 = 1 ∧ L.t a0 = fun i => emb 5 (tau0 i)
  · -- Case 1
    obtain ⟨a0, h1, h2⟩ := hc
    have htw : ∀ a, trc L rootE8 (a + a0) = tauD L a - sigH L a :=
      trc_case1 (r := 4) L a0 h1 h2
    have hs0 := sigH_zero L
    have hp0 := hpat 0
    have ha0 : a0 ≠ 0 := by
      intro h; subst h
      have := congrFun h2 0
      rw [L.t_zero] at this
      exact emb_one_ne (r := 4) (by simpa [tau0] using this.symm)
    have hU0 : a0 3 = 0 ∧ a0 4 = 0 := by
      have e := htw 0
      rw [zero_add, htrc] at e
      have hT0 : Tpat 0 = 248 := by simp [Tpat]
      rw [hT0] at hp0
      unfold Tpat at e
      rw [if_neg ha0] at e
      split_ifs at e with hU
      · exact hU
      · linarith
    -- elements away from `0, a₀`
    have hloc : ∀ a, a ≠ 0 → a ≠ a0 → Delta L a a = 0 ∧
        ((a 3 = 0 ∧ a 4 = 0) → chiV L a = 0) ∧ (¬ (a 3 = 0 ∧ a 4 = 0) → chiV L a ^ 2 = 64) := by
      intro a ha hne
      have hne' : a + a0 ≠ 0 := by
        intro h; apply hne
        have := congrArg (· + a0) h
        simpa [add_assoc, add_self_vec] using this
      have e1 := hpat a
      have e2 := htw a
      rw [htrc] at e2
      have hiff : ((a + a0) 3 = 0 ∧ (a + a0) 4 = 0) ↔ (a 3 = 0 ∧ a 4 = 0) := by
        simp [hU0.1, hU0.2]
      unfold Tpat at e1 e2
      rw [if_neg ha] at e1
      rw [if_neg hne'] at e2
      by_cases hU : a 3 = 0 ∧ a 4 = 0
      · rw [if_pos hU] at e1
        rw [if_pos (hiff.2 hU)] at e2
        have hτ : tauD L a = -8 := by linarith
        have hq : Delta L a a = 0 := by
          rcases zmod2_cases' (Delta L a a) with h | h
          · exact h
          · have := hτ1 a h; linarith
        refine ⟨hq, fun _ => ?_, fun h => absurd hU h⟩
        have := hτ0 a hq
        have hc : chiV L a ^ 2 = 0 := by linarith
        exact pow_eq_zero_iff (n := 2) (by norm_num) |>.1 hc
      · rw [if_neg hU] at e1
        rw [if_neg (fun h => hU (hiff.1 h))] at e2
        have hτ : tauD L a = 24 := by linarith
        have hq : Delta L a a = 0 := by
          rcases zmod2_cases' (Delta L a a) with h | h
          · exact h
          · have := hτ1 a h; linarith
        refine ⟨hq, fun h => absurd h hU, fun _ => ?_⟩
        have := hτ0 a hq
        linarith
    obtain ⟨h, hne, hcoord, hnz⟩ := comb1 a0 hU0.1 hU0.2 ha0
    have hnz' : ∀ x, x ≠ 0 → lc h x ≠ 0 := fun x hx h0 => hx (hnz x h0)
    apply code1_final L hL h
    · intro x
      by_cases hx : x = 0
      · rw [hx, lc_zero]; exact hD0
      · exact (hloc _ (hnz' x hx) (hne x)).1
    · intro x hx h2' h3'
      exact (hloc _ (hnz' x hx) (hne x)).2.1 ((hcoord x).2 ⟨h2', h3'⟩)
    · intro x hx
      have hx0 : x ≠ 0 := by rintro rfl; exact hx ⟨rfl, rfl⟩
      exact (hloc _ (hnz' x hx0) (hne x)).2.2 (fun h' => hx ((hcoord x).1 h'))
  · -- Case 2
    push_neg at hc
    set L' := extAction L tau0 (hinv_tau0 L hL) hc with hL'
    set F' := extFixed F tau0 (hinv_tau0 L hL) hc with hF'
    have hm : ∀ a, tauD L a - sigH L a = -8 ∨ tauD L a - sigH L a = 24 := by
      intro a
      rw [← trc_case2 L hL hc a]
      have hne : (Fin.snoc a 1 : Fin (5 + 1) → ZMod 2) ≠ 0 := by
        intro h
        have := congrFun h (Fin.last 5)
        rw [Fin.snoc_last] at this
        exact one_ne_zero this
      have h := trc_eq_E8 L' F' (Fin.snoc a 1) hne
      by_cases hz : TypeZero F' (Fin.snoc a 1)
      · left; exact h.1 hz
      · right; exact h.2 hz
    -- local analysis
    have hon : ∀ a, a ≠ 0 → (a 3 = 0 ∧ a 4 = 0) →
        (Delta L a a = 0 ∧ sigH L a = 0 ∧ chiV L a = 0) ∨ (Delta L a a = 1 ∧ sigH L a = -16) := by
      intro a ha hU
      have e := hpat a
      unfold Tpat at e
      rw [if_neg ha, if_pos hU] at e
      exact loc_on (hτ0 a) (hτ1 a) e (hm a)
    have hoff : ∀ a, ¬ (a 3 = 0 ∧ a 4 = 0) →
        (Delta L a a = 0 ∧ sigH L a = 0 ∧ chiV L a ^ 2 = 64) ∨ (Delta L a a = 1 ∧ sigH L a = 16) := by
      intro a hU
      have ha : a ≠ 0 := by rintro rfl; exact hU ⟨rfl, rfl⟩
      have e := hpat a
      unfold Tpat at e
      rw [if_neg ha, if_neg hU] at e
      exact loc_off (hτ0 a) (hτ1 a) e (hm a)
    -- `σ = 16 gq`
    have hσ : ∀ a, sigH L a = 16 * gq (fun b => Delta L b b) a := by
      intro a
      unfold gq
      by_cases ha : a = 0
      · subst ha; rw [sigH_zero, if_pos rfl]; norm_num
      · rw [if_neg ha]
        by_cases hU : a 3 = 0 ∧ a 4 = 0
        · rw [if_pos hU]
          rcases hon a ha hU with ⟨h1, h2, -⟩ | ⟨h1, h2⟩
          · simp only [h2, h1]; decide
          · simp only [h2, h1]; decide
        · rw [if_neg hU]
          rcases hoff a hU with ⟨h1, h2, -⟩ | ⟨h1, h2⟩
          · simp only [h2, h1]; decide
          · simp only [h2, h1]; decide
    have hsum : ∀ l : V5, ∑ a, chi l a * Tpat a = 0 →
        ∑ a, chi l a * gq (fun b => Delta L b b) a = 0 := by
      intro l hl
      have e : ∑ a, chi l a * (tauD L a + sigH L a) = 0 := by
        simp only [hpat]; exact hl
      simp only [mul_add, Finset.sum_add_distrib] at e
      have h1 := sum_chi_tauD_nonneg L l
      have h2 := sum_chi_sigH_nonneg L l
      have h3 : ∑ a, chi l a * sigH L a = 0 := by linarith
      simp only [hσ] at h3
      have : ∑ a, chi l a * (16 * gq (fun b => Delta L b b) a) =
          16 * ∑ a, chi l a * gq (fun b => Delta L b b) a := by
        rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun a _ => by ring)
      rw [this] at h3
      linarith
    have hQ : QData (fun b => Delta L b b) (epsD (Delta L)) :=
      ⟨hD0, hρ.q_add, hρ.epsD_add_left, epsD_comm _⟩
    have hrad : ∀ a, ¬ (a 3 = 0 ∧ a 4 = 0) → Delta L a a = 0 → ∀ b, epsD (Delta L) a b = 0 := by
      intro a hU hq b
      rcases hoff a hU with ⟨-, -, h64⟩ | ⟨h1, -⟩
      · apply hρ.epsD_eq_zero_of_trace
        rw [trace_rhoV hL a hq]
        intro h0
        have : chiV L a = 0 := by exact_mod_cast h0
        rw [this] at h64; norm_num at h64
      · rw [hq] at h1; exact absurd h1 (by decide)
    rcases comb2 hQ hrad (hsum _ sum_Tpat3) (hsum _ sum_Tpat4) (hsum _ sum_Tpat34) with
      ⟨hU, hj, hk, hjk⟩ | ⟨h, hq, hcoord, hnz⟩
    · apply quat_final L hL (fun u h3 h4 => (hU u h3 h4).1) (fun u h3 h4 hu => ?_) hj hk hjk
        (fun u h3 h4 => (hU u h3 h4).2.1) (fun u h3 h4 => (hU u h3 h4).2.2)
      rcases hon u hu ⟨h3, h4⟩ with ⟨-, -, hχ⟩ | ⟨h1, -⟩
      · exact hχ
      · rw [(hU u h3 h4).1] at h1; exact absurd h1 (by decide)
    · apply code1_final L hL h hq
      · intro x hx h2' h3'
        have hU := (hcoord x).2 ⟨h2', h3'⟩
        rcases hon _ (fun h0 => hx (hnz x h0)) hU with ⟨-, -, hχ⟩ | ⟨h1, -⟩
        · exact hχ
        · rw [hq x] at h1; exact absurd h1 (by decide)
      · intro x hx
        have hU : ¬ ((lc h x) 3 = 0 ∧ (lc h x) 4 = 0) := fun h' => hx ((hcoord x).1 h')
        rcases hoff _ hU with ⟨-, -, hχ⟩ | ⟨h1, -⟩
        · exact hχ
        · rw [hq x] at h1; exact absurd h1 (by decide)

/-- **`NoP53`.** -/
theorem noP53_proof : NoP53 := by
  intro L F hT
  obtain ⟨E, hE⟩ := exists_frame_conj L
  exact main_frame (transAction E L) (transFixed E F) hE
    (fun x => (transFixed_typeZero_iff E F x).trans (hT x))

end R26
end B905.LatticeL
