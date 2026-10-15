import Mathlib.CategoryTheory.Monoidal.Center
import Mathlib.CategoryTheory.Monoidal.Linear
import Mathlib.CategoryTheory.Monoidal.Rigid.Basic
import Mathlib.CategoryTheory.Abelian.Basic
import Mathlib.CategoryTheory.Preadditive.Biproducts
import Mathlib.CategoryTheory.Limits.Preserves.Shapes.Kernels
import Mathlib.CategoryTheory.Limits.Constructions.FiniteProductsOfBinaryProducts
import Mathlib.CategoryTheory.Adjunction.Limits

universe v u

noncomputable section

namespace CategoryTheory

open MonoidalCategory Limits

namespace Center

variable {C : Type u} [Category.{v} C] [MonoidalCategory C]

section Preadditive

variable [Preadditive C] [MonoidalPreadditive C]


def mkZero (X Y : Center C) : X ⟶ Y := ⟨0, by intro U; simp⟩
def mkAdd {X Y : Center C} (f g : X ⟶ Y) : X ⟶ Y :=
  ⟨f.f + g.f, by intro U; simp only [MonoidalPreadditive.add_whiskerRight, Preadditive.add_comp, MonoidalPreadditive.whiskerLeft_add, Preadditive.comp_add, Hom.comm]⟩
def mkNeg {X Y : Center C} (f : X ⟶ Y) : X ⟶ Y :=
  ⟨-f.f, by
    intro U
    have h1 : (-f.f) ▷ U = -(f.f ▷ U) := (tensorRight U).map_neg
    have h2 : U ◁ (-f.f) = -(U ◁ f.f) := (tensorLeft U).map_neg
    rw [h1, h2, Preadditive.neg_comp, Preadditive.comp_neg, Hom.comm]⟩
def mkNSMul {X Y : Center C} (n : ℕ) (f : X ⟶ Y) : X ⟶ Y :=
  ⟨n • f.f, by
    intro U
    have h1 : (n • f.f) ▷ U = n • (f.f ▷ U) := (tensorRight U).map_nsmul
    have h2 : U ◁ (n • f.f) = n • (U ◁ f.f) := (tensorLeft U).map_nsmul
    rw [h1, h2, Preadditive.nsmul_comp, Preadditive.comp_nsmul, Hom.comm]⟩
def mkZSMul {X Y : Center C} (n : ℤ) (f : X ⟶ Y) : X ⟶ Y :=
  ⟨n • f.f, by
    intro U
    have h1 : (n • f.f) ▷ U = n • (f.f ▷ U) := (tensorRight U).map_zsmul
    have h2 : U ◁ (n • f.f) = n • (U ◁ f.f) := (tensorLeft U).map_zsmul
    rw [h1, h2, Preadditive.zsmul_comp, Preadditive.comp_zsmul, Hom.comm]⟩
def mkSub {X Y : Center C} (f g : X ⟶ Y) : X ⟶ Y :=
  ⟨f.f - g.f, by
    intro U
    have h1 : (f.f - g.f) ▷ U = f.f ▷ U - g.f ▷ U := (tensorRight U).map_sub
    have h2 : U ◁ (f.f - g.f) = U ◁ f.f - U ◁ g.f := (tensorLeft U).map_sub
    rw [h1, h2, Preadditive.sub_comp, Preadditive.comp_sub, Hom.comm, Hom.comm]⟩

/-- The abelian group of morphisms of the centre. -/
@[instance_reducible]
def homGroup (X Y : Center C) : AddCommGroup (X ⟶ Y) :=
  letI : Zero (X ⟶ Y) := ⟨mkZero X Y⟩
  letI : Add (X ⟶ Y) := ⟨mkAdd⟩
  letI : Neg (X ⟶ Y) := ⟨mkNeg⟩
  letI : Sub (X ⟶ Y) := ⟨mkSub⟩
  letI : SMul ℕ (X ⟶ Y) := ⟨mkNSMul⟩
  letI : SMul ℤ (X ⟶ Y) := ⟨mkZSMul⟩
  Function.Injective.addCommGroup (fun f : X ⟶ Y => f.f) (fun _ _ h => Hom.ext h)
    rfl (fun _ _ => rfl) (fun _ => rfl) (fun _ _ => rfl) (fun _ _ => rfl) (fun _ _ => rfl)

