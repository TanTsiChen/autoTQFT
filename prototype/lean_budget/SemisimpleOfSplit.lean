import Mathlib

/-!
# Decomposition into simples when monomorphisms split

In an abelian `ℂ`-linear category with finite-dimensional Hom spaces in which every
monomorphism splits, every object is a finite biproduct of simple objects. The proof is by
induction on the dimension of the endomorphism space.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits

universe v u

section SumIso

variable {D : Type u} [Category.{v} D] [Preadditive D] [HasFiniteBiproducts D]
  [HasBinaryBiproducts D]

/-- The inverse components of `biproductSumIso`. -/
def sumInvComp {J₁ J₂ : Type} [Fintype J₁] [Fintype J₂] (f₁ : J₁ → D) (f₂ : J₂ → D) :
    (s : J₁ ⊕ J₂) → (Sum.elim f₁ f₂ s ⟶ (⨁ f₁) ⊞ (⨁ f₂))
  | Sum.inl a => biproduct.ι f₁ a ≫ biprod.inl
  | Sum.inr b => biproduct.ι f₂ b ≫ biprod.inr

@[simp] theorem sumInvComp_inl {J₁ J₂ : Type} [Fintype J₁] [Fintype J₂] (f₁ : J₁ → D)
    (f₂ : J₂ → D) (a : J₁) : sumInvComp f₁ f₂ (Sum.inl a) = biproduct.ι f₁ a ≫ biprod.inl := rfl

@[simp] theorem sumInvComp_inr {J₁ J₂ : Type} [Fintype J₁] [Fintype J₂] (f₁ : J₁ → D)
    (f₂ : J₂ → D) (b : J₂) : sumInvComp f₁ f₂ (Sum.inr b) = biproduct.ι f₂ b ≫ biprod.inr := rfl

/-- The left components of `biproductSumIso`. -/
def sumHomL {J₁ J₂ : Type} [Fintype J₁] [Fintype J₂] (f₁ : J₁ → D) (f₂ : J₂ → D) (a : J₁) :
    f₁ a ⟶ ⨁ (Sum.elim f₁ f₂) :=
  biproduct.ι (Sum.elim f₁ f₂) (Sum.inl a)

/-- The right components of `biproductSumIso`. -/
def sumHomR {J₁ J₂ : Type} [Fintype J₁] [Fintype J₂] (f₁ : J₁ → D) (f₂ : J₂ → D) (b : J₂) :
    f₂ b ⟶ ⨁ (Sum.elim f₁ f₂) :=
  biproduct.ι (Sum.elim f₁ f₂) (Sum.inr b)

/-- A biproduct indexed by a sum is the binary biproduct of the two partial biproducts. -/
def biproductSumIso {J₁ J₂ : Type} [Fintype J₁] [Fintype J₂] (f₁ : J₁ → D) (f₂ : J₂ → D) :
    (⨁ f₁) ⊞ (⨁ f₂) ≅ ⨁ (Sum.elim f₁ f₂) where
  hom := biprod.desc (biproduct.desc (sumHomL f₁ f₂)) (biproduct.desc (sumHomR f₁ f₂))
  inv := biproduct.desc (sumInvComp f₁ f₂)
  hom_inv_id := by
    apply biprod.hom_ext'
    · apply biproduct.hom_ext'; intro a
      simp only [biprod.inl_desc_assoc, biproduct.ι_desc_assoc, Category.comp_id]
      exact (biproduct.ι_desc _ _).trans (sumInvComp_inl f₁ f₂ a)
    · apply biproduct.hom_ext'; intro b
      simp only [biprod.inr_desc_assoc, biproduct.ι_desc_assoc, Category.comp_id]
      exact (biproduct.ι_desc _ _).trans (sumInvComp_inr f₁ f₂ b)
  inv_hom_id := by
    apply biproduct.hom_ext'
    rintro (a | b)
    · rw [biproduct.ι_desc_assoc, Category.comp_id]
      change (biproduct.ι f₁ a ≫ biprod.inl) ≫ _ = _
      rw [Category.assoc, biprod.inl_desc, biproduct.ι_desc]
      rfl
    · rw [biproduct.ι_desc_assoc, Category.comp_id]
      change (biproduct.ι f₂ b ≫ biprod.inr) ≫ _ = _
      rw [Category.assoc, biprod.inr_desc, biproduct.ι_desc]
      rfl

end SumIso

variable {D : Type u} [Category.{v} D] [Abelian D] [HasFiniteBiproducts D]
  [HasBinaryBiproducts D] [Linear ℂ D] [∀ X Y : D, FiniteDimensional ℂ (X ⟶ Y)]

/-- The decomposition property. -/
def HasSimpleDecomp (Z : D) : Prop :=
  ∃ (n : ℕ) (f : Fin n → D), (∀ k, Simple (f k)) ∧ Nonempty (Z ≅ ⨁ f)

