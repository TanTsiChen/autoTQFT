import NearGroupSwap

/-!
# Rigidity of the unit channel: the pairings `Q_{1;··}` and `R_{··;1}` are non-degenerate

In a near-group realization the group channel `1 ∈ K` is the unit object. Its entries in the
block `F = F^{ρρρ}_ρ = (P Q; R L)` are Frobenius rotations:

* `Q_{1;ij} = ⟨t_j, Rot(t_i)⟩` with `Rot(t) = (t ▷ ρ) ≫ α ≫ (ρ ◁ q_1) ≫ r_1 : ρ ⊗ ρ ⟶ ρ`;
* `R_{uv;1} = ⟨Rot'(p_u), p_v⟩` with `Rot'(p) = ℓ_1⁻¹ ≫ (s_1 ▷ ρ) ≫ α ≫ (ρ ◁ p) : ρ ⟶ ρ ⊗ ρ`.

**Theorem** (`Qc_one_nondeg`, `Rc_one_nondeg`). Both matrices are non-degenerate, for every
spherical (indeed every rigid) realization and every fusion basis. The proof uses an exact
pairing `ρ ⊣ ρ` (built from the rigid structure and the self-duality of `ρ`), the fact that
`Hom(ρ ⊗ ρ, 𝟙)` and `Hom(𝟙, ρ ⊗ ρ)` are lines, and the hom-set bijections
`tensorRightHomEquiv`, `tensorLeftHomEquiv` ("pulling a string"). No positivity is used.

These are the rigidity equations missing from `NGRecouplingSystem`: they exclude the swap
solution of `NearGroupSwap.lean` (which has `Q = R = 0`). `NGRigidSystem` is the extended
algebraic system, and `SphericalRealization.rigidSystem` shows that every realization yields one.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (B : NGBasis E X J) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

variable (E) in
/-- A chosen identification of the labelled unit with the tensor unit. -/
def phiU (h : R.IsRankOneExtension X) : E.S (uK h).1 ≅ 𝟙_ E.C := E.unit_iso.some

include h in
/-- `Hom(ρ ⊗ ρ, 𝟙)` is the line spanned by `q_1`. -/
theorem to_unit_eq (f : ρ ⊗ ρ ⟶ 𝟙_ E.C) :
    f ≫ (phiU E h).inv =
      E.scS (uK h).1 (B.s (uK h) ≫ f ≫ (phiU E h).inv) • B.q (uK h) := by
  conv_lhs => rw [← Category.id_comp f, ← B.total]
  rw [Preadditive.add_comp, Preadditive.add_comp, Preadditive.sum_comp, Preadditive.sum_comp,
    Preadditive.sum_comp, Preadditive.sum_comp,
    Finset.sum_eq_zero (s := (Finset.univ : Finset J)) (fun a _ => by
      have hz : B.t a ≫ f ≫ (phiU E h).inv = 0 := E.hom_S_eq_zero h.ne_unit _
      rw [Category.assoc, Category.assoc, hz, comp_zero]), add_zero,
    Finset.sum_eq_single (uK h) (fun g _ hg => by
      have hg' : g.1 ≠ (uK h).1 := fun e => hg (Subtype.ext e)
      have hz : B.s g ≫ f ≫ (phiU E h).inv = 0 := E.hom_S_eq_zero hg' _
      rw [Category.assoc, Category.assoc, hz, comp_zero]) (by simp)]
  have hs : E.scS (uK h).1 (B.s (uK h) ≫ f ≫ (phiU E h).inv) • 𝟙 _ =
      B.s (uK h) ≫ f ≫ (phiU E h).inv := E.scS_smul_id _ _
  rw [Category.assoc, Category.assoc]
  conv_lhs => rw [← hs]
  rw [Linear.comp_smul, Category.comp_id]

