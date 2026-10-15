import IzumiCategorical
import InducedTrace
import NSTrace

/-!
# `a_Z ≤ 2` for pointed `K` (categorical proof via idempotents of `End I(g)`)

Part 1: the algebra `End_{Z(C)}(I V)` through the adjunct `h(φ) = φ.f ≫ cV : Rb V ⟶ V`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The adjunct `h(φ) = φ.f ≫ cV` of an endomorphism of an induced object. -/
def hc {V : E.C} (φ : E.ind.obj V ⟶ E.ind.obj V) : E.Rb V ⟶ V :=
  (φ.f : E.Rb V ⟶ E.Rb V) ≫ E.cV V

theorem f_eq_aux {V : E.C} (f : E.Rb V ⟶ E.Rb V) (hf : f ≫ E.unitI V = E.unitI V ≫ E.Rbmap f) :
    f = E.unitI V ≫ E.Rbmap (f ≫ E.cV V) := by
  rw [Rbmap_comp, ← Category.assoc, ← hf, Category.assoc, E.unitI_Rbmap_cV, Category.comp_id]

theorem f_eq_unitI {V : E.C} (φ : E.ind.obj V ⟶ E.ind.obj V) :
    (φ.f : E.Rb V ⟶ E.Rb V) = E.unitI V ≫ E.Rbmap (E.hc φ) :=
  E.f_eq_aux φ.f (E.unitI_nat V φ)

theorem hc_comp_aux {V : E.C} (f g : E.Rb V ⟶ E.Rb V)
    (hf : f ≫ E.unitI V = E.unitI V ≫ E.Rbmap f) :
    (f ≫ g) ≫ E.cV V = E.unitI V ≫ E.Rbmap (f ≫ E.cV V) ≫ g ≫ E.cV V := by
  conv_lhs => rw [E.f_eq_aux f hf]
  simp only [Category.assoc]

theorem hc_comp {V : E.C} (φ ψ : E.ind.obj V ⟶ E.ind.obj V) :
    E.hc (φ ≫ ψ) = E.unitI V ≫ E.Rbmap (E.hc φ) ≫ E.hc ψ :=
  E.hc_comp_aux φ.f ψ.f (E.unitI_nat V φ)

theorem hc_injective {V : E.C} : Function.Injective (E.hc (V := V)) :=
  (E.adjL V V).injective

theorem hc_smul {V : E.C} (z : ℂ) (φ : E.ind.obj V ⟶ E.ind.obj V) :
    E.hc (z • φ) = z • E.hc φ := (E.adjL V V).map_smul z φ

theorem hc_add {V : E.C} (φ ψ : E.ind.obj V ⟶ E.ind.obj V) :
    E.hc (φ + ψ) = E.hc φ + E.hc ψ := (E.adjL V V).map_add φ ψ

theorem hc_sum {V : E.C} {J : Type*} (s : Finset J) (φ : J → (E.ind.obj V ⟶ E.ind.obj V)) :
    E.hc (∑ j ∈ s, φ j) = ∑ j ∈ s, E.hc (φ j) := map_sum (E.adjL V V) φ s

theorem hc_id (V : E.C) : E.hc (𝟙 (E.ind.obj V)) = E.cV V := Category.id_comp (E.cV V)

/-- The end projection at a product of simples with a simple product. -/
theorem endπ_of_iso {i j m : ι} (f : E.S i ⊗ E.S j ≅ E.S m) (V : E.C) :
    E.endπ (E.S i ⊗ E.S j) ((E.S j)ᘁ ⊗ (E.S i)ᘁ) V =
      E.pr V m ≫ tri f.inv V (pmate ((E.S j)ᘁ ⊗ (E.S i)ᘁ) (E.S m)ᘁ f.hom) := by
  calc _ = (E.endπ (E.S i ⊗ E.S j) ((E.S j)ᘁ ⊗ (E.S i)ᘁ) V ≫ tri f.hom V (𝟙 _)) ≫
        tri f.inv V (𝟙 _) := by
        rw [Category.assoc, tri_comp, f.hom_inv_id, Category.comp_id, tri_id, Category.comp_id]
    _ = _ := by
        rw [E.endπ_dinat _ _ (E.S m) (E.S m)ᘁ f.hom V, Category.assoc, tri_comp, E.endπ_S]
        simp

/-- **Product of supported adjuncts**: if `S_i ⊗ S_j ≅ S_m`, the product of an adjunct supported
at `j` with one supported at `i` is supported at `m`. -/
theorem star_pr {V : E.C} {i j m : ι} (f : E.S i ⊗ E.S j ≅ E.S m)
    (a : E.S j ⊗ V ⊗ (E.S j)ᘁ ⟶ V) (b : E.S i ⊗ V ⊗ (E.S i)ᘁ ⟶ V) :
    E.unitI V ≫ E.Rbmap (E.pr V j ≫ a) ≫ E.pr V i ≫ b =
      E.pr V m ≫ ((tri f.inv V (pmate ((E.S j)ᘁ ⊗ (E.S i)ᘁ) (E.S m)ᘁ f.hom) ⊗≫ 𝟙 _) ≫
        E.S i ◁ (a ▷ (E.S i)ᘁ) ≫ b) := by
  have h := E.unitI_endπ_endπ V (E.S i) (E.S i)ᘁ (E.S j) (E.S j)ᘁ
  rw [E.endπ_S, E.endπ_S, endπ_of_iso E f] at h
  calc _ = (E.unitI V ≫ E.pr (E.Rb V) i ≫ E.S i ◁ (E.pr V j ▷ (E.S i)ᘁ)) ≫
        E.S i ◁ (a ▷ (E.S i)ᘁ) ≫ b := by
        rw [← Category.assoc (E.Rbmap _), Rbmap_pr]
        simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
    _ = _ := by rw [h]; simp only [monoidalComp, Category.assoc]

/-- Support of an adjunct. -/
def Supp {V : E.C} (hh : E.Rb V ⟶ V) (m : ι) : Prop := ∀ l, l ≠ m → E.inc V l ≫ hh = 0

