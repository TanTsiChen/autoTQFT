import B905L_R15_LinAlg
import B905L_R14_Swap

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

open Matrix

namespace B905.LatticeL
namespace R15

open R13

variable {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ}

/-- Reduction of an integer matrix mod 2. -/
def redZ2 {n : ℕ} (M : Matrix (Fin n) (Fin n) ℤ) : Matrix (Fin n) (Fin n) (ZMod 2) :=
  M.map (Int.cast : ℤ → ZMod 2)

lemma redZ2_mul {n : ℕ} (M N : Matrix (Fin n) (Fin n) ℤ) : redZ2 (M * N) = redZ2 M * redZ2 N := by
  ext i j
  simp [redZ2, Matrix.mul_apply]

lemma redZ2_one {n : ℕ} : redZ2 (1 : Matrix (Fin n) (Fin n) ℤ) = 1 := by
  unfold redZ2; simp

lemma redZ2_transpose {n : ℕ} (M : Matrix (Fin n) (Fin n) ℤ) : redZ2 Mᵀ = (redZ2 M)ᵀ := rfl

/-- **Toral elements commute with every lift.** -/
theorem toral_commutes (L : LiftedAction G r) (a g : Fin r → ZMod 2) (ha : L.S a = 1)
    (i : Fin c) : ∑ j, L.t a j * ((L.S g j i : ℤ) : ZMod (2 ^ (r + 1))) = L.t a i := by
  have c1 := L.cocycle a g i
  have c2 := L.cocycle g a i
  rw [add_comm g a] at c2
  rw [ha, Fbit_one] at c1
  rw [ha, Fbit_basis, sum_mul_one_col] at c2
  simp only [ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero] at c1 c2
  have h := c1.symm.trans c2
  linear_combination h

/-- The `ℤ/2`-vector of a toral element: `t_a = 2^r v_a`. -/
def toralVec (L : LiftedAction G r) (a : Fin r → ZMod 2) : Fin c → ZMod 2 :=
  fun j => ((((L.t a j).val / 2 ^ r : ℕ) : ℤ) : ZMod 2)

lemma t_eq_toral (L : LiftedAction G r) (a : Fin r → ZMod 2) (ha : L.S a = 1) (j : Fin c) :
    L.t a j = 2 ^ r * ((((L.t a j).val / 2 ^ r : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) :=
  two_torsion_eq _ (L.two_mul_t a ha j)

/-- **The toral vector is fixed (mod 2, acting on rows) by every isometry of the action.** -/
theorem toralVec_fixed (L : LiftedAction G r) (a g : Fin r → ZMod 2) (ha : L.S a = 1) :
    toralVec L a ᵥ* redZ2 (L.S g) = toralVec L a := by
  funext i
  have h := toral_commutes L a g ha i
  set n : Fin c → ℤ := fun j => (((L.t a j).val / 2 ^ r : ℕ) : ℤ) with hn
  have hsum : ∑ j, L.t a j * ((L.S g j i : ℤ) : ZMod (2 ^ (r + 1))) =
      2 ^ r * (((∑ j, n j * L.S g j i : ℤ)) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    rw [t_eq_toral L a ha j, Int.cast_mul]
    ring
  rw [hsum, t_eq_toral L a ha i] at h
  have h2 := (half_mul_intCast_eq_iff _ _).1 h
  simp only [vecMul, dotProduct, toralVec, redZ2, Matrix.map_apply]
  rw [Int.cast_sum] at h2
  simp only [Int.cast_mul] at h2
  exact h2

/-- The common row-fixed subspace of all isometries of the action, mod 2. -/
def rowFix (L : LiftedAction G r) : Submodule (ZMod 2) (Fin c → ZMod 2) :=
  ⨅ g, rowFixSub (redZ2 (L.S g))

lemma mem_rowFix (L : LiftedAction G r) (v : Fin c → ZMod 2) :
    v ∈ rowFix L ↔ ∀ g, v ᵥ* redZ2 (L.S g) = v := by
  simp only [rowFix, Submodule.mem_iInf, mem_rowFixSub]

lemma toralVec_injective (L : LiftedAction G r) (a b : Fin r → ZMod 2) (ha : L.S a = 1)
    (hb : L.S b = 1) (h : toralVec L a = toralVec L b) : a = b := by
  have ht : L.t a = L.t b := by
    funext j
    rw [t_eq_toral L a ha j, t_eq_toral L b hb j]
    exact (half_mul_intCast_eq_iff _ _).2 (congrFun h j)
  have hab : L.S (a + b) = 1 := by rw [L.S_add, ha, hb, Matrix.mul_one]
  have htab : L.t (a + b) = 0 := by
    rw [L.t_add_of_toral a b hb, ht]
    funext j
    rw [Pi.add_apply, Pi.zero_apply, ← two_mul]
    exact L.two_mul_t b hb j
  have h0 := L.faithful (a + b) hab htab
  calc a = a + (a + b) := by rw [h0, add_zero]
    _ = b := by rw [← add_assoc, add_self_fun, zero_add]

/-- **The toral kernel embeds in the fixed characters mod 2.** -/
theorem toral_card_le_rowFix (L : LiftedAction G r) :
    Nat.card {a // L.S a = 1} ≤ Nat.card (rowFix L) := by
  refine Nat.card_le_card_of_injective
    (fun a => ⟨toralVec L a.1, (mem_rowFix L _).2 (fun g => toralVec_fixed L a.1 g a.2)⟩) ?_
  intro a b h
  exact Subtype.ext (toralVec_injective L a.1 b.1 a.2 b.2 (congrArg Subtype.val h))

/-- **`2^r ≤ |fixed characters mod 2| · |image|`.** -/
theorem two_pow_le_rowFix_mul_image (L : LiftedAction G r) :
    2 ^ r ≤ Nat.card (rowFix L) * Nat.card (Set.range L.S) := by
  rw [card_eq_kernel_mul_image L]
  exact Nat.mul_le_mul_right _ (toral_card_le_rowFix L)

end R15
end B905.LatticeL
