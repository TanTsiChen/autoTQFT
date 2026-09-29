import SphericalBudget

/-!
# The sharp form of the budget (Theorem 3.19)

For a rank-one extension `R(K, κ)` with `N = FPdim K`, Theorem 3.9 in the rank-one
vocabulary says that the budget holds iff `κ ≤ 3N - rank K`. Since `1 ≤ rank K ≤ N`
(the unit lies in `K`; every `d_c ≥ 1`), a divisibility `κ = N k` sharpens this to
`κ ≤ 2N`, i.e. `k ≤ 2`: the budget fails iff `k ≥ 3`.

Dong–Schopieray Lemma 4.3 (`N ∣ κ` for near-integral fusion categories with irrational
global dimension) enters only as a named hypothesis `hDS`. With it, the budget
conjecture is equivalent to the sharp statement `κ ≤ 2N` for every categorifiable
rank-one extension with irrational `d_X` (Theorem 3.19); the implication from the sharp
statement to the conjecture needs no divisibility.

`SphericalRealization.dimS_not_rational` transfers irrationality of the FP dimension to
the spherical dimension of `X` (both are roots of `x² = N + κ x`), which is the
hypothesis of the even-parity bridge.
-/

open Finset

namespace AutoTQFT

namespace FusionRingData

variable {ι : Type*} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

/-- `rank K = rank R - 1`. -/
theorem IsRankOneExtension.card_erase (_h : R.IsRankOneExtension X) :
    (univ.erase X).card = R.rank - 1 := by
  rw [card_erase_of_mem (mem_univ X), card_univ]
  rfl

/-- `rank K ≤ N = ∑_{c ∈ K} d_c²`, since every `d_c ≥ 1`. -/
theorem IsRankOneExtension.rank_sub_one_le_rankOneN (h : R.IsRankOneExtension X) :
    R.rank - 1 ≤ R.rankOneN X := by
  rw [← h.card_erase, FusionRingData.rankOneN, card_eq_sum_ones]
  refine sum_le_sum fun c hc => ?_
  have h1 := h.one_le_coeff c (ne_of_mem_erase hc)
  nlinarith

/-- `1 ≤ rank K`: the unit lies in `K`. -/
theorem IsRankOneExtension.one_le_rank_sub_one (h : R.IsRankOneExtension X) :
    1 ≤ R.rank - 1 := by
  rw [← h.card_erase]
  exact card_pos.2 ⟨R.unit, mem_erase.2 ⟨h.ne_unit.symm, mem_univ _⟩⟩

/-- `N ≥ 1`. -/
theorem IsRankOneExtension.one_le_rankOneN (h : R.IsRankOneExtension X) :
    1 ≤ R.rankOneN X :=
  h.one_le_rank_sub_one.trans h.rank_sub_one_le_rankOneN

end FusionRingData

namespace FPDim

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} (F : FPDim R) {X : ι}

/-- The FP dimension of `X` satisfies the dimension quadratic `d_X² = N + κ d_X`. -/
theorem d_X_quadratic (h : R.IsRankOneExtension X) :
    F.d X ^ 2 = (R.rankOneN X : ℝ) + (R.rankOneKappa X : ℝ) * F.d X := by
  have hmul := F.mul X X
  rw [← add_sum_erase _ _ (mem_univ X)] at hmul
  rw [sq, hmul, ← F.sum_sq_erase_eq_rankOneN h, FusionRingData.rankOneKappa]
  have : ∑ c ∈ univ.erase X, (R.N X X c : ℝ) * F.d c = ∑ c ∈ univ.erase X, F.d c ^ 2 :=
    sum_congr rfl fun c hc => by rw [F.d_eq_coeff h c (ne_of_mem_erase hc), sq]
  rw [this]
  ring

/-- **Theorem 3.19, ring level.** For a rank-one extension with `κ = N k`, the budget fails
iff `k ≥ 3` (from `κ ≤ 3N - rank K` and `1 ≤ rank K ≤ N`). -/
theorem rankOne_not_budget_iff_three_le (h : R.IsRankOneExtension X) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) :
    ¬ MultiplicityBudget R F ↔ 3 ≤ k := by
  rw [F.rankOne_not_budget_iff h, hk]
  have h1 := h.rank_sub_one_le_rankOneN
  have h2 := h.one_le_rank_sub_one
  constructor
  · intro hle
    by_contra hlt
    push Not at hlt
    have : R.rankOneN X * k ≤ R.rankOneN X * 2 := Nat.mul_le_mul_left _ (by omega)
    omega
  · intro hk3
    have : R.rankOneN X * 3 ≤ R.rankOneN X * k := Nat.mul_le_mul_left _ hk3
    omega

/-- The sharp form: with `κ = N k`, the budget holds iff `k ≤ 2`. -/
theorem rankOne_budget_iff_le_two (h : R.IsRankOneExtension X) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) :
    MultiplicityBudget R F ↔ k ≤ 2 := by
  have hiff := F.rankOne_not_budget_iff_three_le h k hk
  constructor
  · intro hb
    by_contra hgt
    exact hiff.mpr (by omega) hb
  · intro hk2
    by_contra hviol
    have := hiff.mp hviol
    omega

