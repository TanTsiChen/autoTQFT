import NearGroupMixed2

/-!
# A rigidity relation tying the recoupling data to `d`: `P₁₁ P'₁₁ = d⁻²`

Pointed route, item B.1 (rigidity relations).  For a spherical realization of a near-group ring
and any fusion basis, the unit-unit entries of the group-group blocks of `F = F^{ρρρ}_ρ` and of
its inverse satisfy

  `P_{1,1} · P'_{1,1} = d⁻²`        (`Pc_one_mul_Pic_one`)

where `d = dim ρ`.  Both entries depend on the chosen bases, but their product does not.

The proof goes through the Frobenius–Schur sign of the self-dual simple `ρ`:

* `fs_sign_exists` : for an isomorphism `ψ : ρ ≅ ρᘁ`, `(ψ ▷ ρ) ≫ ε = ν · (ρ ◁ ψ) ≫ cap` for a
  scalar `ν` (the space `Hom(ρ ⊗ ρ, 𝟙)` is a line);
* `fs_sign_sq` : `ν² = 1` (apply the relation twice, using naturality of the pivotal structure and
  `piv_{ρᘁ} = (piv_ρ⁻¹)ᘁ`);
* `loop_eq` : the self-duality loop `η₀ ≫ ε₀` equals `ν · d`;
* the two zigzag identities of the pairing `(η₀, ε₀)` then compute `P_{1,1}` and `P'_{1,1}` as
  inverse multiples of the loop, so the product is `(ν d)⁻² = d⁻²`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset PivotalStructure

attribute [local instance 2000] RightRigidCategory.rightDual

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (B : NGBasis E X J) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- `f ↦ (f ▷ ρ) ≫ ε` is injective on `Hom(A, ρᘁ)`. -/
theorem whiskerRight_eval_injective {A : E.C} {f g : A ⟶ ρᘁ}
    (hfg : f ▷ ρ ≫ ε_ ρ ρᘁ = g ▷ ρ ≫ ε_ ρ ρᘁ) : f = g := by
  have := congrArg (tensorRightHomEquiv A ρ ρᘁ (𝟙_ E.C)) hfg
  rw [tensorRightHomEquiv_whiskerRight_comp_evaluation,
    tensorRightHomEquiv_whiskerRight_comp_evaluation] at this
  simpa using congrArg (· ≫ (λ_ _).hom) this

