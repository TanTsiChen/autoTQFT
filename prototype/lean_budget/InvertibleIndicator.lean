import CentreLayer2Core
import RankOneSpherical

/-!
# Second indicators of invertible objects of the integral part

**Theorem** (`SphericalRealization.fsInd_two_eq_one_of_coeff_one`). Let `E` be a spherical
realization of a rank-one extension with distinguished simple `X`, and let `c ≠ X` be a
self-dual simple with `d_c = N_{XX}^c = 1` (so `c` is invertible, `c ⊗ c ≅ 𝟙` and
`c ⊗ X ≅ X`). Then the second Frobenius–Schur indicator of `c` is `ν₂(c) = 1`.

The proof has two categorical steps, both stated for arbitrary `ℂ`-linear monoidal categories:

* `assoc_trivial_of_module`: if `c ⊗ c ≅ 𝟙` and `c ⊗ X ≅ X` for an object `X` with scalar
  endomorphisms, then for every `u : c ⊗ c ⟶ 𝟙` the two ways of contracting `c ⊗ c ⊗ c` agree,
  `c ◁ u ≫ ρ = α⁻¹ ≫ u ▷ c ≫ λ`. (The associator of the invertible object `c` is trivial: the
  rank-one module `add(X)` over `⟨c⟩` is a fiber functor.)
* `mate_eq_of_assoc`: for `ψ : cᘁ ≅ c`, triviality of the associator together with
  `dim_L c = 1` gives `ψᘁ ≫ j⁻¹ = ψ`, i.e. the Frobenius–Schur rotation fixes
  `η ≫ c ◁ ψ`.

Consequence (`t_two_eq_card_of_pointed`): if the integral part `K` is pointed (`d_c = 1` for all
`c ≠ X`) then `t₂ = ∑_{c ≠ X} d_c ν₂(c)` is the number of self-dual `c ≠ X`; in particular
`t₂ ≥ 1`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

attribute [local instance 2000] RightRigidCategory.rightDual

section General

variable {C : Type*} [Category C] [Preadditive C] [Linear ℂ C] [MonoidalCategory C]
  [MonoidalPreadditive C] [MonoidalLinear ℂ C]

