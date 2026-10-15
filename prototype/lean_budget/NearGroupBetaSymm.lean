import NearGroupBeta
import NearGroupHeisenberg

/-!
# The Heisenberg bicharacter `β(g, k) = F^{gρk}_ρ` is symmetric and non-degenerate

For a spherical realization of a pointed rank-one extension (`ρ ⊗ ρ = ⊕_{g ∈ K} g ⊕ κ ρ`),
`betaM g k` is the scalar by which left `g`-absorption and right `k`-absorption of `ρ` fail to
commute (`NearGroupBeta.lean`), and `χ_k(g) · β(g, k) = 1` (`charN_mul_betaM`).

* `mixed_relation_left`, `theta_gam_left`, `trH_mu_mul_betaM_left`: the **mirror image** of the
  shift law `trH_mu_mul_betaM`, obtained by absorbing `k` into the *first* strand from the left
  instead of into the second strand from the right: the eigenvalue of `γ_g` on `Hom(kx, ρ ⊗ ρ)`
  times `β(k, g)` is its eigenvalue on `Hom(x, ρ ⊗ ρ)`.
* `betaM_symm`: comparing the two shift laws at `x = 1` gives **`β(g, k) = β(k, g)`**.
  No positivity, no adjoints and no irrationality are used.
* `betaM_nondeg`: for irrational `d`, **`β` is non-degenerate**: for `g ≠ 1` some `β(g, k) ≠ 1`
  (otherwise all characters `χ_k` would be trivial at `g`, contradicting Izumi's orthogonality
  `∑_k χ_k(g)⁻¹ = 0`).

