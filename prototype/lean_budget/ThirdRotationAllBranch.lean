import ThirdRotationBridge
import ThirdRotationGeneral
import NearGroupBetaSymm
import ThirdRotationBlocks

/-!
# The unconditional third-rotation exclusion (every character branch)

For a spherical realization `E` of a pointed rank-one extension with irrational `d`, this file
discharges the two hypotheses of `no_trivial_branch_of_two` (`ThirdRotationBridge.lean`):

* **(a) non-degeneracy** (`betaC_nondeg`): the commutation pairing `betaC` of the strand actions
  on `Hom(𝟙, ρ^{⊗3})` *is* the Heisenberg bicharacter `β = F^{gρk}_ρ` (`betaC_eq_betaM`, by
  definition), which is symmetric (`betaM_symm`) and non-degenerate (`betaM_nondeg`), see
  `NearGroupBetaSymm.lean`;
* **(b) the branch condition** is not needed any more: the strand actions, the pairing and the
  indicator rotation `E^{(3)}_ρ` form a `ThirdRot.GenData` (`exists_genData`; the rotation
  covariance `R⁻¹ V_g R = U_g` is `rot_gam23`), and `ThirdRot.GenData.trace_form` treats all
  character branches at once.

**Main theorem** (`no_pointed_of_two`). There is no spherical realization of a pointed rank-one
extension with irrational `d`, `κ = N k`, `k > 0`, `N ≡ 2 (mod 3)` and `3 ∣ k`.

`no_trivial_branch_of_two'` recovers the earlier conditional statement as a special case.

**The `N ≡ 1 (mod 3)` constraints.** `ν₃(X) = 0` if `3 ∣ k` (`fsInd_three_X_of_one_dvd`) and
`ν₃(X) = k` if `3 ∤ k` (`fsInd_three_X_of_one_not_dvd`). With the canonical decomposition of
`Hom(𝟙, ρ^{⊗3})` into character branches (joint eigenspaces of the defects `A(g)`,
`ThirdRotationBlocks.lean`): `pointed_one_blocks_full` — if `3 ∤ k`, every block has
`N · tr(E^{(3)}_ρ | block) = dim block` (every block trace is `1`); `pointed_one_blocks_zero` —
if `3 ∣ k`, the phase multiplicities of the blocks have equal totals over the three phases.

Calibration: `Z/3 + 6` has `N = 3`; every statement here assumes `N ≡ 1` or `N ≡ 2 (mod 3)`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

namespace SphericalRealization

