import B905L_R33_Frame


/-!
# Round 33 (part 2): type zero through an arbitrary shift vector, and the rank of the fixed lattice

Generic facts about one element `a` of a lifted action `L` on any `GramData c`.

* `two_d_eq`: `2 d_a = c + tr S_a` (the rank of the fixed lattice of the involution `S_a`).
* `shift_typeZero`: let `s = w / N` be any rational vector fixed by `S_a` whose pairings satisfy
  `2 ⟨s, x⟩ ≡ b_a(x) (mod 2)` on every fixed lattice vector `x` (the bit `b_a(x)` of the phase).
  Then `a` has type zero iff `(c − d_a) + 8⟨s, s⟩ ∈ 8ℤ`; and `2⟨s, v⟩ + ⟨v, v⟩ ∈ ℤ` for every
  fixed `v` pairing integrally with the fixed lattice.  Everything is stated with integers.
-/

open Matrix

namespace B905.LatticeL
namespace R33

open K11 R13 R16 R20 R21

variable {c r : ℕ}

/-! ### The rank of the fixed lattice -/

/-- Rational cast of an integer matrix. -/
def castQ {m n : ℕ} (M : Matrix (Fin m) (Fin n) ℤ) : Matrix (Fin m) (Fin n) ℚ :=
  M.map (Int.cast : ℤ → ℚ)

lemma castQ_mul {m n p : ℕ} (M : Matrix (Fin m) (Fin n) ℤ) (N : Matrix (Fin n) (Fin p) ℤ) :
    castQ (M * N) = castQ M * castQ N := by
  ext i j
  simp [castQ, Matrix.mul_apply]

lemma exists_den {d : ℕ} (y : Fin d → ℚ) : ∃ (N : ℕ) (z : Fin d → ℤ), 0 < N ∧
    ∀ j, (N : ℚ) * y j = z j := by
  refine ⟨∏ j, (y j).den, fun j => (∏ k, ((y k).den : ℤ)) * (y j).num / (y j).den, ?_, ?_⟩
  · exact Finset.prod_pos (fun j _ => (y j).den_pos)
  · intro j
    have hdvd : ((y j).den : ℤ) ∣ (∏ k, ((y k).den : ℤ)) * (y j).num :=
      Dvd.dvd.mul_right (Finset.dvd_prod_of_mem _ (Finset.mem_univ j)) _
    obtain ⟨m, hm⟩ := hdvd
    show _ = (((∏ k, ((y k).den : ℤ)) * (y j).num / ((y j).den : ℤ) : ℤ) : ℚ)
    rw [hm, Int.mul_ediv_cancel_left _ (by exact_mod_cast (y j).den_ne_zero)]
    have h2 : ((∏ k, ((y k).den : ℤ)) : ℚ) * (y j).num = (y j).den * m := by exact_mod_cast hm
    have h3 : y j * (y j).den = (y j).num := Rat.mul_den_eq_num _
    have hd : ((y j).den : ℚ) ≠ 0 := by exact_mod_cast (y j).den_ne_zero
    apply mul_right_cancel₀ hd
    push_cast at h2 ⊢
    linear_combination (∏ k, ((y k).den : ℚ)) * h3 + h2

