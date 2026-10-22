import B905L_R60_Split


/-!
# Round 60 (part B): the image rank need not drop on `Λ^{−S_a}` — an explicit obstruction

`simplexAction` is an explicit lifted action of `F₂³` on the `E₈` Gram matrix `E8Data`
(phases in `ℤ/16`).  Its image is the **simplex code** `⟨11110000, 11001100, 10101010⟩` of sign
changes on the orthogonal frame `e₁ ± e₂, …, e₇ ± e₈` of `E₈`: every nonzero image element is a
product of four commuting frame reflections (`trace S_a = 0`, `S_a ≠ ±1`), and any two distinct
nonzero codewords share two frame coordinates.

* `simplexAction_typeZero`: every nonzero element has type zero, for every fixed-lattice data `F`.
* `simplex_minus_no_drop`: for **every** nonzero `a`, the restriction of the image group to
  `Λ^{−S_a}` is injective: `|image on Λ^{−S_a}| = |image on Λ| = 8`, i.e. `e₋ = e = 3`.
* `simplex_minus_det`: for every nonzero `a`, `Λ^{−S_a}` has rank `4` and determinant `4`
  (it is a `D₄`), so the glue group `Λ / (Λ^{S_a} ⊕ Λ^{−S_a})` has order `2²`.

So the induction step "the pieces have image rank `≤ e − 1`" fails on the `−S_a` side for every
choice of `a`; only the image **modulo `±1`** drops (`R60.card_projM_mul_two_le`), and the
restricted group on `Λ^{−S_a}` then contains `−1`.
-/

open Matrix

namespace B905.LatticeL
namespace R60

open K11 R13 R33 R58

/-! ### A generic spanning criterion -/

/-- If `2 (Pᵀ-projector − 1) = (cvᵀ P − 1)(1 − S)`, then every `S`-fixed vector `x` is
`cvᵀ (P x)`, an integral combination of the rows of `cv`. -/
theorem span_of_leftInv {c d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (cv P : Matrix (Fin d) (Fin c) ℤ)
    (h : (2 : ℤ) • (cvᵀ * P - 1) = (cvᵀ * P - 1) * (1 - S)) :
    ∀ x, S *ᵥ x = x → ∃ y : Fin d → ℤ, x = ∑ j, y j • cv j := by
  intro x hx
  refine ⟨P *ᵥ x, ?_⟩
  have hx' : (1 - S) *ᵥ x = 0 := by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx, sub_self]
  have h1 : ((2 : ℤ) • (cvᵀ * P - 1)) *ᵥ x = 0 := by
    rw [h, ← Matrix.mulVec_mulVec, hx', Matrix.mulVec_zero]
  rw [Matrix.smul_mulVec] at h1
  have h2 : (cvᵀ * P - 1) *ᵥ x = 0 := by
    funext i
    have := congrFun h1 i
    simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at this ⊢
    omega
  rw [Matrix.sub_mulVec, Matrix.one_mulVec, sub_eq_zero, ← Matrix.mulVec_mulVec] at h2
  conv_lhs => rw [← h2]
  funext i
  simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply, Finset.sum_apply, Pi.smul_apply,
    smul_eq_mul]
  exact Finset.sum_congr rfl (fun j _ => by ring)

/-! ### The data -/

def S_000 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def t_000 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![0, 0, 0, 0, 0, 0, 0, 0]

def S_001 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, -2;
     2, -1, 0, 0, 0, 0, 0, -2;
     2, 0, 1, -1, 0, 0, 0, -3;
     4, 0, 0, -1, 0, 0, 0, -4;
     3, 0, 0, -1, 1, -1, 0, -3;
     2, 0, 0, 0, 0, -1, 0, -2;
     1, 0, 0, 0, 0, -1, 1, -2;
     0, 0, 0, 0, 0, 0, 0, -1]

def t_001 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![0, 0, 0, 8, 0, 0, 0, 0]

def S_010 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     1, -1, 0, 1, 0, -1, 0, 1;
     2, 0, -1, 1, 0, -1, 0, 1;
     2, 0, 0, 1, 0, -2, 0, 2;
     2, 0, 0, 0, 1, -2, 0, 2;
     2, 0, 0, 0, 0, -1, 0, 2;
     1, 0, 0, 0, 0, 0, -1, 2;
     0, 0, 0, 0, 0, 0, 0, 1]

def t_010 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![0, 0, 0, 8, 0, 0, 0, 8]

