import B905L_R32_Reduce
import B905L_R25_Vrep


/-!
# Round 33 (part 1): frame coordinates, spinor phases and the vector representation on `D16⁺`

This is the `D16⁺` analogue of the `E8 = D8⁺` modules of Rounds 24–25.  Every lifted action on
`D16⁺` is frame-monomial (`R32.liftedAction_monomial`): its matrices permute the 32 frame
vectors `±2e_k` of `D16 ⊂ D16⁺`.

* `std16 x = (dBm x)/2`: standard coordinates of a `D16` vector (`IsD16 x`, i.e. `x 15` even).
* `Sbm16 S`: the signed permutation matrix of a frame-monomial `S` in standard coordinates.
* `Pm16`, `oo16`, `Qm16`: the phase in the frame cocycle convention, and its extension
  `Qm16 a : ℤ^16 → ℤ/2^{r+2}` to the weight lattice (`Qm16_stdOf`).
* `Delta16 a b ∈ F₂`: the projectivity defect (`Qm16_cocycle`).
* `rhoV16`: the projective representation of `F₂^r` on `V = ℂ^32` (basis: the 32 weights `±e_k`
  of the vector representation of `so(32)`), `rhoV16_projRep`, `rhoV16_iso`, `trace_rhoV16`.
-/

open Matrix

namespace B905.LatticeL
namespace R33

open K11 R13 R16 R20 R21 R24 R25 R32

variable {r : ℕ}

/-! ### Constants -/

/-- `4 dBm⁻¹`: its columns are the lattice coordinates of the frame vectors `2e_k`. -/
def dcL16 : Matrix (Fin 16) (Fin 16) ℤ :=
  !![1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4]

/-- The basis `(2e₀, e₀+e₁, …, e₀+e₁₅)` of `D16`, in lattice coordinates. -/
def B16 : Matrix (Fin 16) (Fin 16) ℤ :=
  !![1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0;
    0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2]

/-- The same basis in standard coordinates. -/
def M16 : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i j =>
  if i.val = 0 then (if j.val = 0 then 2 else 1) else if i = j then 1 else 0

/-- `2 B16⁻¹`. -/
def B16inv2 : Matrix (Fin 16) (Fin 16) ℤ :=
  !![2, 0, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -7;
    0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]

/-- The frame cocycle matrix `Low_{ij} = [i > j]`. -/
def Low16 : Matrix (Fin 16) (Fin 16) ℤ := fun i j => if j < i then 1 else 0

/-- The comparison matrix `B16ᵀ C B16 − M16ᵀ Low M16`. -/
def Gm16 : Matrix (Fin 16) (Fin 16) ℤ :=
  !![2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2;
    0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, 0]

lemma dBm_mul_dcL16 : dBm * dcL16 = (4 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ) := by
  decide +kernel

lemma dcL16_mul_dBm : dcL16 * dBm = (4 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ) := by
  decide +kernel

lemma dBm_B16 : dBm * B16 = (2 : ℤ) • M16 := by decide +kernel

lemma B16_B16inv2 : B16 * B16inv2 = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ) := by
  decide +kernel

lemma Gm16_eq : Gm16 = B16ᵀ * lowerC d16G * B16 - M16ᵀ * Low16 * M16 := by decide +kernel

lemma Gm16_symEven : SymEven Gm16 := by
  constructor
  · intro i j; revert i j; decide
  · intro i; revert i; decide

lemma B16inv2_col (i k : Fin 16) (hk : k ≠ 15) : 2 ∣ B16inv2 i k := by
  rw [Int.dvd_iff_emod_eq_zero]; revert i k; decide

lemma dBm_col (i k : Fin 16) (hk : k ≠ 15) : 2 ∣ dBm i k := by
  rw [Int.dvd_iff_emod_eq_zero]; revert i k; decide

lemma smul_four_cancel16 {S T : Matrix (Fin 16) (Fin 16) ℤ} (h : (4 : ℤ) • S = (4 : ℤ) • T) :
    S = T := by
  ext i j
  have := congrFun (congrFun h i) j
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  omega

/-! ### Bilinear helpers -/

lemma even_mulVec_of16 {M : Matrix (Fin 16) (Fin 16) ℤ} (hM : ∀ i k, k ≠ 15 → 2 ∣ M i k)
    {x : Fin 16 → ℤ} (hx : 2 ∣ x 15) (i : Fin 16) : 2 ∣ (M *ᵥ x) i := by
  simp only [mulVec, dotProduct]
  refine Finset.dvd_sum (fun k _ => ?_)
  by_cases hk : k = 15
  · subst hk; exact Dvd.dvd.mul_left hx _
  · exact Dvd.dvd.mul_right (hM i k hk) _

/-! ### `D16` coordinates -/

/-- `D16 = {x | x 15 even}` inside `D16⁺` (lattice coordinates). -/
def IsD16 (x : Fin 16 → ℤ) : Prop := 2 ∣ x 15

instance : DecidablePred IsD16 := fun x => inferInstanceAs (Decidable (2 ∣ x 15))

/-- Coordinates of a `D16` vector in the basis `B16`. -/
def coord16 (x : Fin 16 → ℤ) : Fin 16 → ℤ := fun k => (B16inv2 *ᵥ x) k / 2

/-- Standard coordinates `(dBm x)/2` of a `D16` vector. -/
def std16 (x : Fin 16 → ℤ) : Fin 16 → ℤ := fun k => (dBm *ᵥ x) k / 2

lemma isD16_add {x y : Fin 16 → ℤ} (hx : IsD16 x) (hy : IsD16 y) : IsD16 (x + y) := by
  unfold IsD16 at *; simp only [Pi.add_apply]; exact dvd_add hx hy

lemma isD16_neg {x : Fin 16 → ℤ} (hx : IsD16 x) : IsD16 (-x) := by
  unfold IsD16 at *; simp only [Pi.neg_apply]; exact (dvd_neg).2 hx

lemma two_coord16 {x : Fin 16 → ℤ} (hx : IsD16 x) : (2 : ℤ) • coord16 x = B16inv2 *ᵥ x := by
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, coord16]
  exact Int.mul_ediv_cancel' (even_mulVec_of16 B16inv2_col hx k)

lemma two_std16 {x : Fin 16 → ℤ} (hx : IsD16 x) : (2 : ℤ) • std16 x = dBm *ᵥ x := by
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, std16]
  exact Int.mul_ediv_cancel' (even_mulVec_of16 dBm_col hx k)

lemma smul_two_cancel16 {x y : Fin 16 → ℤ} (h : (2 : ℤ) • x = (2 : ℤ) • y) : x = y := by
  funext k
  have := congrFun h k
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

lemma B16_coord16 {x : Fin 16 → ℤ} (hx : IsD16 x) : B16 *ᵥ coord16 x = x := by
  apply smul_two_cancel16
  rw [← mulVec_smul, two_coord16 hx, mulVec_mulVec, B16_B16inv2, smul_mulVec, one_mulVec]

lemma M16_coord16 {x : Fin 16 → ℤ} (hx : IsD16 x) : M16 *ᵥ coord16 x = std16 x := by
  apply smul_two_cancel16
  rw [two_std16 hx, ← mulVec_smul]
  calc M16 *ᵥ ((2 : ℤ) • coord16 x) = ((2 : ℤ) • M16) *ᵥ coord16 x := by
        rw [smul_mulVec, mulVec_smul]
    _ = dBm *ᵥ (B16 *ᵥ coord16 x) := by rw [← dBm_B16, mulVec_mulVec]
    _ = dBm *ᵥ x := by rw [B16_coord16 hx]

