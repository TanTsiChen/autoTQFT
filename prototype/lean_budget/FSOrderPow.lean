import FSOrder
import CentreLayer2Core

/-!
# `(E_V^{(n)})^n = id`

Ng–Schauenburg, *Higher Frobenius–Schur indicators for pivotal categories*, Thm 5.1: the
indicator endomorphism `fsEnd V n` of `Hom(𝟙, V^{⊗(n+1)})` has order dividing `n + 1`.
The proof iterates `nsRot_tensor` (rotation is monoidal), using the concatenation isomorphisms
`V^{⊗j} ⊗ V^{⊗k} ≅ V^{⊗(k+j)}`.
-/

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

section General

variable {C : Type*} [Category C] [MonoidalCategory C]

/-- Concatenation `V^{⊗j} ⊗ V^{⊗k} ≅ V^{⊗(k+j)}`. -/
def tpowCat (V : C) : ∀ j k : ℕ, tpow V j ⊗ tpow V k ≅ tpow V (k + j)
  | 0, k => λ_ (tpow V k)
  | j + 1, k => α_ V (tpow V j) (tpow V k) ≪≫ whiskerLeftIso V (tpowCat V j k)

theorem tpowCat_zero_right (V : C) : ∀ k : ℕ,
    (tpowCat V k 0).hom ≫ eqToHom (congrArg (tpow V) (Nat.zero_add k)) = (ρ_ (tpow V k)).hom
  | 0 => by
      change (λ_ (𝟙_ C)).hom ≫ 𝟙 _ = (ρ_ (𝟙_ C)).hom
      simp [unitors_equal]
  | k + 1 => by
      have ih := tpowCat_zero_right V k
      have he : eqToHom (congrArg (tpow V) (Nat.zero_add (k + 1))) =
          V ◁ eqToHom (congrArg (tpow V) (Nat.zero_add k)) := by
        rw [whiskerLeft_eqToHom]; rfl
      rw [he]
      change ((α_ V (tpow V k) (𝟙_ C)).hom ≫ V ◁ (tpowCat V k 0).hom) ≫ V ◁ eqToHom _ = (ρ_ (V ⊗ tpow V k)).hom
      erw [Category.assoc, ← whiskerLeft_comp, ih]
      simp

theorem tpowCat_succIso (V : C) : ∀ j k : ℕ,
    (tpowCat V j k).hom ▷ V ≫ (tpowSuccIso V (k + j)).hom =
      (α_ (tpow V j) (tpow V k) V).hom ≫ tpow V j ◁ (tpowSuccIso V k).hom ≫
        (tpowCat V j (k + 1)).hom ≫ eqToHom (congrArg (tpow V) (Nat.add_right_comm k 1 j))
  | 0, k => by
      change (λ_ (tpow V k)).hom ▷ V ≫ (tpowSuccIso V k).hom = (α_ (𝟙_ C) (tpow V k) V).hom ≫
        𝟙_ C ◁ (tpowSuccIso V k).hom ≫ (λ_ (V ⊗ tpow V k)).hom ≫ eqToHom rfl
      rw [eqToHom_refl, Category.comp_id]
      monoidal
  | j + 1, k => by
      have ih := tpowCat_succIso V j k
      have he : eqToHom (congrArg (tpow V) (Nat.add_right_comm k 1 (j + 1))) =
          V ◁ eqToHom (congrArg (tpow V) (Nat.add_right_comm k 1 j)) := by
        rw [whiskerLeft_eqToHom]; rfl
      rw [he]
      change ((α_ V (tpow V j) (tpow V k)).hom ≫ V ◁ (tpowCat V j k).hom) ▷ V ≫
          ((α_ V (tpow V (k + j)) V).hom ≫ V ◁ (tpowSuccIso V (k + j)).hom) =
        (α_ (V ⊗ tpow V j) (tpow V k) V).hom ≫ (V ⊗ tpow V j) ◁ (tpowSuccIso V k).hom ≫
          ((α_ V (tpow V j) (tpow V (k + 1))).hom ≫ V ◁ (tpowCat V j (k + 1)).hom) ≫ V ◁ eqToHom _
      erw [comp_whiskerRight, Category.assoc, associator_naturality_middle_assoc,
        ← whiskerLeft_comp, ih]
      erw [whiskerLeft_comp, whiskerLeft_comp, whiskerLeft_comp]
      erw [pentagon_assoc, ← associator_naturality_right_assoc,
        Category.assoc (α_ V (tpow V j) (tpow V (k + 1))).hom]
      rfl

