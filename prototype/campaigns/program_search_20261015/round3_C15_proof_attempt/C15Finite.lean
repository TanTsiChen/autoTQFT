import Mathlib

/- Definitions copied verbatim from inputs/C15.lean; no input theorem is imported. -/

open Finset BigOperators

namespace C15

/-- A based fusion ring of rank `n`: `N i j k = [X_i ⊗ X_j : X_k]`. -/
structure BRing (n : ℕ) where
  N : Fin n → Fin n → Fin n → ℕ
  unit : Fin n
  dual : Fin n → Fin n
  unit_left : ∀ j k, N unit j k = if j = k then 1 else 0
  unit_right : ∀ i k, N i unit k = if i = k then 1 else 0
  assoc : ∀ i j k l, ∑ m, N i j m * N m k l = ∑ m, N j k m * N i m l
  dual_invol : ∀ i, dual (dual i) = i
  /-- Rigidity / Frobenius reciprocity: `[i ⊗ j : k] = [k ⊗ j* : i] = [i* ⊗ k : j]`. -/
  frob_right : ∀ i j k, N i j k = N k (dual j) i
  frob_left : ∀ i j k, N i j k = N (dual i) k j

/-- The largest fusion multiplicity. -/
def BRing.maxMult {n : ℕ} (R : BRing n) : ℕ :=
  Finset.univ.sup fun (p : Fin n × Fin n × Fin n) => R.N p.1 p.2.1 p.2.2

/-- Condensation data: `C → C_A` with algebra multiplicities `a` and free-module matrix
`Fm i μ = [X_i ⊗ A : m_μ]` (equivalently `[U m_μ : X_i]`). -/
structure CondData {n m : ℕ} (C : BRing n) (M : BRing m) where
  a : Fin n → ℕ
  /-- Connectedness: `[A : 1] = 1`. -/
  a_unit : a C.unit = 1
  /-- `A` is self-dual as an object. -/
  a_dual : ∀ k, a (C.dual k) = a k
  Fm : Fin n → Fin m → ℕ
  /-- `F(1) = A` is the unit of `C_A`. -/
  F_unit : ∀ μ, Fm C.unit μ = if μ = M.unit then 1 else 0
  /-- `F` is a ring homomorphism: `F(x_i) ⊗_A F(x_j) = F(x_i ⊗ x_j)`. -/
  F_mult : ∀ i j ρ, ∑ μ, ∑ ν, Fm i μ * Fm j ν * M.N μ ν ρ = ∑ k, C.N i j k * Fm k ρ
  /-- `Hom_{C_A}(F x_i, F x_j) = Hom_C(x_i, x_j ⊗ A)`. -/
  F_hom : ∀ i j, ∑ μ, Fm i μ * Fm j μ = ∑ k, a k * C.N j k i
  /-- Module identity: `U(F(x_i) ⊗_A m_μ) = x_i ⊗ U(m_μ)`. -/
  F_module : ∀ i μ k, ∑ ν, ∑ ρ, Fm i ν * M.N ν μ ρ * Fm k ρ = ∑ j, Fm j μ * C.N i j k
  /-- Every simple module is a summand of a free module. -/
  F_dominant : ∀ μ, ∃ i, Fm i μ ≠ 0

/-- The length `L(A) = Σ_k [A : X_k]`. -/
def CondData.len {n m : ℕ} {C : BRing n} {M : BRing m} (D : CondData C M) : ℕ := ∑ k, D.a k


end C15
