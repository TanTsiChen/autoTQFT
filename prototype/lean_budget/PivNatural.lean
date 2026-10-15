import PivBalanced
import DimNeZero

/-!
# A natural balanced isomorphism with the double dual

For a fusion realization `E` we choose on every labelled simple a balanced isomorphism
`balIso i : S i ≅ (S i)ᘁᘁ` (rescaling an arbitrary one, which is possible because both traces
are nonzero scalars), and extend it through the chosen decompositions to an isomorphism
`ψ0 X : X ≅ Xᘁᘁ` for every object. By Schur's lemma `ψ0` is natural; it is balanced, and its
trace is nondegenerate. Consequently, for an involution `g` of `X`, `g ≫ ψ0` is balanced, and
conversely every balanced `ψ` differs from `ψ0` by an involution.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : FusionRealization R)

@[reassoc]
theorem dd_comp {X Y Z : E.C} (f : X ⟶ Y) (g : Y ⟶ Z) : dd (f ≫ g) = dd f ≫ dd g := by
  simp [dd, comp_rightAdjointMate]

theorem dd_id (X : E.C) : dd (𝟙 X) = 𝟙 _ := by simp [dd]

theorem dd_zero (X Y : E.C) : dd (0 : X ⟶ Y) = 0 := by
  simp only [dd, mate_eq_pmate, pmate_zero]

theorem dd_add {X Y : E.C} (f g : X ⟶ Y) : dd (f + g) = dd f + dd g := by
  simp only [dd, mate_eq_pmate, pmate_add]

theorem dd_sum {X Y : E.C} {J : Type*} (s : Finset J) (f : J → (X ⟶ Y)) :
    dd (∑ j ∈ s, f j) = ∑ j ∈ s, dd (f j) := by
  simp only [dd, mate_eq_pmate, pmate_sum]

theorem dd_smul {X Y : E.C} (z : ℂ) (f : X ⟶ Y) : dd (z • f) = z • dd f := by
  simp only [dd, mate_eq_pmate, pmate_smul]

theorem dd_neg {X Y : E.C} (f : X ⟶ Y) : dd (-f) = -dd f := by
  rw [eq_neg_iff_add_eq_zero, ← dd_add, neg_add_cancel, dd_zero]

/-- Every labelled simple is isomorphic to its double dual. -/
theorem nonempty_iso_dd (i : ι) : Nonempty (E.S i ≅ ((E.S i)ᘁ)ᘁ) := by
  obtain ⟨d1⟩ := E.dual_iso i
  obtain ⟨d2⟩ := E.dual_iso (R.dual i)
  exact ⟨eqToIso (by rw [R.dual_dual i]) ≪≫ d2 ≪≫ rightMateIso d1.symm⟩

instance simple_dual (i : ι) : Simple ((E.S i)ᘁ) := by
  obtain ⟨d⟩ := E.dual_iso i
  exact Simple.of_iso d.symm

theorem finrank_unit_hom_dual_tensor (i : ι) :
    Module.finrank ℂ (𝟙_ E.C ⟶ (E.S i)ᘁ ⊗ E.S i) = 1 := by
  obtain ⟨u⟩ := E.unit_iso
  obtain ⟨d⟩ := E.dual_iso i
  calc
    Module.finrank ℂ (𝟙_ E.C ⟶ (E.S i)ᘁ ⊗ E.S i) =
        Module.finrank ℂ (E.S R.unit ⟶ E.S (R.dual i) ⊗ E.S i) :=
      (Linear.homCongr ℂ u (d ⊗ᵢ Iso.refl (E.S i))).finrank_eq.symm
    _ = R.N (R.dual i) i R.unit := (E.mult _ i R.unit).symm
    _ = 1 := by simp [R.pairing, R.dual_dual]

theorem trRψ_ne_zero (i : ι) (b : E.S i ≅ ((E.S i)ᘁ)ᘁ) : trRψ b.hom (𝟙 (E.S i)) ≠ 0 := by
  have hcup : η_ (E.S i) (E.S i)ᘁ ≠ 0 :=
    coevaluation_ne_zero_of_id_ne_zero _ _ (id_nonzero (E.S i))
  have hcap : b.hom ▷ (E.S i)ᘁ ≫ ε_ (E.S i)ᘁ ((E.S i)ᘁ : E.C)ᘁ ≠ 0 := by
    intro h
    apply evaluation_ne_zero_of_id_ne_zero (E.S i)ᘁ ((E.S i)ᘁ : E.C)ᘁ (id_nonzero (E.S i)ᘁ)
    have hz := congrArg (fun f => b.inv ▷ (E.S i)ᘁ ≫ f) h
    simpa using hz
  have hcomp := E.comp_ne_zero_of_unit_finrank_eq_one
    (E.S i ⊗ (E.S i)ᘁ) (E.finrank_unit_hom_tensor_rightDual i) _ _ hcup hcap
  simpa only [trRψ, id_whiskerRight, Category.id_comp] using hcomp

