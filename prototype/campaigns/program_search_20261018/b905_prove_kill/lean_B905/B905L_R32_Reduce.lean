import B905L_R31_Analysis
import B905L_R32_Overlattice


/-!
# Round 32: reduction of `LHoldsAt 16` to classification and `D16⁺`

* `Classify16`: every `GramData 16` is integrally equivalent to a block lattice of two rank-8
  blocks (`E8 ⊕ E8`) or to `D16⁺` (`d16G`).
* `LOnD16`: Statement L on the single Gram matrix `d16G`.
* `LHoldsAt_sixteen_of`: `E8RankBound`, `Classify16` and `LOnD16` give `LHoldsAt 16`.
* `LHoldsAt_sixteen_iff`: given `E8RankBound` and `Classify16`, `LHoldsAt 16 ↔ LOnD16`.
* `liftedAction_monomial`: every lifted action on `D16⁺` is frame-monomial; signs are even.
-/

open Matrix

namespace B905.LatticeL
namespace R32

/-- **Classification of rank-16 even unimodular lattices** (stated): every `GramData 16` is
integrally equivalent to a block-diagonal Gram matrix with two rank-8 blocks, or to `D16⁺`. -/
def Classify16 : Prop :=
  ∀ Γ : GramData (8 * 2),
    (∃ Γ' : GramData (8 * 2), R9.IsBlockGram8 Γ'.G ∧ Nonempty (R13.IntEquiv Γ.G Γ'.G)) ∨
      Nonempty (R13.IntEquiv Γ.G d16G)

/-- **Statement L on `D16⁺`**: every type-zero lifted action on `d16G` has `8 r ≤ 80`. -/
def LOnD16 : Prop := ∀ r : ℕ, r ≤ 32 → R13.LHoldsFor d16G r

/-- **Reduction.** `LHoldsAt 16` follows from `E8RankBound`, the classification and
Statement L on `D16⁺`. -/
theorem LHoldsAt_sixteen_of (hE8 : R14.E8RankBound) (hC : Classify16) (hD : LOnD16) :
    LHoldsAt 16 := by
  intro r hc h8 hr Γ L F hT
  rcases hC Γ with ⟨Γ', hblk, ⟨E⟩⟩ | hE
  · by_contra hv
    exact R31.counterexample_not_blockE8 (t := 2) hE8 ⟨hc, h8, hr, hT, by omega⟩ hblk E
  · obtain ⟨E⟩ := hE
    exact (R13.LHoldsFor_transport (Γ' := D16plus) E r).2 (hD r hr) L F hT

/-- Statement L at charge 16 restricted to `D16⁺` is implied by `LHoldsAt 16`. -/
theorem LOnD16_of_LHoldsAt (h : LHoldsAt 16) : LOnD16 := fun r hr L F hT =>
  h r (by norm_num) (by norm_num) hr D16plus L F hT

/-- Given `E8RankBound` and the classification, `LHoldsAt 16` is *equivalent* to Statement L
on `D16⁺`. -/
theorem LHoldsAt_sixteen_iff (hE8 : R14.E8RankBound) (hC : Classify16) :
    LHoldsAt 16 ↔ LOnD16 :=
  ⟨LOnD16_of_LHoldsAt, LHoldsAt_sixteen_of hE8 hC⟩

/-! ### Classification from root sublattices -/

/-- **Root sublattice statement**: every rank-16 even unimodular lattice contains a full-rank
sublattice isometric to a block lattice of two rank-8 blocks (`E8 ⊕ E8`), or one isometric to
the `D16` root lattice. (This is the root-system part of the classification; it is not proved
here.) -/
def RootSublattice16 : Prop :=
  ∀ Γ : GramData (8 * 2),
    (∃ (Γ' : GramData (8 * 2)) (V : Matrix (Fin (8 * 2)) (Fin (8 * 2)) ℤ),
        R9.IsBlockGram8 Γ'.G ∧ Vᵀ * Γ.G * V = Γ'.G) ∨
      ∃ V : Matrix (Fin 16) (Fin 16) ℤ, Vᵀ * Γ.G * V = hD16

/-- **The root sublattice statement implies the classification**: the `E8 ⊕ E8` case is
immediate (a full-rank sublattice of determinant `1` is the whole lattice), and the `D16` case is
`intEquiv_of_D16_sublattice` (the only even unimodular overlattices of `D16` are `D16⁺`). -/
theorem classify16_of_rootSublattice (h : RootSublattice16) : Classify16 := by
  intro Γ
  rcases h Γ with ⟨Γ', V, hblk, hV⟩ | ⟨V, hV⟩
  · left
    refine ⟨Γ', hblk, ⟨R13.intEquivOfDet V ?_ hV⟩⟩
    have := congrArg det hV
    rw [det_mul, det_mul, det_transpose, Γ.det_one, Γ'.det_one] at this
    have h : (V.det - 1) * (V.det + 1) = 0 := by ring_nf; linarith
    rcases mul_eq_zero.1 h with h | h
    · left; linarith
    · right; linarith
  · right
    exact intEquiv_of_D16_sublattice Γ V hV

/-- `LHoldsAt 16` from `E8RankBound`, the root sublattice statement and Statement L on
`D16⁺`. -/
theorem LHoldsAt_sixteen_of_root (hE8 : R14.E8RankBound) (hR : RootSublattice16)
    (hD : LOnD16) : LHoldsAt 16 :=
  LHoldsAt_sixteen_of hE8 (classify16_of_rootSublattice hR) hD

/-! ### Lifted actions on `D16⁺` are frame-monomial -/

/-- Column sums of `dBm` are divisible by `4`. -/
theorem dBm_colsum : ∀ j : Fin 16, 4 ∣ ∑ i, dBm i j := by decide +kernel

/-- The doubled coordinates of every lattice vector sum to a multiple of `4`. -/
theorem z_sum (x : Fin 16 → ℤ) : 4 ∣ ∑ i, (dBm *ᵥ x) i := by
  simp only [mulVec, dotProduct]
  rw [Finset.sum_comm]
  exact Finset.dvd_sum (fun j _ => by
    rw [← Finset.sum_mul]; exact Dvd.dvd.mul_right (dBm_colsum j) _)

/-- **Every integral isometry of `D16⁺` is an even signed permutation**: a permutation `π` of
the orthonormal frame and signs `s` with `∏ s = 1`, such that `dBm * S = P * dBm`. -/
theorem d16_isometry_even_monomial {S : Matrix (Fin 16) (Fin 16) ℤ}
    (hS : Sᵀ * d16G * S = d16G) :
    ∃ (π : Equiv.Perm (Fin 16)) (s : Fin 16 → ℤ), (∀ b, s b = 1 ∨ s b = -1) ∧
      ∏ b, s b = 1 ∧
      dBm * S = (Matrix.of fun x b => if x = π b then s b else 0) * dBm := by
  obtain ⟨π, s, hs, hP⟩ := d16_isometry_monomial hS
  refine ⟨π, s, hs, ?_, hP⟩
  -- apply both sides to the glue vector `e₁₅` (doubled coordinates `(1,…,1)`)
  have h15 : dBm *ᵥ (S *ᵥ Pi.single 15 1) =
      (Matrix.of fun x b => if x = π b then s b else 0) *ᵥ (dBm *ᵥ Pi.single 15 1) := by
    rw [mulVec_mulVec, hP, ← mulVec_mulVec]
  have hcol : dBm *ᵥ Pi.single (15 : Fin 16) 1 = fun _ => 1 := by decide +kernel
  rw [hcol] at h15
  have hsum := z_sum (S *ᵥ Pi.single 15 1)
  rw [h15] at hsum
  have hval : ∑ i, ((Matrix.of fun x b => if x = π b then s b else 0) *ᵥ
      (fun _ : Fin 16 => (1 : ℤ))) i = ∑ b, s b := by
    simp only [mulVec, dotProduct, of_apply, mul_one]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro b _
    rw [Finset.sum_ite_eq']
    simp
  rw [hval] at hsum
  -- `∑ s ≡ 0 (mod 4)` with `s b = ±1` forces an even number of `-1`s
  set m := (Finset.univ.filter (fun b => s b = -1)).card with hm
  have hsum' : ∑ b, s b = 16 - 2 * (m : ℤ) := by
    have : ∀ b, s b = 1 - 2 * (if s b = -1 then 1 else 0) := by
      intro b; rcases hs b with h | h <;> simp [h]
    rw [Finset.sum_congr rfl (fun b _ => this b), Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_boole]
    simp [hm]
  have hprod : ∏ b, s b = (-1) ^ m := by
    have : ∀ b, s b = if s b = -1 then -1 else 1 := by
      intro b; rcases hs b with h | h <;> simp [h]
    rw [Finset.prod_congr rfl (fun b _ => this b), Finset.prod_ite, Finset.prod_const_one,
      mul_one, Finset.prod_const]
  rw [hprod]
  rw [hsum'] at hsum
  have : Even m := by
    obtain ⟨k, hk⟩ := hsum
    exact ⟨(4 - k).toNat, by omega⟩
  exact this.neg_one_pow

/-- **Every lifted action on `D16⁺` is frame-monomial**: each `S a` is an even signed
permutation of the orthonormal frame. -/
theorem liftedAction_monomial {r : ℕ} (L : LiftedAction d16G r) (a : Fin r → ZMod 2) :
    ∃ (π : Equiv.Perm (Fin 16)) (s : Fin 16 → ℤ), (∀ b, s b = 1 ∨ s b = -1) ∧
      ∏ b, s b = 1 ∧
      dBm * L.S a = (Matrix.of fun x b => if x = π b then s b else 0) * dBm :=
  d16_isometry_even_monomial (L.isometry a)

end R32
end B905.LatticeL
