import B905L_R57_Toral


/-!
# Round 59 (part 2, abstract): the toral model alone cannot give the moved-piece bound when `8e > m`

Round 57's toral model (`R57.movedLrel_of_toral`): `X ⊇ Y` (`j : Y ↪ X`), `ω ∘ j` quadratic with
nondegenerate polar form, `t = dim Y`, `e = dim X − dim Y`.  It gives `ι(ω ⊕ ω) ≤ 2e + t`, hence the
moved-piece bound `4 ι(ω ⊕ ω) ≤ 5m + 4δ` whenever `8e ≤ m` and `t = m + δ`.

**`toral_model_sharp_e_two`**: in the sub-case `e = 2`, `m = t = 8`, `δ = 0` (so `8e = 16 > m`)
the toral-model hypotheses are satisfied by `ω(a, y) = q₈(y)` on `X = F₂² × F₂⁸`
(`q₈` hyperbolic), yet `ι(ω ⊕ ω) = 12` and `4 · 12 = 48 > 40 = 5m + 4δ`.  So in the regime
`8e > m` any proof of the moved-piece bound must use lattice input beyond the toral model (such as
the coupling of `R58`/`R59`): the abstract sub-case `e ≤ 2` is **false** for the toral model.
-/

open Module

namespace B905.LatticeL
namespace R59

open R56C R57

/-- The hyperbolic quadratic form on `F₂⁸`. -/
def q8 (y : Fin 8 → ZMod 2) : ZMod 2 := y 0 * y 1 + y 2 * y 3 + y 4 * y 5 + y 6 * y 7

/-- Its polar form, as a matrix. -/
def J8 : Matrix (Fin 8) (Fin 8) (ZMod 2) :=
  Matrix.of fun i j => if (i : ℕ) / 2 = (j : ℕ) / 2 ∧ i ≠ j then 1 else 0

/-- The polar form of `q8`. -/
noncomputable def B8 : LinearMap.BilinForm (ZMod 2) (Fin 8 → ZMod 2) := Matrix.toBilin' J8

lemma B8_apply (y z : Fin 8 → ZMod 2) :
    B8 y z = y 0 * z 1 + y 1 * z 0 + y 2 * z 3 + y 3 * z 2 + y 4 * z 5 + y 5 * z 4 +
      y 6 * z 7 + y 7 * z 6 := by
  rw [B8, Matrix.toBilin'_apply']
  simp only [dotProduct, Matrix.mulVec, Fin.sum_univ_eight, J8, Matrix.of_apply]
  simp (config := { decide := true })
  try ring

/-- The model anomaly on `X = F₂² × F₂⁸`: constant on the cosets of the toral part. -/
def omegaM (x : (Fin 2 → ZMod 2) × (Fin 8 → ZMod 2)) : ZMod 2 := q8 x.2

/-- The toral inclusion `Y = F₂⁸ ↪ X`. -/
def jM : (Fin 8 → ZMod 2) →ₗ[ZMod 2] (Fin 2 → ZMod 2) × (Fin 8 → ZMod 2) :=
  LinearMap.inr (ZMod 2) _ _

lemma jM_injective : Function.Injective jM := LinearMap.inr_injective

lemma omegaM_quad : IsQuadWith (fun y => omegaM (jM y)) B8 := by
  intro y z
  simp only [omegaM, jM, LinearMap.inr_apply, B8_apply, q8, Pi.add_apply]
  ring

lemma B8_nondeg : B8.orthogonal ⊤ = ⊥ := by
  rw [eq_bot_iff]
  intro z hz
  rw [LinearMap.BilinForm.mem_orthogonal_iff] at hz
  have h : ∀ i, B8 (Pi.single i 1) z = 0 := fun i => hz _ Submodule.mem_top
  rw [Submodule.mem_bot]
  funext k
  have := h 0; have := h 1; have := h 2; have := h 3
  have := h 4; have := h 5; have := h 6; have := h 7
  simp only [B8_apply, Pi.single_apply] at *
  simp (config := { decide := true }) at *
  fin_cases k <;> simp_all

