import B905L_R60_Obstruction
import B905L_R55


/-!
# Round 61, route B: a relative inequality for pieces whose group contains `−1`

**Relative inequality with a correction** (`RelIneq`): `8 ν ≤ 5 n + 4 log₂|D| + κ` (all integers).

**Two gluing laws** (both proved):

* `glue_counting_kappa` (rank counting): if the restricted groups on `Λ⁺ = Λ^{S_a}` and
  `Λ⁻ = Λ^{−S_a}` satisfy `RelIneq` with ranks `r_±`, `log₂|D_±| = s` (the glue rank) and
  corrections `κ_±`, and `r ≤ r₊ + r₋ + g` (`g` = rank of the part acting trivially on both
  pieces), then `8 r ≤ 5 c + 8 s + 8 g + κ₊ + κ₋`.
* `glue_Lrel_kappa` (isotropic gluing, the `glue_Lrel` argument of Round 55 with corrections):
  if the pieces have abelian anomaly modules `(X_i, b_i)` with
  `(|X_i| |rad b_i|)⁴ ≤ 2^(5 n_i + κ_i) |D_i|⁴` and the glued sectors are isotropic, then
  `2^{8r} ≤ 2^{5c + κ₁ + κ₂}`: the discriminant penalties cancel exactly against the glue and the
  corrections simply add.

**The `simplexAction` pieces** (all `decide +kernel`). For every nonzero `a`:

* `Λ⁺` has the basis `cvAll a` (`simplex_plus_fixed`, `simplex_plus_span`) and Gram determinant `4`
  (`simplex_plus_det`); `Λ⁻` has Gram determinant `4` (Round 60). Both pieces are `D₄`s.
* the eight vectors `cvAll a`, `mvAll a` span a sublattice of index `4` (`simplex_stack_det`);
* the group acts **faithfully** on `Λ⁺` as a lifted group, i.e. on matrices *and* phases
  (`simplex_plus_faithful`, so `r₊ = 3`), with image rank `2` on `Λ⁺` (`simplex_plus_image_eq`, `simplex_plus_image_sep`) and
  without `−1` (`simplex_plus_no_neg_one`); on `Λ⁻` it acts faithfully with image rank `3` and
  contains `−1` (Round 60), so `r₋ = 3` and `g = 0`.

**Verdict on the example** (`simplex_counting_overshoot`): `RelIneq 3 4 2 κ ⟺ κ ≥ −4` on each `D₄`
piece, so with counting the best possible glued bound is `8 r ≤ 48`, exceeding `5c = 40` by
exactly `8`; with no correction on the `−1`-free piece it is `52` (excess `12`), and with `κ = 0`
on both pieces `56` (excess `16 = 8 s`). The true rank is `3`. With isotropic gluing the excess is
exactly `κ₊ + κ₋` (`glue_Lrel_kappa`), so route B needs `κ ≤ 0` for `−1`-pieces in the
abelian-module form — which requires a bicharacter on the anomaly module of the `−1`-piece; for
such pieces the anomaly is cubic (Round 55 §4) and no such module is available.
-/

open Matrix

namespace B905.LatticeL
namespace R61

open K11 R60 R55

/-! ### The relative inequality and the two gluing laws -/

/-- The relative inequality `8 ν ≤ 5 n + 4 d + κ` (`d = log₂ |D|`, `κ` an explicit correction). -/
def RelIneq (ν n d κ : ℤ) : Prop := 8 * ν ≤ 5 * n + 4 * d + κ

/-- **Gluing by rank counting, with corrections.** -/
theorem glue_counting_kappa (r rp rm np nm s g κp κm : ℤ) (hp : RelIneq rp np s κp)
    (hm : RelIneq rm nm s κm) (hr : r ≤ rp + rm + g) :
    8 * r ≤ 5 * (np + nm) + 8 * s + 8 * g + κp + κm := by
  unfold RelIneq at hp hm
  linarith

section Isotropic

variable {X₁ X₂ : Type*} [AddCommGroup X₁] [Fintype X₁] [AddCommGroup X₂] [Fintype X₂]

