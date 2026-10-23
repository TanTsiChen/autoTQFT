import B905L_R58_E8Example
import B905L_R65_Lagrangian


/-!
# Round 72 (data): a type-zero action of `F₂⁴` on `E₈` at deficiency two with **no**
half-projector-stable Lagrangian

`E₈` in doubled standard coordinates (Bourbaki basis, Cartan Gram matrix `E8Data.G`).
Generators of `A = F₂⁴`:
* `k₁ = e₀`, `k₂ = e₁`: toral;
* `a = e₂`: the sign change of the standard coordinates `{x₀, x₁}` (`= s_{ε₀−ε₁} s_{ε₀+ε₁}`);
* `b = e₃`: the sign change of the standard coordinates `{x₁, x₂}`.

The simultaneous eigenspaces of `⟨S_a, S_b⟩` are `ℚε₀`, `ℚε₁`, `ℚε₂`, `ℚ{ε₃,…,ε₇}`; the glue of
`E₈` over the sum of the eigen-sublattices has exponent `4` (`(1/2,…,1/2)` projects to `ε₀/2`).
Every nonzero element has type zero, `|K| = 4`, so `c = 8`, `k = 2`, `δ = 2`, `r = 4`.

Data: `scripts/R72/gen_g1.py` (search: `scripts/R72/g1odd.py`); every identity below is checked by
the kernel (`decide +kernel`), one identity per lemma.
-/

open Matrix

namespace B905.LatticeL
namespace R72G

open K11 R13 R33 R39 R58 R63 R64

def S00 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def S01 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     1, 0, -1, 0, 1, 0, 0, 0;
     1, -1, 0, 0, 1, 0, 0, 0;
     1, 0, 0, -1, 2, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def S10 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, -1, 0, 1, 0, 0, 0, 0;
     1, 0, -1, 1, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def S11 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, 0, 1, -1, 1, 0, 0, 0;
     1, 1, 0, -1, 1, 0, 0, 0;
     1, 0, 0, -1, 2, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

/-- The isometries `S(a) = S_a^{a₂} S_b^{a₃}`. -/
def SG (a : Fin 4 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  (if a 2 = 0 then (if a 3 = 0 then S00 else S01) else (if a 3 = 0 then S10 else S11))

/-- The phases (`ZMod 32`). -/
def tTab (a : Fin 4 → ZMod 2) : Fin 8 → ZMod (2 ^ (4 + 1)) :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 24, 24, 0, 8, 16, 0, 16]) else (if a 3 = 0 then ![0, 0, 16, 8, 0, 0, 16, 0] else ![24, 8, 24, 24, 8, 16, 16, 16])) else (if a 2 = 0 then (if a 3 = 0 then ![16, 0, 0, 0, 0, 0, 0, 0] else ![16, 24, 24, 0, 8, 16, 0, 16]) else (if a 3 = 0 then ![16, 0, 16, 8, 0, 0, 16, 0] else ![8, 8, 24, 24, 8, 16, 16, 16]))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![0, 0, 0, 0, 16, 0, 0, 0] else ![0, 24, 24, 0, 24, 16, 0, 16]) else (if a 3 = 0 then ![0, 0, 16, 8, 16, 0, 16, 0] else ![24, 8, 24, 24, 24, 16, 16, 16])) else (if a 2 = 0 then (if a 3 = 0 then ![16, 0, 0, 0, 16, 0, 0, 0] else ![16, 24, 24, 0, 24, 16, 0, 16]) else (if a 3 = 0 then ![16, 0, 16, 8, 16, 0, 16, 0] else ![8, 8, 24, 24, 24, 16, 16, 16]))))

def UL00 : List (List ℤ) := [[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def LL00 : List (List ℤ) := [[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL01 : List (List ℤ) := [[0, 2, -2, 0, 0, 0], [-1, 2, -1, 0, 0, 0], [1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]]

def LL01 : List (List ℤ) := [[0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, -1, -1, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL10 : List (List ℤ) := [[2, -2, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0], [0, 2, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]]

def LL10 : List (List ℤ) := [[0, 0, 1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL11 : List (List ℤ) := [[0, 2, -2, 0, 0, 0], [1, -1, 1, 0, 0, 0], [1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]]

def LL11 : List (List ℤ) := [[0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 1, -1, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

/-- Rank of the fixed lattice of `SG a`. -/
def dd (a : Fin 4 → ZMod 2) : ℕ :=
  (if a 2 = 0 then (if a 3 = 0 then 8 else 6) else (if a 3 = 0 then 6 else 6))

def ULf (a : Fin 4 → ZMod 2) : List (List ℤ) :=
  (if a 2 = 0 then (if a 3 = 0 then UL00 else UL01) else (if a 3 = 0 then UL10 else UL11))

def LLf (a : Fin 4 → ZMod 2) : List (List ℤ) :=
  (if a 2 = 0 then (if a 3 = 0 then LL00 else LL01) else (if a 3 = 0 then LL10 else LL11))

def wTab (a : Fin 4 → ZMod 2) : Fin 8 → ℤ :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![36, 53, 71, 106, 88, 68, 46, 24]) else (if a 3 = 0 then ![32, 47, 63, 94, 76, 58, 40, 20] else ![60, 89, 119, 178, 148, 114, 78, 40])) else (if a 2 = 0 then (if a 3 = 0 then ![4, 5, 7, 10, 8, 6, 4, 2] else ![36, 53, 71, 106, 88, 68, 46, 24]) else (if a 3 = 0 then ![32, 47, 63, 94, 76, 58, 40, 20] else ![60, 89, 119, 178, 148, 114, 78, 40]))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then ![8, 12, 16, 24, 20, 15, 10, 5] else ![52, 77, 103, 154, 128, 98, 66, 34]) else (if a 3 = 0 then ![48, 71, 95, 142, 116, 88, 60, 30] else ![44, 65, 87, 130, 108, 84, 58, 30])) else (if a 2 = 0 then (if a 3 = 0 then ![12, 17, 23, 34, 28, 21, 14, 7] else ![52, 77, 103, 154, 128, 98, 66, 34]) else (if a 3 = 0 then ![48, 71, 95, 142, 116, 88, 60, 30] else ![44, 65, 87, 130, 108, 84, 58, 30]))))

def NTab (a : Fin 4 → ZMod 2) : ℤ :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 4)) else (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 4))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 4)) else (if a 2 = 0 then (if a 3 = 0 then 2 else 4) else (if a 3 = 0 then 4 else 4))))

