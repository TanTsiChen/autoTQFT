import NearGroupRigid
import HeisenbergAbstract

/-!
# The compressed Heisenberg form of the recoupling data (ROUTE_codex2 eqs. (11), (12), (20))

For a spherical realization of a near-group ring with irrational `d` and `κ = N k`:

* `heisenberg_T_basis`: `T = Hom(ρ, ρ ⊗ ρ)` has a basis `f (x, r)`, `x ∈ K`, `r < k`, on which
  Izumi's normalised conjugations act by the regular shift: `f (x, r) ≫ γ'_c = f (x c, r)`.
  Hence `T ≅ ℂ^K ⊗ E` with `dim E = k`, and `U ≅ reg ⊗ 1_E`.
* `NGBasis.ofBasis`: any linear basis of `T` extends to a fusion basis (with dual projections).
* `Uc_heis`: in the resulting fusion basis the mixed matrix is the scaled shift
  `U(g)_{(y,s),(x,r)} = λ_g⁻¹ δ_{s,r} δ_{y, x g⁻¹}`.
* `NGHeisenbergSystem`: the rigid recoupling system in this compressed form, with
  `heisenbergSystem_nonempty`: every realization yields one.
* `NGHeisenbergSystem.correction_compressed`: the group-channel correction of the all-`ρ`
  pentagon is `δ_{s,r} λ_{g₀}⁻¹ Q_{g₀;ij} R_{uv;g₀}` with `g₀` determined by `y = x g₀⁻¹`
  (ROUTE_codex2 eq. (20)); it contains the identity on `E`.

The second Weyl operator `V(h)` of ROUTE_codex2 eq. (8) is not used: the shift form of `U`
alone yields (12) and (20).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} (h : R.IsRankOneExtension X)
  (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

variable (E) in
/-- Izumi's normalised conjugation acting on `T` by `t ↦ t ≫ γ'_c`. -/
def Ulin (c : {c : ι // c ≠ X}) : (ρ ⟶ ρ ⊗ ρ) →ₗ[ℂ] (ρ ⟶ ρ ⊗ ρ) :=
  Linear.rightComp ℂ (E.S X) (E.gamN h hpt c)

include h hpt in
theorem chi_injective (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    Function.Injective fun (k c : {c : ι // c ≠ X}) => E.trH k.1 (E.gamN h hpt c) := by
  intro a b hab
  have hcard := AbstractIzumi.izumi_multiplicities (E.mu_injective h hpt) (E.chi_mul h hpt)
    (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
    (E.character_identity h hpt) b
  rw [Finset.card_eq_one] at hcard
  obtain ⟨m, hm⟩ := hcard
  have ha : a ∈ univ.filter (fun k => (fun c => E.trH k.1 (E.gamN h hpt c)) =
      fun c => E.trH b.1 (E.gamN h hpt c)) := by simpa using hab
  have hb : b ∈ univ.filter (fun k => (fun c => E.trH k.1 (E.gamN h hpt c)) =
      fun c => E.trH b.1 (E.gamN h hpt c)) := by simp
  rw [hm] at ha hb
  simp only [Finset.mem_singleton] at ha hb
  rw [ha, hb]

/-- **The Heisenberg basis of `T`** (ROUTE_codex2 eqs. (11)–(12)). -/
theorem heisenberg_T_basis (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * k) :
    ∃ f : Module.Basis ({c : ι // c ≠ X} × Fin k) ℂ (ρ ⟶ ρ ⊗ ρ),
      ∀ c x r, f (x, r) ≫ E.gamN h hpt c = f (E.mu h hpt x c, r) := by
  have hcomm : ∀ a b, E.mu h hpt a b = E.mu h hpt b a := fun a b =>
    AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) a b
  have horth : ∀ c, ∑ k : {c : ι // c ≠ X}, (E.trH k.1 (E.gamN h hpt c))⁻¹ =
      if c = uK h then (Fintype.card {c : ι // c ≠ X} : ℂ) else 0 := by
    intro c
    have hN : (Fintype.card {c : ι // c ≠ X} : ℂ) ≠ 0 := by
      have : Nonempty {c : ι // c ≠ X} := ⟨uK h⟩
      exact_mod_cast Fintype.card_ne_zero
    have := AbstractIzumi.izumi_orth (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) c (uK h)
    simp only [E.chi_unit h hpt, mul_one] at this
    rw [← Finset.mul_sum] at this
    have h2 : ∑ k : {c : ι // c ≠ X}, (E.trH k.1 (E.gamN h hpt c))⁻¹ =
        (Fintype.card {c : ι // c ≠ X} : ℂ) * (if c = uK h then 1 else 0) := by
      rw [← this, ← mul_assoc, mul_inv_cancel₀ hN, one_mul]
    rw [h2]
    split_ifs <;> simp
  have hUu : Ulin E h hpt (uK h) = LinearMap.id := by
    ext v
    simp [Ulin, Linear.rightComp, E.gamN_unit h hpt]
  have htr : ∀ c, LinearMap.trace ℂ _ (Ulin E h hpt c) =
      if c = uK h then ((Fintype.card {c : ι // c ≠ X} : ℂ) * k) else 0 := by
    intro c
    have := E.trace_U_eq h hpt hirr c
    rw [trH] at this
    rw [Ulin, this, hk]
    push_cast
    rfl
  obtain ⟨f, hf⟩ := HeisenbergAbstract.heisenberg_basis (U := Ulin E h hpt)
    (E.mu_injective h hpt) hcomm (E.chi_mul h hpt) (E.chi_ne_zero h hpt) (E.chi_unit h hpt)
    (chi_injective h hpt hirr) horth (E.U_mul h hpt) hUu htr
  exact ⟨f, fun c x r => hf c x r⟩

end SphericalRealization

namespace SphericalRealization.NGBasis

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (B : NGBasis E X J)

local notation "ρ" => E.S X

/-- **Re-basing a fusion basis** along any linear basis `f` of `T = Hom(ρ, ρ ⊗ ρ)`: the new
vectors are `f a`, the new dual projections `p'_a = ∑_w (f.repr t_w)_a p_w`. -/
def ofBasis {J' : Type} [Fintype J'] [DecidableEq J']
    (f : Module.Basis J' ℂ (ρ ⟶ ρ ⊗ ρ)) : NGBasis E X J' where
  t := f
  p a := ∑ w, (f.repr (B.t w) a) • B.p w
  s := B.s
  q := B.q
  tp a b := by
    have hexp := congrArg (fun v => f.repr v b) (expand_in B (f a))
    simp only [map_sum, map_smul, Finsupp.coe_finsetSum, Finsupp.coe_smul, Finset.sum_apply,
      Pi.smul_apply, smul_eq_mul, Module.Basis.repr_self] at hexp
    rw [Preadditive.comp_sum]
    have : ∀ w, f a ≫ ((f.repr (B.t w) b) • B.p w) =
        (E.scS X (f a ≫ B.p w) * f.repr (B.t w) b) • 𝟙 ρ := by
      intro w
      rw [Linear.comp_smul, mul_comm, ← smul_smul, ← scS_smul_id' (E := E) (X := X)]
    simp_rw [this, ← Finset.sum_smul, ← hexp]
    by_cases hab : a = b
    · subst hab; simp
    · simp [hab]
  sq := B.sq
  total := by
    rw [← B.total]
    congr 1
    simp_rw [Preadditive.sum_comp, Linear.smul_comp]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun w _ => ?_
    simp_rw [← Linear.comp_smul, ← Preadditive.comp_sum]
    congr 1
    exact f.sum_repr (B.t w)

end SphericalRealization.NGBasis

/-- **The near-group recoupling system in compressed Heisenberg form.** The multiplicity index
set is `G × Fin k` (`T ≅ ℂ^G ⊗ E`, `dim E = k`), `G` carries the commutative operation `mul`
(left translations injective) with chosen inverses `ginv`, and the mixed matrix is the scaled
regular shift `U(g)_{(y,s),(x,r)} = λ_g⁻¹ δ_{s,r} δ_{y, x g⁻¹}`. -/
structure NGHeisenbergSystem (G : Type) [Fintype G] [DecidableEq G] (k κ : ℕ) extends
    NGRigidSystem G (G × Fin k) κ where
  mul : G → G → G
  ginv : G → G
  mul_comm : ∀ a b, mul a b = mul b a
  mul_inj : ∀ a, Function.Injective (mul a)
  mul_ginv : ∀ g, mul g (ginv g) = one
  lam : G → ℂ
  U_heis : ∀ g y s x r, U g (y, s) (x, r) = (lam g)⁻¹ * if s = r ∧ y = mul x (ginv g) then 1 else 0

namespace NGHeisenbergSystem

variable {G : Type} [Fintype G] [DecidableEq G] {k κ : ℕ} (S : NGHeisenbergSystem G k κ)

theorem ginv_injective : Function.Injective S.ginv := by
  intro a b hab
  have h1 := S.mul_ginv a
  have h2 := S.mul_ginv b
  rw [← hab, ← h1, S.mul_comm b, S.mul_comm a] at h2
  exact (S.mul_inj _ h2).symm

include S in
/-- `κ = |G| k`. -/
theorem kappa_eq : κ = Fintype.card G * k := by
  rw [← S.card_J, Fintype.card_prod, Fintype.card_fin]

/-- **The compressed group-channel correction** (ROUTE_codex2 eq. (20)): in the Heisenberg basis
`∑_g Q_{g;ij} U(g)_{(y,s),(x,r)} R_{uv;g} = δ_{s,r} λ_{g₀}⁻¹ Q_{g₀;ij} R_{uv;g₀}`, where `g₀` is
the group element with `y = x g₀⁻¹`. It contains the identity `δ_{s,r}` on `E`. -/
theorem correction_compressed (i j u v : G × Fin k) (y x : G) (s r : Fin k) (g₀ : G)
    (hg₀ : y = S.mul x (S.ginv g₀)) :
    ∑ g, S.Qm g i j * S.U g (y, s) (x, r) * S.Rm u v g =
      if s = r then (S.lam g₀)⁻¹ * S.Qm g₀ i j * S.Rm u v g₀ else 0 := by
  simp only [S.U_heis]
  rw [Finset.sum_eq_single g₀]
  · by_cases hsr : s = r
    · subst hsr; simp only [true_and, hg₀, ↓reduceIte, mul_one]; ring
    · simp [hsr]
  · intro g _ hg
    have : ¬ (s = r ∧ y = S.mul x (S.ginv g)) := by
      rintro ⟨-, hy⟩
      rw [hg₀] at hy
      exact hg (S.ginv_injective (S.mul_inj x hy).symm)
    simp [this]
  · simp

/-- **The all-`ρ` pentagon in compressed form**. -/
theorem pentagon_compressed (i j u v : G × Fin k) (y x : G) (s r : Fin k) (g₀ : G)
    (hg₀ : y = S.mul x (S.ginv g₀)) :
    ∑ a, ∑ b, ∑ e, S.Lm a b i j * S.Lm e (y, s) b (x, r) * S.Lm u v a e +
        (if s = r then (S.lam g₀)⁻¹ * S.Qm g₀ i j * S.Rm u v g₀ else 0) =
      ∑ b, S.Lm u b j (x, r) * S.Lm v (y, s) i b := by
  rw [← S.correction_compressed i j u v y x s r g₀ hg₀]
  exact S.pentagon i j (x, r) u v (y, s)

end NGHeisenbergSystem

namespace SphericalRealization

variable {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]
  (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)

local notation "ρ" => E.S X

/-- The inverse of `γ_g` is a multiple of the normalised conjugation by any `g'` with
`g g' = 1`. -/
theorem inv_gam_eq (g g' : {c : ι // c ≠ X}) (hg : E.mu h hpt g g' = uK h) :
    inv (E.gam h hpt g) = (E.trH R.unit (E.gam h hpt g))⁻¹ • E.gamN h hpt g' := by
  have ha := E.trH_unit_gam_ne_zero h hpt g
  apply IsIso.inv_eq_of_hom_inv_id
  set a := E.trH R.unit (E.gam h hpt g) with ha_def
  have h1 : E.gam h hpt g = a • E.gamN h hpt g := by
    rw [gamN, ← ha_def, smul_smul, mul_inv_cancel₀ ha, one_smul]
  rw [h1, Linear.smul_comp, Linear.comp_smul, smul_smul, mul_inv_cancel₀ ha, one_smul,
    E.gamN_comp, hg, E.gamN_unit]

/-- **The mixed matrix in the Heisenberg basis**: `U(g)_{(y,s),(x,r)} = λ_g⁻¹ δ_{s,r} δ_{y,x g'}`
where `g g' = 1`. -/
theorem Uc_heis (B : NGBasis E X J) {k : ℕ}
    (f : Module.Basis ({c : ι // c ≠ X} × Fin k) ℂ (ρ ⟶ ρ ⊗ ρ))
    (hf : ∀ c x r, f (x, r) ≫ E.gamN h hpt c = f (E.mu h hpt x c, r))
    (g g' : {c : ι // c ≠ X}) (hg : E.mu h hpt g g' = uK h) (y x : {c : ι // c ≠ X})
    (s r : Fin k) :
    Uc (B.ofBasis f) h hpt g (y, s) (x, r) = (E.trH R.unit (E.gam h hpt g))⁻¹ *
      if s = r ∧ y = E.mu h hpt x g' then 1 else 0 := by
  rw [Uc_eq, inv_gam_eq h hpt g g' hg, Linear.smul_comp, Linear.comp_smul, map_smul,
    smul_eq_mul]
  congr 1
  change E.scS X (f (x, r) ≫ E.gamN h hpt g' ≫ (B.ofBasis f).p (y, s)) = _
  rw [← Category.assoc, hf]
  change E.scS X ((B.ofBasis f).t _ ≫ (B.ofBasis f).p (y, s)) = _
  rw [(B.ofBasis f).tp]
  by_cases h1 : s = r ∧ y = E.mu h hpt x g'
  · obtain ⟨rfl, rfl⟩ := h1
    simp [scS_one]
  · have h2 : ¬ ((E.mu h hpt x g', r) = (y, s)) := by
      intro e
      apply h1
      simp only [Prod.mk.injEq] at e
      exact ⟨e.2.symm, e.1.symm⟩
    simp only [h2, h1, ↓reduceIte, map_zero]

include h hpt in
/-- **Every spherical realization of a near-group ring with irrational `d` and `κ = N k` yields a
solution of the compressed Heisenberg system** `NGHeisenbergSystem K k κ`. -/
theorem heisenbergSystem_nonempty (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = Fintype.card {c : ι // c ≠ X} * k) :
    Nonempty (NGHeisenbergSystem {c : ι // c ≠ X} k (R.N X X X)) := by
  classical
  obtain ⟨f, hf⟩ := heisenberg_T_basis h hpt hirr k hk
  let B := (E.stdBasis X hpt).ofBasis f
  let S := rigidSystem B h hpt hirr
  have hinv : ∀ g, ∃ g', E.mu h hpt g g' = uK h := exists_mu_inv h hpt
  let ginv : {c : ι // c ≠ X} → {c : ι // c ≠ X} := fun g => (hinv g).choose
  have hcomm : ∀ a b, E.mu h hpt a b = E.mu h hpt b a := fun a b =>
    AbstractIzumi.izumi_comm (E.mu_injective h hpt) (E.chi_mul h hpt)
      (E.chi_ne_zero h hpt) (E.chi_unit h hpt) (E.U_mul h hpt) (E.dim_quadratic_card h hpt) hirr
      (E.character_identity h hpt) a b
  exact ⟨{ S with
    mul := E.mu h hpt
    ginv := ginv
    mul_comm := hcomm
    mul_inj := E.mu_injective h hpt
    mul_ginv := fun g => (hinv g).choose_spec
    lam := fun g => E.trH R.unit (E.gam h hpt g)
    U_heis := fun g y s x r =>
      Uc_heis h hpt (E.stdBasis X hpt) f hf g (ginv g) (hinv g).choose_spec y x s r }⟩

end SphericalRealization

end AutoTQFT