theorem trLψ_ne_zero (i : ι) (b : E.S i ≅ ((E.S i)ᘁ)ᘁ) : trLψ b.inv (𝟙 (E.S i)) ≠ 0 := by
  have hcup : η_ (E.S i)ᘁ ((E.S i)ᘁ)ᘁ ≫ (E.S i)ᘁ ◁ b.inv ≠ 0 := by
    intro h
    apply coevaluation_ne_zero_of_id_ne_zero (E.S i)ᘁ ((E.S i)ᘁ)ᘁ (id_nonzero (E.S i)ᘁ)
    have hz := congrArg (fun f => f ≫ (E.S i)ᘁ ◁ b.hom) h
    simpa using hz
  have hcap : ε_ (E.S i) (E.S i)ᘁ ≠ 0 :=
    evaluation_ne_zero_of_id_ne_zero _ _ (id_nonzero (E.S i))
  have hcomp := E.comp_ne_zero_of_unit_finrank_eq_one
    ((E.S i)ᘁ ⊗ E.S i) (E.finrank_unit_hom_dual_tensor i) _ _ hcup hcap
  simpa only [trLψ, MonoidalCategory.whiskerLeft_id, Category.comp_id, Category.id_comp,
    Category.assoc] using hcomp

/-- Endomorphisms of a labelled simple are scalars. -/
theorem end_S_eq_smul (i : ι) (f : E.S i ⟶ E.S i) : ∃ c : ℂ, f = c • 𝟙 (E.S i) := by
  obtain ⟨c, hc⟩ := endomorphism_simple_eq_smul_id ℂ f
  exact ⟨c, hc.symm⟩

/-- The rescaled isomorphism `c • b`. -/
def smulIso {X Y : E.C} (b : X ≅ Y) (c : ℂ) (hc : c ≠ 0) : X ≅ Y where
  hom := c • b.hom
  inv := c⁻¹ • b.inv
  hom_inv_id := by simp [smul_smul, inv_mul_cancel₀ hc]
  inv_hom_id := by simp [smul_smul, mul_inv_cancel₀ hc]

theorem exists_balanced (i : ι) :
    ∃ a : E.S i ≅ ((E.S i)ᘁ)ᘁ, Balanced a ∧ trRψ a.hom (𝟙 (E.S i)) ≠ 0 := by
  obtain ⟨b⟩ := E.nonempty_iso_dd i
  set r := E.sc (trRψ b.hom (𝟙 (E.S i))) with hr
  set l := E.sc (trLψ b.inv (𝟙 (E.S i))) with hl
  have hr0 : r ≠ 0 := by
    intro h; apply E.trRψ_ne_zero i b
    rw [← E.smul_sc (trRψ b.hom _), ← hr, h, zero_smul]
  have hl0 : l ≠ 0 := by
    intro h; apply E.trLψ_ne_zero i b
    rw [← E.smul_sc (trLψ b.inv _), ← hl, h, zero_smul]
  obtain ⟨c, hc⟩ := IsAlgClosed.exists_pow_nat_eq (l / r) (n := 2) (by norm_num)
  have hc0 : c ≠ 0 := by
    rintro rfl
    simp only [ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow] at hc
    exact div_ne_zero hl0 hr0 hc.symm
  refine ⟨E.smulIso b c hc0, ?_, ?_⟩
  · intro f
    obtain ⟨s, rfl⟩ := E.end_S_eq_smul i f
    simp only [smulIso, trRψ_smul, trLψ_smul, trRψ_smul_left, trLψ_smul_left]
    rw [← E.smul_sc (trRψ b.hom _), ← E.smul_sc (trLψ b.inv _), ← hr, ← hl]
    simp only [smul_smul]
    have h2 : c ^ 2 * r = l := by rw [hc, div_mul_cancel₀ l hr0]
    have key : c * r = c⁻¹ * l := by
      rw [← h2, ← mul_assoc, pow_two, ← mul_assoc, inv_mul_cancel₀ hc0, one_mul]
    congr 1
    linear_combination s * key
  · simp only [smulIso, trRψ_smul_left]
    exact smul_ne_zero hc0 (E.trRψ_ne_zero i b)

