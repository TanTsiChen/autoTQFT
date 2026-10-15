import AllMoments
import MomentDuality

/-!
# Unit moments and the `a`-moments of the centre

Research note 1 of `BUDGET_STATUS.md`, and a stronger consequence of the same Galois argument.

Let `F = ℚ(ζ_M)` be the cyclotomic field of the centre data and, for `u` prime to `M`, `σ_u` the
automorphism with `σ_u(ξ) = ξ^u` on `M`-th roots of unity (`exists_aut_pow_of_coprime`). Write
`d = dim X` (in `F`), so `σ_u d ∈ {d, κ - d}`.

* `t_unit`: `t_u = 1` for every unit `u` (from `N t_j = ∑_Y (dim Y)² θ_Y^j` over `Z(K)`).
* `P_unit`: `P_u = ∑ w_Z θ_Z^u = -(k/2) (2 σ_u(d) - κ + k)`, i.e. `P_u = σ_u(P₁)`.
* `nu_unit_X`: `ν_u(X) = 0` if `σ_u` fixes `d`, and `ν_u(X) = k` if it exchanges the roots
  (Cor. 4.5 is `u = 2`).

Since the weights `w_Z` are rational, `P_u = σ_u(P₁)` is a Galois conjugate of the first moment:
the unit moments carry no information beyond `P₁ ∈ ℚ(√s)` (they are already used by every
Galois-averaged dual functional).

The same argument applied to the two Ng–Schauenburg identities separately (not to their
completed-square combination) gives new exact identities for **all** `j` (`sum_a_sq_moment`,
`sum_ab_moment`):

  `∑_Z a_Z² θ_Z^j = 2 N t_j`,  `∑_Z a_Z b_Z θ_Z^j = κ t_j`,

summed over all simples of the centre. By Fourier inversion (`a_sq_class_mass`): for every
twist value `ω`, `∑_{θ_Z = ω} a_Z² = 2 ∑_{θ_Y = ω} (dim Y)²` over the simples `Y` of `Z(K)`; in
particular a simple with `a_Z ≠ 0` has the twist of a simple of `Z(K)` (`twist_mem_of_a_ne_zero`).
-/

namespace AutoTQFT

open Finset

/-- In a cyclotomic field, every exponent prime to the modulus is realized by an automorphism. -/
theorem exists_aut_pow_of_coprime {F : Type*} [Field F] [CharZero F] (M : ℕ) [NeZero M]
    [IsCyclotomicExtension {M} ℚ F] {u : ℕ} (hu : Nat.Coprime u M) :
    ∃ σ : F ≃ₐ[ℚ] F, ∀ x : F, x ^ M = 1 → σ x = x ^ u := by
  have hirr : Irreducible (Polynomial.cyclotomic M ℚ) :=
    Polynomial.cyclotomic.irreducible_rat (NeZero.pos M)
  set z := IsCyclotomicExtension.zeta M ℚ F with hzdef
  have hz : IsPrimitiveRoot z M := IsCyclotomicExtension.zeta_spec M ℚ F
  let σ : F ≃ₐ[ℚ] F := (IsCyclotomicExtension.autEquivPow F hirr).symm (ZMod.unitOfCoprime u hu)
  have hσz : σ z = z ^ u := by
    have h1 := hz.autToPow_spec ℚ σ
    have h2 : hz.autToPow ℚ σ = ZMod.unitOfCoprime u hu := by
      have := (IsCyclotomicExtension.autEquivPow F hirr).apply_symm_apply (ZMod.unitOfCoprime u hu)
      rw [IsCyclotomicExtension.autEquivPow_apply] at this
      exact this
    rw [← h1, h2, ZMod.coe_unitOfCoprime, ZMod.val_natCast]
    exact (pow_eq_pow_mod u hz.pow_eq_one).symm
  refine ⟨σ, fun x hx => ?_⟩
  obtain ⟨i, -, rfl⟩ := hz.eq_pow_of_pow_eq_one hx
  rw [map_pow, hσz, ← pow_mul, ← pow_mul, mul_comm]

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- `N t_j = ∑_Y (dim Y)² θ_Y^j`, with every twist of `Z(K)` in the cyclotomic field. -/
theorem mem_θK (y : D.ZK) : D.θK y ∈ IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) := by
  obtain ⟨i, _, hi⟩ := D.hζ.eq_pow_of_pow_eq_one (D.hθK y)
  rw [← hi]
  exact pow_mem (IntermediateField.mem_adjoin_simple_self ℚ D.ζ) i

