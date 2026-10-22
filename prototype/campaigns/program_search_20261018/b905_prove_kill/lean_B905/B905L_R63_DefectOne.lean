import B905L_R62_Rigid
import B905L_R58_Coupling


/-!
# Round 63: deficiency one (`|K|² · 4 = 2^c`) and the rigid gap `(24, 5, 5, 11)`

The rigid gap of Round 62 has `t = 11`, `c = 24 = 2t + 2`: the toral kernel has *deficiency one*.
Let `M = {x : G x mod 2 ∈ τ(K)}`, so `M^♯/M ≅ F₂²` where `M^♯ = {x : ⟨x, M⟩ ⊆ 2ℤ}`.

* `redHom`, `preLat`, `bform`, `card_quot_preLat`, `Singular`: the dictionary between lattices
  `2ℤ^c ⊆ N ⊆ ℤ^c` and subspaces of `F₂^c` with the form `uᵀ G⁻¹ v`.
* `L_of_singular_stable` (general): a half-projector-stable lattice `{x : G x mod 2 ∈ U}` with `U`
  singular and `dim U ≥ dim K` gives `8 r ≤ 5 c`.
* `lineSub_orth`, `lineSub_stable` (deficiency one): for singular `y ∈ M^♯ ∖ M`, the overlattice
  `M + ℤ y` is 2-self-dual, so a half-projector mapping `M` into `M + ℤ y` preserves `M + ℤ y`.
* `L_of_defectOne_singular_line`, `L_of_defectOne_singular_line_sub`: hence L holds if all
  half-projections (or those of a subgroup of index `≤ 2` in the image) of `M` lie in `M + ℤ y`.
* `halfProj_image_line`: the image of each half-projector in `M^♯/M` has at most one nonzero element.
* `defectOne_counterexample_obstruction`: the contrapositive, for a deficiency-one counterexample.
-/

open Matrix

namespace B905.LatticeL
namespace R63

open K11

variable {c r : ℕ}

/-! ### The mod-2 dictionary -/

section Dict

variable (Γ : GramData c)

/-- Reduction `x ↦ G x mod 2`, as an additive homomorphism. -/
def redHom : (Fin c → ℤ) →+ (Fin c → ZMod 2) where
  toFun x i := (((Γ.G *ᵥ x) i : ℤ) : ZMod 2)
  map_zero' := by funext i; simp
  map_add' x y := by funext i; simp [Matrix.mulVec_add]

lemma redHom_apply (x : Fin c → ℤ) (i : Fin c) :
    redHom Γ x i = (((Γ.G *ᵥ x) i : ℤ) : ZMod 2) := rfl

lemma redHom_zsmul (n : ℤ) (x : Fin c → ℤ) : redHom Γ (n • x) = (n : ZMod 2) • redHom Γ x := by
  funext i
  simp only [redHom_apply, Matrix.mulVec_smul, Pi.smul_apply, smul_eq_mul, Int.cast_mul]

lemma redHom_two_smul (x : Fin c → ℤ) : redHom Γ ((2 : ℤ) • x) = 0 := by
  rw [redHom_zsmul]
  have : ((2 : ℤ) : ZMod 2) = 0 := by decide
  rw [this, zero_smul]

/-- The adjugate (inverse) of `G`. -/
noncomputable abbrev Nadj : Matrix (Fin c) (Fin c) ℤ := Γ.G.adjugate

lemma Nadj_symm : (Nadj Γ)ᵀ = Nadj Γ := by
  have h := Matrix.adjugate_transpose Γ.G
  rw [Γ.symm] at h
  exact h

lemma Nadj_G : Nadj Γ * Γ.G = 1 := by
  rw [Nadj, Matrix.adjugate_mul, Γ.det_one, one_smul]

lemma G_Nadj : Γ.G * Nadj Γ = 1 := by
  rw [Nadj, Matrix.mul_adjugate, Γ.det_one, one_smul]

lemma redHom_surjective : Function.Surjective (redHom Γ) := by
  intro w
  refine ⟨Nadj Γ *ᵥ (fun i => ((w i).val : ℤ)), ?_⟩
  funext i
  rw [redHom_apply, Matrix.mulVec_mulVec, G_Nadj, Matrix.one_mulVec]
  simp

lemma eq_two_smul_of_redHom_zero (x : Fin c → ℤ) (hx : redHom Γ x = 0) :
    ∃ p : Fin c → ℤ, x = (2 : ℤ) • p := by
  have h : ∀ i, (2 : ℤ) ∣ (Γ.G *ᵥ x) i := fun i =>
    (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 (congrFun hx i)
  choose z hz using h
  refine ⟨Nadj Γ *ᵥ z, ?_⟩
  have hGx : Γ.G *ᵥ x = (2 : ℤ) • z := by funext i; simp [hz i]
  calc x = (Nadj Γ * Γ.G) *ᵥ x := by rw [Nadj_G, Matrix.one_mulVec]
    _ = (2 : ℤ) • (Nadj Γ *ᵥ z) := by rw [← Matrix.mulVec_mulVec, hGx, Matrix.mulVec_smul]

/-- The bilinear form `(u, v) ↦ uᵀ G⁻¹ v` on `F₂^c`. -/
noncomputable def bform : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2) :=
  Matrix.toLinearMap₂' (ZMod 2) ((Nadj Γ).map (Int.cast : ℤ → ZMod 2))