def S_011 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, -2;
     1, 1, 0, -1, 0, 1, 0, -3;
     2, 0, -1, 0, 0, 1, 0, -4;
     2, 0, 0, -1, 0, 2, 0, -6;
     1, 0, 0, -1, 1, 1, 0, -5;
     0, 0, 0, 0, 0, 1, 0, -4;
     0, 0, 0, 0, 0, 1, -1, -2;
     0, 0, 0, 0, 0, 0, 0, -1]

def t_011 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![8, 0, 0, 8, 0, 0, 0, 0]

def S_100 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     1, -1, 0, 0, 0, 1, 0, 0;
     2, 0, -1, 0, 0, 1, 0, 0;
     2, 0, 0, -1, 0, 2, 0, 0;
     1, 0, 0, 0, -1, 2, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def t_100 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![0, 0, 0, 0, 0, 0, 0, 8]

def S_101 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, -2;
     1, 1, 0, 0, 0, -1, 0, -2;
     2, 0, -1, 1, 0, -1, 0, -3;
     2, 0, 0, 1, 0, -2, 0, -4;
     2, 0, 0, 1, -1, -1, 0, -3;
     2, 0, 0, 0, 0, -1, 0, -2;
     1, 0, 0, 0, 0, -1, 1, -2;
     0, 0, 0, 0, 0, 0, 0, -1]

def t_101 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![8, 0, 0, 8, 0, 0, 0, 8]

def S_110 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     2, 1, 0, -1, 0, 0, 0, 1;
     2, 0, 1, -1, 0, 0, 0, 1;
     4, 0, 0, -1, 0, 0, 0, 2;
     3, 0, 0, 0, -1, 0, 0, 2;
     2, 0, 0, 0, 0, -1, 0, 2;
     1, 0, 0, 0, 0, 0, -1, 2;
     0, 0, 0, 0, 0, 0, 0, 1]

def t_110 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![8, 0, 0, 8, 0, 0, 0, 0]

def S_111 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, -2;
     0, -1, 0, 1, 0, 0, 0, -3;
     0, 0, 1, 0, 0, 0, 0, -4;
     0, 0, 0, 1, 0, 0, 0, -6;
     0, 0, 0, 1, -1, 1, 0, -5;
     0, 0, 0, 0, 0, 1, 0, -4;
     0, 0, 0, 0, 0, 1, -1, -2;
     0, 0, 0, 0, 0, 0, 0, -1]

def t_111 : Fin 8 → ZMod (2 ^ (3 + 1)) := ![8, 0, 0, 8, 0, 0, 0, 8]

def cv_001 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     1, 1, 0, 2, 0, 1, 0, 0]

def P_001 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     1, 0, 0, 0, 0, 0, 0, 0]

def w_001 : Fin 8 → ℤ := ![2, 2, 3, 4, 3, 2, 1, 0]


def mv_001 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 2, 1, 0, 0, 0;
     0, 0, 0, 0, 1, 2, 1, 0;
     1, 0, 0, -1, -1, -1, 0, 1]

def cv_010 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 1, 1, 2, 0, 0, 0, 0;
     2, -1, 0, -2, 0, 2, 1, 0;
     -2, 1, 0, 2, 0, -1, 0, 1]

def P_010 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 1, -1, 0, 0, 1, 0, 0;
     0, 2, -2, 0, 0, 1, 0, 0]

def w_010 : Fin 8 → ℤ := ![2, 3, 4, 6, 5, 4, 3, 2]


def mv_010 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 1, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 1, 0, 0, 0, 0, 0, 0]

def cv_011 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 2, 0, 2, 1, 0;
     1, 0, 1, 1, 0, 0, 0, 0]

def P_011 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     -1, 0, 1, 0, 0, 0, 0, 0;
     1, 0, 0, 0, 0, 0, 0, 0]

def w_011 : Fin 8 → ℤ := ![2, 2, 3, 4, 3, 2, 1, 0]


def mv_011 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 1, 0, 2, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     1, -1, 0, -2, 0, 2, 0, 1]

def cv_100 : Matrix (Fin 4) (Fin 8) ℤ := !![-2, 0, -1, 0, 1, 2, 0, 0;
     4, 1, 3, 2, 0, -2, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def P_100 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 3, -1, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def w_100 : Fin 8 → ℤ := ![2, 3, 4, 6, 5, 4, 3, 2]


def mv_100 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0]

def cv_101 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 1, 2, 1, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     1, 0, 0, -1, 0, 1, 0, 0]

