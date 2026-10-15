import MomentDuality
import CyclotomicTrace

/-!
# Exact dual certificates for the even square-moment problem

This file supplies the number-theoretic half of the even-parity exclusions.

* `EvenCert.ntr` is the normalized rational trace of a number field. On a power
  `ω ^ n` of a primitive `K`-th root of unity it equals `μ(o) / φ(o)` with
  `o = K / gcd K n` (`ntr_pow_primitive`).
* `ntr_mul_root_eq_zero`: if every prime of the order of `η` (and of `G`) divides `r`,
  and `η ^ (G r) ≠ 1`, then the normalized trace of `η ω` vanishes for every `G`-th root
  of unity `ω` (the order of `η ω` is not squarefree).
* `checkJ` is an executable check that a list of rational functionals, written in the
  coordinates `(T(ξ), T(ξ g) / s, T(ξ²), T(ξ² g) / s)` with `g` an explicit
  cyclotomic square root of `s`, is bounded by `1` on all `K`-th roots of unity.
-/

namespace AutoTQFT

namespace EvenCert

open Finset

/-! ### Executable part -/

/-- The scaled value `μ(K / d) * (φ(K) / φ(K / d))`; for `d = gcd K n` it is
`φ(K)` times the normalized trace of `ω ^ n`, `ω` a primitive `K`-th root. -/
def trG (K d : ℕ) : ℤ :=
  (ArithmeticFunction.moebius (K / d)) * ((Nat.totient K / Nat.totient (K / d) : ℕ) : ℤ)

/-- A lookup table for `trG K` at the divisors of `K`. -/
def mkTable (K : ℕ) : Array ℤ :=
  Array.ofFn (n := K + 1) fun d => if K % d.1 = 0 then trG K d.1 else 0

theorem mkTable_getD (K n : ℕ) (hK : 0 < K) :
    (mkTable K).getD (Nat.gcd K n) 0 = trG K (Nat.gcd K n) := by
  have hle : Nat.gcd K n < K + 1 := Nat.lt_succ_of_le (Nat.gcd_le_left n hK)
  have hmod : K % Nat.gcd K n = 0 := Nat.mod_eq_zero_of_dvd (Nat.gcd_dvd_left K n)
  simp [mkTable, Array.getD, hle, hmod]

/-- Euler's criterion form of the Legendre symbol. -/
def leg (p a : ℕ) : ℤ :=
  if a % p = 0 then 0 else if a ^ ((p - 1) / 2) % p = 1 then 1 else -1

/-- The executable bound check: for every exponent `j < K` and every certificate
`y = (y₁, y₂, y₃, y₄)` (meaning the functional `y / 2`), the scaled value is at most
`2 φ(K) s`. -/
def checkJ {α : Type} (K s : ℕ) (S : Finset α) (ex : α → ℕ) (co : α → ℤ)
    (certs : List (ℤ × ℤ × ℤ × ℤ)) : Bool :=
  let tbl := mkTable K
  let terms := S.val.map (fun i => (ex i, co i))
  let Φ : ℤ := Nat.totient K
  (List.range K).all fun j =>
    let a1 := tbl.getD (Nat.gcd K j) 0
    let b1 := (terms.map fun p => p.2 * tbl.getD (Nat.gcd K (j + p.1)) 0).sum
    let a2 := tbl.getD (Nat.gcd K (2 * j)) 0
    let b2 := (terms.map fun p => p.2 * tbl.getD (Nat.gcd K (2 * j + p.1)) 0).sum
    certs.all fun y =>
      (s : ℤ) * y.1 * a1 + y.2.1 * b1 + s * y.2.2.1 * a2 + y.2.2.2 * b2 ≤ 2 * Φ * s

