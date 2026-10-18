import Std

/-!
K12: proved finite arithmetic cores. No VOA theorem is asserted here.
The modular argument must first supply a positive integral cleared cusp
numerator. The transport argument must first supply its hyperbolic plane.
The unrestricted lattice_core_L in the supplied input is still open.
-/

namespace K12

/-- A positive integral numerator with a denominator dividing 2^d
cannot equal 2^(-r) when r > d. -/
theorem dyadic_cusp_bound (d r numerator : Nat) (hn : 0 < numerator)
    (h : 2 ^ d = 2 ^ r * numerator) : r ≤ d := by
  have hmul := Nat.mul_le_mul_left (2 ^ r) hn
  simp only [Nat.mul_one] at hmul
  have hpow : 2 ^ r ≤ 2 ^ d := by omega
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hpow

/-- Once the nonsingular modular component has been cleared, the resulting
uniform arithmetic bound is c - 3, with c = 8k. -/
theorem nonsingular_cusp_bound (k r numerator : Nat) (_hk : 0 < k)
    (hn : 0 < numerator)
    (h : 2 ^ (8 * k - 3) = 2 ^ r * numerator) : r ≤ 8 * k - 3 :=
  dyadic_cusp_bound _ _ _ hn h

/-- The regular-permutation diagonal torus-plus-negation construction
does not violate B905. -/
theorem permutation_family_bound (n s : Nat) (hn : 8 ≤ n) (hs : 1 ≤ s) :
    8 * (n + 1 + s) ≤ 5 * (n * 2 ^ s) := by
  cases s with
  | zero => omega
  | succ t =>
    induction t with
    | zero => simp; omega
    | succ t ih =>
      have hpow : 1 ≤ 2 ^ (t + 1) := Nat.one_le_pow _ _ (by decide)
      have hmul := Nat.mul_le_mul_left n hpow
      simp only [Nat.mul_one] at hmul
      have hbase : 8 ≤ n * 2 ^ (t + 1) := by omega
      calc
        8 * (n + 1 + (t + 1 + 1)) = 8 * (n + 1 + (t + 1)) + 8 := by omega
        _ ≤ 5 * (n * 2 ^ (t + 1)) + 8 := Nat.add_le_add_right (ih (by omega)) 8
        _ ≤ 2 * (5 * (n * 2 ^ (t + 1))) := by omega
        _ = 5 * (n * 2 ^ (t + 1 + 1)) := by
          simp [Nat.pow_succ, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]

/-- Over F2 a line is represented by its unique nonzero vector.
The hyperbolic quadratic plane Q(x,y)=xy has just these two singular lines. -/
theorem hyperbolic_plane_singular_points (x y : Bool) :
    ((x, y) ≠ (false, false) ∧ (x && y) = false) ↔
      ((x, y) = (true, false) ∨ (x, y) = (false, true)) := by
  cases x <;> cases y <;> decide

#print axioms dyadic_cusp_bound
#print axioms nonsingular_cusp_bound
#print axioms permutation_family_bound
#print axioms hyperbolic_plane_singular_points

end K12
