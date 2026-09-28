import Mathlib

/-!
# The multiplicity budget conjecture for fusion rings

autoTQFT campaign, 2026-09-28. A scaffold that a formalization team can take over.

## Setting

A *fusion ring* of rank `r` has a basis `{x_i}` indexed by a finite type `ι`, a
distinguished unit `x_0 = 1`, a duality involution `a ↦ a*`, and structure
constants `N a b c = N_{ab}^c ∈ ℕ` (`x_a x_b = ∑_c N_{ab}^c x_c`).
Its Frobenius–Perron (FP) dimension `d : ι → ℝ` is the ring homomorphism
that is positive on the basis. `D := ∑_i d_i ^ 2` is the *global* FP dimension
(not its square root). `M := max_{a,b,c} N_{ab}^c` is the maximal multiplicity.

**Multiplicity budget.**  `M ^ 2 + M ≤ D - r + 2`, equivalently
`∑_i (d_i ^ 2 - 1) ≥ (M - 1) (M + 2)`.

**Conjecture.** Every fusion ring that admits a categorification (a fusion
category over `ℂ`) satisfies the budget. It is *not* a theorem about fusion rings:
the rank-2 ring `X^2 = 1 + 3X` violates it (`rank2Ring_budget_iff`).

## What this file contains

1. `FusionRingData ι` -- the axioms. They mirror, field by field, the Props of the
   repository's Lean-core kernel `prototype/lean/BasedRing.lean`
   (`UnitAxiom`, `DualInvolution`, `Pairing`, `Associativity`, `DualAntiMult`,
   `Frobenius`). `DualAntiMult` follows from the others (`dual_anti_mult`), so it
   is a theorem here, not a field. Section 8 holds a verbatim copy of the kernel's
   definitions (`BasedRingMirror`) and proves both directions of the bridge
   (`FusionRingData.ofPresentation`, `FusionRingData.isBasedRing_toPresentation`,
   `ofPresentation_toPresentation`). Once both files live in one Lake project,
   delete the copy and `import BasedRing`.
2. `FPDim R` -- FP dimension as a structure (positive, multiplicative, dual-invariant,
   `d unit = 1`). *Existence* is proved for every fusion ring in `FPDimExists.lean`
   (`FusionRingData.exists_fpDim`, via the Perron–Frobenius theorem in
   `PerronFrobenius.lean`), and *uniqueness* here (`FPDim.d_eq_of_unique`), so the budget
   concerns exactly one function.
3. `FusionRingData.rank`, `FPDim.globalDim`, `FusionRingData.maxMult`, `FPDim.excess`.
4. `MultiplicityBudget R F`; the categorical witness `FusionRealization R` (a fusion
   category over `ℂ` on Mathlib's abelian/rigid/monoidal-linear API, with its simples
   labelled by the basis of `R` and matching its unit, duality and fusion coefficients);
   `Categorifiable R := Nonempty (FusionRealization R)`; the parametric `ConjectureFor`;
   and `Conjecture`.
5. Ring-level theorems (no categorification):
   `one_le_dim`, `mult_le_dim`, `budget_of_distinct_triple` (Thm B),
   `budget_of_maxMult_le_two` (Thm A), `budget_of_integral` (Thm C),
   `selfdual_slack_identity` (Thm G), `lemmaG`, `rankOneExtension_budget_iff`
   (threshold `M ≤ 3 FPdim K - rank K`), `violation_selfdual_maximizer`,
   `violation_structure` (Thm H, the classification of violators),
   `budget_of_globalDim_rational`, `budget_of_weaklyIntegral`, and the real-number lemmas `nearGroup_budget_iff`,
   `nearGroup_budget_iff_k`, `nearGroup_poly_iff`, `rank2_budget_iff`,
   `slack_Z3_plus_6`.
6. Concrete rings: `nearGroupRing G m` on `Option G` for any finite group `G`
   (all axioms proved), its FP dimension `nearGroupFP`, `maxMult = max 1 m`, and
   `nearGroupRing_budget_iff : budget ↔ m ≤ 2 |G|`; `rank2Ring l = R(1,l)` with
   `rank2Ring_budget_iff : budget ↔ l ≤ 2`.
7. Conditional consequences of `Conjecture` (`nearGroup_le_of_conjecture`, ...).
8. The algebraic core of report Theorem 4.4 (odd-order near-groups with odd `k`):
   `nearGroup_indicator_core` and `nearGroup_k_eq_one_of_indicator`, and its generalization to
   rank-one extensions (Corollary 4.5): `nearIntegral_indicator_core`,
   `nearIntegral_kappa_eq_of_indicator`. The categorical and number-theoretic inputs
   (indicator formula, Cauchy theorem, `σ₂(d) = d'`) are hypotheses.

**Status.** Every declaration is proved; the file contains no `sorry`. This
includes the full classification of violators `FPDim.violation_structure` (report
Theorem 3.9) and its corollaries `budget_of_globalDim_rational` and
`budget_of_weaklyIntegral`. `#print axioms` gives only `propext`,
`Classical.choice` and `Quot.sound`. The conjecture itself is stated for
`Categorifiable` (and `BraidedCategorifiable`), defined as the existence of a (braided)
`FusionRealization`; no external theorem about fusion categories is assumed anywhere.

Conventions follow the campaign proof digest (tasks `ring-core`, `near-group`,
`forms-physics`) including the referee corrections: the self-dual refinement needs
`X ≠ unit`; Lemma G needs an integer `t`; the squared near-group polynomial form
is equivalent to the budget only for `k ≥ 1` (`nearGroup_poly_false_k0`).

Toolchain: Lean `v4.35.0-rc3`, Mathlib tag `v4.35.0-rc3`, and LionSR/QICLean at the
revision LionSR/TNLean pins (for the Perron–Frobenius file). The repository's Lean-core
kernel pins `v4.32.0` without Mathlib; the mirrored definitions are stable across both.
-/

open Finset

namespace AutoTQFT

/-! ## 1. Fusion ring data -/

/-- A fusion ring given by its structure constants on a finite basis `ι`.
Commutativity is not assumed. Field correspondence with `BasedRing.lean`:
`unit_left`/`unit_right` = `UnitAxiom`; `dual_unit`/`dual_dual` = `DualInvolution`;
`pairing` = `Pairing`; `assoc` = `Associativity` (with `∑` in place of `sumBasis`);
`frob_left`/`frob_right` = `Frobenius`. -/
structure FusionRingData (ι : Type*) [Fintype ι] [DecidableEq ι] where
  /-- `N a b c = N_{ab}^c`, the multiplicity of `x_c` in `x_a x_b`. -/
  N : ι → ι → ι → ℕ
  /-- The unit `x_0 = 1`. -/
  unit : ι
  /-- The duality involution `a ↦ a*`. -/
  dual : ι → ι
  unit_left : ∀ a b, N unit a b = if a = b then 1 else 0
  unit_right : ∀ a b, N a unit b = if a = b then 1 else 0
  dual_unit : dual unit = unit
  dual_dual : ∀ a, dual (dual a) = a
  /-- `N_{ab}^1 = δ_{b,a*}`. -/
  pairing : ∀ a b, N a b unit = if b = dual a then 1 else 0
  /-- `(x_a x_b) x_c = x_a (x_b x_c)`, coefficient of `x_d`. -/
  assoc : ∀ a b c d, ∑ e, N a b e * N e c d = ∑ e, N b c e * N a e d
  /-- Frobenius reciprocity (F1) `N_{ab}^c = N_{a* c}^b`. -/
  frob_left : ∀ a b c, N a b c = N (dual a) c b
  /-- Frobenius reciprocity (F2) `N_{ab}^c = N_{c b*}^a`. -/
  frob_right : ∀ a b c, N a b c = N c (dual b) a

namespace FusionRingData

variable {ι : Type*} [Fintype ι] [DecidableEq ι] (R : FusionRingData ι)

/-- Duality is an anti-automorphism: `N_{ab}^c = N_{b* a*}^{c*}` (digest L1(i)). -/
theorem dual_anti_mult (a b c : ι) :
    R.N a b c = R.N (R.dual b) (R.dual a) (R.dual c) :=
  (R.frob_left a b c).trans ((R.frob_right _ _ _).trans (R.frob_left _ _ _))

/-- The rank `r` (number of basis elements). The ring argument is only there to
allow field notation `R.rank`. -/
@[nolint unusedArguments]
def rank (_R : FusionRingData ι) : ℕ := Fintype.card ι

/-- The maximal fusion multiplicity `M = max_{a,b,c} N_{ab}^c`. -/
def maxMult : ℕ := (univ : Finset (ι × ι × ι)).sup fun t => R.N t.1 t.2.1 t.2.2

theorem le_maxMult (a b c : ι) : R.N a b c ≤ R.maxMult :=
  Finset.le_sup (f := fun t : ι × ι × ι => R.N t.1 t.2.1 t.2.2) (mem_univ (a, b, c))

theorem exists_maxMult : ∃ a b c, R.N a b c = R.maxMult := by
  obtain ⟨t, -, ht⟩ := Finset.exists_mem_eq_sup (univ : Finset (ι × ι × ι))
    ⟨(R.unit, R.unit, R.unit), mem_univ _⟩ (fun t => R.N t.1 t.2.1 t.2.2)
  exact ⟨t.1, t.2.1, t.2.2, ht.symm⟩

theorem N_unit_unit_unit : R.N R.unit R.unit R.unit = 1 := by
  rw [R.unit_left]; simp

theorem one_le_maxMult : 1 ≤ R.maxMult :=
  R.N_unit_unit_unit ▸ R.le_maxMult _ _ _

end FusionRingData

/-! ## 2. Frobenius–Perron dimension as data -/

/-- An FP dimension function: a ring homomorphism `ℤ R → ℝ` positive on the basis,
recorded on the basis. Existence is the Perron–Frobenius theorem (EGNO Prop. 3.3.6),
proved in `FPDimExists.lean` (`FusionRingData.exists_fpDim`). `d_unit` follows from `mul` and `pos`, and
`d_dual` from uniqueness applied to `a ↦ d a*`; both are kept as fields for
convenience. Uniqueness itself is proved below (`FPDim.d_eq_of_unique`). -/
structure FPDim {ι : Type*} [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) where
  d : ι → ℝ
  d_unit : d R.unit = 1
  pos : ∀ a, 0 < d a
  mul : ∀ a b, d a * d b = ∑ c, (R.N a b c : ℝ) * d c
  d_dual : ∀ a, d (R.dual a) = d a

namespace FPDim

variable {ι : Type*} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} (F : FPDim R)

/-- The global FP dimension `D = FPdim(R) = ∑_i d_i ^ 2`. -/
def globalDim : ℝ := ∑ i, F.d i ^ 2

/-- The non-abelian excess `E = ∑_i (d_i ^ 2 - 1) = D - r`. -/
def excess : ℝ := ∑ i, (F.d i ^ 2 - 1)

theorem excess_eq : F.excess = F.globalDim - R.rank := by
  simp [excess, globalDim, FusionRingData.rank, Finset.sum_sub_distrib, Finset.card_univ]

end FPDim

/-! ## 3–4. The budget and the conjecture -/

/-- The multiplicity budget `M ^ 2 + M ≤ D - r + 2`. -/
def MultiplicityBudget {ι : Type*} [Fintype ι] [DecidableEq ι]
    (R : FusionRingData ι) (F : FPDim R) : Prop :=
  (R.maxMult : ℝ) ^ 2 + R.maxMult ≤ F.globalDim - R.rank + 2

section CategoricalWitness

open CategoryTheory CategoryTheory.Limits MonoidalCategory

/-- **A fusion category realizing `R`.** A fusion category over `ℂ` in the sense of
Etingof–Nikshych–Ostrik (a `ℂ`-linear abelian rigid monoidal category with finitely many
simple objects, finite-dimensional Hom spaces and a simple unit), together with a labelling
`S : ι → C` of its simple objects by the basis of `R` that matches the unit, the duality and
the fusion coefficients of `R`:

* `simple`, `separates`, `decomp`: the `S i` are pairwise non-isomorphic simple objects and
  every object is a finite biproduct of them (semisimplicity with finitely many simples; in
  particular the listed simples are exactly the isomorphism classes of simple objects);
* `unit_iso`, `dual_iso`: `S unit ≅ 𝟙_ C` and `S (dual i) ≅ (S i)ᘁ` (right dual);
* `mult`: `N_{ij}^k = dim_ℂ Hom(S k, S i ⊗ S j)`.

