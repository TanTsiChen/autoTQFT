import B905L_R46

/-!
# Round 47: the strengthened excess `e'(X) = dim X - dim D_X` and critical* configurations

For a configuration `X ≤ V4^ι` let `D_X = Dsp X` be the span of the support vectors and put
`eXs X = dim X - dim D_X` (no `+ ⟨1⟩`). Since `D_X ≤ D_X + ⟨1⟩`, `eX X ≤ eXs X`, so the
strengthened claim `8 · eXs X ≤ |supp X|` (Claim U*) implies Claim U (`8 · eX X ≤ |supp X|`).

A configuration is *critical** if every hyperplane `H` of `X` has `D_H = D_X`. Results:

* `bound_of_criticalS`: any bound `c · eXs X ≤ |supp X|` reduces to critical* configurations;
* `claimU_of_claimUs`: the strengthened bound implies the original one;
* `criticalS_critical`: critical* implies critical (Round 45);
* `criticalS_coord_ext`: in a critical* configuration a coordinate vanishing on a hyperplane
  vanishes on all of `X` (**no point atoms**);
* `criticalS_coord_surj`: in a critical* configuration every coordinate that is not identically
  zero maps `X` onto `V4` (all atoms are line atoms, kernels of codimension 2);
* `eXs_step`: the subspace induction step used in the Round 47 analysis.
-/

open Module
open B905.R40 B905.R45 B905.R46

namespace B905.R47

variable {ι : Type*}

/-- The strengthened excess `e'(X) = dim X - dim D_X`. -/
noncomputable def eXs (X : Submodule (ZMod 2) (ι → V4)) : ℤ :=
  (finrank (ZMod 2) X : ℤ) - finrank (ZMod 2) (Dsp X)

/-- `X` is critical*: every hyperplane `H` of `X` has the same span of supports. -/
def CriticalS (X : Submodule (ZMod 2) (ι → V4)) : Prop :=
  ∀ H : Submodule (ZMod 2) (ι → V4), H ≤ X →
    finrank (ZMod 2) H + 1 = finrank (ZMod 2) X → Dsp X ≤ Dsp H

/-- The kernel of coordinate `p` inside `X`. -/
def Ker (X : Submodule (ZMod 2) (ι → V4)) (p : ι) : Submodule (ZMod 2) (ι → V4) :=
  X ⊓ LinearMap.ker (LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => V4) p)

lemma mem_Ker {X : Submodule (ZMod 2) (ι → V4)} {p : ι} {x : ι → V4} :
    x ∈ Ker X p ↔ x ∈ X ∧ x p = 0 := by
  simp [Ker]

lemma Ker_le (X : Submodule (ZMod 2) (ι → V4)) (p : ι) : Ker X p ≤ X := inf_le_left

/-- Critical* implies critical. -/
theorem criticalS_critical {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) :
    Critical X := by
  intro H hHX hdim
  exact sup_le_sup_right (hX H hHX hdim) _

/-- In a critical* configuration a linear test on `𝔽₂^ι` vanishing on all supports of a
hyperplane vanishes on all supports of `X`. -/
theorem criticalS_functional_ext {H X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X)
    (f : (ι → ZMod 2) →ₗ[ZMod 2] ZMod 2) (hH : ∀ x ∈ H, f (sv x) = 0) :
    ∀ x ∈ X, f (sv x) = 0 := by
  have hle : Dsp H ≤ LinearMap.ker f := by
    unfold Dsp
    rw [Submodule.span_le]
    rintro _ ⟨x, hx, rfl⟩
    exact hH x hx
  intro x hx
  exact hle (hX H hHX hdim (sv_mem_Dsp hx))

/-- **No point atoms.** In a critical* configuration a coordinate that vanishes on a hyperplane
vanishes on the whole configuration. -/
theorem criticalS_coord_ext {H X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) (p : ι)
    (hH : ∀ x ∈ H, x p = 0) : ∀ x ∈ X, x p = 0 := by
  let f : (ι → ZMod 2) →ₗ[ZMod 2] ZMod 2 :=
    LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => ZMod 2) p
  have key : ∀ x : ι → V4, f (sv x) = 0 ↔ x p = 0 := fun x => sv_apply_eq_zero_iff x p
  intro x hx
  exact (key x).1 (criticalS_functional_ext hX hHX hdim f (fun y hy => (key y).2 (hH y hy)) x hx)

/-- In a critical* configuration, if two coordinates vanish simultaneously on a hyperplane, they
vanish simultaneously on the whole configuration. -/
theorem criticalS_pair_ext {H X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) (p q : ι)
    (hH : ∀ x ∈ H, (x p = 0 ↔ x q = 0)) : ∀ x ∈ X, (x p = 0 ↔ x q = 0) :=
  critical_pair_ext (criticalS_critical hX) hHX hdim p q hH

section Fin

variable [Fintype ι]

omit [Fintype ι] in
lemma Dsp_le_D1 (X : Submodule (ZMod 2) (ι → V4)) : Dsp X ≤ D1 X := le_sup_left

/-- `e(X) ≤ e'(X)`. -/
lemma eX_le_eXs (X : Submodule (ZMod 2) (ι → V4)) : eX X ≤ eXs X := by
  unfold eX eXs
  have := Submodule.finrank_mono (Dsp_le_D1 X)
  omega

