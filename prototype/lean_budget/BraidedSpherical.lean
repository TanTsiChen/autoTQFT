import SphericalOfRankOne
import Mathlib.CategoryTheory.Monoidal.Braided.Basic

/-!
# Retaining braiding through rank-one sphericalization

The selected one-lift-per-simple subcategory of the concrete pivotalization
forgets fully faithfully to the original category. Its monoidal forgetful
functor therefore transports any braiding of the original category.
This does not assume the braided near-integral classification.
-/

noncomputable section
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory Finset

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- For a semisimple source, fullness on the chosen simple objects suffices. -/
theorem full_of_full_on_simples (E : FusionRealization R)
    {D : Type*} [Category D] [Preadditive D] (T : E.C ⥤ D) [T.Additive]
    (h : ∀ i j, Function.Surjective (T.map : (E.S i ⟶ E.S j) → _)) : T.Full := by
  classical
  constructor
  intro X Y f
  have hblocks : ∀ p : Σ i, Fin (E.dM X i), ∀ q : Σ j, Fin (E.dM Y j),
      ∃ g : E.S p.1 ⟶ E.S q.1,
        T.map g = T.map (E.dI X p) ≫ f ≫ T.map (E.dP Y q) :=
    fun p q => h p.1 q.1 _
  choose g hg using hblocks
  refine ⟨∑ p, ∑ q, E.dP X p ≫ g p q ≫ E.dI Y q, ?_⟩
  simp only [T.map_sum, T.map_comp, hg, Category.assoc]
  have hx : ∑ p, T.map (E.dP X p) ≫ T.map (E.dI X p) = 𝟙 (T.obj X) := by
    simpa only [T.map_sum, T.map_comp, T.map_id] using
      congrArg T.map (E.sum_dP_dI X)
  have hy : ∑ q, T.map (E.dP Y q) ≫ T.map (E.dI Y q) = 𝟙 (T.obj Y) := by
    simpa only [T.map_sum, T.map_comp, T.map_id] using
      congrArg T.map (E.sum_dP_dI Y)
  calc
    _ = (∑ p, T.map (E.dP X p) ≫ T.map (E.dI X p)) ≫ f ≫
        (∑ q, T.map (E.dP Y q) ≫ T.map (E.dI Y q)) := by
      simp only [Preadditive.sum_comp, Preadditive.comp_sum, Category.assoc]
      exact Finset.sum_comm
    _ = f := by rw [hx, hy]; simp

namespace PivCat

variable (E : FusionRealization R) (b : ι → Bool)

/-- Forget only the chosen lift of each original simple. -/
def chosenForget : (E.pivSph.Supp (fun p => p.2 = b p.1)).FullSubcategory ⥤ E.C where
  obj X := X.obj.V
  map f := hm f.hom

instance chosenForget_faithful : (chosenForget E b).Faithful where
  map_injective h := ObjectProperty.hom_ext _ (hom_ext h)

instance chosenForget_additive : (chosenForget E b).Additive where
  map_add := rfl

variable [hP : Fact (E.pivCatData.ring.IsSubring (fun p => p.2 = b p.1))]

instance chosenForget_full : (chosenForget E b).Full := by
  let Q := (SubSph.subSph E.pivSph (fun p => p.2 = b p.1)).toFusionRealization
  let T : Q.C ⥤ E.C := chosenForget E b
  let : T.Additive := ⟨rfl⟩
  change T.Full
  apply full_of_full_on_simples Q T
  rintro ⟨⟨i, β⟩, hi⟩ ⟨⟨j, γ⟩, hj⟩ f
  change β = b i at hi
  change γ = b j at hj
  subst β γ
  change E.S i ⟶ E.S j at f
  refine ⟨⟨homOfComm f ?_⟩, rfl⟩
  change g (S' E (i, b i)) ≫ f = f ≫ g (S' E (j, b j))
  rw [g_S', g_S']
  by_cases hij : i = j
  · subst j
    simp
  · rw [E.homS_eq_zero hij f]
    simp

