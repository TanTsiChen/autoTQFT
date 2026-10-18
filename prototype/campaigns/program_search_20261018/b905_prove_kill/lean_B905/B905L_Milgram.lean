import B905L_R56

/-! Lean v4.35 port: Mathlib v4.35 finds `AddCommGroup (ZMod 2)` through the simple-nilpotent
instance, which is not reducibly the ring structure; use the ring structure throughout. -/
attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 7: Milgram's sign formula for 2-elementary even lattices (proved)

Continuation of `B905L_R56.lean`. The main result is `B905.Milgram.milgramSignClaim_holds`:
the Round 5 statement `B905.Disc.DualPair.MilgramSignClaim` holds for every 2-elementary even
dual pair. Equivalently (`milgram_sign`): if `H` is positive definite, then `4 ∣ d` and the
Gauss sum of the discriminant form `q_A` is positive iff `8 ∣ d`.

Proof outline (all steps are formalized below):

1. **Analytic input** (`gauss_sum_even_modulus`): the quadratic Gauss sum
   `∑_{r mod 2m} exp(π i r² / (2m)) = (1 + i) √m`. It is derived from Mathlib's functional
   equation of the Jacobi theta function (`jacobiTheta₂_functional_equation`): the value
   `θ(1/(2m) + it)` is computed exactly in two ways (residue classes mod `2m`, and two theta
   transformations), and `t → 0⁺` is taken (`residue_sum_identity`, `tendsto_jacobiTheta₂_one`).
2. **Finite Fourier analysis on `(ℤ/N)^d`**: box sums of periodic functions (`boxSum`,
   `boxSum_shift`), orthogonality of characters (`orth_vec`), fibre counting (`sum_comp_hom`).
3. **Diagonalization**: rational Gram–Schmidt and clearing denominators give an integer `C` with
   `det C > 0` and `Cᵀ H C = diag(dd)` (`exists_int_orth_pos`); positivity gives `ddᵢ = 2mᵢ > 0`.
4. **Change of lattice** (`boxSum_comp`): the box sum of `x ↦ g(Cᵀx)`, where
   `g(z) = exp(π i ∑ zᵢ²/ddᵢ)`, is a positive integer multiple of the box sum of `g`. This is the
   classical invariance of discriminant Gauss sums under passing to a sublattice of finite index,
   done with explicit characters.
5. **Bridge** (`gDiag_ct_eq_sgn`, `boxSum_sgn`): `g(Cᵀx) = (-1)^{q_A(x mod 2)}`, and the box sum
   of that function is a positive multiple of `gauss (qA A)`.
6. **Conclusion** (`sign_of_eq_one_add_I_pow`): `gauss(q_A) · (positive) = (positive) · (1+i)^d`,
   which forces `4 ∣ d` and fixes the sign.
-/


open Complex Filter Topology Real

namespace B905.Milgram

