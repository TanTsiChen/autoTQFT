import B905L_R35_Main

/-!
# Round 36 (part 3): the code bound with an anomaly radical

`R33.code_bound` / `R35.code_boundN` bound the rank of a projective representation of `F₂^r`
on `ℂ^32` whose traces are divisible by `16` (type zero).  Here the traces are only assumed
divisible by `8`, with an **anomaly bit** `τ` (`τ(a) = 0` iff `16 ∣ tr ρ(a)` when `q(a) = 0`), and
a subspace `P` with `τ(x + p) = τ(x)` for all `x` and `p ∈ P` (an anomaly radical).

`rad_code_bound`: `r + dim P ≤ 21`, provided `dim P ≤ 10`, there is at most one nonzero scalar
element `z`, and `τ(a + z) = τ(a) + q(a)` whenever such a `z` exists.

Proof.  Let `R` be the `q = 0` radical (`dim M`), `u = r − M`, `d = 2^⌈u/2⌉` (it divides every
isotypic multiplicity), and let `Φ` be the weighted code of `R × F₂` (length `32/d`).  The
weights satisfy `4 ∣ d·wt` and `τ = 0 ⟺ 8 ∣ d·wt`.  Put `C = im Φ` and `D = Φ((P ∩ R) × F₂)`.
For `g ∈ D`, `p ∈ C`: `4 ∣ d·wt(g ∗ p)`.
* `u = 0`: `C` is doubly even and `D` is `4`-orthogonal to it; the master bound gives
  `dim C + dim D ≤ 20`.
* `u ∈ {1, 2}`: `D ⊆ C^⊥`, so `dim C + dim D ≤ 16`.
* `u ≥ 3`: the code has length `≤ 8`; without a scalar `r ≤ 11` (and `dim P ≤ 10`); with a scalar
  `P ⊆ R` and `r + dim P ≤ u + 2·32/d ≤ 20`.
-/

open Matrix

namespace B905.LatticeL
namespace R36

open R20 R21 R25 R33 R35 Module

section PairOrth

/-- Two codes `C`, `D` such that every `g ∗ p` (`g ∈ D`, `p ∈ C`) has even weight satisfy
`dim C + dim D ≤ n`. -/
lemma pair_orth_bound {n : ℕ} (C D : Submodule (ZMod 2) (Fin n → ZMod 2))
    (h : ∀ g ∈ D, ∀ p ∈ C, 2 ∣ B905.weight (g * p)) :
    finrank (ZMod 2) C + finrank (ZMod 2) D ≤ n := by
  have hle : D ≤ B905.dotB.orthogonal C := by
    intro v hv
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro w hw
    change B905.dotB _ _ = 0
    rw [B905.dotB_eq_weight]
    obtain ⟨k, hk⟩ := h v hv w hw
    rw [mul_comm w v, hk, Nat.cast_mul]
    have : ((2 : ℕ) : ZMod 2) = 0 := by decide
    rw [this, zero_mul]
  have h2 := Submodule.finrank_mono hle
  have h3 := LinearMap.BilinForm.finrank_add_finrank_orthogonal
    (B905.dotB_isRefl : (B905.dotB : LinearMap.BilinForm (ZMod 2) (Fin n → ZMod 2)).IsRefl) C
  rw [B905.dotB_orthogonal_top, inf_bot_eq, finrank_bot, Module.finrank_fintype_fun_eq_card,
    Fintype.card_fin] at h3
  omega

end PairOrth

section RadCode

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}
  (hρ : IsProjRep ρ Δ)

/-- `lc` as a linear map. -/
noncomputable def lcL : (Fin (finrank (ZMod 2) (radQ hρ)) → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) where
  toFun := lc (hvec hρ)
  map_add' x y := by simp [lc, add_smul, Finset.sum_add_distrib]
  map_smul' c x := by simp [lc, smul_smul, Finset.smul_sum]

