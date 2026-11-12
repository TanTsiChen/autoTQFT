import SphericalLift
import SubSpherical
import BasedRingIso

/-!
# Every categorification of a rank-one extension (irrational, `κ > 0`) is spherically realizable

Let `E` realize a rank-one extension `R` with irrational `d_X` and `κ > 0`. By
`FusionRealization.exists_positive_lift`, the pivotalization has, over each label `i`, a lift
`(i, b i)` whose spherical dimension is the character value `φ i` (`φ c = d_c` for `c ≠ X`,
`φ X = y` irrational). The other lift has dimension `-φ i`. Comparing the dimension character
with `φ` shows that a product of chosen lifts never contains an unchosen lift, so the chosen
lifts span a fusion subring isomorphic to `R`; its supported subcategory is a spherical
realization of `R` (`FusionRealization.sphericalCategorifiable_of_rankOne`).
-/

noncomputable section

namespace AutoTQFT

open Finset

/-- Relabel a spherical realization along an equivalence of labels. -/
def SphericalRealization.reindex {ι ι' : Type} [Fintype ι] [DecidableEq ι]
    [Fintype ι'] [DecidableEq ι'] {R : FusionRingData ι}
    (e : ι ≃ ι') (E : SphericalRealization R) : SphericalRealization (R.reindex e) where
  toFusionRealization := E.toFusionRealization.reindex e
  spherical := E.spherical

theorem SphericalCategorifiable.of_isIso {ι ι' : Type} [Fintype ι] [DecidableEq ι]
    [Fintype ι'] [DecidableEq ι'] {R : FusionRingData ι} {R' : FusionRingData ι'} {e : ι ≃ ι'}
    (h : R.IsIso R' e) : SphericalCategorifiable R → SphericalCategorifiable R' := by
  rintro ⟨E⟩
  rw [← h.reindex_eq]
  exact ⟨E.reindex e⟩

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

open DSGeneral

omit [DecidableEq ι] in
/-- Sum over the two lifts, organised by a choice of lift. -/
theorem sum_prod_bool_choice (b : ι → Bool) (f : ι × Bool → ℂ) :
    ∑ p, f p = ∑ k, (f (k, b k) + f (k, !b k)) := by
  rw [Fintype.sum_prod_type]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [Fintype.sum_bool]
  cases b k <;> simp [add_comm]

/-- The original labels identified with one chosen lift of each simple. -/
def chosenLiftEquiv (b : ι → Bool) : ι ≃ {p : ι × Bool // p.2 = b p.1} where
  toFun i := ⟨(i, b i), rfl⟩
  invFun p := p.1.1
  left_inv _ := rfl
  right_inv p := Subtype.ext (Prod.ext rfl p.2.symm)

/-- Compatible lifts form a fusion subring of the supplied pivotalization.
The concrete carrier is retained so its functor to the original category can be used. -/
theorem PivData.exists_closed_lift (Pd : PivData R)
    (F : FPDim R) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hκ : 0 < R.rankOneKappa X) :
    ∃ b : ι → Bool, ∃ hP : Pd.R'.IsSubring (fun p => p.2 = b p.1),
      R.IsIso (Pd.R'.sub hP) (chosenLiftEquiv b) := by
  classical
  obtain ⟨y, hyq, hy2, hlift⟩ := Pd.exists_positive_lift F h hirr hκ
  choose b hb using hlift
  obtain ⟨R', E', hN, hdual, hunit, hdim⟩ := Pd
  simp only at hb
  set φ : ι → ℂ := chiT R X y with hφdef
  have hφ0 : ∀ i, φ i ≠ 0 := fun i => by rw [← hb i]; exact E'.dimS_ne_zero _
  have hother : ∀ i, E'.dimS (i, !b i) = -φ i := by
    intro i
    have := hb i
    cases hbi : b i <;> rw [hbi] at this <;> simp only [Bool.not_false, Bool.not_true]
    · rw [hdim, this]
    · rw [hdim] at this; linear_combination -this
  -- positivity of `d_c`
  have hdpos : ∀ c, c ≠ X → 0 < R.N X X c := by
    intro c hc
    have := F.pos c
    rw [fp_eq_coeff F h c hc] at this
    exact_mod_cast this
  have hφc : ∀ c, c ≠ X → φ c = (R.N X X c : ℂ) := fun c hc => by
    simp [hφdef, chiT, hc]
  have hφX : φ X = y := by simp [hφdef, chiT]
  -- unchosen lifts never occur in products of chosen lifts
  have hkey : ∀ i j k, R'.N (i, b i) (j, b j) (k, !b k) = 0 := by
    intro i j
    have h1 : φ i * φ j = ∑ k, ((R'.N (i, b i) (j, b j) (k, b k) : ℂ) -
        R'.N (i, b i) (j, b j) (k, !b k)) * φ k := by
      rw [← hb i, ← hb j, E'.dimS_mul, sum_prod_bool_choice b]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [hb k, hother k]; ring
    have h2 : φ i * φ j = ∑ k, ((R'.N (i, b i) (j, b j) (k, b k) : ℂ) +
        R'.N (i, b i) (j, b j) (k, !b k)) * φ k := by
      rw [hφdef, chiT_mul F h y hy2 i j]
      refine Finset.sum_congr rfl fun k _ => ?_
      congr 1
      have := hN (i, b i) (j, b j) k
      simp only at this
      rw [← this]
      cases b k <;> simp [add_comm]
    have h3 : ∑ k, (R'.N (i, b i) (j, b j) (k, !b k) : ℂ) * φ k = 0 := by
      have : (2 : ℂ) * ∑ k, (R'.N (i, b i) (j, b j) (k, !b k) : ℂ) * φ k = 0 := by
        rw [Finset.mul_sum]
        have h4 := h2.symm.trans h1
        rw [← sub_eq_zero, ← Finset.sum_sub_distrib] at h4
        rw [← h4]
        refine Finset.sum_congr rfl fun k _ => ?_
        ring
      simpa using this
    set n : ι → ℕ := fun k => R'.N (i, b i) (j, b j) (k, !b k) with hn
    rw [sum_erase_X (X := X), hφX] at h3
    have hrest : ∑ k ∈ univ.erase X, (n k : ℂ) * φ k =
        ((∑ k ∈ univ.erase X, n k * R.N X X k : ℕ) : ℂ) := by
      push_cast
      refine Finset.sum_congr rfl fun k hk => ?_
      rw [hφc k (Finset.ne_of_mem_erase hk)]
    rw [hrest] at h3
    have h3' : ((∑ k ∈ univ.erase X, n k * R.N X X k : ℕ) : ℂ) + (n X : ℂ) * y = 0 := h3
    have hnX : n X = 0 := by
      by_contra hne
      apply hyq
      have hne' : (n X : ℂ) ≠ 0 := by exact_mod_cast hne
      have hy' : y = -((∑ k ∈ univ.erase X, n k * R.N X X k : ℕ) : ℂ) / (n X : ℂ) := by
        rw [eq_div_iff hne']; linear_combination h3'
      refine ⟨-((∑ k ∈ univ.erase X, n k * R.N X X k : ℕ) : ℚ) / (n X : ℚ), ?_⟩
      rw [hy', eq_ratCast]; push_cast; ring
    rw [hnX] at h3'
    simp only [Nat.cast_zero, zero_mul, add_zero, Nat.cast_eq_zero] at h3'
    have hall := Finset.sum_eq_zero_iff.mp h3'
    intro k
    by_cases hk : k = X
    · rw [hk]; exact hnX
    · have := hall k (Finset.mem_erase.mpr ⟨hk, Finset.mem_univ _⟩)
      rcases Nat.mul_eq_zero.mp this with h5 | h5
      · exact h5
      · exact absurd h5 (hdpos k hk).ne'
  -- a lift with dimension `φ` is the chosen one
  have hchosen : ∀ p : ι × Bool, E'.dimS p = φ p.1 → p.2 = b p.1 := by
    rintro ⟨i, β⟩ hp
    simp only at hp ⊢
    by_contra hne
    have : β = !b i := by cases β <;> cases hbi : b i <;> simp_all
    rw [this, hother] at hp
    exact hφ0 i (by linear_combination -hp / 2)
  have hφdual : ∀ i, φ (R.dual i) = φ i := by
    intro i
    by_cases hi : i = X
    · rw [hi, h.self_dual]
    · have hdi : R.dual i ≠ X := fun hd => hi ((h.dual_eq_X_iff i).1 hd)
      rw [hφc i hi, hφc _ hdi]
      have h1 := fp_eq_coeff F h (R.dual i) hdi
      rw [F.d_dual, fp_eq_coeff F h i hi] at h1
      have h2 : R.N X X (R.dual i) = R.N X X i := by exact_mod_cast h1.symm
      rw [h2]
  let P : ι × Bool → Prop := fun p => p.2 = b p.1
  have hP : R'.IsSubring P := by
    refine ⟨?_, ?_, ?_⟩
    · apply hchosen
      rw [E'.dimS_unit, hunit, hφc _ h.ne_unit.symm]
      have := R.pairing X X
      rw [h.self_dual, if_pos rfl] at this
      rw [this]; simp
    · intro p hp
      apply hchosen
      rw [E'.dimS_dual, hdual, hφdual]
      have : p = (p.1, b p.1) := Prod.ext rfl hp
      rw [this, hb]
    · rintro ⟨i, β⟩ ⟨j, γ⟩ ⟨k, δ⟩ hi hj hne
      simp only [P] at hi hj ⊢
      subst hi hj
      by_contra hδ
      have : δ = !b k := by cases δ <;> cases hbk : b k <;> simp_all
      rw [this, hkey] at hne
      exact hne rfl
  have : Fact (R'.IsSubring P) := ⟨hP⟩
  let e : ι ≃ {p // P p} := chosenLiftEquiv b
  have hiso : R.IsIso (R'.sub hP) e := by
    refine ⟨?_, ?_, ?_⟩
    · intro i j k
      change R'.N (i, b i) (j, b j) (k, b k) = R.N i j k
      have := hN (i, b i) (j, b j) k
      have h0 := hkey i j k
      simp only at this
      cases hbk : b k <;> rw [hbk] at h0 <;> simp_all
    · apply Subtype.ext
      change (R.unit, b R.unit) = R'.unit
      have hu := hP.unit_mem
      simp only [P] at hu
      exact (Prod.ext hunit (by rw [hu, hunit])).symm
    · intro a
      apply Subtype.ext
      change (R.dual a, b (R.dual a)) = R'.dual (a, b a)
      have h1 := hdual (a, b a)
      have h2 := hP.dual_mem (a, b a) rfl
      exact (Prod.ext h1 (by rw [h2, h1])).symm
  exact ⟨b, hP, hiso⟩

/-- The original spherical-realizability statement follows from the concrete lift subring. -/
theorem FusionRealization.sphericalCategorifiable_of_rankOne (E : FusionRealization R)
    (F : FPDim R) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hκ : 0 < R.rankOneKappa X) : SphericalCategorifiable R := by
  classical
  obtain ⟨Pd⟩ := E.nonempty_pivData
  obtain ⟨b, hP, hiso⟩ := Pd.exists_closed_lift F h hirr hκ
  letI : Fact (Pd.R'.IsSubring (fun p => p.2 = b p.1)) := ⟨hP⟩
  exact SphericalCategorifiable.of_isIso hiso.symm
    ⟨SubSph.subSph Pd.E' (fun p => p.2 = b p.1)⟩

end AutoTQFT
