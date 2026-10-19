import Mathlib

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

open Matrix

namespace B905.LatticeL.R12

/-! ### `LDLᵀ` decomposition over `ℚ` -/

/-- `T` is upper unitriangular. -/
def UnitUpper {n : ℕ} (T : Matrix (Fin n) (Fin n) ℚ) : Prop :=
  (∀ i j, j < i → T i j = 0) ∧ ∀ i, T i i = 1

/-- The quadratic form of `A` at `Fin.cons s y`. -/
lemma quad_cons {n : ℕ} (A : Matrix (Fin (n + 1)) (Fin (n + 1)) ℚ) (s : ℚ) (y : Fin n → ℚ) :
    (Fin.cons s y : Fin (n + 1) → ℚ) ⬝ᵥ (A *ᵥ Fin.cons s y) =
      s * A 0 0 * s + s * (∑ j, A 0 j.succ * y j) + (∑ i, y i * A i.succ 0) * s +
        ∑ i, ∑ j, y i * A i.succ j.succ * y j := by
  simp only [dotProduct, mulVec, Fin.sum_univ_succ, Fin.cons_zero, Fin.cons_succ]
  simp only [Finset.mul_sum, Finset.sum_mul, Finset.sum_add_distrib, mul_add]
  ring_nf

theorem ldl_exists : ∀ (n : ℕ) (A : Matrix (Fin n) (Fin n) ℚ), Aᵀ = A →
    (∀ x : Fin n → ℚ, x ≠ 0 → 0 < x ⬝ᵥ (A *ᵥ x)) →
    ∃ (T : Matrix (Fin n) (Fin n) ℚ) (d : Fin n → ℚ), UnitUpper T ∧ (∀ i, 0 < d i) ∧
      A = Tᵀ * diagonal d * T := by
  intro n
  induction n with
  | zero =>
    intro A _ _
    refine ⟨1, 0, ⟨fun i => i.elim0, fun i => i.elim0⟩, fun i => i.elim0, ?_⟩
    ext i
    exact i.elim0
  | succ n ih =>
    intro A hsymm hpos
    have hsym : ∀ i j, A j i = A i j := fun i j => by
      have := congrFun (congrFun hsymm i) j
      simpa [transpose_apply] using this
    set a := A 0 0 with ha_def
    have ha : 0 < a := by
      have h := hpos (Pi.single 0 1) (by
        intro h0
        have := congrFun h0 0
        simp at this)
      simpa [dotProduct, mulVec, Pi.single_apply] using h
    set w : Fin n → ℚ := fun j => A 0 j.succ with hw
    set S : Matrix (Fin n) (Fin n) ℚ := Matrix.of fun i j => A i.succ j.succ - w i * w j / a
      with hS
    have hSsymm : Sᵀ = S := by
      ext i j
      simp only [transpose_apply, hS, of_apply, hw]
      rw [hsym j.succ i.succ]
      ring
    have hSpos : ∀ y : Fin n → ℚ, y ≠ 0 → 0 < y ⬝ᵥ (S *ᵥ y) := by
      intro y hy
      set s := -(∑ j, w j * y j) / a with hs
      have hx : (Fin.cons s y : Fin (n + 1) → ℚ) ≠ 0 := by
        intro h0
        apply hy
        funext i
        have := congrFun h0 i.succ
        simpa using this
      have h := hpos _ hx
      rw [quad_cons] at h
      have e1 : (∑ i, y i * A i.succ 0) = ∑ j, A 0 j.succ * y j := by
        apply Finset.sum_congr rfl
        intro i _
        rw [hsym 0 i.succ]
        ring
      have e2 : y ⬝ᵥ (S *ᵥ y) = (∑ i, ∑ j, y i * A i.succ j.succ * y j) -
          (∑ j, w j * y j) * (∑ j, w j * y j) / a := by
        simp only [dotProduct, mulVec, hS, of_apply, Finset.mul_sum, Finset.sum_mul,
          Finset.sum_div, ← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro i _
        apply Finset.sum_congr rfl
        intro j _
        ring
      rw [e1] at h
      rw [e2]
      have hw' : (∑ j, A 0 j.succ * y j) = ∑ j, w j * y j := rfl
      rw [hw'] at h
      rw [hs] at h
      have : -(∑ j, w j * y j) / a * a * (-(∑ j, w j * y j) / a) +
          -(∑ j, w j * y j) / a * (∑ j, w j * y j) +
          (∑ j, w j * y j) * (-(∑ j, w j * y j) / a) =
          -((∑ j, w j * y j) * (∑ j, w j * y j) / a) := by
        field_simp
        ring
      linarith
    obtain ⟨T', d', ⟨hT'l, hT'd⟩, hd', hA'⟩ := ih S hSsymm hSpos
    let T : Matrix (Fin (n + 1)) (Fin (n + 1)) ℚ := Matrix.of fun i j =>
      Fin.cases (Fin.cases 1 (fun j' => w j' / a) j) (fun i' => Fin.cases 0 (fun j' => T' i' j') j) i
    let d : Fin (n + 1) → ℚ := Fin.cons a d'
    refine ⟨T, d, ⟨?_, ?_⟩, ?_, ?_⟩
    · intro i j hij
      rcases Fin.eq_zero_or_eq_succ i with rfl | ⟨i', rfl⟩
      · exact absurd hij (Fin.not_lt_zero j)
      · rcases Fin.eq_zero_or_eq_succ j with rfl | ⟨j', rfl⟩
        · simp [T]
        · simp only [T, of_apply, Fin.cases_succ]
          exact hT'l i' j' (by simpa using hij)
    · intro i
      rcases Fin.eq_zero_or_eq_succ i with rfl | ⟨i', rfl⟩
      · simp [T]
      · simp [T, hT'd]
    · intro i
      rcases Fin.eq_zero_or_eq_succ i with rfl | ⟨i', rfl⟩
      · simpa [d] using ha
      · simpa [d] using hd' i'
    · have hS' : ∀ i j, S i j = (T'ᵀ * diagonal d' * T') i j := fun i j => by rw [← hA']
      ext i j
      simp only [mul_apply, transpose_apply, diagonal_apply, mul_ite, mul_zero,
        Finset.sum_ite_eq', Finset.mem_univ, if_true] at hS' ⊢
      rcases Fin.eq_zero_or_eq_succ i with rfl | ⟨i', rfl⟩ <;>
        rcases Fin.eq_zero_or_eq_succ j with rfl | ⟨j', rfl⟩ <;>
        simp only [Fin.sum_univ_succ, T, d, of_apply, Fin.cases_zero, Fin.cases_succ,
          Fin.cons_zero, Fin.cons_succ, zero_mul, mul_zero, Finset.sum_const_zero, add_zero,
          one_mul, mul_one]
      · rfl
      · rw [mul_div_cancel₀ _ ha.ne']
      · rw [div_mul_cancel₀ _ ha.ne', hsym]
      · rw [← hS' i' j']
        simp only [hS, of_apply, hw]
        field_simp
        ring

end B905.LatticeL.R12

namespace B905.LatticeL.R12

/-! ### Rational positivity from integral positivity -/

lemma exists_int_smul (n : ℕ) (x : Fin n → ℚ) :
    ∃ (N : ℕ) (z : Fin n → ℤ), 0 < N ∧ ∀ i, (N : ℚ) * x i = z i := by
  refine ⟨∏ i, (x i).den, fun i => (x i).num * ((∏ j, (x j).den) / (x i).den : ℕ), ?_, ?_⟩
  · exact Finset.prod_pos (fun i _ => (x i).den_pos)
  · intro i
    have hdvd : (x i).den ∣ ∏ j, (x j).den := Finset.dvd_prod_of_mem _ (Finset.mem_univ i)
    rw [Int.cast_mul, Int.cast_natCast, Nat.cast_div hdvd (by exact_mod_cast (x i).den_ne_zero)]
    rw [← Rat.mul_den_eq_num]
    field_simp

lemma ratPos_of_intPos {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (x : Fin n → ℚ) (hx : x ≠ 0) :
    0 < x ⬝ᵥ ((G.map (Int.cast : ℤ → ℚ)) *ᵥ x) := by
  obtain ⟨N, z, hN, hz⟩ := exists_int_smul n x
  have hzx : (fun i => (z i : ℚ)) = (N : ℚ) • x := by
    funext i
    rw [Pi.smul_apply, smul_eq_mul, hz]
  have hz0 : z ≠ 0 := by
    intro h0
    apply hx
    funext i
    have := hz i
    rw [h0, Pi.zero_apply, Int.cast_zero] at this
    have hN' : (N : ℚ) ≠ 0 := by exact_mod_cast hN.ne'
    simpa [hN'] using this
  have h1 := hpos z hz0
  have h2 : ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℚ) =
      (fun i => (z i : ℚ)) ⬝ᵥ ((G.map (Int.cast : ℤ → ℚ)) *ᵥ (fun i => (z i : ℚ))) := by
    simp [dotProduct, mulVec, Matrix.map_apply]
  rw [hzx, mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul] at h2
  have h3 : (0 : ℚ) < ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℚ) := by exact_mod_cast h1
  rw [h2] at h3
  have hN' : (0 : ℚ) < N := by exact_mod_cast hN
  by_contra hle
  push_neg at hle
  have : (N : ℚ) * ((N : ℚ) * (x ⬝ᵥ ((G.map (Int.cast : ℤ → ℚ)) *ᵥ x))) ≤ 0 :=
    mul_nonpos_of_nonneg_of_nonpos hN'.le (mul_nonpos_of_nonneg_of_nonpos hN'.le hle)
  linarith

/-- A positive-definite symmetric integer matrix has positive determinant. -/
theorem det_pos_of_posDef {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) : 0 < G.det := by
  set A : Matrix (Fin n) (Fin n) ℚ := G.map (Int.cast : ℤ → ℚ) with hAdef
  have hAsymm : Aᵀ = A := by
    rw [hAdef, ← Matrix.transpose_map, hsymm]
  obtain ⟨T, d, ⟨hTl, hTd⟩, hd, hA⟩ := ldl_exists n A hAsymm (ratPos_of_intPos G hpos)
  have hdetT : T.det = 1 := by
    rw [Matrix.det_of_upperTriangular (fun i j hij => hTl i j hij)]
    simp [hTd]
  have hdetA : (G.det : ℚ) = ∏ i, d i := by
    have : (G.det : ℚ) = A.det := by
      rw [hAdef]
      exact (Int.castRingHom ℚ).map_det G
    rw [this, hA, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, hdetT, det_diagonal]
    ring
  have : (0 : ℚ) < G.det := by
    rw [hdetA]
    exact Finset.prod_pos (fun i _ => hd i)
  exact_mod_cast this

/-! ### Minkowski's theorem for an integral positive-definite Gram matrix -/

open MeasureTheory

/-- **Minkowski's bound for integral positive-definite forms.** If
`2ⁿ √(det G) < Rⁿ (√π)ⁿ / Γ(n/2 + 1)` (the volume of the ball of radius `R`), then some nonzero
integral vector has `xᵀ G x < R²`. -/
theorem exists_short_vector {n : ℕ} (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (R : ℝ) (hR : 0 < R)
    (hvol : 2 ^ n * Real.sqrt (G.det : ℝ) <
      R ^ n * (Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1)) :
    ∃ x : Fin n → ℤ, x ≠ 0 ∧ ((x ⬝ᵥ (G *ᵥ x) : ℤ) : ℝ) < R ^ 2 := by
  classical
  haveI : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  set A : Matrix (Fin n) (Fin n) ℚ := G.map (Int.cast : ℤ → ℚ) with hAdef
  have hAsymm : Aᵀ = A := by
    rw [hAdef, ← Matrix.transpose_map, hsymm]
  obtain ⟨T, d, ⟨hTl, hTd⟩, hd, hA⟩ := ldl_exists n A hAsymm (ratPos_of_intPos G hpos)
  -- determinants
  have hdetT : T.det = 1 := by
    rw [Matrix.det_of_upperTriangular (fun i j hij => hTl i j hij)]
    simp [hTd]
  have hdetA : (G.det : ℚ) = ∏ i, d i := by
    have : (G.det : ℚ) = A.det := by
      rw [hAdef]
      exact (Int.castRingHom ℚ).map_det G
    rw [this, hA, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, hdetT, det_diagonal]
    ring
  -- real data
  set Tr : Matrix (Fin n) (Fin n) ℝ := T.map (Rat.cast : ℚ → ℝ) with hTr
  set dr : Fin n → ℝ := fun i => (d i : ℝ) with hdr
  have hdr0 : ∀ i, 0 < dr i := fun i => by simp only [hdr]; exact_mod_cast hd i
  set M : Matrix (Fin n) (Fin n) ℝ := diagonal (fun i => Real.sqrt (dr i)) * Tr with hM
  have hGr : G.map (Int.cast : ℤ → ℝ) = Trᵀ * diagonal dr * Tr := by
    have h1 : G.map (Int.cast : ℤ → ℝ) = A.map (Rat.cast : ℚ → ℝ) := by
      ext i j
      simp [hAdef]
    rw [h1, hA]
    ext i j
    simp only [Matrix.map_apply, mul_apply, transpose_apply, diagonal_apply, hTr, hdr,
      mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
    push_cast
    rfl
  have hquad : ∀ x : Fin n → ℝ,
      x ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ x) = ∑ k, ((M *ᵥ x) k) ^ 2 := by
    intro x
    rw [hGr, ← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose, hM,
      ← mulVec_mulVec]
    simp only [dotProduct, mulVec_diagonal]
    apply Finset.sum_congr rfl
    intro k _
    rw [mul_pow, Real.sq_sqrt (hdr0 k).le]
    ring
  -- the determinant of `M`
  have hprod : (∏ i, dr i) = (G.det : ℝ) := by
    have : ((G.det : ℚ) : ℝ) = (G.det : ℝ) := by push_cast; rfl
    rw [← this, hdetA]
    push_cast
    rfl
  have hD : 0 < (G.det : ℝ) := by
    rw [← hprod]
    exact Finset.prod_pos (fun i _ => hdr0 i)
  have hdetTr : Tr.det = 1 := by
    have := (Rat.castHom ℝ).map_det T
    rw [hdetT, map_one] at this
    rw [this, hTr]
    rfl
  have hdetM : M.det = Real.sqrt (G.det : ℝ) := by
    rw [hM, det_mul, det_diagonal, hdetTr, mul_one, ← hprod,
      Real.sqrt_prod _ (fun i _ => (hdr0 i).le)]
  set f : (Fin n → ℝ) →ₗ[ℝ] (Fin n → ℝ) := Matrix.toLin' M with hf
  have hdetf : LinearMap.det f = Real.sqrt (G.det : ℝ) := by
    rw [hf, LinearMap.det_toLin', hdetM]
  have hsqD : 0 < Real.sqrt (G.det : ℝ) := Real.sqrt_pos.2 hD
  set B : Set (Fin n → ℝ) := {y | (∑ i, |y i| ^ (2 : ℝ)) ^ (1 / (2 : ℝ)) < R} with hB
  set s : Set (Fin n → ℝ) := f ⁻¹' B with hs
  have hmem : ∀ x, x ∈ s ↔ ∑ k, ((M *ᵥ x) k) ^ 2 < R ^ 2 := by
    intro x
    simp only [hs, hB, Set.mem_preimage, Set.mem_setOf_eq, hf, Matrix.toLin'_apply]
    have h2 : ∀ k, |(M *ᵥ x) k| ^ (2 : ℝ) = ((M *ᵥ x) k) ^ 2 := fun k => by
      rw [Real.rpow_two, sq_abs]
    simp only [h2]
    rw [← Real.sqrt_eq_rpow, Real.sqrt_lt' hR]
  have hconv : Convex ℝ s := by
    intro x hx y hy a b ha hb hab
    rw [hmem] at hx hy ⊢
    rw [mulVec_add, mulVec_smul, mulVec_smul]
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    have hb' : b = 1 - a := by linarith
    have key : ∀ k, (a * (M *ᵥ x) k + b * (M *ᵥ y) k) ^ 2 ≤
        a * ((M *ᵥ x) k) ^ 2 + b * ((M *ᵥ y) k) ^ 2 := by
      intro k
      have hab0 : 0 ≤ a * b := mul_nonneg ha hb
      have : a * ((M *ᵥ x) k) ^ 2 + b * ((M *ᵥ y) k) ^ 2 -
          (a * (M *ᵥ x) k + b * (M *ᵥ y) k) ^ 2 = a * b * ((M *ᵥ x) k - (M *ᵥ y) k) ^ 2 := by
        rw [hb']
        ring
      nlinarith [sq_nonneg ((M *ᵥ x) k - (M *ᵥ y) k)]
    calc ∑ k, (a * (M *ᵥ x) k + b * (M *ᵥ y) k) ^ 2
        ≤ ∑ k, (a * ((M *ᵥ x) k) ^ 2 + b * ((M *ᵥ y) k) ^ 2) := Finset.sum_le_sum (fun k _ => key k)
      _ = a * ∑ k, ((M *ᵥ x) k) ^ 2 + b * ∑ k, ((M *ᵥ y) k) ^ 2 := by
          rw [Finset.sum_add_distrib, Finset.mul_sum, Finset.mul_sum]
      _ < R ^ 2 := by
          rcases eq_or_lt_of_le ha with h0 | h0
          · rw [← h0] at hab ⊢
            have : b = 1 := by linarith
            rw [this]
            linarith
          · nlinarith
  have hsymm' : ∀ x ∈ s, -x ∈ s := by
    intro x hx
    rw [hmem] at hx ⊢
    simpa [mulVec_neg] using hx
  have hvolB : volume B = ENNReal.ofReal R ^ n *
      ENNReal.ofReal ((2 * Real.Gamma (1 / 2 + 1)) ^ n / Real.Gamma ((n : ℝ) / 2 + 1)) := by
    have := MeasureTheory.volume_sum_rpow_lt (Fin n) (p := 2) (by norm_num) R
    rw [Fintype.card_fin] at this
    exact this
  have hΓ : 2 * Real.Gamma (1 / 2 + 1) = Real.sqrt Real.pi := by
    rw [Real.Gamma_add_one (by norm_num), Real.Gamma_one_half_eq]
    ring
  have hvols : volume s = ENNReal.ofReal |(Real.sqrt (G.det : ℝ))⁻¹| * volume B := by
    rw [hs, Measure.addHaar_preimage_linearMap volume (by rw [hdetf]; exact hsqD.ne'), hdetf]
  have hfund := ZSpan.isAddFundamentalDomain' (Pi.basisFun ℝ (Fin n)) volume
  have hF : volume (ZSpan.fundamentalDomain (Pi.basisFun ℝ (Fin n))) = 1 := by
    rw [ZSpan.volume_fundamentalDomain]
    have : Matrix.of ⇑(Pi.basisFun ℝ (Fin n)) = 1 := by
      ext i j
      simp [Pi.basisFun_apply, one_apply, Pi.single_apply, eq_comm]
    rw [this, det_one]
    simp
  haveI : Countable (Submodule.span ℤ (Set.range (Pi.basisFun ℝ (Fin n)))).toAddSubgroup := by
    change Countable (Submodule.span ℤ (Set.range (Pi.basisFun ℝ (Fin n))))
    infer_instance
  have hGam : 0 < Real.Gamma ((n : ℝ) / 2 + 1) := Real.Gamma_pos_of_pos (by positivity)
  obtain ⟨⟨x, hxL⟩, hx0, hxs⟩ := exists_ne_zero_mem_lattice_of_measure_mul_two_pow_lt_measure
    hfund hsymm' hconv (by
      rw [hF, one_mul, Module.finrank_fin_fun, hvols, hvolB, hΓ]
      have e1 : (2 : ENNReal) ^ n = ENNReal.ofReal (2 ^ n) := by
        rw [ENNReal.ofReal_pow (by norm_num)]
        simp
      rw [e1, ← ENNReal.ofReal_pow hR.le, ← ENNReal.ofReal_mul (by positivity),
        ← ENNReal.ofReal_mul (abs_nonneg _)]
      rw [ENNReal.ofReal_lt_ofReal_iff (by positivity)]
      rw [abs_of_pos (inv_pos.2 hsqD)]
      have h1 : 2 ^ n < R ^ n * Real.sqrt Real.pi ^ n / Real.Gamma ((n : ℝ) / 2 + 1) /
          Real.sqrt (G.det : ℝ) := by
        rw [lt_div_iff₀ hsqD]
        exact hvol
      calc (2 : ℝ) ^ n < _ := h1
        _ = _ := by field_simp)
  have hxL' : x ∈ Submodule.span ℤ (Set.range (Pi.basisFun ℝ (Fin n))) := hxL
  have hrepr := (Module.Basis.mem_span_iff_repr_mem ℤ (Pi.basisFun ℝ (Fin n)) x).1 hxL'
  choose z hz using hrepr
  have hxz : x = fun i => (z i : ℝ) := by
    funext i
    have := hz i
    rw [Pi.basisFun_repr] at this
    rw [← this]
    simp
  refine ⟨z, ?_, ?_⟩
  · intro h0
    apply hx0
    apply Subtype.ext
    simp only [ZeroMemClass.coe_zero]
    rw [hxz, h0]
    funext i
    simp
  · have hxs' : x ∈ s := hxs
    rw [hmem, ← hquad, hxz] at hxs'
    have : (((z ⬝ᵥ (G *ᵥ z)) : ℤ) : ℝ) =
        (fun i => (z i : ℝ)) ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ (fun i => (z i : ℝ))) := by
      simp [dotProduct, mulVec, Matrix.map_apply]
    rw [this]
    exact hxs'

end B905.LatticeL.R12

namespace B905.LatticeL.R12

/-! ### Roots in even lattices of rank 8 -/

/-- `xᵀ G x` is even for a symmetric integer matrix with even diagonal. -/
lemma quad_even {n : ℕ} (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (heven : ∀ i, 2 ∣ G i i) (x : Fin n → ℤ) : 2 ∣ x ⬝ᵥ (G *ᵥ x) := by
  have hsym : ∀ i j, G j i = G i j := fun i j => by
    have := congrFun (congrFun hsymm i) j
    simpa [transpose_apply] using this
  set a : Fin n → Fin n → ℤ := fun i j => x i * G i j * x j with ha
  have hasym : ∀ i j, a j i = a i j := fun i j => by simp only [ha]; rw [hsym]; ring
  have hsplit : x ⬝ᵥ (G *ᵥ x) = ∑ i, ∑ j, ((if j < i then a i j else 0) +
      (if i < j then a i j else 0) + (if i = j then a i j else 0)) := by
    simp only [dotProduct, mulVec, Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro j _
    rcases lt_trichotomy i j with h | h | h
    · simp [h, h.ne, not_lt.2 h.le, ha]; ring
    · subst h; simp [ha]; ring
    · simp [h, h.ne', not_lt.2 h.le, ha]; ring
  have hT : (∑ i, ∑ j, (if i < j then a i j else 0)) = ∑ i, ∑ j, (if j < i then a i j else 0) := by
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro j _
    rw [hasym]
  have key : x ⬝ᵥ (G *ᵥ x) = ∑ i, G i i * x i * x i +
      2 * ∑ i, ∑ j, (if j < i then a i j else 0) := by
    rw [hsplit]
    simp only [Finset.sum_add_distrib]
    rw [hT]
    have : ∀ i, (∑ j, if i = j then a i j else 0) = G i i * x i * x i := fun i => by
      rw [Finset.sum_ite_eq]
      simp only [Finset.mem_univ, if_true, ha]
      ring
    simp only [this]
    ring
  rw [key]
  apply dvd_add _ (dvd_mul_right _ _)
  exact Finset.dvd_sum (fun i _ => by
    obtain ⟨k, hk⟩ := heven i
    exact ⟨k * x i * x i, by rw [hk]; ring⟩)

/-- The Minkowski volume condition in rank `8` with radius `2`: it holds when `det G ≤ 11`. -/
lemma vol_condition_eight (D : ℝ) (hD : D ≤ 11) :
    (2 : ℝ) ^ 8 * Real.sqrt D <
      2 ^ 8 * (Real.sqrt Real.pi) ^ 8 / Real.Gamma (((8 : ℕ) : ℝ) / 2 + 1) := by
  have hΓ : Real.Gamma (((8 : ℕ) : ℝ) / 2 + 1) = 24 := by
    rw [show ((8 : ℕ) : ℝ) / 2 + 1 = ((4 : ℕ) : ℝ) + 1 by norm_num, Real.Gamma_nat_eq_factorial]
    norm_num [Nat.factorial]
  have hpi : (Real.sqrt Real.pi) ^ 8 = Real.pi ^ 4 := by
    rw [show (8 : ℕ) = 2 * 4 by rfl, pow_mul, Real.sq_sqrt Real.pi_pos.le]
  rw [hΓ, hpi]
  have h3 := Real.pi_gt_three
  have hpi4 : (81 : ℝ) < Real.pi ^ 4 := by
    have : (3 : ℝ) ^ 4 < Real.pi ^ 4 := by
      apply pow_lt_pow_left₀ h3 (by norm_num) (by norm_num)
    norm_num at this
    linarith
  have hs : Real.sqrt D ≤ Real.sqrt 11 := Real.sqrt_le_sqrt hD
  have h11 : Real.sqrt 11 < 81 / 24 := by
    rw [Real.sqrt_lt' (by norm_num)]
    norm_num
  have hsD : 0 ≤ Real.sqrt D := Real.sqrt_nonneg D
  rw [lt_div_iff₀ (by norm_num)]
  nlinarith

/-- **Every positive-definite even lattice of rank 8 and determinant at most 11 has a root**
(a vector of norm 2). In particular every even unimodular lattice of rank 8 has a root. -/
theorem exists_root_rank_eight (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det ≤ 11) : ∃ x : Fin 8 → ℤ, x ⬝ᵥ (G *ᵥ x) = 2 := by
  obtain ⟨x, hx0, hx⟩ := exists_short_vector (by norm_num) G hsymm hpos 2 (by norm_num)
    (vol_condition_eight _ (by exact_mod_cast hdet))
  refine ⟨x, ?_⟩
  have h1 := hpos x hx0
  have h2 := quad_even G hsymm heven x
  have h3 : x ⬝ᵥ (G *ᵥ x) < 4 := by
    have : ((x ⬝ᵥ (G *ᵥ x) : ℤ) : ℝ) < 4 := by norm_num at hx ⊢; exact hx
    exact_mod_cast this
  obtain ⟨k, hk⟩ := h2
  omega

/-- **Every root of an even lattice of rank 8 and determinant at most 2 is orthogonal to another
root.** (Minkowski applied to `xᵀ G x + 2 (xᵀ G v)²`, of determinant `5 det G`.) -/
theorem exists_orth_root_rank_eight (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det ≤ 2) (v : Fin 8 → ℤ) (hv : v ⬝ᵥ (G *ᵥ v) = 2) :
    ∃ w : Fin 8 → ℤ, w ⬝ᵥ (G *ᵥ w) = 2 ∧ w ⬝ᵥ (G *ᵥ v) = 0 := by
  have hsym : ∀ i j, G j i = G i j := fun i j => by
    have := congrFun (congrFun hsymm i) j
    simpa [transpose_apply] using this
  set u : Fin 8 → ℤ := G *ᵥ v with hu
  set G' : Matrix (Fin 8) (Fin 8) ℤ := Matrix.of fun i j => G i j + 2 * u i * u j with hG'
  have hquad : ∀ x, x ⬝ᵥ (G' *ᵥ x) = x ⬝ᵥ (G *ᵥ x) + 2 * (x ⬝ᵥ u) ^ 2 := by
    intro x
    have : G' *ᵥ x = G *ᵥ x + (2 * (u ⬝ᵥ x)) • u := by
      funext i
      simp only [hG', mulVec, dotProduct, of_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul,
        add_mul, Finset.sum_add_distrib]
      congr 1
      rw [Finset.mul_sum, Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro j _
      ring
    rw [this, dotProduct_add, dotProduct_smul, smul_eq_mul, dotProduct_comm u x]
    ring
  have hG'symm : G'ᵀ = G' := by
    ext i j
    simp only [hG', transpose_apply, of_apply]
    rw [hsym]
    ring
  have hG'pos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G' *ᵥ x) := by
    intro x hx
    rw [hquad]
    have := hpos x hx
    positivity
  have hG'even : ∀ i, 2 ∣ G' i i := by
    intro i
    simp only [hG', of_apply]
    exact dvd_add (heven i) ⟨u i * u i, by ring⟩
  have hdet' : G'.det = 5 * G.det := by
    let A : Matrix (Fin 8) (Fin 1) ℤ := Matrix.of fun i _ => v i
    let B : Matrix (Fin 1) (Fin 8) ℤ := Matrix.of fun _ j => 2 * u j
    have hfac : G' = G * (1 + A * B) := by
      ext i j
      simp only [hG', of_apply, Matrix.mul_add, Matrix.mul_one, Matrix.add_apply]
      congr 1
      simp only [mul_apply, A, B, of_apply, Fin.sum_univ_one, hu, mulVec, dotProduct]
      generalize (∑ x, G j x * v x) = Sj
      rw [Finset.mul_sum, Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro k _
      ring
    rw [hfac, det_mul, det_one_add_mul_comm]
    have h1 : (1 + B * A).det = 5 := by
      rw [Matrix.det_unique]
      simp only [Matrix.add_apply, one_apply_eq, mul_apply, A, B, of_apply]
      have : ∑ k, 2 * u k * v k = 2 * (v ⬝ᵥ (G *ᵥ v)) := by
        rw [dotProduct, Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro k _
        rw [hu]
        ring
      rw [this, hv]
      norm_num
    rw [h1]
    ring
  obtain ⟨w, hw⟩ := exists_root_rank_eight G' hG'symm hG'pos hG'even (by rw [hdet']; omega)
  rw [hquad] at hw
  have hw0 : w ≠ 0 := by
    intro h0
    rw [h0] at hw
    simp at hw
  have h1 := hpos w hw0
  obtain ⟨k, hk⟩ := quad_even G hsymm heven w
  have hsq : 0 ≤ (w ⬝ᵥ u) ^ 2 := sq_nonneg _
  have hge : 2 ≤ w ⬝ᵥ (G *ᵥ w) := by omega
  have hq : w ⬝ᵥ (G *ᵥ w) = 2 := by linarith
  refine ⟨w, hq, ?_⟩
  have : (w ⬝ᵥ u) ^ 2 = 0 := by linarith
  exact pow_eq_zero_iff (n := 2) (by norm_num) |>.1 this

end B905.LatticeL.R12
