import Mathlib

/-!
# Arithmetic of the `p`-th rotation for a rank-one extension

Let `X ⊗ X = ⊕_{c ≠ X} N_{XX}^c c ⊕ κ X` with `N = ∑_c (N_{XX}^c)²`. The dimensions
`U n = dim Hom(𝟙, X^{⊗ (n+1)})` satisfy `U 0 = 0`, `U 1 = 1`, `U (n+2) = κ U (n+1) + N U n`.

For a prime `p ∤ N` the generalized third-rotation argument (`p`-th rotation acting on
`Hom(𝟙, X^{⊗ p})`, normalized by the cyclic Heisenberg action of `G^p` of the `p` strand gaps)
splits `Hom(𝟙, X^{⊗ p})` into blocks of dimension `N^{(p-1)/2}`, each with rotation trace
`ε ζ^j` (`ζ` a primitive `p`-th root of unity, `ε = ±1`). The resulting constraint on the indicator
`ν_p(X) = tr(rotation)` is the predicate `TraceFormP p ε ζ B ν` below, with
`B = blocks N k p = U (p-1) / N^{(p-1)/2}` the number of blocks.

This file proves (`traceFormP_satisfiable`) that for every prime `p ≥ 5` with `p ∤ N (κ² + 4N)`,
with `κ = N k` and `N k² ≥ 2`, the constraint is **always satisfiable** by the value of `ν_p(X)`
forced by the Galois argument (`0` if `κ² + 4N` is a quadratic residue mod `p`, `k` if not), where
`ε` is the Euler-criterion sign of `N` (`N^{(p-1)/2} ≡ ε (mod p)`). So the `p`-th rotation
argument cannot exclude any `(N, k)` for `p ≥ 5`; for `p = 3` it closes exactly when
`N ≡ 2 (mod 3)` and `3 ∣ k` (`no_pointed_of_two`).

The two inputs are
* the Lucas congruences (`U_pred_of_residue`, `U_pred_of_nonresidue`):
  `U (p-1) ≡ 0` if `Δ = κ² + 4N` is a residue, `N U (p-1) ≡ κ` if it is a non-residue,
  proved in `ℤ[√Δ]` from `(κ + √Δ)^p ≡ κ + Δ^{(p-1)/2} √Δ (mod p)`;
* the size bound `blocks N k p ≥ (p - 1) k` for `p ≥ 5` (`blocks_ge`).
-/

namespace AutoTQFT

namespace PRot

/-- `U 0 = 0`, `U 1 = 1`, `U (n + 2) = κ U (n + 1) + N U n`
(so `dim Hom(𝟙, X^{⊗ (n+1)}) = U n`). -/
def U (N κ : ℕ) : ℕ → ℕ
  | 0 => 0
  | 1 => 1
  | (n + 2) => κ * U N κ (n + 1) + N * U N κ n

/-- The scaled pair `(o_j, e_{j+1})` with `U (2j) = N^j o_j` and `U (2j+1) = N^j e_{j+1}`
(for `κ = N k`). -/
def sc (N k : ℕ) : ℕ → ℕ × ℕ
  | 0 => (0, 1)
  | (j + 1) => (k * (sc N k j).2 + (sc N k j).1,
      N * k * (k * (sc N k j).2 + (sc N k j).1) + (sc N k j).2)

/-- The number of `N^{(p-1)/2}`-dimensional Heisenberg blocks of `Hom(𝟙, X^{⊗ p})`. -/
def blocks (N k p : ℕ) : ℕ := (sc N k ((p - 1) / 2)).1

