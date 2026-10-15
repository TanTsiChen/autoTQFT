import Mathlib

/-!
# The character argument behind Izumi's representation theorem (abstract form)

Let `K` be a finite set of size `N` with a binary operation `μ` such that every left
translation `μ e` is injective, and a unit `u`. Suppose given scalars `χ h c` (`h, c ∈ K`) and
endomorphisms `U c` of a finite-dimensional complex space `V` such that

* `χ h e · χ h c = χ h (μ e c)`, `χ h c ≠ 0`, `χ h u = 1`;
* `U c ∘ U e = U (μ e c)`;
* (**the character identity**) `∑_h χ h c + d · Tr (U c) = d² δ_{c,u}`,

where `d² = N + κ d` and `d` is irrational. Then (`izumi_abstract`):

* `h ↦ χ h` is injective and `Tr` of the `χ_{h₀}`-isotypic projection of `U` is `κ / N`
  (`izumi_multiplicities`);
* `μ` is commutative (`izumi_comm`).

This is the spherical form of Izumi's argument: the `χ h` are the scalars by which the
"conjugation" `γ_c : X ⊗ X → X ⊗ X` acts on the lines `Hom(h, X ⊗ X)`, and `U c` its action on
`Hom(X, X ⊗ X)`.
-/

namespace AutoTQFT

namespace AbstractIzumi

open Finset

variable {K : Type} [Fintype K] [DecidableEq K] (μ : K → K → K) (u : K)
  (χ : K → K → ℂ) {V : Type} [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V]
  (U : K → V →ₗ[ℂ] V)

/-- Reindexing a sum along an injective left translation. -/
theorem sum_comp_mul (hinj : ∀ e, Function.Injective (μ e)) {M : Type*} [AddCommMonoid M]
    (f : K → M) (e : K) : ∑ c, f (μ e c) = ∑ c, f c :=
  Function.Bijective.sum_comp ((hinj e).bijective_of_finite) f

/-- **Orthogonality of the `χ`'s.** -/
theorem sum_div (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0) (h h₀ : K) :
    ∑ c, χ h c / χ h₀ c = if χ h = χ h₀ then (Fintype.card K : ℂ) else 0 := by
  split_ifs with hχ
  · rw [hχ]
    simp [div_self (hne _ _)]
  · obtain ⟨e, he⟩ : ∃ e, χ h e ≠ χ h₀ e := by
      by_contra hc
      push Not at hc
      exact hχ (funext hc)
    set ψ : K → ℂ := fun c => χ h c / χ h₀ c with hψ
    have hψmul : ∀ c, ψ e * ψ c = ψ (μ e c) := by
      intro c
      simp only [hψ, ← hmul]
      field_simp [hne h₀ e, hne h₀ c]
    have hψe : ψ e ≠ 1 := by
      intro h1
      apply he
      have := hne h₀ e
      simp only [hψ] at h1
      field_simp at h1
      exact h1
    have hsum : ψ e * ∑ c, ψ c = ∑ c, ψ c := by
      rw [Finset.mul_sum]
      simp only [hψmul]
      exact sum_comp_mul μ hinj ψ e
    have : (ψ e - 1) * ∑ c, ψ c = 0 := by rw [sub_mul, hsum, one_mul, sub_self]
    exact (mul_eq_zero.mp this).resolve_left (sub_ne_zero.mpr hψe)

