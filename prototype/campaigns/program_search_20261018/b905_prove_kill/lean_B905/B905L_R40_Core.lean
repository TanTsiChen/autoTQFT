import Mathlib

/-!
# Round 40: the diagonal bound for `N(A1²⁴)` — generic combinatorial core

Vectors `x : ι → V4` with `V4 = 𝔽₂²` (the Klein four-group, i.e. `Q₈` modulo its centre).
The *support vector* `sv x : ι → 𝔽₂` has a `1` exactly where `x` is nonzero; it is a quadratic map
with polar form `om x y` (coordinatewise `dt`).

Main result (`finrank_le_finrank_Dsp_add`): for every subspace `X`, if every nonzero vector of
`Dsp X = span (sv '' X)` has weight at least `w₀ > 0`, then
`dim X ≤ dim (Dsp X) + |ι| / w₀`.

Proof outline:
* a *reduction* step reduces to the case `Reduced X` (the polar vectors `om x y` span `Dsp X`);
* for reduced `X`, with `L = (Dsp X)^⊥` and `φ(T) = rank(X|_T) + dim L_T - |T|`, an *ear* step
  (`phi_ear`) and a *split* step (`phi_split_le`) show that `φ(univ)` is at most the number of
  pairwise disjoint nonzero vectors of `Dsp X` (`main_family`).
-/

open Module Finset

namespace B905.R40

/-- The Klein four-group `𝔽₂²`. -/
abbrev V4 := ZMod 2 × ZMod 2

/-- The anisotropic quadratic form on `V4`: `qv u = 1` iff `u ≠ 0`. -/
def qv (u : V4) : ZMod 2 := u.1 + u.2 + u.1 * u.2

/-- The polar (symplectic) form of `qv`. -/
def dt (u v : V4) : ZMod 2 := u.1 * v.2 + u.2 * v.1

lemma qv_add (u v : V4) : qv (u + v) = qv u + qv v + dt u v := by revert u v; decide
lemma qv_eq_zero_iff (u : V4) : qv u = 0 ↔ u = 0 := by revert u; decide
lemma qv_zero : qv 0 = 0 := by decide
lemma dt_self (u : V4) : dt u u = 0 := by revert u; decide
lemma dt_comm (u v : V4) : dt u v = dt v u := by revert u v; decide
lemma dt_add_left (u v w : V4) : dt (u + v) w = dt u w + dt v w := by revert u v w; decide
lemma dt_add_right (u v w : V4) : dt u (v + w) = dt u v + dt u w := by revert u v w; decide
lemma dt_zero_left (u : V4) : dt 0 u = 0 := by revert u; decide
lemma dt_zero_right (u : V4) : dt u 0 = 0 := by revert u; decide
lemma dt_smul_left (c : ZMod 2) (u v : V4) : dt (c • u) v = c * dt u v := by revert c u v; decide
lemma dt_smul_right (c : ZMod 2) (u v : V4) : dt u (c • v) = c * dt u v := by
  revert c u v; decide
lemma dt_e1 (u : V4) : dt u (1, 0) = u.2 := by revert u; decide
lemma dt_e2 (u : V4) : dt u (0, 1) = u.1 := by revert u; decide
lemma qv_smul (c : ZMod 2) (u : V4) : qv (c • u) = c * qv u := by revert c u; decide

variable {ι : Type*}

/-- Support vector. -/
def sv (x : ι → V4) : ι → ZMod 2 := fun i => qv (x i)

/-- Polar vector. -/
def om (x y : ι → V4) : ι → ZMod 2 := fun i => dt (x i) (y i)

lemma sv_add (x y : ι → V4) : sv (x + y) = sv x + sv y + om x y := by
  funext i; exact qv_add _ _

lemma sv_zero : sv (0 : ι → V4) = 0 := by funext i; exact qv_zero

lemma sv_smul (c : ZMod 2) (x : ι → V4) : sv (c • x) = c • sv x := by
  funext i; exact qv_smul _ _

lemma sv_eq_zero_iff (x : ι → V4) : sv x = 0 ↔ x = 0 := by
  constructor
  · intro h; funext i; exact (qv_eq_zero_iff _).1 (congrFun h i)
  · rintro rfl; exact sv_zero

lemma sv_apply_eq_zero_iff (x : ι → V4) (i : ι) : sv x i = 0 ↔ x i = 0 := qv_eq_zero_iff _

lemma om_self (x : ι → V4) : om x x = 0 := by funext i; exact dt_self _

lemma om_eq (x y : ι → V4) : om x y = sv (x + y) + sv x + sv y := by
  rw [sv_add]; funext i; simp only [Pi.add_apply]
  generalize sv x i = a; generalize sv y i = b; generalize om x y i = c
  revert a b c; decide

/-- Vectors supported in `T`. -/
def supSub (M : Type*) [AddCommGroup M] [Module (ZMod 2) M] (T : Finset ι) :
    Submodule (ZMod 2) (ι → M) where
  carrier := {v | ∀ i, i ∉ T → v i = 0}
  add_mem' ha hb i hi := by simp [ha i hi, hb i hi]
  zero_mem' i _ := rfl
  smul_mem' c v hv i hi := by simp [hv i hi]

lemma mem_supSub {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] (T : Finset ι) (v : ι → M) :
    v ∈ supSub M T ↔ ∀ i, i ∉ T → v i = 0 := Iff.rfl


/-! ### Restriction to a set of coordinates -/

variable [DecidableEq ι]

/-- Restriction to `T` (zero outside `T`). -/
def res {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] (T : Finset ι) :
    (ι → M) →ₗ[ZMod 2] (ι → M) where
  toFun x i := if i ∈ T then x i else 0
  map_add' x y := by funext i; by_cases h : i ∈ T <;> simp [h]
  map_smul' c x := by funext i; by_cases h : i ∈ T <;> simp [h]

lemma res_apply {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] (T : Finset ι) (x : ι → M)
    (i : ι) : res T x i = if i ∈ T then x i else 0 := rfl

lemma sv_res (T : Finset ι) (x : ι → V4) : sv (res T x) = res T (sv x) := by
  funext i; simp only [sv, res_apply]; split_ifs <;> simp [qv_zero]


/-- Linear equivalence between vectors supported in `T` and functions on `T`. -/
def supEquiv (M : Type*) [AddCommGroup M] [Module (ZMod 2) M] (T : Finset ι) :
    supSub M T ≃ₗ[ZMod 2] (T → M) where
  toFun v i := v.1 i
  invFun f := ⟨fun i => if h : i ∈ T then f ⟨i, h⟩ else 0, by
    intro i hi; simp [hi]⟩
  left_inv v := by
    ext i
    by_cases h : i ∈ T
    · simp [h]
    · simp [h, v.2 i h]
  right_inv f := by funext i; simp [i.2]
  map_add' v w := rfl
  map_smul' c v := rfl

variable [Fintype ι]

