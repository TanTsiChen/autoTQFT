import ThirdRotationCat
import NearGroupPentagon
import FSOrderPow

/-!
# Bridge: the categorical third-rotation data (spherical, no positivity)

For a spherical realization `E` of a pointed rank-one extension (`ρ ⊗ ρ = ⊕_{g ∈ K} g ⊕ κ ρ`)
with irrational `d`, this file builds, on `W = Hom(𝟙, ρ^{⊗3})`, the data used by the
third-indicator argument of `NONLINEAR_INDICATORS.tex` and proves its axioms categorically:

* `kGroup`: `K` is an abelian group (associativity `mu_assoc` from the injectivity of `g ↦ γ'_g`,
  `gamN_injective`, which uses the character identity and `d ≠ 0`);
* `gam12`, `gam23`: Izumi's normalised conjugation `γ'_g` on strands `1,2` and `2,3`; they are
  genuine representations (`gam12_comp`, `gam23_comp`);
* `rot_gam23`: the indicator rotation `E^{(3)}_ρ` carries the `2,3`-action to the `1,2`-action
  (naturality of the rotation plus coherence);
* `fsEndLinear_cube`: `(E^{(3)}_ρ)³ = 1` (Ng–Schauenburg);
* `gam12_gam23_comm`: **the Weyl relation** `γ'_{12}(h) γ'_{23}(g) = β(h,g) γ'_{23}(g) γ'_{12}(h)`
  with the explicit scalar `betaC` (one-dimensionality of `Hom(ρ ⊗ g, h ⊗ ρ)`; the proof is pure
  coherence plus three interchange moves, `strand_exchange_lhs/rhs`).

Only two inputs of Izumi's C*-normal form are not derived: the **non-degeneracy** of `betaC`
and the **trivial-character condition** itself (the defining property of the branch). Under these
two explicit hypotheses `exists_thirdRot_data` produces a `ThirdRot.Data`, and
`no_trivial_branch_of_two` excludes `N ≡ 2 (mod 3)`, `3 ∣ k`, `k > 0`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}


/-- **Strand exchange, first order** (pure coherence plus three interchange moves). -/
theorem strand_exchange_lhs {C : Type*} [Category C] [MonoidalCategory C] (P I G H : C)
    (lh : P ⟶ H ⊗ P) (lg : P ⟶ G ⊗ P) (rh : P ⊗ H ⟶ P) (rg : P ⊗ G ⟶ P) :
    ((α_ P P (P ⊗ I)).inv ≫ ((P ◁ lh ≫ (α_ P H P).inv ≫ rh ▷ P) ▷ (P ⊗ I)) ≫
      (α_ P P (P ⊗ I)).hom) ≫
    (P ◁ ((α_ P P I).inv ≫ ((P ◁ lg ≫ (α_ P G P).inv ≫ rg ▷ P) ▷ I) ≫ (α_ P P I).hom)) =
    (P ◁ P ◁ (lg ▷ I)) ⊗≫ (P ◁ ((lh ▷ G) ≫ (α_ H P G).hom ≫ (H ◁ rg)) ▷ (P ⊗ I)) ⊗≫
      (rh ▷ (P ⊗ (P ⊗ I))) := by
  calc _ = (P ◁ (lh ▷ (P ⊗ I))) ⊗≫ (rh ▷ (P ⊗ (P ⊗ I)) ≫ P ◁ P ◁ (lg ▷ I)) ⊗≫
        (P ◁ (rg ▷ (P ⊗ I))) := by
          simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp]
          monoidal
    _ = (P ◁ (lh ▷ (P ⊗ I))) ⊗≫ ((P ⊗ H) ◁ (P ◁ (lg ▷ I)) ≫ rh ▷ (P ⊗ ((G ⊗ P) ⊗ I))) ⊗≫
        (P ◁ (rg ▷ (P ⊗ I))) := by rw [← whisker_exchange]
    _ = (P ◁ (lh ▷ (P ⊗ I) ≫ (H ⊗ P) ◁ (lg ▷ I))) ⊗≫ (rh ▷ (P ⊗ ((G ⊗ P) ⊗ I))) ⊗≫
        (P ◁ (rg ▷ (P ⊗ I))) := by monoidal
    _ = (P ◁ (P ◁ (lg ▷ I) ≫ lh ▷ ((G ⊗ P) ⊗ I))) ⊗≫ (rh ▷ (P ⊗ ((G ⊗ P) ⊗ I))) ⊗≫
        (P ◁ (rg ▷ (P ⊗ I))) := by rw [← whisker_exchange]
    _ = (P ◁ (P ◁ (lg ▷ I) ≫ lh ▷ ((G ⊗ P) ⊗ I))) ⊗≫
        (rh ▷ ((P ⊗ G) ⊗ (P ⊗ I)) ≫ P ◁ (rg ▷ (P ⊗ I))) := by monoidal
    _ = (P ◁ (P ◁ (lg ▷ I) ≫ lh ▷ ((G ⊗ P) ⊗ I))) ⊗≫
        ((P ⊗ H) ◁ (rg ▷ (P ⊗ I)) ≫ rh ▷ (P ⊗ (P ⊗ I))) := by rw [← whisker_exchange]
    _ = _ := by monoidal

/-- **Strand exchange, second order** (pure coherence). -/
theorem strand_exchange_rhs {C : Type*} [Category C] [MonoidalCategory C] (P I G H : C)
    (lh : P ⟶ H ⊗ P) (lg : P ⟶ G ⊗ P) (rh : P ⊗ H ⟶ P) (rg : P ⊗ G ⟶ P) :
    (P ◁ ((α_ P P I).inv ≫ ((P ◁ lg ≫ (α_ P G P).inv ≫ rg ▷ P) ▷ I) ≫ (α_ P P I).hom)) ≫
    ((α_ P P (P ⊗ I)).inv ≫ ((P ◁ lh ≫ (α_ P H P).inv ≫ rh ▷ P) ▷ (P ⊗ I)) ≫
      (α_ P P (P ⊗ I)).hom) =
    (P ◁ P ◁ (lg ▷ I)) ⊗≫ (P ◁ (rg ≫ lh) ▷ (P ⊗ I)) ⊗≫ (rh ▷ (P ⊗ (P ⊗ I))) := by
  simp only [comp_whiskerRight, MonoidalCategory.whiskerLeft_comp]
  monoidal

namespace SphericalRealization

variable (E : SphericalRealization R) (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X
local notation "K" => {c : ι // c ≠ X}

include h hpt in
/-- `γ'_m = 𝟙` forces `m = 1` (from the character identity, since `d ≠ 0`). -/
theorem eq_uK_of_gamN_eq_id (hd : E.dimS X ≠ 0) {m : K} (hm : E.gamN h hpt m = 𝟙 _) :
    m = uK h := by
  have h1 := E.character_identity h hpt m
  have h2 := E.character_identity h hpt (uK h)
  rw [hm] at h1
  rw [gamN_unit] at h2
  rw [h2] at h1
  by_contra hne
  simp only [hne, ↓reduceIte] at h1
  exact hd (pow_eq_zero_iff (n := 2) (by norm_num) |>.mp h1)

