import Mathlib

/-!
# The algebra-length amplification cap (C15)

Conjecture C15 (AI-proposed, program search round 2, 2026-10-16). Let `A` be a connected
étale algebra in a unitary modular category `C` and let `C_A` be its fusion category of
right `A`-modules (all wall sectors, not only the local ones). Write `M(·)` for the largest
fusion multiplicity and `L(A) = Σ_k [A : X_k]` for the length of `A`. Then

  `M(C_A) ≤ L(A) · M(C)`.

Here the statement is formalized at the level of finite fusion data. The data are:
* a based fusion ring for `C`;
* the multiplicity vector `a` of `A`;
* a based fusion ring for `C_A`;
* the free-module map `F(x) = x ⊗ A`, recorded as `Fm i μ = [F(X_i) : m_μ]`.

These satisfy the identities that every actual condensation satisfies:
* `F` is a unital ring homomorphism;
* `Hom(F x, F y) = Hom(x, y ⊗ A)`;
* the module identity `U(F(x) ⊗_A m) = x ⊗ U(m)` for the forgetful functor `U`, whose
  matrix is the transpose of `Fm` (Frobenius reciprocity);
* every simple module is a summand of some free module.

* **Part I (expected provable):** basic consequences, including the elementary
  lifted-Hom bound.
* **Part II (OPEN):** `c15_ring_level` and its negation `not_c15_ring_level`. Exactly one
  of the two holds; prove it and leave the other as `sorry`.
  - A counterexample at this level would show that C15 needs categorical input beyond
    these identities, so it would not refute C15 itself.
  - A proof would prove C15.

If the data axioms are mis-formalized (an identity stated wrongly, or a missing standard
identity that makes the question trivial), say so precisely and prove the strongest
correct statement as a new theorem without editing the existing ones.
-/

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

/-! ## Part I -/

/-- `U(1_{C_A}) = A`: the column of the module unit is `a`. -/
theorem CondData.unit_column {n m : ℕ} {C : BRing n} {M : BRing m} (D : CondData C M)
    (k : Fin n) : D.Fm k M.unit = D.a k := by
  have h := D.F_hom k C.unit
  have hl : ∑ μ, D.Fm k μ * D.Fm C.unit μ = D.Fm k M.unit := by
    rw [Finset.sum_eq_single M.unit]
    · rw [D.F_unit, if_pos rfl, mul_one]
    · intro b _ hb
      rw [D.F_unit, if_neg hb, mul_zero]
    · intro h'
      exact absurd (Finset.mem_univ _) h'
  have hr : ∑ x, D.a x * C.N C.unit x k = D.a k := by
    rw [Finset.sum_eq_single k]
    · rw [C.unit_left, if_pos rfl, mul_one]
    · intro b _ hb
      rw [C.unit_left, if_neg hb, mul_zero]
    · intro h'
      exact absurd (Finset.mem_univ _) h'
  rw [← hl, h, hr]