include h in
/-- `Hom(𝟙, ρ ⊗ ρ)` is the line spanned by `s_1`. -/
theorem from_unit_eq (f : 𝟙_ E.C ⟶ ρ ⊗ ρ) :
    (phiU E h).hom ≫ f =
      E.scS (uK h).1 ((phiU E h).hom ≫ f ≫ B.q (uK h)) • B.s (uK h) := by
  conv_lhs => rw [← Category.comp_id ((phiU E h).hom ≫ f), ← B.total]
  rw [Preadditive.comp_add, Preadditive.comp_sum, Preadditive.comp_sum,
    Finset.sum_eq_zero (s := (Finset.univ : Finset J)) (fun a _ => by
      have hz : (phiU E h).hom ≫ f ≫ B.p a = 0 := E.hom_S_eq_zero (Ne.symm h.ne_unit) _
      rw [Category.assoc, ← Category.assoc f, ← Category.assoc, hz, zero_comp]),
    add_zero,
    Finset.sum_eq_single (uK h) (fun g _ hg => by
      have hg' : (uK h).1 ≠ g.1 := fun e => hg (Subtype.ext e.symm)
      have hz : (phiU E h).hom ≫ f ≫ B.q g = 0 := E.hom_S_eq_zero hg' _
      rw [Category.assoc, ← Category.assoc f, ← Category.assoc, hz, zero_comp]) (by simp)]
  have hs : (phiU E h).hom ≫ f ≫ B.q (uK h) =
      E.scS (uK h).1 ((phiU E h).hom ≫ f ≫ B.q (uK h)) • 𝟙 _ := (E.scS_smul_id _ _).symm
  conv_lhs => rw [← Category.assoc, Category.assoc (phiU E h).hom f, hs]
  rw [Linear.smul_comp, Category.id_comp]

/-- `ρ` is not a zero object. -/
theorem S_not_isZero (i : ι) : ¬ IsZero (E.S i) := Simple.not_isZero _

include B h in
/-- **`ρ` is self-dual**: `ρ ≅ ρᘁ` (from the non-zero pairing `q_1`). -/
theorem nonempty_iso_rightDual : Nonempty (ρ ≅ ρᘁ) := by
  set q'' : ρ ⊗ ρ ⟶ 𝟙_ E.C := B.q (uK h) ≫ (phiU E h).hom
  have hq : q'' ≠ 0 := by
    intro h0
    have := B.sq (uK h)
    have h1 : B.s (uK h) ≫ q'' ≫ (phiU E h).inv = 𝟙 _ := by
      simp only [q'', Category.assoc, Iso.hom_inv_id, Category.comp_id, this]
    rw [h0, zero_comp, comp_zero] at h1
    exact S_not_isZero (E := E) (uK h).1 ((IsZero.iff_id_eq_zero _).2 h1.symm)
  set f := (tensorRightHomEquiv ρ ρ ρᘁ (𝟙_ E.C)) q''
  have hf : f ≠ 0 := by
    intro h0
    apply hq
    have := (tensorRightHomEquiv ρ ρ ρᘁ (𝟙_ E.C)).left_inv q''
    rw [← this]
    change (tensorRightHomEquiv ρ ρ ρᘁ (𝟙_ E.C)).symm f = 0
    rw [h0]
    simp [tensorRightHomEquiv]
  have hψ : f ≫ (λ_ _).hom ≠ 0 := by
    intro h0
    apply hf
    rw [← Category.comp_id f, ← Iso.hom_inv_id (λ_ (ρᘁ)), ← Category.assoc, h0, zero_comp]
  have : Simple (ρᘁ) := Simple.of_iso (E.dual_iso X).some.symm
  have := isIso_of_hom_simple hψ
  exact ⟨asIso (f ≫ (λ_ _).hom)⟩

include h in
set_option warn.classDefReducibility false in
/-- An exact pairing `ρ ⊣ ρ` (`ε : ρ ⊗ ρ ⟶ 𝟙`, `η : 𝟙 ⟶ ρ ⊗ ρ`). -/
def selfPairing : ExactPairing ρ ρ :=
  exactPairingCongrRight (nonempty_iso_rightDual B h).some

variable (E X) in
theorem lam_rho_ne_zero : (λ_ ρ).hom ≫ (ρ_ ρ).inv ≠ 0 := by
  intro h3
  apply S_not_isZero (E := E) X
  rw [IsZero.iff_id_eq_zero]
  have : 𝟙 ρ = (λ_ ρ).inv ≫ ((λ_ ρ).hom ≫ (ρ_ ρ).inv) ≫ (ρ_ ρ).hom := by simp
  rw [this, h3, zero_comp, comp_zero]