theorem eq_of_supp {V : E.C} {hh : E.Rb V ⟶ V} {m : ι} (hs : E.Supp hh m) :
    hh = E.pr V m ≫ E.inc V m ≫ hh := by
  conv_lhs => rw [← Category.id_comp hh, ← biproduct.total, Preadditive.sum_comp]
  rw [Finset.sum_eq_single m]
  · simp only [Category.assoc]
  · intro l _ hl; rw [Category.assoc, hs l hl, comp_zero]
  · simp

theorem supp_pr {V : E.C} (m : ι) (a : E.S m ⊗ V ⊗ (E.S m)ᘁ ⟶ V) : E.Supp (E.pr V m ≫ a) m := by
  intro l hl
  rw [← Category.assoc, biproduct.ι_π_ne _ hl, zero_comp]

/-- The counit `cV` is supported at the unit. -/
theorem supp_cV (V : E.C) : E.Supp (E.cV V) R.unit := by
  intro l hl
  have he : E.endπ (𝟙_ E.C) (𝟙_ E.C) V = E.pr V R.unit ≫
      tri E.θ.hom V (pmate (𝟙_ E.C) (E.S R.unit)ᘁ E.θ.inv) := by
    calc _ = (E.endπ (𝟙_ E.C) (𝟙_ E.C) V ≫ tri E.θ.inv V (𝟙 _)) ≫ tri E.θ.hom V (𝟙 _) := by
          rw [Category.assoc, tri_comp, E.θ.inv_hom_id, Category.comp_id, tri_id,
            Category.comp_id]
      _ = _ := by
          rw [E.endπ_dinat _ _ (E.S R.unit) (E.S R.unit)ᘁ E.θ.inv V, Category.assoc, tri_comp,
            E.endπ_S]
          simp
  rw [cV, he]
  simp only [Category.assoc]
  rw [← Category.assoc, show E.inc V l ≫ E.pr V R.unit = 0 from biproduct.ι_π_ne _ hl, zero_comp]

/-- The normalized trace `τ(φ) = tr(uV ≫ φ ≫ cV)`. -/
def tau {V : E.C} (φ : E.ind.obj V ⟶ E.ind.obj V) : ℂ := E.sc (trR (E.uV V ≫ φ.f ≫ E.cV V))

theorem tau_eq {V : E.C} (φ : E.ind.obj V ⟶ E.ind.obj V) :
    E.tau φ = E.sc (trR (E.eV V ≫ E.inc V R.unit ≫ E.hc φ)) := by
  simp [tau, hc, uV, Category.assoc]

theorem tau_eq_zero_of_supp {V : E.C} (φ : E.ind.obj V ⟶ E.ind.obj V) {m : ι} (hm : m ≠ R.unit)
    (hs : E.Supp (E.hc φ) m) : E.tau φ = 0 := by
  rw [tau_eq, hs _ (Ne.symm hm)]
  simp [trR]

/-! ### Part 2: the pointed case -/

section Pointed