omit [Fintype ι] in
lemma finrank_supSub (M : Type*) [AddCommGroup M] [Module (ZMod 2) M] [Module.Free (ZMod 2) M]
    [Module.Finite (ZMod 2) M] (T : Finset ι) :
    finrank (ZMod 2) (supSub M T) = T.card * finrank (ZMod 2) M := by
  rw [LinearEquiv.finrank_eq (supEquiv M T), Module.finrank_pi_fintype]
  simp

lemma finrank_V4 : finrank (ZMod 2) V4 = 2 := by
  rw [Module.finrank_prod, Module.finrank_self]

/-! ### The dot product and the codes `Dsp X`, `Lsp X = (Dsp X)^⊥` -/

/-- The dot product on `𝔽₂^ι` as a bilinear form. -/
def dotB : LinearMap.BilinForm (ZMod 2) (ι → ZMod 2) :=
  LinearMap.mk₂ (ZMod 2) (fun v w => v ⬝ᵥ w) (fun _ _ _ => add_dotProduct _ _ _)
    (fun _ _ _ => smul_dotProduct _ _ _) (fun _ _ _ => dotProduct_add _ _ _)
    (fun _ _ _ => dotProduct_smul _ _ _)

omit [DecidableEq ι] in
lemma dotB_apply (v w : ι → ZMod 2) : dotB v w = v ⬝ᵥ w := rfl

omit [DecidableEq ι] in
lemma dotB_isRefl : (dotB : LinearMap.BilinForm (ZMod 2) (ι → ZMod 2)).IsRefl := by
  intro v w h; rw [dotB_apply] at *; rwa [dotProduct_comm]

lemma dotB_sepLeft (v : ι → ZMod 2) (hv : ∀ w, dotB v w = 0) : v = 0 := by
  funext i
  have := hv (Pi.single i 1)
  rwa [dotB_apply, dotProduct_single, mul_one] at this

lemma dotB_nondeg : (dotB : LinearMap.BilinForm (ZMod 2) (ι → ZMod 2)).Nondegenerate :=
  (dotB_isRefl.nondegenerate_iff_separatingLeft).2 dotB_sepLeft

lemma dotB_orthogonal_top' :
    (dotB : LinearMap.BilinForm (ZMod 2) (ι → ZMod 2)).orthogonal ⊤ = ⊥ := by
  rw [eq_bot_iff]; intro v hv
  rw [Submodule.mem_bot]
  apply dotB_sepLeft
  intro w
  have := (LinearMap.BilinForm.mem_orthogonal_iff.1 hv) w Submodule.mem_top
  exact dotB_isRefl _ _ this

