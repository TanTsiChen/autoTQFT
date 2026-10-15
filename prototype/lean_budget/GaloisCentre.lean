import CentreCharacters
import SphericalBridge
import GaloisAlgebraic

/-!
# Galois symmetry of the centre and the action on `(a_Z, b_Z)`

Research note 2 of `BUDGET_STATUS.md`.

For a complete irredundant list `Zs` of simple objects of the Drinfeld centre of a spherical
fusion realization, the monodromy scalars `om (Zs k) (Zs l) = s(Z_k, Z_l) / dim Z_k` form an
invertible matrix whose rows are characters of the fusion ring of the centre. Hence:

* `exists_galois_perm_om` (**Galois symmetry of the S-matrix**, Coste–Gannon): every
  automorphism `τ` of the algebraic numbers `QBar ⊂ ℂ` permutes the simples,
  `τ (om Z_k Z_l) = om Z_{π k} Z_l`.
* `exists_galois_ab_perm`: for a rank-one extension with irrational `dim X`, `κ = N k`, and the
  automorphism exchanging `x = dim X` with `κ - x`, the permutation acts on the pairs
  `(a_Z, b_Z)` (where `F(Z) = ∑_c [F Z : c] c + b_Z X` and `a_Z = ∑_c d_c [F Z : c]`) by
  `(a, b) ↦ (a, k a - b)` when `a > 0`, and by `(0, b) ↦ (0, b)` otherwise.
* `bZ_le_k_mul_aZ`: consequently `b_Z ≤ k a_Z` for every simple `Z` of the centre with
  `a_Z > 0`.

