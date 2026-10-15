import CoendTrace
import FrobeniusSemisimple

/-!
# The coend algebra is semisimple, with regular trace `N λ`

Non-pointed route, item A.2 (the "`H^*` link").  Let `E` be a spherical realization of a
rank-one extension `K ∪ {X}`, and let `𝒜 = coendAlg X ⊆ End(X ⊗ X)` be the span of the coend
operators `Γ_c(u, f) = (u ▷ X) ≫ α ≫ (X ◁ f)`, `c ∈ K` (`CoendTrace.lean`).  This file proves,
directly from the category and without Hopf reconstruction, the facts about `𝒜` that the
identification `𝒜 ≅ H^*` would provide:

* `coend_basis` : the operators `b_{c,i,j} = Γ_c(ψ'_i, q_j)` (frames of `X ⊗ c` and `c ⊗ X`) form
  a basis of `𝒜`, with explicit dual functionals `β_{c,i,j}(Z) = (d_c / d²) tr(Z ≫ y_{c,i,j})`,
  where `y_{c,i,j} = Γ_{c^*}(…) ∈ 𝒜` is built from the duality of `c` (`coeff_formula`,
  `beta_basis`).  Hence `dim 𝒜 = ∑_{c ∈ K} d_c² = N` (`finrank_coendAlg`).
* `trFun_nondeg` : the spherical trace pairing `(a, b) ↦ tr(a ≫ b)` is nondegenerate on `𝒜`.
* `regTrace_coendAlg0`, `regTrace_one` : the regular trace `a ↦ Tr(b ↦ a ≫ b | 𝒜)` vanishes on
  the non-unit channels and is `N` at `1`; so `χ_reg = N λ` where `λ` is the unit-channel
  coefficient, and `N · tr = d² · χ_reg` on `𝒜` (`regTrace_eq`).
* `coendSub_isSemisimple` : `𝒜` is a semisimple algebra.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

attribute [local instance 2000] RightRigidCategory.rightDual

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) (X : ι)

/-! ### The right absorption frame of `X ⊗ c` -/

theorem famM_X_tensor_S_ne (h : R.IsRankOneExtension X) {c : ι} (hc : c ≠ X) {l : ι}
    (hl : l ≠ X) : E.famM (E.S X ⊗ E.S c) l = 0 := by
  rw [← E.finrank_S_fam, ← E.mult, h.absorb_right c hc l]
  simp [hl]

theorem famM_X_tensor_S (h : R.IsRankOneExtension X) {c : ι} (hc : c ≠ X) :
    E.famM (E.S X ⊗ E.S c) X = R.N X X c := by
  rw [← E.finrank_S_fam, ← E.mult, h.absorb_right c hc X]
  simp

/-- **The absorption frame of `X ⊗ c`** for `c ∈ K`, of size `d_c`. -/
def frameR (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) :
    XFrame E X (E.S X ⊗ E.S c) where
  J := Fin (E.famM (E.S X ⊗ E.S c) X)
  ψ j := E.fι _ ⟨X, j⟩
  q j := E.fp _ ⟨X, j⟩
  orth i j := by
    split_ifs with hij
    · subst hij; exact E.fι_fp _ _
    · exact E.fι_fp_ne _ (fun h' => hij (by cases h'; rfl))
  total := by
    rw [← E.f_total (E.S X ⊗ E.S c), Fintype.sum_sigma, Finset.sum_eq_single X]
    · intro l _ hl
      have : E.famM (E.S X ⊗ E.S c) l = 0 := E.famM_X_tensor_S_ne X h hc hl
      apply Finset.sum_eq_zero
      intro j
      exact absurd j.2 (by omega)
    · simp

theorem frameR_card (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) :
    Fintype.card (E.frameR X h c hc).J = R.N X X c := by
  show Fintype.card (Fin _) = _
  rw [Fintype.card_fin]
  exact E.famM_X_tensor_S X h hc

variable {E X}

/-- Dual expansion of a morphism out of a frame object. -/
theorem XFrame.expand_out {B : E.C} (F : XFrame E X B) (θ : B ⟶ E.S X) :
    θ = ∑ j, E.scS X (F.ψ j ≫ θ) • F.q j := by
  conv_lhs => rw [← Category.id_comp θ, ← F.total, Preadditive.sum_comp]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Category.assoc]
  conv_lhs => rw [← E.scS_smul_id X (F.ψ j ≫ θ)]
  simp

