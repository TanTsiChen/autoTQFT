import CauchyAlgebra

/-!
# Reduction modulo a prime of the character table

Let `Ω` be a complex matrix of algebraic integers whose rows are characters of the fusion
rules `N` (`Ω a i Ω a s = ∑ₘ N_{is}^m Ω a m`), and suppose `diag(d) · Ω · S' = D² · 1` for
algebraic integers `d`, `S'`, `D`, where `D` is invertible modulo a prime `p` in the ring of
algebraic integers. Then, in a residue field of characteristic `p` of the algebraic integers,
`Ω` stays invertible, and the additive lantern relations modulo `p` have only the zero
solution (`lantern_zero_mod_p`).
-/

open Matrix Finset

namespace CauchyAlg

/-- `1/p` is not an algebraic integer. -/
theorem not_isIntegral_inv_prime {p : ℕ} (hp : p.Prime) :
    ¬ IsIntegral ℤ ((p : ℂ)⁻¹) := by
  intro h
  let f : ℚ →ₐ[ℤ] ℂ := (Algebra.ofId ℚ ℂ).restrictScalars ℤ
  have hf : Function.Injective f := (algebraMap ℚ ℂ).injective
  have h' : IsIntegral ℤ (f ((p : ℚ)⁻¹)) := by
    simpa [f] using h
  rw [isIntegral_algHom_iff f hf] at h'
  obtain ⟨z, hz⟩ := IsIntegrallyClosed.isIntegral_iff.mp h'
  have hp1 : (1 : ℚ) < p := by exact_mod_cast hp.one_lt
  have hz' : (z : ℚ) = (p : ℚ)⁻¹ := by simpa using hz
  have h0 : (0 : ℚ) < z := by rw [hz']; positivity
  have h1 : (z : ℚ) < 1 := by rw [hz']; exact inv_lt_one_of_one_lt₀ hp1
  have h0' : (0 : ℤ) < z := by exact_mod_cast h0
  have h1' : z < (1 : ℤ) := by exact_mod_cast h1
  omega

/-- An eigenvalue of an integer matrix with a nonzero complex eigenvector is an algebraic
integer. -/
theorem isIntegral_of_eigen {ι : Type*} [Fintype ι] (v : ι → ℂ) (hv : v ≠ 0)
    (A : ι → ι → ℤ) (x : ℂ) (h : ∀ i, x * v i = ∑ m, (A i m : ℂ) * v m) : IsIntegral ℤ x := by
  classical
  let M : Submodule ℤ ℂ := Submodule.span ℤ (Set.range v)
  have hM : M ≠ ⊥ := by
    intro hbot
    apply hv
    funext i
    have : v i ∈ M := Submodule.subset_span ⟨i, rfl⟩
    rw [hbot, Submodule.mem_bot] at this
    exact this
  have hfg : M.FG := Submodule.fg_span (Set.finite_range v)
  refine isIntegral_of_smul_mem_submodule M hM hfg x ?_
  intro w hw
  refine Submodule.span_induction ?_ ?_ ?_ ?_ hw
  · rintro _ ⟨i, rfl⟩
    rw [smul_eq_mul, h i]
    refine Submodule.sum_mem _ fun m _ => ?_
    have : (A i m : ℂ) * v m = (A i m) • v m := by simp [zsmul_eq_mul]
    rw [this]
    exact Submodule.smul_mem _ _ (Submodule.subset_span ⟨m, rfl⟩)
  · simp
  · intro a b _ _ ha hb
    rw [smul_add]
    exact Submodule.add_mem _ ha hb
  · intro c a _ ha
    rw [smul_comm]
    exact Submodule.smul_mem _ _ ha

variable {n : ℕ}

/-- **Reduction modulo `p`.** If the character matrix stays invertible modulo `p` (which
follows from `diag(d) · Ω · S' = D² · 1` with `D` invertible modulo `p`), the additive
lantern relations modulo `p` have only the zero solution. -/
theorem lantern_zero_mod_p (N : Fin n → Fin n → Fin n → ℕ) (o : Fin n)
    (hunit : ∀ s c, N o s c = if c = s then 1 else 0)
    (Ω : Matrix (Fin n) (Fin n) ℂ) (hΩint : ∀ a b, IsIntegral ℤ (Ω a b))
    (hmul : ∀ a i s, Ω a i * Ω a s = ∑ m, (N i s m : ℂ) * Ω a m)
    (d : Fin n → ℂ) (hdint : ∀ a, IsIntegral ℤ (d a))
    (S' : Matrix (Fin n) (Fin n) ℂ) (hS'int : ∀ a b, IsIntegral ℤ (S' a b))
    (D : ℂ) (hDint : IsIntegral ℤ D)
    (hSS : Matrix.diagonal d * Ω * S' = (D ^ 2) • (1 : Matrix (Fin n) (Fin n) ℂ))
    (p : ℕ) [hp : Fact p.Prime] (x y : ℂ) (hxint : IsIntegral ℤ x) (hyint : IsIntegral ℤ y)
    (hD : D * x = 1 + p * y) :
    ∀ z : Fin n → ZMod p, LanternRel N z → z = 0 := by
  classical
  intro z hz
  let O := integralClosure ℤ ℂ
  let lift : ∀ w : ℂ, IsIntegral ℤ w → O := fun w hw => ⟨w, hw⟩
  let ι' : O →+* ℂ := O.val.toRingHom
  have hcoe : Function.Injective ι' := Subtype.val_injective
  let Ωo : Matrix (Fin n) (Fin n) O := fun a b => lift _ (hΩint a b)
  let dO : Fin n → O := fun a => lift _ (hdint a)
  let S'o : Matrix (Fin n) (Fin n) O := fun a b => lift _ (hS'int a b)
  let DO : O := lift _ hDint
  let xO : O := lift _ hxint
  let yO : O := lift _ hyint
  -- the identities in `O`
  have hSSo : Matrix.diagonal dO * Ωo * S'o = (DO ^ 2) • (1 : Matrix (Fin n) (Fin n) O) := by
    apply Matrix.map_injective hcoe
    beta_reduce
    have e1 : (Matrix.diagonal dO).map ι' = Matrix.diagonal d := by
      ext a b
      by_cases h : a = b
      · subst h; simp [dO, lift]; rfl
      · simp [Matrix.diagonal_apply_ne _ h]
    have e2 : Ωo.map ι' = Ω := by ext a b; rfl
    have e3 : S'o.map ι' = S' := by ext a b; rfl
    have e4 : ((DO ^ 2) • (1 : Matrix (Fin n) (Fin n) O)).map ι' =
        (D ^ 2) • (1 : Matrix (Fin n) (Fin n) ℂ) := by
      ext a b
      by_cases h : a = b
      · subst h; simp [DO, lift]; rfl
      · simp [Matrix.one_apply_ne h]
    rw [Matrix.map_mul, Matrix.map_mul, e1, e2, e3, e4, hSS]
  have hmulo : ∀ a i s, Ωo a i * Ωo a s = ∑ m, (N i s m : O) * Ωo a m := by
    intro a i s
    apply hcoe
    rw [map_mul, map_sum]
    simp only [map_mul, map_natCast]
    exact hmul a i s
  have hDo : DO * xO = 1 + (p : O) * yO := by
    apply hcoe
    rw [map_mul, map_add, map_one, map_mul, map_natCast]
    exact hD
  -- a maximal ideal containing `p`
  have hI : Ideal.span {(p : O)} ≠ ⊤ := by
    intro htop
    have h1 : (1 : O) ∈ Ideal.span {(p : O)} := htop ▸ Submodule.mem_top
    obtain ⟨w, hw⟩ := Ideal.mem_span_singleton'.mp h1
    have hw' : (w : ℂ) * p = 1 := by
      have := congrArg ι' hw
      rw [map_mul, map_natCast, map_one] at this
      exact this
    have hp0 : (p : ℂ) ≠ 0 := by exact_mod_cast hp.out.ne_zero
    have : (w : ℂ) = (p : ℂ)⁻¹ := by field_simp; exact hw'
    exact not_isIntegral_inv_prime hp.out (this ▸ w.2)
  obtain ⟨m, hm, hIm⟩ := Ideal.exists_le_maximal _ hI
  let F := O ⧸ m
  let _ : Field F := Ideal.Quotient.field m
  let φ : O →+* F := Ideal.Quotient.mk m
  have hpF : (p : F) = 0 := by
    have : (p : O) ∈ m := hIm (Ideal.mem_span_singleton_self _)
    have h2 : φ (p : O) = 0 := Ideal.Quotient.eq_zero_iff_mem.mpr this
    simpa using h2
  have : CharP F p := (CharP.charP_iff_prime_eq_zero hp.out).mpr hpF
  -- the reduced character matrix is invertible
  let Ωb : Matrix (Fin n) (Fin n) F := Ωo.map φ
  have hDb : φ DO ≠ 0 := by
    intro h0
    have := congrArg φ hDo
    rw [map_mul, h0, zero_mul, map_add, map_one, map_mul, map_natCast, hpF, zero_mul,
      add_zero] at this
    exact zero_ne_one this
  have hdetb : Ωb.det ≠ 0 := by
    have h1 := congrArg (fun A => (A.map φ).det) hSSo
    simp only [Matrix.map_mul, Matrix.det_mul] at h1
    intro h0
    rw [show Ωo.map φ = Ωb from rfl, h0, mul_zero, zero_mul] at h1
    have h2 : (((DO ^ 2) • (1 : Matrix (Fin n) (Fin n) O)).map φ).det = (φ DO) ^ (2 * n) := by
      have : ((DO ^ 2) • (1 : Matrix (Fin n) (Fin n) O)).map φ =
          ((φ DO) ^ 2) • (1 : Matrix (Fin n) (Fin n) F) := by
        ext a b
        by_cases h : a = b
        · subst h; simp
        · simp [Matrix.one_apply_ne h]
      rw [this, Matrix.det_smul, Matrix.det_one, mul_one, Fintype.card_fin, ← pow_mul]
    rw [h2] at h1
    exact pow_ne_zero _ hDb h1.symm
  have hmulb : ∀ a i s, Ωb a i * Ωb a s = ∑ m, (N i s m : F) * Ωb a m := by
    intro a i s
    have := congrArg φ (hmulo a i s)
    simpa [Ωb, map_sum] using this
  -- conclude
  let ψ : ZMod p →+* F := ZMod.castHom (dvd_refl p) F
  have hz' := lantern_additive_zero N o hunit Ωb hdetb hmulb _ (hz.map ψ)
  funext k
  have := congrFun hz' k
  exact ψ.injective (by simpa using this)

end CauchyAlg
