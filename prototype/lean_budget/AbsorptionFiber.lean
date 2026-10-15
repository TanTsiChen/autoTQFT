import IzumiCategorical
import CentreVafa2
import DimNeZero

/-!
# The absorption fiber functor `ω(A) = Hom(X, A ⊗ X)`

Non-pointed route, item A.1 (`NONPOINTED_ROUTE.tex`, Lemma "fiber", formalization target 2).
Let `E` be a spherical realization of a rank-one extension `K ∪ {X}`.  For an object `A` put
`ω(A) = Hom(X, A ⊗ X)`.

* `absMu` : the tensorator `ω(A) ⊗ ω(B) → ω(A ⊗ B)`, `φ ⊗ ψ ↦ φ ≫ A ◁ ψ ≫ α⁻¹`; it is
  bilinear and natural (`absMu_natural`).
* `absMu_assoc`, `absMu_unit_left`, `absMu_unit_right` : the coherence (associativity and unit)
  axioms of a monoidal functor to vector spaces.
* `XFrame` : a dual-basis family `ψ_j : X → B`, `q_j : B → X` with `ψ_i ≫ q_j = δ_{ij}` and
  `∑ q_j ≫ ψ_j = 1`; `XFrame.finrank_eq` : `dim Hom(X, B) = #J`.
* `frameS` : `S c ⊗ X` has such a frame of size `d_c = N_{XX}^c` for `c ∈ K`; frames are closed
  under the tensorator (`XFrame.tensor`) and contain the unit (`XFrame.unit`).
* `absMuEquiv` : **strong monoidality**: the tensorator is a linear isomorphism
  `ω(A) ⊗ ω(B) ≃ ω(A ⊗ B)` whenever `B ⊗ X` has a frame (in particular on all of `K`).
* `finrank_omega_S` : `dim ω(c) = d_c`.
* `omega_faithful` : `ω` is faithful on objects with a frame.

Exactness is automatic: `ω` is a `ℂ`-linear functor between semisimple categories.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

attribute [local instance 2000] RightRigidCategory.rightDual

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) (X : ι)

/-! ### The tensorator -/

/-- The tensorator of the absorption functor, `ω(A) × ω(B) → ω(A ⊗ B)`. -/
def absMu (A B : E.C) :
    (E.S X ⟶ A ⊗ E.S X) →ₗ[ℂ] (E.S X ⟶ B ⊗ E.S X) →ₗ[ℂ] (E.S X ⟶ (A ⊗ B) ⊗ E.S X) :=
  LinearMap.mk₂ ℂ (fun φ ψ => φ ≫ A ◁ ψ ≫ (α_ A B (E.S X)).inv)
    (fun φ₁ φ₂ ψ => by simp) (fun z φ ψ => by simp)
    (fun φ ψ₁ ψ₂ => by simp) (fun z φ ψ => by simp)

theorem absMu_apply (A B : E.C) (φ : E.S X ⟶ A ⊗ E.S X) (ψ : E.S X ⟶ B ⊗ E.S X) :
    E.absMu X A B φ ψ = φ ≫ A ◁ ψ ≫ (α_ A B (E.S X)).inv := rfl

/-- Naturality of the tensorator. -/
theorem absMu_natural {A A' B B' : E.C} (f : A ⟶ A') (g : B ⟶ B')
    (φ : E.S X ⟶ A ⊗ E.S X) (ψ : E.S X ⟶ B ⊗ E.S X) :
    E.absMu X A' B' (φ ≫ f ▷ E.S X) (ψ ≫ g ▷ E.S X) =
      E.absMu X A B φ ψ ≫ (f ⊗ₘ g) ▷ E.S X := by
  simp only [absMu_apply, Category.assoc, MonoidalCategory.whiskerLeft_comp, MonoidalCategory.tensorHom_def,
    comp_whiskerRight]
  rw [← whisker_exchange_assoc]
  monoidal

/-- **Associativity coherence** of the tensorator. -/
theorem absMu_assoc (A B D : E.C) (φ : E.S X ⟶ A ⊗ E.S X) (ψ : E.S X ⟶ B ⊗ E.S X)
    (χ : E.S X ⟶ D ⊗ E.S X) :
    E.absMu X (A ⊗ B) D (E.absMu X A B φ ψ) χ ≫ (α_ A B D).hom ▷ E.S X =
      E.absMu X A (B ⊗ D) φ (E.absMu X B D ψ χ) := by
  simp only [absMu_apply, Category.assoc, MonoidalCategory.whiskerLeft_comp]
  rw [← associator_inv_naturality_right_assoc]
  monoidal