/-- The `χ_{h₀}`-isotypic projection `P = N⁻¹ ∑_c χ h₀ c⁻¹ U c` is idempotent. -/
theorem proj_idem (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) (h₀ : K) :
    IsIdempotentElem ((Fintype.card K : ℂ)⁻¹ • ∑ c, (χ h₀ c)⁻¹ • U c) := by
  have hN : (Fintype.card K : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨h₀⟩
    exact_mod_cast Fintype.card_ne_zero
  unfold IsIdempotentElem
  set Q : Module.End ℂ V := ∑ c, (χ h₀ c)⁻¹ • U c with hQ
  have key : Q * Q = (Fintype.card K : ℂ) • Q := by
    rw [hQ, Finset.sum_mul_sum, Finset.sum_comm]
    have : ∀ e : K, ∑ c, ((χ h₀ c)⁻¹ • U c) * ((χ h₀ e)⁻¹ • U e) =
        ∑ c, (χ h₀ c)⁻¹ • U c := by
      intro e
      have h1 : ∀ c, ((χ h₀ c)⁻¹ • U c) * ((χ h₀ e)⁻¹ • U e) = (χ h₀ (μ e c))⁻¹ • U (μ e c) := by
        intro c
        rw [smul_mul_smul_comm, Module.End.mul_eq_comp, hU e c, ← hmul, mul_inv, mul_comm]
      simp_rw [h1]
      exact sum_comp_mul μ hinj (fun m => (χ h₀ m)⁻¹ • U m) e
    simp_rw [this]
    rw [Finset.sum_const, Finset.card_univ, ← Nat.cast_smul_eq_nsmul ℂ]
  rw [smul_mul_smul_comm, key, smul_smul]
  congr 1
  field_simp

/-- The trace of an idempotent endomorphism is a natural number. -/
theorem trace_idem_nat {P : V →ₗ[ℂ] V} (hP : IsIdempotentElem P) :
    ∃ b : ℕ, LinearMap.trace ℂ V P = b :=
  ⟨Module.finrank ℂ (LinearMap.range P), (LinearMap.IsIdempotentElem.isProj_range P hP).trace⟩

variable {μ u χ U}

/-- **Multiplicities.** Under the hypotheses of the character identity, every `χ_{h₀}`
occurs exactly once among the `χ_h`. -/
theorem izumi_multiplicities (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {d : ℂ} {κ : ℕ}
    (hd : d ^ 2 = (Fintype.card K : ℂ) + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (hid : ∀ c, ∑ h, χ h c + d * LinearMap.trace ℂ V (U c) = if c = u then d ^ 2 else 0)
    (h₀ : K) : (univ.filter fun h => χ h = χ h₀).card = 1 := by
  set N := Fintype.card K with hNdef
  have hN : (N : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨h₀⟩
    exact_mod_cast Fintype.card_ne_zero
  -- average the identity against `χ h₀⁻¹`
  have havg : ∑ c, (χ h₀ c)⁻¹ * (∑ h, χ h c + d * LinearMap.trace ℂ V (U c)) = d ^ 2 := by
    simp_rw [hid]
    rw [Finset.sum_eq_single u]
    · rw [if_pos rfl, hu, inv_one, one_mul]
    · intro c _ hc; rw [if_neg hc, mul_zero]
    · simp
  have hsplit : ∑ c, (χ h₀ c)⁻¹ * (∑ h, χ h c + d * LinearMap.trace ℂ V (U c)) =
      ∑ h, (∑ c, χ h c / χ h₀ c) +
        d * LinearMap.trace ℂ V (∑ c, (χ h₀ c)⁻¹ • U c) := by
    simp_rw [mul_add, Finset.sum_add_distrib, map_sum, map_smul, smul_eq_mul, Finset.mul_sum]
    congr 1
    · rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun h _ => Finset.sum_congr rfl fun c _ => ?_
      rw [div_eq_inv_mul]
    · refine Finset.sum_congr rfl fun c _ => ?_
      ring
  rw [hsplit] at havg
  simp_rw [sum_div μ χ hinj hmul hne _ h₀] at havg
  rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul] at havg
  obtain ⟨b, hb⟩ := trace_idem_nat (proj_idem μ χ U hinj hmul hne hU h₀)
  rw [map_smul, smul_eq_mul] at hb
  have htr : LinearMap.trace ℂ V (∑ c, (χ h₀ c)⁻¹ • U c) = N * b := by
    calc LinearMap.trace ℂ V (∑ c, (χ h₀ c)⁻¹ • U c)
        = (N : ℂ) * ((N : ℂ)⁻¹ * LinearMap.trace ℂ V (∑ c, (χ h₀ c)⁻¹ • U c)) := by
          field_simp
      _ = N * b := by rw [hb]
  rw [htr] at havg
  set a := (univ.filter fun h => χ h = χ h₀).card
  -- `N a + d N b = d² = N + κ d`
  have hlin : ((N : ℂ) * (a - 1 : ℂ)) = d * ((κ : ℂ) - N * b) := by
    linear_combination havg + hd
  by_cases hb' : (κ : ℂ) - N * b = 0
  · rw [hb', mul_zero, mul_eq_zero] at hlin
    rcases hlin with h1 | h1
    · exact absurd h1 hN
    · have : (a : ℂ) = 1 := by linear_combination h1
      exact_mod_cast this
  · exfalso
    apply hirr
    refine ⟨(N * (a - 1) : ℚ) / ((κ : ℚ) - N * b), ?_⟩
    rw [eq_ratCast]
    push_cast
    rw [div_eq_iff hb']
    linear_combination hlin

/-- **Commutativity** (Izumi's representation theorem, spherical form). -/
theorem izumi_comm (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {d : ℂ} {κ : ℕ}
    (hd : d ^ 2 = (Fintype.card K : ℂ) + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (hid : ∀ c, ∑ h, χ h c + d * LinearMap.trace ℂ V (U c) = if c = u then d ^ 2 else 0)
    (a b : K) : μ a b = μ b a := by
  classical
  set N := Fintype.card K
  have hN : (N : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨a⟩
    exact_mod_cast Fintype.card_ne_zero
  -- injectivity of `h ↦ χ h`
  have hinjχ : ∀ h h₀, χ h = χ h₀ → h = h₀ := by
    intro h h₀ hh
    have h1 := izumi_multiplicities hinj hmul hne hu hU hd hirr hid h₀
    rw [Finset.card_eq_one] at h1
    obtain ⟨x, hx⟩ := h1
    have hh0 : h₀ ∈ univ.filter fun h => χ h = χ h₀ := by simp
    have hhh : h ∈ univ.filter fun h => χ h = χ h₀ := by simp [hh]
    rw [hx] at hh0 hhh
    simp only [Finset.mem_singleton] at hh0 hhh
    rw [hhh, hh0]
  -- the character table and its inverse
  let M : Matrix K K ℂ := Matrix.of fun h c => χ h c
  let B : Matrix K K ℂ := Matrix.of fun c h => (N : ℂ)⁻¹ * (χ h c)⁻¹
  have hMB : M * B = 1 := by
    ext h h'
    rw [Matrix.mul_apply, Matrix.one_apply]
    simp only [M, B, Matrix.of_apply]
    have := sum_div μ χ hinj hmul hne h h'
    have hrw : ∑ c, χ h c * ((N : ℂ)⁻¹ * (χ h' c)⁻¹) = (N : ℂ)⁻¹ * ∑ c, χ h c / χ h' c := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [div_eq_mul_inv]; ring
    rw [hrw, this]
    by_cases hhh : h = h'
    · subst hhh
      rw [if_pos rfl, if_pos rfl]
      exact inv_mul_cancel₀ hN
    · rw [if_neg (fun hc => hhh (hinjχ h h' hc)), if_neg hhh, mul_zero]
  have hBM : B * M = 1 := mul_eq_one_comm.mp hMB
  have hentry := congrFun (congrFun hBM (μ a b)) (μ b a)
  rw [Matrix.mul_apply, Matrix.one_apply] at hentry
  simp only [M, B, Matrix.of_apply] at hentry
  have hcol : ∀ h, χ h (μ a b) = χ h (μ b a) := by
    intro h
    rw [← hmul, ← hmul, mul_comm]
  simp_rw [hcol] at hentry
  have : ∑ h, (N : ℂ)⁻¹ * (χ h (μ b a))⁻¹ * χ h (μ b a) = 1 := by
    simp_rw [mul_assoc, inv_mul_cancel₀ (hne _ _), mul_one]
    rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_inv_cancel₀ hN]
  rw [this] at hentry
  by_contra hab
  rw [if_neg hab] at hentry
  exact one_ne_zero hentry

/-- **Column orthogonality** of the characters `χ_h` (from the multiplicity-one statement). -/
theorem izumi_orth (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {d : ℂ} {κ : ℕ}
    (hd : d ^ 2 = (Fintype.card K : ℂ) + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (hid : ∀ c, ∑ h, χ h c + d * LinearMap.trace ℂ V (U c) = if c = u then d ^ 2 else 0)
    (c c' : K) :
    ∑ h, (Fintype.card K : ℂ)⁻¹ * (χ h c)⁻¹ * χ h c' = if c = c' then 1 else 0 := by
  classical
  set N := Fintype.card K
  have hN : (N : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨c⟩
    exact_mod_cast Fintype.card_ne_zero
  have hinjχ : ∀ h h₀, χ h = χ h₀ → h = h₀ := by
    intro h h₀ hh
    have h1 := izumi_multiplicities hinj hmul hne hu hU hd hirr hid h₀
    rw [Finset.card_eq_one] at h1
    obtain ⟨x, hx⟩ := h1
    have hh0 : h₀ ∈ univ.filter fun h => χ h = χ h₀ := by simp
    have hhh : h ∈ univ.filter fun h => χ h = χ h₀ := by simp [hh]
    rw [hx] at hh0 hhh
    simp only [Finset.mem_singleton] at hh0 hhh
    rw [hhh, hh0]
  let M : Matrix K K ℂ := Matrix.of fun h c => χ h c
  let B : Matrix K K ℂ := Matrix.of fun c h => (N : ℂ)⁻¹ * (χ h c)⁻¹
  have hMB : M * B = 1 := by
    ext h h'
    rw [Matrix.mul_apply, Matrix.one_apply]
    simp only [M, B, Matrix.of_apply]
    have := sum_div μ χ hinj hmul hne h h'
    have hrw : ∑ c, χ h c * ((N : ℂ)⁻¹ * (χ h' c)⁻¹) = (N : ℂ)⁻¹ * ∑ c, χ h c / χ h' c := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [div_eq_mul_inv]; ring
    rw [hrw, this]
    by_cases hhh : h = h'
    · subst hhh
      simp only [↓reduceIte]
      exact inv_mul_cancel₀ hN
    · simp only [show ¬ (χ h = χ h') from fun hc => hhh (hinjχ h h' hc), hhh, ↓reduceIte,
        mul_zero]
  have hBM : B * M = 1 := mul_eq_one_comm.mp hMB
  have hentry := congrFun (congrFun hBM c) c'
  rw [Matrix.mul_apply, Matrix.one_apply] at hentry
  simpa only [M, B, Matrix.of_apply] using hentry

/-- **`A ≅ reg`**: `∑_h χ_h(c) = N δ_{c,1}`. -/
theorem izumi_column (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {d : ℂ} {κ : ℕ}
    (hd : d ^ 2 = (Fintype.card K : ℂ) + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (hid : ∀ c, ∑ h, χ h c + d * LinearMap.trace ℂ V (U c) = if c = u then d ^ 2 else 0)
    (c : K) : ∑ h, χ h c = if c = u then (Fintype.card K : ℂ) else 0 := by
  have hN : (Fintype.card K : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨c⟩
    exact_mod_cast Fintype.card_ne_zero
  have h1 := izumi_orth hinj hmul hne hu hU hd hirr hid u c
  simp only [hu, inv_one, mul_one, ← Finset.mul_sum] at h1
  have h2 : ∑ h, χ h c = (Fintype.card K : ℂ) * (if u = c then 1 else 0) := by
    rw [← h1, ← mul_assoc, mul_inv_cancel₀ hN, one_mul]
  rw [h2]
  by_cases hc : c = u
  · subst hc; simp
  · simp [hc, Ne.symm hc]

/-- **`T ≅ (κ/N) reg`**: `tr U(c) = κ δ_{c,1}`. -/
theorem izumi_trace (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {d : ℂ} {κ : ℕ}
    (hd : d ^ 2 = (Fintype.card K : ℂ) + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (hid : ∀ c, ∑ h, χ h c + d * LinearMap.trace ℂ V (U c) = if c = u then d ^ 2 else 0)
    (c : K) : LinearMap.trace ℂ V (U c) = if c = u then (κ : ℂ) else 0 := by
  have hd0 : d ≠ 0 := fun h0 => hirr ⟨0, by rw [h0, map_zero]⟩
  have h1 := hid c
  rw [izumi_column hinj hmul hne hu hU hd hirr hid c] at h1
  apply mul_left_cancel₀ hd0
  by_cases hc : c = u
  · simp only [hc, ↓reduceIte] at h1 ⊢
    linear_combination h1 + hd
  · simp only [hc, ↓reduceIte, zero_add, mul_zero] at h1 ⊢
    exact h1

/-- **Divisibility** `N ∣ κ`: the multiplicity space is `(κ/N)` copies of the regular
representation. -/
theorem izumi_dvd (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {d : ℂ} {κ : ℕ}
    (hd : d ^ 2 = (Fintype.card K : ℂ) + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (hid : ∀ c, ∑ h, χ h c + d * LinearMap.trace ℂ V (U c) = if c = u then d ^ 2 else 0) :
    Fintype.card K ∣ κ := by
  have hN : (Fintype.card K : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨u⟩
    exact_mod_cast Fintype.card_ne_zero
  obtain ⟨b, hb⟩ := trace_idem_nat (proj_idem μ χ U hinj hmul hne hU u)
  rw [map_smul, smul_eq_mul, map_sum] at hb
  simp only [map_smul, smul_eq_mul, izumi_trace hinj hmul hne hu hU hd hirr hid, mul_ite,
    mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, hu, inv_one, one_mul] at hb
  refine ⟨b, ?_⟩
  have : (κ : ℂ) = (Fintype.card K : ℂ) * b := by
    rw [← hb]; field_simp
  exact_mod_cast this

end AbstractIzumi

end AutoTQFT
