import Mathlib.RingTheory.SimpleModule.Basic
import Mathlib.RingTheory.SimpleModule.IsAlgClosed
import Mathlib.Data.Matrix.Basic
import Mathlib.Analysis.Complex.Polynomial.Basic

/-!
# Stable two-sided ideals and characters of semisimple algebras

* `stable_ideal_trivial` : in a semisimple ring with a group action whose invariants are scalars,
  a stable two-sided ideal is `0` or contains `1`;
* `exists_character_of_finrank_six` : a semisimple `ℂ`-algebra of dimension `6` has a character
  (`6` is not a sum of squares of integers `≥ 2`).
-/

noncomputable section

namespace AutoTQFT

/-- In a semisimple ring, a left ideal `J` with `J · J = 0` is zero. -/
theorem left_ideal_sq_zero {R : Type*} [Ring R] [IsSemisimpleRing R] (y : R)
    (hy : ∀ r r' : R, (r * y) * (r' * y) = 0) : y = 0 := by
  obtain ⟨j, hj, hJ⟩ := IsSemisimpleRing.ideal_eq_span_idempotent (Ideal.span {y})
  have hjmem : j ∈ Ideal.span {y} := by rw [hJ]; exact Ideal.subset_span rfl
  obtain ⟨r, rfl⟩ := Ideal.mem_span_singleton'.1 hjmem
  have hj0 : r * y = 0 := by
    have := hj.eq
    rw [hy r r] at this
    exact this.symm
  have : y ∈ Ideal.span {r * y} := by rw [← hJ]; exact Ideal.subset_span rfl
  rw [hj0, Ideal.span_singleton_eq_bot.2 rfl] at this
  exact (Submodule.mem_bot R).1 this

