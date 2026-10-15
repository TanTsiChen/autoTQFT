import NearGroupMixed

/-!
# The mixed pentagons `(ρ, g, ρ, ρ)` and `(ρ, ρ, g, ρ)`

Pointed route, item B.1.  With the mixed matrices `U(g) = F^{ρgρ}_ρ` (`Uc`),
`V(g) = F^{gρρ}_ρ` (`Vc`) and `W(g) = F^{ρρg}_ρ` (`Wc`) of `NearGroupPentagon.lean` and
`NearGroupMixed.lean`:

**Theorem** (`mixed_pentagon_rgrr`).  The pentagon on `(ρ, g, ρ, ρ)` with all intermediate
channels `ρ` reads
`∑_{v'} L_{uv';ij} U(g)_{vv'} = ∑_{a,m} U(g)_{ai} V(g)_{um} L_{mv;aj}`.

**Theorem** (`mixed_pentagon_rrgr`).  The pentagon on `(ρ, ρ, g, ρ)` with all intermediate
channels `ρ` reads
`∑_l U(g)_{lj} L_{uv;il} = ∑_{a,m} W(g)_{ai} U(g)_{um} L_{mv;aj}`.

In both pentagons no group channel occurs: the only intermediate objects are `ρ ⊗ ρ`-trees and
`g ⊗ ρ ≅ ρ ≅ ρ ⊗ g`.  Together with `mixed_pentagon_rrrg` and `mixed_pentagon_grrr` these are all
four pentagons with one group input, three `ρ` inputs and output `ρ` (with intermediate channels
`ρ`).  `pentagon_left_group` is the component of the four-`ρ` pentagon whose left tree passes
through a group channel.  `NGMixedSystem2` adds them to `NGMixedSystem`, and `mixedSystem2_nonempty` shows that every
spherical realization with irrational `d` and `κ = N k` yields a solution.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (B : NGBasis E X J) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- Expansion of `t_i ≫ (r_g⁻¹ ▷ ρ) ≫ α` through `U(g)`. -/
theorem U_expand (g : {c : ι // c ≠ X}) (i : J) :
    B.t i ≫ ((E.rIso h hpt g).inv ▷ ρ) ≫ (α_ ρ (E.S g.1) ρ).hom =
      ∑ a, Uc B h hpt g a i • (B.t a ≫ (ρ ◁ (E.lIso h hpt g).inv)) := by
  have e := expand_in B (B.t i ≫ ((E.rIso h hpt g).inv ▷ ρ) ≫ (α_ ρ (E.S g.1) ρ).hom ≫
    (ρ ◁ (E.lIso h hpt g).hom))
  have e2 := congrArg (· ≫ (ρ ◁ (E.lIso h hpt g).inv)) e
  simp only [Category.assoc, ← MonoidalCategory.whiskerLeft_comp, Iso.hom_inv_id,
    MonoidalCategory.whiskerLeft_id, Category.comp_id, Preadditive.sum_comp,
    Linear.smul_comp] at e2
  rw [e2]
  rfl

/-- Expansion of `r_g⁻¹ ≫ (t_i ▷ g) ≫ α` through `W(g)`. -/
theorem W_expand_inv (g : {c : ι // c ≠ X}) (i : J) :
    (E.rIso h hpt g).inv ≫ (B.t i ▷ E.S g.1) ≫ (α_ ρ ρ (E.S g.1)).hom =
      ∑ a, Wc B h hpt g a i • (B.t a ≫ (ρ ◁ (E.rIso h hpt g).inv)) := by
  have e2 := congrArg (· ≫ (ρ ◁ (E.rIso h hpt g).inv)) (W_expand B h hpt g i)
  simp only [Category.assoc, ← MonoidalCategory.whiskerLeft_comp, Iso.hom_inv_id,
    MonoidalCategory.whiskerLeft_id, Category.comp_id, Preadditive.sum_comp,
    Linear.smul_comp] at e2
  exact e2

/-- **The mixed pentagon `(ρ, g, ρ, ρ)`** with all intermediate channels `ρ`:
`∑_{v'} L_{uv';ij} U(g)_{vv'} = ∑_{a,m} U(g)_{ai} V(g)_{um} L_{mv;aj}`. -/
theorem mixed_pentagon_rgrr (g : {c : ι // c ≠ X}) (i j u v : J) :
    ∑ v', Lc B u v' i j * Uc B h hpt g v v' =
      ∑ a, ∑ m, Uc B h hpt g a i * Vc B h hpt g u m * Lc B m v a j := by
  set G := E.S g.1
  set rg := E.rIso h hpt g
  set lg := E.lIso h hpt g
  have key := congrArg (fun f => E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ ((rg.inv ▷ ρ) ▷ ρ) ≫ f ≫
    (ρ ◁ G ◁ B.p u) ≫ (ρ ◁ lg.hom) ≫ B.p v)) (MonoidalCategory.pentagon ρ G ρ ρ)
  have htop : B.t j ≫ (B.t i ▷ ρ) ≫ ((rg.inv ▷ ρ) ▷ ρ) ≫ ((α_ (ρ ⊗ G) ρ ρ).hom ≫
      (α_ ρ G (ρ ⊗ ρ)).hom) ≫ (ρ ◁ G ◁ B.p u) ≫ (ρ ◁ lg.hom) ≫ B.p v =
      (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u)) ≫ (rg.inv ▷ ρ) ≫
        (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p v := by
    simp only [Category.assoc]
    rw [associator_naturality_left_assoc, ← associator_naturality_right_assoc,
      ← whisker_exchange_assoc]
  have hbot : B.t j ≫ (B.t i ▷ ρ) ≫ ((rg.inv ▷ ρ) ▷ ρ) ≫ ((α_ ρ G ρ).hom ▷ ρ ≫
      (α_ ρ (G ⊗ ρ) ρ).hom ≫ ρ ◁ (α_ G ρ ρ).hom) ≫ (ρ ◁ G ◁ B.p u) ≫ (ρ ◁ lg.hom) ≫ B.p v =
      B.t j ≫ ((B.t i ≫ (rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom) ▷ ρ) ≫ (α_ ρ (G ⊗ ρ) ρ).hom ≫
        (ρ ◁ ((α_ G ρ ρ).hom ≫ (G ◁ B.p u) ≫ lg.hom)) ≫ B.p v := by
    simp only [comp_whiskerRight, Category.assoc, MonoidalCategory.whiskerLeft_comp]
  rw [htop, hbot] at key
  have hT : E.scS X ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u)) ≫ (rg.inv ▷ ρ) ≫
      (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p v) = ∑ v', Lc B u v' i j * Uc B h hpt g v v' := by
    rw [expand_in B (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u))]
    simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, smul_eq_mul]
    exact Finset.sum_congr rfl fun v' _ => by simp only [Lc, Uc, Category.assoc]; rfl
  have hB : E.scS X (B.t j ≫ ((B.t i ≫ (rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom) ▷ ρ) ≫
      (α_ ρ (G ⊗ ρ) ρ).hom ≫ (ρ ◁ ((α_ G ρ ρ).hom ≫ (G ◁ B.p u) ≫ lg.hom)) ≫ B.p v) =
      ∑ a, ∑ m, Uc B h hpt g a i * Vc B h hpt g u m * Lc B m v a j := by
    rw [U_expand B h hpt g i]
    simp only [CategoryTheory.sum_whiskerRight, MonoidalLinear.smul_whiskerRight,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    have e1 : B.t j ≫ ((B.t a ≫ (ρ ◁ lg.inv)) ▷ ρ) ≫ (α_ ρ (G ⊗ ρ) ρ).hom ≫
        (ρ ◁ ((α_ G ρ ρ).hom ≫ (G ◁ B.p u) ≫ lg.hom)) ≫ B.p v =
        B.t j ≫ (B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫
          (ρ ◁ ((lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom ≫ (G ◁ B.p u) ≫ lg.hom)) ≫ B.p v := by
      rw [comp_whiskerRight, Category.assoc, associator_naturality_middle_assoc,
        ← MonoidalCategory.whiskerLeft_comp_assoc]
    rw [e1, expand_out B ((lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom ≫ (G ◁ B.p u) ≫ lg.hom)]
    simp only [CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun m _ => ?_
    simp only [Lc, Vc]
    ring
  rw [hT, hB] at key
  exact key.symm

/-- **The mixed pentagon `(ρ, ρ, g, ρ)`** with all intermediate channels `ρ`:
`∑_l U(g)_{lj} L_{uv;il} = ∑_{a,m} W(g)_{ai} U(g)_{um} L_{mv;aj}`. -/
theorem mixed_pentagon_rrgr (g : {c : ι // c ≠ X}) (i j u v : J) :
    ∑ l, Uc B h hpt g l j * Lc B u v i l =
      ∑ a, ∑ m, Wc B h hpt g a i * Uc B h hpt g u m * Lc B m v a j := by
  set G := E.S g.1
  set rg := E.rIso h hpt g
  set lg := E.lIso h hpt g
  have key := congrArg (fun f => E.scS X (B.t j ≫ ((rg.inv ≫ (B.t i ▷ G)) ▷ ρ) ≫ f ≫
    (ρ ◁ ρ ◁ lg.hom) ≫ (ρ ◁ B.p u) ≫ B.p v)) (MonoidalCategory.pentagon ρ ρ G ρ)
  have htop : B.t j ≫ ((rg.inv ≫ (B.t i ▷ G)) ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) G ρ).hom ≫
      (α_ ρ ρ (G ⊗ ρ)).hom) ≫ (ρ ◁ ρ ◁ lg.hom) ≫ (ρ ◁ B.p u) ≫ B.p v =
      (B.t j ≫ (rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom)) ≫ (B.t i ▷ ρ) ≫
        (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v := by
    simp only [comp_whiskerRight, Category.assoc]
    rw [associator_naturality_left_assoc, ← associator_naturality_right_assoc,
      ← whisker_exchange_assoc]
  have hbot : B.t j ≫ ((rg.inv ≫ (B.t i ▷ G)) ▷ ρ) ≫ ((α_ ρ ρ G).hom ▷ ρ ≫
      (α_ ρ (ρ ⊗ G) ρ).hom ≫ ρ ◁ (α_ ρ G ρ).hom) ≫ (ρ ◁ ρ ◁ lg.hom) ≫ (ρ ◁ B.p u) ≫ B.p v =
      B.t j ≫ ((rg.inv ≫ (B.t i ▷ G) ≫ (α_ ρ ρ G).hom) ▷ ρ) ≫ (α_ ρ (ρ ⊗ G) ρ).hom ≫
        (ρ ◁ ((α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p u)) ≫ B.p v := by
    simp only [comp_whiskerRight, Category.assoc, MonoidalCategory.whiskerLeft_comp]
  rw [htop, hbot] at key
  have hT : E.scS X ((B.t j ≫ (rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom)) ≫ (B.t i ▷ ρ) ≫
      (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v) = ∑ l, Uc B h hpt g l j * Lc B u v i l := by
    rw [expand_in B (B.t j ≫ (rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom))]
    simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, smul_eq_mul]
    exact Finset.sum_congr rfl fun l _ => by simp only [Lc, Uc, Category.assoc]; rfl
  have hB : E.scS X (B.t j ≫ ((rg.inv ≫ (B.t i ▷ G) ≫ (α_ ρ ρ G).hom) ▷ ρ) ≫
      (α_ ρ (ρ ⊗ G) ρ).hom ≫ (ρ ◁ ((α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p u)) ≫ B.p v) =
      ∑ a, ∑ m, Wc B h hpt g a i * Uc B h hpt g u m * Lc B m v a j := by
    rw [W_expand_inv B h hpt g i]
    simp only [CategoryTheory.sum_whiskerRight, MonoidalLinear.smul_whiskerRight,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    have e1 : B.t j ≫ ((B.t a ≫ (ρ ◁ rg.inv)) ▷ ρ) ≫ (α_ ρ (ρ ⊗ G) ρ).hom ≫
        (ρ ◁ ((α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p u)) ≫ B.p v =
        B.t j ≫ (B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫
          (ρ ◁ ((rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p u)) ≫ B.p v := by
      rw [comp_whiskerRight, Category.assoc, associator_naturality_middle_assoc,
        ← MonoidalCategory.whiskerLeft_comp_assoc]
    rw [e1, expand_out B ((rg.inv ▷ ρ) ≫ (α_ ρ G ρ).hom ≫ (ρ ◁ lg.hom) ≫ B.p u)]
    simp only [CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun m _ => ?_
    simp only [Lc, Uc]
    ring
  rw [hT, hB] at key
  exact key.symm

/-- **A group-channel component of the four-`ρ` pentagon.**  Left four-fold tree through the group
channel `g` (`ρ → g ⊗ ρ → (ρ ⊗ ρ) ⊗ ρ`, then `t_l`), right four-fold tree all `ρ`:
`∑_k P_{k;g} R_{uv;k} U(k)_{wl} + ∑_{a,b,c} R_{ab;g} L_{cw;bl} L_{uv;ac} = V(g)_{ul} R_{vw;g}`.
It is the analogue of `all_rho_pentagon` with the left tree `(i, j)` replaced by the group tree
`g` (`L_{ab;ij} ↦ R_{ab;g}`, `Q_{k;ij} ↦ P_{k;g}`). -/
theorem pentagon_left_group (g : {c : ι // c ≠ X}) (l u v w : J) :
    ∑ k, Pc B h hpt k g * Rc B h hpt u v k * Uc B h hpt k w l +
        ∑ a, ∑ b, ∑ c, Rc B h hpt a b g * Lc B c w b l * Lc B u v a c =
      Vc B h hpt g u l * Rc B h hpt v w g := by
  set G := E.S g.1
  set lg := E.lIso h hpt g
  have key := congrArg (fun f => E.scS X (B.t l ≫ ((lg.inv ≫ (B.s g ▷ ρ)) ▷ ρ) ≫ f ≫
    Psi B u v w)) (MonoidalCategory.pentagon ρ ρ ρ ρ)
  have hbot : B.t l ≫ ((lg.inv ≫ (B.s g ▷ ρ)) ▷ ρ) ≫ ((α_ ρ ρ ρ).hom ▷ ρ ≫
      (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ ρ ◁ (α_ ρ ρ ρ).hom) ≫ Psi B u v w =
      B.t l ≫ ((lg.inv ≫ (B.s g ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫
        (ρ ◁ (α_ ρ ρ ρ).hom) ≫ Psi B u v w := by
    simp only [comp_whiskerRight, Category.assoc]
  have htop : B.t l ≫ ((lg.inv ≫ (B.s g ▷ ρ)) ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) ρ ρ).hom ≫
      (α_ ρ ρ (ρ ⊗ ρ)).hom) ≫ Psi B u v w =
      (B.t l ≫ (lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom ≫ (G ◁ B.p u)) ≫ (B.s g ▷ ρ) ≫
        (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p v) ≫ B.p w := by
    simp only [Psi, comp_whiskerRight, Category.assoc]
    rw [associator_naturality_left_assoc, ← associator_naturality_right_assoc,
      ← whisker_exchange_assoc]
  have hT : E.scS X ((B.t l ≫ (lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom ≫ (G ◁ B.p u)) ≫ (B.s g ▷ ρ) ≫
      (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p v) ≫ B.p w) = Vc B h hpt g u l * Rc B h hpt v w g := by
    have e : B.t l ≫ (lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom ≫ (G ◁ B.p u) =
        Vc B h hpt g u l • lg.inv := by
      rw [show Vc B h hpt g u l • lg.inv = (Vc B h hpt g u l • 𝟙 ρ) ≫ lg.inv by simp, Vc,
        E.scS_smul_id X]
      simp [lg, G]
    rw [e, Linear.smul_comp, map_smul, smul_eq_mul]
    rfl
  rw [hbot, htop, bottom_aux B h hpt, hT] at key
  simp only [Lc, Pc, Uc, Rc, Category.assoc] at key ⊢
  rw [← key]
  congr 1
  · refine Finset.sum_congr rfl fun k _ => ?_
    ring
  · simp only [Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
      Finset.sum_congr rfl fun c _ => ?_
    ring

end SphericalRealization

/-- **The mixed system with all four one-group-input pentagons**: `NGMixedSystem` together with
the pentagons `(ρ, g, ρ, ρ)` and `(ρ, ρ, g, ρ)`, and the group-channel component
`pentagon_left_group` of the four-`ρ` pentagon. -/
structure NGMixedSystem2 (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ) extends
    NGMixedSystem G k κ where
  /-- The mixed pentagon `(ρ, g, ρ, ρ)`. -/
  mixed_rgrr : ∀ g i j u v,
    ∑ v', Lm u v' i j * U g v v' = ∑ a, ∑ m, U g a i * V g u m * Lm m v a j
  /-- The mixed pentagon `(ρ, ρ, g, ρ)`. -/
  mixed_rrgr : ∀ g i j u v,
    ∑ l, U g l j * Lm u v i l = ∑ a, ∑ m, W g a i * U g u m * Lm m v a j
  /-- The group-channel component of the four-`ρ` pentagon (left tree through `g`). -/
  pentagon_left_group : ∀ g l u v w,
    ∑ k, Pm k g * Rm u v k * U k w l + ∑ a, ∑ b, ∑ c, Rm a b g * Lm c w b l * Lm u v a c =
      V g u l * Rm v w g

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

include h hpt in
/-- **Every spherical realization of a near-group ring with irrational `d` and `κ = N k` yields a
solution of `NGMixedSystem2 K k κ`.** -/
theorem mixedSystem2_nonempty (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * k) :
    Nonempty (NGMixedSystem2 {c : ι // c ≠ X} k (R.N X X X)) := by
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
    pentagon_left_group := pentagon_left_group B h hpt }⟩

end SphericalRealization

end AutoTQFT
