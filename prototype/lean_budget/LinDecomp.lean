import DetBlock

/-!
# Hom spaces into decomposed objects

For a `ℂ`-linear category and a decomposition `T ≅ ⨁ₓ Tₓ` given by maps `pₓ : T ⟶ Tₓ`,
`qₓ : Tₓ ⟶ T`, the dimension of `Hom(A, T)` and the determinant of postcomposition with a
block-scalar endomorphism `∑ₓ λₓ pₓ qₓ`. Also the hexagon form of the monodromy of a tensor
product in a braided category.
-/

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

namespace LinDecomp

section Linear

variable {D : Type*} [Category D] [Preadditive D] [Linear ℂ D]

/-- Decomposition data of an object. -/
structure Dec (T : D) where
  J : Type
  [fin : Fintype J]
  [dec : DecidableEq J]
  obj : J → D
  p : ∀ x, T ⟶ obj x
  q : ∀ x, obj x ⟶ T
  qp : ∀ x, q x ≫ p x = 𝟙 _
  qp0 : ∀ x y, x ≠ y → q y ≫ p x = 0
  tot : ∑ x, p x ≫ q x = 𝟙 T

attribute [instance] Dec.fin Dec.dec

theorem finrank_dec {T : D} (d : Dec T) (A : D) [∀ x, FiniteDimensional ℂ (A ⟶ d.obj x)] :
    finrank ℂ (A ⟶ T) = ∑ x, finrank ℂ (A ⟶ d.obj x) :=
  DetBlock.finrank_eq_sum (fun x => Linear.rightComp ℂ A (d.p x))
    (fun x => Linear.rightComp ℂ A (d.q x))
    (fun x f => by simp [d.qp]) (fun x y h f => by simp [d.qp0 x y h])
    (fun f => by
      simp only [Linear.rightComp_apply, Category.assoc]
      rw [← Preadditive.comp_sum, d.tot, Category.comp_id])

theorem det_dec {T : D} (d : Dec T) (A : D) [∀ x, FiniteDimensional ℂ (A ⟶ d.obj x)]
    (lam : d.J → ℂ) (g : T ⟶ T) (hg : g = ∑ x, lam x • (d.p x ≫ d.q x)) :
    LinearMap.det (Linear.rightComp ℂ A g) = ∏ x, lam x ^ finrank ℂ (A ⟶ d.obj x) :=
  DetBlock.det_eq_prod (fun x => Linear.rightComp ℂ A (d.p x))
    (fun x => Linear.rightComp ℂ A (d.q x))
    (fun x f => by simp [d.qp]) (fun x y h f => by simp [d.qp0 x y h])
    (fun f => by
      simp only [Linear.rightComp_apply, Category.assoc]
      rw [← Preadditive.comp_sum, d.tot, Category.comp_id]) lam _
    (fun f => by
      simp only [Linear.rightComp_apply, hg, Preadditive.comp_sum, Linear.comp_smul,
        Category.assoc])

