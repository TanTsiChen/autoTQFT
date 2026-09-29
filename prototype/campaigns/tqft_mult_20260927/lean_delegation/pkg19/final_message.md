Created [MomentDuality.lean]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg19/MomentDuality.lean) and updated [TODO.md]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg19/TODO.md).

The prescribed compilation succeeded in `instrMCPdev` without errors or warnings. **All ten declarations printed exactly `[propext, Classical.choice, Quot.sound]`.** No deviations: the full bound `|t| ≤ N` is proved.

All declarations are in `AutoTQFT.CentreDataEven`, with the requested section variables and `(D : CentreDataEven E X)`. Their exact definitions and theorem signatures follow; theorem proofs are omitted here.

```lean
noncomputable def wq (z : D.Z) : ℚ :=
  (((2 * (D.mult z X : ℤ) -
    (D.k : ℤ) * ∑ c ∈ univ.erase X,
      (R.N X X c : ℤ) * D.mult z c : ℤ) : ℚ) ^ 2) / 4

theorem wq_nonneg (z : D.Z) : 0 ≤ D.wq z

theorem coe_wq (z : D.Z) : (D.wq z : ℂ) = D.w z

theorem mem_θ_pow (z : D.Z) (m : ℕ) :
    D.θ z ^ m ∈ IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)

noncomputable def P (m : ℕ) :
    IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) :=
  ∑ z ∈ (univ.erase D.z₁).erase D.zV,
    D.wq z • (⟨D.θ z ^ m, D.mem_θ_pow z m⟩ :
      IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))

theorem P_eq_sum (m : ℕ) :
    D.P m = ∑ z ∈ (univ.erase D.z₁).erase D.zV,
      D.wq z • (⟨D.θ z ^ m, D.mem_θ_pow z m⟩ :
        IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))

theorem coe_P (m : ℕ) :
    (D.P m : ℂ) =
      ∑ z ∈ (univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ m

theorem weak_duality
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (Λ₁ Λ₂ : (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ)
    (hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1) :
    Λ₁ (D.P 1) + Λ₂ (D.P 2) ≤
      2 * (R.rankOneN X : ℚ) +
        ((R.rankOneN X : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2 / 2

theorem coe_P_one
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (D.P 1 : ℂ) =
      -((D.k : ℂ) / 2) *
        (2 * E.dimS X - (R.rankOneKappa X : ℂ) + D.k)

theorem exists_branch
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧
      ∃ t : ℤ, |t| ≤ (R.rankOneN X : ℤ) ∧
        (D.P 2 : ℂ) =
          (2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
            ((ν : ℂ) - (D.k : ℂ) * (t : ℂ) / 2) -
              (D.k : ℂ) ^ 2 / 2
```