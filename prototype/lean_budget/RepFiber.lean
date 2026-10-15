import RegularAlgebra
import Mathlib.RingTheory.SimpleModule.IsAlgClosed
import SeparableSemisimple

/-!
# Fiber functors on `Rep(G)` and their Galois algebra

`RepFiber G` is a `ℂ`-linear strong monoidal functor `ω : Rep(G) → Vec` (a fiber functor), given
elementwise: spaces `T V`, linear maps `map f`, a bilinear tensorator `mu` which is natural,
associative, unital and nondegenerate (`T V ⊗ T W ≅ T (V ⊗ W)`).

For such `ω` the value `B = ω(ℂ(G))` on the regular algebra (`RegularAlgebra.lean`) is an algebra
(the *Galois algebra* of `ω`) with a `G`-action by left translations.  This file proves:

* `mulB_assoc`, `one_mulB`, `mulB_one` : `B` is an associative unital algebra; `Bsub` realizes it
  as a subalgebra of `End(B)` (`Bequiv`);
* `inv_mem_span_one` : the `G`-invariants of `B` are the scalars;
* `finrank_B` : `dim B = |G|`;
* `isSemisimpleRing_Bsub` : `B` is semisimple (from the separability element of `ℂ(G)`).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory RegAlg
open scoped TensorProduct

/-- **A fiber functor on `Rep(G)`**, i.e. a `ℂ`-linear strong monoidal functor to vector spaces,
given elementwise. -/
structure RepFiber (G : Type) [Group G] where
  /-- The underlying spaces. -/
  T : FDRep ℂ G → Type
  [acg : ∀ V, AddCommGroup (T V)]
  [mod : ∀ V, Module ℂ (T V)]
  [fd : ∀ V, FiniteDimensional ℂ (T V)]
  /-- The action on morphisms. -/
  map : ∀ {V W : FDRep ℂ G}, (V ⟶ W) → T V →ₗ[ℂ] T W
  map_id : ∀ V (a : T V), map (𝟙 V) a = a
  map_comp : ∀ {U V W : FDRep ℂ G} (f : U ⟶ V) (g : V ⟶ W) (a : T U),
    map (f ≫ g) a = map g (map f a)
  map_add : ∀ {V W : FDRep ℂ G} (f g : V ⟶ W) (a : T V), map (f + g) a = map f a + map g a
  map_smul : ∀ {V W : FDRep ℂ G} (c : ℂ) (f : V ⟶ W) (a : T V), map (c • f) a = c • map f a
  /-- The tensorator. -/
  mu : ∀ V W, T V →ₗ[ℂ] T W →ₗ[ℂ] T (V ⊗ W)
  mu_natural : ∀ {V V' W W' : FDRep ℂ G} (f : V ⟶ V') (g : W ⟶ W') (a : T V) (b : T W),
    map (f ⊗ₘ g) (mu V W a b) = mu V' W' (map f a) (map g b)
  mu_assoc : ∀ (U V W : FDRep ℂ G) (a : T U) (b : T V) (c : T W),
    map (α_ U V W).hom (mu _ _ (mu U V a b) c) = mu U _ a (mu V W b c)
  /-- The unit element of `T 𝟙`. -/
  e : T (𝟙_ (FDRep ℂ G))
  unit_left : ∀ V (b : T V), map (λ_ V).hom (mu _ V e b) = b
  unit_right : ∀ V (a : T V), map (ρ_ V).hom (mu V _ a e) = a
  /-- Strong monoidality. -/
  bij : ∀ V W, Function.Bijective (TensorProduct.lift (mu V W))
  finrank_unit : Module.finrank ℂ (T (𝟙_ (FDRep ℂ G))) = 1

attribute [instance] RepFiber.acg RepFiber.mod RepFiber.fd

namespace RepFiber

variable {G : Type} [Group G] (Φ : RepFiber G)

/-! ### Basic functoriality -/

theorem map_zero' {V W : FDRep ℂ G} (a : Φ.T V) : Φ.map (0 : V ⟶ W) a = 0 := by
  have := Φ.map_smul 0 (0 : V ⟶ W) a
  rw [zero_smul, zero_smul] at this
  exact this

