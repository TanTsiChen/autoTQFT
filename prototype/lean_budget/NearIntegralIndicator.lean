import MultiplicityBudget
import CyclotomicTwo

/-!
# Corollary 4.5 (and Theorem 4.4) assembled from abstract indicator data

`NearIntegralIndicatorData` records exactly the inputs that the report's proof of
Corollary 4.5 takes from the literature, for a spherical pseudo-unitary fusion category `𝒞`
whose Grothendieck ring is the rank-one extension `R(K, κ)` of an *integral* fusion ring `K`
(`N = FPdim K`, extra simple `ρ` with `c ρ = d_c ρ` and `ρ² = ∑ d_c c + κ ρ`, so
`d = FPdim ρ` satisfies `d² = N + κ d`):

* the twists of the Drinfeld centre `Z(𝒞)` are `M`-th roots of unity with `M` odd
  (Bruillard–Ng–Rowell–Wang Cauchy theorem: the primes dividing the twist order divide
  `D D' = N (κ² + 4N)`, which is odd when `N, κ` are odd);
* the Galois automorphism `σ₂ : ζ_M ↦ ζ_M²` (exists since `Gal(ℚ(ζ_M)/ℚ) ≅ (ℤ/M)ˣ`);
* the Ng–Schauenburg indicator formula `D ν_j(V) = ∑_Z θ_Z^j dim Z [F(Z) : V]`, with
  `dim Z = FPdim F(Z)` (pseudo-unitarity);
* `ν₁(V) = [V : 𝟙]`; `ν₂(V) ∈ {0, ±1}` with `ν₂(V) = 0` unless `V` is self-dual and
  `ν₂(ρ) = ±1` for the self-dual `ρ`; Ng–Schauenburg Cor. 8.2(ii): an odd-dimensional
  integral fusion category has no non-trivial self-dual simple, so `ν₂(c) = 0` for `c ≠ 𝟙`;
* `M` is a common multiple of the twist order and of the squarefree part `s` of
  `κ² + 4N` (so that `√s ∈ ℚ(ζ_M)`; one may take `M = lcm(twist order, s)`).

From these, `NearIntegralIndicatorData.kappa_eq_N` proves `κ = N` (Corollary 4.5), and
`NearIntegralIndicatorData.nearGroup_k_eq_one` specializes to Theorem 4.4 (`K = ℤ[G]`,
`|G| = n` odd, `κ = n k` with `k` odd ⇒ `k = 1`). The number-theoretic step
`σ₂(√s) = -√s` for `s ≡ 5 (mod 8)` is `cyclotomic_two_neg`; the algebraic elimination is
`nearIntegral_kappa_eq_of_indicator`.
-/

namespace AutoTQFT

open Finset

/-- Abstract indicator data of a spherical pseudo-unitary fusion category with Grothendieck
ring `R(K, κ)`, `K` integral (see the module docstring). Every categorical or literature input
is a field; nothing is assumed beyond them. -/
structure NearIntegralIndicatorData where
  /-- The coefficient field (`ℚ(ζ_M)` in the application). -/
  E : Type
  [field : Field E]
  [alg : Algebra ℚ E]
  /-- A common multiple of the twist order and the squarefree part of `κ² + 4N`; odd. -/
  M : ℕ
  hM : Odd M
  /-- A primitive `M`-th root of unity. -/
  ζ : E
  hζ : IsPrimitiveRoot ζ M
  /-- The Galois automorphism `σ₂`. -/
  σ : E ≃ₐ[ℚ] E
  hσ : σ ζ = ζ ^ 2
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

attribute [instance] NearIntegralIndicatorData.field NearIntegralIndicatorData.alg
  NearIntegralIndicatorData.fintypeK NearIntegralIndicatorData.decEqK
  NearIntegralIndicatorData.fintypeZ

namespace NearIntegralIndicatorData

variable (X : NearIntegralIndicatorData)

