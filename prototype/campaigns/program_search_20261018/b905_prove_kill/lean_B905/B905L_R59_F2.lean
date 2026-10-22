import B905L_R59_Cross


/-!
# Round 59 (part 1, `F₂` form): the half-projection map is `F₂`-linear with isotropic image

Fix an element `a` with fixed-lattice data `F` (basis `U = U_a` of `Λ^{S_a}`, Gram matrix
`H = Uᵀ G U`, `d = d_a`).  Coordinates mod 2 identify `Λ^{S_a}/2Λ^{S_a}` with `F₂^d`.

* `betaForm F a` is the explicit bilinear form `ξ, η ↦ ξᵀ H η mod 2` on `F₂^d`, and
  `radA F a` its radical.  **`mem_radA_iff`**: an integral coordinate vector `η` lies in the
  radical mod 2 iff `U η ∈ (1 + S_a)Λ`.  So `F₂^d / radA ≅ V_a = Λ^{S_a}/(1 + S_a)Λ`, and
  `betaForm` induces on it the form `⟨·,·⟩ mod 2`, which is therefore **nondegenerate**.
* `toralKer L` is the toral subgroup `K = {k | S_k = 1}` as an `F₂`-subspace of `F₂^r`.
* **`psiA`**: the map `K → F₂^d / radA`, `k ↦ [coordinates of p_a(k) mod 2]`, where
  `p_a(k) = (v_k + S_a v_k)/2`, is `F₂`-linear (`half_add_mod`).
* **`psiA_isotropic`** / **`psiA_rank_bound`**: if every nonzero element has type zero, the image
  of `psiA` is totally isotropic for the induced (nondegenerate) form, hence
  `2 · dim (image) + dim radA ≤ d_a`, i.e. `dim image ≤ dim V_a / 2`, and
  `dim K = dim ker psiA + dim image` (`psiA_rank_nullity`, `toral_dim_bound`).
* **`psiFam`, `psiFam_rank_bound`**: the same for a finite family `(a_i)` of elements (e.g. a basis
  of the image `E`): `k ↦ ([p_{a_i}(k)])_i ∈ ⊕_i V_{a_i}` is `F₂`-linear with totally isotropic
  image for the orthogonal sum `betaFam` of the forms, so
  `2 · dim (range) + dim rad ≤ ∑_i d_{a_i}`.  (The cross pairing `⟨p_a, p_b⟩ mod 2`, `a ≠ b`, is not
  well defined on `V_a × V_b`, so the orthogonal sum is the natural form on `⊕_a V_a`.)
-/

open Matrix Module

namespace B905.LatticeL
namespace R59

open K11 R13 R15 R16 R20 R21 R33 R39 R57 R58

variable {c r : ℕ}

/-! ### An abstract isotropy bound -/

/-- If `W` is totally isotropic for a reflexive form `B`, then
`2 dim (W + rad B) ≤ dim V + dim rad B`. -/
theorem two_mul_finrank_sup_rad_le {V : Type*} [AddCommGroup V] [Module (ZMod 2) V]
    [FiniteDimensional (ZMod 2) V] (B : LinearMap.BilinForm (ZMod 2) V) (hB : B.IsRefl)
    (W : Submodule (ZMod 2) V) (hW : ∀ x ∈ W, ∀ y ∈ W, B x y = 0) :
    2 * finrank (ZMod 2) (W ⊔ B.orthogonal ⊤ : Submodule (ZMod 2) V) ≤
      finrank (ZMod 2) V + finrank (ZMod 2) (B.orthogonal ⊤) := by
  set R := B.orthogonal ⊤ with hR
  set W' := W ⊔ R with hW'
  have hRmem : ∀ z, z ∈ R → ∀ x, B x z = 0 := by
    intro z hz x
    rw [hR, LinearMap.BilinForm.mem_orthogonal_iff] at hz
    exact hz x Submodule.mem_top
  have hle : W' ≤ B.orthogonal W' := by
    intro y hy
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro x hx
    show B x y = 0
    obtain ⟨w1, hw1, r1, hr1, rfl⟩ := Submodule.mem_sup.1 hx
    obtain ⟨w2, hw2, r2, hr2, rfl⟩ := Submodule.mem_sup.1 hy
    have h1 : B r1 w2 = 0 := hB _ _ (hRmem r1 hr1 w2)
    simp only [map_add, LinearMap.add_apply, hW w1 hw1 w2 hw2, hRmem r2 hr2, h1] at *
    simp
  have h := LinearMap.BilinForm.finrank_add_finrank_orthogonal hB W'
  have hinf : W' ⊓ R = R := inf_eq_right.2 le_sup_right
  rw [hinf] at h
  have h2 := Submodule.finrank_mono hle
  omega