theorem map_sum' {V W : FDRep ℂ G} {ι : Type*} (s : Finset ι) (f : ι → (V ⟶ W)) (a : Φ.T V) :
    Φ.map (∑ i ∈ s, f i) a = ∑ i ∈ s, Φ.map (f i) a := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [map_zero']
  | insert x s hx ih => rw [Finset.sum_insert hx, map_add, ih, Finset.sum_insert hx]

theorem map_inv_hom {V W : FDRep ℂ G} (i : V ≅ W) (a : Φ.T V) : Φ.map i.inv (Φ.map i.hom a) = a := by
  rw [← map_comp, i.hom_inv_id, map_id]

theorem map_hom_inv {V W : FDRep ℂ G} (i : V ≅ W) (a : Φ.T W) : Φ.map i.hom (Φ.map i.inv a) = a := by
  rw [← map_comp, i.inv_hom_id, map_id]

theorem map_whiskerRight {V V' : FDRep ℂ G} (f : V ⟶ V') (W : FDRep ℂ G) (a : Φ.T V)
    (b : Φ.T W) : Φ.map (f ▷ W) (Φ.mu V W a b) = Φ.mu V' W (Φ.map f a) b := by
  rw [← tensorHom_id, mu_natural, map_id]

theorem map_whiskerLeft (V : FDRep ℂ G) {W W' : FDRep ℂ G} (g : W ⟶ W') (a : Φ.T V)
    (b : Φ.T W) : Φ.map (V ◁ g) (Φ.mu V W a b) = Φ.mu V W' a (Φ.map g b) := by
  rw [← id_tensorHom, mu_natural, map_id]

theorem mu_assoc_inv (U V W : FDRep ℂ G) (a : Φ.T U) (b : Φ.T V) (c : Φ.T W) :
    Φ.mu _ _ (Φ.mu U V a b) c = Φ.map (α_ U V W).inv (Φ.mu U _ a (Φ.mu V W b c)) := by
  rw [← mu_assoc, map_inv_hom]

theorem mu_e_left (V : FDRep ℂ G) (b : Φ.T V) : Φ.mu _ V Φ.e b = Φ.map (λ_ V).inv b := by
  conv_rhs => rw [← Φ.unit_left V b]
  rw [map_inv_hom]

theorem mu_e_right (V : FDRep ℂ G) (a : Φ.T V) : Φ.mu V _ a Φ.e = Φ.map (ρ_ V).inv a := by
  conv_rhs => rw [← Φ.unit_right V a]
  rw [map_inv_hom]

theorem e_ne_zero : Φ.e ≠ 0 := by
  intro h
  have : ∀ b : Φ.T (𝟙_ (FDRep ℂ G)), b = 0 := by
    intro b
    rw [← Φ.unit_left _ b, h, map_zero, LinearMap.zero_apply, map_zero]
  have : Subsingleton (Φ.T (𝟙_ (FDRep ℂ G))) := ⟨fun a b => (this a).trans (this b).symm⟩
  have h1 := Φ.finrank_unit
  rw [Module.finrank_zero_of_subsingleton] at h1
  exact zero_ne_one h1

theorem unit_span (c : Φ.T (𝟙_ (FDRep ℂ G))) : ∃ z : ℂ, c = z • Φ.e := by
  have h := Φ.finrank_unit
  obtain ⟨z, hz⟩ := (finrank_eq_one_iff_of_nonzero' Φ.e Φ.e_ne_zero).1 h c
  exact ⟨z, hz.symm⟩

/-! ### The Galois algebra `B = ω(ℂ(G))` -/

variable [Fintype G] [DecidableEq G]

/-- The Galois algebra (as a vector space). -/
abbrev B := Φ.T (A G)

/-- Multiplication of `B`. -/
def mulB : Φ.B →ₗ[ℂ] Φ.B →ₗ[ℂ] Φ.B := (Φ.mu (A G) (A G)).compr₂ (Φ.map mul)

theorem mulB_apply (a b : Φ.B) : Φ.mulB a b = Φ.map mul (Φ.mu _ _ a b) := rfl

/-- The unit of `B`. -/
def oneB : Φ.B := Φ.map unit Φ.e

theorem mulB_assoc (a b c : Φ.B) : Φ.mulB (Φ.mulB a b) c = Φ.mulB a (Φ.mulB b c) := by
  simp only [mulB_apply]
  rw [← map_whiskerRight, ← map_comp, mul_assoc', map_comp, map_comp, mu_assoc,
    map_whiskerLeft]

theorem one_mulB (a : Φ.B) : Φ.mulB Φ.oneB a = a := by
  rw [mulB_apply, oneB, ← map_whiskerRight, ← map_comp, unit_mul, unit_left]

theorem mulB_one (a : Φ.B) : Φ.mulB a Φ.oneB = a := by
  rw [mulB_apply, oneB, ← map_whiskerLeft, ← map_comp, mul_unit, unit_right]

/-- Left multiplication `B → End(B)`. -/
def Lm : Φ.B →ₗ[ℂ] Module.End ℂ Φ.B := Φ.mulB

theorem Lm_mul (a b : Φ.B) : Φ.Lm (Φ.mulB a b) = Φ.Lm a * Φ.Lm b := by
  ext c
  simp only [Lm, Module.End.mul_apply, mulB_assoc]

theorem Lm_one : Φ.Lm Φ.oneB = 1 := by
  ext c; simp [Lm, one_mulB]

theorem Lm_injective : Function.Injective Φ.Lm := by
  intro a b h
  have := congrArg (fun f => f Φ.oneB) h
  simpa [Lm, mulB_one] using this

/-- **The Galois algebra as a subalgebra of `End(B)`.** -/
def Bsub : Subalgebra ℂ (Module.End ℂ Φ.B) :=
  Submodule.toSubalgebra (LinearMap.range Φ.Lm) ⟨Φ.oneB, Φ.Lm_one⟩
    (by
      rintro _ _ ⟨a, rfl⟩ ⟨b, rfl⟩
      exact ⟨Φ.mulB a b, Φ.Lm_mul a b⟩)

/-- `B ≃ Bsub`. -/
def Bequiv : Φ.B ≃ₗ[ℂ] Φ.Bsub :=
  LinearEquiv.ofBijective (Φ.Lm.codRestrict (Φ.Bsub.toSubmodule) (fun a => ⟨a, rfl⟩))
    ⟨fun a b h => Φ.Lm_injective (congrArg Subtype.val h),
     fun ⟨_, ⟨a, rfl⟩⟩ => ⟨a, rfl⟩⟩

theorem Bequiv_val (a : Φ.B) : (Φ.Bequiv a : Module.End ℂ Φ.B) = Φ.Lm a := rfl

theorem Bequiv_mul (a b : Φ.B) : Φ.Bequiv (Φ.mulB a b) = Φ.Bequiv a * Φ.Bequiv b :=
  Subtype.ext (Φ.Lm_mul a b)

theorem Bequiv_one : Φ.Bequiv Φ.oneB = 1 := Subtype.ext Φ.Lm_one

/-! ### The `G`-action and its invariants -/

/-- The action of `h ∈ G` on `B` (by the left translation `λ_h`). -/
def act (h : G) : Φ.B →ₗ[ℂ] Φ.B := Φ.map (lt h)

theorem act_mul (h : G) (a b : Φ.B) : Φ.act h (Φ.mulB a b) = Φ.mulB (Φ.act h a) (Φ.act h b) := by
  simp only [act, mulB_apply]
  rw [← map_comp, ← lt_mul, map_comp, mu_natural]

theorem act_one (h : G) : Φ.act h Φ.oneB = Φ.oneB := by
  simp only [act, oneB]
  rw [← map_comp, unit_lt]

theorem act_act (h h' : G) (a : Φ.B) : Φ.act h' (Φ.act h a) = Φ.act (h' * h) a := by
  simp only [act]
  rw [← map_comp, lt_mul_lt]

theorem act_one' (a : Φ.B) : Φ.act 1 a = a := by
  simp only [act]
  rw [lt_one, map_id]

/-- **The invariants of `B` are the scalars.** -/
theorem inv_mem_span_one (a : Φ.B) (ha : ∀ h : G, Φ.act h a = a) : ∃ z : ℂ, a = z • Φ.oneB := by
  have hsum : ∑ h : G, Φ.act h a = (Fintype.card G : ℂ) • a := by
    simp only [ha, Finset.sum_const, Finset.card_univ, Nat.cast_smul_eq_nsmul]
  have h2 : ∑ h : G, Φ.act h a = Φ.map unit (Φ.map sumMap a) := by
    simp only [act]
    rw [← map_sum', sum_lt, map_comp]
  obtain ⟨z, hz⟩ := Φ.unit_span (Φ.map sumMap a)
  refine ⟨(Fintype.card G : ℂ)⁻¹ * z, ?_⟩
  have hG : (Fintype.card G : ℂ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  rw [mul_smul, oneB, ← _root_.map_smul, ← hz, ← h2, hsum, smul_smul, inv_mul_cancel₀ hG, one_smul]

/-! ### `dim B = |G|` -/

theorem oneB_ne_zero : Φ.oneB ≠ 0 := by
  intro h
  have : Φ.map sumMap Φ.oneB = (Fintype.card G : ℂ) • Φ.e := by
    rw [oneB, ← map_comp, unit_sumMap, map_smul, map_id]
  rw [h, map_zero] at this
  have hG : (Fintype.card G : ℂ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  exact Φ.e_ne_zero ((smul_eq_zero.1 this.symm).resolve_left hG)

/-- `T(A ⊗ A) ≅ B^{|G|}` via `iₓ`, `pₓ`. -/
def sumEquiv : Φ.T (A G ⊗ A G) ≃ₗ[ℂ] (G → Φ.B) where
  toFun z x := Φ.map (px x) z
  invFun f := ∑ x, Φ.map (ix x) (f x)
  map_add' _ _ := by funext x; simp
  map_smul' _ _ := by funext x; simp
  left_inv z := by
    simp only
    rw [← Finset.sum_congr rfl (fun x _ => Φ.map_comp (px x) (ix x) z), ← map_sum', sum_ix_px,
      map_id]
  right_inv f := by
    funext x
    simp only [map_sum, ← map_comp, px_ix]
    rw [Finset.sum_eq_single x]
    · simp [map_id]
    · intro y _ hy
      rw [ite_eq_right_iff.2 (fun h => absurd h.symm hy), map_zero']
    · simp

theorem finrank_B : Module.finrank ℂ Φ.B = Fintype.card G := by
  have h1 : Module.finrank ℂ (Φ.T (A G ⊗ A G)) = Fintype.card G * Module.finrank ℂ Φ.B := by
    rw [Φ.sumEquiv.finrank_eq, Module.finrank_pi_fintype]
    simp [Finset.sum_const, Finset.card_univ]
  have h2 : Module.finrank ℂ (Φ.T (A G ⊗ A G)) = Module.finrank ℂ Φ.B * Module.finrank ℂ Φ.B := by
    rw [← (LinearEquiv.ofBijective _ (Φ.bij (A G) (A G))).finrank_eq, Module.finrank_tensorProduct]
  have hpos : 0 < Module.finrank ℂ Φ.B :=
    Module.finrank_pos_iff_exists_ne_zero.2 ⟨Φ.oneB, Φ.oneB_ne_zero⟩
  have := h1.symm.trans h2
  exact (Nat.eq_of_mul_eq_mul_right hpos this).symm

/-! ### Semisimplicity -/

/-- The tensorator as a linear equivalence `B ⊗ B ≃ T(A ⊗ A)`. -/
def muEquiv (V W : FDRep ℂ G) : Φ.T V ⊗[ℂ] Φ.T W ≃ₗ[ℂ] Φ.T (V ⊗ W) :=
  LinearEquiv.ofBijective _ (Φ.bij V W)

theorem muEquiv_tmul (V W : FDRep ℂ G) (a : Φ.T V) (b : Φ.T W) :
    Φ.muEquiv V W (a ⊗ₜ b) = Φ.mu V W a b := rfl

/-- The separability element of `B`. -/
def sepB : Φ.B ⊗[ℂ] Φ.B := (Φ.muEquiv (A G) (A G)).symm (Φ.map sep Φ.e)

theorem lift_mulB_sepB : TensorProduct.lift Φ.mulB Φ.sepB = Φ.oneB := by
  have : TensorProduct.lift Φ.mulB = Φ.map mul ∘ₗ TensorProduct.lift (Φ.mu (A G) (A G)) := by
    apply TensorProduct.ext'
    intro x y
    rfl
  rw [this, LinearMap.comp_apply]
  have h2 : TensorProduct.lift (Φ.mu (A G) (A G)) Φ.sepB = Φ.map sep Φ.e :=
    (Φ.muEquiv (A G) (A G)).apply_symm_apply _
  rw [h2, ← map_comp, sep_mul]
  rfl

theorem lift_mu_mulLeft (a : Φ.B) (z : Φ.B ⊗[ℂ] Φ.B) :
    TensorProduct.lift (Φ.mu (A G) (A G)) (TensorProduct.map (Φ.mulB a) LinearMap.id z) =
      Φ.map ((α_ _ _ _).inv ≫ mul ▷ A G) (Φ.mu _ _ a (TensorProduct.lift (Φ.mu (A G) (A G)) z)) := by
  induction z using TensorProduct.inductionOn with
  | tmul x y =>
    simp only [TensorProduct.map_tmul, TensorProduct.lift.tmul, LinearMap.id_apply, mulB_apply]
    rw [← map_whiskerRight, mu_assoc_inv, map_comp]
  | add x y hx hy => simp only [_root_.map_add, hx, hy]

theorem lift_mu_mulRight (a : Φ.B) (z : Φ.B ⊗[ℂ] Φ.B) :
    TensorProduct.lift (Φ.mu (A G) (A G)) (TensorProduct.map LinearMap.id (Φ.mulB.flip a) z) =
      Φ.map ((α_ _ _ _).hom ≫ A G ◁ mul) (Φ.mu _ _ (TensorProduct.lift (Φ.mu (A G) (A G)) z) a) := by
  induction z using TensorProduct.inductionOn with
  | tmul x y =>
    simp only [TensorProduct.map_tmul, TensorProduct.lift.tmul, LinearMap.id_apply,
      LinearMap.flip_apply, mulB_apply]
    rw [map_comp, mu_assoc, map_whiskerLeft]
  | add x y hx hy => simp only [_root_.map_add, hx, hy, LinearMap.add_apply]

theorem sepB_bimod (a : Φ.B) :
    TensorProduct.map (Φ.mulB a) LinearMap.id Φ.sepB =
      TensorProduct.map LinearMap.id (Φ.mulB.flip a) Φ.sepB := by
  apply (Φ.muEquiv (A G) (A G)).injective
  show TensorProduct.lift (Φ.mu (A G) (A G)) _ = TensorProduct.lift (Φ.mu (A G) (A G)) _
  have h2 : TensorProduct.lift (Φ.mu (A G) (A G)) Φ.sepB = Φ.map sep Φ.e :=
    (Φ.muEquiv (A G) (A G)).apply_symm_apply _
  rw [lift_mu_mulLeft, lift_mu_mulRight, h2, ← map_whiskerLeft, ← map_whiskerRight, mu_e_right,
    mu_e_left, ← map_comp, ← map_comp, ← map_comp, ← map_comp]
  rw [sep_bimod]

/-- **The Galois algebra is semisimple.** -/
theorem isSemisimpleRing_Bsub : IsSemisimpleRing Φ.Bsub := by
  set s' := TensorProduct.map Φ.Bequiv.toLinearMap Φ.Bequiv.toLinearMap Φ.sepB
  refine isSemisimpleRing_of_sep s' ?_ ?_
  · have : TensorProduct.lift (LinearMap.mul ℂ Φ.Bsub) ∘ₗ
        TensorProduct.map Φ.Bequiv.toLinearMap Φ.Bequiv.toLinearMap =
        Φ.Bequiv.toLinearMap ∘ₗ TensorProduct.lift Φ.mulB := by
      apply TensorProduct.ext'
      intro x y
      simp [Bequiv_mul]
    rw [show TensorProduct.lift (LinearMap.mul ℂ Φ.Bsub) s' = _ from
      LinearMap.congr_fun this Φ.sepB]
    simp [lift_mulB_sepB, Bequiv_one]
  · intro b
    obtain ⟨a, rfl⟩ := Φ.Bequiv.surjective b
    have hL : TensorProduct.map (LinearMap.mulLeft ℂ (Φ.Bequiv a)) LinearMap.id ∘ₗ
        TensorProduct.map Φ.Bequiv.toLinearMap Φ.Bequiv.toLinearMap =
        TensorProduct.map Φ.Bequiv.toLinearMap Φ.Bequiv.toLinearMap ∘ₗ
          TensorProduct.map (Φ.mulB a) LinearMap.id := by
      apply TensorProduct.ext'
      intro x y
      simp [Bequiv_mul]
    have hR : TensorProduct.map LinearMap.id (LinearMap.mulRight ℂ (Φ.Bequiv a)) ∘ₗ
        TensorProduct.map Φ.Bequiv.toLinearMap Φ.Bequiv.toLinearMap =
        TensorProduct.map Φ.Bequiv.toLinearMap Φ.Bequiv.toLinearMap ∘ₗ
          TensorProduct.map LinearMap.id (Φ.mulB.flip a) := by
      apply TensorProduct.ext'
      intro x y
      simp [Bequiv_mul]
    have e1 := LinearMap.congr_fun hL Φ.sepB
    have e2 := LinearMap.congr_fun hR Φ.sepB
    simp only [LinearMap.comp_apply] at e1 e2
    rw [e1, e2, sepB_bimod]

end RepFiber

end AutoTQFT
