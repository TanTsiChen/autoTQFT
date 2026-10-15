import NearGroupHeisenberg

/-!
# A mixed pentagon: `(ρ, ρ, ρ, g)` — equivariance of the block `L` under `W(g)`

Let `W(g) = F^{ρρg}_ρ` be the mixed matrix of `t ↦ u_g⁻¹ ≫ ... `, i.e. the matrix of
`t ↦ r_g⁻¹ ≫ (t ▷ g) ≫ α ≫ (ρ ◁ r_g)` on `T = Hom(ρ, ρ ⊗ ρ)` (`Wc`; ROUTE_codex2 eq. (15)).

**Theorem** (`mixed_pentagon_rrrg`). For every spherical realization of a near-group ring and
every fusion basis, the pentagon on `(ρ, ρ, ρ, g)` with all intermediate channels `ρ` reads
`∑_m L_{uv;im} W(g)_{mj} = ∑_{a,b} W(g)_{ua} W(g)_{vb} L_{ab;ij}`,
i.e. `L ∘ (1 ⊗ W(g)) = (W(g) ⊗ W(g)) ∘ L` (in the index conventions of `Lc`). The group channels
drop out because `Hom(g' ⊗ g, ρ) = 0`.

**Theorem** (`mixed_pentagon_grrr`). With `V(g) = F^{gρρ}_ρ` (`Vc`), the pentagon on
`(g, ρ, ρ, ρ)` reads `∑_{v'} L_{uv';ij} V(g)_{vv'} = ∑_{a,m} V(g)_{ai} V(g)_{mj} L_{uv;am}`;
the group channels drop out because `Hom(ρ, g ⊗ h) = 0`. Both `W(g)` and `V(g)` are
non-degenerate (`Wc_nondeg`, `Vc_nondeg`).

