import B905L_R13_Transport
import B905L_R32_D16


/-!
# Round 32: an even unimodular lattice containing `D16` is `D16⁺`

* `Nd`: the `D16` root lattice inside `D16⁺` (basis `2e₁, e₁+e₂, …, e₁₄+e₁₅, e₁₅+e₁₆`, written
  in the basis `dBm` of `D16⁺`); `hD16 = Ndᵀ d16G Nd` is its Gram matrix (`det = 4`).
* `kernel_parity`, `class_norm`: the discriminant group of `D16`: a vector `u` with
  `hD16 u ≡ 0 (mod 2)` is congruent mod 2 to `0`, `v`, `s` or `c`; the norm `uᵀ hD16 u` is
  `≡ 4 (mod 8)` in the class `v`.
* **`intEquiv_of_D16_sublattice`**: if a rank-16 even unimodular Gram matrix `G` contains a
  sublattice with Gram matrix `hD16` (`Vᵀ G V = hD16`), then `G` is integrally equivalent to
  `D16⁺` (`d16G`).
-/

open Matrix

namespace B905.LatticeL
namespace R32

/-- The `D16` root lattice in the basis `dBm` of `D16⁺`: columns `e₀, …, e₁₄` and
`2e₁₅ − e₁ − e₃ − ⋯ − e₁₃` (the root `e₁₅+e₁₆` of the orthonormal frame). -/
def Nd : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i j =>
  if j.val = 15 then (if i.val = 15 then 2 else if i.val % 2 = 1 ∧ i.val ≤ 13 then -1 else 0)
  else if i = j then 1 else 0

/-- `2 Nd⁻¹`. -/
def NdA : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i j =>
  if j.val = 15 then (if i.val % 2 = 1 then 1 else 0)
  else if i = j then 2 else 0

/-- **The Gram matrix of the `D16` root lattice** (in the basis
`2e₁, e₁+e₂, …, e₁₄+e₁₅, e₁₅+e₁₆`). -/
def hD16 : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i j =>
  if i = j then (if i.val = 0 then 4 else 2)
  else if i.val + j.val = 1 then 2
  else if i.val + 1 = j.val ∨ j.val + 1 = i.val then 1 else 0

theorem hD16_eq : Ndᵀ * d16G * Nd = hD16 := by decide +kernel

theorem Nd_NdA : Nd * NdA = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ) := by decide +kernel

theorem NdA_Nd : NdA * Nd = (2 : ℤ) • (1 : Matrix (Fin 16) (Fin 16) ℤ) := by decide +kernel

theorem hD16_symm : hD16ᵀ = hD16 := by decide +kernel

theorem hD16_even : ∀ i, 2 ∣ hD16 i i := by decide +kernel

theorem Nd_tri : Nd.BlockTriangular id := by
  intro i j h; simp only [id] at h; unfold Nd; simp only [of_apply]
  revert i j; decide +kernel

theorem Nd_det : Nd.det = 2 := by
  rw [det_of_upperTriangular Nd_tri]; decide +kernel

theorem hD16_det : hD16.det = 4 := by
  rw [← hD16_eq, det_mul, det_mul, det_transpose, Nd_det, d16G_det]; norm_num

/-! ### The discriminant classes -/

/-- The class `e v + t s` modulo 2 (`v = e₀`, `s = e₁ + e₃ + ⋯ + e₁₅`). -/
def clsv (e t : ℤ) : Fin 16 → ℤ := fun i =>
  if i.val = 0 then e else if i.val % 2 = 1 then t else 0

/-- The spinor class `s`. -/
def sv : Fin 16 → ℤ := clsv 0 1

/-- The other spinor class `c`. -/
def cv : Fin 16 → ℤ := clsv 1 1

lemma hD16_mulVec_apply (u : Fin 16 → ℤ) (i : Fin 16) :
    (hD16 *ᵥ u) i = ∑ j, hD16 i j * u j := rfl

lemma hD16_row1 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 1 = 2 * u 0 + 2 * u 1 + u 2 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row2 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 2 = u 1 + 2 * u 2 + u 3 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row3 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 3 = u 2 + 2 * u 3 + u 4 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row4 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 4 = u 3 + 2 * u 4 + u 5 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row5 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 5 = u 4 + 2 * u 5 + u 6 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row6 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 6 = u 5 + 2 * u 6 + u 7 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row7 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 7 = u 6 + 2 * u 7 + u 8 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row8 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 8 = u 7 + 2 * u 8 + u 9 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row9 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 9 = u 8 + 2 * u 9 + u 10 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row10 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 10 = u 9 + 2 * u 10 + u 11 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row11 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 11 = u 10 + 2 * u 11 + u 12 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row12 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 12 = u 11 + 2 * u 12 + u 13 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row13 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 13 = u 12 + 2 * u 13 + u 14 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row14 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 14 = u 13 + 2 * u 14 + u 15 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

