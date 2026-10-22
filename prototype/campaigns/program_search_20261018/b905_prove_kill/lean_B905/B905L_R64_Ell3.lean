import B905L_R64_Cocycle
import B905L_R64_OddDecomp


/-!
# Round 64 (part 3): deficiency one, the nonsingular-line case `ℓ₃`

Setting as in `B905L_R63_DefectOne`: `L` type zero, `|K| = 2^k`, `c = 2k + 2`, `8 ∣ c`,
`M = {x : G x mod 2 ∈ τ(K)}`. Let `y ∈ M^♯ ∖ M` and suppose every half-projection of `M` lies in
`Ň = M + ℤ y` (case `ℓ₃` of the R63 §3 analysis, where `⟨y, y⟩ ≡ 2 (mod 4)`; the argument below
does not use the residue of `⟨y, y⟩`).

* `lineSub_orth_even`, `lineSub_stable_even`: `Ň` is 2-self-dual and half-projector stable
  (R63's argument, without the singularity of `y`).
* `coupling_M`: for every `v ∈ M` with half-projection `p`, `4 ∣ ⟨p, p⟩ + 2 b_a(p)`
  (R58's coupling, extended from toral vectors to all of `M`).
* **`bit_one_of_odd_pair`**: if `x, n ∈ Ň` have norms `≢ 0 (mod 4)`, `S_a x = x` and
  `S_a n = −n`, then the phase bit `b_a(x)` is `1` (because `x = π_a(x + n)` with `x + n ∈ M`).
* `bit_add`: `a ↦ b_a(x)` is additive on the elements fixing `x` (`phase_cocycle`,
  `bitOf_add_cases`).
* **`L_of_defectOne_line`**: hence the odd characters of `Ň` span a space of dimension `≤ 2`, the
  even ones have pieces of rank `≥ 8` (and divisible by 8), so `e ≤ c/8 + 1` and `8 r ≤ 5 c`.
-/

open Matrix

namespace B905.LatticeL
namespace R64

open K11 R63

variable {c r : ℕ}

section Ell3

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- `M + ℤ y` is 2-self-dual for every `y ∈ M^♯ ∖ M` (deficiency one); no singularity needed. -/
lemma lineSub_orth_even (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hyT : redHom Γ y ∉ R39.toralSub L) :
    (bform Γ).orthogonal (lineSub Γ L y) = lineSub Γ L y := by
  have hTs : Singular Γ (R39.toralSub L) := toral_singular Γ L F hT
  have hyT' : ∀ u ∈ R39.toralSub L, bform Γ (redHom Γ y) u = 0 := by
    intro u hu
    obtain ⟨m, rfl⟩ := redHom_surjective Γ u
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd]
    exact hyd m hu
  have hiso := iso_sup_span (bform Γ) (bform_symm Γ) (R39.toralSub L)
    (fun u hu w hw => hTs.bform_eq_zero hu hw) hyT' (bform_self Γ _)
  have hle : lineSub Γ L y ≤ (bform Γ).orthogonal (lineSub Γ L y) := by
    intro w hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro u hu
    exact hiso u hu w hw
  symm
  apply Submodule.eq_of_le_of_finrank_eq hle
  have h1 := finrank_add_finrank_orth Γ (lineSub Γ L y)
  have h2 := lineSub_finrank Γ L hk hyT
  omega

/-- **Stability of `M + ℤ y`** (deficiency one, any `y ∈ M^♯`): if `(1 + S_a)/2` maps `M` into
`M + ℤ y`, it maps `M + ℤ y` into itself. -/
theorem lineSub_stable_even (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (a : Fin r → ZMod 2)
    (hline : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ w : Fin c → ℤ, ∃ n : ℤ, redHom Γ w ∈ R39.toralSub L ∧
        v + L.S a *ᵥ v = (2 : ℤ) • (w + n • y)) :
    ∀ v, redHom Γ v ∈ lineSub Γ L y →
      ∃ p, redHom Γ p ∈ lineSub Γ L y ∧ v + L.S a *ᵥ v = (2 : ℤ) • p := by
  set T := R39.toralSub L with hTdef
  set U := lineSub Γ L y with hUdef
  have hTU : T ≤ U := le_sup_left
  have hyU : redHom Γ y ∈ U := Submodule.mem_sup_right (Submodule.mem_span_singleton_self _)
  have hMst : ∀ v, redHom Γ v ∈ T → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p := by
    intro v hv
    obtain ⟨w, n, hw, he⟩ := hline v hv
    refine ⟨w + n • y, ?_, he⟩
    rw [map_add, redHom_zsmul]
    exact U.add_mem (hTU hw) (U.smul_mem _ hyU)
  by_cases hyT : redHom Γ y ∈ T
  · intro v hv
    rcases (mem_lineSub_iff Γ L y v).1 hv with h | h
    · exact hMst v h
    · obtain ⟨pm, hpm, hem⟩ := hMst (v + y) h
      obtain ⟨py, hpy, hey⟩ := hMst y hyT
      refine ⟨pm - py, by rw [map_sub]; exact U.sub_mem hpm hpy, ?_⟩
      rw [smul_sub, ← hem, ← hey, Matrix.mulVec_add]
      abel
  have hUorth : (bform Γ).orthogonal U = U := lineSub_orth_even Γ L F hT hk hc y hyd hyT
  -- the half-projection of `y`
  have hyst : ∃ p, redHom Γ p ∈ U ∧ y + L.S a *ᵥ y = (2 : ℤ) • p := by
    set S := L.S a with hSdef
    have h4M : ∀ m, redHom Γ m ∈ T → (4 : ℤ) ∣ (y + S *ᵥ y) ⬝ᵥ (Γ.G *ᵥ m) := by
      intro m hm
      obtain ⟨w, n, hw, he⟩ := hline m hm
      have e1 : (y + S *ᵥ y) ⬝ᵥ (Γ.G *ᵥ m) = y ⬝ᵥ (Γ.G *ᵥ (m + S *ᵥ m)) := by
        rw [add_dotProduct, R58.inner_S_swap Γ L a y m, ← hSdef, Matrix.mulVec_add,
          dotProduct_add]
      rw [e1, he, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, Matrix.mulVec_add,
        dotProduct_add, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
      obtain ⟨q, hq⟩ := hyd w hw
      obtain ⟨q', hq'⟩ := R58.two_dvd_norm Γ y
      rw [hq, hq']
      exact ⟨q + n * q', by ring⟩
    have hred0 : redHom Γ (y + S *ᵥ y) = 0 := by
      funext i
      have h := h4M ((2 : ℤ) • Pi.single i 1) (by rw [redHom_two_smul]; exact T.zero_mem)
      rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, dot_single_eq] at h
      have h2 : (2 : ℤ) ∣ (Γ.G *ᵥ (y + S *ᵥ y)) i := by
        obtain ⟨q, hq⟩ := h
        exact ⟨q, by linarith⟩
      rw [redHom_apply]
      exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 h2
    obtain ⟨p, hp⟩ := eq_two_smul_of_redHom_zero Γ _ hred0
    refine ⟨p, ?_, hp⟩
    rw [← hUorth, LinearMap.BilinForm.mem_orthogonal_iff]
    intro u hu
    obtain ⟨x, rfl⟩ := redHom_surjective Γ u
    show bform Γ (redHom Γ x) (redHom Γ p) = 0
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd, dot_G_comm]
    have hpM : ∀ m, redHom Γ m ∈ T → (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ m) := by
      intro m hm
      obtain ⟨q, hq⟩ := h4M m hm
      rw [hp, smul_dotProduct, smul_eq_mul] at hq
      exact ⟨q, by linarith⟩
    have hpy : (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ y) := by
      have hfix : S *ᵥ p = p := R58.half_fixed Γ L a y p hp
      have hy' : y = (2 : ℤ) • p - S *ᵥ y := by rw [← hp]; abel
      have e : p ⬝ᵥ (Γ.G *ᵥ (S *ᵥ y)) = p ⬝ᵥ (Γ.G *ᵥ y) := by
        rw [← R58.inner_S_swap Γ L a p y, ← hSdef, hfix]
      have e2 : p ⬝ᵥ (Γ.G *ᵥ y) = 2 * (p ⬝ᵥ (Γ.G *ᵥ p)) - p ⬝ᵥ (Γ.G *ᵥ y) := by
        conv_lhs => rw [hy']
        rw [Matrix.mulVec_sub, dotProduct_sub, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, e]
      obtain ⟨q, hq⟩ := R58.two_dvd_norm Γ p
      exact ⟨q, by linarith⟩
    rcases (mem_lineSub_iff Γ L y x).1 hu with h | h
    · exact hpM x h
    · have h1 := hpM (x + y) h
      rw [Matrix.mulVec_add, dotProduct_add] at h1
      exact (dvd_add_left hpy).1 h1
  intro v hv
  rcases (mem_lineSub_iff Γ L y v).1 hv with h | h
  · exact hMst v h
  · obtain ⟨pm, hpm, hem⟩ := hMst (v + y) h
    obtain ⟨py, hpy, hey⟩ := hyst
    refine ⟨pm - py, by rw [map_sub]; exact U.sub_mem hpm hpy, ?_⟩
    rw [smul_sub, ← hem, ← hey, Matrix.mulVec_add]
    abel


/-- **The coupling on all of `M`.** If every element has type zero, `v ∈ M` and
`v + S_a v = 2 p`, then `4 ∣ ⟨p, p⟩ + 2 b_a(p)`. -/
theorem coupling_M (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) (v p : Fin c → ℤ)
    (hv : redHom Γ v ∈ R39.toralSub L) (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) :
    (4 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p) + 2 * R13.bitOf (phase L a p) := by
  obtain ⟨k, hk, vk, u, hvk, rfl⟩ := R58.toralLattice_decomp Γ L v hv
  obtain ⟨pk, hpk⟩ := R58.toral_half_exists Γ L a k hk vk hvk
  have f1 := (R58.coupling_isotropic Γ L F hT a k k hk hk vk vk pk pk hvk hvk hpk hpk).1
  set S := L.S a with hSdef
  set w := u + S *ᵥ u with hw
  have hpeq : p = pk + w := by
    apply R58.vec_cancel_two
    rw [← hp, smul_add, ← hpk, hw]
    simp only [Matrix.mulVec_add, Matrix.mulVec_smul, smul_add]
    abel
  have hpkfix : S *ᵥ pk = pk := R58.half_fixed Γ L a vk pk hpk
  have hwfix : S *ᵥ w = w := by
    rw [hw, Matrix.mulVec_add, Matrix.mulVec_mulVec, hSdef, R20.S_invol L a, Matrix.one_mulVec,
      add_comm]
  obtain ⟨b1, hb1⟩ := R58.bitOf_phase_add_fixed Γ L a pk w hpkfix hwfix
  obtain ⟨b3, hb3⟩ := R58.bitOf_phase_add_S Γ L a u
  rw [← hSdef, ← hw] at hb3
  rw [← hpeq] at hb1
  have hsw : pk ⬝ᵥ (Γ.G *ᵥ (S *ᵥ u)) = pk ⬝ᵥ (Γ.G *ᵥ u) := by
    rw [← R58.inner_S_swap Γ L a pk u, ← hSdef, hpkfix]
  have hSS : (S *ᵥ u) ⬝ᵥ (Γ.G *ᵥ (S *ᵥ u)) = u ⬝ᵥ (Γ.G *ᵥ u) := R57.inner_S_S Γ L a u u
  have hcomm := R57.inner_comm Γ
  have e : p ⬝ᵥ (Γ.G *ᵥ p) = pk ⬝ᵥ (Γ.G *ᵥ pk) + 4 * (pk ⬝ᵥ (Γ.G *ᵥ u)) +
      2 * (u ⬝ᵥ (Γ.G *ᵥ u)) + 2 * (u ⬝ᵥ (Γ.G *ᵥ (S *ᵥ u))) := by
    rw [hpeq, hw]
    simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
    rw [hsw, hSS, hcomm u pk, hcomm (S *ᵥ u) pk, hsw, hcomm (S *ᵥ u) u]
    ring
  obtain ⟨n0, hn0⟩ := R58.two_dvd_norm Γ u
  obtain ⟨m1, hm1⟩ := f1
  rw [e]
  exact ⟨m1 + pk ⬝ᵥ (Γ.G *ᵥ u) + n0 + u ⬝ᵥ (Γ.G *ᵥ (S *ᵥ u)) + b3 + b1, by
    linear_combination hm1 + 2 * hn0 + 2 * hb1 + 2 * hb3⟩

lemma bitOf_cases' (z : ZMod (2 ^ (r + 1))) : R13.bitOf z = 0 ∨ R13.bitOf z = 1 := by
  unfold R13.bitOf; split_ifs <;> simp

/-- **The key lemma.** Let `x, n ∈ M + ℤ y` have norms `≢ 0 (mod 4)`, with `S_a x = x` and
`S_a n = −n`. Then the phase bit of `a` on `x` is `1`. (Indeed `x + n ∈ M` and
`x = π_a(x + n)`, so the coupling gives `4 ∣ ⟨x, x⟩ + 2 b_a(x)`.) -/
theorem bit_one_of_odd_pair (hT : ∀ a, a ≠ 0 → TypeZero F a) (y : Fin c → ℤ)
    (a : Fin r → ZMod 2) (x n : Fin c → ℤ) (hx : redHom Γ x ∈ lineSub Γ L y)
    (hn : redHom Γ n ∈ lineSub Γ L y) (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x))
    (hn4 : ¬ (4 : ℤ) ∣ n ⬝ᵥ (Γ.G *ᵥ n)) (hxf : L.S a *ᵥ x = x) (hnf : L.S a *ᵥ n = -n) :
    R13.bitOf (phase L a x) = 1 := by
  have hTs : Singular Γ (R39.toralSub L) := toral_singular Γ L F hT
  have hxy : redHom Γ (x + y) ∈ R39.toralSub L := by
    rcases (mem_lineSub_iff Γ L y x).1 hx with h | h
    · exact absurd (hTs.norm_dvd h) hx4
    · exact h
  have hny : redHom Γ (n + y) ∈ R39.toralSub L := by
    rcases (mem_lineSub_iff Γ L y n).1 hn with h | h
    · exact absurd (hTs.norm_dvd h) hn4
    · exact h
  have hm : redHom Γ (x + n) ∈ R39.toralSub L := by
    have e : x + n = (x + y) + (n + y) - (2 : ℤ) • y := by
      rw [two_smul]; abel
    rw [e, map_sub, map_add, redHom_two_smul, sub_zero]
    exact (R39.toralSub L).add_mem hxy hny
  have hp : (x + n) + L.S a *ᵥ (x + n) = (2 : ℤ) • x := by
    rw [Matrix.mulVec_add, hxf, hnf, two_smul]; abel
  have h4 := coupling_M Γ L F hT a (x + n) x hm hp
  rcases bitOf_cases' (phase L a x) with h0 | h1
  · rw [h0, mul_zero, add_zero] at h4
    exact absurd h4 hx4
  · exact h1

/-- The phase bit `a ↦ b_a(x)` is additive on the elements fixing `x`. -/
lemma bit_add (a b : Fin r → ZMod 2) (x : Fin c → ℤ) (ha : L.S a *ᵥ x = x)
    (hb : L.S b *ᵥ x = x) :
    (2 : ℤ) ∣ R13.bitOf (phase L (a + b) x) - R13.bitOf (phase L a x) -
      R13.bitOf (phase L b x) := by
  rw [phase_cocycle Γ L a b x, hb]
  have h := R58.bitOf_add_cases _ _ (R13.phase_fixed_cases Γ L b x hb)
    (R13.phase_fixed_cases Γ L a x ha)
  have e : R13.bitOf (phase L b x + phase L a x) - R13.bitOf (phase L a x) -
      R13.bitOf (phase L b x) = R13.bitOf (phase L b x + phase L a x) -
      R13.bitOf (phase L b x) - R13.bitOf (phase L a x) := by ring
  rw [e]; exact h

/-- Counting: if `S a` is determined by `(f a, g a)`, then `|S(A)| ≤ |f(A)| · |g(A)|`. -/
lemma card_range_le_mul {A X B C : Type*} [Finite A] (S : A → X) (f : A → B)
    (g : A → C) (h : ∀ a b, f a = f b → g a = g b → S a = S b) :
    Nat.card (Set.range S) ≤ Nat.card (Set.range f) * Nat.card (Set.range g) := by
  classical
  let Φ : Set.range S → Set.range f × Set.range g := fun X =>
    (⟨f (Classical.choose X.2), _, rfl⟩, ⟨g (Classical.choose X.2), _, rfl⟩)
  have hΦ : Function.Injective Φ := by
    rintro ⟨X, hX⟩ ⟨Y, hY⟩ hXY
    simp only [Φ, Prod.mk.injEq, Subtype.mk.injEq] at hXY
    have := h _ _ (congrArg Subtype.val hXY.1) (congrArg Subtype.val hXY.2)
    rw [Classical.choose_spec hX, Classical.choose_spec hY] at this
    exact Subtype.ext this
  have := Nat.card_le_card_of_injective Φ hΦ
  rwa [Nat.card_prod] at this

/-- **Deficiency one, the line case.** Let `L` be type zero, `|K| = 2^k`, `c = 2k + 2`, `8 ∣ c`,
and let `y ∈ M^♯ ∖ M` (`⟨y, M⟩ ⊆ 2ℤ`, `G y mod 2 ∉ τ(K)`). If every half-projection of every
`v ∈ M` lies in `M + ℤ y`, then `8 r ≤ 5 c`.

This covers the remaining case `ℓ₃` of R63 (`⟨y, y⟩ ≡ 2 mod 4`); for singular `y` it reproves
`L_of_defectOne_singular_line`. Proof: `Ň = M + ℤ y` is 2-self-dual and half-projector stable,
so it splits into character pieces (`halfProj_odd_decomp`). By `bit_one_of_odd_pair` and
`bit_add`, the subgroup `A_O` on which all odd characters vanish has index `≤ 4`, so the odd
characters contribute at most a factor 4 to `|S(A)|`; the even pieces have rank `≥ 8` and the odd
part has rank `≥ 8`. Hence `|S(A)| ≤ 2^{c/8 + 1}` and `L_of_image_rank_le` applies. -/
theorem L_of_defectOne_line (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hyT : redHom Γ y ∉ R39.toralSub L)
    (hline : ∀ a, ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ w : Fin c → ℤ, ∃ n : ℤ, redHom Γ w ∈ R39.toralSub L ∧
        v + L.S a *ᵥ v = (2 : ℤ) • (w + n • y)) :
    8 * r ≤ 5 * c := by
  classical
  set U := lineSub Γ L y with hUdef
  have hUorth := lineSub_orth_even Γ L F hT hk hc y hyd hyT
  have hUk := lineSub_finrank Γ L hk hyT
  have hN2 : ∀ v ∈ preLat Γ U, ∀ w ∈ preLat Γ U, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v hv w hw
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [cast_dot_eq_bform]
    have hw' : redHom Γ w ∈ (bform Γ).orthogonal U := by rw [hUorth]; exact hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw'
    exact hw' _ hv
  have hidx : Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) ^ 2 = 2 ^ c := by
    rw [card_quot_preLat, hUk, ← pow_mul]; congr 1; omega
  have hproj : ∀ a, ∀ v ∈ preLat Γ U, ∃ w ∈ preLat Γ U, v + L.S a *ᵥ v = (2 : ℤ) • w := by
    intro a v hv
    obtain ⟨p, hp, he⟩ := lineSub_stable_even Γ L F hT hk hc y hyd a (hline a) v hv
    exact ⟨p, hp, he⟩
  obtain ⟨E, O, -, hdet, hE8, hO8, hOx⟩ := halfProj_odd_decomp Γ L.S L.isometry L.S_zero
    L.S_add h8 (preLat Γ U) hN2 hidx hproj
  choose! xo hxo using hOx
  have hval : ∀ z : ZMod 2, z ≠ 0 → z = 1 := by decide
  -- `A_O`: the elements on which every odd character vanishes
  let inAO : (Fin r → ZMod 2) → Prop := fun a => ∀ l ∈ O, l ⬝ᵥ a = 0
  have hfix : ∀ l ∈ O, ∀ b, l ⬝ᵥ b = 0 → L.S b *ᵥ xo l = xo l := by
    intro l hl b hb
    rw [(hxo l hl).2.1 b, charSign, if_pos hb, one_smul]
  have hbit : ∀ l ∈ O, ∀ b, l ⬝ᵥ b = 0 → ¬ inAO b → R13.bitOf (phase L b (xo l)) = 1 := by
    intro l hl b hb hnb
    simp only [inAO, not_forall] at hnb
    obtain ⟨l', hl', hl'b⟩ := hnb
    have hneg : L.S b *ᵥ xo l' = - xo l' := by
      rw [(hxo l' hl').2.1 b, charSign, if_neg hl'b, neg_one_smul]
    exact bit_one_of_odd_pair Γ L F hT y b (xo l) (xo l') (hxo l hl).1 (hxo l' hl').1
      (hxo l hl).2.2 (hxo l' hl').2.2 (hfix l hl b hb) hneg
  have hC1 : ∀ l ∈ O, ∀ a a', l ⬝ᵥ a = 0 → l ⬝ᵥ a' = 0 →
      inAO a ∨ inAO a' ∨ inAO (a + a') := by
    intro l hl a a' ha ha'
    by_contra hcon
    push_neg at hcon
    obtain ⟨h1, h2, h3⟩ := hcon
    have haa' : l ⬝ᵥ (a + a') = 0 := by rw [dotProduct_add, ha, ha', add_zero]
    have hb := bit_add Γ L a a' (xo l) (hfix l hl a ha) (hfix l hl a' ha')
    rw [hbit l hl _ haa' h3, hbit l hl a ha h1, hbit l hl a' ha' h2] at hb
    omega
  -- the two coordinate maps
  let fE : (Fin r → ZMod 2) → (E → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  let fO : (Fin r → ZMod 2) → (O → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hfOadd : ∀ a b, fO (a + b) = fO a + fO b := by
    intro a b; funext l; simp only [fO, Pi.add_apply, dotProduct_add]
  have hfO0 : ∀ a, inAO a → fO a = fO 0 := by
    intro a ha; funext l; simp only [fO, dotProduct_zero]; exact ha l l.2
  have hfOinv : ∀ a b, inAO (a + b) → fO a = fO b := by
    intro a b hab
    funext l
    have h := hab l l.2
    rw [dotProduct_add] at h
    show (l : Fin r → ZMod 2) ⬝ᵥ a = (l : Fin r → ZMod 2) ⬝ᵥ b
    have key : ∀ u v : ZMod 2, u + v = 0 → u = v := by decide
    exact key _ _ h
  have hcount := card_range_le_mul L.S fE fO (fun a b h1 h2 => hdet a b
    (fun l hl => congrFun h1 ⟨l, hl⟩) (fun l hl => congrFun h2 ⟨l, hl⟩))
  have hfE : Nat.card (Set.range fE) ≤ 2 ^ E.card := by
    have := Nat.card_le_card_of_injective (fun x : Set.range fE => x.1) Subtype.val_injective
    rwa [Nat.card_eq_fintype_card (α := E → ZMod 2), Fintype.card_fun, ZMod.card,
      Fintype.card_coe] at this
  by_cases hO : O.Nonempty
  · -- `|f_O(A)| ≤ 4`
    obtain ⟨l0, hl0⟩ := hO
    obtain ⟨a2, ha2⟩ : ∃ a2, ∀ a, l0 ⬝ᵥ a ≠ 0 → l0 ⬝ᵥ (a + a2) = 0 := by
      by_cases h : ∃ a2, l0 ⬝ᵥ a2 ≠ 0
      · obtain ⟨a2, h2⟩ := h
        refine ⟨a2, fun a ha => ?_⟩
        rw [dotProduct_add, hval _ ha, hval _ h2]; decide
      · push_neg at h
        exact ⟨0, fun a ha => absurd (h a) ha⟩
    obtain ⟨a1, ha1⟩ : ∃ a1, ∀ a, l0 ⬝ᵥ a = 0 → inAO a ∨ inAO (a + a1) := by
      by_cases h : ∃ a1, l0 ⬝ᵥ a1 = 0 ∧ ¬ inAO a1
      · obtain ⟨a1, h1, h1'⟩ := h
        refine ⟨a1, fun a ha => ?_⟩
        rcases hC1 l0 hl0 a a1 ha h1 with h | h | h
        · exact Or.inl h
        · exact absurd h h1'
        · exact Or.inr h
      · push_neg at h
        exact ⟨0, fun a ha => Or.inl (h a ha)⟩
    have case0 : ∀ a, l0 ⬝ᵥ a = 0 → fO a = fO 0 ∨ fO a = fO a1 := by
      intro a ha
      rcases ha1 a ha with h | h
      · exact Or.inl (hfO0 a h)
      · exact Or.inr (hfOinv a a1 h)
    let g : Fin 4 → (O → ZMod 2) := ![fO 0, fO a1, fO a2, fO (a1 + a2)]
    have hsub : Set.range fO ⊆ Set.range g := by
      rintro _ ⟨a, rfl⟩
      by_cases ha : l0 ⬝ᵥ a = 0
      · rcases case0 a ha with h | h
        · exact ⟨0, h.symm⟩
        · exact ⟨1, h.symm⟩
      · rcases case0 (a + a2) (ha2 a ha) with h | h
        · refine ⟨2, ?_⟩
          show fO a2 = fO a
          have h' := hfOinv a a2 (by
            intro l hl
            have := congrFun h ⟨l, hl⟩
            simpa [fO] using this)
          exact h'.symm
        · refine ⟨3, ?_⟩
          show fO (a1 + a2) = fO a
          rw [hfOadd] at h ⊢
          funext l
          have hl := congrFun h l
          simp only [Pi.add_apply] at hl ⊢
          rw [← hl, add_assoc, CharTwo.add_self_eq_zero, add_zero]
    have hg : Nat.card (Set.range fO) ≤ 4 := by
      have h1 := Nat.card_mono (Set.finite_range g) hsub
      have h2 := Nat.card_le_card_of_surjective (Set.rangeFactorization g)
        Set.rangeFactorization_surjective
      rw [Nat.card_eq_fintype_card (α := Fin 4), Fintype.card_fin] at h2
      omega
    have hO8' := hO8 ⟨l0, hl0⟩
    apply R59.L_of_image_rank_le (E.card + 2) h8 (by omega) Γ L F hT
    calc Nat.card (Set.range L.S) ≤ Nat.card (Set.range fE) * Nat.card (Set.range fO) := hcount
      _ ≤ 2 ^ E.card * 4 := Nat.mul_le_mul hfE hg
      _ = 2 ^ (E.card + 2) := by rw [pow_add]; norm_num
  · rw [Finset.not_nonempty_iff_eq_empty] at hO
    have hg : Nat.card (Set.range fO) ≤ 1 := by
      have h := Nat.card_le_card_of_surjective (fun _ : Unit => (⟨fO 0, 0, rfl⟩ : Set.range fO))
        (by
          rintro ⟨_, a, rfl⟩
          refine ⟨(), Subtype.ext ?_⟩
          funext l
          exact (Finset.eq_empty_iff_forall_notMem.1 hO _ l.2).elim)
      rwa [Nat.card_unique (α := Unit)] at h
    apply R59.L_of_image_rank_le E.card h8 (by omega) Γ L F hT
    calc Nat.card (Set.range L.S) ≤ Nat.card (Set.range fE) * Nat.card (Set.range fO) := hcount
      _ ≤ 2 ^ E.card * 1 := Nat.mul_le_mul hfE hg
      _ = 2 ^ E.card := mul_one _

end Ell3

end R64
end B905.LatticeL
