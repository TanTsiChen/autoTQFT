import B905L_R35_TypeZero24

/-!
# Round 35 (part 4): Statement L on the Niemeier lattice `D24⁺`, and the charge-24 reduction

* `code_boundN`: the abstract code bound of `R33.code_bound` in any dimension `N` with
  `32 ≤ N` and `16 ∣ N` (conclusion `r ≤ 5N/16`, via `B905.semispin_bound` / `liu_bound`).
* For a type-zero lifted action `L` on `D24⁺` we apply `code_boundN` (`N = 48`) to the
  48-dimensional projective vector representation `rhoV24 L`:
  - traces: `trace_rhoV24` and `typeZero_chiV` give `16 ∣ tr ρ(a)` for `a ≠ 0` with `q(a) = 0`;
  - scalars: `scalar_struct` shows that a nonzero element acting by a scalar is the glue-sign
    element (`S = 1`, `t = 2^r e₂₃`), hence unique, and `not_typeZero_pair` then forces `q ≡ 0`.
* Main results: `rank_le_fifteen_D24`, `LOnD24_holds`, `LOnE8cube_holds`, and the reduction
  `LHoldsAt_twentyfour_of` of `LHoldsAt 24` to the remaining 22 Niemeier lattices.
-/

open Matrix

namespace B905.LatticeL
namespace R35

/-! ## The code bound in dimension `N` -/

section CodeN

open R20 R21 R25 R33

/-! ### The weighted code of a family of multiplicities -/

lemma div_gcd_dvd_ofN {d k w : ℕ} (hd : d = 2 ^ k) (h : 8 ∣ d * w) : 8 / Nat.gcd 8 d ∣ w := by
  subst hd
  rcases (show k = 0 ∨ k = 1 ∨ k = 2 ∨ 3 ≤ k by omega) with h0 | h0 | h0 | h0
  · subst h0; simpa using h
  · subst h0; norm_num at h ⊢; omega
  · subst h0; norm_num at h ⊢; omega
  · have e : Nat.gcd 8 (2 ^ k) = 8 := by
      obtain ⟨j, rfl⟩ := Nat.exists_eq_add_of_le h0
      rw [pow_add]; exact Nat.gcd_eq_left (dvd_mul_right _ _)
    rw [e]; simp

