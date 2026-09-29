import MultiplicityBudget
open Finset
namespace AutoTQFT

variable (G : Type) [Group G] [Fintype G] [DecidableEq G]

def nearGroupN (m : ℕ) : Option G → Option G → Option G → ℕ
  | some g, some h, some k => if g * h = k then 1 else 0
  | some _, none, none => 1
  | none, some _, none => 1
  | none, none, some _ => 1
  | none, none, none => m
  | _, _, _ => 0

variable {G}

theorem sum_mul_right_eq (k l : G) : ∑ e : G, (if e * k = l then (1 : ℕ) else 0) = 1 := by
  simp [← eq_mul_inv_iff_mul_eq]

theorem sum_mul_left_eq (g l : G) : ∑ e : G, (if g * e = l then (1 : ℕ) else 0) = 1 := by
  simp [← eq_inv_mul_iff_mul_eq]

omit [Fintype G] [DecidableEq G] in
theorem inv_mul_eq_iff' (g h k : G) : g⁻¹ * k = h ↔ g * h = k := by
  rw [inv_mul_eq_iff_eq_mul, eq_comm]

omit [Fintype G] [DecidableEq G] in
theorem mul_inv_eq_iff' (g h k : G) : k * h⁻¹ = g ↔ g * h = k := by
  rw [mul_inv_eq_iff_eq_mul, eq_comm]

omit [Fintype G] [DecidableEq G] in
theorem eq_inv_iff' (g h : G) : h = g⁻¹ ↔ g * h = 1 := by
  rw [eq_comm, inv_eq_iff_mul_eq_one]

variable (G)

def nearGroupRing (m : ℕ) : FusionRingData (Option G) where
  N := nearGroupN G m
  unit := some 1
  dual := Option.map (·⁻¹)
  unit_left a b := by cases a <;> cases b <;> simp [nearGroupN]
  unit_right a b := by cases a <;> cases b <;> simp [nearGroupN]
  dual_unit := by simp
  dual_dual a := by cases a <;> simp
  pairing a b := by
    cases a <;> cases b <;> simp [nearGroupN, eq_inv_iff']
  assoc a b c d := by
    cases a <;> cases b <;> cases c <;> cases d <;>
      simp only [Fintype.sum_option, nearGroupN, boole_mul, one_mul, mul_one, mul_zero,
        zero_mul, add_zero, zero_add, Finset.sum_ite_eq, Finset.mem_univ, if_true,
        sum_mul_right_eq, sum_mul_left_eq, Finset.sum_const_zero, mul_assoc] <;> ring
  frob_left a b c := by
    cases a <;> cases b <;> cases c <;> simp [nearGroupN, inv_mul_eq_iff']
  frob_right a b c := by
    cases a <;> cases b <;> cases c <;> simp [nearGroupN, mul_inv_eq_iff']

end AutoTQFT