variable {X : ι} (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

include h hpt in
theorem iso_of_N_eq_one {e c m : ι} (he : e ≠ X) (hc : c ≠ X) (hm : R.N e c m = 1) :
    Nonempty (E.S e ⊗ E.S c ≅ E.S m) := by
  obtain ⟨m', -, hN⟩ := E.exists_prod_of_pointed h hpt he hc
  have : m = m' := by
    by_contra hne
    simp [hN m, hne] at hm
  subst this
  exact E.toFusionRealization.nonempty_iso_of_N e c m hN

include h hpt in
theorem iso_dual_unit {x : ι} (hx : x ≠ X) : Nonempty (E.S x ⊗ (E.S x)ᘁ ≅ 𝟙_ E.C) := by
  obtain ⟨e1⟩ := E.iso_of_N_eq_one h hpt hx (h.dual_ne hx) (m := R.unit) (by rw [R.pairing]; simp)
  exact ⟨whiskerLeftIso _ (E.dual_iso x).some.symm ≪≫ e1 ≪≫ E.θ⟩

include h hpt in
/-- For `K` abelian, `x ⊗ g ⊗ x^∨ ≅ g`. -/
theorem iso_conj (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m) {x g : ι}
    (hx : x ≠ X) (hg : g ≠ X) : Nonempty (E.S x ⊗ E.S g ⊗ (E.S x)ᘁ ≅ E.S g) := by
  obtain ⟨m, -, hN⟩ := E.exists_prod_of_pointed h hpt hx hg
  obtain ⟨e1⟩ := E.toFusionRealization.nonempty_iso_of_N x g m hN
  obtain ⟨e2⟩ := E.toFusionRealization.nonempty_iso_of_N g x m
    (fun l => by rw [hcomm g x l hg hx]; exact hN l)
  obtain ⟨e3⟩ := E.iso_dual_unit h hpt hx
  exact ⟨(α_ _ _ _).symm ≪≫ whiskerRightIso (e1 ≪≫ e2.symm) _ ≪≫ α_ _ _ _ ≪≫
    whiskerLeftIso _ e3 ≪≫ ρ_ _⟩

include h hpt in
/-- `dim Hom(X ⊗ g ⊗ X^∨, g) = 1`. -/
theorem finrank_conj_X {g : ι} (hg : g ≠ X) :
    finrank ℂ (E.S X ⊗ E.S g ⊗ (E.S X)ᘁ ⟶ E.S g) = 1 := by
  have e1 : E.S X ⊗ E.S g ⊗ (E.S X)ᘁ ≅ E.S X ⊗ E.S X :=
    (α_ _ _ _).symm ≪≫ whiskerRightIso (E.rIso h hpt ⟨g, hg⟩) _ ≪≫
      whiskerLeftIso _ ((E.dual_iso X).some.symm ≪≫ eqToIso (by rw [h.self_dual]))
  rw [(Linear.homCongr ℂ e1 (Iso.refl _)).finrank_eq, E.finrank_hom_eq g, ← E.mult, hpt g hg]

theorem isIso_pmate {A B A' B' : E.C} [ExactPairing A A'] [ExactPairing B B'] (f : A ≅ B) :
    IsIso (pmate A' B' f.hom) :=
  ⟨⟨pmate B' A' f.inv, by rw [← pmate_comp, f.inv_hom_id, pmate_id],
    by rw [← pmate_comp, f.hom_inv_id, pmate_id]⟩⟩

instance isIso_tri {A A' B B' : E.C} (a : A ⟶ A') (V : E.C) (b : B ⟶ B') [IsIso a] [IsIso b] :
    IsIso (tri a V b) := by
  unfold tri; infer_instance

theorem ne_zero_of_isIso {A : E.C} {i : ι} (c : A ⟶ E.S i) [IsIso c] : c ≠ 0 := by
  intro h0
  apply E.id_S_ne_zero i
  exact (cancel_epi c).1 (by rw [Category.comp_id, comp_zero]; exact h0)

theorem hc_zero {V : E.C} : E.hc (0 : E.ind.obj V ⟶ E.ind.obj V) = 0 := (E.adjL V V).map_zero

theorem supp_smul {V : E.C} {hh : E.Rb V ⟶ V} {m : ι} (z : ℂ) (hs : E.Supp hh m) :
    E.Supp (z • hh) m := by
  intro l hl; rw [Linear.comp_smul, hs l hl, smul_zero]

variable (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m) (g : {c : ι // c ≠ X})

/-- The chosen isomorphism `x ⊗ g ⊗ x^∨ ≅ g`. -/
def conjIso (x : {c : ι // c ≠ X}) : E.S x.1 ⊗ E.S g.1 ⊗ (E.S x.1)ᘁ ≅ E.S g.1 :=
  (E.iso_conj h hpt hcomm x.2 g.2).some

/-- The basis element `T_x` of `End I(g)` supported at `x ∈ K`. -/
def Tm (x : {c : ι // c ≠ X}) : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1) :=
  (E.adjL (E.S g.1) (E.S g.1)).symm (E.pr (E.S g.1) x.1 ≫ (E.conjIso h hpt hcomm g x).hom)

theorem hc_Tm (x : {c : ι // c ≠ X}) :
    E.hc (E.Tm h hpt hcomm g x) = E.pr (E.S g.1) x.1 ≫ (E.conjIso h hpt hcomm g x).hom :=
  (E.adjL _ _).apply_symm_apply _

include h hpt in
theorem exists_omg : ∃ w : E.S X ⊗ E.S g.1 ⊗ (E.S X)ᘁ ⟶ E.S g.1, w ≠ 0 := by
  have : Nontrivial (E.S X ⊗ E.S g.1 ⊗ (E.S X)ᘁ ⟶ E.S g.1) :=
    Module.finrank_pos_iff (R := ℂ).mp (by rw [E.finrank_conj_X h hpt g.2]; exact one_pos)
  exact exists_ne 0

/-- A nonzero `X ⊗ g ⊗ X^∨ ⟶ g`. -/
def omg : E.S X ⊗ E.S g.1 ⊗ (E.S X)ᘁ ⟶ E.S g.1 := (E.exists_omg h hpt g).choose

/-- The element `Ω` of `End I(g)` supported at `X`. -/
def Om : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1) :=
  (E.adjL (E.S g.1) (E.S g.1)).symm (E.pr (E.S g.1) X ≫ E.omg h hpt g)

theorem hc_Om : E.hc (E.Om h hpt g) = E.pr (E.S g.1) X ≫ E.omg h hpt g :=
  (E.adjL _ _).apply_symm_apply _

theorem Om_ne_zero : E.Om h hpt g ≠ 0 := by
  intro h0
  have h1 := congrArg (fun φ => E.inc (E.S g.1) X ≫ E.hc φ) h0
  simp only [hc_Om, hc_zero, comp_zero, biproduct.ι_π_self_assoc] at h1
  exact (E.exists_omg h hpt g).choose_spec h1

theorem eq_smul_Tm (φ : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1)) (x : {c : ι // c ≠ X})
    (hs : E.Supp (E.hc φ) x.1) : ∃ s : ℂ, φ = s • E.Tm h hpt hcomm g x := by
  set e := E.conjIso h hpt hcomm g x
  obtain ⟨t, ht⟩ := E.hom_S_self g.1 (e.inv ≫ E.inc _ x.1 ≫ E.hc φ)
  refine ⟨t, E.hc_injective ?_⟩
  rw [E.hc_smul, hc_Tm, E.eq_of_supp hs]
  have : E.inc _ x.1 ≫ E.hc φ = t • e.hom := by
    calc _ = e.hom ≫ (e.inv ≫ E.inc _ x.1 ≫ E.hc φ) := by simp
      _ = _ := by rw [ht]; simp
  rw [this, Linear.comp_smul]

theorem eq_smul_Om (φ : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1))
    (hs : E.Supp (E.hc φ) X) : ∃ s : ℂ, φ = s • E.Om h hpt g := by
  obtain ⟨t, ht⟩ := (finrank_eq_one_iff_of_nonzero' (E.omg h hpt g)
    (E.exists_omg h hpt g).choose_spec).mp (E.finrank_conj_X h hpt g.2) (E.inc _ X ≫ E.hc φ)
  refine ⟨t, E.hc_injective ?_⟩
  rw [E.hc_smul, hc_Om, E.eq_of_supp hs, ← ht, Linear.comp_smul]

/-- `T_x T_y` is supported at `y x` and nonzero. -/
theorem Tm_comp_Tm (x y : {c : ι // c ≠ X}) :
    E.Supp (E.hc (E.Tm h hpt hcomm g x ≫ E.Tm h hpt hcomm g y)) (E.mu h hpt y x).1 ∧
      E.hc (E.Tm h hpt hcomm g x ≫ E.Tm h hpt hcomm g y) ≠ 0 := by
  rw [hc_comp, hc_Tm, hc_Tm, E.star_pr (E.pIso h hpt y x)]
  refine ⟨E.supp_pr _ _, ?_⟩
  intro h0
  have h1 := congrArg (fun φ => E.inc (E.S g.1) (E.mu h hpt y x).1 ≫ φ) h0
  simp only [comp_zero, biproduct.ι_π_self_assoc] at h1
  have := E.isIso_pmate (A' := (E.S x.1)ᘁ ⊗ (E.S y.1)ᘁ) (B' := (E.S (E.mu h hpt y x).1)ᘁ)
    (E.pIso h hpt y x)
  have i1 : IsIso (tri (E.pIso h hpt y x).inv (E.S g.1)
      (pmate ((E.S x.1)ᘁ ⊗ (E.S y.1)ᘁ) (E.S (E.mu h hpt y x).1)ᘁ (E.pIso h hpt y x).hom)) :=
    inferInstance
  have i2 : IsIso (tri (E.pIso h hpt y x).inv (E.S g.1)
      (pmate ((E.S x.1)ᘁ ⊗ (E.S y.1)ᘁ) (E.S (E.mu h hpt y x).1)ᘁ (E.pIso h hpt y x).hom) ⊗≫
        𝟙 (E.S y.1 ⊗ (E.S x.1 ⊗ E.S g.1 ⊗ (E.S x.1)ᘁ) ⊗ (E.S y.1)ᘁ)) := by
    unfold monoidalComp; infer_instance
  exact E.ne_zero_of_isIso _ h1

/-- `T_x Ω` is supported at `X`. -/
theorem Tm_comp_Om (x : {c : ι // c ≠ X}) :
    E.Supp (E.hc (E.Tm h hpt hcomm g x ≫ E.Om h hpt g)) X := by
  rw [hc_comp, hc_Tm, hc_Om, E.star_pr (E.rIso h hpt x)]
  exact E.supp_pr _ _

theorem cV_ne_zero (i : ι) : E.cV (E.S i) ≠ 0 := by
  intro h0
  apply E.id_S_ne_zero i
  rw [← E.uV_cV, h0, comp_zero]

theorem exists_lam (x y : {c : ι // c ≠ X}) : ∃ s : ℂ, s ≠ 0 ∧
    E.Tm h hpt hcomm g x ≫ E.Tm h hpt hcomm g y = s • E.Tm h hpt hcomm g (E.mu h hpt y x) := by
  obtain ⟨hs, hne⟩ := E.Tm_comp_Tm h hpt hcomm g x y
  obtain ⟨s, hs'⟩ := E.eq_smul_Tm h hpt hcomm g _ _ hs
  refine ⟨s, ?_, hs'⟩
  rintro rfl
  apply hne
  rw [hs', E.hc_smul, zero_smul]

theorem exists_mo (x : {c : ι // c ≠ X}) : ∃ s : ℂ,
    E.Tm h hpt hcomm g x ≫ E.Om h hpt g = s • E.Om h hpt g :=
  E.eq_smul_Om h hpt g _ (E.Tm_comp_Om h hpt hcomm g x)

theorem exists_s1 : ∃ s : ℂ, s ≠ 0 ∧ 𝟙 _ = s • E.Tm h hpt hcomm g (uK h) := by
  have hs : E.Supp (E.hc (𝟙 (E.ind.obj (E.S g.1)))) (uK h).1 := by
    rw [hc_id]; exact E.supp_cV _
  obtain ⟨s, hs'⟩ := E.eq_smul_Tm h hpt hcomm g _ (uK h) hs
  refine ⟨s, ?_, hs'⟩
  rintro rfl
  apply E.cV_ne_zero g.1
  rw [← hc_id, hs', E.hc_smul, zero_smul]

/-- The structure constants `T_x T_y = λ(x,y) T_{yx}`. -/
def lam (x y : {c : ι // c ≠ X}) : ℂ := (E.exists_lam h hpt hcomm g x y).choose

/-- `T_x Ω = μ(x) Ω`. -/
def mo (x : {c : ι // c ≠ X}) : ℂ := (E.exists_mo h hpt hcomm g x).choose

/-- `1 = s₁ T_1`. -/
def s1 : ℂ := (E.exists_s1 h hpt hcomm g).choose

theorem lam_spec (x y : {c : ι // c ≠ X}) :
    E.Tm h hpt hcomm g x ≫ E.Tm h hpt hcomm g y =
      E.lam h hpt hcomm g x y • E.Tm h hpt hcomm g (E.mu h hpt y x) :=
  (E.exists_lam h hpt hcomm g x y).choose_spec.2

theorem lam_ne_zero (x y : {c : ι // c ≠ X}) : E.lam h hpt hcomm g x y ≠ 0 :=
  (E.exists_lam h hpt hcomm g x y).choose_spec.1

theorem mo_spec (x : {c : ι // c ≠ X}) :
    E.Tm h hpt hcomm g x ≫ E.Om h hpt g = E.mo h hpt hcomm g x • E.Om h hpt g :=
  (E.exists_mo h hpt hcomm g x).choose_spec

theorem s1_ne_zero : E.s1 h hpt hcomm g ≠ 0 := (E.exists_s1 h hpt hcomm g).choose_spec.1

theorem Tm_uK : E.Tm h hpt hcomm g (uK h) = (E.s1 h hpt hcomm g)⁻¹ • 𝟙 _ := by
  rw [(E.exists_s1 h hpt hcomm g).choose_spec.2, smul_smul, s1, inv_mul_cancel₀
    (E.exists_s1 h hpt hcomm g).choose_spec.1, one_smul]

theorem Om_smul_inj {a b : ℂ} (hab : a • E.Om h hpt g = b • E.Om h hpt g) : a = b :=
  smul_left_injective ℂ (E.Om_ne_zero h hpt g) hab

theorem mo_mul (x y : {c : ι // c ≠ X}) :
    E.mo h hpt hcomm g x * E.mo h hpt hcomm g y =
      E.lam h hpt hcomm g x y * E.mo h hpt hcomm g (E.mu h hpt y x) := by
  apply E.Om_smul_inj h hpt g
  have e1 := congrArg (· ≫ E.Om h hpt g) (E.lam_spec h hpt hcomm g x y)
  simp only [Category.assoc, Linear.smul_comp, E.mo_spec, Linear.comp_smul, smul_smul] at e1
  rw [← e1]
  ring_nf

theorem mo_uK : E.mo h hpt hcomm g (uK h) = (E.s1 h hpt hcomm g)⁻¹ := by
  apply E.Om_smul_inj h hpt g
  rw [← E.mo_spec, Tm_uK, Linear.smul_comp, Category.id_comp]

theorem mo_ne_zero (x : {c : ι // c ≠ X}) : E.mo h hpt hcomm g x ≠ 0 := by
  obtain ⟨x', hx'⟩ := Finite.surjective_of_injective (E.mu_injective h hpt x) (uK h)
  have := E.mo_mul h hpt hcomm g x' x
  rw [hx', mo_uK] at this
  intro h0
  rw [h0, mul_zero] at this
  exact mul_ne_zero (E.lam_ne_zero h hpt hcomm g x' x) (inv_ne_zero (E.s1_ne_zero h hpt hcomm g))
    this.symm

/-- The normalised elements `U_x = μ(x)⁻¹ T_x`: a genuine representation of `K`. -/
def Ue (x : {c : ι // c ≠ X}) : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1) :=
  (E.mo h hpt hcomm g x)⁻¹ • E.Tm h hpt hcomm g x

theorem Ue_comp (x y : {c : ι // c ≠ X}) :
    E.Ue h hpt hcomm g x ≫ E.Ue h hpt hcomm g y = E.Ue h hpt hcomm g (E.mu h hpt y x) := by
  simp only [Ue, Linear.smul_comp, Linear.comp_smul, smul_smul, lam_spec]
  congr 1
  have h1 := E.mo_mul h hpt hcomm g x y
  have hx := E.mo_ne_zero h hpt hcomm g x
  have hy := E.mo_ne_zero h hpt hcomm g y
  have hm := E.mo_ne_zero h hpt hcomm g (E.mu h hpt y x)
  field_simp
  linear_combination -h1

theorem Ue_uK : E.Ue h hpt hcomm g (uK h) = 𝟙 _ := by
  rw [Ue, Tm_uK, mo_uK, smul_smul, inv_inv, mul_inv_cancel₀ (E.s1_ne_zero h hpt hcomm g),
    one_smul]

theorem supp_Ue (x : {c : ι // c ≠ X}) : E.Supp (E.hc (E.Ue h hpt hcomm g x)) x.1 := by
  rw [Ue, hc_smul, hc_Tm]
  exact E.supp_smul _ (E.supp_pr _ _)

/-! ### Part 4: the idempotents `P_k` and their traces -/

theorem mu_unit_right (c : {c : ι // c ≠ X}) : E.mu h hpt c (uK h) = c :=
  E.mu_eq_of_N h hpt (by simp [uK, R.unit_right])

theorem mu_bijective (y : {c : ι // c ≠ X}) : Function.Bijective (E.mu h hpt y) :=
  Finite.injective_iff_bijective.mp (E.mu_injective h hpt y)

omit h in
include hpt in
theorem card_K : (Fintype.card {c : ι // c ≠ X} : ℂ) = R.rankOneN X := by
  rw [Fintype.card_subtype, Finset.filter_ne',
    ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]

include h hpt in
theorem rankOneN_ne_zero : (R.rankOneN X : ℂ) ≠ 0 := by
  rw [← card_K hpt]; exact_mod_cast (Fintype.card_pos_iff.mpr ⟨uK h⟩).ne'

include hcomm in
theorem mu_comm (x y : {c : ι // c ≠ X}) : E.mu h hpt y x = E.mu h hpt x y :=
  E.mu_eq_of_N h hpt (by rw [hcomm y.1 x.1 _ y.2 x.2, E.N_mu h hpt]; simp)

/-- The character `χ_k` of `K` on the line `Hom(k, X ⊗ X)` (from the spherical Izumi theorem). -/
def chiK (k c : {c : ι // c ≠ X}) : ℂ := E.trH k.1 (E.gamN h hpt c)

/-- `S_k = ∑_x χ_k(x)⁻¹ U_x`. -/
def Sk (k : {c : ι // c ≠ X}) : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1) :=
  ∑ x, (E.chiK h hpt k x)⁻¹ • E.Ue h hpt hcomm g x

theorem Sk_sq (k : {c : ι // c ≠ X}) :
    E.Sk h hpt hcomm g k ≫ E.Sk h hpt hcomm g k =
      (Fintype.card {c : ι // c ≠ X} : ℂ) • E.Sk h hpt hcomm g k := by
  simp only [Sk, Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul,
    Ue_comp]
  have key : ∀ x, (E.chiK h hpt k x)⁻¹ • ∑ y, (E.chiK h hpt k y)⁻¹ •
      E.Ue h hpt hcomm g (E.mu h hpt x y) = ∑ z, (E.chiK h hpt k z)⁻¹ • E.Ue h hpt hcomm g z := by
    intro x
    rw [Finset.smul_sum]
    refine Fintype.sum_bijective (E.mu h hpt x) (E.mu_bijective h hpt x) _ _ fun y => ?_
    rw [smul_smul, chiK, chiK, chiK, ← E.chi_mul h hpt k x y, mul_inv]
  simp only [key, Finset.sum_const, Finset.card_univ]
  rw [Nat.cast_smul_eq_nsmul]

/-- The idempotent `P_k = N⁻¹ ∑_x χ_k(x)⁻¹ U_x` of `End I(g)`. -/
def Pk (k : {c : ι // c ≠ X}) : E.ind.obj (E.S g.1) ⟶ E.ind.obj (E.S g.1) :=
  (R.rankOneN X : ℂ)⁻¹ • E.Sk h hpt hcomm g k

theorem Pk_idem (k : {c : ι // c ≠ X}) :
    E.Pk h hpt hcomm g k ≫ E.Pk h hpt hcomm g k = E.Pk h hpt hcomm g k := by
  have hN := rankOneN_ne_zero h hpt
  rw [Pk, Linear.smul_comp, Linear.comp_smul, Sk_sq, card_K hpt, smul_smul, smul_smul]
  congr 1
  field_simp

/-- An inverse in `K`. -/
theorem exists_inv (x : {c : ι // c ≠ X}) : ∃ x', E.mu h hpt x x' = uK h :=
  Finite.surjective_of_injective (E.mu_injective h hpt x) (uK h)

theorem chiK_inv (k x x' : {c : ι // c ≠ X}) (hx : E.mu h hpt x x' = uK h) :
    (E.chiK h hpt k x)⁻¹ = E.chiK h hpt k x' := by
  have h1 := E.chi_mul h hpt k x x'
  rw [hx, E.chi_unit h hpt k] at h1
  rw [chiK, chiK]
  exact inv_eq_of_mul_eq_one_right h1

theorem sum_chiK_inv (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (x : {c : ι // c ≠ X}) :
    ∑ k, (E.chiK h hpt k x)⁻¹ = if x = uK h then (R.rankOneN X : ℂ) else 0 := by
  obtain ⟨x', hx'⟩ := E.exists_inv h hpt x
  simp only [E.chiK_inv h hpt _ x x' hx']
  have := E.sum_chi_eq h hpt hirr x'
  simp only [chiK]
  rw [this]
  have hiff : x' = uK h ↔ x = uK h := by
    constructor
    · rintro rfl; rw [← hx', E.mu_unit_right h hpt]
    · rintro rfl; rw [← hx', E.mu_unit_left h hpt]
  simp only [hiff]

theorem sum_Pk (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∑ k, E.Pk h hpt hcomm g k = 𝟙 _ := by
  have hN := rankOneN_ne_zero h hpt
  simp only [Pk, Sk, ← Finset.smul_sum]
  rw [Finset.sum_comm]
  simp only [← Finset.sum_smul, E.sum_chiK_inv h hpt hirr, ite_smul, zero_smul,
    Finset.sum_ite_eq', Finset.mem_univ, ite_true, Ue_uK, smul_smul, inv_mul_cancel₀ hN, one_smul]

/-! ### The trace `τ` -/

theorem tau_smul {V : E.C} (z : ℂ) (φ : E.ind.obj V ⟶ E.ind.obj V) :
    E.tau (z • φ) = z * E.tau φ := by
  rw [tau_eq, tau_eq, hc_smul, Linear.comp_smul, Linear.comp_smul, trR_smul, FusionRealization.sc_smul]

theorem tau_sum {V : E.C} {J : Type*} (s : Finset J) (φ : J → (E.ind.obj V ⟶ E.ind.obj V)) :
    E.tau (∑ j ∈ s, φ j) = ∑ j ∈ s, E.tau (φ j) := by
  simp only [tau_eq, hc_sum, Preadditive.comp_sum, trR_sum, FusionRealization.sc_sum]

theorem tau_id (i : ι) : E.tau (𝟙 (E.ind.obj (E.S i))) = E.dimS i := by
  rw [tau_eq, hc_id, ← Category.assoc, show E.eV (E.S i) ≫ E.inc (E.S i) R.unit = E.uV (E.S i)
    from rfl, E.uV_cV, E.sc_trR_S, (E.scS_eq_iff i _ 1).mpr (one_smul ℂ _).symm, one_mul]

theorem tau_Ue (x : {c : ι // c ≠ X}) :
    E.tau (E.Ue h hpt hcomm g x) = if x = uK h then 1 else 0 := by
  split_ifs with hx
  · rw [hx, Ue_uK, tau_id, E.dimS_eq_coeff h g.1 g.2, hpt g.1 g.2]; simp
  · exact E.tau_eq_zero_of_supp _ (fun h' => hx (Subtype.ext h')) (E.supp_Ue h hpt hcomm g x)

theorem tau_Pk (k : {c : ι // c ≠ X}) :
    E.tau (E.Pk h hpt hcomm g k) = (R.rankOneN X : ℂ)⁻¹ := by
  simp only [Pk, Sk, tau_smul, tau_sum, E.tau_Ue h hpt hcomm g, mul_ite, mul_one, mul_zero,
    Finset.sum_ite_eq', Finset.mem_univ, ite_true]
  rw [chiK, E.chi_unit h hpt k, inv_one, mul_one]

end Pointed

/-! ### Part 5: the dimension of an idempotent of `End I(V)` -/

theorem tau_dim_idem {V : E.C} (P : E.ind.obj V ⟶ E.ind.obj V) (hP : P ≫ P = P) :
    (∑ i, E.dimS i ^ 2) * E.tau P = ∑ c, E.dimS c *
      (finrank ℂ (LinearMap.range (Linear.rightComp ℂ (E.S c) P.f)) : ℂ) := by
  rw [tau, ← E.trace_ind_endo V P, E.sc_trR_eq_sum]
  refine Finset.sum_congr rfl fun c _ => ?_
  congr 1
  have hf : P.f ≫ P.f = P.f := congrArg Center.Hom.f hP
  have hidem : IsIdempotentElem (Linear.rightComp ℂ (E.S c) P.f) := by
    ext v; simp [Linear.rightComp, hf]
  rw [LinearMap.IsProj.trace (LinearMap.IsIdempotentElem.isProj_range _ hidem)]

/-- The rank of `v ↦ v ≫ P.f` on `Hom(S_c, F I(V))`. -/
def rk {V : E.C} (P : E.ind.obj V ⟶ E.ind.obj V) (c : ι) : ℕ :=
  finrank ℂ (LinearMap.range (Linear.rightComp ℂ (E.S c) P.f))

/-- **Ranks of an idempotent of trace `1/N`** (pointed `K`, irrational `d`): its integral part
has total multiplicity `2`, and its `X`-multiplicity is `κ/N`. -/
theorem ranks_of_tau {X : ι} (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {V : E.C} (P : E.ind.obj V ⟶ E.ind.obj V)
    (hP : P ≫ P = P) (hτ : E.tau P = (R.rankOneN X : ℂ)⁻¹) :
    ∑ c ∈ univ.erase X, E.rk P c = 2 ∧ R.rankOneN X * E.rk P X = R.rankOneKappa X := by
  have hN := rankOneN_ne_zero h hpt
  have h1 := E.tau_dim_idem P hP
  rw [hτ] at h1
  have hK : ∀ c ∈ univ.erase X, E.dimS c = 1 := fun c hc => by
    rw [E.dimS_eq_coeff h c (Finset.ne_of_mem_erase hc), hpt c (Finset.ne_of_mem_erase hc)]
    simp
  have hD : ∑ i, E.dimS i ^ 2 = R.rankOneN X + E.dimS X ^ 2 := by
    rw [← Finset.sum_erase_add _ _ (mem_univ X)]
    congr 1
    rw [Finset.sum_congr rfl fun c hc => by rw [hK c hc], FusionRingData.rankOneN]
    push_cast
    exact Finset.sum_congr rfl fun c hc => by rw [hpt c (Finset.ne_of_mem_erase hc)]; simp
  have hS : ∑ c, E.dimS c * (E.rk P c : ℂ) =
      ((∑ c ∈ univ.erase X, E.rk P c : ℕ) : ℂ) + E.dimS X * E.rk P X := by
    rw [← Finset.sum_erase_add _ _ (mem_univ X)]
    push_cast
    congr 1
    exact Finset.sum_congr rfl fun c hc => by rw [hK c hc, one_mul]
  change _ = ∑ c, E.dimS c * (E.rk P c : ℂ) at h1
  rw [hD, hS] at h1
  have hq := E.dimS_X_quadratic h
  set d := E.dimS X
  set A := ∑ c ∈ univ.erase X, E.rk P c
  have key : (R.rankOneN X : ℂ) * ((A : ℂ) - 2) =
      ((R.rankOneKappa X : ℂ) - R.rankOneN X * E.rk P X) * d := by
    field_simp at h1
    linear_combination hq - h1
  by_cases hk : (R.rankOneKappa X : ℂ) = R.rankOneN X * E.rk P X
  · rw [hk, sub_self, zero_mul, mul_eq_zero] at key
    refine ⟨?_, by exact_mod_cast hk.symm⟩
    rcases key with h0 | h0
    · exact absurd h0 hN
    · exact_mod_cast sub_eq_zero.mp h0
  · exfalso
    apply hirr
    have hk' : ((R.rankOneKappa X : ℂ) - R.rankOneN X * E.rk P X) ≠ 0 := sub_ne_zero.mpr hk
    have hd : d = (R.rankOneN X * ((A : ℂ) - 2)) /
        ((R.rankOneKappa X : ℂ) - R.rankOneN X * E.rk P X) := by
      rw [eq_div_iff hk']
      linear_combination (-1 : ℂ) * key
    refine ⟨(R.rankOneN X * ((A : ℚ) - 2)) / ((R.rankOneKappa X : ℚ) - R.rankOneN X * E.rk P X),
      ?_⟩
    rw [hd, eq_ratCast]
    push_cast
    ring

theorem rightComp_sub {A B C' : E.C} (f g : B ⟶ C') :
    Linear.rightComp ℂ A (f - g) = Linear.rightComp ℂ A f - Linear.rightComp ℂ A g := by
  ext v; simp [Linear.rightComp, Preadditive.comp_sub]

theorem rk_eq_trace {V : E.C} (P : E.ind.obj V ⟶ E.ind.obj V) (hP : P ≫ P = P) (c : ι) :
    LinearMap.trace ℂ _ (Linear.rightComp ℂ (E.S c) P.f) = (E.rk P c : ℂ) := by
  have hf : P.f ≫ P.f = P.f := congrArg Center.Hom.f hP
  have hidem : IsIdempotentElem (Linear.rightComp ℂ (E.S c) P.f) := by
    ext v; simp [Linear.rightComp, hf]
  rw [LinearMap.IsProj.trace (LinearMap.IsIdempotentElem.isProj_range _ hidem)]
  rfl

/-- **Splitting off a simple summand of an idempotent.** If `Z` is simple and `j : Z ⟶ I(V)` is a
nonzero map into the image of the idempotent `P`, then `P = Q + (retraction ≫ j)` with `Q` an
idempotent, so `rk_c(P) = rk_c(Q) + [F Z : c]` for every `c`. -/
theorem rk_split {V : E.C} (P : E.ind.obj V ⟶ E.ind.obj V) (hP : P ≫ P = P) (Z : Center E.C)
    [Simple Z] (j : Z ⟶ E.ind.obj V) (hj : j ≫ P = j) (hj0 : j ≠ 0) :
    ∃ Q : E.ind.obj V ⟶ E.ind.obj V, Q ≫ Q = Q ∧
      ∀ c, E.rk P c = E.rk Q c + finrank ℂ (E.S c ⟶ Z.1) := by
  have : Mono j := mono_of_nonzero_from_simple hj0
  obtain ⟨r, hr⟩ := E.split_mono_centre j
  set r' := P ≫ r
  have hjr : j ≫ r' = 𝟙 Z := by simp only [r', ← Category.assoc, hj, hr]
  have hPr : P ≫ r' = r' := by simp only [r', ← Category.assoc, hP]
  set Q := P - r' ≫ j
  have hQ : Q ≫ Q = Q := by
    simp only [Q, Preadditive.sub_comp, Preadditive.comp_sub, hP]
    rw [← Category.assoc P r' j, hPr, Category.assoc r' j P, hj, Category.assoc r' j,
      ← Category.assoc j r' j, hjr, Category.id_comp]
    abel
  refine ⟨Q, hQ, fun c => ?_⟩
  have hsplit : Linear.rightComp ℂ (E.S c) P.f = Linear.rightComp ℂ (E.S c) Q.f +
      Linear.rightComp ℂ (E.S c) j.f ∘ₗ Linear.rightComp ℂ (E.S c) r'.f := by
    have hQf : Q.f = P.f - r'.f ≫ j.f := rfl
    rw [hQf, rightComp_sub]
    ext v
    simp [Linear.rightComp]
  have hid : Linear.rightComp ℂ (E.S c) r'.f ∘ₗ Linear.rightComp ℂ (E.S c) j.f = LinearMap.id := by
    have h1 : j.f ≫ r'.f = 𝟙 _ := congrArg Center.Hom.f hjr
    ext v
    simp [Linear.rightComp, h1]
  have htr := congrArg (LinearMap.trace ℂ _) hsplit
  rw [map_add, LinearMap.trace_comp_comm', hid, LinearMap.trace_id, E.rk_eq_trace P hP,
    E.rk_eq_trace Q hQ] at htr
  exact_mod_cast htr

/-- An idempotent of `End I(S_i)` acting by zero on `Hom(S_i, F I(S_i))` is zero. -/
theorem eq_zero_of_rk_zero {i : ι} (Q : E.ind.obj (E.S i) ⟶ E.ind.obj (E.S i)) (h0 : E.rk Q i = 0) :
    Q = 0 := by
  have hb : LinearMap.range (Linear.rightComp ℂ (E.S i) Q.f) = ⊥ :=
    Submodule.finrank_eq_zero.mp h0
  have hz : Linear.rightComp ℂ (E.S i) Q.f = 0 := LinearMap.range_eq_bot.mp hb
  apply E.PhiL_injective (E.S i) _
  rw [map_zero]
  have := LinearMap.congr_fun hz (E.uV (E.S i))
  simp only [Linear.rightComp, LinearMap.coe_mk, AddHom.coe_mk] at this
  exact this

/-- **`a_Z ≤ 2`, and `a_Z = 2 ⇒ b_Z = k` (categorical, pointed `K`, irrational `d`).** For every
simple object `Z` of the Drinfeld centre whose forgetful image contains some `g ∈ K`, the integral
part `a_Z = ∑_{c ∈ K} [F Z : c]` is at most `2`, and if it equals `2` then `N [F Z : X] = κ`.

Proof: the idempotents `P_k = N⁻¹ ∑_x χ_k(x)⁻¹ U_x` of `End I(g)` sum to `1` and have trace `1/N`,
so each image has dimension `(dim C)/N = 2 + k d`, i.e. integral part `2` and `X`-part `k`; `Z`
embeds in one of them. -/
theorem centre_simple_a_le_two {X : ι} (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (Z : Center E.C) [Simple Z] (g : ι) (hg : g ≠ X) (hZg : finrank ℂ (E.S g ⟶ Z.1) ≠ 0) :
    ∑ c ∈ univ.erase X, finrank ℂ (E.S c ⟶ Z.1) ≤ 2 ∧
      (∑ c ∈ univ.erase X, finrank ℂ (E.S c ⟶ Z.1) = 2 →
        R.rankOneN X * finrank ℂ (E.S X ⟶ Z.1) = R.rankOneKappa X) := by
  have hcomm := E.pointed_comm_of_irrational h hpt hirr
  set gg : {c : ι // c ≠ X} := ⟨g, hg⟩
  -- a nonzero map `Z ⟶ I(g)`
  obtain ⟨v, hv⟩ : ∃ v : Z.1 ⟶ E.S g, v ≠ 0 := by
    have : Nontrivial (Z.1 ⟶ E.S g) := Module.finrank_pos_iff (R := ℂ).mp
      (by rw [E.finrank_hom_eq g]; exact Nat.pos_of_ne_zero hZg)
    exact exists_ne 0
  set j0 := (E.adjFI.homEquiv Z (E.S g)) v
  have hj0 : j0 ≠ 0 := by
    intro h0
    apply hv
    have := (E.adjFI.homEquiv Z (E.S g)).symm_apply_apply v
    rw [← this]
    change (E.adjFI.homEquiv Z (E.S g)).symm j0 = 0
    rw [h0, Adjunction.homEquiv_counit, Functor.map_zero]
    exact zero_comp
  -- `Z` lands in the image of some `P_k`
  obtain ⟨k, hk⟩ : ∃ k, j0 ≫ E.Pk h hpt hcomm gg k ≠ 0 := by
    by_contra hcon
    push Not at hcon
    apply hj0
    rw [← Category.comp_id j0, ← E.sum_Pk h hpt hcomm gg hirr, Preadditive.comp_sum]
    exact Finset.sum_eq_zero fun k _ => hcon k
  set P := E.Pk h hpt hcomm gg k
  have hP := E.Pk_idem h hpt hcomm gg k
  have hjP : (j0 ≫ P) ≫ P = j0 ≫ P := by rw [Category.assoc, hP]
  obtain ⟨Q, hQ, hsplit⟩ := E.rk_split P hP Z (j0 ≫ P) hjP hk
  obtain ⟨h2, hX⟩ := E.ranks_of_tau h hpt hirr P hP (E.tau_Pk h hpt hcomm gg k)
  have hle : ∀ c ∈ univ.erase X, finrank ℂ (E.S c ⟶ Z.1) ≤ E.rk P c := fun c _ => by
    rw [hsplit c]; omega
  refine ⟨h2 ▸ Finset.sum_le_sum hle, fun heq => ?_⟩
  have hall := (Finset.sum_eq_sum_iff_of_le hle).mp (heq.trans h2.symm)
  have hgQ : E.rk Q g = 0 := by
    have := hall g (Finset.mem_erase.mpr ⟨hg, mem_univ g⟩)
    have := hsplit g
    omega
  have hQ0 : Q = 0 := E.eq_zero_of_rk_zero Q hgQ
  have hXQ : E.rk Q X = 0 := by
    have hz : Linear.rightComp ℂ (E.S X) (0 : E.ind.obj (E.S gg.1) ⟶ E.ind.obj (E.S gg.1)).f = 0 := by
      ext v; simp [Linear.rightComp]
    rw [hQ0, rk, hz, LinearMap.range_zero, finrank_bot]
  rw [← hX, hsplit X, hXQ, zero_add]

end SphericalRealization

end AutoTQFT
