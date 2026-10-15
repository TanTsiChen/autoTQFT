import CentreInduction
import CentreAbelian

/-!
# The induction functor is also left adjoint to the forgetful functor
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

attribute [local instance] Center.abelian Center.linear

/-! ### The unit inclusion `V ⟶ Rb V` -/

/-- A chosen identification of the unit label with the tensor unit. -/
def θ : E.S R.unit ≅ 𝟙_ E.C := E.unit_iso.some

/-- The dual comparison for the unit label. -/
def tU : 𝟙_ E.C ⟶ (E.S R.unit)ᘁ := pmate (E.S R.unit)ᘁ (𝟙_ E.C) E.θ.hom

/-- Unitors `V ⟶ 𝟙 ⊗ V ⊗ 𝟙`. -/
def ι₀ (V : E.C) : V ⟶ 𝟙_ E.C ⊗ V ⊗ 𝟙_ E.C := (λ_ V).inv ≫ 𝟙_ E.C ◁ (ρ_ V).inv

/-- `V ⟶ S₀ ⊗ V ⊗ S₀ᘁ`. -/
def eV (V : E.C) : V ⟶ E.S R.unit ⊗ V ⊗ (E.S R.unit)ᘁ := E.ι₀ V ≫ tri E.θ.inv V E.tU

/-- The unit inclusion `V ⟶ Rb V`. -/
def uV (V : E.C) : V ⟶ E.Rb V := E.eV V ≫ E.inc V R.unit

theorem ι₀_nat {V V' : E.C} (f : V ⟶ V') : E.ι₀ V ≫ 𝟙_ E.C ◁ f ▷ 𝟙_ E.C = f ≫ E.ι₀ V' := by
  simp only [ι₀]; monoidal

theorem uV_nat {V V' : E.C} (f : V ⟶ V') : E.uV V ≫ E.Rbmap f = f ≫ E.uV V' := by
  simp only [uV, eV, Rbmap, Category.assoc, biproduct.ι_map]
  rw [← reassoc_of% (E.tri_mid E.θ.inv f E.tU), ← Category.assoc, ι₀_nat, Category.assoc]

