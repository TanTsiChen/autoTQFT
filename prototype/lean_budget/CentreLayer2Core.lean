import CentreLayer1
import FSLinAlg
import FSRotation
import CentrePivotal

/-!
# Layer 2: Frobenius–Schur indicators, the twist of the centre, Ng–Schauenburg Thm 4.1

(Core part: every declaration of `CentreLayer2.lean` except `ns_formula`, moved here unchanged
so that `ns_formula` can be proved in `CentreLayer2.lean` from `CentreLayer2b.lean`, which
builds on these definitions.)

Target layer 2 of the construction of `CentreData` (see `Gaps.lean`, `GAPS_STATUS.md`).
Layer 1 (`CentreLayer1.lean`) made `Center E.C` a semisimple rigid `ℂ`-linear category with
finitely many simples and constructed the two-sided adjoint induction functor.

Definitions given here (they pin the targets and must not be changed):
* `tpow V n = V^{⊗n}` (right nested) and `tpowSuccIso : V^{⊗n} ⊗ V ≅ V ⊗ V^{⊗n}`;
* `fsRot`: the Ng–Schauenburg rotation
  `E_V^{(n)}(f) = (ev_V ⊗ id ⊗ j_V⁻¹) ∘ (id_{Vᘁ} ⊗ f ⊗ id_{Vᘁᘁ}) ∘ coev_{Vᘁ}`
  on `Hom(𝟙, V^{⊗n})`, `n ≥ 1`;
* `fsInd E n i`: the `n`-th Frobenius–Schur indicator of `S i`, the trace of `E^{(n)}` for
  `n ≥ 1`, and `ν₀ = dim` by convention (NS Prop. 4.5, eq. (4.4));
* `twistMor Z`: the ribbon twist of `Z = (X, β)` in the centre, the right partial trace of
  the half-braiding `β_X : X ⊗ X ≅ X ⊗ X`, `θ_Z = (id ⊗ ev')(β_X ⊗ id)(id ⊗ coev)`.

References: Ng–Schauenburg, *Frobenius–Schur indicators and exponents of spherical
categories* (Adv. Math. 2007), Def. 2.?/§4, Thm 4.1, Thm 5.5; *Higher Frobenius–Schur
indicators for pivotal categories*; Müger (centre is modular); Vafa / Anderson–Moore and
Etingof (twists are roots of unity).
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

/-! ### Tensor powers and the rotation -/

section General

variable {C : Type*} [Category C] [MonoidalCategory C]

/-- `V^{⊗n}`, right nested: `V^{⊗0} = 𝟙`, `V^{⊗(n+1)} = V ⊗ V^{⊗n}`. -/
def tpow (V : C) : ℕ → C
  | 0 => 𝟙_ C
  | n + 1 => V ⊗ tpow V n

/-- `V^{⊗n} ⊗ V ≅ V ⊗ V^{⊗n}` built from associators and unitors. -/
def tpowSuccIso (V : C) : ∀ n : ℕ, tpow V n ⊗ V ≅ V ⊗ tpow V n
  | 0 => λ_ V ≪≫ (ρ_ V).symm
  | n + 1 => α_ V (tpow V n) V ≪≫ whiskerLeftIso V (tpowSuccIso V n)

variable [RigidCategory C] [PivotalStructure C]

/-- The Ng–Schauenburg rotation `Hom(𝟙, V ⊗ T) → Hom(𝟙, T ⊗ V)`:
`f ↦ (ev_V ⊗ id_T ⊗ j_V⁻¹) ∘ (id_{Vᘁ} ⊗ f ⊗ id_{Vᘁᘁ}) ∘ coev_{Vᘁ}`. -/
def fsRot (V T : C) (f : 𝟙_ C ⟶ V ⊗ T) : 𝟙_ C ⟶ T ⊗ V :=
  η_ Vᘁ (Vᘁ : C)ᘁ ≫
    Vᘁ ◁ ((λ_ ((Vᘁ : C)ᘁ)).inv ≫ f ▷ (Vᘁ : C)ᘁ ≫ (α_ V T ((Vᘁ : C)ᘁ)).hom) ≫
    (α_ Vᘁ V (T ⊗ (Vᘁ : C)ᘁ)).inv ≫ ε_ V Vᘁ ▷ (T ⊗ (Vᘁ : C)ᘁ) ≫
    (λ_ (T ⊗ (Vᘁ : C)ᘁ)).hom ≫ T ◁ (piv V).inv

