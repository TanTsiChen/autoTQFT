import CentreLayer2
import CauchyReduction

/-!
# The Cauchy theorem for the centre: primes of the twist order

For a complete irredundant list `Zs` of simple objects of the centre of a spherical fusion
realization `E`, with twist scalars `θ`, and a prime `p` such that the global dimension
`D = ∑ dimS i²` is invertible modulo `p` in the ring of algebraic integers
(`D x = 1 + p y` with `x`, `y` algebraic integers), the twists have order prime to `p`
(`twist_pow_coprime`).

The proof: the monodromy scalars `Ω a b = om(Z_a, Z_b)` form a character table of the fusion
rules of the centre, `diag(dim Z) · Ω · S' = D² · 1`, all entries are algebraic integers, and
the lantern relations of the twists reduce to the arithmetic statement of `CauchyAlgebra`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The spherical dimensions are algebraic integers. -/
theorem isIntegral_dimS (i : ι) : IsIntegral ℤ (E.dimS i) := by
  refine CauchyAlg.isIntegral_of_eigen E.dimS ?_ (fun j k => (R.N i j k : ℤ)) _ ?_
  · intro h
    have := congrFun h R.unit
    simp at this
  · intro j
    rw [E.dimS_mul]
    push_cast
    rfl

/-- The global dimension is an algebraic integer. -/
theorem isIntegral_globalDim : IsIntegral ℤ (∑ i, E.dimS i ^ 2) :=
  IsIntegral.sum _ fun i _ => (E.isIntegral_dimS i).pow 2

/-- The dimension of an object is an algebraic integer. -/
theorem isIntegral_sc_dimR (X : E.C) : IsIntegral ℤ (E.sc (dimR X)) := by
  rw [E.sc_dimR_eq_sum]
  exact IsIntegral.sum _ fun l _ => (E.isIntegral_dimS l).mul (isIntegral_natCast _)

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- In the semisimple centre, `dim Hom(T, Z_k) = dim Hom(Z_k, T)`. -/
theorem finrank_hom_symm (hsimple : ∀ k, Simple (Zs k)) (T : Center E.C) (k : Fin n) :
    finrank ℂ (T ⟶ Zs k) = finrank ℂ (Zs k ⟶ T) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  obtain ⟨N, f, hf, ⟨e⟩⟩ := E.centre_semisimple T
  rw [(Linear.homCongr ℂ e (Iso.refl (Zs k))).finrank_eq,
    (biproductHomLinearEquiv f (Zs k)).finrank_eq, Module.finrank_pi_fintype,
    (Linear.homCongr ℂ (Iso.refl (Zs k)) e).finrank_eq,
    (homBiproductLinearEquiv (Zs k) f).finrank_eq, Module.finrank_pi_fintype]
  refine Finset.sum_congr rfl fun a _ => ?_
  have := hsimple k
  have := hf a
  rw [finrank_hom_simple_simple ℂ (f a) (Zs k), finrank_hom_simple_simple ℂ (Zs k) (f a)]
  have hiff : Nonempty (f a ≅ Zs k) ↔ Nonempty (Zs k ≅ f a) :=
    ⟨fun ⟨u⟩ => ⟨u.symm⟩, fun ⟨u⟩ => ⟨u.symm⟩⟩
  split_ifs with h1 h2 h2
  · rfl
  · exact absurd (hiff.mp h1) h2
  · exact absurd (hiff.mpr h2) h1
  · rfl

