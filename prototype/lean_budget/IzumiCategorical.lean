import TraceDecomp
import AbstractIzumi
import InvertibleIndicator
import RankOneGram

/-!
# Izumi's representation theorem for pointed rank-one extensions (spherical form)

**Theorem** (`SphericalRealization.pointed_comm_of_irrational`). Let `E` be a spherical
realization of a rank-one extension `K ∪ {X}` whose integral part is pointed
(`N_{XX}^c = 1` for every `c ≠ X`), and assume that `d = dim X` is irrational. Then the group
`K` is abelian: `N_{ab}^m = N_{ba}^m` for all `a, b ≠ X`.

This is route step 5 (eq. (8)): for `c ∈ K` the "conjugation"
`γ_c : X ⊗ X ⟶ X ⊗ (c ⊗ X)  ≅ (X ⊗ c) ⊗ X ⟶ X ⊗ X` is built from the isomorphisms
`c ⊗ X ≅ X ≅ X ⊗ c`. The `γ_c` compose projectively like the group law; after normalising,
their actions on the Hom-spaces `Hom(h, X ⊗ X)` are a family of characters `χ_h` and a genuine
representation `U` of `K` on `Hom(X, X ⊗ X)`; the trace of `γ_c` vanishes for `c ≠ 1`
(partial trace through `Hom(𝟙, c) = 0`), which gives the character identity
`∑_h χ_h(c) + d · tr U(c) = d² δ_{c,1}`. The abstract argument `AbstractIzumi.izumi_comm`
then gives commutativity.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

attribute [local instance 2000] RightRigidCategory.rightDual

namespace IzumiCat

/-- The trace of a composition on a one-dimensional space is the product of the traces. -/
theorem trace_comp_of_finrank_one {M : Type*} [AddCommGroup M] [Module ℂ M]
    [FiniteDimensional ℂ M] (h : finrank ℂ M = 1) (A B : M →ₗ[ℂ] M) :
    LinearMap.trace ℂ M (A ∘ₗ B) = LinearMap.trace ℂ M A * LinearMap.trace ℂ M B := by
  have : Nontrivial M := Module.finrank_pos_iff (R := ℂ).mp (by rw [h]; exact one_pos)
  obtain ⟨v, hv⟩ := exists_ne (0 : M)
  have h1 := eq_trace_smul_of_finrank_eq_one h (A ∘ₗ B) v
  have h2 : (A ∘ₗ B) v = (LinearMap.trace ℂ M A * LinearMap.trace ℂ M B) • v := by
    rw [LinearMap.comp_apply, eq_trace_smul_of_finrank_eq_one h B v, map_smul,
      eq_trace_smul_of_finrank_eq_one h A v, smul_smul, mul_comm]
  rw [h1] at h2
  exact smul_left_injective ℂ hv h2

end IzumiCat

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}
  (E : SphericalRealization R) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

include E h hpt in
/-- In the pointed case the product of two elements of `K` is a single element of `K`. -/
theorem exists_prod_of_pointed {e c : ι} (he : e ≠ X) (hc : c ≠ X) :
    ∃ m, m ≠ X ∧ ∀ l, R.N e c l = if l = m then 1 else 0 := by
  have hmul := E.dimS_mul e c
  rw [E.dimS_eq_coeff h _ he, E.dimS_eq_coeff h _ hc, hpt _ he, hpt _ hc,
    ← Finset.sum_erase_add univ _ (mem_univ X), h.N_K_K_X he hc] at hmul
  have hsum : ∑ k ∈ univ.erase X, (R.N e c k : ℂ) * E.dimS k =
      ((∑ k ∈ univ.erase X, R.N e c k : ℕ) : ℂ) := by
    push_cast
    refine Finset.sum_congr rfl fun k hk => ?_
    rw [E.dimS_eq_coeff h _ (Finset.ne_of_mem_erase hk), hpt _ (Finset.ne_of_mem_erase hk)]
    simp
  rw [hsum] at hmul
  have hnat : ∑ k ∈ univ.erase X, R.N e c k = 1 := by
    have : ((∑ k ∈ univ.erase X, R.N e c k : ℕ) : ℂ) = 1 := by
      simpa using hmul.symm
    exact_mod_cast this
  obtain ⟨m, hm, hm0⟩ : ∃ m ∈ univ.erase X, R.N e c m ≠ 0 := by
    by_contra hcon
    simp only [not_exists, not_and, not_not] at hcon
    rw [Finset.sum_eq_zero hcon] at hnat
    exact absurd hnat (by norm_num)
  rw [← Finset.add_sum_erase _ _ hm] at hnat
  have hzero : ∀ k ∈ (univ.erase X).erase m, R.N e c k = 0 :=
    Finset.sum_eq_zero_iff.mp (by omega)
  refine ⟨m, Finset.ne_of_mem_erase hm, fun l => ?_⟩
  by_cases hl : l = m
  · simp only [hl, ↓reduceIte]; omega
  · simp only [hl, ↓reduceIte]
    by_cases hlX : l = X
    · rw [hlX, h.N_K_K_X he hc]
    · exact hzero l (Finset.mem_erase.mpr ⟨hl, Finset.mem_erase.mpr ⟨hlX, mem_univ _⟩⟩)