/-- The elementary lifted-Hom bound: if `m_μ ⊂ F(x_i)`, `m_ν ⊂ F(x_j)` and `m_ρ ⊂ F(x_l)`,
then `[m_μ ⊗_A m_ν : m_ρ] ≤ Σ_k a_k Σ_w N_{ij}^w N_{l k}^w`
(that is, `≤ dim Hom_C(x_i ⊗ x_j, x_l ⊗ A)`). -/
theorem CondData.lifted_hom_bound {n m : ℕ} {C : BRing n} {M : BRing m} (D : CondData C M)
    (i j l : Fin n) (μ ν ρ : Fin m) (hμ : D.Fm i μ ≠ 0) (hν : D.Fm j ν ≠ 0)
    (hρ : D.Fm l ρ ≠ 0) :
    M.N μ ν ρ ≤ ∑ k, D.a k * ∑ w, C.N i j w * C.N l k w := by
  have h1 : M.N μ ν ρ ≤ D.Fm i μ * D.Fm j ν * M.N μ ν ρ * D.Fm l ρ := by
    have a1 : 1 ≤ D.Fm i μ := Nat.one_le_iff_ne_zero.mpr hμ
    have a2 : 1 ≤ D.Fm j ν := Nat.one_le_iff_ne_zero.mpr hν
    have a3 : 1 ≤ D.Fm l ρ := Nat.one_le_iff_ne_zero.mpr hρ
    calc M.N μ ν ρ = 1 * 1 * M.N μ ν ρ * 1 := by ring
      _ ≤ D.Fm i μ * D.Fm j ν * M.N μ ν ρ * D.Fm l ρ := by gcongr
  have h2 : D.Fm i μ * D.Fm j ν * M.N μ ν ρ * D.Fm l ρ ≤
      ∑ ρ', (∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ') * D.Fm l ρ' := by
    have s1 : D.Fm i μ * D.Fm j ν * M.N μ ν ρ ≤
        ∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ := by
      calc D.Fm i μ * D.Fm j ν * M.N μ ν ρ ≤ ∑ ν', D.Fm i μ * D.Fm j ν' * M.N μ ν' ρ :=
            Finset.single_le_sum (f := fun ν' => D.Fm i μ * D.Fm j ν' * M.N μ ν' ρ)
              (fun _ _ => Nat.zero_le _) (Finset.mem_univ ν)
        _ ≤ ∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ :=
            Finset.single_le_sum (f := fun μ' => ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ)
              (fun _ _ => Nat.zero_le _) (Finset.mem_univ μ)
    calc D.Fm i μ * D.Fm j ν * M.N μ ν ρ * D.Fm l ρ
        ≤ (∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ) * D.Fm l ρ :=
          Nat.mul_le_mul_right _ s1
      _ ≤ ∑ ρ', (∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ') * D.Fm l ρ' :=
          Finset.single_le_sum
            (f := fun ρ' => (∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ') * D.Fm l ρ')
            (fun _ _ => Nat.zero_le _) (Finset.mem_univ ρ)
  have h3 : ∑ ρ', (∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ') * D.Fm l ρ' =
      ∑ k, D.a k * ∑ w, C.N i j w * C.N l k w := by
    calc ∑ ρ', (∑ μ', ∑ ν', D.Fm i μ' * D.Fm j ν' * M.N μ' ν' ρ') * D.Fm l ρ'
        = ∑ ρ', (∑ w, C.N i j w * D.Fm w ρ') * D.Fm l ρ' := by
          refine Finset.sum_congr rfl fun ρ' _ => ?_
          rw [D.F_mult]
      _ = ∑ w, C.N i j w * ∑ ρ', D.Fm w ρ' * D.Fm l ρ' := by
          simp only [Finset.sum_mul, Finset.mul_sum]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun w _ => Finset.sum_congr rfl fun ρ' _ => ?_
          ring
      _ = ∑ w, C.N i j w * ∑ k, D.a k * C.N l k w := by
          refine Finset.sum_congr rfl fun w _ => ?_
          rw [D.F_hom]
      _ = ∑ k, D.a k * ∑ w, C.N i j w * C.N l k w := by
          simp only [Finset.mul_sum]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun w _ => ?_
          ring
  exact h1.trans (h2.trans h3.le)

/-- The trivial condensation `A = 1` satisfies the cap (with equality of rings). -/
theorem c15_trivial {n : ℕ} (C : BRing n) (D : CondData C C) (h : ∀ k, D.a k = if k = C.unit then 1 else 0) :
    C.maxMult ≤ D.len * C.maxMult := by
  have hlen : D.len = 1 := by
    unfold CondData.len
    rw [Finset.sum_eq_single C.unit]
    · rw [h, if_pos rfl]
    · intro b _ hb
      rw [h, if_neg hb]
    · intro h'
      exact absurd (Finset.mem_univ _) h'
  rw [hlen, one_mul]

/-! ## A correct general bound (new)

The data identities do imply a cap, but with the factor `L(A)` replaced by the length of
`U(m)` for the module in the "middle" slot. This follows from the projection formula
`F_module`. Together with `not_c15_ring_level` below it shows that the identities alone
control `M(C_A)` by module lengths, not by the algebra length. -/