/-- **Left unit coherence**: the unit of `ω` is `λ⁻¹ ∈ ω(𝟙)`. -/
theorem absMu_unit_left (B : E.C) (ψ : E.S X ⟶ B ⊗ E.S X) :
    E.absMu X (𝟙_ E.C) B (λ_ (E.S X)).inv ψ ≫ (λ_ B).hom ▷ E.S X = ψ := by
  simp only [absMu_apply, Category.assoc]
  rw [← leftUnitor_inv_naturality_assoc]
  monoidal

/-- **Right unit coherence**. -/
theorem absMu_unit_right (A : E.C) (φ : E.S X ⟶ A ⊗ E.S X) :
    E.absMu X A (𝟙_ E.C) φ (λ_ (E.S X)).inv ≫ (ρ_ A).hom ▷ E.S X = φ := by
  simp only [absMu_apply, Category.assoc]
  monoidal

/-! ### Frames (dual bases of `X`-isotypic objects) -/

/-- A dual-basis family exhibiting `B` as a direct sum of copies of `X`. -/
structure XFrame (B : E.C) where
  J : Type
  [fin : Fintype J]
  [dec : DecidableEq J]
  ψ : J → (E.S X ⟶ B)
  q : J → (B ⟶ E.S X)
  orth : ∀ i j, ψ i ≫ q j = if i = j then 𝟙 _ else 0
  total : ∑ j, q j ≫ ψ j = 𝟙 B

attribute [instance] XFrame.fin XFrame.dec

variable {E X}

namespace XFrame

variable {B : E.C} (F : XFrame E X B)

/-- Expansion of a morphism `X ⟶ B` in a frame. -/
theorem expand (θ : E.S X ⟶ B) : θ = ∑ j, E.scS X (θ ≫ F.q j) • F.ψ j := by
  conv_lhs => rw [← Category.comp_id θ, ← F.total, Preadditive.comp_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [← Category.assoc]
  conv_lhs => rw [← E.scS_smul_id X (θ ≫ F.q j)]
  rw [Linear.smul_comp, Category.id_comp]

theorem scS_psi_q (i j : F.J) : E.scS X (F.ψ i ≫ F.q j) = if i = j then 1 else 0 := by
  rw [F.orth]
  split_ifs
  · exact (E.scS_eq_iff X _ _).2 (by simp)
  · simp

/-- Coordinates in a frame. -/
def equiv : (E.S X ⟶ B) ≃ₗ[ℂ] (F.J → ℂ) where
  toFun θ j := E.scS X (θ ≫ F.q j)
  invFun v := ∑ j, v j • F.ψ j
  map_add' θ θ' := by funext j; simp
  map_smul' z θ := by funext j; simp
  left_inv θ := (F.expand θ).symm
  right_inv v := by
    funext j
    simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, F.scS_psi_q,
      smul_eq_mul, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ite_true]

/-- `dim Hom(X, B) = #J`. -/
theorem finrank_eq : finrank ℂ (E.S X ⟶ B) = Fintype.card F.J := by
  rw [F.equiv.finrank_eq, Module.finrank_fintype_fun_eq_card]

end XFrame

variable (E X)

/-- The unit frame of `𝟙 ⊗ X`. -/
def XFrame.unit : XFrame E X (𝟙_ E.C ⊗ E.S X) where
  J := Unit
  ψ _ := (λ_ _).inv
  q _ := (λ_ _).hom
  orth _ _ := by simp
  total := by simp

variable {E X}

/-- **Frames are closed under the tensorator**: frames of `A ⊗ X` and `B ⊗ X` give a frame of
`(A ⊗ B) ⊗ X` indexed by the product. -/
def XFrame.tensor {A B : E.C} (FA : XFrame E X (A ⊗ E.S X)) (FB : XFrame E X (B ⊗ E.S X)) :
    XFrame E X ((A ⊗ B) ⊗ E.S X) where
  J := FA.J × FB.J
  ψ p := E.absMu X A B (FA.ψ p.1) (FB.ψ p.2)
  q p := (α_ A B (E.S X)).hom ≫ A ◁ FB.q p.2 ≫ FA.q p.1
  orth p p' := by
    obtain ⟨i, j⟩ := p
    obtain ⟨i', j'⟩ := p'
    simp only [absMu_apply, Category.assoc, Iso.inv_hom_id_assoc]
    rw [← MonoidalCategory.whiskerLeft_comp_assoc, FB.orth]
    by_cases hj : j = j'
    · subst hj
      simp only [ite_true, MonoidalCategory.whiskerLeft_id, Category.id_comp, FA.orth,
        Prod.mk.injEq, and_true]
    · simp [hj]
  total := by
    rw [Fintype.sum_prod_type_right]
    have : ∀ j : FB.J, ∑ i : FA.J, ((α_ A B (E.S X)).hom ≫ A ◁ FB.q j ≫ FA.q i) ≫
        E.absMu X A B (FA.ψ i) (FB.ψ j) =
        (α_ A B (E.S X)).hom ≫ A ◁ (FB.q j ≫ FB.ψ j) ≫ (α_ A B (E.S X)).inv := by
      intro j
      simp only [absMu_apply, Category.assoc]
      rw [← Preadditive.comp_sum, ← Preadditive.comp_sum]
      simp_rw [← Category.assoc (FA.q _)]
      rw [← Preadditive.sum_comp, FA.total, Category.id_comp, ← MonoidalCategory.whiskerLeft_comp_assoc]
    simp_rw [this]
    rw [← Preadditive.comp_sum, ← Preadditive.sum_comp, ← CategoryTheory.whiskerLeft_sum,
      FB.total]
    simp

