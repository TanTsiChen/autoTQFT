module

public import Mathlib


/-!
# Round 56: Conjecture S (subadditivity of the stable isotropic index) — proved

Self-contained (no lattices).  `X` is a finite-dimensional `F₂`-vector space and
`ω : X → F₂` an arbitrary function (the anomaly: the project's type-zero quantity
`c − d_a + 2 bᵀH⁻¹b` always lies in `4ℤ` (`R11.typeZero_quantity_mod_four`), so
`ω(a) := (that quantity)/4 mod 2 ∈ F₂`, and `ω(a) = 0` iff `a` has type zero).  No degree
assumption is needed anywhere below: cubic, quartic or arbitrary `ω` all work.

* `IsIso ω V`: `ω` vanishes on the subspace `V`.  `isoIndex ω` (= `ι(X, ω)`): the largest
  dimension of such a subspace.
* `osum ω₁ ω₂` (`ω₁ ⊕ ω₂` on `X₁ × X₂`), `powF ω k` (`ω^{⊕k}` on `Fin k → X`), and the stable
  index `nuSt ω = sup_k ι(ω^{⊕k}) / k` (`ν_st`).
* **`fibre_product`** (the key construction): if `ω₁ ⊕ ω₂` vanishes on `W ⊆ X₁ × X₂`, there are
  subspaces `V₁ ⊆ X₁²`, `V₂ ⊆ X₂²` on which `ω₁ ⊕ ω₁`, resp. `ω₂ ⊕ ω₂`, vanish, with
  `dim V₁ + dim V₂ = 2 dim W`.  (`V₁ = {(x, y) : ∃ z, (x, z), (y, z) ∈ W}`; on it
  `ω₁ x + ω₁ y = ω₂ z + ω₂ z = 0` because the values are in `F₂`.)
* **`conjS_double`**: `2 ι(ω₁ ⊕ ω₂) ≤ ι(ω₁ ⊕ ω₁) + ι(ω₂ ⊕ ω₂)`.
* **`conjS`** (Conjecture S): `ν_st(ω₁ ⊕ ω₂) ≤ ν_st(ω₁) + ν_st(ω₂)`.
* `isoIndex_double_le_nuSt` (`ι(ω ⊕ ω) ≤ 2 ν_st(ω)`) and **`direct_sum_L_stable`**: if
  `8 ν_st(ωᵢ) ≤ 5 nᵢ` on both pieces, every type-zero subspace of `ω₁ ⊕ ω₂` has
  `8 dim ≤ 5 (n₁ + n₂)`.
* `isoIndex_osum_ge`: the trivial reverse inequality `ι(ω₁) + ι(ω₂) ≤ ι(ω₁ ⊕ ω₂)` (when
  `ωᵢ(0) = 0`).
* Quadratic pieces: `two_mul_finrank_le_of_quadratic` (a quadratic `ω` with nondegenerate polar
  form vanishes only on subspaces of dimension `≤ dim X / 2`) and `isoIndex_double_le_of_quadratic`.
* The cubic gluing steps (the `F₂`-anomaly versions of Round 55's `glue_Lrel` and
  `fixed_moved_Lrel`): **`glue_Lrel_cubic`** and **`fixed_moved_Lrel_cubic`**.  Here the relative
  statement for a piece of rank `n` with discriminant group of order `2^δ` reads
  `L_rel^cub : 4 ι(ω ⊕ ω) ≤ 5 n + 4 δ` (i.e. `8 ν ≤ 5 n + 4 δ` with `ν = ι(ω ⊕ ω)/2`).
-/

@[expose] public section

namespace B905.LatticeL.R56C

open Module

/-! ## §1 Definitions -/

section Defs

variable {X X₁ X₂ : Type*} [AddCommGroup X] [Module (ZMod 2) X]
  [AddCommGroup X₁] [Module (ZMod 2) X₁] [AddCommGroup X₂] [Module (ZMod 2) X₂]

/-- `ω` vanishes on the subspace `V` (`V` is `ω`-isotropic / anomaly-free). -/
def IsIso (ω : X → ZMod 2) (V : Submodule (ZMod 2) X) : Prop := ∀ x ∈ V, ω x = 0

/-- The orthogonal sum `ω₁ ⊕ ω₂` on `X₁ × X₂`. -/
def osum (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) : X₁ × X₂ → ZMod 2 :=
  fun p => ω₁ p.1 + ω₂ p.2

/-- The `k`-fold orthogonal sum `ω^{⊕k}` on `Fin k → X`. -/
def powF (ω : X → ZMod 2) (k : ℕ) : (Fin k → X) → ZMod 2 :=
  fun x => ∑ i, ω (x i)

/-- The isotropic index `ι(X, ω)`: the largest dimension of a subspace on which `ω` vanishes
(`0` if there is none, i.e. if `ω 0 ≠ 0`). -/
noncomputable def isoIndex (ω : X → ZMod 2) : ℕ :=
  sSup {n | ∃ V : Submodule (ZMod 2) X, IsIso ω V ∧ finrank (ZMod 2) V = n}

