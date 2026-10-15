import IntegralRepEquiv
import CatFiber
import AbsorptionFiber

/-!
# The left and right absorption fiber functors on the integral part `K`

For a spherical realization `E` of a rank-one extension `X`, with integral part
`K = E.Supp (· ≠ X)`:

* `isoFrame` : every object `Y` with no simple summand other than `X` has an `X`-frame; in
  particular `A ⊗ X` and `X ⊗ A` for `A ∈ K` (`frameLK`, `frameRK`);
* `absL` : the left absorption functor `ω_L(A) = Hom(X, A ⊗ X)` is a fiber functor on `K`;
* `absR` : the right absorption functor `ω_R(A) = Hom(X, X ⊗ A)` with the tensorator
  `(a, b) ↦ b ≫ a ▷ B ≫ α` is a fiber functor on `K`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) (X : ι)

/-- An object whose only simple summand is `X` has an `X`-frame. -/
def isoFrame (Y : E.C) (hY : ∀ l, l ≠ X → finrank ℂ (E.S l ⟶ Y) = 0) : XFrame E X Y where
  J := Fin (E.famM Y X)
  ψ j := E.fι _ ⟨X, j⟩
  q j := E.fp _ ⟨X, j⟩
  orth i j := by
    split_ifs with hij
    · subst hij; exact E.fι_fp _ _
    · exact E.fι_fp_ne _ (fun h' => hij (by cases h'; rfl))
  total := by
    rw [← E.f_total Y, Fintype.sum_sigma, Finset.sum_eq_single X]
    · intro l _ hl
      have : E.famM Y l = 0 := by rw [← E.finrank_S_fam]; exact hY l hl
      apply Finset.sum_eq_zero
      intro j
      exact absurd j.2 (by omega)
    · simp

/-- The integral part `K`. -/
abbrev IntPart := (E.Supp (fun c => c ≠ X)).FullSubcategory

variable {E X}

theorem famM_X_eq_zero (A : E.IntPart X) : E.famM A.obj X = 0 := by
  rw [← E.finrank_S_fam]; exact A.property X (by simp)

theorem fst_ne_of_K (A : E.IntPart X) (p : Σ i, Fin (E.famM A.obj i)) : p.1 ≠ X := by
  have h0 : ∀ i, i = X → E.famM A.obj i = 0 := by rintro i rfl; exact famM_X_eq_zero A
  intro h
  have := p.2.2
  have := h0 _ h
  omega