variable (E : SphericalRealization R) (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X
local notation "K" => {c : ι // c ≠ X}

/-- The commutation pairing of the strand actions is the Heisenberg bicharacter `F^{gρk}_ρ`. -/
theorem betaC_eq_betaM : betaC E h hpt = E.betaM h hpt := rfl

/-- **The commutation pairing is symmetric.** -/
theorem betaC_symm (g g' : K) : betaC E h hpt g g' = betaC E h hpt g' g :=
  E.betaM_symm h hpt g g'

include h hpt in
/-- **Hypothesis (i) of `no_trivial_branch_of_two` holds**: the commutation pairing is
non-degenerate (irrational `d`). -/
theorem betaC_nondeg (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∀ g, g ≠ uK h → ∃ g', betaC E h hpt g g' ≠ 1 :=
  E.betaM_nondeg h hpt hirr

/-- **The categorical third-rotation datum, every branch.** The strand actions `γ'_{12}`,
`γ'_{23}` of `K` on `Hom(𝟙, ρ^{⊗3})`, the pairing `betaC` and the indicator rotation `E^{(3)}_ρ`
form a `ThirdRot.GenData` (no branch hypothesis). -/
def genData (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    letI := kGroup E h hpt hirr
    ThirdRot.GenData (𝟙_ E.C ⟶ tpow ρ 3) K :=
  letI := kGroup E h hpt hirr
  have hmuc : ∀ a b, E.mu h hpt a b = E.mu h hpt b a := fun a b =>
    AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) a b
  { v0 := act12 E h hpt
    v1 := act23 E h hpt
    β := betaC E h hpt
    w := E.fsEndLinear ρ 2
    v0_zero := by
      ext f; exact comp_unit_aux E (gam12 E h hpt (uK h)) (gam12_unit E h hpt) f
    v0_add := by
      intro a b; ext f
      change f ≫ gam12 E h hpt (E.mu h hpt a b) = (f ≫ gam12 E h hpt b) ≫ gam12 E h hpt a
      rw [hmuc a b]
      exact comp_mul_aux E _ _ _ (gam12_comp E h hpt b a) f
    v1_zero := by
      ext f; exact comp_unit_aux E (gam23 E h hpt (uK h)) (gam23_unit E h hpt) f
    v1_add := by
      intro a b; ext f
      change f ≫ gam23 E h hpt (E.mu h hpt a b) = (f ≫ gam23 E h hpt b) ≫ gam23 E h hpt a
      rw [hmuc a b]
      exact comp_mul_aux E _ _ _ (gam23_comp E h hpt b a) f
    comm := by
      intro g g'; ext f
      change (f ≫ gam12 E h hpt g') ≫ gam23 E h hpt g =
        betaC E h hpt g' g • ((f ≫ gam23 E h hpt g) ≫ gam12 E h hpt g')
      exact comm_aux E _ _ _ _ _ (gam12_gam23_comm E h hpt g g') f
    w_cube := fsEndLinear_cube E
    w_v1 := by
      intro g; ext f
      simp only [act12_apply, act23_apply, Module.End.mul_apply]
      exact rot_gam23 E h hpt g f
    β_symm := betaC_symm E h hpt
    nondeg := betaC_nondeg E h hpt hirr }

theorem genData_w (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    letI := kGroup E h hpt hirr
    (genData E h hpt hirr).w = E.fsEndLinear ρ 2 := rfl

include h hpt in
theorem exists_genData (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    letI := kGroup E h hpt hirr
    ∃ D : ThirdRot.GenData (𝟙_ E.C ⟶ tpow ρ 3) K, D.w = E.fsEndLinear ρ 2 :=
  ⟨genData E h hpt hirr, rfl⟩

include hpt in
theorem card_K_eq : Fintype.card K = R.rankOneN X := by
  rw [Fintype.card_subtype, Finset.filter_ne',
    ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]

include h hpt in
/-- **The third-rotation exclusion, all character branches (unconditional).** There is no
spherical realization of a pointed rank-one extension with irrational `d`, `κ = N k`, `k > 0`,
`N ≡ 2 (mod 3)` and `3 ∣ k`. -/
theorem no_pointed_of_two (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ) (hk0 : 0 < k)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 2) (h3k : 3 ∣ k) :
    False := by
  let _ := kGroup E h hpt hirr
  obtain ⟨D, hD⟩ := exists_genData E h hpt hirr
  have hcard := card_K_eq hpt
  have hfin := E.finrank_unit_tpow_three h
  have hpos : 0 < finrank ℂ (𝟙_ E.C ⟶ tpow (E.S X) 3) := by
    rw [hfin, hk]; exact Nat.mul_pos (by omega) hk0
  have : Nontrivial (𝟙_ E.C ⟶ tpow (E.S X) 3) := Module.nontrivial_of_finrank_pos hpos
  have hν := E.fsInd_three_X_of_two h hirr k hk hN h3k
  have htr : LinearMap.trace ℂ _ D.w = k := by rw [hD]; exact hν
  refine D.false_of_two (by rw [hcard]; exact hN) ?_
  rw [htr, hcard, hfin, hk]
  push_cast
  ring

include h hpt in
/-- The earlier conditional statement, now with both hypotheses superfluous. -/
theorem no_trivial_branch_of_two' (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk0 : 0 < k) (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 2)
    (h3k : 3 ∣ k) : False :=
  no_trivial_branch_of_two E h hpt hirr k hk0 hk hN h3k (betaC_nondeg E h hpt hirr) (fun _ => 1)
    (fun _ _ _ _ => (no_pointed_of_two E h hpt hirr k hk0 hk hN h3k).elim)

/-! ### `N ≡ 1 (mod 3)` -/

theorem three_not_dvd_disc_of_one {N k : ℕ} (hN : N % 3 = 1) :
    ¬ 3 ∣ N * ((N * k) ^ 2 + 4 * N) := by
  intro hd
  rcases (Nat.Prime.dvd_mul Nat.prime_three).mp hd with h1 | h1
  · omega
  · have h0 := Nat.mod_eq_zero_of_dvd h1
    have hk3 : k % 3 = 0 ∨ k % 3 = 1 ∨ k % 3 = 2 := by omega
    rcases hk3 with hk3 | hk3 | hk3 <;> simp [Nat.add_mod, Nat.mul_mod, Nat.pow_mod, hN, hk3] at h0

include h in
/-- `ν₃(X) = 0` when `N ≡ 1 (mod 3)` and `3 ∣ k`. -/
theorem fsInd_three_X_of_one_dvd (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 1) (h3k : 3 ∣ k) :
    E.fsInd 3 X = 0 := by
  have : Fact (Nat.Prime 3) := ⟨Nat.prime_three⟩
  have hpN : ¬ 3 ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) := by
    rw [hk]; exact three_not_dvd_disc_of_one hN
  refine (E.fsInd_prime_X h hirr k hk 3 (by norm_num) hpN).1 ?_
  have hmod : (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) % 3 = 1 := by
    rw [hk]
    have : k % 3 = 0 := Nat.mod_eq_zero_of_dvd h3k
    simp [Nat.add_mod, Nat.mul_mod, Nat.pow_mod, hN, this]
  have hz : (((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ)) % 3 = 1 := by
    exact_mod_cast hmod
  rw [show (3 - 1) / 2 = 1 from rfl, pow_one]
  omega

include h in
/-- `ν₃(X) = k` when `N ≡ 1 (mod 3)` and `3 ∤ k`. -/
theorem fsInd_three_X_of_one_not_dvd (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 1) (h3k : ¬ 3 ∣ k) :
    E.fsInd 3 X = k := by
  have : Fact (Nat.Prime 3) := ⟨Nat.prime_three⟩
  have hpN : ¬ 3 ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) := by
    rw [hk]; exact three_not_dvd_disc_of_one hN
  refine (E.fsInd_prime_X h hirr k hk 3 (by norm_num) hpN).2 ?_
  have hmod : (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) % 3 = 2 := by
    rw [hk]
    have : k % 3 = 1 ∨ k % 3 = 2 := by omega
    rcases this with h1 | h1 <;> simp [Nat.add_mod, Nat.mul_mod, Nat.pow_mod, hN, h1]
  have hz : (((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ)) % 3 = 2 := by
    exact_mod_cast hmod
  rw [show (3 - 1) / 2 = 1 from rfl, pow_one]
  omega

include h hpt in
/-- **`N ≡ 1 (mod 3)`, `3 ∤ k`: every block trace is `1`.** For the canonical decomposition of
`Hom(𝟙, ρ^{⊗3})` into the joint eigenspaces of the defects `A(g)` (the character branches),
`N · tr(E^{(3)}_ρ | block) = dim block` for every block. -/
theorem pointed_one_blocks_full (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 1) (h3k : ¬ 3 ∣ k) :
    letI := kGroup E h hpt hirr
    ∀ χ : K → ℂ, (R.rankOneN X : ℂ) * LinearMap.trace ℂ _
        ((genData E h hpt hirr).w.restrict ((genData E h hpt hirr).mapsTo_blk_w χ)) =
      (finrank ℂ ((genData E h hpt hirr).blk χ) : ℂ) := by
  let _ := kGroup E h hpt hirr
  have hcard := card_K_eq hpt
  have hfin := E.finrank_unit_tpow_three h
  have hν := E.fsInd_three_X_of_one_not_dvd h hirr k hk hN h3k
  have htr : LinearMap.trace ℂ _ (genData E h hpt hirr).w = k := hν
  intro χ
  rw [← hcard]
  refine (genData E h hpt hirr).blocks_of_one_full (by rw [hcard]; exact hN) ?_ χ
  rw [htr, hcard, hfin, hk]
  push_cast
  ring

include h hpt in
/-- **`N ≡ 1 (mod 3)`, `3 ∣ k`: equal phase multiplicities.** For the canonical decomposition of
`Hom(𝟙, ρ^{⊗3})` into character branches, the phase multiplicities `p_χ(j)` of the blocks
(`tr(E^{(3)}_ρ | blk χ) = ∑_j p_χ(j) ω^j`, `N ∑_j p_χ(j) = dim blk χ`) have equal totals over the
three phases. -/
theorem pointed_one_blocks_zero (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 1)
    (h3k : 3 ∣ k) {ω : ℂ} (hω : IsPrimitiveRoot ω 3) :
    letI := kGroup E h hpt hirr
    ∃ p : (K → ℂ) → Fin 3 → ℕ,
      (∀ χ, R.rankOneN X * ∑ j, p χ j = finrank ℂ ((genData E h hpt hirr).blk χ) ∧
        LinearMap.trace ℂ _
          ((genData E h hpt hirr).w.restrict ((genData E h hpt hirr).mapsTo_blk_w χ)) =
          ∑ j : Fin 3, (p χ j : ℂ) * ω ^ (j : ℕ)) ∧
      ∑ χ ∈ (genData E h hpt hirr).blk_finite.toFinset, p χ 0 =
        ∑ χ ∈ (genData E h hpt hirr).blk_finite.toFinset, p χ 2 ∧
      ∑ χ ∈ (genData E h hpt hirr).blk_finite.toFinset, p χ 1 =
        ∑ χ ∈ (genData E h hpt hirr).blk_finite.toFinset, p χ 2 := by
  let _ := kGroup E h hpt hirr
  have hcard := card_K_eq hpt
  have hν := E.fsInd_three_X_of_one_dvd h hirr k hk hN h3k
  have htr : LinearMap.trace ℂ _ (genData E h hpt hirr).w = 0 := hν
  rw [← hcard]
  exact (genData E h hpt hirr).blocks_of_one_zero (by rw [hcard]; exact hN) hω htr

end SphericalRealization

end AutoTQFT
