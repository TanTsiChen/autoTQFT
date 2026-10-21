import B905L_R45

/-!
# Round 46: support-pattern rigidity of critical configurations

For a critical configuration `X ≤ V4^ι` every hyperplane `H` has the same `D_H + ⟨1⟩` as `X`.
Consequently any linear test on `𝔽₂^ι` that kills `1` and all supports of `H` also kills all
supports of `X` (`critical_functional_ext`). The main instance (`critical_pair_ext`): if on a
hyperplane `H` the coordinates `p` and `q` vanish simultaneously, then they vanish
simultaneously on all of `X`. This is the formal core of the Round 46 kernel constraints
(distinct atom kernels cannot be nested with codimension difference one).
-/

open Module
open B905.R40 B905.R45

namespace B905.R46

variable {ι : Type*}

lemma qv_eq_zero_iff (u : V4) : qv u = 0 ↔ u = 0 := by
  obtain ⟨a, b⟩ := u
  fin_cases a <;> fin_cases b <;> decide

/-- A linear functional vanishing on `D_H + ⟨1⟩` vanishes on `D_X + ⟨1⟩` when `X` is critical
and `H` is a hyperplane of `X`. -/
theorem critical_functional_ext {H X : Submodule (ZMod 2) (ι → V4)} (hX : Critical X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X)
    (f : (ι → ZMod 2) →ₗ[ZMod 2] ZMod 2) (h1 : f oneV = 0)
    (hH : ∀ x ∈ H, f (sv x) = 0) : ∀ x ∈ X, f (sv x) = 0 := by
  have hle : D1 H ≤ LinearMap.ker f := by
    unfold D1 Dsp
    refine sup_le ?_ ?_
    · rw [Submodule.span_le]
      rintro _ ⟨x, hx, rfl⟩
      exact hH x hx
    · rw [Submodule.span_le]
      rintro _ rfl
      exact h1
  intro x hx
  have hmem : sv x ∈ D1 X := by
    unfold D1
    exact Submodule.mem_sup_left (Submodule.subset_span ⟨x, hx, rfl⟩)
  exact hle (hX H hHX hdim hmem)

/-- **Pair rigidity.** In a critical configuration, if two coordinates vanish simultaneously on
a hyperplane, they vanish simultaneously on the whole configuration. -/
theorem critical_pair_ext {H X : Submodule (ZMod 2) (ι → V4)} (hX : Critical X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) (p q : ι)
    (hH : ∀ x ∈ H, (x p = 0 ↔ x q = 0)) : ∀ x ∈ X, (x p = 0 ↔ x q = 0) := by
  let f : (ι → ZMod 2) →ₗ[ZMod 2] ZMod 2 := LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => ZMod 2) p +
    LinearMap.proj (R := ZMod 2) (φ := fun _ : ι => ZMod 2) q
  have h1 : f oneV = 0 := by
    simp [f, oneV]
    decide
  have key : ∀ x : ι → V4, f (sv x) = 0 ↔ (x p = 0 ↔ x q = 0) := by
    intro x
    simp only [f, LinearMap.add_apply, LinearMap.proj_apply, sv]
    rw [← qv_eq_zero_iff (x p), ← qv_eq_zero_iff (x q)]
    have h2 : ∀ a b : ZMod 2, a + b = 0 ↔ (a = 0 ↔ b = 0) := by decide
    exact h2 _ _
  intro x hx
  exact (key x).1 (critical_functional_ext hX hHX hdim f h1 (fun y hy => (key y).2 (hH y hy)) x hx)

/-- Zero-coordinate variant: if on a hyperplane `H` of a critical `X` coordinate `p` vanishes
exactly where a coordinate `q` does, and `q` vanishes identically on `X`, then so does `p`. -/
theorem critical_zero_ext {H X : Submodule (ZMod 2) (ι → V4)} (hX : Critical X)
    (hHX : H ≤ X) (hdim : finrank (ZMod 2) H + 1 = finrank (ZMod 2) X) (p q : ι)
    (hH : ∀ x ∈ H, (x p = 0 ↔ x q = 0)) (hq : ∀ x ∈ X, x q = 0) : ∀ x ∈ X, x p = 0 := by
  intro x hx
  exact (critical_pair_ext hX hHX hdim p q hH x hx).2 (hq x hx)

end B905.R46
