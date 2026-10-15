import Mathlib.RingTheory.SimpleModule.Basic
import Mathlib.LinearAlgebra.TensorProduct.Basic
import Mathlib.LinearAlgebra.Projection
import Mathlib.LinearAlgebra.Basis.VectorSpace
import Mathlib.Analysis.Complex.Basic

/-!
# Separable algebras are semisimple

If a `ℂ`-algebra `R` has a separability element `s ∈ R ⊗ R` (`m(s) = 1` and
`(b ⊗ 1) s = s (1 ⊗ b)` for all `b`), then every left ideal of `R` has an `R`-linear complement:
average a `ℂ`-linear projection `q` onto it as `x ↦ ∑ s₁ q(s₂ x)`.
-/

noncomputable section

namespace AutoTQFT

open TensorProduct

variable {R : Type*} [Ring R] [Algebra ℂ R]

/-- The averaging map `u ⊗ v ↦ u q(v x)`. -/
def sepAvg (q : R →ₗ[ℂ] R) (x : R) : R ⊗[ℂ] R →ₗ[ℂ] R :=
  TensorProduct.lift (LinearMap.mk₂ ℂ (fun u v => u * q (v * x))
    (fun _ _ _ => by simp [add_mul]) (fun _ _ _ => by simp)
    (fun _ _ _ => by simp [add_mul, mul_add]) (fun _ _ _ => by simp))

theorem sepAvg_tmul (q : R →ₗ[ℂ] R) (x u v : R) : sepAvg q x (u ⊗ₜ v) = u * q (v * x) := rfl

theorem sepAvg_add (q : R →ₗ[ℂ] R) (x y : R) (z : R ⊗[ℂ] R) :
    sepAvg q (x + y) z = sepAvg q x z + sepAvg q y z := by
  induction z using TensorProduct.inductionOn with
  | tmul u v => simp [sepAvg_tmul, mul_add]
  | add a b ha hb => simp only [map_add, ha, hb]; abel

theorem sepAvg_smul (q : R →ₗ[ℂ] R) (c : ℂ) (x : R) (z : R ⊗[ℂ] R) :
    sepAvg q (c • x) z = c • sepAvg q x z := by
  induction z using TensorProduct.inductionOn with
  | tmul u v => simp [sepAvg_tmul]
  | add a b ha hb => simp only [map_add, ha, hb, smul_add]

theorem sepAvg_mulLeft (q : R →ₗ[ℂ] R) (x b : R) (z : R ⊗[ℂ] R) :
    sepAvg q x (TensorProduct.map (LinearMap.mulLeft ℂ b) LinearMap.id z) = b * sepAvg q x z := by
  induction z using TensorProduct.inductionOn with
  | tmul u v => simp [sepAvg_tmul, mul_assoc]
  | add a c ha hc => simp only [map_add, ha, hc, mul_add]

theorem sepAvg_mulRight (q : R →ₗ[ℂ] R) (x b : R) (z : R ⊗[ℂ] R) :
    sepAvg q x (TensorProduct.map LinearMap.id (LinearMap.mulRight ℂ b) z) =
      sepAvg q (b * x) z := by
  induction z using TensorProduct.inductionOn with
  | tmul u v => simp [sepAvg_tmul, mul_assoc]
  | add a c ha hc => simp only [map_add, ha, hc]

/-- **A separable algebra is semisimple.** -/
theorem isSemisimpleRing_of_sep (s : R ⊗[ℂ] R)
    (hs1 : TensorProduct.lift (LinearMap.mul ℂ R) s = 1)
    (hs2 : ∀ b : R, TensorProduct.map (LinearMap.mulLeft ℂ b) LinearMap.id s =
      TensorProduct.map LinearMap.id (LinearMap.mulRight ℂ b) s) : IsSemisimpleRing R := by
  refine { exists_isCompl := fun N => ?_ }
  obtain ⟨C, hC⟩ := exists_isCompl (N.restrictScalars ℂ)
  set q : R →ₗ[ℂ] R := (N.restrictScalars ℂ).subtype ∘ₗ Submodule.projectionOnto _ C hC
  have hqN : ∀ x, q x ∈ N := fun x => (Submodule.projectionOnto _ C hC x).2
  have hqid : ∀ x ∈ N, q x = x := fun x hx => by
    simp only [q, LinearMap.comp_apply, Submodule.subtype_apply]
    rw [Submodule.projectionOnto_apply_left hC ⟨x, hx⟩]
  -- the averaged projection
  have hlin : ∀ (b x : R), sepAvg q (b * x) s = b * sepAvg q x s := by
    intro b x
    rw [← sepAvg_mulRight, ← hs2, sepAvg_mulLeft]
  let p : R →ₗ[R] R :=
    { toFun := fun x => sepAvg q x s
      map_add' := fun x y => sepAvg_add q x y s
      map_smul' := fun b x => by simpa using hlin b x }
  have hpN : ∀ x, p x ∈ N := by
    intro x
    show sepAvg q x s ∈ N
    have : ∀ z : R ⊗[ℂ] R, sepAvg q x z ∈ N := by
      intro z
      induction z using TensorProduct.inductionOn with
      | tmul u v => exact N.smul_mem u (hqN _)
      | add a c ha hc => rw [map_add]; exact N.add_mem ha hc
    exact this s
  have hpid : ∀ x ∈ N, p x = x := by
    intro x hx
    show sepAvg q x s = x
    have : ∀ z : R ⊗[ℂ] R, sepAvg q x z = TensorProduct.lift (LinearMap.mul ℂ R) z * x := by
      intro z
      induction z using TensorProduct.inductionOn with
      | tmul u v =>
        have hv : v * x ∈ N := N.smul_mem v hx
        rw [sepAvg_tmul, hqid _ hv]
        simp [mul_assoc]
      | add a c ha hc => rw [map_add, map_add, ha, hc, add_mul]
    rw [this, hs1, one_mul]
  refine ⟨LinearMap.ker p, ?_, ?_⟩
  · rw [Submodule.disjoint_def]
    intro x hx hk
    rw [← hpid x hx]
    exact hk
  · rw [codisjoint_iff, eq_top_iff]
    intro x _
    have hx : x = p x + (x - p x) := by abel
    rw [hx]
    refine Submodule.add_mem_sup (hpN x) ?_
    rw [LinearMap.mem_ker, map_sub, hpid _ (hpN x), sub_self]

end AutoTQFT
