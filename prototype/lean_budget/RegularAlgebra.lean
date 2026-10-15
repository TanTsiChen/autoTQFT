import Mathlib.RepresentationTheory.FDRep
import Mathlib.Analysis.Complex.Basic

/-!
# The regular algebra `ℂ(G)` in `Rep(G)`

Concrete morphisms in `FDRep ℂ G` used by the Galois-algebra argument for fiber functors
(`RepFiber.lean`).  Here `A = ℂ(G)` is the space of functions `G → ℂ` with the right regular
action `(s · f)(t) = f(t s)`.

* `RegAlg.mul`, `RegAlg.unit` : pointwise multiplication and the unit; `mul_assoc'`, `unit_mul`,
  `mul_unit` : `A` is an algebra object;
* `RegAlg.lt h` : left translations, algebra automorphisms of `A` in `Rep(G)`; their sum is the
  projection onto the constants (`sum_lt`);
* `RegAlg.sep` : the separability element `∑ₓ δₓ ⊗ δₓ` (`sep_mul`, `sep_bimod`);
* `RegAlg.ix`, `RegAlg.px` : `A ⊗ A ≅ A^{⊕ |G|}` (`px_ix`, `sum_ix_px`);
* `RegAlg.ell u` : the Frobenius-reciprocity map `V → A`, `v ↦ (t ↦ u(t v))` for `u ∈ V^*`,
  with its product (`ell_tensor`), translation (`ell_lt`), naturality (`ell_comp`) and symmetry
  (`braid_ell`) rules; `RegAlg.rr` and `sum_ell_rr` exhibit `V` as a retract of a sum of copies
  of `A`.

All morphisms in `FDRep ℂ G` are concrete, so these are checked on elements.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory

namespace RegAlg

variable {G : Type} [Group G]

/-- A morphism of `FDRep ℂ G` from an equivariant linear map. -/
def mkHom {V W : FDRep ℂ G} (f : V →ₗ[ℂ] W)
    (hf : ∀ g x, f (V.ρ g x) = W.ρ g (f x)) : V ⟶ W where
  hom := InducedCategory.homMk (ModuleCat.ofHom f)
  comm g := by ext x; exact hf g x

/-- The underlying linear map of a morphism of `FDRep ℂ G`. -/
def lin {V W : FDRep ℂ G} (f : V ⟶ W) : V →ₗ[ℂ] W := f.hom.hom.hom

@[simp] theorem lin_mkHom {V W : FDRep ℂ G} (f : V →ₗ[ℂ] W) (hf) : lin (mkHom f hf) = f := rfl

theorem hom_ext' {V W : FDRep ℂ G} {f g : V ⟶ W} (h : ∀ x, lin f x = lin g x) : f = g := by
  ext x; exact h x

theorem hom_ext_unit {W : FDRep ℂ G} {f g : 𝟙_ (FDRep ℂ G) ⟶ W}
    (h : ∀ c : ℂ, lin f c = lin g c) : f = g := hom_ext' h

@[simp] theorem lin_id_apply {V : FDRep ℂ G} (x : V) : lin (𝟙 V) x = x := rfl

@[simp] theorem lin_add {V W : FDRep ℂ G} (f g : V ⟶ W) : lin (f + g) = lin f + lin g := rfl

@[simp] theorem lin_smul {V W : FDRep ℂ G} (c : ℂ) (f : V ⟶ W) : lin (c • f) = c • lin f := rfl

@[simp] theorem lin_zero {V W : FDRep ℂ G} : lin (0 : V ⟶ W) = 0 := rfl