`NGMixedSystem` adds `W`, `V` and these equations to the compressed Heisenberg system, and
`mixedSystem_nonempty` shows that every realization yields a solution.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (B : NGBasis E X J) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- The mixed matrix `W(g)_{a'a} = F^{ρρg}_ρ`. -/
def Wc (g : {c : ι // c ≠ X}) (a' a : J) : ℂ :=
  E.scS X ((E.rIso h hpt g).inv ≫ (B.t a ▷ E.S g.1) ≫ (α_ ρ ρ (E.S g.1)).hom ≫
    (ρ ◁ (E.rIso h hpt g).hom) ≫ B.p a')

theorem W_expand (g : {c : ι // c ≠ X}) (a : J) :
    (E.rIso h hpt g).inv ≫ (B.t a ▷ E.S g.1) ≫ (α_ ρ ρ (E.S g.1)).hom ≫
      (ρ ◁ (E.rIso h hpt g).hom) = ∑ a', Wc B h hpt g a' a • B.t a' := by
  conv_lhs => rw [expand_in B ((E.rIso h hpt g).inv ≫ (B.t a ▷ E.S g.1) ≫
    (α_ ρ ρ (E.S g.1)).hom ≫ (ρ ◁ (E.rIso h hpt g).hom))]
  simp only [Wc, Category.assoc]

theorem W_expand' (g : {c : ι // c ≠ X}) (a : J) :
    (B.t a ▷ E.S g.1) ≫ (α_ ρ ρ (E.S g.1)).hom ≫ (ρ ◁ (E.rIso h hpt g).hom) =
      (E.rIso h hpt g).hom ≫ ∑ a', Wc B h hpt g a' a • B.t a' := by
  rw [← W_expand, Iso.hom_inv_id_assoc]

theorem sum_t_p (c : J → ℂ) (u : J) : (∑ a', c a' • B.t a') ≫ B.p u = c u • 𝟙 ρ := by
  simp only [Preadditive.sum_comp, Linear.smul_comp, B.tp]
  rw [Finset.sum_eq_single u (fun a _ ha => by simp [ha]) (by simp)]
  simp

include h hpt in
/-- `Hom(g' ⊗ g, ρ) = 0`. -/
theorem hom_tensor_K_to_rho (g' g : {c : ι // c ≠ X}) (f : E.S g'.1 ⊗ E.S g.1 ⟶ ρ) : f = 0 := by
  have hz : (E.pIso h hpt g' g).inv ≫ f = 0 := E.hom_S_eq_zero (E.mu h hpt g' g).2 _
  rw [← Category.id_comp f, ← (E.pIso h hpt g' g).hom_inv_id, Category.assoc, hz, comp_zero]

include h hpt in
/-- Whiskering by an element of `K` is faithful: `t ▷ g = 0 ⇒ t = 0`. -/
theorem whiskerRight_K_injective {Y Z : E.C} (g : {c : ι // c ≠ X}) (t : Y ⟶ Z)
    (ht : t ▷ E.S g.1 = 0) : t = 0 := by
  obtain ⟨g', hg'⟩ := exists_mu_inv h hpt g
  have ψ : E.S g.1 ⊗ E.S g'.1 ≅ 𝟙_ E.C := by
    have p := E.pIso h hpt g g'
    rw [hg'] at p
    exact p ≪≫ (phiU E h)
  have h1 : t ▷ (E.S g.1 ⊗ E.S g'.1) = 0 := by
    rw [MonoidalCategory.whiskerRight_tensor, ht]
    simp
  have h2 : t ▷ 𝟙_ E.C = 0 := by
    have e := whisker_exchange t ψ.hom
    rw [h1, zero_comp] at e
    rw [← cancel_epi (Y ◁ ψ.hom), e, comp_zero]
  rw [MonoidalCategory.whiskerRight_id] at h2
  have : t = (ρ_ Y).inv ≫ ((ρ_ Y).hom ≫ t ≫ (ρ_ Z).inv) ≫ (ρ_ Z).hom := by simp
  rw [this, h2]
  simp

/-- **`W(g)` is non-degenerate**: `W(g) x = 0 ⇒ x = 0`. -/
theorem Wc_nondeg (g : {c : ι // c ≠ X}) (x : J → ℂ)
    (hx : ∀ a', ∑ a, Wc B h hpt g a' a * x a = 0) : x = 0 := by
  set t : ρ ⟶ ρ ⊗ ρ := ∑ a, x a • B.t a
  have hΦ : (E.rIso h hpt g).inv ≫ (t ▷ E.S g.1) ≫ (α_ ρ ρ (E.S g.1)).hom ≫
      (ρ ◁ (E.rIso h hpt g).hom) = 0 := by
    have : (E.rIso h hpt g).inv ≫ (t ▷ E.S g.1) ≫ (α_ ρ ρ (E.S g.1)).hom ≫
        (ρ ◁ (E.rIso h hpt g).hom) = ∑ a', (∑ a, Wc B h hpt g a' a * x a) • B.t a' := by
      simp only [t, CategoryTheory.sum_whiskerRight, MonoidalLinear.smul_whiskerRight,
        Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul,
        W_expand, Finset.smul_sum, smul_smul, Finset.sum_smul]
      rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun _ _ => Finset.sum_congr rfl fun _ _ => by rw [mul_comm]
    rw [this]
    simp [hx]
  have ht : t ▷ E.S g.1 = 0 := by
    have := hΦ
    rw [← cancel_epi (E.rIso h hpt g).inv, comp_zero]
    rw [← cancel_mono ((α_ ρ ρ (E.S g.1)).hom ≫ (ρ ◁ (E.rIso h hpt g).hom))]
    simpa [Category.assoc] using this
  have ht0 := whiskerRight_K_injective h hpt g t ht
  funext w
  have := congrArg (fun f => E.scS X (f ≫ B.p w)) ht0
  simp only [t, Preadditive.sum_comp, Linear.smul_comp, B.tp, map_sum, map_smul, smul_eq_mul,
    zero_comp, map_zero] at this
  rw [Finset.sum_eq_single w (fun v _ hv => by simp [hv]) (by simp)] at this
  simpa [scS_one] using this

/-- **The mixed pentagon `(ρ, ρ, ρ, g)`** with all intermediate channels `ρ`:
`∑_m L_{uv;im} W(g)_{mj} = ∑_{a,b} W(g)_{ua} W(g)_{vb} L_{ab;ij}`. -/
theorem mixed_pentagon_rrrg (g : {c : ι // c ≠ X}) (i j u v : J) :
    ∑ m, Lc B u v i m * Wc B h hpt g m j =
      ∑ a, ∑ b, Wc B h hpt g u a * Wc B h hpt g v b * Lc B a b i j := by
  set G := E.S g.1
  set rg := E.rIso h hpt g
  have key := congrArg (fun f => E.scS X (rg.inv ≫ (B.t j ▷ G) ≫ ((B.t i ▷ ρ) ▷ G) ≫ f ≫
    (ρ ◁ ρ ◁ rg.hom) ≫ (ρ ◁ B.p u) ≫ B.p v)) (MonoidalCategory.pentagon ρ ρ ρ G)
  -- the top path
  have htop : rg.inv ≫ (B.t j ▷ G) ≫ ((B.t i ▷ ρ) ▷ G) ≫ ((α_ (ρ ⊗ ρ) ρ G).hom ≫
      (α_ ρ ρ (ρ ⊗ G)).hom) ≫ (ρ ◁ ρ ◁ rg.hom) ≫ (ρ ◁ B.p u) ≫ B.p v =
      (rg.inv ≫ (B.t j ▷ G) ≫ (α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom)) ≫ (B.t i ▷ ρ) ≫
        (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v := by
    simp only [Category.assoc]
    rw [associator_naturality_left_assoc, ← associator_naturality_right_assoc,
      ← whisker_exchange_assoc]
  -- the bottom path
  have hbot : rg.inv ≫ (B.t j ▷ G) ≫ ((B.t i ▷ ρ) ▷ G) ≫ ((α_ ρ ρ ρ).hom ▷ G ≫
      (α_ ρ (ρ ⊗ ρ) G).hom ≫ ρ ◁ (α_ ρ ρ G).hom) ≫ (ρ ◁ ρ ◁ rg.hom) ≫ (ρ ◁ B.p u) ≫ B.p v =
      rg.inv ≫ ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ▷ G) ≫ (α_ ρ (ρ ⊗ ρ) G).hom ≫
        (ρ ◁ ((α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom) ≫ B.p u)) ≫ B.p v := by
    simp only [comp_whiskerRight, Category.assoc, MonoidalCategory.whiskerLeft_comp]
  rw [htop, hbot] at key
  -- evaluate the top path
  have hT : E.scS X ((rg.inv ≫ (B.t j ▷ G) ≫ (α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom)) ≫ (B.t i ▷ ρ) ≫
      (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v) = ∑ m, Lc B u v i m * Wc B h hpt g m j := by
    rw [W_expand B h hpt g j]
    simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, smul_eq_mul]
    exact Finset.sum_congr rfl fun m _ => by rw [mul_comm]; rfl
  -- evaluate the bottom path
  have hB : E.scS X (rg.inv ≫ ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ▷ G) ≫
      (α_ ρ (ρ ⊗ ρ) G).hom ≫ (ρ ◁ ((α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom) ≫ B.p u)) ≫ B.p v) =
      ∑ a, ∑ b, Wc B h hpt g u a * Wc B h hpt g v b * Lc B a b i j := by
    rw [expand_right B h hpt (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom)]
    simp only [MonoidalPreadditive.add_whiskerRight, CategoryTheory.sum_whiskerRight,
      MonoidalLinear.smul_whiskerRight, Preadditive.add_comp, Preadditive.comp_add,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_add,
      map_sum, map_smul, smul_eq_mul]
    -- group channels vanish
    have hgrp : ∀ g' : {c : ι // c ≠ X},
        rg.inv ≫ (((E.rIso h hpt g').inv ≫ (ρ ◁ B.s g')) ▷ G) ≫ (α_ ρ (ρ ⊗ ρ) G).hom ≫
          (ρ ◁ ((α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom) ≫ B.p u)) ≫ B.p v = 0 := by
      intro g'
      have hz := hom_tensor_K_to_rho h hpt g' g
        ((B.s g' ▷ G) ≫ (α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom) ≫ B.p u)
      rw [comp_whiskerRight, Category.assoc, associator_naturality_middle_assoc,
        ← MonoidalCategory.whiskerLeft_comp_assoc]
      rw [hz]
      simp
    simp only [hgrp, map_zero, mul_zero, Finset.sum_const_zero, zero_add]
    -- channel ρ
    have hrho : ∀ a b : J,
        rg.inv ≫ ((B.t b ≫ (ρ ◁ B.t a)) ▷ G) ≫ (α_ ρ (ρ ⊗ ρ) G).hom ≫
          (ρ ◁ ((α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom) ≫ B.p u)) ≫ B.p v =
        (∑ b', Wc B h hpt g b' b • B.t b') ≫
          (ρ ◁ ((∑ a', Wc B h hpt g a' a • B.t a') ≫ B.p u)) ≫ B.p v := by
      intro a b
      rw [comp_whiskerRight, Category.assoc, associator_naturality_middle_assoc,
        ← MonoidalCategory.whiskerLeft_comp_assoc]
      have e1 : B.t a ▷ G ≫ (α_ ρ ρ G).hom ≫ (ρ ◁ rg.hom) ≫ B.p u =
          rg.hom ≫ (∑ a', Wc B h hpt g a' a • B.t a') ≫ B.p u := by
        rw [← Category.assoc, ← Category.assoc, Category.assoc (B.t a ▷ G),
          W_expand' B h hpt g a, Category.assoc]
      rw [e1, MonoidalCategory.whiskerLeft_comp_assoc, ← Category.assoc, ← Category.assoc,
        ← Category.assoc]
      congr 1
      rw [← W_expand B h hpt g b]
      simp only [Category.assoc]
      rfl
    simp only [hrho, sum_t_p, MonoidalLinear.whiskerLeft_smul, MonoidalCategory.whiskerLeft_id,
      Linear.smul_comp, Linear.comp_smul, Category.id_comp, map_smul, smul_eq_mul, scS_one]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    simp only [Lc, Category.assoc]
    ring
  rw [hT, hB] at key
  exact key.symm

/-! ### The mixed pentagon `(g, ρ, ρ, ρ)`: equivariance of `L` under `V(g)` -/

/-- The mixed matrix `V(g)_{ai} = F^{gρρ}_ρ`: the matrix of
`t ↦ ℓ_g ∘ (g ◁ -)⁻¹ (t ≫ (ℓ_g⁻¹ ▷ ρ) ≫ α)` on `T`. -/
def Vc (g : {c : ι // c ≠ X}) (a i : J) : ℂ :=
  E.scS X (B.t i ≫ ((E.lIso h hpt g).inv ▷ ρ) ≫ (α_ (E.S g.1) ρ ρ).hom ≫
    (E.S g.1 ◁ B.p a) ≫ (E.lIso h hpt g).hom)

include h hpt in
/-- `Hom(ρ, g ⊗ h) = 0`. -/
theorem hom_rho_to_tensor_K (g g' : {c : ι // c ≠ X}) (f : ρ ⟶ E.S g.1 ⊗ E.S g'.1) : f = 0 := by
  have hz : f ≫ (E.pIso h hpt g g').hom = 0 := E.hom_S_eq_zero (Ne.symm (E.mu h hpt g g').2) _
  rw [← Category.comp_id f, ← (E.pIso h hpt g g').hom_inv_id, ← Category.assoc, hz, zero_comp]

/-- Expansion of a map `ρ ⟶ g ⊗ (ρ ⊗ ρ)`. -/
theorem expand_g_left (g : {c : ι // c ≠ X}) (φ : ρ ⟶ E.S g.1 ⊗ (ρ ⊗ ρ)) :
    φ = ∑ a, E.scS X (φ ≫ (E.S g.1 ◁ B.p a) ≫ (E.lIso h hpt g).hom) •
      ((E.lIso h hpt g).inv ≫ (E.S g.1 ◁ B.t a)) := by
  conv_lhs => rw [← Category.comp_id φ, ← MonoidalCategory.whiskerLeft_id, ← B.total]
  rw [MonoidalPreadditive.whiskerLeft_add, CategoryTheory.whiskerLeft_sum,
    CategoryTheory.whiskerLeft_sum, Preadditive.comp_add, Preadditive.comp_sum,
    Preadditive.comp_sum, Finset.sum_eq_zero (fun g' _ => by
      rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc,
        hom_rho_to_tensor_K h hpt g g' (φ ≫ E.S g.1 ◁ B.q g'), zero_comp]), zero_add]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc]
  conv_lhs => rw [← Category.comp_id (φ ≫ E.S g.1 ◁ B.p a), ← (E.lIso h hpt g).hom_inv_id,
    ← Category.assoc, scS_smul_id' (E := E) (X := X) ((φ ≫ E.S g.1 ◁ B.p a) ≫
      (E.lIso h hpt g).hom)]
  simp only [Linear.smul_comp, Category.id_comp, Category.assoc]

theorem V_expand (g : {c : ι // c ≠ X}) (i : J) :
    B.t i ≫ ((E.lIso h hpt g).inv ▷ ρ) ≫ (α_ (E.S g.1) ρ ρ).hom =
      ∑ a, Vc B h hpt g a i • ((E.lIso h hpt g).inv ≫ (E.S g.1 ◁ B.t a)) := by
  conv_lhs => rw [expand_g_left B h hpt g (B.t i ≫ ((E.lIso h hpt g).inv ▷ ρ) ≫
    (α_ (E.S g.1) ρ ρ).hom)]
  simp only [Vc, Category.assoc]

/-- **The mixed pentagon `(g, ρ, ρ, ρ)`** with all intermediate channels `ρ`:
`∑_{v'} L_{uv';ij} V(g)_{vv'} = ∑_{a,m} V(g)_{ai} V(g)_{mj} L_{uv;am}`. -/
theorem mixed_pentagon_grrr (g : {c : ι // c ≠ X}) (i j u v : J) :
    ∑ v', Lc B u v' i j * Vc B h hpt g v v' =
      ∑ a, ∑ m, Vc B h hpt g a i * Vc B h hpt g m j * Lc B u v a m := by
  set G := E.S g.1
  set lg := E.lIso h hpt g
  have key := congrArg (fun f => E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ ((lg.inv ▷ ρ) ▷ ρ) ≫ f ≫
    (G ◁ ρ ◁ B.p u) ≫ (G ◁ B.p v) ≫ lg.hom)) (MonoidalCategory.pentagon G ρ ρ ρ)
  have htop : B.t j ≫ (B.t i ▷ ρ) ≫ ((lg.inv ▷ ρ) ▷ ρ) ≫ ((α_ (G ⊗ ρ) ρ ρ).hom ≫
      (α_ G ρ (ρ ⊗ ρ)).hom) ≫ (G ◁ ρ ◁ B.p u) ≫ (G ◁ B.p v) ≫ lg.hom =
      (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u)) ≫ (lg.inv ▷ ρ) ≫
        (α_ G ρ ρ).hom ≫ (G ◁ B.p v) ≫ lg.hom := by
    simp only [Category.assoc]
    rw [associator_naturality_left_assoc, ← associator_naturality_right_assoc,
      whisker_exchange_assoc]
  have hbot : B.t j ≫ (B.t i ▷ ρ) ≫ ((lg.inv ▷ ρ) ▷ ρ) ≫ ((α_ G ρ ρ).hom ▷ ρ ≫
      (α_ G (ρ ⊗ ρ) ρ).hom ≫ G ◁ (α_ ρ ρ ρ).hom) ≫ (G ◁ ρ ◁ B.p u) ≫ (G ◁ B.p v) ≫ lg.hom =
      B.t j ≫ ((B.t i ≫ (lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom) ▷ ρ) ≫ (α_ G (ρ ⊗ ρ) ρ).hom ≫
        (G ◁ ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ lg.hom := by
    simp only [comp_whiskerRight, Category.assoc, MonoidalCategory.whiskerLeft_comp]
  rw [htop, hbot] at key
  have hT : E.scS X ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u)) ≫ (lg.inv ▷ ρ) ≫
      (α_ G ρ ρ).hom ≫ (G ◁ B.p v) ≫ lg.hom) = ∑ v', Lc B u v' i j * Vc B h hpt g v v' := by
    rw [expand_in B (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u))]
    simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, smul_eq_mul]
    exact Finset.sum_congr rfl fun v' _ => by simp only [Lc, Vc, Category.assoc]; rfl
  have hB : E.scS X (B.t j ≫ ((B.t i ≫ (lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom) ▷ ρ) ≫
      (α_ G (ρ ⊗ ρ) ρ).hom ≫ (G ◁ ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ lg.hom) =
      ∑ a, ∑ m, Vc B h hpt g a i * Vc B h hpt g m j * Lc B u v a m := by
    rw [V_expand B h hpt g i]
    simp only [CategoryTheory.sum_whiskerRight, MonoidalLinear.smul_whiskerRight,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul]
    refine Finset.sum_congr rfl fun a _ => ?_
    have e1 : B.t j ≫ ((lg.inv ≫ (G ◁ B.t a)) ▷ ρ) ≫ (α_ G (ρ ⊗ ρ) ρ).hom ≫
        (G ◁ ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ lg.hom =
        B.t j ≫ (lg.inv ▷ ρ) ≫ (α_ G ρ ρ).hom ≫
          (G ◁ ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ lg.hom := by
      rw [comp_whiskerRight, Category.assoc, associator_naturality_middle_assoc,
        ← MonoidalCategory.whiskerLeft_comp_assoc]
    rw [e1, expand_out B ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)]
    simp only [CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
      Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
      map_smul, smul_eq_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun m _ => ?_
    simp only [Lc, Vc]
    ring
  rw [hT, hB] at key
  exact key.symm

/-- **`V(g)` is non-degenerate**: `V(g) x = 0 ⇒ x = 0`. -/
theorem Vc_nondeg (g : {c : ι // c ≠ X})
    (x : J → ℂ) (hx : ∀ a, ∑ i, Vc B h hpt g a i * x i = 0) : x = 0 := by
  set t : ρ ⟶ ρ ⊗ ρ := ∑ i, x i • B.t i
  have hΦ : t ≫ ((E.lIso h hpt g).inv ▷ ρ) ≫ (α_ (E.S g.1) ρ ρ).hom = 0 := by
    have : t ≫ ((E.lIso h hpt g).inv ▷ ρ) ≫ (α_ (E.S g.1) ρ ρ).hom =
        ∑ a, (∑ i, Vc B h hpt g a i * x i) • ((E.lIso h hpt g).inv ≫ (E.S g.1 ◁ B.t a)) := by
      simp only [t, Preadditive.sum_comp, Linear.smul_comp, V_expand, Finset.smul_sum, smul_smul,
        Finset.sum_smul]
      rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun _ _ => Finset.sum_congr rfl fun _ _ => by rw [mul_comm]
    rw [this]
    simp [hx]
  have ht0 : t = 0 := by
    rw [← cancel_mono (((E.lIso h hpt g).inv ▷ ρ) ≫ (α_ (E.S g.1) ρ ρ).hom), hΦ, zero_comp]
  funext w
  have := congrArg (fun f => E.scS X (f ≫ B.p w)) ht0
  simp only [t, Preadditive.sum_comp, Linear.smul_comp, B.tp, map_sum, map_smul, smul_eq_mul,
    zero_comp, map_zero] at this
  rw [Finset.sum_eq_single w (fun v _ hv => by simp [hv]) (by simp)] at this
  simpa [scS_one] using this

end SphericalRealization

/-- **The compressed system with the mixed pentagon `(ρ, ρ, ρ, g)`**: `NGHeisenbergSystem` together
with the (non-degenerate) mixed matrices `W(g) = F^{ρρg}_ρ` and the equivariance
`∑_m L_{uv;im} W(g)_{mj} = ∑_{a,b} W(g)_{ua} W(g)_{vb} L_{ab;ij}`. -/
structure NGMixedSystem (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ) extends
    NGHeisenbergSystem G k κ where
  W : G → G × Fin k → G × Fin k → ℂ
  W_nondeg : ∀ g (x : G × Fin k → ℂ), (∀ a', ∑ a, W g a' a * x a = 0) → x = 0
  mixed_rrrg : ∀ g i j u v, ∑ m, Lm u v i m * W g m j = ∑ a, ∑ b, W g u a * W g v b * Lm a b i j
  /-- `V(g) = F^{gρρ}_ρ`. -/
  V : G → G × Fin k → G × Fin k → ℂ
  V_nondeg : ∀ g (x : G × Fin k → ℂ), (∀ a, ∑ i, V g a i * x i = 0) → x = 0
  /-- The mixed pentagon `(g, ρ, ρ, ρ)`. -/
  mixed_grrr : ∀ g i j u v, ∑ v', Lm u v' i j * V g v v' = ∑ a, ∑ m, V g a i * V g m j * Lm u v a m

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

include h hpt in
/-- **Every spherical realization of a near-group ring with irrational `d` and `κ = N k` yields a
solution of `NGMixedSystem K k κ`.** -/
theorem mixedSystem_nonempty (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * k) :
    Nonempty (NGMixedSystem {c : ι // c ≠ X} k (R.N X X X)) := by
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
    mixed_grrr := mixed_pentagon_grrr B h hpt }⟩

end SphericalRealization

end AutoTQFT
