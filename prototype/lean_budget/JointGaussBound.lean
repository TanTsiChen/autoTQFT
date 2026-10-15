import SqrtGaussBound

/-!
# Joint Gauss bounds

For a square root `h` of a squarefree `s > 1` (built from Gauss sums) we bound the joint
functional `c |T(y h)| - T(y) - T(y²)` over all roots of unity `y`, where `T` is the normalized
trace and `c = H(s)/s` is the first-moment constant.

This file: elementary facts on traces of roots of unity, and the reduction of a joint bound to
roots whose order involves only the primes of the support of `h` (`JointBound.of_primary`).
-/

namespace AutoTQFT

namespace EvenCert

open Finset

variable {L : Type*} [Field L] [NumberField L]

/-- A *joint Gauss bound* for `g` with constant `c` and bound `B`:
`c |T(y g)| - T(y) - T(y²) ≤ B` for every root of unity `y`. -/
def JointBound (g : L) (c B : ℚ) : Prop :=
  ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → c * |ntr (y * g)| - ntr y - ntr (y ^ 2) ≤ B

/-- The trace of a root of unity: order `1`, order `2`, or absolute value at most `1/2`. -/
theorem ntr_root_cases {z : L} {M : ℕ} (hM : 0 < M) (hz : z ^ M = 1) :
    (orderOf z = 1 ∧ ntr z = 1) ∨ (orderOf z = 2 ∧ ntr z = -1) ∨ |ntr z| ≤ 1 / 2 := by
  rw [ntr_root hM hz]
  have hpos : 0 < orderOf z := orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨M, hM, hz⟩)
  rcases Nat.lt_or_ge (orderOf z) 3 with h3 | h3
  · interval_cases h : orderOf z
    · left; simp
    · right; left
      refine ⟨rfl, ?_⟩
      rw [ArithmeticFunction.moebius_apply_prime Nat.prime_two]
      norm_num
  · right; right
    have htot : 2 ≤ Nat.totient (orderOf z) := by
      have he := Nat.totient_even (by omega : 2 < orderOf z)
      have hp := Nat.totient_pos.mpr hpos
      obtain ⟨r, hr⟩ := he
      omega
    have ht : (2 : ℚ) ≤ (Nat.totient (orderOf z) : ℚ) := by exact_mod_cast htot
    have hmu : |(ArithmeticFunction.moebius (orderOf z) : ℚ)| ≤ 1 := by
      exact_mod_cast ArithmeticFunction.abs_moebius_le_one (n := orderOf z)
    rw [abs_div, abs_of_pos (by linarith : (0 : ℚ) < (Nat.totient (orderOf z) : ℚ)),
      div_le_iff₀ (by linarith)]
    linarith

/-- `-T(y) - T(y²) ≤ 1` for every root of unity. -/
theorem neg_ntr_sub_ntr_sq_le {y : L} {M : ℕ} (hM : 0 < M) (hy : y ^ M = 1) :
    -ntr y - ntr (y ^ 2) ≤ 1 := by
  have hy2 : (y ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hy, one_pow]
  have hT1 : |ntr y| ≤ 1 := abs_ntr_root_le hM hy
  have hT2 : |ntr (y ^ 2)| ≤ 1 := abs_ntr_root_le hM hy2
  rcases ntr_root_cases hM hy with ⟨h1, -⟩ | ⟨h1, ht⟩ | h1
  · have : y = 1 := orderOf_eq_one_iff.mp h1
    subst this
    rw [one_pow, ntr_one]; norm_num
  · have : y ^ 2 = 1 := by rw [← h1]; exact pow_orderOf_eq_one y
    rw [this, ntr_one, ht]; norm_num
  · rcases ntr_root_cases hM hy2 with ⟨-, h2⟩ | ⟨h2, -⟩ | h2
    · rw [h2]; linarith [abs_le.mp h1]
    · -- `y` has order `4`, so `T y = 0`
      have hpos : 0 < orderOf y :=
        orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨M, hM, hy⟩)
      have hord : orderOf (y ^ 2) = orderOf y / Nat.gcd (orderOf y) 2 :=
        orderOf_pow' y (by norm_num)
      have h4 : orderOf y = 4 := by
        rw [h2] at hord
        rcases Nat.coprime_or_dvd_of_prime Nat.prime_two (orderOf y) with hc | hd
        · rw [Nat.Coprime, Nat.gcd_comm] at hc
          rw [hc, Nat.div_one] at hord
          rw [← hord] at hc
          norm_num at hc
        · rw [Nat.gcd_eq_right hd] at hord
          omega
      have hT0 : ntr y = 0 := by
        rw [ntr_root hM hy, h4]
        have : ArithmeticFunction.moebius 4 = 0 := by
          rw [ArithmeticFunction.moebius_eq_zero_of_not_squarefree]
          rw [show (4 : ℕ) = 2 * 2 by norm_num, Nat.squarefree_mul_iff]
          simp [Nat.Coprime]
        rw [this]; simp
      rw [hT0]; linarith [abs_le.mp hT2]
    · linarith [abs_le.mp h1, abs_le.mp h2]

