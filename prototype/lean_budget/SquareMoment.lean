import Mathlib

/-!
# Square moments for rank-one extensions

The functions below are the moments `A`, `B`, `C` and the completed-square
weight `w` for the even-parity reduction of `R(K, κ)`. Throughout the statements,
`κ = N * k` and `D = N + d ^ 2` are written out explicitly. All categorical
inputs are hypotheses; the proofs use finite sums and field algebra only.

Galois equivariance of the integral indicator at `(j, u * j)` determines
`B (u * j)` and `A (u * j)`. Completing the square then gives the weighted
moment, and the separate index-zero hypotheses give its total mass.
Removing the two specified twist-one terms subtracts `k ^ 2 / 2` from both.

Only `σ d = d'` is needed from the root exchange: the additional relation
`σ d' = d` in the mathematical setting is redundant for these conclusions.
Positivity of `N` is used only to deduce `d ≠ 0` in the square-moment identity.
-/

open Finset

namespace AutoTQFT

variable {K Z : Type*} [Field K] [CharZero K] [Fintype Z]

/-- The square moment of the integral weight: `A i = ∑ z, θ z ^ i * a z ^ 2`. -/
def squareMomentA (θ a : Z → K) (i : ℕ) : K :=
  ∑ z, θ z ^ i * a z ^ 2

/-- The mixed moment: `B i = ∑ z, θ z ^ i * a z * b z`. -/
def squareMomentB (θ a b : Z → K) (i : ℕ) : K :=
  ∑ z, θ z ^ i * a z * b z

/-- The square moment of the multiplicity: `C i = ∑ z, θ z ^ i * b z ^ 2`. -/
def squareMomentC (θ b : Z → K) (i : ℕ) : K :=
  ∑ z, θ z ^ i * b z ^ 2

/-- The completed-square weight `w z = (b z - k * a z / 2) ^ 2`. -/
def squareMomentWeight (k : ℕ) (a b : Z → K) (z : Z) : K :=
  (b z - (k : K) * a z / 2) ^ 2

/-- Applying `σ` to the integral square moment multiplies its index by `u`. -/
lemma squareMoment_map_A (σ : K ≃+* K) (u : ℕ) (θ a : Z → K)
    (hθ : ∀ z, σ (θ z) = θ z ^ u) (ha : ∀ z, σ (a z) = a z) (i : ℕ) :
    σ (squareMomentA θ a i) = squareMomentA θ a (u * i) := by
  simp only [squareMomentA, map_sum, map_mul, map_pow, hθ, ha, ← pow_mul]

/-- Applying `σ` to the mixed moment multiplies its index by `u`. -/
lemma squareMoment_map_B (σ : K ≃+* K) (u : ℕ) (θ a b : Z → K)
    (hθ : ∀ z, σ (θ z) = θ z ^ u) (ha : ∀ z, σ (a z) = a z)
    (hb : ∀ z, σ (b z) = b z) (i : ℕ) :
    σ (squareMomentB θ a b i) = squareMomentB θ a b (u * i) := by
  simp only [squareMomentB, map_sum, map_mul, map_pow, hθ, ha, hb, ← pow_mul]

/-- The completed-square sum is `C i - k * B i + k ^ 2 / 4 * A i`. -/
lemma squareMoment_expand (k : ℕ) (θ a b : Z → K) (i : ℕ) :
    (∑ z, squareMomentWeight k a b z * θ z ^ i) =
      squareMomentC θ b i - (k : K) * squareMomentB θ a b i +
        (k : K) ^ 2 / 4 * squareMomentA θ a i := by
  simp only [squareMomentWeight, squareMomentA, squareMomentB, squareMomentC,
    mul_sum, ← sum_sub_distrib, ← sum_add_distrib]
  apply sum_congr rfl
  intro z _
  ring

