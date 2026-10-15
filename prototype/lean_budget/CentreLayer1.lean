import SphericalRealization
import Mathlib.CategoryTheory.Monoidal.Center
import CentreGlobalDim
import CentreAbelian
import CentreRigid
import CentreInduction
import CentreAdjoint
import CentreSemisimple

/-!
# Layer 1: the Drinfeld centre of a spherical fusion realization is fusion

Target layer 1 of the construction of `CentreData` / `CentreDataEven` (see `Gaps.lean`).
Mathlib's `CategoryTheory.Center C` provides the monoidal and braided structure and the
monoidal forgetful functor `Center.forget C`. This file asks for the rest of the fusion
structure on `Center E.C` for a spherical fusion realization `E`, the two-sided adjoint
induction functor `I` of the forgetful functor `F`, and the nonvanishing of the global
dimension (Etingof–Nikshych–Ostrik, Thm 2.3) used for semisimplicity of the centre.

Every `sorry` below is a target, including the data-valued instances. The instances are
pinned by the compatibility theorems after them: the forgetful functor is additive and
`ℂ`-linear (it is faithful, so this determines the preadditive and linear structure),
and the rigid structure is compatible with the forgetful functor.

References: Müger, *From subfactors to categories and topology II* (centre of a spherical
fusion category is fusion, `dim Z(C) = (dim C)²`); Etingof–Nikshych–Ostrik, *On fusion
categories*, Thm 2.3 and Prop. 5.4; Etingof–Gelaki–Nikshych–Ostrik, *Tensor categories*,
§7.13 (centre) and §9.2 (induction `I(V) = ⊕ᵢ Sᵢᘁ ⊗ V ⊗ Sᵢ`); Kitaev–Kong / Balsam–Kirillov
for the explicit induction.
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

universe u

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-! ### The global dimension -/

/-- **Etingof–Nikshych–Ostrik Thm 2.3** (spherical form): the global dimension
`∑ᵢ dimS(Sᵢ)²` of a spherical fusion category over `ℂ` is nonzero. -/
theorem globalDim_ne_zero : (∑ i, E.dimS i ^ 2) ≠ 0 :=
  E.globalDim_ne_zero'

/-! ### Linear and abelian structure of the centre -/

/-- The abelian structure; its preadditive structure is the one used below. -/
noncomputable instance centreAbelian : Abelian (Center E.C) := Center.abelian

instance centreBiproducts : HasFiniteBiproducts (Center E.C) := Abelian.hasFiniteBiproducts

noncomputable instance centreLinear : Linear ℂ (Center E.C) := Center.linear ℂ

noncomputable instance centreMonoidalPreadditive : MonoidalPreadditive (Center E.C) :=
  monoidalPreadditive_of_faithful (Center.forget E.C)

noncomputable instance centreMonoidalLinear : MonoidalLinear ℂ (Center E.C) :=
  MonoidalLinear.ofFaithful ℂ (Center.forget E.C)

noncomputable instance centreRigid : RigidCategory (Center E.C) := Center.rigid

/-- The forgetful functor is additive (this pins the preadditive structure of `centreAbelian`). -/
instance forget_additive : (Center.forget E.C).Additive :=
  Center.forget_additive'

/-- The forgetful functor is `ℂ`-linear (this pins `centreLinear`). -/
instance forget_linear : (Center.forget E.C).Linear ℂ :=
  Center.forget_linear' ℂ

/-- The rigid structure of the centre lies over the rigid structure of `C`. -/
theorem forget_rightDual (Z : Center E.C) :
    Nonempty ((Center.forget E.C).obj (Zᘁ) ≅ ((Center.forget E.C).obj Z)ᘁ) := by
  exact ⟨Iso.refl _⟩

/-! ### Finiteness and semisimplicity of the centre -/

theorem centre_hom_finiteDimensional (Y Z : Center E.C) : FiniteDimensional ℂ (Y ⟶ Z) :=
  FiniteDimensional.of_injective ((Center.forget E.C).mapLinearMap ℂ (X := Y) (Y := Z))
    (fun _ _ h => Center.Hom.ext h)

/-- The tensor unit of the centre is simple. -/
theorem centre_unit_simple : Simple (𝟙_ (Center E.C)) where
  mono_isIso_iff_nonzero {Y} f _ := by
    have hm : Mono f.f := Center.mono_f f
    have hs : Simple (𝟙_ E.C) := inferInstance
    rw [← isIso_iff_of_reflects_iso f (Center.forget E.C)]
    change IsIso f.f ↔ f ≠ 0
    refine (@Simple.mono_isIso_iff_nonzero _ _ _ (𝟙_ E.C) hs Y.1 f.f hm).trans ?_
    constructor
    · intro h h0
      exact h (by rw [h0]; rfl)
    · intro h h0
      exact h (Center.Hom.ext h0)

/-- **Semisimplicity**: every object of the centre is a finite biproduct of simples. -/
theorem centre_semisimple (Z : Center E.C) :
    ∃ (n : ℕ) (f : Fin n → Center E.C), (∀ k, Simple (f k)) ∧ Nonempty (Z ≅ ⨁ f) := by
  exact E.centre_semisimple' Z

/-- **Finiteness**: the centre has finitely many isomorphism classes of simple objects. -/
theorem centre_finite_simples :
    ∃ (n : ℕ) (S : Fin n → Center E.C), (∀ k, Simple (S k)) ∧
      (∀ k l, Nonempty (S k ≅ S l) → k = l) ∧
      ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ S k) := by
  exact E.centre_finite_simples'

/-! ### The induction functor -/

/-- The induction functor `I : C ⥤ Z(C)`. -/
noncomputable def induction : E.C ⥤ Center E.C := E.ind

/-- `I` is left adjoint to the forgetful functor `F`. -/
theorem induction_left_adjoint : Nonempty (E.induction ⊣ Center.forget E.C) := by
  exact ⟨E.adjIF⟩

/-- `I` is right adjoint to the forgetful functor `F`. -/
theorem induction_right_adjoint : Nonempty (Center.forget E.C ⊣ E.induction) := by
  exact ⟨E.adjFI⟩

/-- The underlying object of the induction: `F(I(V)) ≅ ⊕ᵢ Sᵢᘁ ⊗ V ⊗ Sᵢ`. -/
theorem forget_induction_obj (V : E.C) :
    Nonempty ((Center.forget E.C).obj (E.induction.obj V) ≅
      ⨁ fun i : ι => (E.S i)ᘁ ⊗ V ⊗ E.S i) := by
  exact E.Rb_iso V

end SphericalRealization

end AutoTQFT