/-- The squarefree part of the discriminant is congruent to five modulo eight. -/
lemma s_mod_eight : X.s % 8 = 5 := by
  have hN2 : X.N % 2 = 1 := Nat.odd_iff.mp X.hN
  have hk2 : X.κ % 2 = 1 := Nat.odd_iff.mp X.hκ
  have hk8 : X.κ ^ 2 % 8 = 1 := by
    rw [Nat.pow_mod]
    have h := Nat.mod_lt X.κ (by decide : 0 < 8)
    interval_cases hrem : X.κ % 8 <;> norm_num <;> omega
  have hN8 : (4 * X.N) % 8 = 4 := by omega
  have hdisc : (X.κ ^ 2 + 4 * X.N) % 8 = 5 := by omega
  have hc8 : X.c ^ 2 * X.s % 8 = 5 := by rw [← X.hcs]; exact hdisc
  rw [Nat.mul_mod, Nat.pow_mod] at hc8
  have hc_bound := Nat.mod_lt X.c (by decide : 0 < 8)
  have hs_bound := Nat.mod_lt X.s (by decide : 0 < 8)
  interval_cases hc : X.c % 8 <;> norm_num at hc8 <;> omega

/-- The natural-number discriminant remains nonzero in the coefficient field. -/
lemma discriminant_ne_zero : (X.κ : X.E) ^ 2 + 4 * (X.N : X.E) ≠ 0 := by
  have : CharZero X.E := algebraRat.charZero X.E
  have h : X.κ ^ 2 + 4 * X.N ≠ 0 := by
    have := X.hN.pos
    omega
  exact_mod_cast h

/-- Doubling the twists exchanges the two roots of the dimension equation. -/
lemma sigma_d : X.σ X.d = (X.κ : X.E) - X.d := by
  have : CharZero X.E := algebraRat.charZero X.E
  have hcs : (X.κ : X.E) ^ 2 + 4 * X.N = (X.c : X.E) ^ 2 * X.s := by
    exact_mod_cast X.hcs
  have hc0 : (X.c : X.E) ≠ 0 := by
    intro hc
    apply X.discriminant_ne_zero
    simpa [hc] using hcs
  have hr : ((2 * X.d - (X.κ : X.E)) / (X.c : X.E)) ^ 2 = (X.s : X.E) := by
    field_simp
    linear_combination 4 * X.hd + hcs
  have hneg := cyclotomic_two_neg X.hM X.hζ X.hσ X.hs X.s_mod_eight X.hsM hr
  simp only [map_div₀, map_sub, map_mul, map_ofNat, map_natCast] at hneg
  have hrneg : 2 * X.σ X.d - (X.κ : X.E) = -(2 * X.d - (X.κ : X.E)) := by
    field_simp at hneg
    exact hneg
  linear_combination hrneg / 2

/-- Every twist is squared by the prescribed cyclotomic automorphism. -/
lemma sigma_theta (z : X.Z) : X.σ (X.θ z) = X.θ z ^ 2 := by
  have : NeZero X.M := ⟨by have := X.hM.pos; omega⟩
  obtain ⟨i, _, hi⟩ := X.hζ.eq_pow_of_pow_eq_one (X.hθ z)
  rw [← hi, map_pow, X.hσ, ← pow_mul, ← pow_mul, Nat.mul_comm 2]

