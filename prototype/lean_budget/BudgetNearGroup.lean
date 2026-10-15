import NearGroupMixed
import BudgetPointed

/-!
# Connecting the near-group recoupling systems to `budget_core_N_ge_five` (pointed `K`)

**Theorem** (`budget_core_pointed_of_heisenberg`). Under the hypotheses of
`budget_core_N_ge_five`, if the integral part `K` is pointed (`N_{XX}^c = 1` for `c ≠ X`), then the
realization yields a solution of the compressed rigid recoupling system
`NGHeisenbergSystem K k κ` with `k = D.k ≥ 3`, `|K| = N ≥ 5`, `κ = N k`, `N` and `k` not both odd.
Hence any proof that these systems have no solution closes the pointed case of
`budget_core_N_ge_five`. `budget_core_pointed_of_mixed` is the same reduction for the stronger
system `NGMixedSystem` (which also contains the mixed pentagon `(ρ, ρ, ρ, g)`), so its hypothesis
is weaker.

The hypothesis `H` below is the open algebraic statement; it is **not** proved here, and
`NearGroupSwap.lean` shows that the weaker system `NGRecouplingSystem` (without the rigidity
equations) does have solutions for every `k`. This file does not import `Budget.lean`, so it
does not depend on the `sorry` there.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **The pointed case of the budget core reduces to the compressed recoupling system.** -/
theorem budget_core_pointed_of_heisenberg
    (H : ∀ (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ), 3 ≤ k → 5 ≤ Fintype.card G →
      ¬ (Odd (Fintype.card G) ∧ Odd k) → NGHeisenbergSystem G k κ → False)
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
  obtain ⟨S⟩ := SphericalRealization.heisenbergSystem_nonempty h hpt hirr' D.k hκ
  exact H _ D.k _ hk (hcard ▸ hN) (hcard ▸ hpar) S

/-- **The pointed case of the budget core reduces to the mixed recoupling system** (the weakest
hypothesis of this form proved sufficient here). -/
theorem budget_core_pointed_of_mixed
    (H : ∀ (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ), 3 ≤ k → 5 ≤ Fintype.card G →
      ¬ (Odd (Fintype.card G) ∧ Odd k) → NGMixedSystem G k κ → False)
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
  obtain ⟨S⟩ := SphericalRealization.mixedSystem_nonempty h hpt hirr' D.k hκ
  exact H _ D.k _ hk (hcard ▸ hN) (hcard ▸ hpar) S

end AutoTQFT
