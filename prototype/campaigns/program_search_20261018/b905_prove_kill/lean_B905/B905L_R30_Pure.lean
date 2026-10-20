import B905L_R29_AffPair


/-!
# Round 30 (part 1): the combinatorial and Fourier-analytic ingredients of `AffH83`

* `code16`: a doubly-even self-dual binary code of length `16` has no repeated coordinates;
  phrased for the multiplicities `n_l` of a faithful `16`-dimensional representation of `F₂⁸`
  with traces divisible by `8`.  Consequently `∑_x T(x)² = 4096` (`sq_sum_of_code16`).
* `parseval`, `fourier_inv`: Fourier analysis on `F₂⁸`.
* `case2_contra`: the arithmetic obstruction used when the frame involution is not in the action.
* `no_quad_off`: a quadratic function on `F₂⁸` cannot equal `1` off a subspace of dimension `≤ 5`.
* `aff83_struct`: the shape of the anomaly indicator on a rank-8 action with a 3-dimensional
  affine radical on which the anomaly bit is not identically zero.
-/

open Matrix Module

namespace B905.LatticeL
namespace R30

open R20

abbrev V8 := Fin 8 → ZMod 2

lemma chi_eq_one_sub (l x : V8) :
    chi l x = 1 - 2 * (if l ⬝ᵥ x = 0 then 0 else 1) := by
  unfold chi; split_ifs <;> norm_num

lemma cast_bit (u : ZMod 2) : (((if u = 0 then 0 else 1 : ℤ)) : ZMod 2) = u := by
  rcases zmod2_eq_zero_or_one u with h | h <;> subst h <;> decide

section Code
variable (n : V8 → ℕ)

abbrev Idx := Σ l : V8, Fin (n l)

lemma card_idx_eq : (Fintype.card (Idx n) : ℤ) = ∑ l, (n l : ℤ) := by
  simp only [Fintype.card_sigma, Fintype.card_fin, Nat.cast_sum]

lemma sum_idx (f : V8 → ℤ) : ∑ i : Idx n, f i.1 = ∑ l, (n l : ℤ) * f l := by
  rw [Fintype.sum_sigma]; simp

def Mm : Matrix (Idx n) (Fin 8) (ZMod 2) := fun i j => i.1 j

lemma Mm_mulVec (x : V8) (i : Idx n) : (Mm n *ᵥ x) i = i.1 ⬝ᵥ x := rfl

end Code