/-- The two contractions of `c ⊗ c ⊗ c` agree after tensoring with a fixed object `X` of the
rank-one module. -/
theorem assoc_whisker_key {c X : C} (e : c ⊗ c ≅ 𝟙_ C) (φ : c ⊗ X ≅ X)
    (hX : ∀ f : X ⟶ X, ∃ a : ℂ, f = a • 𝟙 X) (hX0 : 𝟙 X ≠ 0) :
    (c ◁ e.hom ≫ (ρ_ c).hom) ▷ X = ((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ▷ X := by
  obtain ⟨μ, hμ⟩ := hX (inv ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) ≫ (c ◁ φ.hom ≫ φ.hom))
  have hAB : c ◁ φ.hom ≫ φ.hom = μ • ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) := by
    have : c ◁ φ.hom ≫ φ.hom = ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) ≫
        (inv ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) ≫ (c ◁ φ.hom ≫ φ.hom)) := by simp
    rw [this, hμ]; simp
  have hμ0 : μ ≠ 0 := by
    rintro rfl
    rw [zero_smul] at hAB
    apply hX0
    have h1 : inv (c ◁ φ.hom ≫ φ.hom) ≫ (c ◁ φ.hom ≫ φ.hom) = 𝟙 X := by simp
    rw [← h1]
    exact (congrArg (inv (c ◁ φ.hom ≫ φ.hom) ≫ ·) hAB).trans (Limits.comp_zero)
  have key : c ◁ ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) ≫ φ.hom =
      (α_ c c (c ⊗ X)).inv ≫ e.hom ▷ (c ⊗ X) ≫ (λ_ _).hom ≫ φ.hom := by
    have h1 : c ◁ (c ◁ φ.hom ≫ φ.hom) ≫ φ.hom = c ◁ c ◁ φ.hom ≫ (c ◁ φ.hom ≫ φ.hom) := by
      rw [MonoidalCategory.whiskerLeft_comp, Category.assoc]
    rw [hAB, MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul] at h1
    have h2 := smul_right_injective _ hμ0 h1
    rw [h2, associator_inv_naturality_right_assoc, whisker_exchange_assoc, leftUnitor_naturality]
  have key2 : c ◁ ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) =
      (α_ c c (c ⊗ X)).inv ≫ e.hom ▷ (c ⊗ X) ≫ (λ_ _).hom := by
    rw [← cancel_mono φ.hom]; simpa using key
  rw [← cancel_epi (c ◁ (α_ c c X).inv ≫ (α_ c (c ⊗ c) X).inv)]
  have hL : (c ◁ (α_ c c X).inv ≫ (α_ c (c ⊗ c) X).inv) ≫ (c ◁ e.hom ≫ (ρ_ c).hom) ▷ X =
      c ◁ ((α_ c c X).inv ≫ e.hom ▷ X ≫ (λ_ X).hom) := by
    monoidal
  have hR : (c ◁ (α_ c c X).inv ≫ (α_ c (c ⊗ c) X).inv) ≫
      ((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ▷ X =
      (α_ c c (c ⊗ X)).inv ≫ e.hom ▷ (c ⊗ X) ≫ (λ_ _).hom := by
    monoidal
  rw [hL, hR, key2]

/-- **The associator of an invertible object acting on a rank-one module is trivial.** If
`c ⊗ c ≅ 𝟙` and `c ⊗ X ≅ X` (with scalar endomorphisms of `X`, `c` and `𝟙`), then for every
`u : c ⊗ c ⟶ 𝟙`, `c ◁ u ≫ ρ = α⁻¹ ≫ u ▷ c ≫ λ`. -/
theorem assoc_trivial_of_module {c X : C} (e : c ⊗ c ≅ 𝟙_ C) (φ : c ⊗ X ≅ X)
    (hX : ∀ f : X ⟶ X, ∃ a : ℂ, f = a • 𝟙 X) (hX0 : 𝟙 X ≠ 0)
    (hc : ∀ f : c ⟶ c, ∃ a : ℂ, f = a • 𝟙 c) (h1 : ∀ f : 𝟙_ C ⟶ 𝟙_ C, ∃ a : ℂ, f = a • 𝟙 _)
    (u : c ⊗ c ⟶ 𝟙_ C) :
    c ◁ u ≫ (ρ_ c).hom = (α_ c c c).inv ≫ u ▷ c ≫ (λ_ c).hom := by
  have hkey := assoc_whisker_key e φ hX hX0
  obtain ⟨ε, hε⟩ :=
    hc (inv ((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ≫ (c ◁ e.hom ≫ (ρ_ c).hom))
  have hLR : c ◁ e.hom ≫ (ρ_ c).hom = ε • ((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) := by
    have : c ◁ e.hom ≫ (ρ_ c).hom = ((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ≫
        (inv ((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ≫ (c ◁ e.hom ≫ (ρ_ c).hom)) := by simp
    rw [this, hε]; simp
  have hε1 : ε = 1 := by
    rw [hLR, MonoidalLinear.smul_whiskerRight] at hkey
    by_contra hne
    apply hX0
    have h2 : (ε - 1) • (((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ▷ X) = 0 := by
      rw [sub_smul, hkey, one_smul, sub_self]
    rcases smul_eq_zero.mp h2 with h | h
    · exact absurd (sub_eq_zero.mp h) hne
    · have h3 : inv (((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ▷ X) ≫
          (((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ▷ X) = 𝟙 (c ⊗ X) := by simp
      have h4 : 𝟙 (c ⊗ X) = 0 := by
        rw [← h3]
        exact (congrArg (inv (((α_ c c c).inv ≫ e.hom ▷ c ≫ (λ_ c).hom) ▷ X) ≫ ·) h).trans
          Limits.comp_zero
      have : 𝟙 X = φ.inv ≫ 𝟙 (c ⊗ X) ≫ φ.hom := by simp
      rw [this, h4]; simp
  rw [hε1, one_smul] at hLR
  obtain ⟨a, ha⟩ := h1 (e.inv ≫ u)
  have hu : u = a • e.hom := by
    have : u = e.hom ≫ (e.inv ≫ u) := by simp
    rw [this, ha]; simp
  rw [hu, MonoidalLinear.whiskerLeft_smul, MonoidalLinear.smul_whiskerRight, Linear.smul_comp,
    Linear.smul_comp, Linear.comp_smul, hLR]

variable [RigidCategory C]

/-- **Symmetry of the self-duality of an invertible object.** For `ψ : cᘁ ≅ c`, if every
contraction `u : c ⊗ c ⟶ 𝟙` satisfies `c ◁ u ≫ ρ = α⁻¹ ≫ u ▷ c ≫ λ` and the left trace of
`𝟙_c` (computed with `jinv : cᘁᘁ ⟶ c`) is one, then `ψᘁ ≫ jinv = ψ`. -/
theorem mate_eq_of_assoc {c : C} (ψ : cᘁ ≅ c) (jinv : (cᘁ : C)ᘁ ⟶ c)
    (hc : ∀ f : c ⟶ c, ∃ a : ℂ, f = a • 𝟙 c) (h1 : ∀ f : 𝟙_ C ⟶ 𝟙_ C, ∃ a : ℂ, f = a • 𝟙 _)
    (hc0 : 𝟙 c ≠ 0) (h10 : 𝟙 (𝟙_ C) ≠ 0)
    (hassoc : ∀ u : c ⊗ c ⟶ 𝟙_ C, c ◁ u ≫ (ρ_ c).hom = (α_ c c c).inv ≫ u ▷ c ≫ (λ_ c).hom)
    (hdim : η_ cᘁ (cᘁ : C)ᘁ ≫ cᘁ ◁ jinv ≫ ε_ c cᘁ = 𝟙 _) :
    ψ.homᘁ ≫ jinv = ψ.hom := by
  set u : c ⊗ c ⟶ 𝟙_ C := ψ.inv ▷ c ≫ ε_ c cᘁ with hu
  set w : 𝟙_ C ⟶ c ⊗ c := η_ c cᘁ ≫ c ◁ ψ.hom with hw
  have snake : (λ_ c).inv ≫ w ▷ c ≫ (α_ c c c).hom ≫ c ◁ u ≫ (ρ_ c).hom = 𝟙 c := by
    rw [hu, hw]
    calc _ = (λ_ c).inv ≫ η_ c cᘁ ▷ c ≫ (α_ _ _ _).hom ≫ c ◁ ((ψ.hom ≫ ψ.inv) ▷ c) ≫
          c ◁ ε_ c cᘁ ≫ (ρ_ c).hom := by monoidal
      _ = (λ_ c).inv ≫ (η_ c cᘁ ▷ c ≫ (α_ _ _ _).hom ≫ c ◁ ε_ c cᘁ) ≫ (ρ_ c).hom := by
          simp
      _ = 𝟙 c := by rw [ExactPairing.evaluation_coevaluation]; simp
  obtain ⟨s, hs⟩ := h1 (w ≫ u)
  have hs1 : s = 1 := by
    have h2 := snake
    rw [hassoc u] at h2
    have h3 : (λ_ c).inv ≫ w ▷ c ≫ (α_ c c c).hom ≫ (α_ c c c).inv ≫ u ▷ c ≫ (λ_ c).hom =
        s • 𝟙 c := by
      rw [Iso.hom_inv_id_assoc, ← comp_whiskerRight_assoc, hs]
      simp
    rw [h3] at h2
    by_contra hne
    apply hc0
    have : (s - 1) • 𝟙 c = 0 := by rw [sub_smul, h2, one_smul, sub_self]
    rcases smul_eq_zero.mp this with h | h
    · exact absurd (sub_eq_zero.mp h) hne
    · exact h
  obtain ⟨ν, hν⟩ := hc (ψ.inv ≫ ψ.homᘁ ≫ jinv)
  have hν' : ψ.homᘁ ≫ jinv = ν • ψ.hom := by
    have : ψ.homᘁ ≫ jinv = ψ.hom ≫ (ψ.inv ≫ ψ.homᘁ ≫ jinv) := by simp
    rw [this, hν]; simp
  have hD : η_ c cᘁ ≫ c ◁ (ψ.homᘁ ≫ jinv) ≫ ψ.inv ▷ c ≫ ε_ c cᘁ = 𝟙 _ := by
    rw [MonoidalCategory.whiskerLeft_comp]
    simp only [Category.assoc]
    rw [← Category.assoc (η_ c cᘁ), coevaluation_comp_rightAdjointMate]
    rw [← hdim]
    simp only [Category.assoc]
    rw [whisker_exchange_assoc, ← comp_whiskerRight_assoc, Iso.hom_inv_id, id_whiskerRight,
      Category.id_comp]
  rw [hν', MonoidalLinear.whiskerLeft_smul, Linear.smul_comp, Linear.comp_smul] at hD
  have hwu : η_ c cᘁ ≫ c ◁ ψ.hom ≫ ψ.inv ▷ c ≫ ε_ c cᘁ = w ≫ u := by
    rw [hw, hu]; simp
  rw [hwu, hs, hs1, one_smul] at hD
  rw [hν']
  have : ν = 1 := by
    have : (ν - 1) • 𝟙 (𝟙_ C) = 0 := by rw [sub_smul, hD, one_smul, sub_self]
    rcases smul_eq_zero.mp this with h | h
    · exact sub_eq_zero.mp h
    · exact absurd h h10
  rw [this, one_smul]

end General

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace FusionRealization

variable (E : FusionRealization R)

/-- A tensor product of labelled simples with a single simple constituent of multiplicity one
is isomorphic to that constituent. -/
theorem nonempty_iso_of_N (i j k : ι) (hN : ∀ l, R.N i j l = if l = k then 1 else 0) :
    Nonempty (E.S i ⊗ E.S j ≅ E.S k) := by
  obtain ⟨m, ⟨e⟩⟩ := E.decomp (E.S i ⊗ E.S j)
  have hm (l : ι) : m l = if l = k then 1 else 0 :=
    ((E.mult i j l).trans (E.multiplicity_eq_finrank _ m e l)).symm.trans (hN l)
  have hmk : 0 < m k := by rw [hm k]; simp
  let p0 : Σ l, Fin (m l) := ⟨k, ⟨0, hmk⟩⟩
  have huniq : ∀ p : Σ l, Fin (m l), p = p0 := by
    rintro ⟨l, x⟩
    have hl : l = k := by
      by_contra hl
      have : m l = 0 := by rw [hm l]; simp [hl]
      exact absurd x.2 (by omega)
    subst hl
    have hx : x.1 = 0 := by
      have : m l = 1 := by rw [hm l]; simp
      have := x.2
      omega
    simp only [p0]
    congr
    exact Fin.ext hx
  let _ : Unique (Σ l, Fin (m l)) := ⟨⟨p0⟩, huniq⟩
  exact ⟨e ≪≫ biproductUniqueIso _⟩

end FusionRealization

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- For `c ≠ X` with `d_c = 1`: `c ⊗ X ≅ X`. -/
theorem nonempty_iso_tensor_X (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (hd : R.N X X c = 1) : Nonempty (E.S c ⊗ E.S X ≅ E.S X) :=
  E.toFusionRealization.nonempty_iso_of_N c X X fun l => by
    rw [h.absorb_left c hc l, hd]

/-- For self-dual `c ≠ X` with `d_c = 1`: `c ⊗ c ≅ 𝟙`. -/
theorem nonempty_iso_tensor_self (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (hd : R.N X X c = 1) (hdual : R.dual c = c) : Nonempty (E.S c ⊗ E.S c ≅ E.S R.unit) := by
  classical
  refine E.toFusionRealization.nonempty_iso_of_N c c R.unit fun l => ?_
  have hsub := h.isSubring_compl
  -- `d_c² = ∑_l N_{cc}^l d_l` in `ℂ`
  have hmul := E.dimS_mul c c
  rw [E.dimS_eq_coeff h c hc, hd] at hmul
  have hX0 : R.N c c X = 0 := by
    by_contra hne
    exact hsub.mul_mem c c X hc hc hne rfl
  have hunit : R.N c c R.unit = 1 := by rw [R.pairing, hdual]; simp
  have hsplit : (∑ l, (R.N c c l : ℂ) * E.dimS l) =
      ∑ l ∈ Finset.univ.erase X, ((R.N c c l * R.N X X l : ℕ) : ℂ) := by
    rw [← Finset.sum_erase_add _ _ (Finset.mem_univ X), hX0]
    simp only [Nat.cast_zero, zero_mul, add_zero, Nat.cast_mul]
    refine Finset.sum_congr rfl fun l hl => ?_
    rw [E.dimS_eq_coeff h l (Finset.ne_of_mem_erase hl)]
  rw [hsplit] at hmul
  have hnat : (∑ l ∈ Finset.univ.erase X, R.N c c l * R.N X X l) = 1 := by
    have : ((∑ l ∈ Finset.univ.erase X, R.N c c l * R.N X X l : ℕ) : ℂ) = 1 := by
      push_cast at hmul ⊢; rw [← hmul]; norm_num
    exact_mod_cast this
  have huX : R.unit ≠ X := h.ne_unit.symm
  have hdu : R.N X X R.unit = 1 := by rw [R.pairing, h.self_dual]; simp
  by_cases hl : l = R.unit
  · rw [hl, hunit]; simp
  · rw [ite_eq_right hl]
    by_cases hlX : l = X
    · rw [hlX, hX0]
    · have hle : R.N c c R.unit * R.N X X R.unit + R.N c c l * R.N X X l ≤
          ∑ l ∈ Finset.univ.erase X, R.N c c l * R.N X X l := by
        rw [← Finset.sum_pair (f := fun l => R.N c c l * R.N X X l) (Ne.symm hl)]
        exact Finset.sum_le_sum_of_subset (by
          intro x hx
          simp only [Finset.mem_insert, Finset.mem_singleton] at hx
          rcases hx with rfl | rfl
          · exact Finset.mem_erase.mpr ⟨huX, Finset.mem_univ _⟩
          · exact Finset.mem_erase.mpr ⟨hlX, Finset.mem_univ _⟩)
      rw [hnat, hunit, hdu] at hle
      have hpos := h.one_le_coeff l hlX
      have : R.N c c l * R.N X X l = 0 := by omega
      rcases Nat.mul_eq_zero.mp this with h0 | h0
      · exact h0
      · omega

/-- **`ν₂(c) = 1` for self-dual invertible objects of the integral part.** In a spherical
realization of a rank-one extension, every self-dual simple `c ≠ X` with `d_c = N_{XX}^c = 1`
has second Frobenius–Schur indicator `1`. -/
theorem fsInd_two_eq_one_of_coeff_one (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X)
    (hd : R.N X X c = 1) (hdual : R.dual c = c) : E.fsInd 2 c = 1 := by
  obtain ⟨u⟩ := E.unit_iso
  obtain ⟨e0⟩ := E.nonempty_iso_tensor_self h c hc hd hdual
  obtain ⟨φ⟩ := E.nonempty_iso_tensor_X h c hc hd
  obtain ⟨d⟩ := E.dual_iso c
  rw [hdual] at d
  set ψ : (E.S c)ᘁ ≅ E.S c := d.symm with hψ
  have hscal : ∀ (Y : E.C) [Simple Y] (f : Y ⟶ Y), ∃ a : ℂ, f = a • 𝟙 Y := by
    intro Y _ f
    obtain ⟨a, ha⟩ := endomorphism_simple_eq_smul_id ℂ f
    exact ⟨a, ha.symm⟩
  have hassoc := assoc_trivial_of_module (e0 ≪≫ u) φ (hscal (E.S X)) (id_nonzero _)
    (hscal (E.S c)) (hscal (𝟙_ E.C))
  have hdimc : dim (E.S c) = 𝟙 (𝟙_ E.C) := by
    have h1 : E.toFusionRealization.sc (dim (E.S c)) = 1 := by
      have := E.dimS_eq_coeff h c hc
      rw [hd] at this
      simpa [dimS] using this
    rw [(E.toFusionRealization.sc_eq_iff _ _).1 h1, one_smul]
  have hdim : η_ (E.S c)ᘁ ((E.S c)ᘁ : E.C)ᘁ ≫ (E.S c)ᘁ ◁ (piv (E.S c)).inv ≫
      ε_ (E.S c) (E.S c)ᘁ = 𝟙 _ := by
    have : dimL (E.S c) = 𝟙 (𝟙_ E.C) := by rw [← dimR_eq_dimL]; exact hdimc
    simpa [dimL, trL] using this
  have hmate := mate_eq_of_assoc ψ (piv (E.S c)).inv (hscal (E.S c)) (hscal (𝟙_ E.C))
    (id_nonzero _) (id_nonzero _) hassoc hdim
  have hfin : Module.finrank ℂ (𝟙_ E.C ⟶ tpow (E.S c) (1 + 1)) = 1 := by
    have e : (𝟙_ E.C ⟶ tpow (E.S c) (1 + 1)) ≃ₗ[ℂ] (E.S R.unit ⟶ E.S c ⊗ E.S c) :=
      Linear.homCongr ℂ u.symm (whiskerLeftIso (E.S c) (ρ_ (E.S c)))
    rw [e.finrank_eq, ← E.mult, R.pairing]
    simp [hdual]
  refine trace_eq_one_of_fixed hfin _
    (η_ (E.S c) (E.S c)ᘁ ≫ E.S c ◁ (ψ.hom ≫ (ρ_ (E.S c)).inv)) ?_ ?_
  · intro h0
    have h1 := coev_whisker_recover (ψ.hom ≫ (ρ_ (E.S c)).inv)
    change (η_ (E.S c) (E.S c)ᘁ ≫ E.S c ◁ (ψ.hom ≫ (ρ_ (E.S c)).inv)) = 0 at h0
    rw [h0] at h1
    simp only [MonoidalPreadditive.whiskerLeft_zero, Limits.zero_comp, Limits.comp_zero] at h1
    have h2 : 𝟙 (E.S c) = 0 := by
      have := congrArg (fun k => ψ.inv ≫ k ≫ (ρ_ (E.S c)).hom) h1
      simpa using this.symm
    exact id_nonzero (E.S c) h2
  · have hE : E.fsEndLinear (E.S c) 1
        (η_ (E.S c) (E.S c)ᘁ ≫ E.S c ◁ (ψ.hom ≫ (ρ_ (E.S c)).inv)) =
        η_ (E.S c) (E.S c)ᘁ ≫ E.S c ◁ ((ψ.homᘁ ≫ (piv (E.S c)).inv) ≫ (ρ_ (E.S c)).inv) :=
      nsEnd_two_coev (E.S c) ψ.hom
    rw [hE, hmate]
    rfl

end SphericalRealization

end AutoTQFT