lemma hD16_row15 (u : Fin 16 → ℤ) : (hD16 *ᵥ u) 15 = u 14 + 2 * u 15 := by
  simp [mulVec, dotProduct, Fin.sum_univ_succ, hD16] <;> ring

/-- **The discriminant group of `D16` modulo 2.** -/
theorem kernel_parity (u : Fin 16 → ℤ) (hu : ∀ i, 2 ∣ (hD16 *ᵥ u) i) :
    ∃ e t : ℤ, (e = 0 ∨ e = 1) ∧ (t = 0 ∨ t = 1) ∧ ∀ i, 2 ∣ u i - clsv e t i := by
  have h1 : 2 ∣ 2 * u 0 + 2 * u 1 + u 2 := by rw [← hD16_row1 u]; exact hu 1
  have h2 : 2 ∣ u 1 + 2 * u 2 + u 3 := by rw [← hD16_row2 u]; exact hu 2
  have h3 : 2 ∣ u 2 + 2 * u 3 + u 4 := by rw [← hD16_row3 u]; exact hu 3
  have h4 : 2 ∣ u 3 + 2 * u 4 + u 5 := by rw [← hD16_row4 u]; exact hu 4
  have h5 : 2 ∣ u 4 + 2 * u 5 + u 6 := by rw [← hD16_row5 u]; exact hu 5
  have h6 : 2 ∣ u 5 + 2 * u 6 + u 7 := by rw [← hD16_row6 u]; exact hu 6
  have h7 : 2 ∣ u 6 + 2 * u 7 + u 8 := by rw [← hD16_row7 u]; exact hu 7
  have h8 : 2 ∣ u 7 + 2 * u 8 + u 9 := by rw [← hD16_row8 u]; exact hu 8
  have h9 : 2 ∣ u 8 + 2 * u 9 + u 10 := by rw [← hD16_row9 u]; exact hu 9
  have h10 : 2 ∣ u 9 + 2 * u 10 + u 11 := by rw [← hD16_row10 u]; exact hu 10
  have h11 : 2 ∣ u 10 + 2 * u 11 + u 12 := by rw [← hD16_row11 u]; exact hu 11
  have h12 : 2 ∣ u 11 + 2 * u 12 + u 13 := by rw [← hD16_row12 u]; exact hu 12
  have h13 : 2 ∣ u 12 + 2 * u 13 + u 14 := by rw [← hD16_row13 u]; exact hu 13
  have h14 : 2 ∣ u 13 + 2 * u 14 + u 15 := by rw [← hD16_row14 u]; exact hu 14
  have h15 : 2 ∣ u 14 + 2 * u 15 := by rw [← hD16_row15 u]; exact hu 15
  refine ⟨u 0 % 2, u 1 % 2, by omega, by omega, ?_⟩
  intro i
  fin_cases i <;> simp [clsv] <;> omega

/-- Changing `u` by `2k` changes the norm by a multiple of `8` when `hD16 u ≡ 0 (mod 2)`. -/
lemma norm_mod8 (a k : Fin 16 → ℤ) (ha : ∀ i, 2 ∣ (hD16 *ᵥ a) i) :
    8 ∣ (a + (2 : ℤ) • k) ⬝ᵥ (hD16 *ᵥ (a + (2 : ℤ) • k)) - a ⬝ᵥ (hD16 *ᵥ a) := by
  have hsym : ∀ x y : Fin 16 → ℤ, x ⬝ᵥ (hD16 *ᵥ y) = y ⬝ᵥ (hD16 *ᵥ x) := fun x y => by
    rw [dotProduct_mulVec, ← mulVec_transpose, hD16_symm, dotProduct_comm]
  have e : (a + (2 : ℤ) • k) ⬝ᵥ (hD16 *ᵥ (a + (2 : ℤ) • k)) - a ⬝ᵥ (hD16 *ᵥ a) =
      4 * (k ⬝ᵥ (hD16 *ᵥ a)) + 4 * (k ⬝ᵥ (hD16 *ᵥ k)) := by
    simp only [mulVec_add, mulVec_smul, dotProduct_add, add_dotProduct, dotProduct_smul,
      smul_dotProduct, smul_eq_mul]
    rw [hsym a k]
    ring
  rw [e]
  have h1 : 2 ∣ k ⬝ᵥ (hD16 *ᵥ a) := Finset.dvd_sum (fun i _ => Dvd.dvd.mul_left (ha i) _)
  have h2 : 2 ∣ k ⬝ᵥ (hD16 *ᵥ k) := R12.quad_even hD16 hD16_symm hD16_even k
  obtain ⟨p, hp⟩ := h1
  obtain ⟨q, hq⟩ := h2
  exact ⟨p + q, by rw [hp, hq]; ring⟩

