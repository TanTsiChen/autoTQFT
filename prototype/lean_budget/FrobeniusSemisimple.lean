import Mathlib

/-!
# Semisimplicity from a nondegenerate trace, and Wedderburn coordinates

Pure algebra used for the coend algebra of a rank-one extension (`CoendSemisimple.lean`).

* `isSemisimpleRing_of_trace` : a finite-dimensional `ℂ`-algebra `A` with a symmetric,
  nondegenerate linear form `t` such that the regular trace `a ↦ Tr(b ↦ b a)` is a nonzero
  multiple of `t` is semisimple (the Jacobson radical consists of nilpotent elements, on which the
  regular trace vanishes).
* `exists_wedderburn_idempotents` : a finite-dimensional semisimple `ℂ`-algebra
  `A ≃ ∏_j M_{n_j}(ℂ)` has idempotents `e_j` (a rank-one matrix unit in block `j`) with
  `Tr(b ↦ b e_j | A) = n_j`, and for every finite-dimensional representation `ρ` of `A`,
  `Tr ρ(e_j)` is the natural number `[V : S_j]` and `dim V = ∑_j n_j [V : S_j]`.
-/

namespace AutoTQFT

namespace FrobeniusAlg

open Module

section Semisimple

variable {A : Type*} [Ring A] [Algebra ℂ A] [FiniteDimensional ℂ A]

theorem isNilpotent_of_mem_jacobson [IsArtinianRing A] {x : A} (hx : x ∈ Ring.jacobson A) :
    IsNilpotent x := by
  obtain ⟨n, hn⟩ := (IsSemiprimaryRing.isNilpotent : IsNilpotent (Ring.jacobson A))
  refine ⟨n, ?_⟩
  have := Submodule.pow_mem_pow (Ring.jacobson A) hx n
  rw [hn] at this
  exact this

theorem trace_mulRight_eq_zero_of_isNilpotent {x : A} (hx : IsNilpotent x) :
    LinearMap.trace ℂ A (LinearMap.mulRight ℂ x) = 0 := by
  obtain ⟨n, hn⟩ := hx
  have : IsNilpotent (LinearMap.mulRight ℂ x) := ⟨n, by rw [LinearMap.pow_mulRight, hn]; simp⟩
  exact (LinearMap.isNilpotent_trace_of_isNilpotent this).eq_zero

/-- **Semisimplicity from a nondegenerate trace proportional to the regular trace.** -/
theorem isSemisimpleRing_of_trace (t : A →ₗ[ℂ] ℂ) (hsym : ∀ a b, t (a * b) = t (b * a))
    (hnd : ∀ a, (∀ b, t (a * b) = 0) → a = 0) (c : ℂ) (hc : c ≠ 0)
    (hχ : ∀ a, LinearMap.trace ℂ A (LinearMap.mulRight ℂ a) = c * t a) :
    IsSemisimpleRing A := by
  have : IsArtinianRing A := IsArtinianRing.of_finite ℂ A
  rw [IsArtinianRing.isSemisimpleRing_iff_jacobson, eq_bot_iff]
  intro x hx
  rw [Submodule.mem_bot]
  apply hnd
  intro b
  have hbx : b * x ∈ Ring.jacobson A := (Ring.jacobson A).smul_mem b hx
  have h0 := trace_mulRight_eq_zero_of_isNilpotent (isNilpotent_of_mem_jacobson hbx)
  rw [hχ] at h0
  rw [hsym]
  exact (mul_eq_zero.mp h0).resolve_left hc

end Semisimple

/-! ### Matrix units of a product of matrix algebras -/

section MatPi

variable {m : ℕ} (n : Fin m → ℕ)

/-- `∏_j M_{n_j}(ℂ)`. -/
abbrev MatPi := Π j, Matrix (Fin (n j)) (Fin (n j)) ℂ

/-- The matrix unit `E^{(j)}_{rs}`. -/
def munit (j : Fin m) (r s : Fin (n j)) : MatPi n := Pi.single j (Matrix.single r s 1)

variable {n}

theorem munit_mul_same (j : Fin m) (r s t : Fin (n j)) :
    munit n j r s * munit n j s t = munit n j r t := by
  simp only [munit, ← Pi.single_mul, Matrix.single_mul_single_same, mul_one]

