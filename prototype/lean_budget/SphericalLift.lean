import DSGeneral

/-!
# A spherical realization of a rank-one extension from its pivotalization

Let `E` realize a rank-one extension `R` with irrational FP dimension of `X` and `κ > 0`. In the
pivotalization (`FusionRealization.nonempty_pivData`) the arithmetic of `DSGeneral` forces
`Q = N`, `N̂ = N` and `λ = ±κ`. Hence every label has a lift whose spherical dimension is the
character value `d_c` (for `c ≠ X`) or `y` (for `X`), where `y` is an irrational root of
`t² - κ t - N`.
-/

noncomputable section

namespace AutoTQFT

open Finset Polynomial

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

namespace DSGeneral

theorem core_arith_sharp {N κ : ℕ} (hN : 0 < N) (hκ : 0 < κ) {d x : ℂ} {Q Nh lam : ℤ}
    (hd2 : d ^ 2 = (N : ℂ) + κ * d) (hx2 : x ^ 2 = (Nh : ℂ) + lam * x)
    (hxq : x ∉ Set.range (algebraMap ℚ ℂ))
    (hQ1 : 1 ≤ Q) (hQN : Q ≤ N) (hNh1 : -(N : ℤ) ≤ Nh) (hNh2 : Nh ≤ N)
    (hlam1 : -(κ : ℤ) ≤ lam) (hlam2 : lam ≤ κ) (hTne : (Q : ℂ) + x ^ 2 ≠ 0)
    (A1 B1 A2 B2 A3 B3 : ℤ)
    (hT1 : ((A1 : ℂ) + B1 * x) * (2 * N + κ * d) = (Q : ℂ) + x ^ 2)
    (hT2 : ((A2 : ℂ) + B2 * x) * (2 * N + κ * (κ - d)) = (Q : ℂ) + x ^ 2)
    (h3c : ((A3 : ℂ) + B3 * (lam - x)) * ((Q : ℂ) + x ^ 2) = (Q : ℂ) + (lam - x) ^ 2) :
    Q = N ∧ Nh = N ∧ lam ^ 2 = (κ : ℤ) ^ 2 := by
  have hK : (2 * (N : ℂ) + κ * d) * (2 * N + κ * (κ - d)) = (N : ℂ) * (κ ^ 2 + 4 * N) := by
    linear_combination (-(κ : ℂ) ^ 2) * hd2
  have hTT' : ((Q : ℂ) + x ^ 2) * ((Q : ℂ) + (lam - x) ^ 2) =
      (((Q + Nh) ^ 2 + lam ^ 2 * Q : ℤ) : ℂ) := by
    push_cast
    linear_combination ((Q : ℂ) + Nh + lam ^ 2 - lam * x + (Q : ℂ) + x ^ 2 - lam ^ 2) * hx2
  have hsq : ((A1 : ℂ) + B1 * x) * ((A2 : ℂ) + B2 * x) * ((N : ℂ) * (κ ^ 2 + 4 * N)) =
      ((Q : ℂ) + x ^ 2) ^ 2 := by
    linear_combination (-(((A1 : ℂ) + B1 * x) * ((A2 : ℂ) + B2 * x))) * hK +
      ((A2 : ℂ) + B2 * x) * (2 * N + κ * (κ - d)) * hT1 + ((Q : ℂ) + x ^ 2) * hT2
  have hkey : ((A1 : ℂ) + B1 * x) * ((A2 : ℂ) + B2 * x) * ((A3 : ℂ) + B3 * (lam - x)) *
      ((N : ℂ) * (κ ^ 2 + 4 * N)) = (((Q + Nh) ^ 2 + lam ^ 2 * Q : ℤ) : ℂ) := by
    linear_combination ((A3 : ℂ) + B3 * (lam - x)) * hsq + ((Q : ℂ) + x ^ 2) * h3c + hTT'
  have hexp : ((A1 : ℂ) + B1 * x) * ((A2 : ℂ) + B2 * x) * ((A3 : ℂ) + B3 * (lam - x)) =
      ((((A1 * A2 + B1 * B2 * Nh) * (A3 + B3 * lam) +
          (A1 * B2 + A2 * B1 + B1 * B2 * lam) * (-B3) * Nh) : ℤ) : ℂ) +
        ((((A1 * A2 + B1 * B2 * Nh) * (-B3) +
          (A1 * B2 + A2 * B1 + B1 * B2 * lam) * (A3 + B3 * lam) +
          (A1 * B2 + A2 * B1 + B1 * B2 * lam) * (-B3) * lam) : ℤ) : ℂ) * x := by
    push_cast
    linear_combination ((B1 : ℂ) * B2 * ((A3 + B3 * lam : ℂ) - B3 * x) +
      ((A1 : ℂ) * B2 + A2 * B1 + B1 * B2 * lam) * (-B3)) * hx2
  rw [hexp] at hkey
  set a : ℤ := (A1 * A2 + B1 * B2 * Nh) * (A3 + B3 * lam) +
          (A1 * B2 + A2 * B1 + B1 * B2 * lam) * (-B3) * Nh with ha
  set b : ℤ := (A1 * A2 + B1 * B2 * Nh) * (-B3) +
          (A1 * B2 + A2 * B1 + B1 * B2 * lam) * (A3 + B3 * lam) +
          (A1 * B2 + A2 * B1 + B1 * B2 * lam) * (-B3) * lam with hb
  set M : ℤ := (Q + Nh) ^ 2 + lam ^ 2 * Q with hM
  set K : ℤ := N * (κ ^ 2 + 4 * N) with hKd
  obtain ⟨hia, -⟩ := QuadConj.int_lin hxq (a * K - M) (b * K) (by
      rw [hKd]; push_cast; linear_combination hkey)
  have haK : a * K = M := by linarith
  have hKpos : 0 < K := by positivity
  have hM0 : M ≠ 0 := by
    intro h0
    rw [hM] at h0
    have hl : lam = 0 := by
      have h1 : lam ^ 2 * Q = 0 := by nlinarith [sq_nonneg (Q + Nh), sq_nonneg lam]
      rcases mul_eq_zero.mp h1 with h2 | h2
      · exact pow_eq_zero_iff two_ne_zero |>.mp h2
      · omega
    have hq : Q + Nh = 0 := by
      rw [hl] at h0; simpa using h0
    apply hTne
    have : ((Q + Nh : ℤ) : ℂ) = 0 := by rw [hq]; simp
    push_cast at this
    rw [hx2, hl]; simp only [Int.cast_zero, zero_mul, add_zero]
    linear_combination this
  have h1 : (Q + Nh) ^ 2 ≤ (2 * N) ^ 2 := sq_le_sq' (by omega) (by omega)
  have h2 : lam ^ 2 ≤ (κ : ℤ) ^ 2 := sq_le_sq' (by omega) (by omega)
  have h3 : lam ^ 2 * Q ≤ (κ : ℤ) ^ 2 * N := mul_le_mul h2 hQN (by omega) (by positivity)
  have hMK : M = K := by
    have hge : K ≤ M := by
      have ha1 : 1 ≤ a := by
        by_contra hlt
        push Not at hlt
        have : a * K ≤ 0 := mul_nonpos_of_nonpos_of_nonneg (by omega) hKpos.le
        have hMnn : 0 ≤ M := by positivity
        exact hM0 (by omega)
      nlinarith
    have hle : M ≤ K := by rw [hM, hKd]; nlinarith
    omega
  have hlamQ : lam ^ 2 * Q = (κ : ℤ) ^ 2 * N := by
    rw [hM, hKd] at hMK; nlinarith
  have hQeq : Q = N := by
    have h4 : (κ : ℤ) ^ 2 * N ≤ (κ : ℤ) ^ 2 * Q := by
      rw [← hlamQ]; exact mul_le_mul_of_nonneg_right h2 (by omega)
    have hκ2 : (0 : ℤ) < (κ : ℤ) ^ 2 := by positivity
    have := le_of_mul_le_mul_left h4 hκ2
    omega
  have hlam2' : lam ^ 2 = (κ : ℤ) ^ 2 := by
    rw [hQeq] at hlamQ
    exact mul_right_cancel₀ (by exact_mod_cast hN.ne') hlamQ
  have hNheq : Nh = N := by
    have h5 : (Q + Nh) ^ 2 = (2 * N) ^ 2 := by
      rw [hM, hKd, hlamQ] at hMK; linarith
    have h6 : Q + Nh = 2 * N := by
      have h8 : (Q + Nh - 2 * N) * (Q + Nh + 2 * N) = 0 := by linear_combination h5
      rcases mul_eq_zero.mp h8 with h7 | h7 <;> omega
    omega
  exact ⟨hQeq, hNheq, hlam2'⟩

end DSGeneral

open DSGeneral

/-- Select compatible lifts in the supplied pivotalization, preserving its carrier. -/
theorem PivData.exists_positive_lift (Pd : PivData R) (F : FPDim R)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (hκpos' : 0 < R.rankOneKappa X) :
    ∃ y : ℂ, y ∉ Set.range (algebraMap ℚ ℂ) ∧
      y ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * y ∧
      ∀ i, ∃ b : Bool, Pd.E'.dimS (i, b) = chiT R X y i := by
  obtain ⟨R', E', hN, hdual, hunit, hdim⟩ := Pd
  show ∃ y : ℂ, y ∉ Set.range (algebraMap ℚ ℂ) ∧
      y ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * y ∧
      ∀ i, ∃ b : Bool, E'.dimS (i, b) = chiT R X y i
  obtain ⟨N, hNdef⟩ : ∃ N, N = R.rankOneN X := ⟨_, rfl⟩
  obtain ⟨κ, hκdef⟩ : ∃ κ, κ = R.rankOneKappa X := ⟨_, rfl⟩
  rw [← hNdef, ← hκdef]
  have hκX : R.N X X X = κ := hκdef.symm
  have hNX : (N : ℤ) = ∑ c ∈ univ.erase X, (R.N X X c : ℤ) ^ 2 := by
    rw [hNdef]; simp [FusionRingData.rankOneN]
  rcases Nat.eq_zero_or_pos κ with hκ0 | hκpos
  · omega
  have hNpos : 0 < N := hNdef ▸ h.one_le_rankOneN
  obtain ⟨d, hddef⟩ : ∃ d : ℂ, d = ((F.d X : ℝ) : ℂ) := ⟨_, rfl⟩
  have hd2 : d ^ 2 = (N : ℂ) + (κ : ℂ) * d := by rw [hddef, hNdef, hκdef]; exact fp_quadratic F h
  have hd2' : ((κ : ℂ) - d) ^ 2 = (N : ℂ) + (κ : ℂ) * ((κ : ℂ) - d) := by
    linear_combination hd2
  have hdirr : d ∉ Set.range (algebraMap ℚ ℂ) := by
    rintro ⟨q, hq⟩
    apply hirr
    refine ⟨q, ?_⟩
    have : (((q : ℝ)) : ℂ) = ((F.d X : ℝ) : ℂ) := by rw [← hddef, ← hq]; simp
    exact_mod_cast this
  have hK : (2 * (N : ℂ) + κ * d) * (2 * N + κ * (κ - d)) = (N : ℂ) * (κ ^ 2 + 4 * N) := by
    linear_combination (-(κ : ℂ) ^ 2) * hd2
  have hKne : (N : ℂ) * (κ ^ 2 + 4 * N) ≠ 0 := by
    have : (0 : ℝ) < (N : ℝ) * ((κ : ℝ) ^ 2 + 4 * N) := by positivity
    exact_mod_cast this.ne'
  have hf1 : 2 * (N : ℂ) + κ * d ≠ 0 := fun h0 => hKne (by rw [← hK, h0, zero_mul])
  have hf2 : 2 * (N : ℂ) + κ * (κ - d) ≠ 0 := fun h0 => hKne (by rw [← hK, h0, mul_zero])
  -- the pivotalization
  have hsplit : ∀ a b, E'.dimS a * E'.dimS b =
      ∑ k : ι, ((R'.N a b (k, false) : ℂ) - R'.N a b (k, true)) * E'.dimS (k, false) := by
    intro a b
    rw [E'.dimS_mul, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Fintype.sum_bool, hdim]; ring
  obtain ⟨x, hxdef⟩ : ∃ x, x = E'.dimS (X, false) := ⟨_, rfl⟩
  have hx0 : x ≠ 0 := hxdef ▸ E'.dimS_ne_zero _
  -- the lifts of `c ≠ X` have integer dimensions `e_c` with `|e_c| ≤ d_c`
  have hz : ∀ c, ∃ z : ℤ, c ≠ X → E'.dimS (c, false) = z ∧ |z| ≤ R.N X X c := by
    intro c
    by_cases hc : c = X
    · exact ⟨0, fun h' => absurd hc h'⟩
    have hs := hsplit (c, false) (X, false)
    rw [Finset.sum_eq_single X ?_ (by simp), ← hxdef] at hs
    · refine ⟨(R'.N (c, false) (X, false) (X, false) : ℤ) - R'.N (c, false) (X, false) (X, true),
        fun _ => ⟨?_, ?_⟩⟩
      · rw [mul_right_cancel₀ hx0 hs]; push_cast; ring
      · have h1 := hN (c, false) (X, false) X
        simp only at h1
        rw [h.absorb_left_coeff c] at h1
        rw [abs_le]; constructor <;> omega
    · intro k _ hk
      have h1 := hN (c, false) (X, false) k
      simp only at h1
      rw [h.absorb_left c hc k, if_neg hk] at h1
      have h2 : R'.N (c, false) (X, false) (k, false) = 0 := by omega
      have h3 : R'.N (c, false) (X, false) (k, true) = 0 := by omega
      simp [h2, h3]
  choose z hz using hz
  -- `x² = N̂ + λ x`
  have hab : ∀ c, R'.N (X, false) (X, false) (c, false) + R'.N (X, false) (X, false) (c, true) =
      R.N X X c := fun c => hN (X, false) (X, false) c
  obtain ⟨Nh, hNhdef⟩ : ∃ Nh : ℤ, Nh = ∑ c ∈ univ.erase X,
      ((R'.N (X, false) (X, false) (c, false) : ℤ) - R'.N (X, false) (X, false) (c, true)) * z c :=
    ⟨_, rfl⟩
  obtain ⟨lam, hlamdef⟩ : ∃ lam : ℤ, lam =
      (R'.N (X, false) (X, false) (X, false) : ℤ) - R'.N (X, false) (X, false) (X, true) := ⟨_, rfl⟩
  have hx2 : x ^ 2 = (Nh : ℂ) + (lam : ℂ) * x := by
    have hs := hsplit (X, false) (X, false)
    rw [sum_erase_X (X := X), ← hxdef] at hs
    rw [sq, hs, hNhdef, hlamdef]
    push_cast
    congr 1
    refine Finset.sum_congr rfl fun c hc => ?_
    rw [(hz c (Finset.ne_of_mem_erase hc)).1]
  -- the global dimension
  obtain ⟨Q, hQdef⟩ : ∃ Q : ℤ, Q = ∑ c ∈ univ.erase X, z c ^ 2 := ⟨_, rfl⟩
  have hD : ∑ k, E'.dimS k ^ 2 = 2 * ((Q : ℂ) + x ^ 2) := by
    calc ∑ k, E'.dimS k ^ 2 = ∑ k : ι, 2 * E'.dimS (k, false) ^ 2 := by
          rw [Fintype.sum_prod_type]
          refine Finset.sum_congr rfl fun k _ => ?_
          rw [Fintype.sum_bool, hdim]; ring
      _ = 2 * ((Q : ℂ) + x ^ 2) := by
          rw [← Finset.mul_sum, sum_erase_X (X := X), hQdef, ← hxdef]
          push_cast
          congr 2
          refine Finset.sum_congr rfl fun c hc => ?_
          rw [(hz c (Finset.ne_of_mem_erase hc)).1]
  have hTne : (Q : ℂ) + x ^ 2 ≠ 0 := by
    intro h0
    apply E'.globalDim_ne_zero'
    rw [hD, h0, mul_zero]
  -- size bounds
  have hQ1 : 1 ≤ Q := by
    have hu : E'.dimS R'.unit = 1 := E'.dimS_unit
    have hu1 : R'.unit = (R.unit, R'.unit.2) := Prod.ext hunit rfl
    have hzu : z R.unit ^ 2 = 1 := by
      have h1 := (hz R.unit h.ne_unit.symm).1
      have h2 : E'.dimS (R.unit, false) ^ 2 = 1 := by
        cases hb : R'.unit.2
        · rw [hb] at hu1; rw [hu1] at hu; rw [hu]; norm_num
        · rw [hb] at hu1; rw [hu1, hdim] at hu
          have : E'.dimS (R.unit, false) = -1 := by linear_combination -hu
          rw [this]; norm_num
      rw [h1] at h2; exact_mod_cast h2
    rw [hQdef]
    calc 1 = z R.unit ^ 2 := hzu.symm
      _ ≤ _ := Finset.single_le_sum (f := fun c => z c ^ 2) (fun c _ => sq_nonneg _)
          (Finset.mem_erase.mpr ⟨h.ne_unit.symm, Finset.mem_univ _⟩)
  have hQN : Q ≤ N := by
    rw [hNX, hQdef]
    refine Finset.sum_le_sum fun c hc => ?_
    have := abs_le.mp (hz c (Finset.ne_of_mem_erase hc)).2
    exact sq_le_sq' (by linarith) this.2
  have hNh : -(N : ℤ) ≤ Nh ∧ Nh ≤ N := by
    have hterm : ∀ c ∈ univ.erase X, |((R'.N (X, false) (X, false) (c, false) : ℤ) -
        R'.N (X, false) (X, false) (c, true)) * z c| ≤ (R.N X X c : ℤ) ^ 2 := by
      intro c hc
      rw [abs_mul, sq]
      have h1 : |((R'.N (X, false) (X, false) (c, false) : ℤ) -
          R'.N (X, false) (X, false) (c, true))| ≤ R.N X X c := by
        have := hab c; rw [abs_le]; constructor <;> omega
      exact mul_le_mul h1 (hz c (Finset.ne_of_mem_erase hc)).2 (abs_nonneg _) (by positivity)
    have : |Nh| ≤ N := by
      rw [hNhdef]
      calc _ ≤ ∑ c ∈ univ.erase X, |((R'.N (X, false) (X, false) (c, false) : ℤ) -
            R'.N (X, false) (X, false) (c, true)) * z c| := Finset.abs_sum_le_sum_abs _ _
        _ ≤ ∑ c ∈ univ.erase X, (R.N X X c : ℤ) ^ 2 := Finset.sum_le_sum hterm
        _ = N := hNX.symm
    exact abs_le.mp this
  have hlam : -(κ : ℤ) ≤ lam ∧ lam ≤ κ := by
    have := hab X; rw [hκX] at this; rw [hlamdef]; constructor <;> omega
  -- characters pulled back from `R`
  have hlift : ∀ χ : ι → ℂ, (∀ i j, χ i * χ j = ∑ k, (R.N i j k : ℂ) * χ k) →
      ∀ a b : ι × Bool, χ a.1 * χ b.1 = ∑ k, (R'.N a b k : ℂ) * χ k.1 := by
    intro χ hχ a b
    rw [hχ, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Fintype.sum_bool, ← hN a b k]; push_cast; ring
  have hliftf : ∀ χ : ι → ℂ,
      ∑ a : ι × Bool, χ a.1 * χ (R'.dual a).1 = 2 * ∑ i, χ i * χ (R.dual i) := by
    intro χ
    rw [Fintype.sum_prod_type, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Fintype.sum_bool, hdual, hdual]; ring
  -- integer coordinates of the dimensions
  let eA : ι × Bool → ℤ := fun p => if p.1 = X then 0 else (if p.2 then -z p.1 else z p.1)
  let eB : ι × Bool → ℤ := fun p => if p.1 = X then (if p.2 then -1 else 1) else 0
  have heAB : ∀ p, E'.dimS p = eA p + eB p * x := by
    rintro ⟨k, bb⟩
    by_cases hk : k = X
    · rw [hk]; cases bb <;> simp [eA, eB, hdim, hxdef]
    · cases bb <;> simp [eA, eB, hk, hdim, (hz k hk).1]
  have hcomb : ∀ m : ι × Bool → ℕ, ∑ p, (m p : ℂ) * E'.dimS p =
      ((∑ p, (m p : ℤ) * eA p : ℤ) : ℂ) + ((∑ p, (m p : ℤ) * eB p : ℤ) : ℂ) * x := by
    intro m
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [heAB]; ring
  have hG : ∀ ψ : ι × Bool → ℂ, (∀ i j, ψ i * ψ j = ∑ k, (R'.N i j k : ℂ) * ψ k) →
      (∑ i, ψ i * ψ (R'.dual i) ≠ 0) →
      ∃ A B : ℤ, ((A : ℂ) + B * x) * (∑ i, ψ i * ψ (R'.dual i)) = 2 * ((Q : ℂ) + x ^ 2) := by
    intro ψ hψ hf
    obtain ⟨m, hm⟩ := E'.exists_codegree ψ hψ hf
    exact ⟨_, _, by rw [← hcomb m]; exact hm.trans hD⟩
  have hGχ : ∀ t : ℂ, t ^ 2 = (N : ℂ) + (κ : ℂ) * t → 2 * (N : ℂ) + κ * t ≠ 0 →
      ∃ A B : ℤ, ((A : ℂ) + B * x) * (2 * N + κ * t) = (Q : ℂ) + x ^ 2 := by
    intro t ht htne
    rw [hNdef, hκdef] at ht htne
    obtain ⟨A, B, hAB⟩ := hG (fun p => chiT R X t p.1) (hlift _ (chiT_mul F h t ht))
      (by rw [hliftf, chiT_codeg F h t ht]; exact mul_ne_zero two_ne_zero htne)
    rw [hliftf, chiT_codeg F h t ht, ← hNdef, ← hκdef] at hAB
    exact ⟨A, B, by linear_combination hAB / 2⟩
  obtain ⟨A1, B1, hT1⟩ := hGχ d hd2 hf1
  obtain ⟨A2, B2, hT2⟩ := hGχ ((κ : ℂ) - d) hd2' hf2
  by_cases hxq : x ∈ Set.range (algebraMap ℚ ℂ)
  · -- a rational `x` would make `d` rational
    exfalso
    obtain ⟨q, hq⟩ := hxq
    apply hdirr
    have hr0 : (A1 : ℂ) + B1 * x ≠ 0 := by
      intro h0; rw [h0, zero_mul] at hT1; exact hTne hT1.symm
    refine ⟨(((Q + q ^ 2) / (A1 + B1 * q) - 2 * N) / κ : ℚ), ?_⟩
    have hκ' : (κ : ℂ) ≠ 0 := by exact_mod_cast hκpos.ne'
    rw [← hq] at hT1 hr0
    simp only [eq_ratCast] at hT1 hr0 ⊢
    push_cast at hT1 hr0 ⊢
    have hkd : (κ : ℂ) * d = ((Q : ℂ) + (q : ℂ) ^ 2) / ((A1 : ℂ) + B1 * q) - 2 * N := by
      rw [eq_sub_iff_add_eq, eq_div_iff hr0]; linear_combination hT1
    rw [← hkd, mul_div_cancel_left₀ _ hκ']
  -- irrational `x`: the Galois conjugate of the dimension character
  have he'mul : ∀ i j, ((eA i : ℂ) + eB i * ((lam : ℂ) - x)) * ((eA j : ℂ) + eB j * ((lam : ℂ) - x)) =
      ∑ k, (R'.N i j k : ℂ) * ((eA k : ℂ) + eB k * ((lam : ℂ) - x)) := by
    intro i j
    have h0 := conj_sum_lin hx2 hxq (J := Unit) (fun _ => eA i) (fun _ => eB i) (fun _ => eA j)
      (fun _ => eB j) (∑ k, (R'.N i j k : ℤ) * eA k) (∑ k, (R'.N i j k : ℤ) * eB k) (by
        simp only [Finset.univ_unique, Finset.sum_singleton]
        rw [← heAB, ← heAB, E'.dimS_mul]
        push_cast
        rw [Finset.sum_mul, ← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun k _ => ?_
        rw [heAB]; ring)
    simp only [Finset.univ_unique, Finset.sum_singleton] at h0
    rw [h0]
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    ring
  have hf3 : ∑ i, ((eA i : ℂ) + eB i * ((lam : ℂ) - x)) *
      ((eA (R'.dual i) : ℂ) + eB (R'.dual i) * ((lam : ℂ) - x)) =
        2 * ((Q : ℂ) + ((lam : ℂ) - x) ^ 2) := by
    have h0 := conj_sum_lin hx2 hxq eA eB (fun i => eA (R'.dual i)) (fun i => eB (R'.dual i))
      (2 * (Q + Nh)) (2 * lam) (by
        simp only [← heAB]
        have : ∑ i, E'.dimS i * E'.dimS (R'.dual i) = ∑ i, E'.dimS i ^ 2 := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [sq, E'.dimS_dual]
        rw [this, hD, hx2]; push_cast; ring)
    rw [h0]; push_cast
    linear_combination (-2 : ℂ) * hx2
  have hT'ne : (Q : ℂ) + ((lam : ℂ) - x) ^ 2 ≠ 0 := by
    intro h0
    have hTT' : ((Q : ℂ) + x ^ 2) * ((Q : ℂ) + ((lam : ℂ) - x) ^ 2) =
        (((Q + Nh) ^ 2 + lam ^ 2 * Q : ℤ) : ℂ) := by
      push_cast
      linear_combination ((Q : ℂ) + Nh + lam ^ 2 - lam * x + (Q : ℂ) + x ^ 2 - lam ^ 2) * hx2
    rw [h0, mul_zero] at hTT'
    have hM : (Q + Nh) ^ 2 + lam ^ 2 * Q = 0 := by exact_mod_cast hTT'.symm
    have hl : lam = 0 := by
      have h1 : lam ^ 2 * Q = 0 := by nlinarith [sq_nonneg (Q + Nh), sq_nonneg lam]
      rcases mul_eq_zero.mp h1 with h2 | h2
      · exact pow_eq_zero_iff two_ne_zero |>.mp h2
      · omega
    have hq : Q + Nh = 0 := by rw [hl] at hM; simpa using hM
    apply hTne
    have : ((Q + Nh : ℤ) : ℂ) = 0 := by rw [hq]; simp
    push_cast at this
    rw [hx2, hl]; simp only [Int.cast_zero, zero_mul, add_zero]
    linear_combination this
  obtain ⟨A3, B3, h3⟩ := hG (fun p => (eA p : ℂ) + eB p * ((lam : ℂ) - x)) he'mul
    (by rw [hf3]; exact mul_ne_zero two_ne_zero hT'ne)
  rw [hf3] at h3
  have h3' : ((A3 : ℂ) + B3 * x) * ((Q : ℂ) + ((lam : ℂ) - x) ^ 2) = (Q : ℂ) + x ^ 2 := by
    linear_combination h3 / 2
  have h3c : ((A3 : ℂ) + B3 * ((lam : ℂ) - x)) * ((Q : ℂ) + x ^ 2) =
      (Q : ℂ) + ((lam : ℂ) - x) ^ 2 := by
    have h0 := conj_sum_lin hx2 hxq (J := Unit) (fun _ => A3) (fun _ => B3)
      (fun _ => Q + Nh + lam ^ 2) (fun _ => -lam) (Q + Nh) lam (by
        simp only [Finset.univ_unique, Finset.sum_singleton]
        push_cast
        linear_combination h3' - ((A3 : ℂ) + B3 * x) * hx2 + hx2)
    simp only [Finset.univ_unique, Finset.sum_singleton] at h0
    push_cast at h0
    linear_combination h0 + ((A3 : ℂ) + B3 * ((lam : ℂ) - x)) * hx2 - hx2
  obtain ⟨hQeq, hNheq, hlam2⟩ := core_arith_sharp hNpos hκpos hd2 hx2 hxq hQ1 hQN hNh.1 hNh.2
    hlam.1 hlam.2 hTne A1 B1 A2 B2 A3 B3 hT1 hT2 h3c
  obtain ⟨s, hs, hls⟩ : ∃ s : ℤ, s * s = 1 ∧ lam = s * κ := by
    have : (lam - κ) * (lam + κ) = 0 := by linear_combination hlam2
    rcases mul_eq_zero.mp this with h7 | h7
    · exact ⟨1, by norm_num, by omega⟩
    · exact ⟨-1, by norm_num, by omega⟩
  have hs' : (s : ℂ) * s = 1 := by exact_mod_cast hs
  -- every lift of `c ≠ X` has dimension `± d_c`
  have hzsq : ∀ c, c ≠ X → z c ^ 2 = (R.N X X c : ℤ) ^ 2 := by
    have hsum : ∑ c ∈ univ.erase X, ((R.N X X c : ℤ) ^ 2 - z c ^ 2) = 0 := by
      rw [Finset.sum_sub_distrib, ← hNX, ← hQdef, hQeq]; ring
    have hnn : ∀ c ∈ univ.erase X, 0 ≤ (R.N X X c : ℤ) ^ 2 - z c ^ 2 := by
      intro c hc
      have := abs_le.mp (hz c (Finset.ne_of_mem_erase hc)).2
      nlinarith
    intro c hc
    have := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hsum c
      (Finset.mem_erase.mpr ⟨hc, Finset.mem_univ _⟩)
    linarith
  refine ⟨(s : ℂ) * x, ?_, ?_, ?_⟩
  · rintro ⟨q, hq⟩
    apply hxq
    refine ⟨(s : ℚ) * q, ?_⟩
    simp only [eq_ratCast] at hq ⊢
    push_cast
    rw [hq]
    linear_combination x * hs'
  · have hNh' : (Nh : ℂ) = N := by exact_mod_cast hNheq
    have hl' : (lam : ℂ) = s * κ := by exact_mod_cast hls
    linear_combination (s : ℂ) ^ 2 * hx2 + ((Nh : ℂ) + lam * x) * hs' + hNh' + x * hl'
  · intro i
    by_cases hi : i = X
    · subst hi
      have hs1 : s = 1 ∨ s = -1 := by
        have : (s - 1) * (s + 1) = 0 := by linear_combination hs
        rcases mul_eq_zero.mp this with h7 | h7
        · left; omega
        · right; omega
      rcases hs1 with rfl | rfl
      · exact ⟨false, by simp [chiT, hxdef]⟩
      · exact ⟨true, by simp [chiT, hxdef, hdim]⟩
    · obtain ⟨hzi, -⟩ := hz i hi
      have hsq := hzsq i hi
      have : (z i - R.N X X i) * (z i + R.N X X i) = 0 := by linear_combination hsq
      rcases mul_eq_zero.mp this with h7 | h7
      · refine ⟨false, ?_⟩
        simp only [chiT, if_neg hi, hzi]
        have : z i = R.N X X i := by omega
        rw [this]; push_cast; rfl
      · refine ⟨true, ?_⟩
        simp only [chiT, if_neg hi, hdim, hzi]
        have : z i = -(R.N X X i : ℤ) := by omega
        rw [this]; push_cast; ring

/-- The original existence statement, obtained from the supplied-pivotalization theorem. -/
theorem FusionRealization.exists_positive_lift (E : FusionRealization R) (F : FPDim R)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (hκpos' : 0 < R.rankOneKappa X) :
    ∃ Pd : PivData R, ∃ y : ℂ, y ∉ Set.range (algebraMap ℚ ℂ) ∧
      y ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * y ∧
      ∀ i, ∃ b : Bool, Pd.E'.dimS (i, b) = chiT R X y i := by
  obtain ⟨Pd⟩ := E.nonempty_pivData
  exact ⟨Pd, Pd.exists_positive_lift F h hirr hκpos'⟩

end AutoTQFT
