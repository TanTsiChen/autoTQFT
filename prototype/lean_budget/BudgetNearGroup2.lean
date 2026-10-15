import NearGroupDimension
import BudgetPointed

/-!
# The pointed budget core reduces to `NGDimSystem`

**Theorem** (`budget_core_pointed_of_dim`).  Under the hypotheses of `budget_core_N_ge_five`, if
the integral part `K` is pointed, the realization yields a solution of `NGDimSystem K k κ`
(all four one-group-input mixed pentagons, the rigidity relation `P_{1,1} P'_{1,1} = d⁻²` and
`d² = |G| + κ d` with `d` irrational) with `k ≥ 3`, `|K| ≥ 5`, `N`, `k` not both odd.  So the
hypothesis `H` below, the emptiness of these systems, suffices for the pointed case.  It is the
weakest hypothesis of this form proved sufficient so far; it is **open**.  This file does not
import `Budget.lean`.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **The pointed case of the budget core reduces to `NGDimSystem`.** -/
theorem budget_core_pointed_of_dim
    (H : ∀ (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ), 3 ≤ k → 5 ≤ Fintype.card G →
      ¬ (Odd (Fintype.card G) ∧ Odd k) → NGDimSystem G k κ → False)
    (E : SphericalRealization R) (X : ι) (h : R.IsRankOneExtension X)
    (D : CentreDataEven E X) (hk : 3 ≤ D.k)
    (hN : 5 ≤ R.rankOneN X) (hpar : ¬ (Odd (R.rankOneN X) ∧ Odd D.k))
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) : False := by
  have hirr' := E.dimS_not_rational_of_kappa_eq h D.k D.hk (by omega) (by omega)
  have hcard : R.rankOneN X = Fintype.card {c : ι // c ≠ X} := by
    rw [FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt, Fintype.card_subtype,
      Finset.filter_ne']
  have hκ : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * D.k := by
    rw [D.hk, hcard]
  obtain ⟨S⟩ := SphericalRealization.dimSystem_nonempty h hpt hirr' D.k hκ
  exact H _ D.k _ hk (hcard ▸ hN) (hcard ▸ hpar) S

end AutoTQFT