/-- The indicator endomorphism `E_V^{(n+1)}` of `Hom(𝟙, V^{⊗(n+1)})`. -/
def fsEnd (V : C) (n : ℕ) (f : 𝟙_ C ⟶ tpow V (n + 1)) : 𝟙_ C ⟶ tpow V (n + 1) :=
  fsRot V (tpow V n) f ≫ (tpowSuccIso V n).hom

/-- The twist of an object of the centre: the right partial trace of its half-braiding at
its own underlying object. -/
def twistMor (Z : Center C) : Z.1 ⟶ Z.1 :=
  (ρ_ Z.1).inv ≫ Z.1 ◁ η_ Z.1 Z.1ᘁ ≫ (α_ Z.1 Z.1 Z.1ᘁ).inv ≫ (Z.2.β Z.1).hom ▷ Z.1ᘁ ≫
    (α_ Z.1 Z.1 Z.1ᘁ).hom ≫ Z.1 ◁ ((piv Z.1).hom ▷ Z.1ᘁ ≫ ε_ Z.1ᘁ (Z.1ᘁ : C)ᘁ) ≫ (ρ_ Z.1).hom

end General

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- `E^{(n+1)}` is `ℂ`-linear. -/
noncomputable def fsEndLinear (V : E.C) (n : ℕ) :
    (𝟙_ E.C ⟶ tpow V (n + 1)) →ₗ[ℂ] (𝟙_ E.C ⟶ tpow V (n + 1)) where
  toFun := fsEnd V n
  map_add' f g := by
    have h : ∀ g₁ g₂ : 𝟙_ E.C ⟶ V ⊗ tpow V n,
        fsRot V (tpow V n) (g₁ + g₂) = fsRot V (tpow V n) g₁ + fsRot V (tpow V n) g₂ := by
      intro g₁ g₂
      simp [fsRot]
    exact (congrArg (· ≫ (tpowSuccIso V n).hom) (h f g)).trans (Preadditive.add_comp _ _ _ _ _ _)
  map_smul' c f := by
    have h : ∀ g : 𝟙_ E.C ⟶ V ⊗ tpow V n,
        fsRot V (tpow V n) (c • g) = c • fsRot V (tpow V n) g := by
      intro g
      simp [fsRot]
    exact (congrArg (· ≫ (tpowSuccIso V n).hom) (h f)).trans (Linear.smul_comp _ _ _ _ _ _)

/-- **Frobenius–Schur indicators** of the labelled simples: `ν₀ = dim` (convention, NS
eq. (4.4)) and `ν_{n+1}(S i) = Tr(E^{(n+1)}_{S i})`. -/
noncomputable def fsInd : ℕ → ι → ℂ
  | 0, i => E.dimS i
  | n + 1, i => LinearMap.trace ℂ _ (E.fsEndLinear (E.S i) n)

/-! ### Indicator values -/

