import Mathlib

/-!
# Characters of a based algebra and their Galois permutation

Abstract linear algebra behind the Galois symmetry of modular data (Coste–Gannon,
Dong–Lin–Ng).

Let `Ω` be an invertible `n × n` matrix over a field whose rows are *characters* of a based
algebra with structure constants `N l l' m` and unit index `u`:
`Ω k l * Ω k l' = ∑ m, N l l' m * Ω k m` and `Ω k u = 1`.

* `eq_row_of_isCharacter`: every character is one of the rows.
* `exists_galois_perm`: for a ring endomorphism `τ` fixing the structure constants, there is a
  bijection `π` of the row indices with `τ (Ω k l) = Ω (π k) l`.
* `isIntegral_of_isCharacter`: the values of a character with natural structure constants are
  algebraic integers.
-/

namespace AutoTQFT

open Matrix Finset

variable {F : Type*} [Field F] {n : ℕ}

/-- A function on the basis is a character of the based algebra with structure constants `N` and
unit index `u`. -/
def IsCharacter (N : Fin n → Fin n → Fin n → F) (u : Fin n) (φ : Fin n → F) : Prop :=
  (∀ l l', φ l * φ l' = ∑ m, N l l' m * φ m) ∧ φ u = 1

/-- **Every character is a row** of an invertible matrix of characters. -/
theorem eq_row_of_isCharacter (Ω : Matrix (Fin n) (Fin n) F) (hΩ : Ω.det ≠ 0)
    (N : Fin n → Fin n → Fin n → F) (u : Fin n) (hrow : ∀ k, IsCharacter N u (Ω k))
    (φ : Fin n → F) (hφ : IsCharacter N u φ) : ∃ k, φ = Ω k := by
  have hU : IsUnit Ω.det := isUnit_iff_ne_zero.mpr hΩ
  -- coordinates of `φ` in the basis of rows
  set c : Fin n → F := φ ᵥ* Ω⁻¹ with hc
  have hφc : φ = c ᵥ* Ω := by
    rw [hc, vecMul_vecMul, Matrix.nonsing_inv_mul _ hU, vecMul_one]
  have hφl : ∀ l, φ l = ∑ k, c k * Ω k l := by
    intro l
    rw [hφc]
    simp [vecMul, dotProduct]
  -- the matrix `M k k' = c k c k' - δ c k` satisfies `Ωᵀ M Ω = 0`
  set M : Matrix (Fin n) (Fin n) F := Matrix.of fun k k' => c k * c k' - if k = k' then c k else 0
  have hMΩ : Ωᵀ * M * Ω = 0 := by
    ext l l'
    have h1 : φ l * φ l' = ∑ k, ∑ k', c k * c k' * (Ω k l * Ω k' l') := by
      rw [hφl l, hφl l', Finset.sum_mul_sum]
      refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun k' _ => ?_
      ring
    have h2 : φ l * φ l' = ∑ k, c k * (Ω k l * Ω k l') := by
      rw [hφ.1 l l']
      simp only [hφl, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [(hrow k).1 l l', Finset.mul_sum]
      refine Finset.sum_congr rfl fun m _ => ?_
      ring
    have h4 : (Ωᵀ * M * Ω) l l' = ∑ k, ∑ k', Ω k l * M k k' * Ω k' l' := by
      simp only [Matrix.mul_apply, Matrix.transpose_apply, Finset.sum_mul]
      exact Finset.sum_comm
    have h3 : ∑ k, ∑ k', Ω k l * M k k' * Ω k' l' =
        (∑ k, ∑ k', c k * c k' * (Ω k l * Ω k' l')) - ∑ k, c k * (Ω k l * Ω k l') := by
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun k _ => ?_
      have : ∑ k', Ω k l * (if k = k' then c k else 0) * Ω k' l' = c k * (Ω k l * Ω k l') := by
        simp only [mul_ite, mul_zero, ite_mul, zero_mul]
        rw [Finset.sum_ite_eq]
        simp only [Finset.mem_univ, ite_true]
        ring
      rw [← this, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun k' _ => ?_
      simp only [M, Matrix.of_apply]
      ring
    rw [h4, h3, ← h1, ← h2, sub_self, Matrix.zero_apply]
  have hM : M = 0 := by
    have hUt : IsUnit Ωᵀ.det := by rw [Matrix.det_transpose]; exact hU
    calc M = (Ωᵀ)⁻¹ * (Ωᵀ * M * Ω) * Ω⁻¹ := by
          rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.nonsing_inv_mul _ hUt,
            Matrix.one_mul, Matrix.mul_assoc, Matrix.mul_nonsing_inv _ hU, Matrix.mul_one]
      _ = 0 := by rw [hMΩ]; simp
  have hMe : ∀ k k', c k * c k' = if k = k' then c k else 0 := by
    intro k k'
    have := congrFun (congrFun hM k) k'
    simp only [M, Matrix.of_apply, Matrix.zero_apply] at this
    exact sub_eq_zero.mp this
  -- `∑ c = φ u = 1`
  have hsum : ∑ k, c k = 1 := by
    rw [← hφ.2, hφl u]
    simp [(hrow _).2]
  obtain ⟨k, -, hk⟩ : ∃ k ∈ Finset.univ, c k ≠ 0 := by
    by_contra hcon
    push Not at hcon
    rw [Finset.sum_eq_zero hcon] at hsum
    exact zero_ne_one hsum
  have hck : c k = 1 := by
    have := hMe k k
    simp only [ite_true] at this
    have h' : c k * (c k - 1) = 0 := by rw [mul_sub, this]; ring
    rcases mul_eq_zero.mp h' with h0 | h0
    · exact absurd h0 hk
    · exact sub_eq_zero.mp h0
  have hck' : ∀ k', k' ≠ k → c k' = 0 := by
    intro k' hk'
    have := hMe k k'
    simp only [show ¬ (k = k') from Ne.symm hk', ↓reduceIte, hck, one_mul] at this
    exact this
  refine ⟨k, funext fun l => ?_⟩
  rw [hφl l, Finset.sum_eq_single k (fun k' _ hk' => by rw [hck' k' hk', zero_mul])
    (fun h => absurd (Finset.mem_univ k) h), hck, one_mul]

/-- **Galois permutation of the rows.** A ring endomorphism `τ` fixing the structure constants
permutes the rows of an invertible matrix of characters. -/
theorem exists_galois_perm (Ω : Matrix (Fin n) (Fin n) F) (hΩ : Ω.det ≠ 0)
    (N : Fin n → Fin n → Fin n → F) (u : Fin n) (hrow : ∀ k, IsCharacter N u (Ω k))
    (τ : F →+* F) (hτN : ∀ l l' m, τ (N l l' m) = N l l' m) :
    ∃ π : Fin n → Fin n, Function.Bijective π ∧ ∀ k l, τ (Ω k l) = Ω (π k) l := by
  have hchar : ∀ k, IsCharacter N u (fun l => τ (Ω k l)) := by
    intro k
    refine ⟨fun l l' => ?_, by simp [(hrow k).2]⟩
    rw [← map_mul, (hrow k).1 l l', map_sum]
    simp [hτN]
  choose π hπ using fun k => eq_row_of_isCharacter Ω hΩ N u hrow _ (hchar k)
  have hinj_rows : Function.Injective (fun k => Ω k) := by
    intro k k' hkk'
    by_contra hne
    have : Ω.det = 0 := Matrix.det_zero_of_row_eq hne hkk'
    exact hΩ this
  have hπinj : Function.Injective π := by
    intro k k' h
    apply hinj_rows
    funext l
    have h1 := congrFun (hπ k) l
    have h2 := congrFun (hπ k') l
    rw [h] at h1
    exact τ.injective (h1.trans h2.symm)
  refine ⟨π, Finite.injective_iff_bijective.mp hπinj, fun k l => ?_⟩
  exact congrFun (hπ k) l

/-- **Character values are algebraic integers** when the structure constants are natural
numbers. -/
theorem isIntegral_of_isCharacter {K : Type*} [Field K] (N : Fin n → Fin n → Fin n → ℕ)
    (u : Fin n) (φ : Fin n → K) (hφ : IsCharacter (fun l l' m => (N l l' m : K)) u φ)
    (l : Fin n) : IsIntegral ℤ (φ l) := by
  -- `φ` is an eigenvector of the integer matrix `L l' m = N l l' m` with eigenvalue `φ l`
  set L : Matrix (Fin n) (Fin n) ℤ := Matrix.of fun l' m => (N l l' m : ℤ)
  set B : Matrix (Fin n) (Fin n) K := L.map (Int.castRingHom K) - Matrix.scalar (Fin n) (φ l)
  have hv : B *ᵥ φ = 0 := by
    funext l'
    have h1 : (B *ᵥ φ) l' = ∑ m, (N l l' m : K) * φ m - φ l * φ l' := by
      simp only [B, Matrix.sub_mulVec, Pi.sub_apply]
      congr 1
      · simp [Matrix.mulVec, dotProduct, L]
      · simp [Matrix.scalar_apply, Matrix.mulVec_diagonal]
    rw [h1, Pi.zero_apply, ← hφ.1 l l', sub_self]
  have hne : φ ≠ 0 := by
    intro h
    have := hφ.2
    rw [h] at this
    exact zero_ne_one this
  have hdet : B.det = 0 := Matrix.exists_mulVec_eq_zero_iff.mp ⟨φ, hne, hv⟩
  refine ⟨L.charpoly, Matrix.charpoly_monic L, ?_⟩
  rw [← Polynomial.aeval_def]
  have h1 : Polynomial.aeval (φ l) L.charpoly =
      (L.map (Int.castRingHom K)).charpoly.eval (φ l) := by
    rw [Matrix.charpoly_map, Polynomial.eval_map, Polynomial.aeval_def]
    rfl
  rw [h1, Matrix.eval_charpoly]
  have h2 : Matrix.scalar (Fin n) (φ l) - L.map (Int.castRingHom K) = -B := by
    simp only [B]; abel
  rw [h2, Matrix.det_neg, hdet, mul_zero]

end AutoTQFT