lemma coord16_add {x y : Fin 16 → ℤ} (hx : IsD16 x) (hy : IsD16 y) :
    coord16 (x + y) = coord16 x + coord16 y := by
  apply smul_two_cancel16
  rw [two_coord16 (isD16_add hx hy), smul_add, two_coord16 hx, two_coord16 hy, mulVec_add]

lemma std16_add {x y : Fin 16 → ℤ} (hx : IsD16 x) (hy : IsD16 y) :
    std16 (x + y) = std16 x + std16 y := by
  apply smul_two_cancel16
  rw [two_std16 (isD16_add hx hy), smul_add, two_std16 hx, two_std16 hy, mulVec_add]

lemma isD16_iff_dBm (x : Fin 16 → ℤ) : IsD16 x ↔ ∀ k, 2 ∣ (dBm *ᵥ x) k := by
  constructor
  · intro hx k; exact even_mulVec_of16 dBm_col hx k
  · intro h
    have h15 := h 15
    have e : (dBm *ᵥ x) 15 = x 15 := by
      simp [mulVec, dotProduct, dBm, Fin.sum_univ_succ]
    rw [e] at h15; exact h15

/-! ### The cocycle comparison on `D16` -/

/-- The quadratic correction `g(x) = ∑_{i<j} Gm_ij c_i c_j` (`c = coord16 x`). -/
def g16 (x : Fin 16 → ℤ) : ZMod 2 := quadUp Gm16 (coord16 x)

lemma g16_add {x y : Fin 16 → ℤ} (hx : IsD16 x) (hy : IsD16 y) :
    g16 (x + y) = g16 x + g16 y + (((coord16 x ⬝ᵥ (Gm16 *ᵥ coord16 y)) : ℤ) : ZMod 2) := by
  unfold g16
  rw [coord16_add hx hy, quadUp_add Gm16 Gm16_symEven]

lemma cocycle_compare16_int {x y : Fin 16 → ℤ} (hx : IsD16 x) (hy : IsD16 y) :
    x ⬝ᵥ (lowerC d16G *ᵥ y) =
      coord16 x ⬝ᵥ (Gm16 *ᵥ coord16 y) + std16 x ⬝ᵥ (Low16 *ᵥ std16 y) := by
  conv_lhs => rw [← B16_coord16 hx, ← B16_coord16 hy]
  rw [← M16_coord16 hx, ← M16_coord16 hy, R24.bil_conj, R24.bil_conj, Gm16_eq, sub_mulVec,
    dotProduct_sub]
  ring

lemma cocycle_compare16 {x y : Fin 16 → ℤ} (hx : IsD16 x) (hy : IsD16 y) :
    (((x ⬝ᵥ (lowerC d16G *ᵥ y)) : ℤ) : ZMod 2) +
      (((coord16 x ⬝ᵥ (Gm16 *ᵥ coord16 y)) : ℤ) : ZMod 2) =
      (((std16 x ⬝ᵥ (Low16 *ᵥ std16 y)) : ℤ) : ZMod 2) := by
  rw [cocycle_compare16_int hx hy]
  push_cast
  ring_nf
  have : (2 : ZMod 2) = 0 := by decide
  rw [this]; ring

/-! ### Frame-monomial matrices in standard coordinates -/

/-- The frame vectors: `fr16 j` is the `j`-th column of `dcL16`, the vector `2e_j` of `D16`. -/
def fr16 (j : Fin 16) : Fin 16 → ℤ := fun i => dcL16 i j

/-- `S` permutes the frame `{±fr16 j}`. -/
def IsFM16 (S : Matrix (Fin 16) (Fin 16) ℤ) : Prop :=
  ∀ i, ∃ j, S *ᵥ fr16 i = fr16 j ∨ S *ᵥ fr16 i = -fr16 j

lemma dBm_fr16 (k : Fin 16) : dBm *ᵥ fr16 k = fun i => if i = k then 4 else 0 := by
  have h : dBm *ᵥ fr16 k = fun i => (dBm * dcL16) i k := by
    funext i; simp [fr16, mulVec, dotProduct, Matrix.mul_apply]
  rw [h, dBm_mul_dcL16]
  funext i
  simp [Matrix.one_apply]

lemma dBm_mulVec_inj {x y : Fin 16 → ℤ} (h : dBm *ᵥ x = dBm *ᵥ y) : x = y := by
  have h2 : dcL16 *ᵥ (dBm *ᵥ x) = dcL16 *ᵥ (dBm *ᵥ y) := by rw [h]
  rw [mulVec_mulVec, mulVec_mulVec, dcL16_mul_dBm, smul_mulVec, smul_mulVec, one_mulVec,
    one_mulVec] at h2
  funext k
  have := congrFun h2 k
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

lemma fr16_inj {j k : Fin 16} (h : fr16 j = fr16 k) : j = k := by
  have h1 := congrArg (fun v => dBm *ᵥ v) h
  simp only [dBm_fr16] at h1
  have := congrFun h1 j
  simp only [if_true] at this
  by_contra hjk
  rw [if_neg hjk] at this
  norm_num at this

lemma fr16_ne_neg (j k : Fin 16) : fr16 j ≠ -fr16 k := by
  intro h
  have h1 := congrArg (fun v => dBm *ᵥ v) h
  simp only [mulVec_neg, dBm_fr16] at h1
  have := congrFun h1 j
  simp only [Pi.neg_apply, if_true] at this
  split_ifs at this <;> norm_num at this

/-- Every lifted action on `D16⁺` is frame-monomial. -/
theorem isFM16_of (L : LiftedAction d16G r) (a : Fin r → ZMod 2) : IsFM16 (L.S a) := by
  obtain ⟨π, s, hs, -, hP⟩ := liftedAction_monomial L a
  intro j
  refine ⟨π j, ?_⟩
  have key : dBm *ᵥ (L.S a *ᵥ fr16 j) = dBm *ᵥ (s j • fr16 (π j)) := by
    rw [mulVec_mulVec, hP, ← mulVec_mulVec, dBm_fr16, mulVec_smul, dBm_fr16]
    funext i
    simp only [mulVec, dotProduct, of_apply, Pi.smul_apply, smul_eq_mul]
    rw [Finset.sum_eq_single j]
    · by_cases h : i = π j <;> simp [h]
    · intro b _ hb; simp [hb]
    · intro h; exact absurd (Finset.mem_univ _) h
  have := dBm_mulVec_inj key
  rcases hs j with h | h
  · left; rw [this, h, one_smul]
  · right; rw [this, h, neg_one_smul]

open Classical in
/-- The permutation part of a frame-monomial matrix. -/
noncomputable def fperm16 (S : Matrix (Fin 16) (Fin 16) ℤ) (j : Fin 16) : Fin 16 :=
  if h : ∃ k, S *ᵥ fr16 j = fr16 k ∨ S *ᵥ fr16 j = -fr16 k then Classical.choose h else j

open Classical in
/-- The sign part of a frame-monomial matrix. -/
noncomputable def fsign16 (S : Matrix (Fin 16) (Fin 16) ℤ) (j : Fin 16) : ℤ :=
  if S *ᵥ fr16 j = fr16 (fperm16 S j) then 1 else -1

lemma fsign16_cases (S : Matrix (Fin 16) (Fin 16) ℤ) (j : Fin 16) :
    fsign16 S j = 1 ∨ fsign16 S j = -1 := by
  unfold fsign16; split_ifs <;> simp

lemma fsign16_sq (S : Matrix (Fin 16) (Fin 16) ℤ) (j : Fin 16) : fsign16 S j * fsign16 S j = 1 := by
  rcases fsign16_cases S j with h | h <;> rw [h] <;> norm_num

