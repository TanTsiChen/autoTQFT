import CentreAdjoint
import CentreGlobalDim

/-!
# Every object of the centre is a retract of an induced object

The composite `Z ⟶ I(F Z) ⟶ Z` of the unit of `F ⊣ I` and the counit of `I ⊣ F` is
multiplication by the global dimension `∑ᵢ dimS(Sᵢ)²`, which is nonzero.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

attribute [local instance] Center.abelian Center.linear

/-! ### The components `jX ≫ pr` -/

theorem J_eq (V : E.C) (k : ι) (c : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S k)
    (d : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit) (hcd : c ≫ d = 𝟙 _) :
    E.jX (E.Xk k) (E.Xk' k) V ≫ E.pr V k =
      tri (E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ c)) V
        (E.Bbend (X := E.Xk k) (X' := E.Xk' k)
          (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d)) := by
  have h1 : ∀ c' : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S k, ∃ s : ℂ, c' = s • c := by
    intro c'
    have hc : E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ c) ≠ 0 := by
      intro h
      have : E.θ.inv ≫ c = 0 := E.Abend_injective (h.trans (by simp [Abend]))
      apply E.S_unit_ne_zero
      rw [← hcd, show c = E.θ.hom ≫ (E.θ.inv ≫ c) by simp, this, comp_zero, zero_comp]
    obtain ⟨s, hs⟩ := E.simple_hom_smul _ (E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ c'))
      hc
    refine ⟨s, ?_⟩
    rw [← Abend_smul, ← Linear.comp_smul] at hs
    have := E.Abend_injective hs
    rw [← cancel_epi E.θ.inv, this]
  have h2 : ∀ d' : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit, ∃ r : ℂ, d' = r • d := by
    intro d'
    have hd : E.Bbend (X := E.Xk k) (X' := E.Xk' k)
        (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d) ≠ 0 := by
      intro h
      have h0 : E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d = 0 :=
        E.Bbend_injective (h.trans (by simp [Bbend]))
      have h0' : pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d =
          pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (0 : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit) := by
        rw [pmate_zero]
        apply E.tU_cancel
        rw [h0, comp_zero]
      have := E.pmate_injective h0'
      apply E.S_unit_ne_zero
      rw [← hcd, this, comp_zero]
    obtain ⟨r, hr⟩ := E.simple_hom_smul _ (E.Bbend (X := E.Xk k) (X' := E.Xk' k)
      (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d')) hd
    refine ⟨r, ?_⟩
    rw [← Bbend_smul, ← Linear.comp_smul, ← pmate_smul] at hr
    exact E.pmate_injective (E.tU_cancel (E.Bbend_injective hr))
  rw [← E.endπ_S k V, jX_endπ, Omega_one E V _ _ c d hcd h1 h2, eV, Category.assoc, tri_comp,
    dbend_tri]

/-! ### The canonical choice of `c` -/

section Canonical

variable (k : ι)

/-- The canonical map `S₀ ⟶ Sₖᘁ ⊗ Sₖ`. -/
def c0 : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S k :=
  E.θ.hom ≫ Ainv E (X := E.Xk k) (X' := E.Xk' k) (PivotalStructure.piv (E.S k)).inv

theorem Abend_c0 :
    E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ E.c0 k) = (PivotalStructure.piv (E.S k)).inv := by
  rw [c0, Iso.inv_hom_id_assoc, Abend_Ainv]

theorem exists_d0 : ∃ d : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit, E.c0 k ≫ d = 𝟙 _ := by
  have hc : E.c0 k ≠ 0 := by
    intro h
    have h' : Ainv E (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C))
        (PivotalStructure.piv (E.S k)).inv = 0 := by
      rw [← cancel_epi E.θ.hom, comp_zero]; exact h
    have h'' := congrArg (E.Abend (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C))) h'
    rw [Abend_Ainv] at h''
    have : (PivotalStructure.piv (E.S k)).inv = 0 := by rw [h'']; simp [Abend]
    have hz : 𝟙 (E.S k) = 0 := by
      rw [← Iso.hom_inv_id (PivotalStructure.piv (E.S k)), this, comp_zero]
    exact (Simple.not_isZero (E.S k)) ((IsZero.iff_id_eq_zero _).2 hz)
  exact E.split_of_simple R.unit _ hc

/-- A chosen retraction of `c0`. -/
def d0 : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit := (E.exists_d0 k).choose

theorem c0_d0 : E.c0 k ≫ E.d0 k = 𝟙 _ := (E.exists_d0 k).choose_spec

/-- The right leg of the component `jX ≫ pr`. -/
def B0 : (E.S k)ᘁ ⟶ (E.S k)ᘁ :=
  E.Bbend (X := E.Xk k) (X' := E.Xk' k) (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (E.d0 k))

/-- Its scalar. -/
def β0 : ℂ := (endomorphism_simple_eq_smul_id ℂ (E.B0 k)).choose

theorem B0_eq : E.B0 k = E.β0 k • 𝟙 _ := (endomorphism_simple_eq_smul_id ℂ (E.B0 k)).choose_spec.symm

theorem J_eq0 (V : E.C) :
    E.jX (E.Xk k) (E.Xk' k) V ≫ E.pr V k =
      tri (PivotalStructure.piv (E.S k)).inv V (E.β0 k • 𝟙 _) := by
  rw [E.J_eq V k _ _ (E.c0_d0 k), Abend_c0, ← B0, B0_eq]

theorem zigzag_dimL :
    𝟙_ E.C ◁ (η_ (E.Xk k) (E.Xk' k) ≫ E.Xk k ◁ (PivotalStructure.piv (E.S k)).inv) ≫
      η_ (E.Xk k) (E.Xk' k) ▷ (E.Xk k ⊗ E.S k) ≫ ε_ (E.Xk k ⊗ E.S k) (E.Xk k ⊗ E.Xk' k) =
    (ρ_ _).hom ≫ dimL (E.S k) := by
  rw [whisker_exchange_assoc]
  simp only [dimL, trL, ExactPairing.tensor_evaluation]
  calc _ = 𝟙 _ ⊗≫ η_ (E.Xk k) (E.Xk' k) ⊗≫
        E.Xk k ◁ (E.Xk' k ◁ η_ (E.Xk k) (E.Xk' k) ⊗≫
          ((E.Xk' k ⊗ E.Xk k) ◁ (PivotalStructure.piv (E.S k)).inv ≫
            ε_ (E.Xk k) (E.Xk' k) ▷ E.S k)) ⊗≫ ε_ (E.S k) (E.Xk k) := by
          monoidal
    _ = 𝟙 _ ⊗≫ η_ (E.Xk k) (E.Xk' k) ⊗≫
        E.Xk k ◁ (E.Xk' k ◁ η_ (E.Xk k) (E.Xk' k) ⊗≫
          (ε_ (E.Xk k) (E.Xk' k) ▷ E.Xk' k ≫
            𝟙_ E.C ◁ (PivotalStructure.piv (E.S k)).inv)) ⊗≫ ε_ (E.S k) (E.Xk k) := by
          rw [whisker_exchange]
    _ = 𝟙 _ ⊗≫ η_ (E.Xk k) (E.Xk' k) ⊗≫
        E.Xk k ◁ (E.Xk' k ◁ η_ (E.Xk k) (E.Xk' k) ⊗≫ ε_ (E.Xk k) (E.Xk' k) ▷ E.Xk' k) ⊗≫
        E.Xk k ◁ (PivotalStructure.piv (E.S k)).inv ⊗≫ ε_ (E.S k) (E.Xk k) := by
          monoidal
    _ = _ := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

theorem beta_dimL : E.β0 k • dimL (E.S k) = 𝟙 _ := by
  have hb : E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (E.d0 k) =
      E.β0 k • η_ (E.Xk k) (E.Xk' k) := by
    rw [← E.Binv_Bbend (X := E.Xk k) (X' := E.Xk' k) (E.tU ≫ _), ← B0, B0_eq]
    simp [Binv]
  have e2 : E.tU ▷ E.S R.unit ≫ ε_ (E.S R.unit) (E.S R.unit)ᘁ =
      𝟙_ E.C ◁ E.θ.hom ≫ (ρ_ _).hom := pmate_ev _
  have e1 : pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (E.d0 k) ▷ ((E.S k)ᘁ ⊗ E.S k) ≫
      ε_ ((E.S k)ᘁ ⊗ E.S k) ((E.S k)ᘁ ⊗ E.Xk' k) =
      (E.S R.unit)ᘁ ◁ E.d0 k ≫ ε_ (E.S R.unit) (E.S R.unit)ᘁ := pmate_ev _
  have key : (𝟙_ E.C ◁ E.θ.hom ≫ (ρ_ _).hom) =
      (𝟙_ E.C ◁ E.θ.hom ≫ (ρ_ _).hom) ≫ (E.β0 k • dimL (E.S k)) := by
    calc (𝟙_ E.C ◁ E.θ.hom ≫ (ρ_ _).hom)
        = E.tU ▷ E.S R.unit ≫ (E.S R.unit)ᘁ ◁ (E.c0 k ≫ E.d0 k) ≫
            ε_ (E.S R.unit) (E.S R.unit)ᘁ := by
          rw [c0_d0, MonoidalCategory.whiskerLeft_id, Category.id_comp, e2]
      _ = (E.tU ▷ E.S R.unit ≫ (E.S R.unit)ᘁ ◁ E.c0 k) ≫
            pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (E.d0 k) ▷ ((E.S k)ᘁ ⊗ E.S k) ≫
            ε_ ((E.S k)ᘁ ⊗ E.S k) ((E.S k)ᘁ ⊗ E.Xk' k) := by
          rw [e1, MonoidalCategory.whiskerLeft_comp]; simp only [Category.assoc]
      _ = 𝟙_ E.C ◁ E.c0 k ≫
            (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (E.d0 k)) ▷ ((E.S k)ᘁ ⊗ E.S k) ≫
            ε_ ((E.S k)ᘁ ⊗ E.S k) ((E.S k)ᘁ ⊗ E.Xk' k) := by
          rw [← whisker_exchange, comp_whiskerRight]; simp only [Category.assoc]
      _ = E.β0 k • (𝟙_ E.C ◁ E.c0 k ≫ η_ (E.Xk k) (E.Xk' k) ▷ ((E.S k)ᘁ ⊗ E.S k) ≫
            ε_ ((E.S k)ᘁ ⊗ E.S k) ((E.S k)ᘁ ⊗ E.Xk' k)) := by
          rw [hb]; simp
      _ = _ := by
          rw [c0, Ainv, MonoidalCategory.whiskerLeft_comp, Category.assoc, E.zigzag_dimL k]
          simp
  have hu : IsIso (𝟙_ E.C ◁ E.θ.hom ≫ (ρ_ (𝟙_ E.C)).hom) := inferInstance
  exact ((cancel_epi _).1 (key.symm.trans (Category.comp_id _).symm))

end Canonical

/-! ### The trace formula -/

theorem trace_formula (k : ι) (Q : E.C) (h : HalfBraiding Q) :
    ((ρ_ Q).inv ≫ Q ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫ (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫
      (α_ _ _ _).hom) ≫ tri (PivotalStructure.piv (E.S k)).hom Q (𝟙 (E.S k)ᘁ) ≫
      (E.Xk' k ◁ (h.β (E.Xk k)).hom ⊗≫ ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q) =
    (λ_ Q).inv ≫ dimR (E.S k) ▷ Q ≫ (λ_ Q).hom := by
  have hn := h.naturality (η_ (E.S k) (E.S k)ᘁ)
  rw [h.monoidal, Center.HalfBraiding.unit h] at hn
  simp only [tri_eq, MonoidalCategory.whiskerLeft_id, Category.comp_id]
  calc _ = (ρ_ Q).inv ≫ Q ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫
        (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom ≫
        ((PivotalStructure.piv (E.S k)).hom ▷ (Q ⊗ (E.S k)ᘁ) ≫
          E.Xk' k ◁ (h.β (E.Xk k)).hom) ⊗≫ ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q := by
        monoidal
    _ = (ρ_ Q).inv ≫ Q ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫
        (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom ≫
        (E.S k ◁ (h.β (E.Xk k)).hom ≫
          (PivotalStructure.piv (E.S k)).hom ▷ ((E.S k)ᘁ ⊗ Q)) ⊗≫
          ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q := by
        rw [← whisker_exchange]
    _ = (ρ_ Q).inv ≫ (Q ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫
        (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom ≫
        E.S k ◁ (h.β (E.S k)ᘁ).hom ≫ (α_ _ _ _).inv) ⊗≫
          (PivotalStructure.piv (E.S k)).hom ▷ ((E.S k)ᘁ ⊗ Q) ⊗≫
          ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q := by
        monoidal
    _ = (ρ_ Q).inv ≫ ((ρ_ Q).hom ≫ (λ_ Q).inv ≫ η_ (E.S k) (E.S k)ᘁ ▷ Q) ⊗≫
          (PivotalStructure.piv (E.S k)).hom ▷ ((E.S k)ᘁ ⊗ Q) ⊗≫
          ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q := by
        rw [hn, Category.assoc]
    _ = _ := by
        simp only [dimR, trR, id_whiskerRight, Category.id_comp]
        monoidal

/-! ### The composite `Z ⟶ I(F Z) ⟶ Z` -/

theorem jX_comp' {V Q : E.C} (h : HalfBraiding Q) (f : E.Rb V ⟶ Q)
    (hc : ∀ X : E.C, f ▷ X ≫ (h.β X).hom = E.bV V X ≫ X ◁ f) (X X' : E.C)
    [ExactPairing X X'] :
    E.jX X X' V ≫ f =
      X' ◁ ((E.uV V ≫ f) ▷ X ≫ (h.β X).hom) ⊗≫ ε_ X X' ▷ Q ⊗≫ 𝟙 _ := by
  calc _ = X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫ (ε_ X X' ▷ E.Rb V ≫ 𝟙_ E.C ◁ f) ⊗≫ 𝟙 _ := by
        simp only [jX]; monoidal
    _ = X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫ ((X' ⊗ X) ◁ f ≫ ε_ X X' ▷ Q) ⊗≫ 𝟙 _ := by
        rw [← whisker_exchange]
    _ = X' ◁ (E.uV V ▷ X ≫ (E.bV V X ≫ X ◁ f)) ⊗≫ ε_ X X' ▷ Q ⊗≫ 𝟙 _ := by monoidal
    _ = X' ◁ ((E.uV V ≫ f) ▷ X ≫ (h.β X).hom) ⊗≫ ε_ X X' ▷ Q ⊗≫ 𝟙 _ := by
        rw [← hc X, comp_whiskerRight, Category.assoc]

theorem β0_ne_zero (k : ι) : E.β0 k ≠ 0 := by
  intro h
  have := E.beta_dimL k
  rw [h, zero_smul] at this
  exact (Simple.not_isZero (𝟙_ E.C)) ((IsZero.iff_id_eq_zero _).2 this.symm)

theorem inv_β0 (k : ι) : (E.β0 k)⁻¹ = E.dimS k := by
  have h := congrArg E.toFusionRealization.sc (E.beta_dimL k)
  rw [FusionRealization.sc_smul, FusionRealization.sc_id, ← dimR_eq_dimL] at h
  rw [dimS, dim, inv_eq_of_mul_eq_one_right h]

theorem inv_J (k : ι) (V : E.C) :
    inv (E.jX (E.Xk k) (E.Xk' k) V ≫ E.pr V k) =
      (E.β0 k)⁻¹ • tri (PivotalStructure.piv (E.S k)).hom V (𝟙 _) := by
  apply IsIso.inv_eq_of_hom_inv_id
  rw [J_eq0, Linear.comp_smul, tri_comp, ← tri_smul_right, Iso.inv_hom_id, Linear.smul_comp,
    Category.id_comp, smul_smul, inv_mul_cancel₀ (E.β0_ne_zero k), one_smul, tri_id]

theorem summand_formula' (Q : E.C) (h : HalfBraiding Q) (u : Q ⟶ E.Rb Q) (f : E.Rb Q ⟶ Q)
    (hc : ∀ X : E.C, f ▷ X ≫ (h.β X).hom = E.bV Q X ≫ X ◁ f)
    (hf : E.uV Q ≫ f = 𝟙 _) (k : ι)
    (hu : u ≫ E.pr Q k = (ρ_ Q).inv ≫ Q ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫
      (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom) :
    (u ≫ E.pr Q k) ≫ (E.inc Q k ≫ f) = (E.dimS k ^ 2) • 𝟙 Q := by
  have h2 : E.inc Q k ≫ f = (E.β0 k)⁻¹ • (tri (PivotalStructure.piv (E.S k)).hom Q (𝟙 _) ≫
      (E.Xk' k ◁ (h.β (E.Xk k)).hom ⊗≫ ε_ (E.Xk k) (E.Xk' k) ▷ Q ⊗≫ 𝟙 Q)) := by
    rw [inc_factor, Category.assoc, E.jX_comp' h f hc, hf, inv_J, Linear.smul_comp,
      id_whiskerRight, Category.id_comp]
  rw [hu, h2, Linear.comp_smul, E.trace_formula k Q h, inv_β0]
  have h4 : dimR (E.S k) = E.dimS k • 𝟙 (𝟙_ E.C) := (E.toFusionRealization.smul_sc _).symm
  rw [h4, MonoidalLinear.smul_whiskerRight, id_whiskerRight, Linear.smul_comp, Linear.comp_smul,
    Category.id_comp, Iso.inv_hom_id, smul_smul, sq]

theorem comp_total (Q : E.C) (u : Q ⟶ E.Rb Q) (f : E.Rb Q ⟶ Q) :
    u ≫ f = ∑ k, (u ≫ E.pr Q k) ≫ (E.inc Q k ≫ f) := by
  have ht : 𝟙 (E.Rb Q) = ∑ k, E.pr Q k ≫ E.inc Q k := biproduct.total.symm
  calc u ≫ f = u ≫ 𝟙 _ ≫ f := by rw [Category.id_comp]
    _ = _ := by
      rw [ht, Preadditive.sum_comp, Preadditive.comp_sum]
      simp only [Category.assoc]

theorem unitF_counit' (Q : E.C) (h : HalfBraiding Q) (u : Q ⟶ E.Rb Q) (f : E.Rb Q ⟶ Q)
    (hc : ∀ X : E.C, f ▷ X ≫ (h.β X).hom = E.bV Q X ≫ X ◁ f)
    (hf : E.uV Q ≫ f = 𝟙 _)
    (hu : ∀ k, u ≫ E.pr Q k = (ρ_ Q).inv ≫ Q ◁ η_ (E.S k) (E.S k)ᘁ ≫ (α_ _ _ _).inv ≫
      (h.β (E.S k)).hom ▷ (E.S k)ᘁ ≫ (α_ _ _ _).hom) :
    u ≫ f = (∑ k, E.dimS k ^ 2) • 𝟙 Q := by
  rw [comp_total, Finset.sum_smul]
  exact Finset.sum_congr rfl fun k _ => E.summand_formula' Q h u f hc hf k (hu k)

theorem unitF_counit (Z : Center E.C) (g : E.ind.obj Z.1 ⟶ Z) (hg : E.uV Z.1 ≫ g.f = 𝟙 _) :
    E.unitF Z ≫ g.f = (∑ k, E.dimS k ^ 2) • 𝟙 Z.1 :=
  E.unitF_counit' Z.1 Z.2 (E.unitF Z) g.f (fun X => g.comm X) hg
    (fun k => (congrArg (E.unitF Z ≫ ·) (E.endπ_S k Z.1).symm).trans (E.unitF_endπ Z _ _))

/-- **Every object of the centre is a retract of an induced object.** -/
theorem exists_retraction (Z : Center E.C) :
    ∃ r : E.ind.obj Z.1 ⟶ Z, E.unitZ Z ≫ r = 𝟙 Z := by
  obtain ⟨g, hg⟩ := E.PhiL_surjective Z.1 Z (𝟙 Z.1)
  refine ⟨(∑ k, E.dimS k ^ 2)⁻¹ • g, Center.Hom.ext ?_⟩
  have key : ∀ (Q : E.C) (u : Q ⟶ E.Rb Q) (f : E.Rb Q ⟶ Q),
      u ≫ f = (∑ k, E.dimS k ^ 2) • 𝟙 Q → u ≫ ((∑ k, E.dimS k ^ 2)⁻¹ • f) = 𝟙 Q := by
    intro Q u f h
    rw [Linear.comp_smul, h, smul_smul, inv_mul_cancel₀ E.globalDim_ne_zero', one_smul]
  exact key Z.1 (E.unitF Z) g.f (E.unitF_counit Z g hg)

end SphericalRealization

end AutoTQFT
