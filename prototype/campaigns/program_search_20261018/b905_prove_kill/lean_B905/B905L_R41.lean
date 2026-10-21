import B905L_R40_Golay

/-!
# Round 41: the link from lifted actions on `N(A1²⁴)` to the `Q₈²⁴ / C` model, and the
# linear-algebra step of the permutation-type reduction

## Part A — toral elements, exactly (`typeZero_toral_iff_typ`)

For a lifted action `L` on `A1_24 = N(A1²⁴)` and an element `a` with `S a = 1` (a *toral* element),
let `w ∈ ℤ²⁴` be any integral lift of the toral vector `τ_a = toralVec L a`, let
`v = adj(G) w = G⁻¹ w` (a lattice vector) and `z = a1B v ∈ ℤ²⁴` its scaled coordinates
(`z = √2 v`, `z mod 2 ∈ C`).  In the model `SU(2)²⁴ / C`, the toral element `e^{2πi v/2}` has
`V4`-part with support `s = z mod 2` and central part `m = z/2 mod 2` on the even coordinates.
We prove that **the project's exact type-zero condition coincides with the model type**:

`TypeZero F a ↔ typ x m = 0`   for every `x : Fin 24 → V4` with `sv x = z mod 2`,

where `typ x m = |sv x| / 4 + |m \ supp x| (mod 2)` is the model type of `B905L_R40_Golay.lean`.
Intermediate steps: `TypeZero F a ↔ 8 ∣ z ⬝ᵥ z` (`typeZero_toral_iff_z`), the lift-independence
of `QLift` (`qlift_iff_of_lift`), the doubly-even property of the Golay code
(`golayCode_wt_four`, kernel-checked on all `2¹²` messages) and the arithmetic of squares mod 8.

## Part B — the linear-algebra step of the permutation-type reduction (`model_central_bound`)

For a model group with permutation image `Ē`, the central part `A₀ ≥ C` of its diagonal part lies
in `M_E = {v : E v + v ∈ C}` (commutation with the permutation lifts), and type zero of all
diagonal elements forces `A₀ ⊥ sv x` (`x ∈ X`) and `A₀ ⊥ 1`.  Then
`dim A₀ + dim (Dsp X ⊔ ⟨1⟩ ⊔ M^⊥) ≤ 24`, i.e.
`dim A₀ / C ≤ 12 - dim (D_X + ⟨1⟩ + W_E)` with `W_E = M_E^⊥`.
-/

open Matrix Module Finset
open B905.LatticeL B905.LatticeL.R39 B905.LatticeL.R20 B905.LatticeL.R15

namespace B905.R41

open B905.R40

/-! ### Part A.1: arithmetic -/

/-- Squares modulo 8. -/
lemma sq_mod_eight (k : ℤ) :
    (k * k) % 8 =
      (if k % 2 = 1 then 1 else 0) + 4 * (if k % 2 = 0 ∧ (k / 2) % 2 = 1 then 1 else 0) := by
  have h8 : 0 ≤ k % 8 ∧ k % 8 < 8 :=
    ⟨Int.emod_nonneg _ (by norm_num), Int.emod_lt_of_pos _ (by norm_num)⟩
  obtain ⟨q, hq⟩ : ∃ q, k = 8 * q + k % 8 := ⟨k / 8, (Int.mul_ediv_add_emod k 8).symm⟩
  generalize k % 8 = t at h8 hq
  subst hq
  have e : (8 * q + t) * (8 * q + t) = 8 * (8 * q * q + 2 * q * t) + t * t := by ring
  rw [e]
  obtain ⟨h0, h1⟩ := h8
  interval_cases t <;> split_ifs <;> omega

/-- `z ⬝ᵥ z ≡ #odd + 4 · #{even, z/2 odd} (mod 8)`. -/
lemma dot_self_mod_eight (z : Fin 24 → ℤ) :
    (z ⬝ᵥ z) % 8 = (((univ.filter (fun i => z i % 2 = 1)).card : ℤ) +
      4 * ((univ.filter (fun i => z i % 2 = 0 ∧ (z i / 2) % 2 = 1)).card : ℤ)) % 8 := by
  unfold dotProduct
  rw [Finset.sum_int_mod]
  simp_rw [sq_mod_eight]
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_boole, Finset.sum_boole]

lemma intCast_zmod2_ne_zero_iff (k : ℤ) : ((k : ZMod 2) ≠ 0) ↔ k % 2 = 1 := by
  rw [Ne, ZMod.intCast_zmod_eq_zero_iff_dvd]
  omega

