import RootTraceMult

/-!
# Trace bounds for quadratic Gauss sums of an arbitrary prime

For an odd prime `p` and a primitive `p`-th root of unity `ζ` in a number field `L`, let
`g_p = ∑_{a < p} (a / p) ζᵃ` (so `g_p² = χ₄(p) p`). Then for **every** root of unity `y`,
`|ntr (y g_p)| ≤ p / (p - 1)` (`gaussBound_odd`). For `p = 2` and a primitive eighth root
`η`, `h₂ = η + η⁷` satisfies `h₂² = 2` and `|ntr (y h₂)| ≤ 1` (`gaussBound_two`).

The bounds are proved by splitting `y` into its `p`-primary part and a part of order prime to
`p` (`GaussBound.of_primary`), and computing the `p`-primary part explicitly: if `y^p ≠ 1`
(resp. `y⁸ ≠ 1`) every term has non-squarefree order and trace `0`.
-/

namespace AutoTQFT

namespace EvenCert

open Finset

variable {L : Type*} [Field L] [NumberField L]

/-! ### Legendre symbols of a general odd prime -/

section Leg

variable (p : ℕ) [hpf : Fact p.Prime]

theorem odd_prime_half (hp2 : p ≠ 2) : (p - 1) / 2 = p / 2 := by
  obtain ⟨k, hk⟩ := hpf.out.odd_of_ne_two hp2
  omega

/-- Euler's criterion: `leg p` is the quadratic character of `ZMod p`. -/
theorem hleg_general (hp2 : p ≠ 2) : ∀ a : ℕ, a < p →
    (quadraticChar (ZMod p) (a : ZMod p) : ℤ) = leg p a := by
  intro a ha
  have hc : ringChar (ZMod p) ≠ 2 := by rw [ZMod.ringChar_zmod_n]; exact hp2
  unfold leg
  by_cases h0 : a % p = 0
  · have : a = 0 := by rw [Nat.mod_eq_of_lt ha] at h0; exact h0
    subst this; simp
  · simp only [h0, ite_false]
    have hne : (a : ZMod p) ≠ 0 := by
      rw [Ne, ZMod.natCast_eq_zero_iff, Nat.dvd_iff_mod_eq_zero]; exact h0
    rw [quadraticChar_eq_pow_of_char_ne_two hc hne, ZMod.card]
    have key : (a : ZMod p) ^ (p / 2) = 1 ↔ a ^ ((p - 1) / 2) % p = 1 := by
      rw [odd_prime_half p hp2, ← Nat.cast_pow, ← Nat.cast_one, ZMod.natCast_eq_natCast_iff',
        Nat.one_mod_eq_one.mpr hpf.out.ne_one]
    by_cases h1 : a ^ ((p - 1) / 2) % p = 1
    · simp [h1, key.mpr h1]
    · simp [h1, mt key.mp h1]

theorem leg_sum_general (hp2 : p ≠ 2) : ∑ a ∈ range p, leg p a = 0 := by
  have hc : ringChar (ZMod p) ≠ 2 := by rw [ZMod.ringChar_zmod_n]; exact hp2
  have : ∑ a ∈ range p, leg p a = ∑ x : ZMod p, (quadraticChar (ZMod p) x : ℤ) := by
    rw [Finset.sum_congr rfl (fun a ha => (hleg_general p hp2 a (mem_range.mp ha)).symm)]
    refine Finset.sum_bij' (fun n _ => (n : ZMod p)) (fun a _ => a.val) ?_ ?_ ?_ ?_ ?_
    · intro n _; exact mem_univ _
    · intro a _; exact mem_range.mpr (ZMod.val_lt a)
    · intro n hn; exact ZMod.val_cast_of_lt (mem_range.mp hn)
    · intro a _; exact ZMod.natCast_zmod_val a
    · intro n _; rfl
  rw [this, quadraticChar_sum_zero hc]

end Leg

