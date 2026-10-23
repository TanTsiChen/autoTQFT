import B905L_R58_E8Example
import B905L_R65_Lagrangian


/-!
# Round 67 (data): a counterexample to the general same-class pair lemma

An explicit lifted action of `A = F₂⁴` on the `E₈` Gram matrix `E8Data`, all of whose nonzero
elements have type zero, together with the half-projector-stable Lagrangian pre-lattice
`P = A₁⁸` (an orthogonal frame of eight roots `r₀, …, r₇` of `E₈`, `P = preLat Ufr`).

* `k₁ = (1,0,0,0)`, `k₂ = (0,1,0,0)`: toral elements with toral vectors `r₀ + r₁` and `r₀ + r₂`;
* `a = (0,0,1,0)`: a lift of `−1` on `span(r₀, r₁)` (identity on `r₂, …, r₇`);
* `b = (0,0,0,1)`: a lift of `−1` on `span(r₂, r₃)`.

The odd vectors `x = r₀` and `x' = r₂` of `P` (norm `2`) are congruent modulo
`M = {v : G v mod 2 ∈ τ(K)}` (`x + x' ∈ M`), so they lie in the same odd class; `a` negates `x`
and fixes `x'`, `b` fixes `x` and negates `x'`. So the restrictions of `a` and `b` to this class
group are distinct and nonzero, yet `a`, `b`, `a + b` (and every other nonzero element) have type
zero. This refutes the R66 conjecture (`pairLemmaStatement_false` in `B905L_R67_PairCounter`).
This file contains the data and all kernel-checked finite identities.

All data were produced by `scripts/R67/gen_cartan.py` and `scripts/R67/gen_lean.py`; every
identity is checked here by the kernel (`decide +kernel`).
-/

open Matrix

namespace B905.LatticeL
namespace R67

open K11 R13 R33 R39 R58 R63 R64

/-! ### The data -/

def Sa8 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, -1, 0, 1, 0, 0, 0, 0;
     1, 0, -1, 1, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def Sb8 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     1, 1, 0, -1, 0, 1, 0, 0;
     1, 0, 1, -1, 0, 1, 0, 0;
     2, 0, 0, -1, 0, 2, 0, 0;
     1, 0, 0, 0, -1, 2, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def tTab (a : Fin 4 → ZMod 2) : Fin 8 → ZMod (2 ^ (4 + 1)) :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 16, 16, 0, 16, 0, 16, 0]) else (if a 3 = 0 then ![0, 0, 16, 8, 16, 0, 0, 16] else ![0, 16, 0, 8, 0, 0, 16, 16])) else (if a 2 = 0 then (if a 3 = 0 then ![16, 0, 0, 0, 0, 16, 0, 0] else ![16, 16, 16, 0, 16, 16, 16, 0]) else (if a 3 = 0 then ![16, 0, 16, 8, 16, 16, 0, 16] else ![16, 16, 0, 8, 0, 16, 16, 16]))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![16, 0, 0, 0, 0, 0, 0, 0] else ![16, 16, 16, 0, 16, 0, 16, 0]) else (if a 3 = 0 then ![16, 0, 16, 8, 16, 0, 0, 16] else ![16, 16, 0, 8, 0, 0, 16, 16])) else (if a 2 = 0 then (if a 3 = 0 then ![0, 0, 0, 0, 0, 16, 0, 0] else ![0, 16, 16, 0, 16, 16, 16, 0]) else (if a 3 = 0 then ![0, 0, 16, 8, 16, 16, 0, 16] else ![0, 16, 0, 8, 0, 16, 16, 16]))))

def UL00 : List (List ℤ) := [[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def LL00 : List (List ℤ) := [[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL10 : List (List ℤ) := [[2, -2, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0], [0, 2, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]]

def LL10 : List (List ℤ) := [[0, 0, 1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL01 : List (List ℤ) := [[0, 0, 2, -2, 0, 0], [0, 1, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0], [0, 0, 2, -1, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]]

def LL01 : List (List ℤ) := [[0, 0, 1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, -1, 2, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL11 : List (List ℤ) := [[-2, 4, 0, 0], [0, 1, 0, 0], [-1, 3, 0, 0], [0, 2, 0, 0], [1, 0, 0, 0], [2, -2, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]

def LL11 : List (List ℤ) := [[0, 3, -1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def wTab (a : Fin 4 → ZMod 2) : Fin 8 → ℤ :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![48, 69, 93, 136, 112, 88, 60, 30]) else (if a 3 = 0 then ![44, 65, 87, 130, 106, 80, 54, 28] else ![6, 9, 12, 18, 15, 12, 9, 5])) else (if a 2 = 0 then (if a 3 = 0 then ![10, 14, 19, 28, 23, 18, 12, 6] else ![60, 87, 117, 172, 142, 112, 76, 38]) else (if a 3 = 0 then ![56, 83, 111, 166, 136, 104, 70, 36] else ![6, 9, 12, 18, 15, 12, 9, 5]))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![4, 5, 7, 10, 8, 6, 4, 2] else ![48, 69, 93, 136, 112, 88, 60, 30]) else (if a 3 = 0 then ![44, 65, 87, 130, 106, 80, 54, 28] else ![6, 9, 12, 18, 15, 12, 9, 5])) else (if a 2 = 0 then (if a 3 = 0 then ![6, 9, 12, 18, 15, 12, 8, 4] else ![60, 87, 117, 172, 142, 112, 76, 38]) else (if a 3 = 0 then ![56, 83, 111, 166, 136, 104, 70, 36] else ![6, 9, 12, 18, 15, 12, 9, 5]))))

def NTab (a : Fin 4 → ZMod 2) : ℤ :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 2)) else (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 2))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 2)) else (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 2))))