/-- The sharp form with divisibility: `N ∣ κ` gives `budget ↔ κ ≤ 2N`. -/
theorem rankOne_budget_iff_kappa_le (h : R.IsRankOneExtension X)
    (hdvd : R.rankOneN X ∣ R.rankOneKappa X) :
    MultiplicityBudget R F ↔ R.rankOneKappa X ≤ 2 * R.rankOneN X := by
  obtain ⟨k, hk⟩ := hdvd
  rw [F.rankOne_budget_iff_le_two h k hk, hk]
  have hN := h.one_le_rankOneN
  constructor
  · intro hk2
    calc R.rankOneN X * k ≤ R.rankOneN X * 2 := Nat.mul_le_mul_left _ hk2
      _ = 2 * R.rankOneN X := mul_comm _ _
  · intro hle
    by_contra hgt
    push Not at hgt
    have : R.rankOneN X * 3 ≤ R.rankOneN X * k := Nat.mul_le_mul_left _ hgt
    omega

end FPDim

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

/-- Irrationality transfers from the FP dimension to the spherical dimension of `X`: both
are roots of `x² = N + κ x`, so a rational spherical dimension `q` would make
`d_X ∈ {q, κ - q}` rational. -/
theorem dimS_not_rational (E : SphericalRealization R) (F : FPDim R)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) :
    E.dimS X ∉ Set.range (algebraMap ℚ ℂ) := by
  rintro ⟨q, hq⟩
  rw [eq_ratCast] at hq
  have hd := E.dimS_X_quadratic h
  rw [← hq] at hd
  have hq2 : (q : ℝ) ^ 2 = (R.rankOneN X : ℝ) + (R.rankOneKappa X : ℝ) * q := by
    have h1 : ((q ^ 2 : ℚ) : ℂ) = ((R.rankOneN X + R.rankOneKappa X * q : ℚ) : ℂ) := by
      push_cast
      exact hd
    have h2 : (q ^ 2 : ℚ) = R.rankOneN X + R.rankOneKappa X * q := by exact_mod_cast h1
    exact_mod_cast h2
  have hquad := F.d_X_quadratic h
  have hprod : (F.d X - q) * (F.d X - ((R.rankOneKappa X : ℝ) - q)) = 0 := by
    linear_combination hquad - hq2
  rcases mul_eq_zero.mp hprod with h0 | h0
  · exact hirr ⟨q, by linarith⟩
  · exact hirr ⟨(R.rankOneKappa X : ℚ) - q, by push_cast; linarith⟩

end SphericalRealization

/-- **Theorem 3.19**, conditional on Dong–Schopieray Lemma 4.3 as the named hypothesis
`hDS` (`N ∣ κ` for every categorifiable rank-one extension with irrational `d_X`): the
budget conjecture is equivalent to the sharp bound `κ ≤ 2N` for every such ring. -/
theorem conjecture_iff_sharp
    (hDS : ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) (F : FPDim R) (X : ι),
      Categorifiable R → R.IsRankOneExtension X → Irrational (F.d X) →
        R.rankOneN X ∣ R.rankOneKappa X) :
    Conjecture ↔
      ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) (F : FPDim R) (X : ι),
        Categorifiable R → R.IsRankOneExtension X → Irrational (F.d X) →
          R.rankOneKappa X ≤ 2 * R.rankOneN X := by
  constructor
  · intro hC ι _ _ R F X hcat h hirr
    exact (F.rankOne_budget_iff_kappa_le h (hDS ι R F X hcat h hirr)).mp (hC ι R hcat F)
  · intro hsharp ι _ _ R hcat F
    by_contra hviol
    obtain ⟨X, h, -, hle, hirr⟩ := F.violation_isRankOneExtension hviol
    have := hsharp ι R F X hcat h hirr
    omega

/-- The unconditional half: the sharp bound for categorifiable rank-one extensions with
irrational `d_X` implies the budget conjecture (no divisibility needed). -/
theorem conjecture_of_sharp
    (hsharp : ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) (F : FPDim R)
      (X : ι), Categorifiable R → R.IsRankOneExtension X → Irrational (F.d X) →
        R.rankOneKappa X ≤ 2 * R.rankOneN X) :
    Conjecture := by
  intro ι _ _ R hcat F
  by_contra hviol
  obtain ⟨X, h, -, hle, hirr⟩ := F.violation_isRankOneExtension hviol
  have := hsharp ι R F X hcat h hirr
  omega

end AutoTQFT

#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.rank_sub_one_le_rankOneN
#print axioms AutoTQFT.FusionRingData.IsRankOneExtension.one_le_rank_sub_one
#print axioms AutoTQFT.FPDim.d_X_quadratic
#print axioms AutoTQFT.FPDim.rankOne_not_budget_iff_three_le
#print axioms AutoTQFT.FPDim.rankOne_budget_iff_le_two
#print axioms AutoTQFT.FPDim.rankOne_budget_iff_kappa_le
#print axioms AutoTQFT.SphericalRealization.dimS_not_rational
#print axioms AutoTQFT.conjecture_iff_sharp
#print axioms AutoTQFT.conjecture_of_sharp
