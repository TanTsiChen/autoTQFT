import NearGroupDimension

/-!
# The group-output block `F^{ρρρ}_g` and the pentagon `(ρ, ρ, ρ, ρ) → g`

For a group simple `g ∈ K` the space `Hom(g, ρ ⊗ ρ ⊗ ρ)` has dimension `κ`: both in the left
trees `(ρ ⊗ ρ) ⊗ ρ ⟶ ρ ⊗ ρ ⟶ g` and in the right trees `ρ ⊗ (ρ ⊗ ρ) ⟶ ρ ⊗ ρ ⟶ g` the
intermediate channel must be `ρ` (a group channel `h` would give `h ⊗ ρ ≅ ρ ≠ g`). With the fusion
bases of `NGBasis` this gives the `κ × κ` matrix

`G(g)_{a i} = ⟨s_g ≫ (t_i ▷ ρ) ≫ α ≫ (ρ ◁ p_a) ≫ q_g⟩`  (`Gc`)

and its inverse `G'(g)` computed with `α⁻¹` (`Gic`, `Gc_Gic`, `Gic_Gc`), together with the
**group-output mixed scalars**

`Y(g, h) = ⟨s_g ≫ (u_h ▷ ρ) ≫ α ≫ (ρ ◁ f_h) ≫ q_g⟩`  (`Yc`),

the scalar by which the `h`-conjugation acts on the line `Hom(g, ρ ⊗ ρ)`.

**Theorem** (`pentagon_group_out`). The pentagon on `(ρ, ρ, ρ, ρ)` with output `g` reads

`G(g)_{u j} G(g)_{v i} = ∑_h Q_{h;ij} Y(g,h) R_{uv;h} + ∑_{a,b} L_{ab;ij} ∑_c L_{uv;ac} G(g)_{c b}`.

Two further components of the same pentagon, in which the left tree
(`pentagon_group_out_left_group`) or the right tree (`pentagon_group_out_right_group`) passes
through a group channel, are also proved. (The component with group channels at both ends involves
the associator data of the pointed part and is not treated.)