lemma typ_term (k : ℤ) :
    (1 + (k : ZMod 2)) * ((k / 2 : ℤ) : ZMod 2) =
      if k % 2 = 0 ∧ (k / 2) % 2 = 1 then 1 else 0 := by
  rw [← ZMod.intCast_mod k 2, ← ZMod.intCast_mod (k / 2) 2]
  rcases Int.emod_two_eq_zero_or_one k with h | h <;>
    rcases Int.emod_two_eq_zero_or_one (k / 2) with h' | h' <;>
    simp [h, h', show (1 : ZMod 2) + 1 = 0 from rfl]

/-! ### Part A.2: the Golay code is doubly even -/

set_option maxHeartbeats 0 in
theorem golay_w4_0000 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 0, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0001 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 0, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0010 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 0, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0011 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 0, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0100 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 1, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0101 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 1, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0110 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 1, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_0111 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![0, 1, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1000 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 0, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1001 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 0, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1010 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 0, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1011 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 0, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1100 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 1, 0, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1101 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 1, 0, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1110 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 1, 1, 0, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

set_option maxHeartbeats 0 in
theorem golay_w4_1111 : ∀ a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter (fun i => cw ![1, 1, 1, 1, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  decide +kernel

/-- Every Golay codeword has weight divisible by 4 (on explicit messages). -/
theorem golay_wt_four' : ∀ a0 a1 a2 a3 a4 a5 a6 a7 a8 a9 a10 a11 : ZMod 2,
    4 ∣ (Finset.univ.filter
      (fun i => cw ![a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11] i ≠ 0)).card := by
  intro a0 a1 a2 a3
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a0 with rfl | rfl <;>
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a1 with rfl | rfl <;>
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a2 with rfl | rfl <;>
  rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) a3 with rfl | rfl
  · exact golay_w4_0000
  · exact golay_w4_0001
  · exact golay_w4_0010
  · exact golay_w4_0011
  · exact golay_w4_0100
  · exact golay_w4_0101
  · exact golay_w4_0110
  · exact golay_w4_0111
  · exact golay_w4_1000
  · exact golay_w4_1001
  · exact golay_w4_1010
  · exact golay_w4_1011
  · exact golay_w4_1100
  · exact golay_w4_1101
  · exact golay_w4_1110
  · exact golay_w4_1111

/-- **The extended Golay code is doubly even.** -/
theorem golayCode_wt_four {d : Fin 24 → ZMod 2} (hd : d ∈ golayCode) : 4 ∣ wt d := by
  obtain ⟨v, rfl⟩ := hd
  have e : v = ![v 0, v 1, v 2, v 3, v 4, v 5, v 6, v 7, v 8, v 9, v 10, v 11] := by
    funext j; fin_cases j <;> rfl
  change 4 ∣ (univ.filter (fun i => cw v i ≠ 0)).card
  rw [e]
  exact golay_wt_four' _ _ _ _ _ _ _ _ _ _ _ _

/-! ### Part A.3: lattice side -/

/-- `QLift N x` does not depend on the chosen lift (for symmetric `N`). -/
theorem qlift_iff_of_lift {n : ℕ} (N : Matrix (Fin n) (Fin n) ℤ) (hN : Nᵀ = N)
    (x : Fin n → ZMod 2) (w : Fin n → ℤ) (hw : ∀ i, (w i : ZMod 2) = x i) :
    QLift N x ↔ 4 ∣ w ⬝ᵥ (N *ᵥ w) := by
  constructor
  · rintro ⟨w', hw', h4⟩
    have hdiv : ∀ i, (2 : ℤ) ∣ w i - w' i := fun i =>
      (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ 2).1 ((hw' i).trans (hw i).symm)
    set u : Fin n → ℤ := fun i => (w i - w' i) / 2
    have hwu : w = w' + (2 : ℤ) • u := by
      funext i
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, u]
      rw [Int.mul_ediv_cancel' (hdiv i)]; ring
    have hsym : u ⬝ᵥ (N *ᵥ w') = w' ⬝ᵥ (N *ᵥ u) := by
      rw [dotProduct_mulVec, ← mulVec_transpose, hN, dotProduct_comm]
    have hexp : w ⬝ᵥ (N *ᵥ w) = w' ⬝ᵥ (N *ᵥ w') + 4 * (w' ⬝ᵥ (N *ᵥ u) + u ⬝ᵥ (N *ᵥ u)) := by
      rw [hwu]
      simp only [mulVec_add, mulVec_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
        dotProduct_smul, smul_eq_mul]
      rw [hsym]; ring
    rw [hexp]
    exact dvd_add h4 (dvd_mul_right _ _)
  · intro h
    exact ⟨w, hw, h⟩

/-- Generic form of `z_dot_self`. -/
lemma z_dot_self_gen {n : ℕ} (B G : Matrix (Fin n) (Fin n) ℤ)
    (hBG : ∀ x y, (B *ᵥ x) ⬝ᵥ (B *ᵥ y) = 2 * (x ⬝ᵥ (G *ᵥ y))) (hdet : G.det = 1)
    (hsym : Gᵀ = G) (w : Fin n → ℤ) :
    (B *ᵥ (G.adjugate *ᵥ w)) ⬝ᵥ (B *ᵥ (G.adjugate *ᵥ w)) = 2 * (w ⬝ᵥ (G.adjugate *ᵥ w)) := by
  rw [hBG, mulVec_mulVec, mul_adjugate, hdet, one_smul, one_mulVec]
  congr 1
  rw [dotProduct_comm, dotProduct_mulVec, ← mulVec_transpose, adjugate_transpose, hsym]

/-- Scaled coordinates of `v = adj(G) w`: `z ⬝ᵥ z = 2 · wᵀ adj(G) w`. -/
theorem z_dot_self (w : Fin 24 → ℤ) :
    (a1B *ᵥ (a1G.adjugate *ᵥ w)) ⬝ᵥ (a1B *ᵥ (a1G.adjugate *ᵥ w)) =
      2 * (w ⬝ᵥ (a1G.adjugate *ᵥ w)) :=
  z_dot_self_gen a1B a1G a1_z_dot a1G_det a1G_symm w

/-- The scaled coordinates of any lattice vector reduce to a Golay codeword. -/
theorem z_mod_two_mem (v : Fin 24 → ℤ) :
    (fun i => (((a1B *ᵥ v) i : ℤ) : ZMod 2)) ∈ golayCode :=
  ⟨fun j => (v (Fin.castAdd 12 j) : ZMod 2), by funext i; exact (z_mod_two v i).symm⟩

section Link

variable {r : ℕ} (L : LiftedAction A1_24.G r) (F : FixedData L)

/-- **Exact type zero for toral elements of `N(A1²⁴)`:** `TypeZero F a ↔ 8 ∣ z ⬝ᵥ z`, where
`z = a1B (adj G) w` are the scaled coordinates of the lattice vector `G⁻¹ w` for any integral lift
`w` of the toral vector `τ_a`. -/
theorem typeZero_toral_iff_z (a : Fin r → ZMod 2) (ha : L.S a = 1) (w : Fin 24 → ℤ)
    (hw : ∀ i, (w i : ZMod 2) = toralVec L a i) :
    TypeZero F a ↔ 8 ∣ (a1B *ᵥ (a1G.adjugate *ᵥ w)) ⬝ᵥ (a1B *ᵥ (a1G.adjugate *ᵥ w)) := by
  rw [typeZero_toral_iff A1_24 L F a ha]
  have hsym : (A1_24.G.adjugate)ᵀ = A1_24.G.adjugate := by
    rw [adjugate_transpose, A1_24.symm]
  rw [qlift_iff_of_lift _ hsym _ w hw, z_dot_self]
  change 4 ∣ w ⬝ᵥ (a1G.adjugate *ᵥ w) ↔ _
  omega

/-- **The link to the `Q₈²⁴ / C` model for toral elements.**  With `z` as above, for every
`x : Fin 24 → V4` whose support vector is `z mod 2`, the element `a` has type zero iff the model
element `(x, z/2 mod 2)` has model type `0`. -/
theorem typeZero_toral_iff_typ (a : Fin r → ZMod 2) (ha : L.S a = 1) (w : Fin 24 → ℤ)
    (hw : ∀ i, (w i : ZMod 2) = toralVec L a i) (x : Fin 24 → V4)
    (hx : sv x = fun i => (((a1B *ᵥ (a1G.adjugate *ᵥ w)) i : ℤ) : ZMod 2)) :
    TypeZero F a ↔
      typ x (fun i => (((a1B *ᵥ (a1G.adjugate *ᵥ w)) i / 2 : ℤ) : ZMod 2)) = 0 := by
  rw [typeZero_toral_iff_z L F a ha w hw]
  have hmem := z_mod_two_mem (a1G.adjugate *ᵥ w)
  generalize a1B *ᵥ (a1G.adjugate *ᵥ w) = z at hmem hx ⊢
  rw [← hx] at hmem
  have h4 := golayCode_wt_four hmem
  have hwt : wt (sv x) = (univ.filter (fun i => z i % 2 = 1)).card := by
    unfold wt; rw [hx]
    congr 1; ext i; simp only [mem_filter, mem_univ, true_and]
    exact intCast_zmod2_ne_zero_iff _
  have hsum : ∑ i, (1 + sv x i) * ((z i / 2 : ℤ) : ZMod 2) =
      ((univ.filter (fun i => z i % 2 = 0 ∧ (z i / 2) % 2 = 1)).card : ZMod 2) := by
    rw [hx]; simp_rw [typ_term]; rw [Finset.sum_boole]
  unfold typ
  rw [hsum, hwt]
  rw [hwt] at h4
  set N1 := (univ.filter (fun i => z i % 2 = 1)).card
  set N2 := (univ.filter (fun i => z i % 2 = 0 ∧ (z i / 2) % 2 = 1)).card
  have hd := dot_self_mod_eight z
  rw [← Nat.cast_add, ZMod.natCast_eq_zero_iff]
  constructor
  · intro h8; omega
  · intro h2; omega

end Link

/-! ### Part B: the linear-algebra step of the permutation-type reduction -/

/-- **Central-part bound.**  If `A₀ ≤ M`, `A₀ ⊥ sv x` for all `x ∈ X` and `A₀ ⊥ 1`, then
`dim A₀ + dim (Dsp X ⊔ ⟨1⟩ ⊔ M^⊥) ≤ n`. -/
theorem central_bound {n : ℕ} (X : Submodule (ZMod 2) (Fin n → V4))
    (A₀ M : Submodule (ZMod 2) (Fin n → ZMod 2)) (hM : A₀ ≤ M)
    (hX : ∀ a ∈ A₀, ∀ x ∈ X, a ⬝ᵥ sv x = 0)
    (h1 : ∀ a ∈ A₀, a ⬝ᵥ (1 : Fin n → ZMod 2) = 0) :
    finrank (ZMod 2) A₀ +
      finrank (ZMod 2) ↥(Dsp X ⊔ Submodule.span (ZMod 2) {(1 : Fin n → ZMod 2)} ⊔
        B905.R40.dotB.orthogonal M) ≤ n := by
  have hle : Dsp X ⊔ Submodule.span (ZMod 2) {(1 : Fin n → ZMod 2)} ⊔
      B905.R40.dotB.orthogonal M ≤
      B905.R40.dotB.orthogonal A₀ := by
    refine sup_le (sup_le ?_ ?_) (LinearMap.BilinForm.orthogonal_le hM)
    · refine Submodule.span_le.2 ?_
      rintro _ ⟨x, hx, rfl⟩
      exact LinearMap.BilinForm.mem_orthogonal_iff.2 fun a ha => hX a ha x hx
    · refine Submodule.span_le.2 ?_
      rintro _ rfl
      exact LinearMap.BilinForm.mem_orthogonal_iff.2 fun a ha => h1 a ha
  have h := Submodule.finrank_mono hle
  have h2 := finrank_add_finrank_dotB_orth A₀
  simp only [Fintype.card_fin] at h2
  omega

/-- **Model reduction for a permutation type (linear-algebra step).**  Model data: the diagonal
part of the group is `{(x, μ x + a) | x ∈ X, a ∈ A₀}` with `C ≤ A₀`, and `A₀ ≤ M` (for a
permutation image `Ē`, `M = M_E = {v : E v + v ∈ C}` expresses commutation with the lifts of `Ē`).
If every diagonal element has model type `0`, then
`dim A₀ - dim C ≤ 12 - dim (D_X ⊔ ⟨1⟩ ⊔ M^⊥)`, hence the diagonal rank satisfies
`r_d = dim X + dim A₀ / C ≤ dim X + 12 - dim (D_X ⊔ ⟨1⟩ ⊔ M^⊥)`. -/
theorem model_central_bound (X : Submodule (ZMod 2) (Fin 24 → V4))
    (A₀ M : Submodule (ZMod 2) (Fin 24 → ZMod 2)) (hC : golayCode ≤ A₀) (hM : A₀ ≤ M)
    (μ : (Fin 24 → V4) → (Fin 24 → ZMod 2))
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typ x (μ x + a) = 0) :
    finrank (ZMod 2) X + (finrank (ZMod 2) A₀ - finrank (ZMod 2) golayCode) +
      finrank (ZMod 2) ↥(Dsp X ⊔ Submodule.span (ZMod 2) {(1 : Fin 24 → ZMod 2)} ⊔
        B905.R40.dotB.orthogonal M) ≤
      finrank (ZMod 2) X + 12 := by
  have hX : ∀ a ∈ A₀, ∀ x ∈ X, a ⬝ᵥ sv x = 0 := by
    intro a ha x hx
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    have hx0 := htyp x hx 0 A₀.zero_mem
    have hxa := htyp x hx a ha
    rw [add_zero] at h00 hx0
    exact orth_of_typeZero x (μ 0) (μ x) a h00 h0a hx0 hxa
  have h1 : ∀ a ∈ A₀, a ⬝ᵥ (1 : Fin 24 → ZMod 2) = 0 := by
    intro a ha
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    rw [add_zero] at h00
    rw [typ_add, h00, zero_add, sv_zero, dotProduct_zero, add_zero] at h0a
    simp only [dotProduct, Pi.one_apply, mul_one]
    exact h0a
  have h := central_bound X A₀ M hM hX h1
  have h2 := Submodule.finrank_mono hC
  rw [finrank_golayCode] at h2 ⊢
  omega

end B905.R41
