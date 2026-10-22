module

public import B905L_R56_Cubic


/-!
# Round 57 (part 1): the toral bound for anomaly functions, and why degree alone cannot help

Self-contained (Mathlib + `B905L_R56_Cubic`, no lattices).  Notation as in Round 56:
`ι(ω)` = `isoIndex ω`, `ω₁ ⊕ ω₂` = `osum ω₁ ω₂`.

## §1 The toral bound

In the lattice setting the anomaly function `ω` of a twisted-sector group `X` restricts, on the
*toral* subgroup `Y ↪ X` (elements with trivial isometry part), to the quadratic function
`q(τ) = |v_τ|²/2 mod 2` whose polar form is the (nondegenerate) discriminant form of the lattice
(`R39.typeZero_toral_iff`; Round 57's coset formula `R57.typeZero_toral_coset` describes `ω` on
the other cosets).  Abstractly:

* **`two_mul_finrank_add_le_of_toral`**: if `j : Y → X` is injective linear and `ω ∘ j` is
  quadratic with nondegenerate polar form, every `ω`-isotropic subspace `V` satisfies
  `2 dim V + dim Y ≤ 2 dim X`, i.e. `dim V ≤ e + t/2` with `e = dim X − dim Y` (the image part)
  and `t = dim Y`.
* **`isoIndex_osum_self_le_of_toral`**: `ι(ω ⊕ ω) ≤ 2 e + t`.
* **`movedLrel_of_toral`**: hence the moved-piece bound `4 ι(ω ⊕ ω) ≤ 5 m + 4 δ` of
  `CubicAnomalyData` follows from the *image bound* `4 (2 e + t) ≤ 5 m + 4 δ`.  When the toral
  module of the moved piece has `t = m + δ` this is `8 e ≤ m`: exactly K11's image bound
  `b ≤ c/8` (and in general the gap `b ≤ c/8 + δ` of `gap_bound_iff`).

The bound is **tight on `E₈`'s `2^9` group**: `X = T[2] × ⟨θ⟩`, `t = 8`, `e = 1`, giving
`ι(ω) ≤ 5`, `ι(ω ⊕ ω) ≤ 10` (both attained), and `4 · 10 = 5 · 8`.

## §2 Degree and linear structures alone give nothing (`cubic_no_linStruct_large_iso`)

The function `ω₅(x) = x₀ (x₁ x₂ + x₃ x₄)` on `F₂⁵` has degree `3`, `ω₅(0) = 0`, and **no nonzero
linear structure** (no `a ≠ 0` with `x ↦ ω₅(x + a) + ω₅(x)` constant).  Yet it vanishes on the
hyperplane `x₀ = 0`, so `ι(ω₅) ≥ 4` and `ι(ω₅ ⊕ ω₅) ≥ 8`, while `5 · 5 / 4 < 8`.  So no bound of
the form `4 ι(ω ⊕ ω) ≤ 5 dim X` (indeed no bound `ι ≤ α dim X` with `α < 1`) holds for cubic
functions without linear structures: a proof of the moved-piece bound must use the lattice
structure (the toral quadratic part and the moved-rank code), not just the degree of `ω`.
-/

@[expose] public section

namespace B905.LatticeL.R57

open Module B905.LatticeL.R56C

/-! ## §1 The toral bound -/

section Toral

variable {X Y : Type*} [AddCommGroup X] [Module (ZMod 2) X] [FiniteDimensional (ZMod 2) X]
  [AddCommGroup Y] [Module (ZMod 2) Y] [FiniteDimensional (ZMod 2) Y]