`NGGroupOutSystem` adds `G`, `G'`, `Y`, the inverse relations and these pentagons to `NGDimSystem`,
and `groupOutSystem_nonempty` shows that every spherical realization (pointed, irrational `d`,
`κ = N k`) yields a solution. No positivity or conjugation is used.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (B : NGBasis E X J) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- `G(g)_{a i}`: the block `F^{ρρρ}_g` (left tree `i`, right tree `a`). -/
def Gc (g : {c : ι // c ≠ X}) (a i : J) : ℂ :=
  E.scS g.1 (B.s g ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p a) ≫ B.q g)

/-- `G'(g)_{i a}`: the inverse block, computed with `α⁻¹`. -/
def Gic (g : {c : ι // c ≠ X}) (i a : J) : ℂ :=
  E.scS g.1 (B.s g ≫ (ρ ◁ B.t a) ≫ (α_ ρ ρ ρ).inv ≫ (B.p i ▷ ρ) ≫ B.q g)

/-- `Y(g, h)`: the `h`-conjugation on the line `Hom(g, ρ ⊗ ρ)` (the block `F^{ρhρ}_g`). -/
def Yc (g k : {c : ι // c ≠ X}) : ℂ :=
  E.scS g.1 (B.s g ≫ ((E.rIso h hpt k).inv ▷ ρ) ≫ (α_ ρ (E.S k.1) ρ).hom ≫
    (ρ ◁ (E.lIso h hpt k).hom) ≫ B.q g)

omit [DecidableEq J] in
theorem scS_smul_id_g (g : {c : ι // c ≠ X}) (f : E.S g.1 ⟶ E.S g.1) :
    f = E.scS g.1 f • 𝟙 _ := (E.scS_smul_id g.1 f).symm

omit [DecidableEq J] in
theorem scS_one_g (g : {c : ι // c ≠ X}) : E.scS g.1 (𝟙 _) = 1 :=
  (E.scS_eq_iff g.1 _ 1).mpr (one_smul _ _).symm

/-- A map `g ⟶ ρ ⊗ ρ` is a multiple of `s_g`. -/
theorem expand_s (g : {c : ι // c ≠ X}) (ψ : E.S g.1 ⟶ ρ ⊗ ρ) :
    ψ = E.scS g.1 (ψ ≫ B.q g) • B.s g := by
  conv_lhs => rw [← Category.comp_id ψ, ← B.total]
  have h2 : ∑ a, ψ ≫ B.p a ≫ B.t a = 0 := Finset.sum_eq_zero fun a _ => by
    rw [← Category.assoc, E.hom_S_eq_zero g.2 (ψ ≫ B.p a), zero_comp]
  rw [Preadditive.comp_add, Preadditive.comp_sum, Preadditive.comp_sum, h2, add_zero,
    Finset.sum_eq_single g]
  · rw [← Category.assoc]
    conv_lhs => rw [scS_smul_id_g g (ψ ≫ B.q g)]
    rw [Linear.smul_comp, Category.id_comp]
  · intro k _ hk
    have hne : g.1 ≠ k.1 := fun e => hk (Subtype.ext e).symm
    rw [← Category.assoc, E.hom_S_eq_zero hne (ψ ≫ B.q k), zero_comp]
  · simp

include h hpt in
/-- **Right-tree expansion with output `g`**: `Hom(g, ρ ⊗ (ρ ⊗ ρ))` has basis `s_g ≫ (ρ ◁ t_b)`. -/
theorem expand_right_g (g : {c : ι // c ≠ X}) (φ : E.S g.1 ⟶ ρ ⊗ (ρ ⊗ ρ)) :
    φ = ∑ b, E.scS g.1 (φ ≫ (ρ ◁ B.p b) ≫ B.q g) • (B.s g ≫ (ρ ◁ B.t b)) := by
  conv_lhs => rw [← Category.comp_id φ, ← MonoidalCategory.whiskerLeft_id, ← B.total]
  rw [MonoidalPreadditive.whiskerLeft_add, CategoryTheory.whiskerLeft_sum,
    CategoryTheory.whiskerLeft_sum, Preadditive.comp_add, Preadditive.comp_sum,
    Preadditive.comp_sum, Finset.sum_eq_zero (s := univ) (fun k _ => by
      rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc,
        show φ ≫ ρ ◁ B.q k = (φ ≫ ρ ◁ B.q k ≫ (E.rIso h hpt k).hom) ≫ (E.rIso h hpt k).inv by
          simp,
        E.hom_S_eq_zero g.2 (φ ≫ ρ ◁ B.q k ≫ (E.rIso h hpt k).hom), zero_comp, zero_comp]),
    zero_add]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc]
  conv_lhs => rw [expand_s B g (φ ≫ ρ ◁ B.p b)]
  simp only [Linear.smul_comp, Category.assoc]

include h hpt in
/-- **Left-tree expansion with output `g`**: `Hom(g, (ρ ⊗ ρ) ⊗ ρ)` has basis `s_g ≫ (t_i ▷ ρ)`. -/
theorem expand_left_g (g : {c : ι // c ≠ X}) (ψ : E.S g.1 ⟶ (ρ ⊗ ρ) ⊗ ρ) :
    ψ = ∑ i, E.scS g.1 (ψ ≫ (B.p i ▷ ρ) ≫ B.q g) • (B.s g ≫ (B.t i ▷ ρ)) := by
  conv_lhs => rw [← Category.comp_id ψ, ← MonoidalCategory.id_whiskerRight, ← B.total]
  rw [MonoidalPreadditive.add_whiskerRight, CategoryTheory.sum_whiskerRight,
    CategoryTheory.sum_whiskerRight, Preadditive.comp_add, Preadditive.comp_sum,
    Preadditive.comp_sum, Finset.sum_eq_zero (s := univ) (fun k _ => by
      rw [MonoidalCategory.comp_whiskerRight, ← Category.assoc,
        show ψ ≫ B.q k ▷ ρ = (ψ ≫ B.q k ▷ ρ ≫ (E.lIso h hpt k).hom) ≫ (E.lIso h hpt k).inv by
          simp,
        E.hom_S_eq_zero g.2 (ψ ≫ B.q k ▷ ρ ≫ (E.lIso h hpt k).hom), zero_comp, zero_comp]),
    zero_add]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [MonoidalCategory.comp_whiskerRight, ← Category.assoc]
  conv_lhs => rw [expand_s B g (ψ ≫ B.p i ▷ ρ)]
  simp only [Linear.smul_comp, Category.assoc]

include h hpt in
/-- **`G(g) G'(g) = 1`** (left trees). -/
theorem Gc_Gic (g : {c : ι // c ≠ X}) (i i' : J) :
    ∑ a, Gc B g a i * Gic B g i' a = if i = i' then 1 else 0 := by
  have e := congrArg (fun φ => E.scS g.1 (φ ≫ (α_ ρ ρ ρ).inv ≫ (B.p i' ▷ ρ) ≫ B.q g))
    (expand_right_g B h hpt g (B.s g ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom))
  simp only [Category.assoc, Iso.hom_inv_id_assoc, Preadditive.sum_comp, Linear.smul_comp,
    map_sum, map_smul, smul_eq_mul] at e
  rw [← comp_whiskerRight_assoc, B.tp] at e
  simp only [Gc, Gic]
  rw [← e]
  split_ifs
  · simp [B.sq, scS_one_g]
  · simp

include h hpt in
/-- **`G'(g) G(g) = 1`** (right trees). -/
theorem Gic_Gc (g : {c : ι // c ≠ X}) (a a' : J) :
    ∑ i, Gic B g i a * Gc B g a' i = if a = a' then 1 else 0 := by
  have e := congrArg (fun ψ => E.scS g.1 (ψ ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p a') ≫ B.q g))
    (expand_left_g B h hpt g (B.s g ≫ (ρ ◁ B.t a) ≫ (α_ ρ ρ ρ).inv))
  simp only [Category.assoc, Iso.inv_hom_id_assoc, Preadditive.sum_comp, Linear.smul_comp,
    map_sum, map_smul, smul_eq_mul] at e
  rw [← MonoidalCategory.whiskerLeft_comp_assoc, B.tp] at e
  simp only [Gc, Gic]
  rw [← e]
  split_ifs
  · simp [B.sq, scS_one_g]
  · simp

/-- The right end of the group-output pentagon. -/
def PsiG (g : {c : ι // c ≠ X}) (u v : J) : ρ ⊗ (ρ ⊗ (ρ ⊗ ρ)) ⟶ E.S g.1 :=
  (ρ ◁ ρ ◁ B.p u) ≫ (ρ ◁ B.p v) ≫ B.q g

include h hpt in
theorem top_aux_g (g : {c : ι // c ≠ X}) (i j u v : J) :
    E.scS g.1 ((B.s g ≫ (B.t j ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫
      (α_ ρ ρ (ρ ⊗ ρ)).hom ≫ PsiG B g u v) = Gc B g u j * Gc B g v i := by
  conv_lhs => rw [expand_right_g B h hpt g (B.s g ≫ (B.t j ▷ ρ) ≫ (α_ ρ ρ ρ).hom)]
  have hs : ∀ b, (B.s g ≫ (ρ ◁ B.t b)) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫ (α_ ρ ρ (ρ ⊗ ρ)).hom ≫
      PsiG B g u v = B.s g ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ ρ ◁ (B.t b ≫ B.p u)) ≫
        (ρ ◁ B.p v) ≫ B.q g := by
    intro b
    rw [PsiG, Category.assoc, whisker_exchange_assoc, associator_naturality_right_assoc]
    simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
  simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, smul_eq_mul, hs, B.tp]
  rw [Finset.sum_eq_single u]
  · simp [Gc, Category.assoc]
  · intro b _ hb; simp [hb]
  · simp

include h hpt in
theorem bottom_aux_g (g : {c : ι // c ≠ X}) (u v : J) (φ : ρ ⟶ ρ ⊗ (ρ ⊗ ρ)) :
    E.scS g.1 (B.s g ≫ (φ ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ (ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiG B g u v) =
      ∑ k, E.scS X (φ ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom) *
          (Yc B h hpt g k * Rc B h hpt u v k) +
        ∑ a, ∑ b, E.scS X (φ ≫ (ρ ◁ B.p a) ≫ B.p b) * ∑ c, Lc B u v a c * Gc B g c b := by
  have hstruct : ∀ {Z : E.C} (x : ρ ⟶ ρ ⊗ Z) (y : Z ⟶ ρ ⊗ ρ),
      B.s g ≫ ((x ≫ (ρ ◁ y)) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ (ρ ◁ (α_ ρ ρ ρ).hom) ≫
        PsiG B g u v = B.s g ≫ (x ▷ ρ) ≫ (α_ ρ Z ρ).hom ≫
          (ρ ◁ ((y ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ B.q g := by
    intro Z x y
    rw [PsiG, comp_whiskerRight_assoc, associator_naturality_middle_assoc]
    simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
  have hgrp : ∀ k, E.scS g.1 (B.s g ≫ ((E.rIso h hpt k).inv ▷ ρ) ≫ (α_ ρ (E.S k.1) ρ).hom ≫
      (ρ ◁ ((B.s k ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ B.q g) =
      Yc B h hpt g k * Rc B h hpt u v k := by
    intro k
    rw [expand_g h hpt k ((B.s k ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)]
    simp only [MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul, map_smul,
      smul_eq_mul]
    rw [mul_comm]
    rfl
  have hrho : ∀ a b, E.scS g.1 (B.s g ≫ (B.t b ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫
      (ρ ◁ ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ B.q g) =
      ∑ c, Lc B u v a c * Gc B g c b := by
    intro a b
    rw [expand_out B ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)]
    simp only [CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul]
    rfl
  conv_lhs => rw [expand_right B h hpt φ]
  simp only [MonoidalPreadditive.add_whiskerRight, CategoryTheory.sum_whiskerRight,
    MonoidalLinear.smul_whiskerRight, Preadditive.add_comp, Preadditive.sum_comp,
    Linear.smul_comp, Preadditive.comp_add, Preadditive.comp_sum, Linear.comp_smul, map_add,
    map_sum, map_smul, smul_eq_mul, hstruct, hgrp, hrho]

include h hpt in
/-- **The pentagon `(ρ, ρ, ρ, ρ) → g`**:
`G(g)_{uj} G(g)_{vi} = ∑_h Q_{h;ij} Y(g,h) R_{uv;h} + ∑_{a,b} L_{ab;ij} ∑_c L_{uv;ac} G(g)_{cb}`. -/
theorem pentagon_group_out (g : {c : ι // c ≠ X}) (i j u v : J) :
    Gc B g u j * Gc B g v i =
      ∑ k, Qc B h hpt k i j * Yc B h hpt g k * Rc B h hpt u v k +
        ∑ a, ∑ b, Lc B a b i j * ∑ c, Lc B u v a c * Gc B g c b := by
  have key := congrArg (fun f => E.scS g.1 (B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ f ≫
    PsiG B g u v)) (MonoidalCategory.pentagon ρ ρ ρ ρ)
  have hbot : B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ ρ ρ ρ).hom ▷ ρ ≫
      (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiG B g u v =
      B.s g ≫ ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫
        (ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiG B g u v := by
    simp only [comp_whiskerRight, Category.assoc]
  have htop : B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) ρ ρ).hom ≫
      (α_ ρ ρ (ρ ⊗ ρ)).hom) ≫ PsiG B g u v =
      (B.s g ≫ (B.t j ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫
        (α_ ρ ρ (ρ ⊗ ρ)).hom ≫ PsiG B g u v := by
    simp only [Category.assoc, associator_naturality_left_assoc]
  rw [hbot, htop, bottom_aux_g B h hpt, top_aux_g B h hpt] at key
  rw [← key]
  simp only [Lc, Qc, Category.assoc]
  congr 1
  refine Finset.sum_congr rfl fun k _ => ?_
  ring


include h hpt in
/-- **The pentagon `(ρ, ρ, ρ, ρ) → g`, left tree through a group channel `h'`**:
`∑_h P_{h;h'} Y(g,h) R_{uv;h} + ∑_{a,b} R_{ab;h'} ∑_c L_{uv;ac} G(g)_{cb} = 0`. -/
theorem pentagon_group_out_left_group (g k' : {c : ι // c ≠ X}) (u v : J) :
    ∑ k, Pc B h hpt k k' * (Yc B h hpt g k * Rc B h hpt u v k) +
      ∑ a, ∑ b, Rc B h hpt a b k' * ∑ c, Lc B u v a c * Gc B g c b = 0 := by
  set M := (E.lIso h hpt k').inv ≫ (B.s k' ▷ ρ) with hM
  have key := congrArg (fun f => E.scS g.1 (B.s g ≫ (M ▷ ρ) ≫ f ≫ PsiG B g u v))
    (MonoidalCategory.pentagon ρ ρ ρ ρ)
  have hbot : B.s g ≫ (M ▷ ρ) ≫ ((α_ ρ ρ ρ).hom ▷ ρ ≫
      (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiG B g u v =
      B.s g ≫ ((M ≫ (α_ ρ ρ ρ).hom) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫
        (ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiG B g u v := by
    simp only [comp_whiskerRight, Category.assoc]
  have htop : B.s g ≫ (M ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) ρ ρ).hom ≫
      (α_ ρ ρ (ρ ⊗ ρ)).hom) ≫ PsiG B g u v =
      (B.s g ≫ ((E.lIso h hpt k').inv ▷ ρ) ≫ (α_ (E.S k'.1) ρ ρ).hom ≫ (E.S k'.1 ◁ B.p u)) ≫
        (B.s k' ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p v) ≫ B.q g := by
    simp only [hM, PsiG, comp_whiskerRight, Category.assoc]
    rw [associator_naturality_left_assoc, ← associator_naturality_right_assoc,
      ← whisker_exchange_assoc]
  have hz : B.s g ≫ ((E.lIso h hpt k').inv ▷ ρ) ≫ (α_ (E.S k'.1) ρ ρ).hom ≫
      (E.S k'.1 ◁ B.p u) = 0 := by
    rw [show B.s g ≫ ((E.lIso h hpt k').inv ▷ ρ) ≫ (α_ (E.S k'.1) ρ ρ).hom ≫
        (E.S k'.1 ◁ B.p u) = (B.s g ≫ ((E.lIso h hpt k').inv ▷ ρ) ≫ (α_ (E.S k'.1) ρ ρ).hom ≫
        (E.S k'.1 ◁ B.p u) ≫ (E.lIso h hpt k').hom) ≫ (E.lIso h hpt k').inv by simp,
      E.hom_S_eq_zero g.2 (B.s g ≫ ((E.lIso h hpt k').inv ▷ ρ) ≫ (α_ (E.S k'.1) ρ ρ).hom ≫
        (E.S k'.1 ◁ B.p u) ≫ (E.lIso h hpt k').hom), zero_comp]
  rw [hbot, htop, hz, zero_comp, map_zero, bottom_aux_g B h hpt] at key
  simp only [hM, Pc, Rc, Category.assoc] at key ⊢
  exact key

/-- The right end of the group-output pentagon through a group channel `k`. -/
def PsiGr (g k : {c : ι // c ≠ X}) : ρ ⊗ (ρ ⊗ (ρ ⊗ ρ)) ⟶ E.S g.1 :=
  (ρ ◁ ρ ◁ B.q k) ≫ (ρ ◁ (E.rIso h hpt k).hom) ≫ B.q g

include h hpt in
theorem bottom_aux_gr (g k : {c : ι // c ≠ X}) (φ : ρ ⟶ ρ ⊗ (ρ ⊗ ρ)) :
    E.scS g.1 (B.s g ≫ (φ ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ (ρ ◁ (α_ ρ ρ ρ).hom) ≫
      PsiGr B h hpt g k) =
      ∑ m, E.scS X (φ ≫ (ρ ◁ B.q m) ≫ (E.rIso h hpt m).hom) *
          (Yc B h hpt g m * Pc B h hpt k m) +
        ∑ a, ∑ b, E.scS X (φ ≫ (ρ ◁ B.p a) ≫ B.p b) * ∑ c, Qc B h hpt k a c * Gc B g c b := by
  have hstruct : ∀ {Z : E.C} (x : ρ ⟶ ρ ⊗ Z) (y : Z ⟶ ρ ⊗ ρ),
      B.s g ≫ ((x ≫ (ρ ◁ y)) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ (ρ ◁ (α_ ρ ρ ρ).hom) ≫
        PsiGr B h hpt g k = B.s g ≫ (x ▷ ρ) ≫ (α_ ρ Z ρ).hom ≫
          (ρ ◁ ((y ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)) ≫ B.q g := by
    intro Z x y
    rw [PsiGr, comp_whiskerRight_assoc, associator_naturality_middle_assoc]
    simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]
  have hgrp : ∀ m, E.scS g.1 (B.s g ≫ ((E.rIso h hpt m).inv ▷ ρ) ≫ (α_ ρ (E.S m.1) ρ).hom ≫
      (ρ ◁ ((B.s m ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)) ≫ B.q g) =
      Yc B h hpt g m * Pc B h hpt k m := by
    intro m
    rw [expand_g h hpt m ((B.s m ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)]
    simp only [MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul, map_smul,
      smul_eq_mul]
    rw [mul_comm]
    rfl
  have hrho : ∀ a b, E.scS g.1 (B.s g ≫ (B.t b ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫
      (ρ ◁ ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)) ≫ B.q g) =
      ∑ c, Qc B h hpt k a c * Gc B g c b := by
    intro a b
    rw [expand_out B ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)]
    simp only [CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul]
    rfl
  conv_lhs => rw [expand_right B h hpt φ]
  simp only [MonoidalPreadditive.add_whiskerRight, CategoryTheory.sum_whiskerRight,
    MonoidalLinear.smul_whiskerRight, Preadditive.add_comp, Preadditive.sum_comp,
    Linear.smul_comp, Preadditive.comp_add, Preadditive.comp_sum, Linear.comp_smul, map_add,
    map_sum, map_smul, smul_eq_mul, hstruct, hgrp, hrho]

include h hpt in
/-- **The pentagon `(ρ, ρ, ρ, ρ) → g`, right tree through a group channel `k`**:
`∑_m Q_{m;ij} Y(g,m) P_{k;m} + ∑_{a,b} L_{ab;ij} ∑_c Q_{k;ac} G(g)_{cb} = 0`. -/
theorem pentagon_group_out_right_group (g k : {c : ι // c ≠ X}) (i j : J) :
    ∑ m, Qc B h hpt m i j * (Yc B h hpt g m * Pc B h hpt k m) +
      ∑ a, ∑ b, Lc B a b i j * ∑ c, Qc B h hpt k a c * Gc B g c b = 0 := by
  have key := congrArg (fun f => E.scS g.1 (B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ f ≫
    PsiGr B h hpt g k)) (MonoidalCategory.pentagon ρ ρ ρ ρ)
  have hbot : B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ ρ ρ ρ).hom ▷ ρ ≫
      (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiGr B h hpt g k =
      B.s g ≫ ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫
        (ρ ◁ (α_ ρ ρ ρ).hom) ≫ PsiGr B h hpt g k := by
    simp only [comp_whiskerRight, Category.assoc]
  have htop : E.scS g.1 (B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) ρ ρ).hom ≫
      (α_ ρ ρ (ρ ⊗ ρ)).hom) ≫ PsiGr B h hpt g k) = 0 := by
    have e : B.s g ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) ρ ρ).hom ≫
        (α_ ρ ρ (ρ ⊗ ρ)).hom) ≫ PsiGr B h hpt g k =
        (B.s g ≫ (B.t j ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫
          (α_ ρ ρ (ρ ⊗ ρ)).hom ≫ PsiGr B h hpt g k := by
      simp only [Category.assoc, associator_naturality_left_assoc]
    rw [e, expand_right_g B h hpt g (B.s g ≫ (B.t j ▷ ρ) ≫ (α_ ρ ρ ρ).hom)]
    have hs : ∀ b, (B.s g ≫ (ρ ◁ B.t b)) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫ (α_ ρ ρ (ρ ⊗ ρ)).hom ≫
        PsiGr B h hpt g k = 0 := by
      intro b
      rw [PsiGr, Category.assoc, whisker_exchange_assoc, associator_naturality_right_assoc]
      simp only [← MonoidalCategory.whiskerLeft_comp_assoc, B.tq,
        MonoidalPreadditive.whiskerLeft_zero, zero_comp, comp_zero]
    simp only [Preadditive.sum_comp, Linear.smul_comp, hs, smul_zero, Finset.sum_const_zero,
      map_zero]
  rw [hbot, htop, bottom_aux_gr B h hpt] at key
  simp only [Lc, Qc, Category.assoc] at key ⊢
  exact key

end SphericalRealization

/-- **The near-group system with the group-output block**: `NGDimSystem` together with the
`κ × κ` blocks `G(g) = F^{ρρρ}_g`, their inverses `G'(g)`, the group-output mixed scalars
`Y(g, h) = F^{ρhρ}_g`, and the pentagon `(ρ, ρ, ρ, ρ) → g`. -/
structure NGGroupOutSystem (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ) extends
    NGDimSystem G k κ where
  /-- `G(g)_{a i} = F^{ρρρ}_g`. -/
  Gm : G → G × Fin k → G × Fin k → ℂ
  /-- The inverse block. -/
  Gi : G → G × Fin k → G × Fin k → ℂ
  /-- `Y(g, h) = F^{ρhρ}_g`. -/
  Ym : G → G → ℂ
  G_Gi : ∀ g i i', ∑ a, Gm g a i * Gi g i' a = if i = i' then 1 else 0
  Gi_G : ∀ g a a', ∑ i, Gi g i a * Gm g a' i = if a = a' then 1 else 0
  /-- The pentagon `(ρ, ρ, ρ, ρ) → g`. -/
  pentagon_group_out : ∀ g i j u v,
    Gm g u j * Gm g v i =
      ∑ h, Qm h i j * Ym g h * Rm u v h + ∑ a, ∑ b, Lm a b i j * ∑ c, Lm u v a c * Gm g c b
  /-- The pentagon `(ρ, ρ, ρ, ρ) → g`, left tree through a group channel. -/
  pentagon_group_out_lg : ∀ g h' u v,
    ∑ h, Pm h h' * (Ym g h * Rm u v h) + ∑ a, ∑ b, Rm a b h' * ∑ c, Lm u v a c * Gm g c b = 0
  /-- The pentagon `(ρ, ρ, ρ, ρ) → g`, right tree through a group channel. -/
  pentagon_group_out_rg : ∀ g k i j,
    ∑ m, Qm m i j * (Ym g m * Pm k m) + ∑ a, ∑ b, Lm a b i j * ∑ c, Qm k a c * Gm g c b = 0

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

include h hpt in
/-- **Every spherical realization of a near-group ring with irrational `d` and `κ = N k` yields a
solution of `NGGroupOutSystem K k κ`.** -/
theorem groupOutSystem_nonempty (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * k) :
    Nonempty (NGGroupOutSystem {c : ι // c ≠ X} k (R.N X X X)) := by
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
    P_rigid := Pc_one_mul_Pic_one B h hpt
    Gm := Gc B
    Gi := Gic B
    Ym := Yc B h hpt
    G_Gi := Gc_Gic B h hpt
    Gi_G := Gic_Gc B h hpt
    pentagon_group_out := pentagon_group_out B h hpt
    pentagon_group_out_lg := pentagon_group_out_left_group B h hpt
    pentagon_group_out_rg := pentagon_group_out_right_group B h hpt }⟩

end SphericalRealization

end AutoTQFT