def P_101 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 1, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     1, 0, 0, 0, 0, 0, 0, 0]

def w_101 : Fin 8 → ℤ := ![2, 2, 3, 4, 3, 2, 1, 0]


def mv_101 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 1, 0, 2, 0, 2, 1, 0;
     1, 0, 0, 0, 0, -1, 0, 1]

def cv_110 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     2, 0, 0, 4, 3, 2, 1, 0;
     -2, 0, 0, -3, -2, -1, 0, 1]

def P_110 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, -2, 3, 0, 0, 0;
     0, 0, 0, -3, 4, 0, 0, 0]

def w_110 : Fin 8 → ℤ := ![2, 3, 4, 6, 5, 4, 3, 2]


def mv_110 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 1, 1, 2, 0, 0, 0, 0]

def cv_111 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 1, 0, 2, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, -1, 0, -2, 0, 2, 1, 0;
     1, 0, 0, 0, 0, 0, 0, 0]

def P_111 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, -1, 0, 0, 1, 0, 0, 0;
     1, 0, 0, 0, 0, 0, 0, 0]

def w_111 : Fin 8 → ℤ := ![2, 2, 3, 4, 3, 2, 1, 0]


def mv_111 : Matrix (Fin 4) (Fin 8) ℤ := !![0, 0, 0, 0, 1, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     1, 0, 2, 3, 0, 2, 0, 1]

