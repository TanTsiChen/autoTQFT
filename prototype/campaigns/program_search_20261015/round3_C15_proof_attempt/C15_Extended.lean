import C15Finite

/-!
Finite consequences and the center extension for C15.
No theorem from the supplied input (which contains `sorry`) is imported.
The categorical bridge and the rank-two argument are in C15_PROOF.tex.
-/

open Finset BigOperators

namespace C15

theorem BRing.coeff_le_max {n : ℕ} (C : BRing n) (i j k : Fin n) :
    C.N i j k ≤ C.maxMult := by
  exact Finset.le_sup (f := fun p : Fin n × Fin n × Fin n =>
    C.N p.1 p.2.1 p.2.2) (Finset.mem_univ (i, j, k))

theorem BRing.one_le_max {n : ℕ} (C : BRing n) : 1 ≤ C.maxMult := by
  simpa [C.unit_left] using C.coeff_le_max C.unit C.unit C.unit

theorem CondData.unit_column' {n m : ℕ} {C : BRing n} {M : BRing m}
    (D : CondData C M) (i : Fin n) : D.Fm i M.unit = D.a i := by
  have h := D.F_hom i C.unit
  simpa [D.F_unit, C.unit_left] using h

theorem CondData.restriction_square_bound {n m : ℕ}
    {C : BRing n} {M : BRing m} (D : CondData C M) (i : Fin n) (mu : Fin m) :
    D.Fm i mu * D.Fm i mu ≤ D.len * C.maxMult := by
  calc
    D.Fm i mu * D.Fm i mu ≤ ∑ nu, D.Fm i nu * D.Fm i nu :=
      Finset.single_le_sum (fun _ _ => Nat.zero_le _) (Finset.mem_univ mu)
    _ = ∑ k, D.a k * C.N i k i := D.F_hom i i
    _ ≤ ∑ k, D.a k * C.maxMult := by
      exact Finset.sum_le_sum fun k _ => Nat.mul_le_mul_left _ (C.coeff_le_max i k i)
    _ = D.len * C.maxMult := by simp [CondData.len, Finset.sum_mul]

theorem CondData.projection_weighted {n m : ℕ}
    {C : BRing n} {M : BRing m} (D : CondData C M)
    (i k : Fin n) (mu nu rho : Fin m) :
    D.Fm i mu * M.N mu nu rho * D.Fm k rho ≤
      ∑ j, D.Fm j nu * C.N i j k := by
  calc
    D.Fm i mu * M.N mu nu rho * D.Fm k rho
        ≤ ∑ r, D.Fm i mu * M.N mu nu r * D.Fm k r :=
      Finset.single_le_sum (fun _ _ => Nat.zero_le _) (Finset.mem_univ rho)
    _ ≤ ∑ s, ∑ r, D.Fm i s * M.N s nu r * D.Fm k r :=
      Finset.single_le_sum (fun _ _ => Nat.zero_le _) (Finset.mem_univ mu)
    _ = ∑ j, D.Fm j nu * C.N i j k := D.F_module i nu k