theorem tpowCat_succ_left (V : C) : ∀ k j : ℕ,
    (α_ (tpow V k) V (tpow V j)).inv ≫ (tpowSuccIso V k).hom ▷ tpow V j ≫
        (tpowCat V (k + 1) j).hom =
      (tpowCat V k (j + 1)).hom ≫ eqToHom (congrArg (tpow V) (Nat.add_right_comm j 1 k))
  | 0, j => by
      change (α_ (𝟙_ C) V (tpow V j)).inv ≫ ((λ_ V).hom ≫ (ρ_ V).inv) ▷ tpow V j ≫
          ((α_ V (𝟙_ C) (tpow V j)).hom ≫ V ◁ (λ_ (tpow V j)).hom) =
        (λ_ (V ⊗ tpow V j)).hom ≫ eqToHom rfl
      rw [eqToHom_refl, Category.comp_id]
      monoidal
  | k + 1, j => by
      have ih := tpowCat_succ_left V k j
      have he : eqToHom (congrArg (tpow V) (Nat.add_right_comm j 1 (k + 1))) =
          V ◁ eqToHom (congrArg (tpow V) (Nat.add_right_comm j 1 k)) := by
        rw [whiskerLeft_eqToHom]; rfl
      rw [he]
      change (α_ (V ⊗ tpow V k) V (tpow V j)).inv ≫
          ((α_ V (tpow V k) V).hom ≫ V ◁ (tpowSuccIso V k).hom) ▷ tpow V j ≫
          ((α_ V (V ⊗ tpow V k) (tpow V j)).hom ≫ V ◁ (tpowCat V (k + 1) j).hom) =
        ((α_ V (tpow V k) (V ⊗ tpow V j)).hom ≫ V ◁ (tpowCat V k (j + 1)).hom) ≫ V ◁ eqToHom _
      have key : (α_ (V ⊗ tpow V k) V (tpow V j)).inv ≫
          ((α_ V (tpow V k) V).hom ≫ V ◁ (tpowSuccIso V k).hom) ▷ tpow V j ≫
          (α_ V (V ⊗ tpow V k) (tpow V j)).hom =
          (α_ V (tpow V k) (V ⊗ tpow V j)).hom ≫ V ◁ ((α_ (tpow V k) V (tpow V j)).inv ≫
            (tpowSuccIso V k).hom ▷ tpow V j) := by
        monoidal
      erw [← Category.assoc, ← Category.assoc, Category.assoc _ _ (α_ V (V ⊗ tpow V k) (tpow V j)).hom, key]
      erw [Category.assoc, ← whiskerLeft_comp, Category.assoc, ih, whiskerLeft_comp]
      exact (Category.assoc _ _ _).symm

variable [RigidCategory C] [PivotalStructure C]

theorem fsRot_eq_nsRot (V T : C) (f : 𝟙_ C ⟶ V ⊗ T) : fsRot V T f = nsRot V T f := rfl

/-- One application of `fsEnd` moves one more factor across the rotation. -/
theorem fsEnd_step (V : C) (j k : ℕ) (f : 𝟙_ C ⟶ tpow V k ⊗ tpow V (j + 1)) :
    fsEnd V (k + j) (nsRot (tpow V k) (tpow V (j + 1)) f ≫ (tpowCat V (j + 1) k).hom) =
      nsRot (tpow V (k + 1)) (tpow V j)
          (f ≫ (α_ (tpow V k) V (tpow V j)).inv ≫ (tpowSuccIso V k).hom ▷ tpow V j) ≫
        (tpowCat V j (k + 1)).hom ≫ eqToHom (congrArg (tpow V) (Nat.add_right_comm k 1 j)) := by
  change nsRot V (tpow V (k + j)) (nsRot (tpow V k) (V ⊗ tpow V j) f ≫
      (α_ V (tpow V j) (tpow V k)).hom ≫ V ◁ (tpowCat V j k).hom) ≫
      (tpowSuccIso V (k + j)).hom = _
  rw [← Category.assoc (nsRot (tpow V k) (V ⊗ tpow V j) f)]
  have hT := nsRot_tensor (tpow V k) V (tpow V j) f
  have hD := nsRot_dinat (tpowSuccIso V k).hom (f ≫ (α_ (tpow V k) V (tpow V j)).inv)
  have h2 := tpowCat_succIso V j k
  rw [nsRot_whiskerLeft, hT]
  erw [← Category.assoc f, hD]
  simp only [Category.assoc]
  erw [h2, Iso.inv_hom_id_assoc]
  exact (Category.assoc _ _ _).symm

