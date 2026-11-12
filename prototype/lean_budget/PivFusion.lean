import PivRigid
import FusionFromCat
import SemisimpleOfSplit
import PivData

/-!
# The pivotalization is a spherical fusion category

For a fusion realization `E`, the simple objects of the pivotalization `E.PivCat` are the
labelled simples of `E.C` with the involution `±1`; they are labelled by `ι × Bool`. Every
object of the pivotalization is a finite biproduct of these (monomorphisms split, by averaging a
retraction over the involution). This makes the pivotalization a spherical realization of a
fusion ring on `ι × Bool` lying over the fusion ring of `E`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

/-- The `±1`-eigenspaces of an involution are complementary. -/
theorem finrank_eig_add_eig {W : Type*} [AddCommGroup W] [Module ℂ W] [FiniteDimensional ℂ W]
    (T : W →ₗ[ℂ] W) (hT : ∀ w, T (T w) = w) :
    Module.finrank ℂ (LinearMap.ker (T - (1 : ℂ) • LinearMap.id)) +
      Module.finrank ℂ (LinearMap.ker (T - (-1 : ℂ) • LinearMap.id)) = Module.finrank ℂ W := by
  apply Submodule.finrank_add_eq_of_isCompl
  constructor
  · rw [Submodule.disjoint_def]
    intro x h1 h2
    simp only [LinearMap.mem_ker, LinearMap.sub_apply, LinearMap.smul_apply, LinearMap.id_apply,
      sub_eq_zero] at h1 h2
    have h : x = -x := by simpa using h1.symm.trans h2
    have h2x : (2 : ℂ) • x = 0 := by
      rw [two_smul]
      nth_rw 1 [h]
      exact neg_add_cancel x
    exact (smul_eq_zero.1 h2x).resolve_left two_ne_zero
  · rw [codisjoint_iff, eq_top_iff]
    intro x _
    refine Submodule.mem_sup.2 ⟨(1 / 2 : ℂ) • (x + T x), ?_, (1 / 2 : ℂ) • (x - T x), ?_, ?_⟩
    · simp only [LinearMap.mem_ker, LinearMap.sub_apply, LinearMap.smul_apply,
        LinearMap.id_apply, map_smul, map_add, hT]
      module
    · simp only [LinearMap.mem_ker, LinearMap.sub_apply, LinearMap.smul_apply,
        LinearMap.id_apply, map_smul, map_sub, hT]
      module
    · module

namespace FusionRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : FusionRealization R)

/-! ### Monomorphisms split in a fusion realization -/

section SplitC

variable (j : ι)

theorem homS_eq_zero {i j : ι} (h : i ≠ j) (c : E.S i ⟶ E.S j) : c = 0 := by
  by_contra hc
  have := isIso_of_hom_simple hc
  exact h (E.separates i j ⟨asIso c⟩)

/-- The pairing `Hom(X, Sⱼ) × Hom(Sⱼ, X) ⟶ End(Sⱼ)`. -/
def pairL' (X : E.C) : (X ⟶ E.S j) →ₗ[ℂ] ((E.S j ⟶ X) →ₗ[ℂ] (E.S j ⟶ E.S j)) :=
  LinearMap.mk₂ ℂ (fun v u => u ≫ v) (by intros; simp) (by intros; simp) (by intros; simp)
    (by intros; simp)

/-- The transposed pairing. -/
def pairR' (X : E.C) : (E.S j ⟶ X) →ₗ[ℂ] ((X ⟶ E.S j) →ₗ[ℂ] (E.S j ⟶ E.S j)) :=
  LinearMap.mk₂ ℂ (fun u v => u ≫ v) (by intros; simp) (by intros; simp) (by intros; simp)
    (by intros; simp)