/-! ### The trace of a coend operator -/

/-- `tr Γ_A(U, F) = tr(U ≫ X ◁ ptr(F) ≫ ρ)`. -/
theorem trR_coendOp (A : E.C) (U : E.S X ⟶ E.S X ⊗ A) (F : A ⊗ E.S X ⟶ E.S X) :
    trR (E.coendOp X A U F) =
      trR (U ≫ E.S X ◁ ptrR (E.S X) (F ≫ (λ_ (E.S X)).inv) ≫ (ρ_ (E.S X)).hom) := by
  have hG : (α_ (E.S X) A (E.S X)).hom ≫ E.S X ◁ F =
      ((α_ (E.S X) A (E.S X)).hom ≫ E.S X ◁ (F ≫ (λ_ (E.S X)).inv) ≫
        (α_ (E.S X) (𝟙_ E.C) (E.S X)).inv) ≫ (ρ_ (E.S X)).hom ▷ E.S X := by
    monoidal
  rw [trR_ptrR, coendOp, ptrR_comp_left, hG, ptrR_comp_right, ptrR_whiskerLeft]

/-! ### The dual elements -/

variable (E X)

/-- The `u`-part of the dual element `y_{c,i,j}`. -/
def dualU (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) (i : (E.frameR X h c hc).J) :
    E.S X ⟶ E.S X ⊗ (E.S c)ᘁ :=
  (ρ_ (E.S X)).inv ≫ E.S X ◁ η_ (E.S c) (E.S c)ᘁ ≫ (α_ (E.S X) (E.S c) (E.S c)ᘁ).inv ≫
    (E.frameR X h c hc).q i ▷ (E.S c)ᘁ

/-- The `f`-part of the dual element `y_{c,i,j}`. -/
def dualF (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) (j : (E.frameS X h c hc).J) :
    (E.S c)ᘁ ⊗ E.S X ⟶ E.S X :=
  (E.S c)ᘁ ◁ (E.frameS X h c hc).ψ j ≫ (α_ (E.S c)ᘁ (E.S c) (E.S X)).inv ≫
    ε_ (E.S c) (E.S c)ᘁ ▷ E.S X ≫ (λ_ (E.S X)).hom

/-- The dual element `y_{c,i,j} = Γ_{c^*}(dualU i, dualF j)`. -/
def dualElt (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) (i : (E.frameR X h c hc).J)
    (j : (E.frameS X h c hc).J) : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X :=
  E.coendOp X (E.S c)ᘁ (E.dualU X h c hc i) (E.dualF X h c hc j)

variable {E X}