/-- **Isotropic gluing with corrections** (Round 55's `glue_Lrel`, with penalties `κ_i`): the
discriminant penalties cancel against the glue (`g² = |D₁| |D₂|`) and the corrections add. -/
theorem glue_Lrel_kappa {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁)
    (h₂ : IsBichar b₂) (n₁ n₂ D₁ D₂ κ₁ κ₂ : ℕ)
    (hL₁ : (Fintype.card X₁ * (radF b₁).card) ^ 4 ≤ 2 ^ (5 * n₁ + κ₁) * D₁ ^ 4)
    (hL₂ : (Fintype.card X₂ * (radF b₂).card) ^ 4 ≤ 2 ^ (5 * n₂ + κ₂) * D₂ ^ 4)
    (S : AddSubgroup (X₁ × X₂)) (hS : ∀ x ∈ S, ∀ y ∈ S, prodB b₁ b₂ x y = 1)
    (N g : ℕ) (hSN : N * g ≤ (subF S).card) (hg : g ^ 2 = D₁ * D₂) (hg0 : 0 < g) :
    N ^ 8 ≤ 2 ^ (5 * (n₁ + n₂) + κ₁ + κ₂) := by
  have h3 := (Nat.pow_le_pow_left hSN 2).trans (sq_card_le_prod h₁ h₂ S hS)
  set P₁ := Fintype.card X₁ * (radF b₁).card
  set P₂ := Fintype.card X₂ * (radF b₂).card
  have h4 : N ^ 8 * g ^ 8 ≤ 2 ^ (5 * (n₁ + n₂) + κ₁ + κ₂) * g ^ 8 := by
    calc N ^ 8 * g ^ 8 = ((N * g) ^ 2) ^ 4 := by ring
      _ ≤ (P₁ * P₂) ^ 4 := Nat.pow_le_pow_left h3 4
      _ = P₁ ^ 4 * P₂ ^ 4 := by ring
      _ ≤ (2 ^ (5 * n₁ + κ₁) * D₁ ^ 4) * (2 ^ (5 * n₂ + κ₂) * D₂ ^ 4) := Nat.mul_le_mul hL₁ hL₂
      _ = 2 ^ (5 * (n₁ + n₂) + κ₁ + κ₂) * (D₁ * D₂) ^ 4 := by ring
      _ = 2 ^ (5 * (n₁ + n₂) + κ₁ + κ₂) * g ^ 8 := by rw [← hg]; ring
  exact Nat.le_of_mul_le_mul_right h4 (pow_pos hg0 8)

/-- In exponent form: `8 r ≤ 5 c + κ₁ + κ₂` for `N = 2^r`. -/
theorem glue_Lrel_kappa_rank {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁)
    (h₂ : IsBichar b₂) (n₁ n₂ D₁ D₂ κ₁ κ₂ r : ℕ)
    (hL₁ : (Fintype.card X₁ * (radF b₁).card) ^ 4 ≤ 2 ^ (5 * n₁ + κ₁) * D₁ ^ 4)
    (hL₂ : (Fintype.card X₂ * (radF b₂).card) ^ 4 ≤ 2 ^ (5 * n₂ + κ₂) * D₂ ^ 4)
    (S : AddSubgroup (X₁ × X₂)) (hS : ∀ x ∈ S, ∀ y ∈ S, prodB b₁ b₂ x y = 1)
    (g : ℕ) (hSN : 2 ^ r * g ≤ (subF S).card) (hg : g ^ 2 = D₁ * D₂) (hg0 : 0 < g) :
    8 * r ≤ 5 * (n₁ + n₂) + κ₁ + κ₂ := by
  have h := glue_Lrel_kappa h₁ h₂ n₁ n₂ D₁ D₂ κ₁ κ₂ hL₁ hL₂ S hS (2 ^ r) g hSN hg hg0
  rw [← pow_mul, mul_comm] at h
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 h

end Isotropic

/-! ### The pieces of `simplexAction` -/

/-- A basis of `Λ^{S_a}` for each nonzero `a` (rows; the fixed bases of Round 60). -/
def cvAll (a : Fin 3 → ZMod 2) : Matrix (Fin 4) (Fin 8) ℤ :=
  if a 0 = 0 then
    (if a 1 = 0 then (if a 2 = 0 then 0 else cv_001) else (if a 2 = 0 then cv_010 else cv_011))
  else
    (if a 1 = 0 then (if a 2 = 0 then cv_100 else cv_101) else (if a 2 = 0 then cv_110 else cv_111))

/-- The integral left inverses of the fixed bases. -/
def PAll (a : Fin 3 → ZMod 2) : Matrix (Fin 4) (Fin 8) ℤ :=
  if a 0 = 0 then
    (if a 1 = 0 then (if a 2 = 0 then 0 else P_001) else (if a 2 = 0 then P_010 else P_011))
  else
    (if a 1 = 0 then (if a 2 = 0 then P_100 else P_101) else (if a 2 = 0 then P_110 else P_111))

theorem simplex_plus_fixed : ∀ a j, S3 a *ᵥ cvAll a j = cvAll a j := by
  intro a j
  have ha : a = ![a 0, a 1, a 2] := by funext i; fin_cases i <;> rfl
  have h01 : ∀ w : ZMod 2, w = 0 ∨ w = 1 := by decide
  rcases h01 (a 0) with h0 | h0 <;> rcases h01 (a 1) with h1 | h1 <;>
    rcases h01 (a 2) with h2 | h2 <;> rw [ha, h0, h1, h2] <;> funext k <;> fin_cases j <;>
    fin_cases k <;> decide +kernel

theorem simplex_plus_leftInv : ∀ a : Fin 3 → ZMod 2, a ≠ 0 →
    (2 : ℤ) • ((cvAll a)ᵀ * PAll a - 1) = ((cvAll a)ᵀ * PAll a - 1) * (1 - S3 a) := by
  decide +kernel

/-- `cvAll a` spans `Λ^{S_a}`. -/
theorem simplex_plus_span (a : Fin 3 → ZMod 2) (ha : a ≠ 0) :
    ∀ x, S3 a *ᵥ x = x → ∃ y : Fin 4 → ℤ, x = ∑ j, y j • cvAll a j :=
  span_of_leftInv (S3 a) (cvAll a) (PAll a) (simplex_plus_leftInv a ha)

/-- `Λ^{S_a}` is a `D₄`: Gram determinant `4`. -/
theorem simplex_plus_det : ∀ a : Fin 3 → ZMod 2, a ≠ 0 →
    (cvAll a * E8Data.G * (cvAll a)ᵀ).det = 4 := by
  intro a ha
  rw [← detLaplace_eq]
  revert a
  decide +kernel

/-- The eight vectors `cvAll a`, `mvAll a` stacked. -/
def stackAll (a : Fin 3 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  Matrix.of fun i j =>
    if h : i.val < 4 then cvAll a ⟨i.val, h⟩ j else mvAll a ⟨i.val - 4, by omega⟩ j

/-- The sublattice `⟨cvAll a, mvAll a⟩ ⊆ Λ⁺ ⊕ Λ⁻` has index `4` in `E₈` (`|det| = 4`). -/
theorem simplex_stack_det : ∀ a : Fin 3 → ZMod 2, a ≠ 0 → (stackAll a).det ^ 2 = 16 := by
  intro a ha
  rw [← detLaplace_eq]
  revert a
  decide +kernel

/-- **The lifted group acts faithfully on `Λ^{S_a}`**: two elements that agree on the basis
`cvAll a`, both as isometries and in their phases, are equal. So the restricted rank is
`r₊ = 3`. -/
theorem simplex_plus_faithful : ∀ a b b' : Fin 3 → ZMod 2, a ≠ 0 →
    (∀ j, S3 b *ᵥ cvAll a j = S3 b' *ᵥ cvAll a j ∧
      phase simplexAction b (cvAll a j) = phase simplexAction b' (cvAll a j)) → b = b' := by
  decide +kernel

/-- **Image rank `2` on `Λ^{S_a}`**: `S_b` and `S_{b+a}` agree on `Λ^{S_a}`, and any `b'` outside
`{b, b + a}` is separated on the basis. -/
theorem simplex_plus_image_eq : ∀ a b : Fin 3 → ZMod 2,
    ∀ j, S3 (b + a) *ᵥ cvAll a j = S3 b *ᵥ cvAll a j := by
  decide +kernel

theorem simplex_plus_image_sep : ∀ a b b' : Fin 3 → ZMod 2, a ≠ 0 →
    b' = b ∨ b' = b + a ∨ ∃ j, S3 b *ᵥ cvAll a j ≠ S3 b' *ᵥ cvAll a j := by
  decide +kernel

/-- **No `−1` on `Λ^{S_a}`.** -/
theorem simplex_plus_no_neg_one : ∀ a b : Fin 3 → ZMod 2, a ≠ 0 →
    ∃ j, S3 b *ᵥ cvAll a j ≠ -cvAll a j := by
  decide +kernel

/-- On `Λ^{−S_a}` the group acts faithfully (already on isometries), and `S_a` acts as `−1`. -/
theorem simplex_minus_faithful (a : Fin 3 → ZMod 2) (ha : a ≠ 0) (b b' : Fin 3 → ZMod 2)
    (h : ∀ j, S3 b *ᵥ mvAll a j = S3 b' *ᵥ mvAll a j) : b = b' := by
  by_contra hne
  obtain ⟨j, hj⟩ := mvAll_separates a b b' ha hne
  exact hj (h j)

/-! ### The relative inequality on the pieces and the overshoot of counting -/

/-- On each `D₄` piece (`n = 4`, `|D| = 4`, restricted rank `3`) the relative inequality holds iff
`κ ≥ −4`. On `E₈` (`n = 8`, `D = 0`) with the whole rank-`3` group it holds iff `κ ≥ −16`. -/
theorem simplex_piece_relIneq (κ : ℤ) :
    (RelIneq 3 4 2 κ ↔ -4 ≤ κ) ∧ (RelIneq 3 8 0 κ ↔ -16 ≤ κ) := by
  unfold RelIneq; constructor <;> constructor <;> intro h <;> linarith

/-- **The overshoot of counting on `simplexAction`.** With the verified data (`n± = 4`,
`log₂|D±| = s = 2`, `r± = 3`, `g = 0`, `c = 8`), any corrections `κ±` making the relative
inequality true on both pieces give a glued counting bound `5c + 8s + 8g + κ₊ + κ₋ ≥ 48 > 40`;
the value `48` is attained (`κ± = −4`); with `κ₊ = 0` it is `≥ 52`; with `κ± = 0` it is `56`.
The actual rank is `3`. -/
theorem simplex_counting_overshoot :
    (∀ κp κm : ℤ, RelIneq 3 4 2 κp → RelIneq 3 4 2 κm →
      48 ≤ 5 * (4 + 4) + 8 * 2 + 8 * 0 + κp + κm) ∧
    (RelIneq 3 4 2 (-4) ∧ 5 * (4 + 4) + 8 * 2 + 8 * 0 + (-4) + (-4) = (48 : ℤ)) ∧
    (∀ κm : ℤ, RelIneq 3 4 2 κm → 52 ≤ 5 * (4 + 4) + 8 * 2 + 8 * 0 + 0 + κm) ∧
    (5 * (4 + 4) + 8 * 2 + 8 * 0 + 0 + 0 = (56 : ℤ)) ∧ (5 * 8 : ℤ) < 48 ∧
    (3 : ℤ) ≤ 3 + 3 + 0 := by
  unfold RelIneq
  refine ⟨fun κp κm hp hm => by linarith, ⟨by norm_num, by norm_num⟩,
    fun κm hm => by linarith, by norm_num, by norm_num, by norm_num⟩

end R61
end B905.LatticeL