theorem abs_leg_le (p a : ℕ) : |(leg p a : ℚ)| ≤ 1 := by
  unfold leg
  split_ifs <;> simp

theorem mod_add_eq_zero_iff {p a b : ℕ} (ha : a < p) (hb : b < p) :
    (b + a) % p = 0 ↔ (p - b) % p = a := by
  rcases Nat.eq_zero_or_pos b with rfl | hb0
  · rw [zero_add, Nat.mod_eq_of_lt ha, Nat.sub_zero, Nat.mod_self]
    exact eq_comm
  · rw [Nat.mod_eq_of_lt (by omega : p - b < p), ← Nat.dvd_iff_mod_eq_zero]
    constructor
    · rintro ⟨c, hc⟩
      have hc1 : c < 2 := by
        by_contra h
        have : p * 2 ≤ p * c := Nat.mul_le_mul_left p (by omega)
        omega
      interval_cases c <;> omega
    · intro h
      exact ⟨1, by omega⟩

/-! ### Vanishing of traces of roots of unity of non-squarefree prime-power order -/

/-- A root of unity whose order involves only the prime `p` and with `z ^ p ≠ 1` has
normalized trace `0`. -/
theorem ntr_eq_zero_of_primary {z : L} {M p : ℕ} (hp : p.Prime) (hM : 0 < M) (hz : z ^ M = 1)
    (hprimes : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) (hzp : z ^ p ≠ 1) : ntr z = 0 := by
  rw [ntr_root hM hz]
  have hdvd : orderOf z ∣ M := orderOf_dvd_of_pow_eq_one hz
  have hn0 : orderOf z ≠ 0 :=
    (orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨M, hM, hz⟩)).ne'
  have hpow := Nat.eq_prime_pow_of_unique_prime_dvd hn0 (p := p) (fun {d} hd hdz =>
    (Nat.prime_dvd_prime_iff_eq hd hp).mp (hprimes d hd (hdz.trans hdvd)))
  set i := (orderOf z).primeFactorsList.length
  have hi0 : i ≠ 0 := by
    intro h
    rw [h, pow_zero, orderOf_eq_one_iff] at hpow
    exact hzp (by rw [hpow, one_pow])
  have hi1 : i ≠ 1 := by
    intro h
    rw [h, pow_one] at hpow
    exact hzp (by rw [← hpow, pow_orderOf_eq_one])
  rw [hpow, ArithmeticFunction.moebius_apply_prime_pow hp hi0, ite_eq_right_iff.mpr (fun h => absurd h hi1)]
  simp

/-- From `p`-primary bounds to bounds for all roots of unity. -/
theorem GaussBound.of_primary {h : L} {A : ℕ} {c : ℚ} (hA : 0 < A) (hm : h ∈ rootSpan L A)
    (hprim : ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ A) →
      |ntr (y * h)| ≤ c) :
    GaussBound h A c := by
  refine ⟨hA, hm, ?_⟩
  intro y M hM hy
  obtain ⟨M₁, M₂, rfl, hc2, hc12, hpr⟩ := exists_primary_factor M A hM hA
  obtain ⟨u₁, u₂, hu₁, hu₂, rfl⟩ := exists_root_split hc12 hM hy
  have hM₁ : 0 < M₁ := Nat.pos_of_mul_pos_right hM
  have hM₂ : 0 < M₂ := Nat.pos_of_mul_pos_left hM
  have hcop : Nat.Coprime M₂ (M₁ * A) := Nat.coprime_mul_iff_right.mpr ⟨hc12.symm, hc2⟩
  have heq : u₁ * u₂ * h = u₂ * (u₁ * h) := by ring
  rw [heq, ntr_mul_of_mem_rootSpan hM₂ (Nat.mul_pos hM₁ hA) hcop (root_mem_rootSpan hu₂)
    (mul_mem_rootSpan (root_mem_rootSpan hu₁) hm), abs_mul]
  have h1 := abs_ntr_root_le hM₂ hu₂
  have h2 := hprim u₁ M₁ hM₁ hu₁ hpr
  exact mul_le_of_le_one_left ((abs_nonneg _).trans h2) h1 |>.trans' (by
    exact mul_le_mul_of_nonneg_left h2 (abs_nonneg _))

