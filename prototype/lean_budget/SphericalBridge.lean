import RankOneSpherical
import NearIntegralCyclotomic

/-!
# Corollary 4.5 from explicit Drinfeld-centre inputs

`CentreData E X` records the categorical and cyclotomic inputs not constructed by
the existing spherical-realization API. The Ng–Schauenburg indicator identities,
the odd-dimensional self-duality restriction, and the Bruillard–Ng–Rowell–Wang
Cauchy divisibility statement are hypotheses of this interface.

The bridge derives the cyclotomic field structure from the primitive root,
identifies the dimensions on the complement of `X` using `RankOneSpherical`, and
transports the complex indicator identities into that field. Thus the final
theorems are conditional on `CentreData`; existence of these data for every
spherical realization is not asserted here.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

/-- Drinfeld-centre inputs for Corollary 4.5, in the complex spherical-dimension field. -/
structure CentreData (E : SphericalRealization R) (X : ι) where
  /-- Ng–Schauenburg Thm. 4.1: the simple labels of the Drinfeld centre. -/
  Z : Type
  /-- Ng–Schauenburg Thm. 4.1: finiteness of the centre's simple labels. -/
  [fintypeZ : Fintype Z]
  /-- NS Thm. 5.5 / Cor. 4.5 setup: a common multiple of the twist order and `s`. -/
  M : ℕ
  /-- NS Thm. 5.5 / cyclotomic setup: the common root-of-unity modulus is nonzero. -/
  [neZero : NeZero M]
  /-- Standard cyclotomic setup for NS Thm. 5.5: a chosen complex primitive root. -/
  ζ : ℂ
  /-- Standard cyclotomic setup for NS Thm. 5.5: the chosen root has exact order `M`. -/
  hζ : IsPrimitiveRoot ζ M
  /-- Numerical consequence of the BNRW Cauchy theorem (Thm 3.9): the primes dividing the twist
  order divide the norm `D D' = N (κ² + 4N)` of the global dimension (for either root `d`). -/
  hM_cauchy : ∀ p : ℕ, p.Prime → p ∣ M →
    p ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)
  /-- Elementary squarefree decomposition used in Cor. 4.5: the square factor. -/
  c : ℕ
  /-- Elementary squarefree decomposition used in Cor. 4.5: the squarefree factor. -/
  s : ℕ
  /-- Elementary squarefree decomposition used in Cor. 4.5: `κ² + 4N = c² s`. -/
  hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s
  /-- Elementary squarefree decomposition used in Cor. 4.5: `s` is squarefree. -/
  hs : Squarefree s
  /-- NS Thm. 5.5 / Cor. 4.5 cyclotomic setup: the chosen modulus is divisible by `s`. -/
  hsM : s ∣ M
  /-- Ng–Schauenburg Thm. 4.1: the twists of centre simples. -/
  θ : Z → ℂ
  /-- Ng–Schauenburg cyclotomic input: every twist is an `M`-th root of unity. -/
  hθ : ∀ z, θ z ^ M = 1
  /-- Ng–Schauenburg Thm. 4.1: forgetful multiplicities `[F(Z) : S_i]`. -/
  mult : Z → ι → ℕ
  /-- Ng–Schauenburg Thm. 4.1: Frobenius–Schur indicators of labelled simples. -/
  ν : ℕ → ι → ℂ
  /-- NS Thm. 4.1: indicator formula with `dim Z = dim F(Z)` and spherical global dimension. -/
  ns : ∀ j i, (∑ k, E.dimS k ^ 2) * ν j i =
    ∑ z, θ z ^ j * (∑ k, E.dimS k * mult z k) * mult z i
  /-- Ng–Schauenburg indicator normalization: all indicators of the unit are one. -/
  ν_unit : ∀ j, ν j R.unit = 1
  /-- Ng–Schauenburg first-indicator identity: a nonunit simple has first indicator zero. -/
  ν1 : ∀ i, i ≠ R.unit → ν 1 i = 0
  /-- Ng–Schauenburg second-indicator identity: a self-dual simple has indicator `±1`. -/
  ν2_selfdual : ∀ i, R.dual i = i → ν 2 i = 1 ∨ ν 2 i = -1
  /-- Ng–Schauenburg second-indicator identity: a non-self-dual simple has indicator zero. -/
  ν2_not_selfdual : ∀ i, R.dual i ≠ i → ν 2 i = 0
  /-- NS Cor. 8.2(ii) input: odd-dimensional integral `K` has no nonunit self-dual simple. -/
  no_nontrivial_selfdual : Odd (R.rankOneN X) →
    ∀ c, c ≠ X → R.dual c = c → c = R.unit
  /-- NS Thm. 5.5 / cyclotomic setup: twists belong to the chosen cyclotomic field. -/
  mem_θ : ∀ z, θ z ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  /-- NS Thm. 5.5 / cyclotomic input: the distinguished spherical dimension lies in `ℚ(ζ)`. -/
  mem_d : E.dimS X ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  /-- NS Thm. 5.5 / cyclotomic integrality input: indicators belong to `ℚ(ζ)`. -/
  mem_ν : ∀ j i, ν j i ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ)