theorem code16 (n : V8 → ℕ) (hsum : ∑ l, (n l : ℤ) = 16)
    (h8 : ∀ x, (8 : ℤ) ∣ ∑ l, (n l : ℤ) * chi l x)
    (hfaith : ∀ x, x ≠ 0 → ∑ l, (n l : ℤ) * chi l x ≠ 16) : ∀ l, n l ≤ 1 := by
  classical
  by_contra hcon
  push_neg at hcon
  obtain ⟨ν, hν⟩ := hcon
  set T : V8 → ℤ := fun x => ∑ l, (n l : ℤ) * chi l x with hT
  have hcard : Fintype.card (Idx n) = 16 := by
    have := card_idx_eq n; rw [hsum] at this; exact_mod_cast this
  set b : Idx n → V8 → ℤ := fun i x => if i.1 ⬝ᵥ x = 0 then 0 else 1 with hb
  have hTb : ∀ x, T x = 16 - 2 * ∑ i, b i x := by
    intro x
    have e : T x = ∑ i : Idx n, chi i.1 x := (sum_idx n (fun l => chi l x)).symm
    rw [e]
    simp only [chi_eq_one_sub, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ,
      hcard, ← Finset.mul_sum, hb]
    norm_num
  have hb_add : ∀ i x y, b i (x + y) = b i x + b i y - 2 * b i x * b i y := by
    intro i x y
    simp only [hb, dotProduct_add]
    rcases zmod2_eq_zero_or_one (i.1 ⬝ᵥ x) with h1 | h1 <;>
      rcases zmod2_eq_zero_or_one (i.1 ⬝ᵥ y) with h2 | h2 <;> simp only [h1, h2] <;> decide
  have horth : ∀ x y, ∑ i : Idx n, (i.1 ⬝ᵥ x) * (i.1 ⬝ᵥ y) = 0 := by
    intro x y
    have e1 : ∑ i, b i (x + y) = ∑ i, b i x + ∑ i, b i y - 2 * ∑ i, b i x * b i y := by
      rw [Finset.sum_congr rfl (fun i _ => hb_add i x y), Finset.sum_sub_distrib,
        Finset.sum_add_distrib, Finset.mul_sum]
      simp only [mul_assoc]
    have hx := h8 x; have hy := h8 y; have hxy := h8 (x + y)
    change (8 : ℤ) ∣ T x at hx; change (8 : ℤ) ∣ T y at hy; change (8 : ℤ) ∣ T (x + y) at hxy
    rw [hTb] at hx hy hxy
    have hev : (2 : ℤ) ∣ ∑ i, b i x * b i y := by
      obtain ⟨k1, hk1⟩ := hx; obtain ⟨k2, hk2⟩ := hy; obtain ⟨k3, hk3⟩ := hxy
      refine ⟨2 - k1 - k2 + k3, ?_⟩
      linarith
    have hcast : ((∑ i, b i x * b i y : ℤ) : ZMod 2) = ∑ i : Idx n, (i.1 ⬝ᵥ x) * (i.1 ⬝ᵥ y) := by
      push_cast
      refine Finset.sum_congr rfl (fun i _ => ?_)
      simp only [hb]
      rw [cast_bit, cast_bit]
    rw [← hcast]
    exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 hev
  set M := (Mm n).mulVecLin with hM
  set φ := (Mm n)ᵀ.mulVecLin with hφ
  have hMinj : Function.Injective M := by
    rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
    intro x hx
    by_contra hx0
    apply hfaith x hx0
    change T x = 16
    rw [hTb]
    have : ∀ i, b i x = 0 := by
      intro i
      have := congrFun hx i
      simp only [hM, Matrix.mulVecLin_apply, Mm_mulVec, Pi.zero_apply] at this
      simp [hb, this]
    simp [this]
  have hrM : finrank (ZMod 2) (LinearMap.range M) = 8 := by
    rw [LinearMap.finrank_range_of_inj hMinj]; simp
  have hrφ : finrank (ZMod 2) (LinearMap.range φ) = 8 := by
    have h1 : (Mm n)ᵀ.rank = (Mm n).rank := Matrix.rank_transpose _
    unfold Matrix.rank at h1
    rw [hφ, h1, ← hM, hrM]
  have hkφ : finrank (ZMod 2) (LinearMap.ker φ) = 8 := by
    have := LinearMap.finrank_range_add_finrank_ker φ
    rw [hrφ, Module.finrank_fintype_fun_eq_card, hcard] at this
    omega
  have hle : LinearMap.range M ≤ LinearMap.ker φ := by
    rintro _ ⟨x, rfl⟩
    rw [LinearMap.mem_ker]
    funext j
    simp only [hφ, hM, Matrix.mulVecLin_apply, Pi.zero_apply]
    rw [Matrix.mulVec, dotProduct]
    have := horth (Pi.single j 1) x
    rw [← this]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    simp only [Matrix.transpose_apply, Mm, Mm_mulVec]
    rw [dotProduct_single, mul_one]
  have heq : LinearMap.range M = LinearMap.ker φ :=
    Submodule.eq_of_le_of_finrank_eq hle (by rw [hrM, hkφ])
  have h2 : 2 ≤ n ν := hν
  set i0 : Idx n := ⟨ν, ⟨0, by omega⟩⟩ with hi0
  set i1 : Idx n := ⟨ν, ⟨1, by omega⟩⟩ with hi1
  have hi01 : i0 ≠ i1 := by simp [hi0, hi1]
  set J : Idx n → ZMod 2 := Pi.single i0 1 + Pi.single i1 1 with hJ
  have hJk : J ∈ LinearMap.ker φ := by
    rw [LinearMap.mem_ker]
    funext j
    simp only [hφ, Matrix.mulVecLin_apply, Pi.zero_apply, Matrix.mulVec, dotProduct,
      Matrix.transpose_apply, Mm, hJ, Pi.add_apply, mul_add, Finset.sum_add_distrib]
    simp only [Pi.single_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
      if_true, hi0, hi1]
    exact CharTwo.add_self_eq_zero _
  rw [← heq] at hJk
  obtain ⟨x, hx⟩ := hJk
  have hbx : ∀ i, b i x = if i = i0 ∨ i = i1 then 1 else 0 := by
    intro i
    have := congrFun hx i
    simp only [hM, Matrix.mulVecLin_apply, Mm_mulVec] at this
    simp only [hb, this, hJ, Pi.add_apply, Pi.single_apply]
    by_cases h0 : i = i0
    · subst h0; simp [hi01]
    · by_cases h1 : i = i1
      · subst h1; simp [h0]
      · simp [h0, h1]
  have hsb : ∑ i, b i x = 2 := by
    simp only [hbx]
    rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul, mul_one]
    have : Finset.univ.filter (fun i => i = i0 ∨ i = i1) = {i0, i1} := by
      ext i; simp
    rw [this, Finset.card_pair hi01]; norm_num
  have h8x := h8 x
  change (8 : ℤ) ∣ T x at h8x
  rw [hTb, hsb] at h8x
  norm_num at h8x