/-- **Units: `t_u = 1`.** For every `u` prime to the twist modulus, the aggregate indicator of the
integral part is `t_u = 1`. -/
theorem t_unit (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X) {u : ℕ}
    (hu : Nat.Coprime u D.M) : D.t u = 1 := by
  classical
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let : IsCyclotomicExtension {D.M} ℚ F := D.toCentreData.cyclotomic
  obtain ⟨σ, hσ⟩ := exists_aut_pow_of_coprime (F := F) D.M hu
  let θK : D.ZK → F := fun y => ⟨D.θK y, D.mem_θK y⟩
  have hθK (y : D.ZK) : σ (θK y) = θK y ^ u := hσ _ (Subtype.ext (D.hθK y))
  have hN0 : (R.rankOneN X : ℂ) ≠ 0 := by exact_mod_cast hN.ne'
  have h1 : (∑ y, (D.dimK y : F) ^ 2 * θK y) = (R.rankOneN X : F) := by
    apply Subtype.ext
    push_cast
    have := D.hK 1
    rw [show (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν 1 c) = D.t 1 from rfl, D.t_one h,
      mul_one] at this
    simpa [θK] using this.symm
  have h2 := congrArg σ h1
  simp only [map_sum, map_mul, map_pow, map_natCast, hθK] at h2
  have h3 := congrArg (fun x : F => (x : ℂ)) h2
  push_cast at h3
  apply mul_left_cancel₀ hN0
  rw [mul_one]
  have := D.hK u
  rw [show (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν u c) = D.t u from rfl] at this
  rw [this]
  simpa [θK] using h3

/-- The spherical dimension of `X` as an element of the cyclotomic field. -/
noncomputable def dF : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) := ⟨E.dimS X, D.mem_d⟩

/-- An automorphism of the cyclotomic field fixes `dim X` or exchanges it with `κ - dim X`. -/
theorem aut_dF (h : R.IsRankOneExtension X)
    (σ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≃ₐ[ℚ]
      IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) :
    σ D.dF = D.dF ∨ σ D.dF = (R.rankOneKappa X : _) - D.dF := by
  by_cases hne : σ D.dF = D.dF
  · exact Or.inl hne
  · right
    have hd : D.dF ^ 2 = (R.rankOneN X : _) + (R.rankOneKappa X : _) * D.dF := by
      apply Subtype.ext
      push_cast
      exact E.dimS_X_quadratic h
    exact aut_root_eq_other_root _ _ _ hd σ hne

/-- **Unit moments.** For `u` prime to the twist modulus and `σ_u : ξ ↦ ξ^u`,
`P_u = ∑ w_Z θ_Z^u = -(k/2) (2 σ_u(d) - κ + k)`: the unit moments are the Galois conjugates of
`P₁`. -/
theorem P_unit (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {u : ℕ}
    (σ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≃ₐ[ℚ]
      IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))
    (hσ : ∀ x, x ^ D.M = 1 → σ x = x ^ u) :
    (∑ z ∈ (univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ u) =
      -((D.k : ℂ) / 2) * (2 * ((σ D.dF : _) : ℂ) - (R.rankOneKappa X : ℂ) + D.k) := by
  have hP1 : D.P 1 = -(((D.k : ℚ) / 2 : ℚ) : _) *
      (2 * D.dF - (R.rankOneKappa X : _) + (D.k : _)) := by
    apply Subtype.ext
    rw [D.coe_P_one h hN hirr]
    push_cast
    rfl
  have hPu : σ (D.P 1) = D.P u := by
    rw [D.P_eq_sum, D.P_eq_sum, map_sum]
    refine sum_congr rfl fun z _ => ?_
    rw [Algebra.smul_def, Algebra.smul_def, map_mul, AlgEquiv.commutes]
    congr 1
    calc σ ⟨D.θ z ^ 1, D.mem_θ_pow z 1⟩ = σ ⟨D.θ z, D.mem_θ z⟩ := by
          congr 1; exact Subtype.ext (pow_one _)
      _ = ⟨D.θ z, D.mem_θ z⟩ ^ u := hσ _ (Subtype.ext (D.hθ z))
      _ = ⟨D.θ z ^ u, D.mem_θ_pow z u⟩ := Subtype.ext (by simp)
  rw [← D.coe_P, ← hPu, hP1]
  simp only [map_mul, map_neg, map_add, map_sub, map_ratCast, map_ofNat, map_natCast]
  have htwo : ((2 : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) : ℂ) = 2 :=
    map_ofNat (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)).val 2
  push_cast [htwo]
  ring

