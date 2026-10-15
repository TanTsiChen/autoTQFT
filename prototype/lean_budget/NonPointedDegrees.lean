import Mathlib

/-!
# Degree matching for the coend trace identity (non-pointed integral part)

This file contains the finite, purely arithmetic part of the non-pointed route
(`NONPOINTED_ROUTE.tex`, Theorem "Regularity and dual-degree matching", formalization targets 5, 6
and 13–14).

Setting.  `A` is a split semisimple algebra whose simple modules `S_j` (`j : κ`) have degrees
`n j`.  The integral part `K` has simples `c : ι` of degree `d c`, `W_c = Hom(c, X ⊗ X)` is an
`A`-module of dimension `d c` with multiplicities `M c j = [W_c : S_j]`, and `T = Hom(X, X ⊗ X)`
has multiplicities `b j = [T : S_j]`.  The coend trace identity
`∑_c d_c χ_{W_c} + d χ_T = (1 + k d) χ_reg`, read in the basis of irreducible characters, says
`∑_c d_c M c j + d · b j = (1 + k d) · n j` for every `j`.

* `int_coeff_eq_of_irrational` : rational coefficient separation at an irrational `d`.
* `weighted_multiplicity_is_permutation` : `M n = d` and `Mᵀ d = n` force `M` to be a permutation
  matrix (target 6).
* `degree_matching_of_trace_identity` : the trace identity forces `T ≅ k · reg`,
  `⊕ d_c W_c ≅ reg`, and a bijection `σ : Irr K ≃ Irr A` with `n (σ c) = d c` (Theorem 3 /
  target 7, arithmetic part).
* `kappa_dvd_of_trace_identity` : without assuming `κ = N k`, the identity
  `a_j + d b_j = (d² / N) n_j` with `d² = N + κ d` and a one-dimensional module gives `N ∣ κ`.
* `no_trace_identity_of_degree_mismatch` : **the general criterion**: if the degree multisets of
  `K` and `A` differ, no solution of the trace identity exists, for any `k` and any irrational `d`.
* Instances: `Rep(S₃)`, `Rep(D₄)`, `Rep(Q₈)`, `Rep(A₄)`, `Rep(Dic₃)` against the commutative dual
  `ℂ^G` (all degrees `1`), the direct `Rep(S₃)` rank contradiction (eq. (s3-obstruction)), and
  the `D₆` survivor.
-/

namespace AutoTQFT

namespace NonPointed

open Finset

/-! ### Rational coefficient separation -/

/-- If `a + d b = n + k d n'` with integers and `d` irrational then `a = n` and `b = k n'`. -/
theorem int_coeff_eq_of_irrational {d : ℝ} (hd : Irrational d) {a b n m : ℤ}
    (h : (a : ℝ) + d * b = n + d * m) : a = n ∧ b = m := by
  by_cases hbm : b = m
  · subst hbm
    refine ⟨?_, rfl⟩
    have : (a : ℝ) = n := by linarith
    exact_mod_cast this
  · exfalso
    have hne : ((b : ℝ) - m) ≠ 0 := by
      intro h0; apply hbm; exact_mod_cast (sub_eq_zero.mp h0)
    have hdq : d = ((n - a : ℤ) : ℝ) / ((b - m : ℤ) : ℝ) := by
      push_cast
      field_simp
      linarith
    exact hd ⟨((n - a : ℤ) : ℚ) / ((b - m : ℤ) : ℚ), by rw [hdq]; push_cast; rfl⟩

/-- Natural-number version of the separation. -/
theorem nat_coeff_eq_of_irrational {d : ℝ} (hd : Irrational d) {a b n m : ℕ}
    (h : (a : ℝ) + d * b = n + d * m) : a = n ∧ b = m := by
  have := int_coeff_eq_of_irrational (a := a) (b := b) (n := n) (m := m) hd (by exact_mod_cast h)
  exact ⟨by exact_mod_cast this.1, by exact_mod_cast this.2⟩

/-! ### The permutation-matrix lemma -/

variable {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι] [DecidableEq κ]