lemma finrank_add_finrank_dotB_orth (W : Submodule (ZMod 2) (ι → ZMod 2)) :
    finrank (ZMod 2) W + finrank (ZMod 2) (dotB.orthogonal W) = Fintype.card ι := by
  have h := LinearMap.BilinForm.finrank_add_finrank_orthogonal dotB_isRefl W
  rwa [dotB_orthogonal_top', inf_bot_eq, finrank_bot, add_zero, Module.finrank_pi] at h

/-- The span of the support vectors. -/
def Dsp (X : Submodule (ZMod 2) (ι → V4)) : Submodule (ZMod 2) (ι → ZMod 2) :=
  Submodule.span (ZMod 2) (sv '' (X : Set (ι → V4)))

/-- Its orthogonal ("relations"). -/
def Lsp (X : Submodule (ZMod 2) (ι → V4)) : Submodule (ZMod 2) (ι → ZMod 2) :=
  dotB.orthogonal (Dsp X)

variable {X : Submodule (ZMod 2) (ι → V4)}

omit [DecidableEq ι] [Fintype ι] in
lemma sv_mem_Dsp {x : ι → V4} (hx : x ∈ X) : sv x ∈ Dsp X :=
  Submodule.subset_span ⟨x, hx, rfl⟩

omit [DecidableEq ι] [Fintype ι] in
lemma om_mem_Dsp {x y : ι → V4} (hx : x ∈ X) (hy : y ∈ X) : om x y ∈ Dsp X := by
  rw [om_eq]
  exact add_mem (add_mem (sv_mem_Dsp (X.add_mem hx hy)) (sv_mem_Dsp hx)) (sv_mem_Dsp hy)

omit [DecidableEq ι] in
lemma mem_Lsp {v : ι → ZMod 2} : v ∈ Lsp X ↔ ∀ x ∈ X, v ⬝ᵥ sv x = 0 := by
  constructor
  · intro h x hx
    have := (LinearMap.BilinForm.mem_orthogonal_iff.1 h) _ (sv_mem_Dsp hx)
    change dotB _ _ = 0 at this
    rwa [dotB_apply, dotProduct_comm] at this
  · intro h
    show v ∈ dotB.orthogonal _
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro d hd
    change dotB d v = 0
    rw [dotB_apply]
    induction hd using Submodule.span_induction with
    | mem z hz => obtain ⟨x, hx, rfl⟩ := hz; rw [dotProduct_comm]; exact h x hx
    | zero => simp
    | add a b _ _ ha hb => rw [add_dotProduct, ha, hb, add_zero]
    | smul c a _ ha => rw [smul_dotProduct, ha, smul_zero]

omit [DecidableEq ι] in
lemma Lsp_dot_om {v : ι → ZMod 2} (hv : v ∈ Lsp X) {x y : ι → V4} (hx : x ∈ X) (hy : y ∈ X) :
    v ⬝ᵥ om x y = 0 := by
  rw [om_eq, dotProduct_add, dotProduct_add, mem_Lsp.1 hv _ (X.add_mem hx hy), mem_Lsp.1 hv _ hx,
    mem_Lsp.1 hv _ hy]
  simp

lemma finrank_Dsp_add_Lsp : finrank (ZMod 2) (Dsp X) + finrank (ZMod 2) (Lsp X) = Fintype.card ι :=
  finrank_add_finrank_dotB_orth _

lemma orth_Lsp : dotB.orthogonal (Lsp X) = Dsp X :=
  LinearMap.BilinForm.orthogonal_orthogonal dotB_nondeg dotB_isRefl _

/-! ### The potential `phi` -/

/-- Relations supported in `T`. -/
def LT (X : Submodule (ZMod 2) (ι → V4)) (T : Finset ι) : Submodule (ZMod 2) (ι → ZMod 2) :=
  Lsp X ⊓ supSub (ZMod 2) T

/-- Elements of `X` vanishing on `T`. -/
def KT (X : Submodule (ZMod 2) (ι → V4)) (T : Finset ι) : Submodule (ZMod 2) (ι → V4) :=
  X ⊓ LinearMap.ker (res T : (ι → V4) →ₗ[ZMod 2] (ι → V4))

/-- Rank of the restriction of `X` to `T`. -/
noncomputable def rk (X : Submodule (ZMod 2) (ι → V4)) (T : Finset ι) : ℕ :=
  finrank (ZMod 2) (X.map (res T))

/-- The potential `φ(T) = rank(X|_T) + dim L_T - |T|`. -/
noncomputable def phi (X : Submodule (ZMod 2) (ι → V4)) (T : Finset ι) : ℤ :=
  (rk X T : ℤ) + finrank (ZMod 2) (LT X T) - T.card

/-- `X` is reduced: a vector orthogonal to all polar vectors is orthogonal to all support
vectors. -/
def Reduced (X : Submodule (ZMod 2) (ι → V4)) : Prop :=
  ∀ w : ι → ZMod 2, (∀ x ∈ X, ∀ y ∈ X, w ⬝ᵥ om x y = 0) → w ∈ Lsp X

/-- The relations split along `T`. -/
def Split (X : Submodule (ZMod 2) (ι → V4)) (T : Finset ι) : Prop :=
  ∀ v ∈ Lsp X, res T v ∈ Lsp X

/-- Hamming weight. -/
def wt (d : ι → ZMod 2) : ℕ := (univ.filter (fun i => d i ≠ 0)).card

/-- A family of pairwise disjoint nonzero vectors of `Dsp X` supported in `T`. -/
def DisjFam (X : Submodule (ZMod 2) (ι → V4)) (T : Finset ι) (F : Finset (ι → ZMod 2)) : Prop :=
  (∀ d ∈ F, d ∈ Dsp X ∧ d ≠ 0 ∧ d ∈ supSub (ZMod 2) T) ∧
  (∀ d ∈ F, ∀ e ∈ F, d ≠ e → ∀ i, d i = 0 ∨ e i = 0)

lemma zmod2_eq_one {a : ZMod 2} (h : a ≠ 0) : a = 1 := by revert a h; decide

lemma finrank_map_add_inf_ker' {M N : Type*} [AddCommGroup M] [Module (ZMod 2) M]
    [FiniteDimensional (ZMod 2) M] [AddCommGroup N] [Module (ZMod 2) N] (f : M →ₗ[ZMod 2] N)
    (Y : Submodule (ZMod 2) M) :
    finrank (ZMod 2) (Y.map f) + finrank (ZMod 2) (Y ⊓ LinearMap.ker f : Submodule _ _) =
      finrank (ZMod 2) Y := by
  have h := LinearMap.finrank_range_add_finrank_ker (f.domRestrict Y)
  rw [LinearMap.range_domRestrict, LinearMap.ker_domRestrict] at h
  rw [← Submodule.map_comap_subtype, Submodule.finrank_map_subtype_eq]
  exact h

omit [Fintype ι] in
lemma res_mem_supSub {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] (T : Finset ι)
    (v : ι → M) : res T v ∈ supSub M T := by
  intro i hi; simp [res_apply, hi]

omit [Fintype ι] in
lemma res_eq_self {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] {T : Finset ι}
    {v : ι → M} (hv : v ∈ supSub M T) : res T v = v := by
  funext i; by_cases hi : i ∈ T
  · simp [res_apply, hi]
  · simp [res_apply, hi, hv i hi]

omit [Fintype ι] in
lemma res_split {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] {T T' : Finset ι}
    (h : T' ⊆ T) (v : ι → M) : res T v = res T' v + res (T \ T') v := by
  funext i
  by_cases h1 : i ∈ T'
  · simp [res_apply, h1, h h1]
  · by_cases h2 : i ∈ T <;> simp [res_apply, h1, h2]

omit [Fintype ι] in
lemma res_res_of_subset {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] {T T' : Finset ι}
    (h : T' ⊆ T) (v : ι → M) : res T' (res T v) = res T' v := by
  funext i; by_cases h1 : i ∈ T'
  · simp [res_apply, h1, h h1]
  · simp [res_apply, h1]

lemma dot_res (T : Finset ι) (a b : ι → ZMod 2) : res T a ⬝ᵥ b = a ⬝ᵥ res T b := by
  simp only [dotProduct, res_apply]
  apply Finset.sum_congr rfl; intro i _; split_ifs <;> simp

lemma finrank_le_of_le_supSub {M : Type*} [AddCommGroup M] [Module (ZMod 2) M]
    [Module.Free (ZMod 2) M] [Module.Finite (ZMod 2) M] {T : Finset ι}
    {W : Submodule (ZMod 2) (ι → M)} (h : W ≤ supSub M T) :
    finrank (ZMod 2) W ≤ T.card * finrank (ZMod 2) M := by
  rw [← finrank_supSub M T]; exact Submodule.finrank_mono h

omit [Fintype ι] in
lemma map_res_le (T : Finset ι) : X.map (res T) ≤ supSub V4 T := by
  rintro _ ⟨x, _, rfl⟩; exact res_mem_supSub T x

lemma rk_le (T : Finset ι) : rk X T ≤ 2 * T.card := by
  have := finrank_le_of_le_supSub (map_res_le (X := X) T)
  rw [finrank_V4] at this; unfold rk; linarith

lemma finrank_LT_le (T : Finset ι) : finrank (ZMod 2) (LT X T) ≤ T.card := by
  have := finrank_le_of_le_supSub (M := ZMod 2) (W := LT X T) inf_le_right
  rwa [Module.finrank_self, mul_one] at this

omit [Fintype ι] in
lemma exists_of_rk_pos {T : Finset ι} (h : 0 < rk X T) : ∃ x ∈ X, res T x ≠ 0 := by
  by_contra hc
  push_neg at hc
  have : X.map (res T) = ⊥ := by
    rw [eq_bot_iff]; rintro _ ⟨x, hx, rfl⟩; exact (Submodule.mem_bot _).2 (hc x hx)
  unfold rk at h; rw [this, finrank_bot] at h; exact lt_irrefl _ h

lemma rk_add_KT (T : Finset ι) : rk X T + finrank (ZMod 2) (KT X T) = finrank (ZMod 2) X :=
  finrank_map_add_inf_ker' _ _

lemma phi_empty : phi X ∅ = 0 := by
  have h1 := rk_le (X := X) ∅
  have h2 := finrank_LT_le (X := X) ∅
  simp only [card_empty, mul_zero, nonpos_iff_eq_zero] at h1 h2
  unfold phi; rw [h1, h2]; simp

lemma phi_singleton_le (p : ι) : phi X {p} ≤ 1 := by
  have h1 := rk_le (X := X) {p}
  have h2 := finrank_LT_le (X := X) {p}
  simp only [card_singleton, mul_one] at h1 h2
  unfold phi
  simp only [card_singleton, Nat.cast_one]
  rcases Nat.eq_zero_or_pos (rk X {p}) with h0 | hpos
  · rw [h0]; omega
  · obtain ⟨x, hx, hne⟩ := exists_of_rk_pos hpos
    have hxp : x p ≠ 0 := by
      intro h; apply hne; funext i
      by_cases hi : i = p
      · subst hi; simp [res_apply, h]
      · simp [res_apply, hi]
    have hLT : LT X {p} = ⊥ := by
      rw [eq_bot_iff]; intro u hu
      rw [Submodule.mem_bot]
      have hu1 := mem_Lsp.1 hu.1 x hx
      have hu2 : ∀ i, i ≠ p → u i = 0 := fun i hi => hu.2 i (by simpa using hi)
      have : u ⬝ᵥ sv x = u p * sv x p := by
        rw [dotProduct, Finset.sum_eq_single p]
        · intro i _ hi; rw [hu2 i hi, zero_mul]
        · simp
      rw [this, show sv x p = 1 from zmod2_eq_one (by rwa [Ne, sv_apply_eq_zero_iff]),
        mul_one] at hu1
      funext i; by_cases hi : i = p
      · subst hi; exact hu1
      · exact hu2 i hi
    rw [hLT, finrank_bot]; omega

lemma phi_split_le {T T' : Finset ι} (hs : Split X T') (hT : T' ⊆ T) :
    phi X T ≤ phi X T' + phi X (T \ T') := by
  have hrk : rk X T ≤ rk X T' + rk X (T \ T') := by
    unfold rk
    refine le_trans (Submodule.finrank_mono ?_) (Submodule.finrank_add_le_finrank_add_finrank _ _)
    rintro _ ⟨x, hx, rfl⟩
    rw [res_split hT]
    exact Submodule.add_mem_sup ⟨x, hx, rfl⟩ ⟨x, hx, rfl⟩
  have hL : finrank (ZMod 2) (LT X T) ≤ finrank (ZMod 2) (LT X T') +
      finrank (ZMod 2) (LT X (T \ T')) := by
    refine le_trans (Submodule.finrank_mono ?_) (Submodule.finrank_add_le_finrank_add_finrank _ _)
    intro u hu
    have hu' : u = res T' u + res (T \ T') u := by
      rw [← res_split hT, res_eq_self hu.2]
    have h1 : res T' u ∈ Lsp X := hs u hu.1
    have h2 : res (T \ T') u ∈ Lsp X := by
      have : res (T \ T') u = u - res T' u := by
        rw [eq_sub_iff_add_eq, add_comm]; exact hu'.symm
      rw [this]; exact sub_mem hu.1 h1
    rw [hu']
    exact Submodule.add_mem_sup ⟨h1, res_mem_supSub _ _⟩ ⟨h2, res_mem_supSub _ _⟩
  have hc := Finset.card_sdiff_add_card_eq_card hT
  unfold phi
  push_cast [← hc]
  push_cast at hrk hL
  linarith

lemma split_sdiff {T T' : Finset ι} (hT : Split X T) (hT' : Split X T') :
    Split X (T \ T') := by
  intro v hv
  have : res (T \ T') v = res T v - res T' (res T v) := by
    funext i
    by_cases h1 : i ∈ T <;> by_cases h2 : i ∈ T' <;> simp [res_apply, h1, h2]
  rw [this]; exact sub_mem (hT v hv) (hT' _ (hT v hv))

lemma exists_word {T : Finset ι} (hs : Split X T) (h : 1 ≤ phi X T) :
    ∃ d ∈ Dsp X, d ≠ 0 ∧ d ∈ supSub (ZMod 2) T := by
  have h2 := finrank_LT_le (X := X) T
  have hpos : 0 < rk X T := by unfold phi at h; omega
  obtain ⟨x, hx, hne⟩ := exists_of_rk_pos hpos
  refine ⟨res T (sv x), ?_, ?_, res_mem_supSub _ _⟩
  · rw [← orth_Lsp, LinearMap.BilinForm.mem_orthogonal_iff]
    intro n hn
    change dotB n _ = 0
    rw [dotB_apply, ← dot_res]
    exact mem_Lsp.1 (hs n hn) x hx
  · rw [← sv_res, Ne, sv_eq_zero_iff]; exact hne

/-! ### The ear step -/

/-- The symplectic form on the coordinates `E`. -/
def omE (E : Finset ι) : LinearMap.BilinForm (ZMod 2) (ι → V4) :=
  LinearMap.mk₂ (ZMod 2) (fun a b => ∑ i ∈ E, dt (a i) (b i))
    (fun a a' b => by simp only [Pi.add_apply, dt_add_left, Finset.sum_add_distrib])
    (fun c a b => by simp only [Pi.smul_apply, dt_smul_left, smul_eq_mul, Finset.mul_sum])
    (fun a b b' => by simp only [Pi.add_apply, dt_add_right, Finset.sum_add_distrib])
    (fun c a b => by simp only [Pi.smul_apply, dt_smul_right, smul_eq_mul, Finset.mul_sum])

omit [DecidableEq ι] [Fintype ι] in
lemma omE_apply (E : Finset ι) (a b : ι → V4) : omE E a b = ∑ i ∈ E, dt (a i) (b i) := rfl

omit [DecidableEq ι] [Fintype ι] in
lemma omE_comm (E : Finset ι) (a b : ι → V4) : omE E a b = omE E b a := by
  simp only [omE_apply, dt_comm]

omit [DecidableEq ι] [Fintype ι] in
lemma omE_self (E : Finset ι) (a : ι → V4) : omE E a a = 0 := by
  simp only [omE_apply, dt_self, Finset.sum_const_zero]

omit [Fintype ι] in
lemma omE_res (E : Finset ι) (a b : ι → V4) : omE E (res E a) (res E b) = omE E a b := by
  simp only [omE_apply]
  exact Finset.sum_congr rfl fun i hi => by simp [res_apply, hi]

/-- Isotropic subspaces supported in `E` have dimension at most `|E|`. -/
lemma iso_bound (E : Finset ι) (W : Submodule (ZMod 2) (ι → V4)) (hW : W ≤ supSub V4 E)
    (hiso : ∀ a ∈ W, ∀ b ∈ W, omE E a b = 0) : finrank (ZMod 2) W ≤ E.card := by
  have hrefl : (omE E).IsRefl := fun a b h => by rw [omE_comm]; exact h
  have h := LinearMap.BilinForm.finrank_add_finrank_orthogonal hrefl W
  have hinf : W ⊓ (omE E).orthogonal ⊤ = ⊥ := by
    rw [eq_bot_iff]
    rintro a ⟨haW, hao⟩
    rw [Submodule.mem_bot]
    have hao' : ∀ b, omE E b a = 0 := fun b =>
      (LinearMap.BilinForm.mem_orthogonal_iff.1 hao) b Submodule.mem_top
    funext i
    by_cases hi : i ∈ E
    · have h1 := hao' (Pi.single i (1, 0))
      have h2 := hao' (Pi.single i (0, 1))
      rw [omE_apply, Finset.sum_eq_single i (fun j _ hj => by simp [hj, dt_zero_left])
        (fun h => absurd hi h)] at h1 h2
      simp only [Pi.single_eq_same] at h1 h2
      rw [dt_comm, dt_e1] at h1
      rw [dt_comm, dt_e2] at h2
      exact Prod.ext h2 h1
    · exact hW haW i hi
  set Z := supSub V4 (univ \ E)
  have hsup : W ⊔ Z ≤ (omE E).orthogonal W := by
    apply sup_le
    · intro a ha
      exact LinearMap.BilinForm.mem_orthogonal_iff.2 fun n hn => hiso n hn a ha
    · intro m hm
      refine LinearMap.BilinForm.mem_orthogonal_iff.2 fun n _ => ?_
      change omE E n m = 0
      rw [omE_apply]
      refine Finset.sum_eq_zero fun i hi => ?_
      rw [hm i (fun h => (Finset.mem_sdiff.1 h).2 hi), dt_zero_right]
  have hWZ : W ⊓ Z = ⊥ := by
    rw [eq_bot_iff]
    rintro a ⟨haW, haZ⟩
    rw [Submodule.mem_bot]
    funext i
    by_cases hi : i ∈ E
    · exact haZ i (fun h => (Finset.mem_sdiff.1 h).2 hi)
    · exact hW haW i hi
  have h3 := Submodule.finrank_sup_add_finrank_inf_eq W Z
  rw [hWZ, finrank_bot] at h3
  have h4 := Submodule.finrank_mono hsup
  have h5 : finrank (ZMod 2) Z = (univ \ E).card * 2 := by
    rw [finrank_supSub, finrank_V4]
  have h6 := Finset.card_sdiff_add_card_eq_card (Finset.subset_univ E)
  have h7 : finrank (ZMod 2) (ι → V4) = Fintype.card ι * 2 := by
    rw [Module.finrank_pi_fintype]; simp
  rw [hinf, finrank_bot, h7] at h
  rw [card_univ] at h6
  omega

/-- The indicator vector of `E`. -/
def ind (E : Finset ι) : ι → ZMod 2 := fun i => if i ∈ E then 1 else 0

lemma vdot_om_eq {T E : Finset ι} {v : ι → ZMod 2} (hvsupp : ∀ i, i ∉ T → i ∉ E → v i = 0)
    (hvE : ∀ i ∈ E, v i = 1) (x y : ι → V4) (hy : ∀ i ∈ T, y i = 0) :
    v ⬝ᵥ om x y = omE E x y := by
  have : ∀ i, v i * om x y i = if i ∈ E then dt (x i) (y i) else 0 := by
    intro i
    by_cases hiE : i ∈ E
    · rw [if_pos hiE, hvE i hiE, one_mul]; rfl
    · rw [if_neg hiE]
      by_cases hiT : i ∈ T
      · simp [om, hy i hiT, dt_zero_right]
      · simp [hvsupp i hiT hiE]
  rw [dotProduct, Finset.sum_congr rfl (fun i _ => this i), Finset.sum_ite_mem, Finset.univ_inter,
    omE_apply]

omit [DecidableEq ι] [Fintype ι] in
lemma vec_add_self (v : ι → ZMod 2) : v + v = 0 := by
  funext i; simp only [Pi.add_apply, Pi.zero_apply]; generalize v i = a; revert a; decide

omit [Fintype ι] in
lemma res_union_eq_zero_iff {M : Type*} [AddCommGroup M] [Module (ZMod 2) M] (T E : Finset ι)
    (x : ι → M) : res (T ∪ E) x = 0 ↔ res T x = 0 ∧ res E x = 0 := by
  constructor
  · intro h
    refine ⟨funext fun i => ?_, funext fun i => ?_⟩ <;> have := congrFun h i
    · by_cases hi : i ∈ T
      · simpa [res_apply, hi] using this
      · simp [res_apply, hi]
    · by_cases hi : i ∈ E
      · simpa [res_apply, hi] using this
      · simp [res_apply, hi]
  · rintro ⟨h1, h2⟩
    funext i
    have a1 := congrFun h1 i
    have a2 := congrFun h2 i
    by_cases hi : i ∈ T
    · simpa [res_apply, hi] using a1
    · by_cases hj : i ∈ E
      · simpa [res_apply, hj] using a2
      · simp [res_apply, hi, hj]

lemma rk_union_eq (T E : Finset ι) :
    rk X (T ∪ E) = rk X T + finrank (ZMod 2) ((KT X T).map (res E)) := by
  have h1 := rk_add_KT (X := X) T
  have h2 := rk_add_KT (X := X) (T ∪ E)
  have h3 := finrank_map_add_inf_ker' (res E : (ι → V4) →ₗ[ZMod 2] (ι → V4)) (KT X T)
  have h4 : KT X T ⊓ LinearMap.ker (res E : (ι → V4) →ₗ[ZMod 2] (ι → V4)) = KT X (T ∪ E) := by
    ext x
    simp only [KT, Submodule.mem_inf, LinearMap.mem_ker, res_union_eq_zero_iff]
    tauto
  rw [h4] at h3
  omega

lemma LT_ear {T A E : Finset ι} {v : ι → ZMod 2} (hv : v ∈ Lsp X) (hTA : T ⊆ A) (hEA : E ⊆ A)
    (hED : Disjoint E T) (hvsupp : ∀ i, i ∉ T → i ∉ E → v i = 0) (hvE : ∀ i ∈ E, v i = 1)
    (hvT : res T v ∉ Lsp X)
    (hmin : ∀ u ∈ LT X A, res T u ∉ Lsp X →
      E.card ≤ (univ.filter (fun i => i ∉ T ∧ u i ≠ 0)).card) :
    finrank (ZMod 2) (LT X (T ∪ E)) ≤ finrank (ZMod 2) (LT X T) + 1 := by
  have hv0 : v ≠ 0 := by rintro rfl; exact hvT (by rw [map_zero]; exact zero_mem _)
  have hle : LT X (T ∪ E) ≤ LT X T ⊔ (ZMod 2 ∙ v) := by
    rintro u ⟨huL, huS⟩
    have huS' : ∀ i, i ∉ T → i ∉ E → u i = 0 := fun i h1 h2 =>
      huS i (by simp [h1, h2])
    have huA : u ∈ LT X A :=
      ⟨huL, fun i hi => huS i (fun h => hi (Finset.union_subset hTA hEA h))⟩
    by_cases hTu : res T u ∈ Lsp X
    · have hsplit : u = res T u + res E u := by
        funext i
        by_cases hiT : i ∈ T
        · have hiE : i ∉ E := fun h => Finset.disjoint_left.1 hED h hiT
          simp [res_apply, hiT, hiE]
        · by_cases hiE : i ∈ E
          · simp [res_apply, hiT, hiE]
          · simp [res_apply, hiT, hiE, huS' i hiT hiE]
      have ha : res E u ∈ Lsp X := by
        have : res E u = u - res T u := by
          rw [eq_sub_iff_add_eq, add_comm]; exact hsplit.symm
        rw [this]; exact sub_mem huL hTu
      by_cases ha0 : res E u = 0
      · rw [hsplit, ha0, add_zero]
        exact Submodule.mem_sup_left ⟨hTu, res_mem_supSub _ _⟩
      · exfalso
        obtain ⟨j, hj⟩ : ∃ j, res E u j ≠ 0 := by
          by_contra h; push_neg at h; exact ha0 (funext h)
        have hjE : j ∈ E := by
          by_contra hjE; simp [res_apply, hjE] at hj
        have hv'L : v + res E u ∈ LT X A := by
          refine ⟨add_mem hv ha, fun i hi => ?_⟩
          have hiT : i ∉ T := fun h => hi (hTA h)
          have hiE : i ∉ E := fun h => hi (hEA h)
          simp [res_apply, hiE, hvsupp i hiT hiE]
        have hv'T : res T (v + res E u) = res T v := by
          rw [map_add, add_eq_left]
          funext i
          by_cases hiT : i ∈ T
          · have hiE : i ∉ E := fun h => Finset.disjoint_left.1 hED h hiT
            simp [res_apply, hiT, hiE]
          · simp [res_apply, hiT]
        have hm := hmin _ hv'L (by rw [hv'T]; exact hvT)
        have hsub : univ.filter (fun i => i ∉ T ∧ (v + res E u) i ≠ 0) ⊂ E := by
          rw [Finset.ssubset_iff_of_subset]
          · refine ⟨j, hjE, ?_⟩
            simp only [mem_filter, mem_univ, true_and, not_and, not_not]
            intro _
            have h1 : res E u j = 1 := zmod2_eq_one hj
            simp only [Pi.add_apply, h1, hvE j hjE]
            decide
          · intro i hi
            simp only [mem_filter, mem_univ, true_and] at hi
            by_contra hiE
            apply hi.2
            simp [res_apply, hiE, hvsupp i hi.1 hiE]
        exact absurd (Finset.card_lt_card hsub) (not_lt.2 hm)
    · have h1 := hmin u huA hTu
      have hsub : univ.filter (fun i => i ∉ T ∧ u i ≠ 0) ⊆ E := by
        intro i hi
        simp only [mem_filter, mem_univ, true_and] at hi
        by_contra hiE
        exact hi.2 (huS' i hi.1 hiE)
      have heq := Finset.eq_of_subset_of_card_le hsub h1
      have huE : ∀ i ∈ E, u i = 1 := by
        intro i hi
        rw [← heq] at hi
        simp only [mem_filter, mem_univ, true_and] at hi
        exact zmod2_eq_one hi.2
      have huv : u + v ∈ LT X T := by
        refine ⟨add_mem huL hv, fun i hi => ?_⟩
        by_cases hiE : i ∈ E
        · simp only [Pi.add_apply, huE i hiE, hvE i hiE]; decide
        · simp [huS' i hi hiE, hvsupp i hi hiE]
      have : u = (u + v) + v := by rw [add_assoc, vec_add_self, add_zero]
      rw [this]
      exact Submodule.add_mem_sup huv (Submodule.mem_span_singleton_self v)
  calc finrank (ZMod 2) (LT X (T ∪ E)) ≤ finrank (ZMod 2) ↥(LT X T ⊔ (ZMod 2 ∙ v)) :=
        Submodule.finrank_mono hle
    _ ≤ finrank (ZMod 2) (LT X T) + finrank (ZMod 2) ↥(ZMod 2 ∙ v) :=
        Submodule.finrank_add_le_finrank_add_finrank _ _
    _ = _ := by rw [finrank_span_singleton hv0]

lemma U_lt (hX : Reduced X) {T E : Finset ι} {v : ι → ZMod 2} (hv : v ∈ Lsp X)
    (hED : Disjoint E T) (hvsupp : ∀ i, i ∉ T → i ∉ E → v i = 0) (hvE : ∀ i ∈ E, v i = 1)
    (hvT : res T v ∉ Lsp X) :
    finrank (ZMod 2) ((KT X T).map (res E)) + 1 ≤ E.card := by
  set U := (KT X T).map (res E)
  have hUsupp : U ≤ supSub V4 E := by rintro _ ⟨y, _, rfl⟩; exact res_mem_supSub _ _
  have hKT : ∀ y ∈ KT X T, y ∈ X ∧ ∀ i ∈ T, y i = 0 := fun y hy =>
    ⟨hy.1, fun i hi => by
      have := congrFun (show res T y = 0 from hy.2) i
      simpa [res_apply, hi] using this⟩
  have hkey : ∀ x ∈ X, ∀ y ∈ KT X T, omE E x y = 0 := fun x hx y hy => by
    rw [← vdot_om_eq hvsupp hvE x y (hKT y hy).2]
    exact Lsp_dot_om hv hx (hKT y hy).1
  have hiso : ∀ a ∈ U, ∀ b ∈ U, omE E a b = 0 := by
    rintro _ ⟨y, hy, rfl⟩ _ ⟨y', hy', rfl⟩
    rw [omE_res]; exact hkey y (hKT y hy).1 y' hy'
  have hle := iso_bound E U hUsupp hiso
  rcases lt_or_eq_of_le hle with hlt | heq
  · omega
  exfalso
  have hall : ∀ x ∈ X, res E x ∈ U := by
    intro x hx
    set U' := U ⊔ (ZMod 2 ∙ res E x)
    have hU'supp : U' ≤ supSub V4 E := by
      apply sup_le hUsupp
      rw [Submodule.span_le, Set.singleton_subset_iff]
      exact res_mem_supSub _ _
    have hax : ∀ b ∈ U, omE E b (res E x) = 0 := by
      rintro _ ⟨y, hy, rfl⟩; rw [omE_res, omE_comm]; exact hkey x hx y hy
    have hiso' : ∀ a ∈ U', ∀ b ∈ U', omE E a b = 0 := by
      intro a ha b hb
      obtain ⟨a1, ha1, a2, ha2, rfl⟩ := Submodule.mem_sup.1 ha
      obtain ⟨b1, hb1, b2, hb2, rfl⟩ := Submodule.mem_sup.1 hb
      obtain ⟨c, rfl⟩ := Submodule.mem_span_singleton.1 ha2
      obtain ⟨d, rfl⟩ := Submodule.mem_span_singleton.1 hb2
      simp only [map_add, map_smul, LinearMap.add_apply, LinearMap.smul_apply, smul_eq_mul,
        hiso a1 ha1 b1 hb1, hax a1 ha1, omE_comm E (res E x) b1, hax b1 hb1, omE_self]
      ring
    have hle' := iso_bound E U' hU'supp hiso'
    have hUU : U = U' := Submodule.eq_of_le_of_finrank_le le_sup_left (by omega)
    rw [hUU]
    exact Submodule.mem_sup_right (Submodule.mem_span_singleton_self _)
  have hind : ind E ∈ Lsp X := by
    apply hX
    intro x hx y hy
    rw [vdot_om_eq (T := ∅) (E := E) (v := ind E) (fun i _ hi => by simp [ind, hi])
      (fun i hi => by simp [ind, hi])
      x y (fun i hi => absurd hi (Finset.notMem_empty i)), ← omE_res]
    exact hiso _ (hall x hx) _ (hall y hy)
  apply hvT
  have : res T v = v + ind E := by
    funext i
    by_cases hiT : i ∈ T
    · have hiE : i ∉ E := fun h => Finset.disjoint_left.1 hED h hiT
      simp [res_apply, ind, hiT, hiE]
    · by_cases hiE : i ∈ E
      · simp only [res_apply, ind, hiT, hiE, if_false, if_true, Pi.add_apply, hvE i hiE]; decide
      · simp [res_apply, ind, hiT, hiE, hvsupp i hiT hiE]
  rw [this]; exact add_mem hv hind

lemma phi_ear (hX : Reduced X) {T A : Finset ι} (hTA : T ⊆ A)
    (hv : ∃ v ∈ LT X A, res T v ∉ Lsp X) :
    ∃ E : Finset ι, E.Nonempty ∧ Disjoint E T ∧ E ⊆ A ∧ phi X (T ∪ E) ≤ phi X T := by
  classical
  let P : ℕ → Prop := fun m => ∃ u ∈ LT X A, res T u ∉ Lsp X ∧
    (univ.filter (fun i => i ∉ T ∧ u i ≠ 0)).card = m
  have hP : ∃ m, P m := by
    obtain ⟨v, hv, hvT⟩ := hv; exact ⟨_, v, hv, hvT, rfl⟩
  obtain ⟨v, hvLA, hvT, hvcard⟩ := Nat.find_spec hP
  set E := univ.filter (fun i => i ∉ T ∧ v i ≠ 0) with hE
  have hmin : ∀ u ∈ LT X A, res T u ∉ Lsp X →
      E.card ≤ (univ.filter (fun i => i ∉ T ∧ u i ≠ 0)).card := fun u hu huT => by
    rw [hvcard]; exact Nat.find_min' hP ⟨u, hu, huT, rfl⟩
  have hED : Disjoint E T := by
    rw [Finset.disjoint_left]; intro i hi
    simp only [hE, mem_filter, mem_univ, true_and] at hi; exact hi.1
  have hEA : E ⊆ A := by
    intro i hi
    simp only [hE, mem_filter, mem_univ, true_and] at hi
    by_contra h; exact hi.2 (hvLA.2 i h)
  have hvsupp : ∀ i, i ∉ T → i ∉ E → v i = 0 := by
    intro i hiT hiE; by_contra h; exact hiE (by simp [hE, hiT, h])
  have hvE : ∀ i ∈ E, v i = 1 := by
    intro i hi
    simp only [hE, mem_filter, mem_univ, true_and] at hi; exact zmod2_eq_one hi.2
  have hEne : E.Nonempty := by
    rw [Finset.nonempty_iff_ne_empty]; intro h
    apply hvT
    rw [res_eq_self (fun i hi => hvsupp i hi (by simp [h]))]
    exact hvLA.1
  refine ⟨E, hEne, hED, hEA, ?_⟩
  have hL := LT_ear hvLA.1 hTA hEA hED hvsupp hvE hvT hmin
  have hrk := rk_union_eq (X := X) T E
  have hU := U_lt hX hvLA.1 hED hvsupp hvE hvT
  have hc : (T ∪ E).card = T.card + E.card := Finset.card_union_of_disjoint hED.symm
  unfold phi
  rw [hrk, hc]
  push_cast
  omega

lemma grow (hX : Reduced X) {T : Finset ι} (hT : Split X T) {p : ι} (hp : p ∈ T) :
    ∃ T' : Finset ι, p ∈ T' ∧ T' ⊆ T ∧ Split X T' ∧ phi X T' ≤ 1 := by
  suffices H : ∀ m, ∀ S : Finset ι, (T \ S).card = m → p ∈ S → S ⊆ T → phi X S ≤ 1 →
      ∃ T' : Finset ι, p ∈ T' ∧ T' ⊆ T ∧ Split X T' ∧ phi X T' ≤ 1 from
    H _ {p} rfl (mem_singleton_self p) (singleton_subset_iff.2 hp) (phi_singleton_le p)
  intro m
  induction m using Nat.strong_induction_on with
  | _ m ih =>
    intro S hm hpS hST hphi
    by_cases hS : Split X S
    · exact ⟨S, hpS, hST, hS, hphi⟩
    unfold Split at hS
    push_neg at hS
    obtain ⟨v, hv, hvS⟩ := hS
    have hv0 : res T v ∈ LT X T := ⟨hT v hv, res_mem_supSub _ _⟩
    rw [← res_res_of_subset hST v] at hvS
    obtain ⟨E, hEne, hED, hET, hEphi⟩ := phi_ear hX hST ⟨_, hv0, hvS⟩
    obtain ⟨e, he⟩ := hEne
    have hlt : (T \ (S ∪ E)).card < (T \ S).card := by
      apply Finset.card_lt_card
      refine ⟨Finset.sdiff_subset_sdiff (Finset.Subset.refl _) Finset.subset_union_left, ?_⟩
      intro h
      have : e ∈ T \ S := Finset.mem_sdiff.2 ⟨hET he, Finset.disjoint_left.1 hED he⟩
      exact (Finset.mem_sdiff.1 (h this)).2 (Finset.mem_union_right _ he)
    exact ih _ (hm ▸ hlt) (S ∪ E) rfl (Finset.mem_union_left _ hpS)
      (Finset.union_subset hST hET) (le_trans hEphi hphi)

lemma main_family (hX : Reduced X) (T : Finset ι) (hT : Split X T) :
    ∃ F, DisjFam X T F ∧ phi X T ≤ F.card := by
  induction T using Finset.strongInduction with
  | H T ih =>
    rcases T.eq_empty_or_nonempty with rfl | ⟨p, hp⟩
    · exact ⟨∅, ⟨by simp, by simp⟩, by simp [phi_empty]⟩
    obtain ⟨T', hpT', hT'T, hsT', hphi'⟩ := grow hX hT hp
    have hs2 : Split X (T \ T') := split_sdiff hT hsT'
    have hss : T \ T' ⊂ T := Finset.sdiff_ssubset hT'T ⟨p, hpT'⟩
    obtain ⟨F, hF, hFphi⟩ := ih (T \ T') hss hs2
    have hsplit := phi_split_le hsT' hT'T
    have hFT : ∀ d ∈ F, ∀ i, i ∈ T' → d i = 0 := by
      intro d hd i hi
      exact (hF.1 d hd).2.2 i (fun h => (Finset.mem_sdiff.1 h).2 hi)
    by_cases h1 : phi X T' ≤ 0
    · refine ⟨F, ⟨fun d hd => ⟨(hF.1 d hd).1, (hF.1 d hd).2.1, ?_⟩, hF.2⟩, by linarith⟩
      intro i hi
      exact (hF.1 d hd).2.2 i (fun h => hi (Finset.mem_sdiff.1 h).1)
    obtain ⟨d, hdD, hd0, hdT'⟩ := exists_word hsT' (by omega)
    have hdF : d ∉ F := by
      intro hd; apply hd0; funext i
      by_cases hi : i ∈ T'
      · exact hFT d hd i hi
      · exact hdT' i hi
    refine ⟨insert d F, ⟨?_, ?_⟩, ?_⟩
    · intro e he
      rcases Finset.mem_insert.1 he with rfl | he
      · exact ⟨hdD, hd0, fun i hi => hdT' i (fun h => hi (hT'T h))⟩
      · exact ⟨(hF.1 e he).1, (hF.1 e he).2.1,
          fun i hi => (hF.1 e he).2.2 i (fun h => hi (Finset.mem_sdiff.1 h).1)⟩
    · have key : ∀ e ∈ F, ∀ i, d i = 0 ∨ e i = 0 := by
        intro e he i
        by_cases hi : i ∈ T'
        · exact Or.inr (hFT e he i hi)
        · exact Or.inl (hdT' i hi)
      intro a ha b hb hab i
      rcases Finset.mem_insert.1 ha with ha | ha <;> rcases Finset.mem_insert.1 hb with hb | hb
      · exact absurd (ha.trans hb.symm) hab
      · rw [ha]; exact key b hb i
      · rw [hb]; exact (key a ha i).symm
      · exact hF.2 a ha b hb hab i
    · rw [Finset.card_insert_of_notMem hdF]; push_cast; linarith

lemma card_mul_le {F : Finset (ι → ZMod 2)} (hF : DisjFam X univ F) {w₀ : ℕ}
    (hw : ∀ d ∈ Dsp X, d ≠ 0 → w₀ ≤ wt d) : F.card * w₀ ≤ Fintype.card ι := by
  have hdisj : (↑F : Set (ι → ZMod 2)).PairwiseDisjoint
      (fun d => univ.filter (fun i => d i ≠ 0)) := by
    intro d hd e he hne
    rw [Function.onFun, Finset.disjoint_left]
    intro i hi hi'
    simp only [mem_filter, mem_univ, true_and] at hi hi'
    rcases hF.2 d hd e he hne i with h | h
    · exact hi h
    · exact hi' h
  have h1 := Finset.card_biUnion hdisj
  have h2 : (F.biUnion (fun d => univ.filter (fun i => d i ≠ 0))).card ≤ Fintype.card ι :=
    Finset.card_le_univ _
  have h3 : F.card * w₀ ≤ ∑ d ∈ F, wt d := by
    rw [show F.card * w₀ = ∑ _d ∈ F, w₀ by simp [mul_comm]]
    exact Finset.sum_le_sum fun d hd => hw d (hF.1 d hd).1 (hF.1 d hd).2.1
  unfold wt at h3
  omega

lemma phi_univ : phi X univ = (finrank (ZMod 2) X : ℤ) - finrank (ZMod 2) (Dsp X) := by
  have h1 : (res univ : (ι → V4) →ₗ[ZMod 2] (ι → V4)) = LinearMap.id := by
    exact LinearMap.ext fun x => funext fun i => by simp [res_apply]
  have h2 : LT X univ = Lsp X := by
    unfold LT
    rw [inf_eq_left]; intro v _ i hi; exact absurd (mem_univ i) hi
  have h3 := finrank_Dsp_add_Lsp (X := X)
  unfold phi rk
  rw [h1, Submodule.map_id, h2, card_univ]
  omega

lemma reduced_bound (hX : Reduced X) {w₀ : ℕ} (hw0 : 0 < w₀)
    (hw : ∀ d ∈ Dsp X, d ≠ 0 → w₀ ≤ wt d) :
    finrank (ZMod 2) X ≤ finrank (ZMod 2) (Dsp X) + Fintype.card ι / w₀ := by
  have hsplit : Split X univ := by
    intro v hv; rwa [res_eq_self (fun i hi => absurd (mem_univ i) hi)]
  obtain ⟨F, hF, hphi⟩ := main_family hX univ hsplit
  have h1 := card_mul_le hF hw
  have h2 : F.card ≤ Fintype.card ι / w₀ := (Nat.le_div_iff_mul_le hw0).2 h1
  rw [phi_univ] at hphi
  omega

/-- **Diagonal bound (generic form).** If every nonzero vector in the span of the support
vectors of `X` has weight at least `w₀ > 0`, then `dim X ≤ dim (Dsp X) + |ι| / w₀`. -/
theorem finrank_le_finrank_Dsp_add (X : Submodule (ZMod 2) (ι → V4)) {w₀ : ℕ} (hw0 : 0 < w₀)
    (hw : ∀ d ∈ Dsp X, d ≠ 0 → w₀ ≤ wt d) :
    finrank (ZMod 2) X ≤ finrank (ZMod 2) (Dsp X) + Fintype.card ι / w₀ := by
  induction hk : finrank (ZMod 2) X using Nat.strong_induction_on generalizing X with
  | _ k ih =>
    by_cases hX : Reduced X
    · rw [← hk]; exact reduced_bound hX hw0 hw
    unfold Reduced at hX
    push_neg at hX
    obtain ⟨w, hwom, hwL⟩ := hX
    rw [mem_Lsp] at hwL
    push_neg at hwL
    obtain ⟨x0, hx0, hx0w⟩ := hwL
    let f : X →ₗ[ZMod 2] ZMod 2 :=
      { toFun := fun x => w ⬝ᵥ sv x.1
        map_add' := fun x y => by
          simp only [Submodule.coe_add, sv_add, dotProduct_add, hwom x.1 x.2 y.1 y.2, add_zero]
        map_smul' := fun c x => by
          simp only [Submodule.coe_smul, sv_smul, dotProduct_smul, smul_eq_mul, RingHom.id_apply] }
    have hf0 : f ⟨x0, hx0⟩ ≠ 0 := hx0w
    have hrange : finrank (ZMod 2) (LinearMap.range f) = 1 := by
      apply le_antisymm
      · have := Submodule.finrank_le (LinearMap.range f)
        rwa [Module.finrank_self] at this
      · rw [Nat.one_le_iff_ne_zero, Ne, Submodule.finrank_eq_zero]
        intro h
        apply hf0
        have : f ⟨x0, hx0⟩ ∈ LinearMap.range f := LinearMap.mem_range_self _ _
        rwa [h, Submodule.mem_bot] at this
    have hrn := LinearMap.finrank_range_add_finrank_ker f
    set X' : Submodule (ZMod 2) (ι → V4) := (LinearMap.ker f).map X.subtype with hX'
    have hX'rank : finrank (ZMod 2) X' = k - 1 := by
      rw [hX', Submodule.finrank_map_subtype_eq]; omega
    have hX'mem : ∀ x ∈ X', x ∈ X ∧ w ⬝ᵥ sv x = 0 := by
      rintro _ ⟨y, hy, rfl⟩
      exact ⟨y.2, hy⟩
    have hDle : Dsp X' ≤ Dsp X := by
      apply Submodule.span_mono
      rintro _ ⟨x, hx, rfl⟩
      exact ⟨x, (hX'mem x hx).1, rfl⟩
    have hDker : Dsp X' ≤ LinearMap.ker (dotB w) := by
      apply Submodule.span_le.2
      rintro _ ⟨x, hx, rfl⟩
      exact (hX'mem x hx).2
    have hDlt : Dsp X' < Dsp X := by
      refine lt_of_le_of_ne hDle ?_
      intro h
      have : sv x0 ∈ Dsp X' := h ▸ sv_mem_Dsp hx0
      exact hx0w (hDker this)
    have h1 := Submodule.finrank_lt_finrank_of_lt hDlt
    have h2 := ih (k - 1) (by omega) X' (fun d hd => hw d (hDle hd)) hX'rank
    omega

end B905.R40
