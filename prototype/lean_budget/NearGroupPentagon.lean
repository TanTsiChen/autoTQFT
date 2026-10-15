import IzumiCategorical

/-!
# Near-group recoupling data and the all-`ρ` pentagon (ROUTE_codex2 eqs. (13)–(20))

Throughout, `E` is a spherical realization of a rank-one extension `K ∪ {ρ}` (`ρ = S_X`) with
pointed integral part `K` (`N_{ρρ}^g = 1` for `g ∈ K`), i.e. a near-group ring
`ρ ⊗ ρ = ⊕_{g ∈ K} g ⊕ κ ρ`.

**Fusion bases** (`NGBasis`, ROUTE_codex2 eq. (13)). A choice of composition-dual bases of the
fusion spaces of `ρ ⊗ ρ`: `t_a : ρ ⟶ ρ ⊗ ρ`, `p_a : ρ ⊗ ρ ⟶ ρ` (`a ∈ J`, `|J| = κ`) with
`t_a ≫ p_b = δ_{ab}`, and `s_g : g ⟶ ρ ⊗ ρ`, `q_g : ρ ⊗ ρ ⟶ g` with `s_g ≫ q_g = 1`, and the
completeness relation `∑_g q_g ≫ s_g + ∑_a p_a ≫ t_a = 1`. These are bilinear dual bases, not
orthonormal ones; no positivity is used anywhere. Such bases exist for every realization
(`NGBasis.exists`). The group channels use the absorption isomorphisms `f_g = lIso g : g ⊗ ρ ≅ ρ`
and `u_g = (rIso g)⁻¹ : ρ ≅ ρ ⊗ g` of `IzumiCategorical`.

**The block `F = F^{ρρρ}_ρ = (P Q; R L)`** (eq. (17)), with rows indexed by right trees and columns
by left trees, and its **full inverse** `F⁻¹ = (P' Q'; R' L')` (computed with `α⁻¹`), together with
the **mixed matrix** `U(g) = F^{ρ g ρ}_ρ` (the conjugation action of `g` on `T = Hom(ρ, ρ ⊗ ρ)`).

**Theorem** (`all_rho_pentagon`, eq. (19)+(20)): for every spherical realization and every choice
of bases,
`∑_{α,β,γ} L_{αβ;ij} L_{γw;βℓ} L_{uv;αγ} + ∑_g Q_{g;ij} U(g)_{wℓ} R_{uv;g} = ∑_η L_{uη;jℓ} L_{vw;iη}`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) (X : ι)

