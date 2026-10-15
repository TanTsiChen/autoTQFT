import EvenCertificate
import SharpForm

/-!
# Even-parity exclusions from exact dual certificates

`CentreDataEven.false_of_certificate` turns the executable checks of
`EvenCertificate.lean` into a contradiction with the weak-duality bound
`CentreDataEven.weak_duality`.

The functionals are the rational coordinates of the normalized trace in a large
cyclotomic field `ℚ(ζ_{M K})`, where `K = 2 G r` and `g` is an explicit square root of
`s` written as an integral combination of `K`-th roots of unity:
`ξ ↦ y₁/2 · T(ξ) + y₂/(2s) · T(ξ g)` and `ξ ↦ y₃/2 · T(ξ) + y₄/(2s) · T(ξ g)`.
Roots of unity of order not dividing `2 G r` contribute nothing, because the Cauchy
divisibility of `CentreData` makes the relevant orders non-squarefree; the remaining
`K` roots are checked by `checkJ`.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

end CentreDataEven

namespace EvenCert

section Field

variable {L : Type*} [Field L] [NumberField L]

theorem ntr_intCast_mul (q : ℤ) (x : L) : ntr ((q : L) * x) = q * ntr x := by
  have := ntr_ratCast_mul (q : ℚ) x
  push_cast at this
  exact this

