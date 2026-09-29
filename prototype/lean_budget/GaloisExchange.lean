import Mathlib

/-!
# Galois exchange of the roots of the dimension quadratic

In a finite Galois extension of `ℚ`, an element outside the range of the
algebra map is moved by an automorphism, because the full Galois group's fixed
field is the bottom intermediate field. If `d ^ 2 = N + κ * d`, any automorphism
moving `d` exchanges `d` and `κ - d`.

For a cyclotomic extension, `IsPrimitiveRoot.autToPow` supplies the exponent of
the same automorphism on the specified primitive root. Its value is a unit of
`ZMod M`, so the natural exponent is coprime to `M`.
-/

namespace AutoTQFT

/-- An element outside the rational subfield is moved by a Galois automorphism. -/
theorem exists_aut_ne_of_not_mem_bot {E : Type*} [Field E] [Algebra ℚ E]
    [FiniteDimensional ℚ E] [IsGalois ℚ E]
    (x : E) (hx : x ∉ Set.range (algebraMap ℚ E)) :
    ∃ σ : E ≃ₐ[ℚ] E, σ x ≠ x := by
  classical
  by_contra h
  have hfixed : x ∈ IntermediateField.fixedField (⊤ : Subgroup (E ≃ₐ[ℚ] E)) := by
    rw [IntermediateField.mem_fixedField_iff]
    intro σ _
    by_contra hne
    exact h ⟨σ, hne⟩
  apply hx
  apply IntermediateField.mem_bot.mp
  simpa only [IsGalois.fixedField_top] using hfixed

/-- An automorphism moving a root of the dimension quadratic sends it to the other root. -/
theorem aut_root_eq_other_root {E : Type*} [Field E] [Algebra ℚ E]
    (N κ : ℕ) (d : E) (hd : d ^ 2 = N + κ * d)
    (σ : E ≃ₐ[ℚ] E) (hne : σ d ≠ d) : σ d = κ - d := by
  have hσ : (σ d) ^ 2 = (N : E) + (κ : E) * σ d := by
    simpa only [map_pow, map_add, map_mul, map_natCast] using congrArg σ hd
  have hprod : (σ d - d) * (σ d + d - (κ : E)) = 0 := by
    linear_combination hσ - hd
  have hsum := (mul_eq_zero.mp hprod).resolve_left (sub_ne_zero.mpr hne)
  exact (eq_sub_iff_add_eq).mpr (sub_eq_zero.mp hsum)

/-- A nonrational root of the dimension quadratic is exchanged with its other root. -/
theorem exists_aut_exchange_roots {E : Type*} [Field E] [Algebra ℚ E]
    [FiniteDimensional ℚ E] [IsGalois ℚ E]
    (N κ : ℕ) (d : E) (hd : d ^ 2 = N + κ * d)
    (hirr : d ∉ Set.range (algebraMap ℚ E)) :
    ∃ σ : E ≃ₐ[ℚ] E, σ d = κ - d ∧ σ (κ - d) = d := by
  obtain ⟨σ, hne⟩ := exists_aut_ne_of_not_mem_bot d hirr
  have hexchange := aut_root_eq_other_root N κ d hd σ hne
  refine ⟨σ, hexchange, ?_⟩
  rw [map_sub, map_natCast, hexchange, sub_sub_cancel]

/-- In a cyclotomic extension, the exchanging automorphism acts on the given primitive
root by an exponent coprime to the cyclotomic modulus. -/
theorem exists_aut_exchange_roots_cyclotomic {E : Type*} [Field E] [Algebra ℚ E]
    (M : ℕ) [NeZero M] [IsCyclotomicExtension {M} ℚ E]
    (ζ : E) (hζ : IsPrimitiveRoot ζ M)
    (N κ : ℕ) (d : E) (hd : d ^ 2 = N + κ * d)
    (hirr : d ∉ Set.range (algebraMap ℚ E)) :
    ∃ σ : E ≃ₐ[ℚ] E, ∃ u : ℕ,
      σ d = κ - d ∧ σ (κ - d) = d ∧ σ ζ = ζ ^ u ∧ Nat.Coprime u M := by
  let : FiniteDimensional ℚ E := IsCyclotomicExtension.finiteDimensional {M} ℚ E
  let : IsGalois ℚ E := IsCyclotomicExtension.isGalois {M} ℚ E
  obtain ⟨σ, hσd, hσother⟩ := exists_aut_exchange_roots N κ d hd hirr
  refine ⟨σ, (hζ.autToPow ℚ σ : ZMod M).val, hσd, hσother, ?_, ?_⟩
  · exact (hζ.autToPow_spec ℚ σ).symm
  · exact ZMod.val_coe_unit_coprime (hζ.autToPow ℚ σ)

end AutoTQFT

#print axioms AutoTQFT.exists_aut_ne_of_not_mem_bot
#print axioms AutoTQFT.aut_root_eq_other_root
#print axioms AutoTQFT.exists_aut_exchange_roots
#print axioms AutoTQFT.exists_aut_exchange_roots_cyclotomic