/-- The preadditive structure of the centre. -/
@[instance_reducible]
def preadditive : Preadditive (Center C) where
  homGroup := homGroup
  add_comp _ _ _ _ _ _ := Hom.ext (Preadditive.add_comp _ _ _ _ _ _)
  comp_add _ _ _ _ _ _ := Hom.ext (Preadditive.comp_add _ _ _ _ _ _)

attribute [local instance] preadditive

@[simp] theorem add_f' {X Y : Center C} (f g : X ⟶ Y) : (f + g).f = f.f + g.f := rfl
@[simp] theorem zero_f' {X Y : Center C} : (0 : X ⟶ Y).f = 0 := rfl
@[simp] theorem neg_f' {X Y : Center C} (f : X ⟶ Y) : (-f).f = -f.f := rfl
@[simp] theorem sub_f' {X Y : Center C} (f g : X ⟶ Y) : (f - g).f = f.f - g.f := rfl

instance forget_additive' : (forget C).Additive where
  map_add := rfl

section Linear

variable (R : Type*) [Semiring R] [Linear R C] [MonoidalLinear R C]

/-- The linear structure of the centre. -/
@[instance_reducible]
def linear : Linear R (Center C) where
  homModule X Y :=
    { smul := fun c f => ⟨c • f.f, by intro U; simp⟩
      one_smul _ := Hom.ext (one_smul _ _)
      mul_smul _ _ _ := Hom.ext (mul_smul _ _ _)
      smul_zero _ := Hom.ext (smul_zero _)
      smul_add _ _ _ := Hom.ext (smul_add _ _ _)
      add_smul _ _ _ := Hom.ext (add_smul _ _ _)
      zero_smul _ := Hom.ext (zero_smul _ _) }
  smul_comp _ _ _ _ _ _ := Hom.ext (Linear.smul_comp _ _ _ _ _ _)
  comp_smul _ _ _ _ _ _ := Hom.ext (Linear.comp_smul _ _ _ _ _ _)

attribute [local instance] linear

@[simp] theorem smul_f' {X Y : Center C} (c : R) (f : X ⟶ Y) : (c • f).f = c • f.f := rfl

instance forget_linear' : (forget C).Linear R where
  map_smul _ _ := rfl

end Linear

end Preadditive

section Induced

