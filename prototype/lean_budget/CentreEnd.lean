import SphericalRealization
import CentreMate

/-!
# The induction object as an end

For a fusion realization, `Rb V = ⨁ᵢ Sᵢ ⊗ V ⊗ Sᵢᘁ` carries projections
`endπ X X' V : Rb V ⟶ X ⊗ V ⊗ X'` for every exact pairing `(X, X')`, dinatural in `X`.
Every dinatural family factors uniquely through them.
-/

noncomputable section

namespace CategoryTheory

open MonoidalCategory

section Tri

variable {C : Type*} [Category C] [MonoidalCategory C]

/-- The morphism `a ⊗ V ⊗ b`. -/
def tri {A A' B B' : C} (a : A ⟶ A') (V : C) (b : B ⟶ B') : A ⊗ V ⊗ B ⟶ A' ⊗ V ⊗ B' :=
  a ⊗ₘ (V ◁ b)

@[reassoc (attr := simp)]
theorem tri_comp {A A' A'' B B' B'' : C} (a : A ⟶ A') (a' : A' ⟶ A'') (V : C) (b : B ⟶ B')
    (b' : B' ⟶ B'') : tri a V b ≫ tri a' V b' = tri (a ≫ a') V (b ≫ b') := by
  simp [tri, ← tensorHom_comp_tensorHom]

@[simp]
theorem tri_id (A V B : C) : tri (𝟙 A) V (𝟙 B) = 𝟙 _ := by
  simp [tri]

theorem tri_eq {A A' B B' : C} (a : A ⟶ A') (V : C) (b : B ⟶ B') :
    tri a V b = a ▷ (V ⊗ B) ≫ A' ◁ V ◁ b :=
  MonoidalCategory.tensorHom_def _ _

section Linear

variable [Preadditive C] [MonoidalPreadditive C]