/-- A hyperplane whose span of supports is strictly smaller has `e'` at least `e'(X)`. -/
lemma eXs_le_of_hyperplane {H X : Submodule (ZMod 2) (ι → V4)} (hHX : H ≤ X)
    (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) (hD : ¬ Dsp X ≤ Dsp H) :
    eXs X ≤ eXs H := by
  have hlt : Dsp H < Dsp X := lt_of_le_of_ne (Dsp_mono hHX) (fun h => hD h.ge)
  have hfin : finrank (ZMod 2) (Dsp H) < finrank (ZMod 2) (Dsp X) :=
    Submodule.finrank_lt_finrank_of_lt hlt
  unfold eXs
  omega

/-- **All atoms are line atoms.** In a critical* configuration every coordinate that is not
identically zero on `X` maps `X` onto `V4`. -/
theorem criticalS_coord_surj {X : Submodule (ZMod 2) (ι → V4)} (hX : CriticalS X) (p : ι)
    (hp : ∃ x ∈ X, x p ≠ 0) : ∀ v : V4, ∃ x ∈ X, x p = v := by
  let φ : X →ₗ[ZMod 2] V4 :=
    (LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => V4) p).comp X.subtype
  have hrange : LinearMap.range φ = ⊤ := by
    by_contra hne
    have hlt : finrank (ZMod 2) (LinearMap.range φ) < 2 := by
      have h := Submodule.finrank_lt_finrank_of_lt (lt_top_iff_ne_top.2 hne)
      rwa [finrank_top, finrank_V4] at h
    obtain ⟨x, hx, hxp⟩ := hp
    have hpos : finrank (ZMod 2) (LinearMap.range φ) ≠ 0 := by
      intro h0
      rw [Submodule.finrank_eq_zero] at h0
      have hmem : φ ⟨x, hx⟩ ∈ LinearMap.range φ := LinearMap.mem_range_self _ _
      rw [h0, Submodule.mem_bot] at hmem
      exact hxp hmem
    have hrn := LinearMap.finrank_range_add_finrank_ker φ
    have hH : finrank (ZMod 2) ((LinearMap.ker φ).map X.subtype) =
        finrank (ZMod 2) (LinearMap.ker φ) := Submodule.finrank_map_subtype_eq X _
    have hHX : (LinearMap.ker φ).map X.subtype ≤ X := by
      rintro _ ⟨y, _, rfl⟩; exact y.2
    have hdim : finrank (ZMod 2) ((LinearMap.ker φ).map X.subtype) + 1 =
        finrank (ZMod 2) X := by omega
    have hvan : ∀ y ∈ (LinearMap.ker φ).map X.subtype, y p = 0 := by
      rintro _ ⟨y, hy, rfl⟩; exact hy
    exact hxp (criticalS_coord_ext hX hHX hdim p hvan x hx)
  intro v
  obtain ⟨y, hy⟩ := (LinearMap.range_eq_top.1 hrange) v
  exact ⟨y, y.2, hy⟩

variable [DecidableEq ι]

/-- **Reduction to critical* configurations.** If `c · e'(X) ≤ |supp X|` holds for all
critical* configurations with a property `P` inherited by subspaces, it holds for all
configurations with `P`. -/
theorem bound_of_criticalS (P : Submodule (ZMod 2) (ι → V4) → Prop)
    (hP : ∀ X Y : Submodule (ZMod 2) (ι → V4), Y ≤ X → P X → P Y) (c : ℕ)
    (hcrit : ∀ X, P X → CriticalS X → (c : ℤ) * eXs X ≤ nsupp X) :
    ∀ X, P X → (c : ℤ) * eXs X ≤ nsupp X := by
  intro X
  induction h : finrank (ZMod 2) X using Nat.strong_induction_on generalizing X with
  | _ k ih =>
    intro hPX
    by_cases hc : CriticalS X
    · exact hcrit X hPX hc
    · unfold CriticalS at hc
      push_neg at hc
      obtain ⟨H, hHX, hdim, hD⟩ := hc
      have hH := ih (finrank (ZMod 2) H) (by omega) H rfl (hP X H hHX hPX)
      have he := eXs_le_of_hyperplane hHX hdim hD
      have hs : (nsupp H : ℤ) ≤ nsupp X := by exact_mod_cast nsupp_mono hHX
      have hc0 : (0 : ℤ) ≤ c := by positivity
      calc (c : ℤ) * eXs X ≤ c * eXs H := mul_le_mul_of_nonneg_left he hc0
        _ ≤ nsupp H := hH
        _ ≤ nsupp X := hs

/-- Claim U* implies Claim U. -/
theorem claimU_of_claimUs (P : Submodule (ZMod 2) (ι → V4) → Prop) (c : ℕ)
    (h : ∀ X, P X → (c : ℤ) * eXs X ≤ nsupp X) :
    ∀ X, P X → (c : ℤ) * eX X ≤ nsupp X := by
  intro X hX
  have hc0 : (0 : ℤ) ≤ c := by positivity
  exact le_trans (mul_le_mul_of_nonneg_left (eX_le_eXs X) hc0) (h X hX)

/-- **Subspace induction step.** If the bound holds for a subspace `W` and passing from `W` to
`X` raises `c · e'` by at most the number of new support coordinates, it holds for `X`. -/
theorem eXs_step (c : ℕ) {W X : Submodule (ZMod 2) (ι → V4)}
    (hW : (c : ℤ) * eXs W ≤ nsupp W)
    (hstep : (c : ℤ) * (eXs X - eXs W) ≤ (nsupp X : ℤ) - nsupp W) :
    (c : ℤ) * eXs X ≤ nsupp X := by
  nlinarith

end Fin

end B905.R47
