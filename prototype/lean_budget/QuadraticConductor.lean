import ConductorDoubling

/-!
# The conductor of a real quadratic subfield of a cyclotomic field

**Conductor–discriminant for quadratic fields** (the direction needed here). Let `s` be a
squarefree natural number, `f = s` if `s ≡ 1 (mod 4)` and `f = 4s` otherwise (the conductor of
`ℚ(√s)`). If `√s ∈ ℚ(ζ_m) ⊆ ℚ(ζ_M)` then `f ∣ m` (`sqrt_mem_cyclotomic_conductor_dvd`).

Proof, without ramification theory:
1. (`jacobi_character`) For odd `u` prime to `M s` and `σ_u : ζ ↦ ζ^u`, `σ_u(√s) = (s/u) √s`
   with the Jacobi symbol `(s/u)`: by induction on the prime factors of `u`, using the
   Frobenius congruence (`quadratic_frobenius`) for each prime factor.
2. If `√s ∈ ℚ(ζ_m)` then `σ_u` fixes `√s` whenever `u ≡ 1 (mod m)`, so `(s/u) = 1` for all such
   odd `u` prime to `m s`.
3. (`fundDisc_dvd_of_jacobi`) Elementary: if `(s/u) = 1` for every odd `u ≡ 1 (mod m)` prime to
   `m s`, then `f ∣ m`. For an odd prime `q ∣ s` with `q ∤ m`, the Chinese remainder theorem
   gives `u ≡ 1 (mod 8 m s/q)` with `u` a non-residue mod `q`, and quadratic reciprocity gives
   `(s/u) = -1`; similarly `u ≡ 3 (mod 4)` (for `s ≡ 3 (mod 4)`, `4 ∤ m`) and `u ≡ 5 (mod 8)`
   (for `s ≡ 2 (mod 4)`, `8 ∤ m`).

**Application** (`CentreDataEven.conductor_doubling_dvd`): finishing
`second_moment_conductor_doubling`: for centre data of a spherical rank-one extension with
irrational `d`, `k ≥ 3`, `Δ = κ² + 4N = c² s` with `s` squarefree, the twist modulus satisfies
`2 f ∣ M`.
-/

namespace AutoTQFT

open Finset

/-! ### The elementary part -/

/-- The conductor `f` of `ℚ(√s)` for squarefree `s > 0`: `s` if `s ≡ 1 (mod 4)`, else `4 s`. -/
def quadConductor (s : ℕ) : ℕ := if s % 4 = 1 then s else 4 * s

theorem jacobi_eq_one_of_modEq (a u : ℕ) (hu : Odd u) (h : u ≡ 1 [MOD 4 * a]) :
    jacobiSym a u = 1 := by
  rw [jacobiSym.mod_right' a hu, h, ← jacobiSym.mod_right' a odd_one, jacobiSym.one_right]

theorem coprime_of_modEq_one {u n : ℕ} (h : u ≡ 1 [MOD n]) : u.Coprime n := by
  have := Nat.ModEq.gcd_eq h
  rw [Nat.gcd_one_left] at this; exact this

theorem jacobi_self_one (s u : ℕ) (h : u ≡ 1 [MOD s]) : jacobiSym u s = 1 := by
  rw [jacobiSym.mod_left, ← jacobiSym.one_left s, jacobiSym.mod_left 1]
  congr 1
  have : ((u % s : ℕ) : ℤ) = ((1 % s : ℕ) : ℤ) := by rw [h]
  push_cast at this; exact this

