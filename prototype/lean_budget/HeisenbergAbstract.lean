import AbstractIzumi

/-!
# The Heisenberg compression `T ≅ ℂ^K ⊗ E` (abstract linear algebra)

Let `K` be a finite set with a commutative operation `μ` (left translations injective, unit `u`),
`χ h` (`h ∈ K`) a family of pairwise distinct characters of `(K, μ)` which is complete in the
sense of the column relation `∑_h χ_h(c)⁻¹ = |K| δ_{c,u}`, and `U` a representation of `(K, μ)` on
a finite-dimensional complex space `V` whose character is `|K| k · δ_{c,u}`.

**Theorem** (`heisenberg_basis`). There is a basis `f` of `V` indexed by `K × Fin k` on which `U`
acts by the regular shift in the first factor and trivially on the second:
`U c (f (x, r)) = f (μ x c, r)`.

So `V ≅ ℂ^K ⊗ E` with `dim E = k` and `U ≅ reg ⊗ 1_E`. The basis is
`f (x, r) = ∑_h χ_h(x) b_h(r)`, where `b_h` is a basis of the `χ_h`-isotypic component
`range P_h`, `P_h = |K|⁻¹ ∑_c χ_h(c)⁻¹ U c`, which has dimension `k`. No inner product is used.
-/

namespace AutoTQFT

namespace HeisenbergAbstract

open Finset

variable {K : Type} [Fintype K] [DecidableEq K] {μ : K → K → K} {u : K}
  {χ : K → K → ℂ} {V : Type} [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V]
  {U : K → V →ₗ[ℂ] V}

/-- The isotypic projection `P_h = |K|⁻¹ ∑_c χ_h(c)⁻¹ U c`. -/
noncomputable def proj (χ : K → K → ℂ) (U : K → V →ₗ[ℂ] V) (h : K) : V →ₗ[ℂ] V :=
  (Fintype.card K : ℂ)⁻¹ • ∑ c, (χ h c)⁻¹ • U c

omit [FiniteDimensional ℂ V] in
theorem U_comp_proj (hinj : ∀ e, Function.Injective (μ e)) (hcomm : ∀ a b, μ a b = μ b a)
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) (h c : K) :
    U c ∘ₗ proj χ U h = χ h c • proj χ U h := by
  unfold proj
  rw [LinearMap.comp_smul, show U c ∘ₗ (∑ e, (χ h e)⁻¹ • U e) =
    ∑ e, U c ∘ₗ ((χ h e)⁻¹ • U e) from by ext v; simp, smul_comm]
  congr 1
  have h1 : ∀ e, U c ∘ₗ ((χ h e)⁻¹ • U e) = χ h c • ((χ h (μ c e))⁻¹ • U (μ c e)) := by
    intro e
    rw [LinearMap.comp_smul, hU, hcomm e c, smul_smul, ← hmul h c e]
    congr 1
    field_simp [hne h c, hne h e]
  simp_rw [h1, ← Finset.smul_sum]
  congr 1
  exact AbstractIzumi.sum_comp_mul μ hinj (fun m => (χ h m)⁻¹ • U m) c

omit [FiniteDimensional ℂ V] in
theorem apply_of_mem_range (hinj : ∀ e, Function.Injective (μ e)) (hcomm : ∀ a b, μ a b = μ b a)
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) (h c : K) {v : V}
    (hv : v ∈ LinearMap.range (proj χ U h)) : U c v = χ h c • v := by
  obtain ⟨w, rfl⟩ := hv
  have := congrArg (fun F : V →ₗ[ℂ] V => F w) (U_comp_proj hinj hcomm hmul hne hU h c)
  simpa using this