/-- Galois equivariance forces the mixed moment to be `κ * t (u * j)`. -/
theorem squareMoment_B (σ : K ≃+* K) (N k u j : ℕ) (d d' : K)
    (θ a b : Z → K) (t : ℕ → K)
    (hd : σ d = d') (hsum : d + d' = (N : K) * k) (hne : d ≠ d')
    (hθ : ∀ z, σ (θ z) = θ z ^ u) (ha : ∀ z, σ (a z) = a z)
    (hb : ∀ z, σ (b z) = b z)
    (eK : ∀ i, squareMomentA θ a i + d * squareMomentB θ a b i =
      ((N : K) + d ^ 2) * t i)
    (ht : σ (t j) = t (u * j)) :
    squareMomentB θ a b (u * j) = (N : K) * k * t (u * j) := by
  have hA := squareMoment_map_A σ u θ a hθ ha j
  have hB := squareMoment_map_B σ u θ a b hθ ha hb j
  have eK' : squareMomentA θ a (u * j) + d' * squareMomentB θ a b (u * j) =
      ((N : K) + d' ^ 2) * t (u * j) := by
    have h := congrArg σ (eK j)
    simpa only [map_add, map_mul, map_pow, map_natCast, hA, hB, hd, ht] using h
  apply mul_left_cancel₀ (sub_ne_zero.mpr hne)
  linear_combination eK (u * j) - eK' + (d - d') * t (u * j) * hsum

/-- The integral square moment is `2 * N * t (u * j)`. -/
theorem squareMoment_A (σ : K ≃+* K) (N k u j : ℕ) (d d' : K)
    (θ a b : Z → K) (t : ℕ → K)
    (hd : σ d = d') (hsum : d + d' = (N : K) * k)
    (hprod : d * d' = -(N : K)) (hne : d ≠ d')
    (hθ : ∀ z, σ (θ z) = θ z ^ u) (ha : ∀ z, σ (a z) = a z)
    (hb : ∀ z, σ (b z) = b z)
    (eK : ∀ i, squareMomentA θ a i + d * squareMomentB θ a b i =
      ((N : K) + d ^ 2) * t i)
    (ht : σ (t j) = t (u * j)) :
    squareMomentA θ a (u * j) = 2 * (N : K) * t (u * j) := by
  have hB := squareMoment_B σ N k u j d d' θ a b t hd hsum hne hθ ha hb eK ht
  linear_combination eK (u * j) - d * hB +
    d * t (u * j) * hsum - t (u * j) * hprod

/-- The completed-square moment at `u * j`. No ordering on `K` is assumed. -/
theorem squareMoment_P (σ : K ≃+* K) (N k u j : ℕ) (d d' : K)
    (θ a b : Z → K) (t ν : ℕ → K) (hN : 0 < N)
    (hd : σ d = d') (hsum : d + d' = (N : K) * k)
    (hprod : d * d' = -(N : K)) (hne : d ≠ d')
    (hθ : ∀ z, σ (θ z) = θ z ^ u) (ha : ∀ z, σ (a z) = a z)
    (hb : ∀ z, σ (b z) = b z)
    (eK : ∀ i, squareMomentA θ a i + d * squareMomentB θ a b i =
      ((N : K) + d ^ 2) * t i)
    (eρ : ∀ i, squareMomentB θ a b i + d * squareMomentC θ b i =
      ((N : K) + d ^ 2) * ν i)
    (ht : σ (t j) = t (u * j)) :
    (∑ z, squareMomentWeight k a b z * θ z ^ (u * j)) =
      (d - d') * (ν (u * j) - (k : K) * t (u * j) / 2) := by
  have hN0 : (N : K) ≠ 0 := by exact_mod_cast (Nat.ne_of_gt hN)
  have hd0 : d ≠ 0 := by
    intro h
    apply hN0
    simpa [h] using hprod.symm
  have hB := squareMoment_B σ N k u j d d' θ a b t hd hsum hne hθ ha hb eK ht
  have hA := squareMoment_A σ N k u j d d' θ a b t hd hsum hprod hne hθ ha hb eK ht
  have hD : d * (d - d') = (N : K) + d ^ 2 := by
    linear_combination -hprod
  have hD' : (N : K) + d ^ 2 = 2 * (N : K) + (N : K) * k * d := by
    linear_combination d * hsum - hprod
  rw [squareMoment_expand, hB, hA]
  apply mul_left_cancel₀ hd0
  linear_combination eρ (u * j) - hB -
    (ν (u * j) - (k : K) * t (u * j) / 2) * hD +
    ((k : K) * t (u * j) / 2) * hD'

/-- The total completed-square mass, from the three index-zero hypotheses.
Removing the two twist-one summands `𝟙` and `V`, each of weight `k ^ 2 / 4`,
leaves `W = 2 * N + (N ^ 2 - 1) * k ^ 2 / 2`; see `squareMoment_W_rest`. -/
theorem squareMoment_W (N k : ℕ) (θ a b : Z → K)
    (hA0 : squareMomentA θ a 0 = 2 * (N : K) ^ 2)
    (hB0 : squareMomentB θ a b 0 = (N : K) * ((N : K) * k))
    (hC0 : squareMomentC θ b 0 = 2 * (N : K) + ((N : K) * k) ^ 2) :
    (∑ z, squareMomentWeight k a b z) = 2 * (N : K) + (N : K) ^ 2 * k ^ 2 / 2 := by
  have h := squareMoment_expand k θ a b 0
  simp only [pow_zero, mul_one] at h
  rw [h, hA0, hB0, hC0]
  ring

omit [CharZero K] in
/-- Removing two distinct terms from a finite sum subtracts their values. -/
private lemma squareMoment_erase_two [DecidableEq Z] (f : Z → K)
    (z₁ zV : Z) (hz : z₁ ≠ zV) :
    (∑ z ∈ (Finset.univ.erase z₁).erase zV, f z) =
      (∑ z, f z) - f z₁ - f zV := by
  have hzV : zV ∈ (Finset.univ : Finset Z).erase z₁ := by simp [hz.symm]
  rw [sum_erase_eq_sub hzV, sum_erase_eq_sub (mem_univ z₁)]

/-- Removing `𝟙` and `V` subtracts `k ^ 2 / 2` from the completed-square moment. -/
theorem squareMoment_P_rest [DecidableEq Z]
    (σ : K ≃+* K) (N k u j : ℕ) (d d' : K)
    (θ a b : Z → K) (t ν : ℕ → K) (hN : 0 < N)
    (hd : σ d = d') (hsum : d + d' = (N : K) * k)
    (hprod : d * d' = -(N : K)) (hne : d ≠ d')
    (hθ : ∀ z, σ (θ z) = θ z ^ u) (ha : ∀ z, σ (a z) = a z)
    (hb : ∀ z, σ (b z) = b z)
    (eK : ∀ i, squareMomentA θ a i + d * squareMomentB θ a b i =
      ((N : K) + d ^ 2) * t i)
    (eρ : ∀ i, squareMomentB θ a b i + d * squareMomentC θ b i =
      ((N : K) + d ^ 2) * ν i)
    (ht : σ (t j) = t (u * j))
    (z₁ zV : Z) (hz : z₁ ≠ zV) (hθ₁ : θ z₁ = 1) (hθV : θ zV = 1)
    (ha₁ : a z₁ = 1) (hb₁ : b z₁ = 0) (haV : a zV = 1) (hbV : b zV = (k : K)) :
    (∑ z ∈ (Finset.univ.erase z₁).erase zV,
      squareMomentWeight k a b z * θ z ^ (u * j)) =
      (d - d') * (ν (u * j) - (k : K) * t (u * j) / 2) - (k : K) ^ 2 / 2 := by
  rw [squareMoment_erase_two (fun z => squareMomentWeight k a b z * θ z ^ (u * j))
    z₁ zV hz]
  rw [squareMoment_P σ N k u j d d' θ a b t ν hN hd hsum hprod hne hθ ha hb eK eρ ht]
  simp only [squareMomentWeight, hθ₁, hθV, ha₁, hb₁, haV, hbV, one_pow, mul_one]
  ring

/-- The remaining total mass is `2 * N + (N ^ 2 - 1) * k ^ 2 / 2`.
The twists at the removed terms are immaterial for this index-zero identity. -/
theorem squareMoment_W_rest [DecidableEq Z] (N k : ℕ) (θ a b : Z → K)
    (hA0 : squareMomentA θ a 0 = 2 * (N : K) ^ 2)
    (hB0 : squareMomentB θ a b 0 = (N : K) * ((N : K) * k))
    (hC0 : squareMomentC θ b 0 = 2 * (N : K) + ((N : K) * k) ^ 2)
    (z₁ zV : Z) (hz : z₁ ≠ zV)
    (ha₁ : a z₁ = 1) (hb₁ : b z₁ = 0) (haV : a zV = 1) (hbV : b zV = (k : K)) :
    (∑ z ∈ (Finset.univ.erase z₁).erase zV, squareMomentWeight k a b z) =
      2 * (N : K) + ((N : K) ^ 2 - 1) * k ^ 2 / 2 := by
  rw [squareMoment_erase_two (squareMomentWeight k a b) z₁ zV hz,
    squareMoment_W N k θ a b hA0 hB0 hC0]
  simp only [squareMomentWeight, ha₁, hb₁, haV, hbV, mul_one]
  ring

end AutoTQFT

#print axioms AutoTQFT.squareMoment_B
#print axioms AutoTQFT.squareMoment_A
#print axioms AutoTQFT.squareMoment_P
#print axioms AutoTQFT.squareMoment_W
#print axioms AutoTQFT.squareMoment_P_rest
#print axioms AutoTQFT.squareMoment_W_rest