The key identity is `dim(π Z)² = (D / D')² τ(dim Z)²`, from applying `τ` to the orthogonality
relation `dim Z² ∑_W om(Z, ᘁW) om(Z, W) = D²`, together with `D / D' = 1 + k x`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The `K`-weight `a_Z = ∑_{c ≠ X} d_c [F Z : c]` of an object of the centre. -/
def aZ (X : ι) (Z : Center E.C) : ℕ :=
  ∑ c : {c : ι // c ≠ X}, R.N X X c.1 * finrank ℂ (E.S c.1 ⟶ Z.1)

/-- The multiplicity `b_Z = [F Z : X]` of the distinguished simple. -/
def bZ (X : ι) (Z : Center E.C) : ℕ := finrank ℂ (E.S X ⟶ Z.1)

theorem aZ_congr (X : ι) {Z Z' : Center E.C} (e : Z ≅ Z') : E.aZ X Z = E.aZ X Z' := by
  simp only [aZ]
  refine Finset.sum_congr rfl fun c _ => ?_
  congr 1
  exact (Linear.homCongr ℂ (Iso.refl _) ((Center.forget E.C).mapIso e)).finrank_eq

theorem bZ_congr (X : ι) {Z Z' : Center E.C} (e : Z ≅ Z') : E.bZ X Z = E.bZ X Z' := by
  simp only [bZ]
  exact (Linear.homCongr ℂ (Iso.refl _) ((Center.forget E.C).mapIso e)).finrank_eq

/-- `dim Z = a_Z + b_Z · dim X` for a rank-one extension. -/
theorem dZ_eq_aZ_add (X : ι) (h : R.IsRankOneExtension X) (Z : Center E.C) :
    E.dZ Z = (E.aZ X Z : ℂ) + (E.bZ X Z : ℂ) * E.dimS X := by
  rw [dZ, sc_dimR_eq_sum, E.dimS_mult_sum_rankOne h (fun i => finrank ℂ (E.S i ⟶ Z.1))]
  simp [aZ, bZ]

/-- An object of the centre isomorphic to the unit has dimension one. -/
theorem dZ_of_iso_unit {Z : Center E.C} (e : Z ≅ 𝟙_ (Center E.C)) : E.dZ Z = 1 := by
  simp only [dZ]
  have h := dimR_congr ((Center.forget E.C).mapIso e)
  change dimR Z.1 = dimR (𝟙_ E.C) at h
  rw [h, dimR_unit, E.sc_id]

/-- The monodromy scalar with the unit is one. -/
theorem om_unit_right (Z : Center E.C) (hZ : Simple Z) (hd : E.dZ Z ≠ 0) :
    E.om Z (𝟙_ (Center E.C)) = 1 := by
  have h1 := E.sE_eq_om Z (𝟙_ _) hZ
  rw [E.sE_symm, E.sE_unit_left] at h1
  have h2 : (E.om Z (𝟙_ (Center E.C)) - 1) * E.dZ Z = 0 := by linear_combination -h1
  rcases mul_eq_zero.mp h2 with h3 | h3
  · exact sub_eq_zero.mp h3
  · exact absurd h3 hd

variable {n : ℕ} {Zs : Fin n → Center E.C}

/-- The simples of a complete irredundant list have nonzero dimension. -/
theorem dZ_list_ne_zero (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (k : Fin n) :
    E.dZ (Zs k) ≠ 0 := by
  have hS := E.centre_modular' n Zs hsimple hirr hcomplete
  have hfac : (Matrix.of fun k l => E.sE (Zs k) (Zs l)) =
      Matrix.diagonal (fun k => E.dZ (Zs k)) * Matrix.of fun k l => E.om (Zs k) (Zs l) := by
    ext k l
    simp [Matrix.diagonal_mul, E.sE_eq_om _ _ (hsimple k), mul_comm]
  rw [hfac, Matrix.det_mul, Matrix.det_diagonal] at hS
  exact Finset.prod_ne_zero_iff.mp (left_ne_zero_of_mul hS) k (Finset.mem_univ k)

/-- The fusion coefficients of the centre in the list. -/
def fusZ (Zs : Fin n → Center E.C) (l l' m : Fin n) : ℕ := finrank ℂ (Zs l ⊗ Zs l' ⟶ Zs m)

/-- **The rows of the monodromy matrix are characters** of the fusion ring of the centre. -/
theorem om_isCharacter (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    {u : Fin n} (e : 𝟙_ (Center E.C) ≅ Zs u) (k : Fin n) :
    IsCharacter (fun l l' m => (E.fusZ Zs l l' m : ℂ)) u (fun l => E.om (Zs k) (Zs l)) := by
  have hfd := E.centre_hom_finiteDimensional
  refine ⟨fun l l' => ?_, ?_⟩
  · rw [← E.om_tensor _ _ _ (hsimple k), E.om_additive hsimple hirr hcomplete _ _ (hsimple k)]
    rfl
  · have h1 := E.om_additive hsimple hirr hcomplete (Zs k) (𝟙_ (Center E.C)) (hsimple k)
    rw [E.om_unit_right _ (hsimple k) (E.dZ_list_ne_zero hsimple hirr hcomplete k)] at h1
    have hδ : ∀ m, (finrank ℂ (𝟙_ (Center E.C) ⟶ Zs m) : ℂ) = if u = m then 1 else 0 := by
      intro m
      rw [(Linear.homCongr ℂ e (Iso.refl (Zs m))).finrank_eq,
        E.finrank_hom_simple_list hsimple hirr]
      split_ifs <;> simp
    simp only [hδ, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq, Finset.mem_univ,
      ite_true] at h1
    exact h1.symm

/-- Dimensions are the character of the unit row: `dim Z_l = om(𝟙, Z_l)`. -/
theorem dZ_eq_om_unit (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    {u : Fin n} (e : 𝟙_ (Center E.C) ≅ Zs u) (l : Fin n) :
    E.dZ (Zs l) = E.om (Zs u) (Zs l) := by
  have h1 := E.sE_eq_om (Zs u) (Zs l) (hsimple u)
  have h2 := (E.om_isCharacter hsimple hirr hcomplete e l).2
  simp only at h2
  rw [E.dZ_of_iso_unit e.symm, mul_one, E.sE_symm, E.sE_eq_om _ _ (hsimple l), h2,
    one_mul] at h1
  exact h1

/-- **Orthogonality** in terms of monodromy scalars:
`dim Z_k² ∑_l om(Z_k, ᘁZ_l) om(Z_k, Z_l) = D²`, with `om(Z_k, ᘁZ_l)` expanded in the list. -/
theorem orth_om (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (k : Fin n) :
    E.dZ (Zs k) ^ 2 * ∑ l, (∑ m, (finrank ℂ ((ᘁ(Zs l) : Center E.C) ⟶ Zs m) : ℂ) * E.om (Zs k) (Zs m)) *
      E.om (Zs k) (Zs l) = (∑ i, E.dimS i ^ 2) ^ 2 := by
  rw [← E.sum_sE_dual_sE hsimple hirr hcomplete k, Finset.mul_sum]
  refine Finset.sum_congr rfl fun l _ => ?_
  rw [E.sE_eq_om _ _ (hsimple k),
    E.om_additive hsimple hirr hcomplete (Zs k) (ᘁ(Zs l)) (hsimple k), E.sE_symm (Zs l),
    E.sE_eq_om _ _ (hsimple k)]
  ring

/-- **Galois symmetry of the S-matrix of the centre** (Coste–Gannon): every automorphism of the
algebraic numbers permutes the simples, `τ (om Z_k Z_l) = om Z_{π k} Z_l`. -/
theorem exists_galois_perm_om (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    (∀ k l, E.om (Zs k) (Zs l) ∈ QBar) ∧ ∀ τ : QBar ≃ₐ[ℚ] QBar, ∃ π : Fin n → Fin n,
      Function.Bijective π ∧ ∀ k l (h1 : E.om (Zs k) (Zs l) ∈ QBar)
        (h2 : E.om (Zs (π k)) (Zs l) ∈ QBar), τ ⟨_, h1⟩ = ⟨_, h2⟩ := by
  obtain ⟨u, ⟨e⟩⟩ := hcomplete _ E.centre_unit_simple
  exact exists_galois_perm_complex (Matrix.of fun k l => E.om (Zs k) (Zs l))
    (E.om_det_ne_zero hsimple hirr hcomplete) (E.fusZ Zs) u
    (fun k => E.om_isCharacter hsimple hirr hcomplete e k)

/-- Integer coefficients of `1, x` vanish for irrational `x`. -/
theorem int_coeffs_eq_zero {x : ℂ} (hx : x ∉ Set.range (algebraMap ℚ ℂ)) {p q : ℤ}
    (h : (p : ℂ) + q * x = 0) : p = 0 ∧ q = 0 := by
  by_cases hq : q = 0
  · subst hq
    simp only [Int.cast_zero, zero_mul, add_zero, Int.cast_eq_zero] at h
    exact ⟨h, rfl⟩
  · exfalso
    apply hx
    refine ⟨-(p : ℚ) / q, ?_⟩
    have hq' : (q : ℂ) ≠ 0 := by exact_mod_cast hq
    simp only [eq_ratCast]
    push_cast
    field_simp
    linear_combination -h

/-- **Galois action on `(a_Z, b_Z)`** (research note 2). For a rank-one extension with
irrational `dim X` and `κ = N k`, there is a permutation `π` of the simples of the centre with
`(a, b) ↦ (a, k a - b)` on simples with `a > 0` and `(0, b) ↦ (0, b)` on the others. -/
theorem exists_galois_ab_perm {X : ι} (h : R.IsRankOneExtension X)
    (hx : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k)
    (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    ∃ π : Fin n → Fin n, Function.Bijective π ∧ ∀ i,
      (E.aZ X (Zs (π i)) = E.aZ X (Zs i) ∧
        E.bZ X (Zs (π i)) + E.bZ X (Zs i) = k * E.aZ X (Zs i)) ∨
      (E.aZ X (Zs i) = 0 ∧ E.aZ X (Zs (π i)) = 0 ∧ E.bZ X (Zs (π i)) = E.bZ X (Zs i)) := by
  obtain ⟨u, ⟨e⟩⟩ := hcomplete _ E.centre_unit_simple
  set N := R.rankOneN X
  set κ := R.rankOneKappa X
  set x := E.dimS X
  have hxq : x ^ 2 = N + κ * x := E.dimS_X_quadratic h
  obtain ⟨hmem, hgal⟩ := E.exists_galois_perm_om hsimple hirr hcomplete
  obtain ⟨hxmem, τ, hτx⟩ := exists_galois_swap x N κ hxq hx
  obtain ⟨π, hπ, hπom⟩ := hgal τ
  refine ⟨π, hπ, fun i => ?_⟩
  -- elements of `QBar`
  set xA : QBar := ⟨x, hxmem⟩
  have hxA : xA ^ 2 = N + κ * xA := Subtype.ext (by simpa using hxq)
  let ΩA : Fin n → Fin n → QBar := fun k l => ⟨_, hmem k l⟩
  have hτΩ : ∀ k l, τ (ΩA k l) = ΩA (π k) l := fun k l => hπom k l _ _
  set a : Fin n → ℕ := fun k => E.aZ X (Zs k)
  set b : Fin n → ℕ := fun k => E.bZ X (Zs k)
  have hdA : ∀ k, ΩA u k = (a k : QBar) + (b k : QBar) * xA := by
    intro k
    apply Subtype.ext
    change E.om (Zs u) (Zs k) = _
    rw [← E.dZ_eq_om_unit hsimple hirr hcomplete e, E.dZ_eq_aZ_add X h]
    simp [a, b, xA]
    try exact Or.inl rfl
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
  -- apply `τ` to the orthogonality relation at `i`
  have h1 := congrArg τ (hOrth i)
  rw [map_mul, map_pow, map_pow, hτG, hdA i, map_add, map_mul, map_natCast, map_natCast, hτx,
    show τ DA = (N : QBar) + ((κ : QBar) - xA) ^ 2 by
      simp only [DA, map_add, map_pow, map_natCast, hτx]] at h1
  have h2 := hOrth (π i)
  rw [hdA (π i)] at h2
  -- eliminate `G (π i)`
  set z : QBar := (a (π i) : QBar) + (b (π i) : QBar) * xA
  set y : QBar := (a i : QBar) + (b i : QBar) * ((κ : QBar) - xA)
  set D' : QBar := (N : QBar) + ((κ : QBar) - xA) ^ 2
  have hκ : (κ : QBar) = (N : QBar) * k := by simp only [κ, N, hk]; push_cast; ring
  have hDD : DA = (1 + k * xA) * D' := by
    simp only [DA, D']
    rw [hκ] at hxA ⊢
    linear_combination (-(k : QBar) * xA + N * k ^ 2) * hxA
  have hy : (1 + k * xA) * y = (a i : QBar) + ((k : QBar) * a i - b i) * xA := by
    simp only [y]
    rw [hκ] at hxA ⊢
    linear_combination (-(k : QBar) * b i) * hxA
  have hG0 : G (π i) ≠ 0 := by
    intro h0
    rw [h0, mul_zero] at h2
    exact hDA0 (pow_eq_zero_iff (n := 2) (by norm_num) |>.mp h2.symm)
  have hz : z ^ 2 = ((a i : QBar) + ((k : QBar) * a i - b i) * xA) ^ 2 := by
    rw [← hy]
    have h3 : z ^ 2 * G (π i) = ((1 + k * xA) * y) ^ 2 * G (π i) := by
      rw [h2, hDD, mul_pow, mul_pow, mul_assoc, h1]
    exact mul_right_cancel₀ hG0 h3
  have hsq : (z - ((a i : QBar) + ((k : QBar) * a i - b i) * xA)) *
      (z + ((a i : QBar) + ((k : QBar) * a i - b i) * xA)) = 0 := by
    linear_combination hz
  rcases mul_eq_zero.mp hsq with h0 | h0
  · -- sign `+`
    have h0' := congrArg (fun w : QBar => (w : ℂ)) h0
    simp only [z, xA] at h0'
    push_cast at h0'
    obtain ⟨hp, hq⟩ := int_coeffs_eq_zero hx (p := (a (π i) : ℤ) - a i)
      (q := (b (π i) : ℤ) - (k * a i - b i)) (by push_cast; linear_combination h0')
    left
    constructor
    · exact_mod_cast (sub_eq_zero.mp hp)
    · have : (b (π i) : ℤ) + b i = k * a i := by linear_combination hq
      exact_mod_cast this
  · -- sign `-`
    have h0' := congrArg (fun w : QBar => (w : ℂ)) h0
    simp only [z, xA] at h0'
    push_cast at h0'
    obtain ⟨hp, hq⟩ := int_coeffs_eq_zero hx (p := (a (π i) : ℤ) + a i)
      (q := (b (π i) : ℤ) + (k * a i - b i)) (by push_cast; linear_combination h0')
    have ha1 : a (π i) = 0 := by omega
    have ha2 : a i = 0 := by omega
    right
    refine ⟨ha2, ha1, ?_⟩
    rw [ha2] at hq
    have : (b (π i) : ℤ) = b i := by linear_combination hq
    exact_mod_cast this

/-- **`b_Z ≤ k a_Z`** (research note 2): for a rank-one extension with irrational `dim X` and
`κ = N k`, every simple object `Z` of the centre with `a_Z > 0` has `b_Z ≤ k a_Z`. -/
theorem bZ_le_k_mul_aZ {X : ι} (h : R.IsRankOneExtension X)
    (hx : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (Z : Center E.C) (hZ : Simple Z)
    (ha : 0 < E.aZ X Z) : E.bZ X Z ≤ k * E.aZ X Z := by
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  obtain ⟨i, ⟨eZ⟩⟩ := hcomplete Z hZ
  obtain ⟨π, -, hπ⟩ := E.exists_galois_ab_perm h hx k hk hsimple hirr hcomplete
  rw [E.aZ_congr X eZ] at ha ⊢
  rw [E.bZ_congr X eZ]
  rcases hπ i with ⟨-, h2⟩ | ⟨h1, -, -⟩
  · omega
  · omega

end SphericalRealization

end AutoTQFT