attribute [instance] CentreData.fintypeZ CentreData.neZero

/-- The sum defining `N` is the sum of squared coefficients over the complement subtype. -/
theorem FusionRingData.rankOneN_eq_sum_subtype (R : FusionRingData ι) (X : ι) :
    R.rankOneN X = ∑ c : {c : ι // c ≠ X}, (R.N X X c.1) ^ 2 := by
  exact Finset.sum_subtype (univ.erase X) (by simp) (fun c => (R.N X X c) ^ 2)

/-- The spherical global dimension of a rank-one extension is `N + dimS X²`. -/
theorem SphericalRealization.dimS_sq_sum_rankOne (E : SphericalRealization R)
    (h : R.IsRankOneExtension X) :
    (∑ k, E.dimS k ^ 2) = (R.rankOneN X : ℂ) + E.dimS X ^ 2 := by
  have hsum : (∑ k ∈ univ.erase X, E.dimS k ^ 2) = (R.rankOneN X : ℂ) := by
    simp only [FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
    apply Finset.sum_congr rfl
    intro k hk
    rw [E.dimS_eq_coeff h k (Finset.ne_of_mem_erase hk)]
  calc
    (∑ k, E.dimS k ^ 2) =
        (∑ k ∈ univ.erase X, E.dimS k ^ 2) + E.dimS X ^ 2 :=
      (Finset.sum_erase_add univ (fun k => E.dimS k ^ 2) (Finset.mem_univ X)).symm
    _ = (R.rankOneN X : ℂ) + E.dimS X ^ 2 := by rw [hsum]

/-- A dimension-weighted multiplicity sum splits into the integral part and the `X` term. -/
theorem SphericalRealization.dimS_mult_sum_rankOne (E : SphericalRealization R)
    (h : R.IsRankOneExtension X) (m : ι → ℕ) :
    (∑ k, E.dimS k * m k) =
      (∑ c : {c : ι // c ≠ X}, (R.N X X c.1 : ℂ) * m c.1) + m X * E.dimS X := by
  have hsum : (∑ k ∈ univ.erase X, E.dimS k * m k) =
      ∑ c : {c : ι // c ≠ X}, (R.N X X c.1 : ℂ) * m c.1 := by
    rw [Finset.sum_subtype (p := fun c : ι => c ≠ X)
      (univ.erase X) (by simp) (fun k => E.dimS k * m k)]
    apply Finset.sum_congr rfl
    intro c _
    rw [E.dimS_eq_coeff h c.1 c.2]
  calc
    (∑ k, E.dimS k * m k) =
        (∑ k ∈ univ.erase X, E.dimS k * m k) + E.dimS X * m X :=
      (Finset.sum_erase_add univ (fun k => E.dimS k * m k) (Finset.mem_univ X)).symm
    _ = _ := by rw [hsum, mul_comm (E.dimS X)]

namespace CentreData

variable (D : CentreData E X)

/-- The intermediate field generated by the supplied primitive root is cyclotomic. -/
theorem cyclotomic :
    IsCyclotomicExtension {D.M} ℚ (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) := by
  have hi : IsIntegral ℚ D.ζ := (D.hζ.isIntegral (NeZero.pos D.M)).tower_top
  change IsCyclotomicExtension {D.M} ℚ
    (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)).toSubalgebra
  rw [IntermediateField.adjoin_simple_toSubalgebra_of_isAlgebraic hi.isAlgebraic]
  exact D.hζ.adjoin_isCyclotomicExtension ℚ

/-- Assemble the cyclotomic indicator interface from the complex centre data and rank-one absorption. -/
noncomputable def toCyclotomicData (h : R.IsRankOneExtension X)
    (hN : Odd (R.rankOneN X)) (hκ : Odd (R.rankOneKappa X)) :
    NearIntegralCyclotomicData := by
  classical
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let K := {c : ι // c ≠ X}
  let e : K := ⟨R.unit, h.ne_unit.symm⟩
  let d : F := ⟨E.dimS X, D.mem_d⟩
  let θ : D.Z → F := fun z => ⟨D.θ z, D.mem_θ z⟩
  let ν : ℕ → ι → F := fun j i => ⟨D.ν j i, D.mem_ν j i⟩
  have hns (j : ℕ) (i : ι) :
      ((R.rankOneN X : F) + d ^ 2) * ν j i =
        ∑ z, θ z ^ j *
          ((∑ c : K, (R.N X X c.1 : F) * D.mult z c.1) + D.mult z X * d) *
          D.mult z i := by
    apply Subtype.ext
    push_cast
    simpa only [E.dimS_sq_sum_rankOne h, E.dimS_mult_sum_rankOne h] using D.ns j i
  have hν_unit (j : ℕ) : ν j R.unit = 1 := Subtype.ext (D.ν_unit j)
  have hν1 (i : ι) (hi : i ≠ R.unit) : ν 1 i = 0 := Subtype.ext (D.ν1 i hi)
  have hν2 (c : K) (hc : c ≠ e) : ν 2 c.1 = 0 := by
    apply Subtype.ext
    apply D.ν2_not_selfdual
    intro hdual
    exact hc (Subtype.ext (D.no_nontrivial_selfdual hN c.1 c.2 hdual))
  refine
    { E := F
      field := inferInstance
      alg := inferInstance
      M := D.M
      neZero := D.neZero
      cyc := D.cyclotomic
      K := K
      fintypeK := inferInstance
      decEqK := inferInstance
      e := e
      dK := fun c => R.N X X c.1
      dK_unit := ?_
      N := R.rankOneN X
      hN_def := R.rankOneN_eq_sum_subtype X
      κ := R.rankOneKappa X
      hN := hN
      hκ := hκ
      hM_cauchy := D.hM_cauchy
      d := d
      hd := ?_
      c := D.c
      s := D.s
      hcs := D.hcs
      hs := D.hs
      hsM := D.hsM
      Z := D.Z
      fintypeZ := D.fintypeZ
      θ := θ
      hθ := ?_
      mK := fun z c => D.mult z c.1
      mρ := fun z => D.mult z X
      νK := fun j c => ν j c.1
      νρ := fun j => ν j X
      nsK := fun j c => hns j c.1
      nsρ := fun j => hns j X
      ν1K := ?_
      ν1ρ := hν1 X h.ne_unit
      ν2K := ?_
      ν2ρ := ?_ }
  · change R.N X X R.unit = 1
    rw [R.pairing, h.self_dual, ite_eq_left rfl]
  · apply Subtype.ext
    push_cast
    exact E.dimS_X_quadratic h
  · intro z
    apply Subtype.ext
    simpa only [IntermediateField.coe_pow, IntermediateField.coe_one] using D.hθ z
  · intro c
    by_cases hc : c = e
    · subst c
      rw [ite_eq_left rfl]
      exact hν_unit 1
    · rw [ite_eq_right hc]
      exact hν1 c.1 (fun hu => hc (Subtype.ext hu))
  · intro c
    by_cases hc : c = e
    · subst c
      rw [ite_eq_left rfl]
      exact hν_unit 2
    · rw [ite_eq_right hc]
      exact hν2 c hc
  · rcases D.ν2_selfdual X h.self_dual with hpos | hneg
    · exact Or.inl (Subtype.ext hpos)
    · exact Or.inr (Subtype.ext hneg)

/-- **Corollary 4.5** for a spherical rank-one realization with the explicit centre inputs. -/
theorem kappa_eq_N (D : CentreData E X) (h : R.IsRankOneExtension X)
    (hN : Odd (R.rankOneN X)) (hκ : Odd (R.rankOneKappa X)) :
    R.rankOneKappa X = R.rankOneN X :=
  (D.toCyclotomicData h hN hκ).kappa_eq_N

/-- **Theorem 4.4 form**: if `N` and `k` are odd and `κ = N k`, then `k = 1`. -/
theorem k_eq_one (D : CentreData E X) (h : R.IsRankOneExtension X) (hN : Odd (R.rankOneN X))
    (k : ℕ) (hk : R.rankOneKappa X = R.rankOneN X * k) (hkodd : Odd k) : k = 1 := by
  have hκ : Odd (R.rankOneKappa X) := by
    rw [hk]
    exact Nat.odd_mul.mpr ⟨hN, hkodd⟩
  exact (D.toCyclotomicData h hN hκ).nearGroup_k_eq_one k hk

end CentreData

end AutoTQFT

#print axioms AutoTQFT.CentreData
#print axioms AutoTQFT.CentreData.Z
#print axioms AutoTQFT.CentreData.fintypeZ
#print axioms AutoTQFT.CentreData.M
#print axioms AutoTQFT.CentreData.neZero
#print axioms AutoTQFT.CentreData.ζ
#print axioms AutoTQFT.CentreData.hζ
#print axioms AutoTQFT.CentreData.hM_cauchy
#print axioms AutoTQFT.CentreData.c
#print axioms AutoTQFT.CentreData.s
#print axioms AutoTQFT.CentreData.hcs
#print axioms AutoTQFT.CentreData.hs
#print axioms AutoTQFT.CentreData.hsM
#print axioms AutoTQFT.CentreData.θ
#print axioms AutoTQFT.CentreData.hθ
#print axioms AutoTQFT.CentreData.mult
#print axioms AutoTQFT.CentreData.ν
#print axioms AutoTQFT.CentreData.ns
#print axioms AutoTQFT.CentreData.ν_unit
#print axioms AutoTQFT.CentreData.ν1
#print axioms AutoTQFT.CentreData.ν2_selfdual
#print axioms AutoTQFT.CentreData.ν2_not_selfdual
#print axioms AutoTQFT.CentreData.no_nontrivial_selfdual
#print axioms AutoTQFT.CentreData.mem_θ
#print axioms AutoTQFT.CentreData.mem_d
#print axioms AutoTQFT.CentreData.mem_ν
#print axioms AutoTQFT.FusionRingData.rankOneN_eq_sum_subtype
#print axioms AutoTQFT.SphericalRealization.dimS_sq_sum_rankOne
#print axioms AutoTQFT.SphericalRealization.dimS_mult_sum_rankOne
#print axioms AutoTQFT.CentreData.cyclotomic
#print axioms AutoTQFT.CentreData.toCyclotomicData
#print axioms AutoTQFT.CentreData.kappa_eq_N
#print axioms AutoTQFT.CentreData.k_eq_one
