import ThirdRotationAlgebra

/-!
# The third-rotation trace for every character branch (abstract algebra)

This file removes the trivial-character hypothesis (`Data.branch`) from the algebraic
third-rotation argument of `ThirdRotationAlgebra.lean`. It is the formal version of
`algebraic_three_heisenberg_normal_form` and `third_block_trace_norm` of
`SPHERICAL_INDICATORS.tex`, in the form needed for the exclusion, and it uses **no inner product,
no positivity and no complex conjugation**.

**Data** (`ThirdRot.GenData`). Two representations `v₀, v₁` of a finite abelian group `G` on a
finite-dimensional complex space `W`, the Weyl relation `v₁(g) v₀(h) = β(h,g) v₀(h) v₁(g)` with a
**symmetric** non-degenerate `β`, and an operator `w` with `w³ = 1` and `w v₁(g) = v₀(g) w`
(the rotation covariance `R⁻¹ V_g R = U_g`). No branch condition.

**Structure.** With `v₂(g) = w v₀(g) w⁻¹` the three actions satisfy the cyclic Weyl relations
(`comm2`, `comm3`). The defect `A(g) = v₂(g) v₁(g) v₀(g)` commutes with `v₀`, `v₁` and `w`
(`A_v0`, `A_v1`, `A_w`) and is semisimple (`A_isSemisimple`, from `A(g)^{|G|} ∈ ℂ^×`).
Splitting `W` along the eigenspaces of the `A(g)` (Fitting decomposition, `trace_form_aux`)
reduces to blocks on which every `A(g)` is a scalar `λ(g)`: there the trivial-character datum
`ThirdRot.Data` holds (`toData`) and `Data.trace_w` applies.

**Theorem** (`GenData.trace_form`). If `3 ∤ |G|` then `tr w = ε · (p₀ + p₁ ω + p₂ ω²)` with
`p : Fin 3 → ℕ`, `|G| · ∑ p = dim W`, and `ε = 1` if `|G| ≡ 1`, `ε = -1` if `|G| ≡ 2 (mod 3)`.
(`p_j` counts the `|G|`-dimensional blocks with trace `ε ω^j`.)

**Consequences.** `GenData.false_of_two`: if `|G| ≡ 2 (mod 3)` then `|G| · tr w ≠ dim W` (for
`W ≠ 0`). `GenData.phases_of_one_zero`, `GenData.phases_of_one_full`: if `|G| ≡ 1 (mod 3)`, then
`tr w = 0` forces equal phase multiplicities and `|G| · tr w = dim W` forces every block trace to
be `1`.
-/

universe u v

namespace AutoTQFT

namespace ThirdRot

open Module Finset

/-! ### Eisenstein arithmetic -/

/-- The sign `ε = ±1` of the block traces: `1` if `n ≡ 1`, `-1` otherwise. -/
noncomputable def sgn3 (n : ℕ) : ℂ := if n % 3 = 1 then 1 else -1