/-- Composition-dual fusion bases of `ρ ⊗ ρ` (`ρ = S_X`) for a near-group ring. -/
structure NGBasis (J : Type) [Fintype J] [DecidableEq J] where
  /-- Basis of `T = Hom(ρ, ρ ⊗ ρ)`. -/
  t : J → (E.S X ⟶ E.S X ⊗ E.S X)
  /-- Dual projections `ρ ⊗ ρ ⟶ ρ`. -/
  p : J → (E.S X ⊗ E.S X ⟶ E.S X)
  /-- Group channels `g ⟶ ρ ⊗ ρ`. -/
  s : (g : {c : ι // c ≠ X}) → (E.S g.1 ⟶ E.S X ⊗ E.S X)
  /-- Dual projections `ρ ⊗ ρ ⟶ g`. -/
  q : (g : {c : ι // c ≠ X}) → (E.S X ⊗ E.S X ⟶ E.S g.1)
  tp : ∀ a b, t a ≫ p b = if a = b then 𝟙 _ else 0
  sq : ∀ g, s g ≫ q g = 𝟙 _
  total : ∑ g, q g ≫ s g + ∑ a, p a ≫ t a = 𝟙 _

variable {E X} {J : Type} [Fintype J] [DecidableEq J] (B : NGBasis E X J)

namespace NGBasis

theorem sp (g : {c : ι // c ≠ X}) (a : J) : B.s g ≫ B.p a = 0 :=
  E.hom_S_eq_zero g.2 _

theorem tq (a : J) (g : {c : ι // c ≠ X}) : B.t a ≫ B.q g = 0 :=
  E.hom_S_eq_zero (Ne.symm g.2) _

end NGBasis

section Existence

variable (E X)

/-- The multiplicity-one channels: `ρ ⊗ ρ` contains every `g ≠ X` exactly once. -/
theorem famM_pointed (hpt : ∀ c, c ≠ X → R.N X X c = 1) (g : {c : ι // c ≠ X}) :
    E.famM (E.S X ⊗ E.S X) g.1 = 1 := by
  rw [← E.finrank_S_fam, ← E.mult X X g.1, hpt g.1 g.2]

/-- The fusion space `T = Hom(ρ, ρ ⊗ ρ)` has dimension `κ = N_{ρρ}^ρ`. -/
theorem famM_rho : E.famM (E.S X ⊗ E.S X) X = R.N X X X := by
  rw [← E.finrank_S_fam, E.mult X X X]

/-- **Existence of fusion bases** for every spherical realization of a near-group ring: the
standard basis read off from the chosen decomposition of `ρ ⊗ ρ`, indexed by
`Fin (famM (ρ ⊗ ρ) X)` (a set of size `κ`, `famM_rho`). -/
def stdBasis (hpt : ∀ c, c ≠ X → R.N X X c = 1) :
    NGBasis E X (Fin (E.famM (E.S X ⊗ E.S X) X)) where
  t a := E.fι (E.S X ⊗ E.S X) ⟨X, a⟩
  p a := E.fp (E.S X ⊗ E.S X) ⟨X, a⟩
  s g := E.fι (E.S X ⊗ E.S X) ⟨g.1, ⟨0, by rw [E.famM_pointed X hpt g]; omega⟩⟩
  q g := E.fp (E.S X ⊗ E.S X) ⟨g.1, ⟨0, by rw [E.famM_pointed X hpt g]; omega⟩⟩
  tp a b := by
    split_ifs with hab
    · subst hab; exact E.fι_fp _ _
    · exact E.fι_fp_ne _ (by simpa [eq_comm] using hab)
  sq g := E.fι_fp _ _
  total := by
    rw [← E.f_total (E.S X ⊗ E.S X), Fintype.sum_sigma,
      ← Finset.add_sum_erase _ _ (Finset.mem_univ X), add_comm]
    congr 1
    rw [Finset.sum_subtype (Finset.univ.erase X) (p := fun c => c ≠ X) (by simp)]
    refine Finset.sum_congr rfl fun g _ => ?_
    have : Subsingleton (Fin (E.famM (E.S X ⊗ E.S X) g.1)) := by
      rw [E.famM_pointed X hpt g]; infer_instance
    rw [Fintype.sum_subsingleton _ ⟨0, by rw [E.famM_pointed X hpt g]; omega⟩]

end Existence


/-! ### The recoupling coefficients -/

section Coeffs

variable (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- `L_{αβ;ij}`: the `ρ`-`ρ` block of `F = F^{ρρρ}_ρ` (left tree `(i, j)`, right tree `(α, β)`). -/
def Lc (a b i j : J) : ℂ :=
  E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p a) ≫ B.p b)

/-- `Q_{g;ij}`: left tree `(i, j)`, right tree through the group channel `g`. -/
def Qc (g : {c : ι // c ≠ X}) (i j : J) : ℂ :=
  E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q g) ≫ (E.rIso h hpt g).hom)

/-- `R_{uv;g}`: left tree through the group channel `g`, right tree `(u, v)`. -/
def Rc (u v : J) (g : {c : ι // c ≠ X}) : ℂ :=
  E.scS X ((E.lIso h hpt g).inv ≫ (B.s g ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)

/-- `P_{h;g}`: the group-group block. -/
def Pc (k g : {c : ι // c ≠ X}) : ℂ :=
  E.scS X ((E.lIso h hpt g).inv ≫ (B.s g ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫
    (E.rIso h hpt k).hom)

/-- The mixed matrix `U(g)_{wℓ} = F^{ρ g ρ}_ρ` on `T`: the conjugation by `g`. -/
def Uc (g : {c : ι // c ≠ X}) (w l : J) : ℂ :=
  E.scS X (B.t l ≫ ((E.rIso h hpt g).inv ▷ ρ) ≫ (α_ ρ (E.S g.1) ρ).hom ≫
    (ρ ◁ (E.lIso h hpt g).hom) ≫ B.p w)

/-! #### Expansion lemmas -/

theorem scS_smul_id' (f : ρ ⟶ ρ) : f = E.scS X f • 𝟙 _ := (E.scS_smul_id X f).symm

/-- Expansion of a map `ρ ⊗ ρ ⟶ ρ` in the dual basis. -/
theorem expand_out (ψ : ρ ⊗ ρ ⟶ ρ) : ψ = ∑ c, E.scS X (B.t c ≫ ψ) • B.p c := by
  conv_lhs => rw [← Category.id_comp ψ, ← B.total]
  rw [Preadditive.add_comp, Preadditive.sum_comp, Preadditive.sum_comp,
    Finset.sum_eq_zero (fun g _ => by
      rw [Category.assoc, E.hom_S_eq_zero g.2 (B.s g ≫ ψ), comp_zero]), zero_add]
  refine Finset.sum_congr rfl fun c _ => ?_
  rw [Category.assoc]
  conv_lhs => rw [scS_smul_id' (E := E) (X := X) (B.t c ≫ ψ)]
  rw [Linear.comp_smul, Category.comp_id]

/-- Expansion of a map `ρ ⟶ ρ ⊗ ρ` in the basis. -/
theorem expand_in (φ : ρ ⟶ ρ ⊗ ρ) : φ = ∑ b, E.scS X (φ ≫ B.p b) • B.t b := by
  conv_lhs => rw [← Category.comp_id φ, ← B.total]
  rw [Preadditive.comp_add, Preadditive.comp_sum, Preadditive.comp_sum,
    Finset.sum_eq_zero (fun g _ => by
      rw [← Category.assoc, E.hom_S_eq_zero (Ne.symm g.2) (φ ≫ B.q g), zero_comp]), zero_add]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [← Category.assoc]
  conv_lhs => rw [scS_smul_id' (E := E) (X := X) (φ ≫ B.p b)]
  rw [Linear.smul_comp, Category.id_comp]

/-- Expansion of a map `g ⊗ ρ ⟶ ρ` along `f_g`. -/
theorem expand_g (g : {c : ι // c ≠ X}) (ψ : E.S g.1 ⊗ ρ ⟶ ρ) :
    ψ = E.scS X ((E.lIso h hpt g).inv ≫ ψ) • (E.lIso h hpt g).hom := by
  conv_lhs => rw [← Category.id_comp ψ, ← (E.lIso h hpt g).hom_inv_id, Category.assoc,
    scS_smul_id' (E := E) (X := X) ((E.lIso h hpt g).inv ≫ ψ)]
  rw [Linear.comp_smul, Category.comp_id]

/-- **Right-tree expansion** of a map `ρ ⟶ ρ ⊗ (ρ ⊗ ρ)`. -/
theorem expand_right (φ : ρ ⟶ ρ ⊗ (ρ ⊗ ρ)) :
    φ = ∑ g, E.scS X (φ ≫ (ρ ◁ B.q g) ≫ (E.rIso h hpt g).hom) •
        ((E.rIso h hpt g).inv ≫ (ρ ◁ B.s g)) +
      ∑ a, ∑ b, E.scS X (φ ≫ (ρ ◁ B.p a) ≫ B.p b) • (B.t b ≫ (ρ ◁ B.t a)) := by
  conv_lhs => rw [← Category.comp_id φ, ← MonoidalCategory.whiskerLeft_id, ← B.total]
  rw [MonoidalPreadditive.whiskerLeft_add, CategoryTheory.whiskerLeft_sum,
    CategoryTheory.whiskerLeft_sum, Preadditive.comp_add, Preadditive.comp_sum,
    Preadditive.comp_sum]
  congr 1
  · refine Finset.sum_congr rfl fun g _ => ?_
    rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc]
    conv_lhs => rw [← Category.comp_id (φ ≫ ρ ◁ B.q g), ← (E.rIso h hpt g).hom_inv_id,
      ← Category.assoc, scS_smul_id' (E := E) (X := X) ((φ ≫ ρ ◁ B.q g) ≫ (E.rIso h hpt g).hom)]
    rw [Linear.smul_comp, Linear.smul_comp, Category.id_comp, Category.assoc]
  · refine Finset.sum_congr rfl fun a _ => ?_
    rw [MonoidalCategory.whiskerLeft_comp, ← Category.assoc]
    conv_lhs => rw [expand_in B (φ ≫ ρ ◁ B.p a)]
    rw [Preadditive.sum_comp]
    refine Finset.sum_congr rfl fun b _ => ?_
    rw [Linear.smul_comp, Category.assoc]

theorem scS_comp (f g : ρ ⟶ ρ) : E.scS X (f ≫ g) = E.scS X f * E.scS X g := by
  conv_lhs => rw [scS_smul_id' (E := E) (X := X) f, scS_smul_id' (E := E) (X := X) g]
  have h1 : E.scS X (𝟙 _) = 1 := (E.scS_eq_iff X _ 1).mpr (one_smul _ _).symm
  rw [Linear.smul_comp, Linear.comp_smul, Category.id_comp, smul_smul, map_smul,
    smul_eq_mul, h1, mul_one, mul_comm]

/-- The right end of the pentagon: `Ψ = (ρ ◁ ρ ◁ p_u) ≫ (ρ ◁ p_v) ≫ p_w`. -/
def Psi (u v w : J) : ρ ⊗ (ρ ⊗ (ρ ⊗ ρ)) ⟶ ρ :=
  (ρ ◁ ρ ◁ B.p u) ≫ (ρ ◁ B.p v) ≫ B.p w

theorem top_struct (i u v w : J) {Z : E.C} (y : Z ⟶ ρ ⊗ ρ) :
    (ρ ◁ y) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫ (α_ ρ ρ (ρ ⊗ ρ)).hom ≫ Psi B u v w =
      (B.t i ▷ Z) ≫ (α_ ρ ρ Z).hom ≫ (ρ ◁ ρ ◁ (y ≫ B.p u)) ≫ (ρ ◁ B.p v) ≫ B.p w := by
  rw [Psi, whisker_exchange_assoc, associator_naturality_right_assoc]
  simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]

theorem top_rho_term (i u v w a b : J) :
    E.scS X (B.t b ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ ρ ◁ (B.t a ≫ B.p u)) ≫
      (ρ ◁ B.p v) ≫ B.p w) = if a = u then Lc B v w i b else 0 := by
  rw [B.tp]
  split_ifs
  · simp [Lc]
  · simp

include h hpt in
theorem top_aux (i u v w : J) (φ : ρ ⟶ ρ ⊗ (ρ ⊗ ρ)) :
    E.scS X (φ ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫ (α_ ρ ρ (ρ ⊗ ρ)).hom ≫ Psi B u v w) =
      ∑ b, E.scS X (φ ≫ (ρ ◁ B.p u) ≫ B.p b) * Lc B v w i b := by
  conv_lhs => rw [expand_right B h hpt φ]
  simp only [Preadditive.add_comp, Preadditive.sum_comp, Linear.smul_comp, Category.assoc,
    map_sum, map_smul, top_struct, B.sp, MonoidalPreadditive.whiskerLeft_zero, zero_comp,
    comp_zero, smul_zero, Finset.sum_const_zero, zero_add, smul_eq_mul,
    top_rho_term, mul_ite, mul_zero]
  rw [Finset.sum_comm]
  simp

theorem bottom_struct (u v w : J) {Z : E.C} (x : ρ ⟶ ρ ⊗ Z) (y : Z ⟶ ρ ⊗ ρ) :
    ((x ≫ (ρ ◁ y)) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ (ρ ◁ (α_ ρ ρ ρ).hom) ≫ Psi B u v w =
      (x ▷ ρ) ≫ (α_ ρ Z ρ).hom ≫
        (ρ ◁ ((y ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ B.p w := by
  rw [Psi, comp_whiskerRight_assoc, associator_naturality_middle_assoc]
  simp only [MonoidalCategory.whiskerLeft_comp, Category.assoc]

theorem bottom_group_term (l u v w : J) (g : {c : ι // c ≠ X}) :
    E.scS X (B.t l ≫ ((E.rIso h hpt g).inv ▷ ρ) ≫ (α_ ρ (E.S g.1) ρ).hom ≫
      (ρ ◁ ((B.s g ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ B.p w) =
      Uc B h hpt g w l * Rc B h hpt u v g := by
  rw [expand_g h hpt g ((B.s g ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)]
  simp only [MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul, map_smul,
    smul_eq_mul]
  rw [mul_comm]
  rfl

theorem bottom_rho_term (l u v w a b : J) :
    E.scS X (B.t l ≫ (B.t b ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫
      (ρ ◁ ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)) ≫ B.p w) =
      ∑ c, Lc B c w b l * Lc B u v a c := by
  rw [expand_out B ((B.t a ▷ ρ) ≫ (α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p u) ≫ B.p v)]
  simp only [CategoryTheory.whiskerLeft_sum, MonoidalLinear.whiskerLeft_smul,
    Preadditive.sum_comp, Preadditive.comp_sum, Linear.smul_comp, Linear.comp_smul, map_sum,
    map_smul, smul_eq_mul]
  refine Finset.sum_congr rfl fun c _ => ?_
  rw [mul_comm]
  rfl

include h hpt in
theorem bottom_aux (l u v w : J) (φ : ρ ⟶ ρ ⊗ (ρ ⊗ ρ)) :
    E.scS X (B.t l ≫ (φ ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ (ρ ◁ (α_ ρ ρ ρ).hom) ≫ Psi B u v w) =
      ∑ g, E.scS X (φ ≫ (ρ ◁ B.q g) ≫ (E.rIso h hpt g).hom) *
          (Uc B h hpt g w l * Rc B h hpt u v g) +
        ∑ a, ∑ b, E.scS X (φ ≫ (ρ ◁ B.p a) ≫ B.p b) * ∑ c, Lc B c w b l * Lc B u v a c := by
  conv_lhs => rw [expand_right B h hpt φ]
  simp only [MonoidalPreadditive.add_whiskerRight, CategoryTheory.sum_whiskerRight,
    MonoidalLinear.smul_whiskerRight, Preadditive.add_comp, Preadditive.sum_comp,
    Linear.smul_comp, Preadditive.comp_add, Preadditive.comp_sum, Linear.comp_smul, map_add,
    map_sum, map_smul, smul_eq_mul, bottom_struct, bottom_group_term, bottom_rho_term]

/-- **Left-tree expansion** of a map `ρ ⟶ (ρ ⊗ ρ) ⊗ ρ`. -/
theorem expand_left (ψ : ρ ⟶ (ρ ⊗ ρ) ⊗ ρ) :
    ψ = ∑ g, E.scS X (ψ ≫ (B.q g ▷ ρ) ≫ (E.lIso h hpt g).hom) •
        ((E.lIso h hpt g).inv ≫ (B.s g ▷ ρ)) +
      ∑ i, ∑ j, E.scS X (ψ ≫ (B.p i ▷ ρ) ≫ B.p j) • (B.t j ≫ (B.t i ▷ ρ)) := by
  conv_lhs => rw [← Category.comp_id ψ, ← MonoidalCategory.id_whiskerRight, ← B.total]
  rw [MonoidalPreadditive.add_whiskerRight, CategoryTheory.sum_whiskerRight,
    CategoryTheory.sum_whiskerRight, Preadditive.comp_add, Preadditive.comp_sum,
    Preadditive.comp_sum]
  congr 1
  · refine Finset.sum_congr rfl fun g _ => ?_
    rw [MonoidalCategory.comp_whiskerRight, ← Category.assoc]
    conv_lhs => rw [← Category.comp_id (ψ ≫ B.q g ▷ ρ), ← (E.lIso h hpt g).hom_inv_id,
      ← Category.assoc, scS_smul_id' (E := E) (X := X) ((ψ ≫ B.q g ▷ ρ) ≫ (E.lIso h hpt g).hom)]
    rw [Linear.smul_comp, Linear.smul_comp, Category.id_comp, Category.assoc]
  · refine Finset.sum_congr rfl fun i _ => ?_
    rw [MonoidalCategory.comp_whiskerRight, ← Category.assoc]
    conv_lhs => rw [expand_in B (ψ ≫ B.p i ▷ ρ)]
    rw [Preadditive.sum_comp]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Linear.smul_comp, Category.assoc]

include h hpt in
/-- Scalar form of the right-tree expansion: inserting the completeness relation of the
right trees in the middle of any `ρ ⟶ ρ` composite. -/
theorem scS_right (φ : ρ ⟶ ρ ⊗ (ρ ⊗ ρ)) (k : ρ ⊗ (ρ ⊗ ρ) ⟶ ρ) :
    E.scS X (φ ≫ k) =
      ∑ g, E.scS X (φ ≫ (ρ ◁ B.q g) ≫ (E.rIso h hpt g).hom) *
          E.scS X ((E.rIso h hpt g).inv ≫ (ρ ◁ B.s g) ≫ k) +
        ∑ a, ∑ b, E.scS X (φ ≫ (ρ ◁ B.p a) ≫ B.p b) * E.scS X (B.t b ≫ (ρ ◁ B.t a) ≫ k) := by
  conv_lhs => rw [expand_right B h hpt φ]
  simp only [Preadditive.add_comp, Preadditive.sum_comp, Linear.smul_comp, Category.assoc,
    map_add, map_sum, map_smul, smul_eq_mul]

include h hpt in
/-- Scalar form of the left-tree expansion. -/
theorem scS_left (ψ : ρ ⟶ (ρ ⊗ ρ) ⊗ ρ) (k : (ρ ⊗ ρ) ⊗ ρ ⟶ ρ) :
    E.scS X (ψ ≫ k) =
      ∑ g, E.scS X (ψ ≫ (B.q g ▷ ρ) ≫ (E.lIso h hpt g).hom) *
          E.scS X ((E.lIso h hpt g).inv ≫ (B.s g ▷ ρ) ≫ k) +
        ∑ i, ∑ j, E.scS X (ψ ≫ (B.p i ▷ ρ) ≫ B.p j) * E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ k) := by
  conv_lhs => rw [expand_left B h hpt ψ]
  simp only [Preadditive.add_comp, Preadditive.sum_comp, Linear.smul_comp, Category.assoc,
    map_add, map_sum, map_smul, smul_eq_mul]

/-! #### The full inverse `F⁻¹ = (P' Q'; R' L')` (computed with `α⁻¹`) -/

/-- `L'_{ij;ab}`: right tree `(a, b)` re-expanded in left trees `(i, j)` via `α⁻¹`. -/
def Lic (i j a b : J) : ℂ :=
  E.scS X (B.t b ≫ (ρ ◁ B.t a) ≫ (α_ ρ ρ ρ).inv ≫ (B.p i ▷ ρ) ≫ B.p j)

/-- `Q'_{k;ab}`: right tree `(a, b)`, left group tree `k`. -/
def Qic (k : {c : ι // c ≠ X}) (a b : J) : ℂ :=
  E.scS X (B.t b ≫ (ρ ◁ B.t a) ≫ (α_ ρ ρ ρ).inv ≫ (B.q k ▷ ρ) ≫ (E.lIso h hpt k).hom)

/-- `R'_{ij;g}`: right group tree `g`, left tree `(i, j)`. -/
def Ric (i j : J) (g : {c : ι // c ≠ X}) : ℂ :=
  E.scS X ((E.rIso h hpt g).inv ≫ (ρ ◁ B.s g) ≫ (α_ ρ ρ ρ).inv ≫ (B.p i ▷ ρ) ≫ B.p j)

/-- `P'_{k;g}`: right group tree `g`, left group tree `k`. -/
def Pic (k g : {c : ι // c ≠ X}) : ℂ :=
  E.scS X ((E.rIso h hpt g).inv ≫ (ρ ◁ B.s g) ≫ (α_ ρ ρ ρ).inv ≫ (B.q k ▷ ρ) ≫
    (E.lIso h hpt k).hom)

theorem sq_ne {g k : {c : ι // c ≠ X}} (hgk : g ≠ k) : B.s g ≫ B.q k = 0 :=
  E.hom_S_eq_zero (fun e => hgk (Subtype.ext e)) _

theorem scS_one : E.scS X (𝟙 ρ) = 1 := (E.scS_eq_iff X _ 1).mpr (one_smul _ _).symm

theorem left_delta (i j i' j' : J) :
    E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ (B.p i' ▷ ρ) ≫ B.p j') =
      if i = i' ∧ j = j' then 1 else 0 := by
  rw [← comp_whiskerRight_assoc, B.tp]
  by_cases hi : i = i'
  · simp only [hi, ite_true, MonoidalCategory.id_whiskerRight, Category.id_comp, B.tp, true_and]
    split_ifs
    · exact scS_one
    · simp
  · simp [hi]

theorem right_delta (a b a' b' : J) :
    E.scS X (B.t b ≫ (ρ ◁ B.t a) ≫ (ρ ◁ B.p a') ≫ B.p b') =
      if a = a' ∧ b = b' then 1 else 0 := by
  rw [← MonoidalCategory.whiskerLeft_comp_assoc, B.tp]
  by_cases ha : a = a'
  · simp only [ha, ite_true, MonoidalCategory.whiskerLeft_id, Category.id_comp, B.tp, true_and]
    split_ifs
    · exact scS_one
    · simp
  · simp [ha]

theorem left_group_delta (g k : {c : ι // c ≠ X}) :
    E.scS X ((E.lIso h hpt g).inv ≫ (B.s g ▷ ρ) ≫ (B.q k ▷ ρ) ≫ (E.lIso h hpt k).hom) =
      if k = g then 1 else 0 := by
  rw [← comp_whiskerRight_assoc]
  split_ifs with hkg
  · subst hkg
    rw [B.sq, MonoidalCategory.id_whiskerRight, Category.id_comp, Iso.inv_hom_id]
    exact scS_one
  · rw [sq_ne B (Ne.symm hkg)]; simp

theorem right_group_delta (g k : {c : ι // c ≠ X}) :
    E.scS X ((E.rIso h hpt g).inv ≫ (ρ ◁ B.s g) ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom) =
      if k = g then 1 else 0 := by
  rw [← MonoidalCategory.whiskerLeft_comp_assoc]
  split_ifs with hkg
  · subst hkg
    rw [B.sq, MonoidalCategory.whiskerLeft_id, Category.id_comp, Iso.inv_hom_id]
    exact scS_one
  · rw [sq_ne B (Ne.symm hkg)]; simp

theorem left_mixed₁ (i j : J) (k : {c : ι // c ≠ X}) :
    E.scS X (B.t j ≫ (B.t i ▷ ρ) ≫ (B.q k ▷ ρ) ≫ (E.lIso h hpt k).hom) = 0 := by
  rw [← comp_whiskerRight_assoc, B.tq]; simp

theorem left_mixed₂ (g : {c : ι // c ≠ X}) (i j : J) :
    E.scS X ((E.lIso h hpt g).inv ≫ (B.s g ▷ ρ) ≫ (B.p i ▷ ρ) ≫ B.p j) = 0 := by
  rw [← comp_whiskerRight_assoc, B.sp]; simp

theorem right_mixed₁ (a b : J) (k : {c : ι // c ≠ X}) :
    E.scS X (B.t b ≫ (ρ ◁ B.t a) ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom) = 0 := by
  rw [← MonoidalCategory.whiskerLeft_comp_assoc, B.tq]; simp

theorem right_mixed₂ (g : {c : ι // c ≠ X}) (a b : J) :
    E.scS X ((E.rIso h hpt g).inv ≫ (ρ ◁ B.s g) ≫ (ρ ◁ B.p a) ≫ B.p b) = 0 := by
  rw [← MonoidalCategory.whiskerLeft_comp_assoc, B.sp]; simp

/-- **`F⁻¹ F = 1`**, block `(ρ-left, ρ-left)`. -/
theorem inv_mul_LL (i j i' j' : J) :
    ∑ g, Qc B h hpt g i j * Ric B h hpt i' j' g + ∑ a, ∑ b, Lc B a b i j * Lic B i' j' a b =
      if i = i' ∧ j = j' then 1 else 0 := by
  rw [← left_delta B i j i' j']
  have := scS_right B h hpt (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom)
    ((α_ ρ ρ ρ).inv ≫ (B.p i' ▷ ρ) ≫ B.p j')
  simp only [Category.assoc, Iso.hom_inv_id_assoc] at this
  rw [this]; rfl

/-- **`F⁻¹ F = 1`**, block `(group-left, ρ-left)`. -/
theorem inv_mul_GL (i j : J) (k : {c : ι // c ≠ X}) :
    ∑ g, Qc B h hpt g i j * Pic B h hpt k g + ∑ a, ∑ b, Lc B a b i j * Qic B h hpt k a b = 0 := by
  rw [← left_mixed₁ B h hpt i j k]
  have := scS_right B h hpt (B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom)
    ((α_ ρ ρ ρ).inv ≫ (B.q k ▷ ρ) ≫ (E.lIso h hpt k).hom)
  simp only [Category.assoc, Iso.hom_inv_id_assoc] at this
  rw [this]; rfl

/-- **`F⁻¹ F = 1`**, block `(ρ-left, group-left)`. -/
theorem inv_mul_LG (g' : {c : ι // c ≠ X}) (i j : J) :
    ∑ g, Pc B h hpt g g' * Ric B h hpt i j g + ∑ a, ∑ b, Rc B h hpt a b g' * Lic B i j a b = 0 := by
  rw [← left_mixed₂ B h hpt g' i j]
  have := scS_right B h hpt ((E.lIso h hpt g').inv ≫ (B.s g' ▷ ρ) ≫ (α_ ρ ρ ρ).hom)
    ((α_ ρ ρ ρ).inv ≫ (B.p i ▷ ρ) ≫ B.p j)
  simp only [Category.assoc, Iso.hom_inv_id_assoc] at this
  rw [this]; rfl

/-- **`F⁻¹ F = 1`**, block `(group-left, group-left)`. -/
theorem inv_mul_GG (g' k : {c : ι // c ≠ X}) :
    ∑ g, Pc B h hpt g g' * Pic B h hpt k g + ∑ a, ∑ b, Rc B h hpt a b g' * Qic B h hpt k a b =
      if k = g' then 1 else 0 := by
  rw [← left_group_delta B h hpt g' k]
  have := scS_right B h hpt ((E.lIso h hpt g').inv ≫ (B.s g' ▷ ρ) ≫ (α_ ρ ρ ρ).hom)
    ((α_ ρ ρ ρ).inv ≫ (B.q k ▷ ρ) ≫ (E.lIso h hpt k).hom)
  simp only [Category.assoc, Iso.hom_inv_id_assoc] at this
  rw [this]; rfl

/-- **`F F⁻¹ = 1`**, block `(ρ-right, ρ-right)`. -/
theorem mul_inv_LL (a b a' b' : J) :
    ∑ g, Qic B h hpt g a b * Rc B h hpt a' b' g + ∑ i, ∑ j, Lic B i j a b * Lc B a' b' i j =
      if a = a' ∧ b = b' then 1 else 0 := by
  rw [← right_delta B a b a' b']
  have := scS_left B h hpt (B.t b ≫ (ρ ◁ B.t a) ≫ (α_ ρ ρ ρ).inv)
    ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p a') ≫ B.p b')
  simp only [Category.assoc, Iso.inv_hom_id_assoc] at this
  rw [this]; rfl

/-- **`F F⁻¹ = 1`**, block `(group-right, ρ-right)`. -/
theorem mul_inv_GL (a b : J) (k : {c : ι // c ≠ X}) :
    ∑ g, Qic B h hpt g a b * Pc B h hpt k g + ∑ i, ∑ j, Lic B i j a b * Qc B h hpt k i j = 0 := by
  rw [← right_mixed₁ B h hpt a b k]
  have := scS_left B h hpt (B.t b ≫ (ρ ◁ B.t a) ≫ (α_ ρ ρ ρ).inv)
    ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)
  simp only [Category.assoc, Iso.inv_hom_id_assoc] at this
  rw [this]; rfl

/-- **`F F⁻¹ = 1`**, block `(ρ-right, group-right)`. -/
theorem mul_inv_LG (g' : {c : ι // c ≠ X}) (a b : J) :
    ∑ g, Pic B h hpt g g' * Rc B h hpt a b g + ∑ i, ∑ j, Ric B h hpt i j g' * Lc B a b i j = 0 := by
  rw [← right_mixed₂ B h hpt g' a b]
  have := scS_left B h hpt ((E.rIso h hpt g').inv ≫ (ρ ◁ B.s g') ≫ (α_ ρ ρ ρ).inv)
    ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.p a) ≫ B.p b)
  simp only [Category.assoc, Iso.inv_hom_id_assoc] at this
  rw [this]; rfl

/-- **`F F⁻¹ = 1`**, block `(group-right, group-right)`. -/
theorem mul_inv_GG (g' k : {c : ι // c ≠ X}) :
    ∑ g, Pic B h hpt g g' * Pc B h hpt k g + ∑ i, ∑ j, Ric B h hpt i j g' * Qc B h hpt k i j =
      if k = g' then 1 else 0 := by
  rw [← right_group_delta B h hpt g' k]
  have := scS_left B h hpt ((E.rIso h hpt g').inv ≫ (ρ ◁ B.s g') ≫ (α_ ρ ρ ρ).inv)
    ((α_ ρ ρ ρ).hom ≫ (ρ ◁ B.q k) ≫ (E.rIso h hpt k).hom)
  simp only [Category.assoc, Iso.inv_hom_id_assoc] at this
  rw [this]; rfl

/-- **The all-`ρ` pentagon** (ROUTE_codex2 eq. (19), with the group-channel correction (20) in
the form `∑_g Q_{g;ij} U(g)_{wℓ} R_{uv;g}`). -/
theorem all_rho_pentagon (i j l u v w : J) :
    ∑ a, ∑ b, ∑ c, Lc B a b i j * Lc B c w b l * Lc B u v a c +
        ∑ g, Qc B h hpt g i j * Uc B h hpt g w l * Rc B h hpt u v g =
      ∑ b, Lc B u b j l * Lc B v w i b := by
  have key := congrArg (fun f => E.scS X (B.t l ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ f ≫
    Psi B u v w)) (MonoidalCategory.pentagon ρ ρ ρ ρ)
  have hbot : B.t l ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ ρ ρ ρ).hom ▷ ρ ≫
      (α_ ρ (ρ ⊗ ρ) ρ).hom ≫ ρ ◁ (α_ ρ ρ ρ).hom) ≫ Psi B u v w =
      B.t l ≫ ((B.t j ≫ (B.t i ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ▷ ρ) ≫ (α_ ρ (ρ ⊗ ρ) ρ).hom ≫
        (ρ ◁ (α_ ρ ρ ρ).hom) ≫ Psi B u v w := by
    simp only [comp_whiskerRight, Category.assoc]
  have htop : B.t l ≫ (B.t j ▷ ρ) ≫ ((B.t i ▷ ρ) ▷ ρ) ≫ ((α_ (ρ ⊗ ρ) ρ ρ).hom ≫
      (α_ ρ ρ (ρ ⊗ ρ)).hom) ≫ Psi B u v w =
      (B.t l ≫ (B.t j ▷ ρ) ≫ (α_ ρ ρ ρ).hom) ≫ (B.t i ▷ (ρ ⊗ ρ)) ≫
        (α_ ρ ρ (ρ ⊗ ρ)).hom ≫ Psi B u v w := by
    simp only [Category.assoc, associator_naturality_left_assoc]
  rw [hbot, htop, bottom_aux B h hpt, top_aux B h hpt] at key
  simp only [Lc, Qc, Uc, Rc, Category.assoc] at key ⊢
  rw [← key, add_comm]
  congr 1
  · refine Finset.sum_congr rfl fun g _ => ?_
    ring
  · simp only [Finset.mul_sum]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ =>
      Finset.sum_congr rfl fun c _ => ?_
    ring

/-! #### The mixed matrix `U(g)` is the matrix of Izumi's conjugation `γ_g⁻¹` on `T` -/

/-- Coordinates in `T = Hom(ρ, ρ ⊗ ρ)` with respect to the basis `t`. -/
def coordEquiv : (ρ ⟶ ρ ⊗ ρ) ≃ₗ[ℂ] (J → ℂ) where
  toFun x w := E.scS X (x ≫ B.p w)
  map_add' x y := by ext w; simp [Preadditive.add_comp]
  map_smul' c x := by ext w; simp [Linear.smul_comp]
  invFun c := ∑ w, c w • B.t w
  left_inv x := (expand_in B x).symm
  right_inv c := by
    ext w
    simp only [Preadditive.sum_comp, Linear.smul_comp, B.tp, map_sum, map_smul, smul_eq_mul]
    rw [Finset.sum_eq_single w (fun v _ hv => by simp [hv]) (by simp)]
    simp [scS_one]

/-- The basis `t` of `T`. -/
def tBasis : Module.Basis J ℂ (ρ ⟶ ρ ⊗ ρ) := Module.Basis.ofEquivFun (coordEquiv B)

theorem tBasis_apply (w : J) : tBasis B w = B.t w := by
  simp only [tBasis, Module.Basis.coe_ofEquivFun]
  change ∑ v, (Pi.single w (1 : ℂ) : J → ℂ) v • B.t v = B.t w
  rw [Finset.sum_eq_single w (fun v _ hv => by simp [hv]) (by simp)]
  simp

/-- **Trace formula on `T`**: for `f : ρ ⊗ ρ ⟶ ρ ⊗ ρ`,
`tr(t ↦ t ≫ f) = ∑_w ⟨t_w ≫ f, p_w⟩`. -/
theorem trH_eq_sum (f : ρ ⊗ ρ ⟶ ρ ⊗ ρ) :
    E.trH X f = ∑ w, E.scS X (B.t w ≫ f ≫ B.p w) := by
  rw [trH, LinearMap.trace_eq_matrix_trace ℂ (tBasis B), Matrix.trace]
  refine Finset.sum_congr rfl fun w _ => ?_
  rw [Matrix.diag_apply, LinearMap.toMatrix_apply, tBasis_apply]
  simp only [tBasis, Module.Basis.ofEquivFun_repr_apply]
  change E.scS X ((B.t w ≫ f) ≫ B.p w) = _
  rw [Category.assoc]

/-- The inverse of Izumi's conjugation `γ_g`. -/
theorem inv_gam (g : {c : ι // c ≠ X}) :
    inv (E.gam h hpt g) =
      ((E.rIso h hpt g).inv ▷ ρ) ≫ (α_ ρ (E.S g.1) ρ).hom ≫ (ρ ◁ (E.lIso h hpt g).hom) := by
  refine IsIso.inv_eq_of_hom_inv_id ?_
  simp [gam]

/-- `U(g)_{wℓ}` is the `(w, ℓ)` matrix entry of `t ↦ t ≫ γ_g⁻¹` on `T`. -/
theorem Uc_eq (g : {c : ι // c ≠ X}) (w l : J) :
    Uc B h hpt g w l = E.scS X (B.t l ≫ inv (E.gam h hpt g) ≫ B.p w) := by
  rw [inv_gam]; simp only [Uc, Category.assoc]

/-- **`tr U(g) = tr_T(γ_g⁻¹)`.** -/
theorem trace_Uc (g : {c : ι // c ≠ X}) :
    ∑ w, Uc B h hpt g w w = E.trH X (inv (E.gam h hpt g)) := by
  rw [trH_eq_sum B]; exact Finset.sum_congr rfl fun w _ => Uc_eq B h hpt g w w

/-- **Matrix of a composite**: `∑_m ⟨t_m ≫ f₁, p_w⟩⟨t_ℓ ≫ f₂, p_m⟩ = ⟨t_ℓ ≫ f₂ ≫ f₁, p_w⟩`. -/
theorem matrix_comp (f₁ f₂ : ρ ⊗ ρ ⟶ ρ ⊗ ρ) (w l : J) :
    ∑ m, E.scS X (B.t m ≫ f₁ ≫ B.p w) * E.scS X (B.t l ≫ f₂ ≫ B.p m) =
      E.scS X (B.t l ≫ f₂ ≫ f₁ ≫ B.p w) := by
  have := expand_in B (B.t l ≫ f₂)
  conv_rhs => rw [← Category.assoc, this]
  simp only [Preadditive.sum_comp, Linear.smul_comp, map_sum, map_smul, smul_eq_mul,
    Category.assoc]
  exact Finset.sum_congr rfl fun m _ => mul_comm _ _

/-- **`U` is a projective representation**: with `λ_g = χ_1(γ_g) = tr_{Hom(1,ρρ)} γ_g ≠ 0`,
the normalised matrices `λ_g U(g)` (the matrices of `(γ'_g)⁻¹`) multiply exactly as `K`:
`(λ_g U(g)) (λ_{g'} U(g')) = λ_{gg'} U(gg')`. -/
theorem Uc_mul (g g' : {c : ι // c ≠ X}) (w l : J) :
    ∑ m, (E.trH R.unit (E.gam h hpt g) * Uc B h hpt g w m) *
        (E.trH R.unit (E.gam h hpt g') * Uc B h hpt g' m l) =
      E.trH R.unit (E.gam h hpt (E.mu h hpt g g')) * Uc B h hpt (E.mu h hpt g g') w l := by
  set a := E.trH R.unit (E.gam h hpt g)
  set b := E.trH R.unit (E.gam h hpt g')
  set c := E.trH R.unit (E.gam h hpt (E.mu h hpt g g'))
  have ha : a ≠ 0 := E.trH_unit_gam_ne_zero h hpt g
  have hb : b ≠ 0 := E.trH_unit_gam_ne_zero h hpt g'
  have hc : c ≠ 0 := E.trH_unit_gam_ne_zero h hpt _
  have hcomp : E.gam h hpt g ≫ E.gam h hpt g' = (a * b * c⁻¹) • E.gam h hpt (E.mu h hpt g g') := by
    have := E.gamN_comp h hpt g g'
    simp only [gamN, Linear.smul_comp, Linear.comp_smul, smul_smul] at this
    calc E.gam h hpt g ≫ E.gam h hpt g'
        = (a * b) • ((b⁻¹ * a⁻¹) • (E.gam h hpt g ≫ E.gam h hpt g')) := by
          rw [smul_smul, show a * b * (b⁻¹ * a⁻¹) = 1 by field_simp, one_smul]
      _ = _ := by rw [this, smul_smul]
  have hinv : inv (E.gam h hpt g') ≫ inv (E.gam h hpt g) =
      (a * b * c⁻¹)⁻¹ • inv (E.gam h hpt (E.mu h hpt g g')) := by
    rw [← IsIso.inv_comp]
    apply IsIso.inv_eq_of_hom_inv_id
    rw [hcomp, Linear.smul_comp, Linear.comp_smul, smul_smul, IsIso.hom_inv_id,
      mul_inv_cancel₀ (mul_ne_zero (mul_ne_zero ha hb) (inv_ne_zero hc)), one_smul]
  have key := matrix_comp B (inv (E.gam h hpt g)) (inv (E.gam h hpt g')) w l
  rw [← Category.assoc (inv (E.gam h hpt g')), hinv, Linear.smul_comp, Linear.comp_smul,
    map_smul, smul_eq_mul] at key
  simp only [Uc_eq]
  calc ∑ m, (a * E.scS X (B.t m ≫ inv (E.gam h hpt g) ≫ B.p w)) *
        (b * E.scS X (B.t l ≫ inv (E.gam h hpt g') ≫ B.p m))
      = a * b * ∑ m, E.scS X (B.t m ≫ inv (E.gam h hpt g) ≫ B.p w) *
          E.scS X (B.t l ≫ inv (E.gam h hpt g') ≫ B.p m) := by
        rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun m _ => by ring
    _ = _ := by
        rw [key]
        field_simp

include B in
/-- `|J| = κ`: any fusion basis has exactly `κ = N_{ρρ}^ρ` multiplicity vectors. -/
theorem card_J : (Fintype.card J : ℂ) = (R.N X X X : ℂ) := by
  rw [← Module.finrank_eq_card_basis (tBasis B), ← E.mult X X X]

/-- **`U(1)` is scalar**: `U(1) = χ_1(γ_1)⁻¹ · I`. -/
theorem Uc_unit (w l : J) :
    Uc B h hpt (uK h) w l = (E.trH R.unit (E.gam h hpt (uK h)))⁻¹ * if l = w then 1 else 0 := by
  have ha := E.trH_unit_gam_ne_zero h hpt (uK h)
  set c := E.trH R.unit (E.gam h hpt (uK h)) with hc
  have hg : E.gam h hpt (uK h) = c • 𝟙 _ := by
    have := E.gamN_unit h hpt
    rw [gamN] at this
    calc E.gam h hpt (uK h) = c • (c⁻¹ • E.gam h hpt (uK h)) := by
          rw [smul_smul, mul_inv_cancel₀ ha, one_smul]
      _ = _ := by rw [this]
  have hi : inv (E.gam h hpt (uK h)) = c⁻¹ • 𝟙 _ := by
    apply IsIso.inv_eq_of_hom_inv_id
    rw [hg, Linear.smul_comp, Linear.comp_smul, smul_smul, Category.id_comp,
      mul_inv_cancel₀ ha, one_smul]
  rw [Uc_eq, hi, Linear.smul_comp, Linear.comp_smul, map_smul, smul_eq_mul, Category.id_comp,
    B.tp]
  split_ifs <;> simp [scS_one]

/-- `tr U(1) = κ / χ_1(γ_1)`. -/
theorem trace_Uc_unit :
    ∑ w, Uc B h hpt (uK h) w w = (E.trH R.unit (E.gam h hpt (uK h)))⁻¹ * (R.N X X X : ℂ) := by
  simp only [Uc_unit, ↓reduceIte, mul_one, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  rw [card_J B, mul_comm]

/-- Every element of `K` has a right inverse for `mu`. -/
theorem exists_mu_inv (g : {c : ι // c ≠ X}) : ∃ g', E.mu h hpt g g' = uK h :=
  Finite.surjective_of_injective (E.mu_injective h hpt g) (uK h)

theorem mu_unit_right (g : {c : ι // c ≠ X}) : E.mu h hpt g (uK h) = g :=
  E.mu_eq_of_N h hpt (by simp [uK, R.unit_right])

/-- **`tr U(g) = 0` for `g ≠ 1`** (when `d` is irrational, as in the budget setting): Izumi's
`T ≅ (κ/N)·reg` read on the mixed matrix `U(g) = F^{ρgρ}_ρ`. -/
theorem trace_Uc_ne_unit (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (g : {c : ι // c ≠ X}) (hg : g ≠ uK h) : ∑ w, Uc B h hpt g w w = 0 := by
  obtain ⟨g', hg'⟩ := exists_mu_inv (E := E) h hpt g
  have hne : g' ≠ uK h := by
    rintro rfl; rw [mu_unit_right] at hg'; exact hg hg'
  have ha := E.trH_unit_gam_ne_zero h hpt g
  have hi : inv (E.gam h hpt g) = (E.trH R.unit (E.gam h hpt g))⁻¹ • E.gamN h hpt g' := by
    apply IsIso.inv_eq_of_hom_inv_id
    have := E.gamN_comp h hpt g g'
    rw [hg', gamN_unit] at this
    have hgN : E.gamN h hpt g = (E.trH R.unit (E.gam h hpt g))⁻¹ • E.gam h hpt g := rfl
    rw [Linear.comp_smul, ← this, hgN, Linear.smul_comp]
  rw [trace_Uc, hi, trH_smul, E.trace_U_eq h hpt hirr]
  simp [hne]

/-- **Contracted all-`ρ` pentagon** (trace of (19) over `w = ℓ`). In the budget setting
(`d` irrational) the whole group-channel correction collapses to the unit channel:
`∑_ℓ ∑_{αβγ} L_{αβ;ij} L_{γℓ;βℓ} L_{uv;αγ} + (κ / χ_1(γ_1)) Q_{1;ij} R_{uv;1}
  = ∑_{ℓ,η} L_{uη;jℓ} L_{vℓ;iη}`. -/
theorem pentagon_contracted (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (i j u v : J) :
    ∑ l, ∑ a, ∑ b, ∑ c, Lc B a b i j * Lc B c l b l * Lc B u v a c +
        (E.trH R.unit (E.gam h hpt (uK h)))⁻¹ * (R.N X X X : ℂ) *
          (Qc B h hpt (uK h) i j * Rc B h hpt u v (uK h)) =
      ∑ l, ∑ b, Lc B u b j l * Lc B v l i b := by
  have hsum := Finset.sum_congr rfl fun l (_ : l ∈ Finset.univ) =>
    all_rho_pentagon B h hpt i j l u v l
  rw [Finset.sum_add_distrib] at hsum
  rw [← hsum]
  congr 1
  rw [Finset.sum_comm]
  have : ∀ g, ∑ l, Qc B h hpt g i j * Uc B h hpt g l l * Rc B h hpt u v g =
      Qc B h hpt g i j * Rc B h hpt u v g * ∑ l, Uc B h hpt g l l := by
    intro g; rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun l _ => by ring
  simp only [this]
  rw [Finset.sum_eq_single (uK h) (fun g _ hg => by rw [trace_Uc_ne_unit B h hpt hirr g hg,
    mul_zero]) (by simp), trace_Uc_unit]
  ring

end Coeffs

end SphericalRealization

end AutoTQFT