/-- The normalized trace of `η g`, for `η = ω ^ n` and `g = ∑ co i ω ^ ex i`. -/
theorem ntr_pow_mul_sum {α : Type} (S : Finset α) (ex : α → ℕ) (co : α → ℤ)
    {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (n : ℕ) :
    ntr (ω ^ n * ∑ i ∈ S, (co i : L) * ω ^ ex i) =
      ((∑ i ∈ S, co i * trG K (Nat.gcd K (n + ex i)) : ℤ) : ℚ) / (Nat.totient K : ℚ) := by
  rw [Finset.mul_sum, map_sum]
  push_cast
  rw [Finset.sum_div]
  apply Finset.sum_congr rfl
  intro i _
  rw [mul_left_comm, ← pow_add, ntr_intCast_mul, ntr_pow_primitive hK hω]
  ring

/-- The bound `f_y(η) ≤ 1` on every `M`-th root of unity `η`, from `checkJ`. -/
theorem functional_le_one {α : Type} {S : Finset α} {ex : α → ℕ} {co : α → ℤ}
    {certs : List (ℤ × ℤ × ℤ × ℤ)} {G r M s : ℕ} (hG : 0 < G) (hr : 0 < r) (hM : 0 < M)
    (hs : 0 < s) {ω : L} (hω : IsPrimitiveRoot ω (2 * (G * r)))
    (hcheck : checkJ (2 * (G * r)) s S ex co certs = true)
    (hex : ∀ i ∈ S, 2 * (G * r) ∣ G * ex i)
    (hprime : ∀ p : ℕ, p.Prime → p ∣ M * G → p ∣ r)
    {y : ℤ × ℤ × ℤ × ℤ} (hy : y ∈ certs) {η : L} (hη : η ^ M = 1) :
    (y.1 / 2 : ℚ) * ntr η + (y.2.1 / (2 * s) : ℚ) * ntr (η * ∑ i ∈ S, (co i : L) * ω ^ ex i) +
      ((y.2.2.1 / 2 : ℚ) * ntr (η ^ 2) +
        (y.2.2.2 / (2 * s) : ℚ) * ntr (η ^ 2 * ∑ i ∈ S, (co i : L) * ω ^ ex i)) ≤ 1 := by
  set K := 2 * (G * r) with hKdef
  have hK : 0 < K := by positivity
  have hs' : (0 : ℚ) < s := by exact_mod_cast hs
  have : NeZero K := ⟨hK.ne'⟩
  by_cases hKe : η ^ K = 1
  · obtain ⟨j, hj, rfl⟩ := hω.eq_pow_of_pow_eq_one hKe
    have hsq : (ω ^ j) ^ 2 = ω ^ (2 * j) := by rw [← pow_mul, mul_comm]
    rw [hsq, ntr_pow_mul_sum S ex co hK hω, ntr_pow_mul_sum S ex co hK hω,
      ntr_pow_primitive hK hω, ntr_pow_primitive hK hω]
    have key := checkJ_spec hcheck hK j hj y hy
    have key' : ((s : ℤ) * y.1 * trG K (Nat.gcd K j) +
        y.2.1 * (∑ i ∈ S, co i * trG K (Nat.gcd K (j + ex i))) +
        s * y.2.2.1 * trG K (Nat.gcd K (2 * j)) +
        y.2.2.2 * (∑ i ∈ S, co i * trG K (Nat.gcd K (2 * j + ex i))) : ℚ) ≤
        2 * (Nat.totient K : ℚ) * s := by exact_mod_cast key
    have hphi : (0 : ℚ) < Nat.totient K := by exact_mod_cast Nat.totient_pos.mpr hK
    rw [← sub_nonneg] at key' ⊢
    have hden : (0 : ℚ) < 2 * s * Nat.totient K := by positivity
    have : 1 - ((y.1 / 2 : ℚ) * (trG K (Nat.gcd K j) / Nat.totient K) +
        (y.2.1 / (2 * s)) * ((∑ i ∈ S, co i * trG K (Nat.gcd K (j + ex i)) : ℤ) / Nat.totient K) +
        ((y.2.2.1 / 2) * (trG K (Nat.gcd K (2 * j)) / Nat.totient K) +
          (y.2.2.2 / (2 * s)) *
            ((∑ i ∈ S, co i * trG K (Nat.gcd K (2 * j + ex i)) : ℤ) / Nat.totient K))) =
        (2 * (Nat.totient K : ℚ) * s - ((s : ℤ) * y.1 * trG K (Nat.gcd K j) +
          y.2.1 * (∑ i ∈ S, co i * trG K (Nat.gcd K (j + ex i))) +
          s * y.2.2.1 * trG K (Nat.gcd K (2 * j)) +
          y.2.2.2 * (∑ i ∈ S, co i * trG K (Nat.gcd K (2 * j + ex i))) : ℚ)) /
          (2 * s * Nat.totient K) := by
      push_cast
      field_simp
      ring
    rw [this]
    exact div_nonneg key' hden.le
  · have hpow (η' : L) (hne : η' ^ (G * r) ≠ 1) (hη' : η' ^ M = 1) :
        ntr η' = 0 ∧ ntr (η' * ∑ i ∈ S, (co i : L) * ω ^ ex i) = 0 := by
      constructor
      · have := ntr_mul_root_eq_zero (ω := (1 : L)) hM hG hη' (one_pow G) hprime hne
        rwa [mul_one] at this
      · rw [Finset.mul_sum, map_sum]
        apply Finset.sum_eq_zero
        intro i hi
        rw [mul_left_comm, ntr_intCast_mul]
        have hωi : (ω ^ ex i) ^ G = 1 := by
          rw [← pow_mul, mul_comm, hω.pow_eq_one_iff_dvd]
          exact hex i hi
        rw [ntr_mul_root_eq_zero hM hG hη' hωi hprime hne, mul_zero]
    have hne1 : η ^ (G * r) ≠ 1 := by
      intro h1
      apply hKe
      rw [hKdef, mul_comm, pow_mul, h1, one_pow]
    have hne2 : (η ^ 2) ^ (G * r) ≠ 1 := by
      intro h1
      apply hKe
      rw [hKdef, pow_mul, h1]
    have hη2 : (η ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hη, one_pow]
    obtain ⟨h1, h2⟩ := hpow η hne1 hη
    obtain ⟨h3, h4⟩ := hpow (η ^ 2) hne2 hη2
    rw [h1, h2, h3, h4]
    norm_num

/-- The two rational coordinates of `a + b g`, when `g² = s` and `T(g) = 0`. -/
theorem ntr_coords {g : L} {s : ℕ} (hg : g ^ 2 = s) (hg0 : ntr g = 0) (a b : ℚ) :
    ntr ((a : L) + (b : L) * g) = a ∧ ntr (((a : L) + (b : L) * g) * g) = b * s := by
  have h1 : ntr (a : L) = a := by rw [← eq_ratCast (algebraMap ℚ L), ntr_algebraMap]
  constructor
  · rw [map_add, ntr_ratCast_mul, hg0, h1, mul_zero, add_zero]
  · have : ((a : L) + (b : L) * g) * g = ((b * s : ℚ) : L) + (a : L) * g := by
      push_cast
      rw [← hg]
      ring
    rw [this, map_add, ntr_ratCast_mul, hg0, mul_zero, add_zero,
      ← eq_ratCast (algebraMap ℚ L), ntr_algebraMap]

end Field

end EvenCert

namespace CentreDataEven

variable (D : CentreDataEven E X)

/-- The integer value of the aggregate second indicator `t₂`, with `|t₂| ≤ N`; it is `1`
for odd `N` (no nontrivial self-dual simple) and has the parity of `N` otherwise. -/
theorem exists_t_two (h : R.IsRankOneExtension X) :
    ∃ t : ℤ, (t : ℂ) = D.t 2 ∧ |t| ≤ (R.rankOneN X : ℤ) ∧
      EvenCert.tAdmissible (R.rankOneN X) t = true := by
  let sgn : ι → ℤ := fun c =>
    if R.dual c = c then (if D.ν 2 c = 1 then 1 else -1) else 0
  have hsgn (c : ι) : (sgn c : ℂ) = D.ν 2 c := by
    by_cases hc : R.dual c = c
    · rcases D.ν2_selfdual c hc with h1 | h1
      · simp [sgn, hc, h1]
      · simp only [sgn, hc, ite_true, h1]
        norm_num
    · simp [sgn, hc, D.ν2_not_selfdual c hc]
  have hsgn_bound (c : ι) : |sgn c| ≤ 1 := by
    simp only [sgn]; split_ifs <;> norm_num
  have hunitX : R.unit ≠ X := h.ne_unit.symm
  have hunit : R.N X X R.unit = 1 := by
    rw [R.pairing, h.self_dual, ite_eq_left rfl]
  let t : ℤ := ∑ c ∈ univ.erase X, (R.N X X c : ℤ) * sgn c
  refine ⟨t, ?_, ?_, ?_⟩
  · simp only [t, CentreDataEven.t, Int.cast_sum, Int.cast_mul, Int.cast_natCast, hsgn]
  · calc
      |t| ≤ ∑ c ∈ univ.erase X, |(R.N X X c : ℤ) * sgn c| :=
        Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ c ∈ univ.erase X, (R.N X X c : ℤ) := by
        apply sum_le_sum
        intro c _
        rw [abs_mul, abs_of_nonneg (Int.natCast_nonneg _)]
        simpa only [mul_one] using
          mul_le_mul_of_nonneg_left (hsgn_bound c) (Int.natCast_nonneg (R.N X X c))
      _ ≤ ∑ c ∈ univ.erase X, (R.N X X c : ℤ) ^ 2 := by
        apply sum_le_sum
        intro c hc
        have hcoeff : 1 ≤ (R.N X X c : ℤ) := by
          exact_mod_cast h.one_le_coeff c (Finset.ne_of_mem_erase hc)
        nlinarith
      _ = (R.rankOneN X : ℤ) := by
        simp only [FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
  · unfold EvenCert.tAdmissible
    split_ifs with hodd
    · -- odd `N`: only the unit is self-dual in `K`
      have hodd' : Odd (R.rankOneN X) := Nat.odd_iff.mpr hodd
      have ht : t = 1 := by
        simp only [t]
        rw [Finset.sum_eq_single R.unit]
        · have hν : D.ν 2 R.unit = 1 := D.ν_unit 2
          simp [sgn, hunit, R.dual_unit, hν]
        · intro c hc hcu
          have hnsd : R.dual c ≠ c := fun hsd =>
            hcu (D.no_nontrivial_selfdual hodd' c (Finset.ne_of_mem_erase hc) hsd)
          simp [sgn, hnsd]
        · intro hu
          exact absurd (Finset.mem_erase.mpr ⟨hunitX, Finset.mem_univ _⟩) hu
      simp [ht]
    · -- even `N`: non-self-dual simples pair up under duality
      have heven : R.rankOneN X % 2 = 0 := by omega
      have hdualX (c : ι) (hc : c ≠ X) : R.dual c ≠ X := by
        intro hd
        apply hc
        rw [← R.dual_dual c, hd, h.self_dual]
      have hNdual (c : ι) : R.N X X (R.dual c) = R.N X X c := by
        rw [R.dual_anti_mult X X c, h.self_dual]
      have hpair : (∑ c ∈ univ.erase X,
          (if R.dual c = c then (0 : ZMod 2) else (R.N X X c : ZMod 2))) = 0 := by
        refine Finset.sum_involution (fun c _ => R.dual c) ?_ ?_ ?_ ?_
        · intro c _
          by_cases hc : R.dual c = c
          · simp [hc]
          · have hc' : R.dual (R.dual c) ≠ R.dual c := by rw [R.dual_dual]; exact Ne.symm hc
            simp only [hc, hc', ite_false, hNdual]
            rw [← two_mul]
            exact mul_eq_zero_of_left rfl _
        · intro c _ hne hc
          apply hne
          simp [hc]
        · intro c hc
          exact Finset.mem_erase.mpr ⟨hdualX c (Finset.ne_of_mem_erase hc), Finset.mem_univ _⟩
        · intro c _
          exact R.dual_dual c
      have hsq (x : ZMod 2) : x ^ 2 = x := by fin_cases x <;> rfl
      have hterm (c : ι) : (R.N X X c : ZMod 2) * (sgn c : ZMod 2) +
          (if R.dual c = c then (0 : ZMod 2) else (R.N X X c : ZMod 2)) =
            (R.N X X c : ZMod 2) ^ 2 := by
        rw [hsq]
        simp only [sgn]
        split_ifs <;> simp
      have hN2 : (∑ c ∈ univ.erase X, (R.N X X c : ZMod 2) ^ 2) = 0 := by
        have : ((R.rankOneN X : ℕ) : ZMod 2) = 0 := by
          rw [ZMod.natCast_eq_zero_iff]
          omega
        simpa [FusionRingData.rankOneN] using this
      have hmod : (t : ZMod 2) = 0 := by
        have hadd := Finset.sum_add_distrib (s := univ.erase X)
          (f := fun c => (R.N X X c : ZMod 2) * (sgn c : ZMod 2))
          (g := fun c => if R.dual c = c then (0 : ZMod 2) else (R.N X X c : ZMod 2))
        rw [Finset.sum_congr rfl (fun c _ => hterm c), hpair, add_zero, hN2] at hadd
        simp only [t]
        push_cast
        exact hadd.symm
      have h2 : (2 : ℤ) ∣ t := (ZMod.intCast_zmod_eq_zero_iff_dvd t 2).mp hmod
      simp only [decide_eq_true_eq]
      omega

include D in
/-- **Exclusion from an exact certificate.** If the executable checks succeed for an
explicit square root `g = ∑ co i ω^(ex i)` of the squarefree part `s` of `κ² + 4N`
(with `ω` a primitive `2 G r`-th root of unity), then no even centre data exist. -/
theorem false_of_certificate (F : FPDim R) (h : R.IsRankOneExtension X)
    (hirr : Irrational (F.d X)) {N κ c s G r : ℕ} {α : Type} (S : Finset α) (ex : α → ℕ)
    (co : α → ℤ) (certs : List (ℤ × ℤ × ℤ × ℤ))
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = κ)
    (hcs : κ ^ 2 + 4 * N = c ^ 2 * s) (hs : 0 < s) (hG : 0 < G) (hr : 0 < r)
    (hcauchy : N * (κ ^ 2 + 4 * N) ∣ r ^ 8) (hGr : G ∣ r ^ 8)
    (hex : ∀ i ∈ S, 2 * (G * r) ∣ G * ex i)
    (hg : ∀ (L : Type) [Field L] [CharZero L] (ω : L), IsPrimitiveRoot ω (2 * (G * r)) →
      (∑ i ∈ S, (co i : L) * ω ^ ex i) ^ 2 = (s : L))
    (htr0 : ∑ i ∈ S, co i * EvenCert.trG (2 * (G * r)) (Nat.gcd (2 * (G * r)) (ex i)) = 0)
    (hcheck : EvenCert.checkJ (2 * (G * r)) s S ex co certs = true)
    (hbranch : EvenCert.branchOK N (κ / N) c certs = true) : False := by
  classical
  set K := 2 * (G * r) with hKdef
  have hK : 0 < K := by positivity
  have hN0' : 0 < R.rankOneN X := h.one_le_rankOneN
  have hN0 : 0 < N := hN ▸ hN0'
  have hirrS := E.dimS_not_rational F h hirr
  set k := κ / N with hkdef
  have hk : D.k = k := by
    have := D.hk
    rw [hN, hκ] at this
    rw [hkdef, this, Nat.mul_div_cancel_left _ hN0]
  -- the large cyclotomic field `ℚ(ζ_{M K})`
  set M := D.M with hMdef
  have hM : 0 < M := NeZero.pos _
  set K' := M * K with hK'def
  have hK' : 0 < K' := Nat.mul_pos hM hK
  have hζ' := Complex.isPrimitiveRoot_exp K' hK'.ne'
  set ζ' := Complex.exp (2 * Real.pi * Complex.I / K') with hζ'def
  let Lb : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ {ζ'}
  have hint : IsIntegral ℚ ζ' := (hζ'.isIntegral hK').tower_top
  have : FiniteDimensional ℚ Lb := IntermediateField.adjoin.finiteDimensional hint
  have : NumberField Lb := ⟨⟩
  let ζb : Lb := ⟨ζ', IntermediateField.mem_adjoin_simple_self ℚ ζ'⟩
  have hζb : IsPrimitiveRoot ζb K' :=
    hζ'.of_map_of_injective (f := Lb.val) Subtype.val_injective
  set ω : Lb := ζb ^ M with hωdef
  have hω : IsPrimitiveRoot ω K := hζb.pow hK' hK'def
  -- the field of the centre data embeds
  have hmem : D.ζ ∈ Lb := by
    have hprim : IsPrimitiveRoot (ζ' ^ K) M := hζ'.pow hK' (by rw [hK'def, mul_comm])
    obtain ⟨i, -, hi⟩ := hprim.eq_pow_of_pow_eq_one D.hζ.pow_eq_one
    rw [← hi]
    apply pow_mem
    apply pow_mem
    exact IntermediateField.mem_adjoin_simple_self ℚ ζ'
  have hle : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≤ Lb :=
    IntermediateField.adjoin_simple_le_iff.mpr hmem
  let ι := IntermediateField.inclusion hle
  have hιc (x : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) : ((ι x : Lb) : ℂ) = (x : ℂ) := rfl
  -- the square root `g` of `s`
  set g : Lb := ∑ i ∈ S, (co i : Lb) * ω ^ ex i with hgdef
  have hgsq : g ^ 2 = (s : Lb) := hg Lb ω hω
  have hg0 : EvenCert.ntr g = 0 := by
    have := EvenCert.ntr_pow_mul_sum S ex co hK hω 0
    simp only [pow_zero, one_mul, zero_add] at this
    rw [this, htr0]
    simp
  -- the spherical dimension and the sign `ε`
  set θ : Lb := ι ⟨E.dimS X, D.mem_d⟩ with hθdef
  have hθc : (θ : ℂ) = E.dimS X := rfl
  have hquad : θ ^ 2 = (N : Lb) + (κ : Lb) * θ := by
    apply Subtype.ext
    have := E.dimS_X_quadratic h
    rw [hN, hκ] at this
    push_cast
    rw [hθc]
    exact this
  have hθ0 : (2 * θ - κ) ^ 2 = ((c : Lb) * g) ^ 2 := by
    have hcsL : (κ : Lb) ^ 2 + 4 * N = (c : Lb) ^ 2 * s := by exact_mod_cast hcs
    rw [mul_pow, hgsq]
    linear_combination 4 * hquad + hcsL
  obtain ⟨ε, hε, hθε⟩ : ∃ ε : ℤ, (ε = 1 ∨ ε = -1) ∧
      2 * θ - κ = (ε : Lb) * ((c : Lb) * g) := by
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hθ0 with h1 | h1
    · exact ⟨1, Or.inl rfl, by rw [h1]; simp⟩
    · exact ⟨-1, Or.inr rfl, by rw [h1]; simp⟩
  -- the branch
  obtain ⟨ν, hν, hνc⟩ : ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧ (ν : ℂ) = D.ν 2 X := by
    rcases D.ν2_selfdual X h.self_dual with h1 | h1
    · exact ⟨1, Or.inl rfl, by simp [h1]⟩
    · exact ⟨-1, Or.inr rfl, by simp [h1]⟩
  obtain ⟨t, htc, htb, hadm⟩ := D.exists_t_two h
  rw [hN] at htb hadm
  obtain ⟨y, hy, hval⟩ := EvenCert.branchOK_spec hbranch ε ν t hε hν htb hadm
  -- the functionals
  let T : Lb →ₗ[ℚ] ℚ := EvenCert.ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  let Λ₁ := ((y.1 / 2 : ℚ) • T + (y.2.1 / (2 * s) : ℚ) • Tg) ∘ₗ ι.toLinearMap
  let Λ₂ := ((y.2.2.1 / 2 : ℚ) • T + (y.2.2.2 / (2 * s) : ℚ) • Tg) ∘ₗ ι.toLinearMap
  have hprime : ∀ p : ℕ, p.Prime → p ∣ M * G → p ∣ r := by
    intro p hp hpd
    rcases (Nat.Prime.dvd_mul hp).mp hpd with hpM | hpG
    · have := D.hM_cauchy p hp hpM
      rw [hN, hκ] at this
      exact hp.dvd_of_dvd_pow (this.trans hcauchy)
    · exact hp.dvd_of_dvd_pow (hpG.trans hGr)
  have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
    intro ξ hξ
    have hη : (ι ξ) ^ M = 1 := by rw [← map_pow, hξ, map_one]
    have := EvenCert.functional_le_one hG hr hM hs hω hcheck hex hprime hy hη
    simpa [Λ₁, Λ₂, T, Tg, map_pow] using this
  have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
  -- the two moments in the coordinates `a + b g`
  have hθεc : 2 * E.dimS X - (κ : ℂ) = (ε : ℂ) * ((c : ℂ) * (g : ℂ)) := by
    have := congrArg (fun x : Lb => (x : ℂ)) hθε
    push_cast at this
    rw [hθc] at this
    exact this
  have htwo : ((2 : Lb) : ℂ) = 2 := map_ofNat Lb.val 2
  have hP1 : ι (D.P 1) = ((-(k : ℚ) ^ 2 / 2 : ℚ) : Lb) +
      ((-((ε : ℚ) * c * k) / 2 : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P_one h hN0' hirrS, hk, hκ]
    push_cast [htwo]
    linear_combination (-(k : ℂ) / 2) * hθεc
  have hP2 : ι (D.P 2) = ((-(k : ℚ) ^ 2 / 2 : ℚ) : Lb) +
      (((ε : ℚ) * c * ((ν : ℚ) - (k : ℚ) * t / 2) : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P, D.moments_at h hN0' hirrS 2, hk, hκ, ← hνc, ← htc]
    push_cast [htwo]
    linear_combination ((ν : ℂ) - (k : ℂ) * (t : ℂ) / 2) * hθεc
  obtain ⟨c1, c2⟩ := EvenCert.ntr_coords hgsq hg0 (-(k : ℚ) ^ 2 / 2) (-((ε : ℚ) * c * k) / 2)
  obtain ⟨c3, c4⟩ := EvenCert.ntr_coords hgsq hg0 (-(k : ℚ) ^ 2 / 2)
    ((ε : ℚ) * c * ((ν : ℚ) - (k : ℚ) * t / 2))
  have hs' : (s : ℚ) ≠ 0 := by exact_mod_cast hs.ne'
  have hvalue : Λ₁ (D.P 1) + Λ₂ (D.P 2) = EvenCert.branchVal k c y ε ν t := by
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.add_apply, LinearMap.smul_apply,
      AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul]
    rw [hP1, hP2, c1, c2, c3, c4, EvenCert.branchVal]
    field_simp
    ring
  rw [hvalue, hN, hk] at hdual
  have : EvenCert.massW N k = 2 * (N : ℚ) + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 / 2 := rfl
  linarith

end CentreDataEven

namespace EvenCert

/-- A primitive fourth root of unity squares to `-1`. -/
theorem sq_of_primitive_four {F : Type*} [Field F] {η : F} (hη : IsPrimitiveRoot η 4) :
    η ^ 2 = -1 := by
  have h1 : (η ^ 2) ^ 2 = 1 := by rw [← pow_mul]; exact hη.pow_eq_one
  have h2 : η ^ 2 ≠ 1 := hη.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num)
  have h3 : (η ^ 2 - 1) * (η ^ 2 + 1) = 0 := by linear_combination h1
  rcases mul_eq_zero.mp h3 with h | h
  · exact absurd (sub_eq_zero.mp h) h2
  · exact eq_neg_of_add_eq_zero_left h

/-- `η + η⁷` is a square root of `2` for a primitive eighth root of unity `η`. -/
theorem sqrt_two_of_primitive_eight {F : Type*} [Field F] {η : F} (hη : IsPrimitiveRoot η 8) :
    (η + η ^ 7) ^ 2 = 2 := by
  have h1 : (η ^ 4) ^ 2 = 1 := by rw [← pow_mul]; exact hη.pow_eq_one
  have h2 : η ^ 4 ≠ 1 := hη.pow_ne_one_of_pos_of_lt (by norm_num) (by norm_num)
  have h4 : η ^ 4 = -1 := by
    have h3 : (η ^ 4 - 1) * (η ^ 4 + 1) = 0 := by linear_combination h1
    rcases mul_eq_zero.mp h3 with h | h
    · exact absurd (sub_eq_zero.mp h) h2
    · exact eq_neg_of_add_eq_zero_left h
  have h8 : η ^ 8 = 1 := hη.pow_eq_one
  have h14 : η ^ 14 = -η ^ 2 := by
    have : η ^ 14 = η ^ 8 * η ^ 4 * η ^ 2 := by ring
    rw [this, h8, h4]
    ring
  linear_combination 2 * h8 + h14

end EvenCert

end AutoTQFT
