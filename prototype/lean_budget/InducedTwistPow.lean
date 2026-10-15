import InducedTwist

/-!
# Powers of the twist on induced objects and the Frobenius–Schur indicators

`Tr_C(uV ≫ θ^{n+1}_{I V} ≫ cV) = Tr(E_V^{(n+1)})`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

section General

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The closing map `(V ⊗ P) ⊗ V ⊗ (V ⊗ P)ᘁ ⟶ V` through `σ : P ⊗ V ⟶ V ⊗ P`. -/
def rotK (V P : C) (σ : P ⊗ V ⟶ V ⊗ P) : (V ⊗ P) ⊗ V ⊗ (V ⊗ P)ᘁ ⟶ V :=
  𝟙 _ ⊗≫ V ◁ (σ ▷ (V ⊗ P)ᘁ ≫ capR (V ⊗ P)) ⊗≫ 𝟙 V

theorem rotK_base (V : C) :
    tri (ρ_ V).inv V (pmate (V ⊗ 𝟙_ C)ᘁ Vᘁ (ρ_ V).hom) ≫
      rotK V (𝟙_ C) ((λ_ V).hom ≫ (ρ_ V).inv) = V ◁ capR V ≫ (ρ_ V).hom := by
  have hn := capR_nat (ρ_ V).hom
  rw [← pmate_eq_rightAdjointMate] at hn
  set q := pmate (V ⊗ 𝟙_ C)ᘁ Vᘁ (ρ_ V).hom
  calc _ = (ρ_ V).inv ▷ (V ⊗ Vᘁ) ⊗≫ V ◁ ((𝟙_ C ⊗ V) ◁ q ≫
        ((λ_ V).hom ≫ (ρ_ V).inv) ▷ (V ⊗ 𝟙_ C)ᘁ ≫ capR (V ⊗ 𝟙_ C)) ⊗≫ 𝟙 V := by
        simp only [tri_eq, rotK]; monoidal
    _ = (ρ_ V).inv ▷ (V ⊗ Vᘁ) ⊗≫ V ◁ (((λ_ V).hom ≫ (ρ_ V).inv) ▷ Vᘁ ≫
        (V ⊗ 𝟙_ C) ◁ q ≫ capR (V ⊗ 𝟙_ C)) ⊗≫ 𝟙 V := by rw [whisker_exchange_assoc]
    _ = (ρ_ V).inv ▷ (V ⊗ Vᘁ) ⊗≫ V ◁ (((λ_ V).hom ≫ (ρ_ V).inv) ▷ Vᘁ ≫
        (ρ_ V).hom ▷ Vᘁ ≫ capR V) ⊗≫ 𝟙 V := by rw [← hn]
    _ = _ := by monoidal

theorem rotK_step (V P : C) (σ : P ⊗ V ⟶ V ⊗ P) :
    tri (𝟙 (V ⊗ (V ⊗ P))) V (rightDualTensorIso V (V ⊗ P)).hom ⊗≫
      V ◁ (rotK V P σ ▷ Vᘁ) ≫ V ◁ capR V ≫ (ρ_ V).hom =
      rotK V (V ⊗ P) ((α_ V P V).hom ≫ V ◁ σ) := by
  simp only [rotK]
  rw [capR_tensor_eq V (V ⊗ P), ← whisker_exchange_assoc]
  simp only [tri_eq]
  monoidal

end General

/-- The trace of an endomorphism computed through a finite frame. -/
theorem trace_eq_sum_frame {M : Type*} [AddCommGroup M] [Module ℂ M] [FiniteDimensional ℂ M]
    {J : Type*} [Fintype J] (b : J → M) (β : J → M →ₗ[ℂ] ℂ)
    (hb : ∀ x, ∑ j, β j x • b j = x) (L : M →ₗ[ℂ] M) :
    LinearMap.trace ℂ M L = ∑ j, β j (L (b j)) := by
  have hL : L = ∑ j, (β j).smulRight (L (b j)) := by
    ext x
    simp only [LinearMap.sum_apply, LinearMap.smulRight_apply]
    simp_rw [← map_smul]
    rw [← map_sum, hb]
  conv_lhs => rw [hL]
  rw [map_sum]
  simp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- Powers of the twist of an induced object, with their underlying type. -/