theorem U_scaled (N k j : ℕ) :
    U N (N * k) (2 * j) = N ^ j * (sc N k j).1 ∧
      U N (N * k) (2 * j + 1) = N ^ j * (sc N k j).2 := by
  induction j with
  | zero => simp [U, sc]
  | succ j ih =>
    have e1 : U N (N * k) (2 * (j + 1)) =
        N * k * U N (N * k) (2 * j + 1) + N * U N (N * k) (2 * j) := by
      show U N (N * k) (2 * j + 2) = _; rfl
    have e2 : U N (N * k) (2 * (j + 1) + 1) =
        N * k * U N (N * k) (2 * (j + 1)) + N * U N (N * k) (2 * j + 1) := by
      show U N (N * k) (2 * j + 1 + 2) = _; rfl
    refine ⟨?_, ?_⟩
    · rw [e1, ih.1, ih.2]; simp only [sc]; ring
    · rw [e2, e1, ih.1, ih.2]; simp only [sc]; ring

/-- `dim Hom(𝟙, X^{⊗ p}) = N^{(p-1)/2} · blocks` for odd `p`. -/
theorem U_pred_eq_blocks (N k p : ℕ) (hp : p % 2 = 1) :
    U N (N * k) (p - 1) = N ^ ((p - 1) / 2) * blocks N k p := by
  have : p - 1 = 2 * ((p - 1) / 2) := by omega
  rw [blocks, ← (U_scaled N k _).1, ← this]

/-! ### The Lucas congruences -/

/-- `z = κ + √Δ` with `Δ = κ² + 4N`. -/
def z (N κ : ℕ) : ℤ√((κ : ℤ) ^ 2 + 4 * N) := ⟨κ, 1⟩

theorem z_sq (N κ : ℕ) : z N κ ^ 2 = 2 * κ * z N κ + 4 * N := by
  ext <;> simp [z, sq] <;> ring

theorem z_pow_im (N κ : ℕ) (n : ℕ) :
    2 * (z N κ ^ n).im = 2 ^ n * (U N κ n : ℤ) ∧
      2 * (z N κ ^ (n + 1)).im = 2 ^ (n + 1) * (U N κ (n + 1) : ℤ) := by
  induction n with
  | zero => simp [z, U]
  | succ n ih =>
    refine ⟨ih.2, ?_⟩
    have e : z N κ ^ (n + 2) = 2 * κ * z N κ ^ (n + 1) + 4 * N * z N κ ^ n := by
      rw [pow_add, z_sq]; ring
    have him : (z N κ ^ (n + 2)).im =
        2 * κ * (z N κ ^ (n + 1)).im + 4 * N * (z N κ ^ n).im := by
      rw [e]; simp
    show 2 * (z N κ ^ (n + 2)).im = 2 ^ (n + 2) * (U N κ (n + 2) : ℤ)
    rw [him]
    simp only [U]; push_cast
    linear_combination (2 * κ) * ih.2 + (4 * N) * ih.1

theorem sqrtd_pow_odd (d : ℤ) (j : ℕ) :
    (Zsqrtd.sqrtd : ℤ√d) ^ (2 * j + 1) = ((d ^ j : ℤ) : ℤ√d) * Zsqrtd.sqrtd := by
  rw [pow_succ, pow_mul, sq, Zsqrtd.dmuld]; push_cast; ring

theorem odd_prime_eq (p : ℕ) (hp : p.Prime) (hp2 : p ≠ 2) : p = 2 * ((p - 1) / 2) + 1 := by
  rcases hp.eq_two_or_odd' with h | h
  · exact absurd h hp2
  · obtain ⟨m, hm⟩ := h; omega

