import B905L_R39_Toral

/-!
# Round 39 (part 2a): explicit data for `N(A1²⁴) = Λ(Golay)`

Definitions and kernel-checked (`decide +kernel`) finite facts used in `B905L_R39_A1.lean`:
the Golay redundancy matrix in standard form, the basis `a1B` of `N(A1²⁴)` in scaled coordinates
`z = √2 v`, its Gram matrix `a1G`, the Golay codewords `cw`, the frame vectors `a1F`, and the
minimum weight 8 of the Golay code (`golay_minWeight'`, checked on all `2¹²` messages).
-/

open Matrix

namespace B905.LatticeL
namespace R39

/-- Rows of the Golay redundancy matrix `A` (standard form `[I₁₂ | A]`), as bit masks. -/
def golayMask (j : ℕ) : ℕ :=
  [2787, 3526, 367, 734, 1468, 2459, 2870, 3692, 1595, 3733, 1993, 3441].getD j 0

/-- The entry `A j k ∈ {0, 1}`. -/
def golayBit (j k : ℕ) : ℤ := if Nat.testBit (golayMask j) k then 1 else 0

/-- **Basis of `N(A1²⁴)`** in scaled coordinates `z = √2 v` (columns). -/
def a1B : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j =>
  if j.val < 12 then
    (if i.val = j.val then 1 else if 12 ≤ i.val then golayBit j.val (i.val - 12) else 0)
  else (if i = j then 2 else 0)

/-- **The Gram matrix of `N(A1²⁴)`**: `a1G = a1Bᵀ a1B / 2`. -/
def a1G : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j => (∑ k, a1B k i * a1B k j) / 2

theorem a1_gram_eq : a1Bᵀ * a1B = (2 : ℤ) • a1G := by decide +kernel

theorem a1B_lower : a1B.BlockTriangular OrderDual.toDual := by
  intro i j h
  simp only [OrderDual.toDual_lt_toDual] at h
  unfold a1B; simp only [of_apply]
  revert i j; decide +kernel

theorem a1B_det : a1B.det = 2 ^ 12 := by
  rw [det_of_lowerTriangular _ a1B_lower]; decide +kernel

theorem a1G_symm : a1Gᵀ = a1G := by decide +kernel

theorem a1G_even : ∀ i, 2 ∣ a1G i i := by decide +kernel

/-- The Golay codeword with message `v ∈ F₂¹²`: `cw v = (v, Aᵀ v)`. -/
def cw (v : Fin 12 → ZMod 2) : Fin 24 → ZMod 2 := fun i =>
  ∑ j : Fin 12, ((a1B i (Fin.castAdd 12 j) : ℤ) : ZMod 2) * v j

set_option maxHeartbeats 0 in
theorem golay_mw_0000 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 0, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 0, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0001 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 0, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 0, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0010 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 0, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 0, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0011 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 0, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 0, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0100 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 1, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 1, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0101 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 1, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 1, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0110 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 1, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 1, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_0111 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![0, 1, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![0, 1, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1000 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 0, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 0, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1001 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 0, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 0, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1010 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 0, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 0, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1011 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 0, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 0, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1100 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 1, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 1, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1101 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 1, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 1, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1110 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 1, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 1, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_mw_1111 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    (![1, 1, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] : Fin 12 → ZMod 2) ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![1, 1, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

/-- **Minimum weight 8** of the extended Golay code, on explicit messages. -/
theorem golay_minWeight' : ∀ a0 a1 a2 a3 a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    ![a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11] ≠ 0 →
    8 ≤ (Finset.univ.filter (fun i => cw ![a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  intro a0 a1 a2 a3
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a0 with rfl | rfl <;>
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a1 with rfl | rfl <;>
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a2 with rfl | rfl <;>
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a3 with rfl | rfl
  · exact golay_mw_0000
  · exact golay_mw_0001
  · exact golay_mw_0010
  · exact golay_mw_0011
  · exact golay_mw_0100
  · exact golay_mw_0101
  · exact golay_mw_0110
  · exact golay_mw_0111
  · exact golay_mw_1000
  · exact golay_mw_1001
  · exact golay_mw_1010
  · exact golay_mw_1011
  · exact golay_mw_1100
  · exact golay_mw_1101
  · exact golay_mw_1110
  · exact golay_mw_1111

lemma a1B_right_even : ∀ i : Fin 24, ∀ j : Fin 12, (2 : ℤ) ∣ a1B i (Fin.natAdd 12 j) := by
  decide +kernel

/-- The standard basis vector `e_k` of `ℤ²⁴`. -/
def eZ (k : Fin 24) : Fin 24 → ℤ := fun i => if i = k then 1 else 0

/-- **The frame vector** `a1F k`: the lattice vector with scaled coordinates `2 e_k`
(the root `√2 e_k`). -/
def a1F (k : Fin 24) : Fin 24 → ℤ := fun i =>
  if k.val < 12 then
    (if i = k then 2 else if 12 ≤ i.val then -golayBit k.val (i.val - 12) else 0)
  else (if i = k then 1 else 0)

theorem a1F_z : ∀ k : Fin 24, a1B *ᵥ a1F k = (2 : ℤ) • eZ k := by decide +kernel

end R39
end B905.LatticeL