lemma clsv_ker (e t : ℤ) (he : e = 0 ∨ e = 1) (ht : t = 0 ∨ t = 1) :
    ∀ i, 2 ∣ (hD16 *ᵥ clsv e t) i := by
  rcases he with rfl | rfl <;> rcases ht with rfl | rfl <;> decide +kernel

lemma clsv_norm (e t : ℤ) (he : e = 0 ∨ e = 1) (ht : t = 0 ∨ t = 1) :
    clsv e t ⬝ᵥ (hD16 *ᵥ clsv e t) = 4 * e * e + 16 * t * t + 4 * e * t := by
  rcases he with rfl | rfl <;> rcases ht with rfl | rfl <;> decide +kernel

/-- **Glue classes of an even overlattice**: if `hD16 u ≡ 0 (mod 2)`, `8 ∣ uᵀ hD16 u`, and `u` is
not `≡ 0 (mod 2)`, then `u ≡ s` or `u ≡ c (mod 2)`. -/
theorem glue_class (u : Fin 16 → ℤ) (hu : ∀ i, 2 ∣ (hD16 *ᵥ u) i)
    (hn : 8 ∣ u ⬝ᵥ (hD16 *ᵥ u)) (hne : ¬ ∀ i, 2 ∣ u i) :
    (∀ i, 2 ∣ u i - sv i) ∨ (∀ i, 2 ∣ u i - cv i) := by
  obtain ⟨e, t, he, ht, hc⟩ := kernel_parity u hu
  choose k hk using hc
  have hu' : u = clsv e t + (2 : ℤ) • k := by
    funext i; simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]; linarith [hk i]
  have h8 := norm_mod8 (clsv e t) k (clsv_ker e t he ht)
  rw [← hu', clsv_norm e t he ht] at h8
  have h8' : 8 ∣ 4 * e * e + 16 * t * t + 4 * e * t := by
    have := dvd_sub hn h8
    rwa [sub_sub_cancel] at this
  rcases ht with rfl | rfl
  · exfalso
    rcases he with rfl | rfl
    · apply hne; intro i
      exact ⟨k i, by have := hk i; simp only [clsv] at this; split_ifs at this <;> linarith⟩
    · norm_num at h8'
  · rcases he with rfl | rfl
    · left; intro i; exact ⟨k i, hk i⟩
    · right; intro i; exact ⟨k i, hk i⟩

/-! ### The overlattice argument -/

variable {G : Matrix (Fin 16) (Fin 16) ℤ}

/-- The core construction: if `Vᵀ G V = hD16`, `V M = M V = δ` with `δ = ±2`, and every `M x`
is `≡ 0` or `≡ s (mod 2)`, then `P = V · NdA / 2` is integral with `Pᵀ G P = d16G`. -/
theorem core_equiv (hsymm : Gᵀ = G) (hdet : G.det = 1) (V M : Matrix (Fin 16) (Fin 16) ℤ)
    (δ : ℤ) (hV : Vᵀ * G * V = hD16) (hVM : V * M = δ • 1) (hδ : δ = 2 ∨ δ = -2)
    (hcls : ∀ x, (∀ i, 2 ∣ (M *ᵥ x) i) ∨ ∀ i, 2 ∣ (M *ᵥ x) i - sv i) :
    ∃ P : Matrix (Fin 16) (Fin 16) ℤ, Pᵀ * G * P = d16G := by
  have hdetV : V.det * V.det = 4 := by
    have := congrArg det hV
    rw [det_mul, det_mul, det_transpose, hdet, hD16_det] at this
    linarith
  -- some `M x` is in the class `s`
  have hex : ∃ x, ∀ i, 2 ∣ (M *ᵥ x) i - sv i := by
    by_contra hno
    push_neg at hno
    have hall : ∀ x, ∀ i, 2 ∣ (M *ᵥ x) i := by
      intro x
      rcases hcls x with h | h
      · exact h
      · obtain ⟨i, hi⟩ := hno x; exact absurd (h i) hi
    have hsurj : ∀ x : Fin 16 → ℤ, ∃ z, V *ᵥ z = x := by
      intro x
      choose y hy using hall x
      refine ⟨(δ / 2) • y, ?_⟩
      have h1 : V *ᵥ (M *ᵥ x) = δ • x := by rw [mulVec_mulVec, hVM, smul_mulVec, one_mulVec]
      have h2 : M *ᵥ x = (2 : ℤ) • y := by funext i; simp [hy i]
      rw [h2, mulVec_smul] at h1
      rw [mulVec_smul]
      funext i
      have := congrFun h1 i
      simp only [Pi.smul_apply, smul_eq_mul] at this ⊢
      rcases hδ with rfl | rfl
      · norm_num; linarith
      · norm_num; linarith
    have := R12.det_sq_eq_one_of_surj V hsurj
    linarith
  obtain ⟨x0, hx0⟩ := hex
  choose w hw using hx0
  -- `V s` is even
  have hVs : ∀ i, 2 ∣ (V *ᵥ sv) i := by
    have hs : sv = M *ᵥ x0 - (2 : ℤ) • w := by
      funext i; simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]; linarith [hw i]
    have h1 : V *ᵥ (M *ᵥ x0) = δ • x0 := by rw [mulVec_mulVec, hVM, smul_mulVec, one_mulVec]
    intro i
    rw [hs, mulVec_sub, h1, mulVec_smul]
    simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
    rcases hδ with rfl | rfl
    · exact ⟨x0 i - (V *ᵥ w) i, by ring⟩
    · exact ⟨-x0 i - (V *ᵥ w) i, by ring⟩
  -- the entries of `V * NdA` are even
  have hcol : ∀ i j, 2 ∣ (V * NdA) i j := by
    intro i j
    have : (V * NdA) i j = (V *ᵥ (fun k => NdA k j)) i := by
      simp [mul_apply, mulVec, dotProduct]
    rw [this]
    by_cases hj : j.val = 15
    · have hj' : j = 15 := Fin.ext hj
      subst hj'
      have : (fun k => NdA k 15) = sv := by
        funext k; revert k; decide +kernel
      rw [this]; exact hVs i
    · have : (fun k => NdA k j) = (2 : ℤ) • (fun k => if k = j then 1 else 0) := by
        funext k
        by_cases hk : k = j <;> simp [NdA, hj, hk]
      rw [this, mulVec_smul]
      exact ⟨_, rfl⟩
  set P : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i j => (V * NdA) i j / 2 with hP
  have h2P : (2 : ℤ) • P = V * NdA := by
    ext i j; simp only [Matrix.smul_apply, smul_eq_mul, hP, of_apply]
    exact Int.mul_ediv_cancel' (hcol i j)
  have hPN : P * Nd = V := by
    have : (2 : ℤ) • (P * Nd) = (2 : ℤ) • V := by
      rw [← Matrix.smul_mul, h2P, Matrix.mul_assoc, NdA_Nd, Matrix.mul_smul, Matrix.mul_one]
    ext i j
    have := congrFun (congrFun this i) j
    simp only [Matrix.smul_apply, smul_eq_mul] at this
    linarith
  refine ⟨P, ?_⟩
  have h1 : Ndᵀ * (Pᵀ * G * P) * Nd = Ndᵀ * d16G * Nd := by
    rw [hD16_eq, ← hV, ← hPN, transpose_mul]
    simp only [Matrix.mul_assoc]
  have h2 : NdAᵀ * (Ndᵀ * (Pᵀ * G * P) * Nd) * NdA = NdAᵀ * (Ndᵀ * d16G * Nd) * NdA := by
    rw [h1]
  have key : ∀ X : Matrix (Fin 16) (Fin 16) ℤ, NdAᵀ * (Ndᵀ * X * Nd) * NdA = (4 : ℤ) • X := by
    intro X
    have hT : NdAᵀ * Ndᵀ = (2 : ℤ) • 1 := by
      rw [← transpose_mul, Nd_NdA, transpose_smul, transpose_one]
    calc NdAᵀ * (Ndᵀ * X * Nd) * NdA = (NdAᵀ * Ndᵀ) * X * (Nd * NdA) := by
          simp only [Matrix.mul_assoc]
      _ = (4 : ℤ) • X := by
          rw [hT, Nd_NdA, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.mul_one,
            smul_smul]; norm_num
  rw [key, key] at h2
  ext i j
  have := congrFun (congrFun h2 i) j
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  linarith

