import RepFiber
import StableIdeal
import Mathlib.LinearAlgebra.Contraction

/-!
# Fiber functors whose Galois algebra has a character are symmetric

Let `ω : Rep(G) → Vec` be a fiber functor (`RepFiber G`) and `χ` a character of its Galois algebra
`B = ω(ℂ(G))`.  Then

* `GalChar.separates` : the translates `χ ∘ λ_h` separate the points of `B` (the `G`-stable ideal
  `⋂ₕ ker(χ ∘ λ_h)` vanishes since `B` is semisimple with scalar invariants);
* `theta` : `θ_V : ω(V) → V**`, `θ_V(φ)(u) = χ(ω(ℓ_u) φ)`, is injective (`theta_injective`),
  monoidal (`theta_mu`) and natural (`theta_natural`), and bijective (`theta_bijective`), so
  `dim ω(V) = dim V` (`finrank_T`);
* `symm_of_char` : **`ω` is symmetric**: `ω(β_{V,W})(μ(a, b)) = μ(b, a)`.

The existence of `χ` is automatic when `|G| = 6` (`exists_galChar_of_card_six`).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory RegAlg
open scoped TensorProduct

namespace RepFiber

variable {G : Type} [Group G] (Φ : RepFiber G) [Fintype G] [DecidableEq G]

/-- A character of the Galois algebra. -/
structure GalChar where
  χ : Φ.B →ₗ[ℂ] ℂ
  map_mul : ∀ a b, χ (Φ.mulB a b) = χ a * χ b
  map_one : χ Φ.oneB = 1

/-- A character of `Bsub` gives a character of the Galois algebra. -/
def GalChar.ofAlgHom (χ : Φ.Bsub →ₐ[ℂ] ℂ) : Φ.GalChar where
  χ := χ.toLinearMap ∘ₗ Φ.Bequiv.toLinearMap
  map_mul a b := by simp [Bequiv_mul]
  map_one := by simp [Bequiv_one]

/-- **Characters exist when `|G| = 6`.** -/
theorem exists_galChar_of_card_six (h6 : Fintype.card G = 6) : Nonempty Φ.GalChar := by
  have := Φ.isSemisimpleRing_Bsub
  have : Module.finrank ℂ Φ.Bsub = 6 := by rw [← Φ.Bequiv.finrank_eq, finrank_B, h6]
  obtain ⟨χ⟩ := exists_character_of_finrank_six this
  exact ⟨GalChar.ofAlgHom Φ χ⟩

variable {Φ}

theorem Bequiv_symm_mul (x y : Φ.Bsub) :
    Φ.Bequiv.symm (x * y) = Φ.mulB (Φ.Bequiv.symm x) (Φ.Bequiv.symm y) := by
  apply Φ.Bequiv.injective
  rw [Bequiv_mul]; simp

