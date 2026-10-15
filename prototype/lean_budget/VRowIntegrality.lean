import GaloisCentre

/-!
# Verlinde integrality of the `V`-row (constraint 2 of the pure-`X` programme)

Let `E` be a spherical realization of a rank-one extension with irrational `x = dim X` and
`κ = N k`. Let `τ` be an automorphism of the algebraic numbers with `τ x = κ - x`, and let `π`
be the Galois permutation of the simples of the centre attached to `τ`
(`exists_galois_perm_om`). The simple `V' = π 𝟙` has dimension `±(1 + k x)` (because
`D = (1 + k x) τ(D)`), and Galois symmetry gives its whole `S`-row:
`S_{V', Z} = ±(1 + k x) τ(dim Z)`.

The eigenvalue `S_{Z, V'} / dim Z` of the fusion matrix of `V'` on the character of `Z` is an
algebraic integer (`isIntegral_of_isCharacter`). It equals `±(1 + k x) τ(α) / α` with
`α = dim Z = a + b x`, so its trace `λ + τ λ = ± T / Nm(α)` is a rational algebraic integer.
Here `Nm(α) = a² + κ a b - N b²` and `T = (2 + k² N) a² - 2 κ a b + 2 N b²`.

`vRow_norm_dvd`: **for every simple `Z` of the centre, with `a = a_Z`, `b = b_Z`,
`a² + N k a b - N b²` divides `(4 + k² N) a²`.**

For pure-`X` simples (`a = 0`) this is automatic. For `a > 0` it forces the ideal `(a + b x)`
to be Galois-stable, which singles out very few values of `b ∈ [0, k a]`. For example, for
`(N, k) = (361, 4)` and `a = 1` only `b ∈ {0, 2, 4}` survive (`b = 1, 3` give `1084 ∤ 5780`).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- A rational number that is an algebraic integer in `QBar` is an integer. -/
theorem rat_eq_int_of_isIntegral_QBar (q : ℚ) (h : IsIntegral ℤ (q : QBar)) :
    ∃ z : ℤ, q = z := by
  have h' : IsIntegral ℤ q := by
    have := (isIntegral_algHom_iff ((Algebra.ofId ℚ QBar).restrictScalars ℤ)
      (RingHom.injective (algebraMap ℚ QBar)) (x := q)).mp
    apply this
    simpa using h
  obtain ⟨y, hy⟩ := IsIntegrallyClosed.isIntegral_iff.mp h'
  exact ⟨y, by simpa using hy.symm⟩

/-- Integrality transfers from `ℂ` to the subfield `QBar`. -/
theorem isIntegral_QBar_of_complex {z : QBar} (h : IsIntegral ℤ (z : ℂ)) : IsIntegral ℤ z := by
  have := (isIntegral_algHom_iff ((QBar.val).restrictScalars ℤ)
    Subtype.val_injective (x := z)).mp
  exact this h

