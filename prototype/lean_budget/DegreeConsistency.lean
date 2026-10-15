import RankOneAbsorption

/-!
# The coend degree conditions are always satisfiable

`coend_degree_matching` (in `CoendDegrees.lean`) shows that for every spherical realization of a
rank-one extension with irrational `d` the coend algebra `𝒜` is `∏_j M_{n_j}(ℂ)` with
(i) a bijection `σ : K ≃ blocks` with `n_{σ(c)} = d_c = N_{XX}^c`, and (ii) multiplicities
`b_j` of `T = Hom(X, X ⊗ X)` with `∑_j n_j b_j = κ` and `N b_j = κ n_j`.

**Theorem** (`degree_conditions_satisfiable`). For *every* rank-one extension with `κ = N k`,
conditions (i) and (ii) have a solution: take the blocks indexed by `K` itself, `n_c = d_c` and
`b_c = k d_c`. Hence these numerical conditions alone cannot exclude any integral part `K`
(in particular none of `Rep(S₃)`, `Rep(D₄)`, `Rep(Q₈)`, `Rep(A₄)`, `Rep(Dic₃)`); an exclusion has
to use the algebra structure of `𝒜` (e.g. commutativity, `budget_core_of_coend_comm`) or a
genuine mismatch of degree multisets (`false_of_coend_degree_mismatch`), neither of which is
determined by the fusion rules of `K`.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι]

/-- **The coend degree conditions are satisfiable for every rank-one extension.** -/
theorem degree_conditions_satisfiable (R : FusionRingData ι) (X : ι) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) :
    ∃ (m : ℕ) (n : Fin m → ℕ),
      (∃ σ : {c : ι // c ≠ X} ≃ Fin m, ∀ c, n (σ c) = R.N X X c.1) ∧
      ∃ b : Fin m → ℕ, (∑ j, n j * b j = R.rankOneKappa X) ∧
        ∀ j, R.rankOneN X * b j = R.rankOneKappa X * n j := by
  classical
  let σ := Fintype.equivFin {c : ι // c ≠ X}
  refine ⟨Fintype.card {c : ι // c ≠ X}, fun j => R.N X X (σ.symm j).1, ⟨σ, fun c => by simp⟩,
    fun j => k * R.N X X (σ.symm j).1, ?_, fun j => by rw [hk]; ring⟩
  have hsum : ∑ j, R.N X X (σ.symm j).1 * (k * R.N X X (σ.symm j).1) =
      k * ∑ c : {c : ι // c ≠ X}, R.N X X c.1 ^ 2 := by
    rw [Finset.mul_sum]
    exact Fintype.sum_equiv σ.symm _ _ (fun j => by ring)
  rw [hsum, hk, FusionRingData.rankOneN, mul_comm]
  congr 1
  exact (Finset.sum_subtype (univ.erase X) (p := fun c => c ≠ X) (by simp)
    (fun c => R.N X X c ^ 2)).symm

end AutoTQFT