/-- **Units: `ν_u(X)`.** If `σ_u` fixes `dim X` then `ν_u(X) = 0`; if it exchanges the two roots
then `ν_u(X) = k`. -/
theorem nu_unit_X (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {u : ℕ} (hu : Nat.Coprime u D.M)
    (σ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≃ₐ[ℚ]
      IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))
    (hσ : ∀ x, x ^ D.M = 1 → σ x = x ^ u) :
    (σ D.dF = D.dF → D.ν u X = 0) ∧
      (σ D.dF = (R.rankOneKappa X : _) - D.dF → D.ν u X = D.k) := by
  have hgap : 2 * E.dimS X - (R.rankOneKappa X : ℂ) ≠ 0 := by
    intro heq
    apply hirr
    refine ⟨(R.rankOneKappa X : ℚ) / 2, ?_⟩
    push_cast
    norm_num
    linear_combination -(1 / 2 : ℂ) * heq
  have hm := D.moments_at h hN hirr u
  rw [D.P_unit h hN hirr σ hσ, D.t_unit h hN hu] at hm
  have hdc : ((D.dF : _) : ℂ) = E.dimS X := rfl
  constructor
  · intro hfix
    rw [hfix, hdc] at hm
    apply mul_left_cancel₀ hgap
    linear_combination -hm
  · intro hex
    rw [hex] at hm
    push_cast at hm
    rw [hdc] at hm
    apply mul_left_cancel₀ hgap
    linear_combination -hm

