import AbsorptionFiber

/-!
# The coend action on `X ⊗ X` and its spherical trace

Non-pointed route, item A.2 (`NONPOINTED_ROUTE.tex`, Lemma "Coend action and spherical trace",
formalization targets 3 and 4, categorical part).

For an object `A`, `u : X ⟶ X ⊗ A` and `f : A ⊗ X ⟶ X` put
`Γ_A(u, f) = (u ▷ X) ≫ α ≫ (X ◁ f) : X ⊗ X ⟶ X ⊗ X` (`coendOp`).  For `A = c ∈ K` these are the
operators `Γ(a^c_{ij})` of the route, attached to the coefficient elements of the coend
`⊕_c ω(c)^* ⊗ ω(c)` (right/left absorption maps of `c`).

* `coendOp_dinat` : the coend (dinaturality) relation `Γ_{A'}(u ≫ X ◁ g, f) = Γ_A(u, g ▷ X ≫ f)`.
* `coendOp_comp` : the multiplication formula `Γ_A(u, f) ≫ Γ_B(u', f') = Γ_{B ⊗ A}(…)`.
* `coendOp_unit`, `coendOp_unit_S` : the unit; operators of the unit channel are scalars.
* `coendOp_decomp` : decomposition of `Γ_B` over the simple summands of `B`.
* `coendAlg` : the span of all `Γ_c`, `c ∈ K`; it contains `1` (`one_mem_coendAlg`) and is closed
  under composition (`comp_mem_coendAlg`), i.e. it is a unital subalgebra of `End(X ⊗ X)`; it is
  `ℂ·1 + coendAlg⁰` where `coendAlg⁰` is spanned by the non-unit channels
  (`coendAlg_le_sup`).
* `trR_coendOp_eq_zero` : **partial-trace vanishing**: `tr Γ_A(u, f) = 0` whenever
  `Hom(A, 𝟙) = 0`; in particular for every simple `c ≠ 1`.
* `coend_character_identity` : **the coend trace identity** in Hom-space form: for every
  `a ∈ coendAlg⁰`,
  `∑_{c ∈ K} d_c · Tr(a | Hom(c, X ⊗ X)) + d · Tr(a | Hom(X, X ⊗ X)) = 0`,
  while for `a = 1` the left side is `d²` (`coend_character_identity_one`).  Equivalently
  `tr_𝒞(a) = d² λ(a)` with `λ` the unit-channel coefficient, which is well defined because
  `1 ∉ coendAlg⁰` (`one_not_mem_coendAlg0`).

Not formalized: the identification of `coendAlg` with the dual Hopf algebra `H^*` of the
absorption fiber functor and the regular-character formula `χ_reg = N λ` (semisimple Hopf algebra
theory).  Given those, the arithmetic consequences (`T ≅ k·reg`, degree matching, the
`Rep(S₃)` exclusion) are proved in `NonPointedDegrees.lean`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

attribute [local instance 2000] RightRigidCategory.rightDual

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) (X : ι)

/-- The coend operator `Γ_A(u, f) = (u ▷ X) ≫ α ≫ (X ◁ f)` on `X ⊗ X`. -/
def coendOp (A : E.C) (u : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X) :
    E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X :=
  u ▷ E.S X ≫ (α_ (E.S X) A (E.S X)).hom ≫ E.S X ◁ f

variable {E X}

