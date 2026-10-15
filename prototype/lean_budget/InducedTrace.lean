import CentreTwist

/-!
# Traces of endomorphisms of induced objects

For an endomorphism `φ` of `I(V)` in the centre,
`Tr_C(φ) = dim C · Tr_C(uV ≫ φ ≫ cV)`, where `uV : V ⟶ F I V` is the unit of `I ⊣ F` and
`cV : F I V ⟶ V` the counit of `F ⊣ I`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

section General

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]
  [Preadditive C] [MonoidalPreadditive C]

/-- **Vanishing of traces through a non-unit channel**: closing the right strand of
`a ⊗ V ⊗ mate(b)` followed by `k` factors through a map `𝟙 ⟶ Y'`. -/
theorem trR_tri_pmate_eq_zero {X X' Y Y' V : C} [ExactPairing X X'] [ExactPairing Y Y']
    (a : X ⟶ X ⊗ Y) (b : X ⊗ Y ⟶ X) (k : Y ⊗ V ⊗ Y' ⟶ V) (hY : ∀ g : 𝟙_ C ⟶ Y', g = 0) :
    trR (tri a V (pmate (Y' ⊗ X') X' b) ⊗≫ X ◁ (k ▷ X')) = 0 := by
  set p := pmate (Y' ⊗ X') X' b
  set G : (X ⊗ V) ⊗ Y' ⟶ X ⊗ V := (α_ X V Y').hom ≫ a ▷ (V ⊗ Y') ⊗≫ X ◁ k
  have hdec : (α_ X V X').hom ≫ (tri a V p ⊗≫ X ◁ (k ▷ X')) ≫ (α_ X V X').inv =
      (ρ_ (X ⊗ V)).inv ▷ X' ≫ ((α_ (X ⊗ V) (𝟙_ C) X').hom ≫ (X ⊗ V) ◁ ((λ_ X').hom ≫ p) ≫
        (α_ (X ⊗ V) Y' X').inv) ≫ G ▷ X' := by
    simp only [tri, G]
    rw [tensorHom_def']
    monoidal
  rw [← trR_conj (α_ X V X').symm, Iso.symm_inv, Iso.symm_hom, trR_ptrR, hdec,
    ptrR_comp_left, ptrR_comp_right, ptrR_whiskerLeft, hY (ptrR X' _)]
  simp

end General

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- **Iterated end**: the unit of `F ⊣ I` at an induced object, followed by two end
projections, is the end projection at the tensor product. -/
theorem unitF_ind_endπ_endπ (V X X' Y Y' : E.C) [ExactPairing X X'] [ExactPairing Y Y'] :
    E.unitF (E.ind.obj V) ≫ E.endπ X X' (E.Rb V) ≫ X ◁ (E.endπ Y Y' V ▷ X') =
      E.endπ (X ⊗ Y) (Y' ⊗ X') V ⊗≫ 𝟙 _ := by
  have h1 : E.unitF (E.ind.obj V) ≫ E.endπ X X' (E.Rb V) ≫ X ◁ (E.endπ Y Y' V ▷ X') =
      E.φu (E.ind.obj V) X X' ≫ X ◁ (E.endπ Y Y' V ▷ X') := by
    rw [← E.unitF_endπ (E.ind.obj V) X X', Category.assoc]; rfl
  rw [h1]
  have hb : E.bV V X ≫ X ◁ E.endπ Y Y' V = E.ψ X X' V Y Y' := E.bV_endπ V X X' Y Y'
  calc _ = (ρ_ (E.Rb V)).inv ≫ E.Rb V ◁ η_ X X' ⊗≫
        (E.bV V X ≫ X ◁ E.endπ Y Y' V) ▷ X' ⊗≫ 𝟙 _ := by
          simp only [φu, ind_beta]; monoidal
    _ = 𝟙 _ ⊗≫ (E.Rb V ◁ η_ X X' ≫ E.endπ (X ⊗ Y) (Y' ⊗ X') V ▷ (X ⊗ X')) ⊗≫
          ((X ⊗ Y) ⊗ V ⊗ Y') ◁ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          rw [hb, ψ]; simp only [bend]; monoidal
    _ = 𝟙 _ ⊗≫ (E.endπ (X ⊗ Y) (Y' ⊗ X') V ▷ 𝟙_ E.C ≫
          ((X ⊗ Y) ⊗ V ⊗ (Y' ⊗ X')) ◁ η_ X X') ⊗≫
          ((X ⊗ Y) ⊗ V ⊗ Y') ◁ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = E.endπ (X ⊗ Y) (Y' ⊗ X') V ≫ (𝟙 _ ⊗≫ ((X ⊗ Y) ⊗ V ⊗ Y') ◁
          (X' ◁ η_ X X' ⊗≫ ε_ X X' ▷ X') ⊗≫ 𝟙 _) := by
          monoidal
    _ = _ := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

/-- The trace over `Rb V` splits over the summands. -/
theorem trR_Rb (V : E.C) (g : E.Rb V ⟶ E.Rb V) :
    trR g = ∑ i, trR (E.inc V i ≫ g ≫ E.pr V i) := by
  have ht : 𝟙 (E.Rb V) = ∑ i, E.pr V i ≫ E.inc V i := biproduct.total.symm
  calc trR g = trR (g ≫ 𝟙 _) := by rw [Category.comp_id]
    _ = ∑ i, trR ((g ≫ E.pr V i) ≫ E.inc V i) := by
        rw [ht, Preadditive.comp_sum, trR_sum]
        simp only [Category.assoc]
    _ = _ := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [trR_comp]

/-- The trace of `X ◁ (g ▷ Y)` as a scalar. -/
theorem sc_trR_whisker (X Y W : E.C) (g : W ⟶ W) :
    E.sc (trR (X ◁ (g ▷ Y))) = E.sc (dimR X) * E.sc (trR g) * E.sc (dimR Y) := by
  have h1 : trR (X ◁ (g ▷ Y)) = trR ((X ◁ g) ▷ Y) := by
    rw [show X ◁ (g ▷ Y) = (α_ X W Y).inv ≫ (X ◁ g) ▷ Y ≫ (α_ X W Y).hom by simp,
      trR_conj]
  have h2 : trR ((X ◁ g) ▷ Y) = E.sc (dimR Y) • trR (X ◁ g) := by
    rw [trR_ptrR, ← Category.comp_id ((X ◁ g) ▷ Y), ptrR_comp_left, ptrR_id,
      ← E.toFusionRealization.smul_sc (dimR Y)]
    simp [trR_smul]
  have h3 : ptrR W (X ◁ g) = (ρ_ X).inv ≫ X ◁ trR g ≫ (ρ_ X).hom := by
    have e : X ◁ g = (ρ_ X).inv ▷ W ≫ ((α_ X (𝟙_ E.C) W).hom ≫
        X ◁ ((λ_ W).hom ≫ g ≫ (λ_ W).inv) ≫ (α_ X (𝟙_ E.C) W).inv) ≫ (ρ_ X).hom ▷ W := by
      monoidal
    have e2 : ptrR W ((λ_ W).hom ≫ g ≫ (λ_ W).inv) = trR g := by
      simp only [ptrR, trR_eq_capR]; monoidal
    rw [e, ptrR_comp_left, ptrR_comp_right, ptrR_whiskerLeft, e2]
  have h4 : trR (X ◁ g) = E.sc (trR g) • dimR X := by
    rw [trR_ptrR, h3, ← E.toFusionRealization.smul_sc (trR g)]
    simp [dimR, trR_smul]
  rw [h1, h2, h4]
  simp only [FusionRealization.sc_smul]
  ring

theorem hom_unit_dual_eq_zero (j : ι) (hj : j ≠ R.unit) (g : 𝟙_ E.C ⟶ (E.S j)ᘁ) : g = 0 := by
  have hd : R.dual j ≠ R.unit := by
    intro h
    apply hj
    rw [← R.dual_dual j, h, R.dual_unit]
  have h0 := E.hom_S_eq_zero (Ne.symm hd) (E.θ.hom ≫ g ≫ (E.dual_iso j).some.inv)
  have : g = E.θ.inv ≫ (E.θ.hom ≫ g ≫ (E.dual_iso j).some.inv) ≫ (E.dual_iso j).some.hom := by
    simp
  rw [this, h0]
  simp

/-- The non-unit channels do not contribute. -/
theorem term_ne (V : E.C) (i j : ι) (hj : j ≠ R.unit) (k : E.S j ⊗ V ⊗ (E.S j)ᘁ ⟶ V) :
    trR (E.inc V i ≫ (E.endπ (E.S i ⊗ E.S j) ((E.S j)ᘁ ⊗ (E.S i)ᘁ) V ⊗≫ 𝟙 _) ≫
      E.S i ◁ (k ▷ (E.S i)ᘁ)) = 0 := by
  simp only [endπ, monoidalComp, Preadditive.sum_comp, Preadditive.comp_sum, trR_sum]
  refine Finset.sum_eq_zero fun p _ => ?_
  obtain ⟨l, n⟩ := p
  by_cases hp : l = i
  · subst hp
    simp only [Category.assoc]
    rw [biproduct.ι_π_self_assoc]
    have := trR_tri_pmate_eq_zero (X' := (E.S l)ᘁ) (Y' := (E.S j)ᘁ)
      (E.fι (E.S l ⊗ E.S j) ⟨l, n⟩) (E.fp (E.S l ⊗ E.S j) ⟨l, n⟩) k
      (E.hom_unit_dual_eq_zero j hj)
    simpa [monoidalComp] using this
  · simp only [Category.assoc]
    rw [biproduct.ι_π_ne_assoc _ (Ne.symm hp)]
    simp

/-- The unit channel. -/
theorem term_unit (V : E.C) (i : ι) (k : E.S R.unit ⊗ V ⊗ (E.S R.unit)ᘁ ⟶ V) :
    E.inc V i ≫ (E.endπ (E.S i ⊗ E.S R.unit) ((E.S R.unit)ᘁ ⊗ (E.S i)ᘁ) V ⊗≫ 𝟙 _) ≫
      E.S i ◁ (k ▷ (E.S i)ᘁ) = E.S i ◁ ((E.eV V ≫ k) ▷ (E.S i)ᘁ) := by
  let fi : E.S i ⊗ E.S R.unit ≅ E.S i := whiskerLeftIso (E.S i) E.θ ≪≫ ρ_ (E.S i)
  have hd := E.endπ_dinat (E.S i ⊗ E.S R.unit) ((E.S R.unit)ᘁ ⊗ (E.S i)ᘁ) (E.S i) (E.S i)ᘁ
    fi.hom V
  have he : E.endπ (E.S i ⊗ E.S R.unit) ((E.S R.unit)ᘁ ⊗ (E.S i)ᘁ) V =
      E.pr V i ≫ tri fi.inv V (pmate ((E.S R.unit)ᘁ ⊗ (E.S i)ᘁ) (E.S i)ᘁ fi.hom) := by
    calc _ = (E.endπ (E.S i ⊗ E.S R.unit) ((E.S R.unit)ᘁ ⊗ (E.S i)ᘁ) V ≫
          tri fi.hom V (𝟙 _)) ≫ tri fi.inv V (𝟙 _) := by
          rw [Category.assoc, tri_comp, fi.hom_inv_id, Category.comp_id, tri_id, Category.comp_id]
      _ = _ := by rw [hd, Category.assoc, tri_comp, E.endπ_S]; simp
  have hp : pmate ((E.S R.unit)ᘁ ⊗ (E.S i)ᘁ) (E.S i)ᘁ fi.hom = (λ_ (E.S i)ᘁ).inv ≫ E.tU ▷ (E.S i)ᘁ := by
    simp only [fi, Iso.trans_hom, whiskerLeftIso_hom]
    rw [pmate_comp (Y' := 𝟙_ E.C ⊗ (E.S i)ᘁ), pmate_rightUnitor, pmate_whiskerLeft]
    rfl
  rw [he, hp]
  simp only [monoidalComp, Category.assoc]
  rw [biproduct.ι_π_self_assoc]
  simp only [fi, eV, ι₀, tri_eq, Iso.trans_inv, whiskerLeftIso_inv]
  monoidal

/-- The unit of `F ⊣ I` at an induced object, with its underlying type. -/
def unitI (V : E.C) : E.Rb V ⟶ E.Rb (E.Rb V) := E.unitF (E.ind.obj V)

theorem unitI_endπ_endπ (V X X' Y Y' : E.C) [ExactPairing X X'] [ExactPairing Y Y'] :
    E.unitI V ≫ E.endπ X X' (E.Rb V) ≫ X ◁ (E.endπ Y Y' V ▷ X') =
      E.endπ (X ⊗ Y) (Y' ⊗ X') V ⊗≫ 𝟙 _ :=
  E.unitF_ind_endπ_endπ V X X' Y Y'

theorem unitI_nat (V : E.C) (φ : E.ind.obj V ⟶ E.ind.obj V) :
    (φ.f : E.Rb V ⟶ E.Rb V) ≫ E.unitI V = E.unitI V ≫ E.Rbmap φ.f :=
  E.unitF_nat φ

theorem unitI_Rbmap_cV (V : E.C) : E.unitI V ≫ E.Rbmap (E.cV V) = 𝟙 _ :=
  E.unitF_Rbmap_cV V

theorem summand_eq (V : E.C) (i j : ι) (k : E.S j ⊗ V ⊗ (E.S j)ᘁ ⟶ V) :
    E.inc V i ≫ E.unitI V ≫ E.pr (E.Rb V) i ≫
      E.S i ◁ ((E.pr V j ≫ k) ▷ (E.S i)ᘁ) =
    E.inc V i ≫ (E.endπ (E.S i ⊗ E.S j) ((E.S j)ᘁ ⊗ (E.S i)ᘁ) V ⊗≫ 𝟙 _) ≫
      E.S i ◁ (k ▷ (E.S i)ᘁ) := by
  have h := E.unitI_endπ_endπ V (E.S i) (E.S i)ᘁ (E.S j) (E.S j)ᘁ
  rw [E.endπ_S, E.endπ_S] at h
  rw [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, ← h]
  simp only [Category.assoc]

theorem trace_unitF_Rbmap (V : E.C) (h : E.Rb V ⟶ V) :
    E.sc (trR (E.unitI V ≫ E.Rbmap h)) =
      (∑ i, E.dimS i ^ 2) * E.sc (trR (E.eV V ≫ E.inc V R.unit ≫ h)) := by
  have hh : h = ∑ j, E.pr V j ≫ (E.inc V j ≫ h) := by
    conv_lhs => rw [← Category.id_comp h, ← biproduct.total]
    rw [Preadditive.sum_comp]
    simp only [Category.assoc]
  have hterm : ∀ i, trR (E.inc V i ≫ (E.unitI V ≫ E.Rbmap h) ≫ E.pr V i) =
      trR (E.S i ◁ ((E.eV V ≫ E.inc V R.unit ≫ h) ▷ (E.S i)ᘁ)) := by
    intro i
    have e1 : E.inc V i ≫ (E.unitI V ≫ E.Rbmap h) ≫ E.pr V i =
        ∑ j, E.inc V i ≫ E.unitI V ≫ E.pr (E.Rb V) i ≫
          E.S i ◁ ((E.pr V j ≫ (E.inc V j ≫ h)) ▷ (E.S i)ᘁ) := by
      simp only [Category.assoc]
      rw [Rbmap_pr]
      conv_lhs => rw [hh]
      rw [sum_whiskerRight, whiskerLeft_sum, Preadditive.comp_sum, Preadditive.comp_sum,
        Preadditive.comp_sum]
    rw [e1, trR_sum, Finset.sum_eq_single R.unit]
    · rw [summand_eq, term_unit]
    · intro j _ hj
      rw [summand_eq, term_ne _ _ _ _ hj]
    · simp
  rw [trR_Rb]
  simp only [hterm, E.sc_sum, sc_trR_whisker, Finset.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  have hd : E.sc (dimR (E.S i)ᘁ) = E.dimS i := by
    simp only [dimS]
    exact congrArg E.toFusionRealization.sc (dim_rightDual (E.S i))
  rw [hd]
  simp only [dimS, dim]
  ring

theorem trace_ind_aux (V : E.C) (f : E.Rb V ⟶ E.Rb V)
    (hf : f ≫ E.unitI V = E.unitI V ≫ E.Rbmap f) :
    E.sc (trR f) = (∑ i, E.dimS i ^ 2) * E.sc (trR (E.uV V ≫ f ≫ E.cV V)) := by
  have hφ : f = E.unitI V ≫ E.Rbmap (f ≫ E.cV V) := by
    rw [Rbmap_comp, ← Category.assoc, ← hf, Category.assoc, E.unitI_Rbmap_cV,
      Category.comp_id]
  have h2 := E.trace_unitF_Rbmap V (f ≫ E.cV V)
  rw [← hφ] at h2
  rw [h2, uV]
  simp only [Category.assoc]

/-- **Trace formula for induced endomorphisms.** -/
theorem trace_ind_endo (V : E.C) (φ : E.ind.obj V ⟶ E.ind.obj V) :
    E.sc (trR φ.f) = (∑ i, E.dimS i ^ 2) * E.sc (trR (E.uV V ≫ φ.f ≫ E.cV V)) :=
  E.trace_ind_aux V φ.f (E.unitI_nat V φ)

end SphericalRealization

end AutoTQFT