lemma bform_apply (u v : Fin c → ZMod 2) :
    bform Γ u v = u ⬝ᵥ ((Nadj Γ).map (Int.cast : ℤ → ZMod 2) *ᵥ v) :=
  Matrix.toLinearMap₂'_apply' _ u v

lemma dot_eq_Nadj (x y : Fin c → ℤ) :
    x ⬝ᵥ (Γ.G *ᵥ y) = (Γ.G *ᵥ x) ⬝ᵥ (Nadj Γ *ᵥ (Γ.G *ᵥ y)) := by
  rw [Matrix.mulVec_mulVec, Nadj_G, Matrix.one_mulVec, dotProduct_comm (Γ.G *ᵥ x), dot_G_comm Γ y x]

/-- The pairing mod 2 is the reduced form. -/
lemma cast_dot_eq_bform (x y : Fin c → ℤ) :
    (((x ⬝ᵥ (Γ.G *ᵥ y) : ℤ)) : ZMod 2) = bform Γ (redHom Γ x) (redHom Γ y) := by
  rw [dot_eq_Nadj, intCast_bilin, bform_apply]
  rfl

lemma bform_symm (u v : Fin c → ZMod 2) : bform Γ u v = bform Γ v u := by
  rw [bform_apply, bform_apply]
  have hs : ((Nadj Γ).map (Int.cast : ℤ → ZMod 2))ᵀ = (Nadj Γ).map (Int.cast : ℤ → ZMod 2) := by
    rw [← Matrix.transpose_map, Nadj_symm]
  exact dotProduct_mulVec_symm _ hs v u

lemma bform_isRefl : (bform Γ).IsRefl := by
  intro x y h
  rw [bform_symm]; exact h

lemma bform_orth_top : (bform Γ).orthogonal ⊤ = ⊥ := by
  rw [eq_bot_iff]
  intro y hy
  rw [LinearMap.BilinForm.mem_orthogonal_iff] at hy
  have hNy : (Nadj Γ).map (Int.cast : ℤ → ZMod 2) *ᵥ y = 0 := by
    funext i
    have h : bform Γ (Pi.single i 1) y = 0 := hy (Pi.single i 1) Submodule.mem_top
    rw [bform_apply] at h
    simpa [dotProduct, Pi.single_apply] using h
  have hG2N2 : Γ.G.map (Int.cast : ℤ → ZMod 2) * (Nadj Γ).map (Int.cast : ℤ → ZMod 2) = 1 := by
    have := congrArg (Int.castRingHom (ZMod 2)).mapMatrix (G_Nadj Γ)
    rw [map_mul, map_one] at this
    exact this
  rw [Submodule.mem_bot]
  calc y = (Γ.G.map (Int.cast : ℤ → ZMod 2) * (Nadj Γ).map (Int.cast : ℤ → ZMod 2)) *ᵥ y := by
        rw [hG2N2, Matrix.one_mulVec]
    _ = 0 := by rw [← Matrix.mulVec_mulVec, hNy, Matrix.mulVec_zero]

/-- Dimension formula for orthogonal complements. -/
lemma finrank_add_finrank_orth (W : Submodule (ZMod 2) (Fin c → ZMod 2)) :
    Module.finrank (ZMod 2) W + Module.finrank (ZMod 2) ((bform Γ).orthogonal W) = c := by
  have h := LinearMap.BilinForm.finrank_add_finrank_orthogonal (bform_isRefl Γ) W
  rw [bform_orth_top, inf_bot_eq, finrank_bot, add_zero, Module.finrank_fin_fun] at h
  exact h

/-- `(G x)ᵀ G⁻¹ (G x)` is the norm of `x`. -/
lemma norm_eq_Nadj (x : Fin c → ℤ) :
    x ⬝ᵥ (Γ.G *ᵥ x) = (Γ.G *ᵥ x) ⬝ᵥ (Nadj Γ *ᵥ (Γ.G *ᵥ x)) := dot_eq_Nadj Γ x x

/-- `red x` is a singular vector iff the norm of `x` is divisible by 4. -/
lemma qlift_redHom_iff (x : Fin c → ℤ) :
    QLift (Nadj Γ) (redHom Γ x) ↔ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) := by
  constructor
  · rintro ⟨w, hw, h4⟩
    have hm := quad_mod_four (Nadj Γ) (Nadj_symm Γ) (Γ.G *ᵥ x) w (fun i => (hw i).symm)
    rw [← norm_eq_Nadj] at hm
    omega
  · intro h
    exact ⟨Γ.G *ᵥ x, fun i => rfl, by rw [← norm_eq_Nadj]; exact h⟩

end Dict

/-! ### Lattices between `2ℤ^c` and `ℤ^c` -/

section PreLat

variable (Γ : GramData c)

/-- The lattice `{x : G x mod 2 ∈ U}` attached to a subspace `U ⊆ F₂^c`. -/
def preLat (U : Submodule (ZMod 2) (Fin c → ZMod 2)) : Submodule ℤ (Fin c → ℤ) :=
  (U.toAddSubgroup.comap (redHom Γ)).toIntSubmodule