theorem subsingleton_of_decomp {Y Z : E.C} (W : E.C → E.C)
    (hW : ∀ p : Σ i, Fin (E.famM Y i), Subsingleton (Z ⟶ W (E.S p.1)))
    (Wm : ∀ {A B : E.C}, (A ⟶ B) → (W A ⟶ W B))
    (Wid : Wm (𝟙 Y) = 𝟙 _) (Wcomp : ∀ {A B C : E.C} (f : A ⟶ B) (g : B ⟶ C),
      Wm (f ≫ g) = Wm f ≫ Wm g)
    (Wsum : ∀ (s : Finset (Σ i, Fin (E.famM Y i))) (f : (Σ i, Fin (E.famM Y i)) → (Y ⟶ Y)),
      Wm (∑ p ∈ s, f p) = ∑ p ∈ s, Wm (f p)) :
    Subsingleton (Z ⟶ W Y) := by
  constructor
  intro g g'
  have hexp : ∀ g : Z ⟶ W Y, g = ∑ p, (g ≫ Wm (E.fp Y p)) ≫ Wm (E.fι Y p) := by
    intro g
    conv_lhs => rw [← Category.comp_id g, ← Wid, ← E.f_total Y, Wsum, Preadditive.comp_sum]
    simp [Wcomp]
  rw [hexp g, hexp g']
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [Subsingleton.elim (g ≫ Wm (E.fp Y p)) (g' ≫ Wm (E.fp Y p))]

variable (h : R.IsRankOneExtension X)
include h

theorem finrank_S_tensor_X_K (A : E.IntPart X) (l : ι) (hl : l ≠ X) :
    finrank ℂ (E.S l ⟶ A.obj ⊗ E.S X) = 0 := by
  have : Subsingleton (E.S l ⟶ A.obj ⊗ E.S X) := by
    refine subsingleton_of_decomp (Y := A.obj) (fun B => B ⊗ E.S X) ?_ (fun f => f ▷ E.S X)
      (by simp) (fun f g => by simp) (fun s f => by simp [sum_whiskerRight])
    intro p
    rw [← finrank_zero_iff (R := ℂ), ← E.mult, h.absorb_left _ (fst_ne_of_K A p) l]
    simp [hl]
  exact finrank_zero_of_subsingleton

theorem finrank_S_X_tensor_K (A : E.IntPart X) (l : ι) (hl : l ≠ X) :
    finrank ℂ (E.S l ⟶ E.S X ⊗ A.obj) = 0 := by
  have : Subsingleton (E.S l ⟶ E.S X ⊗ A.obj) := by
    refine subsingleton_of_decomp (Y := A.obj) (fun B => E.S X ⊗ B) ?_ (fun f => E.S X ◁ f)
      (by simp) (fun f g => by simp) (fun s f => by simp [whiskerLeft_sum])
    intro p
    rw [← finrank_zero_iff (R := ℂ), ← E.mult, h.absorb_right _ (fst_ne_of_K A p) l]
    simp [hl]
  exact finrank_zero_of_subsingleton

/-- The frame of `A ⊗ X`, `A ∈ K`. -/
def frameLK (A : E.IntPart X) : XFrame E X (A.obj ⊗ E.S X) :=
  E.isoFrame X _ (finrank_S_tensor_X_K h A)

/-- The frame of `X ⊗ A`, `A ∈ K`. -/
def frameRK (A : E.IntPart X) : XFrame E X (E.S X ⊗ A.obj) :=
  E.isoFrame X _ (finrank_S_X_tensor_K h A)

omit h in
theorem finrank_hom_unit_tensor_X : finrank ℂ (E.S X ⟶ 𝟙_ E.C ⊗ E.S X) = 1 := by
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S X)) (λ_ (E.S X)).symm).finrank_eq]
  exact finrank_endomorphism_simple_eq_one ℂ _

omit h in
theorem finrank_hom_X_tensor_unit : finrank ℂ (E.S X ⟶ E.S X ⊗ 𝟙_ E.C) = 1 := by
  rw [← (Linear.homCongr ℂ (Iso.refl (E.S X)) (ρ_ (E.S X)).symm).finrank_eq]
  exact finrank_endomorphism_simple_eq_one ℂ _

omit h in
/-- The (swapped) tensorator of the right absorption functor. -/
def absRMu (A B : E.C) :
    (E.S X ⟶ E.S X ⊗ A) →ₗ[ℂ] (E.S X ⟶ E.S X ⊗ B) →ₗ[ℂ] (E.S X ⟶ E.S X ⊗ (A ⊗ B)) :=
  LinearMap.mk₂ ℂ (fun a b => b ≫ a ▷ B ≫ (α_ (E.S X) A B).hom)
    (fun _ _ _ => by simp) (fun _ _ _ => by simp)
    (fun _ _ _ => by simp) (fun _ _ _ => by simp)

omit h in
theorem absRMu_apply (A B : E.C) (a : E.S X ⟶ E.S X ⊗ A) (b : E.S X ⟶ E.S X ⊗ B) :
    absRMu A B a b = b ≫ a ▷ B ≫ (α_ (E.S X) A B).hom := rfl

omit h in
/-- Inverse of the right tensorator, from a frame of `X ⊗ A`. -/
def absRMuInv {A : E.C} (B : E.C) (FA : XFrame E X (E.S X ⊗ A)) :
    (E.S X ⟶ E.S X ⊗ (A ⊗ B)) →ₗ[ℂ]
      TensorProduct ℂ (E.S X ⟶ E.S X ⊗ A) (E.S X ⟶ E.S X ⊗ B) :=
  ∑ j, (TensorProduct.mk ℂ _ _ (FA.ψ j)) ∘ₗ
    Linear.rightComp ℂ (E.S X) ((α_ (E.S X) A B).inv ≫ FA.q j ▷ B)

