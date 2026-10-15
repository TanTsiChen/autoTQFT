import CentreDataEvenShare
import InductionCounting
import IndicatorCongruence

/-!
# Odd `N`: separation of the twists by order, and the forced modulus

For even centre data `D` of a spherical rank-one extension, write `x = dim X`.

* `nu_X_eq_dim_of_twist_pow` (**forced modulus**): if `n` annihilates every twist of `Z(C)`,
  then `ν_n(X) = x`. With `ν = fsInd` (`fsInd_eq_sum_roots`) this puts `x` in `ℚ(ζ_n)`
  (`dimS_mem_adjoin_of_twist_pow`), so the true twist exponent `n` must be a modulus for
  `ℚ(√s)`.
* `pure_moment` (**the 2-part restricted moments**): if every centre simple with `a_Z ≠ 0` has
  `θ_Z^m = 1`, then for every `j` with `m ∣ j`,
  `(2x − κ)(ν_j(X) − x) = ∑_{a_Z = 0} (θ_Z^j − 1) b_Z²`:
  only pure-`X` simples contribute.
* `exists_oddN_twoPart`: for odd `N`, twist sharing (`centreDataEven_exists_share`) supplies an
  **odd** such `m ∣ M` (Cauchy for `Z(K)`, `dim K = N` odd). Hence every simple with an
  even-order twist is pure-`X`, and the moments at multiples of the odd part of `M` only see the
  pure-`X` simples.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- **Forced modulus.** If `n` annihilates every twist of the centre, then `ν_n(X) = dim X`. -/
theorem nu_X_eq_dim_of_twist_pow {n : ℕ} (hn : ∀ z, D.θ z ^ n = 1) :
    D.ν n X = E.dimS X := by
  have hD0 := E.globalDim_ne_zero'
  have h1 := D.ns n X
  have h0 := D.ns 0 X
  simp only [hn, pow_zero] at h1 h0
  rw [D.ν0] at h0
  exact mul_left_cancel₀ hD0 (h1.trans h0.symm)

/-- **Moments at multiples of `m` see only pure-`X` simples.** If every centre simple with
`a_Z ≠ 0` has `θ_Z^m = 1`, then for `m ∣ j`,
`(2x − κ)(ν_j(X) − x) = ∑_{a_Z = 0} (θ_Z^j − 1) b_Z²`. -/
theorem pure_moment (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {m : ℕ}
    (hshare : ∀ z, D.a z ≠ 0 → D.θ z ^ m = 1) {j : ℕ} (hj : m ∣ j) :
    (2 * E.dimS X - (R.rankOneKappa X : ℂ)) * (D.ν j X - E.dimS X) =
      ∑ z ∈ univ.filter (fun z => D.a z = 0), (D.θ z ^ j - 1) * D.b z ^ 2 := by
  set x := E.dimS X with hxdef
  have hx0 : x ≠ 0 := fun h0 => hirr ⟨0, by rw [map_zero, h0]⟩
  have hq : x ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * x := E.dimS_X_quadratic h
  have h1 := D.ns j X
  have h0 := D.ns 0 X
  rw [D.ν0, E.dimS_sq_sum_rankOne h] at h0
  rw [E.dimS_sq_sum_rankOne h] at h1
  have key : ((R.rankOneN X : ℂ) + x ^ 2) * (D.ν j X - x) =
      x * ∑ z ∈ univ.filter (fun z => D.a z = 0), (D.θ z ^ j - 1) * D.b z ^ 2 := by
    rw [mul_sub, h1, h0, ← sum_sub_distrib, mul_sum, sum_filter]
    refine sum_congr rfl fun z _ => ?_
    rw [D.dim_eq_a_add_b h z]
    have hb : (D.mult z X : ℂ) = D.b z := rfl
    rw [hb]
    split_ifs with ha
    · rw [ha]; ring
    · have : D.θ z ^ j = 1 := by
        obtain ⟨t, rfl⟩ := hj
        rw [pow_mul, hshare z ha, one_pow]
      rw [this]; ring
  apply mul_left_cancel₀ hx0
  rw [← key]
  linear_combination (D.ν j X - x) * hq

/-- With twist sharing for `m`, a centre simple whose twist is not annihilated by `m` is
pure-`X`. -/
theorem a_eq_zero_of_twist_pow_ne_one {m : ℕ} (hshare : ∀ z, D.a z ≠ 0 → D.θ z ^ m = 1)
    {z : D.Z} (hz : D.θ z ^ m ≠ 1) : D.a z = 0 := by
  by_contra ha
  exact hz (hshare z ha)

end CentreDataEven

namespace SphericalRealization

variable (E)

/-- **Forced modulus, field form.** If `n > 0` annihilates every twist of the centre data
whose indicators are the Frobenius–Schur indicators, then `dim X` lies in `ℚ(ζ_n)`. -/
theorem dimS_mem_adjoin_of_twist_pow (D : CentreDataEven E X) (hDν : D.ν = E.fsInd)
    {n : ℕ} (hn0 : 0 < n) (hn : ∀ z, D.θ z ^ n = 1) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ n) :
    E.dimS X ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ) := by
  have hNeZ : NeZero n := ⟨hn0.ne'⟩
  have h1 := D.nu_X_eq_dim_of_twist_pow hn
  rw [hDν] at h1
  obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
  obtain ⟨S, hS, hsum⟩ := E.fsInd_eq_sum_roots k X
  rw [← h1, hsum]
  refine multiset_sum_mem S fun z hz => ?_
  obtain ⟨i, -, hi⟩ := hζ.eq_pow_of_pow_eq_one (hS z hz)
  rw [← hi]
  exact pow_mem (IntermediateField.mem_adjoin_simple_self ℚ ζ) _

