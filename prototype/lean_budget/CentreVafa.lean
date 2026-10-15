import NSTrace
import LinDecomp
import VafaAbstract

/-!
# Vafa's theorem for the centre: the lantern relations

For a complete irredundant list `Zs` of simple objects of the centre with twist scalars `θ`,
the determinant of the twist of `(Z_i ⊗ Z_s) ⊗ Z_s` on `Hom(Z_W, -)`, computed through the
balancing and hexagon axioms, gives
`∏ₘ θₘ^{2 N_{is}^m N_{ms}^W + N_{ss}^m N_{im}^W} = (θ_W θ_i θ_s²)^{∑ₘ N_{is}^m N_{ms}^W}`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module LinDecomp

theorem prod_regroup {N n : ℕ} (κ : Fin N → Fin n) (f : Fin n → ℂ) (e : Fin n → ℕ) :
    ∏ a, f (κ a) ^ e (κ a) = ∏ m, f m ^ ((∑ a, if κ a = m then 1 else 0) * e m) := by
  have h : ∀ m, f m ^ ((∑ a, if κ a = m then 1 else 0) * e m) =
      ∏ a, (if κ a = m then f m ^ e m else 1) := by
    intro m
    rw [Finset.sum_mul, ← Finset.prod_pow_eq_pow_sum]
    refine Finset.prod_congr rfl fun a _ => ?_
    split_ifs <;> simp
  simp only [h]
  rw [Finset.prod_comm]
  refine Finset.prod_congr rfl fun a _ => ?_
  rw [Finset.prod_ite_eq]
  simp

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

theorem centre_smul_f {Y Z : Center E.C} (c : ℂ) (g : Y ⟶ Z) : (c • g).f = c • g.f :=
  Functor.map_smul (Center.forget E.C) c g

theorem twistCentre_f' (Z : Center E.C) : (twistCentre Z).f = twistMor Z := twistCentre_f Z

theorem twistCentre_natural {Y Z : Center E.C} (g : Y ⟶ Z) :
    g ≫ twistCentre Z = twistCentre Y ≫ g := by
  ext
  rw [Center.comp_f, Center.comp_f, twistCentre_f', twistCentre_f', twistMor_natural]