/-- `(κ + √Δ)^p ≡ κ + Δ^{(p-1)/2} √Δ (mod p)`. -/
theorem z_pow_p (N κ p : ℕ) (hp : p.Prime) (hp2 : p ≠ 2) :
    (((z N κ ^ p).im : ℤ) : ZMod p) = (((κ : ℤ) ^ 2 + 4 * N : ℤ) : ZMod p) ^ ((p - 1) / 2) ∧
      (((z N κ ^ p).re : ℤ) : ZMod p) = (κ : ZMod p) := by
  have := Fact.mk hp
  obtain ⟨r, hr⟩ := exists_add_pow_prime_eq hp ((κ : ℤ√((κ : ℤ) ^ 2 + 4 * N))) Zsqrtd.sqrtd
  have hz : z N κ = (κ : ℤ√((κ : ℤ) ^ 2 + 4 * N)) + Zsqrtd.sqrtd := by
    ext <;> simp [z]
  have hpj := odd_prime_eq p hp hp2
  have hs : (Zsqrtd.sqrtd : ℤ√((κ : ℤ) ^ 2 + 4 * N)) ^ p =
      ((((κ : ℤ) ^ 2 + 4 * N) ^ ((p - 1) / 2) : ℤ) : ℤ√((κ : ℤ) ^ 2 + 4 * N)) *
        Zsqrtd.sqrtd := by
    conv_lhs => rw [hpj]
    exact sqrtd_pow_odd _ _
  set c : ℤ := ((κ : ℤ) ^ 2 + 4 * N) ^ ((p - 1) / 2)
  set t := (κ : ℤ√((κ : ℤ) ^ 2 + 4 * N)) * Zsqrtd.sqrtd * r
  have e : z N κ ^ p = (((κ : ℤ) ^ p : ℤ) : ℤ√((κ : ℤ) ^ 2 + 4 * N)) +
      (c : ℤ√_) * Zsqrtd.sqrtd + ((p : ℤ) : ℤ√((κ : ℤ) ^ 2 + 4 * N)) * t := by
    rw [hz, hr, hs]; push_cast; ring
  rw [e]
  constructor
  · rw [Zsqrtd.im_add, Zsqrtd.im_add, Zsqrtd.im_mul, Zsqrtd.im_mul, Zsqrtd.im_intCast,
      Zsqrtd.re_intCast, Zsqrtd.im_intCast, Zsqrtd.re_intCast]
    simp [c]
  · rw [Zsqrtd.re_add, Zsqrtd.re_add, Zsqrtd.re_mul, Zsqrtd.re_mul, Zsqrtd.im_intCast,
      Zsqrtd.re_intCast, Zsqrtd.im_intCast, Zsqrtd.re_intCast]
    simp [ZMod.pow_card]

