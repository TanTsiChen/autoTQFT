Created [EvenBridge.lean]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg18/EvenBridge.lean) and completed [TODO.md]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg18/TODO.md). Compilation succeeded in `instrMCPdev` using the prescribed command.

All declarations are in `AutoTQFT`:

- `CentreDataEven (E : SphericalRealization R) (X : ι)` extends `CentreData E X` with exactly the requested fields and source docstrings.
- `CentreDataEven.a D z := ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.mult z c`.
- `CentreDataEven.b D z := (D.mult z X : ℂ)`.
- `CentreDataEven.t D j := ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν j c`.
- `CentreDataEven.w D z := (D.b z - (D.k : ℂ) * D.a z / 2) ^ 2`.

The three theorem statements, with the requested shared implicit parameters, are:

```lean
theorem CentreDataEven.moments (D : CentreDataEven E X)
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∃ u : ℕ, Nat.Coprime u D.M ∧ ∀ j : ℕ,
      (∑ z ∈ (Finset.univ.erase D.z₁).erase D.zV,
        D.w z * D.θ z ^ (u * j)) =
        (2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
          (D.ν (u * j) X - (D.k : ℂ) * D.t (u * j) / 2) -
            (D.k : ℂ) ^ 2 / 2

theorem CentreDataEven.mass (D : CentreDataEven E X)
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (∑ z ∈ (Finset.univ.erase D.z₁).erase D.zV, D.w z) =
      2 * (R.rankOneN X : ℂ) +
        ((R.rankOneN X : ℂ) ^ 2 - 1) * (D.k : ℂ) ^ 2 / 2

theorem CentreDataEven.moments_at (D : CentreDataEven E X)
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∀ m : ℕ,
      (∑ z ∈ (Finset.univ.erase D.z₁).erase D.zV,
        D.w z * D.θ z ^ m) =
        (2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
          (D.ν m X - (D.k : ℂ) * D.t m / 2) -
            (D.k : ℂ) ^ 2 / 2
```

Each of these eight declarations prints exactly:

```text
[propext, Classical.choice, Quot.sound]
```

No statement deviations or forbidden proof placeholders. The mass proof uses `moments` at index zero and the dimension quadratic.