/-- The isotropic subspace `{((a, y), (a', y))}` of `X × X`, as the range of an injective map. -/
def embM : ((Fin 2 → ZMod 2) × (Fin 2 → ZMod 2) × (Fin 8 → ZMod 2)) →ₗ[ZMod 2]
    ((Fin 2 → ZMod 2) × (Fin 8 → ZMod 2)) × ((Fin 2 → ZMod 2) × (Fin 8 → ZMod 2)) :=
  ((LinearMap.fst _ _ _).prod ((LinearMap.snd _ _ _).comp (LinearMap.snd _ _ _))).prod
    (((LinearMap.fst _ _ _).comp (LinearMap.snd _ _ _)).prod
      ((LinearMap.snd _ _ _).comp (LinearMap.snd _ _ _)))

lemma embM_injective : Function.Injective embM := by
  intro x x' h
  have h1 := congrArg (fun p => p.1.1) h
  have h2 := congrArg (fun p => p.2.1) h
  have h3 := congrArg (fun p => p.1.2) h
  simp only [embM, LinearMap.prod_apply, LinearMap.coe_comp, Function.comp_apply,
    LinearMap.fst_apply, LinearMap.snd_apply, Pi.prod] at h1 h2 h3
  exact Prod.ext h1 (Prod.ext h2 h3)

lemma embM_iso : IsIso (osum omegaM omegaM) (LinearMap.range embM) := by
  rintro _ ⟨⟨a, b, y⟩, rfl⟩
  simp only [osum, omegaM, embM, LinearMap.prod_apply, LinearMap.coe_fst, LinearMap.coe_snd,
    LinearMap.coe_comp, Function.comp_apply, Pi.prod]
  exact zmod2_add_self _

/-- **The toral model is sharp and does not give the moved-piece bound for `e = 2`, `m = 8`.**
The model `(X, Y, ω) = (F₂² × F₂⁸, F₂⁸, q₈ ∘ pr₂)` satisfies the hypotheses of
`R57.movedLrel_of_toral` (injective `j`, `ω ∘ j` quadratic with nondegenerate polar form) with
`t = dim Y = 8 = m + δ` (`m = 8`, `δ = 0`) and `e = dim X − dim Y = 2`, but
`ι(ω ⊕ ω) = 12` and `4 ι(ω ⊕ ω) = 48 > 40 = 5 m + 4 δ`. -/
theorem toral_model_sharp_e_two :
    Function.Injective jM ∧ IsQuadWith (fun y => omegaM (jM y)) B8 ∧ B8.orthogonal ⊤ = ⊥ ∧
    finrank (ZMod 2) (Fin 8 → ZMod 2) = 8 ∧
    finrank (ZMod 2) ((Fin 2 → ZMod 2) × (Fin 8 → ZMod 2)) = 2 + 8 ∧
    isoIndex (osum omegaM omegaM) = 12 ∧
    ¬ (4 * isoIndex (osum omegaM omegaM) ≤ 5 * 8 + 4 * 0) := by
  have hY : finrank (ZMod 2) (Fin 8 → ZMod 2) = 8 := Module.finrank_fin_fun _
  have hX : finrank (ZMod 2) ((Fin 2 → ZMod 2) × (Fin 8 → ZMod 2)) = 2 + 8 := by
    rw [Module.finrank_prod, Module.finrank_fin_fun, Module.finrank_fin_fun]
  have hup := isoIndex_osum_self_le_of_toral omegaM jM jM_injective B8 omegaM_quad B8_nondeg
  rw [hY, hX] at hup
  have hlow := finrank_le_isoIndex embM_iso
  rw [LinearMap.finrank_range_of_inj embM_injective] at hlow
  simp only [Module.finrank_prod, Module.finrank_fin_fun] at hlow
  have h12 : isoIndex (osum omegaM omegaM) = 12 := by omega
  exact ⟨jM_injective, omegaM_quad, B8_nondeg, hY, hX, h12, by omega⟩

end R59
end B905.LatticeL