/-- A half-braiding induced on an object mapping to a central object by a morphism that stays
monic after whiskering. -/
@[simps]
def subHalfBraiding {K : C} (X : Center C) (i : K ⟶ X.1)
    (hL : ∀ U : C, Mono (U ◁ i)) (hR : ∀ U : C, Mono (i ▷ U))
    (h : ∀ U : C, K ⊗ U ⟶ U ⊗ K) (h' : ∀ U : C, U ⊗ K ⟶ K ⊗ U)
    (hh : ∀ U, h U ≫ U ◁ i = i ▷ U ≫ (X.2.β U).hom)
    (hh' : ∀ U, h' U ≫ i ▷ U = U ◁ i ≫ (X.2.β U).inv) : HalfBraiding K where
  β U :=
    { hom := h U
      inv := h' U
      hom_inv_id := by
        rw [← cancel_mono (i ▷ U), Category.assoc, hh', reassoc_of% (hh U)]
        simp
      inv_hom_id := by
        rw [← cancel_mono (U ◁ i), Category.assoc, hh, reassoc_of% (hh' U)]
        simp }
  monoidal U U' := by
    rw [← cancel_mono ((U ⊗ U') ◁ i), hh]
    simp only [Category.assoc, HalfBraiding.monoidal]
    rw [← associator_inv_naturality_right, ← MonoidalCategory.whiskerLeft_comp_assoc, hh,
      MonoidalCategory.whiskerLeft_comp_assoc, ← associator_naturality_middle_assoc,
      ← comp_whiskerRight_assoc, hh, comp_whiskerRight_assoc, associator_inv_naturality_left_assoc]
  naturality {U U'} f := by
    rw [← cancel_mono (U' ◁ i), Category.assoc, hh, whisker_exchange_assoc, HalfBraiding.naturality,
      Category.assoc, ← whisker_exchange, reassoc_of% (hh U)]

/-- A half-braiding induced on a quotient of a central object by a morphism that stays epic
after whiskering. -/
@[simps]
def quotHalfBraiding {Q : C} (X : Center C) (p : X.1 ⟶ Q)
    (hL : ∀ U : C, Epi (U ◁ p)) (hR : ∀ U : C, Epi (p ▷ U))
    (h : ∀ U : C, Q ⊗ U ⟶ U ⊗ Q) (h' : ∀ U : C, U ⊗ Q ⟶ Q ⊗ U)
    (hh : ∀ U, p ▷ U ≫ h U = (X.2.β U).hom ≫ U ◁ p)
    (hh' : ∀ U, U ◁ p ≫ h' U = (X.2.β U).inv ≫ p ▷ U) : HalfBraiding Q where
  β U :=
    { hom := h U
      inv := h' U
      hom_inv_id := by
        rw [← cancel_epi (p ▷ U), reassoc_of% (hh U), hh']
        simp
      inv_hom_id := by
        rw [← cancel_epi (U ◁ p), reassoc_of% (hh' U), hh]
        simp }
  monoidal U U' := by
    rw [← cancel_epi (p ▷ (U ⊗ U')), hh]
    simp only [Category.assoc, HalfBraiding.monoidal]
    rw [associator_inv_naturality_left_assoc, ← comp_whiskerRight_assoc, hh,
      comp_whiskerRight_assoc, associator_naturality_middle_assoc,
      ← MonoidalCategory.whiskerLeft_comp_assoc, hh, MonoidalCategory.whiskerLeft_comp_assoc,
      associator_inv_naturality_right]
  naturality {U U'} f := by
    dsimp only
    rw [← cancel_epi (p ▷ U), reassoc_of% (hh U), ← whisker_exchange_assoc, hh,
      HalfBraiding.naturality_assoc, whisker_exchange]

end Induced

section Abelian

variable [Abelian C] [MonoidalPreadditive C] [RigidCategory C]

attribute [local instance] preadditive

theorem tensorLeft_isRightAdjoint' (U : C) : (tensorLeft U).IsRightAdjoint :=
  (tensorLeftAdjunction U Uᘁ).isRightAdjoint
theorem tensorLeft_isLeftAdjoint' (U : C) : (tensorLeft U).IsLeftAdjoint :=
  (tensorLeftAdjunction (ᘁU) U).isLeftAdjoint
theorem tensorRight_isLeftAdjoint' (U : C) : (tensorRight U).IsLeftAdjoint :=
  (tensorRightAdjunction U Uᘁ).isLeftAdjoint
theorem tensorRight_isRightAdjoint' (U : C) : (tensorRight U).IsRightAdjoint :=
  (tensorRightAdjunction (ᘁU) U).isRightAdjoint

attribute [local instance] tensorLeft_isRightAdjoint' tensorLeft_isLeftAdjoint'
  tensorRight_isLeftAdjoint' tensorRight_isRightAdjoint'

theorem whiskerLeft_mono' (U : C) {A B : C} (i : A ⟶ B) [Mono i] : Mono (U ◁ i) :=
  (tensorLeft U).map_mono i
theorem whiskerRight_mono' (U : C) {A B : C} (i : A ⟶ B) [Mono i] : Mono (i ▷ U) :=
  (tensorRight U).map_mono i
theorem whiskerLeft_epi' (U : C) {A B : C} (i : A ⟶ B) [Epi i] : Epi (U ◁ i) :=
  (tensorLeft U).map_epi i
theorem whiskerRight_epi' (U : C) {A B : C} (i : A ⟶ B) [Epi i] : Epi (i ▷ U) :=
  (tensorRight U).map_epi i

@[reassoc]
theorem Hom.comm_inv {X Y : Center C} (f : X ⟶ Y) (U : C) :
    (X.2.β U).inv ≫ f.f ▷ U = U ◁ f.f ≫ (Y.2.β U).inv := by
  rw [Iso.inv_comp_eq, ← Hom.comm_assoc, Iso.hom_inv_id, Category.comp_id]

section Kernel

variable {X Y : Center C} (f : X ⟶ Y)

/-- The half-braiding of the kernel. -/
def kernelHom (U : C) : kernel f.f ⊗ U ⟶ U ⊗ kernel f.f :=
  (KernelFork.IsLimit.lift' (KernelFork.mapIsLimit _ (kernelIsKernel f.f) (tensorLeft U))
    (kernel.ι f.f ▷ U ≫ (X.2.β U).hom) (by
      change (kernel.ι f.f ▷ U ≫ (X.2.β U).hom) ≫ U ◁ f.f = 0
      rw [Category.assoc, ← Hom.comm, ← comp_whiskerRight_assoc, kernel.condition,
        MonoidalPreadditive.zero_whiskerRight, zero_comp])).1

@[reassoc]
theorem kernelHom_spec (U : C) :
    kernelHom f U ≫ U ◁ kernel.ι f.f = kernel.ι f.f ▷ U ≫ (X.2.β U).hom :=
  (KernelFork.IsLimit.lift' (KernelFork.mapIsLimit _ (kernelIsKernel f.f) (tensorLeft U))
    (kernel.ι f.f ▷ U ≫ (X.2.β U).hom) _).2

/-- The inverse half-braiding of the kernel. -/
def kernelInv (U : C) : U ⊗ kernel f.f ⟶ kernel f.f ⊗ U :=
  (KernelFork.IsLimit.lift' (KernelFork.mapIsLimit _ (kernelIsKernel f.f) (tensorRight U))
    (U ◁ kernel.ι f.f ≫ (X.2.β U).inv) (by
      change (U ◁ kernel.ι f.f ≫ (X.2.β U).inv) ≫ f.f ▷ U = 0
      rw [Category.assoc, Hom.comm_inv, ← MonoidalCategory.whiskerLeft_comp_assoc,
        kernel.condition, MonoidalPreadditive.whiskerLeft_zero, zero_comp])).1

@[reassoc]
theorem kernelInv_spec (U : C) :
    kernelInv f U ≫ kernel.ι f.f ▷ U = U ◁ kernel.ι f.f ≫ (X.2.β U).inv :=
  (KernelFork.IsLimit.lift' (KernelFork.mapIsLimit _ (kernelIsKernel f.f) (tensorRight U))
    (U ◁ kernel.ι f.f ≫ (X.2.β U).inv) _).2

/-- The kernel object of the centre. -/
def kernelObj : Center C :=
  ⟨kernel f.f, subHalfBraiding X (kernel.ι f.f) (fun U => whiskerLeft_mono' U _)
    (fun U => whiskerRight_mono' U _) (kernelHom f) (kernelInv f) (kernelHom_spec f)
    (kernelInv_spec f)⟩

/-- The kernel inclusion of the centre. -/
def kernelι : kernelObj f ⟶ X := ⟨kernel.ι f.f, fun U => (kernelHom_spec f U).symm⟩

theorem kernelι_comp : kernelι f ≫ f = 0 := Hom.ext (kernel.condition f.f)

end Kernel

section Cokernel

variable {X Y : Center C} (f : X ⟶ Y)

/-- The half-braiding of the cokernel. -/
def cokernelHom (U : C) : cokernel f.f ⊗ U ⟶ U ⊗ cokernel f.f :=
  (CokernelCofork.IsColimit.desc' (CokernelCofork.mapIsColimit _ (cokernelIsCokernel f.f)
    (tensorRight U)) ((Y.2.β U).hom ≫ U ◁ cokernel.π f.f) (by
      change f.f ▷ U ≫ (Y.2.β U).hom ≫ U ◁ cokernel.π f.f = 0
      rw [Hom.comm_assoc, ← MonoidalCategory.whiskerLeft_comp, cokernel.condition,
        MonoidalPreadditive.whiskerLeft_zero, comp_zero])).1

@[reassoc]
theorem cokernelHom_spec (U : C) :
    cokernel.π f.f ▷ U ≫ cokernelHom f U = (Y.2.β U).hom ≫ U ◁ cokernel.π f.f :=
  (CokernelCofork.IsColimit.desc' (CokernelCofork.mapIsColimit _ (cokernelIsCokernel f.f)
    (tensorRight U)) ((Y.2.β U).hom ≫ U ◁ cokernel.π f.f) _).2

/-- The inverse half-braiding of the cokernel. -/
def cokernelInv (U : C) : U ⊗ cokernel f.f ⟶ cokernel f.f ⊗ U :=
  (CokernelCofork.IsColimit.desc' (CokernelCofork.mapIsColimit _ (cokernelIsCokernel f.f)
    (tensorLeft U)) ((Y.2.β U).inv ≫ cokernel.π f.f ▷ U) (by
      change U ◁ f.f ≫ (Y.2.β U).inv ≫ cokernel.π f.f ▷ U = 0
      rw [← Hom.comm_inv_assoc, ← comp_whiskerRight, cokernel.condition,
        MonoidalPreadditive.zero_whiskerRight, comp_zero])).1

@[reassoc]
theorem cokernelInv_spec (U : C) :
    U ◁ cokernel.π f.f ≫ cokernelInv f U = (Y.2.β U).inv ≫ cokernel.π f.f ▷ U :=
  (CokernelCofork.IsColimit.desc' (CokernelCofork.mapIsColimit _ (cokernelIsCokernel f.f)
    (tensorLeft U)) ((Y.2.β U).inv ≫ cokernel.π f.f ▷ U) _).2

/-- The cokernel object of the centre. -/
def cokernelObj : Center C :=
  ⟨cokernel f.f, quotHalfBraiding Y (cokernel.π f.f) (fun U => whiskerLeft_epi' U _)
    (fun U => whiskerRight_epi' U _) (cokernelHom f) (cokernelInv f) (cokernelHom_spec f)
    (cokernelInv_spec f)⟩

/-- The cokernel projection of the centre. -/
def cokernelπ : Y ⟶ cokernelObj f := ⟨cokernel.π f.f, fun U => cokernelHom_spec f U⟩

theorem comp_cokernelπ : f ≫ cokernelπ f = 0 := Hom.ext (cokernel.condition f.f)

end Cokernel

/-- A kernel fork of the centre is a limit if its underlying fork is. -/
def isLimitOfForget {W X Y : Center C} {f : X ⟶ Y} (g : W ⟶ X) (eq : g ≫ f = 0)
    (hs : IsLimit (KernelFork.ofι (f := f.f) g.f (congrArg Hom.f eq))) :
    IsLimit (KernelFork.ofι g eq) := by
  have : Mono g.f := mono_of_isLimit_fork hs
  have hl : ∀ {W' : Center C} (g' : W' ⟶ X) (eq' : g' ≫ f = 0),
      (KernelFork.IsLimit.lift' hs g'.f (congrArg Hom.f eq')).1 ≫ g.f = g'.f :=
    fun g' eq' => (KernelFork.IsLimit.lift' hs g'.f (congrArg Hom.f eq')).2
  refine KernelFork.IsLimit.ofι _ _
    (fun {W'} g' eq' => ⟨(KernelFork.IsLimit.lift' hs g'.f (congrArg Hom.f eq')).1, ?_⟩) ?_ ?_
  · intro U
    have := whiskerLeft_mono' U g.f
    rw [← cancel_mono (U ◁ g.f), Category.assoc, ← Hom.comm, ← comp_whiskerRight_assoc,
      hl g' eq', Category.assoc, ← MonoidalCategory.whiskerLeft_comp, hl g' eq', Hom.comm]
  · intro W' g' eq'
    exact Hom.ext (hl g' eq')
  · intro W' g' eq' m hm
    apply Hom.ext
    rw [← cancel_mono g.f]
    exact (congrArg Hom.f hm).trans (hl g' eq').symm

/-- A cokernel cofork of the centre is a colimit if its underlying cofork is. -/
def isColimitOfForget {X Y Z : Center C} {f : X ⟶ Y} (g : Y ⟶ Z) (eq : f ≫ g = 0)
    (hs : IsColimit (CokernelCofork.ofπ (f := f.f) g.f (congrArg Hom.f eq))) :
    IsColimit (CokernelCofork.ofπ g eq) := by
  have : Epi g.f := epi_of_isColimit_cofork hs
  have hl : ∀ {Z' : Center C} (g' : Y ⟶ Z') (eq' : f ≫ g' = 0),
      g.f ≫ (CokernelCofork.IsColimit.desc' hs g'.f (congrArg Hom.f eq')).1 = g'.f :=
    fun g' eq' => (CokernelCofork.IsColimit.desc' hs g'.f (congrArg Hom.f eq')).2
  refine CokernelCofork.IsColimit.ofπ _ _
    (fun {Z'} g' eq' => ⟨(CokernelCofork.IsColimit.desc' hs g'.f (congrArg Hom.f eq')).1, ?_⟩)
    ?_ ?_
  · intro U
    have := whiskerRight_epi' U g.f
    rw [← cancel_epi (g.f ▷ U), ← comp_whiskerRight_assoc, hl g' eq', Hom.comm_assoc,
      ← MonoidalCategory.whiskerLeft_comp, hl g' eq', Hom.comm]
  · intro Z' g' eq'
    exact Hom.ext (hl g' eq')
  · intro Z' g' eq' m hm
    apply Hom.ext
    rw [← cancel_epi g.f]
    exact (congrArg Hom.f hm).trans (hl g' eq').symm

theorem hasKernels : HasKernels (Center C) :=
  ⟨fun f => HasLimit.mk ⟨_, isLimitOfForget (kernelι f) (kernelι_comp f) (kernelIsKernel f.f)⟩⟩

theorem hasCokernels : HasCokernels (Center C) :=
  ⟨fun f => HasColimit.mk
    ⟨_, isColimitOfForget (cokernelπ f) (comp_cokernelπ f) (cokernelIsCokernel f.f)⟩⟩

section Zero

open ZeroObject

theorem isZero_zero_tensor (U : C) : IsZero ((0 : C) ⊗ U) := by
  rw [IsZero.iff_id_eq_zero, ← id_whiskerRight, (isZero_zero C).eq_of_src (𝟙 _) 0,
    MonoidalPreadditive.zero_whiskerRight]

theorem isZero_tensor_zero (U : C) : IsZero (U ⊗ (0 : C)) := by
  rw [IsZero.iff_id_eq_zero, ← MonoidalCategory.whiskerLeft_id,
    (isZero_zero C).eq_of_src (𝟙 _) 0, MonoidalPreadditive.whiskerLeft_zero]

/-- The zero object of the centre. -/
def zeroObj : Center C :=
  ⟨0, { β := fun U => (isZero_zero_tensor U).iso (isZero_tensor_zero U)
        monoidal := fun _ _ => (isZero_zero_tensor _).eq_of_src _ _
        naturality := fun _ => (isZero_zero_tensor _).eq_of_src _ _ }⟩

theorem isZero_zeroObj : IsZero (zeroObj : Center C) := by
  rw [IsZero.iff_id_eq_zero]
  apply Hom.ext
  exact (isZero_zero C).eq_of_src _ _

theorem hasZeroObject : HasZeroObject (Center C) := ⟨⟨zeroObj, isZero_zeroObj⟩⟩

end Zero

section Biprod

theorem biprod_whiskerRight_ext {A B Z : C} (U : C) {f g : (A ⊞ B) ⊗ U ⟶ Z}
    (h1 : biprod.inl ▷ U ≫ f = biprod.inl ▷ U ≫ g)
    (h2 : biprod.inr ▷ U ≫ f = biprod.inr ▷ U ≫ g) : f = g := by
  have : 𝟙 ((A ⊞ B) ⊗ U) =
      biprod.fst ▷ U ≫ biprod.inl ▷ U + biprod.snd ▷ U ≫ biprod.inr ▷ U := by
    rw [← comp_whiskerRight, ← comp_whiskerRight, ← MonoidalPreadditive.add_whiskerRight,
      biprod.total, id_whiskerRight]
  rw [← Category.id_comp f, ← Category.id_comp g, this]
  simp only [Preadditive.add_comp, Category.assoc, h1, h2]

theorem biprod_whiskerLeft_ext {A B Z : C} (U : C) {f g : U ⊗ (A ⊞ B) ⟶ Z}
    (h1 : U ◁ biprod.inl ≫ f = U ◁ biprod.inl ≫ g)
    (h2 : U ◁ biprod.inr ≫ f = U ◁ biprod.inr ≫ g) : f = g := by
  have : 𝟙 (U ⊗ (A ⊞ B)) =
      U ◁ biprod.fst ≫ U ◁ biprod.inl + U ◁ biprod.snd ≫ U ◁ biprod.inr := by
    rw [← MonoidalCategory.whiskerLeft_comp, ← MonoidalCategory.whiskerLeft_comp,
      ← MonoidalPreadditive.whiskerLeft_add, biprod.total, MonoidalCategory.whiskerLeft_id]
  rw [← Category.id_comp f, ← Category.id_comp g, this]
  simp only [Preadditive.add_comp, Category.assoc, h1, h2]

variable (X Y : Center C)

/-- The half-braiding of a biproduct. -/
def biprodHom (U : C) : (X.1 ⊞ Y.1) ⊗ U ⟶ U ⊗ (X.1 ⊞ Y.1) :=
  biprod.fst ▷ U ≫ (X.2.β U).hom ≫ U ◁ biprod.inl +
    biprod.snd ▷ U ≫ (Y.2.β U).hom ≫ U ◁ biprod.inr

/-- The inverse half-braiding of a biproduct. -/
def biprodInv (U : C) : U ⊗ (X.1 ⊞ Y.1) ⟶ (X.1 ⊞ Y.1) ⊗ U :=
  U ◁ biprod.fst ≫ (X.2.β U).inv ≫ biprod.inl ▷ U +
    U ◁ biprod.snd ≫ (Y.2.β U).inv ≫ biprod.inr ▷ U

@[reassoc]
theorem inl_biprodHom (U : C) :
    biprod.inl ▷ U ≫ biprodHom X Y U = (X.2.β U).hom ≫ U ◁ biprod.inl := by
  simp [biprodHom, Preadditive.comp_add, ← comp_whiskerRight_assoc]

@[reassoc]
theorem inr_biprodHom (U : C) :
    biprod.inr ▷ U ≫ biprodHom X Y U = (Y.2.β U).hom ≫ U ◁ biprod.inr := by
  simp [biprodHom, Preadditive.comp_add, ← comp_whiskerRight_assoc]

@[reassoc]
theorem inl_biprodInv (U : C) :
    U ◁ biprod.inl ≫ biprodInv X Y U = (X.2.β U).inv ≫ biprod.inl ▷ U := by
  simp [biprodInv, Preadditive.comp_add, ← MonoidalCategory.whiskerLeft_comp_assoc]

@[reassoc]
theorem inr_biprodInv (U : C) :
    U ◁ biprod.inr ≫ biprodInv X Y U = (Y.2.β U).inv ≫ biprod.inr ▷ U := by
  simp [biprodInv, Preadditive.comp_add, ← MonoidalCategory.whiskerLeft_comp_assoc]

/-- The biproduct object of the centre. -/
def biprodObj : Center C :=
  ⟨X.1 ⊞ Y.1,
    { β := fun U =>
        { hom := biprodHom X Y U
          inv := biprodInv X Y U
          hom_inv_id := by
            apply biprod_whiskerRight_ext <;>
              simp [inl_biprodHom_assoc, inr_biprodHom_assoc, inl_biprodInv, inr_biprodInv]
          inv_hom_id := by
            apply biprod_whiskerLeft_ext <;>
              simp [inl_biprodHom, inr_biprodHom, inl_biprodInv_assoc, inr_biprodInv_assoc] }
      monoidal := fun U U' => by
        apply biprod_whiskerRight_ext
        · dsimp only
          rw [inl_biprodHom, associator_inv_naturality_left_assoc,
            ← comp_whiskerRight_assoc, inl_biprodHom, comp_whiskerRight_assoc,
            associator_naturality_middle_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
            inl_biprodHom, MonoidalCategory.whiskerLeft_comp_assoc,
            associator_inv_naturality_right]
          simp
        · dsimp only
          rw [inr_biprodHom, associator_inv_naturality_left_assoc,
            ← comp_whiskerRight_assoc, inr_biprodHom, comp_whiskerRight_assoc,
            associator_naturality_middle_assoc, ← MonoidalCategory.whiskerLeft_comp_assoc,
            inr_biprodHom, MonoidalCategory.whiskerLeft_comp_assoc,
            associator_inv_naturality_right]
          simp
      naturality := fun {U U'} f => by
        apply biprod_whiskerRight_ext
        · dsimp only
          rw [← whisker_exchange_assoc, inl_biprodHom, HalfBraiding.naturality_assoc,
            inl_biprodHom_assoc, whisker_exchange]
        · dsimp only
          rw [← whisker_exchange_assoc, inr_biprodHom, HalfBraiding.naturality_assoc,
            inr_biprodHom_assoc, whisker_exchange] }⟩

theorem fst_comm (U : C) :
    biprod.fst ▷ U ≫ (X.2.β U).hom = biprodHom X Y U ≫ U ◁ biprod.fst := by
  apply biprod_whiskerRight_ext
  · rw [inl_biprodHom_assoc, ← comp_whiskerRight_assoc, ← MonoidalCategory.whiskerLeft_comp]
    simp
  · rw [inr_biprodHom_assoc, ← comp_whiskerRight_assoc, ← MonoidalCategory.whiskerLeft_comp]
    simp

theorem snd_comm (U : C) :
    biprod.snd ▷ U ≫ (Y.2.β U).hom = biprodHom X Y U ≫ U ◁ biprod.snd := by
  apply biprod_whiskerRight_ext
  · rw [inl_biprodHom_assoc, ← comp_whiskerRight_assoc, ← MonoidalCategory.whiskerLeft_comp]
    simp
  · rw [inr_biprodHom_assoc, ← comp_whiskerRight_assoc, ← MonoidalCategory.whiskerLeft_comp]
    simp

/-- The biproduct bicone of the centre. -/
def biprodBicone : BinaryBicone X Y where
  pt := biprodObj X Y
  fst := ⟨biprod.fst, fst_comm X Y⟩
  snd := ⟨biprod.snd, snd_comm X Y⟩
  inl := ⟨biprod.inl, fun U => inl_biprodHom X Y U⟩
  inr := ⟨biprod.inr, fun U => inr_biprodHom X Y U⟩
  inl_fst := Hom.ext biprod.inl_fst
  inl_snd := Hom.ext biprod.inl_snd
  inr_fst := Hom.ext biprod.inr_fst
  inr_snd := Hom.ext biprod.inr_snd

theorem hasBinaryBiproducts : HasBinaryBiproducts (Center C) :=
  ⟨fun X Y => hasBinaryBiproduct_of_total (biprodBicone X Y) (Hom.ext biprod.total)⟩

end Biprod

theorem mono_f {A B : Center C} (m : A ⟶ B) [Mono m] : Mono m.f := by
  apply Abelian.mono_of_kernel_ι_eq_zero
  have h0 : kernelι m = 0 := by rw [← cancel_mono m, kernelι_comp, zero_comp]
  exact congrArg Hom.f h0

theorem epi_f {A B : Center C} (e : A ⟶ B) [Epi e] : Epi e.f := by
  apply Abelian.epi_of_cokernel_π_eq_zero
  have h0 : cokernelπ e = 0 := by rw [← cancel_epi e, comp_cokernelπ, comp_zero]
  exact congrArg Hom.f h0

/-- The abelian structure of the centre. -/
@[instance_reducible]
def abelian : Abelian (Center C) :=
  haveI := hasKernels (C := C)
  haveI := hasCokernels (C := C)
  haveI := hasZeroObject (C := C)
  haveI := hasBinaryBiproducts (C := C)
  haveI : HasFiniteProducts (Center C) := hasFiniteProducts_of_has_binary_and_terminal
  { toPreadditive := preadditive
    normalMonoOfMono := fun m _ => by
      have := mono_f m
      exact ⟨{
        Z := cokernelObj m
        g := cokernelπ m
        w := comp_cokernelπ m
        isLimit := isLimitOfForget m (comp_cokernelπ m)
          (Abelian.monoIsKernelOfCokernel (CokernelCofork.ofπ _ (cokernel.condition m.f))
            (cokernelIsCokernel m.f)) }⟩
    normalEpiOfEpi := fun e _ => by
      have := epi_f e
      exact ⟨{
        W := kernelObj e
        g := kernelι e
        w := kernelι_comp e
        isColimit := isColimitOfForget e (kernelι_comp e)
          (Abelian.epiIsCokernelOfKernel (KernelFork.ofι _ (kernel.condition e.f))
            (kernelIsKernel e.f)) }⟩ }

end Abelian

end Center

end CategoryTheory

namespace CategoryTheory.Center

instance forget_faithful' {C : Type u} [Category.{v} C] [MonoidalCategory C] :
    (forget C).Faithful where
  map_injective h := Hom.ext h

end CategoryTheory.Center