theorem tri_add_left {A A' B B' : C} (a a' : A ⟶ A') (V : C) (b : B ⟶ B') :
    tri (a + a') V b = tri a V b + tri a' V b := by
  simp [tri, MonoidalPreadditive.add_tensor]

theorem tri_add_right {A A' B B' : C} (a : A ⟶ A') (V : C) (b b' : B ⟶ B') :
    tri a V (b + b') = tri a V b + tri a V b' := by
  simp [tri, MonoidalPreadditive.tensor_add]

theorem tri_sum_left {A A' B B' : C} {J : Type*} (s : Finset J) (a : J → (A ⟶ A')) (V : C)
    (b : B ⟶ B') : tri (∑ j ∈ s, a j) V b = ∑ j ∈ s, tri (a j) V b := by
  simp [tri, sum_tensor]

theorem tri_sum_right {A A' B B' : C} {J : Type*} (s : Finset J) (a : A ⟶ A') (V : C)
    (b : J → (B ⟶ B')) : tri a V (∑ j ∈ s, b j) = ∑ j ∈ s, tri a V (b j) := by
  simp [tri, tensor_sum, whiskerLeft_sum]

theorem tri_smul_left {A A' B B' : C} {R : Type*} [Semiring R] [Linear R C] [MonoidalLinear R C]
    (r : R) (a : A ⟶ A') (V : C) (b : B ⟶ B') : tri (r • a) V b = r • tri a V b := by
  simp [tri_eq]

theorem tri_smul_right {A A' B B' : C} {R : Type*} [Semiring R] [Linear R C] [MonoidalLinear R C]
    (r : R) (a : A ⟶ A') (V : C) (b : B ⟶ B') : tri a V (r • b) = r • tri a V b := by
  simp [tri_eq]

@[simp]
theorem tri_zero_left {A A' B B' : C} (V : C) (b : B ⟶ B') : tri (0 : A ⟶ A') V b = 0 := by
  simp [tri]

@[simp]
theorem tri_zero_right {A A' B B' : C} (a : A ⟶ A') (V : C) : tri a V (0 : B ⟶ B') = 0 := by
  simp [tri]

end Linear

end Tri

end CategoryTheory

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-! ### Complete families -/

/-- Multiplicities of a chosen decomposition. -/
def famM (X : E.C) : ι → ℕ := (E.decomp X).choose

/-- A chosen decomposition into the labelled simples. -/
def famE (X : E.C) : X ≅ ⨁ fun p : (Σ i, Fin (E.famM X i)) => E.S p.1 :=
  (E.decomp X).choose_spec.some

/-- Inclusions of the summands of a chosen decomposition. -/
def fι (X : E.C) (p : Σ i, Fin (E.famM X i)) : E.S p.1 ⟶ X :=
  biproduct.ι (fun p : (Σ i, Fin (E.famM X i)) => E.S p.1) p ≫ (E.famE X).inv

/-- Projections onto the summands of a chosen decomposition. -/
def fp (X : E.C) (p : Σ i, Fin (E.famM X i)) : X ⟶ E.S p.1 :=
  (E.famE X).hom ≫ biproduct.π (fun p : (Σ i, Fin (E.famM X i)) => E.S p.1) p

theorem f_total (X : E.C) : ∑ p, E.fp X p ≫ E.fι X p = 𝟙 X := by
  have h : (E.famE X).hom ≫ (∑ p, biproduct.π (fun p : (Σ i, Fin (E.famM X i)) => E.S p.1) p ≫
        biproduct.ι (fun p : (Σ i, Fin (E.famM X i)) => E.S p.1) p) ≫ (E.famE X).inv = 𝟙 X := by
    simp
  rw [← h, Preadditive.sum_comp, Preadditive.comp_sum]
  simp only [fp, fι, Category.assoc]

/-- Schur's lemma for the labelled simples. -/
theorem hom_S_eq_zero {i j : ι} (h : i ≠ j) (c : E.S i ⟶ E.S j) : c = 0 := by
  by_contra hc
  have := isIso_of_hom_simple hc
  exact h (E.separates i j ⟨asIso c⟩)

theorem hom_S_self (i : ι) (c : E.S i ⟶ E.S i) : ∃ t : ℂ, c = t • 𝟙 _ := by
  obtain ⟨t, ht⟩ := endomorphism_simple_eq_smul_id ℂ c
  exact ⟨t, ht.symm⟩

/-! ### The object and its projections -/

/-- The underlying object of the induction, `⨁ᵢ Sᵢ ⊗ V ⊗ Sᵢᘁ`. -/
abbrev Rb (V : E.C) : E.C := ⨁ fun i => E.S i ⊗ V ⊗ (E.S i)ᘁ

/-- Summand projection. -/
abbrev pr (V : E.C) (i : ι) : E.Rb V ⟶ E.S i ⊗ V ⊗ (E.S i)ᘁ :=
  biproduct.π (fun i => E.S i ⊗ V ⊗ (E.S i)ᘁ) i

/-- Summand inclusion. -/
abbrev inc (V : E.C) (i : ι) : E.S i ⊗ V ⊗ (E.S i)ᘁ ⟶ E.Rb V :=
  biproduct.ι (fun i => E.S i ⊗ V ⊗ (E.S i)ᘁ) i

/-- The end projections. -/
def endπ (X X' : E.C) [ExactPairing X X'] (V : E.C) : E.Rb V ⟶ X ⊗ V ⊗ X' :=
  ∑ p, E.pr V p.1 ≫ tri (E.fι X p) V (pmate X' (E.S p.1)ᘁ (E.fp X p))

/-- Dinaturality of the summand projections along maps of simples. -/
theorem pr_dinat (V : E.C) {i j : ι} (c : E.S i ⟶ E.S j) :
    E.pr V i ≫ tri c V (𝟙 _) = E.pr V j ≫ tri (𝟙 _) V (pmate (E.S i)ᘁ (E.S j)ᘁ c) := by
  by_cases h : i = j
  · subst h
    obtain ⟨t, rfl⟩ := E.hom_S_self i c
    rw [pmate_smul, pmate_id, tri_smul_left, tri_smul_right]
  · rw [E.hom_S_eq_zero h c]
    simp

theorem endπ_S (i : ι) (V : E.C) : E.endπ (E.S i) (E.S i)ᘁ V = E.pr V i := by
  have key : ∀ p : (Σ j, Fin (E.famM (E.S i) j)),
      E.pr V p.1 ≫ tri (E.fι (E.S i) p) V (pmate (E.S i)ᘁ (E.S p.1)ᘁ (E.fp (E.S i) p)) =
        E.pr V i ≫ tri (𝟙 _) V (pmate (E.S i)ᘁ (E.S i)ᘁ (E.fp (E.S i) p ≫ E.fι (E.S i) p)) := by
    intro p
    calc _ = E.pr V p.1 ≫ tri (E.fι (E.S i) p) V (𝟙 _) ≫
          tri (𝟙 _) V (pmate (E.S i)ᘁ (E.S p.1)ᘁ (E.fp (E.S i) p)) := by
            rw [tri_comp]; simp
      _ = E.pr V i ≫ tri (𝟙 _) V (pmate (E.S p.1)ᘁ (E.S i)ᘁ (E.fι (E.S i) p)) ≫
          tri (𝟙 _) V (pmate (E.S i)ᘁ (E.S p.1)ᘁ (E.fp (E.S i) p)) := by
            rw [reassoc_of% (E.pr_dinat V (E.fι (E.S i) p))]
      _ = _ := by
            rw [tri_comp, pmate_comp (X' := (E.S i)ᘁ) (Y' := (E.S p.1)ᘁ) (Z' := (E.S i)ᘁ)]
            simp
  simp only [endπ, key]
  rw [← Preadditive.comp_sum, ← tri_sum_right,
    ← pmate_sum, E.f_total, pmate_id, tri_id, Category.comp_id]

theorem endπ_dinat (X X' Y Y' : E.C) [ExactPairing X X'] [ExactPairing Y Y'] (f : X ⟶ Y)
    (V : E.C) :
    E.endπ X X' V ≫ tri f V (𝟙 X') = E.endπ Y Y' V ≫ tri (𝟙 Y) V (pmate X' Y' f) := by
  have term : ∀ (p : Σ i, Fin (E.famM X i)) (q : Σ i, Fin (E.famM Y i)),
      E.pr V p.1 ≫ tri ((E.fι X p ≫ f ≫ E.fp Y q) ≫ E.fι Y q) V
        (pmate X' (E.S p.1)ᘁ (E.fp X p)) =
      E.pr V q.1 ≫ tri (E.fι Y q) V
        (pmate X' (E.S q.1)ᘁ (E.fp X p ≫ E.fι X p ≫ f ≫ E.fp Y q)) := by
    intro p q
    calc _ = E.pr V p.1 ≫ tri (E.fι X p ≫ f ≫ E.fp Y q) V (𝟙 _) ≫
          tri (E.fι Y q) V (pmate X' (E.S p.1)ᘁ (E.fp X p)) := by rw [tri_comp]; simp
      _ = E.pr V q.1 ≫ tri (𝟙 _) V (pmate (E.S p.1)ᘁ (E.S q.1)ᘁ (E.fι X p ≫ f ≫ E.fp Y q)) ≫
          tri (E.fι Y q) V (pmate X' (E.S p.1)ᘁ (E.fp X p)) := by
            rw [reassoc_of% (E.pr_dinat V (E.fι X p ≫ f ≫ E.fp Y q))]
      _ = _ := by
            rw [tri_comp, pmate_comp (X' := X') (Y' := (E.S p.1)ᘁ) (Z' := (E.S q.1)ᘁ)]
            simp
  have hf : ∀ p : (Σ i, Fin (E.famM X i)),
      E.fι X p ≫ f = ∑ q, (E.fι X p ≫ f ≫ E.fp Y q) ≫ E.fι Y q := by
    intro p
    rw [← Category.comp_id (E.fι X p ≫ f), ← E.f_total Y, Preadditive.comp_sum]
    simp only [Category.assoc]
  calc _ = ∑ p, ∑ q, E.pr V p.1 ≫ tri ((E.fι X p ≫ f ≫ E.fp Y q) ≫ E.fι Y q) V
        (pmate X' (E.S p.1)ᘁ (E.fp X p)) := by
          rw [endπ, Preadditive.sum_comp]
          refine Finset.sum_congr rfl fun p _ => ?_
          rw [Category.assoc, tri_comp, Category.comp_id, hf p, tri_sum_left,
            Preadditive.comp_sum]
    _ = ∑ q, ∑ p, E.pr V q.1 ≫ tri (E.fι Y q) V
        (pmate X' (E.S q.1)ᘁ (E.fp X p ≫ E.fι X p ≫ f ≫ E.fp Y q)) := by
          rw [Finset.sum_comm]; simp only [term]
    _ = ∑ q, E.pr V q.1 ≫ tri (E.fι Y q) V (pmate X' (E.S q.1)ᘁ (f ≫ E.fp Y q)) := by
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [← Preadditive.comp_sum, ← tri_sum_right, ← pmate_sum]
          congr 3
          simp only [← Category.assoc]
          rw [← Preadditive.sum_comp, ← Preadditive.sum_comp, E.f_total,
            Category.id_comp]
    _ = _ := by
          rw [endπ, Preadditive.sum_comp]
          refine Finset.sum_congr rfl fun q _ => ?_
          rw [Category.assoc, tri_comp, Category.comp_id,
            pmate_comp (X' := X') (Y' := Y') (Z' := (E.S q.1)ᘁ)]

/-! ### Factorisation of dinatural families -/

section Lift

variable (G : E.C ⥤ E.C) (A V : E.C)

/-- A family of maps into `G (X ⊗ V ⊗ X')`, dinatural in the exact pairing `(X, X')`. -/
def Dinat (φ : ∀ (X X' : E.C) [ExactPairing X X'], A ⟶ G.obj (X ⊗ V ⊗ X')) : Prop :=
  ∀ (X X' Y Y' : E.C) [ExactPairing X X'] [ExactPairing Y Y'] (f : X ⟶ Y),
    φ X X' ≫ G.map (tri f V (𝟙 X')) = φ Y Y' ≫ G.map (tri (𝟙 Y) V (pmate X' Y' f))

/-- The factorisation of a dinatural family through the end. -/
def lift (φ : ∀ (X X' : E.C) [ExactPairing X X'], A ⟶ G.obj (X ⊗ V ⊗ X')) : A ⟶ G.obj (E.Rb V) :=
  ∑ i, φ (E.S i) (E.S i)ᘁ ≫ G.map (E.inc V i)

variable [G.Additive]

theorem lift_pr (φ : ∀ (X X' : E.C) [ExactPairing X X'], A ⟶ G.obj (X ⊗ V ⊗ X')) (j : ι) :
    E.lift G A V φ ≫ G.map (E.pr V j) = φ (E.S j) (E.S j)ᘁ := by
  rw [lift, Preadditive.sum_comp, Finset.sum_eq_single j]
  · rw [Category.assoc, ← G.map_comp, biproduct.ι_π_self, G.map_id, Category.comp_id]
  · intro i _ hij
    rw [Category.assoc, ← G.map_comp, biproduct.ι_π_ne _ hij, G.map_zero, Limits.comp_zero]
  · simp

theorem lift_endπ (φ : ∀ (X X' : E.C) [ExactPairing X X'], A ⟶ G.obj (X ⊗ V ⊗ X'))
    (hφ : E.Dinat G A V φ) (X X' : E.C) [ExactPairing X X'] :
    E.lift G A V φ ≫ G.map (E.endπ X X' V) = φ X X' := by
  rw [endπ, G.map_sum, Preadditive.comp_sum]
  have : ∀ p : (Σ i, Fin (E.famM X i)), E.lift G A V φ ≫
      G.map (E.pr V p.1 ≫ tri (E.fι X p) V (pmate X' (E.S p.1)ᘁ (E.fp X p))) =
      φ X X' ≫ G.map (tri (𝟙 X) V (pmate X' X' (E.fp X p ≫ E.fι X p))) := by
    intro p
    rw [G.map_comp, reassoc_of% (E.lift_pr G A V φ p.1)]
    calc _ = φ (E.S p.1) (E.S p.1)ᘁ ≫ G.map (tri (E.fι X p) V (𝟙 _)) ≫
          G.map (tri (𝟙 X) V (pmate X' (E.S p.1)ᘁ (E.fp X p))) := by
            rw [← G.map_comp, tri_comp]; simp
      _ = _ := by
            rw [reassoc_of% (hφ (E.S p.1) (E.S p.1)ᘁ X X' (E.fι X p)), ← G.map_comp, tri_comp,
              pmate_comp (X' := X') (Y' := (E.S p.1)ᘁ) (Z' := X')]
            simp
  simp only [this]
  rw [← Preadditive.comp_sum, ← G.map_sum, ← tri_sum_right, ← pmate_sum, E.f_total, pmate_id,
    tri_id, G.map_id, Category.comp_id]

theorem hom_ext_pr {g g' : A ⟶ G.obj (E.Rb V)}
    (h : ∀ i, g ≫ G.map (E.pr V i) = g' ≫ G.map (E.pr V i)) : g = g' := by
  have hid : G.map (𝟙 (E.Rb V)) = ∑ i, G.map (E.pr V i) ≫ G.map (E.inc V i) := by
    rw [← biproduct.total, G.map_sum]
    simp only [G.map_comp]
  rw [← Category.comp_id g, ← Category.comp_id g', ← G.map_id, hid, Preadditive.comp_sum,
    Preadditive.comp_sum]
  simp only [← Category.assoc, h]

theorem hom_ext_endπ {g g' : A ⟶ G.obj (E.Rb V)}
    (h : ∀ (X X' : E.C) [ExactPairing X X'],
      g ≫ G.map (E.endπ X X' V) = g' ≫ G.map (E.endπ X X' V)) : g = g' :=
  E.hom_ext_pr G A V fun i => by simpa only [E.endπ_S] using h (E.S i) (E.S i)ᘁ

end Lift

end SphericalRealization

end AutoTQFT
