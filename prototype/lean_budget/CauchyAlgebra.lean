import Mathlib

/-!
# The arithmetic core of the Cauchy theorem (prime divisors of the twist order)

Fusion data `N i s m` (multiplicity of `m` in `i ⊗ s`) of a modular category, with twists `θ`
satisfying the multiplicative lantern relations
`∏ₘ θₘ^{2 N_{is}^m N_{ms}^W + N_{ss}^m N_{im}^W} = (θ_W θ_i θ_s²)^{∑ₘ N_{is}^m N_{ms}^W}`.

* `lantern_additive_zero`: over a field in which the characters of the fusion ring are
  given by an invertible matrix `Ω` (`Ω a i Ω a s = ∑ₘ N_{is}^m Ω a m`), the additive lantern
  relations have only the zero solution. In operator form the relation reads
  `[R_s, [R_s, Y]] = R_{Y(s²)} - 2 y_s R_s²` for the right multiplication `R_s` and the diagonal
  operator `Y`; conjugating by `Ω` diagonalizes every `R_s`, which forces `Y` to commute with
  all `R_s`, hence `Y` is constant, hence zero.
* `pow_eq_one_of_lantern`: if the additive relations have only the zero solution modulo a
  prime `p`, the twists have order prime to `p`.
-/

open Matrix Finset

namespace CauchyAlg

variable {n : ℕ}

/-- The additive lantern relations for a vector `y`. -/
def LanternRel {F : Type*} [CommRing F] (N : Fin n → Fin n → Fin n → ℕ) (y : Fin n → F) :
    Prop :=
  ∀ i s W, ∑ m, (((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ)) : F) * y m =
    ((∑ m, N i s m * N m s W : ℕ) : F) * (y W + y i + 2 * y s)

/-- Ring homomorphisms preserve the additive lantern relations. -/
theorem LanternRel.map {F G : Type*} [CommRing F] [CommRing G] (f : F →+* G)
    {N : Fin n → Fin n → Fin n → ℕ} {y : Fin n → F} (h : LanternRel N y) :
    LanternRel N (fun m => f (y m)) := by
  intro i s W
  have := congrArg f (h i s W)
  simpa [map_sum, map_mul, map_add, map_natCast, map_ofNat] using this

section Field

variable {F : Type*} [Field F]