include B h in
/-- `Hom(ρ ⊗ ρ, 𝟙)` is a line: any two maps are proportional to a nonzero one. -/
theorem to_unit_prop (f g : ρ ⊗ ρ ⟶ 𝟙_ E.C) (hg : g ≠ 0) : ∃ ν : ℂ, f = ν • g := by
  have hf := to_unit_eq B h f
  have hg' := to_unit_eq B h g
  set a := E.scS (uK h).1 (B.s (uK h) ≫ f ≫ (phiU E h).inv)
  set b := E.scS (uK h).1 (B.s (uK h) ≫ g ≫ (phiU E h).inv)
  have hb : b ≠ 0 := by
    intro hb0
    apply hg
    rw [hb0, zero_smul] at hg'
    rw [← Category.comp_id g, ← (phiU E h).inv_hom_id, ← Category.assoc, hg', zero_comp]
  refine ⟨a / b, ?_⟩
  apply (cancel_mono (phiU E h).inv).1
  rw [hf, Linear.smul_comp, hg', smul_smul, div_mul_cancel₀ _ hb]

/-- `dim ρ = η ≫ cap`. -/
theorem dim_eq_cap : dim ρ = η_ ρ ρᘁ ≫ capR ρ := by
  show trR (𝟙 ρ) = _
  rw [trR_eq_capR]
  simp

theorem capR_ne_zero : capR ρ ≠ 0 := by
  intro h0
  have := E.dimS_ne_zero X
  apply this
  rw [SphericalRealization.dimS, dim_eq_cap, h0, comp_zero]
  exact FusionRealization.sc_zero _

include B h in
/-- **The Frobenius–Schur sign**: `(ψ ▷ ρ) ≫ ε = ν · (ρ ◁ ψ) ≫ cap`. -/
theorem fs_sign_exists (ψ : ρ ≅ ρᘁ) :
    ∃ ν : ℂ, ψ.hom ▷ ρ ≫ ε_ ρ ρᘁ = ν • (ρ ◁ ψ.hom ≫ capR ρ) := by
  apply to_unit_prop B h
  intro h0
  apply capR_ne_zero (E := E) (X := X)
  rw [← Category.id_comp (capR ρ), ← MonoidalCategory.whiskerLeft_id, ← ψ.inv_hom_id,
    MonoidalCategory.whiskerLeft_comp, Category.assoc, h0, comp_zero]

/-- The cap rewritten through the pivotal structure and the mate of `ψ`. -/
theorem whiskerLeft_cap (ψ : ρ ⟶ ρᘁ) :
    ρ ◁ ψ ≫ capR ρ = ((piv ρ).hom ≫ ψᘁ) ▷ ρ ≫ ε_ ρ ρᘁ := by
  simp only [capR, comp_whiskerRight, Category.assoc]
  rw [whisker_exchange_assoc, ← rightAdjointMate_comp_evaluation]

theorem rightAdjointMate_smul {A A' : E.C} (z : ℂ) (f : A ⟶ A') : (z • f)ᘁ = z • fᘁ := by
  simp [rightAdjointMate]

/-- **`ν² = 1`.** -/
theorem fs_sign_sq (ψ : ρ ≅ ρᘁ) (ν : ℂ)
    (hν : ψ.hom ▷ ρ ≫ ε_ ρ ρᘁ = ν • (ρ ◁ ψ.hom ≫ capR ρ)) : ν ^ 2 = 1 := by
  -- `ψ = ν (piv ≫ ψᘁ)`
  have h1 : ψ.hom = ν • ((piv ρ).hom ≫ ψ.homᘁ) := by
    apply whiskerRight_eval_injective
    rw [hν, whiskerLeft_cap, MonoidalLinear.smul_whiskerRight, Linear.smul_comp]
  -- apply the mate
  have h2 : ψ.homᘁ = ν • (ψ.homᘁᘁ ≫ (piv ρ).homᘁ) := by
    conv_lhs => rw [h1]
    rw [rightAdjointMate_smul, comp_rightAdjointMate]
  have h3 : ψ.hom = (ν ^ 2) • ψ.hom := by
    conv_lhs => rw [h1, h2]
    rw [Linear.comp_smul, smul_smul, ← sq, ← Category.assoc, ← PivotalStructure.naturality,
      Category.assoc, pivotal_rightDual, ← comp_rightAdjointMate, Iso.hom_inv_id,
      rightAdjointMate_id, Category.comp_id]
  have h4 : (1 - ν ^ 2) • ψ.hom = 0 := by rw [sub_smul, one_smul, ← h3, sub_self]
  rcases smul_eq_zero.mp h4 with h5 | h5
  · linear_combination -h5
  · exfalso
    exact S_not_isZero (E := E) X
      ((IsZero.iff_id_eq_zero _).2 (by rw [← ψ.hom_inv_id, h5, zero_comp]))

/-- The self-duality coevaluation `η₀ = η ≫ (ρ ◁ ψ⁻¹)`. -/
def eta0 (ψ : ρ ≅ ρᘁ) : 𝟙_ E.C ⟶ ρ ⊗ ρ := η_ ρ ρᘁ ≫ ρ ◁ ψ.inv

/-- The self-duality evaluation `ε₀ = (ψ ▷ ρ) ≫ ε`. -/
def eps0 (ψ : ρ ≅ ρᘁ) : ρ ⊗ ρ ⟶ 𝟙_ E.C := ψ.hom ▷ ρ ≫ ε_ ρ ρᘁ

@[reassoc]
theorem zigzag1 (ψ : ρ ≅ ρᘁ) :
    eta0 ψ ▷ ρ ≫ (α_ ρ ρ ρ).hom ≫ ρ ◁ eps0 ψ = (λ_ ρ).hom ≫ (ρ_ ρ).inv :=
  @ExactPairing.evaluation_coevaluation E.C _ _ ρ ρ (exactPairingCongrRight ψ)

@[reassoc]
theorem zigzag2 (ψ : ρ ≅ ρᘁ) :
    ρ ◁ eta0 ψ ≫ (α_ ρ ρ ρ).inv ≫ eps0 ψ ▷ ρ = (ρ_ ρ).hom ≫ (λ_ ρ).inv :=
  @ExactPairing.coevaluation_evaluation E.C _ _ ρ ρ (exactPairingCongrRight ψ)

/-- **The self-duality loop** `η₀ ≫ ε₀ = ν · dim ρ`. -/
theorem loop_eq (ψ : ρ ≅ ρᘁ) (ν : ℂ)
    (hν : ψ.hom ▷ ρ ≫ ε_ ρ ρᘁ = ν • (ρ ◁ ψ.hom ≫ capR ρ)) :
    eta0 ψ ≫ eps0 ψ = ν • dim ρ := by
  rw [eta0, eps0, Category.assoc, hν, Linear.comp_smul, ← Category.assoc (ρ ◁ ψ.inv),
    ← MonoidalCategory.whiskerLeft_comp, Iso.inv_hom_id, MonoidalCategory.whiskerLeft_id,
    Category.id_comp, dim_eq_cap, Linear.comp_smul]

include B h in
/-- **Rigidity relation `P_{1,1} P'_{1,1} = d⁻²`.** -/
theorem Pc_one_mul_Pic_one :
    Pc B h hpt (uK h) (uK h) * Pic B h hpt (uK h) (uK h) = ((E.dimS X)⁻¹) ^ 2 := by
  obtain ⟨ψ⟩ := nonempty_iso_rightDual B h
  obtain ⟨ν, hν⟩ := fs_sign_exists B h ψ
  have hν2 := fs_sign_sq ψ ν hν
  set φ := phiU E h
  set s := B.s (uK h)
  set q := B.q (uK h)
  set l := E.lIso h hpt (uK h)
  set r := E.rIso h hpt (uK h)
  set su := E.scS (uK h).1
  have hs := from_unit_eq B h (eta0 ψ)
  have hq := to_unit_eq B h (eps0 ψ)
  set a := su (φ.hom ≫ eta0 ψ ≫ q)
  set b := su (s ≫ eps0 ψ ≫ φ.inv)
  -- `a b = ν d`
  have hab : a * b = ν * E.dimS X := by
    have e1 : φ.hom ≫ (eta0 ψ ≫ eps0 ψ) ≫ φ.inv = (a * b) • 𝟙 _ := by
      rw [← Category.assoc, ← Category.assoc, hs, Category.assoc, Linear.smul_comp, hq,
        Linear.comp_smul, B.sq, smul_smul]
    rw [loop_eq ψ ν hν, ← E.toFusionRealization.smul_sc (dim ρ), smul_smul] at e1
    simp only [Linear.smul_comp, Linear.comp_smul, Category.id_comp, Iso.hom_inv_id] at e1
    have := smul_left_injective ℂ (id_nonzero (E.S (uK h).1)) e1
    simpa [SphericalRealization.dimS] using this.symm
  have hab0 : a * b ≠ 0 := by
    rw [hab]
    refine mul_ne_zero ?_ (E.dimS_ne_zero X)
    rintro rfl
    norm_num at hν2
  have ha : a ≠ 0 := left_ne_zero_of_mul hab0
  have hb : b ≠ 0 := right_ne_zero_of_mul hab0
  -- express `s` and `q` through the self-duality pairing
  have hs' : s = a⁻¹ • (φ.hom ≫ eta0 ψ) := by rw [hs, smul_smul, inv_mul_cancel₀ ha, one_smul]
  have hq' : q = b⁻¹ • (eps0 ψ ≫ φ.inv) := by rw [hq, smul_smul, inv_mul_cancel₀ hb, one_smul]
  -- the two entries
  have hP : Pc B h hpt (uK h) (uK h) = (a * b)⁻¹ *
      E.scS X (l.inv ≫ φ.hom ▷ ρ ≫ (λ_ ρ).hom ≫ (ρ_ ρ).inv ≫ ρ ◁ φ.inv ≫ r.hom) := by
    have : l.inv ≫ s ▷ ρ ≫ (α_ ρ ρ ρ).hom ≫ ρ ◁ q ≫ r.hom = (a * b)⁻¹ •
        (l.inv ≫ φ.hom ▷ ρ ≫ (λ_ ρ).hom ≫ (ρ_ ρ).inv ≫ ρ ◁ φ.inv ≫ r.hom) := by
      rw [hs', hq', MonoidalLinear.smul_whiskerRight, MonoidalLinear.whiskerLeft_smul]
      simp only [Linear.smul_comp, Linear.comp_smul, smul_smul, comp_whiskerRight,
        MonoidalCategory.whiskerLeft_comp, Category.assoc, zigzag1_assoc]
      rw [mul_inv_rev]
    rw [Pc, this, map_smul, smul_eq_mul]
  have hP' : Pic B h hpt (uK h) (uK h) = (a * b)⁻¹ *
      E.scS X (r.inv ≫ ρ ◁ φ.hom ≫ (ρ_ ρ).hom ≫ (λ_ ρ).inv ≫ φ.inv ▷ ρ ≫ l.hom) := by
    have : r.inv ≫ ρ ◁ s ≫ (α_ ρ ρ ρ).inv ≫ q ▷ ρ ≫ l.hom = (a * b)⁻¹ •
        (r.inv ≫ ρ ◁ φ.hom ≫ (ρ_ ρ).hom ≫ (λ_ ρ).inv ≫ φ.inv ▷ ρ ≫ l.hom) := by
      rw [hs', hq', MonoidalLinear.smul_whiskerRight, MonoidalLinear.whiskerLeft_smul]
      simp only [Linear.smul_comp, Linear.comp_smul, smul_smul, comp_whiskerRight,
        MonoidalCategory.whiskerLeft_comp, Category.assoc, zigzag2_assoc]
      rw [mul_inv_rev]
    rw [Pic, this, map_smul, smul_eq_mul]
  rw [hP, hP', mul_mul_mul_comm, ← scS_comp (E := E) (X := X)]
  have hid : (l.inv ≫ φ.hom ▷ ρ ≫ (λ_ ρ).hom ≫ (ρ_ ρ).inv ≫ ρ ◁ φ.inv ≫ r.hom) ≫
      (r.inv ≫ ρ ◁ φ.hom ≫ (ρ_ ρ).hom ≫ (λ_ ρ).inv ≫ φ.inv ▷ ρ ≫ l.hom) = 𝟙 _ := by
    simp only [Category.assoc, Iso.hom_inv_id_assoc]
    rw [← MonoidalCategory.whiskerLeft_comp_assoc, Iso.inv_hom_id,
      MonoidalCategory.whiskerLeft_id, Category.id_comp, Iso.inv_hom_id_assoc,
      Iso.hom_inv_id_assoc, ← comp_whiskerRight_assoc, Iso.hom_inv_id, id_whiskerRight,
      Category.id_comp, Iso.inv_hom_id]
  rw [hid, scS_one, mul_one, hab, ← mul_inv,
    show ν * E.dimS X * (ν * E.dimS X) = ν ^ 2 * E.dimS X ^ 2 by ring, hν2, one_mul, inv_pow]

end SphericalRealization


/-- **The mixed system with the dimension and the rigidity relation**: `NGMixedSystem2` together
with the dimension `d` (`d² = |G| + κ d`, `d` irrational) and the rigidity relation
`P_{1,1} P'_{1,1} = d⁻²`. -/
structure NGDimSystem (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ) extends
    NGMixedSystem2 G k κ where
  /-- The dimension of `ρ`. -/
  d : ℂ
  d_quad : d ^ 2 = (Fintype.card G : ℂ) + (κ : ℂ) * d
  d_irr : d ∉ Set.range (algebraMap ℚ ℂ)
  /-- The rigidity relation `P_{1,1} P'_{1,1} = d⁻²`. -/
  P_rigid : Pm one one * Pi one one = d⁻¹ ^ 2

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

include h hpt in
/-- **Every spherical realization of a near-group ring with irrational `d` and `κ = N k` yields a
solution of `NGDimSystem K k κ`.** -/
theorem dimSystem_nonempty (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * k) :
    Nonempty (NGDimSystem {c : ι // c ≠ X} k (R.N X X X)) := by
  classical
  obtain ⟨f, hf⟩ := heisenberg_T_basis h hpt hirr k hk
  let B := (E.stdBasis X hpt).ofBasis f
  let S := rigidSystem B h hpt hirr
  have hinv : ∀ g, ∃ g', E.mu h hpt g g' = uK h := exists_mu_inv h hpt
  let ginv : {c : ι // c ≠ X} → {c : ι // c ≠ X} := fun g => (hinv g).choose
  have hcomm : ∀ a b, E.mu h hpt a b = E.mu h hpt b a := fun a b =>
    AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) a b
  exact ⟨{ S with
    mul := E.mu h hpt
    ginv := ginv
    mul_comm := hcomm
    mul_inj := E.mu_injective h hpt
    mul_ginv := fun g => (hinv g).choose_spec
    lam := fun g => E.trH R.unit (E.gam h hpt g)
    U_heis := fun g y s x r =>
      Uc_heis h hpt (E.stdBasis X hpt) f hf g (ginv g) (hinv g).choose_spec y x s r
    W := Wc B h hpt
    W_nondeg := Wc_nondeg B h hpt
    mixed_rrrg := mixed_pentagon_rrrg B h hpt
    V := Vc B h hpt
    V_nondeg := Vc_nondeg B h hpt
    mixed_grrr := mixed_pentagon_grrr B h hpt
    mixed_rgrr := mixed_pentagon_rgrr B h hpt
    mixed_rrgr := mixed_pentagon_rrgr B h hpt
    pentagon_left_group := pentagon_left_group B h hpt
    d := E.dimS X
    d_quad := E.dim_quadratic_card h hpt
    d_irr := hirr
    P_rigid := Pc_one_mul_Pic_one B h hpt }⟩

end SphericalRealization

end AutoTQFT