/-- **The coend relation** (dinaturality in the channel object). -/
theorem coendOp_dinat {A A' : E.C} (g : A ⟶ A') (u : E.S X ⟶ E.S X ⊗ A)
    (f : A' ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A' (u ≫ E.S X ◁ g) f = E.coendOp X A u (g ▷ E.S X ≫ f) := by
  simp only [coendOp, comp_whiskerRight, MonoidalCategory.whiskerLeft_comp, Category.assoc]
  rw [associator_naturality_middle_assoc]

/-- **The multiplication formula**: `Γ_A(u, f) ≫ Γ_B(u', f') = Γ_{B ⊗ A}(U, F)` with
`U = u ≫ u' ▷ A ≫ α` and `F = α ≫ B ◁ f ≫ f'`. -/
theorem coendOp_comp {A B : E.C} (u : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X)
    (u' : E.S X ⟶ E.S X ⊗ B) (f' : B ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A u f ≫ E.coendOp X B u' f' =
      E.coendOp X (B ⊗ A) (u ≫ u' ▷ A ≫ (α_ (E.S X) B A).hom)
        ((α_ B A (E.S X)).hom ≫ B ◁ f ≫ f') := by
  simp only [coendOp, Category.assoc]
  rw [whisker_exchange_assoc]
  monoidal

/-- The unit operator. -/
theorem coendOp_unit : E.coendOp X (𝟙_ E.C) (ρ_ (E.S X)).inv (λ_ (E.S X)).hom = 𝟙 _ := by
  simp only [coendOp]
  monoidal

theorem coendOp_add_left (A : E.C) (u v : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A (u + v) f = E.coendOp X A u f + E.coendOp X A v f := by
  simp [coendOp]

theorem coendOp_sum_left (A : E.C) {J : Type*} (s : Finset J) (u : J → (E.S X ⟶ E.S X ⊗ A))
    (f : A ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A (∑ j ∈ s, u j) f = ∑ j ∈ s, E.coendOp X A (u j) f := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [coendOp]
  | @insert a s ha ih => rw [Finset.sum_insert ha, coendOp_add_left, ih, Finset.sum_insert ha]

theorem coendOp_smul_left (A : E.C) (z : ℂ) (u : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A (z • u) f = z • E.coendOp X A u f := by
  simp [coendOp]

theorem coendOp_smul_right (A : E.C) (z : ℂ) (u : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X) :
    E.coendOp X A u (z • f) = z • E.coendOp X A u f := by
  simp [coendOp]

/-- **Decomposition over simple channels**: `Γ_B(u, f) = ∑_p Γ_{S_p}(u ≫ X ◁ π_p, ι_p ▷ X ≫ f)`
for the chosen decomposition of `B`. -/
theorem coendOp_decomp (B : E.C) (u : E.S X ⟶ E.S X ⊗ B) (f : B ⊗ E.S X ⟶ E.S X) :
    E.coendOp X B u f = ∑ p, E.coendOp X (E.S p.1) (u ≫ E.S X ◁ E.fp B p)
      (E.fι B p ▷ E.S X ≫ f) := by
  conv_lhs => rw [← Category.comp_id u, ← MonoidalCategory.whiskerLeft_id, ← E.f_total B,
    CategoryTheory.whiskerLeft_sum, Preadditive.comp_sum, coendOp_sum_left]
  refine Finset.sum_congr rfl fun p _ => ?_
  rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc, coendOp_dinat]

/-! ### Partial-trace vanishing -/

/-- **Partial-trace vanishing**: if `Hom(A, 𝟙) = 0` then `tr Γ_A(u, f) = 0`. -/
theorem trR_coendOp_eq_zero {A : E.C} (hA : ∀ g : A ⟶ 𝟙_ E.C, g = 0)
    (u : E.S X ⟶ E.S X ⊗ A) (f : A ⊗ E.S X ⟶ E.S X) : trR (E.coendOp X A u f) = 0 := by
  have hG : (α_ (E.S X) A (E.S X)).hom ≫ E.S X ◁ f =
      ((α_ (E.S X) A (E.S X)).hom ≫ E.S X ◁ (f ≫ (λ_ (E.S X)).inv) ≫
        (α_ (E.S X) (𝟙_ E.C) (E.S X)).inv) ≫ (ρ_ (E.S X)).hom ▷ E.S X := by
    monoidal
  rw [trR_ptrR, coendOp, ptrR_comp_left, hG, ptrR_comp_right, ptrR_whiskerLeft,
    hA (ptrR (E.S X) _)]
  simp [trR]

variable (E) in
/-- `Hom(c, 𝟙) = 0` for a simple `c ≠ 1`. -/
theorem hom_S_unit_eq_zero {c : ι} (hc : c ≠ R.unit) (g : E.S c ⟶ 𝟙_ E.C) : g = 0 := by
  obtain ⟨φ⟩ := E.unit_iso
  have h0 := E.hom_S_eq_zero hc (g ≫ φ.inv)
  rw [← Category.comp_id g, ← φ.inv_hom_id, ← Category.assoc, h0, Limits.zero_comp]

/-- The unit channel gives scalars: `Γ_{S 1}(u, f) = s · 1`. -/
theorem coendOp_unit_S (u : E.S X ⟶ E.S X ⊗ E.S R.unit) (f : E.S R.unit ⊗ E.S X ⟶ E.S X) :
    ∃ s : ℂ, E.coendOp X (E.S R.unit) u f = s • 𝟙 _ := by
  obtain ⟨φ⟩ := E.unit_iso
  have h1 : E.coendOp X (E.S R.unit) u f =
      E.coendOp X (𝟙_ E.C) (u ≫ E.S X ◁ φ.hom) (φ.inv ▷ E.S X ≫ f) := by
    rw [coendOp_dinat]
    simp
  set a := E.scS X (u ≫ E.S X ◁ φ.hom ≫ (ρ_ (E.S X)).hom)
  set b := E.scS X ((λ_ (E.S X)).inv ≫ φ.inv ▷ E.S X ≫ f)
  have hu : u ≫ E.S X ◁ φ.hom = a • (ρ_ (E.S X)).inv := by
    rw [show a • (ρ_ (E.S X)).inv = (a • 𝟙 (E.S X)) ≫ (ρ_ (E.S X)).inv by simp,
      E.scS_smul_id X]
    simp
  have hf : φ.inv ▷ E.S X ≫ f = b • (λ_ (E.S X)).hom := by
    rw [show b • (λ_ (E.S X)).hom = (λ_ (E.S X)).hom ≫ (b • 𝟙 (E.S X)) by simp,
      E.scS_smul_id X]
    simp
  refine ⟨a * b, ?_⟩
  rw [h1, hu, hf, coendOp_smul_left, coendOp_smul_right, coendOp_unit, smul_smul, mul_comm]

/-! ### The coend algebra -/

variable (E X)

/-- The span of the coend operators `Γ_c(u, f)`, `c ∈ K`. -/
def coendAlg : Submodule ℂ (E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :=
  Submodule.span ℂ {g | ∃ (c : ι) (_ : c ≠ X) (u : E.S X ⟶ E.S X ⊗ E.S c)
    (f : E.S c ⊗ E.S X ⟶ E.S X), g = E.coendOp X (E.S c) u f}

/-- The span of the coend operators of the non-unit channels `c ∈ K`, `c ≠ 1`. -/
def coendAlg0 : Submodule ℂ (E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :=
  Submodule.span ℂ {g | ∃ (c : ι) (_ : c ≠ X) (_ : c ≠ R.unit) (u : E.S X ⟶ E.S X ⊗ E.S c)
    (f : E.S c ⊗ E.S X ⟶ E.S X), g = E.coendOp X (E.S c) u f}

variable {E X}

/-- `1 ∈ coendAlg`. -/
theorem one_mem_coendAlg (h : R.IsRankOneExtension X) : 𝟙 _ ∈ E.coendAlg X := by
  obtain ⟨φ⟩ := E.unit_iso
  apply Submodule.subset_span
  refine ⟨R.unit, h.ne_unit.symm, (ρ_ (E.S X)).inv ≫ E.S X ◁ φ.inv,
    φ.hom ▷ E.S X ≫ (λ_ (E.S X)).hom, ?_⟩
  rw [coendOp_dinat, ← Category.assoc, ← comp_whiskerRight, φ.inv_hom_id, id_whiskerRight,
    Category.id_comp, coendOp_unit]

/-- Products of two generators lie in `coendAlg`. -/
theorem comp_gen_mem (h : R.IsRankOneExtension X) {c e : ι} (hc : c ≠ X) (he : e ≠ X)
    (u : E.S X ⟶ E.S X ⊗ E.S c) (f : E.S c ⊗ E.S X ⟶ E.S X)
    (u' : E.S X ⟶ E.S X ⊗ E.S e) (f' : E.S e ⊗ E.S X ⟶ E.S X) :
    E.coendOp X (E.S c) u f ≫ E.coendOp X (E.S e) u' f' ∈ E.coendAlg X := by
  rw [coendOp_comp, coendOp_decomp]
  refine Submodule.sum_mem _ fun p _ => Submodule.subset_span ⟨p.1, ?_, _, _, rfl⟩
  intro hp
  have hpos := p.2.2
  have h0 : E.famM (E.S e ⊗ E.S c) X = 0 := by
    rw [← E.finrank_S_fam, ← E.mult, h.N_K_K_X he hc]
  have : E.famM (E.S e ⊗ E.S c) p.1 = 0 := by rw [hp]; exact h0
  omega

/-- **`coendAlg` is closed under composition.** -/
theorem comp_mem_coendAlg (h : R.IsRankOneExtension X) {a b : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X}
    (ha : a ∈ E.coendAlg X) (hb : b ∈ E.coendAlg X) : a ≫ b ∈ E.coendAlg X := by
  induction hb using Submodule.span_induction with
  | mem x hx =>
    obtain ⟨e, he, u', f', rfl⟩ := hx
    induction ha using Submodule.span_induction with
    | mem y hy =>
      obtain ⟨c, hc, u, f, rfl⟩ := hy
      exact comp_gen_mem h hc he u f u' f'
    | zero => simp
    | add y z _ _ h1 h2 => rw [Preadditive.add_comp]; exact add_mem h1 h2
    | smul r y _ hy => rw [Linear.smul_comp]; exact Submodule.smul_mem _ r hy
  | zero => simp
  | add x y _ _ h1 h2 => rw [Preadditive.comp_add]; exact add_mem h1 h2
  | smul r x _ hx => rw [Linear.comp_smul]; exact Submodule.smul_mem _ r hx

/-- **`coendAlg = ℂ·1 + coendAlg⁰`**: the unit channel contributes only scalars. -/
theorem coendAlg_le_sup :
    E.coendAlg X ≤ Submodule.span ℂ {𝟙 _} ⊔ E.coendAlg0 X := by
  apply Submodule.span_le.2
  rintro g ⟨c, hc, u, f, rfl⟩
  by_cases hcu : c = R.unit
  · subst hcu
    obtain ⟨s, hs⟩ := coendOp_unit_S u f
    rw [hs]
    exact Submodule.mem_sup_left (Submodule.smul_mem _ s (Submodule.subset_span rfl))
  · exact Submodule.mem_sup_right (Submodule.subset_span ⟨c, hc, hcu, u, f, rfl⟩)

theorem coendAlg0_le : E.coendAlg0 X ≤ E.coendAlg X := by
  apply Submodule.span_le.2
  rintro g ⟨c, hc, -, u, f, rfl⟩
  exact Submodule.subset_span ⟨c, hc, u, f, rfl⟩

/-! ### The trace identity -/

variable (E) in
/-- The spherical trace as a linear functional on `End(X ⊗ X)`. -/
def trFun (X : ι) : (E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) →ₗ[ℂ] ℂ where
  toFun a := E.toFusionRealization.sc (trR a)
  map_add' a b := by rw [trR_add, FusionRealization.sc_add]
  map_smul' z a := by rw [trR_smul, FusionRealization.sc_smul]; rfl

/-- **The trace vanishes on the non-unit channels.** -/
theorem trFun_coendAlg0 {a : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X} (ha : a ∈ E.coendAlg0 X) :
    E.trFun X a = 0 := by
  have : E.coendAlg0 X ≤ LinearMap.ker (E.trFun X) := by
    apply Submodule.span_le.2
    rintro g ⟨c, hc, hcu, u, f, rfl⟩
    show E.toFusionRealization.sc (trR _) = 0
    rw [trR_coendOp_eq_zero (E.hom_S_unit_eq_zero hcu)]
    exact FusionRealization.sc_zero _
  exact this ha

theorem trFun_one : E.trFun X (𝟙 _) = E.dimS X ^ 2 := by
  show E.toFusionRealization.sc (dim (E.S X ⊗ E.S X)) = _
  rw [dim_tensor, FusionRealization.sc_comp, sq]
  rfl

/-- `1 ∉ coendAlg⁰`, so the unit-channel coefficient `λ` is well defined on `coendAlg`. -/
theorem one_not_mem_coendAlg0 : 𝟙 _ ∉ E.coendAlg0 X := by
  intro h1
  have := trFun_coendAlg0 h1
  rw [trFun_one] at this
  exact pow_ne_zero 2 (E.dimS_ne_zero X) this

/-- The trace of an operator on `X ⊗ X` restricted to `Hom(S_i, X ⊗ X)`. -/
def homTrace (i : ι) (a : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) : ℂ :=
  LinearMap.trace ℂ (E.S i ⟶ E.S X ⊗ E.S X) (Linear.rightComp ℂ (E.S i) a)

/-- The trace decomposition `tr(a) = ∑_{c ∈ K} d_c Tr(a | W_c) + d Tr(a | T)`. -/
theorem trFun_eq_homTrace (h : R.IsRankOneExtension X) (a : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X) :
    E.trFun X a = ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * homTrace c a +
      E.dimS X * homTrace X a := by
  show E.toFusionRealization.sc (trR a) = _
  rw [E.sc_trR_eq_sum, ← Finset.sum_erase_add _ _ (mem_univ X)]
  congr 1
  refine Finset.sum_congr rfl fun c hc => ?_
  rw [E.dimS_eq_coeff h c (Finset.ne_of_mem_erase hc)]
  rfl

/-- **The coend trace identity (non-unit channels).**  For every `a` in the span of the coend
operators of the channels `c ∈ K`, `c ≠ 1`:
`∑_{c ∈ K} d_c · Tr(a | Hom(c, X ⊗ X)) + d · Tr(a | Hom(X, X ⊗ X)) = 0`. -/
theorem coend_character_identity (h : R.IsRankOneExtension X)
    {a : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X} (ha : a ∈ E.coendAlg0 X) :
    ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * homTrace c a + E.dimS X * homTrace X a = 0 := by
  rw [← trFun_eq_homTrace h, trFun_coendAlg0 ha]

/-- **The coend trace identity (unit channel).** -/
theorem coend_character_identity_one (h : R.IsRankOneExtension X) :
    ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * homTrace c (𝟙 (E.S X ⊗ E.S X)) +
      E.dimS X * homTrace X (𝟙 (E.S X ⊗ E.S X)) = E.dimS X ^ 2 := by
  rw [← trFun_eq_homTrace h, trFun_one]

/-- **The coend trace identity, combined form**: for `a = s · 1 + a₀` with `a₀ ∈ coendAlg⁰`
(every element of `coendAlg` has this form, `coendAlg_le_sup`),
`∑_{c ∈ K} d_c Tr(a | W_c) + d Tr(a | T) = d² s`, i.e. `tr = d² λ` on `coendAlg`. -/
theorem coend_character_identity_general (h : R.IsRankOneExtension X) (s : ℂ)
    {a₀ : E.S X ⊗ E.S X ⟶ E.S X ⊗ E.S X} (ha : a₀ ∈ E.coendAlg0 X) :
    ∑ c ∈ univ.erase X, (R.N X X c : ℂ) * homTrace c (s • 𝟙 _ + a₀) +
      E.dimS X * homTrace X (s • 𝟙 _ + a₀) = E.dimS X ^ 2 * s := by
  rw [← trFun_eq_homTrace h, map_add, map_smul, trFun_one, trFun_coendAlg0 ha, smul_eq_mul]
  ring

end SphericalRealization

end AutoTQFT