/-- `S · S' = D² · 1` for the S-matrix of the centre and `S'_{km} = s(Z_k, ᘁZ_m)`. -/
theorem sE_mul_sE_dual (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    (Matrix.of fun k l => E.sE (Zs k) (Zs l)) *
        (Matrix.of fun k m => E.sE (Zs k) (ᘁ(Zs m))) =
      ((∑ i, E.dimS i ^ 2) ^ 2) • (1 : Matrix (Fin n) (Fin n) ℂ) := by
  have hfd := E.centre_hom_finiteDimensional
  set D := ∑ i, E.dimS i ^ 2 with hD
  obtain ⟨p0, ⟨u⟩⟩ := hcomplete _ E.centre_unit_simple
  have hunit : ∀ p, (finrank ℂ (Zs p ⟶ 𝟙_ (Center E.C)) : ℂ) = if p = p0 then 1 else 0 := by
    intro p
    rw [(Linear.homCongr ℂ (Iso.refl (Zs p)) u).finrank_eq,
      E.finrank_hom_simple_list hsimple hirr]
    split_ifs <;> simp
  have hSig : ∀ p, ∑ k, E.dZ (Zs k) * E.sE (Zs p) (Zs k) = if p = p0 then D ^ 2 else 0 := by
    intro p
    rw [E.sum_dZ_sE hsimple hirr hcomplete, hunit, hD]
    split_ifs <;> simp
  ext l m
  simp only [Matrix.mul_apply, Matrix.of_apply, Matrix.smul_apply, Matrix.one_apply,
    smul_eq_mul]
  have hterm : ∀ k, E.sE (Zs l) (Zs k) * E.sE (Zs k) (ᘁ(Zs m)) =
      ∑ p, (finrank ℂ (Zs l ⊗ (ᘁ(Zs m)) ⟶ Zs p) : ℂ) * (E.dZ (Zs k) * E.sE (Zs p) (Zs k)) := by
    intro k
    rw [E.sE_symm (Zs l), E.sE_eq_om _ _ (hsimple k), E.sE_eq_om _ _ (hsimple k)]
    have h1 : E.om (Zs k) (Zs l) * E.dZ (Zs k) * (E.om (Zs k) (ᘁ(Zs m)) * E.dZ (Zs k)) =
        E.dZ (Zs k) * (E.om (Zs k) (Zs l ⊗ (ᘁ(Zs m))) * E.dZ (Zs k)) := by
      rw [E.om_tensor _ _ _ (hsimple k)]; ring
    rw [h1, E.om_additive hsimple hirr hcomplete _ _ (hsimple k), Finset.sum_mul,
      Finset.mul_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [← E.sE_symm (Zs k) (Zs p), E.sE_eq_om _ _ (hsimple k)]
    ring
  simp only [hterm]
  rw [Finset.sum_comm]
  simp only [← Finset.mul_sum, hSig, mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
    ite_true]
  have hN : finrank ℂ (Zs l ⊗ (ᘁ(Zs m)) ⟶ Zs p0) = if l = m then 1 else 0 := by
    rw [(Linear.homCongr ℂ (Iso.refl _) u.symm).finrank_eq,
      (E.tensorRightHomLinearEquiv (Zs l) (Zs m) (𝟙_ (Center E.C))).finrank_eq,
      (Linear.homCongr ℂ (Iso.refl _) (λ_ (Zs m))).finrank_eq,
      E.finrank_hom_simple_list hsimple hirr]
  rw [hN]
  split_ifs <;> simp

/-- **Cauchy theorem (prime part).** If the global dimension is invertible modulo the prime
`p` in the algebraic integers, the twists of the centre have order prime to `p`: from
`θ_k^{p^b m} = 1` for all `k` it follows that `θ_k^m = 1`. -/
theorem twist_pow_coprime (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (p : ℕ) [hp : Fact p.Prime] (x y : ℂ)
    (hx : IsIntegral ℤ x) (hy : IsIntegral ℤ y)
    (hD : (∑ i, E.dimS i ^ 2) * x = 1 + p * y) (b m : ℕ)
    (hθm : ∀ k, θ k ^ (p ^ b * m) = 1) (k : Fin n) : θ k ^ m = 1 := by
  have hfd := E.centre_hom_finiteDimensional
  have hθ0 : ∀ a, θ a ≠ 0 := fun a => E.twist_scalar_ne_zero _ (hsimple a) _ (hθ a)
  let N : Fin n → Fin n → Fin n → ℕ := fun a b c => finrank ℂ (Zs c ⟶ Zs a ⊗ Zs b)
  obtain ⟨o, ⟨u⟩⟩ := hcomplete _ E.centre_unit_simple
  have hunit : ∀ s c, N o s c = if c = s then 1 else 0 := by
    intro s c
    change finrank ℂ (Zs c ⟶ Zs o ⊗ Zs s) = _
    rw [(Linear.homCongr ℂ (Iso.refl (Zs c)) (whiskerRightIso u.symm (Zs s) ≪≫
      λ_ (Zs s))).finrank_eq, E.finrank_hom_simple_list hsimple hirr]
  let Ω : Matrix (Fin n) (Fin n) ℂ := fun a b => E.om (Zs a) (Zs b)
  let d : Fin n → ℂ := fun a => E.dZ (Zs a)
  let S' : Matrix (Fin n) (Fin n) ℂ := Matrix.of fun k m => E.sE (Zs k) (ᘁ(Zs m))
  set D := ∑ i, E.dimS i ^ 2 with hDdef
  have hmul : ∀ a i s, Ω a i * Ω a s = ∑ m, (N i s m : ℂ) * Ω a m := by
    intro a i s
    change E.om (Zs a) (Zs i) * E.om (Zs a) (Zs s) = ∑ m, (N i s m : ℂ) * E.om (Zs a) (Zs m)
    rw [← E.om_tensor _ _ _ (hsimple a), E.om_additive hsimple hirr hcomplete _ _ (hsimple a)]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [E.finrank_hom_symm hsimple]
  have hSS : Matrix.diagonal d * Ω * S' = (D ^ 2) • (1 : Matrix (Fin n) (Fin n) ℂ) := by
    rw [← E.sE_mul_sE_dual hsimple hirr hcomplete]
    congr 1
    ext a b
    rw [Matrix.diagonal_mul, Matrix.of_apply, E.sE_eq_om _ _ (hsimple a)]
    exact mul_comm _ _
  have hD0 : D ≠ 0 := E.globalDim_ne_zero
  have hdint : ∀ a, IsIntegral ℤ (d a) := fun a => E.isIntegral_sc_dimR _
  have hΩint : ∀ a b, IsIntegral ℤ (Ω a b) := by
    intro a i
    refine CauchyAlg.isIntegral_of_eigen (fun s => Ω a s) ?_ (fun s m => (N i s m : ℤ)) _ ?_
    · intro h0
      have h2 : ∀ b, Ω a b = 0 := fun b => congrFun h0 b
      have h1 : (Matrix.diagonal d * Ω * S') a a = 0 := by
        rw [Matrix.mul_apply]
        refine Finset.sum_eq_zero fun j _ => ?_
        rw [Matrix.diagonal_mul, h2, mul_zero, zero_mul]
      rw [hSS, Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul, mul_one] at h1
      exact pow_ne_zero 2 hD0 h1
    · intro s
      rw [hmul a i s]
      push_cast
      rfl
  have hS'int : ∀ a b, IsIntegral ℤ (S' a b) := by
    intro a b
    change IsIntegral ℤ (E.sE (Zs a) (ᘁ(Zs b)))
    rw [E.sE_eq_om _ _ (hsimple a), E.om_additive hsimple hirr hcomplete _ _ (hsimple a)]
    refine IsIntegral.mul (IsIntegral.sum _ fun k _ => ?_) (hdint a)
    exact (isIntegral_natCast _).mul (hΩint a k)
  have hadd := CauchyAlg.lantern_zero_mod_p N o hunit Ω hΩint hmul d hdint S' hS'int D
    E.isIntegral_globalDim hSS p x y hx hy hD
  have hlan : CauchyAlg.LanternMul N θ := fun i s W =>
    E.lantern hsimple hirr hcomplete hθ hθ0 i s W
  exact CauchyAlg.pow_eq_one_of_lantern hadd hlan b m hθm k

end SphericalRealization

end AutoTQFT
