import B905L_R12_Complement

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 12: an orthogonal frame of roots in every even unimodular lattice of rank 8

* `two_elementary_det_le`: the orthogonal complement of a set of mutually orthogonal roots in a
  unimodular lattice is `2`-elementary (`2 N* ⊆ N`), so its determinant divides `2^rank`.
* `frame_step`, `exists_root_frame`: iterating Minkowski's theorem on these complements (with
  the determinant bounds `2^k` and `2^(8-k)`), every positive-definite even unimodular lattice of
  rank 8 contains 8 mutually orthogonal roots.
* `exists_frame_matrix`: equivalently, there is an integral matrix `V` with `Vᵀ G V = 2·I`.
-/

open Matrix

namespace B905.LatticeL.R12

lemma sum_smul_dotProduct {n : ℕ} (S : Finset (Fin n → ℤ)) (a : (Fin n → ℤ) → ℤ)
    (v : Fin n → ℤ) : (∑ s ∈ S, a s • s) ⬝ᵥ v = ∑ s ∈ S, a s * (s ⬝ᵥ v) := by
  classical
  induction S using Finset.induction_on with
  | empty => simp
  | insert t S ht ih =>
    rw [Finset.sum_insert ht, Finset.sum_insert ht, add_dotProduct, smul_dotProduct, ih,
      smul_eq_mul]

lemma sym_dot {k : ℕ} (H : Matrix (Fin k) (Fin k) ℤ) (hH : Hᵀ = H) (x y : Fin k → ℤ) :
    x ⬝ᵥ (H *ᵥ y) = y ⬝ᵥ (H *ᵥ x) := by
  rw [dotProduct_mulVec, ← vecMul_transpose, hH, dotProduct_comm]

/-- **The complement of an orthogonal set of roots in a unimodular lattice is 2-elementary.**
If the columns of `W` form a basis of the orthogonal complement of a set `S` of mutually orthogonal
roots in a unimodular `G`, and `Wᵀ` is surjective (the complement is primitive), then
`det (Wᵀ G W)` divides `2^n`, hence is at most `2^n`. -/
theorem two_elementary_det_le (G : Matrix (Fin 8) (Fin 8) ℤ) (hdet : G.det = 1) (S : Finset (Fin 8 → ℤ))
    (hroots : ∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2)
    (horth : ∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0)
    {n : ℕ} (W : Matrix (Fin 8) (Fin n) ℤ)
    (hperp : ∀ z, ∀ s ∈ S, (W *ᵥ z) ⬝ᵥ (G *ᵥ s) = 0)
    (hspan : ∀ x, (∀ s ∈ S, x ⬝ᵥ (G *ᵥ s) = 0) → ∃ z, W *ᵥ z = x)
    (hsurj : ∀ c : Fin n → ℤ, ∃ x, Wᵀ *ᵥ x = c) : (Wᵀ * G * W).det ≤ 2 ^ n := by
  classical
  set H := Wᵀ * G * W with hH
  have hWGs : ∀ s ∈ S, Wᵀ *ᵥ (G *ᵥ s) = 0 := by
    intro s hs
    funext j
    have := hperp (Pi.single j 1) s hs
    simpa [mulVec, dotProduct, transpose_apply, Pi.single_apply] using this
  have hsolve : ∀ c : Fin n → ℤ, ∃ z, H *ᵥ z = (2 : ℤ) • c := by
    intro c
    obtain ⟨w, hw⟩ := hsurj c
    set x := G.adjugate *ᵥ w with hx
    have hGx : G *ᵥ x = w := by
      rw [hx, mulVec_mulVec, mul_adjugate, hdet, one_smul, one_mulVec]
    set y := (2 : ℤ) • x - ∑ s ∈ S, (x ⬝ᵥ (G *ᵥ s)) • s with hy
    have hyperp : ∀ t ∈ S, y ⬝ᵥ (G *ᵥ t) = 0 := by
      intro t ht
      rw [hy, sub_dotProduct, smul_dotProduct, sum_smul_dotProduct,
        Finset.sum_eq_single t (fun s hs hst => by rw [horth s hs t ht hst, mul_zero])
          (fun h => absurd ht h), hroots t ht, smul_eq_mul]
      ring
    obtain ⟨z, hz⟩ := hspan y hyperp
    refine ⟨z, ?_⟩
    have hGy : G *ᵥ y = (2 : ℤ) • w - ∑ s ∈ S, (x ⬝ᵥ (G *ᵥ s)) • (G *ᵥ s) := by
      rw [hy, mulVec_sub, mulVec_smul, hGx, mulVec_sum]
      simp only [mulVec_smul]
    rw [hH, ← mulVec_mulVec, ← mulVec_mulVec, hz, hGy, mulVec_sub, mulVec_smul, hw, mulVec_sum]
    rw [Finset.sum_eq_zero (fun s hs => by rw [mulVec_smul, hWGs s hs, smul_zero]), sub_zero]
  choose f hf using hsolve
  let A : Matrix (Fin n) (Fin n) ℤ := Matrix.of fun i j => f (Pi.single j 1) i
  have hHA : H * A = (2 : ℤ) • (1 : Matrix (Fin n) (Fin n) ℤ) := by
    ext i j
    have := congrFun (hf (Pi.single j 1)) i
    simp only [mulVec, dotProduct, Pi.smul_apply] at this
    simp [mul_apply, A, this, one_apply, Pi.single_apply]
  have hd := congrArg Matrix.det hHA
  rw [det_mul, det_smul, det_one, mul_one, Fintype.card_fin] at hd
  have hdvd : H.det ∣ 2 ^ n := ⟨A.det, hd.symm⟩
  exact Int.le_of_dvd (by positivity) hdvd