/-- `f : A ⟶ X` is a scalar multiple of any isomorphism `A ≅ X`. -/
theorem eq_smul_of_iso_to {A : E.C} (φ : A ≅ E.S X) (f : A ⟶ E.S X) :
    f = E.scS X (φ.inv ≫ f) • φ.hom := by
  conv_lhs => rw [← Category.id_comp f, ← φ.hom_inv_id, Category.assoc,
    ← E.scS_smul_id X (φ.inv ≫ f)]
  rw [Linear.comp_smul, Category.comp_id]

/-- `f : X ⟶ A` is a scalar multiple of any isomorphism `X ≅ A`. -/
theorem eq_smul_of_iso_from {A : E.C} (φ : E.S X ≅ A) (f : E.S X ⟶ A) :
    f = E.scS X (f ≫ φ.inv) • φ.hom := by
  conv_lhs => rw [← Category.comp_id f, ← φ.inv_hom_id, ← Category.assoc,
    ← E.scS_smul_id X (f ≫ φ.inv)]
  rw [Linear.smul_comp, Category.id_comp]

/-- The left absorption isomorphism `c ⊗ X ≅ X`. -/
def lIso (c : {c : ι // c ≠ X}) : E.S c.1 ⊗ E.S X ≅ E.S X :=
  (E.nonempty_iso_tensor_X h c.1 c.2 (hpt c.1 c.2)).some

/-- The right absorption isomorphism `X ⊗ c ≅ X`. -/
def rIso (c : {c : ι // c ≠ X}) : E.S X ⊗ E.S c.1 ≅ E.S X :=
  (E.toFusionRealization.nonempty_iso_of_N X c.1 X fun l => by
    rw [h.absorb_right c.1 c.2 l, hpt c.1 c.2]).some

/-- The conjugation `γ_c : X ⊗ X ⟶ X ⊗ X` (route eq. (8)). -/
def gam (c : {c : ι // c ≠ X}) : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X :=
  E.S X ◁ (E.lIso h hpt c).inv ≫ (α_ _ _ _).inv ≫ (E.rIso h hpt c).hom ▷ E.S X

/-- **Projective composition law** `γ_e ≫ γ_c = s · γ_m` whenever `e ⊗ c ≅ m`. -/
theorem gam_comp (e c m : {c : ι // c ≠ X}) (p : E.S e.1 ⊗ E.S c.1 ≅ E.S m.1) :
    ∃ s : ℂ, E.gam h hpt e ≫ E.gam h hpt c = s • E.gam h hpt m := by
  set Xo := E.S X
  set le := E.lIso h hpt e
  set lc := E.lIso h hpt c
  set lm := E.lIso h hpt m
  set re := E.rIso h hpt e
  set rc := E.rIso h hpt c
  set rm := E.rIso h hpt m
  have h1 : E.gam h hpt e ≫ E.gam h hpt c =
      Xo ◁ (le.inv ≫ E.S e.1 ◁ lc.inv ≫ (α_ _ _ _).inv) ≫ (α_ Xo _ Xo).inv ≫
        ((α_ _ _ _).inv ≫ re.hom ▷ E.S c.1 ≫ rc.hom) ▷ Xo := by
    simp only [gam, Category.assoc]
    rw [← whisker_exchange_assoc]
    monoidal
  have hΨ := E.eq_smul_of_iso_from (lm.symm ≪≫ whiskerRightIso p.symm Xo)
    (le.inv ≫ E.S e.1 ◁ lc.inv ≫ (α_ _ _ _).inv)
  have hΦ := E.eq_smul_of_iso_to (whiskerLeftIso Xo p ≪≫ rm)
    ((α_ _ _ _).inv ≫ re.hom ▷ E.S c.1 ≫ rc.hom)
  have key : Xo ◁ (lm.symm ≪≫ whiskerRightIso p.symm Xo).hom ≫ (α_ Xo _ Xo).inv ≫
      (whiskerLeftIso Xo p ≪≫ rm).hom ▷ Xo = E.gam h hpt m := by
    simp only [gam, Iso.trans_hom, Iso.symm_hom, whiskerRightIso_hom, whiskerLeftIso_hom,
      MonoidalCategory.whiskerLeft_comp, comp_whiskerRight, Category.assoc,
      associator_inv_naturality_middle_assoc]
    rw [← comp_whiskerRight_assoc, ← MonoidalCategory.whiskerLeft_comp, Iso.inv_hom_id,
      MonoidalCategory.whiskerLeft_id, id_whiskerRight, Category.id_comp]
  rw [h1, hΨ, hΦ]
  simp only [MonoidalLinear.whiskerLeft_smul, MonoidalLinear.smul_whiskerRight,
    Linear.comp_smul, Linear.smul_comp, smul_smul]
  rw [key]
  exact ⟨_, rfl⟩

/-- `Hom(𝟙, c) = 0` for `c ≠ 1`. -/
theorem hom_unit_S_eq_zero {c : ι} (hc : c ≠ R.unit) (f : 𝟙_ E.C ⟶ E.S c) : f = 0 := by
  obtain ⟨φ⟩ := E.unit_iso
  have h0 := E.hom_S_eq_zero (Ne.symm hc) (φ.hom ≫ f)
  rw [← Category.id_comp f, ← φ.inv_hom_id, Category.assoc, h0, Limits.comp_zero]

/-- **The conjugation is traceless away from the unit**: `tr(γ_c) = 0` for `c ≠ 1`
(partial trace over the right strand factors through `Hom(𝟙, c) = 0`). -/
theorem trR_gam_eq_zero (c : {c : ι // c ≠ X}) (hcu : c.1 ≠ R.unit) :
    trR (E.gam h hpt c) = 0 := by
  have hdec : E.S X ◁ (E.lIso h hpt c).inv ≫ (α_ (E.S X) (E.S c.1) (E.S X)).inv =
      (ρ_ (E.S X)).inv ▷ E.S X ≫ ((α_ (E.S X) (𝟙_ E.C) (E.S X)).hom ≫
        E.S X ◁ ((λ_ (E.S X)).hom ≫ (E.lIso h hpt c).inv) ≫
          (α_ (E.S X) (E.S c.1) (E.S X)).inv) := by
    monoidal
  rw [trR_ptrR, gam, ← Category.assoc, ptrR_comp_right, hdec, ptrR_comp_left, ptrR_whiskerLeft,
    E.hom_unit_S_eq_zero hcu (ptrR (E.S X) _)]
  simp [trR]

/-- The trace of `g ↦ g ≫ f` on `Hom(S_i, X ⊗ X)`. -/
def trH (i : ι) (f : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) : ℂ :=
  LinearMap.trace ℂ (E.S i ⟶ E.S X ⊗ E.S X) (Linear.rightComp ℂ (E.S i) f)

theorem rightComp_comp (i : ι) (f g : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    Linear.rightComp ℂ (E.S i) (f ≫ g) =
      Linear.rightComp ℂ (E.S i) g ∘ₗ Linear.rightComp ℂ (E.S i) f := by
  ext v; simp [Linear.rightComp]

theorem rightComp_smul (i : ι) (z : ℂ) (f : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    Linear.rightComp ℂ (E.S i) (z • f) = z • Linear.rightComp ℂ (E.S i) f := by
  ext v; simp [Linear.rightComp]

theorem trH_smul (i : ι) (z : ℂ) (f : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    E.trH i (z • f) = z * E.trH i f := by
  simp [trH, rightComp_smul]

include hpt in
theorem finrank_line {i : ι} (hi : i ≠ X) : finrank ℂ (E.S i ⟶ E.S X ⊗ E.S X) = 1 := by
  rw [← E.mult X X i, hpt i hi]

include hpt in
theorem trH_comp {i : ι} (hi : i ≠ X) (f g : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    E.trH i (f ≫ g) = E.trH i f * E.trH i g := by
  rw [trH, rightComp_comp, IzumiCat.trace_comp_of_finrank_one (E.finrank_line hpt hi), mul_comm]
  rfl

include hpt in
theorem trH_id {i : ι} (hi : i ≠ X) : E.trH i (𝟙 (E.S X ⊗ E.S X)) = 1 := by
  have : Linear.rightComp ℂ (E.S i) (𝟙 (E.S X ⊗ E.S X)) = LinearMap.id := by
    ext v; simp [Linear.rightComp]
  rw [trH, this, LinearMap.trace_id, E.finrank_line hpt hi]
  simp

include hpt in
theorem trH_ne_zero_of_epi {i : ι} (hi : i ≠ X) (f : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) [Mono f] :
    E.trH i f ≠ 0 := by
  have : Nontrivial (E.S i ⟶ E.S X ⊗ E.S X) :=
    Module.finrank_pos_iff (R := ℂ).mp (by rw [E.finrank_line hpt hi]; exact one_pos)
  obtain ⟨v, hv⟩ := exists_ne (0 : E.S i ⟶ E.S X ⊗ E.S X)
  intro h0
  have h1 := eq_trace_smul_of_finrank_eq_one (E.finrank_line hpt hi)
    (Linear.rightComp ℂ (E.S i) f) v
  rw [show LinearMap.trace ℂ _ (Linear.rightComp ℂ (E.S i) f) = E.trH i f from rfl, h0,
    zero_smul] at h1
  apply hv
  apply (cancel_mono f).1
  simpa [Linear.rightComp] using h1

/-- The product in the group `K` (pointed case). -/
def mu (e c : {c : ι // c ≠ X}) : {c : ι // c ≠ X} :=
  ⟨(E.exists_prod_of_pointed h hpt e.2 c.2).choose,
    (E.exists_prod_of_pointed h hpt e.2 c.2).choose_spec.1⟩

theorem N_mu (e c : {c : ι // c ≠ X}) (l : ι) :
    R.N e.1 c.1 l = if l = (E.mu h hpt e c).1 then 1 else 0 :=
  (E.exists_prod_of_pointed h hpt e.2 c.2).choose_spec.2 l

theorem mu_eq_of_N {e c m : {c : ι // c ≠ X}} (hm : R.N e.1 c.1 m.1 = 1) :
    E.mu h hpt e c = m := by
  rw [E.N_mu h hpt] at hm
  split_ifs at hm with h'
  exact Subtype.ext h'.symm

theorem mu_injective (e : {c : ι // c ≠ X}) : Function.Injective (E.mu h hpt e) := by
  intro c c' hcc'
  set d : {c : ι // c ≠ X} := ⟨R.dual e.1, h.dual_ne e.2⟩
  have h1 : R.N d.1 (E.mu h hpt e c).1 c.1 = 1 := by
    rw [← R.frob_left, E.N_mu h hpt]; simp
  have h2 : R.N d.1 (E.mu h hpt e c').1 c'.1 = 1 := by
    rw [← R.frob_left, E.N_mu h hpt]; simp
  rw [← hcc'] at h2
  rw [← E.mu_eq_of_N h hpt h1, ← E.mu_eq_of_N h hpt h2]

/-- The unit of `K`. -/
def uK : {c : ι // c ≠ X} := ⟨R.unit, h.ne_unit.symm⟩

theorem mu_unit_left (c : {c : ι // c ≠ X}) : E.mu h hpt (uK h) c = c :=
  E.mu_eq_of_N h hpt (by simp [uK, R.unit_left])

/-- The isomorphism `e ⊗ c ≅ e c`. -/
def pIso (e c : {c : ι // c ≠ X}) : E.S e.1 ⊗ E.S c.1 ≅ E.S (E.mu h hpt e c).1 :=
  (E.toFusionRealization.nonempty_iso_of_N e.1 c.1 _ (E.N_mu h hpt e c)).some

instance gam_isIso (c : {c : ι // c ≠ X}) : IsIso (E.gam h hpt c) := by
  unfold gam; infer_instance

/-- The normalised conjugation `γ'_c = χ_1(γ_c)⁻¹ γ_c`. -/
def gamN (c : {c : ι // c ≠ X}) : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X :=
  (E.trH R.unit (E.gam h hpt c))⁻¹ • E.gam h hpt c

theorem trH_unit_gam_ne_zero (c : {c : ι // c ≠ X}) : E.trH R.unit (E.gam h hpt c) ≠ 0 :=
  E.trH_ne_zero_of_epi hpt h.ne_unit.symm _

/-- **Genuine composition law** `γ'_e ≫ γ'_c = γ'_{ec}`. -/
theorem gamN_comp (e c : {c : ι // c ≠ X}) :
    E.gamN h hpt e ≫ E.gamN h hpt c = E.gamN h hpt (E.mu h hpt e c) := by
  obtain ⟨s, hs⟩ := E.gam_comp h hpt e c _ (E.pIso h hpt e c)
  have ht := congrArg (E.trH R.unit) hs
  rw [E.trH_comp hpt h.ne_unit.symm, E.trH_smul] at ht
  have he := E.trH_unit_gam_ne_zero h hpt e
  have hc := E.trH_unit_gam_ne_zero h hpt c
  have hm := E.trH_unit_gam_ne_zero h hpt (E.mu h hpt e c)
  simp only [gamN, Linear.smul_comp, Linear.comp_smul, smul_smul, hs]
  congr 1
  field_simp
  linear_combination -ht

theorem gamN_unit : E.gamN h hpt (uK h) = 𝟙 _ := by
  have hsq := E.gamN_comp h hpt (uK h) (uK h)
  rw [E.mu_unit_left] at hsq
  have ha := E.trH_unit_gam_ne_zero h hpt (uK h)
  have h2 : E.gam h hpt (uK h) ≫ E.gamN h hpt (uK h) = E.gam h hpt (uK h) ≫ 𝟙 _ := by
    have := hsq
    conv_lhs at this => rw [gamN, Linear.smul_comp]
    rw [Category.comp_id]
    conv_rhs at this => rw [gamN]
    exact smul_right_injective _ (inv_ne_zero ha) this
  exact (cancel_epi _).1 h2

/-- **The character identity** (route eq. (8), spherical form):
`∑_{h ∈ K} χ_h(c) + d · tr U(c) = d² δ_{c,1}`. -/
theorem character_identity (c : {c : ι // c ≠ X}) :
    ∑ k : {c : ι // c ≠ X}, E.trH k.1 (E.gamN h hpt c) +
        E.dimS X * E.trH X (E.gamN h hpt c) =
      if c = uK h then E.dimS X ^ 2 else 0 := by
  have hsum := E.sc_trR_eq_sum (E.S X ⊗ E.S X) (E.gamN h hpt c)
  rw [← Finset.add_sum_erase univ _ (mem_univ X)] at hsum
  have hK : ∑ i ∈ univ.erase X, E.dimS i *
        LinearMap.trace ℂ (E.S i ⟶ E.S X ⊗ E.S X) (Linear.rightComp ℂ (E.S i) (E.gamN h hpt c)) =
      ∑ k : {c : ι // c ≠ X}, E.trH k.1 (E.gamN h hpt c) := by
    rw [Finset.sum_subtype (univ.erase X) (p := fun i => i ≠ X) (by simp)]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [E.dimS_eq_coeff h _ k.2, hpt _ k.2]
    simp [trH]
  rw [hK] at hsum
  rw [add_comm, show E.trH X (E.gamN h hpt c) = LinearMap.trace ℂ _ _ from rfl, ← hsum]
  split_ifs with hc
  · subst hc
    rw [gamN_unit]
    show E.toFusionRealization.sc (dim (E.S X ⊗ E.S X)) = _
    rw [dim_tensor, FusionRealization.sc_comp, sq]
    rfl
  · have hcu : c.1 ≠ R.unit := fun h' => hc (Subtype.ext h')
    rw [gamN, trR_smul, E.trR_gam_eq_zero h hpt c hcu]
    simp

theorem chi_mul (k e c : {c : ι // c ≠ X}) :
    E.trH k.1 (E.gamN h hpt e) * E.trH k.1 (E.gamN h hpt c) =
      E.trH k.1 (E.gamN h hpt (E.mu h hpt e c)) := by
  rw [← E.trH_comp hpt k.2, E.gamN_comp]

theorem chi_ne_zero (k c : {c : ι // c ≠ X}) : E.trH k.1 (E.gamN h hpt c) ≠ 0 := by
  obtain ⟨c', hc'⟩ := Finite.surjective_of_injective (E.mu_injective h hpt c) (uK h)
  intro h0
  have := E.chi_mul h hpt k c c'
  rw [hc', gamN_unit, E.trH_id hpt k.2, h0, zero_mul] at this
  exact zero_ne_one this

theorem chi_unit (k : {c : ι // c ≠ X}) : E.trH k.1 (E.gamN h hpt (uK h)) = 1 := by
  rw [gamN_unit, E.trH_id hpt k.2]

theorem U_mul (e c : {c : ι // c ≠ X}) :
    Linear.rightComp ℂ (E.S X) (E.gamN h hpt c) ∘ₗ Linear.rightComp ℂ (E.S X) (E.gamN h hpt e) =
      Linear.rightComp ℂ (E.S X) (E.gamN h hpt (E.mu h hpt e c)) := by
  rw [← rightComp_comp, E.gamN_comp]

include h hpt in
theorem dim_quadratic_card :
    E.dimS X ^ 2 = (Fintype.card {c : ι // c ≠ X} : ℂ) + (R.rankOneKappa X : ℂ) * E.dimS X := by
  rw [Fintype.card_subtype, Finset.filter_ne',
    ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]
  exact E.dimS_X_quadratic h

/-- **Izumi's representation theorem, spherical form** (route step 5). In a spherical
realization of a rank-one extension with pointed integral part `K` and irrational `d = dim X`,
the group `K` is abelian. -/
theorem pointed_comm_of_irrational (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (a b m : ι) (ha : a ≠ X) (hb : b ≠ X) : R.N a b m = R.N b a m := by
  have hcomm := AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
    (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
    (E.character_identity h hpt) ⟨a, ha⟩ ⟨b, hb⟩
  rw [E.N_mu h hpt ⟨a, ha⟩ ⟨b, hb⟩, E.N_mu h hpt ⟨b, hb⟩ ⟨a, ha⟩, hcomm]

/-- **`A ≅ reg`** (route eq. (8)): the characters `χ_h` of the lines `Hom(h, X ⊗ X)` are all the
characters of `K`, each once: `∑_h χ_h(c) = N δ_{c,1}`. -/
theorem sum_chi_eq (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (c : {c : ι // c ≠ X}) :
    ∑ k : {c : ι // c ≠ X}, E.trH k.1 (E.gamN h hpt c) =
      if c = uK h then (R.rankOneN X : ℂ) else 0 := by
  rw [AbstractIzumi.izumi_column (E.mu_injective h hpt) (E.chi_mul h hpt)
    (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
    (E.character_identity h hpt) c, Fintype.card_subtype, Finset.filter_ne',
    ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]

/-- **`T ≅ (κ/N)·reg`** (route eq. (8)): the representation of `K` on `Hom(X, X ⊗ X)` has
character `κ δ_{c,1}`. -/
theorem trace_U_eq (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (c : {c : ι // c ≠ X}) :
    E.trH X (E.gamN h hpt c) = if c = uK h then (R.rankOneKappa X : ℂ) else 0 :=
  AbstractIzumi.izumi_trace (E.mu_injective h hpt) (E.chi_mul h hpt)
    (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
    (E.character_identity h hpt) c

end SphericalRealization

namespace CentreDataEven

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {E : SphericalRealization R}
  {X : ι} (D : CentreDataEven E X)

/-- **Route eq. (2) for every pointed `K`** (commutativity now proved, not assumed):
`∑_Z [F Z : c][F Z : e] = N δ_{c e} + 1` for `c, e ∈ K`, when `dim X` is irrational. -/
theorem gram_pointed (hD : D.IsGram) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    {c e : ι} (hc : c ≠ X) (he : e ≠ X) :
    ∑ z, D.mult z c * D.mult z e = (if c = e then R.rankOneN X else 0) + 1 :=
  D.gram_pointed_comm hD h hpt (E.pointed_comm_of_irrational h hpt hirr) hc he

/-- **Route eq. (3) for every pointed `K`**: `∑_Z a_Z ≤ N (N + 1)`. -/
theorem sum_a_le_pointed (hD : D.IsGram) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∑ z, ∑ c ∈ univ.erase X, D.mult z c ≤ R.rankOneN X * (R.rankOneN X + 1) :=
  D.sum_a_le_pointed_comm hD h hpt (E.pointed_comm_of_irrational h hpt hirr)

end CentreDataEven

end AutoTQFT

