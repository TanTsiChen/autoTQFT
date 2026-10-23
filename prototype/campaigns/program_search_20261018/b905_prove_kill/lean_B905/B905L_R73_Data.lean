import B905L_R72_G1Counter
import B905L_R69_T0E5
import B905L_R70_Assembly
import B905L_R73_Decomp


/-!
# Round 73 (data): the level-4 lattice of `LG` and the generator projectors of `LT`

* `WG4`: a basis (columns) of `N = 2X ⊆ E₈`, where `X` is a unimodular lattice containing the
  toral lattice `M` of R72's `LG` and splitting over the characters of `⟨S_a, S_b⟩`
  (in standard coordinates `X = ℤ⁸`). `WG4ᵀ G WG4 = 4 HG4`, `det WG4 = 2⁸`, and
  `(1 + S(a)) WG4 = 2 WG4 BG4(a)`.
* `vT4 l`: for R69's `LT`, the product of the generator projectors
  `∏ᵢ (1 + χ_l(eᵢ) S(eᵢ))` equals `16 · v (G v)ᵀ` with `v = vT4 l` a root or `0`.

Data: `scripts/R73/gen_lg4.py`, `scripts/R73/gen_lt.py`. Every identity is its own
`decide +kernel` lemma.
-/

open Matrix

namespace B905.LatticeL
namespace R73

def WG4 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![4, 0, 0, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 1, 2, 0, 0, 0, 0, 0;
     0, 0, 0, 2, 0, 0, 0, 0;
     0, 0, 0, 0, 4, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 2, 0;
     0, 0, 0, 0, 0, 1, 0, 2]

def HG4 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![8, -1, -2, 0, 0, 0, 0, 0;
     -1, 1, 1, -1, 0, 0, 0, 0;
     -2, 1, 2, -1, 0, 0, 0, 0;
     0, -1, -1, 2, -2, 0, 0, 0;
     0, 0, 0, -2, 8, -1, 0, 0;
     0, 0, 0, 0, -1, 1, -1, 1;
     0, 0, 0, 0, 0, -1, 2, -1;
     0, 0, 0, 0, 0, 1, -1, 2]

def BG4_00 : Matrix (Fin 8) (Fin 8) ℤ := 1

def BG4_01 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     2, 0, -1, 0, 2, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     1, 0, 0, 0, 2, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def BG4_10 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     1, 0, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def BG4_11 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, 1, 1, -1, 2, 0, 0, 0;
     1, 0, 0, 0, 0, 0, 0, 0;
     1, 0, 0, 0, 2, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

/-- The half-projection matrices: `(1 + S(a)) WG4 = 2 WG4 BG4(a)`. -/
def BG4 (a : Fin 4 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  (if a 2 = 0 then (if a 3 = 0 then BG4_00 else BG4_01) else (if a 3 = 0 then BG4_10 else BG4_11))

lemma WG4_gram : WG4ᵀ * E8Data.G * WG4 = (4 : ℤ) • HG4 := by decide +kernel

lemma WG4_lower : ∀ i j : Fin 8, i < j → WG4 i j = 0 := by
  intro i j h
  fin_cases i <;> fin_cases j <;> first | exact absurd h (by decide) | decide +kernel

lemma WG4_diag_prod : ∏ i : Fin 8, WG4 i i = 256 := by decide +kernel

lemma BG4_spec : ∀ a, (1 + R72G.SG a) * WG4 = (2 : ℤ) • (WG4 * BG4 a) := by decide +kernel

lemma HG4_odd : ¬ (2 : ℤ) ∣ HG4 1 1 := by decide +kernel

/-! ### `LT` -/

def vT4 (l : Fin 5 → ZMod 2) : Fin 8 → ℤ :=
  (if l 0 = 0 then (if l 1 = 0 then (if l 2 = 0 then (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0]) else (if l 4 = 0 then ![0, -1, -1, -2, -2, -2, -1, 0] else ![0, 0, 0, 0, 0, 0, 0, 0])) else (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![2, 2, 3, 4, 3, 2, 1, 0]) else (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, -1, 0] else ![0, 0, 0, 0, 0, 0, 0, 0]))) else (if l 2 = 0 then (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![2, 3, 4, 6, 5, 4, 3, 2]) else (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0])) else (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0]) else (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0])))) else (if l 1 = 0 then (if l 2 = 0 then (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0]) else (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0])) else (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0]) else (if l 4 = 0 then ![0, 0, 0, 0, -1, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0]))) else (if l 2 = 0 then (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 1, 0, 0, 0, 0, 0, 0]) else (if l 4 = 0 then ![0, -1, -1, -2, -1, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0])) else (if l 3 = 0 then (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, -1, 0, 0, 0, 0, 0]) else (if l 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 0, 0, 0, 0, 0])))))

/-- The generator `eᵢ` of `F₂⁵`. -/
def eT (i : Fin 5) : Fin 5 → ZMod 2 := Pi.single i 1

/-- The product of the generator projectors `∏ᵢ (1 + χ_l(eᵢ) S(eᵢ))`. -/
def PT (l : Fin 5 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  (1 + charSign l (eT 0) • R69.ST (eT 0)) * (1 + charSign l (eT 1) • R69.ST (eT 1)) *
    (1 + charSign l (eT 2) • R69.ST (eT 2)) * (1 + charSign l (eT 3) • R69.ST (eT 3)) *
    (1 + charSign l (eT 4) • R69.ST (eT 4))

lemma PT_eq : ∀ l, PT l = Matrix.of (fun i j => 16 * vT4 l i * (E8Data.G *ᵥ vT4 l) j) := by
  decide +kernel

lemma vT4_norm : ∀ l, vT4 l ⬝ᵥ (E8Data.G *ᵥ vT4 l) = 2 ∨ vT4 l = 0 := by decide +kernel

lemma eT_ne_zero : eT 0 ≠ 0 ∧ eT 1 ≠ 0 ∧ eT 0 + eT 1 ≠ 0 := by decide +kernel

end R73
end B905.LatticeL