def twP (V : E.C) (n : ℕ) : E.Rb V ⟶ E.Rb V := twistPow (E.ind.obj V) n

theorem twP_succ (V : E.C) (n : ℕ) : E.twP V (n + 1) = E.twP V n ≫ E.twI V := rfl

theorem twI_nat (V : E.C) : E.twI V ≫ E.unitI V = E.unitI V ≫ E.Rbmap (E.twI V) := by
  have h := E.unitI_nat V (twistCentre (E.ind.obj V))
  have hf : (twistCentre (E.ind.obj V)).f = E.twI V := twistCentre_f _
  rw [hf] at h
  exact h

theorem twP_nat (V : E.C) (n : ℕ) :
    E.twP V n ≫ E.unitI V = E.unitI V ≫ E.Rbmap (E.twP V n) := by
  induction n with
  | zero =>
    change 𝟙 _ ≫ E.unitI V = E.unitI V ≫ E.Rbmap (𝟙 _)
    simp
  | succ n ih =>
    rw [twP_succ, Category.assoc, twI_nat, reassoc_of% ih, Rbmap_comp]

theorem central_eq (V : E.C) (f : E.Rb V ⟶ E.Rb V)
    (hf : f ≫ E.unitI V = E.unitI V ≫ E.Rbmap f) : f = E.unitI V ≫ E.Rbmap (f ≫ E.cV V) := by
  rw [Rbmap_comp, ← Category.assoc, ← hf, Category.assoc, E.unitI_Rbmap_cV, Category.comp_id]

