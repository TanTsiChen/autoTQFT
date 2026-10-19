import Mathlib

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent
open Matrix

namespace B905.LatticeL.R15

variable {n : ℕ}

def rowFixSub (x : Matrix (Fin n) (Fin n) (ZMod 2)) : Submodule (ZMod 2) (Fin n → ZMod 2) :=
  LinearMap.ker (Matrix.vecMulLinear x - LinearMap.id)

lemma mem_rowFixSub (x : Matrix (Fin n) (Fin n) (ZMod 2)) (v : Fin n → ZMod 2) :
    v ∈ rowFixSub x ↔ v ᵥ* x = v := by
  simp only [rowFixSub, LinearMap.mem_ker, LinearMap.sub_apply, Matrix.vecMulLinear_apply,
    LinearMap.id_apply, sub_eq_zero]

lemma single_vecMul_eq (x : Matrix (Fin n) (Fin n) (ZMod 2)) (i : Fin n) :
    Pi.single i 1 ᵥ* x = x i := by
  funext j
  simp [vecMul, dotProduct, Pi.single_apply]

lemma eq_of_vecMul_eq {x y : Matrix (Fin n) (Fin n) (ZMod 2)} (h : ∀ u, u ᵥ* x = u ᵥ* y) :
    x = y := by
  ext i j
  have := congrFun (h (Pi.single i 1)) j
  rwa [single_vecMul_eq, single_vecMul_eq] at this

lemma rowFixSub_ne_top {x : Matrix (Fin n) (Fin n) (ZMod 2)} (hx : x ≠ 1) : rowFixSub x ≠ ⊤ := by
  intro h
  apply hx
  apply eq_of_vecMul_eq
  intro u
  rw [vecMul_one]
  exact (mem_rowFixSub x u).1 (h ▸ Submodule.mem_top)

/-- The functional `v ↦ z ⬝ (N v)`. -/
def phiz (N : Matrix (Fin n) (Fin n) (ZMod 2)) (z : Fin n → ZMod 2) :
    (Fin n → ZMod 2) →ₗ[ZMod 2] ZMod 2 where
  toFun v := z ⬝ᵥ (N *ᵥ v)
  map_add' v w := by rw [mulVec_add, dotProduct_add]
  map_smul' s v := by rw [mulVec_smul, dotProduct_smul]; rfl

lemma bil_invariant {N x : Matrix (Fin n) (Fin n) (ZMod 2)} (hx : x * N * xᵀ = N)
    (u h : Fin n → ZMod 2) : (u ᵥ* x) ⬝ᵥ (N *ᵥ (h ᵥ* x)) = u ⬝ᵥ (N *ᵥ h) := by
  rw [← dotProduct_mulVec, ← mulVec_transpose, mulVec_mulVec, mulVec_mulVec, hx]

lemma zmod2_eq_of_iff (a b : ZMod 2) (h : a = 0 ↔ b = 0) : a = b := by
  revert a b; decide

