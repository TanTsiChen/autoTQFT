import FrobeniusCongruence
import UnitMoments
import CauchyCentre
import CentreDataEvenFS

/-!
# The prime indicators `ν_p(X)` of the distinguished simple, unconditionally

`nu_unit_X` (`UnitMoments.lean`) shows that for every `u` prime to the twist modulus, `ν_u(X)` is
`0` or `k` according to whether `σ_u : ζ ↦ ζ^u` fixes `d = dim X` or exchanges it with `κ - d`.
Here the Galois action is decided explicitly for odd primes, using the Frobenius congruence
(`FrobeniusCongruence.lean`) and the Cauchy prime-support of the twist modulus
(`hM_cauchy`). Write `Δ = κ² + 4N` (so `(2d - κ)² = Δ`).

**Theorem** (`CentreDataEven.nu_prime_X`). Let `p` be an odd prime with `p ∤ N (κ² + 4N)`. Then
* if `Δ^{(p-1)/2} ≡ 1 (mod p)` (`Δ` a quadratic residue), `ν_p(X) = 0`;
* if `Δ^{(p-1)/2} ≡ -1 (mod p)` (`Δ` a non-residue), `ν_p(X) = k`.

(This is the lemma `unit_indicator_from_centre_moments` of `NONLINEAR_INDICATORS.tex` together
with the quadratic-character computation of `σ_p` on `√Δ`; both inputs are now formal.)

`fsInd_prime_X` restates it for the Frobenius–Schur indicators `E.fsInd p X` themselves, for an
arbitrary spherical realization (via `centreDataEven_exists_fs`).
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