/-- **The code of a multiplicity function.**  Positions: `N l / d` copies of each character `l`;
the word of `(x, c)` is `l ↦ l·x + c`. -/
theorem code_existsN {Nn : ℕ} {m : ℕ} (N : (Fin m → ZMod 2) → ℕ) {d : ℕ} (hd0 : 0 < d)
    (hd : ∀ l, d ∣ N l) (hsum : ∑ l, N l = Nn) :
    ∃ Φ : ((Fin m → ZMod 2) × ZMod 2) →ₗ[ZMod 2] (Fin (Nn / d) → ZMod 2),
      (∀ v, d * weight (Φ v) = ∑ l, N l * (if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0)) ∧
      (∀ v, Φ v = 0 → ∀ l, N l ≠ 0 → l ⬝ᵥ v.1 + v.2 = 0) := by
  classical
  have hcard : Fintype.card (Σ l : (Fin m → ZMod 2), Fin (N l / d)) = Nn / d := by
    rw [Fintype.card_sigma]
    simp only [Fintype.card_fin]
    have h1 : d * ∑ l, N l / d = Nn := by
      rw [Finset.mul_sum, ← hsum]
      exact Finset.sum_congr rfl (fun l _ => Nat.mul_div_cancel' (hd l))
    rw [← h1, Nat.mul_div_cancel_left _ hd0]
  set e : Fin (Nn / d) ≃ (Σ l : (Fin m → ZMod 2), Fin (N l / d)) :=
    (Fintype.equivFinOfCardEq hcard).symm with he
  let Φ : ((Fin m → ZMod 2) × ZMod 2) →ₗ[ZMod 2] (Fin (Nn / d) → ZMod 2) :=
    { toFun := fun v p => (e p).1 ⬝ᵥ v.1 + v.2
      map_add' := by
        intro v w; funext p
        simp only [Prod.fst_add, Prod.snd_add, dotProduct_add, Pi.add_apply]; ring
      map_smul' := by
        intro c v; funext p
        simp only [Prod.smul_fst, Prod.smul_snd, dotProduct_smul, Pi.smul_apply, smul_eq_mul,
          RingHom.id_apply]; ring }
  refine ⟨Φ, fun v => ?_, fun v hv l hl => ?_⟩
  · have hw : weight (Φ v) = ∑ l, N l / d * (if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0) := by
      unfold weight
      rw [Finset.card_filter]
      rw [show (∑ p : Fin (Nn / d), if Φ v p ≠ 0 then 1 else 0) =
          ∑ j : (Σ l : (Fin m → ZMod 2), Fin (N l / d)),
            (if j.1 ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0) from
        Fintype.sum_equiv e _ _ (fun p => rfl)]
      rw [Fintype.sum_sigma]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rw [Fintype.sum_congr _ (fun _ => if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0) (fun y => rfl),
        Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul]
    rw [hw, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    rw [← mul_assoc, Nat.mul_div_cancel' (hd l)]
  · have hpos : 0 < N l / d := Nat.div_pos (Nat.le_of_dvd (Nat.pos_of_ne_zero hl) (hd l)) hd0
    have := congrFun hv (e.symm ⟨l, ⟨0, hpos⟩⟩)
    simpa [Φ] using this



/-! ### The code bound -/

lemma arith_r_leN {r M u X : ℕ} (h1 : M ≤ r) (h2 : u = r - M)
    (h3 : 2 * (u / 2) + u % 2 + (M + 1) ≤ X + 1) : r ≤ X := by
  omega

section CodeBound

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}
  (hρ : IsProjRep ρ Δ) {Nn : ℕ}
include hρ

lemma sum_rank_natN (hn : Fintype.card n = Nn) :
    ∑ l, (projL (piR hρ) l).rank = Nn := by
  have h := sum_rank_projL (piR_add hρ) (piR_zero hρ)
  rw [hn] at h
  exact_mod_cast h

lemma trace_piR_eqN (hn : Fintype.card n = Nn)
    (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    (piR hρ x).trace = (((Nn : ℤ) - 2 * ((∑ l, (projL (piR hρ) l).rank *
      (if l ⬝ᵥ x ≠ 0 then 1 else 0) : ℕ) : ℤ) : ℤ) : ℂ) := by
  rw [trace_pi_eq (piR_add hρ) (piR_zero hρ)]
  have hchi : ∀ l, (chi l x : ℂ) * ((projL (piR hρ) l).rank : ℂ) =
      ((projL (piR hρ) l).rank : ℂ) - 2 * (((projL (piR hρ) l).rank *
        (if l ⬝ᵥ x ≠ 0 then 1 else 0) : ℕ) : ℂ) := by
    intro l
    unfold chi
    split_ifs with h1 h2 <;> first | exact absurd h1 h2 | push_cast <;> ring
  rw [Finset.sum_congr rfl (fun l _ => hchi l), Finset.sum_sub_distrib, ← Finset.mul_sum]
  have h := sum_rank_projL (piR_add hρ) (piR_zero hρ)
  rw [hn] at h
  rw [h]
  push_cast
  ring

lemma eight_dvd_SN (hn : Fintype.card n = Nn) (h16 : 16 ∣ Nn)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    8 ∣ ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0) := by
  by_cases hx : x = 0
  · subst hx
    simp
  have ha : lc (hvec hρ) x ≠ 0 := by
    intro h
    exact hx (lc_inj hρ (h.trans (lc_zero hρ).symm))
  obtain ⟨t, ht, h16⟩ := htr _ ha (lc_mem hρ x).1
  obtain ⟨c, hc⟩ := piR_sign hρ x
  have h1 := trace_piR_eqN hρ hn x
  rw [hc, Matrix.trace_smul, ht, smul_eq_mul] at h1
  set S := ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0)
  rcases zmod2_eq_zero_or_one c with h | h
  · rw [h, sgnC_zero, one_mul] at h1
    have h2 : t = Nn - 2 * (S : ℤ) := by exact_mod_cast h1
    omega
  · rw [h, sgnC_one, neg_one_mul] at h1
    have h2 : -t = Nn - 2 * (S : ℤ) := by exact_mod_cast h1
    omega

lemma eight_dvd_weightN (hn : Fintype.card n = Nn) (h16 : 16 ∣ Nn)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t) {d : ℕ}
    {Φ : ((Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) × ZMod 2) →ₗ[ZMod 2]
      (Fin (Nn / d) → ZMod 2)}
    (hΦ : ∀ v, d * weight (Φ v) = ∑ l, (projL (piR hρ) l).rank *
      (if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0)) (v) : 8 ∣ d * weight (Φ v) := by
  rw [hΦ]
  obtain ⟨x, c⟩ := v
  have hS := eight_dvd_SN hρ hn h16 htr x
  rcases zmod2_eq_zero_or_one c with h | h
  · subst h; simpa using hS
  · subst h
    have hsum := sum_rank_natN hρ hn
    have e : ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x + 1 ≠ 0 then 1 else 0) +
        ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0) = Nn := by
      rw [← Finset.sum_add_distrib, ← hsum]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rcases zmod2_eq_zero_or_one (l ⬝ᵥ x) with h | h <;> rw [h] <;>
        simp [show (1 : ZMod 2) + 1 = 0 by decide]
    simp only at e ⊢
    omega