/-! ### The frame of `c ⊗ X` for `c ∈ K` -/

variable (E X)

theorem famM_S_tensor_X_ne (h : R.IsRankOneExtension X) {c : ι} (hc : c ≠ X) {l : ι}
    (hl : l ≠ X) : E.famM (E.S c ⊗ E.S X) l = 0 := by
  rw [← E.finrank_S_fam, ← E.mult, h.absorb_left c hc l]
  simp [hl]

theorem famM_S_tensor_X (h : R.IsRankOneExtension X) {c : ι} (hc : c ≠ X) :
    E.famM (E.S c ⊗ E.S X) X = R.N X X c := by
  rw [← E.finrank_S_fam, ← E.mult, h.absorb_left c hc X]
  simp

/-- **The absorption frame of `c ⊗ X`** for `c ∈ K`, of size `d_c`. -/
def frameS (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) :
    XFrame E X (E.S c ⊗ E.S X) where
  J := Fin (E.famM (E.S c ⊗ E.S X) X)
  ψ j := E.fι _ ⟨X, j⟩
  q j := E.fp _ ⟨X, j⟩
  orth i j := by
    split_ifs with hij
    · subst hij; exact E.fι_fp _ _
    · exact E.fι_fp_ne _ (fun h' => hij (by cases h'; rfl))
  total := by
    rw [← E.f_total (E.S c ⊗ E.S X), Fintype.sum_sigma, Finset.sum_eq_single X]
    · intro l _ hl
      have : E.famM (E.S c ⊗ E.S X) l = 0 := E.famM_S_tensor_X_ne X h hc hl
      apply Finset.sum_eq_zero
      intro j
      exact absurd j.2 (by omega)
    · simp

theorem frameS_card (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) :
    Fintype.card (E.frameS X h c hc).J = R.N X X c := by
  show Fintype.card (Fin _) = _
  rw [Fintype.card_fin]
  exact E.famM_S_tensor_X X h hc

/-- **`dim ω(c) = d_c`.** -/
theorem finrank_omega_S (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) :
    finrank ℂ (E.S X ⟶ E.S c ⊗ E.S X) = R.N X X c := by
  rw [(E.frameS X h c hc).finrank_eq, E.frameS_card]

/-! ### Strong monoidality -/

variable {E X}

/-- The inverse of the tensorator, built from a frame of `B ⊗ X`. -/
def absMuInv (A : E.C) {B : E.C} (FB : XFrame E X (B ⊗ E.S X)) :
    (E.S X ⟶ (A ⊗ B) ⊗ E.S X) →ₗ[ℂ]
      TensorProduct ℂ (E.S X ⟶ A ⊗ E.S X) (E.S X ⟶ B ⊗ E.S X) :=
  ∑ j, (TensorProduct.mk ℂ _ _).flip (FB.ψ j) ∘ₗ
    Linear.rightComp ℂ (E.S X) ((α_ A B (E.S X)).hom ≫ A ◁ FB.q j)

theorem absMuInv_apply (A : E.C) {B : E.C} (FB : XFrame E X (B ⊗ E.S X))
    (θ : E.S X ⟶ (A ⊗ B) ⊗ E.S X) :
    absMuInv A FB θ = ∑ j, (θ ≫ (α_ A B (E.S X)).hom ≫ A ◁ FB.q j) ⊗ₜ FB.ψ j := by
  simp [absMuInv, LinearMap.sum_apply]

theorem scS_id_X : E.scS X (𝟙 (E.S X)) = 1 := (E.scS_eq_iff X _ _).2 (by simp)

