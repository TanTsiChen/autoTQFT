import B905L_R30_Pure


/-!
# Round 30 (part 2): proof of `AffH83`

Let `L` be a rank-8 lifted action on `E8` with a 3-dimensional affine radical `P` of the anomaly
bit, the bit being `1` at some `p₀ ∈ P` (the linear case is `h83_target`).  By `aff83_struct`
there is `ls ≠ 0` with `ε(a) = [ls·a = 0]` off `P`, `ε̂(0) = 128`, `ε̂(ls) = 120` and `ε̂ ∈ {0, −8}`
elsewhere.  Conjugate `L` to frame-monomial form (`R26.exists_frame_conj`); the root trace splits
as `trc = τ + σ` (`so(16)` and half-spin parts).

* **Case 1a**: the frame involution `z = a₀` lies in the action but not in `W = ker(bit|_P)`.
  Then `2τ(a) = trc(a) + trc(a + a₀)`, so `q(a) = Δ(a,a) = 1` for every `a` outside the
  4-dimensional space `P + ⟨a₀⟩`; but `q` is quadratic (`no_quad_off`).
* **Case 1b**: `a₀ ∈ W`.  Then `τ = trc` away from `0, a₀`, so all `q(a) = 0`, the vector
  representation `V = ℂ^16` is (after signs) a genuine faithful representation of `F₂⁸` with
  traces in `{0, ±8, ±16}`, i.e. a doubly-even self-dual code of length `16`; `code16` gives
  `∑ χ_V² = 4096`, whereas the trace formula gives `4096 + 2 ∑ trc = 8704`.
* **Case 2**: `z` is not in the action.  Adjoining it (`K11.extAction`) gives
  `τ − σ ∈ {−8, 24}`; with positivity and integrality of the half-spin multiplicities, Parseval
  gives the impossible equation `(8 − s)² + s₀(s₀ − 1) = 8` (`case2_contra`).
-/

open Matrix Module

namespace B905.LatticeL
namespace R30

open K11 R13 R16 R17 R20 R24 R25 R26 R29

lemma chi_add_left (l m x : V8) : chi (l + m) x = chi l x * chi m x := by
  have e : ∀ u v : V8, chi u v = chi v u := by intro u v; unfold chi; rw [dotProduct_comm]
  rw [e, chi_add, e x l, e x m]

lemma eight_dvd_of_sq {t : ℤ} (h : t ^ 2 = 0 ∨ t ^ 2 = 64 ∨ t ^ 2 = 256) : (8 : ℤ) ∣ t := by
  have hb : t ^ 2 ≤ 256 := by rcases h with h | h | h <;> rw [h] <;> norm_num
  have h1 : t ≤ 16 := by nlinarith
  have h2 : -16 ≤ t := by nlinarith
  interval_cases t <;> omega

lemma eq_of_add_eq_zero' {a b : V8} (h : a + b = 0) : a = b := by
  have := congrArg (· + b) h
  simpa [add_assoc, vadd_self] using this

lemma lc_std (x : V8) : lc (fun i : Fin 8 => (Pi.single i 1 : V8)) x = x := by
  unfold lc
  funext j
  simp [Finset.sum_apply, Pi.single_apply]

section Frame

variable (L : LiftedAction E8Data.G 8) (F : FixedData L) (hL : ∀ a, IsFrameMonomial (L.S a))

include hL in
/-- The half-spin multiplicities are integers. -/
lemma dvd_sum_chi_sigH (l : V8) : (256 : ℤ) ∣ ∑ a, chi l a * sigH L a := by
  set R := rootE8.filter (fun x => ¬ IsD8 x) with hR
  have hstab : ∀ a x, x ∈ R → L.S a *ᵥ x ∈ R := by
    intro a x hx
    rw [hR, Finset.mem_filter] at hx ⊢
    refine ⟨R21.rootE8_stable L a x hx.1, fun hD => hx.2 ?_⟩
    have := isD8_S (hL a) hD
    rwa [mulVec_mulVec, S_invol, one_mulVec] at this
  have h1 := two_pow_dvd_sum_chi_trc E8Data L R hstab l
  have e : ∀ a, trc L R a = (L.S a).trace + sigH L a := fun a => rfl
  simp only [e, mul_add, Finset.sum_add_distrib] at h1
  obtain ⟨n, hn⟩ := sum_chi_trace L l
  rw [hn] at h1
  have h2 : (2 : ℤ) ^ 8 ∣ 2 ^ 8 * (n : ℤ) := dvd_mul_right _ _
  have := (dvd_add_right h2).1 h1
  norm_num at this ⊢
  exact this

