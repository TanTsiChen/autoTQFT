import MultiplicityBudget

/-!
Fusion subrings are subsets of the distinguished basis that contain the unit
and are closed under duality and every nonzero fusion coefficient. Restricting
the structure constants to such a subset gives fusion ring data on the subtype.
The associativity proof removes only terms whose fusion coefficient is zero;
pairing and both Frobenius identities are inherited from the ambient ring.
-/

namespace AutoTQFT

open Finset

namespace FusionRingData

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- A subset of the basis containing the unit and closed under duality and fusion. -/
structure IsSubring (R : FusionRingData ι) (P : ι → Prop) : Prop where
  unit_mem : P R.unit
  dual_mem : ∀ i, P i → P (R.dual i)
  mul_mem : ∀ i j k, P i → P j → R.N i j k ≠ 0 → P k

variable {R : FusionRingData ι} {P : ι → Prop}

/-- Multiplying two basis elements of a fusion subring has no coefficient outside it. -/
theorem IsSubring.N_eq_zero_of_not_mem (h : R.IsSubring P) {a b c : ι}
    (ha : P a) (hb : P b) (hc : ¬ P c) : R.N a b c = 0 := by
  by_contra hN
  exact hc (h.mul_mem a b c ha hb hN)

/-- A weighted fusion sum for two elements of the subring can be computed there. -/
theorem IsSubring.sum_subtype_N_mul [DecidablePred P] (h : R.IsSubring P)
    (a b : {i // P i}) (f : ι → ℕ) :
    (∑ c : {i // P i}, R.N a b c * f c) = ∑ c, R.N a b c * f c := by
  calc
    _ = ∑ c ∈ univ.filter P, R.N a b c * f c :=
      (Finset.sum_subtype (univ.filter P) (by simp) _).symm
    _ = _ := Finset.sum_subset (Finset.filter_subset _ _) (by
      intro c _ hc
      have hPc : ¬ P c := by simpa using hc
      rw [h.N_eq_zero_of_not_mem a.property b.property hPc, zero_mul])

/-- Restrict a fusion ring to a fusion-closed subset of its distinguished basis. -/
def sub (R : FusionRingData ι) {P : ι → Prop} [DecidablePred P]
    (h : R.IsSubring P) : FusionRingData {i // P i} where
  N a b c := R.N a b c
  unit := ⟨R.unit, h.unit_mem⟩
  dual a := ⟨R.dual a, h.dual_mem a a.property⟩
  unit_left a b := by simpa only [Subtype.ext_iff] using R.unit_left a b
  unit_right a b := by simpa only [Subtype.ext_iff] using R.unit_right a b
  dual_unit := Subtype.ext R.dual_unit
  dual_dual a := Subtype.ext (R.dual_dual a)
  pairing a b := by simpa only [Subtype.ext_iff] using R.pairing a b
  assoc a b c d := by
    calc
      _ = ∑ e, R.N a b e * R.N e c d := h.sum_subtype_N_mul a b _
      _ = ∑ e, R.N b c e * R.N a e d := R.assoc a b c d
      _ = _ := (h.sum_subtype_N_mul b c _).symm
  frob_left a b c := R.frob_left a b c
  frob_right a b c := R.frob_right a b c

/-- Restriction leaves the fusion coefficients unchanged. -/
@[simp] theorem sub_N [DecidablePred P] (h : R.IsSubring P) (a b c : {i // P i}) :
    (R.sub h).N a b c = R.N a b c := rfl

/-- The subring unit has the same underlying basis element. -/
@[simp] theorem sub_unit [DecidablePred P] (h : R.IsSubring P) :
    ((R.sub h).unit : ι) = R.unit := rfl

/-- Subring duality agrees with ambient duality on underlying basis elements. -/
@[simp] theorem sub_dual [DecidablePred P] (h : R.IsSubring P) (a : {i // P i}) :
    ((R.sub h).dual a : ι) = R.dual a := rfl

/-- The entire distinguished basis is a fusion subring. -/
theorem isSubring_univ (R : FusionRingData ι) : R.IsSubring (fun _ => True) where
  unit_mem := True.intro
  dual_mem _ _ := True.intro
  mul_mem _ _ _ _ _ _ := True.intro

/-- The single basis element given by the unit is a fusion subring. -/
theorem isSubring_unit (R : FusionRingData ι) : R.IsSubring (· = R.unit) where
  unit_mem := rfl
  dual_mem i hi := by simpa only [hi] using R.dual_unit
  mul_mem i j k hi hj hN := by
    subst i
    subst j
    by_contra hk
    exact hN (by simp [R.unit_left, Ne.symm hk])

end FusionRingData

end AutoTQFT

#print axioms AutoTQFT.FusionRingData.IsSubring.N_eq_zero_of_not_mem
#print axioms AutoTQFT.FusionRingData.IsSubring.sum_subtype_N_mul
#print axioms AutoTQFT.FusionRingData.sub
#print axioms AutoTQFT.FusionRingData.sub_N
#print axioms AutoTQFT.FusionRingData.sub_unit
#print axioms AutoTQFT.FusionRingData.sub_dual
#print axioms AutoTQFT.FusionRingData.isSubring_univ
#print axioms AutoTQFT.FusionRingData.isSubring_unit