theorem Omega_sum (V W W' : E.C) [ExactPairing W W'] :
    E.uV V ≫ E.endπ W W' V = ∑ q, E.eV V ≫ E.inc V R.unit ≫ E.pr V q.1 ≫
      tri (E.fι W q) V (pmate W' (E.S q.1)ᘁ (E.fp W q)) := by
  simp only [uV, endπ, Preadditive.comp_sum, Category.assoc]

theorem Omega_zero (V W W' : E.C) [ExactPairing W W'] (hW : ∀ c : E.S R.unit ⟶ W, c = 0) :
    E.uV V ≫ E.endπ W W' V = 0 := by
  have hW' : ∀ j, j = R.unit → ∀ c : E.S j ⟶ W, c = 0 := by rintro j rfl; exact hW
  rw [Omega_sum]
  apply Finset.sum_eq_zero
  intro q _
  by_cases h : q.1 = R.unit
  · rw [hW' _ h (E.fι W q), tri_zero_left, comp_zero, comp_zero, comp_zero]
  · rw [biproduct.ι_π_ne_assoc _ (Ne.symm h), zero_comp, comp_zero]

theorem Omega_one (V W W' : E.C) [ExactPairing W W'] (c : E.S R.unit ⟶ W)
    (d : W ⟶ E.S R.unit) (hcd : c ≫ d = 𝟙 _) (h1 : ∀ c' : E.S R.unit ⟶ W, ∃ s : ℂ, c' = s • c)
    (h2 : ∀ d' : W ⟶ E.S R.unit, ∃ r : ℂ, d' = r • d) :
    E.uV V ≫ E.endπ W W' V = E.eV V ≫ tri c V (pmate W' (E.S R.unit)ᘁ d) := by
  have claim : ∀ j (c' : E.S j ⟶ W) (d' : W ⟶ E.S j),
      E.eV V ≫ E.inc V R.unit ≫ E.pr V j ≫ tri c' V (pmate W' (E.S j)ᘁ d') =
        E.eV V ≫ tri ((c ≫ d' ≫ c' ≫ d) ≫ c) V (pmate W' (E.S R.unit)ᘁ d) := by
    intro j c' d'
    by_cases hj : j = R.unit
    · subst hj
      obtain ⟨s, rfl⟩ := h1 c'
      obtain ⟨r, rfl⟩ := h2 d'
      rw [biproduct.ι_π_self_assoc]
      simp only [Linear.smul_comp, Linear.comp_smul, pmate_smul, tri_smul_left, tri_smul_right,
        reassoc_of% hcd, hcd, Category.id_comp, smul_smul, mul_comm]
    · rw [biproduct.ι_π_ne_assoc _ (Ne.symm hj), zero_comp, comp_zero,
        show c ≫ d' ≫ c' ≫ d = 0 by
          rw [← Category.assoc, E.hom_S_eq_zero (Ne.symm hj) (c ≫ d'), zero_comp],
        zero_comp, tri_zero_left, comp_zero]
  rw [Omega_sum]
  simp only [claim]
  rw [← Preadditive.comp_sum, ← tri_sum_left, ← Preadditive.sum_comp]
  congr 3
  have : ∑ q, (c ≫ E.fp W q) ≫ E.fι W q = c := by
    simp only [Category.assoc, ← Preadditive.comp_sum, E.f_total, Category.comp_id]
  simp only [← Category.assoc] at this ⊢
  rw [← Preadditive.sum_comp, this, hcd, Category.id_comp]

/-! ### Bending -/

section BendMaps

variable {X X' Y Y' : E.C} [ExactPairing X X']

/-- Bending the left leg of `a : 𝟙 ⟶ X ⊗ Y`. -/
def Abend (a : 𝟙_ E.C ⟶ X ⊗ Y) : X' ⟶ Y :=
  (ρ_ X').inv ≫ X' ◁ a ≫ (α_ _ _ _).inv ≫ ε_ X X' ▷ Y ≫ (λ_ Y).hom

/-- Inverse of `Abend`. -/
def Ainv (f : X' ⟶ Y) : 𝟙_ E.C ⟶ X ⊗ Y := η_ X X' ≫ X ◁ f

/-- Bending the right leg of `b : 𝟙 ⟶ Y' ⊗ X'`. -/
def Bbend (b : 𝟙_ E.C ⟶ Y' ⊗ X') : X ⟶ Y' :=
  (λ_ X).inv ≫ b ▷ X ≫ (α_ _ _ _).hom ≫ Y' ◁ ε_ X X' ≫ (ρ_ Y').hom

/-- Inverse of `Bbend`. -/
def Binv (g : X ⟶ Y') : 𝟙_ E.C ⟶ Y' ⊗ X' := η_ X X' ≫ g ▷ X'

theorem Abend_Ainv (f : X' ⟶ Y) : E.Abend (X := X) (Ainv E f) = f := by
  simp only [Abend, Ainv]
  calc _ = 𝟙 _ ⊗≫ (X' ◁ η_ X X' ⊗≫ ε_ X X' ▷ X') ⊗≫ f := by
        rw [MonoidalCategory.whiskerLeft_comp]
        calc _ = 𝟙 _ ⊗≫ X' ◁ η_ X X' ⊗≫ ((X' ⊗ X) ◁ f ≫ ε_ X X' ▷ Y) ⊗≫ 𝟙 _ := by monoidal
          _ = 𝟙 _ ⊗≫ X' ◁ η_ X X' ⊗≫ (ε_ X X' ▷ X' ≫ 𝟙_ E.C ◁ f) ⊗≫ 𝟙 _ := by
              rw [whisker_exchange]
          _ = _ := by monoidal
    _ = f := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

theorem Ainv_Abend (a : 𝟙_ E.C ⟶ X ⊗ Y) : Ainv E (E.Abend (X' := X') a) = a := by
  simp only [Abend, Ainv]
  calc _ = 𝟙 _ ⊗≫ (η_ X X' ▷ 𝟙_ E.C ≫ (X ⊗ X') ◁ a) ⊗≫ X ◁ ε_ X X' ▷ Y ⊗≫ 𝟙 _ := by
          monoidal
    _ = 𝟙 _ ⊗≫ (𝟙_ E.C ◁ a ≫ η_ X X' ▷ (X ⊗ Y)) ⊗≫ X ◁ ε_ X X' ▷ Y ⊗≫ 𝟙 _ := by
          rw [← whisker_exchange]
    _ = a ≫ 𝟙 _ ⊗≫ (η_ X X' ▷ X ⊗≫ X ◁ ε_ X X') ▷ Y ⊗≫ 𝟙 _ := by monoidal
    _ = a := by rw [ExactPairing.evaluation_coevaluation'']; monoidal

theorem Binv_Bbend (b : 𝟙_ E.C ⟶ Y' ⊗ X') : Binv E (E.Bbend (X := X) b) = b := by
  simp only [Bbend, Binv]
  calc _ = 𝟙 _ ⊗≫ (𝟙_ E.C ◁ η_ X X' ≫ b ▷ (X ⊗ X')) ⊗≫ Y' ◁ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          monoidal
    _ = 𝟙 _ ⊗≫ (b ▷ 𝟙_ E.C ≫ (Y' ⊗ X') ◁ η_ X X') ⊗≫ Y' ◁ ε_ X X' ▷ X' ⊗≫ 𝟙 _ := by
          rw [whisker_exchange]
    _ = b ≫ 𝟙 _ ⊗≫ Y' ◁ (X' ◁ η_ X X' ⊗≫ ε_ X X' ▷ X') ⊗≫ 𝟙 _ := by monoidal
    _ = b := by rw [ExactPairing.coevaluation_evaluation'']; monoidal

theorem Bbend_Binv (g : X ⟶ Y') : E.Bbend (X := X) (Binv E (X' := X') g) = g := by
  simp only [Bbend, Binv]
  calc _ = 𝟙 _ ⊗≫ (η_ X X' ▷ X ⊗≫ X ◁ ε_ X X') ⊗≫ g := by
        rw [comp_whiskerRight]
        calc _ = 𝟙 _ ⊗≫ η_ X X' ▷ X ⊗≫ (g ▷ (X' ⊗ X) ≫ Y' ◁ ε_ X X') ⊗≫ 𝟙 _ := by monoidal
          _ = 𝟙 _ ⊗≫ η_ X X' ▷ X ⊗≫ (X ◁ ε_ X X' ≫ g ▷ 𝟙_ E.C) ⊗≫ 𝟙 _ := by
              rw [← whisker_exchange]
          _ = _ := by monoidal
    _ = g := by rw [ExactPairing.evaluation_coevaluation'']; monoidal

theorem Abend_injective : Function.Injective (E.Abend (X := X) (X' := X') (Y := Y)) :=
  fun a a' h => by rw [← E.Ainv_Abend (X' := X') a, h, Ainv_Abend]

theorem Bbend_injective : Function.Injective (E.Bbend (X := X) (X' := X') (Y' := Y')) :=
  fun b b' h => by rw [← E.Binv_Bbend (X := X) b, h, Binv_Bbend]

theorem Abend_smul (s : ℂ) (a : 𝟙_ E.C ⟶ X ⊗ Y) :
    E.Abend (X' := X') (s • a) = s • E.Abend (X' := X') a := by
  simp [Abend]

theorem Bbend_smul (s : ℂ) (b : 𝟙_ E.C ⟶ Y' ⊗ X') :
    E.Bbend (X := X) (s • b) = s • E.Bbend (X := X) b := by
  simp [Bbend]

end BendMaps

/-! ### The maps `j_X : X' ⊗ V ⊗ X ⟶ Rb V` -/

/-- The map `X' ⊗ V ⊗ X ⟶ Rb V` built from the unit inclusion and the half-braiding. -/
def jX (X X' : E.C) [ExactPairing X X'] (V : E.C) : X' ⊗ V ⊗ X ⟶ E.Rb V :=
  X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫ ε_ X X' ▷ E.Rb V ⊗≫ 𝟙 (E.Rb V)

/-- Bending both outer legs. -/
def dbend (X X' : E.C) [ExactPairing X X'] {Y Y' V : E.C}
    (k : V ⟶ (X ⊗ Y) ⊗ V ⊗ (Y' ⊗ X')) : X' ⊗ V ⊗ X ⟶ Y ⊗ V ⊗ Y' :=
  X' ◁ bend X k ⊗≫ ε_ X X' ▷ (Y ⊗ V ⊗ Y') ⊗≫ 𝟙 (Y ⊗ V ⊗ Y')

theorem jX_endπ (X X' : E.C) [ExactPairing X X'] (V Y Y' : E.C) [ExactPairing Y Y'] :
    E.jX X X' V ≫ E.endπ Y Y' V = E.dbend X X' (E.uV V ≫ E.endπ (X ⊗ Y) (Y' ⊗ X') V) := by
  calc _ = X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫
        (ε_ X X' ▷ E.Rb V ≫ 𝟙_ E.C ◁ E.endπ Y Y' V) ⊗≫ 𝟙 _ := by
          simp only [jX]; monoidal
    _ = X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫
        ((X' ⊗ X) ◁ E.endπ Y Y' V ≫ ε_ X X' ▷ (Y ⊗ V ⊗ Y')) ⊗≫ 𝟙 _ := by
          rw [← whisker_exchange]
    _ = X' ◁ (E.uV V ▷ X ≫ (E.bV V X ≫ X ◁ E.endπ Y Y' V)) ⊗≫
        ε_ X X' ▷ (Y ⊗ V ⊗ Y') ⊗≫ 𝟙 _ := by monoidal
    _ = _ := by
          rw [E.bV_endπ V X X', ψ, ← Category.assoc, bend_whisker]
          simp only [dbend]; monoidal

theorem dbend_zero (X X' : E.C) [ExactPairing X X'] {Y Y' V : E.C} :
    E.dbend X X' (0 : V ⟶ (X ⊗ Y) ⊗ V ⊗ (Y' ⊗ X')) = 0 := by
  simp [dbend, bend, monoidalComp]

theorem dbend_tri (X X' : E.C) [ExactPairing X X'] {Y Y' : E.C} (V : E.C)
    (a : 𝟙_ E.C ⟶ X ⊗ Y) (b : 𝟙_ E.C ⟶ Y' ⊗ X') :
    E.dbend X X' (E.ι₀ V ≫ tri a V b) = tri (E.Abend (X' := X') a) V (E.Bbend (X := X) b) := by
  calc _ = 𝟙 (X' ⊗ V ⊗ X) ⊗≫ X' ◁ a ▷ (V ⊗ X) ⊗≫
        ((X' ⊗ X) ◁ ((Y ⊗ V) ◁ E.Bbend (X := X) b) ≫ ε_ X X' ▷ ((Y ⊗ V) ⊗ Y')) ⊗≫
          𝟙 (Y ⊗ V ⊗ Y') := by
          simp only [dbend, bend, ι₀, tri_eq, Bbend]; monoidal
    _ = 𝟙 (X' ⊗ V ⊗ X) ⊗≫ X' ◁ a ▷ (V ⊗ X) ⊗≫
        (ε_ X X' ▷ ((Y ⊗ V) ⊗ X) ≫ 𝟙_ E.C ◁ ((Y ⊗ V) ◁ E.Bbend (X := X) b)) ⊗≫
          𝟙 (Y ⊗ V ⊗ Y') := by
          rw [whisker_exchange]
    _ = _ := by simp only [Abend, tri_eq]; monoidal

/-! ### Auxiliary facts -/

theorem pmate_injective {X X' Y Y' : E.C} [ExactPairing X X'] [ExactPairing Y Y']
    {f g : X ⟶ Y} (h : pmate X' Y' f = pmate X' Y' g) : f = g := by
  have hf := coev_pmate (X' := X') (Y' := Y') f
  have hg := coev_pmate (X' := X') (Y' := Y') g
  rw [← E.Bbend_Binv (X' := X') f, ← E.Bbend_Binv (X' := X') g]
  simp only [Binv]
  rw [← hf, ← hg, h]

theorem simple_hom_smul {P Q : E.C} [Simple P] [Simple Q] (f₀ f : P ⟶ Q) (h : f₀ ≠ 0) :
    ∃ s : ℂ, f = s • f₀ := by
  haveI := isIso_of_hom_simple h
  obtain ⟨s, hs⟩ := endomorphism_simple_eq_smul_id ℂ (f ≫ inv f₀)
  refine ⟨s, ?_⟩
  calc f = (f ≫ inv f₀) ≫ f₀ := by simp
    _ = s • f₀ := by rw [← hs, Linear.smul_comp, Category.id_comp]

theorem split_of_simple (j : ι) {W : E.C} (c : E.S j ⟶ W) (hc : c ≠ 0) :
    ∃ d : W ⟶ E.S j, c ≫ d = 𝟙 _ := by
  have : ∃ p, c ≫ E.fp W p ≠ 0 := by
    by_contra hcon
    push Not at hcon
    apply hc
    rw [← Category.comp_id c, ← E.f_total W, Preadditive.comp_sum]
    exact Finset.sum_eq_zero fun p _ => by rw [← Category.assoc, hcon p, zero_comp]
  obtain ⟨p, hp⟩ := this
  have := isIso_of_hom_simple hp
  exact ⟨E.fp W p ≫ inv (c ≫ E.fp W p), by rw [← Category.assoc, IsIso.hom_inv_id]⟩

theorem tU_mono : E.tU ≫ pmate (𝟙_ E.C) (E.S R.unit)ᘁ E.θ.inv = 𝟙 _ := by
  rw [tU, ← pmate_comp (X' := (𝟙_ E.C)) (Y' := (E.S R.unit)ᘁ) (Z' := (𝟙_ E.C)), Iso.inv_hom_id,
    pmate_id]

theorem tU_epi : pmate (𝟙_ E.C) (E.S R.unit)ᘁ E.θ.inv ≫ E.tU = 𝟙 _ := by
  rw [tU, ← pmate_comp (X' := (E.S R.unit)ᘁ) (Y' := (𝟙_ E.C)) (Z' := (E.S R.unit)ᘁ),
    Iso.hom_inv_id, pmate_id]

theorem tU_cancel {W : E.C} {x y : (E.S R.unit)ᘁ ⟶ W} (h : E.tU ≫ x = E.tU ≫ y) : x = y := by
  rw [← Category.id_comp x, ← Category.id_comp y, ← E.tU_epi, Category.assoc, Category.assoc, h]

theorem S_unit_ne_zero : 𝟙 (E.S R.unit) ≠ 0 := fun h =>
  (Simple.not_isZero (E.S R.unit)) ((IsZero.iff_id_eq_zero _).2 h)

instance simple_dual (k : ι) : Simple ((E.S k)ᘁ : E.C) :=
  Simple.of_iso (E.dual_iso k).some.symm

instance simple_ddual (k : ι) : Simple (((E.S k)ᘁ : E.C)ᘁ : E.C) :=
  Simple.of_iso (PivotalStructure.piv (E.S k)).symm

section Fixed

variable (k : ι)

theorem hom_unit_zero (l : ι) (hl : l ≠ k) (c : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S l) : c = 0 := by
  have h1 : (PivotalStructure.piv (E.S k)).hom ≫
      E.Abend (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C)) (E.θ.inv ≫ c) = 0 :=
    E.hom_S_eq_zero (Ne.symm hl) _
  have h2 : E.Abend (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C)) (E.θ.inv ≫ c) =
      E.Abend (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C)) 0 := by
    rw [← cancel_epi (PivotalStructure.piv (E.S k)).hom, h1]
    simp [Abend]
  have h3 := E.Abend_injective h2
  rw [← cancel_epi E.θ.inv, h3, comp_zero]

theorem exists_cd : ∃ (c : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S k) (d : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit),
    c ≫ d = 𝟙 _ := by
  let c : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S k :=
    E.θ.hom ≫ Ainv E (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C)) (PivotalStructure.piv (E.S k)).inv
  have hc : c ≠ 0 := by
    intro h
    have h' : Ainv E (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C)) (PivotalStructure.piv (E.S k)).inv = 0 := by
      rw [← cancel_epi E.θ.hom, comp_zero]; exact h
    have h'' := congrArg (E.Abend (X := ((E.S k)ᘁ : E.C)) (X' := (((E.S k)ᘁ : E.C)ᘁ : E.C))) h'
    rw [Abend_Ainv] at h''
    have : (PivotalStructure.piv (E.S k)).inv = 0 := by rw [h'']; simp [Abend]
    have hz : 𝟙 (E.S k) = 0 := by
      rw [← Iso.hom_inv_id (PivotalStructure.piv (E.S k)), this, comp_zero]
    exact (Simple.not_isZero (E.S k)) ((IsZero.iff_id_eq_zero _).2 hz)
  obtain ⟨d, hd⟩ := E.split_of_simple R.unit c hc
  exact ⟨c, d, hd⟩

end Fixed

/-! ### Every summand inclusion factors through some `j_X` -/

/-- The pairing used for the label `k`. -/
abbrev Xk (k : ι) : E.C := (E.S k)ᘁ
/-- Its right dual. -/
abbrev Xk' (k : ι) : E.C := ((E.S k)ᘁ : E.C)ᘁ

theorem jX_pr_ne (V : E.C) (k l : ι) (hl : l ≠ k) :
    E.jX (E.Xk k) (E.Xk' k) V ≫ E.pr V l = 0 := by
  rw [← E.endπ_S l V, jX_endπ, Omega_zero E V _ _ (E.hom_unit_zero k l hl), dbend_zero]

instance jX_pr_self (V : E.C) (k : ι) : IsIso (E.jX (E.Xk k) (E.Xk' k) V ≫ E.pr V k) := by
  obtain ⟨c, d, hcd⟩ := E.exists_cd k
  have h1 : ∀ c' : E.S R.unit ⟶ (E.S k)ᘁ ⊗ E.S k, ∃ s : ℂ, c' = s • c := by
    intro c'
    have hc : E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ c) ≠ 0 := by
      intro h
      have : E.θ.inv ≫ c = 0 := E.Abend_injective (h.trans (by simp [Abend]))
      apply E.S_unit_ne_zero
      rw [← hcd, show c = E.θ.hom ≫ (E.θ.inv ≫ c) by simp, this, comp_zero, zero_comp]
    obtain ⟨s, hs⟩ := E.simple_hom_smul _ (E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ c'))
      hc
    refine ⟨s, ?_⟩
    rw [← Abend_smul, ← Linear.comp_smul] at hs
    have := E.Abend_injective hs
    rw [← cancel_epi E.θ.inv, this]
  have h2 : ∀ d' : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit, ∃ r : ℂ, d' = r • d := by
    intro d'
    have hd : E.Bbend (X := E.Xk k) (X' := E.Xk' k)
        (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d) ≠ 0 := by
      intro h
      have h0 : E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d = 0 :=
        E.Bbend_injective (h.trans (by simp [Bbend]))
      have h0' : pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d =
          pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (0 : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit) := by
        rw [pmate_zero]
        apply E.tU_cancel
        rw [h0, comp_zero]
      have := E.pmate_injective h0'
      apply E.S_unit_ne_zero
      rw [← hcd, this, comp_zero]
    obtain ⟨r, hr⟩ := E.simple_hom_smul _ (E.Bbend (X := E.Xk k) (X' := E.Xk' k)
      (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d')) hd
    refine ⟨r, ?_⟩
    rw [← Bbend_smul, ← Linear.comp_smul, ← pmate_smul] at hr
    exact E.pmate_injective (E.tU_cancel (E.Bbend_injective hr))
  have hA : E.Abend (X := E.Xk k) (X' := E.Xk' k) (E.θ.inv ≫ c) ≠ 0 := by
    intro h
    have : E.θ.inv ≫ c = 0 := E.Abend_injective (h.trans (by simp [Abend]))
    apply E.S_unit_ne_zero
    rw [← hcd, show c = E.θ.hom ≫ (E.θ.inv ≫ c) by simp, this, comp_zero, zero_comp]
  have hB : E.Bbend (X := E.Xk k) (X' := E.Xk' k)
      (E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d) ≠ 0 := by
    intro h
    have h0 : E.tU ≫ pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d = 0 :=
      E.Bbend_injective (h.trans (by simp [Bbend]))
    have h0' : pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ d =
        pmate ((E.S k)ᘁ ⊗ E.Xk' k) (E.S R.unit)ᘁ (0 : (E.S k)ᘁ ⊗ E.S k ⟶ E.S R.unit) := by
      rw [pmate_zero]
      apply E.tU_cancel
      rw [h0, comp_zero]
    have := E.pmate_injective h0'
    apply E.S_unit_ne_zero
    rw [← hcd, this, comp_zero]
  have := isIso_of_hom_simple hA
  have := isIso_of_hom_simple hB
  rw [← E.endπ_S k V, jX_endπ, Omega_one E V _ _ c d hcd h1 h2, eV, Category.assoc, tri_comp,
    dbend_tri]
  unfold tri
  infer_instance

theorem inc_factor (V : E.C) (k : ι) :
    E.inc V k = inv (E.jX (E.Xk k) (E.Xk' k) V ≫ E.pr V k) ≫ E.jX (E.Xk k) (E.Xk' k) V := by
  have := E.jX_pr_self V k
  apply biproduct.hom_ext
  intro l
  by_cases hl : l = k
  · subst hl
    rw [biproduct.ι_π_self, Category.assoc, IsIso.inv_hom_id]
  · rw [biproduct.ι_π_ne _ (Ne.symm hl), Category.assoc, E.jX_pr_ne V k l hl, comp_zero]

/-! ### Injectivity of `g ↦ u ≫ g` -/

theorem jX_comp_eq_zero {V : E.C} {Z : Center E.C} (f : E.Rb V ⟶ Z.1)
    (hc : ∀ X : E.C, f ▷ X ≫ (Z.2.β X).hom = E.bV V X ≫ X ◁ f)
    (h : E.uV V ≫ f = 0) (X X' : E.C) [ExactPairing X X'] : E.jX X X' V ≫ f = 0 := by
  calc _ = X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫ (ε_ X X' ▷ E.Rb V ≫ 𝟙_ E.C ◁ f) ⊗≫ 𝟙 _ := by
        simp only [jX]; monoidal
    _ = X' ◁ (E.uV V ▷ X ≫ E.bV V X) ⊗≫ ((X' ⊗ X) ◁ f ≫ ε_ X X' ▷ Z.1) ⊗≫ 𝟙 _ := by
        rw [← whisker_exchange]
    _ = X' ◁ (E.uV V ▷ X ≫ (E.bV V X ≫ X ◁ f)) ⊗≫ ε_ X X' ▷ Z.1 ⊗≫ 𝟙 _ := by monoidal
    _ = X' ◁ ((E.uV V ≫ f) ▷ X ≫ (Z.2.β X).hom) ⊗≫ ε_ X X' ▷ Z.1 ⊗≫ 𝟙 _ := by
        rw [← hc, comp_whiskerRight, Category.assoc]
    _ = 0 := by rw [h]; simp [monoidalComp]

theorem phi_inj' {V : E.C} {Z : Center E.C} (f : E.Rb V ⟶ Z.1)
    (hc : ∀ X : E.C, f ▷ X ≫ (Z.2.β X).hom = E.bV V X ≫ X ◁ f) (h : E.uV V ≫ f = 0) :
    f = 0 := by
  apply biproduct.hom_ext'
  intro k
  rw [comp_zero]
  change E.inc V k ≫ f = 0
  rw [inc_factor, Category.assoc, E.jX_comp_eq_zero f hc h, comp_zero]

theorem phi_inj {V : E.C} {Z : Center E.C} (g : E.ind.obj V ⟶ Z) (h : E.uV V ≫ g.f = 0) :
    g = 0 :=
  Center.Hom.ext (by rw [E.phi_inj' g.f (fun X => g.comm X) h]; rfl)

/-! ### Dimension count -/

/-- `g ↦ u ≫ g`. -/
def PhiL (V : E.C) (Z : Center E.C) : (E.ind.obj V ⟶ Z) →ₗ[ℂ] (V ⟶ Z.1) where
  toFun g := E.uV V ≫ g.f
  map_add' g g' := by
    change E.uV V ≫ (g.f + g'.f) = _
    exact Preadditive.comp_add _ _ _ _ _ _
  map_smul' c g := by
    change E.uV V ≫ (c • g.f) = _
    exact Linear.comp_smul _ _ _ _ _ _

theorem PhiL_injective (V : E.C) (Z : Center E.C) : Function.Injective (E.PhiL V Z) := by
  rw [injective_iff_map_eq_zero]
  intro g hg
  exact E.phi_inj g hg

/-- The adjunction `F ⊣ I` as a linear equivalence. -/
def adjL (V W : E.C) : (E.ind.obj V ⟶ E.ind.obj W) ≃ₗ[ℂ] (E.Rb V ⟶ W) where
  toFun g := g.f ≫ E.cV W
  invFun f := (E.adjFI.homEquiv (E.ind.obj V) W) f
  left_inv g := (E.adjFI.homEquiv (E.ind.obj V) W).apply_symm_apply g
  right_inv f := (E.adjFI.homEquiv (E.ind.obj V) W).symm_apply_apply f
  map_add' g g' := by
    change (g.f + g'.f) ≫ E.cV W = _
    exact Preadditive.add_comp _ _ _ _ _ _
  map_smul' c g := by
    change (c • g.f) ≫ E.cV W = _
    exact Linear.smul_comp _ _ _ _ _ _

/-- Morphisms out of a biproduct. -/
def descLinearEquiv {J : Type} [Fintype J] (f : J → E.C) (W : E.C) :
    ((⨁ f) ⟶ W) ≃ₗ[ℂ] (∀ j, f j ⟶ W) where
  toFun g j := biproduct.ι f j ≫ g
  invFun g := biproduct.desc g
  left_inv g := by apply biproduct.hom_ext'; intro j; simp
  right_inv g := by funext j; simp
  map_add' g g' := by funext j; simp
  map_smul' c g := by funext j; simp

/-- Bending both legs. -/
def bendL (i : ι) (V W : E.C) :
    ((E.S i)ᘁ ⊗ V ⊗ E.S i ⟶ W) ≃ₗ[ℂ] (V ⟶ E.S i ⊗ W ⊗ (E.S i)ᘁ) :=
  { ((tensorLeftHomEquiv (V ⊗ E.S i) (E.S i) (E.S i)ᘁ W).trans
      ((tensorRightHomEquiv V (E.S i) (E.S i)ᘁ (E.S i ⊗ W)).trans
        ((Iso.refl V).homCongr (α_ _ _ _)))) with
    map_add' := fun f g => by
      simp [tensorLeftHomEquiv, tensorRightHomEquiv, Iso.homCongr]
    map_smul' := fun c f => by
      simp [tensorLeftHomEquiv, tensorRightHomEquiv, Iso.homCongr] }

theorem finrank_eq (V W : E.C) :
    Module.finrank ℂ (E.ind.obj V ⟶ E.ind.obj W) = Module.finrank ℂ (V ⟶ E.Rb W) :=
  (E.adjL V W).finrank_eq.trans
    ((Linear.homCongr ℂ (E.Rb_iso V).some (Iso.refl W)).finrank_eq.trans
      ((E.descLinearEquiv _ W).finrank_eq.trans
        ((LinearEquiv.piCongrRight (fun i => E.bendL i V W)).finrank_eq.trans
          (homBiproductLinearEquiv V (fun i => E.S i ⊗ W ⊗ (E.S i)ᘁ)).symm.finrank_eq)))

theorem PhiL_surjective_ind (V W : E.C) : Function.Surjective (E.PhiL V (E.ind.obj W)) := by
  have : FiniteDimensional ℂ (E.ind.obj V ⟶ E.ind.obj W) :=
    LinearEquiv.finiteDimensional (E.adjL V W).symm
  exact (LinearMap.injective_iff_surjective_of_finrank_eq_finrank (E.finrank_eq V W)).1
    (E.PhiL_injective V _)

end SphericalRealization

end AutoTQFT
