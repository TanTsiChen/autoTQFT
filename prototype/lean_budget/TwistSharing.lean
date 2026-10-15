import GaloisCentre
import IntegralPartCentre

/-!
# Twists of centre simples that meet the integral part

Research note 3 of `BUDGET_STATUS.md`, its twist statement.

Let `C` be a spherical realization of a rank-one extension `R(K, κ)` and `Z` an object of the
Drinfeld centre `Z(C)`. The underlying object splits as `F(Z) = Y ⊕ W` with `Y` supported on
`K = {c ≠ X}` and `W` a multiple of `X`. Since `c ⊗ X` and `X ⊗ c` are multiples of `X`, the
half-braiding of `Z` with objects of `K` preserves this splitting, so `Y` with the compressed
half-braiding is an object `Y_Z` of the centre `Z(K)` (`compressCentre`). The twist of `Z`
compresses to the twist of `Y_Z` (`twistMor_comp_of_compress`).

Main result (`twist_mem_integralPart_twists`): every simple `Z` of `Z(C)` with `a_Z > 0` has its
twist among the twists of the simples of `Z(K)`, hence of order built from primes dividing `N`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

/-! ### Compression of the twist (any pivotal category) -/

section General

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- **Compression of the twist.** If `p : F Z ⟶ Y` intertwines the half-braiding of `Z` at `Y`
with `γ`, then `θ_Z` compresses to the partial trace of `γ`. -/
theorem twistMor_comp_of_compress (Z : Center C) {Y : C} (p : Z.1 ⟶ Y)
    (γ : Y ⊗ Y ⟶ Y ⊗ Y) (hγ : (Z.2.β Y).hom ≫ Y ◁ p = p ▷ Y ≫ γ) :
    twistMor Z ≫ p = p ≫ ptrR Y γ := by
  rw [twistMor_eq_ptrR, ← ptrR_comp_right, ← Z.2.naturality p, ptrR_cyclic, hγ,
    ptrR_comp_left]

end General

/-! ### Compressed half-braidings on a full monoidal subcategory -/

section Compress

variable {C : Type*} [Category C] [MonoidalCategory C] (S : ObjectProperty C) [S.IsMonoidal]
  (Z : Center C) (Y : S.FullSubcategory) (i : Y.obj ⟶ Z.1) (p : Z.1 ⟶ Y.obj)
  (hip : i ≫ p = 𝟙 _)
  (hcomm : ∀ U : S.FullSubcategory,
    (Z.2.β U.obj).hom ≫ U.obj ◁ (p ≫ i) = (p ≫ i) ▷ U.obj ≫ (Z.2.β U.obj).hom)

include hcomm in
theorem compress_inv_comm (U : S.FullSubcategory) :
    (Z.2.β U.obj).inv ≫ (p ≫ i) ▷ U.obj = U.obj ◁ (p ≫ i) ≫ (Z.2.β U.obj).inv := by
  rw [Iso.inv_comp_eq, ← Category.assoc, hcomm U, Category.assoc, Iso.hom_inv_id,
    Category.comp_id]

/-- The compressed half-braiding isomorphism in `C`. -/
def compressIso (U : S.FullSubcategory) : Y.obj ⊗ U.obj ≅ U.obj ⊗ Y.obj where
  hom := i ▷ U.obj ≫ (Z.2.β U.obj).hom ≫ U.obj ◁ p
  inv := U.obj ◁ i ≫ (Z.2.β U.obj).inv ≫ p ▷ U.obj
  hom_inv_id := by
    have h1 : (Z.2.β U.obj).hom ≫ U.obj ◁ p ≫ U.obj ◁ i ≫ (Z.2.β U.obj).inv =
        (p ≫ i) ▷ U.obj := by
      rw [← Category.assoc (U.obj ◁ p), ← MonoidalCategory.whiskerLeft_comp,
        ← Category.assoc, hcomm U, Category.assoc, Iso.hom_inv_id, Category.comp_id]
    simp only [Category.assoc]
    rw [reassoc_of% h1, ← comp_whiskerRight, ← comp_whiskerRight]
    simp [reassoc_of% hip, hip]
  inv_hom_id := by
    have h1 : (Z.2.β U.obj).inv ≫ p ▷ U.obj ≫ i ▷ U.obj ≫ (Z.2.β U.obj).hom =
        U.obj ◁ (p ≫ i) := by
      rw [← Category.assoc (p ▷ U.obj), ← comp_whiskerRight, ← Category.assoc,
        compress_inv_comm S Z Y i p hcomm U, Category.assoc, Iso.inv_hom_id, Category.comp_id]
    simp only [Category.assoc]
    rw [reassoc_of% h1, ← MonoidalCategory.whiskerLeft_comp, ← MonoidalCategory.whiskerLeft_comp]
    simp [reassoc_of% hip, hip]

