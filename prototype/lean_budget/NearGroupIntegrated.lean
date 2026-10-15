import Mathlib

/-!
# Integrated (trace) identities: what they can and cannot exclude

This file makes precise the mechanism of the exact `(N, k) = (6, 4)` obstruction of
`ROUTE_codex3.md` and its limits.

**Setting.** Summing an orthogonality equation (a diagonal entry of `F⁻¹F = 1` or `FF⁻¹ = 1`)
over the group coordinates turns it into a linear equation in *integrated* quantities
(`v[r,s,t,u] = ∑_g b^{rs}_{tu}(g) b̌^{rs}_{tu}(g)`; in the C* setting `∑_g |b^{rs}_{tu}(g)|²`). After
the Fourier/reflection symmetries identify integrated quantities along orbits, and the character
selection rule kills some of them, one is left with a linear system `A v = b₀ + t b₁` with
**rational** `A, b₀, b₁` and `t = 1/d`.

1. **Dichotomy** (`integrated_dichotomy`). If such a system has a complex solution for an
   irrational `t`, then it has rational solutions for `b₀` and `b₁` separately, hence a solution
   for every `t`. Equivalently (`integrated_certificate`): an integrated contradiction is exactly
   a rational left null vector `y` of `A` with `(y·b₀, y·b₁) ≠ (0, 0)`; if `y·b₁ ≠ 0` it forces
   `t = -(y·b₀)/(y·b₁) ∈ ℚ`, impossible for irrational `d`. So *the* general scalar identity is
   `y·b₀ + t·(y·b₁) = 0`, and it depends only on the combinatorics of the branch (orbits and
   selection rule), never on the value of `d`.
2. **The `(6, 4)` branch** (`z6_branch_t`, `z6_branch_false`): the four diagonal equations
   `2c = 1, 2b + 2c = 1, a + b = 1, 2a + 2c = 1 - t` force `t = -2`, i.e. `2 + 1/d = 0`, which
   contradicts `d² = 24 d + 6`.
3. **The all-trivial-character branch escapes, for every `k`** (`trivial_branch_solution`). With
   self-conjugate labels and trivial characters there is no selection rule, and every
   Fourier/reflection symmetry is a permutation of the four label positions. The explicit tensor
   `v = α + β (δ_{rs}δ_{tu} + δ_{rt}δ_{su} + δ_{ru}δ_{st})`, `β = -1/(dk)`, `α = (1 + 2/(dk))/k²`
   is invariant under all permutations of the four positions, satisfies both families of
   integrated diagonal equations `∑_{s,u} v = 1 - δ_{rt}/d`, `∑_{r,t} v = 1 - δ_{su}/d`, and is
   non-negative as soon as `d ≥ 3k` (always the case in the budget range, where `d > κ = Nk`).
   Hence no combination of integrated diagonal identities, even with positivity, can exclude
   `k ≥ 3`: the trivial branch must be analysed with non-integrated (cubic) equations.
-/

namespace AutoTQFT

namespace Integrated

open Finset

/-! ### 1. The dichotomy for rational integrated systems -/

/-- `1` and an irrational `t` are linearly independent over `ℚ`. -/
theorem linearIndependent_one_irrational {t : ℂ} (ht : t ∉ Set.range (algebraMap ℚ ℂ)) :
    LinearIndependent ℚ ![(1 : ℂ), t] := by
  rw [LinearIndependent.pair_iff]
  intro s u hsu
  by_cases hu : u = 0
  · subst hu
    simp only [zero_smul, add_zero] at hsu
    exact ⟨by simpa using hsu, rfl⟩
  · exfalso
    apply ht
    refine ⟨-s / u, ?_⟩
    have : (u : ℂ) ≠ 0 := by exact_mod_cast hu
    rw [eq_ratCast]
    push_cast
    rw [Rat.smul_def, Rat.smul_def] at hsu
    field_simp
    linear_combination -hsu