theorem CondData.module_length_bound' {n m : ℕ}
    {C : BRing n} {M : BRing m} (D : CondData C M) (mu nu rho : Fin m) :
    M.N mu nu rho ≤ C.maxMult * (∑ i, D.Fm i nu) := by
  obtain ⟨i, hi⟩ := D.F_dominant mu
  obtain ⟨k, hk⟩ := D.F_dominant rho
  have hi' : 1 ≤ D.Fm i mu := Nat.one_le_iff_ne_zero.mpr hi
  have hk' : 1 ≤ D.Fm k rho := Nat.one_le_iff_ne_zero.mpr hk
  calc
    M.N mu nu rho = 1 * M.N mu nu rho * 1 := by simp
    _ ≤ D.Fm i mu * M.N mu nu rho * D.Fm k rho := by
      exact Nat.mul_le_mul (Nat.mul_le_mul_right _ hi') hk'
    _ ≤ ∑ j, D.Fm j nu * C.N i j k := D.projection_weighted i k mu nu rho
    _ ≤ ∑ j, D.Fm j nu * C.maxMult := by
      exact Finset.sum_le_sum fun j _ => Nat.mul_le_mul_left _ (C.coeff_le_max i j k)
    _ = C.maxMult * (∑ j, D.Fm j nu) := by
      simp [Finset.sum_mul, Nat.mul_comm]

theorem CondData.no_amplification_of_short_columns {n m : ℕ}
    {C : BRing n} {M : BRing m} (D : CondData C M)
    (h : ∀ nu, (∑ i, D.Fm i nu) ≤ 1) : M.maxMult ≤ C.maxMult := by
  apply Finset.sup_le
  intro p hp
  exact (D.module_length_bound' p.1 p.2.1 p.2.2).trans
    (by simpa using Nat.mul_le_mul_left C.maxMult (h p.2.1))

def centerH {n m : ℕ} {C : BRing n} {M : BRing m}
    (D : CondData C M) (i : Fin n) (t mu : Fin m) : ℕ :=
  ∑ s, D.Fm i s * M.N s t mu

def conjugationMatrix {m : ℕ} (M : BRing m) (mu nu : Fin m) : ℕ :=
  ∑ q, ∑ r, M.N q mu r * M.N r (M.dual q) nu

/-- Necessary integer conditions from C × (C_A^0)^rev ≃ Z(C_A).
    They are not claimed to imply C15 at arbitrary rank. -/
structure CenterCondData {n m : ℕ} (C : BRing n) (M : BRing m)
    extends CondData C M where
  localSimples : Finset (Fin m)
  unit_mem : M.unit ∈ localSimples
  dual_mem : ∀ t, t ∈ localSimples → M.dual t ∈ localSimples
  fusion_closed : ∀ s t u, s ∈ localSimples → t ∈ localSimples →
    M.N s t u ≠ 0 → u ∈ localSimples
  F_central : ∀ i mu nu,
    (∑ s, Fm i s * M.N s mu nu) = (∑ s, Fm i s * M.N mu s nu)
  local_central : ∀ t, t ∈ localSimples → ∀ mu nu, M.N t mu nu = M.N mu t nu
  center_gram : ∀ mu nu,
    (∑ i, ∑ t ∈ localSimples,
      centerH toCondData i t mu * centerH toCondData i t nu) =
    conjugationMatrix M mu nu

/-- Paper-proved statement. A proposition, not an axiom or a `sorry` theorem. -/
def CenterRankTwoStatement : Prop :=
  ∀ (n : ℕ) (C : BRing n) (M : BRing 2) (D : CenterCondData C M),
    M.maxMult ≤ C.maxMult

/-- Open finite implication. Defining this proposition does not assert it. -/
def CenterC15Statement : Prop :=
  ∀ (n m : ℕ) (C : BRing n) (M : BRing m) (D : CenterCondData C M),
    M.maxMult ≤ D.toCondData.len * C.maxMult

/- Exact witness obstruction: no choice of local subset containing the unit
   can satisfy the center identity. Only the missing identity is checked here;
   the original witness ring axioms are independently checked by Python. -/
def witnessF (i : Fin 6) (mu : Fin 2) : ℕ :=
  if mu = 0 then (if i = 0 ∨ i = 1 then 1 else 0)
  else (if i = 0 then 0 else 1)

def rankTwoN (t : ℕ) (i j k : Fin 2) : ℕ :=
  if i = 0 then (if j = k then 1 else 0)
  else if j = 0 then (if i = k then 1 else 0)
  else if k = 0 then 1 else t

def witnessH (i : Fin 6) (t mu : Fin 2) : ℕ :=
  ∑ s, witnessF i s * rankTwoN 3 s t mu

def witnessQ (mu nu : Fin 2) : ℕ :=
  ∑ q, ∑ r, rankTwoN 3 q mu r * rankTwoN 3 r q nu

theorem witness_center_obstruction (J : Finset (Fin 2)) (h0 : 0 ∈ J) :
    ¬ ∀ mu nu, (∑ i : Fin 6, ∑ t ∈ J,
      witnessH i t mu * witnessH i t nu) = witnessQ mu nu := by
  intro hg
  by_cases h1 : (1 : Fin 2) ∈ J
  · have he : J = Finset.univ := by
      ext t
      fin_cases t <;> simp_all
    have h := hg 0 0
    rw [he] at h
    norm_num [witnessH, witnessQ, witnessF, rankTwoN, Fin.sum_univ_succ] at h
  · have he : J = {0} := by
      ext t
      fin_cases t <;> simp_all
    have h := hg 0 1
    rw [he] at h
    norm_num [witnessH, witnessQ, witnessF, rankTwoN, Fin.sum_univ_succ] at h

#print axioms CondData.restriction_square_bound
#print axioms CondData.projection_weighted
#print axioms CondData.module_length_bound'
#print axioms witness_center_obstruction

end C15