/-- **Target 6.** For positive integer vectors `d`, `n` and a nonnegative integer matrix `M`,
`M n = d` and `Mᵀ d = n` imply that `M` is a permutation matrix and that the matched degrees
agree. -/
theorem weighted_multiplicity_is_permutation (d : ι → ℕ) (n : κ → ℕ) (M : ι → κ → ℕ)
    (hd : ∀ c, 0 < d c) (hn : ∀ j, 0 < n j)
    (hrow : ∀ c, ∑ j, M c j * n j = d c) (hcol : ∀ j, ∑ c, d c * M c j = n j) :
    ∃ σ : ι ≃ κ, (∀ c j, M c j = if σ c = j then 1 else 0) ∧ ∀ c, n (σ c) = d c := by
  -- Step 1: `d c ≥ d c * ∑_j (M c j)^2`, hence the row of `c` has exactly one entry `1`.
  have key : ∀ c, d c = ∑ j, M c j * (d c * M c j) + ∑ j, M c j * (n j - d c * M c j) := by
    intro c
    rw [← Finset.sum_add_distrib]
    conv_lhs => rw [← hrow c]
    refine Finset.sum_congr rfl fun j _ => ?_
    have hle : d c * M c j ≤ n j := by
      rw [← hcol j]
      exact Finset.single_le_sum (f := fun e => d e * M e j) (fun _ _ => Nat.zero_le _)
        (Finset.mem_univ c)
    rw [← Nat.mul_add, Nat.add_sub_cancel' hle]
  have hsq : ∀ c, ∑ j, M c j * M c j ≤ 1 := by
    intro c
    have h1 := key c
    have h2 : ∑ j, M c j * (d c * M c j) = d c * ∑ j, M c j * M c j := by
      rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun j _ => by ring
    rw [h2] at h1
    by_contra hcon
    push Not at hcon
    have : d c * 2 ≤ d c * ∑ j, M c j * M c j := Nat.mul_le_mul_left _ hcon
    have := hd c
    omega
  -- each row has an entry `≥ 1`
  have hrow_ne : ∀ c, ∃ j, M c j ≠ 0 := by
    intro c
    by_contra hcon
    push Not at hcon
    have := hrow c
    simp [hcon] at this
    exact (hd c).ne' this.symm
  -- the unique column of row `c`
  have hunique : ∀ c j, M c j ≠ 0 → M c j = 1 ∧ ∀ j', j' ≠ j → M c j' = 0 := by
    intro c j hj
    have hs := hsq c
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ j)] at hs
    have hpos : 1 ≤ M c j * M c j := Nat.one_le_iff_ne_zero.mpr (by positivity)
    have hrest : ∑ x ∈ univ.erase j, M c x * M c x = 0 := by omega
    refine ⟨?_, fun j' hj' => ?_⟩
    · have : M c j * M c j ≤ 1 := by omega
      nlinarith [Nat.one_le_iff_ne_zero.mpr hj]
    · have := (Finset.sum_eq_zero_iff.mp hrest) j' (Finset.mem_erase.mpr ⟨hj', mem_univ _⟩)
      simpa using this
  choose σf hσf using hrow_ne
  have hM : ∀ c j, M c j = if σf c = j then 1 else 0 := by
    intro c j
    obtain ⟨h1, h0⟩ := hunique c (σf c) (hσf c)
    split_ifs with h
    · rw [← h]; exact h1
    · exact h0 j (Ne.symm h)
  -- the defect `∑_j M c j (n j - d c M c j)` vanishes
  have hdef : ∀ c, ∑ j, M c j * (n j - d c * M c j) = 0 := by
    intro c
    have h1 := key c
    have h2 : ∑ j, M c j * (d c * M c j) = d c := by
      rw [Finset.sum_eq_single (σf c)]
      · rw [hM c (σf c)]; simp
      · intro j _ hj; simp [hM c j, Ne.symm hj]
      · simp
    omega
  -- hence `n (σ c) = d c`
  have hnd : ∀ c, n (σf c) = d c := by
    intro c
    have h := hdef c
    rw [Finset.sum_eq_single (σf c)] at h
    · rw [hM c (σf c)] at h
      simp only [ite_true, one_mul, mul_one] at h
      have hle : d c ≤ n (σf c) := by
        rw [← hcol (σf c)]
        have := Finset.single_le_sum (f := fun e => d e * M e (σf c))
          (fun _ _ => Nat.zero_le _) (Finset.mem_univ c)
        simpa [hM c (σf c)] using this
      omega
    · intro j _ hj; simp [hM c j, Ne.symm hj]
    · simp
  -- injectivity: the column `σ c` has total weight `d c`, attained by `c` alone
  have hinj : Function.Injective σf := by
    intro c e hce
    by_contra hne
    have h := hcol (σf c)
    rw [hnd c, ← Finset.add_sum_erase _ _ (Finset.mem_univ c)] at h
    have he : e ∈ univ.erase c := Finset.mem_erase.mpr ⟨Ne.symm hne, mem_univ _⟩
    have : d e * M e (σf c) ≤ ∑ x ∈ univ.erase c, d x * M x (σf c) :=
      Finset.single_le_sum (f := fun x => d x * M x (σf c)) (fun _ _ => Nat.zero_le _) he
    have h1 : M e (σf c) = 1 := by simp [hM e (σf c), hce.symm]
    have h2 : M c (σf c) = 1 := by simp [hM c (σf c)]
    rw [h1] at this
    rw [h2] at h
    have := hd e
    omega
  -- surjectivity: every column has positive weight
  have hsurj : Function.Surjective σf := by
    intro j
    by_contra hcon
    push Not at hcon
    have h := hcol j
    have : ∑ c, d c * M c j = 0 :=
      Finset.sum_eq_zero fun c _ => by simp [hM c j, hcon c]
    have := hn j
    omega
  exact ⟨Equiv.ofBijective σf ⟨hinj, hsurj⟩, hM, hnd⟩