/-- **The additive lantern relations have only the trivial solution** when the characters
are given by an invertible matrix. -/
theorem lantern_additive_zero (N : Fin n → Fin n → Fin n → ℕ) (o : Fin n)
    (hunit : ∀ s c, N o s c = if c = s then 1 else 0)
    (Ω : Matrix (Fin n) (Fin n) F) (hΩ : Ω.det ≠ 0)
    (hmul : ∀ a i s, Ω a i * Ω a s = ∑ m, (N i s m : F) * Ω a m)
    (y : Fin n → F) (hy : LanternRel N y) : y = 0 := by
  classical
  -- right multiplication operators and the diagonal operator
  let Rm : Fin n → Matrix (Fin n) (Fin n) F := fun s => Matrix.of fun c m => (N m s c : F)
  let Y : Matrix (Fin n) (Fin n) F := Matrix.diagonal y
  let Λ : Fin n → Matrix (Fin n) (Fin n) F := fun s => Matrix.diagonal fun a => Ω a s
  have hΩR : ∀ s, Ω * Rm s = Λ s * Ω := by
    intro s
    ext a m
    show (Ω * Rm s) a m = (Matrix.diagonal (fun a => Ω a s) * Ω) a m
    rw [Matrix.diagonal_mul, Matrix.mul_apply]
    simp only [Rm, Matrix.of_apply]
    rw [mul_comm (Ω a s), hmul a m s]
    exact Finset.sum_congr rfl fun c _ => mul_comm _ _
  -- the matrix form of the relation
  have hrel : ∀ s, Y * Rm s * Rm s - (2 : F) • (Rm s * Y * Rm s) + Rm s * Rm s * Y =
      (∑ m, ((N s s m : F) * y m) • Rm m) - (2 * y s) • (Rm s * Rm s) := by
    intro s
    ext W i
    have h := hy i s W
    simp only [Rm, Y, Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, Matrix.mul_apply,
      Matrix.of_apply, Matrix.diagonal_apply, Matrix.sum_apply, smul_eq_mul, ite_mul, zero_mul,
      mul_ite, mul_zero, Finset.sum_ite_eq, Finset.sum_ite_eq', Finset.mem_univ, ite_true] at h ⊢
    push_cast at h ⊢
    simp only [add_mul, mul_add, Finset.sum_add_distrib] at h
    set A := ∑ x, (N i s x : F) * (N x s W : F) with hA
    have e1 : ∑ x, (2 * ((N i s x : F) * (N x s W : F))) * y x =
        2 * ∑ x, (N x s W : F) * y x * (N i s x : F) := by
      rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun x _ => by ring
    have e2 : ∑ x, (N s s x : F) * (N i x W : F) * y x = ∑ c, (N s s c : F) * y c * (N i c W : F) :=
      Finset.sum_congr rfl fun x _ => by ring
    have hA' : ∑ j, (N j s W : F) * (N i s j : F) = A :=
      Finset.sum_congr rfl fun x _ => by ring
    have hA'' : ∑ j, y W * (N j s W : F) * (N i s j : F) = A * y W := by
      rw [hA, Finset.sum_mul]; exact Finset.sum_congr rfl fun x _ => by ring
    rw [e1, e2] at h
    rw [hA', hA'']
    linear_combination (-1 : F) * h
  -- conjugate by `Ω`
  have hu : IsUnit Ω.det := isUnit_iff_ne_zero.mpr hΩ
  set Ωi := Ω⁻¹ with hΩi
  have h1 : Ω * Ωi = 1 := Matrix.mul_nonsing_inv Ω hu
  have h2 : Ωi * Ω = 1 := Matrix.nonsing_inv_mul Ω hu
  have hR : ∀ s, Rm s = Ωi * Λ s * Ω := by
    intro s
    rw [Matrix.mul_assoc, ← hΩR, ← Matrix.mul_assoc, h2, Matrix.one_mul]
  set P := Ω * Y * Ωi with hP
  have hY : Y = Ωi * P * Ω := by
    rw [hP, ← Matrix.mul_assoc, ← Matrix.mul_assoc, h2, Matrix.one_mul, Matrix.mul_assoc, h2,
      Matrix.mul_one]
  have hconj : ∀ s, P * Λ s * Λ s - (2 : F) • (Λ s * P * Λ s) + Λ s * Λ s * P =
      (∑ m, ((N s s m : F) * y m) • Λ m) - (2 * y s) • (Λ s * Λ s) := by
    intro s
    have hφmul : ∀ A B : Matrix (Fin n) (Fin n) F,
        Ω * (A * B) * Ωi = (Ω * A * Ωi) * (Ω * B * Ωi) := by
      intro A B
      simp only [Matrix.mul_assoc]
      rw [← Matrix.mul_assoc Ωi Ω, h2, Matrix.one_mul]
    have hφR : ∀ s, Ω * Rm s * Ωi = Λ s := by
      intro s
      rw [hR, Matrix.mul_assoc, Matrix.mul_assoc, h1, Matrix.mul_one, ← Matrix.mul_assoc, h1,
        Matrix.one_mul]
    have := congrArg (fun A => Ω * A * Ωi) (hrel s)
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_add, Matrix.add_mul,
      Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_sum, Matrix.sum_mul] at this
    simp only [hφmul, hφR] at this
    exact this
  -- `P` is diagonal
  have hPoff : ∀ a b, a ≠ b → P a b = 0 := by
    intro a b hab
    obtain ⟨s, hs⟩ : ∃ s, Ω a s ≠ Ω b s := by
      by_contra hcon
      push Not at hcon
      exact hΩ (Matrix.det_zero_of_row_eq hab (funext hcon))
    have := congrFun (congrFun (hconj s) a) b
    simp only [Λ, Matrix.diagonal_mul_diagonal] at this
    simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, Matrix.mul_diagonal,
      Matrix.diagonal_mul, Matrix.sum_apply, Matrix.diagonal_apply_ne _ hab, smul_eq_mul,
      mul_zero, Finset.sum_const_zero, sub_zero] at this
    have h3 : P a b * (Ω a s - Ω b s) ^ 2 = 0 := by linear_combination this
    rcases mul_eq_zero.mp h3 with h4 | h4
    · exact h4
    · exact absurd (sub_eq_zero.mp (pow_eq_zero_iff two_ne_zero |>.mp h4)) hs
  have hPdiag : P = Matrix.diagonal fun a => P a a := by
    ext a b
    by_cases hab : a = b
    · subst hab; simp
    · rw [Matrix.diagonal_apply_ne _ hab, hPoff a b hab]
  have hcomm : ∀ s, Y * Rm s = Rm s * Y := by
    intro s
    have hPΛ : P * Λ s = Λ s * P := by
      rw [hPdiag]; simp only [Λ, Matrix.diagonal_mul_diagonal, mul_comm]
    calc Y * Rm s = Ωi * (P * Λ s) * Ω := by
          rw [hY, hR]; simp only [Matrix.mul_assoc, ← Matrix.mul_assoc Ω Ωi, h1, Matrix.one_mul]
      _ = Ωi * (Λ s * P) * Ω := by rw [hPΛ]
      _ = Rm s * Y := by
          rw [hY, hR]; simp only [Matrix.mul_assoc, ← Matrix.mul_assoc Ω Ωi, h1, Matrix.one_mul]
  have hconst : ∀ s, y s = y o := by
    intro s
    have := congrFun (congrFun (hcomm s) s) o
    simp only [Rm, Y, Matrix.diagonal_mul, Matrix.mul_diagonal, Matrix.of_apply, hunit,
      ite_true, Nat.cast_one, mul_one, one_mul] at this
    exact this
  have hy0 : y o = 0 := by
    have h := hy o o o
    simp only [hconst] at h
    rw [← Finset.sum_mul] at h
    have hs1 : ∑ m, (((2 * (N o o m * N m o o) + N o o m * N o m o : ℕ)) : F) = 3 := by
      simp only [hunit, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_ite, Nat.cast_one,
        Nat.cast_zero, Finset.sum_add_distrib, mul_ite, ite_mul, mul_one, one_mul, mul_zero,
        zero_mul, Finset.sum_ite_eq', Finset.sum_ite_eq, Finset.mem_univ, ite_true]
      norm_num
    have hs2 : ((∑ m, N o o m * N m o o : ℕ) : F) = 1 := by
      simp [hunit]
    rw [hs1, hs2] at h
    linear_combination -h
  funext s
  rw [hconst s, hy0]
  rfl

end Field

/-! ### From the additive relations modulo `p` to the twist order -/

/-- The multiplicative lantern relations. -/
def LanternMul (N : Fin n → Fin n → Fin n → ℕ) (θ : Fin n → ℂ) : Prop :=
  ∀ i s W, ∏ m, θ m ^ (2 * (N i s m * N m s W) + N s s m * N i m W) =
    (θ W * θ i * θ s ^ 2) ^ (∑ m, N i s m * N m s W)

/-- Powers of a solution are solutions. -/
theorem LanternMul.pow {N : Fin n → Fin n → Fin n → ℕ} {θ : Fin n → ℂ} (h : LanternMul N θ)
    (r : ℕ) : LanternMul N (fun m => θ m ^ r) := by
  intro i s W
  calc ∏ m, (θ m ^ r) ^ (2 * (N i s m * N m s W) + N s s m * N i m W)
      = (∏ m, θ m ^ (2 * (N i s m * N m s W) + N s s m * N i m W)) ^ r := by
        rw [← Finset.prod_pow]
        exact Finset.prod_congr rfl fun m _ => by rw [← pow_mul, ← pow_mul, mul_comm]
    _ = ((θ W * θ i * θ s ^ 2) ^ (∑ m, N i s m * N m s W)) ^ r := by rw [h i s W]
    _ = _ := by rw [← pow_mul, ← pow_mul, mul_comm, pow_mul]; ring

/-- A solution by `p`-th roots of unity is trivial if the additive relations modulo `p` have
only the zero solution. -/
theorem eq_one_of_pow_prime {p : ℕ} [hp : Fact p.Prime] {N : Fin n → Fin n → Fin n → ℕ}
    (hadd : ∀ y : Fin n → ZMod p, LanternRel N y → y = 0) {φ : Fin n → ℂ}
    (hφ : ∀ k, φ k ^ p = 1) (hlan : LanternMul N φ) (k : Fin n) : φ k = 1 := by
  have hp0 : p ≠ 0 := hp.out.ne_zero
  have : NeZero p := ⟨hp0⟩
  have hω := Complex.isPrimitiveRoot_exp p hp0
  set ω := Complex.exp (2 * Real.pi * Complex.I / p)
  choose c hc hcω using fun k => hω.eq_pow_of_pow_eq_one (hφ k)
  have hfin : IsOfFinOrder ω := hω.isOfFinOrder hp0
  have hord : orderOf ω = p := hω.eq_orderOf.symm
  have hrel : LanternRel N (fun m => ((c m : ℕ) : ZMod p)) := by
    intro i s W
    have h := hlan i s W
    simp only [← hcω, ← pow_mul, Finset.prod_pow_eq_pow_sum, ← pow_add] at h
    rw [hfin.pow_eq_pow_iff_modEq, hord, ← ZMod.natCast_eq_natCast_iff] at h
    push_cast at h
    show ∑ m, (((2 * (N i s m * N m s W) + N s s m * N i m W : ℕ)) : ZMod p) * (c m : ZMod p) =
      ((∑ m, N i s m * N m s W : ℕ) : ZMod p) * ((c W : ZMod p) + (c i : ZMod p) + 2 * (c s : ZMod p))
    push_cast
    have e : ∑ x, (2 * ((N i s x : ZMod p) * (N x s W : ZMod p)) +
        (N s s x : ZMod p) * (N i x W : ZMod p)) * (c x : ZMod p) =
        ∑ x, (c x : ZMod p) * (2 * ((N i s x : ZMod p) * (N x s W : ZMod p)) +
        (N s s x : ZMod p) * (N i x W : ZMod p)) :=
      Finset.sum_congr rfl fun x _ => mul_comm _ _
    rw [e, h]
    ring
  have h0 := congrFun (hadd _ hrel) k
  simp only [Pi.zero_apply, ZMod.natCast_eq_zero_iff] at h0
  have hck : c k = 0 := Nat.eq_zero_of_dvd_of_lt h0 (hc k)
  rw [← hcω k, hck, pow_zero]

/-- **The twists have order prime to `p`** if the additive lantern relations modulo `p` have
only the zero solution. -/
theorem pow_eq_one_of_lantern {p : ℕ} [hp : Fact p.Prime] {N : Fin n → Fin n → Fin n → ℕ}
    (hadd : ∀ y : Fin n → ZMod p, LanternRel N y → y = 0) {θ : Fin n → ℂ}
    (hlan : LanternMul N θ) (b m : ℕ) (hθ : ∀ k, θ k ^ (p ^ b * m) = 1) (k : Fin n) :
    θ k ^ m = 1 := by
  induction b with
  | zero => simpa using hθ k
  | succ b ih =>
    apply ih
    intro k
    have := eq_one_of_pow_prime hadd (φ := fun k => θ k ^ (p ^ b * m))
      (fun k => by rw [← pow_mul, ← hθ k]; ring_nf) (hlan.pow _) k
    exact this

end CauchyAlg
