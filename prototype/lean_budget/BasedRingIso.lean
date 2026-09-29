import TrivialRealization

/-!
Transport categorifiability along an isomorphism of fusion-ring bases.

`FusionRingData.IsIso` records preservation of structure constants, the unit,
and duality by a basis equivalence. Such an isomorphism identifies the target
ring with the reindexed source ring. The existing transport of realizations
under reindexing therefore proves `Categorifiable.iff_of_isIso`.
-/

namespace AutoTQFT

namespace FusionRingData

variable {ι ι' ι'' : Type*}
  [Fintype ι] [DecidableEq ι]
  [Fintype ι'] [DecidableEq ι']
  [Fintype ι''] [DecidableEq ι'']

/-- A basis equivalence preserving structure constants, the unit, and duality. -/
structure IsIso (R : FusionRingData ι) (R' : FusionRingData ι')
    (e : ι ≃ ι') : Prop where
  map_N : ∀ a b c, R'.N (e a) (e b) (e c) = R.N a b c
  map_unit : e R.unit = R'.unit
  map_dual : ∀ a, e (R.dual a) = R'.dual (e a)

/-- Fusion-ring data are determined by their three data fields;
the remaining fields are propositions and hence proof-irrelevant. -/
theorem ext_of_data {R S : FusionRingData ι}
    (hN : R.N = S.N) (hunit : R.unit = S.unit) (hdual : R.dual = S.dual) :
    R = S := by
  cases R
  cases S
  cases hN
  cases hunit
  cases hdual
  rfl

namespace IsIso

/-- The identity basis equivalence preserves all fusion-ring data. -/
theorem refl (R : FusionRingData ι) : R.IsIso R (Equiv.refl ι) := by
  exact ⟨fun _ _ _ => rfl, rfl, fun _ => rfl⟩

variable {R : FusionRingData ι} {R' : FusionRingData ι'}
  {R'' : FusionRingData ι''} {e : ι ≃ ι'} {f : ι' ≃ ι''}

/-- The inverse basis equivalence preserves all fusion-ring data. -/
theorem symm (h : R.IsIso R' e) : R'.IsIso R e.symm := by
  refine ⟨?_, ?_, ?_⟩
  · intro a b c
    simpa only [Equiv.apply_symm_apply] using
      (h.map_N (e.symm a) (e.symm b) (e.symm c)).symm
  · rw [← h.map_unit, Equiv.symm_apply_apply]
  · intro a
    simpa only [Equiv.apply_symm_apply, Equiv.symm_apply_apply] using
      (congrArg e.symm (h.map_dual (e.symm a))).symm

/-- Composing basis equivalences that preserve the data again preserves the data. -/
theorem trans (h : R.IsIso R' e) (h' : R'.IsIso R'' f) :
    R.IsIso R'' (e.trans f) := by
  refine ⟨?_, ?_, ?_⟩
  · intro a b c
    exact (h'.map_N (e a) (e b) (e c)).trans (h.map_N a b c)
  · exact (congrArg f h.map_unit).trans h'.map_unit
  · intro a
    exact (congrArg f (h.map_dual a)).trans (h'.map_dual (e a))

/-- A based-ring isomorphism identifies the target with the reindexed source. -/
theorem reindex_eq (h : R.IsIso R' e) : R.reindex e = R' := by
  apply ext_of_data
  · funext a b c
    simpa only [FusionRingData.reindex, Equiv.apply_symm_apply] using
      (h.map_N (e.symm a) (e.symm b) (e.symm c)).symm
  · exact h.map_unit
  · funext a
    simpa only [FusionRingData.reindex, Equiv.apply_symm_apply] using
      h.map_dual (e.symm a)

end IsIso

end FusionRingData

namespace Categorifiable

variable {ι ι' : Type} [Fintype ι] [DecidableEq ι]
  [Fintype ι'] [DecidableEq ι']
  {R : FusionRingData ι} {R' : FusionRingData ι'} {e : ι ≃ ι'}

/-- Categorifiability transports along a based-ring isomorphism. -/
theorem of_isIso (h : R.IsIso R' e) : Categorifiable R → Categorifiable R' := by
  rw [← h.reindex_eq]
  exact Categorifiable.reindex e

/-- Categorifiability transports back along the inverse based-ring isomorphism. -/
theorem of_isIso_symm (h : R.IsIso R' e) : Categorifiable R' → Categorifiable R :=
  of_isIso h.symm

/-- Isomorphic fusion rings are categorifiable exactly when each other is. -/
theorem iff_of_isIso (h : R.IsIso R' e) : Categorifiable R ↔ Categorifiable R' :=
  ⟨of_isIso h, of_isIso_symm h⟩

end Categorifiable

end AutoTQFT

#print axioms AutoTQFT.FusionRingData.ext_of_data
#print axioms AutoTQFT.FusionRingData.IsIso.refl
#print axioms AutoTQFT.FusionRingData.IsIso.symm
#print axioms AutoTQFT.FusionRingData.IsIso.trans
#print axioms AutoTQFT.FusionRingData.IsIso.reindex_eq
#print axioms AutoTQFT.Categorifiable.of_isIso
#print axioms AutoTQFT.Categorifiable.of_isIso_symm
#print axioms AutoTQFT.Categorifiable.iff_of_isIso
