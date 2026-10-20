import B905L_R12_Minkowski


/-!
# Round 34 (part 1): Blichfeldt's bound for integral positive-definite forms

For a positive-definite integral Gram matrix `G` of rank `n` whose nonzero integral vectors all
have norm `≥ μ`, Blichfeldt's argument gives

  `(√π)ⁿ · (μ/2)^(n/2) ≤ Γ(n/2 + 2) · √(det G)`        (`blichfeldt`).

Proof: the function `f(x) = (μ/2 − xᵀGx)₊` satisfies `∑_{z ∈ ℤⁿ} f(x + z) ≤ μ/2` for every `x`
(`finite_sum_bound`, an elementary identity for the sum of the squared distances of points that
are pairwise at squared distance `≥ μ`); integrating over the fundamental domain `[0,1)ⁿ`
gives `∫ f ≤ μ/2`, and the layer-cake formula computes `∫ f` exactly.

This improves Minkowski's bound by the factor needed in rank `16`.
-/

open Matrix MeasureTheory

namespace B905.LatticeL.R34

variable {n : ℕ}

/-- The real quadratic form of an integral Gram matrix. -/
noncomputable def qR (G : Matrix (Fin n) (Fin n) ℤ) (x : Fin n → ℝ) : ℝ :=
  x ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ x)

/-- **Euclidean model.** A positive-definite integral `G` is `Mᵀ M` for a real `M` with
`det M = √(det G)`. -/
theorem exists_euclid (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) :
    ∃ M : Matrix (Fin n) (Fin n) ℝ, M.det = Real.sqrt (G.det : ℝ) ∧ 0 < (G.det : ℝ) ∧
      ∀ x, qR G x = ∑ k, ((M *ᵥ x) k) ^ 2 := by
  classical
  set A : Matrix (Fin n) (Fin n) ℚ := G.map (Int.cast : ℤ → ℚ) with hAdef
  have hAsymm : Aᵀ = A := by
    rw [hAdef, ← Matrix.transpose_map, hsymm]
  obtain ⟨T, d, ⟨hTl, hTd⟩, hd, hA⟩ := R12.ldl_exists n A hAsymm (R12.ratPos_of_intPos G hpos)
  have hdetT : T.det = 1 := by
    rw [Matrix.det_of_upperTriangular (fun i j hij => hTl i j hij)]
    simp [hTd]
  have hdetA : (G.det : ℚ) = ∏ i, d i := by
    have : (G.det : ℚ) = A.det := by
      rw [hAdef]
      exact (Int.castRingHom ℚ).map_det G
    rw [this, hA, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, hdetT, det_diagonal]
    ring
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
  have hquad : ∀ x : Fin n → ℝ, qR G x = ∑ k, ((M *ᵥ x) k) ^ 2 := by
    intro x
    unfold qR
    rw [hGr, ← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose, hM,
      ← mulVec_mulVec]
    simp only [dotProduct, mulVec_diagonal]
    apply Finset.sum_congr rfl
    intro k _
    rw [mul_pow, Real.sq_sqrt (hdr0 k).le]
    ring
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
  refine ⟨M, ?_, hD, hquad⟩
  rw [hM, det_mul, det_diagonal, hdetTr, mul_one, ← hprod,
    Real.sqrt_prod _ (fun i _ => (hdr0 i).le)]

/-! ### The pointwise bound -/

/-- Expansion of the squared distance. -/
lemma qR_sub (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G) (a b : Fin n → ℝ) :
    qR G (a - b) = qR G a + qR G b - 2 * (a ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ b)) := by
  have hs : ∀ u v : Fin n → ℝ, u ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ v) =
      v ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ u) := by
    intro u v
    rw [dotProduct_mulVec, ← vecMul_transpose, ← Matrix.transpose_map, hsymm, dotProduct_comm]
  unfold qR
  rw [mulVec_sub, dotProduct_sub, sub_dotProduct, sub_dotProduct, hs b a]
  ring