/-- **Closed form of the twist powers followed by the counit.** -/
theorem twP_cV (V : E.C) (n : ℕ) :
    E.twP V (n + 1) ≫ E.cV V = E.endπ (V ⊗ tpow V n) (V ⊗ tpow V n)ᘁ V ≫
      rotK V (tpow V n) (tpowSuccIso V n).hom := by
  induction n with
  | zero =>
    have hd := E.endπ_dinat (V ⊗ 𝟙_ E.C) (V ⊗ 𝟙_ E.C)ᘁ V Vᘁ (ρ_ V).hom V
    have he : E.endπ (V ⊗ 𝟙_ E.C) (V ⊗ 𝟙_ E.C)ᘁ V =
        E.endπ V Vᘁ V ≫ tri (ρ_ V).inv V (pmate (V ⊗ 𝟙_ E.C)ᘁ Vᘁ (ρ_ V).hom) := by
      calc _ = (E.endπ (V ⊗ 𝟙_ E.C) (V ⊗ 𝟙_ E.C)ᘁ V ≫ tri (ρ_ V).hom V (𝟙 _)) ≫
            tri (ρ_ V).inv V (𝟙 _) := by
            rw [Category.assoc, tri_comp, Iso.hom_inv_id, Category.comp_id, tri_id,
              Category.comp_id]
        _ = _ := by rw [hd, Category.assoc, tri_comp]; simp
    change (𝟙 _ ≫ E.twI V) ≫ E.cV V = E.endπ (V ⊗ 𝟙_ E.C) (V ⊗ 𝟙_ E.C)ᘁ V ≫
      rotK V (𝟙_ E.C) ((λ_ V).hom ≫ (ρ_ V).inv)
    rw [Category.id_comp, twI_cV, he, Category.assoc, rotK_base]
  | succ n ih =>
    set P := tpow V n
    change E.twP V (n + 2) ≫ E.cV V = E.endπ (V ⊗ (V ⊗ P)) (V ⊗ (V ⊗ P))ᘁ V ≫
      rotK V (V ⊗ P) ((α_ V P V).hom ≫ V ◁ (tpowSuccIso V n).hom)
    rw [← rotK_step]
    have h1 : E.twP V (n + 1) ≫ E.endπ V Vᘁ V = E.unitI V ≫ E.endπ V Vᘁ (E.Rb V) ≫
        V ◁ ((E.twP V (n + 1) ≫ E.cV V) ▷ Vᘁ) := by
      conv_lhs => rw [E.central_eq V _ (E.twP_nat V (n + 1))]
      rw [Category.assoc, Rbmap_endπ]
    have hd := E.endπ_dinat (V ⊗ (V ⊗ P)) ((V ⊗ P)ᘁ ⊗ Vᘁ) (V ⊗ (V ⊗ P)) (V ⊗ (V ⊗ P))ᘁ
      (𝟙 _) V
    rw [tri_id, Category.comp_id] at hd
    calc E.twP V (n + 2) ≫ E.cV V =
          (E.twP V (n + 1) ≫ E.endπ V Vᘁ V) ≫ V ◁ capR V ≫ (ρ_ V).hom := by
          rw [twP_succ, Category.assoc, twI_cV, Category.assoc]
      _ = (E.unitI V ≫ E.endπ V Vᘁ (E.Rb V) ≫ V ◁ (E.endπ (V ⊗ P) (V ⊗ P)ᘁ V ▷ Vᘁ)) ≫
          V ◁ (rotK V P (tpowSuccIso V n).hom ▷ Vᘁ) ≫ V ◁ capR V ≫ (ρ_ V).hom := by
          rw [h1, ih]
          simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
          rfl
      _ = _ := by
          have hδ : pmate ((V ⊗ P)ᘁ ⊗ Vᘁ) (V ⊗ (V ⊗ P))ᘁ (𝟙 (V ⊗ (V ⊗ P))) =
              (rightDualTensorIso V (V ⊗ P)).hom := rfl
          rw [unitI_endπ_endπ, hd, hδ]
          monoidal

/-- The scalar-valued functional `x ↦ sc (x ≫ g)`. -/
def scL {X : E.C} (g : X ⟶ 𝟙_ E.C) : (𝟙_ E.C ⟶ X) →ₗ[ℂ] ℂ where
  toFun x := E.sc (x ≫ g)
  map_add' x y := by simp [Preadditive.add_comp]
  map_smul' c x := by simp [Linear.smul_comp]

theorem scL_apply {X : E.C} (g : X ⟶ 𝟙_ E.C) (x : 𝟙_ E.C ⟶ X) : E.scL g x = E.sc (x ≫ g) :=
  rfl

/-- The vectors `𝟙 ⟶ W` are spanned by the unit-channel inclusions. -/
theorem frame_complete (W : E.C) (x : 𝟙_ E.C ⟶ W) :
    ∑ m, E.scL (E.fp W ⟨R.unit, m⟩ ≫ E.θ.hom) x • (E.θ.inv ≫ E.fι W ⟨R.unit, m⟩) = x := by
  have hx : x = ∑ q, x ≫ E.fp W q ≫ E.fι W q := by
    rw [← Preadditive.comp_sum, E.f_total, Category.comp_id]
  conv_rhs => rw [hx]
  rw [Fintype.sum_sigma, Finset.sum_eq_single R.unit]
  · refine Finset.sum_congr rfl fun m _ => ?_
    have e : x ≫ E.fp W ⟨R.unit, m⟩ ≫ E.fι W ⟨R.unit, m⟩ =
        (x ≫ E.fp W ⟨R.unit, m⟩ ≫ E.θ.hom) ≫ E.θ.inv ≫ E.fι W ⟨R.unit, m⟩ := by simp
    rw [e, ← E.smul_sc (x ≫ E.fp W ⟨R.unit, m⟩ ≫ E.θ.hom), Linear.smul_comp,
      Category.id_comp, scL_apply]
  · intro i _ hi
    refine Finset.sum_eq_zero fun m _ => ?_
    have h0 := E.hom_S_eq_zero (Ne.symm hi) (E.θ.hom ≫ x ≫ E.fp W ⟨i, m⟩)
    have : x ≫ E.fp W ⟨i, m⟩ = E.θ.inv ≫ (E.θ.hom ≫ x ≫ E.fp W ⟨i, m⟩) := by simp
    rw [← Category.assoc, this, h0]
    simp
  · simp