/-- **The code bound in dimension `N`** (`32 ≤ N`, `16 ∣ N`; the case `N = 32` is
`R33.code_bound`). A projective representation of `F₂^r` on an `N`-dimensional space which
preserves a symmetric form `G`, has traces divisible by 16 on nonzero elements with `q = 0`,
has at most one nonzero scalar element, and has `q ≡ 0` whenever it has one, satisfies
`r ≤ 5N/16`. -/
theorem code_boundN (hn : Fintype.card n = Nn) (h32 : 32 ≤ Nn) (h16 : 16 ∣ Nn) (G : Matrix n n ℂ) (hG2 : G * G = 1)
    (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (hscal : ∀ a b (c c' : ℂ), a ≠ 0 → b ≠ 0 → ρ a = c • 1 → ρ b = c' • 1 → a = b)
    (hz : ∀ z (c : ℂ), z ≠ 0 → ρ z = c • 1 → ∀ a, Δ a a = 0) : r ≤ 5 * Nn / 16 := by
  classical
  set M := Module.finrank (ZMod 2) (radQ hρ) with hMdef
  have hsum := sum_rank_natN hρ hn
  have hMr := finrank_radQ_le hρ
  -- a kernel vector gives a scalar element
  have hkerscal : ∀ (x : Fin M → ZMod 2) (c : ZMod 2),
      (∀ l, (projL (piR hρ) l).rank ≠ 0 → l ⬝ᵥ x + c = 0) →
      (x = 0 → c = 0) ∧ (x ≠ 0 → lc (hvec hρ) x ≠ 0 ∧ ∃ c' : ℂ, ρ (lc (hvec hρ) x) = c' • 1) := by
    intro x c hk
    have hp := piR_scalar_of_ker hρ x c hk
    refine ⟨fun hx => ?_, fun hx => ⟨fun h => hx (lc_inj hρ (h.trans (lc_zero hρ).symm)), ?_⟩⟩
    · subst hx
      rw [piR_zero] at hp
      exact smul_one_inj (n := n) (u := c) (v := 0) (by rw [← hp, sgnC_zero, one_smul])
    · obtain ⟨c0, hc0⟩ := rho_eq_sign hρ x
      exact ⟨sgnC c0 * sgnC c, by rw [hc0, hp, smul_smul]⟩
  have hdom : Module.finrank (ZMod 2) ((Fin M → ZMod 2) × ZMod 2) = M + 1 := by
    rw [Module.finrank_prod, Module.finrank_fin_fun, Module.finrank_self]
  by_cases hS : ∃ z, ∃ c : ℂ, z ≠ 0 ∧ ρ z = c • 1
  · -- special case: `q ≡ 0`, the radical is everything
    obtain ⟨z, c, hz0, hzc⟩ := hS
    have hq0 := hz z c hz0 hzc
    have htop : radQ hρ = ⊤ := by
      rw [Submodule.eq_top_iff']
      intro a
      refine ⟨hq0 a, fun b => ?_⟩
      have := hρ.q_add a b
      rw [hq0, hq0, hq0, zero_add, zero_add] at this
      exact this.symm
    have hM : M = r := by
      rw [hMdef, htop, finrank_top, Module.finrank_fin_fun]
    obtain ⟨Φ, hΦ, hker⟩ := code_existsN (fun l => (projL (piR hρ) l).rank) (d := 1)
      (by norm_num) (fun l => one_dvd _) hsum
    have hTE : TriplyEven (LinearMap.range Φ) := by
      rintro v ⟨w, rfl⟩
      simpa using eight_dvd_weightN hρ hn h16 htr hΦ w
    have hliu := liu_bound (LinearMap.range Φ) hTE
    have hrn := LinearMap.finrank_range_add_finrank_ker Φ
    rw [hdom] at hrn
    -- the kernel has dimension at most one
    have hk1 : Module.finrank (ZMod 2) (LinearMap.ker Φ) ≤ 1 := by
      by_cases hbot : LinearMap.ker Φ = ⊥
      · rw [hbot, finrank_bot]; omega
      obtain ⟨w0, hw0, hw0ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hbot
      have hle : LinearMap.ker Φ ≤ Submodule.span (ZMod 2) {w0} := by
        intro w hw
        by_cases hw' : w = 0
        · rw [hw']; exact Submodule.zero_mem _
        suffices w = w0 by rw [this]; exact Submodule.subset_span rfl
        obtain ⟨x, c⟩ := w
        obtain ⟨x0, c0⟩ := w0
        have k1 := hkerscal x c (hker _ hw)
        have k0 := hkerscal x0 c0 (hker _ hw0)
        have hx : x ≠ 0 := fun h => hw' (by rw [h, k1.1 h]; rfl)
        have hx0 : x0 ≠ 0 := fun h => hw0ne (by rw [h, k0.1 h]; rfl)
        obtain ⟨ha, c1, hc1⟩ := k1.2 hx
        obtain ⟨ha0, c2, hc2⟩ := k0.2 hx0
        have hxx : x = x0 := lc_inj hρ (hscal _ _ c1 c2 ha ha0 hc1 hc2)
        subst hxx
        have p1 := piR_scalar_of_ker hρ x c (hker _ hw)
        have p0 := piR_scalar_of_ker hρ x c0 (hker _ hw0)
        rw [smul_one_inj (n := n) (p1.symm.trans p0)]
      have := Submodule.finrank_mono hle
      have h2 := finrank_span_singleton (K := ZMod 2) hw0ne
      omega
    omega
  · -- generic case: the code map is injective
    push_neg at hS
    set u := r - M with hu
    set d := 2 ^ (u / 2 + u % 2) with hd
    have hdN : ∀ l, d ∣ (projL (piR hρ) l).rank := fun l =>
      two_pow_dvd_of_sq (rank_dvd hρ G hG2 hiso l)
    have hd0 : 0 < d := by rw [hd]; positivity
    clear_value d
    have hdNn : d ∣ Nn := by
      rw [← hsum]; exact Finset.dvd_sum (fun l _ => hdN l)
    obtain ⟨Φ, hΦ, hker⟩ := code_existsN (fun l => (projL (piR hρ) l).rank) hd0 hdN hsum
    have hinj : Function.Injective Φ := by
      rw [← LinearMap.ker_eq_bot, Submodule.eq_bot_iff]
      rintro ⟨x, c⟩ hw
      have k := hkerscal x c (hker _ hw)
      by_cases hx : x = 0
      · rw [hx, k.1 hx]; rfl
      · obtain ⟨ha, c1, hc1⟩ := k.2 hx
        exact absurd hc1 (hS _ c1 ha)
    have hfr := LinearMap.finrank_range_of_inj hinj
    rw [hdom] at hfr
    have hD : ∀ v : Fin (Nn / d) → ZMod 2, v ∈ LinearMap.range Φ →
        (8 / Nat.gcd 8 d) ∣ B905.weight v := by
      rintro v ⟨w, rfl⟩
      exact div_gcd_dvd_ofN hd (eight_dvd_weightN hρ hn h16 htr hΦ w)
    have hb := B905.semispin_bound Nn (u / 2) (u % 2) d h32 h16
      (Nat.le_of_lt_succ (Nat.mod_lt _ (by norm_num))) hd hdNn (LinearMap.range Φ) hD
    rw [hfr] at hb
    exact arith_r_leN hMr hu hb

end CodeBound

end CodeN

open K11 R13 R16 R20 R21 R24 R25

variable {r : ℕ} {L : LiftedAction d24G r}

/-! ### Scalar elements of the vector representation -/

lemma psi_ne_zero' (x : ZMod (2 ^ (r + 1 + 1))) : psi r x ≠ 0 := by
  intro h
  have := AddChar.map_add_eq_mul (psi r) x (-x)
  rw [add_neg_cancel, AddChar.map_zero_eq_one, h, zero_mul] at this
  exact one_ne_zero this

lemma psi_inj' {x y : ZMod (2 ^ (r + 1 + 1))} (h : psi r x = psi r y) : x = y :=
  ZMod.injective_stdAddChar h

lemma scalar_sig (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) (p : Fin 24 × Bool) :
    sig24 (L.S a) p = p := by
  by_contra hne
  have := congrFun (congrFun h (sig24 (L.S a) p)) p
  unfold rhoV24 at this
  rw [if_pos rfl, Matrix.smul_apply, Matrix.one_apply, if_neg hne, smul_zero] at this
  exact psi_ne_zero' _ this

lemma scalar_S (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) : L.S a = 1 := by
  have hS := hL24 L a
  have hSb : Sbm24 (L.S a) = 1 := by
    ext i j
    rw [Sbm24_apply hS, Matrix.one_apply]
    obtain ⟨h1, h2⟩ := (sig24_fixed_iff _ j false).1 (scalar_sig a c h (j, false))
    rw [h1, h2]
  have hx : ∀ x, L.S a *ᵥ x = x := fun x =>
    dBm_mulVec_inj (by rw [dBm_mulVec_S hS, hSb, one_mulVec])
  ext i j
  have := congrFun (hx (Pi.single j 1)) i
  simpa [Matrix.one_apply, Pi.single_apply] using this

lemma scalar_diag (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) (p : Fin 24 × Bool) :
    psi r (Qm24 L a (fvec24 p)) = c := by
  have := congrFun (congrFun h p) p
  unfold rhoV24 at this
  rw [if_pos (scalar_sig a c h p).symm, Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul,
    mul_one] at this
  exact this

lemma scalar_oo (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) :
    (∀ k, oo24 L a k = oo24 L a 0) ∧ 2 * oo24 L a 0 = 0 ∧ psi r (oo24 L a 0) = c := by
  have hf : ∀ k, fvec24 (k, false) = Pi.single k 1 := fun k => by simp [fvec24, bsgn]
  have ht : ∀ k, fvec24 (k, true) = -Pi.single k 1 := fun k => by simp [fvec24, bsgn]
  have hpos : ∀ k, psi r (oo24 L a k) = c := fun k => by
    rw [← Qm24_single, ← hf]; exact scalar_diag a c h _
  have hneg : ∀ k, psi r (-oo24 L a k) = c := fun k => by
    rw [← Qm24_single, ← Qm24_neg, ← ht]; exact scalar_diag a c h _
  refine ⟨fun k => psi_inj' ((hpos k).trans (hpos 0).symm), ?_, hpos 0⟩
  have e : psi r (2 * oo24 L a 0) = psi r 0 := by
    rw [two_mul, AddChar.map_add_eq_mul, AddChar.map_zero_eq_one]
    calc psi r (oo24 L a 0) * psi r (oo24 L a 0) = psi r (oo24 L a 0) * psi r (-oo24 L a 0) := by
          rw [hpos 0, hneg 0]
      _ = 1 := by rw [← AddChar.map_add_eq_mul, add_neg_cancel, AddChar.map_zero_eq_one]
  exact psi_inj' e

lemma scalar_Qm (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) (X : Fin 24 → ℤ) :
    Qm24 L a X = ((∑ i, X i : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo24 L a 0 := by
  have hq : quadUp (0 : Matrix (Fin 24) (Fin 24) ℤ) X = 0 := by simp [quadUp]
  unfold Qm24
  rw [scalar_S a c h, Bt24_one, hq, emb_zero, add_zero]
  simp_rw [(scalar_oo a c h).1]
  push_cast
  rw [Finset.sum_mul]

lemma dbl_zero' : K11.dbl r 0 = 0 := by
  have := K11.dbl_intCast (r := r) 0
  simpa using this

lemma scalar_Pm (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) {x : Fin 24 → ℤ}
    (hx : IsD24 x) : Pm24 L a x = 0 := by
  apply K11.dbl_injective
  rw [← Qm24_std24 a hx, dbl_zero', scalar_Qm a c h]
  have h4 := z_sum x
  have h2 := two_std24 hx
  have hs : ∑ i, (dBm *ᵥ x) i = 2 * ∑ i, std24 x i := by
    rw [← h2, Finset.mul_sum]; rfl
  rw [hs] at h4
  obtain ⟨m, hm⟩ : (2 : ℤ) ∣ ∑ i, std24 x i := by omega
  rw [hm]
  push_cast
  rw [mul_comm (2 : ZMod (2 ^ (r + 1 + 1))) _, mul_assoc, (scalar_oo a c h).2.1, mul_zero]

lemma scalar_phase (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) {x : Fin 24 → ℤ}
    (hx : IsD24 x) : ∑ i, L.t a i * ((x i : ℤ) : ZMod (2 ^ (r + 1))) = 0 := by
  have := scalar_Pm a c h hx
  unfold Pm24 phase at this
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

/-- **Scalar elements.** A nonzero element acting on `ℂ^48` by a scalar is the glue-sign element:
it fixes `D24⁺` pointwise and its translation part is `2^r e₁₅`. -/
theorem scalar_struct (a : Fin r → ZMod 2) (ha : a ≠ 0) (c : ℂ) (h : rhoV24 L a = c • 1) :
    L.S a = 1 ∧ L.t a = fun i => if i = 23 then (2 ^ r : ZMod (2 ^ (r + 1))) else 0 := by
  have hS := scalar_S a c h
  have hoff : ∀ i, i ≠ 23 → L.t a i = 0 := by
    intro i hi
    have := scalar_phase a c h (x := Pi.single i 1) (by simp [IsD24, hi.symm])
    simpa [Pi.single_apply] using this
  have h15 : 2 * L.t a 23 = 0 := by
    have := scalar_phase a c h (x := Pi.single 23 2) (by simp [IsD24])
    simp only [Pi.single_apply] at this
    simpa [mul_comm] using this
  refine ⟨hS, ?_⟩
  have hne : L.t a 23 ≠ 0 := by
    intro h0
    apply ha
    apply L.faithful a hS
    funext i
    by_cases hi : i = 23
    · rw [hi, h0]; rfl
    · exact hoff i hi
  funext i
  by_cases hi : i = 23
  · rw [if_pos hi, hi]; exact two_pow_of_two_mul h15 hne
  · rw [if_neg hi]; exact hoff i hi

lemma scalar_q (a : Fin r → ZMod 2) (c : ℂ) (h : rhoV24 L a = c • 1) : Delta24 L a a = 0 := by
  obtain ⟨-, h2, hc⟩ := scalar_oo a c h
  have hcc : c * c = 1 := by
    rw [← hc, ← AddChar.map_add_eq_mul, ← two_mul, h2, AddChar.map_zero_eq_one]
  have hsq := (rhoV24_projRep (L := L)).sq a
  rw [h, smul_mul_smul_comm, Matrix.one_mul, hcc, one_smul] at hsq
  apply smul_one_inj (n := Fin 24 × Bool)
  rw [← hsq, sgnC_zero, one_smul]

/-! ### Statement L on `D24⁺` -/

/-- **Statement L on `D24⁺`**: every type-zero lifted action on `D24⁺` has `r ≤ 15`. -/
theorem rank_le_fifteen_D24 (L : LiftedAction d24G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : r ≤ 15 := by
  have hρ := rhoV24_projRep (L := L)
  suffices h : r ≤ 5 * 48 / 16 by norm_num at h; exact h
  refine code_boundN hρ card_idx48 (by norm_num) (by norm_num) G48 G48_sq (rhoV24_iso (L := L))
    ?_ ?_ ?_
  · intro a ha hq
    refine ⟨chiV24 L a, trace_rhoV24 a hq, typeZero_chiV F a hq (hT a ha)⟩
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
    have hq1 : Delta24 L a a = 1 := by
      rcases zmod2_eq_zero_or_one (Delta24 L a a) with h | h
      · exact absurd h hq
      · exact h
    have ha : a ≠ 0 := by
      intro h0; rw [h0, R33.q_zero hρ] at hq1; exact zero_ne_one hq1
    have haz : a + z ≠ 0 := by
      intro h0
      have : a = z := by
        calc a = a + (z + z) := by rw [vadd_self_zero, add_zero]
          _ = (a + z) + z := by rw [add_assoc]
          _ = z := by rw [h0, zero_add]
      rw [this, hqz] at hq1; exact zero_ne_one hq1
    exact not_typeZero_pair F a hSz htz hq1 ⟨hT a ha, hT (a + z) haz⟩

/-- **`LOnD24` holds**: Statement L on `D24⁺` (`8 r ≤ 120` for every type-zero lifted action). -/
theorem LOnD24_holds : LOnD24 := by
  intro r _ L F hT
  have := rank_le_fifteen_D24 L F hT
  omega

/-! ## Charge 24: the `E8³` and `D24⁺` cases, and what remains -/

/-- **Statement L on `E8 ⊕ E8 ⊕ E8`**: on every block-diagonal rank-24 Gram matrix with three
rank-8 blocks, every type-zero lifted action (including those permuting the summands) has
`8 r ≤ 120`. -/
theorem LOnE8cube_holds (hE8 : R14.E8RankBound) (Γ : GramData (8 * 3))
    (hblk : R9.IsBlockGram8 Γ.G) (r : ℕ) (hr : r ≤ 48) : R13.LHoldsFor Γ.G r :=
  fun L F hT => R31.lHoldsOnBlocks8_all hE8 3 r (by norm_num) hr Γ hblk L F hT

/-- **The open part of Statement L at charge 24**: Statement L for every rank-24 even
unimodular lattice which is neither integrally equivalent to an `E8³` block lattice nor to
`D24⁺`. (By the Niemeier classification these are the remaining 22 Niemeier lattices, including
the Leech lattice; the classification itself is not formalized here.) -/
def Remaining24 : Prop :=
  ∀ Γ : GramData (8 * 3),
    (¬ ∃ Γ' : GramData (8 * 3), R9.IsBlockGram8 Γ'.G ∧ Nonempty (R13.IntEquiv Γ.G Γ'.G)) →
    IsEmpty (R13.IntEquiv Γ.G d24G) → ∀ r : ℕ, r ≤ 48 → R13.LHoldsFor Γ.G r

/-- **Reduction of `LHoldsAt 24`** to the lattices other than `E8³` and `D24⁺`. -/
theorem LHoldsAt_twentyfour_of (hE8 : R14.E8RankBound) (hR : Remaining24) : LHoldsAt 24 := by
  intro r _ _ hr Γ L F hT
  by_cases hB : ∃ Γ' : GramData (8 * 3), R9.IsBlockGram8 Γ'.G ∧
      Nonempty (R13.IntEquiv Γ.G Γ'.G)
  · obtain ⟨Γ', hblk, ⟨E⟩⟩ := hB
    exact (R13.LHoldsFor_transport E r).2 (LOnE8cube_holds hE8 Γ' hblk r hr) L F hT
  · by_cases hD : Nonempty (R13.IntEquiv Γ.G d24G)
    · obtain ⟨E⟩ := hD
      exact (R13.LHoldsFor_transport (Γ' := D24plus) E r).2 (LOnD24_holds r hr) L F hT
    · exact hR Γ hB (not_nonempty_iff.1 hD) r hr L F hT

/-- Given `E8RankBound`, `LHoldsAt 24` is **equivalent** to the open part `Remaining24`. -/
theorem LHoldsAt_twentyfour_iff (hE8 : R14.E8RankBound) : LHoldsAt 24 ↔ Remaining24 :=
  ⟨fun h Γ _ _ r hr L F hT => h r (by norm_num) (by norm_num) hr Γ L F hT,
    LHoldsAt_twentyfour_of hE8⟩

/-! ### Splitting the open part: lattices with roots, and the rootless (Leech) case -/

/-- The open part restricted to lattices **with roots** (some vector of norm `2`). -/
def RootCase24 : Prop :=
  ∀ Γ : GramData (8 * 3), (∃ x : Fin (8 * 3) → ℤ, x ⬝ᵥ (Γ.G *ᵥ x) = 2) →
    (¬ ∃ Γ' : GramData (8 * 3), R9.IsBlockGram8 Γ'.G ∧ Nonempty (R13.IntEquiv Γ.G Γ'.G)) →
    IsEmpty (R13.IntEquiv Γ.G d24G) → ∀ r : ℕ, r ≤ 48 → R13.LHoldsFor Γ.G r

/-- The **rootless case** (by the Niemeier classification, only the Leech lattice): Statement L
for every rank-24 even unimodular lattice without vectors of norm `2`. -/
def LeechCase24 : Prop :=
  ∀ Γ : GramData 24, (∀ x : Fin 24 → ℤ, x ⬝ᵥ (Γ.G *ᵥ x) ≠ 2) →
    ∀ r : ℕ, r ≤ 48 → R13.LHoldsFor Γ.G r

theorem remaining24_of_cases (hRoot : RootCase24) (hLeech : LeechCase24) : Remaining24 := by
  intro Γ hB hD r hr
  by_cases hx : ∃ x : Fin (8 * 3) → ℤ, x ⬝ᵥ (Γ.G *ᵥ x) = 2
  · exact hRoot Γ hx hB hD r hr
  · push_neg at hx
    exact hLeech Γ hx r hr

/-- `LHoldsAt 24` from `E8RankBound`, the lattices-with-roots case and the rootless case. -/
theorem LHoldsAt_twentyfour_of_cases (hE8 : R14.E8RankBound) (hRoot : RootCase24)
    (hLeech : LeechCase24) : LHoldsAt 24 :=
  LHoldsAt_twentyfour_of hE8 (remaining24_of_cases hRoot hLeech)

/-! ### The Round 35 target -/

/-- **Open**: Statement L on the rank-24 even unimodular lattices other than `E8³` and `D24⁺`
(the remaining Niemeier lattices with roots, and the Leech lattice). -/
theorem remaining24 (hE8 : R14.E8RankBound) : Remaining24 := by
  sorry

/-- **Round 35 target: Statement L at charge 24.** Everything except `remaining24` is proved:
the `E8³` case (`LOnE8cube_holds`) and the `D24⁺` case (`LOnD24_holds`). -/
theorem LHoldsAt_twentyfour (hE8 : R14.E8RankBound) : LHoldsAt 24 :=
  LHoldsAt_twentyfour_of hE8 (remaining24 hE8)

end R35
end B905.LatticeL
