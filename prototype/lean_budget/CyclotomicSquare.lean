import Mathlib

/-!
# Squaring a primitive root of odd order preserves integral relations

If `ω` is a primitive `m`-th root of unity with `m` odd, then `ω²` is a Galois conjugate of
`ω` over `ℚ`, so every integral linear relation `∑ₖ Wₖ ω^{aₖ} = 0` also holds for `ω²`.
-/

namespace CycSq

open Polynomial

theorem sum_sq_eq_zero {m : ℕ} (hm : Odd m) {ω : ℂ} (hω : IsPrimitiveRoot ω m) {n : ℕ}
    (a : Fin n → ℕ) (W : Fin n → ℤ) (h : ∑ k, (W k : ℂ) * ω ^ a k = 0) :
    ∑ k, (W k : ℂ) * (ω ^ 2) ^ a k = 0 := by
  have hpos : 0 < m := hm.pos
  have hω2 : IsPrimitiveRoot (ω ^ 2) m :=
    hω.pow_of_coprime 2 (Nat.coprime_two_left.mpr hm)
  let p : ℚ[X] := ∑ k, C (W k : ℚ) * X ^ a k
  have hev : ∀ z : ℂ, aeval z p = ∑ k, (W k : ℂ) * z ^ a k := by
    intro z
    simp [p, map_sum]
  have h1 : minpoly ℚ ω ∣ p := minpoly.dvd ℚ ω (by rw [hev]; exact h)
  have h2 : minpoly ℚ (ω ^ 2) = minpoly ℚ ω := by
    rw [← cyclotomic_eq_minpoly_rat hω hpos, ← cyclotomic_eq_minpoly_rat hω2 hpos]
  rw [← h2] at h1
  obtain ⟨q, hq⟩ := h1
  rw [← hev, hq, map_mul, minpoly.aeval, zero_mul]

end CycSq
