import EvenCertificate

/-!
# Normalized traces against the quadratic Gauss sum of `257`

Kernel-checked number theory for the exclusion `(N, κ) = (16, 128)`.

Let `ζ` be a primitive `257`-th root of unity in a number field `L` and
`g = ∑ₐ (a / 257) ζᵃ` the quadratic Gauss sum, so `g² = 257`. For a root of unity `y` whose
order involves only the primes `2` and `257`, write `u y = T(y)` and `v y = T(y g) / 257`,
where `T` is the normalized trace. Then (`ntr_eq_zero_of_pow`, `ntr_mul_gs_eq_zero`,
`eq_pm_zeta_pow`, `uv_pm`):

* if `y ^ 514 ≠ 1`, both `u y` and `v y` vanish (the orders involved are not squarefree);
* otherwise `y = σ ζᵇ` with `σ = ±1`, and `u y = σ T(ζᵇ)`, `v y = σ (b / 257) / 256`.

The Legendre-symbol facts used (the symbol sums to zero, `-1` and `2` are squares mod `257`)
are checked by `decide +kernel`; Euler's criterion connects `leg` with `quadraticChar`.
No `native_decide` is used.
-/

namespace AutoTQFT

namespace EvenCert

namespace P257

open Finset

instance fact257 : Fact (Nat.Prime 257) := ⟨by norm_num⟩

theorem leg_sum : ∑ a ∈ range 257, leg 257 a = 0 := by decide +kernel

theorem leg_neg : ∀ b < 257, leg 257 ((257 - b) % 257) = leg 257 b := by decide +kernel

theorem leg_two : ∀ b < 257, leg 257 (2 * b % 257) = leg 257 b := by decide +kernel

theorem leg_cases : ∀ b < 257, b ≠ 0 → leg 257 b = 1 ∨ leg 257 b = -1 := by decide +kernel

theorem leg_zero : leg 257 0 = 0 := by decide