/-- The sign change of the first orthonormal coordinate, as an automorphism of `D16`. -/
def sig0 : Matrix (Fin 16) (Fin 16) ℤ := Matrix.of fun i j =>
  if i = j then (if i.val = 0 then -1 else 1) else if i.val = 0 ∧ j.val = 1 then -1 else 0

theorem sig0_sq : sig0 * sig0 = 1 := by decide +kernel

theorem sig0_iso : sig0ᵀ * hD16 * sig0 = hD16 := by decide +kernel

theorem sig0_cv : ∀ i, 2 ∣ (sig0 *ᵥ cv) i - sv i := by decide +kernel

/-- **An even unimodular lattice of rank 16 containing `D16` is `D16⁺`.** If a symmetric,
even, unimodular `G` admits an integral `V` with `Vᵀ G V = hD16` (a sublattice isometric to the
`D16` root lattice), then `G` is integrally equivalent to `d16G`. -/
theorem intEquiv_of_D16_sublattice (Γ : GramData 16) (V : Matrix (Fin 16) (Fin 16) ℤ)
    (hV : Vᵀ * Γ.G * V = hD16) : Nonempty (R13.IntEquiv Γ.G d16G) := by
  have hdetV : V.det * V.det = 4 := by
    have := congrArg det hV
    rw [det_mul, det_mul, det_transpose, Γ.det_one, hD16_det] at this
    linarith
  have hδ : V.det = 2 ∨ V.det = -2 := by
    have : (V.det - 2) * (V.det + 2) = 0 := by ring_nf; linarith
    rcases mul_eq_zero.1 this with h | h
    · left; linarith
    · right; linarith
  set M := V.adjugate with hM
  have hVM : V * M = V.det • 1 := mul_adjugate V
  have hMV : M * V = V.det • 1 := adjugate_mul V
  -- every `M x` satisfies the glue conditions
  have hsym : ∀ x y : Fin 16 → ℤ, x ⬝ᵥ (Γ.G *ᵥ y) = y ⬝ᵥ (Γ.G *ᵥ x) := fun x y => by
    rw [dotProduct_mulVec, ← mulVec_transpose, Γ.symm, dotProduct_comm]
  have hker : ∀ x, ∀ i, 2 ∣ (hD16 *ᵥ (M *ᵥ x)) i := by
    intro x i
    have h1 : hD16 *ᵥ (M *ᵥ x) = V.det • (Vᵀ *ᵥ (Γ.G *ᵥ x)) := by
      rw [← hV, mulVec_mulVec, mulVec_mulVec, Matrix.mul_assoc, Matrix.mul_assoc, hVM,
        Matrix.mul_smul, Matrix.mul_smul, Matrix.mul_one, smul_mulVec, ← mulVec_mulVec]
    rw [h1]
    simp only [Pi.smul_apply, smul_eq_mul]
    rcases hδ with h | h <;> rw [h]
    · exact Dvd.intro _ rfl
    · exact ⟨-(Vᵀ *ᵥ (Γ.G *ᵥ x)) i, by ring⟩
  have hnorm : ∀ x, 8 ∣ (M *ᵥ x) ⬝ᵥ (hD16 *ᵥ (M *ᵥ x)) := by
    intro x
    have h1 : V *ᵥ (M *ᵥ x) = V.det • x := by rw [mulVec_mulVec, hVM, smul_mulVec, one_mulVec]
    have h2 : (M *ᵥ x) ⬝ᵥ (hD16 *ᵥ (M *ᵥ x)) = (V.det * V.det) * (x ⬝ᵥ (Γ.G *ᵥ x)) := by
      rw [← hV]
      have : (M *ᵥ x) ⬝ᵥ ((Vᵀ * Γ.G * V) *ᵥ (M *ᵥ x)) =
          (V *ᵥ (M *ᵥ x)) ⬝ᵥ (Γ.G *ᵥ (V *ᵥ (M *ᵥ x))) := by
        rw [← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose]
      rw [this, h1]
      simp only [mulVec_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul]; ring
    rw [h2, hdetV]
    obtain ⟨k, hk⟩ := R12.quad_even Γ.G Γ.symm Γ.evenDiag x
    exact ⟨k, by rw [hk]; ring⟩
  have hclass : ∀ x, (∀ i, 2 ∣ (M *ᵥ x) i) ∨ (∀ i, 2 ∣ (M *ᵥ x) i - sv i) ∨
      (∀ i, 2 ∣ (M *ᵥ x) i - cv i) := by
    intro x
    by_cases h0 : ∀ i, 2 ∣ (M *ᵥ x) i
    · exact Or.inl h0
    · exact Or.inr (glue_class _ (hker x) (hnorm x) h0)
  -- the classes `s` and `c` cannot both occur
  have hnot : ¬ ((∃ x, ∀ i, 2 ∣ (M *ᵥ x) i - sv i) ∧ ∃ y, ∀ i, 2 ∣ (M *ᵥ y) i - cv i) := by
    rintro ⟨⟨x, hx⟩, ⟨y, hy⟩⟩
    have hxy := hclass (x + y)
    rw [mulVec_add] at hxy
    have h0 := hx 0; have h1 := hy 0; have h1' := hx 1; have h1'' := hy 1
    simp only [sv, cv, clsv] at h0 h1 h1' h1''
    norm_num at h0 h1 h1' h1''
    rcases hxy with h | h | h
    · have := h 0; simp only [Pi.add_apply] at this; omega
    · have := h 0; simp only [Pi.add_apply, sv, clsv] at this; norm_num at this; omega
    · have := h 1; simp only [Pi.add_apply, cv, clsv] at this; norm_num at this; omega
  have hiso : ∀ P : Matrix (Fin 16) (Fin 16) ℤ, Pᵀ * Γ.G * P = d16G →
      Nonempty (R13.IntEquiv Γ.G d16G) := by
    intro P hP
    have hdP : P.det = 1 ∨ P.det = -1 := by
      have := congrArg det hP
      rw [det_mul, det_mul, det_transpose, Γ.det_one, d16G_det] at this
      have h : (P.det - 1) * (P.det + 1) = 0 := by ring_nf; linarith
      rcases mul_eq_zero.1 h with h | h
      · left; linarith
      · right; linarith
    exact ⟨R13.intEquivOfDet (Γ := Γ) (Γ' := D16plus) P hdP hP⟩
  by_cases hs : ∃ y, ∀ i, 2 ∣ (M *ᵥ y) i - cv i
  · -- class `c`: twist by the sign change `sig0`
    have hnos : ∀ x, ¬ ∀ i, 2 ∣ (M *ᵥ x) i - sv i := fun x hx => hnot ⟨⟨x, hx⟩, hs⟩
    obtain ⟨P, hP⟩ := core_equiv Γ.symm Γ.det_one (V * sig0) (sig0 * M) V.det
      (by
        have : (V * sig0)ᵀ * Γ.G * (V * sig0) = sig0ᵀ * (Vᵀ * Γ.G * V) * sig0 := by
          simp only [transpose_mul, Matrix.mul_assoc]
        rw [this, hV, sig0_iso])
      (by rw [Matrix.mul_assoc, ← Matrix.mul_assoc sig0, sig0_sq, Matrix.one_mul, hVM]) hδ
      (by
        intro x
        rcases hclass x with h | h | h
        · left; intro i
          rw [← mulVec_mulVec]
          choose k hk using h
          have : M *ᵥ x = (2 : ℤ) • k := by funext j; simp [hk j]
          rw [this, mulVec_smul]; exact ⟨_, rfl⟩
        · exact absurd h (hnos x)
        · right; intro i
          rw [← mulVec_mulVec]
          choose k hk using h
          have : M *ᵥ x = cv + (2 : ℤ) • k := by
            funext j; simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]; linarith [hk j]
          rw [this, mulVec_add, mulVec_smul]
          obtain ⟨m, hm⟩ := sig0_cv i
          refine ⟨m + (sig0 *ᵥ k) i, ?_⟩
          simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
          linarith)
    exact hiso P hP
  · have hcls : ∀ x, (∀ i, 2 ∣ (M *ᵥ x) i) ∨ ∀ i, 2 ∣ (M *ᵥ x) i - sv i := by
      intro x
      rcases hclass x with h | h | h
      · exact Or.inl h
      · exact Or.inr h
      · exact absurd ⟨x, h⟩ hs
    obtain ⟨P, hP⟩ := core_equiv Γ.symm Γ.det_one V M V.det hV hVM hδ hcls
    exact hiso P hP

end R32
end B905.LatticeL