lemma lcL_apply (x : Fin (finrank (ZMod 2) (radQ hρ)) → ZMod 2) : lcL hρ x = lc (hvec hρ) x := rfl

include hρ in
lemma range_lcL : LinearMap.range (lcL hρ) = radQ hρ := by
  ext a
  constructor
  · rintro ⟨x, rfl⟩; exact lc_mem hρ x
  · intro ha; obtain ⟨x, hx⟩ := lc_surj hρ ha; exact ⟨x, hx⟩

include hρ in
lemma finrank_comap_lcL (P : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    finrank (ZMod 2) (P.comap (lcL hρ)) = finrank (ZMod 2) (P ⊓ radQ hρ : Submodule _ _) := by
  have hinj : Function.Injective (lcL hρ) := lc_inj hρ
  have e := (Submodule.equivMapOfInjective (lcL hρ) hinj (P.comap (lcL hρ))).finrank_eq
  rw [e, Submodule.map_comap_eq, range_lcL, inf_comm]

include hρ in
lemma finrank_le_inf_add (P : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    finrank (ZMod 2) P ≤ finrank (ZMod 2) (P ⊓ radQ hρ : Submodule _ _) +
      (r - finrank (ZMod 2) (radQ hρ)) := by
  have h1 := Submodule.finrank_sup_add_finrank_inf_eq P (radQ hρ)
  have h2 := Submodule.finrank_le (P ⊔ radQ hρ)
  rw [Module.finrank_fin_fun] at h2
  have h3 := finrank_radQ_le hρ
  omega

lemma finrank_prod_top {M : ℕ} (Q : Submodule (ZMod 2) (Fin M → ZMod 2)) :
    finrank (ZMod 2) (Q.prod (⊤ : Submodule (ZMod 2) (ZMod 2))) = finrank (ZMod 2) Q + 1 := by
  have hinj : Function.Injective (LinearMap.prodMap Q.subtype (LinearMap.id : ZMod 2 →ₗ[ZMod 2] ZMod 2)) := by
    rintro ⟨a, b⟩ ⟨a', b'⟩ h
    simp only [LinearMap.prodMap_apply, Submodule.subtype_apply, LinearMap.id_apply,
      Prod.mk.injEq] at h
    exact Prod.ext (Subtype.ext h.1) h.2
  have h := LinearMap.finrank_range_of_inj hinj
  rw [LinearMap.range_prodMap, Submodule.range_subtype, LinearMap.range_id, Module.finrank_prod,
    Module.finrank_self] at h
  exact h

include hρ

set_option maxHeartbeats 1000000 in
/-- **The code bound with an anomaly radical** (dimension `32`). -/
theorem rad_code_bound (hn : Fintype.card n = 32) (G : Matrix n n ℂ) (hG2 : G * G = 1)
    (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G) (τ : (Fin r → ZMod 2) → ZMod 2)
    (htr : ∀ a, Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 8 ∣ t ∧ (τ a = 0 ↔ 16 ∣ t))
    (hscal : ∀ a b (c c' : ℂ), a ≠ 0 → b ≠ 0 → ρ a = c • 1 → ρ b = c' • 1 → a = b)
    (hz : ∀ z (c : ℂ), z ≠ 0 → ρ z = c • 1 → ∀ a, τ (a + z) = τ a + Δ a a)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hP : ∀ x, ∀ p ∈ P, τ (x + p) = τ x)
    (hP10 : finrank (ZMod 2) P ≤ 10) : r + finrank (ZMod 2) P ≤ 21 := by
  classical
  set M := finrank (ZMod 2) (radQ hρ) with hMdef
  have hsum := sum_rank_natN hρ hn
  have hMr := finrank_radQ_le hρ
  -- the anomaly bit on `P`
  have hτ0 : τ 0 = 0 := by
    obtain ⟨t, ht, -, hiff⟩ := htr 0 (q_zero hρ)
    rw [hρ.zero, Matrix.trace_one, hn] at ht
    have : t = 32 := by exact_mod_cast ht.symm
    exact hiff.2 (by rw [this]; norm_num)
  have hτP : ∀ p ∈ P, τ p = 0 := fun p hp => by
    have := hP 0 p hp; rwa [zero_add, hτ0] at this
  set Q := P.comap (lcL hρ) with hQ
  have hQrad : ∀ x, ∀ q ∈ Q, τ (lc (hvec hρ) (x + q)) = τ (lc (hvec hρ) x) := by
    intro x q hq
    rw [← lcL_apply, map_add, lcL_apply, lcL_apply]
    exact hP _ _ hq
  have hQ0 : ∀ q ∈ Q, τ (lc (hvec hρ) q) = 0 := fun q hq => hτP _ hq
  have hPdim := finrank_le_inf_add hρ P
  rw [← finrank_comap_lcL hρ P, ← hQ] at hPdim
  have hQM : finrank (ZMod 2) Q ≤ M := by
    have := Submodule.finrank_le Q
    rwa [Module.finrank_fin_fun] at this
  -- the code
  set u := r - M with hu
  set e := u / 2 + u % 2 with he
  set d := 2 ^ e with hd
  have hdN : ∀ l, d ∣ (projL (piR hρ) l).rank := fun l =>
    two_pow_dvd_of_sq (rank_dvd hρ G hG2 hiso l)
  have hd0 : 0 < d := by rw [hd]; positivity
  have hdNn : d ∣ 32 := by rw [← hsum]; exact Finset.dvd_sum (fun l _ => hdN l)
  have he5 : e ≤ 5 := by
    have : 2 ^ e ∣ 2 ^ 5 := hdNn
    exact (Nat.pow_dvd_pow_iff_le_right (by norm_num)).1 this
  clear_value d
  obtain ⟨Φ, hΦ, hker⟩ := code_existsN (fun l => (projL (piR hρ) l).rank) hd0 hdN hsum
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
  -- the kernel has dimension at most one
  have hk1 : finrank (ZMod 2) (LinearMap.ker Φ) ≤ 1 := by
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
  -- weights
  have hSx : ∀ x : Fin M → ZMod 2,
      4 ∣ ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0) ∧
      (τ (lc (hvec hρ) x) = 0 ↔
        8 ∣ ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0)) := by
    intro x
    obtain ⟨t, ht, h8, hiff⟩ := htr _ (lc_mem hρ x).1
    obtain ⟨c, hc⟩ := piR_sign hρ x
    have h1 := trace_piR_eqN hρ hn x
    rw [hc, Matrix.trace_smul, ht, smul_eq_mul] at h1
    rw [hiff]
    set S := ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0)
    rcases zmod2_eq_zero_or_one c with h | h
    · rw [h, sgnC_zero, one_mul] at h1
      have h2 : t = 32 - 2 * (S : ℤ) := by exact_mod_cast h1
      refine ⟨by omega, ?_⟩
      constructor <;> intro h <;> omega
    · rw [h, sgnC_one, neg_one_mul] at h1
      have h2 : -t = 32 - 2 * (S : ℤ) := by exact_mod_cast h1
      refine ⟨by omega, ?_⟩
      constructor <;> intro h <;> omega
  have hS1 : ∀ x : Fin M → ZMod 2,
      ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x + 1 ≠ 0 then 1 else 0) +
        ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0) = 32 := by
    intro x
    rw [← Finset.sum_add_distrib, ← hsum]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    rcases zmod2_eq_zero_or_one (l ⬝ᵥ x) with h | h <;> rw [h] <;>
      simp [show (1 : ZMod 2) + 1 = 0 by decide]
  have hW : ∀ v : (Fin M → ZMod 2) × ZMod 2, 4 ∣ d * weight (Φ v) ∧
      (τ (lc (hvec hρ) v.1) = 0 ↔ 8 ∣ d * weight (Φ v)) := by
    rintro ⟨x, c⟩
    rw [hΦ]
    obtain ⟨h4, hiff⟩ := hSx x
    rcases zmod2_eq_zero_or_one c with h | h
    · subst h
      simp only [add_zero]
      exact ⟨h4, hiff⟩
    · subst h
      have e1 := hS1 x
      simp only
      rw [hiff]
      refine ⟨by omega, ?_⟩
      constructor <;> intro h <;> omega
  -- the codes `C` and `D`
  set C := LinearMap.range Φ with hCdef
  set D := (Q.prod (⊤ : Submodule (ZMod 2) (ZMod 2))).map Φ with hDdef
  have hpair : ∀ g ∈ D, ∀ p ∈ C, 4 ∣ d * weight (g * p) := by
    rintro _ ⟨⟨q, c'⟩, ⟨hq, -⟩, rfl⟩ _ ⟨⟨x, c⟩, rfl⟩
    have e1 := B905.weight_add_mul (Φ (q, c')) (Φ (x, c))
    rw [← map_add] at e1
    obtain ⟨-, hgiff⟩ := hW (q, c')
    obtain ⟨hp4, hpiff⟩ := hW (x, c)
    obtain ⟨hs4, hsiff⟩ := hW ((q, c') + (x, c))
    have hg8 : 8 ∣ d * weight (Φ (q, c')) := hgiff.1 (hQ0 q hq)
    have hsame : τ (lc (hvec hρ) ((q, c') + (x, c)).1) = τ (lc (hvec hρ) x) := by
      show τ (lc (hvec hρ) (q + x)) = _
      rw [add_comm]; exact hQrad x q hq
    rw [hsame] at hsiff
    have e2 : d * weight (Φ ((q, c') + (x, c))) + 2 * (d * weight (Φ (q, c') * Φ (x, c))) =
        d * weight (Φ (q, c')) + d * weight (Φ (x, c)) := by
      have := congrArg (fun t => d * t) e1
      simp only [mul_add] at this
      rw [← this]; ring
    set A1 := d * weight (Φ ((q, c') + (x, c)))
    set A2 := d * weight (Φ (q, c') * Φ (x, c))
    set A3 := d * weight (Φ (q, c'))
    set A4 := d * weight (Φ (x, c))
    by_cases ht : τ (lc (hvec hρ) x) = 0
    · have := hpiff.1 ht
      have := hsiff.1 ht
      omega
    · have h1 : ¬ 8 ∣ A4 := fun h => ht (hpiff.2 h)
      have h2 : ¬ 8 ∣ A1 := fun h => ht (hsiff.2 h)
      omega
  -- dimensions
  have hdom : finrank (ZMod 2) ((Fin M → ZMod 2) × ZMod 2) = M + 1 := by
    rw [Module.finrank_prod, Module.finrank_fin_fun, Module.finrank_self]
  have hC : finrank (ZMod 2) C + finrank (ZMod 2) (LinearMap.ker Φ) = M + 1 := by
    rw [← hdom]; exact LinearMap.finrank_range_add_finrank_ker Φ
  have hD : finrank (ZMod 2) Q + 1 ≤ finrank (ZMod 2) D + finrank (ZMod 2) (LinearMap.ker Φ) := by
    have h1 : finrank (ZMod 2) D + finrank (ZMod 2) (LinearMap.ker (Φ.domRestrict (Q.prod ⊤))) =
        finrank (ZMod 2) Q + 1 := by
      rw [hDdef, ← LinearMap.range_domRestrict, ← finrank_prod_top]
      exact LinearMap.finrank_range_add_finrank_ker _
    have hk : finrank (ZMod 2) (LinearMap.ker (Φ.domRestrict (Q.prod ⊤))) ≤
        finrank (ZMod 2) (LinearMap.ker Φ) := by
      rw [LinearMap.ker_domRestrict, ← Submodule.finrank_map_subtype_eq]
      exact Submodule.finrank_mono (Submodule.map_comap_le _ _)
    omega
  have hClen : finrank (ZMod 2) C ≤ 32 / d := by
    have := Submodule.finrank_le C
    rwa [Module.finrank_fin_fun] at this
  have hr : r = u + M := by omega
  -- the three regimes
  rcases (show e = 0 ∨ e = 1 ∨ 2 ≤ e by omega) with he0 | he1 | he2
  · -- `u = 0`, `d = 1`: the master bound
    have hd1 : d = 1 := by rw [hd, he0]; rfl
    have hu0 : u = 0 := by omega
    subst hd1
    have hM := B905.master_bound (32 / 1) 1 C D B905.weight_one ⟨fun p _ => one_mul p,
      fun p hp => by
        obtain ⟨v, rfl⟩ := hp
        have := (hW v).1
        rwa [one_mul] at this,
      LinearMap.map_le_range,
      fun g hg p hp => by
        have := hpair g hg p hp
        rwa [one_mul] at this⟩
    norm_num at hM
    omega
  · -- `u ∈ {1, 2}`, `d = 2`: `D ⊆ C^⊥`
    have hd2 : d = 2 := by rw [hd, he1]; rfl
    have hu2 : u ≤ 2 := by omega
    subst hd2
    have hO := pair_orth_bound C D (fun g hg p hp => by
      have := hpair g hg p hp
      omega)
    norm_num at hO
    omega
  · -- `u ≥ 3`: short codes
    have hu2 : u ≤ 2 * e := by omega
    have hClen' : finrank (ZMod 2) C ≤ 32 / 2 ^ e := hClen.trans (le_of_eq (by rw [hd]))
    rcases (show finrank (ZMod 2) (LinearMap.ker Φ) = 0 ∨
        finrank (ZMod 2) (LinearMap.ker Φ) = 1 by omega) with hk0 | hk1'
    · -- no scalar: `r ≤ 11`
      have hb : u + M ≤ 11 := by
        interval_cases e <;> norm_num at hClen' <;> omega
      omega
    · -- a scalar element: `P ⊆ R`
      have hbot : LinearMap.ker Φ ≠ ⊥ := by
        intro h; rw [h, finrank_bot] at hk1'; exact zero_ne_one hk1'
      obtain ⟨w0, hw0, hw0ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hbot
      obtain ⟨x0, c0⟩ := w0
      have k0 := hkerscal x0 c0 (hker _ hw0)
      have hx0 : x0 ≠ 0 := fun h => hw0ne (by rw [h, k0.1 h]; rfl)
      obtain ⟨hz0, cz, hcz⟩ := k0.2 hx0
      have hzz := hz _ cz hz0 hcz
      have hPR : P ≤ radQ hρ := by
        intro p hp
        have hqq : ∀ a, Δ (a + p) (a + p) = Δ a a := by
          intro a
          have h1 := hzz (a + p)
          have h2 := hzz a
          have h3 : τ (a + p + lc (hvec hρ) x0) = τ (a + lc (hvec hρ) x0) := by
            rw [add_right_comm]; exact hP _ _ hp
          rw [h3, h2, hP a p hp] at h1
          exact (add_left_cancel h1).symm
        have hpp : Δ p p = 0 := by
          have := hqq 0; rwa [zero_add, q_zero hρ] at this
        refine ⟨hpp, fun b => ?_⟩
        have h1 := hρ.q_add b p
        rw [hqq b, hpp] at h1
        rw [epsD_comm]
        linear_combination -h1
      have hPQ : finrank (ZMod 2) Q = finrank (ZMod 2) P := by
        rw [finrank_comap_lcL hρ P, inf_eq_left.2 hPR]
      have hb : u + 2 * M ≤ 20 := by
        interval_cases e <;> norm_num at hClen' <;> omega
      omega

end RadCode

end R36
end B905.LatticeL
