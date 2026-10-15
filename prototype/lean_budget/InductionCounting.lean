import EvenBridge

/-!
# Induction counting identities (constraint 1 of the pure-`X` programme)

For even centre data `D` of a spherical rank-one extension, write `a_Z`, `b_Z` for the
`K`-weight and the `X`-multiplicity of the forgetful image of a centre simple `Z`, so
`dim Z = a_Z + b_Z x` with `x = dim X`, and `D = N + x²` for the global dimension.

* `sum_b_dim`: `∑_Z b_Z dim Z = D x` — the dimension of `I(X) = ∑_Z [F Z : X] Z`.
* `sum_a_dim`: `∑_Z a_Z dim Z = D N` — the `d_c`-weighted dimension of the `I(c)`, `c ∈ K`.
* `sum_a_mul_b`, `sum_b_sq`, `sum_a_sq`: separating rational and irrational parts,
  `∑ a_Z b_Z = κ N`, `∑ b_Z² = 2N + κ²` and `∑ a_Z² = 2N²`.
* `sum_b_sq_pure_add`: the split of `∑ b_Z²` into the pure-`X` part (`a_Z = 0`) and the rest.
* `mult_unit_eq_zero_of_a_eq_zero`: a pure-`X` simple has `[F Z : 𝟙] = 0`, i.e.
  `Hom(I(𝟙), Z) = 0` by adjunction.

These are the index-zero cases of the Ng–Schauenburg formula (`ν₀ = dim`); in particular they
are implied by the moment data `CentreDataEven.moments_at` / `CentreDataEven.mass` and add no
constraint beyond them (see `BUDGET_STATUS.md`).
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

/-- The dimension of a centre simple is `a_Z + b_Z x`. -/
theorem dim_eq_a_add_b (h : R.IsRankOneExtension X) (z : D.Z) :
    (∑ k, E.dimS k * (D.mult z k : ℂ)) = D.a z + D.b z * E.dimS X := by
  rw [E.dimS_mult_sum_rankOne h (D.mult z)]
  congr 1
  rw [a]
  exact (Finset.sum_subtype (p := fun c : ι => c ≠ X) (univ.erase X) (by simp)
    (fun c => (R.N X X c : ℂ) * D.mult z c)).symm

