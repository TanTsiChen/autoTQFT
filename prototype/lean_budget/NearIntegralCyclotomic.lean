import NearIntegralIndicator

/-!
# Near-integral indicator data from the Cauchy theorem and a cyclotomic field

`NearIntegralCyclotomicData` replaces the assumed odd twist modulus and prescribed
root and automorphism in `NearIntegralIndicatorData` with a nonzero cyclotomic
modulus and the Cauchy divisibility statement for `N * (κ² + 4N)`.

`odd_M` derives parity by applying that statement to the prime two.
`toIndicatorData` chooses the canonical primitive root and takes the inverse image
of two under `IsCyclotomicExtension.autEquivPow`. Reducing powers modulo the root's
order proves the squaring formula even when `M = 1`. The indicator results then
give `kappa_eq_N` and `nearGroup_k_eq_one` without further assumptions.
-/

namespace AutoTQFT

open Finset

/-- Abstract indicator data with the Cauchy divisibility statement and a cyclotomic
coefficient field; oddness of `M` and the squaring automorphism are derived. -/
structure NearIntegralCyclotomicData where
  /-- The coefficient field (`ℚ(ζ_M)` in the application). -/
  E : Type
  [field : Field E]
  [alg : Algebra ℚ E]
  /-- A common multiple of the twist order and the squarefree part of `κ² + 4N`; odd. -/
  M : ℕ
  [neZero : NeZero M]
  [cyc : IsCyclotomicExtension {M} ℚ E]
  /-- The simple objects of the integral part `K`, with unit `e` and integer FP dimensions. -/
  K : Type
  [fintypeK : Fintype K]
  [decEqK : DecidableEq K]
  e : K
  dK : K → ℕ
  dK_unit : dK e = 1
  /-- `N = FPdim K = ∑ d_c²` and `κ`; both odd. -/
  N : ℕ
  hN_def : N = ∑ c, dK c ^ 2
  κ : ℕ
  hN : Odd N
  hκ : Odd κ
  /-- Bruillard–Ng–Rowell–Wang Cauchy theorem: every prime dividing `M` divides
  the norm `D D' = N (κ² + 4N)` of the global dimension. -/
  hM_cauchy : ∀ p : ℕ, p.Prime → p ∣ M → p ∣ N * (κ ^ 2 + 4 * N)
  /-- The FP dimension of `ρ`. -/
  d : E
  hd : d ^ 2 = N + κ * d
  /-- The squarefree decomposition `κ² + 4N = c² s` with `s ∣ M`. -/
  c : ℕ
  s : ℕ
  hcs : κ ^ 2 + 4 * N = c ^ 2 * s
  hs : Squarefree s
  hsM : s ∣ M
  /-- The simple objects of the Drinfeld centre. -/
  Z : Type
  [fintypeZ : Fintype Z]
  /-- Their twists: `M`-th roots of unity. -/
  θ : Z → E
  hθ : ∀ z, θ z ^ M = 1
  /-- Multiplicities `[F(Z) : c]` and `[F(Z) : ρ]` of the forgetful images. -/
  mK : Z → K → ℕ
  mρ : Z → ℕ
  /-- The Frobenius–Schur indicators `ν_j(c)` and `ν_j(ρ)`. -/
  νK : ℕ → K → E
  νρ : ℕ → E
  /-- Ng–Schauenburg formula, `D = N + d²`, `dim Z = FPdim F(Z) = ∑_c d_c [F(Z):c] + d [F(Z):ρ]`. -/
  nsK : ∀ j c, ((N : E) + d ^ 2) * νK j c =
    ∑ z, θ z ^ j * ((∑ c', (dK c' : E) * mK z c') + mρ z * d) * mK z c
  nsρ : ∀ j, ((N : E) + d ^ 2) * νρ j =
    ∑ z, θ z ^ j * ((∑ c', (dK c' : E) * mK z c') + mρ z * d) * mρ z
  /-- First indicators: `ν₁(V) = [V : 𝟙]`. -/
  ν1K : ∀ c, νK 1 c = if c = e then 1 else 0
  ν1ρ : νρ 1 = 0
  /-- Second indicators: `ν₂(c) = 0` for `c ≠ 𝟙` (NS Cor. 8.2(ii), `N` odd), `ν₂(𝟙) = 1`,
  `ν₂(ρ) = ±1` (`ρ` self-dual). -/
  ν2K : ∀ c, νK 2 c = if c = e then 1 else 0
  ν2ρ : νρ 2 = 1 ∨ νρ 2 = -1

attribute [instance] NearIntegralCyclotomicData.field NearIntegralCyclotomicData.alg
  NearIntegralCyclotomicData.neZero NearIntegralCyclotomicData.cyc
  NearIntegralCyclotomicData.fintypeK NearIntegralCyclotomicData.decEqK
  NearIntegralCyclotomicData.fintypeZ

namespace NearIntegralCyclotomicData

variable (Y : NearIntegralCyclotomicData)

/-- Cauchy divisibility forces the cyclotomic modulus to be odd. -/
theorem odd_M : Odd Y.M := by
  have hnorm : Odd (Y.N * (Y.κ ^ 2 + 4 * Y.N)) := by
    apply Nat.odd_mul.mpr
    refine ⟨Y.hN, ?_⟩
    apply Odd.add_even ((Nat.odd_pow_iff (by decide : 2 ≠ 0)).mpr Y.hκ)
    exact ⟨2 * Y.N, by omega⟩
  have hnorm2 := Nat.odd_iff.mp hnorm
  apply Nat.odd_iff.mpr
  by_contra hM
  have h2M : 2 ∣ Y.M := by omega
  have h2norm := Y.hM_cauchy 2 Nat.prime_two h2M
  omega

/-- Recover the indicator interface using the cyclotomic automorphism corresponding
to the unit two modulo the odd modulus `M`. -/
noncomputable def toIndicatorData : NearIntegralIndicatorData := by
  let ζ : Y.E := IsCyclotomicExtension.zeta Y.M ℚ Y.E
  have hζ : IsPrimitiveRoot ζ Y.M := IsCyclotomicExtension.zeta_spec Y.M ℚ Y.E
  let equiv := IsCyclotomicExtension.autEquivPow Y.E
    (Polynomial.cyclotomic.irreducible_rat (NeZero.pos Y.M))
  have hcoprime : Nat.Coprime 2 Y.M := Nat.coprime_two_left.mpr Y.odd_M
  let u : (ZMod Y.M)ˣ := ZMod.unitOfCoprime 2 hcoprime
  let σ : Y.E ≃ₐ[ℚ] Y.E := equiv.symm u
  have hσ : σ ζ = ζ ^ 2 := by
    have h := hζ.autToPow_spec ℚ σ
    change ζ ^ ((equiv (equiv.symm u) : ZMod Y.M).val) = σ ζ at h
    rw [equiv.apply_symm_apply] at h
    change ζ ^ ((ZMod.unitOfCoprime 2 hcoprime : ZMod Y.M).val) = σ ζ at h
    rw [ZMod.coe_unitOfCoprime, ZMod.val_natCast] at h
    calc
      σ ζ = ζ ^ (2 % Y.M) := h.symm
      _ = ζ ^ 2 := by rw [hζ.eq_orderOf, pow_mod_orderOf]
  exact
    { E := Y.E
      field := Y.field
      alg := Y.alg
      M := Y.M
      hM := Y.odd_M
      ζ := ζ
      hζ := hζ
      σ := σ
      hσ := hσ
      K := Y.K
      fintypeK := Y.fintypeK
      decEqK := Y.decEqK
      e := Y.e
      dK := Y.dK
      dK_unit := Y.dK_unit
      N := Y.N
      hN_def := Y.hN_def
      κ := Y.κ
      hN := Y.hN
      hκ := Y.hκ
      d := Y.d
      hd := Y.hd
      c := Y.c
      s := Y.s
      hcs := Y.hcs
      hs := Y.hs
      hsM := Y.hsM
      Z := Y.Z
      fintypeZ := Y.fintypeZ
      θ := Y.θ
      hθ := Y.hθ
      mK := Y.mK
      mρ := Y.mρ
      νK := Y.νK
      νρ := Y.νρ
      nsK := Y.nsK
      nsρ := Y.nsρ
      ν1K := Y.ν1K
      ν1ρ := Y.ν1ρ
      ν2K := Y.ν2K
      ν2ρ := Y.ν2ρ }

/-- **Corollary 4.5**: `κ = N`. -/
theorem kappa_eq_N : Y.κ = Y.N := Y.toIndicatorData.kappa_eq_N

/-- **Theorem 4.4**: for `K = ℤ[G]` with `|G| = n` odd (so `N = n`) and `κ = n k` with `k` odd,
`k = 1`. -/
theorem nearGroup_k_eq_one (k : ℕ) (hk : Y.κ = Y.N * k) : k = 1 :=
  Y.toIndicatorData.nearGroup_k_eq_one k hk

end NearIntegralCyclotomicData

end AutoTQFT

#print axioms AutoTQFT.NearIntegralCyclotomicData.kappa_eq_N
#print axioms AutoTQFT.NearIntegralCyclotomicData.toIndicatorData