omit [FiniteDimensional ℂ V] in
theorem trace_proj (hu : ∀ h, χ h u = 1) {k : ℕ}
    (htr : ∀ c, LinearMap.trace ℂ V (U c) =
      if c = u then ((Fintype.card K : ℂ) * k) else 0) (h : K) :
    LinearMap.trace ℂ V (proj χ U h) = k := by
  have hN : (Fintype.card K : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨h⟩
    exact_mod_cast Fintype.card_ne_zero
  unfold proj
  simp only [map_smul, map_sum, smul_eq_mul, htr, mul_ite, mul_zero]
  rw [Finset.sum_ite_eq' univ u]
  simp only [Finset.mem_univ, ↓reduceIte]
  rw [hu, inv_one, one_mul]
  field_simp

theorem finrank_range_proj (hinj : ∀ e, Function.Injective (μ e))
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) {k : ℕ}
    (htr : ∀ c, LinearMap.trace ℂ V (U c) =
      if c = u then ((Fintype.card K : ℂ) * k) else 0) (h : K) :
    Module.finrank ℂ (LinearMap.range (proj χ U h)) = k := by
  have hP := AbstractIzumi.proj_idem μ χ U hinj hmul hne hU h
  have h1 := (LinearMap.IsIdempotentElem.isProj_range _ hP).trace
  have h2 := trace_proj (V := V) (U := U) (χ := χ) hu htr h
  unfold proj at h2
  rw [h1] at h2
  exact_mod_cast h2

omit [FiniteDimensional ℂ V] in
theorem sum_proj (horth : ∀ c, ∑ h, (χ h c)⁻¹ = if c = u then (Fintype.card K : ℂ) else 0)
    (hUu : U u = LinearMap.id) : ∑ h, proj χ U h = LinearMap.id := by
  have hN : (Fintype.card K : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨u⟩
    exact_mod_cast Fintype.card_ne_zero
  unfold proj
  rw [← Finset.smul_sum, Finset.sum_comm]
  simp_rw [← Finset.sum_smul, horth, ite_smul, zero_smul]
  rw [Finset.sum_ite_eq' univ u]
  simp only [Finset.mem_univ, ↓reduceIte]
  rw [hUu, smul_smul, inv_mul_cancel₀ hN,
    one_smul]

/-- **The Heisenberg compression.** -/
theorem heisenberg_basis (hinj : ∀ e, Function.Injective (μ e)) (hcomm : ∀ a b, μ a b = μ b a)
    (hmul : ∀ h e c, χ h e * χ h c = χ h (μ e c)) (hne : ∀ h c, χ h c ≠ 0)
    (hu : ∀ h, χ h u = 1) (hχ : Function.Injective χ)
    (horth : ∀ c, ∑ h, (χ h c)⁻¹ = if c = u then (Fintype.card K : ℂ) else 0)
    (hU : ∀ e c, U c ∘ₗ U e = U (μ e c)) (hUu : U u = LinearMap.id) {k : ℕ}
    (htr : ∀ c, LinearMap.trace ℂ V (U c) =
      if c = u then ((Fintype.card K : ℂ) * k) else 0) :
    ∃ f : Module.Basis (K × Fin k) ℂ V, ∀ c x r, U c (f (x, r)) = f (μ x c, r) := by
  classical
  set N := Fintype.card K
  have hN : (N : ℂ) ≠ 0 := by
    have : Nonempty K := ⟨u⟩
    exact_mod_cast Fintype.card_ne_zero
  -- bases of the isotypic components
  let b : ∀ h, Module.Basis (Fin k) ℂ (LinearMap.range (proj χ U h)) := fun h =>
    Module.finBasisOfFinrankEq ℂ _ (finrank_range_proj hinj hmul hne hu hU htr h)
  let f0 : K × Fin k → V := fun p => ∑ h, χ h p.1 • (b h p.2 : V)
  have hf0 : ∀ c x r, U c (f0 (x, r)) = f0 (μ x c, r) := by
    intro c x r
    simp only [f0, map_sum, map_smul]
    refine Finset.sum_congr rfl fun h _ => ?_
    rw [apply_of_mem_range hinj hcomm hmul hne hU h c (b h r).2, smul_smul, hmul]
  -- every `b h r` lies in the span of `f0`
  have hb : ∀ h r, (b h r : V) ∈ Submodule.span ℂ (Set.range f0) := by
    intro h r
    have : (b h r : V) = (N : ℂ)⁻¹ • ∑ x, (χ h x)⁻¹ • f0 (x, r) := by
      simp only [f0, Finset.smul_sum, smul_smul]
      rw [Finset.sum_comm]
      simp_rw [← Finset.sum_smul]
      have hs : ∀ h', ∑ x, (χ h x)⁻¹ * χ h' x = if h' = h then (N : ℂ) else 0 := by
        intro h'
        have := AbstractIzumi.sum_div μ χ hinj hmul hne h' h
        simp_rw [div_eq_inv_mul] at this
        rw [this]
        by_cases hh : h' = h
        · subst hh; simp [N]
        · have hh' : χ h' ≠ χ h := fun e => hh (hχ e)
          simp only [hh, hh', ite_false]
      simp_rw [← Finset.mul_sum, hs, mul_ite, mul_zero, ite_smul, zero_smul]
      rw [Finset.sum_ite_eq' univ h]
      simp only [Finset.mem_univ, ↓reduceIte]
      rw [inv_mul_cancel₀ hN, one_smul]
    rw [this]
    exact Submodule.smul_mem _ _ (Submodule.sum_mem _ fun x _ =>
      Submodule.smul_mem _ _ (Submodule.subset_span ⟨(x, r), rfl⟩))
  have hspan : ⊤ ≤ Submodule.span ℂ (Set.range f0) := by
    intro v _
    have hv : v = ∑ h, proj χ U h v := by
      rw [← LinearMap.sum_apply, sum_proj horth hUu, LinearMap.id_apply]
    rw [hv]
    refine Submodule.sum_mem _ fun h _ => ?_
    have hmem : proj χ U h v ∈ LinearMap.range (proj χ U h) := ⟨v, rfl⟩
    have := (b h).sum_repr ⟨_, hmem⟩
    have h2 : proj χ U h v = ∑ r, (b h).repr ⟨_, hmem⟩ r • (b h r : V) := by
      have h3 := congrArg Subtype.val this
      simp only [Submodule.coe_sum, Submodule.coe_smul] at h3
      exact h3.symm
    rw [h2]
    exact Submodule.sum_mem _ fun r _ => Submodule.smul_mem _ _ (hb h r)
  have hcard : Fintype.card (K × Fin k) = Module.finrank ℂ V := by
    have := htr u
    simp only [↓reduceIte, hUu, LinearMap.trace_id] at this
    rw [Fintype.card_prod, Fintype.card_fin]
    exact_mod_cast this.symm
  refine ⟨basisOfTopLeSpanOfCardEqFinrank f0 hspan hcard, fun c x r => ?_⟩
  simp only [coe_basisOfTopLeSpanOfCardEqFinrank]
  exact hf0 c x r

end HeisenbergAbstract

end AutoTQFT
