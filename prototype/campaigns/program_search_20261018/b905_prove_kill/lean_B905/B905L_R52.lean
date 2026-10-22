import B905L_R51
import B905L_R49_Frame

/-!
# Round 52: Claim U* for `e' ≤ 1`, and the diagonal bound from `e' ≤ 1` on the dependent class

Setting as in Rounds 45–51: `X ≤ V4^n` is a configuration, `Dsp X` the span of its supports,
`eXs X = dim X - dim Dsp X` the strengthened excess `e'`, `nsupp X` the support size, and
`TZ A₀ X` the type-zero diagonal data.

Main results.

* `wt_sv_eq_four_of_nsupp_lt_eight`: if `nsupp X < 8`, every non-zero element of a type-zero
  configuration has support of size exactly `4`.
* `eXs_nonpos_of_nsupp_lt_eight` (**small supports have no excess**): for type-zero data,
  `nsupp X < 8` forces `e'(X) ≤ 0`.  Proof: if `e' > 0` the support map `sv : X → Dsp X` is not
  injective, so two different elements `x ≠ x'` have the same support `T`; their sum is non-zero
  and supported in `T`, so it also has support `T` (all supports have size `4`).  Then
  `x, x', x + x'` form a clean triple and `8 ∣ |T| = 4`, a contradiction.
* `ustar_of_eXs_le_one` (**Claim U* when `e' ≤ 1`**): `8 e'(X) ≤ nsupp X` for every type-zero
  configuration with `e'(X) ≤ 1`.
* `diag_bound_32_of_dep_le_one`, `diag_bound_32_frame_of_dep_le_one`: the diagonal bound
  `dim X + dim A₀ ≤ 36` (i.e. `r ≤ 20`) at length 32 follows from the statement **E1**: every
  type-zero configuration of `RemainingClass2` with dependent atom indicators has `e' ≤ 1`.
  This replaces the refuted statement E0 (`e' ≤ 0`, false by `E0_fails_at_length_32`); both known
  E0 counterexamples have `e' = 1` and so satisfy E1.
* `two_mul_eXs_le_finrank`: `2 e'(X) ≤ dim X` for every configuration.
-/

open Module Finset
open B905.R40 B905.R43 B905.R44 B905.R45 B905.R47 B905.R48 B905.R49 B905.R50

namespace B905.R52

section General

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- **`2 e'(X) ≤ dim X`** for every configuration. Passing to the kernel of a non-zero coordinate
lowers the dimension by at most `2` and the span of supports by at least `1`. -/
theorem two_mul_eXs_le_finrank (X : Submodule (ZMod 2) (ι → V4)) :
    2 * eXs X ≤ finrank (ZMod 2) X := by
  induction h : finrank (ZMod 2) X using Nat.strong_induction_on generalizing X with
  | _ k ih =>
    by_cases hX : ∃ p, ∃ x ∈ X, x p ≠ 0
    · obtain ⟨p, hp⟩ := hX
      have hK := ih _ (h ▸ finrank_Ker_lt X p hp) (Ker X p) rfl
      have h2 := finrank_le_Ker_add_two X p
      have hD := finrank_Dsp_Ker_lt X p hp
      have hlt := finrank_Ker_lt X p hp
      unfold eXs at hK ⊢
      omega
    · push_neg at hX
      have hbot : X = ⊥ := by
        rw [eq_bot_iff]
        intro x hx
        rw [Submodule.mem_bot]
        funext p
        exact hX p x hx
      subst hbot
      have hD : Dsp (⊥ : Submodule (ZMod 2) (ι → V4)) = ⊥ := by
        unfold Dsp
        rw [Submodule.span_eq_bot]
        rintro _ ⟨y, hy, rfl⟩
        rw [(Submodule.mem_bot _).1 hy]
        exact sv_zero
      unfold eXs
      rw [hD, finrank_bot, finrank_bot]
      simp

end General

variable {n : ℕ}

lemma wt_sv_le_nsupp {X : Submodule (ZMod 2) (Fin n → V4)} {x : Fin n → V4} (hx : x ∈ X) :
    wt (sv x) ≤ nsupp X := by
  classical
  rw [wt_sv_eq]
  unfold nsupp
  apply card_le_card
  intro i hi
  simp only [mem_filter, mem_univ, true_and] at hi ⊢
  exact ⟨x, hx, hi⟩

lemma wt_sv_pos {x : Fin n → V4} (hx : x ≠ 0) : 0 < wt (sv x) := by
  rw [wt_sv_eq]
  apply card_pos.2
  obtain ⟨i, hi⟩ := Function.ne_iff.1 hx
  exact ⟨i, by simpa using hi⟩

lemma sv_eq_zero_iff' (x : Fin n → V4) : sv x = 0 ↔ x = 0 := by
  constructor
  · intro h
    funext i
    exact (sv_apply_eq_zero_iff x i).1 (congrFun h i)
  · rintro rfl
    exact sv_zero

/-- If `nsupp X < 8`, every non-zero element of a type-zero configuration has support of size
exactly `4`. -/
theorem wt_sv_eq_four_of_nsupp_lt_eight {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) (hs : nsupp X < 8)
    {x : Fin n → V4} (hx : x ∈ X) (hx0 : x ≠ 0) : wt (sv x) = 4 := by
  have h4 := hTZ.1 x hx
  have h1 := wt_sv_le_nsupp hx
  have h2 := wt_sv_pos hx0
  omega