/-- **The compressed half-braiding** on `Y` in the full subcategory. -/
def compressHalfBraiding : HalfBraiding Y where
  β U := S.isoMk (compressIso S Z Y i p hip hcomm U)
  monoidal U U' := by
    apply ObjectProperty.hom_ext
    simp only [ObjectProperty.isoMk_hom, ObjectProperty.homMk_hom,
      ObjectProperty.FullSubcategory.comp_hom, compressIso]
    change i ▷ (U.obj ⊗ U'.obj) ≫ (Z.2.β (U.obj ⊗ U'.obj)).hom ≫ (U.obj ⊗ U'.obj) ◁ p =
      (α_ Y.obj U.obj U'.obj).inv ≫ (i ▷ U.obj ≫ (Z.2.β U.obj).hom ≫ U.obj ◁ p) ▷ U'.obj ≫
        (α_ U.obj Y.obj U'.obj).hom ≫
          U.obj ◁ (i ▷ U'.obj ≫ (Z.2.β U'.obj).hom ≫ U'.obj ◁ p) ≫
            (α_ U.obj U'.obj Y.obj).inv
    have h1 : (U.obj ◁ p) ▷ U'.obj ≫ (α_ U.obj Y.obj U'.obj).hom ≫ U.obj ◁ (i ▷ U'.obj) ≫
        U.obj ◁ (Z.2.β U'.obj).hom ≫ U.obj ◁ (U'.obj ◁ p) =
        (α_ U.obj Z.1 U'.obj).hom ≫ U.obj ◁ (Z.2.β U'.obj).hom ≫ U.obj ◁ (U'.obj ◁ p) := by
      rw [associator_naturality_middle_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
        ← comp_whiskerRight, ← MonoidalCategory.whiskerLeft_comp_assoc, ← hcomm U']
      simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
      rw [← MonoidalCategory.whiskerLeft_comp U.obj (U'.obj ◁ i) (U'.obj ◁ p),
        ← MonoidalCategory.whiskerLeft_comp U'.obj i p, hip]
      simp
    rw [Z.2.monoidal]
    simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
    rw [reassoc_of% h1, associator_inv_naturality_left_assoc,
      associator_inv_naturality_right]
  naturality {U U'} f := by
    apply ObjectProperty.hom_ext
    simp only [ObjectProperty.isoMk_hom, ObjectProperty.FullSubcategory.comp_hom, compressIso]
    change Y.obj ◁ f.hom ≫ i ▷ U'.obj ≫ (Z.2.β U'.obj).hom ≫ U'.obj ◁ p =
      (i ▷ U.obj ≫ (Z.2.β U.obj).hom ≫ U.obj ◁ p) ≫ f.hom ▷ Y.obj
    rw [whisker_exchange_assoc, Z.2.naturality_assoc, ← whisker_exchange]
    simp only [Category.assoc]

/-- The compressed object of the centre of the full subcategory. -/
def compressCentre : Center S.FullSubcategory := ⟨Y, compressHalfBraiding S Z Y i p hip hcomm⟩

theorem compressCentre_β_hom (U : S.FullSubcategory) :
    ((compressCentre S Z Y i p hip hcomm).2.β U).hom.hom =
      i ▷ U.obj ≫ (Z.2.β U.obj).hom ≫ U.obj ◁ p := rfl

end Compress

/-! ### The compressed twist in the supported subcategory -/

namespace SubSph

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {P : ι → Prop} [hP : Fact (R.IsSubring P)]

theorem twistMor_compress_hom (Z : Center E.C) (Y : (E.Supp P).FullSubcategory)
    (i : Y.obj ⟶ Z.1) (p : Z.1 ⟶ Y.obj) (hip : i ≫ p = 𝟙 _)
    (hcomm : ∀ U : (E.Supp P).FullSubcategory,
      (Z.2.β U.obj).hom ≫ U.obj ◁ (p ≫ i) = (p ≫ i) ▷ U.obj ≫ (Z.2.β U.obj).hom) :
    (twistMor (compressCentre (E.Supp P) Z Y i p hip hcomm)).hom =
      ptrR Y.obj (i ▷ Y.obj ≫ (Z.2.β Y.obj).hom ≫ Y.obj ◁ p) := by
  simp only [twistMor, ptrR, capR]
  simp [coev_hom, ev_hom, compressCentre_β_hom]
  erw [comp_whiskerRight, comp_whiskerRight]
  simp only [Category.assoc]
  erw [associator_naturality_middle_assoc]
  rfl

end SubSph

/-! ### The splitting `F(Z) = Y ⊕ W` for a rank-one extension -/

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- Morphisms between objects with disjoint supports vanish. -/
theorem hom_eq_zero_of_disjoint_supp (P1 P2 : ι → Prop) {A B : E.C} (hA : E.Supp P1 A)
    (hB : E.Supp P2 B) (hd : ∀ k, P1 k → ¬ P2 k) (f : A ⟶ B) : f = 0 := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp A
  have h0 : e.inv ≫ f = 0 := by
    refine biproduct.hom_ext' _ _ fun q => ?_
    rw [comp_zero]
    have hq : P1 q.1 := E.supp_label_of_decomp P1 hA m e q
    have hfr : finrank ℂ (E.S q.1 ⟶ B) = 0 := hB q.1 (hd q.1 hq)
    have : Subsingleton (E.S q.1 ⟶ B) := Module.finrank_zero_iff.mp hfr
    exact Subsingleton.elim _ _
  calc f = e.hom ≫ e.inv ≫ f := by simp
    _ = 0 := by rw [h0, comp_zero]

/-- Support of a tensor product from the fusion rules. -/
theorem supp_tensor_of_fusion (P1 P2 P3 : ι → Prop)
    (hN : ∀ i j k, P1 i → P2 j → ¬ P3 k → R.N i j k = 0) {A B : E.C}
    (hA : E.Supp P1 A) (hB : E.Supp P2 B) : E.Supp P3 (A ⊗ B) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp A
  obtain ⟨n, ⟨f⟩⟩ := E.decomp B
  apply E.supp_of_iso P3 ((e ⊗ᵢ f) ≪≫ rightDistributor _ _).symm
  apply E.supp_biproduct P3
  intro p
  apply E.supp_of_iso P3 (leftDistributor _ _).symm
  apply E.supp_biproduct P3
  intro q
  intro k hk
  rw [← E.mult]
  exact hN _ _ _ (E.supp_label_of_decomp P1 hA m e p) (E.supp_label_of_decomp P2 hB n f q) hk

/-- **The splitting** `V = Y ⊕ W` of an object into its `K`-part and its `X`-part. -/
theorem exists_split_X (X : ι) (V : E.C) :
    ∃ (Y W : E.C) (i : Y ⟶ V) (p : V ⟶ Y) (j : W ⟶ V) (q : V ⟶ W),
      E.Supp (fun c => c ≠ X) Y ∧ E.Supp (fun c => c = X) W ∧ i ≫ p = 𝟙 Y ∧
      p ≫ i + q ≫ j = 𝟙 V := by
  classical
  obtain ⟨m, ⟨e⟩⟩ := E.decomp V
  set f : (Σ i, Fin (m i)) → E.C := fun q => E.S q.1
  let PJ : (Σ i, Fin (m i)) → Prop := fun q => q.1 ≠ X
  let QJ : (Σ i, Fin (m i)) → Prop := fun q => ¬ (q.1 ≠ X)
  refine ⟨⨁ Subtype.restrict PJ f, ⨁ Subtype.restrict QJ f,
    biproduct.fromSubtype f PJ ≫ e.inv, e.hom ≫ biproduct.toSubtype f PJ,
    biproduct.fromSubtype f QJ ≫ e.inv, e.hom ≫ biproduct.toSubtype f QJ, ?_, ?_, ?_, ?_⟩
  · exact E.supp_biproduct _ _ fun q => E.supp_S _ q.2
  · exact E.supp_biproduct _ _ fun q => E.supp_S (fun c => c = X) (not_not.mp q.2)
  · simp
  · have htot : biproduct.toSubtype f PJ ≫ biproduct.fromSubtype f PJ +
        biproduct.toSubtype f QJ ≫ biproduct.fromSubtype f QJ = 𝟙 (⨁ f) := by
      refine biproduct.hom_ext _ _ fun q => ?_
      simp only [Preadditive.add_comp, Category.assoc, biproduct.fromSubtype_π,
        Category.id_comp]
      by_cases hq : PJ q
      · have hq' : ¬ QJ q := fun h => h hq
        simp [hq, hq']
      · have hq' : QJ q := hq
        simp [hq, hq']
    calc (e.hom ≫ biproduct.toSubtype f PJ) ≫ biproduct.fromSubtype f PJ ≫ e.inv +
          (e.hom ≫ biproduct.toSubtype f QJ) ≫ biproduct.fromSubtype f QJ ≫ e.inv =
          e.hom ≫ (biproduct.toSubtype f PJ ≫ biproduct.fromSubtype f PJ +
            biproduct.toSubtype f QJ ≫ biproduct.fromSubtype f QJ) ≫ e.inv := by
          simp only [Preadditive.add_comp, Preadditive.comp_add, Category.assoc]
      _ = 𝟙 V := by rw [htot, Category.id_comp, Iso.hom_inv_id]

/-- **The half-braiding preserves the splitting** on objects of `K`: `c ⊗ X` and `X ⊗ c` are
multiples of `X`, so no component of the half-braiding mixes the two parts. -/
theorem split_comm {X : ι} (h : R.IsRankOneExtension X) (Z : Center E.C) {Y W : E.C}
    (i : Y ⟶ Z.1) (p : Z.1 ⟶ Y) (j : W ⟶ Z.1) (q : Z.1 ⟶ W)
    (hY : E.Supp (fun c => c ≠ X) Y) (hW : E.Supp (fun c => c = X) W)
    (hpq : p ≫ i + q ≫ j = 𝟙 Z.1) (U : E.C) (hU : E.Supp (fun c => c ≠ X) U) :
    (Z.2.β U).hom ≫ U ◁ (p ≫ i) = (p ≫ i) ▷ U ≫ (Z.2.β U).hom := by
  have hsub := h.isSubring_compl
  have hWU : E.Supp (fun c => c = X) (W ⊗ U) := by
    refine E.supp_tensor_of_fusion (fun c => c = X) (fun c => c ≠ X) (fun c => c = X)
      (fun a b c ha hb hc => ?_) hW hU
    subst ha
    rw [h.absorb_right b hb c, if_neg hc]
  have hUW : E.Supp (fun c => c = X) (U ⊗ W) := by
    refine E.supp_tensor_of_fusion (fun c => c ≠ X) (fun c => c = X) (fun c => c = X)
      (fun a b c ha hb hc => ?_) hU hW
    subst hb
    exact h.absorb_left_off a ha c hc
  have z1 : j ▷ U ≫ (Z.2.β U).hom ≫ U ◁ p = 0 :=
    E.hom_eq_zero_of_disjoint_supp (fun c => c = X) (fun c => c ≠ X) hWU
      (E.supp_tensor _ hsub hU hY) (fun k h1 h2 => h2 h1) _
  have z2 : i ▷ U ≫ (Z.2.β U).hom ≫ U ◁ q = 0 :=
    E.hom_eq_zero_of_disjoint_supp (fun c => c ≠ X) (fun c => c = X)
      (E.supp_tensor _ hsub hY hU) hUW (fun k h1 h2 => h1 h2) _
  have e1 : (Z.2.β U).hom ≫ U ◁ (p ≫ i) =
      (p ≫ i) ▷ U ≫ (Z.2.β U).hom ≫ U ◁ (p ≫ i) := by
    have : (Z.2.β U).hom ≫ U ◁ (p ≫ i) = (p ≫ i + q ≫ j) ▷ U ≫ (Z.2.β U).hom ≫ U ◁ (p ≫ i) := by
      rw [hpq, id_whiskerRight, Category.id_comp]
    refine this.trans ?_
    rw [MonoidalPreadditive.add_whiskerRight, Preadditive.add_comp]
    have : (q ≫ j) ▷ U ≫ (Z.2.β U).hom ≫ U ◁ (p ≫ i) =
        q ▷ U ≫ (j ▷ U ≫ (Z.2.β U).hom ≫ U ◁ p) ≫ U ◁ i := by
      simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
    rw [this, z1, zero_comp, comp_zero, add_zero]
  have e2 : (p ≫ i) ▷ U ≫ (Z.2.β U).hom =
      (p ≫ i) ▷ U ≫ (Z.2.β U).hom ≫ U ◁ (p ≫ i) := by
    have : (p ≫ i) ▷ U ≫ (Z.2.β U).hom =
        (p ≫ i) ▷ U ≫ (Z.2.β U).hom ≫ U ◁ (p ≫ i + q ≫ j) := by
      rw [hpq, MonoidalCategory.whiskerLeft_id, Category.comp_id]
    refine this.trans ?_
    rw [MonoidalPreadditive.whiskerLeft_add, Preadditive.comp_add, Preadditive.comp_add]
    have : (p ≫ i) ▷ U ≫ (Z.2.β U).hom ≫ U ◁ (q ≫ j) =
        p ▷ U ≫ (i ▷ U ≫ (Z.2.β U).hom ≫ U ◁ q) ≫ U ◁ j := by
      simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
    rw [this, z2, zero_comp, comp_zero, add_zero]
  rw [e1, e2]

/-- **The compressed twist is scalar**: for a centre object `Z` whose twist is `θ`, the partial
trace of the compressed half-braiding on the `K`-part is `θ`. -/
theorem compress_twist_scalar {X : ι} (h : R.IsRankOneExtension X) (Z : Center E.C)
    {θ : ℂ} (hθ : twistMor Z = θ • 𝟙 Z.1) {Y W : E.C}
    (i : Y ⟶ Z.1) (p : Z.1 ⟶ Y) (j : W ⟶ Z.1) (q : Z.1 ⟶ W)
    (hY : E.Supp (fun c => c ≠ X) Y) (hW : E.Supp (fun c => c = X) W)
    (hip : i ≫ p = 𝟙 Y) (hpq : p ≫ i + q ≫ j = 𝟙 Z.1) :
    ptrR Y (i ▷ Y ≫ (Z.2.β Y).hom ≫ Y ◁ p) = θ • 𝟙 Y := by
  have hc := E.split_comm h Z i p j q hY hW hpq Y hY
  have hγ : (Z.2.β Y).hom ≫ Y ◁ p = p ▷ Y ≫ (i ▷ Y ≫ (Z.2.β Y).hom ≫ Y ◁ p) := by
    have h2 : p ▷ Y ≫ i ▷ Y ≫ (Z.2.β Y).hom ≫ Y ◁ p = (Z.2.β Y).hom ≫ Y ◁ p := by
      rw [← comp_whiskerRight_assoc, ← reassoc_of% hc, ← MonoidalCategory.whiskerLeft_comp,
        Category.assoc, hip, Category.comp_id]
    exact h2.symm
  have h1 := twistMor_comp_of_compress Z p _ hγ
  rw [hθ, Linear.smul_comp, Category.id_comp] at h1
  calc ptrR Y (i ▷ Y ≫ (Z.2.β Y).hom ≫ Y ◁ p) =
        i ≫ p ≫ ptrR Y (i ▷ Y ≫ (Z.2.β Y).hom ≫ Y ◁ p) := by
        rw [← Category.assoc i p, hip, Category.id_comp]
    _ = θ • 𝟙 Y := by rw [← h1, Linear.comp_smul, hip]

/-- Twist scalars agree along a split monomorphism out of a simple object of the centre. -/
theorem twist_eq_of_split_mono {Z Z' : Center E.C} (hZ : Simple Z) (g : Z ⟶ Z') (r : Z' ⟶ Z)
    (hgr : g ≫ r = 𝟙 Z) {θ θ' : ℂ} (hθ : twistMor Z = θ • 𝟙 Z.1)
    (hθ' : twistMor Z' = θ' • 𝟙 Z'.1) : θ = θ' := by
  have h1 := twistMor_natural g
  rw [hθ, hθ', Linear.comp_smul, Linear.smul_comp, Category.comp_id, Category.id_comp] at h1
  have hg : g.f ≠ 0 := by
    intro h0
    apply E.centre_id_f_ne_zero Z hZ
    rw [← Center.id_f, ← hgr, Center.comp_f, h0, zero_comp]
  have h2 : (θ' - θ) • g.f = 0 := by rw [sub_smul, h1, sub_self]
  rcases smul_eq_zero.mp h2 with h3 | h3
  · exact (sub_eq_zero.mp h3).symm
  · exact absurd h3 hg

/-- If the `K`-part of `F(Z)` vanishes, then `a_Z = 0`. -/
theorem aZ_eq_zero_of_split {X : ι} (Z : Center E.C) {Y W : E.C}
    (i : Y ⟶ Z.1) (p : Z.1 ⟶ Y) (j : W ⟶ Z.1) (q : Z.1 ⟶ W)
    (hW : E.Supp (fun c => c = X) W) (hpq : p ≫ i + q ≫ j = 𝟙 Z.1) (hY0 : 𝟙 Y = 0) :
    E.aZ X Z = 0 := by
  refine Finset.sum_eq_zero fun c _ => ?_
  have hsub : Subsingleton (E.S c.1 ⟶ Z.1) := by
    refine ⟨fun g g' => ?_⟩
    have hg : ∀ g : E.S c.1 ⟶ Z.1, g = 0 := by
      intro g
      have h1 : g ≫ q = 0 :=
        E.hom_eq_zero_of_disjoint_supp (fun c' => c' ≠ X) (fun c' => c' = X)
          (E.supp_S _ c.2) hW (fun k h1 h2 => h1 h2) _
      calc g = g ≫ (p ≫ i + q ≫ j) := by rw [hpq, Category.comp_id]
        _ = g ≫ p ≫ 𝟙 Y ≫ i + (g ≫ q) ≫ j := by
          simp only [Preadditive.comp_add, Category.id_comp, Category.assoc]
        _ = 0 := by rw [hY0, h1]; simp
    rw [hg g, hg g']
  rw [Module.finrank_zero_of_subsingleton, mul_zero]

/-- **Twist sharing** (research note 3). For a spherical realization of a rank-one extension,
the simples of the centre `Z(K)` of the integral part have twists `θK y` of a common order `MK`
whose prime divisors divide `N`, they satisfy the Ng–Schauenburg identity weighted by the `d_c`,
and every simple `Z` of `Z(C)` with `a_Z > 0` has its twist among the `θK y`. -/
theorem twist_mem_integralPart_twists {X : ι} (h : R.IsRankOneExtension X) :
    ∃ (nK : ℕ) (θK : Fin nK → ℂ) (dimK : Fin nK → ℕ) (MK : ℕ), MK ≠ 0 ∧
      (∀ y, θK y ^ MK = 1) ∧ (∀ p : ℕ, p.Prime → p ∣ MK → p ∣ R.rankOneN X) ∧
      (∀ j, (R.rankOneN X : ℂ) * (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * E.fsInd j c) =
        ∑ y, (dimK y : ℂ) ^ 2 * θK y ^ j) ∧
      ∀ Z : Center E.C, Simple Z → 0 < E.aZ X Z → ∀ θ : ℂ, twistMor Z = θ • 𝟙 Z.1 →
        ∃ y, θK y = θ := by
  classical
  have : Fact (R.IsSubring (fun c => c ≠ X)) := ⟨h.isSubring_compl⟩
  let E' := SubSph.subSph E (fun c => c ≠ X)
  have hdn : ∀ l : {c // c ≠ X}, E'.dimS l = (R.N X X l.1 : ℂ) := by
    intro l
    rw [SubSph.subSph_dimS, E.dimS_eq_coeff h l.1 l.2]
  have hDn : (∑ l, E'.dimS l ^ 2) = (R.rankOneN X : ℂ) := by
    rw [R.rankOneN_eq_sum_subtype X]
    push_cast
    simp only [hdn]
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E'.centre_finite_simples
  choose θ hθ using fun k => E'.twistMor_scalar (Zs k) (hsimple k)
  obtain ⟨MK, hMK0, hθMK, hMKp⟩ :=
    E'.exists_twist_modulus (R.rankOneN X) hDn hsimple hirr hcomplete hθ
  let dimK : Fin n → ℕ := fun y =>
    ∑ l : {c // c ≠ X}, R.N X X l.1 * finrank ℂ (E'.S l ⟶ (Zs y).1)
  refine ⟨n, θ, dimK, MK, hMK0, hθMK, hMKp, fun j => ?_, ?_⟩
  · have hdimK : ∀ y, (∑ l, E'.dimS l * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ)) =
        (dimK y : ℂ) := by
      intro y
      simp only [dimK, hdn]
      push_cast
      rfl
    have hns : ∀ l : {c // c ≠ X}, (R.rankOneN X : ℂ) * E.fsInd j l.1 =
        ∑ y, θ y ^ j * (dimK y : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ) := by
      intro l
      rw [← SubSph.subSph_fsInd E (fun c => c ≠ X) j l, ← hDn,
        E'.ns_trace n Zs θ hsimple hirr hcomplete hθ j l]
      simp only [hdimK]
    have hsub : (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * E.fsInd j c) =
        ∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) * E.fsInd j l.1 :=
      Finset.sum_subtype (univ.erase X) (by simp) (fun c => (R.N X X c : ℂ) * E.fsInd j c)
    rw [hsub, Finset.mul_sum]
    calc ∑ l : {c // c ≠ X}, (R.rankOneN X : ℂ) * ((R.N X X l.1 : ℂ) * E.fsInd j l.1)
        = ∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) *
            ∑ y, θ y ^ j * (dimK y : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ) := by
          refine Finset.sum_congr rfl fun l _ => ?_
          rw [← hns l]; ring
      _ = ∑ y, θ y ^ j * (dimK y : ℂ) *
            ∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ) := by
          simp only [Finset.mul_sum]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun y _ => Finset.sum_congr rfl fun l _ => ?_
          ring
      _ = ∑ y, (dimK y : ℂ) ^ 2 * θ y ^ j := by
          refine Finset.sum_congr rfl fun y _ => ?_
          have : (∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) *
              (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ)) = (dimK y : ℂ) := by
            simp only [dimK]; push_cast; rfl
          rw [this]; ring
  · intro Z hZ ha θZ hθZ
    obtain ⟨Y, W, i, p, j, q, hY, hW, hip, hpq⟩ := E.exists_split_X X Z.1
    have hT := E.compress_twist_scalar h Z hθZ i p j q hY hW hip hpq
    have hcomm : ∀ U : (E.Supp (fun c => c ≠ X)).FullSubcategory,
        (Z.2.β U.obj).hom ≫ U.obj ◁ (p ≫ i) = (p ≫ i) ▷ U.obj ≫ (Z.2.β U.obj).hom :=
      fun U => E.split_comm h Z i p j q hY hW hpq U.obj U.property
    let YK : Center E'.C :=
      compressCentre (E.Supp (fun c => c ≠ X)) Z ⟨Y, hY⟩ i p hip hcomm
    have hYK : twistMor YK = θZ • 𝟙 YK.1 := by
      apply ObjectProperty.hom_ext
      have hs : (θZ • 𝟙 YK.1).hom = θZ • 𝟙 Y := rfl
      rw [hs, ← hT]
      exact SubSph.twistMor_compress_hom Z ⟨Y, hY⟩ i p hip hcomm
    obtain ⟨m, f, hf, ⟨e⟩⟩ := E'.centre_semisimple YK
    rcases Nat.eq_zero_or_pos m with hm | hm
    · exfalso
      subst hm
      have he : e.hom = 0 := biproduct.hom_ext _ _ fun a => Fin.elim0 a
      have h0 : 𝟙 YK = 0 := by rw [← e.hom_inv_id, he, zero_comp]
      have hY0 : 𝟙 Y = 0 := by
        have := congrArg (fun g : YK ⟶ YK => g.f.hom) h0
        exact this
      have := E.aZ_eq_zero_of_split Z i p j q hW hpq hY0
      omega
    · let a : Fin m := ⟨0, hm⟩
      obtain ⟨θa, hθa⟩ := E'.twistMor_scalar (f a) (hf a)
      have h1 : θa = θZ := E'.twist_eq_of_split_mono (hf a) (biproduct.ι f a ≫ e.inv)
        (e.hom ≫ biproduct.π f a) (by simp) hθa hYK
      obtain ⟨k, ⟨u⟩⟩ := hcomplete (f a) (hf a)
      have h2 : θa = θ k := E'.twist_eq_of_split_mono (hf a) u.hom u.inv (by simp) hθa (hθ k)
      exact ⟨k, h2.symm.trans h1⟩

end SphericalRealization

end AutoTQFT
