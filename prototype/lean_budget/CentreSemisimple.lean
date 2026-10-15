import CentreRetract
import SemisimpleOfSplit

/-!
# Semisimplicity of the centre

Monomorphisms split in a fusion realization (Hom-pairings with the labelled simples are
nondegenerate). Induced objects of the centre are therefore injective, and every object of the
centre is a retract of an induced object (`exists_retraction`), so monomorphisms split in the
centre. Finite-dimensionality of endomorphism spaces then gives a decomposition into simples.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

attribute [local instance] Center.abelian Center.linear

/-- Finite biproducts in the centre (as in `CentreLayer1`). -/
noncomputable abbrev centreBiproducts' : HasFiniteBiproducts (Center E.C) :=
  Abelian.hasFiniteBiproducts

attribute [local instance] centreBiproducts'

/-! ### Monomorphisms split in `C` -/

section SplitC

variable (j : ι)

/-- The pairing `Hom(X, Sⱼ) × Hom(Sⱼ, X) ⟶ End(Sⱼ)`. -/
def pairL (X : E.C) : (X ⟶ E.S j) →ₗ[ℂ] ((E.S j ⟶ X) →ₗ[ℂ] (E.S j ⟶ E.S j)) :=
  LinearMap.mk₂ ℂ (fun v u => u ≫ v) (by intros; simp) (by intros; simp) (by intros; simp)
    (by intros; simp)

/-- The transposed pairing. -/
def pairR (X : E.C) : (E.S j ⟶ X) →ₗ[ℂ] ((X ⟶ E.S j) →ₗ[ℂ] (E.S j ⟶ E.S j)) :=
  LinearMap.mk₂ ℂ (fun u v => u ≫ v) (by intros; simp) (by intros; simp) (by intros; simp)
    (by intros; simp)

