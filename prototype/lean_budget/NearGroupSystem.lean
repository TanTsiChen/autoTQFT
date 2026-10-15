import NearGroupPentagon

/-!
# The near-group recoupling system as a self-contained algebraic statement

`NGRecouplingSystem G J κ` collects, as plain complex-number data, the equations proved in
`NearGroupPentagon` for every spherical realization of a near-group ring
`ρ ⊗ ρ = ⊕_{g ∈ K} g ⊕ κ ρ` with irrational `d = dim ρ` (the budget setting):

* the block `F = F^{ρρρ}_ρ = (P Q; R L)` and its full inverse `F⁻¹ = (P' Q'; R' L')`, with all
  eight block identities of `F⁻¹ F = 1` and `F F⁻¹ = 1`;
* the mixed matrix `U(g) = F^{ρgρ}_ρ`, with `U(1)` scalar and `tr U(g) = 0` for `g ≠ 1`;
* the all-`ρ` pentagon (ROUTE_codex2 eq. (19)) with its group-channel correction (20).

**Theorem** (`SphericalRealization.recouplingSystem`). Every spherical realization of a
near-group ring with irrational `d`, together with any choice of fusion bases, yields an
`NGRecouplingSystem K J κ` with `|J| = κ`.

Thus any proof that `NGRecouplingSystem G J κ` is empty in a range of `(|G|, κ)` excludes the
corresponding near-group realizations. (These are necessary conditions only: the system omits
the remaining mixed pentagons, so its non-emptiness does not by itself produce a category.)
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory Finset

/-- The algebraic recoupling system of a near-group category (necessary conditions). -/
structure NGRecouplingSystem (G J : Type) [Fintype G] [DecidableEq G] [Fintype J]
    [DecidableEq J] (κ : ℕ) where
  /-- The unit of the group. -/
  one : G
  /-- The `ρ`-`ρ` block of `F`. -/
  Lm : J → J → J → J → ℂ
  /-- The `(group-right, ρ-left)` block of `F`. -/
  Qm : G → J → J → ℂ
  /-- The `(ρ-right, group-left)` block of `F`. -/
  Rm : J → J → G → ℂ
  /-- The group-group block of `F`. -/
  Pm : G → G → ℂ
  /-- The blocks of `F⁻¹`. -/
  Li : J → J → J → J → ℂ
  Qi : G → J → J → ℂ
  Ri : J → J → G → ℂ
  Pi : G → G → ℂ
  /-- The mixed matrices `U(g) = F^{ρgρ}_ρ`. -/
  U : G → J → J → ℂ
  /-- `U(1) = c⁻¹ · I`. -/
  c : ℂ
  card_J : Fintype.card J = κ
  U_one : ∀ w l, U one w l = c⁻¹ * if l = w then 1 else 0
  trace_U : ∀ g, g ≠ one → ∑ w, U g w w = 0
  inv_mul_LL : ∀ i j i' j', ∑ g, Qm g i j * Ri i' j' g + ∑ a, ∑ b, Lm a b i j * Li i' j' a b =
    if i = i' ∧ j = j' then 1 else 0
  inv_mul_GL : ∀ i j k, ∑ g, Qm g i j * Pi k g + ∑ a, ∑ b, Lm a b i j * Qi k a b = 0
  inv_mul_LG : ∀ g' i j, ∑ g, Pm g g' * Ri i j g + ∑ a, ∑ b, Rm a b g' * Li i j a b = 0
  inv_mul_GG : ∀ g' k, ∑ g, Pm g g' * Pi k g + ∑ a, ∑ b, Rm a b g' * Qi k a b =
    if k = g' then 1 else 0
  mul_inv_LL : ∀ a b a' b', ∑ g, Qi g a b * Rm a' b' g + ∑ i, ∑ j, Li i j a b * Lm a' b' i j =
    if a = a' ∧ b = b' then 1 else 0
  mul_inv_GL : ∀ a b k, ∑ g, Qi g a b * Pm k g + ∑ i, ∑ j, Li i j a b * Qm k i j = 0
  mul_inv_LG : ∀ g' a b, ∑ g, Pi g g' * Rm a b g + ∑ i, ∑ j, Ri i j g' * Lm a b i j = 0
  mul_inv_GG : ∀ g' k, ∑ g, Pi g g' * Pm k g + ∑ i, ∑ j, Ri i j g' * Qm k i j =
    if k = g' then 1 else 0
  pentagon : ∀ i j l u v w,
    ∑ a, ∑ b, ∑ e, Lm a b i j * Lm e w b l * Lm u v a e + ∑ g, Qm g i j * U g w l * Rm u v g =
      ∑ b, Lm u b j l * Lm v w i b