theorem ε_ne_zero (P : ExactPairing ρ ρ) : ε_ ρ ρ ≠ 0 := by
  intro h0
  have := ExactPairing.evaluation_coevaluation ρ ρ
  rw [h0, MonoidalPreadditive.whiskerLeft_zero, comp_zero, comp_zero] at this
  exact lam_rho_ne_zero E X this.symm

theorem η_ne_zero (P : ExactPairing ρ ρ) : η_ ρ ρ ≠ 0 := by
  intro h0
  have := ExactPairing.evaluation_coevaluation ρ ρ
  rw [h0, MonoidalPreadditive.zero_whiskerRight, zero_comp] at this
  exact lam_rho_ne_zero E X this.symm

/-- The Frobenius rotation `Rot(t) = (t ▷ ρ) ≫ α ≫ (ρ ◁ q_1) ≫ r_1` (so that
`Q_{1;ij} = ⟨t_j, Rot(t_i)⟩`). -/
def rotR (t : ρ ⟶ ρ ⊗ ρ) : ρ ⊗ ρ ⟶ ρ :=
  (t ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q (uK h)) ≫ (E.rIso h hpt (uK h)).hom

/-- The Frobenius rotation `Rot'(p) = ℓ_1⁻¹ ≫ (s_1 ▷ ρ) ≫ α ≫ (ρ ◁ p)` (so that
`R_{uv;1} = ⟨Rot'(p_u), p_v⟩`). -/
def rotL (p : ρ ⊗ ρ ⟶ ρ) : ρ ⟶ ρ ⊗ ρ :=
  (E.lIso h hpt (uK h)).inv ≫ (B.s (uK h) ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ p)

/-- **`Rot` is injective.** -/
theorem rotR_injective (t : ρ ⟶ ρ ⊗ ρ) (ht : rotR B h hpt t = 0) : t = 0 := by
  let P := selfPairing B h
  set c := E.scS (uK h).1 (B.s (uK h) ≫ ε_ ρ ρ ≫ (phiU E h).inv)
  have hq := to_unit_eq B h (ε_ ρ ρ)
  have hc : c ≠ 0 := by
    intro h0
    rw [show E.scS (uK h).1 (B.s (uK h) ≫ ε_ ρ ρ ≫ (phiU E h).inv) = c from rfl, h0, zero_smul]
      at hq
    apply ε_ne_zero P
    rw [← Category.comp_id (ε_ ρ ρ), ← Iso.inv_hom_id (phiU E h), ← Category.assoc, hq,
      zero_comp]
  have hq1 : B.q (uK h) = c⁻¹ • (ε_ ρ ρ ≫ (phiU E h).inv) := by
    rw [hq, smul_smul, inv_mul_cancel₀ hc, one_smul]
  set θ : ρ ⊗ 𝟙_ E.C ⟶ ρ := (ρ ◁ (phiU E h).inv) ≫ (E.rIso h hpt (uK h)).hom
  have hkey : rotR B h hpt t =
      c⁻¹ • ((tensorRightHomEquiv ρ ρ ρ ρ).symm t ≫ (ρ_ ρ).inv ≫ θ) := by
    simp only [rotR, hq1, tensorRightHomEquiv, Equiv.coe_fn_symm_mk, θ,
      MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul, Category.assoc,
      MonoidalCategory.whiskerLeft_comp, Iso.hom_inv_id_assoc]
  rw [hkey] at ht
  have h2 : (tensorRightHomEquiv ρ ρ ρ ρ).symm t ≫ (ρ_ ρ).inv ≫ θ = 0 :=
    (smul_eq_zero.mp ht).resolve_left (inv_ne_zero hc)
  have h3 : (tensorRightHomEquiv ρ ρ ρ ρ).symm t = 0 := by
    have : IsIso ((ρ_ ρ).inv ≫ θ) := by simp only [θ]; infer_instance
    rw [← cancel_mono ((ρ_ ρ).inv ≫ θ), h2, zero_comp]
  have h4 : (tensorRightHomEquiv ρ ρ ρ ρ) ((tensorRightHomEquiv ρ ρ ρ ρ).symm t) = t :=
    Equiv.apply_symm_apply _ _
  rw [← h4, h3]
  simp [tensorRightHomEquiv]