lemma castQ_inj {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (hU : Function.Injective U.mulVec) :
    Function.Injective (castQ U).mulVecLin := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro y hy
  obtain ⟨N, z, hN, hz⟩ := exists_den y
  have hUz : U *ᵥ z = 0 := by
    funext i
    have h1 := congrFun hy i
    simp only [Matrix.mulVecLin_apply, Pi.zero_apply] at h1
    have h2 : ((U *ᵥ z) i : ℚ) = (N : ℚ) * (castQ U *ᵥ y) i := by
      simp only [mulVec, dotProduct, castQ, Matrix.map_apply, Finset.mul_sum]
      push_cast
      refine Finset.sum_congr rfl (fun j _ => ?_)
      rw [← hz j]; ring
    rw [h1, mul_zero] at h2
    exact_mod_cast h2
  have hz0 : z = 0 := hU (by rw [hUz, mulVec_zero])
  funext j
  have := hz j
  rw [hz0, Pi.zero_apply, Int.cast_zero] at this
  have hN' : (N : ℚ) ≠ 0 := by exact_mod_cast hN.ne'
  simpa [hN'] using this

lemma rank_castQ {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (hU : Function.Injective U.mulVec) :
    (castQ U).rank = d := by
  rw [Matrix.rank, LinearMap.finrank_range_of_inj (castQ_inj U hU)]
  simp

/-- **The rank of the fixed lattice**: `2 d_a = c + tr S_a`. -/
theorem two_d_eq {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (F : FixedData L)
    (a : Fin r → ZMod 2) : 2 * (F.d a : ℤ) = c + (L.S a).trace := by
  set S := L.S a with hSdef
  have hSS : S * S = 1 := S_invol L a
  set Sq := castQ S
  have hSq : Sq * Sq = 1 := by
    rw [← castQ_mul, hSS]; unfold castQ; simp
  set ep : Matrix (Fin c) (Fin c) ℚ := (1 / 2 : ℚ) • (1 + Sq) with hep
  set em : Matrix (Fin c) (Fin c) ℚ := (1 / 2 : ℚ) • (1 - Sq) with hem
  have hpp : ep * ep = ep := by
    rw [hep, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul, Matrix.mul_add,
      Matrix.mul_add, hSq]
    ext i j
    simp only [Matrix.smul_apply, Matrix.add_apply, Matrix.one_mul, Matrix.mul_one, smul_eq_mul]
    ring
  have hmm : em * em = em := by
    rw [hem, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul, Matrix.mul_sub,
      Matrix.mul_sub, hSq]
    ext i j
    simp only [Matrix.smul_apply, Matrix.sub_apply, Matrix.one_mul, Matrix.mul_one, smul_eq_mul]
    ring
  have hpm : ep * em = 0 := by
    rw [hep, hem, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul, Matrix.mul_sub,
      Matrix.mul_sub, hSq]
    simp <;> (ext i j; simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.zero_apply]; ring)
  have hmp : em * ep = 0 := by
    rw [hep, hem, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul, Matrix.mul_add,
      Matrix.mul_add, hSq]
    simp <;> (ext i j; simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.zero_apply]; ring)
  have hsum : ep + em = 1 := by
    rw [hep, hem, ← smul_add]
    ext i j
    simp only [Matrix.smul_apply, Matrix.add_apply, Matrix.sub_apply, smul_eq_mul]
    ring
  have hrk := R9.rank_add_of_orth ep em hpp hmm hpm hmp
  rw [hsum, Matrix.rank_one, Fintype.card_fin] at hrk
  have htp := R9.rank_eq_trace_of_idem ep hpp
  have htm := R9.rank_eq_trace_of_idem em hmm
  have htrSq : Sq.trace = (S.trace : ℚ) := by
    simp [Sq, castQ, Matrix.trace]
  have htp' : ep.trace = ((c : ℚ) + S.trace) / 2 := by
    rw [hep, Matrix.trace_smul, Matrix.trace_add, Matrix.trace_one, Fintype.card_fin, htrSq,
      smul_eq_mul]
    ring
  -- `rank ep = d`
  set Uq := castQ (F.U a) with hUq
  have hUfix : ∀ y, S *ᵥ (F.U a *ᵥ y) = F.U a *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [mulVec_mulVec]
    exact sub_eq_zero.1 h
  have hSU : S * F.U a = F.U a := by
    have h := F.U_fixed a
    rw [Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at h
    exact h
  have hepU : ep * Uq = Uq := by
    rw [hep, Matrix.smul_mul, Matrix.add_mul, Matrix.one_mul, hUq, ← castQ_mul, hSU]
    ext i j
    simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul]
    ring
  have hcol : ∀ j : Fin c, ∃ y : Fin (F.d a) → ℤ,
      F.U a *ᵥ y = (1 + S) *ᵥ Pi.single j 1 := by
    intro j
    apply F.U_spans a
    rw [sub_mulVec, one_mulVec, mulVec_mulVec, Matrix.mul_add, hSS, Matrix.mul_one, add_comm,
      sub_self]
  choose yv hyv using hcol
  set Y : Matrix (Fin (F.d a)) (Fin c) ℚ := Matrix.of fun k j => (yv j k : ℚ) / 2
  have hUY : Uq * Y = ep := by
    ext i j
    have h := congrFun (hyv j) i
    simp only [mulVec, dotProduct] at h
    simp only [Matrix.mul_apply, hUq, castQ, Matrix.map_apply, Y, Matrix.of_apply, hep,
      Matrix.smul_apply, Matrix.add_apply, smul_eq_mul]
    have h2 : (∑ k, ((F.U a i k : ℤ) : ℚ) * ((yv j k : ℤ) : ℚ)) =
        ∑ k, (((1 + S) i k : ℤ) : ℚ) * ((Pi.single j (1 : ℤ) : Fin c → ℤ) k : ℚ) := by
      exact_mod_cast h
    have h3 : (∑ k, (((1 + S) i k : ℤ) : ℚ) * ((Pi.single j (1 : ℤ) : Fin c → ℤ) k : ℚ)) =
        (((1 + S) i j : ℤ) : ℚ) := by
      rw [Finset.sum_eq_single j]
      · simp
      · intro k _ hk; simp [Pi.single_apply, hk]
      · intro h; exact absurd (Finset.mem_univ _) h
    have h4 : (∑ k, ((F.U a i k : ℤ) : ℚ) * (((yv j k : ℤ) : ℚ) / 2)) =
        (∑ k, ((F.U a i k : ℤ) : ℚ) * ((yv j k : ℤ) : ℚ)) / 2 := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl (fun k _ => ?_); ring
    rw [h4, h2, h3]
    simp only [Matrix.add_apply, Int.cast_add, Sq, castQ, Matrix.map_apply, Matrix.one_apply]
    split_ifs <;> push_cast <;> ring
  have hrkU := rank_castQ (F.U a) (F.U_indep a)
  have hle1 : ep.rank ≤ Uq.rank := by rw [← hUY]; exact Matrix.rank_mul_le_left _ _
  have hle2 : Uq.rank ≤ ep.rank := by
    conv_lhs => rw [← hepU]
    exact Matrix.rank_mul_le_left _ _
  have hrep : ep.rank = F.d a := by rw [← hrkU]; exact le_antisymm hle1 hle2
  rw [hrep, htp'] at htp
  have : (2 * (F.d a : ℤ) : ℚ) = ((c + S.trace : ℤ) : ℚ) := by
    push_cast; linarith
  exact_mod_cast this

/-! ### Type zero through a shift vector -/

/-- The bit of a phase. -/
lemma bitOf_phase_U (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (j : Fin (F.d a)) :
    bitOf (phase L a (F.U a *ᵥ Pi.single j 1)) = R11.bZ F a j := by
  rw [phase_U Γ L F a]
  have hd : (Pi.single j 1 : Fin (F.d a) → ℤ) ⬝ᵥ (fun j => ((F.b a j).val : ℤ)) =
      ((F.b a j).val : ℤ) := by
    simp [dotProduct, Pi.single_apply]
  rw [hd]
  unfold R11.bZ
  rcases zmod2_eq_zero_or_one (F.b a j) with h | h
  · rw [h]; simp [bitOf]
  · rw [h]
    simp only [bitOf, ZMod.val_one]
    rw [if_neg]
    · rfl
    · push_cast; rw [mul_one]; exact R13.two_pow_ne_zero

lemma dot_G_comm (Γ : GramData c) (x y : Fin c → ℤ) : x ⬝ᵥ (Γ.G *ᵥ y) = y ⬝ᵥ (Γ.G *ᵥ x) := by
  rw [dotProduct_mulVec, ← mulVec_transpose, Γ.symm, dotProduct_comm]

lemma U_dot (Γ : GramData c) {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (y z : Fin d → ℤ) :
    (U *ᵥ y) ⬝ᵥ (Γ.G *ᵥ (U *ᵥ z)) = y ⬝ᵥ ((Uᵀ * Γ.G * U) *ᵥ z) := by
  rw [← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec y, vecMul_transpose,
    dotProduct_comm (U *ᵥ y), dotProduct_comm]

/-- **Type zero through a shift vector `s = w / N`.** -/
theorem shift_typeZero (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (w : Fin c → ℤ) (N : ℤ) (hN : N ≠ 0)
    (hfix : L.S a *ᵥ w = w)
    (hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x)) :
    (TypeZero F a ↔ (8 * N ^ 2) ∣ N ^ 2 * ((c : ℤ) - F.d a) + 8 * (w ⬝ᵥ (Γ.G *ᵥ w))) ∧
    ∀ v : Fin c → ℤ, L.S a *ᵥ v = v → (∀ x, L.S a *ᵥ x = x → N ∣ v ⬝ᵥ (Γ.G *ᵥ x)) →
      N ^ 2 ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ v)) + v ⬝ᵥ (Γ.G *ᵥ v) := by
  obtain ⟨A, hHA, hAH, hAt, -, hch⟩ := R11.exists_twoInv Γ L F a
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
    rw [mulVec_single_one_eq, dot_G_comm]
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
    rw [bitOf_phase_U Γ L F a j] at hc
    have e2 : y ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1)) =
        4 * (w ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1))) - 2 * N * β j := by
      have e3 : (U *ᵥ (A *ᵥ β)) ⬝ᵥ (Γ.G *ᵥ (U *ᵥ Pi.single j 1)) = 2 * β j := by
        rw [U_dot Γ U, ← hH, hHsym, hHAv]; simp [dotProduct, Pi.single_apply]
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
    rw [U_dot Γ U, ← hH, hHAv, dotProduct_smul, smul_eq_mul, dotProduct_comm (A *ᵥ u) u',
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
  refine ⟨?_, ?_⟩
  · rw [R11.typeZero_iff_int Γ F a A hHA0, hkey]
    constructor
    · rintro ⟨k, hk⟩
      refine ⟨k + m, ?_⟩
      rw [← hβ] at hk
      linear_combination N ^ 2 * hk
    · rintro ⟨k, hk⟩
      refine ⟨k - m, ?_⟩
      have hN2 : N ^ 2 ≠ 0 := pow_ne_zero 2 hN
      apply mul_left_cancel₀ hN2
      rw [← hβ]
      linear_combination hk
  · intro v hvfix hvint
    obtain ⟨t', ht'⟩ := F.U_spans a v (hfixx v hvfix)
    try rw [← hU] at ht'
    have hHt' : ∀ j, N ∣ (H *ᵥ t') j := by
      intro j
      have e1 : (H *ᵥ t') j = (Uᵀ *ᵥ (Γ.G *ᵥ v)) j := by
        rw [← ht', hH, ← mulVec_mulVec, ← mulVec_mulVec]
      rw [e1, hpairU]
      exact hvint _ (hUfix _)
    choose z'' hz'' using hHt'
    have hHt'' : H *ᵥ t' = N • z'' := by funext j; rw [hz'' j]; simp
    have h2t : (2 : ℤ) • t' = N • (A *ᵥ z'') := by
      rw [← hAHv t', hHt'', mulVec_smul]
    obtain ⟨m', hm'⟩ := hch z''
    -- `4 ⟨w, v⟩ = N² (β + 2z')ᵀ A z''`
    have hwv : 4 * (w ⬝ᵥ (Γ.G *ᵥ v)) = N ^ 2 * ((β + (2 : ℤ) • z') ⬝ᵥ (A *ᵥ z'')) := by
      have e : 4 * (w ⬝ᵥ (Γ.G *ᵥ v)) = ((4 : ℤ) • w) ⬝ᵥ (Γ.G *ᵥ v) := by
        rw [smul_dotProduct, smul_eq_mul]
      rw [e, h4w, ← ht', smul_dotProduct, smul_eq_mul, U_dot Γ U, ← hH, hHt'', dotProduct_smul,
        smul_eq_mul, dotProduct_comm (A *ᵥ (β + (2 : ℤ) • z')) z'', hAsym z'']
      ring
    -- `2 ⟨v, v⟩ = N² z''ᵀ A z''`
    have hvv : 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) = N ^ 2 * (z'' ⬝ᵥ (A *ᵥ z'')) := by
      rw [← ht', U_dot Γ U, ← hH, hHt'', dotProduct_smul, smul_eq_mul]
      have e2 : 2 * (N * (t' ⬝ᵥ z'')) = N * (((2 : ℤ) • t') ⬝ᵥ z'') := by
        rw [smul_dotProduct, smul_eq_mul]; ring
      rw [e2, h2t, smul_dotProduct, smul_eq_mul, dotProduct_comm]
      ring
    have hexp2 : (β + (2 : ℤ) • z') ⬝ᵥ (A *ᵥ z'') =
        β ⬝ᵥ (A *ᵥ z'') + 2 * (z' ⬝ᵥ (A *ᵥ z'')) := by
      rw [add_dotProduct, smul_dotProduct, smul_eq_mul]
    refine ⟨m' + z' ⬝ᵥ (A *ᵥ z''), ?_⟩
    have h8 : 2 * (2 * (w ⬝ᵥ (Γ.G *ᵥ v)) + v ⬝ᵥ (Γ.G *ᵥ v)) =
        2 * (N ^ 2 * (m' + z' ⬝ᵥ (A *ᵥ z''))) := by
      linear_combination hwv + hvv + N ^ 2 * hexp2 + N ^ 2 * hm'
    linarith

end R33
end B905.LatticeL