theorem BRing.N_le_maxMult {n : ℕ} (R : BRing n) (i j k : Fin n) : R.N i j k ≤ R.maxMult :=
  Finset.le_sup (f := fun (p : Fin n × Fin n × Fin n) => R.N p.1 p.2.1 p.2.2)
    (Finset.mem_univ (i, j, k))

/-- **Module-length bound.** `[m_μ ⊗_A m_ν : m_ρ] ≤ M(C) · len U(m_ν)`. -/
theorem CondData.module_length_bound {n m : ℕ} {C : BRing n} {M : BRing m}
    (D : CondData C M) (μ ν ρ : Fin m) :
    M.N μ ν ρ ≤ C.maxMult * ∑ j, D.Fm j ν := by
  obtain ⟨i, hi⟩ := D.F_dominant μ
  obtain ⟨k, hk⟩ := D.F_dominant ρ
  have a1 : 1 ≤ D.Fm i μ := Nat.one_le_iff_ne_zero.mpr hi
  have a3 : 1 ≤ D.Fm k ρ := Nat.one_le_iff_ne_zero.mpr hk
  have h1 : M.N μ ν ρ ≤ D.Fm i μ * M.N μ ν ρ * D.Fm k ρ := by
    calc M.N μ ν ρ = 1 * M.N μ ν ρ * 1 := by ring
      _ ≤ D.Fm i μ * M.N μ ν ρ * D.Fm k ρ := by gcongr
  have h2 : D.Fm i μ * M.N μ ν ρ * D.Fm k ρ ≤
      ∑ ν', ∑ ρ', D.Fm i ν' * M.N ν' ν ρ' * D.Fm k ρ' := by
    calc D.Fm i μ * M.N μ ν ρ * D.Fm k ρ ≤ ∑ ρ', D.Fm i μ * M.N μ ν ρ' * D.Fm k ρ' :=
          Finset.single_le_sum (f := fun ρ' => D.Fm i μ * M.N μ ν ρ' * D.Fm k ρ')
            (fun _ _ => Nat.zero_le _) (Finset.mem_univ ρ)
      _ ≤ ∑ ν', ∑ ρ', D.Fm i ν' * M.N ν' ν ρ' * D.Fm k ρ' :=
          Finset.single_le_sum (f := fun ν' => ∑ ρ', D.Fm i ν' * M.N ν' ν ρ' * D.Fm k ρ')
            (fun _ _ => Nat.zero_le _) (Finset.mem_univ μ)
  have h3 : ∑ j, D.Fm j ν * C.N i j k ≤ C.maxMult * ∑ j, D.Fm j ν := by
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun j _ => ?_
    rw [mul_comm (C.maxMult)]
    exact Nat.mul_le_mul_left _ (C.N_le_maxMult i j k)
  rw [D.F_module] at h2
  exact h1.trans (h2.trans h3)

/-- **Corrected cap.** `M(C_A) ≤ M(C) · max_ν len U(m_ν)`. -/
theorem CondData.maxMult_le_module_length {n m : ℕ} {C : BRing n} {M : BRing m}
    (D : CondData C M) :
    M.maxMult ≤ C.maxMult * Finset.univ.sup (fun ν : Fin m => ∑ j, D.Fm j ν) := by
  refine Finset.sup_le fun p _ => ?_
  refine (D.module_length_bound p.1 p.2.1 p.2.2).trans ?_
  exact Nat.mul_le_mul_left _
    (Finset.le_sup (f := fun ν : Fin m => ∑ j, D.Fm j ν) (Finset.mem_univ p.2.1))

/-! ## Part II (OPEN) -/

-- NOTE: this statement is FALSE; see `not_c15_ring_level` below, which is proved with an
-- explicit witness. It is left unproved (as `sorry`) on purpose.
/-- **C15 at ring level (OPEN).** -/
theorem c15_ring_level {n m : ℕ} (C : BRing n) (M : BRing m) (D : CondData C M) :
    M.maxMult ≤ D.len * C.maxMult := by
  sorry

/-! ### A ring-level witness

`wC` is a multiplicity-free based ring of rank 6 with basis `1, X, z₁, z₂, z₃, z₄`
(indices `0, 1, 2, 3, 4, 5`), all self-dual:
* `X ⊗ X = 1 + X + z₁ + z₂ + z₃ + z₄`,
* `X ⊗ zᵢ = zᵢ ⊗ X = X + Σ_{j ≠ i} zⱼ`,
* `zᵢ ⊗ zᵢ = 1 + Σ_{j ≠ i} zⱼ`,
* `zᵢ ⊗ zⱼ = X + zᵢ + zⱼ` for `i ≠ j`.

`wM` is the rank-two based ring `{1, ρ}` with `ρ ⊗ ρ = 1 + 3ρ`.

The data: `A = 1 + X` (length 2, not a simple current since `X` is not invertible),
`F(1) = 1`, `F(X) = 1 + ρ`, `F(zᵢ) = ρ`; equivalently `U(1) = 1 + X` and
`U(ρ) = X + z₁ + z₂ + z₃ + z₄`. -/

/-- Fusion rule of the witness parent ring `wC`. -/
def wCN (i j k : Fin 6) : ℕ :=
  if i = 0 then (if j = k then 1 else 0)
  else if j = 0 then (if i = k then 1 else 0)
  else if i = 1 ∧ j = 1 then 1
  else if i = 1 then (if k = 0 ∨ k = j then 0 else 1)
  else if j = 1 then (if k = 0 ∨ k = i then 0 else 1)
  else if i = j then (if k = 1 ∨ k = i then 0 else 1)
  else (if k = 1 ∨ k = i ∨ k = j then 1 else 0)

/-- The witness parent ring: multiplicity-free, rank 6. -/
def wC : BRing 6 where
  N := wCN
  unit := 0
  dual := id
  unit_left := by decide +kernel
  unit_right := by decide +kernel
  assoc := by decide +kernel
  dual_invol := fun _ => rfl
  frob_right := by decide +kernel
  frob_left := by decide +kernel

/-- Fusion rule of the witness module ring `wM = {1, ρ}`, `ρ ⊗ ρ = 1 + 3ρ`. -/
def wMN (i j k : Fin 2) : ℕ :=
  if i = 0 then (if j = k then 1 else 0)
  else if j = 0 then (if k = 1 then 1 else 0)
  else (if k = 0 then 1 else 3)

/-- The witness module ring `ρ ⊗ ρ = 1 + 3ρ`. -/
def wM : BRing 2 where
  N := wMN
  unit := 0
  dual := id
  unit_left := by decide +kernel
  unit_right := by decide +kernel
  assoc := by decide +kernel
  dual_invol := fun _ => rfl
  frob_right := by decide +kernel
  frob_left := by decide +kernel

/-- Algebra multiplicities of the witness: `A = 1 + X`. -/
def wA (k : Fin 6) : ℕ := if k = 0 ∨ k = 1 then 1 else 0

/-- Free-module matrix of the witness: `F(1) = 1`, `F(X) = 1 + ρ`, `F(zᵢ) = ρ`. -/
def wFm (i : Fin 6) (μ : Fin 2) : ℕ :=
  if μ = 0 then (if i = 0 ∨ i = 1 then 1 else 0) else (if i = 0 then 0 else 1)

/-- The witness condensation data `wC → wM`. -/
def wD : CondData wC wM where
  a := wA
  a_unit := rfl
  a_dual := fun _ => rfl
  Fm := wFm
  F_unit := by decide +kernel
  F_mult := by decide +kernel
  F_hom := by decide +kernel
  F_module := by decide +kernel
  F_dominant := by decide +kernel

theorem wD_len : wD.len = 2 := by decide +kernel

theorem wC_maxMult : wC.maxMult = 1 := by decide +kernel

theorem wM_maxMult : wM.maxMult = 3 := by decide +kernel

/-- **The negation (OPEN):** ring-level condensation data violating the cap. -/
theorem not_c15_ring_level :
    ∃ (n m : ℕ) (C : BRing n) (M : BRing m) (D : CondData C M),
      D.len * C.maxMult < M.maxMult := by
  refine ⟨6, 2, wC, wM, wD, ?_⟩
  rw [wD_len, wC_maxMult, wM_maxMult]
  decide

end C15