theorem pairL'_injective (X : E.C) : Function.Injective (E.pairL' j X) := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro v hv
  have hv' : ∀ u : E.S j ⟶ X, u ≫ v = 0 := fun u => LinearMap.congr_fun hv u
  rw [← Category.id_comp v, ← E.sum_dP_dI X, Preadditive.sum_comp]
  refine Finset.sum_eq_zero fun p _ => ?_
  obtain ⟨i, a⟩ := p
  rw [Category.assoc]
  by_cases h : i = j
  · subst h
    rw [hv', comp_zero]
  · rw [E.homS_eq_zero h (E.dI X ⟨i, a⟩ ≫ v), comp_zero]

theorem pairR'_injective (X : E.C) : Function.Injective (E.pairR' j X) := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro u hu
  have hu' : ∀ v : X ⟶ E.S j, u ≫ v = 0 := fun v => LinearMap.congr_fun hu v
  rw [← Category.comp_id u, ← E.sum_dP_dI X, Preadditive.comp_sum]
  refine Finset.sum_eq_zero fun p _ => ?_
  obtain ⟨i, a⟩ := p
  rw [← Category.assoc]
  by_cases h : i = j
  · subst h
    rw [hu', zero_comp]
  · rw [E.homS_eq_zero (Ne.symm h) (u ≫ E.dP X ⟨i, a⟩), zero_comp]

theorem finrank_hom_eq' (X : E.C) :
    Module.finrank ℂ (X ⟶ E.S j) = Module.finrank ℂ (E.S j ⟶ X) := by
  have h1 := LinearMap.finrank_le_finrank_of_injective (E.pairL'_injective j X)
  have h2 := LinearMap.finrank_le_finrank_of_injective (E.pairR'_injective j X)
  rw [Module.finrank_linearMap, finrank_endomorphism_simple_eq_one ℂ (E.S j), mul_one] at h1 h2
  omega

theorem pairL'_surjective (X : E.C) : Function.Surjective (E.pairL' j X) := by
  have h := E.finrank_hom_eq' j X
  refine (LinearMap.injective_iff_surjective_of_finrank_eq_finrank ?_).1 (E.pairL'_injective j X)
  rw [Module.finrank_linearMap, finrank_endomorphism_simple_eq_one ℂ (E.S j), mul_one, h]

theorem extend_simple' {A B : E.C} (m : A ⟶ B) [Mono m] (v₀ : A ⟶ E.S j) :
    ∃ v : B ⟶ E.S j, m ≫ v = v₀ := by
  let mstar : (E.S j ⟶ A) →ₗ[ℂ] (E.S j ⟶ B) := Linear.rightComp ℂ (E.S j) m
  have hinj : LinearMap.ker mstar = ⊥ := by
    rw [LinearMap.ker_eq_bot]
    intro a b hab
    exact (cancel_mono m).1 hab
  obtain ⟨g, hg⟩ := mstar.exists_leftInverse_of_injective hinj
  obtain ⟨v, hv⟩ := E.pairL'_surjective j B ((E.pairL' j A v₀) ∘ₗ g)
  refine ⟨v, E.pairL'_injective j A (LinearMap.ext fun u => ?_)⟩
  have h1 := LinearMap.congr_fun hv (mstar u)
  have h2 := LinearMap.congr_fun hg u
  change u ≫ m ≫ v = u ≫ v₀
  change (u ≫ m) ≫ v = (E.pairL' j A v₀) (g (mstar u)) at h1
  rw [Category.assoc] at h1
  rw [h1]
  change (E.pairL' j A v₀) (g (mstar u)) = u ≫ v₀
  simp only [LinearMap.comp_apply, LinearMap.id_apply] at h2
  rw [h2]
  rfl

/-- Every monomorphism of a fusion realization splits. -/
theorem split_mono' {A B : E.C} (m : A ⟶ B) [Mono m] : ∃ r : B ⟶ A, m ≫ r = 𝟙 A := by
  choose e he using fun p => E.extend_simple' p.1 m (E.dP A p)
  refine ⟨∑ p, e p ≫ E.dI A p, ?_⟩
  rw [Preadditive.comp_sum, ← E.sum_dP_dI A]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [← Category.assoc, he]

end SplitC

namespace PivCat

variable {E}

instance : HasFiniteBiproducts E.PivCat := Abelian.hasFiniteBiproducts

/-- A morphism of `E.C` commuting with the involutions. -/
def homOfComm {X Y : E.PivCat} (f : X.V ⟶ Y.V) (h : g X ≫ f = f ≫ g Y) : X ⟶ Y :=
  mkHom f ((comm_iff f).1 h)

@[simp] theorem homOfComm_hom {X Y : E.PivCat} (f : X.V ⟶ Y.V) (h : g X ≫ f = f ≫ g Y) :
    hm (homOfComm f h) = f := rfl

theorem mono_hm {X Y : E.PivCat} (f : X ⟶ Y) [hf : Mono f] : Mono (hm f) := by
  have : Mono (C := Action E.C G2) f := hf
  exact (Action.forget E.C G2).map_mono (C := Action E.C G2) f

theorem isIso_of_hm {X Y : E.PivCat} (f : X ⟶ Y) [IsIso (hm f)] : IsIso f :=
  Action.isIso_of_hom_isIso (f : Action.Hom (X : Action E.C G2) Y)

theorem isIso_hm {X Y : E.PivCat} (f : X ⟶ Y) [IsIso f] : IsIso (hm f) :=
  (forget E).map_isIso f

theorem simple_of_V {X : E.PivCat} (h : Simple X.V) : Simple X where
  mono_isIso_iff_nonzero {Y} f _ := by
    have := mono_hm f
    constructor
    · intro hf h0
      have := isIso_hm f
      exact (Simple.mono_isIso_iff_nonzero (hm f)).1 this (by rw [h0]; rfl)
    · intro hf
      have : IsIso (hm f) :=
        (Simple.mono_isIso_iff_nonzero (hm f)).2 (fun h0 => hf (hom_ext (by rw [h0]; rfl)))
      exact isIso_of_hm f

/-- The linear map to underlying morphisms. -/
def hmL (X Y : E.PivCat) : (X ⟶ Y) →ₗ[ℂ] (X.V ⟶ Y.V) where
  toFun := hm
  map_add' := add_hom
  map_smul' := smul_hom

instance finiteDimensional_hom (X Y : E.PivCat) : FiniteDimensional ℂ (X ⟶ Y) :=
  FiniteDimensional.of_injective (hmL X Y) (fun _ _ h => hom_ext h)

/-- Monomorphisms split in the pivotalization. -/
theorem split_mono {A B : E.PivCat} (m : A ⟶ B) [Mono m] : ∃ r : B ⟶ A, m ≫ r = 𝟙 A := by
  have := mono_hm m
  obtain ⟨r, hr⟩ := E.split_mono' (hm m)
  have hm' : hm m ≫ g B = g A ≫ hm m := (g_comm m).symm
  let r' : B.V ⟶ A.V := (1 / 2 : ℂ) • (r + g B ≫ r ≫ g A)
  have hc : g B ≫ r' = r' ≫ g A := by
    simp only [r', Linear.comp_smul, Linear.smul_comp, Preadditive.comp_add,
      Preadditive.add_comp, Category.assoc, g_g, Category.comp_id, reassoc_of% (g_g B)]
    rw [add_comm]
  refine ⟨homOfComm r' hc, hom_ext ?_⟩
  simp only [comp_hom, homOfComm_hom, id_hom, r', Linear.comp_smul, Preadditive.comp_add,
    reassoc_of% hm', hr, reassoc_of% hr, g_g]
  rw [← two_smul ℂ (𝟙 A.V), smul_smul]
  norm_num

/-! ### The labelled simples -/

/-- The sign of a label. -/
def sg (b : Bool) : ℂ := if b then -1 else 1

theorem sg_mul_sg (b : Bool) : sg b * sg b = 1 := by cases b <;> simp [sg]

theorem sg_invol (V : E.C) (b : Bool) : (sg b • 𝟙 V) ≫ (sg b • 𝟙 V) = 𝟙 V := by
  rw [Linear.smul_comp, Linear.comp_smul, Category.id_comp, smul_smul, sg_mul_sg, one_smul]

variable (E) in
/-- The labelled simple objects of the pivotalization. -/
abbrev S' (a : ι × Bool) : E.PivCat := mkObj (E.S a.1) (sg a.2 • 𝟙 _) (sg_invol _ _)

theorem g_S' (a : ι × Bool) : g (S' E a) = sg a.2 • 𝟙 (E.S a.1) := g_mkObj _ _ _

instance simple_S' (a : ι × Bool) : Simple (S' E a) := simple_of_V (E.simple a.1)

theorem hm_ne_zero_of_iso {X Y : E.PivCat} [Simple X.V] (e : X ≅ Y) : hm e.hom ≠ 0 := by
  intro h
  apply id_nonzero X.V
  rw [← id_hom, ← e.hom_inv_id, comp_hom, h, zero_comp]

theorem S'_separates (a b : ι × Bool) (h : Nonempty (S' E a ≅ S' E b)) : a = b := by
  obtain ⟨e⟩ := h
  obtain ⟨i, x⟩ := a
  obtain ⟨j, y⟩ := b
  have hij : i = j := E.separates i j ⟨(forget E).mapIso e⟩
  subst hij
  have hc := g_comm e.hom
  rw [g_S', g_S', Linear.smul_comp, Linear.comp_smul, Category.id_comp, Category.comp_id,
    ← sub_eq_zero, ← sub_smul] at hc
  have hne : hm e.hom ≠ 0 := hm_ne_zero_of_iso (X := S' E (i, x)) e
  have hxy : sg x - sg y = 0 := by
    by_contra h'
    exact hne ((smul_eq_zero.1 hc).resolve_left h')
  cases x <;> cases y <;> first | rfl | (norm_num [sg] at hxy)

/-- Every simple object of the pivotalization is a labelled simple. -/
theorem exists_iso_S' (Z : E.PivCat) [Simple Z] : ∃ a, Nonempty (S' E a ≅ Z) := by
  have hZ : ∃ p, E.dI Z.V p ≠ 0 := by
    by_contra hcon
    push Not at hcon
    apply id_nonzero Z
    apply hom_ext
    rw [id_hom, ← E.sum_dP_dI Z.V, zero_hom]
    exact Finset.sum_eq_zero fun p _ => by rw [hcon p, comp_zero]
  obtain ⟨⟨i, k⟩, hp⟩ := hZ
  set s := E.dI Z.V ⟨i, k⟩
  by_cases hplus : s + s ≫ g Z = 0
  · have hminus : s - s ≫ g Z ≠ 0 := by
      intro h
      apply hp
      have h2 : (s + s ≫ g Z) + (s - s ≫ g Z) = (2 : ℂ) • s := by rw [two_smul]; abel
      rw [hplus, h, add_zero] at h2
      exact (smul_eq_zero.1 h2.symm).resolve_left two_ne_zero
    have hc : g (S' E (i, true)) ≫ (s - s ≫ g Z) = (s - s ≫ g Z) ≫ g Z := by
      rw [g_S']
      simp [sg, Preadditive.sub_comp, g_g]
      abel
    let f := homOfComm (X := S' E (i, true)) (s - s ≫ g Z) hc
    have hf : f ≠ 0 := fun h => hminus (by rw [← homOfComm_hom _ hc]; exact congrArg hm h)
    have := simple_S' (E := E) (i, true)
    have := isIso_of_hom_simple hf
    exact ⟨(i, true), ⟨asIso f⟩⟩
  · have hc : g (S' E (i, false)) ≫ (s + s ≫ g Z) = (s + s ≫ g Z) ≫ g Z := by
      rw [g_S']
      simp [sg, Preadditive.add_comp, g_g, add_comm]
    let f := homOfComm (X := S' E (i, false)) (s + s ≫ g Z) hc
    have hf : f ≠ 0 := fun h => hplus (by rw [← homOfComm_hom _ hc]; exact congrArg hm h)
    have := simple_S' (E := E) (i, false)
    have := isIso_of_hom_simple hf
    exact ⟨(i, false), ⟨asIso f⟩⟩

/-- Every object of the pivotalization is a biproduct of labelled simples. -/
theorem decomp' (X : E.PivCat) :
    ∃ m : ι × Bool → ℕ, Nonempty (X ≅ ⨁ fun p : (Σ a, Fin (m a)) => S' E p.1) := by
  have : HasBinaryBiproducts E.PivCat := hasBinaryBiproducts_of_finite_biproducts _
  obtain ⟨n, f, hf, ⟨e⟩⟩ :=
    hasSimpleDecomp_of_split (fun m _ => split_mono m) _ X le_rfl
  have hc : ∀ k, ∃ a, Nonempty (S' E a ≅ f k) := fun k => by
    have := hf k
    exact exists_iso_S' (f k)
  choose c ec using hc
  let σ : (Σ a, Fin (Fintype.card {k // c k = a})) ≃ Fin n :=
    (Equiv.sigmaCongrRight fun a => (Fintype.equivFin {k // c k = a}).symm).trans
      (Equiv.sigmaFiberEquiv c)
  have hσ : ∀ p, c (σ p) = p.1 := fun p =>
    ((Fintype.equivFin {k // c k = p.1}).symm p.2).2
  refine ⟨fun a => Fintype.card {k // c k = a}, ⟨e ≪≫ (biproduct.whiskerEquiv σ
    (fun p => (ec (σ p)).some.symm ≪≫ eqToIso (by rw [hσ p]))).symm⟩⟩

/-! ### Multiplicities -/

theorem mem_eig_iff {X : E.PivCat} (k : ι) (b : Bool) (s : E.S k ⟶ X.V) :
    s ∈ LinearMap.ker (Linear.rightComp ℂ (E.S k) (g X) - sg b • LinearMap.id) ↔
      s ≫ g X = sg b • s := by
  simp only [LinearMap.mem_ker, LinearMap.sub_apply, LinearMap.smul_apply, LinearMap.id_apply,
    Linear.rightComp_apply, sub_eq_zero]

/-- Morphisms out of a labelled simple are eigenvectors of the involution. -/
def eigEquiv (X : E.PivCat) (k : ι) (b : Bool) :
    (S' E (k, b) ⟶ X) ≃ₗ[ℂ]
      LinearMap.ker (Linear.rightComp ℂ (E.S k) (g X) - sg b • LinearMap.id) :=
  LinearEquiv.ofBijective
    (LinearMap.codRestrict _ (hmL (S' E (k, b)) X) (fun f => by
      rw [mem_eig_iff]
      have h := g_comm f
      rw [g_S', Linear.smul_comp, Category.id_comp] at h
      exact h.symm))
    ⟨fun f f' h => hom_ext (congrArg Subtype.val h), fun ⟨s, hs⟩ => by
      rw [mem_eig_iff] at hs
      refine ⟨homOfComm (X := S' E (k, b)) s ?_, Subtype.ext rfl⟩
      rw [g_S', Linear.smul_comp, Category.id_comp]
      exact hs.symm⟩

theorem finrank_hom_S'_add (X : E.PivCat) (k : ι) :
    Module.finrank ℂ (S' E (k, false) ⟶ X) + Module.finrank ℂ (S' E (k, true) ⟶ X) =
      Module.finrank ℂ (E.S k ⟶ X.V) := by
  rw [(eigEquiv X k false).finrank_eq, (eigEquiv X k true).finrank_eq]
  have h1 : sg false = 1 := by simp [sg]
  have h2 : sg true = -1 := by simp [sg]
  rw [h1, h2]
  exact finrank_eig_add_eig _ (fun s => by
    simp only [Linear.rightComp_apply, Category.assoc, g_g, Category.comp_id])

/-! ### Dimensions -/

theorem dim_S'_true (i : ι) : dim (S' E (i, true)) = -dim (S' E (i, false)) := by
  apply hom_ext
  rw [neg_hom]
  show hm (trR (𝟙 (S' E (i, true)))) = -hm (trR (𝟙 (S' E (i, false))))
  rw [trR_hm, trR_hm, ψ_hom, ψ_hom, g_S', g_S', id_hom, id_hom, Linear.smul_comp,
    Linear.smul_comp, Category.id_comp, trRψ_smul_left, trRψ_smul_left]
  simp [sg]

instance simple_unit' : Simple (𝟙_ E.PivCat) := simple_of_V (X := 𝟙_ E.PivCat) E.simple_unit

instance simple_dual_S' (a : ι × Bool) : Simple (S' E a)ᘁ :=
  simple_of_V (X := (S' E a)ᘁ) (E.simple_dual a.1)

end PivCat

open PivCat in
/-- The pivotalization as a labelled fusion category. -/
def pivCatData : FusionCatData (ι × Bool) where
  C := E.PivCat
  S := S' E
  simple := simple_S'
  separates := S'_separates
  decomp := decomp'
  u := (exists_iso_S' (𝟙_ E.PivCat)).choose
  unit_iso := (exists_iso_S' (𝟙_ E.PivCat)).choose_spec
  d a := (exists_iso_S' ((S' E a)ᘁ)).choose
  dual_iso a := (exists_iso_S' ((S' E a)ᘁ)).choose_spec
  dd_iso X := ⟨PivotalStructure.piv X⟩

open PivCat in
/-- The pivotalization as a spherical realization of its fusion ring. -/
def pivSph : SphericalRealization E.pivCatData.ring :=
  { E.pivCatData.realization with spherical := (inferInstanceAs (SphericalStructure E.PivCat)) }

open PivCat in
theorem pivSph_dim (i : ι) :
    dim (E.pivSph.S (i, true)) = -dim (E.pivSph.S (i, false)) :=
  dim_S'_true i

include E in
open PivCat in
/-- The concrete pivotalization, retaining its forgetful functor to `E.C`. -/
def pivData : PivData R := by
  refine ⟨E.pivCatData.ring, E.pivSph, ?_, ?_, ?_, ?_⟩
  · intro a b k
    show Module.finrank ℂ (S' E (k, false) ⟶ S' E a ⊗ S' E b) +
      Module.finrank ℂ (S' E (k, true) ⟶ S' E a ⊗ S' E b) = _
    rw [finrank_hom_S'_add, E.mult]
    rfl
  · intro a
    obtain ⟨e⟩ := (exists_iso_S' (E := E) ((S' E a)ᘁ)).choose_spec
    exact E.separates _ _ ⟨(forget E).mapIso e ≪≫ (E.dual_iso a.1).some.symm⟩
  · obtain ⟨e⟩ := (exists_iso_S' (E := E) (𝟙_ E.PivCat)).choose_spec
    exact E.separates _ _ ⟨(forget E).mapIso e ≪≫ E.unit_iso.some.symm⟩
  · intro i
    unfold SphericalRealization.dimS
    rw [E.pivSph_dim i, ← neg_one_smul ℂ (dim (E.pivSph.S (i, false))), sc_smul]
    ring

include E in
/-- Every fusion realization has a pivotalization. -/
theorem nonempty_pivData' : Nonempty (PivData R) := ⟨E.pivData⟩

end FusionRealization

end AutoTQFT
