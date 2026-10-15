import FSOrderPow

/-!
# Frobenius–Schur indicators are sums of roots of unity

Since `(E_V^{(n+1)})^{n+1} = id` (`fsEnd_iterate_eq_id`), the indicator
`ν_{n+1}(V) = Tr E_V^{(n+1)}` is the sum (with multiplicity) of the roots of the characteristic
polynomial, each of which is an `(n+1)`-th root of unity.
-/

namespace AutoTQFT

open CategoryTheory

/-- The trace of a finite-order endomorphism of a finite-dimensional complex space is a sum of
roots of unity of that order. -/
theorem trace_eq_sum_roots_of_pow_eq_one {V : Type*} [AddCommGroup V] [Module ℂ V]
    [FiniteDimensional ℂ V] (f : Module.End ℂ V) (m : ℕ) (hf : f ^ m = 1) :
    ∃ S : Multiset ℂ, (∀ z ∈ S, z ^ m = 1) ∧ LinearMap.trace ℂ V f = S.sum := by
  refine ⟨f.charpoly.roots, ?_, ?_⟩
  · intro z hz
    have hroot : f.charpoly.IsRoot z := (Polynomial.mem_roots'.mp hz).2
    have hev := (Module.End.hasEigenvalue_iff_isRoot_charpoly f z).mpr hroot
    obtain ⟨v, hv⟩ := hev.exists_hasEigenvector
    have hpow : ∀ k : ℕ, (f ^ k) v = z ^ k • v := by
      intro k
      induction k with
      | zero => simp
      | succ k ih =>
        rw [pow_succ', Module.End.mul_apply, ih, map_smul, hv.apply_eq_smul, smul_smul, pow_succ]
    have h1 := hpow m
    rw [hf, Module.End.one_apply] at h1
    have h2 : (z ^ m - 1) • v = 0 := by rw [sub_smul, ← h1, one_smul, sub_self]
    rcases smul_eq_zero.mp h2 with h | h
    · exact sub_eq_zero.mp h
    · exact absurd h hv.2
  · exact Module.End.trace_eq_sum_roots_charpoly_of_splits (IsAlgClosed.splits _)

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

theorem fsEndLinear_pow (V : E.C) (n : ℕ) : E.fsEndLinear V n ^ (n + 1) = 1 := by
  ext x
  rw [Module.End.one_apply, Module.End.pow_apply]
  exact fsEnd_iterate_eq_id V n x

/-- **Indicators are sums of roots of unity**: `ν_{n+1}(i)` is a sum of `(n+1)`-th roots of
unity (Ng–Schauenburg, *Higher Frobenius–Schur indicators for pivotal categories*, Thm 5.1). -/
theorem fsInd_eq_sum_roots (n : ℕ) (i : ι) :
    ∃ S : Multiset ℂ, (∀ z ∈ S, z ^ (n + 1) = 1) ∧ E.fsInd (n + 1) i = S.sum :=
  trace_eq_sum_roots_of_pow_eq_one _ _ (E.fsEndLinear_pow (E.S i) n)

end SphericalRealization

end AutoTQFT