/-! ### Fourier analysis on `F₂⁸` -/

lemma chi_zero_left (a : V8) : chi 0 a = 1 := by
  unfold chi; rw [zero_dotProduct, if_pos rfl]

lemma sum_chi_l (a : V8) : ∑ l : V8, chi l a = if a = 0 then 256 else 0 := by
  rw [R29.sum_chi_left]; norm_num

lemma vadd_self (a : V8) : a + a = 0 := R29.vadd_self_zero' a

/-- Fourier inversion. -/
lemma fourier_inv (g : V8 → ℤ) (y : V8) :
    ∑ l, chi l y * ∑ x, chi l x * g x = 256 * g y := by
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  have e : ∀ x, ∑ l, chi l y * (chi l x * g x) = (if x + y = 0 then 256 else 0) * g x := by
    intro x
    rw [← sum_chi_l, Finset.sum_mul]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    rw [chi_add]; ring
  simp only [e]
  rw [Finset.sum_eq_single y]
  · rw [if_pos (vadd_self y)]
  · intro x _ hx
    rw [if_neg]
    · ring
    intro h; apply hx
    have : x = x + y + y := by rw [add_assoc, vadd_self, add_zero]
    rw [this, h, zero_add]
  · simp

/-- Parseval. -/
lemma parseval (g : V8 → ℤ) : ∑ l, (∑ x, chi l x * g x) ^ 2 = 256 * ∑ x, g x ^ 2 := by
  have h1 : ∀ l, (∑ x, chi l x * g x) ^ 2 = ∑ y, chi l y * g y * ∑ x, chi l x * g x := by
    intro l; rw [sq, Finset.sum_mul]
  simp only [h1]
  rw [Finset.sum_comm]
  have e : ∀ y, ∑ l, chi l y * g y * ∑ x, chi l x * g x = g y * (256 * g y) := by
    intro y
    rw [← fourier_inv g y, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun l _ => by ring)
  rw [Finset.sum_congr rfl (fun y _ => e y), Finset.mul_sum]
  refine Finset.sum_congr rfl (fun y _ => by ring)

/-- **The square sum of a faithful `16`-dimensional representation with traces in `8ℤ`.** -/
theorem sq_sum_of_code16 (T : V8 → ℤ) (n : V8 → ℕ) (hn : ∀ l, ∑ x, chi l x * T x = 256 * n l)
    (h0 : T 0 = 16) (h8 : ∀ x, (8 : ℤ) ∣ T x) (hf : ∀ x, x ≠ 0 → T x ≠ 16) :
    ∑ x, T x ^ 2 = 4096 := by
  have hinv : ∀ y, T y = ∑ l, (n l : ℤ) * chi l y := by
    intro y
    have := fourier_inv T y
    simp only [hn] at this
    have e : ∑ l, chi l y * (256 * (n l : ℤ)) = 256 * ∑ l, (n l : ℤ) * chi l y := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl (fun l _ => by ring)
    rw [e] at this; linarith
  have hsum : ∑ l, (n l : ℤ) = 16 := by
    have := hinv 0; simp only [chi_zero, mul_one] at this; linarith
  have hle := code16 n hsum (fun x => by rw [← hinv]; exact h8 x)
    (fun x hx => by rw [← hinv]; exact hf x hx)
  have hp := parseval T
  simp only [hn] at hp
  have e : ∀ l, (256 * (n l : ℤ)) ^ 2 = 65536 * n l := by
    intro l
    rcases Nat.le_one_iff_eq_zero_or_eq_one.1 (hle l) with h | h <;> rw [h] <;> norm_num
  simp only [e, ← Finset.mul_sum, hsum] at hp
  linarith

/-! ### The arithmetic obstruction when the frame involution is not in the action -/

lemma zmod2_solve {b : ZMod 2} (h : (1 : ZMod 2) = 1 + 1 + b) : b = 1 := by
  revert b h; decide