theorem checkJ_spec {α : Type} {K s : ℕ} {S : Finset α} {ex : α → ℕ} {co : α → ℤ}
    {certs : List (ℤ × ℤ × ℤ × ℤ)} (hc : checkJ K s S ex co certs = true) (hK : 0 < K)
    (j : ℕ) (hj : j < K) (y : ℤ × ℤ × ℤ × ℤ) (hy : y ∈ certs) :
    (s : ℤ) * y.1 * trG K (Nat.gcd K j) +
        y.2.1 * (∑ i ∈ S, co i * trG K (Nat.gcd K (j + ex i))) +
        s * y.2.2.1 * trG K (Nat.gcd K (2 * j)) +
        y.2.2.2 * (∑ i ∈ S, co i * trG K (Nat.gcd K (2 * j + ex i))) ≤
      2 * (Nat.totient K : ℤ) * s := by
  unfold checkJ at hc
  rw [List.all_eq_true] at hc
  have h1 := hc j (List.mem_range.mpr hj)
  rw [List.all_eq_true] at h1
  have h2 := h1 y hy
  rw [decide_eq_true_eq] at h2
  rw [mkTable_getD _ _ hK, mkTable_getD _ _ hK] at h2
  have hsum (m : ℕ) :
      (Multiset.map (fun p => p.2 * (mkTable K).getD (K.gcd (m + p.1)) 0)
        (Multiset.map (fun i => (ex i, co i)) S.val)).sum =
        ∑ i ∈ S, co i * trG K (Nat.gcd K (m + ex i)) := by
    rw [Finset.sum_eq_multiset_sum, Multiset.map_map]
    congr 1
    apply Multiset.map_congr rfl
    intro i _
    simp only [Function.comp_apply, mkTable_getD _ _ hK]
  rw [hsum, hsum] at h2
  exact h2

/-! ### Branch values -/

/-- The remaining square mass `W = 2N + (N² - 1) k² / 2`. -/
def massW (N k : ℕ) : ℚ := 2 * N + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 / 2

/-- The dual value of the certificate `y / 2` on the branch `(ε, ν, t)`. -/
def branchVal (k c : ℕ) (y : ℤ × ℤ × ℤ × ℤ) (ε ν t : ℤ) : ℚ :=
  (y.1 / 2 : ℚ) * (-(k : ℚ) ^ 2 / 2) + (y.2.1 / 2 : ℚ) * (-(ε * c * k : ℚ) / 2) +
    (y.2.2.1 / 2 : ℚ) * (-(k : ℚ) ^ 2 / 2) +
    (y.2.2.2 / 2 : ℚ) * ((ε * c : ℚ) * ((ν : ℚ) - (k : ℚ) * t / 2))

/-- The admissible values of the aggregate `t = t₂`. -/
def tAdmissible (N : ℕ) (t : ℤ) : Bool :=
  if N % 2 = 1 then t = 1 else t % 2 = 0

/-- Executable check that every branch has a certificate exceeding the mass. -/
def branchOK (N k c : ℕ) (certs : List (ℤ × ℤ × ℤ × ℤ)) : Bool :=
  [(1 : ℤ), -1].all fun ε => [(1 : ℤ), -1].all fun ν =>
    (List.range (2 * N + 1)).all fun i =>
      let t : ℤ := (i : ℤ) - N
      !(tAdmissible N t) || certs.any fun y => decide (massW N k < branchVal k c y ε ν t)

theorem branchOK_spec {N k c : ℕ} {certs : List (ℤ × ℤ × ℤ × ℤ)}
    (hc : branchOK N k c certs = true) (ε ν t : ℤ) (hε : ε = 1 ∨ ε = -1)
    (hν : ν = 1 ∨ ν = -1) (ht : |t| ≤ N) (hadm : tAdmissible N t = true) :
    ∃ y ∈ certs, massW N k < branchVal k c y ε ν t := by
  simp only [branchOK, List.all_eq_true, List.mem_cons, List.not_mem_nil, or_false,
    forall_eq_or_imp, forall_eq, List.mem_range, Bool.or_eq_true, Bool.not_eq_true',
    List.any_eq_true, decide_eq_true_eq] at hc
  have key : ∀ ε' ν', (ε' = 1 ∨ ε' = -1) → (ν' = 1 ∨ ν' = -1) →
      ∀ i < 2 * N + 1, tAdmissible N ((i : ℤ) - N) = false ∨
        ∃ y ∈ certs, massW N k < branchVal k c y ε' ν' ((i : ℤ) - N) := by
    rintro ε' ν' (rfl | rfl) (rfl | rfl)
    · exact hc.1.1
    · exact hc.1.2
    · exact hc.2.1
    · exact hc.2.2
  have hi : (t + N).toNat < 2 * N + 1 := by
    rw [abs_le] at ht
    omega
  rcases key ε ν hε hν _ hi with h | h
  · have : ((t + N).toNat : ℤ) - N = t := by
      rw [abs_le] at ht
      omega
    rw [this, hadm] at h
    exact absurd h (by simp)
  · have : ((t + N).toNat : ℤ) - N = t := by
      rw [abs_le] at ht
      omega
    rwa [this] at h

/-! ### Normalized traces -/