The category lives in `Type 1` with morphism types in `Type 0`, where Mathlib's concrete
`ℂ`-linear categories live (`FGModuleCat.{0} ℂ`, `Rep`, `Center`); every fusion category over
`ℂ` has an equivalent model there, so this loses no generality. No theorem about fusion
categories (indicator formulas, the Cauchy theorem, Ostrik's induced-unit theorem, ...) is
built into the definition; such external inputs enter later results as named hypotheses.
`HasFiniteBiproducts` is a consequence of `Abelian` (`Abelian.hasFiniteBiproducts`) but is
recorded as a field because Mathlib does not register it as an instance. -/
structure FusionRealization {ι : Type} [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) where
  /-- The underlying category. -/
  C : Type 1
  [cat : Category.{0} C]
  [abelian : Abelian C]
  [biproducts : HasFiniteBiproducts C]
  [linear : Linear ℂ C]
  [monoidal : MonoidalCategory C]
  [monoidalPreadditive : MonoidalPreadditive C]
  [monoidalLinear : MonoidalLinear ℂ C]
  [rigid : RigidCategory C]
  [finiteDimensional : ∀ X Y : C, FiniteDimensional ℂ (X ⟶ Y)]
  /-- The simple object labelled by `i`. -/
  S : ι → C
  simple : ∀ i, Simple (S i)
  separates : ∀ i j, Nonempty (S i ≅ S j) → i = j
  decomp : ∀ X : C, ∃ m : ι → ℕ, Nonempty (X ≅ ⨁ fun p : (Σ i, Fin (m i)) => S p.1)
  unit_iso : Nonempty (S R.unit ≅ 𝟙_ C)
  dual_iso : ∀ i, Nonempty (S (R.dual i) ≅ (S i)ᘁ)
  mult : ∀ i j k, R.N i j k = Module.finrank ℂ (S k ⟶ S i ⊗ S j)

attribute [instance] FusionRealization.cat FusionRealization.abelian FusionRealization.biproducts
  FusionRealization.linear FusionRealization.monoidal FusionRealization.monoidalPreadditive
  FusionRealization.monoidalLinear FusionRealization.rigid FusionRealization.finiteDimensional
  FusionRealization.simple

/-- **Categorifiability**: `R` is the based Grothendieck ring of some fusion category over
`ℂ`, witnessed by a `FusionRealization R`. -/
def Categorifiable {ι : Type} [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) : Prop :=
  Nonempty (FusionRealization R)

/-- In a realization, `Hom(S i, S j)` has dimension `1` if `i = j` and `0` otherwise (Schur). -/
theorem FusionRealization.finrank_hom {ι : Type} [Fintype ι] [DecidableEq ι]
    {R : FusionRingData ι} (E : FusionRealization R) (i j : ι) :
    Module.finrank ℂ (E.S i ⟶ E.S j) = if i = j then 1 else 0 := by
  rw [finrank_hom_simple_simple ℂ (E.S i) (E.S j)]
  by_cases h : i = j
  · subst h; simp
  · have : ¬ Nonempty (E.S i ≅ E.S j) := fun ⟨e⟩ => h (E.separates i j ⟨e⟩)
    simp [h, this]

/-- Consistency check: the fusion coefficients of the unit are forced by `mult` alone
(`N_{1j}^k = δ_{jk}`), independently of the ring axiom `unit_left`. -/
theorem FusionRealization.N_unit_left {ι : Type} [Fintype ι] [DecidableEq ι]
    {R : FusionRingData ι} (E : FusionRealization R) (j k : ι) :
    R.N R.unit j k = if k = j then 1 else 0 := by
  obtain ⟨u⟩ := E.unit_iso
  rw [E.mult]
  have e : (E.S k ⟶ E.S R.unit ⊗ E.S j) ≃ₗ[ℂ] (E.S k ⟶ E.S j) :=
    Linear.homCongr ℂ (Iso.refl _) ((u ⊗ᵢ Iso.refl _) ≪≫ λ_ _)
  rw [e.finrank_eq, E.finrank_hom]

end CategoricalWitness

/-- The conjecture relative to any predicate `Cat` on fusion rings. Quantifying over
all `F : FPDim R` is harmless: the FP dimension is unique (`FPDim.d_eq_of_unique`). -/
def ConjectureFor (Cat : ∀ (ι : Type) [Fintype ι] [DecidableEq ι], FusionRingData ι → Prop) :
    Prop :=
  ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι),
    Cat ι R → ∀ F : FPDim R, MultiplicityBudget R F

/-- **The multiplicity budget conjecture** (campaign session 28): every categorifiable
fusion ring satisfies `M ^ 2 + M ≤ D - r + 2`. Open. -/
def Conjecture : Prop := ConjectureFor fun _ _ _ R => Categorifiable R