/-- **Blichfeldt's pointwise inequality.** If the points `x + g` (`g ∈ T`) are pairwise at
squared distance `≥ μ` for a positive semidefinite form, then
`∑_{g ∈ T} max(0, μ/2 − Q(x + g)) ≤ μ/2`. -/
theorem finite_sum_bound (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpsd : ∀ x, 0 ≤ qR G x) (μ : ℝ) (hμ : 0 ≤ μ) (T : Finset (Fin n → ℝ))
    (hT : ∀ g ∈ T, ∀ h ∈ T, g ≠ h → μ ≤ qR G (g - h)) (x : Fin n → ℝ) :
    ∑ g ∈ T, max 0 (μ / 2 - qR G (x + g)) ≤ μ / 2 := by
  classical
  set B : (Fin n → ℝ) → (Fin n → ℝ) → ℝ :=
    fun u v => u ⬝ᵥ ((G.map (Int.cast : ℤ → ℝ)) *ᵥ v) with hB
  set T' := T.filter (fun g => qR G (x + g) < μ / 2) with hT'
  have hsplit : ∑ g ∈ T, max 0 (μ / 2 - qR G (x + g)) = ∑ g ∈ T', (μ / 2 - qR G (x + g)) := by
    rw [hT', Finset.sum_filter]
    apply Finset.sum_congr rfl
    intro g _
    split_ifs with h
    · exact max_eq_right (by linarith)
    · exact max_eq_left (by linarith)
  rw [hsplit]
  set N := T'.card with hN
  rcases Nat.eq_zero_or_pos N with h0 | hNpos
  · rw [Finset.card_eq_zero.1 h0]
    simp
    linarith
  -- the identity for the sum of squared distances
  set p : (Fin n → ℝ) → (Fin n → ℝ) := fun g => x + g with hp
  have hpd : ∀ g h, p g - p h = g - h := fun g h => by simp [hp]
  have hid : ∑ g ∈ T', ∑ h ∈ T', qR G (p g - p h) =
      2 * N * ∑ g ∈ T', qR G (p g) - 2 * qR G (∑ g ∈ T', p g) := by
    have e1 : ∀ g h, qR G (p g - p h) = qR G (p g) + qR G (p h) - 2 * B (p g) (p h) :=
      fun g h => qR_sub G hsymm _ _
    simp only [e1, Finset.sum_sub_distrib, Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul,
      ← Finset.mul_sum]
    have e2 : qR G (∑ g ∈ T', p g) = ∑ g ∈ T', ∑ h ∈ T', B (p g) (p h) := by
      unfold qR
      rw [hB, sum_dotProduct]
      apply Finset.sum_congr rfl
      intro g _
      rw [mulVec_sum, dotProduct_sum]
    rw [e2]
    ring
  have hlow : (N : ℝ) * (N - 1) * μ ≤ ∑ g ∈ T', ∑ h ∈ T', qR G (p g - p h) := by
    have : ∀ g ∈ T', ((N : ℝ) - 1) * μ ≤ ∑ h ∈ T', qR G (p g - p h) := by
      intro g hg
      rw [← Finset.add_sum_erase _ _ hg, hpd, sub_self]
      have hz : qR G 0 = 0 := by simp [qR]
      rw [hz, zero_add]
      have hc : ((T'.erase g).card : ℝ) = N - 1 := by
        rw [Finset.card_erase_of_mem hg]
        push_cast [Nat.cast_sub (Nat.one_le_iff_ne_zero.2 (Finset.card_ne_zero_of_mem hg))]
        rfl
      calc ((N : ℝ) - 1) * μ = ∑ h ∈ T'.erase g, μ := by
            rw [Finset.sum_const, nsmul_eq_mul, hc]
        _ ≤ ∑ h ∈ T'.erase g, qR G (p g - p h) := by
            apply Finset.sum_le_sum
            intro h hh
            rw [hpd]
            exact hT g (Finset.mem_of_mem_filter g hg) h
              (Finset.mem_of_mem_filter h (Finset.mem_of_mem_erase hh))
              (Finset.ne_of_mem_erase hh).symm
    calc (N : ℝ) * (N - 1) * μ = ∑ g ∈ T', ((N : ℝ) - 1) * μ := by
          rw [Finset.sum_const, nsmul_eq_mul]; ring
      _ ≤ _ := Finset.sum_le_sum this
  have hQs := hpsd (∑ g ∈ T', p g)
  have hNr : (0 : ℝ) < N := by exact_mod_cast hNpos
  have key : ((N : ℝ) - 1) * μ / 2 ≤ ∑ g ∈ T', qR G (p g) := by
    have h2 : (N : ℝ) * ((N - 1) * μ) ≤ (N : ℝ) * (2 * ∑ g ∈ T', qR G (p g)) := by
      nlinarith [hid, hlow, hQs]
    have := le_of_mul_le_mul_left h2 hNr
    linarith
  rw [Finset.sum_sub_distrib, Finset.sum_const, nsmul_eq_mul, ← hN]
  have : ∑ g ∈ T', qR G (x + g) = ∑ g ∈ T', qR G (p g) := rfl
  rw [this]
  nlinarith


/-! ### Volume of ellipsoids and the integral of `(a − Q)₊` -/

lemma qR_continuous (G : Matrix (Fin n) (Fin n) ℤ) : Continuous (qR G) := by
  unfold qR; fun_prop

/-- Volume of the ellipsoid `{x | xᵀ G x < R²}`. -/
theorem volume_qR_lt (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (R : ℝ) (hR : 0 < R) :
    volume {x | qR G x < R ^ 2} = ENNReal.ofReal
      (R ^ n * (Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1) / Real.sqrt (G.det : ℝ)) := by
  classical
  haveI : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  obtain ⟨M, hdetM, hD, hquad⟩ := exists_euclid G hsymm hpos
  set f : (Fin n → ℝ) →ₗ[ℝ] (Fin n → ℝ) := Matrix.toLin' M with hf
  have hdetf : LinearMap.det f = Real.sqrt (G.det : ℝ) := by
    rw [hf, LinearMap.det_toLin', hdetM]
  have hsqD : 0 < Real.sqrt (G.det : ℝ) := Real.sqrt_pos.2 hD
  set B : Set (Fin n → ℝ) := {y | (∑ i, |y i| ^ (2 : ℝ)) ^ (1 / (2 : ℝ)) < R} with hB
  have hset : {x | qR G x < R ^ 2} = f ⁻¹' B := by
    ext x
    simp only [hB, Set.mem_preimage, Set.mem_setOf_eq, hf, Matrix.toLin'_apply, hquad]
    have h2 : ∀ k, |(M *ᵥ x) k| ^ (2 : ℝ) = ((M *ᵥ x) k) ^ 2 := fun k => by
      rw [Real.rpow_two, sq_abs]
    simp only [h2]
    rw [← Real.sqrt_eq_rpow, Real.sqrt_lt' hR]
  have hvolB : volume B = ENNReal.ofReal R ^ n *
      ENNReal.ofReal ((2 * Real.Gamma (1 / 2 + 1)) ^ n / Real.Gamma ((n : ℝ) / 2 + 1)) := by
    have := MeasureTheory.volume_sum_rpow_lt (Fin n) (p := 2) (by norm_num) R
    rw [Fintype.card_fin] at this
    exact this
  have hΓ : 2 * Real.Gamma (1 / 2 + 1) = Real.sqrt Real.pi := by
    rw [Real.Gamma_add_one (by norm_num), Real.Gamma_one_half_eq]
    ring
  have hGam : 0 < Real.Gamma ((n : ℝ) / 2 + 1) := Real.Gamma_pos_of_pos (by positivity)
  rw [hset, Measure.addHaar_preimage_linearMap volume (by rw [hdetf]; exact hsqD.ne'), hdetf,
    hvolB, hΓ, ← ENNReal.ofReal_pow hR.le, ← ENNReal.ofReal_mul (by positivity),
    ← ENNReal.ofReal_mul (abs_nonneg _), abs_of_pos (inv_pos.2 hsqD)]
  congr 1
  field_simp

/-- `∫₀ᵃ (√(a − t))ⁿ dt = a^(n/2+1) / (n/2+1)`. -/
lemma integral_sqrt_pow (a : ℝ) (ha : 0 < a) :
    ∫ t in (0 : ℝ)..a, (Real.sqrt (a - t)) ^ n = a ^ ((n : ℝ) / 2 + 1) / ((n : ℝ) / 2 + 1) := by
  have e : Set.EqOn (fun t => (Real.sqrt (a - t)) ^ n) (fun t => (a - t) ^ ((n : ℝ) / 2))
      (Set.uIcc 0 a) := by
    intro t ht
    rw [Set.uIcc_of_le ha.le] at ht
    simp only
    rw [Real.sqrt_eq_rpow, ← Real.rpow_natCast, ← Real.rpow_mul (by linarith [ht.2])]
    congr 1
    ring
  rw [intervalIntegral.integral_congr e,
    intervalIntegral.integral_comp_sub_left (fun u => u ^ ((n : ℝ) / 2)) a, sub_self, sub_zero,
    integral_rpow (Or.inl (by
      have : (0:ℝ) ≤ (n:ℝ)/2 := by positivity
      linarith))]
  rw [Real.zero_rpow (by positivity), sub_zero]

/-- **Lower bound for the integral** `∫ (a − Q)₊ ≥ c · a^(n/2+1) / (n/2+1)`. -/
theorem lintegral_qR_ge (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (a : ℝ) (ha : 0 < a) :
    ENNReal.ofReal ((Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1) /
        Real.sqrt (G.det : ℝ) * (a ^ ((n : ℝ) / 2 + 1) / ((n : ℝ) / 2 + 1))) ≤
      ∫⁻ x, ENNReal.ofReal (a - qR G x) := by
  set c := (Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1) / Real.sqrt (G.det : ℝ) with hc
  obtain ⟨M, hdetM, hD, hquad⟩ := exists_euclid G hsymm hpos
  have hGam : 0 < Real.Gamma ((n : ℝ) / 2 + 1) := Real.Gamma_pos_of_pos (by positivity)
  have hc0 : 0 ≤ c := by rw [hc]; have := Real.sqrt_nonneg (G.det : ℝ); positivity
  have hcont := qR_continuous G
  have e1 : (fun x => ENNReal.ofReal (a - qR G x)) = fun x => ENNReal.ofReal (max (a - qR G x) 0) := by
    funext x
    rcases le_total (a - qR G x) 0 with h | h
    · rw [max_eq_right h, ENNReal.ofReal_of_nonpos h, ENNReal.ofReal_zero]
    · rw [max_eq_left h]
  rw [e1, lintegral_eq_lintegral_meas_lt (f := fun x => max (a - qR G x) 0) volume (Filter.Eventually.of_forall
      (fun x => le_max_right _ _)) (by
        apply Continuous.aemeasurable
        exact (continuous_const.sub hcont).max continuous_const)]
  have hvol : ∀ t ∈ Set.Ioo (0 : ℝ) a, volume {x | t < max (a - qR G x) 0} =
      ENNReal.ofReal (c * (Real.sqrt (a - t)) ^ n) := by
    intro t ht
    have hs : {x | t < max (a - qR G x) 0} = {x | qR G x < (Real.sqrt (a - t)) ^ 2} := by
      ext x
      simp only [Set.mem_setOf_eq]
      rw [Real.sq_sqrt (by linarith [ht.2]), lt_max_iff]
      constructor
      · rintro (h | h)
        · linarith
        · linarith [ht.1]
      · intro h; left; linarith
    rw [hs, volume_qR_lt hn G hsymm hpos _ (Real.sqrt_pos.2 (by linarith [ht.2])), hc]
    congr 1
    ring
  calc ENNReal.ofReal (c * (a ^ ((n : ℝ) / 2 + 1) / ((n : ℝ) / 2 + 1)))
      = ∫⁻ t in Set.Ioo (0 : ℝ) a, ENNReal.ofReal (c * (Real.sqrt (a - t)) ^ n) := by
        rw [← ofReal_integral_eq_lintegral_ofReal]
        · congr 1
          rw [← MeasureTheory.integral_Ioc_eq_integral_Ioo, ← intervalIntegral.integral_of_le ha.le,
            intervalIntegral.integral_const_mul, integral_sqrt_pow a ha]
        · exact (Continuous.integrableOn_Icc (by fun_prop)).mono_set Set.Ioo_subset_Icc_self
        · exact Filter.Eventually.of_forall (fun t => by positivity)
    _ = ∫⁻ t in Set.Ioo (0 : ℝ) a, volume {x | t < max (a - qR G x) 0} := by
        apply setLIntegral_congr_fun measurableSet_Ioo
        intro t ht
        simp only
        rw [hvol t ht]
    _ ≤ ∫⁻ t in Set.Ioi (0 : ℝ), volume {x | t < max (a - qR G x) 0} :=
        MeasureTheory.lintegral_mono_set Set.Ioo_subset_Ioi_self


/-! ### Periodization and Blichfeldt's bound -/

lemma qR_intCast (G : Matrix (Fin n) (Fin n) ℤ) (z : Fin n → ℤ) :
    qR G (fun i => (z i : ℝ)) = ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ) := by
  simp [qR, dotProduct, mulVec, Matrix.map_apply]

/-- **Blichfeldt's bound** (integral form). If all nonzero integral vectors have norm `≥ μ`, then
`c · (μ/2)^(n/2+1) / (n/2+1) ≤ μ/2` where `c = (√π)ⁿ / (Γ(n/2+1) √(det G))`. -/
theorem blichfeldt_raw (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (μ : ℝ) (hμ : 0 < μ)
    (hmin : ∀ z : Fin n → ℤ, z ≠ 0 → μ ≤ ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ)) :
    (Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1) / Real.sqrt (G.det : ℝ) *
      ((μ / 2) ^ ((n : ℝ) / 2 + 1) / ((n : ℝ) / 2 + 1)) ≤ μ / 2 := by
  classical
  obtain ⟨M, hdetM, hD, hquad⟩ := exists_euclid G hsymm hpos
  have hpsd : ∀ x, 0 ≤ qR G x := fun x => by
    rw [hquad]; exact Finset.sum_nonneg (fun k _ => sq_nonneg _)
  have hcont := qR_continuous G
  set a := μ / 2 with ha
  have ha0 : 0 < a := by rw [ha]; linarith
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
  set L := (Submodule.span ℤ (Set.range (Pi.basisFun ℝ (Fin n)))).toAddSubgroup with hL
  have hint : ∀ g : L, ∃ z : Fin n → ℤ, (g : Fin n → ℝ) = fun i => (z i : ℝ) := by
    intro g
    have hxL' : (g : Fin n → ℝ) ∈ Submodule.span ℤ (Set.range (Pi.basisFun ℝ (Fin n))) := g.2
    have hrepr := (Module.Basis.mem_span_iff_repr_mem ℤ (Pi.basisFun ℝ (Fin n)) _).1 hxL'
    choose z hz using hrepr
    refine ⟨z, ?_⟩
    funext i
    have := hz i
    rw [Pi.basisFun_repr] at this
    rw [← this]
    simp
  set f : (Fin n → ℝ) → ENNReal := fun x => ENNReal.ofReal (a - qR G x) with hf
  have hfm : Measurable f := by
    apply ENNReal.measurable_ofReal.comp
    exact (continuous_const.sub hcont).measurable
  -- the pointwise bound
  have hpt : ∀ x, ∑' g : L, f (g +ᵥ x) ≤ ENNReal.ofReal a := by
    intro x
    apply ENNReal.summable.tsum_le_of_sum_le
    intro T
    have e : ∀ g : L, f (g +ᵥ x) = ENNReal.ofReal (max 0 (μ / 2 - qR G (x + (g : Fin n → ℝ)))) := by
      intro g
      simp only [hf, AddSubgroup.vadd_def, vadd_eq_add, add_comm (g : Fin n → ℝ) x]
      rcases le_total (a - qR G (x + (g : Fin n → ℝ))) 0 with h | h
      · rw [ENNReal.ofReal_of_nonpos h, ← ha, max_eq_left h, ENNReal.ofReal_zero]
      · rw [← ha, max_eq_right h]
    simp only [e]
    rw [← ENNReal.ofReal_sum_of_nonneg (fun g _ => le_max_left _ _)]
    apply ENNReal.ofReal_le_ofReal
    have := finite_sum_bound G hsymm hpsd μ hμ.le
      (T.map ⟨fun g : L => (g : Fin n → ℝ), Subtype.val_injective⟩) (by
        intro g hg h hh hgh
        simp only [Finset.mem_map, Function.Embedding.coeFn_mk] at hg hh
        obtain ⟨g', -, rfl⟩ := hg
        obtain ⟨h', -, rfl⟩ := hh
        obtain ⟨z, hz⟩ := hint (g' - h')
        have hz' : (g' : Fin n → ℝ) - h' = fun i => (z i : ℝ) := by
          rw [← hz]; simp
        rw [hz', qR_intCast]
        apply hmin
        rintro rfl
        apply hgh
        rw [← sub_eq_zero, hz']
        funext i; simp) x
    rw [Finset.sum_map] at this
    exact this
  have hupper : ∫⁻ x, f x ≤ ENNReal.ofReal a := by
    rw [hfund.lintegral_eq_tsum'' f]
    have hswap : ∑' g : L, ∫⁻ x in ZSpan.fundamentalDomain (Pi.basisFun ℝ (Fin n)), f (g +ᵥ x) =
        ∫⁻ x in ZSpan.fundamentalDomain (Pi.basisFun ℝ (Fin n)), ∑' g : L, f (g +ᵥ x) :=
      (lintegral_tsum (fun g => (hfm.comp (measurable_const_vadd (g : L))).aemeasurable)).symm
    rw [hswap]
    calc ∫⁻ x in ZSpan.fundamentalDomain (Pi.basisFun ℝ (Fin n)), ∑' g : L, f (g +ᵥ x)
        ≤ ∫⁻ x in ZSpan.fundamentalDomain (Pi.basisFun ℝ (Fin n)), ENNReal.ofReal a :=
          lintegral_mono (fun x => hpt x)
      _ = ENNReal.ofReal a := by rw [setLIntegral_const, hF, mul_one]
  have hlow := lintegral_qR_ge hn G hsymm hpos a ha0
  have := hlow.trans hupper
  rwa [ENNReal.ofReal_le_ofReal_iff ha0.le] at this

/-- **Blichfeldt's bound.** If all nonzero integral vectors have norm `≥ μ > 0`, then
`(√π)ⁿ (μ/2)^(n/2) ≤ Γ(n/2 + 2) √(det G)`. -/
theorem blichfeldt (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (μ : ℝ) (hμ : 0 < μ)
    (hmin : ∀ z : Fin n → ℤ, z ≠ 0 → μ ≤ ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ)) :
    (Real.sqrt Real.pi) ^ n * (μ / 2) ^ ((n : ℝ) / 2) ≤
      Real.Gamma ((n : ℝ) / 2 + 2) * Real.sqrt (G.det : ℝ) := by
  have h := blichfeldt_raw hn G hsymm hpos μ hμ hmin
  obtain ⟨M, -, hD, -⟩ := exists_euclid G hsymm hpos
  have hsq : 0 < Real.sqrt (G.det : ℝ) := Real.sqrt_pos.2 hD
  have hGam : 0 < Real.Gamma ((n : ℝ) / 2 + 1) := Real.Gamma_pos_of_pos (by positivity)
  have hΓ : Real.Gamma ((n : ℝ) / 2 + 2) = ((n : ℝ) / 2 + 1) * Real.Gamma ((n : ℝ) / 2 + 1) := by
    rw [show (n : ℝ) / 2 + 2 = ((n : ℝ) / 2 + 1) + 1 by ring, Real.Gamma_add_one (by positivity)]
  have ha : 0 < μ / 2 := by linarith
  have hp : (μ / 2) ^ ((n : ℝ) / 2 + 1) = (μ / 2) ^ ((n : ℝ) / 2) * (μ / 2) := by
    rw [Real.rpow_add ha, Real.rpow_one]
  rw [hp] at h
  rw [hΓ]
  have hn2 : 0 < (n : ℝ) / 2 + 1 := by positivity
  have hpow : 0 ≤ (μ / 2) ^ ((n : ℝ) / 2) := by positivity
  have key : (Real.sqrt Real.pi) ^ n * (μ / 2) ^ ((n : ℝ) / 2) * (μ / 2) ≤
      ((n : ℝ) / 2 + 1) * Real.Gamma ((n : ℝ) / 2 + 1) * Real.sqrt (G.det : ℝ) * (μ / 2) := by
    have e : (Real.sqrt Real.pi) ^ n / Real.Gamma ((n : ℝ) / 2 + 1) / Real.sqrt (G.det : ℝ) *
        ((μ / 2) ^ ((n : ℝ) / 2) * (μ / 2) / ((n : ℝ) / 2 + 1)) =
        ((Real.sqrt Real.pi) ^ n * (μ / 2) ^ ((n : ℝ) / 2) * (μ / 2)) /
          (((n : ℝ) / 2 + 1) * Real.Gamma ((n : ℝ) / 2 + 1) * Real.sqrt (G.det : ℝ)) := by
      field_simp
    rw [e, div_le_iff₀ (by positivity)] at h
    linarith
  exact le_of_mul_le_mul_right key ha


/-! ### Short vectors from Blichfeldt's bound, and the numerical conditions -/

/-- If `Γ(n/2+2)² det G < (π μ/2)ⁿ`, some nonzero integral vector has norm `< μ`. -/
theorem exists_short_sq (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (μ : ℝ) (hμ : 0 < μ)
    (h : Real.Gamma ((n : ℝ) / 2 + 2) ^ 2 * (G.det : ℝ) < (Real.pi * (μ / 2)) ^ n) :
    ∃ z : Fin n → ℤ, z ≠ 0 ∧ ((z ⬝ᵥ (G *ᵥ z) : ℤ) : ℝ) < μ := by
  by_contra hcon
  push_neg at hcon
  have hb := blichfeldt hn G hsymm hpos μ hμ hcon
  obtain ⟨M, -, hD, -⟩ := exists_euclid G hsymm hpos
  have hl : 0 ≤ (Real.sqrt Real.pi) ^ n * (μ / 2) ^ ((n : ℝ) / 2) := by positivity
  have hsq := mul_self_le_mul_self hl hb
  have e1 : (Real.sqrt Real.pi) ^ n * (μ / 2) ^ ((n : ℝ) / 2) *
      ((Real.sqrt Real.pi) ^ n * (μ / 2) ^ ((n : ℝ) / 2)) = (Real.pi * (μ / 2)) ^ n := by
    have h1 : (μ / 2) ^ ((n : ℝ) / 2) * (μ / 2) ^ ((n : ℝ) / 2) = (μ / 2) ^ n := by
      rw [← Real.rpow_add (by linarith), ← Real.rpow_natCast]
      congr 1; ring
    have h2 : (Real.sqrt Real.pi) ^ n * (Real.sqrt Real.pi) ^ n = Real.pi ^ n := by
      rw [← mul_pow, Real.mul_self_sqrt Real.pi_pos.le]
    calc _ = ((Real.sqrt Real.pi) ^ n * (Real.sqrt Real.pi) ^ n) *
          ((μ / 2) ^ ((n : ℝ) / 2) * (μ / 2) ^ ((n : ℝ) / 2)) := by ring
      _ = _ := by rw [h1, h2, mul_pow]
  have e2 : Real.Gamma ((n : ℝ) / 2 + 2) * Real.sqrt (G.det : ℝ) *
      (Real.Gamma ((n : ℝ) / 2 + 2) * Real.sqrt (G.det : ℝ)) =
      Real.Gamma ((n : ℝ) / 2 + 2) ^ 2 * (G.det : ℝ) := by
    rw [show Real.Gamma ((n : ℝ) / 2 + 2) * Real.sqrt (G.det : ℝ) *
      (Real.Gamma ((n : ℝ) / 2 + 2) * Real.sqrt (G.det : ℝ)) =
      Real.Gamma ((n : ℝ) / 2 + 2) ^ 2 * (Real.sqrt (G.det : ℝ) * Real.sqrt (G.det : ℝ)) by ring,
      Real.mul_self_sqrt hD.le]
  rw [e1, e2] at hsq
  linarith

/-- Squares of `Γ(m/2 + 2)`, without the factor `π` for odd `m`. -/
def gsq : ℕ → ℚ
  | 0 => 1
  | 1 => 9 / 16
  | m + 2 => ((m : ℚ) / 2 + 2) ^ 2 * gsq m

lemma gamma_sq (m : ℕ) : Real.Gamma ((m : ℝ) / 2 + 2) ^ 2 =
    (gsq m : ℝ) * (if m % 2 = 1 then Real.pi else 1) := by
  induction m using Nat.strong_induction_on with
  | _ m ih =>
    match m with
    | 0 =>
      simp only [gsq, CharP.cast_eq_zero, zero_div, zero_add, Rat.cast_one, Nat.zero_mod]
      rw [show (2 : ℝ) = (1 : ℕ) + 1 by norm_num, Real.Gamma_nat_eq_factorial]
      norm_num
    | 1 =>
      have h : Real.Gamma ((1 : ℕ) / 2 + 2 : ℝ) = 3 / 4 * Real.sqrt Real.pi := by
        rw [show ((1 : ℕ) / 2 + 2 : ℝ) = (1 / 2 + 1) + 1 by norm_num,
          Real.Gamma_add_one (by norm_num), Real.Gamma_add_one (by norm_num),
          Real.Gamma_one_half_eq]
        ring
      rw [h, mul_pow, Real.sq_sqrt Real.pi_pos.le]
      simp [gsq]
      norm_num
    | k + 2 =>
      have h := ih k (by omega)
      have e : Real.Gamma (((k + 2 : ℕ) : ℝ) / 2 + 2) =
          ((k : ℝ) / 2 + 2) * Real.Gamma ((k : ℝ) / 2 + 2) := by
        rw [show (((k + 2 : ℕ) : ℝ) / 2 + 2) = ((k : ℝ) / 2 + 2) + 1 by push_cast; ring,
          Real.Gamma_add_one (by positivity)]
      rw [e, mul_pow, h, show (k + 2) % 2 = k % 2 by omega]
      simp only [gsq]
      push_cast
      ring

/-- **Numerical criterion.** A rational inequality with `π > 3.141592` gives
`Γ(m/2+2)² · 2ᵃ < (π c)ᵐ`. -/
lemma num_check (m a : ℕ) (c : ℚ) (hc : 0 < c)
    (h : gsq m * 2 ^ a < (3141592 / 1000000 : ℚ) ^ (m - m % 2) * c ^ m) :
    Real.Gamma ((m : ℝ) / 2 + 2) ^ 2 * 2 ^ a < (Real.pi * c) ^ m := by
  rw [gamma_sq]
  have hp := Real.pi_gt_d6
  have hk : ((3141592 / 1000000 : ℚ) : ℝ) ^ (m - m % 2) ≤ Real.pi ^ (m - m % 2) := by
    apply pow_le_pow_left₀ (by norm_num)
    push_cast; linarith
  have hr : ((gsq m * 2 ^ a : ℚ) : ℝ) < (((3141592 / 1000000 : ℚ) ^ (m - m % 2) * c ^ m : ℚ) : ℝ) := by
    exact_mod_cast h
  push_cast at hr hk
  have hcm : (0 : ℝ) < (c : ℝ) ^ m := by positivity
  have hpi := Real.pi_pos
  rcases Nat.mod_two_eq_zero_or_one m with hm | hm
  · rw [if_neg (by omega), mul_one, mul_pow]
    rw [hm, Nat.sub_zero] at hk hr
    nlinarith
  · rw [if_pos hm, mul_pow]
    have hsplit : Real.pi ^ m = Real.pi * Real.pi ^ (m - m % 2) := by
      rw [hm, ← pow_succ']
      congr 1; omega
    rw [hsplit]
    have : (gsq m : ℝ) * 2 ^ a < Real.pi ^ (m - m % 2) * c ^ m := by nlinarith
    nlinarith

/-- **Roots in even lattices** from Blichfeldt: if `Γ(m/2+2)² det G < (2π)ᵐ` then `G` has a
root. -/
theorem exists_root_blichfeldt (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (h : Real.Gamma ((n : ℝ) / 2 + 2) ^ 2 * (G.det : ℝ) < (Real.pi * 2) ^ n) :
    ∃ x : Fin n → ℤ, x ⬝ᵥ (G *ᵥ x) = 2 := by
  obtain ⟨z, hz0, hz⟩ := exists_short_sq hn G hsymm hpos 4 (by norm_num) (by
    rw [show (4 : ℝ) / 2 = 2 by norm_num]; exact h)
  refine ⟨z, ?_⟩
  have h1 := hpos z hz0
  obtain ⟨k, hk⟩ := R12.quad_even G hsymm heven z
  have h3 : z ⬝ᵥ (G *ᵥ z) < 4 := by exact_mod_cast hz
  omega

/-- **Norm-one vectors** from Blichfeldt: if `Γ(m/2+2)² det G < πᵐ` then `G` represents `1`. -/
theorem exists_one_blichfeldt (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (h : Real.Gamma ((n : ℝ) / 2 + 2) ^ 2 * (G.det : ℝ) < Real.pi ^ n) :
    ∃ x : Fin n → ℤ, x ⬝ᵥ (G *ᵥ x) = 1 := by
  obtain ⟨z, hz0, hz⟩ := exists_short_sq hn G hsymm hpos 2 (by norm_num) (by
    rw [show (2 : ℝ) / 2 = 1 by norm_num, mul_one]; exact h)
  refine ⟨z, ?_⟩
  have h1 := hpos z hz0
  have h3 : z ⬝ᵥ (G *ᵥ z) < 2 := by exact_mod_cast hz
  omega

/-- **Vectors of norm at most `2`** from Blichfeldt: if `Γ(m/2+2)² det G < (3π/2)ᵐ`. -/
theorem exists_le_two_blichfeldt (hn : 0 < n) (G : Matrix (Fin n) (Fin n) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (h : Real.Gamma ((n : ℝ) / 2 + 2) ^ 2 * (G.det : ℝ) < (Real.pi * (3 / 2)) ^ n) :
    ∃ x : Fin n → ℤ, x ≠ 0 ∧ x ⬝ᵥ (G *ᵥ x) ≤ 2 := by
  obtain ⟨z, hz0, hz⟩ := exists_short_sq hn G hsymm hpos 3 (by norm_num) h
  refine ⟨z, hz0, ?_⟩
  have h3 : z ⬝ᵥ (G *ᵥ z) < 3 := by exact_mod_cast hz
  omega

end B905.LatticeL.R34