theorem eV_tri_pmate (V W : E.C) (a : E.S R.unit ⟶ W) (b : W ⟶ E.S R.unit) :
    E.eV V ≫ tri a V (pmate Wᘁ (E.S R.unit)ᘁ b) =
      E.ι₀ V ≫ tri (E.θ.inv ≫ a) V (pmate Wᘁ (𝟙_ E.C) (b ≫ E.θ.hom)) := by
  rw [eV, Category.assoc, tri_comp, pmate_comp (Y' := (E.S R.unit)ᘁ)]
  rfl

theorem core_rotK {V T : E.C} (σ : T ⊗ V ⟶ V ⊗ T) (f : 𝟙_ E.C ⟶ V ⊗ T)
    (g : V ⊗ T ⟶ 𝟙_ E.C) :
    trR (E.ι₀ V ≫ tri f V (pmate (V ⊗ T)ᘁ (𝟙_ E.C) g) ≫ rotK V T σ) = nsRot V T f ≫ σ ≫ g := by
  rw [← core_rot]
  congr 1
  simp only [rotK]
  monoidal

theorem trace_fsEnd_frame (V : E.C) (n : ℕ) :
    LinearMap.trace ℂ _ (E.fsEndLinear V n) = ∑ m,
      E.scL (E.fp (V ⊗ tpow V n) ⟨R.unit, m⟩ ≫ E.θ.hom)
        (E.fsEndLinear V n (E.θ.inv ≫ E.fι (V ⊗ tpow V n) ⟨R.unit, m⟩)) :=
  trace_eq_sum_frame _ _ (E.frame_complete (V ⊗ tpow V n)) _

/-- The compressed twist powers of an induced object compute the indicator traces. -/
theorem trace_unit_twistPow (V : E.C) (n : ℕ) :
    E.sc (trR (E.uV V ≫ twistPow (E.ind.obj V) (n + 1) ≫ E.cV V)) =
      LinearMap.trace ℂ _ (E.fsEndLinear V n) := by
  change E.sc (trR (E.uV V ≫ E.twP V (n + 1) ≫ E.cV V)) = _
  rw [twP_cV, ← Category.assoc, Omega_sum, Preadditive.sum_comp, trR_sum, E.sc_sum,
    Fintype.sum_sigma, Finset.sum_eq_single R.unit]
  · rw [trace_fsEnd_frame]
    refine Finset.sum_congr rfl fun m _ => ?_
    simp only [Category.assoc]
    rw [biproduct.ι_π_self_assoc, ← Category.assoc (E.eV V), eV_tri_pmate, Category.assoc,
      core_rotK]
    show _ = E.sc ((nsRot V (tpow V n) (E.θ.inv ≫ E.fι (V ⊗ tpow V n) ⟨R.unit, m⟩) ≫
      (tpowSuccIso V n).hom) ≫ E.fp (V ⊗ tpow V n) ⟨R.unit, m⟩ ≫ E.θ.hom)
    rw [Category.assoc]
  · intro i _ hi
    refine Finset.sum_eq_zero fun m _ => ?_
    simp only [Category.assoc]
    rw [biproduct.ι_π_ne_assoc _ (Ne.symm hi)]
    simp
  · simp

end SphericalRealization

end AutoTQFT