lemma eq_of_orth {N : Matrix (Fin n) (Fin n) (ZMod 2)} {N' : Matrix (Fin n) (Fin n) (ZMod 2)}
    (hN : N * N' = 1) (H : Submodule (ZMod 2) (Fin n → ZMod 2)) (hH : n ≤ Module.finrank (ZMod 2) H + 1)
    {z1 z2 : Fin n → ZMod 2} (hz1 : z1 ≠ 0) (hz2 : z2 ≠ 0)
    (h1 : ∀ h ∈ H, z1 ⬝ᵥ (N *ᵥ h) = 0) (h2 : ∀ h ∈ H, z2 ⬝ᵥ (N *ᵥ h) = 0) : z1 = z2 := by
  have hnz : ∀ z : Fin n → ZMod 2, (∀ v, z ⬝ᵥ (N *ᵥ v) = 0) → z = 0 := by
    intro z hz
    have hzN : z ᵥ* N = 0 := by
      funext j
      have := hz (Pi.single j 1)
      rw [dotProduct_mulVec, dotProduct_single, mul_one] at this
      exact this
    calc z = z ᵥ* (N * N') := by rw [hN, vecMul_one]
      _ = 0 := by rw [← vecMul_vecMul, hzN, zero_vecMul]
  have hker : ∀ z : Fin n → ZMod 2, z ≠ 0 → (∀ h ∈ H, z ⬝ᵥ (N *ᵥ h) = 0) →
      LinearMap.ker (phiz N z) = H := by
    intro z hz hzH
    symm
    apply Submodule.eq_of_le_of_finrank_le
    · intro h hh
      exact hzH h hh
    · have hne : LinearMap.ker (phiz N z) ≠ ⊤ := by
        intro htop
        apply hz
        apply hnz
        intro v
        have : v ∈ LinearMap.ker (phiz N z) := htop ▸ Submodule.mem_top
        exact this
      have := Submodule.finrank_lt hne
      rw [Module.finrank_fin_fun] at this
      omega
  have k1 := hker z1 hz1 h1
  have k2 := hker z2 hz2 h2
  have hall : ∀ v, z1 ⬝ᵥ (N *ᵥ v) = z2 ⬝ᵥ (N *ᵥ v) := by
    intro v
    apply zmod2_eq_of_iff
    have e1 : z1 ⬝ᵥ (N *ᵥ v) = 0 ↔ v ∈ H := by rw [← k1]; rfl
    have e2 : z2 ⬝ᵥ (N *ᵥ v) = 0 ↔ v ∈ H := by rw [← k2]; rfl
    rw [e1, e2]
  have : z1 - z2 = 0 := hnz _ (fun v => by rw [sub_dotProduct, hall v, sub_self])
  exact sub_eq_zero.1 this

/-- **Two distinct nontrivial isometries have common fixed space of codimension ≥ 2.** -/
theorem finrank_rowFix_inf_add_two_le {N N' x y : Matrix (Fin n) (Fin n) (ZMod 2)}
    (hN : N * N' = 1) (hx : x * N * xᵀ = N) (hy : y * N * yᵀ = N) (hx1 : x ≠ 1) (hy1 : y ≠ 1)
    (hxy : x ≠ y) : Module.finrank (ZMod 2) ↥(rowFixSub x ⊓ rowFixSub y) + 2 ≤ n := by
  by_contra hlt
  push_neg at hlt
  set W := rowFixSub x ⊓ rowFixSub y
  have fx := Submodule.finrank_lt (rowFixSub_ne_top hx1)
  have fy := Submodule.finrank_lt (rowFixSub_ne_top hy1)
  rw [Module.finrank_fin_fun] at fx fy
  have hWx : W = rowFixSub x := Submodule.eq_of_le_of_finrank_le inf_le_left (by omega)
  have hWy : W = rowFixSub y := Submodule.eq_of_le_of_finrank_le inf_le_right (by omega)
  have hWn : n ≤ Module.finrank (ZMod 2) W + 1 := by omega
  have horth : ∀ (s : Matrix (Fin n) (Fin n) (ZMod 2)), s * N * sᵀ = N → W = rowFixSub s →
      ∀ u, ∀ h ∈ W, (u ᵥ* s - u) ⬝ᵥ (N *ᵥ h) = 0 := by
    intro s hs hW u h hh
    have hhs : h ᵥ* s = h := (mem_rowFixSub s h).1 (hW ▸ hh)
    rw [sub_dotProduct]
    conv_lhs => rw [← hhs]
    rw [bil_invariant hs, hhs, sub_self]
  apply hxy
  apply eq_of_vecMul_eq
  intro u
  by_cases hu : u ∈ W
  · rw [(mem_rowFixSub x u).1 (hWx ▸ hu), (mem_rowFixSub y u).1 (hWy ▸ hu)]
  · have hz1 : u ᵥ* x - u ≠ 0 := by
      intro h0; apply hu; rw [hWx, mem_rowFixSub]; exact sub_eq_zero.1 h0
    have hz2 : u ᵥ* y - u ≠ 0 := by
      intro h0; apply hu; rw [hWy, mem_rowFixSub]; exact sub_eq_zero.1 h0
    have := eq_of_orth hN W hWn hz1 hz2 (horth x hx hWx u) (horth y hy hWy u)
    exact sub_left_injective this

lemma card_submodule (W : Submodule (ZMod 2) (Fin n → ZMod 2)) :
    Nat.card W = 2 ^ Module.finrank (ZMod 2) W := by
  classical
  rw [Nat.card_eq_fintype_card, Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]

end B905.LatticeL.R15