theorem case2_contra (trc σ : V8 → ℤ) (ls : V8) (hls : ls ≠ 0)
    (hA0 : ∑ a, chi 0 a * trc a = 2304) (hAs : ∑ a, chi ls a * trc a = 4096)
    (hAo : ∀ l, l ≠ 0 → l ≠ ls → ∑ a, chi l a * trc a = 0 ∨ ∑ a, chi l a * trc a = 256)
    (htrc0 : trc 0 = 248) (hσ : ∀ l, 0 ≤ ∑ a, chi l a * σ a)
    (hτ : ∀ l, ∑ a, chi l a * σ a ≤ ∑ a, chi l a * trc a)
    (hdvd : ∀ l, (256 : ℤ) ∣ ∑ a, chi l a * σ a)
    (hg : ∀ a, trc a - 2 * σ a = -8 ∨ trc a - 2 * σ a = 24) : False := by
  set A : V8 → ℤ := fun l => ∑ a, chi l a * trc a with hA
  set B : V8 → ℤ := fun l => ∑ a, chi l a * σ a with hB
  set g : V8 → ℤ := fun a => trc a - 2 * σ a with hgdef
  have hG : ∀ l, ∑ a, chi l a * g a = A l - 2 * B l := by
    intro l
    simp only [hgdef, hA, hB, mul_sub, Finset.sum_sub_distrib, Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl (fun a _ => by ring)
  have hp := parseval g
  simp only [hG] at hp
  have hg2 : ∀ a, g a ^ 2 = 16 * g a + 192 := by
    intro a
    rcases hg a with h | h <;> simp only [hgdef] <;> rw [h] <;> norm_num
  have hsg : ∑ a, g a = A 0 - 2 * B 0 := by
    rw [← hG 0]; simp only [chi_zero_left, one_mul]
  have hsumA : ∑ l, A l = 256 * 248 := by
    have := fourier_inv trc 0
    simp only [chi_zero, one_mul] at this
    rw [htrc0] at this; exact this
  have hBA : ∀ l, B l ≤ A l := hτ
  have hB0 : ∀ l, 0 ≤ B l := hσ
  have hoff : ∀ l, l ≠ 0 → l ≠ ls → (A l - 2 * B l) ^ 2 - 256 * A l = 0 := by
    intro l h0 hs
    have h1 := hBA l; have h2 := hB0 l
    obtain ⟨k, hk⟩ := hdvd l
    change B l = 256 * k at hk
    rcases hAo l h0 hs with h | h
    · change A l = 0 at h
      have : B l = 0 := by linarith
      rw [h, this]; norm_num
    · change A l = 256 at h
      have hk0 : 0 ≤ k := by linarith
      have hk1 : k ≤ 1 := by linarith
      interval_cases k <;> rw [h, hk] <;> norm_num
  have hsplit : ∑ l, ((A l - 2 * B l) ^ 2 - 256 * A l) =
      ((A 0 - 2 * B 0) ^ 2 - 256 * A 0) + ((A ls - 2 * B ls) ^ 2 - 256 * A ls) :=
    Fintype.sum_eq_add 0 ls (Ne.symm hls) (fun l ⟨h0, hs⟩ => hoff l h0 hs)
  have htot : ∑ l, (A l - 2 * B l) ^ 2 = ∑ l, ((A l - 2 * B l) ^ 2 - 256 * A l) + 256 * ∑ l, A l := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun l _ => by ring)
  have hg2s : ∑ a, g a ^ 2 = 16 * ∑ a, g a + 192 * 256 := by
    simp only [hg2, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ]
    simp [ZMod.card]
  rw [htot, hsplit, hsumA, hg2s, hsg] at hp
  have e0 : A 0 = 2304 := hA0
  have es : A ls = 4096 := hAs
  rw [e0, es] at hp
  obtain ⟨k0, hk0⟩ := hdvd 0
  obtain ⟨ks, hks⟩ := hdvd ls
  change B 0 = 256 * k0 at hk0
  change B ls = 256 * ks at hks
  have a1 := hB0 0; have a2 := hBA 0; have a3 := hB0 ls; have a4 := hBA ls
  rw [e0] at a2; rw [es] at a4
  rw [hk0] at a1 a2 hp; rw [hks] at a3 a4 hp
  have b1 : 0 ≤ k0 := by linarith
  have b2 : k0 ≤ 9 := by linarith
  have b3 : 0 ≤ ks := by linarith
  have b4 : ks ≤ 16 := by linarith
  interval_cases k0 <;> interval_cases ks <;> omega