/-- On a root of unity of odd order, `T(u²) = T(u)`. -/
theorem ntr_sq_eq_of_coprime_two {u : L} {M : ℕ} (hM : 0 < M) (hu : u ^ M = 1)
    (hodd : Nat.Coprime M 2) : ntr (u ^ 2) = ntr u := by
  have hu2 : (u ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu, one_pow]
  have hdvd : orderOf u ∣ M := orderOf_dvd_of_pow_eq_one hu
  have hcop : Nat.Coprime (orderOf u) 2 := Nat.Coprime.coprime_dvd_left hdvd hodd
  have hord : orderOf (u ^ 2) = orderOf u := by
    rw [orderOf_pow' u (by norm_num), hcop, Nat.div_one]
  rw [ntr_root hM hu2, ntr_root hM hu, hord]

/-- **Reduction to primary roots.** If `g` is supported on `A` (with `2 ∣ A`) and the two
inequalities hold for roots of unity whose order involves only the primes of `A`, then `g` has
the joint bound `B`. -/
theorem JointBound.of_primary {g : L} {A : ℕ} {c B : ℚ} (hA : 0 < A) (h2A : 2 ∣ A)
    (hm : g ∈ rootSpan L A) (hc : 0 ≤ c)
    (hprim : ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ A) →
      c * |ntr (y * g)| - ntr y - ntr (y ^ 2) ≤ B ∧
        c * |ntr (y * g)| + |ntr y + ntr (y ^ 2)| ≤ 2 * B) :
    JointBound g c B := by
  intro y M hM hy
  obtain ⟨M₁, M₂, rfl, hc2, hc12, hpr⟩ := exists_primary_factor M A hM hA
  obtain ⟨u₁, u₂, hu₁, hu₂, rfl⟩ := exists_root_split hc12 hM hy
  have hM₁ : 0 < M₁ := Nat.pos_of_mul_pos_right hM
  have hM₂ : 0 < M₂ := Nat.pos_of_mul_pos_left hM
  have hcop : Nat.Coprime M₂ (M₁ * A) := Nat.coprime_mul_iff_right.mpr ⟨hc12.symm, hc2⟩
  have hodd : Nat.Coprime M₂ 2 := Nat.Coprime.coprime_dvd_right h2A hc2
  have hxg : ntr (u₁ * u₂ * g) = ntr u₂ * ntr (u₁ * g) := by
    rw [show u₁ * u₂ * g = u₂ * (u₁ * g) by ring]
    exact ntr_mul_of_mem_rootSpan hM₂ (Nat.mul_pos hM₁ hA) hcop (root_mem_rootSpan hu₂)
      (mul_mem_rootSpan (root_mem_rootSpan hu₁) hm)
  have hx1 : ntr (u₁ * u₂) = ntr u₁ * ntr u₂ := ntr_mul_roots_coprime hM₁ hM₂ hc12 hu₁ hu₂
  have hu₁2 : (u₁ ^ 2) ^ M₁ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu₁, one_pow]
  have hu₂2 : (u₂ ^ 2) ^ M₂ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu₂, one_pow]
  have hx2 : ntr ((u₁ * u₂) ^ 2) = ntr (u₁ ^ 2) * ntr u₂ := by
    rw [mul_pow, ntr_mul_roots_coprime hM₁ hM₂ hc12 hu₁2 hu₂2,
      ntr_sq_eq_of_coprime_two hM₂ hu₂ hodd]
  rw [hxg, hx1, hx2]
  obtain ⟨h1, h2⟩ := hprim u₁ M₁ hM₁ hu₁ hpr
  set τ := ntr u₂
  set x := ntr (u₁ * g)
  set a := ntr u₁
  set b := ntr (u₁ ^ 2)
  rcases ntr_root_cases hM₂ hu₂ with ⟨ho, -⟩ | ⟨ho, -⟩ | hτ
  · have : u₂ = 1 := orderOf_eq_one_iff.mp ho
    have hτ1 : τ = 1 := by simp only [τ, this, ntr_one]
    rw [hτ1]
    simpa using h1
  · exfalso
    have hdvd : orderOf u₂ ∣ M₂ := orderOf_dvd_of_pow_eq_one hu₂
    rw [ho] at hdvd
    have := Nat.Coprime.coprime_dvd_left hdvd hodd
    norm_num at this
  · have hQ : 0 ≤ c * |x| + |a + b| := by positivity
    have e1 : c * |τ * x| - a * τ - b * τ = |τ| * (c * |x|) - τ * (a + b) := by
      rw [abs_mul]; ring
    rw [e1]
    have e2 : -(τ * (a + b)) ≤ |τ| * |a + b| := by
      rw [← abs_mul]; exact neg_le_abs _
    have e3 : |τ| * (c * |x| + |a + b|) ≤ 1 / 2 * (2 * B) :=
      mul_le_mul hτ h2 hQ (by norm_num)
    nlinarith

end EvenCert

end AutoTQFT
