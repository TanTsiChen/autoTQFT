import B905L_R49
import B905L_R42_Data

/-!
# Round 49 (part 2): the frame codes of `L1`, `L2`, `L3` are doubly even

For an integer matrix `F` with `Fᵀ F = 2 G`, `G` symmetric with even diagonal, the *frame code*
`frameCode F` (the column space of `F` modulo `2`) is doubly even (`frameCode_doublyEven`): for
`z = F c` we have `z ⬝ z = 2 cᵀ G c ≡ 0 (mod 4)`, and `z ⬝ z ≡ #{i : z i odd} (mod 4)`.

Applied to the frame matrices `l1F`, `l2F`, `l3F` of Round 42 (`lkFᵀ lkF = 2 lkG`, kernel-checked
there) this gives the doubly-even property of the three frame codes of length `32`, hence the
first component of the type-zero hypothesis `TZ` for any configuration whose supports lie in a
frame code (`TZ_of_frame`), and the conditional diagonal bound `diag_bound_32_frame_dep`.
-/

open Module Finset Matrix
open B905.R40 B905.R43 B905.R45 B905.R47 B905.R48 B905.R49

namespace B905.R49

/-- The frame code: the column space of `F` modulo `2`. -/
def frameCode {n : ℕ} (F : Matrix (Fin n) (Fin n) ℤ) : Submodule (ZMod 2) (Fin n → ZMod 2) :=
  LinearMap.range (Matrix.mulVecLin (F.map (Int.castRingHom (ZMod 2))))

lemma sq_mod_four_int (k : ℤ) : (k * k) % 4 = if k % 2 = 1 then 1 else 0 := by
  have h := B905.R41.sq_mod_eight k
  have e : (k * k) % 4 = ((k * k) % 8) % 4 := (Int.emod_emod_of_dvd _ (by norm_num)).symm
  rw [e, h]
  split_ifs <;> omega

lemma dot_self_mod_four {n : ℕ} (z : Fin n → ℤ) :
    (z ⬝ᵥ z) % 4 = ((univ.filter (fun i => z i % 2 = 1)).card : ℤ) % 4 := by
  unfold dotProduct
  rw [Finset.sum_int_mod]
  simp_rw [sq_mod_four_int]
  rw [Finset.sum_boole]

/-- **Frame codes are doubly even.** -/
theorem frameCode_doublyEven {n : ℕ} (F G : Matrix (Fin n) (Fin n) ℤ)
    (hFG : Fᵀ * F = (2 : ℤ) • G) (hsym : Gᵀ = G) (heven : ∀ i, 2 ∣ G i i) :
    ∀ d ∈ frameCode F, 4 ∣ wt d := by
  rintro d ⟨cb, rfl⟩
  set c : Fin n → ℤ := fun i => ((cb i).val : ℤ) with hc
  have hcb : (Int.castRingHom (ZMod 2)) ∘ c = cb := by
    funext i
    simp [hc]
  set z := F *ᵥ c with hz
  have hd : Matrix.mulVecLin (F.map (Int.castRingHom (ZMod 2))) cb =
      (Int.castRingHom (ZMod 2)) ∘ z := by
    rw [Matrix.mulVecLin_apply, ← hcb, hz]
    funext i
    exact (RingHom.map_mulVec _ _ _ i).symm
  rw [hd]
  have hwt : wt ((Int.castRingHom (ZMod 2)) ∘ z) = (univ.filter (fun i => z i % 2 = 1)).card := by
    unfold wt
    congr 1
    ext i
    simp only [mem_filter, mem_univ, true_and, Function.comp_apply, eq_intCast, ne_eq]
    rw [ZMod.intCast_zmod_eq_zero_iff_dvd]
    omega
  rw [hwt]
  have hzz : z ⬝ᵥ z = 2 * (c ⬝ᵥ (G *ᵥ c)) := by
    rw [hz, Matrix.dotProduct_mulVec, Matrix.vecMul_mulVec, ← Matrix.mulVec_transpose,
      Matrix.transpose_mul, Matrix.transpose_transpose, hFG]
    rw [Matrix.smul_mulVec, smul_dotProduct, smul_eq_mul, dotProduct_comm]
  have hq := B905.LatticeL.K11.int_quad_even G hsym heven c
  have h4 : (z ⬝ᵥ z) % 4 = 0 := by
    rw [hzz]; obtain ⟨t, ht⟩ := hq; rw [ht]; omega
  have := dot_self_mod_four z
  rw [h4] at this
  omega

open B905.LatticeL.R42 in
/-- The frame code of `L1` is doubly even. -/
theorem l1FrameCode_doublyEven : ∀ d ∈ frameCode l1F, 4 ∣ wt d :=
  frameCode_doublyEven l1F l1G l1_frame l1G_symm l1G_even

open B905.LatticeL.R42 in
/-- The frame code of `L2` is doubly even. -/
theorem l2FrameCode_doublyEven : ∀ d ∈ frameCode l2F, 4 ∣ wt d :=
  frameCode_doublyEven l2F l2G l2_frame l2G_symm l2G_even

open B905.LatticeL.R42 in
/-- The frame code of `L3` is doubly even. -/
theorem l3FrameCode_doublyEven : ∀ d ∈ frameCode l3F, 4 ∣ wt d :=
  frameCode_doublyEven l3F l3G l3_frame l3G_symm l3G_even

/-- **Type-zero data from frame-supported diagonal data.**  If all supports of `X` lie in a doubly
even code `C`, the group law holds modulo `A₀` and every element is of type zero, then `TZ A₀ X`. -/
theorem TZ_of_code {n : ℕ} (C : Submodule (ZMod 2) (Fin n → ZMod 2)) (hC : ∀ d ∈ C, 4 ∣ wt d)
    (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)) (X : Submodule (ZMod 2) (Fin n → V4))
    (hsv : ∀ x ∈ X, sv x ∈ C) (μ : (Fin n → V4) → (Fin n → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) : TZ A₀ X :=
  ⟨fun x hx => hC _ (hsv x hx), μ, hμ, htyp⟩

open B905.LatticeL.R42 in
/-- **Conditional diagonal bound for `L1`, `L2`, `L3`.**  Let `F` be one of the three frame
matrices.  For diagonal data with supports in the frame code (group law modulo `A₀`, all elements
of type zero), Claim U* on the dependent-atom part of `RemainingClass2` gives
`dim X + dim A₀ ≤ 36`, i.e. `r ≤ 20`. -/
theorem diag_bound_32_frame_dep (F : Matrix (Fin 32) (Fin 32) ℤ) (hF : F = l1F ∨ F = l2F ∨ F = l3F)
    (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hU : ∀ X, TZ A₀ X → RemainingClass2 X → ¬ AtomIndep X → (8 : ℤ) * eXs X ≤ nsupp X)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (hsv : ∀ x ∈ X, sv x ∈ frameCode F)
    (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 36 := by
  have hC : ∀ d ∈ frameCode F, 4 ∣ wt d := by
    rcases hF with rfl | rfl | rfl
    · exact l1FrameCode_doublyEven
    · exact l2FrameCode_doublyEven
    · exact l3FrameCode_doublyEven
  exact diag_bound_32_of_ustar_dep A₀ hU X (fun x hx => hC _ (hsv x hx)) μ hμ htyp

end B905.R49
