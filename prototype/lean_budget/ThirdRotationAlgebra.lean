import OrderThreeTrace

/-!
# The trace of the third rotation in the trivial-character branch (abstract algebra)

This file is the purely algebraic part of the third-indicator argument of
`NONLINEAR_INDICATORS.tex` (Lemma `third_rotation_trace` and Theorem
`trivial_branch_third_inventory`), in a form that uses **no inner product, no positivity and no
complex conjugation**.

**Data** (`ThirdRot.Data`). A finite-dimensional complex space `W`, a finite abelian group `G`
(`|G| = n`), two representations `v₀, v₁` of `G` on `W`, an operator `w`, scalars `β(h, g)` and
`λ(g)`, with
* `v₁(g) v₀(h) = β(h, g) v₀(h) v₁(g)` (Weyl relation);
* `β` non-degenerate: for `g ≠ 0` some `β(g, h) ≠ 1`;
* `w³ = 1` and `w v₁(g) = v₀(g) w` (the rotation carries one action to the next);
* the **trivial-character condition**: `w v₀(g) = λ(g) v₀(-g) v₁(-g) w`, i.e. the third action
  `v₂(g) = w v₀(g) w⁻¹` is the Heisenberg element `λ(g) v₀(-g) v₁(-g)` (Izumi's `A(g) = a(g) I`).

Symmetry and bimultiplicativity of `β` and the quadratic law `λ(g + h) = λ(g) λ(h) β(h, g)` are
*derived* (`β_symm`, `β_add_left`, `lam_add`).

**Theorem** (`Data.trace_w`). If `3 ∤ n`, there are `r, m : Fin 3 → ℕ` with `∑ r = n`,
`n ∑ m = dim W`, `r₀² + r₁² + r₂² - r₀r₁ - r₁r₂ - r₂r₀ = 1` and
`tr w = (r₀ + r₁ ω + r₂ ω²)(m₀ + m₁ ω + m₂ ω²)`.

The proof replaces Izumi's unitary normal form by explicit algebra: with the projection
`P = n⁻¹ ∑ v₁(h)` one has `∑_a v₀(a) P v₀(-a) = 1` and
`P v₀(-a) w v₀(b) P = R(a, b) · P w P` for the explicit matrix `R(a, b) = λ(b) β(a + b, -b)`
(`key_block`), so `tr w = tr R · tr(PwP)`; `w³ = 1` forces `R³ = c` and `(PwP)³ = c⁻¹ P`;
the explicit inverse of `R` and a quadratic Gauss sum give `tr R · tr R⁻¹ = 1`
(`trace_Rm_mul_trace_Sm`, using `3 ∤ n`). The eigenvalue multiplicities come from
`order_three_trace`.

**Arithmetic** (`third_inventory_two`, `third_inventory_zero`, `third_inventory_one`; packaged as `Data.trace_w_ne_of_two` and `Data.three_dvd_of_trace_w_eq_zero`):
if `n ≡ 2 (mod 3)` then `tr w ≠ dim W / n`; `tr w = 0` forces `m₀ = m₁ = m₂`; if `n ≡ 1 (mod 3)`
and `tr w = dim W / n` then `m` is concentrated in one phase.
-/

namespace AutoTQFT

namespace ThirdRot

open Module Finset

variable (W : Type*) [AddCommGroup W] [Module ℂ W] (G : Type*) [AddCommGroup G]

/-- The data of the third-rotation argument (see the module docstring). -/
structure Data where
  v0 : G → Module.End ℂ W
  v1 : G → Module.End ℂ W
  β : G → G → ℂ
  w : Module.End ℂ W
  lam : G → ℂ
  v0_zero : v0 0 = 1
  v0_add : ∀ g h, v0 (g + h) = v0 g * v0 h
  v1_zero : v1 0 = 1
  v1_add : ∀ g h, v1 (g + h) = v1 g * v1 h
  comm : ∀ g h, v1 g * v0 h = β h g • (v0 h * v1 g)
  w_cube : w ^ 3 = 1
  w_v1 : ∀ g, w * v1 g = v0 g * w
  branch : ∀ g, w * v0 g = lam g • (v0 (-g) * v1 (-g) * w)
  nondeg : ∀ g, g ≠ 0 → ∃ h, β g h ≠ 1

variable {W G}

namespace Data

variable (D : Data W G)

theorem v0_neg (g : G) : D.v0 g * D.v0 (-g) = 1 := by rw [← D.v0_add, add_neg_cancel, D.v0_zero]
theorem v0_neg' (g : G) : D.v0 (-g) * D.v0 g = 1 := by rw [← D.v0_add, neg_add_cancel, D.v0_zero]
theorem v1_neg (g : G) : D.v1 g * D.v1 (-g) = 1 := by rw [← D.v1_add, add_neg_cancel, D.v1_zero]
theorem v1_neg' (g : G) : D.v1 (-g) * D.v1 g = 1 := by rw [← D.v1_add, neg_add_cancel, D.v1_zero]

theorem w_inv : D.w * D.w ^ 2 = 1 := by rw [← pow_succ', D.w_cube]
theorem w_inv' : D.w ^ 2 * D.w = 1 := by rw [← pow_succ, D.w_cube]

theorem v0_comm (g h : G) : D.v0 g * D.v0 h = D.v0 h * D.v0 g := by
  rw [← D.v0_add, ← D.v0_add, add_comm]

theorem v1_comm (g h : G) : D.v1 g * D.v1 h = D.v1 h * D.v1 g := by
  rw [← D.v1_add, ← D.v1_add, add_comm]

/-- Cancellation of a scalar against an invertible operator. -/
theorem smul_cancel [Nontrivial W] {X Y : Module.End ℂ W} (hXY : X * Y = 1) {a b : ℂ}
    (h : a • X = b • X) : a = b := by
  have h1 : (a - b) • (1 : Module.End ℂ W) = 0 := by
    rw [← hXY, ← smul_mul_assoc, sub_smul, h, sub_self, zero_mul]
  rcases smul_eq_zero.mp h1 with h2 | h2
  · exact sub_eq_zero.mp h2
  · exact absurd h2 one_ne_zero

variable [Nontrivial W]

theorem β_zero_left (g : G) : D.β 0 g = 1 := by
  have h := D.comm g 0
  rw [D.v0_zero, mul_one, one_mul] at h
  exact (smul_cancel (D.v1_neg g) (by rw [one_smul]; exact h.symm))

theorem β_add_right (h g g' : G) : D.β h (g + g') = D.β h g * D.β h g' := by
  have e1 := D.comm (g + g') h
  have e2 : D.v1 (g + g') * D.v0 h = (D.β h g * D.β h g') • (D.v0 h * D.v1 (g + g')) := by
    rw [D.v1_add, mul_assoc, D.comm, mul_smul_comm, ← mul_assoc, D.comm, smul_mul_assoc,
      smul_smul, mul_assoc, ← D.v1_add, mul_comm (D.β h g')]
  rw [e1] at e2
  refine smul_cancel (X := D.v0 h * D.v1 (g + g')) (Y := D.v1 (-(g + g')) * D.v0 (-h)) ?_ e2
  rw [mul_assoc, ← mul_assoc (D.v1 _), D.v1_neg, one_mul, D.v0_neg]

theorem β_add_left (h h' g : G) : D.β (h + h') g = D.β h g * D.β h' g := by
  have e1 := D.comm g (h + h')
  have e2 : D.v1 g * D.v0 (h + h') = (D.β h g * D.β h' g) • (D.v0 (h + h') * D.v1 g) := by
    rw [D.v0_add, ← mul_assoc, D.comm, smul_mul_assoc, mul_assoc, D.comm, mul_smul_comm,
      smul_smul, ← mul_assoc, ← D.v0_add]
  rw [e1] at e2
  refine smul_cancel (X := D.v0 (h + h') * D.v1 g) (Y := D.v1 (-g) * D.v0 (-(h + h'))) ?_ e2
  rw [mul_assoc, ← mul_assoc (D.v1 _), D.v1_neg, one_mul, D.v0_neg]

theorem β_zero_right (h : G) : D.β h 0 = 1 := by
  have := D.β_add_right h 0 0
  rw [add_zero] at this
  have hne : D.β h 0 ≠ 0 := by
    intro h0
    have e := D.comm 0 h
    rw [h0, zero_smul, D.v1_zero, one_mul] at e
    have := congrArg (· * D.v0 (-h)) e
    simp only [D.v0_neg, zero_mul] at this
    exact one_ne_zero this
  field_simp at this
  exact this.symm

theorem β_ne_zero (h g : G) : D.β h g ≠ 0 := by
  intro h0
  have := D.β_add_right h g (-g)
  rw [add_neg_cancel, D.β_zero_right, h0, zero_mul] at this
  exact one_ne_zero this

theorem β_neg_left (h g : G) : D.β (-h) g = (D.β h g)⁻¹ := by
  have := D.β_add_left h (-h) g
  rw [add_neg_cancel, D.β_zero_left] at this
  field_simp [D.β_ne_zero h g]
  linear_combination -this

theorem β_neg_right (h g : G) : D.β h (-g) = (D.β h g)⁻¹ := by
  have := D.β_add_right h g (-g)
  rw [add_neg_cancel, D.β_zero_right] at this
  field_simp [D.β_ne_zero h g]
  linear_combination -this

theorem lam_zero : D.lam 0 = 1 := by
  have h := D.branch 0
  rw [D.v0_zero, neg_zero, D.v0_zero, D.v1_zero, mul_one, one_mul, one_mul] at h
  exact (smul_cancel (X := D.w) (Y := D.w ^ 2) D.w_inv (by rw [one_smul]; exact h)).symm

theorem lam_add (g h : G) : D.lam (g + h) = D.lam g * D.lam h * D.β h g := by
  have e1 := D.branch (g + h)
  have e2 : D.w * D.v0 (g + h) = (D.lam g * D.lam h * D.β h g) •
      (D.v0 (-(g + h)) * D.v1 (-(g + h)) * D.w) := by
    rw [D.v0_add, ← mul_assoc, D.branch, smul_mul_assoc, mul_assoc, D.branch, mul_smul_comm,
      smul_smul]
    have : D.v0 (-g) * D.v1 (-g) * (D.v0 (-h) * D.v1 (-h) * D.w) =
        D.β (-h) (-g) • (D.v0 (-(g + h)) * D.v1 (-(g + h)) * D.w) := by
      rw [neg_add, D.v0_add, D.v1_add]
      calc D.v0 (-g) * D.v1 (-g) * (D.v0 (-h) * D.v1 (-h) * D.w)
          = D.v0 (-g) * (D.v1 (-g) * D.v0 (-h)) * D.v1 (-h) * D.w := by noncomm_ring
        _ = _ := by
          rw [D.comm]
          simp only [mul_smul_comm, smul_mul_assoc]
          congr 1
    rw [this, smul_smul, D.β_neg_left, D.β_neg_right, inv_inv]
  rw [e1] at e2
  refine smul_cancel (X := D.v0 (-(g + h)) * D.v1 (-(g + h)) * D.w)
    (Y := D.w ^ 2 * D.v1 (g + h) * D.v0 (g + h)) ?_ e2
  calc D.v0 (-(g + h)) * D.v1 (-(g + h)) * D.w * (D.w ^ 2 * D.v1 (g + h) * D.v0 (g + h))
      = D.v0 (-(g + h)) * D.v1 (-(g + h)) * (D.w * D.w ^ 2) * D.v1 (g + h) * D.v0 (g + h) := by
        noncomm_ring
    _ = 1 := by
      rw [D.w_inv, mul_one, mul_assoc (D.v0 _), D.v1_neg', mul_one, D.v0_neg']

theorem lam_ne_zero (g : G) : D.lam g ≠ 0 := by
  intro h0
  have := D.lam_add g (-g)
  rw [add_neg_cancel, D.lam_zero, h0, zero_mul, zero_mul] at this
  exact one_ne_zero this

omit [Nontrivial W] in
/-- `v₀(-c) w = w v₁(-c)`, i.e. `w⁻¹ v₀ w = v₁`. -/
theorem v0_w (g : G) : D.v0 g * D.w = D.w * D.v1 g := (D.w_v1 g).symm

/-- **`β` is symmetric** (a consequence of the trivial-character condition). -/
theorem β_symm (g h : G) : D.β h g = D.β g h := by
  -- conjugate the Weyl relation `v₁(g) v₀(h) = β(h,g) v₀(h) v₁(g)` by `w`
  have e : D.w * (D.v1 g * D.v0 h) = D.w * (D.β h g • (D.v0 h * D.v1 g)) := by rw [D.comm]
  set X := D.v0 g * D.v0 (-h) * D.v1 (-h) * D.w with hX
  have L : D.w * (D.v1 g * D.v0 h) = D.lam h • X := by
    rw [← mul_assoc, D.w_v1, mul_assoc, D.branch, mul_smul_comm, hX]
    simp only [mul_assoc]
  have Rr : D.w * (D.β h g • (D.v0 h * D.v1 g)) =
      (D.β h g * D.lam h * D.β g (-h)) • X := by
    have e1 : D.w * (D.v0 h * D.v1 g) = D.lam h • (D.v0 (-h) * (D.v1 (-h) * D.v0 g) * D.w) := by
      rw [← mul_assoc, D.branch, smul_mul_assoc, mul_assoc _ D.w, D.w_v1]
      simp only [mul_assoc]
    rw [mul_smul_comm, e1, D.comm, hX]
    simp only [mul_smul_comm, smul_mul_assoc, smul_smul]
    congr 1
    · ring
    · rw [← mul_assoc (D.v0 (-h)), D.v0_comm (-h) g]
  rw [L, Rr] at e
  have hc := smul_cancel (X := X) (Y := D.w ^ 2 * D.v1 h * D.v0 h * D.v0 (-g)) (by
      calc X * (D.w ^ 2 * D.v1 h * D.v0 h * D.v0 (-g))
          = D.v0 g * D.v0 (-h) * D.v1 (-h) * (D.w * D.w ^ 2) * D.v1 h * D.v0 h * D.v0 (-g) := by
            simp only [hX, mul_assoc]
        _ = D.v0 g * (D.v0 (-h) * ((D.v1 (-h) * D.v1 h) * D.v0 h)) * D.v0 (-g) := by
          rw [D.w_inv]; simp only [mul_one, mul_assoc]
        _ = 1 := by rw [D.v1_neg', one_mul, D.v0_neg', mul_one, D.v0_neg]) e
  rw [D.β_neg_right] at hc
  have hl := D.lam_ne_zero h
  have hb := D.β_ne_zero g h
  field_simp at hc
  linear_combination -hc

variable [Fintype G] [DecidableEq G]

/-- Character sums: `∑_g β(g, h) = n δ_{h,0}`. -/
theorem sum_β_left (h : G) : ∑ g, D.β g h = if h = 0 then (Fintype.card G : ℂ) else 0 := by
  split_ifs with hh
  · subst hh; simp [D.β_zero_right]
  · obtain ⟨g₀, hg₀⟩ := D.nondeg h hh
    rw [D.β_symm] at hg₀
    have hs : ∑ g, D.β g h = D.β g₀ h * ∑ g, D.β g h := by
      rw [Finset.mul_sum]
      exact (Fintype.sum_equiv (Equiv.addLeft g₀) _ _ (fun g => by
        simp [D.β_add_left])).symm
    have : (1 - D.β g₀ h) * ∑ g, D.β g h = 0 := by linear_combination hs
    rcases mul_eq_zero.mp this with h1 | h1
    · exact absurd (sub_eq_zero.mp h1).symm hg₀
    · exact h1

theorem sum_β_right (g : G) : ∑ h, D.β g h = if g = 0 then (Fintype.card G : ℂ) else 0 := by
  rw [← D.sum_β_left g]
  exact Finset.sum_congr rfl fun h _ => (D.β_symm h g)

omit [DecidableEq G] in
theorem cardG_ne_zero : (Fintype.card G : ℂ) ≠ 0 := by
  exact_mod_cast Fintype.card_ne_zero

/-! ### The projection `P` onto the `v₁`-invariants -/

/-- `P = n⁻¹ ∑_h v₁(h)`. -/
noncomputable def P : Module.End ℂ W := ((Fintype.card G : ℂ))⁻¹ • ∑ h, D.v1 h

omit [Nontrivial W] [DecidableEq G] in
theorem v1_mul_P (g : G) : D.v1 g * D.P = D.P := by
  simp only [P, mul_smul_comm, Finset.mul_sum, ← D.v1_add]
  congr 1
  exact Fintype.sum_equiv (Equiv.addLeft g) _ _ (fun _ => rfl)

omit [Nontrivial W] [DecidableEq G] in
theorem P_mul_v1 (g : G) : D.P * D.v1 g = D.P := by
  simp only [P, smul_mul_assoc, Finset.sum_mul, ← D.v1_add]
  congr 1
  exact Fintype.sum_equiv (Equiv.addRight g) _ _ (fun _ => rfl)

omit [Nontrivial W] [DecidableEq G] in
theorem P_idem : D.P * D.P = D.P := by
  calc D.P * D.P = ((Fintype.card G : ℂ))⁻¹ • ∑ h, (D.v1 h * D.P) := by
        rw [P, smul_mul_assoc, Finset.sum_mul]
    _ = ((Fintype.card G : ℂ))⁻¹ • ∑ _h : G, D.P := by simp only [v1_mul_P]
    _ = D.P := by
      rw [Finset.sum_const, Finset.card_univ, ← Nat.cast_smul_eq_nsmul ℂ, smul_smul,
        inv_mul_cancel₀ (cardG_ne_zero (G := G)), one_smul]

theorem P_v0_P (y : G) : D.P * D.v0 y * D.P = if y = 0 then D.P else 0 := by
  have h1 : D.P * D.v0 y = ((Fintype.card G : ℂ))⁻¹ • ∑ h, D.β y h • (D.v0 y * D.v1 h) := by
    rw [P, smul_mul_assoc, Finset.sum_mul]
    simp only [D.comm]
  have h2 : D.P * D.v0 y * D.P =
      (((Fintype.card G : ℂ))⁻¹ * ∑ h, D.β y h) • (D.v0 y * D.P) := by
    rw [h1, smul_mul_assoc, Finset.sum_mul, mul_smul, Finset.sum_smul]
    congr 1
    refine Finset.sum_congr rfl fun h _ => ?_
    rw [smul_mul_assoc, mul_assoc, D.v1_mul_P]
  rw [h2, D.sum_β_right]
  split_ifs with hy
  · subst hy; rw [inv_mul_cancel₀ (cardG_ne_zero (G := G)), one_smul, D.v0_zero, one_mul]
  · rw [mul_zero, zero_smul]

/-- **Resolution of the identity**: `∑_a v₀(a) P v₀(-a) = 1`. -/
theorem resolution : ∑ a, D.v0 a * D.P * D.v0 (-a) = 1 := by
  have h1 : ∀ a, D.v0 a * D.P * D.v0 (-a) =
      ((Fintype.card G : ℂ))⁻¹ • ∑ h, D.β (-a) h • D.v1 h := by
    intro a
    rw [P, mul_smul_comm, smul_mul_assoc, Finset.mul_sum, Finset.sum_mul]
    congr 1
    refine Finset.sum_congr rfl fun h _ => ?_
    rw [mul_assoc, D.comm, mul_smul_comm, ← mul_assoc, D.v0_neg, one_mul]
  simp only [h1]
  rw [← Finset.smul_sum, Finset.sum_comm]
  simp only [← Finset.sum_smul]
  have h2 : ∀ h : G, ∑ a, D.β (-a) h = ∑ a, D.β a h := fun h =>
    Fintype.sum_equiv (Equiv.neg G) _ _ (fun a => by simp)
  simp only [h2, D.sum_β_left, ite_smul, zero_smul]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
  rw [D.v1_zero, smul_smul,
    inv_mul_cancel₀ (cardG_ne_zero (G := G)), one_smul]

/-- `w P = ∑_c v₀(c) (P w P)`: `w` maps the `v₁`-invariants to the `v₀`-invariants. -/
theorem w_P : D.w * D.P = ∑ c, D.v0 c * (D.P * D.w * D.P) := by
  conv_lhs => rw [← one_mul (D.w * D.P), ← D.resolution, Finset.sum_mul]
  refine Finset.sum_congr rfl fun c _ => ?_
  calc D.v0 c * D.P * D.v0 (-c) * (D.w * D.P) = D.v0 c * D.P * ((D.v0 (-c) * D.w) * D.P) := by
        simp only [mul_assoc]
    _ = D.v0 c * D.P * (D.w * (D.v1 (-c) * D.P)) := by rw [D.v0_w]; simp only [mul_assoc]
    _ = D.v0 c * (D.P * D.w * D.P) := by rw [D.v1_mul_P]; simp only [mul_assoc]

/-- The block matrix of `w`: `R(a, b) = λ(b) β(a + b, -b)`. -/
def R (a b : G) : ℂ := D.lam b * D.β (a + b) (-b)

/-- **Block form of the rotation**: `P v₀(-a) w v₀(b) P = R(a, b) · P w P`. -/
theorem key_block (a b : G) :
    D.P * D.v0 (-a) * D.w * D.v0 b * D.P = D.R a b • (D.P * D.w * D.P) := by
  have e1 : D.P * D.v0 (-a) * D.w * D.v0 b * D.P =
      D.lam b • ∑ c, D.β c (-b) • (D.P * D.v0 (-a + -b + c) * D.P * D.w * D.P) := by
    calc D.P * D.v0 (-a) * D.w * D.v0 b * D.P
        = D.P * D.v0 (-a) * (D.w * D.v0 b) * D.P := by simp only [mul_assoc]
      _ = D.lam b • (D.P * D.v0 (-a) * D.v0 (-b) * D.v1 (-b) * (D.w * D.P)) := by
          rw [D.branch]; simp only [mul_smul_comm, smul_mul_assoc, mul_assoc]
      _ = D.lam b • ∑ c, D.P * D.v0 (-a) * D.v0 (-b) * (D.v1 (-b) * D.v0 c) *
            (D.P * D.w * D.P) := by
          rw [D.w_P, Finset.mul_sum]; simp only [mul_assoc]
      _ = _ := by
          congr 1
          refine Finset.sum_congr rfl fun c _ => ?_
          rw [D.comm, mul_smul_comm, smul_mul_assoc]
          congr 1
          rw [D.v0_add, D.v0_add]
          calc D.P * D.v0 (-a) * D.v0 (-b) * (D.v0 c * D.v1 (-b)) * (D.P * D.w * D.P)
              = D.P * D.v0 (-a) * D.v0 (-b) * D.v0 c * (D.v1 (-b) * D.P) * D.w * D.P := by
                simp only [mul_assoc]
            _ = _ := by rw [D.v1_mul_P]; simp only [mul_assoc]
  rw [e1]
  simp only [D.P_v0_P, ite_mul, zero_mul, smul_ite, smul_zero]
  have hc : ∀ x : G, (-a + -b + x = 0) ↔ (x = a + b) := fun x => by
    rw [← neg_add, neg_add_eq_zero, eq_comm]
  simp only [hc, Finset.sum_ite_eq', Finset.mem_univ, ite_true, smul_smul, R]

/-! ### Blocks and the cube relation -/

/-- The `(a, b)` block of an operator `Y`: `P v₀(-a) Y v₀(b) P`. -/
noncomputable def blk (Y : Module.End ℂ W) (a b : G) : Module.End ℂ W := D.P * D.v0 (-a) * Y * D.v0 b * D.P

/-- Block multiplication. -/
theorem blk_mul (Y Z : Module.End ℂ W) (a b : G) :
    D.blk (Y * Z) a b = ∑ c, D.blk Y a c * D.blk Z c b := by
  have e : D.blk (Y * Z) a b = D.P * D.v0 (-a) * Y * 1 * Z * D.v0 b * D.P := by
    simp only [blk, mul_one, mul_assoc]
  rw [e, ← D.resolution]
  simp only [Finset.mul_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun c _ => ?_
  calc D.P * D.v0 (-a) * Y * (D.v0 c * D.P * D.v0 (-c)) * Z * D.v0 b * D.P
      = D.P * D.v0 (-a) * Y * D.v0 c * (D.P * D.P) * D.v0 (-c) * Z * D.v0 b * D.P := by
        rw [D.P_idem]; simp only [mul_assoc]
    _ = _ := by simp only [blk, mul_assoc]

theorem blk_one (a b : G) : D.blk 1 a b = if a = b then D.P else 0 := by
  have e : D.blk 1 a b = D.P * D.v0 (-a + b) * D.P := by
    simp only [blk, mul_one, D.v0_add, mul_assoc]
  rw [e, D.P_v0_P]
  simp only [neg_add_eq_zero]

/-- The compressed rotation `C = P w P`. -/
noncomputable def C : Module.End ℂ W := D.P * D.w * D.P

/-- The block matrix of `w`. -/
def Rm : Matrix G G ℂ := Matrix.of D.R

theorem blk_w_pow (k : ℕ) (a b : G) :
    D.blk (D.w ^ (k + 1)) a b = (D.Rm ^ (k + 1)) a b • D.C ^ (k + 1) := by
  induction k generalizing a b with
  | zero => simp only [zero_add, pow_one, Rm, C, Matrix.of_apply]; exact D.key_block a b
  | succ k ih =>
    rw [pow_succ D.w, D.blk_mul]
    simp only [ih]
    have hw : ∀ c, D.blk D.w c b = D.R c b • D.C := fun c => D.key_block c b
    simp only [hw, smul_mul_smul_comm, ← Finset.sum_smul, ← pow_succ]
    congr 1

theorem P_ne_zero : D.P ≠ 0 := by
  intro h
  have := D.resolution
  simp only [h, mul_zero, zero_mul, Finset.sum_const_zero] at this
  exact zero_ne_one this

theorem Rm_cube_blocks (a b : G) :
    (D.Rm ^ 3) a b • D.C ^ 3 = if a = b then D.P else 0 := by
  rw [← D.blk_one, ← D.w_cube]
  exact (D.blk_w_pow 2 a b).symm

/-- `R³` is a non-zero scalar `c` and `C³ = c⁻¹ P`. -/
theorem cube_scalar : ∃ c : ℂ, c ≠ 0 ∧ D.Rm ^ 3 = c • (1 : Matrix G G ℂ) ∧
    D.C ^ 3 = c⁻¹ • D.P := by
  set c := (D.Rm ^ 3) 0 0 with hc
  have h00 : c • D.C ^ 3 = D.P := by simpa using D.Rm_cube_blocks 0 0
  have hc0 : c ≠ 0 := by
    intro h; rw [h, zero_smul] at h00; exact D.P_ne_zero h00.symm
  have hC : D.C ^ 3 = c⁻¹ • D.P := by
    rw [← h00, smul_smul, inv_mul_cancel₀ hc0, one_smul]
  refine ⟨c, hc0, ?_, hC⟩
  ext a b
  have hab := D.Rm_cube_blocks a b
  rw [hC, smul_smul] at hab
  simp only [Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
  split_ifs at hab ⊢ with h
  · have : ((D.Rm ^ 3) a b * c⁻¹ - 1) • D.P = 0 := by rw [sub_smul, hab, one_smul, sub_self]
    rcases smul_eq_zero.mp this with h1 | h1
    · field_simp at h1; linear_combination h1
    · exact absurd h1 D.P_ne_zero
  · rcases smul_eq_zero.mp hab with h1 | h1
    · rcases mul_eq_zero.mp h1 with h2 | h2
      · rw [h2, mul_zero]
      · exact absurd (inv_eq_zero.mp h2) hc0
    · exact absurd h1 D.P_ne_zero

omit [Nontrivial W] [DecidableEq G] in
/-- Trace of an operator against `P`. -/
theorem trace_mul_P (X : Module.End ℂ W) :
    LinearMap.trace ℂ W (X * D.P) = LinearMap.trace ℂ W (D.P * X * D.P) := by
  rw [mul_assoc, LinearMap.trace_mul_comm ℂ D.P, mul_assoc, D.P_idem]

/-- **Trace of the rotation**: `tr w = tr R · tr (P w P)`. -/
theorem trace_w_eq : LinearMap.trace ℂ W D.w = D.Rm.trace * LinearMap.trace ℂ W D.C := by
  conv_lhs => rw [← mul_one D.w, ← D.resolution]
  rw [Finset.mul_sum, map_sum, Matrix.trace, Finset.sum_mul]
  refine Finset.sum_congr rfl fun a _ => ?_
  have e : D.w * (D.v0 a * D.P * D.v0 (-a)) = D.w * D.v0 a * D.P * D.v0 (-a) := by
    simp only [mul_assoc]
  rw [e, LinearMap.trace_mul_comm, ← mul_assoc, ← mul_assoc, D.trace_mul_P]
  have := D.key_block a a
  rw [show D.P * (D.v0 (-a) * D.w * D.v0 a) * D.P = D.P * D.v0 (-a) * D.w * D.v0 a * D.P by
    simp only [mul_assoc], this, map_smul, smul_eq_mul, C]
  rfl

/-- Trace of `P`: `n · tr P = dim W`. -/
theorem card_mul_trace_P [FiniteDimensional ℂ W] :
    (Fintype.card G : ℂ) * LinearMap.trace ℂ W D.P = (finrank ℂ W : ℂ) := by
  rw [← LinearMap.trace_one, ← D.resolution, map_sum]
  have : ∀ a, LinearMap.trace ℂ W (D.v0 a * D.P * D.v0 (-a)) = LinearMap.trace ℂ W D.P := by
    intro a
    rw [LinearMap.trace_mul_comm, ← mul_assoc, D.v0_neg', one_mul]
  simp only [this, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]

/-! ### The explicit inverse and the Gauss sum -/

/-- The explicit inverse of `R`: `S(a, b) = n⁻¹ λ(a)⁻¹ β(a, -a)⁻¹ β(b, a)`. -/
noncomputable def Sm : Matrix G G ℂ :=
  Matrix.of fun a b => ((Fintype.card G : ℂ))⁻¹ * (D.lam a)⁻¹ * (D.β a (-a))⁻¹ * D.β b a

theorem Rm_mul_Sm : D.Rm * D.Sm = 1 := by
  ext a b
  rw [Matrix.mul_apply, Matrix.one_apply]
  have e : ∀ c, D.Rm a c * D.Sm c b = ((Fintype.card G : ℂ))⁻¹ * D.β (b + -a) c := by
    intro c
    simp only [Rm, Sm, R, Matrix.of_apply, D.β_add_left, D.β_neg_left, D.β_neg_right]
    have h1 := D.lam_ne_zero c
    have h2 := D.β_ne_zero c c
    have h3 := D.β_ne_zero a c
    simp only [inv_inv]
    field_simp
  simp only [e, ← Finset.mul_sum, D.sum_β_right, add_neg_eq_zero, eq_comm (a := b)]
  split_ifs
  · exact inv_mul_cancel₀ (cardG_ne_zero (G := G))
  · exact mul_zero _

omit [Fintype G] [DecidableEq G] in
/-- Diagonal entries in quadratic form. -/
theorem Rm_diag (x : G) : D.Rm x x = D.lam x * ((D.β x x)⁻¹) ^ 2 := by
  simp only [Rm, R, Matrix.of_apply, D.β_add_left, D.β_neg_right]
  ring

omit [DecidableEq G] in
theorem Sm_diag (y : G) :
    D.Sm y y = ((Fintype.card G : ℂ))⁻¹ * (D.lam y)⁻¹ * (D.β y y) ^ 2 := by
  simp only [Sm, Matrix.of_apply, D.β_neg_right, inv_inv]
  ring

omit [DecidableEq G] in
theorem diag_shift (y h : G) :
    D.Rm (y + h) (y + h) * D.Sm y y =
      ((Fintype.card G : ℂ))⁻¹ * D.Rm h h * D.β y (-(h + h + h)) := by
  rw [D.Rm_diag, D.Sm_diag, D.Rm_diag, D.lam_add, D.β_add_left, D.β_add_right,
    D.β_add_right, D.β_neg_right, D.β_add_right, D.β_add_right, D.β_symm h y]
  have h1 := D.lam_ne_zero y
  have h2 := D.β_ne_zero y y
  have h3 := D.β_ne_zero y h
  have h4 := D.β_ne_zero h h
  field_simp

/-- **Gauss sum**: if `3 ∤ n` then `tr R · tr R⁻¹ = 1`. -/
theorem trace_Rm_mul_trace_Sm (h3 : ¬ 3 ∣ Fintype.card G) :
    D.Rm.trace * D.Sm.trace = 1 := by
  have hz : ∀ h : G, -(h + h + h) = 0 ↔ h = 0 := by
    intro h
    constructor
    · intro hh
      have hx : 3 • h = 0 := by
        rw [neg_eq_zero] at hh; rw [← hh]; abel
      have o1 := addOrderOf_dvd_of_nsmul_eq_zero hx
      have o2 := addOrderOf_dvd_card (x := h)
      have : addOrderOf h = 1 := by
        rcases (Nat.dvd_prime (by norm_num : Nat.Prime 3)).mp o1 with e | e
        · exact e
        · exact absurd (e ▸ o2) h3
      exact AddMonoid.addOrderOf_eq_one_iff.mp this
    · intro hh; subst hh; simp
  have e1 : D.Rm.trace * D.Sm.trace =
      ∑ y, ∑ h, D.Rm (y + h) (y + h) * D.Sm y y := by
    rw [Matrix.trace, Matrix.trace, Finset.sum_mul_sum, Finset.sum_comm]
    refine Finset.sum_congr rfl fun y _ => ?_
    exact (Fintype.sum_equiv (Equiv.addLeft y) _ _ (fun _ => rfl)).symm
  rw [e1, Finset.sum_comm]
  simp only [D.diag_shift, ← Finset.mul_sum, D.sum_β_left, hz]
  simp only [mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ite_true]
  rw [D.Rm_diag, D.lam_zero, D.β_zero_left]
  field_simp [cardG_ne_zero (G := G)]

theorem Rm_sq : D.Rm ^ 2 = ((D.Rm ^ 3) 0 0) • D.Sm := by
  obtain ⟨c, -, hR3, -⟩ := D.cube_scalar
  have hc : (D.Rm ^ 3) 0 0 = c := by rw [hR3]; simp
  rw [hc, ← mul_one (D.Rm ^ 2), ← D.Rm_mul_Sm, ← mul_assoc, ← pow_succ, hR3, smul_mul_assoc,
    one_mul]

omit [Nontrivial W] [DecidableEq G] in
theorem C_mul_P : D.C * D.P = D.C := by simp only [C, mul_assoc, D.P_idem]
omit [Nontrivial W] [DecidableEq G] in
theorem P_mul_C : D.P * D.C = D.C := by simp only [C, ← mul_assoc, D.P_idem]

/-- The norm form of an Eisenstein integer with natural coordinates. -/
theorem eisenstein_norm {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r : Fin 3 → ℕ) :
    (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (r i : ℂ) * ω ^ (2 * (i : ℕ))) =
      ((r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) : ℂ) := by
  have hω3 : ω ^ 3 = 1 := hω.pow_eq_one
  have hsum : 1 + ω + ω ^ 2 = 0 := by
    have := hω.geom_sum_eq_zero (by norm_num)
    simpa [Finset.sum_range_succ] using this
  simp only [Fin.sum_univ_three, Fin.val_zero, Fin.val_one, Fin.val_two]
  push_cast
  linear_combination (↑(r 0) * ↑(r 1) + ↑(r 1) * ↑(r 2) + ↑(r 2) * ↑(r 0)) * hsum +
    (↑(r 0) * ↑(r 2) * ω + ↑(r 1) ^ 2 + ↑(r 1) * ↑(r 2) * (ω ^ 2 + ω) +
      ↑(r 2) ^ 2 * (ω ^ 3 + 1)) * hω3

/-- **Main theorem (algebraic third-rotation trace).** If `3 ∤ |G|`, the trace of `w` is a product
`(r₀ + r₁ω + r₂ω²)(m₀ + m₁ω + m₂ω²)` of Eisenstein integers with natural coordinates, where
`∑ r = |G|`, `|G| ∑ m = dim W`, and the first factor is a unit: `r₀² + r₁² + r₂² - r₀r₁ - r₁r₂ -
r₂r₀ = 1`. -/
theorem trace_w [FiniteDimensional ℂ W] (h3 : ¬ 3 ∣ Fintype.card G) {ω : ℂ} (hω : IsPrimitiveRoot ω 3) :
    ∃ r m : Fin 3 → ℕ, ∑ i, r i = Fintype.card G ∧
      Fintype.card G * ∑ i, m i = finrank ℂ W ∧
      (r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) = 1 ∧
      LinearMap.trace ℂ W D.w =
        (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) := by
  obtain ⟨c, hc0, hR3, hC3⟩ := D.cube_scalar
  have hc : (D.Rm ^ 3) 0 0 = c := by rw [hR3]; simp
  obtain ⟨μ, hμ⟩ := IsAlgClosed.exists_pow_nat_eq c (by norm_num : 0 < 3)
  have hμ0 : μ ≠ 0 := by rintro rfl; simp at hμ; exact hc0 hμ.symm
  -- the matrix side
  set f : Module.End ℂ (G → ℂ) := Matrix.toLin' (μ⁻¹ • D.Rm) with hf
  have hf3 : f ^ 3 = 1 := by
    rw [hf, ← Matrix.toLin'_pow, smul_pow, hR3, smul_smul, inv_pow, hμ, inv_mul_cancel₀ hc0,
      one_smul, Matrix.toLin'_one]
    rfl
  obtain ⟨r, hr1, hr2, hr3⟩ := order_three_trace hω (e := 1) (f := f) (mul_one f) (one_mul f) hf3
  have htf : LinearMap.trace ℂ _ f = μ⁻¹ * D.Rm.trace := by
    rw [hf, Matrix.trace_toLin'_eq, Matrix.trace_smul, smul_eq_mul]
  have htf2 : LinearMap.trace ℂ _ (f ^ 2) = μ * D.Sm.trace := by
    rw [hf, ← Matrix.toLin'_pow, Matrix.trace_toLin'_eq, smul_pow, D.Rm_sq, hc, smul_smul,
      Matrix.trace_smul, smul_eq_mul, inv_pow, ← hμ]
    field_simp
  -- the operator side
  set g : Module.End ℂ W := μ • D.C with hg
  have hgP : g * D.P = g := by rw [hg, smul_mul_assoc, D.C_mul_P]
  have hPg : D.P * g = g := by rw [hg, mul_smul_comm, D.P_mul_C]
  have hg3 : g ^ 3 = D.P := by
    rw [hg, smul_pow, hC3, smul_smul, hμ, mul_inv_cancel₀ hc0, one_smul]
  obtain ⟨m, hm1, hm2, -⟩ := order_three_trace hω hgP hPg hg3
  refine ⟨r, m, ?_, ?_, ?_, ?_⟩
  · have : ((∑ i, r i : ℕ) : ℂ) = (Fintype.card G : ℂ) := by
      rw [hr1, LinearMap.trace_one, Module.finrank_fintype_fun_eq_card]
    exact_mod_cast this
  · have : ((Fintype.card G * ∑ i, m i : ℕ) : ℂ) = (finrank ℂ W : ℂ) := by
      rw [Nat.cast_mul, hm1, D.card_mul_trace_P]
    exact_mod_cast this
  · have h := D.trace_Rm_mul_trace_Sm h3
    have : ((r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) : ℂ) = 1 := by
      rw [← eisenstein_norm hω, ← hr2, ← hr3, htf, htf2, ← h]
      field_simp
    exact_mod_cast this
  · rw [← hr2, ← hm2, htf, D.trace_w_eq, hg, map_smul, smul_eq_mul]
    field_simp

end Data

/-! ### Arithmetic consequences -/

/-- `1` and `ω` are linearly independent over `ℤ`. -/
theorem int_lin_indep {ω : ℂ} (hω : IsPrimitiveRoot ω 3) {x y : ℤ}
    (h : (x : ℂ) + y * ω = 0) : x = 0 ∧ y = 0 := by
  have hsum : 1 + ω + ω ^ 2 = 0 := by
    have := hω.geom_sum_eq_zero (by norm_num)
    simpa [Finset.sum_range_succ] using this
  have h2 : ((x ^ 2 - x * y + y ^ 2 : ℤ) : ℂ) = 0 := by
    push_cast
    linear_combination (y : ℂ) ^ 2 * hsum + ((x : ℂ) - y - y * ω) * h
  have h3 : x ^ 2 - x * y + y ^ 2 = 0 := by exact_mod_cast h2
  constructor <;> nlinarith [sq_nonneg (x - y), sq_nonneg x, sq_nonneg y]

/-- Expansion of a product of Eisenstein integers in the basis `1, ω`. -/
theorem eisenstein_mul {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r m : Fin 3 → ℕ) :
    (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) =
      ((((r 0 : ℤ) - r 2) * ((m 0 : ℤ) - m 2) - ((r 1 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) : ℤ) : ℂ) +
      ((((r 0 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) + ((r 1 : ℤ) - r 2) * ((m 0 : ℤ) - m 2) -
        ((r 1 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) : ℤ) : ℂ) * ω := by
  have hsum : 1 + ω + ω ^ 2 = 0 := by
    have := hω.geom_sum_eq_zero (by norm_num)
    simpa [Finset.sum_range_succ] using this
  have h2 : ω ^ 2 = -1 - ω := by linear_combination hsum
  simp only [Fin.sum_univ_three, Fin.val_zero, Fin.val_one, Fin.val_two, pow_zero, pow_one, h2]
  push_cast
  linear_combination (((r 1 : ℂ) - r 2) * ((m 1 : ℂ) - m 2)) * h2

/-- The integer equations behind the third-inventory table. -/
theorem eisenstein_eqs {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r m : Fin 3 → ℕ) (T : ℤ)
    (h : (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) = T) :
    ((r 0 : ℤ) - r 2) * ((m 0 : ℤ) - m 2) - ((r 1 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) = T ∧
      ((r 0 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) + ((r 1 : ℤ) - r 2) * ((m 0 : ℤ) - m 2) -
        ((r 1 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) = 0 := by
  rw [eisenstein_mul hω] at h
  have := int_lin_indep hω (x := ((r 0 : ℤ) - r 2) * ((m 0 : ℤ) - m 2) -
      ((r 1 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) - T)
    (y := ((r 0 : ℤ) - r 2) * ((m 1 : ℤ) - m 2) + ((r 1 : ℤ) - r 2) * ((m 0 : ℤ) - m 2) -
        ((r 1 : ℤ) - r 2) * ((m 1 : ℤ) - m 2)) (by push_cast at h ⊢; linear_combination h)
  exact ⟨by linarith [this.1], this.2⟩

/-- The six units: the norm-one condition bounds the coordinates. -/
theorem unit_bounds {A B : ℤ} (h : A ^ 2 - A * B + B ^ 2 = 1) :
    -1 ≤ A ∧ A ≤ 1 ∧ -1 ≤ B ∧ B ≤ 1 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> nlinarith [sq_nonneg (A - B), sq_nonneg (A + B), sq_nonneg A,
    sq_nonneg B, sq_nonneg (2 * A - B), sq_nonneg (2 * B - A)]

/-- **`n ≡ 2 (mod 3)` is impossible when `tr w = dim W / n`** (unless `W = 0`): if the unit
factor has `∑ r ≡ 2 (mod 3)` and the product equals `∑ m`, then `∑ m = 0`. -/
theorem third_inventory_two {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r m : Fin 3 → ℕ)
    (hr : (∑ i, r i) % 3 = 2)
    (hnorm : (r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) = 1)
    (h : (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) =
      ((∑ i, m i : ℕ) : ℂ)) :
    ∑ i, m i = 0 := by
  have h' := eisenstein_eqs hω r m (∑ i, m i : ℕ) (by exact_mod_cast h)
  simp only [Fin.sum_univ_three] at hr h' ⊢
  push_cast at h'
  obtain ⟨e1, e2⟩ := h'
  have hn : ((r 0 : ℤ) - r 2) ^ 2 - ((r 0 : ℤ) - r 2) * ((r 1 : ℤ) - r 2) +
      ((r 1 : ℤ) - r 2) ^ 2 = 1 := by linear_combination hnorm
  obtain ⟨a1, a2, b1, b2⟩ := unit_bounds hn
  have hr' : ((r 0 : ℤ) + r 1 + r 2) % 3 = 2 := by exact_mod_cast hr
  generalize hA : (r 0 : ℤ) - r 2 = A at *
  generalize hB : (r 1 : ℤ) - r 2 = B at *
  interval_cases A <;> interval_cases B <;> omega

/-- If `tr w = 0` then the three phases have equal multiplicity. -/
theorem third_inventory_zero {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r m : Fin 3 → ℕ)
    (hnorm : (r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) = 1)
    (h : (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) = 0) :
    m 0 = m 2 ∧ m 1 = m 2 := by
  have h' := eisenstein_eqs hω r m 0 (by exact_mod_cast h)
  obtain ⟨e1, e2⟩ := h'
  have hn : ((r 0 : ℤ) - r 2) ^ 2 - ((r 0 : ℤ) - r 2) * ((r 1 : ℤ) - r 2) +
      ((r 1 : ℤ) - r 2) ^ 2 = 1 := by linear_combination hnorm
  obtain ⟨a1, a2, b1, b2⟩ := unit_bounds hn
  generalize hA : (r 0 : ℤ) - r 2 = A at *
  generalize hB : (r 1 : ℤ) - r 2 = B at *
  interval_cases A <;> interval_cases B <;> omega

/-- If `∑ r ≡ 1 (mod 3)` and the product equals `∑ m`, then `m` is concentrated in one phase. -/
theorem third_inventory_one {ω : ℂ} (hω : IsPrimitiveRoot ω 3) (r m : Fin 3 → ℕ)
    (hr : (∑ i, r i) % 3 = 1)
    (hnorm : (r 0 ^ 2 + r 1 ^ 2 + r 2 ^ 2 - r 0 * r 1 - r 1 * r 2 - r 2 * r 0 : ℤ) = 1)
    (h : (∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ)) * (∑ i : Fin 3, (m i : ℂ) * ω ^ (i : ℕ)) =
      ((∑ i, m i : ℕ) : ℂ)) :
    (m 1 = 0 ∧ m 2 = 0) ∨ (m 0 = 0 ∧ m 2 = 0) ∨ (m 0 = 0 ∧ m 1 = 0) := by
  have h' := eisenstein_eqs hω r m (∑ i, m i : ℕ) (by exact_mod_cast h)
  simp only [Fin.sum_univ_three] at hr h'
  push_cast at h'
  obtain ⟨e1, e2⟩ := h'
  have hn : ((r 0 : ℤ) - r 2) ^ 2 - ((r 0 : ℤ) - r 2) * ((r 1 : ℤ) - r 2) +
      ((r 1 : ℤ) - r 2) ^ 2 = 1 := by linear_combination hnorm
  obtain ⟨a1, a2, b1, b2⟩ := unit_bounds hn
  have hr' : ((r 0 : ℤ) + r 1 + r 2) % 3 = 1 := by exact_mod_cast hr
  generalize hA : (r 0 : ℤ) - r 2 = A at *
  generalize hB : (r 1 : ℤ) - r 2 = B at *
  interval_cases A <;> interval_cases B <;> omega

end ThirdRot

end AutoTQFT

namespace AutoTQFT

namespace ThirdRot

open Module

variable {W : Type*} [AddCommGroup W] [Module ℂ W] [FiniteDimensional ℂ W] [Nontrivial W]
  {G : Type*} [AddCommGroup G] [Fintype G] [DecidableEq G]

/-- **Third-rotation exclusion (abstract form).** In the trivial-character branch, if
`|G| ≡ 2 (mod 3)` then `tr w` cannot equal `dim W / |G|`. -/
theorem Data.trace_w_ne_of_two (D : Data W G) (h2 : Fintype.card G % 3 = 2)
    (htr : (Fintype.card G : ℂ) * LinearMap.trace ℂ W D.w = (finrank ℂ W : ℂ)) : False := by
  obtain ⟨ω, hω⟩ : ∃ ω : ℂ, IsPrimitiveRoot ω 3 := ⟨_, Complex.isPrimitiveRoot_exp 3 (by norm_num)⟩
  have h3 : ¬ 3 ∣ Fintype.card G := by omega
  obtain ⟨r, m, hr, hm, hn, ht⟩ := D.trace_w h3 hω
  have hcard : (Fintype.card G : ℂ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have hsum : (Fintype.card G : ℂ) * ((∑ i, m i : ℕ) : ℂ) = (finrank ℂ W : ℂ) := by
    exact_mod_cast hm
  have htr' : LinearMap.trace ℂ W D.w = ((∑ i, m i : ℕ) : ℂ) :=
    mul_left_cancel₀ hcard (htr.trans hsum.symm)
  have h0 := third_inventory_two hω r m (by rw [hr]; exact h2) hn (ht.symm.trans htr')
  rw [h0, mul_zero] at hm
  exact (Module.finrank_pos (R := ℂ) (M := W)).ne hm

/-- In the trivial-character branch with `3 ∤ |G|`, `tr w = 0` forces the three eigenvalue phases
of the compressed rotation to have equal multiplicity; in particular `3 ∣ dim W / |G|`. -/
theorem Data.three_dvd_of_trace_w_eq_zero (D : Data W G) (h3 : ¬ 3 ∣ Fintype.card G)
    (htr : LinearMap.trace ℂ W D.w = 0) : ∃ t : ℕ, finrank ℂ W = Fintype.card G * (3 * t) := by
  obtain ⟨ω, hω⟩ : ∃ ω : ℂ, IsPrimitiveRoot ω 3 := ⟨_, Complex.isPrimitiveRoot_exp 3 (by norm_num)⟩
  obtain ⟨r, m, -, hm, hn, ht⟩ := D.trace_w h3 hω
  obtain ⟨e0, e1⟩ := third_inventory_zero hω r m hn (ht.symm.trans htr)
  refine ⟨m 2, ?_⟩
  rw [← hm, Fin.sum_univ_three, e0, e1]
  ring

end ThirdRot

end AutoTQFT