theorem twistCentre_scalar (Z : Center E.C) (c : ℂ) (hc : twistMor Z = c • 𝟙 Z.1) :
    twistCentre Z = c • 𝟙 Z := by
  ext
  rw [twistCentre_f', centre_smul_f, Center.id_f, hc]

theorem twistCentre_tensor (A B : Center E.C) :
    twistCentre (A ⊗ B) = (twistCentre A ⊗ₘ twistCentre B) ≫ mono A B := by
  ext
  rw [twistCentre_f', Center.comp_f, Center.tensor_f, twistCentre_f', twistCentre_f',
    twistMor_tensor, mono, Center.comp_f]
  rfl

variable {n : ℕ} (Zs : Fin n → Center E.C)

/-- A decomposition of an object of the centre into members of the list `Zs`. -/
structure ZDec (T : Center E.C) where
  N : ℕ
  κ : Fin N → Fin n
  p : ∀ a, T ⟶ Zs (κ a)
  q : ∀ a, Zs (κ a) ⟶ T
  qp : ∀ a, q a ≫ p a = 𝟙 _
  qp0 : ∀ a b, a ≠ b → q b ≫ p a = 0
  tot : ∑ a, p a ≫ q a = 𝟙 T

variable {Zs}

/-- The underlying decomposition data. -/
def ZDec.toDec {T : Center E.C} (d : ZDec E Zs T) : Dec T where
  J := Fin d.N
  obj a := Zs (d.κ a)
  p := d.p
  q := d.q
  qp := d.qp
  qp0 := d.qp0
  tot := d.tot

theorem exists_zdec (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    (T : Center E.C) : Nonempty (ZDec E Zs T) := by
  obtain ⟨N, f, hf, ⟨e⟩⟩ := E.centre_semisimple T
  choose κ hκ using fun a => hcomplete (f a) (hf a)
  let u : ∀ a, f a ≅ Zs (κ a) := fun a => (hκ a).some
  refine ⟨⟨N, κ, fun a => e.hom ≫ biproduct.π f a ≫ (u a).hom,
    fun a => (u a).inv ≫ biproduct.ι f a ≫ e.inv, ?_, ?_, ?_⟩⟩
  · intro a
    simp
  · intro a b h
    simp [biproduct.ι_π_ne_assoc _ (Ne.symm h)]
  · simp only [Category.assoc, Iso.hom_inv_id_assoc]
    simp only [← Category.assoc, ← Preadditive.sum_comp]
    simp only [Category.assoc, ← Preadditive.comp_sum]
    rw [biproduct.total, Category.id_comp, Iso.hom_inv_id]

theorem zdec_count (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    {T : Center E.C} (d : ZDec E Zs T) (m : Fin n) :
    finrank ℂ (Zs m ⟶ T) = ∑ a, if d.κ a = m then 1 else 0 := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  rw [finrank_dec d.toDec (Zs m)]
  refine Finset.sum_congr rfl fun a _ => ?_
  change finrank ℂ (Zs m ⟶ Zs (d.κ a)) = _
  have := hsimple m
  have := hsimple (d.κ a)
  rw [finrank_hom_simple_simple ℂ (Zs m) (Zs (d.κ a))]
  by_cases h : d.κ a = m
  · rw [h]; simp
  · have : ¬ Nonempty (Zs m ≅ Zs (d.κ a)) := fun h' => h (hirr _ _ h').symm
    simp [h, this]

theorem twistCentre_zdec {θ : Fin n → ℂ} (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1)
    {T : Center E.C} (d : ZDec E Zs T) :
    twistCentre T = ∑ a, θ (d.κ a) • (d.p a ≫ d.q a) := by
  calc twistCentre T = twistCentre T ≫ ∑ a, d.p a ≫ d.q a := by rw [d.tot, Category.comp_id]
    _ = ∑ a, (d.p a ≫ twistCentre (Zs (d.κ a))) ≫ d.q a := by
        rw [Preadditive.comp_sum]
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [twistCentre_natural, Category.assoc]
    _ = _ := by
        refine Finset.sum_congr rfl fun a _ => ?_
        rw [E.twistCentre_scalar _ _ (hθ _), Linear.comp_smul, Category.comp_id,
          Linear.smul_comp]

theorem det_twist_whiskerRight (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) {T : Center E.C} (d : ZDec E Zs T)
    (C W : Center E.C) :
    LinearMap.det (Linear.rightComp ℂ W (twistCentre T ▷ C)) =
      ∏ m, θ m ^ (finrank ℂ (Zs m ⟶ T) * finrank ℂ (W ⟶ Zs m ⊗ C)) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  rw [det_dec (d.toDec.whiskerRight C) W (fun a => θ (d.κ a)) _
    (by rw [E.twistCentre_zdec hθ d]; exact d.toDec.blocks_whiskerRight C _)]
  simp only [zdec_count E hsimple hirr d]
  exact prod_regroup d.κ θ (fun m => finrank ℂ (W ⟶ Zs m ⊗ C))

theorem det_twist_whiskerLeft (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) {T : Center E.C} (d : ZDec E Zs T)
    (X W : Center E.C) :
    LinearMap.det (Linear.rightComp ℂ W (X ◁ twistCentre T)) =
      ∏ m, θ m ^ (finrank ℂ (Zs m ⟶ T) * finrank ℂ (W ⟶ X ⊗ Zs m)) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  rw [det_dec (d.toDec.whiskerLeft X) W (fun a => θ (d.κ a)) _
    (by rw [E.twistCentre_zdec hθ d]; exact d.toDec.blocks_whiskerLeft X _)]
  simp only [zdec_count E hsimple hirr d]
  exact prod_regroup d.κ θ (fun m => finrank ℂ (W ⟶ X ⊗ Zs m))

theorem finrank_whiskerRight (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l) {T : Center E.C} (d : ZDec E Zs T)
    (C W : Center E.C) :
    finrank ℂ (W ⟶ T ⊗ C) = ∑ m, finrank ℂ (Zs m ⟶ T) * finrank ℂ (W ⟶ Zs m ⊗ C) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  rw [finrank_dec (d.toDec.whiskerRight C) W]
  simp only [zdec_count E hsimple hirr d, Finset.sum_mul, ite_mul, one_mul, zero_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.sum_ite_eq]
  simp
  rfl

theorem twistCentre_tensor_scalar (A B : Center E.C) (a b : ℂ) (hA : twistMor A = a • 𝟙 A.1)
    (hB : twistMor B = b • 𝟙 B.1) : twistCentre (A ⊗ B) = (a * b) • mono A B := by
  rw [twistCentre_tensor, E.twistCentre_scalar _ _ hA, E.twistCentre_scalar _ _ hB]
  simp [MonoidalCategory.tensorHom_def, smul_smul, mul_comm]

/-- **The twist of a triple tensor product** through balancing and the hexagon. -/
theorem twist_triple (X Y Z : Center E.C) (x y z : ℂ) (hX : twistMor X = x • 𝟙 X.1)
    (hY : twistMor Y = y • 𝟙 Y.1) (hZ : twistMor Z = z • 𝟙 Z.1) :
    ((x * z) * (z * y)) • twistCentre ((X ⊗ Y) ⊗ Z) =
      z • ((twistCentre (X ⊗ Y) ▷ Z) ≫ (reord X Y Z).hom ≫
        ((twistCentre (X ⊗ Z) ▷ Y) ≫ (α_ X Z Y).hom ≫ X ◁ twistCentre (Z ⊗ Y) ≫
          (α_ X Z Y).inv) ≫ (reord X Y Z).inv) := by
  rw [twistCentre_tensor (A := X ⊗ Y), E.twistCentre_scalar _ _ hZ, mono_tensor_left,
    E.twistCentre_tensor_scalar _ _ _ _ hX hZ, E.twistCentre_tensor_scalar _ _ _ _ hZ hY]
  simp only [MonoidalCategory.tensorHom_def, MonoidalLinear.whiskerLeft_smul,
    MonoidalCategory.whiskerLeft_id, MonoidalLinear.smul_whiskerRight, Linear.smul_comp,
    Linear.comp_smul, smul_smul, Category.comp_id, Category.assoc]
  congr 1
  ring

theorem rightComp_twist_eq (W : Center E.C) (w : ℂ) (hW : twistMor W = w • 𝟙 W.1)
    (T : Center E.C) : Linear.rightComp ℂ W (twistCentre T) = w • LinearMap.id := by
  refine LinearMap.ext fun f => ?_
  change f ≫ twistCentre T = w • f
  rw [twistCentre_natural, E.twistCentre_scalar _ _ hW, Linear.smul_comp, Category.id_comp]

/-- **Lantern relation, general form.** -/
theorem lantern_general (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (X Y Z W : Center E.C) (x y z w : ℂ)
    (hX : twistMor X = x • 𝟙 X.1) (hY : twistMor Y = y • 𝟙 Y.1) (hZ : twistMor Z = z • 𝟙 Z.1)
    (hW : twistMor W = w • 𝟙 W.1) :
    ((x * z) * (z * y)) ^ finrank ℂ (W ⟶ (X ⊗ Y) ⊗ Z) * w ^ finrank ℂ (W ⟶ (X ⊗ Y) ⊗ Z) =
      z ^ finrank ℂ (W ⟶ (X ⊗ Y) ⊗ Z) *
        ((∏ m, θ m ^ (finrank ℂ (Zs m ⟶ X ⊗ Y) * finrank ℂ (W ⟶ Zs m ⊗ Z))) *
        ((∏ m, θ m ^ (finrank ℂ (Zs m ⟶ X ⊗ Z) * finrank ℂ (W ⟶ Zs m ⊗ Y))) *
        (∏ m, θ m ^ (finrank ℂ (Zs m ⟶ Z ⊗ Y) * finrank ℂ (W ⟶ X ⊗ Zs m))))) := by
  have : ∀ Y Z : Center E.C, FiniteDimensional ℂ (Y ⟶ Z) := E.centre_hom_finiteDimensional
  have key := congrArg (fun g => LinearMap.det (Linear.rightComp ℂ W g))
    (E.twist_triple X Y Z x y z hX hY hZ)
  obtain ⟨d1⟩ := E.exists_zdec hcomplete (X ⊗ Y)
  obtain ⟨d2⟩ := E.exists_zdec hcomplete (X ⊗ Z)
  obtain ⟨d3⟩ := E.exists_zdec hcomplete (Z ⊗ Y)
  rw [rightComp_smul, E.rightComp_twist_eq W w hW, smul_smul, LinearMap.det_smul,
    LinearMap.det_id, rightComp_smul, LinearMap.det_smul, rightComp_comp, LinearMap.det_comp,
    det_rightComp_conj, rightComp_comp, LinearMap.det_comp, det_rightComp_conj,
    E.det_twist_whiskerRight hsimple hirr hθ d1, E.det_twist_whiskerRight hsimple hirr hθ d2,
    E.det_twist_whiskerLeft hsimple hirr hθ d3] at key
  rw [mul_pow, mul_one] at key
  rw [key]
  ring

end SphericalRealization

end AutoTQFT
