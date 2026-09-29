import SphericalRealization
import FusionSubring

/-!
Absorption and spherical dimensions for a rank-one extension.

Write `d_c = R.N X X c`, `κ = R.rankOneKappa X`, and `N = R.rankOneN X`.
The independent hypotheses are that `X` is a nonunit and that `c * X` is
supported only at `X` whenever `c ≠ X`. The unit pairing forces `X` to be
self-dual, and Frobenius reciprocity fixes the remaining coefficient as `d_c`.
The dual anti-automorphism then gives right absorption, so self-duality,
right absorption, and the coefficient equalities are proved consequences.

For a spherical realization with `dimS X ≠ 0`, absorption implies
`dimS c = d_c` for `c ≠ X`, and hence `dimS X ^ 2 = N + κ * dimS X`.
Nonvanishing of `dimS X` is an explicit hypothesis, not a result of this file.
-/

open Finset

namespace AutoTQFT

namespace FusionRingData

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- The independent ring hypotheses for a rank-one extension with distinguished
basis element `X`. Full left and right absorption, with coefficient `N X X c`,
are proved below from these fields and the fusion-ring axioms. -/
structure IsRankOneExtension (R : FusionRingData ι) (X : ι) : Prop where
  /-- The distinguished element lies outside the unit-containing complement. -/
  ne_unit : X ≠ R.unit
  /-- Left multiplication by any other basis element has no output away from `X`. -/
  absorb_left_off : ∀ c, c ≠ X → ∀ e, e ≠ X → R.N c X e = 0

/-- The coefficient `κ` of `X` in `X²`. -/
def rankOneKappa (R : FusionRingData ι) (X : ι) : ℕ := R.N X X X

/-- The sum `N = ∑_{c ≠ X} d_c²`, with `d_c := R.N X X c`. -/
def rankOneN (R : FusionRingData ι) (X : ι) : ℕ :=
  ∑ c ∈ univ.erase X, (R.N X X c) ^ 2

namespace IsRankOneExtension

variable {R : FusionRingData ι} {X : ι} (h : R.IsRankOneExtension X)

include h

/-- If `X` were not self-dual, absorption would force the unit coefficient of
`dual X * X` to be zero, contradicting the fusion-ring pairing axiom. -/
theorem self_dual : R.dual X = X := by
  by_contra hdual
  have hzero := h.absorb_left_off (R.dual X) hdual R.unit h.ne_unit.symm
  rw [R.pairing, R.dual_dual, ite_eq_left rfl] at hzero
  cases hzero

/-- Duality preserves the distinguished element and its complement. -/
theorem dual_eq_X_iff (c : ι) : R.dual c = X ↔ c = X := by
  constructor
  · intro hc
    calc
      c = R.dual (R.dual c) := (R.dual_dual c).symm
      _ = X := by rw [hc, h.self_dual]
  · rintro rfl
    exact h.self_dual

/-- Frobenius reciprocity determines the coefficient in `c * X`, even for `c = X`. -/
theorem absorb_left_coeff (c : ι) : R.N c X X = R.N X X c := by
  rw [R.frob_right c X X, h.self_dual]

/-- Frobenius reciprocity determines the coefficient in `X * c`, even for `c = X`. -/
theorem absorb_right_coeff (c : ι) : R.N X c X = R.N X X c := by
  rw [R.frob_left X c X, h.self_dual]

/-- Full left absorption: `c * X = d_c X` for `c ≠ X`. -/
theorem absorb_left (c : ι) (hc : c ≠ X) (e : ι) :
    R.N c X e = if e = X then R.N X X c else 0 := by
  by_cases he : e = X
  · subst e
    rw [ite_eq_left rfl]
    exact h.absorb_left_coeff c
  · rw [ite_eq_right he]
    exact h.absorb_left_off c hc e he

/-- Full right absorption follows from left absorption by the dual anti-automorphism. -/
theorem absorb_right (c : ι) (hc : c ≠ X) (e : ι) :
    R.N X c e = if e = X then R.N X X c else 0 := by
  by_cases he : e = X
  · subst e
    rw [ite_eq_left rfl]
    exact h.absorb_right_coeff c
  · rw [ite_eq_right he, R.dual_anti_mult X c e, h.self_dual]
    exact h.absorb_left_off (R.dual c) (fun hc' => hc ((h.dual_eq_X_iff c).1 hc'))
      (R.dual e) (fun he' => he ((h.dual_eq_X_iff e).1 he'))