/-- **The `a`-moments.** Summed over all simples of the centre,
`∑_Z a_Z² θ_Z^m = 2 N t_m` and `∑_Z a_Z b_Z θ_Z^m = κ t_m` for every `m`. -/
theorem a_moments (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (m : ℕ) :
    (∑ z, D.a z ^ 2 * D.θ z ^ m = 2 * (R.rankOneN X : ℂ) * D.t m) ∧
      (∑ z, D.a z * D.b z * D.θ z ^ m = (R.rankOneKappa X : ℂ) * D.t m) := by
  classical
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let : IsCyclotomicExtension {D.M} ℚ F := D.toCentreData.cyclotomic
  let ζ : F := ⟨D.ζ, IntermediateField.mem_adjoin_simple_self ℚ D.ζ⟩
  let d : F := ⟨E.dimS X, D.mem_d⟩
  let θ : D.Z → F := fun z => ⟨D.θ z, D.mem_θ z⟩
  let ν : ℕ → ι → F := fun j i => ⟨D.ν j i, D.mem_ν j i⟩
  let a : D.Z → F := fun z => ∑ c ∈ univ.erase X, (R.N X X c : F) * D.mult z c
  let b : D.Z → F := fun z => (D.mult z X : F)
  let t : ℕ → F := fun j => ∑ c ∈ univ.erase X, (R.N X X c : F) * ν j c
  let A : ℕ → F := fun j => ∑ z, a z ^ 2 * θ z ^ j
  let B : ℕ → F := fun j => ∑ z, a z * b z * θ z ^ j
  have hζ : IsPrimitiveRoot ζ D.M :=
    D.hζ.of_map_of_injective (f := F.subtype) Subtype.val_injective
  have hd : d ^ 2 = (R.rankOneN X : F) + (R.rankOneKappa X : F) * d := by
    apply Subtype.ext
    push_cast
    exact E.dimS_X_quadratic h
  have hirrF : d ∉ Set.range (algebraMap ℚ F) := by
    rintro ⟨q, hq⟩
    apply hirr
    exact ⟨q, congrArg (fun x : F => (x : ℂ)) hq⟩
  obtain ⟨σ, u, hσd, _, hσζ, hu⟩ := exists_aut_exchange_roots_cyclotomic
    D.M ζ hζ (R.rankOneN X) (R.rankOneKappa X) d hd hirrF
  have hroot (x : F) (hx : x ^ D.M = 1) : σ x = x ^ u := by
    obtain ⟨i, _, hi⟩ := hζ.eq_pow_of_pow_eq_one hx
    rw [← hi, map_pow, hσζ, ← pow_mul, ← pow_mul, Nat.mul_comm u i]
  have hθ (z : D.Z) : σ (θ z) = θ z ^ u := hroot _ (Subtype.ext (D.hθ z))
  have ha (z : D.Z) : σ (a z) = a z := by simp [a]
  have hb (z : D.Z) : σ (b z) = b z := by simp [b]
  have hgap : 2 * d - (R.rankOneKappa X : F) ≠ 0 := by
    intro heq
    apply hirrF
    refine ⟨(R.rankOneKappa X : ℚ) / 2, ?_⟩
    push_cast
    norm_num
    linear_combination -(1 / 2 : F) * heq
  have hns (j : ℕ) (i : ι) :
      ((R.rankOneN X : F) + d ^ 2) * ν j i =
        ∑ z, θ z ^ j * (a z + b z * d) * D.mult z i := by
    have hsplit (z : D.Z) : (∑ c, E.dimS c * D.mult z c) =
        (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.mult z c) +
          D.mult z X * E.dimS X := by
      rw [E.dimS_mult_sum_rankOne h]
      rw [Finset.sum_subtype (p := fun c : ι => c ≠ X) (univ.erase X) (by simp)
        (fun c => (R.N X X c : ℂ) * D.mult z c)]
    apply Subtype.ext
    dsimp only [a, b, d, θ, ν]
    push_cast
    simpa only [E.dimS_sq_sum_rankOne h, hsplit] using D.ns j i
  have eK (j : ℕ) : A j + d * B j = ((R.rankOneN X : F) + d ^ 2) * t j := by
    calc
      _ = ∑ z, θ z ^ j * (a z + b z * d) * a z := by
        simp only [A, B, mul_sum, ← sum_add_distrib]
        apply sum_congr rfl
        intro z _
        ring
      _ = ∑ c ∈ univ.erase X, (R.N X X c : F) *
          (∑ z, θ z ^ j * (a z + b z * d) * D.mult z c) := by
        simp only [a, mul_sum]
        rw [sum_comm]
        apply sum_congr rfl
        intro c hc
        apply sum_congr rfl
        intro z hz
        ring
      _ = _ := by
        simp_rw [← hns]
        simp only [t, mul_sum]
        apply sum_congr rfl
        intro c hc
        ring
  let θK : D.ZK → F := fun y => ⟨D.θK y, D.mem_θK y⟩
  have hK (j : ℕ) : (R.rankOneN X : F) * t j = ∑ y, (D.dimK y : F) ^ 2 * θK y ^ j := by
    apply Subtype.ext
    push_cast
    simpa [t, ν, θK] using D.hK j
  have ht (j : ℕ) : σ (t j) = t (u * j) := by
    have hN0 : (R.rankOneN X : F) ≠ 0 := by exact_mod_cast (Nat.ne_of_gt hN)
    have hθK (y : D.ZK) : σ (θK y) = θK y ^ u := hroot _ (Subtype.ext (D.hθK y))
    apply mul_left_cancel₀ hN0
    rw [hK]
    simpa only [map_mul, map_natCast, map_sum, map_pow, hθK, ← pow_mul]
      using congrArg σ (hK j)
  have hσA (j : ℕ) : σ (A j) = A (u * j) := by
    simp only [A, map_sum, map_mul, map_pow, ha, hθ, ← pow_mul]
  have hσB (j : ℕ) : σ (B j) = B (u * j) := by
    simp only [B, map_sum, map_mul, map_pow, ha, hb, hθ, ← pow_mul]
  -- the identities at the indices `u * j`
  have key (j : ℕ) : A (u * j) = 2 * (R.rankOneN X : F) * t (u * j) ∧
      B (u * j) = (R.rankOneKappa X : F) * t (u * j) := by
    have e1 := eK (u * j)
    have e2 := congrArg σ (eK j)
    simp only [map_add, map_mul, map_pow, map_natCast, hσA, hσB, ht, hσd] at e2
    have hB : B (u * j) = (R.rankOneKappa X : F) * t (u * j) := by
      apply mul_left_cancel₀ hgap
      linear_combination e1 - e2
    refine ⟨?_, hB⟩
    linear_combination e1 - d * hB + t (u * j) * hd
  -- every index is `u * j` modulo `M`
  obtain ⟨j, _, hj⟩ := Nat.exists_mul_mod_eq_of_coprime m hu (NeZero.ne D.M)
  have hpow (z : D.Z) : D.θ z ^ (u * j) = D.θ z ^ m := by
    calc
      _ = D.θ z ^ ((u * j) % D.M) := pow_eq_pow_mod _ (D.hθ z)
      _ = D.θ z ^ (m % D.M) := by rw [hj]
      _ = D.θ z ^ m := (pow_eq_pow_mod _ (D.hθ z)).symm
  have hglobal : (∑ i, E.dimS i ^ 2) ≠ 0 := by
    have hfactor : (R.rankOneN X : ℂ) + E.dimS X ^ 2 =
        E.dimS X * (2 * E.dimS X - (R.rankOneKappa X : ℂ)) := by
      linear_combination -(E.dimS_X_quadratic h)
    have hgapC : 2 * E.dimS X - (R.rankOneKappa X : ℂ) ≠ 0 := by
      intro heq
      apply hgap
      apply Subtype.ext
      push_cast
      exact heq
    rw [E.dimS_sq_sum_rankOne h, hfactor]
    exact mul_ne_zero (E.dimS_ne_zero X) hgapC
  have hν (i : ι) : D.ν (u * j) i = D.ν m i := by
    apply mul_left_cancel₀ hglobal
    rw [D.ns, D.ns]
    simp_rw [hpow]
  have htm : D.t (u * j) = D.t m := by simp only [CentreDataEven.t, hν]
  obtain ⟨k1, k2⟩ := key j
  have haC (z : D.Z) : ((a z : F) : ℂ) = D.a z := by simp [a, CentreDataEven.a]
  have hbC (z : D.Z) : ((b z : F) : ℂ) = D.b z := by simp [b, CentreDataEven.b]
  have hθC (z : D.Z) : ((θ z : F) : ℂ) = D.θ z := rfl
  have htC (n : ℕ) : ((t n : F) : ℂ) = D.t n := by simp [t, ν, CentreDataEven.t]
  have c1 := congrArg (fun x : F => (x : ℂ)) k1
  have c2 := congrArg (fun x : F => (x : ℂ)) k2
  simp only [A, B] at c1 c2
  push_cast at c1 c2
  simp only [haC, hbC, hθC, htC] at c1 c2
  constructor
  · rw [← htm]
    simp_rw [← hpow]
    exact c1
  · rw [← htm]
    simp_rw [← hpow]
    exact c2

/-- **Per-twist `a²`-masses.** For every `M`-th root of unity `ω`, the total `a_Z²` of the centre
simples with twist `ω` is twice the total `(dim Y)²` of the simples of `Z(K)` with twist `ω`. -/
theorem a_sq_class_mass (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {ω : ℂ} (hω : ω ^ D.M = 1) :
    ∑ z ∈ univ.filter (fun z => D.θ z = ω), D.a z ^ 2 =
      2 * ∑ y ∈ univ.filter (fun y => D.θK y = ω), (D.dimK y : ℂ) ^ 2 := by
  have hM : (D.M : ℂ) ≠ 0 := by exact_mod_cast NeZero.ne D.M
  apply mul_left_cancel₀ hM
  rw [← fourier_class_sum univ (fun z => D.a z ^ 2) D.θ (NeZero.ne D.M) D.hθ hω]
  rw [mul_left_comm, ← fourier_class_sum univ (fun y => (D.dimK y : ℂ) ^ 2) D.θK
    (NeZero.ne D.M) D.hθK hω, mul_sum]
  refine sum_congr rfl fun m _ => ?_
  rw [(D.a_moments h hN hirr m).1]
  have := D.hK m
  rw [show (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν m c) = D.t m from rfl] at this
  rw [← this]
  ring

/-- **Twist sharing, numerically.** A centre simple with `a_Z ≠ 0` has the twist of a simple of
`Z(K)`. -/
theorem twist_mem_of_a_ne_zero (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (z : D.Z) (hz : D.a z ≠ 0) :
    ∃ y, D.θK y = D.θ z := by
  by_contra hno
  push Not at hno
  have hmass := D.a_sq_class_mass h hN hirr (D.hθ z)
  rw [filter_false_of_mem (fun y _ => hno y), sum_empty, mul_zero] at hmass
  -- all `a` are nonnegative reals
  have hre : ∀ z', D.a z' = ((∑ c ∈ univ.erase X, R.N X X c * D.mult z' c : ℕ) : ℂ) := by
    intro z'
    simp [CentreDataEven.a]
  have hsum : (∑ z' ∈ univ.filter (fun z' => D.θ z' = D.θ z),
      ((∑ c ∈ univ.erase X, R.N X X c * D.mult z' c : ℕ) ^ 2 : ℕ)) = 0 := by
    have : ((∑ z' ∈ univ.filter (fun z' => D.θ z' = D.θ z),
        ((∑ c ∈ univ.erase X, R.N X X c * D.mult z' c : ℕ) ^ 2 : ℕ) : ℕ) : ℂ) = 0 := by
      push_cast
      simpa [hre] using hmass
    exact_mod_cast this
  have hz0 := (Finset.sum_eq_zero_iff.mp hsum) z (mem_filter.mpr ⟨mem_univ _, rfl⟩)
  apply hz
  rw [hre z]
  have : (∑ c ∈ univ.erase X, R.N X X c * D.mult z c) = 0 := pow_eq_zero_iff (two_ne_zero) |>.mp hz0
  rw [this]
  simp

end CentreDataEven

end AutoTQFT