theorem sum_munit_diag : ∑ j, ∑ r, munit n j r r = 1 := by
  funext i
  simp only [munit, Finset.sum_apply, Pi.one_apply]
  rw [Finset.sum_eq_single i]
  · simp only [Pi.single_eq_same]
    ext a b
    simp only [Matrix.sum_apply, Matrix.single_apply, Matrix.one_apply]
    by_cases hab : a = b
    · subst hab; simp
    · simp [hab]
  · intro j _ hj
    exact Finset.sum_eq_zero fun r _ => by simp [Pi.single_apply, Ne.symm hj]
  · simp

/-- A finite frame computes the trace. -/
theorem trace_eq_sum_frame' {M : Type*} [AddCommGroup M] [Module ℂ M] [FiniteDimensional ℂ M]
    {J : Type*} [Fintype J] (b : J → M) (β : J → M →ₗ[ℂ] ℂ)
    (hb : ∀ x, ∑ j, β j x • b j = x) (L : M →ₗ[ℂ] M) :
    LinearMap.trace ℂ M L = ∑ j, β j (L (b j)) := by
  have hL : L = ∑ j, (β j).smulRight (L (b j)) := by
    ext x
    simp only [LinearMap.sum_apply, LinearMap.smulRight_apply]
    simp_rw [← map_smul]
    rw [← map_sum, hb]
  conv_lhs => rw [hL]
  rw [map_sum]
  simp

/-- The coordinate functional of the matrix unit `E^{(j)}_{rs}`. -/
def mcoord (p : Σ j : Fin m, Fin (n j) × Fin (n j)) : MatPi n →ₗ[ℂ] ℂ where
  toFun x := x p.1 p.2.1 p.2.2
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

@[simp] theorem mcoord_apply (p : Σ j : Fin m, Fin (n j) × Fin (n j)) (x : MatPi n) :
    mcoord p x = x p.1 p.2.1 p.2.2 := rfl

theorem matPi_expand (x : MatPi n) :
    ∑ p : Σ j : Fin m, Fin (n j) × Fin (n j), mcoord p x • munit n p.1 p.2.1 p.2.2 = x := by
  rw [Fintype.sum_sigma]
  funext i
  simp only [Finset.sum_apply, mcoord_apply, munit, Pi.smul_apply]
  rw [Finset.sum_eq_single i]
  · simp only [Pi.single_eq_same]
    ext a b
    simp only [Matrix.sum_apply, Matrix.smul_apply, Matrix.single_apply, smul_eq_mul]
    rw [Fintype.sum_prod_type]
    simp [ite_and]
  · intro j _ hj
    exact Finset.sum_eq_zero fun r _ => by simp [Pi.single_apply, Ne.symm hj]
  · simp

/-- `Tr(x ↦ x E^{(j)}_{00}) = n_j` on `∏ M_{n_i}`. -/
theorem trace_mulRight_munit (j : Fin m) (r : Fin (n j)) :
    LinearMap.trace ℂ (MatPi n) (LinearMap.mulRight ℂ (munit n j r r)) = n j := by
  rw [trace_eq_sum_frame' (fun p => munit n p.1 p.2.1 p.2.2) mcoord matPi_expand,
    Fintype.sum_sigma, Finset.sum_eq_single j]
  · simp only [LinearMap.mulRight_apply, mcoord_apply, munit, ← Pi.single_mul, Pi.single_eq_same]
    rw [Fintype.sum_prod_type]
    have hentry : ∀ a b : Fin (n j),
        ((Matrix.single a b (1 : ℂ) * Matrix.single r r (1 : ℂ) :
          Matrix (Fin (n j)) (Fin (n j)) ℂ) a b) = if b = r then 1 else 0 := by
      intro a b
      by_cases hb : b = r
      · subst hb; simp
      · rw [Matrix.single_mul_single_of_ne (h := hb)]; simp [hb]
    simp only [hentry, Finset.sum_ite_eq', Finset.mem_univ, ite_true, Finset.sum_const,
      Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, mul_one]
  · intro i _ hi
    refine Finset.sum_eq_zero fun p _ => ?_
    simp [munit, hi]
  · simp

end MatPi

/-! ### Wedderburn idempotents -/

section Wedderburn

variable {A : Type*} [Ring A] [Algebra ℂ A] [FiniteDimensional ℂ A]

theorem trace_rep_comm {V : Type*} [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V]
    (ρ : A →ₐ[ℂ] Module.End ℂ V) (x y : A) :
    LinearMap.trace ℂ V (ρ (x * y)) = LinearMap.trace ℂ V (ρ (y * x)) := by
  rw [map_mul ρ, map_mul ρ, LinearMap.trace_mul_comm]

