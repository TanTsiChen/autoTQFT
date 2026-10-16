import Mathlib

/-!
# The genus growth-ratio law (A13)

Conjecture A13 (AI-proposed, program search 2026-10-15). For a unitary modular
category `C`, a connected étale algebra `A`, and `D = C_A^0`, put
`x_i = dim C / d_i²` and `y_α = dim D / e_α²`. Then for every `t ≥ 0`
(`t = g - 1`, where `g` is the genus),

  `Δ_t = P(t+1) Q(t) - P(t) Q(t+1) ≥ 0`, where `P(t) = Σ x_i^t` and `Q(t) = Σ y_α^t`.

Here `P(g-1)` is the Verlinde dimension `Z_g(C)`.

This file has two parts.

* **Part I (spectral facts, all expected provable):** the moment identity, the separated
  and constant-child cases, eventual positivity, product and composition closure, the
  odd-metaplectic family, and the dimension-bookkeeping counterexample. These are the
  proved statements of the A13 decision note.
* **Part II (the open target):** A13 for *modular branching data*. The data are two
  unitary modular data `(S, T)` and a nonnegative integer branching matrix `b` that
  intertwines them. Every actual condensation gives such data. Whether the data alone
  imply the inequality is OPEN.
  - A proof of `a13_modular_branching` would prove A13.
  - A proof of `not_a13_modular_branching` (a counterexample at the level of modular
    data) would show that the inequality needs more than `N, S, T` and branching.

  Exactly one of the two should be proved; leave the other as `sorry`. If either
  statement is mis-formalized (wrong normalization or a missing standard axiom), say
  so precisely in the summary.
-/

open Finset BigOperators

namespace A13

/-! ## Part I: spectral facts -/

section Spectral

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- The moment `Σ_i x_i^t`; for `x_i = dim C / d_i²` this is `Z_{t+1}(C)`. -/
noncomputable def mom (x : ι → ℝ) (t : ℕ) : ℝ := ∑ i, x i ^ t

/-- The A13 cross-product `Δ_t = P(t+1) Q(t) - P(t) Q(t+1)`. -/
noncomputable def cross (x : ι → ℝ) (y : κ → ℝ) (t : ℕ) : ℝ :=
  mom x (t + 1) * mom y t - mom x t * mom y (t + 1)