def frameE8 : Fin 8 → Fin 8 → ℤ :=
  ![![0, 1, 0, 0, 0, 0, 0, 0],
    ![0, 0, -1, 0, 0, 0, 0, 0],
    ![0, 1, 1, 2, 1, 0, 0, 0],
    ![0, 0, 0, 0, -1, 0, 0, 0],
    ![0, 1, 1, 2, 2, 2, 1, 0],
    ![0, 0, 0, 0, 0, 0, -1, 0],
    ![2, 3, 4, 6, 5, 4, 3, 2],
    ![-2, -2, -3, -4, -3, -2, -1, 0]]

def stabCoef (a : Fin 4 → ZMod 2) : Fin 8 → Fin 8 → ZMod 2 :=
  (if a 2 = 0 then (if a 3 = 0 then ![![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]] else ![![0, 0, 0, 1, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]]) else (if a 3 = 0 then ![![0, 0, 0, 1, 0, 1, 0, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]] else ![![0, 0, 0, 0, 0, 1, 1, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]]))


/-- `S_a S_b`, precomputed. -/
def Sab8 : Matrix (Fin 8) (Fin 8) ℤ := Sa8 * Sb8

/-- The isometries: `S(a) = S_a^{a₂} S_b^{a₃}`. -/
def S4 (a : Fin 4 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  if a 2 = 0 then (if a 3 = 0 then 1 else Sb8) else (if a 3 = 0 then Sa8 else Sab8)

lemma S4_isometry : ∀ a, (S4 a)ᵀ * E8Data.G * S4 a = E8Data.G := by decide +kernel

lemma S4_add : ∀ a b, S4 (a + b) = S4 a * S4 b := by decide +kernel

lemma tTab_cocycle : ∀ a b i, tTab (a + b) i =
    tTab b i + ∑ j, tTab a j * ((S4 b j i : ℤ) : ZMod (2 ^ (4 + 1))) +
      (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((Fbit E8Data.G (S4 a) (fun k => S4 b k i)).val : ℕ) :
        ZMod (2 ^ (4 + 1))) := by decide +kernel

lemma S4_faithful : ∀ a, S4 a = 1 → tTab a = 0 → a = 0 := by decide +kernel

/-- **The explicit lifted action** of `F₂⁴` on `E₈`. -/
def L4 : LiftedAction E8Data.G 4 where
  S := S4
  t := tTab
  S_zero := by decide
  t_zero := by decide
  isometry := S4_isometry
  S_add := S4_add
  cocycle := tTab_cocycle
  faithful := S4_faithful

/-! ### Fixed lattices -/

/-- Rank of the fixed lattice of `S4 a`. -/
def dd (a : Fin 4 → ZMod 2) : ℕ :=
  if a 2 = 0 then (if a 3 = 0 then 8 else 6) else (if a 3 = 0 then 6 else 4)

def ULf (a : Fin 4 → ZMod 2) : List (List ℤ) :=
  if a 2 = 0 then (if a 3 = 0 then UL00 else UL01) else (if a 3 = 0 then UL10 else UL11)

def LLf (a : Fin 4 → ZMod 2) : List (List ℤ) :=
  if a 2 = 0 then (if a 3 = 0 then LL00 else LL01) else (if a 3 = 0 then LL10 else LL11)

/-- A `ℤ`-basis (columns) of the fixed lattice of `S4 a`. -/
def UU (a : Fin 4 → ZMod 2) : Matrix (Fin 8) (Fin (dd a)) ℤ :=
  Matrix.of fun i j => ((ULf a).getD i []).getD j 0

/-- An integral left inverse of `UU a`. -/
def LLm (a : Fin 4 → ZMod 2) : Matrix (Fin (dd a)) (Fin 8) ℤ :=
  Matrix.of fun j i => ((LLf a).getD j []).getD i 0

/-- The phase bits on the basis vectors. -/
def bb (a : Fin 4 → ZMod 2) (j : Fin (dd a)) : ZMod 2 :=
  if phase L4 a (fun i => UU a i j) = 0 then 0 else 1

lemma UU_fixed : ∀ a, (S4 a - 1) * UU a = 0 := by decide +kernel

lemma LLm_UU : ∀ a, LLm a * UU a = 1 := by decide +kernel

lemma K_ident : ∀ a, (2 : ℤ) • (1 - UU a * LLm a) = (UU a * LLm a - 1) * (S4 a - 1) := by
  decide +kernel

lemma bb_spec : ∀ a j, ∑ i, tTab a i * ((UU a i j : ℤ) : ZMod (2 ^ (4 + 1))) +
    (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((Fbit E8Data.G (S4 a) (fun i => UU a i j)).val : ℕ) :
      ZMod (2 ^ (4 + 1))) =
    (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((bb a j).val : ℕ) : ZMod (2 ^ (4 + 1))) := by
  decide +kernel

/-! ### Shifts -/

lemma NTab_ne : ∀ a, NTab a ≠ 0 := by decide +kernel

lemma wTab_fixed : ∀ a, S4 a *ᵥ wTab a = wTab a := by decide +kernel

lemma wTab_cong : ∀ a (j : Fin (dd a)), (2 * NTab a) ∣ 2 * (wTab a ⬝ᵥ (E8Data.G *ᵥ
    (fun i => UU a i j))) - NTab a * bitOf (phase L4 a (fun i => UU a i j)) := by decide +kernel

lemma S4_trace : ∀ a, (S4 a).trace = 2 * (dd a : ℤ) - 8 := by decide +kernel

lemma wTab_div : ∀ a, a ≠ 0 → 8 * NTab a ^ 2 ∣
    NTab a ^ 2 * (8 - (dd a : ℤ)) + 8 * (wTab a ⬝ᵥ (E8Data.G *ᵥ wTab a)) := by decide +kernel

/-! ### The frame `A₁⁸` -/

lemma frame_pair_even : ∀ i j, (2 : ℤ) ∣ frameE8 i ⬝ᵥ (E8Data.G *ᵥ frameE8 j) := by decide +kernel

lemma frame_eigen : ∀ a i, S4 a *ᵥ frameE8 i = frameE8 i ∨ S4 a *ᵥ frameE8 i = - frameE8 i := by
  decide +kernel

/-- The half-projections of the frame vectors. -/
def pf (a : Fin 4 → ZMod 2) (i : Fin 8) : Fin 8 → ℤ :=
  if S4 a *ᵥ frameE8 i = frameE8 i then frameE8 i else 0

lemma frame_half : ∀ a i, frameE8 i + S4 a *ᵥ frameE8 i = (2 : ℤ) • pf a i := by decide +kernel

/-- `G r_i mod 2`, explicitly. -/
def frRedE : Fin 8 → Fin 8 → ZMod 2 := fun i k => (((E8Data.G *ᵥ frameE8 i) k : ℤ) : ZMod 2)

lemma stab_basis : ∀ a j, (fun k => (((E8Data.G *ᵥ (Pi.single j 1 + S4 a *ᵥ Pi.single j 1)) k :
    ℤ) : ZMod 2)) = ∑ i, stabCoef a j i • frRedE i := by decide +kernel

lemma frRed_indep : ∀ g : Fin 4 → ZMod 2,
    g 0 • frRedE 0 + g 1 • frRedE 1 + g 2 • frRedE 2 + g 3 • frRedE 4 = 0 → g = 0 := by
  decide +kernel

/-- The two odd vectors `x = r₀`, `x' = r₂` and the elements `a`, `b`. -/
lemma frame_norm_two : ∀ i, frameE8 i ⬝ᵥ (E8Data.G *ᵥ frameE8 i) = 2 := by decide +kernel

lemma toral_x_x' : S4 ![0, 1, 0, 0] = 1 ∧ (fun j => ((((tTab ![0, 1, 0, 0] j).val / 2 ^ 4 : ℕ) :
    ℤ) : ZMod 2)) = fun k => (((E8Data.G *ᵥ (frameE8 0 + frameE8 2)) k : ℤ) : ZMod 2) := by
  decide +kernel

lemma signs_ab : S4 ![0, 0, 1, 0] *ᵥ frameE8 0 = - frameE8 0 ∧
    S4 ![0, 0, 1, 0] *ᵥ frameE8 2 = frameE8 2 ∧
    S4 ![0, 0, 0, 1] *ᵥ frameE8 0 = frameE8 0 ∧
    S4 ![0, 0, 0, 1] *ᵥ frameE8 2 = - frameE8 2 := by decide +kernel

end R67
end B905.LatticeL