/-- **`Rot'` is injective.** -/
theorem rotL_injective (p : ρ ⊗ ρ ⟶ ρ) (hp : rotL B h hpt p = 0) : p = 0 := by
  let P := selfPairing B h
  set c := E.scS (uK h).1 ((phiU E h).hom ≫ η_ ρ ρ ≫ B.q (uK h))
  have hs := from_unit_eq B h (η_ ρ ρ)
  have hc : c ≠ 0 := by
    intro h0
    rw [show E.scS (uK h).1 ((phiU E h).hom ≫ η_ ρ ρ ≫ B.q (uK h)) = c from rfl, h0, zero_smul]
      at hs
    apply η_ne_zero P
    rw [← Category.id_comp (η_ ρ ρ), ← Iso.inv_hom_id (phiU E h), Category.assoc, hs,
      comp_zero]
  have hs1 : B.s (uK h) = c⁻¹ • ((phiU E h).hom ≫ η_ ρ ρ) := by
    rw [hs, smul_smul, inv_mul_cancel₀ hc, one_smul]
  set θ : ρ ⟶ 𝟙_ E.C ⊗ ρ := (E.lIso h hpt (uK h)).inv ≫ ((phiU E h).hom ▷ ρ)
  have hkey : rotL B h hpt p =
      c⁻¹ • (θ ≫ (λ_ ρ).hom ≫ (tensorLeftHomEquiv ρ ρ ρ ρ) p) := by
    simp only [rotL, hs1, tensorLeftHomEquiv, Equiv.coe_fn_mk, θ,
      MonoidalLinear.smul_whiskerRight, Linear.smul_comp, Linear.comp_smul, Category.assoc,
      MonoidalCategory.comp_whiskerRight, Iso.hom_inv_id_assoc]
  rw [hkey] at hp
  have h2 : θ ≫ (λ_ ρ).hom ≫ (tensorLeftHomEquiv ρ ρ ρ ρ) p = 0 :=
    (smul_eq_zero.mp hp).resolve_left (inv_ne_zero hc)
  have h3 : (tensorLeftHomEquiv ρ ρ ρ ρ) p = 0 := by
    have : IsIso (θ ≫ (λ_ ρ).hom) := by simp only [θ]; infer_instance
    rw [← cancel_epi (θ ≫ (λ_ ρ).hom), Category.assoc, h2, comp_zero]
  have h4 : (tensorLeftHomEquiv ρ ρ ρ ρ).symm ((tensorLeftHomEquiv ρ ρ ρ ρ) p) = p :=
    Equiv.symm_apply_apply _ _
  rw [← h4, h3]
  simp [tensorLeftHomEquiv]

/-- **Rigidity of the unit row**: the matrix `(Q_{1;ij})_{ij}` has trivial left kernel. -/
theorem Qc_one_nondeg (x : J → ℂ) (hx : ∀ j, ∑ i, x i * Qc B h hpt (uK h) i j = 0) :
    x = 0 := by
  set t : ρ ⟶ ρ ⊗ ρ := ∑ i, x i • B.t i
  have hrot : rotR B h hpt t = 0 := by
    rw [expand_out B (rotR B h hpt t)]
    refine Finset.sum_eq_zero fun j _ => ?_
    have : E.scS X (B.t j ≫ rotR B h hpt t) = ∑ i, x i * Qc B h hpt (uK h) i j := by
      simp only [t, rotR, Qc, CategoryTheory.sum_whiskerRight,
        MonoidalLinear.smul_whiskerRight, Preadditive.sum_comp, Linear.smul_comp, map_sum,
        map_smul, smul_eq_mul, Preadditive.comp_sum, Linear.comp_smul]
    rw [this, hx j, zero_smul]
  have ht := rotR_injective B h hpt t hrot
  funext w
  have := congrArg (fun f => E.scS X (f ≫ B.p w)) ht
  simp only [t, Preadditive.sum_comp, Linear.smul_comp, B.tp, map_sum, map_smul, smul_eq_mul,
    zero_comp, map_zero] at this
  rw [Finset.sum_eq_single w (fun v _ hv => by simp [hv]) (by simp)] at this
  simpa [scS_one] using this