/-- The chosen balanced isomorphism on a labelled simple. -/
def balIso (i : ι) : E.S i ≅ ((E.S i)ᘁ)ᘁ := (E.exists_balanced i).choose

theorem balIso_balanced (i : ι) : Balanced (E.balIso i) := (E.exists_balanced i).choose_spec.1

theorem balIso_trR_ne_zero (i : ι) : trRψ (E.balIso i).hom (𝟙 (E.S i)) ≠ 0 :=
  (E.exists_balanced i).choose_spec.2

/-- Schur's lemma for the chosen balanced isomorphisms. -/
theorem balIso_comm {i j : ι} (h : E.S i ⟶ E.S j) :
    h ≫ (E.balIso j).hom = (E.balIso i).hom ≫ dd h := by
  by_cases hij : i = j
  · subst hij
    obtain ⟨s, rfl⟩ := E.end_S_eq_smul i h
    rw [E.dd_smul, E.dd_id]
    simp
  · have h0 : h = 0 := by
      have : Module.finrank ℂ (E.S i ⟶ E.S j) = 0 := by rw [E.finrank_hom]; simp [hij]
      have := Module.finrank_zero_iff.mp this
      exact Subsingleton.elim _ _
    subst h0
    rw [E.dd_zero]
    simp

/-! ### Decompositions -/

/-- The chosen multiplicities. -/
def dM (X : E.C) : ι → ℕ := (E.decomp X).choose

/-- The chosen decomposition. -/
def dIso (X : E.C) : X ≅ ⨁ fun p : (Σ i, Fin (E.dM X i)) => E.S p.1 :=
  (E.decomp X).choose_spec.some

/-- The projections of the chosen decomposition. -/
def dP (X : E.C) (p : Σ i, Fin (E.dM X i)) : X ⟶ E.S p.1 :=
  (E.dIso X).hom ≫ biproduct.π (fun p : (Σ i, Fin (E.dM X i)) => E.S p.1) p

/-- The inclusions of the chosen decomposition. -/
def dI (X : E.C) (p : Σ i, Fin (E.dM X i)) : E.S p.1 ⟶ X :=
  biproduct.ι (fun p : (Σ i, Fin (E.dM X i)) => E.S p.1) p ≫ (E.dIso X).inv

@[reassoc (attr := simp)]
theorem dI_dP (X : E.C) (p : Σ i, Fin (E.dM X i)) : E.dI X p ≫ E.dP X p = 𝟙 _ := by
  simp [dI, dP]

theorem dI_dP_ne (X : E.C) {p q : Σ i, Fin (E.dM X i)} (h : p ≠ q) :
    E.dI X p ≫ E.dP X q = 0 := by
  simp [dI, dP, biproduct.ι_π_ne _ h]

theorem sum_dP_dI (X : E.C) : ∑ p, E.dP X p ≫ E.dI X p = 𝟙 X := by
  have : ∑ p, E.dP X p ≫ E.dI X p = (E.dIso X).hom ≫
      (∑ p, biproduct.π (fun p : (Σ i, Fin (E.dM X i)) => E.S p.1) p ≫
        biproduct.ι (fun p : (Σ i, Fin (E.dM X i)) => E.S p.1) p) ≫ (E.dIso X).inv := by
    simp only [dP, dI, Preadditive.comp_sum, Preadditive.sum_comp, Category.assoc]
  rw [this, biproduct.total]
  simp

theorem dI_dP_ne_assoc (X : E.C) {p q : Σ i, Fin (E.dM X i)} (h : p ≠ q) {Z : E.C}
    (k : E.S q.1 ⟶ Z) : E.dI X p ≫ E.dP X q ≫ k = 0 := by
  rw [← Category.assoc, E.dI_dP_ne X h, zero_comp]