/-- **Odd `N`: separation by twist order.** For odd `N` there is even centre data with the
Frobenius–Schur indicators and an **odd** `m ∣ M` such that every centre simple with
`a_Z ≠ 0` satisfies `θ_Z^m = 1` (so every simple whose twist has even order is pure-`X`), and
for every `j` with `m ∣ j`, `(2x − κ)(ν_j(X) − x) = ∑_{a_Z = 0} (θ_Z^j − 1) b_Z²`. -/
theorem exists_oddN_twoPart (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {c s : ℕ}
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (hs : Squarefree s)
    (hodd : Odd (R.rankOneN X)) :
    ∃ D : CentreDataEven E X, D.ν = E.fsInd ∧ D.s = s ∧
      ∃ m : ℕ, Odd m ∧ m ∣ D.M ∧ (∀ z, D.a z ≠ 0 → D.θ z ^ m = 1) ∧
        ∀ j, m ∣ j →
          (2 * E.dimS X - (R.rankOneKappa X : ℂ)) * (E.fsInd j X - E.dimS X) =
            ∑ z ∈ Finset.univ.filter (fun z => D.a z = 0), (D.θ z ^ j - 1) * D.b z ^ 2 := by
  classical
  obtain ⟨D, hDν, hDs, -, MK, hMKM, hMKp, hθK, hshare⟩ :=
    E.centreDataEven_exists_share h hirrd hcs hs
  have hMK0 : MK ≠ 0 := by
    rintro rfl
    exact NeZero.ne D.M (Nat.eq_zero_of_zero_dvd hMKM)
  have hMKodd : Odd MK := by
    rcases Nat.even_or_odd MK with he | ho
    · exfalso
      have h2 := hMKp 2 Nat.prime_two (even_iff_two_dvd.mp he)
      exact (Nat.not_even_iff_odd.mpr hodd) (even_iff_two_dvd.mpr h2)
    · exact ho
  have hsh : ∀ z, D.a z ≠ 0 → D.θ z ^ MK = 1 := by
    intro z hz
    obtain ⟨y, hy⟩ := hshare z hz
    rw [hy, hθK y]
  refine ⟨D, hDν, hDs, MK, hMKodd, hMKM, hsh, fun j hj => ?_⟩
  have := D.pure_moment h hirrd hsh hj
  rw [hDν] at this
  convert this using 2

end SphericalRealization

end AutoTQFT