/-- **Corollary 4.5**: `κ = N`. -/
theorem kappa_eq_N : X.κ = X.N := by
  classical
  have : CharZero X.E := algebraRat.charZero X.E
  let d' : X.E := X.κ - X.d
  let D : X.E := X.N + X.d ^ 2
  let a (z : X.Z) : X.E := ∑ c, (X.dK c : X.E) * X.mK z c
  let b (z : X.Z) : X.E := X.mρ z
  let A (j : ℕ) : X.E := ∑ z, X.θ z ^ j * a z ^ 2
  let B (j : ℕ) : X.E := ∑ z, X.θ z ^ j * a z * b z
  let C (j : ℕ) : X.E := ∑ z, X.θ z ^ j * b z ^ 2
  -- Summing the integral indicators against their dimensions gives the A/B moments.
  have hK (j : ℕ) : D * (∑ c, (X.dK c : X.E) * X.νK j c) = A j + X.d * B j := by
    calc
      D * (∑ c, (X.dK c : X.E) * X.νK j c) =
          ∑ c, (X.dK c : X.E) * (D * X.νK j c) := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro c _
        ring
      _ = ∑ c, (X.dK c : X.E) *
          (∑ z, X.θ z ^ j * (a z + b z * X.d) * X.mK z c) := by
        simp only [D, a, b, X.nsK]
      _ = ∑ z, ∑ c, (X.dK c : X.E) *
          (X.θ z ^ j * (a z + b z * X.d) * X.mK z c) := by
        simp_rw [Finset.mul_sum]
        rw [Finset.sum_comm]
      _ = ∑ z, X.θ z ^ j * (a z + b z * X.d) * a z := by
        apply Finset.sum_congr rfl
        intro z _
        dsimp only [a]
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro c _
        ring
      _ = A j + X.d * B j := by
        dsimp only [A, B]
        rw [Finset.mul_sum, ← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro z _
        ring
  have hρ (j : ℕ) : D * X.νρ j = B j + X.d * C j := by
    calc
      D * X.νρ j = ∑ z, X.θ z ^ j * (a z + b z * X.d) * b z := X.nsρ j
      _ = B j + X.d * C j := by
        dsimp only [B, C]
        rw [Finset.mul_sum, ← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro z _
        ring
  have e1 : A 1 + X.d * B 1 = D := by
    rw [← hK]
    simp [X.ν1K, X.dK_unit]
  have e2 : A 2 + X.d * B 2 = D := by
    rw [← hK]
    simp [X.ν2K, X.dK_unit]
  have f1 : B 1 + X.d * C 1 = 0 := by
    rw [← hρ, X.ν1ρ, mul_zero]
  have f2 : B 2 + X.d * C 2 = D * X.νρ 2 := (hρ 2).symm
  -- The multiplicity coefficients are fixed, while the twists are squared.
  have ha (z : X.Z) : X.σ (a z) = a z := by
    simp only [a, map_sum, map_mul, map_natCast]
  have hb (z : X.Z) : X.σ (b z) = b z := by
    simp only [b, map_natCast]
  have hA : X.σ (A 1) = A 2 := by
    simp only [A, pow_one, map_sum, map_mul, map_pow, ha, X.sigma_theta]
  have hB : X.σ (B 1) = B 2 := by
    simp only [B, pow_one, map_sum, map_mul, ha, hb, X.sigma_theta]
  have hC : X.σ (C 1) = C 2 := by
    simp only [C, pow_one, map_sum, map_mul, map_pow, hb, X.sigma_theta]
  have hsd : X.σ X.d = d' := X.sigma_d
  have hsd' : X.σ d' = X.d := by
    simp only [d', map_sub, map_natCast, X.sigma_d]
    ring
  have hsum : X.d + d' = (X.κ : X.E) := by dsimp [d']; ring
  have hprod : X.d * d' = -(X.N : X.E) := by
    dsimp [d']
    linear_combination -X.hd
  have hN0 : (X.N : X.E) ≠ 0 := by
    exact_mod_cast (show X.N ≠ 0 by have := X.hN.pos; omega)
  have hd0 : X.d ≠ 0 := by
    intro hd0
    apply hN0
    simpa [hd0] using X.hd.symm
  have hne : X.d ≠ d' := by
    intro heq
    apply X.discriminant_ne_zero
    dsimp [d'] at heq
    linear_combination (2 * X.d - (X.κ : X.E)) * heq - 4 * X.hd
  have hDD : D * ((X.N : X.E) + d' ^ 2) =
      (X.N : X.E) * ((X.κ : X.E) ^ 2 + 4 * X.N) := by
    dsimp [D, d']
    linear_combination
      (X.d ^ 2 - (X.κ : X.E) * X.d + 3 * X.N) * X.hd
  have hD0 : D ≠ 0 := by
    intro hzero
    have hnonzero := mul_ne_zero hN0 X.discriminant_ne_zero
    apply hnonzero
    simpa [hzero] using hDD.symm
  exact nearIntegral_kappa_eq_of_indicator X.σ.toRingEquiv X.N X.κ
    X.d d' (A 1) (B 1) (C 1) (A 2) (B 2) (C 2) (X.νρ 2)
    hsd hsd' hsum hprod hne hD0 hd0 hA hB hC e1 e2 f1 f2 X.ν2ρ

/-- **Theorem 4.4**: for `K = ℤ[G]` with `|G| = n` odd (so `N = n`) and `κ = n k` with `k` odd,
`k = 1`. -/
theorem nearGroup_k_eq_one (k : ℕ) (hk : X.κ = X.N * k) : k = 1 := by
  have h := X.kappa_eq_N
  have hN0 : 0 < X.N := X.hN.pos
  rw [hk] at h
  have : X.N * k = X.N * 1 := by simpa using h
  exact Nat.eq_of_mul_eq_mul_left hN0 this

end NearIntegralIndicatorData

end AutoTQFT

#print axioms AutoTQFT.NearIntegralIndicatorData.kappa_eq_N
#print axioms AutoTQFT.NearIntegralIndicatorData.nearGroup_k_eq_one