/-- The natural balanced isomorphism with the double dual. -/
def ψ0 (X : E.C) : X ≅ (Xᘁ)ᘁ where
  hom := ∑ p, E.dP X p ≫ (E.balIso p.1).hom ≫ dd (E.dI X p)
  inv := ∑ p, dd (E.dP X p) ≫ (E.balIso p.1).inv ≫ E.dI X p
  hom_inv_id := by
    rw [Preadditive.sum_comp]
    simp_rw [Preadditive.comp_sum]
    rw [← E.sum_dP_dI X]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single p]
    · simp only [Category.assoc]
      rw [← E.dd_comp_assoc, dI_dP, E.dd_id]
      simp
    · intro q _ hq
      simp only [Category.assoc]
      rw [← E.dd_comp_assoc, E.dI_dP_ne X (Ne.symm hq), E.dd_zero]
      simp
    · simp
  inv_hom_id := by
    rw [Preadditive.sum_comp]
    simp_rw [Preadditive.comp_sum]
    have : ∑ p, dd (E.dP X p) ≫ dd (E.dI X p) = 𝟙 _ := by
      simp_rw [← E.dd_comp]
      rw [← E.dd_sum, E.sum_dP_dI, E.dd_id]
    rw [← this]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single p]
    · simp
    · intro q _ hq
      simp only [Category.assoc]
      rw [E.dI_dP_ne_assoc X (Ne.symm hq)]
      simp
    · simp

/-- Maps out of a labelled simple intertwine `balIso` and `ψ0`. -/
theorem from_S_comm {i : ι} {X : E.C} (h : E.S i ⟶ X) :
    h ≫ (E.ψ0 X).hom = (E.balIso i).hom ≫ dd h := by
  have hh : h = ∑ q, (h ≫ E.dP X q) ≫ E.dI X q := by
    simp_rw [Category.assoc]
    rw [← Preadditive.comp_sum, E.sum_dP_dI, Category.comp_id]
  simp only [ψ0, Preadditive.comp_sum]
  conv_rhs => rw [hh, E.dd_sum, Preadditive.comp_sum]
  refine Finset.sum_congr rfl fun q _ => ?_
  rw [← Category.assoc, ← Category.assoc, E.balIso_comm]
  simp only [E.dd_comp, Category.assoc]

theorem from_S_comm_inv {i : ι} {X : E.C} (h : E.S i ⟶ X) :
    dd h ≫ (E.ψ0 X).inv = (E.balIso i).inv ≫ h := by
  rw [Iso.comp_inv_eq, Category.assoc, E.from_S_comm, Iso.inv_hom_id_assoc]

/-- **Naturality of `ψ0`.** -/
theorem ψ0_natural {X Y : E.C} (f : X ⟶ Y) : f ≫ (E.ψ0 Y).hom = (E.ψ0 X).hom ≫ dd f := by
  have hf : f = ∑ p, E.dP X p ≫ (E.dI X p ≫ f) := by
    simp_rw [← Category.assoc]
    rw [← Preadditive.sum_comp, E.sum_dP_dI, Category.id_comp]
  have hR : (E.ψ0 X).hom ≫ dd f =
      ∑ p, E.dP X p ≫ ((E.balIso p.1).hom ≫ dd (E.dI X p ≫ f)) := by
    show (∑ p, E.dP X p ≫ (E.balIso p.1).hom ≫ dd (E.dI X p)) ≫ dd f = _
    rw [Preadditive.sum_comp]
    refine Finset.sum_congr rfl fun p _ => ?_
    simp only [E.dd_comp, Category.assoc]
  rw [hR]
  conv_lhs => rw [hf, Preadditive.sum_comp]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [Category.assoc, E.from_S_comm]

theorem ψ0_natural_inv {X Y : E.C} (f : X ⟶ Y) : dd f ≫ (E.ψ0 Y).inv = (E.ψ0 X).inv ≫ f := by
  rw [Iso.comp_inv_eq, Category.assoc, E.ψ0_natural, Iso.inv_hom_id_assoc]

/-- **`ψ0` is balanced.** -/
theorem ψ0_balanced (X : E.C) : Balanced (E.ψ0 X) := by
  intro f
  have hf : f = ∑ p, (f ≫ E.dP X p) ≫ E.dI X p := by
    simp_rw [Category.assoc]
    rw [← Preadditive.comp_sum, E.sum_dP_dI, Category.comp_id]
  rw [hf, trRψ_sum, trLψ_sum]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [trRψ_comp _ (E.balIso p.1).hom _ _ (E.from_S_comm _),
    trLψ_comp _ (E.balIso p.1).inv _ _ (E.from_S_comm_inv _), E.balIso_balanced]