/-! ### The volume conditions in all ranks `1 ≤ m ≤ 8` -/

lemma sqrt_le_four {D : ℝ} (hD : D ≤ 16) : Real.sqrt D ≤ 4 := by
  rw [show (4 : ℝ) = Real.sqrt 16 by rw [show (16 : ℝ) = 4 ^ 2 by norm_num,
    Real.sqrt_sq (by norm_num)]]
  exact Real.sqrt_le_sqrt hD

lemma vol_three (D : ℝ) (hD : D ≤ 16) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 3 / Real.Gamma (((3 : ℕ) : ℝ) / 2 + 1) := by
  have hs := Real.sqrt_pos.2 Real.pi_pos
  have hΓ : Real.Gamma (((3 : ℕ) : ℝ) / 2 + 1) = 3 / 4 * Real.sqrt Real.pi := by
    rw [show ((3 : ℕ) : ℝ) / 2 + 1 = 3 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      show (3 : ℝ) / 2 = 1 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      Real.Gamma_one_half_eq]
    ring
  have hval : (Real.sqrt Real.pi) ^ 3 / Real.Gamma (((3 : ℕ) : ℝ) / 2 + 1) = 4 / 3 * Real.pi := by
    rw [hΓ]
    have h3 : (Real.sqrt Real.pi) ^ 3 = Real.pi * Real.sqrt Real.pi := by
      rw [show (Real.sqrt Real.pi) ^ 3 = (Real.sqrt Real.pi) ^ 2 * Real.sqrt Real.pi by ring,
        Real.sq_sqrt Real.pi_pos.le]
    rw [h3, div_eq_iff (by positivity)]
    ring
  rw [hval]
  have h1 := sqrt_le_four hD
  have := Real.pi_gt_three
  nlinarith

