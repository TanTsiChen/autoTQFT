Created [GaloisExchange.lean]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg17/GaloisExchange.lean). The requested command compiles without warnings in `instrMCPdev`. Updated `TODO.md`.

All four statements are proved exactly, in namespace `AutoTQFT`:

```lean
theorem exists_aut_ne_of_not_mem_bot
    {E : Type*} [Field E] [Algebra ℚ E]
    [FiniteDimensional ℚ E] [IsGalois ℚ E]
    (x : E) (hx : x ∉ Set.range (algebraMap ℚ E)) :
    ∃ σ : E ≃ₐ[ℚ] E, σ x ≠ x

theorem aut_root_eq_other_root
    {E : Type*} [Field E] [Algebra ℚ E]
    (N κ : ℕ) (d : E) (hd : d ^ 2 = N + κ * d)
    (σ : E ≃ₐ[ℚ] E) (hne : σ d ≠ d) :
    σ d = κ - d

theorem exists_aut_exchange_roots
    {E : Type*} [Field E] [Algebra ℚ E]
    [FiniteDimensional ℚ E] [IsGalois ℚ E]
    (N κ : ℕ) (d : E) (hd : d ^ 2 = N + κ * d)
    (hirr : d ∉ Set.range (algebraMap ℚ E)) :
    ∃ σ : E ≃ₐ[ℚ] E, σ d = κ - d ∧ σ (κ - d) = d

theorem exists_aut_exchange_roots_cyclotomic
    {E : Type*} [Field E] [Algebra ℚ E]
    (M : ℕ) [NeZero M] [IsCyclotomicExtension {M} ℚ E]
    (ζ : E) (hζ : IsPrimitiveRoot ζ M)
    (N κ : ℕ) (d : E) (hd : d ^ 2 = N + κ * d)
    (hirr : d ∉ Set.range (algebraMap ℚ E)) :
    ∃ σ : E ≃ₐ[ℚ] E, ∃ u : ℕ,
      σ d = κ - d ∧ σ (κ - d) = d ∧
      σ ζ = ζ ^ u ∧ Nat.Coprime u M
```

Compiler axiom output:

```text
'AutoTQFT.exists_aut_ne_of_not_mem_bot' depends on axioms: [propext, Classical.choice, Quot.sound]
'AutoTQFT.aut_root_eq_other_root' depends on axioms: [propext, Classical.choice, Quot.sound]
'AutoTQFT.exists_aut_exchange_roots' depends on axioms: [propext, Classical.choice, Quot.sound]
'AutoTQFT.exists_aut_exchange_roots_cyclotomic' depends on axioms: [propext, Classical.choice, Quot.sound]
```

No statement deviations or prohibited proof constructs. The cyclotomic proof uses `hζ.autToPow` directly and retains coprimality.