/-- **Stable two-sided ideals are trivial.** Let `R` be semisimple, `σ h` multiplicative maps
with `σ h ∘ σ h⁻¹ = id` whose common fixed points are scalars, and `I` a two-sided ideal stable
under every `σ h`.  Then `I = 0` or `1 ∈ I`. -/
theorem stable_ideal_trivial {R : Type*} [Ring R] [Algebra ℂ R] [IsSemisimpleRing R]
    {G : Type*} [Group G] (σ : G → R → R) (hσmul : ∀ h x y, σ h (x * y) = σ h x * σ h y)
    (hσinv : ∀ h x, σ h (σ h⁻¹ x) = x)
    (hfix : ∀ r : R, (∀ h, σ h r = r) → ∃ z : ℂ, r = algebraMap ℂ R z)
    (I : Ideal R) (hright : ∀ x ∈ I, ∀ b : R, x * b ∈ I) (hstab : ∀ h, ∀ x ∈ I, σ h x ∈ I) :
    (∀ x ∈ I, x = 0) ∨ (1 : R) ∈ I := by
  obtain ⟨e, he, hI⟩ := IsSemisimpleRing.ideal_eq_span_idempotent I
  have hmem : ∀ x, x ∈ I ↔ ∃ a, a * e = x := by
    intro x; rw [hI]; exact Ideal.mem_span_singleton'
  have heI : e ∈ I := (hmem e).2 ⟨1, one_mul e⟩
  -- (i) right absorption
  have hxe : ∀ x ∈ I, x * e = x := by
    intro x hx
    obtain ⟨a, rfl⟩ := (hmem x).1 hx
    rw [mul_assoc, he.eq]
  -- (ii) `e b e = e b`
  have hebe : ∀ b, e * b * e = e * b := fun b => hxe _ (hright e heI b)
  -- (iii) `e x = x` for `x ∈ I`
  have hex : ∀ x ∈ I, e * x = x := by
    intro x hx
    set y := x - e * x
    have hyI : y ∈ I := I.sub_mem hx (I.mul_mem_left e hx)
    have hey : e * y = 0 := by
      simp only [y, mul_sub, ← mul_assoc, he.eq, sub_self]
    have hy0 : y = 0 := by
      refine left_ideal_sq_zero y (fun r r' => ?_)
      have h1 : e * r' * y = 0 := by rw [← hebe r', mul_assoc, hey, mul_zero]
      calc r * y * (r' * y) = r * ((y * e) * r' * y) := by rw [hxe y hyI]; noncomm_ring
        _ = r * y * (e * r' * y) := by noncomm_ring
        _ = 0 := by rw [h1, mul_zero]
    exact (sub_eq_zero.1 hy0).symm
  -- (iv) `e` is central
  have hcen : ∀ b, b * e = e * b := by
    intro b
    have := hex (b * e) (I.mul_mem_left b heI)
    rw [← this, ← mul_assoc, hebe]
  -- (v) `e` is invariant
  have hfixe : ∀ h, σ h e = e := by
    intro h
    have h1 : σ h e * e = σ h e := hxe _ (hstab h e heI)
    have h2 : σ h⁻¹ e * e = σ h⁻¹ e := hxe _ (hstab h⁻¹ e heI)
    have h3 : e * σ h e = e := by
      have := congrArg (σ h) h2
      rwa [hσmul, hσinv] at this
    rw [← h1, hcen, h3]
  rcases subsingleton_or_nontrivial R with hR | hR
  · left; intro x _; exact Subsingleton.elim _ _
  obtain ⟨z, hz⟩ := hfix e hfixe
  have hz2 : z * z = z := by
    have := he.eq
    rw [hz, ← map_mul] at this
    exact (algebraMap ℂ R).injective this
  have hz01 : z = 0 ∨ z = 1 := by
    have : z * (z - 1) = 0 := by rw [mul_sub, hz2, mul_one, sub_self]
    rcases mul_eq_zero.1 this with h | h
    · exact Or.inl h
    · exact Or.inr (sub_eq_zero.1 h)
  rcases hz01 with h0 | h1
  · left
    intro x hx
    rw [← hex x hx, hz, h0, map_zero, zero_mul]
  · right
    rw [← map_one (algebraMap ℂ R), ← h1, ← hz]
    exact heI

/-- Characters of `1 × 1` matrix algebras. -/
def matOneChar : Matrix (Fin 1) (Fin 1) ℂ →ₐ[ℂ] ℂ where
  toFun M := M 0 0
  map_one' := by simp
  map_mul' M N := by simp [Matrix.mul_apply]
  map_zero' := rfl
  map_add' _ _ := rfl
  commutes' c := by simp [Matrix.algebraMap_matrix_apply]

/-- **A semisimple algebra of dimension `6` has a character.** -/
theorem exists_character_of_finrank_six {R : Type*} [Ring R] [Algebra ℂ R]
    [FiniteDimensional ℂ R] [IsSemisimpleRing R] (h6 : Module.finrank ℂ R = 6) :
    Nonempty (R →ₐ[ℂ] ℂ) := by
  obtain ⟨n, d, hd, ⟨φ⟩⟩ := IsSemisimpleRing.exists_algEquiv_pi_matrix_of_isAlgClosed ℂ R
  have hsum : ∑ i, d i ^ 2 = 6 := by
    rw [← h6, φ.toLinearEquiv.finrank_eq, Module.finrank_pi_fintype]
    simp [Module.finrank_matrix, sq]
  by_cases h1 : ∃ i, d i = 1
  · obtain ⟨i, hi⟩ := h1
    have e : Matrix (Fin (d i)) (Fin (d i)) ℂ ≃ₐ[ℂ] Matrix (Fin 1) (Fin 1) ℂ :=
      AlgEquiv.mapMatrix (AlgEquiv.refl) |>.trans (Matrix.reindexAlgEquiv ℂ ℂ (finCongr hi))
    exact ⟨matOneChar.comp (e.toAlgHom.comp ((Pi.evalAlgHom ℂ _ i).comp φ.toAlgHom))⟩
  · push Not at h1
    exfalso
    have h2 : ∀ i, 2 ≤ d i := fun i => by
      have := (hd i).out; have := h1 i; omega
    rcases Nat.lt_or_ge n 2 with hn | hn
    · interval_cases n
      · simp at hsum
      · simp only [Fin.sum_univ_one] at hsum
        have := h2 0
        have h3 : d 0 ≤ 2 := by nlinarith
        have : d 0 = 2 := by omega
        rw [this] at hsum; norm_num at hsum
    · have : d ⟨0, by omega⟩ ^ 2 + d ⟨1, by omega⟩ ^ 2 ≤ ∑ i, d i ^ 2 := by
        rw [← Finset.sum_pair (f := fun i => d i ^ 2)
          (show (⟨0, by omega⟩ : Fin n) ≠ ⟨1, by omega⟩ from by simp [Fin.ext_iff])]
        exact Finset.sum_le_sum_of_subset (Finset.subset_univ _)
      have := h2 ⟨0, by omega⟩
      have := h2 ⟨1, by omega⟩
      nlinarith

end AutoTQFT