/-- The trace polynomial identity behind `vRow_norm_dvd`. -/
theorem vRow_trace_identity {K : Type*} [Field K] (x : K) (N k a b : K)
    (hx : x ^ 2 = N + N * k * x) :
    (1 + k * x) * (a + b * (N * k - x)) ^ 2 + (1 + k * (N * k - x)) * (a + b * x) ^ 2 =
      (2 + k ^ 2 * N) * a ^ 2 - 2 * (N * k) * a * b + 2 * N * b ^ 2 := by
  linear_combination (2 * b ^ 2 - k * (N * k) * b ^ 2 - 4 * k * a * b) * hx

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- **Verlinde integrality of the `V`-row.** For every simple object `Z` of the Drinfeld centre
of a spherical realization of a rank-one extension with irrational `dim X` and `κ = N k`,
`a_Z² + N k a_Z b_Z - N b_Z²` divides `(4 + k² N) a_Z²`. -/
theorem vRow_norm_dvd {X : ι} (h : R.IsRankOneExtension X)
    (hx : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (Z : Center E.C) (hZ : Simple Z) :
    ((E.aZ X Z : ℤ) ^ 2 + (R.rankOneN X : ℤ) * k * E.aZ X Z * E.bZ X Z -
        (R.rankOneN X : ℤ) * (E.bZ X Z : ℤ) ^ 2) ∣
      (4 + (k : ℤ) ^ 2 * R.rankOneN X) * (E.aZ X Z : ℤ) ^ 2 := by
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  obtain ⟨i, ⟨eZ⟩⟩ := hcomplete Z hZ
  rw [E.aZ_congr X eZ, E.bZ_congr X eZ]
  obtain ⟨u, ⟨e⟩⟩ := hcomplete _ E.centre_unit_simple
  set N := R.rankOneN X
  set κ := R.rankOneKappa X
  set x := E.dimS X
  have hxq : x ^ 2 = N + κ * x := E.dimS_X_quadratic h
  obtain ⟨hmem, hgal⟩ := E.exists_galois_perm_om hsimple hirr hcomplete
  obtain ⟨hxmem, τ, hτx⟩ := exists_galois_swap x N κ hxq hx
  obtain ⟨π, -, hπom⟩ := hgal τ
  set xA : QBar := ⟨x, hxmem⟩
  have hxA : xA ^ 2 = N + κ * xA := Subtype.ext (by simpa using hxq)
  let ΩA : Fin n → Fin n → QBar := fun k l => ⟨_, hmem k l⟩
  have hτΩ : ∀ k l, τ (ΩA k l) = ΩA (π k) l := fun k l => hπom k l _ _
  set a : ℕ := E.aZ X (Zs i)
  set b : ℕ := E.bZ X (Zs i)
  have hκ : (κ : QBar) = (N : QBar) * k := by simp only [κ, N, hk]; push_cast; ring
  have hxA' : xA ^ 2 = N + N * k * xA := by rw [hxA, hκ]
  -- dimensions in `QBar`
  have hdim : ∀ l, ΩA u l = (E.aZ X (Zs l) : QBar) + (E.bZ X (Zs l) : QBar) * xA := by
    intro l
    apply Subtype.ext
    change E.om (Zs u) (Zs l) = _
    rw [← E.dZ_eq_om_unit hsimple hirr hcomplete e, E.dZ_eq_aZ_add X h]
    simp [xA]
    try exact Or.inl rfl
  have hdu : ΩA u u = 1 := by
    apply Subtype.ext
    change E.om (Zs u) (Zs u) = 1
    rw [← E.dZ_eq_om_unit hsimple hirr hcomplete e, E.dZ_of_iso_unit e.symm]
  have hdne : ∀ l, ΩA u l ≠ 0 := by
    intro l h0
    apply E.dZ_list_ne_zero hsimple hirr hcomplete l
    rw [E.dZ_eq_om_unit hsimple hirr hcomplete e]
    exact congrArg Subtype.val h0
  -- orthogonality and the dimension of `π 𝟙`
  let c : Fin n → Fin n → ℕ := fun l m => finrank ℂ ((ᘁ(Zs l) : Center E.C) ⟶ Zs m)
  let G : Fin n → QBar := fun k => ∑ l, (∑ m, (c l m : QBar) * ΩA k m) * ΩA k l
  have hτG : ∀ k, τ (G k) = G (π k) := by
    intro k
    simp only [G, map_sum, map_mul, map_natCast, hτΩ]
  set DA : QBar := (N : QBar) + xA ^ 2
  have hDA : (DA : ℂ) = ∑ i, E.dimS i ^ 2 := by
    rw [E.dimS_sq_sum_rankOne h]
    simp [DA, xA]
    try rfl
  have hDA0 : DA ≠ 0 := by
    intro h0
    apply E.globalDim_ne_zero'
    rw [← hDA, h0]
    rfl
  have hOrth : ∀ k, (ΩA u k) ^ 2 * G k = DA ^ 2 := by
    intro k
    apply Subtype.ext
    have h1 := E.orth_om hsimple hirr hcomplete k
    rw [E.dZ_eq_om_unit hsimple hirr hcomplete e, ← hDA] at h1
    simpa [G, ΩA, c] using h1
  set D' : QBar := (N : QBar) + ((κ : QBar) - xA) ^ 2
  have hτD : τ DA = D' := by simp only [DA, D', map_add, map_pow, map_natCast, hτx]
  have hD'0 : D' ≠ 0 := by
    rw [← hτD]
    exact (map_ne_zero τ).mpr hDA0
  have hDD : DA = (1 + k * xA) * D' := by
    simp only [DA, D']
    rw [hκ] at hxA ⊢
    linear_combination (-(k : QBar) * xA + N * k ^ 2) * hxA
  have hGπ : G (π u) = D' ^ 2 := by
    have h1 := congrArg τ (hOrth u)
    rw [hdu, one_pow, one_mul, map_pow, hτG, hτD] at h1
    exact h1
  have hVsq : (ΩA u (π u)) ^ 2 = (1 + k * xA) ^ 2 := by
    have h2 := hOrth (π u)
    rw [hGπ, hDD, mul_pow] at h2
    exact mul_right_cancel₀ (pow_ne_zero 2 hD'0) h2
  obtain ⟨ε, hε, hV⟩ : ∃ ε : ℤ, (ε = 1 ∨ ε = -1) ∧ ΩA u (π u) = ε * (1 + k * xA) := by
    have : (ΩA u (π u) - (1 + k * xA)) * (ΩA u (π u) + (1 + k * xA)) = 0 := by
      linear_combination hVsq
    rcases mul_eq_zero.mp this with h0 | h0
    · exact ⟨1, Or.inl rfl, by push_cast; linear_combination h0⟩
    · exact ⟨-1, Or.inr rfl, by push_cast; linear_combination h0⟩
  -- the eigenvalue `λ = S(Z_i, π 𝟙) / dim Z_i`
  set lam : QBar := ΩA i (π u)
  have hlamC : IsIntegral ℤ (lam : ℂ) :=
    isIntegral_of_isCharacter (E.fusZ Zs) u _ (E.om_isCharacter hsimple hirr hcomplete e i)
      (π u)
  have hlam : IsIntegral ℤ lam := isIntegral_QBar_of_complex hlamC
  set α : QBar := (a : QBar) + (b : QBar) * xA
  set α' : QBar := (a : QBar) + (b : QBar) * ((N : QBar) * k - xA)
  have hα : ΩA u i = α := hdim i
  have hτα : τ α = α' := by
    simp only [α, α', map_add, map_mul, map_natCast, hτx, hκ]
  have hα0 : α ≠ 0 := hα ▸ hdne i
  have hα'0 : α' ≠ 0 := by rw [← hτα]; exact (map_ne_zero τ).mpr hα0
  -- `λ α = ε (1 + k x) α'` from the symmetry of the S-matrix
  have hrel : lam * α = (ε : QBar) * (1 + k * xA) * α' := by
    have hs := E.sE_symm (Zs i) (Zs (π u))
    rw [E.sE_eq_om _ _ (hsimple i), E.sE_eq_om _ _ (hsimple (π u)),
      E.dZ_eq_om_unit hsimple hirr hcomplete e, E.dZ_eq_om_unit hsimple hirr hcomplete e] at hs
    have hs' : lam * ΩA u i = ΩA (π u) i * ΩA u (π u) := Subtype.ext (by simpa using hs)
    rw [← hα, hs', ← hτΩ, hα, hτα, hV]
    ring
  have hrel' : τ lam * α' = (ε : QBar) * (1 + k * ((N : QBar) * k - xA)) * α := by
    have := congrArg τ hrel
    simp only [map_mul, map_add, map_intCast, map_natCast, map_one, hτα, hτx, hκ] at this
    rw [this]
    have hτα' : τ α' = α := by
      simp only [α, α', map_add, map_mul, map_natCast, map_sub, hτx, hκ]
      ring
    rw [hτα']
  -- the trace `λ + τ λ` is rational
  set Nm : ℤ := (a : ℤ) ^ 2 + (N : ℤ) * k * a * b - (N : ℤ) * (b : ℤ) ^ 2
  set T : ℤ := (2 + (k : ℤ) ^ 2 * N) * (a : ℤ) ^ 2 - 2 * ((N : ℤ) * k) * a * b +
    2 * (N : ℤ) * (b : ℤ) ^ 2
  have hNm : α * α' = (Nm : QBar) := by
    simp only [α, α', Nm]
    push_cast
    linear_combination (-(b : QBar) ^ 2) * hxA'
  have hNm0 : (Nm : QBar) ≠ 0 := by rw [← hNm]; exact mul_ne_zero hα0 hα'0
  have htr : (lam + τ lam) * (Nm : QBar) = (ε : QBar) * T := by
    rw [← hNm]
    have hid := vRow_trace_identity xA (N : QBar) (k : QBar) (a : QBar) (b : QBar) hxA'
    have e1 : (lam + τ lam) * (α * α') = (lam * α) * α' + (τ lam * α') * α := by ring
    rw [e1, hrel, hrel']
    simp only [T]
    push_cast
    rw [← hid]
    simp only [α, α']
    ring
  have hint : IsIntegral ℤ (lam + τ lam) :=
    hlam.add (hlam.map (τ.toAlgHom.restrictScalars ℤ))
  have hq : lam + τ lam = (((ε * T : ℤ) : ℚ) / (Nm : ℚ) : ℚ) := by
    have : ((((ε * T : ℤ) : ℚ) / (Nm : ℚ) : ℚ) : QBar) = (ε : QBar) * T / Nm := by
      push_cast; ring
    rw [this, eq_div_iff hNm0, htr]
  obtain ⟨z, hz⟩ := rat_eq_int_of_isIntegral_QBar _ (hq ▸ hint)
  have hNmQ : (Nm : ℚ) ≠ 0 := by exact_mod_cast (fun h0 => hNm0 (by exact_mod_cast h0))
  rw [div_eq_iff hNmQ] at hz
  have hz' : ε * T = z * Nm := by exact_mod_cast hz
  have hdvdT : Nm ∣ T := by
    have h1 : Nm ∣ ε * T := ⟨z, by rw [hz']; ring⟩
    rcases hε with rfl | rfl
    · simpa using h1
    · simpa using h1
  have hsum : (4 + (k : ℤ) ^ 2 * N) * (a : ℤ) ^ 2 = T + 2 * Nm := by
    simp only [T, Nm]; ring
  rw [hsum]
  exact dvd_add hdvdT (dvd_mul_left _ _)

end SphericalRealization

end AutoTQFT