/-- **Strong monoidality of the absorption functor**: whenever `B ⊗ X` has a frame (e.g. any
`B ∈ K`), the tensorator `ω(A) ⊗ ω(B) → ω(A ⊗ B)` is a linear isomorphism. -/
def absMuEquiv (A : E.C) {B : E.C} (FB : XFrame E X (B ⊗ E.S X)) :
    TensorProduct ℂ (E.S X ⟶ A ⊗ E.S X) (E.S X ⟶ B ⊗ E.S X) ≃ₗ[ℂ]
      (E.S X ⟶ (A ⊗ B) ⊗ E.S X) :=
  LinearEquiv.ofLinearMap (TensorProduct.lift (E.absMu X A B)) (absMuInv A FB)
    (by
      apply LinearMap.ext
      intro θ
      rw [LinearMap.comp_apply, absMuInv_apply, map_sum]
      simp only [TensorProduct.lift.tmul, absMu_apply, Category.assoc, LinearMap.id_coe, id_eq]
      rw [← Preadditive.comp_sum, ← Preadditive.comp_sum]
      simp_rw [← Category.assoc (A ◁ FB.q _), ← MonoidalCategory.whiskerLeft_comp]
      rw [← Preadditive.sum_comp, ← CategoryTheory.whiskerLeft_sum, FB.total]
      simp)
    (by
      apply TensorProduct.ext'
      intro φ ψ
      rw [LinearMap.comp_apply, TensorProduct.lift.tmul, absMuInv_apply]
      simp only [absMu_apply, Category.assoc, Iso.inv_hom_id_assoc, LinearMap.id_coe, id_eq]
      have hj : ∀ j, φ ≫ A ◁ ψ ≫ A ◁ FB.q j = E.scS X (ψ ≫ FB.q j) • φ := by
        intro j
        rw [← MonoidalCategory.whiskerLeft_comp, ← E.scS_smul_id X (ψ ≫ FB.q j)]
        simp [scS_id_X]
      simp_rw [hj, TensorProduct.smul_tmul, ← TensorProduct.tmul_sum]
      rw [← FB.expand ψ])

theorem absMuEquiv_apply (A : E.C) {B : E.C} (FB : XFrame E X (B ⊗ E.S X))
    (φ : E.S X ⟶ A ⊗ E.S X) (ψ : E.S X ⟶ B ⊗ E.S X) :
    absMuEquiv A FB (φ ⊗ₜ ψ) = E.absMu X A B φ ψ := rfl

/-! ### Faithfulness -/

variable (E X)

/-- `ptrR` of an identity is the dimension. -/
theorem ptrR_id (A : E.C) :
    ptrR (E.S X) (𝟙 (A ⊗ E.S X)) = E.dimS X • 𝟙 A := by
  have hcap : η_ (E.S X) (E.S X)ᘁ ≫ capR (E.S X) = E.dimS X • 𝟙 (𝟙_ E.C) := by
    rw [SphericalRealization.dimS, FusionRealization.smul_sc]
    show _ = trR (𝟙 _)
    rw [trR_eq_capR]
    simp
  simp only [ptrR, id_whiskerRight, Category.id_comp, Iso.inv_hom_id_assoc]
  rw [← MonoidalCategory.whiskerLeft_comp_assoc, hcap]
  simp

variable {E X}

/-- **Faithfulness of `ω`**: on an object `A` such that `A ⊗ X` has a frame, a morphism
`f : A ⟶ A'` with `ω(f) = 0` (i.e. `φ ≫ f ▷ X = 0` for all `φ ∈ ω(A)`) is zero. -/
theorem omega_faithful {A A' : E.C} (FA : XFrame E X (A ⊗ E.S X)) (f : A ⟶ A')
    (hf : ∀ φ : E.S X ⟶ A ⊗ E.S X, φ ≫ f ▷ E.S X = 0) : f = 0 := by
  have h1 : f ▷ E.S X = 0 := by
    rw [← Category.id_comp (f ▷ E.S X), ← FA.total, Preadditive.sum_comp]
    exact Finset.sum_eq_zero fun j _ => by rw [Category.assoc, hf, Limits.comp_zero]
  have h2 := ptrR_comp_left (E.S X) f (𝟙 (A' ⊗ E.S X))
  rw [Category.comp_id, h1, E.ptrR_id X, Linear.comp_smul, Category.comp_id] at h2
  have h3 : ptrR (E.S X) (0 : A ⊗ E.S X ⟶ A' ⊗ E.S X) = 0 := ptrR_zero _
  rw [h3] at h2
  exact (smul_eq_zero.mp h2.symm).resolve_left (E.dimS_ne_zero X)

end SphericalRealization

end AutoTQFT
