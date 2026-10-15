import EvenCertificate

/-!
# Multiplicativity of the normalized trace on coprime roots of unity

For a number field `L`, `ntr = Tr_{L/ℚ} / [L : ℚ]`. On a root of unity of order `o` it equals
`μ(o) / φ(o)` (`EvenCert.ntr_root`). Since `μ` and `φ` are multiplicative, `ntr (x z) = ntr x ·
ntr z` for roots of unity of coprime orders, and by bilinearity for elements of the `ℚ`-spans
`rootSpan A`, `rootSpan B` of the `A`-th and `B`-th roots of unity, `A, B` coprime.

We also split a root of unity into a part whose order involves only the primes of `A` and a part
of order coprime to `A` (`exists_primary_split`).
-/

namespace AutoTQFT

namespace EvenCert

open Finset

variable {L : Type*} [Field L] [NumberField L]

/-- The `ℚ`-span of the `A`-th roots of unity. -/
def rootSpan (L : Type*) [Field L] [NumberField L] (A : ℕ) : Submodule ℚ L :=
  Submodule.span ℚ {u : L | u ^ A = 1}

theorem root_mem_rootSpan {A : ℕ} {u : L} (hu : u ^ A = 1) : u ∈ rootSpan L A :=
  Submodule.subset_span hu

theorem rootSpan_mono {A B : ℕ} (h : A ∣ B) : rootSpan L A ≤ rootSpan L B := by
  apply Submodule.span_mono
  intro u hu
  obtain ⟨c, rfl⟩ := h
  change u ^ (A * c) = 1
  rw [pow_mul, show u ^ A = 1 from hu, one_pow]

/-- `rootSpan A · rootSpan B ⊆ rootSpan (A B)`. -/
theorem mul_mem_rootSpan {A B : ℕ} {x z : L} (hx : x ∈ rootSpan L A) (hz : z ∈ rootSpan L B) :
    x * z ∈ rootSpan L (A * B) := by
  induction hx using Submodule.span_induction with
  | mem u hu =>
    induction hz using Submodule.span_induction with
    | mem w hw =>
      apply root_mem_rootSpan
      change u ^ A = 1 at hu
      change w ^ B = 1 at hw
      rw [mul_pow, pow_mul, hu, one_pow, one_mul, mul_comm, pow_mul, hw, one_pow]
    | zero => simp
    | add a b _ _ ha hb => rw [mul_add]; exact add_mem ha hb
    | smul q a _ ha => rw [mul_smul_comm]; exact Submodule.smul_mem _ q ha
  | zero => simp
  | add a b _ _ ha hb => rw [add_mul]; exact add_mem ha hb
  | smul q a _ ha => rw [smul_mul_assoc]; exact Submodule.smul_mem _ q ha

/-- `ntr` of a root of unity has absolute value at most `1`. -/
theorem abs_ntr_root_le {y : L} {M : ℕ} (hM : 0 < M) (hy : y ^ M = 1) : |ntr y| ≤ 1 := by
  rw [ntr_root hM hy]
  have hpos : 0 < orderOf y := orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨M, hM, hy⟩)
  have ht : (1 : ℚ) ≤ (Nat.totient (orderOf y) : ℚ) := by
    exact_mod_cast Nat.totient_pos.mpr hpos
  have hmu : |(ArithmeticFunction.moebius (orderOf y) : ℚ)| ≤ 1 := by
    have := ArithmeticFunction.abs_moebius_le_one (n := orderOf y)
    exact_mod_cast this
  rw [abs_div, abs_of_pos (by linarith : (0 : ℚ) < (Nat.totient (orderOf y) : ℚ))]
  rw [div_le_one (by linarith)]
  linarith

/-- Multiplicativity of `ntr` on roots of unity of coprime orders. -/
theorem ntr_mul_roots_coprime {A B : ℕ} (hA : 0 < A) (hB : 0 < B) (hAB : Nat.Coprime A B)
    {u w : L} (hu : u ^ A = 1) (hw : w ^ B = 1) : ntr (u * w) = ntr u * ntr w := by
  have hou : orderOf u ∣ A := orderOf_dvd_of_pow_eq_one hu
  have how : orderOf w ∣ B := orderOf_dvd_of_pow_eq_one hw
  have hcop : Nat.Coprime (orderOf u) (orderOf w) :=
    Nat.Coprime.coprime_dvd_left hou (Nat.Coprime.coprime_dvd_right how hAB)
  have hord : orderOf (u * w) = orderOf u * orderOf w :=
    (Commute.all u w).orderOf_mul_eq_mul_orderOf_of_coprime hcop
  have huw : (u * w) ^ (A * B) = 1 := by
    rw [mul_pow, pow_mul, hu, one_pow, one_mul, mul_comm, pow_mul, hw, one_pow]
  rw [ntr_root (Nat.mul_pos hA hB) huw, ntr_root hA hu, ntr_root hB hw, hord,
    ArithmeticFunction.isMultiplicative_moebius.map_mul_of_coprime hcop,
    Nat.totient_mul hcop]
  push_cast
  rw [mul_div_mul_comm]