Together these identify the commutation pairing `betaC` of the strand actions on `Hom(𝟙, ρ^{⊗3})`
(`ThirdRotationBridge.lean`; it is *definitionally* `betaM`) with the symmetric non-degenerate
Heisenberg bicharacter.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- The mixed relation in the form used for left absorption into the first strand:
`α ≫ k ◁ u_g ≫ f_k = β(k, g) · ((f_k ▷ g) ≫ u_g)`. -/
theorem mixed_relation_left (k g : {c : ι // c ≠ X}) :
    (α_ (E.S k.1) ρ (E.S g.1)).hom ≫ (E.S k.1 ◁ (E.rIso h hpt g).hom) ≫ (E.lIso h hpt k).hom =
      E.betaM h hpt k g • (((E.lIso h hpt k).hom ▷ E.S g.1) ≫ (E.rIso h hpt g).hom) := by
  have hm := congrArg (fun f => ((E.lIso h hpt k).hom ▷ E.S g.1) ≫ f ≫ (E.lIso h hpt k).hom)
    (E.mixed_relation h hpt k g)
  simp only [Linear.smul_comp, Linear.comp_smul, Category.assoc, Iso.inv_hom_id,
    Category.comp_id] at hm
  rw [← hm, ← comp_whiskerRight_assoc, Iso.hom_inv_id, MonoidalCategory.id_whiskerRight,
    Category.id_comp]

/-- The structural identity behind the mirrored shift law. -/
theorem theta_gam_left {Z : E.C} (k g : {c : ι // c ≠ X}) (t : Z ⟶ ρ ⊗ ρ) :
    (E.S k.1 ◁ (t ≫ E.gam h hpt g)) ≫ (α_ (E.S k.1) ρ ρ).inv ≫ ((E.lIso h hpt k).hom ▷ ρ) =
      E.betaM h hpt k g • ((E.S k.1 ◁ t) ≫ (α_ (E.S k.1) ρ ρ).inv ≫
        ((E.lIso h hpt k).hom ▷ ρ) ≫ E.gam h hpt g) := by
  have hA : (E.S k.1 ◁ t) ≫ (α_ (E.S k.1) ρ ρ).inv ≫ ((E.lIso h hpt k).hom ▷ ρ) ≫
      E.gam h hpt g =
      (E.S k.1 ◁ t) ≫ (E.S k.1 ◁ (ρ ◁ (E.lIso h hpt g).inv)) ≫
        (α_ (E.S k.1) ρ (E.S g.1 ⊗ ρ)).inv ≫ (α_ (E.S k.1 ⊗ ρ) (E.S g.1) ρ).inv ≫
        ((((E.lIso h hpt k).hom ▷ E.S g.1) ≫ (E.rIso h hpt g).hom) ▷ ρ) := by
    simp only [gam, comp_whiskerRight]
    rw [← whisker_exchange_assoc, associator_inv_naturality_left_assoc]
    monoidal
  have hB : (E.S k.1 ◁ (t ≫ E.gam h hpt g)) ≫ (α_ (E.S k.1) ρ ρ).inv ≫
      ((E.lIso h hpt k).hom ▷ ρ) =
      (E.S k.1 ◁ t) ≫ (E.S k.1 ◁ (ρ ◁ (E.lIso h hpt g).inv)) ≫
        (α_ (E.S k.1) ρ (E.S g.1 ⊗ ρ)).inv ≫ (α_ (E.S k.1 ⊗ ρ) (E.S g.1) ρ).inv ≫
        (((α_ (E.S k.1) ρ (E.S g.1)).hom ≫ (E.S k.1 ◁ (E.rIso h hpt g).hom) ≫
          (E.lIso h hpt k).hom) ▷ ρ) := by
    simp only [gam, comp_whiskerRight, MonoidalCategory.whiskerLeft_comp]
    monoidal
  rw [hB, mixed_relation_left, hA, MonoidalLinear.smul_whiskerRight, Linear.comp_smul,
    Linear.comp_smul, Linear.comp_smul, Linear.comp_smul]

/-- **Mirrored shift law**: the eigenvalue of `γ_g` on `Hom(kx, ρ ⊗ ρ)` times `β(k, g)` is its
eigenvalue on `Hom(x, ρ ⊗ ρ)`. -/
theorem trH_mu_mul_betaM_left (x k g : {c : ι // c ≠ X}) :
    E.trH (E.mu h hpt k x).1 (E.gam h hpt g) * E.betaM h hpt k g =
      E.trH x.1 (E.gam h hpt g) := by
  set B := E.stdBasis X hpt
  set Θ : E.S k.1 ⊗ E.S x.1 ⟶ ρ ⊗ ρ :=
    (E.S k.1 ◁ B.s x) ≫ (α_ (E.S k.1) ρ ρ).inv ≫ ((E.lIso h hpt k).hom ▷ ρ) with hΘ
  set v := (E.pIso h hpt k x).inv ≫ Θ with hvdef
  have hv : v ≠ 0 := by
    intro h0
    have hr : v ≫ (((E.lIso h hpt k).inv ▷ ρ) ≫ (α_ (E.S k.1) ρ ρ).hom ≫ (E.S k.1 ◁ B.q x) ≫
        (E.pIso h hpt k x).hom) = 𝟙 _ := by
      simp only [hvdef, hΘ, Category.assoc, ← comp_whiskerRight_assoc, Iso.hom_inv_id,
        MonoidalCategory.id_whiskerRight, Category.id_comp, Iso.inv_hom_id_assoc]
      rw [← MonoidalCategory.whiskerLeft_comp_assoc, B.sq, MonoidalCategory.whiskerLeft_id,
        Category.id_comp, Iso.inv_hom_id]
    rw [h0, zero_comp] at hr
    exact E.id_S_ne_zero _ hr.symm
  have hx := E.eigen_line hpt x.2 (B.s x) (E.gam h hpt g)
  have hth := E.theta_gam_left h hpt k g (B.s x)
  rw [hx, MonoidalLinear.whiskerLeft_smul, Linear.smul_comp] at hth
  have hmk := E.eigen_line hpt (E.mu h hpt k x).2 v (E.gam h hpt g)
  have hth' : E.trH x.1 (E.gam h hpt g) • Θ = E.betaM h hpt k g • (Θ ≫ E.gam h hpt g) := by
    rw [hΘ]; simpa only [Category.assoc] using hth
  have key : E.trH x.1 (E.gam h hpt g) • v =
      (E.betaM h hpt k g * E.trH (E.mu h hpt k x).1 (E.gam h hpt g)) • v := by
    calc E.trH x.1 (E.gam h hpt g) • v
        = (E.pIso h hpt k x).inv ≫ (E.trH x.1 (E.gam h hpt g) • Θ) := by
          rw [hvdef, Linear.comp_smul]
      _ = (E.pIso h hpt k x).inv ≫ (E.betaM h hpt k g • (Θ ≫ E.gam h hpt g)) := by rw [hth']
      _ = E.betaM h hpt k g • (v ≫ E.gam h hpt g) := by
          rw [Linear.comp_smul, hvdef]; simp only [hΘ, Category.assoc]
      _ = _ := by rw [hmk, smul_smul]
  rw [mul_comm]
  exact (smul_left_injective ℂ hv key).symm

/-- **`β` is symmetric**: `β(g, k) = β(k, g)`. -/
theorem betaM_symm (g k : {c : ι // c ≠ X}) : E.betaM h hpt g k = E.betaM h hpt k g := by
  have h1 := E.trH_mu_mul_betaM h hpt (uK h) k g
  have h2 := E.trH_mu_mul_betaM_left h hpt (uK h) k g
  rw [E.mu_unit_left] at h1
  rw [E.mu_unit_right] at h2
  have hne : E.trH k.1 (E.gam h hpt g) ≠ 0 := E.trH_ne_zero_of_epi hpt k.2 _
  exact mul_left_cancel₀ hne (h1.trans h2.symm)

include h hpt in
/-- Izumi's orthogonality for the normalised characters: `∑_k χ_k(c)⁻¹ = N δ_{c,1}`. -/
theorem sum_inv_charN (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (c : {c : ι // c ≠ X}) :
    ∑ k : {c : ι // c ≠ X}, (E.trH k.1 (E.gamN h hpt c))⁻¹ =
      if c = uK h then (Fintype.card {c : ι // c ≠ X} : ℂ) else 0 := by
  have hN : (Fintype.card {c : ι // c ≠ X} : ℂ) ≠ 0 := by
    have : Nonempty {c : ι // c ≠ X} := ⟨uK h⟩
    exact_mod_cast Fintype.card_ne_zero
  have := AbstractIzumi.izumi_orth (E.mu_injective h hpt) (E.chi_mul h hpt)
    (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
    (E.character_identity h hpt) c (uK h)
  simp only [E.chi_unit h hpt, mul_one] at this
  rw [← Finset.mul_sum] at this
  have h2 : ∑ k : {c : ι // c ≠ X}, (E.trH k.1 (E.gamN h hpt c))⁻¹ =
      (Fintype.card {c : ι // c ≠ X} : ℂ) * (if c = uK h then 1 else 0) := by
    rw [← this, ← mul_assoc, mul_inv_cancel₀ hN, one_mul]
  rw [h2]
  split_ifs <;> simp

include h hpt in
/-- **`β` is non-degenerate** (irrational `d`): for `g ≠ 1` some `β(g, k) ≠ 1`. -/
theorem betaM_nondeg (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (g : {c : ι // c ≠ X})
    (hg : g ≠ uK h) : ∃ k, E.betaM h hpt g k ≠ 1 := by
  by_contra hall
  push Not at hall
  have hχ : ∀ k : {c : ι // c ≠ X}, E.trH k.1 (E.gamN h hpt g) = 1 := by
    intro k
    have := E.charN_mul_betaM h hpt g k
    rw [hall k, mul_one] at this
    exact this
  have hs := E.sum_inv_charN h hpt hirr g
  simp only [hχ, inv_one, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one,
    hg, ↓reduceIte] at hs
  have : Nonempty {c : ι // c ≠ X} := ⟨uK h⟩
  exact (Nat.cast_ne_zero.mpr Fintype.card_ne_zero) hs

end SphericalRealization

end AutoTQFT
