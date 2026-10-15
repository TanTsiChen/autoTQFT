import NearGroupPentagon

/-!
# The mixed matrices `F^{gρk}_ρ` and `F^{ρgρ}_x` agree: ROUTE_codex2 eq. (16)

For `g, k ∈ K` let `β(g, k) = F^{g ρ k}_ρ` be the (gauge-invariant) scalar by which the left
`g`-absorption and the right `k`-absorption of `ρ` fail to commute (`betaM`):
`(f_g⁻¹ ▷ k) ≫ α ≫ (g ◁ u_k) = β(g,k) · (u_k ≫ f_g⁻¹)`.

**Theorem** (`charN_mul_betaM`, eq. (16)). For every spherical realization of a near-group ring,
the normalised eigenvalue `χ_k(g)` of Izumi's conjugation `γ_g` on the line `Hom(k, ρ ⊗ ρ)`
(the `(ρ, g, ρ)` mixed matrix with group output `k`) is the inverse of `β(g, k)`:
`χ_k(g) · β(g, k) = 1`. Consequently (`charN_mul_right`) `χ` is a bicharacter: it is
multiplicative in the output channel as well, `χ_{xk}(g) = χ_x(g) χ_k(g)`.
No positivity is used.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- `β(g, k) = F^{gρk}_ρ`: the commutation scalar of left `g`- and right `k`-absorption. -/
def betaM (g k : {c : ι // c ≠ X}) : ℂ :=
  E.scS X ((E.rIso h hpt k).inv ≫ ((E.lIso h hpt g).inv ▷ E.S k.1) ≫
    (α_ (E.S g.1) ρ (E.S k.1)).hom ≫ (E.S g.1 ◁ (E.rIso h hpt k).hom) ≫ (E.lIso h hpt g).hom)

theorem mixed_relation (g k : {c : ι // c ≠ X}) :
    ((E.lIso h hpt g).inv ▷ E.S k.1) ≫ (α_ (E.S g.1) ρ (E.S k.1)).hom ≫
        (E.S g.1 ◁ (E.rIso h hpt k).hom) =
      E.betaM h hpt g k • ((E.rIso h hpt k).hom ≫ (E.lIso h hpt g).inv) := by
  set f := ((E.lIso h hpt g).inv ▷ E.S k.1) ≫ (α_ (E.S g.1) ρ (E.S k.1)).hom ≫
        (E.S g.1 ◁ (E.rIso h hpt k).hom)
  have hs := E.scS_smul_id X ((E.rIso h hpt k).inv ≫ f ≫ (E.lIso h hpt g).hom)
  calc f = (E.rIso h hpt k).hom ≫ ((E.rIso h hpt k).inv ≫ f ≫ (E.lIso h hpt g).hom) ≫
        (E.lIso h hpt g).inv := by simp
    _ = _ := by
      rw [← hs, Linear.smul_comp, Linear.comp_smul, Category.id_comp]
      simp only [f, betaM, Category.assoc]

/-- The structural identity behind eq. (16). -/
theorem theta_gam {Z : E.C} (g k : {c : ι // c ≠ X}) (t : Z ⟶ ρ ⊗ ρ) :
    ((t ≫ E.gam h hpt g) ▷ E.S k.1) ≫ (α_ ρ ρ (E.S k.1)).hom ≫ (ρ ◁ (E.rIso h hpt k).hom) =
      E.betaM h hpt g k • ((t ▷ E.S k.1) ≫ (α_ ρ ρ (E.S k.1)).hom ≫
        (ρ ◁ (E.rIso h hpt k).hom) ≫ E.gam h hpt g) := by
  have hA : ((t ≫ E.gam h hpt g) ▷ E.S k.1) ≫ (α_ ρ ρ (E.S k.1)).hom ≫
      (ρ ◁ (E.rIso h hpt k).hom) =
      (t ▷ E.S k.1) ≫ (α_ ρ ρ (E.S k.1)).hom ≫
        (ρ ◁ (((E.lIso h hpt g).inv ▷ E.S k.1) ≫ (α_ (E.S g.1) ρ (E.S k.1)).hom ≫
          (E.S g.1 ◁ (E.rIso h hpt k).hom))) ≫
        (α_ ρ (E.S g.1) ρ).inv ≫ ((E.rIso h hpt g).hom ▷ ρ) := by
    simp only [gam, comp_whiskerRight, Category.assoc]
    rw [associator_naturality_left_assoc, ← whisker_exchange]
    monoidal
  rw [hA, mixed_relation, MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul,
    Linear.comp_smul]
  congr 1
  simp only [gam, MonoidalCategory.whiskerLeft_comp, Category.assoc]

include hpt in
/-- On a line `Hom(S_i, ρ ⊗ ρ)`, the trace of `t ↦ t ≫ f` is the eigenvalue on any nonzero
vector. -/
theorem trH_eq_of_eigen {i : ι} (hi : i ≠ X) (v : E.S i ⟶ ρ ⊗ ρ) (hv : v ≠ 0)
    (f : ρ ⊗ ρ ⟶ ρ ⊗ ρ) (c : ℂ) (hvf : v ≫ f = c • v) : E.trH i f = c := by
  have h1 := eq_trace_smul_of_finrank_eq_one (E.finrank_line hpt hi)
    (Linear.rightComp ℂ (E.S i) f) v
  have h2 : (Linear.rightComp ℂ (E.S i) f) v = v ≫ f := rfl
  rw [h2, hvf] at h1
  exact (smul_left_injective ℂ hv h1).symm

include hpt in
theorem eigen_line {i : ι} (hi : i ≠ X) (v : E.S i ⟶ ρ ⊗ ρ) (f : ρ ⊗ ρ ⟶ ρ ⊗ ρ) :
    v ≫ f = E.trH i f • v :=
  eq_trace_smul_of_finrank_eq_one (E.finrank_line hpt hi) (Linear.rightComp ℂ (E.S i) f) v

/-- **Shift law** (the pentagon on `(ρ, g, ρ, k)` with group output): the unnormalised
eigenvalue of `γ_g` on `Hom(xk, ρ ⊗ ρ)` times `β(g, k)` is its eigenvalue on `Hom(x, ρ ⊗ ρ)`. -/
theorem trH_mu_mul_betaM (x k g : {c : ι // c ≠ X}) :
    E.trH (E.mu h hpt x k).1 (E.gam h hpt g) * E.betaM h hpt g k = E.trH x.1 (E.gam h hpt g) := by
  set B := E.stdBasis X hpt
  set Θ : E.S x.1 ⊗ E.S k.1 ⟶ ρ ⊗ ρ :=
    (B.s x ▷ E.S k.1) ≫ (α_ ρ ρ (E.S k.1)).hom ≫ (ρ ◁ (E.rIso h hpt k).hom) with hΘ
  set v := (E.pIso h hpt x k).inv ≫ Θ with hvdef
  have hv : v ≠ 0 := by
    intro h0
    have hr : v ≫ ((ρ ◁ (E.rIso h hpt k).inv) ≫ (α_ ρ ρ (E.S k.1)).inv ≫ (B.q x ▷ E.S k.1) ≫
        (E.pIso h hpt x k).hom) = 𝟙 _ := by
      simp only [hvdef, hΘ, Category.assoc, MonoidalCategory.whiskerLeft_hom_inv_assoc,
        Iso.hom_inv_id_assoc]
      rw [← comp_whiskerRight_assoc, B.sq, MonoidalCategory.id_whiskerRight, Category.id_comp,
        Iso.inv_hom_id]
    rw [h0, zero_comp] at hr
    exact E.id_S_ne_zero _ hr.symm
  have hx := E.eigen_line hpt x.2 (B.s x) (E.gam h hpt g)
  have hth := E.theta_gam h hpt g k (B.s x)
  rw [hx, MonoidalLinear.smul_whiskerRight, Linear.smul_comp] at hth
  have hmk := E.eigen_line hpt (E.mu h hpt x k).2 v (E.gam h hpt g)
  have hth' : E.trH x.1 (E.gam h hpt g) • Θ = E.betaM h hpt g k • (Θ ≫ E.gam h hpt g) := by
    rw [hΘ]; simpa only [Category.assoc] using hth
  have key : E.trH x.1 (E.gam h hpt g) • v =
      (E.betaM h hpt g k * E.trH (E.mu h hpt x k).1 (E.gam h hpt g)) • v := by
    calc E.trH x.1 (E.gam h hpt g) • v
        = (E.pIso h hpt x k).inv ≫ (E.trH x.1 (E.gam h hpt g) • Θ) := by
          rw [hvdef, Linear.comp_smul]
      _ = (E.pIso h hpt x k).inv ≫ (E.betaM h hpt g k • (Θ ≫ E.gam h hpt g)) := by rw [hth']
      _ = E.betaM h hpt g k • (v ≫ E.gam h hpt g) := by
          rw [Linear.comp_smul, hvdef]; simp only [hΘ, Category.assoc]
      _ = _ := by rw [hmk, smul_smul]
  rw [mul_comm]
  exact (smul_left_injective ℂ hv key).symm

/-- Izumi's normalised character `χ_k(g) = tr_{Hom(k, ρρ)} γ'_g` (the `(ρ, g, ρ)` mixed
matrix with group output `k`, normalised so that `χ_1 = 1`). -/
def charN (k g : {c : ι // c ≠ X}) : ℂ := E.trH k.1 (E.gamN h hpt g)

/-- **ROUTE_codex2 eq. (16)**: the `(ρ, g, ρ)` mixed matrix with group output `k` and the
`(g, ρ, k)` mixed matrix are inverse to each other: `χ_k(g) · β(g, k) = 1`. -/
theorem charN_mul_betaM (g k : {c : ι // c ≠ X}) :
    E.charN h hpt k g * E.betaM h hpt g k = 1 := by
  have := E.trH_mu_mul_betaM h hpt (uK h) k g
  rw [E.mu_unit_left] at this
  have hne := E.trH_unit_gam_ne_zero h hpt g
  simp only [charN, gamN, E.trH_smul]
  rw [mul_assoc, this]
  exact inv_mul_cancel₀ hne

theorem betaM_ne_zero (g k : {c : ι // c ≠ X}) : E.betaM h hpt g k ≠ 0 := fun h0 => by
  simpa [h0] using E.charN_mul_betaM h hpt g k

/-- **`χ` is a bicharacter**: multiplicative in the output channel,
`χ_{xk}(g) = χ_x(g) χ_k(g)` (multiplicativity in `g` is `chi_mul`). -/
theorem charN_mul_right (x k g : {c : ι // c ≠ X}) :
    E.charN h hpt (E.mu h hpt x k) g = E.charN h hpt x g * E.charN h hpt k g := by
  have h1 := E.trH_mu_mul_betaM h hpt x k g
  have h2 := E.charN_mul_betaM h hpt g k
  simp only [charN, gamN, E.trH_smul] at h2 ⊢
  rw [← h1]
  linear_combination (-((E.trH R.unit (E.gam h hpt g))⁻¹ *
    E.trH (E.mu h hpt x k).1 (E.gam h hpt g))) * h2

end SphericalRealization

end AutoTQFT