/-- Euler's criterion: `leg` is the quadratic character of `ZMod 257`. -/
theorem hleg : ∀ a : ℕ, a < 257 →
    (quadraticChar (ZMod 257) (a : ZMod 257) : ℤ) = leg 257 a := by
  intro a ha
  have hc : ringChar (ZMod 257) ≠ 2 := by rw [ZMod.ringChar_zmod_n]; norm_num
  unfold leg
  by_cases h0 : a % 257 = 0
  · have : a = 0 := by omega
    subst this; simp
  · simp only [h0, ite_false]
    have hne : (a : ZMod 257) ≠ 0 := by
      rw [Ne, ZMod.natCast_eq_zero_iff]; omega
    rw [quadraticChar_eq_pow_of_char_ne_two hc hne, ZMod.card]
    have key : (a : ZMod 257) ^ (257 / 2) = 1 ↔ a ^ ((257 - 1) / 2) % 257 = 1 := by
      rw [show (257 - 1) / 2 = 257 / 2 by norm_num, ← Nat.cast_pow, ← Nat.cast_one,
        ZMod.natCast_eq_natCast_iff']
    by_cases h1 : a ^ ((257 - 1) / 2) % 257 = 1
    · simp [h1, key.mpr h1]
    · simp [h1, mt key.mp h1]

variable {L : Type*} [Field L] [NumberField L]

/-- The quadratic Gauss sum of `257` in the primitive root `ζ`. -/
def gs (ζ : L) : L := ∑ a ∈ range 257, (leg 257 a : L) * ζ ^ a

omit [NumberField L] in
theorem gs_sq [CharZero L] {ζ : L} (hζ : IsPrimitiveRoot ζ 257) : gs ζ ^ 2 = (257 : L) := by
  have h := gauss_sum_sq 257 (by norm_num) hζ hleg
  have hχ : (ZMod.χ₄ (257 : ℕ) : L) = 1 := by
    rw [ZMod.χ₄_nat_one_mod_four (by norm_num)]
    simp
  rw [hχ, one_mul] at h
  simpa [gs] using h

/-- The normalized trace of a power of `ζ`. -/
theorem ntr_zeta_pow {ζ : L} (hζ : IsPrimitiveRoot ζ 257) (c : ℕ) :
    ntr (ζ ^ c) = if c % 257 = 0 then 1 else -1 / 256 := by
  split_ifs with hc
  · have : ζ ^ c = 1 := by
      rw [← Nat.div_add_mod c 257, hc, add_zero, pow_mul, hζ.pow_eq_one, one_pow]
    rw [this, ntr_one]
  · have hcop : Nat.Coprime c 257 := by
      rw [Nat.coprime_comm, Nat.Prime.coprime_iff_not_dvd (by norm_num)]
      omega
    have hp : IsPrimitiveRoot (ζ ^ c) 257 := hζ.pow_of_coprime c hcop
    have hroot : (ζ ^ c) ^ 257 = 1 := hp.pow_eq_one
    rw [ntr_root (by norm_num) hroot, ← hp.eq_orderOf,
      ArithmeticFunction.moebius_apply_prime (by norm_num), Nat.totient_prime (by norm_num)]
    norm_num

/-- The normalized trace of `ζᵇ g`. -/
theorem ntr_zeta_pow_mul_gs {ζ : L} (hζ : IsPrimitiveRoot ζ 257) (b : ℕ) (hb : b < 257) :
    ntr (ζ ^ b * gs ζ) = 257 / 256 * (leg 257 b : ℚ) := by
  have hexp : ζ ^ b * gs ζ = ∑ a ∈ range 257, (leg 257 a : L) * ζ ^ (b + a) := by
    rw [gs, Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [pow_add]; ring
  rw [hexp, map_sum]
  have hterm : ∀ a ∈ range 257, ntr ((leg 257 a : L) * ζ ^ (b + a)) =
      (leg 257 a : ℚ) * (-1 / 256) +
        (257 / 256) * (if (257 - b) % 257 = a then (leg 257 a : ℚ) else 0) := by
    intro a ha
    rw [Finset.mem_range] at ha
    have := ntr_ratCast_mul (L := L) (leg 257 a : ℚ) (ζ ^ (b + a))
    push_cast at this
    rw [this, ntr_zeta_pow hζ]
    by_cases hba : (b + a) % 257 = 0
    · have h' : (257 - b) % 257 = a := by omega
      simp only [hba, ite_true, h']
      ring
    · have h' : ¬ (257 - b) % 257 = a := by omega
      simp only [hba, h', ite_false]
      ring
  rw [Finset.sum_congr rfl hterm, Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum,
    Finset.sum_ite_eq]
  simp only [Finset.mem_range, Nat.mod_lt _ (show 0 < 257 by norm_num), ite_true]
  have h1 : (∑ a ∈ range 257, (leg 257 a : ℚ)) = 0 := by exact_mod_cast leg_sum
  rw [h1, leg_neg b hb]
  ring

theorem ntr_intCast_mul' (q : ℤ) (x : L) : ntr ((q : L) * x) = q * ntr x := by
  have := ntr_ratCast_mul (q : ℚ) x
  push_cast at this
  exact this

/-- A root of unity of order involving only `2` and `257`, with `y ^ 514 ≠ 1`, has trace `0`. -/
theorem ntr_eq_zero_of_pow {y : L} {M : ℕ} (hM : 0 < M) (hy : y ^ M = 1)
    (hprime : ∀ p : ℕ, p.Prime → p ∣ M → p ∣ 514) (hne : y ^ 514 ≠ 1) : ntr y = 0 := by
  have := ntr_mul_root_eq_zero (ω := (1 : L)) (G := 1) (r := 514) hM one_pos hy (one_pow 1)
    (by intro p hp hd; rw [mul_one] at hd; exact hprime p hp hd) (by rwa [one_mul])
  rwa [mul_one] at this

theorem ntr_mul_gs_eq_zero {ζ y : L} (hζ : IsPrimitiveRoot ζ 257) {M : ℕ} (hM : 0 < M)
    (h257 : 257 ∣ M) (hy : y ^ M = 1) (hprime : ∀ p : ℕ, p.Prime → p ∣ M → p ∣ 514)
    (hne : y ^ 514 ≠ 1) : ntr (y * gs ζ) = 0 := by
  rw [gs, Finset.mul_sum, map_sum]
  refine Finset.sum_eq_zero fun a _ => ?_
  rw [mul_left_comm, ntr_intCast_mul']
  have hζM : ζ ^ M = 1 := (hζ.pow_eq_one_iff_dvd M).mpr h257
  have h514 : ζ ^ 514 = 1 := (hζ.pow_eq_one_iff_dvd 514).mpr (by norm_num)
  have hyM : (y * ζ ^ a) ^ M = 1 := by
    rw [mul_pow, hy, one_mul, ← pow_mul, mul_comm, pow_mul, hζM, one_pow]
  have hy514 : (y * ζ ^ a) ^ 514 ≠ 1 := by
    rw [mul_pow, ← pow_mul, mul_comm a, pow_mul, h514, one_pow, mul_one]
    exact hne
  rw [ntr_eq_zero_of_pow hM hyM hprime hy514, mul_zero]

omit [NumberField L] in
/-- A `514`-th root of unity is `± ζᵇ`. -/
theorem eq_pm_zeta_pow {ζ y : L} (hζ : IsPrimitiveRoot ζ 257) (hy : y ^ 514 = 1) :
    ∃ σ : ℤ, (σ = 1 ∨ σ = -1) ∧ ∃ b < 257, y = (σ : L) * ζ ^ b := by
  have hsq : y ^ 257 * y ^ 257 = 1 := by rw [← pow_add]; exact hy
  rcases mul_self_eq_one_iff.mp hsq with h | h
  · obtain ⟨b, hb, hby⟩ := hζ.eq_pow_of_pow_eq_one h
    exact ⟨1, Or.inl rfl, b, hb, by rw [hby]; simp⟩
  · have h' : (-y) ^ 257 = 1 := by
      rw [Odd.neg_pow (by decide), h, neg_neg]
    obtain ⟨b, hb, hby⟩ := hζ.eq_pow_of_pow_eq_one h'
    exact ⟨-1, Or.inr rfl, b, hb, by rw [hby]; simp⟩

/-- The trace data of `± ζᵇ` and of its square. -/
theorem uv_pm {ζ : L} [CharZero L] (hζ : IsPrimitiveRoot ζ 257) (σ : ℤ) (hσ : σ = 1 ∨ σ = -1)
    (b : ℕ) (hb : b < 257) :
    ntr ((σ : L) * ζ ^ b) = σ * (if b = 0 then 1 else -1 / 256) ∧
    ntr ((σ : L) * ζ ^ b * gs ζ) / 257 = σ * (leg 257 b : ℚ) / 256 ∧
    ntr (((σ : L) * ζ ^ b) ^ 2) = (if b = 0 then 1 else -1 / 256) ∧
    ntr (((σ : L) * ζ ^ b) ^ 2 * gs ζ) / 257 = (leg 257 b : ℚ) / 256 := by
  have hσ2 : (σ : L) ^ 2 = 1 := by rcases hσ with rfl | rfl <;> simp
  have hsq : ((σ : L) * ζ ^ b) ^ 2 = ζ ^ (2 * b % 257) := by
    rw [mul_pow, hσ2, one_mul, ← pow_mul, mul_comm b 2]
    conv_lhs => rw [← Nat.div_add_mod (2 * b) 257]
    rw [pow_add, pow_mul, hζ.pow_eq_one, one_pow, one_mul]
  have hb0 : (b % 257 = 0 ↔ b = 0) := by omega
  have h2b0 : (2 * b % 257 % 257 = 0 ↔ b = 0) := by omega
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [ntr_intCast_mul', ntr_zeta_pow hζ]
    simp only [hb0]
  · rw [mul_assoc, ntr_intCast_mul', ntr_zeta_pow_mul_gs hζ b hb]
    ring
  · rw [hsq, ntr_zeta_pow hζ]
    simp only [h2b0]
  · rw [hsq, ntr_zeta_pow_mul_gs hζ _ (Nat.mod_lt _ (by norm_num)), leg_two b hb]
    ring

section Classify

variable [CharZero L] {ζ : L} (hζ : IsPrimitiveRoot ζ 257) {M : ℕ} (hM : 0 < M)
  (h257 : 257 ∣ M) (hprime : ∀ p : ℕ, p.Prime → p ∣ M → p ∣ 514)
include hζ hM h257 hprime

/-- Size bounds for the two trace coordinates of an `M`-th root of unity. -/
theorem uv_bound {y : L} (hy : y ^ M = 1) :
    |ntr y| ≤ 1 ∧ |ntr (y * gs ζ) / 257| ≤ 1 / 256 := by
  by_cases hne : y ^ 514 = 1
  · obtain ⟨σ, hσ, b, hb, rfl⟩ := eq_pm_zeta_pow hζ hne
    obtain ⟨h1, h2, -, -⟩ := uv_pm hζ σ hσ b hb
    rw [h1, h2]
    have hl : leg 257 b = 0 ∨ leg 257 b = 1 ∨ leg 257 b = -1 := by
      by_cases hb0 : b = 0
      · left; rw [hb0]; exact leg_zero
      · right; exact leg_cases b hb hb0
    rcases hσ with rfl | rfl <;> rcases hl with hl | hl | hl <;> rw [hl] <;>
      split_ifs <;> norm_num
  · rw [ntr_eq_zero_of_pow hM hy hprime hne, ntr_mul_gs_eq_zero hζ hM h257 hy hprime hne]
    norm_num

/-- The first certificate functional is at most `1` on every `M`-th root of unity. -/
theorem cert_one {y : L} (hy : y ^ M = 1) (ε : ℚ) (hε : ε = 1 ∨ ε = -1) :
    -3 / 2 * ntr y - ε * 511 / 2 * (ntr (y * gs ζ) / 257) - 1 / 2 * ntr (y ^ 2) +
      ε * 3 / 2 * (ntr (y ^ 2 * gs ζ) / 257) ≤ 1 := by
  by_cases hne : y ^ 514 = 1
  · obtain ⟨σ, hσ, b, hb, rfl⟩ := eq_pm_zeta_pow hζ hne
    obtain ⟨h1, h2, h3, h4⟩ := uv_pm hζ σ hσ b hb
    rw [h1, h2, h3, h4]
    by_cases hb0 : b = 0
    · subst hb0
      rw [leg_zero]
      rcases hσ with rfl | rfl <;> norm_num
    · rcases leg_cases b hb hb0 with hl | hl <;> rw [hl] <;> simp only [hb0, ite_false] <;>
        rcases hσ with rfl | rfl <;> rcases hε with rfl | rfl <;> norm_num
  · have hy2 : (y ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hy, one_pow]
    obtain ⟨hu, hv⟩ := uv_bound hζ hM h257 hprime hy2
    rw [ntr_eq_zero_of_pow hM hy hprime hne, ntr_mul_gs_eq_zero hζ hM h257 hy hprime hne]
    rw [abs_le] at hu hv
    rcases hε with rfl | rfl <;> linarith [hu.1, hu.2, hv.1, hv.2]

/-- The second certificate functional is at most `1` on every `M`-th root of unity. -/
theorem cert_two {y : L} (hy : y ^ M = 1) (ε : ℚ) (hε : ε = 1 ∨ ε = -1) :
    -256 * ε * (ntr (y ^ 2 * gs ζ) / 257) ≤ 1 := by
  have hy2 : (y ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hy, one_pow]
  obtain ⟨-, hv⟩ := uv_bound hζ hM h257 hprime hy2
  rw [abs_le] at hv
  rcases hε with rfl | rfl <;> linarith [hv.1, hv.2]

end Classify

end P257

end EvenCert

end AutoTQFT
