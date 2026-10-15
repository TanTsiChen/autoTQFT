import Mathlib

/-!
# Determinants of block-scalar operators

If `V` splits as `⨁ⱼ Vⱼ` through maps `Pⱼ : V → Vⱼ`, `Qⱼ : Vⱼ → V`, an operator acting on the
`j`-th block by the scalar `λⱼ` has determinant `∏ⱼ λⱼ ^ dim Vⱼ`.
-/

open Module

namespace DetBlock

variable {V : Type*} [AddCommGroup V] [Module ℂ V] {J : Type*} [Fintype J] [DecidableEq J]
  {Vj : J → Type*} [∀ j, AddCommGroup (Vj j)] [∀ j, Module ℂ (Vj j)]
  [∀ j, FiniteDimensional ℂ (Vj j)]

/-- The splitting as a linear equivalence. -/
def splitEquiv (P : ∀ j, V →ₗ[ℂ] Vj j) (Q : ∀ j, Vj j →ₗ[ℂ] V)
    (hPQ : ∀ j x, P j (Q j x) = x) (hPQ0 : ∀ j k, j ≠ k → ∀ x, P j (Q k x) = 0)
    (htot : ∀ v, ∑ j, Q j (P j v) = v) : V ≃ₗ[ℂ] (∀ j, Vj j) where
  toFun v j := P j v
  invFun x := ∑ j, Q j (x j)
  map_add' v w := by funext j; simp
  map_smul' c v := by funext j; simp
  left_inv v := htot v
  right_inv x := by
    funext j
    simp only [map_sum]
    rw [Finset.sum_eq_single j]
    · exact hPQ j (x j)
    · intro k _ hk
      exact hPQ0 j k (Ne.symm hk) (x k)
    · simp

omit [DecidableEq J] in
theorem finrank_eq_sum (P : ∀ j, V →ₗ[ℂ] Vj j) (Q : ∀ j, Vj j →ₗ[ℂ] V)
    (hPQ : ∀ j x, P j (Q j x) = x) (hPQ0 : ∀ j k, j ≠ k → ∀ x, P j (Q k x) = 0)
    (htot : ∀ v, ∑ j, Q j (P j v) = v) : finrank ℂ V = ∑ j, finrank ℂ (Vj j) := by
  rw [(splitEquiv P Q hPQ hPQ0 htot).finrank_eq, Module.finrank_pi_fintype]

theorem det_eq_prod (P : ∀ j, V →ₗ[ℂ] Vj j) (Q : ∀ j, Vj j →ₗ[ℂ] V)
    (hPQ : ∀ j x, P j (Q j x) = x) (hPQ0 : ∀ j k, j ≠ k → ∀ x, P j (Q k x) = 0)
    (htot : ∀ v, ∑ j, Q j (P j v) = v) (lam : J → ℂ) (L : V →ₗ[ℂ] V)
    (hL : ∀ v, L v = ∑ j, lam j • Q j (P j v)) :
    LinearMap.det L = ∏ j, lam j ^ finrank ℂ (Vj j) := by
  set e := splitEquiv P Q hPQ hPQ0 htot
  let bj : ∀ j, Basis (Fin (finrank ℂ (Vj j))) ℂ (Vj j) := fun j => Module.finBasis ℂ (Vj j)
  let B : Basis (Σ j, Fin (finrank ℂ (Vj j))) ℂ V := (Pi.basis bj).map e.symm
  have hLB : ∀ y, L (B y) = lam y.1 • B y := by
    intro y
    rw [hL]
    have hB : B y = Q y.1 (bj y.1 y.2) := by
      simp only [B, Basis.map_apply, Pi.basis_apply]
      change ∑ j, Q j (Pi.single (M := Vj) y.1 (bj y.1 y.2) j) = _
      rw [Finset.sum_eq_single y.1]
      · simp
      · intro k _ hk
        simp [Pi.single_eq_of_ne hk]
      · simp
    rw [hB, Finset.sum_eq_single y.1]
    · rw [hPQ]
    · intro k _ hk
      rw [hPQ0 k y.1 hk, map_zero, smul_zero]
    · simp
  have hM : LinearMap.toMatrix B B L = Matrix.diagonal (fun y => lam y.1) := by
    ext x y
    rw [LinearMap.toMatrix_apply, hLB, map_smul, B.repr_self, Finsupp.smul_apply,
      Matrix.diagonal_apply]
    by_cases h : x = y
    · subst h; simp
    · simp [h]
  rw [← LinearMap.det_toMatrix B, hM, Matrix.det_diagonal, Fintype.prod_sigma]
  simp

end DetBlock