/-- **The toral bound.**  If `ω` restricted along an injective linear map `j : Y → X` (the toral
subgroup) is quadratic with nondegenerate polar form `B`, every subspace on which `ω` vanishes
has `2 dim V + dim Y ≤ 2 dim X`. -/
theorem two_mul_finrank_add_le_of_toral (ω : X → ZMod 2) (j : Y →ₗ[ZMod 2] X)
    (hj : Function.Injective j) (B : LinearMap.BilinForm (ZMod 2) Y)
    (hq : IsQuadWith (fun y => ω (j y)) B) (hnd : B.orthogonal ⊤ = ⊥)
    (V : Submodule (ZMod 2) X) (hV : IsIso ω V) :
    2 * finrank (ZMod 2) V + finrank (ZMod 2) Y ≤ 2 * finrank (ZMod 2) X := by
  set V' : Submodule (ZMod 2) Y := V.comap j
  have hV' : IsIso (fun y => ω (j y)) V' := fun y hy => hV _ hy
  have h1 := two_mul_finrank_le_of_quadratic _ B hq hnd V' hV'
  -- `dim V' = dim (V ⊓ range j)`
  have hmap : V'.map j = V ⊓ LinearMap.range j := by
    ext x
    constructor
    · rintro ⟨y, hy, rfl⟩
      exact ⟨hy, ⟨y, rfl⟩⟩
    · rintro ⟨hx, ⟨y, rfl⟩⟩
      exact ⟨y, hx, rfl⟩
  have h2 : finrank (ZMod 2) V' = finrank (ZMod 2) (V ⊓ LinearMap.range j : Submodule _ X) := by
    rw [← hmap]
    exact (LinearEquiv.finrank_eq (Submodule.equivMapOfInjective j hj V'))
  have h3 : finrank (ZMod 2) (LinearMap.range j) = finrank (ZMod 2) Y :=
    LinearMap.finrank_range_of_inj hj
  have h4 := Submodule.finrank_sup_add_finrank_inf_eq V (LinearMap.range j)
  have h5 := Submodule.finrank_le (V ⊔ LinearMap.range j)
  omega

/-- The isotropic index version: `2 ι(ω) + dim Y ≤ 2 dim X`. -/
theorem two_mul_isoIndex_add_le_of_toral (ω : X → ZMod 2) (j : Y →ₗ[ZMod 2] X)
    (hj : Function.Injective j) (B : LinearMap.BilinForm (ZMod 2) Y)
    (hq : IsQuadWith (fun y => ω (j y)) B) (hnd : B.orthogonal ⊤ = ⊥) :
    2 * isoIndex ω + finrank (ZMod 2) Y ≤ 2 * finrank (ZMod 2) X := by
  have hω0 : ω 0 = 0 := by
    have h := hq 0 0
    simp only [add_zero, map_zero] at h
    rw [zmod2_add_self] at h
    exact h
  obtain ⟨V, hV, hVd⟩ := exists_isoIndex_of_zero ω hω0
  have := two_mul_finrank_add_le_of_toral ω j hj B hq hnd V hV
  omega

omit [FiniteDimensional (ZMod 2) Y] in
/-- Nondegeneracy of the doubled polar form. -/
lemma doubleB_nondeg (B : LinearMap.BilinForm (ZMod 2) Y) (hnd : B.orthogonal ⊤ = ⊥) :
    (doubleB B).orthogonal ⊤ = ⊥ := by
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

/-- **The toral bound for the doubled anomaly**: `ι(ω ⊕ ω) ≤ 2 e + t` with `t = dim Y`,
`e = dim X − dim Y`, i.e. `ι(ω ⊕ ω) + dim Y ≤ 2 dim X`. -/
theorem isoIndex_osum_self_le_of_toral (ω : X → ZMod 2) (j : Y →ₗ[ZMod 2] X)
    (hj : Function.Injective j) (B : LinearMap.BilinForm (ZMod 2) Y)
    (hq : IsQuadWith (fun y => ω (j y)) B) (hnd : B.orthogonal ⊤ = ⊥) :
    isoIndex (osum ω ω) + finrank (ZMod 2) Y ≤ 2 * finrank (ZMod 2) X := by
  have hq2 : IsQuadWith (fun y => osum ω ω (LinearMap.prodMap j j y)) (doubleB B) := by
    intro x y
    simp only [osum, doubleB_apply, LinearMap.prodMap_apply, Prod.fst_add, Prod.snd_add, map_add]
    have e1 := hq x.1 y.1
    have e2 := hq x.2 y.2
    simp only [map_add] at e1 e2
    rw [e1, e2]
    ring
  have hj2 : Function.Injective (LinearMap.prodMap j j) := by
    intro x y h
    simp only [LinearMap.prodMap_apply, Prod.mk.injEq] at h
    exact Prod.ext (hj h.1) (hj h.2)
  have := two_mul_isoIndex_add_le_of_toral (osum ω ω) (LinearMap.prodMap j j) hj2 (doubleB B)
    hq2 (doubleB_nondeg B hnd)
  rw [Module.finrank_prod, Module.finrank_prod] at this
  omega

/-- **The moved-piece bound from the image bound.**  If the toral part of the moved anomaly module
is quadratic with nondegenerate polar form and the image bound `4 (2 e + t) ≤ 5 m + 4 δ` holds
(`t = dim Y`, `e = dim X − dim Y`), then `L_rel^cub : 4 ι(ω ⊕ ω) ≤ 5 m + 4 δ`. -/
theorem movedLrel_of_toral (ω : X → ZMod 2) (j : Y →ₗ[ZMod 2] X)
    (hj : Function.Injective j) (B : LinearMap.BilinForm (ZMod 2) Y)
    (hq : IsQuadWith (fun y => ω (j y)) B) (hnd : B.orthogonal ⊤ = ⊥) (m δ : ℕ)
    (himg : 4 * (2 * finrank (ZMod 2) X - finrank (ZMod 2) Y) ≤ 5 * m + 4 * δ) :
    4 * isoIndex (osum ω ω) ≤ 5 * m + 4 * δ := by
  have := isoIndex_osum_self_le_of_toral ω j hj B hq hnd
  omega

/-- The special case `t = m + δ` (toral module of the expected size): the moved-piece bound
follows from `8 e ≤ m`, `e = dim X − dim Y`. -/
theorem movedLrel_of_toral_image (ω : X → ZMod 2) (j : Y →ₗ[ZMod 2] X)
    (hj : Function.Injective j) (B : LinearMap.BilinForm (ZMod 2) Y)
    (hq : IsQuadWith (fun y => ω (j y)) B) (hnd : B.orthogonal ⊤ = ⊥) (m δ : ℕ)
    (ht : finrank (ZMod 2) Y = m + δ)
    (he : 8 * (finrank (ZMod 2) X - finrank (ZMod 2) Y) ≤ m) :
    4 * isoIndex (osum ω ω) ≤ 5 * m + 4 * δ := by
  have hle : finrank (ZMod 2) Y ≤ finrank (ZMod 2) X := LinearMap.finrank_le_finrank_of_injective hj
  apply movedLrel_of_toral ω j hj B hq hnd m δ
  omega

end Toral

/-! ## §2 Degree and linear structures alone give no bound -/

section NoDegreeBound

/-- `a` is a linear structure of `ω`: the derivative `x ↦ ω (x + a) + ω x` is constant. -/
def IsLinStruct {X : Type*} [Add X] (ω : X → ZMod 2) (a : X) : Prop :=
  ∃ k : ZMod 2, ∀ x, ω (x + a) + ω x = k

/-- The cubic `ω₅(x) = x₀ (x₁ x₂ + x₃ x₄)` on `F₂⁵`. -/
def omega5 (x : Fin 5 → ZMod 2) : ZMod 2 := x 0 * (x 1 * x 2 + x 3 * x 4)

/-- `ω₅` has no nonzero linear structure. -/
theorem omega5_no_linStruct : ∀ a : Fin 5 → ZMod 2, a ≠ 0 → ¬ IsLinStruct omega5 a := by
  intro a ha ⟨k, hk⟩
  -- evaluate the derivative at two points where it differs
  have key : ∀ a : Fin 5 → ZMod 2, a ≠ 0 → ∃ x y : Fin 5 → ZMod 2,
      omega5 (x + a) + omega5 x ≠ omega5 (y + a) + omega5 y := by decide
  obtain ⟨x, y, hxy⟩ := key a ha
  exact hxy ((hk x).trans (hk y).symm)

/-- The hyperplane `x₀ = 0`. -/
def hyp5 : Submodule (ZMod 2) (Fin 5 → ZMod 2) :=
  LinearMap.ker (LinearMap.proj 0 : (Fin 5 → ZMod 2) →ₗ[ZMod 2] ZMod 2)

lemma finrank_hyp5 : finrank (ZMod 2) hyp5 = 4 := by
  have hs : Function.Surjective (LinearMap.proj 0 : (Fin 5 → ZMod 2) →ₗ[ZMod 2] ZMod 2) := by
    intro z
    exact ⟨fun _ => z, rfl⟩
  have h := LinearMap.finrank_range_add_finrank_ker
    (LinearMap.proj 0 : (Fin 5 → ZMod 2) →ₗ[ZMod 2] ZMod 2)
  rw [LinearMap.range_eq_top.2 hs, finrank_top, Module.finrank_self,
    Module.finrank_fin_fun] at h
  unfold hyp5
  omega

lemma omega5_iso_hyp5 : IsIso omega5 hyp5 := by
  intro x hx
  have h0 : x 0 = 0 := hx
  simp [omega5, h0]

/-- **Degree `3` and no linear structures do not bound the doubled isotropic index.**
`ω₅ = x₀ (x₁ x₂ + x₃ x₄)` on `F₂⁵` is cubic, has `ω₅(0) = 0` and no nonzero linear structure,
but `ι(ω₅) ≥ 4` and `ι(ω₅ ⊕ ω₅) ≥ 8`, so `5 · 5 < 4 ι(ω₅ ⊕ ω₅)`: the analogue of the moved-piece
bound fails. -/
theorem cubic_no_linStruct_large_iso :
    omega5 0 = 0 ∧ (∀ a, a ≠ 0 → ¬ IsLinStruct omega5 a) ∧
      4 ≤ isoIndex omega5 ∧ 8 ≤ isoIndex (osum omega5 omega5) ∧
        5 * 5 < 4 * isoIndex (osum omega5 omega5) := by
  have h1 : 4 ≤ isoIndex omega5 := finrank_hyp5 ▸ finrank_le_isoIndex omega5_iso_hyp5
  have h0 : omega5 0 = 0 := by simp [omega5]
  have h2 : 8 ≤ isoIndex (osum omega5 omega5) := by
    have := isoIndex_osum_ge omega5 omega5 h0 h0
    omega
  refine ⟨h0, omega5_no_linStruct, h1, h2, by omega⟩

end NoDegreeBound

end B905.LatticeL.R57