/-! ### Odd primes -/

/-- The quadratic Gauss sum `∑_{a < p} (a / p) ζᵃ`. -/
def gsP (p : ℕ) (ζ : L) : L := ∑ a ∈ range p, (leg p a : L) * ζ ^ a

section Odd

variable {p : ℕ} [hpf : Fact p.Prime] {ζ : L} (hζ : IsPrimitiveRoot ζ p)
include hζ

theorem ntr_zeta_pow_general (c : ℕ) :
    ntr (ζ ^ c) = if c % p = 0 then 1 else -1 / ((p : ℚ) - 1) := by
  have hp := hpf.out
  split_ifs with hc
  · have : ζ ^ c = 1 := by
      rw [← Nat.div_add_mod c p, hc, add_zero, pow_mul, hζ.pow_eq_one, one_pow]
    rw [this, ntr_one]
  · have hcop : Nat.Coprime c p := by
      rw [Nat.coprime_comm, Nat.Prime.coprime_iff_not_dvd hp, Nat.dvd_iff_mod_eq_zero]
      exact hc
    have hpr : IsPrimitiveRoot (ζ ^ c) p := hζ.pow_of_coprime c hcop
    have hroot : (ζ ^ c) ^ p = 1 := hpr.pow_eq_one
    rw [ntr_root hp.pos hroot, ← hpr.eq_orderOf, ArithmeticFunction.moebius_apply_prime hp,
      Nat.totient_prime hp, Nat.cast_sub hp.one_le]
    push_cast
    ring