lemma S_fr16 {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (j : Fin 16) :
    S *ᵥ fr16 j = fsign16 S j • fr16 (fperm16 S j) := by
  have h := hS j
  have hp : fperm16 S j = Classical.choose h := by unfold fperm16; rw [dif_pos h]
  have hc := Classical.choose_spec h
  rw [← hp] at hc
  unfold fsign16
  split_ifs with h1
  · rw [one_smul, h1]
  · rcases hc with hc | hc
    · exact absurd hc h1
    · rw [hc, neg_one_smul]

/-- The matrix of a frame-monomial `S` in standard coordinates. -/
def Sbm16 (S : Matrix (Fin 16) (Fin 16) ℤ) : Matrix (Fin 16) (Fin 16) ℤ :=
  fun i j => (dBm * S * dcL16) i j / 4

lemma dSd_apply (S : Matrix (Fin 16) (Fin 16) ℤ) (i j : Fin 16) :
    (dBm * S * dcL16) i j = (dBm *ᵥ (S *ᵥ fr16 j)) i := by
  rw [mulVec_mulVec]; rfl

lemma dSd_eq {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (i j : Fin 16) :
    (dBm * S * dcL16) i j = if i = fperm16 S j then 4 * fsign16 S j else 0 := by
  rw [dSd_apply, S_fr16 hS, mulVec_smul, dBm_fr16]
  simp only [Pi.smul_apply, smul_eq_mul]
  split_ifs <;> ring

lemma Sbm16_apply {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (i j : Fin 16) :
    Sbm16 S i j = if i = fperm16 S j then fsign16 S j else 0 := by
  unfold Sbm16
  rw [dSd_eq hS]
  split_ifs <;> omega

lemma dSd_four {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) :
    dBm * S * dcL16 = (4 : ℤ) • Sbm16 S := by
  ext i j
  rw [dSd_eq hS, Matrix.smul_apply, Sbm16_apply hS, smul_eq_mul]
  split_ifs <;> ring

lemma mul_dBm_cancel {A B : Matrix (Fin 16) (Fin 16) ℤ} (h : A * dBm = B * dBm) : A = B := by
  apply smul_four_cancel16
  have hA : A * dBm * dcL16 = (4 : ℤ) • A := by
    rw [Matrix.mul_assoc, dBm_mul_dcL16, Matrix.mul_smul, Matrix.mul_one]
  have hB : B * dBm * dcL16 = (4 : ℤ) • B := by
    rw [Matrix.mul_assoc, dBm_mul_dcL16, Matrix.mul_smul, Matrix.mul_one]
  rw [← hA, ← hB, h]

/-- `dBm S = Sbm16(S) dBm` for frame-monomial `S`. -/
lemma dBm_mul_S {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) :
    dBm * S = Sbm16 S * dBm := by
  apply smul_four_cancel16
  calc (4 : ℤ) • (dBm * S) = dBm * S * (dcL16 * dBm) := by
        rw [dcL16_mul_dBm, Matrix.mul_smul, Matrix.mul_one]
    _ = (dBm * S * dcL16) * dBm := by rw [Matrix.mul_assoc (dBm * S)]
    _ = (4 : ℤ) • (Sbm16 S * dBm) := by rw [dSd_four hS, Matrix.smul_mul]

lemma isFM16_one : IsFM16 1 := fun j => ⟨j, Or.inl (one_mulVec _)⟩

lemma Sbm16_one : Sbm16 1 = 1 := by
  apply mul_dBm_cancel
  rw [← dBm_mul_S isFM16_one, Matrix.mul_one, Matrix.one_mul]

lemma Sbm16_mul {S T : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (hT : IsFM16 T)
    (hST : IsFM16 (S * T)) : Sbm16 (S * T) = Sbm16 S * Sbm16 T := by
  apply mul_dBm_cancel
  rw [← dBm_mul_S hST, Matrix.mul_assoc, ← dBm_mul_S hT, ← Matrix.mul_assoc, dBm_mul_S hS,
    Matrix.mul_assoc]

lemma dBm_mulVec_S {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (x : Fin 16 → ℤ) :
    dBm *ᵥ (S *ᵥ x) = Sbm16 S *ᵥ (dBm *ᵥ x) := by
  rw [mulVec_mulVec, dBm_mul_S hS, ← mulVec_mulVec]

lemma isD16_S {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) {x : Fin 16 → ℤ}
    (hx : IsD16 x) : IsD16 (S *ᵥ x) := by
  rw [isD16_iff_dBm] at hx ⊢
  intro k
  rw [dBm_mulVec_S hS]
  simp only [mulVec, dotProduct]
  exact Finset.dvd_sum (fun j _ => Dvd.dvd.mul_left (hx j) _)

lemma std16_S {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) {x : Fin 16 → ℤ}
    (hx : IsD16 x) : std16 (S *ᵥ x) = Sbm16 S *ᵥ std16 x := by
  apply smul_two_cancel16
  rw [two_std16 (isD16_S hS hx), dBm_mulVec_S hS, ← two_std16 hx, mulVec_smul]

/-! ### Involutions -/

lemma fperm16_invol {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (hSS : S * S = 1)
    (j : Fin 16) : fperm16 S (fperm16 S j) = j ∧ fsign16 S (fperm16 S j) * fsign16 S j = 1 := by
  have h := congrArg (fun M => M *ᵥ fr16 j) hSS
  simp only [one_mulVec, ← mulVec_mulVec] at h
  rw [S_fr16 hS j, mulVec_smul, S_fr16 hS, smul_smul] at h
  rcases fsign16_cases S (fperm16 S j) with h1 | h1 <;>
  rcases fsign16_cases S j with h2 | h2 <;> rw [h1, h2] at h <;> norm_num at h
  · exact ⟨fr16_inj h, by rw [h1, h2]; norm_num⟩
  · exact absurd (by rw [← h]; try simp) (fr16_ne_neg j (fperm16 S (fperm16 S j)))
  · exact absurd (by rw [← h]; try simp) (fr16_ne_neg j (fperm16 S (fperm16 S j)))
  · exact ⟨fr16_inj h, by rw [h1, h2]; norm_num⟩

lemma fperm16_inj {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (hSS : S * S = 1) :
    Function.Injective (fperm16 S) := by
  intro i j h
  rw [← (fperm16_invol hS hSS i).1, ← (fperm16_invol hS hSS j).1, h]

/-! ### The twisted frame cocycle `Bt16 = Low − Sbmᵀ Low Sbm` -/

/-- The matrix of `cf(X,Y) - cf(SX,SY)` in standard coordinates. -/
def Bt16 (S : Matrix (Fin 16) (Fin 16) ℤ) : Matrix (Fin 16) (Fin 16) ℤ :=
  Low16 - (Sbm16 S)ᵀ * Low16 * Sbm16 S

lemma conjLow16_apply {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (i j : Fin 16) :
    ((Sbm16 S)ᵀ * Low16 * Sbm16 S) i j =
      fsign16 S i * fsign16 S j * Low16 (fperm16 S i) (fperm16 S j) := by
  simp only [Matrix.mul_apply, Matrix.transpose_apply, Sbm16_apply hS, ite_mul, zero_mul,
    mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
  ring

lemma Low16_add_ne : ∀ i j : Fin 16, i ≠ j → Low16 i j + Low16 j i = 1 := by decide

lemma Low16_self : ∀ i : Fin 16, Low16 i i = 0 := by decide

lemma Bt16_symEven {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (hSS : S * S = 1) :
    SymEven (Bt16 S) := by
  constructor
  · intro i j
    simp only [Bt16, Matrix.sub_apply, conjLow16_apply hS]
    by_cases hij : i = j
    · subst hij; rw [Low16_self, Low16_self]; push_cast; ring_nf
    · have hp : fperm16 S i ≠ fperm16 S j := fun h => hij (fperm16_inj hS hSS h)
      have e1 := Low16_add_ne i j hij
      have e2 := Low16_add_ne _ _ hp
      have e : Low16 i j - fsign16 S i * fsign16 S j * Low16 (fperm16 S i) (fperm16 S j) +
          (Low16 j i - fsign16 S j * fsign16 S i * Low16 (fperm16 S j) (fperm16 S i)) =
          1 - fsign16 S i * fsign16 S j := by
        linear_combination e1 - fsign16 S i * fsign16 S j * e2
      rw [e]
      rcases fsign16_cases S i with h1 | h1 <;> rcases fsign16_cases S j with h2 | h2 <;>
        rw [h1, h2] <;> decide
  · intro i
    simp only [Bt16, Matrix.sub_apply, conjLow16_apply hS, Low16_self]
    try simp


/-! ### The modified phase on `D16` and its extension -/

lemma zmod2_two' : (2 : ZMod 2) = 0 := by decide


lemma phase_add_d16 (L : LiftedAction d16G r) (a : Fin r → ZMod 2) (x y : Fin 16 → ℤ) :
    phase L a (x + y) = phase L a x + phase L a y +
      2 ^ r * (((x ⬝ᵥ (Dmat d16G (L.S a) *ᵥ y) : ℤ)) : ZMod (2 ^ (r + 1))) :=
  phase_add D16plus L a x y

lemma phase_cocycle_d16 (L : LiftedAction d16G r) (a b : Fin r → ZMod 2) (x : Fin 16 → ℤ) :
    phase L (a + b) x = phase L b x + phase L a (L.S b *ᵥ x) :=
  phase_cocycle D16plus L a b x

section
variable (L : LiftedAction d16G r)

/-- The phase in the frame cocycle convention (meaningful on `D16`). -/
def Pm16 (a : Fin r → ZMod 2) (x : Fin 16 → ℤ) : ZMod (2 ^ (r + 1)) :=
  phase L a x + emb r (g16 x + g16 (L.S a *ᵥ x))

/-- The base values of the extension. -/
def oo16 (a : Fin r → ZMod 2) (k : Fin 16) : ZMod (2 ^ (r + 1 + 1)) :=
  if k = 0 then (((Pm16 L a (fr16 0)).val : ℕ) : ZMod (2 ^ (r + 1 + 1)))
  else K11.dbl r (Pm16 L a (fun i => B16 i k)) -
    (((Pm16 L a (fr16 0)).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) -
    emb (r + 1) (((Bt16 (L.S a) 0 k : ℤ)) : ZMod 2)

/-- The extended phase on the weight lattice `ℤ^16` (standard coordinates). -/
def Qm16 (a : Fin r → ZMod 2) (X : Fin 16 → ℤ) : ZMod (2 ^ (r + 1 + 1)) :=
  ∑ i, ((X i : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo16 L a i + emb (r + 1) (quadUp (Bt16 (L.S a)) X)

end

variable {L : LiftedAction d16G r}

lemma hL16 (L : LiftedAction d16G r) : ∀ a, IsFM16 (L.S a) := isFM16_of L

lemma bil_Dmat16 (S : Matrix (Fin 16) (Fin 16) ℤ) (x y : Fin 16 → ℤ) :
    x ⬝ᵥ (Dmat d16G S *ᵥ y) =
      x ⬝ᵥ (lowerC d16G *ᵥ y) - (S *ᵥ x) ⬝ᵥ (lowerC d16G *ᵥ (S *ᵥ y)) := by
  rw [R24.bil_conj]
  show x ⬝ᵥ ((lowerC d16G - Sᵀ * lowerC d16G * S) *ᵥ y) = _
  rw [sub_mulVec, dotProduct_sub]

lemma bil_Bt16 (S : Matrix (Fin 16) (Fin 16) ℤ) (X Y : Fin 16 → ℤ) :
    X ⬝ᵥ (Bt16 S *ᵥ Y) = X ⬝ᵥ (Low16 *ᵥ Y) - (Sbm16 S *ᵥ X) ⬝ᵥ (Low16 *ᵥ (Sbm16 S *ᵥ Y)) := by
  rw [R24.bil_conj, Bt16, sub_mulVec, dotProduct_sub]

lemma Pm16_add (a : Fin r → ZMod 2) {x y : Fin 16 → ℤ}
    (hx : IsD16 x) (hy : IsD16 y) :
    Pm16 L a (x + y) = Pm16 L a x + Pm16 L a y +
      emb r (((std16 x ⬝ᵥ (Bt16 (L.S a) *ᵥ std16 y)) : ℤ) : ZMod 2) := by
  have hSx := isD16_S (hL16 L a) hx
  have hSy := isD16_S (hL16 L a) hy
  have key : emb r (((std16 x ⬝ᵥ (Bt16 (L.S a) *ᵥ std16 y)) : ℤ) : ZMod 2) =
      emb r (((x ⬝ᵥ (Dmat d16G (L.S a) *ᵥ y)) : ℤ) : ZMod 2) +
      emb r (((coord16 x ⬝ᵥ (Gm16 *ᵥ coord16 y)) : ℤ) : ZMod 2) +
      emb r (((coord16 (L.S a *ᵥ x) ⬝ᵥ (Gm16 *ᵥ coord16 (L.S a *ᵥ y))) : ℤ) : ZMod 2) := by
    rw [← emb_add, ← emb_add]
    congr 1
    have h1 := cocycle_compare16 hx hy
    have h2 := cocycle_compare16 hSx hSy
    rw [std16_S (hL16 L a) hx, std16_S (hL16 L a) hy] at h2
    rw [bil_Dmat16, bil_Bt16]
    push_cast at h1 h2 ⊢
    linear_combination (norm := skip) h1 - h2
    ring_nf
    simp only [zmod2_two', mul_zero, add_zero, sub_self, neg_zero]
  unfold Pm16
  rw [phase_add_d16 L, mulVec_add, g16_add hx hy, g16_add hSx hSy, ← emb_intCast]
  show _ = _ + _ + emb r (((std16 x ⬝ᵥ (Bt16 (L.S a) *ᵥ std16 y)) : ℤ) : ZMod 2)
  rw [key]
  simp only [emb_add]
  show _ + _ + emb r (((x ⬝ᵥ (Dmat d16G (L.S a) *ᵥ y)) : ℤ) : ZMod 2) + _ = _
  abel

lemma Qm16_add (a : Fin r → ZMod 2) (X Y : Fin 16 → ℤ) :
    Qm16 L a (X + Y) = Qm16 L a X + Qm16 L a Y +
      emb (r + 1) (((X ⬝ᵥ (Bt16 (L.S a) *ᵥ Y)) : ℤ) : ZMod 2) := by
  unfold Qm16
  rw [quadUp_add _ (Bt16_symEven (hL16 L a) (S_invol L a)), emb_add, emb_add]
  simp only [Pi.add_apply, Int.cast_add, add_mul, Finset.sum_add_distrib]
  abel

lemma Qm16_single (a : Fin r → ZMod 2) (k : Fin 16) : Qm16 L a (Pi.single k 1) = oo16 L a k := by
  unfold Qm16
  rw [quadUp_single, emb_zero, add_zero]
  simp [Pi.single_apply]

lemma Qm16_zero_vec (a : Fin r → ZMod 2) : Qm16 L a 0 = 0 := by
  unfold Qm16; simp [quadUp_zero, emb_zero]

lemma Qm16_neg (a : Fin r → ZMod 2) (X : Fin 16 → ℤ) :
    Qm16 L a (-X) = -Qm16 L a X := by
  have h := Qm16_add (L := L) a X (-X)
  rw [add_neg_cancel, Qm16_zero_vec, mulVec_neg, dotProduct_neg, Int.cast_neg, zmod2_neg,
    symEven_self (Bt16_symEven (hL16 L a) (S_invol L a)), emb_zero, add_zero] at h
  linear_combination -h

lemma B16_col0 : B16 *ᵥ Pi.single 0 1 = fr16 0 := by decide +kernel

lemma M16_col0 : M16 *ᵥ Pi.single 0 1 = Pi.single 0 1 + Pi.single 0 1 := by decide +kernel

lemma M16_col : ∀ k : Fin 16, k ≠ 0 → M16 *ᵥ Pi.single k 1 = Pi.single 0 1 + Pi.single k 1 := by
  decide +kernel

lemma B16_mulVec_15 (y : Fin 16 → ℤ) : (B16 *ᵥ y) 15 = 2 * y 15 := by
  simp [mulVec, dotProduct, B16, Fin.sum_univ_succ]

lemma isD16_B16 (y : Fin 16 → ℤ) : IsD16 (B16 *ᵥ y) := by
  unfold IsD16; rw [B16_mulVec_15]; exact dvd_mul_right _ _

lemma std16_B16 (y : Fin 16 → ℤ) : std16 (B16 *ᵥ y) = M16 *ᵥ y := by
  apply smul_two_cancel16
  rw [two_std16 (isD16_B16 y), mulVec_mulVec, dBm_B16, smul_mulVec]

lemma Bt16_diag_even (a : Fin r → ZMod 2) (k : Fin 16) :
    (((Bt16 (L.S a) k k : ℤ)) : ZMod 2) = 0 :=
  (Bt16_symEven (hL16 L a) (S_invol L a)).2 k

lemma single_bil16 (E : Matrix (Fin 16) (Fin 16) ℤ) (i j : Fin 16) :
    (Pi.single i 1 : Fin 16 → ℤ) ⬝ᵥ (E *ᵥ Pi.single j 1) = E i j := by
  simp [dotProduct, mulVec, Pi.single_apply]

/-- **The extension property**: on `D16`, `Qm16 a (std16 x) = 2 Pm16 a x`. -/
theorem Qm16_std16 (a : Fin r → ZMod 2) {x : Fin 16 → ℤ}
    (hx : IsD16 x) : Qm16 L a (std16 x) = K11.dbl r (Pm16 L a x) := by
  have key : (fun y => Qm16 L a (M16 *ᵥ y)) = (fun y => K11.dbl r (Pm16 L a (B16 *ᵥ y))) := by
    apply eq_of_same_polar
    · intro y y'
      rw [mulVec_add, mulVec_add, Qm16_add, Pm16_add a (isD16_B16 y) (isD16_B16 y'), map_add,
        map_add, K11.dbl_emb, std16_B16, std16_B16]
      abel
    · intro k
      by_cases hk : k = 0
      · subst hk
        rw [M16_col0, B16_col0, Qm16_add, Qm16_single, single_bil16, Bt16_diag_even, emb_zero,
          add_zero, dbl_eq_two_val, oo16, if_pos rfl]
        ring
      · rw [M16_col k hk, Qm16_add, Qm16_single, Qm16_single, single_bil16, mulVec_single_one_eq,
          oo16, oo16, if_pos rfl, if_neg hk]
        ring
  have := congrFun key (coord16 x)
  try simp only at this
  rwa [M16_coord16 hx, B16_coord16 hx] at this

/-! ### The projective cocycle -/

section
variable (L)

/-- The defect of `Qm16` from being a cocycle. -/
def Dfun16 (a b : Fin r → ZMod 2) (X : Fin 16 → ℤ) : ZMod (2 ^ (r + 1 + 1)) :=
  Qm16 L (a + b) X - Qm16 L b X - Qm16 L a (Sbm16 (L.S b) *ᵥ X)

end

lemma Bt16_mul (A B : Matrix (Fin 16) (Fin 16) ℤ) :
    Low16 - (A * B)ᵀ * Low16 * (A * B) =
      (Low16 - Bᵀ * Low16 * B) + Bᵀ * (Low16 - Aᵀ * Low16 * A) * B := by
  simp only [Matrix.transpose_mul, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
  abel

lemma Sbm16_add (a b : Fin r → ZMod 2) :
    Sbm16 (L.S (a + b)) = Sbm16 (L.S a) * Sbm16 (L.S b) := by
  have h := Sbm16_mul (hL16 L a) (hL16 L b) (by rw [← L.S_add]; exact hL16 L (a + b))
  rw [← L.S_add] at h
  exact h

lemma Dfun16_add (a b : Fin r → ZMod 2) (X Y : Fin 16 → ℤ) :
    Dfun16 L a b (X + Y) = Dfun16 L a b X + Dfun16 L a b Y := by
  unfold Dfun16
  rw [mulVec_add, Qm16_add, Qm16_add, Qm16_add]
  have hint : X ⬝ᵥ (Bt16 (L.S (a + b)) *ᵥ Y) =
      X ⬝ᵥ (Bt16 (L.S b) *ᵥ Y) +
        (Sbm16 (L.S b) *ᵥ X) ⬝ᵥ (Bt16 (L.S a) *ᵥ (Sbm16 (L.S b) *ᵥ Y)) := by
    rw [R24.bil_conj, ← dotProduct_add, ← add_mulVec]
    congr 2
    unfold Bt16
    rw [Sbm16_add, Bt16_mul]
  rw [hint, Int.cast_add, emb_add]
  abel

lemma Pm16_cocycle (a b : Fin r → ZMod 2) (x : Fin 16 → ℤ) :
    Pm16 L (a + b) x = Pm16 L b x + Pm16 L a (L.S b *ᵥ x) := by
  unfold Pm16
  rw [phase_cocycle_d16 L a b x]
  show phase L b x + phase L a (L.S b *ᵥ x) + emb r (g16 x + g16 (L.S (a + b) *ᵥ x)) = _
  rw [L.S_add, ← mulVec_mulVec]
  simp only [emb_add]
  have := emb_self_add (r := r) (g16 (L.S b *ᵥ x))
  linear_combination -this

lemma Dfun16_D16 (a b : Fin r → ZMod 2) {x : Fin 16 → ℤ}
    (hx : IsD16 x) : Dfun16 L a b (std16 x) = 0 := by
  unfold Dfun16
  rw [← std16_S (hL16 L b) hx, Qm16_std16 _ hx, Qm16_std16 _ hx,
    Qm16_std16 _ (isD16_S (hL16 L b) hx), Pm16_cocycle, map_add]
  ring

lemma std16_fr0 : std16 (fr16 0) = Pi.single 0 1 + Pi.single 0 1 := by decide +kernel

lemma std16_B16col : ∀ k : Fin 16, k ≠ 0 →
    std16 (fun i => B16 i k) = Pi.single 0 1 + Pi.single k 1 := by
  decide +kernel

lemma isD16_fr (k : Fin 16) : IsD16 (fr16 k) := by
  revert k; unfold IsD16; decide

lemma isD16_B16col (k : Fin 16) : IsD16 (fun i => B16 i k) := by
  have := isD16_B16 (Pi.single k 1)
  rwa [mulVec_single_one_eq] at this

section
variable (L)

/-- The projectivity defect `Δ(a,b) ∈ F₂`. -/
noncomputable def Delta16 (a b : Fin r → ZMod 2) : ZMod 2 :=
  if Dfun16 L a b (Pi.single 0 1) = 0 then 0 else 1

end

lemma Dfun16_e0 (a b : Fin r → ZMod 2) :
    Dfun16 L a b (Pi.single 0 1) = emb (r + 1) (Delta16 L a b) := by
  have h2 : 2 * Dfun16 L a b (Pi.single 0 1) = 0 := by
    rw [two_mul, ← Dfun16_add, ← std16_fr0, Dfun16_D16 a b (isD16_fr 0)]
  unfold Delta16
  split_ifs with h
  · rw [h, emb_zero]
  · rcases two_torsion_cases' _ h2 with h' | h'
    · exact absurd h' h
    · exact h'

lemma Dfun16_single (a b : Fin r → ZMod 2) (k : Fin 16) :
    Dfun16 L a b (Pi.single k 1) = emb (r + 1) (Delta16 L a b) := by
  by_cases hk : k = 0
  · subst hk; exact Dfun16_e0 a b
  · have h := Dfun16_D16 (L := L) a b (isD16_B16col k)
    rw [std16_B16col k hk, Dfun16_add, Dfun16_e0] at h
    have : Dfun16 L a b (Pi.single k 1) = -emb (r + 1) (Delta16 L a b) := by
      linear_combination h
    rw [this, neg_of_two_torsion (two_emb _)]

lemma Dfun16_neg (a b : Fin r → ZMod 2) (X : Fin 16 → ℤ) :
    Dfun16 L a b (-X) = -Dfun16 L a b X := by
  have h := Dfun16_add (L := L) a b X (-X)
  have h0 : Dfun16 L a b 0 = 0 := by
    have := Dfun16_add (L := L) a b 0 0
    rw [add_zero] at this
    linear_combination -this
  rw [add_neg_cancel, h0] at h
  linear_combination -h

/-- A frame vector in standard coordinates: `±e_k`. -/
def IsFrameStd16 (X : Fin 16 → ℤ) : Prop := ∃ k, X = Pi.single k 1 ∨ X = -Pi.single k 1

lemma Dfun16_frame (a b : Fin r → ZMod 2) {X : Fin 16 → ℤ}
    (hX : IsFrameStd16 X) : Dfun16 L a b X = emb (r + 1) (Delta16 L a b) := by
  obtain ⟨k, rfl | rfl⟩ := hX
  · exact Dfun16_single a b k
  · rw [Dfun16_neg, Dfun16_single, neg_of_two_torsion (two_emb _)]

/-- **Projective cocycle law** on the frame. -/
theorem Qm16_cocycle (a b : Fin r → ZMod 2) {X : Fin 16 → ℤ}
    (hX : IsFrameStd16 X) :
    Qm16 L (a + b) X = Qm16 L b X + Qm16 L a (Sbm16 (L.S b) *ᵥ X) +
      emb (r + 1) (Delta16 L a b) := by
  have h := Dfun16_frame (L := L) a b hX
  unfold Dfun16 at h
  linear_combination h

/-! ### The identity element -/

lemma Pm16_zero (x : Fin 16 → ℤ) : Pm16 L 0 x = 0 := by
  unfold Pm16
  rw [phase_zero_elem, L.S_zero, one_mulVec, CharTwo.add_self_eq_zero, emb_zero, add_zero]

lemma Bt16_one : Bt16 1 = 0 := by
  unfold Bt16; rw [Sbm16_one]; simp

lemma oo16_zero (k : Fin 16) : oo16 L 0 k = 0 := by
  unfold oo16
  simp only [Pm16_zero, ZMod.val_zero, Nat.cast_zero, map_zero, L.S_zero, Bt16_one,
    Matrix.zero_apply, Int.cast_zero, emb_zero, sub_zero]
  split_ifs <;> rfl

lemma Qm16_zero (X : Fin 16 → ℤ) : Qm16 L 0 X = 0 := by
  unfold Qm16
  simp only [oo16_zero, mul_zero, Finset.sum_const_zero, zero_add, L.S_zero, Bt16_one]
  unfold quadUp
  simp [emb_zero]


/-! ### Values at frame vectors and fixed vectors -/

lemma Sbm16_single {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (k : Fin 16) :
    Sbm16 S *ᵥ Pi.single k 1 = fsign16 S k • Pi.single (fperm16 S k) 1 := by
  funext i
  rw [mulVec_single_one_eq]
  show Sbm16 S i k = _
  rw [Sbm16_apply hS]
  by_cases h : i = fperm16 S k
  · subst h; simp
  · simp [h]

lemma fsign16_ne_zero (S : Matrix (Fin 16) (Fin 16) ℤ) (k : Fin 16) : fsign16 S k ≠ 0 := by
  rcases fsign16_cases S k with h | h <;> rw [h] <;> norm_num

lemma Qm16_smul_single (a : Fin r → ZMod 2) (k : Fin 16) (t : ℤ) :
    Qm16 L a (t • Pi.single k 1) = (t : ZMod (2 ^ (r + 1 + 1))) * oo16 L a k := by
  unfold Qm16
  rw [quadUp_smul_single, emb_zero, add_zero]
  simp [Pi.single_apply]

lemma isFrameStd16_smul (k : Fin 16) {t : ℤ} (ht : t = 1 ∨ t = -1) :
    IsFrameStd16 (t • Pi.single k 1) := by
  rcases ht with rfl | rfl
  · exact ⟨k, Or.inl (one_smul _ _)⟩
  · exact ⟨k, Or.inr (neg_one_smul _ _)⟩

/-- `Ω_a(X) + Ω_a(S_a X) = 2^(r+1) q(a)`: the square of the spinor lift is `(-1)^{q(a)}`. -/
lemma Qm16_R1 (a : Fin r → ZMod 2) {X : Fin 16 → ℤ} (hX : IsFrameStd16 X) :
    Qm16 L a X + Qm16 L a (Sbm16 (L.S a) *ᵥ X) = emb (r + 1) (Delta16 L a a) := by
  have h := Qm16_cocycle (L := L) a a hX
  rw [add_self_fun, Qm16_zero] at h
  rw [← neg_of_two_torsion (two_emb (Delta16 L a a))]
  linear_combination -h

lemma smul_single_bil16 (E : Matrix (Fin 16) (Fin 16) ℤ) (i j : Fin 16) (t u : ℤ) :
    (t • Pi.single i 1 : Fin 16 → ℤ) ⬝ᵥ (E *ᵥ (u • Pi.single j 1)) = t * u * E i j := by
  rw [mulVec_smul, smul_dotProduct, dotProduct_smul, single_bil16, smul_eq_mul, smul_eq_mul]
  ring

lemma Bt16_apply {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (i j : Fin 16) :
    Bt16 S i j = Low16 i j - fsign16 S i * fsign16 S j * Low16 (fperm16 S i) (fperm16 S j) := by
  rw [Bt16, Matrix.sub_apply, conjLow16_apply hS]

lemma Low16_sub_odd : ∀ i j : Fin 16, i ≠ j → (((Low16 i j - Low16 j i : ℤ)) : ZMod 2) = 1 := by
  decide

lemma fsign16_pair {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (hSS : S * S = 1)
    {i j : Fin 16} (hpi : fperm16 S i = j) : fsign16 S j = fsign16 S i := by
  have h := (fperm16_invol hS hSS i).2
  rw [hpi] at h
  calc fsign16 S j = fsign16 S j * (fsign16 S i * fsign16 S i) := by rw [fsign16_sq]; ring
    _ = (fsign16 S j * fsign16 S i) * fsign16 S i := by ring
    _ = fsign16 S i := by rw [h]; ring

/-- For a fixed positive frame vector `e_k`, `2 Ω_a(e_k) = 2^(r+1) q(a)`. -/
lemma oo16_two (a : Fin r → ZMod 2) {k : Fin 16} (hk : fperm16 (L.S a) k = k)
    (fk : fsign16 (L.S a) k = 1) : 2 * oo16 L a k = emb (r + 1) (Delta16 L a a) := by
  have h := Qm16_R1 (L := L) a (X := Pi.single k 1) ⟨k, Or.inl rfl⟩
  rw [Sbm16_single (hL16 L a), hk, fk, one_smul, Qm16_single] at h
  rw [two_mul]; exact h

/-- If `q(a) = 1` there are no fixed negative frame vectors. -/
lemma no_neg_fixed16 (a : Fin r → ZMod 2) (hq : Delta16 L a a = 1) {k : Fin 16}
    (hk : fperm16 (L.S a) k = k) : fsign16 (L.S a) k = 1 := by
  rcases fsign16_cases (L.S a) k with h | h
  · exact h
  · exfalso
    have h1 := Qm16_R1 (L := L) a (X := Pi.single k 1) ⟨k, Or.inl rfl⟩
    rw [Sbm16_single (hL16 L a), hk, h, neg_one_smul, Qm16_neg, add_neg_cancel, hq] at h1
    exact emb_one_ne h1.symm

/-- For a `2`-cycle `i ↔ j` of the signed permutation: `Ω_a(e_i + s e_j) = 2^(r+1)(q(a) + 1)`
(`s` the sign of `i`); this is the fixed root `e_i + s e_j`. -/
lemma pair_val16 (a : Fin r → ZMod 2) {i j : Fin 16} (hij : i ≠ j)
    (hpi : fperm16 (L.S a) i = j) :
    Qm16 L a (Pi.single i 1 + fsign16 (L.S a) i • Pi.single j 1) =
      emb (r + 1) (Delta16 L a a + 1) := by
  have hS := hL16 L a
  have hSS := S_invol L a
  have hpj : fperm16 (L.S a) j = i := by rw [← hpi]; exact (fperm16_invol hS hSS i).1
  have hf := fsign16_pair hS hSS hpi
  have hX : IsFrameStd16 ((1 : ℤ) • Pi.single i 1) := isFrameStd16_smul i (Or.inl rfl)
  have hSX : Sbm16 (L.S a) *ᵥ ((1 : ℤ) • Pi.single i 1) =
      fsign16 (L.S a) i • Pi.single j 1 := by
    rw [one_smul, Sbm16_single hS, hpi]
  have hrv : Pi.single i 1 + fsign16 (L.S a) i • Pi.single j 1 =
      (1 : ℤ) • Pi.single i 1 + Sbm16 (L.S a) *ᵥ ((1 : ℤ) • Pi.single i 1) := by
    rw [hSX, one_smul]
  rw [hrv, Qm16_add, Qm16_R1 a hX, hSX, smul_single_bil16, Bt16_apply hS, hpi, hpj, hf,
    fsign16_sq, one_mul, emb_add]
  congr 2
  have hs' : fsign16 (L.S a) i = 1 ∨ fsign16 (L.S a) i = -1 := fsign16_cases _ _
  push_cast
  rw [pm_cast_two hs']
  have := Low16_sub_odd i j hij
  push_cast at this
  linear_combination this

lemma trace_Sbm16 {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) :
    S.trace = (Sbm16 S).trace := by
  have h1 : (dcL16 * (dBm * S)).trace = (dBm * S * dcL16).trace := Matrix.trace_mul_comm _ _
  rw [← Matrix.mul_assoc, dcL16_mul_dBm, dSd_four hS, Matrix.smul_mul, Matrix.one_mul,
    Matrix.trace_smul, Matrix.trace_smul, smul_eq_mul, smul_eq_mul] at h1
  omega

lemma trace_Sbm16_eq {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) :
    (Sbm16 S).trace = ∑ k, if fperm16 S k = k then fsign16 S k else 0 := by
  unfold Matrix.trace
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [Matrix.diag_apply, Sbm16_apply hS]
  by_cases h : fperm16 S k = k
  · rw [if_pos h.symm, if_pos h]
  · rw [if_neg (Ne.symm h), if_neg h]

/-! ### The vector representation `V = ℂ^32` -/

section
variable (L)

/-- `S_a e_k = e_k`. -/
def FixPos16 (a : Fin r → ZMod 2) (k : Fin 16) : Prop :=
  fperm16 (L.S a) k = k ∧ fsign16 (L.S a) k = 1

open Classical in
/-- The trace of the spinor lift on `V = ℂ^32` (meaningful when `Δ(a,a) = 0`). -/
noncomputable def chiV16 (a : Fin r → ZMod 2) : ℤ :=
  ∑ k, if FixPos16 L a k then 2 * sgnZ (oo16 L a k) else 0

end

/-- The frame vector `±e_k` with index `(k, b)` (`b = true` for the minus sign). -/
def fvec16 (p : Fin 16 × Bool) : Fin 16 → ℤ := bsgn p.2 • Pi.single p.1 1

lemma fvec16_inj' : ∀ p p' : Fin 16 × Bool, fvec16 p = fvec16 p' → p = p' := by
  decide +kernel

lemma fvec16_inj {p p' : Fin 16 × Bool} (h : fvec16 p = fvec16 p') : p = p' :=
  fvec16_inj' p p' h

/-- The negated index. -/
def negI16 (p : Fin 16 × Bool) : Fin 16 × Bool := (p.1, !p.2)

lemma fvec16_negI (p : Fin 16 × Bool) : fvec16 (negI16 p) = -fvec16 p := by
  unfold fvec16 negI16
  cases p.2 <;> simp [bsgn]

lemma negI16_negI16 (p : Fin 16 × Bool) : negI16 (negI16 p) = p := by
  unfold negI16; simp

lemma isFrameStd16_fvec (p : Fin 16 × Bool) : IsFrameStd16 (fvec16 p) := by
  unfold fvec16
  cases p.2
  · exact ⟨p.1, Or.inl (by simp [bsgn])⟩
  · exact ⟨p.1, Or.inr (by simp [bsgn])⟩

/-- The action of a signed permutation on indices. -/
noncomputable def sig16 (S : Matrix (Fin 16) (Fin 16) ℤ) (p : Fin 16 × Bool) : Fin 16 × Bool :=
  (fperm16 S p.1, xor p.2 (decide (fsign16 S p.1 = -1)))

lemma fsign16_eq_bsgn (S : Matrix (Fin 16) (Fin 16) ℤ) (k : Fin 16) :
    fsign16 S k = bsgn (decide (fsign16 S k = -1)) := by
  rcases fsign16_cases S k with h | h <;> simp [h, bsgn]

lemma Sb_fvec16 {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (p : Fin 16 × Bool) :
    Sbm16 S *ᵥ fvec16 p = fvec16 (sig16 S p) := by
  unfold fvec16 sig16
  rw [mulVec_smul, Sbm16_single hS, smul_smul, bsgn_xor, ← fsign16_eq_bsgn]

lemma sig16_negI (S : Matrix (Fin 16) (Fin 16) ℤ) (p : Fin 16 × Bool) :
    sig16 S (negI16 p) = negI16 (sig16 S p) := by
  unfold sig16 negI16; simp

lemma sig16_inj {S : Matrix (Fin 16) (Fin 16) ℤ} (hS : IsFM16 S) (hSS : S * S = 1)
    {p p' : Fin 16 × Bool} (h : sig16 S p = sig16 S p') : p = p' := by
  apply fvec16_inj
  have hSb : Sbm16 S * Sbm16 S = 1 := by
    rw [← Sbm16_mul hS hS (by rw [hSS]; exact isFM16_one), hSS, Sbm16_one]
  calc fvec16 p = (Sbm16 S * Sbm16 S) *ᵥ fvec16 p := by rw [hSb, one_mulVec]
    _ = Sbm16 S *ᵥ fvec16 (sig16 S p) := by rw [← mulVec_mulVec, Sb_fvec16 hS]
    _ = fvec16 p' := by rw [h, ← Sb_fvec16 hS, mulVec_mulVec, hSb, one_mulVec]

lemma sig16_fixed_iff (S : Matrix (Fin 16) (Fin 16) ℤ) (k : Fin 16) (b : Bool) :
    sig16 S (k, b) = (k, b) ↔ (fperm16 S k = k ∧ fsign16 S k = 1) := by
  unfold sig16
  rcases fsign16_cases S k with h | h <;> simp [h]

section
variable (L)

/-- The projective vector representation on `ℂ^32`. -/
noncomputable def rhoV16 (a : Fin r → ZMod 2) : Matrix (Fin 16 × Bool) (Fin 16 × Bool) ℂ :=
  fun p' p => if p' = sig16 (L.S a) p then psi r (Qm16 L a (fvec16 p)) else 0

end

/-- The pairing of `e_X` with `e_{-X}`. -/
def G32 : Matrix (Fin 16 × Bool) (Fin 16 × Bool) ℂ := fun p' p => if p' = negI16 p then 1 else 0

lemma rhoV16_mul_apply (a b : Fin r → ZMod 2) (p'' p : Fin 16 × Bool) :
    (rhoV16 L a * rhoV16 L b) p'' p = if p'' = sig16 (L.S a) (sig16 (L.S b) p) then
      psi r (Qm16 L a (fvec16 (sig16 (L.S b) p))) * psi r (Qm16 L b (fvec16 p)) else 0 := by
  rw [Matrix.mul_apply, Finset.sum_eq_single (sig16 (L.S b) p)]
  · unfold rhoV16
    simp only [if_true]
    split_ifs <;> simp
  · intro p' _ hp'
    unfold rhoV16
    rw [if_neg hp', mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem rhoV16_projRep : IsProjRep (rhoV16 L) (Delta16 L) where
  zero := by
    ext p' p
    unfold rhoV16
    have hs : sig16 (L.S 0) p = p := by
      apply fvec16_inj
      rw [← Sb_fvec16 (hL16 L 0), L.S_zero, Sbm16_one, one_mulVec]
    rw [hs, Qm16_zero, AddChar.map_zero_eq_one, Matrix.one_apply]
  mul := by
    intro a b
    ext p'' p
    rw [rhoV16_mul_apply, Matrix.smul_apply]
    have hsig : sig16 (L.S (a + b)) p = sig16 (L.S a) (sig16 (L.S b) p) := by
      apply fvec16_inj
      rw [← Sb_fvec16 (hL16 L _), Sbm16_add, ← mulVec_mulVec, Sb_fvec16 (hL16 L b),
        Sb_fvec16 (hL16 L a)]
    unfold rhoV16
    rw [hsig]
    split_ifs
    · rw [Qm16_cocycle a b (isFrameStd16_fvec p), AddChar.map_add_eq_mul,
        AddChar.map_add_eq_mul, psi_emb, Sb_fvec16 (hL16 L b), smul_eq_mul]
      have := sgnC_mul_self (Delta16 L a b)
      linear_combination -(psi r (Qm16 L a (fvec16 (sig16 (L.S b) p))) *
        psi r (Qm16 L b (fvec16 p))) * this
    · simp

lemma G32_transpose : (G32 : Matrix (Fin 16 × Bool) (Fin 16 × Bool) ℂ)ᵀ = G32 := by
  ext p' p
  unfold G32
  simp only [Matrix.transpose, Matrix.of_apply]
  congr 1
  apply propext
  constructor
  · intro h; rw [h, negI16_negI16]
  · intro h; rw [h, negI16_negI16]

lemma G32_sq : (G32 : Matrix (Fin 16 × Bool) (Fin 16 × Bool) ℂ) * G32 = 1 := by
  ext p' p
  rw [Matrix.mul_apply, Finset.sum_eq_single (negI16 p)]
  · unfold G32
    rw [if_pos rfl, mul_one, Matrix.one_apply, negI16_negI16]
  · intro x _ hx
    unfold G32
    rw [if_neg hx, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem rhoV16_iso (a : Fin r → ZMod 2) :
    (rhoV16 L a)ᵀ * G32 * rhoV16 L a = G32 := by
  have hS := hL16 L a
  have hSS := S_invol L a
  ext p p'
  rw [Matrix.mul_apply, Finset.sum_eq_single (sig16 (L.S a) p')]
  · rw [Matrix.mul_apply, Finset.sum_eq_single (sig16 (L.S a) p)]
    · unfold rhoV16 G32
      simp only [Matrix.transpose, Matrix.of_apply, if_true]
      by_cases h : p = negI16 p'
      · rw [if_pos (by rw [h, sig16_negI]), if_pos h, mul_one, h, fvec16_negI, Qm16_neg,
          ← AddChar.map_add_eq_mul, neg_add_cancel, AddChar.map_zero_eq_one]
      · rw [if_neg, if_neg h]
        · simp
        · intro h'
          apply h
          apply sig16_inj hS hSS
          rw [h', sig16_negI]
    · intro x _ hx
      unfold rhoV16
      simp only [Matrix.transpose, Matrix.of_apply]
      rw [if_neg hx, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro x _ hx
    unfold rhoV16
    rw [if_neg hx, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem trace_rhoV16 (a : Fin r → ZMod 2) (hq : Delta16 L a a = 0) :
    (rhoV16 L a).trace = (chiV16 L a : ℂ) := by
  classical
  unfold Matrix.trace chiV16
  rw [Fintype.sum_prod_type (f := fun p => (rhoV16 L a).diag p)]
  push_cast
  refine Finset.sum_congr rfl (fun k _ => ?_)
  simp only [Matrix.diag_apply, Fintype.sum_bool]
  unfold rhoV16
  by_cases hk : FixPos16 L a k
  · rw [if_pos ((sig16_fixed_iff _ k true).2 hk).symm,
      if_pos ((sig16_fixed_iff _ k false).2 hk).symm, if_pos hk]
    have h2 : 2 * oo16 L a k = 0 := by
      rw [oo16_two a hk.1 hk.2, hq, emb_zero]
    have hf : fvec16 (k, false) = Pi.single k 1 := by simp [fvec16, bsgn]
    have ht : fvec16 (k, true) = -Pi.single k 1 := by simp [fvec16, bsgn]
    rw [hf, ht, Qm16_neg, Qm16_single, neg_of_two_torsion h2, psi_two_torsion h2]
    push_cast; ring
  · rw [if_neg (fun h => hk ((sig16_fixed_iff _ k true).1 h.symm)),
      if_neg (fun h => hk ((sig16_fixed_iff _ k false).1 h.symm)), if_neg hk]
    simp

lemma card_idx32 : Fintype.card (Fin 16 × Bool) = 32 := by simp

end R33
end B905.LatticeL