/-- `U p ≡ Δ^{(p-1)/2}` and `2 U (p+1) ≡ κ (1 + Δ^{(p-1)/2}) (mod p)`. -/
theorem U_p_mod (N κ p : ℕ) (hp : p.Prime) (hp2 : p ≠ 2) :
    (U N κ p : ZMod p) = ((κ : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2) ∧
      2 * (U N κ (p + 1) : ZMod p) = κ * (1 + ((κ : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2)) := by
  have := Fact.mk hp
  obtain ⟨him, hre⟩ := z_pow_p N κ p hp hp2
  push_cast at him
  set D : ZMod p := ((κ : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2) with hD
  have h2 : (2 : ZMod p) ≠ 0 := by
    intro h
    have : ((2 : ℕ) : ZMod p) = 0 := by exact_mod_cast h
    rw [ZMod.natCast_eq_zero_iff] at this
    exact hp2 ((Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp this)
  have h2p : (2 : ZMod p) ^ p = 2 := ZMod.pow_card 2
  have e1 := congrArg (fun x : ℤ => (x : ZMod p)) (z_pow_im N κ p).1
  have e2 := congrArg (fun x : ℤ => (x : ZMod p)) (z_pow_im N κ p).2
  simp only [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, Int.cast_natCast] at e1 e2
  have hsucc : (z N κ ^ (p + 1)).im = (z N κ ^ p).re * 1 + (z N κ ^ p).im * κ := by
    rw [pow_succ (z N κ) p, Zsqrtd.im_mul]; simp [z]
  rw [hsucc] at e2
  simp only [Int.cast_add, Int.cast_mul, Int.cast_natCast, mul_one] at e2
  rw [him, hre, pow_succ (2 : ZMod p) p, h2p] at e2
  rw [him, h2p] at e1
  constructor
  · exact (mul_left_cancel₀ h2 e1).symm
  · apply mul_left_cancel₀ h2
    linear_combination -e2

theorem U_succ_pred (N κ p : ℕ) (hp : 2 ≤ p) :
    U N κ (p + 1) = κ * U N κ p + N * U N κ (p - 1) := by
  obtain ⟨m, rfl⟩ : ∃ m, p = m + 1 := ⟨p - 1, by omega⟩
  rfl

theorem two_ne_zero_zmod (p : ℕ) [Fact p.Prime] (hp2 : p ≠ 2) : (2 : ZMod p) ≠ 0 := by
  intro h
  have : ((2 : ℕ) : ZMod p) = 0 := by exact_mod_cast h
  rw [ZMod.natCast_eq_zero_iff] at this
  exact hp2 ((Nat.prime_dvd_prime_iff_eq Fact.out Nat.prime_two).mp this)

/-- **Lucas congruence, residue case**: `Δ^{(p-1)/2} ≡ 1` and `p ∤ N` give `U (p-1) ≡ 0`. -/
theorem U_pred_of_residue (N κ p : ℕ) (hp : p.Prime) (hp2 : p ≠ 2) (hpN : ¬ p ∣ N)
    (hΔ : ((κ : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2) = 1) :
    (U N κ (p - 1) : ZMod p) = 0 := by
  have := Fact.mk hp
  obtain ⟨e1, e2⟩ := U_p_mod N κ p hp hp2
  rw [U_succ_pred N κ p hp.two_le] at e2
  push_cast at e2
  rw [e1, hΔ] at e2
  have hN : (N : ZMod p) ≠ 0 := by rwa [Ne, ZMod.natCast_eq_zero_iff]
  have : (2 * N : ZMod p) * U N κ (p - 1) = 0 := by linear_combination e2
  rcases mul_eq_zero.mp this with h | h
  · exact absurd h (mul_ne_zero (two_ne_zero_zmod p hp2) hN)
  · exact h

/-- **Lucas congruence, non-residue case**: `Δ^{(p-1)/2} ≡ -1` gives `N U (p-1) ≡ κ`. -/
theorem U_pred_of_nonresidue (N κ p : ℕ) (hp : p.Prime) (hp2 : p ≠ 2)
    (hΔ : ((κ : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2) = -1) :
    (N : ZMod p) * U N κ (p - 1) = κ := by
  have := Fact.mk hp
  obtain ⟨e1, e2⟩ := U_p_mod N κ p hp hp2
  rw [U_succ_pred N κ p hp.two_le] at e2
  push_cast at e2
  rw [e1, hΔ] at e2
  apply mul_left_cancel₀ (two_ne_zero_zmod p hp2)
  linear_combination e2

/-! ### The size of the block count -/

theorem sc_bound (N k : ℕ) (hNk : 2 ≤ N * k ^ 2) :
    ∀ j, 1 ≤ j → 3 ≤ (sc N k j).2 ∧ (3 * j - 2) * k ≤ (sc N k j).1 := by
  intro j hj
  induction j with
  | zero => omega
  | succ j ih =>
    rcases Nat.eq_zero_or_pos j with rfl | hj'
    · simp only [sc]; constructor <;> nlinarith
    · obtain ⟨h1, h2⟩ := ih hj'
      simp only [sc] at h1 h2 ⊢
      constructor
      · nlinarith [Nat.zero_le (N * k * (k * (sc N k j).2 + (sc N k j).1))]
      · have : (3 * (j + 1) - 2) * k = 3 * k + (3 * j - 2) * k := by
          rw [← add_mul]; congr 1; omega
        rw [this]; nlinarith

/-- For `p ≥ 5` there are at least `(p - 1) k` blocks. -/
theorem blocks_ge (N k p : ℕ) (hNk : 2 ≤ N * k ^ 2) (hp5 : 5 ≤ p) (hodd : p % 2 = 1) :
    (p - 1) * k ≤ blocks N k p := by
  have h := (sc_bound N k hNk ((p - 1) / 2) (by omega)).2
  refine le_trans ?_ h
  apply Nat.mul_le_mul_right
  omega

/-! ### Satisfiability of the trace constraint -/

/-- The `p`-th rotation trace form: `t = ε ∑_j m_j ζ^j` with natural `m_j`, `∑ m_j = B`
(`m_j` = number of blocks with trace `ε ζ^j`). -/
def TraceFormP (p : ℕ) (ε : ℤ) (ζ : ℂ) (B : ℕ) (t : ℂ) : Prop :=
  ∃ m : Fin p → ℕ, ∑ i, m i = B ∧ t = (ε : ℂ) * ∑ i : Fin p, (m i : ℂ) * ζ ^ (i : ℕ)

theorem sum_fin_pow_eq_zero {p : ℕ} {ζ : ℂ} (hζ : IsPrimitiveRoot ζ p) (hp : 1 < p) :
    ∑ i : Fin p, ζ ^ (i : ℕ) = 0 := by
  rw [Fin.sum_univ_eq_sum_range (fun i => ζ ^ i)]
  exact hζ.geom_sum_eq_zero hp

theorem traceFormP_const {p : ℕ} {ζ : ℂ} (hζ : IsPrimitiveRoot ζ p) (hp : 1 < p) (ε : ℤ)
    (q : ℕ) : TraceFormP p ε ζ (p * q) 0 := by
  refine ⟨fun _ => q, by simp, ?_⟩
  rw [← Finset.mul_sum, sum_fin_pow_eq_zero hζ hp]; simp

theorem sum_fin_pow_single {p : ℕ} {ζ : ℂ} (hp : 0 < p) (a b : ℕ) :
    ∑ i : Fin p, ((if (i : ℕ) = 0 then a else b : ℕ) : ℂ) * ζ ^ (i : ℕ) =
      (a : ℂ) - b + b * ∑ i : Fin p, ζ ^ (i : ℕ) := by
  obtain ⟨n, rfl⟩ : ∃ n, p = n + 1 := ⟨p - 1, by omega⟩
  rw [Fin.sum_univ_succ, Fin.sum_univ_succ, mul_add, Finset.mul_sum]
  simp only [Fin.val_zero, ↓reduceIte, pow_zero, mul_one, Fin.val_succ, Nat.add_one_ne_zero]
  ring

theorem sum_ite (p a b : ℕ) (hp : 0 < p) :
    ∑ i : Fin p, (if (i : ℕ) = 0 then a else b) = a + (p - 1) * b := by
  obtain ⟨n, rfl⟩ : ∃ n, p = n + 1 := ⟨p - 1, by omega⟩
  rw [Fin.sum_univ_succ]
  simp

/-- **The `p`-th rotation constraint never closes for `p ≥ 5`.** Let `p ≥ 5` be prime,
`p ∤ N (κ² + 4N)` with `κ = N k`, `N k² ≥ 2`, and `ε = ±1` with `N^{(p-1)/2} ≡ ε (mod p)`.
Then the trace form `TraceFormP p ε ζ (blocks N k p) ν` holds for the value of `ν = ν_p(X)` given
by the Galois argument: `ν = 0` if `Δ = κ² + 4N` is a residue mod `p`, `ν = k` if not. -/
theorem traceFormP_satisfiable (N k p : ℕ) (hp : p.Prime) (hp5 : 5 ≤ p) (hNk : 2 ≤ N * k ^ 2)
    (hpN : ¬ p ∣ N) (ε : ℤ) (hε : ε = 1 ∨ ε = -1)
    (hNε : (p : ℤ) ∣ (N : ℤ) ^ ((p - 1) / 2) - ε) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ p) :
    ((p : ℤ) ∣ (((N * k : ℕ) : ℤ) ^ 2 + 4 * N) ^ ((p - 1) / 2) - 1 →
        TraceFormP p ε ζ (blocks N k p) 0) ∧
      ((p : ℤ) ∣ (((N * k : ℕ) : ℤ) ^ 2 + 4 * N) ^ ((p - 1) / 2) + 1 →
        TraceFormP p ε ζ (blocks N k p) k) := by
  have := Fact.mk hp
  have hp2 : p ≠ 2 := by omega
  have hp1 : 1 < p := by omega
  set B := blocks N k p
  have hodd : p % 2 = 1 := by have := odd_prime_eq p hp hp2; omega
  have hUB := U_pred_eq_blocks N k p hodd
  -- `B ≡ ε U (p-1) (mod p)`
  have hNεz : ((N : ZMod p)) ^ ((p - 1) / 2) = (ε : ZMod p) := by
    have := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hNε
    push_cast at this; linear_combination this
  have hε2 : (ε : ZMod p) * ε = 1 := by rcases hε with rfl | rfl <;> norm_num
  have hBz : (B : ZMod p) = ε * (U N (N * k) (p - 1) : ZMod p) := by
    rw [hUB]; push_cast; rw [hNεz, ← mul_assoc, hε2, one_mul]
  have hN0 : (N : ZMod p) ≠ 0 := by rwa [Ne, ZMod.natCast_eq_zero_iff]
  constructor
  · intro hd
    have hΔ : (((N * k : ℕ) : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2) = 1 := by
      have := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hd
      push_cast at this ⊢; exact sub_eq_zero.mp this
    have h0 := U_pred_of_residue N (N * k) p hp hp2 hpN hΔ
    rw [h0, mul_zero, ZMod.natCast_eq_zero_iff] at hBz
    obtain ⟨q, hq⟩ := hBz
    rw [hq]; exact traceFormP_const hζ hp1 ε q
  · intro hd
    have hΔ : (((N * k : ℕ) : ZMod p) ^ 2 + 4 * N) ^ ((p - 1) / 2) = -1 := by
      have := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hd
      push_cast at this ⊢; exact eq_neg_of_add_eq_zero_left this
    have h1 := U_pred_of_nonresidue N (N * k) p hp hp2 hΔ
    have hUk : (U N (N * k) (p - 1) : ZMod p) = k := by
      apply mul_left_cancel₀ hN0; rw [h1]; push_cast; ring
    rw [hUk] at hBz
    have hBge : (p - 1) * k ≤ B := blocks_ge N k p hNk hp5 hodd
    have hkB : k ≤ B := le_trans (Nat.le_mul_of_pos_left k (by omega)) hBge
    rcases hε with rfl | rfl
    · -- `B ≡ k`: one extra block of trace `1`
      have hdvd : p ∣ B - k := by
        rw [← ZMod.natCast_eq_zero_iff, Nat.cast_sub hkB, hBz]; simp
      obtain ⟨q, hq⟩ := hdvd
      refine ⟨fun i => if (i : ℕ) = 0 then q + k else q, ?_, ?_⟩
      · rw [sum_ite p _ _ (by omega)]
        zify [hkB] at hq ⊢
        have : ((p - 1 : ℕ) : ℤ) = p - 1 := by push_cast [Nat.cast_sub (by omega : 1 ≤ p)]; ring
        rw [this]; linear_combination -hq
      · rw [sum_fin_pow_single (by omega), sum_fin_pow_eq_zero hζ hp1]
        push_cast; ring
    · -- `B ≡ -k`: `k` extra blocks of trace `-ζ^j` for each `j ≠ 0`
      have hdvd : p ∣ B - (p - 1) * k := by
        rw [← ZMod.natCast_eq_zero_iff, Nat.cast_sub hBge, hBz]
        push_cast [Nat.cast_sub (by omega : 1 ≤ p)]
        simp
      obtain ⟨q, hq⟩ := hdvd
      refine ⟨fun i => if (i : ℕ) = 0 then q else q + k, ?_, ?_⟩
      · rw [sum_ite p _ _ (by omega)]
        zify [hBge] at hq ⊢
        have : ((p - 1 : ℕ) : ℤ) = p - 1 := by push_cast [Nat.cast_sub (by omega : 1 ≤ p)]; ring
        rw [this] at hq ⊢; linear_combination -hq
      · rw [sum_fin_pow_single (by omega), sum_fin_pow_eq_zero hζ hp1]
        push_cast; ring

end PRot

end AutoTQFT