theorem ntr_zeta_pow_mul_gsP (hp2 : p ≠ 2) (b : ℕ) (hb : b < p) :
    ntr (ζ ^ b * gsP p ζ) = (p : ℚ) / ((p : ℚ) - 1) * (leg p ((p - b) % p) : ℚ) := by
  have hp := hpf.out
  have hp1 : (1 : ℚ) < p := by exact_mod_cast hp.one_lt
  have hexp : ζ ^ b * gsP p ζ = ∑ a ∈ range p, (leg p a : L) * ζ ^ (b + a) := by
    rw [gsP, Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [pow_add]; ring
  rw [hexp, map_sum]
  have hterm : ∀ a ∈ range p, ntr ((leg p a : L) * ζ ^ (b + a)) =
      (leg p a : ℚ) * (-1 / ((p : ℚ) - 1)) +
        ((p : ℚ) / ((p : ℚ) - 1)) * (if (p - b) % p = a then (leg p a : ℚ) else 0) := by
    intro a ha
    rw [Finset.mem_range] at ha
    have := ntr_ratCast_mul (L := L) (leg p a : ℚ) (ζ ^ (b + a))
    push_cast at this
    rw [this, ntr_zeta_pow_general hζ]
    have hiff := mod_add_eq_zero_iff ha hb
    by_cases hba : (b + a) % p = 0
    · simp only [hba, ite_true, hiff.mp hba]
      have hne : (p : ℚ) - 1 ≠ 0 := by linarith
      field_simp
      ring
    · have h' : ¬ (p - b) % p = a := fun h => hba (hiff.mpr h)
      simp only [hba, h', ite_false]
      ring
  rw [Finset.sum_congr rfl hterm, Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum,
    Finset.sum_ite_eq]
  simp only [Finset.mem_range, Nat.mod_lt _ hp.pos, ite_true]
  have h1 : (∑ a ∈ range p, (leg p a : ℚ)) = 0 := by
    exact_mod_cast leg_sum_general p hp2
  rw [h1]
  ring

theorem abs_ntr_zeta_pow_mul_gsP_le (hp2 : p ≠ 2) (b : ℕ) (hb : b < p) :
    |ntr (ζ ^ b * gsP p ζ)| ≤ (p : ℚ) / ((p : ℚ) - 1) := by
  have hp1 : (1 : ℚ) < p := by exact_mod_cast hpf.out.one_lt
  rw [ntr_zeta_pow_mul_gsP hζ hp2 b hb, abs_mul, abs_of_pos (by positivity : (0 : ℚ) < p / (p - 1))]
  exact mul_le_of_le_one_right (by positivity) (abs_leg_le _ _)

omit hpf in
theorem gsP_mem_rootSpan : gsP p ζ ∈ rootSpan L p := by
  unfold gsP
  refine Submodule.sum_mem _ fun a _ => ?_
  have hmem : ζ ^ a ∈ rootSpan L p := root_mem_rootSpan (by
    rw [← pow_mul, mul_comm, pow_mul, hζ.pow_eq_one, one_pow])
  have := Submodule.smul_mem (rootSpan L p) (leg p a : ℚ) hmem
  rw [Rat.smul_def] at this
  push_cast at this
  exact this

/-- **The bound for an odd prime**: `|ntr (y g_p)| ≤ p / (p - 1)` for every root of unity. -/
theorem gaussBound_odd (hp2 : p ≠ 2) : GaussBound (gsP p ζ) p ((p : ℚ) / ((p : ℚ) - 1)) := by
  have hp := hpf.out
  have hp1 : (1 : ℚ) < p := by exact_mod_cast hp.one_lt
  refine GaussBound.of_primary hp.pos (gsP_mem_rootSpan hζ) ?_
  intro y M hM hy hprimes
  by_cases hyp : y ^ p = 1
  · obtain ⟨b, hb, rfl⟩ := hζ.eq_pow_of_pow_eq_one hyp
    exact abs_ntr_zeta_pow_mul_gsP_le hζ hp2 b hb
  · have hzero : ntr (y * gsP p ζ) = 0 := by
      rw [gsP, Finset.mul_sum, map_sum]
      refine Finset.sum_eq_zero fun a _ => ?_
      rw [mul_left_comm]
      have := ntr_ratCast_mul (L := L) (leg p a : ℚ) (y * ζ ^ a)
      push_cast at this
      rw [this]
      have hz : (y * ζ ^ a) ^ (M * p) = 1 := by
        rw [mul_pow, pow_mul, hy, one_pow, one_mul, mul_comm M p, ← pow_mul, mul_comm a,
          pow_mul, pow_mul, hζ.pow_eq_one, one_pow, one_pow]
      have hpr' : ∀ q : ℕ, q.Prime → q ∣ M * p → q ∣ p := by
        intro q hq hqd
        rcases (Nat.Prime.dvd_mul hq).mp hqd with h | h
        · exact hprimes q hq h
        · exact h
      have hzp : (y * ζ ^ a) ^ p ≠ 1 := by
        rw [mul_pow, ← pow_mul, mul_comm a, pow_mul, hζ.pow_eq_one, one_pow, mul_one]
        exact hyp
      rw [ntr_eq_zero_of_primary hp (Nat.mul_pos hM hp.pos) hz hpr' hzp, mul_zero]
    rw [hzero, abs_zero]
    positivity

end Odd

/-! ### The prime `2` -/

section Two

variable {η : L} (hη : IsPrimitiveRoot η 8)
include hη

theorem ntr_eta_pow (n : ℕ) :
    ntr (η ^ n) = if n % 8 = 0 then 1 else if n % 8 = 4 then -1 else 0 := by
  have hrw : η ^ n = η ^ (n % 8) := by
    conv_lhs => rw [← Nat.div_add_mod n 8, pow_add, pow_mul, hη.pow_eq_one, one_pow, one_mul]
  rw [hrw]
  have h8 : n % 8 < 8 := Nat.mod_lt _ (by norm_num)
  have h4 : η ^ 4 = -1 :=
    (hη.pow (by norm_num) (show 8 = 4 * 2 by norm_num)).eq_neg_one_of_two_right
  have hzero : ∀ m : ℕ, ¬ 8 ∣ 2 * m → ntr (η ^ m) = 0 := by
    intro m hm
    apply ntr_eq_zero_of_primary Nat.prime_two (M := 8) (by norm_num)
    · rw [← pow_mul, mul_comm, pow_mul, hη.pow_eq_one, one_pow]
    · intro q hq hqd
      have : q ∣ 2 ^ 3 := by norm_num; exact hqd
      exact hq.dvd_of_dvd_pow this
    · rw [← pow_mul, mul_comm, Ne, hη.pow_eq_one_iff_dvd]
      exact hm
  set m := n % 8 with hm
  interval_cases m
  · simp [ntr_one]
  · rw [hzero 1 (by norm_num)]; simp
  · rw [hzero 2 (by norm_num)]; simp
  · rw [hzero 3 (by norm_num)]; simp
  · rw [h4, map_neg, ntr_one]; simp
  · rw [hzero 5 (by norm_num)]; simp
  · rw [hzero 6 (by norm_num)]; simp
  · rw [hzero 7 (by norm_num)]; simp

theorem eta_add_mem_rootSpan : η + η ^ 7 ∈ rootSpan L 8 := by
  refine add_mem (root_mem_rootSpan hη.pow_eq_one) (root_mem_rootSpan ?_)
  rw [← pow_mul, mul_comm, pow_mul, hη.pow_eq_one, one_pow]

omit [NumberField L] in
theorem eta_add_sq : (η + η ^ 7) ^ 2 = 2 := by
  have h4 : η ^ 4 = -1 :=
    (hη.pow (by norm_num) (show 8 = 4 * 2 by norm_num)).eq_neg_one_of_two_right
  have h8 : η ^ 8 = 1 := hη.pow_eq_one
  have : (η + η ^ 7) ^ 2 = η ^ 2 + 2 * η ^ 8 + η ^ 8 * η ^ 4 * η ^ 2 := by ring
  rw [this, h8, h4]
  ring

/-- **The bound for `2`**: `|ntr (y (η + η⁷))| ≤ 1` for every root of unity. -/
theorem gaussBound_two : GaussBound (η + η ^ 7) 8 1 := by
  refine GaussBound.of_primary (by norm_num) (eta_add_mem_rootSpan hη) ?_
  intro y M hM hy hprimes
  by_cases hy8 : y ^ 8 = 1
  · obtain ⟨c, hc, rfl⟩ := hη.eq_pow_of_pow_eq_one hy8
    rw [mul_add, map_add, ← pow_succ, ← pow_add, ntr_eta_pow hη, ntr_eta_pow hη]
    interval_cases c <;> norm_num
  · have hz : ∀ j : ℕ, ntr (y * η ^ j) = 0 := by
      intro j
      apply ntr_eq_zero_of_primary Nat.prime_two (M := M * 8) (by positivity)
      · rw [mul_pow, pow_mul y, hy, one_pow, one_mul, ← pow_mul,
          show j * (M * 8) = 8 * (j * M) by ring, pow_mul, hη.pow_eq_one, one_pow]
      · intro q hq hqd
        rcases (Nat.Prime.dvd_mul hq).mp hqd with h | h
        · have : q ∣ 2 ^ 3 := by norm_num; exact hprimes q hq h
          exact hq.dvd_of_dvd_pow this
        · have : q ∣ 2 ^ 3 := by norm_num; exact h
          exact hq.dvd_of_dvd_pow this
      · intro h2
        apply hy8
        have : (y * η ^ j) ^ 8 = 1 := by
          rw [show 8 = 2 * 4 by norm_num, pow_mul, h2, one_pow]
        rwa [mul_pow, ← pow_mul, mul_comm j, pow_mul, hη.pow_eq_one, one_pow, mul_one] at this
    rw [mul_add, map_add, show y * η = y * η ^ 1 by rw [pow_one], hz, hz]
    norm_num

end Two

end EvenCert

end AutoTQFT