/-- The stable isotropic index `ν_st(X, ω) = sup_{k ≥ 1} ι(ω^{⊕k}) / k`. -/
noncomputable def nuSt (ω : X → ZMod 2) : ℝ :=
  ⨆ k : ℕ, (isoIndex (powF ω (k + 1)) : ℝ) / ((k : ℝ) + 1)

end Defs

/-! ## §2 Basic facts about `isoIndex` -/

section Basic

variable {X Y : Type*} [AddCommGroup X] [Module (ZMod 2) X] [FiniteDimensional (ZMod 2) X]
  [AddCommGroup Y] [Module (ZMod 2) Y] [FiniteDimensional (ZMod 2) Y]

lemma zmod2_add_self (a : ZMod 2) : a + a = 0 := by revert a; decide

lemma zmod2_eq_of_add_eq_zero {a b : ZMod 2} (h : a + b = 0) : a = b := by
  revert a b; decide

lemma isoIndex_bdd (ω : X → ZMod 2) :
    BddAbove {n | ∃ V : Submodule (ZMod 2) X, IsIso ω V ∧ finrank (ZMod 2) V = n} :=
  ⟨finrank (ZMod 2) X, fun _ ⟨V, _, hV⟩ => hV ▸ Submodule.finrank_le V⟩

/-- Every isotropic subspace has dimension at most `ι`. -/
theorem finrank_le_isoIndex {ω : X → ZMod 2} {V : Submodule (ZMod 2) X} (hV : IsIso ω V) :
    finrank (ZMod 2) V ≤ isoIndex ω :=
  le_csSup (isoIndex_bdd ω) ⟨V, hV, rfl⟩

theorem isoIndex_le_finrank (ω : X → ZMod 2) : isoIndex ω ≤ finrank (ZMod 2) X := by
  unfold isoIndex
  rcases Set.eq_empty_or_nonempty
    {n | ∃ V : Submodule (ZMod 2) X, IsIso ω V ∧ finrank (ZMod 2) V = n} with h | h
  · rw [h, csSup_empty]; exact Nat.zero_le _
  · exact csSup_le h (fun _ ⟨V, _, hV⟩ => hV ▸ Submodule.finrank_le V)

/-- `ι` is attained (or is `0`). -/
theorem isoIndex_attained (ω : X → ZMod 2) :
    isoIndex ω = 0 ∨ ∃ V : Submodule (ZMod 2) X, IsIso ω V ∧ finrank (ZMod 2) V = isoIndex ω := by
  rcases Set.eq_empty_or_nonempty
    {n | ∃ V : Submodule (ZMod 2) X, IsIso ω V ∧ finrank (ZMod 2) V = n} with h | h
  · left; unfold isoIndex; rw [h, csSup_empty]; rfl
  · right; exact Nat.sSup_mem h (isoIndex_bdd ω)

/-- If `ω 0 = 0`, `ι` is attained by some subspace. -/
theorem exists_isoIndex_of_zero (ω : X → ZMod 2) (h0 : ω 0 = 0) :
    ∃ V : Submodule (ZMod 2) X, IsIso ω V ∧ finrank (ZMod 2) V = isoIndex ω := by
  rcases isoIndex_attained ω with h | h
  · exact ⟨⊥, fun x hx => by rw [(Submodule.mem_bot _).1 hx, h0], by rw [h, finrank_bot]⟩
  · exact h