theorem fsEnd_iterate_aux (V : C) : ∀ (j k n : ℕ) (h : k + j = n + 1)
    (f : 𝟙_ C ⟶ tpow V k ⊗ tpow V j),
    (fsEnd V n)^[j] (nsRot (tpow V k) (tpow V j) f ≫ (tpowCat V j k).hom ≫
        eqToHom (congrArg (tpow V) h)) =
      f ≫ (tpowCat V k j).hom ≫ eqToHom (congrArg (tpow V) (by omega : j + k = n + 1))
  | 0, k, n, h, f => by
      have key : ∀ g : 𝟙_ C ⟶ tpow V k ⊗ 𝟙_ C,
          nsRot (tpow V k) (𝟙_ C) g ≫ (λ_ (tpow V k)).hom = g ≫ (ρ_ (tpow V k)).hom := by
        intro g
        have := nsRot_unit_vec (g ≫ (ρ_ (tpow V k)).hom)
        simp only [Category.assoc, Iso.hom_inv_id, Category.comp_id] at this
        rw [this]; simp
      have hc := tpowCat_zero_right V k
      simp only [Function.iterate_zero, id_eq]
      rw [← eqToHom_trans (congrArg (tpow V) (Nat.zero_add k)) (congrArg (tpow V) h)]
      erw [reassoc_of% hc, ← Category.assoc, key f]
      exact Category.assoc _ _ _
  | j + 1, k, n, h, f => by
      obtain rfl : n = k + j := by omega
      rw [Function.iterate_succ_apply, eqToHom_refl, Category.comp_id, fsEnd_step]
      rw [fsEnd_iterate_aux V j (k + 1) (k + j) (Nat.add_right_comm k 1 j)]
      have hb := tpowCat_succ_left V k j
      have hb' : ((α_ (tpow V k) V (tpow V j)).inv ≫ (tpowSuccIso V k).hom ▷ tpow V j) ≫
          (tpowCat V (k + 1) j).hom ≫ eqToHom (congrArg (tpow V) (by omega : j + (k + 1) = k + j + 1)) =
          (tpowCat V k (j + 1)).hom ≫ eqToHom (congrArg (tpow V) (by omega : j + 1 + k = k + j + 1)) := by
        exact ((Category.assoc _ _ _).symm.trans
          (congrArg (· ≫ eqToHom _) ((Category.assoc _ _ _).trans hb))).trans
          ((Category.assoc _ _ _).trans (congrArg _ (eqToHom_trans _ _)))
      exact (Category.assoc _ _ _).trans (congrArg (f ≫ ·) hb')

/-- **Ng–Schauenburg Thm 5.1**: `(E_V^{(n+1)})^{n+1} = id`. -/
theorem fsEnd_iterate_eq_id (V : C) (n : ℕ) (x : 𝟙_ C ⟶ tpow V (n + 1)) :
    (fsEnd V n)^[n + 1] x = x := by
  have h := fsEnd_iterate_aux V (n + 1) 0 n (by omega) (x ≫ (λ_ (tpow V (n + 1))).inv)
  have hU := nsRot_unit_left (tpow V (n + 1)) x
  have hc := tpowCat_zero_right V (n + 1)
  have hx : nsRot (tpow V 0) (tpow V (n + 1)) (x ≫ (λ_ _).inv) ≫ (tpowCat V (n + 1) 0).hom ≫
      eqToHom (congrArg (tpow V) (by omega : 0 + (n + 1) = n + 1)) = x := by
    refine (congrArg (· ≫ _) hU).trans ?_
    erw [hc]
    simp
  have hy : (x ≫ (λ_ (tpow V (n + 1))).inv) ≫ (tpowCat V 0 (n + 1)).hom ≫
      eqToHom (congrArg (tpow V) (by omega : n + 1 + 0 = n + 1)) = x := by
    change (x ≫ (λ_ _).inv) ≫ (λ_ _).hom ≫ eqToHom rfl = x
    simp
  exact (congrArg _ hx).symm.trans (h.trans hy)

end General

end AutoTQFT