/-- Coordinates of `∑ pᵢ ωⁱ` in the basis `1, ω`. -/
theorem eis_coords {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (p : Fin 3 → ℕ) :
    ∑ i : Fin 3, (p i : ℂ) * ω ^ (i : ℕ) =
      (((p 0 : ℤ) - p 2 : ℤ) : ℂ) + (((p 1 : ℤ) - p 2 : ℤ) : ℂ) * ω := by
  have hsum : 1 + ω + ω ^ 2 = 0 := by
    have := hω.geom_sum_eq_zero (by norm_num)
    simpa [Finset.sum_range_succ] using this
  simp only [Fin.sum_univ_three, Fin.val_zero, Fin.val_one, Fin.val_two]
  push_cast
  linear_combination (p 2 : ℂ) * hsum

/-- Multiplication by a unit `a + b ω` in the basis `1, ω`. -/
theorem eis_unit_mul {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (a b : ℤ) (m : Fin 3 → ℕ) :
    ((a : ℂ) + b * ω) * ∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ) =
      ((a * ((m 0 : ℤ) - m 2) - b * ((m 1 : ℤ) - m 2) : ℤ) : ℂ) +
      ((a * ((m 1 : ℤ) - m 2) + b * ((m 0 : ℤ) - m 2) - b * ((m 1 : ℤ) - m 2) : ℤ) : ℂ) * ω := by
  have hsum : 1 + ω + ω ^ 2 = 0 := by
    have := hω.geom_sum_eq_zero (by norm_num)
    simpa [Finset.sum_range_succ] using this
  rw [eis_coords hω]
  push_cast
  linear_combination (b : ℂ) * ((m 1 : ℂ) - m 2) * hsum

/-- The six Eisenstein units, with their residue modulo `1 - ω`. -/
theorem unit_case {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (A B : ℤ)
    (hn : A ^ 2 - A * B + B ^ 2 = 1) (m : Fin 3 → ℕ) :
    ∃ p : Fin 3 → ℕ, ∑ i, p i = ∑ i, m i ∧
      ((A : ℂ) + B * ω) * ∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ) =
        (if (A + B) % 3 = 1 then 1 else -1) * ∑ i : Fin 3, (p i : ℂ) * ω ^ (i : ℕ) := by
  obtain ⟨a1, a2, b1, b2⟩ := unit_bounds hn
  rw [eis_unit_mul hω]
  have s1 : ∑ i, (fun i : Fin 3 => m (i + 1)) i = ∑ i, m i := by
    simp only [Fin.sum_univ_three]; simp; ring
  have s2 : ∑ i, (fun i : Fin 3 => m (i + 2)) i = ∑ i, m i := by
    simp only [Fin.sum_univ_three]; simp; ring
  interval_cases A <;> interval_cases B <;> simp only [eis_coords hω] <;>
    first
    | (exfalso; norm_num at hn; done)
    | (refine ⟨m, rfl, ?_⟩; norm_num <;> ring_nf; done)
    | (refine ⟨fun i => m (i + 1), s1, ?_⟩; norm_num <;> ring_nf; done)
    | (refine ⟨fun i => m (i + 2), s2, ?_⟩; norm_num <;> ring_nf)

/-- A unit factor `∑ rᵢ ωⁱ` of norm one is `ε ωʲ`, so it only permutes the phases. -/
theorem unit_conv {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r m : Fin 3 → ℕ)
    (hnorm : (r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) = 1) :
    ∃ p : Fin 3 → ℕ, ∑ i, p i = ∑ i, m i ∧
      (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) =
        sgn3 (∑ i, r i) * ∑ i : Fin 3, (p i : ℂ) * ω ^ (i : ℕ) := by
  have hn : ((r 0 : ℤ) - r 2) ^ 2 - ((r 0 : ℤ) - r 2) * ((r 1 : ℤ) - r 2) +
      ((r 1 : ℤ) - r 2) ^ 2 = 1 := by linear_combination hnorm
  obtain ⟨p, hp, he⟩ := unit_case hω _ _ hn m
  refine ⟨p, hp, ?_⟩
  rw [eis_coords hω r, he]
  congr 1
  have : ((∑ i, r i) % 3 = 1) ↔ ((((r 0 : ℤ) - r 2) + ((r 1 : ℤ) - r 2)) % 3 = 1) := by
    simp only [Fin.sum_univ_three]; omega
  simp only [sgn3, this]

/-- The shape of the trace: `ε (p₀ + p₁ω + p₂ω²)` with `N ∑ p = d`. -/
def TraceForm (N : ℕ) (ω : ℂ) (d : ℕ) (t : ℂ) : Prop :=
  ∃ p : Fin 3 → ℕ, N * ∑ i, p i = d ∧ t = sgn3 N * ∑ i : Fin 3, (p i : ℂ) * ω ^ (i : ℕ)

theorem TraceForm.add {N : ℕ} {ω : ℂ} {d₁ d₂ : ℕ} {t₁ t₂ : ℂ} (h₁ : TraceForm N ω d₁ t₁)
    (h₂ : TraceForm N ω d₂ t₂) : TraceForm N ω (d₁ + d₂) (t₁ + t₂) := by
  obtain ⟨p, hp, rfl⟩ := h₁
  obtain ⟨q, hq, rfl⟩ := h₂
  refine ⟨p + q, ?_, ?_⟩
  · simp only [Pi.add_apply, Finset.sum_add_distrib, mul_add, hp, hq]
  · simp only [Pi.add_apply, Nat.cast_add, add_mul, Finset.sum_add_distrib, mul_add]

theorem TraceForm.zero (N : ℕ) (ω : ℂ) : TraceForm N ω 0 0 :=
  ⟨0, by simp, by simp⟩

/-! ### The data -/

variable (W : Type*) [AddCommGroup W] [Module ℂ W] (G : Type*) [AddCommGroup G]

/-- Third-rotation data **without** a branch condition (see the module docstring). -/
structure GenData where
  v0 : G → Module.End ℂ W
  v1 : G → Module.End ℂ W
  β : G → G → ℂ
  w : Module.End ℂ W
  v0_zero : v0 0 = 1
  v0_add : ∀ g h, v0 (g + h) = v0 g * v0 h
  v1_zero : v1 0 = 1
  v1_add : ∀ g h, v1 (g + h) = v1 g * v1 h
  comm : ∀ g h, v1 g * v0 h = β h g • (v0 h * v1 g)
  w_cube : w ^ 3 = 1
  w_v1 : ∀ g, w * v1 g = v0 g * w
  β_symm : ∀ g h, β g h = β h g
  nondeg : ∀ g, g ≠ 0 → ∃ h, β g h ≠ 1

variable {W G}

namespace GenData

variable (D : GenData W G)

/-- The third action `v₂(g) = w v₀(g) w⁻¹`. -/
def v2 (g : G) : Module.End ℂ W := D.w * D.v0 g * D.w ^ 2

/-- The defect `A(g) = v₂(g) v₁(g) v₀(g)` (Izumi's `A(g)`, scalar in the trivial branch). -/
def A (g : G) : Module.End ℂ W := D.v2 g * D.v1 g * D.v0 g

/-- Conjugation by `w`. -/
def cw (x : Module.End ℂ W) : Module.End ℂ W := D.w * x * D.w ^ 2

theorem w_inv : D.w * D.w ^ 2 = 1 := by rw [← pow_succ', D.w_cube]
theorem w_inv' : D.w ^ 2 * D.w = 1 := by rw [← pow_succ, D.w_cube]

theorem cw_mul (x y : Module.End ℂ W) : D.cw x * D.cw y = D.cw (x * y) := by
  calc D.cw x * D.cw y = D.w * x * (D.w ^ 2 * D.w) * y * D.w ^ 2 := by
        simp only [cw, mul_assoc]
    _ = D.cw (x * y) := by rw [D.w_inv', mul_one]; simp only [cw, mul_assoc]

theorem cw_smul (c : ℂ) (x : Module.End ℂ W) : D.cw (c • x) = c • D.cw x := by
  simp only [cw, smul_mul_assoc, mul_smul_comm]

theorem cw_v1 (g : G) : D.cw (D.v1 g) = D.v0 g := by
  calc D.cw (D.v1 g) = D.w * D.v1 g * D.w ^ 2 := rfl
    _ = D.v0 g * (D.w * D.w ^ 2) := by rw [D.w_v1, mul_assoc]
    _ = D.v0 g := by rw [D.w_inv, mul_one]

theorem cw_v0 (g : G) : D.cw (D.v0 g) = D.v2 g := rfl

theorem cw_v2 (g : G) : D.cw (D.v2 g) = D.v1 g := by
  calc D.cw (D.v2 g) = D.w ^ 2 * (D.v0 g * D.w) * D.w ^ 3 := by
        simp only [cw, v2, pow_succ, pow_zero, one_mul, mul_assoc]
    _ = D.v1 g := by
        rw [← D.w_v1, D.w_cube, mul_one, ← mul_assoc, ← pow_succ, D.w_cube, one_mul]

theorem v2_zero : D.v2 0 = 1 := by
  rw [v2, D.v0_zero, mul_one, D.w_inv]

theorem v2_add (g h : G) : D.v2 (g + h) = D.v2 g * D.v2 h := by
  rw [← cw_v0, D.v0_add, ← D.cw_mul]; rfl

/-- Cyclic Weyl relation for `(v₀, v₂)`. -/
theorem comm2 (g h : G) : D.v0 g * D.v2 h = D.β h g • (D.v2 h * D.v0 g) := by
  have := congrArg D.cw (D.comm g h)
  rwa [← D.cw_mul, D.cw_smul, ← D.cw_mul, cw_v1, cw_v0] at this

/-- Cyclic Weyl relation for `(v₂, v₁)`. -/
theorem comm3 (g h : G) : D.v2 g * D.v1 h = D.β h g • (D.v1 h * D.v2 g) := by
  have := congrArg D.cw (D.comm2 g h)
  rwa [← D.cw_mul, D.cw_smul, ← D.cw_mul, cw_v0, cw_v2] at this

theorem v0_neg (g : G) : D.v0 g * D.v0 (-g) = 1 := by rw [← D.v0_add, add_neg_cancel, D.v0_zero]
theorem v1_neg (g : G) : D.v1 g * D.v1 (-g) = 1 := by rw [← D.v1_add, add_neg_cancel, D.v1_zero]
theorem v1_neg' (g : G) : D.v1 (-g) * D.v1 g = 1 := by rw [← D.v1_add, neg_add_cancel, D.v1_zero]

section Nontrivial

variable [Nontrivial W]

theorem β_zero_right (h : G) : D.β h 0 = 1 := by
  have e := D.comm 0 h
  rw [D.v1_zero, one_mul, mul_one] at e
  exact (Data.smul_cancel (D.v0_neg h) (by rw [one_smul]; exact e)).symm

theorem β_add_right (h g g' : G) : D.β h (g + g') = D.β h g * D.β h g' := by
  have e1 := D.comm (g + g') h
  have e2 : D.v1 (g + g') * D.v0 h = (D.β h g * D.β h g') • (D.v0 h * D.v1 (g + g')) := by
    rw [D.v1_add, mul_assoc, D.comm, mul_smul_comm, ← mul_assoc, D.comm, smul_mul_assoc,
      smul_smul, mul_assoc, ← D.v1_add, mul_comm (D.β h g')]
  rw [e1] at e2
  refine Data.smul_cancel (X := D.v0 h * D.v1 (g + g')) (Y := D.v1 (-(g + g')) * D.v0 (-h)) ?_ e2
  rw [mul_assoc, ← mul_assoc (D.v1 _), D.v1_neg, one_mul, D.v0_neg]

theorem β_ne_zero (h g : G) : D.β h g ≠ 0 := by
  intro h0
  have := D.β_add_right h g (-g)
  rw [add_neg_cancel, D.β_zero_right, h0, zero_mul] at this
  exact one_ne_zero this

theorem v0_v1 (h g : G) : D.v0 h * D.v1 g = (D.β h g)⁻¹ • (D.v1 g * D.v0 h) := by
  rw [D.comm, smul_smul, inv_mul_cancel₀ (D.β_ne_zero h g), one_smul]

theorem v1_v2 (h g : G) : D.v1 h * D.v2 g = (D.β h g)⁻¹ • (D.v2 g * D.v1 h) := by
  rw [D.comm3, smul_smul, inv_mul_cancel₀ (D.β_ne_zero h g), one_smul]

theorem A_v0 (g h : G) : D.A g * D.v0 h = D.v0 h * D.A g := by
  symm
  calc D.v0 h * D.A g = (D.v0 h * D.v2 g) * D.v1 g * D.v0 g := by simp only [A, mul_assoc]
    _ = D.β g h • (D.v2 g * (D.v0 h * D.v1 g) * D.v0 g) := by
        rw [D.comm2]; simp only [smul_mul_assoc, mul_assoc]
    _ = (D.β g h * (D.β h g)⁻¹) • (D.v2 g * D.v1 g * (D.v0 h * D.v0 g)) := by
        rw [D.v0_v1]; simp only [smul_mul_assoc, mul_smul_comm, smul_smul, mul_assoc]
    _ = D.A g * D.v0 h := by
        rw [D.β_symm g h, mul_inv_cancel₀ (D.β_ne_zero h g), one_smul, ← D.v0_add, add_comm,
          D.v0_add]
        simp only [A, mul_assoc]

theorem A_v1 (g h : G) : D.A g * D.v1 h = D.v1 h * D.A g := by
  symm
  calc D.v1 h * D.A g = (D.v1 h * D.v2 g) * D.v1 g * D.v0 g := by simp only [A, mul_assoc]
    _ = (D.β h g)⁻¹ • (D.v2 g * (D.v1 h * D.v1 g) * D.v0 g) := by
        rw [D.v1_v2]; simp only [smul_mul_assoc, mul_assoc]
    _ = (D.β h g)⁻¹ • (D.v2 g * D.v1 g * (D.v1 h * D.v0 g)) := by
        rw [← D.v1_add, add_comm, D.v1_add]; simp only [mul_assoc]
    _ = ((D.β h g)⁻¹ * D.β g h) • (D.v2 g * D.v1 g * (D.v0 g * D.v1 h)) := by
        rw [D.comm]; simp only [mul_smul_comm, smul_smul, mul_assoc]
    _ = D.A g * D.v1 h := by
        rw [D.β_symm g h, inv_mul_cancel₀ (D.β_ne_zero h g), one_smul]
        simp only [A, mul_assoc]

theorem cw_A (g : G) : D.cw (D.A g) = D.A g := by
  calc D.cw (D.A g) = D.v1 g * (D.v0 g * D.v2 g) := by
        rw [A, ← D.cw_mul, ← D.cw_mul, cw_v2, cw_v1, cw_v0, mul_assoc]
    _ = D.β g g • ((D.v1 g * D.v2 g) * D.v0 g) := by
        rw [D.comm2]; simp only [mul_smul_comm, mul_assoc]
    _ = (D.β g g * (D.β g g)⁻¹) • (D.v2 g * D.v1 g * D.v0 g) := by
        rw [D.v1_v2]; simp only [smul_mul_assoc, smul_smul]
    _ = D.A g := by rw [mul_inv_cancel₀ (D.β_ne_zero g g), one_smul]; rfl

theorem A_w (g : G) : D.A g * D.w = D.w * D.A g := by
  calc D.A g * D.w = D.cw (D.A g) * D.w := by rw [D.cw_A]
    _ = D.w * D.A g * (D.w ^ 2 * D.w) := by simp only [cw, mul_assoc]
    _ = D.w * D.A g := by rw [D.w_inv', mul_one]

omit [Nontrivial W] in
theorem A_zero : D.A 0 = 1 := by
  rw [A, D.v2_zero, D.v1_zero, D.v0_zero, mul_one, mul_one]

theorem A_mul (g h : G) : D.A g * D.A h = (D.β g h)⁻¹ • D.A (g + h) := by
  calc D.A g * D.A h = D.v2 g * D.v1 g * (D.v0 g * D.v2 h) * D.v1 h * D.v0 h := by
        simp only [A, mul_assoc]
    _ = D.β h g • (D.v2 g * (D.v1 g * D.v2 h) * D.v0 g * D.v1 h * D.v0 h) := by
        rw [D.comm2]; simp only [smul_mul_assoc, mul_smul_comm, mul_assoc]
    _ = (D.β h g * (D.β g h)⁻¹) • (D.v2 g * D.v2 h * D.v1 g * (D.v0 g * D.v1 h) * D.v0 h) := by
        rw [D.v1_v2]; simp only [smul_mul_assoc, mul_smul_comm, smul_smul, mul_assoc]
    _ = (D.β h g * (D.β g h)⁻¹ * (D.β g h)⁻¹) •
          ((D.v2 g * D.v2 h) * (D.v1 g * D.v1 h) * (D.v0 g * D.v0 h)) := by
        rw [D.v0_v1]; simp only [smul_mul_assoc, mul_smul_comm, smul_smul, mul_assoc]
    _ = (D.β g h)⁻¹ • D.A (g + h) := by
        rw [D.β_symm h g, mul_inv_cancel₀ (D.β_ne_zero g h), one_mul, ← D.v1_add, ← D.v0_add,
          ← D.v2_add]
        rfl

theorem A_pow (g : G) (n : ℕ) : ∃ c : ℂ, c ≠ 0 ∧ D.A g ^ n = c • D.A (n • g) := by
  induction n with
  | zero => exact ⟨1, one_ne_zero, by rw [pow_zero, zero_smul, D.A_zero, one_smul]⟩
  | succ n ih =>
    obtain ⟨c, hc, hcn⟩ := ih
    refine ⟨c * (D.β (n • g) g)⁻¹, mul_ne_zero hc (inv_ne_zero (D.β_ne_zero _ _)), ?_⟩
    rw [pow_succ, hcn, smul_mul_assoc, D.A_mul, smul_smul, succ_nsmul]

theorem A_isSemisimple [Fintype G] (g : G) : (D.A g).IsSemisimple := by
  obtain ⟨c, hc, hcn⟩ := D.A_pow g (Fintype.card G)
  rw [card_nsmul_eq_zero, D.A_zero] at hcn
  have hN : ((Fintype.card G : ℕ) : ℂ) ≠ 0 := by
    have : Nonempty G := ⟨0⟩
    exact_mod_cast Fintype.card_ne_zero
  refine Module.End.isSemisimple_of_squarefree_aeval_eq_zero
    (p := Polynomial.X ^ Fintype.card G - Polynomial.C c)
    (Polynomial.separable_X_pow_sub_C c hN hc).squarefree ?_
  simp only [map_sub, map_pow, Polynomial.aeval_X, Polynomial.aeval_C, hcn,
    Module.algebraMap_end_eq_smul_id]
  rw [sub_eq_zero]
  rfl

/-- If every defect `A(g)` is a scalar, the trivial-character datum holds. -/
def toData (lam : G → ℂ) (hlam : ∀ g, D.A g = lam g • 1) : Data W G where
  v0 := D.v0
  v1 := D.v1
  β := D.β
  w := D.w
  lam := lam
  v0_zero := D.v0_zero
  v0_add := D.v0_add
  v1_zero := D.v1_zero
  v1_add := D.v1_add
  comm := D.comm
  w_cube := D.w_cube
  w_v1 := D.w_v1
  branch := fun g => by
    have hY : D.v1 g * D.v0 g * (D.v0 (-g) * D.v1 (-g)) = 1 := by
      rw [mul_assoc, ← mul_assoc (D.v0 g), D.v0_neg, one_mul, D.v1_neg]
    calc D.w * D.v0 g = D.v2 g * D.w := by
          simp only [v2, mul_assoc]; rw [D.w_inv', mul_one]
      _ = D.v2 g * (D.v1 g * D.v0 g * (D.v0 (-g) * D.v1 (-g))) * D.w := by rw [hY, mul_one]
      _ = D.A g * (D.v0 (-g) * D.v1 (-g) * D.w) := by simp only [A, mul_assoc]
      _ = lam g • (D.v0 (-g) * D.v1 (-g) * D.w) := by rw [hlam, smul_mul_assoc, one_mul]
  nondeg := D.nondeg

end Nontrivial

/-- Restriction of the data to a subspace invariant under `v₀`, `v₁` and `w`. -/
def restrict (S : Submodule ℂ W) (h0 : ∀ g, Set.MapsTo (D.v0 g) S S)
    (h1 : ∀ g, Set.MapsTo (D.v1 g) S S) (hw : Set.MapsTo D.w S S) : GenData S G where
  v0 g := (D.v0 g).restrict (h0 g)
  v1 g := (D.v1 g).restrict (h1 g)
  β := D.β
  w := D.w.restrict hw
  v0_zero := by
    apply LinearMap.ext; intro x; apply Subtype.ext
    show D.v0 0 x.1 = x.1
    rw [D.v0_zero]; rfl
  v0_add := by
    intro g h; apply LinearMap.ext; intro x; apply Subtype.ext
    show D.v0 (g + h) x.1 = D.v0 g (D.v0 h x.1)
    rw [D.v0_add]; rfl
  v1_zero := by
    apply LinearMap.ext; intro x; apply Subtype.ext
    show D.v1 0 x.1 = x.1
    rw [D.v1_zero]; rfl
  v1_add := by
    intro g h; apply LinearMap.ext; intro x; apply Subtype.ext
    show D.v1 (g + h) x.1 = D.v1 g (D.v1 h x.1)
    rw [D.v1_add]; rfl
  comm := by
    intro g h; apply LinearMap.ext; intro x; apply Subtype.ext
    show D.v1 g (D.v0 h x.1) = D.β h g • D.v0 h (D.v1 g x.1)
    exact congrArg (fun f : Module.End ℂ W => f x.1) (D.comm g h)
  w_cube := by
    apply LinearMap.ext; intro x; apply Subtype.ext
    show D.w (D.w (D.w x.1)) = x.1
    have := congrArg (fun f : Module.End ℂ W => f x.1) D.w_cube
    simpa [pow_succ] using this
  w_v1 := by
    intro g; apply LinearMap.ext; intro x; apply Subtype.ext
    show D.w (D.v1 g x.1) = D.v0 g (D.w x.1)
    exact congrArg (fun f : Module.End ℂ W => f x.1) (D.w_v1 g)
  β_symm := D.β_symm
  nondeg := D.nondeg

@[simp] theorem restrict_w (S : Submodule ℂ W) (h0 h1 hw) :
    (D.restrict S h0 h1 hw).w = D.w.restrict hw := rfl

end GenData

/-! ### Trace splitting -/

theorem trace_split {V : Type*} [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V]
    (S₁ S₂ : Submodule ℂ V) (hc : IsCompl S₁ S₂) (f : Module.End ℂ V)
    (h₁ : Set.MapsTo f S₁ S₁) (h₂ : Set.MapsTo f S₂ S₂) :
    LinearMap.trace ℂ V f = LinearMap.trace ℂ S₁ (f.restrict h₁) +
      LinearMap.trace ℂ S₂ (f.restrict h₂) := by
  have hint : DirectSum.IsInternal ![S₁, S₂] :=
    (DirectSum.isInternal_submodule_iff_isCompl ![S₁, S₂] (i := 0) (j := 1) (by decide)
      (by ext k; fin_cases k <;> simp)).mpr hc
  have hmaps : ∀ i, Set.MapsTo f (![S₁, S₂] i) (![S₁, S₂] i) := by
    intro i; fin_cases i
    · exact h₁
    · exact h₂
  rw [LinearMap.trace_eq_sum_trace_restrict hint hmaps, Fin.sum_univ_two]
  rfl

/-! ### The main theorem -/

namespace GenData

variable {G : Type v} [AddCommGroup G] [Fintype G] [DecidableEq G]

theorem trace_form_aux (h3 : ¬ 3 ∣ Fintype.card G) {ω : ℂ} (hω : IsPrimitiveRoot ω 3) :
    ∀ (n : ℕ) (V : Type u) [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V],
      finrank ℂ V = n → ∀ D : GenData V G,
        TraceForm (Fintype.card G) ω (finrank ℂ V) (LinearMap.trace ℂ V D.w) := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro V _ _ _ hn D
  rcases subsingleton_or_nontrivial V with hV | hV
  · have h0 : D.w = 0 := Subsingleton.elim _ _
    rw [h0, map_zero, finrank_zero_of_subsingleton]
    exact TraceForm.zero _ _
  by_cases hs : ∀ g, ∃ c : ℂ, D.A g = c • 1
  · -- every defect is scalar: the trivial-character branch
    choose lam hlam using hs
    obtain ⟨r, m, hr, hm, hnorm, ht⟩ := (D.toData lam hlam).trace_w h3 hω
    obtain ⟨p, hp, hpe⟩ := unit_conv hω r m hnorm
    refine ⟨p, by rw [hp, hm], ?_⟩
    rw [← hr]
    exact ht.trans hpe
  · push Not at hs
    obtain ⟨g, hg⟩ := hs
    obtain ⟨μ, hμ⟩ := Module.End.exists_eigenvalue (D.A g)
    set f : Module.End ℂ V := D.A g - algebraMap ℂ (Module.End ℂ V) μ with hf
    obtain ⟨m, hcompl, hm1⟩ := ((LinearMap.eventually_isCompl_ker_pow_range_pow f).and
      (Filter.eventually_ge_atTop 1)).exists
    set S₁ := LinearMap.ker (f ^ m)
    set S₂ := LinearMap.range (f ^ m)
    -- everything commuting with `A g` preserves `S₁`, `S₂`
    have hcommf : ∀ T : Module.End ℂ V, D.A g * T = T * D.A g → f ^ m * T = T * f ^ m := by
      intro T hT
      have : Commute f T := by
        rw [hf]; exact (Commute.sub_left hT (Algebra.commutes μ T))
      exact (this.pow_left m).eq
    have hmaps₁ : ∀ T : Module.End ℂ V, D.A g * T = T * D.A g → Set.MapsTo T S₁ S₁ := by
      intro T hT x hx
      simp only [SetLike.mem_coe, LinearMap.mem_ker, S₁] at hx ⊢
      rw [← Module.End.mul_apply, hcommf T hT, Module.End.mul_apply, hx, map_zero]
    have hmaps₂ : ∀ T : Module.End ℂ V, D.A g * T = T * D.A g → Set.MapsTo T S₂ S₂ := by
      intro T hT x hx
      simp only [SetLike.mem_coe, LinearMap.mem_range, S₂] at hx ⊢
      obtain ⟨y, rfl⟩ := hx
      exact ⟨T y, by rw [← Module.End.mul_apply, hcommf T hT, Module.End.mul_apply]⟩
    have h0₁ := fun h => hmaps₁ (D.v0 h) (D.A_v0 g h)
    have h1₁ := fun h => hmaps₁ (D.v1 h) (D.A_v1 g h)
    have hw₁ := hmaps₁ D.w (D.A_w g)
    have h0₂ := fun h => hmaps₂ (D.v0 h) (D.A_v0 g h)
    have h1₂ := fun h => hmaps₂ (D.v1 h) (D.A_v1 g h)
    have hw₂ := hmaps₂ D.w (D.A_w g)
    have hsum := Submodule.finrank_add_eq_of_isCompl hcompl
    -- `S₁ ≠ 0`: it contains an eigenvector
    have hpos₁ : 0 < finrank ℂ S₁ := by
      obtain ⟨v, hv⟩ := hμ.exists_hasEigenvector
      have hfv : f v = 0 := by
        rw [hf, LinearMap.sub_apply, hv.apply_eq_smul, Module.algebraMap_end_apply, sub_self]
      have hvS : v ∈ S₁ := by
        simp only [S₁, LinearMap.mem_ker]
        obtain ⟨j, rfl⟩ : ∃ j, m = j + 1 := ⟨m - 1, by omega⟩
        rw [pow_succ, Module.End.mul_apply, hfv, map_zero]
      have : S₁ ≠ ⊥ := fun h => hv.2 (by rw [h] at hvS; exact (Submodule.mem_bot ℂ).mp hvS)
      exact Nat.pos_of_ne_zero (fun h => this (Submodule.finrank_eq_zero.mp h))
    -- `S₂ ≠ 0`: otherwise `A g` would be the scalar `μ`
    have hpos₂ : 0 < finrank ℂ S₂ := by
      by_contra hcon
      have hz : finrank ℂ S₂ = 0 := by omega
      have hS₂ : S₂ = ⊥ := Submodule.finrank_eq_zero.mp hz
      have hfm : f ^ m = 0 := by
        rw [← LinearMap.range_eq_bot]; exact hS₂
      have hss : f.IsSemisimple := by
        rw [hf, Module.End.isSemisimple_sub_algebraMap_iff]; exact D.A_isSemisimple g
      have hf0 := Module.End.eq_zero_of_isNilpotent_isSemisimple ⟨m, hfm⟩ hss
      apply hg μ
      rw [hf, sub_eq_zero] at hf0
      rw [hf0, Module.algebraMap_end_eq_smul_id]
      rfl
    have ht₁ := ih (finrank ℂ S₁) (by omega) S₁ rfl (D.restrict S₁ h0₁ h1₁ hw₁)
    have ht₂ := ih (finrank ℂ S₂) (by omega) S₂ rfl (D.restrict S₂ h0₂ h1₂ hw₂)
    rw [restrict_w] at ht₁ ht₂
    rw [trace_split S₁ S₂ hcompl D.w hw₁ hw₂, ← hsum]
    exact ht₁.add ht₂

/-- **Main theorem (all character branches).** If `3 ∤ |G|`, then
`tr w = ε (p₀ + p₁ ω + p₂ ω²)` with natural `pᵢ`, `|G| ∑ p = dim W`, and `ε = 1` if
`|G| ≡ 1 (mod 3)`, `ε = -1` otherwise. -/
theorem trace_form {W : Type u} [AddCommGroup W] [Module ℂ W] [FiniteDimensional ℂ W]
    (D : GenData W G) (h3 : ¬ 3 ∣ Fintype.card G) {ω : ℂ} (hω : IsPrimitiveRoot ω 3) :
    TraceForm (Fintype.card G) ω (finrank ℂ W) (LinearMap.trace ℂ W D.w) :=
  trace_form_aux h3 hω _ W rfl D

/-- **`|G| ≡ 2 (mod 3)`: `|G| · tr w ≠ dim W`** (for `W ≠ 0`), in every character branch. -/
theorem false_of_two {W : Type u} [AddCommGroup W] [Module ℂ W] [FiniteDimensional ℂ W]
    [Nontrivial W] (D : GenData W G) (h2 : Fintype.card G % 3 = 2)
    (htr : (Fintype.card G : ℂ) * LinearMap.trace ℂ W D.w = (finrank ℂ W : ℂ)) : False := by
  obtain ⟨ω, hω⟩ : ∃ ω : ℂ, IsPrimitiveRoot ω 3 :=
    ⟨_, Complex.isPrimitiveRoot_exp 3 (by norm_num)⟩
  obtain ⟨p, hp, ht⟩ := D.trace_form (by omega) hω
  have hsg : sgn3 (Fintype.card G) = -1 := by simp [sgn3, h2]
  have hcard : (Fintype.card G : ℂ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have htr' : LinearMap.trace ℂ W D.w = ((∑ i, p i : ℕ) : ℂ) := by
    apply mul_left_cancel₀ hcard
    rw [htr, ← hp]; push_cast; ring
  rw [ht, hsg, eis_coords hω] at htr'
  have := int_lin_indep hω (x := -((p 0 : ℤ) - p 2) - (p 0 + p 1 + p 2))
    (y := -((p 1 : ℤ) - p 2)) (by
      simp only [Fin.sum_univ_three] at htr'
      push_cast at htr' ⊢
      linear_combination htr')
  have hp0 : ∑ i, p i = 0 := by simp only [Fin.sum_univ_three]; omega
  rw [hp0, mul_zero] at hp
  exact (Module.finrank_pos (R := ℂ) (M := W)).ne hp

/-- **`|G| ≡ 1 (mod 3)` and `tr w = 0`: equal phase multiplicities.** -/
theorem phases_of_one_zero {W : Type u} [AddCommGroup W] [Module ℂ W] [FiniteDimensional ℂ W]
    (D : GenData W G) (h1 : Fintype.card G % 3 = 1) (htr : LinearMap.trace ℂ W D.w = 0) :
    ∃ p : Fin 3 → ℕ, Fintype.card G * ∑ i, p i = finrank ℂ W ∧ p 0 = p 2 ∧ p 1 = p 2 := by
  obtain ⟨ω, hω⟩ : ∃ ω : ℂ, IsPrimitiveRoot ω 3 :=
    ⟨_, Complex.isPrimitiveRoot_exp 3 (by norm_num)⟩
  obtain ⟨p, hp, ht⟩ := D.trace_form (by omega) hω
  have hsg : sgn3 (Fintype.card G) = 1 := by simp [sgn3, h1]
  rw [htr, hsg, one_mul, eis_coords hω] at ht
  have := int_lin_indep hω (x := (p 0 : ℤ) - p 2) (y := (p 1 : ℤ) - p 2) ht.symm
  exact ⟨p, hp, by omega, by omega⟩

/-- **`|G| ≡ 1 (mod 3)` and `|G| · tr w = dim W`: every block trace is `1`** (all the phase
multiplicity sits at `ω⁰`). -/
theorem phases_of_one_full {W : Type u} [AddCommGroup W] [Module ℂ W] [FiniteDimensional ℂ W]
    (D : GenData W G) (h1 : Fintype.card G % 3 = 1)
    (htr : (Fintype.card G : ℂ) * LinearMap.trace ℂ W D.w = (finrank ℂ W : ℂ)) :
    ∃ p : Fin 3 → ℕ, Fintype.card G * ∑ i, p i = finrank ℂ W ∧ p 1 = 0 ∧ p 2 = 0 := by
  obtain ⟨ω, hω⟩ : ∃ ω : ℂ, IsPrimitiveRoot ω 3 :=
    ⟨_, Complex.isPrimitiveRoot_exp 3 (by norm_num)⟩
  obtain ⟨p, hp, ht⟩ := D.trace_form (by omega) hω
  have hsg : sgn3 (Fintype.card G) = 1 := by simp [sgn3, h1]
  have hcard : (Fintype.card G : ℂ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have htr' : LinearMap.trace ℂ W D.w = ((∑ i, p i : ℕ) : ℂ) := by
    apply mul_left_cancel₀ hcard
    rw [htr, ← hp]; push_cast; ring
  rw [ht, hsg, one_mul, eis_coords hω] at htr'
  have := int_lin_indep hω (x := ((p 0 : ℤ) - p 2) - (p 0 + p 1 + p 2))
    (y := (p 1 : ℤ) - p 2) (by
      simp only [Fin.sum_univ_three] at htr'
      push_cast at htr' ⊢
      linear_combination htr')
  exact ⟨p, hp, by omega, by omega⟩

end GenData

end ThirdRot

end AutoTQFT