/-- All indicators of the unit are one. -/
theorem fsInd_unit (n : ℕ) : E.fsInd n R.unit = 1 := by
  cases n with
  | zero => exact E.dimS_unit
  | succ n =>
    obtain ⟨u⟩ := E.unit_iso
    have key : ∀ m, ∃ e : 𝟙_ E.C ≅ tpow (E.S R.unit) m,
        (λ_ (𝟙_ E.C)).inv ≫ e.hom ▷ 𝟙_ E.C ≫ tpow (E.S R.unit) m ◁ u.inv ≫
            (tpowSuccIso (E.S R.unit) m).hom =
          (λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ e.hom := by
      intro m
      induction m with
      | zero =>
        refine ⟨Iso.refl _, ?_⟩
        change (λ_ (𝟙_ E.C)).inv ≫ 𝟙 (𝟙_ E.C) ▷ 𝟙_ E.C ≫ 𝟙_ E.C ◁ u.inv ≫
            ((λ_ _).hom ≫ (ρ_ _).inv) = (λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ 𝟙 _
        simp [unitors_equal]
      | succ m ih =>
        obtain ⟨e, hrel⟩ := ih
        refine ⟨(λ_ _).symm ≪≫ whiskerRightIso u.symm _ ≪≫ whiskerLeftIso _ e, ?_⟩
        change (λ_ (𝟙_ E.C)).inv ≫ ((λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ e.hom) ▷
            𝟙_ E.C ≫ (E.S R.unit ⊗ tpow (E.S R.unit) m) ◁ u.inv ≫
            ((α_ _ _ _).hom ≫ E.S R.unit ◁ (tpowSuccIso (E.S R.unit) m).hom) =
          (λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫
            E.S R.unit ◁ ((λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ e.hom)
        conv_rhs => rw [← hrel]
        monoidal
    obtain ⟨e, hrel⟩ := key n
    let w : 𝟙_ E.C ≅ tpow (E.S R.unit) (n + 1) :=
      (λ_ _).symm ≪≫ whiskerRightIso u.symm _ ≪≫ whiskerLeftIso _ e
    have hfin : Module.finrank ℂ (𝟙_ E.C ⟶ tpow (E.S R.unit) (n + 1)) = 1 := by
      have e' : (𝟙_ E.C ⟶ tpow (E.S R.unit) (n + 1)) ≃ₗ[ℂ] (𝟙_ E.C ⟶ 𝟙_ E.C) :=
        Linear.homCongr ℂ (Iso.refl _) w.symm
      rw [e'.finrank_eq]
      exact E.finrank_end_unit
    refine trace_eq_one_of_fixed hfin _ w.hom ?_ ?_
    · intro h0
      apply id_nonzero (𝟙_ E.C)
      rw [← w.hom_inv_id, h0, Limits.zero_comp]
    · change nsRot (E.S R.unit) (tpow (E.S R.unit) n)
          ((λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ e.hom) ≫
          (tpowSuccIso (E.S R.unit) n).hom =
        (λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ e.hom
      have h1 : (λ_ (𝟙_ E.C)).inv ≫ u.inv ▷ 𝟙_ E.C ≫ E.S R.unit ◁ e.hom =
          (u.inv ≫ (ρ_ _).inv) ≫ E.S R.unit ◁ e.hom := by
        rw [unitors_inv_equal, ← Category.assoc, ← rightUnitor_inv_naturality]
      rw [h1, nsRot_whiskerLeft, nsRot_unit_vec, ← h1, ← hrel]
      simp only [Category.assoc]
      rw [leftUnitor_inv_naturality_assoc, whisker_exchange_assoc]


/-- The first indicator of a nonunit simple is zero. -/
theorem fsInd_one (i : ι) (hi : i ≠ R.unit) : E.fsInd 1 i = 0 := by
  apply trace_eq_zero_of_finrank_eq_zero
  obtain ⟨u⟩ := E.unit_iso
  have e : (𝟙_ E.C ⟶ tpow (E.S i) (0 + 1)) ≃ₗ[ℂ] (E.S R.unit ⟶ E.S i) :=
    Linear.homCongr ℂ u.symm (ρ_ (E.S i))
  rw [e.finrank_eq, E.finrank_hom]
  simp [Ne.symm hi]

/-- The second indicator of a self-dual simple is `±1` (Frobenius–Schur theorem). -/
theorem fsInd_two_selfDual (i : ι) (hi : R.dual i = i) :
    E.fsInd 2 i = 1 ∨ E.fsInd 2 i = -1 := by
  obtain ⟨u⟩ := E.unit_iso
  obtain ⟨d⟩ := E.dual_iso i
  rw [hi] at d
  have hfin : Module.finrank ℂ (𝟙_ E.C ⟶ tpow (E.S i) (1 + 1)) = 1 := by
    have e : (𝟙_ E.C ⟶ tpow (E.S i) (1 + 1)) ≃ₗ[ℂ] (E.S R.unit ⟶ E.S i ⊗ E.S i) :=
      Linear.homCongr ℂ u.symm (whiskerLeftIso (E.S i) (ρ_ (E.S i)))
    rw [e.finrank_eq, ← E.mult, R.pairing]
    simp [hi]
  have hE : ∀ ψ : (E.S i)ᘁ ⟶ E.S i,
      E.fsEndLinear (E.S i) 1 (η_ (E.S i) (E.S i)ᘁ ≫ E.S i ◁ (ψ ≫ (ρ_ (E.S i)).inv)) =
        η_ (E.S i) (E.S i)ᘁ ≫ E.S i ◁ ((ψᘁ ≫ (piv (E.S i)).inv) ≫ (ρ_ (E.S i)).inv) :=
    fun ψ => nsEnd_two_coev (E.S i) ψ
  refine trace_eq_pm_one_of_sq hfin _
    (η_ (E.S i) (E.S i)ᘁ ≫ E.S i ◁ (d.inv ≫ (ρ_ (E.S i)).inv)) ?_ ?_
  · intro h0
    have h1 := coev_whisker_recover (d.inv ≫ (ρ_ (E.S i)).inv)
    change (η_ (E.S i) (E.S i)ᘁ ≫ E.S i ◁ (d.inv ≫ (ρ_ (E.S i)).inv)) = 0 at h0
    rw [h0] at h1
    simp only [MonoidalPreadditive.whiskerLeft_zero, Limits.zero_comp, Limits.comp_zero] at h1
    have h2 : 𝟙 (E.S i) = 0 := by
      have := congrArg (fun k => d.hom ≫ k ≫ (ρ_ (E.S i)).hom) h1
      simpa using this.symm
    exact id_nonzero (E.S i) h2
  · rw [hE]
    exact (hE _).trans (by rw [rightMate_piv_twice]; rfl)

/-- The second indicator of a non-self-dual simple is zero. -/
theorem fsInd_two_not_selfDual (i : ι) (hi : R.dual i ≠ i) : E.fsInd 2 i = 0 := by
  apply trace_eq_zero_of_finrank_eq_zero
  obtain ⟨u⟩ := E.unit_iso
  have e : (𝟙_ E.C ⟶ tpow (E.S i) (1 + 1)) ≃ₗ[ℂ] (E.S R.unit ⟶ E.S i ⊗ E.S i) :=
    Linear.homCongr ℂ u.symm (whiskerLeftIso (E.S i) (ρ_ (E.S i)))
  rw [e.finrank_eq, ← E.mult, R.pairing]
  simp [Ne.symm hi]

/-! ### The twist and Ng–Schauenburg Thm 4.1 -/

/-- The twist acts on a simple object of the centre by a scalar. -/
theorem twistMor_scalar (Z : Center E.C) (hZ : Simple Z) :
    ∃ c : ℂ, twistMor Z = c • 𝟙 Z.1 := by
  have := E.centre_hom_finiteDimensional Z Z
  obtain ⟨c, hc⟩ := endomorphism_simple_eq_smul_id ℂ (twistCentre Z)
  refine ⟨c, ?_⟩
  have h1 : twistMor Z = (twistCentre Z).f := (twistCentre_f Z).symm
  rw [h1, ← hc]
  simp


end SphericalRealization

end AutoTQFT