/-! ### Quadratic functions cannot be `1` off a small subspace -/

lemma exists_not_mem_of_lt (U : Submodule (ZMod 2) V8) (hU : finrank (ZMod 2) U < 8) :
    ∃ x, x ∉ U := by
  by_contra h
  push_neg at h
  have : U = ⊤ := eq_top_iff.2 (fun x _ => h x)
  rw [this, finrank_top] at hU
  simp at hU

lemma finrank_sup_span_le (U : Submodule (ZMod 2) V8) (x : V8) :
    finrank (ZMod 2) (U ⊔ Submodule.span (ZMod 2) {x} : Submodule (ZMod 2) V8) ≤
      finrank (ZMod 2) U + 1 := by
  have h1 := Submodule.finrank_sup_add_finrank_inf_eq U (Submodule.span (ZMod 2) {x})
  have h2 : finrank (ZMod 2) (Submodule.span (ZMod 2) ({x} : Set V8)) ≤ 1 := by
    have := finrank_span_le_card (R := ZMod 2) ({x} : Set V8)
    simpa using this
  omega

theorem no_quad_off (q : V8 → ZMod 2) (β : V8 → V8 → ZMod 2)
    (hq : ∀ a b, q (a + b) = q a + q b + β a b) (hβ : ∀ a b c, β a (b + c) = β a b + β a c)
    (Q : Submodule (ZMod 2) V8) (hQ : finrank (ZMod 2) Q ≤ 5) (hoff : ∀ a, a ∉ Q → q a = 1) :
    False := by
  obtain ⟨x, hx⟩ := exists_not_mem_of_lt Q (by omega)
  set Q1 := Q ⊔ Submodule.span (ZMod 2) {x} with hQ1
  have hQ1d : finrank (ZMod 2) Q1 ≤ finrank (ZMod 2) Q + 1 := finrank_sup_span_le Q x
  obtain ⟨y, hy⟩ := exists_not_mem_of_lt Q1 (by omega)
  set Q2 := Q1 ⊔ Submodule.span (ZMod 2) {y} with hQ2
  have hQ2d : finrank (ZMod 2) Q2 ≤ finrank (ZMod 2) Q1 + 1 := finrank_sup_span_le Q1 y
  obtain ⟨z, hz⟩ := exists_not_mem_of_lt Q2 (by omega)
  have hQQ1 : Q ≤ Q1 := le_sup_left
  have hQ1Q2 : Q1 ≤ Q2 := le_sup_left
  have hx1 : x ∈ Q1 := Submodule.mem_sup_right (Submodule.mem_span_singleton_self x)
  have hy2 : y ∈ Q2 := Submodule.mem_sup_right (Submodule.mem_span_singleton_self y)
  have hx2 : x ∈ Q2 := hQ1Q2 hx1
  have nQ : ∀ v, v ∈ Q → v ∈ Q2 := fun v hv => hQ1Q2 (hQQ1 hv)
  have hy0 : y ∉ Q := fun h => hy (hQQ1 h)
  have hz0 : z ∉ Q := fun h => hz (nQ z h)
  have hxy : x + y ∉ Q := by
    intro h; apply hy
    have : y = (x + y) - x := by abel
    rw [this]; exact Q1.sub_mem (hQQ1 h) hx1
  have hxz : x + z ∉ Q := by
    intro h; apply hz
    have : z = (x + z) - x := by abel
    rw [this]; exact Q2.sub_mem (nQ _ h) hx2
  have hxyz : x + (y + z) ∉ Q := by
    intro h; apply hz
    have : z = (x + (y + z)) - x - y := by abel
    rw [this]; exact Q2.sub_mem (Q2.sub_mem (nQ _ h) hx2) hy2
  have hyz : y + z ∉ Q := by
    intro h; apply hz
    have : z = (y + z) - y := by abel
    rw [this]; exact Q2.sub_mem (nQ _ h) hy2
  have b1 : β x y = 1 := by
    have := hq x y; rw [hoff x hx, hoff y hy0, hoff _ hxy] at this; exact zmod2_solve this
  have b2 : β x z = 1 := by
    have := hq x z; rw [hoff x hx, hoff z hz0, hoff _ hxz] at this; exact zmod2_solve this
  have b3 : β x (y + z) = 1 := by
    have := hq x (y + z); rw [hoff x hx, hoff _ hyz, hoff _ hxyz] at this; exact zmod2_solve this
  rw [hβ, b1, b2] at b3
  exact absurd b3 (by decide)