theorem odd_prime_dvd_of_jacobi (m s : ℕ) (hs : Squarefree s)
    (H : ∀ u, Odd u → u.Coprime (m * s) → u ≡ 1 [MOD m] → jacobiSym s u = 1)
    (q : ℕ) (hq : q.Prime) (hq2 : q ≠ 2) (hqs : q ∣ s) : q ∣ m := by
  by_contra hqm
  obtain ⟨s₁, rfl⟩ := hqs
  have hqs₁ : ¬ q ∣ s₁ := by
    rintro ⟨t, rfl⟩
    have := hs q ⟨t, by ring⟩
    exact hq.not_isUnit (Nat.isUnit_iff.mpr (Nat.isUnit_iff.mp this))
  have := Fact.mk hq
  obtain ⟨r, hr⟩ : ∃ r : ZMod q, ¬ IsSquare r :=
    FiniteField.exists_nonsquare (by rw [ZMod.ringChar_zmod_n]; exact hq2)
  have hr0 : r ≠ 0 := by rintro rfl; exact hr ⟨0, by simp⟩
  set L := 4 * (2 * m * s₁) with hL
  have hcop : L.Coprime q := by
    rw [Nat.coprime_comm, Nat.Prime.coprime_iff_not_dvd hq]
    intro hd
    rcases (Nat.Prime.dvd_mul hq).mp hd with h | h
    · have := Nat.le_of_dvd (by norm_num) h
      interval_cases q <;> simp_all (config := {decide := true})
    rcases (Nat.Prime.dvd_mul hq).mp h with h | h
    · rcases (Nat.Prime.dvd_mul hq).mp h with h | h
      · exact hq2 ((Nat.prime_dvd_prime_iff_eq hq Nat.prime_two).mp h)
      · exact hqm h
    · exact hqs₁ h
  obtain ⟨u, hu1, hur⟩ := Nat.chineseRemainder hcop 1 r.val
  have hmod : ∀ d, d ∣ L → u ≡ 1 [MOD d] := fun d hd => Nat.ModEq.of_dvd hd hu1
  have hodd : Odd u := by
    have := hmod 2 ⟨2 * m * s₁ * 2, by rw [hL]; ring⟩
    rw [Nat.odd_iff]; exact this
  have hum : u ≡ 1 [MOD m] := hmod m ⟨8 * s₁, by rw [hL]; ring⟩
  have hus₁ : u ≡ 1 [MOD 4 * s₁] := hmod (4 * s₁) ⟨2 * m, by rw [hL]; ring⟩
  have hus₁' : u ≡ 1 [MOD s₁] := hmod s₁ ⟨8 * m, by rw [hL]; ring⟩
  have hrval : 0 < r.val := by
    rw [Nat.pos_iff_ne_zero, Ne, ZMod.val_eq_zero]; exact hr0
  have huq : u.Coprime q := by
    have := Nat.ModEq.gcd_eq hur
    rw [Nat.Coprime, this, Nat.gcd_comm, ← Nat.Coprime, Nat.Prime.coprime_iff_not_dvd hq]
    intro hd; exact absurd (Nat.le_of_dvd hrval hd) (not_le.mpr (ZMod.val_lt r))
  have hcop' : u.Coprime (m * (q * s₁)) :=
    Nat.Coprime.mul_right (coprime_of_modEq_one hum)
      (Nat.Coprime.mul_right huq (coprime_of_modEq_one hus₁'))
  have hJ := H u hodd hcop' hum
  have hJ1 : jacobiSym s₁ u = 1 := jacobi_eq_one_of_modEq s₁ u hodd hus₁
  have hJq : jacobiSym q u = -1 := by
    have hu4 : u % 4 = 1 := hmod 4 ⟨2 * m * s₁, by rw [hL]⟩
    rw [← jacobiSym.quadratic_reciprocity_one_mod_four hu4 (hq.odd_of_ne_two hq2),
      jacobiSym.mod_left]
    have : ((u : ℤ) % (q : ℤ)) = ((r.val : ℕ) : ℤ) := by
      have := hur
      rw [Nat.ModEq] at this
      rw [← Int.natCast_mod, this, Nat.mod_eq_of_lt (ZMod.val_lt r)]
    rw [this, ← jacobiSym.legendreSym.to_jacobiSym, legendreSym.eq_neg_one_iff]
    simpa using hr
  push_cast at hJ
  rw [jacobiSym.mul_left, hJq, hJ1] at hJ
  norm_num at hJ

theorem four_dvd_of_jacobi (m s : ℕ) (hs3 : s % 4 = 3)
    (H : ∀ u, Odd u → u.Coprime (m * s) → u ≡ 1 [MOD m] → jacobiSym s u = 1) : 4 ∣ m := by
  by_contra h4
  have hm0 : m ≠ 0 := by rintro rfl; exact h4 (dvd_zero 4)
  obtain ⟨a, mo, hmo, rfl⟩ := Nat.exists_eq_two_pow_mul_odd hm0
  have ha : a ≤ 1 := by
    by_contra ha
    have : (4 : ℕ) = 2 ^ 2 := rfl
    exact h4 (Dvd.dvd.mul_right (by rw [this]; exact pow_dvd_pow 2 (by omega)) _)
  have hsodd : Odd s := by rw [Nat.odd_iff]; omega
  have hcop : (mo * s).Coprime 4 := by
    have : (mo * s).Coprime 2 := Nat.coprime_mul_iff_left.mpr
      ⟨Nat.coprime_two_right.mpr hmo, Nat.coprime_two_right.mpr hsodd⟩
    simpa using Nat.Coprime.pow_right 2 this
  obtain ⟨u, hu1, hu3⟩ := Nat.chineseRemainder hcop 1 3
  have hu4 : u % 4 = 3 := hu3
  have hodd : Odd u := by rw [Nat.odd_iff]; omega
  have hmo1 : u ≡ 1 [MOD mo] := Nat.ModEq.of_dvd ⟨s, rfl⟩ hu1
  have hs1 : u ≡ 1 [MOD s] := Nat.ModEq.of_dvd ⟨mo, by ring⟩ hu1
  have h2a : u ≡ 1 [MOD 2 ^ a] := by
    interval_cases a
    · exact Nat.modEq_one
    · show u % 2 = 1 % 2; omega
  have hum : u ≡ 1 [MOD 2 ^ a * mo] :=
    (Nat.modEq_and_modEq_iff_modEq_mul (Nat.Coprime.pow_left a
      (Nat.coprime_two_left.mpr hmo))).mp ⟨h2a, hmo1⟩
  have hJ := H u hodd (Nat.Coprime.mul_right (coprime_of_modEq_one hum)
    (coprime_of_modEq_one hs1)) hum
  rw [jacobiSym.quadratic_reciprocity_three_mod_four hs3 hu4, jacobi_self_one s u hs1] at hJ
  norm_num at hJ

theorem eight_dvd_of_jacobi (m s : ℕ) (hs2 : s % 4 = 2)
    (H : ∀ u, Odd u → u.Coprime (m * s) → u ≡ 1 [MOD m] → jacobiSym s u = 1) : 8 ∣ m := by
  by_contra h8
  have hm0 : m ≠ 0 := by rintro rfl; exact h8 (dvd_zero 8)
  obtain ⟨a, mo, hmo, rfl⟩ := Nat.exists_eq_two_pow_mul_odd hm0
  have ha : a ≤ 2 := by
    by_contra ha
    have : (8 : ℕ) = 2 ^ 3 := rfl
    exact h8 (Dvd.dvd.mul_right (by rw [this]; exact pow_dvd_pow 2 (by omega)) _)
  obtain ⟨s', rfl⟩ : ∃ s', s = 2 * s' := ⟨s / 2, by omega⟩
  have hsodd : Odd s' := by rw [Nat.odd_iff]; omega
  have hcop : (mo * s').Coprime 8 := by
    have : (mo * s').Coprime 2 := Nat.coprime_mul_iff_left.mpr
      ⟨Nat.coprime_two_right.mpr hmo, Nat.coprime_two_right.mpr hsodd⟩
    simpa using Nat.Coprime.pow_right 3 this
  obtain ⟨u, hu1, hu5⟩ := Nat.chineseRemainder hcop 1 5
  have hu8 : u % 8 = 5 := hu5
  have hodd : Odd u := by rw [Nat.odd_iff]; omega
  have hmo1 : u ≡ 1 [MOD mo] := Nat.ModEq.of_dvd ⟨s', rfl⟩ hu1
  have hs1 : u ≡ 1 [MOD s'] := Nat.ModEq.of_dvd ⟨mo, by ring⟩ hu1
  have h2a : u ≡ 1 [MOD 2 ^ a] := by
    interval_cases a
    · exact Nat.modEq_one
    · show u % 2 = 1 % 2; omega
    · show u % 4 = 1 % 4; omega
  have hum : u ≡ 1 [MOD 2 ^ a * mo] :=
    (Nat.modEq_and_modEq_iff_modEq_mul (Nat.Coprime.pow_left a
      (Nat.coprime_two_left.mpr hmo))).mp ⟨h2a, hmo1⟩
  have hu2 : u.Coprime 2 := Nat.coprime_two_right.mpr hodd
  have hJ := H u hodd (Nat.Coprime.mul_right (coprime_of_modEq_one hum)
    (Nat.Coprime.mul_right hu2 (coprime_of_modEq_one hs1))) hum
  push_cast at hJ
  rw [jacobiSym.mul_left, jacobiSym.at_two hodd, ZMod.χ₈_nat_eq_if_mod_eight,
    ← jacobiSym.quadratic_reciprocity_one_mod_four (by omega) hsodd,
    jacobi_self_one s' u hs1] at hJ
  simp [hu8] at hJ
  omega

theorem sqfree_dvd_of_primes (n m : ℕ) (hn : Squarefree n) (h : ∀ q, q.Prime → q ∣ n → q ∣ m) :
    n ∣ m := by
  rw [← Nat.prod_primeFactors_of_squarefree hn]
  exact Finset.prod_primes_dvd m (fun a ha => (Nat.prime_of_mem_primeFactors ha).prime)
    (fun a ha => h a (Nat.prime_of_mem_primeFactors ha) (Nat.dvd_of_mem_primeFactors ha))

theorem quadConductor_dvd_of_parts (m s : ℕ) (hs : Squarefree s)
    (hodd : ∀ q, q.Prime → q ≠ 2 → q ∣ s → q ∣ m)
    (h3 : s % 4 = 3 → 4 ∣ m) (h2 : s % 4 = 2 → 8 ∣ m) : quadConductor s ∣ m := by
  have hodd' : ∀ n, n ∣ s → Odd n → n ∣ m := by
    intro n hn hno
    refine sqfree_dvd_of_primes n m (hs.squarefree_of_dvd hn) fun q hq hqn => ?_
    refine hodd q hq ?_ (hqn.trans hn)
    rintro rfl; exact (Nat.not_even_iff_odd.mpr hno) (even_iff_two_dvd.mpr hqn)
  have hs4 : s % 4 ≠ 0 := by
    intro h0
    have := hs 2 ⟨s / 4, by omega⟩
    simp at this
  unfold quadConductor
  by_cases h1 : s % 4 = 1
  · simp only [h1, ↓reduceIte]; exact hodd' s dvd_rfl (by rw [Nat.odd_iff]; omega)
  simp only [h1, ↓reduceIte]
  rcases (by omega : s % 4 = 2 ∨ s % 4 = 3) with h | h
  · obtain ⟨s', rfl⟩ : ∃ s', s = 2 * s' := ⟨s / 2, by omega⟩
    have hs' : s' ∣ m := hodd' s' ⟨2, by ring⟩ (by rw [Nat.odd_iff]; omega)
    have : 8 * s' ∣ m := Nat.Coprime.mul_dvd_of_dvd_of_dvd
      (Nat.Coprime.pow_left 3 (Nat.coprime_two_left.mpr (by rw [Nat.odd_iff]; omega)) :
        Nat.Coprime (2 ^ 3) s') (h2 h) hs'
    rw [show 4 * (2 * s') = 8 * s' by ring]; exact this
  · exact Nat.Coprime.mul_dvd_of_dvd_of_dvd
      (Nat.Coprime.pow_left 2 (Nat.coprime_two_left.mpr (by rw [Nat.odd_iff]; omega)) :
        Nat.Coprime (2 ^ 2) s) (h3 h) (hodd' s dvd_rfl (by rw [Nat.odd_iff]; omega))

/-- **Conductor from a trivial Jacobi character.** If the Jacobi symbol `(s/u)` equals `1` for
every odd `u ≡ 1 (mod m)` prime to `m s`, then the conductor of `ℚ(√s)` divides `m`. -/
theorem quadConductor_dvd_of_jacobi (m s : ℕ) (hs : Squarefree s)
    (H : ∀ u, Odd u → u.Coprime (m * s) → u ≡ 1 [MOD m] → jacobiSym s u = 1) :
    quadConductor s ∣ m :=
  quadConductor_dvd_of_parts m s hs (odd_prime_dvd_of_jacobi m s hs H)
    (fun h => four_dvd_of_jacobi m s h H) (fun h => eight_dvd_of_jacobi m s h H)

/-! ### The Galois part -/

section Galois

variable {K : Type*} [Field K] [CharZero K] {M : ℕ} [NeZero M] [IsCyclotomicExtension {M} ℚ K]

/-- Automorphisms of `ℚ(ζ_M)` are determined by their value on `ζ`. -/
theorem aut_ext_of_zeta {ζ : K} (hζ : IsPrimitiveRoot ζ M) {σ τ : K ≃ₐ[ℚ] K}
    (h : σ ζ = τ ζ) : σ = τ := by
  have htop := IsCyclotomicExtension.adjoin_primitive_root_eq_top (A := ℚ) hζ
  have := AlgHom.ext_of_adjoin_eq_top htop (φ₁ := (σ : K →ₐ[ℚ] K)) (φ₂ := (τ : K →ₐ[ℚ] K))
    (by intro x hx; rw [Set.mem_singleton_iff.mp hx]; exact h)
  ext x; exact congrArg (fun f : K →ₐ[ℚ] K => f x) this

/-- **The Galois action on `√s` is the Jacobi symbol.** For odd `u` prime to `M s` and
`σ : ζ ↦ ζ^u`, `σ(t) = (s/u) t` where `t² = s`, `t` integral. -/
theorem jacobi_character {ζ : K} (hζ : IsPrimitiveRoot ζ M) {t : K} (ht : IsIntegral ℤ t)
    (s : ℕ) (hts : t ^ 2 = (s : K)) :
    ∀ u : ℕ, Odd u → u.Coprime (M * s) → ∀ σ : K ≃ₐ[ℚ] K, σ ζ = ζ ^ u →
      σ t = (jacobiSym s u : K) * t := by
  intro u
  induction u using Nat.recOnMul with
  | zero => intro h; exact absurd h (by decide)
  | one =>
    intro _ _ σ hσ
    have : σ = AlgEquiv.refl := aut_ext_of_zeta hζ (by rw [hσ, pow_one]; rfl)
    rw [this, jacobiSym.one_right]; simp
  | prime p hp =>
    intro hodd hcop σ hσ
    have := Fact.mk hp
    have hp2 : p ≠ 2 := by rintro rfl; exact (Nat.not_odd_iff_even.mpr even_two) hodd
    have hps : ¬ (p : ℤ) ∣ (s : ℤ) := by
      intro hd
      have : p ∣ s := Int.natCast_dvd_natCast.mp hd
      exact (Nat.Prime.coprime_iff_not_dvd hp).mp
        (Nat.Coprime.coprime_dvd_right (dvd_mul_left s M) hcop) this
    -- `σ t = ± t`
    have hsq : (σ t) ^ 2 = t ^ 2 := by rw [← map_pow, hts, map_natCast]
    have hpm : σ t = t ∨ σ t = -t := by
      have : (σ t - t) * (σ t + t) = 0 := by linear_combination hsq
      rcases mul_eq_zero.mp this with h | h
      · left; linear_combination h
      · right; linear_combination h
    have hleg : ∀ ε : ℤ, σ t = (ε : K) * t → (ε = 1 ∨ ε = -1) → jacobiSym s p = ε := by
      intro ε hε hε1
      have hdvd := quadratic_frobenius hζ p hp2 σ hσ ht (s : ℤ) ε (by rw [hts]; push_cast; rfl)
        hps hε
      rw [← jacobiSym.legendreSym.to_jacobiSym]
      have hpow := legendreSym.eq_pow p (s : ℤ)
      have hp2' : p / 2 = (p - 1) / 2 := by obtain ⟨r, rfl⟩ := hodd; omega
      rw [hp2'] at hpow
      have hz : ((legendreSym p s : ℤ) : ZMod p) = (ε : ZMod p) := by
        rw [hpow]
        have := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hdvd
        push_cast at this ⊢; linear_combination this
      have hl := legendreSym.eq_one_or_neg_one p (a := (s : ℤ)) (by
        rw [Ne, ZMod.intCast_zmod_eq_zero_iff_dvd]; exact hps)
      have hp3 : 3 ≤ p := by have := hp.two_le; omega
      have h2 : ((2 : ℤ) : ZMod p) ≠ 0 := by
        rw [Ne, ZMod.intCast_zmod_eq_zero_iff_dvd]
        intro hd; have := Int.le_of_dvd (by norm_num) hd; omega
      rcases hl with hl | hl <;> rcases hε1 with h | h <;> subst h <;> rw [hl] at hz ⊢ <;>
        first
        | rfl
        | (exfalso; apply h2; push_cast at hz ⊢; linear_combination hz)
        | (exfalso; apply h2; push_cast at hz ⊢; linear_combination -hz)
    rcases hpm with h | h
    · rw [hleg 1 (by rw [h]; simp) (Or.inl rfl), h]; simp
    · rw [hleg (-1) (by rw [h]; simp) (Or.inr rfl), h]; simp
  | mul a b iha ihb =>
    intro hodd hcop σ hσ
    have hao : Odd a := (Nat.odd_mul.mp hodd).1
    have hbo : Odd b := (Nat.odd_mul.mp hodd).2
    have hac : a.Coprime (M * s) := Nat.Coprime.coprime_dvd_left (dvd_mul_right a b) hcop
    have hbc : b.Coprime (M * s) := Nat.Coprime.coprime_dvd_left (dvd_mul_left b a) hcop
    obtain ⟨σa, hσa⟩ := exists_aut_pow_of_coprime (F := K) M
      (Nat.Coprime.coprime_dvd_right (dvd_mul_right M s) hac)
    obtain ⟨σb, hσb⟩ := exists_aut_pow_of_coprime (F := K) M
      (Nat.Coprime.coprime_dvd_right (dvd_mul_right M s) hbc)
    have hσa' : σa ζ = ζ ^ a := hσa ζ hζ.pow_eq_one
    have hσb' : σb ζ = ζ ^ b := hσb ζ hζ.pow_eq_one
    have hcomp : σ = σb.trans σa := by
      apply aut_ext_of_zeta hζ
      rw [hσ, AlgEquiv.trans_apply, hσb', map_pow, hσa', ← pow_mul, mul_comm a b]
    have ha0 : a ≠ 0 := by rintro rfl; simp at hao
    have hb0 : b ≠ 0 := by rintro rfl; simp at hbo
    have : NeZero a := ⟨ha0⟩
    have : NeZero b := ⟨hb0⟩
    rw [hcomp, AlgEquiv.trans_apply, ihb hbo hbc σb hσb', map_mul, iha hao hac σa hσa',
      jacobiSym.mul_right]
    simp only [map_intCast]
    push_cast; ring

/-- **Conductor–discriminant (quadratic case, `ℚ(ζ_M²)`).** If `M = 2 m`, `t² = s` (`s`
squarefree, `t` integral in `ℚ(ζ_M)`) and `t` is fixed by every automorphism fixing `ζ²` (i.e.
`t ∈ ℚ(ζ²) = ℚ(ζ_m)`), then the conductor of `ℚ(√s)` divides `m`. -/
theorem sqrt_mem_cyclotomic_conductor_dvd {ζ : K} (hζ : IsPrimitiveRoot ζ M) {t : K}
    (ht : IsIntegral ℤ t) (s : ℕ) (hs : Squarefree s) (hts : t ^ 2 = (s : K)) (m : ℕ)
    (hm : M = 2 * m) (hfix : ∀ σ : K ≃ₐ[ℚ] K, σ (ζ ^ 2) = ζ ^ 2 → σ t = t) :
    quadConductor s ∣ m := by
  apply quadConductor_dvd_of_jacobi m s hs
  intro u hodd hcop hu1
  have hcopM : u.Coprime (M * s) := by
    rw [hm, mul_assoc]
    exact Nat.Coprime.mul_right (Nat.coprime_two_right.mpr hodd) hcop
  obtain ⟨σ, hσ⟩ := exists_aut_pow_of_coprime (F := K) M
    (Nat.Coprime.coprime_dvd_right (dvd_mul_right M s) hcopM)
  have hσζ : σ ζ = ζ ^ u := hσ ζ hζ.pow_eq_one
  have hχ := jacobi_character hζ ht s hts u hodd hcopM σ hσζ
  have hfixσ : σ t = t := by
    apply hfix
    rw [map_pow, hσζ, ← pow_mul]
    have hmod : u * 2 ≡ 1 * 2 [MOD m * 2] := Nat.ModEq.mul_right' 2 hu1
    rw [one_mul, mul_comm m 2, ← hm] at hmod
    rw [pow_eq_pow_mod _ hζ.pow_eq_one, hmod, ← pow_eq_pow_mod _ hζ.pow_eq_one]
  rw [hfixσ] at hχ
  have ht0 : t ≠ 0 := by
    rintro rfl
    have : (s : K) = 0 := by rw [← hts]; ring
    have hs0 : s = 0 := by exact_mod_cast this
    exact (not_squarefree_zero (hs0 ▸ hs))
  have : ((jacobiSym s u : ℤ) : K) = ((1 : ℤ) : K) := by
    apply mul_right_cancel₀ ht0; rw [← hχ]; simp
  exact_mod_cast this

end Galois

/-! ### Application: finishing `second_moment_conductor_doubling` -/

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

/-- An automorphism of `ℚ(ζ)` fixing `ζ²` fixes every element of `ℚ(ζ²)`. -/
theorem aut_fix_of_mem_adjoin_sq (σ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≃ₐ[ℚ]
      IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))
    (hσ : σ ⟨D.ζ ^ 2, pow_mem (IntermediateField.mem_adjoin_simple_self ℚ D.ζ) 2⟩ =
      ⟨D.ζ ^ 2, pow_mem (IntermediateField.mem_adjoin_simple_self ℚ D.ζ) 2⟩)
    {x : ℂ} (hx : x ∈ IntermediateField.adjoin ℚ ({D.ζ ^ 2} : Set ℂ)) :
    ∃ hxK : x ∈ IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ), σ ⟨x, hxK⟩ = ⟨x, hxK⟩ := by
  induction hx using IntermediateField.adjoin_induction with
  | mem x hx =>
    rw [Set.mem_singleton_iff.mp hx]; exact ⟨_, hσ⟩
  | algebraMap q =>
    refine ⟨(IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)).algebraMap_mem q, ?_⟩
    have : (⟨algebraMap ℚ ℂ q, (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)).algebraMap_mem q⟩ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) = algebraMap ℚ (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) q := rfl
    rw [this, σ.commutes]
  | add x y _ _ hx hy =>
    obtain ⟨hxK, hx⟩ := hx; obtain ⟨hyK, hy⟩ := hy
    refine ⟨add_mem hxK hyK, ?_⟩
    have : (⟨x + y, add_mem hxK hyK⟩ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) = ⟨x, hxK⟩ + ⟨y, hyK⟩ := rfl
    rw [this, map_add, hx, hy]
  | inv x _ hx =>
    obtain ⟨hxK, hx⟩ := hx
    refine ⟨inv_mem hxK, ?_⟩
    have : (⟨x⁻¹, inv_mem hxK⟩ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) = (⟨x, hxK⟩ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))⁻¹ := rfl
    rw [this, map_inv₀, hx]
  | mul x y _ _ hx hy =>
    obtain ⟨hxK, hx⟩ := hx; obtain ⟨hyK, hy⟩ := hy
    refine ⟨mul_mem hxK hyK, ?_⟩
    have : (⟨x * y, mul_mem hxK hyK⟩ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) = ⟨x, hxK⟩ * ⟨y, hyK⟩ := rfl
    rw [this, map_mul, hx, hy]

/-- **`second_moment_conductor_doubling`, completed: `2 f ∣ M`.** For centre data of a spherical
rank-one extension with irrational `d` and `k ≥ 3`, write `Δ = κ² + 4N = c² s` with `s`
squarefree; then twice the conductor `f` of `ℚ(√Δ) = ℚ(√s)` divides the twist modulus `M`. -/
theorem conductor_doubling_dvd (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hk : 3 ≤ D.k) (c s : ℕ)
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (hs : Squarefree s) :
    2 * quadConductor s ∣ D.M := by
  classical
  obtain ⟨h2, hmem⟩ := D.second_moment_conductor_doubling h hN hirr hk
  obtain ⟨m, hm⟩ := h2
  set K := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  have : IsCyclotomicExtension {D.M} ℚ K := D.toCentreData.cyclotomic
  set ζK : K := ⟨D.ζ, IntermediateField.mem_adjoin_simple_self ℚ D.ζ⟩
  have hζK : IsPrimitiveRoot ζK D.M := by
    rw [← IsPrimitiveRoot.coe_submonoidClass_iff]
    exact D.hζ
  have hc0 : c ≠ 0 := by
    rintro rfl
    have : 4 * R.rankOneN X = 0 := by simp at hcs; omega
    omega
  set y : K := 2 * D.dF - (R.rankOneKappa X : K) with hy
  have hyΔ : y ^ 2 = ((c ^ 2 * s : ℕ) : K) := by
    apply Subtype.ext
    have hq := E.dimS_X_quadratic h
    rw [← hcs]
    simp only [y]
    push_cast
    have : ((D.dF : K) : ℂ) = E.dimS X := rfl
    have h2' : ((2 : K) : ℂ) = 2 := map_ofNat K.val 2
    have h4 : ((4 : K) : ℂ) = 4 := map_ofNat K.val 4
    rw [this, h2']
    try rw [h4]
    linear_combination 4 * hq
  set t : K := y / c with ht
  have hcK : (c : K) ≠ 0 := by exact_mod_cast hc0
  have hts : t ^ 2 = (s : K) := by
    rw [ht, div_pow, hyΔ]; push_cast; field_simp
  have htint : IsIntegral ℤ t := by
    refine IsIntegral.of_pow (n := 2) (by norm_num) ?_
    rw [hts]; exact isIntegral_algebraMap
  have hfix : ∀ σ : K ≃ₐ[ℚ] K, σ (ζK ^ 2) = ζK ^ 2 → σ t = t := by
    intro σ hσ
    obtain ⟨hδK, hδ⟩ := D.aut_fix_of_mem_adjoin_sq σ hσ hmem
    have hyδ : y = ⟨2 * E.dimS X - (R.rankOneKappa X : ℂ), hδK⟩ := by
      apply Subtype.ext; simp only [y]; push_cast; rfl
    rw [ht, map_div₀, map_natCast, hyδ, hδ]
  have := sqrt_mem_cyclotomic_conductor_dvd hζK htint s hs hts m hm hfix
  rw [hm]
  exact Nat.mul_dvd_mul_left 2 this

end CentreDataEven

end AutoTQFT