/-- The two coordinate functionals of `ℂ` (as a `ℚ`-space) along `1` and an irrational `t`. -/
theorem exists_coord {t : ℂ} (ht : t ∉ Set.range (algebraMap ℚ ℂ)) :
    ∃ π₀ π₁ : ℂ →ₗ[ℚ] ℚ, π₀ 1 = 1 ∧ π₀ t = 0 ∧ π₁ 1 = 0 ∧ π₁ t = 1 := by
  have hli := linearIndependent_one_irrational ht
  let Bs := Module.Basis.span hli
  obtain ⟨g₀, hg₀⟩ := LinearMap.exists_extend (Bs.coord 0)
  obtain ⟨g₁, hg₁⟩ := LinearMap.exists_extend (Bs.coord 1)
  have hB : ∀ i, (Bs i : ℂ) = ![(1 : ℂ), t] i := fun i => by
    simp [Bs, Module.Basis.span_apply]
  have e0 : ∀ i, g₀ (![(1 : ℂ), t] i) = Bs.coord 0 (Bs i) := fun i => by
    rw [← hg₀, LinearMap.comp_apply, Submodule.subtype_apply, hB]
  have e1 : ∀ i, g₁ (![(1 : ℂ), t] i) = Bs.coord 1 (Bs i) := fun i => by
    rw [← hg₁, LinearMap.comp_apply, Submodule.subtype_apply, hB]
  refine ⟨g₀, g₁, ?_, ?_, ?_, ?_⟩
  · simpa using e0 0
  · simpa using e0 1
  · simpa using e1 0
  · simpa using e1 1

variable {m n : Type} [Fintype m] [Fintype n]

omit [Fintype m] in
/-- **Dichotomy.** A rational linear system `A v = b₀ + t b₁` with a complex solution at an
irrational `t` has rational solutions of `A v = b₀` and of `A v = b₁` separately (hence complex
solutions for every `t`). -/
theorem integrated_dichotomy (A : m → n → ℚ) (b₀ b₁ : m → ℚ) {t : ℂ}
    (ht : t ∉ Set.range (algebraMap ℚ ℂ)) (v : n → ℂ)
    (hv : ∀ i, ∑ j, (A i j : ℂ) * v j = b₀ i + t * b₁ i) :
    ∃ v₀ v₁ : n → ℚ, ∀ i, ∑ j, A i j * v₀ j = b₀ i ∧ ∑ j, A i j * v₁ j = b₁ i := by
  obtain ⟨π₀, π₁, h01, h0t, h11, h1t⟩ := exists_coord ht
  have key : ∀ (π : ℂ →ₗ[ℚ] ℚ) i,
      ∑ j, A i j * π (v j) = π 1 * b₀ i + π t * b₁ i := by
    intro π i
    have := congrArg π (hv i)
    have hc : ∀ (q : ℚ) (z : ℂ), π ((q : ℂ) * z) = q * π z := fun q z => by
      rw [← Rat.smul_def, map_smul, smul_eq_mul]
    simp only [map_sum, map_add, hc] at this
    rw [this, show ((b₀ i : ℂ)) = (b₀ i : ℂ) * 1 by ring, hc, mul_comm (t : ℂ), hc]
    ring
  refine ⟨fun j => π₀ (v j), fun j => π₁ (v j), fun i => ⟨?_, ?_⟩⟩
  · rw [key, h01, h0t]; ring
  · rw [key, h11, h1t]; ring