/-- **Small supports have no excess.** For type-zero data, `nsupp X < 8` forces `e'(X) ≤ 0`. -/
theorem eXs_nonpos_of_nsupp_lt_eight {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) (hs : nsupp X < 8) : eXs X ≤ 0 := by
  classical
  by_contra hpos
  push_neg at hpos
  unfold eXs at hpos
  have hlt : finrank (ZMod 2) (Dsp X) < finrank (ZMod 2) X := by omega
  have hcard : Nat.card (Dsp X) < Nat.card X := by
    rw [Module.natCard_eq_pow_finrank (K := ZMod 2) (V := Dsp X),
      Module.natCard_eq_pow_finrank (K := ZMod 2) (V := X), Nat.card_zmod]
    exact Nat.pow_lt_pow_right (by norm_num : 1 < 2) hlt
  let f : X → Dsp X := fun x => ⟨sv x, sv_mem_Dsp x.2⟩
  have hninj : ¬ Function.Injective f := fun hinj =>
    absurd (Nat.card_le_card_of_injective f hinj) (not_le.2 hcard)
  simp only [Function.Injective, not_forall] at hninj
  obtain ⟨⟨x, hx⟩, ⟨x', hx'⟩, hfeq, hne⟩ := hninj
  have hsv : sv x = sv x' := congrArg Subtype.val hfeq
  have hxx' : x ≠ x' := fun h => hne (Subtype.ext h)
  have hx0 : x ≠ 0 := by
    rintro rfl
    rw [sv_zero, eq_comm, sv_eq_zero_iff'] at hsv
    exact hxx' hsv.symm
  have hy0 : x + x' ≠ 0 := by
    intro h
    apply hxx'
    have : x' = -x := eq_neg_of_add_eq_zero_right h
    rw [this]
    funext i
    exact (ZModModule.neg_eq_self (x i)).symm
  have hyX : x + x' ∈ X := X.add_mem hx hx'
  -- the support of `x + x'` is contained in the support of `x`
  have hsub : ∀ i, x i = 0 → (x + x') i = 0 := by
    intro i hi
    have hx'i : x' i = 0 := by
      rw [← sv_apply_eq_zero_iff, ← hsv, sv_apply_eq_zero_iff]
      exact hi
    simp [hi, hx'i]
  have hwx := wt_sv_eq_four_of_nsupp_lt_eight hTZ hs hx hx0
  have hwy := wt_sv_eq_four_of_nsupp_lt_eight hTZ hs hyX hy0
  have hsvy : sv (x + x') = sv x := by
    rw [wt_sv_eq] at hwx hwy
    have hss : (univ.filter (fun i => (x + x') i ≠ 0)) ⊆ (univ.filter (fun i => x i ≠ 0)) := by
      intro i hi
      simp only [mem_filter, mem_univ, true_and] at hi ⊢
      exact fun h => hi (hsub i h)
    have heq := eq_of_subset_of_card_le hss (by rw [hwx, hwy])
    funext i
    apply (qv_eq_qv_iff _ _).2
    have hmem : (x + x') i ≠ 0 ↔ x i ≠ 0 := by
      have := congrArg (fun s : Finset (Fin n) => i ∈ s) heq
      simpa using this
    exact not_iff_not.mp hmem
  obtain ⟨h4, μ, hμ, htyp⟩ := hTZ
  have h8 := eight_dvd_of_complementary X A₀ μ hμ htyp hx hx' hsv hsvy (h4 x hx)
  rw [hwx] at h8
  omega

/-- **Claim U* when `e' ≤ 1`.** Every type-zero configuration with `e'(X) ≤ 1` satisfies
`8 e'(X) ≤ nsupp X`. -/
theorem ustar_of_eXs_le_one {A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)}
    {X : Submodule (ZMod 2) (Fin n → V4)} (hTZ : TZ A₀ X) (he : eXs X ≤ 1) :
    (8 : ℤ) * eXs X ≤ nsupp X := by
  by_cases h0 : eXs X ≤ 0
  · have : (0 : ℤ) ≤ nsupp X := Nat.cast_nonneg _
    linarith
  · have h1 : eXs X = 1 := by omega
    by_cases hs : nsupp X < 8
    · exact absurd (eXs_nonpos_of_nsupp_lt_eight hTZ hs) h0
    · push_neg at hs
      rw [h1]
      exact_mod_cast (by omega : 8 * 1 ≤ nsupp X)

/-- **The diagonal bound at length 32 from E1.** If every type-zero configuration of
`RemainingClass2` with linearly dependent atom indicators has `e' ≤ 1`, then every type-zero
diagonal model of length 32 satisfies `dim X + dim A₀ ≤ 36`, i.e. `r ≤ 20`. -/
theorem diag_bound_32_of_dep_le_one (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hE : ∀ X, TZ A₀ X → RemainingClass2 X → ¬ AtomIndep X → eXs X ≤ 1)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (h4 : ∀ x ∈ X, 4 ∣ wt (sv x))
    (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 36 :=
  diag_bound_32_of_ustar_dep A₀ (fun Y hY hR hD => ustar_of_eXs_le_one hY (hE Y hY hR hD))
    X h4 μ hμ htyp

open B905.LatticeL.R42 in
/-- **The diagonal bound for `L1`, `L2`, `L3` from E1.** -/
theorem diag_bound_32_frame_of_dep_le_one (F : Matrix (Fin 32) (Fin 32) ℤ)
    (hF : F = l1F ∨ F = l2F ∨ F = l3F) (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hE : ∀ X, TZ A₀ X → RemainingClass2 X → ¬ AtomIndep X → eXs X ≤ 1)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (hsv : ∀ x ∈ X, sv x ∈ frameCode F)
    (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 36 :=
  diag_bound_32_frame_dep F hF A₀ (fun Y hY hR hD => ustar_of_eXs_le_one hY (hE Y hY hR hD))
    X hsv μ hμ htyp

end B905.R52
