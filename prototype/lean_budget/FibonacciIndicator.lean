import NearIntegralIndicator

/-!
The Fibonacci fusion rules give a concrete inhabitant of
`NearIntegralIndicatorData`. The four centre simples are ordered as
`(1, 1)`, `(1, τ)`, `(τ, 1)`, `(τ, τ)`. Their twists and forgetful
multiplicities are the corresponding four-entry vectors below.

All dimension and indicator identities are proved in `CyclotomicField 5 ℚ`.
This constructs the numerical indicator data; it does not construct a category.
-/

namespace AutoTQFT

open scoped BigOperators

/-- The cyclotomic dimensions, twists, and indicators of the Fibonacci category. -/
noncomputable def fibonacciIndicatorData : NearIntegralIndicatorData := by
  classical
  let E := CyclotomicField 5 ℚ
  letI : Algebra ℚ E := CyclotomicField.algebra 5 ℚ
  let : IsCyclotomicExtension {5} ℚ E := CyclotomicField.isCyclotomicExtension 5 ℚ
  let ζ : E := IsCyclotomicExtension.zeta 5 ℚ E
  have hζ : IsPrimitiveRoot ζ 5 := IsCyclotomicExtension.zeta_spec 5 ℚ E
  let σ : E ≃ₐ[ℚ] E := IsCyclotomicExtension.fromZetaAut
    (hζ.pow_of_coprime 2 (by decide))
    (Polynomial.cyclotomic.irreducible_rat (by decide))
  have hσ : σ ζ = ζ ^ 2 := IsCyclotomicExtension.fromZetaAut_spec
    (hζ.pow_of_coprime 2 (by decide))
    (Polynomial.cyclotomic.irreducible_rat (by decide))
  have h5 : ζ ^ 5 = 1 := hζ.pow_eq_one
  have hsum : 1 + ζ + ζ ^ 2 + ζ ^ 3 + ζ ^ 4 = 0 := by
    simpa [Finset.sum_range_succ] using hζ.geom_sum_eq_zero (by decide)
  let d : E := 1 + ζ + ζ ^ 4
  have hd : d ^ 2 = 1 + d := by
    dsimp [d]
    linear_combination (ζ ^ 3 + 2) * h5 + hsum
  have hD : 1 + d ^ 2 ≠ 0 := by
    intro hzero
    have hdneg : d = -2 := by linear_combination hzero - hd
    norm_num [hdneg] at hd
  have hcos : ζ ^ 4 + ζ = d - 1 := by
    dsimp [d]
    ring
  have hcos' : ζ ^ 3 + ζ ^ 2 = -d := by
    dsimp [d]
    linear_combination hsum
  have h6 : ζ ^ 6 = ζ := by
    calc
      ζ ^ 6 = ζ ^ 5 * ζ := by ring
      _ = ζ := by rw [h5]; ring
  let νρ : ℕ → E := fun j =>
    (d * (ζ ^ (3 * j) + ζ ^ (2 * j)) + d ^ 2) / (1 + d ^ 2)
  have hν1 : νρ 1 = 0 := by
    dsimp [νρ]
    rw [hcos']
    ring
  have hν2 : νρ 2 = 1 := by
    dsimp [νρ]
    rw [h6]
    have hnum : d * (ζ + ζ ^ 4) + d ^ 2 = 1 + d ^ 2 := by
      rw [add_comm ζ, hcos]
      linear_combination hd
    rw [hnum]
    exact div_self hD
  refine {
    E := E
    M := 5
    hM := by decide
    ζ := ζ
    hζ := hζ
    σ := σ
    hσ := hσ
    K := Unit
    e := ()
    dK := fun _ => 1
    dK_unit := rfl
    N := 1
    hN_def := by simp
    κ := 1
    hN := by decide
    hκ := by decide
    d := d
    hd := by simpa using hd
    c := 1
    s := 5
    hcs := by norm_num
    hs := Prime.squarefree (Nat.prime_iff.mp Nat.prime_five)
    hsM := by decide
    Z := Fin 4
    θ := ![1, ζ ^ 3, ζ ^ 2, 1]
    hθ := ?_
    mK := fun z _ => ![1, 0, 0, 1] z
    mρ := ![0, 1, 1, 1]
    νK := fun _ _ => 1
    νρ := νρ
    nsK := ?_
    nsρ := ?_
    ν1K := ?_
    ν1ρ := hν1
    ν2K := ?_
    ν2ρ := Or.inl hν2
  }
  · intro z
    fin_cases z <;> simp
    · calc
        (ζ ^ 3) ^ 5 = (ζ ^ 5) ^ 3 := by ring
        _ = 1 := by rw [h5]; norm_num
    · calc
        (ζ ^ 2) ^ 5 = (ζ ^ 5) ^ 2 := by ring
        _ = 1 := by rw [h5]; norm_num
  · intro j c
    simp [Fin.sum_univ_four, hd]
  · intro j
    change (1 + d ^ 2) *
      ((d * (ζ ^ (3 * j) + ζ ^ (2 * j)) + d ^ 2) / (1 + d ^ 2)) = _
    rw [mul_div_cancel₀ _ hD]
    simp [Fin.sum_univ_four, pow_mul]
    linear_combination hd
  · intro c
    cases c
    simp
  · intro c
    cases c
    simp

/-- The general theorem applies to the Fibonacci indicator data. -/
theorem fibonacci_kappa_eq_N : fibonacciIndicatorData.κ = fibonacciIndicatorData.N :=
  fibonacciIndicatorData.kappa_eq_N

example : fibonacciIndicatorData.κ = 1 := rfl

end AutoTQFT

#print axioms AutoTQFT.fibonacciIndicatorData