/-- The pairwise form `Δ_t = Σ_{i,α} (x_i - y_α)(x_i y_α)^t`. -/
theorem cross_eq_sum (x : ι → ℝ) (y : κ → ℝ) (t : ℕ) :
    cross x y t = ∑ i, ∑ a, (x i - y a) * (x i * y a) ^ t := by
  simp only [cross, mom, Finset.sum_mul_sum, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun a _ => ?_
  ring

/-- Log-convexity of a single spectrum: `P(t+1)² ≤ P(t) P(t+2)`. -/
theorem mom_logconvex (x : ι → ℝ) (hx : ∀ i, 0 ≤ x i) (t : ℕ) :
    mom x (t + 1) ^ 2 ≤ mom x t * mom x (t + 2) := by
  have key : ∑ i, ∑ j, (x i * x j) ^ t * (x i - x j) ^ 2
      = 2 * (mom x t * mom x (t + 2) - mom x (t + 1) ^ 2) := by
    have h : ∀ i j, (x i * x j) ^ t * (x i - x j) ^ 2
        = x i ^ t * x j ^ (t + 2) + x i ^ (t+2) * x j ^ t - 2 * (x i ^ (t+1) * x j ^ (t+1)) := by
      intro i j; ring
    simp_rw [h]
    simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
    simp only [← Finset.sum_mul, mom]
    ring
  have : 0 ≤ ∑ i, ∑ j, (x i * x j) ^ t * (x i - x j) ^ 2 :=
    Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun j _ =>
      mul_nonneg (pow_nonneg (mul_nonneg (hx i) (hx j)) _) (sq_nonneg _)
  linarith

/-- Separated spectra: if every parent base is at least every child base, then A13 holds
at every genus. -/
theorem cross_nonneg_of_separated (x : ι → ℝ) (y : κ → ℝ) (hy : ∀ a, 0 ≤ y a)
    (hsep : ∀ i a, y a ≤ x i) (t : ℕ) : 0 ≤ cross x y t := by
  rw [cross_eq_sum]
  exact Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun a _ =>
    mul_nonneg (sub_nonneg.2 (hsep i a))
      (pow_nonneg (mul_nonneg ((hy a).trans (hsep i a)) (hy a)) _)

/-- Constant child spectrum (a pointed child): genus one suffices. -/
theorem cross_nonneg_of_const_child (x : ι → ℝ) (hx : ∀ i, 0 < x i) [Nonempty κ]
    (E : ℝ) (hE : 0 < E) (y : κ → ℝ) (hy : ∀ a, y a = E) (h0 : 0 ≤ cross x y 0) (t : ℕ) :
    0 ≤ cross x y t := by
  have hform : ∀ s, cross x y s = (Fintype.card κ : ℝ) * E ^ s * ∑ i, (x i - E) * x i ^ s := by
    intro s
    rw [cross_eq_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [hy, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    ring
  have hc : (0 : ℝ) < Fintype.card κ := by exact_mod_cast Fintype.card_pos
  have h1 : 0 ≤ ∑ i, (x i - E) := by
    have := hform 0
    simp only [pow_zero, mul_one] at this
    rw [this] at h0
    exact nonneg_of_mul_nonneg_right (by simpa [mul_comm] using h0) hc
  have h2 : E ^ t * ∑ i, (x i - E) ≤ ∑ i, (x i - E) * x i ^ t := by
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun i _ => ?_
    rcases le_total E (x i) with h | h
    · have := pow_le_pow_left₀ hE.le h t
      nlinarith
    · have := pow_le_pow_left₀ (hx i).le h t
      nlinarith
  rw [hform]
  have : 0 ≤ ∑ i, (x i - E) * x i ^ t := le_trans (mul_nonneg (pow_nonneg hE.le _) h1) h2
  positivity

/-- Eventual positivity: if the largest parent base strictly exceeds every child base,
then A13 holds at all sufficiently large genera. -/
theorem cross_eventually_pos (x : ι → ℝ) (y : κ → ℝ) (hx : ∀ i, 0 < x i)
    (hy : ∀ a, 0 < y a) [Nonempty κ] (i₀ : ι) (hmax : ∀ i, x i ≤ x i₀)
    (hgap : ∀ a, y a < x i₀) : ∃ T : ℕ, ∀ t, T ≤ t → 0 < cross x y t := by
  obtain ⟨a₀, ha₀⟩ := Finite.exists_max y
  set M := x i₀ * y a₀ with hM
  have hMpos : 0 < M := mul_pos (hx i₀) (hy a₀)
  have hle : ∀ i a, x i * y a ≤ M := fun i a =>
    mul_le_mul (hmax i) (ha₀ a) (hy a).le (hx i₀).le
  set L : ℝ := ∑ i, ∑ a, (x i - y a) * (if x i * y a = M then 1 else 0) with hL
  have hterm : ∀ i a, x i * y a = M → x i = x i₀ ∧ y a = y a₀ := by
    intro i a h
    have h1 := hmax i; have h2 := ha₀ a; have h3 := hx i; have h4 := hy a
    constructor
    · by_contra hne
      have : x i < x i₀ := lt_of_le_of_ne h1 hne
      nlinarith [mul_lt_mul_of_pos_right this h4, mul_le_mul_of_nonneg_left h2 (hx i₀).le]
    · by_contra hne
      have : y a < y a₀ := lt_of_le_of_ne h2 hne
      nlinarith [mul_lt_mul_of_pos_left this h3, mul_le_mul_of_nonneg_right h1 (hy a₀).le]
  have hLpos : 0 < L := by
    rw [hL]
    have hnn : ∀ i a, 0 ≤ (x i - y a) * (if x i * y a = M then 1 else 0) := by
      intro i a
      split_ifs with h
      · obtain ⟨h1, h2⟩ := hterm i a h
        rw [h1, h2, mul_one]; exact (sub_pos.2 (hgap a₀)).le
      · simp
    have hpos : 0 < ∑ a, (x i₀ - y a) * (if x i₀ * y a = M then 1 else 0) := by
      refine Finset.sum_pos' (fun a _ => hnn i₀ a) ⟨a₀, Finset.mem_univ _, ?_⟩
      rw [if_pos rfl, mul_one]; exact sub_pos.2 (hgap a₀)
    exact Finset.sum_pos' (fun i _ => Finset.sum_nonneg fun a _ => hnn i a)
      ⟨i₀, Finset.mem_univ _, hpos⟩
  have htend : Filter.Tendsto (fun t : ℕ => ∑ i, ∑ a, (x i - y a) * ((x i * y a) / M) ^ t)
      Filter.atTop (nhds L) := by
    refine tendsto_finset_sum _ fun i _ => tendsto_finset_sum _ fun a _ => ?_
    refine Filter.Tendsto.const_mul _ ?_
    split_ifs with h
    · rw [h, div_self hMpos.ne']; exact tendsto_const_nhds.congr (fun t => (one_pow t).symm)
    · have hlt : x i * y a < M := lt_of_le_of_ne (hle i a) h
      exact tendsto_pow_atTop_nhds_zero_of_lt_one
        (div_nonneg (mul_pos (hx i) (hy a)).le hMpos.le) ((div_lt_one hMpos).2 hlt)
  obtain ⟨T, hT⟩ := Filter.eventually_atTop.1 (htend.eventually (lt_mem_nhds hLpos))
  refine ⟨T, fun t ht => ?_⟩
  have heq : cross x y t = M ^ t * ∑ i, ∑ a, (x i - y a) * ((x i * y a) / M) ^ t := by
    rw [cross_eq_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [div_pow]
    field_simp
  rw [heq]
  exact mul_pos (pow_pos hMpos t) (hT t ht)

/-- Positivity of a moment of a positive spectrum. -/
lemma mom_pos (x : ι → ℝ) (hx : ∀ i, 0 < x i) [Nonempty ι] (t : ℕ) : 0 < mom x t :=
  Finset.sum_pos (fun i _ => pow_pos (hx i) t) Finset.univ_nonempty

/-- The ratio form: for positive spectra, `Δ_t ≥ 0` iff `Q(t+1)/Q(t) ≤ P(t+1)/P(t)`. -/
theorem cross_nonneg_iff_ratio (x : ι → ℝ) (y : κ → ℝ) (hx : ∀ i, 0 < x i)
    (hy : ∀ a, 0 < y a) [Nonempty ι] [Nonempty κ] (t : ℕ) :
    0 ≤ cross x y t ↔ mom y (t + 1) / mom y t ≤ mom x (t + 1) / mom x t := by
  rw [div_le_div_iff₀ (mom_pos y hy t) (mom_pos x hx t), cross, sub_nonneg]
  constructor <;> intro h <;> linarith

variable {ι' κ' μ : Type*} [Fintype ι'] [Fintype κ'] [Fintype μ]

/-- Moments of a product spectrum multiply. -/
lemma mom_prod (x : ι → ℝ) (x' : ι' → ℝ) (t : ℕ) :
    mom (fun p : ι × ι' => x p.1 * x' p.2) t = mom x t * mom x' t := by
  simp only [mom, Fintype.sum_prod_type, mul_pow, Finset.sum_mul_sum]

/-- Closure under Deligne products: the spectrum of a product is the product spectrum. -/
theorem cross_nonneg_prod (x : ι → ℝ) (y : κ → ℝ) (x' : ι' → ℝ) (y' : κ' → ℝ)
    (hx : ∀ i, 0 < x i) (hy : ∀ a, 0 < y a) (hx' : ∀ i, 0 < x' i) (hy' : ∀ a, 0 < y' a)
    [Nonempty ι] [Nonempty κ] [Nonempty ι'] [Nonempty κ'] (t : ℕ)
    (h : 0 ≤ cross x y t) (h' : 0 ≤ cross x' y' t) :
    0 ≤ cross (fun p : ι × ι' => x p.1 * x' p.2) (fun q : κ × κ' => y q.1 * y' q.2) t := by
  unfold cross at *
  simp only [mom_prod]
  have a1 := mom_pos x hx t; have a2 := mom_pos y hy (t+1)
  have a3 := mom_pos x' hx' t; have a4 := mom_pos y' hy' (t+1)
  have h1 : mom x t * mom y (t + 1) ≤ mom x (t + 1) * mom y t := by linarith
  have h2 : mom x' t * mom y' (t + 1) ≤ mom x' (t + 1) * mom y' t := by linarith
  have := mul_le_mul h1 h2 (by positivity)
    (mul_pos (mom_pos x hx (t+1)) (mom_pos y hy t)).le
  nlinarith

/-- Closure under composition of condensations. -/
theorem cross_nonneg_trans (x : ι → ℝ) (y : κ → ℝ) (z : μ → ℝ)
    (hx : ∀ i, 0 < x i) (hy : ∀ a, 0 < y a) (hz : ∀ c, 0 < z c)
    [Nonempty ι] [Nonempty κ] [Nonempty μ] (t : ℕ)
    (h₁ : 0 ≤ cross x y t) (h₂ : 0 ≤ cross y z t) : 0 ≤ cross x z t := by
  unfold cross at *
  have a1 := mom_pos y hy t; have a2 := mom_pos y hy (t+1)
  have a3 := mom_pos x hx t; have a4 := mom_pos z hz (t+1)
  have h1 : mom x t * mom y (t + 1) ≤ mom x (t + 1) * mom y t := by linarith
  have h2 : mom y t * mom z (t + 1) ≤ mom y (t + 1) * mom z t := by linarith
  have := mul_le_mul h1 h2 (by positivity)
    (mul_pos (mom_pos x hx (t+1)) a1).le
  have hq : 0 < mom y t * mom y (t + 1) := by positivity
  have : mom y t * mom y (t + 1) * (mom x t * mom z (t + 1)) ≤
      mom y t * mom y (t + 1) * (mom x (t + 1) * mom z t) := by nlinarith
  have := le_of_mul_le_mul_left this hq
  linarith

end Spectral

/-! ### The odd metaplectic family `SO(N)_2 → Vec_{Z_N}` (N odd, N ≥ 3)

Parent spectrum `x = dim C / d²` with `dim C = 4N`: the two invertibles give `4N` (twice),
the `(N-1)/2` objects of dimension 2 give `N`, and the two of dimension `√N` give `4`. The
child is pointed of dimension `N`. -/

/-- The parent spectrum of `SO(N)_2`, indexed by `Fin 2 ⊕ Fin ((N-1)/2) ⊕ Fin 2`. -/
noncomputable def soSpec (N : ℕ) : Fin 2 ⊕ Fin ((N - 1) / 2) ⊕ Fin 2 → ℝ
  | Sum.inl _ => 4 * N
  | Sum.inr (Sum.inl _) => N
  | Sum.inr (Sum.inr _) => 4

theorem metaplectic_a13 (N : ℕ) (hN : 3 ≤ N) (hodd : Odd N) (t : ℕ) :
    0 ≤ cross (soSpec N) (fun _ : Fin N => (N : ℝ)) t := by
  rw [cross_eq_sum]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
    Fintype.sum_sum_type, soSpec, sub_self, zero_mul, mul_zero]
  have hN' : (3 : ℝ) ≤ N := by exact_mod_cast hN
  have hp : (4 * (N:ℝ)) ^ t ≤ (4 * N * N) ^ t :=
    pow_le_pow_left₀ (by positivity) (by nlinarith) t
  have h1 : (N:ℝ) ^ 2 * (4 * N) ^ t ≤ (N:ℝ) ^ 2 * (4 * N * N) ^ t :=
    mul_le_mul_of_nonneg_left hp (sq_nonneg _)
  have h2 : (0:ℝ) ≤ N * (4 * N) ^ t := by positivity
  push_cast
  nlinarith

/-! ### Dimension bookkeeping does not imply A13

The spectra `x = (252², 63³¹, 28¹⁴)` and `y = (63⁶³)` (superscripts are multiplicities)
come from integral dimension multisets with `a = 2` and a nonnegative integral branching
matrix satisfying every induction/restriction dimension identity, yet `Δ_0 = -7056`. -/

noncomputable def bookX : Fin 2 ⊕ Fin 31 ⊕ Fin 14 → ℝ
  | Sum.inl _ => 252
  | Sum.inr (Sum.inl _) => 63
  | Sum.inr (Sum.inr _) => 28

theorem bookkeeping_counterexample : cross bookX (fun _ : Fin 63 => (63 : ℝ)) 0 = -7056 := by
  simp [cross, mom, Fintype.sum_sum_type, bookX]
  norm_num

/-! ## Part II: A13 for modular branching data (OPEN) -/

/-- Unitary modular data of rank `n`, with index `0` the tensor unit. These are the
standard axioms: `S` symmetric and unitary, `S² = C` a permutation matrix of an
involution fixing `0`, `T` diagonal with unit entries and `T₀₀ = 1`, `(ST)³ = p S²` with
`p ≠ 0`, Verlinde coefficients nonnegative integers, and (unitarity) a real positive first
row `S₀ᵢ ≥ S₀₀ > 0`, i.e. quantum dimensions `dᵢ = S₀ᵢ/S₀₀ ≥ 1`. -/
structure UModData (n : ℕ) where
  S : Matrix (Fin n) (Fin n) ℂ
  θ : Fin n → ℂ
  zero : Fin n
  conj : Fin n → Fin n
  symm : S.transpose = S
  unitary : S * star S = 1
  conj_invol : ∀ i, conj (conj i) = i
  conj_zero : conj zero = zero
  sq : ∀ i j, (S * S) i j = if j = conj i then 1 else 0
  theta_unit : ∀ i, ‖θ i‖ = 1
  theta_zero : θ zero = 1
  p : ℂ
  p_ne : p ≠ 0
  modular : (S * Matrix.diagonal θ) ^ 3 = p • (S * S)
  verlinde : ∀ i j k, ∃ N : ℕ,
    ∑ l, S i l * S j l * star (S k l) / S zero l = (N : ℂ)
  s0_real : ∀ i, (S zero i).im = 0
  s00_pos : 0 < (S zero zero).re
  dim_ge_one : ∀ i, (S zero zero).re ≤ (S zero i).re

/-- The Verlinde spectrum `x_i = 1 / S₀ᵢ² = dim / d_i²`. -/
noncomputable def UModData.spec {n : ℕ} (M : UModData n) : Fin n → ℝ :=
  fun i => 1 / (M.S M.zero i).re ^ 2

/-- Type-I branching data of a condensation `C → D = C_A^0`: a nonnegative integer matrix
`b`, with `b_{iα} = [Res(α) : i]` the multiplicity of the parent simple `i` in the child
simple `α`, that intertwines the modular data and sends the child unit only to the parent
unit's column entry `1`. -/
structure Branching {n m : ℕ} (C : UModData n) (D : UModData m) where
  b : Matrix (Fin n) (Fin m) ℕ
  unit : b C.zero D.zero = 1
  unit_row : ∀ a, a ≠ D.zero → b C.zero a = 0
  intertwine_S : C.S * (b.map (Nat.cast : ℕ → ℂ)) = (b.map (Nat.cast : ℕ → ℂ)) * D.S
  intertwine_T : ∀ i a, b i a ≠ 0 → C.θ i = D.θ a

/-! ### Proved partial results for modular branching data

These are new statements (not part of the original file) recording what the intertwining
hypotheses give unconditionally. -/

namespace UModData
variable {n : ℕ} (M : UModData n)

lemma s0_pos (i : Fin n) : 0 < (M.S M.zero i).re := lt_of_lt_of_le M.s00_pos (M.dim_ge_one i)

lemma s0_eq (i : Fin n) : M.S M.zero i = ((M.S M.zero i).re : ℂ) :=
  Complex.ext (by simp) (by simp [M.s0_real i])

lemma S_symm (i j : Fin n) : M.S i j = M.S j i := by
  have := congrFun (congrFun M.symm j) i
  simpa [Matrix.transpose_apply] using this

lemma spec_pos (i : Fin n) : 0 < M.spec i := by
  have := M.s0_pos i
  unfold spec; positivity

lemma spec_le_spec_zero (i : Fin n) : M.spec i ≤ M.spec M.zero := by
  unfold spec
  have h0 := M.s00_pos
  have h1 := M.dim_ge_one i
  exact one_div_le_one_div_of_le (by positivity) (pow_le_pow_left₀ h0.le h1 2)

end UModData

namespace Branching
variable {n m : ℕ} {C : UModData n} {D : UModData m} (B : Branching C D)

/-- The vacuum row of `S_C b = b S_D`: `S^D_{0α} = Σ_i b_{iα} S^C_{0i}`. -/
theorem vacuum_row (a : Fin m) :
    (D.S D.zero a).re = ∑ i, (B.b i a : ℝ) * (C.S C.zero i).re := by
  have h := congrFun (congrFun B.intertwine_S C.zero) a
  simp only [Matrix.mul_apply, Matrix.map_apply] at h
  rw [Finset.sum_eq_single D.zero (fun β _ hβ => by simp [B.unit_row β hβ])
    (by simp), B.unit] at h
  have := congrArg Complex.re h
  simp only [Complex.re_sum, Nat.cast_one, one_mul] at this
  rw [← this]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp [Complex.mul_re, mul_comm]

/-- Column `0` of `S_C b = b S_D`. -/
theorem col_zero (j : Fin n) :
    ∑ k, C.S j k * (B.b k D.zero : ℂ) = ∑ β, (B.b j β : ℂ) * D.S D.zero β := by
  have h := congrFun (congrFun B.intertwine_S j) D.zero
  simp only [Matrix.mul_apply, Matrix.map_apply] at h
  rw [h]
  refine Finset.sum_congr rfl fun β _ => ?_
  rw [D.S_symm]


/-- Support inequality: if `b_{iα} ≠ 0` then `x_i ≥ y_α`. -/
theorem spec_le_of_ne_zero {i : Fin n} {a : Fin m} (h : B.b i a ≠ 0) :
    D.spec a ≤ C.spec i := by
  have hvac := B.vacuum_row a
  have hsi := C.s0_pos i
  have hle : (C.S C.zero i).re ≤ (D.S D.zero a).re := by
    rw [hvac]
    have h1 : (1 : ℝ) ≤ B.b i a := by exact_mod_cast Nat.one_le_iff_ne_zero.2 h
    calc (C.S C.zero i).re ≤ (B.b i a : ℝ) * (C.S C.zero i).re := by nlinarith
      _ ≤ ∑ k, (B.b k a : ℝ) * (C.S C.zero k).re :=
        Finset.single_le_sum (f := fun k => (B.b k a : ℝ) * (C.S C.zero k).re)
          (fun k _ => mul_nonneg (Nat.cast_nonneg _) (C.s0_pos k).le) (Finset.mem_univ i)
  unfold UModData.spec
  exact one_div_le_one_div_of_le (by positivity) (pow_le_pow_left₀ hsi.le hle 2)

/-- `dim D ≤ dim C`. -/
theorem spec_zero_le (B : Branching C D) : D.spec D.zero ≤ C.spec C.zero :=
  B.spec_le_of_ne_zero (by simp [B.unit])


/-- If `dim C = dim D` (i.e. `a = 1`), then `b` is a permutation matrix matching the two
first rows, hence the two spectra coincide and `Δ_t = 0` for every `t`. -/
theorem cross_eq_zero_of_dim_eq (B : Branching C D)
    (hdim : (D.S D.zero D.zero).re = (C.S C.zero C.zero).re) (t : ℕ) :
    cross C.spec D.spec t = 0 := by
  set s : Fin n → ℝ := fun i => (C.S C.zero i).re with hs_def
  set r : Fin m → ℝ := fun a => (D.S D.zero a).re with hr_def
  have hs : ∀ i, 0 < s i := C.s0_pos
  have hr : ∀ a, 0 < r a := D.s0_pos
  have hvac : ∀ a, r a = ∑ i, (B.b i a : ℝ) * s i := B.vacuum_row
  have hnn : ∀ i a, 0 ≤ (B.b i a : ℝ) * s i := fun i a =>
    mul_nonneg (Nat.cast_nonneg _) (hs i).le
  have hnn' : ∀ i a, 0 ≤ (B.b i a : ℝ) * r a := fun i a =>
    mul_nonneg (Nat.cast_nonneg _) (hr a).le
  -- the algebra `A` is trivial
  have hb0 : ∀ k, k ≠ C.zero → B.b k D.zero = 0 := by
    have h := hvac D.zero
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ C.zero), B.unit] at h
    simp only [Nat.cast_one, one_mul] at h
    have h0 : ∑ i ∈ Finset.univ.erase C.zero, (B.b i D.zero : ℝ) * s i = 0 := by
      have : r D.zero = s C.zero := hdim
      linarith
    intro k hk
    have := (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => hnn i D.zero)).1 h0 k
      (Finset.mem_erase.2 ⟨hk, Finset.mem_univ _⟩)
    have hsk := hs k
    have : (B.b k D.zero : ℝ) = 0 := by
      rcases mul_eq_zero.1 this with h | h
      · exact h
      · linarith
    exact_mod_cast this
  -- column zero: `s_j = Σ_β b_{jβ} r_β`
  have hcol : ∀ j, s j = ∑ β, (B.b j β : ℝ) * r β := by
    intro j
    have h := B.col_zero j
    rw [Finset.sum_eq_single C.zero (fun k _ hk => by simp [hb0 k hk]) (by simp), B.unit,
      Nat.cast_one, mul_one, C.S_symm] at h
    have := congrArg Complex.re h
    rw [Complex.re_sum] at this
    simp only [hs_def, hr_def, this]
    refine Finset.sum_congr rfl fun β _ => ?_
    simp [Complex.mul_re, D.s0_real β]
  -- each row has a unique nonzero entry, equal to `1`, at a column with `r = s`
  have hrow : ∀ j, ∃ β, B.b j β = 1 ∧ r β = s j ∧ ∀ γ, γ ≠ β → B.b j γ = 0 := by
    intro j
    obtain ⟨β, hβ⟩ : ∃ β, B.b j β ≠ 0 := by
      by_contra hcon
      push_neg at hcon
      have := hcol j
      simp [hcon] at this
      linarith [hs j]
    have hb1 : (1 : ℝ) ≤ B.b j β := by exact_mod_cast Nat.one_le_iff_ne_zero.2 hβ
    have hrβ : (B.b j β : ℝ) * s j ≤ r β := by
      rw [hvac β]
      exact Finset.single_le_sum (f := fun k => (B.b k β : ℝ) * s k)
        (fun k _ => hnn k β) (Finset.mem_univ j)
    have hsj : (B.b j β : ℝ) * r β ≤ s j := by
      rw [hcol j]
      exact Finset.single_le_sum (f := fun γ => (B.b j γ : ℝ) * r γ)
        (fun γ _ => hnn' j γ) (Finset.mem_univ β)
    have hsjpos := hs j
    have hrβpos := hr β
    have hbeq : (B.b j β : ℝ) = 1 := by
      by_contra hne
      have h2 : (2 : ℝ) ≤ B.b j β := by
        have : 1 < B.b j β := by
          have h1 : 1 ≤ B.b j β := Nat.one_le_iff_ne_zero.2 hβ
          have : B.b j β ≠ 1 := fun h => hne (by exact_mod_cast h)
          omega
        exact_mod_cast this
      nlinarith
    rw [hbeq, one_mul] at hrβ hsj
    have hrs : r β = s j := le_antisymm hsj hrβ
    refine ⟨β, by exact_mod_cast hbeq, hrs, fun γ hγ => ?_⟩
    have h2 : (B.b j β : ℝ) * r β + (B.b j γ : ℝ) * r γ ≤ s j := by
      rw [hcol j]
      calc (B.b j β : ℝ) * r β + (B.b j γ : ℝ) * r γ
          = ∑ k ∈ {β, γ}, (B.b j k : ℝ) * r k := (Finset.sum_pair (f := fun k => (B.b j k : ℝ) * r k) hγ.symm).symm
        _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
          (fun k _ _ => hnn' j k)
    rw [hbeq, one_mul, hrs] at h2
    have h3 : (B.b j γ : ℝ) * r γ ≤ 0 := by linarith
    have h4 : (B.b j γ : ℝ) ≤ 0 := by
      by_contra h5; push_neg at h5; nlinarith [hr γ]
    exact_mod_cast le_antisymm (by exact_mod_cast h4) (Nat.zero_le _)
  choose σ hσ1 hσr hσ0 using hrow
  have hinj : Function.Injective σ := by
    intro j k hjk
    by_contra hne
    have h2 : (B.b j (σ j) : ℝ) * s j + (B.b k (σ j) : ℝ) * s k ≤ r (σ j) := by
      rw [hvac (σ j)]
      calc (B.b j (σ j) : ℝ) * s j + (B.b k (σ j) : ℝ) * s k
          = ∑ i ∈ {j, k}, (B.b i (σ j) : ℝ) * s i := (Finset.sum_pair (f := fun i => (B.b i (σ j) : ℝ) * s i) hne).symm
        _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
          (fun i _ _ => hnn i (σ j))
    rw [hσ1 j, hjk, hσ1 k, hσr k] at h2
    simp only [Nat.cast_one, one_mul] at h2
    linarith [hs j]
  have hsurj : Function.Surjective σ := by
    intro β
    obtain ⟨k, hk⟩ : ∃ k, B.b k β ≠ 0 := by
      by_contra hcon
      push_neg at hcon
      have := hvac β
      simp [hcon] at this
      linarith [hr β]
    by_contra hne
    push_neg at hne
    exact hk (hσ0 k β (fun h => hne k h.symm))
  have hspec : ∀ j, D.spec (σ j) = C.spec j := by
    intro j
    simp only [UModData.spec]
    have := hσr j
    simp only [hr_def, hs_def] at this
    rw [this]
  have hmom : ∀ u, mom D.spec u = mom C.spec u := by
    intro u
    unfold mom
    rw [← (Function.Bijective.sum_comp ⟨hinj, hsurj⟩ (fun a => D.spec a ^ u))]
    simp only [hspec]
  simp only [cross, hmom]
  ring

end Branching

/-- **Eventual A13 for modular branching data.** For every modular branching datum, A13
holds at all sufficiently large genera. -/
theorem a13_modular_branching_eventually {n m : ℕ} (C : UModData n) (D : UModData m)
    (B : Branching C D) : ∃ T : ℕ, ∀ t, T ≤ t → 0 ≤ cross C.spec D.spec t := by
  by_cases hdim : (D.S D.zero D.zero).re = (C.S C.zero C.zero).re
  · exact ⟨0, fun t _ => (B.cross_eq_zero_of_dim_eq hdim t).ge⟩
  · haveI : Nonempty (Fin m) := ⟨D.zero⟩
    have hlt : C.spec C.zero ≠ D.spec D.zero := by
      intro h
      apply hdim
      simp only [UModData.spec, one_div] at h
      have h1 := C.s00_pos; have h2 := D.s00_pos
      have := inv_inj.1 h
      exact ((pow_left_inj₀ h2.le h1.le two_ne_zero).1 this.symm)
    have hgap : ∀ a, D.spec a < C.spec C.zero := fun a =>
      lt_of_le_of_lt (D.spec_le_spec_zero a)
        (lt_of_le_of_ne (B.spec_zero_le) (Ne.symm hlt))
    obtain ⟨T, hT⟩ := cross_eventually_pos C.spec D.spec C.spec_pos D.spec_pos C.zero
      C.spec_le_spec_zero hgap
    exact ⟨T, fun t ht => (hT t ht).le⟩

/-- The case `max_i d_i ≤ a` for modular branching data: if every parent first-row entry is at
most the child vacuum entry, `S^C_{0i} ≤ S^D_{00}` (equivalently `d_i ≤ a`), then A13 holds at
every genus. -/
theorem a13_modular_branching_of_dim_le_a {n m : ℕ} (C : UModData n) (D : UModData m)
    (h : ∀ i, (C.S C.zero i).re ≤ (D.S D.zero D.zero).re) (t : ℕ) :
    0 ≤ cross C.spec D.spec t := by
  refine cross_nonneg_of_separated _ _ (fun a => (D.spec_pos a).le) (fun i a => ?_) t
  refine (D.spec_le_spec_zero a).trans ?_
  unfold UModData.spec
  exact one_div_le_one_div_of_le (by have := C.s0_pos i; positivity)
    (pow_le_pow_left₀ (C.s0_pos i).le (h i) 2)

/-- The trivial modular datum (rank one, `S = (1)`, `θ = (1)`). -/
noncomputable def UModData.trivial : UModData 1 where
  S := 1
  θ := fun _ => 1
  zero := 0
  conj := id
  symm := by simp
  unitary := by simp
  conj_invol := fun _ => rfl
  conj_zero := rfl
  sq := by intro i j; fin_cases i; fin_cases j; simp
  theta_unit := by simp
  theta_zero := rfl
  p := 1
  p_ne := one_ne_zero
  modular := by ext i j; fin_cases i; fin_cases j; simp
  verlinde := by intro i j k; fin_cases i; fin_cases j; fin_cases k; exact ⟨1, by simp [Matrix.one_apply]⟩
  s0_real := by intro i; fin_cases i; simp [Matrix.one_apply]
  s00_pos := by simp [Matrix.one_apply]
  dim_ge_one := by intro i; fin_cases i; simp [Matrix.one_apply]

/-- The identity branching `C → C` (condensing the trivial algebra). -/
def Branching.refl {n : ℕ} (C : UModData n) : Branching C C where
  b := 1
  unit := by simp
  unit_row := fun a ha => by simp [Ne.symm ha]
  intertwine_S := by simp
  intertwine_T := fun i a h => by
    by_cases hia : i = a
    · rw [hia]
    · simp [hia] at h

/-- The hypotheses of Part II are satisfiable (so `a13_modular_branching` is not vacuous). -/
theorem branching_data_exist : ∃ (n m : ℕ) (C : UModData n) (D : UModData m),
    Nonempty (Branching C D) :=
  ⟨1, 1, UModData.trivial, UModData.trivial, ⟨Branching.refl _⟩⟩

/-- **A13 for modular branching data (OPEN).** -/
theorem a13_modular_branching {n m : ℕ} (C : UModData n) (D : UModData m)
    (B : Branching C D) (t : ℕ) : 0 ≤ cross C.spec D.spec t := by
  sorry

/-- **The negation (OPEN):** modular branching data violating A13 exist. -/
theorem not_a13_modular_branching :
    ∃ (n m : ℕ) (C : UModData n) (D : UModData m) (_ : Branching C D) (t : ℕ),
      cross C.spec D.spec t < 0 := by
  sorry

end A13