/-- **Certificate form.** A rational left null vector `y` of `A` turns `A v = b₀ + t b₁` into the
scalar identity `y·b₀ + t (y·b₁) = 0`; if `(y·b₀, y·b₁) ≠ (0, 0)` this excludes every irrational
`t`. -/
theorem integrated_certificate (A : m → n → ℚ) (b₀ b₁ : m → ℚ) (y : m → ℚ)
    (hy : ∀ j, ∑ i, y i * A i j = 0) (hyb : ∑ i, y i * b₀ i ≠ 0 ∨ ∑ i, y i * b₁ i ≠ 0)
    {t : ℂ} (ht : t ∉ Set.range (algebraMap ℚ ℂ)) (v : n → ℂ)
    (hv : ∀ i, ∑ j, (A i j : ℂ) * v j = b₀ i + t * b₁ i) : False := by
  obtain ⟨v₀, v₁, hv'⟩ := integrated_dichotomy A b₀ b₁ ht v hv
  have h : ∀ (w : n → ℚ), ∑ i, y i * ∑ j, A i j * w j = 0 := by
    intro w
    calc ∑ i, y i * ∑ j, A i j * w j = ∑ j, (∑ i, y i * A i j) * w j := by
          simp_rw [Finset.mul_sum, Finset.sum_mul]
          rw [Finset.sum_comm]
          exact Finset.sum_congr rfl fun _ _ => Finset.sum_congr rfl fun _ _ => by ring
      _ = 0 := by simp [hy]
  rcases hyb with h0 | h1
  · apply h0
    rw [← h v₀]
    exact Finset.sum_congr rfl fun i _ => by rw [(hv' i).1]
  · apply h1
    rw [← h v₁]
    exact Finset.sum_congr rfl fun i _ => by rw [(hv' i).2]

/-! ### 2. The exact `(6, 4)` branch of `ROUTE_codex3.md` -/

/-- The four diagonal equations of the `ℤ/6`, `k = 4`, character branch `(1, 5, 2, 4)` force
`t = 1/d = -2`. -/
theorem z6_branch_t {a b c t : ℂ} (h1 : 2 * c = 1) (h2 : 2 * b + 2 * c = 1) (h3 : a + b = 1)
    (h4 : 2 * a + 2 * c = 1 - t) : t = -2 := by
  linear_combination h4 - 2 * h3 + h2 - 2 * h1

/-- **The `(6, 4)` branch is excluded**: `t = 1/d = -2` is incompatible with `d² = 24 d + 6`
(unit-ideal certificate `1 = (6 h² - (6 t² + 24 t - 1))/25`, `h = t + 2`). -/
theorem z6_branch_false {a b c d : ℂ} (hd : d ^ 2 = 24 * d + 6) (h1 : 2 * c = 1)
    (h2 : 2 * b + 2 * c = 1) (h3 : a + b = 1) (h4 : 2 * a + 2 * c = 1 - d⁻¹) : False := by
  have ht := z6_branch_t h1 h2 h3 h4
  have hd' : d = (-2)⁻¹ := by rw [← ht, inv_inv]
  rw [hd'] at hd
  norm_num at hd

/-! ### 3. The all-trivial-character branch: an explicit integrated solution for every `k` -/

/-- The pairing tensor `δ_{rs}δ_{tu} + δ_{rt}δ_{su} + δ_{ru}δ_{st}`. -/
def pairTensor {k : ℕ} (r s t u : Fin k) : ℝ :=
  (if r = s ∧ t = u then 1 else 0) + (if r = t ∧ s = u then 1 else 0) +
    (if r = u ∧ s = t then 1 else 0)

/-- The explicit integrated tensor of the trivial branch. -/
noncomputable def trivialBranch (k : ℕ) (d : ℝ) (r s t u : Fin k) : ℝ :=
  (1 + 2 / (d * k)) / (k : ℝ) ^ 2 - 1 / (d * k) * pairTensor r s t u

theorem pairTensor_swap12 {k : ℕ} (r s t u : Fin k) : pairTensor r s t u = pairTensor s r t u := by
  unfold pairTensor
  by_cases h1 : r = s <;> by_cases h2 : t = u <;> by_cases h3 : r = t <;> by_cases h4 : s = u <;>
    by_cases h5 : r = u <;> by_cases h6 : s = t <;> simp_all [eq_comm]

theorem pairTensor_swap23 {k : ℕ} (r s t u : Fin k) : pairTensor r s t u = pairTensor r t s u := by
  unfold pairTensor
  by_cases h1 : r = s <;> by_cases h2 : t = u <;> by_cases h3 : r = t <;> by_cases h4 : s = u <;>
    by_cases h5 : r = u <;> by_cases h6 : s = t <;> simp_all [eq_comm]

theorem pairTensor_swap34 {k : ℕ} (r s t u : Fin k) : pairTensor r s t u = pairTensor r s u t := by
  unfold pairTensor
  by_cases h1 : r = s <;> by_cases h2 : t = u <;> by_cases h3 : r = t <;> by_cases h4 : s = u <;>
    by_cases h5 : r = u <;> by_cases h6 : s = t <;> simp_all [eq_comm]

theorem sum_pairTensor_su {k : ℕ} (r t : Fin k) :
    ∑ s, ∑ u, pairTensor r s t u = 2 + k * (if r = t then 1 else 0) := by
  simp only [pairTensor, Finset.sum_add_distrib]
  have e1 : ∑ s : Fin k, ∑ u : Fin k, (if r = s ∧ t = u then (1 : ℝ) else 0) = 1 := by
    rw [Finset.sum_eq_single r (fun s _ hs => by simp [Ne.symm hs]) (by simp)]
    simp
  have e2 : ∑ s : Fin k, ∑ u : Fin k, (if r = t ∧ s = u then (1 : ℝ) else 0) =
      k * (if r = t then 1 else 0) := by
    by_cases hrt : r = t
    · simp [hrt]
    · simp [hrt]
  have e3 : ∑ s : Fin k, ∑ u : Fin k, (if r = u ∧ s = t then (1 : ℝ) else 0) = 1 := by
    rw [Finset.sum_eq_single t (fun s _ hs => by simp [hs]) (by simp)]
    simp
  rw [e1, e2, e3]
  ring

theorem sum_pairTensor_rt {k : ℕ} (s u : Fin k) :
    ∑ r, ∑ t, pairTensor r s t u = 2 + k * (if s = u then 1 else 0) := by
  have : ∀ r t, pairTensor r s t u = pairTensor s r u t := fun r t => by
    rw [pairTensor_swap12, pairTensor_swap34]
  simp_rw [this]
  have h2 : ∀ r t, pairTensor s r u t = pairTensor s t u r := fun r t => by
    unfold pairTensor
    by_cases h1 : s = r <;> by_cases h2 : u = t <;> by_cases h3 : s = u <;> by_cases h4 : r = t <;>
      by_cases h5 : s = t <;> by_cases h6 : r = u <;> simp_all [eq_comm]
  rw [Finset.sum_comm]
  simp_rw [← h2]
  exact sum_pairTensor_su s u

theorem pairTensor_le_three {k : ℕ} (r s t u : Fin k) : pairTensor r s t u ≤ 3 := by
  unfold pairTensor
  split_ifs <;> norm_num

/-- **The trivial branch survives every integrated diagonal identity, for every `k`.** For all
`k ≥ 1` and `d > 0` there is a real tensor `v[r,s,t,u]` on `Fin k` which is invariant under every
permutation of the four positions (the adjacent transpositions generate `S₄`; all
Fourier/reflection symmetries of the trivial branch are such permutations), satisfies both
families of integrated diagonal equations, and is non-negative when `d ≥ 3k`. -/
theorem trivial_branch_solution (k : ℕ) (hk : 1 ≤ k) (d : ℝ) (hd : 0 < d) :
    ∃ v : Fin k → Fin k → Fin k → Fin k → ℝ,
      (∀ r s t u, v r s t u = v s r t u) ∧ (∀ r s t u, v r s t u = v r t s u) ∧
      (∀ r s t u, v r s t u = v r s u t) ∧
      (∀ r t, ∑ s, ∑ u, v r s t u = 1 - (if r = t then 1 else 0) / d) ∧
      (∀ s u, ∑ r, ∑ t, v r s t u = 1 - (if s = u then 1 else 0) / d) ∧
      (3 * k ≤ d → ∀ r s t u, 0 ≤ v r s t u) := by
  have hk0 : (0 : ℝ) < k := by exact_mod_cast hk
  refine ⟨trivialBranch k d, fun r s t u => ?_, fun r s t u => ?_, fun r s t u => ?_,
    fun r t => ?_, fun s u => ?_, fun h3 r s t u => ?_⟩
  · simp only [trivialBranch, pairTensor_swap12 r s t u]
  · simp only [trivialBranch, pairTensor_swap23 r s t u]
  · simp only [trivialBranch, pairTensor_swap34 r s t u]
  · simp only [trivialBranch, Finset.sum_sub_distrib, ← Finset.mul_sum, sum_pairTensor_su,
      Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    field_simp
    split_ifs <;> ring
  · simp only [trivialBranch, Finset.sum_sub_distrib, ← Finset.mul_sum, sum_pairTensor_rt,
      Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    field_simp
    split_ifs <;> ring
  · have hP := pairTensor_le_three r s t u
    simp only [trivialBranch]
    have hdk : 0 < d * k := mul_pos hd hk0
    have : 1 / (d * k) * pairTensor r s t u ≤ 3 / (d * k) := by
      rw [div_mul_eq_mul_div, one_mul]
      exact div_le_div_of_nonneg_right hP hdk.le
    have h2 : 3 / (d * k) ≤ (1 + 2 / (d * k)) / (k : ℝ) ^ 2 := by
      rw [div_le_div_iff₀ hdk (by positivity)]
      have : 0 ≤ 2 / (d * k) := by positivity
      nlinarith
    linarith

end Integrated

end AutoTQFT