omit h in
theorem absRMuInv_apply {A : E.C} (B : E.C) (FA : XFrame E X (E.S X ⊗ A))
    (θ : E.S X ⟶ E.S X ⊗ (A ⊗ B)) :
    absRMuInv B FA θ = ∑ j, FA.ψ j ⊗ₜ (θ ≫ (α_ (E.S X) A B).inv ≫ FA.q j ▷ B) := by
  simp [absRMuInv, LinearMap.sum_apply]

omit h in
theorem absRMu_comp_q {A B : E.C} (FA : XFrame E X (E.S X ⊗ A)) (a : E.S X ⟶ E.S X ⊗ A)
    (b : E.S X ⟶ E.S X ⊗ B) (j : FA.J) :
    b ≫ a ▷ B ≫ FA.q j ▷ B = E.scS X (a ≫ FA.q j) • b := by
  have hs := E.scS_smul_id X (a ≫ FA.q j)
  rw [← comp_whiskerRight]
  conv_lhs => rw [← hs]
  simp

omit h in
/-- **Strong monoidality of the right absorption functor.** -/
def absRMuEquiv {A : E.C} (B : E.C) (FA : XFrame E X (E.S X ⊗ A)) :
    TensorProduct ℂ (E.S X ⟶ E.S X ⊗ A) (E.S X ⟶ E.S X ⊗ B) ≃ₗ[ℂ]
      (E.S X ⟶ E.S X ⊗ (A ⊗ B)) :=
  LinearEquiv.ofLinearMap (TensorProduct.lift (absRMu A B)) (absRMuInv B FA)
    (by
      apply LinearMap.ext
      intro θ
      rw [LinearMap.comp_apply, absRMuInv_apply, map_sum]
      simp only [TensorProduct.lift.tmul, absRMu_apply, Category.assoc, LinearMap.id_coe, id_eq]
      rw [← Preadditive.comp_sum, ← Preadditive.comp_sum]
      simp_rw [← Category.assoc (FA.q _ ▷ B), ← comp_whiskerRight]
      rw [← Preadditive.sum_comp, ← sum_whiskerRight, FA.total]
      simp)
    (by
      apply TensorProduct.ext'
      intro a b
      rw [LinearMap.comp_apply, TensorProduct.lift.tmul, absRMuInv_apply]
      simp only [absRMu_apply, Category.assoc, Iso.hom_inv_id_assoc, LinearMap.id_coe, id_eq]
      simp_rw [absRMu_comp_q, ← TensorProduct.smul_tmul, ← TensorProduct.sum_tmul]
      rw [← FA.expand a])

omit h in
theorem absRMu_natural {A A' B B' : E.C} (f : A ⟶ A') (g : B ⟶ B') (a : E.S X ⟶ E.S X ⊗ A)
    (b : E.S X ⟶ E.S X ⊗ B) :
    absRMu A B a b ≫ E.S X ◁ (f ⊗ₘ g) = absRMu A' B' (a ≫ E.S X ◁ f) (b ≫ E.S X ◁ g) := by
  simp only [absRMu_apply, Category.assoc, comp_whiskerRight]
  rw [whisker_exchange_assoc, MonoidalCategory.tensorHom_def, MonoidalCategory.whiskerLeft_comp,
    ← associator_naturality_middle_assoc, ← associator_naturality_right, ← whisker_exchange_assoc]

omit h in
theorem absRMu_assoc (A B C : E.C) (a : E.S X ⟶ E.S X ⊗ A) (b : E.S X ⟶ E.S X ⊗ B)
    (c : E.S X ⟶ E.S X ⊗ C) :
    absRMu (A ⊗ B) C (absRMu A B a b) c ≫ E.S X ◁ (α_ A B C).hom =
      absRMu A (B ⊗ C) a (absRMu B C b c) := by
  simp only [absRMu_apply, Category.assoc, comp_whiskerRight]
  rw [← associator_naturality_left_assoc]
  monoidal

