import AbsorptionCatFiber
import CoendSemisimple

/-!
# Symmetric absorption functors force a commutative coend algebra

Let `β_{A,B} : A ⊗ B ⟶ B ⊗ A` be any family of morphisms of the integral part `K` for which both
absorption fiber functors are symmetric:
`ω_L(β)(μ_L(a, b)) = μ_L(b, a)` and `ω_R(β)(μ_R(a, b)) = μ_R(b, a)`.
Then the coend algebra `𝒜 ⊆ End(X ⊗ X)` is commutative (`coend_comm_of_symm`).

Proof: for generators `Γ_A(u, f)`, `Γ_B(u', f')` the products in the two orders are
`Γ_{B ⊗ A}(U₁, F₁)` and `Γ_{A ⊗ B}(U₂, F₂)` (`coendOp_comp`); the right symmetry gives
`U₁ ≫ X ◁ β = U₂`, the left symmetry gives `β ▷ X ≫ F₂ = F₁` (tested against `ω_L(B ⊗ A)`, which
is spanned by the `μ_L(ψ, φ)`), and the coend relation `coendOp_dinat` identifies both products.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {X : ι}

/-- Morphisms out of an object with an `X`-frame are determined by precomposition with all
`θ : X ⟶ Y`. -/
theorem XFrame.ext_out {Y Z : E.C} (F : XFrame E X Y) {g g' : Y ⟶ Z}
    (hg : ∀ θ : E.S X ⟶ Y, θ ≫ g = θ ≫ g') : g = g' := by
  rw [← Category.id_comp g, ← Category.id_comp g', ← F.total, Preadditive.sum_comp,
    Preadditive.sum_comp]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Category.assoc, Category.assoc, hg]

variable [Fact (R.IsSubring (fun c => c ≠ X))] (h : R.IsRankOneExtension X)

/-- The simple object `S c`, `c ≠ X`, as an object of `K`. -/
def KS (c : ι) (hc : c ≠ X) : E.IntPart X := ⟨E.S c, E.supp_S (fun c => c ≠ X) hc⟩

omit [Fact (R.IsSubring fun c => c ≠ X)] in
theorem scalar_comp {A : E.C} (φ : E.S X ⟶ A ⊗ E.S X) (f : A ⊗ E.S X ⟶ E.S X) :
    φ ≫ f = E.scS X (φ ≫ f) • 𝟙 _ := (E.scS_smul_id X _).symm

/-- **The left swap identity** `β ▷ X ≫ α ≫ A ◁ f' ≫ f = α ≫ B ◁ f ≫ f'`. -/
theorem left_swap (β : ∀ A B : E.IntPart X, A ⊗ B ⟶ B ⊗ A)
    (hL : ∀ A B a b, (absL h).map (β A B) ((absL h).mu A B a b) = (absL h).mu B A b a)
    (A B : E.IntPart X) (f : A.obj ⊗ E.S X ⟶ E.S X) (f' : B.obj ⊗ E.S X ⟶ E.S X) :
    (β B A).hom ▷ E.S X ≫ (α_ A.obj B.obj (E.S X)).hom ≫ A.obj ◁ f' ≫ f =
      (α_ B.obj A.obj (E.S X)).hom ≫ B.obj ◁ f ≫ f' := by
  apply (frameLK h (B ⊗ A)).ext_out
  intro θ
  obtain ⟨t, rfl⟩ := (absMuEquiv B.obj (frameLK h A)).surjective θ
  induction t with
  | add x y hx hy =>
    rw [map_add, Preadditive.add_comp, Preadditive.add_comp, hx, hy]
  | tmul ψ φ =>
    rw [absMuEquiv_apply]
    have h1 : E.absMu X B.obj A.obj ψ φ ≫ (β B A).hom ▷ E.S X = E.absMu X A.obj B.obj φ ψ :=
      hL B A ψ φ
    rw [← Category.assoc, h1, absMu_apply, absMu_apply]
    simp only [Category.assoc, Iso.inv_hom_id_assoc]
    rw [← MonoidalCategory.whiskerLeft_comp_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
      scalar_comp ψ f', scalar_comp φ f]
    simp only [MonoidalLinear.whiskerLeft_smul, MonoidalCategory.whiskerLeft_id,
      Linear.smul_comp, Linear.comp_smul, Category.id_comp]
    rw [scalar_comp ψ f', scalar_comp φ f, smul_smul, smul_smul]
    simp [scS_id_X, mul_comm]

/-- **Commutation of two coend generators.** -/
theorem coendOp_comm_of_symm (β : ∀ A B : E.IntPart X, A ⊗ B ⟶ B ⊗ A)
    (hL : ∀ A B a b, (absL h).map (β A B) ((absL h).mu A B a b) = (absL h).mu B A b a)
    (hR : ∀ A B a b, (absR h).map (β A B) ((absR h).mu A B a b) = (absR h).mu B A b a)
    (A B : E.IntPart X) (u : E.S X ⟶ E.S X ⊗ A.obj) (f : A.obj ⊗ E.S X ⟶ E.S X)
    (u' : E.S X ⟶ E.S X ⊗ B.obj) (f' : B.obj ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A.obj u f ≫ E.coendOp X B.obj u' f' =
      E.coendOp X B.obj u' f' ≫ E.coendOp X A.obj u f := by
  rw [coendOp_comp, coendOp_comp]
  have h2 : absRMu B.obj A.obj u' u ≫ E.S X ◁ (β B A).hom = absRMu A.obj B.obj u u' :=
    hR B A u' u
  rw [absRMu_apply, absRMu_apply] at h2
  rw [← h2]
  rw [coendOp_dinat, left_swap h β hL A B f f']

/-- **Symmetric absorption functors give a commutative coend algebra.** -/
theorem coend_comm_of_symm (β : ∀ A B : E.IntPart X, A ⊗ B ⟶ B ⊗ A)
    (hL : ∀ A B a b, (absL h).map (β A B) ((absL h).mu A B a b) = (absL h).mu B A b a)
    (hR : ∀ A B a b, (absR h).map (β A B) ((absR h).mu A B a b) = (absR h).mu B A b a)
    (a b : E.coendSub X h) : a * b = b * a := by
  apply Subtype.ext
  change b.1 ≫ a.1 = a.1 ≫ b.1
  obtain ⟨a, ha⟩ := a
  obtain ⟨b, hb⟩ := b
  change a ∈ E.coendAlg X at ha
  change b ∈ E.coendAlg X at hb
  dsimp only
  induction ha using Submodule.span_induction with
  | mem x hx =>
    obtain ⟨c, hc, u, f, rfl⟩ := hx
    induction hb using Submodule.span_induction with
    | mem y hy =>
      obtain ⟨e, he, u', f', rfl⟩ := hy
      exact coendOp_comm_of_symm h β hL hR (KS e he) (KS c hc) u' f' u f
    | zero => simp
    | add y z _ _ hy hz => rw [Preadditive.add_comp, Preadditive.comp_add, hy, hz]
    | smul s y _ hy => rw [Linear.smul_comp, Linear.comp_smul, hy]
  | zero => simp
  | add x y _ _ hx hy => rw [Preadditive.add_comp, Preadditive.comp_add, hx, hy]
  | smul s x _ hx => rw [Linear.smul_comp, Linear.comp_smul, hx]

end SphericalRealization

end AutoTQFT