section Trace

variable {L : Type*} [Field L] [NumberField L]

/-- The normalized rational trace `Tr_{L/ℚ} / [L : ℚ]`. -/
noncomputable def ntr : L →ₗ[ℚ] ℚ := (Module.finrank ℚ L : ℚ)⁻¹ • Algebra.trace ℚ L

theorem ntr_apply (x : L) :
    ntr x = Algebra.trace ℚ L x / (Module.finrank ℚ L : ℚ) := by
  simp [ntr, div_eq_inv_mul]

theorem ntr_algebraMap (q : ℚ) : ntr (algebraMap ℚ L q) = q := by
  have hdeg : (Module.finrank ℚ L : ℚ) ≠ 0 := by
    exact_mod_cast (Module.finrank_pos (R := ℚ) (M := L)).ne'
  rw [ntr_apply, Algebra.trace_algebraMap, nsmul_eq_mul]
  field_simp

theorem ntr_one : ntr (1 : L) = 1 := by
  simpa using ntr_algebraMap (L := L) 1

theorem ntr_ratCast_mul (q : ℚ) (x : L) : ntr ((q : L) * x) = q * ntr x := by
  rw [← smul_eq_mul (a := q), ← map_smul]
  congr 1
  rw [Rat.smul_def]

/-- The normalized trace of a root of unity is `μ(o) / φ(o)` for its order `o`. -/
theorem ntr_root {ξ : L} {n : ℕ} (hn : 0 < n) (hξ : ξ ^ n = 1) :
    ntr ξ = (ArithmeticFunction.moebius (orderOf ξ) : ℚ) / (Nat.totient (orderOf ξ) : ℚ) := by
  have hpos : 0 < orderOf ξ := orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨n, hn, hξ⟩)
  rw [ntr_apply]
  exact trace_primitiveRoot_div_finrank hpos (IsPrimitiveRoot.orderOf ξ)