/-- The complement `K = B \ {X}` of the distinguished element is a fusion subring: it contains
the unit, is closed under duality (`dual_eq_X_iff`), and is closed under fusion, since for
`c, c' ≠ X` Frobenius reciprocity gives `N_{c c'}^X = N_{X c'^*}^{c}`, which vanishes by
absorption. -/
theorem isSubring_compl : R.IsSubring (fun c => c ≠ X) where
  unit_mem := h.ne_unit.symm
  dual_mem c hc := fun hd => hc ((h.dual_eq_X_iff c).mp hd)
  mul_mem c c' k hc hc' hN := by
    intro hk
    rw [hk] at hN
    have hd : R.dual c' ≠ X := fun hd => hc' ((h.dual_eq_X_iff c').mp hd)
    apply hN
    rw [R.frob_right c c' X, h.absorb_right (R.dual c') hd c]
    simp [hc]

/-- The absorption coefficients are positive: for `c ≠ X`, associativity of `(c X) X = c (X X)`
at the coefficient of `c` gives `d_c² = ∑_e N_{XX}^e N_{ce}^c ≥ N_{XX}^1 N_{c1}^c = 1`. -/
theorem one_le_coeff (c : ι) (hc : c ≠ X) : 1 ≤ R.N X X c := by
  have hassoc := R.assoc c X X c
  have hL : ∑ e, R.N c X e * R.N e X c = R.N X X c * R.N X X c := by
    rw [Finset.sum_eq_single X]
    · rw [h.absorb_left_coeff c]
    · intro e _ he
      rw [h.absorb_left c hc e, ite_eq_right he, zero_mul]
    · intro habs
      exact absurd (Finset.mem_univ X) habs
  have hR : 1 ≤ ∑ e, R.N X X e * R.N c e c := by
    calc 1 = R.N X X R.unit * R.N c R.unit c := by
          rw [R.pairing, h.self_dual, ite_eq_left rfl, R.unit_right, ite_eq_left rfl]
      _ ≤ ∑ e, R.N X X e * R.N c e c :=
          Finset.single_le_sum (f := fun e => R.N X X e * R.N c e c)
            (fun _ _ => Nat.zero_le _) (Finset.mem_univ _)
  have hsq : 1 ≤ R.N X X c * R.N X X c := by rw [← hL, hassoc]; exact hR
  rcases Nat.eq_zero_or_pos (R.N X X c) with h0 | hpos
  · rw [h0] at hsq
    omega
  · exact hpos

end IsRankOneExtension

end FusionRingData

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R) {X : ι}

/-- A nonzero spherical dimension at `X` forces the dimensions on its complement
to equal the natural absorption coefficients. -/
theorem dimS_eq_of_absorb (h : R.IsRankOneExtension X) (hX : E.dimS X ≠ 0)
    (c : ι) (hc : c ≠ X) : E.dimS c = (R.N X X c : ℂ) := by
  apply mul_right_cancel₀ hX
  calc
    E.dimS c * E.dimS X = ∑ e, (R.N c X e : ℂ) * E.dimS e := E.dimS_mul c X
    _ = (R.N X X c : ℂ) * E.dimS X := by
      simp [h.absorb_left c hc, ite_mul]

/-- The distinguished spherical dimension satisfies `d_X² = N + κ d_X`, where
`N` is the sum of squares of the natural absorption coefficients off `X`. -/
theorem dimS_X_sq (h : R.IsRankOneExtension X) (hX : E.dimS X ≠ 0) :
    E.dimS X ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * E.dimS X := by
  have hsum : (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * E.dimS c) =
      (R.rankOneN X : ℂ) := by
    simp only [FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
    apply Finset.sum_congr rfl
    intro c hc
    rw [E.dimS_eq_of_absorb h hX c (Finset.ne_of_mem_erase hc), pow_two]
  calc
    E.dimS X ^ 2 = ∑ c, (R.N X X c : ℂ) * E.dimS c := by
      rw [pow_two, E.dimS_mul X X]
    _ = (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * E.dimS c) +
        (R.N X X X : ℂ) * E.dimS X :=
      (Finset.sum_erase_add univ (fun c => (R.N X X c : ℂ) * E.dimS c)
        (Finset.mem_univ X)).symm
    _ = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * E.dimS X := by
      rw [hsum, FusionRingData.rankOneKappa]

end SphericalRealization

end AutoTQFT

#print axioms AutoTQFT.FusionRingData.IsRankOneExtension
#print axioms AutoTQFT.FusionRingData.rankOneKappa
#print axioms AutoTQFT.FusionRingData.rankOneN
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.self_dual
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.dual_eq_X_iff
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.absorb_left_coeff
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.absorb_right_coeff
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.absorb_left
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.absorb_right
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.isSubring_compl
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.one_le_coeff
#print axioms AutoTQFT.SphericalRealization.dimS_eq_of_absorb
#print axioms AutoTQFT.SphericalRealization.dimS_X_sq