/-- `ι` is invariant under a linear isomorphism carrying one form to the other. -/
theorem isoIndex_le_of_equiv (ω : X → ZMod 2) (ω' : Y → ZMod 2) (e : X ≃ₗ[ZMod 2] Y)
    (he : ∀ x, ω' (e x) = ω x) : isoIndex ω ≤ isoIndex ω' := by
  rcases isoIndex_attained ω with h | ⟨V, hV, hVd⟩
  · rw [h]; exact Nat.zero_le _
  · rw [← hVd, ← LinearEquiv.finrank_map_eq e V]
    apply finrank_le_isoIndex
    rintro _ ⟨x, hx, rfl⟩
    rw [LinearEquiv.coe_coe, he]
    exact hV x hx

theorem isoIndex_eq_of_equiv (ω : X → ZMod 2) (ω' : Y → ZMod 2) (e : X ≃ₗ[ZMod 2] Y)
    (he : ∀ x, ω' (e x) = ω x) : isoIndex ω = isoIndex ω' :=
  le_antisymm (isoIndex_le_of_equiv ω ω' e he)
    (isoIndex_le_of_equiv ω' ω e.symm (fun y => by rw [← he, LinearEquiv.apply_symm_apply]))

end Basic

/-! ## §3 The fibre-product construction and the doubled form of Conjecture S -/

section Fibre

variable {X₁ X₂ : Type*} [AddCommGroup X₁] [Module (ZMod 2) X₁] [FiniteDimensional (ZMod 2) X₁]
  [AddCommGroup X₂] [Module (ZMod 2) X₂] [FiniteDimensional (ZMod 2) X₂]

/-- Rank–nullity for the first projection restricted to `W`: `dim π₁ W + dim (W ∩ X₂) = dim W`. -/
lemma finrank_map_fst_add (W : Submodule (ZMod 2) (X₁ × X₂)) :
    finrank (ZMod 2) (W.map (LinearMap.fst (ZMod 2) X₁ X₂)) +
      finrank (ZMod 2) (W.comap (LinearMap.inr (ZMod 2) X₁ X₂)) = finrank (ZMod 2) W := by
  set f : W →ₗ[ZMod 2] X₁ := (LinearMap.fst (ZMod 2) X₁ X₂).comp W.subtype with hf
  have hr : LinearMap.range f = W.map (LinearMap.fst (ZMod 2) X₁ X₂) := by
    rw [hf, LinearMap.range_comp, Submodule.range_subtype]
  let e : W.comap (LinearMap.inr (ZMod 2) X₁ X₂) ≃ₗ[ZMod 2] LinearMap.ker f :=
    { toFun := fun z => ⟨⟨(0, z.1), z.2⟩, by simp [hf]⟩
      invFun := fun w => ⟨w.1.1.2, by
        have h0 : w.1.1.1 = 0 := LinearMap.mem_ker.1 w.2
        have : w.1.1 = (0, w.1.1.2) := Prod.ext h0 rfl
        show (LinearMap.inr (ZMod 2) X₁ X₂) w.1.1.2 ∈ W
        rw [LinearMap.inr_apply, ← this]; exact w.1.2⟩
      map_add' := fun a b => by ext <;> simp
      map_smul' := fun a b => by ext <;> simp
      left_inv := fun z => by ext; rfl
      right_inv := fun w => by
        have h0 : w.1.1.1 = 0 := LinearMap.mem_ker.1 w.2
        ext
        · exact h0.symm
        · rfl }
  rw [← hr, e.finrank_eq]
  exact LinearMap.finrank_range_add_finrank_ker f

/-- Rank–nullity for the second projection restricted to `W`. -/
lemma finrank_map_snd_add (W : Submodule (ZMod 2) (X₁ × X₂)) :
    finrank (ZMod 2) (W.map (LinearMap.snd (ZMod 2) X₁ X₂)) +
      finrank (ZMod 2) (W.comap (LinearMap.inl (ZMod 2) X₁ X₂)) = finrank (ZMod 2) W := by
  set f : W →ₗ[ZMod 2] X₂ := (LinearMap.snd (ZMod 2) X₁ X₂).comp W.subtype with hf
  have hr : LinearMap.range f = W.map (LinearMap.snd (ZMod 2) X₁ X₂) := by
    rw [hf, LinearMap.range_comp, Submodule.range_subtype]
  let e : W.comap (LinearMap.inl (ZMod 2) X₁ X₂) ≃ₗ[ZMod 2] LinearMap.ker f :=
    { toFun := fun z => ⟨⟨(z.1, 0), z.2⟩, by simp [hf]⟩
      invFun := fun w => ⟨w.1.1.1, by
        have h0 : w.1.1.2 = 0 := LinearMap.mem_ker.1 w.2
        have : w.1.1 = (w.1.1.1, 0) := Prod.ext rfl h0
        show (LinearMap.inl (ZMod 2) X₁ X₂) w.1.1.1 ∈ W
        rw [LinearMap.inl_apply, ← this]; exact w.1.2⟩
      map_add' := fun a b => by ext <;> simp
      map_smul' := fun a b => by ext <;> simp
      left_inv := fun z => by ext; rfl
      right_inv := fun w => by
        have h0 : w.1.1.2 = 0 := LinearMap.mem_ker.1 w.2
        ext
        · rfl
        · exact h0.symm }
  rw [← hr, e.finrank_eq]
  exact LinearMap.finrank_range_add_finrank_ker f

/-- The subspace `{(x, x + a) : x ∈ P, a ∈ A}` of `X × X` and its dimension `dim P + dim A`. -/
def twin {X : Type*} [AddCommGroup X] [Module (ZMod 2) X] (P A : Submodule (ZMod 2) X) :
    Submodule (ZMod 2) (X × X) :=
  P.map ((LinearMap.id : X →ₗ[ZMod 2] X).prod LinearMap.id) ⊔ A.map (LinearMap.inr (ZMod 2) X X)

lemma finrank_twin {X : Type*} [AddCommGroup X] [Module (ZMod 2) X] [FiniteDimensional (ZMod 2) X]
    (P A : Submodule (ZMod 2) X) :
    finrank (ZMod 2) (twin P A) = finrank (ZMod 2) P + finrank (ZMod 2) A := by
  have hd : Function.Injective ((LinearMap.id : X →ₗ[ZMod 2] X).prod LinearMap.id) := by
    intro x y h; exact congrArg Prod.fst h
  have hi : Function.Injective (LinearMap.inr (ZMod 2) X X) := LinearMap.inr_injective
  have h1 := (Submodule.equivMapOfInjective _ hd P).finrank_eq
  have h2 := (Submodule.equivMapOfInjective _ hi A).finrank_eq
  have hinf : P.map ((LinearMap.id : X →ₗ[ZMod 2] X).prod LinearMap.id) ⊓
      A.map (LinearMap.inr (ZMod 2) X X) = ⊥ := by
    rw [eq_bot_iff]
    rintro v ⟨⟨x, _, rfl⟩, ⟨a, _, ha⟩⟩
    have h0 : x = 0 := by
      have := congrArg Prod.fst ha
      simpa using this.symm
    subst h0
    simp
  have := Submodule.finrank_sup_add_finrank_inf_eq
    (P.map ((LinearMap.id : X →ₗ[ZMod 2] X).prod LinearMap.id)) (A.map (LinearMap.inr (ZMod 2) X X))
  rw [hinf, finrank_bot, add_zero] at this
  unfold twin
  rw [this, ← h1, ← h2]

lemma mem_twin {X : Type*} [AddCommGroup X] [Module (ZMod 2) X] {P A : Submodule (ZMod 2) X}
    {v : X × X} (hv : v ∈ twin P A) : ∃ x ∈ P, ∃ a ∈ A, v = (x, x + a) := by
  obtain ⟨y, ⟨x, hx, rfl⟩, z, ⟨a, ha, rfl⟩, rfl⟩ := Submodule.mem_sup.1 hv
  exact ⟨x, hx, a, ha, by simp⟩

/-- **The fibre-product construction.**  If `ω₁ ⊕ ω₂` vanishes on `W ⊆ X₁ × X₂`, then there are
subspaces `V₁ ⊆ X₁ × X₁` and `V₂ ⊆ X₂ × X₂` on which `ω₁ ⊕ ω₁`, resp. `ω₂ ⊕ ω₂`, vanish and
`dim V₁ + dim V₂ = 2 dim W`.  Works for arbitrary `F₂`-valued `ω₁, ω₂` (any degree). -/
theorem fibre_product (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) (W : Submodule (ZMod 2) (X₁ × X₂))
    (hW : IsIso (osum ω₁ ω₂) W) :
    ∃ V₁ : Submodule (ZMod 2) (X₁ × X₁), ∃ V₂ : Submodule (ZMod 2) (X₂ × X₂),
      IsIso (osum ω₁ ω₁) V₁ ∧ IsIso (osum ω₂ ω₂) V₂ ∧
      finrank (ZMod 2) V₁ + finrank (ZMod 2) V₂ = 2 * finrank (ZMod 2) W := by
  refine ⟨twin (W.map (LinearMap.fst (ZMod 2) X₁ X₂)) (W.comap (LinearMap.inl (ZMod 2) X₁ X₂)),
    twin (W.map (LinearMap.snd (ZMod 2) X₁ X₂)) (W.comap (LinearMap.inr (ZMod 2) X₁ X₂)),
    ?_, ?_, ?_⟩
  · intro v hv
    obtain ⟨x, ⟨p, hp, rfl⟩, a, ha, rfl⟩ := mem_twin hv
    have ha' : ((a, 0) : X₁ × X₂) ∈ W := ha
    have h1 := hW p hp
    have h2 := hW (p + (a, 0)) (W.add_mem hp ha')
    simp only [osum, Prod.fst_add, Prod.snd_add, add_zero, LinearMap.fst_apply] at h1 h2 ⊢
    rw [zmod2_eq_of_add_eq_zero h1, zmod2_eq_of_add_eq_zero h2]
    exact zmod2_add_self _
  · intro v hv
    obtain ⟨x, ⟨p, hp, rfl⟩, a, ha, rfl⟩ := mem_twin hv
    have ha' : ((0, a) : X₁ × X₂) ∈ W := ha
    have h1 := hW p hp
    have h2 := hW (p + (0, a)) (W.add_mem hp ha')
    simp only [osum, Prod.fst_add, Prod.snd_add, add_zero, LinearMap.snd_apply] at h1 h2 ⊢
    rw [← zmod2_eq_of_add_eq_zero h1, ← zmod2_eq_of_add_eq_zero h2]
    exact zmod2_add_self _
  · rw [finrank_twin, finrank_twin]
    have h1 := finrank_map_fst_add W
    have h2 := finrank_map_snd_add W
    omega

/-- **Conjecture S, doubled form.**  `2 ι(ω₁ ⊕ ω₂) ≤ ι(ω₁ ⊕ ω₁) + ι(ω₂ ⊕ ω₂)`. -/
theorem conjS_double (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) :
    2 * isoIndex (osum ω₁ ω₂) ≤ isoIndex (osum ω₁ ω₁) + isoIndex (osum ω₂ ω₂) := by
  rcases isoIndex_attained (osum ω₁ ω₂) with h | ⟨W, hW, hWd⟩
  · rw [h]; exact Nat.zero_le _
  · obtain ⟨V₁, V₂, h1, h2, hd⟩ := fibre_product ω₁ ω₂ W hW
    rw [← hWd, ← hd]
    exact Nat.add_le_add (finrank_le_isoIndex h1) (finrank_le_isoIndex h2)

/-- The trivial reverse direction: `ι(ω₁) + ι(ω₂) ≤ ι(ω₁ ⊕ ω₂)` when `ωᵢ(0) = 0`. -/
theorem isoIndex_osum_ge (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) (h₁ : ω₁ 0 = 0) (h₂ : ω₂ 0 = 0) :
    isoIndex ω₁ + isoIndex ω₂ ≤ isoIndex (osum ω₁ ω₂) := by
  obtain ⟨V₁, hV₁, hd₁⟩ := exists_isoIndex_of_zero ω₁ h₁
  obtain ⟨V₂, hV₂, hd₂⟩ := exists_isoIndex_of_zero ω₂ h₂
  have hiso : IsIso (osum ω₁ ω₂) (V₁.prod V₂) := by
    rintro ⟨x, y⟩ ⟨hx, hy⟩
    simp only [osum, hV₁ x hx, hV₂ y hy, add_zero]
  have h := finrank_le_isoIndex hiso
  have hp : finrank (ZMod 2) (V₁.prod V₂) = finrank (ZMod 2) V₁ + finrank (ZMod 2) V₂ := by
    let e : (V₁.prod V₂) ≃ₗ[ZMod 2] V₁ × V₂ :=
      { toFun := fun v => (⟨v.1.1, v.2.1⟩, ⟨v.1.2, v.2.2⟩)
        invFun := fun p => ⟨(p.1.1, p.2.1), p.1.2, p.2.2⟩
        map_add' := fun _ _ => rfl
        map_smul' := fun _ _ => rfl
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
    rw [e.finrank_eq, Module.finrank_prod]
  omega

end Fibre

/-! ## §4 Conjecture S for the stable index -/

section Stable

variable {X X₁ X₂ : Type*} [AddCommGroup X] [Module (ZMod 2) X] [FiniteDimensional (ZMod 2) X]
  [AddCommGroup X₁] [Module (ZMod 2) X₁] [FiniteDimensional (ZMod 2) X₁]
  [AddCommGroup X₂] [Module (ZMod 2) X₂] [FiniteDimensional (ZMod 2) X₂]

/-- `(X₁ × X₂)^k ≅ X₁^k × X₂^k`. -/
def equivPowOsum (k : ℕ) : (Fin k → X₁ × X₂) ≃ₗ[ZMod 2] (Fin k → X₁) × (Fin k → X₂) where
  toFun x := (fun i => (x i).1, fun i => (x i).2)
  invFun p i := (p.1 i, p.2 i)
  map_add' _ _ := rfl
  map_smul' _ _ := rfl
  left_inv _ := rfl
  right_inv _ := rfl

/-- `X^(k+k) ≅ X^k × X^k`. -/
def equivPowDouble (k : ℕ) : (Fin (k + k) → X) ≃ₗ[ZMod 2] (Fin k → X) × (Fin k → X) where
  toFun x := (fun i => x (Fin.castAdd k i), fun i => x (Fin.natAdd k i))
  invFun p := Fin.append p.1 p.2
  map_add' _ _ := rfl
  map_smul' _ _ := rfl
  left_inv x := Fin.append_castAdd_natAdd
  right_inv p := by
    ext i
    · exact Fin.append_left p.1 p.2 i
    · exact Fin.append_right p.1 p.2 i

lemma isoIndex_powF_osum (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) (k : ℕ) :
    isoIndex (powF (osum ω₁ ω₂) k) = isoIndex (osum (powF ω₁ k) (powF ω₂ k)) :=
  isoIndex_eq_of_equiv _ _ (equivPowOsum k) (fun x => by
    simp only [osum, powF, equivPowOsum, LinearEquiv.coe_mk, LinearMap.coe_mk, AddHom.coe_mk]
    exact (Finset.sum_add_distrib).symm)

lemma isoIndex_powF_double (ω : X → ZMod 2) (k : ℕ) :
    isoIndex (powF ω (k + k)) = isoIndex (osum (powF ω k) (powF ω k)) :=
  isoIndex_eq_of_equiv _ _ (equivPowDouble k) (fun x => by
    simp only [osum, powF, equivPowDouble, LinearEquiv.coe_mk, LinearMap.coe_mk, AddHom.coe_mk]
    exact (Fin.sum_univ_add (fun i => ω (x i))).symm)

/-- **Conjecture S, `k`-th level.**  `2 ι((ω₁ ⊕ ω₂)^{⊕k}) ≤ ι(ω₁^{⊕2k}) + ι(ω₂^{⊕2k})`. -/
theorem conjS_level (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) (k : ℕ) :
    2 * isoIndex (powF (osum ω₁ ω₂) k) ≤ isoIndex (powF ω₁ (k + k)) + isoIndex (powF ω₂ (k + k)) := by
  rw [isoIndex_powF_osum, isoIndex_powF_double, isoIndex_powF_double]
  exact conjS_double _ _

lemma isoIndex_powF_le (ω : X → ZMod 2) (k : ℕ) :
    isoIndex (powF ω k) ≤ k * finrank (ZMod 2) X := by
  have h := isoIndex_le_finrank (powF ω k)
  rwa [Module.finrank_pi_fintype, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
    smul_eq_mul] at h

lemma nuSt_bdd (ω : X → ZMod 2) :
    BddAbove (Set.range fun k : ℕ => (isoIndex (powF ω (k + 1)) : ℝ) / ((k : ℝ) + 1)) := by
  refine ⟨finrank (ZMod 2) X, ?_⟩
  rintro _ ⟨k, rfl⟩
  have hk : (0 : ℝ) < (k : ℝ) + 1 := by positivity
  rw [div_le_iff₀ hk]
  have h := isoIndex_powF_le ω (k + 1)
  have h' : (isoIndex (powF ω (k + 1)) : ℝ) ≤ ((k + 1 : ℕ) : ℝ) * finrank (ZMod 2) X := by
    exact_mod_cast h
  push_cast at h'
  linarith

/-- `ι(ω^{⊕m}) ≤ m ν_st(ω)` for `m ≥ 1`. -/
theorem isoIndex_powF_le_nuSt (ω : X → ZMod 2) (m : ℕ) (hm : 1 ≤ m) :
    (isoIndex (powF ω m) : ℝ) ≤ m * nuSt ω := by
  obtain ⟨j, rfl⟩ : ∃ j, m = j + 1 := ⟨m - 1, by omega⟩
  have h := le_ciSup (nuSt_bdd ω) j
  have hk : (0 : ℝ) < (j : ℝ) + 1 := by positivity
  rw [div_le_iff₀ hk] at h
  push_cast
  unfold nuSt
  linarith

/-- `ι(ω) ≤ ν_st(ω)`. -/
theorem isoIndex_le_nuSt (ω : X → ZMod 2) : (isoIndex (powF ω 1) : ℝ) ≤ nuSt ω := by
  have := isoIndex_powF_le_nuSt ω 1 le_rfl
  simpa using this

/-- **Conjecture S (stable isotropic index is subadditive)**, for arbitrary `F₂`-valued
anomaly functions (cubic or of any degree): `ν_st(ω₁ ⊕ ω₂) ≤ ν_st(ω₁) + ν_st(ω₂)`. -/
theorem conjS (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) :
    nuSt (osum ω₁ ω₂) ≤ nuSt ω₁ + nuSt ω₂ := by
  unfold nuSt
  refine ciSup_le (fun k => ?_)
  have hk : (0 : ℝ) < (k : ℝ) + 1 := by positivity
  rw [div_le_iff₀ hk]
  have h := conjS_level ω₁ ω₂ (k + 1)
  have h1 := isoIndex_powF_le_nuSt ω₁ (k + 1 + (k + 1)) (by omega)
  have h2 := isoIndex_powF_le_nuSt ω₂ (k + 1 + (k + 1)) (by omega)
  have h' : (2 : ℝ) * isoIndex (powF (osum ω₁ ω₂) (k + 1)) ≤
      isoIndex (powF ω₁ (k + 1 + (k + 1))) + isoIndex (powF ω₂ (k + 1 + (k + 1))) := by
    exact_mod_cast h
  unfold nuSt at h1 h2
  push_cast at h1 h2
  nlinarith

/-- `ι(ω ⊕ ω) ≤ 2 ν_st(ω)`. -/
theorem isoIndex_double_le_nuSt (ω : X → ZMod 2) :
    (isoIndex (osum ω ω) : ℝ) ≤ 2 * nuSt ω := by
  let e1 : X ≃ₗ[ZMod 2] (Fin 1 → X) := (LinearEquiv.funUnique (Fin 1) (ZMod 2) X).symm
  have h1 : isoIndex (osum ω ω) = isoIndex (osum (powF ω 1) (powF ω 1)) :=
    isoIndex_eq_of_equiv _ _ (e1.prodCongr e1) (fun x => by
      simp [osum, powF, e1])
  have h2 := isoIndex_powF_le_nuSt ω (1 + 1) (by omega)
  rw [isoIndex_powF_double] at h2
  rw [h1]
  push_cast at h2
  linarith

/-- **Direct sums.**  If both pieces satisfy the stable form of Statement L,
`8 ν_st(ωᵢ) ≤ 5 nᵢ`, then every subspace on which `ω₁ ⊕ ω₂` vanishes (a type-zero action on the
orthogonal sum) has `8 dim W ≤ 5 (n₁ + n₂)`. -/
theorem direct_sum_L_stable (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) (n₁ n₂ : ℕ)
    (h₁ : 8 * nuSt ω₁ ≤ 5 * n₁) (h₂ : 8 * nuSt ω₂ ≤ 5 * n₂)
    (W : Submodule (ZMod 2) (X₁ × X₂)) (hW : IsIso (osum ω₁ ω₂) W) :
    8 * finrank (ZMod 2) W ≤ 5 * (n₁ + n₂) := by
  have hS := conjS_double ω₁ ω₂
  have hW' := finrank_le_isoIndex hW
  have a1 := isoIndex_double_le_nuSt ω₁
  have a2 := isoIndex_double_le_nuSt ω₂
  have hS' : (2 : ℝ) * isoIndex (osum ω₁ ω₂) ≤ isoIndex (osum ω₁ ω₁) + isoIndex (osum ω₂ ω₂) := by
    exact_mod_cast hS
  have hW'' : (finrank (ZMod 2) W : ℝ) ≤ isoIndex (osum ω₁ ω₂) := by exact_mod_cast hW'
  have key : (8 * finrank (ZMod 2) W : ℝ) ≤ 5 * (n₁ + n₂) := by linarith
  exact_mod_cast key

end Stable

/-! ## §5 Quadratic pieces -/

section Quadratic

variable {X : Type*} [AddCommGroup X] [Module (ZMod 2) X] [FiniteDimensional (ZMod 2) X]

/-- `q` is a quadratic function with polar form `B`. -/
def IsQuadWith (q : X → ZMod 2) (B : LinearMap.BilinForm (ZMod 2) X) : Prop :=
  ∀ x y, q (x + y) = q x + q y + B x y

/-- A quadratic function with nondegenerate polar form vanishes only on subspaces of dimension
`≤ dim X / 2`. -/
theorem two_mul_finrank_le_of_quadratic (q : X → ZMod 2) (B : LinearMap.BilinForm (ZMod 2) X)
    (hq : IsQuadWith q B) (hnd : B.orthogonal ⊤ = ⊥) (V : Submodule (ZMod 2) X)
    (hV : IsIso q V) : 2 * finrank (ZMod 2) V ≤ finrank (ZMod 2) X := by
  have hrefl : B.IsRefl := by
    intro x y h
    have h1 := hq x y
    have h2 := hq y x
    rw [add_comm y x, h1, add_comm (q y) (q x)] at h2
    have : B y x = B x y := (add_left_cancel h2).symm
    rw [this, h]
  have hle : V ≤ B.orthogonal V := by
    intro y hy
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro x hx
    show B x y = 0
    have h := hq x y
    rw [hV _ (V.add_mem hx hy), hV x hx, hV y hy, zero_add, zero_add] at h
    exact h.symm
  have h3 := LinearMap.BilinForm.finrank_add_finrank_orthogonal hrefl V
  rw [hnd, inf_bot_eq, finrank_bot, add_zero] at h3
  have h2 := Submodule.finrank_mono hle
  omega

/-- The polar form of `q ⊕ q`. -/
def doubleB (B : LinearMap.BilinForm (ZMod 2) X) : LinearMap.BilinForm (ZMod 2) (X × X) :=
  B.compl₁₂ (LinearMap.fst (ZMod 2) X X) (LinearMap.fst (ZMod 2) X X) +
    B.compl₁₂ (LinearMap.snd (ZMod 2) X X) (LinearMap.snd (ZMod 2) X X)

omit [FiniteDimensional (ZMod 2) X] in
lemma doubleB_apply (B : LinearMap.BilinForm (ZMod 2) X) (x y : X × X) :
    doubleB B x y = B x.1 y.1 + B x.2 y.2 := rfl

/-- For a quadratic `q` with nondegenerate polar form, `ι(q ⊕ q) ≤ dim X`. -/
theorem isoIndex_double_le_of_quadratic (q : X → ZMod 2) (B : LinearMap.BilinForm (ZMod 2) X)
    (hq : IsQuadWith q B) (hnd : B.orthogonal ⊤ = ⊥) :
    isoIndex (osum q q) ≤ finrank (ZMod 2) X := by
  have hq2 : IsQuadWith (osum q q) (doubleB B) := by
    intro x y
    simp only [osum, doubleB_apply, Prod.fst_add, Prod.snd_add]
    rw [hq x.1 y.1, hq x.2 y.2]
    ring
  have hnd2 : (doubleB B).orthogonal ⊤ = ⊥ := by
    rw [eq_bot_iff]
    intro w hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw
    have h1 : w.1 ∈ B.orthogonal ⊤ := by
      rw [LinearMap.BilinForm.mem_orthogonal_iff]
      intro x _
      have := hw (x, 0) Submodule.mem_top
      simpa [LinearMap.BilinForm.IsOrtho, doubleB_apply] using this
    have h2 : w.2 ∈ B.orthogonal ⊤ := by
      rw [LinearMap.BilinForm.mem_orthogonal_iff]
      intro x _
      have := hw (0, x) Submodule.mem_top
      simpa [LinearMap.BilinForm.IsOrtho, doubleB_apply] using this
    rw [hnd, Submodule.mem_bot] at h1 h2
    rw [Submodule.mem_bot]
    exact Prod.ext h1 h2
  rcases isoIndex_attained (osum q q) with h | ⟨V, hV, hVd⟩
  · rw [h]; exact Nat.zero_le _
  · have := two_mul_finrank_le_of_quadratic _ _ hq2 hnd2 V hV
    rw [Module.finrank_prod] at this
    omega

end Quadratic

/-! ## §6 The cubic gluing steps -/

section Glue

variable {X₁ X₂ : Type*} [AddCommGroup X₁] [Module (ZMod 2) X₁] [FiniteDimensional (ZMod 2) X₁]
  [AddCommGroup X₂] [Module (ZMod 2) X₂] [FiniteDimensional (ZMod 2) X₂]

/-- **Gluing step for the cubic `L_rel`.**  Two pieces of ranks `n₁, n₂` with discriminant groups
of order `2^δ₁, 2^δ₂` and arbitrary `F₂`-valued anomaly functions `ω₁, ω₂` satisfying
`L_rel^cub : 4 ι(ωᵢ ⊕ ωᵢ) ≤ 5 nᵢ + 4 δᵢ`, glued along a glue group of order `2^g`
(`2 g = δ₁ + δ₂`, unimodular result).  If the glued twisted sectors form a subspace
`S ⊆ X₁ × X₂` on which `ω₁ ⊕ ω₂` vanishes (type zero) with `dim S ≥ r + g`, then `8 r ≤ 5 n`. -/
theorem glue_Lrel_cubic (ω₁ : X₁ → ZMod 2) (ω₂ : X₂ → ZMod 2) (n₁ n₂ δ₁ δ₂ g r : ℕ)
    (hL₁ : 4 * isoIndex (osum ω₁ ω₁) ≤ 5 * n₁ + 4 * δ₁)
    (hL₂ : 4 * isoIndex (osum ω₂ ω₂) ≤ 5 * n₂ + 4 * δ₂)
    (hg : 2 * g = δ₁ + δ₂) (S : Submodule (ZMod 2) (X₁ × X₂)) (hS : IsIso (osum ω₁ ω₂) S)
    (hSr : r + g ≤ finrank (ZMod 2) S) : 8 * r ≤ 5 * (n₁ + n₂) := by
  have h := conjS_double ω₁ ω₂
  have h2 := finrank_le_isoIndex hS
  omega

/-- **Fixed/moved step for the cubic `L_rel`.**  The fixed piece (rank `f`) is toral: its anomaly
`q` is quadratic with nondegenerate polar form on a space of dimension `f + δ`; the moved piece
(rank `m`, discriminant `2^δ`) has an arbitrary (cubic) anomaly `ω₂` satisfying
`L_rel^cub : 4 ι(ω₂ ⊕ ω₂) ≤ 5 m + 4 δ`.  If the glued twisted sectors form a type-zero subspace `S`
with `dim S ≥ r + δ`, then `8 r ≤ 4 f + 5 m` (Round 54's fixed-rank inequality). -/
theorem fixed_moved_Lrel_cubic (q : X₁ → ZMod 2) (B : LinearMap.BilinForm (ZMod 2) X₁)
    (hq : IsQuadWith q B) (hnd : B.orthogonal ⊤ = ⊥) (ω₂ : X₂ → ZMod 2) (f m δ r : ℕ)
    (hX : finrank (ZMod 2) X₁ = f + δ)
    (hM : 4 * isoIndex (osum ω₂ ω₂) ≤ 5 * m + 4 * δ)
    (S : Submodule (ZMod 2) (X₁ × X₂)) (hS : IsIso (osum q ω₂) S)
    (hSr : r + δ ≤ finrank (ZMod 2) S) : 8 * r ≤ 4 * f + 5 * m := by
  have h := conjS_double q ω₂
  have h1 := isoIndex_double_le_of_quadratic q B hq hnd
  have h2 := finrank_le_isoIndex hS
  omega

end Glue

/-! ## §7 The unstabilized inequality fails -/

/-- The anisotropic form on `F₂²`: `q(x) = 1` for `x ≠ 0`. -/
def anisoQ (x : Fin 2 → ZMod 2) : ZMod 2 := if x = 0 then 0 else 1

/-- Naive subadditivity `ι(ω₁ ⊕ ω₂) ≤ ι(ω₁) + ι(ω₂)` fails (`ι(q) = 0`, `ι(q ⊕ q) ≥ 2`), which is
why the stable index is needed. -/
theorem naive_subadd_fails : isoIndex anisoQ = 0 ∧ 2 ≤ isoIndex (osum anisoQ anisoQ) := by
  constructor
  · rcases isoIndex_attained anisoQ with h | ⟨V, hV, hVd⟩
    · exact h
    · have hV0 : V = ⊥ := by
        rw [eq_bot_iff]
        intro x hx
        have := hV x hx
        unfold anisoQ at this
        rw [Submodule.mem_bot]
        by_contra hne
        rw [if_neg hne] at this
        exact one_ne_zero this
      rw [← hVd, hV0, finrank_bot]
  · have hd : Function.Injective
        ((LinearMap.id : (Fin 2 → ZMod 2) →ₗ[ZMod 2] _).prod LinearMap.id) := by
      intro x y h; exact congrArg Prod.fst h
    have hiso : IsIso (osum anisoQ anisoQ)
        ((⊤ : Submodule (ZMod 2) (Fin 2 → ZMod 2)).map (LinearMap.id.prod LinearMap.id)) := by
      rintro _ ⟨x, _, rfl⟩
      simp only [osum, LinearMap.prod_apply, LinearMap.id_coe, Pi.prod, id_eq]
      exact zmod2_add_self _
    have h := finrank_le_isoIndex hiso
    rw [← (Submodule.equivMapOfInjective _ hd ⊤).finrank_eq, finrank_top,
      Module.finrank_fin_fun] at h
    exact h

end B905.LatticeL.R56C