/-- Powers of a primitive root, in the scaled form used by `checkJ`. -/
theorem ntr_pow_primitive {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (n : ℕ) :
    ntr (ω ^ n) = (trG K (Nat.gcd K n) : ℚ) / (Nat.totient K : ℚ) := by
  have hfin : IsOfFinOrder ω := isOfFinOrder_iff_pow_eq_one.mpr ⟨K, hK, hω.pow_eq_one⟩
  have hord : orderOf (ω ^ n) = K / Nat.gcd K n := by
    rw [IsOfFinOrder.orderOf_pow ω n hfin, ← hω.eq_orderOf]
  have hroot : (ω ^ n) ^ K = 1 := by
    rw [← pow_mul, mul_comm, pow_mul, hω.pow_eq_one, one_pow]
  rw [ntr_root hK hroot, hord, trG]
  set o := K / Nat.gcd K n
  have hodvd : o ∣ K := Nat.div_dvd_of_dvd (Nat.gcd_dvd_left K n)
  have htdvd : Nat.totient o ∣ Nat.totient K := Nat.totient_dvd_of_dvd hodvd
  have hto : (Nat.totient o : ℚ) ≠ 0 := by
    have : 0 < o := Nat.div_pos (Nat.gcd_le_left n hK) (Nat.gcd_pos_of_pos_left n hK)
    exact_mod_cast (Nat.totient_pos.mpr this).ne'
  have htK : (Nat.totient K : ℚ) ≠ 0 := by
    exact_mod_cast (Nat.totient_pos.mpr hK).ne'
  obtain ⟨q, hq⟩ := htdvd
  have hopos : 0 < Nat.totient o := Nat.pos_of_ne_zero (by exact_mod_cast hto)
  rw [hq, Nat.mul_div_cancel_left _ hopos]
  rw [hq] at htK
  push_cast at htK ⊢
  have hq0 : (q : ℚ) ≠ 0 := right_ne_zero_of_mul htK
  field_simp

/-- If the order of `η ω` cannot be squarefree, its normalized trace vanishes. Here
`ω ^ G = 1`, every prime dividing `M G` divides `r`, and `η ^ (G r) ≠ 1`. -/
theorem ntr_mul_root_eq_zero {η ω : L} {M G r : ℕ} (hM : 0 < M) (hG : 0 < G)
    (hη : η ^ M = 1) (hω : ω ^ G = 1) (hprime : ∀ p : ℕ, p.Prime → p ∣ M * G → p ∣ r)
    (hne : η ^ (G * r) ≠ 1) : ntr (η * ω) = 0 := by
  have hroot : (η * ω) ^ (M * G) = 1 := by
    rw [mul_pow, pow_mul, hη, one_pow, one_mul, mul_comm, pow_mul, hω, one_pow]
  have hMG : 0 < M * G := Nat.mul_pos hM hG
  rw [ntr_root hMG hroot]
  have hdvd : orderOf (η * ω) ∣ M * G := orderOf_dvd_of_pow_eq_one hroot
  have hmu : ArithmeticFunction.moebius (orderOf (η * ω)) = 0 := by
    apply ArithmeticFunction.moebius_eq_zero_of_not_squarefree
    intro hsq
    apply hne
    have hor : orderOf (η * ω) ∣ r := by
      rw [← Nat.prod_primeFactors_of_squarefree hsq]
      apply Finset.prod_primes_dvd
      · intro p hp
        exact (Nat.prime_of_mem_primeFactors hp).prime
      · intro p hp
        exact hprime p (Nat.prime_of_mem_primeFactors hp)
          ((Nat.dvd_of_mem_primeFactors hp).trans hdvd)
    have h1 : (η * ω) ^ r = 1 := orderOf_dvd_iff_pow_eq_one.mp hor
    have h2 : (η * ω) ^ (G * r) = 1 := by rw [mul_comm G r, pow_mul, h1, one_pow]
    have h3 : ω ^ (G * r) = 1 := by rw [pow_mul, hω, one_pow]
    rwa [mul_pow, h3, mul_one] at h2
  rw [hmu]
  simp

end Trace

/-! ### Quadratic Gauss sums -/

/-- The quadratic Gauss sum of an odd prime, written with `leg`, squares to `χ₄(p) p`. -/
theorem gauss_sum_sq {F : Type*} [Field F] [CharZero F] (p : ℕ) [Fact p.Prime]
    (hp₂ : p ≠ 2) {η : F} (hη : IsPrimitiveRoot η p)
    (hleg : ∀ a < p, (quadraticChar (ZMod p) (a : ZMod p) : ℤ) = leg p a) :
    (∑ a ∈ range p, (leg p a : F) * η ^ a) ^ 2 = (ZMod.χ₄ p : F) * (p : F) := by
  classical
  let : AddCommGroup (ZMod p) := (ZMod.commRing p).toRing.toAddCommGroup
  have hpchar : ringChar (ZMod p) ≠ 2 := by
    simpa only [ZMod.ringChar_zmod_n] using hp₂
  let χ : MulChar (ZMod p) F :=
    (quadraticChar (ZMod p)).ringHomComp (Int.castRingHom F)
  let ψ : AddChar (ZMod p) F := AddChar.zmodChar p hη.pow_eq_one
  have hχ : χ ≠ 1 :=
    (MulChar.ringHomComp_ne_one_iff Int.cast_injective).2 (quadraticChar_ne_one hpchar)
  have hχquad : χ.IsQuadratic := (quadraticChar_isQuadratic (ZMod p)).comp _
  have hψ : ψ.IsPrimitive := AddChar.zmodChar_primitive_of_primitive_root p hη
  have hχneg : χ (-1) = (ZMod.χ₄ p : F) := by
    change ((quadraticChar (ZMod p) (-1) : ℤ) : F) = _
    rw [quadraticChar_neg_one hpchar, ZMod.card]
  have hsum : gaussSum χ ψ = ∑ a ∈ range p, (leg p a : F) * η ^ a := by
    rw [gaussSum]
    refine Finset.sum_bij' (fun (a : ZMod p) _ => a.val) (fun (n : ℕ) _ => (n : ZMod p))
      ?_ ?_ ?_ ?_ ?_
    · intro a _
      exact Finset.mem_range.mpr (ZMod.val_lt a)
    · intro n _
      exact Finset.mem_univ _
    · intro a _
      exact ZMod.natCast_zmod_val a
    · intro n hn
      exact ZMod.val_cast_of_lt (Finset.mem_range.mp hn)
    · intro a _
      have h1 : χ a = (leg p a.val : F) := by
        change ((quadraticChar (ZMod p) a : ℤ) : F) = _
        rw [← hleg a.val (ZMod.val_lt a), ZMod.natCast_zmod_val]
      rw [h1]
      simp only [ψ, AddChar.zmodChar_apply]
  rw [← hsum, gaussSum_sq hχ hχquad hψ, hχneg, ZMod.card]

end EvenCert

end AutoTQFT