omit h in
theorem absRMu_unit_left (B : E.C) (b : E.S X ⟶ E.S X ⊗ B) :
    absRMu (𝟙_ E.C) B (ρ_ (E.S X)).inv b ≫ E.S X ◁ (λ_ B).hom = b := by
  simp only [absRMu_apply, Category.assoc]
  monoidal

omit h in
theorem absRMu_unit_right (A : E.C) (a : E.S X ⟶ E.S X ⊗ A) :
    absRMu A (𝟙_ E.C) a (ρ_ (E.S X)).inv ≫ E.S X ◁ (ρ_ A).hom = a := by
  simp only [absRMu_apply, Category.assoc]
  rw [← rightUnitor_inv_naturality_assoc]
  monoidal

variable [Fact (R.IsSubring (fun c => c ≠ X))]

/-- **The left absorption fiber functor** `ω_L(A) = Hom(X, A ⊗ X)` on `K`. -/
def absL : CatFiber (E.IntPart X) where
  T A := E.S X ⟶ A.obj ⊗ E.S X
  map f := Linear.rightComp ℂ (E.S X) (f.hom ▷ E.S X)
  map_id A a := by simp
  map_comp f g a := by simp
  map_add f g a := by show a ≫ (f.hom + g.hom) ▷ _ = _; simp
  map_smul c f a := by show a ≫ (c • f.hom) ▷ _ = _; simp
  mu A B := E.absMu X A.obj B.obj
  mu_natural f g a b := (E.absMu_natural X f.hom g.hom a b).symm
  mu_assoc U V W a b c := E.absMu_assoc X U.obj V.obj W.obj a b c
  e := (λ_ (E.S X)).inv
  unit_left V b := E.absMu_unit_left X V.obj b
  unit_right V a := E.absMu_unit_right X V.obj a
  bij A B := (absMuEquiv A.obj (frameLK h B)).bijective
  finrank_unit := finrank_hom_unit_tensor_X

theorem absL_map {A B : E.IntPart X} (f : A ⟶ B) (a : E.S X ⟶ A.obj ⊗ E.S X) :
    (absL h).map f a = a ≫ f.hom ▷ E.S X := rfl

theorem absL_mu (A B : E.IntPart X) (a : E.S X ⟶ A.obj ⊗ E.S X) (b : E.S X ⟶ B.obj ⊗ E.S X) :
    (absL h).mu A B a b = a ≫ A.obj ◁ b ≫ (α_ A.obj B.obj (E.S X)).inv := rfl

/-- **The right absorption fiber functor** `ω_R(A) = Hom(X, X ⊗ A)` on `K`, with tensorator
`(a, b) ↦ b ≫ a ▷ B ≫ α`. -/
def absR : CatFiber (E.IntPart X) where
  T A := E.S X ⟶ E.S X ⊗ A.obj
  map f := Linear.rightComp ℂ (E.S X) (E.S X ◁ f.hom)
  map_id A a := by simp
  map_comp f g a := by simp
  map_add f g a := by show a ≫ _ ◁ (f.hom + g.hom) = _; simp
  map_smul c f a := by show a ≫ _ ◁ (c • f.hom) = _; simp
  mu A B := absRMu A.obj B.obj
  mu_natural f g a b := absRMu_natural f.hom g.hom a b
  mu_assoc U V W a b c := absRMu_assoc U.obj V.obj W.obj a b c
  e := (ρ_ (E.S X)).inv
  unit_left V b := absRMu_unit_left V.obj b
  unit_right V a := absRMu_unit_right V.obj a
  bij A B := (absRMuEquiv B.obj (frameRK h A)).bijective
  finrank_unit := finrank_hom_X_tensor_unit

theorem absR_map {A B : E.IntPart X} (f : A ⟶ B) (a : E.S X ⟶ E.S X ⊗ A.obj) :
    (absR h).map f a = a ≫ E.S X ◁ f.hom := rfl

theorem absR_mu (A B : E.IntPart X) (a : E.S X ⟶ E.S X ⊗ A.obj) (b : E.S X ⟶ E.S X ⊗ B.obj) :
    (absR h).mu A B a b = b ≫ a ▷ B.obj ≫ (α_ (E.S X) A.obj B.obj).hom := rfl

end SphericalRealization

end AutoTQFT