namespace NGRecouplingSystem

variable {G J : Type} [Fintype G] [DecidableEq G] [Fintype J] [DecidableEq J] {κ : ℕ}
  (S : NGRecouplingSystem G J κ)

theorem trace_U_one : ∑ w, S.U S.one w w = S.c⁻¹ * κ := by
  simp only [S.U_one, ↓reduceIte, mul_one, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
    S.card_J]
  ring

/-- **Contracted pentagon** (algebraic form): tracing (19) over `w = ℓ` kills every group
channel except the unit,
`∑_ℓ ∑_{αβγ} L_{αβ;ij} L_{γℓ;βℓ} L_{uv;αγ} + (κ/c) Q_{1;ij} R_{uv;1} = ∑_{ℓ,η} L_{uη;jℓ} L_{vℓ;iη}`. -/
theorem pentagon_contracted (i j u v : J) :
    ∑ l, ∑ a, ∑ b, ∑ e, S.Lm a b i j * S.Lm e l b l * S.Lm u v a e +
        S.c⁻¹ * κ * (S.Qm S.one i j * S.Rm u v S.one) =
      ∑ l, ∑ b, S.Lm u b j l * S.Lm v l i b := by
  have hsum := Finset.sum_congr rfl fun l (_ : l ∈ Finset.univ) => S.pentagon i j l u v l
  rw [Finset.sum_add_distrib] at hsum
  rw [← hsum]
  congr 1
  rw [Finset.sum_comm]
  have : ∀ g, ∑ l, S.Qm g i j * S.U g l l * S.Rm u v g =
      S.Qm g i j * S.Rm u v g * ∑ l, S.U g l l := by
    intro g; rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun l _ => by ring
  simp only [this]
  rw [Finset.sum_eq_single S.one (fun g _ hg => by rw [S.trace_U g hg, mul_zero]) (by simp),
    trace_U_one]
  ring

/-- Trace of `F⁻¹ F = 1`: `tr(F⁻¹F) = |G| + κ²`. -/
theorem trace_inv_mul :
    ∑ i, ∑ j, (∑ g, S.Qm g i j * S.Ri i j g + ∑ a, ∑ b, S.Lm a b i j * S.Li i j a b) +
      ∑ k, (∑ g, S.Pm g k * S.Pi k g + ∑ a, ∑ b, S.Rm a b k * S.Qi k a b) =
      (κ : ℂ) ^ 2 + Fintype.card G := by
  simp only [S.inv_mul_LL, S.inv_mul_GG, and_self, ↓reduceIte, Finset.sum_const,
    Finset.card_univ, nsmul_eq_mul, mul_one, S.card_J]
  ring

end NGRecouplingSystem

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  {E : SphericalRealization R} {X : ι} {J : Type} [Fintype J] [DecidableEq J]

/-- **Every spherical realization of a near-group ring with irrational `d` yields a solution
of the recoupling system**, for any choice of fusion bases (which exist: `stdBasis`). -/
def recouplingSystem (B : NGBasis E X J) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    NGRecouplingSystem {c : ι // c ≠ X} J (R.N X X X) where
  one := uK h
  Lm := Lc B
  Qm := Qc B h hpt
  Rm := Rc B h hpt
  Pm := Pc B h hpt
  Li := Lic B
  Qi := Qic B h hpt
  Ri := Ric B h hpt
  Pi := Pic B h hpt
  U := Uc B h hpt
  c := E.trH R.unit (E.gam h hpt (uK h))
  card_J := by exact_mod_cast card_J B
  U_one := Uc_unit B h hpt
  trace_U := trace_Uc_ne_unit B h hpt hirr
  inv_mul_LL := inv_mul_LL B h hpt
  inv_mul_GL := inv_mul_GL B h hpt
  inv_mul_LG := inv_mul_LG B h hpt
  inv_mul_GG := inv_mul_GG B h hpt
  mul_inv_LL := mul_inv_LL B h hpt
  mul_inv_GL := mul_inv_GL B h hpt
  mul_inv_LG := mul_inv_LG B h hpt
  mul_inv_GG := mul_inv_GG B h hpt
  pentagon := all_rho_pentagon B h hpt

/-- Non-emptiness form: a near-group realization with irrational `d` forces
`NGRecouplingSystem K J κ` to be inhabited for some index type `J` of size `κ`. -/
theorem recouplingSystem_nonempty (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    Nonempty (NGRecouplingSystem {c : ι // c ≠ X} (Fin (E.famM (E.S X ⊗ E.S X) X))
      (R.N X X X)) :=
  ⟨recouplingSystem (E.stdBasis X hpt) h hpt hirr⟩

end SphericalRealization

end AutoTQFT