theorem pairL_injective (X : E.C) : Function.Injective (E.pairL j X) := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro v hv
  have hv' : ∀ u : E.S j ⟶ X, u ≫ v = 0 := fun u => LinearMap.congr_fun hv u
  rw [← Category.id_comp v, ← E.f_total X, Preadditive.sum_comp]
  refine Finset.sum_eq_zero fun p _ => ?_
  obtain ⟨i, a⟩ := p
  rw [Category.assoc]
  by_cases h : i = j
  · subst h
    rw [hv', comp_zero]
  · rw [E.hom_S_eq_zero h (E.fι X ⟨i, a⟩ ≫ v), comp_zero]

theorem pairR_injective (X : E.C) : Function.Injective (E.pairR j X) := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro u hu
  have hu' : ∀ v : X ⟶ E.S j, u ≫ v = 0 := fun v => LinearMap.congr_fun hu v
  rw [← Category.comp_id u, ← E.f_total X, Preadditive.comp_sum]
  refine Finset.sum_eq_zero fun p _ => ?_
  obtain ⟨i, a⟩ := p
  rw [← Category.assoc]
  by_cases h : i = j
  · subst h
    rw [hu', zero_comp]
  · rw [E.hom_S_eq_zero (Ne.symm h) (u ≫ E.fp X ⟨i, a⟩), zero_comp]

theorem finrank_hom_eq (X : E.C) :
    Module.finrank ℂ (X ⟶ E.S j) = Module.finrank ℂ (E.S j ⟶ X) := by
  have h1 := LinearMap.finrank_le_finrank_of_injective (E.pairL_injective j X)
  have h2 := LinearMap.finrank_le_finrank_of_injective (E.pairR_injective j X)
  rw [Module.finrank_linearMap, finrank_endomorphism_simple_eq_one ℂ (E.S j), mul_one] at h1 h2
  omega

theorem pairL_surjective (X : E.C) : Function.Surjective (E.pairL j X) := by
  have h := E.finrank_hom_eq j X
  refine (LinearMap.injective_iff_surjective_of_finrank_eq_finrank ?_).1 (E.pairL_injective j X)
  rw [Module.finrank_linearMap, finrank_endomorphism_simple_eq_one ℂ (E.S j), mul_one, h]

/-- The labelled simples are injective. -/
theorem extend_simple {A B : E.C} (m : A ⟶ B) [Mono m] (v₀ : A ⟶ E.S j) :
    ∃ v : B ⟶ E.S j, m ≫ v = v₀ := by
  let mstar : (E.S j ⟶ A) →ₗ[ℂ] (E.S j ⟶ B) := Linear.rightComp ℂ (E.S j) m
  have hinj : LinearMap.ker mstar = ⊥ := by
    rw [LinearMap.ker_eq_bot]
    intro a b hab
    exact (cancel_mono m).1 hab
  obtain ⟨g, hg⟩ := mstar.exists_leftInverse_of_injective hinj
  obtain ⟨v, hv⟩ := E.pairL_surjective j B ((E.pairL j A v₀) ∘ₗ g)
  refine ⟨v, E.pairL_injective j A (LinearMap.ext fun u => ?_)⟩
  have h1 := LinearMap.congr_fun hv (mstar u)
  have h2 := LinearMap.congr_fun hg u
  change u ≫ m ≫ v = u ≫ v₀
  change (u ≫ m) ≫ v = (E.pairL j A v₀) (g (mstar u)) at h1
  rw [Category.assoc] at h1
  rw [h1]
  change (E.pairL j A v₀) (g (mstar u)) = u ≫ v₀
  simp only [LinearMap.comp_apply, LinearMap.id_apply] at h2
  rw [h2]
  rfl

end SplitC

/-- Every monomorphism of a fusion realization splits. -/
theorem split_mono_C {A B : E.C} (m : A ⟶ B) [Mono m] : ∃ r : B ⟶ A, m ≫ r = 𝟙 A := by
  choose e he using fun p => E.extend_simple p.1 m (E.fp A p)
  refine ⟨∑ p, e p ≫ E.fι A p, ?_⟩
  rw [Preadditive.comp_sum, ← E.f_total A]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [← Category.assoc, he]

/-! ### Monomorphisms split in the centre -/

theorem extend_ind {A B : Center E.C} (m : A ⟶ B) [Mono m] (V : E.C) (a : A ⟶ E.ind.obj V) :
    ∃ b : B ⟶ E.ind.obj V, m ≫ b = a := by
  have := Center.mono_f m
  obtain ⟨r, hr⟩ := E.split_mono_C m.f
  refine ⟨E.adjFI.homEquiv B V (r ≫ (E.adjFI.homEquiv A V).symm a), ?_⟩
  rw [← Adjunction.homEquiv_naturality_left]
  change E.adjFI.homEquiv A V (m.f ≫ r ≫ (E.adjFI.homEquiv A V).symm a) = a
  have e : m.f ≫ r ≫ (E.adjFI.homEquiv A V).symm a = (E.adjFI.homEquiv A V).symm a :=
    (Category.assoc _ _ _).symm.trans ((congrArg (· ≫ _) hr).trans (Category.id_comp _))
  exact (congrArg _ e).trans (Equiv.apply_symm_apply _ _)

/-- Every monomorphism of the centre splits. -/
theorem split_mono_centre {A B : Center E.C} (m : A ⟶ B) [Mono m] :
    ∃ r : B ⟶ A, m ≫ r = 𝟙 A := by
  obtain ⟨ρ, hρ⟩ := E.exists_retraction A
  obtain ⟨b, hb⟩ := E.extend_ind m A.1 (E.unitZ A)
  exact ⟨b ≫ ρ, (Category.assoc _ _ _).symm.trans ((congrArg (· ≫ ρ) hb).trans hρ)⟩

theorem centre_hom_finiteDimensional' (Y Z : Center E.C) : FiniteDimensional ℂ (Y ⟶ Z) :=
  FiniteDimensional.of_injective ((Center.forget E.C).mapLinearMap ℂ (X := Y) (Y := Z))
    (fun _ _ h => Center.Hom.ext h)

/-! ### Decomposition into simples -/

theorem centre_semisimple' (Z : Center E.C) :
    ∃ (n : ℕ) (f : Fin n → Center E.C), (∀ k, Simple (f k)) ∧ Nonempty (Z ≅ ⨁ f) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional'
  have : HasBinaryBiproducts (Center E.C) := hasBinaryBiproducts_of_finite_biproducts _
  exact hasSimpleDecomp_of_split (fun m _ => E.split_mono_centre m) _ Z le_rfl

theorem exists_nonzero_to_ind (Z : Center E.C) [Simple Z] :
    ∃ (i : ι) (g : Z ⟶ E.ind.obj (E.S i)), g ≠ 0 := by
  have hZ1 : ∃ p, E.fp Z.1 p ≠ 0 := by
    by_contra hcon
    push Not at hcon
    apply Simple.not_isZero Z
    rw [IsZero.iff_id_eq_zero]
    apply Center.Hom.ext
    change 𝟙 Z.1 = 0
    rw [← E.f_total Z.1]
    exact Finset.sum_eq_zero fun p _ => by rw [hcon p, zero_comp]
  obtain ⟨p, hp⟩ := hZ1
  refine ⟨p.1, E.adjFI.homEquiv Z (E.S p.1) (E.fp Z.1 p), fun h => hp ?_⟩
  have := (E.adjFI.homEquiv Z (E.S p.1)).symm_apply_apply (E.fp Z.1 p)
  rw [h, Adjunction.homEquiv_counit, Functor.map_zero, zero_comp] at this
  exact this.symm

theorem iso_of_nonzero_to_biproduct (Z : Center E.C) [Simple Z] {n : ℕ}
    {f : Fin n → Center E.C} (hf : ∀ k, Simple (f k)) (φ : Z ⟶ ⨁ f) (hφ : φ ≠ 0) :
    ∃ k, Nonempty (Z ≅ f k) := by
  have : ∃ k, φ ≫ biproduct.π f k ≠ 0 := by
    by_contra hcon
    push Not at hcon
    exact hφ (biproduct.hom_ext _ _ fun k => by rw [hcon k, zero_comp])
  obtain ⟨k, hk⟩ := this
  haveI := hf k
  haveI := isIso_of_hom_simple hk
  exact ⟨k, ⟨asIso (φ ≫ biproduct.π f k)⟩⟩

theorem centre_finite_simples' :
    ∃ (n : ℕ) (S : Fin n → Center E.C), (∀ k, Simple (S k)) ∧
      (∀ k l, Nonempty (S k ≅ S l) → k = l) ∧
      ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ S k) := by
  classical
  choose m f hf e using fun i : ι => E.centre_semisimple' (E.ind.obj (E.S i))
  let T := Σ i, Fin (m i)
  let g : T → Center E.C := fun t => f t.1 t.2
  have cover : ∀ Z : Center E.C, Simple Z → ∃ t : T, Nonempty (Z ≅ g t) := by
    intro Z hZ
    obtain ⟨i, φ, hφ⟩ := E.exists_nonzero_to_ind Z
    obtain ⟨ei⟩ := e i
    have hφ' : φ ≫ ei.hom ≠ 0 := by
      intro h
      apply hφ
      rw [← Category.comp_id φ, ← ei.hom_inv_id, ← Category.assoc, h, zero_comp]
    obtain ⟨k, ⟨ek⟩⟩ := E.iso_of_nonzero_to_biproduct Z (hf i) _ hφ'
    exact ⟨⟨i, k⟩, ⟨ek⟩⟩
  let r : Setoid T :=
    { r := fun t t' => Nonempty (g t ≅ g t')
      iseqv := ⟨fun t => ⟨Iso.refl _⟩, fun ⟨a⟩ => ⟨a.symm⟩, fun ⟨a⟩ ⟨b⟩ => ⟨a ≪≫ b⟩⟩ }
  let σ := Fintype.equivFin (Quotient r)
  refine ⟨Fintype.card (Quotient r), fun k => g (σ.symm k).out, fun k => hf _ _, ?_, ?_⟩
  · intro k l hkl
    apply σ.symm.injective
    rw [← Quotient.out_eq (σ.symm k), ← Quotient.out_eq (σ.symm l)]
    exact Quotient.sound hkl
  · intro Z hZ
    obtain ⟨t, ⟨et⟩⟩ := cover Z hZ
    refine ⟨σ (Quotient.mk r t), ⟨et ≪≫ ?_⟩⟩
    show g t ≅ g (σ.symm (σ (Quotient.mk r t))).out
    rw [Equiv.symm_apply_apply]
    exact (Quotient.mk_out (s := r) t).some.symm

end SphericalRealization

end AutoTQFT