instance chosenForget_monoidal : (chosenForget E b).Monoidal := by
  exact Functor.CoreMonoidal.toMonoidal
    { εIso := Iso.refl _
      μIso := fun _ _ => Iso.refl _
      μIso_hom_natural_left := fun f Z => by
        change (hm f.hom ▷ Z.obj.V) ≫ 𝟙 _ = 𝟙 _ ≫ (hm f.hom ▷ Z.obj.V)
        simp
      μIso_hom_natural_right := fun Z f => by
        change (Z.obj.V ◁ hm f.hom) ≫ 𝟙 _ = 𝟙 _ ≫ (Z.obj.V ◁ hm f.hom)
        simp
      associativity := fun X Y Z => by
        change (𝟙 (X.obj.V ⊗ Y.obj.V) ▷ Z.obj.V) ≫ 𝟙 _ ≫
          (α_ X.obj.V Y.obj.V Z.obj.V).hom =
          (α_ X.obj.V Y.obj.V Z.obj.V).hom ≫ (X.obj.V ◁ 𝟙 _) ≫ 𝟙 _
        simp
      left_unitality := fun X => by
        change (λ_ X.obj.V).hom = (𝟙 (𝟙_ E.C) ▷ X.obj.V) ≫ 𝟙 _ ≫ (λ_ X.obj.V).hom
        simp
      right_unitality := fun X => by
        change (ρ_ X.obj.V).hom = (X.obj.V ◁ 𝟙 (𝟙_ E.C)) ≫ 𝟙 _ ≫ (ρ_ X.obj.V).hom
        simp }

/-- The selected spherical subcategory inherits the original braiding through
its fully faithful monoidal forgetful functor. -/
@[instance_reducible]
def chosenBraiding [BraidedCategory E.C] :
    BraidedCategory (E.pivSph.Supp (fun p => p.2 = b p.1)).FullSubcategory :=
  BraidedCategory.ofFullyFaithful (chosenForget E b)

/-- This is the original braiding after forgetting, not merely an unrelated
braiding on a category with the same fusion ring. -/
theorem chosenForget_map_braiding [BraidedCategory E.C]
    (X Y : (E.pivSph.Supp (fun p => p.2 = b p.1)).FullSubcategory) :
    (chosenForget E b).map ((chosenBraiding E b).braiding X Y).hom =
      (β_ X.obj.V Y.obj.V).hom := by
  change (chosenForget E b).map ((chosenForget E b).preimage
    ((Functor.Monoidal.μIso (chosenForget E b) X Y).inv ≫
      (β_ X.obj.V Y.obj.V).hom ≫
      (Functor.Monoidal.μIso (chosenForget E b) Y X).hom)) = _
  rw [Functor.map_preimage]
  change 𝟙 _ ≫ (β_ X.obj.V Y.obj.V).hom ≫ 𝟙 _ = (β_ X.obj.V Y.obj.V).hom
  simp

end PivCat
end FusionRealization

/-- Rank-one sphericalization can retain braiding. No unitarity,
nondegeneracy, classification, or multiplicity-budget assumption is used. -/
theorem BraidedFusionRealization.exists_braided_spherical_of_rankOne
    {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}
    (E : BraidedFusionRealization R) (F : FPDim R)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hκ : 0 < R.rankOneKappa X) :
    ∃ S : SphericalRealization R, Nonempty (BraidedCategory S.C) := by
  classical
  obtain ⟨b, hP, hiso⟩ := E.toFusionRealization.pivData.exists_closed_lift F h hirr hκ
  change E.toFusionRealization.pivCatData.ring.IsSubring (fun p => p.2 = b p.1) at hP
  let : Fact (E.toFusionRealization.pivCatData.ring.IsSubring
      (fun p => p.2 = b p.1)) := ⟨hP⟩
  let S := SubSph.subSph E.toFusionRealization.pivSph (fun p => p.2 = b p.1)
  have hb : Nonempty (BraidedCategory S.C) :=
    ⟨FusionRealization.PivCat.chosenBraiding E.toFusionRealization b⟩
  have hex : ∃ T : SphericalRealization
      ((E.toFusionRealization.pivCatData.ring.sub hP).reindex (chosenLiftEquiv b).symm),
      Nonempty (BraidedCategory T.C) :=
    ⟨S.reindex (chosenLiftEquiv b).symm, hb⟩
  exact hiso.symm.reindex_eq ▸ hex

end AutoTQFT

#print axioms AutoTQFT.BraidedFusionRealization.exists_braided_spherical_of_rankOne