/-- **Nondegeneracy of the trace of `ψ0`.** -/
theorem ψ0_nondegenerate {X : E.C} (h : X ⟶ X)
    (H : ∀ f : X ⟶ X, trRψ (E.ψ0 X).hom (f ≫ h) = 0) : h = 0 := by
  have hc : ∀ p q, E.dI X p ≫ h ≫ E.dP X q = 0 := by
    intro p q
    by_contra hne
    have := isIso_of_hom_simple hne
    have := H (E.dP X q ≫ inv (E.dI X p ≫ h ≫ E.dP X q) ≫ E.dI X p)
    rw [Category.assoc, Category.assoc,
      trRψ_comp _ (E.balIso q.1).hom _ _ (E.from_S_comm _)] at this
    apply E.balIso_trR_ne_zero q.1
    rw [← this]
    congr 1
    simp
  have hh : h = ∑ p, ∑ q, E.dP X p ≫ (E.dI X p ≫ h ≫ E.dP X q) ≫ E.dI X q := by
    conv_lhs => rw [← Category.id_comp h, ← Category.comp_id h, ← E.sum_dP_dI X]
    simp only [Preadditive.sum_comp, Preadditive.comp_sum, Category.assoc]
    rw [Finset.sum_comm]
  rw [hh]
  simp [hc]

/-- The isomorphism `g ≫ ψ0` for an involution `g`. -/
def gψ {X : E.C} (g : X ⟶ X) (hg : g ≫ g = 𝟙 X) : X ≅ (Xᘁ)ᘁ where
  hom := g ≫ (E.ψ0 X).hom
  inv := (E.ψ0 X).inv ≫ g
  hom_inv_id := by simp [hg]
  inv_hom_id := by simp [reassoc_of% hg]

theorem trRψ_gψ {X : E.C} (g f : X ⟶ X) :
    trRψ (g ≫ (E.ψ0 X).hom) f = trRψ (E.ψ0 X).hom (f ≫ g) := by
  simp [trRψ]

theorem trLψ_gψ {X : E.C} (g f : X ⟶ X) :
    trLψ ((E.ψ0 X).inv ≫ g) f = trLψ (E.ψ0 X).inv (g ≫ f) := by
  simp [trLψ]

/-- **For an involution `g`, `g ≫ ψ0` is balanced.** -/
theorem gψ_balanced {X : E.C} (g : X ⟶ X) (hg : g ≫ g = 𝟙 X) : Balanced (E.gψ g hg) := by
  intro f
  simp only [gψ]
  rw [trRψ_gψ, trLψ_gψ, ← E.ψ0_balanced X,
    trRψ_comp _ (E.ψ0 X).hom _ _ (E.ψ0_natural f)]

/-- **Every balanced isomorphism differs from `ψ0` by an involution.** -/
theorem invol_of_balanced {X : E.C} (ψ : X ≅ (Xᘁ)ᘁ) (hψ : Balanced ψ) :
    (ψ.hom ≫ (E.ψ0 X).inv) ≫ (ψ.hom ≫ (E.ψ0 X).inv) = 𝟙 X := by
  set g := ψ.hom ≫ (E.ψ0 X).inv with hgdef
  set gi := (E.ψ0 X).hom ≫ ψ.inv with hgidef
  have hgg : g ≫ gi = 𝟙 X := by simp [g, gi]
  have hψh : ψ.hom = g ≫ (E.ψ0 X).hom := by simp [g]
  have hψi : ψ.inv = (E.ψ0 X).inv ≫ gi := by simp [gi]
  have key : g = gi := by
    rw [← sub_eq_zero]
    apply E.ψ0_nondegenerate
    intro f
    have h1 := hψ f
    rw [hψh, hψi, trRψ_gψ, trLψ_gψ, ← E.ψ0_balanced X,
      trRψ_comp _ (E.ψ0 X).hom gi f (E.ψ0_natural f)] at h1
    rw [Preadditive.comp_sub, trRψ_sub, h1, sub_self]
  rw [key] at hgg ⊢
  calc gi ≫ gi = g ≫ gi := by rw [key]
    _ = 𝟙 X := by simp [g, gi]

/-- The unit comparison is balanced. -/
theorem ddu_balanced : Balanced (doubleDualUnitIso (C := E.C)) := by
  intro f
  rw [← E.smul_sc f, trRψ_smul, trLψ_smul, trRψ_ddu_id, trLψ_ddu_id]

end FusionRealization

end AutoTQFT