/-- **The prime indicators of `X`.** For an odd prime `p ∤ N (κ² + 4N)`, with `Δ = κ² + 4N`:
`ν_p(X) = 0` if `p ∣ Δ^{(p-1)/2} - 1` and `ν_p(X) = k` if `p ∣ Δ^{(p-1)/2} + 1`. -/
theorem nu_prime_X (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (p : ℕ) [hp : Fact p.Prime] (hp2 : p ≠ 2)
    (hpN : ¬ p ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)) :
    (((p : ℤ) ∣ ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) ^ ((p - 1) / 2) - 1) →
        D.ν p X = 0) ∧
      (((p : ℤ) ∣ ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) ^ ((p - 1) / 2) + 1) →
        D.ν p X = D.k) := by
  classical
  set K := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  have : IsCyclotomicExtension {D.M} ℚ K := D.toCentreData.cyclotomic
  -- `p` is prime to the modulus
  have hcop : Nat.Coprime p D.M := by
    rw [Nat.Prime.coprime_iff_not_dvd hp.out]
    intro hpM
    exact hpN (D.hM_cauchy p hp.out hpM)
  obtain ⟨σ, hσ⟩ := exists_aut_pow_of_coprime (F := K) D.M hcop
  set ζK : K := ⟨D.ζ, IntermediateField.mem_adjoin_simple_self ℚ D.ζ⟩
  have hζK : IsPrimitiveRoot ζK D.M := by
    rw [← IsPrimitiveRoot.coe_submonoidClass_iff]
    exact D.hζ
  have hσζ : σ ζK = ζK ^ p := hσ ζK (Subtype.ext (by simpa using D.hζ.pow_eq_one))
  -- `y = 2 d - κ`
  set Δn : ℕ := R.rankOneKappa X ^ 2 + 4 * R.rankOneN X with hΔn
  set y : K := 2 * D.dF - (R.rankOneKappa X : K)
  have hyint : IsIntegral ℤ y := by
    have h1 : IsIntegral ℤ D.dF := by
      have hinj : Function.Injective ((K.val).toRingHom.toIntAlgHom : K →ₐ[ℤ] ℂ) :=
        (K.val).toRingHom.injective
      rw [← isIntegral_algHom_iff _ hinj]
      exact E.isIntegral_dimS X
    exact ((isIntegral_algebraMap (x := (2 : ℤ))).mul h1).sub isIntegral_algebraMap
  have hyΔ : y ^ 2 = ((Δn : ℤ) : K) := by
    apply Subtype.ext
    have hq := E.dimS_X_quadratic h
    simp only [y, hΔn]
    push_cast
    have : ((D.dF : K) : ℂ) = E.dimS X := rfl
    have h2 : ((2 : K) : ℂ) = 2 := map_ofNat K.val 2
    have h4 : ((4 : K) : ℂ) = 4 := map_ofNat K.val 4
    rw [this, h2]
    try rw [h4]
    linear_combination 4 * hq
  have hpΔ : ¬ (p : ℤ) ∣ (Δn : ℤ) := by
    intro hd
    apply hpN
    exact dvd_mul_of_dvd_right (Int.natCast_dvd_natCast.mp hd) _
  have hfix := D.nu_unit_X h hN hirr hcop σ hσ
  have hexch : ∀ ε : ℤ, σ y = (ε : K) * y → (p : ℤ) ∣ (Δn : ℤ) ^ ((p - 1) / 2) - ε :=
    fun ε hε => quadratic_frobenius hζK p hp2 σ hσζ hyint (Δn : ℤ) ε hyΔ hpΔ hε
  have hp_not_dvd_two : ¬ (p : ℤ) ∣ 2 := by
    intro hd
    have := Int.le_of_dvd (by norm_num) hd
    have h3 : 3 ≤ p := by
      rcases hp.out.eq_two_or_odd with h' | h'
      · exact absurd h' hp2
      · have := hp.out.two_le; omega
    omega
  rcases D.aut_dF h σ with hs | hs
  · -- `σ` fixes `d`
    have hσy : σ y = ((1 : ℤ) : K) * y := by
      simp only [y, map_sub, map_mul, map_ofNat, map_natCast, hs]; push_cast; ring
    refine ⟨fun _ => hfix.1 hs, fun hm => ?_⟩
    exfalso
    apply hp_not_dvd_two
    have h1 := hexch 1 hσy
    have : (2 : ℤ) = ((Δn : ℤ) ^ ((p - 1) / 2) + 1) - ((Δn : ℤ) ^ ((p - 1) / 2) - 1) := by ring
    rw [this]
    exact dvd_sub hm h1
  · -- `σ` exchanges the roots
    have hσy : σ y = ((-1 : ℤ) : K) * y := by
      simp only [y, map_sub, map_mul, map_ofNat, map_natCast, hs]; push_cast; ring
    refine ⟨fun hm => ?_, fun _ => hfix.2 hs⟩
    exfalso
    apply hp_not_dvd_two
    have h1 := hexch (-1) hσy
    have : (2 : ℤ) = ((Δn : ℤ) ^ ((p - 1) / 2) - (-1)) - ((Δn : ℤ) ^ ((p - 1) / 2) - 1) := by ring
    rw [this]
    exact dvd_sub h1 hm

end CentreDataEven

namespace SphericalRealization

/-- **The prime Frobenius–Schur indicators of `X`**, for every spherical realization of a rank-one
extension with irrational `d`: for an odd prime `p ∤ N (κ² + 4N)`, `Δ = κ² + 4N` and `κ = N k`,
`ν_p(X) = 0` if `Δ` is a quadratic residue mod `p` and `ν_p(X) = k` if it is a non-residue (Euler's
criterion form). -/
theorem fsInd_prime_X (E : SphericalRealization R) (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (p : ℕ) [Fact p.Prime] (hp2 : p ≠ 2)
    (hpN : ¬ p ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)) :
    (((p : ℤ) ∣ ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) ^ ((p - 1) / 2) - 1) →
        E.fsInd p X = 0) ∧
      (((p : ℤ) ∣ ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) ^ ((p - 1) / 2) + 1) →
        E.fsInd p X = k) := by
  obtain ⟨c, s, hcs, hs⟩ := exists_sq_mul_squarefree (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h hirr (c := c) (s := s) hcs.symm hs
  have hN : 0 < R.rankOneN X := h.one_le_rankOneN
  have hDk : D.k = k := by
    have := D.hk
    rw [hk] at this
    exact (Nat.eq_of_mul_eq_mul_left hN this).symm
  have := D.nu_prime_X h hN hirr p hp2 hpN
  rw [hDν, hDk] at this
  exact this

end SphericalRealization

end AutoTQFT