lemma mem_preLat (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (x : Fin c → ℤ) :
    x ∈ preLat Γ U ↔ redHom Γ x ∈ U := Iff.rfl

lemma card_quot_preLat (U : Submodule (ZMod 2) (Fin c → ZMod 2)) :
    Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) = 2 ^ (c - Module.finrank (ZMod 2) U) := by
  let ψ : (Fin c → ℤ) →+ ((Fin c → ZMod 2) ⧸ U.toAddSubgroup) :=
    (QuotientAddGroup.mk' U.toAddSubgroup).comp (redHom Γ)
  have hψ : Function.Surjective ψ :=
    (QuotientAddGroup.mk'_surjective _).comp (redHom_surjective Γ)
  have hker : ψ.ker = U.toAddSubgroup.comap (redHom Γ) := by
    ext v
    simp [ψ, AddMonoidHom.mem_ker, QuotientAddGroup.eq_zero_iff]
  have e1 : Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) =
      Nat.card ((Fin c → ZMod 2) ⧸ U.toAddSubgroup) := by
    have := Nat.card_congr (QuotientAddGroup.quotientKerEquivOfSurjective ψ hψ).toEquiv
    rw [hker] at this
    exact this
  have e2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup U.toAddSubgroup
  have e3 : Nat.card U.toAddSubgroup = 2 ^ Module.finrank (ZMod 2) U :=
    R39.card_submodule_zmod2 U
  have e4 : Nat.card (Fin c → ZMod 2) = 2 ^ c := by
    rw [Nat.card_eq_fintype_card, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  have hle : Module.finrank (ZMod 2) U ≤ c := by
    have := Submodule.finrank_le U
    rwa [Module.finrank_fin_fun] at this
  rw [e3, e4] at e2
  rw [e1]
  have h2 : 2 ^ (c - Module.finrank (ZMod 2) U) * 2 ^ Module.finrank (ZMod 2) U = 2 ^ c := by
    rw [← pow_add]; congr 1; omega
  exact Nat.eq_of_mul_eq_mul_right (by positivity) (e2.symm.trans h2.symm)

lemma two_smul_mem_preLat (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (x : Fin c → ℤ) :
    (2 : ℤ) • x ∈ preLat Γ U := by
  rw [mem_preLat, redHom_two_smul]; exact U.zero_mem

/-- A subspace all of whose vectors are singular (lift to `adj G`-norms divisible by 4). -/
def Singular (U : Submodule (ZMod 2) (Fin c → ZMod 2)) : Prop :=
  ∀ u ∈ U, QLift (Nadj Γ) u

variable {Γ}

lemma Singular.norm_dvd {U : Submodule (ZMod 2) (Fin c → ZMod 2)} (hU : Singular Γ U)
    {x : Fin c → ℤ} (hx : x ∈ preLat Γ U) : (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) :=
  (qlift_redHom_iff Γ x).1 (hU _ hx)

lemma Singular.bform_eq_zero {U : Submodule (ZMod 2) (Fin c → ZMod 2)} (hU : Singular Γ U)
    {u v : Fin c → ZMod 2} (hu : u ∈ U) (hv : v ∈ U) : bform Γ u v = 0 := by
  rw [bform_apply]
  exact bilin_zero_of_qlift (Nadj Γ) (Nadj_symm Γ) u v (hU u hu) (hU v hv) (hU _ (U.add_mem hu hv))

lemma Singular.dot_dvd {U : Submodule (ZMod 2) (Fin c → ZMod 2)} (hU : Singular Γ U)
    {x y : Fin c → ℤ} (hx : x ∈ preLat Γ U) (hy : y ∈ preLat Γ U) :
    (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ y) := by
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
  rw [cast_dot_eq_bform]
  exact hU.bform_eq_zero hx hy

lemma Singular.le_orth {U : Submodule (ZMod 2) (Fin c → ZMod 2)} (hU : Singular Γ U) :
    U ≤ (bform Γ).orthogonal U := by
  intro v hv
  rw [LinearMap.BilinForm.mem_orthogonal_iff]
  intro u hu
  exact hU.bform_eq_zero hu hv

lemma Singular.two_mul_finrank_le {U : Submodule (ZMod 2) (Fin c → ZMod 2)} (hU : Singular Γ U) :
    2 * Module.finrank (ZMod 2) U ≤ c := by
  have h1 := finrank_add_finrank_orth Γ U
  have h2 := Submodule.finrank_mono hU.le_orth
  omega

end PreLat

/-! ### A general criterion: a stable singular overlattice -/

/-- **Stable singular lattices give L.** Let `|K| = 2^k` and let `U ⊆ F₂^c` be a singular
subspace (every vector lifts to an `adj G`-norm divisible by 4) of dimension at least `k`. If
every half-projector `(1 + S_a)/2` maps `{x : G x mod 2 ∈ U}` into itself, then `8 r ≤ 5 c`.
(For `U = τ(K)` this is K11's `lattice_core_L_of_halfProj`; `U` may be any larger singular
subspace.) -/
theorem L_of_singular_stable (Γ : GramData c) (L : LiftedAction Γ.G r) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hU : Singular Γ U) (hkU : k ≤ Module.finrank (ZMod 2) U)
    (hstab : ∀ a, ∀ v, redHom Γ v ∈ U →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) :
    8 * r ≤ 5 * c := by
  have hd := hU.two_mul_finrank_le
  have h4 := four_dvd_of_even_unimodular Γ.G Γ.symm Γ.evenDiag Γ.det_one
  set d := Module.finrank (ZMod 2) U with hddef
  have hidx : Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) ^ 2 = 2 ^ (c + 2 * (c / 2 - d)) := by
    rw [card_quot_preLat, ← hddef, ← pow_mul]
    congr 1
    omega
  exact lattice_core_L_of_invariant_sublattice Γ L hk (preLat Γ U)
    (fun v hv w hw => hU.dot_dvd hv hw) (fun v hv => hU.norm_dvd hv)
    (two_smul_mem_preLat Γ U) hidx
    (fun a v hv => by
      obtain ⟨p, hp, hpe⟩ := hstab a v hv
      exact ⟨p, hp, hpe⟩)
    (by omega)

/-! ### `F₂`-linear algebra: adjoining one vector -/

section Adjoin

lemma zmod2_cases' (a : ZMod 2) : a = 0 ∨ a = 1 := by
  revert a; decide

lemma mem_sup_span_iff (T : Submodule (ZMod 2) (Fin c → ZMod 2)) (x z : Fin c → ZMod 2) :
    z ∈ T ⊔ Submodule.span (ZMod 2) {x} ↔ z ∈ T ∨ z + x ∈ T := by
  constructor
  · intro hz
    obtain ⟨t, ht, s, hs, rfl⟩ := Submodule.mem_sup.1 hz
    obtain ⟨a, rfl⟩ := Submodule.mem_span_singleton.1 hs
    rcases zmod2_cases' a with rfl | rfl
    · left; simpa using ht
    · right
      have : t + (1 : ZMod 2) • x + x = t := by
        rw [one_smul, add_assoc, R62.vec2_add_self, add_zero]
      rw [this]; exact ht
  · rintro (hz | hz)
    · exact Submodule.mem_sup_left hz
    · have : z = (z + x) + x := by rw [add_assoc, R62.vec2_add_self, add_zero]
      rw [this]
      exact Submodule.add_mem_sup hz (Submodule.mem_span_singleton_self x)

lemma finrank_sup_span (T : Submodule (ZMod 2) (Fin c → ZMod 2)) {x : Fin c → ZMod 2}
    (hx : x ∉ T) :
    Module.finrank (ZMod 2) ↥(T ⊔ Submodule.span (ZMod 2) {x}) =
      Module.finrank (ZMod 2) T + 1 := by
  have hx0 : x ≠ 0 := fun h => hx (h ▸ T.zero_mem)
  have hinf : T ⊓ Submodule.span (ZMod 2) {x} = ⊥ := by
    rw [eq_bot_iff]
    intro z hz
    obtain ⟨hzT, hzs⟩ := Submodule.mem_inf.1 hz
    obtain ⟨a, rfl⟩ := Submodule.mem_span_singleton.1 hzs
    rcases zmod2_cases' a with rfl | rfl
    · simp
    · exact absurd (by simpa using hzT) hx
  have h := Submodule.finrank_sup_add_finrank_inf_eq T (Submodule.span (ZMod 2) {x})
  rw [hinf, finrank_bot, add_zero, finrank_span_singleton hx0] at h
  exact h

/-- Adjoining a vector isotropic to `T` and to itself keeps a subspace totally isotropic. -/
lemma iso_sup_span (B : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2))
    (hB : ∀ u v, B u v = B v u) (T : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hT : ∀ u ∈ T, ∀ v ∈ T, B u v = 0) {x : Fin c → ZMod 2} (hxT : ∀ u ∈ T, B x u = 0)
    (hxx : B x x = 0) :
    ∀ u ∈ T ⊔ Submodule.span (ZMod 2) {x}, ∀ v ∈ T ⊔ Submodule.span (ZMod 2) {x}, B u v = 0 := by
  intro u hu v hv
  obtain ⟨t, ht, s, hs, rfl⟩ := Submodule.mem_sup.1 hu
  obtain ⟨t', ht', s', hs', rfl⟩ := Submodule.mem_sup.1 hv
  obtain ⟨a, rfl⟩ := Submodule.mem_span_singleton.1 hs
  obtain ⟨b, rfl⟩ := Submodule.mem_span_singleton.1 hs'
  have h1 := hT t ht t' ht'
  have h2 := hxT t' ht'
  have h3 : B t x = 0 := by rw [hB]; exact hxT t ht
  simp only [map_add, LinearMap.add_apply, map_smul, LinearMap.smul_apply, smul_eq_mul, h1, h2,
    h3, hxx, mul_zero, add_zero]