lemma vol_two (D : ℝ) (hD : D ≤ 9) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 2 / Real.Gamma (((2 : ℕ) : ℝ) / 2 + 1) := by
  have hΓ : Real.Gamma (((2 : ℕ) : ℝ) / 2 + 1) = 1 := by
    rw [show ((2 : ℕ) : ℝ) / 2 + 1 = ((1 : ℕ) : ℝ) + 1 by norm_num, Real.Gamma_nat_eq_factorial]
    norm_num
  rw [hΓ, div_one, Real.sq_sqrt Real.pi_pos.le]
  have h1 : Real.sqrt D ≤ 3 := by
    rw [show (3 : ℝ) = Real.sqrt 9 by rw [show (9 : ℝ) = 3 ^ 2 by norm_num,
      Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt hD
  have := Real.pi_gt_three
  linarith

lemma vol_one (D : ℝ) (hD : D ≤ 3) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 1 / Real.Gamma (((1 : ℕ) : ℝ) / 2 + 1) := by
  have hs := Real.sqrt_pos.2 Real.pi_pos
  have hΓ : Real.Gamma (((1 : ℕ) : ℝ) / 2 + 1) = 1 / 2 * Real.sqrt Real.pi := by
    rw [show ((1 : ℕ) : ℝ) / 2 + 1 = 1 / 2 + 1 by norm_num, Real.Gamma_add_one (by norm_num),
      Real.Gamma_one_half_eq]
  rw [hΓ, pow_one, show Real.sqrt Real.pi / (1 / 2 * Real.sqrt Real.pi) = 2 by field_simp]
  rw [Real.sqrt_lt' (by norm_num)]
  linarith

lemma vol_eight (D : ℝ) (hD : D ≤ 11) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ 8 / Real.Gamma (((8 : ℕ) : ℝ) / 2 + 1) := by
  have h := vol_condition_eight D hD
  rw [mul_div_assoc] at h
  exact lt_of_mul_lt_mul_left h (by norm_num)

/-- The volume condition holds in every rank `1 ≤ m ≤ 8` for determinants at most
`min (2^m) (2^(8-m))`. -/
lemma vol_all (m : ℕ) (hm1 : 1 ≤ m) (hm8 : m ≤ 8) (D : ℝ) (h1 : D ≤ 2 ^ m)
    (h2 : D ≤ 2 ^ (8 - m)) :
    Real.sqrt D < (Real.sqrt Real.pi) ^ m / Real.Gamma ((m : ℝ) / 2 + 1) := by
  interval_cases m
  · exact vol_one D (by norm_num at h1; linarith)
  · exact vol_two D (by norm_num at h1; linarith)
  · exact vol_three D (by norm_num at h1; linarith)
  · exact vol_four D (by norm_num at h1; linarith)
  · exact vol_five D (by norm_num at h2; linarith)
  · exact vol_six D (by norm_num at h2; linarith)
  · exact vol_seven D (by norm_num at h2; linarith)
  · exact vol_eight D (by norm_num at h2; linarith)

/-! ### The frame iteration -/

/-- The state after `8 - n` steps: a set `S` of `8 - n` mutually orthogonal roots, and a matrix
`W` whose columns are a `ℤ`-basis of their (primitive) orthogonal complement, of determinant
at most `2^|S|`. -/
def FrameState (G : Matrix (Fin 8) (Fin 8) ℤ) (n : ℕ) : Prop :=
  ∃ (S : Finset (Fin 8 → ℤ)) (W : Matrix (Fin 8) (Fin n) ℤ),
    S.card + n = 8 ∧ (∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2) ∧
    (∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) ∧
    (∀ z, ∀ s ∈ S, (W *ᵥ z) ⬝ᵥ (G *ᵥ s) = 0) ∧
    (∀ x, (∀ s ∈ S, x ⬝ᵥ (G *ᵥ s) = 0) → ∃ z, W *ᵥ z = x) ∧
    Function.Injective W.mulVec ∧ (∀ c : Fin n → ℤ, ∃ x, Wᵀ *ᵥ x = c) ∧
    (Wᵀ * G * W).det ≤ 2 ^ S.card

theorem frameState_eight (G : Matrix (Fin 8) (Fin 8) ℤ) (hdet : G.det = 1) :
    FrameState G 8 := by
  refine ⟨∅, 1, by simp, by simp, by simp, by simp, fun x _ => ⟨x, one_mulVec x⟩,
    fun x y h => by simpa using h, fun c => ⟨c, by simp⟩, ?_⟩
  simp [hdet]

theorem frame_step (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) (n : ℕ) (h : FrameState G (n + 1)) : FrameState G n := by
  classical
  obtain ⟨S, W, hcard, hroots, horth, hperp, hspan, hinj, hsurj, hdetle⟩ := h
  obtain ⟨hHs, hHp, hHe⟩ := gram_sub G hsymm hpos heven W hinj
  set H := Wᵀ * G * W with hH
  have hdet2 := two_elementary_det_le G hdet S hroots horth W hperp hspan hsurj
  -- a root of the complement
  obtain ⟨r, hr⟩ := exists_root_of_vol (Nat.succ_pos n) H hHs hHp hHe
    (vol_all (n + 1) (by omega) (by omega) _
      (by exact_mod_cast hdet2)
      (by
        have : S.card = 8 - (n + 1) := by omega
        rw [← this]
        exact_mod_cast hdetle))
  obtain ⟨U, hUorth, hUspan, hUinj, hUsurj, -, -, -, hUdet⟩ :=
    root_complement_step H hHs hHp hHe hdetle r hr
  have hWr : (W *ᵥ r) ⬝ᵥ (G *ᵥ (W *ᵥ r)) = 2 := by rw [gram_bil]; exact hr
  have hnot : W *ᵥ r ∉ S := by
    intro hmem
    have := hperp r (W *ᵥ r) hmem
    rw [hWr] at this
    norm_num at this
  refine ⟨insert (W *ᵥ r) S, W * U, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [Finset.card_insert_of_notMem hnot]
    omega
  · intro s hs
    rcases Finset.mem_insert.1 hs with rfl | hs
    · exact hWr
    · exact hroots s hs
  · intro s hs t ht hst
    rcases Finset.mem_insert.1 hs with rfl | hs <;> rcases Finset.mem_insert.1 ht with rfl | ht
    · exact absurd rfl hst
    · exact hperp r t ht
    · rw [sym_dot G hsymm]
      exact hperp r s hs
    · exact horth s hs t ht hst
  · intro z s hs
    rw [← mulVec_mulVec]
    rcases Finset.mem_insert.1 hs with rfl | hs
    · rw [gram_bil]
      exact hUorth z
    · exact hperp _ s hs
  · intro x hx
    obtain ⟨a, ha⟩ := hspan x (fun s hs => hx s (Finset.mem_insert_of_mem hs))
    have h0 := hx (W *ᵥ r) (Finset.mem_insert_self _ _)
    rw [← ha, gram_bil] at h0
    obtain ⟨z, hz⟩ := hUspan a h0
    exact ⟨z, by rw [← mulVec_mulVec, hz, ha]⟩
  · intro z z' hzz
    rw [← mulVec_mulVec, ← mulVec_mulVec] at hzz
    exact hUinj (hinj hzz)
  · intro c
    obtain ⟨a, ha⟩ := hUsurj c
    obtain ⟨x, hx⟩ := hsurj a
    exact ⟨x, by rw [transpose_mul, ← mulVec_mulVec, hx, ha]⟩
  · have e : (W * U)ᵀ * G * (W * U) = Uᵀ * H * U := by
      rw [hH, transpose_mul]
      simp only [Matrix.mul_assoc]
    rw [e, Finset.card_insert_of_notMem hnot, pow_succ]
    linarith

/-- **Every positive-definite even unimodular lattice of rank 8 contains 8 mutually orthogonal
roots** (an orthogonal frame, i.e. a sublattice of type `8A₁ = √2 ℤ⁸`). -/
theorem exists_root_frame (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) :
    ∃ S : Finset (Fin 8 → ℤ), S.card = 8 ∧ (∀ s ∈ S, s ⬝ᵥ (G *ᵥ s) = 2) ∧
      (∀ s ∈ S, ∀ t ∈ S, s ≠ t → s ⬝ᵥ (G *ᵥ t) = 0) := by
  have key : ∀ k, k ≤ 8 → FrameState G (8 - k) := by
    intro k
    induction k with
    | zero => intro _; exact frameState_eight G hdet
    | succ k ih =>
      intro hk
      have h := ih (by omega)
      rw [show 8 - k = (8 - (k + 1)) + 1 by omega] at h
      exact frame_step G hsymm hpos heven hdet _ h
  obtain ⟨S, W, hcard, hroots, horth, -⟩ := key 8 le_rfl
  exact ⟨S, by simpa using hcard, hroots, horth⟩

/-- **Frame form.** Every positive-definite even unimodular Gram matrix `G` of rank 8 has an
integral matrix `V` (columns: 8 mutually orthogonal roots) with `Vᵀ G V = 2·I`; moreover
`V Vᵀ G = 2·I`, i.e. `2x = ∑ᵢ (fᵢ·x) fᵢ` for every lattice vector `x`. So the lattice lies between
the frame `F = Vℤ⁸ ≅ √2 ℤ⁸` and `½ F`: it is obtained from `F` by Construction A. -/
theorem exists_frame_matrix (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) :
    ∃ V : Matrix (Fin 8) (Fin 8) ℤ, Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) ∧
      V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
  classical
  obtain ⟨S, hcard, hroots, horth⟩ := exists_root_frame G hsymm hpos heven hdet
  let e : Fin 8 ≃ S := (S.equivFinOfCardEq hcard).symm
  let V : Matrix (Fin 8) (Fin 8) ℤ := Matrix.of fun i j => (e j : Fin 8 → ℤ) i
  have hcol : ∀ j k, ((Vᵀ * G * V) j k) = (e j : Fin 8 → ℤ) ⬝ᵥ (G *ᵥ (e k : Fin 8 → ℤ)) := by
    intro j k
    simp only [mul_apply, transpose_apply, V, of_apply, dotProduct, mulVec, Finset.mul_sum,
      Finset.sum_mul]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro a _
    apply Finset.sum_congr rfl
    intro b _
    ring
  have h1 : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
    ext j k
    rw [hcol, Matrix.smul_apply, one_apply, smul_eq_mul]
    by_cases hjk : j = k
    · subst hjk
      rw [if_pos rfl, hroots _ (e j).2]
      norm_num
    · rw [if_neg hjk, mul_zero]
      apply horth _ (e j).2 _ (e k).2
      intro h
      exact hjk (e.injective (Subtype.ext h))
  refine ⟨V, h1, ?_⟩
  -- pass to `ℚ`, where `(½ Vᵀ G) V = 1` forces `V (½ Vᵀ G) = 1`
  let φ : Matrix (Fin 8) (Fin 8) ℤ →+* Matrix (Fin 8) (Fin 8) ℚ := (Int.castRingHom ℚ).mapMatrix
  have h1q : φ (Vᵀ * G) * φ V = (2 : ℚ) • (1 : Matrix (Fin 8) (Fin 8) ℚ) := by
    rw [← map_mul, h1]
    ext i j
    simp only [φ, RingHom.mapMatrix_apply, map_apply, Matrix.smul_apply, one_apply, smul_eq_mul,
      Int.coe_castRingHom]
    split_ifs <;> simp
  have hq : ((1 / 2 : ℚ) • φ (Vᵀ * G)) * φ V = 1 := by
    rw [Matrix.smul_mul, h1q, smul_smul]
    norm_num
  have hq' : φ V * ((1 / 2 : ℚ) • φ (Vᵀ * G)) = 1 := mul_eq_one_comm.mp hq
  rw [Matrix.mul_smul, ← map_mul] at hq'
  have h2 : φ (V * (Vᵀ * G)) = (2 : ℚ) • (1 : Matrix (Fin 8) (Fin 8) ℚ) := by
    have := congrArg (fun M => (2 : ℚ) • M) hq'
    try simp only at this
    rw [smul_smul, show (2 : ℚ) * (1 / 2) = 1 by norm_num, one_smul] at this
    exact this
  ext i j
  have h3 := congrFun (congrFun h2 i) j
  simp only [φ, RingHom.mapMatrix_apply, map_apply, Int.coe_castRingHom, Matrix.smul_apply,
    one_apply, smul_eq_mul] at h3
  rw [Matrix.mul_assoc, Matrix.smul_apply, one_apply, smul_eq_mul]
  split_ifs at h3 ⊢ <;> exact_mod_cast h3

end B905.LatticeL.R12
