import B905L_R12_Minkowski

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

open Matrix

namespace B905.LatticeL.R12

/-! ### Orthogonal complements of a vector and their Gram determinants -/

/-- The linear functional `x ↦ w ⬝ᵥ x` on `ℤⁿ`. -/
def dotL {n : ℕ} (w : Fin n → ℤ) : (Fin n → ℤ) →ₗ[ℤ] ℤ where
  toFun x := w ⬝ᵥ x
  map_add' x y := dotProduct_add w x y
  map_smul' t x := by simp only [RingHom.id_apply]; exact dotProduct_smul t w x

@[simp] lemma dotL_apply {n : ℕ} (w x : Fin n → ℤ) : dotL w x = w ⬝ᵥ x := rfl

/-- A square integer matrix whose `mulVec` is surjective has determinant `±1`. -/
lemma det_sq_eq_one_of_surj {n : ℕ} (P : Matrix (Fin n) (Fin n) ℤ)
    (hsurj : ∀ x : Fin n → ℤ, ∃ z, P *ᵥ z = x) : P.det * P.det = 1 := by
  choose f hf using hsurj
  let Q : Matrix (Fin n) (Fin n) ℤ := Matrix.of fun i j => f (Pi.single j 1) i
  have hPQ : P * Q = 1 := by
    ext i j
    have := congrFun (hf (Pi.single j 1)) i
    simp only [mulVec, dotProduct] at this
    simp only [mul_apply, Q, of_apply, this, one_apply, Pi.single_apply]
  have h := congrArg Matrix.det hPQ
  rw [det_mul, det_one] at h
  have hu : IsUnit P.det := IsUnit.of_mul_eq_one _ h
  rcases Int.isUnit_iff.1 hu with h1 | h1 <;> rw [h1] <;> norm_num