/-- **Lemma G** (near-group digest `NI-THRESHOLD(c)`, with the referee's correction that
`t` must be a positive *integer*). If `N, t ≥ 1` and `u ≥ 0` are integers and `d > 0`
satisfies `d^2 = t + N d`, then `N^2 + N - 1 - u ≤ N d ↔ N ≤ t + u`. -/
theorem lemmaG (N t u : ℕ) (hN : 1 ≤ N) (ht : 1 ≤ t) {d : ℝ} (hd : 0 < d)
    (hd2 : d ^ 2 = t + N * d) :
    (N : ℝ) ^ 2 + N - 1 - u ≤ N * d ↔ N ≤ t + u := by
  have hN' : (1 : ℝ) ≤ N := by exact_mod_cast hN
  have ht' : (1 : ℝ) ≤ t := by exact_mod_cast ht
  have hdN : (N : ℝ) < d := by nlinarith
  set s := 2 * d - N with hs
  have hs0 : 0 ≤ s := by linarith
  have hs2 : s ^ 2 = (N : ℝ) ^ 2 + 4 * t := by rw [hs]; nlinarith [hd2]
  have key : (N : ℝ) ^ 2 + N - 1 - u ≤ N * d ↔ (N : ℝ) ^ 2 + 2 * N - 2 - 2 * u ≤ N * s := by
    rw [hs]; constructor <;> intro h <;> nlinarith
  rw [key]
  have hsN : (N : ℝ) ≤ s := by nlinarith
  have hNs : (N * s) * (N * s) = (N : ℝ) ^ 2 * (N ^ 2 + 4 * t) := by rw [← hs2]; ring
  constructor
  · intro h
    by_contra hlt
    push Not at hlt
    have hlt' : (t : ℝ) + u + 1 ≤ N := by exact_mod_cast hlt
    have hL : 0 < (N : ℝ) ^ 2 + 2 * N - 2 - 2 * u := by nlinarith
    have hsq := mul_self_le_mul_self hL.le h
    have h3 : (1 : ℝ) ≤ ((N : ℝ) - 1 - u) ^ 2 := by nlinarith
    nlinarith [mul_nonneg (sub_nonneg.2 hlt') (sq_nonneg (N : ℝ))]
  · intro h
    have h' : (N : ℝ) ≤ t + u := by exact_mod_cast h
    rcases le_or_gt N (u + 1) with h1 | h1
    · have h1' : (N : ℝ) ≤ u + 1 := by exact_mod_cast h1
      nlinarith
    · have h1' : (u : ℝ) + 2 ≤ N := by exact_mod_cast h1
      have hL : 0 ≤ (N : ℝ) ^ 2 + 2 * N - 2 - 2 * u := by nlinarith
      have hP : ((N : ℝ) ^ 2 + 2 * N - 2 - 2 * u) ^ 2 ≤ (N * s) ^ 2 := by
        rw [sq (↑N * s), hNs]
        nlinarith [mul_nonneg (sub_nonneg.2 h') (sq_nonneg (N : ℝ))]
      have hms : 0 ≤ (N : ℝ) * s := mul_nonneg (by linarith) hs0
      exact (pow_le_pow_iff_left₀ hL hms (by norm_num : (2 : ℕ) ≠ 0)).1 hP

/-! ## 5. Ring-level theorems -/

namespace FPDim

variable {ι : Type*} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} (F : FPDim R)

theorem nonneg (a : ι) : 0 ≤ F.d a := (F.pos a).le

theorem term_nonneg (a b c : ι) : 0 ≤ (R.N a b c : ℝ) * F.d c :=
  mul_nonneg (Nat.cast_nonneg _) (F.nonneg c)

/-- A single term of `d_a d_b = ∑_c N_{ab}^c d_c`: `N_{ab}^c d_c ≤ d_a d_b` (L1(v)). -/
theorem N_mul_le (a b c : ι) : (R.N a b c : ℝ) * F.d c ≤ F.d a * F.d b := by
  rw [F.mul a b]
  exact Finset.single_le_sum (f := fun c => (R.N a b c : ℝ) * F.d c)
    (fun i _ => F.term_nonneg a b i) (mem_univ c)

/-- Two distinct terms of a nonnegative sum over the basis. -/
theorem pair_le_sum {f : ι → ℝ} (hf : ∀ i, 0 ≤ f i) {x y : ι} (hxy : x ≠ y) :
    f x + f y ≤ ∑ i, f i := by
  have h := Finset.sum_le_sum_of_subset_of_nonneg (f := f) (subset_univ {x, y})
    (fun i _ _ => hf i)
  rwa [Finset.sum_pair hxy] at h

/-- **L1(iii)**: every FP dimension is at least `1`. -/
theorem one_le_dim (a : ι) : 1 ≤ F.d a := by
  have h := F.N_mul_le a (R.dual a) R.unit
  rw [R.pairing, ite_eq_left rfl, F.d_unit, F.d_dual] at h
  have hp := F.pos a
  push_cast at h
  nlinarith

/-- Helper: `m y ≤ x z` and `m z ≤ x y` with `y, z > 0` force `m ≤ x`. -/
private theorem le_of_two_bounds {m x y z : ℝ} (hm : 0 ≤ m) (hx : 0 < x) (hy : 0 < y)
    (hz : 0 < z) (h1 : m * y ≤ x * z) (h2 : m * z ≤ x * y) : m ≤ x := by
  have h3 : (m * y) * (m * z) ≤ (x * z) * (x * y) :=
    mul_le_mul h1 h2 (by positivity) (by positivity)
  have hyz : 0 < y * z := mul_pos hy hz
  have h4 : m ^ 2 * (y * z) ≤ x ^ 2 * (y * z) := by nlinarith
  have h5 : m ^ 2 ≤ x ^ 2 := le_of_mul_le_mul_right h4 hyz
  nlinarith

/-- **L2 / operator fact (1)**: if `N_{ab}^c = m` then `d_a, d_b, d_c ≥ m`. -/
theorem mult_le_dim (a b c : ι) :
    (R.N a b c : ℝ) ≤ F.d a ∧ (R.N a b c : ℝ) ≤ F.d b ∧ (R.N a b c : ℝ) ≤ F.d c := by
  have h1 := F.N_mul_le a b c
  have h2 := F.N_mul_le (R.dual a) c b
  rw [← R.frob_left a b c, F.d_dual] at h2
  have h3 := F.N_mul_le c (R.dual b) a
  rw [← R.frob_right a b c, F.d_dual] at h3
  have hm : (0 : ℝ) ≤ R.N a b c := Nat.cast_nonneg _
  refine ⟨?_, ?_, ?_⟩
  · exact le_of_two_bounds hm (F.pos a) (F.pos c) (F.pos b) h1 h2
  · exact le_of_two_bounds hm (F.pos b) (F.pos c) (F.pos a) (by linarith [mul_comm (F.d a) (F.d b)])
      (by linarith [mul_comm (F.d c) (F.d b)])
  · exact le_of_two_bounds hm (F.pos c) (F.pos b) (F.pos a) (by linarith [mul_comm (F.d a) (F.d c)])
      (by linarith [mul_comm (F.d c) (F.d b)])

/-- Every element of a maximizing triple has dimension `≥ M`. -/
theorem maxMult_le_dim {a b c : ι} (hmax : R.N a b c = R.maxMult) :
    (R.maxMult : ℝ) ≤ F.d a ∧ (R.maxMult : ℝ) ≤ F.d b ∧ (R.maxMult : ℝ) ≤ F.d c := by
  rw [← hmax]; exact F.mult_le_dim a b c

theorem excess_term_nonneg (a : ι) : 0 ≤ F.d a ^ 2 - 1 := by
  have := F.one_le_dim a; nlinarith

theorem excess_nonneg : 0 ≤ F.excess :=
  Finset.sum_nonneg fun i _ => F.excess_term_nonneg i

theorem single_le_excess (x : ι) : F.d x ^ 2 - 1 ≤ F.excess :=
  Finset.single_le_sum (f := fun i => F.d i ^ 2 - 1) (fun i _ => F.excess_term_nonneg i)
    (mem_univ x)

theorem pair_le_excess {x y : ι} (hxy : x ≠ y) :
    (F.d x ^ 2 - 1) + (F.d y ^ 2 - 1) ≤ F.excess :=
  pair_le_sum (f := fun i => F.d i ^ 2 - 1) (fun i => F.excess_term_nonneg i) hxy

/-- The budget in excess form: `M ^ 2 + M ≤ D - r + 2 ↔ (M - 1)(M + 2) ≤ ∑ (d_i ^ 2 - 1)`. -/
theorem budget_iff_excess :
    MultiplicityBudget R F ↔ ((R.maxMult : ℝ) - 1) * (R.maxMult + 2) ≤ F.excess := by
  rw [F.excess_eq, MultiplicityBudget]
  constructor <;> intro h <;> nlinarith [h]

/-- **Theorem B, core**: two *distinct* basis elements of dimension `≥ M` pay for
the budget; in fact `E ≥ 2 (M ^ 2 - 1)`. -/
theorem excess_ge_of_pair {x y : ι} (hxy : x ≠ y) (hx : (R.maxMult : ℝ) ≤ F.d x)
    (hy : (R.maxMult : ℝ) ≤ F.d y) : 2 * ((R.maxMult : ℝ) ^ 2 - 1) ≤ F.excess := by
  have h := F.pair_le_excess hxy
  have hM : (1 : ℝ) ≤ R.maxMult := by exact_mod_cast R.one_le_maxMult
  nlinarith

theorem budget_of_pair {x y : ι} (hxy : x ≠ y) (hx : (R.maxMult : ℝ) ≤ F.d x)
    (hy : (R.maxMult : ℝ) ≤ F.d y) : MultiplicityBudget R F := by
  rw [F.budget_iff_excess]
  have h := F.excess_ge_of_pair hxy hx hy
  have hM : (1 : ℝ) ≤ R.maxMult := by exact_mod_cast R.one_le_maxMult
  nlinarith

/-- **Theorem B** (digest `TB`): if some maximizing triple `(a,b,c)` is *not* of the
form `(X,X,X)` with `X = X*`, the budget holds (for every fusion ring). -/
theorem budget_of_distinct_triple {a b c : ι} (hmax : R.N a b c = R.maxMult)
    (hshape : ¬ (a = b ∧ b = c ∧ R.dual a = a)) : MultiplicityBudget R F := by
  obtain ⟨ha, hb, hc⟩ := F.maxMult_le_dim hmax
  by_cases hab : a = b
  · subst hab
    by_cases hac : a = c
    · subst hac
      have hd : R.dual a ≠ a := fun h => hshape ⟨rfl, rfl, h⟩
      exact F.budget_of_pair hd (by rwa [F.d_dual]) ha
    · exact F.budget_of_pair hac ha hc
  · exact F.budget_of_pair hab ha hb

/-- **L2, self-dual refinement** (with the referee's hypothesis `X ≠ unit`):
if `X = X*` then `d_X ^ 2 ≥ 1 + N_{XX}^X d_X`. -/
theorem selfdual_sq_ge {X : ι} (hX : R.dual X = X) (hXu : X ≠ R.unit) :
    1 + (R.N X X X : ℝ) * F.d X ≤ F.d X ^ 2 := by
  have h := pair_le_sum (f := fun c => (R.N X X c : ℝ) * F.d c) (fun i => F.term_nonneg X X i)
    (Ne.symm hXu)
  try simp only at h
  rw [← F.mul X X, R.pairing, ite_eq_left hX.symm, F.d_unit] at h
  push_cast at h
  nlinarith [h]

/-- Reduction: to prove the budget it suffices to treat a self-dual maximizer
`X ≠ unit` with `N_{XX}^X = M ≥ 2` (Theorems A/B case split). -/
theorem budget_of_selfdual_case
    (h : ∀ X, R.dual X = X → X ≠ R.unit → R.N X X X = R.maxMult → 2 ≤ R.maxMult →
      ((R.maxMult : ℝ) - 1) * (R.maxMult + 2) ≤ F.excess) :
    MultiplicityBudget R F := by
  obtain ⟨a, b, c, hmax⟩ := R.exists_maxMult
  by_cases hshape : a = b ∧ b = c ∧ R.dual a = a
  · obtain ⟨rfl, rfl, hX⟩ := hshape
    rw [F.budget_iff_excess]
    by_cases hM : R.maxMult ≤ 1
    · have h1 : R.maxMult = 1 := le_antisymm hM R.one_le_maxMult
      rw [h1]; push_cast; nlinarith [F.excess_nonneg]
    · have hXu : a ≠ R.unit := by
        rintro rfl; rw [R.N_unit_unit_unit] at hmax; omega
      exact h a hX hXu hmax (by omega)
  · exact F.budget_of_distinct_triple hmax hshape

/-- **Theorem A** (digest `TA`): every fusion ring with `M ≤ 2` satisfies the budget. -/
theorem budget_of_maxMult_le_two (hM : R.maxMult ≤ 2) : MultiplicityBudget R F := by
  refine F.budget_of_selfdual_case fun X hX hXu hmax _ => ?_
  have h1 := F.selfdual_sq_ge hX hXu
  have h2 := F.single_le_excess X
  have h3 := (F.mult_le_dim X X X).1
  rw [hmax] at h1 h3
  have hM' : (R.maxMult : ℝ) ≤ 2 := by exact_mod_cast hM
  have hM1 : (1 : ℝ) ≤ R.maxMult := by exact_mod_cast R.one_le_maxMult
  nlinarith

/-- Operator fact (3): a self-dual maximizer `X ≠ 1` of *integer* dimension pays for
the budget, since `d^2 ≥ 1 + M d` forces `d ≥ M + 1`. -/
theorem excess_ge_of_integral_selfdual {X : ι} (hX : R.dual X = X) (hXu : X ≠ R.unit)
    (hmax : R.N X X X = R.maxMult) (hint : ∃ n : ℕ, F.d X = n) :
    ((R.maxMult : ℝ) - 1) * (R.maxMult + 2) ≤ F.excess := by
  have h1 := F.selfdual_sq_ge hX hXu
  have h2 := F.single_le_excess X
  rw [hmax] at h1
  obtain ⟨n, hn⟩ := hint
  rw [hn] at h1 h2
  have hpos : (0 : ℝ) < n := hn ▸ F.pos X
  have hgt : (R.maxMult : ℝ) < n := by
    by_contra hle
    push Not at hle
    nlinarith
  have hgt' : R.maxMult + 1 ≤ n := by exact_mod_cast hgt
  have hgt'' : (R.maxMult : ℝ) + 1 ≤ n := by exact_mod_cast hgt'
  have hM1 : (1 : ℝ) ≤ R.maxMult := by exact_mod_cast R.one_le_maxMult
  nlinarith

/-- **Theorem C** (digest `TC`): every *integral* fusion ring (all `d_i ∈ ℕ`)
satisfies the budget. Covers `Rep G`, representation rings of semisimple Hopf
algebras, group-theoretical rings. -/
theorem budget_of_integral (hint : ∀ i, ∃ n : ℕ, F.d i = n) : MultiplicityBudget R F :=
  F.budget_of_selfdual_case fun X hX hXu hmax _ =>
    F.excess_ge_of_integral_selfdual hX hXu hmax (hint X)

/-- **Theorem G, exact slack identity** (digest `TG`, with `X ≠ unit`). For a
self-dual `X` with `m = N_{XX}^X`, write `X^2 = 1 + m X + S` with `s = d(S)`, and
`T = ∑_{a ∉ {1, X}} (d_a^2 - 1)`. Then
`E - (m-1)(m+2) = s + T + m (d - m) - (m - 2) = 2 s + T + 3 - m - (d - m)^2`. -/
theorem selfdual_slack_identity {X : ι} (hX : R.dual X = X) (hXu : X ≠ R.unit) :
    let m : ℝ := R.N X X X
    let d : ℝ := F.d X
    let s : ℝ := ∑ c ∈ (univ.erase R.unit).erase X, (R.N X X c : ℝ) * F.d c
    let T : ℝ := ∑ a ∈ (univ.erase R.unit).erase X, (F.d a ^ 2 - 1)
    d ^ 2 = 1 + m * d + s ∧
    F.excess - (m - 1) * (m + 2) = s + T + m * (d - m) - (m - 2) ∧
    F.excess - (m - 1) * (m + 2) = 2 * s + T + 3 - m - (d - m) ^ 2 := by
  intro m d s T
  have hmem : X ∈ univ.erase R.unit := mem_erase.2 ⟨hXu, mem_univ _⟩
  have hsq : d ^ 2 = 1 + m * d + s := by
    have h := F.mul X X
    rw [← Finset.add_sum_erase _ _ (mem_univ R.unit), ← Finset.add_sum_erase _ _ hmem,
      R.pairing, ite_eq_left hX.symm, F.d_unit] at h
    simp only [d, m, s, sq]
    push_cast at h
    linarith
  have hE : F.excess = (d ^ 2 - 1) + T := by
    simp only [FPDim.excess, d, T]
    rw [← Finset.add_sum_erase _ _ (mem_univ R.unit), ← Finset.add_sum_erase _ _ hmem,
      F.d_unit]
    ring
  refine ⟨hsq, ?_, ?_⟩ <;> rw [hE] <;> nlinarith [hsq]


/-! ### Uniqueness of the FP dimension (digest L1(ii))

Quantifying over `F : FPDim R` in `ConjectureFor` is harmless because two FP
dimension functions on the same ring coincide. Proof: `A_{bc} = ∑_a N_{ab}^c` is a
matrix with positive entries, and every FP dimension `d` satisfies
`A d = (∑_a d_a) d`. A min-ratio argument then forces `d = d'`. -/

/-- `∑_c (∑_a N_{ab}^c) d_c = (∑_a d_a) d_b`. -/
theorem rowSum_mul (b : ι) :
    ∑ c, (∑ a, (R.N a b c : ℝ)) * F.d c = (∑ a, F.d a) * F.d b := by
  simp_rw [Finset.sum_mul]
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun a _ => (F.mul a b).symm

include F in
/-- The matrix `A_{bc} = ∑_a N_{ab}^c` has positive entries. -/
theorem rowSum_pos (b c : ι) : 0 < ∑ a, (R.N a b c : ℝ) := by
  have hpos : 0 < F.d c * F.d (R.dual b) := mul_pos (F.pos c) (F.pos _)
  rw [F.mul] at hpos
  have hex : ∃ a, 0 < (R.N c (R.dual b) a : ℝ) * F.d a := by
    by_contra hall
    push Not at hall
    exact absurd hpos (not_lt.2 (Finset.sum_nonpos fun a _ => hall a))
  obtain ⟨a, ha⟩ := hex
  have hN : 0 < (R.N c (R.dual b) a : ℝ) := by
    by_contra h0
    push Not at h0
    have : (R.N c (R.dual b) a : ℝ) = 0 := le_antisymm h0 (Nat.cast_nonneg _)
    rw [this, zero_mul] at ha
    exact lt_irrefl _ ha
  rw [← R.frob_right a b c] at hN
  exact lt_of_lt_of_le hN (Finset.single_le_sum (f := fun a => (R.N a b c : ℝ))
    (fun i _ => Nat.cast_nonneg _) (mem_univ a))

omit [DecidableEq ι] in
private theorem exists_min_ratio {d d' : ι → ℝ} (hd' : ∀ c, 0 < d' c) [Nonempty ι] :
    ∃ t : ℝ, (∀ c, t * d' c ≤ d c) ∧ ∃ b, t * d' b = d b := by
  obtain ⟨b, -, hb⟩ := Finset.exists_min_image univ (fun b => d b / d' b) univ_nonempty
  refine ⟨d b / d' b, fun c => ?_, b, div_mul_cancel₀ _ (hd' b).ne'⟩
  have := hb c (mem_univ c)
  rwa [le_div_iff₀ (hd' c)] at this

private theorem sum_le_of_fp (F' : FPDim R) : ∑ a, F'.d a ≤ ∑ a, F.d a := by
  haveI : Nonempty ι := ⟨R.unit⟩
  obtain ⟨t, ht, b, hb⟩ := exists_min_ratio (d := F.d) F'.pos
  have hsum : 0 ≤ ∑ c, (∑ a, (R.N a b c : ℝ)) * (F.d c - t * F'.d c) :=
    Finset.sum_nonneg fun c _ =>
      mul_nonneg (rowSum_pos F b c).le (by linarith [ht c])
  have hexp : ∑ c, (∑ a, (R.N a b c : ℝ)) * (F.d c - t * F'.d c) =
      (∑ a, F.d a) * F.d b - t * ((∑ a, F'.d a) * F'.d b) := by
    rw [← F.rowSum_mul, ← F'.rowSum_mul, Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun c _ => by ring
  rw [hexp] at hsum
  have hdb := F.pos b
  have h2 : t * ((∑ a, F'.d a) * F'.d b) = (∑ a, F'.d a) * F.d b := by rw [← hb]; ring
  rw [h2] at hsum
  by_contra hlt
  push Not at hlt
  nlinarith [mul_pos (sub_pos.2 hlt) hdb]

/-- **Uniqueness of the FP dimension** (digest L1(ii)). -/
theorem d_eq_of_unique (F' : FPDim R) : F.d = F'.d := by
  haveI : Nonempty ι := ⟨R.unit⟩
  have hΛ : ∑ a, F.d a = ∑ a, F'.d a := le_antisymm (F'.sum_le_of_fp F) (F.sum_le_of_fp F')
  obtain ⟨t, ht, b, hb⟩ := exists_min_ratio (d := F.d) F'.pos
  have hexp : ∑ c, (∑ a, (R.N a b c : ℝ)) * (F.d c - t * F'.d c) = 0 := by
    have : ∑ c, (∑ a, (R.N a b c : ℝ)) * (F.d c - t * F'.d c) =
        (∑ a, F.d a) * F.d b - t * ((∑ a, F'.d a) * F'.d b) := by
      rw [← F.rowSum_mul, ← F'.rowSum_mul, Finset.mul_sum, ← Finset.sum_sub_distrib]
      exact Finset.sum_congr rfl fun c _ => by ring
    rw [this, hΛ, ← hb]; ring
  have hzero := (Finset.sum_eq_zero_iff_of_nonneg fun c _ =>
    mul_nonneg (rowSum_pos F b c).le (by linarith [ht c])).1 hexp
  have heq : ∀ c, F.d c = t * F'.d c := fun c => by
    have h := hzero c (mem_univ c)
    rcases mul_eq_zero.1 h with h | h
    · exact absurd h (rowSum_pos F b c).ne'
    · linarith
  have ht1 : t = 1 := by
    have := heq R.unit
    rw [F.d_unit, F'.d_unit] at this
    linarith
  funext c
  rw [heq c, ht1, one_mul]

/-! ### Classification of violators (digest `TH`, `REDUCTION`, `LK`)

`violation_selfdual_maximizer`, `rankOneExtension_budget_iff` and the full forward
classification `violation_structure` are proved. -/

/-- **The proved part of Theorem H** (Theorems A, B, C combined). In a budget
violator every maximizing triple equals `(X,X,X)` for one `X` with `X = X*`,
`X ≠ 1`; moreover `M ≥ 3` and `d_X` is not an integer. -/
theorem violation_selfdual_maximizer (hviol : ¬ MultiplicityBudget R F) :
    ∃ X, R.dual X = X ∧ X ≠ R.unit ∧ R.N X X X = R.maxMult ∧ 3 ≤ R.maxMult ∧
      (¬ ∃ n : ℕ, F.d X = n) ∧
      ∀ a b c, R.N a b c = R.maxMult → a = X ∧ b = X ∧ c = X := by
  have hdiag : ∀ a b c, R.N a b c = R.maxMult → a = b ∧ b = c ∧ R.dual a = a := by
    intro a b c hmax
    by_contra hshape
    exact hviol (F.budget_of_distinct_triple hmax hshape)
  obtain ⟨a, b, c, hmax⟩ := R.exists_maxMult
  obtain ⟨rfl, rfl, hX⟩ := hdiag a b c hmax
  have hM3 : 3 ≤ R.maxMult := by
    by_contra h
    push Not at h
    exact hviol (F.budget_of_maxMult_le_two (by omega))
  have hXu : a ≠ R.unit := by
    rintro rfl; rw [R.N_unit_unit_unit] at hmax; omega
  refine ⟨a, hX, hXu, hmax, hM3, ?_, ?_⟩
  · intro hint
    apply hviol
    rw [F.budget_iff_excess]
    exact F.excess_ge_of_integral_selfdual hX hXu hmax hint
  · intro a' b' c' hmax'
    obtain ⟨rfl, rfl, -⟩ := hdiag a' b' c' hmax'
    by_contra hne
    have hne' : a' ≠ a := fun h => hne ⟨h, h, h⟩
    exact hviol (F.budget_of_pair hne' (F.maxMult_le_dim hmax').1 (F.maxMult_le_dim hmax).1)

/-- **Theorem H, threshold** (digest `LK`, `NI-THRESHOLD(b)`, `THM-A(B)`). Let
`X = X* ≠ 1`, let every other basis element have integer dimension, and let
`X^2 = ∑_{c ≠ X} d_c c + N_{XX}^X X` (hypothesis `hsq`; `X c = c X = d_c X` then
follows by reciprocity and is not assumed). With `K = B ∖ {X}`, the budget holds iff
`N_{XX}^X ≤ 3 FPdim(K) - rank(K)`. As the referees note, this holds even when
`N_{XX}^X` is not the global maximum `M`: then `M` is attained at a triple meeting
`K`, so `N_{XX}^X < M ≤ FPdim K`, and `K` integral gives the budget.

Proof: `d_X^2 = κ + N d_X`, `E = d_X^2 - 1 + κ - k`, then `lemmaG` with `t = κ`,
`u = 2κ - k`. -/
theorem rankOneExtension_budget_iff {X : ι} (hX : R.dual X = X) (hXu : X ≠ R.unit)
    (hint : ∀ c, c ≠ X → ∃ n : ℕ, F.d c = n)
    (hsq : ∀ c, c ≠ X → (R.N X X c : ℝ) = F.d c) :
    MultiplicityBudget R F ↔
      (R.N X X X : ℝ) ≤ 3 * (∑ c ∈ univ.erase X, F.d c ^ 2) - ((R.rank : ℝ) - 1) := by
  classical
  choose! n hn using hint
  have hmemX : ∀ c ∈ univ.erase X, c ≠ X := fun c hc => ne_of_mem_erase hc
  -- `κ = FPdim K` and `k = rank K` as natural numbers
  set κ : ℕ := ∑ c ∈ univ.erase X, n c ^ 2 with hκdef
  set k : ℕ := (univ.erase X).card with hkdef
  have hκ : (∑ c ∈ univ.erase X, F.d c ^ 2) = κ := by
    rw [hκdef]; push_cast
    exact sum_congr rfl fun c hc => by rw [hn c (hmemX c hc)]
  have hk : (R.rank : ℝ) - 1 = k := by
    have h1 : k + 1 = R.rank := by
      rw [hkdef, card_erase_of_mem (mem_univ X), card_univ, FusionRingData.rank]
      have : 0 < Fintype.card ι := Fintype.card_pos_iff.2 ⟨X⟩
      omega
    rw [← h1]; push_cast; ring
  have hkκ : k ≤ κ := by
    rw [hkdef, hκdef, card_eq_sum_ones]
    refine sum_le_sum fun c hc => ?_
    have h1 := F.one_le_dim c
    rw [hn c (hmemX c hc)] at h1
    have : 1 ≤ n c := by exact_mod_cast h1
    nlinarith
  have hκ1 : 1 ≤ κ := by
    have hu : R.unit ∈ univ.erase X := mem_erase.2 ⟨Ne.symm hXu, mem_univ _⟩
    have h1 := F.d_unit
    rw [hn _ (Ne.symm hXu)] at h1
    have : n R.unit = 1 := by exact_mod_cast h1
    calc 1 = n R.unit ^ 2 := by rw [this]; rfl
      _ ≤ κ := single_le_sum (f := fun c => n c ^ 2) (fun _ _ => Nat.zero_le _) hu
  rw [hκ, hk]
  -- `d_X^2 = κ + N_{XX}^X d_X` and `E = (d_X^2 - 1) + κ - k`
  have hdX : F.d X ^ 2 = κ + (R.N X X X : ℝ) * F.d X := by
    have h := F.mul X X
    rw [← add_sum_erase _ _ (mem_univ X)] at h
    rw [sq, h, ← hκ]
    have : ∑ c ∈ univ.erase X, (R.N X X c : ℝ) * F.d c = ∑ c ∈ univ.erase X, F.d c ^ 2 :=
      sum_congr rfl fun c hc => by rw [hsq c (hmemX c hc), sq]
    rw [this]; ring
  have hE : F.excess = F.d X ^ 2 - 1 + κ - k := by
    rw [FPDim.excess, ← add_sum_erase _ _ (mem_univ X), sum_sub_distrib, hκ, sum_const,
      nsmul_eq_mul, mul_one, ← hkdef]
    ring
  rw [F.budget_iff_excess, hE]
  rcases (R.le_maxMult X X X).lt_or_eq with hlt | heq
  · -- `N_{XX}^X < M`: both sides hold
    constructor
    · intro _
      obtain ⟨a, b, c, hmax⟩ := R.exists_maxMult
      obtain ⟨ha, hb, hc⟩ := F.maxMult_le_dim hmax
      -- some element of the maximizing triple lies in `K`
      have hex : ∃ e, e ≠ X ∧ (R.maxMult : ℝ) ≤ F.d e := by
        by_cases hax : a = X
        · by_cases hbx : b = X
          · by_cases hcx : c = X
            · subst hax hbx hcx; omega
            · exact ⟨c, hcx, hc⟩
          · exact ⟨b, hbx, hb⟩
        · exact ⟨a, hax, ha⟩
      obtain ⟨e, heX, he⟩ := hex
      have he1 := F.one_le_dim e
      have he2 : F.d e ^ 2 ≤ κ := by
        rw [← hκ]
        exact single_le_sum (f := fun c => F.d c ^ 2) (fun _ _ => sq_nonneg _)
          (mem_erase.2 ⟨heX, mem_univ e⟩)
      have hlt' : (R.N X X X : ℝ) < R.maxMult := by exact_mod_cast hlt
      have hkκ' : (k : ℝ) ≤ κ := by exact_mod_cast hkκ
      nlinarith
    · intro _
      rw [← hE, ← F.budget_iff_excess]
      refine F.budget_of_selfdual_case fun Y hY hYu hmax _ => ?_
      have hYX : Y ≠ X := by rintro rfl; omega
      exact F.excess_ge_of_integral_selfdual hY hYu hmax ⟨n Y, hn Y hYX⟩
  · -- `N_{XX}^X = M`: Lemma G with `t = κ`, `u = 2κ - k`
    rw [← heq]
    have hN1 : 1 ≤ R.N X X X := heq ▸ R.one_le_maxMult
    have hG := lemmaG (R.N X X X) κ (2 * κ - k) hN1 hκ1 (F.pos X) hdX
    have hu : ((2 * κ - k : ℕ) : ℝ) = 2 * κ - k := by
      rw [Nat.cast_sub (by omega)]; push_cast; ring
    rw [hu] at hG
    have h3 : ((κ + (2 * κ - k) : ℕ) : ℝ) = 3 * κ - k := by
      rw [Nat.cast_add, Nat.cast_sub (by omega)]; push_cast; ring
    rw [← h3, Nat.cast_le, ← hG]
    constructor <;> intro h <;> nlinarith [hdX]

/-- A single term of `T = ∑_{a ∉ {1, X}} (d_a^2 - 1)`. -/
theorem violation_T_single {X a : ι} (haX : a ≠ X) (hau : a ≠ R.unit) :
    F.d a ^ 2 - 1 ≤ ∑ i ∈ (univ.erase R.unit).erase X, (F.d i ^ 2 - 1) :=
  Finset.single_le_sum (f := fun i => F.d i ^ 2 - 1) (fun i _ => F.excess_term_nonneg i)
    (mem_erase.2 ⟨haX, mem_erase.2 ⟨hau, mem_univ a⟩⟩)

/-- Two distinct terms of `T`. -/
theorem violation_T_pair {X a b : ι} (haX : a ≠ X) (hau : a ≠ R.unit) (hbX : b ≠ X)
    (hbu : b ≠ R.unit) (hab : a ≠ b) :
    (F.d a ^ 2 - 1) + (F.d b ^ 2 - 1) ≤ ∑ i ∈ (univ.erase R.unit).erase X, (F.d i ^ 2 - 1) := by
  have hsub : ({a, b} : Finset ι) ⊆ (univ.erase R.unit).erase X := by
    intro i hi
    rcases mem_insert.1 hi with rfl | hi
    · exact mem_erase.2 ⟨haX, mem_erase.2 ⟨hau, mem_univ _⟩⟩
    · rw [mem_singleton] at hi
      subst hi
      exact mem_erase.2 ⟨hbX, mem_erase.2 ⟨hbu, mem_univ _⟩⟩
  have h := Finset.sum_le_sum_of_subset_of_nonneg (f := fun i => F.d i ^ 2 - 1) hsub
    (fun i _ _ => F.excess_term_nonneg i)
  rwa [Finset.sum_pair hab] at h

/-- **Step 0**: in a violator with self-dual maximizer `X`, `T < M - 2` and `M < d_X`. -/
theorem violation_step0 {X : ι} (hviol : ¬ MultiplicityBudget R F) (hX : R.dual X = X)
    (hXu : X ≠ R.unit) (hmax : R.N X X X = R.maxMult) :
    (∑ i ∈ (univ.erase R.unit).erase X, (F.d i ^ 2 - 1)) < (R.maxMult : ℝ) - 2 ∧
      (R.maxMult : ℝ) < F.d X := by
  obtain ⟨hsq, h2, -⟩ := F.selfdual_slack_identity hX hXu
  rw [F.budget_iff_excess] at hviol
  push Not at hviol
  rw [hmax] at hsq h2
  have hs : 0 ≤ ∑ c ∈ (univ.erase R.unit).erase X, (R.N X X c : ℝ) * F.d c :=
    Finset.sum_nonneg fun i _ => F.term_nonneg X X i
  have hdpos := F.pos X
  have hM0 : (0 : ℝ) ≤ R.maxMult := Nat.cast_nonneg _
  have hdM : (R.maxMult : ℝ) < F.d X := by
    by_contra hle
    push Not at hle
    nlinarith
  refine ⟨?_, hdM⟩
  nlinarith


/-- **Step 1** (`K` is closed): if `T < d_X - 1`, no `a, b ≠ X` has `X ⊂ a b`. -/
theorem violation_step1 {X : ι} (hT : (∑ i ∈ (univ.erase R.unit).erase X, (F.d i ^ 2 - 1)) < F.d X - 1)
    (a b : ι) (haX : a ≠ X) (hbX : b ≠ X) : R.N a b X = 0 := by
  by_contra hne
  have hN1 : (1 : ℝ) ≤ R.N a b X := by exact_mod_cast Nat.one_le_iff_ne_zero.2 hne
  have hau : a ≠ R.unit := by
    rintro rfl
    rw [R.unit_left, ite_eq_right hbX] at hne
    exact hne rfl
  have hbu : b ≠ R.unit := by
    rintro rfl
    rw [R.unit_right, ite_eq_right haX] at hne
    exact hne rfl
  have hle := F.N_mul_le a b X
  have hdX := F.pos X
  have hdX1 := F.one_le_dim X
  have hda := F.pos a
  have hdb := F.pos b
  have hd : F.d X ≤ F.d a * F.d b := by nlinarith
  by_cases hab : a = b
  · subst hab
    have h1 := F.violation_T_single haX hau
    nlinarith
  · have h1 := F.violation_T_pair haX hau hbX hbu hab
    nlinarith [sq_nonneg (F.d a - F.d b)]

/-- If `X = X*` and `c ≠ X`, then `c* ≠ X`. -/
theorem dual_ne_of_ne {X c : ι} (hX : R.dual X = X) (hc : c ≠ X) : R.dual c ≠ X := by
  intro h
  apply hc
  rw [← R.dual_dual c, h, hX]

/-- **Step 2a**: for `c, e ≠ X`, `N_{Xc}^e = 0`. -/
theorem violation_step2_zero {X : ι} (hX : R.dual X = X) (hclos : ∀ a b, a ≠ X → b ≠ X → R.N a b X = 0)
    {c e : ι} (hc : c ≠ X) (he : e ≠ X) : R.N X c e = 0 := by
  rw [R.frob_right X c e]
  exact hclos e (R.dual c) he (dual_ne_of_ne hX hc)

/-- **Step 2b**: for `c ≠ X`, `N_{XX}^c = d_c`. -/
theorem violation_step2_dim {X : ι} (hX : R.dual X = X) (hclos : ∀ a b, a ≠ X → b ≠ X → R.N a b X = 0)
    {c : ι} (hc : c ≠ X) : (R.N X X c : ℝ) = F.d c := by
  have h := F.mul X c
  rw [Finset.sum_eq_single X (fun e _ he => by rw [violation_step2_zero hX hclos hc he]; simp)
    (fun h => absurd (mem_univ X) h)] at h
  have hXc : R.N X c X = R.N X X c := by
    rw [R.frob_left X c X, hX]
  rw [hXc] at h
  have hdX := F.pos X
  have : F.d X * (F.d c - R.N X X c) = 0 := by linarith
  rcases mul_eq_zero.1 this with h0 | h0
  · linarith
  · linarith

/-- A rational root of `x^2 = a + b x` (`a, b ∈ ℤ`) is an integer. -/
theorem rat_den_eq_one_of_quadratic (q : ℚ) (a b : ℤ) (h : q ^ 2 = a + b * q) : q.den = 1 := by
  have h2 : (q.num : ℚ) ^ 2 = a * (q.den : ℚ) ^ 2 + b * q.num * q.den := by
    rw [← Rat.mul_den_eq_num]
    linear_combination (q.den : ℚ) ^ 2 * h
  have h3 : q.num ^ 2 = a * (q.den : ℤ) ^ 2 + b * q.num * q.den := by exact_mod_cast h2
  have hdvd : (q.den : ℤ) ∣ q.num ^ 2 := ⟨a * q.den + b * q.num, by rw [h3]; ring⟩
  have hdvd' : q.den ∣ q.num.natAbs ^ 2 := by
    have := Int.natAbs_dvd_natAbs.2 hdvd
    simpa [Int.natAbs_pow] using this
  exact Nat.Coprime.eq_one_of_dvd (Nat.Coprime.pow_right 2 q.reduced.symm) hdvd'

/-- A positive real root of `x^2 = a + b x` (`a, b ∈ ℕ`) that is not a natural number is
irrational. -/
theorem irrational_of_quadratic {x : ℝ} (a b : ℕ) (hx : x ^ 2 = a + b * x) (hpos : 0 < x)
    (hnot : ¬ ∃ n : ℕ, x = n) : Irrational x := by
  rintro ⟨q, rfl⟩
  have hq : q ^ 2 = ((a : ℤ) : ℚ) + ((b : ℤ) : ℚ) * q := by
    push_cast
    exact_mod_cast hx
  have hden := rat_den_eq_one_of_quadratic q a b hq
  have hnum := Rat.coe_int_num_of_den_eq_one hden
  have hpos' : (0 : ℚ) < q := by exact_mod_cast hpos
  have hnum0 : 0 < q.num := Rat.num_pos.2 hpos'
  obtain ⟨n, hn⟩ := Int.eq_ofNat_of_zero_le hnum0.le
  apply hnot
  refine ⟨n, ?_⟩
  rw [← hnum, hn]
  push_cast
  rfl

/-- **Theorem H, forward direction** (report Theorem 3.9). A budget violator
is a *rank-one extension* `K ∪ {X}` of an integral fusion ring `K`: `X = X*` is the
unique maximizer, `X c = c X = d_c X` for `c ∈ K`, `X^2 = ∑_{c ∈ K} d_c c + M X`,
`K` is closed under multiplication, `M ≥ 3 FPdim(K) - rank(K) + 1`, and `d_X` and
`D` are irrational.

Proof, following the paper: Step 0 (slack identity), Step 1 (closure of `K`),
Step 2 (absorption and integrality), the threshold via `rankOneExtension_budget_iff`,
and irrationality of the root of `d^2 = κ + M d`. -/
theorem violation_structure (hviol : ¬ MultiplicityBudget R F) :
    ∃ X, R.dual X = X ∧ R.N X X X = R.maxMult ∧ 3 ≤ R.maxMult ∧
      (∀ c, c ≠ X → ∃ n : ℕ, F.d c = n) ∧
      (∀ c, c ≠ X → (R.N X X c : ℝ) = F.d c) ∧
      (∀ c e, c ≠ X → (R.N X c e : ℝ) = if e = X then F.d c else 0) ∧
      (∀ c e, c ≠ X → (R.N c X e : ℝ) = if e = X then F.d c else 0) ∧
      (∀ a b, a ≠ X → b ≠ X → R.N a b X = 0) ∧
      3 * (∑ c ∈ univ.erase X, F.d c ^ 2) - ((R.rank : ℝ) - 1) + 1 ≤ R.maxMult ∧
      Irrational (F.d X) ∧ Irrational F.globalDim := by
  obtain ⟨X, hX, hXu, hmax, hM3, hnint, -⟩ := F.violation_selfdual_maximizer hviol
  obtain ⟨hT, hdM⟩ := F.violation_step0 hviol hX hXu hmax
  have hM3' : (3 : ℝ) ≤ R.maxMult := by exact_mod_cast hM3
  have hT' : (∑ i ∈ (univ.erase R.unit).erase X, (F.d i ^ 2 - 1)) < F.d X - 1 := by linarith
  have hclos := F.violation_step1 hT'
  have hsq : ∀ c, c ≠ X → (R.N X X c : ℝ) = F.d c := fun c hc => F.violation_step2_dim hX hclos hc
  have hint : ∀ c, c ≠ X → ∃ n : ℕ, F.d c = n := fun c hc => ⟨R.N X X c, (hsq c hc).symm⟩
  have hXc : ∀ c e, c ≠ X → (R.N X c e : ℝ) = if e = X then F.d c else 0 := by
    intro c e hc
    split_ifs with he
    · rw [he, R.frob_left X c X, hX]
      exact hsq c hc
    · rw [violation_step2_zero hX hclos hc he]; simp
  have hcX : ∀ c e, c ≠ X → (R.N c X e : ℝ) = if e = X then F.d c else 0 := by
    intro c e hc
    rw [R.dual_anti_mult c X e, hX, hXc _ _ (dual_ne_of_ne hX hc), F.d_dual]
    have : R.dual e = X ↔ e = X :=
      ⟨fun h => by rw [← R.dual_dual e, h, hX], fun h => by rw [h, hX]⟩
    simp only [this]
  -- `κ = FPdim K` as a natural number
  set κ : ℕ := ∑ c ∈ univ.erase X, R.N X X c ^ 2 with hκdef
  have hκ : (∑ c ∈ univ.erase X, F.d c ^ 2) = κ := by
    rw [hκdef]; push_cast
    exact sum_congr rfl fun c hc => by rw [hsq c (ne_of_mem_erase hc)]
  have hd2 : F.d X ^ 2 = κ + (R.maxMult : ℝ) * F.d X := by
    have h := F.mul X X
    rw [← add_sum_erase _ _ (mem_univ X), hmax] at h
    have : ∑ c ∈ univ.erase X, (R.N X X c : ℝ) * F.d c = ∑ c ∈ univ.erase X, F.d c ^ 2 :=
      sum_congr rfl fun c hc => by rw [hsq c (ne_of_mem_erase hc), sq]
    rw [this, hκ] at h
    rw [sq, h]; ring
  have hthr : 3 * (∑ c ∈ univ.erase X, F.d c ^ 2) - ((R.rank : ℝ) - 1) + 1 ≤ R.maxMult := by
    have hiff := F.rankOneExtension_budget_iff hX hXu hint hsq
    rw [hmax] at hiff
    have hlt : 3 * (∑ c ∈ univ.erase X, F.d c ^ 2) - ((R.rank : ℝ) - 1) < R.maxMult := by
      by_contra h
      push Not at h
      exact hviol (hiff.2 h)
    rw [hκ] at hlt ⊢
    have hz : ((3 * (κ : ℤ) - ((R.rank : ℤ) - 1) : ℤ) : ℝ) =
        3 * (κ : ℝ) - ((R.rank : ℝ) - 1) := by push_cast; ring
    rw [← hz] at hlt ⊢
    have hlt' : 3 * (κ : ℤ) - ((R.rank : ℤ) - 1) < (R.maxMult : ℤ) := by exact_mod_cast hlt
    have h1 : 3 * (κ : ℤ) - ((R.rank : ℤ) - 1) + 1 ≤ (R.maxMult : ℤ) := hlt'
    have h2 : (((3 * (κ : ℤ) - ((R.rank : ℤ) - 1) + 1 : ℤ)) : ℝ) ≤ ((R.maxMult : ℤ) : ℝ) :=
      Int.cast_le.2 h1
    push_cast at h2 ⊢
    linarith
  have hirr : Irrational (F.d X) := irrational_of_quadratic κ R.maxMult hd2 (F.pos X) hnint
  refine ⟨X, hX, hmax, hM3, hint, hsq, hXc, hcX, hclos, hthr, hirr, ?_⟩
  have hD : F.globalDim = ((2 * κ : ℕ) : ℝ) + (R.maxMult : ℝ) * F.d X := by
    rw [FPDim.globalDim, ← add_sum_erase _ _ (mem_univ X), hκ, hd2]
    push_cast
    ring
  rw [hD]
  exact (hirr.natCast_mul (by omega)).natCast_add _

/-- **Corollary H(1) / Theorem D** (digest `TD`, `TH`): if `D = FPdim R` is rational,
the budget holds. Proved from `violation_structure`. -/
theorem budget_of_globalDim_rational (h : ∃ q : ℚ, F.globalDim = q) :
    MultiplicityBudget R F := by
  by_contra hv
  obtain ⟨X, -, -, -, -, -, -, -, -, -, -, hirr⟩ := F.violation_structure hv
  obtain ⟨q, hq⟩ := h
  exact hirr ⟨q, hq.symm⟩

/-- **Theorem D** (digest `TD`): weakly integral rings (all `d_i^2 ∈ ℕ`) satisfy the
budget. Proved through `violation_structure`; the digest also has a direct
Galois-conjugation proof (Proposition `PW`). -/
theorem budget_of_weaklyIntegral (h : ∀ i, ∃ q : ℕ, F.d i ^ 2 = q) :
    MultiplicityBudget R F := by
  choose q hq using h
  refine F.budget_of_globalDim_rational ⟨((∑ i, q i : ℕ) : ℚ), ?_⟩
  simp [FPDim.globalDim, hq]

/-- **Dimension gap, ring-level predicate** (campaign session 31). Every self-dual
`X ≠ 1` with self-multiplicity `N_{XX}^X ≥ 2` has `d_X ≥ N_{XX}^X + 1`. The braided
dimension gap conjecture says this holds for the Grothendieck ring of every braided
fusion category over `ℂ`. It fails for fusion rings in general (the `Z3+6` near-group
has `d_X = 3 + 2√3 < 7`), and the hypothesis `N_{XX}^X ≥ 2` is needed (Fibonacci has
`N = 1`, `d = (1 + √5)/2 < 2`). -/
def DimensionGap : Prop :=
  ∀ X, R.dual X = X → X ≠ R.unit → 2 ≤ R.N X X X → ((R.N X X X : ℕ) : ℝ) + 1 ≤ F.d X

/-- **The dimension gap implies the budget** (ring level, `sorry`-free): a violator's
unique maximizer `X` would have `d_X ≥ M + 1`, so `E ≥ d_X^2 - 1 ≥ M^2 + 2M`. -/
theorem budget_of_dimensionGap (hgap : F.DimensionGap) : MultiplicityBudget R F := by
  by_contra hviol
  obtain ⟨X, hX, hXu, hmax, hM3, -, -⟩ := F.violation_selfdual_maximizer hviol
  have hd := hgap X hX hXu (by rw [hmax]; omega)
  rw [hmax] at hd
  apply hviol
  rw [F.budget_iff_excess]
  have h1 := F.single_le_excess X
  have hM : (3 : ℝ) ≤ R.maxMult := by exact_mod_cast hM3
  have hsq : ((R.maxMult : ℝ) + 1) ^ 2 ≤ F.d X ^ 2 :=
    pow_le_pow_left₀ (by linarith) hd 2
  nlinarith

end FPDim

/-! ### Near-group and rank-2 inequalities over `ℝ`

The near-group ring `R(G,m)` (`|G| = n`) has `r = n + 1`, `M = max 1 m`,
`d_X = (m + √(m^2 + 4n))/2` and `D = 2n + m d_X`. -/

/-- FP dimension of the non-invertible object of the near-group ring `R(G,m)`, `|G| = n`. -/
noncomputable def nearGroupDim (n m : ℕ) : ℝ := (m + √((m : ℝ) ^ 2 + 4 * n)) / 2

/-- Global FP dimension `D = 2n + m d_X` of `R(G,m)`. -/
noncomputable def nearGroupGlobalDim (n m : ℕ) : ℝ := 2 * n + m * nearGroupDim n m

theorem nearGroupDim_sq (n m : ℕ) :
    nearGroupDim n m ^ 2 = n + m * nearGroupDim n m := by
  have hs := Real.sq_sqrt (show (0 : ℝ) ≤ (m : ℝ) ^ 2 + 4 * n by positivity)
  unfold nearGroupDim
  nlinarith [hs]

theorem nearGroupDim_pos (n m : ℕ) (hn : 1 ≤ n) : 0 < nearGroupDim n m := by
  unfold nearGroupDim
  have : 0 < √((m : ℝ) ^ 2 + 4 * n) := Real.sqrt_pos.2 (by
    have : (1 : ℝ) ≤ n := by exact_mod_cast hn
    positivity)
  positivity

/-- Core real inequality (digest `NG-THRESHOLD`, `CN`): for integers `n, m ≥ 1`,
`m^2 + m ≤ n + m d + 1 ↔ m ≤ 2n` where `d = (m + √(m^2+4n))/2`. -/
theorem nearGroup_core_iff (n m : ℕ) (hn : 1 ≤ n) (hm : 1 ≤ m) :
    (m : ℝ) ^ 2 + m ≤ n + m * nearGroupDim n m + 1 ↔ m ≤ 2 * n := by
  set s := √((m : ℝ) ^ 2 + 4 * n) with hs_def
  have hs0 : 0 ≤ s := Real.sqrt_nonneg _
  have hs2 : s ^ 2 = (m : ℝ) ^ 2 + 4 * n := Real.sq_sqrt (by positivity)
  have hd : nearGroupDim n m = (m + s) / 2 := rfl
  rw [hd]
  have hn' : (1 : ℝ) ≤ n := by exact_mod_cast hn
  have hm' : (1 : ℝ) ≤ m := by exact_mod_cast hm
  -- the budget is `L ≤ m s` with `L = m^2 + 2m - 2n - 2`
  have key : (m : ℝ) ^ 2 + m ≤ n + m * ((m + s) / 2) + 1 ↔
      (m : ℝ) ^ 2 + 2 * m - 2 * n - 2 ≤ m * s := by
    constructor <;> intro h <;> linarith
  rw [key]
  have hsm : (m : ℝ) ≤ s := by nlinarith
  constructor
  · intro h
    by_contra hlt
    push Not at hlt
    have hlt' : (2 : ℝ) * n + 1 ≤ m := by exact_mod_cast hlt
    -- `L > 0` and `L^2 - m^2 s^2 = 4 P_n(m) ≥ 4 n^2 > 0`
    have hL : 0 < (m : ℝ) ^ 2 + 2 * m - 2 * n - 2 := by nlinarith
    have hsq := mul_self_le_mul_self hL.le h
    nlinarith [mul_nonneg (sub_nonneg.2 hlt') (sq_nonneg (m : ℝ))]
  · intro h
    have h' : (m : ℝ) ≤ 2 * n := by exact_mod_cast h
    rcases le_or_gt m (n + 1) with h1 | h1
    · -- `m ≤ n + 1`: `L ≤ m^2 ≤ m s`
      have h1' : (m : ℝ) ≤ n + 1 := by exact_mod_cast h1
      nlinarith
    · -- `n + 1 < m ≤ 2n`: `L ≥ 0` and `P_n(m) < 0`
      have h1' : (n : ℝ) + 2 ≤ m := by exact_mod_cast h1
      have hL : 0 ≤ (m : ℝ) ^ 2 + 2 * m - 2 * n - 2 := by nlinarith
      have hP : ((m : ℝ) ^ 2 + 2 * m - 2 * n - 2) ^ 2 ≤ (m * s) ^ 2 := by
        rw [mul_pow, hs2]
        nlinarith [mul_nonneg (sub_nonneg.2 h') (sq_nonneg (m : ℝ))]
      have hms : 0 ≤ (m : ℝ) * s := mul_nonneg (by linarith) hs0
      exact (pow_le_pow_iff_left₀ hL hms (by norm_num : (2 : ℕ) ≠ 0)).1 hP

/-- **Near-group budget** (digest `CN`, `NG-THRESHOLD(i)`), as a real statement:
for `n ≥ 1` and every `m ≥ 0`, with `M = max 1 m`, `D = 2n + m d_X`, `r = n + 1`,
`M^2 + M ≤ D - r + 2 ↔ m ≤ 2n`. -/
theorem nearGroup_budget_iff (n m : ℕ) (hn : 1 ≤ n) :
    ((max 1 m : ℕ) : ℝ) ^ 2 + (max 1 m : ℕ) ≤ nearGroupGlobalDim n m - (n + 1) + 2 ↔
      m ≤ 2 * n := by
  unfold nearGroupGlobalDim
  rcases Nat.eq_zero_or_pos m with rfl | hm
  · have hn' : (1 : ℝ) ≤ n := by exact_mod_cast hn
    simp only [Nat.cast_zero, zero_mul, add_zero, zero_le, iff_true]
    norm_num
    linarith
  · rw [max_eq_right hm, ← nearGroup_core_iff n m hn hm]
    constructor <;> intro h <;> linarith

/-- **Operator fact (4), corrected scope**: for `m = k n` with `k ≥ 0`, the budget
holds iff `k ≤ 2`. -/
theorem nearGroup_budget_iff_k (n k : ℕ) (hn : 1 ≤ n) :
    ((max 1 (k * n) : ℕ) : ℝ) ^ 2 + (max 1 (k * n) : ℕ) ≤
        nearGroupGlobalDim n (k * n) - (n + 1) + 2 ↔ k ≤ 2 := by
  rw [nearGroup_budget_iff n (k * n) hn]
  exact Nat.mul_le_mul_right_iff (by omega)

/-- The squared polynomial form of operator fact (4) is equivalent to `k ≤ 2` for
`k, n ≥ 1` (hence to the budget, by `nearGroup_budget_iff_k`). -/
theorem nearGroup_poly_iff (n k : ℕ) (hn : 1 ≤ n) (hk : 1 ≤ k) :
    4 * (k : ℤ) ^ 2 * n ^ 3 * (k - 2) ≤ 8 * k * n ^ 2 + 8 * k * n - 4 * n ^ 2 - 8 * n - 4 ↔
      k ≤ 2 := by
  have hn' : (1 : ℤ) ≤ n := by exact_mod_cast hn
  have hk' : (1 : ℤ) ≤ k := by exact_mod_cast hk
  constructor
  · intro h
    by_contra hlt
    push Not at hlt
    have hk3 : (3 : ℤ) ≤ k := by exact_mod_cast hlt
    -- LHS ≥ 4 k^2 n^3 ≥ 4 k^2 n^2, and 4 k^2 n^2 - RHS = 4 (n (k-1) - 1)^2 ≥ 4
    have h1 : 4 * (k : ℤ) ^ 2 * n ^ 3 ≤ 4 * (k : ℤ) ^ 2 * n ^ 3 * (k - 2) := by
      nlinarith [mul_nonneg (mul_nonneg (sq_nonneg (k : ℤ)) (pow_nonneg (by linarith : (0 : ℤ) ≤ n) 3))
        (sub_nonneg.2 hk3)]
    have h2 : 4 * (k : ℤ) ^ 2 * n ^ 2 ≤ 4 * (k : ℤ) ^ 2 * n ^ 3 := by
      nlinarith [mul_nonneg (mul_nonneg (sq_nonneg (k : ℤ)) (sq_nonneg (n : ℤ))) (sub_nonneg.2 hn')]
    have h3 : (2 : ℤ) ≤ n * (k - 1) := by nlinarith
    nlinarith [mul_nonneg (sub_nonneg.2 h3) (by linarith : (0 : ℤ) ≤ n * (k - 1) - 1)]
  · intro h
    have hk2 : (k : ℤ) ≤ 2 := by exact_mod_cast h
    nlinarith [mul_nonneg (mul_nonneg (sq_nonneg (k : ℤ)) (pow_nonneg (by linarith : (0 : ℤ) ≤ n) 3))
      (sub_nonneg.2 hk2), mul_nonneg (sub_nonneg.2 hn') (sub_nonneg.2 hk')]

/-- **Referee correction to operator fact (4)**: at `k = 0` (Tambara–Yamagami rings)
the squared polynomial inequality is false although the budget holds. -/
theorem nearGroup_poly_false_k0 (n : ℕ) :
    ¬ (4 * ((0 : ℕ) : ℤ) ^ 2 * n ^ 3 * ((0 : ℕ) - 2) ≤
        8 * (0 : ℕ) * n ^ 2 + 8 * (0 : ℕ) * n - 4 * n ^ 2 - 8 * n - 4) := by
  push_cast
  nlinarith [sq_nonneg (n : ℤ)]

/-- **Rank 2** (digest `RANK2`, operator fact (5)): `X^2 = 1 + l X` has
`d = (l + √(l^2+4))/2`, `D = 1 + d^2`, `r = 2`, `M = max 1 l`; the budget holds iff
`l ≤ 2`. -/
theorem rank2_budget_iff (l : ℕ) :
    ((max 1 l : ℕ) : ℝ) ^ 2 + (max 1 l : ℕ) ≤ (1 + nearGroupDim 1 l ^ 2) - 2 + 2 ↔ l ≤ 2 := by
  have h := nearGroup_budget_iff 1 l le_rfl
  unfold nearGroupGlobalDim at h
  rw [nearGroupDim_sq] at *
  convert h using 2
  push_cast
  ring

/-- `Z3 + 6` (Izumi) has exact slack `12 √3 - 20 > 0`. -/
theorem slack_Z3_plus_6 :
    nearGroupGlobalDim 3 6 - (3 + 1) + 2 - ((6 : ℝ) ^ 2 + 6) = 12 * √3 - 20 ∧
      0 < 12 * √3 - 20 := by
  have h48 : √((6 : ℝ) ^ 2 + 4 * 3) = 4 * √3 := by
    rw [show ((6 : ℝ) ^ 2 + 4 * 3) = 4 ^ 2 * 3 by norm_num, Real.sqrt_mul (by norm_num),
      Real.sqrt_sq (by norm_num)]
  have h3 : (5 : ℝ) / 3 < √3 := by
    rw [Real.lt_sqrt (by norm_num)]; norm_num
  refine ⟨?_, by linarith⟩
  unfold nearGroupGlobalDim nearGroupDim
  push_cast
  rw [h48]
  ring


/-! ## 6. Concrete near-group rings `R(G,m)` and the rank-2 rings `R(1,l)`

Basis `Option G`: `some g` is the invertible `g ∈ G`, `none` is `X`.
`g h = gh`, `g X = X g = X`, `X^2 = ∑_g g + m X`. `G` is any finite group
(abelian or not). -/

section NearGroupRing

variable (G : Type) [Group G] [Fintype G] [DecidableEq G]

/-- Structure constants of the near-group ring `R(G,m)`. -/
def nearGroupN (m : ℕ) : Option G → Option G → Option G → ℕ
  | some g, some h, some k => if g * h = k then 1 else 0
  | some _, none, none => 1
  | none, some _, none => 1
  | none, none, some _ => 1
  | none, none, none => m
  | _, _, _ => 0

variable {G}

theorem sum_mul_right_eq (k l : G) : ∑ e : G, (if e * k = l then (1 : ℕ) else 0) = 1 := by
  simp [← eq_mul_inv_iff_mul_eq]

theorem sum_mul_left_eq (g l : G) : ∑ e : G, (if g * e = l then (1 : ℕ) else 0) = 1 := by
  simp [← eq_inv_mul_iff_mul_eq]

omit [Fintype G] [DecidableEq G] in
theorem inv_mul_eq_iff' (g h k : G) : g⁻¹ * k = h ↔ g * h = k := by
  rw [inv_mul_eq_iff_eq_mul, eq_comm]

omit [Fintype G] [DecidableEq G] in
theorem mul_inv_eq_iff' (g h k : G) : k * h⁻¹ = g ↔ g * h = k := by
  rw [mul_inv_eq_iff_eq_mul, eq_comm]

omit [Fintype G] [DecidableEq G] in
theorem eq_inv_iff' (g h : G) : h = g⁻¹ ↔ g * h = 1 := by
  rw [eq_comm, inv_eq_iff_mul_eq_one]

variable (G)

/-- The near-group fusion ring `R(G,m)`; all axioms are proved. -/
def nearGroupRing (m : ℕ) : FusionRingData (Option G) where
  N := nearGroupN G m
  unit := some 1
  dual := Option.map (·⁻¹)
  unit_left a b := by cases a <;> cases b <;> simp [nearGroupN]
  unit_right a b := by cases a <;> cases b <;> simp [nearGroupN]
  dual_unit := by simp
  dual_dual a := by cases a <;> simp
  pairing a b := by
    cases a <;> cases b <;> simp [nearGroupN, eq_inv_iff']
  assoc a b c d := by
    cases a <;> cases b <;> cases c <;> cases d <;>
      simp only [Fintype.sum_option, nearGroupN, boole_mul, one_mul, mul_one, mul_zero,
        zero_mul, add_zero, zero_add, Finset.sum_ite_eq, Finset.mem_univ, ite_true,
        sum_mul_right_eq, sum_mul_left_eq, Finset.sum_const_zero, mul_assoc]
  frob_left a b c := by
    cases a <;> cases b <;> cases c <;> simp [nearGroupN, inv_mul_eq_iff']
  frob_right a b c := by
    cases a <;> cases b <;> cases c <;> simp [nearGroupN, mul_inv_eq_iff']

omit [DecidableEq G] in
theorem one_le_card_group : 1 ≤ Fintype.card G := Fintype.card_pos

/-- The FP dimension of `R(G,m)`: `d_g = 1`, `d_X = (m + √(m^2 + 4|G|))/2`. -/
noncomputable def nearGroupFP (m : ℕ) : FPDim (nearGroupRing G m) where
  d a := a.elim (nearGroupDim (Fintype.card G) m) fun _ => 1
  d_unit := rfl
  pos a := by
    cases a
    · exact nearGroupDim_pos _ _ (one_le_card_group G)
    · exact one_pos
  mul a b := by
    cases a <;> cases b <;> simp [nearGroupRing, nearGroupN, Fintype.sum_option]
    nlinarith [nearGroupDim_sq (Fintype.card G) m]
  d_dual a := by cases a <;> rfl

theorem nearGroupRing_rank (m : ℕ) : (nearGroupRing G m).rank = Fintype.card G + 1 := by
  simp [FusionRingData.rank]

theorem nearGroupRing_maxMult (m : ℕ) : (nearGroupRing G m).maxMult = max 1 m := by
  apply le_antisymm
  · refine Finset.sup_le fun t _ => ?_
    obtain ⟨a, b, c⟩ := t
    cases a <;> cases b <;> cases c <;> simp [nearGroupRing, nearGroupN] <;> split_ifs <;> simp
  · exact max_le (nearGroupRing G m).one_le_maxMult ((nearGroupRing G m).le_maxMult none none none)

theorem nearGroupFP_globalDim (m : ℕ) :
    (nearGroupFP G m).globalDim = nearGroupGlobalDim (Fintype.card G) m := by
  simp only [FPDim.globalDim, nearGroupFP, Fintype.sum_option, Option.elim_none, Option.elim_some,
    one_pow, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one, nearGroupDim_sq,
    nearGroupGlobalDim]
  ring

/-- **Near-group theorem, ring level** (digest `CN`, `NG-THRESHOLD(i)`, `NG` of
`forms-physics`): for every finite group `G` and every `m ≥ 0`, the near-group ring
`R(G,m)` satisfies the multiplicity budget iff `m ≤ 2|G|`. -/
theorem nearGroupRing_budget_iff (m : ℕ) :
    MultiplicityBudget (nearGroupRing G m) (nearGroupFP G m) ↔ m ≤ 2 * Fintype.card G := by
  rw [MultiplicityBudget, nearGroupRing_maxMult, nearGroupFP_globalDim, nearGroupRing_rank,
    Nat.cast_add, Nat.cast_one]
  exact nearGroup_budget_iff _ m (one_le_card_group G)

/-- The rank-2 fusion ring `R(1,l)`: `X^2 = 1 + l X`. -/
abbrev rank2Ring (l : ℕ) : FusionRingData (Option Unit) := nearGroupRing Unit l

/-- **Rank 2, ring level** (digest `RANK2`, operator fact (5)): `R(1,l)` satisfies the
budget iff `l ≤ 2`. In particular `R(1,3)` violates it, so the budget is not a
theorem about fusion rings. -/
theorem rank2Ring_budget_iff (l : ℕ) :
    MultiplicityBudget (rank2Ring l) (nearGroupFP Unit l) ↔ l ≤ 2 := by
  rw [nearGroupRing_budget_iff]; simp

theorem rank2Ring_three_violates : ¬ MultiplicityBudget (rank2Ring 3) (nearGroupFP Unit 3) := by
  rw [rank2Ring_budget_iff]; norm_num

/-- `Z3 + 6` (Izumi Thm 10.19, categorified) satisfies the budget, with `m = 2|G|`. -/
theorem nearGroupRing_Z3_6_budget :
    MultiplicityBudget (nearGroupRing (Multiplicative (ZMod 3)) 6)
      (nearGroupFP (Multiplicative (ZMod 3)) 6) := by
  rw [nearGroupRing_budget_iff]; simp

/-- `R(C4,12)` violates the budget; whether it is categorifiable is the first open
near-group case (digest `CAT-COROLLARIES(d)`, `OPEN (O1)`). -/
theorem nearGroupRing_C4_12_violates :
    ¬ MultiplicityBudget (nearGroupRing (Multiplicative (ZMod 4)) 12)
      (nearGroupFP (Multiplicative (ZMod 4)) 12) := by
  rw [nearGroupRing_budget_iff]; simp

end NearGroupRing

/-! ## 7. Consequences of the conjecture (conditional, ring-level proofs) -/

/-- Under the conjecture, every categorifiable near-group ring has `m ≤ 2|G|`
(digest `COROLLARY-E(i)`); this is stronger than Schopieray's Conjecture 4.7 for
odd `p`. -/
theorem nearGroup_le_of_conjecture (hC : Conjecture) {G : Type} [Group G] [Fintype G]
    [DecidableEq G] {m : ℕ} (hcat : Categorifiable (nearGroupRing G m)) :
    m ≤ 2 * Fintype.card G :=
  (nearGroupRing_budget_iff G m).1 (hC _ _ hcat _)

/-- Under the conjecture, `R(1,3)` is not categorifiable (consistent with Ostrik:
only `l ∈ {0,1}` are). -/
theorem rank2Ring_three_not_categorifiable (hC : Conjecture) : ¬ Categorifiable (rank2Ring 3) :=
  fun hcat => rank2Ring_three_violates (hC _ _ hcat _)

/-- A categorified `R(G,m)` with `m > 2|G|` would refute the conjecture
(e.g. `R(C4,12)`, `R(C5,15)`, or an output of Izumi Thm 12.17 with `s ≥ 2`). -/
theorem not_conjecture_of_nearGroup {G : Type} [Group G] [Fintype G] [DecidableEq G] {m : ℕ}
    (hm : 2 * Fintype.card G < m) (hcat : Categorifiable (nearGroupRing G m)) : ¬ Conjecture :=
  fun hC => absurd (nearGroup_le_of_conjecture hC hcat) (by omega)

section BraidedWitness

open CategoryTheory

/-- A *braided* fusion category realizing `R`: a `FusionRealization R` with a braiding. -/
structure BraidedFusionRealization {ι : Type} [Fintype ι] [DecidableEq ι]
    (R : FusionRingData ι) extends FusionRealization R where
  [braided : BraidedCategory C]

attribute [instance] BraidedFusionRealization.braided

/-- **Braided categorifiability**: `R` is the based Grothendieck ring of a braided fusion
category over `ℂ`, witnessed by a `BraidedFusionRealization R`. -/
def BraidedCategorifiable {ι : Type} [Fintype ι] [DecidableEq ι] (R : FusionRingData ι) :
    Prop :=
  Nonempty (BraidedFusionRealization R)

theorem BraidedCategorifiable.categorifiable {ι : Type} [Fintype ι] [DecidableEq ι]
    {R : FusionRingData ι} (h : BraidedCategorifiable R) : Categorifiable R :=
  h.elim fun b => ⟨b.toFusionRealization⟩

end BraidedWitness

/-- **The braided dimension gap conjecture** (campaign session 31). Open. -/
def BraidedGapConjecture : Prop :=
  ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι),
    BraidedCategorifiable R → ∀ F : FPDim R, F.DimensionGap

/-- The braided dimension gap conjecture implies the multiplicity budget for braided
fusion categories (a ring-level proof, `sorry`-free). -/
theorem budget_braided_of_gapConjecture (h : BraidedGapConjecture) :
    ConjectureFor fun _ _ _ R => BraidedCategorifiable R :=
  fun ι _ _ R hR F => F.budget_of_dimensionGap (h ι R hR F)

/-! ## 8. Bridge to `prototype/lean/BasedRing.lean`

`BasedRingMirror` is a verbatim copy of the Props of the repository's Lean-core
kernel (namespace `AutoTQFT` there). When both files live in one Lake project,
delete this namespace, `import BasedRing`, and replace `BasedRingMirror.` by nothing:
the two proofs below then bridge `FusionRingData (Fin n)` and `IsBasedRing`. -/

namespace BasedRingMirror

structure Presentation (n : Nat) where
  N : Fin n → Fin n → Fin n → Nat
  unit : Fin n
  dual : Fin n → Fin n

variable {n : Nat}

def sumBasis (n : Nat) (f : Fin n → Nat) : Nat :=
  (List.ofFn f).foldl (· + ·) 0

def UnitAxiom (P : Presentation n) : Prop :=
  ∀ a b : Fin n,
    P.N P.unit a b = (if a = b then 1 else 0) ∧
    P.N a P.unit b = (if a = b then 1 else 0)

def DualInvolution (P : Presentation n) : Prop :=
  P.dual P.unit = P.unit ∧ ∀ a : Fin n, P.dual (P.dual a) = a

def Pairing (P : Presentation n) : Prop :=
  ∀ a b : Fin n, P.N a b P.unit = (if b = P.dual a then 1 else 0)

def Associativity (P : Presentation n) : Prop :=
  ∀ a b c d : Fin n,
    sumBasis n (fun e => P.N a b e * P.N e c d) =
    sumBasis n (fun e => P.N b c e * P.N a e d)

def DualAntiMult (P : Presentation n) : Prop :=
  ∀ a b c : Fin n, P.N a b c = P.N (P.dual b) (P.dual a) (P.dual c)

def Frobenius (P : Presentation n) : Prop :=
  ∀ a b c : Fin n,
    P.N a b c = P.N (P.dual a) c b ∧ P.N a b c = P.N c (P.dual b) a

def Axioms (P : Presentation n) : Prop :=
  UnitAxiom P ∧ DualInvolution P ∧ Pairing P ∧
  Associativity P ∧ DualAntiMult P ∧ Frobenius P

def IsBasedRing (P : Presentation n) : Prop := Axioms P

theorem foldl_add_eq (l : List ℕ) (acc : ℕ) : l.foldl (· + ·) acc = acc + l.sum := by
  induction l generalizing acc with
  | nil => simp
  | cons x xs ih => simp [List.foldl, ih, Nat.add_assoc]

/-- The kernel's `sumBasis` is the Mathlib finite sum. -/
theorem sumBasis_eq_sum (f : Fin n → ℕ) : sumBasis n f = ∑ i, f i := by
  rw [sumBasis, foldl_add_eq, zero_add, List.sum_ofFn]

end BasedRingMirror

namespace FusionRingData

open BasedRingMirror

/-- A kernel-certified presentation (`IsBasedRing P`, e.g. from a generated
`by decide` certificate) is a `FusionRingData`. -/
def ofPresentation {n : ℕ} (P : Presentation n) (h : IsBasedRing P) : FusionRingData (Fin n) where
  N := P.N
  unit := P.unit
  dual := P.dual
  unit_left a b := (h.1 a b).1
  unit_right a b := (h.1 a b).2
  dual_unit := h.2.1.1
  dual_dual := h.2.1.2
  pairing := h.2.2.1
  assoc a b c d := by
    have := h.2.2.2.1 a b c d
    rwa [sumBasis_eq_sum, sumBasis_eq_sum] at this
  frob_left a b c := (h.2.2.2.2.2 a b c).1
  frob_right a b c := (h.2.2.2.2.2 a b c).2

/-- The underlying presentation of a `FusionRingData` on `Fin n`. -/
def toPresentation {n : ℕ} (R : FusionRingData (Fin n)) : Presentation n :=
  ⟨R.N, R.unit, R.dual⟩

/-- Every `FusionRingData (Fin n)` satisfies the kernel's `IsBasedRing`
(including `DualAntiMult`, which is derived here). -/
theorem isBasedRing_toPresentation {n : ℕ} (R : FusionRingData (Fin n)) :
    IsBasedRing R.toPresentation := by
  refine ⟨fun a b => ⟨R.unit_left a b, R.unit_right a b⟩, ⟨R.dual_unit, R.dual_dual⟩,
    R.pairing, fun a b c d => ?_, R.dual_anti_mult, fun a b c => ⟨R.frob_left a b c,
      R.frob_right a b c⟩⟩
  simp only [toPresentation, sumBasis_eq_sum]
  exact R.assoc a b c d

theorem ofPresentation_toPresentation {n : ℕ} (R : FusionRingData (Fin n)) :
    ofPresentation R.toPresentation R.isBasedRing_toPresentation = R := rfl

end FusionRingData


/-! ### Odd-order near-groups: the algebraic core of Theorem 4.4 (session 39) -/

/-- **Algebraic core of Theorem 4.4** (odd-order near-groups, odd `k`). The categorical
inputs enter as hypotheses: `d, d'` are the roots of `x^2 = n + n k x` (in the field `K`
of values of the centre's twists and dimensions), `D = n + d^2`, `σ` is the Galois
automorphism squaring the twists and exchanging `d, d'`, and the Ng–Schauenburg indicator
equations `A_j + d B_j = D` (`j = 1, 2`), `B_1 + d C_1 = 0`, `B_2 + d C_2 = D ν` hold with
`σ (A₁, B₁, C₁) = (A₂, B₂, C₂)`. Then `ν = k`, i.e. `ν₂(ρ) = k`. -/
theorem nearGroup_indicator_core {K : Type*} [Field K] (σ : K ≃+* K) (n k : ℕ)
    (d d' A₁ B₁ C₁ A₂ B₂ C₂ ν : K)
    (hd : σ d = d') (hd' : σ d' = d)
    (hsum : d + d' = n * k) (hprod : d * d' = -n) (hne : d ≠ d')
    (hD0 : (n : K) + d ^ 2 ≠ 0) (hd0 : d ≠ 0)
    (hA : σ A₁ = A₂) (hB : σ B₁ = B₂) (hC : σ C₁ = C₂)
    (e1 : A₁ + d * B₁ = n + d ^ 2) (e2 : A₂ + d * B₂ = n + d ^ 2)
    (f1 : B₁ + d * C₁ = 0) (f2 : B₂ + d * C₂ = (n + d ^ 2) * ν) :
    ν = k := by
  have e1' : A₂ + d' * B₂ = n + d' ^ 2 := by
    have := congrArg σ e1
    simpa [map_add, map_mul, map_pow, map_natCast, hA, hB, hd] using this
  have hB2 : B₂ = n * k := by
    have hsub : d - d' ≠ 0 := sub_ne_zero.mpr hne
    apply mul_left_cancel₀ hsub
    linear_combination e2 - e1' + (d - d') * hsum
  have hB1 : B₁ = n * k := by
    apply σ.injective
    rw [hB, hB2, map_mul, map_natCast, map_natCast]
  have hC1 : C₁ = k * d' := by
    apply mul_left_cancel₀ hd0
    linear_combination f1 - hB1 - (k : K) * hprod
  have hC2 : C₂ = k * d := by
    rw [← hC, hC1, map_mul, map_natCast, hd']
  apply mul_left_cancel₀ hD0
  linear_combination -f2 + hB2 + d * hC2

/-- Corollary of `nearGroup_indicator_core`: since `ρ` is self-dual, `ν₂(ρ) = ±1`, so `k = 1`
(report Theorem 4.4, whose remaining inputs -- the indicator formula, the Cauchy theorem and
`σ₂(d) = d'` for `n(nk^2+4) ≡ 5 mod 8` -- are categorical or number-theoretic and are
hypotheses here). -/
theorem nearGroup_k_eq_one_of_indicator {K : Type*} [Field K] [CharZero K] (σ : K ≃+* K)
    (n k : ℕ) (d d' A₁ B₁ C₁ A₂ B₂ C₂ ν : K)
    (hd : σ d = d') (hd' : σ d' = d)
    (hsum : d + d' = n * k) (hprod : d * d' = -n) (hne : d ≠ d')
    (hD0 : (n : K) + d ^ 2 ≠ 0) (hd0 : d ≠ 0)
    (hA : σ A₁ = A₂) (hB : σ B₁ = B₂) (hC : σ C₁ = C₂)
    (e1 : A₁ + d * B₁ = n + d ^ 2) (e2 : A₂ + d * B₂ = n + d ^ 2)
    (f1 : B₁ + d * C₁ = 0) (f2 : B₂ + d * C₂ = (n + d ^ 2) * ν)
    (hν : ν = 1 ∨ ν = -1) : k = 1 := by
  have h := nearGroup_indicator_core σ n k d d' A₁ B₁ C₁ A₂ B₂ C₂ ν hd hd' hsum hprod hne hD0
    hd0 hA hB hC e1 e2 f1 f2
  rcases hν with h1 | h1
  · rw [h1] at h; exact_mod_cast h.symm
  · rw [h1] at h
    have : (k : K) + 1 = 0 := by rw [← h]; ring
    exact absurd this (by exact_mod_cast Nat.succ_ne_zero k)


/-- **Algebraic core of Corollary 4.5** (rank-one extensions `R(K, κ)`). With `N = FPdim K`,
`d, d'` the roots of `x^2 = N + κ x`, and the indicator equations for the centre's
`K`-weight `a_Z = ∑_c d_c [F(Z):c]` and `ρ`-multiplicity `b_Z`, the Galois automorphism
exchanging `d, d'` forces `N ν = κ`, i.e. `ν₂(ρ) = κ / N`. The hypothesis
`A₂ + d B₂ = N + d^2` encodes `∑_{c ∈ K} d_c ν₂(c) = 1`. -/
theorem nearIntegral_indicator_core {K : Type*} [Field K] (σ : K ≃+* K) (N κ : ℕ)
    (d d' A₁ B₁ C₁ A₂ B₂ C₂ ν : K)
    (hd : σ d = d') (hd' : σ d' = d)
    (hsum : d + d' = κ) (hprod : d * d' = -N) (hne : d ≠ d')
    (hD0 : (N : K) + d ^ 2 ≠ 0) (hd0 : d ≠ 0)
    (hA : σ A₁ = A₂) (hB : σ B₁ = B₂) (hC : σ C₁ = C₂)
    (e1 : A₁ + d * B₁ = N + d ^ 2) (e2 : A₂ + d * B₂ = N + d ^ 2)
    (f1 : B₁ + d * C₁ = 0) (f2 : B₂ + d * C₂ = (N + d ^ 2) * ν) :
    (N : K) * ν = κ := by
  have e1' : A₂ + d' * B₂ = N + d' ^ 2 := by
    have := congrArg σ e1
    simpa [map_add, map_mul, map_pow, map_natCast, hA, hB, hd] using this
  have hB2 : B₂ = κ := by
    have hsub : d - d' ≠ 0 := sub_ne_zero.mpr hne
    apply mul_left_cancel₀ hsub
    linear_combination e2 - e1' + (d - d') * hsum
  have hB1 : B₁ = κ := by
    apply σ.injective
    rw [hB, hB2, map_natCast]
  have hC1 : (N : K) * C₁ = κ * d' := by
    apply mul_left_cancel₀ hd0
    linear_combination (N : K) * f1 - (N : K) * hB1 - (κ : K) * hprod
  have hC2 : (N : K) * C₂ = κ * d := by
    have := congrArg σ hC1
    rwa [map_mul, map_mul, map_natCast, map_natCast, hC, hd'] at this
  apply mul_left_cancel₀ hD0
  linear_combination -(N : K) * f2 + (N : K) * hB2 + d * hC2

/-- Corollary 4.5, algebraic form: with `ν = ±1` (self-dual `ρ`), `κ = N`. -/
theorem nearIntegral_kappa_eq_of_indicator {K : Type*} [Field K] [CharZero K] (σ : K ≃+* K)
    (N κ : ℕ) (d d' A₁ B₁ C₁ A₂ B₂ C₂ ν : K)
    (hd : σ d = d') (hd' : σ d' = d)
    (hsum : d + d' = κ) (hprod : d * d' = -N) (hne : d ≠ d')
    (hD0 : (N : K) + d ^ 2 ≠ 0) (hd0 : d ≠ 0)
    (hA : σ A₁ = A₂) (hB : σ B₁ = B₂) (hC : σ C₁ = C₂)
    (e1 : A₁ + d * B₁ = N + d ^ 2) (e2 : A₂ + d * B₂ = N + d ^ 2)
    (f1 : B₁ + d * C₁ = 0) (f2 : B₂ + d * C₂ = (N + d ^ 2) * ν)
    (hν : ν = 1 ∨ ν = -1) : κ = N := by
  have h := nearIntegral_indicator_core σ N κ d d' A₁ B₁ C₁ A₂ B₂ C₂ ν hd hd' hsum hprod hne
    hD0 hd0 hA hB hC e1 e2 f1 f2
  rcases hν with h1 | h1
  · rw [h1, mul_one] at h; exact_mod_cast h.symm
  · rw [h1] at h
    have : (κ : K) + N = 0 := by rw [← h]; ring
    have h0 : κ + N = 0 := by exact_mod_cast this
    have hN : N = 0 := by omega
    have hk : κ = 0 := by omega
    rw [hN, hk]

end AutoTQFT
