import GaloisCharacters

/-!
# Galois automorphisms acting on complex character tables

The values of complex characters with natural structure constants are algebraic numbers, so
the Galois group of the algebraic closure `QBar` of `ℚ` in `ℂ` acts on them.

* `exists_galois_perm_complex`: a Galois automorphism `τ` permutes the rows of an invertible
  complex matrix of characters.
* `exists_galois_swap`: if `x` is an irrational root of `t² = N + κ t`, some Galois automorphism
  sends `x` to the other root `κ - x`.
-/

namespace AutoTQFT

open Matrix Finset Polynomial

/-- The algebraic numbers inside `ℂ`. -/
noncomputable abbrev QBar : IntermediateField ℚ ℂ := algebraicClosure ℚ ℂ

theorem mem_QBar_of_isIntegral {z : ℂ} (h : IsIntegral ℤ z) : z ∈ QBar :=
  mem_algebraicClosure_iff.mpr (h.tower_top (A := ℚ)).isAlgebraic

variable {n : ℕ}

/-- **Galois permutation of a complex character table.** -/
theorem exists_galois_perm_complex (Ω : Matrix (Fin n) (Fin n) ℂ) (hΩ : Ω.det ≠ 0)
    (N : Fin n → Fin n → Fin n → ℕ) (u : Fin n)
    (hrow : ∀ k, IsCharacter (fun l l' m => (N l l' m : ℂ)) u (Ω k)) :
    (∀ k l, Ω k l ∈ QBar) ∧ ∀ τ : QBar ≃ₐ[ℚ] QBar, ∃ π : Fin n → Fin n, Function.Bijective π ∧
      ∀ k l (h1 : Ω k l ∈ QBar) (h2 : Ω (π k) l ∈ QBar), τ ⟨_, h1⟩ = ⟨_, h2⟩ := by
  have hmem : ∀ k l, Ω k l ∈ QBar := fun k l =>
    mem_QBar_of_isIntegral (isIntegral_of_isCharacter N u (Ω k) (hrow k) l)
  refine ⟨hmem, fun τ => ?_⟩
  set ΩA : Matrix (Fin n) (Fin n) QBar := Matrix.of fun k l => ⟨Ω k l, hmem k l⟩
  have hmap : ΩA.map (algebraMap QBar ℂ) = Ω := by
    ext k l; rfl
  have hdet : ΩA.det ≠ 0 := by
    intro h0
    apply hΩ
    have := RingHom.map_det (algebraMap QBar ℂ) ΩA
    rw [RingHom.mapMatrix_apply, hmap, h0, map_zero] at this
    exact this.symm
  have hrowA : ∀ k, IsCharacter (fun l l' m => (N l l' m : QBar)) u (ΩA k) := by
    intro k
    refine ⟨fun l l' => ?_, ?_⟩
    · apply Subtype.ext
      have := (hrow k).1 l l'
      simpa [ΩA] using this
    · apply Subtype.ext
      simpa [ΩA] using (hrow k).2
  obtain ⟨π, hπ, hπΩ⟩ := exists_galois_perm ΩA hdet _ u hrowA τ.toRingHom
    (fun l l' m => map_natCast _ _)
  exact ⟨π, hπ, fun k l h1 h2 => hπΩ k l⟩

/-- **The conjugate root.** If `x` is an irrational root of `t² = N + κ t`, some Galois
automorphism of `QBar` maps `x` to `κ - x`. -/
theorem exists_galois_swap (x : ℂ) (N κ : ℕ) (hx : x ^ 2 = N + κ * x)
    (hirr : x ∉ Set.range (algebraMap ℚ ℂ)) :
    ∃ (hmem : x ∈ QBar) (τ : QBar ≃ₐ[ℚ] QBar), τ ⟨x, hmem⟩ = (κ : QBar) - ⟨x, hmem⟩ := by
  set p : ℚ[X] := X ^ 2 - C (κ : ℚ) * X - C (N : ℚ) with hp
  have hint : IsIntegral ℤ x := by
    refine ⟨X ^ 2 - Polynomial.C (κ : ℤ) * X - Polynomial.C (N : ℤ), ?_, ?_⟩
    · monicity!
    · simp [Polynomial.eval₂_sub, Polynomial.eval₂_mul, hx]
  have hmem : x ∈ QBar := mem_QBar_of_isIntegral hint
  refine ⟨hmem, ?_⟩
  set xA : QBar := ⟨x, hmem⟩
  have hxA : xA ^ 2 = N + κ * xA := Subtype.ext (by simpa using hx)
  have hdeg : p.natDegree = 2 := by rw [hp]; compute_degree!
  have hmonic : p.Monic := by
    rw [hp]; monicity!
  have hnoroot : ∀ q : ℚ, ¬ p.IsRoot q := by
    intro q hq
    simp only [hp, Polynomial.IsRoot, Polynomial.eval_sub, Polynomial.eval_pow,
      Polynomial.eval_X, Polynomial.eval_mul, Polynomial.eval_C] at hq
    have hprod : ((q : ℂ) - x) * ((q : ℂ) - (κ - x)) = 0 := by
      have hq' : ((q ^ 2 - κ * q - N : ℚ) : ℂ) = 0 := by rw [hq]; simp
      push_cast at hq'
      linear_combination hq' - hx
    rcases mul_eq_zero.mp hprod with h0 | h0
    · exact hirr ⟨q, by simp [eq_ratCast]; linear_combination h0⟩
    · exact hirr ⟨κ - q, by simp [eq_ratCast]; linear_combination -h0⟩
  have hirrp : Irreducible p :=
    Polynomial.irreducible_of_degree_le_three_of_not_isRoot (by rw [hdeg]; simp) hnoroot
  have hroot1 : Polynomial.aeval xA p = 0 := by
    simp only [hp, map_sub, map_mul, Polynomial.aeval_X_pow, Polynomial.aeval_C,
      Polynomial.aeval_X, eq_ratCast, Rat.cast_natCast]
    rw [hxA]; ring
  have hroot2 : Polynomial.aeval ((κ : QBar) - xA) p = 0 := by
    simp only [hp, map_sub, map_mul, Polynomial.aeval_X_pow, Polynomial.aeval_C,
      Polynomial.aeval_X, eq_ratCast, Rat.cast_natCast]
    linear_combination hxA
  have h1 := minpoly.eq_of_irreducible_of_monic hirrp hroot1 hmonic
  have h2 := minpoly.eq_of_irreducible_of_monic hirrp hroot2 hmonic
  obtain ⟨τ, hτ⟩ := (Normal.minpoly_eq_iff_mem_orbit QBar).mp (h2.symm.trans h1)
  exact ⟨τ, hτ⟩

end AutoTQFT