/-- Multiplicativity of `ntr` on `rootSpan A × rootSpan B`, `A, B` coprime. -/
theorem ntr_mul_of_mem_rootSpan {A B : ℕ} (hA : 0 < A) (hB : 0 < B) (hAB : Nat.Coprime A B)
    {x z : L} (hx : x ∈ rootSpan L A) (hz : z ∈ rootSpan L B) :
    ntr (x * z) = ntr x * ntr z := by
  induction hx using Submodule.span_induction with
  | mem u hu =>
    induction hz using Submodule.span_induction with
    | mem w hw => exact ntr_mul_roots_coprime hA hB hAB hu hw
    | zero => simp
    | add a b _ _ ha hb => rw [mul_add, map_add, map_add, ha, hb, mul_add]
    | smul q a _ ha => rw [mul_smul_comm, map_smul, map_smul, ha, smul_eq_mul, smul_eq_mul]; ring
  | zero => simp
  | add a b _ _ ha hb => rw [add_mul, map_add, map_add, ha, hb, add_mul]
  | smul q a _ ha => rw [smul_mul_assoc, map_smul, map_smul, ha, smul_eq_mul, smul_eq_mul]; ring

/-- Split `M = M₁ M₂` with `M₁` supported on the primes of `A` and `M₂` coprime to `A`. -/
theorem exists_primary_factor (M A : ℕ) (hM : 0 < M) (hA : 0 < A) :
    ∃ M₁ M₂ : ℕ, M = M₁ * M₂ ∧ Nat.Coprime M₂ A ∧ Nat.Coprime M₁ M₂ ∧
      (∀ q : ℕ, q.Prime → q ∣ M₁ → q ∣ A) := by
  set T := A ^ M with hT
  set g := Nat.gcd M T with hg
  have hgpos : 0 < g := Nat.gcd_pos_of_pos_left _ hM
  have hTpos : 0 < T := pow_pos hA M
  have hcopg : Nat.Coprime (M / g) (T / g) := Nat.coprime_div_gcd_div_gcd hgpos
  have hprimes1 : ∀ q : ℕ, q.Prime → q ∣ g → q ∣ A := by
    intro q hq hqg
    exact hq.dvd_of_dvd_pow ((hqg.trans (Nat.gcd_dvd_right M T)))
  have hcopA : Nat.Coprime (M / g) A := by
    apply Nat.coprime_of_dvd
    intro q hq hqM hqA
    -- `q ∣ T / g`, contradicting `hcopg`
    suffices hqTg : q ∣ T / g by
      have h1 := Nat.dvd_gcd hqM hqTg
      rw [hcopg] at h1
      exact hq.one_lt.ne' (Nat.dvd_one.mp h1)
    -- valuations: `v_q(T) ≥ M > v_q(M) ≥ v_q(g)`
    have hgT : g ∣ T := Nat.gcd_dvd_right M T
    have hgM : g ∣ M := Nat.gcd_dvd_left M T
    by_contra hnd
    -- then `q^(v)` with `v = v_q T` divides `g`, hence `M`
    have hqT : q ^ M ∣ T := pow_dvd_pow_of_dvd hqA M
    have hqg : q ^ M ∣ g := by
      have hT' : T = g * (T / g) := (Nat.mul_div_cancel' hgT).symm
      rw [hT'] at hqT
      have hcop' : Nat.Coprime (q ^ M) (T / g) :=
        Nat.Coprime.pow_left _ ((Nat.Prime.coprime_iff_not_dvd hq).mpr hnd)
      exact hcop'.dvd_of_dvd_mul_right hqT
    have hle : q ^ M ≤ M := Nat.le_of_dvd hM (hqg.trans hgM)
    have hlt : M < q ^ M := Nat.lt_pow_self hq.one_lt
    omega
  refine ⟨g, M / g, (Nat.mul_div_cancel' (Nat.gcd_dvd_left M T)).symm, hcopA, ?_, hprimes1⟩
  apply Nat.coprime_of_dvd
  intro q hq hqg hqM
  have h1 := Nat.dvd_gcd hqM (hprimes1 q hq hqg)
  rw [hcopA] at h1
  exact hq.one_lt.ne' (Nat.dvd_one.mp h1)


/-- Chinese remainder splitting of a root of unity along a coprime factorization. -/
theorem exists_root_split {y : L} {M₁ M₂ : ℕ} (hcop : Nat.Coprime M₁ M₂)
    (hpos : 0 < M₁ * M₂) (hy : y ^ (M₁ * M₂) = 1) :
    ∃ y₁ y₂ : L, y₁ ^ M₁ = 1 ∧ y₂ ^ M₂ = 1 ∧ y = y₁ * y₂ := by
  obtain ⟨a, b, hab⟩ := Nat.isCoprime_iff_coprime.mpr hcop
  have hy0 : y ≠ 0 := by
    intro h0
    rw [h0, zero_pow hpos.ne'] at hy
    exact zero_ne_one hy
  have hyz : y ^ ((M₁ : ℤ) * M₂) = 1 := by
    rw [← zpow_natCast] at hy
    exact_mod_cast hy
  refine ⟨y ^ (b * (M₂ : ℤ)), y ^ (a * (M₁ : ℤ)), ?_, ?_, ?_⟩
  · rw [← zpow_natCast, ← zpow_mul, show b * (M₂ : ℤ) * M₁ = (M₁ * M₂) * b by ring, zpow_mul,
      hyz, one_zpow]
  · rw [← zpow_natCast, ← zpow_mul, show a * (M₁ : ℤ) * M₂ = (M₁ * M₂) * a by ring, zpow_mul,
      hyz, one_zpow]
  · rw [← zpow_add₀ hy0, show b * (M₂ : ℤ) + a * M₁ = 1 by linarith, zpow_one]

/-- `h` is a combination of `A`-th roots of unity, and `|ntr (y h)| ≤ c` for every root of
unity `y`. -/
def GaussBound (h : L) (A : ℕ) (c : ℚ) : Prop :=
  0 < A ∧ h ∈ rootSpan L A ∧ ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → |ntr (y * h)| ≤ c

theorem GaussBound.c_nonneg {h : L} {A : ℕ} {c : ℚ} (hb : GaussBound h A c) : 0 ≤ c :=
  (abs_nonneg _).trans (hb.2.2 1 1 one_pos (one_pow 1))

/-- Products of bounds along coprime supports. -/
theorem GaussBound.mul {h₁ h₂ : L} {A₁ A₂ : ℕ} {c₁ c₂ : ℚ} (hb₁ : GaussBound h₁ A₁ c₁)
    (hb₂ : GaussBound h₂ A₂ c₂) (hA : Nat.Coprime A₁ A₂) :
    GaussBound (h₁ * h₂) (A₁ * A₂) (c₁ * c₂) := by
  obtain ⟨hA₁, hm₁, hy₁⟩ := hb₁
  obtain ⟨hA₂, hm₂, hy₂⟩ := hb₂
  refine ⟨Nat.mul_pos hA₁ hA₂, mul_mem_rootSpan hm₁ hm₂, ?_⟩
  intro y M hM hy
  obtain ⟨M₁, M₂, rfl, hc2, hc12, hpr⟩ := exists_primary_factor M A₁ hM hA₁
  obtain ⟨u₁, u₂, hu₁, hu₂, rfl⟩ := exists_root_split hc12 hM hy
  have hM₁ : 0 < M₁ := Nat.pos_of_mul_pos_right hM
  have hM₂ : 0 < M₂ := Nat.pos_of_mul_pos_left hM
  have hcop1 : Nat.Coprime M₁ A₂ := by
    apply Nat.coprime_of_dvd
    intro q hq hq1 hq2
    have h1 := Nat.dvd_gcd (hpr q hq hq1) hq2
    rw [hA] at h1
    exact hq.one_lt.ne' (Nat.dvd_one.mp h1)
  have hcop : Nat.Coprime (M₁ * A₁) (M₂ * A₂) :=
    Nat.coprime_mul_iff_left.mpr ⟨Nat.coprime_mul_iff_right.mpr ⟨hc12, hcop1⟩,
      Nat.coprime_mul_iff_right.mpr ⟨hc2.symm, hA⟩⟩
  have heq : u₁ * u₂ * (h₁ * h₂) = (u₁ * h₁) * (u₂ * h₂) := by ring
  rw [heq, ntr_mul_of_mem_rootSpan (Nat.mul_pos hM₁ hA₁) (Nat.mul_pos hM₂ hA₂) hcop
    (mul_mem_rootSpan (root_mem_rootSpan hu₁) hm₁) (mul_mem_rootSpan (root_mem_rootSpan hu₂) hm₂),
    abs_mul]
  have h1 := hy₁ u₁ M₁ hM₁ hu₁
  have h2 := hy₂ u₂ M₂ hM₂ hu₂
  exact mul_le_mul h1 h2 (abs_nonneg _) ((abs_nonneg _).trans h1)

end EvenCert

end AutoTQFT