include hL in
theorem main_frame83 (P : Submodule (ZMod 2) V8) (hr : IsAffRad (abit F) ⊤ P)
    (hP : finrank (ZMod 2) P = 3) {p0 : V8} (hp0 : p0 ∈ P) (h1 : abit F p0 = 1) : False := by
  classical
  obtain ⟨ls, hls0, hls, hS0, hoth, hform⟩ := aff83_struct L F P hr hP hp0 h1
  set W := kerSub E8Data L F P hr with hWdef
  have hWP : W ≤ P := kerSub_le E8Data L F P hr
  have hper : ∀ w ∈ W, ∀ a, R21.eps F (a + w) = R21.eps F a := fun w hw a =>
    eps_eq_of_abit_eq F (by rw [abit_add_of_affRad hr a hw.1, hw.2, add_zero])
  have he0 : R21.eps F 0 = 0 := R21.eps_zero E8Data L F
  have hρ := rhoV_projRep hL
  have hD0 : Delta L 0 0 = 0 := delta_zero hρ
  have htrc : ∀ a, trc L rootE8 a = -8 + 32 * R21.eps F a + if a = 0 then 256 else 0 :=
    R21.trc_formula L F
  have hτ0 : ∀ a, Delta L a a = 0 → 2 * tauD L a = chiV L a ^ 2 - 16 :=
    fun a hq => tau_formula_q0 hL a hq
  have hτ1 : ∀ a, Delta L a a = 1 → tauD L a = 8 := fun a hq => tau_formula_q1 hL a hq
  have hsplit : ∀ a, trc L rootE8 a = tauD L a + sigH L a := trc_split L
  have hs0 : sigH L 0 = 128 := sigH_zero L
  have htrc0 : trc L rootE8 0 = 248 := by rw [htrc, he0, if_pos rfl]; norm_num
  have hτ00 : tauD L 0 = 120 := by have := hsplit 0; rw [htrc0, hs0] at this; linarith
  have hA : ∀ l, ∑ a, chi l a * trc L rootE8 a =
      256 - 8 * ∑ a, chi l a + 32 * R21.epsHat F l := R21.sum_chi_trc_E8 L F
  have hA0 : ∑ a, chi 0 a * trc L rootE8 a = 2304 := by
    rw [hA, R21.sum_chi, if_pos rfl, hS0]; norm_num
  have hsumtrc : ∑ a, trc L rootE8 a = 2304 := by
    rw [← hA0]; simp only [chi_zero_left, one_mul]
  have heps1 : ∀ a, R21.eps F a = 0 ∨ R21.eps F a = 1 := R21.eps_cases F
  by_cases hc : ∃ a0, L.S a0 = 1 ∧ L.t a0 = fun i => emb 8 (tau0 i)
  · obtain ⟨a0, h1', h2'⟩ := hc
    have htw : ∀ a, trc L rootE8 (a + a0) = tauD L a - sigH L a :=
      trc_case1 (r := 7) L a0 h1' h2'
    have ha0 : a0 ≠ 0 := by
      intro h; subst h
      have := congrFun h2' 0
      rw [L.t_zero] at this
      exact emb_one_ne (r := 7) (by simpa [tau0] using this.symm)
    have htrca0 : trc L rootE8 a0 = -8 := by
      have := htw 0; rw [zero_add, hτ00, hs0] at this; linarith
    have heps_a0 : R21.eps F a0 = 0 := by
      have := htrc a0; rw [if_neg ha0, htrca0] at this
      rcases heps1 a0 with h | h
      · exact h
      · rw [h] at this; norm_num at this
    have hτavg : ∀ a, 2 * tauD L a = trc L rootE8 a + trc L rootE8 (a + a0) := by
      intro a; rw [htw, hsplit]; ring
    by_cases ha0W : a0 ∈ W
    · -- Case 1b: `a₀ ∈ W`
      have hpa0 : ∀ a, R21.eps F (a + a0) = R21.eps F a := hper a0 ha0W
      have htrc_eq : ∀ a, a ≠ 0 → a ≠ a0 → trc L rootE8 (a + a0) = trc L rootE8 a := by
        intro a h0 h1
        have hne : a + a0 ≠ 0 := fun h => h1 (eq_of_add_eq_zero' h)
        rw [htrc, htrc, if_neg hne, if_neg h0, hpa0]
      have hτv : ∀ a, tauD L a = if a = 0 ∨ a = a0 then 120 else trc L rootE8 a := by
        intro a
        split_ifs with h
        · rcases h with rfl | rfl
          · exact hτ00
          · have := hτavg a; rw [vadd_self, htrca0, htrc0] at this; linarith
        · push_neg at h
          have := hτavg a; rw [htrc_eq a h.1 h.2] at this; linarith
      have hq : ∀ a, Delta L a a = 0 := by
        intro a
        rcases zmod2_eq_zero_or_one (Delta L a a) with hq | hq
        · exact hq
        · exfalso
          have h8 := hτ1 a hq
          rw [hτv] at h8
          split_ifs at h8 with h
          · norm_num at h8
          · push_neg at h
            rw [htrc, if_neg h.1] at h8
            rcases heps1 a with e | e <;> rw [e] at h8 <;> norm_num at h8
      have hχ : ∀ a, chiV L a ^ 2 = 16 + 2 * tauD L a := fun a => by
        have := hτ0 a (hq a); linarith
      -- the genuine representation on `V`
      set h : Fin 8 → V8 := fun i => Pi.single i 1 with hh
      have hcomm : ∀ i j, (rhoV L ∘ h) i * (rhoV L ∘ h) j = (rhoV L ∘ h) j * (rhoV L ∘ h) i := by
        intro i j
        simp only [Function.comp_apply]
        rw [hρ.mul_comm' (h i) (h j), eps_of_q hρ _ _ (hq _) (hq _) (hq _), sgnC_zero, one_smul]
      have hsq : ∀ i, (rhoV L ∘ h) i * (rhoV L ∘ h) i = 1 := by
        intro i; simp only [Function.comp_apply]; rw [hρ.sq, hq, sgnC_zero, one_smul]
      choose c hcx using pw_eq_sign hρ h hcomm
      set T : V8 → ℤ := fun x => (if c x = 0 then 1 else -1) * chiV L x with hT
      have hTtr : ∀ x, (pw hcomm x).trace = (T x : ℂ) := by
        intro x
        rw [hcx, lc_std, Matrix.trace_smul, trace_rhoV hL x (hq x), smul_eq_mul]
        simp only [hT, sgnC]
        split_ifs <;> push_cast <;> ring
      have hpw0 : pw hcomm 0 = 1 := by
        have h1 := pw_add hcomm hsq 0 0
        rw [add_zero] at h1
        rw [hcx 0, lc_std, hρ.zero, smul_mul_smul_comm, Matrix.one_mul, sgnC_mul_self,
          one_smul] at h1
        rw [hcx 0, lc_std, hρ.zero]; exact h1
      have hT0 : T 0 = 16 := by
        have := hTtr 0
        rw [hpw0, Matrix.trace_one] at this
        have hc16 : (Fintype.card (Fin 8 × Bool) : ℂ) = 16 := by simp
        rw [hc16] at this; exact_mod_cast this.symm
      have hTsq : ∀ x, T x ^ 2 = chiV L x ^ 2 := by
        intro x; simp only [hT]; split_ifs <;> ring
      have hmult : ∀ l, ∃ m : ℕ, ∑ x, chi l x * T x = 256 * m := by
        intro l
        obtain ⟨m, hm⟩ := mult_nat (pw hcomm) (pw_add hcomm hsq) l
        refine ⟨m, ?_⟩
        simp only [hTtr] at hm
        exact_mod_cast hm
      have hTx : ∀ x, x ≠ 0 → x ≠ a0 → T x ^ 2 = 0 ∨ T x ^ 2 = 64 := by
        intro x h0 h1
        rw [hTsq, hχ, hτv, if_neg (by push_neg; exact ⟨h0, h1⟩), htrc, if_neg h0]
        rcases heps1 x with e | e <;> rw [e] <;> norm_num
      -- twisting so that `a₀` acts by `-1`
      have hTa0 : T a0 ^ 2 = 256 := by rw [hTsq, hχ, hτv, if_pos (Or.inr rfl)]; norm_num
      obtain ⟨i0, hi0⟩ : ∃ i, a0 i ≠ 0 := by
        by_contra hh'; push_neg at hh'; exact ha0 (funext hh')
      set m : V8 := if T a0 = 16 then Pi.single i0 1 else 0 with hm
      have hchim : chi m a0 * T a0 = -16 := by
        have h2 : T a0 = 16 ∨ T a0 = -16 := by
          have : (T a0 - 16) * (T a0 + 16) = 0 := by nlinarith
          rcases mul_eq_zero.1 this with h' | h'
          · left; linarith
          · right; linarith
        rcases h2 with h' | h'
        · rw [hm, if_pos h', R21.chi_single_self hi0, h']; norm_num
        · rw [hm, if_neg (by rw [h']; norm_num), chi_zero_left, h']; norm_num
      choose n hn using hmult
      have hsq2 : ∀ x, (chi m x * T x) ^ 2 = T x ^ 2 := by
        intro x; rw [mul_pow, sq (chi m x), R20.chi_mul_self, one_mul]
      have hfin := sq_sum_of_code16 (fun x => chi m x * T x) (fun l => n (l + m))
        (fun l => by
          rw [← hn (l + m)]
          refine Finset.sum_congr rfl (fun x _ => ?_)
          rw [chi_add_left]; ring)
        (by simp only [chi_zero, hT0, one_mul])
        (fun x => by
          apply dvd_mul_of_dvd_right
          apply eight_dvd_of_sq
          by_cases h0 : x = 0
          · rw [h0, hT0]; norm_num
          · by_cases h1 : x = a0
            · rw [h1, hTa0]; norm_num
            · rcases hTx x h0 h1 with e | e
              · left; exact e
              · right; left; exact e)
        (fun x hx => by
          by_cases hxa : x = a0
          · show chi m x * T x ≠ 16
            rw [hxa, hchim]; norm_num
          · intro h16
            have := hsq2 x
            change chi m x * T x = 16 at h16
            rw [h16] at this
            rcases hTx x hx hxa with e | e <;> rw [e] at this <;> norm_num at this)
      simp only [hsq2, hTsq, hχ] at hfin
      have hst : ∑ x, (16 + 2 * tauD L x) = 16 * 256 + ∑ x, (trc L rootE8 x + trc L rootE8 (x + a0)) := by
        rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ]
        simp only [hτavg]
        simp [ZMod.card]
      have hshift' : ∑ x, trc L rootE8 (x + a0) = ∑ x, trc L rootE8 x :=
        Equiv.sum_comp (Equiv.addRight a0) (trc L rootE8)
      rw [hst, Finset.sum_add_distrib, hshift', hsumtrc] at hfin
      norm_num at hfin
    · -- Case 1a: `a₀ ∉ W`
      have ha0P : a0 ∉ P := by
        intro h
        apply ha0W
        refine ⟨h, ?_⟩
        rw [abit_eq_zero_iff, ← R21.eps_eq_zero_iff]; exact heps_a0
      have hla0 : ls ⬝ᵥ a0 = 1 := by
        have := hform a0 ha0P
        rw [heps_a0] at this
        have hne : ls ⬝ᵥ a0 ≠ 0 := fun h => by have := this.2 h; norm_num at this
        exact R21.zmod2_one_of_ne hne
      set Q := P ⊔ Submodule.span (ZMod 2) {a0} with hQ
      have hQd : finrank (ZMod 2) Q ≤ 4 := by
        have : finrank (ZMod 2) Q ≤ finrank (ZMod 2) P + 1 := finrank_sup_span_le P a0
        omega
      refine no_quad_off (fun a => Delta L a a) (epsD (Delta L)) hρ.q_add hρ.epsD_add_right Q
        (by omega) ?_
      intro a haQ
      have hPQ : P ≤ Q := le_sup_left
      have ha0Q : a0 ∈ Q := Submodule.mem_sup_right (Submodule.mem_span_singleton_self a0)
      have haP : a ∉ P := fun h => haQ (hPQ h)
      have haa0P : a + a0 ∉ P := by
        intro h; apply haQ
        have : a = (a + a0) - a0 := by abel
        rw [this]; exact Q.sub_mem (hPQ h) ha0Q
      have ha_ne : a ≠ 0 := by rintro rfl; exact haQ Q.zero_mem
      have haa0_ne : a + a0 ≠ 0 := fun h => haQ (by rw [eq_of_add_eq_zero' h]; exact ha0Q)
      have hsum1 : R21.eps F a + R21.eps F (a + a0) = 1 := by
        have h1a := hform a haP
        have h2a := hform (a + a0) haa0P
        rw [dotProduct_add, hla0] at h2a
        rcases zmod2_eq_zero_or_one (ls ⬝ᵥ a) with h | h
        · rw [h] at h1a h2a
          have e1 : R21.eps F a = 1 := h1a.2 rfl
          have e2 : R21.eps F (a + a0) = 0 := by
            rcases heps1 (a + a0) with e | e
            · exact e
            · exact absurd (h2a.1 e) (by decide)
          rw [e1, e2]; norm_num
        · rw [h] at h1a h2a
          have e1 : R21.eps F a = 0 := by
            rcases heps1 a with e | e
            · exact e
            · exact absurd (h1a.1 e) (by decide)
          have e2 : R21.eps F (a + a0) = 1 := h2a.2 (by decide)
          rw [e1, e2]; norm_num
      have hτ8 : tauD L a = 8 := by
        have := hτavg a
        rw [htrc a, htrc (a + a0), if_neg ha_ne, if_neg haa0_ne] at this
        linarith
      rcases zmod2_eq_zero_or_one (Delta L a a) with hq | hq
      · exfalso
        have := hτ0 a hq
        rw [hτ8] at this
        exact no_sq32 (chiV L a) (by linarith)
      · exact hq
  · push_neg at hc
    set L' := extAction L tau0 (hinv_tau0 L hL) hc with hL'
    set F' := extFixed F tau0 (hinv_tau0 L hL) hc with hF'
    have hm : ∀ a, tauD L a - sigH L a = -8 ∨ tauD L a - sigH L a = 24 := by
      intro a
      rw [← trc_case2 L hL hc a]
      have hne : (Fin.snoc a 1 : Fin (8 + 1) → ZMod 2) ≠ 0 := by
        intro h
        have := congrFun h (Fin.last 8)
        rw [Fin.snoc_last] at this
        exact one_ne_zero this
      have h := trc_eq_E8 L' F' (Fin.snoc a 1) hne
      by_cases hz : TypeZero F' (Fin.snoc a 1)
      · left; exact h.1 hz
      · right; exact h.2 hz
    refine case2_contra (trc L rootE8) (sigH L) ls hls0 hA0 ?_ ?_ htrc0
      (sum_chi_sigH_nonneg L) ?_ (dvd_sum_chi_sigH L hL) ?_
    · rw [hA, R21.sum_chi, if_neg hls0, hls]; norm_num
    · intro l hl0 hlls
      rw [hA, R21.sum_chi, if_neg hl0]
      rcases hoth l hl0 hlls with h | h <;> rw [h] <;> norm_num
    · intro l
      have e : ∑ a, chi l a * trc L rootE8 a =
          ∑ a, chi l a * tauD L a + ∑ a, chi l a * sigH L a := by
        simp only [hsplit, mul_add, Finset.sum_add_distrib]
      rw [e]; linarith [sum_chi_tauD_nonneg L l]
    · intro a
      rw [hsplit]
      have := hm a
      rcases this with h | h
      · left; linarith
      · right; linarith

end Frame

/-! ### The affine `(8, 3)` hypothesis -/

/-- **`AffH83`**: no rank-8 lifted action on a rank-8 Gram matrix has a 3-dimensional affine
radical of its anomaly bit.  The linear case is `h83_target`; the affine case is
`main_frame83` after transport to `E8` and frame conjugation. -/
theorem affH83_proof (hE8 : R14.E8RankBound) : AffH83 := by
  intro Γ L F P hr hP3
  by_cases hall : ∀ p ∈ P, abit F p = 0
  · have hW := kerSub_radical Γ L F P hr
    rw [kerSub_eq_of_all Γ L F P hr hall] at hW
    exact R28.no_exceptional Γ L F P hW hP3
  push_neg at hall
  obtain ⟨p0, hp0, hne⟩ := hall
  have h1 : abit F p0 = 1 := (abit_cases F p0).resolve_left hne
  obtain ⟨Pm, hPm, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet Pm hdet hPm
  have hab1 : abit (transFixed E F) = abit F := abit_trans E F
  obtain ⟨E2, hE2⟩ := exists_frame_conj (transAction E L)
  have hab2 : abit (transFixed E2 (transFixed E F)) = abit F := by
    rw [abit_trans E2 (transFixed E F), hab1]
  refine main_frame83 (transAction E2 (transAction E L)) (transFixed E2 (transFixed E F)) hE2 P
    (by rw [hab2]; exact hr) hP3 hp0 (by rw [hab2]; exact h1)

end R30
end B905.LatticeL

/-- **Statement L on `E8^t` for every `t` (local verification).** The block-preserving case
holds on any number of blocks (`R29.blockPresL_all_of_affH83'` with `R30.affH83_proof`), and
the general-`t` assembly with `R19.e8RankBound` gives Statement L on every block lattice of
rank-8 even unimodular blocks. -/
theorem B905.LatticeL.R30.blockPresL_all (f : ℕ) : B905.LatticeL.R15.BlockPresL f :=
  B905.LatticeL.R29.blockPresL_all_of_affH83'
    (B905.LatticeL.R30.affH83_proof B905.LatticeL.R19.e8RankBound) f

theorem B905.LatticeL.R30.LHoldsOnBlocks8_all (t : ℕ) : B905.LatticeL.R9.LHoldsOnBlocks8 t :=
  B905.LatticeL.R19.LHoldsOnBlocks8_of_blockPres t (fun f _ => B905.LatticeL.R30.blockPresL_all f)