include h hpt in
theorem gamN_injective (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    Function.Injective (E.gamN h hpt) := by
  have hd : E.dimS X ≠ 0 := fun h0 => hirr ⟨0, by simp [h0]⟩
  have hcomm : ∀ a b, E.mu h hpt a b = E.mu h hpt b a := fun a b =>
    AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) a b
  intro a b hab
  obtain ⟨b', hb'⟩ := exists_mu_inv h hpt b
  have e : E.gamN h hpt (E.mu h hpt a b') = 𝟙 _ := by
    rw [← E.gamN_comp, hab, E.gamN_comp, hb', gamN_unit]
  have := eq_uK_of_gamN_eq_id E h hpt hd e
  rw [← hb', hcomm a, hcomm b] at this
  exact E.mu_injective h hpt b' this

include h hpt in
theorem mu_assoc (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (a b c : K) :
    E.mu h hpt (E.mu h hpt a b) c = E.mu h hpt a (E.mu h hpt b c) := by
  apply gamN_injective E h hpt hirr
  rw [← E.gamN_comp, ← E.gamN_comp, ← E.gamN_comp, ← E.gamN_comp, Category.assoc]

/-- The abelian group structure of `K` (product `μ`, unit `1`). -/
abbrev kGroup (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) : AddCommGroup K :=
  letI : Add K := ⟨E.mu h hpt⟩
  letI : Zero K := ⟨uK h⟩
  letI : Neg K := ⟨fun g => (exists_mu_inv h hpt g).choose⟩
  { AddGroup.ofLeftAxioms (mu_assoc E h hpt hirr) (E.mu_unit_left h hpt) (fun g => by
      change E.mu h hpt (exists_mu_inv h hpt g).choose g = uK h
      rw [AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
        (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt)
        hirr (E.character_identity h hpt)]
      exact (exists_mu_inv h hpt g).choose_spec) with
    add_comm := AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) }

/-! ### The three strand actions on `Hom(𝟙, ρ^{⊗3})` -/

/-- `γ'_c` on strands `1, 2` of `ρ^{⊗3}`. -/
def gam12 (c : K) : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) :=
  (α_ ρ ρ (ρ ⊗ 𝟙_ E.C)).inv ≫ (E.gamN h hpt c ▷ (ρ ⊗ 𝟙_ E.C)) ≫ (α_ ρ ρ (ρ ⊗ 𝟙_ E.C)).hom

/-- `γ'_c` on `ρ^{⊗2}`, reassociated. -/
def gam2 (c : K) : ρ ⊗ (ρ ⊗ 𝟙_ E.C) ⟶ ρ ⊗ (ρ ⊗ 𝟙_ E.C) :=
  (α_ ρ ρ (𝟙_ E.C)).inv ≫ (E.gamN h hpt c ▷ 𝟙_ E.C) ≫ (α_ ρ ρ (𝟙_ E.C)).hom

/-- `γ'_c` on strands `2, 3` of `ρ^{⊗3}`. -/
def gam23 (c : K) : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) :=
  ρ ◁ gam2 E h hpt c

theorem gam2_tpowSuccIso (c : K) :
    (gam2 E h hpt c ▷ ρ) ≫ (tpowSuccIso ρ 2).hom = (tpowSuccIso ρ 2).hom ≫ gam12 E h hpt c := by
  simp only [gam2, gam12, tpowSuccIso]
  dsimp only [Iso.trans_hom, Iso.symm_hom, whiskerLeftIso_hom, tpow]
  simp only [Iso.trans_hom, whiskerLeftIso_hom, Iso.symm_hom]
  monoidal

theorem rot_gam23_aux (c : K) (f : 𝟙_ E.C ⟶ ρ ⊗ tpow ρ 2) :
    nsRot ρ (tpow ρ 2) (f ≫ ρ ◁ gam2 E h hpt c) ≫ (tpowSuccIso ρ 2).hom =
      (nsRot ρ (tpow ρ 2) f ≫ (tpowSuccIso ρ 2).hom) ≫ gam12 E h hpt c :=
  (congrArg (· ≫ (tpowSuccIso ρ 2).hom)
    (nsRot_whiskerLeft (V := ρ) (T := tpow ρ 2) (T' := tpow ρ 2) f (gam2 E h hpt c))).trans
    ((Category.assoc _ _ _).trans ((congrArg (nsRot ρ (tpow ρ 2) f ≫ ·)
      (gam2_tpowSuccIso E h hpt c)).trans (Category.assoc _ _ _).symm))

/-- The rotation moves strands `2, 3` to strands `1, 2`. -/
theorem rot_gam23 (c : K) (f : 𝟙_ E.C ⟶ tpow ρ 3) :
    fsEnd ρ 2 (f ≫ gam23 E h hpt c) = fsEnd ρ 2 f ≫ gam12 E h hpt c :=
  rot_gam23_aux E h hpt c f

theorem gam12_comp (a b : K) :
    gam12 E h hpt a ≫ gam12 E h hpt b = gam12 E h hpt (E.mu h hpt a b) := by
  simp only [gam12, Category.assoc, Iso.hom_inv_id_assoc]
  rw [← comp_whiskerRight_assoc, E.gamN_comp]

theorem gam12_unit : gam12 E h hpt (uK h) = 𝟙 _ := by
  simp [gam12, gamN_unit]

theorem gam23_comp (a b : K) :
    gam23 E h hpt a ≫ gam23 E h hpt b = gam23 E h hpt (E.mu h hpt a b) := by
  simp only [gam23, gam2, ← MonoidalCategory.whiskerLeft_comp, Category.assoc,
    Iso.hom_inv_id_assoc]
  rw [← comp_whiskerRight_assoc, E.gamN_comp]

theorem gam23_unit : gam23 E h hpt (uK h) = 𝟙 _ := by
  simp [gam23, gam2, gamN_unit]

/-- The commutation scalar `β(h', g)`: the ratio of the two ways of moving the middle strand past
the `g`- and `h'`-channels (`Hom(ρ ⊗ g, h' ⊗ ρ)` is one-dimensional). -/
def betaC (g' g : K) : ℂ :=
  E.scS X ((E.rIso h hpt g).inv ≫ ((E.lIso h hpt g').inv ▷ E.S g.1) ≫
    (α_ (E.S g'.1) ρ (E.S g.1)).hom ≫ (E.S g'.1 ◁ (E.rIso h hpt g).hom) ≫ (E.lIso h hpt g').hom)

theorem middle_exchange (g' g : K) :
    ((E.lIso h hpt g').inv ▷ E.S g.1) ≫ (α_ (E.S g'.1) ρ (E.S g.1)).hom ≫
      (E.S g'.1 ◁ (E.rIso h hpt g).hom) =
    betaC E h hpt g' g • ((E.rIso h hpt g).hom ≫ (E.lIso h hpt g').inv) := by
  set M := ((E.lIso h hpt g').inv ▷ E.S g.1) ≫ (α_ (E.S g'.1) ρ (E.S g.1)).hom ≫
      (E.S g'.1 ◁ (E.rIso h hpt g).hom) with hM
  have hφ := (E.scS_smul_id X ((E.rIso h hpt g).inv ≫ M ≫ (E.lIso h hpt g').hom)).symm
  have : M = (E.rIso h hpt g).hom ≫ ((E.rIso h hpt g).inv ≫ M ≫ (E.lIso h hpt g').hom) ≫
      (E.lIso h hpt g').inv := by simp
  rw [this, hφ]
  simp only [Linear.smul_comp, Linear.comp_smul, Category.id_comp, betaC, hM, Category.assoc]

/-- **The Weyl relation** (spherical, no positivity): the strand actions `γ'_{12}(h')` and
`γ'_{23}(g)` commute up to the scalar `β(h', g)`. -/
theorem gam12_gam23_comm (g g' : K) :
    gam12 E h hpt g' ≫ gam23 E h hpt g =
      betaC E h hpt g' g • (gam23 E h hpt g ≫ gam12 E h hpt g') := by
  simp only [gam12, gam23, gam2, gamN, MonoidalLinear.smul_whiskerRight,
    MonoidalLinear.whiskerLeft_smul, Linear.comp_smul, Linear.smul_comp, smul_smul]
  simp only [gam]
  rw [strand_exchange_lhs, strand_exchange_rhs, middle_exchange]
  simp only [monoidalComp, MonoidalLinear.smul_whiskerRight, MonoidalLinear.whiskerLeft_smul,
    Linear.comp_smul, Linear.smul_comp, smul_smul]
  congr 1
  ring

/-- The action `v₀` (strands `1, 2`) on `W = Hom(𝟙, ρ^{⊗3})`. -/
def act12 (c : K) : Module.End ℂ (𝟙_ E.C ⟶ tpow ρ 3) := Linear.rightComp ℂ (𝟙_ E.C) (gam12 E h hpt c)

/-- The action `v₁` (strands `2, 3`) on `W = Hom(𝟙, ρ^{⊗3})`. -/
def act23 (c : K) : Module.End ℂ (𝟙_ E.C ⟶ tpow ρ 3) := Linear.rightComp ℂ (𝟙_ E.C) (gam23 E h hpt c)

theorem act12_apply (c : K) (f : 𝟙_ E.C ⟶ tpow ρ 3) : act12 E h hpt c f = f ≫ gam12 E h hpt c := rfl
theorem act23_apply (c : K) (f : 𝟙_ E.C ⟶ tpow ρ 3) : act23 E h hpt c f = f ≫ gam23 E h hpt c := rfl

/-- `E^{(3)}` has order three. -/
theorem fsEndLinear_cube : (E.fsEndLinear ρ 2) ^ 3 = 1 := by
  ext f
  rw [Module.End.pow_apply, Module.End.one_apply]
  exact fsEnd_iterate_eq_id ρ 2 f

omit h hpt in
theorem comp_unit_aux (u : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C))) (hu : u = 𝟙 _)
    (f : 𝟙_ E.C ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C))) : f ≫ u = f := by rw [hu, Category.comp_id]

omit h hpt in
theorem comp_mul_aux (a b c : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)))
    (habc : a ≫ b = c) (f : 𝟙_ E.C ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C))) : f ≫ c = (f ≫ a) ≫ b := by
  rw [← habc, Category.assoc]

omit h hpt in
theorem comm_aux (a b : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C))) (z : ℂ)
    (y : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)))
    (y' : ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)) ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C)))
    (hab : a ≫ b = z • (y ≫ y')) (f : 𝟙_ E.C ⟶ ρ ⊗ (ρ ⊗ (ρ ⊗ 𝟙_ E.C))) :
    (f ≫ a) ≫ b = z • ((f ≫ y) ≫ y') := by
  rw [Category.assoc, hab, Linear.comp_smul, Category.assoc]

include h hpt in
/-- **The categorical third-rotation datum.** For a spherical pointed rank-one extension with
irrational `d`, the strand actions `γ'_{12}`, `γ'_{23}` of `K` on `Hom(𝟙, ρ^{⊗3})` and the indicator
rotation `E^{(3)}_ρ` form a `ThirdRot.Data`, provided (i) the commutation pairing `betaC` of the
Weyl relation (`gam12_gam23_comm`, proved) is non-degenerate and (ii) the trivial-character
condition holds with some `λ`. -/
theorem exists_thirdRot_data (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (hnondeg : ∀ g, g ≠ uK h → ∃ g', betaC E h hpt g g' ≠ 1) (lam : K → ℂ)
    (hbranch : ∀ g g', E.mu h hpt g g' = uK h → ∀ f : 𝟙_ E.C ⟶ tpow ρ 3,
      fsEnd ρ 2 (f ≫ gam12 E h hpt g) = lam g • ((fsEnd ρ 2 f ≫ gam23 E h hpt g') ≫ gam12 E h hpt g')) :
    letI := kGroup E h hpt hirr
    ∃ D : ThirdRot.Data (𝟙_ E.C ⟶ tpow ρ 3) K, D.w = E.fsEndLinear ρ 2 := by
  let _ := kGroup E h hpt hirr
  have hmuc : ∀ a b, E.mu h hpt a b = E.mu h hpt b a := fun a b =>
    AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) a b
  have hadd : ∀ a b : K, a + b = E.mu h hpt a b := fun _ _ => rfl
  have hzero : (0 : K) = uK h := rfl
  have hneg : ∀ g : K, E.mu h hpt g (-g) = uK h := fun g => (exists_mu_inv h hpt g).choose_spec
  refine ⟨{
    v0 := act12 E h hpt
    v1 := act23 E h hpt
    β := betaC E h hpt
    w := E.fsEndLinear ρ 2
    lam := lam
    v0_zero := ?_
    v0_add := ?_
    v1_zero := ?_
    v1_add := ?_
    comm := ?_
    w_cube := fsEndLinear_cube E
    w_v1 := ?_
    branch := ?_
    nondeg := ?_ }, rfl⟩
  · ext f; exact comp_unit_aux E (gam12 E h hpt (uK h)) (gam12_unit E h hpt) f
  · intro a b; ext f
    change f ≫ gam12 E h hpt (E.mu h hpt a b) = (f ≫ gam12 E h hpt b) ≫ gam12 E h hpt a
    rw [hmuc a b]
    exact comp_mul_aux E _ _ _ (gam12_comp E h hpt b a) f
  · ext f; exact comp_unit_aux E (gam23 E h hpt (uK h)) (gam23_unit E h hpt) f
  · intro a b; ext f
    change f ≫ gam23 E h hpt (E.mu h hpt a b) = (f ≫ gam23 E h hpt b) ≫ gam23 E h hpt a
    rw [hmuc a b]
    exact comp_mul_aux E _ _ _ (gam23_comp E h hpt b a) f
  · intro g g'; ext f
    change (f ≫ gam12 E h hpt g') ≫ gam23 E h hpt g =
      betaC E h hpt g' g • ((f ≫ gam23 E h hpt g) ≫ gam12 E h hpt g')
    exact comm_aux E _ _ _ _ _ (gam12_gam23_comm E h hpt g g') f
  · intro g; ext f
    simp only [act12_apply, act23_apply, Module.End.mul_apply]
    exact rot_gam23 E h hpt g f
  · intro g; ext f
    simp only [act12_apply, act23_apply, Module.End.mul_apply, LinearMap.smul_apply]
    exact hbranch g (-g) (hneg g) f
  · intro g hg
    exact hnondeg g hg

include h hpt in
/-- **The third-rotation exclusion for spherical realizations (trivial-character branch).**
Let `E` be a spherical realization of a pointed rank-one extension with irrational `d`,
`κ = N k`, `N ≡ 2 (mod 3)`, `3 ∣ k`, `k > 0`. If the commutation pairing `betaC` of the strand
actions is non-degenerate and the trivial-character condition holds, we reach a contradiction. -/
theorem no_trivial_branch_of_two (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk0 : 0 < k) (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 2)
    (h3k : 3 ∣ k) (hnondeg : ∀ g, g ≠ uK h → ∃ g', betaC E h hpt g g' ≠ 1) (lam : K → ℂ)
    (hbranch : ∀ g g', E.mu h hpt g g' = uK h → ∀ f : 𝟙_ E.C ⟶ tpow ρ 3,
      fsEnd ρ 2 (f ≫ gam12 E h hpt g) = lam g • ((fsEnd ρ 2 f ≫ gam23 E h hpt g') ≫ gam12 E h hpt g')) :
    False := by
  let _ := kGroup E h hpt hirr
  obtain ⟨D, hD⟩ := exists_thirdRot_data E h hpt hirr hnondeg lam hbranch
  have hcard : Fintype.card K = R.rankOneN X := by
    rw [Fintype.card_subtype, Finset.filter_ne',
      ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]
  exact E.no_thirdRot_data_of_two h hirr k hk0 hk hN h3k hcard D hD

end SphericalRealization

end AutoTQFT