/-- A vector isotropic to `T` and to `x` is isotropic to `T ⊔ ⟨x⟩`. -/
lemma orth_sup_span (B : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2))
    (T : Submodule (ZMod 2) (Fin c → ZMod 2)) {x z : Fin c → ZMod 2}
    (hzT : ∀ u ∈ T, B z u = 0) (hzx : B z x = 0) :
    ∀ u ∈ T ⊔ Submodule.span (ZMod 2) {x}, B z u = 0 := by
  intro u hu
  obtain ⟨t, ht, s, hs, rfl⟩ := Submodule.mem_sup.1 hu
  obtain ⟨a, rfl⟩ := Submodule.mem_span_singleton.1 hs
  simp only [map_add, map_smul, smul_eq_mul, hzT t ht, hzx, mul_zero, add_zero]

end Adjoin

/-! ### The toral subspace -/

section Toral

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

lemma toral_singular (hT : ∀ a, a ≠ 0 → TypeZero F a) : Singular Γ (R39.toralSub L) :=
  R39.toralSub_singular Γ L F hT

lemma finrank_toralSub {k : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k) :
    Module.finrank (ZMod 2) (R39.toralSub L) = k := by
  have h := R39.card_toralSub L
  rw [R39.card_submodule_zmod2, hk] at h
  exact Nat.pow_right_injective le_rfl h

lemma dot_single_eq (x : Fin c → ℤ) (i : Fin c) :
    x ⬝ᵥ (Γ.G *ᵥ Pi.single i 1) = (Γ.G *ᵥ x) i := by
  rw [dot_G_comm]
  simp [dotProduct, Pi.single_apply]