/-- The glue witness `λ = (1/2, …, 1/2)` (standard coordinates). -/
def lamG : Fin 8 → ℤ := ![1, 3, 3, 5, 4, 3, 2, 1]

def muG : Fin 8 → ℤ := ![1, 0, 0, 0, 0, 0, 0, 0]


lemma SG_isometry : ∀ a, (SG a)ᵀ * E8Data.G * SG a = E8Data.G := by decide +kernel

lemma SG_add : ∀ a b, SG (a + b) = SG a * SG b := by decide +kernel

lemma tTab_cocycle : ∀ a b i, tTab (a + b) i =
    tTab b i + ∑ j, tTab a j * ((SG b j i : ℤ) : ZMod (2 ^ (4 + 1))) +
      (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((Fbit E8Data.G (SG a) (fun k => SG b k i)).val : ℕ) :
        ZMod (2 ^ (4 + 1))) := by decide +kernel

lemma SG_faithful : ∀ a, SG a = 1 → tTab a = 0 → a = 0 := by decide +kernel

/-- **The explicit lifted action** of `F₂⁴` on `E₈`. -/
def LG : LiftedAction E8Data.G 4 where
  S := SG
  t := tTab
  S_zero := by decide
  t_zero := by decide
  isometry := SG_isometry
  S_add := SG_add
  cocycle := tTab_cocycle
  faithful := SG_faithful

/-- A `ℤ`-basis (columns) of the fixed lattice of `SG a`. -/
def UU (a : Fin 4 → ZMod 2) : Matrix (Fin 8) (Fin (dd a)) ℤ :=
  Matrix.of fun i j => ((ULf a).getD i []).getD j 0

/-- An integral left inverse of `UU a`. -/
def LLm (a : Fin 4 → ZMod 2) : Matrix (Fin (dd a)) (Fin 8) ℤ :=
  Matrix.of fun j i => ((LLf a).getD j []).getD i 0

/-- The phase bits on the basis vectors. -/
def bb (a : Fin 4 → ZMod 2) (j : Fin (dd a)) : ZMod 2 :=
  if phase LG a (fun i => UU a i j) = 0 then 0 else 1

lemma UU_fixed : ∀ a, (SG a - 1) * UU a = 0 := by decide +kernel

lemma LLm_UU : ∀ a, LLm a * UU a = 1 := by decide +kernel

lemma K_ident : ∀ a, (2 : ℤ) • (1 - UU a * LLm a) = (UU a * LLm a - 1) * (SG a - 1) := by
  decide +kernel

lemma bb_spec : ∀ a j, ∑ i, tTab a i * ((UU a i j : ℤ) : ZMod (2 ^ (4 + 1))) +
    (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((Fbit E8Data.G (SG a) (fun i => UU a i j)).val : ℕ) :
      ZMod (2 ^ (4 + 1))) =
    (2 ^ 4 : ZMod (2 ^ (4 + 1))) * (((bb a j).val : ℕ) : ZMod (2 ^ (4 + 1))) := by
  decide +kernel

lemma NTab_ne : ∀ a, NTab a ≠ 0 := by decide +kernel

lemma wTab_fixed : ∀ a, SG a *ᵥ wTab a = wTab a := by decide +kernel

lemma wTab_cong : ∀ a (j : Fin (dd a)), (2 * NTab a) ∣ 2 * (wTab a ⬝ᵥ (E8Data.G *ᵥ
    (fun i => UU a i j))) - NTab a * bitOf (phase LG a (fun i => UU a i j)) := by decide +kernel

lemma SG_trace : ∀ a, (SG a).trace = 2 * (dd a : ℤ) - 8 := by decide +kernel

lemma wTab_div : ∀ a, a ≠ 0 → 8 * NTab a ^ 2 ∣
    NTab a ^ 2 * (8 - (dd a : ℤ)) + 8 * (wTab a ⬝ᵥ (E8Data.G *ᵥ wTab a)) := by decide +kernel

/-- The toral kernel has four elements. -/
lemma SG_kernel_card : (Finset.univ.filter (fun a : Fin 4 → ZMod 2 => SG a = 1)).card = 4 := by
  decide +kernel

/-! ### The glue witness -/

/-- `(1 + S_b)(1 + S_a) λ` has an odd coordinate. -/
lemma glue_odd : ¬ (2 : ℤ) ∣ ((1 + SG ![0, 0, 0, 1]) *ᵥ ((1 + SG ![0, 0, 1, 0]) *ᵥ lamG)) 1 := by
  decide +kernel

/-- `⟨(1 + S_a) λ, (1 + S_b) μ⟩` is odd. -/
lemma glue_pair_odd : ¬ (2 : ℤ) ∣ ((1 + SG ![0, 0, 1, 0]) *ᵥ lamG) ⬝ᵥ (E8Data.G *ᵥ
    ((1 + SG ![0, 0, 0, 1]) *ᵥ muG)) := by
  decide +kernel

end R72G
end B905.LatticeL
