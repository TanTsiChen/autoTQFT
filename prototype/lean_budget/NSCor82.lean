import CauchyCentre
import SubSpherical
import CyclotomicSquare
import SphericalBridge

/-!
# Ng–Schauenburg Cor. 8.2: odd dimension forbids nontrivial self-dual simples

`selfDual_eq_unit_of_odd`: in a spherical fusion realization whose spherical dimensions are
natural numbers with odd global dimension, every self-dual simple is the unit.

Proof: by the Cauchy theorem (`twist_pow_coprime` at `p = 2`) the twists of the centre have odd
order `m`; with a primitive `m`-th root `ω`, `θ_k = ω^{a_k}`. The Ng–Schauenburg formula gives
`dim C · ν₁(i) = ∑ₖ Wₖ ω^{aₖ}` and `dim C · ν₂(i) = ∑ₖ Wₖ ω^{2aₖ}` with integers `Wₖ`. Since
`ω ↦ ω²` is a Galois conjugation, `ν₁(i) = 0` (for `i ≠ 1`) forces `ν₂(i) = 0`, impossible for a
self-dual `i` (`ν₂(i) = ±1`).

`no_nontrivial_selfdual_rankOne` applies this to the integral fusion subcategory on the
complement of `X` of a rank-one extension, whose global dimension is `N`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Ng–Schauenburg Cor. 8.2(ii)**: integral spherical dimensions with odd global dimension
have no nontrivial self-dual simple. -/
theorem selfDual_eq_unit_of_odd (E : SphericalRealization R) (dn : ι → ℕ)
    (hdn : ∀ l, E.dimS l = dn l) (hodd : Odd (∑ l, dn l ^ 2)) (c : ι) (hc : R.dual c = c) :
    c = R.unit := by
  by_contra hcu
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  choose θ hθ using fun k => E.twistMor_scalar (Zs k) (hsimple k)
  choose Mk hMk0 hMk using fun k => E.twist_root_of_unity (Zs k) (hsimple k) (θ k) (hθ k)
  have hM0 : ∏ k, Mk k ≠ 0 := Finset.prod_ne_zero_iff.mpr fun k _ => hMk0 k
  have hθM0 : ∀ k, θ k ^ (∏ k, Mk k) = 1 := by
    intro k
    obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem Mk (Finset.mem_univ k)
    rw [ht, pow_mul, hMk k, one_pow]
  set Nn := ∑ l, dn l ^ 2 with hNn
  have hD : (∑ l, E.dimS l ^ 2) = (Nn : ℂ) := by
    rw [hNn]; push_cast; simp only [hdn]
  obtain ⟨t, ht⟩ := hodd
  have : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
  obtain ⟨b, m, hm2, hM0eq⟩ := Nat.exists_eq_pow_mul_and_not_dvd hM0 2 (by norm_num)
  have hθm : ∀ k, θ k ^ m = 1 := fun k =>
    E.twist_pow_coprime hsimple hirr hcomplete hθ 2 1 (t : ℂ) isIntegral_one
      (isIntegral_natCast t) (by rw [hD, ht]; push_cast; ring) b m
      (fun l => by rw [← hM0eq]; exact hθM0 l) k
  have hm0 : m ≠ 0 := by rintro rfl; exact hm2 (dvd_zero 2)
  have hmodd : Odd m := Nat.odd_iff.mpr (by omega)
  have : NeZero m := ⟨hm0⟩
  have hω := Complex.isPrimitiveRoot_exp m hm0
  set ω := Complex.exp (2 * Real.pi * Complex.I / m)
  choose a _ ha using fun k => hω.eq_pow_of_pow_eq_one (hθm k)
  let W : Fin n → ℤ := fun k =>
    ((∑ l, dn l * finrank ℂ (E.S l ⟶ (Zs k).1)) * finrank ℂ (E.S c ⟶ (Zs k).1) : ℕ)
  have hns : ∀ j, (Nn : ℂ) * E.fsInd j c = ∑ k, (W k : ℂ) * (ω ^ j) ^ a k := by
    intro j
    rw [← hD, E.ns_trace n Zs θ hsimple hirr hcomplete hθ j c]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [← ha k, ← pow_mul, ← pow_mul, mul_comm j]
    simp only [W, hdn]
    push_cast
    ring
  have h1 : ∑ k, (W k : ℂ) * ω ^ a k = 0 := by
    have := hns 1
    rw [E.fsInd_one c hcu, mul_zero, pow_one] at this
    exact this.symm
  have h2 := CycSq.sum_sq_eq_zero hmodd hω a W h1
  have h3 : (Nn : ℂ) * E.fsInd 2 c = 0 := by rw [hns 2]; exact h2
  have hN0 : (Nn : ℂ) ≠ 0 := by rw [ht]; exact_mod_cast Nat.succ_ne_zero (2 * t)
  have h4 : E.fsInd 2 c = 0 := (mul_eq_zero.mp h3).resolve_left hN0
  rcases E.fsInd_two_selfDual c hc with h5 | h5 <;> rw [h4] at h5 <;> norm_num at h5

/-- **NS Cor. 8.2 for a rank-one extension**: if `N` is odd, no nonunit simple of the
integral part `K = {c ≠ X}` is self-dual. -/
theorem no_nontrivial_selfdual_rankOne (E : SphericalRealization R) {X : ι}
    (h : R.IsRankOneExtension X) :
    Odd (R.rankOneN X) → ∀ c, c ≠ X → R.dual c = c → c = R.unit := by
  intro hodd c hcX hc
  have : Fact (R.IsSubring (fun c => c ≠ X)) := ⟨h.isSubring_compl⟩
  let E' := SubSph.subSph E (fun c => c ≠ X)
  have hdn : ∀ l : {c // c ≠ X}, E'.dimS l = (R.N X X l.1 : ℂ) := by
    intro l
    rw [SubSph.subSph_dimS, E.dimS_eq_coeff h l.1 l.2]
  have hodd' : Odd (∑ l : {c // c ≠ X}, R.N X X l.1 ^ 2) := by
    rwa [← R.rankOneN_eq_sum_subtype X]
  have hc' : (R.sub h.isSubring_compl).dual ⟨c, hcX⟩ = ⟨c, hcX⟩ := Subtype.ext hc
  have := E'.selfDual_eq_unit_of_odd (fun l => R.N X X l.1) hdn hodd' ⟨c, hcX⟩ hc'
  exact congrArg Subtype.val this

end SphericalRealization

end AutoTQFT