/-! ### The shape of the anomaly indicator -/

section Struct

open K11 R8 R13 R14 R29

/-- **The shape of the anomaly indicator for an affine `(8, 3)` configuration.**  If `P` is a
3-dimensional affine radical of the anomaly bit of a rank-8 lifted action on `E8`, and the bit is
`1` at some `p₀ ∈ P`, then there is a character `ls ≠ 0` with `ε̂(0) = 128`, `ε̂(ls) = 120`,
`ε̂(l) ∈ {0, −8}` for all other `l`, and `ε(a) = 1 ⟺ ls·a = 0` for every `a ∉ P`. -/
theorem aff83_struct (L : LiftedAction E8Data.G 8) (F : FixedData L)
    (P : Submodule (ZMod 2) V8) (hr : IsAffRad (abit F) ⊤ P)
    (hP : finrank (ZMod 2) P = 3) {p0 : V8} (hp0 : p0 ∈ P) (h1 : abit F p0 = 1) :
    ∃ ls : V8, ls ≠ 0 ∧ R21.epsHat F ls = 120 ∧ R21.epsHat F 0 = 128 ∧
      (∀ l, l ≠ 0 → l ≠ ls → R21.epsHat F l = 0 ∨ R21.epsHat F l = -8) ∧
      (∀ a, a ∉ P → (R21.eps F a = 1 ↔ ls ⬝ᵥ a = 0)) := by
  classical
  set W := kerSub E8Data L F P hr with hWdef
  have hWdim : finrank (ZMod 2) W = 2 := by
    have := finrank_kerSub E8Data L F P hr hp0 h1; rw [← hWdef, hP] at this; omega
  have hWP : W ≤ P := kerSub_le E8Data L F P hr
  have he0 : R21.eps F 0 = 0 := R21.eps_zero E8Data L F
  have hshift : ∀ a, R21.eps F (a + p0) = 1 - R21.eps F a := fun a =>
    eps_eq_of_abit_add_one F (by rw [abit_add_of_affRad hr a hp0, h1])
  have hper : ∀ w ∈ W, ∀ a, R21.eps F (a + w) = R21.eps F a := fun w hw a =>
    eps_eq_of_abit_eq F (by rw [abit_add_of_affRad hr a hw.1, hw.2, add_zero])
  set S := R21.epsHat F with hS
  have hS0 : S 0 = 128 := by
    have e1 : S 0 = ∑ a, R21.eps F a := by
      simp only [hS, R21.epsHat, R20.chi, zero_dotProduct, if_true, one_mul]
    have e2 : ∑ a, R21.eps F a = ∑ a, R21.eps F (a + p0) :=
      (Equiv.sum_comp (Equiv.addRight p0) (R21.eps F)).symm
    simp only [hshift, Finset.sum_sub_distrib] at e2
    have e3 := sum_card_univ_eq (r := 8)
    rw [e3] at e2
    rw [e1]; norm_num at e2 ⊢; linarith
  have hE2 : ∀ l, l ∉ R21.annih W → S l = 0 := by
    intro l hl
    rw [R21.mem_annih] at hl
    push_neg at hl
    obtain ⟨w, hw, hlw⟩ := hl
    apply R21.sum_eq_zero_of_neg _ w
    intro a
    rw [R20.chi_add, hper w hw a]
    have : R20.chi l w = -1 := by unfold R20.chi; rw [if_neg hlw]
    rw [this]; ring
  have hE3 : ∀ l, l ≠ 0 → l ⬝ᵥ p0 = 0 → S l = 0 := by
    intro l hl0 hlp
    have e1 : S l = ∑ a, R20.chi l (a + p0) * R21.eps F (a + p0) :=
      (Equiv.sum_comp (Equiv.addRight p0) (fun a => R20.chi l a * R21.eps F a)).symm
    have hc : R20.chi l p0 = 1 := by unfold R20.chi; rw [if_pos hlp]
    simp only [R20.chi_add, hc, mul_one, hshift, mul_sub, mul_one, Finset.sum_sub_distrib,
      R21.sum_chi, if_neg hl0] at e1
    have : S l = ∑ a, R20.chi l a * R21.eps F a := rfl
    linarith
  have hE4 := sum_epsHat_eq F he0
  have hE5 := sum_epsHat_sq F
  have hN : ((R21.annih W).card : ℤ) = 64 := by
    have := card_annih_mul W
    rw [hWdim] at this
    norm_num at this
    linarith
  set T := (R21.annih W).filter (fun l => l ⬝ᵥ p0 ≠ 0) with hT
  have hp0W : p0 ∉ W := fun h => by
    have := h.2; rw [h1] at this; exact absurd this (by decide)
  have hTcard : (T.card : ℤ) = 32 := by
    have h0 := R21.sum_annih_chi_of_not_mem W hp0W
    have e : ∀ l, R20.chi l p0 = if l ⬝ᵥ p0 ≠ 0 then -1 else 1 := by
      intro l; unfold R20.chi; by_cases h : l ⬝ᵥ p0 = 0 <;> simp [h]
    simp only [e] at h0
    rw [Finset.sum_ite, Finset.sum_const, Finset.sum_const] at h0
    have hc := Finset.card_filter_add_card_filter_not
      (s := R21.annih W) (fun l => l ⬝ᵥ p0 ≠ 0)
    simp only [nsmul_eq_mul, mul_neg, mul_one] at h0
    have hc' : ((T.card : ℕ) : ℤ) + (((R21.annih W).filter
        (fun l => ¬ (l ⬝ᵥ p0 ≠ 0))).card : ℤ) = 64 := by
      rw [← hN]; exact_mod_cast hc
    rw [hT]
    linarith
  have h0T : (0 : V8) ∉ T := by
    rw [hT, Finset.mem_filter]; intro h; exact h.2 (zero_dotProduct p0)
  have hsupp : ∀ l, l ∉ insert 0 T → S l = 0 := by
    intro l hl
    rw [Finset.mem_insert, not_or] at hl
    by_contra hne
    apply hl.2
    rw [hT, Finset.mem_filter]
    refine ⟨?_, fun h => hne (hE3 l hl.1 h)⟩
    by_contra hla; exact hne (hE2 l hla)
  have hsplitF : ∀ f : V8 → ℤ, (∀ l, l ∉ insert 0 T → f l = 0) →
      ∑ l, f l = f 0 + ∑ l ∈ T, f l := by
    intro f hf
    rw [← Finset.sum_subset (Finset.subset_univ (insert 0 T)) (fun l _ hl => hf l hl),
      Finset.sum_insert h0T]
  have hsum : ∑ l ∈ T, S l = -128 := by
    have := hsplitF S hsupp
    rw [hE4, hS0] at this; linarith
  have hsq : ∑ l ∈ T, S l ^ 2 = 16384 := by
    have := hsplitF (fun l => S l ^ 2) (fun l hl => by simp only [hsupp l hl]; norm_num)
    try simp only at this
    have h5 : ∑ l, S l ^ 2 = 2 ^ 8 * S 0 := hE5
    rw [h5, hS0] at this; linarith
  -- `u = S + 8 ≥ 0` on `T`
  have hu0 : ∀ l ∈ T, 0 ≤ S l + 8 := fun l _ => by have := R21.epsHat_ge F l; linarith
  have hus : ∑ l ∈ T, (S l + 8) = 128 := by
    rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul, hTcard, hsum]; norm_num
  have hus2 : ∑ l ∈ T, (S l + 8) ^ 2 = 16384 := by
    have e : ∀ l, (S l + 8) ^ 2 = S l ^ 2 + 16 * S l + 64 := fun l => by ring
    simp only [e, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, nsmul_eq_mul,
      hTcard, hsum, hsq]
    norm_num
  have hule : ∀ l ∈ T, S l + 8 ≤ 128 := fun l hl => by
    rw [← hus]; exact Finset.single_le_sum hu0 hl
  have hprod : ∑ l ∈ T, (S l + 8) * (128 - (S l + 8)) = 0 := by
    have e : ∀ l, (S l + 8) * (128 - (S l + 8)) = 128 * (S l + 8) - (S l + 8) ^ 2 :=
      fun l => by ring
    simp only [e, Finset.sum_sub_distrib, ← Finset.mul_sum, hus, hus2]; norm_num
  have hterm := (Finset.sum_eq_zero_iff_of_nonneg (fun l hl =>
    mul_nonneg (hu0 l hl) (by linarith [hule l hl]))).1 hprod
  have hval : ∀ l ∈ T, S l = -8 ∨ S l = 120 := by
    intro l hl
    rcases mul_eq_zero.1 (hterm l hl) with h | h
    · left; linarith
    · right; linarith
  obtain ⟨ls, hlsT, hls⟩ : ∃ ls ∈ T, S ls = 120 := by
    by_contra hcon
    push_neg at hcon
    have : ∑ l ∈ T, (S l + 8) = 0 := Finset.sum_eq_zero (fun l hl => by
      rcases hval l hl with h | h
      · rw [h]; norm_num
      · exact absurd h (hcon l hl))
    rw [hus] at this; norm_num at this
  have huniq : ∀ l ∈ T, l ≠ ls → S l = -8 := by
    intro l hl hne
    rcases hval l hl with h | h
    · exact h
    · exfalso
      have hsub : ({ls, l} : Finset V8) ⊆ T := by
        intro x hx; rw [Finset.mem_insert, Finset.mem_singleton] at hx
        rcases hx with rfl | rfl
        · exact hlsT
        · exact hl
      have := Finset.sum_le_sum_of_subset_of_nonneg hsub (fun x hx _ => hu0 x hx)
      rw [Finset.sum_pair (Ne.symm hne), hls, h, hus] at this
      norm_num at this
  have hls0 : ls ≠ 0 := fun h => h0T (h ▸ hlsT)
  refine ⟨ls, hls0, hls, hS0, fun l hl0 hlls => ?_, fun a ha => ?_⟩
  · by_cases hlT : l ∈ T
    · right; exact huniq l hlT hlls
    · left; apply hsupp; rw [Finset.mem_insert, not_or]; exact ⟨hl0, hlT⟩
  · -- the formula off `P`
    have haW : a ∉ W := fun h => ha (hWP h)
    have hapW : a + p0 ∉ W := by
      intro h; apply ha
      have : a = (a + p0) - p0 := by abel
      rw [this]; exact P.sub_mem (hWP h) hp0
    have hTchi : ∑ l ∈ T, R20.chi l a = 0 := by
      have s1 := R21.sum_annih_chi_of_not_mem W haW
      have s2 := R21.sum_annih_chi_of_not_mem W hapW
      rw [← Finset.sum_filter_add_sum_filter_not (R21.annih W) (fun l => l ⬝ᵥ p0 ≠ 0)] at s1 s2
      have e1 : ∀ l ∈ (R21.annih W).filter (fun l => l ⬝ᵥ p0 ≠ 0),
          R20.chi l (a + p0) = - R20.chi l a := by
        intro l hl
        rw [R20.chi_add]
        have : R20.chi l p0 = -1 := by unfold R20.chi; rw [if_neg (Finset.mem_filter.1 hl).2]
        rw [this]; ring
      have e2 : ∀ l ∈ (R21.annih W).filter (fun l => ¬ (l ⬝ᵥ p0 ≠ 0)),
          R20.chi l (a + p0) = R20.chi l a := by
        intro l hl
        rw [R20.chi_add]
        have h' := (Finset.mem_filter.1 hl).2
        push_neg at h'
        have : R20.chi l p0 = 1 := by unfold R20.chi; rw [if_pos h']
        rw [this]; ring
      rw [Finset.sum_congr rfl e1, Finset.sum_congr rfl e2, Finset.sum_neg_distrib] at s2
      rw [hT]; linarith
    have hinv := fourier_inv (R21.eps F) a
    have hinv' : ∑ l, R20.chi l a * S l = 256 * R21.eps F a := hinv
    rw [hsplitF (fun l => R20.chi l a * S l) (fun l hl => by simp only [hsupp l hl, mul_zero]),
      chi_zero_left, hS0] at hinv'
    have e3 : ∀ l ∈ T, R20.chi l a * S l = -8 * R20.chi l a + if l = ls then 128 * R20.chi ls a else 0 := by
      intro l hl
      by_cases h : l = ls
      · subst h; rw [hls, if_pos rfl]; ring
      · rw [huniq l hl h, if_neg h]; ring
    rw [Finset.sum_congr rfl e3, Finset.sum_add_distrib, ← Finset.mul_sum, hTchi,
      Finset.sum_ite_eq' T ls, if_pos hlsT] at hinv'
    rcases R21.eps_cases F a with he | he <;> rcases R20.chi_cases ls a with hc | hc
    · rw [he, hc] at hinv'; norm_num at hinv'
    · rw [he]
      have : ls ⬝ᵥ a ≠ 0 := by
        intro h; unfold R20.chi at hc; rw [if_pos h] at hc; norm_num at hc
      simp [this]
    · rw [he]
      have : ls ⬝ᵥ a = 0 := by
        by_contra h; unfold R20.chi at hc; rw [if_neg h] at hc; norm_num at hc
      simp [this]
    · rw [he, hc] at hinv'; norm_num at hinv'

end Struct

end R30
end B905.LatticeL
