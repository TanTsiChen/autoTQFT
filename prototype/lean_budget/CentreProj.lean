import CentreSMatrix
import NSTrace

/-!
# The S-matrix against induced objects

`s(Z, I V) = dim C · Tr_V(f_V(Z))`, where `f_V(Z)` pulls the unit-isotypic part of `F Z`
across `V` with the half-braiding of `Z`, and the weighted sum `∑ᵢ dᵢ s(Z, I Sᵢ)` is
`(dim C)² · dim Hom(Z, 𝟙)`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module LinDecomp
open Center (rightDualObj)

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The unit-channel vectors `𝟙 ⟶ W`. -/
def fa (W : E.C) (m : Fin (E.famM W R.unit)) : 𝟙_ E.C ⟶ W := E.θ.inv ≫ E.fι W ⟨R.unit, m⟩

/-- The unit-channel covectors `W ⟶ 𝟙`. -/
def fb (W : E.C) (m : Fin (E.famM W R.unit)) : W ⟶ 𝟙_ E.C := E.fp W ⟨R.unit, m⟩ ≫ E.θ.hom

theorem uV_endπ (V U U' : E.C) [ExactPairing U U'] :
    E.uV V ≫ E.endπ U U' V =
      ∑ m, E.ι₀ V ≫ tri (E.fa U m) V (pmate U' (𝟙_ E.C) (E.fb U m)) := by
  rw [Omega_sum, Fintype.sum_sigma, Finset.sum_eq_single R.unit]
  · refine Finset.sum_congr rfl fun m _ => ?_
    rw [biproduct.ι_π_self_assoc, eV, Category.assoc, tri_comp]
    congr 2
    rw [fb, pmate_comp (Y' := (E.S R.unit)ᘁ)]
    rfl
  · intro i _ hi
    refine Finset.sum_eq_zero fun m _ => ?_
    rw [biproduct.ι_π_ne_assoc _ (Ne.symm hi), zero_comp, comp_zero]
  · simp

theorem bend_sum {A P V Y U' : E.C} (U : E.C) [ExactPairing U U'] {J : Type*} (s : Finset J)
    (g : J → (A ⟶ P ⊗ V ⊗ Y ⊗ U')) : bend U (∑ j ∈ s, g j) = ∑ j ∈ s, bend U (g j) := by
  simp only [bend, monoidalComp, sum_whiskerRight, Preadditive.sum_comp]

theorem endπ_unit_right (U U' V : E.C) [ExactPairing U U'] :
    E.endπ (U ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ U') V = E.endπ U U' V ≫ tri (ρ_ U).inv V (λ_ U').inv := by
  have h := E.endπ_dinat (U ⊗ 𝟙_ E.C) (𝟙_ E.C ⊗ U') U U' (ρ_ U).hom V
  rw [pmate_rightUnitor] at h
  rw [← Category.comp_id (E.endπ (U ⊗ 𝟙_ E.C) _ V), ← tri_id, ← Iso.hom_inv_id (ρ_ U),
    ← Category.comp_id (𝟙 (𝟙_ E.C ⊗ U')), ← tri_comp, reassoc_of% h, tri_comp]
  simp

theorem K_term (V U U' : E.C) [ExactPairing U U'] (a : 𝟙_ E.C ⟶ U) (b : U ⟶ 𝟙_ E.C) :
    bend U ((E.ι₀ V ≫ tri a V (pmate U' (𝟙_ E.C) b)) ≫ tri (ρ_ U).inv V (λ_ U').inv) ≫
      (α_ U (𝟙_ E.C) (V ⊗ 𝟙_ E.C)).hom ≫ U ◁ ((λ_ (V ⊗ 𝟙_ E.C)).hom ≫ (ρ_ V).hom) =
    V ◁ b ≫ (ρ_ V).hom ≫ (λ_ V).inv ≫ a ▷ V := by
  have hp : pmate U' (𝟙_ E.C) b ▷ U ≫ ε_ U U' = 𝟙_ E.C ◁ b ≫ (ρ_ (𝟙_ E.C)).hom := by
    rw [pmate_ev]; rfl
  calc _ = 𝟙 _ ⊗≫ a ▷ (V ⊗ U) ⊗≫ U ◁ V ◁ (pmate U' (𝟙_ E.C) b ▷ U ≫ ε_ U U') ⊗≫ 𝟙 _ := by
        simp only [bend, tri_eq, ι₀]; monoidal
    _ = 𝟙 _ ⊗≫ a ▷ (V ⊗ U) ⊗≫ U ◁ V ◁ (𝟙_ E.C ◁ b ≫ (ρ_ (𝟙_ E.C)).hom) ⊗≫ 𝟙 _ := by rw [hp]
    _ = 𝟙 _ ⊗≫ (a ▷ (V ⊗ U) ≫ U ◁ (V ◁ b)) ⊗≫ 𝟙 _ := by monoidal
    _ = 𝟙 _ ⊗≫ (𝟙_ E.C ◁ (V ◁ b) ≫ a ▷ (V ⊗ 𝟙_ E.C)) ⊗≫ 𝟙 _ := by rw [whisker_exchange]
    _ = _ := by monoidal

/-- The component of the half-braiding of `I V` between the unit summands. -/
theorem K_formula (V U : E.C) :
    E.uV V ▷ U ≫ E.bV V U ≫ U ◁ E.cV V =
      ∑ m, V ◁ E.fb U m ≫ (ρ_ V).hom ≫ (λ_ V).inv ≫ E.fa U m ▷ V := by
  have h1 : E.uV V ▷ U ≫ E.bV V U ≫ U ◁ E.cV V =
      (E.uV V ▷ U ≫ (E.bV V U ≫ U ◁ E.endπ (𝟙_ E.C) (𝟙_ E.C) V)) ≫
        U ◁ ((λ_ (V ⊗ 𝟙_ E.C)).hom ≫ (ρ_ V).hom) := by
    simp only [cV, MonoidalCategory.whiskerLeft_comp, Category.assoc]
  rw [h1, E.bV_endπ V U (Uᘁ : E.C), ψ, ← Category.assoc, bend_whisker, endπ_unit_right,
    ← Category.assoc, uV_endπ, Preadditive.sum_comp, bend_sum, Preadditive.sum_comp,
    Preadditive.sum_comp]
  refine Finset.sum_congr rfl fun m _ => ?_
  rw [Category.assoc]
  exact E.K_term V U (Uᘁ : E.C) _ _

/-- Pulling the unit-isotypic part of `Z` across `V` with the half-braiding. -/
def fV (X : E.C) (h : HalfBraiding X) (V : E.C) : V ⟶ V :=
  ∑ m, (λ_ V).inv ≫ E.fa X m ▷ V ≫ (h.β V).hom ≫ V ◁ E.fb X m ≫ (ρ_ V).hom

theorem trR_fV_term (X : E.C) (h : HalfBraiding X) (V : E.C) (m : Fin (E.famM X R.unit)) :
    trR (V ◁ E.fb X m ≫ (ρ_ V).hom ≫ (λ_ V).inv ≫ E.fa X m ▷ V ≫ (h.β V).hom) =
      trR ((λ_ V).inv ≫ E.fa X m ▷ V ≫ (h.β V).hom ≫ V ◁ E.fb X m ≫ (ρ_ V).hom) := by
  rw [trR_comp, Category.assoc, Category.assoc, Category.assoc, trR_comp]
  simp only [Category.assoc]

theorem sE_ind_aux (X : E.C) (h : HalfBraiding X) (V : E.C) (G : E.Rb V ⊗ X ⟶ E.Rb V ⊗ X)
    (hG : G = E.bV V X ≫ (h.β (E.Rb V)).hom) :
    trR (E.uV V ≫ ptrR X G ≫ E.cV V) = trR (E.fV X h V) := by
  rw [← ptrR_comp_right, ← ptrR_comp_left, ← trR_ptrR]
  have key : E.uV V ▷ X ≫ G ≫ E.cV V ▷ X =
      (∑ m, V ◁ E.fb X m ≫ (ρ_ V).hom ≫ (λ_ V).inv ≫ E.fa X m ▷ V) ≫ (h.β V).hom := by
    rw [hG, Category.assoc, ← h.naturality, ← K_formula]
    simp only [Category.assoc]
  rw [key, Preadditive.sum_comp, trR_sum, fV, trR_sum]
  refine Finset.sum_congr rfl fun m _ => ?_
  rw [← E.trR_fV_term X h V m]
  simp only [Category.assoc]

/-- **The S-matrix against an induced object.** -/
theorem sE_ind (Z : Center E.C) (V : E.C) :
    E.sE Z (E.ind.obj V) = (∑ i, E.dimS i ^ 2) * E.sc (trR (E.fV Z.1 Z.2 V)) := by
  have hφ := E.trace_ind_endo V (ptrC Z (mono (E.ind.obj V) Z))
  rw [ptrC_f, mono_f] at hφ
  rw [sE_symm, sE, trR_ptrR]
  refine hφ.trans ?_
  congr 2
  exact E.sE_ind_aux Z.1 Z.2 V _ rfl

theorem term_calc (X : E.C) (h : HalfBraiding X) (hU : HalfBraiding (𝟙_ E.C))
    (hUe : ∀ U, (hU.β U).hom = (λ_ U).hom ≫ (ρ_ U).inv) (k : ι)
    (a : 𝟙_ E.C ⟶ X) (b : X ⟶ 𝟙_ E.C) :
    a ≫ ((ρ_ X).inv ≫ X ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫
      (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom) ≫ (E.S k ◁ b ▷ (E.S k)ᘁ) ≫
      (tri (piv (E.S k)).hom (𝟙_ E.C) (𝟙 _) ≫
        (E.Xk' k ◁ (hU.β (E.Xk k)).hom ⊗≫
          ε_ (E.Xk k) (E.Xk' k) ▷ 𝟙_ E.C ⊗≫ 𝟙 (𝟙_ E.C))) =
    trR ((λ_ (E.S k)).inv ≫ a ▷ E.S k ≫ (h.β (E.S k)).hom ≫ E.S k ◁ b ≫ (ρ_ (E.S k)).hom) := by
  rw [hUe]
  have hfa : a ≫ (ρ_ X).inv ≫ X ◁ η_ (E.S k) (E.S k)ᘁ =
      η_ (E.S k) (E.S k)ᘁ ≫ (λ_ _).inv ≫ a ▷ (E.S k ⊗ (E.S k)ᘁ) := by
    rw [rightUnitor_inv_naturality_assoc, ← whisker_exchange, ← unitors_inv_equal,
      ← leftUnitor_inv_naturality_assoc]
  calc _ = (a ≫ (ρ_ X).inv ≫ X ◁ η_ (E.S k) (E.S k)ᘁ) ≫ (α_ _ _ _).inv ≫
      (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom ≫ (E.S k ◁ b ▷ (E.S k)ᘁ) ≫
      (tri (piv (E.S k)).hom (𝟙_ E.C) (𝟙 _) ≫
        (E.Xk' k ◁ ((λ_ (E.Xk k)).hom ≫ (ρ_ (E.Xk k)).inv) ⊗≫
          ε_ (E.Xk k) (E.Xk' k) ▷ 𝟙_ E.C ⊗≫ 𝟙 (𝟙_ E.C))) := by simp only [Category.assoc]
    _ = _ := by
      rw [hfa]
      simp only [trR, tri_eq]
      monoidal

theorem exists_gU : ∃ g : E.ind.obj (𝟙_ E.C) ⟶ 𝟙_ (Center E.C), E.uV (𝟙_ E.C) ≫ g.f = 𝟙 _ :=
  E.PhiL_surjective (𝟙_ E.C) (𝟙_ (Center E.C)) (𝟙 _)

/-- A retraction `I 𝟙 ⟶ 𝟙` in the centre of the unit inclusion. -/
def gU : E.ind.obj (𝟙_ E.C) ⟶ 𝟙_ (Center E.C) := E.exists_gU.choose

theorem uV_gU : E.uV (𝟙_ E.C) ≫ E.gU.f = 𝟙 _ := E.exists_gU.choose_spec

/-- The underlying morphism of `gU`. -/
def gUf : E.Rb (𝟙_ E.C) ⟶ 𝟙_ E.C := E.gU.f

theorem uV_gUf : E.uV (𝟙_ E.C) ≫ E.gUf = 𝟙 _ := E.uV_gU

theorem gUf_comm (X : E.C) :
    E.gUf ▷ X ≫ ((λ_ X).hom ≫ (ρ_ X).inv) = E.bV (𝟙_ E.C) X ≫ X ◁ E.gUf := E.gU.comm X

theorem inc_comp_counit (Q : E.C) (h : HalfBraiding Q) (f : E.Rb Q ⟶ Q)
    (hc : ∀ X : E.C, f ▷ X ≫ (h.β X).hom = E.bV Q X ≫ X ◁ f) (hf : E.uV Q ≫ f = 𝟙 _) (k : ι) :
    E.inc Q k ≫ f = E.dimS k • (tri (piv (E.S k)).hom Q (𝟙 _) ≫
      (E.Xk' k ◁ (h.β (E.Xk k)).hom ⊗≫ ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q)) := by
  rw [inc_factor, Category.assoc, E.jX_comp' h f hc, hf, inv_J, Linear.smul_comp,
    id_whiskerRight, Category.id_comp, inv_β0]

/-- The covectors `W ⟶ 𝟙` are spanned by the unit-channel projections. -/
theorem coframe_complete (W : E.C) (y : W ⟶ 𝟙_ E.C) :
    ∑ m, E.sc (E.fa W m ≫ y) • E.fb W m = y := by
  have hy : y = ∑ q, E.fp W q ≫ E.fι W q ≫ y := by
    calc y = 𝟙 W ≫ y := (Category.id_comp y).symm
      _ = _ := by rw [← E.f_total W, Preadditive.sum_comp]; simp only [Category.assoc]
  conv_rhs => rw [hy]
  rw [Fintype.sum_sigma, Finset.sum_eq_single R.unit]
  · refine Finset.sum_congr rfl fun m _ => ?_
    have e : E.fp W ⟨R.unit, m⟩ ≫ E.fι W ⟨R.unit, m⟩ ≫ y =
        E.fp W ⟨R.unit, m⟩ ≫ E.θ.hom ≫ (E.fa W m ≫ y) := by simp [fa]
    rw [e]
    conv_rhs => rw [← E.smul_sc (E.fa W m ≫ y)]
    rw [Linear.comp_smul, Linear.comp_smul, Category.comp_id, fb]
  · intro i _ hi
    refine Finset.sum_eq_zero fun m _ => ?_
    have h0 := E.hom_S_eq_zero hi (E.fι W ⟨i, m⟩ ≫ y ≫ E.θ.inv)
    have : E.fι W ⟨i, m⟩ ≫ y = (E.fι W ⟨i, m⟩ ≫ y ≫ E.θ.inv) ≫ E.θ.hom := by simp
    rw [this, h0]
    simp
  · simp

/-- The functional `y ↦ sc (a ≫ y)`. -/
def scR {X : E.C} (a : 𝟙_ E.C ⟶ X) : (X ⟶ 𝟙_ E.C) →ₗ[ℂ] ℂ where
  toFun y := E.sc (a ≫ y)
  map_add' x y := by simp [Preadditive.comp_add]
  map_smul' c x := by simp [Linear.comp_smul]

theorem Rbmap_add {V V' : E.C} (h h' : V ⟶ V') : E.Rbmap (h + h') = E.Rbmap h + E.Rbmap h' := by
  apply biproduct.hom_ext; intro i
  simp [Rbmap, Preadditive.add_comp, MonoidalPreadditive.whiskerLeft_add,
    MonoidalPreadditive.add_whiskerRight]

theorem Rbmap_smul {V V' : E.C} (c : ℂ) (h : V ⟶ V') : E.Rbmap (c • h) = c • E.Rbmap h := by
  apply biproduct.hom_ext; intro i
  simp [Rbmap]

/-- The averaging projection of `Hom(F Z, 𝟙)` onto the morphisms of the centre. -/
def avg (Z : Center E.C) : (Z.1 ⟶ 𝟙_ E.C) →ₗ[ℂ] (Z.1 ⟶ 𝟙_ E.C) where
  toFun b := (∑ i, E.dimS i ^ 2)⁻¹ • (E.unitF Z ≫ E.Rbmap b ≫ E.gUf)
  map_add' b b' := by
    simp only [Rbmap_add, Preadditive.add_comp, Preadditive.comp_add, smul_add]
  map_smul' c b := by
    simp only [Rbmap_smul, Linear.smul_comp, Linear.comp_smul, RingHom.id_apply, smul_comm c]

/-- The morphisms of the centre `Z ⟶ 𝟙` as a subspace of `Hom(F Z, 𝟙)`. -/
def forgetL (Z : Center E.C) : (Z ⟶ 𝟙_ (Center E.C)) →ₗ[ℂ] (Z.1 ⟶ 𝟙_ E.C) :=
  (Center.forget E.C).mapLinearMap ℂ (X := Z) (Y := 𝟙_ (Center E.C))

theorem forgetL_apply (Z : Center E.C) (c : Z ⟶ 𝟙_ (Center E.C)) : E.forgetL Z c = c.f := rfl

/-- The unit of `F ⊣ I` at the unit object, with its underlying type. -/
def unitF1 : 𝟙_ E.C ⟶ E.Rb (𝟙_ E.C) := E.unitF (𝟙_ (Center E.C))

theorem avg_fix (X : E.C) (h : HalfBraiding X) (c : X ⟶ 𝟙_ E.C)
    (hc : ∀ U, c ▷ U ≫ ((λ_ U).hom ≫ (ρ_ U).inv) = (h.β U).hom ≫ U ◁ c) :
    (∑ i, E.dimS i ^ 2)⁻¹ • (E.unitF ⟨X, h⟩ ≫ E.Rbmap c ≫ E.gUf) = c := by
  have h1 := E.unitF_nat (Z := ⟨X, h⟩) (Z' := 𝟙_ (Center E.C)) ⟨c, hc⟩
  have h2 : E.unitF1 ≫ E.gUf = (∑ k, E.dimS k ^ 2) • 𝟙 (𝟙_ E.C) :=
    E.unitF_counit (𝟙_ (Center E.C)) E.gU E.uV_gU
  change c ≫ E.unitF1 = E.unitF ⟨X, h⟩ ≫ E.Rbmap c at h1
  rw [← Category.assoc, ← h1, Category.assoc, h2, Linear.comp_smul, Category.comp_id,
    smul_smul, inv_mul_cancel₀ E.globalDim_ne_zero', one_smul]

theorem avg_isProj (Z : Center E.C) :
    LinearMap.IsProj (LinearMap.range (E.forgetL Z)) (E.avg Z) := by
  constructor
  · intro b
    refine ⟨(∑ i, E.dimS i ^ 2)⁻¹ • (E.unitZ Z ≫ E.ind.map b ≫ E.gU), ?_⟩
    rw [forgetL_apply, centre_smul_f]
    rfl
  · rintro _ ⟨c, rfl⟩
    rw [forgetL_apply]
    exact E.avg_fix Z.1 Z.2 c.f c.comm

theorem trace_avg (Z : Center E.C) :
    LinearMap.trace ℂ _ (E.avg Z) = (finrank ℂ (Z ⟶ 𝟙_ (Center E.C)) : ℂ) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  have hfd : FiniteDimensional ℂ (Z.1 ⟶ 𝟙_ E.C) := inferInstance
  rw [(E.avg_isProj Z).trace, LinearMap.finrank_range_of_inj]
  intro c c' h
  exact Center.Hom.ext h

theorem avg_term (X : E.C) (h : HalfBraiding X) (a : 𝟙_ E.C ⟶ X) (b : X ⟶ 𝟙_ E.C) :
    a ≫ E.unitF ⟨X, h⟩ ≫ E.Rbmap b ≫ E.gUf = ∑ k, E.dimS k •
      trR ((λ_ (E.S k)).inv ≫ a ▷ E.S k ≫ (h.β (E.S k)).hom ≫ E.S k ◁ b ≫ (ρ_ (E.S k)).hom) := by
  have e1 : E.Rbmap b ≫ E.gUf =
      ∑ k, E.pr X k ≫ (E.S k ◁ b ▷ (E.S k)ᘁ) ≫ E.inc (𝟙_ E.C) k ≫ E.gUf := by
    calc E.Rbmap b ≫ E.gUf = E.Rbmap b ≫ (∑ k, E.pr (𝟙_ E.C) k ≫ E.inc (𝟙_ E.C) k) ≫ E.gUf := by
          rw [biproduct.total, Category.id_comp]
      _ = _ := by
          rw [Preadditive.sum_comp, Preadditive.comp_sum]
          refine Finset.sum_congr rfl fun k _ => ?_
          rw [Category.assoc, ← Category.assoc, Rbmap_pr]
          simp only [Category.assoc]
  have e2 : ∀ k (r : E.S k ⊗ X ⊗ (E.S k)ᘁ ⟶ 𝟙_ E.C),
      E.unitF ⟨X, h⟩ ≫ E.pr X k ≫ r = E.φu ⟨X, h⟩ (E.S k) (E.S k)ᘁ ≫ r := by
    intro k r
    rw [← E.endπ_S k X, ← Category.assoc]
    exact congrArg (· ≫ r) (E.unitF_endπ _ _ _)
  rw [e1, Preadditive.comp_sum, Preadditive.comp_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [e2,
    E.inc_comp_counit (𝟙_ E.C) (𝟙_ (Center E.C)).2 E.gUf (fun U => E.gUf_comm U) E.uV_gUf k,
    Linear.comp_smul, Linear.comp_smul, Linear.comp_smul]
  congr 1
  exact E.term_calc X h (𝟙_ (Center E.C)).2 (fun U => rfl) k a b

theorem trace_avg_frame' (X : E.C) (h : HalfBraiding X) :
    LinearMap.trace ℂ _ (E.avg ⟨X, h⟩) =
      (∑ i, E.dimS i ^ 2)⁻¹ * ∑ k, E.dimS k * E.sc (trR (E.fV X h (E.S k))) := by
  rw [trace_eq_sum_frame (fun m => E.fb X m) (fun m => E.scR (E.fa X m))
    (fun y => E.coframe_complete X y)]
  change ∑ m, E.sc (E.fa X m ≫ ((∑ i, E.dimS i ^ 2)⁻¹ •
    (E.unitF ⟨X, h⟩ ≫ E.Rbmap (E.fb X m) ≫ E.gUf))) = _
  simp only [Linear.comp_smul, E.sc_smul, avg_term, E.sc_sum, ← Finset.mul_sum]
  congr 1
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [fV, trR_sum, E.sc_sum, Finset.mul_sum]

/-- **The projection formula**: `∑ᵢ dᵢ s(Z, I Sᵢ) = (dim C)² · dim Hom(Z, 𝟙)`. -/
theorem sum_sE_ind (Z : Center E.C) :
    ∑ i, E.dimS i * E.sE Z (E.ind.obj (E.S i)) =
      (∑ i, E.dimS i ^ 2) ^ 2 * (finrank ℂ (Z ⟶ 𝟙_ (Center E.C)) : ℂ) := by
  have h1 := E.trace_avg_frame' Z.1 Z.2
  have h2 := E.trace_avg Z
  change LinearMap.trace ℂ _ (E.avg Z) = _ at h1
  rw [h2] at h1
  simp only [sE_ind]
  rw [h1, ← mul_assoc, sq, mul_assoc _ _ (_⁻¹), mul_inv_cancel₀ E.globalDim_ne_zero', mul_one,
    Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  ring

end SphericalRealization

end AutoTQFT