/-- The zigzag step of the coefficient formula. -/
theorem dualU_zigzag (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (i : (E.frameR X h c hc).J) :
    E.dualU X h c hc i ▷ E.S c ≫ (α_ (E.S X) (E.S c)ᘁ (E.S c)).hom ≫
      E.S X ◁ ε_ (E.S c) (E.S c)ᘁ ≫ (ρ_ (E.S X)).hom = (E.frameR X h c hc).q i := by
  have key : (((ρ_ (E.S X)).inv ≫ E.S X ◁ η_ (E.S c) (E.S c)ᘁ ≫
      (α_ (E.S X) (E.S c) (E.S c)ᘁ).inv) ▷ E.S c ≫ (α_ (E.S X ⊗ E.S c) (E.S c)ᘁ (E.S c)).hom ≫
      (E.S X ⊗ E.S c) ◁ ε_ (E.S c) (E.S c)ᘁ ≫ (ρ_ (E.S X ⊗ E.S c)).hom) ≫
        (E.frameR X h c hc).q i = E.S X ◁ ((λ_ (E.S c)).inv ≫ η_ (E.S c) (E.S c)ᘁ ▷ E.S c ≫
        (α_ (E.S c) (E.S c)ᘁ (E.S c)).hom ≫ E.S c ◁ ε_ (E.S c) (E.S c)ᘁ ≫ (ρ_ (E.S c)).hom) ≫
        (E.frameR X h c hc).q i := by
    monoidal
  calc _ = E.S X ◁ ((λ_ (E.S c)).inv ≫ η_ (E.S c) (E.S c)ᘁ ▷ E.S c ≫
        (α_ (E.S c) (E.S c)ᘁ (E.S c)).hom ≫ E.S c ◁ ε_ (E.S c) (E.S c)ᘁ ≫ (ρ_ (E.S c)).hom) ≫
        (E.frameR X h c hc).q i := by
        rw [← key]
        simp only [dualU, comp_whiskerRight, Category.assoc]
        rw [associator_naturality_left_assoc, ← whisker_exchange_assoc, rightUnitor_naturality]
    _ = _ := by
        rw [ExactPairing.evaluation_coevaluation_assoc]
        simp

/-- **The coefficient formula**: `tr(Γ_A(u, f) ≫ y_{c,i,j}) = tr(u ≫ X ◁ ptr(f ≫ ψ_j) ≫ q'_i)`. -/
theorem coeff_formula (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (i : (E.frameR X h c hc).J) (j : (E.frameS X h c hc).J) (A : E.C)
    (u : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X) :
    trR (E.coendOp X A u f ≫ E.dualElt X h c hc i j) =
      trR (u ≫ E.S X ◁ ptrR (E.S X) (f ≫ (E.frameS X h c hc).ψ j) ≫
        (E.frameR X h c hc).q i) := by
  rw [dualElt, coendOp_comp, trR_coendOp]
  have hF : ((α_ (E.S c)ᘁ A (E.S X)).hom ≫ (E.S c)ᘁ ◁ f ≫ E.dualF X h c hc j) ≫
      (λ_ (E.S X)).inv = ((α_ (E.S c)ᘁ A (E.S X)).hom ≫
        (E.S c)ᘁ ◁ (f ≫ (E.frameS X h c hc).ψ j) ≫ (α_ (E.S c)ᘁ (E.S c) (E.S X)).inv) ≫
          ε_ (E.S c) (E.S c)ᘁ ▷ E.S X := by
    simp only [dualF, Category.assoc, MonoidalCategory.whiskerLeft_comp, Iso.hom_inv_id,
      Category.comp_id]
  rw [hF, ptrR_comp_right, ptrR_whiskerLeft]
  congr 1
  simp only [Category.assoc, MonoidalCategory.whiskerLeft_comp]
  congr 1
  rw [← associator_naturality_right_assoc, ← whisker_exchange_assoc, dualU_zigzag]

/-! ### Evaluation of the coefficient formula on the frame operators -/

theorem trR_id_S : E.toFusionRealization.sc (trR (𝟙 (E.S X))) = E.dimS X := rfl

/-- `ptr(q_{j'} ≫ ψ_j) = δ_{j'j} (d / d_c) · 1`. -/
theorem ptrR_frameS (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (j j' : (E.frameS X h c hc).J) :
    ptrR (E.S X) ((E.frameS X h c hc).q j' ≫ (E.frameS X h c hc).ψ j) =
      (if j = j' then E.dimS X / E.dimS c else 0) • 𝟙 (E.S c) := by
  apply (E.scS_eq_iff c _ _).1
  have h1 := E.sc_trR_S c (ptrR (E.S X) ((E.frameS X h c hc).q j' ≫ (E.frameS X h c hc).ψ j))
  rw [← trR_ptrR, trR_comp, (E.frameS X h c hc).orth] at h1
  have hc0 := E.dimS_ne_zero c
  split_ifs at h1 ⊢ with hjj
  · rw [trR_id_S] at h1
    field_simp
    exact h1.symm
  · simp only [trR, Limits.zero_comp, Limits.comp_zero, MonoidalPreadditive.zero_whiskerRight,
      FusionRealization.sc_zero] at h1
    exact (mul_eq_zero.mp h1.symm).resolve_right hc0

/-- `tr(ψ'_{i'} ≫ X ◁ (s · 1) ≫ q'_i) = s δ_{i'i} d`. -/
theorem trFun_frameR (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (i i' : (E.frameR X h c hc).J) (s : ℂ) :
    E.toFusionRealization.sc (trR ((E.frameR X h c hc).ψ i' ≫ E.S X ◁ (s • 𝟙 (E.S c)) ≫
      (E.frameR X h c hc).q i)) = s * (if i' = i then E.dimS X else 0) := by
  rw [MonoidalLinear.whiskerLeft_smul, MonoidalCategory.whiskerLeft_id, Linear.smul_comp,
    Linear.comp_smul, Category.id_comp, trR_smul, FusionRealization.sc_smul,
    (E.frameR X h c hc).orth]
  congr 1
  split_ifs
  · exact trR_id_S
  · simp [trR]

/-! ### The basis of the coend algebra -/

variable (E X) in
/-- Index set of the coend basis: `c ∈ K` and frame indices of `X ⊗ c` and `c ⊗ X`. -/
abbrev CIdx (h : R.IsRankOneExtension X) : Type :=
  Σ c : {c : ι // c ≠ X}, (E.frameR X h c.1 c.2).J × (E.frameS X h c.1 c.2).J

variable (E X) in
/-- The basis operators `b_{c,i,j} = Γ_c(ψ'_i, q_j)`. -/
def cbasis (h : R.IsRankOneExtension X) (p : E.CIdx X h) : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X :=
  E.coendOp X (E.S p.1.1) ((E.frameR X h p.1.1 p.1.2).ψ p.2.1) ((E.frameS X h p.1.1 p.1.2).q p.2.2)

variable (E X) in
/-- The dual elements `y_{c,i,j}`. -/
def cdual (h : R.IsRankOneExtension X) (p : E.CIdx X h) : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X :=
  E.dualElt X h p.1.1 p.1.2 p.2.1 p.2.2

variable (E X) in
/-- The dual functionals `β_{c,i,j}(Z) = (d_c / d²) tr(Z ≫ y_{c,i,j})`. -/
def cbeta (h : R.IsRankOneExtension X) (p : E.CIdx X h) :
    (E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) →ₗ[ℂ] ℂ :=
  (E.dimS p.1.1 / E.dimS X ^ 2) • ((E.trFun X).comp (Linear.rightComp ℂ _ (E.cdual X h p)))

theorem cbeta_apply (h : R.IsRankOneExtension X) (p : E.CIdx X h)
    (Z : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    E.cbeta X h p Z = E.dimS p.1.1 / E.dimS X ^ 2 * E.trFun X (Z ≫ E.cdual X h p) := rfl

/-- **Duality of the basis**: `β_p(b_q) = δ_{pq}`. -/
theorem cbeta_cbasis (h : R.IsRankOneExtension X) (p q : E.CIdx X h) :
    E.cbeta X h p (E.cbasis X h q) = if p = q then 1 else 0 := by
  obtain ⟨⟨c, hc⟩, i, j⟩ := p
  obtain ⟨⟨c', hc'⟩, i', j'⟩ := q
  rw [cbeta_apply]
  have hcf : E.trFun X (E.cbasis X h ⟨⟨c', hc'⟩, i', j'⟩ ≫ E.cdual X h ⟨⟨c, hc⟩, i, j⟩) =
      E.toFusionRealization.sc (trR ((E.frameR X h c' hc').ψ i' ≫ E.S X ◁
        ptrR (E.S X) ((E.frameS X h c' hc').q j' ≫ (E.frameS X h c hc).ψ j) ≫
          (E.frameR X h c hc).q i)) := by
    show E.toFusionRealization.sc (trR _) = _
    rw [cbasis, cdual, coeff_formula]
  rw [hcf]
  by_cases hcc : c' = c
  · subst hcc
    rw [ptrR_frameS]
    have := trFun_frameR h c' hc i i' (if j = j' then E.dimS X / E.dimS c' else 0)
    rw [this]
    have hX := E.dimS_ne_zero X
    have hc0 := E.dimS_ne_zero c'
    by_cases hii : i' = i
    · subst hii
      by_cases hjj : j = j'
      · subst hjj
        simp only [ite_true]
        field_simp
      · simp only [hjj, ite_false, zero_mul, mul_zero]
        rw [ite_eq_right_iff.mpr (fun hpq => absurd hpq ?_)]
        intro hpq
        simp only [Sigma.mk.inj_iff, heq_eq_eq, Prod.mk.injEq, true_and] at hpq
        exact hjj hpq
    · simp only [hii, ite_false, mul_zero]
      rw [ite_eq_right_iff.mpr (fun hpq => absurd hpq ?_)]
      intro hpq
      simp only [Sigma.mk.inj_iff, heq_eq_eq, Prod.mk.injEq, true_and] at hpq
      exact hii hpq.1.symm
  · rw [E.hom_S_eq_zero hcc (ptrR (E.S X) _)]
    simp only [MonoidalPreadditive.whiskerLeft_zero, Limits.zero_comp, Limits.comp_zero]
    rw [ite_eq_right_iff.mpr (fun hpq => absurd hpq ?_)]
    · simp [trR]
    · intro hpq
      simp only [Sigma.mk.inj_iff, Subtype.mk.injEq] at hpq
      exact hcc hpq.1.symm

theorem coendOp_add_right (A : E.C) (u : E.S X ⟶ E.S X ⊗ A) (f g : A ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A u (f + g) = E.coendOp X A u f + E.coendOp X A u g := by
  simp [coendOp]

theorem coendOp_sum_right (A : E.C) {J : Type*} (s : Finset J) (u : E.S X ⟶ E.S X ⊗ A)
    (f : J → (A ⊗ E.S X ⟶ E.S X)) :
    E.coendOp X A u (∑ j ∈ s, f j) = ∑ j ∈ s, E.coendOp X A u (f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [coendOp]
  | @insert a s ha ih => rw [Finset.sum_insert ha, coendOp_add_right, ih, Finset.sum_insert ha]

theorem cbasis_mem (h : R.IsRankOneExtension X) (p : E.CIdx X h) :
    E.cbasis X h p ∈ E.coendAlg X :=
  Submodule.subset_span ⟨p.1.1, p.1.2, _, _, rfl⟩

/-- The dual elements lie in the coend algebra (channel `c^* ∈ K`). -/
theorem cdual_mem (h : R.IsRankOneExtension X) (p : E.CIdx X h) :
    E.cdual X h p ∈ E.coendAlg X := by
  obtain ⟨φ⟩ := E.dual_iso p.1.1
  have hne : R.dual p.1.1 ≠ X := fun hd => p.1.2 ((h.dual_eq_X_iff _).1 hd)
  have : E.cdual X h p = E.coendOp X (E.S (R.dual p.1.1))
      (E.dualU X h p.1.1 p.1.2 p.2.1 ≫ E.S X ◁ φ.inv)
      (φ.hom ▷ E.S X ≫ E.dualF X h p.1.1 p.1.2 p.2.2) := by
    rw [← coendOp_dinat, Category.assoc, ← MonoidalCategory.whiskerLeft_comp, φ.inv_hom_id,
      MonoidalCategory.whiskerLeft_id, Category.comp_id]
    rfl
  rw [this]
  exact Submodule.subset_span ⟨_, hne, _, _, rfl⟩

/-- **The basis operators span the coend algebra.** -/
theorem coendAlg_le_span (h : R.IsRankOneExtension X) :
    E.coendAlg X ≤ Submodule.span ℂ (Set.range (E.cbasis X h)) := by
  apply Submodule.span_le.2
  rintro g ⟨c, hc, u, f, rfl⟩
  rw [(E.frameR X h c hc).expand u, (E.frameS X h c hc).expand_out f, coendOp_sum_left]
  refine Submodule.sum_mem _ fun i _ => ?_
  rw [coendOp_smul_left, coendOp_sum_right]
  refine Submodule.smul_mem _ _ (Submodule.sum_mem _ fun j _ => ?_)
  rw [coendOp_smul_right]
  exact Submodule.smul_mem _ _ (Submodule.subset_span ⟨⟨⟨c, hc⟩, i, j⟩, rfl⟩)

/-- **Expansion in the basis** with the dual functionals. -/
theorem coend_expand (h : R.IsRankOneExtension X) {Z : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X}
    (hZ : Z ∈ E.coendAlg X) : ∑ p, E.cbeta X h p Z • E.cbasis X h p = Z := by
  obtain ⟨a, rfl⟩ := (Submodule.mem_span_range_iff_exists_fun ℂ).1 (coendAlg_le_span h hZ)
  refine Finset.sum_congr rfl fun q _ => ?_
  rw [map_sum]
  simp only [map_smul, cbeta_cbasis, smul_eq_mul, mul_ite, mul_one, mul_zero,
    Finset.sum_ite_eq, Finset.mem_univ, ite_true]

theorem cbasis_linearIndependent (h : R.IsRankOneExtension X) :
    LinearIndependent ℂ (E.cbasis X h) := by
  rw [linearIndependent_iff']
  intro s g hg q hq
  have := congrArg (E.cbeta X h q) hg
  rw [map_sum, map_zero] at this
  simp only [map_smul, cbeta_cbasis, smul_eq_mul, mul_ite, mul_one, mul_zero,
    Finset.sum_ite_eq, hq, ite_true] at this
  exact this

theorem coendAlg_eq_span (h : R.IsRankOneExtension X) :
    E.coendAlg X = Submodule.span ℂ (Set.range (E.cbasis X h)) :=
  le_antisymm (coendAlg_le_span h)
    (Submodule.span_le.2 (by rintro _ ⟨p, rfl⟩; exact cbasis_mem h p))

theorem card_CIdx (h : R.IsRankOneExtension X) :
    Fintype.card (E.CIdx X h) = R.rankOneN X := by
  rw [Fintype.card_sigma, FusionRingData.rankOneN]
  simp only [Fintype.card_prod, frameR_card, frameS_card, ← sq]
  exact (Finset.sum_subtype (univ.erase X) (fun c => by simp) (fun c => R.N X X c ^ 2)).symm

/-- **`dim 𝒜 = N`.** -/
theorem finrank_coendAlg (h : R.IsRankOneExtension X) :
    finrank ℂ (E.coendAlg X) = R.rankOneN X := by
  rw [coendAlg_eq_span h, finrank_span_eq_card (cbasis_linearIndependent h), card_CIdx]

/-! ### The regular trace -/

variable (E X) in
/-- `Z ↦ ∑_p β_p(Z ≫ b_p)`: on `𝒜` this is the regular trace `Tr(b ↦ Z ≫ b | 𝒜)`. -/
def regFun (h : R.IsRankOneExtension X) : (E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) →ₗ[ℂ] ℂ :=
  ∑ p, (E.cbeta X h p).comp (Linear.rightComp ℂ _ (E.cbasis X h p))

theorem regFun_apply (h : R.IsRankOneExtension X) (Z : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    E.regFun X h Z = ∑ p, E.cbeta X h p (Z ≫ E.cbasis X h p) := by
  simp [regFun, LinearMap.sum_apply]

/-- The partial trace of `α ≫ c ◁ f'` vanishes for a non-unit channel `e`. -/
theorem ptrR_assoc_whiskerLeft_eq_zero {c e : ι} (heu : e ≠ R.unit)
    (f' : E.S e ⊗ E.S X ⟶ E.S X) :
    ptrR (E.S X) ((α_ (E.S c) (E.S e) (E.S X)).hom ≫ E.S c ◁ f') = 0 := by
  have hG : (α_ (E.S c) (E.S e) (E.S X)).hom ≫ E.S c ◁ f' =
      ((α_ (E.S c) (E.S e) (E.S X)).hom ≫ E.S c ◁ (f' ≫ (λ_ (E.S X)).inv) ≫
        (α_ (E.S c) (𝟙_ E.C) (E.S X)).inv) ≫ (ρ_ (E.S c)).hom ▷ E.S X := by
    monoidal
  rw [hG, ptrR_comp_right, ptrR_whiskerLeft, E.hom_S_unit_eq_zero heu (ptrR (E.S X) _)]
  simp

/-- **The regular trace vanishes on the non-unit channels** (generator form). -/
theorem regFun_gen (h : R.IsRankOneExtension X) {e : ι} (heu : e ≠ R.unit)
    (u' : E.S X ⟶ E.S X ⊗ E.S e) (f' : E.S e ⊗ E.S X ⟶ E.S X) :
    E.regFun X h (E.coendOp X (E.S e) u' f') = 0 := by
  rw [regFun_apply, Fintype.sum_sigma]
  refine Finset.sum_eq_zero fun c _ => ?_
  rw [Fintype.sum_prod_type]
  refine Finset.sum_eq_zero fun i _ => ?_
  simp only [cbeta_apply]
  rw [← Finset.mul_sum]
  apply mul_eq_zero_of_right
  have hterm : ∀ j : (E.frameS X h c.1 c.2).J,
      E.trFun X ((E.coendOp X (E.S e) u' f' ≫ E.cbasis X h ⟨c, i, j⟩) ≫ E.cdual X h ⟨c, i, j⟩) =
        E.toFusionRealization.sc (trR ((u' ≫ (E.frameR X h c.1 c.2).ψ i ▷ E.S e ≫
          (α_ (E.S X) (E.S c.1) (E.S e)).hom) ≫ E.S X ◁ ptrR (E.S X)
            (((α_ (E.S c.1) (E.S e) (E.S X)).hom ≫ E.S c.1 ◁ f' ≫ (E.frameS X h c.1 c.2).q j) ≫
              (E.frameS X h c.1 c.2).ψ j) ≫ (E.frameR X h c.1 c.2).q i)) := by
    intro j
    show E.toFusionRealization.sc (trR _) = _
    rw [cbasis, cdual, coendOp_comp, coeff_formula]
  simp only [hterm]
  rw [← FusionRealization.sc_sum, ← trR_sum, ← Preadditive.comp_sum, ← Preadditive.sum_comp,
    ← CategoryTheory.whiskerLeft_sum, ← ptrR_sum]
  have hsum : ∑ j : (E.frameS X h c.1 c.2).J, ((α_ (E.S c.1) (E.S e) (E.S X)).hom ≫
      E.S c.1 ◁ f' ≫ (E.frameS X h c.1 c.2).q j) ≫ (E.frameS X h c.1 c.2).ψ j =
      (α_ (E.S c.1) (E.S e) (E.S X)).hom ≫ E.S c.1 ◁ f' := by
    simp only [Category.assoc]
    rw [← Preadditive.comp_sum, ← Preadditive.comp_sum, (E.frameS X h c.1 c.2).total]
    simp
  rw [hsum, ptrR_assoc_whiskerLeft_eq_zero heu]
  simp [trR]

theorem regFun_coendAlg0 (h : R.IsRankOneExtension X) {Z : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X}
    (hZ : Z ∈ E.coendAlg0 X) : E.regFun X h Z = 0 := by
  have : E.coendAlg0 X ≤ LinearMap.ker (E.regFun X h) := by
    apply Submodule.span_le.2
    rintro g ⟨c, -, hcu, u, f, rfl⟩
    exact regFun_gen h hcu u f
  exact this hZ

theorem regFun_one (h : R.IsRankOneExtension X) :
    E.regFun X h (𝟙 _) = R.rankOneN X := by
  rw [regFun_apply]
  simp only [Category.id_comp, cbeta_cbasis, ite_true, Finset.sum_const, Finset.card_univ,
    card_CIdx, nsmul_eq_mul, mul_one]

/-- **`N · tr = d² · χ_reg` on the coend algebra** (`χ_reg = N λ`, `tr = d² λ`). -/
theorem regFun_eq (h : R.IsRankOneExtension X) {Z : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X}
    (hZ : Z ∈ E.coendAlg X) :
    (R.rankOneN X : ℂ) * E.trFun X Z = E.dimS X ^ 2 * E.regFun X h Z := by
  obtain ⟨y, hy, z, hz, rfl⟩ := Submodule.mem_sup.1 (coendAlg_le_sup hZ)
  obtain ⟨s, rfl⟩ := Submodule.mem_span_singleton.1 hy
  rw [map_add, map_add, map_smul, map_smul, trFun_one, trFun_coendAlg0 hz, regFun_one,
    regFun_coendAlg0 h hz, smul_eq_mul, smul_eq_mul]
  ring

/-! ### The coend algebra as a semisimple algebra -/

variable (E X) in
/-- **The coend algebra** `𝒜 ⊆ End(X ⊗ X)` as a `ℂ`-subalgebra (multiplication `a * b = b ≫ a`). -/
def coendSub (h : R.IsRankOneExtension X) : Subalgebra ℂ (End (E.S X ⊗ E.S X)) :=
  Submodule.toSubalgebra (E.coendAlg X : Submodule ℂ (End (E.S X ⊗ E.S X)))
    (one_mem_coendAlg h) (fun _ _ ha hb => comp_mem_coendAlg h hb ha)

instance (h : R.IsRankOneExtension X) : FiniteDimensional ℂ (E.coendSub X h) :=
  haveI : FiniteDimensional ℂ (End (E.S X ⊗ E.S X)) :=
    (inferInstance : FiniteDimensional ℂ (E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X))
  FiniteDimensional.finiteDimensional_submodule (E.coendSub X h).toSubmodule

/-- **The regular trace of `𝒜`**: `Tr(b ↦ b * a | 𝒜) = Tr(b ↦ a ≫ b | 𝒜) = regFun a`. -/
theorem trace_mulRight_coendSub (h : R.IsRankOneExtension X) (a : E.coendSub X h) :
    LinearMap.trace ℂ (E.coendSub X h) (LinearMap.mulRight ℂ a) = E.regFun X h a.1 := by
  rw [FrobeniusAlg.trace_eq_sum_frame'
    (fun p => (⟨E.cbasis X h p, cbasis_mem h p⟩ : E.coendSub X h))
    (fun p => (E.cbeta X h p).comp (E.coendSub X h).val.toLinearMap)]
  · rw [regFun_apply]
    rfl
  · intro x
    apply Subtype.ext
    simp only [LinearMap.coe_comp, Function.comp_apply, AlgHom.toLinearMap_apply,
      Subalgebra.coe_val, AddSubmonoidClass.coe_finsetSum, SetLike.val_smul]
    exact coend_expand h x.2

/-- `N · tr = d² · Tr(R_a)` on `𝒜`. -/
theorem trace_mulRight_coendSub_eq (h : R.IsRankOneExtension X) (a : E.coendSub X h) :
    LinearMap.trace ℂ (E.coendSub X h) (LinearMap.mulRight ℂ a) =
      (R.rankOneN X : ℂ) / E.dimS X ^ 2 * E.trFun X a.1 := by
  rw [trace_mulRight_coendSub, div_mul_eq_mul_div, regFun_eq h a.2]
  have := E.dimS_ne_zero X
  field_simp

/-- **The trace pairing is nondegenerate on `𝒜`.** -/
theorem trFun_nondeg (h : R.IsRankOneExtension X) {a : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X}
    (ha : a ∈ E.coendAlg X) (hnd : ∀ b ∈ E.coendAlg X, E.trFun X (a ≫ b) = 0) : a = 0 := by
  rw [← coend_expand h ha]
  refine Finset.sum_eq_zero fun p _ => ?_
  rw [cbeta_apply, hnd _ (cdual_mem h p)]
  simp

theorem one_le_rankOneN' (h : R.IsRankOneExtension X) : 1 ≤ R.rankOneN X := by
  rw [FusionRingData.rankOneN]
  calc 1 = R.N X X R.unit ^ 2 := by
        rw [R.pairing, h.self_dual, ite_eq_left rfl]; rfl
    _ ≤ ∑ c ∈ univ.erase X, R.N X X c ^ 2 :=
        Finset.single_le_sum (f := fun c => R.N X X c ^ 2) (fun _ _ => Nat.zero_le _)
          (Finset.mem_erase.2 ⟨h.ne_unit.symm, mem_univ _⟩)

/-- **The coend algebra is semisimple.** -/
theorem coendSub_isSemisimple (h : R.IsRankOneExtension X) :
    IsSemisimpleRing (E.coendSub X h) := by
  have hsym : ∀ a b : E.coendSub X h, E.trFun X (a * b).1 = E.trFun X (b * a).1 := by
    intro a b
    show E.toFusionRealization.sc (trR (b.1 ≫ a.1)) = E.toFusionRealization.sc (trR (a.1 ≫ b.1))
    rw [trR_comp]
  refine FrobeniusAlg.isSemisimpleRing_of_trace
    ((E.trFun X).comp (E.coendSub X h).val.toLinearMap) hsym ?_
    ((R.rankOneN X : ℂ) / E.dimS X ^ 2) ?_ (trace_mulRight_coendSub_eq h)
  · intro a ha
    apply Subtype.ext
    refine trFun_nondeg h a.2 fun b hb => ?_
    have := ha ⟨b, hb⟩
    rw [LinearMap.comp_apply, AlgHom.toLinearMap_apply, Subalgebra.coe_val, hsym] at this
    exact this
  · have h1 : (R.rankOneN X : ℂ) ≠ 0 := by
      have := one_le_rankOneN' h
      exact_mod_cast (show R.rankOneN X ≠ 0 by omega)
    exact div_ne_zero h1 (pow_ne_zero 2 (E.dimS_ne_zero X))

end SphericalRealization

end AutoTQFT