/-- Determinant of postcomposition is invariant under conjugation by an isomorphism. -/
theorem det_rightComp_conj {T T' : D} (A : D) (G : T ≅ T') (K : T' ⟶ T') :
    LinearMap.det (Linear.rightComp ℂ A (G.hom ≫ K ≫ G.inv)) =
      LinearMap.det (Linear.rightComp ℂ A K) := by
  let e : (A ⟶ T') ≃ₗ[ℂ] (A ⟶ T) :=
    { toFun f := f ≫ G.inv
      invFun f := f ≫ G.hom
      map_add' f g := by simp
      map_smul' c f := by simp
      left_inv f := by simp
      right_inv f := by simp }
  rw [← LinearMap.det_conj (Linear.rightComp ℂ A K) e]
  congr 1
  ext f
  simp [e]

theorem rightComp_comp {T T' T'' : D} (A : D) (g : T ⟶ T') (h : T' ⟶ T'') :
    Linear.rightComp ℂ A (g ≫ h) = Linear.rightComp ℂ A h ∘ₗ Linear.rightComp ℂ A g := by
  ext f
  simp

theorem rightComp_smul {T T' : D} (A : D) (c : ℂ) (g : T ⟶ T') :
    Linear.rightComp ℂ A (c • g) = c • Linear.rightComp ℂ A g := by
  ext f
  simp

end Linear

section Monoidal

variable {D : Type*} [Category D] [Preadditive D] [Linear ℂ D] [MonoidalCategory D]
  [MonoidalPreadditive D]

/-- Whiskering a decomposition on the right. -/
def Dec.whiskerRight {T : D} (d : Dec T) (C : D) : Dec (T ⊗ C) where
  J := d.J
  obj x := d.obj x ⊗ C
  p x := d.p x ▷ C
  q x := d.q x ▷ C
  qp x := by rw [← comp_whiskerRight, d.qp, id_whiskerRight]
  qp0 x y h := by rw [← comp_whiskerRight, d.qp0 x y h, MonoidalPreadditive.zero_whiskerRight]
  tot := by
    simp only [← comp_whiskerRight]
    rw [← sum_whiskerRight, d.tot, id_whiskerRight]

/-- Whiskering a decomposition on the left. -/
def Dec.whiskerLeft {T : D} (d : Dec T) (X : D) : Dec (X ⊗ T) where
  J := d.J
  obj x := X ⊗ d.obj x
  p x := X ◁ d.p x
  q x := X ◁ d.q x
  qp x := by rw [← MonoidalCategory.whiskerLeft_comp, d.qp, MonoidalCategory.whiskerLeft_id]
  qp0 x y h := by
    rw [← MonoidalCategory.whiskerLeft_comp, d.qp0 x y h, MonoidalPreadditive.whiskerLeft_zero]
  tot := by
    simp only [← MonoidalCategory.whiskerLeft_comp]
    rw [← whiskerLeft_sum, d.tot, MonoidalCategory.whiskerLeft_id]

theorem Dec.blocks_whiskerRight {T : D} (d : Dec T) (C : D) (lam : d.J → ℂ)
    [MonoidalLinear ℂ D] :
    (∑ x, lam x • (d.p x ≫ d.q x)) ▷ C =
      ∑ x, lam x • ((d.whiskerRight C).p x ≫ (d.whiskerRight C).q x) := by
  rw [sum_whiskerRight]
  simp [Dec.whiskerRight]

theorem Dec.blocks_whiskerLeft {T : D} (d : Dec T) (X : D) (lam : d.J → ℂ)
    [MonoidalLinear ℂ D] :
    X ◁ (∑ x, lam x • (d.p x ≫ d.q x)) =
      ∑ x, lam x • ((d.whiskerLeft X).p x ≫ (d.whiskerLeft X).q x) := by
  rw [whiskerLeft_sum]
  simp [Dec.whiskerLeft]

end Monoidal

section Braided

variable {D : Type*} [Category D] [MonoidalCategory D] [BraidedCategory D]

/-- The monodromy `c_{B,A} ∘ c_{A,B}`. -/
def mono (A B : D) : A ⊗ B ⟶ A ⊗ B := (β_ A B).hom ≫ (β_ B A).hom

/-- The reordering `(X ⊗ Y) ⊗ Z ≅ (X ⊗ Z) ⊗ Y`. -/
def reord (X Y Z : D) : (X ⊗ Y) ⊗ Z ≅ (X ⊗ Z) ⊗ Y :=
  α_ X Y Z ≪≫ whiskerLeftIso X (β_ Y Z) ≪≫ (α_ X Z Y).symm

/-- **Hexagon form of the monodromy of a tensor product.** -/
theorem mono_tensor_left (X Y Z : D) :
    mono (X ⊗ Y) Z = (reord X Y Z).hom ≫ (mono X Z ▷ Y ≫ (α_ X Z Y).hom ≫
      X ◁ mono Z Y ≫ (α_ X Z Y).inv) ≫ (reord X Y Z).inv := by
  simp only [mono, reord, BraidedCategory.braiding_tensor_left_hom, BraidedCategory.braiding_tensor_right_hom, Iso.trans_hom,
    Iso.trans_inv, whiskerLeftIso_hom, whiskerLeftIso_inv, Iso.symm_hom, Iso.symm_inv,
    comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
  simp only [← MonoidalCategory.whiskerLeft_comp_assoc, Iso.hom_inv_id,
    MonoidalCategory.whiskerLeft_id, Category.id_comp, Iso.hom_inv_id_assoc,
    Iso.inv_hom_id_assoc]

end Braided

end LinDecomp