/-- **The translates of a character separate points.** -/
theorem GalChar.separates (χ : Φ.GalChar) (b : Φ.B) (hb : ∀ h : G, χ.χ (Φ.act h b) = 0) :
    b = 0 := by
  have := Φ.isSemisimpleRing_Bsub
  let I : Ideal Φ.Bsub :=
    { carrier := {x | ∀ h : G, χ.χ (Φ.act h (Φ.Bequiv.symm x)) = 0}
      add_mem' := fun {x y} hx hy h => by simp [hx h, hy h]
      zero_mem' := fun h => by simp
      smul_mem' := fun r x hx h => by
        show χ.χ (Φ.act h (Φ.Bequiv.symm (r * x))) = 0
        rw [Bequiv_symm_mul, act_mul, χ.map_mul, hx h, mul_zero] }
  have hright : ∀ x ∈ I, ∀ r : Φ.Bsub, x * r ∈ I := by
    intro x hx r h
    show χ.χ (Φ.act h (Φ.Bequiv.symm (x * r))) = 0
    rw [Bequiv_symm_mul, act_mul, χ.map_mul, hx h, zero_mul]
  let σ : G → Φ.Bsub → Φ.Bsub := fun h x => Φ.Bequiv (Φ.act h (Φ.Bequiv.symm x))
  have hσmul : ∀ h x y, σ h (x * y) = σ h x * σ h y := by
    intro h x y
    simp only [σ, Bequiv_symm_mul, act_mul, Bequiv_mul]
  have hσinv : ∀ h x, σ h (σ h⁻¹ x) = x := by
    intro h x
    simp [σ, act_act, act_one']
  have hfix : ∀ r : Φ.Bsub, (∀ h, σ h r = r) → ∃ z : ℂ, r = algebraMap ℂ Φ.Bsub z := by
    intro r hr
    obtain ⟨z, hz⟩ := Φ.inv_mem_span_one (Φ.Bequiv.symm r) (fun h => by
      have := congrArg Φ.Bequiv.symm (hr h)
      simpa [σ] using this)
    refine ⟨z, ?_⟩
    rw [Algebra.algebraMap_eq_smul_one, ← Bequiv_one, ← _root_.map_smul, ← hz]
    simp
  have hstab : ∀ h, ∀ x ∈ I, σ h x ∈ I := by
    intro h x hx h'
    simp only [σ, LinearEquiv.symm_apply_apply, act_act]
    exact hx _
  rcases stable_ideal_trivial σ hσmul hσinv hfix I hright hstab with h0 | h1
  · have hbI : Φ.Bequiv b ∈ I := fun h => by simpa using hb h
    have := h0 _ hbI
    simpa using this
  · exfalso
    have := h1 1
    simp only [act_one', ← Bequiv_one, LinearEquiv.symm_apply_apply, χ.map_one] at this
    exact one_ne_zero this

/-! ### The comparison map `θ` -/

/-- `θ_V : ω(V) → V**`, `θ_V(φ)(u) = χ(ω(ℓ_u)(φ))`. -/
def theta (χ : Φ.GalChar) (V : FDRep ℂ G) : Φ.T V →ₗ[ℂ] Module.Dual ℂ (Module.Dual ℂ V) :=
  LinearMap.mk₂ ℂ (fun φ u => χ.χ (Φ.map (ell V u) φ))
    (fun _ _ _ => by simp)
    (fun _ _ _ => by simp)
    (fun _ _ _ => by rw [ell_add, Φ.map_add, _root_.map_add])
    (fun _ _ _ => by rw [ell_smul, Φ.map_smul, _root_.map_smul, smul_eq_mul])

theorem theta_apply (χ : Φ.GalChar) (V : FDRep ℂ G) (φ : Φ.T V) (u : Module.Dual ℂ V) :
    theta χ V φ u = χ.χ (Φ.map (ell V u) φ) := rfl

/-- **`θ` is injective.** -/
theorem theta_injective (χ : Φ.GalChar) (V : FDRep ℂ G) : Function.Injective (theta χ V) := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro φ hφ
  have h1 : ∀ u, Φ.map (ell V u) φ = 0 := by
    intro u
    apply χ.separates
    intro h
    have := LinearMap.congr_fun hφ (u ∘ₗ V.ρ h⁻¹)
    rw [theta_apply, ← ell_lt, Φ.map_comp] at this
    exact this
  let b := Module.finBasis ℂ V
  rw [← Φ.map_id V φ, ← sum_ell_rr V b, map_sum']
  simp [Φ.map_comp, h1]

/-- **`θ` is monoidal.** -/
theorem theta_mu (χ : Φ.GalChar) (V W : FDRep ℂ G) (a : Φ.T V) (b : Φ.T W)
    (u : Module.Dual ℂ V) (w : Module.Dual ℂ W) :
    theta χ (V ⊗ W) (Φ.mu V W a b) (TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w)) =
      theta χ V a u * theta χ W b w := by
  rw [theta_apply, theta_apply, theta_apply, ← ell_tensor, Φ.map_comp, Φ.mu_natural,
    ← mulB_apply, χ.map_mul]

/-- Functionals on `Dual(V ⊗ W)` are determined by their values on `u ⊗ w`. -/
theorem dual_tensor_ext (V W : FDRep ℂ G)
    (F₁ F₂ : Module.Dual ℂ (Module.Dual ℂ (V ⊗ W : FDRep ℂ G)))
    (h : ∀ u w, F₁ (TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w)) =
      F₂ (TensorProduct.dualDistrib ℂ V W (u ⊗ₜ w))) : F₁ = F₂ := by
  have hsurj : Function.Surjective (TensorProduct.dualDistrib ℂ V W) := by
    rw [← TensorProduct.toLinearMap_dualDistribEquiv]
    exact (TensorProduct.dualDistribEquiv ℂ V W).surjective
  have : F₁ ∘ₗ TensorProduct.dualDistrib ℂ V W = F₂ ∘ₗ TensorProduct.dualDistrib ℂ V W :=
    TensorProduct.ext' h
  ext ξ
  obtain ⟨z, rfl⟩ := hsurj ξ
  exact LinearMap.congr_fun this z

/-- **A fiber functor whose Galois algebra has a character is symmetric.** -/
theorem symm_of_char (χ : Φ.GalChar) (V W : FDRep ℂ G) (a : Φ.T V) (b : Φ.T W) :
    Φ.map (β_ V W).hom (Φ.mu V W a b) = Φ.mu W V b a := by
  apply theta_injective χ
  apply dual_tensor_ext
  intro w u
  rw [theta_apply, ← Φ.map_comp, braid_ell, ← theta_apply, theta_mu, theta_mu, mul_comm]

/-! ### `θ` is bijective -/

/-- Naturality of `θ`. -/
theorem theta_natural (χ : Φ.GalChar) {V W : FDRep ℂ G} (f : V ⟶ W) (φ : Φ.T V) :
    theta χ W (Φ.map f φ) = (lin f).dualMap.dualMap (theta χ V φ) := by
  ext w
  rw [theta_apply, ← Φ.map_comp, ell_comp]
  rfl

theorem theta_bijective (χ : Φ.GalChar) (V : FDRep ℂ G) : Function.Bijective (theta χ V) := by
  refine ⟨theta_injective χ V, ?_⟩
  -- first the regular representation
  have hA : Function.Surjective (theta χ (A G)) := by
    have hinj := theta_injective χ (A G)
    have hdim : Module.finrank ℂ Φ.B =
        Module.finrank ℂ (Module.Dual ℂ (Module.Dual ℂ (A G))) := by
      rw [Subspace.dual_finrank_eq, Subspace.dual_finrank_eq, finrank_B]
      change Fintype.card G = Module.finrank ℂ (G → ℂ)
      simp
    exact (LinearMap.injective_iff_surjective_of_finrank_eq_finrank hdim).1 hinj
  intro ξ
  let b := Module.finBasis ℂ V
  choose c hc using fun i => hA ((lin (ell V (b.coord i))).dualMap.dualMap ξ)
  refine ⟨∑ i, Φ.map (rr V (b i)) (c i), ?_⟩
  rw [map_sum]
  simp only [theta_natural, hc]
  have : ∀ i, (lin (rr V (b i))).dualMap.dualMap ((lin (ell V (b.coord i))).dualMap.dualMap ξ) =
      (lin (ell V (b.coord i) ≫ rr V (b i))).dualMap.dualMap ξ := fun i => rfl
  simp only [this]
  rw [← LinearMap.sum_apply]
  have h2 : ∑ i, (lin (ell V (b.coord i) ≫ rr V (b i))).dualMap.dualMap =
      (lin (∑ i, ell V (b.coord i) ≫ rr V (b i))).dualMap.dualMap := by
    rw [lin_sum]
    ext ξ' u
    rw [LinearMap.sum_apply, LinearMap.sum_apply]
    change ∑ d, ξ' (u ∘ₗ lin (ell V (b.coord d) ≫ rr V (b d))) =
      ξ' (u ∘ₗ ∑ i, lin (ell V (b.coord i) ≫ rr V (b i)))
    have hc : u ∘ₗ ∑ i, lin (ell V (b.coord i) ≫ rr V (b i)) =
        ∑ i, u ∘ₗ lin (ell V (b.coord i) ≫ rr V (b i)) := by
      ext x; simp [LinearMap.sum_apply]
    rw [hc, map_sum]
  rw [h2, sum_ell_rr]
  rfl

/-- **`dim ω(V) = dim V`.** -/
theorem finrank_T (χ : Φ.GalChar) (V : FDRep ℂ G) :
    Module.finrank ℂ (Φ.T V) = Module.finrank ℂ V := by
  rw [(LinearEquiv.ofBijective _ (theta_bijective χ V)).finrank_eq, Subspace.dual_finrank_eq,
    Subspace.dual_finrank_eq]

end RepFiber

end AutoTQFT