/-- The regular trace is invariant under algebra isomorphisms. -/
theorem trace_mulRight_algEquiv {B : Type*} [Ring B] [Algebra ℂ B] [FiniteDimensional ℂ B]
    (φ : A ≃ₐ[ℂ] B) (y : B) :
    LinearMap.trace ℂ A (LinearMap.mulRight ℂ (φ.symm y)) =
      LinearMap.trace ℂ B (LinearMap.mulRight ℂ y) := by
  have : LinearMap.mulRight ℂ (φ.symm y) =
      φ.symm.toLinearEquiv.conj (LinearMap.mulRight ℂ y) := by
    ext x
    simp [LinearEquiv.conj_apply, map_mul]
  rw [this, LinearMap.trace_conj']

/-- **Wedderburn coordinates** for a given decomposition `A ≃ ∏_j M_{n_j}(ℂ)` with `n_j > 0`:
the rank-one matrix units `e_j` are idempotents with `Tr(b ↦ b e_j | A) = n_j`, and for every
finite-dimensional representation `ρ`, `Tr ρ(e_j) = [V : S_j] ∈ ℕ` and `dim V = ∑_j n_j [V : S_j]`. -/
theorem wedderburn_idempotents_of_equiv {m : ℕ} {n : Fin m → ℕ} (φ : A ≃ₐ[ℂ] MatPi n)
    (hn : ∀ j, 0 < n j) :
    ∃ e : Fin m → A, (∀ j, IsIdempotentElem (e j)) ∧
      (∀ j, LinearMap.trace ℂ A (LinearMap.mulRight ℂ (e j)) = n j) ∧
      ∀ (V : Type) [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V]
        (ρ : A →ₐ[ℂ] Module.End ℂ V), ∃ M : Fin m → ℕ,
          (∀ j, LinearMap.trace ℂ V (ρ (e j)) = M j) ∧ finrank ℂ V = ∑ j, n j * M j := by
  let E : ∀ j, Fin (n j) → Fin (n j) → A := fun j r s => φ.symm (munit n j r s)
  have hE : ∀ j r s t, E j r s * E j s t = E j r t := by
    intro j r s t; simp only [E, ← map_mul, munit_mul_same]
  have hsum : ∑ j, ∑ r, E j r r = 1 := by
    simp only [E, ← map_sum, sum_munit_diag, map_one]
  let z : ∀ j, Fin (n j) := fun j => ⟨0, hn j⟩
  refine ⟨fun j => E j (z j) (z j), fun j => hE j _ _ _, fun j => ?_, ?_⟩
  · rw [trace_mulRight_algEquiv φ, trace_mulRight_munit]
  · intro V _ _ _ ρ
    have hconj : ∀ j r, LinearMap.trace ℂ V (ρ (E j r r)) =
        LinearMap.trace ℂ V (ρ (E j (z j) (z j))) := by
      intro j r
      rw [← hE j r (z j) r, trace_rep_comm, hE]
    have hidem : ∀ j, IsIdempotentElem (ρ (E j (z j) (z j))) := fun j => by
      unfold IsIdempotentElem; rw [← map_mul, hE]
    refine ⟨fun j => finrank ℂ (LinearMap.range (ρ (E j (z j) (z j)))), fun j =>
      ((LinearMap.isProj_range_iff_isIdempotentElem _).mpr (hidem j)).trace, ?_⟩
    have h1 : (finrank ℂ V : ℂ) = ∑ j, (n j : ℂ) *
        (finrank ℂ (LinearMap.range (ρ (E j (z j) (z j)))) : ℂ) := by
      rw [← LinearMap.trace_id, ← Module.End.one_eq_id, ← map_one ρ, ← hsum, map_sum, map_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [map_sum ρ, map_sum (LinearMap.trace ℂ V)]
      simp only [hconj, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
      rw [((LinearMap.isProj_range_iff_isIdempotentElem _).mpr (hidem j)).trace]
    exact_mod_cast h1

/-- Existence of a Wedderburn decomposition with positive block sizes. -/
theorem exists_wedderburn [IsSemisimpleRing A] :
    ∃ (m : ℕ) (n : Fin m → ℕ), (∀ j, 0 < n j) ∧ Nonempty (A ≃ₐ[ℂ] MatPi n) := by
  obtain ⟨m, n, hn, hφ⟩ := IsSemisimpleRing.exists_algEquiv_pi_matrix_of_isAlgClosed ℂ A
  exact ⟨m, n, fun j => Nat.pos_of_ne_zero (hn j).out, hφ⟩

end Wedderburn

end FrobeniusAlg

end AutoTQFT