/-! ### The toral subspace -/

/-- The toral subgroup `K = {k | S_k = 1}` as an `F₂`-subspace. -/
def toralKer {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {k | L.S k = 1}
  add_mem' := by
    intro x y hx hy
    simp only [Set.mem_setOf_eq] at *
    rw [L.S_add, hx, hy, Matrix.one_mul]
  zero_mem' := L.S_zero
  smul_mem' := by
    intro s x hx
    simp only [Set.mem_setOf_eq] at *
    rcases (by decide : ∀ w : ZMod 2, w = 0 ∨ w = 1) s with rfl | rfl
    · rw [zero_smul]; exact L.S_zero
    · rw [one_smul]; exact hx

/-! ### The form on fixed coordinates mod 2 -/

/-- `H_a mod 2`. -/
noncomputable def Hbar {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : Matrix (Fin (F.d a)) (Fin (F.d a)) (ZMod 2) :=
  (R11.Hfix F a).map (Int.castRingHom (ZMod 2))

/-- The explicit form `ξ, η ↦ ξᵀ H_a η mod 2` on `F₂^{d_a}`. -/
noncomputable def betaForm {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : LinearMap.BilinForm (ZMod 2) (Fin (F.d a) → ZMod 2) :=
  Matrix.toBilin' (Hbar F a)

/-- Its radical. -/
noncomputable def radA {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : Submodule (ZMod 2) (Fin (F.d a) → ZMod 2) :=
  (betaForm F a).orthogonal ⊤

/-- Reduction mod 2 of an integral vector. -/
def red2 {n : ℕ} (x : Fin n → ℤ) : Fin n → ZMod 2 := fun i => ((x i : ℤ) : ZMod 2)

lemma red2_add {n : ℕ} (x y : Fin n → ℤ) : red2 (x + y) = red2 x + red2 y := by
  funext i; simp [red2]

lemma red2_mulVec {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (a : Fin r → ZMod 2) (η : Fin (F.d a) → ℤ) :
    Hbar F a *ᵥ red2 η = red2 (R11.Hfix F a *ᵥ η) := by
  funext i
  simp [red2, Hbar, Matrix.mulVec, dotProduct, Matrix.map_apply]

lemma betaForm_red2 (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) (ξ η : Fin (F.d a) → ℤ) :
    betaForm F a (red2 ξ) (red2 η) =
      (((F.U a *ᵥ ξ) ⬝ᵥ (Γ.G *ᵥ (F.U a *ᵥ η)) : ℤ) : ZMod 2) := by
  rw [U_dot Γ (F.U a), betaForm, Matrix.toBilin'_apply']
  rw [red2_mulVec F a η]
  simp [red2, dotProduct]

lemma betaForm_symm (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : (betaForm F a).IsRefl := by
  apply LinearMap.BilinForm.IsSymm.isRefl
  refine ⟨fun x y => ?_⟩
  simp only [betaForm, Matrix.toBilin'_apply']
  rw [dotProduct_comm, ← Matrix.vecMul_transpose, ← Matrix.dotProduct_mulVec]
  have : (Hbar F a)ᵀ = Hbar F a := by
    rw [Hbar, ← Matrix.transpose_map, R11.Hfix_symm Γ F a]
  rw [this]

lemma mem_radA_iff_red {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L) (a : Fin r → ZMod 2) (η : Fin (F.d a) → ZMod 2) :
    η ∈ radA F a ↔ Hbar F a *ᵥ η = 0 := by
  constructor
  · intro h
    rw [radA, LinearMap.BilinForm.mem_orthogonal_iff] at h
    funext j
    have := h (Pi.single j 1) Submodule.mem_top
    simp only [LinearMap.BilinForm.IsOrtho, betaForm, Matrix.toBilin'_apply'] at this
    simpa [dotProduct, Pi.single_apply] using this
  · intro h
    rw [radA, LinearMap.BilinForm.mem_orthogonal_iff]
    intro x _
    simp only [LinearMap.BilinForm.IsOrtho, betaForm, Matrix.toBilin'_apply', h,
      dotProduct_zero]

/-- **The radical in lattice terms**: `η mod 2 ∈ radA ↔ U η ∈ (1 + S_a)Λ`.  Hence
`F₂^{d_a} / radA ≅ Λ^{S_a} / (1 + S_a)Λ`, and the form induced by `betaForm` is `⟨·,·⟩ mod 2`,
nondegenerate. -/
theorem mem_radA_iff (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (η : Fin (F.d a) → ℤ) :
    red2 η ∈ radA F a ↔ ∃ z : Fin c → ℤ, F.U a *ᵥ η = z + L.S a *ᵥ z := by
  have hUfix : ∀ y, L.S a *ᵥ (F.U a *ᵥ y) = F.U a *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [Matrix.mulVec_mulVec]
    exact sub_eq_zero.1 h
  constructor
  · intro h
    apply image_of_two_dvd_inner Γ L F a _ (hUfix η)
    intro y hy
    obtain ⟨ζ, rfl⟩ := F.U_spans a y (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hy, sub_self])
    rw [radA, LinearMap.BilinForm.mem_orthogonal_iff] at h
    have h1 := h (red2 ζ) Submodule.mem_top
    try simp only [LinearMap.BilinForm.IsOrtho] at h1
    rw [betaForm_red2 Γ F a, inner_comm Γ] at h1
    exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 h1
  · rintro ⟨z, hz⟩
    rw [radA, LinearMap.BilinForm.mem_orthogonal_iff]
    intro x _
    show betaForm F a x (red2 η) = 0
    have hS : L.S a * L.S a = 1 := S_invol L a
    have hc := fixed_coords Γ (L.S a) (L.isometry a) hS (F.U a) (F.U_fixed a) η z hz
    have hH : Hbar F a *ᵥ red2 η = 0 := by
      funext i
      have e : (Hbar F a *ᵥ red2 η) i = (((R11.Hfix F a *ᵥ η) i : ℤ) : ZMod 2) := by
        rw [red2_mulVec F a η]; rfl
      rw [e, hc]
      simp only [Pi.smul_apply, smul_eq_mul, Int.cast_mul, Pi.zero_apply]
      rw [show ((2 : ℤ) : ZMod 2) = 0 by decide, zero_mul]
    simp only [betaForm, Matrix.toBilin'_apply', hH, dotProduct_zero]

/-! ### The half-projection map -/

/-- The lattice vector of a toral element: `v = adj(G) τ_k` (so `G v = τ_k`). -/
noncomputable def torV (Γ : GramData c) (L : LiftedAction Γ.G r) (k : Fin r → ZMod 2) :
    Fin c → ℤ :=
  Γ.G.adjugate *ᵥ (fun i => topBit (L.t k i))

lemma torV_spec (Γ : GramData c) (L : LiftedAction Γ.G r) (k : Fin r → ZMod 2) :
    Γ.G *ᵥ torV Γ L k = fun i => topBit (L.t k i) := by
  rw [torV, Matrix.mulVec_mulVec, Matrix.mul_adjugate, Γ.det_one, one_smul, Matrix.one_mulVec]

/-- The half-projection `p_a(k)` of a toral element (any choice; it is unique). -/
noncomputable def halfP (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (k : toralKer L) : Fin c → ℤ :=
  Classical.choose (toral_half_exists Γ L a k.1 k.2 (torV Γ L k.1) (torV_spec Γ L k.1))

lemma halfP_spec (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (k : toralKer L) :
    torV Γ L k.1 + L.S a *ᵥ torV Γ L k.1 = (2 : ℤ) • halfP Γ L a k :=
  Classical.choose_spec (toral_half_exists Γ L a k.1 k.2 (torV Γ L k.1) (torV_spec Γ L k.1))

lemma halfP_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (k : toralKer L) : L.S a *ᵥ halfP Γ L a k = halfP Γ L a k :=
  half_fixed Γ L a _ _ (halfP_spec Γ L a k)

open Classical in
/-- Coordinates of a fixed vector in the basis `U_a`. -/
noncomputable def fixCoord {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) (x : Fin c → ℤ) : Fin (F.d a) → ℤ :=
  if h : ∃ ξ, F.U a *ᵥ ξ = x then Classical.choose h else 0

open Classical in
lemma fixCoord_spec {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L) (a : Fin r → ZMod 2) (x : Fin c → ℤ)
    (hx : L.S a *ᵥ x = x) : F.U a *ᵥ fixCoord F a x = x := by
  have h : ∃ ξ, F.U a *ᵥ ξ = x :=
    F.U_spans a x (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx, sub_self])
  rw [fixCoord, dif_pos h]
  exact Classical.choose_spec h

/-- The coordinates mod 2 of `p_a(k)`. -/
noncomputable def psi0 (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (k : toralKer L) : Fin (F.d a) → ZMod 2 :=
  red2 (fixCoord F a (halfP Γ L a k))

/-- Additivity of `psi0` modulo the radical. -/
lemma psi0_add_sub_mem (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (k k' : toralKer L) :
    psi0 Γ L F a (k + k') - (psi0 Γ L F a k + psi0 Γ L F a k') ∈ radA F a := by
  obtain ⟨z, hz⟩ := half_add_mod Γ L a k.1 k'.1 k.2 k'.2 _ _ _ _ _ (halfP Γ L a (k + k'))
    (torV_spec Γ L k.1) (torV_spec Γ L k'.1) (torV_spec Γ L (k + k').1)
    (halfP_spec Γ L a k) (halfP_spec Γ L a k') (halfP_spec Γ L a (k + k'))
  have hS : L.S a * L.S a = 1 := S_invol L a
  obtain ⟨η, hη⟩ := exists_fixed_coords (L.S a) hS (F.U a) (F.U_spans a) z
  set ξ := fixCoord F a (halfP Γ L a k)
  set ξ' := fixCoord F a (halfP Γ L a k')
  set ξ'' := fixCoord F a (halfP Γ L a (k + k'))
  have h1 : F.U a *ᵥ ξ = halfP Γ L a k := fixCoord_spec F a _ (halfP_fixed Γ L a k)
  have h2 : F.U a *ᵥ ξ' = halfP Γ L a k' := fixCoord_spec F a _ (halfP_fixed Γ L a k')
  have h3 : F.U a *ᵥ ξ'' = halfP Γ L a (k + k') :=
    fixCoord_spec F a _ (halfP_fixed Γ L a (k + k'))
  have heq : ξ'' = ξ + ξ' + η := by
    apply F.U_indep a
    simp only [Matrix.mulVec_add]
    rw [h1, h2, h3, hη, hz]
  have : psi0 Γ L F a (k + k') - (psi0 Γ L F a k + psi0 Γ L F a k') = red2 η := by
    show red2 ξ'' - (red2 ξ + red2 ξ') = red2 η
    rw [heq, red2_add, red2_add]; abel
  rw [this, mem_radA_iff Γ L F a]
  exact ⟨z, hη⟩

/-- **The half-projection map** `ψ_a : K → F₂^{d_a} / radA ≅ V_a`, `k ↦ [p_a(k)]`, as an
`F₂`-linear map. -/
noncomputable def psiA (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) : toralKer L →ₗ[ZMod 2] ((Fin (F.d a) → ZMod 2) ⧸ radA F a) :=
  AddMonoidHom.toZModLinearMap 2
    (AddMonoidHom.mk' (fun k => (radA F a).mkQ (psi0 Γ L F a k)) (fun k k' => by
      rw [← map_add]
      exact (Submodule.Quotient.eq _).2 (psi0_add_sub_mem Γ L F a k k')))

lemma psiA_apply (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (k : toralKer L) :
    psiA Γ L F a k = (radA F a).mkQ (psi0 Γ L F a k) := rfl

/-- **Isotropy**: if every nonzero element has type zero, the representatives `psi0` of the image
of `psiA` are pairwise orthogonal for `betaForm` (`⟨p_a(k), p_a(k')⟩ ∈ 2ℤ`). -/
theorem psiA_isotropic (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) (k k' : toralKer L) :
    betaForm F a (psi0 Γ L F a k) (psi0 Γ L F a k') = 0 := by
  rw [psi0, psi0, betaForm_red2 Γ F a, fixCoord_spec F a _ (halfP_fixed Γ L a k),
    fixCoord_spec F a _ (halfP_fixed Γ L a k')]
  have h := (coupling_isotropic Γ L F hT a k.1 k'.1 k.2 k'.2 _ _ _ _ (torV_spec Γ L k.1)
    (torV_spec Γ L k'.1) (halfP_spec Γ L a k) (halfP_spec Γ L a k')).2
  exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 h

/-- **The rank bound**: if every nonzero element has type zero, then
`2 · dim (range ψ_a) + dim radA ≤ d_a`, i.e. the image of the toral group in
`V_a = Λ^{S_a}/(1 + S_a)Λ` has dimension at most `dim V_a / 2`. -/
theorem psiA_rank_bound (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) :
    2 * finrank (ZMod 2) (LinearMap.range (psiA Γ L F a)) + finrank (ZMod 2) (radA F a) ≤
      F.d a := by
  have hR' : (betaForm F a).orthogonal ⊤ = radA F a := rfl
  -- `W` is totally isotropic
  have hWiso : ∀ x ∈ Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)),
      ∀ y ∈ Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)), betaForm F a x y = 0 := by
    intro x hx y hy
    induction hx using Submodule.span_induction with
    | mem x hx =>
      induction hy using Submodule.span_induction with
      | mem y hy =>
        obtain ⟨k, rfl⟩ := hx
        obtain ⟨k', rfl⟩ := hy
        exact psiA_isotropic Γ L F hT a k k'
      | zero => simp
      | add y z _ _ h1 h2 => rw [map_add, h1, h2, add_zero]
      | smul s y _ h => rw [map_smul, h, smul_zero]
    | zero => simp
    | add x z _ _ h1 h2 => rw [map_add, LinearMap.add_apply, h1, h2, add_zero]
    | smul s x _ h => rw [map_smul, LinearMap.smul_apply, h, smul_zero]
  have hbound := two_mul_finrank_sup_rad_le (betaForm F a) (betaForm_symm Γ F a) _ hWiso
  rw [Module.finrank_fin_fun, hR'] at hbound
  have hRW : radA F a ≤ Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)) ⊔ radA F a :=
    le_sup_right
  have hrange : LinearMap.range (psiA Γ L F a) ≤
      (Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)) ⊔ radA F a).map (radA F a).mkQ := by
    rintro _ ⟨k, rfl⟩
    exact ⟨psi0 Γ L F a k, Submodule.mem_sup_left (Submodule.subset_span ⟨k, rfl⟩), rfl⟩
  have hrn := LinearMap.finrank_range_add_finrank_ker
    ((radA F a).mkQ.domRestrict (Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)) ⊔ radA F a))
  rw [LinearMap.range_domRestrict] at hrn
  have hker : LinearMap.ker ((radA F a).mkQ.domRestrict
      (Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)) ⊔ radA F a)) =
      (radA F a).comap (Submodule.span (ZMod 2) (Set.range (psi0 Γ L F a)) ⊔ radA F a).subtype := by
    ext x
    simp [LinearMap.mem_ker, Submodule.mkQ_apply, Submodule.Quotient.mk_eq_zero]
  rw [hker, (Submodule.comapSubtypeEquivOfLe hRW).finrank_eq] at hrn
  have h1 := Submodule.finrank_mono hrange
  omega

/-- Rank–nullity for `ψ_a`: `dim K = dim ker ψ_a + dim range ψ_a`. -/
theorem psiA_rank_nullity (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) :
    finrank (ZMod 2) (toralKer L) = finrank (ZMod 2) (LinearMap.ker (psiA Γ L F a)) +
      finrank (ZMod 2) (LinearMap.range (psiA Γ L F a)) := by
  have := LinearMap.finrank_range_add_finrank_ker (psiA Γ L F a)
  omega

/-- **The dimension bound** `t ≤ dim ker ψ_a + (d_a − dim radA)/2`, where `t = dim K`
(stated without division). -/
theorem toral_dim_bound (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) :
    2 * finrank (ZMod 2) (toralKer L) + finrank (ZMod 2) (radA F a) ≤
      2 * finrank (ZMod 2) (LinearMap.ker (psiA Γ L F a)) + F.d a := by
  have h1 := psiA_rank_bound Γ L F hT a
  have h2 := psiA_rank_nullity Γ L F a
  omega

/-! ### The orthogonal sum over a family of image elements -/

section Generic

variable {K V : Type*} [AddCommGroup K] [Module (ZMod 2) K] [AddCommGroup V] [Module (ZMod 2) V]
  [FiniteDimensional (ZMod 2) V]

/-- The linear map `K → V / rad B` induced by a function that is additive modulo `rad B`. -/
noncomputable def isoMap (B : LinearMap.BilinForm (ZMod 2) V) (f : K → V)
    (hf : ∀ k k', f (k + k') - (f k + f k') ∈ B.orthogonal ⊤) :
    K →ₗ[ZMod 2] (V ⧸ B.orthogonal ⊤) :=
  AddMonoidHom.toZModLinearMap 2
    (AddMonoidHom.mk' (fun k => (B.orthogonal ⊤).mkQ (f k)) (fun k k' => by
      rw [← map_add]
      exact (Submodule.Quotient.eq _).2 (hf k k')))

/-- **Generic isotropic-image bound**: if `f` is additive modulo `rad B` and its values are
pairwise `B`-orthogonal, the induced map has `2 · dim range + dim rad B ≤ dim V`. -/
theorem isoMap_rank_bound (B : LinearMap.BilinForm (ZMod 2) V) (hB : B.IsRefl) (f : K → V)
    (hf : ∀ k k', f (k + k') - (f k + f k') ∈ B.orthogonal ⊤)
    (hiso : ∀ k k', B (f k) (f k') = 0) :
    2 * finrank (ZMod 2) (LinearMap.range (isoMap B f hf)) +
      finrank (ZMod 2) (B.orthogonal ⊤) ≤ finrank (ZMod 2) V := by
  have hWiso : ∀ x ∈ Submodule.span (ZMod 2) (Set.range f),
      ∀ y ∈ Submodule.span (ZMod 2) (Set.range f), B x y = 0 := by
    intro x hx y hy
    induction hx using Submodule.span_induction with
    | mem x hx =>
      induction hy using Submodule.span_induction with
      | mem y hy =>
        obtain ⟨k, rfl⟩ := hx
        obtain ⟨k', rfl⟩ := hy
        exact hiso k k'
      | zero => simp
      | add y z _ _ h1 h2 => rw [map_add, h1, h2, add_zero]
      | smul s y _ h => rw [map_smul, h, smul_zero]
    | zero => simp
    | add x z _ _ h1 h2 => rw [map_add, LinearMap.add_apply, h1, h2, add_zero]
    | smul s x _ h => rw [map_smul, LinearMap.smul_apply, h, smul_zero]
  have hbound := two_mul_finrank_sup_rad_le B hB _ hWiso
  have hRW : B.orthogonal ⊤ ≤ Submodule.span (ZMod 2) (Set.range f) ⊔ B.orthogonal ⊤ :=
    le_sup_right
  have hrange : LinearMap.range (isoMap B f hf) ≤
      (Submodule.span (ZMod 2) (Set.range f) ⊔ B.orthogonal ⊤).map (B.orthogonal ⊤).mkQ := by
    rintro _ ⟨k, rfl⟩
    exact ⟨f k, Submodule.mem_sup_left (Submodule.subset_span ⟨k, rfl⟩), rfl⟩
  have hrn := LinearMap.finrank_range_add_finrank_ker
    ((B.orthogonal ⊤).mkQ.domRestrict (Submodule.span (ZMod 2) (Set.range f) ⊔ B.orthogonal ⊤))
  rw [LinearMap.range_domRestrict] at hrn
  have hker : LinearMap.ker ((B.orthogonal ⊤).mkQ.domRestrict
      (Submodule.span (ZMod 2) (Set.range f) ⊔ B.orthogonal ⊤)) =
      (B.orthogonal ⊤).comap (Submodule.span (ZMod 2) (Set.range f) ⊔ B.orthogonal ⊤).subtype := by
    ext x
    simp [LinearMap.mem_ker, Submodule.mkQ_apply, Submodule.Quotient.mk_eq_zero]
  rw [hker, (Submodule.comapSubtypeEquivOfLe hRW).finrank_eq] at hrn
  have h1 := Submodule.finrank_mono hrange
  omega

end Generic

section Family

variable {ι : Type} [Fintype ι]

/-- The orthogonal sum `⊕_i betaForm F (a_i)` on `∏_i F₂^{d_{a_i}}`. -/
noncomputable def betaFam {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (as : ι → Fin r → ZMod 2) :
    LinearMap.BilinForm (ZMod 2) (∀ i, Fin (F.d (as i)) → ZMod 2) :=
  ∑ i, (betaForm F (as i)).compl₁₂ (LinearMap.proj i) (LinearMap.proj i)

lemma betaFam_apply {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (as : ι → Fin r → ZMod 2) (x y : ∀ i, Fin (F.d (as i)) → ZMod 2) :
    betaFam F as x y = ∑ i, betaForm F (as i) (x i) (y i) := by
  simp [betaFam, LinearMap.sum_apply]

lemma betaFam_refl (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (as : ι → Fin r → ZMod 2) : (betaFam F as).IsRefl := by
  intro x y h
  rw [betaFam_apply] at h ⊢
  rw [← h]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  simp only [betaForm, Matrix.toBilin'_apply']
  rw [dotProduct_comm, ← Matrix.vecMul_transpose, ← Matrix.dotProduct_mulVec]
  rw [Hbar, ← Matrix.transpose_map, R11.Hfix_symm Γ F (as i)]

lemma mem_radFam {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (as : ι → Fin r → ZMod 2) (x : ∀ i, Fin (F.d (as i)) → ZMod 2)
    (hx : ∀ i, x i ∈ radA F (as i)) : x ∈ (betaFam F as).orthogonal ⊤ := by
  rw [LinearMap.BilinForm.mem_orthogonal_iff]
  intro y _
  show betaFam F as y x = 0
  rw [betaFam_apply]
  refine Finset.sum_eq_zero (fun i _ => ?_)
  have := hx i
  rw [radA, LinearMap.BilinForm.mem_orthogonal_iff] at this
  exact this (y i) Submodule.mem_top

/-- **The half-projection map to `⊕_i V_{a_i}`**: `k ↦ ([p_{a_i}(k)])_i`. -/
noncomputable def psiFam (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (as : ι → Fin r → ZMod 2) :
    toralKer L →ₗ[ZMod 2] ((∀ i, Fin (F.d (as i)) → ZMod 2) ⧸ (betaFam F as).orthogonal ⊤) :=
  isoMap (betaFam F as) (fun k i => psi0 Γ L F (as i) k) (fun k k' =>
    mem_radFam F as _ (fun i => psi0_add_sub_mem Γ L F (as i) k k'))

/-- **The family bound**: if every nonzero element has type zero, then for any family `a_i` of
elements the image of the toral group in `⊕_i V_{a_i}` is totally isotropic for the orthogonal sum
of the nondegenerate forms, so `2 · dim (range Ψ) + dim rad ≤ ∑_i d_{a_i}`. -/
theorem psiFam_rank_bound (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (as : ι → Fin r → ZMod 2) :
    2 * finrank (ZMod 2) (LinearMap.range (psiFam Γ L F as)) +
      finrank (ZMod 2) ((betaFam F as).orthogonal ⊤) ≤ ∑ i, F.d (as i) := by
  have h := isoMap_rank_bound (betaFam F as) (betaFam_refl Γ F as)
    (fun k i => psi0 Γ L F (as i) k)
    (fun k k' => mem_radFam F as _ (fun i => psi0_add_sub_mem Γ L F (as i) k k'))
    (fun k k' => by
      rw [betaFam_apply]
      exact Finset.sum_eq_zero (fun i _ => psiA_isotropic Γ L F hT (as i) k k'))
  rw [Module.finrank_pi_fintype] at h
  simp only [Module.finrank_fin_fun] at h
  exact h

end Family

end R59
end B905.LatticeL