end Toral

/-! ### Deficiency one: the overlattice `M + ℤ y` -/

section DefectOne

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- The subspace `τ(K) + ⟨G y mod 2⟩`, whose preimage lattice is `M + ℤ y + 2ℤ^c = M + ℤ y`. -/
noncomputable def lineSub (y : Fin c → ℤ) : Submodule (ZMod 2) (Fin c → ZMod 2) :=
  R39.toralSub L ⊔ Submodule.span (ZMod 2) {redHom Γ y}

lemma mem_lineSub_iff (y x : Fin c → ℤ) :
    redHom Γ x ∈ lineSub Γ L y ↔
      redHom Γ x ∈ R39.toralSub L ∨ redHom Γ (x + y) ∈ R39.toralSub L := by
  rw [lineSub, mem_sup_span_iff, map_add]

lemma lineSub_finrank {k : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k) {y : Fin c → ℤ}
    (hyT : redHom Γ y ∉ R39.toralSub L) :
    Module.finrank (ZMod 2) (lineSub Γ L y) = k + 1 := by
  rw [lineSub, finrank_sup_span _ hyT, finrank_toralSub Γ L hk]

/-- `M + ℤ y` is singular when `y` is singular and in the 2-dual of `M`. -/
lemma lineSub_singular (hT : ∀ a, a ≠ 0 → TypeZero F a) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hy4 : (4 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ y)) : Singular Γ (lineSub Γ L y) := by
  have hTs : Singular Γ (R39.toralSub L) := toral_singular Γ L F hT
  intro u hu
  obtain ⟨x, rfl⟩ := redHom_surjective Γ u
  rcases (mem_lineSub_iff Γ L y x).1 hu with h | h
  · exact hTs _ h
  · rw [qlift_redHom_iff]
    have h4 := hTs.norm_dvd (x := x + y) h
    have h2 := hyd (x + y) h
    have hexp : (x + y) ⬝ᵥ (Γ.G *ᵥ (x + y)) =
        x ⬝ᵥ (Γ.G *ᵥ x) + 2 * (y ⬝ᵥ (Γ.G *ᵥ (x + y))) - y ⬝ᵥ (Γ.G *ᵥ y) := by
      have hs := dot_G_comm Γ x y
      simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct] at hs ⊢
      linarith
    obtain ⟨q, hq⟩ := h2
    have : x ⬝ᵥ (Γ.G *ᵥ x) = (x + y) ⬝ᵥ (Γ.G *ᵥ (x + y)) - 2 * (y ⬝ᵥ (Γ.G *ᵥ (x + y))) +
        y ⬝ᵥ (Γ.G *ᵥ y) := by linarith
    rw [this, hq]
    obtain ⟨q4, hq4⟩ := h4
    obtain ⟨q4', hq4'⟩ := hy4
    rw [hq4, hq4']
    exact ⟨q4 - q + q4', by ring⟩

/-- **2-self-duality in deficiency one**: if `c = 2k + 2` and `y ∉ M`, then `M + ℤ y` is its own
2-dual (`(lineSub)^⊥ = lineSub`). -/
lemma lineSub_orth (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hy4 : (4 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ y)) (hyT : redHom Γ y ∉ R39.toralSub L) :
    (bform Γ).orthogonal (lineSub Γ L y) = lineSub Γ L y := by
  symm
  apply Submodule.eq_of_le_of_finrank_eq (lineSub_singular Γ L F hT y hyd hy4).le_orth
  have h1 := finrank_add_finrank_orth Γ (lineSub Γ L y)
  have h2 := lineSub_finrank Γ L hk hyT
  omega

/-- **Stability of `M + ℤ y` for one element** (deficiency one): if the half-projector
`(1 + S_a)/2` maps `M` into `M + ℤ y`, it maps `M + ℤ y` into itself. -/
theorem lineSub_stable (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hy4 : (4 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ y)) (a : Fin r → ZMod 2)
    (hline : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ w : Fin c → ℤ, ∃ n : ℤ, redHom Γ w ∈ R39.toralSub L ∧
        v + L.S a *ᵥ v = (2 : ℤ) • (w + n • y)) :
    ∀ v, redHom Γ v ∈ lineSub Γ L y →
      ∃ p, redHom Γ p ∈ lineSub Γ L y ∧ v + L.S a *ᵥ v = (2 : ℤ) • p := by
  set T := R39.toralSub L with hTdef
  set U := lineSub Γ L y with hUdef
  have hTU : T ≤ U := le_sup_left
  have hyU : redHom Γ y ∈ U := Submodule.mem_sup_right (Submodule.mem_span_singleton_self _)
  have hMst : ∀ v, redHom Γ v ∈ T → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p := by
    intro v hv
    obtain ⟨w, n, hw, he⟩ := hline v hv
    refine ⟨w + n • y, ?_, he⟩
    rw [map_add, redHom_zsmul]
    exact U.add_mem (hTU hw) (U.smul_mem _ hyU)
  by_cases hyT : redHom Γ y ∈ T
  · intro v hv
    rcases (mem_lineSub_iff Γ L y v).1 hv with h | h
    · exact hMst v h
    · obtain ⟨pm, hpm, hem⟩ := hMst (v + y) h
      obtain ⟨py, hpy, hey⟩ := hMst y hyT
      refine ⟨pm - py, by rw [map_sub]; exact U.sub_mem hpm hpy, ?_⟩
      rw [smul_sub, ← hem, ← hey, Matrix.mulVec_add]
      abel
  have hUorth : (bform Γ).orthogonal U = U := lineSub_orth Γ L F hT hk hc y hyd hy4 hyT
  -- the half-projection of `y`
  have hyst : ∃ p, redHom Γ p ∈ U ∧ y + L.S a *ᵥ y = (2 : ℤ) • p := by
    set S := L.S a with hSdef
    have h4M : ∀ m, redHom Γ m ∈ T → (4 : ℤ) ∣ (y + S *ᵥ y) ⬝ᵥ (Γ.G *ᵥ m) := by
      intro m hm
      obtain ⟨w, n, hw, he⟩ := hline m hm
      have e1 : (y + S *ᵥ y) ⬝ᵥ (Γ.G *ᵥ m) = y ⬝ᵥ (Γ.G *ᵥ (m + S *ᵥ m)) := by
        rw [add_dotProduct, R58.inner_S_swap Γ L a y m, ← hSdef, Matrix.mulVec_add,
          dotProduct_add]
      rw [e1, he, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, Matrix.mulVec_add,
        dotProduct_add, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
      obtain ⟨q, hq⟩ := hyd w hw
      obtain ⟨q', hq'⟩ := hy4
      rw [hq, hq']
      exact ⟨q + 2 * n * q', by ring⟩
    have hred0 : redHom Γ (y + S *ᵥ y) = 0 := by
      funext i
      have h := h4M ((2 : ℤ) • Pi.single i 1) (by rw [redHom_two_smul]; exact T.zero_mem)
      rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, dot_single_eq] at h
      have h2 : (2 : ℤ) ∣ (Γ.G *ᵥ (y + S *ᵥ y)) i := by
        obtain ⟨q, hq⟩ := h
        exact ⟨q, by linarith⟩
      rw [redHom_apply]
      exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 h2
    obtain ⟨p, hp⟩ := eq_two_smul_of_redHom_zero Γ _ hred0
    refine ⟨p, ?_, hp⟩
    rw [← hUorth, LinearMap.BilinForm.mem_orthogonal_iff]
    intro u hu
    obtain ⟨x, rfl⟩ := redHom_surjective Γ u
    show bform Γ (redHom Γ x) (redHom Γ p) = 0
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd, dot_G_comm]
    have hpM : ∀ m, redHom Γ m ∈ T → (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ m) := by
      intro m hm
      obtain ⟨q, hq⟩ := h4M m hm
      rw [hp, smul_dotProduct, smul_eq_mul] at hq
      exact ⟨q, by linarith⟩
    have hpy : (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ y) := by
      have hfix : S *ᵥ p = p := R58.half_fixed Γ L a y p hp
      have hy' : y = (2 : ℤ) • p - S *ᵥ y := by rw [← hp]; abel
      have e : p ⬝ᵥ (Γ.G *ᵥ (S *ᵥ y)) = p ⬝ᵥ (Γ.G *ᵥ y) := by
        rw [← R58.inner_S_swap Γ L a p y, ← hSdef, hfix]
      have e2 : p ⬝ᵥ (Γ.G *ᵥ y) = 2 * (p ⬝ᵥ (Γ.G *ᵥ p)) - p ⬝ᵥ (Γ.G *ᵥ y) := by
        conv_lhs => rw [hy']
        rw [Matrix.mulVec_sub, dotProduct_sub, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, e]
      obtain ⟨q, hq⟩ := R58.two_dvd_norm Γ p
      exact ⟨q, by linarith⟩
    rcases (mem_lineSub_iff Γ L y x).1 hu with h | h
    · exact hpM x h
    · have h1 := hpM (x + y) h
      rw [Matrix.mulVec_add, dotProduct_add] at h1
      exact (dvd_add_left hpy).1 h1
  intro v hv
  rcases (mem_lineSub_iff Γ L y v).1 hv with h | h
  · exact hMst v h
  · obtain ⟨pm, hpm, hem⟩ := hMst (v + y) h
    obtain ⟨py, hpy, hey⟩ := hyst
    refine ⟨pm - py, by rw [map_sub]; exact U.sub_mem hpm hpy, ?_⟩
    rw [smul_sub, ← hem, ← hey, Matrix.mulVec_add]
    abel

end DefectOne

/-- **Deficiency one, the singular-line case.** Let `L` be type zero with `|K| = 2^k` and
`c = 2k + 2` (so `|K|²·4 = 2^c`), and let `M = {x : G x mod 2 ∈ τ(K)}`. Suppose `y ∈ ℤ^c` lies in
the 2-dual of `M` (`⟨y, M⟩ ⊆ 2ℤ`), is singular (`4 ∣ ⟨y, y⟩`), and every half-projector
`(1 + S_a)/2` maps `M` into `M + ℤ y`. Then `8 r ≤ 5 c`.

The overlattice `M + ℤ y` is 2-self-dual in deficiency one; this forces the half-projections of
`y` itself into `M + ℤ y` (`lineSub_stable`), and then `L_of_singular_stable` applies. -/
theorem L_of_defectOne_singular_line (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hy4 : (4 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ y))
    (hline : ∀ a, ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ w : Fin c → ℤ, ∃ n : ℤ, redHom Γ w ∈ R39.toralSub L ∧
        v + L.S a *ᵥ v = (2 : ℤ) • (w + n • y)) :
    8 * r ≤ 5 * c := by
  have hTk := finrank_toralSub Γ L hk
  have hkU : k ≤ Module.finrank (ZMod 2) (lineSub Γ L y) := by
    rw [← hTk]
    exact Submodule.finrank_mono le_sup_left
  exact L_of_singular_stable Γ L hk (lineSub Γ L y) (lineSub_singular Γ L F hT y hyd hy4) hkU
    (fun a => lineSub_stable Γ L F hT hk hc y hyd hy4 a (hline a))

/-- **Deficiency one, the singular-line case on a subgroup of index ≤ 2.** As
`L_of_defectOne_singular_line`, but the line condition is only required for the elements
`φ b` of a subgroup (`φ` additive), provided the image `{S_a}` is at most twice as large as the
image `{S_{φ b}}` of the subgroup. Then still `8 r ≤ 5 c`. -/
theorem L_of_defectOne_singular_line_sub (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (y : Fin c → ℤ)
    (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hy4 : (4 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ y)) (hyT : redHom Γ y ∉ R39.toralSub L) {r' : ℕ}
    (φ : (Fin r' → ZMod 2) →+ (Fin r → ZMod 2))
    (hindex : Nat.card (Set.range L.S) ≤ 2 * Nat.card (Set.range (fun b => L.S (φ b))))
    (hline : ∀ b, ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ w : Fin c → ℤ, ∃ n : ℤ, redHom Γ w ∈ R39.toralSub L ∧
        v + L.S (φ b) *ᵥ v = (2 : ℤ) • (w + n • y)) :
    8 * r ≤ 5 * c := by
  set U := lineSub Γ L y with hUdef
  have hUs : Singular Γ U := lineSub_singular Γ L F hT y hyd hy4
  have hUk : Module.finrank (ZMod 2) U = k + 1 := lineSub_finrank Γ L hk hyT
  have hidx : Nat.card ((Fin c → ℤ) ⧸ preLat Γ U) ^ 2 = 2 ^ c := by
    rw [card_quot_preLat, hUk, ← pow_mul]
    congr 1
    omega
  have hB := card_range_pow_le_of_halfProj (fun b => L.S (φ b)) Γ (fun b => L.isometry _)
    (by simp only [map_zero, L.S_zero]) (fun a b => by simp only [map_add, L.S_add])
    (preLat Γ U) (fun v hv w hw => hUs.dot_dvd hv hw) (fun v hv => hUs.norm_dvd hv) hidx
    (fun b v hv => by
      obtain ⟨p, hp, hpe⟩ := lineSub_stable Γ L F hT hk hc y hyd hy4 (φ b) (hline b) v hv
      exact ⟨p, hp, hpe⟩)
  have hr := card_eq_kernel_mul_image L
  rw [hk] at hr
  have key : 2 ^ (8 * r) ≤ 2 ^ (8 * k + (c + 8)) := by
    calc 2 ^ (8 * r) = (2 ^ r) ^ 8 := by rw [← pow_mul, mul_comm]
      _ = (2 ^ k) ^ 8 * Nat.card (Set.range L.S) ^ 8 := by rw [hr, mul_pow]
      _ ≤ (2 ^ k) ^ 8 * (2 * Nat.card (Set.range (fun b => L.S (φ b)))) ^ 8 :=
          Nat.mul_le_mul_left _ (Nat.pow_le_pow_left hindex 8)
      _ = (2 ^ k) ^ 8 * (2 ^ 8 * Nat.card (Set.range (fun b => L.S (φ b))) ^ 8) := by
          rw [mul_pow]
      _ ≤ (2 ^ k) ^ 8 * (2 ^ 8 * 2 ^ c) := Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ hB)
      _ = 2 ^ (8 * k + (c + 8)) := by
          rw [← pow_mul, ← pow_add, ← pow_add, mul_comm k 8, add_comm 8 c]
  have := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 key
  omega

/-! ### Deficiency one: each half-projector has image in a single line of `M^♯/M` -/

/-- **The line lemma** (deficiency one). If `c = 2k + 2`, then for every `a` the image of the
half-projector `(1 + S_a)/2` on `M` in the 4-element group `M^♯/M` has at most one nonzero
element: for any two half-projections `p, p'` of vectors of `M`, one of `p`, `p'`, `p + p'` lies
in `M`. (The half-projections lie in `M^♯` and are pairwise even, so together with `τ(K)` they span
a totally isotropic subspace, of dimension at most `c/2 = k + 1`.) -/
theorem halfProj_image_line (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (hc : c = 2 * k + 2) (a : Fin r → ZMod 2) (v v' p p' : Fin c → ℤ)
    (hv : redHom Γ v ∈ R39.toralSub L) (hv' : redHom Γ v' ∈ R39.toralSub L)
    (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) (hp' : v' + L.S a *ᵥ v' = (2 : ℤ) • p') :
    redHom Γ p ∈ R39.toralSub L ∨ redHom Γ p' ∈ R39.toralSub L ∨
      redHom Γ (p + p') ∈ R39.toralSub L := by
  set T := R39.toralSub L with hTdef
  have hTs : Singular Γ T := toral_singular Γ L F hT
  have hTk : Module.finrank (ZMod 2) T = k := finrank_toralSub Γ L hk
  by_contra hcon
  push_neg at hcon
  obtain ⟨h1, h2, h3⟩ := hcon
  set x1 := redHom Γ p with hx1
  set x2 := redHom Γ p' with hx2
  have hB := bform_symm Γ
  -- pairings
  have hpM : ∀ q z, (redHom Γ z ∈ T) → (∃ u, u + L.S a *ᵥ u = (2 : ℤ) • q ∧ redHom Γ u ∈ T) →
      bform Γ (redHom Γ q) (redHom Γ z) = 0 := by
    rintro q z hz ⟨u, hu, huT⟩
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd]
    exact R58.halfProj_toral_mem_dual Γ L F hT a u z q huT hz hu
  have hx1T : ∀ u ∈ T, bform Γ x1 u = 0 := by
    intro u hu
    obtain ⟨z, rfl⟩ := redHom_surjective Γ u
    exact hpM p z hu ⟨v, hp, hv⟩
  have hx2T : ∀ u ∈ T, bform Γ x2 u = 0 := by
    intro u hu
    obtain ⟨z, rfl⟩ := redHom_surjective Γ u
    exact hpM p' z hu ⟨v', hp', hv'⟩
  have hx11 : bform Γ x1 x1 = 0 := by
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd]; exact R58.two_dvd_norm Γ p
  have hx22 : bform Γ x2 x2 = 0 := by
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd]; exact R58.two_dvd_norm Γ p'
  have hx21 : bform Γ x2 x1 = 0 := by
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd]
    have hn : v - L.S a *ᵥ v = (2 : ℤ) • (v - p) := by
      rw [smul_sub, ← hp]; abel
    have hn' : v' - L.S a *ᵥ v' = (2 : ℤ) • (v' - p') := by
      rw [smul_sub, ← hp']; abel
    exact (R58.toralLattice_projections_even Γ L F hT a v' v p' p (v' - p') (v - p) hv' hv hp'
      hp hn' hn).1
  -- the isotropic subspace `T + ⟨x1, x2⟩`
  set W1 := T ⊔ Submodule.span (ZMod 2) {x1} with hW1
  set W2 := W1 ⊔ Submodule.span (ZMod 2) {x2} with hW2
  have hW1iso := iso_sup_span (bform Γ) hB T (fun u hu w hw => hTs.bform_eq_zero hu hw) hx1T hx11
  have hx2W1 : ∀ u ∈ W1, bform Γ x2 u = 0 := orth_sup_span (bform Γ) T hx2T hx21
  have hW2iso := iso_sup_span (bform Γ) hB W1 hW1iso hx2W1 hx22
  have hW2le : W2 ≤ (bform Γ).orthogonal W2 := by
    intro w hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro u hu
    exact hW2iso u hu w hw
  have hdim := finrank_add_finrank_orth Γ W2
  have hmono := Submodule.finrank_mono hW2le
  have hx1W : x1 ∉ T := h1
  have hx2W1' : x2 ∉ W1 := by
    rw [hW1, mem_sup_span_iff]
    rintro (h | h)
    · exact h2 h
    · apply h3
      rw [map_add, ← hx1, ← hx2, add_comm]; exact h
  have e1 : Module.finrank (ZMod 2) W1 = k + 1 := by
    rw [hW1, finrank_sup_span T hx1W, hTk]
  have e2 : Module.finrank (ZMod 2) W2 = k + 2 := by
    rw [hW2, finrank_sup_span W1 hx2W1', e1]
  omega

/-- **What a deficiency-one counterexample must look like.** If `L` is type zero with
`|K|² · 4 = 2^c` and `8 r > 5 c` (for instance the rigid gap `(c, e, μ, t) = (24, 5, 5, 11)`, where
`2t + 2 = c`), then for every singular `y` in the 2-dual of `M` some half-projection of some
vector of `M` leaves `M + ℤ y`. -/
theorem defectOne_counterexample_obstruction (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) (hbad : 5 * c < 8 * r)
    (y : Fin c → ℤ) (hyd : ∀ m, redHom Γ m ∈ R39.toralSub L → (2 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ m))
    (hy4 : (4 : ℤ) ∣ y ⬝ᵥ (Γ.G *ᵥ y)) :
    ∃ a v, redHom Γ v ∈ R39.toralSub L ∧ ∀ (w : Fin c → ℤ) (n : ℤ),
      redHom Γ w ∈ R39.toralSub L → v + L.S a *ᵥ v ≠ (2 : ℤ) • (w + n • y) := by
  by_contra hcon
  push_neg at hcon
  have := L_of_defectOne_singular_line Γ L F hT hk hc y hyd hy4 (fun a v hv => by
    obtain ⟨w, n, hw, he⟩ := hcon a v hv
    exact ⟨w, n, hw, he⟩)
  omega

/-! ### The numerical gap once deficiencies 0 and 1 are excluded -/

/-- If, besides `RigidConstraints`, the toral rank has deficiency at least two
(`2t + 4 ≤ c`; deficiency 0 is K11's maximal case and deficiency 1 is the case studied above),
the smallest remaining tuple is `(24, 6, 6, 10)`. This is pure arithmetic: it records what the
gap becomes *if* deficiency one is fully excluded, which is **not** proved here. -/
theorem rigid_gap_witness_defectTwo : R62.RigidConstraints 24 6 6 10 ∧ 2 * 10 + 4 ≤ 24 := by
  unfold R62.RigidConstraints; omega

theorem rigid_gap_minimal_defectTwo (c e μ t : ℕ) (h : R62.RigidConstraints c e μ t)
    (hd : 2 * t + 4 ≤ c) :
    24 ≤ c ∧ (c = 24 → 6 ≤ e ∧ (e = 6 → 6 ≤ μ ∧ 10 ≤ t)) := by
  unfold R62.RigidConstraints at h; omega

end R63
end B905.LatticeL