theorem hasSimpleDecomp_of_isZero {Z : D} (hZ : IsZero Z) : HasSimpleDecomp Z := by
  refine ⟨0, fun e => Fin.elim0 e, fun e => Fin.elim0 e, ⟨hZ.iso ?_⟩⟩
  exact (IsZero.iff_id_eq_zero _).2 (biproduct.hom_ext' _ _ fun e => Fin.elim0 e)

theorem hasSimpleDecomp_of_simple {Z : D} (hZ : Simple Z) : HasSimpleDecomp Z :=
  ⟨1, fun _ => Z, fun _ => hZ, ⟨(biproductUniqueIso fun _ : Fin 1 => Z).symm⟩⟩

theorem hasSimpleDecomp_of_iso {Z Z' : D} (e : Z ≅ Z') (h : HasSimpleDecomp Z') :
    HasSimpleDecomp Z := by
  obtain ⟨n, f, hf, ⟨e'⟩⟩ := h
  exact ⟨n, f, hf, ⟨e ≪≫ e'⟩⟩

theorem hasSimpleDecomp_biprod {Y Q : D} (hY : HasSimpleDecomp Y) (hQ : HasSimpleDecomp Q) :
    HasSimpleDecomp (Y ⊞ Q) := by
  obtain ⟨n₁, f₁, hf₁, ⟨e₁⟩⟩ := hY
  obtain ⟨n₂, f₂, hf₂, ⟨e₂⟩⟩ := hQ
  refine ⟨n₁ + n₂, Fin.append f₁ f₂, ?_, ⟨biprod.mapIso e₁ e₂ ≪≫ biproductSumIso f₁ f₂ ≪≫
    biproduct.whiskerEquiv finSumFinEquiv (fun s => eqToIso (by rcases s with a | b <;> simp))⟩⟩
  intro k
  rcases finSumFinEquiv.surjective k with ⟨a | b, rfl⟩
  · simpa using hf₁ a
  · simpa using hf₂ b

/-- The endomorphisms of the two summands embed in the endomorphisms of the biproduct. -/
theorem finrank_end_add_le {Y Q Z : D} (e : Z ≅ Y ⊞ Q) :
    Module.finrank ℂ (Y ⟶ Y) + Module.finrank ℂ (Q ⟶ Q) ≤ Module.finrank ℂ (Z ⟶ Z) := by
  let L : ((Y ⟶ Y) × (Q ⟶ Q)) →ₗ[ℂ] (Z ⟶ Z) :=
    { toFun := fun p => e.hom ≫ biprod.map p.1 p.2 ≫ e.inv
      map_add' := by
        intro p q
        have : biprod.map (p.1 + q.1) (p.2 + q.2) = biprod.map p.1 p.2 + biprod.map q.1 q.2 := by
          apply biprod.hom_ext' <;> simp
        simp [this]
      map_smul' := by
        intro c p
        have : biprod.map (c • p.1) (c • p.2) = c • biprod.map p.1 p.2 := by
          apply biprod.hom_ext' <;> simp
        simp [this] }
  have hL : Function.Injective L := by
    rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
    rintro ⟨a, b⟩ h
    have h' : biprod.map a b = 0 := by
      have := congrArg (fun k => e.inv ≫ k ≫ e.hom) h
      simpa [L] using this
    have ha : a = 0 := by
      have := congrArg (fun k => biprod.inl ≫ k ≫ biprod.fst) h'
      simpa using this
    have hb : b = 0 := by
      have := congrArg (fun k => biprod.inr ≫ k ≫ biprod.snd) h'
      simpa using this
    simp [ha, hb]
  have := LinearMap.finrank_le_finrank_of_injective hL
  rwa [Module.finrank_prod] at this

theorem finrank_end_pos {Y : D} (hY : ¬ IsZero Y) : 0 < Module.finrank ℂ (Y ⟶ Y) := by
  rw [Module.finrank_pos_iff_exists_ne_zero]
  exact ⟨𝟙 Y, fun h => hY ((IsZero.iff_id_eq_zero _).2 h)⟩

theorem exists_proper_sub {Z : D} (hz : ¬ IsZero Z) (hs : ¬ Simple Z) :
    ∃ (Y : D) (i : Y ⟶ Z), Mono i ∧ i ≠ 0 ∧ ¬ IsIso i := by
  by_contra hcon
  push Not at hcon
  apply hs
  constructor
  intro Y f hf
  constructor
  · intro hiso h0
    apply hz
    rw [IsZero.iff_id_eq_zero]
    have := IsIso.inv_hom_id f
    simp only [h0, comp_zero] at this
    exact this.symm
  · intro h0
    exact hcon Y f hf h0

theorem hasSimpleDecomp_of_split
    (hsplit : ∀ {A B : D} (m : A ⟶ B) [Mono m], ∃ r : B ⟶ A, m ≫ r = 𝟙 A) :
    ∀ (N : ℕ) (Z : D), Module.finrank ℂ (Z ⟶ Z) ≤ N → HasSimpleDecomp Z := by
  intro N
  induction N with
  | zero =>
    intro Z hZ
    apply hasSimpleDecomp_of_isZero
    by_contra h
    have := finrank_end_pos h
    omega
  | succ N ih =>
    intro Z hZ
    by_cases hz : IsZero Z
    · exact hasSimpleDecomp_of_isZero hz
    by_cases hs : Simple Z
    · exact hasSimpleDecomp_of_simple hs
    obtain ⟨Y, i, hi, hi0, hiso⟩ := exists_proper_sub hz hs
    obtain ⟨r, hr⟩ := hsplit i
    let S := ShortComplex.mk i (cokernel.π i) (cokernel.condition i)
    have hS : S.Exact := ShortComplex.exact_cokernel i
    let sp := ShortComplex.Splitting.ofExactOfRetraction S hS r hr (by dsimp [S]; infer_instance)
    let e : Z ≅ Y ⊞ cokernel i := sp.isoBinaryBiproduct
    have hY : ¬ IsZero Y := fun h => hi0 (h.eq_of_src _ _)
    have hQ : ¬ IsZero (cokernel i) := by
      intro h
      have : Epi i := Preadditive.epi_of_isZero_cokernel i h
      exact hiso (isIso_of_mono_of_epi i)
    have h1 := finrank_end_add_le e
    have h2 := finrank_end_pos hY
    have h3 := finrank_end_pos hQ
    exact hasSimpleDecomp_of_iso e
      (hasSimpleDecomp_biprod (ih Y (by omega)) (ih (cokernel i) (by omega)))

end AutoTQFT
