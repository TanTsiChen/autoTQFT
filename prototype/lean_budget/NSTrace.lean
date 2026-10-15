import InducedTwistPow
import DimNeZero

/-!
# The Ng–Schauenburg trace formula

`dim C · ν_j(S i) = Tr(θ^j on I(S i)) = ∑_k θ_k^j · dim F(Z_k) · [F(Z_k) : S i]`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

section General

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

theorem twistPow_natural {Z Z' : Center C} (g : Z ⟶ Z') (n : ℕ) :
    g.f ≫ twistPow Z' n = twistPow Z n ≫ g.f := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [twistPow_succ, twistPow_succ, ← Category.assoc, ih, Category.assoc, twistMor_natural,
      Category.assoc]

/-- The twist powers as morphisms of the centre. -/
def twistPowC (Z : Center C) : ℕ → (Z ⟶ Z)
  | 0 => 𝟙 Z
  | n + 1 => twistPowC Z n ≫ twistCentre Z

theorem twistPowC_f (Z : Center C) (n : ℕ) : (twistPowC Z n).f = twistPow Z n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [twistPowC, Center.comp_f, ih, twistCentre_f]
    rfl

end General

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

theorem twistPow_scalar (Z : Center E.C) (c : ℂ) (hc : twistMor Z = c • 𝟙 Z.1) (n : ℕ) :
    twistPow Z n = c ^ n • 𝟙 Z.1 := by
  induction n with
  | zero => simp
  | succ n ih => rw [twistPow_succ, ih, hc, pow_succ, mul_smul, Linear.smul_comp,
      Category.id_comp]

theorem centre_sum_f {Y Z : Center E.C} {J : Type*} (s : Finset J) (g : J → (Y ⟶ Z)) :
    (∑ a ∈ s, g a).f = ∑ a ∈ s, (g a).f :=
  (Center.forget E.C).map_sum g s

/-- The unit of `I ⊣ F` followed by the counit of `F ⊣ I` is the identity. -/
theorem uV_cV (V : E.C) : E.uV V ≫ E.cV V = 𝟙 V := by
  have h1 : ∀ c' : E.S R.unit ⟶ 𝟙_ E.C, ∃ s : ℂ, c' = s • E.θ.hom := by
    intro c'
    obtain ⟨t, ht⟩ := E.hom_S_self R.unit (c' ≫ E.θ.inv)
    refine ⟨t, ?_⟩
    have : c' = (c' ≫ E.θ.inv) ≫ E.θ.hom := by simp
    rw [this, ht, Linear.smul_comp, Category.id_comp]
  have h2 : ∀ d' : 𝟙_ E.C ⟶ E.S R.unit, ∃ r : ℂ, d' = r • E.θ.inv := by
    intro d'
    obtain ⟨t, ht⟩ := E.hom_S_self R.unit (E.θ.hom ≫ d')
    refine ⟨t, ?_⟩
    have : d' = E.θ.inv ≫ (E.θ.hom ≫ d') := by simp
    rw [this, ht, Linear.comp_smul, Category.comp_id]
  have hO := E.Omega_one V (𝟙_ E.C) (𝟙_ E.C) E.θ.hom E.θ.inv E.θ.hom_inv_id h1 h2
  have hp : E.tU ≫ pmate (𝟙_ E.C) (E.S R.unit)ᘁ E.θ.inv = 𝟙 _ := by
    rw [tU, ← pmate_comp, Iso.inv_hom_id, pmate_id]
  rw [cV, ← Category.assoc, hO, eV]
  simp only [Category.assoc]
  rw [tri_comp_assoc, Iso.inv_hom_id, hp, tri_id, Category.id_comp]
  simp only [ι₀]
  monoidal

/-- **Indicators as traces of twists of induced objects.** -/
theorem globalDim_mul_fsInd (j : ℕ) (i : ι) :
    (∑ l, E.dimS l ^ 2) * E.fsInd j i =
      E.sc (trR (twistPow (E.ind.obj (E.S i)) j)) := by
  cases j with
  | zero =>
    have h := E.trace_ind_aux (E.S i) (𝟙 (E.Rb (E.S i))) (by rw [Rbmap_id]; simp)
    rw [Category.id_comp, uV_cV] at h
    exact h.symm
  | succ n =>
    have h := E.trace_ind_endo (E.S i) (twistPowC (E.ind.obj (E.S i)) (n + 1))
    rw [twistPowC_f, E.trace_unit_twistPow] at h
    rw [h]
    rfl

/-- `Hom(I V, Z) ≅ Hom(V, F Z)` as vector spaces. -/
theorem finrank_ind_hom (V : E.C) (Z : Center E.C) :
    Module.finrank ℂ (E.ind.obj V ⟶ Z) = Module.finrank ℂ (V ⟶ Z.1) :=
  (LinearEquiv.ofBijective (E.PhiL V Z) ⟨E.PhiL_injective V Z, E.PhiL_surjective V Z⟩).finrank_eq