/-- Normalize a ring identity in `ℂ` using `I ^ 2 = -1`. -/
macro "ring_I" : tactic =>
  `(tactic| (ring_nf <;> (try simp only [I_sq, I_pow_four]) <;> (try ring_nf)))

/-- Splitting a summable series over `ℤ` into residue classes modulo `N`. -/
lemma tsum_int_eq_sum_residue (N : ℕ) [NeZero N] (f : ℤ → ℂ) (hf : Summable f) :
    ∑' n, f n = ∑ r : Fin N, ∑' k : ℤ, f (k * N + r) := by
  have e1 : ∑' n, f n = ∑' p : ℤ × Fin N, f (p.1 * N + p.2) := by
    rw [← (Int.divModEquiv N).symm.tsum_eq]; rfl
  have hs : Summable (fun p : ℤ × Fin N => f (p.1 * N + p.2)) :=
    (Int.divModEquiv N).symm.summable_iff.2 hf
  have e2 : ∑' p : ℤ × Fin N, f (p.1 * N + p.2) = ∑' p : Fin N × ℤ, f (p.2 * N + p.1) := by
    rw [← (Equiv.prodComm (Fin N) ℤ).tsum_eq]; rfl
  have hs2 : Summable (fun p : Fin N × ℤ => f (p.2 * N + p.1)) :=
    (Equiv.prodComm (Fin N) ℤ).summable_iff.2 hs
  rw [e1, e2, hs2.tsum_prod' (fun r => hs2.comp_injective (fun a b h => by
    simpa using h)), tsum_fintype]

lemma term_residue (m : ℕ) (hm : 0 < m) (t : ℝ) (k : ℤ) (r : ℕ) :
    cexp (π * I * (((k * (2 * m : ℕ) + r : ℤ)) : ℂ) ^ 2 * (1 / (2 * m) + I * t)) =
      cexp (π * I * (r : ℂ) ^ 2 / (2 * m)) * cexp (-π * t * (r : ℂ) ^ 2) *
        jacobiTheta₂_term k (I * (2 * m) * r * t) (I * (2 * m) ^ 2 * t) := by
  unfold jacobiTheta₂_term
  rw [← Complex.exp_add, ← Complex.exp_add, Complex.exp_eq_exp_iff_exists_int]
  refine ⟨k ^ 2 * m + k * r, ?_⟩
  have hm' : (m : ℂ) ≠ 0 := by exact_mod_cast hm.ne'
  push_cast
  field_simp
  ring_nf
  rw [I_sq]
  ring
lemma sqrt_cpow_half_ofReal {x : ℝ} (hx : 0 ≤ x) :
    ((x : ℂ)) ^ (1 / 2 : ℂ) = ((Real.sqrt x : ℝ) : ℂ) := by
  rw [Real.sqrt_eq_rpow, Complex.ofReal_cpow hx]; push_cast; ring_nf

lemma theta_add_sqrt (m : ℕ) (hm : 0 < m) (t : ℝ) (ht : 0 < t) :
    (-I * (I * (2 * m) ^ 2 * t)) ^ (1 / 2 : ℂ) = ((2 * m * Real.sqrt t : ℝ) : ℂ) := by
  have : -I * (I * (2 * (m : ℂ)) ^ 2 * t) = (((2 * m) ^ 2 * t : ℝ) : ℂ) := by
    push_cast; ring_nf; rw [I_sq]; ring
  rw [this, sqrt_cpow_half_ofReal (by positivity), Real.sqrt_mul (by positivity),
    Real.sqrt_sq (by positivity)]

/-- **Residue-class form of the theta function at `1/(2m) + it`.** -/
lemma theta_residue (m : ℕ) (hm : 0 < m) (t : ℝ) (ht : 0 < t) :
    jacobiTheta₂ 0 (1 / (2 * m) + I * t) =
      1 / ((2 * m * Real.sqrt t : ℝ) : ℂ) * ∑ r : Fin (2 * m),
        cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) *
          jacobiTheta₂ (((r : ℕ) : ℂ) / (2 * m)) (I / ((2 * m) ^ 2 * t)) := by
  haveI : NeZero (2 * m) := ⟨by omega⟩
  have hτ : 0 < (1 / (2 * (m : ℂ)) + I * t).im := by simp [ht]
  have hs := (summable_jacobiTheta₂_term_iff 0 _).2 hτ
  unfold jacobiTheta₂
  rw [tsum_int_eq_sum_residue (2 * m) _ hs, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun r _ => ?_)
  have hm' : (m : ℂ) ≠ 0 := by exact_mod_cast hm.ne'
  have ht' : (t : ℂ) ≠ 0 := by exact_mod_cast ht.ne'
  have hst : (Real.sqrt t : ℂ) ≠ 0 := by
    exact_mod_cast (Real.sqrt_pos.2 ht).ne'
  have e1 : ∀ k : ℤ, jacobiTheta₂_term (k * ((2 * m : ℕ) : ℤ) + ((r : ℕ) : ℤ)) 0
      (1 / (2 * m) + I * t) = cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) *
        cexp (-π * t * ((r : ℕ) : ℂ) ^ 2) *
        jacobiTheta₂_term k (I * (2 * m) * (r : ℕ) * t) (I * (2 * m) ^ 2 * t) := by
    intro k
    rw [← term_residue m hm t k r]
    unfold jacobiTheta₂_term
    congr 1
    push_cast; ring
  simp_rw [e1]
  rw [tsum_mul_left]
  change _ * jacobiTheta₂ _ _ = _
  rw [jacobiTheta₂_functional_equation, theta_add_sqrt m hm t ht]
  have e2 : cexp (-π * t * ((r : ℕ) : ℂ) ^ 2) *
      cexp (-π * I * (I * (2 * m) * (r : ℕ) * t) ^ 2 / (I * (2 * m) ^ 2 * t)) = 1 := by
    rw [← Complex.exp_add, ← Complex.exp_zero]
    congr 1
    field_simp
    ring_nf
    rw [I_sq]
    ring
  have e3 : I * (2 * m) * (r : ℕ) * t / (I * (2 * m) ^ 2 * t) = ((r : ℕ) : ℂ) / (2 * m) := by
    field_simp
  have e4 : -1 / (I * (2 * m) ^ 2 * t) = I / ((2 * m) ^ 2 * t) := by
    calc -1 / (I * (2 * m) ^ 2 * t) = (-1 / I) / ((2 * m) ^ 2 * t) := by ring
      _ = I / ((2 * m) ^ 2 * t) := by rw [div_I]; ring
  rw [e3, e4]
  calc cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) * cexp (-π * t * ((r : ℕ) : ℂ) ^ 2) *
        (1 / ((2 * m * Real.sqrt t : ℝ) : ℂ) *
          cexp (-π * I * (I * (2 * m) * (r : ℕ) * t) ^ 2 / (I * (2 * m) ^ 2 * t)) *
            jacobiTheta₂ (((r : ℕ) : ℂ) / (2 * m)) (I / ((2 * m) ^ 2 * t)))
      = 1 / ((2 * m * Real.sqrt t : ℝ) : ℂ) * (cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) *
          jacobiTheta₂ (((r : ℕ) : ℂ) / (2 * m)) (I / ((2 * m) ^ 2 * t))) *
          (cexp (-π * t * ((r : ℕ) : ℂ) ^ 2) *
          cexp (-π * I * (I * (2 * m) * (r : ℕ) * t) ^ 2 / (I * (2 * m) ^ 2 * t))) := by ring
    _ = _ := by rw [e2, mul_one]; rfl


lemma jacobiTheta₂_add_two_mul_nat (z τ : ℂ) (m : ℕ) :
    jacobiTheta₂ z (τ + 2 * m) = jacobiTheta₂ z τ := by
  induction m with
  | zero => simp
  | succ n ih =>
    rw [show τ + 2 * ((n + 1 : ℕ) : ℂ) = (τ + 2 * n) + 2 by push_cast; ring,
      jacobiTheta₂_add_right, ih]

lemma cpow_half_ofReal_mul {t : ℝ} (ht : 0 < t) {x : ℂ} (hx : x ≠ 0) :
    ((t : ℂ) * x) ^ (1 / 2 : ℂ) = ((Real.sqrt t : ℝ) : ℂ) * x ^ (1 / 2 : ℂ) := by
  have htx : (t : ℂ) * x ≠ 0 := mul_ne_zero (by exact_mod_cast ht.ne') hx
  rw [cpow_def_of_ne_zero htx, cpow_def_of_ne_zero hx, log_ofReal_mul ht hx, add_mul, Complex.exp_add,
    ← sqrt_cpow_half_ofReal ht.le, cpow_def_of_ne_zero (by exact_mod_cast ht.ne'),
    Complex.ofReal_log ht.le]

/-- **Two theta transformations.** -/
lemma theta_double_transform (m : ℕ) (hm : 0 < m) (t : ℝ) (ht : 0 < t) :
    jacobiTheta₂ 0 (1 / (2 * m) + I * t) =
      1 / ((-I * (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ) *
        (((Real.sqrt t : ℝ) : ℂ) * (2 * m / (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ))) *
        jacobiTheta₂ 0 (-1 / (2 * m) + I / ((2 * m) ^ 2 * t)) := by
  set τ : ℂ := 1 / (2 * m) + I * t with hτdef
  have hm' : (m : ℂ) ≠ 0 := by exact_mod_cast hm.ne'
  have ht' : (t : ℂ) ≠ 0 := by exact_mod_cast ht.ne'
  have hτ : τ ≠ 0 := by
    intro h
    have := congrArg Complex.im h
    simp [hτdef] at this
    exact ht.ne' this
  have h1 := jacobiTheta₂_functional_equation 0 τ
  simp only [zero_pow two_ne_zero, mul_zero, zero_div, Complex.exp_zero, mul_one] at h1
  rw [h1, ← jacobiTheta₂_add_two_mul_nat 0 (-1 / τ) m]
  have hw : -1 / τ + 2 * m = 2 * m * I * t / τ := by
    rw [eq_div_iff hτ, add_mul, div_mul_cancel₀ _ hτ, hτdef]
    field_simp
    ring_I
  rw [hw]
  have h2 := jacobiTheta₂_functional_equation 0 (2 * m * I * t / τ)
  simp only [zero_pow two_ne_zero, mul_zero, zero_div, Complex.exp_zero, mul_one] at h2
  rw [h2]
  have e1 : -I * (2 * m * I * t / τ) = (t : ℂ) * (2 * m / τ) := by
    field_simp
    ring_I
  have e2 : -1 / (2 * m * I * t / τ) = -1 / (2 * m) + I / ((2 * m) ^ 2 * t) := by
    rw [hτdef]
    field_simp
    ring_I
  rw [e1, e2, cpow_half_ofReal_mul ht (div_ne_zero (by simp [hm']) hτ)]
  ring


/-- `θ(z, a + iT) → 1` as `T → ∞`. -/
lemma tendsto_jacobiTheta₂_one (z : ℂ) (a : ℝ) :
    Tendsto (fun T : ℝ => jacobiTheta₂ z (a + I * T)) atTop (𝓝 1) := by
  have hsum : Summable (fun n : ℤ => Real.exp (-π * (1 * n ^ 2 - 2 * |z.im| * |n|))) := by
    simpa using summable_pow_mul_jacobiTheta₂_term_bound |z.im| one_pos 0
  have hlim : ∀ n : ℤ, Tendsto (fun T : ℝ => jacobiTheta₂_term n z (a + I * T)) atTop
      (𝓝 (if n = 0 then 1 else 0)) := by
    intro n
    by_cases hn : n = 0
    · subst hn
      simp [jacobiTheta₂_term]
    · rw [if_neg hn, tendsto_zero_iff_norm_tendsto_zero]
      simp_rw [norm_jacobiTheta₂_term]
      have hn2 : (0 : ℝ) < (n : ℝ) ^ 2 := by positivity
      refine Real.tendsto_exp_atBot.comp ?_
      have : Tendsto (fun T : ℝ => -π * (n : ℝ) ^ 2 * T) atTop atBot := by
        refine tendsto_atTop_atBot.2 (fun b => ⟨b / (-π * (n : ℝ) ^ 2), fun T hT => ?_⟩)
        have hneg : -π * (n : ℝ) ^ 2 < 0 := by nlinarith [Real.pi_pos]
        rw [div_le_iff_of_neg hneg] at hT
        linarith
      refine (tendsto_atBot_add_const_right _ (-2 * π * n * z.im) this).congr (fun T => ?_)
      simp only [add_im, ofReal_im, mul_im, I_re, I_im, ofReal_re, zero_mul, one_mul, zero_add]
      ring
  have hbound : ∀ᶠ T : ℝ in atTop, ∀ n : ℤ,
      ‖jacobiTheta₂_term n z (a + I * T)‖ ≤ Real.exp (-π * (1 * n ^ 2 - 2 * |z.im| * |n|)) := by
    filter_upwards [eventually_ge_atTop 1] with T hT n
    exact norm_jacobiTheta₂_term_le one_pos le_rfl (by simpa using hT) n
  have := tendsto_tsum_of_dominated_convergence hsum hlim hbound
  simpa [tsum_ite_eq, jacobiTheta₂] using this

lemma tendsto_inv_scaled (m : ℕ) (hm : 0 < m) :
    Tendsto (fun t : ℝ => 1 / ((2 * m) ^ 2 * t)) (𝓝[>] 0) atTop := by
  have hc : (0 : ℝ) < (2 * m) ^ 2 := by positivity
  have := (tendsto_inv_nhdsGT_zero (𝕜 := ℝ)).const_mul_atTop (inv_pos.2 hc)
  refine this.congr (fun t => ?_)
  field_simp

/-- The residue-side theta factors tend to `1` as `t → 0⁺`. -/
lemma tendsto_theta_residue (m : ℕ) (hm : 0 < m) (x : ℂ) :
    Tendsto (fun t : ℝ => jacobiTheta₂ x (I / ((2 * m) ^ 2 * t))) (𝓝[>] 0) (𝓝 1) := by
  have := (tendsto_jacobiTheta₂_one x 0).comp (tendsto_inv_scaled m hm)
  refine this.congr (fun t => ?_)
  simp only [Function.comp, ofReal_zero, zero_add]
  congr 1
  push_cast
  ring

lemma tendsto_theta_cusp (m : ℕ) (hm : 0 < m) :
    Tendsto (fun t : ℝ => jacobiTheta₂ 0 (-1 / (2 * m) + I / ((2 * m) ^ 2 * t))) (𝓝[>] 0)
      (𝓝 1) := by
  have := (tendsto_jacobiTheta₂_one 0 (-1 / (2 * m))).comp (tendsto_inv_scaled m hm)
  refine this.congr (fun t => ?_)
  simp only [Function.comp]
  congr 1
  push_cast
  ring


/-- The exact identity behind the evaluation, valid for every `t > 0`. -/
lemma residue_sum_identity (m : ℕ) (hm : 0 < m) (t : ℝ) (ht : 0 < t) :
    ∑ r : Fin (2 * m), cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) *
        jacobiTheta₂ (((r : ℕ) : ℂ) / (2 * m)) (I / ((2 * m) ^ 2 * t)) =
      2 * m / ((-I * (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ) *
        (2 * m / (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ)) *
        jacobiTheta₂ 0 (-1 / (2 * m) + I / ((2 * m) ^ 2 * t)) := by
  have h := (theta_residue m hm t ht).symm.trans (theta_double_transform m hm t ht)
  have hst : (Real.sqrt t : ℂ) ≠ 0 := by exact_mod_cast (Real.sqrt_pos.2 ht).ne'
  have hm' : (m : ℂ) ≠ 0 := by exact_mod_cast hm.ne'
  have hc : (((2 * m * Real.sqrt t : ℝ)) : ℂ) ≠ 0 := by push_cast; simp [hm', hst]
  have hτ : (1 / (2 * (m : ℂ)) + I * t) ≠ 0 := by
    intro h0
    have := congrArg Complex.im h0
    simp at this
    exact ht.ne' this
  have hA : (-I * (1 / (2 * (m : ℂ)) + I * t)) ^ (1 / 2 : ℂ) ≠ 0 := by
    rw [Ne, cpow_eq_zero_iff, not_and_or]
    exact Or.inl (mul_ne_zero (neg_ne_zero.2 I_ne_zero) hτ)
  have hB : (2 * (m : ℂ) / (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ) ≠ 0 := by
    rw [Ne, cpow_eq_zero_iff, not_and_or]
    exact Or.inl (div_ne_zero (by simp [hm']) hτ)
  rw [one_div, inv_mul_eq_iff_eq_mul₀ hc] at h
  rw [h]
  push_cast
  field_simp

lemma cpow_half_neg_I : (-I) ^ (1 / 2 : ℂ) = cexp (-(π / 4) * I) := by
  rw [cpow_def_of_ne_zero (neg_ne_zero.2 I_ne_zero), log_neg_I]
  congr 1
  ring

/-- **Landsberg–Schaar / quadratic Gauss sum evaluation** for even modulus:
`∑_{r mod 2m} exp(π i r² / (2m)) = (1 + i) √m`. -/
theorem gauss_sum_even_modulus (m : ℕ) (hm : 0 < m) :
    ∑ r : Fin (2 * m), cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) =
      (1 + I) * (Real.sqrt m : ℂ) := by
  have hm' : (m : ℂ) ≠ 0 := by exact_mod_cast hm.ne'
  -- left side limit
  have hL : Tendsto (fun t : ℝ => ∑ r : Fin (2 * m), cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) *
      jacobiTheta₂ (((r : ℕ) : ℂ) / (2 * m)) (I / ((2 * m) ^ 2 * t))) (𝓝[>] 0)
      (𝓝 (∑ r : Fin (2 * m), cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)))) := by
    have := tendsto_finset_sum (Finset.univ : Finset (Fin (2 * m))) (fun r _ =>
      (tendsto_theta_residue m hm (((r : ℕ) : ℂ) / (2 * m))).const_mul
        (cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m))))
    simpa using this
  -- right side limit
  have hτ : Tendsto (fun t : ℝ => (1 / (2 * (m : ℂ)) + I * t)) (𝓝[>] 0)
      (𝓝 (1 / (2 * (m : ℂ)))) := by
    have : Tendsto (fun t : ℝ => (1 / (2 * (m : ℂ)) + I * t)) (𝓝 0)
        (𝓝 (1 / (2 * (m : ℂ)) + I * ((0 : ℝ) : ℂ))) :=
      ((continuous_const.add (continuous_const.mul continuous_ofReal)).tendsto 0)
    simpa using this.mono_left nhdsWithin_le_nhds
  have hslit1 : -I * (1 / (2 * (m : ℂ))) ∈ slitPlane := by
    rw [mem_slitPlane_iff]; right
    have e : (-I * (1 / (2 * (m : ℂ)))) = ((-(1 / (2 * m)) : ℝ) : ℂ) * I := by push_cast; ring
    rw [e, im_ofReal_mul, I_im, mul_one]
    have : (0 : ℝ) < 1 / (2 * m) := by positivity
    linarith
  have hslit2 : 2 * (m : ℂ) / (1 / (2 * m)) ∈ slitPlane := by
    have : 2 * (m : ℂ) / (1 / (2 * m)) = (((2 * m) ^ 2 : ℝ) : ℂ) := by
      push_cast; field_simp
    rw [this]
    exact ofReal_mem_slitPlane.2 (by positivity)
  have hA := ((continuousAt_cpow_const (b := (1 / 2 : ℂ)) hslit1).tendsto).comp
    (hτ.const_mul (-I))
  have hB := ((continuousAt_cpow_const (b := (1 / 2 : ℂ)) hslit2).tendsto).comp
    (tendsto_const_nhds.div hτ (by simp [hm']))
  have hA0 : (-I * (1 / (2 * (m : ℂ)))) ^ (1 / 2 : ℂ) ≠ 0 := by
    rw [Ne, cpow_eq_zero_iff, not_and_or]
    exact Or.inl (mul_ne_zero (neg_ne_zero.2 I_ne_zero) (by simp [hm']))
  have hB0 : (2 * (m : ℂ) / (1 / (2 * m))) ^ (1 / 2 : ℂ) ≠ 0 := by
    rw [Ne, cpow_eq_zero_iff, not_and_or]
    exact Or.inl (div_ne_zero (by simp [hm']) (by simp [hm']))
  have hR := ((tendsto_const_nhds (x := 2 * (m : ℂ))).div (hA.mul hB)
    (mul_ne_zero hA0 hB0)).mul (tendsto_theta_cusp m hm)
  have heq : (fun t : ℝ => ∑ r : Fin (2 * m), cexp (π * I * ((r : ℕ) : ℂ) ^ 2 / (2 * m)) *
      jacobiTheta₂ (((r : ℕ) : ℂ) / (2 * m)) (I / ((2 * m) ^ 2 * t))) =ᶠ[𝓝[>] 0]
      (fun t : ℝ => 2 * m / ((-I * (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ) *
        (2 * m / (1 / (2 * m) + I * t)) ^ (1 / 2 : ℂ)) *
        jacobiTheta₂ 0 (-1 / (2 * m) + I / ((2 * m) ^ 2 * t))) := by
    filter_upwards [self_mem_nhdsWithin] with t ht
    exact residue_sum_identity m hm t ht
  have huniq := tendsto_nhds_unique (hL.congr' heq) hR
  rw [huniq, mul_one]
  -- evaluate the constant
  have e1 : (2 * (m : ℂ) / (1 / (2 * m))) ^ (1 / 2 : ℂ) = ((2 * m : ℝ) : ℂ) := by
    have : 2 * (m : ℂ) / (1 / (2 * m)) = (((2 * m) ^ 2 : ℝ) : ℂ) := by
      push_cast; field_simp
    rw [this, sqrt_cpow_half_ofReal (by positivity), Real.sqrt_sq (by positivity)]
  have e2 : (-I * (1 / (2 * (m : ℂ)))) ^ (1 / 2 : ℂ) =
      ((Real.sqrt (1 / (2 * m)) : ℝ) : ℂ) * cexp (-(π / 4) * I) := by
    rw [show -I * (1 / (2 * (m : ℂ))) = (((1 / (2 * m)) : ℝ) : ℂ) * (-I) by push_cast; ring,
      cpow_half_ofReal_mul (by positivity) (neg_ne_zero.2 I_ne_zero), cpow_half_neg_I]
  rw [e1, e2]
  have hexp : cexp (-(π / 4) * I) * cexp ((π / 4) * I) = 1 := by
    rw [← Complex.exp_add, ← Complex.exp_zero]; congr 1; ring
  have hexp2 : cexp ((π / 4) * I) = ((Real.sqrt 2 / 2 : ℝ) : ℂ) * (1 + I) := by
    rw [show (π / 4 : ℂ) * I = ((π / 4 : ℝ) : ℂ) * I by push_cast; ring, Complex.exp_mul_I,
      ← ofReal_cos, ← ofReal_sin, Real.cos_pi_div_four, Real.sin_pi_div_four]
    push_cast; ring
  have hs1 : Real.sqrt (1 / (2 * m)) * Real.sqrt (2 * m) = 1 := by
    rw [← Real.sqrt_mul (by positivity)]
    rw [show 1 / (2 * (m : ℝ)) * (2 * m) = 1 by field_simp]
    simp
  have hs2 : Real.sqrt (2 * m) = Real.sqrt 2 * Real.sqrt m := Real.sqrt_mul (by norm_num) _
  have hs3 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
  have hsm : (Real.sqrt (1 / (2 * m)) : ℂ) ≠ 0 := by
    exact_mod_cast (Real.sqrt_pos.2 (by positivity)).ne'
  have hE : cexp (-(π / 4) * I) ≠ 0 := Complex.exp_ne_zero _
  rw [div_eq_iff (mul_ne_zero (mul_ne_zero hsm hE) (by push_cast; simp [hm']))]
  have key : ((1 + I) * (Real.sqrt m : ℂ)) * (((Real.sqrt (1 / (2 * m)) : ℝ) : ℂ) *
      cexp (-(π / 4) * I) * ((2 * m : ℝ) : ℂ)) =
      ((Real.sqrt (1 / (2 * m)) : ℝ) : ℂ) * (Real.sqrt m : ℂ) * ((2 * m : ℝ) : ℂ) *
        ((1 + I) * cexp (-(π / 4) * I)) := by ring
  rw [key]
  have h1I : (1 + I) * cexp (-(π / 4) * I) = (Real.sqrt 2 : ℂ) := by
    have h2 : (Real.sqrt 2 : ℂ) * (Real.sqrt 2 : ℂ) = 2 := by exact_mod_cast hs3
    have : (1 + I) = (Real.sqrt 2 : ℂ) * cexp ((π / 4) * I) := by
      rw [hexp2]; push_cast
      linear_combination (-(1 + I) / 2) * h2
    rw [this, mul_assoc, mul_comm (cexp _), hexp, mul_one]
  rw [h1I]
  have hs1' : ((Real.sqrt (1 / (2 * m)) : ℝ) : ℂ) * (Real.sqrt 2 : ℂ) * (Real.sqrt m : ℂ) = 1 := by
    have : Real.sqrt (1 / (2 * m)) * Real.sqrt 2 * Real.sqrt m = 1 := by
      rw [mul_assoc, ← hs2, hs1]
    exact_mod_cast this
  push_cast
  linear_combination (-2 * (m : ℂ)) * hs1'

end B905.Milgram


open Complex Finset

namespace B905.Milgram

variable {d : ℕ}

/-- Canonical integer lift of a vector over `ZMod N`. -/
def liftZ {N : ℕ} (u : Fin d → ZMod N) : Fin d → ℤ := fun i => ((u i).val : ℤ)

lemma liftZ_cast {N : ℕ} [NeZero N] (u : Fin d → ZMod N) (i : Fin d) :
    ((liftZ u i : ℤ) : ZMod N) = u i := by
  simp [liftZ]

/-- Sum over the box `(ℤ/N)^d` of a function on `ℤ^d`, using canonical lifts. -/
noncomputable def boxSum (N : ℕ) [NeZero N] (g : (Fin d → ℤ) → ℂ) : ℂ :=
  ∑ u : Fin d → ZMod N, g (liftZ u)

/-- `g` is `N`-periodic in every coordinate. -/
def IsPer (N : ℕ) (g : (Fin d → ℤ) → ℂ) : Prop := ∀ x k : Fin d → ℤ, g (x + (N : ℤ) • k) = g x

lemma IsPer.congr {N : ℕ} {g : (Fin d → ℤ) → ℂ} (hg : IsPer N g) {x y : Fin d → ℤ}
    (h : ∀ i, ((x i : ℤ) : ZMod N) = ((y i : ℤ) : ZMod N)) : g x = g y := by
  have hk : ∀ i, (N : ℤ) ∣ y i - x i := fun i => (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ _).1 (h i)
  have : y = x + (N : ℤ) • (fun i => (y i - x i) / N) := by
    funext i
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    rw [Int.mul_ediv_cancel' (hk i)]; ring
  rw [this, hg]

lemma IsPer.mul_left {N : ℕ} {g : (Fin d → ℤ) → ℂ} (hg : IsPer N g) (k : ℕ) :
    IsPer (k * N) g := by
  intro x j
  have : ((k * N : ℕ) : ℤ) • j = (N : ℤ) • ((k : ℤ) • j) := by
    rw [smul_smul]; push_cast; ring_nf
  rw [this, hg]

/-- Shift invariance of box sums of periodic functions. -/
lemma boxSum_shift {N : ℕ} [NeZero N] {g : (Fin d → ℤ) → ℂ} (hg : IsPer N g)
    (w : Fin d → ℤ) : boxSum N (fun x => g (x + w)) = boxSum N g := by
  unfold boxSum
  have h1 : ∀ u : Fin d → ZMod N, g (liftZ u + w) = g (liftZ (u + fun i => (w i : ZMod N))) := by
    intro u
    apply hg.congr
    intro i
    simp only [Pi.add_apply]
    push_cast
    rw [liftZ_cast, liftZ_cast]
    simp
  simp_rw [h1]
  exact Fintype.sum_equiv (Equiv.addRight _) _ _ (fun u => rfl)

/-- Fibre count for a homomorphism of finite groups. -/
lemma sum_comp_hom {G G' : Type*} [AddCommGroup G] [AddCommGroup G'] [Fintype G] [Fintype G']
    [DecidableEq G'] (φ : G →+ G') (F : G' → ℂ) :
    ∑ g, F (φ g) = (Fintype.card φ.ker : ℂ) *
      ∑ h, (if h ∈ φ.range then F h else 0) := by
  classical
  rw [← Finset.sum_fiberwise Finset.univ φ (fun g => F (φ g)), Finset.mul_sum]
  refine Finset.sum_congr rfl (fun h _ => ?_)
  have e : ∀ g ∈ Finset.univ.filter (fun g => φ g = h), F (φ g) = F h := by
    intro g hg
    rw [(Finset.mem_filter.1 hg).2]
  rw [Finset.sum_congr rfl e, Finset.sum_const, nsmul_eq_mul]
  split_ifs with hr
  · obtain ⟨g0, rfl⟩ := hr
    congr 2
    rw [← Fintype.card_coe]
    refine Fintype.card_congr ?_
    exact {
      toFun := fun x => ⟨x.1 - g0, by
        have := (Finset.mem_filter.1 x.2).2
        simp [AddMonoidHom.mem_ker, this]⟩
      invFun := fun k => ⟨k.1 + g0, by
        simp [Finset.mem_filter, (AddMonoidHom.mem_ker).1 k.2]⟩
      left_inv := fun x => by simp
      right_inv := fun k => by simp }
  · have : Finset.univ.filter (fun g => φ g = h) = ∅ := by
      apply Finset.filter_false_of_mem
      intro g _ hg
      exact hr ⟨g, hg⟩
    rw [this]; simp


lemma sum_zmod_val (N : ℕ) [NeZero N] (f : ℕ → ℂ) :
    ∑ t : ZMod N, f t.val = ∑ j ∈ Finset.range N, f j := by
  obtain ⟨k, rfl⟩ : ∃ k, N = k + 1 := Nat.exists_eq_succ_of_ne_zero (NeZero.ne N)
  exact Fin.sum_univ_eq_sum_range f (k + 1)

open Real in
/-- One-dimensional orthogonality of additive characters. -/
lemma orth_one (N δ : ℕ) [NeZero N] (hδ : 0 < δ) (hδN : δ ∣ N) (b : ℤ) :
    ∑ t : ZMod N, cexp (2 * π * I * (b * (t.val : ℂ)) / δ) =
      if (δ : ℤ) ∣ b then (N : ℂ) else 0 := by
  have hδ' : (δ : ℂ) ≠ 0 := by exact_mod_cast hδ.ne'
  set ζ : ℂ := cexp (2 * π * I * b / δ) with hζ
  have e : ∀ j : ℕ, cexp (2 * π * I * (b * (j : ℂ)) / δ) = ζ ^ j := by
    intro j
    rw [hζ, ← Complex.exp_nat_mul]
    congr 1; ring
  rw [sum_zmod_val N (fun j => cexp (2 * π * I * (b * (j : ℂ)) / δ))]
  simp_rw [e]
  split_ifs with h
  · obtain ⟨c, hc⟩ := h
    have : ζ = 1 := by
      rw [hζ, hc]
      push_cast
      rw [show 2 * π * I * (δ * c : ℂ) / δ = (c : ℂ) * (2 * π * I) by field_simp]
      exact Complex.exp_int_mul_two_pi_mul_I c
    simp [this]
  · have hne : ζ ≠ 1 := by
      intro h1
      rw [hζ, Complex.exp_eq_one_iff] at h1
      obtain ⟨n, hn⟩ := h1
      apply h
      refine ⟨n, ?_⟩
      have hpi : (2 * π * I : ℂ) ≠ 0 := by simp [Real.pi_ne_zero, I_ne_zero]
      have : (b : ℂ) = δ * n := by
        apply mul_left_cancel₀ hpi
        calc 2 * π * I * (b : ℂ) = (2 * π * I * b / δ) * δ := by rw [div_mul_cancel₀ _ hδ']
          _ = 2 * π * I * (δ * n) := by rw [hn]; ring
      exact_mod_cast this
    obtain ⟨q, hq⟩ := hδN
    have hN : ζ ^ N = 1 := by
      rw [hq, pow_mul, hζ, ← Complex.exp_nat_mul,
        show (δ : ℂ) * (2 * π * I * b / δ) = (b : ℂ) * (2 * π * I) by field_simp,
        Complex.exp_int_mul_two_pi_mul_I, one_pow]
    have := geom_sum_mul ζ N
    rw [hN, sub_self] at this
    exact (mul_eq_zero.1 this).resolve_right (sub_ne_zero.2 hne)


lemma sum_pi_prod {α : Type*} [Fintype α] [DecidableEq α] (f : Fin d → α → ℂ) :
    ∑ v : Fin d → α, ∏ i, f i (v i) = ∏ i, ∑ a, f i a := by
  rw [Finset.prod_univ_sum, Fintype.piFinset_univ]

open Real in
/-- Orthogonality of additive characters on `(ℤ/N)^d`. -/
lemma orth_vec (N δ : ℕ) [NeZero N] (hδ : 0 < δ) (hδN : δ ∣ N) (b : Fin d → ℤ) :
    ∑ v : Fin d → ZMod N, cexp (2 * π * I * (∑ i, (b i : ℂ) * ((v i).val : ℂ)) / δ) =
      if ∀ i, (δ : ℤ) ∣ b i then (N : ℂ) ^ d else 0 := by
  have e : ∀ v : Fin d → ZMod N, cexp (2 * π * I * (∑ i, (b i : ℂ) * ((v i).val : ℂ)) / δ) =
      ∏ i, cexp (2 * π * I * ((b i : ℂ) * ((v i).val : ℂ)) / δ) := by
    intro v
    rw [← Complex.exp_sum]
    congr 1
    rw [Finset.mul_sum, Finset.sum_div]
  simp_rw [e]
  rw [sum_pi_prod (fun i (t : ZMod N) => cexp (2 * π * I * ((b i : ℂ) * (t.val : ℂ)) / δ))]
  simp_rw [orth_one N δ hδ hδN]
  rw [Fintype.prod_ite_zero]
  simp

end B905.Milgram


open Complex Finset Matrix

namespace B905.Milgram

variable {d : ℕ}

/-- Cross-multiplication identity for a diagonal form. -/
lemma sum_div_diag (dd : Fin d → ℤ) (hdd : ∀ i, dd i ≠ 0) (δ : ℤ) (hδ : δ ≠ 0)
    (z w p : Fin d → ℤ) (h : ∀ i, δ * w i = dd i * p i) :
    ∑ i, (z i : ℂ) * (w i : ℂ) / (dd i : ℂ) = (∑ i, (z i : ℂ) * (p i : ℂ)) / δ := by
  rw [Finset.sum_div]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  have h1 : (dd i : ℂ) ≠ 0 := by exact_mod_cast hdd i
  have h2 : (δ : ℂ) ≠ 0 := by exact_mod_cast hδ
  have h3 : (δ : ℂ) * (w i : ℂ) = (dd i : ℂ) * (p i : ℂ) := by exact_mod_cast h i
  rw [div_eq_div_iff h1 h2]
  linear_combination (z i : ℂ) * h3

open Real in
/-- The diagonal Gaussian `g(z) = exp(π i ∑ zᵢ² / ddᵢ)`. -/
noncomputable def gDiag (dd : Fin d → ℤ) (z : Fin d → ℤ) : ℂ :=
  cexp (π * I * ∑ i, (z i : ℂ) ^ 2 / (dd i : ℂ))

open Real in
lemma cexp_two_pi_I_int (n : ℤ) : cexp (2 * π * I * n) = 1 := by
  rw [show 2 * π * I * (n : ℂ) = n * (2 * π * I) by ring]
  exact Complex.exp_int_mul_two_pi_mul_I n

/-- `gDiag` is `N`-periodic when `N` is even and divisible by every `ddᵢ`. -/
lemma gDiag_per (dd : Fin d → ℤ) (hdd : ∀ i, dd i ≠ 0) (N : ℕ) (hN2 : 2 ∣ N)
    (hNd : ∀ i, dd i ∣ (N : ℤ)) : IsPer N (gDiag dd) := by
  intro x k
  unfold gDiag
  rw [Complex.exp_eq_exp_iff_exists_int]
  choose q hq using hNd
  obtain ⟨M, hM⟩ := hN2
  refine ⟨∑ i, q i * (x i * k i + M * k i ^ 2), ?_⟩
  have e : ∀ i, (((x + (N : ℤ) • k) i : ℤ) : ℂ) ^ 2 / (dd i : ℂ) =
      (x i : ℂ) ^ 2 / (dd i : ℂ) + 2 * ((q i : ℂ) * ((x i : ℂ) * (k i : ℂ) + M * (k i : ℂ) ^ 2)) := by
    intro i
    have h1 : (dd i : ℂ) ≠ 0 := by exact_mod_cast hdd i
    have hNq : (N : ℂ) = (dd i : ℂ) * (q i : ℂ) := by exact_mod_cast hq i
    have hNM : (N : ℂ) = 2 * M := by exact_mod_cast hM
    have hM' : (M : ℂ) = (dd i : ℂ) * (q i : ℂ) / 2 := by
      rw [← hNq, hNM]; ring
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    push_cast
    rw [hM', hNq]
    field_simp
    ring
  simp_rw [e, Finset.sum_add_distrib, ← Finset.mul_sum]
  push_cast
  ring


section Shift

variable (H C : Matrix (Fin d) (Fin d) ℤ) (dd : Fin d → ℤ)

lemma diag_mul_adj (hD : Cᵀ * H * C = Matrix.diagonal dd) (v : Fin d → ℤ) (i : Fin d) :
    C.det * ((Cᵀ * H) *ᵥ v) i = dd i * (C.adjugate *ᵥ v) i := by
  have : Matrix.diagonal dd *ᵥ (C.adjugate *ᵥ v) = C.det • ((Cᵀ * H) *ᵥ v) := by
    rw [← hD, Matrix.mulVec_mulVec, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
      Matrix.mul_one, Matrix.smul_mulVec]
  have h := congrFun this i
  rw [Matrix.mulVec_diagonal] at h
  rw [h]; simp

lemma dot_mul_adj (hH : Hᵀ = H) (v : Fin d → ℤ) :
    ((Cᵀ * H) *ᵥ v) ⬝ᵥ (C.adjugate *ᵥ v) = C.det * (v ⬝ᵥ (H *ᵥ v)) := by
  rw [Matrix.dotProduct_mulVec, ← Matrix.vecMul_transpose, Matrix.vecMul_vecMul,
    Matrix.transpose_mul, Matrix.transpose_transpose, hH, Matrix.mul_assoc,
    Matrix.mul_adjugate, Matrix.mul_smul, Matrix.mul_one, Matrix.vecMul_smul,
    smul_dotProduct, ← Matrix.dotProduct_mulVec, smul_eq_mul]

open Real in
/-- How the diagonal Gaussian changes under a shift by `Cᵀ H v`. -/
lemma gDiag_shift (hH : Hᵀ = H) (hHe : ∀ i, 2 ∣ H i i) (hD : Cᵀ * H * C = Matrix.diagonal dd)
    (hdd : ∀ i, dd i ≠ 0) (hδ : C.det ≠ 0) (z v : Fin d → ℤ) :
    gDiag dd (z + (Cᵀ * H) *ᵥ v) = gDiag dd z *
      cexp (2 * π * I * (∑ j, ((z ᵥ* C.adjugate) j : ℂ) * (v j : ℂ)) / C.det) := by
  set w := (Cᵀ * H) *ᵥ v with hw
  set p := C.adjugate *ᵥ v with hp
  have hE1 := diag_mul_adj H C dd hD v
  have h1 := sum_div_diag dd hdd C.det hδ z w p hE1
  have h2 := sum_div_diag dd hdd C.det hδ w w p hE1
  have hwp : (∑ i, (w i : ℂ) * (p i : ℂ)) = (C.det : ℂ) * (2 * (B905.Disc.halfNorm H v : ℂ)) := by
    have := dot_mul_adj H C hH v
    rw [← B905.Disc.two_mul_halfNorm H hH hHe v] at this
    have : ((w ⬝ᵥ p : ℤ) : ℂ) = ((C.det * (2 * B905.Disc.halfNorm H v) : ℤ) : ℂ) := by
      rw [this]
    simpa [dotProduct] using this
  have hzp : (∑ i, (z i : ℂ) * (p i : ℂ)) = ∑ j, ((z ᵥ* C.adjugate) j : ℂ) * (v j : ℂ) := by
    have : z ⬝ᵥ p = (z ᵥ* C.adjugate) ⬝ᵥ v := Matrix.dotProduct_mulVec _ _ _
    have : ((z ⬝ᵥ p : ℤ) : ℂ) = (((z ᵥ* C.adjugate) ⬝ᵥ v : ℤ) : ℂ) := by rw [this]
    simpa [dotProduct] using this
  have hδ' : (C.det : ℂ) ≠ 0 := by exact_mod_cast hδ
  have hsum : ∑ i, (((z + w) i : ℤ) : ℂ) ^ 2 / (dd i : ℂ) =
      ∑ i, (z i : ℂ) ^ 2 / (dd i : ℂ) + 2 * ((∑ i, (z i : ℂ) * (p i : ℂ)) / C.det) +
        2 * (B905.Disc.halfNorm H v : ℂ) := by
    have e : ∀ i, (((z + w) i : ℤ) : ℂ) ^ 2 / (dd i : ℂ) = (z i : ℂ) ^ 2 / (dd i : ℂ) +
        2 * ((z i : ℂ) * (w i : ℂ) / (dd i : ℂ)) + (w i : ℂ) * (w i : ℂ) / (dd i : ℂ) := by
      intro i; simp only [Pi.add_apply]; push_cast; ring
    simp_rw [e, Finset.sum_add_distrib, ← Finset.mul_sum]
    rw [h1, h2, hwp]
    field_simp
  unfold gDiag
  rw [hsum, ← Complex.exp_add, hzp]
  rw [Complex.exp_eq_exp_iff_exists_int]
  refine ⟨B905.Disc.halfNorm H v, ?_⟩
  ring

end Shift


section Select

variable (H C : Matrix (Fin d) (Fin d) ℤ) (dd : Fin d → ℤ)

open Real in
/-- **Selection by orthogonality.** The box sum of the diagonal Gaussian only sees the vectors
`z` with `z ᵥ* adj C ≡ 0 (mod det C)`. -/
lemma boxSum_select (hH : Hᵀ = H) (hHe : ∀ i, 2 ∣ H i i) (hD : Cᵀ * H * C = Matrix.diagonal dd)
    (hdd : ∀ i, dd i ≠ 0) (hδ : 0 < C.det) (N : ℕ) [NeZero N] (hN2 : 2 ∣ N)
    (hNd : ∀ i, dd i ∣ (N : ℤ)) (hNδ : C.det ∣ (N : ℤ)) :
    boxSum N (gDiag dd) = ∑ u : Fin d → ZMod N,
      (if ∀ j, C.det ∣ (liftZ u ᵥ* C.adjugate) j then gDiag dd (liftZ u) else 0) := by
  have hper := gDiag_per dd hdd N hN2 hNd
  set δn : ℕ := C.det.toNat with hδn
  have hδnz : (δn : ℤ) = C.det := Int.toNat_of_nonneg hδ.le
  have hδpos : 0 < δn := by omega
  have hδN : δn ∣ N := by
    have : (δn : ℤ) ∣ (N : ℤ) := hδnz ▸ hNδ
    exact_mod_cast this
  have key : ∀ v : Fin d → ZMod N, boxSum N (gDiag dd) = ∑ u : Fin d → ZMod N,
      gDiag dd (liftZ u) * cexp (2 * π * I *
        (∑ j, ((liftZ u ᵥ* C.adjugate) j : ℂ) * (((v j).val : ℕ) : ℂ)) / (δn : ℂ)) := by
    intro v
    rw [← boxSum_shift hper ((Cᵀ * H) *ᵥ liftZ v)]
    unfold boxSum
    refine Finset.sum_congr rfl (fun u _ => ?_)
    have hδc : ((δn : ℕ) : ℂ) = ((C.det : ℤ) : ℂ) := by rw [← hδnz]; push_cast; rfl
    dsimp only
    rw [gDiag_shift H C dd hH hHe hD hdd hδ.ne', hδc]
    simp only [liftZ, Int.cast_natCast]
  have hNd' : ((N : ℂ) ^ d) ≠ 0 := pow_ne_zero _ (by exact_mod_cast NeZero.ne N)
  apply mul_left_cancel₀ hNd'
  calc (N : ℂ) ^ d * boxSum N (gDiag dd)
      = ∑ v : Fin d → ZMod N, boxSum N (gDiag dd) := by
        rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
        congr 1
        simp [ZMod.card]
    _ = ∑ v : Fin d → ZMod N, ∑ u : Fin d → ZMod N, gDiag dd (liftZ u) * cexp (2 * π * I *
        (∑ j, ((liftZ u ᵥ* C.adjugate) j : ℂ) * (((v j).val : ℕ) : ℂ)) / (δn : ℂ)) :=
        Finset.sum_congr rfl (fun v _ => key v)
    _ = ∑ u : Fin d → ZMod N, gDiag dd (liftZ u) * ∑ v : Fin d → ZMod N, cexp (2 * π * I *
        (∑ j, ((liftZ u ᵥ* C.adjugate) j : ℂ) * (((v j).val : ℕ) : ℂ)) / (δn : ℂ)) := by
        rw [Finset.sum_comm]
        simp_rw [Finset.mul_sum]
    _ = ∑ u : Fin d → ZMod N, gDiag dd (liftZ u) *
        (if ∀ j, (δn : ℤ) ∣ (liftZ u ᵥ* C.adjugate) j then (N : ℂ) ^ d else 0) := by
        refine Finset.sum_congr rfl (fun u _ => ?_)
        rw [orth_vec N δn hδpos hδN]
    _ = _ := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl (fun u _ => ?_)
        rw [hδnz]
        split_ifs <;> ring

end Select


section Comp

variable (C : Matrix (Fin d) (Fin d) ℤ)

/-- Reduction modulo `N` of `x ↦ Cᵀ x`, as a homomorphism of `(ℤ/N)^d`. -/
noncomputable def ctHom (N : ℕ) : (Fin d → ZMod N) →+ (Fin d → ZMod N) where
  toFun x := (Cᵀ.map (Int.castRingHom (ZMod N))) *ᵥ x
  map_zero' := Matrix.mulVec_zero _
  map_add' x y := Matrix.mulVec_add _ x y

lemma ctHom_cast (N : ℕ) (x : Fin d → ℤ) (i : Fin d) :
    ctHom C N (fun j => (x j : ZMod N)) i = (((Cᵀ *ᵥ x) i : ℤ) : ZMod N) := by
  have := RingHom.map_mulVec (Int.castRingHom (ZMod N)) Cᵀ x i
  simp only [eq_intCast] at this
  rw [this]; rfl

lemma ct_adj (z : Fin d → ℤ) : Cᵀ *ᵥ (z ᵥ* C.adjugate) = C.det • z := by
  rw [← Matrix.mulVec_transpose, Matrix.mulVec_mulVec, ← Matrix.transpose_mul,
    Matrix.adjugate_mul, Matrix.transpose_smul, Matrix.transpose_one, Matrix.smul_mulVec,
    Matrix.one_mulVec]

lemma adj_ct (x : Fin d → ℤ) : (Cᵀ *ᵥ x) ᵥ* C.adjugate = C.det • x := by
  rw [← Matrix.mulVec_transpose, Matrix.mulVec_mulVec, ← Matrix.transpose_mul,
    Matrix.mul_adjugate, Matrix.transpose_smul, Matrix.transpose_one, Matrix.smul_mulVec,
    Matrix.one_mulVec]

lemma select_iff_mem_range (hδ : C.det ≠ 0) (N : ℕ) [NeZero N] (hNδ : C.det ∣ (N : ℤ))
    (u : Fin d → ZMod N) :
    (∀ j, C.det ∣ (liftZ u ᵥ* C.adjugate) j) ↔ u ∈ (ctHom C N).range := by
  constructor
  · intro h
    choose x hx using h
    have hxv : C.det • (Cᵀ *ᵥ x) = C.det • liftZ u := by
      rw [← Matrix.mulVec_smul, ← ct_adj C (liftZ u)]
      congr 1
      funext j
      simp [hx j]
    have hcx : Cᵀ *ᵥ x = liftZ u := by
      funext i
      have := congrFun hxv i
      simp only [Pi.smul_apply, smul_eq_mul] at this
      exact mul_left_cancel₀ hδ this
    refine ⟨fun j => (x j : ZMod N), ?_⟩
    funext i
    rw [ctHom_cast, hcx, liftZ_cast]
  · rintro ⟨y, rfl⟩ j
    have hcong : ∀ i, (N : ℤ) ∣ liftZ (ctHom C N y) i - (Cᵀ *ᵥ liftZ y) i := by
      intro i
      apply (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ _).1
      rw [liftZ_cast]
      have hy : y = fun j => ((liftZ y j : ℤ) : ZMod N) := by
        funext j; rw [liftZ_cast]
      conv_rhs => rw [hy]
      rw [ctHom_cast]
    choose k hk using hcong
    have hz : liftZ (ctHom C N y) = Cᵀ *ᵥ liftZ y + (N : ℤ) • k := by
      funext i
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
      linarith [hk i]
    rw [hz, Matrix.add_vecMul, adj_ct, Matrix.smul_vecMul]
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    exact dvd_add (dvd_mul_right _ _) (dvd_mul_of_dvd_left hNδ _)

end Comp


/-- **Change of lattice.** For `D = Cᵀ H C` diagonal, the box sum of `x ↦ g_D(Cᵀ x)` is a
positive integer multiple of the box sum of `g_D`. -/
theorem boxSum_comp (H C : Matrix (Fin d) (Fin d) ℤ) (dd : Fin d → ℤ) (hH : Hᵀ = H)
    (hHe : ∀ i, 2 ∣ H i i) (hD : Cᵀ * H * C = Matrix.diagonal dd) (hdd : ∀ i, dd i ≠ 0)
    (hδ : 0 < C.det) (N : ℕ) [NeZero N] (hN2 : 2 ∣ N) (hNd : ∀ i, dd i ∣ (N : ℤ))
    (hNδ : C.det ∣ (N : ℤ)) :
    boxSum N (fun x => gDiag dd (Cᵀ *ᵥ x)) =
      (Fintype.card (ctHom C N).ker : ℂ) * boxSum N (gDiag dd) := by
  classical
  have hper := gDiag_per dd hdd N hN2 hNd
  have e1 : boxSum N (fun x => gDiag dd (Cᵀ *ᵥ x)) =
      ∑ y : Fin d → ZMod N, gDiag dd (liftZ (ctHom C N y)) := by
    unfold boxSum
    refine Finset.sum_congr rfl (fun y _ => ?_)
    apply hper.congr
    intro i
    rw [liftZ_cast]
    have hy : y = fun j => ((liftZ y j : ℤ) : ZMod N) := by
      funext j; rw [liftZ_cast]
    conv_rhs => rw [hy]
    rw [ctHom_cast]
  rw [e1, sum_comp_hom (ctHom C N) (fun u => gDiag dd (liftZ u)),
    boxSum_select H C dd hH hHe hD hdd hδ N hN2 hNd hNδ]
  congr 1
  refine Finset.sum_congr rfl (fun u _ => ?_)
  exact if_congr (select_iff_mem_range C hδ.ne' N hNδ u).symm rfl rfl

end B905.Milgram


open Complex Finset Matrix

namespace B905.Milgram

variable {d : ℕ}

open Real in
/-- The box sum of the diagonal Gaussian factorizes over coordinates. -/
lemma boxSum_gDiag (dd : Fin d → ℤ) (N : ℕ) [NeZero N] :
    boxSum N (gDiag dd) = ∏ i, ∑ t : ZMod N, cexp (π * I * ((t.val : ℕ) : ℂ) ^ 2 / (dd i : ℂ)) := by
  unfold boxSum gDiag
  rw [← sum_pi_prod (fun i (t : ZMod N) => cexp (π * I * ((t.val : ℕ) : ℂ) ^ 2 / (dd i : ℂ)))]
  refine Finset.sum_congr rfl (fun u _ => ?_)
  rw [← Complex.exp_sum, Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun i _ => ?_)
  simp only [liftZ, Int.cast_natCast]
  ring

lemma periodic_mul_add (h : ℕ → ℂ) (M : ℕ) (hper : ∀ j, h (j + M) = h j) (q j : ℕ) :
    h (M * q + j) = h j := by
  induction q with
  | zero => simp
  | succ q ih => rw [show M * (q + 1) + j = (M * q + j) + M by ring, hper, ih]

/-- Sum of a periodic sequence over `q` full periods. -/
lemma sum_range_periodic (h : ℕ → ℂ) (M : ℕ) (hper : ∀ j, h (j + M) = h j) (q : ℕ) :
    ∑ j ∈ Finset.range (M * q), h j = q * ∑ j ∈ Finset.range M, h j := by
  induction q with
  | zero => simp
  | succ q ih =>
    rw [show M * (q + 1) = M * q + M by ring, Finset.sum_range_add, ih]
    simp_rw [periodic_mul_add h M hper q]
    push_cast; ring

open Real in
/-- One coordinate of the diagonal box sum: `∑_{t mod N} exp(π i t²/(2m)) = (N/(2m)) (1+i)√m`. -/
lemma sum_zmod_gauss (m : ℕ) (hm : 0 < m) (N : ℕ) [NeZero N] (q : ℕ) (hq : N = 2 * m * q) :
    ∑ t : ZMod N, cexp (π * I * ((t.val : ℕ) : ℂ) ^ 2 / ((2 * m : ℕ) : ℂ)) =
      q * ((1 + I) * (Real.sqrt m : ℂ)) := by
  rw [sum_zmod_val N (fun j => cexp (π * I * (j : ℂ) ^ 2 / ((2 * m : ℕ) : ℂ))), hq]
  have hm' : (m : ℂ) ≠ 0 := by exact_mod_cast hm.ne'
  have hper : ∀ j : ℕ, cexp (π * I * ((j + 2 * m : ℕ) : ℂ) ^ 2 / ((2 * m : ℕ) : ℂ)) =
      cexp (π * I * (j : ℂ) ^ 2 / ((2 * m : ℕ) : ℂ)) := by
    intro j
    rw [Complex.exp_eq_exp_iff_exists_int]
    refine ⟨j + m, ?_⟩
    push_cast
    field_simp
    ring
  rw [sum_range_periodic _ (2 * m) hper q, ← gauss_sum_even_modulus m hm,
    ← Fin.sum_univ_eq_sum_range]
  push_cast
  rfl


open Real in
lemma cexp_pi_I_int (n : ℤ) : cexp (π * I * n) = ((B905.F2Quad.sgn (n : ZMod 2) : ℤ) : ℂ) := by
  obtain ⟨k, rfl | rfl⟩ := Int.even_or_odd' n
  · have h0 : ((2 * k : ℤ) : ZMod 2) = 0 := by
      push_cast; rw [show (2 : ZMod 2) = 0 from rfl, zero_mul]
    rw [h0, B905.F2Quad.sgn, if_pos rfl]
    push_cast
    rw [show π * I * (2 * (k : ℂ)) = k * (2 * π * I) by ring,
      Complex.exp_int_mul_two_pi_mul_I]
  · have h1 : ((2 * k + 1 : ℤ) : ZMod 2) = 1 := by
      push_cast; rw [show (2 : ZMod 2) = 0 from rfl, zero_mul, zero_add]
    rw [h1, B905.F2Quad.sgn, if_neg (by decide)]
    push_cast
    rw [show π * I * (2 * (k : ℂ) + 1) = k * (2 * π * I) + π * I by ring, Complex.exp_add,
      Complex.exp_int_mul_two_pi_mul_I, Complex.exp_pi_mul_I]
    simp

/-- **The bridge to the `F₂` discriminant form.** For a 2-elementary even dual pair and `C` with
`Cᵀ H C` diagonal, the diagonal Gaussian at `Cᵀ x` is the sign `(-1)^{q_A(x mod 2)}`. -/
lemma gDiag_ct_eq_sgn (P : B905.Disc.DualPair d) (C : Matrix (Fin d) (Fin d) ℤ)
    (dd : Fin d → ℤ) (hD : Cᵀ * P.H * C = Matrix.diagonal dd) (hdd : ∀ i, dd i ≠ 0)
    (hδ : C.det ≠ 0) (x : Fin d → ℤ) :
    gDiag dd (Cᵀ *ᵥ x) = ((B905.F2Quad.sgn (B905.Disc.qA P.A (B905.Disc.red x)) : ℤ) : ℂ) := by
  have hE3 : ∀ i, (2 * C.det) * (Cᵀ *ᵥ x) i = dd i * (C.adjugate *ᵥ (P.A *ᵥ x)) i := by
    have : Matrix.diagonal dd *ᵥ (C.adjugate *ᵥ (P.A *ᵥ x)) = (2 * C.det) • (Cᵀ *ᵥ x) := by
      have hM : Cᵀ * P.H * C * C.adjugate * P.A = (2 * C.det) • Cᵀ := by
        rw [show Cᵀ * P.H * C * C.adjugate * P.A = Cᵀ * (P.H * ((C * C.adjugate) * P.A)) by
          simp only [Matrix.mul_assoc]]
        rw [Matrix.mul_adjugate, Matrix.smul_mul, Matrix.one_mul, Matrix.mul_smul, P.HA]
        simp only [Matrix.mul_smul, Matrix.mul_one, smul_smul]
        rw [mul_comm]
      rw [← hD, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, hM, Matrix.smul_mulVec]
    intro i
    have h := congrFun this i
    rw [Matrix.mulVec_diagonal] at h
    rw [h]; simp
  have h2δ : (2 * C.det) ≠ 0 := mul_ne_zero two_ne_zero hδ
  have hs := sum_div_diag dd hdd (2 * C.det) h2δ (Cᵀ *ᵥ x) (Cᵀ *ᵥ x) _ hE3
  have hdot : (Cᵀ *ᵥ x) ⬝ᵥ (C.adjugate *ᵥ (P.A *ᵥ x)) =
      C.det * (2 * B905.Disc.halfNorm P.A x) := by
    rw [Matrix.dotProduct_mulVec, adj_ct, smul_dotProduct, smul_eq_mul,
      B905.Disc.two_mul_halfNorm P.A (B905.Disc.DualPair.A_symm P) P.A_even x]
  have hdot' : (∑ i, (((Cᵀ *ᵥ x) i : ℤ) : ℂ) * (((C.adjugate *ᵥ (P.A *ᵥ x)) i : ℤ) : ℂ)) =
      ((C.det * (2 * B905.Disc.halfNorm P.A x) : ℤ) : ℂ) := by
    rw [← hdot]; simp [dotProduct]
  have hQ : ∑ i, (((Cᵀ *ᵥ x) i : ℤ) : ℂ) ^ 2 / (dd i : ℂ) = (B905.Disc.halfNorm P.A x : ℂ) := by
    have hδ' : (C.det : ℂ) ≠ 0 := by exact_mod_cast hδ
    have h2δ' : ((2 * C.det : ℤ) : ℂ) ≠ 0 := by exact_mod_cast h2δ
    simp_rw [sq]
    rw [hs, hdot']
    have e : ((C.det * (2 * B905.Disc.halfNorm P.A x) : ℤ) : ℂ) =
        ((2 * C.det : ℤ) : ℂ) * (B905.Disc.halfNorm P.A x : ℂ) := by push_cast; ring
    rw [e, mul_div_cancel_left₀ _ h2δ']
  unfold gDiag
  rw [hQ, cexp_pi_I_int, B905.Disc.cast_halfNorm]


/-- Coordinatewise reduction `(ℤ/N)^d → (ℤ/2)^d` for even `N`. -/
noncomputable def redHom (N : ℕ) (hN2 : 2 ∣ N) : (Fin d → ZMod N) →+ (Fin d → ZMod 2) :=
  (ZMod.castHom hN2 (ZMod 2)).toAddMonoidHom.compLeft (Fin d)

lemma redHom_apply (N : ℕ) [NeZero N] (hN2 : 2 ∣ N) (u : Fin d → ZMod N) :
    redHom N hN2 u = B905.Disc.red (liftZ u) := by
  funext i
  show ZMod.castHom hN2 (ZMod 2) (u i) = (((u i).val : ℤ) : ZMod 2)
  rw [ZMod.castHom_apply, ZMod.cast_eq_val, Int.cast_natCast]

/-- The box sum of the discriminant sign function is a positive multiple of the `F₂` Gauss sum. -/
lemma boxSum_sgn (A : Matrix (Fin d) (Fin d) ℤ) (N : ℕ) [NeZero N] (hN2 : 2 ∣ N) :
    boxSum N (fun x => ((B905.F2Quad.sgn (B905.Disc.qA A (B905.Disc.red x)) : ℤ) : ℂ)) =
      (Fintype.card (redHom (d := d) N hN2).ker : ℂ) *
        ((B905.F2Quad.gauss (B905.Disc.qA A) : ℤ) : ℂ) := by
  classical
  unfold boxSum
  simp_rw [← redHom_apply N hN2]
  rw [sum_comp_hom (redHom N hN2) (fun v => ((B905.F2Quad.sgn (B905.Disc.qA A v) : ℤ) : ℂ))]
  congr 1
  rw [B905.F2Quad.gauss, Int.cast_sum]
  refine Finset.sum_congr rfl (fun v _ => ?_)
  rw [if_pos]
  refine ⟨fun i => ((v i).val : ZMod N), ?_⟩
  funext i
  show ZMod.castHom hN2 (ZMod 2) (((v i).val : ℕ) : ZMod N) = v i
  rw [map_natCast, ZMod.natCast_zmod_val]

end B905.Milgram


open Complex

namespace B905.Milgram

lemma one_add_I_pow_eight : (1 + I) ^ 8 = 16 := by
  norm_num [Complex.ext_iff, pow_succ]

lemma re_im_of_eq (g : ℤ) (P c a b : ℝ) (h : (g : ℂ) * (P : ℂ) = (c : ℂ) * ((a : ℂ) + (b : ℂ) * I)) :
    (g : ℝ) * P = c * a ∧ c * b = 0 := by
  have hre := congrArg Complex.re h
  have him := congrArg Complex.im h
  simp at hre him
  constructor
  · linarith
  · rcases him with h1 | h1
    · simp [h1]
    · simp [h1]

lemma one_add_I_pow_table (s : ℕ) (hs : s < 8) :
    ∃ a b : ℝ, (1 + I) ^ s = (a : ℂ) + (b : ℂ) * I ∧
      ((s = 0 ∧ a = 1 ∧ b = 0) ∨ (s = 4 ∧ a = -4 ∧ b = 0) ∨ (s ≠ 0 ∧ s ≠ 4 ∧ b ≠ 0)) := by
  interval_cases s
  · refine ⟨1, 0, ?_, Or.inl ⟨rfl, rfl, rfl⟩⟩
    norm_num
  · refine ⟨1, 1, ?_, Or.inr (Or.inr ⟨by norm_num, by norm_num, by norm_num⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]
  · refine ⟨0, 2, ?_, Or.inr (Or.inr ⟨by norm_num, by norm_num, by norm_num⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]
  · refine ⟨-2, 2, ?_, Or.inr (Or.inr ⟨by norm_num, by norm_num, by norm_num⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]
  · refine ⟨-4, 0, ?_, Or.inr (Or.inl ⟨rfl, rfl, rfl⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]
  · refine ⟨-4, -4, ?_, Or.inr (Or.inr ⟨by norm_num, by norm_num, by norm_num⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]
  · refine ⟨0, -8, ?_, Or.inr (Or.inr ⟨by norm_num, by norm_num, by norm_num⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]
  · refine ⟨8, -8, ?_, Or.inr (Or.inr ⟨by norm_num, by norm_num, by norm_num⟩)⟩
    norm_num [Complex.ext_iff, pow_succ]

/-- If a positive real multiple of an integer equals a positive real multiple of `(1+i)^d`, then
`4 ∣ d`, and the integer is positive iff `8 ∣ d`. -/
lemma sign_of_eq_one_add_I_pow (d : ℕ) (g : ℤ) (P R : ℝ) (hP : 0 < P) (hR : 0 < R)
    (h : (g : ℂ) * P = R * (1 + I) ^ d) : 4 ∣ d ∧ (0 < g ↔ 8 ∣ d) := by
  have hd : d = 8 * (d / 8) + d % 8 := (Nat.div_add_mod d 8).symm
  have hs8 : d % 8 < 8 := Nat.mod_lt _ (by norm_num)
  obtain ⟨a, b, hab, hcase⟩ := one_add_I_pow_table (d % 8) hs8
  have hpow : (1 + I) ^ d = ((16 ^ (d / 8) : ℝ) : ℂ) * ((a : ℂ) + (b : ℂ) * I) := by
    rw [hd, pow_add, pow_mul, one_add_I_pow_eight, ← hab]
    rw [← hd]; push_cast; ring
  rw [hpow, ← mul_assoc, ← ofReal_mul] at h
  have hc : (0 : ℝ) < R * 16 ^ (d / 8) := by positivity
  obtain ⟨hre, him⟩ := re_im_of_eq g P _ a b h
  rcases hcase with ⟨h0, rfl, rfl⟩ | ⟨h4, rfl, rfl⟩ | ⟨_, _, hb⟩
  · refine ⟨by omega, ⟨fun _ => by omega, fun _ => ?_⟩⟩
    have : (0 : ℝ) < g := by
      by_contra hneg; push_neg at hneg; nlinarith
    exact_mod_cast this
  · refine ⟨by omega, ⟨fun hg => ?_, fun h8 => by omega⟩⟩
    have : (0 : ℝ) < g := by exact_mod_cast hg
    nlinarith
  · exact absurd ((mul_eq_zero.1 him).resolve_left hc.ne') hb

end B905.Milgram


open Matrix Module

namespace B905.Milgram

variable {d : ℕ}

lemma transpose_mul_mul_apply {R : Type*} [CommRing R] (C M : Matrix (Fin d) (Fin d) R)
    (i j : Fin d) : (Cᵀ * M * C) i j = (fun k => C k i) ⬝ᵥ (M *ᵥ fun l => C l j) := by
  simp only [Matrix.mul_apply, Matrix.transpose_apply, dotProduct, mulVec, Finset.sum_mul,
    Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl (fun k _ => Finset.sum_congr rfl (fun l _ => ?_))
  ring

/-- Rational Gram–Schmidt: a symmetric rational matrix is congruent to a diagonal one. -/
lemma exists_rat_orth (M : Matrix (Fin d) (Fin d) ℚ) (hM : Mᵀ = M) :
    ∃ C0 : Matrix (Fin d) (Fin d) ℚ, C0.det ≠ 0 ∧ ∀ i j, i ≠ j → (C0ᵀ * M * C0) i j = 0 := by
  have hB : LinearMap.IsSymm (Matrix.toBilin' M) := by
    refine LinearMap.isSymm_def.2 (fun x y => ?_)
    simp only [RingHom.id_apply, Matrix.toBilin'_apply']
    rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hM, dotProduct_comm]
  obtain ⟨v, hv⟩ := LinearMap.BilinForm.exists_orthogonal_basis hB
  let w := v.reindex (finCongr (Module.finrank_fin_fun ℚ))
  refine ⟨(Pi.basisFun ℚ (Fin d)).toMatrix w, ?_, ?_⟩
  · have := Basis.isUnit_det (Pi.basisFun ℚ (Fin d)) w
    rw [Basis.det_apply] at this
    exact this.ne_zero
  · intro i j hij
    rw [transpose_mul_mul_apply]
    have e : ∀ k, (fun l => (Pi.basisFun ℚ (Fin d)).toMatrix w l k) = w k := by
      intro k; funext l; rw [Basis.toMatrix_apply, Pi.basisFun_repr]
    rw [e i, e j, ← Matrix.toBilin'_apply']
    simp only [w, Basis.reindex_apply]
    exact hv (by simpa using hij)


/-- An integer symmetric matrix is congruent, over `ℤ` with a positive-determinant change of
basis, to a diagonal one (Gram–Schmidt plus clearing denominators). -/
lemma exists_int_orth (H : Matrix (Fin d) (Fin d) ℤ) (hH : Hᵀ = H) :
    ∃ C : Matrix (Fin d) (Fin d) ℤ, C.det ≠ 0 ∧ ∀ i j, i ≠ j → (Cᵀ * H * C) i j = 0 := by
  set Hq : Matrix (Fin d) (Fin d) ℚ := H.map (Int.cast : ℤ → ℚ) with hHq
  have hHqT : Hqᵀ = Hq := by rw [hHq, ← Matrix.transpose_map, hH]
  obtain ⟨C0, hC0, horth⟩ := exists_rat_orth Hq hHqT
  set L : ℕ := ∏ i, ∏ j, (C0 i j).den with hL
  have hden : ∀ i j, (C0 i j).den ∣ L := fun i j =>
    (Finset.dvd_prod_of_mem _ (Finset.mem_univ j)).trans
      (Finset.dvd_prod_of_mem (fun i => ∏ j, (C0 i j).den) (Finset.mem_univ i))
  have hLpos : 0 < L := Finset.prod_pos (fun i _ => Finset.prod_pos (fun j _ => (C0 i j).pos))
  choose k hk using hden
  let C1 : Matrix (Fin d) (Fin d) ℤ := fun i j => (C0 i j).num * (k i j : ℤ)
  have hC1 : C1.map (Int.cast : ℤ → ℚ) = (L : ℚ) • C0 := by
    ext i j
    show (((C0 i j).num * (k i j : ℤ) : ℤ) : ℚ) = (L : ℚ) * C0 i j
    have h := Rat.mul_den_eq_num (C0 i j)
    have hLk : (L : ℚ) = ((C0 i j).den : ℚ) * (k i j : ℚ) := by exact_mod_cast hk i j
    rw [hLk, Int.cast_mul, ← h]
    push_cast
    ring
  refine ⟨C1, ?_, ?_⟩
  · intro h0
    have := RingHom.map_det (Int.castRingHom ℚ) C1
    rw [h0, map_zero] at this
    have e : (Int.castRingHom ℚ).mapMatrix C1 = (L : ℚ) • C0 := hC1
    rw [e, Matrix.det_smul] at this
    have hL' : ((L : ℚ)) ^ Fintype.card (Fin d) ≠ 0 := pow_ne_zero _ (by exact_mod_cast hLpos.ne')
    exact hC0 ((mul_eq_zero.1 this.symm).resolve_left hL')
  · intro i j hij
    have hmap : (C1ᵀ * H * C1).map (Int.castRingHom ℚ) = ((L : ℚ) * L) • (C0ᵀ * Hq * C0) := by
      rw [Matrix.map_mul, Matrix.map_mul, Matrix.transpose_map]
      change (C1.map (Int.cast : ℤ → ℚ))ᵀ * (H.map (Int.cast : ℤ → ℚ)) *
        C1.map (Int.cast : ℤ → ℚ) = _
      rw [hC1, ← hHq, Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, Matrix.smul_mul,
        smul_smul]
    have := congrFun (congrFun hmap i) j
    rw [Matrix.map_apply, Matrix.smul_apply, horth i j hij, smul_zero, eq_intCast,
      Int.cast_eq_zero] at this
    exact this


lemma exists_int_orth_pos (H : Matrix (Fin d) (Fin d) ℤ) (hH : Hᵀ = H) :
    ∃ C : Matrix (Fin d) (Fin d) ℤ, 0 < C.det ∧ ∀ i j, i ≠ j → (Cᵀ * H * C) i j = 0 := by
  obtain ⟨C1, hdet, horth⟩ := exists_int_orth H hH
  rcases lt_or_gt_of_ne hdet with hneg | hpos
  · cases d with
    | zero => simp [Matrix.det_isEmpty] at hneg
    | succ n =>
      let s : Fin (n + 1) → ℤ := fun i => if i = 0 then -1 else 1
      refine ⟨C1 * Matrix.diagonal s, ?_, ?_⟩
      · rw [Matrix.det_mul, Matrix.det_diagonal, Fin.prod_univ_succ]
        simp only [s, if_pos rfl, Fin.succ_ne_zero, if_false, Finset.prod_const_one, mul_one]
        linarith
      · intro i j hij
        have e : (C1 * Matrix.diagonal s)ᵀ * H * (C1 * Matrix.diagonal s) =
            Matrix.diagonal s * (C1ᵀ * H * C1) * Matrix.diagonal s := by
          rw [Matrix.transpose_mul, Matrix.diagonal_transpose]
          simp only [Matrix.mul_assoc]
        rw [e, Matrix.mul_diagonal, Matrix.diagonal_mul, horth i j hij]
        simp
  · exact ⟨C1, hpos, horth⟩

end B905.Milgram


open Complex Finset Matrix

namespace B905.Milgram

variable {d : ℕ}

/-- **Milgram's sign formula for 2-elementary even positive definite lattices.** If `H` is
positive definite (and `A = 2H⁻¹` is integral with even diagonal), then `4 ∣ d`, and the Gauss sum
of the discriminant form `q_A` is positive iff `8 ∣ d`. -/
theorem milgram_sign (P : B905.Disc.DualPair d)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x)) :
    4 ∣ d ∧ (0 < B905.F2Quad.gauss (B905.Disc.qA P.A) ↔ 8 ∣ d) := by
  classical
  obtain ⟨C, hδ, horth⟩ := exists_int_orth_pos P.H P.H_symm
  set dd : Fin d → ℤ := fun i => (Cᵀ * P.H * C) i i with hdd_def
  have hD : Cᵀ * P.H * C = Matrix.diagonal dd := by
    ext i j
    by_cases hij : i = j
    · subst hij; simp [hdd_def]
    · rw [horth i j hij, Matrix.diagonal_apply_ne _ hij]
  -- the diagonal entries are `2 m_i` with `m_i > 0`
  have hcol : ∀ i, (fun k => C k i) ≠ 0 := by
    intro i h0
    apply hδ.ne'
    apply Matrix.det_eq_zero_of_column_eq_zero i
    intro k
    exact congrFun h0 k
  have hdd_eq : ∀ i, dd i = 2 * B905.Disc.halfNorm P.H (fun k => C k i) := by
    intro i
    simp only [hdd_def]
    rw [transpose_mul_mul_apply, B905.Disc.two_mul_halfNorm P.H P.H_symm P.H_even]
  have hdd_pos : ∀ i, 0 < dd i := by
    intro i
    simp only [hdd_def]
    rw [transpose_mul_mul_apply]
    exact hpos _ (hcol i)
  have hm_ex : ∀ i, ∃ m : ℕ, 0 < m ∧ dd i = 2 * (m : ℤ) := by
    intro i
    refine ⟨(B905.Disc.halfNorm P.H (fun k => C k i)).toNat, ?_, ?_⟩
    · have := hdd_pos i; rw [hdd_eq i] at this; omega
    · have := hdd_pos i; rw [hdd_eq i] at this ⊢; omega
  choose m hm0 hm using hm_ex
  have hdd0 : ∀ i, dd i ≠ 0 := fun i => (hdd_pos i).ne'
  -- the modulus
  set N : ℕ := 2 * C.det.toNat * ∏ i, (dd i).toNat with hN
  have hdetN : (C.det.toNat : ℤ) = C.det := Int.toNat_of_nonneg hδ.le
  have hddN : ∀ i, ((dd i).toNat : ℤ) = dd i := fun i => Int.toNat_of_nonneg (hdd_pos i).le
  have hNpos : 0 < N := by
    have h1 : 0 < C.det.toNat := by omega
    have h2 : 0 < ∏ i, (dd i).toNat :=
      Finset.prod_pos (fun i _ => by have := hdd_pos i; omega)
    positivity
  haveI : NeZero N := ⟨hNpos.ne'⟩
  have hN2 : 2 ∣ N := ⟨C.det.toNat * ∏ i, (dd i).toNat, by rw [hN]; ring⟩
  have hNδ : C.det ∣ (N : ℤ) := by
    refine ⟨2 * ∏ i, ((dd i).toNat : ℤ), ?_⟩
    rw [hN]; push_cast; rw [hdetN]; ring
  have hNd : ∀ i, (dd i).toNat ∣ N := fun i =>
    (Finset.dvd_prod_of_mem (fun i => (dd i).toNat) (Finset.mem_univ i)).trans
      (dvd_mul_left _ _)
  have hNd' : ∀ i, dd i ∣ (N : ℤ) := fun i => by
    rw [← hddN i]; exact_mod_cast hNd i
  -- the chain of identities
  have h1 := boxSum_sgn P.A N hN2
  have h2 : boxSum N (fun x => ((B905.F2Quad.sgn (B905.Disc.qA P.A (B905.Disc.red x)) : ℤ) : ℂ)) =
      boxSum N (fun x => gDiag dd (Cᵀ *ᵥ x)) := by
    unfold boxSum
    refine Finset.sum_congr rfl (fun u _ => ?_)
    dsimp only
    rw [gDiag_ct_eq_sgn P C dd hD hdd0 hδ.ne']
  have h3 := boxSum_comp P.H C dd P.H_symm P.H_even hD hdd0 hδ N hN2 hNd' hNδ
  have hq : ∀ i, ∃ q : ℕ, N = 2 * m i * q := by
    intro i
    obtain ⟨q, hq⟩ := hNd i
    refine ⟨q, ?_⟩
    have : (dd i).toNat = 2 * m i := by
      have := hm i; omega
    rw [hq, this]
  choose q hqN using hq
  have hqpos : ∀ i, 0 < q i := by
    intro i
    rcases Nat.eq_zero_or_pos (q i) with h0 | h0
    · have := hqN i; rw [h0, mul_zero] at this; omega
    · exact h0
  have h4 : boxSum N (gDiag dd) = ∏ i, ((q i : ℂ) * ((1 + I) * (Real.sqrt (m i) : ℂ))) := by
    rw [boxSum_gDiag]
    refine Finset.prod_congr rfl (fun i _ => ?_)
    rw [← sum_zmod_gauss (m i) (hm0 i) N (q i) (hqN i)]
    refine Finset.sum_congr rfl (fun t _ => ?_)
    rw [hm i]; push_cast; ring_nf
  rw [h2, h3, h4] at h1
  rw [Finset.prod_mul_distrib, Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ,
    Fintype.card_fin] at h1
  set K1 : ℕ := Fintype.card (redHom (d := d) N hN2).ker
  set K2 : ℕ := Fintype.card (ctHom C N).ker
  have hK1 : 0 < K1 := Fintype.card_pos
  have hK2 : 0 < K2 := Fintype.card_pos
  refine sign_of_eq_one_add_I_pow d _ (K1 : ℝ)
    ((K2 : ℝ) * (∏ i, (q i : ℝ)) * ∏ i, Real.sqrt (m i)) (by exact_mod_cast hK1) ?_ ?_
  · have hq' : 0 < ∏ i, (q i : ℝ) := Finset.prod_pos (fun i _ => by exact_mod_cast hqpos i)
    have hm' : 0 < ∏ i, Real.sqrt (m i) :=
      Finset.prod_pos (fun i _ => Real.sqrt_pos.2 (by exact_mod_cast hm0 i))
    have : (0 : ℝ) < K2 := by exact_mod_cast hK2
    positivity
  · push_cast
    linear_combination (-1 : ℂ) * h1

/-- **`MilgramSignClaim` holds** for every 2-elementary even dual pair. -/
theorem milgramSignClaim_holds (P : B905.Disc.DualPair d) : P.MilgramSignClaim :=
  fun hpos => milgram_sign P hpos


/-- Consequence: a positive definite 2-elementary even lattice (with integral dual norms) of rank
divisible by `8` has an even unimodular overlattice. -/
theorem exists_evenUnimodular_of_posDef (P : B905.Disc.DualPair d)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x)) (h8 : 8 ∣ d) :
    ∃ Jg : AddSubgroup (Fin d → ℚ), P.IsEvenUnimodularOver Jg :=
  P.exists_evenUnimodular_of_milgram (milgramSignClaim_holds P) hpos h8

/-- Consequence: the rank of a positive definite 2-elementary even lattice with integral dual
norms is divisible by `4`. -/
theorem four_dvd_rank_of_posDef (P : B905.Disc.DualPair d)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x)) : 4 ∣ d :=
  (milgram_sign P hpos).1


lemma gauss_qA_ne_zero (P : B905.Disc.DualPair d) : B905.F2Quad.gauss (B905.Disc.qA P.A) ≠ 0 := by
  intro h
  have hsq := B905.F2Quad.gauss_sq_gen (B905.Disc.isQuad_qA P.A) P.isRadSing_qA
  rw [h] at hsq
  have h1 : 0 < Fintype.card (Fin d → ZMod 2) := Fintype.card_pos
  have h2 := B905.F2Quad.scard_pos (B905.F2Quad.rad (B905.Disc.qA P.A) (B905.Disc.isQuad_qA P.A))
  have : (0 : ℤ) < (Fintype.card (Fin d → ZMod 2) : ℤ) *
      (B905.F2Quad.scard (B905.F2Quad.rad (B905.Disc.qA P.A) (B905.Disc.isQuad_qA P.A)) : ℤ) := by
    positivity
  rw [← hsq] at this
  simp at this

/-- **Gluing two pieces of rank `4 mod 8`** (K12, proof of "projection failure"): two positive
definite 2-elementary even lattices (with integral dual norms) whose ranks are `4 mod 8` have an
orthogonal sum admitting an even unimodular overlattice. Milgram's formula gives both Gauss
sums negative. -/
theorem exists_evenUnimodular_osumPair_of_rank_four_mod_eight {d₁ d₂ : ℕ}
    (P₁ : B905.Disc.DualPair d₁) (P₂ : B905.Disc.DualPair d₂)
    (hpos₁ : ∀ x : Fin d₁ → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P₁.H *ᵥ x))
    (hpos₂ : ∀ x : Fin d₂ → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P₂.H *ᵥ x))
    (h₁ : d₁ % 8 = 4) (h₂ : d₂ % 8 = 4) :
    ∃ Jg : AddSubgroup (Fin (d₁ + d₂) → ℚ),
      (B905.Disc.DualPair.osumPair P₁ P₂).IsEvenUnimodularOver Jg := by
  have g₁ : B905.F2Quad.gauss (B905.Disc.qA P₁.A) < 0 := by
    rcases lt_or_gt_of_ne (gauss_qA_ne_zero P₁) with h | h
    · exact h
    · exact absurd ((milgram_sign P₁ hpos₁).2.1 h) (by omega)
  have g₂ : B905.F2Quad.gauss (B905.Disc.qA P₂.A) < 0 := by
    rcases lt_or_gt_of_ne (gauss_qA_ne_zero P₂) with h | h
    · exact h
    · exact absurd ((milgram_sign P₂ hpos₂).2.1 h) (by omega)
  exact B905.Disc.DualPair.exists_evenUnimodular_osumPair_of_neg P₁ P₂ g₁ g₂

/-- **The lattice step of K12's projected cut, in finite form.** If `P` (rank `n`) and `P'`
(rank `n'`) are positive definite 2-elementary even lattices with integral dual norms and
`8 ∣ n`, `8 ∣ n'`, then each has an even unimodular overlattice (`U ⊇ P`, `R ⊇ P'`), and so does
their orthogonal sum. -/
theorem projected_cut_lattice_step {n n' : ℕ}
    (P : B905.Disc.DualPair n) (P' : B905.Disc.DualPair n')
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x))
    (hpos' : ∀ x : Fin n' → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P'.H *ᵥ x))
    (h8 : 8 ∣ n) (h8' : 8 ∣ n') :
    (∃ U : AddSubgroup (Fin n → ℚ), P.IsEvenUnimodularOver U) ∧
    (∃ R : AddSubgroup (Fin n' → ℚ), P'.IsEvenUnimodularOver R) ∧
    (∃ J : AddSubgroup (Fin (n + n') → ℚ),
      (B905.Disc.DualPair.osumPair P P').IsEvenUnimodularOver J) := by
  refine ⟨exists_evenUnimodular_of_posDef P hpos h8, exists_evenUnimodular_of_posDef P' hpos' h8',
    ?_⟩
  apply B905.Disc.DualPair.exists_evenUnimodular_of_gauss_pos
  rw [B905.Disc.DualPair.gauss_osumPair]
  exact mul_pos ((milgram_sign P hpos).2.2 h8) ((milgram_sign P' hpos').2.2 h8')

end B905.Milgram