theorem lin_sum {V W : FDRep ℂ G} {ι : Type*} (s : Finset ι) (f : ι → (V ⟶ W)) :
    lin (∑ i ∈ s, f i) = ∑ i ∈ s, lin (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => rfl
  | insert a s ha ih => rw [Finset.sum_insert ha, lin_add, ih, Finset.sum_insert ha]

theorem lin_tensorHom_tmul {V V' W W' : FDRep ℂ G} (f : V ⟶ V') (g : W ⟶ W') (x : V) (y : W) :
    lin (f ⊗ₘ g) (x ⊗ₜ y) = lin f x ⊗ₜ lin g y := rfl

theorem lin_whiskerRight_tmul {V V' : FDRep ℂ G} (f : V ⟶ V') (W : FDRep ℂ G) (x : V) (y : W) :
    lin (f ▷ W) (x ⊗ₜ y) = lin f x ⊗ₜ y := rfl

theorem lin_whiskerLeft_tmul (W : FDRep ℂ G) {V V' : FDRep ℂ G} (f : V ⟶ V') (y : W) (x : V) :
    lin (W ◁ f) (y ⊗ₜ x) = y ⊗ₜ lin f x := rfl

theorem lin_assoc_hom_tmul (U V W : FDRep ℂ G) (x : U) (y : V) (z : W) :
    lin (α_ U V W).hom ((x ⊗ₜ y) ⊗ₜ z) = x ⊗ₜ (y ⊗ₜ z) := rfl

theorem lin_assoc_inv_tmul (U V W : FDRep ℂ G) (x : U) (y : V) (z : W) :
    lin (α_ U V W).inv (x ⊗ₜ (y ⊗ₜ z)) = (x ⊗ₜ y) ⊗ₜ z := rfl

theorem lin_braid_tmul (V W : FDRep ℂ G) (x : V) (y : W) :
    lin (β_ V W).hom (x ⊗ₜ y) = y ⊗ₜ x := rfl

theorem lin_leftUnitor_tmul (V : FDRep ℂ G) (c : ℂ) (x : V) :
    lin (λ_ V).hom (c ⊗ₜ x) = c • x := rfl

theorem lin_rightUnitor_tmul (V : FDRep ℂ G) (c : ℂ) (x : V) :
    lin (ρ_ V).hom (x ⊗ₜ c) = c • x := rfl

theorem lin_comp_apply {U V W : FDRep ℂ G} (f : U ⟶ V) (g : V ⟶ W) (x : U) :
    lin (f ≫ g) x = lin g (lin f x) := rfl

theorem lin_comm {V W : FDRep ℂ G} (f : V ⟶ W) (g : G) (x : V) :
    lin f (V.ρ g x) = W.ρ g (lin f x) := by
  have := f.comm g
  exact congrArg (fun F : V.V ⟶ W.V => F.hom.hom x) this

variable (G) [Fintype G] [DecidableEq G]

/-- The right regular representation on `G → ℂ`. -/
def regRep : Representation ℂ G (G → ℂ) where
  toFun s :=
  { toFun f t := f (t * s)
    map_add' _ _ := rfl
    map_smul' _ _ := rfl }
  map_one' := by ext; simp
  map_mul' _ _ := by ext; simp [mul_assoc]

@[simp] theorem regRep_apply (s t : G) (f : G → ℂ) : regRep G s f t = f (t * s) := rfl

/-- The regular algebra `A = ℂ(G)` as an object of `Rep(G)`. -/
abbrev A : FDRep ℂ G := FDRep.of (regRep G)

variable {G}

/-! ### Multiplication and unit -/

/-- Multiplication `A ⊗ A → A`. -/
def mul : A G ⊗ A G ⟶ A G :=
  mkHom (LinearMap.mul' ℂ (G → ℂ)) (by
    intro g x
    induction x using TensorProduct.inductionOn with
    | tmul f f' => rfl
    | add x y hx hy => simp only [map_add, hx, hy])

@[simp] theorem mul_tmul (f f' : G → ℂ) : lin (mul (G := G)) (f ⊗ₜ f') = f * f' := rfl

/-- The linear unit map `ℂ → ℂ(G)`. -/
def unitL : ℂ →ₗ[ℂ] (G → ℂ) where
  toFun c := c • (1 : G → ℂ)
  map_add' a b := add_smul a b _
  map_smul' a b := (smul_smul a b _).symm

/-- The unit `𝟙 → A`. -/
def unit : 𝟙_ (FDRep ℂ G) ⟶ A G :=
  mkHom unitL (by intro g c; rfl)

@[simp] theorem unit_apply (c : ℂ) : lin (unit (G := G)) c = c • (1 : G → ℂ) := rfl

theorem mul_assoc' : (mul (G := G) ▷ A G) ≫ mul = (α_ _ _ _).hom ≫ (A G ◁ mul) ≫ mul := by
  apply hom_ext'
  intro x
  induction x using TensorProduct.inductionOn with
  | tmul x z =>
    induction x using TensorProduct.inductionOn with
    | tmul f f' => exact (_root_.mul_assoc f f' z)
    | add a b ha hb =>
      simp only [TensorProduct.add_tmul, map_add] at ha hb ⊢; rw [ha, hb]
  | add x y hx hy => simp only [map_add] at hx hy ⊢; rw [hx, hy]

theorem unit_mul : (unit (G := G) ▷ A G) ≫ mul = (λ_ (A G)).hom := by
  apply hom_ext'
  intro x
  induction x using TensorProduct.inductionOn with
  | tmul c f =>
    show (c • (1 : G → ℂ)) * f = c • f
    simp
  | add x y hx hy => simp only [map_add] at hx hy ⊢; rw [hx, hy]

theorem mul_unit : (A G ◁ unit (G := G)) ≫ mul = (ρ_ (A G)).hom := by
  apply hom_ext'
  intro x
  induction x using TensorProduct.inductionOn with
  | tmul f c =>
    show f * (c • (1 : G → ℂ)) = c • f
    simp
  | add x y hx hy => simp only [map_add] at hx hy ⊢; rw [hx, hy]

/-! ### Left translations -/

/-- The left translation `(λ_h f)(t) = f(h⁻¹ t)`, an endomorphism of `A` in `Rep(G)`. -/
def lt (h : G) : A G ⟶ A G :=
  mkHom
    { toFun f t := f (h⁻¹ * t)
      map_add' _ _ := rfl
      map_smul' _ _ := rfl }
    (by intro g f; funext t; simp [_root_.mul_assoc])

@[simp] theorem lt_apply (h : G) (f : G → ℂ) (t : G) : lin (lt h) f t = f (h⁻¹ * t) := rfl

theorem lt_mul (h : G) : (lt h ⊗ₘ lt h) ≫ mul = mul ≫ lt h := by
  apply hom_ext'
  intro x
  induction x using TensorProduct.inductionOn with
  | tmul f f' => rfl
  | add x y hx hy => simp only [map_add] at hx hy ⊢; rw [hx, hy]

theorem unit_lt (h : G) : unit ≫ lt h = unit := by
  apply hom_ext'
  intro c
  funext t
  rfl

theorem lt_mul_lt (h h' : G) : lt h ≫ lt h' = lt (h' * h) := by
  apply hom_ext'
  intro f
  funext t
  show f (h⁻¹ * (h'⁻¹ * t)) = f ((h' * h)⁻¹ * t)
  simp [_root_.mul_assoc]

theorem lt_one : lt (1 : G) = 𝟙 _ := by
  apply hom_ext'
  intro f
  funext t
  show f (1⁻¹ * t) = f t
  simp

/-- The summation map `A → 𝟙`, `f ↦ ∑ₜ f t`. -/
def sumMap : A G ⟶ 𝟙_ (FDRep ℂ G) :=
  mkHom
    { toFun f := ∑ t, f t
      map_add' _ _ := by simp [Finset.sum_add_distrib]
      map_smul' _ _ := by simp [Finset.mul_sum] }
    (by
      intro g f
      show ∑ t, f (t * g) = ∑ t, f t
      exact Fintype.sum_equiv (Equiv.mulRight g) _ _ (fun _ => rfl))

@[simp] theorem sumMap_apply (f : G → ℂ) : lin (sumMap (G := G)) f = ∑ t, f t := rfl

/-- **Averaging over left translations is the projection to the constants.** -/
theorem sum_lt : ∑ h : G, lt h = sumMap ≫ unit := by
  apply hom_ext'
  intro f
  funext t
  have : lin (∑ h : G, lt h) f = ∑ h : G, lin (lt h) f := by
    rw [lin_sum, LinearMap.sum_apply]
  rw [this, lin_comp_apply]
  change (∑ h : G, (fun t => f (h⁻¹ * t) : G → ℂ)) t = (∑ s, f s) * 1
  rw [Finset.sum_apply, mul_one]
  exact Fintype.sum_equiv ((Equiv.inv G).trans (Equiv.mulRight t)) _ _
    (fun h => rfl)

theorem unit_sumMap : unit ≫ sumMap = (Fintype.card G : ℂ) • 𝟙 (𝟙_ (FDRep ℂ G)) := by
  apply hom_ext_unit
  intro c
  change ∑ _t : G, c * 1 = (Fintype.card G : ℂ) * c
  simp

/-! ### The separability element -/

/-- `δₓ`. -/
abbrev dl (x : G) : G → ℂ := Pi.single x 1

theorem regRep_dl (g x : G) : regRep G g (dl (x * g)) = dl x := by
  funext t
  simp only [regRep_apply, Pi.single_apply, mul_left_inj]

/-- The separability element `𝟙 → A ⊗ A`, `c ↦ c ∑ₓ δₓ ⊗ δₓ`. -/
def sep : 𝟙_ (FDRep ℂ G) ⟶ A G ⊗ A G :=
  mkHom (LinearMap.toSpanSingleton ℂ _ (∑ x, dl x ⊗ₜ[ℂ] dl x))
    (by
      intro g c
      show c • ∑ x, dl x ⊗ₜ[ℂ] dl x = (A G ⊗ A G).ρ g (c • ∑ x, dl x ⊗ₜ[ℂ] dl x)
      rw [map_smul, map_sum]
      congr 1
      refine Fintype.sum_equiv (Equiv.mulRight g) _ _ (fun x => ?_)
      show dl x ⊗ₜ[ℂ] dl x = regRep G g (dl (x * g)) ⊗ₜ[ℂ] regRep G g (dl (x * g))
      rw [regRep_dl])

theorem sep_apply (c : ℂ) : lin (sep (G := G)) c = c • ∑ x, dl x ⊗ₜ[ℂ] dl x := rfl

theorem dl_mul_dl (x y : G) : dl x * dl y = if x = y then dl x else 0 := by
  funext t
  by_cases h : x = y
  · subst h; simp [Pi.single_apply]
  · simp only [h, ite_false, Pi.mul_apply, Pi.single_apply, Pi.zero_apply]
    by_cases h1 : t = x
    · subst h1; simp [h]
    · simp [h1]

theorem sum_dl : ∑ x : G, dl x = 1 := by
  funext t; simp [Finset.sum_apply, Pi.single_apply]

theorem sep_mul : sep ≫ mul = unit (G := G) := by
  apply hom_ext'
  intro c
  rw [lin_comp_apply, sep_apply, map_smul, map_sum]
  change (c : ℂ) • ∑ x : G, (dl x * dl x : G → ℂ) = (c : ℂ) • (1 : G → ℂ)
  simp only [dl_mul_dl, ite_true, sum_dl]

theorem f_mul_dl (f : G → ℂ) (x : G) : f * dl x = f x • dl x := by
  funext t; simp [Pi.single_apply]; split_ifs <;> simp_all

theorem dl_mul_f (f : G → ℂ) (x : G) : dl x * f = f x • dl x := by
  rw [_root_.mul_comm, f_mul_dl]

/-- The bimodule property of the separability element. -/
theorem sep_bimod : (ρ_ (A G)).inv ≫ (A G ◁ sep) ≫ (α_ _ _ _).inv ≫ (mul ▷ A G) =
    (λ_ (A G)).inv ≫ (sep ▷ A G) ≫ (α_ _ _ _).hom ≫ (A G ◁ mul) := by
  apply hom_ext'
  intro f
  change lin (mul ▷ A G) (lin (α_ _ _ _).inv (f ⊗ₜ ((1 : ℂ) • ∑ x, dl x ⊗ₜ[ℂ] dl x))) =
    lin (A G ◁ mul) (lin (α_ _ _ _).hom (((1 : ℂ) • ∑ x, dl x ⊗ₜ[ℂ] dl x) ⊗ₜ f))
  rw [one_smul, TensorProduct.tmul_sum, TensorProduct.sum_tmul, map_sum, map_sum,
    map_sum, map_sum]
  refine Finset.sum_congr rfl (fun x _ => ?_)
  change (f * dl x : G → ℂ) ⊗ₜ[ℂ] dl x = dl x ⊗ₜ[ℂ] (dl x * f : G → ℂ)
  rw [f_mul_dl, dl_mul_f, TensorProduct.smul_tmul]

/-! ### `A ⊗ A ≅ A^{⊕|G|}` -/

/-- `iₓ : A → A ⊗ A`, `δ_y ↦ δ_y ⊗ δ_{x y}`. -/
def ix (x : G) : A G ⟶ A G ⊗ A G :=
  mkHom
    { toFun f := ∑ y, f y • (dl y ⊗ₜ[ℂ] dl (x * y))
      map_add' _ _ := by simp [add_smul, Finset.sum_add_distrib]
      map_smul' _ _ := by simp [smul_smul, Finset.smul_sum] }
    (by
      intro g f
      show ∑ y, f (y * g) • (dl y ⊗ₜ[ℂ] dl (x * y)) =
        (A G ⊗ A G).ρ g (∑ y, f y • (dl y ⊗ₜ[ℂ] dl (x * y)))
      rw [map_sum]
      refine Fintype.sum_equiv (Equiv.mulRight g) _ _ (fun y => ?_)
      rw [map_smul]
      show f (y * g) • (dl y ⊗ₜ[ℂ] dl (x * y)) =
        f (y * g) • (regRep G g (dl (y * g)) ⊗ₜ[ℂ] regRep G g (dl (x * (y * g))))
      have h1 : ∀ z : G, regRep G g (dl (z * g)) = dl z := by
        intro z
        funext t
        simp only [regRep_apply, Pi.single_apply, mul_left_inj]
      rw [h1, ← _root_.mul_assoc, h1])

theorem ix_apply (x : G) (f : G → ℂ) :
    lin (ix x) f = ∑ y, f y • (dl y ⊗ₜ[ℂ] dl (x * y)) := rfl

/-- `pₓ : A ⊗ A → A`, `f ⊗ g ↦ (y ↦ f y g (x y))`. -/
def px (x : G) : A G ⊗ A G ⟶ A G :=
  mkHom
    (TensorProduct.lift
      { toFun f :=
        { toFun g y := f y * g (x * y)
          map_add' _ _ := by funext y; simp [mul_add]
          map_smul' _ _ := by funext y; simp; ring }
        map_add' _ _ := by ext; simp [add_mul]
        map_smul' _ _ := by ext; simp [mul_assoc] })
    (by
      intro g z
      induction z using TensorProduct.inductionOn with
      | tmul f f' =>
        funext y
        change f (y * g) * f' (x * y * g) = f (y * g) * f' (x * (y * g))
        rw [_root_.mul_assoc]
      | add a b ha hb => simp only [map_add] at ha hb ⊢; rw [ha, hb])

theorem px_tmul (x : G) (f f' : G → ℂ) :
    lin (px x) (f ⊗ₜ f') = fun y => f y * f' (x * y) := rfl

theorem px_ix (x x' : G) : ix x' ≫ px x = if x = x' then 𝟙 _ else 0 := by
  apply hom_ext'
  intro f
  rw [lin_comp_apply, ix_apply, map_sum]
  simp only [map_smul]
  funext t
  change (∑ y, f y • (fun s => dl y s * dl (x' * y) (x * s) : G → ℂ)) t = _
  rw [Finset.sum_apply]
  simp only [Pi.smul_apply, smul_eq_mul, Pi.single_apply]
  split_ifs with h
  · subst h
    rw [Finset.sum_eq_single t]
    · simp; rfl
    · intro b _ hb; simp [Ne.symm hb]
    · simp
  · change _ = (0 : ℂ)
    refine Finset.sum_eq_zero (fun y _ => ?_)
    by_cases hy : t = y
    · subst hy
      have : x * t ≠ x' * t := fun e => h (mul_right_cancel e)
      simp [this]
    · simp [hy]

theorem f_expand (f : G → ℂ) : f = ∑ y, f y • dl y := by
  funext t; simp [Finset.sum_apply, Pi.single_apply]

theorem sum_ix_px : ∑ x : G, px x ≫ ix x = 𝟙 (A G ⊗ A G) := by
  apply hom_ext'
  intro z
  have hs : ∀ w, lin (∑ x : G, px x ≫ ix x) w = ∑ x : G, lin (ix x) (lin (px x) w) := by
    intro w; rw [lin_sum, LinearMap.sum_apply]; rfl
  rw [hs]
  induction z using TensorProduct.inductionOn with
  | add a b ha hb => simp only [map_add, Finset.sum_add_distrib] at ha hb ⊢; rw [ha, hb]
  | tmul f f' =>
    change ∑ x : G, ∑ y, (f y * f' (x * y)) • (dl y ⊗ₜ[ℂ] dl (x * y)) = f ⊗ₜ[ℂ] f'
    conv_rhs => rw [f_expand f, f_expand f', TensorProduct.sum_tmul]
    simp only [TensorProduct.tmul_sum, TensorProduct.smul_tmul_smul]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun y _ => ?_)
    exact Fintype.sum_equiv (Equiv.mulRight y) _ _ (fun x => rfl)

/-! ### Frobenius reciprocity maps -/

/-- `ℓ_u : V → A`, `v ↦ (t ↦ u(t · v))`, for a functional `u` on `V`. -/
def ell (V : FDRep ℂ G) (u : Module.Dual ℂ V) : V ⟶ A G :=
  mkHom
    { toFun v t := u (V.ρ t v)
      map_add' _ _ := by funext t; simp
      map_smul' _ _ := by funext t; simp }
    (by
      intro g v
      funext t
      change u (V.ρ t (V.ρ g v)) = u (V.ρ (t * g) v)
      rw [map_mul, Module.End.mul_apply])

theorem ell_apply (V : FDRep ℂ G) (u : Module.Dual ℂ V) (v : V) (t : G) :
    lin (ell V u) v t = u (V.ρ t v) := rfl

theorem ell_add (V : FDRep ℂ G) (u u' : Module.Dual ℂ V) :
    ell V (u + u') = ell V u + ell V u' := by
  apply hom_ext'; intro v; funext t; rfl

theorem ell_smul (V : FDRep ℂ G) (c : ℂ) (u : Module.Dual ℂ V) :
    ell V (c • u) = c • ell V u := by
  apply hom_ext'; intro v; funext t; rfl

/-- **Products of Frobenius maps.** -/
theorem ell_tensor (V W : FDRep ℂ G) (u : Module.Dual ℂ V) (w : Module.Dual ℂ W) :
    (ell V u ⊗ₘ ell W w) ≫ mul = ell (V ⊗ W) (TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w)) := by
  apply hom_ext'
  intro z
  induction z using TensorProduct.inductionOn with
  | tmul v v' =>
    funext t
    change u (V.ρ t v) * w (W.ρ t v') =
      TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w) (V.ρ t v ⊗ₜ W.ρ t v')
    rw [TensorProduct.dualDistrib_apply]
  | add a b ha hb => simp only [map_add] at ha hb ⊢; rw [ha, hb]

/-- Left translations act on Frobenius maps by translating the functional. -/
theorem ell_lt (V : FDRep ℂ G) (u : Module.Dual ℂ V) (h : G) :
    ell V u ≫ lt h = ell V (u ∘ₗ V.ρ h⁻¹) := by
  apply hom_ext'
  intro v
  funext t
  change u (V.ρ (h⁻¹ * t) v) = u (V.ρ h⁻¹ (V.ρ t v))
  rw [map_mul, Module.End.mul_apply]

/-- Naturality of Frobenius maps. -/
theorem ell_comp {V W : FDRep ℂ G} (f : V ⟶ W) (u : Module.Dual ℂ W) :
    f ≫ ell W u = ell V (u ∘ₗ lin f) := by
  apply hom_ext'
  intro v
  funext t
  change u (W.ρ t (lin f v)) = u (lin f (V.ρ t v))
  rw [lin_comm]

/-- Frobenius maps and the symmetry of `Rep(G)`. -/
theorem braid_ell (V W : FDRep ℂ G) (u : Module.Dual ℂ V) (w : Module.Dual ℂ W) :
    (β_ V W).hom ≫ ell (W ⊗ V) (TensorProduct.dualDistrib ℂ W V (w ⊗ₜ u)) =
      ell (V ⊗ W) (TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w)) := by
  apply hom_ext'
  intro z
  induction z using TensorProduct.inductionOn with
  | tmul v v' =>
    funext t
    change TensorProduct.dualDistrib ℂ W V (w ⊗ₜ u) (W.ρ t v' ⊗ₜ V.ρ t v) =
      TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w) (V.ρ t v ⊗ₜ W.ρ t v')
    rw [TensorProduct.dualDistrib_apply, TensorProduct.dualDistrib_apply, _root_.mul_comm]
  | add a b ha hb => simp only [map_add] at ha hb ⊢; rw [ha, hb]

/-- `r_v : A → V`, `f ↦ |G|⁻¹ ∑ₜ f(t) t⁻¹ v`. -/
def rr (V : FDRep ℂ G) (v : V) : A G ⟶ V :=
  mkHom
    { toFun f := (Fintype.card G : ℂ)⁻¹ • ∑ t, f t • V.ρ t⁻¹ v
      map_add' _ _ := by simp [add_smul, Finset.sum_add_distrib]
      map_smul' _ _ := by simp [smul_smul, Finset.smul_sum, _root_.mul_comm, _root_.mul_assoc] }
    (by
      intro g f
      change (Fintype.card G : ℂ)⁻¹ • ∑ t, f (t * g) • V.ρ t⁻¹ v =
        V.ρ g ((Fintype.card G : ℂ)⁻¹ • ∑ t, f t • V.ρ t⁻¹ v)
      rw [map_smul, map_sum]
      congr 1
      refine Fintype.sum_equiv (Equiv.mulRight g) _ _ (fun t => ?_)
      rw [map_smul]
      congr 1
      change V.ρ t⁻¹ v = V.ρ g (V.ρ (t * g)⁻¹ v)
      rw [← Module.End.mul_apply, ← map_mul]
      simp)

/-- **`V` is a retract of a sum of copies of `A`.** -/
theorem sum_ell_rr (V : FDRep ℂ G) {ι : Type*} [Fintype ι] (b : Module.Basis ι ℂ V) :
    ∑ i, ell V (b.coord i) ≫ rr V (b i) = 𝟙 V := by
  apply hom_ext'
  intro v
  rw [lin_sum, LinearMap.sum_apply]
  change ∑ i, (Fintype.card G : ℂ)⁻¹ • ∑ t, b.coord i (V.ρ t v) • V.ρ t⁻¹ (b i) = v
  rw [← Finset.smul_sum, Finset.sum_comm]
  have : ∀ t : G, ∑ i, b.coord i (V.ρ t v) • V.ρ t⁻¹ (b i) = v := by
    intro t
    simp_rw [← map_smul]
    rw [← map_sum]
    simp only [Module.Basis.coord_apply, Module.Basis.sum_repr]
    rw [← Module.End.mul_apply, ← map_mul]
    simp
  simp only [this, Finset.sum_const, Finset.card_univ, ← Nat.cast_smul_eq_nsmul ℂ, smul_smul]
  have hG : (Fintype.card G : ℂ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  rw [inv_mul_cancel₀ hG, one_smul]

end RegAlg

end AutoTQFT