/-- The dimension of an object as a sum over the labelled simples. -/
theorem sc_dimR_eq_sum (X : E.C) :
    E.sc (dimR X) = ∑ l, E.dimS l * (Module.finrank ℂ (E.S l ⟶ X) : ℂ) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp X
  have h := E.scalar_dim_eq_sum X m e
  change E.sc (dimR X) = _ at h
  rw [h]
  refine Finset.sum_congr rfl fun l _ => ?_
  rw [E.toFusionRealization.multiplicity_eq_finrank X m e l, mul_comm]

/-- **Trace of the twist powers on an object of the centre.** -/
theorem trace_twistPow_eq (n : ℕ) (Zs : Fin n → Center E.C) (θ : Fin n → ℂ)
    (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (Z : Center E.C) (j : ℕ) :
    E.sc (trR (twistPow Z j)) =
      ∑ k, θ k ^ j * E.sc (dimR (Zs k).1) * (Module.finrank ℂ (Z ⟶ Zs k) : ℂ) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  obtain ⟨N, f, hf, ⟨e⟩⟩ := E.centre_semisimple Z
  choose κ hκ using fun a => hcomplete (f a) (hf a)
  let u : ∀ a, f a ≅ Zs (κ a) := fun a => (hκ a).some
  let p : ∀ a, Z ⟶ Zs (κ a) := fun a => e.hom ≫ biproduct.π f a ≫ (u a).hom
  let q : ∀ a, Zs (κ a) ⟶ Z := fun a => (u a).inv ≫ biproduct.ι f a ≫ e.inv
  have htot : ∑ a, p a ≫ q a = 𝟙 Z := by
    simp only [p, q, Category.assoc, Iso.hom_inv_id_assoc]
    simp only [← Category.assoc, ← Preadditive.sum_comp]
    simp only [Category.assoc, ← Preadditive.comp_sum]
    rw [biproduct.total, Category.id_comp, Iso.hom_inv_id]
  have hqp : ∀ a, q a ≫ p a = 𝟙 _ := by
    intro a
    simp [p, q]
  have htr : trR (twistPow Z j) = ∑ a, trR (twistPow (Zs (κ a)) j) := by
    have h1 : twistPow Z j = ∑ a, (twistPow Z j ≫ (p a).f) ≫ (q a).f := by
      have hh := congrArg Center.Hom.f htot
      rw [centre_sum_f, Center.id_f] at hh
      calc twistPow Z j = twistPow Z j ≫ 𝟙 _ := (Category.comp_id _).symm
        _ = twistPow Z j ≫ ∑ a, (p a ≫ q a).f := by rw [hh]
        _ = _ := by rw [Preadditive.comp_sum]; simp only [Center.comp_f, Category.assoc]
    rw [h1, trR_sum]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [trR_comp, ← Category.assoc, twistPow_natural, Category.assoc, ← Center.comp_f,
      hqp, Center.id_f, Category.comp_id]
  have hfr : ∀ k, Module.finrank ℂ (Z ⟶ Zs k) = ∑ a, if κ a = k then 1 else 0 := by
    intro k
    rw [(Linear.homCongr ℂ e (Iso.refl (Zs k))).finrank_eq,
      (biproductHomLinearEquiv f (Zs k)).finrank_eq, Module.finrank_pi_fintype]
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [(Linear.homCongr ℂ (u a) (Iso.refl (Zs k))).finrank_eq]
    have := hsimple (κ a)
    have := hsimple k
    rw [finrank_hom_simple_simple ℂ (Zs (κ a)) (Zs k)]
    by_cases h : κ a = k
    · subst h
      simp
    · have : ¬ Nonempty (Zs (κ a) ≅ Zs k) := fun h' => h (hirr _ _ h')
      simp [h, this]
  rw [htr, E.sc_sum]
  simp only [hfr, Nat.cast_sum, Nat.cast_ite, Nat.cast_one, Nat.cast_zero, Finset.mul_sum,
    mul_ite, mul_one, mul_zero]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.sum_ite_eq, twistPow_scalar E _ _ (hθ (κ a)), trR_smul, E.sc_smul]
  simp only [Finset.mem_univ, ite_true]
  rfl

/-- **Ng–Schauenburg trace formula.** -/
theorem ns_trace' (n : ℕ) (Zs : Fin n → Center E.C) (θ : Fin n → ℂ)
    (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (j : ℕ) (i : ι) :
    (∑ l, E.dimS l ^ 2) * E.fsInd j i =
      ∑ k, θ k ^ j *
        (∑ l, E.dimS l * (Module.finrank ℂ (E.S l ⟶ (Zs k).1) : ℂ)) *
          (Module.finrank ℂ (E.S i ⟶ (Zs k).1) : ℂ) := by
  rw [globalDim_mul_fsInd, E.trace_twistPow_eq n Zs θ hsimple hirr hcomplete hθ]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [sc_dimR_eq_sum, finrank_ind_hom]

end SphericalRealization

end AutoTQFT