/-! ### Degree matching from the trace identity -/

/-- **Dual-degree matching (arithmetic part of Theorem 3).**  Let `n j` be the simple degrees of
`A`, `M c j = [W_c : S_j]` with `∑_j M c j n j = d c` (dimension of `W_c`), and `b j = [T : S_j]`.
If the coend trace identity holds in irreducible-character coordinates,
`∑_c d c · M c j + d · b j = (1 + k d) · n j`, with `d` irrational, then `b j = k n j`
(`T ≅ k · reg`), `∑_c d c M c j = n j` (`⊕ d_c W_c ≅ reg`), `M` is a permutation matrix, and
the degrees match along a bijection `σ : Irr K ≃ Irr A`. -/
theorem degree_matching_of_trace_identity {d : ℝ} (hd : Irrational d) (k : ℕ)
    (dc : ι → ℕ) (n : κ → ℕ) (M : ι → κ → ℕ) (b : κ → ℕ)
    (hdc : ∀ c, 0 < dc c) (hn : ∀ j, 0 < n j)
    (hrow : ∀ c, ∑ j, M c j * n j = dc c)
    (htrace : ∀ j, ((∑ c, dc c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d) * n j) :
    (∀ j, b j = k * n j) ∧ (∀ j, ∑ c, dc c * M c j = n j) ∧
      ∃ σ : ι ≃ κ, (∀ c j, M c j = if σ c = j then 1 else 0) ∧ ∀ c, n (σ c) = dc c := by
  have hsep : ∀ j, ∑ c, dc c * M c j = n j ∧ b j = k * n j := by
    intro j
    apply nat_coeff_eq_of_irrational hd
    have := htrace j
    push_cast at this ⊢
    linarith
  exact ⟨fun j => (hsep j).2, fun j => (hsep j).1,
    weighted_multiplicity_is_permutation dc n M hdc hn hrow fun j => (hsep j).1⟩

/-- **`N ∣ κ` from the coend identity.**  Without assuming `κ = N k`, the coend identity reads
`a_j + d b_j = (d² / N) n_j` with `d² = N + κ d`.  If `A` has a one-dimensional simple module
(the trivial module, `n j = 1`) then `N ∣ κ`. -/
theorem kappa_dvd_of_trace_identity {d : ℝ} (hd : Irrational d) {N κ' a b : ℕ} (hN : 0 < N)
    (hquad : d ^ 2 = N + κ' * d) (htrace : (a : ℝ) + d * b = d ^ 2 / N * 1) : N ∣ κ' := by
  have hN' : (N : ℝ) ≠ 0 := by exact_mod_cast hN.ne'
  have h : ((N * a : ℕ) : ℝ) + d * ((N * b : ℕ) : ℝ) = ((N : ℕ) : ℝ) + d * ((κ' : ℕ) : ℝ) := by
    push_cast
    rw [hquad] at htrace
    field_simp at htrace
    linarith
  obtain ⟨-, h2⟩ := nat_coeff_eq_of_irrational hd h
  exact ⟨b, h2.symm⟩

/-! ### The general criterion -/

/-- The multiset of degrees of a finite family. -/
def degreeMultiset {α : Type*} [Fintype α] (f : α → ℕ) : Multiset ℕ :=
  (Finset.univ.val).map f

omit [DecidableEq ι] [DecidableEq κ] in
/-- A bijection matching degrees gives equal degree multisets. -/
theorem degreeMultiset_eq_of_equiv (dc : ι → ℕ) (n : κ → ℕ) (σ : ι ≃ κ)
    (h : ∀ c, n (σ c) = dc c) : degreeMultiset dc = degreeMultiset n := by
  unfold degreeMultiset
  have : (Finset.univ.val : Multiset κ) = (Finset.univ.val : Multiset ι).map σ := by
    have := Finset.map_univ_equiv σ
    rw [← this]; rfl
  rw [this, Multiset.map_map]
  congr 1
  funext c
  simp [h c]

/-- **The general degree criterion (target 7 / item A.3).**  Suppose the integral part `K` has
simple degrees `dc`, and `A` (the dual algebra of the absorption fiber functor) has simple degrees
`n`.  If the two degree multisets differ, then the coend trace identity has no solution: there is
no multiplicity matrix `M` with `∑_j M c j n j = d c` and no `b` with
`∑_c d_c M c j + d b_j = (1 + k d) n_j`, for any `k` and any irrational `d`.

Categorical input not formalized here: that the absorption fiber functor exists, that `A` is
the dual of the reconstructed Hopf algebra, and the classification of fiber functors of the
specific `K`. -/
theorem no_trace_identity_of_degree_mismatch {d : ℝ} (hd : Irrational d) (k : ℕ)
    (dc : ι → ℕ) (n : κ → ℕ) (hdc : ∀ c, 0 < dc c) (hn : ∀ j, 0 < n j)
    (hmis : degreeMultiset dc ≠ degreeMultiset n)
    (M : ι → κ → ℕ) (b : κ → ℕ)
    (hrow : ∀ c, ∑ j, M c j * n j = dc c)
    (htrace : ∀ j, ((∑ c, dc c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d) * n j) : False := by
  obtain ⟨-, -, σ, -, hσ⟩ :=
    degree_matching_of_trace_identity hd k dc n M b hdc hn hrow htrace
  exact hmis (degreeMultiset_eq_of_equiv dc n σ hσ)

/-- Variant of the criterion for a commutative dual algebra (`A = ℂ^G`, all simple degrees `1`):
if some simple of `K` has degree `≥ 2`, the trace identity has no solution. -/
theorem no_trace_identity_of_commutative_dual {d : ℝ} (hd : Irrational d) (k : ℕ)
    (dc : ι → ℕ) (hdc : ∀ c, 0 < dc c) (c₀ : ι) (hc₀ : 2 ≤ dc c₀)
    (M : ι → κ → ℕ) (b : κ → ℕ)
    (hrow : ∀ c, ∑ j, M c j = dc c)
    (htrace : ∀ j, ((∑ c, dc c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d)) : False := by
  obtain ⟨-, -, σ, -, hσ⟩ :=
    degree_matching_of_trace_identity hd k dc (fun _ => 1) M b hdc (fun _ => one_pos)
      (fun c => by simpa using hrow c) (fun j => by simpa using htrace j)
  have : 1 = dc c₀ := hσ c₀
  omega

/-! ### Instances -/

/-- Degrees of `Rep(S₃)`: `1, 1, 2`. -/
def degS3 : Fin 3 → ℕ := ![1, 1, 2]
/-- Degrees of `Rep(D₄)` and `Rep(Q₈)`: `1, 1, 1, 1, 2`. -/
def degD4 : Fin 5 → ℕ := ![1, 1, 1, 1, 2]
/-- Degrees of `Rep(A₄)`: `1, 1, 1, 3`. -/
def degA4 : Fin 4 → ℕ := ![1, 1, 1, 3]
/-- Degrees of `Rep(Dic₃)` and `Rep(D₆)`: `1, 1, 1, 1, 2, 2`. -/
def degDic3 : Fin 6 → ℕ := ![1, 1, 1, 1, 2, 2]

/-- **`Rep(S₃)` instance.**  The unique fiber functor has dual `ℂ^{S₃}` (six degrees `1`); the
coend trace identity is then impossible, for every `k` and every irrational `d`. -/
theorem repS3_no_trace_identity {d : ℝ} (hd : Irrational d) (k : ℕ)
    (M : Fin 3 → Fin 6 → ℕ) (b : Fin 6 → ℕ)
    (hrow : ∀ c, ∑ j, M c j = degS3 c)
    (htrace : ∀ j, ((∑ c, degS3 c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d)) : False :=
  no_trace_identity_of_commutative_dual hd k degS3 (by decide) 2 (by decide) M b hrow htrace

/-- **`Rep(D₄)` / `Rep(Q₈)` instance** (all fiber functors have pointed dual, degrees `1⁸`). -/
theorem repD4_no_trace_identity {d : ℝ} (hd : Irrational d) (k : ℕ)
    (M : Fin 5 → Fin 8 → ℕ) (b : Fin 8 → ℕ)
    (hrow : ∀ c, ∑ j, M c j = degD4 c)
    (htrace : ∀ j, ((∑ c, degD4 c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d)) : False :=
  no_trace_identity_of_commutative_dual hd k degD4 (by decide) 4 (by decide) M b hrow htrace

/-- **`Rep(A₄)` instance** (degrees `1¹²` for every fiber functor). -/
theorem repA4_no_trace_identity {d : ℝ} (hd : Irrational d) (k : ℕ)
    (M : Fin 4 → Fin 12 → ℕ) (b : Fin 12 → ℕ)
    (hrow : ∀ c, ∑ j, M c j = degA4 c)
    (htrace : ∀ j, ((∑ c, degA4 c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d)) : False :=
  no_trace_identity_of_commutative_dual hd k degA4 (by decide) 3 (by decide) M b hrow htrace

/-- **`Rep(Dic₃)` instance**, and the `1¹²` fiber functors of `Rep(D₆)`. -/
theorem repDic3_no_trace_identity {d : ℝ} (hd : Irrational d) (k : ℕ)
    (M : Fin 6 → Fin 12 → ℕ) (b : Fin 12 → ℕ)
    (hrow : ∀ c, ∑ j, M c j = degDic3 c)
    (htrace : ∀ j, ((∑ c, degDic3 c * M c j : ℕ) : ℝ) + d * b j = (1 + k * d)) : False :=
  no_trace_identity_of_commutative_dual hd k degDic3 (by decide) 4 (by decide) M b hrow htrace

/-- **The `D₆` survivor.**  For the fiber functors of `Rep(D₆)` whose dual has degrees
`1⁴, 2, 2`, the degree test is passed: the identity matrix, `b = k n`, solves the trace identity
for every `k` and `d`.  So the degree criterion alone cannot exclude them. -/
theorem repD6_survivor (d : ℝ) (k : ℕ) :
    let M : Fin 6 → Fin 6 → ℕ := fun c j => if c = j then 1 else 0
    (∀ c, ∑ j, M c j * degDic3 j = degDic3 c) ∧
      ∀ j, ((∑ c, degDic3 c * M c j : ℕ) : ℝ) + d * (k * degDic3 j : ℕ) =
        (1 + k * d) * degDic3 j := by
  intro M
  refine ⟨fun c => ?_, fun j => ?_⟩
  · simp [M]
  · have : (∑ c, degDic3 c * M c j) = degDic3 j := by simp [M]
    rw [this]; push_cast; ring

/-- **The direct `Rep(S₃)` rank contradiction** (eq. (s3-obstruction)).  For the six primitive
idempotents `δ_g` of `A = ℂ^{S₃}`, with `r_{c,g} = rank(P_g | W_c)` and `t_g = rank(P_g | T)`,
the coend identity reads `r_{1,g} + r_{a,g} + 2 r_{v,g} + d t_g = 1 + k d`.  Together with
`∑_g r_{v,g} = dim W_v = 2` this is contradictory for irrational `d`. -/
theorem repS3_rank_contradiction {d : ℝ} (hd : Irrational d) (k : ℕ)
    (r1 ra rv t : Fin 6 → ℕ)
    (hid : ∀ g, ((r1 g + ra g + 2 * rv g : ℕ) : ℝ) + d * t g = 1 + d * k)
    (hv : ∑ g, rv g = 2) : False := by
  have h : ∀ g, rv g = 0 := by
    intro g
    have := (nat_coeff_eq_of_irrational hd (a := r1 g + ra g + 2 * rv g) (b := t g) (n := 1)
      (m := k) (by have := hid g; push_cast at this ⊢; linarith)).1
    omega
  simp [h] at hv

end NonPointed

end AutoTQFT