/-- The image matrices, indexed by `F₂³`. -/
def S3 (x : Fin 3 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  if x 0 = 0 then
    (if x 1 = 0 then (if x 2 = 0 then S_000 else S_001) else (if x 2 = 0 then S_010 else S_011))
  else
    (if x 1 = 0 then (if x 2 = 0 then S_100 else S_101) else (if x 2 = 0 then S_110 else S_111))

/-- The phases (`t = 4u`, `u ∈ (ℤ/4)⁸`), indexed by `F₂³`. -/
def t3 (x : Fin 3 → ZMod 2) : Fin 8 → ZMod (2 ^ (3 + 1)) :=
  if x 0 = 0 then
    (if x 1 = 0 then (if x 2 = 0 then t_000 else t_001) else (if x 2 = 0 then t_010 else t_011))
  else
    (if x 1 = 0 then (if x 2 = 0 then t_100 else t_101) else (if x 2 = 0 then t_110 else t_111))

lemma S3_isometry : ∀ a, (S3 a)ᵀ * E8Data.G * S3 a = E8Data.G := by decide +kernel

lemma S3_add : ∀ a b, S3 (a + b) = S3 a * S3 b := by decide +kernel

lemma t3_cocycle : ∀ a b i, t3 (a + b) i =
    t3 b i + ∑ j, t3 a j * ((S3 b j i : ℤ) : ZMod (2 ^ (3 + 1))) +
      (2 ^ 3 : ZMod (2 ^ (3 + 1))) * (((Fbit E8Data.G (S3 a) (fun k => S3 b k i)).val : ℕ) :
        ZMod (2 ^ (3 + 1))) := by decide +kernel

lemma S3_injective : ∀ a b, S3 a = S3 b → a = b := by decide +kernel

/-- **The simplex-code action**: a lifted action of `F₂³` on `E₈` whose image is the simplex code
of frame sign changes. -/
def simplexAction : LiftedAction E8Data.G 3 where
  S := S3
  t := t3
  S_zero := by decide +kernel
  t_zero := by decide +kernel
  isometry := S3_isometry
  S_add := S3_add
  cocycle := t3_cocycle
  faithful := fun a h _ => S3_injective a 0 (h.trans (by decide +kernel))

/-! ### Type zero -/

/-- Type zero of a non-toral element of `simplexAction` from checked data: a fixed shift `w/2` of
norm `½`, a basis `cv` of the fixed lattice with an integral left inverse `P`, and `trace = 0`. -/
theorem simplex_tz_of_data (a : Fin 3 → ZMod 2) (S0 : Matrix (Fin 8) (Fin 8) ℤ)
    (cv P : Matrix (Fin 4) (Fin 8) ℤ) (w : Fin 8 → ℤ) (hS : S3 a = S0) (hfix : S0 *ᵥ w = w)
    (hcvfix : ∀ j, S0 *ᵥ cv j = cv j)
    (hcong : ∀ j, (2 * 2 : ℤ) ∣ 2 * (w ⬝ᵥ (E8Data.G *ᵥ cv j)) -
      2 * bitOf (phase simplexAction a (cv j)))
    (hP : (2 : ℤ) • (cvᵀ * P - 1) = (cvᵀ * P - 1) * (1 - S0)) (htr : S0.trace = 0)
    (hw : w ⬝ᵥ (E8Data.G *ᵥ w) = 2) (F : FixedData simplexAction) : TypeZero F a := by
  have hS' : simplexAction.S a = S0 := hS
  refine typeZero_of_spanning_shift E8Data simplexAction F a w 2 (by norm_num)
    (by rw [hS']; exact hfix) cv (fun j => ⟨by rw [hS']; exact hcvfix j, hcong j⟩)
    (fun x hx => span_of_leftInv S0 cv P hP x (by rw [← hS']; exact hx)) ?_
  intro e he
  rw [hS', htr] at he
  have he4 : e = 4 := by push_cast at he; omega
  subst he4
  rw [hw]; norm_num

lemma nonzero_cases3 (a : Fin 3 → ZMod 2) (ha : a ≠ 0) :
    a = ![0, 0, 1] ∨ a = ![0, 1, 0] ∨ a = ![0, 1, 1] ∨ a = ![1, 0, 0] ∨ a = ![1, 0, 1] ∨
      a = ![1, 1, 0] ∨ a = ![1, 1, 1] := by
  revert a; decide

theorem simplex_tz_001 (F : FixedData simplexAction) : TypeZero F ![0, 0, 1] :=
  simplex_tz_of_data ![0, 0, 1] S_001 cv_001 P_001 w_001 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

theorem simplex_tz_010 (F : FixedData simplexAction) : TypeZero F ![0, 1, 0] :=
  simplex_tz_of_data ![0, 1, 0] S_010 cv_010 P_010 w_010 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

theorem simplex_tz_011 (F : FixedData simplexAction) : TypeZero F ![0, 1, 1] :=
  simplex_tz_of_data ![0, 1, 1] S_011 cv_011 P_011 w_011 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

theorem simplex_tz_100 (F : FixedData simplexAction) : TypeZero F ![1, 0, 0] :=
  simplex_tz_of_data ![1, 0, 0] S_100 cv_100 P_100 w_100 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

theorem simplex_tz_101 (F : FixedData simplexAction) : TypeZero F ![1, 0, 1] :=
  simplex_tz_of_data ![1, 0, 1] S_101 cv_101 P_101 w_101 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

theorem simplex_tz_110 (F : FixedData simplexAction) : TypeZero F ![1, 1, 0] :=
  simplex_tz_of_data ![1, 1, 0] S_110 cv_110 P_110 w_110 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

theorem simplex_tz_111 (F : FixedData simplexAction) : TypeZero F ![1, 1, 1] :=
  simplex_tz_of_data ![1, 1, 1] S_111 cv_111 P_111 w_111 (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel))
    (by first | decide +kernel | (intro j; fin_cases j <;> decide +kernel)) F

/-- Every nonzero element of `simplexAction` has type zero, for every fixed-lattice data. -/
theorem simplexAction_typeZero (F : FixedData simplexAction) (a : Fin 3 → ZMod 2) (ha : a ≠ 0) :
    TypeZero F a := by
  rcases nonzero_cases3 a ha with rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact simplex_tz_001 F
  · exact simplex_tz_010 F
  · exact simplex_tz_011 F
  · exact simplex_tz_100 F
  · exact simplex_tz_101 F
  · exact simplex_tz_110 F
  · exact simplex_tz_111 F

/-! ### No drop of the image rank on `Λ^{−S_a}` -/

/-- A basis of `Λ^{−S_a}` for each `a` (rows). -/
def mvAll (a : Fin 3 → ZMod 2) : Matrix (Fin 4) (Fin 8) ℤ :=
  if a 0 = 0 then
    (if a 1 = 0 then (if a 2 = 0 then 0 else mv_001) else (if a 2 = 0 then mv_010 else mv_011))
  else
    (if a 1 = 0 then (if a 2 = 0 then mv_100 else mv_101) else (if a 2 = 0 then mv_110 else mv_111))

lemma mvAll_minus : ∀ a j, S3 a *ᵥ mvAll a j = -mvAll a j := by decide +kernel

lemma mvAll_separates : ∀ a b b' : Fin 3 → ZMod 2, a ≠ 0 → b ≠ b' →
    ∃ j, S3 b *ᵥ mvAll a j ≠ S3 b' *ᵥ mvAll a j := by decide +kernel

lemma S3_trace : ∀ a : Fin 3 → ZMod 2, a ≠ 0 → (S3 a).trace = 0 := by decide +kernel

theorem simplex_card_imgS : (imgS simplexAction).card = 8 := by
  classical
  show (Finset.univ.image S3).card = 8
  rw [Finset.card_image_of_injective _ (fun a b h => S3_injective a b h)]
  simp

/-- **The image rank does not drop on `Λ^{−S_a}`, for any `a`.** For every nonzero `a`, the
restriction of the image group of `simplexAction` to `Λ^{−S_a}` is injective, so
`|image on Λ^{−S_a}| = |image on Λ| = 2³`; also `S_a ≠ ±1`. -/
theorem simplex_minus_no_drop (a : Fin 3 → ZMod 2) (ha : a ≠ 0) :
    (imgM simplexAction a).card = (imgS simplexAction).card ∧ (imgS simplexAction).card = 8 ∧
      simplexAction.S a ≠ 1 ∧ simplexAction.S a ≠ -1 := by
  classical
  have hinj : Function.Injective (resM simplexAction a) := by
    intro b b' h
    by_contra hne
    obtain ⟨j, hj⟩ := mvAll_separates a b b' ha hne
    have hmem : mvAll a j ∈ minusLat simplexAction a := mvAll_minus a j
    exact hj (congrFun h ⟨_, hmem⟩)
  refine ⟨?_, simplex_card_imgS, ?_, ?_⟩
  · rw [simplex_card_imgS, imgM, Finset.card_image_of_injective _ hinj]
    simp
  · intro h
    have := S3_trace a ha
    rw [show S3 a = 1 from h] at this
    simp at this
  · intro h
    have := S3_trace a ha
    rw [show S3 a = -1 from h] at this
    simp at this

/-- `Λ^{−S_a}` is a `D₄`: its Gram matrix in the basis `mvAll a` (rank `4`) has determinant `4`,
so its discriminant group, and hence the glue group of the split, has order `2²`. -/
theorem simplex_minus_det : ∀ a : Fin 3 → ZMod 2, a ≠ 0 →
    (mvAll a * E8Data.G * (mvAll a)ᵀ).det = 4 := by
  intro a ha
  rw [← detLaplace_eq]
  revert a
  decide +kernel

/-! ### The counting form of the induction step loses `8s + 8κ` -/

/-- **What rank counting gives.** If the restricted groups on `Λ⁺` (rank `n₊`) and `Λ⁻` (rank `n₋`)
satisfy the relative bounds `8 r_± ≤ 5 n_± + 4 s` (`|D_±| = 2^s`, the glue order), and the
whole group has rank `r ≤ r₊ + r₋ + κ` where `κ ≤ s` is the rank of the part acting trivially on
`Λ⁺ ⊕ Λ⁻` (characters of the glue), then only `8 r ≤ 5 (n₊ + n₋) + 8 s + 8 κ ≤ 5c + 16 s`
follows. -/
theorem counting_step_bound (r rp rm np nm s κ : ℕ) (hp : 8 * rp ≤ 5 * np + 4 * s)
    (hm : 8 * rm ≤ 5 * nm + 4 * s) (hr : r ≤ rp + rm + κ) (hκ : κ ≤ s) :
    8 * r ≤ 5 * (np + nm) + 8 * s + 8 * κ ∧ 8 * r ≤ 5 * (np + nm) + 16 * s := by
  constructor <;> omega

/-- **The counting step cannot conclude L**, already with the numbers of the `D₄ ⊕ D₄ ⊂ E₈` split
of `simplexAction` (`n₊ = n₋ = 4`, glue `2²`, restricted ranks `r₊ = r₋ = 3`, which is what
`simplex_minus_no_drop` gives on `Λ⁻`): every hypothesis of `counting_step_bound` holds with
`κ = 2`, `r = 8`, yet `8 r = 64 > 40 = 5c`.  The actual rank is `3`; the overlap of the two
restricted groups (anomaly cancellation) is invisible to counting. -/
theorem counting_step_insufficient :
    ∃ r rp rm κ : ℕ, 8 * rp ≤ 5 * 4 + 4 * 2 ∧ 8 * rm ≤ 5 * 4 + 4 * 2 ∧ r ≤ rp + rm + κ ∧ κ ≤ 2 ∧
      rp = 3 ∧ rm = 3 ∧ 5 * 8 < 8 * r :=
  ⟨8, 3, 3, 2, by norm_num, by norm_num, by norm_num, by norm_num, rfl, rfl, by norm_num⟩

end R60
end B905.LatticeL