/-- **Complement of a primitive functional.** If `w ⬝ᵥ y = 1`, the kernel of `x ↦ w ⬝ᵥ x` on
`ℤ^{m+1}` has a `ℤ`-basis `U` (columns), and the Gram determinant of `U` is
`det (Uᵀ G U) = wᵀ adj(G) w`. -/
theorem complement_basis {m : ℕ} (G : Matrix (Fin (m + 1)) (Fin (m + 1)) ℤ)
    (w y : Fin (m + 1) → ℤ) (hwy : w ⬝ᵥ y = 1) :
    ∃ U : Matrix (Fin (m + 1)) (Fin m) ℤ,
      (∀ z, w ⬝ᵥ (U *ᵥ z) = 0) ∧ (∀ x, w ⬝ᵥ x = 0 → ∃ z, U *ᵥ z = x) ∧
      Function.Injective U.mulVec ∧ (∀ c : Fin m → ℤ, ∃ x, Uᵀ *ᵥ x = c) ∧
      (Uᵀ * G * U).det = w ⬝ᵥ (G.adjugate *ᵥ w) := by
  classical
  set Kmod := LinearMap.ker (dotL w) with hKmod
  obtain ⟨k, b⟩ := Kmod.basisOfPid (Pi.basisFun ℤ (Fin (m + 1)))
  -- the rank of the kernel
  have hrange : LinearMap.range (dotL w) = ⊤ := by
    rw [eq_top_iff]
    intro t _
    refine ⟨t • y, ?_⟩
    rw [dotL_apply, dotProduct_smul, hwy, smul_eq_mul, mul_one]
  have hk : k = m := by
    have h1 := LinearMap.rank_range_add_rank_ker (dotL w)
    rw [hrange, rank_top, Module.rank_self, ← b.mk_eq_rank''] at h1
    simp only [Cardinal.mk_fintype, Fintype.card_fin, rank_fin_fun] at h1
    have h2 : ((1 + k : ℕ) : Cardinal) = ((m + 1 : ℕ) : Cardinal) := by
      rw [Nat.cast_add, Nat.cast_one]
      exact h1
    have := Nat.cast_injective h2
    omega
  subst hk
  have hbker : ∀ j, w ⬝ᵥ (b j : Fin (k + 1) → ℤ) = 0 := fun j => by
    have h : (b j : Fin (k + 1) → ℤ) ∈ LinearMap.ker (dotL w) := (b j).2
    rw [LinearMap.mem_ker, dotL_apply] at h
    exact h
  set U : Matrix (Fin (k + 1)) (Fin k) ℤ := Matrix.of fun i j => (b j : Fin (k + 1) → ℤ) i with hU
  have hUz : ∀ z : Fin k → ℤ, U *ᵥ z = ((∑ j, z j • b j : Kmod) : Fin (k + 1) → ℤ) := by
    intro z
    funext i
    simp only [hU, mulVec, dotProduct, of_apply, Submodule.coe_sum, Submodule.coe_smul,
      Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
    apply Finset.sum_congr rfl
    intro j _
    ring
  have hUker : ∀ z, w ⬝ᵥ (U *ᵥ z) = 0 := by
    intro z
    have h : ((∑ j, z j • b j : Kmod) : Fin (k + 1) → ℤ) ∈ LinearMap.ker (dotL w) :=
      (∑ j, z j • b j : Kmod).2
    rw [LinearMap.mem_ker, dotL_apply] at h
    rw [hUz]
    exact h
  have hUspan : ∀ x, w ⬝ᵥ x = 0 → ∃ z, U *ᵥ z = x := by
    intro x hx
    have hxK : x ∈ Kmod := by
      show x ∈ LinearMap.ker (dotL w)
      rw [LinearMap.mem_ker, dotL_apply]
      exact hx
    refine ⟨fun j => b.repr ⟨x, hxK⟩ j, ?_⟩
    rw [hUz]
    have := b.sum_repr ⟨x, hxK⟩
    rw [this]
  have hUinj : Function.Injective U.mulVec := by
    intro z z' h
    rw [hUz, hUz] at h
    have h' := Subtype.ext h
    have e1 := b.repr_sum_self z
    have e2 := b.repr_sum_self z'
    rw [h'] at e1
    rw [← e1, e2]
  refine ⟨U, hUker, hUspan, hUinj, ?_⟩
  -- the completed basis matrix
  set P : Matrix (Fin (k + 1)) (Fin (k + 1)) ℤ :=
    Matrix.of fun i j => Fin.lastCases (y i) (fun j' => U i j') j with hP
  have hPU : U = P.submatrix id Fin.castSucc := by
    ext i j
    simp [hP]
  have hPmul : ∀ v : Fin (k + 1) → ℤ,
      P *ᵥ v = U *ᵥ (fun j => v (Fin.castSucc j)) + v (Fin.last k) • y := by
    intro v
    funext i
    simp only [mulVec, dotProduct, Fin.sum_univ_castSucc, hP, of_apply, Fin.lastCases_castSucc,
      Fin.lastCases_last, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    ring
  have hPsurj : ∀ x : Fin (k + 1) → ℤ, ∃ z, P *ᵥ z = x := by
    intro x
    obtain ⟨z, hz⟩ := hUspan (x - (w ⬝ᵥ x) • y) (by
      rw [dotProduct_sub, dotProduct_smul, hwy, smul_eq_mul, mul_one, sub_self])
    refine ⟨Fin.snoc z (w ⬝ᵥ x), ?_⟩
    rw [hPmul]
    simp only [Fin.snoc_castSucc, Fin.snoc_last]
    rw [hz]
    abel
  have hdetP := det_sq_eq_one_of_surj P hPsurj
  have hsurjT : ∀ c : Fin k → ℤ, ∃ x, Uᵀ *ᵥ x = c := by
    choose f hf using hPsurj
    let Q : Matrix (Fin (k + 1)) (Fin (k + 1)) ℤ := Matrix.of fun i j => f (Pi.single j 1) i
    have hPQ : P * Q = 1 := by
      ext i j
      have := congrFun (hf (Pi.single j 1)) i
      simp only [mulVec, dotProduct] at this
      simp only [mul_apply, Q, of_apply, this, one_apply, Pi.single_apply]
    have hQP : Q * P = 1 := mul_eq_one_comm.mp hPQ
    intro c
    refine ⟨Qᵀ *ᵥ Fin.snoc c 0, ?_⟩
    have hc : Pᵀ *ᵥ (Qᵀ *ᵥ Fin.snoc c 0) = Fin.snoc c 0 := by
      rw [mulVec_mulVec, ← transpose_mul, hQP, transpose_one, one_mulVec]
    funext j
    have hj := congrFun hc (Fin.castSucc j)
    rw [Fin.snoc_castSucc] at hj
    rw [← hj, hPU]
    simp only [mulVec, dotProduct, transpose_apply, submatrix_apply, id]
  refine ⟨hsurjT, ?_⟩
  have hwP : w ᵥ* P = Pi.single (Fin.last k) 1 := by
    funext j
    refine Fin.lastCases ?_ (fun j' => ?_) j
    · simp only [vecMul, dotProduct, hP, of_apply, Fin.lastCases_last, Pi.single_eq_same]
      exact hwy
    · simp only [vecMul, dotProduct, hP, of_apply, Fin.lastCases_castSucc]
      rw [Pi.single_eq_of_ne (Fin.castSucc_lt_last j').ne]
      have := hUker (Pi.single j' 1)
      simpa [mulVec, dotProduct, Pi.single_apply, hU] using this
  -- the last row of `adj P` is `det P • w`
  have hrow : ∀ a, P.adjugate (Fin.last k) a = P.det * w a := by
    intro a
    have h1 : w ᵥ* (P * P.adjugate) = (Pi.single (Fin.last k) 1) ᵥ* P.adjugate := by
      rw [← vecMul_vecMul, hwP]
    rw [mul_adjugate] at h1
    have h2 := congrFun h1 a
    simp only [vecMul, dotProduct, Matrix.smul_apply, one_apply, smul_eq_mul, mul_ite, mul_one,
      mul_zero, Finset.mem_univ, if_true, Pi.single_apply, ite_mul, one_mul,
      zero_mul, Finset.sum_ite_eq'] at h2
    rw [← h2, mul_comm]
  -- the Gram determinant as a cofactor
  set Gt : Matrix (Fin (k + 1)) (Fin (k + 1)) ℤ := Pᵀ * G * P with hGt
  have hH : Uᵀ * G * U = Gt.submatrix Fin.castSucc Fin.castSucc := by
    rw [hPU, hGt]
    ext i j
    simp only [submatrix_apply, mul_apply, transpose_apply, id]
  have hcof : Gt.adjugate (Fin.last k) (Fin.last k) = (Uᵀ * G * U).det := by
    rw [adjugate_fin_succ_eq_det_submatrix, Fin.succAbove_last, hH]
    have : (-1 : ℤ) ^ ((Fin.last k : ℕ) + (Fin.last k : ℕ)) = 1 := by
      rw [← two_mul, pow_mul]
      norm_num
    rw [this, one_mul]
  rw [← hcof, hGt, adjugate_mul_distrib, adjugate_mul_distrib, ← adjugate_transpose]
  simp only [mul_apply, transpose_apply, hrow]
  simp only [dotProduct, mulVec, Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro a _
  apply Finset.sum_congr rfl
  intro c _
  have : P.det * P.det * (w a * (G.adjugate a c * w c)) = w a * (G.adjugate a c * w c) := by
    rw [hdetP, one_mul]
  rw [← this]
  ring

end B905.LatticeL.R12

namespace B905.LatticeL.R12

/-- Gram matrices of sublattices: if `U` is injective, `Uᵀ G U` is again symmetric, positive
definite and even. -/
lemma gram_sub {n m : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (U : Matrix (Fin n) (Fin m) ℤ) (hU : Function.Injective U.mulVec) :
    (Uᵀ * G * U)ᵀ = Uᵀ * G * U ∧
      (∀ z : Fin m → ℤ, z ≠ 0 → 0 < z ⬝ᵥ ((Uᵀ * G * U) *ᵥ z)) ∧
      (∀ j, 2 ∣ (Uᵀ * G * U) j j) := by
  have hq : ∀ z, z ⬝ᵥ ((Uᵀ * G * U) *ᵥ z) = (U *ᵥ z) ⬝ᵥ (G *ᵥ (U *ᵥ z)) := by
    intro z
    rw [← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose]
  refine ⟨?_, ?_, ?_⟩
  · rw [transpose_mul, transpose_mul, transpose_transpose, hsymm, Matrix.mul_assoc]
  · intro z hz
    rw [hq]
    apply hpos
    intro h0
    apply hz
    apply hU
    rw [h0, mulVec_zero]
  · intro j
    have h := quad_even G hsymm heven (U *ᵥ Pi.single j 1)
    rw [← hq] at h
    simpa [dotProduct, mulVec, Pi.single_apply] using h

/-- **Complement of a root.** For a root `v` (`vᵀ G v = 2`) of a symmetric integral `G`, the
orthogonal complement `{x | xᵀ G v = 0}` has a `ℤ`-basis `U`, and its Gram determinant satisfies
`g² · det (Uᵀ G U) = 2 · det G` with `g ∈ {1, 2}`. -/
theorem root_complement {m : ℕ} (G : Matrix (Fin (m + 1)) (Fin (m + 1)) ℤ) (hsymm : Gᵀ = G)
    (v : Fin (m + 1) → ℤ) (hv : v ⬝ᵥ (G *ᵥ v) = 2) :
    ∃ U : Matrix (Fin (m + 1)) (Fin m) ℤ,
      (∀ z, (U *ᵥ z) ⬝ᵥ (G *ᵥ v) = 0) ∧ (∀ x, x ⬝ᵥ (G *ᵥ v) = 0 → ∃ z, U *ᵥ z = x) ∧
      Function.Injective U.mulVec ∧ (∀ c : Fin m → ℤ, ∃ x, Uᵀ *ᵥ x = c) ∧
      ∃ g : ℤ, (g = 1 ∨ g = 2) ∧ g ^ 2 * (Uᵀ * G * U).det = 2 * G.det := by
  classical
  have hGsym : ∀ x y : Fin (m + 1) → ℤ, x ⬝ᵥ (G *ᵥ y) = y ⬝ᵥ (G *ᵥ x) := by
    intro x y
    rw [dotProduct_mulVec, ← vecMul_transpose, hsymm, dotProduct_comm]
  have hadj : (G *ᵥ v) ⬝ᵥ (G.adjugate *ᵥ (G *ᵥ v)) = 2 * G.det := by
    rw [dotProduct_comm, hGsym, mulVec_mulVec, mul_adjugate, smul_mulVec, one_mulVec,
      dotProduct_smul, smul_eq_mul, hv]
    ring
  set u : Fin (m + 1) → ℤ := G *ᵥ v with hu
  -- the ideal generated by the entries of `u`
  set I : Submodule ℤ ℤ := LinearMap.range (dotL u) with hI
  obtain ⟨g0, hg0⟩ := (IsPrincipalIdealRing.principal I).principal
  have hg0mem : g0 ∈ I := by rw [hg0]; exact Submodule.mem_span_singleton_self g0
  obtain ⟨y0, hy0⟩ := LinearMap.mem_range.1 hg0mem
  rw [dotL_apply] at hy0
  have hdvd : ∀ i, g0 ∣ u i := by
    intro i
    have : u i ∈ I := ⟨Pi.single i 1, by simp [dotProduct, Pi.single_apply]⟩
    rw [hg0, Submodule.mem_span_singleton] at this
    obtain ⟨a, ha⟩ := this
    exact ⟨a, by rw [← ha, smul_eq_mul, mul_comm]⟩
  have huv : u ⬝ᵥ v = 2 := by rw [dotProduct_comm, hu]; exact hv
  have hg02 : g0 ∣ 2 := by
    rw [← huv]
    exact Finset.dvd_sum (fun i _ => (hdvd i).mul_right _)
  have hg0ne : g0 ≠ 0 := by
    rintro rfl
    simp at hg02
  set w : Fin (m + 1) → ℤ := fun i => u i / g0 with hw
  have huw : u = g0 • w := by
    funext i
    simp only [hw, Pi.smul_apply, smul_eq_mul]
    exact (Int.mul_ediv_cancel' (hdvd i)).symm
  have hwy : w ⬝ᵥ y0 = 1 := by
    have : g0 * (w ⬝ᵥ y0) = g0 * 1 := by
      rw [mul_one, ← smul_eq_mul, ← smul_dotProduct, ← huw, hy0]
    exact mul_left_cancel₀ hg0ne this
  obtain ⟨U, hUker, hUspan, hUinj, hUsurj, hdet⟩ := complement_basis G w y0 hwy
  refine ⟨U, ?_, ?_, hUinj, hUsurj, ?_⟩
  · intro z
    rw [dotProduct_comm, huw, smul_dotProduct, hUker, smul_zero]
  · intro x hx
    apply hUspan
    rw [dotProduct_comm, huw, smul_dotProduct, smul_eq_mul] at hx
    exact (mul_eq_zero.1 hx).resolve_left hg0ne
  · have hkey : g0 ^ 2 * (Uᵀ * G * U).det = 2 * G.det := by
      rw [hdet]
      have h1 : g0 ^ 2 * (w ⬝ᵥ (G.adjugate *ᵥ w)) = u ⬝ᵥ (G.adjugate *ᵥ u) := by
        rw [huw, mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]
        ring
      rw [h1]
      exact hadj
    have hcases : g0 = 1 ∨ g0 = -1 ∨ g0 = 2 ∨ g0 = -2 := by
      have hle := Int.le_of_dvd (by norm_num) hg02
      have hle' : -g0 ≤ 2 := Int.le_of_dvd (by norm_num) ((neg_dvd).2 hg02)
      have : g0 ≠ 0 := hg0ne
      omega
    rcases hcases with h | h | h | h
    · exact ⟨1, Or.inl rfl, by rw [← hkey, h]⟩
    · exact ⟨1, Or.inl rfl, by rw [← hkey, h]; norm_num⟩
    · exact ⟨2, Or.inr rfl, by rw [← hkey, h]⟩
    · exact ⟨2, Or.inr rfl, by rw [← hkey, h]; norm_num⟩

end B905.LatticeL.R12

namespace B905.LatticeL.R12

/-! ### Roots from the volume condition in ranks 4 to 7 -/

/-- Minkowski with radius `2` for even lattices: a root exists as soon as
`√(det G) < (√π)ⁿ / Γ(n/2 + 1)`. -/
theorem exists_root_of_vol {n : ℕ} (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hvol : Real.sqrt (G.det : ℝ) < (Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1)) :
    ∃ x : Fin n → ℤ, x ⬝ᵥ (G *ᵥ x) = 2 := by
  have hGam : 0 < Real.Gamma ((n : ℝ) / 2 + 1) := Real.Gamma_pos_of_pos (by positivity)
  obtain ⟨x, hx0, hx⟩ := exists_short_vector hn G hsymm hpos 2 (by norm_num) (by
    rw [mul_div_assoc]
    exact mul_lt_mul_of_pos_left hvol (by positivity))
  refine ⟨x, ?_⟩
  have h1 := hpos x hx0
  obtain ⟨k, hk⟩ := quad_even G hsymm heven x
  have h3 : x ⬝ᵥ (G *ᵥ x) < 4 := by
    have : ((x ⬝ᵥ (G *ᵥ x) : ℤ) : ℝ) < 4 := by norm_num at hx ⊢; exact hx
    exact_mod_cast this
  omega

lemma pi_cube_gt : (27 : ℝ) < Real.pi ^ 3 := by
  have h3 := Real.pi_gt_three
  have : (3 : ℝ) ^ 3 < Real.pi ^ 3 := pow_lt_pow_left₀ h3 (by norm_num) (by norm_num)
  norm_num at this
  linarith

lemma pi_sq_gt : (9 : ℝ) < Real.pi ^ 2 := by
  have h3 := Real.pi_gt_three
  nlinarith

lemma sqrtpi_pow_even (k : ℕ) : (Real.sqrt Real.pi) ^ (2 * k) = Real.pi ^ k := by
  rw [pow_mul, Real.sq_sqrt Real.pi_pos.le]

lemma vol_seven (D : ℝ) (hD : D ≤ 16) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 7 / Real.Gamma (((7 : ℕ) : ℝ) / 2 + 1) := by
  have hs := Real.sqrt_pos.2 Real.pi_pos
  have hΓ : Real.Gamma (((7 : ℕ) : ℝ) / 2 + 1) = 105 / 16 * Real.sqrt Real.pi := by
    rw [show ((7 : ℕ) : ℝ) / 2 + 1 = 7 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      show (7 : ℝ) / 2 = 5 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      show (5 : ℝ) / 2 = 3 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      show (3 : ℝ) / 2 = 1 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      Real.Gamma_one_half_eq]
    ring
  have hval : (Real.sqrt Real.pi) ^ 7 / Real.Gamma (((7 : ℕ) : ℝ) / 2 + 1) =
      16 / 105 * Real.pi ^ 3 := by
    rw [hΓ, show (7 : ℕ) = 2 * 3 + 1 by rfl, pow_succ, sqrtpi_pow_even]
    field_simp
  rw [hval]
  have h1 : Real.sqrt D ≤ 4 := by
    rw [show (4 : ℝ) = Real.sqrt 16 by rw [show (16 : ℝ) = 4 ^ 2 by norm_num,
      Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt hD
  have := pi_cube_gt
  nlinarith

lemma vol_six (D : ℝ) (hD : D ≤ 16) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 6 / Real.Gamma (((6 : ℕ) : ℝ) / 2 + 1) := by
  have hΓ : Real.Gamma (((6 : ℕ) : ℝ) / 2 + 1) = 6 := by
    rw [show ((6 : ℕ) : ℝ) / 2 + 1 = ((3 : ℕ) : ℝ) + 1 by norm_num, Real.Gamma_nat_eq_factorial]
    norm_num [Nat.factorial]
  rw [hΓ, show (6 : ℕ) = 2 * 3 by rfl, sqrtpi_pow_even]
  have h1 : Real.sqrt D ≤ 4 := by
    rw [show (4 : ℝ) = Real.sqrt 16 by rw [show (16 : ℝ) = 4 ^ 2 by norm_num,
      Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt hD
  have := pi_cube_gt
  rw [lt_div_iff₀ (by norm_num)]
  nlinarith

lemma vol_five (D : ℝ) (hD : D ≤ 16) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 5 / Real.Gamma (((5 : ℕ) : ℝ) / 2 + 1) := by
  have hs := Real.sqrt_pos.2 Real.pi_pos
  have hΓ : Real.Gamma (((5 : ℕ) : ℝ) / 2 + 1) = 15 / 8 * Real.sqrt Real.pi := by
    rw [show ((5 : ℕ) : ℝ) / 2 + 1 = 5 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      show (5 : ℝ) / 2 = 3 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      show (3 : ℝ) / 2 = 1 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      Real.Gamma_one_half_eq]
    ring
  have hval : (Real.sqrt Real.pi) ^ 5 / Real.Gamma (((5 : ℕ) : ℝ) / 2 + 1) =
      8 / 15 * Real.pi ^ 2 := by
    rw [hΓ, show (5 : ℕ) = 2 * 2 + 1 by rfl, pow_succ, sqrtpi_pow_even]
    field_simp
  rw [hval]
  have h1 : Real.sqrt D ≤ 4 := by
    rw [show (4 : ℝ) = Real.sqrt 16 by rw [show (16 : ℝ) = 4 ^ 2 by norm_num,
      Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt hD
  have := pi_sq_gt
  nlinarith

lemma vol_four (D : ℝ) (hD : D ≤ 16) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 4 / Real.Gamma (((4 : ℕ) : ℝ) / 2 + 1) := by
  have hΓ : Real.Gamma (((4 : ℕ) : ℝ) / 2 + 1) = 2 := by
    rw [show ((4 : ℕ) : ℝ) / 2 + 1 = ((2 : ℕ) : ℝ) + 1 by norm_num, Real.Gamma_nat_eq_factorial]
    norm_num [Nat.factorial]
  rw [hΓ, show (4 : ℕ) = 2 * 2 by rfl, sqrtpi_pow_even]
  have h1 : Real.sqrt D ≤ 4 := by
    rw [show (4 : ℝ) = Real.sqrt 16 by rw [show (16 : ℝ) = 4 ^ 2 by norm_num,
      Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt hD
  have := pi_sq_gt
  rw [lt_div_iff₀ (by norm_num)]
  nlinarith

end B905.LatticeL.R12

namespace B905.LatticeL.R12

lemma gram_bil {n m : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (U : Matrix (Fin n) (Fin m) ℤ)
    (z z' : Fin m → ℤ) :
    (U *ᵥ z) ⬝ᵥ (G *ᵥ (U *ᵥ z')) = z ⬝ᵥ ((Uᵀ * G * U) *ᵥ z') := by
  rw [← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec z, vecMul_transpose]

/-- One step of the orthogonal-root chain: the complement of a root in an even positive-definite
lattice of determinant `≤ D` is an even positive-definite lattice of determinant `≤ 2D`. -/
theorem root_complement_step {m : ℕ} (H : Matrix (Fin (m + 1)) (Fin (m + 1)) ℤ)
    (hsymm : Hᵀ = H) (hpos : ∀ x : Fin (m + 1) → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x))
    (heven : ∀ i, 2 ∣ H i i) {D : ℤ} (hD : H.det ≤ D)
    (s : Fin (m + 1) → ℤ) (hs : s ⬝ᵥ (H *ᵥ s) = 2) :
    ∃ U : Matrix (Fin (m + 1)) (Fin m) ℤ,
      (∀ z, (U *ᵥ z) ⬝ᵥ (H *ᵥ s) = 0) ∧ (∀ x, x ⬝ᵥ (H *ᵥ s) = 0 → ∃ z, U *ᵥ z = x) ∧
      Function.Injective U.mulVec ∧ (∀ c : Fin m → ℤ, ∃ x, Uᵀ *ᵥ x = c) ∧
      (Uᵀ * H * U)ᵀ = Uᵀ * H * U ∧
      (∀ z : Fin m → ℤ, z ≠ 0 → 0 < z ⬝ᵥ ((Uᵀ * H * U) *ᵥ z)) ∧
      (∀ j, 2 ∣ (Uᵀ * H * U) j j) ∧ (Uᵀ * H * U).det ≤ 2 * D := by
  obtain ⟨U, hUorth, hUspan, hUinj, hUsurj, g, hg, hdet⟩ := root_complement H hsymm s hs
  obtain ⟨h1, h2, h3⟩ := gram_sub H hsymm hpos heven U hUinj
  refine ⟨U, hUorth, hUspan, hUinj, hUsurj, h1, h2, h3, ?_⟩
  have hpos' := det_pos_of_posDef _ h1 h2
  rcases hg with rfl | rfl
  · linarith
  · nlinarith

/-- **Every even lattice of rank 8 and determinant 1 contains five mutually orthogonal roots**
(a sublattice of type `5A₁`). Obtained by iterating Minkowski's theorem on successive orthogonal
complements of determinants `≤ 1, 2, 4, 8, 16`. -/
theorem five_orthogonal_roots (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) :
    ∃ v₀ v₁ v₂ v₃ v₄ : Fin 8 → ℤ,
      v₀ ⬝ᵥ (G *ᵥ v₀) = 2 ∧ v₁ ⬝ᵥ (G *ᵥ v₁) = 2 ∧ v₂ ⬝ᵥ (G *ᵥ v₂) = 2 ∧
      v₃ ⬝ᵥ (G *ᵥ v₃) = 2 ∧ v₄ ⬝ᵥ (G *ᵥ v₄) = 2 ∧
      v₀ ⬝ᵥ (G *ᵥ v₁) = 0 ∧ v₀ ⬝ᵥ (G *ᵥ v₂) = 0 ∧ v₀ ⬝ᵥ (G *ᵥ v₃) = 0 ∧ v₀ ⬝ᵥ (G *ᵥ v₄) = 0 ∧
      v₁ ⬝ᵥ (G *ᵥ v₂) = 0 ∧ v₁ ⬝ᵥ (G *ᵥ v₃) = 0 ∧ v₁ ⬝ᵥ (G *ᵥ v₄) = 0 ∧
      v₂ ⬝ᵥ (G *ᵥ v₃) = 0 ∧ v₂ ⬝ᵥ (G *ᵥ v₄) = 0 ∧ v₃ ⬝ᵥ (G *ᵥ v₄) = 0 := by
  have hGsym : ∀ (k : ℕ) (H : Matrix (Fin k) (Fin k) ℤ), Hᵀ = H →
      ∀ x y : Fin k → ℤ, x ⬝ᵥ (H *ᵥ y) = y ⬝ᵥ (H *ᵥ x) := by
    intro k H hH x y
    rw [dotProduct_mulVec, ← vecMul_transpose, hH, dotProduct_comm]
  -- stage 0
  obtain ⟨r0, hr0⟩ := exists_root_rank_eight G hsymm hpos heven (by rw [hdet]; norm_num)
  obtain ⟨U1, o1, -, -, -, s1H, p1H, e1H, d1H⟩ :=
    root_complement_step (m := 7) G hsymm hpos heven (le_of_eq hdet) r0 hr0
  set H1 := U1ᵀ * G * U1 with hH1
  obtain ⟨r1, hr1⟩ := exists_root_of_vol (by norm_num) H1 s1H p1H e1H
    (vol_seven _ (by exact_mod_cast (show H1.det ≤ 16 by linarith)))
  obtain ⟨U2, o2, -, -, -, s2H, p2H, e2H, d2H⟩ :=
    root_complement_step (m := 6) H1 s1H p1H e1H d1H r1 hr1
  set H2 := U2ᵀ * H1 * U2 with hH2
  obtain ⟨r2, hr2⟩ := exists_root_of_vol (by norm_num) H2 s2H p2H e2H
    (vol_six _ (by exact_mod_cast (show H2.det ≤ 16 by linarith)))
  obtain ⟨U3, o3, -, -, -, s3H, p3H, e3H, d3H⟩ :=
    root_complement_step (m := 5) H2 s2H p2H e2H d2H r2 hr2
  set H3 := U3ᵀ * H2 * U3 with hH3
  obtain ⟨r3, hr3⟩ := exists_root_of_vol (by norm_num) H3 s3H p3H e3H
    (vol_five _ (by exact_mod_cast (show H3.det ≤ 16 by linarith)))
  obtain ⟨U4, o4, -, -, -, s4H, p4H, e4H, d4H⟩ :=
    root_complement_step (m := 4) H3 s3H p3H e3H d3H r3 hr3
  set H4 := U4ᵀ * H3 * U4 with hH4
  obtain ⟨r4, hr4⟩ := exists_root_of_vol (by norm_num) H4 s4H p4H e4H
    (vol_four _ (by exact_mod_cast (show H4.det ≤ 16 by linarith)))
  -- norms
  have n1 : ∀ a b, (U1 *ᵥ a) ⬝ᵥ (G *ᵥ (U1 *ᵥ b)) = a ⬝ᵥ (H1 *ᵥ b) := fun a b => gram_bil G U1 a b
  have n2 : ∀ a b, (U2 *ᵥ a) ⬝ᵥ (H1 *ᵥ (U2 *ᵥ b)) = a ⬝ᵥ (H2 *ᵥ b) := fun a b => gram_bil H1 U2 a b
  have n3 : ∀ a b, (U3 *ᵥ a) ⬝ᵥ (H2 *ᵥ (U3 *ᵥ b)) = a ⬝ᵥ (H3 *ᵥ b) := fun a b => gram_bil H2 U3 a b
  have n4 : ∀ a b, (U4 *ᵥ a) ⬝ᵥ (H3 *ᵥ (U4 *ᵥ b)) = a ⬝ᵥ (H4 *ᵥ b) := fun a b => gram_bil H3 U4 a b
  -- orthogonality to the earlier roots
  have q1 : ∀ a, (U1 *ᵥ a) ⬝ᵥ (G *ᵥ r0) = 0 := o1
  have q2 : ∀ a, (U2 *ᵥ a) ⬝ᵥ (H1 *ᵥ r1) = 0 := o2
  have q3 : ∀ a, (U3 *ᵥ a) ⬝ᵥ (H2 *ᵥ r2) = 0 := o3
  have q4 : ∀ a, (U4 *ᵥ a) ⬝ᵥ (H3 *ᵥ r3) = 0 := o4
  have hsym8 := hGsym 8 G hsymm
  have hsym7 := hGsym 7 H1 s1H
  have hsym6 := hGsym 6 H2 s2H
  have hsym5 := hGsym 5 H3 s3H
  refine ⟨r0, U1 *ᵥ r1, U1 *ᵥ (U2 *ᵥ r2), U1 *ᵥ (U2 *ᵥ (U3 *ᵥ r3)),
    U1 *ᵥ (U2 *ᵥ (U3 *ᵥ (U4 *ᵥ r4))), hr0, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_,
    ?_⟩
  · rw [n1]; exact hr1
  · rw [n1, n2]; exact hr2
  · rw [n1, n2, n3]; exact hr3
  · rw [n1, n2, n3, n4]; exact hr4
  · rw [hsym8]; exact q1 _
  · rw [hsym8]; exact q1 _
  · rw [hsym8]; exact q1 _
  · rw [hsym8]; exact q1 _
  · rw [n1, hsym7]; exact q2 _
  · rw [n1, hsym7]; exact q2 _
  · rw [n1, hsym7]; exact q2 _
  · rw [n1, n2, hsym6]; exact q3 _
  · rw [n1, n2, hsym6]; exact q3 _
  · rw [n1, n2, n3, hsym5]; exact q4 _

end B905.LatticeL.R12