/-- The weighted indicator aggregate at index zero is `N`. -/
theorem t_zero (h : R.IsRankOneExtension X) : D.t 0 = (R.rankOneN X : ℂ) := by
  simp only [t, D.ν0, FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
  apply sum_congr rfl
  intro c hc
  rw [E.dimS_eq_coeff h c (Finset.ne_of_mem_erase hc), pow_two]

/-- **`dim I(X) = D x`**: `∑_Z b_Z dim Z = D x`. -/
theorem sum_b_dim (h : R.IsRankOneExtension X) :
    (∑ z, D.b z * (D.a z + D.b z * E.dimS X)) =
      ((R.rankOneN X : ℂ) + E.dimS X ^ 2) * E.dimS X := by
  have hns := D.ns 0 X
  rw [D.ν0, E.dimS_sq_sum_rankOne h] at hns
  rw [hns]
  refine sum_congr rfl fun z _ => ?_
  rw [pow_zero, one_mul, D.dim_eq_a_add_b h z, b]
  ring

/-- **`∑_c d_c dim I(c) = D N`**: `∑_Z a_Z dim Z = D N`. -/
theorem sum_a_dim (h : R.IsRankOneExtension X) :
    (∑ z, D.a z * (D.a z + D.b z * E.dimS X)) =
      ((R.rankOneN X : ℂ) + E.dimS X ^ 2) * (R.rankOneN X : ℂ) := by
  have key : ∀ c ∈ univ.erase X, (R.N X X c : ℂ) *
      (((R.rankOneN X : ℂ) + E.dimS X ^ 2) * D.ν 0 c) =
      ∑ z, (R.N X X c : ℂ) * (D.mult z c : ℂ) * (D.a z + D.b z * E.dimS X) := by
    intro c _
    have hns := D.ns 0 c
    rw [E.dimS_sq_sum_rankOne h] at hns
    rw [hns, mul_sum]
    refine sum_congr rfl fun z _ => ?_
    rw [pow_zero, one_mul, D.dim_eq_a_add_b h z]
    ring
  have hsum := sum_congr rfl key
  rw [sum_comm] at hsum
  have ht := D.t_zero h
  rw [t] at ht
  calc (∑ z, D.a z * (D.a z + D.b z * E.dimS X))
      = ∑ z, ∑ c ∈ univ.erase X,
          (R.N X X c : ℂ) * (D.mult z c : ℂ) * (D.a z + D.b z * E.dimS X) := by
        refine sum_congr rfl fun z _ => ?_
        rw [a, sum_mul]
    _ = ∑ c ∈ univ.erase X, (R.N X X c : ℂ) *
          (((R.rankOneN X : ℂ) + E.dimS X ^ 2) * D.ν 0 c) := hsum.symm
    _ = ((R.rankOneN X : ℂ) + E.dimS X ^ 2) * (R.rankOneN X : ℂ) := by
        rw [← ht, mul_sum]
        refine sum_congr rfl fun c _ => ?_
        ring

/-- Rational and irrational parts separate. -/
theorem rat_coeffs_eq_zero {x : ℂ} (hx : x ∉ Set.range (algebraMap ℚ ℂ)) {p q : ℚ}
    (h : (p : ℂ) + (q : ℂ) * x = 0) : p = 0 ∧ q = 0 := by
  by_cases hq : q = 0
  · subst hq
    refine ⟨?_, rfl⟩
    simpa using h
  · exfalso
    apply hx
    refine ⟨-p / q, ?_⟩
    have hq' : (q : ℂ) ≠ 0 := by exact_mod_cast hq
    simp only [eq_ratCast]
    push_cast
    field_simp
    linear_combination -h

/-- The `a`- and `b`-weights are natural numbers. -/
theorem a_eq_natCast (z : D.Z) :
    D.a z = ((∑ c ∈ univ.erase X, R.N X X c * D.mult z c : ℕ) : ℂ) := by
  simp [a]

/-- **Counting identities.** `∑ a_Z b_Z = κ N`, `∑ b_Z² = 2N + κ²`, `∑ a_Z² = 2N²`. -/
theorem sum_counting (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (∑ z, D.a z * D.b z) = (R.rankOneKappa X : ℂ) * R.rankOneN X ∧
      (∑ z, D.b z ^ 2) = 2 * (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) ^ 2 ∧
      (∑ z, D.a z ^ 2) = 2 * (R.rankOneN X : ℂ) ^ 2 := by
  have h1 := D.sum_b_dim h
  have h2 := D.sum_a_dim h
  set x := E.dimS X
  have hq : x ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * x := E.dimS_X_quadratic h
  -- the three sums are rational
  obtain ⟨AB, hAB⟩ : ∃ q : ℚ, (∑ z, D.a z * D.b z) = q := by
    refine ⟨∑ z, ((∑ c ∈ univ.erase X, R.N X X c * D.mult z c : ℕ) : ℚ) * (D.mult z X : ℚ), ?_⟩
    push_cast
    refine sum_congr rfl fun z _ => ?_
    rw [D.a_eq_natCast z, b]
    push_cast; ring
  obtain ⟨BB, hBB⟩ : ∃ q : ℚ, (∑ z, D.b z ^ 2) = q :=
    ⟨∑ z, (D.mult z X : ℚ) ^ 2, by push_cast; rfl⟩
  obtain ⟨AA, hAA⟩ : ∃ q : ℚ, (∑ z, D.a z ^ 2) = q := by
    refine ⟨∑ z, ((∑ c ∈ univ.erase X, R.N X X c * D.mult z c : ℕ) : ℚ) ^ 2, ?_⟩
    push_cast
    refine sum_congr rfl fun z _ => ?_
    rw [D.a_eq_natCast z]
    push_cast; ring
  have e1 : (∑ z, D.b z * (D.a z + D.b z * x)) = (AB : ℂ) + (BB : ℂ) * x := by
    rw [← hAB, ← hBB, sum_mul, ← sum_add_distrib]
    refine sum_congr rfl fun z _ => ?_
    ring
  have e2 : (∑ z, D.a z * (D.a z + D.b z * x)) = (AA : ℂ) + (AB : ℂ) * x := by
    rw [← hAB, ← hAA, sum_mul, ← sum_add_distrib]
    refine sum_congr rfl fun z _ => ?_
    ring
  rw [e1] at h1
  rw [e2] at h2
  set N : ℚ := (R.rankOneN X : ℚ)
  set κ : ℚ := (R.rankOneKappa X : ℚ)
  have hN : ((R.rankOneN X : ℕ) : ℂ) = ((N : ℚ) : ℂ) := by simp [N]
  have hκ : ((R.rankOneKappa X : ℕ) : ℂ) = ((κ : ℚ) : ℂ) := by simp [κ]
  rw [hN, hκ] at hq
  rw [hN] at h1 h2
  obtain ⟨p1, q1⟩ := rat_coeffs_eq_zero hirr (p := AB - κ * N) (q := BB - (2 * N + κ ^ 2))
    (by push_cast; linear_combination h1 + (x + (κ : ℂ)) * hq)
  obtain ⟨p2, -⟩ := rat_coeffs_eq_zero hirr (p := AA - 2 * N ^ 2) (q := AB - κ * N)
    (by push_cast; linear_combination h2 + (N : ℂ) * hq)
  refine ⟨?_, ?_, ?_⟩
  · rw [hAB, hκ, hN, show AB = κ * N by linarith]; push_cast; ring
  · rw [hBB, hκ, hN, show BB = 2 * N + κ ^ 2 by linarith]; push_cast; ring
  · rw [hAA, hN, show AA = 2 * N ^ 2 by linarith]; push_cast; ring

/-- The square multiplicities split into the pure-`X` part and the part with `a_Z > 0`. -/
theorem sum_b_sq_pure_add (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (∑ z ∈ univ.filter (fun z => D.a z = 0), D.b z ^ 2) +
        (∑ z ∈ univ.filter (fun z => D.a z ≠ 0), D.b z ^ 2) =
      2 * (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) ^ 2 := by
  rw [sum_filter_add_sum_filter_not]
  exact (D.sum_counting h hirr).2.1

/-- A pure-`X` simple (`a_Z = 0`) has no unit summand in its forgetful image, i.e.
`Hom(I(𝟙), Z) = Hom(𝟙, F Z) = 0`. -/
theorem mult_unit_eq_zero_of_a_eq_zero (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (z : D.Z)
    (hz : D.a z = 0) : D.mult z R.unit = 0 := by
  have hX : R.unit ≠ X := by
    intro hu
    apply hirr
    exact ⟨1, by rw [← hu, E.dimS_unit]; simp⟩
  have h1 : (R.N X X R.unit : ℂ) = 1 := by
    rw [← E.dimS_eq_coeff h R.unit hX, E.dimS_unit]
  have h1' : R.N X X R.unit = 1 := by exact_mod_cast h1
  rw [D.a_eq_natCast z] at hz
  have hz' : (∑ c ∈ univ.erase X, R.N X X c * D.mult z c) = 0 := by exact_mod_cast hz
  have := (Finset.sum_eq_zero_iff.mp hz') R.unit (Finset.mem_erase.mpr ⟨hX, mem_univ _⟩)
  rw [h1', one_mul] at this
  exact this

end CentreDataEven

end AutoTQFT