/-- **Rigidity of the unit column**: the matrix `(R_{uv;1})_{uv}` has trivial left kernel. -/
theorem Rc_one_nondeg (y : J → ℂ) (hy : ∀ v, ∑ u, y u * Rc B h hpt u v (uK h) = 0) :
    y = 0 := by
  set p : ρ ⊗ ρ ⟶ ρ := ∑ u, y u • B.p u
  have hrot : rotL B h hpt p = 0 := by
    rw [expand_in B (rotL B h hpt p)]
    refine Finset.sum_eq_zero fun v _ => ?_
    have : E.scS X (rotL B h hpt p ≫ B.p v) = ∑ u, y u * Rc B h hpt u v (uK h) := by
      simp only [p, rotL, Rc, CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
        Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul,
        map_sum, map_smul, smul_eq_mul, Category.assoc]
    rw [this, hy v, zero_smul]
  have hp := rotL_injective B h hpt p hrot
  funext w
  have := congrArg (fun f => E.scS X (B.t w ≫ f)) hp
  simp only [p, Preadditive.comp_sum, Linear.comp_smul, B.tp, map_sum, map_smul, smul_eq_mul,
    comp_zero, map_zero] at this
  rw [Finset.sum_eq_single w (fun v _ hv => by simp [Ne.symm hv]) (by simp)] at this
  simpa [scS_one] using this

end SphericalRealization

/-- **The rigid recoupling system**: `NGRecouplingSystem` together with the rigidity equations of
the unit channel (non-degeneracy of the pairings `Q_{1;··}` and `R_{··;1}`). -/
structure NGRigidSystem (G J : Type) [Fintype G] [DecidableEq G] [Fintype J]
    [DecidableEq J] (κ : ℕ) extends NGRecouplingSystem G J κ where
  Q_one_nondeg : ∀ x : J → ℂ, (∀ j, ∑ i, x i * Qm one i j = 0) → x = 0
  R_one_nondeg : ∀ y : J → ℂ, (∀ v, ∑ u, y u * Rm u v one = 0) → y = 0

/-- The rigidity equations exclude the swap solution as soon as `κ ≥ 1`. -/
theorem NGRecouplingSystem.swap_not_rigid {G J : Type} [Fintype G] [DecidableEq G] [Fintype J]
    [DecidableEq J] [Nonempty J] (κ : ℕ) (hJ : Fintype.card J = κ) (one : G)
    (U : G → J → J → ℂ) (c : ℂ) (hU1 : ∀ w l, U one w l = c⁻¹ * if l = w then 1 else 0)
    (hUtr : ∀ g, g ≠ one → ∑ w, U g w w = 0) :
    ¬ (∀ x : J → ℂ, (∀ j, ∑ i, x i * (NGRecouplingSystem.swap κ hJ one U c hU1 hUtr).Qm
      (NGRecouplingSystem.swap κ hJ one U c hU1 hUtr).one i j = 0) → x = 0) := by
  intro hnd
  have := congrFun (hnd (fun _ => 1) (fun j => by simp [NGRecouplingSystem.swap]))
    (Classical.arbitrary J)
  simp at this

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]

/-- **Every spherical realization of a near-group ring with irrational `d` yields a solution of
the rigid recoupling system**, for any choice of fusion basis. -/
def rigidSystem (B : NGBasis E X J) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    NGRigidSystem {c : ι // c ≠ X} J (R.N X X X) where
  toNGRecouplingSystem := recouplingSystem B h hpt hirr
  Q_one_nondeg := Qc_one_nondeg B h hpt
  R_one_nondeg := Rc_one_nondeg B h hpt

end SphericalRealization

end AutoTQFT
